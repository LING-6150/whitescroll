"""Check a saved wb_get_scene structuredContent object or an array of scenes offline.

python -B -m src.layout_audit tmp/scenes.json --html tmp/audit.html

Save structuredContent or its MCP/JSON-RPC wrapper. Accept up to 2 MiB,
256 scenes and 512 objects per scene. Keep the first 256 findings per scene.
Print JSON to stdout. An optional new HTML file shows the geometry used for review.
Render bounds combine every line in one object, including whitespace and nested
icon text. With no render data, use the object's frame and skip overflow detection.
Only straight arrow shafts are checked. Links and ink are omitted.
"""
import argparse
from html import escape
from itertools import combinations
import json
from pathlib import Path

from .lean.generated import geometry_rules


def number(data, key):
    n = data.get(key)
    if type(n) not in (int, float) or not -1e6 <= n <= 1e6:
        raise ValueError(f"Missing or invalid {key}")
    return n


def rect(data):
    if not isinstance(data, dict):
        raise ValueError("Expected a rectangle")
    x, y, w, h = (number(data, key) for key in "xywh")
    if w <= 0 or h <= 0:
        raise ValueError("Rectangle dimensions must be positive")
    return x, y, x+w, y+h


def crosses(segment, box):
    """Clip the finite shaft against the open box. Edge contact is fine."""
    x, y, u, v = segment
    if x == u and y == v:
        return False
    start, end = 0, 1
    for origin, delta, low, high in ((x, u-x, box[0], box[2]), (y, v-y, box[1], box[3])):
        if delta == 0:
            if not low < origin < high:
                return False
        else:
            a, b = sorted(((low-origin)/delta, (high-origin)/delta))
            start, end = max(start, a), min(end, b)
    return start < end


def audit(scene):
    """Return JSON-ready findings and their evidence in world coordinates."""
    if isinstance(scene, dict):
        scene = scene.get("result", scene)
    if isinstance(scene, dict):
        scene = scene.get("structuredContent", scene)
    if not isinstance(scene, dict) or not isinstance(scene.get("objects"), list):
        raise ValueError("Expected wb_get_scene data with objects")
    name = scene.get("name", "Scene")
    if not isinstance(name, str):
        raise ValueError("Expected a plain-text scene name")
    objects = scene["objects"]
    if len(objects) > 512:
        raise ValueError("At most 512 objects per scene")
    canvas = rect(scene.get("canvas"))
    left, top, right, bottom = canvas
    labels, arrows, seen, findings = {}, {}, set(), []
    total = 0

    def flag(kind, *ids):
        nonlocal total
        total += 1
        if len(findings) < 256:
            findings.append({"kind": kind, "ids": ids})

    for obj in objects:
        if not isinstance(obj, dict) or not isinstance(obj.get("type"), str):
            raise ValueError("Expected a board object with a type")
        key = obj.get("id")
        if not isinstance(key, str) or not key or len(key) > 128 or key in seen:
            raise ValueError("Expected distinct object IDs up to 128 characters")
        seen.add(key)
        if obj["type"] == "arrow":
            x, y = number(obj, "x"), number(obj, "y")
            arrows[key] = (x+number(obj, "ax"), y+number(obj, "ay"),
                           x+number(obj, "bx"), y+number(obj, "by"))
        elif "text" in obj:
            detail = obj.get("detail", "")
            if not isinstance(obj["text"], str) or not isinstance(detail, str):
                raise ValueError("Expected plain text")
            render = obj.get("render")
            if render is not None:
                if not isinstance(render, dict) or type(render.get("overflow")) is not bool:
                    raise ValueError("Invalid render metrics")
                if render["overflow"]:
                    flag("text-overflow", key)
                if "view" in render:
                    view = render["view"]
                    if not isinstance(view, dict) or view.keys() != {"minFontPx", "lineOverlap"}:
                        raise ValueError("Invalid view measurements")
                    pixels = number(view, "minFontPx")
                    overlap = number(view, "lineOverlap")
                    if pixels < 0 or not 0 <= overlap <= 1:
                        raise ValueError("View measurements are outside their allowed ranges")
                    if geometry_rules.small_text(pixels):
                        flag("small-screen-text", key)
                    if geometry_rules.crowded_lines(overlap):
                        flag("crowded-lines", key)
                box = rect(render.get("bounds"))
            else:
                if not obj["text"].strip() and not detail.strip():
                    continue
                box = rect(obj)
            labels[key] = {"text": (obj["text"].strip() or detail)[:64], "bounds": box, "estimated": render is None}
            if box[0] < left or box[1] < top or box[2] > right or box[3] > bottom:
                flag("outside-canvas", key)

    for (a, first), (b, second) in combinations(labels.items(), 2):
        x, y, u, v = first["bounds"]
        p, q, r, s = second["bounds"]
        if x < r and p < u and y < s and q < v:
            flag("text-overlap", a, b)
    for arrow, segment in arrows.items():
        for key, label in labels.items():
            if crosses(segment, label["bounds"]):
                flag("arrow-through-text", arrow, key)
    return {"name": name[:120], "canvas": canvas, "labels": labels,
            "arrows": arrows, "total": total, "findings": findings}


def report(results):
    yield """<!doctype html><meta charset="utf-8"><title>Whitescroll layout audit</title>
<style>
body{max-width:900px;margin:2em auto;padding:0 1em;font:16px/1.45 system-ui;color:#163449}
section{break-inside:avoid;border-top:1px solid #b4c8d5;padding:1em 0;overflow-wrap:anywhere}
svg{display:block;width:100%;max-height:75vh;background:#f2f6fa}rect{fill:#fff;stroke:#869baa;stroke-width:2}
text{font:17px system-ui;fill:#163449}.label{fill:#167360;fill-opacity:.16;stroke:#167360}
.issue{stroke:#cb3a26;fill:#cb3a26;fill-opacity:.20}line{stroke:#305271;stroke-width:3}
</style><h1>Whitescroll layout audit</h1>
<p>Red marks possible conflicts. Solid boxes show combined text bounds, including gaps
between lines. Nested SVG icons may distort these bounds. Dashed boxes use the frame
as an estimate and skip overflow checks.
Overflow includes browser text compression. Lines show straight arrow shafts only.
Small screen text and crowded lines describe the captured view when available.
Links, icons and ink are omitted. Hover over a box for its text and ID.</p>"""
    flagged = sum(bool(item["findings"]) for item in results)
    yield f'<p><b>Scenes to review · {flagged} / {len(results)}</b></p>'
    for i, result in enumerate(results, 1):
        findings, labels = result["findings"], result["labels"]
        marked = {key for issue in findings for key in issue["ids"]}
        yield f'<section><h2>{i}. {escape(result["name"])}</h2>'
        x, y, u, v = result["canvas"]
        boxes = [result["canvas"], *(label["bounds"] for label in labels.values())]
        left, top, right, bottom = zip(*boxes)
        width, height = max(right)-min(left)+48, max(bottom)-min(top)+48
        yield (f'<svg viewBox="{min(left)-24} {min(top)-24} {width} {height}">'
               f'<rect x="{x}" y="{y}" width="{u-x}" height="{v-y}"/>')
        ids, captions = {}, []
        for j, (key, label) in enumerate(labels.items(), 1):
            ids[key] = j
            x, y, u, v = label["bounds"]
            dash = 'stroke-dasharray="6 4"' if label["estimated"] else ''
            css = "issue" if key in marked else "label"
            yield (f'<rect class="{css}" x="{x}" y="{y}" width="{u-x}" height="{v-y}" {dash}>'
                   f'<title>{escape(key)} · {escape(label["text"])}</title></rect>')
            # Use another corner when two nearly coincident boxes share a caption.
            for cx, cy in ((x, y-5), (u-10, v+18), (x, v+18), (u-10, y-5)):
                if all(abs(cx-a) >= 32 or abs(cy-b) >= 20 for a, b in captions):
                    captions.append((cx, cy))
                    yield f'<text x="{cx}" y="{cy}">{j}</text>'
                    break
        for key, (x, y, u, v) in result["arrows"].items():
            css = "issue" if key in marked else ""
            yield (f'<line class="{css}" x1="{x}" y1="{y}" x2="{u}" y2="{v}">'
                   f'<title>{escape(key)}</title></line>')
        yield '</svg>'
        if not findings:
            yield '<p>No conflicts detected.</p>' if labels else '<p>No text to check.</p>'
        if result["total"] > len(findings):
            yield f'<p>Showing the first {len(findings)} of {result["total"]} findings.</p>'
        for issue in findings:
            parts = [f'#{ids[k]} {escape(labels[k]["text"])} ({escape(k)})'
                     if k in labels else escape(k) for k in issue["ids"]]
            yield f'<p><strong>{issue["kind"]}</strong> · {" and ".join(parts)}</p>'
        yield '</section>'


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", type=Path)
    parser.add_argument("--html", type=Path, help="Create a standalone visual report (new file only)")
    args = parser.parse_args()
    try:
        with args.input.open("rb") as source:
            data = source.read(2**21+1)
        if len(data) > 2**21:
            raise ValueError("Input exceeds 2 MiB")
        scenes = json.loads(data.decode("utf-8"))
        if not isinstance(scenes, list):
            scenes = [scenes]
        if not 1 <= len(scenes) <= 256:
            raise ValueError("Expected 1 to 256 scenes")
        results = [audit(scene) for scene in scenes]
        if args.html:
            html = "\n".join(report(results)).encode("utf-8")
            with args.html.open("xb") as output:
                output.write(html)
        print(json.dumps(results, indent=2))
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
