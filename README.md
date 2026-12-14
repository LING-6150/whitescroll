# Whitescroll

Whitescroll is a local, single-user whiteboard with scrollable classes and a Qwen tutor. The drawing tools and built-in ten-section photosynthesis class work while Qwen loads. The [GitHub review and measurements](RESEARCH.md) cover the OpenMAIC design and local model caching.

![Whitescroll showing an editable photosynthesis diagram](preview.png)

## Start and stop

Open [the board](http://127.0.0.1:8787) if the server is already running. To start from this folder in PowerShell, run the following command.

```powershell
.\run.cmd
```

Leave that console open. Stop it with Ctrl+C or run `.\run.cmd stop` from another PowerShell window. The stop command also works for the background instance. It addresses this app using a local stop token. No service or startup entry is installed. To use just the board and library without Qwen generation, launch with `.\run.cmd --no-model`.

The default teacher uses **Qwen3.8-27B Q4_K_M** when the local conversion is available. This keeps the 27B lesson format and worked examples on the 8 GiB GPU and 32 GiB RAM target. Most weights still run on the CPU. A detailed slide can take several minutes. Quantization can change the wording or accuracy of a response.

| Launch command | Teacher |
| --- | --- |
| `.\run.cmd` | Local 27B Q4 copy, falling back to the original Q8 if the copy is absent |
| `.\run.cmd --quality` | Original 27B Q8, with higher RAM use |
| `.\run.cmd --fast` | 4B drafting model |

Stop the server before changing modes and refresh the browser afterward. Only one teacher runs at a time. Each model has a separate startup KV snapshot. The converted 27B model also reuses SSD snapshots when you switch between slides, chat and Draw.

To tune this computer, edit [machine.json](machine.json) and run `.\run.cmd check`. See [Machine settings](#machine-settings) for the fields and when to restart.

## Take a class

1. Scroll down through the built-in **Photosynthesis** class. In **Narrative**, follow one carbon atom from the air into an oak tree. Switch to **Summary** to skim the key idea. Each slide has an editable diagram and a **Quick check** with a hidden answer. Use the arrows or click the section count to jump. Scrolling preserves the position of drawings and zoom in each section.
2. Choose **New class**, enter a topic such as **Understanding fractions**, and select a level. Qwen starts slide 1 immediately. Each of the ten slides adds its heading to the outline as it finishes. The previous headings guide the next slide. **Pause** lets the current slide finish. **Resume** continues from the next one. Saved classes that already have a full outline keep their planned headings.
3. Ask **Why does this happen?**, then **Can you give a different example?** Each question appears below the drawing on the slide where you asked it. Qwen writes its answer there in a handwriting style. The board grows downward as you go. Use **Expand board** beside Undo and Redo for a full-width drawing area with extra space to write. **Collapse board** brings back the lesson.
4. Use **Library** to return to another class, including its own chat. If you reload during generation, select **Resume**. Earlier standalone whiteboards are retained as **My whiteboard**.
5. Check the generated content. Qwen can make factual mistakes and the tutor reads text only. It cannot interpret freehand strokes.

Each completed question and answer is one board object. Drag it, double-click to edit it, or use **Undo** to remove it. **Chat** keeps the original conversation even if you change the board. Cancelling a reply removes the unfinished writing. The tutor sees the class topic, level, outline, current section text and up to four recent exchanges within a context budget. New questions take priority between sections.

**Listen** reads the visible narrative or summary and highlights each sentence. Playback uses a matching local browser voice and stops when you press **Stop**, switch slides or open chat. The text remains available if your device has no matching voice. Reading aloud does not use the Qwen slot.

For a saved slide that predates narratives, select **Add narrative**. Qwen writes the passage from the existing lesson and card text. The original notes remain under **Summary**. This one-time request leaves your drawings and chat history alone. If you stop it, the previous notes stay visible. The bundled examples receive their narratives automatically.

For new classes, Qwen writes the narrative alongside each diagram in a single request. The opening scene and previous takeaway help connect the slides. The 27B teacher also adds a worked example to each new section. The first slide preview shows its heading, points, text and image as they arrive. **Keep working** hides that preview while you edit the previous board. Use **Show** to return to the progress dialog or **Open** when the first section is ready. For subsequent slides, expand the slide progress label near the top of the board to watch the next slide take shape. This leaves the current drawing and scroll position alone.

**Illustrate with Krea2** defaults to six slides in a new class. Qwen plans the opening scene (1), mechanism (3), comparison (4), worked example (5), practical application (6) and prediction (9). Choose **Spotlight slides** for only 1 and 9, **Every slide** for all ten, or uncheck the option to skip scene writing and rendering. More pictures can increase generation time. Existing drawings and saved settings stay in place.

Krea2 starts as soon as Qwen finishes the scene description. While it renders, Qwen writes the diagram cards, selects a relevant library graphic for each card when one fits, and finishes the teaching notes and questions. This uses a single text request per slide. The browser waits for both before appending the slide, saving it locally and starting the next one. If rendering fails, the cards and local graphics remain available. Chat can run while only the image is pending. See the [OpenMAIC checklist review](RESEARCH.md#what-the-openmaic-content-checklists-cover).

The top left shows the class and active section. Long names wrap in the lesson and chat panels. Double-click a diagram heading or use **Rename section** to update the drawing, outline and chat focus together. When an older class has placeholders such as `title1`, the browser uses saved card labels or lesson text to recover headings. A section without usable text gets a topic and teaching role. Existing drawings stay in place.

Use **View Krea2 illustration** in the teaching notes to inspect the picture at full size. Treat it as a visual aid. Verify details such as anatomy and physical relationships before sharing a lesson.

## Find a resource

Use **Library → + Krea2** to describe a scene up to 600 characters. When ready, the picture goes into Library and onto the original section if it is still active and free to edit. Reusing a completed scene with the same model files and settings uses the cached PNG. The board and chat text remain editable separately from the illustration. Check generated images before teaching. SVG and PNG exports embed the image.

Open **Library** to browse previews, search by name or keyword in English or Chinese, or filter by subject. Select a template to add a diagram or an illustration to place it on the current drawing. The catalog has 50 reusable vector illustrations across seven subject groups. Qwen can choose these even with Krea2 off. Standalone diagrams match keywords from the heading, card labels, details and class topic locally. An unmatched spotlight uses a magnifying glass.

The eight layouts are **Flowchart**, **Mind map**, **Cycle**, **Comparison**, **Spotlight**, **Reference table**, **Timeline** and **Flashcards**. In Select mode, click a flashcard or focus it and press Enter or Space to reveal its answer. Export includes all answers. Generated classes use seven of the layouts. Choose **Cycle** in Draw mode for a repeating process.

## Draw and edit

- **Draw** creates a separate diagram using an automatic or chosen layout. For example, try **Explain how rain forms in three steps**. Enable **Use current page text** for a diagram based on the current section. Chat uses section context automatically.
- Drag an object or double-click its text to edit it. Right-click to duplicate or delete. **+** adds a blank section. **Library** also contains individual templates, illustrations and diagram JSON import.
- **Export** saves the active whiteboard as a PNG or SVG, including handwritten follow-ups. The lesson panel and separate chat history stay out of the export.
- Click **Qwen3** for local model status and timings for the last standalone diagram.

Classes, drawing changes and chat history are stored in this browser's local storage on this origin. Use one editing tab. Clearing browser storage removes saved classes. Undo and redo cover up to 75 edits in the active class and reset when switching classes. The server keeps generated plans in memory only.

| Action | Shortcut |
| --- | --- |
| Select, pan | V, H or hold Space and drag |
| Pen, highlighter, eraser | P, M, E |
| Text, rectangle, arrow, sticky note | T, R, A, N |
| Scroll through class | Mouse wheel, trackpad, touch, Page Up or Page Down |
| Fit, zoom active drawing | F, Ctrl/Cmd + wheel, pinch or zoom buttons |
| Edit, duplicate, delete selected item | Enter, Ctrl+D, Delete |
| Undo, redo | Ctrl+Z, Ctrl+Y |
| Focus prompt, cancel | /, Escape on canvas |

## Machine settings

[machine.json](machine.json) is the shared startup configuration for the board, the local Qwen and Krea2 processes, the converter and the MCP adapter. The two servers listen on loopback only. Changes take effect at the next launch. Stop the running instance **before** editing the port, launcher path or configuration file so the stop command can still reach it.

1. Run `.\run.cmd stop` if the app is running.
2. Edit the file and save it as UTF-8 JSON. Use forward slashes for Windows paths.
3. Run `.\run.cmd check` to validate the settings, check the selected runtime files and see an estimate based on currently free GPU memory. This command does not load a model or reserve ports. A running teacher reduces free memory, so its active layer count can differ from the estimate.
4. Run `.\run.cmd` and open the reported address. Restart any MCP adapter that uses these settings. Click the model indicator to see the actual GPU layers, thread count and prompt cache.

| Section | Tuning guide |
| --- | --- |
| `paths` | Set Python, llama.cpp, the Q8 source, Krea2 and CUDA paths. `browser_python` is for Playwright tests. Paths resolve from the project folder, except `krea_diffusion`, `krea_encoder` and `krea_vae`, which resolve from `krea_root`. Absolute paths also work. Fast mode shares the Krea2 encoder. |
| `server` | Use distinct ports for `port` (board) and `model_port` (private llama.cpp). |
| `qwen` | `model` accepts `"auto"` (prefer local Q4, fall back to Q8), `"compact"`, `"quality"`, `"fast"` or a GGUF path. Start with `threads` and `gpu_layers`. Use `"adaptive"` or a fixed integer, including `0` for CPU layers. Fixed counts bypass the adaptive memory reserve. |
| `qwen.compact`, `quality`, `fast` | Adaptive mode subtracts `reserve_mib` from free GPU memory, divides by `layer_mib` and caps the count at `max_layers`. Increase the reserve if Krea2 runs short of VRAM. `cache_mib` and `checkpoints` control prompt reuse. Set `compact.draft_tokens` to `0` to disable speculative decoding. Unrecognized GGUF names use `custom` and llama.cpp's own placement in adaptive mode. |
| `krea2` | Set `enabled` to `false` to disable new renders. Existing images remain available. For faster previews, try `size` of 512 and `steps` of 6. Size and tile size are multiples of 32. Changing size or steps produces new cache entries. |
| `krea2` memory | `max_vram_mib` caps diffusion. `reserve_vram_mib` leaves space for other work. Rendering requires at least `min_budget_mib` of usable VRAM and `min_ram_mib` of free system RAM. Below `gpu_encoder_threshold_mib` the encoder uses CPU and the decoder uses GPU tiles. The two `stop_*` thresholds protect free memory during rendering. |
| `ssd_kv` | `enabled` controls SSD snapshots. `min_free_mib` blocks new writes when space is low. Verified snapshots remain readable. |
| `conversion` | `threads` and `buffer_mib` apply only while preparing the Q4 copy. |

The teacher uses one slot. Set `context_tokens` to at least 4096 for the class prompts. Keep `micro_batch_size` at or below `batch_size`. Available `kv_type` values are `q8_0`, `q4_0`, `f16` and `f32`. Increasing context size or precision can raise memory use. Changes to context size, KV format or draft mode can trigger a rebuild of the SSD snapshots.

For a separate profile, copy the complete file and set `$env:WHITESCROLL_CONFIG = 'tmp/test-machine.json'` in PowerShell. Use that same environment for start and stop. Clear the override with `Remove-Item Env:WHITESCROLL_CONFIG`. Launch flags such as `--fast`, `--quality`, `--cold` and `--no-model` take priority over environment overrides, which take priority over JSON.

| Environment override | Setting |
| --- | --- |
| `WHITESCROLL_PYTHON` | `paths.python` in the launcher, with a fallback to Python on PATH |
| `WHITESCROLL_LLAMA`, `WHITESCROLL_MODEL` | `paths.llama_server`, `qwen.model` (GGUF path) |
| `WHITESCROLL_KREA_ROOT`, `WHITESCROLL_KREA_CLI`, `WHITESCROLL_CUDA` | `paths.krea_root`, `paths.krea_cli`, `paths.cuda` |
| `WHITESCROLL_GPU_LAYERS` | `qwen.gpu_layers` |
| `WHITESCROLL_PORT`, `WHITESCROLL_MODEL_PORT` | `server.port`, `server.model_port` |

## Local runtime

On a fresh checkout, run this once with the server stopped to prepare the smaller checkpoint locally. Allow 18 GiB free disk space. The converter uses the installed `llama-quantize.exe` and Q8 source. It publishes the Q4 file only after conversion succeeds. Progress is in `tmp/quantize.log`.

```powershell
.\run.cmd prepare
```

| Directory | Contents |
| --- | --- |
| `src/` | Python application modules and scripts launched by `run.cmd` |
| `web/` | Browser JavaScript, stylesheets and HTML |
| `tests/` | Unit tests, browser checks and benchmark code |
| `tmp/` | Runtime logs, stop token, screenshots and `benchmark.jsonl`. Stop the app before clearing temporary files. |
| `caches/models/` | Reusable 27B Q4 checkpoint. Keep this file when clearing KV. |
| `caches/kv/` | Generated llama.cpp KV snapshots and metadata, including `prefix-27b-q4-slides.*` and `prefix-27b-q4-chat.*`. These can be rebuilt on startup. |
| `caches/resources/` | Templates, SVGs, starter lessons and Krea2 PNGs. Keep these files when clearing caches. Saved boards refer to images by content ID. |

The shipped Q4 settings use the checkpoint's prediction head to propose up to two tokens at a time. The main model verifies them in the same process. Two context checkpoints and a 640 MiB prompt cache support reuse. Model weights, working buffers and the active KV slot require additional memory.

Krea2 streams weights from disk for one image at a time. The defaults use 576 × 576 pixels, eight steps and a 3,900 MiB threshold for GPU text encoding. A failed image leaves the lesson diagram available. Check `tmp/llama.log` and `tmp/krea.log` if inference is unavailable.

### SSD prefix cache

The default Q4 installation stores three reusable instruction prefixes in `caches/kv/` on the project SSD. They take about 1.36 GiB together. Only synthetic requests with empty inputs are saved, while startup blocks public inference. The first start builds missing files. Subsequent launches check the model, runtime, settings, instructions, file sizes and SHA-256 checksums. Keep at least 1 GiB of free space when a new snapshot needs to be written.

The server begins with Draw in the live slot. On switching to slide generation or tutoring, it loads the corresponding prefix through llama.cpp. Consecutive slides and follow-up questions stay in the live slot. A result-cache hit bypasses both disk and decoding. No user conversation, topic, board text or generated plan goes into these KV files. Saved boards in the browser and the Krea2 image library are separate.

Click the model indicator to see the size, active task and last restore time. `GET /api/status` also exposes `ssd_kv`. A failed restore falls back to ordinary prompt evaluation. Stop the server before clearing snapshots. Use `.\run.cmd --cold` to skip all SSD KV warmup and switching for a run. See the [MFlashKV compatibility review](RESEARCH.md#ssd-access-and-mflashkv) for the hardware constraints.

## Reuse from an MCP client

[mcp.example.json](mcp.example.json) starts `run.cmd mcp` with the same machine settings. If you move the checkout, update the absolute launcher path in your MCP client. The adapter uses [MCP stdio](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports) and [resource discovery and reads](https://modelcontextprotocol.io/specification/2025-11-25/server/resources). It serves a fixed catalog without reading browser storage.

- `resources/list` discovers 51 built-in JSON entries plus local Krea2 images. `resources/read` accepts a catalog URI. A client connected to this local adapter can read the cached images as PNG blobs via `whitescroll://krea2/<id>`. Image prompts are excluded from the catalog.
- `whitescroll://layout/flow` returns an example plan. The other layout IDs are `map`, `cycle`, `compare`, `spotlight`, `table`, `timeline` and `recall`. `whitescroll://schema/diagram` returns the common JSON schema. The app also enforces text lengths and layout-specific card counts.
- `whitescroll://art/plant` and the other illustrations provide name, group, search tags, width, height and SVG markup for reuse.
- `tools/call` with the tool `plan_diagram` uses the running app and the same Qwen slot and plan cache. Optional arguments are `layout` and `context`. If using environment overrides, pass the same profile and web port to the adapter. Catalog reads work even when the web server is stopped.

Example MCP request after initialization

```json
{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"plan_diagram","arguments":{"prompt":"Explain the stages of germination","layout":"flow"}}}
```

Paste the JSON text from `result.content[0].text` into **Library → Paste diagram JSON**. For a layout resource, use `result.contents[0].text`. The validator accepts data only. The tool never modifies the active page directly.

## Development and checks

- Edit `web/` and reload the browser for UI changes. Restart the server and any running MCP adapter after changing Python code or the resource library.
- Lesson results contain a `narrative` paragraph and a short `notes` summary. Each streamed `narrative` event contains the full paragraph so far. Sequential requests may include `opening` (up to 240 characters) and `previous` (up to 220 characters) from earlier slides.
- New classes call `POST /api/lesson` with `sequential: true`, a zero-based `index`, the topic, level, previous `outline` headings and an `images` setting of `none`, `spotlight`, `visual` (default) or `all`. The first call sends an empty outline. An existing ten-heading outline also works. The response streams the title, optional scene, cards, notes and practice content. Each card's `icon` is a library ID or null. The final result keeps `icons` parallel to `plan.items`, preserving the shared diagram schema. A cache hit can go straight to the final validated result. `POST /api/outline` remains available to clients that want to plan all ten titles up front. `POST /api/chat` streams text only.
- `GET /api/status` reports readiness. `POST /api/plan` takes the same arguments as the tool and streams newline-delimited JSON previews followed by a validated plan and timings. `POST /api/validate` validates an existing plan without inference.
- The `kv_prefix` field in `/api/status` reports the startup result for Draw. `ssd_kv` reports the available Q4 snapshots and task switches. User requests and the 64-entry plan cache stay in memory. A busy slot still permits cached plan reads.

Run these checks in PowerShell from this folder. Browser checks use the existing Playwright installation and a fresh Chrome profile.

```powershell
$config = if ($env:WHITESCROLL_CONFIG) { $env:WHITESCROLL_CONFIG } else { '.\machine.json' }
$paths = (Get-Content -LiteralPath $config -Raw -Encoding UTF8 | ConvertFrom-Json).paths
$python = $paths.python
$browser = $paths.browser_python
& $python -B -m unittest -v
& $python -B -m tests.profile_inference draw
& $python -B -m tests.profile_inference slide
& $python -B -m tests.benchmark
& $python -B -m tests.classroom_live 'Understanding fractions'
& $python -B -m tests.slide_live
& $browser -B -m tests.browser_smoke
& $browser -B -m tests.classroom_browser
& $browser -B -m tests.followup_browser
& $browser -B -m tests.resources_browser
& $browser -B -m tests.background_browser
& $browser -B -m tests.slide_browser
& $browser -B -m tests.narrative_browser
& $browser -B -m tests.illustrated_browser
```

Run the Windows memory checks against an idle instance. Each samples the combined working set of the HTTP server and its child processes, plus free memory for the whole system and first GPU. Results go to `tmp/memory-draw.jsonl` and `tmp/memory-slide.jsonl`. Use a fresh prompt such as `tests.profile_inference slide --topic "How solar panels generate electricity"` when the default scene is already cached. A cache hit cannot measure active image generation.

Browser checks require a running instance. The illustrated test uses 27B and Krea2 for one spotlight section. Add `--replay` to reuse its text files in `tmp/`. The full classroom tests generate ten sections and can take an hour or more on 27B. For a cold-slot measurement, restart with `.\run.cmd --cold` before the benchmark. This skips snapshot restore, warmup and saving. Subsequent runs can hit the plan cache on every request.
