"""Local MCP server over newline-delimited JSON-RPC, sharing the app's planner."""
import base64
from concurrent.futures import ThreadPoolExecutor
import json
import sys
from threading import Event, Lock

from .drawing.board import PlacementError
from .providers.illustrations import ENGINES, image_engine, images, image_path
from .drawing.graphics import INPUT as GRAPHIC_INPUT
from .mcp_tools import (CANCELLED, CLAIM_READING, COMPONENT_READING, COPY_LINK_READING, COPY_READING, MARK_READING,
                        LINEAR_INPUT, NETWORK_READING, OPERAND_READING, RELATION_READING, SCENE, SKETCH_READING, SOURCE_READING,
                        RESPONSE_READING, STATEMENT_READING, TOOLS)
from .planner import ART, LAYOUTS, SCHEMA, encode
from .subjects import library
from .lean.worker import LeanError

CURRENT = "2026-07-28"
LEGACY = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
VERSIONS = [CURRENT, *LEGACY]
INFO = {"name": "whitescroll", "version": "1.0"}
CAPABILITIES = {"resources": {}, "tools": {}}
PROTOCOL = "io.modelcontextprotocol/protocolVersion"
CLIENT_CAPS = "io.modelcontextprotocol/clientCapabilities"
SERVER_INFO = "io.modelcontextprotocol/serverInfo"


def catalog():
    resources = {"whitescroll://schema/diagram": ("Diagram schema", SCHEMA),
                 "whitescroll://schema/claims": ("Quantified claims schema", CLAIM_READING),
                 "whitescroll://schema/word-copy": ("Copied word schema", COPY_READING),
                 "whitescroll://schema/copy-link": ("Copied word arrow schema", COPY_LINK_READING),
                 "whitescroll://schema/text-marks": ("Character ranges and attribution", MARK_READING),
                 "whitescroll://schema/relations": ("Directed and physical relations", RELATION_READING),
                 "whitescroll://schema/network": ("Network edges and decision requirements", NETWORK_READING),
                 "whitescroll://schema/response": ("Response language and self-loop evidence", RESPONSE_READING),
                 "whitescroll://schema/operands": ("Numerical evidence", OPERAND_READING),
                 "whitescroll://schema/linear-theorem": ("Linear theorem input", LINEAR_INPUT),
                 "whitescroll://schema/theorem-explanation": ("Theorem explanation input",
                                                               TOOLS["explain_theorem"].input_schema),
                 "whitescroll://schema/statement": ("Independent statement review", STATEMENT_READING),
                 "whitescroll://schema/sketch": ("Sketch objects and spatial relationships", SKETCH_READING),
                 "whitescroll://schema/sources": ("Complete original text excerpts", SOURCE_READING),
                 "whitescroll://schema/component": ("Isolated verification evidence", COMPONENT_READING),
                 "whitescroll://schema/scene": ("Shared board scene schema", SCENE),
                 "whitescroll://schema/graphic": ("Graphic request schema", GRAPHIC_INPUT)}
    resources.update(library.resources())
    for kind, entry in LAYOUTS.items():
        resources[f"whitescroll://layout/{kind}"] = (
            entry["name"], {"layout": kind, **entry["example"]})
    for name, entry in ART.items():
        resources[f"whitescroll://art/{name}"] = (entry["name"], entry)
    return resources


def read_resource(uri):
    engine, _, key = uri.removeprefix("whitescroll://").partition("/")
    if uri.startswith("whitescroll://") and engine in ENGINES:
        png = image_path(key, engine).read_bytes()
        return {"uri": uri, "mimeType": "image/png", "blob": base64.b64encode(png).decode("ascii")}
    return {"uri": uri, "mimeType": "application/json", "text": encode(catalog()[uri][1]).decode()}


def error(request_id, code, message, data=None):
    detail = {"code": code, "message": message}
    if data is not None:
        detail["data"] = data
    response = {"jsonrpc": "2.0", "error": detail}
    if request_id is not None:
        response["id"] = request_id
    return response


def handle(msg, version=LEGACY[0]):
    """Dispatch one message. Only legacy clients inherit a negotiated version."""
    if not isinstance(msg, dict):
        return error(None, -32600, "Invalid request")
    request_id = msg.get("id")
    if "id" in msg and type(request_id) not in (str, int):
        return error(None, -32600, "Invalid request ID")
    if (msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str)
            or "result" in msg or "error" in msg):
        return error(request_id, -32600, "Invalid request")
    if "id" not in msg:
        return
    method = msg["method"]
    params = msg.get("params", {})
    if not isinstance(params, dict) or not isinstance(params.get("_meta", {}), dict):
        return error(request_id, -32602, "Expected object params and metadata")
    meta = params.get("_meta", {})
    modern = PROTOCOL in meta or CLIENT_CAPS in meta or method == "server/discover"
    if modern:
        version = meta.get(PROTOCOL)
        if not isinstance(version, str) or not isinstance(meta.get(CLIENT_CAPS), dict):
            return error(request_id, -32602, "Expected MCP protocolVersion and clientCapabilities in _meta")
        if version != CURRENT:
            return error(request_id, -32022, "Unsupported protocol version",
                         {"requested": version, "supported": VERSIONS})
    elif version is None and method not in ("initialize", "ping"):
        return error(request_id, -32600, "Provide MCP request metadata or complete initialization")

    structured = version in (CURRENT, "2025-11-25", "2025-06-18")
    if method in ("resources/list", "resources/templates/list", "tools/list") and "cursor" in params:
        return error(request_id, -32602, "Invalid cursor")
    if method == "server/discover":
        result = {"supportedVersions": VERSIONS, "capabilities": CAPABILITIES}
    elif method == "initialize" and not modern:
        requested = params.get("protocolVersion")
        if (not isinstance(requested, str) or not requested or not isinstance(params.get("capabilities", {}), dict)
                or not isinstance(params.get("clientInfo", {}), dict)):
            return error(request_id, -32602, "Invalid initialization parameters")
        result = {"protocolVersion": requested if requested in LEGACY else LEGACY[0],
                  "serverInfo": INFO, "capabilities": CAPABILITIES}
    elif method == "ping" and not modern:
        result = {}
    elif method == "resources/list":
        result = {"resources": [{"uri": uri, "name": name, "mimeType": "application/json"}
                                for uri, (name, _) in catalog().items()]}
        for key in images():
            engine = image_engine(key)
            name = "ImageGen" if engine == "imagegen" else "Krea2"
            result["resources"].append({"uri": f"whitescroll://{engine}/{key}",
                                        "name": name + " · " + key[:10], "mimeType": "image/png"})
    elif method == "resources/templates/list":
        result = {"resourceTemplates": []}
    elif method == "resources/read":
        uri = params.get("uri")
        if not isinstance(uri, str) or not uri:
            return error(request_id, -32602, "Expected a resource URI")
        try:
            result = {"contents": [read_resource(uri)]}
        except (KeyError, ValueError, OSError):
            return error(request_id, -32602 if modern else -32002, "Unknown Whitescroll resource")
    elif method == "tools/list":
        result = {"tools": [tool.definition(name, structured) for name, tool in TOOLS.items()]}
    elif method == "tools/call":
        name, args = params.get("name"), params.get("arguments", {})
        if not isinstance(name, str) or name not in TOOLS:
            return error(request_id, -32602, "Unknown tool")
        if not isinstance(args, dict):
            return error(request_id, -32602, "Expected object arguments")
        try:
            value = TOOLS[name].call(args)
            result = {"content": [{"type": "text", "text": encode(value).decode()}]}
            if structured:
                result["structuredContent"] = value
        except PlacementError as exc:
            failure = {"error": str(exc), "details": exc.details}
            result = {"isError": True, "content": [{"type": "text", "text": encode(failure).decode()}]}
            if structured:
                result["structuredContent"] = failure
        except LeanError:
            result = {"isError": True, "content": [{"type": "text", "text": "Lean execution failed."}]}
        except ValueError as exc:
            result = {"isError": True, "content": [{"type": "text", "text": str(exc)}]}
    else:
        return error(request_id, -32601, "Method not found")
    if modern:
        result.update(resultType="complete", _meta={SERVER_INFO: INFO})
        if method != "tools/call":
            result.update(ttlMs=0, cacheScope="private")
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def reject_constant(value):
    raise ValueError("Invalid JSON number")


def dispatch(msg, version):
    """Keep a failed request from terminating the stdio process or leaking its arguments."""
    if version == "2025-03-26" and isinstance(msg, list) and msg:
        # Only this revision supports batches, and only after initialization.
        replies = []
        for item in msg:
            if not isinstance(item, dict) or item.get("method") == "initialize":
                replies.append(error(None, -32600, "Invalid batch item"))
            elif (reply := dispatch(item, version)) is not None:
                replies.append(reply)
        return replies or None
    try:
        return handle(msg, version)
    except Exception:
        return error(msg.get("id") if isinstance(msg, dict) else None, -32603, "Internal error")


def serve(source, target):
    lock = Lock()
    pending = {}

    def write(response):
        target.write(encode(response) + b"\n")
        target.flush()

    def run_tool(msg, version, cancelled):
        if cancelled.is_set():
            return
        token = CANCELLED.set(cancelled)
        try:
            response = dispatch(msg, version)
        finally:
            CANCELLED.reset(token)
        with lock:
            if not cancelled.is_set():
                del pending[msg["id"]]
                write(response)

    # The model has one generation slot. Continue reading cancellations and
    # answering discovery and ping requests while a generation is in flight.
    negotiated = version = None
    with ThreadPoolExecutor(max_workers=1) as worker:
        for index, line in enumerate(source):
            try:
                # Windows PowerShell can prefix a piped UTF-8 stream with a BOM.
                msg = json.loads(line.decode("utf-8" if index else "utf-8-sig"), parse_constant=reject_constant)
                if b"\\u" in line:
                    encode(msg)  # Reject escaped unpaired surrogates before echoing an ID.
            except (ValueError, RecursionError):
                with lock:
                    write(error(None, -32700, "Parse error"))
                continue
            method = msg.get("method") if isinstance(msg, dict) else None
            if method == "tools/call" and type(msg.get("id")) in (str, int):
                with lock:
                    if msg["id"] in pending:
                        write(error(msg["id"], -32600, "Duplicate request ID"))
                        continue
                    cancelled = pending[msg["id"]] = Event()
                worker.submit(run_tool, msg, version, cancelled)
                continue
            response = dispatch(msg, version)
            if response is not None:
                if method == "initialize" and "result" in response:
                    negotiated = response["result"]["protocolVersion"]
                    version = None
                with lock:
                    write(response)
            elif method == "notifications/initialized":
                version = negotiated
            elif method == "notifications/cancelled" and isinstance(msg.get("params"), dict):
                request_id = msg["params"].get("requestId")
                if type(request_id) in (str, int):
                    with lock:
                        cancelled = pending.pop(request_id, None)
                        if cancelled:
                            cancelled.set()


if __name__ == "__main__":
    serve(sys.stdin.buffer, sys.stdout.buffer)
