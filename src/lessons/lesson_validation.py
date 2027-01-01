"""Validate lesson requests, board selections, and generated slides."""
import re

from .. import lesson_diagnostics as diagnostics
from ..drawing.drawing_commands import step_drawings
from ..planner import clarification_turns, clean, validate, verbatim
from ..drawing.vectors import ramp_inputs
from ..lean.guards import SELECTABLE_KINDS, STEP_VIEWS, object_kind


COUNT = 10  # Earlier saved classes and clients without a slide count.
LEVELS = ("Beginner", "Intermediate", "Advanced")
# Give successive sections different teaching jobs even when a small model
# would otherwise repeat a mind map for every page.
_SECTIONS = (
    ("opening", "spotlight", "Start from a real problem. Show three important features of the subject."),
    ("terms", "table", "Define three essential terms. Show how each one explains part of the opening situation."),
    ("mechanism", "flow", "Trace how this works in three ordered steps."),
    ("comparison", "compare", "Name two cases in the title. Label item one with the first case and item two with the second. Compare the same property of both."),
    ("worked", "timeline", "Follow a specific example from start to finish. Label three milestones in order."),
    ("application", "map", "Connect the idea to a familiar practical application."),
    ("misconception", "compare", "Contrast a common misconception with the correct explanation."),
    ("practice", "flow", "Guide the learner through an applied problem, showing the reasoning."),
    ("prediction", "spotlight", "Ask the learner to predict what happens when a condition changes."),
    ("recall", "recall", "Return to the opening problem. Use three short review questions as labels, with answers as facts."),
    ("conditions", "table", "Examine three conditions that affect the mechanism and explain what changes in each case."),
    ("transfer", "map", "Transfer the method to a new setting. Connect three decisions to their consequences."),
)
SECTIONS = tuple((layout, purpose) for _, layout, purpose in _SECTIONS)
# Request a different view for each teaching goal, even for repeated layouts.
# The default uses library graphics alone for vocabulary, correction, practice and recall.
VIEWS = (
    "Show the opening problem in its real setting with three visible features.",
    "Show a close-up with the three named parts or examples clearly separated.",
    "Expose the mechanism in a cutaway or a path from input to output.",
    "Name and depict both cases side by side, first on the left. Use distinct observable features, not ambiguous symbols.",
    "Show the outcome of the worked example with a visible trace of its earlier stages.",
    "Show the idea in use in an everyday setting, with the key object in the foreground.",
    "Show the correct behavior and its observable evidence. Avoid illustrating the misconception.",
    "Show the problem setup with the relevant objects in their starting positions.",
    "Zoom in on the changed condition before the outcome. Leave the prediction open.",
    "Revisit the opening situation from a fresh viewpoint. Give a visual clue without revealing answers.",
    "Show the same subject under three visibly different conditions.",
    "Show a new setting in which the same method solves a different problem.",
)
ILLUSTRATED = {0, 2, 3, 4, 5, 8}

# Indices into SECTIONS and VIEWS. Keep the opening, mechanism and final
# recall even in a short class. Longer classes add conditions and transfer.
SEQUENCES = {
    3: (0, 2, 9),
    4: (0, 2, 4, 9),
    5: (0, 1, 2, 4, 9),
    6: (0, 1, 2, 4, 7, 9),
    7: (0, 1, 2, 3, 4, 7, 9),
    8: (0, 1, 2, 3, 4, 5, 7, 9),
    9: (0, 1, 2, 3, 4, 5, 7, 8, 9),
    10: tuple(range(10)),
    11: (0, 1, 2, 10, 3, 4, 5, 6, 7, 8, 9),
    12: (0, 1, 2, 10, 3, 4, 5, 6, 7, 11, 8, 9),
}
MIN_SLIDES, MAX_SLIDES = min(SEQUENCES), max(SEQUENCES)


def slide_count(value):
    if type(value) is not int or value not in SEQUENCES:
        raise ValueError(f"Expected a slide count from {MIN_SLIDES} to {MAX_SLIDES}.")
    return value


class SlideError(ValueError):
    """A safe slide validation message. Never include model output."""


def titles(values, expected=COUNT):
    if not isinstance(values, list) or len(values) != expected:
        raise ValueError("Unexpected number of page titles.")
    result = []
    for value in values:
        name = clean(value, 90).strip(" :：")
        name = re.sub(r"^(?:title|heading|section|page|标题|章节)\s*\d*\s*[:：]\s*", "", name, flags=re.I)
        if not name or re.fullmatch(
                r"(?:(?:page|section|lesson|chapter|slide|topic|part)?[\s_-]*(?:title|heading)?|"
                r"第?\d*[页章节课]?标题|第?\d+[页章节课])[\s_#.:：-]*\d*[\s.]*", name, re.I):
            raise ValueError("The outline needs descriptive section headings.")
        result.append(name)
    if len({t.casefold() for t in result}) != expected:
        raise ValueError("The outline repeated a title. Try a more specific topic.")
    return result


SQUARE_STEPS = {
    "step-1": {"line": "y = x² − 4x + 3", "linear": "− 4x"},
    "step-2": {"line": "y = x² − 4x + 4 − 4 + 3", "add": "+ 4", "subtract": "− 4"},
    "step-3": {"line": "y = (x − 2)² − 1", "square": "(x − 2)²", "constant": "− 1"},
}


OBJECT_TYPES = SELECTABLE_KINDS


def object_question(data):
    return data.get("selection", {}).get("kind") == "object"


def normalize_object(value):
    request_id = value.get("requestId")
    objects = value.get("objects")
    if (value.keys() - {"kind", "requestId", "objects", "step", "basis", "markIndex"}
            or not isinstance(request_id, str)
            or not re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", request_id, re.I)
            or not isinstance(objects, list) or len(objects) != 1 or not isinstance(objects[0], dict)):
        raise ValueError("Invalid object selection.")
    obj = objects[0]
    if (obj.keys() - {"type", "label", "detail", "related", "highlightedLinks"}
            or not isinstance(obj.get("type"), str) or not object_kind(["selection"], [obj["type"]])):
        raise ValueError("Invalid selected object.")
    selected = {"type": obj["type"], "label": clean(obj.get("label"), 160)}
    if "detail" in obj:
        selected["detail"] = clean(obj["detail"], 320, True)
    if "related" in obj:
        related = obj["related"]
        if not isinstance(related, list) or len(related) > 4:
            raise ValueError("Expected up to four related labels.")
        selected["related"] = [clean(label, 120) for label in related]
    if "highlightedLinks" in obj:
        links = obj["highlightedLinks"]
        if (not isinstance(links, list) or not 1 <= len(links) <= 8 or any(
                not isinstance(edge, dict) or edge.keys() not in ({"from","to"}, {"from","to","label"})
                for edge in links)):
            raise ValueError("Expected up to eight visible directed connections.")
        selected["highlightedLinks"] = [
            {k: verbatim(v, 24 if k == "label" else 64) for k,v in edge.items()} for edge in links]
    result = {"kind": "object", "requestId": request_id, "objects": [selected]}
    if "markIndex" in value:
        i = value["markIndex"]
        if type(i) is not int or not 0 <= i < 64 or "basis" in value:
            raise ValueError("Invalid selected study mark.")
        result["markIndex"] = i
    if "basis" in value:
        if value["basis"] not in ("concept", "student") or "step" in value or selected.keys() - {"type", "label"}:
            raise ValueError("Invalid source for the object question.")
        result["basis"] = value["basis"]
    if "step" in value:
        result["step"] = clean(value["step"], 320)
    return result


def normalize_selection(value):
    """Keep ordinary object references separate from the two guided selections."""
    if isinstance(value, dict) and value.get("kind") == "object":
        return normalize_object(value)
    if not isinstance(value, dict) or value.keys() != {
            "pageId", "stepId", "selectedIds", "revision", "requestId", "objects"}:
        raise ValueError("Invalid board selection.")
    objects = value["objects"]
    if (not isinstance(objects, list) or len(objects) not in (1, 2)
            or not all(isinstance(obj, dict) for obj in objects)):
        raise ValueError("Invalid selected objects.")
    ids = (value["pageId"], value["revision"], value["requestId"], *(obj.get("id") for obj in objects))
    if (not all(isinstance(i, str) and re.fullmatch(r"[A-Za-z0-9_.:-]{1,100}", i) for i in ids)
            or value["selectedIds"] != [objects[0]["id"]]):
        raise ValueError("Invalid selection identifiers.")
    if len(objects) == 1:
        formula = objects[0]
        step = value["stepId"]
        if (formula.keys() != {"id", "type", "label", "expression", "part"} or formula["type"] != "formula"
                or not isinstance(step, str) or step not in SQUARE_STEPS
                or not isinstance(formula["part"], str) or formula["part"] not in SQUARE_STEPS[step]
                or formula["expression"] != SQUARE_STEPS[step]["line"]
                or formula["label"] != SQUARE_STEPS[step][formula["part"]]):
            raise ValueError("Invalid formula selection.")
        return value
    arrow, card = objects
    if (arrow.keys() != {"id", "type", "label", "points"}
            or arrow["type"] != "arrow" or arrow["label"] not in ("Weight", "Normal", "Friction")
            or card.keys() != {"id", "type", "text", "detail"}
            or card["type"] != "card"):
        raise ValueError("Invalid force arrow or card.")
    if (arrow["id"] == card["id"]
            or value["stepId"] != ("step-3" if arrow["label"] == "Friction" else "step-2")):
        raise ValueError("Invalid selection identifiers.")
    points = arrow["points"]
    if (not isinstance(points, list) or len(points) != 4
            or not all(type(n) in (int, float) and -1_000_000 <= n <= 1_000_000 for n in points)
            or points[:2] == points[2:]):
        raise ValueError("Invalid force vector.")
    card = dict(card, text=clean(card["text"], 100), detail=clean(card["detail"], 300, True))
    return dict(value, objects=[arrow, card])


def normalize_request(kind, data):
    if not isinstance(data, dict) or data.get("level") not in LEVELS:
        raise ValueError("Choose a class level.")
    # A guided topic can include verbatim text to annotate, including repeated spaces.
    topic = verbatim if kind == "chat" or (kind == "lesson" and data.get("sceneVersion")) else clean
    base = {"topic": topic(data.get("topic"), 200), "level": data["level"]}
    if "priorQuestions" in data:
        questions = data["priorQuestions"]
        if (kind != "lesson" or data.get("sequential") is not True or data.get("svg")
                or not isinstance(questions, list) or not questions
                or len(questions) != data.get("index") or len(questions) >= MAX_SLIDES
                or not isinstance(data.get("stepHistory"), list) or len(data["stepHistory"]) != len(questions)):
            raise ValueError("Include one quiz per completed ordinary lesson in order.")
        base["priorQuestions"] = [clean(question, 250) for question in questions]
    if "lessonIndex" in data and (kind != "chat" or "stepHistory" not in data):
        raise ValueError("A current lesson index requires board chat and its public steps.")
    if "stepHistory" in data and kind != "chat" and (kind != "lesson" or data.get("sequential") is not True):
        raise ValueError("Step history requires a guided lesson or board chat.")
    if type(data.get("visuals", False)) is not bool:
        raise ValueError("Use a boolean visual selection option.")
    if data.get("visuals"):
        if kind != "chat" or data.get("board") is not True or "selection" in data:
            raise ValueError("Visual selection requires ordinary board chat.")
        base["visuals"] = True
    if "rampMotion" in data:
        if not base.get("visuals") or data["rampMotion"] not in ("up", "down"):
            raise ValueError("Invalid ramp motion.")
        base["rampMotion"] = data["rampMotion"]
    if "squareGraph" in data:
        graph = data["squareGraph"]
        if (kind != "chat" or data.get("board") is not True or not isinstance(graph, dict)
                or set(graph) != {"h", "k"} or any(type(n) is not int or abs(n) > 5 for n in graph.values())):
            raise ValueError("Use integer graph parameters from -5 to 5 in board chat.")
        base["squareGraph"] = graph
    if "selection" in data:
        if kind != "chat" or data.get("board") is not True:
            raise ValueError("Selections require board chat.")
        base["selection"] = normalize_selection(data["selection"])
        if base["selection"].get("basis") == "student":
            clean(data.get("context"), 600)
    if kind == "chat" and "stepHistory" in data:
        if data.get("board") is not True or base.get("selection", {}).get("basis"):
            raise ValueError("Only a question about this board can include lesson steps.")
        from .lesson_history import tutor_history
        base["lessonState"] = tutor_history(data["stepHistory"], data.get("lessonIndex"), MAX_SLIDES)
    if "markIndex" in base.get("selection", {}):
        from .study import playback
        state = base.get("lessonState", {}).get("currentStudy")
        if not state:
            raise ValueError("Study selection requires the complete current page.")
        boundaries = [s["strokes"] for s in data["stepHistory"][-1]["steps"]]
        marks = playback(state, state["version"], boundaries=boundaries)
        i = base["selection"].pop("markIndex")
        if i >= len(marks):
            raise ValueError("Selected mark is outside the current study.")
        target = marks[i].get("owner") or marks[i].get("id")
        from ..subjects.science import MEASURED
        if target and state["op"] in MEASURED:
            base["selection"]["target"] = target
    if kind == "outline":
        return base
    if kind == "lesson":
        index = data.get("index")
        count = data.get("slide_count", COUNT)
        if count == "auto":
            if data.get("sequential") is not True or index != 0 or data.get("outline") != []:
                raise ValueError("Choose a class length only on a new opening slide.")
            sequence = (0,)
        else:
            sequence = SEQUENCES[slide_count(count)]
        if type(index) is not int or not 0 <= index < len(sequence):
            raise ValueError("Unknown class page.")
        role = sequence[index]
        layout, purpose = SECTIONS[role]
        if data.get("sequential") is True:
            # New classes send only committed titles. Saved classes may already
            # have a complete outline, which remains authoritative on resume.
            values = data.get("outline")
            if not isinstance(values, list) or len(values) not in (index, count):
                raise ValueError("Out-of-order section.")
            outline = titles(values, len(values))
            if type(data.get("guided", False)) is not bool:
                raise ValueError("Use a boolean guided option.")
            if data.get("guided"):
                base["guided"] = True
            if "sceneVersion" in data:
                if not data.get("guided") or type(data["sceneVersion"]) is not int or data["sceneVersion"] != 1:
                    raise ValueError("Expected guided scene version 1.")
                base["sceneVersion"] = 1
            if "priorStudy" in data:
                if not base.get("sceneVersion") or data.get("svg") is not True:
                    raise ValueError("A prior study requires guided SVG scenes.")
                from .study import snapshot
                base["priorStudy"] = snapshot(data["priorStudy"], index)
            svg = data.get("svg", False)
            images = data.get("images", "none" if svg else "visual")
            if type(svg) is not bool or svg and images != "none":
                raise ValueError("Use a boolean svg option with images set to none.")
            if images not in ("none", "spotlight", "visual", "all"):
                raise ValueError("Unknown illustration setting.")
            illustrate = (images == "all" or (images == "visual" and role in ILLUSTRATED)
                          or (images == "spotlight" and layout == "spotlight"))
            if "stepHistory" in data:
                if not base.get("sceneVersion"):
                    raise ValueError("Step history requires guided scene version 1.")
                from .lesson_history import summarize
                base.update(summarize(data["stepHistory"], index, svg, base.get("priorStudy")))
                if layout == "recall" and base.get("priorQuestions"):
                    purpose = ("Apply ideas from the opening to a new situation. Ask short conceptual "
                               "questions about distinct earlier ideas. Give reasons in the card facts. "
                               "Make the final quiz a different inference from every card and prior quiz.")
            # Keep the opening and previous notes for narrative continuity and older clients.
            opening = clean(data.get("opening", ""), 240, True) if index else ""
            previous = clean(data.get("previous", ""), 220, True) if index else ""
            # Leave the final self-test free of visual hints to the answers.
            if role in (0, 2) and (inputs := ramp_inputs(base["topic"])):
                # Neither provider supplies pixels for measured forces. A diagram is
                # reserved here before either a scene or a partial stroke can stream.
                base["ramp"] = inputs
                illustrate = False
            elif svg and layout != "recall":
                base["svg"] = True
                prior = base.get("priorStudy")
                if prior and prior["op"] == "circuit":
                    from ..subjects.circuits import parallel_readings
                    if parallel_readings(prior["args"]):
                        base["parallelGoal"] = _SECTIONS[role][0]
            return dict(base, slide_count=count, outline=outline, focus=outline[index] if len(values) == count else "",
                        layout=layout, purpose=purpose, index=index, sequential=True,
                        illustrate=illustrate, view=VIEWS[role] if illustrate or base.get("svg") else "",
                        opening=opening, previous=previous)
        outline = titles(data.get("outline"), count)
        return dict(base, index=index, outline=outline, focus=outline[index], layout=layout, purpose=purpose)
    history = data.get("history", [])
    if not isinstance(history, list) or len(history) > 4:
        raise ValueError("Expected up to four previous exchanges.")
    turns = []
    for turn in history:
        if not isinstance(turn, dict):
            raise ValueError("Invalid conversation.")
        turns.append({k: verbatim(turn.get(k), n) for k, n in
                      (("page", 110), ("question", 600), ("answer", 2500))})
    return dict(base, **clarification_turns(data), board=data.get("board") is True,
                outline=verbatim(data.get("outline", ""), 1100, True),
                page=verbatim(data.get("page"), 110), context=verbatim(data.get("context", ""), 1800, True),
                history=turns, question=verbatim(data.get("question"), 600))


def lesson_text(value, limit):
    # A constrained model may echo a field separator inside a JSON string.
    return clean(clean(value, limit).lstrip(":： "), limit)


def slide_field(field, value, limit):
    """Validate original and replacement text using a field name from the local schema."""
    try:
        return lesson_text(value, limit)
    except ValueError:
        diagnostics.invalid_field(field, value, limit)
        raise SlideError(f"Invalid or oversized slide {field}.") from None


def parse_page(raw, title, detailed=False, *, image=None, review_steps=None):
    limits = {"notes": 220, "narrative": 540, "question": 250, "answer": 250}
    if detailed:
        limits["example"] = 420
    if image is None:
        image = detailed and isinstance(raw, dict) and raw.get("layout") == "spotlight"
    if image:
        limits["scene"] = 360
    if not isinstance(raw, dict):
        raise SlideError("Expected one slide object.")
    fields = {"layout", "items", *limits}
    if missing := fields - raw.keys():
        # Only names from the local schema can appear in diagnostics.
        raise SlideError(f"The slide is missing {', '.join(sorted(missing))}.")
    if raw.keys() - fields:
        raise SlideError("Unexpected fields in the slide.")
    pairs = raw["items"]
    if not isinstance(pairs, list) or not all(isinstance(p, list) and len(p) == 2 for p in pairs):
        raise SlideError("Incomplete diagram.")
    items = [{"label": slide_field(f"items[{i}].label", pair[0], 80),
              "detail": slide_field(f"items[{i}].detail", pair[1], 210)}
             for i, pair in enumerate(pairs)]
    try:
        plan = validate({"title": title, "layout": raw["layout"], "items": items})
    except ValueError as exc:
        raise SlideError(str(exc)) from None
    page = {"plan": plan}
    for field, limit in limits.items():
        page[field] = slide_field(field, raw[field], limit)
    # Concise spoken review questions need less space than an explanation.
    # Require substantive individual cues before using the shorter minimum.
    compact_review = (raw["layout"] == "recall" and review_steps
                      and all(len(step["text"]) >= 6 for step in review_steps))
    if len(page["notes"]) < 12 or len(page["narrative"]) < (24 if compact_review else 40):
        raise SlideError("Slide notes or narrative are too short.")
    if page["question"].casefold() == "question?" or page["answer"].casefold() == "answer":
        raise SlideError("The quiz contains a placeholder.")
    return page


def unpack_steps(raw, svg, *, references=False):
    """Keep the existing plan and paragraph, plus exact playback boundaries."""
    rows = raw.pop("steps")
    if "items" in raw:
        raise SlideError("A guided slide cannot supply both steps and separate cards.")
    if not isinstance(rows, list):
        raise SlideError("Expected an array of lesson steps.")
    if not 2 <= len(rows) <= 6:
        raise SlideError(f"Expected two to six lesson steps. Received {len(rows)}.")
    steps, cards, drawing = [], [], []
    mapping = []
    for row in rows:
        hold = row.pop("hold", False) if references and isinstance(row, dict) else False
        if type(hold) is not bool:
            raise SlideError("Expected a boolean reveal delay.")
        if not isinstance(row, dict) or row.keys() - ({"add"} if svg else set()) not in (
                {"say"}, {"say", "label", "fact", "icon"}):
            raise SlideError("Incomplete lesson step.")
        try:
            text = lesson_text(row["say"], 178)
        except ValueError:
            raise SlideError("Invalid step narrative.") from None
        mapping.append(len(cards) if "label" in row else None)
        if "label" in row:
            cards.append([row["label"], row["fact"], row["icon"]])
        steps.append(dict(text=text, strokes=0, **({"hold": True} if hold else {})))
    if len(cards) < len(rows):
        for step, card in zip(steps, mapping):
            step["card"] = card
    # A typed study creates its own entire vector after unpacking. Draft
    # freehand IDs are not part of that vector or its reference namespace.
    study = raw.get("study")
    typed = references and isinstance(study,dict) and study.get("op") in ("workflow","flow","annotate")
    if svg and not typed and any("add" in row for row in rows):
        groups = step_drawings([row.get("add") for row in rows], diagnose=True, references=references)
        for row, step, group in zip(rows, steps, groups):
            # Missing or blank additions can be deliberate pauses. Preserve
            # rejected attempts on their original step, including on cache hits.
            value = row.get("add")
            if not group and value is not None and (not isinstance(value, str) or value.strip()):
                step["drawingOmitted"] = True
            drawing.extend(group)
            step["strokes"] = len(drawing)
    raw["items"] = cards
    raw["narrative"] = " ".join(step["text"] for step in steps)
    return steps, drawing
