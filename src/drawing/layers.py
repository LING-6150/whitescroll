"""Exact, typed annotations for straight objects sharing one Cartesian frame."""
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations

from ..lean import guards, runtime
from ..planner import verbatim
from ..subjects import geometry
from .figures import PALETTE, array, fields, flag, number, require

# Each layer needs a distinct ink. The coordinate renderer shares its
# 64-mark budget among axes, strokes, point captions and the line legend.
LIMIT = 4
STEPS = 7
MARKS = ("xIntercept", "yIntercept")
LABELS = ("all", "ends", "none")


def _pair(raw):
    return tuple(map(number, array(raw, 2, 2)))


def _equation(row):
    fields(row, "kind a b c marks")
    return normalized_line(row)


def normalized_line(row):
    """Canonical coefficients for a*x + b*y = c, including vertical lines."""
    a, b, c = (number(row[k]) for k in "abc")
    scale = b or a
    require(scale, "A line requires a nonzero normal.")
    normalized = a/scale, b/scale, c/scale
    require(runtime.same_line(a, b, c, *normalized), "Line normalization changed the equation.")
    return normalized


@dataclass
class Frame:
    lines: list = field(default_factory=list)
    legs: list = field(default_factory=list)
    extent: set = field(default_factory=set)
    names: dict = field(default_factory=dict)
    colors: dict = field(default_factory=dict)
    facts: list = field(default_factory=list)

    def label(self, p, color, name=""):
        self.extent.add(p)
        self.colors.setdefault(p, color)
        names = self.names.setdefault(p, [])
        if name:
            names.append(name)

    def add_line(self, row, color):
        equation = _equation(row)
        a, b, c = equation
        require(all(not runtime.same_line(*eq, *equation) for eq, _ in self.lines),
                "Coincident lines cannot be shown separately.")
        self.lines.append((equation, color))
        marks = array(row["marks"], 0, len(MARKS))
        require(all(isinstance(m, str) for m in marks) and guards.selection(list(MARKS), marks),
                "Select each requested axis crossing once.")
        self.facts.append(["line", *map(str, equation), sorted(marks)])
        # A point on the line, even when no intercept label was requested.
        self.extent.add((c/a, 0) if abs(a) > abs(b) else (0, c/b))
        for axis in marks:
            k = a if axis == "xIntercept" else b
            require(k, "The requested axis crossing is not unique.")
            value = c/k
            p = (value, Fraction(0)) if axis == "xIntercept" else (Fraction(0), value)
            require(runtime.axis_cut(k, c, value, 0) and runtime.line_mark(*equation, *p),
                    "The requested crossing is off the labelled line.")
            self.label(p, color)

    def add_route(self, row, color):
        fields(row, "kind start steps labels")
        labels = row["labels"]
        require(labels in LABELS, "Choose which route vertices to label.")
        p = _pair(row["start"])
        vertices = [p]
        steps = [_pair(item) for item in array(row["steps"], 1, STEPS)]
        for delta in steps:
            q = geometry.at(p, delta, 1)
            require(runtime.directed_step(*p, *delta, *q),
                    "Each directed step must have a nonzero displacement.")
            for a, b, _ in self.legs:
                # A shared endpoint is visible, a retraced shaft is ambiguous.
                geometry.crossing(a, b, p, q, segments=True)
            self.legs.append((p, q, color))
            vertices.append(q)
            p = q
        self.extent.update(vertices)
        if labels != "none":
            for p in vertices if labels == "all" else (vertices[0], vertices[-1]):
                self.label(p, color)
        self.facts.append(["route", list(map(str, vertices[0])),
                           [list(map(str, d)) for d in steps], labels])

    def intersections(self):
        require(len(self.lines) >= 2, "Line intersections require at least two lines.")
        for ((a, b, c), _), ((d, e, f), _) in combinations(self.lines, 2):
            det = runtime.project(a, b, d, e)[1]
            if not det:
                continue
            p = (runtime.project(c, b, f, e)[1]/det, runtime.project(a, c, d, f)[1]/det)
            require(runtime.line_mark(a, b, c, *p) and runtime.line_mark(d, e, f, *p),
                    "The crossing does not belong to both lines.")
            self.label(p, PALETTE[-1])


def frame(args):
    """Keep exact operands attached to their marks, regardless of layer order."""
    fields(args, "layers intersections")
    scene = Frame()
    names = []
    for i, row in enumerate(array(args["layers"], 1, LIMIT)):
        require(isinstance(row, dict), "Give each layer a kind and operands.")
        color = PALETTE[i]
        if row.get("kind") == "line":
            scene.add_line(row, color)
        elif row.get("kind") == "route":
            scene.add_route(row, color)
        else:
            fields(row, "kind name at")
            require(row["kind"] == "point", "Unknown coordinate layer.")
            p, name = _pair(row["at"]), verbatim(row["name"], 8)
            names.append(name)
            scene.label(p, color, name)
            scene.facts.append(["point", name, *map(str, p)])
    require(not names or guards.distinct(names), "Use a unique name for each point.")
    intersect = flag(args["intersections"])
    if intersect:
        scene.intersections()
    scene.facts.append(["intersections", intersect])
    for eq, _ in scene.lines:
        for p, q, _ in scene.legs:
            require(not (runtime.line_mark(*eq, *p) and runtime.line_mark(*eq, *q)),
                    "A route segment would cover a line.")
    require(len(scene.names) <= 8 and len(scene.legs) <= STEPS, "The coordinate plane is too crowded.")
    return scene
