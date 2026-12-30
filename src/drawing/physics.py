"""Editable cross-sections. Only typed physical inputs enter these renderers."""
from fractions import Fraction
from math import asin, atan2, cos, degrees, radians, sin

from ..lean import runtime as rules
from ..planner import verbatim
from . import constraints
from .figures import array, exact, fields, flag, line, mark, number, rational_label, require, text

SIDES = ("left", "right")
MIRRORS = ("horizontal", "vertical")
QUADRANTS = ("upperLeft", "upperRight", "lowerLeft", "lowerRight")
HEIGHTS = ("sourceHeight", "blockerBottom", "blockerTop", "screenHeight")
DISTANCES = ("sourceDistance", "receiverDistance")


def _choice(value, choices):
    require(value in choices, "Choose one of " + ", ".join(choices) + ".")
    return value


def _angle(args):
    # Oblique diagrams only. At 0° or 90° distinct strokes would coincide.
    angle = number(args["angle"])
    require(rules.contains(1, 89, True, True, angle), "Use an angle of 1–89 degrees.")
    return angle, radians(angle), _choice(args["language"], ("en", "zh")) == "zh"


def _xy(p):
    return p.real, p.imag


def _arrow(name, color, a, b):
    return mark("arrow", color, *_xy(a), *_xy(b), id=name)


def _dashes(a, b, count, color):
    step = (b-a)/count
    return [line(color, *_xy(a+i*step), *_xy(a+(i+0.58)*step)) for i in range(count)]


def _arc(center, radius, start, end, color):
    a = atan2(start.imag, start.real)
    turn = end/start
    step = atan2(turn.imag, turn.real)/24
    return line(color, *(v for i in range(25) for v in
                         _xy(center + radius*complex(cos(a+i*step), sin(a+i*step)))))


def _key(drawing, name, color, label, y):
    drawing.append(line(color, 598, y, 630, y))
    drawing.append(text(761, y, label, color, cell=240, owner=name))


def incline(args):
    """A released sliding body. Arrow lengths are schematic, never force magnitudes."""
    fields(args, "angle rises motion rough velocity language")
    angle, theta, zh = _angle(args)
    side = 1 if _choice(args["rises"], SIDES) == "right" else -1
    motion = 1 if _choice(args["motion"], ("up", "down")) == "up" else -1
    style = _choice(args["velocity"], ("solid", "dashed", "hidden"))
    basis = side, cos(theta), sin(theta)
    tangent = complex(*rules.along(*basis, 1))
    normal = complex(*rules.outward(*basis))
    travel = complex(*rules.along(*basis, motion))
    center = 290+198j
    contact = center-26*normal
    low, high = contact-158*tangent, contact+158*tangent
    corners = [contact+x*tangent+y*normal for x, y in
               ((-44, 0), (-44, 52), (44, 52), (44, 0))]
    drawing = [
        mark("line", "ink", *_xy(low), *_xy(high), high.real, low.imag, *_xy(low), id="slope"),
        _arc(low, 55, complex(side), tangent, "purple"),
        mark("line", "ink", *(v for p in corners for v in _xy(p)), id="block"),
        _arrow("gravity", "red", center, center+144j),
        _arrow("normal", "blue", center, center+144*normal),
    ]
    _key(drawing, "slope", "purple", ("倾角 " if zh else "Incline  ") + exact(angle) + "°", 65)
    _key(drawing, "gravity", "red", "重力 mg" if zh else "Weight  mg", 130)
    _key(drawing, "normal", "blue", "支持力 N" if zh else "Normal force  N", 190)
    if flag(args["rough"]):
        resistance = complex(*rules.along(*basis, -motion))
        drawing.append(_arrow("friction", "orange", center, center+125*resistance))
        _key(drawing, "friction", "orange", "滑动摩擦力 f" if zh else "Kinetic friction  f", 250)
    if style != "hidden":
        start = center+74*normal+18*travel
        if style == "dashed":
            drawing.extend(_dashes(start, start+84*travel, 6, "green"))
            start += 84*travel
        drawing.append(_arrow("velocity", "green", start, center+74*normal+128*travel))
        _key(drawing, "velocity", "green", "速度 v" if zh else "Velocity  v", 310)
    return drawing, ""


def _mirror(args):
    """The incident quadrant specifies a source position, not a travel vector."""
    fields(args, "mirror incidentFrom angle normal angles language")
    angle, theta, zh = _angle(args)
    quadrant = _choice(args["incidentFrom"], QUADRANTS)
    horizontal = _choice(args["mirror"], MIRRORS) == "horizontal"
    sx = 1 if quadrant in ("upperLeft", "lowerLeft") else -1
    sy = 1 if quadrant in ("upperLeft", "upperRight") else -1
    tangent, normal = (1, 1j) if horizontal else (1j, 1)
    t, n = (sx, sy) if horizontal else (sy, sx)
    t, n = t*sin(theta), n*cos(theta)
    incident = t*tangent+n*normal
    reflected = t*tangent-n*normal
    u, v = ((reflected.real, reflected.imag) if horizontal else
            (reflected.imag, reflected.real))
    require(rules.reflected_ray(t, n, u, v), "The reflected direction is inconsistent.")
    center = 290+200j
    extent = (259 if horizontal else 173)*tangent
    out = [mark("line", "ink", *_xy(center-extent), *_xy(center+extent), id="mirror")]
    if flag(args["normal"]):
        out.extend(_dashes(center-174*normal, center+174*normal, 21, "ink"))
    angles = flag(args["angles"])
    base = -normal if n > 0 else normal
    for key, color, label, direction, y, radius in (
            ("incident", "orange", "入射光" if zh else "Incident", -incident, 112, 74),
            ("reflect", "purple", "反射光" if zh else "Reflected", reflected, 184, 107)):
        end = center + direction*min(246, 169/max(abs(direction.imag), 0.01))
        a, b = (end, center) if key == "incident" else (center, end)
        out.append(_arrow(key, color, a, b))
        if angles:
            out.append(_arc(center, radius, base, direction, color))
            label += "  " + exact(angle) + "°"
        _key(out, key, color, label, y)
    _key(out, "mirror", "ink", "平面镜" if zh else "Plane mirror", 256)
    return out, ""


def refraction(args):
    """Incidence and transmission angles are relative to the interface normal."""
    if isinstance(args, dict) and "mirror" in args:
        return _mirror(args)
    fields(args, "angle incidentFrom n1 n2 medium1 medium2 reflection normal angles language")
    angle, theta, zh = _angle(args)
    quadrant = _choice(args["incidentFrom"], QUADRANTS)
    sx = 1 if quadrant in ("upperLeft", "lowerLeft") else -1
    sy = 1 if quadrant in ("upperLeft", "upperRight") else -1
    n1, n2 = number(args["n1"]), number(args["n2"])
    require(n1 > 0 and n2 > 0, "Supply both positive refractive indices.")
    medium1, medium2 = (verbatim(args[k], 16, optional=True) for k in ("medium1", "medium2"))
    reflection, normal, angles = (flag(args[k]) for k in ("reflection", "normal", "angles"))
    # Trig is host-side. Round the input sine to 15 decimal places before
    # rational arithmetic so that common critical angles lie on the boundary.
    sine = Fraction(str(round(sin(theta), 15)))
    transmitted = rules.transmitted(n1, sine, 1/n2)
    tir = not rules.contains(0, 1, True, True, transmitted)
    center = 290+200j
    direction = complex(sx*sin(theta), sy*cos(theta))
    drawing = [mark("line", "ink", 28, 200, 555, 200, id="surface")]
    if normal:
        drawing.extend(_dashes(center-182j, center+182j, 21, "ink"))
    for name, index, sign in ((medium1, n1, -sy), (medium2, n2, sy)):
        drawing.append(text(736, 200+sign*161, (name+"  " if name else "")+"n = "+exact(index),
                            cell=295, owner="surface"))
    drawing.append(line("ink", 590, 200, 882, 200))

    def ray(name, color, label, axis, toward, value, y, radius, incoming=False):
        p = center + toward*min(248, 172/max(abs(toward.imag), 0.01))
        a, b = (p, center) if incoming else (center, p)
        drawing.append(_arrow(name, color, a, b))
        if angles:
            drawing.append(_arc(center, radius, axis, toward, color))
            label += "  " + value + "°"
        _key(drawing, name, color, label, y)

    ray("incident", "orange", "入射光" if zh else "Incident", -sy*1j, -direction,
        exact(angle), 200-sy*105, 61, True)
    if reflection or tir:
        ray("reflect", "purple", "反射光" if zh else "Reflected", -sy*1j, direction.conjugate(),
            exact(angle), 200-sy*52, 87)
    if tir:
        drawing.append(text(736, 200+sy*78, "全反射" if zh else "Total internal reflection",
                            "purple", owner="reflect", cell=298))
    else:
        phi = asin(transmitted)
        ray("refract", "blue", "折射光" if zh else "Refracted", sy*1j,
            complex(sx*sin(phi), sy*cos(phi)), f"{degrees(phi):.2f}".rstrip("0").rstrip("."),
            200+sy*78, 76)
    return drawing, ""


def footprint(projection):
    """A flat opaque segment parallel to a screen, both normal to the baseline."""
    fields(projection, "lightSide language measurements")
    _choice(projection["language"], ("en", "zh"))
    _choice(projection["lightSide"], SIDES)
    rows = array(projection["measurements"], 0, 1)
    if not rows:
        # Unitless design coordinates. These must never appear as measurements.
        s, bottom, top, height = Fraction(1, 2), Fraction(1, 4), Fraction(3, 4), 1
        d, gap = 1, Fraction(2, 3)
    else:
        dimensions, = rows
        fields(dimensions, " ".join((*HEIGHTS, *DISTANCES, "unit")))
        verbatim(dimensions["unit"], 6)
        s, bottom, top, height = (number(dimensions[k]) for k in HEIGHTS)
        d, gap = (number(dimensions[k]) for k in DISTANCES)
    require(s >= 0 and 0 <= bottom < top and min(height, d, gap) > 0,
            "Use ordered nonnegative heights, a positive screen height and two positive distances.")
    low, high = (rules.projected(s, edge, gap/d) for edge in (bottom, top))
    require(all(rules.contains(0, height, True, True, y) for y in (low, high)),
            "Both boundary rays must land on the screen. Check heights and distances.")
    return s, bottom, top, height, d, gap, low, high


def cast_shadow(args, label_limit):
    fields(args, "source blocker receiver surface umbra projection")
    require(args["surface"] == "screen", "Use a flat screen with a point source.")
    projection = args["projection"]
    s, bottom, top, height, d, gap, low, high = footprint(projection)
    schematic = not projection["measurements"]
    side = 1 if projection["lightSide"] == "left" else -1
    scale = min(552/(d+gap), 270/max(s, top, height))
    # Leave room for labels and at least three hatches at 14 board units per interval.
    require(min(d, gap)*scale >= 4*14 and (top-bottom)*scale >= 8,
            "The distances or blocker are too small to distinguish at this scale.")
    cx = 450 if schematic else 335
    bx = cx + side*(d-gap)*scale/2
    sx, rx = bx-side*d*scale, bx+side*gap*scale

    def y(value):
        return 315-value*scale

    def measure(value):
        return rational_label(value)+" "+projection["measurements"][0]["unit"]

    drawing = [line("ink", cx-299, 315, cx+299, 315)]
    parents = [
        mark("circle", "orange", sx, y(s), 6, id="source"),
        mark("line", "ink", bx, y(bottom), bx, y(top), id="blocker"),
        mark("line", "blue", rx, y(0), rx, y(height), id="receiver"),
    ]
    count = min(20, int(gap*scale/14))
    if schematic:
        drawing.extend(parents)
        subjects = {p["id"]: p for p in parents}

        def bind(kind, color, **args):
            return constraints.line(subjects, color, kind, "source", "blocker", screen="receiver", **args)

        drawing.extend(bind("section", "purple", at=i/count) for i in range(1, count))
        drawing.extend([bind("upper", "orange"), bind("lower", "orange"), bind("section", "purple", at=1)])
    else:
        # Measured annotations and their witnesses stay in the exact physical frame.
        for i in range(1, count):
            t = Fraction(i, count)
            x = bx+(rx-bx)*t
            drawing.append(line("purple", x, y(bottom+(low-bottom)*t), x, y(top+(high-top)*t)))
        drawing.extend((
            mark("line", "orange", sx, y(s), rx, y(high), id="upper"),
            mark("line", "orange", sx, y(s), rx, y(low), id="lower"),
            *parents,
            mark("line", "purple", rx, y(low), rx, y(high), id="umbra"),
        ))
    labels = (("点光源", "挡板", "屏") if projection["language"] == "zh" else
              ("Light", "Blocker", "Screen"))
    roles = (("source", "orange", sx), ("blocker", "ink", bx), ("receiver", "blue", rx))
    for (key, color, x), default in zip(roles, labels):
        label = verbatim(args[key], label_limit) if args[key] != "" else default
        drawing.append(text(x, 372, label, color, owner=key,
                            cell=min(110, float(min(d, gap)*scale)-8)))
    if schematic:
        drawing.extend((
            text(450, 18, "Schematic · 非按比例", cell=334),
            text(rx+side*86, 180, verbatim(args["umbra"], label_limit), "purple", owner="receiver", cell=150),
        ))
        return drawing
    for x, length in ((sx, d), (rx, gap)):
        drawing.append(text((x+bx)/2, 338, measure(length), cell=float(length*scale)-8))
    drawing.extend((
        text(770, 72, verbatim(args["umbra"], label_limit), "purple", owner="umbra", cell=230),
        text(770, 124, measure(high-low), "purple", owner="umbra", cell=230),
        text(770, 211, "↑  "+measure(high), "orange", owner="upper", cell=230),
        text(770, 267, "↓  "+measure(low), "orange", owner="lower", cell=230),
    ))
    return drawing
