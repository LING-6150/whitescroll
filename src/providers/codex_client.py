"""Bounded stdio sessions with the installed Codex app server. The CLI owns authentication."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import threading

from ..planner import ROOT, TMP, encode

HIDDEN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
LIMIT = 24 * 1024 * 1024


def executable(name):
    """Look up native clients on PATH, including the Codex executable shipped with VS Code."""
    binary = name + (".exe" if os.name == "nt" else "")
    # A project file with the same name must not win Windows' current-directory search.
    for directory in os.get_exec_path():
        folder = Path(directory)
        if folder.is_absolute() and folder != ROOT:
            path = shutil.which(str(folder / binary))
            if path:
                return path
    if name == "codex" and os.name == "nt":
        try:
            extensions = Path.home() / ".vscode" / "extensions"
        except RuntimeError:
            return None
        for path in sorted(extensions.glob("openai.chatgpt-*/bin/windows-*/codex.exe"), reverse=True):
            if path.is_file():
                return str(path)
    return None


class RpcError(RuntimeError):
    pass


class Codex:
    def __init__(self, process):
        self.process = process
        self.serial = 0
        result = self.call("initialize", {"clientInfo": {"name": "whitescroll", "version": "1.0"},
                                          "capabilities": {"experimentalApi": True}})
        self.home = result.get("codexHome")
        self.send({"method": "initialized"})

    def send(self, message):
        self.process.stdin.write(encode(message) + b"\n")
        self.process.stdin.flush()

    def receive(self):
        line = self.process.stdout.readline(LIMIT + 1)
        if not line or len(line) > LIMIT:
            raise RpcError("Codex disconnected or exceeded the response limit.")
        message = json.loads(line)
        # This client never grants permissions or executes tools on the CLI's behalf.
        if "method" in message and "id" in message:
            raise RpcError("Codex requested an unsupported action.")
        return message

    def call(self, method, params=None):
        self.serial += 1
        self.send({"method": method, "id": self.serial, "params": params or {}})
        while True:
            reply = self.receive()
            if reply.get("id") == self.serial:
                if "error" in reply:
                    raise RpcError("Codex could not complete the request.")
                return reply["result"]

    def signed_in(self):
        account = self.call("account/read", {"refreshToken": False}).get("account") or {}
        return account.get("type") in ("chatgpt", "chatgptAuthTokens")


@contextmanager
def client(timeout, *, images=False):
    exe = executable("codex")
    if not exe:
        raise FileNotFoundError("Install Codex to use a ChatGPT coding plan.")
    TMP.mkdir(exist_ok=True)
    command = [exe, "app-server", "--listen", "stdio://"]
    # Never inherit project tools, terminal sessions, hooks or browser access for a board request.
    for option in ('model_provider="openai"', 'web_search="disabled"', "mcp_servers={}", "plugins={}",
                   "project_doc_max_bytes=0", "memories.use_memories=false", "memories.generate_memories=false",
                   "features.shell_tool=false", "features.hooks=false", "features.plugins=false",
                   "features.apps=false", "features.multi_agent=false", "features.multi_agent_v2=false",
                   "features.browser_use_external=false", "features.view_image=false",
                   "features.image_generation=" + ("true" if images else "false")):
        command.extend(["-c", option])
    with TemporaryDirectory(dir=TMP) as directory, subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            cwd=directory, creationflags=HIDDEN) as process:
        deadline = threading.Timer(timeout, process.kill)
        deadline.daemon = True
        deadline.start()
        try:
            yield Codex(process)
        finally:
            deadline.cancel()
            if process.poll() is None:
                process.terminate()
