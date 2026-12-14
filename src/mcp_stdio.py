"""Local MCP server over newline-delimited JSON-RPC, sharing the app's planner."""
import base64
import json
import sys
from urllib.error import HTTPError
from urllib.request import Request

from .planner import ART, INPUT, LAYOUTS, LOCAL, SCHEMA, URL, encode, normalize, validate
from .illustrations import images, image_path


def catalog():
    resources = {"whitescroll://schema/diagram": ("Diagram schema", SCHEMA)}
    for kind, entry in LAYOUTS.items():
        resources[f"whitescroll://layout/{kind}"] = (
            entry["name"], {"layout": kind, **entry["example"]})
    for name, entry in ART.items():
        resources[f"whitescroll://art/{name}"] = (entry["name"], entry)
    return resources


def plan(args):
    data = normalize(args)
    req = Request(URL + "/api/plan", encode(data), {"Content-Type": "application/json"})
    try:
        stream = LOCAL.open(req, timeout=900)
    except HTTPError as exc:
        with exc:
            if exc.code == 503:
                raise ValueError(json.load(exc)["error"]) from None
            raise
    with stream:
        for line in stream:
            item = json.loads(line)
            if item["event"] == "error":
                raise ValueError(item["error"])
            if item["event"] == "done":
                return validate(item["plan"], data["layout"])
    raise ValueError("No completed plan received.")


def handle(msg):
    def error(code, message):
        return {"jsonrpc": "2.0", "id": msg.get("id") if isinstance(msg, dict) else None,
                "error": {"code": code, "message": message}}

    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
        return error(-32600, "Invalid request")
    if "id" not in msg:
        return
    method = msg["method"]
    params = msg.get("params", {})
    if not isinstance(params, dict):
        return error(-32602, "Invalid params")
    if method == "initialize":
        version = params.get("protocolVersion")
        if version not in ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"):
            version = "2025-11-25"
        result = {"protocolVersion": version, "serverInfo": {"name": "whitescroll", "version": "1.0"},
                  "capabilities": {"resources": {}, "tools": {}}}
    elif method == "ping":
        result = {}
    elif method == "resources/list":
        result = {"resources": [{"uri": uri, "name": name, "mimeType": "application/json"}
                                for uri, (name, _) in catalog().items()]}
        result["resources"].extend({"uri": "whitescroll://krea2/" + key,
                                    "name": "Krea2 · " + key[:10], "mimeType": "image/png"}
                                   for key in images())
    elif method == "resources/templates/list":
        result = {"resourceTemplates": []}
    elif method == "resources/read":
        uri = params.get("uri")
        if isinstance(uri, str) and uri.startswith("whitescroll://krea2/"):
            try:
                png = image_path(uri.removeprefix("whitescroll://krea2/")).read_bytes()
            except (ValueError, OSError):
                return error(-32002, "Unknown Whitescroll image")
            result = {"contents": [{"uri": uri, "mimeType": "image/png",
                                    "blob": base64.b64encode(png).decode("ascii")}]}
            return {"jsonrpc": "2.0", "id": msg["id"], "result": result}
        entries = catalog()
        if not isinstance(uri, str) or uri not in entries:
            return error(-32002, "Unknown Whitescroll resource")
        result = {"contents": [{"uri": uri, "mimeType": "application/json",
                                "text": encode(entries[uri][1]).decode()}]}
    elif method == "tools/list":
        result = {"tools": [{"name": "plan_diagram", "inputSchema": INPUT,
                            "description": "Return editable diagram JSON via the server's default model, which may "
                                           "use a cloud API. No page is changed."}]}
    elif method == "tools/call":
        if params.get("name") != "plan_diagram":
            return error(-32602, "Unknown tool")
        try:
            value = encode(plan(params.get("arguments", {}))).decode()
            result = {"content": [{"type": "text", "text": value}]}
        except (OSError, ValueError, HTTPError) as exc:
            message = str(exc) if isinstance(exc, ValueError) else "Start Whitescroll with a text model enabled."
            result = {"isError": True, "content": [{"type": "text", "text": message}]}
    else:
        return error(-32601, "Method not found")
    return {"jsonrpc": "2.0", "id": msg["id"], "result": result}


if __name__ == "__main__":
    for line in sys.stdin.buffer:
        try:
            response = handle(json.loads(line))
        except (ValueError, RecursionError):
            response = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
        if response:
            sys.stdout.buffer.write(encode(response) + b"\n")
            sys.stdout.buffer.flush()
