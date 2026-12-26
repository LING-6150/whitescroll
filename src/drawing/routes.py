"""Ordered services sharing stops, with a separate directed lane for each traversal."""
from collections import Counter
from itertools import pairwise, product
from math import hypot

from ..lean import guards
from ..planner import encode, verbatim
from . import graphics
from .figures import array, fields, require


def trips(services):
    for service in services:
        for a,b in pairwise(service["stops"]):
            yield service["color"], a, b


def _services(rows, *, planning):
    palette = graphics.COLORS
    checked = []
    for row in array(rows, 1, len(palette)):
        fields(row, "name color stops")
        name = verbatim(row["name"], 24, optional=True)
        require(not name or name.strip(), "Use a service name or an empty string.")
        color = row["color"]
        require(isinstance(color,str) and (color in palette or planning and color == "auto"),
                "Choose a supported route color.")
        stops = [verbatim(s,32) for s in array(row["stops"], 2, graphics.MAX_EDGES+1)]
        checked.append(dict(name=name, color=color, stops=stops))
    require(sum(len(s["stops"])-1 for s in checked) <= graphics.MAX_EDGES,
            "Too many legs across all services.")
    return checked


def graph(args):
    """Public station names become stable local IDs. Reserve explicit colors first."""
    fields(args, "services layout")
    services = colored(args["services"])
    names = dict.fromkeys(k for row in services for k in row["stops"])
    ids = {k:f"s{i}" for i,k in enumerate(names)}
    for row in services:
        row["stops"] = [ids[k] for k in row["stops"]]
    edges = dict.fromkeys((a,b) for _,a,b in trips(services))
    return dict(nodes=[dict(id=k,label=name) for name,k in ids.items()],
                edges=[dict(source=a,target=b) for a,b in edges], services=services, layout=args["layout"])


def colored(rows):
    """Resolve automatic colors on a copy before checking or rendering a service."""
    services = _services(rows, planning=True)
    taken = {s["color"] for s in services}
    free = (color for color in graphics.COLORS if color not in taken)
    for row in services:
        if row["color"] == "auto":
            row["color"] = next(free)
    return services


def checked(graph, labels, edges):
    """Validate the redundant edge union at the editable graph boundary."""
    rows = _services(graph["services"], planning=False)
    if graph.keys() & {"paths","blocked","legend","circuit","checks"} or any(edges.values()):
        raise graphics.GraphError("Keep service paths separate from flow, circuit and decision metadata.")
    require_cover(rows, labels, edges)
    return rows


def require_cover(rows, labels, edges):
    """Match an independent directed edge list against the union of all traversals."""
    legs = list(trips(rows))

    def key(row):
        return encode(row).decode()
    if not guards.route_cover(list(labels), [s for row in rows for s in row["stops"]],
            [key(pair) for pair in edges], [key((a,b)) for _,a,b in legs],
            [key(leg) for leg in legs], [row["color"] for row in rows]):
        raise graphics.GraphError("Match all stops and directed edges. Use distinct colors and each leg once per service.")


def ranks(nodes, services):
    """Orient paths for placement only. A shared corridor can run either way.

    Fix the first service and consider at most 16 orientations for the rest.
    A layered layout must put both ends of every leg in adjacent columns.
    """
    for directions in product((1,-1), repeat=len(services)-1):
        edges = [dict(source=a,target=b) for s,d in zip(services,(1,*directions))
                 for a,b in pairwise(s["stops"][::d])]
        layers = graphics.layers(nodes, edges)
        if layers:
            index = {k:i for i,row in enumerate(layers) for k in row}
            if all(index[e["target"]] == index[e["source"]]+1 for e in edges):
                return layers
    return None


def links(services, coords, indices):
    """Space lanes along the same normal regardless of their direction of travel."""
    legs = list(trips(services))
    def corridor(a,b):
        return tuple(sorted((indices[a],indices[b])))
    total = Counter(corridor(a,b) for _,a,b in legs)
    used = Counter()
    for color,a,b in legs:
        pair = corridor(a,b)
        n = total[pair]
        lane = used[pair] - (n-1)/2
        used[pair] += 1
        via = []
        if lane:
            ax,ay = coords[a]
            bx,by = coords[b]
            dx,dy = bx-ax,by-ay
            length = hypot(dx,dy)
            # The middle segment runs parallel to the corridor. Keep bends
            # beyond the node border and leave room for arrowheads.
            offset = lane*min(38,100/(n-1))*(1 if indices[a]<indices[b] else -1)
            for t in (.35,.65):
                via.extend([ax+t*dx-offset*dy/length,ay+t*dy+offset*dx/length])
        yield dict(type="link", a=indices[a], b=indices[b], color=graphics.COLORS[color], via=via)
