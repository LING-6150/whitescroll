# Whitescroll workspace

Use these locations for all work in this project. Resolve paths from the project root.

| Directory | What belongs here |
| --- | --- |
| `src/` | Application Python scripts and modules, including the server, MCP adapter and model tools. Use relative imports within the package. |
| `web/` | Browser JavaScript, stylesheets and HTML. |
| `tests/` | Unit tests, fixtures, browser smoke tests and benchmark scripts. |
| `tmp/` | Scratch files, temporary scripts, test screenshots, downloads, benchmark output, logs and runtime tokens. Create the directory on demand. Leave the active server's stop token in place. |
| `caches/kv/` | Local llama.cpp SSD snapshots and compatibility metadata. Save only synthetic Draw, slide and chat instruction prefixes with empty inputs during startup. Keep the bank read-only while serving. Never save live user slots, conversations or generated plans here. |
| `caches/models/` | Locally converted model weights. Keep these ignored by Git, separate from KV and resource cleanup. Use `.\run.cmd prepare` to run `src/model_cache.py` and prepare the 27B Q4 copy. Keep the source Q8 weights intact. |
| `caches/resources/` | Maintained library with `layouts.json`, `art.json`, `photosynthesis.json` and `volcanic-islands.json`. Preserve these files when clearing generated caches. |
| `caches/resources/krea2/` | Krea2 PNGs referenced by saved boards. Keep the bundled volcanic islands PNG under version control. Other locally generated images stay ignored. Preserve images when clearing KV. |

Keep `run.cmd` at the project root. Run Python entry points from there as modules, for example `python -B -m src.server check`. In tests, import from the `src` package, for example `from src.planner import TMP`.

Keep `tests/`, `tmp/` and `caches/kv/` ignored by Git. Track the resource library. Use the shared paths in `src/planner.py` for Python code. Keep generated test data isolated from the live KV snapshot.

Keep machine paths, ports, inference budgets and SSD tuning in [machine.json](machine.json). Use `src/settings.py` to validate and read them at startup. Preserve the launcher and MCP environment overrides. Use `WHITESCROLL_CONFIG` with a temporary profile under `tmp/` for experiments. Run `.\run.cmd check` before loading models. Stop the server before editing the active profile.

## Model instructions and deterministic operations

- Let the LLM interpret natural-language requests and select an operation through the shared structured contract. Never route a request or infer entities, relationships, required checks, blocked states or answers by matching prompt strings, keywords, regular expressions, language-specific phrases, benchmark IDs or demo titles in JavaScript, Python or any other application layer.
- Keep operation selection and its arguments in one model response where possible. Honor explicit UI choices and typed API arguments. Keep pasted graph data local. Validate operation names, references, bounds, numeric fields and schemas before rendering. Use Lean-backed rules and deterministic calculations for supported operations. Report missing or inconsistent inputs without guessing or adding a silent fallback.
- Test unfamiliar paraphrases and counterexamples with similar wording but different intent. Keep concrete evaluation prompts and expected answers in ignored tests or scratch files.

## MCP commands across models

- All Whitescroll commands exposed to models or agents must use the [Model Context Protocol](https://modelcontextprotocol.io/specification/2026-07-28/server/tools). Register each command once in `src/mcp_tools.py` for both `tools/list` and `tools/call`. Share stable names, descriptions, `inputSchema` and `outputSchema` across local and hosted models. Keep provider-specific formats inside their adapters.
- Reuse the app's validation and enforce the advertised arguments. Return a final result as JSON text in `content` and matching `structuredContent` where supported. Use JSON-RPC errors for malformed requests and unknown tools, and `isError: true` for invalid tool inputs and execution failures.
- Serve reusable data through `resources/list` and `resources/read` with stable `whitescroll://` URIs. Keep credentials, account details, shell access and server administration outside the model interface.
- Preserve `.\run.cmd mcp` and `src/mcp_stdio.py`. Use one UTF-8 JSON-RPC 2.0 message per line, reserve stdout for MCP, echo request IDs and never reply to notifications. Support per-request version metadata and `server/discover` alongside the older `initialize` and `notifications/initialized` handshake.
- Update [the client examples](README.md#reuse-from-an-mcp-client) and test discovery, calls, errors and resource reads over stdio for both client generations whenever commands change.

## Checks

Run checks from the project root with Python 3.11 or newer. Use `-B` to avoid generating bytecode beside source files.

- After every code change, send a fresh live API request through each affected path using the selected provider and model. Bypass response caches. Never replay saved API responses or use mocked replies as evidence that a change works. If a live request is blocked, report the blocker and which checks remain unverified.
- Run `python -B -m unittest -v` for unit tests.
- Run `python -B -m unittest -v tests.test_mcp` for launcher and cross-model checks. Use `paths.browser_python` for the additional JSON Schema validation in that suite.
- With Whitescroll running, use `python -B -m tests.benchmark` for timings and `python -B -m tests.classroom_live` for a full class and follow-up questions. Run `tests.browser_smoke`, `tests.classroom_browser` and `tests.resources_browser` as Python modules with Playwright and Chrome.
- Give each illustration a name, group, English and Chinese search tags, dimensions and self-contained SVG markup. Keep layout examples, the board renderer and MCP discovery in sync.
- Run `tests.background_browser` for background class creation. Use `tests.illustrated_browser` for the 27B and Krea2 integration. The latter can take several minutes. Run it with fresh requests after code changes.
- Run `tests.slide_browser` to check sequential scheduling with controlled image latency. Use `tests.slide_live` to time one real slide. It records milestones in `tmp/sequential-slide.json`.
- Keep the slide narrative, summary and diagram in one model request for new classes. Run `tests.narrative_browser` for reading controls, local voice selection, saved classes and mobile layout. This test simulates speech events.
- On Windows, use `python -B -m tests.profile_inference draw` or `python -B -m tests.profile_inference slide` with the idle server to record sampled RAM and GPU headroom under `tmp/`. Only an uncached image exercises the live Krea2 process.
- Use `paths.python` for normal checks and `paths.browser_python` for Playwright. See [README.md](README.md#machine-settings) for launch commands and cache behavior.

## use LING-6150 for git management, it's a private repo for now
