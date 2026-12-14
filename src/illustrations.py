"""One local Krea2 renderer. Keep generated PNGs reusable without retaining prompts."""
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

from .planner import RESOURCES, TMP, clean, encode
from .runtime_limits import free_ram, free_vram, image_route
from .settings import ENCODER, KREA, KREA_ROOT, runtime_path

CACHE = RESOURCES / "krea2"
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


def image_path(key):
    if not isinstance(key, str) or not re.fullmatch("[0-9a-f]{64}", key):
        raise ValueError("Invalid illustration ID")
    return CACHE / (key + ".png")


def images():
    return [p.stem for p in sorted(CACHE.glob("*.png"), key=lambda p: p.stat().st_mtime, reverse=True)
            if re.fullmatch("[0-9a-f]{64}", p.stem)]


def image_key(scene):
    version = [(p.name, p.stat().st_size, p.stat().st_mtime_ns) for p in FILES]
    return hashlib.sha256(encode([version, STYLE, scene, SIZE, STEPS])).hexdigest()


def check_png(path, size=SIZE):
    with path.open("rb") as stream:
        header = stream.read(24)
        if (header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR"
                or struct.unpack(">II", header[16:24]) != (size, size)):
            raise ValueError("Invalid Krea2 image")
        stream.seek(-8, 2)
        if stream.read() != b"IEND\xaeB\x60\x82":
            raise ValueError("Truncated Krea2 image")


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
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="krea")
        self.jobs = OrderedDict()
        self.lock = threading.Lock()
        self.stopping = threading.Event()

    def submit(self, scene):
        scene = clean(scene, 600)
        if not KREA["enabled"]:
            raise RuntimeError("Krea2 is disabled in the machine settings.")
        if not installed():
            raise RuntimeError("Krea2 files are unavailable. Check the local runtime and weights.")
        key = image_key(scene)
        with self.lock:
            if image_path(key).is_file():
                return dict(id=key, state="ready", cached=True)
            job = self.jobs.get(key)
            if not job or job.done():
                if sum(not f.done() for f in self.jobs.values()) >= 4:
                    raise RuntimeError("Krea2 queue is full. Try again after an image finishes.")
                self.jobs[key] = self.pool.submit(render, scene, key, self.stopping)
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
        return dict(id=key, state="ready" if image_path(key).is_file() else "missing")

    def close(self):
        self.stopping.set()
        self.pool.shutdown(wait=True, cancel_futures=True)

    def busy(self):
        with self.lock:
            return any(not job.done() for job in self.jobs.values())

