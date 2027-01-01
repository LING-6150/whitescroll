"""Shared automatic Draw / board Chat execution. No access to request prose here."""
from contextlib import closing, nullcontext
from copy import deepcopy
import json

from ..subjects import circuits, logic, optics
from ..drawing import constraints, constructions, data_plots, graphics, measurements, physics, polygons, routes, vectors
from ..lean import guards, runtime as rules
from ..drawing.drawing_commands import INKS, MAX_MARKS, SKETCH_REF, circle_error, sketch_stroke
from ..drawing.figures import FIGURES, InvalidFigure, array, fields, flag, fmt, number, passage, require
from ..planner import ART, clean, encode, generated_json, verbatim, visual_cards
from ..drawing.plots import calculated_plot

RELATIONSHIPS = ("network", "flow", "circuit", "logic", "routes")
GEOMETRY = {name: FIGURES[name] for name in
            ("series", "ranges", "piecewise", "interval", "displacement", "shares", "inset", "projection")}
GEOMETRY.update(incline=physics.incline, refraction=physics.refraction,
                plane=constructions.plane, attachments=constructions.attachments, polygon=polygons.render,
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
        if op == "flow":
            require(guards.flow_instructions(list(labels), routes, blocked),
                    "Use distinct simple flow paths covering every node and list each closed device once.")
        else:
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
    require(value["op"] == "intercepts", "Choose the intercepts operation.")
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
    subjects = {}
    for stroke in array(drawing, 1, MAX_MARKS):
        require(isinstance(stroke, dict), "Expected a drawing mark.")
        kind = stroke.get("type")
        if "constraint" in stroke:
            constraints.validate(subjects, stroke)
            require(stroke["color"] in INKS, "Unknown drawing color.")
            continue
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
            fields(stroke, "type color points", "text owner id cell" if kind == "text" else "id mount")
            require(stroke["color"] in INKS, "Unknown drawing color.")
        if kind == "text":
            clean(stroke.get("text"), guards.SKETCH_CAPTION_LIMIT)
            if "cell" in stroke:
                require(0 < number(stroke["cell"]) <= 900, "Invalid text width.")
        if "owner" in stroke:
            require(isinstance(stroke["owner"], str) and stroke["owner"] in subjects and "id" not in stroke,
                    "Unknown or cyclic label owner.")
        if "mount" in stroke:
            require(kind in ("circle", "line") and "id" in stroke and
                    isinstance(stroke["mount"], str) and stroke["mount"] in subjects,
                    "Unknown or cyclic mounting reference.")
        if "id" in stroke:
            key = stroke["id"]
            require(isinstance(key, str) and SKETCH_REF.fullmatch(key) and key not in subjects,
                    "Duplicate or invalid drawing ID.")
            subjects[key] = stroke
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
        if not stroke:
            raise InvalidFigure(circle_error(command, i))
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


def request_clarification(value):
    """Validate a proposed question. Only automatic generation reviews user intent."""
    fields(value, "op title args")
    require(value["op"] == "clarify", "Choose clarify.")
    verbatim(value["title"], 110)
    fields(value["args"], "question")
    question = verbatim(value["args"]["question"], 160)
    require(question.splitlines() == [question], "Ask one short question on a single line.")
    return dict(clarification=question)


def compose_reply(value):
    fields(value, "op title args")
    op, args = value["op"], value["args"]
    verbatim(value["title"], 110)
    if op == "answer":
        fields(args, "answer", "expand")
        return dict(answer=verbatim(args["answer"], 2500), expand=flag(args.get("expand", False)))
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
    if name == "explain_theorem":
        if trace is not None:
            trace.update(theoremStatus=result["status"], leanVerified=result["verified"])
        return dict(answer=result["answer"], expand=False) if chat else result["board"]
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
            if name == "measure_study" and "branch" in value["args"]:
                answer = result["answer"]
                if result.get("missingInputs") and trace is not None:
                    trace["missingInputs"] = True
            if selection is not None and trace is not None and selection["selection"].get("requestId"):
                # Capture the executed arguments after any independently checked correction.
                # The selection's response is private and never enters the lesson cache.
                trace["computed"] = dict(requestId=selection["selection"]["requestId"], tool=name,
                                         operation=op, inputs=deepcopy(value["args"]), answer=answer)
            return dict(answer=answer, expand=False)
        if name in ("calculate", "solve_sampling") and "results" in result:
            from ..subjects.calculations import output_lines
            if op in ("integer_draw", "weighted_integer"):
                from ..subjects.sampling import board_lines
                result = dict(result, steps=board_lines(result["steps"], 48))
            if op in ("weighted_draws", "sum_draw"):
                from ..subjects.sampling import weighted_lines
                result = dict(result, steps=weighted_lines(result["steps"], 48))
            answers = output_lines(result)
            if op in ("finite_draws", "weighted_draws"):
                from ..subjects.sampling import answer_lines
                answers = answer_lines(answers, 48)
            rows = result["steps"] + answers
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
            return _figure(value["title"], marks)
        if op == "series_dc" and "before" in result:
            # Keep a replacement aligned with its original resistor in each row.
            marks = [dict(type="line", color="ink", points=[450,10,450,350])]
            pitch = 336 / (len(result["steps"]) + 1)
            for x, heading, rows in ((226, "Original", result["before"]), (674, "Updated", result["steps"])):
                for i, line in enumerate([heading, *rows]):
                    require(len(line) <= 26, "The comparison cannot fit in two columns.")
                    marks.append(dict(type="text", color="ink" if i else "blue", text=line,
                                      cell=424, points=[x, 8 + (i + 0.5)*pitch]))
            marks.append(dict(type="text", color="blue", text=result["answer"], cell=720, points=[450,375]))
            return _figure(value["title"], marks)
        if name == "python_library" and any("piCoefficient" in row for row in result["readings"]):
            from ..subjects import library
            result = library.select_outputs(result, value["args"],
                                            [row["symbol"] for row in result["readings"]], compact=True)
        lines = result["steps"]
        require(all(len(s) <= 48 for s in [*lines, result["answer"]]),
                "Calculation is too long for the board.")
        baseline = 315 if lines else 175
        marks = [dict(type="line", color="ink", points=[132,baseline,768,baseline])]
        for i, line in enumerate(lines):
            marks.append(dict(type="text", color="ink", text=line, cell=720,
                              points=[450, 25+(i+0.5)*280/len(lines)]))
        marks.append(dict(type="text", color="blue", text=result["answer"], cell=720, points=[450,baseline+40]))
        return _figure(value["title"], marks)
    if op in RELATIONSHIPS:
        result = {"graphic": result}
    if "drawing" in result:
        if chat:
            return dict(answer=result.get("answer", result["title"]), expand=True, drawing=result["drawing"])
        return dict(title=result["title"], drawing=result["drawing"])
    if chat and "answer" not in result and "clarification" not in result:
        return dict(answer="Review the proposed drawing before adding it to the board.", **result)
    return result


def _prepare(proposal, *, hosted, chat, ramp, trace, selection):
    """Bind original text before review. Only the confirmed marks consume layout space."""
    if (hosted and selection is None and isinstance(proposal, dict) and proposal.get("op") == "plane"
            and isinstance(proposal.get("args"), dict) and "layers" not in proposal["args"]):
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


def calculation_proposal(request, complete, source, trace, *, mode="calculation", multiple=False, board=False):
    """One scoped API call. Never include the discarded draft or its answer."""
    from .operation_spec import CALL_FORMAT, calculation_menu, calculation_operations

    # Use one scope for the instructions, provider tools, grammar and validator.
    if multiple:
        mode = "multiple_results"
    output = {"multiple_results": "Select a worksheet that supplies every requested quantity with "
                                  "its own label and unit. Use the original givens only. For ordinary "
                                  "arithmetic choose calculate with one named result per target. "
                                  "Do not introduce anonymous variables.",
              "measured_review": "Choose a formula with named inputs for the requested quantities. "
                                 "The renderer supplies the quiz. Omit format, drawing and layout.",
              "calculation_cards": "Use the requested text format on the cards. Omit drawing and layout.",
              "calculation_text": "Supply a calculation for a text answer about the selected object.",
              "calculation": "Honor the requested output, including number words, answer only, units "
                             "and explicitly requested drawings."}[mode]
    if board and mode in ("calculation", "multiple_results"):
        mode = "board_outputs" if multiple else "board_calculation"
        output += (" For a requested measured rectilinear drawing use render_geometry with op polygon "
                   "instead of a worksheet. Use only the measured form. Do not provide derived lengths.")
    names = calculation_operations(mode)
    prompt = (CALL_FORMAT + "\nSubmit exactly one calculation tool call using original givens. "
              "Choose an operation that produces the final requested result. A unit conversion "
              "alone is insufficient if the converted quantity is a given. Normalize each given "
              "to the chosen input unit. No prose, invented values or answer in the title. " + output +
              "\n" + calculation_menu(mode=mode))
    if trace is not None:
        trace["calculationRequested"] = True
    return _fresh_proposal(request, complete, source, trace, mode, names, prompt)


class _CorrectionFormatError(graphics.GraphError):
    """A failed correction cannot consume the ordinary draft repair budget."""


def _fresh_proposal(request, complete, source, trace, mode, names, prompt):
    """Reopen only the permitted operations, without the rejected answer or prior history."""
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
            if token:
                pieces.append(token)
    try:
        proposal = generated_json("".join(pieces))
    except (json.JSONDecodeError, RecursionError) as exc:
        # Keep malformed provider text and rejected drafts out of logs and the board.
        if trace is not None:
            trace["formatError"] = dict(stage=mode, kind=type(exc).__name__, native=native,
                                        offset=getattr(exc, "pos", None))
        stage = {"explanation":"explanation", "multiple_results":"multi-result calculation",
                 "board_outputs":"multi-result calculation"}.get(mode, "calculation")
        raise _CorrectionFormatError(f"The {stage} response was not a valid JSON tool call. Please retry.") from None
    fields(proposal, "op title args")
    error = {"explanation": "A qualitative reply is required.",
             "multiple_results": "Each requested quantity needs a separate worksheet output with its own unit."}
    require(proposal["op"] in names and isinstance(proposal["args"], dict),
            error.get(mode, "A calculation tool call is required."))
    if proposal["op"] == "polygon":
        require("steps" in proposal["args"] or "cuts" in proposal["args"],
                "A calculated drawing needs a measured boundary.")
    verbatim(proposal["title"], 110)
    if trace is not None:
        trace["transport"] = "native" if native else "structured"
    return proposal


class _NeedsWorksheet(Exception):
    """A validated scalar call cannot cover the independently requested outputs."""


def confirmed_calculation(proposal, source, request, complete, trace, chat, selection):
    from .completeness import clarify_format, clarify_worksheet
    from .intent_verification import review_statement, series_presentation
    require(source, "A generated calculation requires the original request.")
    if set(proposal) == {"op", "title", "args"} and isinstance(proposal["op"], str):
        verbatim(proposal["title"], 110)
        proposal["op"], proposal["args"] = clarify_worksheet(
            proposal["op"], proposal["args"], source, request, complete, trace, selected=selection is not None)
    formats = ()
    if proposal["op"] == "calculate" and isinstance(proposal.get("args"), dict):
        from ..subjects.calculations import FORMATS, TEXT_FORMATS
        allowed = TEXT_FORMATS if selection is not None else FORMATS
        original = proposal["args"]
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
    series_format = None
    targets = []

    def confirm(result):
        from .completeness import bind_targets, scalar_targets
        nonlocal series_format, targets
        if (selection is None and proposal["op"] == "calculate" and "results" not in proposal["args"]
                and request.get("json_object")):
            if targets:
                raise graphics.GraphError("Every requested quantity needs a named result.")
            targets = scalar_targets(proposal["args"], source, request, complete, trace)
            if targets:
                raise _NeedsWorksheet
        if selection is None and proposal["op"] == "series_dc":
            from .intent_verification import review_client
            series_format = series_presentation(source, review_client(request, complete), trace)
        checked = review_statement(proposal, source, reference, complete, trace, result=result,
                                   unit_source=selection.get("question", "") if selection else None,
                                   formats=formats, on_board=not chat, series_format=series_format, selected=selected)
        # A replacement must still cover the original independent goal list.
        bind_targets(targets, proposal, checked, source, request, complete, trace)
        return checked

    try:
        result = execute(proposal, chat=chat, trace=trace, selection=selection, confirm=confirm)
    except _NeedsWorksheet:
        replacement = calculation_proposal(request, complete, source, trace, multiple=True,
                                           board=selection is None and request.get("json_object"))
        formats = ()
        original = proposal
        proposal = replacement
        # Measured polygons go through the ordinary independent geometry
        # verification in generate(), not the scalar worksheet verifier.
        result = execute(replacement, chat=chat, trace=trace,
                         confirm=None if replacement["op"] == "polygon" else confirm)
        original.update(replacement)
        if trace is not None:
            trace.setdefault("repaired", []).append("calculation")
    if series_format == "diagram":
        from ..subjects.science import series_schematic
        if trace is not None:
            trace["representation"] = "series_dc"
        from .response_review import requested_language
        from .intent_verification import review_client
        language = requested_language(source, proposal, review_client(request, complete))
        circuit = series_schematic(proposal)
        visual = execute(circuit, chat=chat, trace=trace)
        # Heading review may regenerate the graphic. Project the readings only
        # after that review, with the replacement bound to the original load ID.
        change = proposal["args"].get("change")
        if change is not None:
            target = circuit["args"]["loads"][change["index"]]
            change = dict(target=target, ohms=change["ohms"])
        visual["_series"] = (language.split("-")[0].lower(), change)
        return visual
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
    from .intent_verification import review_client, selected_branch, selected_switch, selected_value
    corrections = 0
    require(source, "Include the question about the selected input.")
    study = selection["lessonState"]["currentStudy"]
    target = selection["selection"]["target"]
    reader = review_client(request, complete)
    pending = _check_measurement_fields(proposal) if proposal["op"] == "study_reading" else None
    if facts := circuits.branch_context(study, target):
        require(pending is None and not {"open", "value"}.intersection(proposal["args"]),
                "Parallel branch questions are read-only.")
        checked = selected_branch(source, study, facts, proposal, reader, trace)
        return checked, int(checked != proposal)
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


def _with_clarifications(complete, turns, source):
    """Give planning and independent readings the same previously displayed exchanges."""
    planning = (
        "\nContinue the original task. Each entry in clarificationHistory pairs a question "
        "already asked with the user's exact answer. Interpret even a short answer as a reply "
        "to that question. The question is context only, never a source of facts or evidence. "
        "Use only the original request and user answers for facts. In a combined source, the "
        "answers already appear at the end in order. Do not count them twice. "
        "When a reply identifies an existing object, keep its original literal name. "
        "Represent relationships and states separately. Never construct a name by combining "
        "words from separate turns or adding a property to another object's name.")
    reading = (
        "\nFor this independent check, clarificationHistory only explains what each user "
        "answer refers to. The answers are already appended to the request in order. "
        "The earlier questions supply no facts or quotable evidence. Perform only the "
        "assigned check. A clarification does not authorize edits to any field.")

    def continued(request):
        system, *messages = request["messages"]
        # Keep user-controlled text out of system instructions. Never pass a
        # proposed drawing or a pending question to a blind reading.
        index = next(i for i in reversed(range(len(messages))) if messages[i]["role"] == "user")
        user = messages[index]
        if request.get("verification_tool"):
            # _read builds one JSON object. Keep field-only checks isolated
            # and attach the exchanges only to readings of the full source.
            data = json.loads(user["content"])
            if not isinstance(data, dict) or data.get("request") != source:
                return complete(request)
        else:
            data = dict(original=user["content"])
        messages[index] = dict(user, content=encode(dict(data, clarificationHistory=turns)).decode())
        instructions = planning if request.get("visual_tools") or request.get("local_visual") else reading
        system = dict(system, content=system["content"] + instructions)
        return complete(dict(request, messages=[system, *messages]))
    return continued


def _review_theorem_retry(request, complete, source, trace, title):
    """Distinguish a requested calculation from one introduced by an example."""
    from ..mcp_tools import RequiredOperation
    from .intent_verification import review_client
    from .operation_spec import operation_detail
    from .response_review import CalculationRequired, clarify_missing, review, source_decision

    read = review_client(request, complete)
    decision = source_decision(source, read, trace, theorem=True)
    if decision["calculation"] == "required":
        return None
    if decision["calculation"] == "missing":
        question = clarify_missing(source, read, trace, verdict="missing")
        return dict(op="clarify", title=title, args=dict(question=question))
    op = "theorem_explanation"
    prompt = operation_detail(op, ART) + """
The user needs a conceptual explanation. Keep the exact statement, but use a qualitative
example about how an assumption applies. Avoid invented quantities and worked numerical
cases. In the reasoning and scope describe logical dependencies without evaluating examples."""
    fresh = _fresh_proposal(request, complete, source, trace, RequiredOperation(op), [op], prompt)
    execute(fresh)
    try:
        return review(fresh, source, read, trace, can_clarify=True) or fresh
    except CalculationRequired as exc:
        raise graphics.GraphError("The new explanation still requires an unsupported calculation.") from exc


def generate(request, complete, *, chat=False, ramp=False, tick=None, trace=None, selection=None, source=None,
             clarifications=()):
    """Independently check the final proposal before publishing any result."""
    from .intent_verification import review_client
    if clarifications:
        require(source and selection is None, "Resume an ordinary board question or automatic drawing.")
        # Only user-authored text can supply exact quotes, names and quantities.
        source = "\n".join([source, *(turn["answer"] for turn in clarifications)])
        complete = _with_clarifications(complete, clarifications, source)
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
            if facts := circuits.branch_context(study, target):
                selection_goal = source
                # Keep prose review separate from the numerical tool. A name
                # or arbitrary label cannot authorize a measurement.
                values = {k: {field: v for field, v in row.items() if field != "label"}
                          for k, row in facts["parallel"].items()}
                source += "\nChecked branches: " + json.dumps(dict(facts, parallel=values))
            elif captions:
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
    if proposal["op"] == "clarify" and not source:
        raise graphics.GraphError("Clarification requires an original request.")
    if source and (request.get("json_object") or proposal["op"] in
                   ("answer", "clarify", "cards", "sketch", "sequence", "theorem_explanation")):
        from .response_review import CalculationRequired, review
        try:
            reviewed = review(proposal, source, review_client(request, complete), trace,
                              goal=selection_goal, linked=linked, can_clarify=selection is None)
        except CalculationRequired:
            # Discard the prose. A measured board drawing or worksheet must
            # pass the ordinary checks for its own inputs and intent.
            if corrections or (selection and "target" in selection["selection"]):
                raise
            reviewed = (_review_theorem_retry(request, complete, source, trace, proposal["title"])
                        if proposal["op"] == "theorem_explanation" else None)
            if reviewed is None:
                mode = "calculation_text" if selection else "calculation"
                drawing = hosted and proposal["op"] in ("sketch", "sequence")
                proposal = calculation_proposal(request, complete, source, trace, mode=mode, board=drawing)
                if proposal["op"] == "polygon":
                    result = execute(proposal, chat=chat, trace=trace)
                else:
                    result = confirmed_calculation(proposal, source, request, complete, trace, chat, selection)
                corrections = 1
        if reviewed is not None:
            from .completeness import generated_requirements
            generated_requirements(reviewed["op"], reviewed["args"], source)
            result = _prepare(reviewed, hosted=hosted, chat=chat, ramp=ramp, trace=trace, selection=selection)
            corrections += 1
            proposal = reviewed
    if proposal["op"] == "clarify":
        return result, corrections
    if hosted:
        from .intent_verification import verify
        fixed = verify(proposal, source, complete, trace, drawing=result.get("drawing") if result else None)
        if fixed is not None:
            from .completeness import generated_requirements
            generated_requirements(fixed["op"], fixed["args"], source)
            corrections += 1
            proposal = fixed
        if fixed is not None or result is None:
            result = execute(proposal, chat=chat, ramp=ramp, trace=trace)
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
            if "_series" in result:
                from ..subjects.science import series_preview
                result["graphic"] = series_preview(result["graphic"], *result.pop("_series"))
                if chat:
                    result["answer"] = result["graphic"]["series"]["explanation"]
            elif chat and request.get("json_object"):
                result["answer"] = result["graphic"]["graph"]["title"]
        elif "title" in result:
            result["title"] = rules.display_text(source, result["title"])
        elif chat and (proposal["op"] == "answer" or
                       "drawing" in result and result["answer"] == proposal["title"]):
            result["answer"] = rules.display_text(source, result["answer"])
        if proposal["op"] == "cards":
            from .response_review import confirm_card_text
            confirm_card_text(result, source, review_client(request, complete), trace)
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
    from ..subjects.geometry import CoincidentSegments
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
                        for field in ("headers_ms", "delta_ms", "transportRetries"):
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
            request = dict(request, messages=[dict(messages[0], content=messages[0]["content"] + reminder),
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
                    reminder = {
                        "annotate": "Use compose_board with op annotate and full lines, spans and pointers. "
                                    "Keep each complete original passage verbatim. Do not use sketch or copy.",
                        "attachments": "Use op attachments. Give every chain in top-to-bottom order from its "
                                       "own anchor. Keep every support separate. Do not use sketch.",
                        "network": "Use render_relationships with op network. Give each entity one ID in "
                                   "labels. Use those IDs in links, preserving all requested endpoints, "
                                   "directions and captions. Do not use sketch.",
                    }[operation]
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
        except _CorrectionFormatError:
            raise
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
                    from .intent_verification import verify_operand, verify_series_marks
                    evidence = {}
                    if op == "series" and isinstance(exc, CoincidentSegments):
                        correction = verify_series_marks(args,source,complete,evidence)
                    else:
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
                    fixed = gaps.fill(proposal, request, complete, dict(
                        input=messages[-1]["content"], operation=op, arguments=args, diagnostic=reason))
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
