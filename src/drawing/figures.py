"""Small deterministic coordinate and text drawings. No evaluation of model code."""
from fractions import Fraction
from itertools import accumulate, combinations, pairwise
from math import cos, hypot, isfinite, sin, tau
from typing import NamedTuple
from ..planner import clean, verbatim
from .drawing_commands import MAX_MARKS, SKETCH_REF
from .locations import PassageText
from ..subjects import geometry
from ..lean import guards, runtime as rules
from ..subjects.geometry import InvalidFigure, require

PALETTE = ("blue", "orange", "green", "purple", "red")
SPAN_STYLES = ("bracket", "underline", "box", "circle")


def fields(args, required, optional=""):
    keys = set(required.split())
    require(isinstance(args, dict) and keys <= args.keys() <= keys | set(optional.split()),
            "Expected fields " + required + (", optional " + optional if optional else "") + ".")


def array(value, lo, hi):
    require(isinstance(value, list) and lo <= len(value) <= hi, f"Expected an array of {lo}–{hi} values.")
    return value


def number(x):
    require(type(x) in (float, int) and -1000000 <= x <= 1000000, "Use finite numbers within ±1000000.")
    return Fraction(str(x))


def flag(value):
    require(type(value) is bool, "Expected a boolean.")
    return value


def index(x, n):
    require(type(x) is int and 0 <= x < n, f"Expected a zero-based index below {n}.")
    return x


def fmt(x):
    display = float(x)
    require(isfinite(display) and (not x or display != 0), "Number is outside display precision.")
    return f"{display:.8g}"


def exact(value):
    label = fmt(value)
    require(Fraction(label) == value, "The measurement needs more display precision.")
    return label


def rational_label(value):
    """Use a compact exact fraction when decimal formatting would round."""
    decimal = fmt(value)
    label = decimal if Fraction(decimal) == value else str(value)
    require(len(label) <= 16, "The exact value is too long for a label.")
    return label


def mark(kind, color, *points, **extra):
    require(2 <= len(points) <= 194 and all(isfinite(v) and 0 <= v <= (400 if i % 2 else 900)
                                           for i, v in enumerate(points)), "Geometry is outside the board.")
    return dict(type=kind, color=color, points=[round(float(v), 3) for v in points], **extra)


def text(x, y, caption, color="ink", **extra):
    return mark("text", color, x, y, text=clean(caption, 48), **extra)


def line(color, *points):
    return mark("line", color, *points)


def quadratic_samples(coefficients, low, high):
    """Build the stroke with exact rational increments from the Lean worksheet.

    Library.quadratic_increment gives f(t+h) = f(t) + f'(t)h + ah².
    Keep the 81 screen samples local and check the far endpoint independently.
    """
    def at(x):
        return rules.library("quadratic_derivative",(*coefficients,x))

    (start,_),(slope,_) = at(low)
    step = (high-low)/80
    values = {}
    for i in range(81):
        h = step*i
        values[low+h] = start + h*(slope + coefficients[0]*h)
    require(values[high] == at(high)[0][0], "The curve does not reach the verified endpoint.")
    return values


class QuadraticStudy(NamedTuple):
    fixed: str
    moving: str
    coefficients: tuple[Fraction, Fraction, Fraction]
    anchor: Fraction
    lines: list[tuple[Fraction, Fraction, Fraction]]
    tangent: tuple[Fraction, Fraction] | None
    domain: tuple[Fraction, Fraction]

    def value(self, x):
        a, b, c = self.coefficients
        return (a*x+b)*x+c


def secant_data(args):
    fields(args, "coefficients anchor samples tangent", "domain names")
    fixed, moving = (clean(n, 4) for n in array(args.get("names", ["A", "B"]), 2, 2))
    require(fixed != moving, "Use different names for the anchor and moving point.")
    a, b, c = map(number, array(args["coefficients"], 3, 3))
    anchor = number(args["anchor"])
    samples = list(map(number, array(args["samples"], 1, 4)))
    require(len(set(samples)) == len(samples), "Provide distinct sample coordinates.")
    tangent = flag(args["tangent"])
    xs = [anchor, *samples]
    if "domain" in args:
        low, high = map(number, array(args["domain"], 2, 2))
        require(low <= min(xs) <= max(xs) <= high and low < high, "Point outside the function domain.")
    else:
        low, high = min(xs)-1, max(xs)+1

    lines = [(x, *rules.quadratic_line(a, b, c, anchor, x)) for x in samples if x != anchor]
    require(lines or tangent, "Coincident points have no secant. Specify a supported tangent.")
    return QuadraticStudy(fixed, moving, (a,b,c), anchor, lines,
                          rules.quadratic_line(a, b, c, anchor, anchor) if tangent else None, (low,high))


def secant(args, *, square=False):
    study = secant_data(args)
    fixed, moving, (a,b,_), anchor, lines, tangent, (low,high) = study
    f = study.value
    values = [f(low), f(high)]
    if a and low <= -b/(2*a) <= high:
        values.append(f(-b/(2*a)))
    ymin, ymax = min(values), max(values)
    if ymin == ymax:
        ymin, ymax = ymin-1, ymax+1

    # Keep scale captions clear of the axes in both the wide and square views.
    left, right, top, bottom = (72, 370, 28, 174) if square else (94, 560, 46, 334)

    def xy(x, y):
        return left+(right-left)*(x-low)/(high-low), bottom-(bottom-top)*(y-ymin)/(ymax-ymin)

    def caption(row, label, color, **extra):
        x, y = (200, 234+27*row) if square else (727, 42+58*row)
        return text(x, y, label, color, **extra)

    drawing = [mark("arrow", "ink", left, bottom, right+20, bottom),
               mark("arrow", "ink", left, bottom, left, top-18),
               text(left, bottom+23, fmt(low)), text(right, bottom+23, fmt(high)),
               text(left/2-2, top, fmt(ymax)), text(left/2-2, bottom, fmt(ymin))]
    curve = quadratic_samples(study.coefficients,low,high)
    drawing.append(line("ink", *(v for x,y in curve.items() for v in xy(x,y))))
    drawing.append(mark("circle", "blue", *xy(anchor, f(anchor)), 7, id="anchor"))
    drawing.append(caption(0, f"{fixed} ({fmt(anchor)}, {fmt(f(anchor))})", "blue", owner="anchor"))
    facts = [f"{fixed}({fmt(anchor)}, {fmt(f(anchor))})"]
    for i, (x, slope, _) in enumerate(lines):
        color = ("orange", "purple", "red", "green")[i]
        key = "p"+str(i)
        drawing.extend([line(color, *xy(anchor, f(anchor)), *xy(x, f(x))),
                        mark("circle", color, *xy(x, f(x)), 6, id=key),
                        caption(i+1, f"{moving}({fmt(x)}, {fmt(f(x))})  m={fmt(slope)}", color, owner=key)])
        facts.append(f"{moving}({fmt(x)}, {fmt(f(x))}), m = {fmt(slope)}")
    if tangent:
        derivative, _ = tangent
        ends = [low, high]
        if derivative:
            x_left, x_right = sorted(anchor+(y-f(anchor))/derivative for y in (ymin, ymax))
            ends = [max(low, x_left), min(high, x_right)]
        require(ends[0] < ends[1], "Extend the domain to show the tangent.")
        drawing.append(line("blue", *(v for x in ends for v in xy(x, f(anchor)+derivative*(x-anchor)))))
        drawing.append(caption(len(lines)+1, f"f′({fmt(anchor)}) = {fmt(derivative)}", "blue"))
        facts.append(f"f′({fmt(anchor)}) = {fmt(derivative)}")
    return drawing, ". ".join(facts)+"."


# Four components need at most 8 endpoint labels, 40 circles, 9 strokes
# and one caption, within the shared 64-mark drawing limit.
INTERVAL_LIMIT = 4


def _line_width(rows):
    return 480 if len(rows)==1 else 580


def interval_rows(args):
    """Preserve every component and both flags for independent verification."""
    return _interval_layout(args)[0]


def _interval_layout(args):
    """Canonical spatial order, with an absent bound only on the outside of a ray."""
    require(isinstance(args,dict), "Give a number-line object.")
    if "intervals" in args:
        fields(args, "intervals")
        parts = array(args["intervals"], 1, INTERVAL_LIMIT)
    else:
        fields(args, "lower upper includeLower includeUpper")
        parts = [args]
    rows = []
    for part in parts:
        require(isinstance(part, dict) and ("lower" in part or "upper" in part),
                "Give at least one finite bound per interval.")
        fields(part, ("lower includeLower " if "lower" in part else "") +
                     ("upper includeUpper" if "upper" in part else ""))
        rows.append(tuple((number(part[k]), flag(part["include"+k.title()])) if k in part else None
                          for k in ("lower", "upper")))
    rows.sort(key=lambda pair: (pair[0] is not None, pair[0] and pair[0][0]))
    require(all(a[1] and b[0] for a,b in zip(rows,rows[1:])),
            "An unbounded end must face out of the number line.")
    ends, shared = [], set()
    for i,(lower,upper) in enumerate(rows):
        if lower is not None:
            if i and rules.open_join(ends[-1][0], lower[0], ends[-1][1], lower[1]):
                shared.add(i)
            else:
                ends.append(lower)
        if upper is not None:
            ends.append(upper)
    span = ends[-1][0]-ends[0][0]
    for (l,_),(r,_) in zip(ends,ends[1:]):
        gap = max(44, 9*(len(exact(l))+len(exact(r)))+12)
        require(rules.endpoint_gap(l,r,span,_line_width(rows),gap),
                "Use increasing, separate intervals with room for each endpoint label.")
    return rows, ends, shared


def interval(args):
    rows, ends, shared = _interval_layout(args)
    width = _line_width(rows)
    low,high = ends[0][0],ends[-1][0]
    def project(x):
        return 450 if low == high else 450-width//2+width*(x-low)/(high-low)

    out, labels = [], []
    previous = 64
    for i,(lower,upper) in enumerate(rows):
        start = project(lower[0]) if lower else None
        finish = project(upper[0]) if upper else None
        if lower and i not in shared:
            out.append(line("ink",previous,214,start-12,214))
        if upper:
            previous = finish+12
        if lower and upper:
            out.append(line("blue",start+12,214,finish-12,214))
        elif lower:
            out.append(mark("arrow","blue",start+12,214,836,214))
        else:
            out.append(mark("arrow","blue",finish-12,214,64,214))
        l = ("[" if lower[1] else "(")+exact(lower[0]) if lower else "(−∞"
        r = exact(upper[0])+("]" if upper[1] else ")") if upper else "∞)"
        labels.append(l+", "+r)
    if rows[-1][1]:
        out.append(mark("arrow","ink",previous,214,836,214))
    for v,filled in ends:
        x = project(v)
        out.extend([mark("circle","blue",x,214,12),text(x,268,exact(v))])
        if filled:
            out.extend(mark("circle","blue",x,214,r) for r in (2,5,8,11))
    caption = " ∪ ".join(labels)
    if len(caption) <= 48:
        out.append(text(450,116,caption,"blue",cell=820))
    return out, caption


def measurements(row):
    """Convert the named sample fields from an independent operand reading."""
    if "samples" in row:
        return dict(name=row["name"],points=[[p["x"],p["y"]] for p in row["samples"]])
    return row


def series_points(row):
    """One exact representation for checking measurements and plotting them."""
    if isinstance(row,dict) and "phases" in row:
        fields(row, "name initial phases")
        pairs = [(Fraction(0), number(row["initial"]))]
        for phase in array(row["phases"], 1, 15):
            fields(phase, "duration rate")
            duration, rate = number(phase["duration"]), number(phase["rate"])
            require(duration > 0, "Each phase needs a positive duration.")
            x,y = pairs[-1]
            end = rules.affine(y, rate, duration)
            require(x+duration <= 1000000 and abs(end) <= 1000000,
                    "Phase endpoints exceed the plot range.")
            pairs.append((x+duration, end))
        return pairs
    if isinstance(row,dict) and "points" in row:
        fields(row, "name points")
        pairs = [tuple(map(number, array(p, 2, 2))) for p in array(row["points"], 2, 16)]
        require(all(p[0] < q[0] for p, q in zip(pairs, pairs[1:])), "Series x must increase.")
        return pairs
    if isinstance(row,dict) and "speed" in row:
        fields(row,"name initial speed target")
        start,speed,target = (number(row[k]) for k in ("initial","speed","target"))
        require(speed>0 and start!=target, "A speed needs distinct endpoints and a positive magnitude.")
        rate = speed if start<target else -speed
    else:
        fields(row, "name initial rate target")
        start,rate,target = (number(row[k]) for k in ("initial","rate","target"))
    require(rate and (target-start)/rate > 0, "A constant rate must lead toward its target.")
    duration = (target-start)/rate
    require(duration <= 1000000, "Choose smaller time values for this scale.")
    return [(0,start),(duration,rules.affine(start,rate,duration))]


class PlotLabelFormat(InvalidFigure):
    """Keep the set of writable slots separate from all measured quantities."""

    def __init__(self, axes, names):
        self.axes, self.names = axes, names
        super().__init__(f"Use axis units of up to {guards.AXIS_LABEL_LIMIT} characters "
                         f"and series names of 1–{guards.SERIES_NAME_LIMIT} characters.")


def plot_labels(args):
    units = [verbatim(s, 80) for s in array(args["units"], 2, 2)] if "units" in args else []
    names = [verbatim(row["name"], 80, True) for row in args.get("lines", [])]
    axes = [i for i, s in enumerate(units) if not guards.axis_labels([s])]
    rejected = [i for i, s in enumerate(names) if not guards.series_names([s if s.strip() else ""])]
    if axes or rejected:
        raise PlotLabelFormat(axes, rejected)
    return ([clean(s, guards.AXIS_LABEL_LIMIT) for s in units],
            [clean(s, guards.SERIES_NAME_LIMIT) for s in names])


# At most eight distinct point labels for crossings on the shared board.
# A coincident interval is ambiguous even when all intersections are requested.
MAX_CROSSINGS = 8


def crossing_request(value, count, turns_only=False):
    """Validate the requested multiplicity and optional horizontal reference."""
    if flag(turns_only):
        require(count == 1 and value is False, "Turn labels alone need one trace without crossings.")
    if value is False:
        return 0, None
    if isinstance(value, dict):
        fields(value, "level")
        require(count == 1, "A reference level requires one trace.")
        return MAX_CROSSINGS, number(value["level"])
    require(count == 2 and (value is True or value == "all"),
            "Specify a unique crossing or all crossings between two traces.")
    return (1 if value is True else MAX_CROSSINGS), None


def _crossings(first, second):
    # Adjacent segments can both contain the same endpoint. Deduplicate
    # exact intersections before projection, preserving left-to-right order.
    hits = set()
    for a,b in zip(first,first[1:]):
        for c,d in zip(second,second[1:]):
            if b[0] < c[0] or d[0] < a[0]:
                continue
            hit = geometry.crossing(a,b,c,d,segments=True)
            if hit is not None:
                hits.add(hit)
    return sorted(hits)


# Each point consumes a dot and a numeric label. Seven columns and three
# series, including axes and legend, stay within the shared 64-mark budget.
MAX_CATEGORIES = 7
MAX_TRACES = 3


def categorical_rows(args):
    fields(args, "categories lines yLabel")
    categories = [verbatim(c, 16) for c in array(args["categories"], 2, MAX_CATEGORIES)]
    require(guards.distinct(categories), "Use a distinct name for every column.")
    title = verbatim(args["yLabel"], 24, True)
    rows = []
    for row in array(args["lines"], 1, MAX_TRACES):
        fields(row, "name values")
        values = array(row["values"], len(categories), len(categories))
        rows.append((verbatim(row["name"], guards.SERIES_NAME_LIMIT), tuple(map(number, values))))
    require(guards.distinct([name for name, _ in rows]), "Use distinct series names.")
    return categories, rows, title


def categorical_series(args):
    categories, rows, axis = categorical_rows(args)
    values = [v for _, trace in rows for v in trace]
    low, high = min(values), max(values)
    if low == high:
        low, high = low-1, high+1
    step = Fraction(660, len(categories)-1)
    xs = [135+i*step for i in range(len(categories))]

    def height(v):
        return rules.affine(292, -178, (v-low)/(high-low))

    out = [mark("arrow", "ink", 96, 338, 864, 338),
           mark("arrow", "ink", 96, 338, 96, 68)]
    if axis:
        out.append(text(109, 30, axis, cell=190))
    for v in (low, high):
        out.append(text(42, height(v), rational_label(v), cell=78))
    for x, name in zip(xs, categories):
        out.append(text(x, 369, name, cell=min(172, int(step)-10)))

    wires = [((96,338),(864,338)), ((96,338),(96,68))]
    points = {}
    for i, (name, ys) in enumerate(rows):
        color = PALETTE[i]
        start = 221+220*i
        out.extend([line(color, start, 30, start+26, 30), text(start+116, 30, name, color, cell=168)])
        trace = [(x, height(y)) for x, y in zip(xs, ys)]
        wires.extend(zip(trace, trace[1:]))
        out.append(line(color, *(v for point in trace for v in point)))
        for x, v in zip(xs, ys):
            points.setdefault((x, v), []).append(color)

    # One exact label at a shared value, with a separate ring for every owner.
    captions, groups = [], []
    for (x, v), colors in points.items():
        y = height(v)
        for i, color in enumerate(colors):
            out.append(mark("circle", color, x, y, 5+i*4))
        label = rational_label(v)
        captions.append((colors[0] if len(colors)==1 else "ink", label))
        positions = [(x+dx,y+dy) for dx in (0,25,-25,46,-46) for dy in (-30,30,-47,47,-64,64)]
        groups.append((positions, min(78, len(label)*10+5)))
    occupied = [(450,30,432,17), (450,369,432,18), (42,114,40,16), (42,292,40,16)]
    start = len(occupied)
    geometry.reserve_group(groups, wires, occupied)
    for (color, label), (x,y,width,_) in zip(captions, occupied[start:], strict=True):
        out.append(text(x,y,label,color,cell=2*width))
    return out, ""


def series(args):
    if "categories" in args:
        return categorical_series(args)
    fields(args, "lines", "intersection units turnsOnly")
    points = [series_points(row) for row in array(args["lines"], 1, 3)]
    turns_only = args.get("turnsOnly", False)
    capacity, level = crossing_request(args.get("intersection",False),len(points),turns_only)
    units, names = plot_labels(args)
    data = list(zip(names, points, strict=True))
    xs, ys = zip(*(p for _, pairs in data for p in pairs))
    xmin, xmax, ymin, ymax = min(xs), max(xs), min(ys), max(ys)
    if ymin == ymax:
        ymin, ymax = ymin-1, ymax+1

    def xy(p):
        x, y = p
        return rules.affine(100,680,(x-xmin)/(xmax-xmin)), rules.affine(327,-220,(y-ymin)/(ymax-ymin))

    out = [mark("arrow", "ink", 100, 327, 826, 327), mark("arrow", "ink", 100, 327, 100, 72),
           text(99, 368, fmt(xmin)), text(780, 368, fmt(xmax)), text(43, 103, fmt(ymax)),
           text(43, 314, fmt(ymin))]
    if "units" in args:
        ux, uy = units
        out += [text(845, 368, ux), text(45, 50, uy)]
    if turns_only:
        # Add scale ticks for endpoint values when space permits. Keep
        # vertex symbols and coordinate pairs exclusively for turns.
        scale = [103,314]
        for endpoint in (points[0][0],points[0][-1]):
            _,y = xy(endpoint)
            if all(abs(y-pos) >= 38 for pos in scale):
                out.extend([line("ink",94,y,100,y),text(43,y,rational_label(endpoint[1]),cell=80)])
                scale.append(y)
    wires = [((100,327),(826,327)),((100,327),(100,72))]
    wires += [(xy(a),xy(b)) for _,pairs in data for a,b in zip(pairs,pairs[1:])]
    occupied = [(m["points"][0],m["points"][1],min(100,9*len(m["text"])),16)
                for m in out if m["type"]=="text"]

    hits = []
    if level is not None:
        require(ymin <= level <= ymax, "The trace does not reach the requested level.")
        reference = [(xmin,level),(xmax,level)]
        left,right = map(xy,reference)
        wires.append((left,right))
        out.append(line("purple",*left,*right))
        hits = _crossings(points[0], reference)
    elif capacity:
        hits = _crossings(*points)
    labels = []

    for i, (name, pairs) in enumerate(data):
        color = PALETTE[i]
        occupied.append((160+i*277,36,96,16))
        out += [text(160+i*277, 36, name, color), line(color, *(v for p in pairs for v in xy(p)))]
        vertices = pairs
        if turns_only:
            vertices = [b for a,b,c in zip(pairs,pairs[1:],pairs[2:])
                        if rules.slope_change(*geometry.delta(a,b), *geometry.delta(b,c))]
            require(vertices, "The trace has no changes of slope to mark.")
        for p in vertices:
            x, y = xy(p)
            out.append(mark("circle", color, x, y, 5))
            if len(data) == 1 and p not in hits:
                labels.append((p,color,f"({fmt(p[0])}, {fmt(p[1])})"))
    if capacity:
        require(rules.crossing_budget(len(hits),capacity,MAX_MARKS-len(out)-len(labels)),
                "A unique crossing is required." if capacity == 1 else
                "Mark between one and eight isolated intersections within the drawing budget.")
    captions = []
    for i,hit in enumerate(hits):
        x,y = xy(hit)
        for other in hits[:i]:
            u,v = xy(other)
            require((x-u)**2+(y-v)**2 >= 22**2, "Crossing marks are too close at this scale.")
        out.append(mark("circle","red",x,y,10))
        caption = f"({rational_label(hit[0])}, {rational_label(hit[1])})"
        captions.append(caption)
        labels.append((hit,"red",caption))
    groups = []
    for p,_,caption in labels:
        x,y = xy(p)
        width = min(254,len(caption)*15+8)
        positions = [(x+dx,y+dy) for dx in (0,40,-40,72,-72,105,-105)
                     for dy in (-32,32,-49,49,-66,66,-86,86)]
        groups.append((positions,width))
    base = len(occupied)
    geometry.reserve_group(groups,wires,occupied)
    for (_,color,caption),(u,v,w,_) in zip(labels,occupied[base:],strict=True):
        out.append(mark("text",color,u,v,text=caption,cell=2*w))
    return out, ", ".join(captions)


def shade(color, x, y, width, rows):
    """Fill an inset band with one editable zigzag stroke."""
    return line(color, *(v for j in range(rows)
                         for u in ((x, x+width) if j%2 == 0 else (x+width, x))
                         for v in (u, y+4*j)))


def share(part, total):
    require(total > 0 and rules.contains(0, total, True, True, part),
            "The part must be within the positive total.")
    ratio = rules.ARITHMETIC["divide"](part, total)
    return ratio, fmt(100*ratio)+"%"


def shares(args):
    fields(args, "groups")
    out, labels = [], []
    for i, group in enumerate(array(args["groups"], 1, 4)):
        name, part, total = array(group, 3, 3)
        part, total = number(part), number(total)
        ratio, percent = share(part, total)
        y = 35+i*96
        out += [text(122, y+20, clean(name, 12)), mark("box", "ink", 250, y, 435, 44),
                text(794, y+20, percent, PALETTE[i])]
        if part:
            width = rules.affine(0,435,ratio)
            out.append(mark("box", PALETTE[i], 250, y, width, 44))
            if width>8:
                out.append(shade(PALETTE[i], 254, y+6, width-8, 9))
        labels.append(f"{name} {percent}")
    return out, ", ".join(labels)


def _minutes(value):
    require(isinstance(value, str) and value.isascii(), "Use a same-day clock time.")
    h, _, m = value.partition(":")
    require(1 <= len(h) <= 2 and len(m) == 2 and h.isdecimal() and m.isdecimal()
            and int(m) < 60 and (int(h) < 24 or value == "24:00"), "Use H:MM or HH:MM.")
    return Fraction(60*int(h)+int(m))


def bounds(bar, unit):
    parse = _minutes if unit == "clock" else number
    return parse(bar["start"]), parse(bar["end"])


def range_data(args):
    fields(args, "bars unit overlap")
    flag(args["overlap"])
    unit = clean(args["unit"], 8, True)
    require(unit == args["unit"], "Use one compact unit.")
    rows = []
    for bar in array(args["bars"], 2, 6):
        fields(bar, "name start end")
        name = clean(bar["name"], 16)
        require(name == bar["name"], "Use a compact bar name without extra whitespace.")
        start, end = bounds(bar, unit)
        require(start < end, "Each bar must start before its end on the same scale.")
        rows.append((name, start, end))
    require(guards.distinct([name for name,_,_ in rows]), "Give each bar a distinct name.")
    return rows


def ranges(args):
    rows = range_data(args)
    clock = args["unit"] == "clock"
    unit = "min" if clock else args["unit"]

    def label(v):
        if clock:
            h,m = divmod(int(v), 60)
            return f"{h:02}:{m:02}"
        return exact(v)

    values = {v for _,a,b in rows for v in (a,b)}
    low, high = min(values), max(values)
    x = {v: rules.affine(240, 580, (v-low)/(high-low)) for v in values}
    out, answer, highlight = [], "", None
    if args["overlap"]:
        _, left, right = rows[0]
        for _,a,b in rows[1:]:
            left, right, size = rules.shared(left, right, a, b)
        width = x[right]-x[left]
        if size:
            require(width >= 8, "The common interval is too small to highlight on this scale.")
            highlight = x[left]+2, width-4
            out.append(line("orange", x[left], 332, x[left], 344, x[right], 344, x[right], 332))
        answer = (str(int(size)) if clock else label(size)) + (" "+unit if unit else "")
        out.append(text(max(360, min(735, (x[left]+x[right])/2)), 373, "∩ = "+answer, "orange", cell=310))
    elif unit and not clock:
        out.append(text(530, 372, unit))

    for i,(name,a,b) in enumerate(rows):
        y = 28 + 312*(i+0.5)/len(rows)
        start, end = x[a], x[b]
        require(end-start >= 8, "The bar is too small to show on this scale.")
        out += [text(96, y, name, cell=178), mark("box", "blue", start, y-9, end-start, 18)]
        if highlight:
            u, length = highlight
            out.append(shade("orange", u, y-6, length, 4))
        if end-start >= 130:
            out += [text(x[v], y-26, label(v), "blue", cell=126) for v in (a,b)]
        else:
            out.append(text(min(782, (start+end)/2), y-26, label(a)+" – "+label(b), "blue", cell=224))
    return out, answer


def projection_line(args):
    """Normalize the two disjoint input contracts before comparing source readings."""
    if "axis" in args or "value" in args:
        fields(args, "point axis value", "name footName")
        require(args["axis"] in ("x", "y"), "Specify the fixed axis.")
        v = number(args["value"])
        return (1, 0, v) if args["axis"] == "x" else (0, 1, v)
    from .layers import normalized_line
    fields(args, "point a b c", "name footName")
    return normalized_line(args)


def projection(args):
    a, b, c = projection_line(args)
    if a and b:
        from .constructions import oblique_projection
        return oblique_projection(args, (a, b, c))
    x, y = map(number, array(args["point"], 2, 2))
    v = c
    vertical = not b
    axis = "x" if vertical else "y"
    ends = ((v,0),(v,1)) if vertical else ((0,v),(1,v))
    foot = geometry.perpendicular((x,y), *ends)
    distance = abs(x-foot[0])+abs(y-foot[1])
    require(distance, "The point already lies on the line.")
    sign = (1 if x > v else -1) if vertical else (-1 if y > v else 1)
    def p(u, w):
        return (450+sign*w, 205+u) if vertical else (450+u, 205+sign*w)
    desc = f"({fmt(foot[0])}, {fmt(foot[1])})"
    name = clean(args.get("name", "P"), 8)
    if "footName" in args:
        foot_name = clean(args["footName"],8)
        require(foot_name != name, "Use distinct names for the input point and its foot.")
        desc = foot_name+desc
    return [line("ink", *p(-174, 0), *p(174, 0)), line("blue", *p(0, 0), *p(0, 144)),
            line("red", *p(20, 0), *p(20, 20), *p(0, 20)), mark("circle","blue",*p(0,144),6),
            text(*p(-109, 148), f"{name}({fmt(x)}, {fmt(y)})","blue"), text(*p(72, 80), fmt(distance)),
            text(*p(-54, -42), desc), text(*p(137, -48), f"{axis}={fmt(v)}")], desc+" · "+fmt(distance)


# The 900 × 400 drawing has room for five lifelines and five message rows.
MAX_ACTORS = 5
MAX_MESSAGES = 5


def sequence_rows(args):
    fields(args, "actors messages")
    actors = [verbatim(name, 16) for name in array(args["actors"], 2, MAX_ACTORS)]
    require(guards.distinct(actors), "Give each participant a distinct name.")
    rows = []
    for message in array(args["messages"], 1, MAX_MESSAGES):
        row = array(message, 2 if len(actors) == 2 else 3, 3)
        sender = index(row[0], len(actors))
        # Only a two-party exchange has a unique implicit recipient.
        recipient = 1-sender if len(row) == 2 else index(row[1], len(actors))
        require(sender != recipient, "A message must reach a different participant.")
        rows.append((sender, recipient, verbatim(row[-1], 22)))
    return actors, rows


def sequence(args):
    actors, rows = sequence_rows(args)
    margin = 160 if len(actors) == 2 else 90
    step = (900-2*margin)/(len(actors)-1)
    positions = [margin+i*step for i in range(len(actors))]
    out = []
    for x, name in zip(positions, actors):
        out.extend([text(x, 30, name, cell=min(2*margin, step)-12),
                    line("ink", x, 61, x, 382)])
    for i, (sender, recipient, label) in enumerate(rows):
        a, b = positions[sender], positions[recipient]
        y = 105+i*67
        # Keep each label in the gap beside its sender, clear of intervening lifelines.
        center = a + (step/2 if b > a else -step/2)
        out.extend([mark("arrow", PALETTE[sender], a, y, b, y),
                    text(center, y-24, label, PALETTE[sender], cell=min(480, step-16))])
    return out, ""


class Passage(NamedTuple):
    tokens: list[str]
    ids: list[str]
    spans: list[tuple[int, int, str]]
    pairs: list[tuple[int, int]]
    breaks: set[int]
    insertions: set[int]
    source: str
    notes: tuple[tuple[str,str], ...] = ()


def _fragment(value, limit):
    require(isinstance(value, str) and 0 < len(value) <= limit and value.replace("\t", " ").isprintable(),
            f"Use 1–{limit} printable characters per fragment. Put separate sentences in lines.")
    return value


def _source_parts(source, tokens, indices, row):
    """Read the source once in order. Only separators between parts can be implicit."""
    error = (f"Line {row+1} text parts must reconstruct source in order. Copy punctuation and "
             "internal spaces exactly. Omit separator spaces at part edges. Use insert for supplied words.")
    cursor, previous, trailing = 0, None, ""
    for i in indices:
        part = tokens[i]
        body = part.strip()
        leading = part[:len(part)-len(part.lstrip())]
        start = cursor
        while start < len(source) and source[start].isspace():
            start += 1
        separator = source[cursor:start]
        # A displayed insertion can have a space on each side while the
        # original sentence contains just one separator. Never duplicate it.
        if previous is not None and i > previous+1 and leading == trailing == separator:
            leading = ""
        explicit = trailing + leading
        require(source.startswith(body, start) and
                (explicit == separator or previous is not None and not explicit),
                f"Check part {i+1} at source character {start+1}. {error}")
        split = start-len(leading)
        if previous is not None:
            # A separator omitted from both fragments can fit on the next cell
            # when the previous one already fills the 32-character transport slot.
            if not explicit and len(tokens[previous])+len(separator)>32:
                split = cursor
            tokens[previous] += source[cursor:split]
        cursor = start+len(body)
        tokens[i] = source[split:cursor]
        previous, trailing = i, part[len(part.rstrip()):]
    require(previous is not None and source[cursor:] == trailing, error)
    tokens[previous] += trailing
    require(all(len(tokens[i]) <= 32 for i in indices), "Split a long text part into shorter parts.")


def _named_passage(args, *, check_marks=True):
    """Resolve only explicit part IDs. Never search for a word in a prompt."""
    fields(args, "lines spans pointers", "requirements notes")
    tokens, positions, sources, breaks, insertions = [], {}, [], set(), set()
    copies, speakers = [], []
    for row, item in enumerate(array(args["lines"], 1, 2)):
        fields(item, "source parts")
        source = _fragment(item["source"], 256)
        require(source.strip(), "An annotation line needs source text.")
        sources.append(source)
        if row:
            breaks.add(len(tokens))
        original, gaps = [], []
        spacing = ""
        for part in array(item["parts"], 1, 32):
            fields(part, "id", "insert between copyFrom" if isinstance(part, dict) and "insert" in part else "text")
            key = part["id"]
            require(isinstance(key, str) and SKETCH_REF.fullmatch(key) and key not in positions,
                    "Use unique lowercase part IDs across all lines (1–8 letters or digits, letter first).")
            require(len(positions) < 32, "Use at most 32 parts across all lines.")
            positions[key] = len(tokens)
            require(("text" in part) != ("insert" in part), "Each part needs either text or insert.")
            if "insert" in part:
                word = _fragment(part["insert"], 24)
                require(word.strip(), "Supply a visible insertion.")
                if "between" in part:
                    gaps.append((len(original), array(part["between"], 2, 2)))
                if "copyFrom" in part:
                    copies.append((len(tokens), word, part["copyFrom"]))
                insertions.add(len(tokens))
                tokens.append("[" + word + "]")
            else:
                token = _fragment(part["text"], 32)
                if not token.strip():
                    # Whitespace has no visible endpoint. Retain its ID until
                    # references have been checked, but give it no drawing cell.
                    positions[key] = None
                    spacing += token
                    continue
                if spacing:
                    token = spacing + token
                    spacing = ""
                original.append(len(tokens))
                tokens.append(token)
        if spacing and original:
            tokens[original[-1]] += spacing
        _source_parts(source, tokens, original, row)
        # The order of visible source parts is independent of inserted words.
        ids = {v:k for k,v in positions.items() if v is not None}
        boundary = ["^", *(ids[i] for i in original), "$"]
        for offset, pair in gaps:
            require(all(isinstance(key, str) for key in pair)
                    and rules.anchored(*pair, boundary[offset], boundary[offset+1]),
                    "Place the insertion between its two declared original neighbors.")

    def resolve(key):
        require(isinstance(key, str) and positions.get(key) is not None, "Reference a visible, declared part ID.")
        return positions[key]

    spans, pairs = [], []
    for span in array(args["spans"], 0, 10):
        fields(span, "start label", "end exact speaker style showLabel")
        if "showLabel" in span:
            flag(span["showLabel"])
        require(span.get("style", "bracket") in SPAN_STYLES, "Choose a supported text mark.")
        a, b = resolve(span["start"]), resolve(span.get("end", span["start"]))
        lo = max((cut for cut in breaks if cut <= a), default=0)
        hi = min((cut for cut in breaks if cut > a), default=len(tokens)) - 1
        require(rules.within_line(lo, a, b, hi),
                "A bracket must run forward within one source line. Link separate lines with pointers.")
        require(all(rules.laminar(a, b, u, v) for u, v, _ in spans),
                "Bracket ranges must be disjoint or nested.")
        caption = _fragment(span["label"], 18)
        require(caption.strip() and (a,b,caption) not in spans, "Use distinct, nonempty bracket labels.")
        if "exact" in span or "speaker" in span:
            visible = "".join(tokens[a:b+1]).strip()
            exact = _fragment(span["exact"], 320) if "exact" in span else visible
            # Brackets on an inserted token are presentation. Its unadorned
            # operand still identifies exactly that one inserted token.
            if a == b and a in insertions and exact == tokens[a][1:-1]:
                exact = tokens[a]
            speaker = resolve(span["speaker"]) if "speaker" in span else None
            require(rules.bracket(exact, visible, True),
                    "The bracket endpoints must select the exact declared text, including internal spaces.")
            if speaker is not None:
                speaker_line = sum(cut <= speaker for cut in breaks)
                quote_line = sum(cut <= a for cut in breaks)
                require(speaker not in insertions and rules.quoted_by(
                        speaker_line, speaker, speaker+1, quote_line, a, b+1),
                        "The speaker must be an original part outside their own quotation on the same line.")
                speakers.append((speaker, a, b))
        spans.append((a,b,caption))
    for pair in array(args["pointers"], 0, 4):
        fields(pair, "from to")
        a, b = resolve(pair["from"]), resolve(pair["to"])
        require(a != b and (a,b) not in pairs, "Use distinct pointer endpoints and no duplicate arrows.")
        pairs.append((a,b))
    original = PassageText(tuple(sources))
    references = original.note_pairs(args.get("notes", []))
    require(not references or not insertions, "Written references must use the original passage.")
    notes = tuple(tuple(_fragment(f"“{original.text(r)}”", 48) for r in pair)
                  for pair in references)
    if check_marks:
        require(spans or pairs or notes, "Add a bracket, a pointer or a written reference.")
        for who, first, last in speakers:
            incoming = [(tail, head) for tail, head in pairs if head == first]
            claims = sum(start == first for _, start, _ in speakers)
            require(rules.unique_owner(claims, len(incoming)) and rules.attribution(
                who, first, last, *incoming[0], who not in insertions),
                "Link each speaker directly to the first part of their own quoted text.")
        for i, word, ref in copies:
            j = resolve(ref)
            separated = j not in insertions and any(k not in insertions
                                                   for k in range(min(i,j)+1, max(i,j)))
            require(rules.copied(word, tokens[j].strip(), separated,
                                        (i,j) in pairs or (j,i) in pairs),
                    "Link the ellipsis to the identical original word in a separate phrase.")
    limits = args.get("requirements", {})
    fields(limits, "", "spans pointers example")
    if "example" in limits:
        flag(limits["example"])
    for key, items, maximum in (("spans", spans, 10), ("pointers", pairs, 4)):
        if key in limits:
            require(type(limits[key]) is int and 0 <= limits[key] <= maximum and len(items) == limits[key],
                    f"Supply exactly the declared number of {key}.")
    return Passage(tokens, [k for k,v in positions.items() if v is not None], spans, pairs,
                   breaks, insertions, "\n".join(sources), notes)


def passage(args, *, check_marks=True):
    """Check every range and endpoint before placing any marks."""
    if isinstance(args, dict) and "lines" in args:
        return _named_passage(args, check_marks=check_marks)
    fields(args, "tokens spans", "links pointers")
    require(("links" in args) != ("pointers" in args), "Supply pointers between token indices.")
    tokens = [_fragment(t, 32) for t in array(args["tokens"], 1, 32)]
    spans, pairs = [], []
    for span in array(args["spans"], 1, 10):
        a,b,label = array(span, 3, 3)
        a,b = index(a,len(tokens)), index(b,len(tokens))
        require(rules.within_line(0, a, b, len(tokens)-1) and "".join(tokens[a:b+1]).strip(),
                "Span needs a nonempty source range.")
        require(all(rules.laminar(a, b, u, v) for u, v, _ in spans),
                "Bracket ranges must be disjoint or nested.")
        spans.append((a,b,clean(label,18)))
    size = len(tokens) if "pointers" in args else len(spans)
    for pair in array(args.get("links", args.get("pointers")), 0, 4):
        a,b = (index(v,size) for v in array(pair,2,2))
        if "pointers" in args:
            require(tokens[a].strip() and tokens[b].strip(), "Pointers must target visible tokens.")
        require(a != b, "Select distinct pointer endpoints.")
        pairs.append((a,b))
    return Passage(tokens, [f"t{i}" for i in range(len(tokens))], spans, pairs, set(), set(), "".join(tokens))


def _annotation_colors(data, *, token_pointers):
    """Share a pointer's color only with spans unambiguously linked to it."""
    # The passage contract permits four pointers. Reserve the remaining
    # palette colors for independent spans, including shared endpoints.
    arrows = ("purple", "green", "orange", "blue")[:len(data.pairs)]
    independent = [color for color in PALETTE if color not in arrows]
    incident = [set() for _ in data.spans]
    for i, pair in enumerate(data.pairs):
        for endpoint in pair:
            if token_pointers:
                owners = [j for j, (start, end, _) in enumerate(data.spans)
                          if start <= endpoint <= end]
                if len(owners) != 1:
                    continue
                endpoint, = owners
            incident[endpoint].add(i)
    # Keep pointer ownership for connected spans. For independent marks the
    # semantic role, never the text of the selected token, determines the ink.
    roles = list(dict.fromkeys(label for (_,_,label), edges in zip(data.spans, incident) if not edges))
    inks = {role: independent[i % len(independent)] for i,role in enumerate(roles)}
    spans = [arrows[next(iter(edges))] if len(edges) == 1 else
             independent[i % len(independent)] if edges else inks[data.spans[i][2]]
             for i, edges in enumerate(incident)]
    # Larger ungrouped passages may reuse colors. Do not falsely encode groups
    # if a repeated role needs more distinct colors than the free palette.
    groups = [(row[2], color) for row, color, edges in zip(data.spans, spans, incident) if not edges]
    if len(roles) < len(groups):
        require(guards.colors(groups), "Separate the marked roles into fewer color groups.")
    return spans, arrows


def _span_stroke(style, color, left, right, baseline, y, square):
    """Bind each outline to the actual token cells on its displayed row."""
    if style == "bracket":
        return line(color, left, y-9, left, y, right, y, right, y-9)
    if style == "underline":
        return line(color, left, y, right, y)
    top = baseline - (15 if square else 19)
    bottom = baseline + (15 if square else 19)
    if style == "box":
        return line(color, left, top, right, top, right, bottom, left, bottom, left, top)
    # A closed oval fits multi-character ranges without covering adjacent words.
    cx, rx, ry = (left+right)/2, (right-left)/2, (bottom-top)/2
    points = [(cx + rx*cos(tau*i/48), baseline + ry*sin(tau*i/48)) for i in range(49)]
    return line(color, *(v for p in points for v in p))


def annotation(args, *, square=False):
    """Lay out complete tokens before projecting any spans or pointer endpoints."""
    data = passage(args)
    named = "lines" in args
    board = 400 if square else 900
    available = board-60

    def width(s):
        return 12+sum((22 if square else 29) if ord(c)>255 else (13 if square else 18) for c in s)

    def visible(i):
        return not named or args["spans"][i].get("showLabel", True)

    widths = [width(token) for token in data.tokens]
    if data.breaks:
        # Give short, individually labeled tokens room for their captions
        # when the expanded line fits without wrapping.
        wide = widths.copy()
        for i,(start, end, label) in enumerate(data.spans):
            if start == end and visible(i):
                wide[start] = max(wide[start], width(label))
        cut, = data.breaks
        for a, b in ((0, cut), (cut, len(widths))):
            if sum(wide[a:b]) <= available:
                widths[a:b] = wide[a:b]
    offsets = list(accumulate(widths, initial=0))
    cuts = []
    start = 0
    for i, w in enumerate(widths):
        require(w <= available, "Split long tokens at a word boundary.")
        if i in data.breaks or offsets[i+1]-offsets[start] > available:
            cuts.append(i)
            start = i
    require(len(cuts) < 3, "Split this passage into shorter clauses.")

    def sections(breaks):
        return zip((0, *breaks), (*breaks, len(widths)))

    # Keep the minimum row count and explicit line breaks. At most two
    # automatic breaks are possible, so all feasible positions fit here.
    def splits(breaks):
        return sum(a < cut <= b for cut in breaks for a,b,_ in data.spans)

    initial = splits(cuts)
    if initial:
        best = (initial, available)
        for candidate in combinations(range(1, len(widths)), len(cuts)):
            if not data.breaks.issubset(candidate):
                continue
            longest = max(offsets[b]-offsets[a] for a,b in sections(candidate))
            score = (splits(candidate), longest)
            if longest <= available and score[0] < initial and score < best:
                cuts, best = candidate, score
    rows = [list(zip(data.tokens[a:b], widths[a:b])) for a,b in sections(cuts)]
    lengths = [offsets[b]-offsets[a] for a,b in sections(cuts)]

    # Reserve a separate line for each requested explanation. Marks on the
    # passage still have to fit below their own row before the footer begins.
    note_height = 44
    bottom_edge = 400 - note_height * len(data.notes)
    height = bottom_edge/len(rows)
    first = min(180, height*.44)
    if named and len(rows)==2:
        first = 80
    out, cells = [], []
    for row, words in enumerate(rows):
        x = (board-lengths[row])/2
        for token,w in words:
            i = len(cells)
            if token.strip():
                color = "purple" if i in data.insertions else "ink"
                out.append(mark("text", color, x+w/2, first+row*height, text=token, id=data.ids[i], cell=w))
            cells.append((x,x+w,row))
            x += w
    ends = [len(out)]
    anchors, reserved = [], []
    span_colors, pointer_colors = _annotation_colors(data, token_pointers="pointers" in args)
    for i, (start,end,label) in enumerate(data.spans):
        style = args["spans"][i].get("style", "bracket") if named else "bracket"
        caption = min(board-20, width(label)) if visible(i) else 0
        runs = []
        for row in range(cells[start][2], cells[end][2]+1):
            section = [(l,r) for l,r,k in cells[start:end+1] if k == row]
            runs.append((section[0][0],section[-1][1],row))
        longest = max(runs,key=lambda box: box[1]-box[0])
        anchors.append(longest)
        color = span_colors[i]
        for run in runs:
            x, right, row = run
            center = max(caption/2,min(board-caption/2,(x+right)/2))
            l,r = (min(x,center-caption/2),max(right,center+caption/2)) if run==longest else (x,right)
            used = {n for k,n,u,v in reserved if k==row and u<r and l<v}
            level = next((n for n in range(3) if n not in used),None)
            require(level is not None, "Too many nested brackets.")
            pitch = 44 if named and len(rows)>1 else 53
            y = first+row*height+(22+39*level if square else 32+pitch*level)
            padding = (34 if square else 40) if caption else 5
            require(y+padding <= (row+1)*height, "Separate crowded annotations into steps.")
            reserved.append((row,level,l,r))
            out.append(_span_stroke(style, color, x, right, first+row*height, y, square))
            if caption and run==longest:
                out.append(text(center,y+(16 if square else 21),label,color,cell=caption))
        ends.append(len(out))

    targets = cells if "pointers" in args else anchors
    for i,(a,b) in enumerate(data.pairs):
        (l,r,source),(u,v,dest) = targets[a],targets[b]
        x,target = (l+r)/2,(u+v)/2
        require(source != dest or x != target, "Select distinct pointer endpoints.")
        # Separate arrowheads inside a shared cell without moving the cell.
        incoming = [j for j,(_,end) in enumerate(data.pairs) if end == b]
        if len(incoming) > 1:
            intervals = len(incoming)-1
            target += (incoming.index(i)-intervals/2)*min(22, (v-u)*.7/intervals)
        lift = min(first-7,(39+8*i) if square else (57+14*i))
        if named:
            lift = min(57, first-7-10*(len(data.pairs)-1)) + 10*i
        top, bottom = first+source*height, first+dest*height
        route = [x,top-16,x,top-lift]
        if source != dest:
            lane = 6+i*6
            route.extend([lane,top-lift,lane,bottom-lift])
        color = pointer_colors[i]
        out.extend([line(color,*route,target,bottom-lift),
                    mark("arrow",color,target,bottom-lift,target,bottom-16)])
        ends.append(len(out))
    if data.notes:
        # Keep short passages together instead of pinning notes to the page edge.
        last = max(max(item["points"][1::2]) for item in out)
        bottom_edge = min(bottom_edge, last + 42)
    for i, (term, referent) in enumerate(data.notes):
        # Draw an equality sign between the two source literals. Its strokes
        # and both captions form a single step even on a notes-only board.
        left, right = width(term), width(referent)
        room = available - 44
        scale = min(1, room/(left+right))
        require(scale >= .6, "Use shorter reference phrases or a wider board.")
        left, right = left*scale, right*scale
        x = (board+left-right)/2
        y = bottom_edge + (i+.5)*note_height
        out.extend([mark("text", "green", x-22-left/2, y, text=term, cell=left),
                    line("green", x-10, y-4, x+10, y-4),
                    line("green", x-10, y+4, x+10, y+4),
                    mark("text", "green", x+22+right/2, y, text=referent, cell=right)])
        ends.append(len(out))
    return out, ends


def annotate(args):
    if isinstance(args, dict) and isinstance(args.get("requirements"), dict) and "example" in args["requirements"]:
        require(flag(args["requirements"]["example"]) == ("example" in args),
                "Supply exactly the declared illustration.")
    if not isinstance(args, dict) or "example" not in args:
        return annotation(args)[0], ""
    # A shared binary example belongs beside the source. Each sentence
    # supplies a typed constraint, never a model-drawn or inferred state.
    args = args.copy()
    example = args.pop("example")
    require("lines" in args, "Use named lines for a shared example.")
    fields(example, "count subject on off claims")
    n = example["count"]
    require(type(n) is int and 1 <= n <= 8, "Use one to eight objects.")
    subject, on, off = (clean(example[k], 16) for k in ("subject", "on", "off"))
    require(on != off, "Use distinct state labels.")
    rows = array(args["lines"], 1, 2)
    claims = array(example["claims"], len(rows), len(rows))
    counts = {"all": lambda k:k == n, "none": lambda k:k == 0,
              "some": lambda k:k > 0, "notAll": lambda k:k < n}
    for claim in claims:
        fields(claim, "rule state truth")
        require(isinstance(claim["rule"], str) and claim["rule"] in counts
                and claim["state"] in ("on","off") and type(claim["truth"]) is bool,
                "Give each claim a quantifier, an on or off state and a Boolean truth value.")
    # Prefer showing both states when the constraints permit more than one example.
    def satisfies(k, claim):
        amount = k if claim["state"] == "on" else n-k
        return counts[claim["rule"]](amount) == claim["truth"]
    active = next((k for k in (*range(1,n),0,n) if all(satisfies(k,c) for c in claims)), None)
    require(active is not None, "No shared example satisfies all the declared claims.")
    marks, _ = annotation(args, square=True)
    ids = {m["id"]: m["points"][1] for m in marks if "id" in m}
    for row, claim in zip(rows, claims):
        y = next(ids[p["id"]] for p in row["parts"] if p["id"] in ids)
        marks.append(text(425, y, "✓" if claim["truth"] else "✗", "green" if claim["truth"] else "red", cell=36))
    marks.extend([line("ink", 458, 30, 458, 370), text(680, 49, subject, cell=398)])
    columns = min(n, 4)
    for i in range(n):
        lit = i < active
        size = min(columns, n-(i//columns)*columns)
        x = 680 + (i%columns-(size-1)/2)*102
        y = 179 if n <= 4 else 120+150*(i//columns)
        color = "orange" if lit else "ink"
        marks.append(mark("circle", color, x, y, 21))
        if lit:
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                marks.append(line(color,x+27*dx,y+27*dy,x+38*dx,y+38*dy))
        marks.append(text(x,y+58,on if lit else off,color,cell=96))
    return marks, ""


def step_segments(reading):
    """Convert named MCP interval records into the renderer's ordered operand rows."""
    rows = []
    for r in reading["segments"]:
        rule = "value" if "value" in r else "slope intercept"
        fields(r, "low high includeLow includeHigh " + rule)
        rows.append([r["low"], r["high"], *(r[k] for k in rule.split()), r["includeLow"], r["includeHigh"]])
    return rows


def step_coefficients(segment):
    """Use exact (low, high, slope, intercept) for both comparison and rendering."""
    a, b, *coefficients = map(number, array(segment, 5, 6)[:-2])
    return a, b, coefficients[0] if len(coefficients) == 2 else Fraction(0), coefficients[-1]


def piecewise(args):
    """Each endpoint is on its own line. Membership is checked per branch before drawing."""
    fields(args, "segments", "units domain")
    rows = []
    endpoints = {}
    for segment in array(args["segments"], 1, 5):
        a, b, slope, intercept = step_coefficients(segment)
        start, end = map(flag, segment[-2:])
        require(a < b and (not rows or rows[-1][1] <= a), "Order intervals without overlapping.")
        if rows:
            require(rules.step_join("domain" in args, rows[-1][1] == a, rows[-1][-1], start),
                    "A boundary cannot have two values. Cover each internal boundary of a full domain exactly once.")
        values = []
        for x in (a, b):
            y = rules.affine(intercept, slope, x)
            require(rules.line_mark(-slope, 1, intercept, x, y), "Endpoint is off the specified line.")
            closed = rules.contains(a, b, start, end, x)
            endpoints[x, y] = closed or endpoints.get((x, y), False)
            values.append(y)
        rows.append((a, b, *values, start, end))
    lo, hi = rows[0][0], rows[-1][1]
    if "domain" in args:
        low, high, left, right = array(args["domain"], 4, 4)
        require((number(low), number(high), flag(left), flag(right)) == (lo, hi, rows[0][-2], rows[-1][-1]),
                "Endpoint membership must agree with the supplied domain.")
    heights = sorted({y for _, y in endpoints})
    minimum, maximum = min(0, heights[0]), max(0, heights[-1])
    units, _ = plot_labels(args)
    x_unit, caption = units or ("x", "y")
    # Reserve the arrowhead and a full-width glyph per character at the
    # board's 27 px text size. The top band is clear of all step markers.
    width = 27 * len(caption) + 16
    axis = ((100, 342), (100, 30))
    x, y = geometry.label_position([(55, 30), (118 + width/2, 30)], width, [axis],
                                   [(100, 30, 14, 14)])
    out = [mark("arrow", "ink", 100, 342, 825, 342), mark("arrow", "ink", 100, 342, 100, 30),
           text(825, 378, x_unit), text(x, y, caption)]
    xs = {v: rules.affine(130, 600, (v-lo)/(hi-lo)) for v in sorted({x for x, _ in endpoints})}
    ys = {v: rules.affine(307, -238, (v-minimum)/(maximum-minimum or 1)) for v in heights}
    require(all(q-p > 42 for p, q in pairwise(xs.values())),
            "Adjacent boundaries are too close to display.")
    require(all(p-q >= 30 for p, q in pairwise(ys.values())),
            "Endpoint heights are too close to display.")
    for a, b, first, last, _, _ in rows:
        # Stop at the rim along the stroke, keeping excluded points hollow.
        dx, dy = xs[b]-xs[a], ys[last]-ys[first]
        trim = 10 / hypot(dx, dy)
        out.append(line("blue", xs[a]+trim*dx, ys[first]+trim*dy, xs[b]-trim*dx, ys[last]-trim*dy))
    for value, pos in xs.items():
        out.extend([line("ink", pos, 338, pos, 346), text(pos, 372, rational_label(value))])
    for value, pos in ys.items():
        out.append(text(54, pos, rational_label(value)))
    for (x, y), closed in endpoints.items():
        for r in ((2, 5, 8, 10) if closed else (10,)):
            out.append(mark("circle", "blue", xs[x], ys[y], r))
    require(len(out) <= MAX_MARKS, "Too many marks. Use fewer intervals.")
    return out, ""


DIRECTIONS = {"up": 1, "down": -1, "hold": 0}


def displacement(args):
    moves = isinstance(args,dict) and "moves" in args
    fields(args, "start moves" if moves else "start changes", "unit")
    unit = clean(args.get("unit", ""), 6, True)
    levels = [number(args["start"])]
    for change in array(args["moves" if moves else "changes"], 1, 5):
        if moves:
            fields(change, "direction distance")
            direction = change["direction"]
            require(isinstance(direction,str) and direction in DIRECTIONS, "Use up, down or hold.")
            amount = number(change["distance"])
            require(amount >= 0 and (amount == 0) == (direction == "hold"),
                    "Supply a positive distance for movement and zero for a pause.")
            levels.append(rules.affine(levels[-1],amount,DIRECTIONS[direction]))
        else:
            levels.append(levels[-1]+number(change))
    lo, hi = min(0, *levels), max(0, *levels)
    require(lo < hi, "The scale requires two distinct levels.")

    def y(v):
        return rules.affine(340,-282,(v-lo)/(hi-lo))

    out = [mark("arrow", "ink", 122, 372, 122, 24), line("ink", 106, y(0), 820, y(0))]
    for value in sorted(set([0, *levels])):
        out += [line("ink", 112, y(value), 130, y(value)), text(61, y(value), fmt(value)+unit)]
    for i, (a, b) in enumerate(zip(levels, levels[1:])):
        x = 190+115*i
        color = PALETTE[i]
        if a != b:
            out.extend([mark("arrow", color, x, y(a), x, y(b)),
                        text(x+46, (y(a)+y(b))/2, ("+" if b>a else "")+fmt(b-a), color)])
        out.append(line(color, x, y(b), x+115, y(b)))
    out.append(text(802, y(levels[-1])-27, fmt(levels[-1])+unit, "red"))
    return out, fmt(levels[-1])+unit


def inset_data(args):
    fields(args, "width height margin", "unit")
    width, height, d = (number(args[k]) for k in ("width", "height", "margin"))
    require(0 < 2*d < min(width, height), "The margin must leave a positive inner rectangle.")
    unit = clean(args.get("unit",""), 6, True)
    return width, height, d, unit


def inset(args):
    width, height, d, unit = inset_data(args)
    scale = min(650/width, 306/height)
    w, h, offset = width*scale, height*scale, d*scale
    require(offset >= 4 and w-2*offset > 110 and h-2*offset > 80, "Insufficient space for inner labels.")
    a, b, area = rules.inset(width, height, d)
    x, y = 450-w/2, 210-h/2
    caption = exact(area)+unit+("²" if unit else "")
    return [mark("box","ink",x,y,w,h), mark("box","green",x+offset,y+offset,w-2*offset,h-2*offset),
            text(450,y-25,exact(width)+unit), text(x-48,210,exact(height)+unit),
            text(450,210,f"{exact(a)}{unit} × {exact(b)}{unit}", "green"),
            text(450,250,caption,"green"), line("blue",x+w-offset,210,x+w,210),
            text(x+w+50,210,exact(d)+unit,"blue")], caption


FIGURES = {f.__name__: f for f in (secant, interval, series, ranges, shares, projection, piecewise, displacement, inset,
                                    sequence, annotate)}
