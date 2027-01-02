# Whitescroll MCP reference

[Overview](../README.md) · [Lean operation reference](lean-operations.md) · [Full guide](guide.md) · [中文调用示例](mcp.zh-CN.md)

Run commands from the repository root. The local examples work without a model. For a live class or shared board, [start the app](guide.md#set-up-the-full-app) first.

| Task | Start here |
| --- | --- |
| Connect a client | [Setup](#setup) · [Tools and resources](#tools-and-resources) · [Protocol examples](#protocol-examples) |
| Work on a live board | [Edit a section](#editing-a-shared-section) · [Switch models](#switching-models) · [Generate a lesson](#lessons-and-follow-ups) |
| Check a calculation | [Arithmetic](#arithmetic-and-plots) · [Exact formulas](#lean-subject-library) · [Numerical estimates](#python-subject-library) · [Measurements](#science-and-measured-objects) |
| Draw and label | [Geometry](#measured-diagrams) · [Shadows](#shadow-diagrams) · [Networks](#networks-and-routes) · [Circuits](#circuit-diagrams) · [Text](#text-annotations) |
| Review a result | [Reading checks](#reading-checks) · [Linear proofs](#linear-proofs-and-calculations) · [Board layout](layout-audit.md) |

## Setup

Start the stdio adapter with `python -B -m src.mcp_stdio` or `.\run.cmd mcp`. Read `whitescroll://layout/flow` and call `validate_diagram` to try a model-free round trip. To edit a shared board, first call `wb_get_scene` for the current object IDs and revision.

[mcp.example.json](../mcp.example.json) starts `run.cmd mcp` with the same machine settings. If you move the checkout, update the absolute launcher path in your MCP client. Pass the same profile and web port overrides to the adapter and server. The adapter uses [MCP stdio](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio). To let local clients read and change one section, open its title and select **Allow MCP edits**. Sharing is off by default. The browser executes authorized MCP calls immediately. Click **MCP ×**, change sections or close the tab to end sharing. Use one sharing tab per server.

### Try a local call

For one-off calls from the project root, `python -B -m src.mcp` starts a local stdio session, runs one command and prints JSON. These PowerShell examples work without an inference server.

```powershell
python -B -m src.mcp tools
python -B -m src.mcp tools render_algebra
python -B -m src.mcp resources
python -B -m src.mcp resources whitescroll://schema/operands
'{"op":"intercepts","title":"Crossings","args":{"a":4,"b":3,"c":2,"xName":"U","yName":"V","drawLine":true}}' | python -B -m src.mcp call render_algebra
```

Use `python -B -m src.mcp call render_derived_chart tmp/arguments.json` for a UTF-8 file containing just the argument object. Add `--legacy` before the subcommand to use the older handshake. A protocol or tool error goes to stderr and exits with a nonzero status. Server-backed commands still require the running app and may use its selected model.

The [tool registry](../src/mcp_tools.py) binds names and descriptions to handlers. [Shared constructors](../src/mcp/core.py), [drawing and calculation schemas](../src/mcp/visual.py) and [independent reading checks](../src/mcp/readings.py) supply the contracts used by both model adapters and stdio.

## Tools and resources

Use `tools/list` to discover the [tools and their schemas](https://modelcontextprotocol.io/specification/2026-07-28/server/tools). Call them with `tools/call`. The same arguments work across local and hosted models. Text generation uses the running server's default provider, independently of the browser selection. A cloud provider can receive the supplied prompts, class material and conversation history. Use `get_status` to check the provider first.

| Tool | Use |
| --- | --- |
| `request_clarification` | [Validate a clarification question](#planning-and-freehand-sketches) without changing the board. |

| `render_derived_chart` | [Calculate bar heights](#category-references) from given values and references to other categories. |

| `plan_diagram` | Supply a `prompt` and optional `layout` and `context`. With auto layout, `visuals: true` allows a card plan, an editable `title` and `drawing`, a validated `graphic` or an `image: true` suggestion. Auto cards can include an optional `art` ID and a parallel `icons` array of library IDs or `-`. The default remains cards. |
| `validate_diagram` | Pass the diagram's `layout`, `title` and `items` directly. Works offline. |
| `plan_outline` | Supply `topic` and `level` for ten headings in `outline`. The topic limit is 600 Unicode code points across outline, lesson and tutor calls. Preserve the full text, including whitespace, across calls. |
| `generate_lesson` | Supply `topic`, `level`, zero-based `index` and `outline`. Start with `[]` and append each returned `plan.title`, or pass a complete outline. For an automatic length, send `slide_count: "auto"` on slide zero and reuse the returned count. Use `svg: true` with `images: "none"` to request optional `drawing` strokes in a 400 × 400 square with the origin at the top left. Add `guided: true` and `sceneVersion: 1` to request steps with stable IDs. Pass the previous page’s optional `study` unchanged as `priorStudy` on the next SVG request. For full continuity include `stepHistory` as shown below. |
| `ask_tutor` | Supply `topic`, `level`, `page` and `question`. Optional `board: true` allows a sketch. Add `visuals: true` to let the model choose a private sketch, a calculated plot or a graph or image proposal. An optional `rampMotion` of `up` or `down` enables direction proposals on a ramp lesson. |
| `render_relationships` | Supply a `network`, `flow` or `circuit` operation with its title and arguments. The tool validates typed links or complete routes and renders them offline. Declared split and merge IDs must have at least two distinct outgoing and incoming neighbors respectively. |
| `render_shadow` | Supply a [point or extended light, blocker and receiver](#shadow-diagrams). The tool calculates the rays and returns an editable drawing offline. |
| `render_geometry` | Pass a [measured diagram](#measured-diagrams) as `op`, `title` and `args`. The tool computes the drawing locally. |
| `render_plot` | Choose `chart`, `wave`, `square`, `rotary`, `secant` or `vectors`. Charts return a graphic. Other plots return editable marks. |
| `calculate` | Calculate ordered [arithmetic steps](#arithmetic-and-plots) with exact rational intermediates. |
| `solve_sampling` | Compute [uniform](#uniform-draws) and [weighted draws](#weighted-draws) from disjoint groups or consecutive integer labels. |
| `solve_science` | Calculate a [science or algebra problem](#science-and-measured-objects) from quantities in specified units. |
| `measure_study` | Read a measured object or preview a change with synchronized diagram and narration cues. |
| `compose_board` | Validate an image suggestion, message sequence, text annotation or free sketch. |
| `validate_sketch` | Check numbered sketch references and spatial relations or an ordered set of hanging chains and a pivot. |
| `validate_sources` | Check complete source passages or identify what carries the requested marks, including network nodes, suspended objects and spatial drawings. |
| `compose_cards` | Validate Draw cards with a layout and label/detail pairs. |
| `explain_theorem` | Explain a [theorem, open conjecture or deduction from given premises](#theorem-explanations) in six board cards and a longer answer. |
| `compose_reply` | Validate a conversational answer or propose a direction change for a ramp. |
| `render_graphic` | Supply [graph JSON](guide.md#charts-and-directed-graphs) with optional edge labels, paths, blockages and checks for offline SVG and editable marks. Any instruction uses the server's default text model. Pasted graph data stays local. |
| `generate_illustration` | Supply a `scene` and optional `engine`. `imagegen` sends the scene to OpenAI. `krea2` renders locally. Omitting the engine prefers ImageGen when configured. |
| `illustration_status` | Pass the returned `id` to check progress. Once ready, read the returned `uri` with `resources/read`. |
| `get_status` | Send empty arguments for provider, model and renderer readiness. |
| `wb_get_scene` | Send `{}` to read the shared page, current revision, canvas and editable objects. Rendered text reports bounds, minimum font size in board units and overflow. Optional `render.view` gives the minimum visible font size in CSS pixels and a line overlap score from 0 to 1. |
| `wb_move` | Translate `target` by `dx` and `dy`. Positive y points down. |
| `wb_move_group` | Move a non-link `target` and optional extra non-link objects in `members`. Omit `members` to follow explicit dependents recursively by default. Links track their endpoints automatically. Setting `preserveRelations` to false requires naming any necessary dependents yourself. |
| `wb_resize` | Set absolute `width` and `height`, keeping the top left fixed. Fixed-size objects reject unsupported changes. |
| `wb_update_text` | Set `text` on an editable target. Omit `detail` to preserve it. Text edits and resizes on supported labels and cards reject unreadable fits below 12 board units. |
| `wb_connect` | Connect object IDs `a` and `b`. Set `arrow` to false for an undirected line. |
| `wb_reverse` | Reverse a directed link or a free arrow by its own `target` ID. Preserve its identity, label and style. A link with a reverse connection, a wire, an undirected line or an anchored arrow cannot be reversed. |
| `wb_delete` | Delete `target`, remove its incident links and detach surviving dependents. |
| `wb_relate` | Set `relation` on `target` relative to `other`. Omit `other` for `locked`. Set `enabled` to false to remove the relation. |
| `wb_repair_layout` | Pass 1–24 IDs in `movable`, optional disjoint `locked` IDs, `canvas` and `constraints`. Unlisted objects stay put. Links follow their endpoints. Listing a link in `locked` preserves its path during this repair. |
| `wb_place_relative` | Place one `target` on a given `side` of an `anchor`. Choose `above`, `below`, `left` or `right`. Optional arguments are `align`, `gap`, `canvas` and `revision`. |

The [resource catalog](https://modelcontextprotocol.io/specification/2026-07-28/server/resources) works when the web server is stopped.

- `resources/list` discovers the built-in JSON entries and cached images. `resources/read` accepts a catalog URI. A client connected to this local adapter can read PNG blobs via `whitescroll://imagegen/<id>` and `whitescroll://krea2/<id>`. Image prompts are excluded from the catalog.
- `whitescroll://layout/flow` returns an example plan. The other layout IDs are `map`, `cycle`, `compare`, `spotlight`, `table`, `timeline` and `recall`. `whitescroll://schema/diagram` returns the common JSON schema. The app also enforces text lengths and layout-specific card counts.
- `whitescroll://art/plant` and the other illustrations provide name, group, search tags, width, height and SVG markup for reuse.
- `whitescroll://schema/graphic` describes the arguments for `render_graphic`. Paste its result's `graph` field into **Library → Resources → + Graph**.
- `whitescroll://schema/scene` describes the board snapshot. Only a live `wb_get_scene` call reads shared content. An MCP client can forward the result to its chosen model.

## Protocol examples

For [MCP 2026-07-28](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning), include version and client capabilities in each request. Discovery is optional. Send one JSON object per line.

```jsonl
{"jsonrpc":"2.0","id":1,"method":"server/discover","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}}}}
{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}}}}
{"jsonrpc":"2.0","id":11,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"generate_lesson","arguments":{"topic":"Forest canopy","level":"Beginner","index":0,"outline":[],"slide_count":"auto","svg":true,"images":"none","guided":true,"sceneVersion":1}}}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"plan_diagram","arguments":{"prompt":"Explain the stages of germination","layout":"flow"}}}
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"ask_tutor","arguments":{"topic":"Waves","level":"Beginner","page":"Frequency","question":"Plot a low frequency sine wave","board":true}}}
{"jsonrpc":"2.0","id":13,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"ask_tutor","arguments":{"topic":"Vectors","level":"Intermediate","page":"Angles","question":"Draw an arrow of length 87.5 at 30 degrees","board":true}}}
{"jsonrpc":"2.0","id":7,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"render_graphic","arguments":{"graph":{"points":[["A",3],["B",6]],"type":"bar","color":"green"}}}}
{"jsonrpc":"2.0","id":9,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"generate_illustration","arguments":{"scene":"Sea turtle above a coral reef","engine":"imagegen"}}}
{"jsonrpc":"2.0","id":10,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"render_graphic","arguments":{"instruction":"Draw a bar chart of apples 8, pears 3 and plums 6."}}}
```

Clients using [the earlier handshake](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle) send `initialize`, wait for the negotiated version, then send `notifications/initialized`. The adapter supports revisions 2025-11-25, 2025-06-18, 2025-03-26 and 2024-11-05. After initialization, send the same tool requests without version metadata.

```jsonl
{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"plan_diagram","arguments":{"prompt":"Explain the stages of germination","layout":"flow"}}}
{"jsonrpc":"2.0","id":12,"method":"tools/call","params":{"name":"generate_lesson","arguments":{"topic":"Forest canopy","level":"Beginner","index":0,"outline":[],"slide_count":"auto","svg":true,"images":"none","guided":true,"sceneVersion":1}}}
{"jsonrpc":"2.0","id":6,"method":"tools/call","params":{"name":"ask_tutor","arguments":{"topic":"Waves","level":"Beginner","page":"Frequency","question":"Plot a low frequency sine wave","board":true}}}
{"jsonrpc":"2.0","id":13,"method":"tools/call","params":{"name":"ask_tutor","arguments":{"topic":"Vectors","level":"Intermediate","page":"Angles","question":"Draw an arrow of length 87.5 at 30 degrees","board":true}}}
{"jsonrpc":"2.0","id":8,"method":"tools/call","params":{"name":"render_graphic","arguments":{"graph":{"points":[["A",3],["B",6]],"type":"bar","color":"green"}}}}
{"jsonrpc":"2.0","id":9,"method":"tools/call","params":{"name":"generate_illustration","arguments":{"scene":"Sea turtle above a coral reef","engine":"imagegen"}}}
{"jsonrpc":"2.0","id":10,"method":"tools/call","params":{"name":"render_graphic","arguments":{"instruction":"Draw a bar chart of apples 8, pears 3 and plums 6."}}}
```

### Lesson history

For an ordinary guided continuation, `generate_lesson` accepts `priorQuestions` alongside `stepHistory`. Use `guided: true` and `sceneVersion: 1` with SVG off. The MCP adapter sets sequential mode. Supply one nonempty public quiz question of at most 250 characters per completed page in order. The length of both arrays must equal the zero-based `index`. Omit the field on the opening page, for SVG lessons and when complete quiz history is unavailable. Keep answers and private notes out of this field.

The opening page carries the requested calculation. With both histories, a later ordinary page develops a new explanation, prediction or application. The recorded questions help detect repetition and cannot authorize additional inputs or results. A rejected section leaves the last completed page intact. Retry the same index with unchanged history. Omitting the field preserves the older per-page contract.

The browser includes every committed guided step from the current class when stable step IDs are available. MCP clients can do the same by supplying `stepHistory` on each continuation. For example, after a first page with two spoken steps and no marks, the next call could use these arguments.

```json
{"topic":"Forest canopy","level":"Beginner","index":1,"outline":["Layers of a forest"],"slide_count":4,"svg":true,"images":"none","guided":true,"sceneVersion":1,"stepHistory":[{"steps":[{"stepId":"1.1","strokes":0,"cue":"Light at the treetops"},{"stepId":"1.2","strokes":0,"cue":"Shade beneath the canopy"}]}]}
```

For `generate_lesson` and `ask_tutor`, send committed steps from the current lesson in playback order. Omit `stepHistory` for legacy lessons without stable IDs.

- Copy the original `stepId` and cumulative `strokes` for each step. Use the public card label or a spoken excerpt of up to **210 Unicode code points** for `cue`.
- Include each page’s returned `study` alongside `steps` when present. Pass the immediately preceding page’s study as `priorStudy`.
- When generating a new page, send exactly `index` previous pages. Exclude answers, future pages, inserted boards, chat, edits and draft steps.
- For guided non-SVG lesson generation, include `priorQuestions` with one public quiz question per preceding page. The MCP adapter supplies `sequential` internally.

The server summarizes the steps in playback order within a fixed byte budget. It rebuilds quadratic point names, active connections, blocked nodes, sentence spans and arrows from the supplied diagram data. For a quadratic study it replaces earlier headings and prose excerpts with calculated slopes, vertical intercepts and distances from the anchor. It retains the assigned heading and future outline.

When the model chooses an approach to the tangent, Whitescroll starts at the proposed moving point and halves the horizontal gap twice. The returned `study` uses the normal `secant` format with the three sample coordinates and a tangent. Explicit comparisons keep their own coordinates. On a worked timeline with one sample per spoken card, the server computes the fraction and slope on each card from the displayed points. The history records whether the samples actually get closer. These checks cannot establish that the model chose the intended inputs or that every spoken sentence is accurate. The summary travels with the existing slide request, including when you select a cloud model.

Check for a JSON-RPC `error` or `result.isError` before using a reply. Successful calls return JSON text in `result.content[0].text` and the same object in `result.structuredContent` from revision 2025-06-18 onward. Paste diagram JSON into **Library → Resources → Paste diagram JSON**. For a layout resource, use `result.contents[0].text`.

## Tool contracts

### Diagram arguments

For chronological exchanges call `compose_board` with `op: "sequence"`. Supply `actors` with two to five distinct names of up to 16 characters. Supply one to five `messages` in time order. Each row is `[senderIndex, recipientIndex, content]`. Indices start at zero, the two participants must differ and content can contain up to 22 characters. Two-party sequences also accept `[senderIndex, content]`. The board places each message below its predecessor. Repeated exchanges keep their own arrows.

For a line chart over named categories call `render_geometry` with `op: "series"`. The categorical form has exactly three arguments.

| Field | Meaning |
| --- | --- |
| `categories` | Two to seven distinct horizontal labels in display order, up to 16 characters each. |
| `lines` | One to three objects with a distinct `name` and a `values` array containing one original number per category. |
| `yLabel` | The vertical quantity as written, up to 24 characters. Use an empty string for an unnamed axis. |

Each line has a separate color. Coincident readings share a numeric label and have a ring for each line. The category and trace limits fit the 64-mark drawing budget. Numeric samples, phases, rates and intersection requests use the existing numeric form.

The independent `validate_operands` contract accepts `reading.exchanges` with named `sender`, `recipient` and `content` fields on each row, or `reading.categoryPlot` with the categorical form above. Each reading requires verbatim `evidence`. Automatic Draw and board Chat confirm these facts against the original request.

For automatically generated card lists, `validate_operands` accepts `reading.itemCount` with verbatim `evidence`. Use an integer from two to six for an exact number of requested entries or `null` if unspecified. The verifier checks the requested size against the number of label and detail pairs. The heading does not count as an entry.

The component reader accepts `reading.cardCuts` for a generated list with a specified size. Each row gives a one-based `row` and exact `label` and `detail` prefixes for the first complete topic. Use an empty list for single-topic entries. A split needs two independent readings of the original rows, unchanged order and a fresh review of the result. The app rejects changed text, missing rows and ambiguous splits. Explicit tool calls keep their supplied card text.

### Text annotations

Independent marks with the same role label share a color. Keep distinct roles separate even if their source text is identical. Each explicit pointer reserves a color before independent roles are assigned. A span owned by one pointer uses that pointer’s color. Repeated independent roles must fit the remaining palette of up to five colors.

Use `compose_board` with `op` set to `annotate`. In `args.lines`, give each original sentence its own `source` and ordered `parts`. Use one line for a sentence or two to compare versions. Give each part a unique ID across both lines. Start with a lowercase letter and use up to seven more lowercase letters or digits.

```json
{
  "op": "annotate",
  "title": "A missing verb",
  "args": {
    "lines": [{
      "source": "I chose red and Jo blue.",
      "parts": [
        {"id":"a","text":"I"}, {"id":"v","text":"chose"},
        {"id":"b","text":"red and Jo"}, {"id":"gap","insert":"chose","between":["b","c"],"copyFrom":"v"},
        {"id":"c","text":"blue."}
      ]
    }],
    "spans": [{"start":"gap","exact":"[chose]","label":"supplied verb"}],
    "pointers": [{"from":"gap","to":"v"}]
  }
}
```

Text parts must cover the source exactly once in order. Copy punctuation and internal spaces exactly. You can omit spaces between parts because Whitescroll reads them from the source. Use `insert` for supplied words. They appear in purple brackets and stay separate from the original sentence in lesson history.

For automatic annotations, `exact` gives the visible span including internal spaces and any insertion brackets. Use `speaker` to name an original text part outside its own quotation, then draw one pointer from that speaker to the quotation’s first part. The Lean attribution rule checks the speaker’s position and both pointer endpoints. An inner speaker can occur inside the outer quotation. The model still has to identify who said each passage.

Give an insertion the two adjacent original IDs in `between`. Use `^` at the start of a line and `$` at its end. A `copyFrom` insertion needs the same word in a separate phrase and an arrow connecting the two occurrences. Direct clients can omit these extra checks.

[Intent.lean](../src/lean/Intent.lean) defines the comparisons for these annotations and for state-preserving transitions. Run `python -B -m src.lean check` from the repository root to check the proofs and generated Python. The model identifies the intended text and relationships. These rules can catch disagreement between declarations and drawing references. A consistent misreading of the original request can still pass.

Use up to 32 parts in total. Each text part can contain up to 32 characters and each insertion up to 24. Supply both arrays, leaving an unused one empty. Include at least one annotation.

For a completeness check, set `args.requirements.spans` and `args.requirements.pointers` to the requested counts. Spaces between text parts come from the original sentence. A whitespace-only part cannot serve as an arrow or bracket endpoint.

On the board, `requirements.example` can require a shared illustration. In `args.example`, give a `count` of 1 to 8 objects, a `subject`, state labels `on` and `off`, and one claim per source line. Each claim gives a `rule` of `all`, `none`, `some` or `notAll`, the `state` it describes (`on` or `off`) and a Boolean `truth`. The renderer shows both states whenever the claims permit it. Contradictory claims produce an error.

- `spans` accepts up to ten brackets with a `start` ID, an optional inclusive `end` ID and a label of up to 18 characters. Brackets must run forward within a line. They can nest or sit side by side.
- `pointers` accepts up to four distinct arrows between different part IDs. Arrows can connect the two versions.

Split crowded examples across steps. When continuing a lesson, keep the same lines and part IDs and send the changed annotations. Older calls using `tokens` still accept zero-based ranges, with `pointers` addressing tokens or `links` addressing spans.

### Uniform draws

Use `integer_draw` for one equally likely draw from consecutive integer labels. Pass the original conditions in source order. The tool enumerates the labels and calls `calculate` to check the probability.

```json
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"solve_sampling","arguments":{"op":"integer_draw","title":"Winning labels","args":{"first":5,"last":16,"conditions":[{"kind":"remainder","divisor":3,"remainder":0},{"kind":"ending","digits":"6"}],"match":"any","language":"en"}}}}
```

Here 6 satisfies both conditions. The eligible labels are 6, 9, 12, 15 and 16, giving 5/12. Alongside `steps`, `results` and `answer`, the tool returns `outcomes` with the complete sorted label lists for each condition in `groups`, the labels meeting at least two conditions in `overlap`, the selected labels in `winners`, the population size in `total` and the reduced `numerator` and `denominator`.

- The inclusive bounds `first` and `last` must lie between 0 and 9999. Use at most 1000 labels and 1 to 4 distinct conditions. Choose `language` as `en` or `zh`.
- For `kind` set to `remainder`, supply a positive `divisor` up to 9999 and a nonnegative `remainder` smaller than it. A zero remainder selects multiples. For `ending`, use a string of 1 to 4 decimal digits in `digits`. Labels have no padding, so `"03"` matches 103 and excludes 3. For `range`, supply inclusive `first` and `last` between 0 and 9999.
- Set `match` to `any`, `all`, `exactlyOne` or `none`. Every qualifying label contributes once regardless of how many conditions it satisfies. Mixed expressions and conditional probabilities are outside this operation. A direct MCP call uses the supplied values unchanged.
- Draw fits up to 12 lines of 48 characters. Lessons have separate card and quiz limits. Oversized displays can be rejected even when the full result is available through MCP.

Call `solve_sampling` with `op` set to `finite_draws`. The list of group sizes partitions one population. Each available item is equally likely on every draw. Groups are numbered from 1 in the supplied order. Set `replacement` to true only when the item is put back before the next draw.

```json
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"solve_sampling","arguments":{"op":"finite_draws","title":"Draws","args":{"sizes":[4,2],"replacement":false,"events":[{"name":"One of each","sequence":[1,2],"order":"any","complement":false},{"name":"First then second","sequence":[1,2],"order":"fixed","complement":false}]}}}}
```

The tool returns `steps`, ordered `results` and an `answer`. The example gives 8/15 for either order and 4/15 for just the named order. Use a repeated group number for another draw from the same group. Set `complement` to true to subtract the selected probability from one. A client that already initialized a legacy session can omit `_meta`.

- Supply 2 to 8 positive integer sizes, each at most 125,000,000,000. Give 1 to 6 events distinct names of up to 64 printable characters, without an equals sign or outer whitespace.
- Each event describes 1 to 4 draws. The listed sequence must be possible. Each calculation fits at most eight arithmetic steps, including any permutation factor and complement. A four-draw unordered event with multiple groups uses all eight steps before a complement. Arithmetic and display size limits also apply.
- The operation covers one sequence or one composition per event and their complements. Conditional questions and unions of different compositions require a different calculation. A direct MCP call uses the supplied arguments as written.

### Sums of independent uniform draws

Use `solve_sampling` with `op` set to `sum_draw` and a worksheet title. Give
`args.draws` as 2–4 inclusive integer intervals `{first,last}` in source order,
repeating the interval for repeated draws. Each draw is independent and uniform.
Each interval holds 1–1,000 consecutive labels from 0 through 9,999. The joint
space can contain at most 4,096 ordered outcomes. Weighted and dependent draws
are outside this operation.

Give `args.language` as `en` or `zh`, an integer `args.target` from 0 through
39,996, and `args.comparison` as `equal`, `below`, `above`, `atMost` or `atLeast`.
The result includes `counts.matches`, `counts.total`, the reduced `counts.numerator`
and `counts.denominator`, and `counts.byFirst` in ascending order of the first draw.
Every matching ordered outcome contributes once. The worksheet also shows the
breakdown by first draw when that line fits in 48 characters.

### Weighted draws

Use `solve_sampling` for a draw in which items have different relative weights. Give
the original weights as nonnegative numbers up to 1,000 with at most six decimal
places. A zero weight makes an item unselectable. At least one available item must
have positive weight. Weighting all items by the same positive factor preserves the
probability within the supported input limits.

| Operation | Population and weights | Event |
| --- | --- | --- |
| `weighted_integer` | Give the same interval and language as `integer_draw`. In `weighting`, supply one `condition` in the integer predicate format, the weight `matched` of each label passing it and the weight `otherwise` of every other label. | Keep the separate original event tests in `conditions` and their connective in `match`. The response includes the label sets, reduced probability and `mass` with exact `winning` and `total` weights as strings. |
| `weighted_draws` | Give `sizes`, `weights`, `replacement` and `events`. The two arrays describe the same 2–8 groups in the same order. Each group has 1–125 members and one per-item weight. Use size 1 for an individually named outcome. | Use 1–6 events with the same names, one-based IDs and complement flags as `finite_draws`. `fixed` and `any` take 1–4 IDs, one per draw. `oneOf` takes 1–4 distinct alternative IDs for a single draw. |

For example, this call compares two different paths to the same composition.

```json
{"name":"solve_sampling","arguments":{"op":"weighted_draws","title":"Sampling","args":{"sizes":[2,3],"weights":[2,1],"replacement":false,"events":[{"name":"Different groups","order":"any","sequence":[1,2],"complement":false}]}}}
```

The probability is `(4/7) × (3/5) + (3/7) × (4/6) = 22/35`. Without replacement,
each step removes the weight of the selected item. Each distinct ordering gets its
own probability. A valid experiment can have an impossible event with probability
zero. Asking for more draws than the positive-weight population without replacement
is invalid. Complement applies once to the entire event.

These forms cover specified weights and fixed draw rules. Conditional questions,
weight formulas outside the single integer predicate, and conversions from group
totals to per-item weights are unsupported. Long exact workings can exceed the
12-row board or lesson display limits. A rejected rendering does not certify a board.

### Science and measured objects

For a resistor in a completed parallel circuit study, call `measure_study` with
`op` set to `study_reading`, a title and the original `args.study` and
`args.target`. Set `args.branch` to `current`, `resistance` or `compare`.
These readings require one typed resistor on each conducting branch and no open
switches. They accept `language` (`en` or `zh`) and exclude `value` and `open`.

For `compare`, `peer` is the ID of a different resistor in the same parallel
group. Omit it when the user leaves the comparison implicit. A unique other
branch is used automatically. With several possibilities the tool asks which
branch to use. A missing rating prompts a question only when needed. Such
results have `missingInputs` set to true. Read `answer` for the complete
response and `steps` for the calculation or the object in question. The
ratio is the selected current divided by the other current. A series load
on a shared lead can lower the voltage across the branches.

Guided circuit drawings may include two cell strokes and links with
`wire` set to `lead`, `out` or `in`. Keep each link’s original `from` and
`to` IDs and cumulative step boundaries when replaying a page.

For classical mechanics, Einstein relativity, quantum mechanics, mathematics, chemistry and biology, select Auto Draw or ask board Chat for a calculation with the original measurements and units. For example, ask “A clock on a ship moving at 0.6c measures 8 seconds. How much time passes in the lab?” A client can use the [Lean subject library](#lean-subject-library) to make the same calculation directly. The catalogue lists the assumptions and available result quantities.

For a numerical example, ask “What is the small-angle period of a 1 m pendulum if gravity is 9.81 m/s²?” The [Python subject library](#python-subject-library) uses ≈ for estimates. In a guided lesson, select the length and choose **Try value** to compare periods. Enter angles in the stated unit and supply physical constants when required.

Pass `op`, `title` and `args` to `solve_science`. Supply all listed quantities as numbers in the named units. The tool uses exact rational arithmetic and returns worked `steps` and an `answer`.

| Operation | Arguments in input order | Calculation |
| --- | --- | --- |
| `amount` | `massG`, `molarMassGPerMol` | Amount of substance in mol, n = m/M |
| `molarity` | `moles`, `volumeL` | Concentration in mol/L using the total solution volume |
| `dilution` | `initialMolPerL`, `initialML`, `finalML` | c₁V₁ = c₂V₂ with conserved solute and no decrease in volume |
| `net_force` | `massKg`, `accelerationMps2` | Signed force in N along one axis |
| `kinetic_energy` | `massKg`, `velocityMps` | K = mv²/2 in J |
| `motion_1d` | `initialMps`, `accelerationMps2`, `seconds` | Final velocity in m/s and signed displacement in m at constant acceleration |
| `linear_equation` | `a`, `b`, `c` | Unique solution of ax + b = c for nonzero a |
| `divisibility_probability` | `lower`, `upper`, one of `allOf` or `anyOf` | Draw one integer uniformly from the inclusive interval. Return the event, matching integers, both counts and their exact ratio. |
| `parallel_dc` | `volts`, `ohms` | Ideal DC source with two to six parallel branches, one positive resistor each. Returns the common voltage, branch currents in order and total supply current. |
| `series_dc` | `volts`, `ohms` | Ideal DC source, total resistance, current and voltage drops across one to six positive resistances in order |

For `divisibility_probability`, supply signed integer endpoints within ±1,000,000 spanning 1–4,096 integers. Include 1–8 original positive integer divisors up to 1,000,000 in source order. Use `allOf` for divisibility by every listed divisor and `anyOf` for divisibility by at least one. A repeated divisor or a match on several divisors contributes only once per integer. Zero is divisible by every permitted divisor. When the list would be too long, the worksheet shows three examples using ∈ E. The ratio always uses the entire set. Weighted sampling and exclusive alternatives require a different calculation.

Both DC operations take a positive voltage and an ordered array of resistances. Keep repeated values when two devices have the same rating. The single-path operation shows each drop as the common current times the corresponding resistance. A replacement comparison keeps a compact row per resistor with its resistance and voltage drop in each state. The parallel operation shows the common voltage and the current through each resistance in array order. The first branch is I₁. The answer I is the sum of all branch currents. A diagram or a custom label requires a circuit schematic. Use `parallel_dc` only for this topology. Switches, mixed networks and resistance changes are outside its contract.

For `series_dc`, supply `ohms` as an array. Optionally include `"change":{"index":0,"ohms":8}` in `args` to compare the circuit with an 8 Ω first resistor. Guided lessons use a `circuit` study with component IDs for this case.

The index starts at zero along the path. In a visual plan or board chat response, `graphic.series` can include the original `steps`, an `explanation` in English or Chinese and the matching `change`, `after` readings and `proposed` graphic. The replacement refers to a specific load ID. Rendering either graph leaves the other intact.

For parallel branches, call `solve_science` with these arguments. The branch currents are 3 A, 2 A and 2 A in order, giving 7 A at the source.

```json
{"op":"parallel_dc","title":"Branch currents","args":{"volts":12,"ohms":[4,6,6]}}
```

For `measure_study`, set `op` to `study_reading`. Include the original `study` and a `target` in `args`. Omit both `open` and `value` to read the current result. Supply a new numeric `value` for a comparison with `before` readings and a `preview`. Each preview cue gives the spoken text and cumulative drawing count in `strokes`. Set `language` to `en` (default) or `zh`.

For a circuit switch, send `"open": true` to disconnect it or `"open": false` to close it. Leave out `value`. The preview changes only the selected switch and leaves the original study intact. Circuit and flow previews fit up to eight stages with up to three nodes per row, subject to the caption and graph checks. Count stages along the longest path, including terminals and junctions. Ordered workflows retain their six-stage limit.

Measured worksheets can carry an ordered `outputs` list alongside `version`, `op` and `args`. Copy it unchanged from the page. For example, this call changes the initial velocity and compares final velocities only.

```json
{
  "op": "study_reading",
  "title": "Compare final velocities",
  "args": {
    "study": {
      "version": 1,
      "op": "motion_1d",
      "args": {"initialMps": 7, "accelerationMps2": -2, "seconds": 5},
      "outputs": ["v"]
    },
    "target": "q0",
    "value": 12
  }
}
```

The original reading is `v = -3 m/s` and the new reading is `v = 2 m/s`. Both the preview and its cues use that selection. Older studies without `outputs` retain the complete working. A direct `solve_science` call takes the original motion arguments and returns both readings. The output list belongs to the two independent reviews and the saved study.

- On a worksheet, `q0`, `q1` and so on identify inputs in the table's order or the subject resource's `inputs` order, starting at zero. Changing a selected input rechecks the complete set of conditions. For a normalized state, changing just one component can make the new state invalid.
- On a quadratic, use `anchor` or a sample such as `p0` in displayed order. Specify an x coordinate within the domain. A secant needs two distinct points.
- In a closed series `circuit`, use the resistor's ID and its proposed resistance in ohms. The source voltage and every load resistance must be known.
- For [two trajectories](#position-and-time), use the selected speed ID and keep the units, directions, starting positions and time window fixed.

For comparisons with a prediction, `trend` gives exact strings in `before` and `after`. The server compares those values before formatting and returns `lower`, `same` or `higher` in `direction`. Read-only requests and worksheet changes omit `trend`. The browser keeps the prediction local to the open comparison.

The [Lean specification](../src/lean/Science.lean) checks algebraic identities used by these calculations. Run `python -B -m src.lean check` at the repository root to check the proofs and compare the generated Python rules with the specification. The model still chooses the operation and supplies the quantities. Check that the inputs match the question.

### Arithmetic and plots

`validate_operands` accepts a `plotMeasure` reading alongside verbatim `evidence`. Supply the literal `subject` or an empty string, ordered numeric `values`, a numeric `reference` or null, and one `scale` object. Include an initial level first when supplied. Keep the reference out of the values.

| Scale role | Additional fields |
| --- | --- |
| `bare` | None. The chart topic alone does not supply a unit. |
| `count` | `target` and a verbatim `basis` for a count label attached to a quantity or explicitly requested. |
| `measure` | `target`, a verbatim `basis` for that unit, and `inputUnits` with a single shared symbol or one symbol for each value followed by the reference symbol if present. |

Automatic planning checks requested conversions using exact multiplicative scales. Mixed units require an explicit target. For numeric line and scatter charts, each axis has its own reading, input symbols and target. Direct renderer calls use the caller's numbers in the supplied display scale.

For `calculate`, set `op` to `calculate` and supply a title and one to eight entries in `args.steps`. Each step contains `kind`, `left` and `right`. Use `add`, `subtract`, `multiply`, `divide`, `percent` (left percent of right) or `power` (integer exponents from −12 to 12). An operand is a number within ±10¹² or a previous result such as `"r1"`. An optional `args.unit` labels the final result without converting units. The tool rejects division by zero, forward references and excessively large results. It shows nonterminating values as fractions.

For two to eight named answers, use the default `working` format and omit the shared `unit`. Each row in `args.results` names one distinct step. A named step can feed later steps. Every step with no later consumer must appear in the list. Use distinct name and unit pairs. Names are limited to 32 characters and units to 12. An empty string denotes a dimensionless output.

For generated worksheets, the app verifies the calculation and its presentation separately. A request limited to the final values can hide the working after independent confirmation. A request for the general term of a repeated multiplicative process can include a formula when the source specifies the initial measurement, retained factor and variable names. The app calls `calculate` to verify each requested evaluation against the named results. Direct `calculate` calls keep the full working for named answers.

For generated probability worksheets, a verifier can check uniform sampling with or without replacement. It compares each ordered sequence or unordered composition separately and uses additional `calculate` calls for the conditional factors. This check supports up to eight groups and four draws per requested event. Supply the group counts and make clear whether the order matters.

Use `divide` with the percentage and 100 to obtain a multiplier. The `percent` operation applies the percentage to its right operand. Its result has the right operand's unit.

```json
{
  "op": "calculate",
  "title": "Travel time",
  "args": {
    "steps": [
      {"kind": "divide", "left": 150, "right": 3},
      {"kind": "add", "left": "r1", "right": 12}
    ],
    "results": [
      {"step": "r1", "name": "Moving", "unit": "min"},
      {"step": "r2", "name": "Including stops", "unit": "min"}
    ]
  }
}
```

The tool returns the ordered rows with `value` strings `"50"` and `"62"`, the equations in `steps`, and the labeled summary in `answer`. The caller cannot supply a value in a result row. A direct MCP call validates the arithmetic structure. In hosted planning a separate reader also checks the request, the correspondence between goals and steps, and the units. A second plan built from the question and the requested quantities must produce the same ordered values. Its private tool result is used only for checking. If the plans disagree, the application withholds the proposed answer and quiz key.

For `render_plot`, use `square` with an integer `domain` for y = x². Use `secant` for a requested slope or tangent with `coefficients`, `anchor`, `samples` and `tangent`. Use `wave` with `function`, `initial` and `cycles` for sine and cosine. Each `vectors` arrow takes a board-space `origin`, positive `length`, `angle` in degrees counterclockwise from right and a `color`. The frame is 900 × 400 and y increases down the board. The tool rejects arrows that would be clipped.

### Measured diagrams

The same operations work through the local `render_geometry` tool and the automatic Draw and board Chat planners. Each call produces a bounded, editable drawing. Supply coordinates in data units. The application computes positions on the board.

| Operation | Arguments |
| --- | --- |
| `plane` | Supply a `points` map from names to `[x,y]`. Optional `paths` lists sequences of names. Repeat the first name to close a path. Distinct names at exactly the same coordinates share one plotted point. A segment must have nonzero length, including when its endpoints have different names. Optional `origin` labels the zero point. Both axes use the same scale. Use `guides` for up to four distinct reference lines. Each has an `axis` of `x` or `y` and a fixed numeric `value`. |
| `projection` | Supply an off-line `point` as [x,y]. Give either a fixed `axis` (`x` or `y`) and `value`, or coefficients `a`, `b`, `c` for a·x + b·y = c with a nonzero normal. For y = m·x + k use (−m, 1, k). Optional `name` and `footName` label the point and foot. The drawing shows the distance and right angle. For two given defining points use `plane` with a `foot` construction. |
| `attachments` | List `anchors` as `{position,items}`. Positions can be `left`, `center`, `right` or a fraction along the rail from 0 to 1. Each item hangs from the one above it. Put physical supports in `supports` as `{position,label}`. See [geometric constraints](#geometric-constraints). |
| `series` | Up to three named traces with ordered points, rates and destinations, or successive rate phases. Optional `units` gives the horizontal and vertical units. See [crossings](#continuous-traces-and-crossings) for a unique meeting, all isolated meetings or a horizontal level. |
| `interval` | Supply `intervals` with one to four disjoint intervals or rays. Adjacent components may meet at a point excluded by both, with a single open circle there. Merge components into one interval when their union includes the contact point. Pair each finite `lower` or `upper` with its Boolean `includeLower` or `includeUpper`. Omit both fields at the infinite end of a ray. The original four fields still work directly for a bounded interval. |
| `piecewise` | Each of one to five ordered `segments` gives the bounds, a height or a signed slope and intercept, then two endpoint flags. An optional `domain` supplies the outer bounds and flags and requires exact coverage. |
| `displacement` | Give `start`, ordered `moves` and an optional `unit`. Each move has a `direction` of `up` or `down` and a positive `distance`. For `hold` use zero. The tool also accepts signed `changes` in place of `moves`. |
| `shares` | Supply `groups` as rows of `[name,part,total]` for equal-length bars. |
| `inset` | Give `width`, `height`, a uniform positive `margin` and an optional `unit`. |

To draw several objects on one grid, call `render_geometry` with `op` set to `plane`. Supply `layers` and a Boolean `intersections` in `args`. This form accepts one to four layers. Each has a `kind` and its own operands.

| Kind | Fields | Marks |
| --- | --- | --- |
| `line` | Supply `a`, `b`, `c` for `a*x + b*y = c` and an array `marks`. | The equation shares its color with the line. Request `xIntercept`, `yIntercept`, both or neither. Each requested crossing must be unique. |
| `point` | Supply a unique `name` of up to eight characters and `at` as `[x,y]`. | Names at the same coordinates share a marker. |
| `route` | Supply `start` as `[x,y]`, `steps` as ordered `[dx,dy]` displacements and `labels` as `all`, `ends` or `none`. | Each nonzero displacement draws an arrow. Positive x points right and positive y points up. |

Set `intersections` to true with at least two lines to mark every isolated pairwise line crossing. Parallel lines have no crossing. The grid accepts up to seven arrows and eight distinct labeled positions in total. Coincident lines, overlapping arrow shafts and arrows covering a line are rejected. Use the separate point construction or curve form for those operations. For an independent reading, pass `layers`, `intersections` and verbatim `evidence` to `validate_operands` under `reading`.

In a plane, use `construct` to define up to four additional points. A midpoint takes two references, a foot takes a point followed by the two points on the line, and an intersection takes two pairs defining lines. Each name must be unique and each reference must already exist. The plane supports eight distinct points in all. The renderer rejects ambiguous intersections, degenerate lines and positions that cannot be distinguished at the drawing scale.

```json
{"op":"plane","title":"Locate a midpoint","args":{"points":{"A":[-2,1],"B":[4,3]},"construct":[{"kind":"midpoint","name":"M","refs":["A","B"]}]}}
```

[Geometry.lean](../src/lean/Geometry.lean) proves identities for planar projections, crossings, circle contact, affine scales, subdivisions and inset area. It also checks interval endpoint semantics. It generates [geometry_rules.py](../src/lean/generated/geometry_rules.py), used by [the shared constructions](../src/subjects/geometry.py), the measured figures and the shadow renderer. Python resolves names, checks bounds and chooses a scale. Line constructions use rational arithmetic before rendering. The proofs cover the arithmetic identities under their stated assumptions. They do not certify the model's interpretation, the readability of labels or the browser output.

For a number line with a gap, pass both intervals to `render_geometry`.

```json
{"op":"interval","title":"Solution set","args":{"intervals":[{"upper":-3,"includeUpper":false},{"lower":1,"includeLower":true,"upper":5,"includeUpper":false}]}}
```

### Geometric constraints

Use `render_geometry` with `op: "attachments"` for a horizontal beam. Supply one to five hanging chains of one to three labels each. A support has its own position and an exact label, with `""` for an unnamed support. The single labeled `pivot` form remains valid when `supports` is absent. A 680-unit rail fits up to eight stations, including at least one chain. Leave 94 units between neighboring centers for the 80-unit minimum label width and 14 units of clearance.

```json
{"op":"attachments","title":"Balance","args":{"supports":[{"position":0,"label":""},{"position":1,"label":"R"}],"anchors":[{"position":0.25,"items":["Tray","Load"]},{"position":0.75,"items":["Bell"]}]}}
```

The drawing includes initial line coordinates for static display. Each derived line also identifies its parents by local IDs `a` and `b`. In `wb_get_scene`, these become live links with board IDs. The browser remaps the IDs on class import. Always refresh the scene after an edit or import.

| Link constraint | Parent objects and behavior |
| --- | --- |
| `hanging` | Connect the station center or parent box's bottom center to the next box's top center. The child must stay below that point. A sideways move can tilt the wire. |
| `upper`, `lower` | Project from the center of light `a` through the corresponding edge of vertical blocker `b` to `screen`. Both hits must be on the screen. |
| `section` | Join the two rays at fraction `at` of the distance from blocker to screen, with `0 < at ≤ 1`. The section at 1 marks the shadow on the screen. |

Move a labeled parent with `wb_move_group`, supplying the current `revision`, `target`, `dx` and `dy`. The result lists moved objects in `changed` and incident links in `affectedLinks`. Moving the rail carries its mounted stations and supports. Deleting any required parent removes its derived links. Ordinary pen strokes keep their original coordinates, including those on older boards.

### Forces and light rays

Call `render_geometry` with `incline` for a released block sliding up or down a slope. Give the angle from horizontal in degrees, the side that rises, the motion along the slope and whether the surface is rough. The velocity arrow can be `solid`, `dashed` or `hidden`. Force arrows indicate directions only. A smooth slope omits friction. External forces, static friction and force magnitudes are outside this operation.

```json
{"op":"incline","title":"Sliding down a slope","args":{"angle":36,"rises":"left","motion":"down","rough":true,"velocity":"solid","language":"en"}}
```

For reflection from a plane mirror, use `render_geometry` with `op` set to `refraction`. Give `mirror` as `horizontal` or `vertical`, the source quadrant in `incidentFrom`, and `angle` in degrees from the normal (1–89). Supply Booleans `normal` and `angles` to show the normal and angle markings. Use `language` set to `en` or `zh`. This form excludes medium names and refractive indices. For an independent reading, put these arguments under `reading.mirror` and quote the request under `reading.evidence`.

Use `refraction` for a horizontal boundary. The incident quadrant is `upperLeft`, `upperRight`, `lowerLeft` or `lowerRight`. Measure the angle from the normal. Supply the incident medium and its index first, then the other medium and index. Use an empty string for an unnamed medium. The renderer calculates the transmitted angle to two decimal places. Above the critical angle it shows total internal reflection and omits the transmitted ray. The three booleans control the ordinary reflection, normal and angle markings.

```json
{"op":"refraction","title":"Leaving water","args":{"angle":32,"incidentFrom":"lowerLeft","n1":1.33,"n2":1,"medium1":"Water","medium2":"Air","reflection":true,"normal":true,"angles":true,"language":"en"}}
```

Both diagrams support 1° through 89° and labels in English (`en`) or Chinese (`zh`). For model proposals an independent reading checks the physical inputs and requested marks against the original request. An explicit MCP call uses the supplied values directly.

### Shadow diagrams

For a point-light schematic, moving the lamp, blocker or screen updates both rays and the shading using [geometric constraints](#geometric-constraints). A diagram with supplied measurements retains its original calculated lines and captions. Regenerate it with new measurements to change the physical setup.

For a **point light**, give `surface` as `screen`, the four labels and a `projection`. Use `lightSide` to place the light on the left or right. Set `language` to `en` or `zh` and use an empty `measurements` array for an unmeasured schematic. Put only assigned names in `source`, `blocker` and `receiver`. An empty string requests the default label in that language.

```json
{"op":"shadow","title":"Card shadow","args":{"source":"Lamp","blocker":"Card","receiver":"Wall","umbra":"Shadow","surface":"screen","projection":{"lightSide":"right","language":"en","measurements":[]}}}
```

For a measured projection, put one object in `measurements` with `sourceHeight`, `blockerBottom`, `blockerTop`, `screenHeight`, `sourceDistance`, `receiverDistance` and `unit`. All heights share the baseline at the foot of the screen. Both distances are positive horizontal separations from the vertical blocker. Each ray through an edge of height *b* reaches height *b + (b − sourceHeight) × receiverDistance / sourceDistance*. Both hits must fit on the screen. Hatching shows the shadow and the key gives its length and endpoint heights. This form excludes `penumbra`, `receiverSize` and `geometry`.

In this example the rays reach the screen at 2 and 8 cm.

```json
{"op":"shadow","title":"Shadow on a screen","args":{"surface":"screen","source":"Lamp","blocker":"Card","receiver":"Screen","umbra":"Shadow","projection":{"lightSide":"left","language":"en","measurements":[{"sourceHeight":5,"blockerBottom":3,"blockerTop":7,"screenHeight":10,"sourceDistance":8,"receiverDistance":4,"unit":"cm"}]}}}
```

#### Extended light sources

Use `render_shadow` with `op: "shadow"`, a short `title` and an `args` object. Give the four labels `source`, `blocker`, `receiver` and `umbra` in the intended language, each up to 16 characters. Choose `surface: "sphere"` for a round receiver or `"screen"` for a flat screen perpendicular to the light axis. A purple segment marks the full shadow. Supplying a `penumbra` label adds the two crossing tangents and marks any partial shadow on the surface in green.

Without dimensions the drawing is marked as schematic. For a sphere, set `receiverSize` relative to the blocker to `smaller`, `larger` or `unspecified`. The last option uses equal symbols without asserting their real sizes. Omit this option for a screen or a measured drawing. Changing which rays are visible preserves the size relation. When outer rays pass outside the sphere, the diagram shows their extent at the plane through the receiver's center. It draws no false point of contact.

To preserve proportions, supply all five positive measurements in `args.geometry` in one unit. Both distances are measured from the center of the blocker. Use the half-height of a screen as its receiver radius.

```json
{"op":"shadow","title":"Shadow on a curved surface","args":{"source":"Emitter","blocker":"Disk","receiver":"Sphere","surface":"sphere","umbra":"Umbra","geometry":{"sourceRadius":7,"blockerRadius":4,"receiverRadius":11,"sourceDistance":42,"receiverDistance":24}}}
```

The extended-source form covers a side view with all centers on one axis and a shadow that reaches the receiver. It reports an error for overlapping bodies, missing measurements in a supplied geometry, boundaries that miss the receiver in measured diagrams, or features too small to draw. It does not model off-axis or annular eclipses.

[Shadow.lean](../src/lean/Shadow.lean) adds the common tangent, axial shadow margin, flat screen and separation rules to the shared geometry. It generates [the shadow-specific arithmetic](../src/lean/generated/shadow_rules.py). The model chooses the roles. Python selects the roots, scales the scene and checks tangency and first contact again on the rounded coordinates to within 0.005 board units. The proofs assume the specified unit normal and roots.

### Editing a shared section

Call `wb_get_scene` before each edit. Use the authorized objects, selection and `revision` from that scene. Check `changed`, `affectedLinks` and the reported displacement after an edit. Read the scene again after edits, undo, redo, manual changes or model switches. If an acknowledgement times out, refresh the scene before retrying a relative move. No-op calls add no history entry.

For example, `"view": {"minFontPx": 7.5, "lineOverlap": 0}` inside an object's `render` describes small text at the current zoom. Capture another scene after zooming, even when the revision stays the same. The [layout audit](layout-audit.md) accepts older scenes without these measurements.

The samples below show separate calls. Replace the IDs and revisions with values from a fresh scene.

Modern client example

```jsonl
{"jsonrpc":"2.0","id":21,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"wb_get_scene","arguments":{}}}
{"jsonrpc":"2.0","id":22,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"wb_relate","arguments":{"target":"velocity","relation":"attached_to","other":"car-01","revision":"v1"}}}
{"jsonrpc":"2.0","id":23,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"wb_move_group","arguments":{"target":"car-01","dx":120,"dy":0,"preserveRelations":true,"revision":"v2"}}}
{"jsonrpc":"2.0","id":27,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"wb_place_relative","arguments":{"target":"annotation","anchor":"last-row","side":"below","gap":16,"align":"center","revision":"v3"}}}
```

To reverse a directed link or free arrow, use its own ID. For example, if `wb_get_scene` lists link `edge-3` at revision `r7`, send this request on the initialized connection.

```json
{"jsonrpc":"2.0","id":31,"method":"tools/call","params":{"name":"wb_reverse","arguments":{"target":"edge-3","revision":"r7"}}}
```

To remove a link, use `wb_delete` with its ID and the current revision. Deleting a node also removes its incident links.

Earlier clients after initialization

```jsonl
{"jsonrpc":"2.0","id":24,"method":"tools/call","params":{"name":"wb_get_scene","arguments":{}}}
{"jsonrpc":"2.0","id":25,"method":"tools/call","params":{"name":"wb_move_group","arguments":{"target":"car-01","members":["speed-label"],"dx":120,"dy":0,"preserveRelations":true,"revision":"v3"}}}
{"jsonrpc":"2.0","id":26,"method":"tools/call","params":{"name":"wb_repair_layout","arguments":{"movable":["label-1","label-2"],"locked":["cell","nucleus"],"constraints":{"preserveContent":true,"avoidOverlap":true,"stayInsideCanvas":true,"minimizeMovement":true,"gap":4,"minFontSize":14},"revision":"v4"}}}
{"jsonrpc":"2.0","id":27,"method":"tools/call","params":{"name":"wb_place_relative","arguments":{"target":"annotation","anchor":"last-row","side":"below","gap":16,"align":"center","revision":"v5"}}}
```

Use `attached_to` and `moves_with` to preserve relative positions. For a nested group, attach the wheels and velocity arrow to the car, then attach its label to the arrow. A `points_to` arrow aims at a rectangular target's boundary. The `inside`, `below` and `aligned_with` checks enforce containment, vertical order and equal center y respectively. A contained child follows its container on group moves. Links update from endpoint IDs. For old drawings without explicit relationships, supply `members` or set the relationships first. Template rearrangement is unavailable when locks or explicit relations involve the diagram.

To move an annotation below a table, use its last row as the anchor. `wb_place_relative` starts at the requested minimum gap (default 0) and scans away from the anchor to the first clear position. It holds the perpendicular alignment fixed. For above and below, `start`, `center` (default) and `end` align the left edges, centers and right edges respectively. For left and right they align the top edges, centers and bottom edges. The operation preserves text and sizes and creates no lasting relation. A placement that violates a relation or hides a link is rejected.

For model edits the app sends the current scene and the instruction to a second reader without the proposed command. Each reading must choose the same operation and effective arguments against the same revision. The comparison uses registered defaults and the current board boundary for omitted layout bounds. It preserves the original call. An explicit false value still differs from a true default. A well-formed command missing a required argument can trigger one fresh request. The planner withholds the incomplete command and checks that the new reading preserves each supplied argument. An ambiguous request, unknown ID, stale revision or conflicting reading stops the edit. Explicit tool calls from an MCP client use their supplied arguments directly.

The browser's **Edit** action also supports selecting an independent text item or note and a reference card or shape, in either order. This authorizes only `wb_place_relative` with the text as the target. The client sends request-specific IDs, the revision and the two selected objects' visible text, type and bounds. The page title, saved IDs, answer fields and other objects stay local.

Before a preview, a second model call receives the same instruction with the objects in neutral ID order. It receives no proposed move, assigned roles or object coordinates. Both calls must agree on the target and reference, side, alignment and gap. The host supplies the revision and rejects a model-supplied canvas. For a reversed pair or missing arguments the app can ask for a clarification through `validate_component`. This only determines how to explain the refusal. Submitting a new edit still requires a current scene.

Preview checks the position against the full board. Apply rechecks the selection and revision and records a single undoable change. If the selection, page or model has changed, start again from a fresh scene. The normal MCP call for clients supplying explicit placement arguments is unchanged.

Placement and repair accept a `{x,y,w,h}` canvas, defaulting to 1050 × 640 at the origin. Their clearance checks include timeline circles and stems, plus horizontal or vertical timeline connections with two fixed endpoints. Other links and explicit containment pairs are excluded from rectangle checks. Existing overlaps between fixed objects are left alone. The four boolean safeguards in the repair example are always on. A positive repair `gap` adds clearance around movable objects. Optional `minFontSize` allows a movable card to grow in height using Chrome's SVG measurements. The bounded repair search tries translations at conflicting edges, preferring smaller total Manhattan displacement. It can fail to find a feasible solution and gives no global optimality guarantee.

Failed validation leaves the page unchanged. For placement failures with `isError: true`, inspect `details.code` when present. A `blocked` result includes `blockers` with the IDs in the way. An `out_of_bounds` result reports the canvas `edge` and `overflow` in board units. `locked` identifies the object to unlock or exclude. A `search_limit` means repair stopped with candidates left to check. Try fewer movable objects. A `no_placement` means repair exhausted its candidates.

For a [read-only layout check](layout-audit.md), capture the scene at the zoom you want to review. When available, `render.view` includes the smallest visible font size in CSS pixels and the overlap between lines within each object.

## Worked examples

### Switching models

When switching models, use the shared board as the source of truth. Read `wb_get_scene` again, choose a tool from `tools/list` and pass the current revision. For example, if the returned page has revision `r1` and a text object named `caption`, the `tools/call` parameters can be

```json
{"name":"wb_update_text","arguments":{"target":"caption","text":"Speed  12 m/s","revision":"r1"}}
```

Check the returned `page`, `revision`, `changed` and `affectedLinks`. Have the next model read the scene before continuing. If an edit is stale, read again and reconsider it against the new state. The in-app Edit preview uses the same registered tools and binds the revision locally. Selecting an independent object limits the model's view to that object.

### Reading checks

To validate a quantified reading locally, read `whitescroll://schema/claims` and call `validate_claims` with arguments like these.

```json
{"reading":{"count":4,"claims":[{"source":"Some indicators are on.","delimiters":"","requestedTruth":true,"quantifier":"some","state":"on"}]}}
```

Use one or two statements in order. Each `requestedTruth` refers to the whole sentence, including any negation. Use `{"reading":{"status":"unclear"}}` when the facts are ambiguous. Both MCP handshakes return valid arguments unchanged. The tool checks structure offline. Comparing the reading with a proposed drawing is a separate step.

For a sentence with a single copied word, read `whitescroll://schema/word-copy` and call `validate_word_copy` with the prefixes immediately before the printed word and the insertion point. Keep all internal spaces. The arrow direction is independent of the copying direction.

```json
{"reading":{"source":"Ray chose figs and Lu dates.","delimiters":"","word":"chose","beforePrinted":"Ray","beforeGap":"Ray chose figs and Lu","direction":"gap_to_original","labels":[{"role":"verb","occurrence":"inserted"}]}}
```

For an isolated direction check, read `whitescroll://schema/copy-link` and call `validate_copy_link` with `{"reading":{"evidence":"Point back to the printed verb.","tail":"inserted","head":"printed"}}`. The tool checks the endpoint roles and excerpt format. In Chat and Draw the independent verifier also checks that the excerpt occurs verbatim in the request.

### Sketch objects and pointers

On the 900 × 400 board, `circle COLOR cx cy radius` requires an integer radius from 2 to 200, with at least that much clearance from each edge. Explicit `compose_board` commands outside these bounds fail. For a generated sketch, two independent readings must agree before changing an invalid decorative radius. Both readings must preserve the centre, visibility and meaning. An unconfirmed change stops the drawing.

For a named connection port, call `validate_component` with a reading such as `{"reading":{"ports":[{"owner":3,"peer":1,"direction":"in","name":"Data","evidence":"Sensor connects to Data on Hub"}]}}`. The numbers identify the subject bearing the port and its peer. Direction is relative to the owner. Use an empty list when the request names no ports. The planner checks the quote, the arrow and the location of the visible label separately. A standalone network node cannot stand in for a port caption.

When the sketch reviewer leaves text unassigned, the planner can ask `validate_component` for a reading such as `{"reading":{"captionRoles":[{"mark":4,"owner":1,"literal":"A","evidence":"label it A"}]}}`. Use the main shape number for an identifying caption and zero for an independent note. Both readings must agree on every pending ID, owner and literal. Existing assignments stay fixed and the complete reading must pass `validate_sketch` and the rendered inventory check.

For explanatory text, a separate `validate_component` call accepts `{"reading":{"explanation":{"status":"supported","evidence":"explain the changes","cited":[0,5]}}}`. Zero cites the visible title and positive IDs cite actual text marks. Use `missing` with a request excerpt and no citations for incomplete explanations. Use `unrequested` with an empty excerpt and no citations when the user requested no explanation. The host binds these references to the current drawing.

Use `validate_sketch` with `whitescroll://schema/sketch` for a reading of the final drawing. Number the marks from one. Give each object a shape number, a caption number or zero, the requested literal label or an empty string, and a verbatim excerpt. For each relation, `first` is positioned relative to `second`. Use `via` for an arrow's connector and zero for a position.

For a composite subject, make a single object row such as `{"mark":1,"parts":[2,3],"label":4,"literal":"Inlet","evidence":"Label the inlet"}`. The optional `parts` array excludes the main shape. Number each mark once across all subjects, their parts, labels, notes and connectors. The automatic reviewer binds these IDs to the actual drawing. It sees the displayed title separately. A short explanation in the title cannot supply a missing shape or label. Keep each caption within 48 characters, including spaces. Add quotation marks only when they belong to the requested text. The standalone validation tool can check only the reading's internal references.

A relation such as `{"first":4,"second":1,"via":5,"kind":"pointer","evidence":"point from the label to the inlet"}` runs from the caption to its subject. Reverse the two endpoints for the opposite direction. The connector has its own mark number. A pointer must connect the two members of one caption association. Object-to-object connections use `arrow` instead.

List free-standing text separately in `notes`, for example `[{"mark":4,"literal":"Draft","evidence":"write Draft above both symbols"}]`. A note can be a position reference. Arrows require two shape numbers. For an editable caption on an icon, use `label COLOR ownerID cx cy text` in `compose_board`. In automatic sketches two agreeing readings can restore a missing owner reference to an existing icon. Explicit MCP commands keep their supplied bindings.

```json
{"reading":{"objects":[{"mark":1,"label":3,"literal":"A  1!","evidence":"circle"},{"mark":2,"label":0,"literal":"","evidence":"box"}],"relations":[{"first":1,"second":2,"kind":"left","via":0,"evidence":"circle left of box"},{"first":1,"second":2,"kind":"arrow","via":4,"evidence":"circle to box"}],"coverage":"match","placement":"match","labels":"match","connections":"match"}}
```

For a beam with suspended objects, the same tool accepts `{"reading":{"stations":[{"position":0,"items":["cup","key"]}],"supports":[{"position":0.5,"label":"pivot"}]}}`. Positions run from zero at the left end to one at the right end. List each chain from top to bottom. Include every support, using an empty label for each unnamed one. The MCP tool checks the reading's structure and references. Hosted Draw and board Chat also compare it with the proposed arrangement.

For an omitted caption association, the component schema at `whitescroll://schema/component` accepts `{"reading":{"captions":[3,0]}}`. Supply one caption number per unresolved shape in the given order. Zero means that shape has no label.

Use `validate_sources` with `whitescroll://schema/sources` to check the marking instruction and one or two original passages before assigning character IDs. Copy the complete passage, including repeated spaces and punctuation. Set `wrapped` to true when the literal includes the pair of delimiters enclosing the entire passage.

For relationships that can be drawn entirely as a network, use `{"reading":{"status":"network"}}`. Arrows in both directions are two links. Plain lines use an undirected network. A drawing that requires both styles, particular shapes or precise spatial placement can use `graphic`. When two independent readings confirm a network, the hosted planner uses its existing correction attempt for a fresh `render_relationships` call. The planner checks the new nodes and links against the original request before rendering.

The sketch reader sees the original request alone. When an object hangs from a support or another object, use `{"reading":{"status":"suspension"}}` with `validate_sources`. The hosted planner must submit a typed `attachments` plan and verify the chains and support separately. A drawing that only requests relative placement can stay a sketch. For a drawing with object captions or independent notes, the reader can call `validate_sources` with the following arguments.

```json
{"reading":{"status":"graphic"}}
```

The sketch still needs its own spatial review. For labels attached to words within a passage, return the marking instruction and the complete source lines. Hosted Draw and Chat can use their one correction to submit `annotate` with those exact lines in order. Ambiguous ownership stops publication.

### Annotation spans and references

In `compose_board`, an annotation span may specify `style` as `bracket`, `underline`, `circle` or `box`. Omission keeps the bracket. For example, `{"start":"p","end":"q","label":"noun phrase","style":"box"}` encloses both endpoint tokens and the text between them. A `validate_component` assessment may carry the same style field. For spatial diagrams `validate_sketch` accepts `sameX` for a shared column and `sameY` for a shared row, in addition to relative positions.

Use `showLabel:false` on a span for a plain mark. Keep `label` as its internal name. Existing spans display their labels by default. A `validate_component` reading can specify `{"reading":{"assessments":[{"id":1,"style":"underline","showLabel":false}]}}` for a mark without a caption. A change of style or visibility requires a second reading, for example `{"reading":{"styles":[{"id":1,"style":"underline","showLabel":false}]}}`. Visible labels still require a meaning and a matching name.

To identify the referent of a word in writing below a passage, use `notes` in `compose_board`. The renderer quotes the two original expressions on opposite sides of an equality sign. A note can stand alone or accompany separate marks.

```json
{"op":"annotate","title":"Reference","args":{"lines":[{"source":"Reed called. He laughed.","parts":[{"id":"a","text":"Reed called."},{"id":"b","text":"He"},{"id":"c","text":"laughed."}]}],"spans":[{"start":"b","style":"circle","label":"He","showLabel":false}],"pointers":[],"notes":[{"term":{"line":1,"exact":"He","at":""},"referent":{"line":1,"exact":"Reed","at":""}}]}}
```

For a repeated-label review, `validate_component` accepts one vocabulary per set of occurrences. Use `upos` for word classes, `deprel` for universal dependency relations or `category` for other distinctions. Assign each occurrence ID once. Tags are case-sensitive. They describe the reader's classification and leave the displayed language unchanged.

```json
{"reading":{"categories":[{"id":1,"upos":"VERB"},{"id":2,"upos":"VERB"}]}}
```

```json
{"reading":{"categories":[{"id":1,"deprel":"nsubj"},{"id":2,"deprel":"obj"}]}}
```

Use up to two notes, one per referring occurrence. Each end must identify a nonempty, separate range in the original text. Use the same `notes` field with `validate_text_marks` alongside `spans`, `links` and `quotations`. A targeted `validate_component` reading may contain only `notes`. The hosted planner checks both locations in the original passage and needs two matching readings to add a missing note or refine the boundary of a uniquely nested referent. The referring word must stay in place. Direct MCP calls must supply valid references themselves.

### Series and bars

For `render_geometry` with `op` set to `series`, use ordered samples or give a start, signed rate and destination for each constant-rate trace. Set `intersection` to mark a crossing. Keep the intended endpoints in the input. For `piecewise`, give `[low, high, value, includeLow, includeHigh]` for a constant or `[low, high, slope, intercept, includeLow, includeHigh]` for `y = slope × x + intercept`. The graph uses one circle for coincident endpoints. It is filled if either branch includes the point. A full `domain` requires exactly one adjacent segment to own each shared endpoint. Omit the domain when the graph contains gaps. On the standard board, distinct boundary positions must be more than 42 pixels apart and distinct endpoint heights at least 30 pixels apart after scaling. The renderer rejects closer marks or a drawing over the 64-mark budget.

For `render_geometry` with `op` set to `bars`, give `orientation` as `horizontal` (default) or `vertical`. The optional `guide` uses the same units and scale as the bars. For example, `{"value":4.5,"label":"Limit","pattern":"dashed"}` draws a dashed line at 4.5. Use `solid` for an unbroken line. The guide has its own value and never counts as a reading. Include both fields in `validate_operands` when either is requested, with `guide` set to `null` for a chart without a reference.

The planner and independent reader state the direction explicitly. They choose vertical bars unless the request calls for horizontal bars or a vertical guide. A direct `bars` call that omits `orientation` keeps the horizontal default.

When interpreting a request, the planner uses a dashed guide unless the user asks for a solid one. It leaves the caption empty unless the user specifies one. The renderer adds the value and shared unit. Direct callers supply the pattern and label explicitly.

```json
{"reading":{"directive":"标出最后一个字","lines":[{"literal":"「出发  吧？！」","wrapped":true}]}}
```

Use `wrapped: true` only when the first and last characters enclose the whole passage. A speaker introduction followed by quoted speech stays on one line with `wrapped: false` when the introduction lies outside the quotes.

### Text marks and quotations

Use `validate_text_marks` with `whitescroll://schema/text-marks` to check a reading against one or two original lines. Each location specifies a line, exact text and the first character ID. Lines and Unicode code points are numbered from one. Count spaces and punctuation. Use an empty `at` only for a unique occurrence on its line. In this example the second word begins after two spaces.

```json
{"reading":{"sources":["echo  echo"],"spans":[{"role":"repeat","range":{"line":1,"exact":"echo","at":"c7"}}],"quotations":[],"links":[]}}
```

With an existing character table, omit `sources` and provide inclusive `first` and `last` IDs for every range. The same second word can be selected with this call.

```json
{"reading":{"spans":[{"role":"repeat","range":{"line":1,"first":"c7","last":"c10"}}],"quotations":[],"links":[]}}
```

The standalone validator checks ID syntax, ordering, nesting and ownership. Draw and Chat also check the selections against the actual source length and reject endpoints on whitespace. When using `compose_board` with named parts, supply `start` and optionally `end` for an original bracket. Its literal comes from those parts. If you also provide `exact`, it has to match.

A quotation carries a role, a range including delimiters and a speaker location. It implies a directed arrow from the speaker to the opening. Other links use `tail`, `head` and `mode` (`directed` or `either`). These additional MCP commands validate structured evidence offline.

| Tool | Resource | Example arguments |
| --- | --- | --- |
| `validate_relations` | `whitescroll://schema/relations` | `{"reading":{"links":[["a","b","supplies"]]}}` |
| `validate_relations` | `whitescroll://schema/relations` | `{"reading":{"pairs":[["pier","gate"],["gate","pier"]],"directed":true}}` |
| `validate_network` | `whitescroll://schema/network` | `{"reading":{"edges":[{"source":"u","target":"v","caption":""}],"decision":"none","legend":false,"requiredJunctions":[]}}` |
| `validate_component` | `whitescroll://schema/component` | `{"reading":{"at":"c7"}}` |
| `validate_response` | `whitescroll://schema/response` | `{"reading":{"language":"English","edits":[],"loops":[{"id":"s1","support":"explicit","evidence":"Wait keeps the queue idle."}]}}` |
| `validate_response` | `whitescroll://schema/response` | `{"reading":{"language":"en","edits":[],"loops":[],"calculation":"required"}}` |
| `validate_operands` | `whitescroll://schema/operands` | `{"reading":{"name":"Cart","initial":9,"target":0,"speed":3,"evidence":"Cart moves from 9 to 0 at speed 3."}}` |

### Lesson comparison readings

The lesson continuation form of `validate_response` includes `calculation` and a `comparisons` array. A reading for two visible fields could be

```json
{"reading":{"language":"en","edits":[],"loops":[],"calculation":"qualitative","comparisons":[{"field":"f1","pairs":[]},{"field":"f2","pairs":[{"left":"measured","right":"zero"}]}],"scales":[],"weights":[]}}
```

Give one row per visible field, including headings. The contract permits 1 to 40 distinct field IDs and up to eight ordered pairs per field. Use an empty list for a field without comparisons. Use `measured` for a quantity with units, `scalar` for a unitless value and `zero` for literal zero. Include both bounds of an interval. If the reading is uncertain or exceeds these limits, return `{"reading":{"status":"unclear"}}`. The tool validates the reading structure and IDs. The lesson workflow separately checks field coverage and compatibility against the actual page before accepting it.

The continuation reviewer must supply `scales` and `weights`. Each accepts up to 16 claims. Use empty arrays when absent. Each claim gives a reviewed `field` ID and a continuous `quote` of up to 250 characters copied from that field.

- For a quantity multiplied directly by a positive factor, `sign` is `positive`, `negative`, `zero` or `unknown`. Record the multiplier as `factor` with `aboveOne`, `belowOne`, `one` or `positive` when its relation to one is unspecified. Report the text’s stated `trend` as `rises`, `falls` or `same`.
- For an explicit weighted mean, derive `sum(w*x) / sum(w)` from the underlying relationship. Classify the claimed weight by its `role` in that expression. Use `coefficient` for `w`, `share` for `w/sum(w)`, `value` for `x`, `product` for `w*x`, `total` for an aggregate and `other` for an unrelated quantity. Supply `named` for the stated weight and `coefficient` for the independently derived `w`. Each is a quantity kind ID of up to 48 characters. Omit owner and aggregate modifiers, compare shares before normalization and use identical IDs for the same quantity kind.

Direct clients may still submit the earlier comparison form without either of these arrays. The lesson reviewer requires the full form.

### Relationship checks

For plain, directed associations use `validate_relations` with `{"reading":{"pairs":[["a","b"]]}}`. Use triples for labels, conditions and events. To check a single interval use `validate_component` with `{"reading":{"bounds":[{"line":1,"first":"c7","last":"c10"}]}}`. For two disputed roles, `{"reading":{"selections":["r2","r3"]}}` chooses the second option in the first row and the first option in the second row. Each row has two distinct IDs in order. The application binds these IDs to the options for this call and verifies the chosen ranges.

For relationship headings, `validate_component` accepts `{"reading":{"heading":{"verdict":"supported","evidence":""}}}`. A disputed heading uses `relation`, `style` or `quantity` with an exact excerpt from the heading. Hosted generation asks the LLM API to clarify a conflict in a separate call without sending the earlier verdict. A change requires agreement on the type of conflict and matching or nested excerpts. The application can then build a neutral heading from the diagram’s existing relationship names. An explicitly supplied heading cannot be overwritten this way.

To review a bracket caption or a library icon, call `validate_component` with one assessment per subject, for example `{"reading":{"assessments":[{"id":1,"meaning":"a place","shown":"location","verdict":"match"}]}}`. Use the supplied one-based ID, a short independent description and a name from the available vocabulary. Use `mismatch` when no name fits and `unclear` when uncertain. The tool checks the structure. Draw and Chat separately check complete coverage against the actual marks before publication.

When the application requests a single component, it takes the complete variant for that field from the registered MCP schema. For example, a classification request accepts either `categories` or `{"reading":{"status":"unclear"}}`. An unrelated reading, even one valid for a different check, fails. Uncertainty also stops publication. DeepSeek and Sol receive the same restricted schema. The verifier enforces that schema locally for every provider before checking the evidence against the board.

If the proposed shape differs from the assessment, a second reader sees only the request, lines and numbered occurrences. It calls `validate_component` with a reading such as `{"reading":{"styles":[{"id":1,"style":"box"},{"id":2,"style":"underline"}]}}`. Include every ID once. Only matching readings can change the shapes. Captions, ranges, text and pointers stay fixed.

When a bracket caption repeats, a separate reader sees the text and numbered occurrences without the proposed captions. Call `validate_component` with a classification such as `{"reading":{"categories":[{"id":1,"category":"verb"},{"id":2,"category":"noun"},{"id":3,"category":"verb"}]}}`. Classify each occurrence once, up to ten occurrences. Use one term per category at the level of detail requested. A shared caption must always describe the same category. Within a source line, a category also has one consistent caption. Separate versions can use different captions for the same role. Each displayed caption still requires an affirmative assessment for that exact occurrence. Copies of a catalog icon can have different captions and positions. Each must match its own requested object and catalog name.

For a directed graph containing both plain and labeled edges, a reviewer can call `validate_relations` with `{"reading":{"edges":[["u","v",""],["v","w","service"]],"decision":"none"}}`. Use `choice` or `retry` only when the request specifies conditional outcomes. Each triple includes a caption string. In `render_relationships`, omit that third item for plain links.

Use `validate_network` for independent readings of a directed graph with a disputed fork or key. Provide one object for each directed connection. Use an empty caption for a plain edge. Set `legend` only for a key explaining edge types. A required `split` or `merge` must have distinct neighbors in the corresponding direction. The planner compares the full set of edges and preserves their endpoints when correcting a generated draft.

### Cartesian working

Call `render_geometry` with `op` set to `plane`. Put `work` alongside the points or curve in `args`. Supply measurements and coefficients only. The tool returns the calculation in `answer` and includes each step as editable text in `drawing`.

```json
{"op":"plane","title":"Survey","args":{"points":{"L":[1,2],"M":[4,6],"N":[7,1]},"paths":[["L","M","N","L"]],"work":{"unit":"cm","measures":[{"kind":"distance","refs":["L","M"]},{"kind":"triangleArea","refs":["L","M","N"]}]}}}
```

Use one common length unit or `""`. The tool squares that unit for areas. Each `distance` uses two distinct points. Each `triangleArea` uses three distinct noncollinear points. A measurement cannot be repeated by reversing its references.

```json
{"op":"plane","title":"Motion","args":{"curve":{"coefficients":[-2,12,0],"domain":[0,6],"features":[]},"work":{"symbols":["t","z"],"units":["s","m"],"solve":["maximum","laterZero"]}}}
```

Give axis symbols and units in horizontal, vertical order. Use bare variable names. An empty symbol defaults to `x` or `y` and an empty unit omits the unit. Choose up to three calculations from `vertex`, `minimum`, `maximum`, `zeros`, `laterZero` and `yIntercept`. Extrema include endpoints. `zeros` reports real roots on the closed interval and `laterZero` excludes the left endpoint. An unavailable requested point is an error. A solved turning point, roots and vertical intercept receive labels automatically. The same three-query limit applies to point measurements. A plane holds up to 12 legend rows with at most 38 characters per line of working.

For independent review, `validate_operands` accepts a `reading` with `curveWork` and a verbatim `evidence` excerpt. For named input points use `pointWork`, a list of `coordinates` with `name` and `xy`, the original `lengthUnit` word or symbol and `evidence`. The two work fields use the corresponding `work` schemas above. The length unit is empty when no units or measurements are requested. Hosted Draw and Chat check the request separately from the proposed drawing. Direct MCP calls use the supplied fields as given.

### Coordinates and transformations

For Cartesian reference lines, `render_geometry` accepts `{"op":"plane","title":"Survey","args":{"points":{"A":[2,3]},"guides":[{"axis":"y","value":-2}]}}`. A reviewer can call `validate_operands` with `{"reading":{"paths":[],"guides":[{"axis":"y","value":-2}],"reflections":[],"evidence":"Show y = -2"}}`. Each requested reflection supplies `original` and `image` point names and a `line` with the same axis and value format. The hosted planner binds the excerpt to the original request and checks the coordinates. For a straight construction, its independent review requires `paths`, `guides`, `reflections`, `translations` and `evidence`. Use empty arrays for absent features. Direct clients can still use the earlier guide-only format.

For a reflection in a coordinate axis, use `"xAxis"` or `"yAxis"` as the line in both tools. The x-axis fixes y at zero and the y-axis fixes x at zero. For a translated line, give its equation, for example `{"axis":"x","value":3}` for the vertical line x = 3.

```json
{"op":"plane","title":"Reflection","args":{"points":{"P":[2,5]},"construct":[{"kind":"reflection","name":"Q","refs":["P"],"line":"xAxis"}],"paths":[["P","Q"]]}}
```

Use these arguments with `render_geometry`. The tool computes Q at (2, −5). The path requests a connecting segment. Omit it for separate points. The plane uses one name per position, so a point on the mirror stays at its existing position and cannot receive a second name.

For a hosted review of this example, include `"paths":[["P","Q"]]` in the reading. Use `"paths":[]` for separate points. Copy all names exactly. The reader sees the original request without the proposed names or connections. Two agreeing readings can add a missing segment or guide. When both request separate points, the planner may remove generated connectors only if every path joins an original point to its verified reflection. If both readers request no extra guides and all proposed guides duplicate automatic axes, it can drop those duplicates. It cannot rename a point, remove another path or move an equation. Direct tool calls retain their explicit paths and guides.

For a translation supply the original position and signed displacement. Positive increments move right and up. The renderer computes both coordinates with exact affine arithmetic. With these `render_geometry` arguments, S moves to T at (1.5, 5).

```json
{"op":"plane","title":"Displacement","args":{"points":{"S":[4,2]},"construct":[{"kind":"translation","name":"T","refs":["S"],"delta":[-2.5,3]}]}}
```

Use `validate_operands` to read the starting pair and vector independently. Include a path only for a requested connection.

```json
{"reading":{"paths":[],"guides":[],"reflections":[],"translations":[{"original":"S","image":"T","start":[4,2],"delta":[-2.5,3]}],"evidence":"Move S(4,2) left 2.5 and up 3 to T."}}
```

For a convex polygon without axes, call `render_geometry` with the names in boundary order. Give 3–8 distinct names of up to four characters, one entry per marked right angle and an exact caption of up to 16 characters for each labeled side.

```json
{"op":"polygon","title":"Site outline","args":{"boundary":["R","S","T","U"],"rightAngles":["S","T"],"sides":[{"start":"R","end":"U","label":"20 m"}]}}
```

The layout is schematic. Length labels do not set the drawing scale. The renderer constructs the corners and checks every marked angle before drawing. The verifier compares the boundary, marked vertices and endpoint pairs independently. A different starting point or traversal direction gives the same boundary. An MCP reviewer sends the same three fields and a verbatim excerpt to `validate_operands`.

```json
{"reading":{"boundary":["S","R","U","T"],"rightAngles":["T","S"],"sides":[{"start":"U","end":"R","label":"20 m"}],"evidence":"Mark S and T as right angles and label RU 20 m."}}
```

### Continuous traces and crossings

For a quantity changing at a sequence of constant rates, call `render_geometry` with `op` set to `series`. Start at time zero with `initial` and give 1–15 ordered `phases`. Each phase has a positive `duration` and a signed `rate` per horizontal unit. A zero rate means the value holds steady. Use the same units throughout. Inputs and derived endpoints must be within ±1,000,000.

```json
{"op":"series","title":"Reservoir depth","args":{"lines":[{"name":"Depth","initial":1,"phases":[{"duration":4,"rate":1.5},{"duration":3,"rate":-2}]}],"units":["h","m"],"intersection":{"level":4}}}
```

The depth reaches 4 m after 2 h and again after 5.5 h. The renderer marks both positions and labels the changes in rate.

| `intersection` | Meaning |
| --- | --- |
| Omitted or `false` | Draw the traces without extra crossing marks. A single trace gets labels at its sample points or phase boundaries. |
| `true` | Require one unique meeting between two traces. |
| `"all"` | Mark all isolated meetings of two traces. |
| `{"level":4}` | Draw a horizontal reference at the supplied value and mark every isolated contact of one trace with it. |

Shared endpoints count once. A crossing request must have at least one isolated result, at most eight, and room for all markers and labels. Overlapping intervals, indistinguishable positions and layouts exceeding 64 marks are rejected. The renderer keeps the original endpoints and orders the crossing coordinates from left to right.

To show only changes of slope, set `turnsOnly` to `true` on one trace, with `intersection` omitted or `false`. The line keeps every measurement. A straight run through several samples gets no extra marks. Both ends of an interior pause are turns. A trace with no changes of slope cannot satisfy this request.

```json
{"op":"series","title":"Tank level","args":{"lines":[{"name":"Water","points":[[0,2],[1,4],[3,8],[6,8],[7,5]]}],"units":["min","cm"],"turnsOnly":true}}
```

This marks (3, 8) and (6, 8). Use the same `turnsOnly` flag with `intersection` set to `false` in the independent reading.

Use `validate_operands` with `traces`, `intersection` and a verbatim excerpt. Keep the given phases in order. For a trace given as observations use `samples` with `x` and `y` instead of `phases`.

```json
{"reading":{"traces":[{"name":"Depth","initial":1,"phases":[{"duration":4,"rate":1.5},{"duration":3,"rate":-2}]}],"intersection":{"level":4},"evidence":"Depth starts at 1 m, rises at 1.5 m per hour for 4 hours, then falls at 2 m per hour for 3 hours. Mark every time it reaches 4 m."}}
```

### Measured polygons

Use `render_geometry` with `op: "polygon"` for a single closed outline made of horizontal and vertical sides. Each side gets an exact length label. The renderer uses the same scale on both axes.

For a rectangle with corners removed, supply the **uncut** width and height and a `cuts` array. Give each cut's horizontal width and vertical height. Use each of `topLeft`, `topRight`, `bottomRight` and `bottomLeft` at most once. Use `[]` for an intact rectangle. The cuts must leave a positive length on every outside edge.

```json
{"op":"polygon","title":"Worktop","args":{"width":18,"height":10,"unit":"in","cuts":[{"corner":"bottomRight","width":5,"height":4}]}}
```

For a perimeter walk, supply 4–12 `steps` including the closing side. Directions refer to the page. Turn at every vertex. Use `null` for at most one unknown horizontal length and one unknown vertical length. In this example the closing lengths are 13 in to the left and 10 in up.

```json
{"op":"polygon","title":"Perimeter","args":{"unit":"in","steps":[{"direction":"right","length":18},{"direction":"down","length":6},{"direction":"left","length":5},{"direction":"down","length":4},{"direction":"left","length":null},{"direction":"up","length":null}]}}
```

In both forms, use positive numbers up to 1,000,000 and a single `unit` of up to six characters. Use `""` when no unit was given. Every side must be positive and the perimeter must close without self-intersections or touching nonadjacent sides. The renderer rejects lengths that would round at eight significant digits, edges shorter than 24 board units after scaling, and layouts without space for the labels.

For independent review, call `validate_operands` with the same form and a verbatim `evidence` excerpt. Preserve the original givens, including unknown lengths. The reviewer may start a walk at a different vertex or traverse it in reverse. Mirroring the shape or replacing an unknown with a computed value changes the reading.

```json
{"reading":{"width":18,"height":10,"unit":"in","cuts":[{"corner":"bottomRight","width":5,"height":4}],"evidence":"Draw an 18 by 10 in worktop with a 5 by 4 in cut at bottom right. Label each edge."}}
```

### Charts and motion

A number line uses one scale for all components. Order is immaterial. Each component must have at least one finite endpoint. The renderer rejects overlaps, touching intervals and endpoints too close to label. The four-component limit leaves room for endpoint circles and a caption within the 64-mark limit. An independent `validate_operands` reading supplies the complete `intervals` list and a verbatim `evidence` excerpt. Every endpoint, direction and inclusion flag must agree.

### Curves and lines

For a quadratic on a closed interval, use `render_geometry` with `{"op":"plane","title":"Quadratic","args":{"curve":{"coefficients":[2,4,-6],"domain":[-4,3],"features":["vertex","zeros"]}}}`. The three coefficients give the terms of ax² + bx + c in descending order. Use `features` to select the vertex, zeros, `yIntercept` or endpoints. With no working requested, an empty list draws just the curve and axes. Keep point paths and curves in separate requests. A reviewer can pass the same `curve` and a verbatim `evidence` excerpt inside the `reading` field of `validate_operands`. A conflicting interval, equation or geometry type stops publication. Changing requested labels requires two agreeing readings.

For a quadratic and one or two affine lines on the same axes, include `lines` inside `curve`. Each line represents y = slope × x + intercept. Set `domain` to `"auto"` to fit the vertex, real zeros and intersections when the request gives no bounds. To label domain endpoints, supply explicit bounds. Select `symmetryAxis` for the vertical symmetry line and `intersections` for labeled crossings with the affine lines. A tangent gets one point. With no real crossing the lines and curve still appear. The renderer rejects duplicate lines and crowded labels.

```json
{"op":"plane","title":"Line and curve","args":{"curve":{"coefficients":[1,0,0],"domain":"auto","lines":[{"slope":1,"intercept":2}],"features":["vertex","symmetryAxis","intersections"]}}}
```

The line and parabola meet at (−1, 1) and (2, 4). A reading that omits the line or changes its coefficients fails verification. The same `curve` shape is accepted by `validate_operands` with verbatim evidence.

For a pie chart, call `render_geometry` with `{"op":"pie","title":"Blend","args":{"total":50,"unit":"g","parts":[{"name":"Oats","value":35},{"name":"Seeds","value":null}]}}`. Give 2–5 distinct names in order, each up to 16 characters. Preserve explicit names in full. For categories described in prose, keep modifiers that identify the choice and exclude grammar linking it to the amount. Use one unit throughout, including a stated count unit. Use `""` for bare counts. In model-generated charts, an independent `plotMeasure` reading checks the ordered known amounts, the stated total and their common unit. Pie charts do not convert units. Use `null` for an unstated total when every amount is known. A positive stated total permits one unknown amount. The renderer computes the remainder and percentages, then links each nonzero sector to its legend row. Zero amounts stay in the legend.

For requested central angles, include `args.angles` as distinct one-based indices
of parts in ascending source order. Omit it or use `[]` to display no angles.
Each selected sector shows its exact share multiplied by 360°, including 0° for a
zero amount. Rounded percentages carry an approximation sign. Lesson drawings
place the same numbered legend below the circle. Their smaller radius can prevent
a narrow sector from fitting. Each nonempty arc must be at least 5 drawing units
long and adjacent number labels must be at least 38 units apart in either layout.

For a labeled scatter plot, use `{"op":"scatter","title":"Field readings","args":{"samples":[{"name":"East","x":1,"y":3},{"name":"West","x":2,"y":6}],"xLabel":"day","yLabel":"rain (mm)","guide":{"axis":"y","value":3,"select":"ge"}}}` with `render_geometry`. Give 1–8 distinct names and use `""` for any unnamed axis. Use `null` to omit the guide, `x` for a vertical guide or `y` for a horizontal one. The comparison `lt`, `le`, `eq`, `ge` or `gt` selects points to circle. Use `none` for the line alone.

For signed changes, call `render_geometry` with `{"op":"bars","title":"Water level changes","args":{"initial":12,"readings":[16,13,17],"unit":"cm","labels":[],"highlight":"max"}}`. The three changes are 4, −3 and 4 cm. Both maxima get a star. Use a stated starting value for consecutive changes or `null` for direct values. Supply 1–8 readings in order, an exact unit or `""`, and one distinct label per reading or `[]` for numbering from 1. Choose `min`, `max` or `none`. A zero value has a tick at the origin.

For running totals, use `render_geometry` with `{"op":"bars","title":"Water levels","args":{"initial":12,"changes":[4,-3,4],"unit":"cm","labels":["Start","Morning","Noon","Evening"],"highlight":"max"}}`. This displays 12, 16, 13 and 17 cm. Supply 1–7 signed changes, omitting `readings`. Include the initial stage in the labels or use `[]` for numbering. The independent `validate_operands` reading uses the same data plus a verbatim `evidence` excerpt. Keep every signed change in order. A shortened stage name can expand only to a unique source caption at the same position after two independent readings agree.

For transport with several origins or destinations, call `render_relationships` with `op` set to `network` and `directed` set to `true` inside `args`. Give one link per immediate connection. Reuse each junction ID across all incoming and outgoing links. Use `flow` for physical paths with shared terminals and `circuit` for a single DC supply. Omit electrical ratings unless specified.

For a physical flow, start with `validate_relations` and `{"reading":{"flowTopology":{"inlet":"splitAfterSource","outlet":"mergeAtSink"}}}`. The inlet is `splitAtSource` or `splitAfterSource`. The outlet is `mergeAtSink` or `mergeBeforeSink`. Both are required. A common destination does not imply a separate collector. This reading takes no names or IDs. If either end is uncertain, use `{"reading":{"status":"unclear"}}`.

When the draft may lack a separate stop, read only the affected sides. Send `{"reading":{"flowStops":[{"side":"inlet","terminal":"Reservoir","junction":"Fork"}]}}`. For an outlet row, the terminal is the sink and the junction is the upstream collector. Each side occurs at most once. The hosted verifier checks exact source text, uniqueness and agreement of two readings before adding a missing stop. A valid MCP shape alone cannot certify the source. The earlier `flowEnds` list-pair format remains available to existing clients.

For branches with common endpoints, a `flowSections` reading separates the shared inlet path, the individual paths and the shared outlet path. Include the split at the end of `fromSource` and the merge at the start of `toSink`. When the terminal itself splits or collects, its section contains that terminal alone. An empty inner path represents a bypass.

```json
{"reading":{"flowSections":{"fromSource":["Reservoir","Fork"],"paths":[["North filter"],["South filter"]],"toSink":["Tank"],"blocked":[],"placements":[]}}}
```

The host concatenates the three parts for each branch and compares complete ordered routes. It can ask whether two source excerpts refer to one stop only when a single unmatched name has a unique longer or shorter source phrase. The clarification sees those two phrases, never the internal keys. A missing stop or a changed path still fails.

During hosted route review, use exact names from the request as identifiers. The reader receives the request alone. The vocabulary of proposed names, board IDs and mapping stay local. The verifier checks every branch, valve and placement reference against this vocabulary before binding it to the graph. The same names may appear on several paths. The model receives no proposed routes or blocked set.

The tool removes one exact overlap at each cut between a shared section and a branch. It rejects internal repeats, a branch made entirely of overlaps and duplicate routes. Write an empty bypass explicitly as `[]`.

For a disputed intermediate stop, call `validate_relations` with one `flowLinks` row per requested directed pair.

```json
{"reading":{"flowLinks":[{"start":"Reservoir","end":"Filter","kind":"segment","literal":"pipe"}]}}
```

Use `port` for an unnamed opening, `segment` for a passive conduit, `stop` for a device or junction and `direct` for a connection without a stated part. Only `direct` takes an empty `literal`. The hosted verifier can request a single missing quote for a port or segment. It preserves the other fields and requires a second matching reading.

For a term repeated across branches, make separate `validate_relations` calls for the physical arrangement and the display request. Keep each excerpt verbatim. For example, a single request can say that the branches have separate pipes and ask for a label on each one.

```json
{"reading":{"flowOwnership":"individual","kind":"segment","evidence":"each branch has its own pipe"}}
```

```json
{"reading":{"flowDisplay":"showPart","evidence":"label each pipe"}}
```

* `flowOwnership` records whether each branch has its own instance (`individual`) or the branches share one (`shared`). Choose `kind` from `port`, `segment` and `stop` using only the physical facts. Quote the term and the words establishing ownership.
* `flowDisplay` uses `showPart` when any of the parts under review needs its own symbol, caption, value or other detail. Use `plainLink` for an explicit instruction to draw bare connections. Both choices need a quoted instruction. If there is no display requirement, return `{"reading":{"flowDisplay":"unspecified","evidence":""}}`.
* Use `{"reading":{"status":"unclear"}}` for uncertainty. An uncertain instruction cannot establish that no instruction was given.

Direct calls validate each reading independently. Hosted review also checks the quotes against the request. A clarification can repair a quote only while preserving the decision. An ordinary connection requires matching physical readings and a compatible display decision. For a repeated term, two separate calls read the full request. Both must establish individual ownership and a passive role. Either call may identify an unnamed opening or a passive conduit because the final plain line carries no part label. The proposed device paths must agree exactly. A request to draw bare lines cannot split a shared junction. The older combined `flowUsage` form remains available to direct clients. Hosted review uses the separate fields.

For directed networks with several origins or destinations, the verifier checks whether the terminal names on each side appear in the request. If a side contains unverified labels, the verifier asks for `networkOwners` using only the original request and the names of the sides to inspect. Report each source or sink owner once. A device can have several openings. Use an empty list for a side outside the review.

```json
{"reading":{"networkOwners":{"sources":["Reservoir"],"sinks":["East tank","West tank"]}}}
```

The host compares the source-backed lists with the proposed endpoint labels before exposing a vocabulary to the relationship reader. An invented label or extra owner blocks publication.

For physical flow diagrams, `validate_relations` accepts a reading with `branches`, `blocked` and `placements`. Write each branch as a complete ordered path of IDs. Include the source, outlet, shared junctions, valves and idle components wherever the path traverses them. The hosted check compares the full paths to the proposed routes. For the example below, the corresponding reading is `{"reading":{"branches":[["b","j","k","y"],["a","j","k","x"]],"blocked":[],"placements":[]}}`.

For complete unblocked paths, `render_relationships` also accepts `{"op":"flow","title":"Water routes","args":{"labels":{"a":"North","b":"South","j":"Collector","k":"Header","x":"East","y":"West"},"routes":[["a","j","k","x"],["b","j","k","y"]],"blocked":[],"merge":"j","split":"k"}}`. The two source paths share a directed segment. The five distinct edges are retained once each. Paths must form one connected, acyclic flow. Use `network` for independent routes. Closed valves, explicit parallel branches and circuits require common terminals.

For bilingual quotation marks, send `validate_text_marks` a reading such as `{"reading":{"sources":["Mei说“Ready”"],"spans":[],"quotations":[{"role":"speech","range":{"line":1,"exact":"“Ready”","at":""},"speaker":{"line":1,"exact":"Mei","at":""}}],"links":[]}}`. A unique literal uses an empty `at`. Specify a one-based character ID for repeated text. Supply each attribution once under `quotations`. An identical ordinary mark at the same position shares that annotation. Conflicting roles, multiple owners, and a speaker overlapping their own quotation fail validation.

In hosted Draw and Chat a separate model reading starts from the request without the proposed chart. For bars, pie, scatter and interval diagrams, `validate_operands` takes the geometry arguments plus a verbatim `evidence` excerpt inside `reading`. For an ordinary chart it accepts `{"reading":{"chartType":"bar","points":[{"x":"Day","y":6},{"x":"Night","y":4}],"evidence":"Bar chart of Day 6 and Night 4"}}`. Use numeric x values for coordinates. The reviewer checks the form and ordered measurements. A display correction needs two agreeing readings and must preserve the original data. Direct typed renderer calls validate their arguments offline and do not call a model.

For constant levels on intervals, use `render_geometry` with `{"op":"piecewise","title":"Levels","args":{"segments":[[-2,1,5,true,false],[1,4,8,true,true]],"domain":[-2,4,true,true]}}`. Each row gives the lower and upper bounds, the level, and two booleans for membership at the left and right endpoints. A continuous domain requires exactly one owner at each interior boundary. Without a domain the renderer allows gaps.

For the independent reading, `validate_operands` accepts `{"reading":{"segments":[{"low":-2,"high":1,"value":5,"includeLow":true,"includeHigh":false},{"low":1,"high":4,"value":8,"includeLow":true,"includeHigh":true}],"evidence":"5 on [-2,1) and 8 on [1,4]"}}`. For sloped branches replace `value` with both `slope` and `intercept`. Copy the evidence from the original request. The application checks the ordered measurements and every endpoint, including the two outer bounds. A change to membership requires a second matching reading. A disagreement about the bounds, levels or coefficients stops publication.

An independent API reading can establish that a sketch requires another representation. The one correction request then uses only the registered tool and argument schema for that operation on native tool providers. Structured responses must satisfy the same operation check. Unclear readings and malformed calls stop the request.

If a chart uses numeric coordinates and the independent reading uses fully written tick labels, the API can clarify the axis through `validate_component`. The `coordinateAxis` reading includes `axis` and ordered `ticks`. Each tick supplies the original `label`, numeric `value`, exact whitespace `gap` and `axisFirst` flag. The renderer retains all original points. A change to a name, coordinate, order or reading fails verification.

For a bar or line chart with the signed percentage change from the first reading to the last, call `render_plot` with `{"op":"chart","title":"Output","args":{"type":"line","points":[["First",60],["Last",45]],"change":{"kind":"percent","unit":""}}}`. Supply the original measurements. For a positive baseline the renderer computes the relative change with exact fractions and marks rounded values with ≈. A zero baseline preserves the chart and labels the change undefined, including when the final value is also zero. Negative baselines are unsupported. The chart, board marks and SVG all use the same comparison. The corresponding `validate_operands` reading includes the same `change` object. This operation compares endpoints only.

For the greatest rise or fall between adjacent readings, call `render_plot` with `{"op":"chart","title":"Run","args":{"type":"line","points":[["A",8],["B",6],["C",4]],"change":{"kind":"fall","unit":"m"}}}`. Use `rise` for the greatest positive increase. Use 2–12 ordered readings on a line or bar chart and an empty unit for unitless data. The renderer computes all tied intervals from the measurements. If there is no change in the requested direction the operation returns an error. Omit `change` on ordinary charts.

For this example the independent reader can call `validate_operands` with `{"reading":{"chartType":"line","points":[{"x":"A","y":8},{"x":"B","y":6},{"x":"C","y":4}],"change":{"kind":"fall","unit":"m"},"categorySpan":"","evidence":"A 8 m, B 6 m, C 4 m"}}`. Use `{"kind":"none","unit":""}` when no comparison was requested. If only the bounds of a conventional sequence are explicit, quote the entire range in `categorySpan`. An independent `validate_component` reading such as `{"reading":{"categorySpan":"April through June","orderedLabels":["April","May","June"]}}` must agree on all names in order. It cannot supply missing measurements.

To compare spans, call `render_geometry` with `{"op":"ranges","title":"Availability","args":{"bars":[{"name":"East","start":"8:05","end":"9:30"},{"name":"West","start":"8:50","end":"10:00"}],"unit":"clock","overlap":true}}`. Use 2–6 distinct names and increasing endpoints on one scale. Clock times use the same day and 24-hour notation, with `24:00` allowed as an end. Numeric endpoints use one shared unit or `""` for a unitless scale. Set `overlap` to show the length shared by every bar, in minutes for clocks. Touching or separated bars have zero overlap. A reviewer can pass the same three fields plus a verbatim `evidence` excerpt under `reading` to `validate_operands`.

For a shared-axis plot, `validate_operands` accepts `{"reading":{"traces":[{"name":"Level","initial":20,"rate":-2,"target":8}],"intersection":false,"evidence":"Level drops from 20 to 8 at 2 units per hour"}}`. For explicit samples, give each trace a `name` and ordered `samples` of `{"x":0,"y":20}` objects instead. The hosted planner compares the independently read coordinates with the series used by the plotter. A correction to a constant rate must preserve the name, starting position, destination and axis units.

For uniform motion, `render_geometry` accepts `{"op":"series","title":"Motion","args":{"lines":[{"name":"Cart","initial":9,"target":0,"speed":3}]}}`. Specify either a positive speed toward the target or a signed `rate`. A signed rate must already point toward the target. Use `points` for paths with turns or pauses. The renderer computes the coordinates.

### Words and characters

To draw a single copied word with one arrow, call `compose_board` with the compact `annotate` form.

```json
{"op":"annotate","title":"Missing verb","args":{"copy":{"source":"Ray chose figs and Lu dates.","word":"chose","beforeGap":"Ray chose figs and Lu","from":"inserted","to":"printed"}}}
```

Use the original sentence, including punctuation and internal spaces. Copy the text preceding the insertion into `beforeGap`. If the word occurs more than once, supply `beforePrinted` with the prefix up to the intended original occurrence. Choose distinct `from` and `to` roles. For additional marks use the full `lines`, `spans` and `pointers` form.

### Lessons and follow-ups

Use the same `topic` for `plan_outline`, `generate_lesson` and `ask_tutor`. For example, start with `{"topic":"How does a map show a winding path?","level":"Beginner"}` in `plan_outline`.

For automatic visual selection, call `plan_diagram` with `{"prompt":"Map the dependencies in a publishing workflow","visuals":true}`. The model can return a card plan, an editable `title` and `drawing`, a validated `graphic` or an `image` suggestion. A suggestion does not submit an image job. Optional `art` and `icons` fields on automatic cards reference the illustration library. Omit `visuals` for the original card-only result. In board chat, `ask_tutor` accepts `"board":true,"visuals":true` to enable the same graph and image proposals.

For an ordinary guided lesson, call `generate_lesson` with `{"topic":"Calculate the amount of substance for 24 g with molar mass 12 g/mol.","level":"Intermediate","index":0,"outline":[],"slide_count":3,"images":"none","guided":true,"sceneVersion":1}`. A numerical page uses a registered calculator for its working, example and quiz. The server validates and executes the operation locally. A qualitative page can quote quantities supplied in the topic. Neither mode requires an image provider.

For a guided SVG lesson, call `generate_lesson` with `{"topic":"Reading a quadratic graph","level":"Intermediate","index":0,"outline":[],"slide_count":"auto","svg":true,"images":"none","guided":true,"sceneVersion":1}`. On the next page, increment `index`, append the returned heading to `outline` and reuse `slide_count`. Follow [Lesson history](#lesson-history) for `priorStudy` and `stepHistory`. The server checks the order and recalculates supported marks with either MCP handshake.

Guided SVG slides can also include a `view` on each step. Copy the complete sequence when passing history to either tool, for example `{"steps":[{"stepId":"1.1","strokes":2,"cue":"Source","view":"figure"},{"stepId":"1.2","strokes":5,"cue":"Next link","view":"change"},{"stepId":"1.3","strokes":5,"cue":"Continue","view":"keep"}]}`. The first step can show all revealed marks (`figure`) or follow additions (`change`). Later steps can also preserve the preceding region while including additions (`keep`). Older slides can omit the entire sequence. The browser computes the zoom from the actual screen and label sizes. Pan or zoom to take control, then use Fit to resume automatic framing. The class stores the choices without device coordinates.

Use **Jump to…** on a guided page to start at any step, including one with no card, the worked example or the quick check. Pause keeps the current drawing on screen. A prediction with `hold: true` keeps its new marks and card hidden until the cue ends. A safe illustration appears at `imageCue.first` even during a prediction. An illustration with `containsAnswer: true` waits for **Show answer**.

For a text annotation, a returned step can include `"fold":[2,4]`. Collapse those inclusive zero-based drawing marks only for that step. Keep the original text and coordinates for the next step. A returned `figureReason` explains a deliberate change of diagram and starts a fresh set of object identities. Both fields belong to playback. Omit them from `stepHistory`.

For a linear process, a returned study can look like `{"version":1,"op":"workflow","args":{"labels":{"a":"Draft","b":"Edit","c":"Publish"},"order":["a","b","c"]}}`. The board draws an arrow for every adjacent pair. Pass the whole study as `priorStudy` on the next page. A workflow has two to six stages. Each stage ID appears once in the order.

On an uncached hosted guided SVG page, the model reads the original topic and page number before proposing a slide. A typical opening uses two provider requests. The proposal combines narration, cards and diagram. For an unchanged measured diagram, the first response can supply the heading, language, card schedule and views. The server then builds the page directly from the validated prior study. This takes one request when all fields are valid. Local inference and opening a saved page do not trigger the extra reading.

The generator independently identifies bracket boundaries, curve inputs and circuit measurements. It also chooses between a workflow and a physical network on a new diagram. When comparable readings disagree, a fresh request reviews the disputed inputs without seeing the candidates. A third conflicting measurement or bracket stops publication. A malformed reading may need a separate repair. The server can also request one correction for missing slide components.

Lean checks the selected text occurrence, ordered measurements and page transition against the typed requirements. For example, a clause can end before the final period while the source keeps its punctuation. A literal bracket can include that period. Where the request names complete paths, the checker matches the ordered devices to distinct routes, allowing intermediate junctions. The same model can still misinterpret the request twice or omit a requirement.

For diagnostics, the final lesson event reports `pageChecks` and `slideProposals` on these pages. An unchanged measured page can have `slideProposals: 0`. Optional `comparedInputs`, `reviewedInputs`, `readingRepairs`, `pathChecks` and `repaired` identify the checks and corrections that ran.

For a follow-up, `ask_tutor` also accepts public lesson steps. For example, send `{"topic":"Plant growth","level":"Beginner","board":true,"page":"Seeds","question":"What changed?","lessonIndex":0,"stepHistory":[{"steps":[{"stepId":"1.1","strokes":0,"cue":"Dry seed"},{"stepId":"1.2","strokes":0,"cue":"Seed after watering","edited":true}]}]}`. Use the zero-based lesson index and include every completed page through that page. During a partial reveal, omit the current page and put only revealed material in `context`. If no pages are complete, omit both history fields. The browser refreshes these inputs on each request, including after undo or redo. An edited cue records public wording. It cannot change a computed value. Omit a study when the user has detached or removed the diagram.

#### Lesson reviews

Read `whitescroll://schema/statement` and send each review as a separate `validate_statement` call. For a conceptual follow-up, a page review can supply `goal`, `givens`, `conditions`, `units`, `novelty`, `factual` and `evidence`. Check disclosure separately with only the prompts visible. For example, use `{"reading":{"leakage":"match","evidence":"Ask a new practice question."}}` when the quoted words occur in the request. The older `brevity` and `evidence` reading remains available.

| Review | Example arguments |
| --- | --- |
| `lessonChoices` identifies the selection task for each question, without seeing the answer | `{"reading":{"choices":[{"field":"steps.0.say","basis":"reported","demand":"unique","count":"one"},{"field":"question","basis":"classified","demand":"any","count":"many"}]}}` |
| `lessonBounds` extracts limits from the request and available paths | `{"reading":{"length":[{"fields":["notes"],"unit":"sentences","relation":"atMost","count":2,"evidence":"Use at most two sentences for the summary."}]}}` |
| `lessonRedundancy` nominates removable wording on the page | `{"reading":{"redundancy":"mismatch","field":"notes","evidence":"To repeat the same point,"}}` |
| `lessonRevision` assesses a candidate against the original field | `{"reading":{"candidate":"1","meaningPreserved":"match","improved":"match"}}` |

- For `lessonChoices`, copy each assigned field once. A `reported` question asks which items a source identifies. A `classified` question asks which items satisfy a property. Count the eligible occurrences (`zero`, `one`, `many`) independently of the requested selection (`unique`, `any`, `all`). Use `other` with `none` and `na` for questions outside this task. Use `ambiguous` with `none` and `na` for conflicting readings with different answers.
- For `lessonBounds`, use an empty `length` list when the request sets no explicit character or sentence limit.
- If `lessonRedundancy` finds no repetition, return `match`, an empty `field` and a request excerpt.
- For `lessonRevision`, select `1`, `2` or `reject`. An independent `lessonField` review checks the assigned requirement against a quotation from the target field. For a `selection` objection, quote the assigned question.

Return `{"reading":{"status":"unclear"}}` when uncertain. A schema-valid reading alone cannot authorize an edit. See the [guard audit](lean-runtime.md#guard-audit) for binding and counting rules and [claim reviews](#claim-reviews) for factual and scope checks.

### Networks and routes

For connections between named entities, use `render_relationships` with editable links. A source reader can submit `{"reading":{"status":"network"}}` to `validate_sources`. Automatic Draw and board Chat confirm this interpretation independently before replacing a proposed sketch. A direct call to `compose_board` keeps the requested sketch.

```json
{"op":"network","title":"Dependencies","args":{"labels":{"a":"Design","b":"Build","c":"Review"},"directed":true,"links":[["a","b"],["b","c"]],"checks":[]}}
```

Use explicit graph fields for offline styles. A text instruction uses the selected model, including when a graph is supplied. Only the instruction goes to the model.

When the relationships are known, call `render_relationships` with `op`, `title` and `args`. It validates the connections and returns the editable graph, marks and SVG locally. Use `network` for links between named nodes, including arrows to separate destinations. Use `flow` for complete physical routes or `circuit` for a DC circuit. Unblocked flow paths with one inlet and distinct terminal destinations can render as directed links. Blocked or explicitly parallel paths must rejoin. Optional `split` and `merge` IDs must match the actual junctions.

For state diagrams `validate_component` accepts a `transitions` reading. Each row identifies the state IDs `before` and `after` and a verbatim `evidence` excerpt. A state-preserving action uses the same ID twice. The reviewer sees the original request and state vocabulary with event captions withheld. When a separate action enters that same state, quote distinct clauses for the entry and the unchanged state. Overlapping excerpts or repeated excerpts without enough context to identify the occurrence stop verification.

Networks use arrows by default. For plain lines set `directed` to false, give each unordered pair once, and omit transition rules, junctions and source or sink marks. For example, call `render_relationships` with these arguments.

```json
{"op":"network","title":"Connections","args":{"labels":{"x":"North","y":"South","z":"Depot"},"links":[["x","z"],["y","z"]],"directed":false,"checks":[]}}
```

The same `directed` flag is available on the graph passed to `render_graphic`. For an independent reading, submit `{"reading":{"directed":false,"pairs":[["z","x"],["y","z"]]}}` to `validate_relations`. The reader can also include direction with `links` or `events`. Events require arrows. When a reading omits direction, the verifier requests that property separately through `validate_component` using a reading such as `{"reading":{"directed":false}}`. Removing arrows requires two matching readings. An unordered pair alone cannot establish an arrow's direction.

Use `nodeMark` on a directed network to highlight all sources (no incoming edges) or sinks (no outgoing edges). Omit it or use `none` for an ordinary graph. Supply the original labels and direct links. The renderer computes the selection and adds a star and contrasting color to each matching node. A self-loop counts in both directions, while an isolated node has neither. Rerender the graph after changing its links to refresh the marks.

For a route through required places, send `render_relationships` the ordered endpoints and waypoints in `nodeMark.stops`. Use 3–12 distinct IDs. Each leg highlights the minimum-hop connections, including ties, without passing another required stop out of order. If any leg fails, the entire query fails. Other vertices may appear on more than one leg.

```json
{"op":"network","title":"Route via Mill","args":{"labels":{"a":"Bridge","b":"Mill","c":"Pier","d":"Lock"},"links":[["a","c"],["a","b"],["b","d"],["d","c"]],"checks":[],"directed":true,"nodeMark":{"kind":"via","stops":["a","b","c"]}}}
```

For an undirected graph use `neighbors` to circle all direct partners of a vertex. Either endpoint may name the vertex. The same mark and direction apply to `validate_network` and `validate_relations` readings.

```json
{"op":"network","title":"Shared projects","args":{"labels":{"a":"Art","b":"Music","c":"Design"},"links":[["a","b"],["b","c"]],"checks":[],"directed":false,"nodeMark":{"kind":"neighbors","node":"b"}}}
```

```json
{"op":"network","title":"Inputs and outputs","args":{"labels":{"x":"North","y":"South","z":"Depot"},"links":[["x","z"],["y","z"]],"checks":[],"nodeMark":"sources"}}
```

For a separate reading, `validate_relations` accepts `{"reading":{"pairs":[["x","z"],["y","z"]],"nodeMark":"sources"}}`. Use the same optional field with `links`, `events` or `validate_network`. A separate `validate_component` call can confirm just the requested property with `{"reading":{"nodeMark":"sinks"}}`. The model selects the property without naming the matching vertices.

For directed queries, give `nodeMark` a structured value. `{"kind":"incoming","node":"z"}` circles the direct predecessors of `z`. Use `outgoing` for direct successors. `{"kind":"shortest","source":"x","target":"z"}` highlights every edge on a minimum-hop route, including ties. The two IDs must differ. An unreachable destination, an empty neighbor set or a conflict with a route color legend produces an error. The calculation ignores edge captions and uses unit costs.

The independent reader can return direction and the query together. For example, call `validate_network` with the following arguments.

```json
{"reading":{"edges":[{"source":"x","target":"z","caption":""},{"source":"y","target":"z","caption":""}],"directed":true,"decision":"none","legend":false,"requiredJunctions":[],"nodeMark":{"kind":"incoming","node":"z"}}}
```

```json
{"op":"flow","title":"Water filters","args":{"labels":{"a":"Inlet","b":"Divider","c":"Filter C","d":"Filter D","e":"Collector","f":"Outlet"},"routes":[["a","b","c","e","f"],["a","b","d","e","f"]],"blocked":[],"parallel":true,"split":"b","merge":"e"}}
```

For a state that can remain unchanged, pair a labeled self-loop with a matching `stays` entry. Automatic Draw and Chat proposals must also quote the original request in `evidence`. Direct `render_relationships` calls can omit `stays` for compatibility. Use `flow` or `circuit` for physical blockage.

```json
{"op":"network","title":"Door states","args":{"labels":{"c":"Closed","o":"Open"},"links":[["c","o","Push"],["o","o","Push"]],"checks":["return"],"stays":[{"node":"o","event":"Push","evidence":"Pushing an open door leaves it open."}]}}
```

### Circuit diagrams

For an editable DC schematic, call `render_relationships` with `op: "circuit"`. In the compact form, declare every component once. The shared `feed` starts at positive and the shared `tail` ends at negative. Put one series chain in each entry of `branches`, in display order. Every branch needs a lamp or resistor. Give switches an explicit `open` boolean. Supply `volts` on the circuit and `ohms` on individual loads only when known.

```json
{"op":"circuit","title":"Power distribution","args":{"feed":[{"id":"p","label":"Source","role":"positive"},{"id":"enable","label":"Main","role":"switch","open":false}],"branches":[[{"id":"left","label":"Sensor","role":"resistor","ohms":15}],[{"id":"right","label":"Indicator","role":"lamp"}]],"tail":[{"id":"n","label":"Return","role":"negative"}]}}
```

The renderer adds a junction when a common device connects directly to several branches. The limit of 12 parts includes these junctions. The complete-route form remains available. Give each component a type in `components`. Use a single route through every load in series, or one complete route per parallel branch. Routes start at the positive terminal and end at the negative terminal. An open switch belongs in `blocked`. Its branch retains its wires and loses its current arrows.

```json
{"op":"circuit","title":"Parallel branches","args":{"labels":{"p":"Supply","k":"Switch","a":"Lamp","b":"Heater","n":"Return"},"components":{"p":"positive","k":"switch","a":"lamp","b":"resistor","n":"negative"},"routes":[["p","k","a","n"],["p","b","n"]],"blocked":["k"],"loads":["a","b"],"parallel":true,"volts":12,"ohms":{"b":6}}}
```

For automatic planning, explicit device order takes priority. Within a branch or shared lead whose series order is unspecified, the planner and reader put switches before loads and preserve mention order within each group. Direct calls keep the supplied order.

In the full schematic the renderer appends `ON` or `OFF` to each lamp name. A lamp is on if at least one complete supply path through that lamp has no open switch. This ideal circuit indication requires no voltage or resistance. Give the original name and switch state as inputs. The renderer keeps the derived state separate from saved component names.

Use `junction` where wires meet and `wire` for an intermediate connection. The returned graph keeps ratings and types under `circuit`. Its `paths` and `edges` describe the external wiring. The separate `cell` mark draws the source. The schematic places the supplied voltage at the positive terminal and each supplied resistance on its load, even when a switch is open. With insufficient ratings, the renderer leaves unknown currents unnumbered. Older graphs without component types retain their general network layout.

### Gauges and partitions

For a vertically calibrated gauge, give `render_geometry` one or two scales in left-to-right order and one measured level. The drawing places every tick and the filled region on a common physical axis.

```json
{"op":"gauge","title":"Reservoir","args":{"scales":[{"unit":"L","start":0,"end":2,"step":0.5},{"unit":"cL","start":0,"end":200,"step":25}],"level":{"unit":"mL","value":1250},"vessel":true}}
```

Choose units from one family. Volume supports mL, cL, dL and L. Length supports mm, cm, dm and m. Mass supports mg, g and kg. Use matching physical endpoints with one to eight complete intervals on each side. A vessel starts at zero. Set `vessel` to false for a vertical bar. The level must lie within the scale. `validate_operands` takes the same fields under `reading` with a verbatim `evidence` excerpt. Two independent readings must agree before the outline can change. Scale order, values and units stay fixed.

For a perpendicular partition, `render_geometry` takes the physical upper and lower base lengths in `top` and `bottom`. Either base can be longer. Use `"center"` for symmetry or supply the horizontal distance between the left endpoints. The shorter base must project inside the longer base. Set `areas` to false to omit region areas and `rightAngle` to true to mark the foot of an altitude. Omitted options retain the original area labels and omit the square. The renderer rejects shapes too small for the selected marks. Include both flags together when supplying display choices to `validate_operands`.

```json
{"op":"trapezoid","title":"Cross section","args":{"top":12,"bottom":5,"height":4,"offset":3,"unit":"cm"}}
```

For the independent `validate_operands` reading, specify which base is longer with `longer` set to `upper`, `lower` or `equal`. Supply `wide`, `narrow`, `height`, `offset`, `unit` and `evidence`. For a rectangular frame use `inset` with outer `width`, `height` and a uniform inward `margin`. Its reading includes these three values, `unit` and `evidence`. Use an empty unit when none was supplied.

### Transit and logic gates

For services that share stops, call `render_relationships` with `op` set to `routes`. Each service lists its stops in travel order. Use the same spelling for a shared stop. The renderer gives each service a separate arrow on a shared leg, including when both travel in the same direction.

```json
{"op":"routes","title":"Campus services","args":{"layout":"vertical","services":[{"name":"Local","color":"purple","stops":["North","Square","Hall","Gate"]},{"name":"Express","color":"auto","stops":["Dock","Square","Hall","Park"]}]}}
```

Use `horizontal`, `vertical` or `circular` layout. Paths that cannot fit into consecutive layers use circular placement. A route can revisit a stop but cannot traverse the same directed leg twice. The limits are five services, 12 distinct stops and 24 traversals in total. Choose distinct colors from blue, green, orange, red and purple. Use `auto` for each unspecified color. The key lists named services. Use `""` for an unnamed service.

Send the same `args` object under `reading` to `validate_relations`. During hosted generation, a separate reading checks complete trips. Two readings must agree before the system can revise layout, remove an unrequested name or restore automatic color selection. If the paths coincide exactly, each service keeps its original fields. Saved graphs retain the services with local stop IDs and one edge per distinct directed pair.

For a combinational logic diagram call `render_relationships` with `op` set to `logic`. The graph uses editable labeled blocks and directed wires. Only primary inputs can supply values.

```json
{"op":"logic","title":"Signal path","args":{"layout":"horizontal","inputs":[{"name":"Run","value":1},{"name":"Hold","value":0}],"gates":[{"id":"free","kind":"not","sources":["Hold"]},{"id":"ready","kind":"and","sources":["Run","free"]}],"outputs":[{"name":"Go","source":"ready"}]}}
```

Use `horizontal` for left to right or `vertical` for top to bottom. NOT takes one signal. AND, OR, XOR, NAND, NOR and XNOR take two or more distinct signals. Use lowercase gate types in JSON. XOR uses odd parity. Inversion applies once after combining all inputs. Reuse one gate ID as a source to feed multiple destinations. The limit is 12 ports and gates combined and 24 wires. Feedback and unused signals are rejected.

A `null` input is unknown. With all inputs unknown the graph shows wiring alone. With partial assignments, an undetermined wire shows `?`. This is local signal propagation and may leave a value unknown when two paths depend on the same unknown input. `validate_relations` accepts the same four argument fields under `reading`. Hosted generation checks the request independently, preserving port names, bit assignments, gate functions and wiring across internal ID changes. Only layout can be corrected after two readings agree. Saved drawings retain the computed labels as an editable snapshot.

### Circuit checks and legends

For supervised DC circuit readings, `validate_relations` accepts a `reading` containing `feed`, `devicePaths`, `tail` and `ordered`. Each device has an offered reference `id` from `d1` through `d12` and a `kind` of `lamp`, `resistor`, `open` or `closed`. Use each reference once. Common leads can be empty. Set `ordered` when the request fixes the order of the branches. The hosted planner separately compares these readings with the physical paths before publishing the drawing.

Include `volts` and `resistances` in the independent reading. Use `null` for an unspecified supply voltage and an empty array for no specified resistances. Each rated lamp or resistor gets one record with its own reference. For example, a source with two parallel loads and one known resistance can have this reading.

```json
{"reading":{"feed":[],"devicePaths":[[{"id":"d1","kind":"lamp"}],[{"id":"d2","kind":"resistor"}]],"tail":[],"ordered":false,"junctions":{"split":"","merge":""},"contactRoles":{"split":"","merge":""},"volts":12,"resistances":[{"id":"d2","ohms":6}]}}
```

The comparison keeps the voltage, each device and its resistance together when whole branches can change order. Missing and supplied ratings are distinct. Earlier readings without these fields can confirm only an unrated circuit.

For a shared junction, include `"junctions":{"split":"Inlet","merge":""}` inside `reading`. Copy each requested name literally. An empty string means the contact is unnamed. A reviewer can separately supply `"contactRoles":{"split":"","merge":"return junction"}` when the request uses those exact words for the unnamed contact. The planner can retain a role description already on its own contact. It assigns unused neutral identifiers in traversal order to other unnamed contacts. A name on a different contact blocks publication. Any change needs two agreeing readings. Direct rendering and saved graphs keep the supplied labels.

When a proposed caption occurs in the request but the first reading leaves its contact unnamed and undescribed, the planner asks a reader to check the contacts alone. The reader sees only the original request and calls `validate_component` with both maps, for example `{"reading":{"junctions":{"split":"Inlet","merge":""},"contactRoles":{"split":"","merge":"return junction"}}}`. The names and every previously supplied role must agree.

If a parallel circuit branches or rejoins directly at a supply terminal, two independent readings can confirm a separate junction there for a requested name. The terminal keeps its own label. The planner rejects conflicting names, preserves the original device paths and ratings, then checks the resulting circuit again.

For a color key, set `legend` to `true` and label every link. The renderer assigns one color per distinct label, up to five.

```json
{"op":"network","title":"Access","args":{"labels":{"a":"Reader","b":"Record","c":"Log"},"links":[["a","b","reads"],["b","c","updates"]],"checks":[],"legend":true}}
```

### Theorem explanations

Automatic Draw and board Chat can choose `explain_theorem` for an informal mathematical walkthrough. A direct client can read `whitescroll://schema/theorem-explanation` and supply `op` equal to `theorem_explanation`, a short `title` (up to 110 characters) and `args`. The tool formats supplied mathematical content locally. It does not look up the theorem.

| Field in `args` | Meaning |
| --- | --- |
| `language` | Use `en` or `zh` for the section headings. Write the content in the same language. |
| `status` | Use `theorem` for an established result, `conjecture` for an open claim or `conditional` to explain what follows from a supplied premise. |
| `hypotheses`, `conclusion` | Define the objects and conditions, then state exactly what follows or is conjectured. Keep quantifiers and the direction of the implication. |
| `intuition`, `example`, `scope` | Explain the mechanism, illustrate one case, and identify a limitation or the unresolved gap. Each of the five prose fields allows 210 characters. |
| Outline | Supply exactly one array. Pair `theorem` with `proofSketch`, `conjecture` with `progress` and `conditional` with `deduction`. Give two or three ordered objects. Each has a distinct `idea` (65 characters) and a `why` (240 characters) explaining the connection. |

For a conditional explanation, put the supplied result and assumptions in `hypotheses`. Put their consequences in `conclusion` and explain how they follow in `deduction`. State any remaining uncertainty in `scope`. This mode leaves the premise unverified. Logical reasoning can involve numerical bounds, inequalities and endpoints. Evaluating operands or solving a numerical instance still requires a calculation tool.

The result includes `status`, `board`, `answer` and `verified: false`. Draw shows the numbered ideas together on one card. Chat includes the reasoning behind each idea. The [structural check](lean-runtime.md#guard-audit) cannot establish the status of a claim or the truth of the prose. For a formal linear implication use `formalize_linear`. For numerical results use a calculation tool.

When the model generates a walkthrough, Whitescroll also requests a separate `validate_statement` reading. Supply `reading.resultStatus`, `reading.language`, an exact request excerpt in `reading.evidence`, and `reading.checks` with `goal`, `statement`, `reasoning`, `example` and `scope`. Each check takes `match`, `mismatch` or `unclear`. All must match and the reviewer must agree on the status and language. A direct `explain_theorem` call skips model review.

### Linear proofs and calculations

For English or Chinese linear proofs, use automatic Draw or board Chat with [native Lean enabled](lean-runtime.md#linear-theorems). Draw shows the variables, hypotheses and checked conclusion. Chat returns the Lean source. A second request reads the original claim independently before proof search.

An MCP client can read `whitescroll://schema/linear-theorem` and call `formalize_linear` directly with a typed statement. Each side lists one integer coefficient per variable, then the constant term. This example asserts that adding one to a positive real yields a positive real.

```json
{"op":"linear_theorem","title":"正数加一","args":{"domain":"real","variables":["x"],"assumptions":[{"left":[1,0],"relation":">","right":[0,0]}],"conclusion":{"left":[1,1],"relation":">","right":[0,0]}}}
```

Check `verified` before presenting the result as a proof. Without native Lean, the tool returns a proposed script with `verified: false`. The `statementId` identifies the exact declaration. Direct MCP calls work offline and do not ask a model to interpret prose.

In a guided lesson, the calculation menu can also expose the `chart` branch of `render_plot`. The tool supplies the plotted marks and the worksheet rows. A separate review checks the lesson heading, requested results and teaching text. The host maps the marks to the lesson viewport and keeps the quiz separate.

#### Reading a calculation

To validate an independent reading of formula inputs, call `validate_operands` with a `reading` object containing `quantities` and `evidence`. Give each quantity a unique `field` path and a numeric `value` in the operation's unit. Array positions start at zero, as in `ohms[0]`. Quote the source in `evidence`. Use `{"reading":{"status":"unclear"}}` for missing inputs. The tool validates the reading's shape. WhiteScroll separately checks the quote against the original request and compares the input values before displaying a calculation.

Read `whitescroll://schema/statement` and call `validate_statement` to validate a second reading. This tool checks the input structure. The planner separately checks the excerpt against the request and compares the formalizations. For a theorem, use `{"reading":{"statement":…,"evidence":"…"}}` with the theorem's `args` as `statement`. For a calculation, supply a verdict on each dimension. For example, a reviewer can confirm all four dimensions of a sum.

An independent section verdict adds `premises` to the four review axes and `evidence`. Supply one to eight rows for the final quiz, including the conditions of supporting claims. Each row gives a short `condition`, a verbatim answer excerpt in `claim`, the `need` (`given` or `fixed`), the `support` (`initial`, `maintained` or `missing`) and an exact excerpt of the question in `quote`. Only missing support uses an empty quote. Return unclear if the dependencies cannot fit. The tool accepts well-formed negative reviews. The lesson checks excerpts against their fields and applies Lean to every premise before publication. A fixed input requires maintained support, even when the plans start identically. This uses the existing review call.

```json
{"reading":{"goal":"match","givens":"match","conditions":"match","units":"match","evidence":"Find the sum of 2 and 3."}}
```

#### Claim reviews

For a conceptual follow-up, send `claimChecks` and verbatim source `evidence` inside `reading`. Give each group one integer `id`, a short factual `constraint`, a `verdict` of `match`, `mismatch` or `unclear`, and a `scope` of `supported`, `assumption` or `unclear`. Use `assumption` if a claim requires an unstated condition, even when its facts match. Account for every step, summary, example, quiz premise and answer. The gate requires complete agreement on both judgments. When a request includes `inspect`, use all the supplied groups for context and return rows only for those IDs. Preserve the original IDs even if the first assigned ID is greater than one. Quote the original request in `evidence`.

A fact can match while the conclusion depends on an unstated assumption. The following review blocks the claim.

```json
{"reading":{"claimChecks":[{"id":1,"constraint":"The sign can reverse if the opposing effect dominates.","verdict":"match","scope":"assumption"}],"evidence":"Compare the two effects."}}
```

When a citation clarification supplies `sourceExcerpt`, read the entire request again. Return `claimChecks` and the boolean `sourceApplies` as the only fields of `reading`. Use `true` if the excerpt identifies the task, `false` if unrelated, or return `{"reading":{"status":"unclear"}}` when uncertain. The planner binds the original passage to the fresh review. It requires the same IDs, factual verdicts and scope judgments. Only the planner can perform that comparison. A successful call to `validate_statement` validates the form of the reply.

```json
{"reading":{"claimChecks":[{"id":1,"constraint":"The competing effect can reverse the sign.","verdict":"match","scope":"assumption"}],"sourceApplies":true}}
```

For recall cards the first request contains only `cue` groups. Check the premise of the spoken prompt and its caption without access to the proposed solution. An open question can have a negative answer or several valid answers. A request for a justification can presuppose a false claim. A separate review then checks the full page, including the answers. The host assigns at most three IDs per request and at most two when the context contains composite teaching steps. Every assigned ID needs both judgments. A conflicting clarification cannot approve the disputed draft. If a revision teaches a unit conversion, check the operation, both units and the direction of the ratio.

#### Quiz and worksheet reviews

For a recall repair, use the exact public question. Return `quizTask` points for the tested outcome and named items. Keep their IDs when reading the revision.

For a quiz, make separate `validate_statement` calls. Given “At fixed speed, how does changing distance affect time?” the reader of the question could return the following.

```json
{"reading":{"quizTask":{"demand":"both","points":[{"id":1,"words":"speed","role":"fixed"},{"id":2,"words":"distance","role":"vary"},{"id":3,"words":"time","role":"target"}]}}}
```

Identify up to twelve distinct concepts with exact, unique question excerpts. Use `increase`, `decrease`, `vary`, `fixed` or `condition` for inputs and constraints. Use `vary` for changes that can go either way. Number concepts from 1. When asked to compare a rewording, follow the supplied IDs by meaning, regardless of position. Classify each requested outcome separately. Use `necessity` for an explicit test of a requirement, `sufficiency` for a test of whether a condition is enough and `target` otherwise. A single question can include several of these roles.

For the answer “At a fixed speed, time is proportional to distance.” the second reader receives the question, original task, assigned outcome IDs with excerpts and the candidate answer. Supporting steps and captions are excluded. Quote the relationship from the answer itself. A single general law can cover both directions.

```json
{"reading":{"quizResponse":{"extent":"both","covered":[{"role":"target","id":3,"words":"time is proportional to distance"}],"conditions":"supported","necessity":"absent","guarantee":"absent"}}}
```

In `covered` cite only the outcomes the answer addresses. Assign a role to each cited outcome using the question itself. Omit any missing outcome. Use `one` for a single direction or a task without variation. An input with role `vary` requires an answer that covers both directions even if the reported `demand` was `one`. Report `missing` for an unstated condition and `assumed` for an unsupported claim of necessity or certainty. An explicit claim can be `justified`. Use `absent` when there is no such claim. A reading with `status` set to `unclear` cannot approve a quiz. The host checks the exact excerpts and compares both readings before publication.

For a worksheet dependency review with `inspect`, return just the assigned passage. Copy `inspect` to `field` and give an array of `claims`, including an empty array if the passage makes no complete formula claim. For example, a question that only asks what changes can return `{"reading":{"dependencies":{"field":"question","claims":[]}}}`. Only the answer review can receive an additional `quiz` for context. Every quote must come from `passage`. A missing, repeated or unassigned field blocks the combined result.

The full worksheet form remains available for a complete review without `inspect`. Return `dependencies` in `reading` with `notes`, `question` and `answer` arrays. Each row identifies one output in `result`, quotes a continuous `claim` from that field and lists `inputs`. Each input contains an exact `words` excerpt from the claim and a `node` ID from the supplied terms. An ID can be an operand position or a complete intermediate. Each field can claim a complete formula once per output. Use an empty array for a field with no exhaustive claim and return an unclear reading if the mapping is ambiguous.

For example, given a worksheet that multiplies a rate in `r1.left` by elapsed time in `r1.right`, the answer alone might state the formula.

```json
{"reading":{"dependencies":{"notes":[],"question":[],"answer":[{"result":"r1","claim":"Distance equals speed times time.","inputs":[{"node":"r1.left","words":"speed"},{"node":"r1.right","words":"time"}]}]}}}
```

The tool checks the response shape. The host verifies each quotation, the permitted ancestors of that result and the complete input coverage against the executed calculation. This reading does not execute arithmetic.

#### Calculation format and units

For a generated Draw or Chat calculation, a reviewer can report a presentation dispute instead of a verdict. Use this form only if a different available format would satisfy the request with the same calculation.

```json
{"reading":{"requestedFormat":"working","evidence":"Show each step."}}
```

For a presentation outside the available choices, report `{"reading":{"requestedFormat":"unavailable","evidence":"Return an editable spreadsheet."}}`. This outcome cannot run as a calculator format. A reader checks the request and allowed choices independently of the proposed calculation, even after a positive arithmetic review. An unavailable presentation or unresolved disagreement blocks publication.

The host checks that the choice is supported and differs from the proposal. A second reader must independently choose the same format from the original request. Both readers supply an exact excerpt. The host checks the unchanged inputs, reruns the tool and requests a new verdict. A reviewer cannot combine a dispute with an approval or repair a wrong operand by changing the format.

If a generated `calculate` proposal omits `unit` and its format can show a label, include `resultUnit` in the first review. Copy the complete requested unit or counted noun, including the denominator and its qualifier, within the 12-character limit. Judge all four dimensions with that label in place. An explicit label that drops part of the requested unit is a units mismatch. Changing a label cannot convert a quantity to another scale.

```json
{"reading":{"resultUnit":"tiles","goal":"match","givens":"match","conditions":"match","units":"match","evidence":"How many tiles are needed?"}}
```

Use an empty string when the result needs no label. Return `{"reading":{"status":"unclear"}}` if the required unit is uncertain. A nonempty label must appear verbatim in the excerpt and contain at most 12 printable characters, with no decimal digits or surrounding whitespace. The host checks the excerpt against the original question, excluding selection metadata. If all four verdicts agree and the label passes the Lean rule, the host runs `calculate` again with only `unit` added. A fresh review must approve the revised arguments. That review uses the plain four-verdict form above. An explicitly supplied `unit`, including an empty one, stays fixed. The bare-number format `value` never requests a label. Direct MCP calls to `calculate` compute only the submitted arguments.

Call `calculate` with the original operands and up to eight steps. Use `r1` to reference the first result, `r2` for the second and so on. The tool returns the worked `steps` and final `answer`. This call computes a subtotal and takes a percentage of it.

```json
{"op":"calculate","title":"Materials allowance","args":{"steps":[{"kind":"add","left":42.5,"right":17.5},{"kind":"percent","left":15,"right":"r1"}],"unit":"kg"}}
```

The optional `args.format` controls presentation. MCP retains the ordered working in `steps` for every format.

| Format | Presentation |
| --- | --- |
| `working` | Show working and answer. This is the default. |
| `diagram` | Illustrate each ordered operation with operand boxes and an arrow to the computed result. The last result includes the unit. Each box holds up to 48 characters. This is available on the board and in unselected Chat. |
| `value` | Show only the number, without a unit. |
| `quantity` | Show only the answer with the supplied unit. |
| `words_en`, `words_zh` | Spell the exact decimal in English or Chinese. The whole part can have up to 15 digits. The fractional part must terminate within 12 decimal places. |
| `grid_en`, `grid_zh` | Draw an array of empty cells. Supply one multiplication with whole dimensions from 1 through 28. The left operand counts rows and the right operand counts columns. |
| `dots_en`, `dots_zh` | Draw a filled dot at each position. Use the same row and column convention and dimensions as a grid, with at most 508 dots. |

```json
{"op":"calculate","title":"Seed trays","args":{"format":"grid_en","steps":[{"kind":"multiply","left":4,"right":6}],"unit":"cells"}}
```

The result includes `drawing`, `steps` and `answer`. Each `dots` mark holds one row, with alternating x and y centers in `points`, a common `radius` and a `color`. The board turns each pair into a separate editable dot. Both array formats include dimensions and the multiplication equation. Use them in automatic Draw and board Chat. Selected-object replies stay within the selection and use text formats. Fixed-layout cards use the working and final result.

To ask for missing data, `validate_response` accepts a reading with `clarification` and `evidence`. The question must fit on one line of at most 160 characters without decimal digits. The planner separately requires the evidence to appear verbatim in the request.

For example, if the request mentions “average speed” and omits the duration, the reviewer could send `{"reading":{"clarification":"What duration was measured?","evidence":"average speed"}}`. A clarification alone cannot authorize a calculation.

### Lean subject library

When the Lean target count requires separate results, the correction request uses the same worksheet scope for the operation list, provider tools, local grammar and result check. For `calculate`, the correction requires ordered `results`, with a separate step reference, name and unit for each output. The worksheet must supply a distinct named output for each confirmed target. A missing output blocks the response. Generated named calculations require the original numerical operands. Implicit conversion factors between units are unsupported in these plans.

For a worksheet with multiple outputs, the app asks two model calls to identify the requested symbols in order. Each call receives the list of available symbols. The first reports `outputs` alongside `quantities` through `validate_operands`. The second reports `outputs` with the four checks in `validate_statement`. Both readings require a verbatim excerpt. Use the exact symbols in the subject resource, including case and subscripts.

The renderer selects the agreed readings from the completed tool result and pairs each one with its formula and unit. The last requested reading becomes the final line. An unavailable symbol, a duplicate, or disagreement on order stops publication. Both library tools continue to return the full table when called directly. The same rules apply to numerical worksheets and preserve the approximation sign. For `motion_1d`, choose `v` for final velocity and `Δx` for signed displacement. A measured quiz includes every requested result in order.

The exact library also supports the following operations.

| Operation | Inputs | Available outputs |
| --- | --- | --- |
| `velocity_interval` | `initialMps`, `finalMps` and positive `seconds` for motion with constant acceleration along one axis | Signed displacement `Δx` in m and acceleration `a` in m/s². Displacement can differ from distance traveled. |
| `point_reflection` | `centerX`, `centerY`, `pointX`, `pointY` in a common coordinate system. Use the midpoint as the center when finding the other endpoint of a segment. | Coordinates `x` and `y` of the reflected point, with the shared length unit when provided. |
| `linear_system` | `a`, `b`, `c`, `d`, `r`, `s` for a·x + b·y = r and c·x + d·y = s | Exact values of `x` and `y` for a nonsingular system. |

A direct `lean_library` call keeps the symbolic variables. An ordinary model-generated
system can display the original names and units alongside the selected variables
after independent readings agree on both columns, the equations and the requested
outputs. The app rejects unidentified names and ambiguous assignments. Selected
objects and stored worksheets keep their existing bindings.

For one ideal resistor, `ohm_ir(currentA, resistanceOhm)` supplies voltage and power. `ohm_vr(voltageV, resistanceOhm)` supplies current and power. `ohm_vi(voltageV, currentA)` takes positive magnitudes and supplies resistance and power. Resistance must be positive.

Read `whitescroll://lean` to find the six subjects and their operation IDs. Each subject has a compact resource, such as `whitescroll://lean/relativity`, with ordered inputs, units, domain checks and formulas. Choose one operation and call `lean_library`. A direct client can do this offline without loading a language model.

The mathematics resource includes `rectangle_area`. Supply the two perpendicular side lengths of a rectangle as positive numbers in metres in `args.lengthM` and `args.widthM`. The result is the exact area `A` in m². A direct call uses those units as supplied.

For example, these two requests use the per-request protocol. Clients that already negotiated a legacy version can omit `_meta`.

```json
{"jsonrpc":"2.0","id":1,"method":"resources/read","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"uri":"whitescroll://lean/relativity"}}
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"lean_library","arguments":{"op":"time_dilation","title":"Moving clock","args":{"beta":0.6,"properSeconds":8}}}}
```

The lab time is 10 seconds. The reply includes worked `steps`, an `answer` and all `readings`. In each reading the exact value is `factor × √(radicand)`. Both components are rational strings. The `backend` field records native `lean` or portable `generated` execution. A calculation does not establish a new theorem. See [scope and assumptions](lean-runtime.md#subject-library).

For a quantum example, pass `{"op":"born_probability","title":"Qubit","args":{"alphaReal":0.6,"alphaImag":0,"betaReal":0,"betaImag":0.8}}`. This gives probabilities 0.36 and 0.64. The tool rejects an unnormalized state. Choose `qubit_weights` explicitly to normalize a nonzero pair.

### Check an input boundary

From the project root, use Python 3.11 or later to try collinear velocity addition without a server or a model. The two inputs are fractions of the speed of light.

```sh
python -B -S -c "from src.subjects.numerical import solve; print(solve('relativity','velocity_addition',objectBeta=0.8,frameBeta=0.8)['answer'])"
```

The result is `β_lab = 40/41 c`. Change `objectBeta` to `1.1` and run it again. The second invocation exits with `ValueError` because this operation requires `u < 1`. Both checks exercise the worksheet contract. A generated backend result does not certify a native Lean run.

### Python subject library

The [Python API](../src/subjects/numerical) covers 122 worksheets across the same six subjects. Use `solve(subject, op, **inputs)` for any of the 84 exact calculations or 38 numerical ones. The numerical operations also have named functions in each subject module. Both entry points validate the same units, keys and domains as the MCP tools.

```python
from src.subjects.numerical import classical, solve

period = classical.pendulum_period(lengthM=1, gravityMps2=9.81)
print(period["answer"])  # T ≈ 2.00606668071 s
clock = solve("relativity", "time_dilation", beta=0.6, properSeconds=8)
print(clock["answer"])   # Δt = 10 s
```

For MCP, read `whitescroll://python` for numerical operation IDs and `whitescroll://python/<subject>` for their ordered inputs, conditions and formulas. Send a numerical request to `python_library`. The exact worksheets retain their existing `lean_library` IDs. Here is a numerical example with the per-request protocol. An initialized legacy client can omit `_meta`.

```json
{"jsonrpc":"2.0","id":3,"method":"resources/read","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"uri":"whitescroll://python/chemistry"}}
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"python_library","arguments":{"op":"ph_from_activity","title":"Acidity","args":{"hydrogenActivity":0.0001}}}}
```

The answer is pH ≈ 4.

The `quadratic_roots` operation of `python_library` accepts real coefficients `a`, `b`, `c` for ax² + bx + c = 0, with nonzero `a` and nonnegative discriminant. It labels each approximate real root by the sign before the square root in the quadratic formula. A repeated root appears twice. For negative `a` the minus branch gives the larger root. Closely spaced roots can fail the numerical separation check.

For a right triangle, call `python_library` with `op` set to `right_triangle` and supply the two positive lengths `legA` and `legB` in the same units. The worksheet labels the `hypotenuse` and `inradius` separately and returns both formulas. Both lengths use the input scale.

For `circular_sector`, supply `radius` and `angleDeg` in degrees from 0 through 360.
The unrounded output rows for arc length `s` and area `A` also include a
`piCoefficient` rational string. Multiply it by π to get the exact measurement
in the row's unit. The displayed equation gives the estimate followed by the exact form.
A decimal rounding request for a symbol keeps just the requested decimal display
and omits that symbol’s coefficient. A single drawing caption holds up to
48 characters. When the combined form is longer, the drawing uses the exact form
alone if it fits, then the estimate alone if needed. The full MCP and Chat text
preserve the exact form and the estimate.

Each numerical reading includes the floating-point `estimate` and a display string `value`. The reply identifies the calculation backend as `python`, sets `approximate` to true and records the backend for input and result checks in `guardBackend`. It checks declared bounds and agreement between the estimate and its default display. These checks cannot establish the accuracy of the floating-point function. All six modules work offline with the standard library. See [available calculations and numerical limits](lean-runtime.md#python-numerical-worksheets).

### Calculations on measurements

Keep the observations in their original order, including duplicates. Choose the operation by the requested presentation.

| Client call | Inputs |
| --- | --- |
| `solve_science` with `statistics` | Supply `values` and `work`. The result has `steps` and an `answer`. |
| `render_geometry` with `bars` | Add `work` to direct readings with `initial` set to null. Match `yUnit` to the shared bar unit. |
| `render_plot` with `chart` | Add `work` to the original points. Calculations use the vertical readings. A numeric line can also use consecutive intervals. |

For `solve_science` with `op="statistics"`, provide 1–12 observations and 1–6 distinct queries in the requested order. Choose from `ascending`, `descending`, `minimum`, `maximum`, `sum`, `mean`, `median`, `mode` and `range`. Choose at most one sort direction. Set `work.xUnit` to the empty string. Set `work.yUnit` to the original shared unit, including the counted noun for counts, or the empty string for unlabeled observations. Keep repeated values.

For independent review, `validate_operands` accepts `reading.sample` in the same shape as the calculation's `args` and a verbatim `reading.evidence` excerpt. The reader must specify the Boolean `work.resultsOnly`. The calculation itself defaults to showing steps. Explicit tool arguments are validated as supplied.

The `mode` query reports every repeated value tied for the highest frequency in ascending order. A sample with no repeated values has no mode. The same rule applies to calculations shown on a chart.

For example, send this to `solve_science` to sort a sample and find its median and range.

```json
{"op":"statistics","title":"Lengths","args":{"values":[5,2,2,7],"work":{"queries":["ascending","median","range"],"language":"en","xUnit":"","yUnit":"cm"}}}
```

The optional Boolean `work.resultsOnly` suppresses the original list and intermediate arithmetic. Set it to `true` for final values alone. In a one-result worksheet this leaves `steps` empty. For charts it retains all plotted measurements and labels.

The sorted values are 2, 2, 5 and 7 cm. The two central values give a median of 3.5 cm. The final answer gives the range of 5 cm.

For a velocity trace that crosses zero, send this to `render_plot`.

```json
{"op":"chart","title":"Motion","args":{"type":"line","points":[[0,3],[4,-1]],"xLabel":"Time (s)","yLabel":"Velocity (m/s)","work":{"queries":["rates","area","distance"],"language":"en","xUnit":"s","yUnit":"m/s"}}}
```

The slope is −1 m/s². Signed area gives 4 m of displacement. The two triangles on either side of the zero crossing contribute 4.5 m and 0.5 m to the distance of 5 m.

- Use `en` or `zh`. Give the measured unit in `yUnit` and the horizontal unit in `xUnit` for interval work. Use an empty string for an unused unit. Each unit allows up to 12 characters.
- For a whole sample, request `ascending`, `descending`, `minimum`, `maximum`, `sum`, `mean`, `median`, `mode` or `range`. Choose at most one ordering.
- In a numeric scatter plot, the sample consists of the vertical measurements. You may include the horizontal measurement unit in `work.xUnit`. It must match the axis scale. The plot preserves repeated or unordered coordinates. Only numeric lines support interval calculations.
- On a numeric line, `initialValue` and `finalValue` return the first and last vertical readings in their measured unit. `netChange` returns the last vertical reading minus the first. `averageRate` divides this signed change by the entire horizontal span, including any flat sections. Each takes one line of working. For cumulative distance over time these give the distance covered and average speed. For signed position they give displacement and average velocity. Supply the original axis units. All horizontal coordinates must strictly increase.
- For a line specified by successive constant rates, the source reader can submit `lineStages` with `xStart`, `yStart` and ordered `stages` containing `duration`, signed `rate` and a verbatim `excerpt` per interval. Include `stageWork` with both original axis units, `queries`, `language` and `resultsOnly`, plus `scales` and `evidence`. Two source readings must agree. Each interval contributes one endpoint, including holds. For a model proposal only, the verifier can convert the exact signed change of an interval to its absolute level at the same position. A different origin, moved point, missing endpoint or unrelated value fails verification. Direct `render_plot` arguments still require explicit points and retain the submitted values.
- On a line with strictly increasing numeric coordinates, use `rates` for signed slopes, `decreaseRates` for their negatives, `area` for signed integrals or `distance` for absolute area under a velocity graph. Distance requires a registered speed unit with the matching horizontal time unit. Convert inconsistent scales before making the call.
- Request one to six distinct tasks in display order. The worksheet supports up to 12 observations, subject to the renderer's own limits. It allows eight lines of working with up to 56 characters per line. Multiple intervals produce a line per interval plus a total for each integral.

For a line that includes a pause, call `render_plot` with these arguments. The level rises 9 cm over 6 h, so the average rate is 1.5 cm/h.

```json
{"op":"chart","title":"Level","args":{"type":"line","points":[[2,5],[4,5],[8,14]],"work":{"queries":["netChange","averageRate"],"language":"en","xUnit":"h","yUnit":"cm"}}}
```

For an explicit chart scale, add `scales` to the chart or bars arguments. Each entry describes one numeric axis with one to ten equal intervals. For example, `"scales":[{"axis":"y","lower":-4,"upper":8,"step":2}]` marks seven ticks including both limits. All data must fit, including the baseline of a bar or area calculation and any reference line. The value axis is `y` on vertical bars and `x` on horizontal bars. Omit `scales` or use `[]` for automatic spacing. A crowded bar drawing may require fewer ticks.

For a separate `validate_operands` reading, supply `reading.chartView` (`sample`, `bar`, `line`, `scatter` or `unspecified`), `reading.chartWork` (the same fields as `work`), `reading.observations` and verbatim `reading.evidence`. In a full reading include `reading.chartWork.resultsOnly`, `reading.scales` and a separate `reading.rateUnit`. Use an empty string when the question gives no literal slope unit. Otherwise quote the complete unit. For example, a level in cm over time in h can use `"rateUnit":"cm/h"` while retaining `"yUnit":"cm"` and `"xUnit":"h"`. If a chart needs no additional calculation, use empty arrays for the queries and observations. For an ambiguous task use `{"reading":{"status":"unclear"}}`. The service reads the marks and requested work separately. Changes to work or tick spacing need matching independent readings, with the original points and other arguments protected. Direct calls and file imports do not ask a model to reinterpret the data.

### Worksheet units and precision

Check the operation's input schema for `args.report`. All numerical worksheets, the exact library's shared-length formulas and the scalar and motion worksheets in `solve_science` accept this optional object. Supply both fields when using it.

- `lengthUnit` is the common scale of all lengths in a homogeneous geometry problem. Use a listed symbol, or `""` for dimensionless data and fixed-unit formulas. The resource metadata lists `lengthInputs` and the output exponents in `lengthPowers`. An exponent of two squares the unit. This field never converts a value between scales.
- `rounding` contains one `{symbol,places}` per result to round. Use an output ID such as `θ`, distinct from the degree sign `°`. Use zero through nine places, or an empty list to leave all results at their defaults. Unknown or repeated IDs fail validation.

For example, a client that has already initialized can request a length and a direction with different precisions.

```json
{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"python_library","arguments":{"op":"polar_coordinates","title":"Displacement","args":{"x":-3,"y":4,"report":{"lengthUnit":"km","rounding":[{"symbol":"r","places":1},{"symbol":"θ","places":2}]}}}}}
```

The two readings display `5.0 km` and `126.87 °`. Numerical `estimate` values keep their original precision. Exact worksheets keep the exact result and append the requested approximation. An exact reading with rounding also includes `rounded` alongside `value`, `factor` and `radicand`. Omit rounding to keep only the exact form. For the magnitude of a single vector use `vector_magnitude(x,y)`. For the distance between two locations use `point_distance(x1,y1,x2,y2)`.

Hosted generation can request a separate `validate_operands` reading with `numericalReport`, `lengthWord` and verbatim `evidence`. The reader sees the source and available output identifiers. It must preserve the literal input length scale. A second independent reading must agree before a correction, followed by normal tool and statement checks. Explicit client calls and saved studies receive only validation.

### Other science calculations and measurements

Call `solve_science` with quantities in the indicated units. Diluting 25 mL of a 0.6 mol/L solution to 100 mL gives 0.15 mol/L.

```json
{"op":"dilution","title":"Dilution","args":{"initialMolPerL":0.6,"initialML":25,"finalML":100}}
```

Call `measure_study` with the original study and a selected input. Direct MCP clients supply both arguments. In the board UI, the server binds them from the verified selection before invoking the same tool. The planner supplies the reading or change and language. For a parallel comparison it may also name a peer. Here changing the velocity of a 3 kg mass from 2 to 4 m/s changes its kinetic energy from 6 to 24 J. The response includes the original readings, proposed calculation, diagram and narration cues. See [science and measured objects](#science-and-measured-objects) for target IDs and units.

On a fully revealed lesson diagram, select a measured input and ask Chat to change its value. Write the new value in digits using the displayed unit. A verified replacement opens **Try a new value** with the original and proposed readings, diagram and **Listen** cues. You can enter a different value or close the comparison to return to the unchanged lesson. Asking for the current reading alone leaves the comparison closed.

To make a prediction first, open **Try a new value** on a series resistor, quadratic point or speed label. Enter a value and choose **Lower**, **Same**, **Higher** or **Skip** before pressing **Compare**. Your choice stays in the dialog. Direct Chat questions skip the prediction.

The comparison metric is the number of conducting paths (`paths`), series current in amperes (`current`), slope at the sample or anchor (`secant` or `tangent`), or separation at the end of the interval (`gap`).

```json
{"op":"study_reading","title":"Change velocity","args":{"study":{"version":1,"op":"kinetic_energy","args":{"massKg":3,"velocityMps":2}},"target":"q1","value":4}}
```

### Position and time

Call `measure_study` with the original versioned study. Supply a positive duration from time zero and units in time, position order. Each object has a distinct name, an initial position, a nonnegative speed and a direction. Use `+` for increasing position and `-` for decreasing position.

```json
{
  "op": "study_reading",
  "title": "Compare positions",
  "args": {
    "study": {
      "version": 1, "op": "trajectories",
      "args": {
        "duration": 6, "units": ["s", "m"],
        "tracks": [
          {"name": "Mira", "initial": 0, "speed": 5, "direction": "+"},
          {"name": "Otis", "initial": 40, "speed": 3, "direction": "-"}
        ]
      }
    },
    "target": "v0", "value": 1
  }
}
```

The original paths meet at 5 s and 25 m. Reducing the first speed to 1 m/s moves the crossing outside the window. The preview reports no meeting and the final gap increases from 8 m to 16 m. Both ends of the time interval count. Coincident paths have no unique meeting and are rejected. Use `v1` for the second speed or `pair` without a value to read the original pair.

### Checking a selected input

In Chat, an extra argument on a proposed measurement triggers a check against the registered schema. After the independent reading agrees with the selection, the model must confirm the exact list of fields to retain. The clarification can only name fields. It cannot rewrite the inputs. If the proposal omits a switch state, the independent reading must establish both the state and which switch to change. Direct MCP callers must send a valid argument list on the first call.

Chat asks a separate model call to identify the action and every replacement from the original request and the available inputs. For a numerical change, the corresponding `validate_operands` call can be as follows.

```json
{"reading":{"studyAction":"change","editsRequested":[{"target":"v0","literal":"1"}],"evidence":"Set Mira's speed to 1 m/s"}}
```

A selected parallel resistor has a separate independent reading with
`branchQuestion` (`current`, `resistance`, `compare`, `explain` or `unsupported`),
`language` (`en` or `zh`), `peer` and a verbatim `evidence` excerpt. Only an
explicitly identified comparison branch supplies a peer ID. Otherwise use
an empty string in this reading and omit the peer from the measurement call.

Use `read` for a current measurement, `explain` for a qualitative question and `unsupported` for incompatible changes. Each takes an empty list. For `change`, preserve all requested IDs in order and quote every new number without its unit. This tool checks the reading's structure and its excerpts. The host checks the excerpt against the request and the action and IDs against the selection. Only one change to the selected input may reach a preview. A format clarification has one attempt and cannot authorize a change to another input. An explicit `measure_study` call from an MCP client needs no language interpretation.

### Switch comparisons

Select a switch and choose **Try switch** to predict how many complete paths will remain. Use a boolean `open` on a typed switch. The `value` and `open` fields are mutually exclusive.

```json
{
  "op": "study_reading",
  "title": "Compare the branches",
  "args": {
    "study": {
      "version": 1,
      "op": "circuit",
      "args": {
        "labels": {"p":"Feed","k":"K","a":"Lamp A","b":"Lamp B","n":"Return"},
        "components": {"p":"positive","k":"switch","a":"lamp","b":"lamp","n":"negative"},
        "routes": [["p","k","a","n"],["p","b","n"]],
        "blocked": [],
        "parallel": true
      }
    },
    "target": "k",
    "open": true
  }
}
```

This call returns a `paths` trend from `"2"` to `"1"` with direction `lower`. Only lamp B remains on a complete path. The preview contains `"blocked":["k"]`. The original study stays unchanged. The count requires no voltage or resistance estimates.

Use `validate_operands` with `{"reading":{"switchState":"open","evidence":"open this switch"}}` for an independent reading. The other choices are `closed`, `read` and `explain`. For ambiguous intent use `{"reading":{"status":"unclear"}}`. The app checks the excerpt and the requested action against the bound selection.

### Plots and geometry

Use `render_plot` for [charts, functions and measured arrows](#arithmetic-and-plots). A vector starts at a board coordinate and its angle increases counterclockwise from the right.

### Straight-line graphs

Use `render_algebra` with `linear_plot` for a nonvertical line with working. This example plots a falling level and marks the first time it is at most 16 cm.

```json
{"op":"linear_plot","title":"Liquid depth","args":{"lineGiven":{"initial":33,"rate":-5},"domain":[0,5],"symbols":["t","d"],"parameters":["",""],"units":["s","cm"],"axes":[],"level":{"value":16,"relation":"atMost"}}}
```

The graph runs from (0, 33) to (5, 8) and marks (3.4, 16). A level already satisfied at the start gives the lower bound. Use `equal`, `atLeast` or `atMost` for the relation. Inequalities require a closed interval. Use `null` for no level. A missing crossing, a nonunique axis intersection or a required point outside the interval fails validation.

For a line specified by two points, supply those coordinates in source order. The renderer calculates the slope and intercept. An empty domain gives a line with arrows at both ends. The axis names `x` and `y` in `axes` refer to the horizontal and vertical axes respectively.

```json
{"op":"linear_plot","title":"Line through two points","args":{"lineGiven":{"points":[{"name":"R","x":3,"y":8},{"name":"S","x":-1,"y":2}]},"domain":[],"symbols":["x","y"],"parameters":["k","b"],"units":["",""],"axes":["x","y"],"level":null}}
```

Use empty strings for missing names, variable symbols, coefficient symbols or units. The defaults are x and y for coordinates and m and b for slope and intercept. Use consistent scales across givens and levels. The legend holds 12 rows of at most 38 characters each. These calls return editable marks, the answer and a verification record. For an independent reading, pass the same argument fields and a verbatim excerpt as `reading` to `validate_operands`.

For named axis cuts, including a vertical line, call `render_algebra` with the coefficients of `a*x + b*y = c` or with `through` containing two distinct `[x,y]` pairs in source order. Supply exactly one representation. The independent reading retains both original points and the renderer checks that both lie on the same line before computing the requested crossings. Use an empty name for an axis to omit. Each requested crossing must be unique. Set `drawLine` to include the line itself.

```json
{"op":"intercepts","title":"Axis crossings","args":{"a":4,"b":3,"c":2,"xName":"U","yName":"V","drawLine":true}}
```

This returns U (0.5, 0) and V (0, 2/3). For a comparison that needs arithmetic in one or more categories, call `render_derived_chart`.

```json
{"op":"computed_bars","title":"Water used","args":{"rows":[{"name":"East","operation":"multiply","left":1.5,"right":4},{"name":"West","operation":"multiply","left":2,"right":5}],"unit":"L","orientation":"horizontal","highlight":"max"}}
```

This produces 6 L and 10 L. Choose `add`, `subtract`, `multiply`, `divide` or `percent` (left × right / 100). Use 1–8 distinct categories, a single unit or `""`, horizontal or vertical bars, and `none`, `min` or `max` for highlighting. For supplied measurements or a running series, use `render_geometry` with `bars`.

For differences from one shared reference, keep `unit`, `orientation` and `highlight`. Give `rows` of original observations with `name` and `value`. Add a `deviations` object containing the numeric `reference` and `order` set to `valueMinusReference` or `referenceMinusValue`. Keep observations and reference in the same unit. Each result is drawn relative to zero. The independent reading must preserve the row order, original measurements and subtraction direction even when the results are zero.

Both calls return an editable drawing, an exact answer and a `verification` object with the rule, count and backend. Only `native` means that Lean ran for this call. The `generated` backend runs the exported rules locally. An independent reader can send the same argument fields plus a literal `evidence` excerpt under `reading` to `validate_operands`. Read its schema at `whitescroll://schema/operands`.

### Category references

Use `{name,value}` for a given height and `{name,operation,left,right}` for a calculation. Either operand can be a source number or `{"ref":"name"}`. A reference identifies exactly one bar in the same request. Names are case-sensitive and may contain up to 16 characters. Unknown names, duplicate declarations, cycles and division by zero fail the entire request.

For a unit fraction of another category, use `divide` with that category on the left and the denominator on the right. Preserve decimal multipliers with `multiply` and percentage operands with `percent`.

```json
{"op":"computed_bars","title":"Distance","args":{"rows":[{"name":"Combined","operation":"add","left":{"ref":"Outbound"},"right":{"ref":"Return"}},{"name":"Return","operation":"subtract","left":{"ref":"Outbound"},"right":3},{"name":"Outbound","value":10}],"unit":"km","orientation":"vertical","highlight":"max"}}
```

The order on the board is Combined 17 km, Return 7 km and Outbound 10 km. The calculation starts at Outbound. Give the common display unit once and supply all measurements at the same scale.

### Vectors and measured drawings

For a vector drawing, supply the origin, length, angle and color of each arrow.

```json
{"op":"vectors","title":"Displacement","args":{"arrows":[{"origin":[180,260],"length":120,"angle":45,"color":"blue"}]}}
```

For measured diagrams, call `render_geometry` with the data in the original units. It returns an editable `title` and `drawing` offline and includes an `answer` when the construction yields a numerical summary. Use named points to build new points in dependency order. This example constructs a perpendicular from P to line AB and marks the right angle.

```json
{"op":"plane","title":"Perpendicular to a line","args":{"points":{"A":[-3,-1],"B":[3,2],"P":[-1,4]},"origin":"O","construct":[{"kind":"foot","name":"H","refs":["P","A","B"]}]}}
```

See [geometry operations](#measured-diagrams) for paths, intersections, ordered attachments, intervals, motion and area.

For an aligned shadow diagram, call `render_shadow` with the labels in light order. It returns an editable `title` and `drawing` offline. Choose `sphere` or `screen`. For a spherical schematic, `receiverSize` can be `smaller`, `larger` or `unspecified` relative to the blocker. Add a `penumbra` label to show the outer rays. Provide all five dimensions in `geometry` for a measured diagram. See the [geometry options and limits](#shadow-diagrams).

```json
{"op":"shadow","title":"Light and shade","args":{"source":"Lamp","blocker":"Ball","receiver":"Wall","surface":"screen","umbra":"Full shadow","penumbra":"Partial shadow"}}
```

### Planning and freehand sketches

For free-form requests, `plan_diagram` preserves the original prompt and `ask_tutor` preserves the original question, including whitespace. Set `visuals` to `true` for automatic drawings and also set `board` to `true` for tutor drawings. Each fresh DeepSeek proposal must use one native function call. Other model adapters pass a structured operation to the same local MCP tool registry.

When an automatic drawing or board question needs a missing fact, `plan_diagram` and `ask_tutor` can return just `{"clarification":"Which gate is closed?"}`. Show the question without editing the board. To continue, repeat the original call with `visuals: true` and append each question and user answer to `clarifications` in order. Draw requires automatic layout and Chat requires `board: true` without a selection. Clients can send up to four exchanges, with 160 characters per question and 600 per answer.

```json
{"prompt":"Draw two parallel pipes. One of the two gates is closed. Show the open route.","layout":"auto","visuals":true,"clarifications":[{"question":"Which gate is closed?","answer":"The upper gate is closed."}]}
```

The shared `request_clarification` command accepts `{"op":"clarify","title":"Pipe diagram","args":{"question":"Which gate is closed?"}}`. A direct call validates the question and returns it in `clarification`. Only the automatic planner checks whether information is missing from the source.

DeepSeek tool streams use an idle timeout of 30 seconds by default, capped at half of `model_api.timeout_seconds`. Set `model_api.tool_idle_seconds` to tune this limit. A timeout or connection reset can trigger one fresh inference while the adapter is still collecting tool arguments. It discards incomplete arguments and never retries a returned result or an HTTP rejection.

When you ask about an object, the browser can share up to eight visible connectors along the highlighted path with the tutor. It sends endpoint captions, direction and any connector label. The highlight clears when you dismiss the selection.

For [supported relationships](guide.md#independent-relation-checks), hosted automatic drawing sends the original request to the selected model for a separate reading. Whitescroll can ask one more question about a disputed transition, speaker attribution or incomplete list of flow paths. It checks any correction locally before returning a plan. These requests can add latency and API cost. Calling a renderer with explicit arguments still works offline.

For non-calculation proposals, use `compose_board` for a sketch, sequence, annotation or image suggestion, `compose_cards` for Draw summaries, or `compose_reply` for Chat responses. These examples follow that order. The commands leave the active board unchanged.

```json
{"op":"sequence","title":"Exchange","args":{"actors":["Sender","Receiver"],"messages":[[0,"Request"],[1,"Reply"]]}}
```

```json
{"op":"cards","title":"Revision","args":{"layout":"flow","items":[["Read","Identify the argument"],["Review","Check the evidence"]]}}
```

```json
{"op":"answer","title":"Clarification","args":{"answer":"Which unit should the graph use?"}}
```

### Sentence examples

To annotate a sentence, call `compose_board` with a separate ID for each part. Whitescroll reads the spaces between parts from `source`. A bracket includes both endpoints. An arrow connects two specific occurrences, even when the same word appears twice. See [Text annotations](#text-annotations) for comparisons and missing words.

```json
{"op":"annotate","title":"Verb phrase","args":{"lines":[{"source":"I can swim.","parts":[{"id":"i","text":"I"},{"id":"aux","text":"can"},{"id":"verb","text":"swim"},{"id":"stop","text":"."}]}],"spans":[{"exact":"can swim","start":"aux","end":"verb","label":"verb phrase"}],"pointers":[{"from":"aux","to":"verb"}]}}
```

Use `requirements` to check the number of brackets and arrows. A shared example can illustrate two statements about the same objects. The renderer finds a state for every object that satisfies the declared truth values. Direct MCP calls validate the supplied data locally and report missing fields to the caller.

```json
{"op":"annotate","title":"Motors","args":{"requirements":{"spans":1,"pointers":1,"example":true},"lines":[{"source":"Not all run","parts":[{"id":"a","text":"Not all"},{"id":"b","text":"run"}]},{"source":"None run","parts":[{"id":"c","text":"None"},{"id":"d","text":"run"}]}],"spans":[{"start":"a","label":"quantity"}],"pointers":[{"from":"a","to":"c"}],"example":{"count":3,"subject":"Motors","on":"Running","off":"Still","claims":[{"rule":"notAll","state":"on","truth":true},{"rule":"none","state":"on","truth":false}]}}}
```

### Decision diagrams

For an editable decision diagram, call `render_graphic` with the following arguments. The local renderer checks the labeled retry and every consecutive pair in the required path before producing SVG. Removing the return edge makes the call fail.

```json
{"graph":{"nodes":[{"id":"a","label":"Draft"},{"id":"b","label":"Review"},{"id":"c","label":"Publish"}],"edges":[{"source":"a","target":"b"},{"source":"b","target":"a","label":"Revise"},{"source":"b","target":"c","label":"Approve"}],"checks":["retry"],"paths":[["a","b","a","b","c"]]}}
```

For an event that keeps the current state, use the same node ID for both endpoints and label the event. `render_graphic` draws a curved arrow back to that node. Each directed pair can appear once. Physical flow and circuit routes still require distinct nodes.

```json
{"graph":{"nodes":[{"id":"a","label":"Waiting"},{"id":"b","label":"Ready"}],"edges":[{"source":"a","target":"a","label":"No signal"},{"source":"a","target":"b","label":"Signal received"}],"paths":[["a","a","b"]],"checks":["return","choice"]}}
```

[Check a board layout](layout-audit.md) · [Development checks](guide.md#development-and-checks) · [Design and measurements](../RESEARCH.md)

### Source and geometry checks

- `validate_relations` accepts `{"reading":{"flowCaption":"intake valve","evidence":"the outdoor intake valve feeds both lines"}}`. The hosted reader sees the source and immediate predecessors and successors. A single unsupported caption can be replaced with a literal only if both readings identify the same stop, its quoted context accounts for the draft and all routes and blocked stops still match.
- Use `validate_component` with `{"reading":{"spatialOrder":[{"first":"Roof","second":"Base","axis":"y","evidence":"Roof directly above Base"}]}}` for strict relative positions. Put the upper subject first on `y` and the left subject first on `x`. Report exact source excerpts. Use the separate alignment reading for equal centers.
- `validate_component` accepts `{"reading":{"alignments":[{"first":"Roof","second":"Base","axis":"sameX","evidence":"Roof directly above Base"}]}}`. Use `sameY` for a row. Ordinary relative order alone does not require a shared center coordinate.
- For a schematic sphere the `shadow` argument `wholeReceiver` requests complete coverage by the umbra. The independent reading `{"reading":{"shadowScene":{"lightOrder":["Lamp","Disk","Ball"],"surface":"sphere","receiverSize":"smaller","projection":"diskTangents","wholeReceiver":true,"partial":true}}}` also requests the penumbra. A penumbra can be visible outside a fully shaded sphere.
- For a point source, transverse flat blocker and flat screen, set `surface` to `screen` and `projection` to `pointEdges` in the shadow arguments. Omit dimensions, relative size and the penumbra label. The independent reader must report the projection for a screen. Use `diskTangents` for an extended circular source and round blocker.
- For a named scalar computation use `validate_operands` with `{"reading":{"requestedResults":["force in N"],"quantities":[{"field":"massKg","value":3},{"field":"accelerationMps2","value":2}],"evidence":"3 kg accelerated at 2 m/s²"}}`. List every requested result, including separately requested units. A single-result worksheet cannot verify a longer list. Named multi-output worksheets use their own output symbols.
