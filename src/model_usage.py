"""Rolling API requests and read-only Codex subscription limits."""
from collections import deque
import subprocess
import threading
import time

from .codex_client import RpcError, client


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


def _read_account(connection):
    if not connection.signed_in():
        return {"state": "signed_out"}
    limits = connection.call("account/rateLimits/read")
    return {"state": "signed_in", "windows": codex_windows(limits, time.time())}


def read_codex():
    """Use the installed CLI's managed login over stdio, without reading auth files."""
    try:
        with client(15) as connection:
            return _read_account(connection)
    except FileNotFoundError:
        return {"state": "not_installed"}
    except (RpcError, OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError):
        return {"state": "unavailable"}


class CodexUsage:
    """Coalesce concurrent settings reads and never keep a window past its reset."""
    def __init__(self):
        self.lock = threading.Lock()
        self.expires = 0
        self.result = None

    def invalidate(self):
        with self.lock:
            self.expires = 0

    def snapshot(self):
        with self.lock:
            if time.time() >= self.expires:
                self.result = read_codex()
                self.expires = time.time() + (60 if self.result.get("windows") else 10)
                for window in self.result.get("windows", []):
                    if window["resets_at"]:
                        self.expires = min(self.expires, window["resets_at"])
            return self.result
