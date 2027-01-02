"""Bounded graph data shared by the local renderer, the board and MCP clients."""
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from fractions import Fraction
from html import escape
from itertools import chain, permutations
from typing import NamedTuple
import math
import re
import unicodedata

from ..subjects import circuits, geometry
from ..engine.operation_spec import MARK_REQUEST
from ..lean import guards, runtime as rules
from ..planner import encode, obj, verbatim
from .relationships import review
from . import GraphError, routes

COLORS = {"blue": "#246cba", "green": "#087563", "orange": "#c46214",
          "red": "#bd443a", "purple": "#8051b3"}
CHARTS = ("bar", "line", "scatter")
LAYOUTS = ("horizontal", "vertical", "circular")
MAX_POINTS, MAX_CATEGORIES, MAX_NODES, MAX_EDGES = 96, rules.MAX_CATEGORIES, rules.MAX_NODES, 24
LIMIT = 10**12
NUMBER = {"type": "number", "minimum": -LIMIT, "maximum": LIMIT}


def _text(n):
    return {"type": "string", "minLength": 1, "maxLength": n}


def _array(item, low, high):
    return {"type": "array", "items": item, "minItems": low, "maxItems": high}


def _graph(required, **fields):
    return {**obj(title=_text(110), color={"type": "string", "enum": list(COLORS)}, **fields),
            "required": required}


POINT = {"type": "array", "minItems": 2, "maxItems": 2,
         "prefixItems": [{"oneOf": [NUMBER, _text(32)]}, NUMBER]}
NO_CHANGE = {"kind":"none", "unit":""}
CHANGE = {**obj(kind={"type":"string","enum":["none","rise","fall","percent"]},unit={**_text(12),"minLength":0}),
          "description":"Without a requested comparison use kind none and unit empty. "
                        "Use percent for percent change from the first to last reading with unit empty. "
                        "Use rise or fall for the largest adjacent increase or decrease. "
                        "Copy a requested unit literally or use an empty string. No answer or computed value."}


SCALES = {**_array(obj(axis={"type":"string","enum":["x","y"]},
                        lower=NUMBER,upper=NUMBER,step=NUMBER),0,2),
          "description":"Only explicitly requested numeric axis bounds and tick spacing. "
                        "At most ten intervals. Use [] for automatic scales."}


def work_schema(*, sample=False, reading=False, detailed=False):
    from ..subjects import samples
    unit = {**_text(12),"minLength":0}
    schema = obj(queries=_array({"type":"string","enum":list(rules.SAMPLE_QUERIES if sample else samples.QUERIES)},
                              0 if reading else 1,samples.MAX_QUERIES),
               xUnit={"type":"string","enum":[""]} if sample else
                   {**unit,"description":"Horizontal scale for interval calculations, otherwise empty."},
               yUnit={**unit,"description":"Unit of the original vertical observations, before any calculations."},
               language={"type":"string","enum":["en","zh"]})
    if not reading or detailed:
        schema["properties"]["resultsOnly"] = {"type":"boolean","description":
            "True only if the user explicitly requests results without working."}
        if detailed:
            schema["required"] = [*schema["required"],"resultsOnly"]
    return schema


CHART = _graph(["points"], type={"type": "string", "enum": list(CHARTS)},
               points=_array(POINT, 1, MAX_POINTS), xLabel=_text(48), yLabel=_text(48),
               showValues={"type": "boolean"}, change=CHANGE, work=work_schema(), scales=SCALES)
CHECKS = {
    "split": "Use two different destinations from the same node.",
    "merge": "Use two different sources leading to the same node.",
    "parallel": "Show two branches from one node meeting again at a different node.",
    "return": "Connect the return path to the original node.",
    "choice": "Give every exit at one decision a distinct, nonempty condition label.",
    "retry": "Give every exit at the retry decision a distinct condition label. Include a return and an escape.",
    "blockage": "Identify the blocked nodes by ID. Arrows require an open route from inlet to outlet.",
    "ordered": "Number each leg from 1 in sequence. Each leg must start where the previous one ended.",
}
EDGE = {**obj(source=_text(32), target=_text(32), label=_text(24)), "required": ["source", "target"],
        "description": "Each directed pair is unique. A self-loop needs a label naming the event that keeps the state."}
RATING = {"type": "number", "exclusiveMinimum": 0, "maximum": 1000000}
RATINGS = {"type": "object", "propertyNames": _text(32), "maxProperties": MAX_NODES,
           "additionalProperties": RATING}
CIRCUIT = {**obj(components={**RATINGS, "minProperties": 1,
                            "additionalProperties": {"enum": list(circuits.COMPONENTS)},
                            "description": "Map each circuit ID to its electrical role."},
                 ohms=RATINGS, volts=RATING), "required": ["components"]}


def service_schema(colors):
    return _array(obj(name={**_text(24),"minLength":0}, color={"type":"string","enum":list(colors)},
                      stops=_array(_text(32),2,MAX_EDGES+1)),1,len(COLORS))


BOUNDARIES = ["none", "sources", "sinks"]
NODE_MARK = {"description":MARK_REQUEST, "anyOf":[
    {"type":"string", "enum":BOUNDARIES},
    obj(kind={"type":"string","enum":["outgoing","incoming","neighbors"]}, node=_text(32)),
    obj(kind={"type":"string","enum":["via"]}, stops={**_array(_text(32),3,MAX_NODES),"uniqueItems":True}),
    obj(kind={"type":"string","enum":["shortest"]}, source=_text(32), target=_text(32))]}
DIRECTED = {"type":"boolean", "description":"False for simple undirected links without arrowheads. Defaults to true."}
NETWORK = _graph(["nodes", "edges"], layout={"type": "string", "enum": list(LAYOUTS)}, directed=DIRECTED,
                 nodeMark=NODE_MARK,
                 services=service_schema(COLORS),
                 legend={"type": "boolean"}, circuit=CIRCUIT,
                 nodes=_array(obj(id=_text(32), label=_text(48)), 1, MAX_NODES),
                 edges=_array(EDGE, 0, MAX_EDGES),
                 blocked={**_array(_text(32), 1, MAX_NODES), "uniqueItems": True},
                 checks={**_array({"type": "string", "enum": list(CHECKS)}, 1, len(CHECKS)), "uniqueItems": True},
                 paths=_array(_array(_text(32), 2, MAX_EDGES+1), 1, MAX_EDGES))
GRAPH = {"oneOf": [CHART, NETWORK]}
INPUT = {**obj(graph=GRAPH, instruction=_text(600)), "required": [], "minProperties": 1}


def _label(value, limit):
    value = verbatim(value, limit)
    if any(not c.isprintable() and c not in "\t\r\n" and unicodedata.category(c) != "Zs" for c in value):
        raise ValueError("Use printable text for graph labels.")
    return value


def _number(value):
    if type(value) not in (int, float) or not -LIMIT <= value <= LIMIT:
        raise ValueError("Use finite numbers between −10¹² and 10¹².")
    return value


def _choice(graph, key, options, default):
    value = graph.get(key, default)
    if value not in options:
        raise ValueError(f"Unknown {key}. Choose " + ", ".join(options) + ".")
    return value


def chart_points(reading):
    """Convert a strict, independently supplied chart reading to ordered pairs."""
    return [[p["x"], p["y"]] for p in reading["points"]]


def axis_ticks(scales, domains):
    """Bind each explicit equally spaced scale to all points on that axis."""
    if not isinstance(scales,list) or len(scales)>2:
        raise GraphError("Give at most one scale for each numeric axis.")
    ticks = {}
    for scale in scales:
        if not isinstance(scale,dict) or scale.keys()!={"axis","lower","upper","step"}:
            raise GraphError("Give an axis, lower limit, upper limit and tick step.")
        axis = scale["axis"]
        if not isinstance(axis,str) or axis not in domains or axis in ticks:
            raise GraphError("Only numeric axes can have a scale, once per axis.")
        lo,hi,step = (Fraction(str(_number(scale[k]))) for k in ("lower","upper","step"))
        if step<=0 or hi<=lo:
            raise GraphError("The ticks must increase across the axis.")
        count = rules.ARITHMETIC["divide"](rules.ARITHMETIC["subtract"](hi,lo),step)
        if count not in rules.AXIS_COUNTS:
            raise GraphError("Use one to ten equal tick intervals between the stated bounds.")
        if any(not lo <= Fraction(str(value)) <= hi for value in domains[axis]):
            raise GraphError("The selected axis would clip a plotted value or baseline.")
        ticks[axis] = [rules.affine(lo,step,Fraction(i)) for i in range(int(count)+1)]
    return ticks


def _limits(graph):
    xs,ys = zip(*graph["points"])
    zero = graph["type"]=="bar" or any(q in ("area","distance") for q in
                                         graph.get("work",{}).get("queries",()))
    domains = {"y":[*ys,0] if zero else ys}
    if graph["type"]!="bar" and not isinstance(xs[0],str):
        domains["x"] = xs
    return domains


def _chart(graph, draft):
    points = graph["points"]
    if not isinstance(points, list) or not 1 <= len(points) <= MAX_POINTS:
        raise ValueError(f"Supply 1–{MAX_POINTS} points.")
    pairs = []
    for pair in points:
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("Each point needs an x and a y value.")
        x, y = pair
        pairs.append([_label(x, 32) if isinstance(x, str) else _number(x), _number(y)])
    category = isinstance(pairs[0][0], str)
    if any(isinstance(x, str) != category for x, _ in pairs):
        raise ValueError("Use either numbers or category names for all x values.")
    kind = _choice(graph, "type", CHARTS, "bar" if category else "line" if len(pairs) > 1 else "scatter")
    if kind == "line" and len(pairs) < 2 and not draft:
        raise ValueError("A line needs at least two points.")
    if kind == "scatter" and category:
        raise ValueError("A scatter plot needs numeric x values.")
    if category or kind == "bar":
        if len(pairs) > MAX_CATEGORIES or len({x for x, _ in pairs}) != len(pairs):
            raise ValueError(f"Use up to {MAX_CATEGORIES} distinct categories or bars.")
    show = graph.get("showValues", kind == "bar")
    if type(show) is not bool:
        raise ValueError("showValues must be a boolean.")
    labels = {k: _label(graph[k], 48) for k in ("xLabel", "yLabel") if k in graph}
    if "change" in graph:
        query = graph["change"]
        if (not isinstance(query,dict) or query.keys() != NO_CHANGE.keys()
                or query["kind"] not in CHANGE["properties"]["kind"]["enum"]):
            raise GraphError("Specify the chart comparison and its unit.")
        if query != NO_CHANGE:
            if (query["kind"] == "none" or kind == "scatter" or len(pairs) > MAX_CATEGORIES
                    or not draft and len(pairs) < 2):
                raise GraphError("Compare 2–12 ordered readings on a bar or line chart.")
            unit = query["unit"]
            if query["kind"] == "percent" and unit != "":
                raise GraphError("Use an empty unit for the percentage change.")
            labels["change"] = dict(kind=query["kind"], unit="" if unit == "" else _label(unit,12))
    result = dict(type=kind, points=pairs, showValues=show, **labels)
    if "work" in graph:
        from ..subjects import samples
        result["work"] = graph["work"]
        samples.chart(result)
        for axis in ("x", "y"):
            caption = labels.get(axis + "Label", "")
            unit = graph["work"][axis + "Unit"]
            # Explicit axis symbols carry a measurement scale. Never append a
            # different scale to a symbol, or treat a substring as a unit.
            symbol = _axis_symbol(caption)
            if (samples.checks_axis(graph["work"], axis)
                    and (symbol in rules.WORKSHEET_SCALES or symbol in rules.MEASURE_SPELLINGS)
                    and not guards.work_unit("measure", symbol, unit)):
                raise GraphError("Use the original axis measurement unit for calculations.")
    if "scales" in graph:
        axis_ticks(graph["scales"],_limits(result))
        result["scales"] = graph["scales"]
    return result


def layers(nodes, edges):
    """Group a DAG by longest path. Keep input order within each rank."""
    pending = {node["id"]: set() for node in nodes}
    for edge in edges:
        pending[edge["target"]].add(edge["source"])
    ranks = []
    while pending:
        rank = [key for key, sources in pending.items() if not sources]
        if not rank:
            return None
        ranks.append(rank)
        for key in rank:
            del pending[key]
        for sources in pending.values():
            sources.difference_update(rank)
    return ranks


def _route_edges(paths):
    """Expand complete physical routes once. Keep the original walks for edit validation."""
    if not isinstance(paths, list) or not 1 <= len(paths) <= MAX_EDGES:
        raise GraphError("Supply 1–24 complete routes.")
    edges = {}
    rows = []
    for path in paths:
        if not isinstance(path, list) or not 2 <= len(path) <= MAX_NODES:
            raise GraphError("Supply 2–12 node IDs for each route.")
        ids = [_label(node, 32) for node in path]
        if not guards.distinct(ids):
            raise GraphError("Use explicit edges for routes that revisit a node.")
        rows.append(ids)
        for pair in zip(ids, ids[1:]):
            edges[pair] = dict(source=pair[0], target=pair[1])
    if not guards.endpoint_pair(rows):
        raise GraphError("Use directed links for separate destinations. Rejoining routes need shared endpoints.")
    return list(edges.values())


def model_graph(value):
    """Normalize the model's typed intent without consulting the request text."""
    if not isinstance(value, dict):
        raise GraphError("The model did not return graph data.")
    graph = value.copy()
    if "nodes" in graph:
        if "paths" in graph and "edges" not in graph:
            graph["edges"] = _route_edges(graph["paths"])
            nodes = graph["nodes"]
            if not isinstance(nodes, list) or not all(isinstance(n, dict) and isinstance(n.get("id"), str)
                                                       for n in nodes):
                raise GraphError("Each route component needs a node ID.")
            if not guards.covered(graph["paths"], [n["id"] for n in nodes]) or not layers(nodes, graph["edges"]):
                raise GraphError("Routes must cover the declared nodes and form an acyclic network.")
        if not graph.get("edges"):
            raise GraphError("The model supplied no connections.")
        # Require an explicit decision, including an empty list for an open network.
        if not isinstance(graph.get("checks"), list) or not isinstance(graph.get("blocked"), list):
            raise GraphError("The model must declare network checks and blocked node IDs.")
        for key in ("checks", "blocked"):
            if not graph[key]:
                del graph[key]
    return render(graph)


def check_simple_edges(pairs, constraints):
    """Encode both orientations of each pair for the shared Lean guard."""
    forward, reverse = [], []
    for a,b in pairs:
        forward.append(encode([a,b]).decode())
        reverse.append(encode([b,a]).decode())
    if not guards.simple_edges(forward, reverse, constraints):
        raise GraphError("Undirected links need distinct unordered pairs without loops or directed requirements.")


def _forks(edges):
    """Consider only actual ordered pairs of exits. A retry can use either order."""
    adjacent = {}
    for s,a in edges:
        adjacent.setdefault(s, []).append(a)
    for s,targets in adjacent.items():
        for a,b in permutations(targets,2):
            if rules.fork(edges,s,a,b):
                yield s,a,b


def check_mark(graph, ids):
    """Validate a typed query against the same IDs in a draft or an independent reading."""
    mark = graph.get("nodeMark", "none")
    if isinstance(mark, dict):
        kind = mark.get("kind")
        if kind == "via":
            selected = mark.get("stops")
            if (set(mark) != {"kind","stops"} or not isinstance(selected, list)
                    or not 3 <= len(selected) <= MAX_NODES):
                raise GraphError("A route needs ordered stops including both endpoints and at least one waypoint.")
        else:
            fields = ("source","target") if kind == "shortest" else ("node",)
            if kind not in ("shortest","incoming","outgoing","neighbors") or set(mark) != {"kind",*fields}:
                raise GraphError("Supply a supported node query and its required fields.")
            selected = [mark[k] for k in fields]
        if not guards.selection(list(ids), [_label(k,32) for k in selected]):
            raise GraphError("Supply distinct graph node IDs for the requested highlight.")
        if kind in ("via","shortest") and graph.get("legend"):
            raise GraphError("Route highlighting requires a free edge color.")
    else:
        kind = _choice(graph, "nodeMark", BOUNDARIES, "none")
    mode = "directed" if graph.get("directed", True) else "undirected"
    if not guards.mark_direction([kind], [mode]):
        raise GraphError("Use neighbors for an undirected graph. Other highlights require directed links.")


def _requirements(graph, ids, edges, monitor):
    """Check the relation before layout. IDs are local to this graph."""
    result = {}
    if "nodeMark" in graph:
        mark = graph["nodeMark"]
        check_mark(graph, ids)
        if mark != "none":
            if any(k in graph for k in ("blocked", "paths", "services", "circuit")):
                raise GraphError("Highlights require a relationship graph.")
            result["nodeMark"] = mark
    if "directed" in graph:
        if type(graph["directed"]) is not bool:
            raise GraphError("Use a Boolean directed flag.")
        result["directed"] = graph["directed"]
        if not graph["directed"]:
            constraints = [k for k in ("checks","blocked","paths","services","circuit") if k in graph]
            check_simple_edges(edges, constraints)
    if "blocked" in graph:
        blocked = graph["blocked"]
        if not isinstance(blocked, list) or not 1 <= len(blocked) <= MAX_NODES:
            raise GraphError("Supply an array of blocked node IDs.")
        blocked = [_label(k, 32) for k in blocked]
        if not guards.selection(ids, blocked):
            raise GraphError("Use distinct existing node IDs for the blockages.")
        result["blocked"] = blocked
    if "paths" in graph:
        paths = graph["paths"]
        if not isinstance(paths, list) or not 1 <= len(paths) <= MAX_EDGES:
            raise GraphError("Supply 1–24 required paths.")
        result["paths"] = []
        for i, path in enumerate(paths, 1):
            if not isinstance(path, list) or not 2 <= len(path) <= MAX_EDGES+1:
                raise GraphError("Each required path needs 2–25 node IDs in order.")
            path = [_label(k, 32) for k in path]
            for j, pair in enumerate(zip(path, path[1:]), 1):
                if pair not in edges:
                    raise GraphError(f"Required path {i} is missing its directed edge at step {j}.")
            result["paths"].append(path)
    if "checks" not in graph:
        return result
    checks = graph["checks"]
    if (not isinstance(checks, list) or not 1 <= len(checks) <= len(CHECKS)
            or any(not isinstance(c, str) or c not in CHECKS for c in checks) or len(set(checks)) != len(checks)):
        raise GraphError("Choose distinct graph checks from " + ", ".join(CHECKS) + ".")
    result["checks"] = checks.copy()
    reach = rules.closure(ids, edges) if "return" in checks or "retry" in checks else set()
    found = set()
    if "blocked" in result:
        found.add("blockage")
    if "ordered" in checks:
        # The edge list is unordered. Leg numbers, not insertion order, determine the walk.
        legs = {}
        for pair, label in edges.items():
            numbers = re.findall(r"[0-9]+", label)
            if len(numbers) != 1 or int(numbers[0]) in legs:
                raise GraphError(CHECKS["ordered"])
            legs[int(numbers[0])] = pair
        if (legs and sorted(legs) == list(range(1, len(legs)+1))
                and all(legs[i][1] == legs[i+1][0] for i in range(1, len(legs)))):
            found.add("ordered")
    if any((s, s) in reach for s in ids):
        found.add("return")
    if "merge" in checks and any(_forks({(b,a) for a,b in edges})):
        found.add("merge")
    for s,a,b in _forks(edges):
        found.add("split")
        if s in monitor.valid:
            x, y = edges[s, a].casefold(), edges[s, b].casefold()
            if rules.choice(edges, s, a, b, x, y):
                found.add("choice")
            if "retry" in checks and rules.retry(edges, reach, s, a, b, x, y):
                found.add("retry")
        if "parallel" in checks and "parallel" not in found and a < b and s not in (a, b):
            left = rules.closure(ids, edges, (s, b))
            right = rules.closure(ids, edges, (s, a))
            if any(rules.parallel(edges, s, a, b, t, left, right) for t in ids):
                found.add("parallel")
    for check in checks:
        if check not in found:
            if check in ("choice", "retry"):
                if monitor.missing:
                    raise GraphError(f"Missing condition label on decision edge {monitor.missing[0]+1}.")
                if monitor.repeated:
                    i, j = monitor.repeated[0]
                    raise GraphError(f"Decision edges {i+1} and {j+1} repeat the same condition label. "
                                     "Use distinct labels at the decision.")
            raise GraphError(CHECKS[check])
    return result


def _active_edges(graph):
    """Acyclic flow only. Never infer sources, sinks or current in a closed circuit."""
    if not graph.get("directed", True):
        return set()
    edges = {(e["source"], e["target"]) for e in graph["edges"]}
    if "blocked" not in graph:
        return edges
    ids = [n["id"] for n in graph["nodes"]]
    starts = set(ids) - {b for _, b in edges}
    ends = set(ids) - {a for a, _ in edges}
    if len(starts) != 1 or len(ends) != 1 or not edges or not layers(graph["nodes"], graph["edges"]):
        raise GraphError("Blocked flow needs an acyclic graph with one inlet and one outlet.")
    usable = {(a, b) for a, b in edges if rules.usable(edges, graph["blocked"], a, b)}
    reach = rules.closure(ids, usable)
    s, t = starts.pop(), ends.pop()
    return {(a, b) for a, b in usable if rules.active(usable, reach, s, a, b, t)}


def _network(graph):
    nodes, edges = graph["nodes"], graph["edges"]
    if not isinstance(nodes, list) or not 1 <= len(nodes) <= MAX_NODES:
        raise ValueError(f"Supply 1–{MAX_NODES} nodes.")
    if not isinstance(edges, list) or len(edges) > MAX_EDGES:
        raise ValueError(f"Supply an array of up to {MAX_EDGES} edges.")
    labels = {}
    for node in nodes:
        if not isinstance(node, dict) or set(node) != {"id", "label"}:
            raise ValueError("Each node needs an id and a label.")
        key = _label(node["id"], 32)
        if key in labels:
            raise ValueError("Use a unique id for each node.")
        labels[key] = _label(node["label"], 48)
    links = []
    for edge in edges:
        if not isinstance(edge, dict) or set(edge) - {"label"} != {"source", "target"}:
            raise ValueError("Each edge needs a source and a target.")
        link = {key: _label(edge[key], 32) for key in ("source", "target")}
        if any(key not in labels for key in link.values()):
            raise ValueError("Edge endpoints must match node IDs.")
        pair = link["source"], link["target"]
        if pair[0] == pair[1]:
            if "blocked" in graph:
                raise GraphError("Blocked flow must be acyclic and cannot include a self-loop.")
            if not isinstance(edge.get("label"), str) or not edge["label"].strip():
                raise GraphError("Label a self-loop with the event that keeps the current state.")
        if "label" in edge:
            link["label"] = _label(edge["label"], 24)
        links.append(link)
    rows = [(e["source"], e["target"], e.get("label", "")) for e in links]
    checks = graph.get("checks")
    monitor = review(rows, checks if isinstance(checks, list) else [])
    if monitor.duplicates:
        i, j = monitor.duplicates[0]
        conflict = " Their labels conflict." if rows[i][2] != rows[j][2] else ""
        raise GraphError(f"Use each directed pair only once. Edges {i+1} and {j+1} repeat a pair.{conflict}")
    relation = {(a, b): label for a, b, label in rows}
    requirements = _requirements(graph, list(labels), relation, monitor)
    if "legend" in graph:
        if type(graph["legend"]) is not bool:
            raise ValueError("Use a Boolean legend flag.")
        if graph["legend"] and (not links or any("label" not in e for e in links)
                               or len(set(relation.values())) > len(COLORS) or "blocked" in graph):
            raise GraphError("A relationship legend requires one to five labeled edge types and no blocked paths.")
        requirements["legend"] = graph["legend"]
    nodes = [dict(id=k, label=v) for k, v in labels.items()]
    layout = _choice(graph, "layout", LAYOUTS, "horizontal")
    if "circuit" in graph:
        spec = graph["circuit"]
        if (not isinstance(spec, dict) or not {"components"} <= spec.keys() <= CIRCUIT["properties"].keys()
                or "paths" not in requirements or layout != "horizontal" or graph.get("legend")):
            raise GraphError("Use complete paths, typed components and horizontal layout for a circuit.")
        paths = requirements["paths"]
        expected = {(e["source"], e["target"]) for e in _route_edges(paths)}
        if (expected != relation.keys() or any(relation.values())
                or not guards.covered(paths, labels)):
            raise GraphError("The wiring must match the complete circuit routes exactly.")
        state = circuits.solve(spec, paths, labels, requirements.get("blocked", []))
        requirements["circuit"] = dict(spec, components=state.types)
    if "services" in graph:
        requirements["services"] = routes.checked(graph, labels, relation)
    elif not layers(nodes, links):
        layout = "circular"
    return dict(nodes=nodes, edges=links, layout=layout, **requirements)


def normalize(graph, *, draft=False):
    """Check graph data and explicit presentation fields without interpreting prose."""
    if not isinstance(graph, dict):
        raise ValueError("Expected a graph object.")
    schema = CHART if "points" in graph else NETWORK
    if graph.keys() - schema["properties"].keys() or set(schema["required"]) - graph.keys():
        raise ValueError("Supply chart points or nodes and edges. Check the graph fields.")
    color = _choice(graph, "color", tuple(COLORS), "blue")
    data = _chart(graph, draft) if schema is CHART else _network(graph)
    default = {"bar": "Bar chart", "line": "Line chart", "scatter": "Scatter plot"}
    fallback = "Directed graph" if data.get("directed", True) else "Undirected graph"
    title = _label(graph.get("title", default.get(data.get("type"), fallback)), 110)
    return dict(title=title, color=color, **data)


def validate_request(data):
    if not isinstance(data, dict) or not data or data.keys() - INPUT["properties"].keys():
        raise ValueError("Supply a graph, an instruction, or both.")
    instruction = verbatim(data["instruction"], 600) if "instruction" in data else ""
    if "graph" in data and instruction:
        # Refuse malformed data before requesting any style inference.
        normalize(data["graph"])
    return dict(data, instruction=instruction)


def apply_style(graph, changes):
    allowed = {"color", "type", "showValues"} if "points" in graph else {"color", "layout"}
    if not isinstance(changes, dict) or not changes or changes.keys() - allowed:
        raise GraphError("Specify a supported chart or diagram style, or edit the graph data directly.")
    return {**graph, **changes}


INK, MUTED = "#20393d", "#50666c"


def _text_mark(text, x, y, width, size=20, color=INK, kind="text", height=None):
    return dict(type=kind, text=text, x=x, y=y, w=width, h=height or size*1.5, size=size, color=color)


def _line(points, color, weight):
    return dict(type="line", points=[v for pair in points for v in pair], color=color, weight=weight)


def chart_scale(values, start, end, fixed=None):
    """Map checked tick positions or choose readable ticks for an automatic axis."""
    if fixed:
        lo, hi = fixed[0], fixed[-1]
        def place(value):
            ratio = (Fraction(str(value))-lo)/(hi-lo)
            return round(start+(end-start)*float(ratio),4)
        return place, [Decimal(q.numerator)/q.denominator for q in fixed]
    low, high = Decimal(str(min(values))), Decimal(str(max(values)))
    if low == high:
        pad = abs(low)/2 or Decimal(1)
        low, high = low-pad, high+pad
    target = (high-low)/5
    unit = Decimal(10) ** target.adjusted()
    step = next(k*unit for k in (1, 2, 5, 10) if k*unit >= target)
    low = (low/step).to_integral_value(rounding=ROUND_FLOOR)*step
    high = (high/step).to_integral_value(rounding=ROUND_CEILING)*step

    def position(value):
        return round(start + (end-start)*float((Decimal(str(value))-low)/(high-low)), 4)

    ticks = [low+i*step for i in range(int((high-low)/step)+1)]
    return position, ticks


def _format(value):
    if isinstance(value, str):
        return value
    n = Decimal(str(value)).normalize()
    return "0" if not n else format(n, "f" if -4 <= n.adjusted() <= 8 else "g").replace("-", "−")


def _change_labels(graph):
    """Keep the original sample order and show every tied adjacent interval."""
    query = graph["change"]
    rise = query["kind"] == "rise"
    xs, ys = zip(*graph["points"])
    readings = [Fraction(str(v)) for v in ys]
    if query["kind"] == "percent":
        try:
            value = rules.percent_change(readings[0], readings[-1], allow_undefined=True)
            # Use the same ordered endpoints for the signed numerator and the rate.
            (difference, _), = rules.comparison_bars(readings[0], [readings[-1]], "none")
        except ValueError as exc:
            raise GraphError(str(exc)) from None
        yield _label(f"{_format(xs[0])} → {_format(xs[-1])}", 110)
        amount = Decimal(difference.numerator) / difference.denominator
        relation = "=" if Fraction(amount) == difference else "≈"
        sign = "+" if difference > 0 else ""
        yield _label(f"Δ {relation} {sign}{_format(amount)}", 110)
        if value is None:
            yield "Δ% undefined (start = 0) · 起始值为 0，变化率无定义"
            return
        shown = Decimal(value.numerator) / value.denominator
        sign = "+" if value > 0 else ""
        first, last = _format(ys[0]), _format(ys[-1])
        if readings[-1] < 0:
            last = f"({last})"
        relation = "=" if Fraction(shown) == value else "≈"
        yield _label(f"({last} − {first}) / {first} {relation} {sign}{_format(shown)}%", 110)
        return
    rows = rules.comparison_bars(readings[0], readings[1:], "max" if rise else "min")
    # The selected intervals all have the same signed extremum.
    value = next((v for v, selected in rows if selected), None)
    if value is None or not rules.selected(value, 0, not rise, False, rise):
        raise GraphError("No adjacent readings change in the requested direction.")
    delta = _format(Decimal(value.numerator)/value.denominator)
    amount = f"{'+' if rise else ''}{delta} {query['unit']}".rstrip()
    for (left, right), (_, selected) in zip(zip(xs, xs[1:]), rows, strict=True):
        if selected:
            yield _label(f"{_format(left)} → {_format(right)}    {amount}", 110)


# The framing shared by the board SVG and the guided lesson viewport.
CHART_WIDTH, CHART_HEIGHT = 1020, 600


def _axis_symbol(caption):
    """A bare label or the final parenthesized unit in a formatted caption."""
    if caption in rules.WORKSHEET_SCALES:
        return caption
    for left, right in (("(", ")"), ("（", "）")):
        if not caption.endswith(right):
            continue
        # The denominator of a compound symbol may itself be parenthesized.
        depth = 0
        for i in range(len(caption) - 1, -1, -1):
            if caption[i] == right:
                depth += 1
            elif caption[i] == left:
                depth -= 1
                if depth == 0:
                    return caption[i+1:-1].strip()
    return caption


def axis_caption(graph, axis):
    """Project the same measured axis text for rendering and statement review."""
    caption = graph.get(axis+"Label","")
    unit = graph.get("work",{}).get(axis+"Unit","")
    if unit and not guards.work_unit("measure", _axis_symbol(caption), unit):
        return f"{caption} ({unit})" if caption else unit
    return caption


def _chart_marks(graph):
    kind, points = graph["type"], graph["points"]
    color = COLORS[graph["color"]]
    xs, ys = zip(*points)
    # Leave a separate row for labels below negative bars.
    negative_labels = kind == "bar" and graph["showValues"] and min(ys) < 0
    left, right, top, bottom = 124, 960, 156, 458 if negative_labels else 488
    domains = _limits(graph)
    scales = axis_ticks(graph.get("scales",[]),domains)
    y, ticks = chart_scale(domains["y"],bottom,top,scales.get("y"))
    for tick in ticks:
        row = y(tick)
        yield _line([(left, row), (right, row)], "#829a9e" if tick == 0 else "#d4e1e3", 2 if tick == 0 else 1)
        yield _text_mark(_format(tick), 58, row, 108, 18, MUTED)
    # Axis titles and measured scales are independent fields. Preserve the
    # supplied titles, including when the unit alone identifies the axis.
    for axis,cx,cy in (("y",500,95),("x",(left+right)/2,568)):
        caption = axis_caption(graph,axis)
        if caption:
            yield _text_mark(caption,cx,cy,800,21,MUTED)

    if kind == "bar" or isinstance(xs[0], str):
        # Bars treat x as a category, including when the category is a year.
        step = (right-left)/len(xs)
        positions = [left+step*(i+.5) for i in range(len(xs))]
        labels = zip(positions, xs)
    else:
        x, ticks = chart_scale(xs,left,right,scales.get("x"))
        positions = [x(value) for value in xs]
        step = (right-left)/(len(ticks)-1)
        labels = [(x(tick), tick) for tick in ticks]
    for column, value in labels:
        yield _text_mark(_format(value), column, 525, min(110, step-6), 18, MUTED)

    coords = [(column, y(value)) for column, value in zip(positions, ys)]
    if kind == "line" and len(coords)>1:
        yield _line(coords, color, 4)
    for (cx, cy), value in zip(coords, ys):
        if kind == "bar":
            yield dict(type="bar", x=cx, y=(cy+y(0))/2, w=min(100, step*.6),
                       h=abs(cy-y(0)), color=color)
        else:
            diameter = 16 if kind == "scatter" else 12 if len(xs) <= 24 else 7
            yield dict(type="dot", x=cx, y=cy, w=diameter, h=diameter, color=color)
    if graph["showValues"]:
        placed = []
        for (cx, cy), value in zip(coords, ys):
            label = _format(value)
            w = min(110, step-6, 14*len(label)+8)
            if kind == "bar":
                center = cy+(21 if value < 0 else -21)
            else:
                # Try both sides of a point before accepting a label that
                # would cover another value or the point it describes.
                for center in (cy-23, cy+23):
                    if not 119 <= center <= 496:
                        continue
                    if any(abs(cx-x) < w/2+8 and abs(center-y) < 21 for x, y in coords):
                        continue
                    if all(abs(cx-x) >= (w+width)/2 or abs(center-y) >= 30 for x, y, width in placed):
                        break
                else:
                    raise ValueError("Value labels overlap. Hide values or supply fewer points.")
                placed.append((cx, center, w))
            yield _text_mark(label, cx, center, w, 19, color)


def _positions(graph):
    nodes, edges = graph["nodes"], graph["edges"]
    services = graph.get("services")
    labeled = bool(services) or any("label" in e for e in edges)
    ranks = None
    if graph["layout"] != "circular":
        ranks = routes.ranks(nodes, services) if services else layers(nodes, edges)
    if not ranks:
        radius = max(1, len(nodes)/7) * (1.36 if labeled else 1)
        # Two states share one vertical axis. The loop needs room outside
        # the pair, while the only labels between them sit side by side.
        if len(nodes) == 2 and any(e["source"] == e["target"] for e in edges):
            radius = .8
        for i, node in enumerate(nodes):
            angle = 2*math.pi*i/len(nodes) - math.pi/2
            yield node["id"], 380*radius*math.cos(angle), 198*radius*math.sin(angle)
        return
    vertical = graph["layout"] == "vertical"
    # The gap between vertical ranks fits a node (80), a one-line caption
    # and arrow clearance (64). Sibling link midpoints are half a node
    # spacing apart, so wider captions need room across the page.
    pitch = 168 if vertical else 314
    spacing = 272
    if services:
        pitch = 216 if vertical else 428  # Separate tracks for service routes.
    elif labeled:
        caption = max(_link_width(e.get("label", "")) for e in edges)
        pitch = 144 if vertical else max(314, 262+caption)
        spacing = max(spacing, 2*(caption+16))
    for i, rank in enumerate(ranks):
        for j, key in enumerate(rank):
            offset = j-(len(rank)-1)/2
            if vertical:
                yield key, offset*spacing, i*pitch
            else:
                yield key, i*max(pitch, 720/max(1, len(ranks)-1)), offset*148


class Highlights(NamedTuple):
    stars: set[str]
    rings: set[str]
    path: set[tuple[str, str]]


def _highlights(graph):
    if "nodeMark" not in graph:
        return Highlights(set(), set(), set())
    mark = graph["nodeMark"]
    nodes = [n["id"] for n in graph["nodes"]]
    edges = [(e["source"],e["target"]) for e in graph["edges"]]
    if isinstance(mark, str):
        return Highlights(rules.boundary(nodes, edges, sources=mark == "sources"), set(), set())
    if mark["kind"] in ("via","shortest"):
        path = (rules.via(nodes, edges, mark["stops"]) if mark["kind"] == "via"
                else rules.shortest(nodes, edges, mark["source"], mark["target"]))
        if not path:
            raise GraphError("No directed path connects the requested stops in order.")
        return Highlights(set(), set(), path)
    rings = (rules.adjacent(nodes, edges, mark["node"]) if mark["kind"] == "neighbors"
             else rules.neighbors(nodes, edges, mark["node"], outgoing=mark["kind"] == "outgoing"))
    if not rings:
        raise GraphError("There are no direct neighbors for the requested query.")
    return Highlights(set(), rings, set())


def _node_caption(node, graph, marked):
    prefix = "× " if node["id"] in graph.get("blocked", ()) else "★ " if node["id"] in marked.stars else ""
    return prefix + node["label"]


def _text_units(label):
    return sum(1 if unicodedata.east_asian_width(c) in "WF" else .62 for c in label)


def _link_width(label):
    return min(166, math.ceil(18*_text_units(label)))


def _place_link_labels(marks, width, height):
    """Keep straight-edge labels on their own wire and away from crossings."""
    links = [m for m in marks if m["type"] == "link"]
    if not any("label" in m and not m["via"] for m in links):
        return
    nodes = [m for m in marks if m["type"] == "node"]
    centers = [(m["x"],m["y"]) for m in nodes]
    occupied = [(m["x"],m["y"],m["w"]/2+8,m["h"]/2+8) for m in nodes]
    segments = []
    for link in links:
        via = link["via"]
        points = [centers[link["a"]], *zip(via[::2], via[1::2]), centers[link["b"]]]
        segments.append(list(zip(points,points[1:])))
    for i,link in enumerate(links):
        if "label" not in link or link["via"]:
            continue
        a,b = segments[i][0]
        delta = geometry.delta(a,b)
        midpoint = (a[0]+delta[0]/2, a[1]+delta[1]/2)
        candidates = (geometry.at(a,delta,t) for t in (1/3,2/3,.4,.6,.3,.7))
        obstacles = [pair for j,row in enumerate(segments) if j != i for pair in row]
        size = _link_width(link["label"]) + 10
        try:
            position = geometry.label_position(chain([midpoint], candidates), size, obstacles,
                                               occupied, canvas=(width,height))
        except geometry.InvalidFigure:
            raise GraphError("Link labels overlap. Shorten captions or spread the connections.") from None
        if position != midpoint:
            link["via"] = list(position)


def _legend(marks, width, height, entries):
    for i,(caption,tint) in enumerate(entries):
        x, y = width/2 + (i%2-1)*340+20, height+28+48*(i//2)
        marks.extend([_line([(x,y),(x+36,y)], tint, 5), _text_mark(caption,x+183,y,270,19,tint)])
    return height + 48*((len(entries)+1)//2)+14 if entries else height


def _rank_lanes(graph, positions, axis):
    """Color overlapping rank intervals on the two outside edges of a DAG."""
    if graph["layout"] == "circular" or "services" in graph:
        return {}
    ranks = sorted({p[axis] for p in positions.values()})
    jobs = []
    for edge in graph["edges"]:
        a,b = edge["source"],edge["target"]
        start,end = positions[a][axis],positions[b][axis]
        if any(start < v < end for v in ranks):
            jobs.append((start,end,positions[a][1-axis],positions[b][1-axis],a,b))
    lanes = {}
    # Visit by projected position so reordering edges preserves the routes.
    for start,end,u,v,a,b in sorted(jobs):
        preferred = 1 if u+v > 0 else -1
        tracks = ((side,level) for level in range(len(lanes)+1) for side in (preferred,-preferred))
        lanes[a,b] = next(track for track in tracks if all(
            track != used or rules.spans_apart(start,end,positions[x][axis],positions[y][axis],1)
            for (x,y),used in lanes.items()))
    return lanes


def _bypass(coords, axis, a, b, lane, side):
    """Enter a clear side directly. Go around other nodes in the same rank."""
    def port(key, direction):
        p = coords[key]
        u,v = p[axis],p[1-axis]
        if any(q[axis] == u and side*(q[1-axis]-v) > 0 for q in coords.values()):
            # The rank pitch leaves a channel beyond the 208 by 80 box.
            bend = u+direction*(79 if axis else 143)
            return [(bend,v+side*24),(bend,lane)]
        return [(u,lane)]

    points = port(a,1) + port(b,-1)[::-1]
    return [(v,u) for u,v in points] if axis else points


def _network_marks(graph, marked):
    positions = {key: (x, y) for key, x, y in _positions(graph)}
    nodes = graph["nodes"]
    indices = {node["id"]: i for i, node in enumerate(nodes)}
    xs, ys = zip(*positions.values())
    width = max(720, max(xs)-min(xs)+248)
    pairs = {(e["source"], e["target"]) for e in graph["edges"]}
    # A loop faces out from the circular layout. Reserve the label's height
    # above or below the node, including on a single-state diagram.
    mid_y = (min(ys)+max(ys))/2
    loops = {key: -1 if y <= mid_y else 1
             for key, (_, y) in positions.items() if (key, key) in pairs}
    top = min(y-(164 if loops.get(key) == -1 else 52) for key, (_, y) in positions.items())
    bottom = max(y+(164 if loops.get(key) == 1 else 52) for key, (_, y) in positions.items())
    height = max(300, bottom-top)
    axis = 1 if graph["layout"] == "vertical" else 0
    lanes = _rank_lanes(graph, positions, axis)
    if lanes:
        # Allow for captions on the exterior runs, and keep the title clear.
        labeled = any("label" in edge for edge in graph["edges"])
        pitch = (190 if axis else 44) if labeled else 32
        margin = (96 if axis else 24) if labeled else 12
        clearance = (104 if axis else 32) if labeled else 24
        outer = max(level for _,level in lanes.values())
        # The innermost run must clear even the widest intermediate
        # rank. Count from the node boundary on both sides of the graph.
        inset = margin + outer*pitch + clearance
        if axis:
            width = max(width, max(xs)-min(xs) + 2*(104+inset))
        else:
            # The existing top and bottom already include 12 beyond the box.
            height = max(height, bottom-top + 2*(inset-12))
    coords = {key: (round(x+(width-max(xs)-min(xs))/2, 2),
                    round(120+y+(height-bottom-top)/2, 2))
              for key, (x, y) in positions.items()}
    marks = [_text_mark(graph["title"], width/2, 47, width-20, 36, kind="title")]
    for node in nodes:
        tint = "red" if node["id"] in graph.get("blocked", ()) else graph["color"]
        if node["id"] in marked.stars or node["id"] in marked.rings:
            tint = "orange" if tint != "orange" else "blue"
        marks.append(_text_mark(_node_caption(node, graph, marked), *coords[node["id"]], 208, 23,
                                COLORS[tint], kind="node", height=80))
        if node["id"] in marked.rings:
            marks[-1]["ring"] = True
    if "services" in graph:
        services = graph["services"]
        marks.extend(routes.links(services, coords, indices))
        labels = [(s["name"], COLORS[s["color"]]) for s in services if s["name"]]
        return width, _legend(marks, width, height+120, labels), marks
    active = _active_edges(graph)
    for edge in graph["edges"]:
        a, b = edge["source"], edge["target"]
        ax, ay = coords[a]
        bx, by = coords[b]
        dx, dy = bx-ax, by-ay
        # Route skip connections around intermediate ranks. Opposite arrows
        # in a cycle use separate lanes so neither arrowhead is hidden.
        via = []
        if a == b:
            # Same-endpoint links use two cubic controls. Their midpoint anchors the label.
            lane = ay+loops[a]*144
            via = [(ax-126, lane), (ax+126, lane)]
        elif (a,b) in lanes:
            side,level = lanes[a,b]
            offset = (outer-level)*pitch
            if axis:
                lane = margin+offset if side < 0 else width-margin-offset
            else:
                # The graph starts 120 units below the title.
                lane = 120+margin+offset if side < 0 else 120+height-margin-offset
            via = _bypass(coords,axis,a,b,lane,side)
        elif (b, a) in pairs:
            length = math.hypot(dx, dy)
            offset = 100 if "label" in edge else 64
            via = [((ax+bx)/2-offset*dy/length, (ay+by)/2+offset*dx/length)]
        tint = COLORS["red"] if (a,b) in marked.path else MUTED
        marks.append(dict(type="link", a=indices[a], b=indices[b], color=tint,
                          via=[v for pair in via for v in pair]))
        if "label" in edge:
            marks[-1]["label"] = edge["label"]
        if not graph.get("directed", True):
            marks[-1].update(arrow=False, undirected=True)
        elif (a, b) not in active:
            marks[-1].update(arrow=False, color="#899b9e")
    height += 120
    if graph["layout"] != "circular":
        _place_link_labels(marks, width, height)
    if graph.get("legend"):
        kinds = dict.fromkeys(e["label"] for e in graph["edges"])
        palette = dict(zip(kinds, COLORS.values()))
        for edge in marks:
            if edge["type"] == "link":
                edge["color"] = palette[edge["label"]]
        height = _legend(marks, width, height, list(palette.items()))
    return width, height, marks


def _circuit_marks(graph, state):
    """Place the two buses around independent rows and keep the source outside the load paths."""
    paths = graph["paths"]
    left, right = paths[0][:state.prefix], paths[0][-state.suffix:]
    rows = [p[state.prefix:-state.suffix] for p in paths]
    span = max(map(len, rows)) + 1
    width = max(740, 240 + (len(left) + len(right) + span - 2)*186)
    pitch = (width-240)/(len(left)+len(right)+span-2)
    x0 = 120 + pitch*(len(left)-1)
    x1 = x0 + pitch*span
    positions = {key:(120+i*pitch, 216) for i,key in enumerate(left)}
    positions.update({key:(x1+i*pitch, 216) for i,key in enumerate(right)})
    for j, row in enumerate(rows):
        for i,key in enumerate(row, 1):
            positions[key] = (x0 + (x1-x0)*i/(len(row)+1), 216+138*j)
    marks = [_text_mark(graph["title"], width/2, 39, width-20, 32, kind="title")]
    ids = {}
    for i,node in enumerate(graph["nodes"]):
        key = node["id"]
        ids[key] = i
        symbol = state.symbol(key, graph.get("blocked", ()))
        color = COLORS[state.color(key, "red" if symbol == "open" else graph["color"])]
        mark = _text_mark(state.labels[key], *positions[key], 176, 21, color, kind="node", height=110)
        marks.append(dict(mark, symbol=symbol))
    active = _active_edges(graph)
    for edge in graph["edges"]:
        a,b = edge["source"],edge["target"]
        wire = "out" if a == left[-1] else "in" if b == right[0] else "lead"
        on = (a,b) in active
        marks.append(dict(type="link", a=ids[a], b=ids[b], via=[], wire=wire,
                          color=COLORS["green"] if on else MUTED, arrow=on))
    marks.append(dict(type="link", a=ids[left[0]], b=ids[right[-1]], via=[],
                      wire="cell", color=INK, arrow=False))
    return width, 292+138*(len(rows)-1), marks


def _wire_svg(mark, a, b):
    # Match scene.js. The symbols sit 24 units below the centre of the label box.
    x,y = a["x"],a["y"]+24
    u,v = b["x"],b["y"]+24
    # Face both terminals along the ordered edge, even in a mirrored layout.
    direction = -1 if u < x else 1
    if mark["wire"] == "cell":
        m,t = (x+u)/2,min(y,v)-136
        positive,negative = m-7*direction,m+7*direction
        d = (f"M{x} {y} h{-100*direction} V{t} H{positive} M{positive} {t-24} v48 "
             f"M{negative} {t-13} v26 M{negative} {t} H{u+100*direction} V{v} H{u} "
             f"M{m-29*direction-7} {t-16} h14 m-7 -7 v14 M{m+29*direction-7} {t-16} h14")
    else:
        if a["symbol"] in PARTS:
            x += 32*direction
        if b["symbol"] in PARTS:
            u -= 32*direction
        level = v if mark["wire"] == "out" else y
        d = f"M{x} {y} V{level} H{u} V{v}"
        if mark["arrow"]:
            d += f"M{(x+u)/2-6*direction} {level-7} l{12*direction} 7 {-12*direction} 7"
    return f'<path d="{d}" fill="none" stroke="{mark["color"]}" stroke-width="3"/>'


PARTS = {
    "lamp": "M-32 0 H-20 A20 20 0 1 1 20 0 A20 20 0 1 1 -20 0 M20 0 H32 M-14 -14 L14 14 M-14 14 L14 -14",
    "resistor": "M-32 0 H-24 V-11 H24 V11 H-24 V0 M24 0 H32",
    "open": "M-32 0 H-19 L16 -20 M19 0 H32",
    "closed": "M-32 0 H32",
}


def _symbol_svg(symbol, color, x, y):
    shape = f'<g transform="translate({x} {y+24})" fill="{color}">'
    if symbol in PARTS:
        shape += f'<path d="{PARTS[symbol]}" stroke="{color}" fill="none" stroke-width="3"/>'
    if symbol in ("open", "closed"):
        shape += '<circle cx="-19" r="4"/><circle cx="19" r="4"/>'
    elif symbol not in PARTS and symbol != "wire":
        shape += '<circle r="6"/>'
    return shape + '</g>'


def _check_links(graph, marks, state=None, marked=None):
    """Validate the projection back to semantic IDs, independent of node position."""
    ids = [n["id"] for n in graph["nodes"]]
    for mark in marks:
        if mark["type"] == "link" and any(type(mark.get(k)) is not int or not 0 <= mark[k] < len(ids)
                                          for k in ("a", "b")):
            raise GraphError("A drawn link has an invalid endpoint.")
    parts = [m for m in marks if m["type"] == "node"]
    nodes = [m["text"] for m in parts]
    if marked is None:
        marked = _highlights(graph)
    if {key for key,m in zip(ids,parts) if m.get("ring")} != marked.rings:
        raise GraphError("The drawn circles differ from the requested selection.")
    if marked.path and {(ids[m["a"]], ids[m["b"]]) for m in marks
                        if m["type"] == "link" and m["color"] == COLORS["red"]} != marked.path:
        raise GraphError("The highlighted links differ from the computed route.")
    captions = [_node_caption(n, graph, marked) for n in graph["nodes"]]
    if state:
        captions = [state.labels[k] for k in ids]
        for key, part in zip(ids, parts, strict=True):
            if state.lamps and key in state.lamps and part["color"] != COLORS[state.color(key, graph["color"])]:
                raise GraphError(f"The visible state of lamp {key} disagrees with its conducting paths.")
        cells = [m for m in marks if m.get("wire") == "cell"]
        route = graph["paths"][0]
        if (len(cells) != 1 or cells[0].get("arrow", True)
                or [ids[cells[0][key]] for key in ("a","b")] != [route[0],route[-1]]
                or [m.get("symbol") for m in parts] != [state.symbol(k,graph.get("blocked",())) for k in ids]):
            raise GraphError("The electrical symbols or source terminals do not match the circuit.")
        marks = [m for m in marks if m.get("wire") != "cell"]
    expected = [(e["source"], e["target"], e.get("label")) for e in graph["edges"]]
    if "services" in graph:
        legs = list(routes.trips(graph["services"]))
        expected = [(a,b,None) for _,a,b in legs]
        colors = [m["color"] for m in marks if m["type"] == "link" and m.get("arrow",True)]
        if colors != [COLORS[c] for c,_,_ in legs]:
            raise GraphError("A route lost its color or direction.")
    actual = [(ids[m["a"]], ids[m["b"]], m.get("label")) for m in marks if m["type"] == "link"]
    active = {(ids[m["a"]], ids[m["b"]]) for m in marks if m["type"] == "link" and m.get("arrow", True)}
    if (nodes != captions or expected != actual or
            any(m.get("undirected", False) == graph.get("directed", True) for m in marks if m["type"] == "link")
            or active != _active_edges(graph)):
        raise GraphError("The drawing lost a node, direction or condition. Check the graph data.")


def _arrow_id(color):
    return "arrow" if color == MUTED else "arrow" + color[1:]


def _svg_mark(mark, nodes):
    kind, color = mark["type"], mark["color"]
    if kind in ("line", "link"):
        if kind == "link":
            a, b = nodes[mark["a"]], nodes[mark["b"]]
            if "wire" in mark:
                return _wire_svg(mark, a, b)
            via = mark["via"]

            def border(node, x, y):
                dx, dy = x-node["x"], y-node["y"]
                t = 1/max(abs(dx)/(node["w"]/2+6), abs(dy)/(node["h"]/2+6))
                return [round(node["x"]+t*dx, 2), round(node["y"]+t*dy, 2)]

            start = border(a, *(via[:2] or [b["x"], b["y"]]))
            end = border(b, *(via[-2:] or [a["x"], a["y"]]))
            points = [*start, *via, *end]
            tip = f' marker-end="url(#{_arrow_id(color)})"' if mark.get("arrow", True) else (
                "" if mark.get("undirected") else ' stroke-dasharray="8 7"')
        else:
            points, tip = mark["points"], ""
        loop = kind == "link" and mark["a"] == mark["b"]
        if loop:
            shape = f'path d="M{start[0]} {start[1]} C{" ".join(map(str, points[2:]))}"'
        else:
            shape = f'polyline points="{" ".join(map(str, points))}"'
        svg = f'<{shape} fill="none" stroke="{color}" stroke-width="{mark.get("weight", 3)}"{tip}/>'
        if kind == "link" and "label" in mark:
            # Use the bend of a return lane, or the middle of the longest segment.
            if loop:
                x, y = (via[0]+via[2])/2, via[1]
            elif len(via) == 2:
                x, y = via
            else:
                i = max(range(0, len(points)-2, 2),
                        key=lambda j: math.dist(points[j:j+2], points[j+2:j+4]))
                x, y = (points[i]+points[i+2])/2, (points[i+1]+points[i+3])/2
            caption = _text_mark(mark["label"], x, y, 166, 18, INK)
            svg += '<g paint-order="stroke" stroke="white" stroke-width="8">' + _svg_mark(caption, nodes) + '</g>'
        return svg
    x, y, w, h = (mark[k] for k in ("x", "y", "w", "h"))
    if kind == "dot":
        return f'<circle cx="{x}" cy="{y}" r="{w/2}" fill="{color}" stroke="white" stroke-width="2"/>'
    shape = ""
    if "symbol" in mark:
        shape = _symbol_svg(mark["symbol"], color, x, y)
        y -= 27
    elif kind in ("bar", "node"):
        rect = f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}"'
        if kind == "bar":
            return rect + f' fill="{color}"/>'
        shape = rect + f' rx="16" fill="white" stroke="{color}" stroke-width="3"/>'
        if mark.get("ring"):
            shape += (f'<ellipse cx="{x}" cy="{y}" rx="{w*.455}" ry="{h*.415}" '
                      f'fill="none" stroke="{color}" stroke-width="3"/>')
            w *= .8
        w -= 24
    # Constrain long labels in standalone SVG. The board has a canvas text
    # measurer and can also reflow labels after edits.
    label = mark["text"]
    units = _text_units(label)
    size = mark["size"]
    fit = f' textLength="{w}" lengthAdjust="spacingAndGlyphs"' if units*size > w else ""
    return shape + (f'<text x="{x}" y="{y+size*.34}" font-size="{size}" fill="{color}"{fit}>'
                    f'{escape(label)}</text>')


def _steps(graph, marks):
    """Keep the final scale and node positions fixed when all the data is known."""
    if "nodes" in graph:
        nodes = [m for m in marks if m["type"] == "node"]
        links = [m for m in marks if m["type"] == "link"]
        title = [m for m in marks if m["type"] == "title"]
        for i in range(len(nodes)):
            yield title + nodes[:i], f"Nodes · {i} of {len(nodes)}"
        for i in range(len(links)):
            yield links[:i] + title + nodes, f"Connections · {i} of {len(links)}"
        return

    # Data and optional value labels follow the grid in the same point order.
    total = len(graph["points"])
    first = next(i for i, mark in enumerate(marks) if mark["type"] in ("dot", "bar"))
    line = graph["type"] == "line"
    grid = marks[:first-1] if line else marks[:first]
    yield grid, "Drawing the scale"
    for count in range(1, total, math.ceil(total/12)):
        frame = grid.copy()
        if line and count > 1:
            curve = marks[first-1]
            frame.append(dict(curve, points=curve["points"][:2*count]))
        frame.extend(marks[first:first+count])
        if graph["showValues"]:
            frame.extend(marks[first+total:first+total+count])
        yield frame, f"Plotted {count} of {total} values"


def draft_picture(graph):
    """A model can supply the first point before a line is ready to save."""
    graph = normalize(graph, draft=True)
    graph.pop("change", None)  # Incomplete data cannot establish an extremum.
    graph.pop("work", None)
    if "points" in graph:
        x, y = graph["points"][-1]
        kind = "Bar" if graph["type"] == "bar" else "Point"
        status = f'{kind} {len(graph["points"])} · {x}, {y}'
    elif graph["edges"]:
        edge = graph["edges"][-1]
        labels = {node["id"]: node["label"] for node in graph["nodes"]}
        status = f'{labels[edge["source"]]} → {labels[edge["target"]]}'
    else:
        status = f'Node {len(graph["nodes"])} · {graph["nodes"][-1]["label"]}'
    return _render(graph)["svg"], status


def render(graph, *, preview=None):
    """Return the editable source, board primitives and a standalone SVG."""
    return _render(normalize(graph), preview)


def chart_captions(graph):
    """Ordered worksheet rows shared by the board and guided pages."""
    captions = list(_change_labels(graph)) if "change" in graph else []
    if "work" in graph:
        from ..subjects import samples
        captions.extend(samples.chart(graph))
    return captions


def _render(graph, preview=None):
    if "points" in graph:
        width, height = CHART_WIDTH, CHART_HEIGHT
        marks = [_text_mark(graph["title"], width/2, 43, 980, 36, kind="title"), *_chart_marks(graph)]
        for caption in chart_captions(graph):
            marks.append(_text_mark(caption,width/2,height+20,960,24,COLORS["green"]))
            height += 44
    else:
        state = circuits.for_graph(graph) if "circuit" in graph else None
        marked = _highlights(graph)
        width, height, marks = _circuit_marks(graph, state) if state else _network_marks(graph, marked)
        _check_links(graph, marks, state, marked)
    nodes = [m for m in marks if m["type"] == "node"]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-20 -20 {width+40} {height+40}" '
           'font-family="Segoe UI, sans-serif" font-weight="600" text-anchor="middle" '
           'stroke-linejoin="round" stroke-linecap="round">'
           f'<title>{escape(graph["title"])}</title><rect x="-20" y="-20" width="100%" height="100%" fill="white"/>')
    if nodes:
        colors = dict.fromkeys(m["color"] for m in marks if m["type"] == "link" and m.get("arrow", True))
        svg += '<defs>' + ''.join(
            f'<marker id="{_arrow_id(c)}" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">'
            f'<path d="M0 0L5 3L0 6Z" fill="{c}"/></marker>' for c in colors) + '</defs>'
    # Draw live leads last on a shared bus, above any idle branch on the same rail.
    marks.sort(key=lambda m: (m["type"] != "link", bool(m.get("wire") and m.get("arrow"))))

    def picture(frame):
        return svg + "".join(_svg_mark(m, nodes) for m in frame) + "</svg>"

    if preview:
        for frame, status in _steps(graph, marks):
            preview(picture(frame), status)
    return dict(graph=graph, marks=marks, svg=picture(marks))


COORD = {"type": "number"}
TINT = {"type": "string", "pattern": "^#[0-9a-f]{6}$"}
BOX = dict(x=COORD, y=COORD, w=COORD, h=COORD, color=TINT)
INDEX = {"type": "integer", "minimum": 0, "maximum": MAX_NODES-1}
MARK = {"oneOf": [
    obj(type={"const": "node"}, ring={"const":True}, text=_text(110), size=COORD, **BOX),
    obj(type={"const": "node"}, symbol={"enum": [*PARTS, "wire", "junction", "positive", "negative"]},
        text=_text(110), size=COORD, **BOX),
    obj(type={"enum": ["node", "title", "text"]}, text=_text(110), size=COORD, **BOX),
    obj(type={"enum": ["dot", "bar"]}, **BOX),
    obj(type={"const": "line"}, points=_array(COORD, 4, MAX_POINTS*2), weight=COORD, color=TINT),
    {**obj(type={"const": "link"}, a=INDEX, b=INDEX, via=_array(COORD, 0, 8), color=TINT, label=_text(24),
           arrow={"type": "boolean"}, undirected={"type":"boolean"}, wire={"enum": ["cell","lead","out","in"]}),
     "description": "When a equals b, via holds two cubic Bézier control points [x1,y1,x2,y2]. "
                    "Other links use via as polyline waypoints.",
     "required": ["type", "a", "b", "via", "color"]},
]}
OUTPUT = obj(graph=GRAPH, marks={"type": "array", "items": MARK}, svg={"type": "string"})
