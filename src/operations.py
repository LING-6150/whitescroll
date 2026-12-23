"""Shared automatic Draw / board Chat execution. No access to request prose here."""
from contextlib import closing, nullcontext
import json

from . import graphics
from .drawing_commands import INKS, SKETCH_REF, sketch_stroke
from .figures import FIGURES, InvalidFigure, array, fields, flag, fmt, number, require
from .planner import ART, clean, generated_json, visual_cards, visual_plan
from .plots import calculated_plot

MAX_MARKS = 64


def _circuit(args, paths, labels, closed):
    """Only independent series branches across one ideal source have a known current here."""
    positive, negative = paths[0][0], paths[0][-1]
    require(all(len(set(p)) == len(p) for p in paths), "Circuit routes cannot repeat components.")
    parts = set().union(*(set(p[1:-1]) for p in paths))
    require(positive != negative and not {positive,negative}.intersection(closed),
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
    loads = array(args.get("loads", list(resistance)), 1, 10)
    require(all(isinstance(k, str) and k in parts for k in loads) and len(set(loads)) == len(loads),
            "Supply distinct load IDs on the branches.")
    volts = number(args["volts"]) if "volts" in args else None
    require(volts is None or volts > 0, "Supply a positive source voltage.")
    labels[positive] = "+ "+labels[positive]
    labels[negative] = "− "+labels[negative]
    require(resistance.keys() <= set(loads), "Declare each resistance as a load.")
    for ids in branches:
        require(ids.intersection(loads), "Each branch needs a load. Short circuits are unsupported.")
    active = [ids for ids in branches if not (ids | leads).intersection(closed)]
    known = volts and set(loads) <= resistance.keys()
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


def network(op, title, args):
    if op == "network":
        fields(args, "labels links checks", "layout")
    else:
        fields(args, "labels routes blocked", "parallel" + (" volts ohms loads" if op == "circuit" else ""))
    require(isinstance(args["labels"], dict) and 2 <= len(args["labels"]) <= graphics.MAX_NODES,
            "Supply a label map for 2–12 distinct node IDs.")
    labels = {clean(k, 32): clean(v, 48) for k, v in args["labels"].items()}
    require(len(labels) == len(args["labels"]), "Node IDs must be unique.")
    graph = dict(title=title, blocked=[])
    if op == "network":
        edges = []
        for link in array(args["links"], 1, graphics.MAX_EDGES):
            a, b, *condition = array(link, 2, 3)
            edges.append(dict(source=a, target=b, **({"label": condition[0]} if condition else {})))
        graph.update(edges=edges, checks=args["checks"], layout=args.get("layout", "horizontal"))
    else:
        routes = array(args["routes"], 1, graphics.MAX_EDGES)
        blocked = array(args["blocked"], 0, len(labels))
        require(all(isinstance(k, str) and k in labels for k in blocked), "Blocked IDs must refer to nodes.")
        used = set()
        for path in routes:
            for key in array(path, 2, graphics.MAX_NODES):
                require(isinstance(key, str) and key in labels, "A route refers to an undeclared node ID.")
                used.add(key)
        require(used == labels.keys(), "Every labeled node must occur in a complete physical route.")
        checks = ["blockage"] if blocked else []
        if flag(args.get("parallel", False)):
            checks.append("parallel")
        if op == "circuit":
            _circuit(args, routes, labels, blocked)
        graph.update(paths=routes, checks=checks, blocked=blocked)
    graph["nodes"] = [dict(id=k, label=v) for k, v in labels.items()]
    return graphics.model_graph(graph)


def validate_drawing(drawing):
    """Check the bounded editable representation at rendering and MCP boundaries."""
    subjects = set()
    for stroke in array(drawing, 1, MAX_MARKS):
        require(isinstance(stroke, dict), "Expected a drawing mark.")
        kind = stroke.get("type")
        if kind == "link":
            fields(stroke, "type color from to")
            require(stroke["color"] in INKS and stroke["from"] != stroke["to"] and
                    all(isinstance(stroke[k], str) and stroke[k] in subjects for k in ("from", "to")),
                    "Invalid link endpoints.")
            continue
        if kind == "icon":
            fields(stroke, "type name points", "id")
            require(isinstance(stroke["name"], str) and stroke["name"] in ART, "Unknown illustration.")
        else:
            require(kind in ("text", "box", "circle", "line", "arrow"), "Unknown mark.")
            fields(stroke, "type color points", "text owner id cell" if kind == "text" else "id")
            require(stroke["color"] in INKS, "Unknown drawing color.")
        if kind == "text":
            clean(stroke.get("text"), 48)
            if "cell" in stroke:
                require(0 < number(stroke["cell"]) <= 900, "Invalid text width.")
        if "owner" in stroke:
            require(isinstance(stroke["owner"], str) and stroke["owner"] in subjects and "id" not in stroke,
                    "Unknown or cyclic label owner.")
        if "id" in stroke:
            key = stroke["id"]
            require(isinstance(key, str) and SKETCH_REF.fullmatch(key) and key not in subjects,
                    "Duplicate or invalid drawing ID.")
            subjects.add(key)
        p = array(stroke["points"], 2, 194)
        require(all(type(v) in (int, float) and 0 <= v <= (400 if i%2 else 900)
                    for i,v in enumerate(p)), "Invalid drawing coordinates.")
        x,y = p[:2]
        if kind == "circle":
            valid = len(p) == 3 and 0 < p[2] <= min(x, y, 900-x, 400-y)
        elif kind == "box":
            valid = len(p) == 4 and 0 < p[2] <= 900-x and 0 < p[3] <= 400-y
        elif kind == "icon":
            valid = len(p) == 3 and 16 <= p[2] <= 400
        elif kind == "text":
            valid = len(p) == 2
        else:
            valid = (len(p) >= 4 and len(p)%2 == 0 and (kind == "line" or len(p) == 4)
                     and any(p[i:i+2] != [x,y] for i in range(2,len(p),2)))
        require(valid, "Invalid or degenerate drawing mark.")
    require(any(s["type"] not in ("text", "link") for s in drawing), "Supply visible geometry.")
    return drawing


def sketch(args):
    fields(args, "commands")
    drawing, links = [], []
    for i, command in enumerate(array(args["commands"], 1, MAX_MARKS)):
        stroke = sketch_stroke(command)
        require(stroke, f"Invalid drawing command {i+1}. Check names and coordinates.")
        (links if stroke["type"] == "link" else drawing).append(stroke)
    return sorted(drawing, key=lambda s: "owner" in s) + links


def execute(value, *, chat=False, ramp=False):
    fields(value, "op title args")
    op, args = value["op"], value["args"]
    title = clean(value["title"], 110)
    require(isinstance(op, str) and isinstance(args, dict), "Use an operation name and an argument object.")
    if op == "answer" and chat:
        fields(args, "answer", "expand")
        return dict(answer=clean(args["answer"], 2500), expand=flag(args.get("expand", False)))
    if op == "motion" and chat and ramp:
        fields(args, "motion")
        require(args["motion"] in ("up", "down"), "Invalid direction.")
        return dict(answer="Review the new direction.", motion=args["motion"])
    if op == "cards" and not chat:
        fields(args, "layout items", "art icons")
        items = [dict(zip(("label", "detail"), array(row, 2, 2))) for row in array(args["items"], 2, 6)]
        return visual_cards(dict(args, title=title, items=items))
    if op == "image":
        fields(args, "")
        plan = {"image": True}
    elif op in ("flow", "network", "circuit"):
        plan = {"graphic": network(op, title, args)}
    elif op == "chart":
        fields(args, "type points", "color xLabel yLabel showValues")
        plan = {"graphic": graphics.model_graph(dict(args, title=title))}
    else:
        facts = ""
        if op in ("wave", "square", "rotary"):
            options = dict(args)
            if op == "wave":
                fields(args, "function initial cycles", "chinese")
                require(args["function"] in ("sin", "cos") and
                        number(options.pop("initial")) == int(args["function"] == "cos"),
                        "Check the function against its value at zero.")
            else:
                require("function" not in options, "Do not override the selected function.")
                options["function"] = op
            plot = calculated_plot(options)
            drawing, facts = plot["drawing"], plot["answer"]
        elif op == "sketch":
            drawing = sketch(args)
        elif op in FIGURES:
            drawing, facts = FIGURES[op](args)
        else:
            raise InvalidFigure("Choose a supported operation for this entry point.")
        validate_drawing(drawing)
        if chat:
            return dict(answer=facts or title, expand=True, drawing=drawing)
        return dict(title=title, drawing=drawing)
    if chat:
        return dict(answer="Review the proposed drawing before adding it to the board.", **plan)
    return plan


def _decode(raw, chat, ramp):
    value = generated_json(raw)
    if isinstance(value, dict) and "op" in value:
        return execute(value, chat=chat, ramp=ramp)
    # Accept previous-format clients during a rolling restart.
    if not chat and isinstance(value, dict) and isinstance(value.get("items"), list):
        if all(isinstance(row, list) and len(row) == 2 for row in value["items"]):
            value["items"] = [dict(zip(("label", "detail"), row)) for row in value["items"]]
        return visual_cards(value)
    plan = visual_plan(value)
    return dict(answer="Review the proposed drawing before adding it to the board.", **plan) if chat else plan


def generate(request, complete, *, chat=False, ramp=False, tick=None):
    """At most one fresh proposal after a validation failure. Never retry transport failures."""
    for attempt in range(2):
        pieces = []
        stream = complete(request)
        with closing(stream) if hasattr(stream, "close") else nullcontext():
            for token, timing in stream:
                if tick:
                    tick(token, timing)
                if token:
                    pieces.append(token)
        raw = "".join(pieces)
        try:
            # Older local servers and saved test streams can still send board tags.
            if chat and raw.lstrip().startswith(("[VISUAL]", "[DRAW]", "[EXPAND]", "[KEEP]")):
                from .classroom import generate_reply
                reader = generate_reply(iter([(raw, {})]), True, visuals=True, ramp_motion=ramp)
                while True:
                    try:
                        next(reader)
                    except StopIteration as done:
                        return done.value, attempt
            return _decode(raw, chat, ramp), attempt
        except (ValueError, TypeError, RecursionError, ArithmeticError) as exc:
            if isinstance(exc, (graphics.GraphError, InvalidFigure)):
                reason = str(exc)
            elif isinstance(exc, json.JSONDecodeError):
                reason = "Malformed JSON. Return exactly one object without tags or Markdown."
            else:
                reason = "Invalid operation arguments. Check types, lengths and references."
            if attempt:
                raise graphics.GraphError(reason) from None
            # Replace the last user message so history roles still alternate. No raw output is echoed.
            messages = request["messages"]
            last = dict(messages[-1], content=messages[-1]["content"] +
                        "\nValidation rejected your first proposal: " + reason +
                        " Re-read the original request and return a corrected complete operation.")
            request = dict(request, messages=[*messages[:-1], last])
