"""Bounded arithmetic on structured operands. Never evaluate expression text."""
from fractions import Fraction

from ..lean import guards
from ..lean.runtime import ARITHMETIC, counted_grid, dot_capacity
from ..lean.generated.geometry_rules import DOT_LIMIT, GRID_LIMIT
from ..lean.generated.intent_rules import ANSWER_ONLY
from ..drawing.figures import InvalidFigure, array, fields, require
from ..planner import verbatim


MAX_STEPS = 8
LIMIT = 10**12
REFERENCES = tuple(f"r{i+1}" for i in range(MAX_STEPS))
SYMBOLS = {"add": "+", "subtract": "−", "multiply": "×", "divide": "÷",
           "power": "^", "percent": "% ×"}
WORDS = ("words_en", "words_zh")
GRIDS = ("grid_en", "grid_zh")
DOTS = ("dots_en", "dots_zh")
TEXT_FORMATS = ("working", *ANSWER_ONLY)
FORMATS = (*TEXT_FORMATS, "diagram", *GRIDS, *DOTS)


def presentation(args, result):
    """Project the verified tool result without discarding steps from the MCP response."""
    if guards.answer_only(args.get("format", "working")):
        return dict(result, steps=[])
    return result


def _english(n):
    small = ("zero one two three four five six seven eight nine ten eleven twelve thirteen "
             "fourteen fifteen sixteen seventeen eighteen nineteen").split()
    if n < 20:
        return small[n]
    if n < 100:
        tens = ("", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")
        return tens[n // 10] + ("-" + small[n % 10] if n % 10 else "")
    for size, label in ((10**12, "trillion"), (10**9, "billion"), (10**6, "million"),
                        (1000, "thousand"), (100, "hundred")):
        if n >= size:
            left, rest = divmod(n, size)
            return _english(left) + " " + label + (" " + _english(rest) if rest else "")


def _chinese(n):
    digits = "零一二三四五六七八九"
    if not n:
        return digits[0]
    groups = []
    while n:
        n, part = divmod(n, 10000)
        groups.append(part)
    text, gap = "", False
    for i in reversed(range(len(groups))):
        part = groups[i]
        if not part:
            gap = True
            continue
        if text and (gap or part < 1000):
            text += "零"
        gap = False
        for position in (3, 2, 1, 0):
            digit = part // 10**position % 10
            if digit:
                if gap:
                    text += "零"
                if text or digit != 1 or position != 1:
                    text += digits[digit]
                text += ("", "十", "百", "千")[position]
                gap = False
            elif part >= 10**position:
                gap = True
        gap = False
        text += ("", "万", "亿", "万亿")[i]
    return text


def _words(value, zh):
    """Spell only the calculator's exact decimal, preserving each fractional digit."""
    whole, _, decimal = display(abs(value)).partition(".")
    require(whole.isdecimal() and len(whole) <= 15, "Use a shorter terminating decimal for number words.")
    spell = _chinese if zh else _english
    sign = ("负" if zh else "minus ") if value < 0 else ""
    text = sign + spell(int(whole))
    if decimal:
        text += ("点" if zh else " point ") + ("" if zh else " ").join(spell(int(c)) for c in decimal)
    return text


def _diagram(steps, answer):
    """One row per executed operation, using the calculator's exact display strings."""
    marks = []
    pitch = min(88, 384 // len(steps))
    for i, (left, symbol, right, result) in enumerate(steps):
        y = 200 + (2*i + 1 - len(steps)) * pitch / 2
        output = answer if i == len(steps)-1 else result
        for x, width, content, color in ((132, 228, left, "ink"), (436, 228, right, "ink"),
                                         (750, 264, output, "green")):
            require(guards.sketch_captions([content]), "A diagram value exceeds the caption limit.")
            marks.append(dict(type="box", color=color, points=[x-width/2, y-19, width, 38]))
            marks.append(dict(type="text", color=color, points=[x, y], cell=width-12, text=content))
        marks.append(dict(type="text", color="blue", points=[284,y], cell=68, text=symbol))
        marks.append(dict(type="arrow", color="blue", points=[556,y,610,y]))
    return marks


def _grid(rows, cols, total, answer, style):
    """Derive every boundary, point and caption from the same two factors."""
    require(counted_grid(rows, cols, total), f"Use whole row and column counts from 1 to {GRID_LIMIT}.")
    zh = style in ("grid_zh", "dots_zh")
    rows, cols = int(rows), int(cols)
    width = min(580, max(200, cols * 42))
    height = min(264, max(120, rows * 38))
    x, y = 495 - width / 2, 192 - height / 2
    marks = []
    if style in DOTS:
        require(dot_capacity(total), f"Use at most {DOT_LIMIT} individual dots.")
        dx, dy = width / cols, height / rows
        radius = min(12, dx * .32, dy * .32)
        for i in range(rows):
            v = y + (i + .5) * dy
            points = [n for j in range(cols) for n in (x + (j + .5) * dx, v)]
            marks.append(dict(type="dots", color="ink", points=points, radius=radius))
    else:
        for i in range(rows+1):
            v = y + i * height / rows
            marks.append(dict(type="line", color="ink", points=[x, v, x+width, v]))
        for j in range(cols+1):
            u = x + j * width / cols
            marks.append(dict(type="line", color="ink", points=[u, y, u, y+height]))
    labels = [(x-74, 192, 136, f"{rows} 行" if zh else ("1 row" if rows == 1 else f"{rows} rows")),
              (495, y-28, 400, f"{cols} 列" if zh else ("1 column" if cols == 1 else f"{cols} columns")),
              (495, y+height+36, 700, f"{rows} × {cols} = {answer}")]
    return marks + [dict(type="text", color="blue", points=[u, v], cell=cell, text=label)
                    for u, v, cell, label in labels]


def operand(value, results):
    if isinstance(value, str):
        require(value in results, "Only reference an earlier step, starting at r1.")
        return results[value]
    require(type(value) in (int, float) and -LIMIT <= value <= LIMIT,
            "Supply finite numbers within ±10¹² or a previous result.")
    return Fraction(str(value))


def display(value):
    """Use a terminating decimal when short, an exact fraction otherwise."""
    for digits in range(13):
        scaled = value * 10**digits
        if scaled.denominator == 1:
            if not digits:
                return str(scaled)
            s = str(abs(scaled.numerator)).zfill(digits+1)
            return ("−" if value < 0 else "") + s[:-digits] + "." + s[-digits:]
    return str(value)


def output_heading(rows, *, prefix="", separator=" · ", fallback=None):
    """Only publish whole, ordered output names. Leave wide inventories on the cards."""
    names = [row["name"] for row in rows]
    require(names, "A worksheet heading needs named outputs.")
    heading = prefix + separator.join(names)
    if len(heading) > 90:
        # Draw has no language field. A range denotes the ordered list below.
        heading = fallback if fallback is not None else f"1 … {len(names)}"
        names = []
    # Labels may include punctuation used as a separator.
    offset, shown = len(prefix), []
    for name in names:
        shown.append(heading[offset:offset+len(name)])
        offset += len(name) + len(separator)
    require(guards.worksheet_heading(names, shown, [heading]),
            "The worksheet heading changed a confirmed result name.")
    return heading


def output_lines(result):
    """Project each exact tool reading once in the requested display order."""
    return [f'{r["name"]} = {r["value"]}' + (f' {r["unit"]}' if r["unit"] else "")
            for r in result["results"]]


def validate_plan(args, *, partial=False, unbound=False):
    """Validate the dependency graph and all output slots before arithmetic."""
    fields(args, "steps", "unit format results")
    steps = array(args["steps"], 1, MAX_STEPS)
    used = []
    for i, step in enumerate(steps):
        fields(step, "kind left right")
        require(isinstance(step["kind"], str) and step["kind"] in SYMBOLS, "Unknown arithmetic operation.")
        for side in ("left", "right"):
            value = step[side]
            if isinstance(value, str):
                require(value in REFERENCES[:i], "Only reference an earlier step, starting at r1.")
                used.append(value)
            else:
                operand(value, {})
    if "results" not in args:
        return
    require("unit" not in args and args.get("format", "working") == "working",
            "Named results each supply their own unit and require working format.")
    rows = array(args["results"], 1 if partial else 2, MAX_STEPS)
    names, outputs = [], []
    for row in rows:
        fields(row, "step name unit")
        ref = verbatim(row["step"], 2)
        name = verbatim(row["name"], 32)
        unit = verbatim(row["unit"], 12, True)
        require(name.isprintable() and name == name.strip() and unit.isprintable()
                and unit == unit.strip() and "=" not in name and "=" not in unit,
                "Use plain names and units without equations.")
        # Both fields are printable, so a control separator preserves their boundaries.
        names.append(name + "\0" + unit)
        outputs.append(ref)
    refs = list(REFERENCES[:len(steps)])
    if partial:
        # Only a generated draft may carry dangling result IDs into clarification.
        # References within operations are always checked against the earlier steps.
        bindings = guards.bound_references(list(REFERENCES), outputs) if unbound else guards.selection(refs, outputs)
        require(bindings and guards.distinct(names),
                "Partial bindings must use distinct existing steps and name/unit pairs.")
        return
    require(guards.result_coverage(refs, used, names, outputs),
            "Use distinct name/unit pairs and steps. Expose every result that does not feed a later step.")


def calculate(value):
    fields(value, "op title args")
    require(value["op"] == "calculate", "Choose calculate for arithmetic.")
    verbatim(value["title"], 110)
    args = value["args"]
    validate_plan(args)
    style = args.get("format", "working")
    require(style in FORMATS, "Choose a supported arithmetic output format.")
    # An explicitly unitless calculation has the same representation as an omitted unit.
    unit = args.get("unit", "")
    if unit != "":
        verbatim(unit, 12)
    results, steps = {}, []
    for i, step in enumerate(args["steps"]):
        kind = step["kind"]
        a, b = (operand(step[k], results) for k in ("left", "right"))
        try:
            result = ARITHMETIC[kind](a, b)
        except ValueError as exc:
            raise InvalidFigure(str(exc)) from exc
        require(max(result.numerator.bit_length(), result.denominator.bit_length()) <= 192,
                "Arithmetic result exceeds the supported precision.")
        results[REFERENCES[i]] = result
        left, right = display(a), display(b)
        if a < 0 or "/" in left:
            left = f"({left})"
        if b < 0 or "/" in right:
            right = f"({right})"
        steps.append((left, SYMBOLS[kind], right, display(result)))
    lines = [f"{left} {symbol} {right} = {total}" for left, symbol, right, total in steps]
    if "results" in args:
        output = dict(steps=lines, results=[
            dict(row, value=display(results[row["step"]])) for row in args["results"]])
        output["answer"] = " · ".join(output_lines(output))
        return output
    number = _words(result, style == "words_zh") if style in WORDS else display(result)
    answer = number + (" " + unit if unit and guards.shows_unit(style) else "")
    output = dict(answer=answer, steps=lines)
    if style == "diagram":
        output["drawing"] = _diagram(steps, answer)
    elif style in GRIDS or style in DOTS:
        require(len(lines) == 1 and kind == "multiply", "An array requires one row-by-column product.")
        output["drawing"] = _grid(a, b, result, answer, style)
    return output
