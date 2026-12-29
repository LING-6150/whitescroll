"""Generated from Flow.lean by python -B -m src.lean write."""
from .intent_rules import flow_aliases, flow_diagram, quoted


def _simple(paths):
    return (bool(paths) and len(set(map(tuple, paths))) == len(paths)
            and all(len(p) >= 2 and len(set(p)) == len(p) for p in paths))


def flow_reading(source, reading):
    paths, blocked = reading["branches"], reading["blocked"]
    return (_simple(paths) and all(quoted(source, s) for p in paths for s in p)
            and all(quoted(source, s) for s in blocked) and len(set(blocked)) == len(blocked)
            and all(len(p) == 3 and quoted(source, p[0]) and quoted(source, p[1])
                    and p[0] != p[1] and p[2] in ("before", "after") for p in reading["placements"]))


def flow_instructions(ids, routes, blocked):
    return (_simple(routes) and "" not in ids and len(set(ids)) == len(ids)
            and {s for path in routes for s in path} == set(ids)
            and len(set(blocked)) == len(blocked) and set(blocked) <= set(ids))


def flow_binding(source, reading, labels, aliases, routes, blocked, witness):
    names = [s for s, _ in labels]
    extras = [s for s, _ in aliases]
    ids = [k for _, k in labels]
    if not (flow_reading(source, reading) and flow_instructions(ids, routes, blocked)
            and len(set(names + extras)) == len(names + extras)
            and all(quoted(source, s) for s in names)):
        return False
    eligible = flow_aliases(source, names, extras)
    if not all([ref, owner] in eligible for ref, owner in aliases):
        return False
    primary, alternate = dict(labels), dict(aliases)

    def key(s):
        return primary.get(alternate.get(s, s), "")

    def same_closed(words):
        actual = [key(s) for s in words]
        return len(set(actual)) == len(actual) and set(actual) == set(blocked)

    paths = [[key(s) for s in path] for path in reading["branches"]]
    if not flow_diagram(ids, routes, paths):
        return False
    if witness is not None and not (all(quoted(source, s) for s in witness) and same_closed(witness)):
        return False
    if (witness is None or reading["blocked"]) and not same_closed(reading["blocked"]):
        return False
    edges = {edge for p in routes for edge in zip(p, p[1:])}
    return all(((key(v), key(n)) if side == "before" else (key(n), key(v))) in edges
               for v, n, side in reading["placements"])
