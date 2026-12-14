"""Server-side credentials and streaming text adapters for the built-in providers."""
from dataclasses import dataclass, field
from http.client import HTTPException
import json
import os
import threading
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .settings import MODEL_API, model_id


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
    "claude": Provider("Claude", "ANTHROPIC_API_KEY", "https://api.anthropic.com/v1/messages"),
    "codex": Provider("Codex", "OPENAI_API_KEY", "https://api.openai.com/v1/responses"),
    "gemini": Provider("Gemini", "GEMINI_API_KEY",
                       "https://generativelanguage.googleapis.com/v1beta/models/{}:streamGenerateContent?alt=sse",
                       "GOOGLE_API_KEY"),
}


class ModelError(RuntimeError):
    """Safe to display. Never include keys, provider response bodies or request data."""


class Credentials:
    """One optional in-memory override per provider for this single-user server."""
    def __init__(self):
        self.keys = {}
        self.lock = threading.Lock()

    def update(self, payload):
        if not isinstance(payload, dict) or set(payload) != {"provider", "key"}:
            raise ValueError("Expected a provider and key.")
        provider, key = payload["provider"], payload["key"]
        if not isinstance(provider, str) or provider not in PROVIDERS:
            raise ValueError("Unknown API provider.")
        with self.lock:
            if key is None:
                self.keys.pop(provider, None)
            elif isinstance(key, str) and valid_key(key):
                self.keys[provider] = key
            else:
                raise ValueError("Check the API key for spaces or invalid characters.")

    def lookup(self, provider):
        spec = PROVIDERS[provider]
        with self.lock:
            if provider in self.keys:
                return self.keys[provider], "session"
        for env in (spec.env, spec.alternate_env):
            if env and valid_key(os.getenv(env, "")):
                return os.environ[env], env
        return "", ""

    def catalog(self):
        return {p: {"name": spec.name, "env": spec.env, "key_source": self.lookup(p)[1],
                    "model": MODEL_API["models"][p]} for p, spec in PROVIDERS.items()}

    def select(self, provider, model=None):
        if provider == "local" and model is None:
            return None
        if provider not in PROVIDERS or (model is not None and not model_id(model)):
            raise ValueError("Invalid provider or model ID.")
        return RemoteModel(provider, model or MODEL_API["models"][provider], self.lookup(provider)[0])


def valid_key(value):
    return 0 < len(value) <= 4096 and value.isascii() and value.isprintable() and " " not in value


class NoRedirect(HTTPRedirectHandler):
    # An upstream redirect must never receive an API key or class material.
    def redirect_request(self, *args, **kwargs):
        return None


HTTP = build_opener(NoRedirect())


@dataclass(frozen=True)
class RemoteModel:
    provider: str
    model: str
    key: str = field(repr=False)

    @property
    def identity(self):
        return self.provider, self.model

    def request(self, messages):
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
                elif self.provider == "minimax":
                    body.update(reasoning_split=True, reasoning_effort="low")
                elif self.model.startswith("kimi-k3"):
                    body["reasoning_effort"] = "low"
        return Request(endpoint, json.dumps(body, ensure_ascii=False).encode(), headers)

    def complete(self, request):
        name = PROVIDERS[self.provider].name
        if not self.key:
            raise ModelError(f"Add a {name} API key in Model settings.")
        try:
            with HTTP.open(self.request(request["messages"]), timeout=MODEL_API["timeout_seconds"]) as response:
                for token in tokens(self.provider, response):
                    if token:
                        yield token, {}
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
        except (ValueError, KeyError, TypeError, AttributeError, IndexError, RecursionError):
            raise ModelError(f"{name} returned an invalid stream. Check the model ID.") from None


def tokens(provider, response):
    """Yield only final-answer text. A dropped stream must never become a saved reply."""
    finished = False
    for line in response:
        if not line.startswith(b"data:"):
            continue
        data = line[5:].strip()
        if data == b"[DONE]":
            if provider in ("kimi", "minimax", "deepseek"):
                return
            break
        event = json.loads(data)
        kind = event.get("type")
        if "error" in event or kind in ("error", "response.failed", "response.incomplete"):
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
