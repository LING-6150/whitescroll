"""Build a keyless static site or a standalone HTML file for offline sharing."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

from .lessons.classroom import SQUARE_STEPS, local_chat, normalize_request
from .lessons.lesson_questions import QUESTIONS, question_groups
from .planner import ART, LAYOUTS, RESOURCES, ROOT, TMP, encode
from .drawing.vectors import RAMP
from .web_assets import ASSETS, START, START_PAGE, WEB, read_asset

# The static site opens on the first screen and keeps the whiteboard beside it.
BOARD = "board.html"
PUBLISHED = (*ASSETS, "demo.json", BOARD, *START)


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


def examples():
    """Compile only the reviewed synthetic class exports, never a local shelf."""
    from .mcp_tools import TOOLS

    for entry in json.loads((WEB / "demo/examples.json").read_bytes()):
        file, options = entry["file"], entry["options"]
        book = file["book"]
        pages = book["state"]["pages"]
        if (set(file) != {"format", "version", "book"} or file["format"] != "whitescroll-class"
                or file["version"] != 2
                or set(book) != {"topic", "level", "state", "completed", "slideCount", "outline"}
                or set(book["state"]) != {"index", "pages"}
                or not (book["completed"] == book["slideCount"] == len(pages) == len(book["outline"]))
                or any(set(page) != {"id", "name", "objects", "lesson"} for page in pages)):
            raise ValueError("Expected a complete, shared class without session data.")
        comparisons = []
        for index, page in enumerate(pages):
            lesson = page["lesson"]
            if "study" not in lesson:
                continue
            for target, _ in lesson["entities"]:
                for value in options.get(target, []):
                    args = dict(study=lesson["study"], target=target, value=value, language=entry["language"])
                    reading = TOOLS["measure_study"].call(dict(op="study_reading", title=entry["label"], args=args))
                    comparisons.append(dict(page=index, target=target, value=value, reading=reading))
        if not comparisons or {row["target"] for row in comparisons} != set(options):
            raise ValueError("Each example change needs a measured object.")
        yield dict(label=entry["label"], language=entry["language"], file=file, comparisons=comparisons)


def licensed(page):
    # Keep charset and CSP first, including in both standalone builds.
    notice = b"\n\n".join((ROOT / name).read_bytes().strip() for name in ("NOTICE", "LICENSE"))
    if page.count(b"</head>") != 1 or b"--" in notice:
        raise ValueError("Cannot embed the code license in the page")
    return page.replace(b"</head>", b"<!-- " + notice + b"\n-->\n</head>")


def start_page():
    """Embed the saved figures so the first screen needs no second request."""
    from .demo_start import figures

    slot = b'<script type="application/json" id="figures">{}</script>'
    page = read_asset(START_PAGE)
    if page.count(slot) != 1:
        raise ValueError("Cannot embed the figures in the first screen")
    return licensed(page).replace(slot, slot.replace(b"{}", encode(figures()).replace(b"<", rb"\u003c")))


def assets():
    data = {"/art.json": ART, "/api/resources": LAYOUTS,
            "/api/example": json.loads((RESOURCES / "photosynthesis.json").read_bytes()),
            "questions": QUESTIONS, "answers": list(answers()), "examples": list(examples())}
    for rule in data["answers"]:
        rule["groups"] = question_groups(rule, rule["stepId"], rule.get("motion"))
    for name in ASSETS:
        content = read_asset(name)
        if name == "index.html":
            if content.count(b'<html lang="en">') != 1:
                raise ValueError("Cannot mark the static demo in index.html")
            content = content.replace(b'<html lang="en">', b'<html lang="en" data-demo>')
            content = licensed(content.replace(
                b"</head>", b'<link rel="stylesheet" href="demo/demo-start.css">\n</head>'))
        yield name, content
    yield "demo.json", encode(data)


def prepare_output(output):
    """Allow only published paths. Never follow links or ship unrelated files."""
    output.mkdir(exist_ok=True)
    expected = {Path(name) for name in PUBLISHED}
    directories = {path.parent for path in expected}
    # A site built before the directory split can be upgraded in place.
    legacy = {path.name: path for path in expected if path.parent != Path(".")}
    moves = []
    if output.resolve() != output:
        raise ValueError(f"Expected a regular demo directory at {output}.")
    for item in output.rglob("*"):
        rel = item.relative_to(output)
        if item.resolve() == item:
            if item.is_dir() and rel in directories:
                continue
            if item.is_file() and rel in expected:
                continue
            if item.is_file() and rel.as_posix() in legacy:
                dest = output / legacy[item.name]
                if not dest.exists():
                    moves.append((item, dest))
                    continue
        raise ValueError(f"Unexpected files in {output}. Move them before rebuilding the demo.")
    for directory in directories:
        (output / directory).mkdir(parents=True, exist_ok=True)
    for old, new in moves:
        old.rename(new)


def build(*, single_file=False):
    TMP.mkdir(exist_ok=True)
    output = TMP / "demo"
    # Stage only the shared public list. Keep private configuration, cached
    # illustrations and other files out of the published directory.
    with TemporaryDirectory(dir=TMP) as temp:
        site = Path(temp)
        for name, content in assets():
            target = site / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        if single_file:
            return standalone(site)
        (site / "index.html").rename(site / BOARD)
        (site / "index.html").write_bytes(start_page())
        for name in START:
            target = site / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(read_asset(name))
        prepare_output(output)
        for name in PUBLISHED:
            (site / name).replace(output / name)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--single-file", action="store_true",
                        help="Build tmp/whitescroll.html using esbuild instead of the static directory")
    print(f"Built static demo in {build(single_file=parser.parse_args().single_file)}")
