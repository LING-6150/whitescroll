"""Offline Kokoro narration for the classroom player."""
from array import array
import hashlib
from importlib.util import find_spec
from io import BytesIO
from pathlib import Path
import re
import shutil
import sys
import tarfile
from tempfile import TemporaryDirectory
import threading
from urllib.request import urlopen
import wave

from .planner import MODELS, TMP, clean
from .settings import KOKORO

MODEL = MODELS / "kokoro-multi-lang-v1_0"
URL = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/{MODEL.name}.tar.bz2"
SHA256 = "60703707bc05ccd48d60e1eb723f38b07d6e474795a0b6a588d7220400e0f7a4"
ENGLISH = "lexicon-us-en.txt" if KOKORO["english_voice"] < 20 else "lexicon-gb-en.txt"
FILES = ("model.onnx", "voices.bin", "tokens.txt", ENGLISH, "lexicon-zh.txt", "espeak-ng-data/phondata")
SETUP = "Run run.cmd kokoro and restart Whitescroll to enable local narration."


class SpeechError(RuntimeError):
    """A setup or playback error safe to show on the board."""


def installed():
    return find_spec("sherpa_onnx") is not None and all((MODEL / f).is_file() for f in FILES)


def prepare():
    """Verify the release before unpacking it. Only publish a complete installation."""
    import sherpa_onnx  # Check the native runtime before downloading weights.

    if not MODEL.exists():
        TMP.mkdir(exist_ok=True)
        MODELS.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=TMP) as work:
            archive = Path(work) / "kokoro.tar.bz2"
            print(f"Downloading {MODEL.name} (350 MB)...", flush=True)
            with urlopen(URL, timeout=120) as response, archive.open("wb") as output:
                shutil.copyfileobj(response, output)
            with archive.open("rb") as source:
                if hashlib.file_digest(source, "sha256").hexdigest() != SHA256:
                    raise ValueError("The Kokoro download failed verification.")
            with tarfile.open(archive) as bundle:
                bundle.extractall(work, filter="data")
            (archive.parent / MODEL.name).rename(MODEL)
    if not installed():
        raise ValueError(f"Check the incomplete Kokoro installation in {MODEL}.")
    print(f"Kokoro ready in {MODEL} (sherpa-onnx {sherpa_onnx.__version__}).")


def _load():
    if not installed():
        raise SpeechError(SETUP)
    try:
        import sherpa_onnx as onnx
    except ImportError:
        raise SpeechError(SETUP) from None
    model = onnx.OfflineTtsKokoroModelConfig(
        model=str(MODEL / "model.onnx"), voices=str(MODEL / "voices.bin"),
        tokens=str(MODEL / "tokens.txt"), data_dir=str(MODEL / "espeak-ng-data"),
        lexicon=f"{MODEL / ENGLISH},{MODEL / 'lexicon-zh.txt'}")
    config = onnx.OfflineTtsConfig(model=onnx.OfflineTtsModelConfig(
        kokoro=model, num_threads=KOKORO["threads"], provider="cpu"))
    if not config.validate():
        raise SpeechError(SETUP)
    return onnx.OfflineTts(config)


def _parts(text, lang):
    # A saved sentence can exceed Kokoro's 510 phonemes, especially in Mandarin.
    limit = 72 if lang == "zh" else 200
    while len(text) > limit:
        cut = max((m.end() for m in re.finditer(r"[\s,;:，。！？；、]", text[:limit])), default=limit)
        yield text[:cut].strip()
        text = text[cut:].lstrip()
    if text:
        yield text


_lock = threading.Lock()
_engine = None


def synthesize(payload):
    """Serialize access to one lazy CPU session. Keep text and audio off disk."""
    global _engine
    if (not isinstance(payload, dict) or payload.keys() != {"text", "lang"}
            or payload["lang"] not in ("en", "zh")):
        raise ValueError("Expected text and a Kokoro language (en or zh).")
    text = clean(payload["text"], 600)
    if "\0" in text:
        raise ValueError("Invalid narration text.")
    lang = payload["lang"]
    speaker = KOKORO["chinese_voice" if lang == "zh" else "english_voice"]
    output = BytesIO()
    with _lock:
        if _engine is None:
            _engine = _load()
        with wave.open(output, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(_engine.sample_rate)
            for part in _parts(text, lang):
                audio = _engine.generate(part, sid=speaker)
                pcm = array("h", (round(max(-1, min(1, x)) * 32767) for x in audio.samples))
                if not pcm:
                    raise SpeechError("Kokoro could not read this passage.")
                if sys.byteorder != "little":
                    pcm.byteswap()
                wav.writeframesraw(pcm)
    return output.getvalue()


if __name__ == "__main__":
    try:
        prepare()
    except (ImportError, OSError, ValueError, tarfile.TarError) as exc:
        raise SystemExit(f"Kokoro setup failed. {exc}") from None
