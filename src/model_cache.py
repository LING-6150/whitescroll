"""Prepare one compact local checkpoint without changing the original GGUF."""
import os
import shutil
import subprocess
import uuid

from .planner import MODELS, TMP
from .settings import CONFIG, ENCODER, runtime_path

EXE = runtime_path("llama_server", "LLAMA")
FAST_MODEL = ENCODER
LARGE_MODEL = runtime_path("qwen_q8")
COMPACT_MODEL = MODELS / "Qwen3.8-27B-Q4_K_M.gguf"


def compact_ready(path):
    try:
        with path.open("rb") as source:
            return source.read(4) == b"GGUF" and 15 * 1024**3 < path.stat().st_size < 17 * 1024**3
    except OSError:
        return False


def prepare():
    if COMPACT_MODEL.exists():
        if not compact_ready(COMPACT_MODEL):
            raise ValueError(f"Check existing file before replacing it: {COMPACT_MODEL}")
        print(f"Already present: {COMPACT_MODEL}")
        return
    quantizer = EXE.with_name("llama-quantize.exe")
    for path in (quantizer, LARGE_MODEL):
        if not path.is_file():
            raise FileNotFoundError(path)
    TMP.mkdir(parents=True, exist_ok=True)
    MODELS.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(TMP).free < 18 * 1024**3:
        raise RuntimeError("Allow 18 GiB free for the local 27B Q4 conversion.")
    partial = TMP / f"quantize-{uuid.uuid4().hex}.gguf"
    log = TMP / "quantize.log"
    try:
        print(f"Converting {LARGE_MODEL.name}. Progress in {log}", flush=True)
        with log.open("wb") as output:
            conversion = CONFIG["conversion"]
            subprocess.run([str(quantizer), "--allow-requantize", "--max-buffer-size",
                            str(conversion["buffer_mib"]), str(LARGE_MODEL), str(partial),
                            "Q4_K_M", str(conversion["threads"])],
                           stdout=output, stderr=subprocess.STDOUT, cwd=TMP, check=True,
                           env=dict(os.environ, TMP=str(TMP), TEMP=str(TMP), TMPDIR=str(TMP)),
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if not compact_ready(partial):
            raise ValueError(f"Unexpected conversion output. Check {log}")
        partial.rename(COMPACT_MODEL)
        print(f"Prepared {COMPACT_MODEL}")
    finally:
        partial.unlink(missing_ok=True)


if __name__ == "__main__":
    prepare()
