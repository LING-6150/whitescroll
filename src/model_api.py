"""Server-side credentials, streaming text adapters and the OpenAI image tool."""
import base64
from contextlib import contextmanager
from dataclasses import dataclass, field
from http.client import HTTPException
import json
import os
import threading
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .api_tokens import TokenStore
from .model_usage import Activity
from .planner import ART
from .settings import API_TOKENS_FILE, MODEL_API, MODEL_CHOICES, model_id, valid_key


@dataclass(frozen=True)
class Provider:
    name: str
    env: str
    endpoint: str
    alternate_env: str = ""


PROVIDERS = {
    "kimi": Provider("Kimi", "MOONSHOT_API_KEY", "https://api.moonshot.ai/v1/chat/completions", "KIMI_API_KEY"),
    "minimax": Provider("MiniMax", "MINIMAX_API_KEY", "https://api.minimax.io/v1/chat/completions"),
    "deepseek": Provider("DeepSeek", "DEEPSEEK_API_KEY", "https://api.deepseek.com/chat/completions"),
    "claude": Provider("Claude", "ANTHROPIC_API_KEY", "https://api.anthropic.com/v1/messages", "CLAUDE_API_KEY"),
    "codex": Provider("Codex", "OPENAI_API_KEY", "https://api.openai.com/v1/responses", "CODEX_API_KEY"),
    "gemini": Provider("Gemini", "GEMINI_API_KEY",
                       "https://generativelanguage.googleapis.com/v1beta/models/{}:streamGenerateContent?alt=sse",
                       "GOOGLE_API_KEY"),
}


class ModelError(RuntimeError):
    """Safe to display. Never include keys, provider response bodies or request data."""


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
                    "model": MODEL_API["models"][p], "choices": MODEL_CHOICES[p]}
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


@dataclass(frozen=True)
class RemoteModel:
    provider: str
    model: str
    key: str = field(repr=False)
    activity: Activity | None = field(default=None, repr=False, compare=False)

    @property
    def identity(self):
        return self.provider, self.model

    def request(self, messages, *, json_object=False):
        spec = PROVIDERS[self.provider]
        endpoint = spec.endpoint.format(self.model)
        limit = MODEL_API["max_output_tokens"]
        system, turns = messages[0]["content"], messages[1:]
        headers = {"Content-Type": "application/json", "Accept": "text/event-stream"}
        if self.provider == "claude":
            headers.update({"x-api-key": self.key, "anthropic-version": "2023-06-01"})
            body = dict(model=self.model, system=system, messages=turns, max_tokens=limit, stream=True)
        elif self.provider == "gemini":
            headers["x-goog-api-key"] = self.key
            contents = [{"role": "model" if t["role"] == "assistant" else "user",
                         "parts": [{"text": t["content"]}]} for t in turns]
            body = dict(systemInstruction={"parts": [{"text": system}]}, contents=contents,
                        generationConfig={"maxOutputTokens": limit})
        else:
            headers["Authorization"] = "Bearer " + self.key
            if self.provider == "codex":
                body = dict(model=self.model, instructions=system, input=turns, stream=True, store=False,
                            max_output_tokens=limit, reasoning={"effort": "low"})
            else:
                body = dict(model=self.model, messages=messages, max_tokens=limit, stream=True)
                if self.provider == "deepseek":
                    body["thinking"] = {"type": "disabled"}
                    if json_object:
                        body["response_format"] = {"type": "json_object"}
                elif self.provider == "minimax":
                    body.update(reasoning_split=True, reasoning_effort="low")
                elif self.model.startswith("kimi-k3"):
                    body["reasoning_effort"] = "low"
                    if len(turns) > 1:
                        # K3 expects complete prior assistant turns, including reasoning.
                        # Saved classes only retain answers, possibly from another model.
                        history = json.dumps(turns[:-1], ensure_ascii=False)
                        prompt = "Prior exchanges for reference:\n" + history + "\n\n" + turns[-1]["content"]
                        body["messages"] = [messages[0], {"role": "user", "content": prompt}]
        return Request(endpoint, json.dumps(body, ensure_ascii=False).encode(), headers)

    def slide_fields(self, raw, data):
        """Return slide fields and whether the worked example must be validated."""
        if self.provider != "deepseek":
            return raw, True
        # The app assigns the layout, saved heading and class length. Never forward
        # echoed prompt metadata or arbitrary model fields into a saved page.
        fields = {"items", "notes", "narrative", "question", "answer", "example"}
        if data["illustrate"]:
            fields.add("scene")
        if data["slide_count"] == "auto":
            fields.add("slide_count")
        slide = {key: raw[key] for key in fields if key in raw}
        slide["layout"] = data["layout"]
        example = slide.get("example")
        if example is None or isinstance(example, str) and not example.strip():
            slide.pop("example", None)
        # Icons are optional in the board schema. Use the same fallback as the
        # streaming preview, keeping the label and fact subject to validation.
        cards = slide.get("items")
        if isinstance(cards, list):
            for i, card in enumerate(cards):
                if isinstance(card, list) and len(card) in (2, 3):
                    icon = card[2] if len(card) == 3 else None
                    cards[i] = [*card[:2], icon if isinstance(icon, str) and icon in ART else "-"]
        return slide, "example" in slide

    @contextmanager
    def _open(self, upstream):
        name = PROVIDERS[self.provider].name
        if not self.key:
            raise ModelError(f"Add a {name} API key in Model settings.")
        try:
            with HTTP.open(upstream, timeout=MODEL_API["timeout_seconds"]) as response:
                if self.activity:
                    self.activity.record()
                yield response
        except HTTPError as exc:
            exc.close()
            if exc.code in (401, 403):
                raise ModelError(f"{name} denied access. Check your key and model permissions.") from None
            if exc.code in (400, 404, 422):
                raise ModelError(f"{name} rejected the request. Check the model ID and API settings.") from None
            if exc.code == 429:
                raise ModelError(f"{name} rate or quota limit reached. Check your plan or try later.") from None
            raise ModelError(f"{name} returned HTTP {exc.code}. Please retry.") from None
        except (HTTPException, OSError):
            raise ModelError(f"Connection to {name} failed or timed out. Please retry.") from None

    def complete(self, request):
        name = PROVIDERS[self.provider].name
        try:
            structured = self.provider == "deepseek" and request.get("json_object", False)
            upstream = self.request(request["messages"], json_object=structured)
            with self._open(upstream) as response:
                started = False
                for token in tokens(self.provider, response):
                    if not isinstance(token, str):
                        raise ValueError("Invalid text delta")
                    if structured and not started and not token.strip():
                        continue
                    if token:
                        started = True
                        yield token, {}
                if structured and not started:
                    raise ModelError("DeepSeek returned empty JSON. Please retry the slide.")
        except (ValueError, KeyError, TypeError, AttributeError, IndexError, RecursionError):
            raise ModelError(f"{name} returned an invalid stream. Check the model ID.") from None

    def image_request(self, prompt):
        if self.provider != "codex" or not self.key:
            raise ModelError("Add a Codex API key in Model settings to use ImageGen.")
        tool = dict(type="image_generation", model=MODEL_API["image_model"],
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


def tokens(provider, response):
    """Yield only final-answer text. A dropped stream must never become a saved reply."""
    finished = False
    for line in response:
        if not line.startswith(b"data:"):
            continue
        data = line[5:].strip()
        if data == b"[DONE]":
            if provider == "deepseek" and not finished:
                raise ModelError("DeepSeek ended the stream before completing the response. Please retry.")
            if provider in ("kimi", "minimax", "deepseek"):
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
            for choice in event.get("choices", [])[:1]:
                if choice.get("finish_reason") not in (None, "stop"):
                    raise ModelError("The model stopped early. Check the request and output token limit.")
                yield choice.get("delta", {}).get("content") or ""
                finished |= choice.get("finish_reason") == "stop"
    if not finished:
        raise ModelError("The API stream was interrupted. Please retry.")
