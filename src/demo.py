"""Build the keyless static site under tmp/demo. Serve that directory alone."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .classroom import SQUARE_STEPS, local_chat, normalize_request
from .planner import ART, LAYOUTS, RESOURCES, ROOT, TMP, encode
from .vectors import RAMP

WEB = ROOT / "web"
ASSETS = (
    "index.html", "style.css", "app.js", "runtime.js", "demo-data.js",
    "board.js", "graphics.js", "icons.js", "repair.js", "scene.js",
    "classroom.js", "classroom.css", "class-file.js", "class-transfer.js", "library.js", "library.css",
    "force-playback.js", "ramp-change.js", "ramp-prediction.js",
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


def assets():
    """Both demo formats use only these public files and lesson data."""
    data = {"/art.json": ART, "/api/resources": LAYOUTS,
            "/api/example": json.loads((RESOURCES / "photosynthesis.json").read_bytes()),
            "answers": list(answers())}
    for name in ASSETS:
        source = WEB / name
        if source.is_symlink():
            raise ValueError(f"Expected a regular web asset: {name}")
        content = source.read_bytes()
        if name == "index.html":
            if content.count(b'<html lang="en">') != 1:
                raise ValueError("Cannot mark the static demo in index.html")
            content = content.replace(b'<html lang="en">', b'<html lang="en" data-demo>')
        yield name, content
    yield "demo.json", encode(data)


def build():
    TMP.mkdir(exist_ok=True)
    output = TMP / "demo"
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
        for item in site.iterdir():
            item.replace(output / item.name)
    return output


if __name__ == "__main__":
    print(f"Built static demo in {build()}")
