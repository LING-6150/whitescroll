"""Physical routes, electrical roles and exact currents for one ideal DC supply."""
from fractions import Fraction
from typing import NamedTuple

from ..drawing.figures import InvalidFigure, array, fields, flag, fmt, number, require
from ..lean import guards, runtime as rules
from ..planner import verbatim

COMPONENTS = guards.COMPONENTS
BRANCH_READINGS = ("current", "resistance", "compare")
INTERIOR = tuple(v for v in COMPONENTS if v not in ("positive", "negative"))


def symbol(role, is_blocked):
    if role == "switch":
        return "open" if is_blocked else "closed"
    return role


class Parallel(NamedTuple):
    ids: tuple[str, ...]
    voltage: Fraction | None
    resistance: dict[str, Fraction]
    current: dict[str, Fraction]


class State(NamedTuple):
    labels: dict
    types: dict
    prefix: int
    suffix: int
    parallel: Parallel | None = None
    lamps: dict[str, bool] | None = None

    def color(self, key, default):
        if self.lamps and key in self.lamps:
            return "green" if self.lamps[key] else "red"
        return default

    def symbol(self, key, blocked):
        return symbol(self.types[key], key in blocked)


def load_ids(args):
    """A partly rated circuit may contain more loads than resistance entries."""
    if "components" in args:
        return [k for k,role in args["components"].items() if role in guards.DEVICES]
    return args.get("loads", list(args.get("ohms", {})))


def conducting(paths, blocked):
    """A complete supply-to-return path must clear every switch, including common leads."""
    return [guards.disjoint(path, blocked) for path in paths]


def switch_snapshot(args, target, opened):
    """Create a temporary state. The old graph must already have passed solve."""
    switches = [k for k, role in args["components"].items() if role == "switch"]
    before = args["blocked"]
    requested = [target] if flag(opened) else []
    after = [k for k in before if k != target] + requested
    require(guards.switch_change(switches, [target], before, after, requested),
            "Change only the selected switch.")
    # The original caption may itself state the old position. A temporary
    # branch uses the stable ID instead of trying to edit natural language.
    return dict(args, blocked=after, labels={**args["labels"], target: target})


def switch_reading(args, target, zh):
    paths = args["routes"]
    states = conducting(paths, args["blocked"])
    connected = {k for path, live in zip(paths, states, strict=True) if live for k in path}
    devices = load_ids(args)
    position = ("Open", "断开") if target in args["blocked"] else ("Closed", "闭合")
    rows = [f"{target} · {position[int(zh)]}"]
    for active, label in [(True, ("On complete paths", "通路上的负载")),
                          (False, ("Disconnected", "未接通的负载"))]:
        names = [args["labels"][k] for k in devices if (k in connected) == active]
        if names:
            rows.append(label[int(zh)] + " · " + ("、" if zh else ", ").join(names))
    total = sum(states)
    rows.append(("接通的路径" if zh else "Complete paths") + f" = {total} / {len(paths)}")
    return rows, total


def common_lead(paths):
    """Longest initial segment shared by every branch, in traversal order."""
    shared = []
    for column in zip(*paths):
        if len(set(column)) != 1:
            break
        shared.append(column[0])
    return shared


def lead_lengths(paths):
    if len(paths) == 1:
        return 1, 1
    return len(common_lead(paths)), len(common_lead([p[::-1] for p in paths]))


def junctions(args):
    """Identify the two common contacts by topology, never by their labels."""
    paths = args["routes"]
    if len(paths) < 2:
        return {}
    prefix, suffix = lead_lengths(paths)
    cuts = {"split": paths[0][prefix-1], "merge": paths[0][-suffix]}
    return {side: key for side, key in cuts.items() if args["components"].get(key) == "junction"}


def junction_tags(taken):
    """Neutral identifiers in traversal order, skipping existing names and IDs."""
    from itertools import count
    for i in count(1):
        if f"j{i}" not in taken and f"J{i}" not in taken:
            yield f"J{i}"


def factored(args):
    return isinstance(args, dict) and bool(args.keys() & {"feed", "branches", "tail"})


class RepeatedComponent(InvalidFigure):
    """Strict expansion found the same identifier at two tree locations."""


def _repeated(key, first, second):
    return RepeatedComponent(f"Circuit branches must be independent after splitting. "
                         f"ID {key!r} appears at {first} and {second}. Declare common leads once.")


def _contact(role):
    return guards.selection(["positive", "negative", "junction"], [role])


def expand(args):
    """Lower an ordered component tree to the original physical route contract."""
    from ..drawing.graphics import MAX_NODES
    fields(args, "feed branches tail", "volts")
    labels, roles, blocked, ohms, locations = {}, {}, [], {}, {}

    def segment(items, path):
        result = []
        for i, item in enumerate(array(items, 1, MAX_NODES)):
            where = f"{path}[{i}]"
            fields(item, "id role label", "open ohms")
            key = verbatim(item["id"], 32)
            role = item["role"]
            require(role in COMPONENTS, f"Invalid electrical role at {where}.")
            require(len(labels) < MAX_NODES, f"Use at most {MAX_NODES} components including terminals.")
            if key in locations:
                raise _repeated(key, locations[key], where)
            locations[key] = where
            labels[key] = verbatim(item["label"], 48)
            roles[key] = role
            require(("open" in item) == (role == "switch"),
                    f"Only switches require an explicit open boolean at {where}.")
            if role == "switch" and flag(item["open"]):
                blocked.append(key)
            if "ohms" in item:
                require(role in guards.DEVICES, f"Only loads have resistance at {where}.")
                ohms[key] = item["ohms"]
            result.append(key)
        return result

    feed = segment(args["feed"], "feed")
    rows = [segment(row, f"branches[{i}]") for i, row in enumerate(array(args["branches"], 1, MAX_NODES))]
    tail = segment(args["tail"], "tail")
    # A parallel cut is explicit in the tree. A two-terminal part on the
    # common lead needs a separate contact at that cut. Materialize only
    # the connection node, never a switch, device, state or rating.
    if len(rows) > 1:
        tags = junction_tags(set(labels) | set(labels.values()))
        for lead, at in ((feed, -1), (tail, 0)):
            if _contact(roles[lead[at]]):
                continue
            require(len(labels) < MAX_NODES, "The common leads need space for a junction.")
            tag = next(tags)
            key = tag.lower()
            labels[key], roles[key] = tag, "junction"
            lead.insert(len(lead) if at == -1 else 0, key)
    # Check the supplied boundaries before expansion can hide a misplaced
    # common load in the single-route case.
    for row in rows:
        require(guards.loaded_branch(row, [k for k in row if roles[k] in guards.DEVICES]),
                "Each branch needs a load. Short circuits are unsupported.")
    return dict(labels=labels, components=roles, blocked=blocked,
                routes=[feed + row + tail for row in rows], parallel=len(rows) > 1,
                **({"ohms":ohms} if ohms else {}), **({"volts":args["volts"]} if "volts" in args else {}))


def _terminal(sign, label):
    """Add polarity only when the visible terminal label does not already carry it."""
    visible = label.strip()
    symbols = ("+", "＋") if sign == "+" else ("−", "-", "－")
    if visible.startswith(symbols) or visible.endswith(symbols):
        return label
    return sign + " " + label


def parallel_currents(voltage, resistances):
    """One current per conducting branch at a shared voltage, in route order."""
    # Callers validate the positive ratings and determine the active paths.
    # Science.Physics.parallel_conductance checks the sum without rounding.
    currents = []
    total = conductance = Fraction(0)
    add = rules.ARITHMETIC["add"]
    for resistance in resistances:
        inverse = Fraction(1) / resistance
        current = rules.product(voltage, inverse)
        conductance = add(conductance, inverse)
        total = add(total, current)
        currents.append(current)
    require(rules.direction(total, rules.product(voltage, conductance)) == 0,
            "Branch currents do not match the common voltage and conductance.")
    return currents, total


def solve(args, paths, names, blocked, *, compact=False):
    """Only independent series branches across one ideal source have a known current here."""
    labels = names.copy()
    if "parallel" in args:
        require(flag(args["parallel"]) == (len(paths) > 1),
                "Series needs one route through all components. Parallel needs multiple complete routes.")
    require(all(guards.distinct(p) for p in paths),
            "Circuit routes cannot repeat components. Use two distinct supply terminal IDs. Start each "
            "route at positive and stop at negative. Reuse junction IDs across routes only.")
    pair = guards.endpoint_pair(paths)
    require(pair is not None, "All routes must share the same positive and negative terminals.")
    positive, negative = pair
    parts = set().union(*(set(p[1:-1]) for p in paths))
    require(guards.disjoint([positive,negative], blocked),
            "The two terminals must be distinct and available.")
    # Factor out common leads and switches. Recombining the branches a second
    # time would require a general circuit solver, which is outside this adapter.
    prefix, suffix = lead_lengths(paths)
    interiors = [p[prefix:-suffix] for p in paths]
    flat = [key for row in interiors for key in row]
    if not guards.circuit_partition(list(names), paths[0][:prefix], flat, paths[0][-suffix:]):
        positions = {}
        for i, row in enumerate(interiors):
            for j, key in enumerate(row, prefix):
                here = f"routes[{i}][{j}]"
                if key in positions:
                    raise _repeated(key, positions[key], here)
                positions[key] = here
        raise InvalidFigure("Circuit branches must be independent after splitting. Check common leads and coverage.")
    branches = [set(row) for row in interiors]
    leads = parts - set().union(*branches)
    resistance = args.get("ohms", {})
    require(isinstance(resistance, dict) and resistance.keys() <= set(parts),
            "Resistance must reference a component.")
    resistance = {k: number(v) for k, v in resistance.items()}
    require(all(v > 0 for v in resistance.values()), "Resistances must be positive.")
    types = {}
    if "components" in args:
        specified = args["components"]
        require(isinstance(specified, dict) and parts <= specified.keys() <= labels.keys()
                and all(v in COMPONENTS for v in specified.values()),
                "Give every interior component a type and use only declared IDs.")
        types = {positive:"positive", negative:"negative", **specified}
        def ids_for(role):
            return [k for k, v in types.items() if v == role]
        require(guards.polarity([positive], [negative], ids_for("positive"), ids_for("negative")),
                "Only the first and last IDs can be supply terminals, in polarity order.")
        require(guards.selection(ids_for("switch"), blocked), "Only open switches may be blocked.")
        if len(paths) > 1:
            require(all(_contact(types[k])
                        for k in (paths[0][prefix-1], paths[0][-suffix])),
                    "Use a junction or terminal where branches split or meet.")
    inferred = load_ids(args)
    loads = array(args.get("loads", inferred), 1, 10)
    require(all(isinstance(k, str) for k in loads) and guards.selection(list(parts), loads),
            "Supply distinct load IDs on the branches.")
    require(guards.loads(inferred, loads, list(resistance)),
            "Loads must match all lamps and resistors. Declare each resistance as a load.")
    volts = number(args["volts"]) if "volts" in args else None
    require(volts is None or volts > 0, "Supply a positive source voltage.")
    labels[positive] = _terminal("+", labels[positive])
    labels[negative] = _terminal("−", labels[negative])
    for ids in branches:
        require(guards.loaded_branch(list(ids), loads), "Each branch needs a load. Short circuits are unsupported.")
    active = [ids for ids, live in zip(branches, conducting(paths, blocked), strict=True) if live]
    connected = leads.union(*active) if active else set()
    # Use the complete path, including any switches on shared leads. Preserve
    # the source name and keep the derived state out of the saved operands.
    lamps = {}
    for key in loads:
        if types.get(key) == "lamp":
            on = any(guards.powered_on_path(path, blocked, [key]) for path in paths)
            require(on == (key in connected), "Lamp state and branch connectivity disagree.")
            lamps[key] = on
            labels[key] += " · ON" if on else " · OFF"
    known = volts is not None and connected.intersection(loads) <= resistance.keys()
    rated_series = known and len(active) == len(paths) == 1
    # Use the validated input numbers for ratings, even with no current.
    # Only calculated readings use the rounded display format. Compact
    # lesson rows retain their existing space for parallel branch currents.
    if volts is not None and (not compact or rated_series):
        labels[positive] += f" · {args['volts']} V"
    if rated_series:
        from .science import series_readings
        measured = series_readings(dict(args, routes=paths, blocked=blocked))
        require(measured is not None, "The series readings require one complete rated path.")
        _, current, drops = measured
        for key, drop in drops.items():
            labels[key] += f" · {fmt(current)} A · {args['ohms'][key]} Ω · {fmt(drop)} V"
        return State(labels, types, prefix, suffix, lamps=lamps)
    # Each path spans the same two junctions. With a series load the
    # supply rating alone cannot determine the potential between them.
    voltage = None if leads.intersection(loads) else volts
    current = {}
    supply = None if active else Fraction(0)
    if active and known:
        series = sum(resistance.get(k, 0) for k in leads)
        totals = [sum(resistance.get(k,0) for k in ids) for ids in active]
        parallel = 1 / sum(1 / r for r in totals)
        total = volts / (series + parallel)
        voltage = rules.product(total, parallel)
        current.update({k: total for k in leads})
        currents, supply = parallel_currents(voltage, totals)
        for ids, branch_current in zip(active, currents, strict=True):
            current.update({k: branch_current for k in ids})
        require(rules.direction(total, supply) == 0, "Branch currents do not match the source current.")
    # Typed schematics retain operands separately from projected readings.
    # Put the total at the return terminal, leaving room for the source
    # voltage on the positive terminal, including in compact lesson rows.
    if types and len(paths) > 1 and supply is not None:
        reading = fmt(supply)
        relation = "=" if Fraction(reading) == supply else "≈"
        labels[negative] += f" · ΣI {relation} {reading} A"
    readings = None
    devices = tuple(k for k in flat if k in loads)
    if types and guards.parallel_resistors([row[0] for row in interiors],
                                           [types[k] for k in devices], blocked):
        ratings = {k: resistance[k] for k in devices if k in resistance}
        # A missing rating on a sibling does not hide a known branch
        # current at a known voltage.
        if voltage is not None and not known:
            current.update({k: rules.product(voltage, 1 / r) for k, r in ratings.items()})
        readings = Parallel(devices, voltage, ratings, {k: current[k] for k in devices if k in current})
    for k in loads:
        if not active or k not in leads and not any(k in ids for ids in active):
            labels[k] += " · 0 A"
        elif k in current:
            reading = fmt(current[k])
            separator = "≈" if types and Fraction(reading) != current[k] else "·"
            labels[k] += f" {separator} {reading} A"
        if k in resistance and not compact:
            labels[k] += f" · {args['ohms'][k]} Ω"
    return State(labels, types, prefix, suffix, readings, lamps)


def parallel_readings(args):
    if "components" not in args:
        return None
    return solve(args, args["routes"], args["labels"], args.get("blocked", []), compact=True).parallel


def branch_context(study, target):
    """A projection of one completed study. Captions identify components only."""
    if study["op"] != "circuit":
        return None
    args = study["args"]
    branches = parallel_readings(args)
    if not branches or target not in branches.ids:
        return None
    rows = {}
    for key in branches.ids:
        row = rows[key] = dict(label=args["labels"][key])
        if key in branches.resistance:
            row["ohms"] = args["ohms"][key]
        if key in branches.current:
            row["amperes"] = str(branches.current[key])
    return dict(selected=target, parallel=rows,
                sharedVolts=str(branches.voltage) if branches.voltage is not None else None)


def branch_reading(args, target, action, peer, zh):
    """Answer one named reading or compare ordered currents at the same voltage."""
    branches = parallel_readings(args)
    require(branches and target in branches.ids, "Select a resistor on a conducting parallel branch.")
    other = [k for k in branches.ids if k != target]
    require(peer is None or action == "compare" and guards.selection(other, [peer]),
            "Choose a different resistor in this parallel group for comparison.")
    names = args["labels"]
    label = names[target]
    if action == "compare" and peer is None:
        if not guards.one_target(other):
            choices = " / ".join(names[k] for k in other)
            return dict(steps=[label], missingInputs=True,
                        answer=(f"要把 {label} 与哪条支路比较（{choices}）？" if zh else
                                f"Which branch should I compare with {label} ({choices})?"))
        peer = other[0]

    r, current, voltage = branches.resistance, branches.current, branches.voltage
    for key in ([target, peer] if peer else [target]):
        if key not in r:
            return dict(steps=[names[key]], missingInputs=True,
                        answer=(f"{names[key]} 的电阻是多少？" if zh else
                                f"What is the resistance of {names[key]}?"))
    if action == "resistance":
        return dict(steps=[label], answer=f"{label} · R = {args['ohms'][target]} Ω")
    if action == "current":
        if voltage is None:
            return dict(steps=[label], missingInputs=True,
                        answer=(f"{label} 两端的电压是多少？" if zh else f"What voltage is across {label}?"))
        return dict(steps=["I = V/R"], answer=f"{label} · I = {fmt(voltage)} V / "
                    f"{args['ohms'][target]} Ω ≈ {fmt(current[target])} A")

    # U cancels in the ratio, including when a common series resistance
    # prevents us from computing either absolute current.
    factor = rules.product(r[peer], 1 / r[target])
    inverse = rules.product(r[target], 1 / r[peer])
    a = f"{label} ({args['ohms'][target]} Ω)"
    b = f"{names[peer]} ({args['ohms'][peer]} Ω)"
    common = f"{fmt(voltage)} V" if voltage is not None else ("相同电压" if zh else "the same voltage")
    values = ""
    if voltage is not None:
        require(rules.product(current[peer], factor) == current[target], "Inconsistent branch readings.")
        separator = " 和 " if zh else " versus "
        values = f" ({fmt(current[target])} A{separator}{fmt(current[peer])} A)"
    if rules.direction(r[peer], r[target]) == 0:
        first = f"{a} 和 {b} 的电阻相同，" if zh else f"{a} and {b} have equal resistance,"
        last = (f"在{common}下由 I = V/R 得到相同的电流{values}。" if zh else
                f"so at {common}, I = V/R gives equal currents{values}.")
    else:
        first = (f"在共同的{common}下，{a} 的电阻是 {b} 的 {inverse} 倍，" if zh else
                 f"With {common} across both branches, {a} has {inverse}× the resistance of {b},")
        last = (f"由 I = V/R 可知电流是其 {factor} 倍{values}。" if zh else
                f"so I = V/R gives it {factor}× the current{values}.")
    steps = ["I = V/R", f"{args['ohms'][peer]} Ω / {args['ohms'][target]} Ω = {factor}"]
    return dict(steps=steps, answer=first + ("" if zh else " ") + last)


def for_graph(graph, *, compact=False):
    return solve(graph["circuit"], graph["paths"], {n["id"]: n["label"] for n in graph["nodes"]},
                 graph.get("blocked", []), compact=compact)
