"""User-initiated coding-plan discovery, browser sign-in and generation through Codex."""
import base64
from contextlib import closing
from dataclasses import dataclass
import json
from pathlib import Path
import secrets
import shutil
import subprocess
import threading
import time
from urllib.parse import urlsplit

from .codex_client import HIDDEN, RpcError, client, executable
from .model_api import MAX_IMAGE_RESPONSE, ModelError
from ..planner import TMP
from ..settings import MODEL_API, model_id

ERRORS = (RpcError, OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError,
          subprocess.SubprocessError)


def discover_codex():
    try:
        with client(20, images=True) as rpc:
            if not rpc.signed_in():
                return {"state": "signed_out"}
            rows = rpc.call("model/list", {"limit": 50})["data"]
            models = [r["model"] for r in sorted(rows, key=lambda m: not m.get("isDefault"))
                      if not r.get("hidden") and model_id(r.get("model"))]
            try:
                images = rpc.call("modelProvider/capabilities/read").get("imageGeneration") is True
            except RpcError:  # Older CLIs do not advertise the image tool.
                images = False
            return {"state": "signed_in", "models": list(dict.fromkeys(models)), "imagegen": images}
    except FileNotFoundError:
        return {"state": "not_installed"}
    except ERRORS:
        return {"state": "unavailable"}


def other_clients():
    """Only expose installation flags and the CLI's own sign-in status."""
    result = {name: "installed" if shutil.which(name) else "not_installed" for name in ("kimi", "gemini", "claude")}
    claude = executable("claude")
    if claude:
        try:
            check = subprocess.run([claude, "auth", "status"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.DEVNULL, cwd=TMP, timeout=8, creationflags=HIDDEN)
            data = json.loads(check.stdout)
            result["claude"] = ("signed_in" if check.returncode == 0 and data.get("authMethod") == "claude.ai"
                                else "installed")
        except ERRORS:
            result["claude"] = "unavailable"
    return result


def login_url(value):
    url = urlsplit(value)
    if (url.scheme != "https" or url.netloc not in ("auth.openai.com", "chatgpt.com", "auth0.openai.com")
            or "\\" in value or not value.isprintable()):
        raise ValueError("Unexpected login URL")
    return value


class BrowserLogin:
    """Only the initiating tab receives the short-lived authorization link."""
    def __init__(self):
        self.id = secrets.token_urlsafe(18)
        self.state = "starting"
        self.url = None
        self.ready = threading.Event()
        self.cancelled = threading.Event()
        self.process = None

    def cancel(self):
        self.cancelled.set()
        self.state = "cancelled"
        self.url = None
        if self.process and self.process.poll() is None:
            self.process.terminate()

    def run(self):
        try:
            with client(300) as rpc:
                self.process = rpc.process
                if self.cancelled.is_set():
                    return
                if rpc.signed_in():
                    self.state = "signed_in"
                    return
                login = rpc.call("account/login/start", {"type": "chatgpt"})
                self.url = login_url(login["authUrl"])
                self.state = "pending"
                self.ready.set()
                while not self.cancelled.is_set():
                    event = rpc.receive()
                    params = event.get("params") or {}
                    if (event.get("method") == "account/login/completed"
                            and params.get("loginId") == login["loginId"]):
                        self.state = "signed_in" if params.get("success") and rpc.signed_in() else "failed"
                        return
        except ERRORS:
            self.state = "failed"
        finally:
            self.url = None
            if self.cancelled.is_set():
                self.state = "cancelled"
            self.ready.set()


class Plans:
    def __init__(self):
        self.lock = threading.Lock()
        self.account = None
        self.expires = 0
        self.login = None

    def snapshot(self, refresh=False):
        with self.lock:
            if refresh or time.monotonic() >= self.expires:
                self.account = discover_codex()
                self.expires = time.monotonic() + 60
            return self.account

    def settings(self, data):
        if data == {"action": "search"}:
            return {"codex": self.snapshot(True), "clients": other_clients()}
        if data == {"action": "login"}:
            with self.lock:
                if self.login and self.login.state in ("starting", "pending"):
                    raise ValueError("A Codex sign-in is already open. Finish it or cancel it first.")
                attempt = self.login = BrowserLogin()
            threading.Thread(target=attempt.run, daemon=True).start()
            if not attempt.ready.wait(20):
                attempt.cancel()
                raise ValueError("Codex did not open the sign-in flow in time.")
            return {"id": attempt.id, "state": attempt.state, "url": attempt.url}
        with self.lock:
            if (not self.login or not isinstance(data, dict) or data.keys() != {"action", "id"}
                    or data["id"] != self.login.id or data["action"] not in ("poll", "cancel")):
                raise ValueError("Invalid sign-in request.")
            if data["action"] == "cancel":
                self.login.cancel()
                return {"state": "cancelled"}
            return {"state": self.login.state}

    def close(self):
        if self.login:
            self.login.cancel()


def image_bytes(item, home, thread_id):
    if item.get("status") != "completed" or item.get("failure"):
        raise ModelError("Codex could not complete the illustration.")
    if item.get("result"):
        return base64.b64decode(item["result"], validate=True)
    # Only a generated PNG from this turn can be read. Never follow paths from model text.
    if home and item.get("savedPath") and model_id(thread_id):
        root = (Path(home) / "generated_images").resolve()
        path = Path(item["savedPath"]).resolve(strict=True)
        if path.parent == root / thread_id and path.suffix.lower() == ".png":
            with path.open("rb") as stream:
                return stream.read(MAX_IMAGE_RESPONSE + 1)
    raise ModelError("Codex did not return an image. Check image support in the installed CLI.")


def start_thread(rpc, model, instructions, images):
    params = dict(ephemeral=True, sandbox="read-only", environments=[], selectedCapabilityRoots=[],
                  runtimeWorkspaceRoots=[], approvalPolicy="never", modelProvider="openai",
                  baseInstructions=instructions, developerInstructions="Only answer the supplied request. "
                  "Never inspect files or execute commands." +
                  (" Use only the built-in image generation tool." if images else " Do not use tools."))
    if model:
        params["model"] = model
    return rpc.call("thread/start", params)["thread"]["id"]


def generate_parts(model, instructions, prompt, *, images=False):
    """Stream the answer from one ephemeral turn. Only a successful turn ends the stream."""
    try:
        with client(MODEL_API["timeout_seconds"], images=images) as rpc:
            if not rpc.signed_in():
                raise ModelError("Sign in with ChatGPT in Model settings and search again.")
            thread_id = start_thread(rpc, model, instructions, images)
            turn = rpc.call("turn/start", {"threadId": thread_id, "input": [{"type": "text", "text": prompt}]})
            turn_id = turn["turn"]["id"]
            answer = None
            item_id, emitted = None, ""
            limit = MAX_IMAGE_RESPONSE if images else MODEL_API["max_output_tokens"] * 12
            while True:
                event = rpc.receive()
                data = event.get("params") or {}
                if data.get("threadId") != thread_id:
                    continue
                method = event.get("method")
                if method == "turn/completed" and data["turn"]["id"] == turn_id:
                    if data["turn"]["status"] != "completed" or not answer:
                        raise ModelError("Codex did not return the requested output. Check your plan and model.")
                    if len(answer) > limit:
                        raise ModelError("The Codex response was too large.")
                    if not images and not answer.startswith(emitted):
                        raise ModelError("The Codex answer changed during streaming. Please retry.")
                    # Older clients may only supply the completed item, or omit the last delta.
                    if len(answer) > len(emitted):
                        yield answer[len(emitted):]
                    return
                if data.get("turnId") != turn_id:
                    continue
                if method == "item/started" and not images:
                    # Delta notifications have no phase. Only follow a known answer item.
                    item = data["item"]
                    if item["type"] == "agentMessage" and item.get("phase") == "final_answer":
                        item_id = item["id"]
                elif method == "item/agentMessage/delta" and item_id and data["itemId"] == item_id:
                    delta = data["delta"]
                    if len(emitted) + len(delta) > limit:
                        raise ModelError("The Codex response was too large.")
                    if delta:
                        emitted += delta
                        yield delta
                elif method == "item/completed":
                    item = data["item"]
                    if images and item["type"] == "imageGeneration":
                        answer = image_bytes(item, rpc.home, thread_id)
                    elif (not images and item["type"] == "agentMessage" and item.get("phase") != "commentary"
                          and (not item_id or item.get("id") == item_id)):
                        answer = item["text"]
    except ERRORS:
        raise ModelError("The Codex connection failed. Check your local login and CLI version.") from None


def generate(model, instructions, prompt, *, images=False):
    return (b"" if images else "").join(generate_parts(model, instructions, prompt, images=images))


@dataclass(frozen=True)
class CodexPlan:
    independent_reviews = True  # Each completion uses an isolated ephemeral client.
    model: str | None
    provider = "codex"

    @property
    def identity(self):
        return "codex-plan", self.model

    def slide_fields(self, raw, data):
        return raw, True

    def complete(self, request):
        system, *turns = request["messages"]
        prompt = turns[-1]["content"]
        instructions = system["content"]
        if tool := request.get("verification_tool"):
            from ..mcp_tools import verification_contract
            try:
                contract = verification_contract(tool, request.get("verification_component"))
            except ValueError as exc:
                raise ModelError(str(exc)) from None
            # This adapter returns JSON text. Provide the same argument schema
            # a native tool client receives, including the outer reading field.
            definition = contract.definition(tool, structured=True)
            instructions += ("\nReturn only the input arguments of the following MCP tool as JSON. "
                             "Use exactly one top-level key, reading. Put your answer inside it. "
                             "Do not include the tool name, Markdown or a second wrapper.\n" +
                             json.dumps(definition, ensure_ascii=False, separators=(",", ":")))
        if len(turns) > 1:
            prompt = "Previous conversation:\n" + json.dumps(turns[:-1], ensure_ascii=False) + "\n\n" + prompt
        with closing(generate_parts(self.model, instructions, prompt)) as parts:
            for part in parts:
                yield part, {}

    def image_request(self, scene, image_model=None):
        if image_model is not None:
            raise ValueError("Codex chooses its own image tool.")
        return {"engine": "codex-plan", "model": self.model, "scene": scene}

    def generate_image(self, body):
        return generate(self.model, "Create one square PNG illustration.", body["scene"], images=True)
