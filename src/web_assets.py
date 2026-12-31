"""Explicit public asset list for the app, static site and standalone builds."""
from pathlib import Path

from .settings import ROOT

WEB = ROOT / "web"
MIME = {".html": "text/html", ".css": "text/css", ".js": "text/javascript"}
APP = (
    "index.html",
    "app.js",
    "style.css",
    "board/board.js",
    "board/edits.js",
    "board/gestures.js",
    "board/graphics.js",
    "board/lesson-view.js",
    "board/repair.js",
    "board/constraints.js",
    "board/scene.js",
    "board/selection.js",
    "board/stroke.js",
    "board/viewport.js",
    "lessons/classroom.js",
    "lessons/classroom.css",
    "lessons/force-playback.js",
    "lessons/lesson-playback.js",
    "lessons/lesson-stream.js",
    "lessons/lesson-diagnostics.js",
    "lessons/narration.js",
    "lessons/vector-playback.js",
    "labs/ramp-change.js",
    "labs/ramp-prediction.js",
    "labs/square-graph.js",
    "labs/square-graph.css",
    "labs/square-ink.js",
    "labs/square-ink.css",
    "labs/square-lab.js",
    "library/library.js",
    "library/library.css",
    "storage/class-capacity.js",
    "storage/class-file.js",
    "storage/class-transfer.js",
    "storage/draft-parts.js",
    "storage/draft-transfer.js",
    "storage/constraint-rules.js",
    "storage/guard-rules.js",
    "storage/library-rules.js",
    "storage/worksheet-outputs.js",
    "storage/shelf.js",
    "models/krea.js",
    "models/model-settings.js",
    "shared/icons.js",
    "shared/runtime.js",
)
STATIC = {name: MIME[Path(name).suffix] for name in APP}
# Keep the offline adapter, demo styles and standalone lesson pages in the
# static site only. Each listed path is relative to the published site root.
ASSETS = (
    *APP,
    "demo/demo-data.js",
    "demo/demo-start.css",
    "demo/gauss-17.html",
    "demo/erdos-846.html",
)


def read_asset(name):
    if name not in ASSETS:
        raise ValueError("Unknown web asset.")
    source = WEB / name
    if source.resolve() != source or not source.is_file():
        raise ValueError(f"Expected a regular web asset: {name}")
    return source.read_bytes()
