# Which whiteboard design fits local Qwen?

I reviewed [OpenMAIC at 7ad3f80](https://github.com/THU-MAIC/OpenMAIC/commit/7ad3f80d59420e0731bfa149bfdf73f42cfc9ae7), [Excalidraw](https://github.com/excalidraw/excalidraw) and [tldraw](https://github.com/tldraw/tldraw). The choice depends on who controls the board, what has to survive interruptions, and how much a local model must generate. This is a source review. The timing measurements below cover Whitescroll alone.

## How local models can generate graphics

For a board that needs to preserve numbers and connections, the most useful division of work is for a language model to describe the content and a local renderer to place it. These are documented approaches to local rendering, without a ranking by popularity.

| Task | Common interface | Fit for Whitescroll |
| --- | --- | --- |
| Extract data from an instruction | [llama.cpp grammars](https://github.com/ggml-org/llama.cpp/blob/master/grammars/README.md) and [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs) constrain the shape of JSON responses. | Qwen uses a grammar and hosted models get the same examples. The server checks the result. Schema checks cannot establish that the model copied every measurement correctly. |
| Draw a chart | [Vega-Lite](https://vega.github.io/vega-lite/) describes how fields map to marks. Its compiler produces scales and axes. | Whitescroll accepts x and y values. The local module calculates scales, labels and positions, with a zero baseline for bars. |
| Draw a directed graph | [Graphviz dot](https://graphviz.org/docs/layouts/dot/) lays out directed edges in layers. [Mermaid CLI](https://github.com/mermaid-js/mermaid-cli) turns diagram definitions into SVG, PNG or PDF. | A small graph can use the board's own nodes and attached links. Whitescroll assigns one layer after all predecessors and uses a circle for cycles. Complex graphs may need manual adjustment to separate crossing lines. |
| Paint an illustration | [ComfyUI](https://docs.comfy.org/development/comfyui-server/comms_routes) queues a workflow at `/prompt`. [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp/blob/master/examples/server/README.md) offers native and compatible image APIs. | Krea2 remains available for pictorial scenes. A workflow in ComfyUI describes model operations. The graph supplied to Whitescroll describes the information to display. |

The [graphic API](docs/guide.md#charts-and-directed-graphs) uses the existing model adapters and a small Python renderer. Supplying graph data bypasses text generation even with an API provider selected. The result includes a portable SVG and the native drawing elements the board needs for editing. There is no new rendering service or package to install.

## OpenMAIC in detail

| Design | Advantage | Cost for this use case |
| --- | --- | --- |
| [Native whiteboard tools](https://github.com/THU-MAIC/OpenMAIC/blob/7ad3f80d59420e0731bfa149bfdf73f42cfc9ae7/lib/chat/pi/tools/native-whiteboard.ts#L736) and [runtime validation](https://github.com/THU-MAIC/OpenMAIC/blob/7ad3f80d59420e0731bfa149bfdf73f42cfc9ae7/lib/whiteboard/runtime/validate.ts#L479) | A teacher can read the board, draw text, shapes, tables, charts, LaTeX, lines and code, and edit code at line level. Typed operations let the runtime reject invalid requests. | Each type has argument and rendering rules. Asking a small local model for coordinates, element IDs and detailed styles would spend more output tokens and require more layout checks. |
| [Observed sequence tracking](https://github.com/THU-MAIC/OpenMAIC/blob/7ad3f80d59420e0731bfa149bfdf73f42cfc9ae7/lib/chat/pi/whiteboard-observation.ts) and [append logic](https://github.com/THU-MAIC/OpenMAIC/blob/7ad3f80d59420e0731bfa149bfdf73f42cfc9ae7/lib/whiteboard/runtime/store.ts#L234) | A stale write can be rejected. An identical retry is recognized by operation identity and digest. A second call in a reply can build on the first. | Coordination among a learner, a stage, a storage lock and a session adds integration work for a single-user editor. |
| [Record replay](https://github.com/THU-MAIC/OpenMAIC/blob/7ad3f80d59420e0731bfa149bfdf73f42cfc9ae7/lib/whiteboard/runtime/fold.ts#L208) and [session reads](https://github.com/THU-MAIC/OpenMAIC/blob/7ad3f80d59420e0731bfa149bfdf73f42cfc9ae7/lib/whiteboard/runtime/store.ts#L195) | The runtime can reconstruct the board, check payloads and reconcile a write after an uncertain response. | The successful append path reads and folds the record list before and after appending. Work grows with history. I would keep pointer samples off that path and commit a finished stroke once. This is an observation about the code path, not a measured slowdown. |
| [Canvas and slide rendering](https://github.com/THU-MAIC/OpenMAIC/blob/7ad3f80d59420e0731bfa149bfdf73f42cfc9ae7/components/whiteboard/whiteboard-canvas.tsx#L552) | The board shares the lesson's theme and resolved media. The canvas supports pinch, cursor-centered zoom and memoized element rendering. | Extracting the component would also bring scene context, stores, slide elements, theme and media resolution. A bounded slide viewport is less convenient for sketches extending in all directions. |
| [History snapshots](https://github.com/THU-MAIC/OpenMAIC/blob/7ad3f80d59420e0731bfa149bfdf73f42cfc9ae7/lib/store/whiteboard-history.ts#L36) and [layout scoring](https://github.com/THU-MAIC/OpenMAIC/blob/7ad3f80d59420e0731bfa149bfdf73f42cfc9ae7/eval/whiteboard-layout/scorer.ts) | Deduplicated snapshots give users a route back from clears. Readability, collisions and rendering can be checked on screenshots. | The separate in-memory history deep-copies elements and caps snapshots at 20. The visual scorer needs a configured model and adds inference work if placed in the interactive loop. |

### What the OpenMAIC content checklists cover

The [course-content checklist](https://github.com/THU-MAIC/OpenMAIC/blob/7ad3f80d59420e0731bfa149bfdf73f42cfc9ae7/lib/pbl/v3/TEACHING-GUIDANCE.md#L121-L158) covers specific project courses, their prerequisites, learner outcomes and evidence. For general lessons, the [slide instructions](https://github.com/THU-MAIC/OpenMAIC/blob/7ad3f80d59420e0731bfa149bfdf73f42cfc9ae7/packages/@openmaic/generation/templates/slide-content/system.md#L5-L22) separate concise visual cues from the longer spoken explanation.

| Source | Application in Whitescroll |
| --- | --- |
| [Pre-output checklist](https://github.com/THU-MAIC/OpenMAIC/blob/7ad3f80d59420e0731bfa149bfdf73f42cfc9ae7/packages/@openmaic/generation/templates/slide-content/system.md#L892-L933) | Qwen chooses a short label, a fact and an optional catalog ID. The grammar restricts those IDs. The renderer sizes text, keeps images clear of cards and headings, and preserves aspect ratios. |
| [Image planning](https://github.com/THU-MAIC/OpenMAIC/blob/7ad3f80d59420e0731bfa149bfdf73f42cfc9ae7/packages/@openmaic/generation/snippets/image-instructions.md#L1-L14) | Reuse local graphics wherever they fit. Vary the scene across the class, for example a cutaway for a mechanism, a matched pair for comparison or a close-up for a prediction. Identical Krea2 requests share a cached PNG. |
| [Generated image placement](https://github.com/THU-MAIC/OpenMAIC/blob/7ad3f80d59420e0731bfa149bfdf73f42cfc9ae7/packages/@openmaic/generation/snippets/slide-generated-image-instructions.md#L1-L10) | Reserve a square for the actual Krea2 image with 34–36 board units between image and neighboring cards. Draw labels separately so they stay editable and legible. |

Using six illustrations by default is a local choice. The other four pages rely on the vocabulary table, misconception comparison, practice diagram and review cards. Local generation adds time and a generated illustration can misrepresent details. Check important facts and diagrams before teaching.

## Other GitHub options

| Project | Strong fit | Trade-off |
| --- | --- | --- |
| [Excalidraw editor](https://github.com/excalidraw/excalidraw#features) | Freehand editing, bound arrows, reusable shapes, Mermaid import, open drawing files and SVG/PNG export. A strong choice if manual diagram editing is the main product. | The embedded editor uses React. The app still needs to turn teaching prompts into scene elements, decide placement, validate changes and handle local inference. |
| [tldraw SDK](https://github.com/tldraw/tldraw#readme) | Custom shape behavior, editor APIs, AI integrations and self-hostable multiplayer sync. A strong choice if many people will edit together. | It adds a React SDK and its record model. The [published licensing terms](https://tldraw.dev/community/license) require a valid key for production, which matters before distributing an app. |

## Decision for Whitescroll

OpenMAIC [plans the course before rendering scenes](https://github.com/THU-MAIC/OpenMAIC/blob/main/lib/server/generation/steps/outline.ts) and [provides the teacher with the current scene and board state](https://github.com/THU-MAIC/OpenMAIC/blob/main/lib/orchestration/summarizers/state-context.ts). Whitescroll adapts both ideas to a continuous scroll. Each of ten sections has its own editable SVG surface, notes and a self-check. As a new section arrives, earlier surfaces stay in place. A question uses the active section at submission time, the class outline and recent conversation. Replies appear in class chat and leave the drawings intact.

Use a small standalone SVG editor. Keep OpenMAIC's separation of model intent from validated board changes. Reduce the model's task to a layout, a title and short label/fact pairs. Lean determines template geometry. The browser handles live connector routing, history and drawing. An arriving plan can fill an unchanged empty page or append a new one. A page that changed while the model was busy stays in view. This avoids overwriting user work but offers less expressive power than OpenMAIC's code, formula and chart tools.

The browser and MCP share eight diagram templates, 50 vector illustrations and the diagram schema. Catalog reads, template insertion and keyword matching need no model call. MCP uses the same inference process as the browser. Adding a new template means updating the catalog and its deterministic renderer together.

## Lean 4 for directed graphs

[DirectedGraph.lean](src/lean/DirectedGraph.lean) proves that the closure of a finite directed graph with valid endpoints detects exactly the nonempty walks. A vertex can reach itself only via a cycle. This distinction matters for a retry, where the branch that exits must have no route back to the same decision. The same Boolean expressions generate [the Python predicates](src/lean/generated/graph_rules.py) used by the [graph renderer](src/drawing/graphics.py). The [Lean runtime](docs/lean-runtime.md) computes reachability directly when enabled. Portable mode uses the generated predicates.

In automatic Draw and ordinary board Chat the model chooses the operation in its response. For a physical network the model can describe all complete routes and name the blocked node IDs. Whitescroll expands consecutive pairs into a single directed relation and checks the structure before rendering. The renderer ignores prose when deciding which links carry flow.

The proof covers the mathematical operations. In particular, `active_spec` characterizes an active edge by an open walk up to its source and another from its target to the outlet, allowing the edge to start at the inlet or finish at the outlet. The Python emitter, model interpretation, choice of required checks and final screen geometry are separate responsibilities. The renderer checks the projected link indices, directions and labels against the source relation.

For release testing, compare closure to an independent graph search on all 4,096 loop-free directed graphs on four vertices. Repeat with excluded intermediate vertices. Check that a simple cycle fails `retry`, a shortcut through the other arm fails `parallel`, and two imports of a valid [review graph](README.md#reuse-from-an-mcp-client) preserve the path while using different IDs. Block each branch separately and then block both. No arrow should survive on a route that cannot reach the outlet.

## Lean 4 for whiteboard layout

[BoardLayout.lean](src/lean/BoardLayout.lean) generates the rectangles and connector endpoints for all eight diagram templates. The [browser](web/board/scene.js) ships with that table and uses it for Draw, library templates, pasted plans, class pages, previews and explicit rearrangement. Each entry has a layout name, card count and mode. The 86 entries cover 35 ordinary layouts, 16 variants with a title icon and 35 with an illustration. Waiting for a PNG and displaying it use the same reserved square.

Lean represents boxes in signed half-units and connector anchors in quarter-units. Its [`decide` tactic](https://lean-lang.org/doc/reference/latest/Type-Classes/Basic-Classes/) checks the card count, required square art, positive dimensions, containment, clearance and link direction for every entry. The frame is 1050 × 640 board units with at least 5 units between rectangles. Standard flowcharts keep a 1050 × 600 frame and 14-unit clearance. They read right across the first row, down at the turn and left across the second row. Illustrated flows run down. Timelines advance right or down, cycles run clockwise in screen coordinates and mind maps have spokes without arrowheads.

Chrome compares the slots, rendered link angles, arrowheads, previews and pending pictures with the catalogue and the planner's accepted counts. Once a user moves a card, the browser routes its links from the new positions. Lean checks the arrangement on creation and explicit reflow. Text metrics, freehand marks and subsequent edits remain browser concerns.

### Repairs on an existing board

[BoardRepair.lean](src/lean/BoardRepair.lean) uses the same containment and separation formulas for a checker over signed integers and for the two browser predicates. For every list of input rows, `Repair.correct` proves that acceptance is equivalent to satisfying the bounds and clearance in each row. The browser rounds obstacles outward and the canvas inward at 1024 ticks per board unit. It rechecks the final translated coordinates. Lean can replay the rows independently. The theorem assumes the supplied obstacle lists and coordinates. It does not prove the search complete, the selected movement minimal, or text readable.

The local browser tests use ten synthetic scenes. Eight reconstruct classroom failures or controls from descriptions. Two exercise font fitting and joint displacement of two labels. In one additional UI regression a note intersected a flowchart card over 29,000 square board units. Moving only that note left by 234.5 eliminated the intersection. Undo restored the original objects. On 200 seeded 12 × 12 integer grids with one movable rectangle, the repair cost or failure matched exhaustive search. These observations concern the implementation and reference calls.

For a model comparison, keep the starting scene, instruction, available context, retry limit and scoring rules fixed across runs. Compare DS Flash with free coordinates (A), templates (B), object and relation tools (C) and verified repair (D). Give a stronger model free coordinates (E) and verified repair (F). Record successful edits, content and ID preservation, changes outside the requested set, relation failures, avoidable refusals, correct refusals, displacement, latency and tokens separately. Use D versus F to compare models with equal tools and C versus D to measure the effect of adding repair. The current trace evaluator accepts a single MCP edit per scene. Equivalent scoring for free-coordinate and template outputs and live model comparisons remain open.

### Friction on a 30° ramp

A previous live lesson gave inconsistent acceleration values and a generated PNG misplaced the force arrows. [Incline.lean](src/lean/Incline.lean) generates the equations, sign convention, direction axes and length scale for the built-in calculator and the shared [model drawing code](src/drawing/vectors.py). Both read decimal strings into scaled integers. The local calculator uses `BigInt` and runs without a model. The calculation assumes sliding contact and kinetic friction, with downhill positive. It does not predict when a stationary block will start moving.

Lean bounds cos 30° between adjacent multiples of 10⁻¹⁴⁴ by squaring the endpoints. Each force and acceleration is affine in this cosine for fixed inputs. The browser accepts a reading only when both endpoints agree on its sign and rounded magnitude. It rounds once to hundredths with ties away from zero. Signs come from the unrounded numerators. For instance, μₖ values 0.577350269189625764 and 0.577350269189625765 give opposite acceleration directions for a block sliding downhill. Lean checks this reversal even though both results round to zero. The board shows a nonzero magnitude below the rounding threshold as <0.01.

The drawing uses the same cosine bounds for a tangent with 12 decimal places. Lean checks that the normal is perpendicular, weight points down and friction opposes motion. Both diagrams scale the largest force to 148 units, using a common denominator for all five forces. Arrow length uses the unrounded magnitude. Zero forces and lengths below 10⁻⁹ board units omit the arrow. A nonzero reading still carries its direction in the card. The proofs cover the equations' reference cases, cosine bounds and vector geometry. The JavaScript and Python runtimes, SVG rendering and arbitrary model-generated answers are outside the proof.

The server recognizes a sliding block on a 30° incline in ordinary class requests. For the opening and first calculation it sends the computed values to the selected tutor, then binds each card, spoken step and diagram to the same values before streaming. This keeps a guessed coordinate or generated picture out of the preview. The provider supplies the remaining lesson material. The class retains its usual one request per slide.

For general measured vectors the server projects length and angle onto SVG coordinates, checks magnitude, alignment and canvas bounds, then emits an editable arrow. The local grammar can bind explicit color, length and bearing clauses to a shared origin. The shared reader enforces the same bindings for remote models. This addresses a live Qwen 4B test where the model copied the correct lengths but drew a 30° vector for “up” and a downward arrow for “left”. Unrecognized wording, ordinary endpoint-based connectors, generated pictures and free edits have no such semantic guarantee.

See [development and checks](docs/guide.md#development-and-checks) for regeneration and verification commands.

## SSD access and MFlashKV

The project lives on the D: SATA SSD. Krea2 streams its model files from the E: NVMe SSD. Both remain ordinary mounted Windows volumes. The RTX 3070 reports CUDA capability 8.6.

[MiniMax's MFlashKV repository](https://github.com/MiniMax-AI/MFlashKV#build) documents a Linux CUDA path targeting Hopper or newer GPUs. Its storage target takes exclusive ownership of an NVMe controller. This machine runs Windows and uses both drives for ordinary files. The [MFlashKV paper](https://arxiv.org/abs/2612.09588) also relies on a trained attention mechanism to select blocks ahead of use. Qwen's multi-token prediction head serves a different purpose.

Whitescroll uses [llama.cpp slot save and restore](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md#post-slotsid_slotactionrestore-restore-the-prompt-cache-of-the-specified-slot-from-a-file) to swap complete, fixed instruction prefixes at task boundaries. The live conversation still fits within one 4,096-token slot. This preserves local file access without installing a storage driver. It does not provide MFlashKV's per-layer sparse block fetches or increase the model context length.

In a live 27B Q4 run with four GPU layers, the three snapshot files totaled 1,457,249,364 bytes (1.36 GiB). The switch to slides took 324 ms, chat took 365 ms, and Draw took 339 ms. These are application restore times, including Windows file caching. They do not measure raw SSD bandwidth. The repeated Draw request returned in 3.2 ms from the in-memory result cache and left the restore count unchanged.

On the same wind-turbine request, the heading appeared after 8.7 s with the slide prefix, compared with 19.8 s on the previous run. The full slide took 99.3 s versus 105.7 s. The output wording and image changed between runs. The full-slide timings include generation work that the prefix cache cannot eliminate.

## Measurements on this machine

### 27B on an 8 GiB RTX 3070

The Windows host has a Ryzen 7 3700X and 64 GiB of RAM. The memory target for deployment is 32 GiB. The figures below are sampled working sets and free GPU memory on that host. They exclude the browser and other desktop applications from the process total. File caching and paging can differ on a 32 GiB system.

One uncached request per configuration asked for a three-step flow showing how rain forms. Each reused 343 prompt tokens and evaluated 30 more. The local conversion reduced the checkpoint from 27.05 GiB (Q8) to 15.66 GiB (Q4_K_M). The model still has 27B parameters. The smaller weights can change answers.

| Configuration | GPU layers | Generated tokens | Decode tokens/s | First card | Whole response |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original Q8 | 2 | 51 | 0.83 | 32.7 s | 66.4 s |
| Q4 | 8 | 51 | 1.45 | 19.7 s | 38.9 s |
| Q4 with two speculative tokens, isolated worker | 8 | 51 | 3.15 | 11.6 s | 20.4 s |
| Q4 with two speculative tokens, app with image headroom | 5 | 52 | 2.88 | 12.1 s | 22.5 s |

The app reserves more GPU memory for Krea2 than the isolated worker did. The app accepted 30 of 42 proposed tokens on this diagram. Subsequent exact matches returned from memory in 16–25 ms over HTTP. After a restart, llama.cpp restored two context checkpoints and the prediction head's state. Only the empty warmup goes into the startup snapshot.

For the illustrated slide test, the text and image workers ran concurrently. The early Q4 configuration memory-mapped Krea2 and decoded on CPU. It peaked at 29,381 MiB across the server and its children. The final route streamed weights from disk and used GPU tiles for image decoding. Over 112 samples, the peak was **20,042 MiB** with **823 MiB** of free GPU memory at the lowest reading. The two slides had different prompts. This comparison tests resource use across real jobs and does not isolate the effect of any one change.

The final solar energy slide showed its heading at 19.7 s and its first card at 40.8 s. Teaching text finished at 101.1 s and the 576 × 576 image was ready at 105.1 s. The image decoder itself took 0.91 s. These are single-run results. Krea2 can reuse a matching PNG without starting a render, and Qwen's acceptance rate changes across tasks.

After a restart with four layers offloaded, a wind energy slide finished in 105.7 s. The first card arrived at 42.5 s. The peak combined working set was 20,060 MiB and the GPU had at least 801 MiB free across 112 samples. The app used a 2,560 MiB budget for the image worker's managed GPU buffers, CPU text encoding and tiled GPU decoding. Neither test imposed a hard limit on Windows memory.

### Earlier 4B measurements

One sequential run used the RTX 3070 (8 GiB), Qwen3-VL 4B Instruct Q4_K_M, llama.cpp build 12000, 26 GPU layers and one 4,096-token slot. I used `run.cmd --cold` to skip the optional one-token startup prefill, then ran `tests/benchmark.py` after model load. Both requests forced the flow layout.

| Request | Cached / newly processed input tokens | Prompt evaluation | First complete card | Wall time |
| --- | ---: | ---: | ---: | ---: |
| Show how rain forms in three steps | 0 / 297 | 586 ms | 1.86 s | 3.79 s |
| Change rain to snow | 285 / 12 | 201 ms | 1.58 s | 3.10 s |
| Repeat the snow request | No inference | — | Entire result returned | 3.4 ms |

Wall time includes the localhost request through the final validated plan. First card is measured at the server. These figures exclude loading weights and browser paint. The second request also generated fewer tokens (52 versus 59), so the change in total time cannot all be attributed to KV reuse. GPU availability fluctuated during development. The table reports a single run.

With startup prefill enabled and 24 GPU layers available in another run, the first request reused 277 input tokens and evaluated 20. Rain took 4.27 s, snow 3.65 s and the repeat 7.3 ms. Prefill moves some work into startup. Changes in offload and concurrent GPU load can outweigh that saving.

- **Prefix KV reuse** reduces prompt processing. A fixed instruction block and stable field order precede changing page text and the user's question. The server uses one slot with [llama.cpp prompt caching](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) and Q8_0 K/V. The 256 MiB prompt-cache setting does not cap total RAM or VRAM.
- **Startup snapshot** saves only the shared warmup request under `caches/kv/`. In a restart test, llama.cpp restored 289 tokens and reused 277 on the first flow request. The resource library in `caches/resources/` is maintained separately from generated KV state.
- **Exact plan reuse** bypasses decoding. A process-local LRU holds at most 64 validated results keyed by the contract, normalized prompt, layout and context. Restarting clears generated plans and live session state. No tensor files are shared with the 27B model.
- **Short output** reduces decoding work. The [GBNF grammar](https://github.com/ggml-org/llama.cpp/blob/master/grammars/README.md) limits model text and enforces pair boundaries. It prevents a missing quotation mark from absorbing the next card. It cannot check truth. One trial incorrectly described the innermost core as liquid. Review teaching material before using it.
- **Responsiveness** comes from keeping the browser independent of inference. It schedules drawing updates with animation frames, moves the viewport with one SVG transform, and saves after changes. Only one new inference runs at a time. Another uncached request gets a busy message. Large boards and multiple simultaneous users are outside the tested scope.

## Interrupting a lesson on Windows

For the interruption test, I selected **Friction** on the 30° ramp with a 2 kg block sliding downhill, μₖ = 0.20 and g = 9.8 m/s². Each request asked the model to explain the uphill direction in one sentence. All 14 answers got the direction right. The built-in direction shortcut bypasses inference, so these measurements use typed questions with fresh request IDs.

The test used an RTX 3070 with 8 GiB, Windows driver 610.88, llama.cpp build 12000, eight threads and a 4,096-token context. The table shows seconds from a loopback request to first text and to the complete reply. The first request followed model readiness. The other rows give medians of three runs. For the interruption test, slide generation started about 850 ms before the question.

| Situation | Qwen3.8 27B Q4_K_M, first / complete | Qwen3-VL 4B Instruct Q4_K_M, first / complete |
| --- | ---: | ---: |
| First question | 17.703 / 25.047 | 0.422 / 0.610 |
| Warm and idle | 2.640 / 10.156 | 0.094 / 0.297 |
| Generating a slide | 19.500 / 26.907 | 0.172 / 0.360 |

The 27B profile used six GPU layers, two draft tokens, a 640 MiB prompt cache and SSD prefix restore. The 4B profile used 37 layers, no draft tokens, a 256 MiB cache and no SSD restore. The lowest sampled free VRAM was 3,409 MiB and 3,190 MiB respectively. No image generation ran during these trials.

In the continuous 78-second Chrome recording, the 27B server restored its startup prefix and generated a fresh answer to the selected-arrow question. The reply took 38.88 s from submission. The worker spent 26.78 s evaluating the prompt and 9.61 s decoding. Switching the block to uphill reversed friction at 3.39 N and changed downhill acceleration from 3.20 to 6.60 m/s². The browser kept the incorrect prediction visible for comparison, resumed narration and restored the original lesson on undo.

Disconnecting a request cleared the app's busy flag after 766 ms on 27B and 31 ms on 4B. In the worker log, the interval between cancellation and slot release was about 3.43 s and 10 ms respectively. A responsive interface can still leave the next request waiting for inference.

In a separate 27B run with image generation and SSD restore disabled, lowering the GPU reserve from 4,700 to 3,200 MiB allowed 12 layers instead of six. Median time to the first sentence fell from 10.44 to 9.25 s when idle and from 35.08 to 34.83 s during a slide. Minimum sampled free VRAM fell from 3,742 to 2,257 MiB. With three samples per condition and little change during slides, keep the default reserve for regular lessons.

Use 4B for a faster live demonstration and check its arithmetic. In the algebra lesson it initially gave 0 for the minimum after adding 4 alone. After including the original vertex and both possible shifts in the selection context, it gave 3 for +4 alone and −5 for −4 alone. Both models resumed the interrupted second line. Across four interruptions, the browser stopped Kokoro audio within 3 ms and restarted cached audio within 10 ms. These timings measure Web Audio events and exclude speaker latency.
