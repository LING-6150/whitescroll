"""Physical routes, electrical roles and exact currents for one ideal DC supply."""
from typing import NamedTuple

from ..drawing.figures import InvalidFigure, array, fields, flag, fmt, number, require
from ..lean import guards
from ..planner import verbatim

COMPONENTS = guards.COMPONENTS
INTERIOR = tuple(v for v in COMPONENTS if v not in ("positive", "negative"))


def symbol(role, is_blocked):
    if role == "switch":
        return "open" if is_blocked else "closed"
    return role


class State(NamedTuple):
    labels: dict
    types: dict
    prefix: int
    suffix: int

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
        return State(labels, types, prefix, suffix)
    current = {}
    if active and known:
        series = sum(resistance.get(k, 0) for k in leads)
        totals = [sum(resistance.get(k,0) for k in ids) for ids in active]
        parallel = 1 / sum(1 / r for r in totals)
        total = volts / (series + parallel)
        current.update({k: total for k in leads})
        for ids, r in zip(active, totals):
            current.update({k: total*parallel/r for k in ids})
    for k in loads:
        if not active or k not in leads and not any(k in ids for ids in active):
            labels[k] += " · 0 A"
        elif k in current:
            labels[k] += " · "+fmt(current[k])+" A"
        if k in resistance and not compact:
            labels[k] += f" · {args['ohms'][k]} Ω"
    return State(labels, types, prefix, suffix)


def for_graph(graph, *, compact=False):
    return solve(graph["circuit"], graph["paths"], {n["id"]: n["label"] for n in graph["nodes"]},
                 graph.get("blocked", []), compact=compact)
