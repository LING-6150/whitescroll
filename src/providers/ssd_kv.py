"""File-backed llama.cpp instruction prefixes for the single local slot."""
import hashlib
import json
import shutil
import time

from ..planner import encode
from ..settings import SSD


def digest(path):
    with path.open("rb") as data:
        return hashlib.file_digest(data, "sha256").hexdigest()


def stamp(path):
    stat = path.stat()
    return stat.st_size, stat.st_mtime_ns, stat.st_ino


ERRORS = (OSError, ValueError, KeyError, TypeError)


class PrefixBank:
    """Prepare with synthetic requests before serving. Switching is read-only."""

    def __init__(self, directory, stem, api, identity):
        self.directory, self.stem = directory, stem
        self.api, self.identity = api, identity
        self.entries = {}
        self.active = None
        self.restores = 0
        self.misses = 0
        self.last_ms = None
        self.sealed = False

    def _restore(self, name):
        path, signature, tokens = self.entries[name]
        # A checksum was verified during warmup. Don't read a half-GiB file
        # twice per switch. Reject files changed since that verification.
        if stamp(path) != signature:
            raise ValueError("Changed prefix")
        receipt = self.api("/slots/0?action=restore", {"filename": path.name})
        if receipt["n_restored"] != tokens or receipt["n_read"] != signature[0]:
            raise ValueError("Incomplete prefix restore")
        self.active = name

    def prepare(self, name, request, *, load=True):
        if self.sealed or name not in ("draw", "slides", "chat"):
            raise ValueError("Only prepare built-in prefixes at startup")
        suffix = "" if name == "draw" else "-" + name
        state = self.directory / (self.stem + suffix + ".bin")
        metadata = state.with_suffix(".json")
        identity = self.identity(request)
        if state.is_file() and metadata.is_file():
            try:
                entry = json.loads(metadata.read_bytes())
                signature = stamp(state)
                if (identity == entry["id"] and entry["tokens"] > 0
                        and entry["bytes"] == signature[0] and digest(state) == entry["sha256"]):
                    self.entries[name] = (state, signature, entry["tokens"])
                    if load:
                        self._restore(name)
                    return "restored" if load else "verified"
            except ERRORS:
                self.entries.pop(name, None)
        # Keep existing verified prefixes usable on a nearly full drive.
        if shutil.disk_usage(self.directory).free < SSD["min_free_mib"] * 1024**2:
            return "low space"
        self.api("/v1/chat/completions", request)
        self.active = name
        receipt = self.api("/slots/0?action=save", {"filename": state.name})
        signature = stamp(state)
        tokens = receipt["n_saved"]
        if tokens <= 0 or receipt["n_written"] != signature[0] or not signature[0]:
            raise ValueError("Incomplete prefix save")
        metadata.write_bytes(encode({"id": identity, "tokens": tokens,
                                     "bytes": signature[0], "sha256": digest(state)}))
        self.entries[name] = (state, signature, tokens)
        return "saved"

    def activate(self, name):
        """Called inside the generation lock, only on a result-cache miss."""
        if name == self.active:
            return
        self.active = name
        if name not in self.entries:
            return
        started = time.perf_counter()
        try:
            self._restore(name)
            self.restores += 1
            self.last_ms = round((time.perf_counter() - started) * 1000, 1)
        except ERRORS:
            # Let the ordinary request prefill. Never save the active user slot.
            self.entries.pop(name, None)
            self.misses += 1

    def report(self):
        entries = self.entries.copy()
        return {"profiles": sorted(entries), "active": self.active,
                "bytes": sum(signature[0] for _, signature, _ in entries.values()),
                "restores": self.restores, "failures": self.misses, "last_ms": self.last_ms}

