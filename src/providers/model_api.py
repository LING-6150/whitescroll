"""Server-side credentials, streaming text adapters and the OpenAI image tool."""
import base64
from contextlib import contextmanager
from dataclasses import dataclass, field
from http.client import HTTPException, RemoteDisconnected
import json
import os
import threading
from time import monotonic
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .api_tokens import TokenStore
from .model_usage import Activity
from ..planner import ART
from ..settings import API_TOKENS_FILE, IMAGE_MODELS, MODEL_API, MODEL_CHOICES, model_id, valid_key


@dataclass(frozen=True)
class Provider:
    name: str
    env: str
    base_url: str
    alternate_env: str = ""
    generation_path: str = "/chat/completions"

    @property
    def endpoint(self):
        return self.base_url + self.generation_path


PROVIDERS = {
    "kimi": Provider("Kimi", "MOONSHOT_API_KEY", "https://api.moonshot.ai/v1", "KIMI_API_KEY"),
    "minimax": Provider("MiniMax", "MINIMAX_API_KEY", "https://api.minimax.io/v1"),
    "deepseek": Provider("DeepSeek", "DEEPSEEK_API_KEY", "https://api.deepseek.com"),
    "claude": Provider("Claude", "ANTHROPIC_API_KEY", "https://api.anthropic.com/v1", "CLAUDE_API_KEY", "/messages"),
    "codex": Provider("Codex", "OPENAI_API_KEY", "https://api.openai.com/v1", "CODEX_API_KEY", "/responses"),
    "gemini": Provider("Gemini", "GEMINI_API_KEY", "https://generativelanguage.googleapis.com/v1beta",
                       "GOOGLE_API_KEY", "/models/{}:streamGenerateContent?alt=sse"),
}


def _strict_parameters(schema):
    """DeepSeek strict mode omits length keywords. MCP still checks the full contract."""
    result = {k: v for k, v in schema.items()
              if k not in ("minLength", "maxLength", "minItems", "maxItems")}
    if "properties" in schema:
        result["properties"] = {key: _strict_parameters(value) for key, value in schema["properties"].items()}
    if "items" in schema:
        result["items"] = _strict_parameters(schema["items"])
    if "anyOf" in schema:
        result["anyOf"] = [_strict_parameters(option) for option in schema["anyOf"]]
    return result


class ModelError(RuntimeError):
    """Safe to display. Never include keys, provider response bodies or request data."""


class ToolCallShapeError(ModelError):
    """The planner stream did not contain a single unambiguous function call."""


class _ToolEnvelopeError(ModelError):
    """The provider finished a text reply in a function-only turn."""

    def __init__(self, body, finish):
        super().__init__("A native function call without accompanying text is required.")
        self.body, self.finish = body, finish


class _TransientToolError(ModelError):
    """A tool inference connection timed out or closed unexpectedly."""


class Credentials:
    """Session overrides take precedence over environment and project keys."""
    def __init__(self, token_path=None):
        self.keys = {}
        self.tokens = TokenStore(token_path) if token_path else None
        self.activity = {p: Activity() for p in PROVIDERS}
        self.lock = threading.RLock()

    @property
    def token_state(self):
        return self.tokens.state if self.tokens else "disabled"

    def update(self, payload):
        if self.tokens and isinstance(payload, dict) and "action" in payload:
            with self.lock:
                previous = {p: self.lookup(p)[0] for p in PROVIDERS}
                self.tokens.update(payload)
                if payload["action"] == "save":
                    self.keys.pop(payload["provider"], None)
                for p in PROVIDERS:
                    if previous[p] != self.lookup(p)[0]:
                        self.activity[p] = Activity()
            return
        if not isinstance(payload, dict) or set(payload) != {"provider", "key"}:
            raise ValueError("Expected a provider and key.")
        provider, key = payload["provider"], payload["key"]
        if not isinstance(provider, str) or provider not in PROVIDERS:
            raise ValueError("Unknown API provider.")
        with self.lock:
            previous = self.lookup(provider)[0]
            if key is None:
                self.keys.pop(provider, None)
            elif valid_key(key):
                self.keys[provider] = key
            else:
                raise ValueError("Check the API key for spaces or invalid characters.")
            if previous != self.lookup(provider)[0]:
                self.activity[provider] = Activity()

    def lookup(self, provider):
        spec = PROVIDERS[provider]
        with self.lock:
            if provider in self.keys:
                return self.keys[provider], "session"
            for env in (spec.env, spec.alternate_env):
                if env and valid_key(os.getenv(env, "")):
                    return os.environ[env], env
            if self.tokens and provider in self.tokens.keys:
                return self.tokens.keys[provider], API_TOKENS_FILE.name
        return "", ""

    def catalog(self):
        return {p: {"name": spec.name, "env": spec.env, "key_source": self.lookup(p)[1],
                    "saved": bool(self.tokens and p in self.tokens.keys),
                    "model": MODEL_API["models"][p], "choices": MODEL_CHOICES[p], "discovery": True}
                for p, spec in PROVIDERS.items()}

    def select(self, provider, model=None):
        if provider == "local" and model is None:
            return None
        if provider not in PROVIDERS or (model is not None and not model_id(model)):
            raise ValueError("Invalid provider or model ID.")
        with self.lock:
            return RemoteModel(provider, model or MODEL_API["models"][provider],
                               self.lookup(provider)[0], self.activity[provider])


class NoRedirect(HTTPRedirectHandler):
    # An upstream redirect must never receive an API key or class material.
    def redirect_request(self, *args, **kwargs):
        return None


HTTP = build_opener(NoRedirect())
IMAGE_SIZE = 1024
MAX_IMAGE_RESPONSE = 16 * 1024 * 1024
MAX_MODEL_LIST = 1024 * 1024


def instruction_ids(provider, catalog):
    """Only expose usable model IDs, never the upstream metadata or error text."""
    rows = catalog["models" if provider == "gemini" else "data"]
    if not isinstance(rows, list):
        raise ValueError()
    ids = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        name = row.get("id")
        if provider == "gemini":
            if "generateContent" not in (row.get("supportedGenerationMethods") or []):
                continue
            name = row.get("name")
            if not isinstance(name, str) or not name.startswith("models/"):
                continue
            name = name.removeprefix("models/")
        if not model_id(name):
            continue
        lower = name.lower()
        if provider == "minimax" and not lower.startswith("minimax-m"):
            continue
        if provider == "codex" and not lower.startswith(("gpt-", "o1", "o3", "o4", "codex-")):
            continue
        if any(part in lower for part in ("embedding", "audio", "image", "tts", "realtime",
                                          "transcribe", "moderation", "live-", "video", "music")):
            continue
        ids.append(name)
    # Keep the configured default and familiar presets first only when listed.
    preferred = (MODEL_API["models"][provider], *MODEL_CHOICES[provider])
    return list(dict.fromkeys([name for name in preferred if name in ids] + ids))


def _reference_turns(turns):
    """Start a fresh request when a provider requires unavailable reasoning history."""
    if len(turns) < 2:
        return turns
    # Saved classes contain only the visible exchange, potentially from another model.
    history = json.dumps(turns[:-1], ensure_ascii=False)
    prompt = "Prior exchanges for reference:\n" + history + "\n\n" + turns[-1]["content"]
    return [{"role": "user", "content": prompt}]


@dataclass(frozen=True)
class RemoteModel:
    independent_reviews = True  # Each completion opens its own HTTP stream.
    provider: str
    model: str
    key: str = field(repr=False)
    activity: Activity | None = field(default=None, repr=False, compare=False)

    @property
    def identity(self):
        return self.provider, self.model

    def auth_headers(self):
        if self.provider == "claude":
            return {"x-api-key": self.key, "anthropic-version": "2023-06-01"}
        if self.provider == "gemini":
            return {"x-goog-api-key": self.key}
        return {"Authorization": "Bearer " + self.key}

    def list_models(self):
        spec = PROVIDERS[self.provider]
        url = spec.base_url + "/models" + ("?pageSize=1000" if self.provider == "gemini" else "")
        request = Request(url, headers={"Accept": "application/json", **self.auth_headers()})
        try:
            with self._open(request, discovery=True) as response:
                raw = response.read(MAX_MODEL_LIST + 1)
            if len(raw) <= MAX_MODEL_LIST:
                models = instruction_ids(self.provider, json.loads(raw))
                if models and self.key not in models:
                    return models
        except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
            pass
        raise ModelError(f"{spec.name} did not return an instruction model list.")

    def request(self, messages, *, json_object=False, visual_tools=False, verification_tool=None,
                verification_component=None):
        spec = PROVIDERS[self.provider]
        endpoint = spec.endpoint.format(self.model)
        limit = MODEL_API["max_output_tokens"]
        system, turns = messages[0]["content"], messages[1:]
        headers = {"Content-Type": "application/json", "Accept": "text/event-stream", **self.auth_headers()}
        if self.provider == "claude":
            body = dict(model=self.model, system=system, messages=turns, max_tokens=limit, stream=True)
        elif self.provider == "gemini":
            contents = [{"role": "model" if t["role"] == "assistant" else "user",
                         "parts": [{"text": t["content"]}]} for t in turns]
            body = dict(systemInstruction={"parts": [{"text": system}]}, contents=contents,
                        generationConfig={"maxOutputTokens": limit})
        elif self.provider == "codex":
            body = dict(model=self.model, instructions=system, input=turns, stream=True, store=False,
                        max_output_tokens=limit, reasoning={"effort": "low"})
        else:
            body = dict(model=self.model, messages=messages, max_tokens=limit, stream=True)
            if self.provider == "deepseek":
                # Keep the selected effort explicit for drafts, tools, reviews and retries.
                body["thinking"] = {"type": "enabled"}
                body["reasoning_effort"] = MODEL_API["deepseek_reasoning_effort"]
                if verification_tool is not None:
                    from ..mcp_tools import STATEMENT_TOOL, verification_contract
                    if visual_tools:
                        raise ModelError("The independent verifier requires exactly one permitted tool.")
                    try:
                        tool = verification_contract(verification_tool, verification_component)
                    except ValueError as exc:
                        raise ModelError(str(exc)) from None
                    # Honor the optional, narrower override on existing profiles.
                    if verification_tool == STATEMENT_TOOL and verification_component in (
                            "claimChecks", "claimSource", "dependencies", "dependencyField",
                            "lessonTask", "quizTask", "quizResponse"):
                        body["reasoning_effort"] = MODEL_API["deepseek_claim_effort"]
                    endpoint = spec.base_url + "/beta" + spec.generation_path
                    body["tools"] = [dict(type="function", function=dict(
                        name=verification_tool, description=tool.description, strict=True,
                        parameters=_strict_parameters(tool.input_schema)))]
                elif visual_tools:
                    # Only expose the offline renderers. Never offer recursive planning
                    # or commands that change a board to the automatic planner.
                    from ..mcp_tools import planner_parameters, planner_tools, TOOLS
                    body["tools"] = [dict(type="function", function=dict(name=name,
                        description=TOOLS[name].description, parameters=planner_parameters(visual_tools, name)))
                        for name in planner_tools(visual_tools)]
                elif json_object:
                    body["response_format"] = {"type": "json_object"}
                if "tools" in body:
                    # Thinking rejects forced tool_choice. The stream validator
                    # still requires exactly one allowed call and no answer text.
                    body["tool_choice"] = "auto"
                    instruction = ("Submit exactly one native function call. Put the requested "
                                   "object in its arguments. Do not return prose or standalone JSON.")
                    if messages[0]["role"] == "system":
                        instruction = system + "\n" + instruction
                    else:
                        turns = messages
                    body["messages"] = [dict(role="system", content=instruction), *_reference_turns(turns)]
            elif self.provider == "minimax":
                body.update(reasoning_split=True, reasoning_effort="low")
                if json_object:
                    # MiniMax's chat endpoint takes this as a prompt constraint.
                    # Keep the JSON example as the last part of the system message.
                    instruction = ("Return exactly one JSON object. Start with { and end with }. "
                                   "Do not wrap it in an array or Markdown. Escape quotes and backslashes "
                                   "inside strings. Follow the requested array lengths and value types.\n")
                    body["messages"] = [dict(messages[0], content=instruction + system), *turns]
            elif self.model.startswith("kimi-k3"):
                body["reasoning_effort"] = "low"
                body["messages"] = [messages[0], *_reference_turns(turns)]
        return Request(endpoint, json.dumps(body, ensure_ascii=False).encode(), headers)

    def slide_fields(self, raw, data):
        """Return slide fields and whether the worked example must be validated."""
        if self.provider == "minimax" and isinstance(raw, list) and len(raw) == 1:
            # A single enclosing array is unambiguous. Never pick from multiple slides.
            raw = raw[0]
        if not isinstance(raw, dict):
            return raw, True
        if self.provider not in ("kimi", "minimax", "deepseek"):
            return raw, True
        # The app assigns the layout, saved heading and class length. Never forward
        # echoed prompt metadata or arbitrary model fields into a saved page.
        fields = {"items", "notes", "narrative", "question", "answer", "example"}
        if data.get("guided"):
            fields.add("steps")
            if data.get("sceneVersion"):
                if data.get("svg"):
                    fields.update(("study", "views"))
                if data["illustrate"]:
                    fields.add("imageCue")
        if data["illustrate"]:
            fields.add("scene")
        # A versioned study supplies its geometry through the operation or
        # per-step additions. Never import a second, unbound drawing with it.
        if data.get("svg") and not (data.get("sceneVersion") and "study" in raw):
            fields.add("drawing")
        if data["slide_count"] == "auto":
            fields.add("slide_count")
        slide = {key: raw[key] for key in fields if key in raw}
        slide["layout"] = data["layout"]
        example = slide.get("example")
        if example is None or isinstance(example, str) and not example.strip():
            slide.pop("example", None)
        # Icons are optional in the board schema. Use the same fallback as the
        # streaming preview, keeping the label and fact subject to validation.
        steps = slide.get("steps")
        if isinstance(steps, list):
            for step in steps:
                if isinstance(step, dict) and ("label" in step or "fact" in step):
                    if not isinstance(step.get("icon"), str) or step["icon"] not in ART:
                        step["icon"] = "-"
        cards = slide.get("items")
        if isinstance(cards, list):
            for i, card in enumerate(cards):
                if self.provider == "minimax" and isinstance(card, dict):
                    # Accept the board's named fields as well as the requested tuples.
                    keys = card.keys() - {"icon"}
                    if keys in ({"label", "detail"}, {"label", "fact"}):
                        card = [card["label"], card.get("detail", card.get("fact")), card.get("icon")]
                if isinstance(card, list) and len(card) in (2, 3):
                    icon = card[2] if len(card) == 3 else None
                    cards[i] = [*card[:2], icon if isinstance(icon, str) and icon in ART else "-"]
        return slide, "example" in slide

    @contextmanager
    def _open(self, upstream, *, discovery=False, tool_stream=False):
        name = PROVIDERS[self.provider].name
        if not self.key:
            raise ModelError(f"Add a {name} API key in Model settings.")
        phase = "waiting for response headers"
        try:
            timeout = MODEL_API["timeout_seconds"]
            if tool_stream:
                timeout = min(timeout / 2, MODEL_API["tool_idle_seconds"])
            with HTTP.open(upstream, timeout=min(8, timeout) if discovery else timeout) as response:
                phase = "reading the response stream"
                if self.activity and not discovery:
                    self.activity.record()
                yield response
        except HTTPError as exc:
            exc.close()
            if exc.code in (401, 403):
                if self.provider == "kimi":
                    raise ModelError("Kimi denied access. Check your Moonshot API key for api.moonshot.ai "
                                     "and its model permissions.") from None
                raise ModelError(f"{name} denied access. Check your key and model permissions.") from None
            if exc.code in (400, 404, 422):
                raise ModelError(f"{name} rejected the request. Check the model ID and API settings.") from None
            if exc.code == 429:
                raise ModelError(f"{name} rate or quota limit reached. Check your plan or try later.") from None
            raise ModelError(f"{name} returned HTTP {exc.code}. Please retry.") from None
        except (HTTPException, OSError) as exc:
            error = ModelError
            if tool_stream and isinstance(getattr(exc, "reason", exc),
                                          (TimeoutError, RemoteDisconnected, ConnectionResetError)):
                error = _TransientToolError
            raise error(f"Connection to {name} failed or timed out while {phase}. Please retry.") from None

    def complete(self, request):
        # Native fragments are buffered privately until a complete call is
        # available. Never repeat a yielded result or an HTTP rejection.
        clarification = None
        for attempt in range(2):
            emitted = False
            try:
                for token, meta in self._completion(request, 0 if clarification else attempt):
                    emitted = True
                    yield token, dict(meta, toolClarification=clarification) if clarification else meta
                return
            except _ToolEnvelopeError as exc:
                from ..lean import guards
                if not guards.clarify_envelope([exc.body], [exc.finish],
                                                ["output"] if emitted else [], ["retry"] if attempt or request.get("tool_shape_retry") else []):
                    raise
                # Preserve all turns, native tools, schemas and allowed operations.
                # Neither the discarded text nor any candidate arguments are sent.
                messages = request["messages"]
                instruction = ("The previous response included text outside the required tool call. "
                               "Read the source again. Use one listed native function for the entire "
                               "request, with all fields in its arguments. Do not write a message.")
                if messages[0]["role"] == "system":
                    instruction = messages[0]["content"] + "\n" + instruction
                    messages = messages[1:]
                request = dict(request, messages=[dict(role="system",content=instruction), *messages])
                clarification = exc.body
            except ToolCallShapeError:
                if clarification:
                    raise ModelError("The clarified response did not contain a single function call.") from None
                raise
            except _TransientToolError:
                if attempt or emitted:
                    raise

    def _completion(self, request, attempt):
        name = PROVIDERS[self.provider].name
        try:
            structured = self.provider in ("deepseek", "minimax") and request.get("json_object", False)
            visual_tools = self.provider == "deepseek" and request.get("visual_tools", False)
            verifier = request.get("verification_tool") if self.provider == "deepseek" else None
            upstream = self.request(request["messages"], json_object=structured, visual_tools=visual_tools,
                                    verification_tool=verifier, verification_component=request.get("verification_component"))
            sent = monotonic()
            with self._open(upstream, tool_stream=bool(visual_tools or verifier)) as response:
                started = False
                def elapsed():
                    return round((monotonic()-sent)*1000)
                timing = {"headers_ms": elapsed()}
                if attempt:
                    timing["transportRetries"] = attempt
                def first_delta():
                    if "delta_ms" not in timing:
                        timing["delta_ms"] = elapsed()
                for token in tokens(self.provider, response, visual_tools=visual_tools,
                                    verification_tool=verifier, on_delta=first_delta):
                    if not isinstance(token, str):
                        raise ValueError("Invalid text delta")
                    if structured and not started and not token.strip():
                        continue
                    if token:
                        started = True
                        if verifier:
                            yield token, dict(timing, strict_tool=verifier)
                        else:
                            yield token, dict(timing, native_tool=True) if visual_tools else {}
                if structured and not started:
                    raise ModelError(f"{name} returned empty JSON. Please retry.")
        except (ValueError, KeyError, TypeError, AttributeError, IndexError, RecursionError):
            raise ModelError(f"{name} returned an invalid stream. Check the model ID.") from None

    def image_request(self, prompt, image_model=None):
        if self.provider != "codex" or not self.key:
            raise ModelError("Add a Codex API key in Model settings to use ImageGen.")
        if image_model is not None and image_model not in IMAGE_MODELS:
            raise ValueError("Choose an available ImageGen model in Model settings.")
        tool = dict(type="image_generation", model=image_model or MODEL_API["image_model"],
                    size=f"{IMAGE_SIZE}x{IMAGE_SIZE}", quality="medium", output_format="png")
        return dict(model=self.model, input="Generate one image. " + prompt, store=False,
                    tools=[tool], tool_choice={"type": "image_generation"})

    def generate_image(self, body):
        if self.provider != "codex" or not self.key:
            raise ModelError("ImageGen requires a Codex API key.")
        upstream = Request(PROVIDERS["codex"].endpoint, json.dumps(body).encode(),
                           {"Content-Type": "application/json", "Authorization": "Bearer " + self.key})
        try:
            with self._open(upstream) as response:
                raw = response.read(MAX_IMAGE_RESPONSE + 1)
            if len(raw) > MAX_IMAGE_RESPONSE:
                raise ValueError()
            result = json.loads(raw)
            if result["status"] == "completed":
                for item in result["output"]:
                    if item["type"] == "image_generation_call" and item.get("status", "completed") == "completed":
                        return base64.b64decode(item["result"], validate=True)
            raise ModelError("ImageGen did not produce an illustration. Check the scene and model access.")
        except (ValueError, KeyError, TypeError, RecursionError):
            raise ModelError("ImageGen returned an invalid image response.") from None


def tokens(provider, response, *, visual_tools=False, verification_tool=None, on_delta=None):
    """Yield only final-answer text. A dropped stream must never become a saved reply."""
    use_tools = visual_tools or verification_tool
    finished = False
    call = None
    has_text = False
    tool_finish = None
    for line in response:
        if not line.startswith(b"data:"):
            continue
        data = line[5:].strip()
        if data == b"[DONE]":
            if provider in ("deepseek", "minimax") and not finished:
                raise ModelError(f"{PROVIDERS[provider].name} ended the stream before completing the response. Please retry.")
            if provider in ("kimi", "minimax", "deepseek"):
                if use_tools and has_text:
                    # Only a completed, terminated stream qualifies. Every fragment
                    # remains private until the call has passed the framing checks.
                    raise _ToolEnvelopeError("text" if call is None else "mixed", tool_finish)
                return
            break
        event = json.loads(data)
        kind = event.get("type")
        if event.get("error") or kind in ("error", "response.failed", "response.incomplete"):
            raise ModelError("The model API could not complete this request. Check the model and quota.")
        if provider == "codex":
            if kind == "response.completed":
                return
            if kind == "response.output_text.delta":
                yield event["delta"]
        elif provider == "claude":
            if kind == "message_stop":
                return
            delta = event.get("delta", {})
            if kind == "content_block_delta" and delta.get("type") == "text_delta":
                yield delta["text"]
            if kind == "message_delta" and delta.get("stop_reason") not in (None, "end_turn", "stop_sequence"):
                raise ModelError("Claude stopped before finishing the response.")
        elif provider == "gemini":
            if event.get("promptFeedback", {}).get("blockReason"):
                raise ModelError("Gemini declined this prompt.")
            for candidate in event.get("candidates", [])[:1]:
                if candidate.get("finishReason") not in (None, "STOP"):
                    raise ModelError("Gemini stopped before finishing the response.")
                for part in candidate.get("content", {}).get("parts", []):
                    if not part.get("thought") and "text" in part:
                        yield part["text"]
                finished |= candidate.get("finishReason") == "STOP"
        else:
            if use_tools and len(event.get("choices", [])) > 1:
                raise ModelError("Expected a single tool call.")
            for choice in event.get("choices", [])[:1]:
                delta = choice.get("delta", {})
                text = delta.get("content") or ""
                reason = choice.get("finish_reason")
                if use_tools:
                    parts = delta.get("tool_calls") or []
                    if finished:
                        raise ModelError("The model sent another choice after finishing the tool response.")
                    if len(parts) > 1:
                        raise ModelError("The model returned multiple tool calls.")
                    if reason not in (None, "tool_calls", "stop"):
                        raise _early_stop(reason)
                    has_text |= bool(text.strip())
                    if parts:
                        if on_delta:
                            on_delta()
                        if call is None:
                            from ..mcp_tools import planner_tools
                            allowed = (verification_tool,) if verification_tool else planner_tools(visual_tools)
                            call = VisualCall(allowed)
                        call.append(parts[0])
                    if reason == "stop":
                        if call is not None or not has_text:
                            raise ModelError("The required tool call was incomplete.")
                        finished, tool_finish = True, reason
                    if reason == "tool_calls":
                        if call is None:
                            raise ModelError("The required tool call was missing.")
                        raw = call.verification(verification_tool) if verification_tool else call.operation()
                        if has_text:
                            from ..engine.completeness import _strict_json
                            if not isinstance(call.id, str) or not call.id or not isinstance(_strict_json(raw), dict):
                                raise ModelError("The required tool call was malformed.")
                        else:
                            yield raw
                        finished, tool_finish = True, reason
                    continue
                if reason not in (None, "stop"):
                    raise _early_stop(reason)
                yield text
                finished |= reason == "stop"
    if not finished or use_tools and has_text:
        raise ModelError("The API stream was interrupted. Please retry.")


def _early_stop(reason):
    """Preserve a standard finish category without exposing provider text."""
    cause = {"length": "Output token limit reached.", "content_filter": "Content filtering.",
             "insufficient_system_resource": "Provider resources unavailable.",
             "tool_calls": "Unexpected tool call."}.get(reason) if isinstance(reason, str) else None
    return ModelError("The model stopped early. " + (cause or "Unexpected finish reason."))


class VisualCall:
    """Collect exactly one DeepSeek function's JSON arguments before dispatch."""

    def __init__(self, allowed=None):
        from ..mcp_tools import VISUAL_TOOLS
        self.allowed = VISUAL_TOOLS if allowed is None else allowed
        self.id = None
        self.name = None
        self.parts = []

    def append(self, delta):
        if delta.get("index") != 0 or delta.get("type", "function") != "function":
            raise ToolCallShapeError("Expected a single function call.")
        if delta.get("id"):
            if self.id is not None and delta["id"] != self.id:
                raise ToolCallShapeError("The model returned multiple tool calls.")
            self.id = delta["id"]
        function = delta.get("function", {})
        if function.get("name"):
            if function["name"] not in self.allowed or (self.name and self.name != function["name"]):
                raise ModelError("The model called an unlisted tool.")
            self.name = function["name"]
        fragment = function.get("arguments")
        if fragment is not None:
            if not isinstance(fragment, str):
                raise ModelError("Invalid tool arguments.")
            self.parts.append(fragment)

    def verification(self, expected):
        # Preserve raw arguments until the verifier rejects duplicate keys,
        # validates the shared MCP contract and compares the evidence.
        if (self.name != expected or not isinstance(self.id, str) or not self.id
                or not self.parts or sum(map(len, self.parts)) > 8192):
            raise ModelError("The independent verification call was incomplete.")
        return "".join(self.parts)

    def operation(self):
        from ..mcp_tools import OPERATION_TOOLS
        raw = "".join(self.parts)
        value = json.loads(raw)
        if (not self.name or not isinstance(value, dict) or set(value) != {"op", "title", "args"}
                or not isinstance(value["op"], str) or OPERATION_TOOLS.get(value["op"]) != self.name):
            raise ModelError("Invalid drawing tool call.")
        # The ordinary operation dispatcher validates and renders these arguments
        # locally before any independent relation check.
        return raw
