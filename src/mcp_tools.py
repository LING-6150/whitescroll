"""Whitescroll commands shared by MCP discovery and execution."""
from collections.abc import Callable
from contextvars import ContextVar
from dataclasses import dataclass
from http.client import HTTPConnection, HTTPException
import json

from .classroom import (COUNT, INKS, LEVELS, MAX_SLIDES, MIN_SLIDES, SLIDE_STROKES, VECTOR_STAGES,
                        VECTORS_PER_STAGE, normalize_request, titles)
from .illustrations import ENGINES, image_engine, image_path, validate_request as validate_illustration
from .planner import INPUT, PORT, SCHEMA, STRING, clean, encode, normalize, obj, validate
from .plots import MAX_LINE_POINTS
from . import graphics

CANCELLED = ContextVar("mcp_cancelled", default=None)


def text(limit, minimum=1):
    return {"type": "string", "minLength": minimum, "maxLength": limit}


def optional(schema, **fields):
    return {**schema, "properties": {**schema["properties"], **fields}}


SUBJECT = obj(topic=text(200), level={"type": "string", "enum": list(LEVELS)})
HEADINGS = {"type": "array", "items": text(90), "maxItems": MAX_SLIDES}
SLIDES = {"type": "integer", "minimum": MIN_SLIDES, "maximum": MAX_SLIDES}
LESSON = optional(
    obj(**SUBJECT["properties"], index={"type": "integer", "minimum": 0, "maximum": MAX_SLIDES - 1},
        outline={**HEADINGS, "description": "Previous headings in order, or all planned headings."}),
    slide_count={"anyOf": [SLIDES, {"type": "string", "enum": ["auto"]}], "default": COUNT,
                 "description": "Use auto only on the opening slide. Reuse the returned count thereafter."},
    images={"type": "string", "enum": ["none", "spotlight", "visual", "all"], "default": "visual"},
    svg={"type": "boolean", "default": False,
         "description": "Request SVG drawing commands. Omit images or set it to none."},
    opening=text(240, 0), previous=text(220, 0))
TURN = obj(page=text(110), question=text(600), answer=text(2500))
CHAT = optional(
    obj(**SUBJECT["properties"], page=text(110), question=text(600)),
    context=text(1800, 0), outline=text(1100, 0),
    history={"type": "array", "maxItems": 4, "items": TURN},
    board={"type": "boolean", "description": "Allow a sketch and board layout suggestions."})
STROKE = optional(
    obj(type={"type": "string", "enum": ["icon", "circle", "box", "line", "arrow", "text"]},
        points={"type": "array", "minItems": 2, "maxItems": 2 * MAX_LINE_POINTS,
                "items": {"type": "integer", "minimum": 0, "maximum": 900}}),
    name=STRING, color={"type": "string", "enum": list(INKS)}, text=text(48))
PAGE = optional(
    obj(plan=SCHEMA, notes=STRING, narrative=STRING, question=STRING, answer=STRING),
    slide_count=SLIDES, example=STRING, scene=STRING,
    drawing={"type": "array", "maxItems": SLIDE_STROKES, "items": STROKE,
             "description": "Validated vector strokes for a 400 by 400 SVG, origin at top left."},
    icons={"type": "array", "items": {"type": ["string", "null"]}})
REPLY = optional(obj(answer=STRING), expand={"type": "boolean"},
                 drawing={"type": "array", "maxItems": len(VECTOR_STAGES) * VECTORS_PER_STAGE, "items": STROKE})
IMAGE_ID = {"type": "string", "pattern": "^[0-9a-f]{64}$"}
JOB = optional(obj(id=IMAGE_ID, state={"type": "string", "enum": ["queued", "rendering", "ready"]}),
               uri=STRING, cached={"type": "boolean"})
STATUS = obj(provider=STRING, model=STRING, state=STRING, busy={"type": "boolean"},
             krea={"type": "boolean"}, imagegen={"type": "boolean"}, image_busy={"type": "boolean"})


def request(path, data=None, *, stream=False):
    """Use the configured loopback server only. Keep previews and HTTP details off stdio."""
    cancelled = CANCELLED.get()
    connection = HTTPConnection("127.0.0.1", PORT, timeout=900)
    try:
        connection.request("GET" if data is None else "POST", "/api/" + path,
                           None if data is None else encode(data), {"Content-Type": "application/json"})
        with connection.getresponse() as response:
            if response.status != 200:
                if response.status in (400, 503):
                    failure = json.load(response)
                    if isinstance(failure, dict) and isinstance(failure.get("error"), str):
                        raise ValueError(failure["error"])
                raise ValueError(f"Whitescroll returned HTTP {response.status}.")
            if not stream:
                return json.load(response)
            for line in response:
                if cancelled and cancelled.is_set():
                    raise ValueError("Tool call cancelled.")
                item = json.loads(line)
                if item["event"] == "error":
                    raise ValueError(item["error"])
                if item["event"] == "done":
                    return item["plan" if path == "plan" else "result"]
            raise ValueError("Whitescroll closed the stream before completing the request.")
    except (OSError, HTTPException):
        raise ValueError("Cannot reach Whitescroll. Check that the server is running.") from None
    finally:
        connection.close()


def plan(args):
    data = normalize(args)
    return validate(request("plan", data, stream=True), data["layout"])


def outline(args):
    data = normalize_request("outline", args)
    return {"outline": titles(request("outline", data, stream=True))}


def lesson(args):
    # The server consumes the public request, not its expanded model prompt.
    data = dict(args, sequential=True)
    section = normalize_request("lesson", data)
    for key, limit in (("opening", 240), ("previous", 220)):
        if key in data:
            data[key] = clean(data[key], limit, True)
    page = request("lesson", data, stream=True)
    validate(page["plan"], section["layout"])
    return page


def chat(args):
    data = normalize_request("chat", args)
    if type(args.get("board", False)) is not bool:
        raise ValueError("Expected a boolean for board.")
    if any(turn.keys() != TURN["properties"].keys() for turn in args.get("history", [])):
        raise ValueError("Each history entry needs only page, question and answer.")
    return request("chat", data, stream=True)


def graphic(args):
    data = graphics.validate_request(args)
    if "graph" in data:
        return graphics.render(**data)
    return request("graphic", data)


def illustration(args):
    if "scene" in args:
        job = request("illustrate", validate_illustration(args))
    else:
        image_path(args["id"])  # Validate before using the ID in a path.
        job = request("illustrations/" + args["id"])
    image_path(job["id"])
    if job["state"] == "ready":
        job["uri"] = f"whitescroll://{image_engine(job['id'])}/{job['id']}"
    elif job["state"] not in ("queued", "rendering"):
        raise ValueError(job.get("error", "Unknown illustration. Submit the scene again."))
    return job


def status(args):
    state = request("status")
    state.setdefault("imagegen", False)  # Servers predating the image tool only support Krea2.
    return {key: state[key] for key in STATUS["properties"]}


@dataclass(frozen=True)
class Tool:
    description: str
    input_schema: dict
    output_schema: dict
    run: Callable[[dict], dict]

    def definition(self, name, structured):
        result = {"name": name, "description": self.description, "inputSchema": self.input_schema}
        if structured:
            result["outputSchema"] = self.output_schema
        return result

    def call(self, args):
        missing = set(self.input_schema["required"]) - args.keys()
        if missing:
            raise ValueError("Missing arguments: " + ", ".join(sorted(missing)))
        if args.keys() - self.input_schema["properties"].keys():
            raise ValueError("Unexpected tool arguments. Check the input schema.")
        try:
            result = self.run(args)
            if (not isinstance(result, dict) or set(self.output_schema["required"]) - result.keys()
                    or result.keys() - self.output_schema["properties"].keys()):
                raise ValueError("Unexpected result from Whitescroll.")
            return result
        except (KeyError, TypeError, json.JSONDecodeError, RecursionError):
            raise ValueError("Incomplete or invalid result from Whitescroll.") from None


PROVIDER = " Uses the server's default text model, which may send inputs to a cloud API."
TOOLS = {
    "plan_diagram": Tool("Create editable diagram JSON without changing the board." + PROVIDER,
                         INPUT, SCHEMA, plan),
    "validate_diagram": Tool("Check and normalize a diagram locally without inference or board changes.",
                             SCHEMA, SCHEMA, validate),
    "plan_outline": Tool("Plan ten class headings in order." + PROVIDER,
                         SUBJECT, obj(outline={**HEADINGS, "minItems": COUNT, "maxItems": COUNT}), outline),
    "generate_lesson": Tool("Generate one slide with a diagram, narrative, notes and quiz. Start with "
                            "index 0 and outline []. Pass the returned plan.title in the next outline. "
                            "An optional scene describes an image. Set svg to true for local vector drawing "
                            "commands instead. No image generator is called." + PROVIDER,
                            LESSON, PAGE, lesson),
    "ask_tutor": Tool("Answer a question about a class page using the supplied context and history." + PROVIDER,
                      CHAT, REPLY, chat),
    "render_graphic": Tool("Render an editable chart or directed diagram and SVG. Supply graph points as "
                           "[x,y] pairs or nodes and edges for offline rendering. Optional instruction "
                           "can specify bar, line, scatter, color, show values or layout. With only "
                           "instruction, the server's text model may send it to a cloud API.",
                           graphics.INPUT, graphics.OUTPUT, graphic),
    "generate_illustration": Tool("Illustrate a pictorial scene as a PNG. Defaults to ImageGen (sends the "
                                  "scene to OpenAI) when configured, otherwise local Krea2. Choose krea2 "
                                  "for local only. For precise charts use render_graphic. Poll illustration_status "
                                  "with the returned id until ready.",
                                  optional(obj(scene=text(600)), engine={"type": "string", "enum": list(ENGINES)}),
                                  JOB, illustration),
    "illustration_status": Tool("Check an illustration job. Read its ready URI with resources/read.",
                                obj(id=IMAGE_ID), JOB, illustration),
    "get_status": Tool("Check the default text model and illustration availability.", obj(), STATUS, status),
}
