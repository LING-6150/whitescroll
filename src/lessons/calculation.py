"""One typed calculation per ordinary guided page, independent of illustrations."""
from fractions import Fraction
from unicodedata import decimal

from ..lean import guards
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
then end the JSON object with "calculation":{"op":"operation","args":{},"language":"en"}.
Use zh for Chinese or en for English. Provide only the original named inputs and their
units as required below. Preserve variable case and meaning across the class. Convert
each input to its named field unit, including any denominators. Never assign a derived
answer to an input field or use a heading to reinterpret a symbol. Include every
requested output. Omit steps, notes, example, question and answer. The selected
MCP tool supplies them. Prefer the applicable science formula over generic arithmetic.
For a qualitative page set calculation to null and complete the ordinary steps and
quiz. Do not introduce numerical results. When necessary quantities are missing,
end the header with "calculation":{"missing":"short question about the missing facts"}.
Never invent a value or change a divisor to make an operation possible.
For calculate, use the supplied numeric literals and earlier result IDs only.
""" + calculation_menu(mode="calculation_cards")


def _cards(result, layout, zh):
    """Use actual tool lines for every channel, including every intermediate result."""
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
    steps = []
    for i, group in enumerate(groups, 1):
        label = labels[1] if i == count else f"{labels[0]} {i}"
        if layout == "recall":
            say = f"你能复现第 {i} 步的运算并解释结果吗？" if zh else f"Can you reconstruct step {i} and explain its result?"
        else:
            say = (f"请核对第 {i} 步的运算结果和单位，{group}。" if zh else
                   f"Check the values in step {i}. {group}.")
        steps.append(dict(say=say, label=label, fact=group, icon="-"))
    working = " · ".join(lines)
    return dict(steps=steps, notes=note, question=question, answer=working, example=working)


def _literals(text):
    """Lex decimal literals for provenance only. Never infer a task or an operation."""
    token = ""
    for i, c in enumerate(text):
        if c.isdecimal():
            token += str(decimal(c))
        elif c in ".．٫" and token and "." not in token and text[i+1:i+2].isdecimal():
            token += "."
        elif token:
            yield token
            token = ""
    if token:
        yield token


def check_prose(raw, topic):
    """A qualitative page can quote supplied data, never introduce new numerical results."""
    fields = [raw.get(k) for k in ("title", "notes", "question", "answer", "example", "narrative")]
    fields.extend(value for pair in raw["items"] for value in pair)
    supplied = sorted(set(_literals(topic)))
    displayed = sorted({n for field in fields if isinstance(field, str) for n in _literals(field)})
    if displayed and not guards.selection(supplied, displayed):
        raise SlideError("A qualitative page added quantities. Use a calculation tool with the original inputs.")


def _check_operands(args, topic):
    """Arithmetic literal magnitudes must come from the original topic. The
    calculator checks operation names, references, signs and arithmetic limits."""
    steps = args.get("steps")
    if not isinstance(steps, list) or not all(isinstance(step, dict) for step in steps):
        raise SlideError("Supply ordered arithmetic steps.")
    supplied = {str(Fraction(value)) for value in _literals(topic)}
    used = {str(abs(Fraction(str(value)))) for step in steps for value in
            (step.get("left"), step.get("right")) if type(value) in (int, float)}
    if not guards.selection(sorted(supplied), sorted(used)):
        raise SlideError("Use only the original numbers and references to earlier results.")


class MissingInputs(SlideError):
    """A model's request for more data still needs independent confirmation."""


HEADER = {"slide_count", "title", "layout", "scene", "imageCue"}


def take_call(raw):
    """Remove the typed decision before preparing any prose or heading."""
    if not isinstance(raw, dict) or "calculation" not in raw:
        raise SlideError("Declare a calculation tool or explicitly choose a qualitative page.")
    call = raw.pop("calculation")
    if call is None:
        return None
    if isinstance(call, dict) and set(call) == {"missing"}:
        question = lesson_text(call["missing"], 160)
        if any(_literals(question)) or raw.keys() - HEADER:
            raise SlideError("Supply the missing quantities before calculating.")
        raise MissingInputs(question)
    if (not isinstance(call, dict) or set(call) != {"op", "args", "language"}
            or not isinstance(call["op"], str) or not isinstance(call["args"], dict)
            or call["language"] not in ("en", "zh")
            or raw.keys() - HEADER):
        raise SlideError("Supply only the calculation inputs and page header.")
    return call


def request_call(request, complete, topic, trace, language):
    from ..engine.operations import calculation_proposal
    if language not in ("en", "zh"):
        raise SlideError("Choose a supported calculation language.")
    proposal = calculation_proposal(request, complete, topic, trace, mode="calculation_cards")
    return proposal["title"], dict(op=proposal["op"], args=proposal["args"], language=language)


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


def check_draft(raw, title, topic, request, complete, trace, missing=None):
    """Independently classify the final page, including repaired text and the quiz."""
    from ..engine.intent_verification import review_client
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
                               missing=missing is not None)
    except CalculationRequired as need:
        _, call = request_call(request, complete, topic, trace, need.language)
        for key in raw.keys() - HEADER:
            del raw[key]
        return call
    if verdict == "missing":
        raise MissingInputs(clarify_missing(topic, review_client(request, complete), trace))
    if missing or verdict != "qualitative":
        raise SlideError("The independent check could not confirm a complete qualitative page.")


def bind(raw, call, data, title, request, complete, trace, *, fixed_layout=False):
    """Publish only the result of a validated call with a confirmed statement."""
    from ..engine.intent_verification import review_statement
    from ..mcp_tools import CALCULATION_TOOLS, OPERATION_TOOLS, TOOLS
    op, args = call["op"], call["args"]
    tool = OPERATION_TOOLS.get(op)
    if not tool or not guards.selection(list(CALCULATION_TOOLS), [tool]):
        raise SlideError("Choose a registered calculation tool.")
    if op == "calculate":
        from ..subjects.calculations import GRIDS
        if args.get("format") in GRIDS:
            raise SlideError("A rectangular drawing requires a visual board.")
        _check_operands(args, data["topic"])
    proposal = dict(op=op, title=title, args=args)
    try:
        result = TOOLS[tool].call(proposal)

        def presentation(checked):
            steps = _cards(checked, data["layout"], call["language"] == "zh")["steps"]
            return dict(layout=data["layout"], count=len(steps))

        result = review_statement(proposal, data["topic"], request, complete, trace, lesson=True,
                                  result=result, cards=presentation if fixed_layout else None)
        content = _cards(result, data["layout"], call["language"] == "zh")
    except (ValueError, ArithmeticError) as exc:
        raise SlideError(str(exc)) from None
    raw.update(content)
    if trace is not None:
        trace.update(tool=tool, operation=op, calculation=dict(inputs=args, result=result))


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
