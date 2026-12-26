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

Open the address printed in the terminal and choose a provider in **Model settings**. For local inference, follow the [local setup guide](docs/guide.md#local-runtime). The teaching-only check with `--no-model` skips local model and image hardware checks. When no image provider is available, **New class** starts with illustrations off.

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

Whitescroll pins [the Linglib fork](https://github.com/LING-6150/linglib) in `vendor/linglib`. Before regenerating or verifying Lean rules, run `git submodule update --init --depth 1 vendor/linglib`. The [vocabulary bridge](docs/lean-runtime.md#linglib-vocabularies) lets normal startup use the checked-in Lean and Python modules offline.

For a release checkout, run `python -B -m src.lean check --check-pin`. This checks the clean submodule against the revision in the parent commit and verifies the generated rules.

## Reuse from an MCP client

Start the stdio adapter with `python -B -m src.mcp_stdio` or `.\run.cmd mcp`. Read `whitescroll://layout/flow` and call `validate_diagram` to try a model-free round trip. To edit a shared board, first call `wb_get_scene` for the current object IDs and revision.

For one-off calls from the project root, `python -B -m src.mcp` starts a local stdio session, runs one command and prints JSON. These PowerShell examples work without an inference server.

```powershell
python -B -m src.mcp tools
python -B -m src.mcp tools render_algebra
python -B -m src.mcp resources
python -B -m src.mcp resources whitescroll://schema/operands
'{"op":"intercepts","title":"Crossings","args":{"a":4,"b":3,"c":2,"xName":"U","yName":"V","drawLine":true}}' | python -B -m src.mcp call render_algebra
```

Use `python -B -m src.mcp call render_derived_chart tmp/arguments.json` for a UTF-8 file containing just the argument object. Add `--legacy` before the subcommand to use the older handshake. A protocol or tool error goes to stderr and exits with a nonzero status. Server-backed commands still require the running app and may use its selected model.

The [tool registry](src/mcp_tools.py) binds names and descriptions to handlers. [Shared constructors](src/mcp/core.py), [drawing and calculation schemas](src/mcp/visual.py) and [independent reading checks](src/mcp/readings.py) supply the contracts used by both model adapters and stdio.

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

List free-standing text separately in `notes`, for example `[{"mark":4,"literal":"Draft","evidence":"write Draft above both symbols"}]`. A note can be a position reference. Arrows require two shape numbers. For an editable caption on an icon, use `label COLOR ownerID cx cy text` in `compose_board`. In automatic sketches two agreeing readings can restore a missing owner reference to an existing icon. Explicit MCP commands keep their supplied bindings.

```json
{"reading":{"objects":[{"mark":1,"label":3,"literal":"A  1!","evidence":"circle"},{"mark":2,"label":0,"literal":"","evidence":"box"}],"relations":[{"first":1,"second":2,"kind":"left","via":0,"evidence":"circle left of box"},{"first":1,"second":2,"kind":"arrow","via":4,"evidence":"circle to box"}],"coverage":"match","placement":"match","labels":"match","connections":"match"}}
```

For a beam with suspended objects, the same tool accepts `{"reading":{"stations":[{"position":0,"items":["cup","key"]}],"supports":[{"position":0.5,"label":"pivot"}]}}`. Positions run from zero at the left end to one at the right end. List each chain from top to bottom. The MCP tool checks the reading's structure and references. Hosted Draw and board Chat also compare it with the proposed arrangement.

For an omitted caption association, the component schema at `whitescroll://schema/component` accepts `{"reading":{"captions":[3,0]}}`. Supply one caption number per unresolved shape in the given order. Zero means that shape has no label.

Use `validate_sources` with `whitescroll://schema/sources` to check the marking instruction and one or two original passages before assigning character IDs. Copy the complete passage, including repeated spaces and punctuation. Set `wrapped` to true when the literal includes the pair of delimiters enclosing the entire passage.

The sketch reader sees the original request alone. When an object hangs from a support or another object, use `{"reading":{"status":"suspension"}}` with `validate_sources`. The hosted planner must submit a typed `attachments` plan and verify the chains and support separately. A drawing that only requests relative placement can stay a sketch. For a drawing with object captions or independent notes, the reader can call `validate_sources` with the following arguments.

```json
{"reading":{"status":"graphic"}}
```

The sketch still needs its own spatial review. For labels attached to words within a passage, return the marking instruction and the complete source lines. Hosted Draw and Chat can use their one correction to submit `annotate` with those exact lines in order. Ambiguous ownership stops publication.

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

For `render_geometry` with `op` set to `series`, use ordered samples or give a start, signed rate and destination for each constant-rate trace. Set `intersection` to mark a crossing. Keep the intended endpoints in the input. For `piecewise`, each segment is `[low, high, value, includeLow, includeHigh]`. A full `domain` requires exactly one adjacent segment to own each shared endpoint. Omit the domain when the graph contains gaps.

For `render_geometry` with `op` set to `bars`, give `orientation` as `horizontal` (default) or `vertical`. The optional `guide` uses the same units and scale as the bars. For example, `{"value":4.5,"label":"Limit","pattern":"dashed"}` draws a dashed line at 4.5. Use `solid` for an unbroken line. The guide has its own value and never counts as a reading. Include both fields in `validate_operands` when either is requested, with `guide` set to `null` for a chart without a reference.

```json
{"reading":{"directive":"标出最后一个字","lines":[{"literal":"「出发  吧？！」","wrapped":true}]}}
```

Use `wrapped: true` only when the first and last characters enclose the whole passage. A speaker introduction followed by quoted speech stays on one line with `wrapped: false` when the introduction lies outside the quotes.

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

For plain, directed associations use `validate_relations` with `{"reading":{"pairs":[["a","b"]]}}`. Use triples for labels, conditions and events. To check a single interval use `validate_component` with `{"reading":{"bounds":[{"line":1,"first":"c7","last":"c10"}]}}`. For two disputed roles, `{"reading":{"selections":["r2","r3"]}}` chooses the second option in the first row and the first option in the second row. Each row has two distinct IDs in order. The application binds these IDs to the options for this call and verifies the chosen ranges.

For relationship headings, `validate_component` accepts `{"reading":{"heading":{"verdict":"supported","evidence":""}}}`. A disputed heading uses `relation`, `style` or `quantity` with an exact excerpt from the heading. Hosted generation asks the LLM API to clarify a conflict in a separate call without sending the earlier verdict. A change requires agreement on the type of conflict and matching or nested excerpts. The application can then build a neutral heading from the diagram’s existing relationship names. An explicitly supplied heading cannot be overwritten this way.

To review a bracket caption or a library icon, call `validate_component` with one assessment per subject, for example `{"reading":{"assessments":[{"id":1,"meaning":"a place","shown":"location","verdict":"match"}]}}`. Use the supplied one-based ID, a short independent description and a name from the available vocabulary. Use `mismatch` when no name fits and `unclear` when uncertain. The tool checks the structure. Draw and Chat separately check complete coverage against the actual marks before publication.

When the application requests a single component, it takes the complete variant for that field from the registered MCP schema. For example, a classification request accepts either `categories` or `{"reading":{"status":"unclear"}}`. An unrelated reading, even one valid for a different check, fails. Uncertainty also stops publication. DeepSeek and Sol receive the same restricted schema. The verifier enforces that schema locally for every provider before checking the evidence against the board.

If the proposed shape differs from the assessment, a second reader sees only the request, lines and numbered occurrences. It calls `validate_component` with a reading such as `{"reading":{"styles":[{"id":1,"style":"box"},{"id":2,"style":"underline"}]}}`. Include every ID once. Only matching readings can change the shapes. Captions, ranges, text and pointers stay fixed.

When a bracket caption repeats, a separate reader sees the text and numbered occurrences without the proposed captions. Call `validate_component` with a classification such as `{"reading":{"categories":[{"id":1,"category":"verb"},{"id":2,"category":"noun"},{"id":3,"category":"verb"}]}}`. Classify each occurrence once, up to ten occurrences. Use one term per category at the level of detail requested. A shared caption must always describe the same category. Within a source line, a category also has one consistent caption. Separate versions can use different captions for the same role. Each displayed caption still requires an affirmative assessment for that exact occurrence. Copies of a catalog icon can have different captions and positions. Each must match its own requested object and catalog name.

For a directed graph containing both plain and labeled edges, a reviewer can call `validate_relations` with `{"reading":{"edges":[["u","v",""],["v","w","service"]],"decision":"none"}}`. Use `choice` or `retry` only when the request specifies conditional outcomes. Each triple includes a caption string. In `render_relationships`, omit that third item for plain links.

Use `validate_network` for independent readings of a directed graph with a disputed fork or key. Provide one object for each directed connection. Use an empty caption for a plain edge. Set `legend` only for a key explaining edge types. A required `split` or `merge` must have distinct neighbors in the corresponding direction. The planner compares the full set of edges and preserves their endpoints when correcting a generated draft.

For Cartesian reference lines, `render_geometry` accepts `{"op":"plane","title":"Survey","args":{"points":{"A":[2,3]},"guides":[{"axis":"y","value":-2}]}}`. A reviewer can call `validate_operands` with `{"reading":{"paths":[],"guides":[{"axis":"y","value":-2}],"reflections":[],"evidence":"Show y = -2"}}`. Each requested reflection supplies `original` and `image` point names and a `line` with the same axis and value format. The hosted planner binds the excerpt to the original request and checks the coordinates.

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

For a quadratic on a closed interval, use `render_geometry` with `{"op":"plane","title":"Quadratic","args":{"curve":{"coefficients":[2,4,-6],"domain":[-4,3],"features":["vertex","zeros"]}}}`. The three coefficients give the terms of ax² + bx + c in descending order. Use `features` to select the vertex, zeros, `yIntercept` or endpoints. An empty list draws just the curve and axes. Keep point paths and curves in separate requests. A reviewer can pass the same `curve` and a verbatim `evidence` excerpt inside the `reading` field of `validate_operands`. A conflicting interval, equation or geometry type stops publication. Changing requested labels requires two agreeing readings.

For a pie chart, call `render_geometry` with `{"op":"pie","title":"Blend","args":{"total":50,"unit":"g","parts":[{"name":"Oats","value":35},{"name":"Seeds","value":null}]}}`. Give 2–5 distinct names in order. Use one unit throughout, or `""` for counts. Use `null` for an unstated total when every amount is known. A positive stated total permits one unknown amount. The renderer computes the remainder and percentages, then links each nonzero sector to its legend row. Zero amounts stay in the legend.

For a labeled scatter plot, use `{"op":"scatter","title":"Field readings","args":{"samples":[{"name":"East","x":1,"y":3},{"name":"West","x":2,"y":6}],"xLabel":"day","yLabel":"rain (mm)","guide":{"axis":"y","value":3,"select":"ge"}}}` with `render_geometry`. Give 1–8 distinct names and use `""` for any unnamed axis. Use `null` to omit the guide, `x` for a vertical guide or `y` for a horizontal one. The comparison `lt`, `le`, `eq`, `ge` or `gt` selects points to circle. Use `none` for the line alone.

For signed changes, call `render_geometry` with `{"op":"bars","title":"Water level changes","args":{"initial":12,"readings":[16,13,17],"unit":"cm","labels":[],"highlight":"max"}}`. The three changes are 4, −3 and 4 cm. Both maxima get a star. Use a stated starting value for consecutive changes or `null` for direct values. Supply 1–8 readings in order, an exact unit or `""`, and one distinct label per reading or `[]` for numbering from 1. Choose `min`, `max` or `none`. A zero value has a tick at the origin.

For running totals, use `render_geometry` with `{"op":"bars","title":"Water levels","args":{"initial":12,"changes":[4,-3,4],"unit":"cm","labels":["Start","Morning","Noon","Evening"],"highlight":"max"}}`. This displays 12, 16, 13 and 17 cm. Supply 1–7 signed changes, omitting `readings`. Include the initial stage in the labels or use `[]` for numbering. The independent `validate_operands` reading uses the same data plus a verbatim `evidence` excerpt. Keep every signed change in order. A shortened stage name can expand only to a unique source caption at the same position after two independent readings agree.

For transport with several origins or destinations, call `render_relationships` with `op` set to `network` and `directed` set to `true` inside `args`. Give one link per immediate connection. Reuse each junction ID across all incoming and outgoing links. Use `flow` for physical paths with shared terminals and `circuit` for a single DC supply. Omit electrical ratings unless specified.

For complete unblocked paths, `render_relationships` also accepts `{"op":"flow","title":"Water routes","args":{"labels":{"a":"North","b":"South","j":"Collector","k":"Header","x":"East","y":"West"},"routes":[["a","j","k","x"],["b","j","k","y"]],"blocked":[],"merge":"j","split":"k"}}`. The two source paths share a directed segment. The five distinct edges are retained once each. Paths must form one connected, acyclic flow. Use `network` for independent routes. Closed valves, explicit parallel branches and circuits require common terminals.

For bilingual quotation marks, send `validate_text_marks` a reading such as `{"reading":{"sources":["Mei说“Ready”"],"spans":[],"quotations":[{"role":"speech","range":{"line":1,"exact":"“Ready”","at":""},"speaker":{"line":1,"exact":"Mei","at":""}}],"links":[]}}`. A unique literal uses an empty `at`. Specify a one-based character ID for repeated text. Supply each attribution once under `quotations`. An identical ordinary mark at the same position shares that annotation. Conflicting roles, multiple owners, and a speaker overlapping their own quotation fail validation.

In hosted Draw and Chat a separate model reading starts from the request without the proposed chart. For bars, pie, scatter and interval diagrams, `validate_operands` takes the geometry arguments plus a verbatim `evidence` excerpt inside `reading`. For an ordinary chart it accepts `{"reading":{"chartType":"bar","points":[{"x":"Day","y":6},{"x":"Night","y":4}],"evidence":"Bar chart of Day 6 and Night 4"}}`. Use numeric x values for coordinates. The reviewer checks the form and ordered measurements. A display correction needs two agreeing readings and must preserve the original data. Direct typed renderer calls validate their arguments offline and do not call a model.

For constant levels on intervals, use `render_geometry` with `{"op":"piecewise","title":"Levels","args":{"segments":[[-2,1,5,true,false],[1,4,8,true,true]],"domain":[-2,4,true,true]}}`. Each row gives the lower and upper bounds, the level, and two booleans for membership at the left and right endpoints. A continuous domain requires exactly one owner at each interior boundary. Without a domain the renderer allows gaps.

For the independent reading, `validate_operands` accepts `{"reading":{"segments":[{"low":-2,"high":1,"value":5,"includeLow":true,"includeHigh":false},{"low":1,"high":4,"value":8,"includeLow":true,"includeHigh":true}],"evidence":"5 on [-2,1) and 8 on [1,4]"}}`. Copy the evidence from the original request. The application checks the ordered measurements and every endpoint, including the two outer bounds. A change to membership requires a second matching reading. A disagreement about the bounds or levels stops publication.

An independent API reading can establish that a sketch requires another representation. The one correction request then uses only the registered tool and argument schema for that operation on native tool providers. Structured responses must satisfy the same operation check. Unclear readings and malformed calls stop the request.

If a chart uses numeric coordinates and the independent reading uses fully written tick labels, the API can clarify the axis through `validate_component`. The `coordinateAxis` reading includes `axis` and ordered `ticks`. Each tick supplies the original `label`, numeric `value`, exact whitespace `gap` and `axisFirst` flag. The renderer retains all original points. A change to a name, coordinate, order or reading fails verification.

For a bar or line chart with the signed percentage change from the first reading to the last, call `render_plot` with `{"op":"chart","title":"Output","args":{"type":"line","points":[["First",60],["Last",45]],"change":{"kind":"percent","unit":""}}}`. Supply the original measurements. The renderer computes the relative change with exact fractions, rejects a nonpositive baseline and marks rounded values with ≈. The chart, board marks and SVG all use the same comparison. The corresponding `validate_operands` reading includes the same `change` object. This operation compares endpoints only.

For the greatest rise or fall between adjacent readings, call `render_plot` with `{"op":"chart","title":"Run","args":{"type":"line","points":[["A",8],["B",6],["C",4]],"change":{"kind":"fall","unit":"m"}}}`. Use `rise` for the greatest positive increase. Use 2–12 ordered readings on a line or bar chart and an empty unit for unitless data. The renderer computes all tied intervals from the measurements. If there is no change in the requested direction the operation returns an error. Omit `change` on ordinary charts.

For this example the independent reader can call `validate_operands` with `{"reading":{"chartType":"line","points":[{"x":"A","y":8},{"x":"B","y":6},{"x":"C","y":4}],"change":{"kind":"fall","unit":"m"},"categorySpan":"","evidence":"A 8 m, B 6 m, C 4 m"}}`. Use `{"kind":"none","unit":""}` when no comparison was requested. If only the bounds of a conventional sequence are explicit, quote the entire range in `categorySpan`. An independent `validate_component` reading such as `{"reading":{"categorySpan":"April through June","orderedLabels":["April","May","June"]}}` must agree on all names in order. It cannot supply missing measurements.

To compare spans, call `render_geometry` with `{"op":"ranges","title":"Availability","args":{"bars":[{"name":"East","start":"8:05","end":"9:30"},{"name":"West","start":"8:50","end":"10:00"}],"unit":"clock","overlap":true}}`. Use 2–6 distinct names and increasing endpoints on one scale. Clock times use the same day and 24-hour notation, with `24:00` allowed as an end. Numeric endpoints use one shared unit or `""` for a unitless scale. Set `overlap` to show the length shared by every bar, in minutes for clocks. Touching or separated bars have zero overlap. A reviewer can pass the same three fields plus a verbatim `evidence` excerpt under `reading` to `validate_operands`.

For a shared-axis plot, `validate_operands` accepts `{"reading":{"traces":[{"name":"Level","initial":20,"rate":-2,"target":8}],"intersection":false,"evidence":"Level drops from 20 to 8 at 2 units per hour"}}`. For explicit samples, give each trace a `name` and ordered `samples` of `{"x":0,"y":20}` objects instead. The hosted planner compares the independently read coordinates with the series used by the plotter. A correction to a constant rate must preserve the name, starting position, destination and axis units.

For uniform motion, `render_geometry` accepts `{"op":"series","title":"Motion","args":{"lines":[{"name":"Cart","initial":9,"target":0,"speed":3}]}}`. Specify either a positive speed toward the target or a signed `rate`. A signed rate must already point toward the target. Use `points` for paths with turns or pauses. The renderer computes the coordinates.

To draw a single copied word with one arrow, call `compose_board` with the compact `annotate` form.

```json
{"op":"annotate","title":"Missing verb","args":{"copy":{"source":"Ray chose figs and Lu dates.","word":"chose","beforeGap":"Ray chose figs and Lu","from":"inserted","to":"printed"}}}
```

Use the original sentence, including punctuation and internal spaces. Copy the text preceding the insertion into `beforeGap`. If the word occurs more than once, supply `beforePrinted` with the prefix up to the intended original occurrence. Choose distinct `from` and `to` roles. For additional marks use the full `lines`, `spans` and `pointers` form.

For automatic visual selection, call `plan_diagram` with `{"prompt":"Map the dependencies in a publishing workflow","visuals":true}`. The model can return a card plan, an editable `title` and `drawing`, a validated `graphic` or an `image` suggestion. A suggestion does not submit an image job. Optional `art` and `icons` fields on automatic cards reference the illustration library. Omit `visuals` for the original card-only result. In board chat, `ask_tutor` accepts `"board":true,"visuals":true` to enable the same graph and image proposals.

For an ordinary guided lesson, call `generate_lesson` with `{"topic":"Calculate the amount of substance for 24 g with molar mass 12 g/mol.","level":"Intermediate","index":0,"outline":[],"slide_count":3,"images":"none","guided":true,"sceneVersion":1}`. A numerical page uses a registered calculator for its working, example and quiz. The server validates and executes the operation locally. A qualitative page can quote quantities supplied in the topic. Neither mode requires an image provider.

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

For an editable DC schematic, call `render_relationships` with `op: "circuit"`. In the compact form, declare every component once. The shared `feed` starts at positive and the shared `tail` ends at negative. Put one series chain in each entry of `branches`, in display order. Every branch needs a lamp or resistor. Give switches an explicit `open` boolean. Supply `volts` on the circuit and `ohms` on individual loads only when known.

```json
{"op":"circuit","title":"Power distribution","args":{"feed":[{"id":"p","label":"Source","role":"positive"},{"id":"enable","label":"Main","role":"switch","open":false}],"branches":[[{"id":"left","label":"Sensor","role":"resistor","ohms":15}],[{"id":"right","label":"Indicator","role":"lamp"}]],"tail":[{"id":"n","label":"Return","role":"negative"}]}}
```

The renderer adds a junction when a common device connects directly to several branches. The limit of 12 parts includes these junctions. The complete-route form remains available. Give each component a type in `components`. Use a single route through every load in series, or one complete route per parallel branch. Routes start at the positive terminal and end at the negative terminal. An open switch belongs in `blocked`. Its branch retains its wires and loses its current arrows.

```json
{"op":"circuit","title":"Parallel branches","args":{"labels":{"p":"Supply","k":"Switch","a":"Lamp","b":"Heater","n":"Return"},"components":{"p":"positive","k":"switch","a":"lamp","b":"resistor","n":"negative"},"routes":[["p","k","a","n"],["p","b","n"]],"blocked":["k"],"loads":["a","b"],"parallel":true,"volts":12,"ohms":{"b":6}}}
```

Use `junction` where wires meet and `wire` for an intermediate connection. The returned graph keeps ratings and types under `circuit`. Its `paths` and `edges` describe the external wiring. The separate `cell` mark draws the source. With insufficient ratings, the renderer leaves unknown currents unnumbered. Older graphs without component types retain their general network layout.

For a vertically calibrated gauge, give `render_geometry` one or two scales in left-to-right order and one measured level. The drawing places every tick and the filled region on a common physical axis.

```json
{"op":"gauge","title":"Reservoir","args":{"scales":[{"unit":"L","start":0,"end":2,"step":0.5},{"unit":"cL","start":0,"end":200,"step":25}],"level":{"unit":"mL","value":1250},"vessel":true}}
```

Choose units from one family. Volume supports mL, cL, dL and L. Length supports mm, cm, dm and m. Mass supports mg, g and kg. Use matching physical endpoints with one to eight complete intervals on each side. A vessel starts at zero. Set `vessel` to false for a vertical bar. The level must lie within the scale. `validate_operands` takes the same fields under `reading` with a verbatim `evidence` excerpt. Two independent readings must agree before the outline can change. Scale order, values and units stay fixed.

For a perpendicular partition, `render_geometry` takes the physical upper and lower base lengths in `top` and `bottom`. Either base can be longer. Use `"center"` for symmetry or supply the horizontal distance between the left endpoints. The shorter base must project inside the longer base. The renderer computes the area of each nonempty region and rejects shapes too small to label.

```json
{"op":"trapezoid","title":"Cross section","args":{"top":12,"bottom":5,"height":4,"offset":3,"unit":"cm"}}
```

For the independent `validate_operands` reading, specify which base is longer with `longer` set to `upper`, `lower` or `equal`. Supply `wide`, `narrow`, `height`, `offset`, `unit` and `evidence`. For a rectangular frame use `inset` with outer `width`, `height` and a uniform inward `margin`. Its reading includes these three values, `unit` and `evidence`. Use an empty unit when none was supplied.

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

For a straight line, call `render_algebra` with its coefficients in the form `a*x + b*y = c`. Use an empty name for an axis to omit. Each requested crossing must be unique. Set `drawLine` to include the line itself.

```json
{"op":"intercepts","title":"Axis crossings","args":{"a":4,"b":3,"c":2,"xName":"U","yName":"V","drawLine":true}}
```

This returns U (0.5, 0) and V (0, 2/3). For a comparison that needs arithmetic per category, call `render_derived_chart` with one pair of source operands per row.

```json
{"op":"computed_bars","title":"Water used","args":{"rows":[{"name":"East","operation":"multiply","left":1.5,"right":4},{"name":"West","operation":"multiply","left":2,"right":5}],"unit":"L","orientation":"horizontal","highlight":"max"}}
```

This produces 6 L and 10 L. Choose `add`, `subtract`, `multiply`, `divide` or `percent` (left × right / 100). Use 1–8 distinct categories, a single unit or `""`, horizontal or vertical bars, and `none`, `min` or `max` for highlighting. For supplied measurements or a running series, use `render_geometry` with `bars`.

Both calls return an editable drawing, an exact answer and a `verification` object with the rule, count and backend. Only `native` means that Lean ran for this call. The `generated` backend runs the exported rules locally. An independent reader can send the same argument fields plus a literal `evidence` excerpt under `reading` to `validate_operands`. Read its schema at `whitescroll://schema/operands`.

```json
{"op":"vectors","title":"Displacement","args":{"arrows":[{"origin":[180,260],"length":120,"angle":45,"color":"blue"}]}}
```

For measured diagrams, call `render_geometry` with the data in the original units. It returns an editable `title` and `drawing` offline and includes an `answer` when the construction yields a numerical summary. Use named points to build new points in dependency order. This example constructs a perpendicular from P to line AB and marks the right angle.

```json
{"op":"plane","title":"Perpendicular to a line","args":{"points":{"A":[-3,-1],"B":[3,2],"P":[-1,4]},"origin":"O","construct":[{"kind":"foot","name":"H","refs":["P","A","B"]}]}}
```

See [geometry operations](docs/guide.md#measured-diagrams) for paths, intersections, ordered attachments, intervals, motion and area.

For an aligned shadow diagram, call `render_shadow` with the labels in light order. It returns an editable `title` and `drawing` offline. Choose `sphere` or `screen`. For a spherical schematic, `receiverSize` can be `smaller`, `larger` or `unspecified` relative to the blocker. Add a `penumbra` label to show the outer rays. Provide all five dimensions in `geometry` for a measured diagram. See the [geometry options and limits](docs/guide.md#shadow-diagrams).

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

Whitescroll’s original code, icons, vector illustrations and lesson templates use the [MIT + No Capture License (MITNC-1.1)](LICENSE). This source-available license permits commercial use subject to the exclusions in Section 2. See [license scope and third-party materials](THIRD_PARTY.md) for recordings, model outputs and external tools.
