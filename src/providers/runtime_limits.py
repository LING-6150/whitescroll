"""Memory decisions for one managed Qwen worker and one concurrent Krea2 job."""
import ctypes
from dataclasses import dataclass
import os
import subprocess

from ..model_cache import COMPACT_MODEL, LARGE_MODEL, FAST_MODEL
from ..settings import KREA, QWEN

HIDDEN = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def free_vram():
    """Available dedicated memory on the same first device used by both CLIs."""
    try:
        raw = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
            stderr=subprocess.DEVNULL, creationflags=HIDDEN, timeout=4)
        return max(0, int(raw.splitlines()[0]))
    except (IndexError, ValueError, OSError, subprocess.SubprocessError):
        return None


def free_ram():
    if os.name != "nt":
        return None

    class Memory(ctypes.Structure):
        _fields_ = [("length", ctypes.c_uint32), ("load", ctypes.c_uint32),
                    ("physical", ctypes.c_uint64), ("available", ctypes.c_uint64),
                    ("rest", ctypes.c_uint64 * 5)]

    info = Memory()
    info.length = ctypes.sizeof(info)
    if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(info)):
        return info.available // (1024 * 1024)
    return None


@dataclass(frozen=True)
class TextRoute:
    layers: str
    cache_mib: int
    checkpoints: int
    threads: int
    draft_tokens: int = 0


def text_route(model, free, override=None):
    """Reserve VRAM for CUDA work buffers, the compositor and image generation."""
    name = {COMPACT_MODEL.name: "compact", LARGE_MODEL.name: "quality",
            FAST_MODEL.name: "fast"}.get(model.name, "custom")
    profile = QWEN[name]
    layers = override or QWEN["gpu_layers"]
    if layers == "adaptive":
        if name == "custom":
            layers = "auto"
        else:
            fit = ((free or 0) - profile["reserve_mib"]) // profile["layer_mib"]
            layers = max(0, min(profile["max_layers"], fit))
    draft = profile["draft_tokens"] if model == COMPACT_MODEL else 0
    return TextRoute(str(layers), profile["cache_mib"], profile["checkpoints"], QWEN["threads"], draft)


@dataclass(frozen=True)
class ImageRoute:
    budget_mib: int
    backend: str
    threads: int
    tile_decoder: bool


def image_route(free, available):
    # Disk-backed weights can be evicted. Leave room for the encoder's live
    # tensors, the OS, and changes in desktop usage during denoising.
    if available is not None and available < KREA["min_ram_mib"]:
        raise RuntimeError(f"Krea2 needs at least {KREA['min_ram_mib']} MiB of free system memory.")
    if free is None:
        raise RuntimeError("Cannot read available GPU memory for Krea2.")
    budget = min(KREA["max_vram_mib"], (free - KREA["reserve_vram_mib"]) // 128 * 128)
    if budget < KREA["min_budget_mib"]:
        raise RuntimeError("Krea2 needs more free GPU memory. Close another GPU task and retry.")
    # A low diffusion limit alone does not constrain the 4B text encoder.
    encoder = "cuda0" if free >= KREA["gpu_encoder_threshold_mib"] else "cpu"
    # The VAE runs after diffusion releases its buffers. Small spatial tiles
    # let this stage stay on the GPU even when the full text encoder cannot.
    return ImageRoute(budget, f"te={encoder},vae=cuda0,diffusion=cuda0",
                      KREA["threads"], encoder == "cpu")

