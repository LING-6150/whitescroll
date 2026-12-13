"""Load one machine profile at process startup. All relative paths have stable bases."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG_FILE = ROOT / (os.getenv("WHITESCROLL_CONFIG") or "machine.json")


def integer(low, high=None):
    return lambda v: type(v) is int and v >= low and (high is None or v <= high)


def nonempty(v):
    return isinstance(v, str) and bool(v.strip()) and not any(c in v for c in '"\r\n\0')


positive = integer(1)
nonnegative = integer(0)
profile = {"cache_mib": nonnegative, "checkpoints": nonnegative}
adaptive = {**profile, "max_layers": nonnegative, "reserve_mib": nonnegative, "layer_mib": positive}
SCHEMA = {
    "paths": dict.fromkeys(("python", "browser_python", "llama_server", "qwen_q8", "krea_cli",
                            "cuda", "krea_root", "krea_diffusion", "krea_encoder", "krea_vae"), nonempty),
    "server": {"port": integer(1, 65535), "model_port": integer(1, 65535)},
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
KREA = CONFIG["krea2"]
SSD = CONFIG["ssd_kv"]


def runtime_path(name, override=None, base=ROOT):
    value = os.getenv("WHITESCROLL_" + override) if override else None
    return base / (value or CONFIG["paths"][name])


KREA_ROOT = runtime_path("krea_root", "KREA_ROOT")
ENCODER = runtime_path("krea_encoder", base=KREA_ROOT)
