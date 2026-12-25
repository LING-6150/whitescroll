# Whitescroll

**An AI whiteboard you can interrupt.** Watch the tutor draw a circuit as it explains each voltage drop. Tap **4 Ω** and ask *Why 4 V here?* Read the answer, then choose **Resume** to hear the interrupted sentence again.

[Watch the 30-second lesson](docs/ai-lesson.mp4) · [Try it offline](#try-it-offline) · [Set up the full app](#set-up-the-full-app) · [Full guide](docs/guide.md) · [简体中文](README.zh-CN.md)

[![A circuit takes shape on the board. A student selects the 4 Ω label, gets an explanation of the voltage drop and resumes the lesson at the 8 Ω resistor.](docs/ai-lesson.gif)](docs/ai-lesson.mp4)

*Recorded in the full app with a saved lesson and a pre-generated AI reply. Waits are shortened. The silent preview is sped up.* [Bilingual transcript](docs/demo.md)

## Try it offline

Try **friction on a ramp** and **completing the square** with built-in answers in English and Chinese. The offline demo doesn’t include the circuit lesson or live AI chat.

Run this from the repository root with Python 3.11 or newer. No extra packages, models or API keys are required.

```sh
python -B -m src.trial
```

Open **`tmp/whitescroll-trial.html`** in desktop Chrome, even offline. Use `python3` if that’s the name of your Python executable.

### Can you predict the next arrow?

1. As the block slides downhill, tap **Friction** and ask `Why does friction point downhill?` The tutor catches the reversed direction and explains why friction points uphill. You can also choose **Why this direction?**
2. Choose **Switch to uphill**. Draw an arrow uphill from the block or select **Uphill**, then choose **Check prediction**. Compare your dashed prediction with the red friction arrow. As the block slides uphill, friction points downhill. To see why the friction coefficient matters, cancel, reopen **Switch to uphill** and check **No friction**.
3. Select **Continue** and **Resume**. Try **Undo** to get the original problem back.

### Where did the extra 4 come from?

Select **Try algebra**. Next to **Replay**, choose **Line 2**. Watch the underlines connect **+ 4** and **− 4** as the numbers cancel. Tap **+ 4** and ask `Where did the extra 4 come from?` or `Why not add 16?` If **Class chat** stays open after an answer, select **× (Back to lesson)** in its top-right corner to return to the lesson notes. Tap **− 4** and ask `Why take 4 back out?` The offline tutor recognizes specific English and Chinese questions about the selection. Use **Why this term?** for a shortcut.

In the lesson notes, open **Explore graph**. On a phone, scroll down past the equations to find it. Next to *h*, choose **Write**, write `−2`, then use **Lasso** to circle the sign and digit together. Confirm the suggestion. Moving *h* from 2 to −2 shifts the vertex four units left. Drag the vertex to see both equations and the shift from the original update together. **Save graph** keeps your variation alongside the original lesson.

For a quick sign check, open **Explore graph → Predict vertex**. Where is the vertex of `y = (x + 3)² − 2`? Pick a point, then choose **Verify on graph**. **Back to graph** returns to your own work.

[Watch the offline demo](docs/whitescroll.mp4) · [Demo transcript](docs/demo.md#offline-demo) · [Host the static demo](docs/guide.md#try-the-static-demo) · [Share an editable class](docs/guide.md#share-an-editable-class)

## Set up the full app

For a hosted tutor, [check the machine settings](#machine-settings) first. From the repository root, run the check below. If it passes, start the server without loading local Qwen.

```sh
python -B -m src.server check --no-model
python -B -m src.server --no-model
```

Open the address printed in the terminal and choose a provider in **Model settings**. For local inference, follow the [local setup guide](docs/guide.md#local-runtime).

Choose **New class**, enter a topic and pick a level. Leave **Slides** on **Auto** or select a length from 3 to 12 to plan a specific sequence. For a lesson like the one in the video, try *Why does an 8 Ω resistor get twice the voltage of a 4 Ω resistor in a 12 V series circuit?*

Choose **Replay** to watch the board fill in silently or **Listen** for [Kokoro narration](docs/guide.md#take-a-class). Tap a label to ask about it. The tutor gets your selection along with the question. **Resume** restarts the interrupted sentence.

| What you want to do | Where to start |
| --- | --- |
| Choose a tutor | Use [local Qwen](docs/guide.md#local-runtime) or a [hosted model](docs/guide.md#model-settings). |
| Try a follow-up | Follow the [ramp walkthrough](docs/ramp.md) to ask why the friction arrow points uphill. |
| Draw and edit a lesson | [Edit objects](docs/guide.md#draw-and-edit), [plot data](docs/guide.md#charts-and-directed-graphs) or [browse illustrations](docs/guide.md#find-a-resource). |
| Inspect edits | Open the section menu and choose **Inspect layers** to see each visible layer’s edit count and most recent change. |

Object layers compares the same object and part IDs across the current undo history. A 64-bit SimHash shows how many bits changed in the latest edit. Small changes can leave that number at zero, so the editor also compares fields exactly. Undo and redo update the counts. Reloading clears this local history. Fingerprints stay in the inspector and are excluded from model requests and exports.

For directed connectors, **Inspect layers** identifies another layer with the same endpoints in the same direction. It compares the closest exit labels from a shared source using a separate 64-bit SimHash. A distance of zero can occur for different labels. The inspector uses exact text to distinguish these cases and leaves both labels intact.

Hosted Draw and Chat review generated response text before publishing it. The reviewer follows an explicit output language or the language of the instructions. Quoted passages, literal labels and names may use other languages. A correction can touch only the designated text fields, and a fresh review checks the corrected wording. A local check protects signs, numbers and supported unit symbols including prefixes during translation. Calculated outputs, source passages and diagram coordinates stay outside the editable fields. Plain hosted text replies wait for this review before appearing.

In generated decision workflows, every state must connect to the rest of the workflow. A decision outcome can be a label on an arrow. When you ask about a selected object, the board highlights unambiguous visible connectors in both directions. Highlighting stops at a choice of continuations, skips inactive wires and clears when the selection closes. An unlinked sketch needs an explicit connection before the board can trace it.

For generated graphs, a separate reading checks each proposed self-loop against the exact initial state and event. An explicit stay needs verbatim evidence from the request. A path back through another state does not count. The graph preview shows the confirmed loop count and language. Editing the preview clears that confirmation. Pasted graph data remains local and uses structural validation.

Lean checks directed pairs before rendering and requires every exit at a decision used for a `choice` or `retry` check to have a distinct, nonempty condition. The check ignores surrounding whitespace and case while preserving the displayed text. Declared self-loops, opposite directions and repeated traversal of a single edge remain supported. Unlabeled parallel branches are allowed. Draw and Chat return `relationshipMonitor` diagnostics for generated networks with zero-based edge indices and label distances. Similarity alone never removes a link or rewrites a condition.

Classes stay in the current browser. Use one editing tab and [export your work](docs/guide.md#share-an-editable-class) before clearing site data. A hosted tutor receives relevant lesson content and questions. API charges may apply. [Check what a class file includes](docs/guide.md#share-an-editable-class) before sharing it.

## Machine settings

The offline file needs no configuration. For the full app, stop the server before editing [machine.json](machine.json). Check the [runtime paths](docs/guide.md#machine-settings) and set `krea2.enabled` to `false` if you don’t have Krea2 installed.

The [Lean runtime](docs/lean-runtime.md) handles structured calculations and checks across subjects. Whitescroll discovers Lean on PATH. Set `paths.lean` or `WHITESCROLL_LEAN` to select a local Lean 4.22.0 executable. The launcher reports the active backend in `run.cmd check`.

## Reuse from an MCP client

Start the stdio adapter with `python -B -m src.mcp_stdio` or `.\run.cmd mcp`. Read `whitescroll://layout/flow` and call `validate_diagram` to try a model-free round trip. To edit a shared board, first call `wb_get_scene` for the current object IDs and revision.

When switching models, use the shared board as the source of truth. Read `wb_get_scene` again, choose a tool from `tools/list` and pass the current revision. For example, if the returned page has revision `r1` and a text object named `caption`, the `tools/call` parameters can be

```json
{"name":"wb_update_text","arguments":{"target":"caption","text":"Speed  12 m/s","revision":"r1"}}
```

Check the returned `page`, `revision`, `changed` and `affectedLinks`. Have the next model read the scene before continuing. If an edit is stale, read again and reconsider it against the new state. The in-app Edit preview uses the same registered tools and binds the revision locally. Selecting an independent object limits the model's view to that object.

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

Use `validate_sketch` with `whitescroll://schema/sketch` for a reading of the final drawing. Number the marks from one. Give each object a shape number, a caption number or zero, the requested literal label or an empty string, and a verbatim excerpt. For each relation, `first` is positioned relative to `second`. Use `via` for an arrow's connector and zero for a position.

```json
{"reading":{"objects":[{"mark":1,"label":3,"literal":"A  1!","evidence":"circle"},{"mark":2,"label":0,"literal":"","evidence":"box"}],"relations":[{"first":1,"second":2,"kind":"left","via":0,"evidence":"circle left of box"},{"first":1,"second":2,"kind":"arrow","via":4,"evidence":"circle to box"}],"coverage":"match","placement":"match","labels":"match","connections":"match"}}
```

For a beam with suspended objects, the same tool accepts `{"reading":{"stations":[{"position":0,"items":["cup","key"]}],"supports":[{"position":0.5,"label":"pivot"}]}}`. Positions run from zero at the left end to one at the right end. List each chain from top to bottom. The MCP tool checks the reading's structure and references. Hosted Draw and board Chat also compare it with the proposed arrangement.

For an omitted caption association, the component schema at `whitescroll://schema/component` accepts `{"reading":{"captions":[3,0]}}`. Supply one caption number per unresolved shape in the given order. Zero means that shape has no label.

Use `validate_sources` with `whitescroll://schema/sources` to check the marking instruction and one or two original passages before assigning character IDs. Copy the complete passage, including repeated spaces and punctuation. Set `wrapped` to true when the literal includes the pair of delimiters enclosing the entire passage.

```json
{"reading":{"directive":"标出最后一个字","lines":[{"literal":"「出发  吧？！」","wrapped":true}]}}
```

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
| `validate_network` | `whitescroll://schema/network` | `{"reading":{"edges":[{"source":"u","target":"v","caption":""}],"decision":"none","legend":false,"requiredJunctions":[]}}` |
| `validate_component` | `whitescroll://schema/component` | `{"reading":{"at":"c7"}}` |
| `validate_response` | `whitescroll://schema/response` | `{"reading":{"language":"English","edits":[],"loops":[{"id":"s1","support":"explicit","evidence":"Wait keeps the queue idle."}]}}` |
| `validate_operands` | `whitescroll://schema/operands` | `{"reading":{"name":"Cart","initial":9,"target":0,"speed":3,"evidence":"Cart moves from 9 to 0 at speed 3."}}` |

For plain, directed associations use `validate_relations` with `{"reading":{"pairs":[["a","b"]]}}`. Use triples for labels, conditions and events. To check a single interval use `validate_component` with `{"reading":{"bounds":[{"line":1,"first":"c7","last":"c10"}]}}`. For two disputed roles, `{"reading":{"selections":["r2","r3"]}}` chooses the second option in the first row and the first option in the second row. Each row has two distinct IDs in order. The application binds these IDs to the options for this call and verifies the chosen ranges.

For a directed graph containing both plain and labeled edges, a reviewer can call `validate_relations` with `{"reading":{"edges":[["u","v",""],["v","w","service"]],"decision":"none"}}`. Use `choice` or `retry` only when the request specifies conditional outcomes. Each triple includes a caption string. In `render_relationships`, omit that third item for plain links.

Use `validate_network` for independent readings of a directed graph with a disputed fork or key. Provide one object for each directed connection. Use an empty caption for a plain edge. Set `legend` only for a key explaining edge types. A required `split` or `merge` must have distinct neighbors in the corresponding direction. The planner compares the full set of edges and preserves their endpoints when correcting a generated draft.

For Cartesian reference lines, `render_geometry` accepts `{"op":"plane","title":"Survey","args":{"points":{"A":[2,3]},"guides":[{"axis":"y","value":-2}]}}`. A reviewer can call `validate_operands` with `{"reading":{"guides":[{"axis":"y","value":-2}],"reflections":[],"evidence":"Show y = -2"}}`. Each requested reflection supplies `original` and `image` point names and a `line` with the same axis and value format. The hosted planner binds the excerpt to the original request and checks the coordinates.

For a shared-axis plot, `validate_operands` accepts `{"reading":{"traces":[{"name":"Level","initial":20,"rate":-2,"target":8}],"intersection":false,"evidence":"Level drops from 20 to 8 at 2 units per hour"}}`. For explicit samples, give each trace a `name` and ordered `samples` of `{"x":0,"y":20}` objects instead. The hosted planner compares the independently read coordinates with the series used by the plotter. A correction to a constant rate must preserve the name, starting position, destination and axis units.

For uniform motion, `render_geometry` accepts `{"op":"series","title":"Motion","args":{"lines":[{"name":"Cart","initial":9,"target":0,"speed":3}]}}`. Specify either a positive speed toward the target or a signed `rate`. A signed rate must already point toward the target. Use `points` for paths with turns or pauses. The renderer computes the coordinates.

To draw a single copied word with one arrow, call `compose_board` with the compact `annotate` form.

```json
{"op":"annotate","title":"Missing verb","args":{"copy":{"source":"Ray chose figs and Lu dates.","word":"chose","beforeGap":"Ray chose figs and Lu","from":"inserted","to":"printed"}}}
```

Use the original sentence, including punctuation and internal spaces. Copy the text preceding the insertion into `beforeGap`. If the word occurs more than once, supply `beforePrinted` with the prefix up to the intended original occurrence. Choose distinct `from` and `to` roles. For additional marks use the full `lines`, `spans` and `pointers` form.

For automatic visual selection, call `plan_diagram` with `{"prompt":"Map the dependencies in a publishing workflow","visuals":true}`. The model can return a card plan, an editable `title` and `drawing`, a validated `graphic` or an `image` suggestion. A suggestion does not submit an image job. Optional `art` and `icons` fields on automatic cards reference the illustration library. Omit `visuals` for the original card-only result. In board chat, `ask_tutor` accepts `"board":true,"visuals":true` to enable the same graph and image proposals.

For a guided SVG lesson, call `generate_lesson` with `{"topic":"Reading a quadratic graph","level":"Intermediate","index":0,"outline":[],"slide_count":"auto","svg":true,"images":"none","guided":true,"sceneVersion":1}`. On the next page, increment `index`, append the returned heading to `outline` and reuse `slide_count`. If the result has a `study`, pass it unchanged as `priorStudy`. To include all earlier guided steps, send `stepHistory` in page order. Each entry contains `steps` with the original `stepId`, cumulative `strokes` and a short public `cue` of up to 36 characters, plus that page’s `study` if present. The server checks the order and recalculates supported marks. Use the same arguments with either MCP handshake. See the [protocol and drawing examples](docs/guide.md#reuse-from-an-mcp-client).

Guided SVG slides can also include a `view` on each step. Copy the complete sequence when passing history to either tool, for example `{"steps":[{"stepId":"1.1","strokes":2,"cue":"Source","view":"figure"},{"stepId":"1.2","strokes":5,"cue":"Next link","view":"change"},{"stepId":"1.3","strokes":5,"cue":"Continue","view":"keep"}]}`. The first step can show all revealed marks (`figure`) or follow additions (`change`). Later steps can also preserve the preceding region while including additions (`keep`). Older slides can omit the entire sequence. The browser computes the zoom from the actual screen and label sizes. Pan or zoom to take control, then use Fit to resume automatic framing. The class stores the choices without device coordinates.

Use **Jump to…** on a guided page to start at any step, including one with no card, the worked example or the quick check. Pause keeps the current drawing on screen. A prediction with `hold: true` keeps its new marks and card hidden until the cue ends. A safe illustration appears at `imageCue.first` even during a prediction. An illustration with `containsAnswer: true` waits for **Show answer**.

For a text annotation, a returned step can include `"fold":[2,4]`. Collapse those inclusive zero-based drawing marks only for that step. Keep the original text and coordinates for the next step. A returned `figureReason` explains a deliberate change of diagram and starts a fresh set of object identities. Both fields belong to playback. Omit them from `stepHistory`.

For a linear process, a returned study can look like `{"version":1,"op":"workflow","args":{"labels":{"a":"Draft","b":"Edit","c":"Publish"},"order":["a","b","c"]}}`. The board draws an arrow for every adjacent pair. Pass the whole study as `priorStudy` on the next page. A workflow has two to six stages. Each stage ID appears once in the order.

On an uncached hosted guided SVG page, the model reads the original topic and page number before proposing a slide. A typical opening uses two provider requests. The proposal combines narration, cards and diagram. For an unchanged measured diagram, the first response can supply the heading, language, card schedule and views. The server then builds the page directly from the validated prior study. This takes one request when all fields are valid. Local inference and opening a saved page do not trigger the extra reading.

The generator independently identifies bracket boundaries, curve inputs and circuit measurements. It also chooses between a workflow and a physical network on a new diagram. When comparable readings disagree, a fresh request reviews the disputed inputs without seeing the candidates. A third conflicting measurement or bracket stops publication. A malformed reading may need a separate repair. The server can also request one correction for missing slide components.

Lean checks the selected text occurrence, ordered measurements and page transition against the typed requirements. For example, a clause can end before the final period while the source keeps its punctuation. A literal bracket can include that period. Where the request names complete paths, the checker matches the ordered devices to distinct routes, allowing intermediate junctions. The same model can still misinterpret the request twice or omit a requirement.

For diagnostics, the final lesson event reports `pageChecks` and `slideProposals` on these pages. An unchanged measured page can have `slideProposals: 0`. Optional `comparedInputs`, `reviewedInputs`, `readingRepairs`, `pathChecks` and `repaired` identify the checks and corrections that ran.

For a follow-up, `ask_tutor` also accepts public lesson steps. For example, send `{"topic":"Plant growth","level":"Beginner","board":true,"page":"Seeds","question":"What changed?","lessonIndex":0,"stepHistory":[{"steps":[{"stepId":"1.1","strokes":0,"cue":"Dry seed"},{"stepId":"1.2","strokes":0,"cue":"Seed after watering","edited":true}]}]}`. Use the zero-based lesson index and include every completed page through that page. During a partial reveal, omit the current page and put only revealed material in `context`. If no pages are complete, omit both history fields. The browser refreshes these inputs on each request, including after undo or redo. An edited cue records public wording. It cannot change a computed value. Omit a study when the user has detached or removed the diagram.


Use explicit graph fields for offline styles. A text instruction uses the selected model, including when a graph is supplied. Only the instruction goes to the model.

When the relationships are known, call `render_relationships` with `op`, `title` and `args`. It validates the connections and returns the editable graph, marks and SVG locally. Use `network` for directed links, `flow` for complete routes or `circuit` for a DC circuit. Optional `split` and `merge` IDs must match the actual junctions.

```json
{"op":"flow","title":"Water filters","args":{"labels":{"a":"Inlet","b":"Divider","c":"Filter C","d":"Filter D","e":"Collector","f":"Outlet"},"routes":[["a","b","c","e","f"],["a","b","d","e","f"]],"blocked":[],"parallel":true,"split":"b","merge":"e"}}
```

For a state that can remain unchanged, pair a labeled self-loop with a matching `stays` entry. Automatic Draw and Chat proposals must also quote the original request in `evidence`. Direct `render_relationships` calls can omit `stays` for compatibility. Use `flow` or `circuit` for physical blockage.

```json
{"op":"network","title":"Door states","args":{"labels":{"c":"Closed","o":"Open"},"links":[["c","o","Push"],["o","o","Push"]],"checks":["return"],"stays":[{"node":"o","event":"Push","evidence":"Pushing an open door leaves it open."}]}}
```

For an editable DC schematic, call `render_relationships` with `op: "circuit"`. In the compact form, declare every component once. The shared `feed` starts at positive and the shared `tail` ends at negative. Put one series chain in each entry of `branches`, in display order. Every branch needs a lamp or resistor. Give switches an explicit `open` boolean. Supply `volts` on the circuit and `ohms` on individual loads only when known.

```json
{"op":"circuit","title":"Power distribution","args":{"feed":[{"id":"p","label":"Source","role":"positive"},{"id":"enable","label":"Main","role":"switch","open":false}],"branches":[[{"id":"left","label":"Sensor","role":"resistor","ohms":15}],[{"id":"right","label":"Indicator","role":"lamp"}]],"tail":[{"id":"n","label":"Return","role":"negative"}]}}
```

The renderer adds a junction when a common device connects directly to several branches. The limit of 12 parts includes these junctions. The complete-route form remains available. Give each component a type in `components`. Use a single route through every load in series, or one complete route per parallel branch. Routes start at the positive terminal and end at the negative terminal. An open switch belongs in `blocked`. Its branch retains its wires and loses its current arrows.

```json
{"op":"circuit","title":"Parallel branches","args":{"labels":{"p":"Supply","k":"Switch","a":"Lamp","b":"Heater","n":"Return"},"components":{"p":"positive","k":"switch","a":"lamp","b":"resistor","n":"negative"},"routes":[["p","k","a","n"],["p","b","n"]],"blocked":["k"],"loads":["a","b"],"parallel":true,"volts":12,"ohms":{"b":6}}}
```

Use `junction` where wires meet and `wire` for an intermediate connection. The returned graph keeps ratings and types under `circuit`. Its `paths` and `edges` describe the external wiring. The separate `cell` mark draws the source. With insufficient ratings, the renderer leaves unknown currents unnumbered. Older graphs without component types retain their general network layout.

For supervised circuit readings, `validate_relations` accepts a `reading` containing `feed`, `devicePaths`, `tail` and `ordered`. Each device has an offered reference `id` from `d1` through `d12` and a `kind` of `lamp`, `resistor`, `open` or `closed`. Use each reference once. Common leads can be empty. Set `ordered` when the request fixes the order of the branches. The hosted planner separately compares these readings with the physical paths before publishing the drawing.

For a color key, set `legend` to `true` and label every link. The renderer assigns one color per distinct label, up to five.

```json
{"op":"network","title":"Access","args":{"labels":{"a":"Reader","b":"Record","c":"Log"},"links":[["a","b","reads"],["b","c","updates"]],"checks":[],"legend":true}}
```

For English or Chinese linear proofs, use automatic Draw or board Chat with [native Lean enabled](docs/lean-runtime.md#linear-theorems). Draw shows the variables, hypotheses and checked conclusion. Chat returns the Lean source. A second request reads the original claim independently before proof search.

An MCP client can read `whitescroll://schema/linear-theorem` and call `formalize_linear` directly with a typed statement. Each side lists one integer coefficient per variable, then the constant term. This example asserts that adding one to a positive real yields a positive real.

```json
{"op":"linear_theorem","title":"正数加一","args":{"domain":"real","variables":["x"],"assumptions":[{"left":[1,0],"relation":">","right":[0,0]}],"conclusion":{"left":[1,1],"relation":">","right":[0,0]}}}
```

Check `verified` before presenting the result as a proof. Without native Lean, the tool returns a proposed script with `verified: false`. The `statementId` identifies the exact declaration. Direct MCP calls work offline and do not ask a model to interpret prose.

Read `whitescroll://schema/statement` and call `validate_statement` to validate a second reading. This tool checks the input structure. The planner separately checks the excerpt against the request and compares the formalizations. For a theorem, use `{"reading":{"statement":…,"evidence":"…"}}` with the theorem's `args` as `statement`. For a calculation, supply a verdict on each dimension.

```json
{"reading":{"goal":"match","givens":"match","conditions":"match","units":"match","evidence":"Find the sum of 2 and 3."}}
```

Call `calculate` with the original operands and up to eight steps. Use `r1` to reference the first result, `r2` for the second and so on. The tool returns the worked `steps` and final `answer`. This call computes a subtotal and takes a percentage of it.

```json
{"op":"calculate","title":"Materials allowance","args":{"steps":[{"kind":"add","left":42.5,"right":17.5},{"kind":"percent","left":15,"right":"r1"}],"unit":"kg"}}
```

### Lean subject library

Read `whitescroll://lean` to find the six subjects and their operation IDs. Each subject has a compact resource, such as `whitescroll://lean/relativity`, with ordered inputs, units, domain checks and formulas. Choose one operation and call `lean_library`. A direct client can do this offline without loading a language model.

For example, these two requests use the per-request protocol. Clients that already negotiated a legacy version can omit `_meta`.

```json
{"jsonrpc":"2.0","id":1,"method":"resources/read","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"uri":"whitescroll://lean/relativity"}}
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"lean_library","arguments":{"op":"time_dilation","title":"Moving clock","args":{"beta":0.6,"properSeconds":8}}}}
```

The lab time is 10 seconds. The reply includes worked `steps`, an `answer` and all `readings`. In each reading the exact value is `factor × √(radicand)`. Both components are rational strings. The `backend` field records native `lean` or portable `generated` execution. A calculation does not establish a new theorem. See [scope and assumptions](docs/lean-runtime.md#subject-library).

For a quantum example, pass `{"op":"born_probability","title":"Qubit","args":{"alphaReal":0.6,"alphaImag":0,"betaReal":0,"betaImag":0.8}}`. This gives probabilities 0.36 and 0.64. The tool rejects an unnormalized state. Choose `qubit_weights` explicitly to normalize a nonzero pair.

### Python subject library

The [Python API](src/subjects/numerical) covers 116 worksheets across the same six subjects. Use `solve(subject, op, **inputs)` for any of the 80 exact calculations or 36 numerical ones. The numerical operations also have named functions in each subject module. Both entry points validate the same units, keys and domains as the MCP tools.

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

The answer is pH ≈ 4. Each numerical reading includes the floating-point `estimate` and a display string `value`. The reply identifies the calculation backend as `python`, sets `approximate` to true and records the input validator in `guardBackend`. All six modules work offline with the standard library. See [available calculations and numerical limits](docs/lean-runtime.md#python-numerical-worksheets).

### Other science calculations and measurements

Call `solve_science` with quantities in the indicated units. Diluting 25 mL of a 0.6 mol/L solution to 100 mL gives 0.15 mol/L.

```json
{"op":"dilution","title":"Dilution","args":{"initialMolPerL":0.6,"initialML":25,"finalML":100}}
```

Call `measure_study` with the original study and a selected input. Direct MCP clients supply both arguments. In the board UI, the server binds them from the verified selection before invoking the same tool. The planner supplies only the optional replacement value and language. Here changing the velocity of a 3 kg mass from 2 to 4 m/s changes its kinetic energy from 6 to 24 J. The response includes the original readings, proposed calculation, diagram and narration cues. See [science and measured objects](docs/guide.md#science-and-measured-objects) for target IDs and units.

On a fully revealed lesson diagram, select a measured input and ask Chat to change its value. Write the new value in digits using the displayed unit. A verified replacement opens **Try a new value** with the original and proposed readings, diagram and **Listen** cues. You can enter a different value or close the comparison to return to the unchanged lesson. Asking for the current reading alone leaves the comparison closed.

To make a prediction first, open **Try a new value** on a series resistor or quadratic point. Enter a value and choose **Lower**, **Same**, **Higher** or **Skip** before pressing **Compare**. The dialog compares your prediction with the change in circuit current, secant slope or tangent slope. Your choice stays in the dialog. Direct Chat questions skip the prediction.

MCP clients receive an optional `trend` for these changes. Its `metric` is `current`, `secant` or `tangent`. The `before` and `after` fields contain exact numbers as strings, and `direction` is `lower`, `same` or `higher`. Worksheet comparisons only include the calculation and preview.

```json
{"op":"study_reading","title":"Change velocity","args":{"study":{"version":1,"op":"kinetic_energy","args":{"massKg":3,"velocityMps":2}},"target":"q1","value":4}}
```

Use `render_plot` for [charts, functions and measured arrows](docs/guide.md#arithmetic-and-plots). A vector starts at a board coordinate and its angle increases counterclockwise from the right.

```json
{"op":"vectors","title":"Displacement","args":{"arrows":[{"origin":[180,260],"length":120,"angle":45,"color":"blue"}]}}
```

For measured diagrams, call `render_geometry` with the data in the original units. It returns an editable `title` and `drawing` offline and includes an `answer` when the construction yields a numerical summary. Use named points to build new points in dependency order. This example constructs a perpendicular from P to line AB and marks the right angle.

```json
{"op":"plane","title":"Perpendicular to a line","args":{"points":{"A":[-3,-1],"B":[3,2],"P":[-1,4]},"origin":"O","construct":[{"kind":"foot","name":"H","refs":["P","A","B"]}]}}
```

See [geometry operations](docs/guide.md#measured-diagrams) for paths, intersections, ordered attachments, intervals, motion and area.

For an aligned shadow diagram, call `render_shadow` with the labels in light order. It returns an editable `title` and `drawing` offline. The two rays graze the source and blocker and end on the receiving surface. Choose `sphere` or `screen`. Add a `penumbra` label for the outer pair of rays. Omit `geometry` for a schematic. See the [geometry options and limits](docs/guide.md#shadow-diagrams).

```json
{"op":"shadow","title":"Light and shade","args":{"source":"Lamp","blocker":"Ball","receiver":"Wall","surface":"screen","umbra":"Full shadow","penumbra":"Partial shadow"}}
```

For free-form requests, `plan_diagram` preserves the original prompt and `ask_tutor` preserves the original question, including whitespace. Set `visuals` to `true` for automatic drawings and also set `board` to `true` for tutor drawings. Each fresh DeepSeek proposal must use one native function call. Other model adapters pass a structured operation to the same local MCP tool registry.

DeepSeek tool streams use an idle timeout of 30 seconds by default, capped at half of `model_api.timeout_seconds`. Set `model_api.tool_idle_seconds` to tune this limit. A timeout or connection reset can trigger one fresh inference while the adapter is still collecting tool arguments. It discards incomplete arguments and never retries a returned result or an HTTP rejection.

When you ask about an object, the browser can share up to eight visible connectors along the highlighted path with the tutor. It sends endpoint captions, direction and any connector label. The highlight clears when you dismiss the selection.

For [supported relationships](docs/guide.md#independent-relation-checks), hosted automatic drawing sends the original request to the selected model for a separate reading. Whitescroll can ask one more question about a disputed transition, speaker attribution or incomplete list of flow paths. It checks any correction locally before returning a plan. These requests can add latency and API cost. Calling a renderer with explicit arguments still works offline.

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

To annotate a sentence, call `compose_board` with a separate ID for each part. Whitescroll reads the spaces between parts from `source`. A bracket includes both endpoints. An arrow connects two specific occurrences, even when the same word appears twice. See [Text annotations](docs/guide.md#text-annotations) for comparisons and missing words.

```json
{"op":"annotate","title":"Verb phrase","args":{"lines":[{"source":"I can swim.","parts":[{"id":"i","text":"I"},{"id":"aux","text":"can"},{"id":"verb","text":"swim"},{"id":"stop","text":"."}]}],"spans":[{"exact":"can swim","start":"aux","end":"verb","label":"verb phrase"}],"pointers":[{"from":"aux","to":"verb"}]}}
```

Use `requirements` to check the number of brackets and arrows. A shared example can illustrate two statements about the same objects. The renderer finds a state for every object that satisfies the declared truth values. Direct MCP calls validate the supplied data locally and report missing fields to the caller.

```json
{"op":"annotate","title":"Motors","args":{"requirements":{"spans":1,"pointers":1,"example":true},"lines":[{"source":"Not all run","parts":[{"id":"a","text":"Not all"},{"id":"b","text":"run"}]},{"source":"None run","parts":[{"id":"c","text":"None"},{"id":"d","text":"run"}]}],"spans":[{"start":"a","label":"quantity"}],"pointers":[{"from":"a","to":"c"}],"example":{"count":3,"subject":"Motors","on":"Running","off":"Still","claims":[{"rule":"notAll","state":"on","truth":true},{"rule":"none","state":"on","truth":false}]}}}
```

For an editable decision diagram, call `render_graphic` with the following arguments. The local renderer checks the labeled retry and every consecutive pair in the required path before producing SVG. Removing the return edge makes the call fail.

```json
{"graph":{"nodes":[{"id":"a","label":"Draft"},{"id":"b","label":"Review"},{"id":"c","label":"Publish"}],"edges":[{"source":"a","target":"b"},{"source":"b","target":"a","label":"Revise"},{"source":"b","target":"c","label":"Approve"}],"checks":["retry"],"paths":[["a","b","a","b","c"]]}}
```

For an event that keeps the current state, use the same node ID for both endpoints and label the event. `render_graphic` draws a curved arrow back to that node. Each directed pair can appear once. Physical flow and circuit routes still require distinct nodes.

```json
{"graph":{"nodes":[{"id":"a","label":"Waiting"},{"id":"b","label":"Ready"}],"edges":[{"source":"a","target":"a","label":"No signal"},{"source":"a","target":"b","label":"Signal received"}],"paths":[["a","a","b"]],"checks":["return","choice"]}}
```

[Client examples and tool schemas](docs/guide.md#reuse-from-an-mcp-client) · [Check a board layout](docs/layout-audit.md) · [Development checks](docs/guide.md#development-and-checks) · [Design and measurements](RESEARCH.md)

## License

Whitescroll’s original code, icons, vector illustrations and lesson templates use the [MIT License](LICENSE). See [license scope and third-party materials](THIRD_PARTY.md) for recordings, model outputs and external tools.
