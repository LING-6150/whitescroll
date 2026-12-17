# Whitescroll

**A whiteboard you can interrupt.** Tap a force arrow or a term in an equation, ask why, then pick up the lesson where you left off.

[Watch 30 seconds](docs/whitescroll.mp4) · [Try it offline](#try-it-offline) · [Full guide](docs/guide.md) · [简体中文](README.zh-CN.md)

[![A block slides uphill. A drawn prediction is checked against the friction arrow. A handwritten −2 shifts a parabola, then dragging its vertex updates both equations.](docs/whitescroll.gif)](docs/whitescroll.mp4)

## Try it offline

From the repository root, run one command with Python 3.11 or newer. No package install, model download or API key is required.

```sh
python -B -m src.trial
```

Open **`tmp/whitescroll-trial.html`** in desktop Chrome. Use `python3` if that’s the name of your Python executable. The file includes both lessons and opens offline.

### Can you predict the next arrow?

1. Tap **Friction** on the downhill slide and ask `Why does friction point downhill?` The tutor catches the reversed direction and explains why friction points uphill. You can also choose **Why this direction?**
2. Choose **Switch to uphill**. Draw an arrow uphill from the block or select **Uphill**, then choose **Check prediction**. Compare your dashed arrow with the blue motion arrow. To see why the friction coefficient matters, cancel, reopen **Switch to uphill** and check **No friction**.
3. Select **Continue** and **Resume**. Try **Undo** to get the original problem back.

### Where did the extra 4 come from?

Select **Try algebra**. Next to **Replay**, choose **Line 2**. Watch the underlines connect **+ 4** and **− 4** as the numbers cancel. Tap **+ 4** and ask `Where did the extra 4 come from?` or `Why not add 16?` If **Class chat** stays open after an answer, select **× (Back to lesson)** in its top-right corner to return to the lesson notes. Tap **− 4** and ask `Why take 4 back out?` The offline tutor recognizes specific English and Chinese questions about the selection. Use **Why this term?** for a shortcut.

In the lesson notes, open **Explore graph**. On a phone, scroll down past the equations to find it. Next to *h*, choose **Write**, write `−2`, then use **Lasso** to circle the sign and digit together. Confirm the suggestion. Moving *h* from 2 to −2 shifts the vertex four units left. Drag the vertex to see both equations and the shift from the original update together. **Save graph** keeps your variation alongside the original lesson.

For a quick sign check, open **Explore graph → Predict vertex**. Where is the vertex of `y = (x + 3)² − 2`? Pick a point, then choose **Verify on graph**. **Back to graph** returns to your own work.

[Demo transcript](docs/demo.md) · [Host the static demo](docs/guide.md#try-the-static-demo) · [Share an editable class](docs/guide.md#share-an-editable-class)

## Set up the full app

The video shows the offline lessons with built-in explanations. Connect a tutor in the full app to ask your own questions or generate a lesson on another topic.

| What you want to do | Where to start |
| --- | --- |
| Ask a follow-up about a selected diagram | [Run the full app](docs/guide.md#set-up-the-full-app) and choose [local Qwen](docs/guide.md#local-runtime) or a [hosted model](docs/guide.md#model-settings). |
| Listen, interrupt and resume | [Set up narration](docs/guide.md#take-a-class) and try the [ramp walkthrough](docs/ramp.md). |
| Draw and edit a lesson | [Edit objects](docs/guide.md#draw-and-edit), [plot data](docs/guide.md#charts-and-directed-graphs) or [browse illustrations](docs/guide.md#find-a-resource). |

Classes stay in the current browser. Use one editing tab and [export your work](docs/guide.md#share-an-editable-class) before clearing site data. A hosted tutor receives relevant lesson content and questions. [Check what a class file includes](docs/guide.md#share-an-editable-class) before sharing it.

## Machine settings

The offline file needs no configuration. For the full app, stop the server before editing [machine.json](machine.json). Check the [runtime paths](docs/guide.md#machine-settings) and set `krea2.enabled` to `false` if you don’t have Krea2 installed.

## Reuse from an MCP client

Start the stdio adapter with `python -B -m src.mcp_stdio` or `.\run.cmd mcp`. Read `whitescroll://layout/flow` and call `validate_diagram` to try a model-free round trip. To edit a shared board, first call `wb_get_scene` for the current object IDs and revision.

[Client examples and tool schemas](docs/guide.md#reuse-from-an-mcp-client) · [Check a board layout](docs/layout-audit.md) · [Development checks](docs/guide.md#development-and-checks) · [Design and measurements](RESEARCH.md)

## License

Whitescroll’s original code, icons, vector illustrations and lesson templates use the [MIT License](LICENSE). See [license scope and third-party materials](THIRD_PARTY.md) for recordings, model outputs and external tools.
