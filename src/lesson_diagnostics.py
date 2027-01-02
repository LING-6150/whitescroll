"""Per-request lesson failure metadata. Never retain a prompt, draft, exception or provider payload."""
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
import json
import secrets
from threading import Lock
from time import monotonic

from .lean.generated.guard_rules import STATEMENT_AXES as AXES


_current = ContextVar("lesson_diagnostic", default=None)
# Separate from the serializable record. Emit positions only for the exact browser topic.
_topic = ContextVar("lesson_topic", default=None)
_log_lock = Lock()
# Keep one previous file and at most eight recent readings per failed request.
LOG_BYTES = 1024 * 1024
MAX_READINGS = 8
# Only public field names may leave the reviewer. Nested paths are generated from step indices.
ROLES = frozenset({"title", "notes", "example", "question", "answer"} |
                  {f"steps[{i}].{key}" for i in range(6) for key in ("say", "fact", "label")})


@contextmanager
def capture(enabled, topic=None):
    """Scope collection to one HTTP stream, including when its generator is closed early."""
    token = _current.set(dict(stage="generation", started=monotonic()) if enabled else None)
    source = _topic.set(topic if enabled else None)
    try:
        yield
    finally:
        _topic.reset(source)
        _current.reset(token)


def active():
    return _current.get() is not None


def stage(name, *, operation=None):
    record = _current.get()
    if record is not None:
        record.pop("reason", None)
        record["stage"] = name
        if operation:  # Only after lookup in the registered calculation tools.
            record["operation"] = operation


def begin_call():
    """Only the most recent provider call can report a length stop for Resume."""
    record = _current.get()
    if record is not None:
        for field in ("finishReason", "tokenUsage", "toolStarted"):
            record.pop(field, None)
        return record["stage"]


def problem(reason):
    """Only fixed descriptions from the rejecting branch. Never pass exception text."""
    record = _current.get()
    if record is not None:
        record["reason"] = reason


def replacement():
    record = _current.get()
    if record is not None:
        if "reason" in record:
            record["rewriteReason"] = record.pop("reason")
        record["stage"] = "replacement"
        record["replacements"] = record.get("replacements", 0) + 1


def start_review(kind, tool, component, data):
    record = _current.get()
    if record is None:
        return
    record.pop("reason", None)
    section = "section" in data
    if tool == "validate_operands":
        record["stage"] = "input review"
    elif kind == "statement":
        record["stage"] = "section review" if section else "statement review"
    elif kind == "response":
        record["stage"] = "text review"
    else:
        record["stage"] = "input review"
    record["reviewCalls"] = record.get("reviewCalls", 0) + 1
    # These names come from the registered contract, never the model's reply.
    record["lastReview"] = dict(tool=tool, component=component, state="requested")
    if isinstance(data.get("presentation"), dict):
        page = data["presentation"]
        record["presentation"] = dict(principle="principle" in page,
                                      circuit="seriesCircuit" in page,
                                      previousDiagram="previousDiagram" in page)


def invalid_schema():
    record = _current.get()
    if record is not None and "lastReview" in record:
        record["lastReview"]["state"] = "invalid schema"
        problem("Invalid review schema")


def _citation(data, quote):
    """Locate an excerpt for display only. The actual decision still uses the normal guards."""
    if not isinstance(quote, str) or not quote:
        return "none"
    request = data.get("request")
    if isinstance(request, str) and quote in request:
        return "request"
    section = data.get("section")
    roles = section.get("fieldRoles", {}) if isinstance(section, dict) else {}
    fields = data.get("fields")
    if isinstance(roles, dict) and isinstance(fields, dict):
        from .lean.guards import field_citation
        field = field_citation(fields, quote)
        if field is not None and roles.get(field) in ROLES:
            return roles[field]
        hits = [roles.get(key) for key, text in fields.items()
                if isinstance(text, str) and quote in text
                and isinstance(roles.get(key), str) and roles[key] in ROLES]
        if hits:
            return hits[0] if len(hits) == 1 else "multiple fields"
    # A rubric or previous summary can explain a failed citation, but cannot authorize it.
    if isinstance(section, dict):
        for key in ("purpose", "previous"):
            if isinstance(section.get(key), str) and quote in section[key]:
                return "section." + key
    return "unlocated"


def reading(data, verdict):
    record = _current.get()
    if record is None or "lastReview" not in record:
        return
    review = record["lastReview"]
    review["state"] = "received"
    if not isinstance(verdict, dict):
        return
    row = {key: verdict[key] for key in AXES if verdict.get(key) in ("match", "mismatch", "unclear")}
    if verdict.get("calculation") in ("required", "qualitative", "missing"):
        row["calculation"] = verdict["calculation"]
    if verdict.get("status") == "unclear":
        row["status"] = "unclear"
    if not row:
        return
    if "evidence" in verdict:
        quote = verdict["evidence"]
        row["citation"] = _citation(data, quote)
        request = data.get("request")
        if row["citation"] == "request" and request == _topic.get():
            # Unicode code point positions. Even overlapping occurrences are ambiguous.
            start = request.index(quote)
            if start == request.rfind(quote):
                row["span"] = [start, start + len(quote)]
    row.update(call=record["reviewCalls"], draft=record.get("replacements", 0) + 1)
    record["readings"] = [*record.get("readings", []), row][-MAX_READINGS:]


def invalid_field(field, value, limit):
    record = _current.get()
    if record is not None:
        stage("field validation")
        problem("Invalid slide field")
        record["field"] = dict(name=field, limit=limit, length=len(value) if isinstance(value, str) else None)


def stopped(reason, *, input_tokens=None, output_tokens=None, reasoning_tokens=None, tool_started=None):
    record = _current.get()
    if record is not None:
        problem("Early model stop")
        # Unknown finish reasons may contain arbitrary provider text.
        known = ("length", "max_tokens", "content_filter", "stop", "tool_calls", "safety",
                 "MAX_TOKENS", "SAFETY", "RECITATION", "refusal", "response.incomplete")
        record["finishReason"] = reason if reason in known else "other"
        record.pop("tokenUsage", None)
        record.pop("toolStarted", None)
        if type(tool_started) is bool:
            record["toolStarted"] = tool_started
        # Keep only counters representable exactly by the browser. Missing is distinct from zero.
        counts = {"input": input_tokens, "output": output_tokens, "reasoning": reasoning_tokens}
        usage = {k: v for k, v in counts.items() if type(v) is int and 0 <= v < 2**53}
        if "output" in usage and usage.get("reasoning", 0) > usage["output"]:
            usage.pop("reasoning")
        if usage:
            record["tokenUsage"] = usage


def failure(page, provider, category, *, model=None, cap=None):
    record = _current.get()
    if record is None:
        return None
    entry = dict(record)
    entry["elapsedMs"] = round((monotonic() - entry.pop("started")) * 1000)
    entry.update(id=secrets.token_hex(8), time=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 page=page, provider=provider, category=category)
    if model:
        entry["model"] = model
    if cap is not None:
        entry["outputTokenCap"] = cap
    return entry


def save(path, entry):
    """Logging is best effort. A full disk must never replace the original error."""
    line = (json.dumps(entry, separators=(",", ":")) + "\n").encode()
    try:
        with _log_lock:
            if path.exists() and path.stat().st_size + len(line) > LOG_BYTES:
                path.replace(path.with_suffix(".previous.jsonl"))
            with path.open("ab") as log:
                log.write(line)
    except OSError:
        return False
    return True
