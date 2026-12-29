<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/preview/title-en-dark.svg">
    <img width="100%" alt="Whitescroll — An AI whiteboard that checks its math." src="docs/preview/title-en.svg">
  </picture>
</p>

<p align="center">
  Turn a question into an interactive lesson. Change a value or ask about a step.
</p>

<p align="center">
  <a href="https://cdn.jsdelivr.net/gh/LING-6150/whitescroll@main/docs/whitescroll-trailer.mp4"><img width="158" src="docs/preview/play-en.svg" alt="Watch the 30-second trailer"></a>
  &nbsp;
  <a href="https://ling-6150.github.io/whitescroll/"><img width="158" src="docs/preview/try-en.svg" alt="Try in browser"></a>
</p>

<p align="center">
  <a href="#what-lean-4-checks">Lean 4 checks</a> · <a href="#set-up-the-full-app">Quick start</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

<a href="https://ling-6150.github.io/whitescroll/"><img width="100%" src="docs/preview/sentence.gif" alt="Drag the Moon to change its distance, then shrink its radius from 30 to 14. The dashed outline shows the shadow at radius 20. Open the demo."></a>

**Change a yellow word or drag the drawing. The other one follows.** [Try it in your browser](https://ling-6150.github.io/whitescroll/). No installation or API key needed.

| Open | Try this | Watch what changes |
| --- | --- | --- |
| [Eclipse](https://ling-6150.github.io/whitescroll/#eclipse/30/250) | Shrink the Moon from **30** to **14** | The full shadow falls short of Earth. The dashed outline shows the shadow at radius **20** for comparison |
| [Friction](https://ling-6150.github.io/whitescroll/#friction) | Pull the red arrow the way you think friction points | Your guess is compared with the calculated direction |
| [Circuit](https://ling-6150.github.io/whitescroll/#circuit) | Drag **4 Ω** to **8 Ω** | Current falls from 1 A to 0.75 A |
| [Parabola](https://ling-6150.github.io/whitescroll/#parabola) | Drag the vertex | Both equations and the sentence update together |

Choose **Fill in your own** to edit one of these four examples, then select **Draw this**. [Demo guide](docs/guide.md#try-the-static-demo)

The demo runs without a live model. Its eclipse, circuit and friction figures were saved from Whitescroll’s own engine. Your browser computes the parabola.

<a href="https://cdn.jsdelivr.net/gh/LING-6150/whitescroll@main/docs/whitescroll-trailer.mp4"><img width="100%" src="docs/preview/film.gif" alt="Watch the 30-second trailer · Friction, a moving parabola and a calculation edit"></a>

*The [trailer](docs/demo.md#whitescroll-trailer) uses a pre-generated circuit reply. The Calculated mark is a preview feature.*

<details>
<summary>Go further on the whiteboard · Lessons, circuit and kinetic energy</summary>

[Open the whiteboard](https://ling-6150.github.io/whitescroll/board.html) for step-by-step lessons, drawing tools and export. From friction, circuit or parabola scenes, **Take the lesson** opens the matching lesson with its own values. Circuit and kinetic energy comparisons use precomputed results.

| On the whiteboard | Try this | Watch what changes |
| --- | --- | --- |
| [Parabola](https://ling-6150.github.io/whitescroll/board.html#parabola) | Open **Explore graph** and drag the vertex | Both forms of the quadratic update together |
| [Series circuit](https://ling-6150.github.io/whitescroll/board.html#circuit) | Tap **4 Ω**, choose **8**, then **Compare** | Current falls from 1 A to 0.75 A |
| **Examples → Kinetic energy** | Tap **v (m/s) = 4**, choose **6**, then **Compare** | Energy rises from 48 J to 108 J |

</details>

## What Lean 4 checks

**The math can be right and still answer the wrong question.** A cart starts at 7 m/s and accelerates at −2 m/s² for 5 seconds. Ask for displacement. The answer is **10 m**. The cart’s final velocity, **−3 m/s**, is also correct, but it answers a different question.

![Target check example. A request for displacement conflicts with a reading of final velocity.](docs/preview/motion-en.svg)

For supported tasks, a second model call reads the prompt without seeing the proposed answer. [Lean rules](src/lean/Guards.lean) compare details such as the target quantity, sign and units. Unresolved disagreements block the result. Both readings can still be wrong. Ordinary prose and floating-point estimates have no formal proof.

[Worked examples and limits](docs/verification.md) · [Native Lean and generated rules](docs/lean-runtime.md#choose-a-backend)

## Set up the full app

To generate lessons and ask your own questions, run these commands from the repository root with Python 3.11+ (use `python3` if needed).

```sh
python -B -m src.server check --no-model
python -B -m src.server --no-model
```

`--no-model` skips loading local Qwen. Open the printed address, connect a teaching model in [Model settings](docs/guide.md#model-settings) and choose **New class**. You can leave illustrations off.

Choose **Replay** for silent playback, or set up [Kokoro](docs/guide.md#take-a-class) and choose **Listen** for narration. Tap a label to ask about it. **Resume** restarts the interrupted sentence.

Classes stay in your browser. [Export a copy](docs/guide.md#share-an-editable-class) before clearing site data. Hosted models receive questions and relevant lesson content. Cloud image services receive scene descriptions, even with a local tutor. Charges may apply.

<details>
<summary>Offline demo, MCP and local models</summary>

## Try it offline

Run `python -B -m src.trial` from the repository root with Python 3.11+ and open `tmp/whitescroll-trial.html` in desktop Chrome. No extra packages required. [Walkthrough](docs/demo.md#offline-demo) · [Host the demo](docs/guide.md#try-the-static-demo)

## Reuse from an MCP client

MCP clients can draw diagrams, run calculations and edit a section you share through **Allow MCP edits**. Direct tool calls use the same domain checks. They take your arguments as supplied and skip the model’s natural-language review.

[Connect a client](docs/mcp.md#setup) · [Examples](docs/mcp-examples.md) · [Tool reference](docs/mcp.md#tools-and-resources)

## Machine settings

[Local Qwen](docs/guide.md#local-runtime) · [Machine settings](docs/guide.md#machine-settings) · [Full guide](docs/guide.md) · [Development checks](docs/guide.md#development-and-checks) · [Research](RESEARCH.md)

</details>

## License

Whitescroll’s original code, documentation, icons, vector illustrations, layouts and lesson templates are licensed under the [Apache License 2.0](LICENSE). See [NOTICE](NOTICE) for attribution and [license scope and third-party materials](THIRD_PARTY.md) for exceptions, including recordings, fonts and model outputs.
