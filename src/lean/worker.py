"""One private Lean process per Python process, shared by concurrent requests."""
import atexit
import hashlib
import json
import os
from pathlib import Path
from queue import Queue, Empty
import subprocess
from tempfile import TemporaryDirectory
from threading import Lock, Thread

from ..planner import ROOT, TMP
from ..settings import LEAN

SOURCE = ROOT / "src" / "lean"
MODULES = ("Intent", "Flow", "DirectedGraph", "Guards", "Geometry", "LessonHistory", "LessonGuard", "Science", "Shadow",
           "Formulas", "Library", "Numerical", "Gates", "LinglibUD", "Annotation")
GENERATORS = ("BoardLayout", "BoardRepair", "Incline", "LessonView")
FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0)


class LeanError(RuntimeError):
    """Runtime failures are infrastructure errors, never requests for model repair."""


def run(*args, cwd=ROOT, env=None):
    try:
        result = subprocess.run([LEAN, *args], cwd=cwd, env=env, capture_output=True,
                                timeout=90, encoding="utf-8", errors="replace", creationflags=FLAGS)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise LeanError(f"Could not run Lean. Check paths.lean or WHITESCROLL_LEAN. {exc}") from exc
    if result.returncode:
        raise LeanError((result.stdout + result.stderr).strip()[:1500] or "Lean failed.")
    return result.stdout.strip()


def prepare():
    """Compile trusted modules only. No application data enters the build directory."""
    version = run("--version")
    key = hashlib.sha256(version.encode())
    for name in MODULES:
        key.update((SOURCE / f"{name}.lean").read_bytes())
    build = TMP / "lean" / key.hexdigest()[:24]
    build.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, LEAN_PATH=str(build))
    with TemporaryDirectory(dir=build) as temp:
        for name in MODULES:
            output = build / f"{name}.olean"
            if not output.is_file():
                pending = Path(temp) / output.name
                run("-o", pending, f"{name}.lean", cwd=SOURCE, env=env)
                # A second launcher may finish the same build concurrently.
                if not output.exists():
                    try:
                        pending.replace(output)
                    except PermissionError:
                        if not output.is_file():
                            raise
    return env


def _exchange(proc, requests, replies):
    # Keep blocking pipe I/O off the server thread, including writes on Windows.
    try:
        while (request := requests.get()) is not None:
            proc.stdin.write(request)
            proc.stdin.flush()
            line = proc.stdout.readline(65537)
            if not line or not line.endswith(b"\n"):
                break
            replies.put(line)
    except (ValueError, OSError):
        pass
    finally:
        replies.put(None)


class Worker:
    def __init__(self):
        self.lock = Lock()
        self.proc = None

    def _start(self):
        env = prepare()
        try:
            self.proc = subprocess.Popen([LEAN, "--run", SOURCE / "Runtime.lean"], cwd=ROOT,
                                         env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         creationflags=FLAGS)
        except OSError as exc:
            raise LeanError("Failed to start the Lean runtime.") from exc
        self.requests, self.replies = Queue(), Queue()
        self.thread = Thread(target=_exchange, args=(self.proc, self.requests, self.replies),
                             name="lean-stdio", daemon=True)
        self.thread.start()

    def call(self, subject, op, operands):
        line = json.dumps([subject, op, operands], ensure_ascii=False,
                          allow_nan=False, separators=(",", ":")).encode() + b"\n"
        if len(line) > 65536:
            raise ValueError("Lean request exceeds 64 KiB.")
        with self.lock:
            first = self.proc is None
            if first:
                self._start()
            self.requests.put(line)
            try:
                raw = self.replies.get(timeout=60 if first else 10)
                if raw is None:
                    raise LeanError("Lean stopped before returning a result.")
                reply = json.loads(raw)
                if not isinstance(reply, dict) or reply.keys() != {"result"}:
                    raise LeanError(f"Lean rejected {subject}.{op}. Check the typed operands.")
                return reply["result"]
            except (Empty, ValueError, LeanError) as exc:
                self._stop()
                if isinstance(exc, LeanError):
                    raise
                raise LeanError("Timed out waiting for Lean or received an invalid response.") from exc

    def _stop(self):
        if self.proc is None:
            return
        proc, self.proc = self.proc, None
        self.requests.put(None)
        if proc.poll() is None:
            proc.kill()
        proc.wait()
        self.thread.join(timeout=2)
        proc.stdin.close()
        proc.stdout.close()

    def close(self):
        with self.lock:
            self._stop()


worker = Worker()
atexit.register(worker.close)
