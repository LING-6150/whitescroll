"""Exact Cartesian worksheet steps for the editable plane renderer."""
from fractions import Fraction

from ..lean import guards, runtime
from ..subjects.calculations import display
from ..subjects.library import exact_text
from ..subjects.reporting import LENGTHS, unit_binding
from .figures import array, fields, fmt, require


# The legend shares the 400-unit board height with the plotted coordinates.
# The renderer checks the combined number and width of rows before publication.
MAX_QUERIES = 3
POINT_ARITY = {"distance": 2, "triangleArea": 3}
CURVE_TASKS = ("vertex", "maximum", "minimum", "zeros", "laterZero", "yIntercept")


def _unit(value):
    require(isinstance(value, str) and len(value) <= 12 and value == value.strip()
            and all(c.isalpha() or c.isdigit() or c in " /·³²°%μ" for c in value),
            "Supply a short unit without a value or equation.")
    require(not value or value[0].isalpha() or value[0] in "°%", "A unit cannot begin with a number.")
    return value


def curve_fields(work, *, pending=False):
    fields(work, "symbols units solve")
    symbols = array(work["symbols"], 2, 2)
    require(all(isinstance(k, str) and runtime.contains(0,5,True,True,len(k)) for k in symbols),
            "Use short axis symbols.")
    if not pending:
        require(all(not k or k[0].isalpha() and all(c.isalpha() or c.isdecimal()
                    or c in "₀₁₂₃₄₅₆₇₈₉" for c in k) for k in symbols),
                "Use variable symbols alone on the axes.")
    units = [_unit(k) for k in array(work["units"], 2, 2)]
    names = [s or default for s, default in zip(symbols, ("x", "y"), strict=True)]
    require(guards.distinct(names), "Use distinct variables for the two axes.")
    solve = array(work["solve"], 0, MAX_QUERIES)
    require(all(isinstance(k, str) for k in solve) and guards.selection(list(CURVE_TASKS), solve),
            "Choose distinct quadratic calculations.")
    return names, units, solve


def point_fields(work, names, *, pending=False):
    fields(work, "measures unit")
    unit = _unit(work["unit"])
    require(pending or not unit or unit in LENGTHS, "Use a single length unit, without exponents or an area scale.")
    rows = array(work["measures"], 0, MAX_QUERIES)
    require(rows or not unit, "Choose an associated measurement for a unit.")
    seen = set()
    for row in rows:
        fields(row, "kind refs")
        kind = row["kind"]
        require(isinstance(kind, str) and kind in POINT_ARITY, "Unknown coordinate measurement.")
        refs = array(row["refs"], POINT_ARITY[kind], POINT_ARITY[kind])
        require(all(isinstance(k, str) for k in refs) and guards.selection(list(names), refs),
                "Each measurement needs distinct, declared points.")
        key = kind, tuple(sorted(refs))
        require(key not in seen, "Do not repeat a coordinate measurement.")
        seen.add(key)
    return unit, rows


def _magnitude(q):
    return display(q).replace("-", "−")


def _factor(q):
    text = _magnitude(q)
    return "(" + text + ")" if q < 0 or "/" in text else text


def _suffix(unit):
    return " " + unit if unit else ""


def _pair(a, b):
    return a + b if len(a) == len(b) == 1 else a + "," + b


def point_steps(work, points):
    unit, rows = point_fields(work, points)
    lines = []
    subtract = runtime.ARITHMETIC["subtract"]
    for row in rows:
        a, b, *third = row["refs"]
        origin, end = points[a], points[b]
        dx, dy = (subtract(v, u) for u, v in zip(origin, end, strict=True))
        segment = _pair(a, b)
        if row["kind"] == "distance":
            (scale, square), = runtime.library("point_distance", (*origin, *end))
            root = exact_text(scale, square)
            if not dx or not dy:
                axis = 0 if dx else 1
                equation = f"|{segment}| = |{_magnitude(end[axis])} − {_factor(origin[axis])}|"
                lines.append(equation + " = " + root + _suffix(unit))
                continue
            for axis, x, y, diff in zip(("x", "y"), origin, end, (dx, dy), strict=True):
                lines.append(f"Δ{axis} = {_magnitude(y)} − {_factor(x)} = {_magnitude(diff)}")
            lines.append(f"|{segment}| = √({_factor(dx)}² + {_factor(dy)}²)")
            lines.append(f"|{segment}| = {root}" + _suffix(unit))
        else:
            c = third[0]
            ex, ey = (subtract(v, u) for u, v in zip(origin, points[c], strict=True))
            (det, _), = runtime.library("determinant", (dx, dy, ex, ey))
            require(det, "Three collinear points do not define a triangle.")
            area = runtime.ARITHMETIC["divide"](abs(det), Fraction(2))
            shape = "".join((a, b, c)) if all(len(k) == 1 for k in (a, b, c)) else ",".join((a, b, c))
            lines.extend([f"→{segment} = ({_magnitude(dx)}, {_magnitude(dy)})",
                          f"→{_pair(a, c)} = ({_magnitude(ex)}, {_magnitude(ey)})",
                          f"S = |{_factor(dx)}·{_factor(ey)} − {_factor(dy)}·{_factor(ex)}| / 2",
                          f"S(△{shape}) = {_magnitude(area)}" + _suffix(unit + "²" if unit else "")])
    return lines


def _polynomial(coeff, variable):
    terms = []
    for q, power in zip(coeff, (variable + "²", variable, ""), strict=True):
        if q:
            prefix = (" − " if terms else "−") if q < 0 else (" + " if terms else "")
            factor = "" if abs(q) == 1 and power else _magnitude(abs(q)) + ("·" if power else "")
            terms.append(prefix + factor + power)
    return "".join(terms)


def turning_extremum(coefficient, lo, hi, vertex):
    if runtime.contains(lo, hi, True, True, vertex):
        return "minimum" if coefficient > 0 else "maximum"


def turning_queries(solve, extremum):
    """Every visible turning point gives both coordinates and its extremum type."""
    if extremum is None:
        return solve
    return list(dict.fromkeys(extremum if task == "vertex" else task for task in solve))


def curve_facts(work, extremum, start_value):
    """Compare the requested results on the actual interval in their original order."""
    names, units, solve = curve_fields(work, pending=True)
    tasks = turning_queries(solve, extremum)
    # When the start is not a root, both intervals have the same zeros. Keep any explicit
    # qualifier on the displayed solution and preserve separate questions.
    if start_value != 0 and "zeros" not in tasks:
        tasks = ["zeros" if task == "laterZero" else task for task in tasks]
    return names, units, tasks


def quadratic_steps(coeff, interval, vertex, disc, roots, exact, worksheet, values):
    """Derive the requested conclusions using the very same values as the plot."""
    (x, y), units, solve = worksheet
    ux, uy = map(_suffix, units)
    axes = [symbol + (f" ({u})" if u else "") for symbol, u in zip((x, y), units, strict=True)]
    lines = [f"{y} = " + _polynomial(coeff, x)] if solve else []
    a, b, c = coeff
    vx, vy = vertex
    lo, hi = interval
    candidates = [lo, hi]
    extremum = turning_extremum(a, lo, hi, vx)
    visible_vertex = extremum is not None
    require(visible_vertex or "vertex" not in solve, "Vertex outside the requested interval.")
    solve = turning_queries(solve, extremum)
    if visible_vertex:
        candidates.append(vx)
    roots_shown = False
    vertex_shown = False
    endpoints_shown = False
    for kind in solve:
        if kind in ("maximum", "minimum"):
            if not vertex_shown:
                lines.append(f"{x}ᵥ = {_factor(-b)}/(2·{_factor(a)}) = {_magnitude(vx)}" + ux)
                if visible_vertex:
                    substitution = f"{y}({_magnitude(vx)}) = " + _polynomial(coeff, _factor(vx))
                    value = _magnitude(vy) + uy
                    if len(substitution) + len(value) <= 35:
                        lines.append(substitution + " = " + value)
                    else:
                        lines.extend([substitution, f"{y}ᵥ = " + value])
                vertex_shown = True
            optimum = max if kind == "maximum" else min
            value = optimum(values[k] for k in candidates)
            positions = sorted({k for k in candidates if values[k] == value})
            if vx not in positions and not endpoints_shown:
                endpoints_shown = True
                lines.extend(f"{y}({_magnitude(k)}) = {_magnitude(values[k])}" + uy for k in (lo, hi))
            result = f"{kind[:3]} {y} = {_magnitude(value)}" + uy
            at = f"{x} = " + ", ".join(_magnitude(k) + ux for k in positions)
            lines.extend([result + ", " + at] if len(result)+len(at) <= 36 else [result, at])
        elif kind == "yIntercept":
            require(runtime.contains(lo, hi, True, True, 0), "The domain excludes the vertical axis.")
            lines.append(f"{y}(0) = {_magnitude(c)}" + uy)
        else:
            if not roots_shown:
                symbol = next(s for s in ("D", "Δ", "disc") if s not in (x,y))
                lines.extend([f"{symbol} = {_factor(b)}² − 4·{_factor(a)}·{_factor(c)} = {_magnitude(disc)}",
                              f"{y} = 0 ⇒ {x} = ({_magnitude(-b)} ± √{_factor(disc)})/(2·{_factor(a)})"])
                roots_shown = True
            eligible = [r for r in roots if runtime.contains(lo, hi, kind == "zeros", True, r)]
            require(eligible, "No requested zero in the specified domain.")
            sign = " = " if exact else " ≈ "
            label = x if kind == "zeros" else f"{y} = 0, {x} > {_magnitude(lo)}{ux} ⇒ {x}"
            lines.append(label + sign + ", ".join((_magnitude(k) if exact else fmt(k)) + ux
                                                  for k in sorted(eligible)))
    return axes, lines


def legend(rows, additional=0):
    require(len(rows) + additional <= 12 and all(0 < len(row) <= 38 for row in rows),
            "Separate long working or crowded labels across coordinate drawings.")
