"""Versioned, public lesson state. The only inputs are typed operations and a prior snapshot."""
from fractions import Fraction

from ..subjects import circuits, library, science, trajectories
from ..drawing import graphics
from ..drawing.figures import annotation, fields, fmt, mark, number, passage, require, secant, secant_data, text
from ..lean.runtime import toward
from ..lean.generated import geometry_rules
from ..lean import guards
from ..engine.operations import network
from ..planner import clean, encode
from ..drawing.drawing_commands import SKETCH_REF


def secant_ends(size, tangent):
    # Axes, base curve and anchor, one group per secant, then the tangent.
    ends = [9, *range(12, size+1, 3)]
    if tangent:
        ends.append(size)
    return ends


def _function(args, count):
    # Use the same sampled curve, slope and tangent in both views. The square
    # slide reserves its bottom third for readings in the same role colors.
    out, facts = secant(args, square=True)
    ends = secant_ends(len(out), args["tangent"])
    # Reserve the tangent for the final cue. When two facts share a sentence,
    # reveal both by that cue, never a fraction of a line/point/label group.
    schedule = [ends[round(i*(len(ends)-1)/(count-1))] for i in range(count)]
    samples = len(ends) - 1 - int(args["tangent"])
    if count <= samples:
        # A compressed explanation has no separate introductory cue. Bundle
        # the anchor with the first sample and the tangent with the last.
        schedule = [ends[(i*samples+count-1)//count] for i in range(1, count)] + [ends[-1]]
    elif len(ends) == count+1 and args["tangent"]:
        schedule = ends[1:]
    if args["tangent"]:
        schedule[:-1] = [min(n, ends[-2]) for n in schedule[:-1]]
    return out, schedule, facts


def _paths(op, args, count):
    if op == "workflow":
        fields(args, "labels order")
        order = args["order"]
        require(isinstance(order, list) and 2 <= len(order) <= 6
                and all(isinstance(k, str) for k in order) and isinstance(args["labels"], dict)
                and guards.permutation(list(args["labels"]), order),
                "List each of two to six declared stages exactly once in order.")
        links = [[a, b, str(i)] for i, (a, b) in enumerate(zip(order, order[1:]), 1)]
        graph = network("network", "Workflow", dict(labels=args["labels"], links=links, checks=["ordered"]))["graph"]
    else:
        graph = network(op, "Flow", args)["graph"]
    ranks = graphics.layers(graph["nodes"], graph["edges"])
    labels = {o["id"]: o["label"] for o in graph["nodes"]}
    if "circuit" in graph:
        labels = circuits.for_graph(graph, compact=True).labels
    require(ranks and len(ranks) >= 2, "A flow needs at least two forward stages.")
    intervals = len(ranks) - 1
    rows = geometry_rules.path_rows(intervals)
    require(rows is not None and all(len(group) <= 3 for group in ranks),
            "Leave room for labels and arrows. Use fewer stages or at most three branches in a slide.")
    span, height = rows
    limit, bounded = guards.caption_guard(op)
    require(all(SKETCH_REF.fullmatch(k) for k in labels) and bounded(list(args["labels"].values())),
            f"Use short lowercase IDs and labels of at most {limit} characters in a slide.")
    active = graphics._active_edges(graph)
    edges = [(e["source"], e["target"]) for e in graph["edges"]]
    out, visible, ends = [], set(), []
    for i, group in enumerate(ranks):
        y = (400-span)/2 + span*i/intervals
        for j, key in enumerate(group):
            # Share the available row across branches. Display labels include
            # computed currents, even when the original names are short.
            spacing = 190 if op == "circuit" and len(group) == 2 else 130
            x = 200+(j-(len(group)-1)/2)*spacing
            width = 360 if op in ("workflow","circuit") and len(group) == 1 else spacing-14
            require(width > 116 or len(labels[key]) <= 12, "Shorten the parallel branch labels.")
            stopped = key in args.get("blocked", ())
            color = "red" if stopped else "blue"
            out += [mark("box", color, x-width/2, y-height/2, width, height, id=key),
                    text(x, y, ("× " if stopped else "")+labels[key], color, owner=key, cell=width-8)]
        for a,b in edges:
            if b in group:
                require(a in visible, "A flow connection must go forward.")
                on = (a,b) in active
                out.append({"type":"link", "color":"green" if on else "ink", "from":a, "to":b, "arrow":on})
        visible.update(group)
        ends.append(len(out))
    return out, [ends[round(i*(len(ends)-1)/(count-1))] for i in range(count)], ""


def _sentence(args, count):
    out, ends = annotation(args, square=True)
    return out, [ends[round(i*(len(ends)-1)/(count-1))] for i in range(count)], ""


def _sentence_identity(args):
    """Keep word boundaries and IDs stable even if a separator changes cells."""
    data = passage(args)
    words = [word if i in data.insertions else word.strip() for i, word in enumerate(data.tokens)]
    return data.source, data.breaks, data.ids, data.insertions, words


def render(op, args, count, *, outputs=None, checked=None):
    require(len(encode(args)) <= 2048, "Use a smaller study operation.")
    require(isinstance(op, str), "Choose a study operation.")
    if op in science.QUANTITIES:
        return science.worksheet(op, args, count, outputs=outputs, checked=checked)
    require(outputs is None and checked is None, "Output selection requires a worksheet.")
    if op == "trajectories":
        return trajectories.render(args, count)
    if op == "secant":
        return _function(args, count)
    if op == "annotate":
        return _sentence(args, count)
    require(op in ("workflow","flow","circuit"), "Unknown lesson operation.")
    return _paths(op, args, count)


def playback(value, index, *, boundaries=None):
    fields(value, "version op args", "outputs")
    require("outputs" not in value or isinstance(value["outputs"], list), "Invalid worksheet output list.")
    require(type(value["version"]) is int and value["version"] == index and index > 0, "Stale lesson snapshot.")
    drawing, schedule, _ = render(value["op"], value["args"], len(boundaries) if boundaries is not None else 2,
                                  outputs=value.get("outputs"))
    require(len(drawing) <= 64, "Excessive lesson drawing.")
    if boundaries is not None:
        if value["op"] == "secant":
            # Earlier releases grouped the anchor with different samples. Accept
            # intact groups from either schedule, never a partial point or line.
            ends = secant_ends(len(drawing), value["args"]["tangent"])
            require(boundaries[-1] == len(drawing) and all(n in ends for n in boundaries),
                    "Incomplete secant playback group.")
        else:
            require(schedule == boundaries, "Playback steps do not match the study.")
    return drawing


def snapshot(value, index):
    playback(value, index)
    return value


def _approach(args):
    """Expand an explicit approach into an ordinary, replayable secant study."""
    fields(args, "coefficients anchor start", "names domain")
    anchor, start = number(args["anchor"]), number(args["start"])
    require(start != anchor, "Start the moving point away from the anchor.")
    middle = toward(anchor, start)
    last = toward(anchor, middle)
    require(len({fmt(x) for x in (anchor, start, middle, last)}) == 4
            and all(number(float(x)) == x for x in (middle,last)),
            "Choose an initial gap large enough for distinct, exact readings.")
    result = dict(args)
    result.update(samples=[result.pop("start"), float(middle), float(last)], tangent=True)
    return result


def worked_cards(state, steps):
    """A worked timeline with exactly one complete secant per spoken card."""
    if state["op"] != "secant" or any(step.get("card", i) != i for i, step in enumerate(steps)):
        return None
    data = secant_data(state["args"])
    if len(data.lines) != len(steps):
        return None
    ends = secant_ends(steps[-1]["strokes"], bool(data.tangent))
    sample_ends = ends[1:1+len(data.lines)]
    cards = []
    last = 0
    for step, end, (x, slope, _) in zip(steps, sample_ends, data.lines, strict=True):
        if not last < end <= step["strokes"]:
            return None
        last = step["strokes"]
        u, y, v = data.anchor, data.value(x), data.value(data.anchor)
        # Display precision can collapse two close inputs. Avoid presenting
        # an equality or division based on independently rounded readings.
        if all(Fraction(fmt(n)) == n for n in (x, y, u, v, slope)):
            detail = f"m = ({fmt(y)} − {fmt(v)}) / ({fmt(x)} − {fmt(u)}) = {fmt(slope)}"
        else:
            detail = f"m ≈ {fmt(slope)}"
        cards.append([f"{data.moving} ({fmt(x)}, {fmt(y)})", detail])
    return cards


def fold_range(args, drawing, ordinal):
    """Resolve a checked span to complete text marks, preserving original positions."""
    data = passage(args)
    require(type(ordinal) is int and 0 <= ordinal < len(data.spans), "Choose an existing span to fold.")
    a, b, _ = data.spans[ordinal]
    ids = set(data.ids[a:b+1])
    marks = [i for i, mark in enumerate(drawing) if mark.get("id") in ids and mark["type"] == "text"]
    require(marks and len(marks) == marks[-1]-marks[0]+1, "Fold one contiguous text range.")
    return [marks[0], marks[-1]]


def transition(change, previous, index, steps, *, check_worksheet=None):
    """Apply a change without mutating prior state. Only public fields survive."""
    fields(change, "base op args", "reason")
    base = change["base"]
    require(type(base) is int and base == (previous["version"] if previous else 0), "Stale lesson operation.")
    require(not previous or previous["version"] == index, "Stale lesson snapshot.")
    op, args = change["op"], change["args"]
    require(isinstance(op, str), "Choose a study operation.")
    require(isinstance(args, dict), "Expected study arguments.")
    if op == "approach":
        op, args = "secant", _approach(args)
    if "reason" in change:
        clean(change["reason"], 110)
    elif previous:
        require(previous["op"] == op, "Explain why the lesson needs a new figure.")
        old = previous["args"]
        args = {**old, **args}
        if op == "secant":
            require(all(old.get(k) == args.get(k) for k in ("coefficients", "domain"))
                    and old.get("names", ["A", "B"]) == args.get("names", ["A", "B"]),
                    "Keep the same function and domain or explain the change.")
        elif op == "trajectories":
            trajectories.operands(args)
            require(guards.ordered_rows([*old["units"], *(r["name"] for r in old["tracks"])],
                                        [*args["units"], *(r["name"] for r in args["tracks"])]),
                    "Keep the same units and track identities or explain the change.")
        elif op == "annotate":
            if "lines" in old:
                if args["lines"] != old["lines"]:
                    require(_sentence_identity(args) == _sentence_identity(old),
                            "Preserve the original sentence, part IDs and boundaries or explain the change.")
                    # Preserve the original cell widths and arrow anchors on later pages.
                    args["lines"] = old["lines"]
            else:
                require(old["tokens"] == args["tokens"], "Preserve the original sentence or explain the change.")
        elif op not in science.QUANTITIES:
            require(isinstance(args.get("labels"), dict) and old["labels"].items() <= args["labels"].items(),
                    "Keep the same node IDs and labels or explain the change.")
            if op == "workflow":
                require(isinstance(args.get("order"), list)
                        and [k for k in args["order"] if isinstance(k, str) and k in old["labels"]] == old["order"],
                        "Keep existing stages in order or explain the change.")
            if op == "circuit" and "components" in old:
                require(isinstance(args.get("components"), dict)
                        and old["components"].items() <= args["components"].items(),
                        "Keep the same component types or explain the change.")
    if op == "secant" and "domain" not in args:
        # Freeze the initial viewport even when later samples move toward the anchor.
        secant(args)
        xs = [args["anchor"], *args["samples"]]
        args = dict(args, domain=[min(xs)-1, max(xs)+1])
    state = dict(version=index+1, op=op, args=args)
    checked = None
    if op in science.QUANTITIES and check_worksheet:
        checked = check_worksheet(op, args)
        if op in library.OUTPUT_CHOICES:
            state["outputs"] = [row["symbol"] for row in checked["readings"]]
    elif previous and op == previous["op"] and "outputs" in previous:
        state["outputs"] = list(previous["outputs"])
    drawing, ends, facts = render(op, args, len(steps), outputs=state.get("outputs"), checked=checked)
    require(len(drawing) <= 64, "Excessive lesson drawing.")
    for step, end in zip(steps, ends):
        step["strokes"] = end
    return state, drawing, facts
