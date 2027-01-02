"""Variable-length classes and page-aware tutoring, sharing the diagram planner's slot."""
from collections import OrderedDict
from contextlib import closing, nullcontext
from dataclasses import replace
from itertools import chain
import hashlib
import json
import re
import threading

from .. import lesson_diagnostics as diagnostics
from ..providers.model_api import RemoteModel
from ..drawing.drawing_commands import sketch_stroke, slide_drawing
from .lesson_events import COUNT_PREFIX, slide_events
from .lesson_prompts import (
    PLOT_GRAMMAR, VECTOR_STAGES, VECTORS_PER_STAGE, api_instructions, request_for,
)
from .lesson_questions import question_groups, question_match
from .lesson_validation import COUNT, SlideError, object_question, parse_page, slide_count, titles, unpack_steps
from ..planner import ART, Busy, completion, encode, generated_json, visual_plan
from ..drawing.plots import board_plot, calculated_plot
from ..drawing.vectors import board_vectors, ramp_cues, ramp_diagram, selected_ramp, vector_bindings

# Preserve existing imports from classroom, including the server's prefix builders
# and the constants used by MCP discovery. New code can import the owning module.
from ..drawing.drawing_commands import INKS, SKETCH_REF, SLIDE_STROKES, step_drawing
from .lesson_events import (
    CARD_START, DECODER, SLIDE_FIELD, STEP_START, STEP_VALUE, card_events, step_events,
)
from .lesson_prompts import (
    BOARD_CHOICE, BOARD_GRAMMAR, DETAILED, LESSON, NARRATIVE, OUTLINE, OUTLINE_GRAMMAR,
    PLOT_INSTRUCTIONS, SEQUENTIAL, SKETCH_GRAMMAR, STEP_SVG, STORY, SVG_COMMANDS,
    SVG_INSTRUCTIONS, TEXT, TUTOR, VECTOR_RULE, WORKED, as_text, lesson_grammar,
    selection_context, slide_instructions, tutor_instructions, tutor_messages,
)
from .lesson_validation import (
    ILLUSTRATED, LEVELS, MAX_SLIDES, MIN_SLIDES, SECTIONS, SEQUENCES, SQUARE_STEPS, VIEWS,
    lesson_text, normalize_request, normalize_selection,
)
from ..planner import ALIAS, clean, validate
from ..drawing.plots import MAX_LINE_POINTS, requests_plot
from ..drawing.vectors import BEARINGS, measured_vector, ramp_inputs


class PlotError(ValueError):
    """A direct graph request returned no drawable subject."""


def generate_outline(request, complete):
    """Retry a bad outline before the first page is built or cached."""
    for attempt in range(2):
        with closing(complete(request)) as stream:
            text = ""
            for token, _ in stream:
                text += token or ""
                if '"' in (token or "") and text.count('"') % 2 == 0:
                    names = re.findall(r'"([^"]+)"', text)
                    if names:
                        yield {"event": "outline", "titles": names[:COUNT]}
        try:
            return titles(generated_json(text))
        except ValueError:
            if attempt:
                raise
            message = request["messages"][-1]["content"]
            request = dict(request, temperature=0.55, messages=[
                request["messages"][0],
                {"role": "user", "content": message + " Each entry MUST name a distinct subject-specific idea. "
                 "Use actual concepts and questions, without page numbers or generic names."}])


def generate_slide(request, data, complete, detailed, remote=None, *, trace=None, budget=None):
    """Read hosted SVG requirements, then make one proposal and at most one component correction."""
    from . import calculation
    ordinary = calculation.uses_call(data)
    contract = presentation = None
    resumed = budget.take_section() if budget and calculation.followup(data) else None
    if resumed:
        # Only a prepared continuation with an explicit null calculation can
        # reach section review. Re-enter the ordinary checks before any preview.
        presentation = dict(resumed["page"], calculation=None)
        if trace is not None:
            trace["resumedSection"] = True
    if remote and ordinary and calculation.review_diagram(data):
        presentation = calculation.plan_review(data, request, complete, trace)
        if presentation is None:
            # The independent source reading chose a conceptual quiz. Previous
            # measurements remain bound for verification but are not new givens.
            system = request["messages"][0]
            context = json.loads(request["messages"][-1]["content"])
            for key in ("priorStudy", "pastSteps"):
                context.pop(key, None)
            instruction = ("\nThe original task calls for a qualitative review. Use calculation=null. "
                           "Ask about causes and relationships without numerical examples or computed results.")
            request = dict(request, messages=[
                dict(system, content=system["content"] + instruction),
                dict(role="user", content=as_text(context))])
    if remote and data.get("sceneVersion") and data.get("svg") and not data.get("ramp"):
        from . import lesson_evidence, lesson_reader, page_requirements
        contract, presentation = lesson_reader.read_page(data, complete, trace)
        context = json.loads(request["messages"][-1]["content"])
        from .lesson_prompts import independent_proposal
        context["pageContract"], instruction = independent_proposal(contract, data)
        system = request["messages"][0]
        request = dict(request, messages=[
            dict(system,content=system["content"]+instruction),
            dict(role="user",content=as_text(context))])
        if trace is not None:
            trace["pageChecks"] = 1
            trace["slideProposals"] = int(presentation is None)
    previous = data["outline"]
    used = {name.casefold() for name in previous}
    groups = None
    if data.get("ramp"):
        facts, groups = ramp_diagram(data["ramp"], data["layout"])
        cues = ramp_cues(data["ramp"], data["layout"], facts, bool(re.search(r"[\u4e00-\u9fff]", data["topic"])))
    for attempt in range(1 if data.get("sceneVersion") else 2):
        measured = []
        text, sent, title = "", set(), data["focus"]
        needs_label = False
        # A later study field can replace every draft cue. Release only the
        # validated steps of a guided SVG page, including during preview.
        checked_preview = bool(data.get("sceneVersion") and not groups)
        count = data["slide_count"]
        if resumed:
            title = resumed["title"]
        elif presentation is not None and not title and presentation.get("title"):
            try:
                title = titles([*previous,presentation["title"]],len(previous)+1)[-1]
            except ValueError:
                title = ""  # Request only the unresolved heading during preparation.
        pending_scene = None
        if resumed and data["illustrate"] and presentation.get("scene"):
            pending_scene = dict(event="scene", text=lesson_text(presentation["scene"], 600))
        if title and not (ordinary or checked_preview):
            yield {"event": "title", "text": title, "layout": data["layout"]}
        invalid = False
        diagnostics.stage("generation")
        with nullcontext(()) if presentation is not None else closing(complete(request)) as stream:
            for token, _ in stream:
                if not token:
                    continue
                text += token
                if count == "auto" and (match := COUNT_PREFIX.match(text)):
                    try:
                        count = slide_count(int(match[1]))
                    except ValueError:
                        raise SlideError("Invalid class length in the opening slide.") from None
                    yield {"event": "slide_count", "count": count}
                for event in slide_events(text, sent, svg=data.get("svg"), guided=data.get("guided"),
                                          header_only=checked_preview):
                    if event["event"] == "scene" and not data["illustrate"]:
                        continue
                    # Bind the words and the force geometry atomically. A provider
                    # may emit contradictory draft directions before a card closes.
                    if groups and event["event"] in ("step", "card_preview", "narrative"):
                        continue
                    if groups and event["event"] == "card":
                        index = len(measured)
                        if index >= len(groups):
                            raise SlideError("Too many force diagram cards.")
                        label, detail = cues[index]
                        event = dict(event="card", index=index, label=label, detail=detail, icon=None)
                    if event["event"] == "title":
                        if data["focus"]:
                            continue
                        try:
                            title = titles([event["text"]], 1)[0]
                        except ValueError:
                            if checked_preview:
                                title = ""
                                continue
                            invalid = True
                            break
                        if title.casefold() in used:
                            if data.get("guided"):
                                # Keep streaming this story. Its first distinct card
                                # can disambiguate a heading the model reused.
                                needs_label = True
                                continue
                            invalid = True
                            break
                        event["text"] = title
                        event["layout"] = data["layout"]
                    if needs_label and event["event"] in ("card_preview", "card"):
                        label = event["label"]
                        candidate = title + " · " + label
                        if len(candidate) > 90:
                            candidate = label
                        try:
                            title = titles([*previous, candidate], len(previous)+1)[-1]
                        except ValueError:
                            pass  # Try the next label.
                        else:
                            needs_label = False
                            if not checked_preview:
                                yield {"event": "title", "text": title, "layout": data["layout"]}
                    if not title and not checked_preview:
                        invalid = True
                        break
                    if groups and event["event"] == "card":
                        if data.get("guided"):
                            yield dict(event="step", index=index, text=detail)
                        yield event
                        measured.append(groups[index])
                        yield dict(event="drawing", index=index, drawing=list(chain.from_iterable(measured)))
                        if len(measured) == len(groups) and not data.get("guided"):
                            yield dict(event="narrative", text=" ".join(detail for _, detail in cues))
                    elif ordinary or checked_preview:
                        # Do not stream an unreviewed calculation heading or image cue.
                        if event["event"] == "scene":
                            pending_scene = event
                    else:
                        yield event
                if invalid:
                    break
        if not invalid and (title or checked_preview):
            diagnostics.stage("slide structure")
            if needs_label and not checked_preview:
                raise SlideError("The slide repeated an earlier heading and card labels.")
            try:
                raw = presentation if presentation is not None else generated_json(text)
            except json.JSONDecodeError as exc:
                # Give a location without logging the model output or class material.
                if exc.pos == len(exc.doc):
                    diagnostics.problem("Truncated slide JSON")
                    raise SlideError("The slide JSON ended before it was complete.") from None
                diagnostics.problem("Invalid slide JSON")
                raise SlideError(f"Invalid slide JSON at line {exc.lineno}, column {exc.colno}.") from None
            except ValueError:
                diagnostics.problem("Malformed slide JSON")
                raise SlideError("The slide JSON was incomplete or malformed.") from None
            if checked_preview:
                raw = calculation.clarify_page(raw, data, request, complete, trace)
            try:
                call = calculation.take_call(raw) if ordinary else None
            except calculation.MissingInputs as missing:
                if calculation.followup(data):
                    diagnostics.problem("New inputs requested")
                    raise SlideError("This section asked for new inputs. Resume with a self-contained "
                                     "application of the original conditions.") from missing
                call = calculation.check_draft(raw, title, data["topic"], request, complete, trace, missing)
            if call is not None and calculation.followup(data):
                diagnostics.problem("Repeated worksheet")
                raise SlideError("Continue with a new conceptual application instead of repeating the worksheet.")
            computed = call is not None
            computed_drawing = None
            require_example = detailed or computed
            if resumed:
                require_example = "example" in raw
            elif remote and not computed:
                raw, require_example = remote.slide_fields(raw, data)
            if isinstance(raw, list):
                raise SlideError(f"Expected one slide object. Received an array of length {len(raw)}.")
            if not isinstance(raw, dict):
                raise SlideError("Expected one slide object.")
            if raw.get("layout") != data["layout"]:
                raise SlideError("Unexpected slide layout.")
            measured_count = 0
            views = None
            if checked_preview:
                from .lesson_completion import prepare
                # The local grammar requires a study. A missing operation on a
                # continuation cannot be reconstructed from the narration.
                if not remote and data.get("priorStudy") and data.get("svg") and "study" not in raw:
                    raise SlideError("Continue the previous study or explain the change of diagram.")
                need_title = needs_label or not title
                try:
                    if contract and presentation is None:
                        contract = lesson_reader.compare_page(contract,raw.get("study"),data,complete,trace)
                    if computed and need_title:
                        # Reuse the heading correction without giving it access to the
                        # calculator, its operands, the finished steps or quiz.
                        title = calculation.distinct_heading(data, request, complete)
                        if trace is not None:
                            trace["titleCorrection"] = True
                    if not computed:
                        if not resumed:
                            raw, title, measured_count = prepare(raw, data, title, need_title, require_example,
                                                                request, complete, trace, contract=contract)
                        if ordinary:
                            call = calculation.review_page(raw, title, data, request, complete, trace,
                                                           budget=budget, rewritten=bool(resumed and resumed["rewritten"]))
                            if call is not None:
                                computed = require_example = True
                    if computed:
                        computed_drawing = calculation.bind(raw, call, data, title, request, complete, trace)
                except (ValueError, TypeError, RecursionError) as exc:
                    raise SlideError(str(exc) if isinstance(exc, ValueError) else "Invalid slide components.") from None
                if data.get("svg"):
                    views = raw.pop("views", None)
            diagnostics.stage("page validation")
            if data["slide_count"] == "auto":
                try:
                    chosen = slide_count(raw.pop("slide_count", None))
                except ValueError:
                    raise SlideError("Missing or invalid class length in the opening slide.") from None
                if count != "auto" and chosen != count:
                    raise SlideError("The slide count changed during generation.")
                count = chosen
            if not data["focus"]:
                raw.pop("title", None)
            # Keep the shared diagram schema stable for Draw, MCP and saved classes.
            steps = None
            folds = {}
            reason = None
            if checked_preview and isinstance(raw.get("steps"), list):
                for i, row in enumerate(raw["steps"]):
                    if isinstance(row, dict) and "fold" in row:
                        folds[i] = row.pop("fold")
            if groups:
                raw.pop("drawing", None)
                raw.pop("scene", None)
                if isinstance(raw.get("steps"), list):
                    for row in raw["steps"]:
                        if isinstance(row, dict):
                            row.pop("add", None)
            if measured_count:
                from .readings import measured_steps
                steps = measured_steps(raw.pop("steps", None), measured_count)
                drawing = []
            elif data.get("guided") and "steps" in raw:
                try:
                    steps, drawing = unpack_steps(raw, data.get("svg"), references=bool(data.get("sceneVersion")))
                except ValueError as exc:
                    raise SlideError(str(exc)) from None
            else:
                drawing = slide_drawing(raw.pop("drawing", None)) if data.get("svg") else None
            if computed_drawing:
                drawing = computed_drawing
                for step in steps:
                    step["strokes"] = len(drawing)
            if groups:
                drawing = list(chain.from_iterable(groups))
                raw["items"] = [[label, detail, "-"] for label, detail in cues]
                raw["narrative"] = " ".join(detail for _, detail in cues)
                if steps:
                    steps = [dict(text=detail, strokes=sum(map(len, groups[:i+1])))
                             for i, (_, detail) in enumerate(cues)]
            study = cue = None
            if data.get("priorStudy") and data.get("svg") and (not steps or "study" not in raw):
                raise SlideError("Continue the previous study or explain the change of diagram.")
            if steps and data.get("sceneVersion"):
                for i, step in enumerate(steps):
                    step["stepId"] = f'{data["index"]+1}.{i+1}'
                if data.get("svg") and isinstance(raw.get("study"), dict) and raw["study"].get("op") == "sketch":
                    spec = raw.pop("study")
                    if (spec.get("args") != {} or spec.get("base") != data.get("priorStudy", {}).get("version", 0)
                            or data.get("priorStudy") and not clean(spec.get("reason"), 110)):
                        raise SlideError("Invalid change to a freehand study.")
                    if "reason" in spec:
                        reason = clean(spec["reason"], 110)
                if data.get("svg") and "study" not in raw and (
                        not drawing or any(step.get("drawingOmitted") for step in steps)):
                    raise SlideError("Incomplete guided drawing after component correction.")
                if data.get("svg") and "study" in raw:
                    from .study import transition
                    from .readings import bind, card_schedule
                    from ..subjects.science import MEASURED
                    change = raw.pop("study")
                    language = change.pop("language", "en") if isinstance(change, dict) else "en"

                    def check_worksheet(op, args):
                        call = dict(op=op, args=args, language=language)
                        schedule = card_schedule(raw["layout"], steps)
                        checked = calculation.checked_call(call, data, title, request, complete, trace,
                                                           measured_cards=sum(schedule))
                        # Persist the confirmed display policy alongside the same
                        # operands used by the renderer and later measurements.
                        if call["args"] is not args:
                            if "report" in call["args"]:
                                args["report"] = call["args"]["report"]
                            else:
                                args.pop("report", None)
                        return checked

                    try:
                        study, drawing, facts = transition(change, data.get("priorStudy"), data["index"], steps,
                                                           check_worksheet=check_worksheet)
                        if "reason" in change:
                            reason = clean(change["reason"], 110)
                        if study["op"] in MEASURED:
                            reading = None
                            if study["op"] == "trajectories":
                                reading = calculation.track_reading(study, title, language, trace)
                            goal = data.get("parallelGoal") if contract and contract.get("action") == "keep" else None
                            bind(raw, study, drawing, steps, language, reading=reading, goal=goal)
                            require_example = True
                    except (ValueError, TypeError, ArithmeticError) as exc:
                        raise SlideError("Invalid study. " + str(exc)) from None
                    for step in steps:
                        step.pop("drawingOmitted", None)
                    if facts:
                        raw["example"], require_example = facts, True
                if contract:
                    try:
                        page_requirements.verify(contract, study, reason, data)
                        if study and not lesson_evidence.routes_match(contract,study["args"]):
                            raise SlideError("The requested devices must appear on their respective routes in order.")
                        if trace is not None and "waypoints" in contract:
                            trace["pathChecks"] = len(contract["waypoints"])
                    except ValueError as exc:
                        raise SlideError(str(exc)) from None
                if data["illustrate"] and "imageCue" in raw:
                    cue = raw.pop("imageCue")
                    if (not isinstance(cue, dict) or set(cue) != {"first", "containsAnswer"}
                            or type(cue["first"]) is not int or not 0 <= cue["first"] < len(steps)
                            or type(cue["containsAnswer"]) is not bool):
                        raise SlideError("Invalid illustration step.")
            if folds:
                from .study import fold_range
                if not study or study["op"] != "annotate":
                    raise SlideError("Only a checked text annotation can fold a span.")
                for i, ordinal in folds.items():
                    try:
                        bounds = fold_range(study["args"], drawing, ordinal)
                    except ValueError as exc:
                        raise SlideError(str(exc)) from None
                    if bounds[1] >= steps[i]["strokes"]:
                        raise SlideError("Cannot fold an unrevealed span.")
                    steps[i]["fold"] = bounds
            if views and drawing:
                from .lesson_history import bind_views
                bind_views(steps, views, data["index"], len(drawing))
            cards = raw.get("items")
            expected = 2 if data["layout"] == "compare" else 3
            if not isinstance(cards, list):
                raise SlideError("Missing or invalid slide graphics list.")
            flexible = steps and not groups and data["layout"] != "compare"
            if not (2 <= len(cards) <= 6 if flexible else len(cards) == expected):
                required = "2 to 6" if flexible else str(expected)
                raise SlideError(f"Expected {required} diagram cards. Received {len(cards)}.")
            if not all(isinstance(c, list) and len(c) == 3 and isinstance(c[2], str)
                       and (c[2] == "-" or c[2] in ART) for c in cards):
                raise SlideError("Invalid slide graphics. Check the card format.")
            raw["items"] = [c[:2] for c in cards]
            if ordinary and not computed:
                calculation.check_prose(dict(raw, title=title), data["topic"])
            page = parse_page(raw, title, require_example, image=data["illustrate"],
                              review_steps=steps if data.get("sceneVersion") else None)
            if study:
                page["study"] = study
            if reason:
                page["figureReason"] = reason
            if cue:
                page["imageCue"] = cue
            if steps:
                page["steps"] = steps
            if drawing:
                page["drawing"] = drawing
            page["slide_count"] = count
            page["icons"] = [c[2] if c[2] != "-" else None for c in cards]
            if ordinary or checked_preview:
                yield dict(event="title", text=title, layout=data["layout"])
                if pending_scene is not None:
                    yield pending_scene
            if checked_preview and steps:
                for i, step in enumerate(steps):
                    yield dict(event="step", index=i, text=step["text"])
                    j = step.get("card", i)
                    if j is not None:
                        yield dict(event="card", index=i, **page["plan"]["items"][j], icon=page["icons"][j])
                    if drawing and step["strokes"]:
                        yield dict(event="drawing", index=i, drawing=drawing[:step["strokes"]])
                for field in ("notes", "example", "question"):
                    if field in page:
                        yield dict(event=field, text=page[field])
            return page
        if not attempt:
            system, prompt = request["messages"]
            request = dict(request, temperature=.55, messages=[system, dict(prompt,
                           content=prompt["content"] + "\nWrite a new concrete heading unique to this section.")])
    diagnostics.problem("Missing or repeated heading")
    raise SlideError("Missing or repeated slide heading.")


def sketch_lines(stream, first):
    """Reassemble stage markers and commands split across token boundaries."""
    pending = ""
    for token, _ in chain([(first, {})], stream, [("\n", {})]):
        pending += token
        while "\n" in pending:
            line, pending = pending.split("\n", 1)
            line = line.strip()
            if line and not line.startswith("```"):
                yield line


def generate_sketch(stream, first, *, plot_question="", bindings=(), review_text=None):
    """Stream layers in order, including for providers without a grammar."""
    answer, drawing = "", []
    layers = [[] for _ in VECTOR_STAGES]
    layers[1] = [sketch_stroke(command) for command in bindings]
    phase = 0
    subjects = set()
    # The final marker also flushes early arrows and labels from older,
    # unsectioned responses. Never paint back over an already completed layer.
    for line in chain(sketch_lines(stream, first), [VECTOR_STAGES[-1]]):
        if not answer:
            if line.upper() in VECTOR_STAGES or sketch_stroke(line):
                raise ValueError("Missing drawing explanation.")
            answer = line
            if review_text is None:
                yield {"event": "delta", "text": answer, "expand": True}
            continue
        if line.upper() in VECTOR_STAGES:
            target = max(phase, VECTOR_STAGES.index(line.upper()))
            ready = chain.from_iterable(layers[phase+1:target+1])
            phase = target
        else:
            stroke = sketch_stroke(line)
            if not stroke:
                if plot_question and line.lower().startswith("line "):
                    raise PlotError("A plotted line was invalid. Try a smaller range or fewer points.")
                continue
            layer = {"arrow": 1, "link": 1, "text": 2}.get(stroke["type"], 0)
            if bindings and layer == 1:
                continue
            if layer < phase or len(layers[layer]) >= VECTORS_PER_STAGE:
                continue
            layers[layer].append(stroke)
            ready = [stroke] if layer == phase else []
        for stroke in ready:
            if "id" in stroke:
                if stroke["id"] in subjects:
                    raise ValueError("Duplicate icon ID in the sketch.")
                subjects.add(stroke["id"])
            if any(stroke[key] not in subjects for key in ("from", "to", "owner") if key in stroke):
                raise ValueError("Sketch refers to an unknown icon.")
            drawing.append(stroke)
            if review_text is None:
                yield {"event": "stroke", "stroke": stroke}
    # Frames alone are not plotted data. Bars are an intentional exception.
    if plot_question and not any(s["type"] != "box" for s in layers[0]):
        bars = re.search(r"\b(?:bars?|histograms?)\b|柱状图|条形图|直方图", plot_question+" "+answer, re.I)
        if not layers[0] or not bars:
            raise PlotError("The tutor returned no plotted data. Try specifying the curve or points.")
    if review_text is not None:
        answer = review_text(answer, drawing)
        yield {"event": "delta", "text": answer, "expand": True}
        for stroke in drawing:
            yield {"event": "stroke", "stroke": stroke}
    return {"answer":answer, "expand":True, "drawing":drawing}


def generate_reply(stream, board, *, plot_question="", bindings=(), text_only=False,
                   visuals=False, ramp_motion=None, review_text=None):
    """Read the teacher's optional first tag without streaming it to the student."""
    answer = pending = ""
    layout = {}
    for token, _ in stream:
        if not token:
            continue
        if board and not layout:
            pending = (pending + token).lstrip()
            start = pending.upper()
            # A tag can arrive a character at a time. Untagged answers keep
            # the current width, including replies from other text providers.
            if any(tag.startswith(start) and tag != start for tag in ("[EXPAND]", "[KEEP]", "[DRAW]", "[VISUAL]")):
                continue
            if start.startswith("[VISUAL]"):
                if not visuals or text_only:
                    raise ValueError("Visual operations are disabled here.")
                value = generated_json(pending[8:] + "".join(t for t, _ in stream))
                if isinstance(value, dict) and "function" in value:
                    result = calculated_plot(value)
                    yield {"event": "delta", "text": result["answer"], "expand": True}
                    for index, stroke in enumerate(result["drawing"]):
                        yield {"event": "stroke", "stroke": stroke,
                               "curve": index == 0 and stroke["type"] == "line"}
                    return result
                if ramp_motion and isinstance(value, dict) and set(value) == {"motion"}:
                    if value["motion"] not in ("up", "down"):
                        raise ValueError("Unknown motion.")
                    return {"answer": "Review the new direction.", **value}
                return {"answer": "Review the proposed drawing before adding it to the board.", **visual_plan(value)}
            if start.startswith("[DRAW]"):
                if text_only:
                    raise ValueError("Expected a text answer about the selected object.")
                return (yield from generate_sketch(stream, pending[6:], plot_question=plot_question,
                                                   bindings=bindings, review_text=review_text))
            if plot_question:
                raise PlotError("The tutor returned text without a plot. Try specifying the curve or points.")
            layout["expand"] = not text_only and start.startswith("[EXPAND]")
            token = re.sub(r"^\[(?:EXPAND|KEEP)\]\s*", "", pending, flags=re.I)
        if not answer:
            token = token.lstrip()
        if token:
            answer += token
            if review_text is None:
                yield {"event": "delta", "text": token, **layout}
    if not answer.strip():
        raise ValueError("Empty response.")
    if review_text is not None:
        answer = review_text(answer.strip())
        yield {"event": "delta", "text": answer, **layout}
    if bindings:
        drawing = [sketch_stroke(command) for command in bindings]
        for stroke in drawing:
            yield {"event": "stroke", "stroke": stroke}
        return dict(answer=answer.strip(), expand=True, drawing=drawing)
    return {"answer": answer.strip(), **layout}


SQUARE_EXPLANATIONS = {
    "step-1": (
        "Start with y = x² − 4x + 3. To complete the square, match x² − 4x to the first two terms "
        "of (x + b)² = x² + 2bx + b². Since 2b = −4, b = −2.",
        "从 y = x² − 4x + 3 开始配方。把 x² − 4x 和 (x + b)² = x² + 2bx + b² 的前两项对照，"
        "得到 2b = −4，所以 b = −2。"),
    "linear": (
        "The linear term − 4x fixes the number inside the square. The middle term of (x + b)² "
        "is 2bx, so matching −4x gives 2b = −4 and b = −2.",
        "一次项 − 4x 决定括号里的数。(x + b)² 展开后的中间项是 2bx，对应 −4x，所以 2b = −4，b = −2。"),
    "step-2": (
        "Half of −4 is −2 and (−2)² = 4. Add 4 to make x² − 4x + 4 a perfect square. "
        "Subtract 4 as well so that + 4 − 4 = 0 and y stays the same.",
        "−4 的一半是 −2，(−2)² = 4。加 4 让 x² − 4x + 4 成为完全平方式，再减 4，"
        "这样 + 4 − 4 = 0，y 的值保持不变。"),
    "add": (
        "Half of −4 is −2. Squaring it gives 4, so adding 4 completes the square. We get "
        "x² − 4x + 4 = (x − 2)².",
        "一次项系数 −4 的一半是 −2，平方得到 4。加 4 就能配成完全平方式，x² − 4x + 4 = (x − 2)²。"),
    "subtract": (
        "The − 4 cancels the 4 we added to complete the square. Since + 4 − 4 = 0, "
        "the value of y is unchanged for every x.",
        "减 4 是为了抵消配方时加的 4。因为 + 4 − 4 = 0，所以无论 x 取什么值，y 都和原来相同。"),
    "step-3": (
        "Group x² − 4x + 4 as (x − 2)². The remaining constants give −4 + 3 = −1, "
        "so y = (x − 2)² − 1.",
        "把前三项 x² − 4x + 4 写成 (x − 2)²，再合并剩下的常数，−4 + 3 = −1，所以 y = (x − 2)² − 1。"),
    "square": (
        "Expand (x − 2)² as (x − 2)(x − 2). The two −2x terms combine to give −4x, "
        "and (−2)² = 4, recovering x² − 4x + 4.",
        "把 (x − 2)² 写成 (x − 2)(x − 2)。展开后两个 −2x 合并成 −4x，(−2)² = 4，正好得到 x² − 4x + 4。"),
    "constant": (
        "The − 1 comes from −4 + 3 = −1. The added 4 is already inside (x − 2)², "
        "so only −4 and the original 3 remain outside.",
        "常数项 − 1 来自 −4 + 3 = −1。加上的 4 已经包含在 (x − 2)² 里，括号外只剩下 −4 和原来的 3。"),
}


def formula_explanation(data):
    selection = data["selection"]
    obj, step = selection["objects"][0], selection["stepId"]
    match = question_match(data["question"], question_groups(obj, step))
    if match:
        part = obj["part"]
        return match[1] + SQUARE_EXPLANATIONS[step if part == "line" else part][match[0]]


def force_explanation(data):
    """Answer only direction questions about the calculator's measured 30° ramp."""
    inputs = selected_ramp(data)
    if not inputs:
        return None
    selection = data["selection"]
    obj = selection["objects"][0]
    match = question_match(data["question"], question_groups(obj, selection["stepId"], inputs["motion"]))
    if not match:
        return None
    chinese, correction = match
    label = obj["label"]
    uphill = inputs["motion"] == "up"

    if label == "Weight":
        return ("这是重力箭头。地球把木块拉向地心，所以重力始终竖直向下。改变斜面的倾角，也不会改变重力的方向。" if chinese else
                "The weight arrow points straight down because Earth pulls the block toward its center. "
                "Tilting the ramp changes how much of the weight acts along the slope, but gravity still points down.")
    if label == "Normal":
        return ("这是支持力箭头。斜面阻止木块穿过表面，沿垂直于斜面的方向向外推木块。"
                "这里斜面向右下方倾斜，所以支持力指向右上方。" if chinese else
                "The normal force is the ramp’s outward push perpendicular to its surface. "
                "It keeps the block from sinking into the ramp. The ramp slopes down to the right, "
                "so its outward perpendicular points up and to the right.")
    if chinese:
        sliding, drag = ("上", "向下，指向右下方") if uphill else ("下", "向上，指向左上方")
        return (correction + f"这是滑动摩擦力箭头。木块正沿斜面向{sliding}滑，滑动摩擦力沿接触面阻碍相对滑动，"
                f"所以箭头沿斜面{drag}。如果木块反向滑动，摩擦力也会反向。")
    sliding, drag = ("uphill", "downhill to the right") if uphill else ("downhill", "uphill to the left")
    return (correction + f"The block is sliding {sliding}. Kinetic friction acts along the ramp and opposes that sliding, "
            f"so the friction arrow points {drag}. If the block reverses its motion, friction reverses too.")


def done_event(data, result):
    event = {"event": "done", "result": result}
    if "selection" in data:
        event["requestId"] = data["selection"]["requestId"]
    return event


def local_chat(data):
    """Return the complete board event sequence, or None if a tutor is needed."""
    # In visual mode the model selects operations, including calculated sketches.
    if data.get("visuals") or not data.get("board") or object_question(data):
        return None
    if "selection" in data:
        selected = data["selection"]["objects"][0]
        answer = formula_explanation(data) if selected["type"] == "formula" else force_explanation(data)
        if answer:
            return [{"event": "delta", "text": answer, "expand": False},
                    done_event(data, {"answer": answer, "expand": False})]
        # A selected "draw this" must not redraw a subject from the last turn.
        data = dict(data, history=[])
    vectors = board_vectors(data)
    plot = vectors or board_plot(data)
    if not plot:
        return None
    events = [{"event": "delta", "text": plot["answer"], "expand": True}]
    for index, stroke in enumerate(plot["drawing"]):
        event = {"event": "stroke", "stroke": stroke}
        # Function plots store the curve behind ticks and axes. The live
        # board can trace it last without changing the saved layer order.
        if not vectors and index == 0 and stroke["type"] == "line":
            event["curve"] = True
        events.append(event)
    events.append(done_event(data, plot))
    return events


class Classroom:
    def __init__(self, planner, detailed=False):
        self.planner = planner
        self.detailed = detailed
        self.cache = OrderedDict()
        self.lock = threading.Condition()
        self.active = self.handoff = None

    def _claim(self, job):
        with self.lock:
            if job and self.active:
                if job.background and not self.active.background:
                    if self.active.identifier == job.identifier:
                        # The browser dispatched both requests but the matching
                        # chat reached the slot first. Defer this exact attempt.
                        return False
                    # Stop chat aborts fetch before the server sees the disconnect.
                    # Give its reader time to unwind before resuming the lesson.
                    foreground = self.active
                    self.lock.wait_for(lambda: self.active is not foreground, timeout=2)
                    if self.active is foreground and foreground.cancelled:
                        # An SSD restore owns the slot until its model API call
                        # returns. Do not fail the retry while it unwinds.
                        self.lock.wait_for(lambda: self.active is not foreground)
                elif (not job.background and self.active.background and not self.handoff
                      and self.active.identifier == job.identifier):
                    self.handoff = job
                    self.active.cancel()
                    # The cancelled owner transfers the slot in finally, even
                    # if it is still restoring a prefix before the first token.
                    self.lock.wait_for(lambda: self.active is job)
                    return True
            if not self.planner.slot.acquire(blocking=False):
                raise Busy("The model is busy. Please try again in a moment.")
            self.active = job
            return True

    def generate(self, kind, data, remote=None):
        if kind == "chat" and (events := local_chat(data)):
            yield from events
            return
        yield from self.generate_with_model(kind, data, remote)

    def generate_with_model(self, kind, data, remote=None, *, job=None, budget=None):
        detailed = self.detailed or remote is not None
        request = request_for(kind, data, detailed, hosted=remote is not None)
        selected = kind == "chat" and object_question(data)
        automatic = kind == "chat" and (data.get("visuals") or selected)
        if remote:
            if not data.get("sceneVersion") or data.get("ramp"):
                request["messages"][0]["content"] += api_instructions(kind, data, detailed)
            if kind == "lesson" or automatic:
                request["json_object"] = True
        # Earlier headings still govern duplicate-title validation even when
        # checked diagram history replaces them in the model input.
        headings = data["outline"] if data.get("checkedLines") else None
        # Bind the base limit once. A resumed stage can raise it for its own calls.
        cap = None
        if kind == "lesson" and isinstance(remote, RemoteModel) and remote.provider == "deepseek":
            remote = replace(remote, lesson_index=data["index"])
            cap = remote.output_limit
        limits = list(budget.counts.items()) if budget else []
        key = hashlib.sha256(encode([remote.identity if remote else None, request, headings, cap, limits])).digest()
        # Two retries for the same lesson and allowance can refer to different
        # drafts. Each needs fresh reviews, even if another retry succeeded.
        cacheable = kind != "chat" and not (budget and budget.retry_limit)
        if cacheable:
            with self.lock:
                hit = self.cache.get(key)
                if hit:
                    self.cache.move_to_end(key)
            if hit:
                result, evidence = hit
                yield {"event": "done", "result": result, "cached": True, **evidence}
                return
        if job and job.cancelled:
            return
        if not self._claim(job):
            yield {"event": "interrupted"}
            return
        result, trace = None, {}
        if cap is not None:
            trace["outputTokenCap"] = cap
        try:
            if job and job.cancelled:
                raise InterruptedError
            if self.planner.prefixes and not remote:
                profile = "slides" if data.get("sequential") else kind
                self.planner.prefixes.activate(profile)
                if job and job.cancelled:
                    raise InterruptedError
            if budget:
                def complete(req):
                    model = budget.for_call(remote, req)
                    trace["outputTokenCap"] = max(trace["outputTokenCap"], model.output_limit)
                    return model.complete(req)
            elif job:
                complete = lambda req: completion(req, self.planner.key, job)
            else:
                complete = remote.complete if remote else lambda req: completion(req, self.planner.key)
            if kind == "outline":
                result = yield from generate_outline(request, complete)
            elif kind == "lesson" and data.get("sequential"):
                slide = generate_slide(request, data, complete, detailed, remote, trace=trace, budget=budget)
                if data.get("sceneVersion") or data.get("svg") or data.get("ramp"):
                    result = yield from slide
                else:
                    from .calculation import review_legacy
                    pending = []
                    with closing(slide):
                        try:
                            while True:
                                pending.append(next(slide))
                        except StopIteration as end:
                            draft = end.value
                    checked = review_legacy(draft, data, request, complete, trace)
                    if checked is draft:
                        yield from pending
                    result = checked
            elif automatic:
                from ..engine.operations import generate
                result, corrections = generate(request, complete, chat=True, ramp="rampMotion" in data, trace=trace,
                                               selection=data if selected else None, source=data["question"],
                                               clarifications=data.get("clarifications", ()))
                if "expand" in result:
                    yield {"event": "delta", "text": result["answer"], "expand": result["expand"]}
                    for stroke in result.get("drawing", []):
                        yield {"event": "stroke", "stroke": stroke}
            elif kind == "chat":
                from ..engine.intent_verification import review_client
                from ..engine.response_review import CalculationRequired, clarify_missing, review, review_prose
                plot_question = data["question"] if request.get("grammar") == PLOT_GRAMMAR else ""
                context = dict(request, json_object=True) if remote else request
                read = review_client(context, complete)

                def checked_answer(answer, drawing=None):
                    from ..lean.runtime import display_text
                    if drawing is not None:
                        answer = display_text(data["question"], answer)
                        labels = [s["text"] for s in drawing if s["type"] == "text"]
                        if review_prose(data["question"], [answer, *labels], read, trace) == "missing":
                            from ..drawing.graphics import GraphError
                            raise GraphError(clarify_missing(data["question"], read, trace))
                        return answer
                    proposal = dict(op="answer", args=dict(answer=answer))
                    checked = review(proposal, data["question"], read, trace)
                    return display_text(data["question"], checked["args"]["answer"] if checked else answer)

                try:
                    with closing(complete(request)) as stream:
                        can_bind = data.get("board") and not plot_question
                        bindings = vector_bindings(data["question"]) if can_bind else ()
                        result = yield from generate_reply(stream, data.get("board"), plot_question=plot_question,
                                                           bindings=bindings, review_text=checked_answer)
                except CalculationRequired:
                    from ..engine.operations import calculation_proposal, confirmed_calculation
                    proposal = calculation_proposal(context, complete, data["question"], trace)
                    result = confirmed_calculation(proposal, data["question"], context, complete, trace,
                                                   chat=True, selection=None)
                    trace["corrections"] = 1
                    yield {"event": "delta", "text": result["answer"], "expand": result["expand"]}
                    for stroke in result.get("drawing", []):
                        yield {"event": "stroke", "stroke": stroke}
            else:
                text = ""
                stage = ""
                with closing(complete(request)) as stream:
                    for token, _ in stream:
                        if not token:
                            continue
                        text += token
                        if detailed and ":" in token:
                            fields = re.findall(r'"(layout|items|question|answer|example|scene)"\s*:', text)
                            if fields and fields[-1] != stage:
                                stage = fields[-1]
                                yield {"event": "stage", "field": stage}
                if not text.strip():
                    raise ValueError("Empty response.")
                raw = generated_json(text)
                if not isinstance(raw, dict) or raw.get("layout") != data["layout"]:
                    raise ValueError("Unexpected lesson layout.")
                from .calculation import review_legacy
                draft = parse_page(raw, data["focus"], detailed)
                checked = review_legacy(draft, data, request, complete, trace)
                for field in ("notes", "narrative"):
                    yield dict(event=field, text=checked[field])
                result = checked
        except (OSError, RuntimeError, ValueError):
            if not (job and job.cancelled):
                raise
        finally:
            with self.lock:
                cancelled = job and job.cancelled
                if not cancelled and cacheable and result is not None:
                    self.cache[key] = result, trace
                    if len(self.cache) > 64:
                        self.cache.popitem(last=False)
                # Keep the physical slot locked across a handoff so a racing
                # Draw or MCP request cannot slip ahead of the waiting tutor.
                self.active, self.handoff = self.handoff, None
                if not self.active:
                    self.planner.slot.release()
                self.lock.notify_all()
        if cancelled:
            if job.background:
                yield {"event": "interrupted"}
            return
        event = done_event(data, result)
        if automatic:
            event.update(corrections=corrections, **trace)
        elif kind == "chat":
            event.update(trace)
        elif kind == "lesson":
            event.update(trace)
        yield event
