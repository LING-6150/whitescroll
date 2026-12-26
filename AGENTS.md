# Whitescroll workspace

Use these locations for all work in this project. Resolve paths from the project root.

| Directory | What belongs here |
| --- | --- |
| `src/` | Application Python scripts and modules, including the server, MCP adapter and model tools. Use relative imports within the package. |
| `web/` | Browser JavaScript, stylesheets and HTML. |
| `vendor/linglib/` | Pinned Git submodule for the public Linglib fork. Keep Whitescroll integration code in `src/lean/`. |
| `tests/` | Unit tests, fixtures, browser smoke tests and benchmark scripts. |
| `tmp/` | Scratch files, temporary scripts, test screenshots, downloads, benchmark output, logs and runtime tokens. Create the directory on demand. Leave the active server's stop token in place. |
| `caches/kv/` | Local llama.cpp SSD snapshots and compatibility metadata. Save only synthetic Draw, slide and chat instruction prefixes with empty inputs during startup. Keep the bank read-only while serving. Never save live user slots, conversations or generated plans here. |
| `caches/models/` | Locally converted model weights. Keep these ignored by Git, separate from KV and resource cleanup. Use `.\run.cmd prepare` to run `src/model_cache.py` and prepare the 27B Q4 copy. Keep the source Q8 weights intact. |
| `caches/resources/` | Maintained library with `layouts.json`, `art.json`, `photosynthesis.json` and `volcanic-islands.json`. Preserve these files when clearing generated caches. |
| `caches/resources/krea2/` | Krea2 PNGs referenced by saved boards. Keep the bundled volcanic islands PNG under version control. Other locally generated images stay ignored. Preserve images when clearing KV. |

Keep `run.cmd` at the project root. Run Python entry points from there as modules, for example `python -B -m src.server check`. In tests, import from the `src` package, for example `from src.planner import TMP`.

Keep `tests/`, `tmp/` and `caches/kv/` ignored by Git. Track the resource library. Use the shared paths in `src/planner.py` for Python code. Keep generated test data isolated from the live KV snapshot.

Keep machine paths, ports, inference budgets and SSD tuning in [machine.json](machine.json). Use `src/settings.py` to validate and read them at startup. Preserve the launcher and MCP environment overrides. Use `WHITESCROLL_CONFIG` with a temporary profile under `tmp/` for experiments. Run `.\run.cmd check` before loading models. Stop the server before editing the active profile.

## Generalize every fix

- Apply this rule to all production code, including Lean proofs and generators, Python, browser code, prompts, adapters, validators, repairs and fallbacks. Treat an issue or failing example as evidence of a missing capability or invariant. State that invariant over the supported input domain before implementing the fix.
- Never select behavior by issue number, test or benchmark ID, demo, literal example, expected answer, or a distinctive combination of names, values, positions or operation counts. Do not move a special case into a prompt, lookup table, generated file or provider adapter. Branch on explicit user choices, typed operations and validated data. Derive results from those inputs. Document any fixed domain or protocol limits where they are defined.
- In Lean, quantify over the relevant operands and prove the property under explicit assumptions. A proof by evaluating a few examples is insufficient. In Python, reuse the same rule across callers, preserve exact inputs and keep host-specific checks separate. Change the source specification and regenerate derived code.
- Review the complete change for assumptions inherited from the reproducer. Test a different valid instance, a boundary and a counterexample that must give a different result or be rejected. Vary identifiers, order, numbers, topology, language and layout where relevant. Verify that irrelevant changes preserve the result and meaningful changes affect it. Keep concrete regression cases and expected results in ignored `tests/` or `tmp/`.

## Model instructions and deterministic operations

- Let the LLM interpret natural-language requests and select an operation through the shared structured contract. Never route a request or infer entities, relationships, required checks, blocked states or answers by matching prompt strings, keywords, regular expressions, language-specific phrases, benchmark IDs or demo titles in JavaScript, Python or any other application layer.
- Keep operation selection and its arguments in one model response where possible. Honor explicit UI choices and typed API arguments. Keep pasted graph data local. Validate operation names, references, bounds, numeric fields and schemas before rendering. Use Lean-backed rules and deterministic calculations for supported operations. Report missing or inconsistent inputs without guessing or adding a silent fallback.
- Test unfamiliar paraphrases and counterexamples with similar wording but different intent.

## Guard ownership

- Initialize the pinned vocabulary source with `git submodule update --init --depth 1 vendor/linglib` before running Lean generation or verification. Keep the Universal Dependencies vocabulary derived from Linglib. The model selects the relevant linguistic analysis. Compare typed readings by occurrence, preserving the original language and spelling.

- Use a shared confirmation workflow for model-generated corrections. Bind an independent structured reading to the original input without showing proposed answers. Declare the protected context, the facts to compare and the allowed change. Preserve direction, ordering, units and exact occurrences in those facts. When a correction is needed, require a fresh reading to agree, apply only the confirmed change, then project and check the result again through Lean and the normal renderer. Keep uncertain, conflicting and out-of-scope results rejected. Never reinterpret an explicit MCP argument or a saved board through this workflow.
- Formulate deterministic guards in Lean first. Define the invariant over typed operands in `src/lean/`, prove the relevant implication or equivalence and reuse the same rule across Draw, Chat, lessons, MCP and saved data. Keep interpretation of the user's words with the model.
- Prefer a generated Python implementation for portable execution. Use handwritten Python only for checks that require host data or have no suitable Lean representation. Use TypeScript last for browser-only checks, such as DOM measurements. This repository serves browser modules directly, so emit TypeScript-compatible JavaScript from Lean when a rule must run offline. Keep the domain decision in one place and avoid copies across clients.
- Keep schema, size and type checks at each trust boundary. A rejected rule, invalid result, worker error or timeout must stay a failure. Never retry a failed guard in a weaker backend. Portable execution is a startup choice and cannot claim a native proof.
- Regenerate with `python -B -m src.lean write`, verify with `python -B -m src.lean check`, and compare accepted and rejected examples across native, portable and affected browser paths. Document remaining host-only checks in [the runtime audit](docs/lean-runtime.md#guard-audit).

## MCP commands across models

- All Whitescroll commands exposed to models or agents must use the [Model Context Protocol](https://modelcontextprotocol.io/specification/2026-07-28/server/tools). Register each command once in `src/mcp_tools.py` for both `tools/list` and `tools/call`. Share stable names, descriptions, `inputSchema` and `outputSchema` across local and hosted models. Keep provider-specific formats inside their adapters.
- Reuse the app's validation and enforce the advertised arguments. Return a final result as JSON text in `content` and matching `structuredContent` where supported. Use JSON-RPC errors for malformed requests and unknown tools, and `isError: true` for invalid tool inputs and execution failures.
- Serve reusable data through `resources/list` and `resources/read` with stable `whitescroll://` URIs. Keep credentials, account details, shell access and server administration outside the model interface.
- Preserve `.\run.cmd mcp` and `src/mcp_stdio.py`. Use one UTF-8 JSON-RPC 2.0 message per line, reserve stdout for MCP, echo request IDs and never reply to notifications. Support per-request version metadata and `server/discover` alongside the older `initialize` and `notifications/initialized` handshake.
- Update [the client examples](README.md#reuse-from-an-mcp-client) and test discovery, calls, errors and resource reads over stdio for both client generations whenever commands change.
- Communicate every model-driven board edit through the shared MCP contract. Start from the current `wb_get_scene` context, including the page, revision, authorized objects, selections and relationships. Use the registered `wb_*` tool and typed arguments, bind the revision, and check the result. After an edit, undo, redo, manual change or model switch, read the current scene again before proposing another edit. Never rely on a previous model's conversation or a stale snapshot. Preserve selection-only scope and exact text, including whitespace and units.

## Checks

Run checks from the project root with Python 3.11 or newer. Use `-B` to avoid generating bytecode beside source files.

- After every code change, send a fresh live API request through each affected path using the selected provider and model. Bypass response caches. Never replay saved API responses or use mocked replies as evidence that a change works. If a live request is blocked, report the blocker and which checks remain unverified.
- Include both DeepSeek Flash (`deepseek-flash`) and GPT-6.2 Sol (`gpt-6.2-sol`) in live multi-model tests. For board edits, alternate models on the same isolated synthetic board in both directions. Verify MCP discovery, the exact tool arguments, changed objects and affected links, then confirm the other client sees the new revision and rejects stale writes. Exercise all affected edit commands. Record model IDs, first attempts, retries and blocked checks separately under `tmp/`. Do not substitute a different model or count an unavailable run as passing.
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
