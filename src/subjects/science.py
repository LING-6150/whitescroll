"""Exact, unit-specific school calculations and read-only study comparisons."""
from fractions import Fraction

from ..lean import runtime as rules
from .calculations import display
from . import library
from .circuits import load_ids
from ..drawing.figures import array, fields, index, number, require, secant_data
from ..planner import verbatim


# The names are part of the tool contract. Never infer a unit or a constant.
SCIENCE_INPUTS = {
    "amount": ("massG", "molarMassGPerMol"),
    "molarity": ("moles", "volumeL"),
    "dilution": ("initialMolPerL", "initialML", "finalML"),
    "net_force": ("massKg", "accelerationMps2"),
    "kinetic_energy": ("massKg", "velocityMps"),
    "motion_1d": ("initialMps", "accelerationMps2", "seconds"),
    "linear_equation": ("a", "b", "c"),
}
QUANTITIES = {**SCIENCE_INPUTS, **library.QUANTITIES}
POSITIVE = {"molarMassGPerMol", "volumeL", "initialML", "finalML", "massKg", "volts", "ohms"}
NONNEGATIVE = {"massG", "moles", "initialMolPerL", "seconds"}
HALF = Fraction(1, 2)
SYMBOLS = {
    "massG":"m (g)", "molarMassGPerMol":"M (g/mol)", "moles":"n (mol)", "volumeL":"V (L)",
    "initialMolPerL":"c₁ (mol/L)", "initialML":"V₁ (mL)", "finalML":"V₂ (mL)",
    "massKg":"m (kg)", "accelerationMps2":"a (m/s²)", "velocityMps":"v (m/s)",
    "initialMps":"u (m/s)", "seconds":"t (s)", "a":"a", "b":"b", "c":"c",
}


def input_label(op, key):
    return library.label(op, key) if op in library.QUANTITIES else SYMBOLS[key]


def quantity(key, value):
    q = number(value)
    require(q > 0 or key not in POSITIVE, f"{key} must be positive.")
    require(q >= 0 or key not in NONNEGATIVE, f"{key} cannot be negative.")
    require(q.denominator <= 10**12, "Use at most twelve decimal places.")
    return q


def series(volts, resistors):
    """Ideal source, single unbroken path. Keep order even for equal resistors."""
    total = sum(resistors)
    current = rules.product(volts, 1 / total)
    drops = [rules.product(current, r) for r in resistors]
    require(sum(drops) == volts, "Inconsistent voltage drops.")
    return total, current, drops


def series_readings(args):
    """Return the measured voltages only for a fully specified single path."""
    resistance = args.get("ohms", {})
    loads = load_ids(args)
    if (len(args["routes"]) != 1 or args["blocked"] or "volts" not in args or not loads
            or not all(k in resistance for k in loads)):
        return None
    total, current, drops = series(number(args["volts"]), [number(resistance[k]) for k in loads])
    return total, current, dict(zip(loads, drops, strict=True))


def trend(metric, old, new):
    direction = rules.direction(old, new)
    return dict(metric=metric, before=display(old), after=display(new),
                direction={-1:"lower", 0:"same", 1:"higher"}[direction])


def series_result(volts, resistors, names, change=None, *, track_current=False):
    def reading(values):
        total, current, drops = series(volts, values)
        return [f"ΣR = {display(total)} Ω", f"I = U / ΣR = {display(current)} A",
                *(f"{key} · {display(r)} Ω → {display(u)} V"
                  for key, r, u in zip(names, values, drops, strict=True))], current

    lines, original = reading(resistors)
    if change is not None:
        fields(change, "index ohms")
        i = index(change["index"], len(resistors))
        before = lines
        values = list(resistors)
        values[i] = quantity("ohms", change["ohms"])
        lines, proposed = reading(values)
    result = dict(steps=lines, answer=f"ΣU = {display(volts)} V")
    if change is not None:
        result["before"] = before
        if track_current:
            result["trend"] = trend("current", original, proposed)
    return result


def series_schematic(proposal):
    """Project already validated ordered series inputs onto the normal circuit tool."""
    args = proposal["args"]
    volts = args["volts"]
    ratings = {f"R{i}": r for i,r in enumerate(args["ohms"],1)}
    labels = {"pos": f"U = {display(quantity('volts',volts))} V", "neg": "U"}
    labels.update({k: f"{k} · {display(quantity('ohms',r))} Ω" for k,r in ratings.items()})
    components = {"pos":"positive", "neg":"negative", **dict.fromkeys(ratings,"resistor")}
    return dict(op="circuit", title=proposal["title"],
                args=dict(labels=labels, routes=[["pos",*ratings,"neg"]], blocked=[],
                          components=components, loads=list(ratings), ohms=ratings, volts=volts))


def solve(value):
    fields(value, "op title args")
    verbatim(value["title"], 110)
    op, args = value["op"], value["args"]
    if op == "series_dc":
        fields(args, "volts ohms", "change")
        resistors = [quantity("ohms", r) for r in array(args["ohms"], 1, 6)]
        if "change" in args:
            fields(args["change"], "index ohms")
        return series_result(quantity("volts", args["volts"]), resistors,
                             [f"R{i+1}" for i in range(len(resistors))], args.get("change"))
    require(isinstance(op, str) and op in SCIENCE_INPUTS, "Choose a supported science operation.")
    keys = QUANTITIES[op]
    fields(args, " ".join(keys))
    x, y, *other = [quantity(k, args[k]) for k in keys]
    a, b = display(x), display(y)
    if op in ("amount", "molarity"):
        symbol, formula, unit = ("n", "m / M", "mol") if op == "amount" else ("c", "n / V", "mol/L")
        result = rules.ratio(x, 1 / y)
        return dict(steps=[f"{symbol} = {formula}", f"{a} ÷ {b}"], answer=f"{symbol} = {display(result)} {unit}")
    if op == "dilution":
        final, = other
        require(final >= y, "Dilution requires a final volume at least as large as the initial volume.")
        result = rules.dilute(x, y, 1 / final)
        return dict(steps=["c₁ V₁ = c₂ V₂", f"c₂ = {a} × {b} / {display(final)}"],
                    answer=f"c₂ = {display(result)} mol/L")
    if op == "net_force":
        return dict(steps=["F = m a", f"{a} kg × ({b} m/s²)"], answer=f"F = {display(rules.product(x,y))} N")
    if op == "kinetic_energy":
        return dict(steps=["K = m v² / 2", f"{a} × ({b})² / 2"], answer=f"K = {display(rules.energy(x,y,HALF))} J")
    if op == "motion_1d":
        t, = other
        v, s = rules.motion(x, y, t, HALF)
        return dict(steps=[f"v = u + a t = {display(v)} m/s", "Δx = (u + v) t / 2"],
                    answer=f"Δx = {display(s)} m")
    c, = other
    require(x, "No unique solution for a zero coefficient.")
    solution = rules.solve(1 / x, y, c)
    return dict(steps=["a x + b = c", f"x = ({display(c)} − ({b})) / ({a})"],
                answer=f"x = {display(solution)}")


def worksheet_reading(op, args):
    if op in library.QUANTITIES:
        return library.evaluate(op, args)[1]
    return solve(dict(op=op, title=op, args=args))


def worksheet(op, args, count):
    """Each independent variable has a stable, selectable mark."""
    from ..drawing.figures import text
    result = worksheet_reading(op, args)
    inputs = [f"{input_label(op,k)} = {display(number(args[k]))}" for k in QUANTITIES[op]]
    rows = [*inputs, *result["steps"], result["answer"]]
    drawing = [text(200, 36+328*i/(len(rows)-1), label,
                    "blue" if i < len(inputs) else "green" if i == len(rows)-1 else "ink",
                    cell=380,
                    **({"id":f"q{i}"} if i < len(inputs) else {})) for i,label in enumerate(rows)]
    ends = [len(inputs) + i*(len(rows)-len(inputs))//(count-1) for i in range(count)]
    return drawing, ends, " · ".join(rows)


def measure(value):
    """Read a public study or evaluate one hypothetical change without mutation."""
    from ..lessons.study import snapshot
    fields(value, "op title args")
    require(value["op"] == "study_reading", "Expected a study reading.")
    verbatim(value["title"], 110)
    args = value["args"]
    fields(args, "study target", "value language")
    language = args.get("language", "en")
    require(language in ("en","zh"), "Choose en or zh for measured narration.")
    study, target = args["study"], verbatim(args["target"], 8)
    fields(study, "version op args")
    require(type(study["version"]) is int and 1 <= study["version"] <= 12, "Invalid study version.")
    require(isinstance(study["args"], dict) and len(study["args"]) <= 8, "Invalid study arguments.")
    snapshot(study, study["version"])
    data = study["args"]
    def comparison(result, updated):
        from ..lessons.readings import bind
        from ..lessons.study import render
        drawing, ends, _ = render(study["op"], updated, 4)
        cues = [dict(strokes=end) for end in ends]
        bind(dict(layout="flow"), dict(study,args=updated), drawing, cues, language)
        result["preview"] = dict(drawing=drawing, cues=[dict(text=s["text"], strokes=s["strokes"]) for s in cues])
        return result
    if study["op"] in QUANTITIES:
        op = study["op"]
        keys = {f"q{i}": k for i,k in enumerate(QUANTITIES[op])}
        require(target in keys, "Select a measured input.")
        original = worksheet_reading(op, data)
        if "value" not in args:
            return original
        key = keys[target]
        updated = {**data,key:args["value"]}
        result = worksheet_reading(op, updated)
        symbol = input_label(op, key)
        result["before"] = [f"{symbol} = {display(number(data[key]))}", *original["steps"],original["answer"]]
        result["steps"].insert(0, f"{symbol} = {display(number(updated[key]))}")
        return comparison(result, updated)
    if study["op"] == "circuit":
        require(len(data["routes"]) == 1 and not data["blocked"] and "volts" in data,
                "A closed series circuit with a specified supply is required.")
        ohms = data.get("ohms", {})
        loads = load_ids(data)
        ids = [k for k in data["routes"][0] if k in loads]
        require(target in ids and len(ids) <= 6 and all(k in ohms for k in ids),
                "Select a known series resistance and specify all loads.")
        change = dict(index=ids.index(target), ohms=args["value"]) if "value" in args else None
        # Captions on older boards can include the original measured value.
        # Use stable path positions in BOTH comparison columns and the preview.
        # Never rewrite the source label or try to parse a unit out of prose.
        labels = data["labels"]
        if change:
            labels = {**labels, **{key: f"R{i}" for i,key in enumerate(ids,1)}}
        result = series_result(quantity("volts",data["volts"]), [quantity("ohms",ohms[k]) for k in ids],
                               [labels[k] for k in ids], change, track_current=True)
        return comparison(result, dict(data,labels=labels,ohms={**ohms,target:args["value"]})) if change else result
    require(study["op"] == "secant", "Select a quadratic study or a series circuit.")
    curve = secant_data(data)
    samples = {f"p{i}": x for i, (x, _, _) in enumerate(curve.lines)}
    require(target == "anchor" or target in samples, "Select a measured point.")
    def reading(x):
        fixed = target == "anchor"
        a = x if fixed else curve.anchor
        m, _ = rules.quadratic_line(*curve.coefficients, a, x)
        point = curve.fixed if fixed else curve.moving
        require(fixed or a != x, "Coincident points do not define a secant.")
        return [f"{point}({display(x)}, {display(curve.value(x))})",
                f"f′({display(x)}) = {display(m)}" if fixed else f"m = {display(m)}"], m
    original, old_slope = reading(curve.anchor if target == "anchor" else samples[target])
    if "value" not in args:
        return dict(steps=original[:1], answer=original[-1])
    x = quantity("x",args["value"])
    require(curve.domain[0] <= x <= curve.domain[1], "New coordinate lies outside the current domain.")
    changed, new_slope = reading(x)
    updated = dict(data)
    if target == "anchor":
        updated.update(anchor=args["value"],tangent=True)
    else:
        updated["samples"] = [args["value"] if number(u)==samples[target] else u for u in data["samples"]]
    metric = "tangent" if target == "anchor" else "secant"
    return comparison(dict(before=original, steps=changed[:1], answer=changed[-1],
                           trend=trend(metric, old_slope, new_slope)), updated)
