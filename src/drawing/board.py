"""Board tool validation and the in-memory rendezvous with one opted-in section."""
from math import isfinite
import secrets
from threading import Condition
from time import monotonic, time


class PlacementError(ValueError):
    def __init__(self, message, details):
        super().__init__(message)
        self.details = details


def check(schema, value, path="arguments"):
    """Validate the closed schema subset used by the board tools on both transports."""
    kind = schema["type"]
    if kind == "object":
        if not isinstance(value, dict):
            raise ValueError(f"Expected an object for {path}.")
        fields = schema["properties"]
        if not set(schema["required"]) <= value.keys() <= fields.keys():
            raise ValueError(f"Missing or unexpected fields in {path}. Check the tool schema.")
        for key, v in value.items():
            check(fields[key], v, f"{path}.{key}")
        return
    if kind == "array":
        if not isinstance(value, list) or not schema.get("minItems", 0) <= len(value) <= schema.get("maxItems", len(value)):
            raise ValueError(f"Invalid array length for {path}.")
        for item in value:
            check(schema["items"], item, path)
        if schema.get("uniqueItems") and len(set(value)) != len(value):
            raise ValueError(f"Duplicate object in {path}.")
        return
    if kind == "string":
        valid = (isinstance(value, str) and schema.get("minLength", 0) <= len(value) <= schema.get("maxLength", len(value))
                 and (not schema.get("minLength") or value.strip()))
        if valid:
            value.encode("utf-8")
    elif kind == "number":
        valid = (type(value) in (int, float) and schema.get("minimum", value) <= value <= schema.get("maximum", value)
                 and (type(value) is int or isfinite(value)))
    else:
        valid = kind == "boolean" and type(value) is bool
    if not valid or ("enum" in schema and value not in schema["enum"]):
        raise ValueError(f"Invalid {path}.")


class BoardChannel:
    """Never queue a command for a future tab. Permit only one in-flight operation."""

    def __init__(self):
        self.condition = Condition()
        self.owner = None
        self.expires = 0
        self.pending = None

    def call(self, name, args):
        cv = self.condition
        with cv:
            if not self.owner or monotonic() >= self.expires:
                raise ValueError("Open the section title and choose Allow MCP edits.")
            if self.pending:
                raise ValueError("Another board operation is in progress. Read the scene again.")
            task = {"id": secrets.token_hex(16), "name": name, "arguments": args, "owner": self.owner,
                    "deadline": int((time()+6)*1000)}
            self.pending = task
            cv.notify_all()
            try:
                if not cv.wait_for(lambda: "reply" in task, 7):
                    raise ValueError("No acknowledgement. Read the scene before retrying.")
                reply = task["reply"]
                if "error" in reply:
                    if isinstance(reply.get("details"), dict):
                        raise PlacementError(reply["error"], reply["details"])
                    raise ValueError(reply["error"])
                return reply["result"]
            finally:
                self.pending = None

    def exchange(self, data):
        if not isinstance(data, dict) or not isinstance(data.get("session"), str) or len(data["session"]) != 36:
            raise ValueError("Invalid board session.")
        key, op = data["session"], data.get("op")
        cv = self.condition
        with cv:
            if op == "open":
                if self.owner and self.owner != key and monotonic() < self.expires:
                    raise ValueError("A different section is already shared. Stop sharing it first.")
                self.owner = key
                self.expires = monotonic() + 15
                return {}
            if key != self.owner or monotonic() >= self.expires:
                raise ValueError("Board sharing ended.")
            self.expires = monotonic() + 15
            if op == "close":
                self.owner = None
                if self.pending and "reply" not in self.pending:
                    self.pending["reply"] = {"error": "Section closed. Check the board before retrying."}
                cv.notify_all()
                return {}
            if op == "reply":
                task = self.pending
                if (not task or task["owner"] != key or task["id"] != data.get("id")
                        or "reply" in task or "sent" not in task):
                    raise ValueError("This board operation expired.")
                if not isinstance(data.get("result"), dict) and not isinstance(data.get("error"), str):
                    raise ValueError("Invalid response.")
                task["reply"] = data
                cv.notify_all()
                return {}
            if op != "poll":
                raise ValueError("Unknown board operation.")
            def ready():
                return (self.pending and self.pending["owner"] == key
                        and "sent" not in self.pending and "reply" not in self.pending)

            cv.wait_for(lambda: self.owner != key or ready(), 8)
            if self.owner == key and ready():
                task = self.pending
                message = task.copy()
                del message["owner"]
                task["sent"] = True
                return message
            return {}
