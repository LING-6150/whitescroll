"""Build a keyless static site or a standalone HTML file for offline sharing."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from .classroom import SQUARE_STEPS, local_chat, normalize_request
from .lesson_questions import QUESTIONS, question_groups
from .planner import ART, LAYOUTS, RESOURCES, ROOT, TMP, encode
from .vectors import RAMP

WEB = ROOT / "web"
ASSETS = (
    "index.html", "style.css", "app.js", "runtime.js", "demo-data.js", "demo-start.css",
    "viewport.js", "selection.js", "gestures.js",
    "stroke.js",
    "board.js", "graphics.js", "icons.js", "repair.js", "scene.js",
    "classroom.js", "classroom.css", "class-file.js", "class-transfer.js", "library.js", "library.css",
    "shelf.js", "class-capacity.js", "draft-parts.js", "draft-transfer.js",
    "narration.js", "lesson-playback.js", "lesson-stream.js",
    "force-playback.js", "vector-playback.js", "ramp-change.js", "ramp-prediction.js",
    "square-lab.js", "square-graph.js", "square-graph.css", "square-ink.js", "square-ink.css",
    "krea.js", "model-settings.js",
)


def explanation(topic, step, objects, question):
    selection = dict(pageId="page", stepId=step, selectedIds=[objects[0]["id"]],
                     revision="revision", requestId="request", objects=objects)
    data = normalize_request("chat", dict(board=True, topic=topic, page=topic, level="Intermediate",
                                          selection=selection, question=question))
    events = local_chat(data)
    if not events or events[-1]["event"] != "done" or events[-1]["result"]["expand"]:
        raise ValueError(f"Expected a local explanation for {topic}, {step}, {question}")
    return events[-1]["result"]["answer"]


def answers():
    for step, parts in SQUARE_STEPS.items():
        for part, label in parts.items():
            formula = dict(type="formula", label=label, expression=parts["line"], part=part)
            objects = [dict(formula, id="formula")]
            en, zh = (("Why this step?", "这一步为什么？") if part == "line"
                      else ("Why this term?", "这一项是什么意思？"))
            yield dict(formula, stepId=step,
                       en=explanation("Complete the square", step, objects, en),
                       zh=explanation("Complete the square", step, objects, zh))

    # Magnitudes can change in the calculator. Only the direction and the
    # presence of friction matter to this particular local rule.
    for motion, sign in (("up", "1"), ("down", "-1")):
        topic = f"Friction on a 2 kg wooden block sliding {motion} a 30° ramp, μₖ = 0.20, g = 9.8 m/s²."
        for label, axis in (("Weight", RAMP["weight"]), ("Normal", RAMP["normal"]),
                            ("Friction", RAMP["directions"][sign]["axis"])):
            step = "step-3" if label == "Friction" else "step-2"
            objects = [dict(id="force", type="arrow", label=label, points=[0, 0, *axis]),
                       dict(id="card", type="card", text=label, detail="")]
            yield dict(type="arrow", label=label, stepId=step, motion=motion, axis=axis,
                       en=explanation(topic, step, objects, "Why does it point this way?"),
                       zh=explanation(topic, step, objects, "它为什么朝这个方向？"))


def standalone(site):
    """Bundle only the freshly staged public assets. No build tool runs in the browser."""
    tool = shutil.which("esbuild")
    if not tool:
        raise SystemExit("Single-file export needs esbuild on PATH. For a static site, run python -B -m src.demo")
    script = subprocess.run(
        [tool, "app.js", "--bundle", "--format=esm", "--minify"],
        cwd=site, stdout=subprocess.PIPE, check=True,
    ).stdout.decode("utf-8")
    html = (site / "index.html").read_text(encoding="utf-8")
    for name in ASSETS:
        if name.endswith(".css"):
            link = f'<link rel="stylesheet" href="{name}">'
            style = (site / name).read_text(encoding="utf-8")
            if html.count(link) != 1 or "</style" in style.lower():
                raise ValueError(f"Cannot embed {name}")
            html = html.replace(link, f"<style>{style}</style>")
    entry = '<script type="module" src="app.js"></script>'
    if html.count(entry) != 1 or "</script" in script.lower():
        raise ValueError("Cannot embed the demo entry point")
    # Prevent lesson text or SVG content from closing the JSON script element.
    data = (site / "demo.json").read_text(encoding="utf-8").replace("<", r"\u003c")
    html = html.replace(entry, f'<script type="application/json" id="demoData">{data}</script>\n'
                              f'  <script type="module">{script}</script>')
    result = site / "whitescroll.html"
    result.write_text(html, encoding="utf-8")
    return result.replace(TMP / result.name)


def assets():
    data = {"/art.json": ART, "/api/resources": LAYOUTS,
            "/api/example": json.loads((RESOURCES / "photosynthesis.json").read_bytes()),
            "questions": QUESTIONS, "answers": list(answers())}
    for rule in data["answers"]:
        rule["groups"] = question_groups(rule, rule["stepId"], rule.get("motion"))
    for name in ASSETS:
        source = WEB / name
        if source.is_symlink():
            raise ValueError(f"Expected a regular web asset: {name}")
        content = source.read_bytes()
        if name == "index.html":
            if content.count(b'<html lang="en">') != 1:
                raise ValueError("Cannot mark the static demo in index.html")
            content = content.replace(b'<html lang="en">', b'<html lang="en" data-demo>')
            # Keep charset and CSP first, including in both standalone builds.
            notice = (ROOT / "LICENSE").read_bytes().strip()
            if content.count(b"</head>") != 1 or b"--" in notice:
                raise ValueError("Cannot embed the code license in index.html")
            content = content.replace(b"</head>", b'<link rel="stylesheet" href="demo-start.css">\n'
                                      b"<!-- Whitescroll\n" + notice +
                                      b"\n-->\n</head>")
        yield name, content
    yield "demo.json", encode(data)


def build(*, single_file=False):
    TMP.mkdir(exist_ok=True)
    output = TMP / "demo"
    if not single_file:
        output.mkdir(exist_ok=True)
        if output.is_symlink() or any(
            item.is_symlink() or not item.is_file() or item.name not in (*ASSETS, "demo.json")
            for item in output.iterdir()
        ):
            raise ValueError(f"Unexpected files in {output}. Move them before rebuilding the demo.")
    # Stage from a fixed public list so stale files, private configuration
    # and generated illustrations cannot become part of the published site.
    with TemporaryDirectory(dir=TMP) as temp:
        site = Path(temp)
        for name, content in assets():
            (site / name).write_bytes(content)
        if single_file:
            return standalone(site)
        for item in site.iterdir():
            item.replace(output / item.name)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--single-file", action="store_true",
                        help="Build tmp/whitescroll.html using esbuild instead of the static directory")
    print(f"Built static demo in {build(single_file=parser.parse_args().single_file)}")
