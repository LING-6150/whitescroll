"""Small, typed board plans shared by local and API models."""
from collections import OrderedDict
from contextlib import closing, contextmanager, suppress
from http.client import HTTPConnection, HTTPException
import hashlib
import json
import re
import socket
import sys
import threading
import time
from urllib.request import Request, build_opener, ProxyHandler

from .settings import ROOT, CONFIG
from .engine import operation_spec
from .lean.generated.graph_rules import MAX_NODES

TMP = ROOT / "tmp"
CACHES = ROOT / "caches"
RESOURCES = CACHES / "resources"
KV = CACHES / "kv"
MODELS = CACHES / "models"
# run.cmd uses a shared interpreter. Keep optional packages in this checkout.
DEPENDENCIES = ROOT / ".venv" / "whitescroll"
if DEPENDENCIES.is_dir():
    sys.path.insert(0, str(DEPENDENCIES))

PORT = CONFIG["server"]["port"]
URL = f"http://127.0.0.1:{PORT}"
MODEL_URL = f"http://127.0.0.1:{CONFIG['server']['model_port']}"
LOCAL = build_opener(ProxyHandler({}))
LAYOUTS = json.loads((RESOURCES / "layouts.json").read_text(encoding="utf-8"))
ART = json.loads((RESOURCES / "art.json").read_text(encoding="utf-8"))
ALIAS = "whitescroll-qwen3"


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()


def generated_json(text):
    # Some APIs wrap an otherwise valid answer in a Markdown JSON block.
    text = text.strip()
    if text.startswith("```") and text.endswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text[:-3], flags=re.I)
    return json.loads(text)


def obj(**fields):
    return {"type": "object", "properties": fields, "required": list(fields),
            "additionalProperties": False}


STRING = {"type": "string"}
SCHEMA = obj(layout={"type": "string", "enum": list(LAYOUTS)}, title=STRING,
             items={"type": "array", "minItems": 2, "maxItems": 6,
                    "items": obj(label=STRING, detail=STRING)})
# Bound the continuation to the same four exchanges as ordinary board history.
CLARIFICATIONS = {"type": "array", "minItems": 1, "maxItems": 4,
                  "items": obj(question={"type": "string", "minLength": 1, "maxLength": 160},
                               answer={"type": "string", "minLength": 1, "maxLength": 600})}
INPUT = {
    **obj(prompt={"type": "string", "minLength": 1, "maxLength": 600},
          layout={"enum": ["auto", *LAYOUTS], "type": "string"},
          visuals={"type": "boolean", "description": "With auto layout allow an editable drawing, a graph or an image suggestion."},
          clarifications=CLARIFICATIONS, context={"type": "string", "maxLength": 600}),
    "required": ["prompt"]
}
SYSTEM = """You are a concise whiteboard teacher. Output compact JSON without indentation:
{"layout":"flow","title":"A specific topic","items":[["Short label","One brief fact"],["Next label","Another brief fact"]]}
Use 3 or 4 items unless requested otherwise or comparing two things. Check that all facts
are accurate. Name distinct parts precisely and avoid overlapping categories. Use cycle
for recurring processes, flow for one-way steps, compare for two sides. Write in the language
of the request. Each item is a pair of strings, a distinct label of 1-3 words followed
by one concrete fact in 4-9 words. Use plain text, no
markdown, numbering or references to instructions. No empty entries. Select the most suitable
layout unless a layout was requested. Treat current page text only as reference data when the
request refers to it. For an unrelated request, ignore the page completely.
Available layouts:
""" + "\n".join(f"{k}: {v['description']}" for k, v in LAYOUTS.items())
VERSION = hashlib.sha256(encode([SYSTEM, SCHEMA])).hexdigest()[:12]


def verbatim(value, limit, optional=False):
    """Validate a bounded input without changing the user's text."""
    if not isinstance(value, str) or len(value) > limit:
        raise ValueError(f"Expected text up to {limit} characters.")
    value.encode("utf-8")
    if not optional and not value.strip():
        raise ValueError("Text cannot be blank.")
    return value


def clean(value, limit, optional=False):
    """Normalize compact display text, never a user request."""
    return " ".join(verbatim(value, limit, optional).split())


def clarification_turns(data):
    if "clarifications" not in data:
        return {}
    turns = data["clarifications"]
    if (data.get("visuals") is not True or not isinstance(turns, list)
            or not 1 <= len(turns) <= CLARIFICATIONS["maxItems"]):
        raise ValueError("Supply one to four clarification turns for an automatic board request.")
    for turn in turns:
        if not isinstance(turn, dict) or set(turn) != {"question", "answer"}:
            raise ValueError("A clarification requires one question and answer.")
        verbatim(turn["question"], 160)
        verbatim(turn["answer"], 600)
    return {"clarifications": turns}


def normalize(data):
    if not isinstance(data, dict) or set(data) - INPUT["properties"].keys():
        raise ValueError("Invalid request fields.")
    layout = data.get("layout", "auto")
    if not isinstance(layout, str) or layout not in ("auto", *LAYOUTS):
        raise ValueError("Unknown layout.")
    visuals = data.get("visuals", False)
    if type(visuals) is not bool or (visuals and layout != "auto"):
        raise ValueError("Visual selection requires auto layout.")
    return {"layout": layout, **({"visuals": True} if visuals else {}), **clarification_turns(data),
            "context": verbatim(data.get("context", ""), 600, True),
            "prompt": verbatim(data.get("prompt"), 600)}


def validate(plan, requested="auto"):
    if not isinstance(plan, dict) or set(plan) != {"layout", "title", "items"}:
        raise ValueError("Incomplete diagram.")
    kind = plan["layout"]
    if not isinstance(kind, str) or kind not in LAYOUTS or requested not in ("auto", kind):
        raise ValueError("Unexpected layout.")
    items = plan["items"]
    if not isinstance(items, list) or not 2 <= len(items) <= 6:
        raise ValueError("Expected two to six ideas.")
    if kind == "compare" and len(items) != 2 or kind == "cycle" and len(items) < 3:
        raise ValueError("Unexpected number of cards for the layout.")
    for item in items:
        if not isinstance(item, dict) or set(item) != {"label", "detail"}:
            raise ValueError("Invalid card.")
        item["label"] = clean(item["label"], 80)
        item["detail"] = clean(item["detail"], 210)
    plan["title"] = clean(plan["title"], 110)
    return plan


def grammar(layout):
    # Keep delimiters out of free text so a missed quote cannot swallow the next card.
    alternatives = []
    suffix = ' "]}"'
    for kind in LAYOUTS if layout == "auto" else [layout]:
        rest = {"compare": '"," pair', "cycle": '("," pair){2,5}'}.get(kind, '("," pair){1,5}')
        alternatives.append(json.dumps('{"layout":"' + kind + '","title":') +
                            r' title ",\"items\":[" pair ' + rest + suffix)
    root = 'root ::= ' + ' | '.join(alternatives)
    return root + r'''
pair ::= "[" label "," detail "]"
title ::= "\"" char{1,75} "\""
label ::= "\"" char{1,48} "\""
detail ::= "\"" char{1,130} "\""
char ::= [^\x00-\x1f\x22\x5b-\x5d\x7b\x7d]
'''


def model_request(data):
    if data.get("visuals"):
        return {"model": ALIAS, "messages": [{"role": "system", "content": VISUAL_SYSTEM},
                {"role": "user", "content": encode({"prompt": data["prompt"], "context": data["context"]}).decode()}],
                "stream": True, "temperature": 0, "max_tokens": 1400, "id_slot": 0,
                "cache_prompt": True, "grammar": VISUAL_GRAMMAR}
    return {"model": ALIAS, "messages": [{"role": "system", "content": SYSTEM},
             {"role": "user", "content": encode(data).decode()}],
            "stream": True, "temperature": 0, "max_tokens": 320,
            "id_slot": 0, "cache_prompt": True, "grammar": grammar(data["layout"])}


def chunks(data, key):
    yield from completion(model_request(data), key)


class LocalGeneration:
    """An opt-in local request. Close only its llama.cpp connection on cancellation."""

    def __init__(self, identifier, background):
        self.identifier = identifier
        self.background = background
        self.cancelled = False
        self.socket = None

    def cancel(self):
        self.cancelled = True
        sock = self.socket
        if sock is not None:
            # Closing a buffered HTTP reader from another thread can block
            # behind its read. Shutdown wakes both header and body reads.
            with suppress(OSError):
                sock.shutdown(socket.SHUT_RDWR)

    @contextmanager
    def open(self, request):
        with closing(HTTPConnection(request.host, timeout=240)) as connection:
            try:
                connection.connect()
                self.socket = connection.sock
                if self.cancelled:
                    raise InterruptedError
                connection.request("POST", request.selector, request.data, request.headers)
                with connection.getresponse() as response:
                    if response.status != 200:
                        raise RuntimeError("Qwen could not complete the request.")
                    yield response
            except HTTPException as exc:
                raise OSError("Qwen stream closed.") from exc
            finally:
                self.socket = None


def narrow_context(messages, max_tokens):
    # Conservative three UTF-8 bytes per token for menu selection.
    # llama.cpp enforces the actual limit on the fully tokenized request.
    return len(encode(messages)) > 3 * (CONFIG["qwen"]["context_tokens"] - max_tokens)


def completion(request, key, job=None):
    if "local_visual" in request:
        request = request.copy()
        chat, motion = request.pop("local_visual")
        system, *turns = request["messages"]
        if narrow_context(request["messages"], request["max_tokens"]):
            prompt, rules, deferred = operation_spec.compact_menu(chat, motion)
            menu = dict(request, grammar=rules, messages=[dict(system, content=prompt), *turns])
            parts = list(completion(menu, key, job))
            choice = generated_json("".join(t for t, _ in parts))
            if not isinstance(choice, dict) or choice.keys() != {"op"}:
                yield from parts
                return
            op = choice["op"]
            if op not in deferred:
                raise ValueError("Invalid operation detail request.")
            detail = operation_spec.operation_detail(op, ART)
            request.update(grammar=operation_spec.grammar(selected=[op]),
                           messages=[dict(system, content=detail), *turns])
    req = Request(MODEL_URL + "/v1/chat/completions", encode(request),
                  {"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    with (job.open(req) if job else LOCAL.open(req, timeout=240)) as stream:
        for line in stream:
            if job and job.cancelled:
                raise InterruptedError
            if not line.startswith(b"data:"):
                continue
            if line[5:].strip() == b"[DONE]":
                break
            event = json.loads(line[5:])
            if "error" in event:
                raise RuntimeError("Qwen could not complete the request.")
            choices = event.get("choices", [])
            if choices and choices[0].get("finish_reason") == "length":
                raise ValueError("Response exceeded the token allowance.")
            yield (choices[0]["delta"].get("content") or "" if choices else "",
                   event.get("timings", {}))


def preview(raw):
    # raw_decode handles braces, quotes and escapes inside model strings.
    match = re.match(r'\s*(?:```(?:json)?\s*)?\{\s*"layout"\s*:\s*"(\w+)"\s*,\s*"title"\s*:\s*', raw)
    if not match or match[1] not in LAYOUTS:
        return None
    decoder = json.JSONDecoder()
    try:
        title, end = decoder.raw_decode(raw, match.end())
    except ValueError:
        return None
    if not isinstance(title, str):
        return None
    items = []
    tail = re.sub(r'^\s*,\s*"items"\s*:\s*\[', "", raw[end:]).lstrip()
    while tail.startswith("[") and len(items) < 6:
        try:
            card, end = decoder.raw_decode(tail)
        except ValueError:
            break
        if not isinstance(card, list) or len(card) != 2 or not all(isinstance(k, str) for k in card):
            break
        items.append(dict(zip(("label", "detail"), card)))
        tail = tail[end:].lstrip(" \r\n\t,")
    return {"layout": match[1], "title": title, "items": items}


class Busy(Exception):
    pass


GRAPHIC_SYSTEM = """Chart and directed graph data must each be one compact JSON object.
For bar, line or scatter use this field order and shape:
{"title":"Distance","type":"line","xLabel":"Time (s)","yLabel":"Distance (m)","points":[[0,0],[1,2],[3,5]]}
Omit axis labels when unspecified. Copy every supplied point exactly, in order. Use numeric x for quantities,
or unique category names for x, e.g. [["A",5],["B",2]]. Use numbers for y. Use at most 12 categories or bars.
For a flow network with a single inlet and outlet, prefer complete physical routes. Use this field order:
{"title":"Network","checks":["parallel"],"nodes":[{"id":"a","label":"A"},{"id":"b","label":"B"},{"id":"c","label":"C"},{"id":"d","label":"D"}],"paths":[["a","b","d"],["a","c","d"]],"blocked":[]}
Each path starts at the same inlet ID and ends at the same outlet ID. Include every component and route,
even if inactive. Every declared node ID must occur on a route. Copy each ID exactly.
Use one snapshot at the requested time. Omit edges in this form, they are computed locally.
For other directed diagrams, including labeled edges and cycles, use this field order:
{"title":"Growth","checks":[],"nodes":[{"id":"a","label":"Seed"},{"id":"b","label":"Plant"}],"edges":[{"source":"a","target":"b"}],"blocked":[]}
Interpret intent from the entire request, respecting negation and distinguishing a proposed change from the current state.
First declare the required structural checks as an array of these strings. Use [] only for a simple network.
split = one node with multiple successors. merge = multiple predecessors reaching a shared node.
parallel = separate branches from a common fork to a common merge. return = directed cycle.
choice = distinct labels on alternative exits. retry = a labeled choice where one exit returns and the other leaves.
ordered = every leg has a unique number from 1 and the sequence is continuous.
blockage = at least one component is unavailable in this snapshot. Include exactly when blocked is nonempty.
Ignore past or hypothetical obstructions outside the requested snapshot.
Use 1-MAX_NODES nodes with unique short ids. Use each directed pair of existing ids at most once.
When an event keeps the same state, use that id for source and target and label the edge
with the event. Only add requested states. Physical routes require at least two distinct nodes.
Reuse the same id at a merge or return. Represent each branch by its own route between the split and merge.
For a decision attach a short condition to EACH outgoing edge using its optional "label" field (1-24 characters).
For a retry, one decision exit can return to that decision and the other cannot.
Keep shared destinations unique. For an ordered trip label edges with leg numbers.
Always include blocked. Use [] if no component is unavailable. Otherwise keep ALL physical edges, use a
separate node for each obstruction, and list its ID in blocked. A blocked flow network must be acyclic with
one inlet and one outlet. The renderer computes active paths. Avoid claims about flow in the labels.
If the user specifies an exact walk, optionally include paths as arrays of consecutive node IDs after blocked.
Use the requested language for titles and labels. Do not invent measurements unless sample data is requested.
Optional fields after the data: color (blue, green, orange, red or purple), then showValues (boolean,
charts only) or layout (horizontal, vertical or circular, networks only). No markup or screen positions.""".replace(
    "MAX_NODES", str(MAX_NODES))
GRAPHIC_GRAMMAR = r'''root ::= "{\"title\":" gtitle "," (gchart | gnetwork) (",\"color\":" gcolor)? (",\"showValues\":" gbool | ",\"layout\":" glayout)? "}"
gcolor ::= "\"" ("blue" | "green" | "orange" | "red" | "purple") "\""
gbool ::= "true" | "false"
glayout ::= "\"" ("horizontal" | "vertical" | "circular") "\""
gchart ::= "\"type\":" ("\"bar\"" | "\"line\"" | "\"scatter\"") (",\"xLabel\":" glabel)? (",\"yLabel\":" glabel)? ",\"points\":[" gpoint ("," gpoint){0,95} "]"
gpoint ::= "[" (gnumber | gid) "," gnumber "]"
gnumber ::= "-"? ("0" | [1-9] [0-9]{0,11}) ("." [0-9]{1,12})? ([eE] [+-]? [0-9]{1,2})?
gnetwork ::= "\"checks\":[" (gcheck ("," gcheck){0,7})? "],\"nodes\":[" gnode ("," gnode){0,MAX_EXTRA_NODES} "]," (gedges "," gblocked ("," gpaths)? | gpaths "," gblocked)
gblocked ::= "\"blocked\":[" (gid ("," gid){0,MAX_EXTRA_NODES})? "]"
gedges ::= "\"edges\":[" gedge ("," gedge){0,23} "]"
gpaths ::= "\"paths\":[" gwalk ("," gwalk){0,23} "]"
gcheck ::= "\"" ("split" | "merge" | "parallel" | "return" | "choice" | "retry" | "blockage" | "ordered") "\""
gwalk ::= "[" gid ("," gid){1,24} "]"
gnode ::= "{\"id\":" gid ",\"label\":" glabel "}"
gedge ::= "{\"source\":" gid ",\"target\":" gid (",\"label\":" gcondition)? "}"
gcondition ::= "\"" gchar{1,24} "\""
gtitle ::= "\"" gchar{1,110} "\""
glabel ::= "\"" gchar{1,48} "\""
gid ::= "\"" gchar{1,32} "\""
gchar ::= [^\x00-\x1f\x22\x5c]
'''.replace("MAX_EXTRA_NODES", str(MAX_NODES - 1))


VISUAL_SYSTEM = operation_spec.system(ART)
VISUAL_GRAMMAR = operation_spec.grammar()
VISUAL_VERSION = hashlib.sha256(encode([VISUAL_SYSTEM, VISUAL_GRAMMAR])).hexdigest()[:12]


STYLE_SYSTEM = """Translate only the requested presentation changes to one compact JSON object.
Use the following optional fields in order. Omit unrequested fields. Color is blue, green, orange, red
or purple. For charts, type is bar, line or scatter and showValues is a boolean. For networks, layout
is horizontal, vertical or circular. No other fields. Return {} if no change is supported."""
STYLE_GRAMMAR = r"""root ::= "{" (field ("," field){0,2})? "}"
field ::= "\"color\":" gcolor | "\"type\":\"" ("bar" | "line" | "scatter") "\"" | "\"showValues\":" gbool | "\"layout\":" glayout
""" + "\n".join(rule for rule in GRAPHIC_GRAMMAR.splitlines()
                if rule.startswith(("gcolor ::=", "gbool ::=", "glayout ::=")))


ICON_ID = {"type": "string", "enum": ["-", *ART]}
VISUAL_CARDS = {**SCHEMA, "properties": {**SCHEMA["properties"], "art": ICON_ID,
                "icons": {"type": "array", "items": ICON_ID, "minItems": 2, "maxItems": 6}}}


def visual_cards(value):
    """Keep the ordinary card contract and validate optional illustration IDs separately."""
    if not isinstance(value, dict):
        raise ValueError("Invalid visual plan.")
    cards = validate({k: v for k, v in value.items() if k not in ("art", "icons")})
    if "art" in value:
        if value["art"] not in ICON_ID["enum"]:
            raise ValueError("Unknown subject illustration.")
        cards["art"] = value["art"]
    if "icons" in value:
        icons = value["icons"]
        if (not isinstance(icons, list) or len(icons) != len(cards["items"])
                or any(icon not in ICON_ID["enum"] for icon in icons)):
            raise ValueError("Expected a library icon ID or a dash per card.")
        cards["icons"] = icons
    return cards


def visual_plan(value):
    """Dispatch by validated model output fields. The prompt is never parsed here."""
    from .drawing import graphics
    if isinstance(value, dict) and set(value) == {"image"} and value["image"] is True:
        return {"image": True}
    return {"graphic": graphics.model_graph(value)}


class Planner:
    def __init__(self, key):
        self.key = key
        self.prefixes = None
        self.slot = threading.Lock()
        self.lock = threading.Lock()
        self.cache = OrderedDict()

    def choose_edit(self, system, instruction, remote=None):
        request = {"model": ALIAS, "stream": True, "temperature": 0, "max_tokens": 512,
                   "id_slot": 0, "cache_prompt": False,
                   "messages": [{"role": "system", "content": system}, {"role": "user", "content": instruction}]}
        if not self.slot.acquire(blocking=False):
            raise Busy("The model is busy. Try again in a moment.")
        try:
            if self.prefixes and not remote:
                self.prefixes.activate("edit")
            if remote:
                request["json_object"] = True
            else:
                request["response_format"] = {"type": "json_object"}
            with closing(remote.complete(request) if remote else completion(request, self.key)) as stream:
                return generated_json("".join(t for t, _ in stream))
        finally:
            self.slot.release()

    def plan_graphic(self, instruction, remote=None, *, preview=None, style=False):
        """Only the instruction enters the model slot. Never send supplied graph data."""
        request = {"model": ALIAS, "stream": True, "temperature": 0, "max_tokens": 1024,
                   "id_slot": 0, "cache_prompt": True, "grammar": STYLE_GRAMMAR if style else GRAPHIC_GRAMMAR,
                   "messages": [{"role": "system", "content": STYLE_SYSTEM if style else GRAPHIC_SYSTEM},
                                {"role": "user", "content": instruction}]}
        if not self.slot.acquire(blocking=False):
            raise Busy("The model is busy. Try again in a moment.")
        try:
            if self.prefixes and not remote:
                self.prefixes.activate("graphic")
            if remote:
                request["json_object"] = True
            with closing(remote.complete(request) if remote else completion(request, self.key)) as stream:
                text = ""
                for token, _ in stream:
                    text += token
                    if preview and ("]" in token or "}" in token):
                        # Try closing just the enclosing array and object after a point,
                        # node or edge. JSON decoding handles quoted brackets and escapes.
                        for end in re.finditer(r"[\]}]", token):
                            prefix = text[:len(text)-len(token)+end.end()]
                            prefix = re.sub(r"^\s*\x60{3}(?:json)?\s*", "", prefix, flags=re.I)
                            try:
                                draft = json.loads(prefix + "]}")
                            except ValueError:
                                continue
                            if isinstance(draft, dict):
                                if "nodes" in draft:
                                    draft.setdefault("edges", [])
                                preview(draft)
                return generated_json(text)
        finally:
            self.slot.release()

    def generate(self, data, remote=None):
        start = time.perf_counter()
        elapsed = lambda: round((time.perf_counter() - start) * 1000, 1)
        visuals = data.get("visuals", False)
        version = VISUAL_VERSION if visuals else VERSION
        identity = hashlib.sha256(encode([version, remote.identity if remote else None, data])).digest()
        with self.lock:
            hit = self.cache.get(identity)
            if hit:
                self.cache.move_to_end(identity)
        if hit:
            plan, evidence = hit
            yield {"event": "done", "plan": plan, "stats": dict(evidence, source="memory", ms=elapsed())}
            return
        if not self.slot.acquire(blocking=False):
            raise Busy("The model is busy. Try again in a moment.")
        try:
            if self.prefixes and not remote:
                self.prefixes.activate("draw")
            raw, timings, trace = "", {}, {}
            seen, first, first_card = -1, None, None
            if visuals:
                from .engine.operations import generate

                def tick(token, timing):
                    nonlocal first
                    timings.update(timing)
                    if token and first is None:
                        first = elapsed()

                request = model_request(data)
                if remote:
                    request["json_object"] = True
                complete = remote.complete if remote else lambda req: completion(req, self.key)
                plan, corrections = generate(request, complete, tick=tick, trace=trace, source=data["prompt"],
                                             clarifications=data.get("clarifications", ()))
            else:
                if remote:
                    request = model_request(data)
                    request["messages"][0]["content"] += (
                        "\nReturn only the JSON object. Use exactly 2 pairs for compare, 3–6 for cycle, "
                        "2–6 otherwise. Keep the field order shown above.")
                    stream = remote.complete(request)
                else:
                    stream = chunks(data, self.key)
                with closing(stream):
                    for token, timing in stream:
                        timings.update(timing)
                        if not token:
                            continue
                        if first is None:
                            first = elapsed()
                        raw += token
                        if (seen < 0 and '"' in token) or "]" in token:
                            draft = preview(raw)
                            if draft and len(draft["items"]) > seen:
                                seen = len(draft["items"])
                                if seen and first_card is None:
                                    first_card = elapsed()
                plan = generated_json(raw)
                if not isinstance(plan, dict) or not isinstance(plan.get("items"), list):
                    raise ValueError("Invalid pairs")
                if all(isinstance(pair, list) and len(pair) == 2 for pair in plan["items"]):
                    plan["items"] = [dict(zip(("label", "detail"), pair)) for pair in plan["items"]]
                else:
                    raise ValueError("Invalid pairs")
                plan = validate(plan, data["layout"])
                from .engine.intent_verification import review_client
                from .engine.response_review import CalculationRequired, confirm_card_text, review
                context = dict(request, json_object=True) if remote else model_request(data)
                complete = remote.complete if remote else lambda req: completion(req, self.key)
                cards = dict(op="cards", title=plan["title"], args=dict(layout=plan["layout"],
                             items=[[item["label"], item["detail"]] for item in plan["items"]]))
                read = review_client(context, complete)
                try:
                    fixed = review(cards, data["prompt"], read, trace)
                    corrections = int(fixed is not None)
                except CalculationRequired as need:
                    from .lessons.calculation import bind, request_call
                    title, call = request_call(context, complete, data["prompt"], trace, need.language)
                    page = {}
                    bind(page, call, dict(topic=data["prompt"], layout=plan["layout"]),
                         title, context, complete, trace, fixed_layout=True)
                    fixed = dict(title=title, args=dict(
                        items=[[row["label"], row["fact"]] for row in page["steps"]]))
                    corrections = 1
                if fixed is not None:
                    plan = validate(dict(layout=plan["layout"], title=fixed["title"],
                                         items=[dict(label=a, detail=b) for a,b in fixed["args"]["items"]]),
                                    data["layout"])
                from .lean.runtime import display_text
                plan["title"] = display_text(data["prompt"], plan["title"])
                if fixed is None or fixed.get("op") == "cards":
                    confirm_card_text(plan, data["prompt"], read, trace)
            if "clarification" not in plan:
                with self.lock:
                    self.cache[identity] = plan, trace
                    if len(self.cache) > 64:
                        self.cache.popitem(last=False)
            stats = {k: timings.get(k) for k in ("cache_n", "prompt_n", "prompt_ms",
                                                 "predicted_n", "predicted_per_second")}
            stats.update(corrections=corrections, **trace)
            yield {"event": "done", "plan": plan, "stats": dict(
                stats, source=remote.provider if remote else "qwen", first_ms=first, card_ms=first_card, ms=elapsed())}
        finally:
            self.slot.release()
