"""Named convex schematics and measured simple rectilinear boundaries."""
from fractions import Fraction
from math import hypot, pi, tan

from ..lean import guards, runtime as rules
from ..planner import encode, verbatim
from ..subjects.geometry import reserve_group
from .figures import array, exact, fields, line, mark, number, require

LIMIT = 8
# Screen directions in clockwise order. Increasing y points down.
DIRECTIONS = ("right", "down", "left", "up")
CORNERS = ("topLeft", "topRight", "bottomRight", "bottomLeft")
# Up to four corner cuts, or the same label budget for a free perimeter.
MAX_RUNS = 12


def _length(value):
    n = number(value)
    require(n > 0, "Every supplied length must be positive.")
    return n


def _remaining(total, known, missing):
    require(rules.closed_run(total, known, missing),
            "Each axis must close with positive lengths and at most one unknown side.")
    return total - known


def _cut_runs(args):
    fields(args, "width height cuts unit")
    spans = (_length(args["width"]), _length(args["height"]))
    cuts = {}
    for cut in array(args["cuts"], 0, len(CORNERS)):
        fields(cut, "corner width height")
        corner = cut["corner"]
        require(corner in CORNERS and corner not in cuts, "Use each rectangular corner at most once.")
        cuts[corner] = (_length(cut["width"]), _length(cut["height"]))
    runs = []
    for i, name in enumerate(CORNERS):
        axis = i % 2
        start = cuts.get(name, (0, 0))
        finish = CORNERS[(i+1) % 4]
        end = cuts.get(finish, (0, 0))
        runs.append((i, _remaining(spans[axis], start[axis]+end[axis], 1)))
        if finish in cuts:
            # Walk into the cut before reaching the next outer side.
            runs.extend([((i+1) % 4, end[1-axis]), (i, end[axis])])
    claims = [["envelope", *map(str, spans)]]
    claims.extend(["cut", name, str(w), str(h)] for name, (w, h) in cuts.items())
    return runs, claims


def _step_runs(args):
    fields(args, "steps unit")
    runs = []
    for step in array(args["steps"], 4, MAX_RUNS):
        fields(step, "direction length")
        require(step["direction"] in DIRECTIONS, "Use a horizontal or vertical direction.")
        length = step["length"]
        runs.append((DIRECTIONS.index(step["direction"]), None if length is None else _length(length)))
    # Keep the positions of unknowns in the source facts. Only the start of
    # the walk and its traversal direction are arbitrary, never a reflection.
    forward = [(d, str(n) if n is not None else "") for d,n in runs]
    backward = [((d+2) % 4, v) for d,v in reversed(forward)]
    canonical = min(walk[i:]+walk[:i] for walk in (forward, backward) for i in range(len(walk)))
    for axis in range(2):
        unknown = [i for i,(d,n) in enumerate(runs) if d % 2 == axis and n is None]
        direction = runs[unknown[0]][0] if unknown else axis
        same = sum(n for d,n in runs if d == direction and n is not None)
        other = sum(n for d,n in runs if d == (direction+2) % 4 and n is not None)
        value = _remaining(other, same, len(unknown))
        if unknown:
            runs[unknown[0]] = direction, value
    return runs, [["perimeter", canonical]]


def measured(args):
    """Produce the exact boundary and source claims before projecting to pixels."""
    runs, claims = _step_runs(args) if "steps" in args else _cut_runs(args)
    unit = verbatim(args["unit"], 6, optional=True)
    require(unit == unit.strip(), "Supply a single length unit without surrounding spaces.")
    points, boxes = [], []
    x = y = Fraction(0)
    for i, (d, length) in enumerate(runs):
        require(rules.axis_turn(runs[i-1][0] % 2, d % 2), "Turn at every corner of the outline.")
        points.append((x, y))
        dx, dy = ((length, 0), (0, length), (-length, 0), (0, -length))[d]
        x, y = x+dx, y+dy
        box = (*sorted((points[-1][0], x)), *sorted((points[-1][1], y)))
        # Neighbors share a vertex by construction, including last and first.
        for j in range(1 if i == len(runs)-1 else 0, i-1):
            require(rules.box_gap(*boxes[j], *box), "Nonadjacent sides cannot cross, overlap or touch.")
        boxes.append(box)
    claims.append(["unit", unit])
    return points, runs, [encode(row).decode() for row in claims]


def _measured_drawing(args):
    points, runs, _ = measured(args)
    xs, ys = zip(*points)
    width, height = max(xs)-min(xs), max(ys)-min(ys)
    scale = min(600/width, 292/height)
    require(min(n for _,n in runs)*scale >= 24, "The shortest edge is too small to label at this scale.")
    cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2
    screen = [(float(450+(x-cx)*scale), float(200+(y-cy)*scale)) for x,y in points]
    edges = list(_edges(screen))
    clockwise = sum(a*d-b*c for (a,b),(c,d) in _edges(points)) > 0
    suffix = " "+args["unit"] if args["unit"] else ""
    labels, groups = [], []
    for ((x,y), (u,v)), (_, length) in zip(edges, runs, strict=True):
        caption = exact(length)+suffix
        cell = max(36, 16*len(caption))
        # Try both sides of the midpoint, preferring the exterior. A short
        # edge may need the label just clear of an incident perpendicular.
        dx, dy = _unit((x,y), (u,v))
        shift = 28 if dx else cell/2+12
        side = shift if clockwise else -shift
        span = hypot(u-x, v-y)
        clearance = (cell/2 if dx else 14) + 5
        offsets = [0, -0.15, 0.15]
        if span/2 < clearance < span:
            f = clearance/span - 0.5
            offsets.extend([-f, f])
        sites = [((x+u)/2+dy*s+(u-x)*f, (y+v)/2-dx*s+(v-y)*f)
                 for f in offsets for s in (side, -side)]
        labels.append(caption)
        groups.append((sites,cell))
    positions = []
    reserve_group(groups, edges, positions)
    outline = line("ink", *(n for pair in [*screen,screen[0]] for n in pair))
    marks = [mark("text", "blue", x, y, text=label, cell=2*w)
             for label,(x,y,w,_) in zip(labels,positions,strict=True)]
    return [outline, *marks], ""


def _edges(names):
    return zip(names, names[1:] + names[:1])


def _pair(a, b):
    return tuple(sorted((a,b)))


def claims(boundary, rightAngles, sides):
    """Project a cyclic boundary without privileging a starting point or traversal direction."""
    names = [verbatim(v, 4) for v in array(boundary, 3, LIMIT)]
    angles = [verbatim(v, 4) for v in array(rightAngles, 0, len(names))]
    require(guards.distinct(names) and guards.selection(names, angles),
            "Use distinct vertex names and identify each marked corner once.")
    edges = [encode(_pair(a,b)).decode() for a,b in _edges(names)]
    labels = []
    for row in array(sides, 0, len(names)):
        fields(row, "start end label")
        pair = _pair(verbatim(row["start"],4), verbatim(row["end"],4))
        labels.append((pair, verbatim(row["label"],16)))
    require(guards.selection(edges, [encode(key).decode() for key,_ in labels]),
            "Label each boundary side at most once by its endpoints.")
    return angles, dict(labels)


def facts(boundary, rightAngles, sides):
    angles, captions = claims(boundary, rightAngles, sides)
    rows = [["corner",v] for v in angles]
    for a,b in _edges(boundary):
        pair = _pair(a,b)
        rows.append(["side",*pair,captions.get(pair)])
    return [encode(row).decode() for row in rows]


def _normal(turn):
    """Rational unit normals, periodic in four quarter turns."""
    quadrant, offset = divmod(turn, 1)
    # Only angular spacing is approximate. Quarter turns reuse the exact
    # same pair of rational coordinates, rotated by swapping and negating.
    t = Fraction(tan(float(offset) * pi / 4)).limit_denominator(64)
    x, y, d = rules.unit_normal(t)
    u, v = x/d, y/d
    return ((u,v),(-v,u),(-u,-v),(v,-u))[quadrant % 4]


def _layout(names, angles):
    """Intersect successive tangents to a unit circle, using exact arithmetic."""
    # Reserve one quarter turn at each marked corner. Spread the remaining
    # turns over unmarked corners. Every exterior turn must lie in (0, 2).
    free = len(names)-len(angles)
    left = 4-len(angles)
    require(rules.contains(0, 2*free, free == 0, free == 0, left),
            "The requested right angles cannot form a strictly convex polygon.")
    turn = Fraction(0)
    points = {}
    a, b = _normal(turn)
    for name in names:
        turn += 1 if name in angles else Fraction(left,free)
        x,y = _normal(turn)
        divisor = 1 + a*x + b*y
        points[name] = ((a+x)/divisor, (b+y)/divisor)
        a, b = x, y
    return points


def _delta(a, b):
    return b[0]-a[0], b[1]-a[1]


def _unit(a, b):
    x,y = _delta(a,b)
    length = hypot(x,y)
    return x/length,y/length


def _fit(points):
    """Fit by a rigid rotation and uniform scale. Keep the original pose when it fits."""
    vertices = [complex(x, y) for x, y in points.values()]
    edges = [b - a for a, b in _edges(vertices)]
    shortest = min(map(abs, edges))

    def frame(rotation):
        rotated = [z * rotation for z in vertices]
        xs, ys = [z.real for z in rotated], [z.imag for z in rotated]
        scale = min(528 / (max(xs) - min(xs)), 296 / (max(ys) - min(ys)))
        center = complex(min(xs) + max(xs), min(ys) + max(ys)) / 2
        return scale, center, rotated

    scale, center, rotated = frame(1)
    if scale * shortest < 40:
        # Try aligning each boundary edge with the long axis of the canvas.
        scale, center, rotated = max((frame(e.conjugate() / abs(e)) for e in edges),
                                     key=lambda f: f[0])
    require(scale * shortest >= 40, "Separate adjacent vertices on the drawing.")
    return {v: (450 + (z.real - center.real) * scale, 200 + (z.imag - center.imag) * scale)
            for v, z in zip(points, rotated, strict=True)}


def render(args):
    """Preserve named schematics independently of measured lengths."""
    if isinstance(args, dict) and ("steps" in args or "cuts" in args):
        return _measured_drawing(args)
    fields(args, "boundary rightAngles sides")
    angles, captions = claims(**args)
    names = args["boundary"]
    points = _layout(names, angles)
    for i,(a,b) in enumerate(_edges(names)):
        for c in names:
            if c in (a,b):
                continue
            plain = a not in angles or c != names[i-1]
            require(rules.interior_turn(*_delta(points[a],points[b]), *_delta(points[a],points[c]), plain),
                    "Use a strictly convex boundary in order, with perpendicular sides at marked corners.")

    screen = _fit(points)
    strokes = [line("ink", *(n for v in [*names,names[0]] for n in screen[v]))]
    labels = []

    def annotate(x,y,value,color):
        width = max(32, 18*len(value))
        require(width/2 <= x <= 900-width/2 and 14<=y<=386 and
                all(abs(y-v)>28 or abs(x-u)>(width+w)/2 for u,v,w in labels),
                "Leave room for every vertex name and side caption.")
        labels.append((x,y,width))
        strokes.append(mark("text",color,x,y,text=value,cell=width))

    for i,(a,b) in enumerate(_edges(names)):
        p,q = screen[a],screen[b]
        x,y = p
        u,v = _unit(p,q)
        r,s = _unit(p,screen[names[i-1]])
        if a in angles:
            size = 18
            strokes.append(line("blue",x+size*u,y+size*v,x+size*(u+r),y+size*(v+s),x+size*r,y+size*s))
        # Sum of the two outward unit normals bisects the exterior.
        dx,dy = _unit((0,0),(v-s,r-u))
        annotate(x+(22+9*len(a))*dx,y+27*dy,a,"ink")
        label = captions.get(_pair(a,b))
        if label:
            annotate((x+q[0])/2+(20+9*len(label))*v,(y+q[1])/2-30*u,label,"green")
    return strokes, ""
