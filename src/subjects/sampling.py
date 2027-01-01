"""Exact finite sampling from disjoint groups or integer labels."""
from collections import Counter
from fractions import Fraction

from ..drawing.figures import array, fields, flag, require
from ..drawing.graphics import GraphError
from ..lean import guards, runtime as rules
from ..planner import verbatim
from .calculations import LIMIT, MAX_STEPS, display, output_lines

# Each displayed conditional probability uses a division. Joining them
# needs n-1 products and an unordered event may require one more product.
MAX_DRAWS = MAX_STEPS // 2
MAX_GROUPS = MAX_STEPS
# Working and one named output per event share the twelve-row Draw board.
MAX_EVENTS = 6
# A finite event name may occupy up to two rows on the board.
NAME_LIMIT = 64
_ERROR = "The group counts, draw order or requested probabilities could not be confirmed."


def event_fields(event, group_count):
    """Normalize only permutations declared immaterial by the operation."""
    if (not isinstance(event, dict) or event.keys() != {"sequence", "order", "complement"}
            or type(event["complement"]) is not bool):
        raise GraphError(_ERROR)
    ids, order = event["sequence"], event["order"]
    if (not isinstance(ids, list) or not 1 <= len(ids) <= MAX_DRAWS or order not in ("any", "fixed")
            or not all(type(i) is int and 1 <= i <= group_count for i in ids)):
        raise GraphError(_ERROR)
    if len(set(ids)) == 1:
        order = "fixed"
    return dict(sequence=ids if order == "fixed" else sorted(ids), order=order,
                complement=event["complement"])


def operands(args):
    fields(args, "sizes replacement events")
    sizes = array(args["sizes"], 2, MAX_GROUPS)
    require(all(type(n) is int and 1 <= n <= LIMIT // MAX_GROUPS for n in sizes), _ERROR)
    replacement = flag(args["replacement"])
    names, events = [], []
    for row in array(args["events"],1,MAX_EVENTS):
        fields(row, "name sequence order complement")
        require(isinstance(row["name"], str) and 1 <= len(row["name"]) <= NAME_LIMIT,
                f"Supply a probability event name of 1 to {NAME_LIMIT} characters.")
        name = verbatim(row["name"], NAME_LIMIT)
        require(name.isprintable() and name == name.strip() and "=" not in name, _ERROR)
        names.append(name)
        events.append(event_fields({k:v for k,v in row.items() if k != "name"},len(sizes)))
    require(guards.distinct(names), "Use a distinct event label for each requested probability.")
    return sizes, replacement, names, events


def integer_schema():
    """The model and independent readers share the same closed operand schema."""
    from ..mcp.core import sequence, text
    from ..planner import obj

    label = dict(type="integer", minimum=0, maximum=rules.LABEL_LIMIT)
    def test(kind, **args):
        return obj(kind=dict(type="string", enum=[kind]), **args)
    condition = dict(type="object", oneOf=[
        test("remainder", divisor=dict(label, minimum=1), remainder=label),
        test("ending", digits=dict(text(rules.DIGIT_LIMIT), pattern="^[0-9]+$")),
        test("range", first=label, last=label)])
    return obj(first=label, last=label,
               conditions=dict(sequence(condition, 1, rules.PREDICATE_LIMIT), uniqueItems=True),
               match=dict(type="string", enum=list(rules.DRAW_MODES)),
               language=dict(type="string", enum=["en", "zh"]))


def output_schema():
    from ..mcp.core import sequence, text
    from ..planner import obj, STRING

    row = obj(name=text(NAME_LIMIT), value=STRING, unit={"type": "string", "enum": [""]})
    count = dict(type="integer", minimum=0, maximum=rules.POPULATION_LIMIT)
    labels = dict(sequence(dict(type="integer", minimum=0, maximum=rules.LABEL_LIMIT),
                           0, rules.POPULATION_LIMIT), uniqueItems=True)
    outcomes = obj(groups=sequence(labels, 1, rules.PREDICATE_LIMIT), overlap=labels,
                   winners=labels, total=dict(count, minimum=1), numerator=count,
                   denominator=dict(count, minimum=1))
    return dict(type="object", oneOf=[
        obj(steps=sequence(STRING, 1, MAX_EVENTS), answer=STRING, results=sequence(row, 1, MAX_EVENTS)),
        obj(steps=dict(type="array", items=STRING, minItems=1), answer=STRING,
            results=sequence(row, 1, 1), outcomes=outcomes)])


def integer_inputs(args):
    fields(args, "first last conditions match language")
    require(args["language"] in ("en", "zh"), "Choose a worksheet language.")
    tests = []
    for row in array(args["conditions"], 1, rules.PREDICATE_LIMIT):
        require(isinstance(row, dict), "Supply a named integer condition.")
        kind = row.get("kind")
        if kind == "ending":
            fields(row, "kind digits")
            digits = verbatim(row["digits"], rules.DIGIT_LIMIT)
            require(digits.isascii() and digits.isdigit(), "Keep the exact decimal ending.")
            tests.append((kind, int(digits), len(digits)))
        elif kind == "remainder":
            fields(row, "kind divisor remainder")
            tests.append((kind, row["divisor"], row["remainder"]))
        else:
            fields(row, "kind first last")
            require(kind == "range", "Unknown integer condition.")
            tests.append((kind, row["first"], row["last"]))
    return args["first"], args["last"], args["match"], tests


def _condition_name(t, zh):
    kind, a, b = t
    if kind == "range":
        return f"{a} ≤ x ≤ {b}"
    if kind == "ending":
        return ("末尾为 " if zh else "Ends in ") + str(a).zfill(b)
    if b == 0:
        return f"{a} 的倍数" if zh else f"Multiples of {a}"
    return f"x mod {a} = {b}"


def _set_line(name, labels, *, interval=False):
    # Only an explicit interval predicate can use interval notation.
    body = (f"{labels[0]}, …, {labels[-1]}" if interval and len(labels) > 3
            else ", ".join(map(str, labels)))
    return name + " → {" + body + "}"


def answer_lines(lines, width):
    """Keep the complete event name and probability in at most two board rows."""
    rows = []
    for line in lines:
        if len(line) > width:
            # Split at a word boundary when both parts fit. A long unbroken
            # label can use the entire first row. Preserve every character.
            split = line.rfind(" ", max(1, len(line) - width - 1), width) + 1 or width
            rows.append(line[:split])
            line = line[split:]
        rows.append(line)
    return rows


def board_lines(steps, width):
    """Only the fixed-width board wraps sets. Keep each decimal label intact."""
    rows = []
    for line in steps:
        while len(line) > width:
            cut = line.rfind(",", 0, width) + 1
            require(cut > 0, "The label set does not fit on the board.")
            rows.append(line[:cut])
            line = line[cut:].lstrip(" ")
        rows.append(line)
    return rows


def _integer_draw(args):
    from ..mcp_tools import TOOLS

    first, last, mode, tests = integer_inputs(args)
    *groups, overlap, winners = rules.integer_draw(first, last, mode, tests)
    total = int(rules.ARITHMETIC["add"](rules.ARITHMETIC["subtract"](last, first), 1))
    count = len(winners)
    answer = TOOLS["calculate"].call(dict(op="calculate", title="Uniform probability",
        args=dict(steps=[dict(kind="divide", left=count, right=total)])))
    ratio = Fraction(count, total)
    require(guards.ordered_rows([answer["answer"]], [display(ratio)]), _ERROR)
    zh = args["language"] == "zh"
    steps = []
    for test, labels in zip(tests, groups, strict=True):
        steps.append(_set_line(_condition_name(test, zh), labels, interval=test[0] == "range"))
    if len(groups) > 1:
        name = {"any": ("Overlap counted once", "重叠只计一次"),
                "exactlyOne": ("Overlap excluded", "排除重叠"),
                "none": ("Overlap excluded", "排除重叠"),
                "all": ("At least two matches", "满足至少两项")}[mode][zh]
        steps.append(_set_line(name, overlap))
    selected = {"any": ("Any match", "至少一项"), "all": ("All match", "全部满足"),
                "exactlyOne": ("Exactly one", "恰好一项"), "none": ("No matches", "均不满足")}[mode][zh]
    steps.append(_set_line(selected, winners))
    value = f"{count}/{total}"
    reduced = f"{ratio.numerator}/{ratio.denominator}"
    if value != reduced:
        value += " = " + reduced
    results = [dict(name="概率" if zh else "Probability", unit="", value=value)]
    return dict(steps=steps, results=results, answer=output_lines(dict(results=results))[0],
                outcomes=dict(groups=groups, overlap=overlap, winners=winners, total=total,
                              numerator=ratio.numerator, denominator=ratio.denominator))


def solve(value):
    fields(value,"op title args")
    verbatim(value["title"],110)
    if value["op"] == "integer_draw":
        return _integer_draw(value["args"])
    require(value["op"] == "finite_draws", "Choose a supported sampling operation.")
    sizes, replacement, names, events = operands(value["args"])
    total = 0
    for size in sizes:
        total = rules.ARITHMETIC["add"](total,size)
    steps, results = [], []
    for name, event in zip(names,events,strict=True):
        expression, answer, _ = probability(sizes,total,replacement,event)
        steps.append(f"{expression} = {answer}")
        results.append(dict(name=name,unit="",value=answer))
    return dict(steps=steps, results=results, answer=" · ".join(output_lines(dict(results=results))))


def probability(sizes, total, replacement, event):
    """Derive ordered conditional factors and independently check the permutation weight."""
    from ..mcp_tools import TOOLS
    steps, fractions, operands = [], [], set()
    seen = Counter()
    product, ordered = Fraction(1), Fraction(1)
    remove, permute = int(not replacement), int(event["order"] == "any")
    for drawn, key in enumerate(event["sequence"]):
        group = sizes[key-1]
        if remove and seen[key] >= group:
            raise GraphError(_ERROR)
        state = total, group, drawn, seen[key], remove
        left, right = rules.draw_weight(*state, 0)
        num, den = rules.draw_weight(*state, permute)
        if min(left, right, num, den) <= 0:
            raise GraphError(_ERROR)
        product = rules.ARITHMETIC["multiply"](product, Fraction(num, den))
        ordered = rules.ARITHMETIC["multiply"](ordered, Fraction(left, right))
        a, b = int(left), int(right)
        operands.update((a, b))
        fractions.append(f"({a}/{b})")
        steps.append(dict(kind="divide", left=a, right=b))
        if drawn:
            steps.append(dict(kind="multiply", left=f"r{len(steps)-1}", right=f"r{len(steps)}"))
        seen[key] += 1
    factor = rules.ARITHMETIC["divide"](product, ordered)
    if factor.denominator != 1 or factor < 1:
        raise GraphError(_ERROR)
    if factor > 1:
        fractions.insert(0, str(factor))
        steps.append(dict(kind="multiply", left=int(factor), right=f"r{len(steps)}"))
        operands.add(int(factor))
    expression = " × ".join(fractions)
    if event["complement"]:
        if len(steps) >= MAX_STEPS:
            raise GraphError(_ERROR)
        steps.append(dict(kind="subtract", left=1, right=f"r{len(steps)}"))
        product = rules.ARITHMETIC["subtract"](1, product)
        expression = "1 − " + expression
    answer = TOOLS["calculate"].call(dict(op="calculate", title="Conditional factors", args=dict(steps=steps)))
    if not guards.ordered_rows([answer["answer"]], [display(product)]):
        raise GraphError(_ERROR)
    return expression, answer["answer"], operands
