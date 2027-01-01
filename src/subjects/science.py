"""Exact, unit-specific school calculations and read-only study comparisons."""
from fractions import Fraction

from ..lean import guards, runtime as rules
from .calculations import display
from . import circuits, library, reporting, trajectories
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
MEASURED = ("secant", "circuit", "trajectories", *QUANTITIES)
# Public measure_study limit, including optional circuit topology and load fields.
MAX_STUDY_ARGS = 10
POSITIVE = {"molarMassGPerMol", "volumeL", "initialML", "finalML", "massKg", "volts", "ohms"}
NONNEGATIVE = {"massG", "moles", "initialMolPerL", "seconds"}
HALF = Fraction(1, 2)
# A DC worksheet has at most eight steps including the common voltage and sum.
BRANCH_INDICES = "₁₂₃₄₅₆"
SYMBOLS = {
    "massG":"m (g)", "molarMassGPerMol":"M (g/mol)", "moles":"n (mol)", "volumeL":"V (L)",
    "initialMolPerL":"c₁ (mol/L)", "initialML":"V₁ (mL)", "finalML":"V₂ (mL)",
    "massKg":"m (kg)", "accelerationMps2":"a (m/s²)", "velocityMps":"v (m/s)",
    "initialMps":"u (m/s)", "seconds":"t (s)", "a":"a", "b":"b", "c":"c",
}


def input_label(op, key, args=None):
    return library.label(op, key, args) if op in library.QUANTITIES else SYMBOLS[key]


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


def series_principle(zh):
    """Explain series_drop_scale within one circuit, holding the common current fixed."""
    return ("串联电阻中的电流相同。由电压降等于电流乘以电阻可知，各电阻的电压降与阻值成正比。" if zh else
            "Series resistors carry the same current. Since V = IR, their voltage drops are proportional to their resistances.")


def series_path(args):
    """Device IDs with measured drop labels, in supply-to-return order."""
    if len(args["routes"]) != 1 or args["blocked"] or "volts" not in args:
        return []
    loads = load_ids(args)
    path = [key for key in args["routes"][0] if key in loads]
    return path if len(path) == len(loads) and all(k in args.get("ohms", {}) for k in path) else []


def series_readings(args):
    """Return the measured voltages only for a fully specified single path."""
    loads = series_path(args)
    if not loads:
        return None
    resistance = args["ohms"]
    total, current, drops = series(number(args["volts"]), [number(resistance[k]) for k in loads])
    return total, current, dict(zip(loads, drops, strict=True))


def trend(metric, old, new):
    direction = rules.direction(old, new)
    return dict(metric=metric, before=display(old), after=display(new),
                direction={-1:"lower", 0:"same", 1:"higher"}[direction])


def series_result(volts, resistors, names, change=None, *, track_current=False, worked=False):
    def reading(values):
        total, current, drops = series(volts, values)
        return [f"ΣR = {display(total)} Ω", f"I = U / ΣR = {display(current)} A",
                *((f"U({key}) = {display(current)} A × {display(r)} Ω = {display(u)} V" if worked else
                   f"{key} · {display(r)} Ω → {display(u)} V")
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


def series_outputs(args):
    """Name the available readings in path order for answer-only presentations.

    The independent readers get the symbols alone. The final values always
    come from the checked operands, including the index of a replacement.
    """
    volts = quantity("volts", args["volts"])
    resistors = [quantity("ohms", r) for r in args["ohms"]]
    outputs = {}

    def add(prefix):
        total, current, drops = series(volts, resistors)
        for name, value, unit in [("total resistance",total,"Ω"), ("current",current,"A"),
                                  ("voltage sum",volts,"V"),
                                  *((f"voltage drop R{i}",v,"V") for i,v in enumerate(drops,1))]:
            label = display(value)
            outputs[prefix+name] = dict(value=label, quantity=f"{label} {unit}")

    change = args.get("change")
    add("before " if change else "")
    if change is not None:
        i = index(change["index"], len(resistors))
        resistors[i] = quantity("ohms", change["ohms"])
        add("after ")
    return outputs


def parallel_result(volts, resistors):
    """An ideal source directly across one resistor on each parallel branch."""
    currents, total = circuits.parallel_currents(volts, resistors)
    indices = BRANCH_INDICES[:len(resistors)]
    common = " = ".join("U" + k for k in indices)
    lines = [f"{common} = {display(volts)} V"]
    for k, resistance, current in zip(indices, resistors, currents, strict=True):
        lines.append(f"I{k} = {display(volts)} V ÷ {display(resistance)} Ω = {display(current)} A")
    lines.append("I = " + " + ".join("I" + k for k in indices))
    return dict(steps=lines, answer=f"I = {display(total)} A")


def dc_outputs(op, resistors):
    """Stable electrical identifiers are indexed by physical order, even for equal ratings."""
    if op == "series_dc":
        entries = {"ΣR": ("total resistance", "Ω"), "I": ("circuit current", "A")}
        entries.update({f"U{i}": (f"voltage drop R{i} ({r} Ω)", "V")
                        for i, r in enumerate(resistors, 1)})
        return entries
    require(op == "parallel_dc", "Expected a DC worksheet.")
    entries = {f"I{i}": (f"branch current R{i} ({r} Ω)", "A")
               for i, r in enumerate(resistors, 1)}
    entries["I"] = ("total supply current", "A")
    return entries


def output_slots(proposal, result):
    """Project only named displayed results. Keep values hidden from the reader."""
    if "results" in result:
        entries = [(r["name"], r["unit"]) for r in result["results"]]
    elif proposal["op"] == "statistics":
        work = proposal["args"]["work"]
        entries = [(query, work["yUnit"]) for query in work["queries"]]
    elif proposal["op"] in ("series_dc", "parallel_dc") and "before" not in result:
        entries = list(dc_outputs(proposal["op"], proposal["args"]["ohms"]).values())
        # In parallel the common voltage is a given and the total appears in answer.
        expected = len(entries) + int(proposal["op"] == "parallel_dc")
        require(len(result["steps"]) == expected, "Incomplete circuit readings.")
    else:
        entries = [(r.get("displayName", r["symbol"]), r["unit"]) for r in result.get("readings", [])]
    return {f"out{i+1}": dict(name=name, unit=unit) for i,(name,unit) in enumerate(entries)}


def series_preview(graphic, language, change=None):
    """Project a checked single path into reversible, read-only circuit views.

    The ordered load IDs also index the worksheet. Keep a replacement bound to
    one ID even if other components have identical ratings or the nodes move.
    """
    from ..mcp_tools import TOOLS
    graph = graphic["graph"]
    require(language in ("en","zh"), "Series explanations support English and Chinese.")
    require("circuit" in graph, "Select a rated series circuit.")
    circuit = graph["circuit"]
    ids = series_path(dict(circuit, routes=graph["paths"], blocked=graph.get("blocked",[])))
    require(1 <= len(ids) <= 6 and all(circuit["components"][k] == "resistor" for k in ids),
            "Use one closed path with a supply voltage and one to six rated resistors.")
    labels = {n["id"]: n["label"] for n in graph["nodes"]}
    ratings = circuit["ohms"]
    volts = quantity("volts", circuit["volts"])
    values = [quantity("ohms", ratings[k]) for k in ids]
    names = [labels[k] for k in ids]
    zh = language == "zh"
    total = sum(values)
    voltage = display(volts)
    if change is None:
        result = series_result(volts, values, names)
        reason = (f"串联时电流处处相同。电阻相加得 {display(total)} Ω，用电源电压 {voltage} V 除以总电阻就得到电流。" if zh else
                  f"The same current flows through every resistor. Add the resistances to get {display(total)} Ω, "
                  f"then divide the supply voltage of {voltage} V by that total.")
        panel = dict(language=language, steps=result["steps"], explanation=reason)
    else:
        fields(change, "target ohms")
        key = change["target"]
        require(key in ids, "Select one resistor on this circuit.")
        i = ids.index(key)
        new = quantity("ohms",change["ohms"])
        result = series_result(volts, values, names, dict(index=i,ohms=change["ohms"]))
        updated = dict(circuit, ohms={**ratings, key:change["ohms"]})
        proposed = TOOLS["render_graphic"].call(dict(graph=dict(graph, circuit=updated)))
        other = total - values[i] + new
        # Science.Physics.series_current_scale. Use exact factors even when
        # the diagram needs a rounded current to fit a component label.
        r = rules.product(other, 1/total)
        factor = rules.product(total, 1/other)
        reason = (f"电源电压保持 {voltage} V。串联电阻相加，总电阻变为原来的 {r} 倍。"
                  f"由 I = U / ΣR，电流变为原来的 {factor} 倍。" if zh else
                  f"The supply stays at {voltage} V. The resistances add in series. "
                  f"Total resistance is now {r} times its original value, "
                  f"so I = U / ΣR gives {factor} times the original current.")
        if factor == 1:
            reason = (f"电源电压保持 {voltage} V，总电阻不变。由 I = U / ΣR，电流也不变。" if zh else
                      f"The supply stays at {voltage} V and total resistance is unchanged. "
                      "By I = U / ΣR the current stays the same.")
        panel = dict(language=language, steps=result["before"], explanation=reason,
                     change=change, proposed=proposed, after=result["steps"])
    return dict(graphic, series=panel)


def series_schematic(proposal):
    """Project already validated ordered series inputs onto the normal circuit tool."""
    args = proposal["args"]
    volts = args["volts"]
    ratings = {f"R{i}": r for i,r in enumerate(args["ohms"],1)}
    labels = {"pos": "U", "neg": "U", **{k: k for k in ratings}}
    components = {"pos":"positive", "neg":"negative", **dict.fromkeys(ratings,"resistor")}
    return dict(op="circuit", title=proposal["title"],
                args=dict(labels=labels, routes=[["pos",*ratings,"neg"]], blocked=[],
                          components=components, loads=list(ratings), ohms=ratings, volts=volts))


# Up to six requested results and a source row fit the shared worksheet.
MAX_STATISTICS = 6
_STAT_LABELS = {
    "ascending": ("Ascending", "升序"), "descending": ("Descending", "降序"),
    "mode": ("Mode", "众数"),
    "median": ("Median", "中位数"), "mean": ("Mean", "平均值"), "sum": ("Sum", "总和"),
    "range": ("Range", "极差"), "minimum": ("Min", "最小值"), "maximum": ("Max", "最大值"),
}


def statistic_label(query, language):
    """Use the same labels in computed rows and the guided reveal."""
    return _STAT_LABELS[query][language == "zh"]


def sample_values(args):
    """Validate the original ordered measurements, without removing duplicates."""
    fields(args, "values work")
    values = [number(v) for v in array(args["values"], 1, rules.SAMPLE_LIMIT)]
    work = args["work"]
    fields(work, "queries language xUnit yUnit", "resultsOnly")
    require(work["xUnit"] == "", "A sample has no horizontal axis.")
    require(type(work.get("resultsOnly", False)) is bool, "Choose whether to show working.")
    require(work["language"] in ("en", "zh"), "Choose English or Chinese labels.")
    unit = verbatim(work["yUnit"], 12, optional=True)
    require(unit.strip() == unit and unit.isprintable(), "Supply a short, printable unit.")
    queries = array(work["queries"], 1, MAX_STATISTICS)
    require(all(isinstance(q, str) for q in queries)
            and guards.selection(list(rules.SAMPLE_QUERIES), queries),
            "Choose each supported statistic at most once.")
    require(not {"ascending", "descending"} <= set(queries), "Choose one ordering.")
    return values


def divisibility_probability(args):
    """Uniform draw from a closed integer interval. Never accept a supplied event count."""
    fields(args, "lower upper", "allOf anyOf")
    require(("allOf" in args) != ("anyOf" in args), "Choose exactly one of allOf or anyOf.")
    lower, upper = args["lower"], args["upper"]
    every = "allOf" in args
    divisors = args["allOf" if every else "anyOf"]
    matches, total = rules.divisibility(lower, upper, every, divisors)
    count = len(matches)
    probability = Fraction(count, total)

    # Keep each line within the board's 48-character text cells. Only the
    # displayed list can be abbreviated. The full event determines the count.
    lines = [f"Ω = [{lower}, {upper}] ∩ ℤ"]
    predicate = (" ∧ " if every else " ∨ ").join(f"{d} ∣ x" for d in divisors)
    event = "E = {x ∈ Ω | " + predicate + "}"
    if len(event) > 48:
        # Each step may be a separate spoken card, so keep every set intact.
        domain = "D"
        definition = "D = {" + ", ".join(map(str, divisors)) + "}"
        if len(definition) <= 48:
            lines.append(definition)
        else:
            # At most eight divisors with at most seven digits each.
            lines.append("D₁ = {" + ", ".join(map(str, divisors[:4])) + "}")
            lines.append("D₂ = {" + ", ".join(map(str, divisors[4:])) + "}")
            domain = "(D₁ ∪ D₂)"
        event = "E = {x ∈ Ω | " + ("∀" if every else "∃") + " d ∈ " + domain + ", d ∣ x}"
    lines.append(event)
    if not matches:
        lines.append("E = ∅")
    else:
        members = ", ".join(map(str, matches[:10]))
        if count > 10 or len(members) > 42:
            lines.append(f"{matches[0]}, {matches[1]}, {matches[-1]} ∈ E")
        else:
            lines.append("E = {" + members + "}")
    lines.append(f"|E| = {count}, |Ω| = {total}")
    forms = dict.fromkeys((f"{count}/{total}", str(probability), display(probability)))
    answer = "P(E) = " + " = ".join(forms)
    percent = display(probability * 100)
    if "/" not in percent and len(answer) + len(percent) + 4 <= 48:
        answer += f" = {percent}%"
    return dict(steps=lines, answer=answer)


def statistics(args):
    """Show one labeled row per query in request order using exact arithmetic."""
    values = sample_values(args)
    work = args["work"]
    ordered, total, mean, median, spread = rules.sample(values)
    answers = dict(minimum=ordered[0], maximum=ordered[-1], sum=total,
                   mean=mean, median=median, range=spread)
    unit = " " + work["yUnit"] if work["yUnit"] else ""
    zh = work["language"] == "zh"
    brief = work.get("resultsOnly", False)

    def term(v):
        return f"({display(v)})" if v < 0 else display(v)

    def series(items):
        return ", ".join(map(display, items)) + unit

    def row(query):
        label = statistic_label(query, work["language"])
        if query in ("ascending", "descending"):
            return label + "  " + series(ordered if query == "ascending" else reversed(ordered))
        if query == "mode":
            from .samples import mode_line
            return mode_line(label, values, unit, zh, brief)
        body = display(answers[query]) + unit
        if not brief:
            n = len(values)
            if query == "median":
                if n % 2:
                    return label + " = " + body
                else:
                    step = f"({term(ordered[n//2-1])} + {term(ordered[n//2])}) / 2"
                body = step + " = " + body
            elif query == "range":
                body = f"{display(ordered[-1])} − {term(ordered[0])} = " + body
            elif query in ("sum", "mean"):
                terms = " + ".join(map(term, values))
                step = f"({terms}) / {n}" if query == "mean" else terms
                if len(label + step + body) + 6 > 48:
                    step = f"{display(total)} / {n}" if query == "mean" else ""
                if step:
                    body = step + " = " + body
        return label + " = " + body

    if brief:
        lines = []
    elif "median" in work["queries"] and not {"ascending", "descending"}.intersection(work["queries"]):
        lines = [("排序后 " if zh else "Sorted ") + series(ordered)]
    else:
        lines = [series(values)]
    lines.extend(row(q) for q in work["queries"])
    return dict(steps=lines[:-1], answer=lines[-1])

def solve(value):
    fields(value, "op title args")
    verbatim(value["title"], 110)
    op, args = value["op"], value["args"]
    if op == "divisibility_probability":
        return divisibility_probability(args)
    if op == "statistics":
        return statistics(args)
    if op == "parallel_dc":
        fields(args, "volts ohms")
        resistors = [quantity("ohms", r) for r in array(args["ohms"], 2, len(BRANCH_INDICES))]
        return parallel_result(quantity("volts", args["volts"]), resistors)
    if op == "series_dc":
        fields(args, "volts ohms", "change")
        resistors = [quantity("ohms", r) for r in array(args["ohms"], 1, 6)]
        if "change" in args:
            fields(args["change"], "index ohms")
        return series_result(quantity("volts", args["volts"]), resistors,
                             [f"R{i+1}" for i in range(len(resistors))], args.get("change"),
                             worked="change" not in args)
    require(isinstance(op, str) and op in SCIENCE_INPUTS, "Choose a supported science operation.")
    keys = QUANTITIES[op]
    fields(args, " ".join(keys), "report")
    _, rounding = reporting.policy(library.REPORTS[op],args["report"]) if "report" in args else ("",{})

    def reading(symbol, unit, q):
        row = dict(symbol=symbol, unit=unit, value=display(q), factor=str(q), radicand="1")
        if symbol in rounding:
            row["rounded"] = reporting.display_exact(q, 1, rounding[symbol])
        return row

    def finish(q, *steps):
        (symbol, unit, _), = library.OUTPUTS[op]
        return dict(steps=list(steps), answer=library.result_line(reading(symbol, unit, q)))
    x, y, *other = [quantity(k, args[k]) for k in keys]
    a, b = display(x), display(y)
    if op in ("amount", "molarity"):
        formula, = library.formulas(op).values()
        return finish(rules.ratio(x, 1 / y), formula, f"{a} ÷ {b}")
    if op == "dilution":
        final, = other
        require(final >= y, "Dilution requires a final volume at least as large as the initial volume.")
        result = rules.dilute(x, y, 1 / final)
        return finish(result, "c₁ V₁ = c₂ V₂", f"c₂ = {a} × {b} / {display(final)}")
    if op == "net_force":
        return finish(rules.product(x,y), library.formulas(op)["F"], f"{a} kg × ({b} m/s²)")
    if op == "kinetic_energy":
        return finish(rules.energy(x,y,HALF), library.formulas(op)["K"], f"{a} × ({b})² / 2")
    if op == "motion_1d":
        t, = other
        v, s = rules.motion(x, y, t, HALF)
        readings = [reading(symbol, unit, q)
                    for (symbol, unit, _), q in zip(library.OUTPUTS[op], (v, s), strict=True)]
        if rounding:
            return dict(op=op, readings=readings, **library.working(op,readings))
        return dict(op=op, readings=readings,
                    steps=[f"v = u + a t = {display(v)} m/s", "Δx = (u + v) t / 2"],
                    answer=f"Δx = {display(s)} m")
    c, = other
    require(x, "No unique solution for a zero coefficient.")
    solution = rules.solve(1 / x, y, c)
    return finish(solution, "a x + b = c", f"x = ({display(c)} − ({b})) / ({a})")


def worksheet_reading(op, args, outputs=None, *, compact=False):
    if outputs is not None:
        choices = library.OUTPUT_CHOICES.get(op, ())
        require(isinstance(outputs, list) and 1 <= len(outputs) <= len(choices)
                and all(isinstance(s, str) and 1 <= len(s) <= 48 for s in outputs),
                "Supply a nonempty list of worksheet output symbols.")
        if op in library.QUANTITIES:
            result = dict(op=op, readings=library.evaluate(op, args)[0])
        else:
            result = solve(dict(op=op, title=op, args=args))
        selected = library.select_outputs(result, args, outputs, include_givens=False, compact=compact)
        return dict(steps=selected["steps"], answer=selected["answer"])
    if op in library.QUANTITIES:
        rows, result = library.evaluate(op, args)
        return library.working(op, rows, compact=True) if compact else result
    # Measured diagrams retain their complete ordered working and cue boundaries.
    result = solve(dict(op=op, title=op, args=args))
    return dict(steps=result["steps"], answer=result["answer"])


def worksheet(op, args, count, *, outputs=None, checked=None):
    """Each independent variable has a stable, selectable mark."""
    from ..drawing.figures import text
    if checked is None:
        result = worksheet_reading(op, args, outputs, compact=True)
    else:
        # Givens already have their own selectable marks on a measured page.
        result = library.working(op, checked["readings"], compact=True) if "readings" in checked else checked
    inputs = [f"{input_label(op,k,args)} = {display(number(args[k]))}" for k in QUANTITIES[op]]
    rows = [*inputs, *result["steps"], result["answer"]]
    drawing = [text(200, 36+328*i/(len(rows)-1), label,
                    "blue" if i < len(inputs) else "green" if i == len(rows)-1 else "ink",
                    cell=380,
                    **({"id":f"q{i}"} if i < len(inputs) else {})) for i,label in enumerate(rows)]
    ends = [len(inputs) + i*(len(rows)-len(inputs))//(count-1) for i in range(count)]
    return drawing, ends, " · ".join(rows)


def measurement_inputs(value):
    """Check the reading envelope without evaluating a proposed change."""
    fields(value, "op title args")
    require(value["op"] == "study_reading", "Expected a study reading.")
    verbatim(value["title"], 110)
    args = value["args"]
    fields(args, "study target", "value open language branch peer")
    language = args.get("language", "en")
    require(language in ("en","zh"), "Choose en or zh for measured narration.")
    study, target = args["study"], verbatim(args["target"], 8)
    fields(study, "version op args", "outputs")
    require(type(study["version"]) is int and 1 <= study["version"] <= 12, "Invalid study version.")
    require(isinstance(study["args"], dict) and len(study["args"]) <= MAX_STUDY_ARGS, "Invalid study arguments.")
    data = study["args"]
    require(isinstance(data.get("components", {}), dict), "Use typed circuit components.")
    switch = study["op"] == "circuit" and data.get("components", {}).get(target) == "switch"
    require("value" not in args if switch else "open" not in args,
            "Use open only for a switch and value only for a numeric input.")
    if "branch" in args or "peer" in args:
        require(study["op"] == "circuit" and not switch and "value" not in args and
                args.get("branch") in circuits.BRANCH_READINGS, "Choose a read-only parallel branch measurement.")
        if "peer" in args:
            require(args["branch"] == "compare" and verbatim(args["peer"], 8) != target,
                    "Compare the selected resistor to a different branch.")
    if "value" in args:
        number(args["value"])
    if "open" in args:
        require(type(args["open"]) is bool, "Specify a boolean switch position.")
    return study, target, language, switch


def measure(value):
    """Read a public study or evaluate one hypothetical change without mutation."""
    from ..lessons.study import snapshot
    study, target, language, switch = measurement_inputs(value)
    snapshot(study, study["version"])
    args, data = value["args"], study["args"]
    if "branch" in args:
        return circuits.branch_reading(data, target, args["branch"], args.get("peer"), language == "zh")

    def comparison(result, updated):
        from ..lessons.readings import bind
        from ..lessons.study import render
        drawing, ends, _ = render(study["op"], updated, 4, outputs=study.get("outputs"))
        cues = [dict(strokes=end) for end in ends]
        bind(dict(layout="flow"), dict(study,args=updated), drawing, cues, language, reading=result)
        result["preview"] = dict(drawing=drawing, cues=[dict(text=s["text"], strokes=s["strokes"]) for s in cues])
        if switch:
            result["preview"]["blocked"] = updated["blocked"]
        return result
    if study["op"] == "trajectories":
        require(target in ("v0", "v1") or target == "pair" and "value" not in args,
                "Select one speed to change or read the pair together.")
        before, old = trajectories.read(data, language == "zh")
        if "value" not in args:
            return dict(steps=before[:-1], answer=before[-1])
        tracks = [dict(row, speed=args["value"]) if f"v{i}" == target else row
                  for i, row in enumerate(data["tracks"])]
        updated = dict(data, tracks=tracks)
        after, new = trajectories.read(updated, language == "zh")
        return comparison(dict(before=before, steps=after[:-1], answer=after[-1],
                               trend=trend("gap", old, new)), updated)
    if switch:
        before, old = circuits.switch_reading(data, target, language == "zh")
        if "open" not in args:
            return dict(steps=before[:-1], answer=before[-1])
        updated = circuits.switch_snapshot(data, target, args["open"])
        after, new = circuits.switch_reading(updated, target, language == "zh")
        return comparison(dict(before=before, steps=after[:-1], answer=after[-1],
                               trend=trend("paths", old, new)), updated)
    if study["op"] in QUANTITIES:
        op = study["op"]
        keys = {f"q{i}": k for i,k in enumerate(QUANTITIES[op])}
        require(target in keys, "Select a measured input.")
        original = worksheet_reading(op, data, study.get("outputs"))
        if "value" not in args:
            return original
        key = keys[target]
        updated = {**data,key:args["value"]}
        result = worksheet_reading(op, updated, study.get("outputs"))
        symbol = input_label(op, key, data)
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
