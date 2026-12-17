"""Parse and validate tutor and slide drawing commands before rendering."""
import re

from .planner import ART
from .plots import MAX_LINE_POINTS
from .vectors import measured_vector


INKS = ("ink", "blue", "green", "orange", "red", "purple")
SLIDE_STROKES = 12


def step_drawing(value, has_shapes):
    if not isinstance(value, str) or len(value) > 158:
        return []
    strokes = slide_drawing(value, has_shapes=has_shapes)
    return strokes if strokes and len(strokes) <= 4 else []


def slide_drawing(value, *, has_shapes=False):
    """Accept only bounded vector commands. The board can also compose art from cards."""
    if not isinstance(value, str) or len(value) > 480:
        return None
    lines = [part for part in re.split(r"[|\r\n]", value) if part.strip(" \t")]
    if not 1 <= len(lines) <= SLIDE_STROKES:
        return None
    shapes = []
    for line in lines:
        stroke = sketch_stroke(line, width=400)
        if not stroke:
            return None
        shapes.append(stroke)
    return shapes if has_shapes or any(s["type"] != "text" for s in shapes) else None


SKETCH_REF = re.compile(r"[a-z][a-z0-9]{0,7}")


def sketch_stroke(line, *, width=900):
    """Accept only bounded primitives. Never send model markup to the renderer."""
    if not isinstance(line, str) or len(line) > 12 + 8 * MAX_LINE_POINTS:
        return None
    # split() would silently turn control characters into coordinate separators.
    if re.search(r"[\x00-\x08\x0a-\x1f\x7f-\x9f\u2028\u2029]", line):
        return None
    fields = line.split()
    if width == 900 and len(fields) == 4 and fields[0].lower() == "link":
        _, color, a, b = fields
        color = color.lower()
        if color in INKS and SKETCH_REF.fullmatch(a) and SKETCH_REF.fullmatch(b) and a != b:
            return {"type": "link", "color": color, "from": a, "to": b}
        return None
    if len(fields) < 5:
        return None
    kind, style = fields[0].lower(), fields[1].lower()
    ref = None
    if width == 900 and kind == "icon" and len(fields) == 6:
        ref = fields.pop()
    elif width == 900 and kind == "label" and len(fields) >= 6:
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
    if x > width or y > 400:
        return None
    if kind == "icon":
        if style not in ART or len(points) != 3 or not 16 <= points[2] <= min(width, 400):
            return None
        # Match sketchParts in web/scene.js so previews and API clients agree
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
        if not label or len(label) > 48 or not label.isprintable():
            return None
        stroke["text"] = label
        if ref:
            stroke["owner"] = ref
    elif kind == "circle":
        if len(points) != 3 or not 2 <= points[2] <= min(x, width - x, y, 400 - y):
            return None
    elif kind == "box":
        if len(points) != 4 or not 1 <= points[2] <= width - x or not 1 <= points[3] <= 400 - y:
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
