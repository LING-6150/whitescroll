"""Loopback development server and optional managed llama.cpp process."""
import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import secrets
import select
import socket
import subprocess
import sys
import threading
import time
from urllib.parse import urlsplit
from urllib.request import Request

from .web_assets import STATIC, read_asset
from .lean import runtime as lean_runtime
from .lean.worker import LeanError
from .planner import (ROOT, TMP, KV, RESOURCES, PORT, URL, MODEL_URL, LOCAL, LAYOUTS, ART, ALIAS, Planner,
                      Busy, LocalGeneration, normalize, encode, model_request, validate)
from .lessons.classroom import (Classroom, PlotError, SlideError, local_chat, normalize_request,
                        slide_instructions, tutor_instructions)
from .providers.ssd_kv import PrefixBank, ERRORS
from .model_cache import EXE, FAST_MODEL, LARGE_MODEL, COMPACT_MODEL, compact_ready
from .providers.runtime_limits import free_vram, text_route
from .settings import (API_TOKENS_FILE, CONFIG_FILE, IMAGE_MODELS, KREA, QWEN, SSD,
                       MODEL_API, MODEL_CHOICES, output_token_limit)
from .providers.api_tokens import TokenError, encrypt_legacy, prompt_password
from .providers.model_api import Credentials, ModelError, PROVIDERS
from .providers.model_usage import CodexUsage
from .providers.coding_plans import CodexPlan, Plans
from .drawing import board, graphics
from .providers import illustrations
from . import kokoro, lesson_diagnostics as diagnostics, mcp_tools

TOKEN = TMP / f"stop-{PORT}.key"
MODEL = None
model = None
ROUTE = None
DEFAULT_PROVIDER = MODEL_API["provider"]
CREDENTIALS = Credentials()
CODEX_USAGE = CodexUsage()
PLANS = Plans()
BOARD = board.BoardChannel()
PLANNER = Planner(secrets.token_hex(24))
CLASSROOM = Classroom(PLANNER)
RENDERER = illustrations.Renderer()
STOP_KEY = secrets.token_hex(24)
WARMING = threading.Event()
KV_OPTIONS = ["--ctx-size", str(QWEN["context_tokens"]), "--parallel", "1", "--flash-attn", "on",
              "--cache-type-k", QWEN["kv_type"], "--cache-type-v", QWEN["kv_type"]]
PREFIX_STATE = "disabled"


def select_model(fast=False, quality=False):
    if fast:
        return FAST_MODEL
    if quality:
        return LARGE_MODEL
    if os.getenv("WHITESCROLL_MODEL"):
        return Path(os.environ["WHITESCROLL_MODEL"])
    choice = QWEN["model"]
    if choice != "auto":
        return {"fast": FAST_MODEL, "quality": LARGE_MODEL, "compact": COMPACT_MODEL}.get(choice, ROOT / choice)
    return COMPACT_MODEL if compact_ready(COMPACT_MODEL) else LARGE_MODEL


def selected_route(free):
    return text_route(MODEL, free, os.getenv("WHITESCROLL_GPU_LAYERS"))


def check_settings(no_model, use_ssd, *, check_images=True):
    """Show effective settings and check active runtime files without loading weights."""
    files = [] if no_model else [EXE, MODEL]
    local_images = check_images and KREA["enabled"]
    if local_images:
        files.extend(illustrations.FILES)
    missing = [str(path) for path in files if not path.is_file()]
    if local_images and not illustrations.CUDA.is_dir():
        missing.append(str(illustrations.CUDA))
    free = None if no_model else free_vram()
    report = {"config": str(CONFIG_FILE), "lean": lean_runtime.check(), "python": sys.executable, "board": URL,
              "provider": DEFAULT_PROVIDER, "token_state": CREDENTIALS.token_state,
              "imagegen": {"model": MODEL_API["image_model"],
                           "key_configured": bool(CREDENTIALS.lookup("codex")[0])},
              "key_sources": {p: spec["key_source"] for p, spec in CREDENTIALS.catalog().items()
                              if spec["key_source"]},
              "llama": None if no_model else MODEL_URL, "model": None if no_model else str(MODEL),
              "free_vram_mib": free, "estimated_route": None if no_model else vars(selected_route(free)),
              "qwen": None if no_model else {k: v for k, v in QWEN.items()
                                             if k not in ("model", "gpu_layers") and not isinstance(v, dict)},
              "ssd_kv": use_ssd, "krea2": KREA if local_images else False,
              "kokoro": kokoro.installed(), "missing": missing}
    remote = CREDENTIALS.select(DEFAULT_PROVIDER)
    if remote:
        report.update(model=remote.model, key_env=PROVIDERS[remote.provider].env,
                      key_configured=bool(remote.key))
    print(json.dumps(report, indent=2))
    if missing:
        raise SystemExit("Check the missing paths listed above.")
    if remote and not remote.key:
        raise SystemExit(f"Use --unlock for saved keys, set {report['key_env']} "
                         "or enter an API key in Model settings after starting.")


def start_model(use_ssd=True):
    if not EXE.is_file() or not MODEL.is_file():
        raise FileNotFoundError(f"Check the model and llama.cpp paths in {CONFIG_FILE}: {EXE}, {MODEL}")
    port = urlsplit(MODEL_URL).port
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", port))
    global ROUTE
    ROUTE = selected_route(free_vram())
    print(f"Loading {MODEL.name} with {ROUTE.layers} GPU layers, "
          f"{ROUTE.cache_mib} MiB prompt cache and {ROUTE.checkpoints} checkpoints", flush=True)
    args = [str(EXE), "--model", str(MODEL), "--alias", ALIAS, "--host", "127.0.0.1",
            "--port", str(port), "--api-key", PLANNER.key, "--offline", "--no-webui",
            "--reasoning", "off", *KV_OPTIONS,
            "--n-gpu-layers", ROUTE.layers, "--fit-target", str(QWEN["fit_target_mib"]),
            "--batch-size", str(QWEN["batch_size"]), "--ubatch-size", str(QWEN["micro_batch_size"]),
            "--cache-prompt",
            "--cache-ram", str(ROUTE.cache_mib), "--ctx-checkpoints", str(ROUTE.checkpoints),
            "--threads", str(ROUTE.threads)]
    if use_ssd:
        KV.mkdir(parents=True, exist_ok=True)
        args.extend(["--slots", "--slot-save-path", KV.as_posix() + "/"])
    # The local 27B GGUF includes a prediction head. Use it in the same
    # process without loading a second language model or allocating draft layers on CUDA.
    if ROUTE.draft_tokens:
        args.extend(["--spec-type", "draft-mtp", "--spec-draft-n-max", str(ROUTE.draft_tokens),
                     "--spec-draft-ngl", "0"])
    with (TMP / "llama.log").open("wb") as log:
        return subprocess.Popen(args, stdout=log, stderr=log, stdin=subprocess.DEVNULL,
                                env=dict(os.environ, TEMP=str(TMP), TMP=str(TMP), TMPDIR=str(TMP)),
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def model_api(path, body=None, timeout=180):
    req = Request(MODEL_URL + path, encode(body) if body is not None else None,
                  {"Content-Type": "application/json", "Authorization": "Bearer " + PLANNER.key})
    with LOCAL.open(req, timeout=timeout) as res:
        return json.load(res)


def status():
    if model is None:
        return "off"
    if model.poll() is not None:
        return "failed"
    if WARMING.is_set():
        return "loading"
    try:
        if model_api("/health", timeout=1).get("status") == "ok":
            return "ready"
    except OSError:
        pass
    return "loading"


def prefix_id(request):
    # The Windows server executable loads most of llama.cpp from adjacent DLLs.
    files = []
    for path in (MODEL, EXE, *sorted(EXE.parent.glob("llama*.dll"))):
        stat = path.stat()
        files.append([str(path.resolve()), stat.st_size, stat.st_mtime_ns])
    options = KV_OPTIONS
    if ROUTE and ROUTE.draft_tokens:
        options = [*options, "draft-mtp", ROUTE.draft_tokens, ROUTE.checkpoints]
    return hashlib.sha256(encode([files, options, request])).hexdigest()


def warmup_request(name):
    # No live request fields or saved class data can enter the SSD write path.
    request = model_request({"layout": "auto", "context": "", "prompt": ""})
    request.update(stream=False, max_tokens=1)
    if name in ("slides", "chat"):
        request.pop("grammar")
        system = slide_instructions if name == "slides" else tutor_instructions
        request["messages"][0]["content"] = system(CLASSROOM.detailed)
        blank = encode({"topic": "", "context": "", "prompt": ""}).decode()
        request["messages"][1]["content"] = ("Class material\n" if name == "chat" else "") + blank
    return request


def prepare_prefix():
    """Populate only missing static snapshots. Leave Draw hot for the first request."""
    stem = {LARGE_MODEL.name: "prefix-27b", COMPACT_MODEL.name: "prefix-27b-q4"}.get(MODEL.name, "prefix")
    bank = PrefixBank(KV, stem, model_api, prefix_id)
    if MODEL == COMPACT_MODEL:
        for name in ("slides", "chat"):
            try:
                outcome = bank.prepare(name, warmup_request(name), load=False)
                print(f"SSD KV {name}: {outcome}", flush=True)
            except ERRORS as exc:
                print(f"Optional SSD KV {name} unavailable: {exc}", flush=True)
    try:
        return bank.prepare("draw", warmup_request("draw"))
    finally:
        bank.sealed = True
        if MODEL == COMPACT_MODEL:
            PLANNER.prefixes = bank


def warm_prefix():
    global PREFIX_STATE
    try:
        for _ in range(600):
            if model.poll() is not None:
                return
            try:
                if model_api("/health", timeout=1).get("status") == "ok":
                    break
            except OSError:
                pass
            time.sleep(.25)
        else:
            return
        PREFIX_STATE = prepare_prefix()
        print(f"Startup KV prefix {PREFIX_STATE} in {KV}", flush=True)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        PREFIX_STATE = "unavailable"
        print(f"Optional KV snapshot unavailable ({exc}). Continuing with live KV.", flush=True)
    finally:
        WARMING.clear()


class Handler(BaseHTTPRequestHandler):
    def selected_model(self):
        # A tab can choose a different model without changing other clients or MCP.
        provider = self.headers.get("X-Whitescroll-Provider", DEFAULT_PROVIDER)
        model_id = self.headers.get("X-Whitescroll-Model")
        if provider == "codex-plan":
            models = PLANS.snapshot().get("models", [])
            if model_id is not None and model_id not in models and self.path != "/api/status":
                raise ValueError("Check the local Codex login and select an available model.")
            return CodexPlan(model_id or (models[0] if models else None))
        return CREDENTIALS.select(provider, model_id)

    def allowed(self):
        if self.headers.get("Host") not in (f"127.0.0.1:{PORT}", f"localhost:{PORT}"):
            return False
        origin = self.headers.get("Origin")
        return origin is None or origin == "http://" + self.headers["Host"]

    def headers_for(self, mime, code=200, size=None, *, chat_source=None):
        self.send_response(code)
        self.send_header("Content-Type", mime if mime in ("image/png", "audio/wav") else mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; "
                         "img-src 'self' data: blob:; frame-ancestors 'none'; base-uri 'none'")
        if size is not None:
            self.send_header("Content-Length", str(size))
        if chat_source:
            self.send_header("X-Whitescroll-Source", chat_source)
        self.end_headers()

    def send(self, value, code=200, mime="application/json"):
        body = value if isinstance(value, bytes) else encode(value)
        try:
            self.headers_for(mime, code, len(body))
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            # The browser cancels outstanding lookups on a provider switch or dialog close.
            return

    def do_GET(self):
        if not self.allowed():
            return self.send({"error": "Local clients only"}, 403)
        path = urlsplit(self.path).path
        if path == "/api/model-choices":
            if self.headers.get("X-Whitescroll-Settings") != "1":
                return self.send({"error": "Use Model settings to list models."}, 403)
            provider = self.headers.get("X-Whitescroll-Provider")
            if provider not in PROVIDERS:
                return self.send({"error": "Choose an API provider."}, 400)
            remote = CREDENTIALS.select(provider)
            try:
                choices = remote.list_models()
            except ModelError as exc:
                return self.send({"error": str(exc)}, 503)
            if CREDENTIALS.select(provider).activity is not remote.activity:
                return self.send({"error": "The key changed. Reopen Model settings."}, 409)
            return self.send({"choices": choices})
        if path == "/api/model-usage":
            provider = self.headers.get("X-Whitescroll-Provider")
            if provider not in PROVIDERS:
                return self.send({"error": "Choose an API provider."}, 400)
            remote = CREDENTIALS.select(provider)
            return self.send({"requests": remote.activity.snapshot() if remote.key else None,
                              "account": CODEX_USAGE.snapshot() if provider == "codex" else None})
        if path == "/api/status":
            try:
                remote = self.selected_model()
            except ValueError as exc:
                return self.send({"error": str(exc)}, 400)
            plan = isinstance(remote, CodexPlan)
            if self.headers.get("X-Whitescroll-Image-Auth") == "codex-plan":
                PLANS.snapshot()
            if plan:
                state = "ready" if remote.model in PLANS.snapshot().get("models", []) else "login_required"
            else:
                state = ("ready" if remote.key else "key_required") if remote else status()
            return self.send({"model": remote.model if remote else (MODEL.name if MODEL else "Qwen"), "state": state,
                              "provider": "codex-plan" if plan else remote.provider if remote else "local",
                              "codex_plan": PLANS.account,
                              "providers": CREDENTIALS.catalog(), "token_state": CREDENTIALS.token_state,
                              "local_available": model is not None,
                              "busy": PLANNER.slot.locked(),
                              "route": vars(ROUTE) if ROUTE and not remote else None,
                              "ssd_kv": PLANNER.prefixes.report() if PLANNER.prefixes and not remote else None,
                              "image_busy": RENDERER.busy(), "server_pid": os.getpid(),
                              "kv_prefix": "disabled" if remote else PREFIX_STATE,
                              "detailed": CLASSROOM.detailed or remote is not None,
                              "krea": illustrations.installed(),
                              "image_models": IMAGE_MODELS, "image_model": MODEL_API["image_model"],
                              "imagegen": bool(CREDENTIALS.lookup("codex")[0])})
        if path == "/api/illustrations":
            return self.send(illustrations.images())
        if path.startswith("/api/illustrations/"):
            key = path.removeprefix("/api/illustrations/")
            try:
                if key.endswith(".png"):
                    return self.send(illustrations.image_path(key[:-4]).read_bytes(), mime="image/png")
                return self.send(RENDERER.status(key))
            except (OSError, ValueError):
                return self.send({"error": "Unknown illustration"}, 404)
        if path == "/api/resources":
            return self.send(LAYOUTS)
        if path == "/api/example":
            return self.send((RESOURCES / "photosynthesis.json").read_bytes())
        if path == "/api/volcanic-islands":
            example = json.loads((RESOURCES / "volcanic-islands.json").read_bytes())
            if not illustrations.image_path(example["image"]).is_file():
                example.pop("image")
            return self.send(example)
        if path == "/art.json":
            return self.send(ART)
        name = "index.html" if path == "/" else path[1:]
        if name not in STATIC:
            return self.send({"error": "Unknown resource"}, 404)
        try:
            content = read_asset(name)
        except (ValueError, OSError):
            return self.send({"error": "Missing web asset"}, 404)
        self.send(content, mime=STATIC[name])

    def graphic(self, data, remote=None):
        # Only the browser requests previews. Keep the original JSON response
        # for MCP and other clients, including the offline data-only path.
        stream = self.headers.get("Accept") == "application/x-ndjson"
        trace = {}
        if stream:
            self.headers_for("application/x-ndjson")

        def send_event(**event):
            self.wfile.write(encode(event) + b"\n")

        def preview(svg, status):
            send_event(event="preview", svg=svg, status=status)

        def show_draft(graph):
            if "nodes" in graph:
                return  # A partial network has no validated flow state.
            try:
                svg, status = graphics.draft_picture(graph)
            except ValueError:
                return  # Check the full graph separately before allowing a save.
            preview(svg, status)

        try:
            if "graph" in data:
                graph = data["graph"]
                if data["instruction"]:
                    style = PLANNER.plan_graphic(data["instruction"], remote, style=True)
                    graph = graphics.apply_style(graph, style)
                result = graphics.render(graph, preview=preview if stream else None)
            else:
                graph = PLANNER.plan_graphic(data["instruction"], remote, preview=show_draft if stream and not remote else None)
                from .engine.response_review import confirm_heading, display_graph, review_graph
                result = graphics.model_graph(graph)
                if remote:
                    result = review_graph(result, data["instruction"], remote.complete, trace)
                    result = confirm_heading(result, data["instruction"], remote.complete, trace)
                result = display_graph(result, data["instruction"])
            if stream:
                return send_event(event="done", result=result, **trace)
            return self.send(result)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            return
        except (Busy, ModelError, graphics.GraphError) as exc:
            message = str(exc)
        except (ValueError, RuntimeError, OSError, RecursionError) as exc:
            message = (str(exc) if "graph" in data and type(exc) is ValueError else
                       "The model couldn't produce a valid graph. Try listing the "
                       "values or connections, or supply graph JSON.")
        if stream:
            return send_event(event="error", error=message)
        return self.send({"error": message}, 400 if "graph" in data else 503)

    def do_POST(self):
        if not self.allowed() or self.headers.get_content_type() != "application/json":
            return self.send({"error": "Expected local JSON request"}, 403)
        if self.path == "/api/stop" and secrets.compare_digest(
                self.headers.get("Authorization", ""), "Bearer " + STOP_KEY):
            self.send({"stopping": True})
            threading.Thread(target=self.server.shutdown).start()
            return
        if self.path not in ("/api/plan", "/api/validate", "/api/outline", "/api/lesson", "/api/chat",
                             "/api/illustrate", "/api/graphic", "/api/model-settings", "/api/coding-plans",
                             "/api/speech", "/api/measure", "/api/board/call", "/api/board/exchange", "/api/board/edit"):
            return self.send({"error": "Unknown endpoint"}, 404)
        kind = self.path.split("/")[-1]
        try:
            size = int(self.headers.get("Content-Length", -1))
            limit = 4194304 if kind == "exchange" else 65536 if kind in ("chat", "graphic", "call", "edit", "lesson") else 16384
            if not 0 < size <= limit:
                raise ValueError("Invalid request size")
            payload = json.loads(self.rfile.read(size))
            if kind == "measure":
                # The browser may only preview this read-only MCP tool.
                return self.send(mcp_tools.TOOLS["measure_study"].call(
                    dict(op="study_reading", title="Compare", args=payload)))
            if kind == "exchange":
                return self.send(BOARD.exchange(payload))
            if kind == "call":
                if self.headers.get("Origin") or not isinstance(payload, dict) or payload.keys() != {"name", "arguments"}:
                    raise ValueError("Expected a local MCP board request.")
                params = mcp_tools.board_arguments(payload["name"], payload["arguments"])
                try:
                    return self.send(BOARD.call(params["name"], params["arguments"]))
                except board.PlacementError as exc:
                    return self.send({"error": str(exc), "details": exc.details}, 400)
            if kind == "speech":
                try:
                    return self.send(kokoro.synthesize(payload), mime="audio/wav")
                except kokoro.SpeechError as exc:
                    return self.send({"error": str(exc)}, 503)
                except (RuntimeError, OSError) as exc:
                    self.log_error("Kokoro error: %s", type(exc).__name__)
                    return self.send({"error": "Kokoro could not read this passage."}, 503)
            if kind == "coding-plans":
                if self.headers.get("X-Whitescroll-Settings") != "1":
                    return self.send({"error": "Use Model settings for account access."}, 403)
                try:
                    result = PLANS.settings(payload)
                    if result.get("state") == "signed_in":
                        CODEX_USAGE.invalidate()
                    return self.send(result)
                except ValueError as exc:
                    return self.send({"error": str(exc)}, 400)
            if kind == "edit":
                data = payload
            elif kind == "graphic":
                if isinstance(payload, dict) and payload.keys() == {"graph", "series"}:
                    # An explicit, local comparison never sends graph data to a model.
                    from .subjects.science import series_preview
                    spec = payload["series"]
                    if not isinstance(spec, dict) or spec.keys() != {"language", "target", "ohms"}:
                        raise ValueError("Supply the language, resistor ID and replacement resistance.")
                    original = mcp_tools.TOOLS["render_graphic"].call(dict(graph=payload["graph"]))
                    return self.send(series_preview(original, spec["language"],
                        dict(target=spec["target"], ohms=spec["ohms"])))
                data = graphics.validate_request(payload)
                if "graph" in data and not data["instruction"]:
                    return self.graphic(data)
            elif kind == "model-settings":
                CREDENTIALS.update(payload)
                return self.send({"providers": CREDENTIALS.catalog(), "token_state": CREDENTIALS.token_state})
            elif kind == "illustrate":
                try:
                    data = illustrations.validate_request(payload)
                    engine = data.get("engine")
                    image_model = self.headers.get("X-Whitescroll-Image-Model")
                    access = self.headers.get("X-Whitescroll-Image-Auth")
                    if access is not None:
                        if access != "codex-plan" or engine != "imagegen" or image_model is not None:
                            raise ValueError("Choose either the Codex plan or an ImageGen API model.")
                        account = PLANS.snapshot()
                        if not account.get("imagegen"):
                            raise RuntimeError("Check your Codex login and image access in Model settings.")
                        return self.send(RENDERER.submit(data["scene"], CodexPlan(None)))
                    if image_model is not None:
                        if engine != "imagegen" or image_model not in IMAGE_MODELS:
                            raise ValueError("Choose an available ImageGen model in Model settings.")
                        return self.send(RENDERER.submit(data["scene"], CREDENTIALS.select("codex"),
                                                         image_model=image_model))
                    remote = None if engine == "krea2" else CREDENTIALS.select("codex")
                    if engine is None and not remote.key:
                        remote = None
                    return self.send(RENDERER.submit(data["scene"], remote))
                except ValueError as exc:
                    return self.send({"error": str(exc)}, 400)
                except (RuntimeError, OSError) as exc:
                    return self.send({"error": str(exc)}, 503)
            elif self.path == "/api/validate":
                return self.send(validate(payload))
            else:
                data = normalize(payload) if kind == "plan" else normalize_request(kind, payload)
            if kind == "chat":
                if events := local_chat(data):
                    return self.stream_events(events, data, chat_source="local")
                # During a lesson the browser can try a sketch without queuing inference.
                if self.headers.get("X-Whitescroll-Local-Only") == "1":
                    return self.headers_for("application/x-ndjson", 204)
        except TokenError as exc:
            return self.send({"error": str(exc)}, 400)
        except (ValueError, RecursionError) as exc:
            if kind in ("call", "exchange", "edit", "measure"):
                return self.send({"error": str(exc) if type(exc) is ValueError else "Invalid board request."}, 400)
            if kind == "speech":
                return self.send({"error": "Supply up to 600 characters of English or Chinese text."}, 400)
            if kind == "graphic":
                message = str(exc) if type(exc) in (ValueError, graphics.GraphError) else "Expected valid graph JSON."
                return self.send({"error": message}, 400)
            if kind == "model-settings":
                return self.send({"error": "Check the provider and API key. Remove spaces and line breaks."}, 400)
            if self.path == "/api/validate":
                return self.send({"error": "Expected a diagram with a layout, title and 2–6 cards."}, 400)
            if kind != "plan":
                return self.send({"error": "Check the class topic, page and question lengths."}, 400)
            return self.send({"error": "Enter a prompt up to 600 characters and a valid layout."}, 400)
        try:
            remote = self.selected_model()
        except ValueError as exc:
            return self.send({"error": str(exc)}, 400)
        if isinstance(remote, CodexPlan):
            if remote.model not in PLANS.snapshot().get("models", []):
                return self.send({"error": "Sign in to Codex and select a plan model in Model settings."}, 503)
        elif remote and not remote.key:
            return self.send({"error": f"Add a {PROVIDERS[remote.provider].name} API key in Model settings."}, 503)
        if not remote and status() != "ready":
            return self.send({"error": "Qwen is unavailable. Check tmp/llama.log or try again."}, 503)
        if kind == "edit":
            try:
                return self.send(mcp_tools.plan_edit(data, PLANNER, remote))
            except (Busy, ModelError) as exc:
                return self.send({"error": str(exc)}, 503)
            except (ValueError, RuntimeError, RecursionError, OSError) as exc:
                message = str(exc) if type(exc) is ValueError else "Could not prepare a valid board edit."
                return self.send({"error": message}, 400)
        if kind == "graphic":
            return self.graphic(data, remote)
        job = None
        if not remote and (kind == "chat" or kind == "lesson" and data.get("sequential")):
            header = "X-Whitescroll-Interrupt" if kind == "chat" else "X-Whitescroll-Background"
            identifier = self.headers.get(header)
            if identifier and len(identifier) <= 128:
                job = LocalGeneration(identifier, background=kind == "lesson")
        budget = None
        if kind == "lesson" and remote and not isinstance(remote, CodexPlan) and remote.provider == "deepseek":
            from .lessons.lesson_budget import LessonBudget
            budget = LessonBudget(remote.identity, payload, self.headers.get("X-Whitescroll-Resume"))
        events = (PLANNER.generate(data, remote) if kind == "plan"
                  else CLASSROOM.generate_with_model(kind, data, remote, job=job, budget=budget))
        chat_source = "model" if kind == "chat" else None
        with diagnostics.capture(kind == "lesson", payload.get("topic") if kind == "lesson" else None):
            if not job:
                return self.stream_events(events, data, remote, chat_source=chat_source, budget=budget)
            finished = threading.Event()
            threading.Thread(target=self.watch_disconnect, args=(job, finished), daemon=True).start()
            try:
                return self.stream_events(events, data, chat_source=chat_source)
            finally:
                finished.set()
                events.close()

    def watch_disconnect(self, job, finished):
        # Fetch can be aborted while llama.cpp is still processing the prompt.
        # At that point no write to the browser would reveal a disconnect.
        while not finished.is_set():
            try:
                if not select.select([self.connection], [], [], .1)[0]:
                    continue
                if self.connection.recv(1, socket.MSG_PEEK):
                    return
            except (OSError, ValueError):
                pass
            if not finished.is_set():
                job.cancel()
            return

    def stream_events(self, events, data, remote=None, *, chat_source=None, budget=None):
        self.headers_for("application/x-ndjson", chat_source=chat_source)
        try:
            for event in events:
                self.wfile.write(encode(event) + b"\n")
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            return
        except (Busy, RuntimeError, OSError, ValueError, RecursionError) as exc:
            name = PROVIDERS[remote.provider].name if remote else "Qwen"
            from .lessons.calculation import MissingInputs
            if isinstance(exc, MissingInputs):
                message = str(exc)
            elif isinstance(exc, SlideError) and "index" in data:
                message = f"{name} slide {data['index'] + 1}. {exc} Please retry."
            else:
                message = str(exc) if isinstance(exc, (Busy, ModelError, PlotError, SlideError, graphics.GraphError)) else (
                    f"{name} returned an incomplete or invalid response. Please retry.")
            event = {"event": "error", "error": message}
            if diagnostics.active():
                category = ("missing inputs" if isinstance(exc, MissingInputs) else
                            "provider" if isinstance(exc, ModelError) else
                            "busy" if isinstance(exc, Busy) else
                            "validation" if isinstance(exc, (SlideError, ValueError)) else "runtime")
                provider = "codex-plan" if isinstance(remote, CodexPlan) else remote.provider if remote else "local"
                # Model IDs from arbitrary request headers must not be persisted.
                model = remote.model if remote and (isinstance(remote, CodexPlan) or
                        remote.model in MODEL_CHOICES.get(provider, ())) else None
                cap = (budget.cap if budget else output_token_limit(provider, lesson_index=data.get("index"))
                       if remote and provider != "codex-plan" else None)
                entry = diagnostics.failure(data.get("index", 0) + 1, provider, category, model=model, cap=cap)
                if entry:
                    if budget:
                        budget.paused(entry)
                    if not diagnostics.save(TMP / f"lesson-diagnostics-{PORT}.jsonl", entry):
                        self.log_error("Could not save lesson diagnostic %s", entry["id"])
                    event["diagnostic"] = entry
            elif isinstance(exc, SlideError) and "index" in data and not isinstance(exc, MissingInputs):
                self.log_error("%s", message)
            elif not isinstance(exc, MissingInputs):
                self.log_error("Plan error: %s", type(exc).__name__)
            self.wfile.write(encode(event) + b"\n")


def main():
    global model, MODEL, DEFAULT_PROVIDER, CREDENTIALS
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["start", "stop", "check", "encrypt-tokens"], default="start", nargs="?")
    parser.add_argument("--unlock", action="store_true", help="Prompt for the API token master password")
    parser.add_argument("--no-model", action="store_true", help="Start with text generation off and skip llama.cpp")
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--fast", action="store_true", help="Use the 4B checkpoint for faster drafting")
    choice.add_argument("--quality", action="store_true", help="Use the original 27B Q8 checkpoint")
    parser.add_argument("--cold", action="store_true", help="Skip KV restore, warmup and save for benchmarking")
    options = parser.parse_args()
    if options.no_model or options.fast or options.quality or (
            os.getenv("WHITESCROLL_MODEL") and not os.getenv("WHITESCROLL_PROVIDER")):
        DEFAULT_PROVIDER = "local"
    skip_local = options.no_model or DEFAULT_PROVIDER != "local"
    MODEL = None if skip_local else select_model(options.fast, options.quality)
    CLASSROOM.detailed = MODEL is not None and MODEL.name != FAST_MODEL.name
    use_ssd = SSD["enabled"] and not options.cold and not skip_local
    if options.action == "stop":
        if not TOKEN.exists():
            raise SystemExit("No local Whitescroll instance recorded.")
        req = Request(URL + "/api/stop", b"{}", {"Content-Type": "application/json",
                      "Authorization": "Bearer " + TOKEN.read_text()})
        with LOCAL.open(req, timeout=3) as res:
            print(res.read().decode())
        return
    try:
        if options.action == "encrypt-tokens":
            encrypt_legacy(API_TOKENS_FILE)
            print("Encrypted api-tokens.json. Restart Whitescroll to use the saved keys.")
            return
        CREDENTIALS = Credentials(API_TOKENS_FILE)
        if options.unlock and CREDENTIALS.token_state == "locked":
            CREDENTIALS.update({"action": "unlock", "password": prompt_password()})
    except TokenError as exc:
        raise SystemExit(f"Check {API_TOKENS_FILE}: {exc}") from None
    try:
        if options.action == "check":
            return check_settings(skip_local, use_ssd, check_images=not options.no_model)
        lean_runtime.check()
    except LeanError as exc:
        raise SystemExit(str(exc)) from None
    TMP.mkdir(exist_ok=True)
    with ThreadingHTTPServer(("127.0.0.1", PORT), Handler) as server:
        model = None if skip_local else start_model(use_ssd)
        try:
            TOKEN.write_text(STOP_KEY)
            if model and use_ssd:
                WARMING.set()
                threading.Thread(target=warm_prefix, daemon=True).start()
            print(f"Whitescroll at {URL}  |  Ctrl+C to stop", flush=True)
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            PLANS.close()
            RENDERER.close()
            try:
                if model and model.poll() is None:
                    model.terminate()
                    try:
                        model.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        # Releasing a large model can take longer than ten seconds.
                        # TimeoutExpired includes the private process arguments.
                        model.kill()
                        model.wait()
            finally:
                TOKEN.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
