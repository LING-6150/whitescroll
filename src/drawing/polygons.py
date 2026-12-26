"""Named convex outlines with checked right angles and literal side annotations."""
from fractions import Fraction
from math import hypot, pi, tan

from ..lean import guards, runtime as rules
from ..planner import encode, verbatim
from .figures import array, fields, line, mark, require

LIMIT = 8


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
    """Use a single scale and the validated incident sides for each square marker."""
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
