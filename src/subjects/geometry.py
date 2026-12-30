"""Planar constructions in data coordinates. No prompts, labels or layout choices."""
from fractions import Fraction
from math import sqrt

from ..lean.runtime import affine, point, project, radicand, spans_apart


class InvalidFigure(ValueError):
    """Only static diagnostics and validated numeric indices cross the model boundary."""


class CoincidentSegments(InvalidFigure):
    """A shared interval has no isolated intersection point."""


def require(ok, reason):
    if not ok:
        raise InvalidFigure(reason)


def delta(a, b):
    return b[0]-a[0], b[1]-a[1]


def at(a, direction, t):
    return affine(a[0], direction[0], t), affine(a[1], direction[1], t)


def perpendicular(p, a, b):
    """Foot on the supporting line AB, including beyond either endpoint."""
    v = delta(a, b)
    length2 = project(*v, *v)[0]
    require(length2, "A line needs two distinct points.")
    return at(a, v, Fraction(project(*v, *delta(a, p))[0], length2))


def crossing(a, b, c, d, *, segments=False):
    """Exact rational intersection. Disjoint segments return None, overlap is ambiguous."""
    r, s, w = delta(a, b), delta(c, d), delta(a, c)
    require(a != b and c != d, "A line needs two distinct points.")
    det = project(*r, *s)[1]
    numerator = project(*w, *s)[1]
    if not det:
        if not segments or numerator:
            return None
        # Lexicographic order also handles vertical and reversed collinear segments.
        low, high = max(min(a,b), min(c,d)), min(max(a,b), max(c,d))
        if low < high:
            raise CoincidentSegments("Segments overlap. A unique crossing is required.")
        return low if low == high else None
    t = Fraction(numerator, det)
    if segments:
        u = Fraction(project(*w, *r)[1], det)
        if not (0 <= t <= 1 and 0 <= u <= 1):
            return None
    return at(a, r, t)


def circle_contact(center, radius, normal, offset, *, far=False):
    """Intersect a circle with normal·position = offset, in direction (q,-p)."""
    p, q = normal
    require(radius > 0 and abs(p*p+q*q-1) <= 1e-12, "Use a positive radius and a unit normal.")
    h = offset - project(p, q, *center)[0]
    square = radicand(radius, h)
    require(square >= 0, "The line misses the circle.")
    t = sqrt(square)
    x, y = point(center[0], h, p, q, t if far else -t)
    return x, center[1]+y


def clears_segment(center, half_width, half_height, a, b):
    """Separating axes of a label box and a finite segment, including point obstacles."""
    x, y = center
    if (min(a[0],b[0]) > x+half_width or max(a[0],b[0]) < x-half_width or
            min(a[1],b[1]) > y+half_height or max(a[1],b[1]) < y-half_height):
        return True
    dx, dy = delta(a,b)
    return abs(project(dx,dy,*delta(a,center))[1]) > abs(dy)*half_width + abs(dx)*half_height


def reserve_label(candidates, width, segments, occupied, *, canvas=(900,400)):
    """Reserve the first free rectangle or leave occupied unchanged if none fits."""
    w, h = width/2, 14
    for x,y in candidates:
        if not (w <= x <= canvas[0]-w and h <= y <= canvas[1]-h):
            continue
        if any(abs(x-u) < w+a+2 and abs(y-v) < h+b+2 for u,v,a,b in occupied):
            continue
        if all(clears_segment((x,y),w+3,h+3,a,b) for a,b in segments):
            occupied.append((x,y,w,h))
            return x,y


def label_position(candidates, width, segments, occupied, *, canvas=(900,400)):
    """Require a collision-free position near the corresponding data mark."""
    position = reserve_label(candidates, width, segments, occupied, canvas=canvas)
    if position is not None:
        return position
    raise InvalidFigure("Labels overlap the plotted geometry. Use fewer points or shorter labels.")


def reserve_group(groups, segments, occupied):
    """Reserve a whole set of neighboring captions or leave the layout untouched.

    Coordinate plots have at most eight points and the origin. Limit the
    search to 4096 trials even when no assignment exists. Cache clearance
    against the fixed drawing separately from the movable reservations.
    """
    pending = []
    remaining = 4096
    sites = [dict.fromkeys(options) for options, _ in groups]

    def place(i):
        nonlocal remaining
        if i == len(groups):
            return True
        width = groups[i][1]
        w = width/2
        for (x,y), valid in sites[i].items():
            if not remaining:
                return False
            remaining -= 1
            if valid is False:
                continue
            if any(not (spans_apart(x-w,x+w,u-a,u+a,2) or spans_apart(y-14,y+14,v-b,v+b,2))
                   for u,v,a,b in pending):
                continue
            if valid is None:
                valid = reserve_label([(x,y)],width,segments,occupied.copy()) is not None
                sites[i][x,y] = valid
            if valid:
                pending.append((x,y,w,14))
                if place(i+1):
                    return True
                pending.pop()
        return False

    require(place(0), "Labels overlap the plotted geometry. Use fewer points or shorter labels.")
    occupied.extend(pending)
