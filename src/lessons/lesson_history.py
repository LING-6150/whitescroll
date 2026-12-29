"""Build one bounded model input from the public steps of this lesson only."""
from ..drawing.figures import array, fields, fmt, passage, require, secant_data
from ..lean.runtime import appendable, quadratic_line
from ..lean.guards import framing
from ..engine.operations import MAX_MARKS
from ..planner import clean, encode, verbatim
from .lesson_validation import PUBLIC_CUE_LIMIT, SlideError
from .study import playback, secant_ends
from ..subjects.science import QUANTITIES


def _lines(args):
    study = secant_data(args)
    distances = [abs(x - study.anchor) for x, _, _ in study.lines]
    derivative, _ = quadratic_line(*study.coefficients, study.anchor, study.anchor)
    readings = dict(fixed=[study.fixed, fmt(study.anchor), fmt(study.value(study.anchor))], moving=study.moving,
                    derivativeAtAnchor=fmt(derivative),
                    secants=[dict(x=fmt(x), y=fmt(study.value(x)), slope=fmt(m), yIntercept=fmt(q), gap=fmt(gap))
                             for (x, m, q), gap in zip(study.lines, distances)])
    if len(distances) > 1:
        readings["successivelyCloser"] = all(a > b for a, b in zip(distances, distances[1:]))
    if study.tangent:
        readings["tangent"] = dict(slope=fmt(study.tangent[0]), yIntercept=fmt(study.tangent[1]))
    return readings


def _events(state, drawing):
    """Pair whole, visible groups with the mark at which they first appear."""
    op, args = state["op"], state["args"]
    if op == "secant":
        readings = _lines(args)
        name, x, y = readings["fixed"]
        labels = [f"{name}({x},{y})"]
        labels.extend(readings["moving"] + "@" + s["x"] for s in readings["secants"])
        if "tangent" in readings:
            labels.append("tangent")
        ends = secant_ends(len(drawing), "tangent" in readings)
        yield from zip(ends, labels, strict=True)
    elif op == "trajectories":
        for i, mark in enumerate(drawing, 1):
            if mark["type"] == "text":
                yield i, mark["text"]
    elif op in QUANTITIES:
        for i, mark in enumerate(drawing, 1):
            yield i, mark["text"]
    elif op == "annotate":
        data = passage(args)
        names = data.ids if "lines" in args else list(range(len(data.ids)))
        spans = [f"{label}[{names[a]}..{names[b]}]" for a, b, label in data.spans]
        ranges = iter(spans)
        pointers = iter(data.pairs)
        targets = data.ids if "pointers" in args else spans
        yield 1, data.source
        for i in sorted(data.insertions):
            yield i+1, f"{data.ids[i]}={data.tokens[i]}"
        for i, mark in enumerate(drawing, 1):
            if mark["type"] == "text" and "id" not in mark:
                yield i, next(ranges)
            if mark["type"] == "arrow":
                a, b = next(pointers)
                yield i, targets[a] + "→" + targets[b]
    else:
        # Include the same blocked markers, circuit readings and active edges
        # that the learner saw. A physical wire alone does not imply current.
        for i, mark in enumerate(drawing, 1):
            if mark["type"] == "text":
                yield i, mark["owner"] + "=" + mark["text"]
            if mark["type"] == "link" and mark["arrow"]:
                yield i, mark["from"] + "→" + mark["to"]


def _reveals(state, version, boundaries):
    drawing = playback(state, version, boundaries=boundaries)
    groups = list(_events(state, drawing))
    previous = 0
    for end in boundaries:
        yield " ".join(label for mark, label in groups if previous < mark <= end) or "pause"
        previous = end


def _short(value, limit):
    if len(encode(value)) <= limit:
        return value
    # Bound serialized bytes even with CJK, emoji and escaped characters.
    while len(encode(value + "…")) > limit:
        value = value[:-1]
    return value + "…"


def bind_views(steps, views, index, total):
    """Bind the model's choices only after the final drawing schedule is known."""
    if not framing(views, len(steps)):
        raise SlideError("Invalid lesson framing sequence.")
    last = 0
    for i, (step, view) in enumerate(zip(steps, views, strict=True)):
        marks = step["strokes"]
        page, ordinal = map(int, step["stepId"].split("."))
        if not appendable(page, index, ordinal, i, last, marks, total):
            raise SlideError("Invalid lesson framing boundary.")
        step["view"] = view
        last = marks
    if last != total:
        raise SlideError("Incomplete lesson framing sequence.")


def summarize(pages, index, svg, prior):
    array(pages, index, index)
    result, edits = [], {}
    for completed, page in enumerate(pages):
        fields(page, "steps", "study" if svg else "")
        cues, boundaries, views = [], [], []
        for previous, step in enumerate(array(page["steps"], 2, 6)):
            fields(step, "stepId strokes cue", "edited view")
            if "view" in step:
                require(svg, "Invalid lesson view.")
                views.append(step["view"])
            key = clean(step["stepId"], 8)
            version, sep, ordinal = key.partition(".")
            marks = step["strokes"]
            require(sep and version.isdecimal() and ordinal.isdecimal()
                    and step["stepId"] == f"{int(version)}.{int(ordinal)}"
                    and type(marks) is int and appendable(int(version), completed, int(ordinal), previous,
                                                         boundaries[-1] if boundaries else 0, marks, MAX_MARKS),
                    "Out-of-order lesson step or invalid playback boundary.")
            boundaries.append(marks)
            cues.append(verbatim(step["cue"], PUBLIC_CUE_LIMIT))
            if "edited" in step:
                require(step["edited"] is True, "Only mark changed public cues as edited.")
                if "study" in page:
                    # Preserve the correction separately. Prose cannot change
                    # the model-independent measurements in a typed study.
                    edits[key] = cues[-1]
        require(not views or framing(views, len(boundaries)) and boundaries[-1] > 0,
                "Incomplete lesson framing sequence.")
        if "study" in page:
            cues = list(_reveals(page["study"], completed+1, boundaries))
        result.append(cues)
    require((pages[-1].get("study") if pages else None) == prior, "Lesson history and prior study disagree.")
    if not result:
        return {}
    # Keep whole public cues while they fit. Share the serialized byte budget
    # across long cues after reserving the shorter ones at their actual size.
    budget = 1200
    sizes = sorted(len(encode(cue)) for row in result for cue in row)
    for i, size in enumerate(sizes):
        limit = budget // (len(sizes) - i)
        if size >= limit:
            break
        budget -= size
    context = {"pastSteps": [[_short(cue, limit) for cue in row] for row in result]}
    if views:
        context["priorViews"] = views
    if edits:
        context["editedCues"] = {k: _short(v, min(120, 900 // len(edits))) for k, v in edits.items()}
    if prior and prior["op"] == "secant":
        context["checkedLines"] = _lines(prior["args"])
    return context


def tutor_history(pages, index, maximum):
    """Only complete public pages through the current page can be replayed.

    A partially revealed page is omitted. Its visible prose may be supplied
    as ordinary context, but a previous page's study is never promoted.
    """
    require(type(index) is int and 0 <= index < maximum, "Invalid current lesson index.")
    array(pages, max(1, index), index + 1)
    last = pages[-1]
    require(isinstance(last, dict), "Expected a guided page.")
    study = last.get("study")
    summary = summarize(pages, len(pages), True, study)
    summary["currentPage"] = index + 1
    if len(pages) == index:
        summary.pop("checkedLines", None)
    elif study:
        summary["currentStudy"] = study
    return summary
