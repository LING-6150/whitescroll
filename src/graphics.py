"""Bounded graph data shared by the local renderer, the board and MCP clients."""
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from html import escape
import math
import re
import unicodedata

from .planner import clean, obj

COLORS = {"blue": "#246cba", "green": "#087563", "orange": "#c46214",
          "red": "#bd443a", "purple": "#8051b3"}
CHARTS = ("bar", "line", "scatter")
LAYOUTS = ("horizontal", "vertical", "circular")
MAX_POINTS, MAX_CATEGORIES, MAX_NODES, MAX_EDGES = 96, 12, 12, 24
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
CHART = _graph(["points"], type={"type": "string", "enum": list(CHARTS)},
               points=_array(POINT, 1, MAX_POINTS), xLabel=_text(48), yLabel=_text(48),
               showValues={"type": "boolean"})
NETWORK = _graph(["nodes", "edges"], layout={"type": "string", "enum": list(LAYOUTS)},
                 nodes=_array(obj(id=_text(32), label=_text(48)), 1, MAX_NODES),
                 edges=_array(obj(source=_text(32), target=_text(32)), 0, MAX_EDGES))
GRAPH = {"oneOf": [CHART, NETWORK]}
INPUT = {**obj(graph=GRAPH, instruction=_text(600)), "required": [], "minProperties": 1}


def _label(value, limit):
    value = clean(value, limit)
    if not value.isprintable():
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


def _chart(graph, instruction, draft):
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
    if re.search(r"\bscatter(?:plot)?\b|散点", instruction):
        kind = "scatter"
    elif re.search(r"\bbars?\b|条形图|柱状图", instruction):
        kind = "bar"
    elif re.search(r"\bline(?:s|chart)?\b|折线", instruction):
        kind = "line"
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
    if re.search(r"\b(?:hide|without|no) (?:the )?(?:values?|data labels)\b|隐藏数值", instruction):
        show = False
    elif re.search(r"\b(?:show|label|with) (?:the )?(?:values?|data labels)\b|显示数值", instruction):
        show = True
    labels = {k: _label(graph[k], 48) for k in ("xLabel", "yLabel") if k in graph}
    return dict(type=kind, points=pairs, showValues=show, **labels)


def _layers(nodes, edges):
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


def _network(graph, instruction):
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
        if not isinstance(edge, dict) or set(edge) != {"source", "target"}:
            raise ValueError("Each edge needs a source and a target.")
        link = {key: _label(edge[key], 32) for key in ("source", "target")}
        if any(key not in labels for key in link.values()):
            raise ValueError("Edge endpoints must match node IDs.")
        if link["source"] == link["target"] or link in links:
            raise ValueError("Remove self-loops and duplicate directed edges.")
        links.append(link)
    nodes = [dict(id=k, label=v) for k, v in labels.items()]
    layout = _choice(graph, "layout", LAYOUTS, "horizontal")
    if re.search(r"\b(?:circular|circle|radial)\b|环形|圆形", instruction):
        layout = "circular"
    elif re.search(r"\bvertical(?:ly)?\b|top[ -]to[ -]bottom|竖向|纵向", instruction):
        layout = "vertical"
    elif re.search(r"\bhorizontal(?:ly)?\b|left[ -]to[ -]right|横向", instruction):
        layout = "horizontal"
    if not _layers(nodes, links):
        layout = "circular"
    return dict(nodes=nodes, edges=links, layout=layout)


def normalize(graph, instruction="", *, draft=False):
    """Apply presentation hints without letting a model rewrite supplied graph data."""
    if not isinstance(graph, dict):
        raise ValueError("Expected a graph object.")
    schema = CHART if "points" in graph else NETWORK
    if graph.keys() - schema["properties"].keys() or set(schema["required"]) - graph.keys():
        raise ValueError("Supply chart points or nodes and edges. Check the graph fields.")
    hint = instruction.casefold()
    color = _choice(graph, "color", tuple(COLORS), "blue")
    for name, zh in zip(COLORS, "蓝绿橙红紫"):
        if re.search(rf"\b{name}\b|{zh}色", hint):
            color = name
            break
    data = _chart(graph, hint, draft) if schema is CHART else _network(graph, hint)
    default = {"bar": "Bar chart", "line": "Line chart", "scatter": "Scatter plot"}
    title = _label(graph.get("title", default.get(data.get("type"), "Directed graph")), 110)
    return dict(title=title, color=color, **data)


def validate_request(data):
    if not isinstance(data, dict) or not data or data.keys() - INPUT["properties"].keys():
        raise ValueError("Supply a graph, an instruction, or both.")
    instruction = clean(data["instruction"], 600) if "instruction" in data else ""
    return dict(data, instruction=instruction)


INK, MUTED = "#20393d", "#50666c"


def _text_mark(text, x, y, width, size=20, color=INK, kind="text", height=None):
    return dict(type=kind, text=text, x=x, y=y, w=width, h=height or size*1.5, size=size, color=color)


def _line(points, color, weight):
    return dict(type="line", points=[v for pair in points for v in pair], color=color, weight=weight)


def _scale(values, start, end):
    """Nice decimal ticks and a linear mapping. Avoid binary rounding in tick labels."""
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


def _chart_marks(graph):
    kind, points = graph["type"], graph["points"]
    color = COLORS[graph["color"]]
    xs, ys = zip(*points)
    # Leave a separate row for labels below negative bars.
    negative_labels = kind == "bar" and graph["showValues"] and min(ys) < 0
    left, right, top, bottom = 124, 960, 156, 458 if negative_labels else 488
    y, ticks = _scale([*ys, 0] if kind == "bar" else ys, bottom, top)
    for tick in ticks:
        row = y(tick)
        yield _line([(left, row), (right, row)], "#829a9e" if tick == 0 else "#d4e1e3", 2 if tick == 0 else 1)
        yield _text_mark(_format(tick), 58, row, 108, 18, MUTED)
    if "yLabel" in graph:
        yield _text_mark(graph["yLabel"], 500, 95, 800, 21, MUTED)
    if "xLabel" in graph:
        yield _text_mark(graph["xLabel"], (left+right)/2, 568, 800, 21, MUTED)

    if kind == "bar" or isinstance(xs[0], str):
        # Bars treat x as a category, including when the category is a year.
        step = (right-left)/len(xs)
        positions = [left+step*(i+.5) for i in range(len(xs))]
        labels = zip(positions, xs)
    else:
        x, ticks = _scale(xs, left, right)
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
    if graph["layout"] == "circular":
        radius = max(1, len(nodes)/7)
        for i, node in enumerate(nodes):
            angle = 2*math.pi*i/len(nodes) - math.pi/2
            yield node["id"], 380*radius*math.cos(angle), 198*radius*math.sin(angle)
        return
    vertical = graph["layout"] == "vertical"
    ranks = _layers(nodes, edges)
    for i, rank in enumerate(ranks):
        for j, key in enumerate(rank):
            offset = j-(len(rank)-1)/2
            if vertical:
                yield key, offset*272, i*168
            else:
                yield key, i*max(314, 720/max(1, len(ranks)-1)), offset*148


def _network_marks(graph):
    positions = {key: (x, y) for key, x, y in _positions(graph)}
    nodes = graph["nodes"]
    indices = {node["id"]: i for i, node in enumerate(nodes)}
    xs, ys = zip(*positions.values())
    width = max(720, max(xs)-min(xs)+248)
    height = max(300, max(ys)-min(ys)+104)
    coords = {key: (round(x+(width-max(xs)-min(xs))/2, 2),
                    round(120+y+(height-max(ys)-min(ys))/2, 2))
              for key, (x, y) in positions.items()}
    marks = [_text_mark(graph["title"], width/2, 47, width-20, 36, kind="title")]
    for node in nodes:
        marks.append(_text_mark(node["label"], *coords[node["id"]], 208, 23,
                                COLORS[graph["color"]], kind="node", height=80))
    for edge in graph["edges"]:
        a, b = edge["source"], edge["target"]
        ax, ay = coords[a]
        bx, by = coords[b]
        dx, dy = bx-ax, by-ay
        # Route skip connections around intermediate ranks. Opposite arrows
        # in a cycle use separate lanes so neither arrowhead is hidden.
        via = []
        if graph["layout"] == "horizontal" and any(ax < x < bx for x, _ in coords.values()):
            via = [(ax+143, ay), (ax+143, 120), (bx-143, 120), (bx-143, by)]
        elif graph["layout"] == "vertical" and dy > 200:
            via = [(ax, ay+79), (8, ay+79), (8, by-79), (bx, by-79)]
        elif {"source": b, "target": a} in graph["edges"]:
            length = math.hypot(dx, dy)
            via = [((ax+bx)/2-45*dy/length, (ay+by)/2+45*dx/length)]
        marks.append(dict(type="link", a=indices[a], b=indices[b], color=MUTED,
                          via=[v for pair in via for v in pair]))
    return width, height+120, marks


def _svg_mark(mark, nodes):
    kind, color = mark["type"], mark["color"]
    if kind in ("line", "link"):
        if kind == "link":
            a, b = nodes[mark["a"]], nodes[mark["b"]]
            via = mark["via"]

            def border(node, x, y):
                dx, dy = x-node["x"], y-node["y"]
                t = 1/max(abs(dx)/(node["w"]/2+6), abs(dy)/(node["h"]/2+6))
                return [round(node["x"]+t*dx, 2), round(node["y"]+t*dy, 2)]

            start = border(a, *(via[:2] or [b["x"], b["y"]]))
            end = border(b, *(via[-2:] or [a["x"], a["y"]]))
            points = [*start, *via, *end]
            tip = ' marker-end="url(#arrow)"'
        else:
            points, tip = mark["points"], ""
        path = " ".join(map(str, points))
        return f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="{mark.get("weight", 3)}"{tip}/>'
    x, y, w, h = (mark[k] for k in ("x", "y", "w", "h"))
    if kind == "dot":
        return f'<circle cx="{x}" cy="{y}" r="{w/2}" fill="{color}" stroke="white" stroke-width="2"/>'
    shape = ""
    if kind in ("bar", "node"):
        rect = f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}"'
        if kind == "bar":
            return rect + f' fill="{color}"/>'
        shape = rect + f' rx="16" fill="white" stroke="{color}" stroke-width="3"/>'
        w -= 24
    # Constrain long labels in standalone SVG. The board has a canvas text
    # measurer and can also reflow labels after edits.
    label = mark["text"]
    units = sum(1 if unicodedata.east_asian_width(c) in "WF" else .62 for c in label)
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
        frame.extend(marks[first+total:first+total+count])
        yield frame, f"Plotted {count} of {total} values"


def draft_picture(graph, instruction):
    """A model can supply the first point before a line is ready to save."""
    graph = normalize(graph, instruction, draft=True)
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


def render(graph, instruction="", *, preview=None):
    """Return the editable source, board primitives and a standalone SVG."""
    return _render(normalize(graph, clean(instruction, 600, True)), preview)


def _render(graph, preview=None):
    if "points" in graph:
        width, height = 1020, 600
        marks = [_text_mark(graph["title"], width/2, 43, 980, 36, kind="title"), *_chart_marks(graph)]
    else:
        width, height, marks = _network_marks(graph)
    nodes = [m for m in marks if m["type"] == "node"]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-20 -20 {width+40} {height+40}" '
           'font-family="Segoe UI, sans-serif" font-weight="600" text-anchor="middle" '
           'stroke-linejoin="round" stroke-linecap="round">'
           f'<title>{escape(graph["title"])}</title><rect x="-20" y="-20" width="100%" height="100%" fill="white"/>')
    if nodes:
        svg += ('<defs><marker id="arrow" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto">'
                f'<path d="M0 0L5 3L0 6Z" fill="{MUTED}"/></marker></defs>')
    marks.sort(key=lambda mark: mark["type"] == "link", reverse=True)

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
    obj(type={"enum": ["node", "title", "text"]}, text=_text(110), size=COORD, **BOX),
    obj(type={"enum": ["dot", "bar"]}, **BOX),
    obj(type={"const": "line"}, points=_array(COORD, 4, MAX_POINTS*2), weight=COORD, color=TINT),
    obj(type={"const": "link"}, a=INDEX, b=INDEX, via=_array(COORD, 0, 8), color=TINT),
]}
OUTPUT = obj(graph=GRAPH, marks={"type": "array", "items": MARK}, svg={"type": "string"})
