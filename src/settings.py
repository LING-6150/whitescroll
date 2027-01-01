"""Load one machine profile at process startup. All relative paths have stable bases."""
import json
import os
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
TMP = ROOT / "tmp"
CONFIG_FILE = ROOT / (os.getenv("WHITESCROLL_CONFIG") or "machine.json")
API_TOKENS_FILE = CONFIG_FILE.with_name("api-tokens.json")

# Older machine profiles predate remote text generation.
MODEL_CHOICES = {
    "kimi": ("kimi-k3.1-pro", "kimi-k3.1-pro-highspeed", "kimi-k3"),
    "minimax": ("MiniMax-M3.1-Flash", "MiniMax-M4", "MiniMax-M3"),
    "deepseek": ("deepseek-flash", "deepseek-v4-pro"),
    "claude": ("claude-sonnet-5-5", "claude-haiku-5-5", "claude-opus-5-5", "claude-fable-5-2"),
    "codex": ("gpt-6.2-sol", "gpt-6.1-terra", "gpt-6.2-astra", "gpt-6.3-astra"),
    "gemini": ("gemini-4-hydrogen", "gemini-4-neon", "gemini-4-carbon"),
}
DEFAULT_MODELS = {p: choices[0] for p, choices in MODEL_CHOICES.items()}
IMAGE_CHOICES = ("gpt-image-2.5-sunburst", "gpt-image-2.5-flare", "gpt-image-2")
KOKORO_DEFAULTS = {"threads": 4, "english_voice": 3, "chinese_voice": 47}


def model_id(value):
    return isinstance(value, str) and bool(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}", value))


def valid_key(value):
    return (isinstance(value, str) and 0 < len(value) <= 4096 and value.isascii()
            and value.isprintable() and " " not in value)


def integer(low, high=None):
    return lambda v: type(v) is int and v >= low and (high is None or v <= high)


def nonempty(v):
    return isinstance(v, str) and bool(v.strip()) and not any(c in v for c in '"\r\n\0')


positive = integer(1)
nonnegative = integer(0)
profile = {"cache_mib": nonnegative, "checkpoints": nonnegative}
adaptive = {**profile, "max_layers": nonnegative, "reserve_mib": nonnegative, "layer_mib": positive}
SCHEMA = {
    "paths": dict.fromkeys(("python", "browser_python", "lean", "llama_server", "qwen_q8", "krea_cli",
                            "cuda", "krea_root", "krea_diffusion", "krea_encoder", "krea_vae"), nonempty),
    "server": {"port": integer(1, 65535), "model_port": integer(1, 65535)},
    "kokoro": {"threads": positive, "english_voice": integer(0, 27), "chinese_voice": integer(45, 52)},
    "model_api": {
        "provider": lambda v: v in ("local", *DEFAULT_MODELS),
        "models": dict.fromkeys(DEFAULT_MODELS, model_id),
        "image_model": model_id,
        "tool_idle_seconds": integer(1, 3600),
        "deepseek_reasoning_effort": lambda v: v in ("low", "high", "max"),
        "deepseek_claim_effort": lambda v: v in ("low", "high", "max"),
        "timeout_seconds": integer(1, 3600), "max_output_tokens": integer(256, 65536),
        "deepseek_max_output_tokens": integer(256, 65536),
        "deepseek_lesson_max_output_tokens": integer(256, 65536),
    },
    "qwen": {
        "model": lambda v: nonempty(v) and (v in ("auto", "compact", "quality", "fast")
                                            or v.lower().endswith(".gguf")),
        "gpu_layers": lambda v: v == "adaptive" or nonnegative(v),
        "threads": positive, "context_tokens": integer(4096), "batch_size": positive,
        "micro_batch_size": positive, "fit_target_mib": nonnegative,
        "kv_type": lambda v: v in ("q8_0", "f16", "f32", "q4_0"),
        "compact": {**adaptive, "draft_tokens": nonnegative},
        "quality": adaptive, "fast": adaptive, "custom": profile,
    },
    "krea2": {
        "enabled": lambda v: type(v) is bool,
        "size": lambda v: positive(v) and v % 32 == 0,
        "tile_size": lambda v: positive(v) and v % 32 == 0,
        "steps": positive, "threads": positive, "max_vram_mib": positive,
        "reserve_vram_mib": nonnegative, "min_budget_mib": positive,
        "gpu_encoder_threshold_mib": nonnegative, "min_ram_mib": positive,
        "stop_vram_mib": nonnegative, "stop_ram_mib": nonnegative, "timeout_seconds": positive,
    },
    "ssd_kv": {"enabled": lambda v: type(v) is bool, "min_free_mib": nonnegative},
    "conversion": {"threads": positive, "buffer_mib": positive},
}


def validate_fields(data, schema, prefix=""):
    if not isinstance(data, dict):
        raise ValueError(f"Expected an object at {prefix.rstrip('.') or 'root'}")
    for key in data.keys() - schema.keys():
        raise ValueError(f"Unknown setting {prefix}{key}")
    for key, rule in schema.items():
        name = prefix + key
        if key not in data:
            raise ValueError(f"Missing setting {name}")
        if isinstance(rule, dict):
            validate_fields(data[key], rule, name + ".")
        elif not rule(data[key]):
            raise ValueError(f"Invalid setting {name} = {data[key]!r}")


def load(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if isinstance(data, dict):
        paths = data.get("paths")
        if isinstance(paths, dict):
            paths.setdefault("lean", "auto")
            if "WHITESCROLL_LEAN" in os.environ:
                paths["lean"] = os.environ["WHITESCROLL_LEAN"]
        data.setdefault("kokoro", KOKORO_DEFAULTS.copy())
        api = data.setdefault("model_api", {})
        if isinstance(api, dict):
            api.setdefault("provider", "local")
            api.setdefault("image_model", IMAGE_CHOICES[0])
            api.setdefault("timeout_seconds", 240)
            api.setdefault("tool_idle_seconds", 30)
            api.setdefault("max_output_tokens", 8192)
            api.setdefault("deepseek_max_output_tokens", api["max_output_tokens"])
            # Preserve the fixed cap of existing profiles until a lesson ceiling is specified.
            api.setdefault("deepseek_lesson_max_output_tokens", api["deepseek_max_output_tokens"])
            api.setdefault("deepseek_reasoning_effort", "high")
            api.setdefault("deepseek_claim_effort", api["deepseek_reasoning_effort"])
            models = api.setdefault("models", {})
            if isinstance(models, dict):
                api["models"] = {**DEFAULT_MODELS, **models}
            if os.getenv("WHITESCROLL_PROVIDER"):
                api["provider"] = os.environ["WHITESCROLL_PROVIDER"]
    validate_fields(data, SCHEMA)
    ports = data["server"]
    for key in ports:
        name = "WHITESCROLL_" + key.upper()
        if os.getenv(name):
            try:
                ports[key] = int(os.environ[name])
            except ValueError:
                raise ValueError(f"Invalid port in {name}") from None
            if not 1 <= ports[key] <= 65535:
                raise ValueError(f"Invalid port in {name}")
    if ports["port"] == ports["model_port"]:
        raise ValueError("server.port and server.model_port must differ")
    qwen, image = data["qwen"], data["krea2"]
    if qwen["micro_batch_size"] > qwen["batch_size"]:
        raise ValueError("qwen.micro_batch_size exceeds qwen.batch_size")
    if image["min_budget_mib"] > image["max_vram_mib"]:
        raise ValueError("krea2.min_budget_mib exceeds krea2.max_vram_mib")
    if image["stop_ram_mib"] > image["min_ram_mib"]:
        raise ValueError("krea2.stop_ram_mib exceeds krea2.min_ram_mib")
    return data


try:
    CONFIG = load(CONFIG_FILE)
except (OSError, ValueError) as exc:
    raise SystemExit(f"Check {CONFIG_FILE}: {exc}") from None

QWEN = CONFIG["qwen"]
MODEL_API = CONFIG["model_api"]
IMAGE_MODELS = tuple(dict.fromkeys((MODEL_API["image_model"], *IMAGE_CHOICES)))
KREA = CONFIG["krea2"]
KOKORO = CONFIG["kokoro"]
SSD = CONFIG["ssd_kv"]


def output_token_limit(provider, *, lesson_index=None, truncations=0):
    """Increase only the stage that exhausted its allowance on this lesson request."""
    if provider != "deepseek":
        return MODEL_API["max_output_tokens"]
    base = MODEL_API["deepseek_max_output_tokens"]
    if lesson_index is None:
        return base
    if not nonnegative(lesson_index):
        raise ValueError("Invalid lesson page index.")
    if not nonnegative(truncations):
        raise ValueError("Invalid lesson truncation count.")
    return min(base * (truncations + 1), MODEL_API["deepseek_lesson_max_output_tokens"])


def runtime_path(name, override=None, base=ROOT):
    value = os.getenv("WHITESCROLL_" + override) if override else None
    return base / (value or CONFIG["paths"][name])


# A configured executable must work. Only auto discovery can choose the
# portable kernels when there is no installed toolchain.
lean_setting = CONFIG["paths"]["lean"]
if lean_setting == "auto":
    LEAN = shutil.which("lean")
elif lean_setting == "generated":
    LEAN = None
else:
    LEAN = str(runtime_path("lean"))


KREA_ROOT = runtime_path("krea_root", "KREA_ROOT")
ENCODER = runtime_path("krea_encoder", base=KREA_ROOT)
