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

## Reuse from an MCP client

Start the stdio adapter with `python -B -m src.mcp_stdio` or `.\run.cmd mcp`. Read `whitescroll://layout/flow` and call `validate_diagram` to try a model-free round trip. To edit a shared board, first call `wb_get_scene` for the current object IDs and revision.

For automatic visual selection, call `plan_diagram` with `{"prompt":"Map the dependencies in a publishing workflow","visuals":true}`. The model can return a card plan, an editable `title` and `drawing`, a validated `graphic` or an `image` suggestion. A suggestion does not submit an image job. Optional `art` and `icons` fields on automatic cards reference the illustration library. Omit `visuals` for the original card-only result. In board chat, `ask_tutor` accepts `"board":true,"visuals":true` to enable the same graph and image proposals.

For a guided SVG lesson, call `generate_lesson` with `{"topic":"Reading a quadratic graph","level":"Intermediate","index":0,"outline":[],"slide_count":"auto","svg":true,"images":"none","guided":true,"sceneVersion":1}`. On the next page, increment `index`, append the returned heading to `outline` and reuse `slide_count`. If the result has a `study`, pass it unchanged as `priorStudy`. To include all earlier guided steps, send `stepHistory` in page order. Each entry contains `steps` with the original `stepId`, cumulative `strokes` and a short public `cue` of up to 36 characters, plus that page’s `study` if present. The server checks the order and recalculates supported marks. Use the same arguments with either MCP handshake. See the [protocol and drawing examples](docs/guide.md#reuse-from-an-mcp-client).


Use explicit graph fields for offline styles. A text instruction uses the selected model, including when a graph is supplied. Only the instruction goes to the model.

For an editable decision diagram, call `render_graphic` with the following arguments. The local renderer checks the labeled retry and every consecutive pair in the required path before producing SVG. Removing the return edge makes the call fail.

```json
{"graph":{"nodes":[{"id":"a","label":"Draft"},{"id":"b","label":"Review"},{"id":"c","label":"Publish"}],"edges":[{"source":"a","target":"b"},{"source":"b","target":"a","label":"Revise"},{"source":"b","target":"c","label":"Approve"}],"checks":["retry"],"paths":[["a","b","a","b","c"]]}}
```

[Client examples and tool schemas](docs/guide.md#reuse-from-an-mcp-client) · [Check a board layout](docs/layout-audit.md) · [Development checks](docs/guide.md#development-and-checks) · [Design and measurements](RESEARCH.md)

## License

Whitescroll’s original code, icons, vector illustrations and lesson templates use the [MIT License](LICENSE). See [license scope and third-party materials](THIRD_PARTY.md) for recordings, model outputs and external tools.
