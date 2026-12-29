"""Point and extended lights on a screen or sphere in a cross-sectional plane."""
from math import asin, cos, hypot, sin, sqrt

from ..lean import runtime as rules
from .geometry import circle_contact
from ..lean.runtime import point, project, radicand
from ..drawing import physics
from ..drawing.figures import fields, mark, number, require
from ..planner import verbatim

DIMENSIONS = ("sourceRadius", "blockerRadius", "receiverRadius", "sourceDistance", "receiverDistance")
SURFACES = ("sphere", "screen")
LABEL_LIMIT = 16
RECEIVER_SIZES = ("smaller", "larger", "unspecified")


def _layout(args, round_surface):
    # Canvas proportions for an unscaled illustration. Never fill in a partial measurement.
    if "geometry" in args:
        fields(args["geometry"], " ".join(DIMENSIONS))
        sizes = [number(args["geometry"][k]) for k in DIMENSIONS]
    elif round_surface and args.get("receiverSize") != "larger":
        # With no size information use equal symbols. Adding partial rays
        # must never change the apparent size order of the objects.
        radius = 28 if args.get("receiverSize") == "smaller" else 48
        sizes = (104, 48, radius, 430, 210)
    else:
        sizes = (76, 34, 110, 408, 244)
    s, b, r, d, gap = sizes
    require(min(sizes) > 0, "Radii and center distances must be positive.")
    depth = r if round_surface else 0
    require(rules.separated(s, b, depth, d, gap), "Keep the source, blocker and receiver separate, in order.")
    require(rules.margin(s, b, d, d+gap-depth) > 0, "The full shadow ends before reaching the receiver.")
    # One uniform scale preserves angles. Check visibility before taking square roots.
    scale = min(640/(d+gap), 120/max(s, b, r))
    require(min(s,b,r)*scale >= 10 and min(d,gap)*scale >= 150 and
            min(d-s-b,gap-b-depth)*scale >= 12, "The supplied scale cannot be shown clearly on this board.")
    return tuple(float(k*scale) for k in sizes)


def _boundary(s, b, r, d, x, round_surface, *, clipped=False):
    """One tangent and its first contact. Negative b selects a crossing tangent."""
    p = (s-b)/d
    q = sqrt(radicand(1, p))
    start = point(0, s, p, q, 0)
    h = rules.offset(s, p, x)
    if clipped:
        # Limit a clear ray to the plane through the receiving center.
        end = (x, h/q)
    elif round_surface:
        require(abs(h) < r, "Both shadow boundaries must intersect the receiving sphere.")
        end = circle_contact((x, 0), r, (p, q), s)
        require(end[0] < x, "The boundary must reach the source-facing side of the sphere.")
    else:
        end = (x, h/q)
        require(abs(end[1]) <= r, "Both shadow boundaries must fit on the screen.")
    require((end[1] if b > 0 else -end[1]) >= 4,
            "The shadow footprint is too small to show at this scale.")
    return start, end


def _check_rays(drawing):
    """Check the final rounded marks independently of the construction."""
    marks = {item["id"]: item["points"] for item in drawing if "id" in item}
    sx, axis, s = marks["source"]
    bx, by, b = marks["blocker"]
    target = marks["receiver"]
    sphere = len(target) == 3
    rx = target[0]
    require(sx < bx < rx and axis == by and (not sphere or axis == target[1]),
            "The centers must be aligned in light order.")
    # Marks round to .001 board units. Allow for rounding both endpoints and the center.
    tolerance = .005
    clipped = "extent0" in marks
    require(clipped == ("extent1" in marks) and ("outer0" in marks) == ("outer1" in marks)
            and (not clipped or sphere and "outer0" not in marks),
            "Only paired partial rays can pass outside a sphere.")
    for prefix, radius in (("ray", b), ("extent" if clipped else "outer", -b)):
        if prefix == "outer" and "outer0" not in marks:
            continue
        for i, sign in enumerate((1, -1)):
            x, y, u, v = marks[prefix+str(i)]
            length = hypot(u-x, v-y)
            require(u > x, "A boundary must travel toward the receiver.")
            dx, dy = (u-x)/length, (v-y)/length
            start, source_side = project(dx, dy, sx-x, axis-y)
            along, blocker_side = project(dx, dy, bx-x, axis-y)
            require(abs(start) <= tolerance and abs(source_side-sign*s) <= tolerance and
                    0 < along < length and abs(blocker_side-sign*radius) <= tolerance,
                    "The rendered ray must graze both the source and the blocker.")
            if prefix == "extent":
                # A miss has no footprint. Independently verify the rounded
                # line clears the entire sphere before accepting its endpoint.
                _, side = project(dx, dy, rx-x, axis-y)
                require(u == rx and abs(side) > target[2]+tolerance,
                        "A clipped ray must pass clear of the receiver.")
                continue
            if sphere:
                remaining, _ = project(dx, dy, rx-u, axis-v)
                hit = remaining > 0 and abs(hypot(rx-u, axis-v)-target[2]) <= tolerance
            else:
                hit = u == rx and target[1] <= v <= target[3]
            require(hit, "A ray must stop at its first contact with the receiver.")


def shadow(args):
    if isinstance(args, dict) and "projection" in args:
        return physics.cast_shadow(args, LABEL_LIMIT)
    fields(args, "source blocker receiver surface umbra", "penumbra geometry receiverSize")
    require(args["surface"] in SURFACES, "Choose a sphere or a screen for the receiving surface.")
    sphere = args["surface"] == "sphere"
    schematic = "geometry" not in args
    if "receiverSize" in args:
        require(schematic and sphere and args["receiverSize"] in RECEIVER_SIZES,
                "Relative size applies only to an unmeasured spherical receiver.")
    s, b, r, d, gap = _layout(args, sphere)
    x = d+gap
    left, axis = 450-x/2, 180
    front = x-r if sphere else x
    drawing = []

    def caption(name, color, cx, cy, width, **binding):
        label = verbatim(args[name], LABEL_LIMIT)
        drawing.append(mark("text", color, left+cx, cy, text=label, cell=width, **binding))

    for name, color, cx, radius in (("source","orange",0,s), ("blocker","ink",d,b), ("receiver","blue",x,r)):
        if name == "receiver" and not sphere:
            drawing.append(mark("line", color, left+cx, axis-r, left+cx, axis+r, id=name))
        else:
            drawing.append(mark("circle", color, left+cx, axis, radius, id=name))
        caption(name, color, cx, 360, min(d, gap, 224)-12, owner=name)

    if schematic:
        drawing.append(mark("text", "ink", 185, 27, text="Schematic · 非按比例", cell=310))

    def rays(radius, color, prefix):
        (a, u), (z, v) = _boundary(s, radius, r, d, x, sphere, clipped=prefix == "extent")
        for i, sign in enumerate((-1, 1)):
            drawing.append(mark("line", color, left+a, axis+sign*u, left+z, axis+sign*v, id=prefix+str(i)))
        return abs(v)

    def band(low, high, color, name):
        # Follow the receiving surface between the two actual points of contact.
        if sphere:
            a, z = asin(low/r), asin(high/r)
            angles = [a+(z-a)*i/32 for i in range(33)]
            points = [v for t in angles for v in (left+x-r*cos(t), axis+r*sin(t))]
        else:
            points = [left+x, axis+low, left+x, axis+high]
        drawing.append(mark("line", color, *points, id=name))

    inner = rays(b, "orange", "ray")
    band(-inner, inner, "purple", "umbra")
    room = front-d-b
    if room >= 90 and inner >= 19 and b >= 22:
        caption("umbra", "purple", d+b+(room-36)/2, axis, room-40, owner="umbra")
        drawing.append(mark("arrow", "purple", left+front-32, axis, left+front-3, axis))
    else:
        caption("umbra", "purple", front-65, 316, 140, owner="umbra")
        drawing.append(mark("arrow", "purple", left+front-65, 294, left+front, axis))
    if "penumbra" in args:
        clipped = schematic and sphere and rules.misses(s, -b, r, d, x)
        outer = rays(-b, "green", "extent" if clipped else "outer")
        require(outer-inner >= 6, "The partial shadow must extend beyond the full shadow.")
        if clipped:
            # Point into the partial-shadow region between the two rays.
            edge = d + (front-d)/2
            y = (b+inner)/2 + (outer-inner)*(edge-d)/(2*gap)
            owner = "extent1"
        else:
            band(-outer, -inner, "green", "upper")
            band(inner, outer, "green", "lower")
            y = (inner+outer)/2
            edge = x-sqrt(radicand(r, y)) if sphere else x
            owner = "upper"
        caption("penumbra", "green", x-110, 28, 195, owner=owner)
        drawing.append(mark("arrow", "green", left+x-110, 50, left+edge-3, axis-y))
    _check_rays(drawing)
    return drawing
