"""Physical routes, electrical roles and exact currents for one ideal DC supply."""
from typing import NamedTuple

from ..drawing.figures import array, flag, fmt, number, require
from ..lean import guards

COMPONENTS = guards.COMPONENTS
INTERIOR = tuple(v for v in COMPONENTS if v not in ("positive", "negative"))


class State(NamedTuple):
    labels: dict
    types: dict
    prefix: int
    suffix: int

    def symbol(self, key, blocked):
        role = self.types[key]
        if role == "switch":
            return "open" if key in blocked else "closed"
        return role


def load_ids(args):
    """A partly rated circuit may contain more loads than resistance entries."""
    if "components" in args:
        return [k for k,role in args["components"].items() if role in guards.DEVICES]
    return args.get("loads", list(args.get("ohms", {})))


def common_lead(paths):
    """Longest initial segment shared by every branch, in traversal order."""
    shared = []
    for column in zip(*paths):
        if len(set(column)) != 1:
            break
        shared.append(column[0])
    return shared


def _terminal(sign, label):
    """Add polarity only when the visible terminal label does not already carry it."""
    visible = label.strip()
    symbols = ("+", "＋") if sign == "+" else ("−", "-", "－")
    if visible.startswith(symbols) or visible.endswith(symbols):
        return label
    return sign + " " + label


def solve(args, paths, names, blocked):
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
    prefix = 1 if len(paths) == 1 else len(common_lead(paths))
    suffix = 1 if len(paths) == 1 else len(common_lead([p[::-1] for p in paths]))
    branches = [set(p[prefix:-suffix]) for p in paths]
    require(guards.distinct([k for ids in branches for k in ids]),
            "Circuit branches must be independent after splitting.")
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
            require(all(types[k] in ("junction", "positive", "negative")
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
        require(not guards.disjoint(list(ids), loads), "Each branch needs a load. Short circuits are unsupported.")
    active = [ids for ids in branches if guards.disjoint(list(ids | leads), blocked)]
    connected = leads.union(*active) if active else set()
    known = volts and connected.intersection(loads) <= resistance.keys()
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
    return State(labels, types, prefix, suffix)


def for_graph(graph):
    return solve(graph["circuit"], graph["paths"], {n["id"]: n["label"] for n in graph["nodes"]},
                 graph.get("blocked", []))
