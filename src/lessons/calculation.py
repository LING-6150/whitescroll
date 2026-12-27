"""One typed calculation per ordinary guided page, independent of illustrations."""
from fractions import Fraction

from ..lean import guards
from ..engine.confirmation import decimal_literals, supplied_literals
from ..engine.operation_spec import calculation_operations as operations, calculation_menu
from .lesson_validation import SlideError, lesson_text


def uses_call(data):
    return bool(data.get("sceneVersion") and not data.get("svg") and not data.get("ramp"))


def instructions():
    return """
You teach the requested topic by selecting a typed tool. Identify the task from topic
before considering the purpose of the current slide. Build a separate heading for each
page of the class. For Auto choose a slide_count from 3 to 12. Use only JSON.
Choose the calculation field BEFORE composing a lesson. It is required on every page.
When the topic asks for a numerical result, use the calculation format from the first
page. Use it again on each page that works with the quantities, including the review.
Never calculate in prose, supply computed operands or put an answer in a heading.
For a calculation keep the same opening fields through layout and imageCue if needed,
then end the JSON object with "calculation":{"op":"operation","args":{},"language":"code"}.
Use exactly the assigned header keys. Omit any top-level type or other metadata.
Set the code to zh for Chinese or en for English. Follow the requested teaching language,
otherwise use the language of the question. Provide only the original named inputs and their
units as required below. Preserve variable case and meaning across the class. Convert
each input to its named field unit, including any denominators. Never assign a derived
answer to an input field or use a heading to reinterpret a symbol. Include every
requested output. Omit steps, notes, example, question and answer. The selected
MCP tool supplies them. Prefer the applicable science formula over generic arithmetic.
For calculate use only the necessary steps, even on a review page. Step count is independent
of the page layout. Never pad a derivation with neutral operations or invented constants.
Keep the original quantities and their units whenever compatible.
For a qualitative page set calculation to null and complete the ordinary steps and
quiz. Explain general relationships without evaluated examples, ratios or scale factors,
including quantities written in words. When necessary quantities are missing,
end the header with "calculation":{"missing":"short question about the missing facts"}.
Ask for just those inputs without numbers. End the page there, omitting all lesson
prose and quiz fields. Do not substitute a result that can be calculated from a subset.
Never invent a value or change a divisor to make an operation possible.
Keep the complete worksheet on later pages. A different teaching focus does not change
the inputs or outputs. Never replace a worksheet with arithmetic on earlier page results.
For calculate, operands are JSON numbers from the topic (never quoted) or earlier result
IDs within the same call. A scalar answer has one unit. Use a named worksheet for
several requested quantities.
""" + calculation_menu(mode="calculation_cards")


def _cards(result, layout, zh, *, op=None):
    """Use actual tool lines for every channel, including every intermediate result."""
    if not result["steps"] and "before" not in result:
        # A guided page needs two cues. Keep the first one free of working,
        # operands and hints about the result, including in the narration.
        answer = result["answer"]
        question, note, ask, show = (
            ("揭晓答案之前，请先想一想，这道题的结果是什么？", "把你的预测和给出的最终结果进行比较。", "预测", "结果")
            if zh else ("What result do you expect before revealing the answer?",
                        "Compare your prediction with the final result.", "Predict", "Result"))
        reveal = ("现在揭晓答案，请和你的预测进行比较。" if zh else "Compare your prediction with the result. ")
        return dict(steps=[dict(say=question, label=ask, fact=question, icon="-"),
                           dict(say=reveal+answer, label=show, fact=answer, icon="-")],
                    notes=note, question=question, answer=answer, example=answer)
    lines = [*result["steps"], result["answer"]]
    if "before" in result:
        lines = [("原条件 " if zh else "Original ") + " · ".join(result["before"]),
                 ("新条件 " if zh else "Updated ") + " · ".join(lines)]
    # A comparison has two cards. Other layouts can use up to six.
    count = min(2 if layout == "compare" else 6, len(lines))
    groups = [" · ".join(lines[i*len(lines)//count:(i+1)*len(lines)//count]) for i in range(count)]
    if zh:
        note = "按顺序核对各步的运算、数值和单位。"
        question = "从给定条件出发，各步计算得到什么结果？"
        labels = ("计算", "结果")
    else:
        note = "Check the operations, values and units in order."
        question = "What does each step give from the supplied quantities?"
        labels = ("Working", "Result")
    if op == "series_dc":
        from ..subjects.science import series_principle
        note = series_principle(zh)
    if op == "study_reading":
        prompts = (("观察的时间段是多少？", "第一条轨迹从哪里出发，怎样运动？", "第二条轨迹从哪里出发，怎样运动？",
                    "最后两个位置相距多远？", "在这段时间内，两者何时何地相遇？") if zh else
                   ("Which time interval are we observing?", "Where does the first object start and how does it move?",
                    "Where does the second object start and how does it move?", "How far apart are the final positions?",
                    "When and where do the objects meet within the given interval?"))
        note = ("同一时刻位置相同时才相遇，请核对交点是否在指定的时间段内。" if zh else
                "A meeting requires equal positions at the same time. Check whether the crossing falls inside the interval.")
        return dict(steps=[dict(say=q, label=q, fact=value, icon="-")
                           for q, value in zip(prompts, lines, strict=True)],
                    notes=note, question=prompts[-1], answer=result["answer"], example=" · ".join(lines))
    steps = []
    for i, group in enumerate(groups, 1):
        label = labels[1] if i == count else f"{labels[0]} {i}"
        if op == "series_dc" and layout == "recall" and i == count:
            say = note
        elif layout == "recall":
            say = f"你能复现第 {i} 步的运算并解释结果吗？" if zh else f"Can you reconstruct step {i} and explain its result?"
        else:
            say = (f"请核对第 {i} 步的运算结果和单位，{group}。" if zh else
                   f"Check the values in step {i}. {group}.")
        steps.append(dict(say=say, label=label, fact=group, icon="-"))
    working = " · ".join(lines)
    return dict(steps=steps, notes=note, question=question, answer=working, example=working)


def check_prose(raw, topic):
    """A qualitative page can quote supplied data, never introduce new numerical results."""
    fields = [raw.get(k) for k in ("title", "notes", "question", "answer", "example", "narrative")]
    fields.extend(value for pair in raw["items"] for value in pair)
    if not supplied_literals(topic, fields):
        raise SlideError("A qualitative page added quantities. Use a calculation tool with the original inputs.")


class MissingInputs(SlideError):
    """A model's request for more data still needs independent confirmation."""


HEADER = {"slide_count", "title", "layout", "scene", "imageCue"}


def clarify_page(raw, data, request, complete, trace):
    """Clarify complete declarations only. Broken JSON and invalid calls stay failures."""
    from ..engine.completeness import clarify_format
    from ..subjects.calculations import TEXT_FORMATS
    if not isinstance(raw, dict) or "layout" not in raw:
        return raw
    domains = {("layout",): [data["layout"]]}
    call = raw.get("calculation")
    keep = None
    prose = ["steps", "notes", "question", "answer", "example"]
    if uses_call(data) and not guards.selection(list(raw), ["calculation"]):
        # Recover a missing declaration only from an otherwise complete page.
        # Ask from the original task, without disclosing any draft answer.
        if (not guards.selection(list(raw), prose[:-1])
                or not guards.selection(sorted(HEADER) + prose, list(raw))
                or not isinstance(raw["steps"], list) or not raw["steps"]
                or not all(isinstance(raw[k], str) and raw[k].strip() for k in prose[1:-1])):
            raise SlideError("Incomplete lesson page without a tool decision.")
        if trace is not None:
            trace.setdefault("formatClarifications", []).append(["calculation"])
        decision = plan_review(data, request, complete, trace)
        if decision:
            raw = {k:v for k,v in raw.items() if k in HEADER}
            call = decision["calculation"]
        raw = dict(raw, calculation=call)
    # An omitted presentation language leaves the tool and arguments intact.
    # Only a complete registered operation may request a blind language reading.
    missing_language = (uses_call(data) and isinstance(call, dict)
                        and guards.same_rows(list(call), ["op", "args"])
                        and isinstance(call["op"], str) and isinstance(call["args"], dict)
                        and guards.selection(list(operations("calculation_cards")), [call["op"]]))
    if isinstance(call, dict) and (missing_language or set(call) in ({"op", "args", "language"}, {"missing"})):
        if "missing" in call:
            # A complete question can have extra page fields. Never repair its content here.
            missing_question(call)
        else:
            if not isinstance(call["op"], str) or not isinstance(call["args"], dict):
                return raw
            domains[("calculation","language")] = ("en", "zh")
            if call["op"] == "calculate":
                domains[("calculation","args","format")] = TEXT_FORMATS
        keep = [key for key in raw if key in HEADER or key == "calculation"]
        if not guards.selection(keep + prose, list(raw)):
            # Confirm the retained field names below. Do not silently drop an
            # unknown declaration or reinterpret a request for missing inputs.
            extras = [k for k in raw if k not in keep and k not in prose]
            tag = raw.get("type")
            if (not uses_call(data) or call.get("op") not in operations("calculation_cards")
                    or not isinstance(tag, str) or len(tag) > 64
                    or not guards.redundant_tag(extras, [tag], ["calculation"])):
                raise SlideError("Unexpected fields on a calculation page.")
        language = ("calculation", "language")
        if missing_language or (language in domains and isinstance(call["language"], str)
                and guards.selection(list(domains[language]), [call["language"]])):
            from ..engine.intent_verification import review_client
            from ..engine.response_review import requested_language
            expected = requested_language(data["topic"], call, review_client(request, complete))
            if not guards.selection(list(domains[language]), [expected]):
                raise SlideError("Choose a supported calculation language.")
            if missing_language:
                raw = dict(raw, calculation=dict(call, language=expected))
                if trace is not None:
                    trace.setdefault("formatClarifications", []).append(["calculation.language"])
            # A valid code can still disagree with the source. The same bounded
            # format clarification must confirm the assignment before any change.
            domains[language] = (expected,)
    return clarify_format(raw, domains, data["topic"], request, complete, trace, keep=keep)


def missing_question(call):
    question = lesson_text(call["missing"], 160)
    if any(decimal_literals(question)):
        raise SlideError("Supply the missing quantities before calculating.")
    return question


def take_call(raw):
    """Remove the typed decision before preparing any prose or heading."""
    if not isinstance(raw, dict) or "calculation" not in raw:
        raise SlideError("Declare a calculation tool or explicitly choose a qualitative page.")
    call = raw.pop("calculation")
    if call is None:
        return None
    if isinstance(call, dict) and set(call) == {"missing"}:
        if raw.keys() - HEADER:
            raise SlideError("Supply the missing quantities before calculating.")
        raise MissingInputs(missing_question(call))
    if (not isinstance(call, dict) or set(call) != {"op", "args", "language"}
            or not isinstance(call["op"], str) or not isinstance(call["args"], dict)
            or call["language"] not in ("en", "zh")
            or raw.keys() - HEADER):
        raise SlideError("Supply only the calculation inputs and page header.")
    return call


def request_call(request, complete, topic, trace, language, *, measured=False):
    from ..engine.operations import calculation_proposal
    if language not in ("en", "zh"):
        raise SlideError("Choose a supported calculation language.")
    mode = "measured_review" if measured else "calculation_cards"
    proposal = calculation_proposal(request, complete, topic, trace, mode=mode)
    return proposal["title"], dict(op=proposal["op"], args=proposal["args"], language=language)


def review_diagram(data):
    """Only the previous study bound to the complete step history can supply visual context."""
    if data.get("pastSteps") and data["layout"] == "recall":
        return data.get("priorStudy")


def measured_review(study):
    from ..subjects.science import MEASURED
    return study["op"] in MEASURED


def confirm_review(study, op, args):
    """Project shared measurement roles into the existing Lean equality and selection rules."""
    from ..drawing.figures import secant_data
    from ..engine.confirmation import same_facts
    from ..subjects.science import QUANTITIES, series_path

    kind, prior = study["op"], study["args"]

    def exact(value):
        return str(Fraction(str(value)))

    if kind == op and op in QUANTITIES:
        def quantities(values):
            return [(key, exact(values[key])) for key in QUANTITIES[op]]
        agrees = same_facts(quantities(prior), quantities(args))
    elif kind == "circuit" and op == "series_dc":
        path = series_path(prior)
        if not path:
            raise SlideError("The review requires a measured closed series circuit.")
        agrees = guards.ordered_rows([exact(prior["volts"]), *(exact(prior["ohms"][k]) for k in path)],
                                     [exact(args["volts"]), *map(exact, args["ohms"])])
    elif kind == "secant" and {"x1", "y1", "x2", "y2"} <= args.keys():
        curve = secant_data(prior)

        def pair(x, y, u, v):
            # Swapping endpoints preserves the line. Keep each coordinate pair intact.
            return ";".join(sorted((f"{exact(x)},{exact(y)}", f"{exact(u)},{exact(v)}")))

        pairs = [pair(curve.anchor, curve.value(curve.anchor), x, curve.value(x))
                 for x, _, _ in curve.lines]
        agrees = guards.selection(pairs, [pair(args["x1"], args["y1"], args["x2"], args["y2"])])
    elif measured_review(study):
        raise SlideError("The calculation does not bind the diagram's measured inputs.")
    else:
        return  # A qualitative drawing supplies no measurement roles.
    if not agrees:
        raise SlideError("The review inputs disagree with the preceding diagram.")


def plan_review(data, request, complete, trace):
    """Separate the closing quiz's tool decision from any earlier diagram or answer."""
    from ..engine.intent_verification import review_client
    from ..engine.response_review import clarify_missing, source_decision
    topic = data["topic"]
    read = review_client(request, complete)
    decision = source_decision(topic, read, trace)
    kind = decision["calculation"]
    if kind == "missing":
        raise MissingInputs(clarify_missing(topic, read, trace))
    if kind == "qualitative":
        return None  # The completed prose still requires independent review.
    prior = review_diagram(data)
    if prior and prior["op"] == "trajectories":
        # The closing page has no diagram. Keep the original time window and
        # ask for a fresh reading of the givens before using the bound study.
        title = data.get("focus") or distinct_heading(data, request, complete)
        return dict(layout=data["layout"], title=title,
                    calculation=dict(op="study_reading", args={}, language=decision["language"]))
    title, call = request_call(request, complete, topic, trace, decision["language"],
                               measured=bool(prior and measured_review(prior)))
    return dict(layout=data["layout"], title=title, calculation=call)


def distinct_heading(data, request, complete):
    """Request one heading for the assigned teaching purpose, excluding all prior titles."""
    from ..engine.completeness import Missing
    from .lesson_validation import titles
    previous = data["outline"]
    gaps = Missing()
    gaps.add(("title",), "A new descriptive heading in the topic's language, up to 90 characters. "
             "Name the teaching action for this page and the concept it applies to. Exclude every "
             "title in previous. Omit page numbers, measurements, computed answers and formulas.")
    context = dict(topic=data["topic"], layout=data["layout"], previous=previous)
    if data.get("purpose"):
        context["purpose"] = data["purpose"]
    header = gaps.fill({}, request, complete, context)
    return titles([*previous, header["title"]], len(previous)+1)[-1]


def _replace_prose(raw, title, data, request, complete):
    """Keep page structure and metadata immutable. Request only the textual fields."""
    from copy import deepcopy
    from ..engine.completeness import Missing

    rows = raw.get("steps")
    if not isinstance(rows, list) or not 2 <= len(rows) <= 6:
        raise SlideError("Expected complete qualitative steps.")
    recall = data["layout"] == "recall"
    speech = "spoken question" if recall else "spoken sentence"
    step_fields = dict(say=f"{speech}, 24 to 85 characters", label="short caption", fact="brief explanation")
    fields = dict(notes="summary, 12 to 220 characters", example="concrete nonnumerical situation",
                  question="conceptual question", answer="brief reason")
    shape = {k:v for k,v in fields.items() if k in raw}
    shape["steps"] = []
    for row in rows:
        if not isinstance(row, dict) or "say" not in row:
            raise SlideError("Expected complete qualitative steps.")
        shape["steps"].append({k:v for k,v in step_fields.items() if k in row})

    gaps = Missing(instruction=(
        "The previous draft included an unrequested computation. Create a fresh qualitative "
        "explanation in the requested language. Discuss causes and directions of change only. "
        "Exclude numerical illustrations, fractions, ratios and comparisons by specific factors "
        "even when spelled out. This includes the quiz and all card text. "
        f"Inside value1 include exactly {', '.join(shape)}. Use a nonnumerical illustration "
        f"for any example. Supply exactly {len(rows)} steps with the fields shown in shape. "
        "Keep the sentences short and give each step a distinct purpose."))
    gaps.add(("prose",), dict(type="object", shape=shape))
    context = dict(request=data["topic"], title=title, layout=data["layout"])
    prose = gaps.fill({}, request, complete, context)["prose"]
    if (not isinstance(prose, dict) or not guards.same_rows(list(shape), list(prose))
            or not isinstance(prose["steps"], list) or len(prose["steps"]) != len(rows)):
        raise SlideError("Preserve the qualitative page fields and step count.")
    fixed = deepcopy(raw)
    for row, expected, update in zip(fixed["steps"], shape["steps"], prose.pop("steps")):
        if not isinstance(update, dict) or not guards.same_rows(list(expected), list(update)):
            raise SlideError("Preserve the qualitative step fields.")
        for key, value in update.items():
            row[key] = lesson_text(value, {"say":178, "label":80, "fact":210}[key])
    for key, value in prose.items():
        fixed[key] = lesson_text(value, {"notes":220, "example":420, "answer":250, "question":250}[key])
    return fixed


def review_page(raw, title, data, request, complete, trace):
    """Resolve a conflict once, without publishing any part of a rejected draft."""
    from ..engine.intent_verification import ProseConflict
    from ..engine.response_review import CalculationRequired

    topic = data["topic"]
    try:
        return check_draft(raw, title, topic, request, complete, trace, route=False)
    except (ProseConflict, CalculationRequired) as exc:
        if trace is not None:
            trace["rejectedProse"] = trace.get("qualitativeChecks", type(exc).__name__)

    # A calculation can be required by the task, or introduced only by the draft.
    # Read the source without the draft before selecting either operation.
    decision = plan_review(data, request, complete, trace)
    if decision:
        for key in raw.keys() - HEADER:
            del raw[key]
        return decision["calculation"]

    if trace is not None:
        trace["proseClarifications"] = 1
    fixed = _replace_prose(raw, title, data, request, complete)
    check_draft(fixed, title, topic, request, complete, trace, route=False)
    raw.update(fixed)


def check_draft(raw, title, topic, request, complete, trace, missing=None, *, route=True):
    """Independently classify the final page, including repaired text and the quiz."""
    from ..engine.intent_verification import confirm_qualitative, review_client
    from ..engine.response_review import CalculationRequired, clarify_missing, review_prose

    def texts(value):
        if isinstance(value, str):
            yield value
        elif isinstance(value, dict):
            for key, item in value.items():
                if key not in ("layout", "icon", "title"):
                    yield from texts(item)
        elif isinstance(value, list):
            for item in value:
                yield from texts(item)

    try:
        visible = [str(missing)] if missing else [title, *texts(raw)]
        verdict = review_prose(topic, visible, review_client(request, complete), trace,
                               missing=missing is not None, lesson=True)
    except CalculationRequired as need:
        if not route:
            raise
        _, call = request_call(request, complete, topic, trace, need.language)
        for key in raw.keys() - HEADER:
            del raw[key]
        return call
    if verdict == "missing":
        raise MissingInputs(clarify_missing(topic, review_client(request, complete), trace))
    if missing or verdict != "qualitative":
        raise SlideError("The independent check could not confirm a complete qualitative page.")
    confirm_qualitative(topic, visible, review_client(request, complete), trace)


def track_reading(study, title, language, trace):
    from ..mcp_tools import TOOLS
    args = dict(study=study, target="pair", language=language)
    result = TOOLS["measure_study"].call(dict(op="study_reading", title=title, args=args))
    if trace is not None:
        trace.update(tool="measure_study", operation="study_reading", calculation=dict(inputs=args, result=result))
    return result


def checked_call(call, data, title, request, complete, trace, *, fixed_layout=False, measured=False):
    """Use the same registered tool and independent readings for cards and measured worksheets."""
    from ..engine.completeness import bind_targets, clarify_format, clarify_worksheet, scalar_targets
    from ..engine.intent_verification import review_statement
    from ..mcp_tools import CALCULATION_TOOLS, OPERATION_TOOLS, TOOLS
    op, args = call["op"], call["args"]
    tool = OPERATION_TOOLS.get(op)
    if tool == "measure_study":
        from . import lesson_evidence, page_requirements
        prior = review_diagram(data)
        if measured or args or not prior or prior["op"] != "trajectories" or prior["version"] != data["index"]:
            raise SlideError("This review requires the previous pair of trajectories, unchanged.")
        contract = dict(page=data["index"] + 1, op=prior["op"])
        witness = lesson_evidence.review_inputs(contract, ["motion"], data, complete)
        contract = page_requirements.validate(dict(contract, **witness), data)
        page_requirements.verify_motion(contract, prior["args"])
        return track_reading(prior, title, call["language"], trace)
    if not tool or not guards.selection(list(CALCULATION_TOOLS), [tool]):
        raise SlideError("Choose a registered calculation tool.")
    try:
        prior = None if measured else review_diagram(data)
        if not measured and not prior:
            op, args = clarify_worksheet(op, args, data["topic"], request, complete, trace)
        formats = ()
        if op == "calculate":
            # Fixed-layout and older clients can reach the binder without a page envelope.
            from ..subjects.calculations import TEXT_FORMATS
            original = args
            args = clarify_format(args, {("format",): TEXT_FORMATS}, data["topic"], request, complete, trace)
            if args is original:
                formats = TEXT_FORMATS
        proposal = dict(op=op, title=title, args=args)
        result = TOOLS[tool].call(proposal)
        targets = []
        if op == "calculate" and not measured and not prior and request.get("json_object"):
            targets = scalar_targets(args, data["topic"], request, complete, trace)
            if targets:
                from ..engine.operations import calculation_proposal
                candidate = calculation_proposal(request, complete, data["topic"], trace,
                                                 mode="calculation_cards", multiple=True)
                op, args = candidate["op"], candidate["args"]
                tool = OPERATION_TOOLS[op]
                if tool not in CALCULATION_TOOLS:
                    raise SlideError("A registered worksheet is required.")
                proposal = dict(op=op, title=title, args=args)
                formats = ()
                result = TOOLS[tool].call(proposal)

        def presentation(checked):
            cards = _cards(checked, data["layout"], call["language"] == "zh", op=op)
            page = dict(layout=data["layout"], count=len(cards["steps"]))
            if op == "series_dc":
                page["principle"] = cards["notes"]
            if prior:
                page["previousDiagram"] = prior
                if prior["op"] == "circuit" and op == "series_dc":
                    from ..subjects.science import series_path
                    page["orderedDropLabels"] = series_path(prior["args"])
            return page

        result = review_statement(proposal, data["topic"], request, complete, trace, lesson=True,
                                  result=result, formats=formats, teaching_language=call["language"],
                                  bound_inputs=bool(measured or prior),
                                  cards=presentation if fixed_layout or prior or op == "series_dc" else None)
        args = proposal["args"]
        if targets:
            bind_targets(targets, proposal, result, data["topic"], request, complete, trace)
            call.update(op=op, args=args)
            if trace is not None:
                trace.setdefault("repaired", []).append("calculation")
        if prior:
            confirm_review(prior, op, args)
            if "outputs" in prior and not guards.ordered_rows(
                    prior["outputs"], [row["symbol"] for row in result.get("readings", [])]):
                raise SlideError("The review changed the requested worksheet outputs.")
        if op == call["op"] and args is not call["args"]:
            call["args"] = args
    except (ValueError, ArithmeticError) as exc:
        raise SlideError(str(exc)) from None
    if trace is not None:
        trace.update(tool=tool, operation=op, calculation=dict(inputs=args, result=result))
    return result


def bind(raw, call, data, title, request, complete, trace, *, fixed_layout=False):
    """Publish only the result of a validated call with a confirmed statement."""
    result = checked_call(call, data, title, request, complete, trace, fixed_layout=fixed_layout)
    raw.update(_cards(result, data["layout"], call["language"] == "zh", op=call["op"]))


def review_legacy(page, data, request, complete, trace):
    """Older clients supply neither a decision nor a scene contract. Check the parsed page."""
    from .lesson_validation import parse_page, unpack_steps
    title = page["plan"]["title"]
    raw = dict(page, layout=data["layout"])
    call = check_draft(raw, title, data["topic"], request, complete, trace)
    if call is None:
        return page
    raw.pop("slide_count", None)
    bind(raw, call, data, title, request, complete, trace)
    steps, _ = unpack_steps(raw, False)
    raw["items"] = [pair[:2] for pair in raw["items"]]
    checked = parse_page(raw, title, True, image="scene" in page, review_steps=steps)
    if data.get("sequential"):
        checked.update(slide_count=page["slide_count"], icons=[None] * len(steps))
        if data.get("guided"):
            checked["steps"] = steps
    return checked
