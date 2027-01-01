"""Editable data plots on the shared drawing surface."""
from fractions import Fraction
from graphlib import CycleError, TopologicalSorter
from math import ceil, cos, dist, sin, tau

from ..lean import guards, runtime as rules
from ..planner import verbatim
from ..subjects.geometry import label_position
from .figures import PALETTE, array, exact, fields, fmt, line, mark, number, rational_label, require, share
from .graphics import axis_ticks, chart_scale

# Typed comparisons select the allowed sides of the exact data-space guide.
SIDES = {"none": (False, False, False), "lt": (True, False, False),
         "le": (True, True, False), "eq": (False, True, False),
         "ge": (False, True, True), "gt": (False, False, True)}
BAR_AXES = ("horizontal", "vertical")
LINE_PATTERNS = ("solid", "dashed")


def _named(rows, keys, minimum, limit):
    names = []
    for row in array(rows, minimum, limit):
        fields(row, "name " + keys)
        names.append(verbatim(row["name"], 16))
    require(guards.distinct(names), "Give each data row its own name.")


def _unit(args):
    unit = verbatim(args["unit"], 12, optional=True)
    require(not unit or unit.strip(), "Supply a measurement unit or an empty string.")
    return unit


def partition(args):
    """Return exact amounts in declaration order. Never compute two unknowns."""
    fields(args, "parts total unit", "angles")
    _unit(args)
    rows = args["parts"]
    _named(rows, "value", 2, len(PALETTE))
    angles = array(args.get("angles", []), 0, len(rows))
    require(all(type(i) is int and 1 <= i <= len(rows) for i in angles)
            and angles == sorted(set(angles)), "List angle positions once in part order.")
    amounts = [number(r["value"]) if r["value"] is not None else None for r in rows]
    known = sum((x for x in amounts if x is not None), Fraction())
    missing = amounts.count(None)
    if args["total"] is None:
        require(not missing, "A remainder needs a stated total.")
        total = known
    else:
        total = number(args["total"])
    require(rules.balanced(total, known, missing),
            "Use a positive total and matching parts with at most one remainder.")
    result = []
    for row, amount in zip(rows, amounts):
        if amount is None:
            amount = rules.ARITHMETIC["subtract"](total, known)
        ratio, percent = share(amount, total)
        if Fraction(percent[:-1]) != ratio * 100:
            percent = "≈" + percent
        result.append((row["name"], exact(amount), ratio, percent))
    return result


def _label(x, y, width, value, color="ink", **extra):
    return mark("text", color, x, y, text=value, cell=width, **extra)


def bar_data(args):
    key = "changes" if "changes" in args else "readings"
    fields(args, f"{key} initial labels unit highlight", "orientation guide work scales")
    require(args.get("orientation", "horizontal") in BAR_AXES, "Choose the bar direction.")
    guide = args.get("guide")
    if guide is not None:
        fields(guide, "value label pattern")
        number(guide["value"])
        verbatim(guide["label"], 16, optional=True)
        require(guide["pattern"] in LINE_PATTERNS, "Choose the reference line pattern.")
    _unit(args)
    levels = key == "changes"
    values = [number(v) for v in array(args[key], 1, rules.MAX_BARS - int(levels))]
    count = len(values) + int(levels)
    names = array(args["labels"], 0, count)
    require(not names or len(names) == count and guards.distinct(
        [verbatim(s, 16) for s in names]), "Give each reading a distinct name or omit all names.")
    require(args["highlight"] in rules.BAR_CHOICES, "Choose min, max or none.")
    start = args["initial"]
    require(not levels or start is not None, "Give the initial level before applying changes.")
    return None if start is None else number(start), values


def bars(args):
    initial, readings = bar_data(args)
    if "changes" in args:
        initial, readings = None, rules.levels(initial, readings)
    return _bars(args, initial, readings)


def bar_annotation(row):
    """Tag literals and category occurrences before resolving any values."""
    def operand(item):
        if isinstance(item, dict):
            fields(item, "ref")
            return ("ref", verbatim(item["ref"], 16))
        return ("number", number(item))

    if isinstance(row, dict) and "value" in row:
        fields(row, "name value")
        return "value", (("number", number(row["value"])),)
    fields(row, "name operation left right")
    require(row["operation"] in rules.BAR_OPERATIONS, "Choose a supported bar calculation.")
    return row["operation"], (operand(row["left"]), operand(row["right"]))


def same_bar_annotation(draft, reading):
    """Compare operand identities, even when different references give equal heights."""
    op, before = bar_annotation(draft)
    other, after = bar_annotation(reading)
    if op != other:
        return False
    if op == "value":
        return before == after
    # Intern exact tagged operands together. Geometry.barOperands only uses
    # equality and permits a swap for addition and multiplication alone.
    symbols = before + after
    return rules.same_bar_operands(op, *(symbols.index(s) for s in symbols))


DIFFERENCE_ORDER = ("valueMinusReference", "referenceMinusValue")


def deviation_rows(args):
    """Expand one shared reference into the original ordered operand protocol."""
    fields(args, "deviations rows unit orientation highlight")
    comparison = args["deviations"]
    fields(comparison, "reference order")
    order = comparison["order"]
    require(order in DIFFERENCE_ORDER, "Specify the subtraction order.")
    reference = comparison["reference"]
    number(reference)
    rows = []
    for observation in array(args["rows"], 1, rules.MAX_BARS):
        fields(observation, "name value")
        value = observation["value"]
        number(value)
        left, right = (value, reference) if order == DIFFERENCE_ORDER[0] else (reference, value)
        rows.append(dict(name=observation["name"], operation="subtract", left=left, right=right))
    return dict(rows=rows, unit=args["unit"], orientation=args["orientation"], highlight=args["highlight"])


def computed_values(args):
    if isinstance(args, dict) and "deviations" in args:
        args = deviation_rows(args)
    fields(args, "rows unit orientation highlight")
    _unit(args)
    require(args["orientation"] in BAR_AXES, "Choose the bar direction.")
    require(args["highlight"] in rules.BAR_CHOICES, "Choose min, max or none.")
    names, links, formulas = [], [], {}
    graph = TopologicalSorter()
    for row in array(args["rows"], 1, rules.MAX_BARS):
        op, operands = bar_annotation(row)
        name = verbatim(row["name"], 16)
        names.append(name)
        formulas[name] = op, operands
        refs = [value for kind, value in operands if kind == "ref"]
        links.extend((name, ref) for ref in refs)
        graph.add(name, *refs)
    try:
        order = list(graph.static_order())
    except CycleError:
        order = []
    # The sort is a proposed execution order only. Lean checks exact coverage
    # (including duplicates and unknown names) and every dependency edge.
    require(guards.bar_binding(names, order, links),
            "Give each bar a distinct name and reference only defined bars without cycles.")
    values = {}
    for name in order:
        op, operands = formulas[name]
        parts = [values[x] if kind == "ref" else x for kind, x in operands]
        values[name] = parts[0] if op == "value" else rules.checked_bar(op, *parts)
    return [values[name] for name in names]


def computed_bars(args):
    values = computed_values(args)
    data = dict(args, labels=[row["name"] for row in args["rows"]])
    return _bars(data, None, values, rational_label)


def _bars(args, initial, readings, format_value=exact):
    rows = rules.comparison_bars(initial, readings, args["highlight"])
    values = [value for value, _ in rows]
    steps = []
    if "work" in args:
        from ..subjects import samples
        require(initial is None and "changes" not in args, "Supply directly measured bars for statistics.")
        steps = samples.working(args["work"],values)
        require(args["unit"] == args["work"]["yUnit"], "Use the bar measurement unit for statistics.")
    reserve = len(steps)*38
    guide = args.get("guide")
    if guide:
        values.append(number(guide["value"]))
    vertical = args.get("orientation") == "vertical"
    # One data-space axis for both orientations, including zero, negative
    # values and any reference outside the observed range.
    axis = "y" if vertical else "x"
    ticks = axis_ticks(args.get("scales",[]),{axis:[0,*values]}).get(axis,[])
    low,high = (ticks[0],ticks[-1]) if ticks else (min(0,*values),max(0,*values))
    start, stop = (302-reserve, 26) if vertical else (192, 652)
    scale = Fraction(stop-start, high-low) if high > low else Fraction()
    origin = start - low*scale if scale else Fraction(start+stop, 2)
    cross_start, cross_end = (48, 720) if vertical else ((56, 356) if guide else (32, 380))

    def point(value, cross):
        return (cross, value) if vertical else (value, cross)

    if not vertical:
        cross_end -= reserve + (20 if ticks else 0)
    drawing = [line("ink", *point(origin,cross_start), *point(origin,cross_end))]
    if ticks:
        # Keep all numbered marks on the value axis. Data labels and guides
        # retain their own space, including for a zero-height measurement.
        spacing = abs(stop-start)/(len(ticks)-1)
        require(spacing >= 30, "Use fewer ticks to keep the scale legible.")
        if vertical:
            cross_start = 88
        edge = cross_start if vertical else cross_end
        drawing.append(line("ink", *point(start,edge), *point(stop,edge)))
        for tick in ticks:
            pos = rules.affine(origin,scale,tick)
            side = -1 if vertical else 1
            drawing.append(line("ink", *point(pos,edge), *point(pos,edge+side*7)))
            drawing.append(_label(*point(pos,edge+side*(44 if vertical else 18)),
                                  76 if vertical else spacing-2, format_value(tick)))
    else:
        drawing.append(_label(*point(origin,23 if vertical else (382-reserve if guide else 15)),32,"0"))
    pitch = (cross_end-cross_start) / len(rows)
    require(not steps or (start >= 110 if vertical else pitch >= 32),
            "Separate long calculations from crowded bar charts.")
    facts = []
    for i, (value, chosen) in enumerate(rows):
        name = args["labels"][i] if args["labels"] else str(i+1)
        label = format_value(value) + (" " + args["unit"] if args["unit"] else "")
        color, key = "orange" if chosen else "blue", f"bar{i}"
        center = cross_start + (i + .5)*pitch
        end = rules.affine(origin, scale, value)
        if end != origin:
            size = abs(end-origin)
            require(size >= 3, "A bar is too small to display on this scale.")
            drawing.append(mark("box", color, *point(min(origin,end), center-11), *point(size,22), id=key))
        else:
            drawing.append(mark("line", color, *point(origin,center-11), *point(origin,center+11), id=key))
        if vertical:
            drawing.extend([_label(center, 337-reserve, pitch-6, name, color, owner=key),
                            _label(center, 377-reserve, pitch-6, label, color, owner=key)])
        else:
            drawing.extend([_label(87, center, 164, name, color, owner=key),
                            _label(766, center, 192, label, color, owner=key)])
        if chosen:
            star = (center+27, (origin+end)/2) if vertical else (880,center)
            drawing.append(_label(*star, 28, "★", color, owner=key))
        facts.append(f"{name} {label}" + (f" ({args['highlight']})" if chosen else ""))
    if guide:
        level = rules.affine(origin, scale, values[-1])
        count = 16 if guide["pattern"] == "dashed" else 1
        step = (cross_end-cross_start)/(2*count-1)
        for i in range(count):
            pos = cross_start + 2*i*step
            drawing.append(line("purple", *point(level,pos), *point(level,pos+step)))
        value = exact(values[-1]) + (" " + args["unit"] if args["unit"] else "")
        caption = guide["label"]
        if vertical:
            y = min(276-reserve, max(25, level))
            if caption:
                drawing.append(_label(810, y, 164, caption, "purple"))
            drawing.append(_label(810, y+36 if caption else level, 164, value, "purple"))
        else:
            drawing.append(_label(level, 25, 256, (caption+" "+value).strip(), "purple"))
        facts.append((caption+" "+value).strip())
    for i,step in enumerate(steps,1):
        drawing.append(_label(450,376-reserve+38*i,850,step,"green"))
    return drawing, "\n".join([", ".join(facts), *steps])


def sector_labels(args, rows):
    """Use the exact share that determines the sector, never its rounded percentage."""
    labels = {}
    for index in args.get("angles", []):
        ratio = rows[index-1][2]
        angle = rules.affine(0, 360, ratio)
        labels[index] = f"{rational_label(angle)}°"
    return labels


def pie(args, *, square=False):
    rows = partition(args)
    angles = sector_labels(args, rows)
    # Lesson sketches have a 400 × 400 viewport. Keep the circle round,
    # with a separate, indexed legend below it instead of to its right.
    cx, cy, radius, reach = (200, 116, 78, 97) if square else (208, 200, 146, 175)

    def radial(turn, r):
        angle = tau * float(turn)
        return cx + r*sin(angle), cy - r*cos(angle)

    drawing, facts, labels = [], [], []
    unit = args["unit"]
    if unit:
        drawing.append(_label(347, 27, 102, unit) if square else _label(745, 26, 180, unit))
    start = Fraction()
    for i, (name, amount, ratio, percent) in enumerate(rows):
        end = start + ratio
        color, key = PALETTE[i], f"slice{i}"
        binding = {}
        if ratio:
            require(ratio * tau * radius >= 5, "A sector is too narrow to display.")
            middle = radial((start + end)/2, reach)
            require(all(dist(middle, p) >= 38 for p in labels), "Sector labels are too close.")
            labels.append(middle)
            steps = max(2, ceil(90*ratio))
            arc = [v for j in range(steps+1) for v in radial(start + ratio*j/steps, radius)]
            outline = arc if ratio == 1 else [cx, cy, *arc, cx, cy]
            drawing.append(mark("line", color, *outline, id=key))
            binding = dict(owner=key)
            drawing.append(_label(*middle, 36, str(i+1), color, **binding))
        if square:
            y = 240 + 35*i
            columns = ((15, 26), (88, 118), (188, 78), (267, 76), (352, 90)) if angles else (
                (15, 26), (109, 158), (246, 110), (351, 96))
        else:
            y = 200 + (i-(len(rows)-1)/2)*66 - (12 if i+1 in angles else 0)
            columns = ((445, 40), (582, 228), (745, 94), (845, 106))
        if i+1 in angles:
            x, width = columns[4] if square else columns[1]
            drawing.append(_label(x, y if square else y+30, width, angles[i+1], color, **binding))
        for (x, width), value, ink in zip(columns[:4], (str(i+1), name, amount, percent),
                                         (color, color, "ink", color), strict=True):
            drawing.append(_label(x, y, width, value, ink, **binding))
        quantity = f"{amount} {unit}" if unit else amount
        detail = f"{percent}, {angles[i+1]}" if i+1 in angles else percent
        facts.append(f"{name} {quantity} ({detail})")
        start = end
    return drawing, ", ".join(facts)


def scatter_data(args):
    fields(args, "samples xLabel yLabel guide")
    rows = args["samples"]
    _named(rows, "x y", 1, 8)
    for key in ("xLabel", "yLabel"):
        verbatim(args[key], 36, optional=True)
    points = [(r["name"], number(r["x"]), number(r["y"])) for r in rows]
    guide = args["guide"]
    selected = set()
    if guide is not None:
        fields(guide, "axis value select")
        axis, op = guide["axis"], guide["select"]
        require(axis in ("x", "y") and isinstance(op, str) and op in SIDES,
                "Supply one fixed axis and a supported comparison.")
        value = number(guide["value"])
        exact(value)
        selected = {name for name,x,y in points
                    if rules.selected(x if axis == "x" else y, value, *SIDES[op])}
    return points, selected


def scatter(args):
    points, selected = scatter_data(args)
    guide = args["guide"]

    def scale(axis, lo, hi):
        values = [r[axis] for r in args["samples"]]
        if guide and guide["axis"] == axis:
            values.append(guide["value"])
        return chart_scale(values, lo, hi)

    left, right, top, bottom = 98, 872, 51, 310
    px, xticks = scale("x", left+22, right-24)
    py, yticks = scale("y", bottom-22, top+22)
    drawing = [line("ink", left, top, left, bottom, right, bottom)]
    for ticks in (xticks, yticks):
        require(guards.distinct([exact(t) for t in ticks]), "Use distinct, readable tick values.")
    for tick in xticks:
        x = px(tick)
        drawing.extend([line("ink", x, bottom, x, bottom+6), _label(x, 337, 90, fmt(tick))])
    for tick in yticks:
        y = py(tick)
        drawing.extend([line("ink", left-6, y, left, y), _label(45, y, 86, fmt(tick))])
    for key,y in (("yLabel",23),("xLabel",377)):
        if args[key]:
            drawing.append(_label(480, y, 710, args[key]))
    wires = []
    if guide:
        v = guide["value"]
        ends = (((px(v),top),(px(v),bottom)) if guide["axis"] == "x" else
                ((left,py(v)),(right,py(v))))
        wires.append(ends)
        drawing.append(mark("line", "purple", *ends[0], *ends[1], id="guide"))
    occupied = [(450, 0, 450, 38), (450, 360, 450, 53), (45, 200, 55, 200)]
    positions = [(px(r["x"]), py(r["y"])) for r in args["samples"]]
    for i, (x,y) in enumerate(positions):
        require(all(dist((x,y), p) >= 34 for p in positions[:i]),
                "Separate coincident or crowded data points.")
        occupied.append((x,y,15,15))
    for i, ((name,_,_), (x,y)) in enumerate(zip(points, positions)):
        key = f"sample{i}"
        drawing.append(mark("line","blue", x-5,y, x+5,y, x,y, x,y-5, x,y+5, id=key))
        if name in selected:
            drawing.append(mark("circle","orange", x,y,14))
        width = min(178, max(42, 18*len(name)+8))
        shift = width/2+21
        options = [(x+dx,y+dy) for dx,dy in ((0,-34),(0,34),(shift,0),(-shift,0),
                                             (shift,-30),(-shift,-30),(shift,30),(-shift,30))]
        u,v = label_position(options, width, wires, occupied)
        drawing.append(_label(u,v,width,name,"blue",owner=key))
    if guide:
        # Label the fixed coordinate without covering a sample on the line.
        axis, value = guide["axis"], guide["value"]
        if axis == "x":
            options = ((px(value)+dx, y) for y in range(58,294,36) for dx in (66,-66))
        else:
            options = ((x, py(value)+dy) for x in range(839,152,-76) for dy in (-22,22))
        u,v = label_position(options, 116, wires, occupied)
        drawing.append(_label(u,v,116,f"{axis}={fmt(value)}","purple",owner="guide"))
    return drawing, ""
