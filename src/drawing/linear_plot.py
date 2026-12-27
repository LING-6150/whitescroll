"""Exact affine graphs. Bind the givens before solving for any derived point."""
from fractions import Fraction

from ..lean import guards, runtime
from . import constructions, plane_work
from .figures import array, fields, number, require
from .plane_work import _factor, _magnitude, _polynomial, _suffix

# A single graph can mark both axis cuts and one closed level query.
DIRECTION = {"equal": 0, "atLeast": 1, "atMost": -1}
RELATION = {"equal": "=", "atLeast": "≥", "atMost": "≤"}


def inputs(args):
    fields(args, "lineGiven domain symbols units parameters axes level")
    given = args["lineGiven"]
    require(isinstance(given, dict), "Supply two points or a signed rate and initial value.")
    points = []
    names = []
    if "points" in given:
        fields(given, "points")
        for row in array(given["points"], 2, 2):
            fields(row, "name x y")
            label = row["name"]
            require(isinstance(label,str) and label == label.strip() and len(label) <= 8,
                    "Copy a short point name or leave it empty.")
            points.append((number(row["x"]),number(row["y"]),label))
            if label:
                names.append(label)
        require(guards.distinct(names) and points[0][0] != points[1][0],
                "A function needs distinct abscissas and unambiguous point names.")
    else:
        fields(given, "rate initial")
        number(given["rate"])
        number(given["initial"])
    domain = [number(q) for q in array(args["domain"],0,2)]
    require(not domain or len(domain) == 2 and domain[0] < domain[1],
            "Use an increasing closed interval or an unrestricted line.")
    axes = array(args["axes"],0,2)
    require(all(isinstance(k,str) for k in axes) and guards.selection(["x","y"],axes),
            "Request each axis crossing at most once.")
    level = args["level"]
    if level is not None:
        fields(level, "value relation")
        number(level["value"])
        relation = level["relation"]
        require(isinstance(relation,str) and relation in DIRECTION and (domain or relation == "equal"),
                "A first inequality needs a bounded interval.")
    symbols, units, _ = plane_work.curve_fields(dict(symbols=args["symbols"],units=args["units"],solve=[]))
    params = array(args["parameters"],2,2)
    require(all(isinstance(k,str) and len(k) <= 5 and (not k or k.isalpha()) for k in params),
            "Use the slope and intercept symbols only.")
    parameters = [k or default for k,default in zip(params,("m","b"),strict=True)]
    require(guards.distinct(symbols + parameters), "Use distinct variables and parameters.")
    return points, domain, symbols, units, parameters


def facts(args):
    """Preserve ordered source coordinates, scales and roles across JSON number spellings."""
    points, domain, _, units, _ = inputs(args)
    given = args["lineGiven"]
    supplied = ([[str(u),str(v),name] for u,v,name in points] if points else
                [str(number(given[k])) for k in ("rate","initial")])
    level = args["level"]
    return [dict(givens=supplied,domain=list(map(str,domain)),symbols=args["symbols"],units=units,
                 parameters=args["parameters"],axes=sorted(args["axes"]),
                 level=[level["relation"],str(number(level["value"]))] if level else [])]


def render(args):
    points, domain, (x,y), (ux,uy), (slope,constant) = inputs(args)
    # Unit labels qualify the variable, avoiding inflection of free-form unit words.
    horizontal = x + (f" [{ux}]" if ux else "")
    steps = []
    if points:
        (u,v,_),(w,z,_) = sorted(points)
        m = runtime.interval(u,v,w,z)[0]
        b = runtime.affine(v,-m,u)
        steps += [f"{slope} = ({_magnitude(z)} − {_factor(v)})/({_magnitude(w)} − {_factor(u)}) = {_magnitude(m)}",
                  f"{constant} = {_magnitude(v)} − {_factor(m)}·{_factor(u)} = {_magnitude(b)}"]
    else:
        given = args["lineGiven"]
        m, b = number(given["rate"]), number(given["initial"])
        if ux or uy:
            rate_unit = f" {uy}/{ux}" if ux and uy else ""
            steps.extend([f"{y}(0) = {_magnitude(b)}" + _suffix(uy),
                          f"Δ{y}/Δ{x} = {_magnitude(m)}" + rate_unit,
                          f"{y} = {y}(0) + {_factor(m)}·{x}"])
        if any(args["parameters"]):
            steps.append(f"{slope} = {_magnitude(m)}, {constant} = {_magnitude(b)}")
    steps.append(f"{y} = " + (_polynomial((0,m,b),x) or "0"))
    values, labels = {}, {}

    def value(t):
        return runtime.affine(b,m,t)

    def record(t, name=""):
        require(not domain or runtime.contains(*domain,True,True,t),
                "A required point lies outside the graph interval.")
        v = values[t] = value(t)
        if name or t not in labels:
            labels[t] = name + f"({_magnitude(t)}, {_magnitude(v)})"

    for u,v,name in points:
        require(value(u) == v, "A given point does not lie on the calculated line.")
        record(u,name)
    if domain:
        lo,hi = domain
        record(lo)
        record(hi)
        steps.append(f"{_magnitude(lo)} ≤ {horizontal} ≤ {_magnitude(hi)}")

    def cross(level):
        require(m, "The horizontal line has no unique crossing at this level.")
        delta = runtime.ARITHMETIC["subtract"](level,b)
        t = runtime.ARITHMETIC["divide"](delta,m)
        require(runtime.axis_cut(m,delta,t,0) and value(t) == level, "Invalid line crossing.")
        steps.append(f"{horizontal} = ({_magnitude(level)} − {_factor(b)})/{_factor(m)} = {_magnitude(t)}")
        return t

    for axis in args["axes"]:
        if axis == "x":
            steps.append(f"{y} = 0 ⇒ {_magnitude(m)}·{x} = {_magnitude(-b)}")
            record(cross(Fraction()))
        else:
            steps.append(f"{x} = 0 ⇒ {y} = {_factor(m)}·0 + {_factor(b)} = {_magnitude(b)}")
            record(Fraction())
    if query := args["level"]:
        level = number(query["value"])
        relation = query["relation"]
        sense = DIRECTION[relation]
        steps.append(f"{y} {RELATION[relation]} {_magnitude(level)}" + _suffix(uy))
        if domain and runtime.reached(sense,level,value(lo)):
            t = lo
            steps.append(f"{horizontal} = {_magnitude(lo)}")
        else:
            t = cross(level)
        require(not domain or runtime.first_level(lo,hi,b,m,sense,level,t),
                "No verified first attainment within this interval.")
        record(t)
    if not domain:
        # Automatic viewport only. No derived window is an input constraint.
        anchors = {Fraction(), *values}
        left,right = min(anchors),max(anchors)
        pad = (right-left)/4 if left < right else Fraction(1)
        for t in (left-pad,right+pad):
            values[t] = value(t)
    plane_work.legend([*labels.values(),*steps])
    axes = [k + (f" ({unit})" if unit else "") for k,unit in ((x,ux),(y,uy))]
    drawing,_ = constructions.function_drawing(values,labels,axes,steps,extend=not domain)
    return drawing, "\n".join([*steps, ", ".join(labels[t] for t in sorted(labels))])
