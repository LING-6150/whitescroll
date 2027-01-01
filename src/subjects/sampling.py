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


def event_fields(event, group_count, *, weighted=False):
    """Normalize only permutations declared immaterial by the operation."""
    if (not isinstance(event, dict) or event.keys() != {"sequence", "order", "complement"}
            or type(event["complement"]) is not bool):
        raise GraphError(_ERROR)
    ids, order = event["sequence"], event["order"]
    if (not isinstance(ids, list) or not 1 <= len(ids) <= MAX_DRAWS or order not in (("any", "fixed", "oneOf") if weighted else ("any", "fixed"))
            or not all(type(i) is int and 1 <= i <= group_count for i in ids)):
        raise GraphError(_ERROR)
    if order == "oneOf" and len(set(ids)) != len(ids):
        raise GraphError("List each one-draw alternative just once.")
    if len(set(ids)) == 1:
        order = "fixed"
    return dict(sequence=ids if order == "fixed" else sorted(ids), order=order,
                complement=event["complement"])


def operands(args, *, weighted=False):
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
        events.append(event_fields({k:v for k,v in row.items() if k != "name"},len(sizes),weighted=weighted))
    require(guards.distinct(names), "Use a distinct event label for each requested probability.")
    return sizes, replacement, names, events


# Relative weights use at most six decimal places. At most eight groups
# of 125 items at weight 1000 fit the calculator's 10^12 integer ticks.
WEIGHT_MAX = 1000
WEIGHT_SCALE = 10**6
WEIGHT_SIZE = LIMIT // (MAX_GROUPS * WEIGHT_MAX * WEIGHT_SCALE)


def weight_schema():
    return dict(type="number", minimum=0, maximum=WEIGHT_MAX)


def finite_schema(*, weighted=False, names=True):
    from ..mcp.core import sequence, text
    from ..planner import obj

    bound = WEIGHT_SIZE if weighted else LIMIT // MAX_GROUPS
    orders = ["fixed", "any", "oneOf"] if weighted else ["fixed", "any"]
    row = dict(sequence=sequence(dict(type="integer", minimum=1, maximum=MAX_GROUPS), 1, MAX_DRAWS),
               order=dict(type="string", enum=orders), complement=dict(type="boolean"))
    if names:
        row["name"] = text(NAME_LIMIT)
    extra = {"weights": sequence(weight_schema(), 2, MAX_GROUPS)} if weighted else {}
    return obj(sizes=sequence(dict(type="integer", minimum=1, maximum=bound), 2, MAX_GROUPS),
               replacement={"type": "boolean"}, events=sequence(obj(**row), 1, MAX_EVENTS), **extra)


def _weights(values):
    from .calculations import operand
    numbers = []
    for raw in values:
        require(type(raw) in (float, int), "Weights must be finite numbers.")
        n = operand(raw, {})
        require(0 <= n <= WEIGHT_MAX and WEIGHT_SCALE % n.denominator == 0,
                "Use nonnegative weights up to 1000 with at most six decimal places.")
        numbers.append(n)
    require(any(numbers), "At least one item must have positive weight.")
    return numbers


def weighted_fields(args):
    fields(args, "sizes weights replacement events")
    sizes, replacement, names, events = operands({k:v for k,v in args.items() if k != "weights"},
                                                 weighted=True)
    require(all(n <= WEIGHT_SIZE for n in sizes), f"Use at most {WEIGHT_SIZE} items per weighted group.")
    weights = _weights(array(args["weights"], len(sizes), len(sizes)))
    return sizes, weights, replacement, names, events


def _mass(size, weight):
    return rules.weighted_step(0, size, weight, 0, 0)[0]


def _ratio(a, b):
    """Check the exact division through the registered arithmetic tool as well."""
    from ..mcp_tools import TOOLS
    from math import lcm
    require(0 <= a <= b and b > 0, "A draw needs positive remaining weight.")
    scale = lcm(a.denominator, b.denominator)
    left, right = int(a * scale), int(b * scale)
    checked = TOOLS["calculate"].call(dict(op="calculate", title="Relative weight",
        args=dict(steps=[dict(kind="divide", left=left, right=right)])))
    probability = rules.ARITHMETIC["divide"](a, b)
    require(guards.ordered_rows([checked["answer"]], [display(probability)]), _ERROR)
    return probability


def weighted_lines(steps, width):
    """Keep conditional factors intact when wrapping long sums on a board."""
    rows = []
    for step in steps:
        row = ""
        for term in step.split(" "):
            if len(row) + 1 + len(term) > width and row:
                rows.append(row)
                row = ""
            row = f"{row} {term}" if row else term
        rows.append(row)
    return rows


def _weighted_probability(sizes, weights, replacement, event):
    """Sum disjoint ordered paths. Unequal weights forbid a permutation multiplier."""
    add, multiply = (rules.ARITHMETIC[k] for k in ("add", "multiply"))
    total = Fraction()
    for size, weight in zip(sizes, weights, strict=True):
        total = add(total, _mass(size, weight))
    paths = rules.draw_orders(event["order"], event["sequence"])
    if not replacement:
        support = sum(n for n, w in zip(sizes, weights, strict=True) if w)
        require(len(paths[0]) <= support, "More draws than positive-weight items.")
    prob = Fraction()
    parts = []
    for path in paths:
        seen = Counter()
        remaining, product = total, Fraction(1)
        terms = []
        for i in path:
            mass, after = rules.weighted_step(remaining, sizes[i-1], weights[i-1],
                                              seen[i], int(not replacement))
            product = multiply(product, _ratio(mass, remaining))
            terms.append(f"({display(mass)}/{display(remaining)})")
            if not product:
                break
            remaining = after
            seen[i] += 1
        prob = add(prob, product)
        parts.append(" × ".join(terms))
    if event["complement"]:
        prob = rules.ARITHMETIC["subtract"](1, prob)
    require(0 <= prob <= 1, _ERROR)
    expression = " + ".join(parts)
    if event["complement"]:
        expression = "1 − (" + expression + ")"
    return expression, display(prob)


def _weighted_labels(args, winners, total):
    weighting = args["weighting"]
    fields(weighting, "condition matched otherwise")
    yes, no = _weights([weighting["matched"], weighting["otherwise"]])
    condition = weighting["condition"]
    first, last, _, tests = integer_inputs(dict(args, conditions=[condition], match="any"), weighted=True)
    labels = rules.integer_draw(first, last, "any", tests)[-1]
    matched = set(labels)
    hits = sum(label in matched for label in winners)
    add = rules.ARITHMETIC["add"]
    def mass(count, selected):
        return add(_mass(selected, yes), _mass(count - selected, no))
    a, b = mass(len(winners), hits), mass(total, len(labels))
    ratio = _ratio(a, b)
    zh = args["language"] == "zh"
    line = _condition_name(tests[0], zh) + " → " + display(yes)
    line += ("，其余 " if zh else ", others ") + display(no)
    return line, display(a), display(b), ratio


def integer_schema(*, weighted=False):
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
    extra = {}
    if weighted:
        extra["weighting"] = obj(condition=condition, matched=weight_schema(), otherwise=weight_schema())
    return obj(first=label, last=label, **extra,
               conditions=dict(sequence(condition, 1, rules.PREDICATE_LIMIT), uniqueItems=True),
               match=dict(type="string", enum=list(rules.DRAW_MODES)),
               language=dict(type="string", enum=["en", "zh"]))


def sum_schema():
    """Independent uniform integer intervals in source order, including repeats."""
    from ..mcp.core import sequence
    from ..planner import obj
    label = dict(type="integer", minimum=0, maximum=rules.LABEL_LIMIT)
    return obj(draws=sequence(obj(first=label, last=label), 2, rules.SUM_DRAW_LIMIT),
               comparison=dict(type="string", enum=list(rules.SUM_COMPARISONS)),
               target=dict(label, maximum=rules.LABEL_LIMIT * rules.SUM_DRAW_LIMIT),
               language=dict(type="string", enum=["en", "zh"]))


def _sum_draw(args):
    fields(args, "draws comparison target language")
    require(args["language"] in ("en", "zh"), "Choose a worksheet language.")
    bounds = []
    for draw in array(args["draws"], 2, rules.SUM_DRAW_LIMIT):
        fields(draw, "first last")
        bounds.append((draw["first"], draw["last"]))
    comparison, target = args["comparison"], args["target"]
    hits, total, *rows = rules.sum_counts(bounds, comparison, target)
    ratio = _ratio(hits, total)
    zh = args["language"] == "zh"
    symbol = {"equal":"=", "below":"<", "above":">", "atMost":"≤", "atLeast":"≥"}[comparison]
    domains = " × ".join(f"[{lo},{hi}]" for lo,hi in bounds)
    widths = " × ".join(str(hi-lo+1) for lo,hi in bounds)
    event = ("总和" if zh else "Sum") + f" {symbol} {target}"
    steps = [domains, ("有序结果数" if zh else "Ordered outcomes") + f" = {widths} = {total}", event]
    # List the number of matching continuations in ascending first-draw
    # order when it fits. The structured result always includes every row.
    detail = ("按首次数值顺序 " if zh else "By first draw ") + " + ".join(map(str, rows))
    if len(detail) <= 48:
        steps.append(detail)
    steps.append(("符合条件" if zh else "Matching outcomes") + f" = {hits}")
    value = f"{hits}/{total}"
    if ratio.denominator != total or ratio.denominator == 1:
        value += " = " + (str(ratio.numerator) if ratio.denominator == 1
                          else f"{ratio.numerator}/{ratio.denominator}")
    result = dict(name="概率" if zh else "Probability", value=value, unit="")
    return dict(steps=steps, answer=output_lines(dict(results=[result]))[0], results=[result],
                counts=dict(matches=hits, total=total, byFirst=rows,
                            numerator=ratio.numerator, denominator=ratio.denominator))


def output_schema():
    from ..mcp.core import sequence, text
    from ..planner import obj, STRING

    row = obj(name=text(NAME_LIMIT), value=STRING, unit={"type": "string", "enum": [""]})
    count = dict(type="integer", minimum=0, maximum=rules.POPULATION_LIMIT)
    labels = dict(sequence(dict(type="integer", minimum=0, maximum=rules.LABEL_LIMIT),
                           0, rules.POPULATION_LIMIT), uniqueItems=True)
    outcomes = obj(groups=sequence(labels, 1, rules.PREDICATE_LIMIT), overlap=labels,
                   winners=labels, total=dict(count, minimum=1), numerator=dict(type="integer", minimum=0, maximum=LIMIT),
                   denominator=dict(type="integer", minimum=1, maximum=LIMIT))
    joint = dict(type="integer", minimum=0, maximum=rules.JOINT_LIMIT)
    return dict(type="object", oneOf=[
        obj(steps=sequence(STRING, 1, MAX_EVENTS), answer=STRING, results=sequence(row, 1, 1),
            counts=obj(matches=joint, total=dict(joint, minimum=1), numerator=joint,
                       denominator=dict(joint, minimum=1), byFirst=sequence(joint, 1, rules.POPULATION_LIMIT))),
        obj(steps=sequence(STRING, 1, MAX_EVENTS), answer=STRING, results=sequence(row, 1, MAX_EVENTS)),
        obj(steps=dict(type="array", items=STRING, minItems=1), answer=STRING,
            results=sequence(row, 1, 1), outcomes=outcomes),
        obj(steps=dict(type="array", items=STRING, minItems=1), answer=STRING,
            results=sequence(row, 1, 1), outcomes=outcomes,
            mass=obj(winning=STRING, total=STRING))])


def integer_inputs(args, *, weighted=False):
    fields(args, "first last conditions match language" + (" weighting" if weighted else ""))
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


def _integer_draw(args, *, weighted=False):
    first, last, mode, tests = integer_inputs(args, weighted=weighted)
    *groups, overlap, winners = rules.integer_draw(first, last, mode, tests)
    total = int(rules.ARITHMETIC["add"](rules.ARITHMETIC["subtract"](last, first), 1))
    count = len(winners)
    zh = args["language"] == "zh"
    steps, extra = [], {}
    if weighted:
        line, numerator, denominator, ratio = _weighted_labels(args, winners, total)
        steps.append(line)
        extra["mass"] = dict(winning=numerator, total=denominator)
    else:
        numerator, denominator = str(count), str(total)
        ratio = _ratio(count, total)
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
    value = f"{numerator}/{denominator}"
    reduced = f"{ratio.numerator}/{ratio.denominator}"
    if value != reduced:
        value += " = " + reduced
    results = [dict(name="概率" if zh else "Probability", unit="", value=value)]
    return dict(steps=steps, results=results, **extra, answer=output_lines(dict(results=results))[0],
                outcomes=dict(groups=groups, overlap=overlap, winners=winners, total=total,
                              numerator=ratio.numerator, denominator=ratio.denominator))


def solve(value):
    fields(value,"op title args")
    verbatim(value["title"],110)
    if value["op"] == "sum_draw":
        return _sum_draw(value["args"])
    if value["op"] in ("integer_draw", "weighted_integer"):
        return _integer_draw(value["args"], weighted=value["op"] == "weighted_integer")
    require(value["op"] in ("finite_draws", "weighted_draws"), "Choose a supported sampling operation.")
    weights = None
    if value["op"] == "weighted_draws":
        sizes, weights, replacement, names, events = weighted_fields(value["args"])
    else:
        sizes, replacement, names, events = operands(value["args"])
    total = 0
    for size in sizes:
        total = rules.ARITHMETIC["add"](total,size)
    steps, results = [], []
    for name, event in zip(names,events,strict=True):
        if weights is not None:
            expression, answer = _weighted_probability(sizes, weights, replacement, event)
        else:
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
