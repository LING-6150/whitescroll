"""Inspect and invoke the project's MCP server over its actual stdio transport."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from ..mcp_stdio import CLIENT_CAPS, CURRENT, LEGACY, PROTOCOL, reject_constant
from ..planner import encode


def arguments(path):
    """Read one JSON object without passing user data on the command line."""
    raw = sys.stdin.buffer.read() if path == "-" else Path(path).read_bytes()
    data = json.loads(raw.decode("utf-8-sig"), parse_constant=reject_constant)
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object containing the tool arguments.")
    return data


def dispatch(server, command, target, payload, legacy):
    def send(method, request_id=None, **params):
        message = dict(jsonrpc="2.0", method=method, params=params)
        if request_id is not None:
            message["id"] = request_id
        if not legacy:
            params["_meta"] = {PROTOCOL: CURRENT, CLIENT_CAPS: {}}
        server.stdin.write(encode(message) + b"\n")
        server.stdin.flush()
        if request_id is None:
            return
        raw = server.stdout.readline()
        if not raw:
            raise ValueError("MCP server closed the stream without a reply.")
        reply = json.loads(raw)
        if reply.get("id") != request_id or reply.get("jsonrpc") != "2.0":
            raise ValueError("Unexpected MCP response.")
        if "error" in reply:
            raise ValueError(reply["error"]["message"])
        return reply["result"]

    if legacy:
        init = send("initialize", 0, protocolVersion=LEGACY[0], capabilities={})
        if init["protocolVersion"] != LEGACY[0]:
            raise ValueError("Unsupported legacy MCP version.")
        send("notifications/initialized")
    elif CURRENT not in send("server/discover", 0)["supportedVersions"]:
        raise ValueError("Unsupported MCP version.")

    if command == "tools":
        tools = {tool["name"]: tool for tool in send("tools/list", 1)["tools"]}
        if target is None:
            return list(tools)
        if target not in tools:
            raise ValueError("Unknown tool.")
        return tools[target]
    if command == "resources":
        if target is None:
            return [item["uri"] for item in send("resources/list", 1)["resources"]]
        return send("resources/read", 1, uri=target)["contents"]
    result = send("tools/call", 1, name=target, arguments=payload)
    content = result["content"][0]["text"]
    if result.get("isError"):
        raise ValueError(content)
    value = json.loads(content)
    if "structuredContent" not in result or value != result["structuredContent"]:
        raise ValueError("MCP structured output and JSON text disagree.")
    return value


def main():
    parser = argparse.ArgumentParser(prog="python -B -m src.mcp", description=__doc__)
    parser.add_argument("--legacy", action="store_true", help="Use the initialize handshake.")
    actions = parser.add_subparsers(dest="command", required=True)
    actions.add_parser("tools", help="List tool names or inspect a definition.").add_argument(
        "target", metavar="NAME", nargs="?")
    actions.add_parser("resources", help="List or read resources.").add_argument(
        "target", metavar="URI", nargs="?")
    call = actions.add_parser("call", help="Call one registered tool with a JSON argument object.")
    call.add_argument("target", metavar="NAME")
    call.add_argument("file", nargs="?", default="-", help="UTF-8 JSON file, or - for stdin.")
    opts = parser.parse_args()
    try:
        payload = arguments(opts.file) if opts.command == "call" else None
        with subprocess.Popen([sys.executable, "-B", "-m", "src.mcp_stdio"],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE) as server:
            result = dispatch(server, opts.command, opts.target, payload, opts.legacy)
        if server.returncode:
            raise ValueError(f"MCP server exited with code {server.returncode}.")
        sys.stdout.buffer.write(encode(result) + b"\n")
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
