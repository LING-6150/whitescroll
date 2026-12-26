"""One typed calculation per ordinary guided page, independent of illustrations."""
from fractions import Fraction
from unicodedata import decimal

from ..lean import guards
from .lesson_validation import SlideError, lesson_text


def uses_call(data):
    return bool(data.get("sceneVersion") and not data.get("svg") and not data.get("ramp"))


def operations():
    from ..mcp_tools import CALCULATION_TOOLS, OPERATION_TOOLS
    return [op for op, tool in OPERATION_TOOLS.items() if tool in CALCULATION_TOOLS]


def instructions():
    from ..engine.operation_spec import LIBRARY, LIBRARY_SIGNATURES, OPERATIONS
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
units as required below. Omit steps, notes, example, question and answer. The selected
MCP tool supplies them. Prefer the applicable science formula over generic arithmetic.
For a qualitative page set calculation to null and complete the ordinary steps and
quiz. Do not introduce numerical results. When necessary quantities are missing,
end the header with "calculation":{"missing":"short question about the missing facts"}.
Never invent a value or change a divisor to make an operation possible.
For calculate, use the supplied numeric literals and earlier result IDs only.
""" + LIBRARY_SIGNATURES + "\n" + "\n".join(
        op + ": " + OPERATIONS[op] for op in operations() if op not in LIBRARY)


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


def bind(raw, data, title, trace):
    """Reject missing decisions and mixed prose. Never execute a model-selected arbitrary tool."""
    from ..mcp_tools import CALCULATION_TOOLS, OPERATION_TOOLS, TOOLS
    if not isinstance(raw, dict) or "calculation" not in raw:
        raise SlideError("Declare a calculation tool or explicitly choose a qualitative page.")
    call = raw.pop("calculation")
    if call is None:
        return False
    if isinstance(call, dict) and set(call) == {"missing"}:
        question = lesson_text(call["missing"], 160)
        if any(_literals(question)):
            raise SlideError("Supply the missing quantities before calculating.")
        raise SlideError(question)
    if (not isinstance(call, dict) or set(call) != {"op", "args", "language"}
            or not isinstance(call["op"], str) or not isinstance(call["args"], dict)
            or call["language"] not in ("en", "zh")
            or raw.keys() - {"slide_count", "title", "layout", "scene", "imageCue"}):
        raise SlideError("Supply only the calculation inputs and page header.")
    op, args = call["op"], call["args"]
    tool = OPERATION_TOOLS.get(op)
    if not tool or not guards.selection(list(CALCULATION_TOOLS), [tool]):
        raise SlideError("Choose a registered calculation tool.")
    if op == "calculate":
        _check_operands(args, data["topic"])
        if args.get("unit") == "":
            args = {k:v for k,v in args.items() if k != "unit"}
    proposal = dict(op=op, title=title or raw.get("title"), args=args)
    try:
        result = TOOLS[tool].call(proposal)
    except (ValueError, ArithmeticError) as exc:
        raise SlideError(str(exc)) from None
    raw.update(_cards(result, data["layout"], call["language"] == "zh"))
    if trace is not None:
        trace.update(tool=tool, operation=op, calculation=dict(inputs=args, result=result))
    return True
