"""Parse and validate tutor and slide drawing commands before rendering."""
import logging
import re

from ..lean import guards, runtime as rules
from ..lean.generated.geometry_rules import SKETCH_HEIGHT, SKETCH_RADIUS_MIN
from ..planner import ART
from .plots import MAX_LINE_POINTS
from .vectors import measured_vector


INKS = ("ink", "blue", "green", "orange", "red", "purple")
MAX_MARKS = 64  # Per drawing, including text and annotation marks.
SLIDE_STROKES = 12
SLIDE_CHARS = 480
STEP_STROKES = 4
STEP_CHARS = 158
LOG = logging.getLogger(__name__)
PAIR = r"\(([0-9]{1,3}),[ \t]*([0-9]{1,3})\)"
PAIRED_COMMAND = re.compile(
    rf"[ \t]*(?:(?:line|arrow)[ \t]+[a-z]+(?:[ \t]+{PAIR}){{2,}}"
    rf"|(?:circle|icon)[ \t]+[a-z0-9_-]+[ \t]+{PAIR}[ \t]+[0-9]{{1,3}})[ \t]*", re.I)


def step_drawing(value, has_shapes):
    """Validate a single addition when there are no other steps to budget for."""
    return next(step_drawings([value], has_shapes=has_shapes))


def _declared_after(strokes, subjects):
    """Commit an addition's IDs only if every reference in it is valid."""
    declared = subjects.copy()
    for stroke in strokes:
        if "id" in stroke:
            if stroke["id"] in declared:
                raise ValueError("Duplicate illustration ID.")
            declared.add(stroke["id"])
        if any(stroke[key] not in declared for key in ("owner", "from", "to") if key in stroke):
            raise ValueError("Illustration references an undeclared object.")
    return declared


def step_drawings(values, *, has_shapes=False, complete=True, diagnose=False, references=False, rejected=None):
    """Keep whole additions in order, giving the foundation first use of the budget."""
    candidates = []
    for value in values:
        group, reason = _parse_drawing(value, recover=True, references=references)
        size = len(value) if isinstance(value, str) else 0
        if group and (len(group) > STEP_STROKES or size > STEP_CHARS):
            # Allocation is first come, first served even for oversized rows.
            # Only leading labels can depend on a later addition.
            reason = reason or "spare_capacity"
        candidates.append((group, size, reason))

    # Leading labels depend on the first shape. Accept them only if the entire
    # prefix through that shape is valid and fits, without crossing a gap.
    labels_allowed = has_shapes
    if not labels_allowed:
        prefix_strokes = prefix_chars = 0
        for group, size, _ in candidates:
            if not group:
                break
            prefix_strokes += len(group)
            prefix_chars += size
            if prefix_strokes > SLIDE_STROKES or prefix_chars > SLIDE_CHARS:
                break
            if any(s["type"] != "text" for s in group):
                labels_allowed = True
                break
        else:
            if not complete:
                return  # A later closed row may still supply the shape.

    remaining_strokes, remaining_chars = SLIDE_STROKES, SLIDE_CHARS
    subjects = set()
    for index, (strokes, size, reason) in enumerate(candidates):
        count = len(strokes)
        if strokes and not labels_allowed and all(s["type"] == "text" for s in strokes):
            strokes, reason = [], "text_without_shape"
        elif strokes and (count > remaining_strokes or size > remaining_chars):
            strokes, reason = [], "slide_budget"
        if references and strokes:
            try:
                subjects = _declared_after(strokes, subjects)
            except ValueError as exc:
                if rejected is None:
                    raise
                strokes, reason = [], str(exc)
        if rejected is not None and not strokes and reason not in ("missing", "empty"):
            rejected[index] = reason
        if diagnose and reason:
            LOG.warning("Guided drawing step=%d action=%s reason=%s chars=%d strokes=%d",
                        index + 1, "recovered" if strokes else "skipped", reason, size, count)
        if strokes:
            remaining_strokes -= count
            remaining_chars -= size
            labels_allowed = True
        yield strokes


def slide_drawing(value, *, has_shapes=False):
    """Accept only bounded vector commands. The board can also compose art from cards."""
    shapes, _ = _parse_drawing(value)
    return shapes if shapes and (has_shapes or any(s["type"] != "text" for s in shapes)) else None


def _parse_drawing(value, *, recover=False, references=False):
    if not isinstance(value, str):
        return [], "missing" if value is None else "invalid_type"
    if len(value) > SLIDE_CHARS:
        return [], "character_limit"
    lines = [part for part in re.split(r"[|\r\n]", value) if part.strip(" \t")]
    if not lines:
        return [], "missing_commands" if value.strip() else "empty"
    if len(lines) > SLIDE_STROKES:
        return [], "command_limit"
    shapes = []
    reason = None
    for number, line in enumerate(lines, 1):
        stroke = sketch_stroke(line, width=400, references=references)
        if not stroke and recover and PAIRED_COMMAND.fullmatch(line):
            # Only unwrap explicit integer coordinate pairs. Never clip, guess
            # missing fields, rewrite labels or salvage fragments of a path.
            stroke = sketch_stroke(re.sub(PAIR, r"\1 \2", line), width=400)
            reason = "coordinate_pairs"
        if not stroke:
            return [], f"invalid_command_{number}"
        shapes.append(stroke)
    return shapes, reason


SKETCH_REF = re.compile(r"[a-z][a-z0-9]{0,7}")


def rejected_positions(stroke, width=900):
    """Yield only invalid anchors of complete, fixed-size primitives."""
    kind, points = stroke["type"], stroke.get("points")
    if kind == "circle":
        r = points[2]
        bounds = ((r, width - r), (r, SKETCH_HEIGHT - r))
    elif kind == "box":
        bounds = ((0, width - points[2]), (0, 400 - points[3]))
    elif kind == "text":
        bounds = ((0, width), (0, 400))
    else:
        return
    for axis, (lo, hi) in enumerate(bounds):
        if not rules.contains(lo, hi, True, True, points[axis]):
            yield axis, lo, hi


def sketch_stroke(line, *, width=900, references=False):
    """Accept only bounded primitives. Never send model markup to the renderer."""
    stroke = sketch_draft(line, width=width, references=references)
    if stroke and next(rejected_positions(stroke, width), None) is not None:
        return None
    return stroke


def circle_limits(x, y, width=900):
    """Closed radius interval at a fixed centre, possibly empty."""
    return SKETCH_RADIUS_MIN, min(x, width-x, y, SKETCH_HEIGHT-y)


def circle_error(command, index):
    draft = sketch_draft(command, pending_radius=True)
    if draft and draft["type"] == "circle":
        x, y, r = draft["points"]
        low, high = circle_limits(x, y)
        if not rules.contains(low, high, True, True, r):
            return (f"Circle command {index+1} at ({x}, {y}) has radius {r}. " +
                    (f"Use an integer radius from {low} to {high}." if low <= high else
                     f"Move the centre at least {low} units from each edge."))
    return f"Invalid drawing command {index+1}. Check names and coordinates."


def sketch_draft(line, *, width=900, references=False, pending_caption=False, pending_radius=False):
    """Parse the whole command. Pending fields still require strict final validation."""
    if not isinstance(line, str) or len(line) > 12 + 8 * MAX_LINE_POINTS:
        return None
    # split() would silently turn control characters into coordinate separators.
    if re.search(r"[\x00-\x08\x0a-\x1f\x7f-\x9f\u2028\u2029]", line):
        return None
    fields = line.split()
    named = references or width == 900
    if named and len(fields) == 4 and fields[0].lower() == "link":
        _, color, a, b = fields
        color = color.lower()
        if color in INKS and SKETCH_REF.fullmatch(a) and SKETCH_REF.fullmatch(b) and a != b:
            return {"type": "link", "color": color, "from": a, "to": b}
        return None
    if len(fields) < 5:
        return None
    kind, style = fields[0].lower(), fields[1].lower()
    ref = None
    if named and kind == "icon" and len(fields) == 6:
        ref = fields.pop()
    elif named and kind == "label" and len(fields) >= 6:
        ref = fields.pop(2)
        kind = "text"
    if ref is not None and not SKETCH_REF.fullmatch(ref):
        return None
    if kind == "vector" and style in INKS:
        return measured_vector(style, fields[2:], width)
    values = fields[2:4] if kind == "text" else fields[2:]
    if not all(re.fullmatch(r"[0-9]{1,3}", v) for v in values):
        return None
    points = list(map(int, values))
    x, y = points[:2]
    if kind == "icon" and (x > width or y > 400):
        return None
    if kind == "icon":
        if style not in ART or len(points) != 3 or not 16 <= points[2] <= min(width, 400):
            return None
        # Match sketchParts in web/board/scene.js so previews and API clients agree
        # on the center even when an icon would straddle a canvas edge.
        radius = points[2] / 2
        points[0] = max(radius, min(width - radius, x))
        points[1] = max(radius, min(400 - radius, y))
        return {"type": kind, "name": style, "points": points, **({"id": ref} if ref else {})}
    if style not in INKS:
        return None
    stroke = {"type":kind, "color":style, "points":points}
    if kind == "text":
        label = " ".join(fields[4:])
        if not label or not label.isprintable() or (not pending_caption and not guards.sketch_captions([label])):
            return None
        stroke["text"] = label
        if ref:
            stroke["owner"] = ref
    elif kind == "circle":
        if len(points) != 3:
            return None
        if not pending_radius and not rules.contains(
                SKETCH_RADIUS_MIN, min(width, SKETCH_HEIGHT) // 2, True, True, points[2]):
            return None
    elif kind == "box":
        if len(points) != 4 or not 1 <= points[2] <= width or not 1 <= points[3] <= 400:
            return None
    elif kind in ("line", "arrow"):
        if len(points) % 2 or not 4 <= len(points) <= (4 if kind == "arrow" else 2 * MAX_LINE_POINTS):
            return None
        if max(points[::2]) > width or max(points[1::2]) > 400:
            return None
        if all(points[i:i+2] == [x, y] for i in range(2, len(points), 2)):
            return None
    else:
        return None
    return stroke
