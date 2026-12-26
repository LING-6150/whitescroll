# Whitescroll

**An AI whiteboard you can interrupt.** Watch the tutor draw a circuit as it explains each voltage drop. Tap **4 Ω** and ask *Why 4 V here?* Read the answer, then choose **Resume** to hear the interrupted sentence again.

[Watch the 30-second trailer](docs/whitescroll-trailer.mp4) · [Try it offline](#try-it-offline) · [Set up the full app](#set-up-the-full-app) · [Full guide](docs/guide.md) · [简体中文](README.zh-CN.md)

[![The block slides uphill. A student draws a friction arrow, checks it and sees the correct downhill direction. Watch the full trailer.](docs/whitescroll-trailer.gif)](docs/whitescroll-trailer.mp4)

*The ramp and parabola are built-in lessons. The circuit uses a pre-generated AI reply. The Calculated mark is a preview feature.* [Bilingual walkthrough](docs/demo.md#whitescroll-trailer)

## Try it offline

Explore two built-in lessons in English or Chinese. You only need Python 3.11+ to build the demo. It runs offline in desktop Chrome without a model, API key or extra packages.

From the repository root, run the following command. Use `python3` if needed.

```sh
python -B -m src.trial
```

Open **`tmp/whitescroll-trial.html`** in Chrome.

- **Which way does friction point?** Choose **Switch to uphill**, draw your prediction and select **Check prediction** to compare arrows. [Try the ramp](docs/guide.md#try-the-30-ramp)
- **Why add 4 and then subtract it?** Choose **Try algebra**, tap **+ 4** on line 2, then open **Explore graph**. Drag the vertex to see both equations change. [Explore the parabola](docs/guide.md#explore-the-parabola)

The circuit lesson in the video and live AI chat require the full app.

[Watch the offline demo](docs/whitescroll.mp4) · [Demo transcript](docs/demo.md#offline-demo) · [Host the static demo](docs/guide.md#try-the-static-demo) · [Share an editable class](docs/guide.md#share-an-editable-class)

## Set up the full app

To teach your own topic with a hosted model, start the server without loading local Qwen.

```sh
python -B -m src.server check --no-model
python -B -m src.server --no-model
```

The `check --no-model` command skips local model and image hardware checks. If no image provider is available, **New class** starts with illustrations off.

Open the address printed in the terminal and choose a provider in **Model settings**. Select **New class** and try the question from the video.

> Why does an 8 Ω resistor get twice the voltage of a 4 Ω resistor in a 12 V series circuit?

Choose **Replay** for silent playback or **Listen** for [Kokoro narration](docs/guide.md#take-a-class). Tap a label to ask about it. **Resume** restarts the interrupted sentence.

Classes stay in your browser. [Export a copy](docs/guide.md#share-an-editable-class) before clearing site data. Hosted tutors receive your questions and relevant lesson content. Cloud image services receive scene descriptions. Charges may apply.

## Machine settings

See [model settings](docs/guide.md#model-settings) for hosted providers or [local setup](docs/guide.md#local-runtime) for Qwen. The [machine settings guide](docs/guide.md#machine-settings) covers runtime paths, optional Krea2 images and startup checks.

## Reuse from an MCP client

MCP clients can draw diagrams, run calculations and edit a section you share through **Allow MCP edits**.

For a labeled array, call `calculate` with `{"op":"calculate","title":"Array","args":{"format":"grid_en","steps":[{"kind":"multiply","left":4,"right":6}]}}`. The first factor counts rows. The second counts columns. The response includes an editable drawing and the same exact result used in the working. For [other arithmetic formats](docs/mcp.md#arithmetic-and-plots), use `words_en`, `words_zh`, `value` or `quantity`.

The exact library includes three resistor operations. Use `ohm_ir` for current and resistance, `ohm_vr` for voltage and resistance, or `ohm_vi` for positive voltage and current magnitudes. Each returns the remaining quantity and power. For a series circuit with a known source voltage use `solve_science` with `series_dc` to keep the individual voltage drops in circuit order.

To validate an independent reading of formula inputs, call `validate_operands` with a `reading` object containing `quantities` and `evidence`. Give each quantity a unique `field` path and a numeric `value` in the operation's unit. Array positions start at zero, as in `ohms[0]`. Quote the source in `evidence`. Use `{"reading":{"status":"unclear"}}` for missing inputs. The tool validates the reading's shape. Whitescroll separately checks the quote against the original request and compares the input values before displaying a calculation.

For a [worksheet with several results](docs/mcp.md#lean-subject-library), add `outputs` to both the operand and statement readings. List only the requested symbols, in order. For instance, `"outputs":["U"]` selects voltage from `ohm_ir`. Direct library calls still return all the readings.

If an essential input is missing, `validate_response` accepts a reading such as `{"reading":{"clarification":"What duration was measured?","evidence":"average speed"}}`. The planner checks the excerpt against the original request before displaying the question. The question alone cannot authorize a calculation.

[Connect a client](docs/mcp.md#setup) · [Browse tools](docs/mcp.md#tools-and-resources) · [Try a local example](docs/mcp.md#try-a-local-call)

## Documentation

- [Full guide](docs/guide.md) · [Draw and edit](docs/guide.md#draw-and-edit) · [Inspect layers](docs/guide.md#inspect-layers-and-connections)
- [Calculation rules and limits](docs/lean-runtime.md) · [Board layout checks](docs/layout-audit.md) · [Development checks](docs/guide.md#development-and-checks)
- [Ramp walkthrough](docs/ramp.md) · [Design and measurements](RESEARCH.md)

## License

Whitescroll’s original code, icons, vector illustrations and lesson templates use the [MIT + No Capture License (MITNC-1.1)](LICENSE). This source-available license permits commercial use subject to the exclusions in Section 2. See [license scope and third-party materials](THIRD_PARTY.md) for recordings, model outputs and external tools.
