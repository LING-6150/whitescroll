"""Validated line constraints over previously declared sketch subjects."""
from fractions import Fraction

from ..lean import runtime
from .figures import fields, mark, number, require

RAY_EDGES = ("upper", "lower")
KINDS = ("hanging", *RAY_EDGES, "section")


def _subject(subjects, key, *kinds):
    obj = subjects.get(key) if isinstance(key, str) else None
    require(obj and obj["type"] in kinds, "Missing or incompatible constraint parent.")
    return obj["type"], tuple(map(number, obj["points"]))


def _vertical(subjects, key):
    _, p = _subject(subjects, key, "line")
    require(len(p) == 4 and p[0] == p[2] and p[1] != p[3], "Expected an upright segment.")
    return p[0], min(p[1], p[3]), max(p[1], p[3])


def segment(subjects, binding):
    """Compute the canonical endpoints. No derived segment may be a parent."""
    kind = binding.get("constraint")
    require(kind in KINDS, "Unknown geometric constraint.")
    fields(binding, "constraint a b" + ("" if kind == "hanging" else " screen") +
           (" at" if kind == "section" else ""))
    source, target = binding["a"], binding["b"]
    origin, p = _subject(subjects, source, "circle", "box")
    x, y = p[:2]
    if kind == "hanging":
        if origin == "box":
            x, y = runtime.affine(x, p[2], Fraction(1, 2)), y+p[3]
        _, (left, top, width, _) = _subject(subjects, target, "box")
        return x, y, runtime.affine(left, width, Fraction(1, 2)), top

    require(origin == "circle", "Use a point source for projection.")
    bx, top, bottom = _vertical(subjects, target)
    rx, lo, hi = _vertical(subjects, binding["screen"])
    require(runtime.between(x, bx, rx), "The blocker must separate the source and screen.")
    def section(t):
        return runtime.cross_section(x, y, bx, top, bottom, rx, t)

    _, upper, lower = section(1)
    require(all(runtime.contains(lo, hi, True, True, v) for v in (upper, lower)),
            "Both projected edges must reach the screen.")
    if kind != "section":
        return x, y, rx, upper if kind == "upper" else lower
    t = number(binding["at"])
    require(0 < t <= 1, "Place the cross section between blocker and screen.")
    u, upper, lower = section(t)
    return u, lower, u, upper


def line(subjects, color, constraint, a, b, **extra):
    binding = dict(constraint=constraint, a=a, b=b, **extra)
    return mark("line", color, *segment(subjects, binding), **binding)


def validate(subjects, stroke):
    fields(stroke, "type color points constraint a b", "screen at")
    binding = {k:v for k,v in stroke.items() if k not in ("type", "color", "points")}
    points = stroke["points"]
    require(stroke["type"] == "line" and isinstance(points, list) and len(points) == 4
            and all(type(v) in (float, int) and 0 <= v <= (400 if i%2 else 900)
                    for i, v in enumerate(points)), "Expected four valid line coordinates.")
    ports = [round(float(v), 3) for v in segment(subjects, binding)]
    valid = (runtime.hanging(*ports, *points) if binding["constraint"] == "hanging"
             else points == ports)
    require(valid, "The derived line does not match its parent objects.")
