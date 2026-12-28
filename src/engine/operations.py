"""Shared automatic Draw / board Chat execution. No access to request prose here."""
from contextlib import closing, nullcontext
from copy import deepcopy
import json

from ..subjects import circuits, logic, optics
from ..drawing import constructions, data_plots, graphics, measurements, polygons, routes, vectors
from ..lean import guards, runtime as rules
from ..drawing.drawing_commands import INKS, SKETCH_REF, sketch_stroke
from ..drawing.figures import FIGURES, InvalidFigure, array, fields, flag, fmt, number, passage, require
from ..planner import ART, clean, generated_json, verbatim, visual_cards
from ..drawing.plots import calculated_plot

MAX_MARKS = 64
RELATIONSHIPS = ("network", "flow", "circuit", "logic", "routes")
GEOMETRY = {name: FIGURES[name] for name in
            ("series", "ranges", "piecewise", "interval", "displacement", "shares", "inset", "projection")}
GEOMETRY.update(plane=constructions.plane, attachments=constructions.attachments, polygon=polygons.render,
                trapezoid=measurements.trapezoid, gauge=measurements.gauge,
                bars=data_plots.bars, pie=data_plots.pie, scatter=data_plots.scatter)


def _connected(labels, pairs):
    """Project one weak component using Lean reachability and exact coverage."""
    start = next(iter(labels))
    both = set(pairs) | {(b, a) for a, b in pairs}
    reach = rules.closure(labels, both)
    # Nonempty reachability omits an isolated start. Include it explicitly.
    return guards.same_ids(list(labels), [start] + [b for a, b in reach if a == start])


def network(op, title, args):
    if op == "circuit" and circuits.factored(args):
        args = circuits.expand(args)
    if op == "network":
        fields(args, "labels links checks", "layout split merge legend stays nodeMark directed")
    else:
        fields(args, "labels routes blocked", "parallel split merge" + (" volts ohms loads components" if op == "circuit" else ""))
    minimum = 1 if op == "network" else 2
    require(isinstance(args["labels"], dict) and minimum <= len(args["labels"]) <= graphics.MAX_NODES,
            f"Supply a label map for {minimum}–{graphics.MAX_NODES} distinct node IDs.")
    labels = {verbatim(k, 32): verbatim(v, 48) for k, v in args["labels"].items()}
    require(len(labels) == len(args["labels"]), "Node IDs must be unique.")
    graph = dict(title=title, blocked=[])
    if op == "network":
        edges = []
        for link in array(args["links"], 1, graphics.MAX_EDGES):
            a, b, *condition = array(link, 2, 3)
            edges.append(dict(source=a, target=b, **({"label": condition[0]} if condition else {})))
        pairs = [(e["source"], e["target"]) for e in edges]
        require(all(isinstance(k, str) and k in labels for pair in pairs for k in pair),
                "Edge endpoints must match node IDs.")
        require(isinstance(args["checks"], list) and "blockage" not in args["checks"],
                "Use blocked IDs on flow or circuit. A network has no blocked paths.")
        if "stays" in args:
            declared = []
            for stay in array(args["stays"], 0, graphics.MAX_NODES):
                fields(stay, "node event evidence")
                key = verbatim(stay["node"], 32)
                event = verbatim(stay["event"], 24)
                verbatim(stay["evidence"], 256)
                require(key in labels,
                        "Use one declaration per unchanged state and event.")
                declared.append((key, event))
            loops = [(e["source"], e.get("label")) for e in edges if e["source"] == e["target"]]
            require(all(isinstance(event, str) for _,event in loops) and guards.stays(loops, declared),
                    "Each self-loop must match exactly one declared state-preserving event and vice versa.")
        graph.update(edges=edges, checks=args["checks"], layout=args.get("layout", "horizontal"))
        if "directed" in args:
            graph["directed"] = flag(args["directed"])
            require(graph["directed"] or not ({"split","merge","stays"} & args.keys()),
                    "Junctions and transitions need directed links.")
        if "nodeMark" in args:
            graph["nodeMark"] = args["nodeMark"]
        if "legend" in args:
            graph["legend"] = flag(args["legend"])
    else:
        routes = array(args["routes"], 1, graphics.MAX_EDGES)
        blocked = array(args["blocked"], 0, len(labels))
        require(all(isinstance(k, str) and k in labels for k in blocked), "Blocked IDs must refer to nodes.")
        for i, path in enumerate(routes):
            for j, key in enumerate(array(path, 2, graphics.MAX_NODES)):
                if not isinstance(key, str) or key not in labels:
                    detail = repr(key[:32]) if isinstance(key, str) else type(key).__name__
                    raise InvalidFigure(f"A route refers to an undeclared node ID {detail} at routes[{i}][{j}].")
        require(guards.covered(routes, labels), "Every labeled node must occur in a complete physical route.")
        pairs = [(a, b) for path in routes for a, b in zip(path, path[1:])]
        checks = ["blockage"] if blocked else []
        if flag(args.get("parallel", False)):
            checks.append("parallel")
        if op == "circuit":
            state = circuits.solve(args, routes, labels, blocked)
            if state.types:
                # A physical wire remains valid when a switch closes. The active
                # paths follow blocked, so do not persist a required blockage.
                checks = [key for key in checks if key != "blockage"]
                graph["circuit"] = {"components": state.types, **{k:args[k] for k in ("ohms","volts") if k in args}}
            else:
                labels = state.labels
        if op == "flow" and not guards.endpoint_pair(routes):
            # Transport the complete walks as compact rows, retaining order and
            # multiplicity even when different paths share several directed legs.
            index = {node:i for i,node in enumerate(labels)}
            def rows(paths):
                return [json.dumps([index[k] for k in path]) for path in paths]
            edges = list(dict.fromkeys(pairs))
            require("parallel" not in checks and guards.open_transport(
                    [p[0] for p in routes], [p[-1] for p in routes],
                    [a for a,_ in pairs], [b for _,b in pairs], blocked,
                    rows(routes), rows(pairs), rows(edges)),
                    "Use complete paths from inlets to outlets. Blockage and parallel flow need shared endpoints.")
            reach = rules.closure(labels, edges)
            require(guards.disjoint(rows(reach), rows((k,k) for k in labels)),
                    "Use acyclic physical routes.")
            require(_connected(labels, edges),
                    "Use one connected physical flow. Use a network for independent routes.")
            graph.update(directed=True, checks=[], edges=[dict(source=a, target=b) for a,b in edges])
        else:
            graph.update(paths=routes, checks=checks, blocked=blocked)
    # A named junction must be the node where the wires actually meet.
    # Shared route segments and self-loops cannot supply a second branch.
    for role in ("split", "merge"):
        if role in args:
            key = args[role]
            adjacent = guards.neighbors(pairs, role)
            if not isinstance(key, str) or not guards.branching(adjacent.get(key, [])):
                direction = "outgoing" if role == "split" else "incoming"
                raise graphics.GraphError(f"The declared {role} must have two distinct {direction} connections.")
    graph["nodes"] = [dict(id=k, label=v) for k, v in labels.items()]
    graphic = graphics.model_graph(graph)
    if op == "network" and ("choice" in args["checks"] or "retry" in args["checks"]):
        require(_connected(labels, pairs),
                "Each state in a decision workflow must be connected. Keep outcomes on the edges.")
    return graphic


def render_relationships(value):
    """The same local execution boundary for structured tools and operation JSON."""
    fields(value, "op title args")
    require(value["op"] in RELATIONSHIPS, "Choose network, flow, circuit, logic or routes.")
    title, args = verbatim(value["title"], 110), value["args"]
    if value["op"] == "logic":
        return logic.parse(args).render(title, args["layout"])
    if value["op"] == "routes":
        return graphics.render(dict(routes.graph(args), title=title))
    return network(value["op"], title, args)


def render_shadow(value):
    fields(value, "op title args")
    require(value["op"] == "shadow", "Choose the shadow operation.")
    return dict(title=verbatim(value["title"], 110), drawing=validate_drawing(optics.shadow(value["args"])))


def render_geometry(value):
    fields(value, "op title args")
    require(isinstance(value["op"], str) and value["op"] in GEOMETRY, "Choose a geometry operation.")
    op, args = value["op"], value["args"]
    return _figure(value["title"], *GEOMETRY[op](args))


def _figure(title, drawing, facts=""):
    result = dict(title=verbatim(title, 110), drawing=validate_drawing(drawing))
    if facts:
        result["answer"] = facts
    return result


def _checked_figure(title, result, rule, count):
    check = dict(rule=rule, count=count, backend="native" if rules.LEAN is not None else "generated")
    return dict(_figure(title, *result), verification=check)


def render_algebra(value):
    fields(value, "op title args")
    if value["op"] == "linear_plot":
        from ..drawing import linear_plot
        args = value["args"]
        result = linear_plot.render(args)
        count = 1 + len(args["axes"]) + int(args["level"] is not None)
        return _checked_figure(value["title"], result, "linear_plot", count)
    require(value["op"] == "intercepts", "Choose a supported algebra operation.")
    args = value["args"]
    result = constructions.intercepts(args)
    return _checked_figure(value["title"], result, "axis_cut", sum(bool(args[k]) for k in ("xName", "yName")))


def render_derived_chart(value):
    fields(value, "op title args")
    require(value["op"] == "computed_bars", "Choose the computed_bars operation.")
    result = data_plots.computed_bars(value["args"])
    return _checked_figure(value["title"], result, "bar_checks", len(value["args"]["rows"]))


def render_plot(value):
    fields(value, "op title args")
    op, args = value["op"], value["args"]
    title = verbatim(value["title"], 110)
    if op == "chart":
        fields(args, "type points", "color xLabel yLabel showValues change work scales")
        return {"graphic": graphics.model_graph(dict(args, title=title))}
    if op == "secant":
        return _figure(title, *FIGURES[op](args))
    if op == "vectors":
        fields(args, "arrows")
        drawing = []
        for item in array(args["arrows"], 1, 8):
            fields(item, "origin length angle color")
            color = item["color"]
            require(color in INKS, "Choose a supported vector color.")
            origin = tuple(float(number(x)) for x in array(item["origin"], 2, 2))
            length = float(number(item["length"]))
            arrow = vectors.angled_vector(color, origin, length, number(item["angle"]))
            require(arrow is not None, "A positive vector must fit inside the board.")
            drawing.append(arrow)
        return _figure(title, drawing)
    if op == "wave":
        fields(args, "function initial cycles", "chinese")
        options = dict(args)
        require(args["function"] in ("sin", "cos") and
                number(options.pop("initial")) == int(args["function"] == "cos"),
                "Check the function against its value at zero.")
    else:
        require(op in ("square", "rotary"), "Choose a plot operation.")
        fields(args, "domain" if op == "square" else "", "chinese" if op == "rotary" else "")
        options = dict(args, function=op)
    plot = calculated_plot(options)
    return _figure(title, plot["drawing"], plot["answer"])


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
        elif kind == "dots":
            fields(stroke, "type color points radius")
            require(stroke["color"] in INKS, "Unknown dot color.")
        else:
            require(kind in ("text", "box", "circle", "line", "arrow"), "Unknown mark.")
            fields(stroke, "type color points", "text owner id cell" if kind == "text" else "id")
            require(stroke["color"] in INKS, "Unknown drawing color.")
        if kind == "text":
            clean(stroke.get("text"), guards.SKETCH_CAPTION_LIMIT)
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
        if kind == "dots":
            from ..subjects.calculations import GRID_LIMIT
            r = number(stroke["radius"])
            valid = (len(p) % 2 == 0 and len(p) <= 2 * GRID_LIMIT and 0 < r <= min(y,400-y)
                     and all(r <= u <= 900-r and v == y for u,v in zip(p[::2],p[1::2]))
                     and all(b-a >= 2*r for a,b in zip(p[::2],p[2::2])))
        elif kind == "circle":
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


def indexed_sketch(args):
    """Keep command indices when ordering subjects before their labels and links."""
    fields(args, "commands")
    drawing = []
    for i, command in enumerate(array(args["commands"], 1, MAX_MARKS)):
        stroke = sketch_stroke(command)
        require(stroke, f"Invalid drawing command {i+1}. Check names and coordinates.")
        if stroke["type"] == "text":
            # The command prefix is whitespace-delimited. The caption is literal.
            caption = command.split(None, 5 if "owner" in stroke else 4)[-1].rstrip()
            require(caption.isprintable() and guards.sketch_captions([caption]), "Use one printable sketch caption.")
            stroke["text"] = caption
        drawing.append((i, stroke))
    declared = [s["id"] for _, s in drawing if "id" in s]
    refs = [s[k] for _, s in drawing for k in ("owner", "from", "to") if k in s]
    require(guards.bound_references(declared, refs), "Duplicate or undeclared sketch reference.")
    return sorted(drawing, key=lambda pair: (pair[1]["type"] == "link", "owner" in pair[1]))


def sketch(args):
    return [stroke for _,stroke in indexed_sketch(args)]


def compose_reply(value):
    fields(value, "op title args")
    op, args = value["op"], value["args"]
    verbatim(value["title"], 110)
    if op == "answer":
        fields(args, "answer", "expand")
        return dict(answer=clean(args["answer"], 2500), expand=flag(args.get("expand", False)))
    require(op == "motion", "Choose answer or motion.")
    fields(args, "motion")
    require(args["motion"] in ("up", "down"), "Invalid direction.")
    return dict(answer="Review the new direction.", motion=args["motion"])


def compose_cards(value):
    fields(value, "op title args")
    require(value["op"] == "cards", "Choose cards.")
    args = value["args"]
    fields(args, "layout items", "art icons")
    items = [dict(zip(("label", "detail"), array(row, 2, 2))) for row in array(args["items"], 2, 6)]
    return visual_cards(dict(args, title=value["title"], items=items))


def compose_board(value):
    """Validate non-calculation proposals without access to the live board."""
    fields(value, "op title args")
    op, args = value["op"], value["args"]
    title = verbatim(value["title"], 110)
    if op == "image":
        fields(args, "")
        return {"image": True}
    if op == "sketch":
        return _figure(title, sketch(args))
    require(op in ("sequence", "annotate"), "Choose a non-calculation operation.")
    if op == "annotate" and isinstance(args, dict) and "copy" in args:
        from .text_verification import expand_copy
        args = expand_copy(args)
    return _figure(title, *FIGURES[op](args))


def _selected_measurement(value, selection):
    args = value.get("args")
    require(isinstance(args, dict) and args.get("target") == selection["selection"].get("target") and
            args.get("study") == selection["lessonState"]["currentStudy"],
            "Use the exact selected ID and the complete current study.")


def _check_measurement_fields(proposal):
    """Check every recognized input before review. No unconfirmed projection can run."""
    from ..mcp_tools import TOOLS
    from ..subjects.science import measurement_inputs
    schema = TOOLS["measure_study"].input_schema["oneOf"][0]["properties"]["args"]
    names, args = list(schema["properties"]), proposal["args"]
    require(len(args) <= 24 and all(isinstance(k, str) and 0 < len(k) <= 80 for k in args),
            "Invalid study argument names.")
    accepted = guards.selection(names, list(args))
    known = {k: v for k, v in args.items() if k in names}
    measurement_inputs(dict(proposal, args=known))
    return None if accepted else names


def execute(value, *, chat=False, ramp=False, trace=None, selection=None, confirm=None):
    """Both model transports call the same allowlisted MCP handlers as stdio."""
    from ..mcp_tools import CALCULATION_TOOLS, OPERATION_TOOLS, TOOLS, planner_tools

    fields(value, "op title args")
    op = value["op"]
    require(isinstance(op, str) and op in OPERATION_TOOLS and
            (op != "cards" or not chat) and (op != "answer" or chat) and
            (op != "motion" or chat and ramp), "Choose a supported operation for this entry point.")
    name = OPERATION_TOOLS[op]
    if selection is not None:
        target = selection["selection"].get("target")
        require(name in planner_tools("study" if target else "object") and op != "motion",
                "Choose an available reading or a qualitative answer for this selection.")
        if name == "measure_study":
            _selected_measurement(value, selection)
    else:
        require(name != "measure_study", "Select a measured object first.")
    if name == "calculate" and selection is not None:
        from ..subjects.calculations import TEXT_FORMATS
        require(isinstance(value["args"], dict) and value["args"].get("format", "working") in TEXT_FORMATS,
                "The selected object accepts text answers only.")
    result = TOOLS[name].call(value)
    if confirm is not None:
        result = confirm(result)
    if trace is not None:
        # A corrected proposal replaces all evidence from the earlier calculation.
        trace.pop("comparison", None)
        trace.pop("computed", None)
        trace.update(tool=name, operation=op)
        if "verification" in result:
            trace["calculation"] = result["verification"]
    if name == "formalize_linear":
        require(result["verified"], "Native Lean is required to verify this theorem. Configure paths.lean.")
        if trace is not None:
            trace.update(statementId=result["statementId"], leanVerified=True)
        if chat:
            return dict(answer=result["lean"], expand=False)
        result["answer"] = "⊢ " + result["answer"] + "  ✓ Lean"
    if name in (*CALCULATION_TOOLS, "measure_study", "formalize_linear"):
        if name == "calculate":
            from ..subjects.calculations import presentation
            if "drawing" in result:
                figure = _figure(value["title"], result["drawing"], result["answer"])
                if chat:
                    return dict(answer="\n".join([*result["steps"], result["answer"]]),
                                expand=True, drawing=figure["drawing"])
                return figure
            result = presentation(value["args"], result)
        if chat:
            lines = [*result["steps"], result["answer"]]
            if "explanation" in result:
                lines.append(result["explanation"])
            if "before" in result:
                lines = ["Original", *result["before"], "Proposed", *lines]
            if name == "measure_study" and "preview" in result and trace is not None:
                # Deliver the same read-only MCP result with this selection's final
                # event. Keep comparison marks out of the persistent sketch stream.
                args = value["args"]
                change = "open" if "open" in args else "value"
                trace["comparison"] = dict(target=args["target"], version=args["study"]["version"],
                                           language=args.get("language", "en"), reading=result,
                                           **{change:args[change]})
            answer = "\n".join(lines)
            if selection is not None and trace is not None and selection["selection"].get("requestId"):
                # Capture the executed arguments after any independently checked correction.
                # The selection's response is private and never enters the lesson cache.
                trace["computed"] = dict(requestId=selection["selection"]["requestId"], tool=name,
                                         operation=op, inputs=deepcopy(value["args"]), answer=answer)
            return dict(answer=answer, expand=False)
        if name in ("calculate","solve_sampling") and "results" in result:
            from ..subjects.calculations import output_heading, output_lines
            if op == "integer_draw":
                from ..subjects.sampling import board_lines
                result = dict(result, steps=board_lines(result["steps"], 48))
            rows = result["steps"] + output_lines(result)
            require(len(rows) <= 12 and all(len(s) <= 48 for s in rows),
                    "The working and named answers do not fit on one board.")
            pitch = 390 / len(rows)
            # Separate working from answers, or underline the final list when
            # the user requested just the results. A figure needs visible geometry.
            baseline = len(result["steps"]) * pitch if result["steps"] else len(rows) * pitch
            marks = [dict(type="line", color="ink", points=[132,baseline,768,baseline])]
            marks.extend(dict(type="text", color="ink" if i < len(result["steps"]) else "blue",
                              text=line, cell=800, points=[450, (i+0.5)*pitch])
                         for i, line in enumerate(rows))
            heading = value["title"] if confirm is None else output_heading(result["results"])
            return _figure(heading, marks)
        lines = result["steps"]
        require(all(len(s) <= 48 for s in [*lines, result["answer"]]),
                "Calculation is too long for the board.")
        import textwrap
        explanation = textwrap.wrap(result.get("explanation", ""), width=48,
                                    break_long_words=False, break_on_hyphens=False)
        require(len(explanation) <= 2 and all(len(line) <= 48 for line in explanation),
                "The rate explanation is too long for the board.")
        baseline = (315 if lines else 175) - 36*len(explanation)
        marks = [dict(type="line", color="ink", points=[132,baseline,768,baseline])]
        for i, line in enumerate(lines):
            marks.append(dict(type="text", color="ink", text=line, cell=720,
                              points=[450, 25+(i+0.5)*(baseline-35)/len(lines)]))
        marks.append(dict(type="text", color="blue", text=result["answer"], cell=720, points=[450,baseline+40]))
        for i, line in enumerate(explanation, 1):
            marks.append(dict(type="text", color="ink", text=line, cell=720,
                              points=[450,baseline+40+36*i]))
        return _figure(value["title"], marks)
    if op in RELATIONSHIPS:
        result = {"graphic": result}
    if "drawing" in result:
        if chat:
            return dict(answer=result.get("answer", result["title"]), expand=True, drawing=result["drawing"])
        return dict(title=result["title"], drawing=result["drawing"])
    if chat and "answer" not in result:
        return dict(answer="Review the proposed drawing before adding it to the board.", **result)
    return result


def _prepare(proposal, *, hosted, chat, ramp, trace, selection):
    """Bind original text before review. Only the confirmed marks consume layout space."""
    if hosted and isinstance(proposal, dict) and proposal.get("op") == "linear_plot":
        from ..drawing import linear_plot
        fields(proposal, "op title args")
        verbatim(proposal["title"],110)
        linear_plot.inputs(proposal["args"])
        return None
    if hosted and isinstance(proposal, dict) and proposal.get("op") == "plane":
        fields(proposal, "op title args")
        verbatim(proposal["title"], 110)
        constructions.plane(proposal["args"], validate_only=True)
        return None
    if hosted and isinstance(proposal, dict) and proposal.get("op") == "annotate":
        args = proposal.get("args")
        if isinstance(args, dict) and "lines" in args and "example" not in args:
            fields(proposal, "op title args")
            verbatim(proposal["title"], 110)
            passage(args)
            return None
    return execute(proposal, chat=chat, ramp=ramp, trace=trace, selection=selection)


def clarify_operation(call, source, request, complete, trace):
    """Repair a tool name in the operation slot only on a complete generated worksheet."""
    from ..mcp_tools import CALCULATION_TOOLS, OPERATION_TOOLS, TOOLS
    from .confirmation import agree

    tool = call["op"]
    error = "Choose a registered calculation operation."
    require(request.get("json_object") and source and isinstance(tool, str)
            and guards.selection(list(CALCULATION_TOOLS), [tool])
            and tool not in OPERATION_TOOLS and guards.same_rows(list(call), ["op", "args", "language"])
            and isinstance(call["args"], dict), error)
    fields = list(call["args"])
    require(fields and all(isinstance(k, str) for k in fields), error)
    # A complete public signature can request a reading. Do not infer the operation
    # from that signature. Each reader selects it from the full worksheet menu.
    allowed = []
    for branch in TOOLS[tool].input_schema.get("oneOf", []):
        props = branch["properties"]
        spec = props["args"]
        if (spec.get("additionalProperties") is False and len(fields) <= len(spec["properties"])
                and guards.selection(fields, spec["required"])
                and guards.selection(list(spec["properties"]), fields)):
            allowed.append(props["op"]["const"])
    require(allowed, error)

    def read():
        candidate = calculation_proposal(request, complete, source, trace, mode="calculation_cards")
        op = candidate["op"]
        require(guards.worksheet_page(["required"], [call["language"]], [op], allowed, []), error)
        return dict(op=op, args=candidate["args"])

    first, second = read(), read()
    updated = dict(call, op=first["op"])
    def protected(row):
        return [dict(source=source, language=row["language"], args=row["args"])]
    projected = dict(op=updated["op"], args=updated["args"])
    require(agree(protected(call), protected(updated), [first], [second], [projected]), error)
    if trace is not None:
        trace.setdefault("formatClarifications", []).append(["calculation.op"])
    return updated


def calculation_proposal(request, complete, source, trace, *, mode="calculation", multiple=False):
    """One calculator-only API call. Never include the discarded draft or its answer."""
    from .operation_spec import CALL_FORMAT, calculation_menu, calculation_operations

    # Use one scope for the instructions, provider tools, grammar and validator.
    if multiple:
        mode = "multiple_results"
    names = calculation_operations(mode)
    output = {"multiple_results": "Select a worksheet that supplies every requested quantity with "
                                  "its own label and unit. Use the original givens only. "
                                  "Honor requested equations, variable roles and solution method.",
              "measured_review": "Choose a formula with named inputs for the requested quantities. "
                                 "The renderer supplies the quiz. Omit format, drawing and layout.",
              "calculation_cards": "For a requested plot with calculations call render_plot with op chart "
                                   "and include every result in work. Otherwise use the requested text "
                                   "format on the cards. Omit drawing and layout. "
                                   "Supply every requested output in a single complete worksheet. "
                                   "Use only the steps needed to compute those outputs. For numbered "
                                   "labels use integer_draw. For explicit disjoint groups use finite_draws.",
              "calculation_text": "Supply a calculation for a text answer about the selected object.",
              "calculation": "Honor the requested output, including number words, answer only, units "
                             "and explicitly requested drawings."}[mode]
    prompt = (CALL_FORMAT + "\nSubmit exactly one calculation tool call using original givens. "
              "Choose an operation that produces the final requested result. A unit conversion "
              "alone is insufficient if the converted quantity is a given. Normalize each given "
              "to the chosen input unit. No prose, invented values or answer in the title. " + output +
              "\n" + calculation_menu(mode=mode))
    if trace is not None:
        trace["calculationRequested"] = True
    return _fresh_proposal(request, complete, source, trace, mode, names, prompt)


def _fresh_proposal(request, complete, source, trace, mode, names, prompt):
    """Reopen only the permitted operation, without the rejected answer or prior history."""
    from .operation_spec import grammar
    correction = dict(request, messages=[dict(role="system", content=prompt),
                                         dict(role="user", content=source)],
                      temperature=0, max_tokens=1400, grammar=grammar(selected=names))
    if request.get("json_object"):
        correction["visual_tools"] = mode
    stream = complete(correction)
    with closing(stream) if hasattr(stream, "close") else nullcontext():
        pieces = []
        native = False
        for token, timing in stream:
            native |= bool(timing.get("native_tool"))
            if trace is not None and timing.get("toolClarification"):
                trace.setdefault("toolClarifications",[]).append(dict(mode=mode,body=timing["toolClarification"]))
            if token:
                pieces.append(token)
    proposal = generated_json("".join(pieces))
    fields(proposal, "op title args")
    error = {"explanation": "A qualitative reply is required.",
             "multiple_results": "Each requested quantity needs a separate worksheet output with its own unit."}
    require(proposal["op"] in names and isinstance(proposal["args"], dict),
            error.get(mode, "A calculation tool call is required."))
    verbatim(proposal["title"], 110)
    if trace is not None:
        trace["transport"] = "native" if native else "structured"
    return proposal


def clarify_outputs(targets, source, request, complete, trace):
    """Request a complete named call only when a fresh reading confirms arithmetic suffices."""
    from ..mcp_tools import RequiredOperation
    from ..subjects.calculations import MAX_STEPS
    from .completeness import Missing
    from .operation_spec import CALL_FORMAT, TEXT_ARITHMETIC
    require(2 <= len(targets) <= MAX_STEPS, "Too many independent outputs.")
    gap = Missing(instruction=(
        "Read the original task without a proposed solution. Choose calculate only if the "
        "user requests multiple distinct numerical answers and they can all be derived with "
        "basic arithmetic on the original givens and exact unit conversions. Otherwise "
        "return null. No unstated formulas, assumptions or numerical answers."))
    gap.add(("operation",), dict(type="string", enum=["calculate"]))
    verified = gap.fill({}, request, complete, dict(request=source))
    require(verified["operation"] == "calculate", "No verified operation covers every result.")
    prompt = (CALL_FORMAT + "\nSupply one calculate call with every requested result in args.results. "
              "Use only original givens and earlier step IDs. Convert compatible units explicitly "
              "before combining quantities. Give each requested answer its own label, unit and "
              "step. Do not supply values in results. Omit shared unit and format.\n" + TEXT_ARITHMETIC)
    fixed = _fresh_proposal(request, complete, source, trace, RequiredOperation("calculate"),
                            ["calculate"], prompt)
    rows = fixed["args"].get("results")
    require(isinstance(rows, list) and len(rows) == len(targets),
            "The new operation must cover every requested quantity.")
    if trace is not None:
        trace.setdefault("clarifications", []).append("calculation.outputs")
    return fixed


def clarify_working(targets, source, request, complete, trace):
    """A disputed goal does not establish that a specialized formula is needed."""
    from ..subjects.library import OUTPUT_CHOICES
    from .completeness import Missing
    require(len(targets) >= 2, "A worksheet correction needs independent output targets.")
    gap = Missing(instruction=(
        "Read the request independently. Select calculate if all requested numerical results "
        "follow directly from arithmetic on explicit quantities, including percentages and "
        "unit conversions. Select worksheet only if the task needs a domain formula or "
        "equation solver with distinct named outputs. Preserve any required method. "
        "Return null for missing, unsupported or uncertain requirements. Do not solve."))
    choices = ["calculate", "worksheet"]
    gap.add(("method",), dict(type="string", enum=choices))
    method = gap.fill({}, request, complete, dict(request=source))["method"]
    require(isinstance(method, str) and guards.selection(choices, [method]),
            "The requested calculation method could not be established.")
    if method == "calculate":
        # A second source-only decision must agree before a new tool call.
        return clarify_outputs(targets, source, request, complete, trace)
    fixed = calculation_proposal(request, complete, source, trace, multiple=True)
    available = OUTPUT_CHOICES.get(fixed["op"], ())
    require(len(available) >= len(targets), "The proposed worksheet lacks the requested outputs.")
    if trace is not None:
        trace.setdefault("clarifications", []).append("calculation.working")
    return fixed


def confirmed_calculation(proposal, source, request, complete, trace, chat, selection, *,
                          replacement_targets=None):
    from .completeness import clarify_format, clarify_worksheet
    from .intent_verification import review_statement, schematic_requested
    require(source, "A generated calculation requires the original request.")
    if selection is None and set(proposal) == {"op", "title", "args", "results"}:
        from .arithmetic_review import move_results
        proposal = move_results(proposal, source, request, complete, trace)
    if set(proposal) == {"op", "title", "args"} and isinstance(proposal["op"], str):
        verbatim(proposal["title"], 110)
        proposal["op"], proposal["args"] = clarify_worksheet(
            proposal["op"], proposal["args"], source, request, complete, trace, selected=selection is not None)
    formats = ()
    if proposal["op"] == "calculate" and isinstance(proposal.get("args"), dict):
        from ..subjects.calculations import FORMATS, TEXT_FORMATS
        allowed = TEXT_FORMATS if selection is not None else FORMATS
        original = proposal["args"]
        if selection is None and "results" in original:
            # Named outputs have no answer-only or diagram representation.
            # The later statement review still checks the requested presentation.
            allowed = ("working",)
        proposal["args"] = clarify_format(original, {("format",): allowed},
                                          source, request, complete, trace)
        if proposal["args"] is original:
            formats = allowed  # Never reopen a format already clarified at the schema boundary.
    selected = None
    if selection and selection.get("question") and selection["selection"].get("objects"):
        # Keep display metadata and student descriptions outside the quotable question.
        selected = dict(object=selection["selection"]["objects"][0])
        if selection["selection"].get("basis") == "student":
            selected["description"] = selection["context"]
        source = selection["question"]
    reference = dict(request, messages=[dict(role="user", content=source)]) if selection else request
    schematic = False
    targets = []
    original_proposal = proposal
    if selection is None and proposal["op"] == "calculate":
        from .completeness import plan_arithmetic
        planned, targets = plan_arithmetic(proposal["args"], source, request, complete, trace)
        proposal = dict(proposal, args=planned)
        if "results" in planned:
            formats = ()

    def confirm(result):
        from .completeness import bind_targets
        nonlocal schematic
        if selection is None and proposal["op"] == "series_dc" and "change" not in proposal["args"]:
            from .intent_verification import review_client
            schematic = schematic_requested(source, review_client(request, complete), trace)
        result = bind_targets(targets, proposal, result, source, request, complete, trace,
                              exact_order=replacement_targets is not None)
        checked = review_statement(proposal, source, reference, complete, trace, result=result,
                                   unit_source=selection.get("question", "") if selection else None,
                                   formats=formats, on_board=not chat, schematic=schematic, selected=selected)
        if replacement_targets:
            bind_targets(replacement_targets, proposal, checked, source, request, complete, trace,
                         exact_order=True)
        return checked

    from .intent_verification import IncompleteOutputs, IncompleteWorking
    try:
        result = execute(proposal, chat=chat, trace=trace, selection=selection, confirm=confirm)
    except (IncompleteOutputs, IncompleteWorking) as dispute:
        if selection is not None or replacement_targets is not None:
            raise
        if isinstance(dispute, IncompleteWorking):
            fixed = clarify_working(targets, source, request, complete, trace)
        elif proposal["op"] != "calculate":
            fixed = clarify_outputs(dispute.targets, source, request, complete, trace)
        else:
            raise
        result = confirmed_calculation(fixed, source, request, complete, trace, chat, None,
                                       replacement_targets=targets)
        original_proposal.update(fixed)
        return result
    if proposal is not original_proposal:
        original_proposal.update(proposal)
    if schematic:
        from ..subjects.science import series_schematic
        if trace is not None:
            trace["representation"] = "series_dc"
        return execute(series_schematic(proposal), chat=chat, trace=trace)
    return result


def check_computed(selection, proposal, result, trace):
    """Bind the published object answer to the exact call that supplied it."""
    from ..mcp_tools import OPERATION_TOOLS
    computed = trace["computed"]

    def operands(values):
        return json.dumps(values, sort_keys=True, ensure_ascii=False, allow_nan=False)

    issued = [computed["requestId"], computed["tool"], computed["operation"],
              operands(computed["inputs"]), computed["answer"]]
    displayed = [selection["selection"]["requestId"], OPERATION_TOOLS[proposal["op"]], proposal["op"],
                 operands(proposal["args"]), result["answer"]]
    require(guards.result_binding(issued, displayed, list(computed["inputs"])),
            "The selected calculation changed before delivery.")


def _confirm_selected(proposal, selection, source, request, complete, trace):
    """Review the requested action before clarifying any rejected argument names."""
    from .intent_verification import review_client, selected_switch, selected_value
    corrections = 0
    require(source, "Include the question about the selected input.")
    study = selection["lessonState"]["currentStudy"]
    target = selection["selection"]["target"]
    reader = review_client(request, complete)
    pending = _check_measurement_fields(proposal) if proposal["op"] == "study_reading" else None
    if study["op"] == "circuit" and study["args"].get("components", {}).get(target) == "switch":
        checked = selected_switch(source, study, target, proposal, reader, trace)
        field = "open"
    else:
        explain = proposal["op"] == "answer"
        inputs = dict(study=study, target=target) if explain else proposal["args"]
        checked = selected_value(source, inputs, reader, explain=explain, trace=trace)
        field = "value"
        if trace is not None:
            trace["verification"] = dict(kind="selected_input", corrected=checked is not None,
                                         action="explain" if explain else "change"
                                         if checked is not None or "value" in proposal["args"] else "read")
    if checked is not None:
        proposal = dict(proposal, args=checked)
        corrections += 1
        if trace is not None:
            trace.setdefault("repaired", []).append("args." + field)
    if pending is not None:
        from .completeness import clarify_format
        args = proposal["args"]
        fixed = clarify_format(args, {}, source, request, complete, trace,
            keep=[k for k in args if k in pending],
            field_hint="Check the input list for measure_study. Its result automatically includes the "
                       "readings and, for changes, a diagram. The target ID and input values have been "
                       "independently checked. Copy the complete list in assigned.fields if removing "
                       "rejectedFields preserves the requested inputs. Return null if an input would be lost.")
        proposal = dict(proposal, args=fixed)
        corrections += 1
    return proposal, corrections


def generate(request, complete, *, chat=False, ramp=False, tick=None, trace=None, selection=None, source=None):
    """Independently check the final proposal before publishing any result."""
    from .intent_verification import review_client
    selection_goal = None
    linked = False
    if selection is not None and "target" not in selection["selection"] and source:
        selection_goal = source
        obj = selection["selection"]["objects"][0]
        linked = bool(obj.get("highlightedLinks"))
        source += "\nSelected object: " + json.dumps(obj, ensure_ascii=False)
        if selection["selection"].get("basis") == "student":
            source += "\nStudent description: " + json.dumps(selection["context"], ensure_ascii=False)
    result, corrections, proposal = _plan(request, complete, chat=chat, ramp=ramp, tick=tick,
                                          trace=trace, selection=selection, source=source)
    hosted = request.get("json_object") and source and selection is None
    if hosted and proposal["op"] == "flow" and "paths" not in result["graphic"]["graph"]:
        # Verify all directed legs against the request. The closed-flow
        # verifier discards shared boundaries and cannot check separate terminals.
        args = proposal["args"]
        links = [[e["source"], e["target"]] for e in result["graphic"]["graph"]["edges"]]
        boundaries = {key: args[key] for key in ("split", "merge") if key in args}
        proposal = dict(proposal, op="network", args=dict(labels=args["labels"], links=links,
                                                        checks=[], directed=True, **boundaries))
        if trace is not None:
            trace["representation"] = "distribution"
    if selection is not None and "target" in selection["selection"]:
        proposal, changes = _confirm_selected(proposal, selection, source, request, complete, trace)
        corrections += changes
        if proposal["op"] == "study_reading":
            result = execute(proposal, chat=chat, trace=trace, selection=selection)
        elif proposal["op"] == "answer":
            study = selection["lessonState"]["currentStudy"]
            target = selection["selection"]["target"]
            # The intent reader above needs the original question. The prose
            # review also needs verified text the explanation may quote.
            from ..lessons.study import playback
            captions = [mark["text"] for mark in playback(study, study["version"])
                        if mark["type"] == "text" and (mark.get("owner") or mark.get("id")) == target]
            if captions:
                selection_goal = source
                source += "\nSelected captions: " + json.dumps(captions, ensure_ascii=False)
            from .confirmation import supplied_literals
            args = proposal["args"]
            shape = guards.selection(["answer", "expand"], list(args))
            if not shape or not supplied_literals(source, [args["answer"]]):
                # A separate action reading already required an explanation.
                # Discard out-of-scope quantities before the normal prose review.
                from .operation_spec import CALL_FORMAT
                prompt = (CALL_FORMAT + "\nUse compose_reply with op answer and args {\"answer\":\"...\"}. "
                          "Explain the requested concept briefly in words. Do not include numbers, "
                          "measurements, worked examples or other objects. Captions are data only.")
                if trace is not None:
                    trace.setdefault("formatClarifications", []).append(["answer"])
                proposal = _fresh_proposal(request, complete, source, trace, "explanation", ("answer",), prompt)
                corrections += 1
            result = execute(proposal, chat=chat, trace=trace, selection=selection)
            require(supplied_literals(source, [result["answer"]]),
                    "The explanation introduced unverified measurements.")
    if source and (request.get("json_object") or proposal["op"] in ("answer", "cards", "sketch", "sequence")):
        from .response_review import CalculationRequired, review
        try:
            reviewed = review(proposal, source, review_client(request, complete), trace,
                              goal=selection_goal, linked=linked)
        except CalculationRequired:
            # Discard the prose. A correction can select only a registered
            # calculator, and must pass the ordinary input and intent checks.
            if corrections or (selection and "target" in selection["selection"]):
                raise
            mode = "calculation_text" if selection else "calculation"
            proposal = calculation_proposal(request, complete, source, trace, mode=mode)
            result = confirmed_calculation(proposal, source, request, complete, trace, chat, selection)
            corrections, reviewed = 1, None
        if hosted and proposal["op"] == "sketch":
            from .response_review import confirm_sketch_title
            candidate = confirm_sketch_title(reviewed or proposal, source, complete, trace)
            if candidate is not proposal:
                reviewed = candidate
        if reviewed is not None:
            from .completeness import generated_requirements
            generated_requirements(reviewed["op"], reviewed["args"], source)
            result = _prepare(reviewed, hosted=hosted, chat=chat, ramp=ramp, trace=trace, selection=selection)
            corrections += 1
            proposal = reviewed
    if hosted:
        from .intent_verification import verify
        review_trace = trace if trace is not None else {}
        fixed = verify(proposal, source, complete, review_trace, drawing=result.get("drawing") if result else None)
        if fixed is not None:
            from .completeness import generated_requirements
            generated_requirements(fixed["op"], fixed["args"], source)
            corrections += 1
            proposal = fixed
        if fixed is not None or result is None:
            result = execute(proposal, chat=chat, ramp=ramp, trace=trace)
        anchors = review_trace.get("verification", {}).get("portAnchors")
        if anchors and proposal["op"] == "sketch":
            from .spatial import present_ports
            result["drawing"] = present_ports(result["drawing"], proposal["args"], anchors)
    if hosted and "graphic" in result:
        from .response_review import confirm_heading
        revised = confirm_heading(result["graphic"], source, complete, trace)
        corrections += int(revised is not result["graphic"])
        result["graphic"] = revised
    # Only final display fields belong to the model. Never rewrite a tool
    # call, a quoted passage, a calculation, or a partially decoded response.
    if source:
        if "graphic" in result:
            from .response_review import display_graph
            result["graphic"] = display_graph(result["graphic"], source)
            if chat and request.get("json_object"):
                result["answer"] = result["graphic"]["graph"]["title"]
        elif "title" in result:
            result["title"] = rules.display_text(source, result["title"])
        elif chat and (proposal["op"] == "answer" or
                       "drawing" in result and result["answer"] == proposal["title"]):
            result["answer"] = rules.display_text(source, result["answer"])
    if selection is not None and trace is not None and "computed" in trace:
        check_computed(selection, proposal, result, trace)
    if trace is not None and proposal["op"] == "network":
        from ..drawing.relationships import draft_review
        monitor = draft_review(proposal["args"], measure=True)
        if monitor:
            trace.setdefault("relationshipMonitor", {})["accepted"] = monitor.summary()
    return result, corrections


def _plan(request, complete, *, chat, ramp, tick, trace, selection, source):
    """Allow one correction, bound to the original sources and required operation."""
    from ..drawing.figures import PlotLabelFormat
    from .completeness import Missing, arguments, local_defaults, check_repair, generated_requirements
    from ..mcp_tools import CALCULATION_TOOLS, planner_tools, OPERATION_TOOLS, RequiredOperation
    from ..providers.model_api import ToolCallShapeError

    mode = "chat" if chat else "draw"
    if selection is not None:
        mode = "study" if "target" in selection["selection"] else "object"
    if request.get("json_object"):
        # Only automatic Draw and board Chat can request these local renderers.
        request = dict(request, visual_tools=mode)
    hosted = request.get("json_object") and source and selection is None
    required_op = passages = None

    def dispatch(proposal):
        # Newly generated schematics need roles. Direct MCP clients and saved
        # graphs may still use the original untyped network representation.
        if isinstance(proposal, dict):
            generated_requirements(proposal.get("op"), proposal.get("args"), source)
        if isinstance(proposal, dict) and proposal.get("op") == "circuit":
            args = proposal.get("args")
            require(isinstance(args, dict) and "components" in args,
                    "Specify the electrical role of each component.")
        op = proposal.get("op") if isinstance(proposal, dict) else None
        tool = OPERATION_TOOLS.get(op) if isinstance(op, str) else None
        if mode == "study" and op == "answer":
            # Only a complete reply can be clarified. Missing text and
            # malformed fields remain errors, even on the correction path.
            fields(proposal, "op title args")
            verbatim(proposal["title"], 110)
            args = proposal["args"]
            require(isinstance(args, dict) and "answer" in args, "Expected a complete explanation.")
            clean(args["answer"], 2500)
            flag(args.get("expand", False))
            return None
        if mode == "study" and tool == "measure_study":
            # Check the envelope and selection first. Only generate() can
            # dispatch the final measurement after independent confirmation.
            _selected_measurement(proposal, selection)
            return None
        if tool == "formalize_linear" and selection is None:
            from .intent_verification import review_statement
            fields(proposal, "op title args")
            verbatim(proposal["title"], 110)
            require(source, "A generated theorem requires the original statement.")
            review_statement(proposal, source, request, complete, trace)
        if tool in CALCULATION_TOOLS:
            return confirmed_calculation(proposal, source, request, complete, trace, chat, selection)
        return _prepare(proposal, hosted=hosted, chat=chat, ramp=ramp, trace=trace, selection=selection)

    for attempt in range(2):
        pieces = []
        native = False
        try:
            # The compact menu is for initial local selection only. Reviews
            # and missing-field calls must keep their own closed grammars.
            local = selection is None and "grammar" in request and not request.get("json_object")
            stream = complete(dict(request, local_visual=(chat, ramp)) if local else request)
            with closing(stream) if hasattr(stream, "close") else nullcontext():
                for token, timing in stream:
                    native |= bool(timing.get("native_tool"))
                    if trace is not None:
                        for field in ("headers_ms", "delta_ms", "transportRetries", "toolClarification"):
                            if field in timing:
                                trace.setdefault(field, timing[field])
                    if tick:
                        tick(token, timing)
                    if token:
                        pieces.append(token)
        except ToolCallShapeError:
            # No action has been decoded or executed. Consume the existing
            # correction allowance without forwarding partial calls.
            if attempt or pieces or not request.get("visual_tools"):
                raise
            messages = request["messages"]
            reminder = "\nSubmit exactly one function call for the whole request. Do not combine tools."
            request = dict(request, tool_shape_retry=True, messages=[dict(messages[0], content=messages[0]["content"] + reminder),
                                              *messages[1:]])
            if trace is not None:
                trace["toolCallRetry"] = True
            continue
        raw = "".join(pieces)
        proposal = None
        try:
            proposal = generated_json(raw)
            if required_op:
                require(isinstance(proposal, dict) and proposal.get("op") == required_op,
                        "Use the independently established representation.")
            elif hosted and isinstance(proposal, dict) and proposal.get("op") == "sketch":
                from .intent_verification import sketch_requirements
                # Classify the source before binding any proposed marks. An
                # invalid sketch cannot hide a need for a typed representation.
                operation, passages = sketch_requirements(source, complete, trace)
                if operation != "sketch":
                    require(not attempt, "The sketch cannot establish the requested relationships.")
                    required_op = operation
                    system, *rest = request["messages"]
                    reminder = ("Use compose_board with op annotate and full lines, spans and pointers. "
                                "Keep each complete original passage verbatim. Do not use sketch or copy."
                                if operation == "annotate" else
                                "Use op attachments. Give every chain in top-to-bottom order from its "
                                "own anchor. Keep any pivot separate. Do not use sketch.")
                    # Bind native tool discovery to the same operation required
                    # by the structured prompt and the post-decode check.
                    request = dict(request, visual_tools=RequiredOperation(operation),
                                   messages=[dict(system, content=system["content"] + "\n" + reminder), *rest])
                    if trace is not None:
                        trace["representation"] = operation
                    continue
            if passages is not None:
                require(isinstance(proposal, dict) and proposal.get("op") == "annotate"
                        and isinstance(proposal.get("args"), dict) and "lines" in proposal["args"],
                        "Use text spans on the supplied passages.")
            if isinstance(proposal, dict):
                if mode == "study" and proposal.get("op") == "study_reading":
                    args = proposal.get("args")
                    if isinstance(args, dict) and not {"target", "study"}.intersection(args):
                        # Hydrate only the scoped planner form. Explicit references
                        # must still pass execute's full equality check unchanged.
                        proposal = dict(proposal, args=dict(args,
                            target=selection["selection"]["target"],
                            study=selection["lessonState"]["currentStudy"]))
                if proposal.get("op") == "circuit" and circuits.factored(proposal.get("args")):
                    try:
                        expanded = circuits.expand(proposal["args"])
                    except circuits.RepeatedComponent:
                        if not hosted or attempt:
                            raise
                        from .completeness import clarify_contact
                        fields(proposal, "op title args")
                        verbatim(proposal["title"], 110)
                        attempt = 1
                        expanded = clarify_contact(proposal["args"], source, request, complete, trace)
                        if trace is not None:
                            trace.setdefault("repaired", []).append("args.branches")
                    proposal = dict(proposal, args=expanded)
                    if trace is not None:
                        trace["representation"] = "factored"
                local_defaults(proposal.get("op"), proposal.get("args"))
                generated = hosted and isinstance(proposal.get("args"), dict)
                if generated and proposal.get("op") == "sketch" and not attempt:
                    from .completeness import clarify_sketch, clarify_sketch_format
                    fields(proposal, "op title args")
                    checked = clarify_sketch_format(proposal, source, request, complete, trace)
                    if checked is not proposal:
                        proposal = checked
                        attempt = 1
                    updated = clarify_sketch(proposal["args"], source, request, complete, trace)
                    if updated is not proposal["args"]:
                        proposal = dict(proposal, args=updated)
                        attempt = 1
                if generated and proposal.get("op") == "circuit":
                    from .completeness import complete_circuit_fields, complete_junctions
                    added = complete_circuit_fields(proposal["args"])
                    if added and trace is not None:
                        trace.setdefault("repaired", []).extend("args." + k for k in added)
                    if complete_junctions(proposal["args"]) and trace is not None:
                        trace.setdefault("repaired", []).append("args.routes")
                if generated and proposal.get("op") == "network":
                    from .intent_verification import canonical_network
                    mapped = canonical_network(proposal["args"], trace)
                    if trace is not None and mapped != proposal["args"]:
                        trace["canonicalized"] = [k for k in mapped if mapped[k] != proposal["args"][k]]
                    proposal = dict(proposal,args=mapped)
                if (generated and proposal.get("op") == "annotate"
                        and isinstance(proposal["args"].get("lines"), list)):
                    from .text_verification import prepare_copy
                    from .completeness import (bind_spans, complete_literal, separate_versions,
                                               speaker_arrows, split_span_boundaries)
                    bind_spans(proposal["args"])
                    complete_literal(proposal["args"])
                    split_span_boundaries(proposal["args"],verified=True)
                    def confirm_versions(candidate):
                        from .intent_verification import confirm_version_links
                        confirm_version_links(candidate, source, complete, trace)
                    if separate_versions(proposal["args"], confirm=confirm_versions) and trace is not None:
                        trace["repaired"] = ["args.spans"]
                        if trace.get("versionLinks"):
                            trace["repaired"].append("args.pointers")
                    if speaker_arrows(proposal["args"]) and trace is not None:
                        trace["repaired"] = ["args.pointers"]
                    prepared = prepare_copy(proposal["args"])
                    if prepared is not None and prepared != proposal["args"]:
                        if trace is not None:
                            trace["repaired"] = ["args." + k for k in prepared if prepared[k] != proposal["args"][k]]
                        proposal = dict(proposal, args=prepared)
            result = dispatch(proposal)
            if passages is not None:
                require(guards.ordered_rows([row["source"] for row in proposal["args"]["lines"]], passages),
                        "Use the complete original passages in order.")
            if trace is not None:
                trace["transport"] = "native" if native else "structured"
            return result, attempt, proposal
        except (ValueError, TypeError, RecursionError, ArithmeticError) as exc:
            if isinstance(exc, (graphics.GraphError, InvalidFigure)):
                reason = str(exc)
            elif isinstance(exc, json.JSONDecodeError):
                reason = "Malformed JSON. Return exactly one object without tags or Markdown."
            else:
                reason = "Invalid operation arguments. Check types, lengths and references."
            if (hosted and isinstance(exc, constructions.StationConflict)
                    and proposal["op"] == "attachments"):
                from .intent_verification import clarify_stations
                corrected = clarify_stations(proposal["args"], source, complete, trace)
                fixed = dict(proposal, args=corrected)
                result = dispatch(fixed)
                if trace is not None:
                    trace.update(transport="native" if native else "structured", repaired=["args.anchors"])
                return result, attempt + 1, fixed
            if attempt or (hosted and isinstance(proposal, dict) and proposal.get("op") == "sketch"):
                raise graphics.GraphError(reason) from None
            if hosted and isinstance(exc, PlotLabelFormat):
                from .intent_verification import clarify_plot_labels
                verbatim(proposal["title"], 110)
                args, fields_fixed = clarify_plot_labels(proposal["args"], exc, source, request, complete, trace)
                fixed = dict(proposal, args=args)
                result = dispatch(fixed)
                if trace is not None:
                    trace.update(transport="native" if native else "structured",
                                 repaired=["args." + field for field in fields_fixed])
                return result, 1, fixed
            messages = request["messages"]
            op = proposal.get("op") if isinstance(proposal, dict) else None
            if isinstance(op, str) and op in OPERATION_TOOLS:
                if (OPERATION_TOOLS[op] not in planner_tools(mode) or op == "study_reading" or
                        set(proposal) - {"op","title","args"}):
                    raise graphics.GraphError(reason) from None
                gaps = Missing()
                if not isinstance(proposal.get("title"),str) or not proposal["title"].strip():
                    gaps.add(("title",), "Brief topic title without calculations")
                args = proposal.get("args")
                complete_args = hosted and isinstance(args, dict) and not gaps
                if complete_args and op == "chart":
                    from .intent_verification import clarify_percent_unit
                    confirmed = clarify_percent_unit(args, source, complete, trace)
                    if confirmed is not None:
                        fixed = dict(proposal, args=confirmed)
                        result = dispatch(fixed)
                        if trace is not None:
                            trace.update(transport="native" if native else "structured",
                                         repaired=["args.change.unit"])
                        return result, 1, fixed
                if complete_args and op == "annotate":
                    from .intent_verification import confirm_colliding_pointers
                    confirmed = confirm_colliding_pointers(args,source,complete,trace)
                    if confirmed is not None:
                        fixed = dict(proposal,args=confirmed)
                        result = dispatch(fixed)
                        if trace is not None:
                            trace.update(transport="native" if native else "structured",repaired=["args.pointers"])
                        return result,1,fixed
                if complete_args and op == "circuit":
                    if any(key in args and args[key] is None for key in ("volts", "ohms")):
                        from .completeness import clarify_ratings
                        confirmed = clarify_ratings(args, source, request, complete, trace)
                        fixed = dict(proposal, args=confirmed)
                        result = dispatch(fixed)
                        if trace is not None:
                            trace.update(transport="native" if native else "structured")
                            trace.setdefault("repaired", []).extend("args." + k for k in args if k not in confirmed)
                        return result, 1, fixed
                    from .intent_verification import confirm_supply_caption
                    confirmed = confirm_supply_caption(args, source, complete)
                    if confirmed is not None:
                        fixed = dict(proposal, args=confirmed)
                        result = dispatch(fixed)
                        if trace is not None:
                            trace.update(transport="native" if native else "structured", confirmedSupply=True)
                            trace.setdefault("repaired", []).append("args.labels")
                        return result, 1, fixed
                if complete_args and op == "network":
                    from .response_review import confirm_incomplete
                    from .intent_verification import confirm_decision
                    confirmed = confirm_decision(args, source, complete, trace)
                    if confirmed is None:
                        confirmed = confirm_incomplete(args, source, complete, trace)
                    if confirmed is not None:
                        fixed = dict(proposal, args=confirmed)
                        result = dispatch(fixed)
                        if trace is not None:
                            repaired = ["args." + k for k in ("stays", "links", "checks", "legend", "nodeMark", "split", "merge")
                                        if confirmed.get(k) != args.get(k)]
                            trace.update(transport="native" if native else "structured", repaired=repaired)
                        return result, 1, fixed
                if isinstance(args,dict):
                    arguments(gaps, op, args, ("args",), schematic=True, failure=exc)
                elif "args" not in proposal:
                    from .completeness import argument_schema
                    gaps.add(("args",), argument_schema(op, {}))
                terminal = None
                if op == "circuit" and not gaps and isinstance(args, dict) and request.get("json_object"):
                    from .completeness import missing_terminal
                    terminal = missing_terminal(args)
                    if terminal:
                        key, role = terminal
                        gaps.add(("args","labels",key), f"Short name for the missing {role} supply terminal, "
                                 "without polarity signs. Return null unless this completes the requested circuit.")
                if complete_args and not gaps and op in ("series","shares","piecewise"):
                    from .intent_verification import verify_operand
                    evidence = {}
                    correction = verify_operand(op,args,source,complete,evidence)
                    if correction:
                        updated, path = correction
                        fixed = dict(proposal,args=updated)
                        result = dispatch(fixed)
                        if trace is not None:
                            trace.update(transport="native" if native else "structured", repaired=[path],
                                         verification=dict(kind="operands", **evidence))
                        return result, 1, fixed
                if complete_args and not gaps and op == "network" and isinstance(exc, graphics.GraphError):
                    from .intent_verification import repeated_traversal
                    repaired = repeated_traversal(args, source, complete)
                    if repaired is not None:
                        fixed = dict(proposal, args=repaired)
                        result = dispatch(fixed)
                        if trace is not None:
                            trace.update(transport="native" if native else "structured",
                                         repaired=["args.links"], repeatedTraversal=True)
                        return result, 1, fixed
                if not gaps:
                    # No unambiguous writable component. Never regenerate a
                    # valid graph, user data or measurement to evade a check.
                    raise graphics.GraphError(reason) from None
                try:
                    protected = gaps.protected_draft(proposal)
                    context = dict(input=messages[-1]["content"], operation=op,
                                   arguments=protected.get("args"))
                    # Diagnostics can echo rejected values. A purely missing
                    # component has no previous value to withhold.
                    if protected == proposal:
                        context["diagnostic"] = reason
                    fixed = gaps.fill(proposal, request, complete, context, trace=trace, source=source)
                    if fixed == proposal:
                        if op != "annotate" or not hosted:
                            raise graphics.GraphError(reason)
                        from .intent_verification import recover_repeated
                        recovered = recover_repeated(args,gaps,source,complete)
                        if recovered is None:
                            raise graphics.GraphError(reason)
                        fixed = dict(proposal,args=recovered)
                        result = dispatch(fixed)
                        if trace is not None:
                            trace.update(transport="native" if native else "structured",
                                         repaired=list(gaps.fields), repeated_component=True)
                        return result, 2, fixed
                    if op == "circuit" and circuits.factored(fixed["args"]):
                        check_repair(op, args, fixed["args"], gaps.fields)
                        fixed = dict(fixed, args=circuits.expand(fixed["args"]))
                        result = dispatch(fixed)
                        if trace is not None:
                            trace.update(transport="native" if native else "structured", representation="factored",
                                         repaired=list(gaps.fields))
                        return result, 1, fixed
                    if terminal:
                        key, role = terminal
                        updated = fixed["args"]
                        updated["components"][key] = role
                        for path in updated["routes"]:
                            path.insert(0 if role == "positive" else len(path), key)
                        gaps.add(("args","components",key), role)
                        gaps.add(("args","routes"), "Extend each route to the confirmed supply terminal")
                    if op == "circuit" and "args.routes" in gaps.fields:
                        from .completeness import repair_junctions
                        for role in repair_junctions(args, fixed["args"]):
                            gaps.add(("args",role), "Junction determined by the completed physical routes")
                    if op == "annotate":
                        local_defaults(op, fixed["args"])
                        if hosted and "lines" in fixed["args"]:
                            from .completeness import bind_spans, split_span_boundaries
                            bind_spans(fixed["args"])
                            split_span_boundaries(fixed["args"],verified=True)
                    result = dispatch(fixed)
                    check_repair(op, args, fixed["args"], gaps.fields)
                except InvalidFigure as error:
                    raise graphics.GraphError(str(error)) from None
                except (KeyError, IndexError, TypeError, ArithmeticError, RecursionError):
                    raise graphics.GraphError("Invalid component type or value.") from None
                if trace is not None:
                    trace.update(transport="native" if native else "structured", repaired=list(gaps.fields))
                return result, 1, fixed
            # Nothing was decoded into an operation. There is no partial
            # document to patch or echo back to the model.
            last = dict(messages[-1], content=messages[-1]["content"] +
                        "\nValidation rejected your first proposal: " + reason +
                        " Supply the missing operation.")
            request = dict(request, messages=[*messages[:-1], last])
