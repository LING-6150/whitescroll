"""Physical routes, electrical roles and exact currents for one ideal DC supply."""
from typing import NamedTuple

from ..drawing.figures import array, flag, fmt, number, require

COMPONENTS = ("lamp", "resistor", "switch", "junction", "wire", "positive", "negative")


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
        return [k for k,role in args["components"].items() if role in ("lamp", "resistor")]
    return args.get("loads", list(args.get("ohms", {})))


def solve(args, paths, names, blocked):
    """Only independent series branches across one ideal source have a known current here."""
    labels = names.copy()
    if "parallel" in args:
        require(flag(args["parallel"]) == (len(paths) > 1),
                "Series needs one route through all components. Parallel needs multiple complete routes.")
    positive, negative = paths[0][0], paths[0][-1]
    require(all(len(set(p)) == len(p) for p in paths),
            "Circuit routes cannot repeat components. Use two distinct supply terminal IDs. Start each "
            "route at positive and stop at negative. Reuse junction IDs across routes only.")
    require(all(p[0] == positive and p[-1] == negative for p in paths),
            "All routes must share the same positive and negative terminals.")
    parts = set().union(*(set(p[1:-1]) for p in paths))
    require(positive != negative and not {positive,negative}.intersection(blocked),
            "The two terminals must be distinct and available.")
    # Factor out common leads and switches. Recombining the branches a second
    # time would require a general circuit solver, which is outside this adapter.
    def common_length(rows):
        for i, column in enumerate(zip(*rows)):
            if len(set(column)) != 1:
                return i
        return min(map(len,rows))
    prefix = 1 if len(paths) == 1 else common_length(paths)
    suffix = 1 if len(paths) == 1 else common_length([p[::-1] for p in paths])
    branches = [set(p[prefix:-suffix]) for p in paths]
    require(sum(map(len, branches)) == len(set().union(*branches)),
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
        require(types[positive] == "positive" and types[negative] == "negative"
                and all(types[k] not in ("positive", "negative") for k in parts),
                "Only the first and last IDs can be supply terminals, in polarity order.")
        require(all(types[k] == "switch" for k in blocked), "Only open switches may be blocked.")
        if len(paths) > 1:
            require(all(types[k] in ("junction", "positive", "negative")
                        for k in (paths[0][prefix-1], paths[0][-suffix])),
                    "Use a junction or terminal where branches split or meet.")
    inferred = load_ids(args)
    loads = array(args.get("loads", inferred), 1, 10)
    require(all(isinstance(k, str) and k in parts for k in loads) and len(set(loads)) == len(loads),
            "Supply distinct load IDs on the branches.")
    require(not types or set(loads) == set(inferred), "Loads must match all lamps and resistors.")
    volts = number(args["volts"]) if "volts" in args else None
    require(volts is None or volts > 0, "Supply a positive source voltage.")
    labels[positive] = "+ "+labels[positive]
    labels[negative] = "− "+labels[negative]
    require(resistance.keys() <= set(loads), "Declare each resistance as a load.")
    for ids in branches:
        require(ids.intersection(loads), "Each branch needs a load. Short circuits are unsupported.")
    active = [ids for ids in branches if not (ids | leads).intersection(blocked)]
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
