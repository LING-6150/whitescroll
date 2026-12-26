# Whitescroll

**An AI whiteboard you can interrupt.** [Try the circuit offline](#try-it-offline). Choose **Examples → Series circuit**, tap **4 Ω**, select **8** and press **Compare**. What changes when the two resistors are equal? Close the comparison to return to the original lesson. [Connect a teaching model](#set-up-the-full-app) to ask your own questions.

[Watch the 30-second trailer](docs/whitescroll-trailer.mp4) · [Try it offline](#try-it-offline) · [Set up the full app](#set-up-the-full-app) · [Full guide](docs/guide.md) · [简体中文](README.zh-CN.md)

[![The block slides uphill. A student draws a friction arrow, checks it and sees the correct downhill direction. Watch the full trailer.](docs/whitescroll-trailer.gif)](docs/whitescroll-trailer.mp4)

*The ramp and parabola are built-in lessons. The circuit uses a pre-generated AI reply. The Calculated mark is a preview feature.* [Bilingual walkthrough](docs/demo.md#whitescroll-trailer)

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

Classes stay in your browser. [Export a copy](docs/guide.md#share-an-editable-class) before clearing site data. Hosted tutors receive your questions and relevant lesson content. Cloud image services receive scene descriptions. Charges may apply.

## What gets checked

| Output | What to expect |
| --- | --- |
| Chat and class text | A model can misread the question. For calculations, inspect the tool inputs, units and result. Ordinary prose has no mathematical proof. |
| Diagrams | A measured study connects the displayed quantities to a calculation. A chart plots supplied data. A repeated directed edge is rejected. Missing branches are checked only when the corresponding checks are enabled. |
| Practice | The built-in lessons can check a friction direction or a vertex choice. The saved examples offer a fixed list of changes. |

The [subject library](docs/mcp.md#python-subject-library) has 83 exact and 36 floating-point operations. Lean verifies specific rules and constraints. It does not prove every answer or floating-point result. [Try one accepted and one rejected input](docs/mcp.md#check-an-input-boundary).

For a local session, use local Qwen and disable cloud images or use local Krea2. Choosing a cloud image service sends the scene description even with a local teaching model.

## Machine settings

See [model settings](docs/guide.md#model-settings) for hosted providers or [local setup](docs/guide.md#local-runtime) for Qwen. The [machine settings guide](docs/guide.md#machine-settings) covers runtime paths, optional Krea2 images and startup checks.

## Reuse from an MCP client

In the full app, Shift-click an independent note and a reference card, choose **Edit** and specify where the note should go. Review the outline and [apply the move](docs/guide.md#draw-and-edit) to keep the card fixed and the text intact. This uses the same `wb_place_relative` command as MCP clients.

MCP clients can draw diagrams, run calculations and edit a section you share through **Allow MCP edits**.

For a labeled array, call `calculate` with `{"op":"calculate","title":"Array","args":{"format":"grid_en","steps":[{"kind":"multiply","left":4,"right":6}]}}`. The first factor counts rows. The second counts columns. The response includes an editable drawing and the same exact result used in the working. For [other arithmetic formats](docs/mcp.md#arithmetic-and-plots), use `words_en`, `words_zh`, `value` or `quantity`.

Choose `dots_en` or `dots_zh` to draw one filled dot per item. The same factors give four rows of six editable dots. For a chart with a percentage change, pass the original values to `render_plot`. A zero starting value keeps both readings visible and labels the percentage change undefined.

For a calculation with the wrong presentation, a reviewer can call `validate_statement` with `{"reading":{"requestedFormat":"working","evidence":"Show each step."}}`. This reports a disagreement. Whitescroll checks the format in Lean before asking the model for independent clarification. Only an agreed change can proceed to recalculation and review.

An independent reader checks presentation even when the arithmetic passes. Use `requestedFormat` set to `unavailable` with a supporting excerpt if none of the formats can fulfill the request. Answer-only formats hide intermediate steps in Chat, Draw and lessons. Direct `calculate` results retain those steps.

To preview a switch with `measure_study`, use `study_reading` with the original study, the switch ID as `target` and `"open":true` or `"open":false`. Omit both `open` and `value` to read its current position. See the [switch example](docs/mcp.md#switch-comparisons).

For a [two-object position graph](docs/mcp.md#position-and-time), send the original `trajectories` study to `measure_study`. Use `target` set to `pair` for a reading, or `v0` or `v1` with a new speed in `value` for a preview. In Chat, a separate `validate_operands` reading identifies every requested change before the app can show a comparison.

The exact library includes three resistor operations. Use `ohm_ir` for current and resistance, `ohm_vr` for voltage and resistance, or `ohm_vi` for positive voltage and current magnitudes. Each returns the remaining quantity and power. For a series circuit with a known source voltage use `solve_science` with `series_dc` to keep the individual voltage drops in circuit order.

To validate an independent reading of formula inputs, call `validate_operands` with a `reading` object containing `quantities` and `evidence`. Give each quantity a unique `field` path and a numeric `value` in the operation's unit. Array positions start at zero, as in `ohms[0]`. Quote the source in `evidence`. Use `{"reading":{"status":"unclear"}}` for missing inputs. The tool validates the reading's shape. Whitescroll separately checks the quote against the original request and compares the input values before displaying a calculation.

For a labeled result, put the complete label in `args.unit` (up to 12 characters). Keep any denominator, as in `"km/h"`. This field labels the answer without converting the value.

When a generated calculation can show a label and omits `args.unit`, call `validate_statement` with the four verdicts and the requested label. For example, send `{"reading":{"resultUnit":"kg","goal":"match","givens":"match","conditions":"match","units":"match","evidence":"Give the total mass in kg."}}`. Use `""` for a unitless result and `{"reading":{"status":"unclear"}}` for uncertainty. Whitescroll checks the excerpt, reruns `calculate` with the label and reviews the revised request before showing it. See the [MCP guide](docs/mcp.md) for the verification steps.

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
