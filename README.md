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

Choose **New class**, enter a topic and pick a level. For a lesson like the one in the video, try *Why does an 8 Ω resistor get twice the voltage of a 4 Ω resistor in a 12 V series circuit?*

Choose **Replay** to watch the board fill in silently or **Listen** for [Kokoro narration](docs/guide.md#take-a-class). Tap a label to ask about it. The tutor gets your selection along with the question. **Resume** restarts the interrupted sentence.

| What you want to do | Where to start |
| --- | --- |
| Choose a tutor | Use [local Qwen](docs/guide.md#local-runtime) or a [hosted model](docs/guide.md#model-settings). |
| Try a follow-up | Follow the [ramp walkthrough](docs/ramp.md) to ask why the friction arrow points uphill. |
| Draw and edit a lesson | [Edit objects](docs/guide.md#draw-and-edit), [plot data](docs/guide.md#charts-and-directed-graphs) or [browse illustrations](docs/guide.md#find-a-resource). |

Classes stay in the current browser. Use one editing tab and [export your work](docs/guide.md#share-an-editable-class) before clearing site data. A hosted tutor receives relevant lesson content and questions. API charges may apply. [Check what a class file includes](docs/guide.md#share-an-editable-class) before sharing it.

## Machine settings

The offline file needs no configuration. For the full app, stop the server before editing [machine.json](machine.json). Check the [runtime paths](docs/guide.md#machine-settings) and set `krea2.enabled` to `false` if you don’t have Krea2 installed.

The [Lean runtime](docs/lean-runtime.md) handles structured calculations and checks across subjects. Whitescroll discovers Lean on PATH. Set `paths.lean` or `WHITESCROLL_LEAN` to select a local Lean 4.22.0 executable. The launcher reports the active backend in `run.cmd check`.

## Reuse from an MCP client

Start the stdio adapter with `python -B -m src.mcp_stdio` or `.\run.cmd mcp`. Read `whitescroll://layout/flow` and call `validate_diagram` to try a model-free round trip. To edit a shared board, first call `wb_get_scene` for the current object IDs and revision.

For automatic visual selection, call `plan_diagram` with `{"prompt":"Map the dependencies in a publishing workflow","visuals":true}`. The model can return a card plan, an editable `title` and `drawing`, a validated `graphic` or an `image` suggestion. A suggestion does not submit an image job. Optional `art` and `icons` fields on automatic cards reference the illustration library. Omit `visuals` for the original card-only result. In board chat, `ask_tutor` accepts `"board":true,"visuals":true` to enable the same graph and image proposals.

For a guided SVG lesson, call `generate_lesson` with `{"topic":"Reading a quadratic graph","level":"Intermediate","index":0,"outline":[],"slide_count":"auto","svg":true,"images":"none","guided":true,"sceneVersion":1}`. On the next page, increment `index`, append the returned heading to `outline` and reuse `slide_count`. If the result has a `study`, pass it unchanged as `priorStudy`. To include all earlier guided steps, send `stepHistory` in page order. Each entry contains `steps` with the original `stepId`, cumulative `strokes` and a short public `cue` of up to 36 characters, plus that page’s `study` if present. The server checks the order and recalculates supported marks. Use the same arguments with either MCP handshake. See the [protocol and drawing examples](docs/guide.md#reuse-from-an-mcp-client).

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

For an editable DC schematic, use the following arguments with `render_relationships`. Give each component a type in `components`. Use a single route through every load in series, or one complete route per parallel branch. Routes start at the positive terminal and end at the negative terminal. An open switch belongs in `blocked`. Its branch retains its wires and loses its current arrows.

```json
{"op":"circuit","title":"Parallel branches","args":{"labels":{"p":"Supply","k":"Switch","a":"Lamp","b":"Heater","n":"Return"},"components":{"p":"positive","k":"switch","a":"lamp","b":"resistor","n":"negative"},"routes":[["p","k","a","n"],["p","b","n"]],"blocked":["k"],"loads":["a","b"],"parallel":true,"volts":12,"ohms":{"b":6}}}
```

Use `junction` where wires meet and `wire` for an intermediate connection. The returned graph keeps ratings and types under `circuit`. Its `paths` and `edges` describe the external wiring. The separate `cell` mark draws the source. With insufficient ratings, the renderer leaves unknown currents unnumbered. Older graphs without component types retain their general network layout.

For a color key, set `legend` to `true` and label every link. The renderer assigns one color per distinct label, up to five.

```json
{"op":"network","title":"Access","args":{"labels":{"a":"Reader","b":"Record","c":"Log"},"links":[["a","b","reads"],["b","c","updates"]],"checks":[],"legend":true}}
```

Call `calculate` with the original operands and up to eight steps. Use `r1` to reference the first result, `r2` for the second and so on. The tool returns the worked `steps` and final `answer`. This call computes a subtotal and takes a percentage of it.

```json
{"op":"calculate","title":"Materials allowance","args":{"steps":[{"kind":"add","left":42.5,"right":17.5},{"kind":"percent","left":15,"right":"r1"}],"unit":"kg"}}
```

Call `solve_science` with quantities in the indicated units. Diluting 25 mL of a 0.6 mol/L solution to 100 mL gives 0.15 mol/L.

```json
{"op":"dilution","title":"Dilution","args":{"initialMolPerL":0.6,"initialML":25,"finalML":100}}
```

Call `measure_study` with the original study and a selected input. Here changing the velocity of a 3 kg mass from 2 to 4 m/s changes its kinetic energy from 6 to 24 J. The response includes the original readings, proposed calculation, diagram and narration cues. See [science and measured objects](docs/guide.md#science-and-measured-objects) for target IDs and units.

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
