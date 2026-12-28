# Whitescroll

**An interactive AI whiteboard with Lean 4 verification.** Interrupt a lesson, ask about a word or change a measurement. A large language model (LLM) interprets your question. Whitescroll uses Lean rules to check details such as which word the model marked, which values it used and which result it displayed.

[Natural-language annotation](#natural-language-annotation) · [Physics calculations](#physics-calculations) · [Try it offline](#try-it-offline) · [Set up the full app](#set-up-the-full-app) · [Full guide](docs/guide.md) · [简体中文](README.zh-CN.md)

[![The block slides uphill. A student draws a friction arrow, checks it and sees the correct downhill direction. Watch the full trailer.](docs/whitescroll-trailer.gif)](docs/whitescroll-trailer.mp4)

*The ramp and parabola are built-in lessons. The circuit uses a pre-generated AI reply. The Calculated mark is a preview feature.* [Watch the 30-second trailer](docs/whitescroll-trailer.mp4) · [Bilingual walkthrough](docs/demo.md#whitescroll-trailer)

## How Lean checks LLM inputs and outputs

In the [full app](#set-up-the-full-app), the model proposes a tool call. For supported tasks, a separate call asks the model to read the original request without seeing the proposed answer. Whitescroll uses [rules defined in Lean](src/lean/Guards.lean) to compare specific details from both readings. If they disagree, Whitescroll requires fresh confirmation before applying a correction, then checks the result again. Unresolved disagreements block the result.

### Natural-language annotation

> Label both uses of “fish” by part of speech in the sentence “We fish for fish.”

The first **fish** is a verb and the second is a noun. Whitescroll tracks each occurrence by its character positions in the original sentence, counting spaces. The marks must cover **4–7** and **13–16**, and each label must match the independent review of that occurrence.

Suppose the draft labels both words “verb” but an independent reading assigns `VERB` and `NOUN`. Whitescroll rejects the shared label. [Lean checks](src/lean/Annotation.lean) that the tags belong to the [Linglib vocabulary](docs/lean-runtime.md#linglib-vocabularies). The model still makes the grammatical judgment.

### Physics calculations

> A cart has an initial velocity of 7 m/s and a constant acceleration of −2 m/s². Find only its displacement after 5 s.

1. An independent reading extracts the **initial velocity, acceleration and duration** without seeing the proposed values. A proposal using +2 m/s² fails the comparison with −2 m/s².
2. The `motion_1d` operation computes both final velocity and displacement. Both reviews must select **displacement alone**. A correct velocity of −3 m/s would answer a different question.
3. The board shows `Δx = u t + a t² / 2` and the tool’s result, **Δx = 10 m**. [Lean proves](src/lean/Science.lean) that this formula agrees with the tool’s average-velocity calculation for constant acceleration.

These checks establish consistency between structured readings. Two model calls can still share a misreading. [See what else gets checked](#what-gets-checked).

## Try it offline

The trial includes two saved English classes with precomputed comparisons and two built-in lessons with English and Chinese shortcuts. You only need Python 3.11+ to build it. It runs offline in desktop Chrome without a model, API key or extra packages.

From the repository root, run the following command. Use `python3` if needed.

```sh
python -B -m src.trial
```

Open **`tmp/whitescroll-trial.html`** in Chrome.

- **How does the current change?** In **Examples → Series circuit**, tap the **4 Ω** label, choose **8** and press **Compare**. Current falls from 1 A to 0.75 A. Each resistor now drops 6 V. Select **Close** to return. To try it during replay, jump to the final step of the first diagram, wait for the full diagram, compare, then choose **Resume**.
- **How does speed affect energy?** Switch to **Kinetic energy** in the same menu. Tap **v (m/s) = 4**, choose **6** and compare. The energy changes from 48 J to 108 J. On narrow screens use the arrows beside the thumbnail to see more labels.
- **Which way does friction point?** Choose **Switch to uphill**, draw your prediction and select **Check prediction** to compare arrows. [Try the ramp](docs/guide.md#try-the-30-ramp)
- **Why add 4 and then subtract it?** Choose **Try algebra**, tap **+ 4** on line 2, then open **Explore graph**. Drag the vertex to see both equations change. [Explore the parabola](docs/guide.md#explore-the-parabola)

Saved classes offer only the listed changes. Live questions, new topics and voice narration require the full app.

[Watch the offline demo](docs/whitescroll.mp4) · [Demo transcript](docs/demo.md#offline-demo) · [Host the static demo](docs/guide.md#try-the-static-demo) · [Share an editable class](docs/guide.md#share-an-editable-class)

## Set up the full app

To teach your own topic with a hosted model, start the server without loading local Qwen.

```sh
python -B -m src.server check --no-model
python -B -m src.server --no-model
```

The `check --no-model` command skips local model and image hardware checks. If no image provider is available, **New class** starts with illustrations off.

Open the address printed in the terminal and choose a teaching provider in **Model settings**. Select **New class** and try a different problem with illustrations off.

> A 3 kg cart travels at 5 m/s. Explain how speed affects kinetic energy and calculate the energy in joules.

Choose **Replay** for silent playback or **Listen** for [Kokoro narration](docs/guide.md#take-a-class). Tap a label to ask about it. **Resume** restarts the interrupted sentence.

Open [Checkpoints](docs/guide.md#restore-an-edit-or-resume-from-an-earlier-slide) beside **Redo** to restore a saved edit. To rewrite a lesson from an earlier slide, select that slide, choose **Keep through slide**, make your edits and press **Resume**. You can still restore the original ending.

Classes stay in your browser. [Export a copy](docs/guide.md#share-an-editable-class) before clearing site data. Hosted tutors receive your questions and relevant lesson content. Cloud image services receive scene descriptions. Charges may apply.

For a local session, use local Qwen and disable cloud images or use local Krea2. Choosing a cloud image service sends the scene description even with a local teaching model.

## What gets checked

| Task | What the rules check |
| --- | --- |
| [Text annotations](docs/mcp.md#text-annotations) | Brackets stay on one line and can nest. A speaker arrow must start at the declared speaker and point to the opening of the quotation. |
| [Calculations and lessons](docs/lean-runtime.md#guard-audit) | The reviewer must confirm the goal, givens, conditions and units. A guided calculation uses the same tool result for the worked example and quiz answer. |
| [Circuit comparisons](docs/mcp.md#switch-comparisons) | Changing one switch must leave every other switch in its original state. |
| [Directed graphs](docs/mcp.md#networks-and-routes) | Duplicate directed edges are rejected. Missing branches are checked when the corresponding checks are enabled. |
| [Charts](docs/lean-runtime.md#checked-charts-and-axis-crossings) | A percentage change from zero must appear as undefined. |
| [Linear proofs](docs/lean-runtime.md#linear-theorems) | Both readings must agree on the domain, variables, assumptions and conclusion. Native Lean must prove the formal implication before Draw or Chat presents it as verified. |

The [subject library](docs/mcp.md#python-subject-library) has 84 exact and 36 floating-point operations. Both use input constraints defined in Lean. **Ordinary prose and floating-point estimates have no formal proof.** [Try one accepted and one rejected input](docs/mcp.md#check-an-input-boundary).

The startup check reports `"lean": "lean"` for native Lean or `"lean": "generated"` for portable execution with generated rules. Only native Lean can verify a new proof. [Choose a backend](docs/lean-runtime.md#choose-a-backend).

## Machine settings

See [model settings](docs/guide.md#model-settings) for hosted providers or [local setup](docs/guide.md#local-runtime) for Qwen. The [machine settings guide](docs/guide.md#machine-settings) covers runtime paths, optional Krea2 images and startup checks.

## Reuse from an MCP client

In the full app, Shift-click an independent note and a reference card, choose **Edit** and specify where the note should go. Review the outline and [apply the move](docs/guide.md#draw-and-edit) to keep the card fixed and the text intact. This uses the same `wb_place_relative` command as MCP clients.

MCP clients can draw diagrams, run calculations and edit a section you share through **Allow MCP edits**. Direct tool calls use the same domain checks. They take your arguments as supplied and skip the model’s natural-language review.

For a direction change, read `wb_get_scene` and find the directed link or free arrow by its own ID. For example, if the scene contains a link `edge-3` at revision `r7`, send this call on the initialized connection.

```json
{"jsonrpc":"2.0","id":31,"method":"tools/call","params":{"name":"wb_reverse","arguments":{"target":"edge-3","revision":"r7"}}}
```

Check `changed` and `affectedLinks`, then read the scene again. To remove a link, use `wb_delete` with its ID and the new revision. Deleting a node also removes its incident links. See [board operations](docs/mcp.md) for selection, preview and undo behavior.

For [classroom tools](docs/mcp.md), pass the same `topic` to `plan_outline`, `generate_lesson` and `ask_tutor`. Each accepts up to 600 Unicode code points and preserves the original spacing. For example, start with `{"topic":"How does a map show a winding path?","level":"Beginner"}` in `plan_outline`.

For a [straight-line graph with working](docs/mcp.md#straight-line-graphs), use `render_algebra` with `op` set to `linear_plot`. Pass the original points or initial value and signed rate. The tool derives the equation, labels the requested crossings and checks the first time a level is reached on a closed interval.

For a [coordinate plot with working](docs/mcp.md#cartesian-working), call `render_geometry` with `op` set to `plane`. Include `args.work` to calculate distances and triangle areas from named points, or extrema and roots from a quadratic on a closed interval. The answer and diagram share the same calculations.

For [text annotations](docs/mcp.md#annotation-spans-and-references), use `compose_board` with `op` set to `annotate`. Give each occurrence its own ID, even when two words have identical spelling. [`validate_text_marks`](docs/mcp.md#text-marks-and-quotations) accepts character positions for an independent reading.

To return several quantities, call `calculate` with [named results](docs/mcp.md#arithmetic-and-plots). For example, `{"op":"calculate","title":"Length","args":{"steps":[{"kind":"add","left":35,"right":45},{"kind":"multiply","left":"r1","right":2}],"results":[{"step":"r1","name":"One side","unit":"cm"},{"step":"r2","name":"Both sides","unit":"cm"}]}}` returns 80 cm and 160 cm. Each result has its own unit. Only the tool supplies values.

For a labeled array, call `calculate` with `{"op":"calculate","title":"Array","args":{"format":"grid_en","steps":[{"kind":"multiply","left":4,"right":6}]}}`. The first factor counts rows. The second counts columns. The response includes an editable drawing and the same exact result used in the working. For [other arithmetic formats](docs/mcp.md#arithmetic-and-plots), use `words_en`, `words_zh`, `value` or `quantity`.

Choose `dots_en` or `dots_zh` to draw one filled dot per item. The same factors give four rows of six editable dots. For a chart with a percentage change, pass the original values to `render_plot` with `"change":{"kind":"percent","unit":""}` inside `args`. Put any measurement unit on `yLabel`. The chart displays the signed difference and rate. At a zero baseline the difference remains visible and the rate is undefined. Omit `change` for a chart alone.

With `validate_relations`, first report where branches split and merge. For example, `{"reading":{"flowTopology":{"inlet":"splitAfterSource","outlet":"mergeAtSink"}}}` describes a separate fork and a direct arrival. Use [`flowStops` and `flowSections`](docs/mcp.md) to identify a separate stop and check the routes. Keep internal object IDs local.

Use separate [`validate_relations` readings](docs/mcp.md) for physical ownership and drawing instructions. For example, `{"reading":{"flowOwnership":"individual","kind":"segment","evidence":"each branch has its own pipe"}}` and `{"reading":{"flowDisplay":"showPart","evidence":"label each pipe"}}` keep the physical connection and its requested label distinct. Quote each instruction from the original request.

For a compressed caption, call `validate_relations` with `{"reading":{"flowCaption":"inlet valve","evidence":"the upper inlet valve opens"}}`. Supply the source and adjacent stops to the reader. Keep internal IDs and the proposed wording private. See the [verification examples](docs/mcp.md#source-and-geometry-checks) for geometry and calculation outputs.

Choose `args.format` of `diagram` in `calculate` for an editable diagram of every arithmetic step. The inputs, operator, result and final unit come from the tool. A custom scene or graph needs its own supported renderer.

Use `validate_component` with `spatialOrder` for strict relative positions. List the left subject first on `x` and the upper subject first on `y`. Keep equal-center constraints in `alignments`.

When calling [`validate_sketch`](docs/mcp.md#sketch-objects-and-pointers), give each subject one main `mark`. Put any additional shape IDs in `parts`. Use `pointer` for a connector between a caption and its own shape and `arrow` between two shapes. Keep the connector ID in `via`.

Use `validate_component` with [`captionRoles` or `explanation`](docs/mcp.md#sketch-objects-and-pointers) to identify unassigned text or cite the visible text that explains the drawing.

For a calculation with the wrong presentation, a reviewer can call `validate_statement` with `{"reading":{"requestedFormat":"working","evidence":"Show each step."}}`. This reports a disagreement. Whitescroll checks the format in Lean before asking the model for independent clarification. Only an agreed change can proceed to recalculation and review.

An independent reader checks presentation even when the arithmetic passes. Use `requestedFormat` set to `unavailable` with a supporting excerpt if none of the formats can fulfill the request. Answer-only formats hide intermediate steps in Chat, Draw and lessons. Direct `calculate` results retain those steps.

To preview a switch with `measure_study`, use `study_reading` with the original study, the switch ID as `target` and `"open":true` or `"open":false`. Omit both `open` and `value` to read its current position. See the [switch example](docs/mcp.md#switch-comparisons).

For a [two-object position graph](docs/mcp.md#position-and-time), send the original `trajectories` study to `measure_study`. Use `target` set to `pair` for a reading, or `v0` or `v1` with a new speed in `value` for a preview. In Chat, a separate `validate_operands` reading identifies every requested change before the app can show a comparison.

The exact library includes three resistor operations. Use `ohm_ir` for current and resistance, `ohm_vr` for voltage and resistance, or `ohm_vi` for positive voltage and current magnitudes. Each returns the remaining quantity and power. For a series circuit with a known source voltage use `solve_science` with `series_dc` to keep the individual voltage drops in circuit order. For one resistor per parallel branch, call `solve_science` with `{"op":"parallel_dc","title":"Branch currents","args":{"volts":12,"ohms":[4,6,6]}}`. This gives 3 A, 2 A and 2 A in order, then 7 A at the source. Supply two to six positive resistances in ohms and a positive voltage in volts.

To validate an independent reading of formula inputs, call `validate_operands` with a `reading` object containing `quantities` and `evidence`. Give each quantity a unique `field` path and a numeric `value` in the operation's unit. Array positions start at zero, as in `ohms[0]`. Quote the source in `evidence`. Use `{"reading":{"status":"unclear"}}` for missing inputs. The tool validates the reading's shape. Whitescroll separately checks the quote against the original request and compares the input values before displaying a calculation.

For a labeled result, put the complete label in `args.unit` (up to 12 characters). Keep any denominator, as in `"km/h"`. This field labels the answer without converting the value.

For a guided lesson, call `validate_statement` with a `claimChecks` reading. When the request supplies `inspect`, return only the assigned IDs and read the other groups for context. Include one row per requested group, for example `{"reading":{"claimChecks":[{"id":1,"constraint":"The sign can reverse if the opposing effect dominates.","verdict":"match","scope":"assumption"}],"evidence":"Compare the two effects."}}`. This row flags a missing condition even though the underlying facts match. Each row needs a factual verdict and a separate scope check. Only `match` with `supported` passes.

For quiz review, use `validate_statement` with a `quizTask` reading of the question alone and a separate `quizResponse` reading of the answer. For example, a question about an increase might have a single outcome with ID 2. An answer could supply `{"reading":{"quizResponse":{"extent":"one","covered":[{"role":"target","id":2,"words":"the duration decreases"}],"conditions":"supported","necessity":"absent","guarantee":"absent"}}}`. The [MCP guide](docs/mcp.md#lean-subject-library) explains how to identify the outcome and quote the passages.

For a worksheet input review, use `validate_statement` with a `dependencies` reading. When `inspect` names one passage, return that field only, for example `{"reading":{"dependencies":{"field":"notes","claims":[]}}}` if the notes make no complete formula claim. The [MCP guide](docs/mcp.md#lean-subject-library) explains how to reference the actual worksheet terms and cite the teaching text.

If a claim review supplies `sourceExcerpt`, check that passage against the entire request and review the assigned IDs again. Send the judgments and a boolean in the same `validate_statement` call, for example `{"reading":{"claimChecks":[{"id":1,"constraint":"The competing effect can reverse the sign.","verdict":"match","scope":"assumption"}],"sourceApplies":true}}`. Use `false` for an unrelated passage or `{"reading":{"status":"unclear"}}` for uncertainty. A positive source decision alone cannot approve the claim.

For a recall card, check the spoken question and caption before seeing the answer. A yes/no question can have a correct negative answer. A question that asks why a statement is true needs evidence that it holds. The full page receives another review. When a revised explanation teaches a unit conversion, the reviewer also checks the operation, the units and which way the ratio goes.

When a generated calculation can show a label and omits `args.unit`, call `validate_statement` with the four verdicts and the requested label. For example, send `{"reading":{"resultUnit":"kg","goal":"match","givens":"match","conditions":"match","units":"match","evidence":"Give the total mass in kg."}}`. Use `""` for a unitless result and `{"reading":{"status":"unclear"}}` for uncertainty. Whitescroll checks the excerpt, reruns `calculate` with the label and reviews the revised request before showing it. See the [MCP guide](docs/mcp.md) for the verification steps.

To show a measured result at a chosen precision, use the operation's optional [`args.report`](docs/mcp.md#worksheet-units-and-precision). For example, call `lean_library` with `{"op":"vector_magnitude","title":"Displacement","args":{"x":2,"y":3,"report":{"lengthUnit":"cm","rounding":[{"symbol":"r","places":2}]}}}`. The result retains the exact radical and shows `r = √(13) cm ≈ 3.61 cm`.

For [uniform draws](docs/mcp.md#uniform-draws), call `solve_sampling` with `{"op":"finite_draws","title":"Two draws","args":{"sizes":[4,2],"replacement":false,"events":[{"name":"One of each","sequence":[1,2],"order":"any","complement":false}]}}`. The probability is 8/15. With `"order":"fixed"`, only group 1 followed by group 2 counts, giving 4/15.

For one draw from consecutive [numbered labels](docs/mcp.md#uniform-draws), call `solve_sampling` with `{"op":"integer_draw","title":"Winning labels","args":{"first":5,"last":16,"conditions":[{"kind":"remainder","divisor":3,"remainder":0},{"kind":"ending","digits":"6"}],"match":"any","language":"en"}}`. The label 6 satisfies both conditions and counts once. The five winning labels are 6, 9, 12, 15 and 16. The probability is 5/12.

For an entire numeric line, call `render_plot` with `{"op":"chart","title":"Level","args":{"type":"line","points":[[2,5],[4,5],[8,14]],"work":{"queries":["netChange","averageRate"],"language":"en","xUnit":"h","yUnit":"cm"}}}`. The level rose 9 cm over 6 h, an average of 1.5 cm/h including the pause. Use `rates` for a separate slope on each interval. Add `initialValue` or `finalValue` to report the first or last vertical reading, even if that reading also equals the minimum or maximum.

For [ordered observations and statistics](docs/mcp.md#calculations-on-measurements), call `solve_science` with `{"op":"statistics","title":"Lengths","args":{"values":[5,2,2,7],"work":{"queries":["ascending","median","range"],"language":"en","xUnit":"","yUnit":"cm"}}}`. Keep repeated values in source order. A `render_plot` chart or a `render_geometry` drawing of directly measured bars accepts the same `work` object.

For a [worksheet with several results](docs/mcp.md#lean-subject-library), add `outputs` to both the operand and statement readings. List only the requested symbols, in order. For instance, `"outputs":["U"]` selects voltage from `ohm_ir`. Direct library calls still return all the readings.

For constant acceleration, call `solve_science` with `{"op":"motion_1d","title":"Motion","args":{"initialMps":7,"accelerationMps2":-2,"seconds":5}}`. The tool returns both velocity and displacement. To show velocity alone, both readings must select `"outputs":["v"]`. A measured lesson records that choice in its study. Pass the entire study to [`measure_study`](docs/mcp.md#science-and-measured-objects) to keep the same result in a comparison.

If an essential input is missing, `validate_response` accepts a reading such as `{"reading":{"clarification":"What duration was measured?","evidence":"average speed"}}`. The planner checks the excerpt against the original request before displaying the question. The question alone cannot authorize a calculation.

[Connect a client](docs/mcp.md#setup) · [Browse tools](docs/mcp.md#tools-and-resources) · [Try a local example](docs/mcp.md#try-a-local-call)

## Documentation

- [Full guide](docs/guide.md) · [Draw and edit](docs/guide.md#draw-and-edit) · [Inspect layers](docs/guide.md#inspect-layers-and-connections)
- [Calculation rules and limits](docs/lean-runtime.md) · [Board layout checks](docs/layout-audit.md) · [Development checks](docs/guide.md#development-and-checks)
- [Ramp walkthrough](docs/ramp.md) · [Design and measurements](RESEARCH.md)

## License

Whitescroll’s original code, icons, vector illustrations and lesson templates use the [MIT + No Capture License (MITNC-1.1)](LICENSE). This source-available license permits commercial use subject to the exclusions in Section 2. See [license scope and third-party materials](THIRD_PARTY.md) for recordings, model outputs and external tools.
