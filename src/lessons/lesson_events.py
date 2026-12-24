"""Incremental previews for streamed lesson text, cards and drawings."""
import json
import re

from ..drawing.drawing_commands import slide_drawing, step_drawings
from .lesson_validation import lesson_text
from ..planner import ART


SLIDE_FIELD = re.compile(
    r'"(title|scene|notes|narrative|question|answer|example|drawing)"\s*:\s*"((?:[^"\\]|\\.)*)("?)'
    r'|"(items|steps)"\s*:\s*\[')
CARD_START = re.compile(r'\[\s*("(?:[^"\\]|\\.)*")\s*,\s*"((?:[^"\\]|\\.)*)')
STEP_START = re.compile(r'\s*,?\s*\{')
STEP_VALUE = re.compile(r'\s*,?\s*"(say|label|fact|icon|view)"\s*:\s*"((?:[^"\\]|\\.)*)("?)')
STEP_ADD = re.compile(r'\s*,?\s*"add"\s*:\s*')
STEP_END = re.compile(r'\s*\}')
DECODER = json.JSONDecoder()


def card_events(text, start, sent):
    """Preview the current fact, then send one complete card with its icon."""
    for index in range(3):
        while start < len(text) and text[start] in " \t\n\r,":
            start += 1
        if start == len(text) or text[start] == "]":
            return
        try:
            card, start = DECODER.raw_decode(text, start)
        except json.JSONDecodeError:
            match = CARD_START.match(text, start)
            if match and ("draft", match.end()) not in sent:
                try:
                    label = lesson_text(json.loads(match[1]), 80)
                    detail = json.loads('"' + match[2] + '"')
                    detail.encode()
                except ValueError:
                    return  # Wait for a complete Unicode escape.
                if len(detail) <= 210:
                    sent.add(("draft", match.end()))
                    yield {"event": "card_preview", "label": label, "detail": detail}
            return
        if index in sent:
            continue
        if isinstance(card, dict) and card.keys() - {"icon"} in ({"label", "fact"}, {"label", "detail"}):
            card = [card["label"], card.get("detail", card.get("fact")), card.get("icon")]
        if not isinstance(card, list) or len(card) not in (2, 3):
            return
        label, detail, *icons = card
        icon = icons[0] if icons else None
        try:
            label, detail = lesson_text(label, 80), lesson_text(detail, 210)
        except ValueError:
            return  # Leave diagnostics to final validation.
        sent.add(index)
        yield {"event": "card", "label": label, "detail": detail,
               "icon": icon if isinstance(icon, str) and icon in ART else None}


def _step_rows(text, start):
    """Collect preview fields up to the current token, but only budget closed rows."""
    rows, additions = [], []
    for _ in range(6):
        row = STEP_START.match(text, start)
        if not row:
            break
        start = row.end()
        fields = []
        rows.append(fields)
        addition = None
        while True:
            if match := STEP_VALUE.match(text, start):
                fields.append(match)
                start = match.end()
                if not match[3]:
                    return rows, additions, False
            elif match := STEP_ADD.match(text, start):
                try:
                    addition, start = DECODER.raw_decode(text, match.end())
                except json.JSONDecodeError:
                    return rows, additions, False
            else:
                break
        end = STEP_END.match(text, start)
        if not end:
            return rows, additions, False
        start = end.end()
        additions.append(addition)
    return rows, additions, text[start:].lstrip().startswith("]")


def step_events(text, start, sent, svg):
    """Preview the sentence, card and validated strokes of each step in order."""
    rows, additions, complete = _step_rows(text, start)
    groups = step_drawings(additions, complete=complete) if svg else None
    strokes = []
    for index, fields in enumerate(rows):
        values = {}
        for match in fields:
            field, value, closed = match.groups()
            try:
                value = json.loads('"' + value + '"')
                value.encode()
                values[field] = value
                key = (index, field, match.end())
                if field == "say" and key not in sent and value.strip(" :："):
                    story = lesson_text(value, 178)
                    sent.add(key)
                    yield dict(event="step", index=index, text=story)
                elif field == "fact" and key not in sent and "label" in values and len(value) <= 210:
                    label = lesson_text(values["label"], 80)
                    sent.add(key)
                    yield dict(event="card_preview", index=index, label=label, detail=value)
                elif field == "icon" and closed and index not in sent and {"label", "fact"} <= values.keys():
                    label, detail = lesson_text(values["label"], 80), lesson_text(values["fact"], 210)
                    sent.add(index)
                    yield dict(event="card", index=index, label=label, detail=detail,
                               icon=value if value in ART else None)
            except ValueError:
                return  # Wait for a complete escape or the final validation error.
        if svg:
            group = next(groups, None)
            if group is None:
                return  # Pending row or leading labels. Keep later cards unsent.
            strokes.extend(group)
            key = ("strokes", len(strokes))
            if group and key not in sent:
                sent.add(key)
                yield dict(event="drawing", index=index, drawing=list(strokes))


def slide_events(text, sent, *, svg=False, guided=False, header_only=False):
    """Preview the learner's text and validated drawing commands as they arrive."""
    for match in SLIDE_FIELD.finditer(text):
        name, value, closed, group = match.groups()
        # Card labels can disambiguate a repeated heading. Defer other
        # free-form fields to the complete slide and its component checks.
        if header_only and not group and name not in ("title", "scene"):
            continue
        if group:
            if group == "steps" and guided:
                yield from step_events(text, match.end(), sent, svg and not header_only)
            elif group == "items":
                yield from card_events(text, match.end(), sent)
            continue
        if name in sent or (name == "drawing" and not svg) or (not closed and name in ("title", "scene", "answer")):
            continue
        try:
            value = json.loads('"' + value + '"')
            value.encode()
        except ValueError:
            if closed:
                raise
            continue  # A unicode escape can span several streamed chunks.
        if closed:
            sent.add(name)
        if name == "drawing":
            # Never forward model markup or a half-written coordinate to the browser.
            if not closed:
                value = value[:max(0, value.rfind("|"), value.rfind("\n"))]
            if value and ("drawing", len(value)) not in sent:
                sent.add(("drawing", len(value)))
                if strokes := slide_drawing(value):
                    yield {"event": "drawing", "drawing": strokes}
            continue
        if value.strip(" :："):
            yield {"event": name, "text": lesson_text(value, 600)}


COUNT_PREFIX = re.compile(r'^\s*(?:\x60{3}(?:json)?\s*)?\{\s*"slide_count"\s*:\s*(\d+)\s*,')
