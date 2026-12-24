"""One illustration queue for local Krea2 and OpenAI ImageGen, with reusable PNGs."""
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
import re
import struct
import subprocess
import threading
import time
import uuid

from .model_api import IMAGE_SIZE, ModelError
from ..planner import RESOURCES, TMP, clean, encode
from .runtime_limits import free_ram, free_vram, image_route
from ..settings import ENCODER, KREA, KREA_ROOT, runtime_path

CACHE = RESOURCES / "krea2"
IMAGEGEN_CACHE = RESOURCES / "imagegen"
ENGINES = ("imagegen", "krea2")
CHART = re.compile(r"\b(?:(?:bar|column|line|scatter)[ -]?(?:chart|graph|plot)s?|scattergrams?)\b"
                   r"|柱状图|条形图|折线图|散点图", re.I)
CLI = runtime_path("krea_cli", "KREA_CLI")
CUDA = runtime_path("cuda", "CUDA")
DIFFUSION = runtime_path("krea_diffusion", base=KREA_ROOT)
VAE = runtime_path("krea_vae", base=KREA_ROOT)
FILES = (CLI, DIFFUSION, ENCODER, VAE)
SIZE = KREA["size"]
STEPS = KREA["steps"]
STYLE = ("Detailed educational illustration, natural history textbook plate, precise shapes, "
         "rich colors, a single coherent scene, clean background, no letters, no text, no labels. ")
HIDDEN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def installed():
    return KREA["enabled"] and all(path.is_file() for path in FILES)


def validate_request(payload):
    if (not isinstance(payload, dict) or "scene" not in payload or payload.keys() - {"scene", "engine"}
            or ("engine" in payload and payload["engine"] not in ENGINES)):
        raise ValueError("Supply a scene and optionally an engine (imagegen or krea2).")
    scene = clean(payload["scene"], 600)
    if CHART.search(scene) or (re.search(r"\b(?:charts?|bars (?:for|with|showing))\b", scene, re.I)
                               and re.search(r"\d", scene) and not re.search(r"\bflow[ -]chart\b", scene, re.I)):
        raise ValueError("Use the graph editor or render_graphic for precise charts.")
    return {**payload, "scene": scene}


def image_path(key, engine=None):
    if not isinstance(key, str) or not re.fullmatch("[0-9a-f]{64}", key):
        raise ValueError("Invalid illustration ID")
    hosted = IMAGEGEN_CACHE / (key + ".png")
    if engine == "imagegen" or (engine is None and hosted.is_file()):
        return hosted
    return CACHE / (key + ".png")


def image_engine(key):
    return "imagegen" if image_path(key, "imagegen").is_file() else "krea2"


def images():
    files = (p for folder in (CACHE, IMAGEGEN_CACHE) for p in folder.glob("*.png"))
    return [p.stem for p in sorted(files, key=lambda p: p.stat().st_mtime, reverse=True)
            if re.fullmatch("[0-9a-f]{64}", p.stem)]


def image_key(scene):
    version = [(p.name, p.stat().st_size, p.stat().st_mtime_ns) for p in FILES]
    return hashlib.sha256(encode([version, STYLE, scene, SIZE, STEPS])).hexdigest()


def check_png(path, size=SIZE):
    with path.open("rb") as stream:
        header = stream.read(24)
        if len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
            raise ValueError("Invalid illustration")
        width, height = struct.unpack(">II", header[16:24])
        if size is None:
            if not (256 <= width <= 4096 and 256 <= height <= 4096):
                raise ValueError("Invalid illustration size")
        elif (width, height) != (size, size):
            raise ValueError("Unexpected illustration size")
        stream.seek(-8, 2)
        if stream.read() != b"IEND\xaeB\x60\x82":
            raise ValueError("Truncated illustration")


def render_imagegen(remote, body, key):
    # Keep only a safe message on the Future. Exceptions retain the request and key via tracebacks.
    target = TMP / ("imagegen-" + uuid.uuid4().hex + ".png")
    try:
        TMP.mkdir(exist_ok=True)
        IMAGEGEN_CACHE.mkdir(parents=True, exist_ok=True)
        try:
            target.write_bytes(remote.generate_image(body))
            check_png(target, None if body.get("engine") == "codex-plan" else IMAGE_SIZE)
            target.replace(image_path(key, "imagegen"))
        finally:
            target.unlink(missing_ok=True)
    except ModelError as exc:
        return str(exc)
    except (ValueError, OSError):
        return "Cannot save a complete ImageGen PNG. Check the image model and available storage."


def render(scene, key, stopping):
    TMP.mkdir(exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    target = TMP / ("krea-" + uuid.uuid4().hex + ".png")
    route = image_route(free_vram(), free_ram())
    command = [str(CLI), "--diffusion-model", str(DIFFUSION), "--llm", str(ENCODER), "--vae", str(VAE),
               "-p", STYLE + scene, "--cfg-scale", "1", "--steps", str(STEPS),
               "-W", str(SIZE), "-H", str(SIZE), "-s", str(int(key[:7], 16)), "--rng", "cpu",
               "--backend", route.backend, "--params-backend", "disk",
               "--max-vram", str(route.budget_mib / 1024), "--flash-attn", "on", "--disable-image-metadata",
               "-t", str(route.threads), "-o", str(target)]
    if route.tile_decoder:
        command.extend(["--vae-tiling", "--vae-tile-size", str(KREA["tile_size"]), "--vae-tile-overlap", "0.2"])
    env = dict(os.environ, TMP=str(TMP), TEMP=str(TMP), TMPDIR=str(TMP))
    env["PATH"] = os.pathsep.join([str(CLI.parent), str(CUDA), env.get("PATH", "")])
    started = time.monotonic()
    try:
        with (TMP / "krea.log").open("wb") as log:
            log.write(encode(vars(route)) + b"\n")
            log.flush()
            proc = subprocess.Popen(command, cwd=TMP, env=env, stdout=log, stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, creationflags=HIDDEN)
            try:
                while proc.poll() is None:
                    if stopping.wait(1) or time.monotonic() - started > KREA["timeout_seconds"]:
                        raise RuntimeError("Krea2 stopped before the illustration was ready.")
                    free = free_vram()
                    if free is not None and free < KREA["stop_vram_mib"]:
                        raise RuntimeError("Krea2 stopped to preserve free GPU memory. Retry when memory is available.")
                    available = free_ram()
                    if available is not None and available < KREA["stop_ram_mib"]:
                        raise RuntimeError("Krea2 stopped to preserve free system memory.")
                if proc.returncode:
                    raise RuntimeError("Krea2 failed. Check tmp/krea.log.")
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
        check_png(target)
        target.replace(image_path(key))
    finally:
        target.unlink(missing_ok=True)


class Renderer:
    def __init__(self):
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="illustration")
        self.jobs = OrderedDict()
        self.lock = threading.Lock()
        self.stopping = threading.Event()

    def submit(self, scene, remote=None, *, image_model=None):
        scene = validate_request({"scene": scene})["scene"]
        if remote:
            body = remote.image_request(STYLE + scene, image_model)
            key = hashlib.sha256(encode(body)).hexdigest()
            task = (render_imagegen, remote, body, key)
        else:
            if image_model is not None:
                raise ValueError("Only ImageGen accepts an image model ID.")
            if not KREA["enabled"]:
                raise RuntimeError("Krea2 is disabled in the machine settings.")
            if not installed():
                raise RuntimeError("Krea2 files are unavailable. Check the local runtime and weights.")
            key = image_key(scene)
            task = (render, scene, key, self.stopping)
        with self.lock:
            if image_path(key).is_file():
                return dict(id=key, state="ready", cached=True)
            job = self.jobs.get(key)
            if not job or job.done():
                if sum(not f.done() for f in self.jobs.values()) >= 4:
                    raise RuntimeError("Illustration queue is full. Try again after an image finishes.")
                self.jobs[key] = self.pool.submit(*task)
                self.jobs.move_to_end(key)
                while len(self.jobs) > 64:
                    self.jobs.popitem(last=False)
        return self.status(key)

    def status(self, key):
        if image_path(key).is_file():
            return dict(id=key, state="ready")
        with self.lock:
            job = self.jobs.get(key)
        if job is None or job.cancelled():
            return dict(id=key, state="missing")
        if not job.done():
            return dict(id=key, state="rendering" if job.running() else "queued")
        error = job.exception()
        if error:
            message = str(error) if isinstance(error, RuntimeError) else "Cannot render image. Check tmp/krea.log."
            return dict(id=key, state="failed", error=message)
        if message := job.result():
            return dict(id=key, state="failed", error=message)
        return dict(id=key, state="ready" if image_path(key).is_file() else "missing")

    def close(self):
        self.stopping.set()
        self.pool.shutdown(wait=True, cancel_futures=True)

    def busy(self):
        with self.lock:
            return any(not job.done() for job in self.jobs.values())

