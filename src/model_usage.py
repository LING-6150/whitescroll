"""Rolling API requests and read-only Codex subscription limits."""
from collections import deque
import json
import os
import shutil
import subprocess
import threading
import time

from .planner import TMP, encode


class Activity:
    """One timestamp per accepted request. No prompt, response or credential data."""
    def __init__(self):
        self.requests = deque()
        self.lock = threading.Lock()

    def _expire(self, now):
        while self.requests and self.requests[0] <= now - 7 * 86400:
            self.requests.popleft()

    def record(self):
        with self.lock:
            now = time.monotonic()
            self._expire(now)
            self.requests.append(now)

    def snapshot(self):
        with self.lock:
            now = time.monotonic()
            self._expire(now)
            return {"five_hour": sum(t > now - 5 * 3600 for t in self.requests),
                    "weekly": len(self.requests)}


def codex_windows(result, now):
    """Whitelist window data only. Never publish account identifiers or other buckets."""
    by_id = result.get("rateLimitsByLimitId") or {}
    limits = by_id.get("codex") or result.get("rateLimits") or {}
    windows = []
    for slot in ("primary", "secondary"):
        value = limits.get(slot) or {}
        minutes, used, reset = value.get("windowDurationMins"), value.get("usedPercent"), value.get("resetsAt")
        if type(minutes) is not int or minutes <= 0 or type(used) not in (float, int) or not 0 <= used <= 100:
            continue
        if reset is not None and (type(reset) is not int or reset <= now):
            continue
        windows.append({"minutes": minutes, "used": used, "resets_at": reset})
    return sorted(windows, key=lambda item: item["minutes"])


def _read_account(process):
    def call(method, request_id=None, params=None):
        message = {"method": method}
        if params is not None:
            message["params"] = params
        if request_id is not None:
            message["id"] = request_id
        process.stdin.write(encode(message) + b"\n")
        process.stdin.flush()
        if request_id is None:
            return
        for line in process.stdout:
            reply = json.loads(line)
            if reply.get("id") == request_id and "method" not in reply:
                return reply["result"]
        raise OSError("Codex disconnected")

    call("initialize", 1, {"clientInfo": {"name": "whitescroll", "version": "1.0"}})
    call("initialized")
    account = call("account/read", 2, {"refreshToken": False}).get("account")
    if not account or account.get("type") not in ("chatgpt", "chatgptAuthTokens"):
        return {"state": "signed_out"}
    limits = call("account/rateLimits/read", 3)
    return {"state": "signed_in", "windows": codex_windows(limits, time.time())}


def read_codex():
    """Use the installed CLI's managed login over stdio, without reading auth files."""
    exe = shutil.which("codex.exe" if os.name == "nt" else "codex")
    if not exe:
        return {"state": "not_installed"}
    try:
        with subprocess.Popen([exe, "app-server", "--listen", "stdio://"],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              cwd=TMP, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)) as process:
            deadline = threading.Timer(15, process.kill)
            deadline.start()
            try:
                return _read_account(process)
            finally:
                deadline.cancel()
                if process.poll() is None:
                    process.terminate()
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError):
        return {"state": "unavailable"}


class CodexUsage:
    """Coalesce concurrent settings reads and never keep a window past its reset."""
    def __init__(self):
        self.lock = threading.Lock()
        self.expires = 0
        self.result = None

    def snapshot(self):
        with self.lock:
            if time.time() >= self.expires:
                self.result = read_codex()
                self.expires = time.time() + (60 if self.result.get("windows") else 10)
                for window in self.result.get("windows", []):
                    if window["resets_at"]:
                        self.expires = min(self.expires, window["resets_at"])
            return self.result
