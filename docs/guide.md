# Whitescroll guide

[Overview](../README.md) · [中文版](../README.zh-CN.md) · [Watch the demo](whitescroll.mp4)

| Goal | Start here |
| --- | --- |
| Try a lesson | [Offline file](#share-a-single-offline-file) · [Physics](#try-the-30-ramp) · [Algebra](#complete-the-square) · [Export a class](#share-an-editable-class) |
| Connect a tutor | [Setup](#set-up-the-full-app) · [Start and stop](#start-and-stop) · [Choose a model](#model-settings) · [Take a class](#take-a-class) |
| Build a board | [Illustrations](#find-a-resource) · [Charts](#charts-and-directed-graphs) · [Editing and shortcuts](#draw-and-edit) |
| Run locally | [Machine settings](#machine-settings) · [Local runtime](#local-runtime) · [SSD cache](#ssd-prefix-cache) |
| Develop | [MCP](#reuse-from-an-mcp-client) · [Checks](#development-and-checks) |

Run commands from the repository root.

## Try the static demo

Run these commands from the repository root with Python 3.11 or newer. If your system uses `python3`, substitute it in both commands. The demo needs no extra packages, model weights or API keys.

```sh
python -B -m src.demo
python -B -m http.server --bind 127.0.0.1 --directory tmp/demo
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/). On your first visit, look for **Guided demo · No model** and a block on a ramp. Leave the terminal open while browsing. Press Ctrl+C to stop the server.

The demo bundles English and Chinese explanations. After the first load, you can explore both lessons offline in the open tab. To host the demo for others, publish only `tmp/demo/` on a static HTTPS site.

### Share a single offline file

If you received **whitescroll.html**, open it directly in desktop Chrome. You can start offline, switch lessons and import a class. No local server or model is required. To keep edits when moving the file, [export a separate class](#share-an-editable-class). Browser storage for local files can vary.

For a Python-only alternative, run `python -B -m src.trial` and open `tmp/whitescroll-trial.html` in desktop Chrome. This file uses browser import maps.

For a smaller file, put the optional `esbuild` CLI on your PATH (tested with 0.27.7) and run `python -B -m src.demo --single-file`. Share `tmp/whitescroll.html`. It contains the two guided lessons and built-in resources. It does not include your class library. The regular static build above only needs Python.

## Try the 30° ramp

1. The block is sliding downhill. When the red **Friction** label appears, tap it and choose **Why this direction?** The explanation appears on the board. If **Class chat** is open, select **× (Back to lesson)**. Choose **Replay** in the lesson notes to watch the forces appear again.
2. Choose **Switch to uphill**. Which way will friction point now? Draw an arrow along the ramp or pick a direction, then choose **Check prediction**.
3. If you predicted uphill, compare your dashed purple arrow with the red correction. Kinetic friction opposes sliding, so it now points downhill. Choose **Continue** to update the lesson and **Resume** to replay it. **Undo** restores the previous lesson and answer.

To start fresh, open **Library → Resources → Ramp demo · No model**. Choose **Friction on a ramp** instead to change the mass, gravity or friction coefficient before creating the lesson.

## Complete the square

Choose **Try algebra** in the demo or **Library → Resources → Complete the square** in either version. Choose **Replay** to follow the three lines from `y = x² − 4x + 3` to `y = (x − 2)² − 1`.

1. On the second line, tap **+ 4** and choose **Why this term?** Squaring half the coefficient of x gives 4. To ask in Chinese, select the same term and type **为什么要加 4？** If **Class chat** stays open after an answer, select **× (Back to lesson)** in its top-right corner to return to the lesson notes.
2. Ask about **− 4**. Subtracting 4 keeps the value of y unchanged. Select the line heading and choose **Why this step?** to see how the two operations fit together.
3. If you interrupted playback, choose **Resume** to continue. You can also use the numbered **Line** buttons next to **Replay** to revisit a step.

The walkthrough follows the original equations. If you edit them, restore all three lines in order without overlap to use the guided questions again.

### Explore the parabola

In the lesson notes, open **Explore graph**. On a phone, scroll down past the equations to find it. Drag the vertex or move the **h** and **k** sliders. Moving from (2, −1) to (−2, 3) gives `y = (x + 2)² + 3`, or `y = x² + 4x + 7`.

**Save graph** adds a preview you can reopen. The equations, narration and quiz keep the original example. **Undo** reverts a save. **Cancel** discards a draft.

### Write a parameter

Choose **Write** next to **h** or **k**. Write an integer from −5 to 5, leaving a gap between the sign and digit. Choose **Lasso** and circle the number. Check the suggested value, then choose **Confirm** to update the draft. If the browser misreads your handwriting, circle it again or choose from the list.

The pad matches one signed digit against local templates. It cannot read equations or existing board ink. Only saved parameter values become part of the class.

## Share an editable class

The demo and full app keep separate libraries in your browser. To move a class between them or share it with someone else, choose **Export → Save editable class**.

To open the file, choose **Library → Import class**, select the `.whitescroll.json` file, check the title and section count, then choose **Import copy**. Try a fresh prediction or move a saved graph’s vertex. The original stays intact.

**Review before sharing.** The file includes every section, lesson text, quiz answers, personal notes, ink, completed pictures and underlying chart data. Check pictures and annotations, especially detached drawings in older classes. Erasing a chart mark can leave its data in the file. Review points and labels in the full app’s **Edit graph data**.

Classes with attached quadratic, circuit, flow or science studies use file version 2. They include the calculation inputs and the links between those inputs and drawing objects. Import gives each copy fresh IDs and keeps a shared object's identity across sections. In the full app you can select a supported point, series resistor or worksheet input to try a new value. Temporary comparisons stay private. Version 1 files still open with their original drawing and playback data. Older readers need an update to open version 2.

The file omits chat, tutor follow-ups and their sketches, prediction results, undo history, machine settings and credentials. Finish generating the class and resolve or remove any pending or missing pictures. The finished volcanic islands example shares its single section without the optional generation plan. Completed pictures are embedded as PNGs. Standard files support up to 64 sections, 512 objects per section, 2,000 objects in total, and 65,536 UTF-16 units of board text within 2 MiB.

### Recover a large class or unsaved edits

**Keep the tab with your edits open.** If another tab saved first, choose **Save a copy** to add a separate class. If browser storage is full or unavailable, use the export button in the warning. It downloads the current class directly from this tab. Verify the file before choosing **Discard & reload**. Downloading leaves the unsaved warning in place.

When editing a lesson or title or duplicating a section, Whitescroll checks the file before applying the change so a standard class stays shareable. For freehand drawing, adding sections and other board edits, you can continue beyond standard capacity. When a completed class exceeds a standard limit, **Export → Save editable class** automatically uses a `.whitescroll-recovery.json` file. A notice explains which limit was reached. Recovery files keep the same editable content and privacy exclusions. They support up to 128 sections, 4,096 objects per section, 8,192 objects in total and 262,144 UTF-16 units of board text within 16 MiB. Both formats allow up to 16,777,216 decoded image pixels in total. Each copy of an image counts. The same limits on individual fields and strokes still apply. If only the current section number would take a recovery file past 16 MiB, the file opens at the first section and keeps all content.

Open the file with **Library → Import class → Import copy** in this version of Whitescroll. Choose a browser profile with enough free storage. If the recovery file cannot fit, choose **Open in this tab** after the storage warning. This requires the previous class to be saved first. You can edit and re-export the copy even when it is too large to save in the library. Keep the file until you have verified the new download. Check the restored edits before closing the original tab. Older versions only read standard files. Once a class fits the standard limits again, the next export automatically uses the standard format.

### Recover an unfinished class or a board beyond the limits

Keep the original tab open. Choose **Export → Recover editable draft**. If a normal export fails, Whitescroll opens the same review automatically. If the first slide or a later section arrived in the background while saving failed, choose **Recover background class** in the warning and verify the class name.

Review the sections and pictures before downloading. A draft keeps existing lesson text, answers, chart data and public board edits. It excludes chat, private sketches, predictions, generation jobs and credentials. A missing, damaged or pending picture becomes a text placeholder in the copy. Refresh the draft after the original picture becomes available. Large pictures may have separate PNG buttons. Keep those PNGs with the draft. They are not linked automatically.

Download **each** part and check it with **Library → Import class** in this version. Each part opens as an independent editable class, with the same 16 MiB and content limits as recovery files. Split sections may repeat the lesson text. A very long stroke may become several strokes. If a connected group cannot fit safely, keep the source and use the section selector to recover other sections. A draft cannot reconstruct a deleted section or an unfinished generation request.

Only continuous partial lessons with suitable titles can resume in the full app. **Resume** sends the current lesson context to the configured model. Importing a draft does not start generation. Split files and snapshots with missing lessons retain their existing pages without generation controls. A ramp snapshot omits the interactive calculator. Keep your files until you have reopened and checked all parts, even if the browser reports that a copy was saved.

For a flat copy of one board, choose **PNG image** or **SVG vector**. These images can include visible questions, answers and annotations.

## Set up the full app

Use the full app for open-ended chat, class generation, local [Kokoro narration](#take-a-class) or [MCP tools](#reuse-from-an-mcp-client). The Windows launcher uses machine-specific paths in [machine.json](../machine.json). With the server stopped, review [Machine settings](#machine-settings) and set `krea2.enabled` to `false` if you don’t have Krea2.

To start without local text generation, run these from the project root.

```sh
python -B -m src.server check --no-model
python -B -m src.server --no-model
```

- **Hosted tutor** — In PowerShell, you can also run `.\run.cmd check --no-model`, then `.\run.cmd --no-model`. Open the reported address and choose a provider in [Model settings](#model-settings). Hosted providers receive relevant lesson text and questions. API charges may apply.
- **Local tutor** — Configure [llama.cpp and Qwen](#local-runtime), run `.\run.cmd check` and resolve missing files before [starting the server](#start-and-stop).

To try a model reply, open **Library → Resources → Friction on a ramp → Create lesson**. Select **Friction** and type *Why does the red arrow point uphill while the block slides downhill? Answer in one short sentence.* Look for **Tutor · Model**. The **Why this direction?** shortcut uses **Tutor · Local rule** even with a model connected.

In the algebra lesson, select **+ 4** and ask *How would the graph move if we added 4 without subtracting it?* The tutor receives the selected term, its equation and the preceding line when available.

See the [design notes and measurements](../RESEARCH.md) for the OpenMAIC review and local model caching.

## Start and stop

Open [the board](http://127.0.0.1:8787) if the server is already running. To start from this folder in PowerShell, run the following command.

```powershell
.\run.cmd
```

Leave that console open. Stop it with Ctrl+C or run `.\run.cmd stop` from another PowerShell window. The stop command also works for the background instance. It addresses this app using a local stop token. No service or startup entry is installed. To use just the board and library without Qwen generation, launch with `.\run.cmd --no-model`.

The default teacher uses **Qwen3.8-27B Q4_K_M** when the local conversion is available. This keeps the 27B lesson format and worked examples on the 8 GiB GPU and 32 GiB RAM target. Most weights still run on the CPU. A detailed slide can take several minutes. Quantization can change the wording or accuracy of a response.

| Launch command | Teacher |
| --- | --- |
| `.\run.cmd` | Local 27B Q4 copy, falling back to the original Q8 if the copy is absent |
| `.\run.cmd --quality` | Original 27B Q8, with higher RAM use |
| `.\run.cmd --fast` | 4B drafting model |

Stop the server before changing local checkpoints and refresh the browser afterward. Each local model has a separate startup KV snapshot. The converted 27B model also reuses SSD snapshots when you switch between slides, chat and Draw.

To tune this computer, edit [machine.json](../machine.json) and run `.\run.cmd check`. See [Machine settings](#machine-settings) for the fields and when to restart.

## Model settings

1. Click the model name beside **Chat**, then **Model settings**. Pause any class in progress and let the current slide finish first.
2. Under **Instruction model**, choose Qwen, a [connected Codex plan](#connect-a-coding-plan) or an API provider. This model handles Chat, diagrams, chart planning and lesson text. Use the **Model ID** slider to choose a model. MiniMax defaults to `MiniMax-M3.1-Flash`.
3. Under **Image model**, choose **Use ChatGPT login** to use ImageGen through your signed-in Codex client. You can keep MiniMax or any other instruction model selected. **ImageGen · OpenAI API** uses an API key and lets you select an **Image model ID**. **Krea2 · Local** needs no login. **Automatic** keeps using the ImageGen API when a key is available and Krea2 otherwise.
4. Enter any missing API keys and click **Apply**. For example, use DeepSeek with its API key for instructions and the ChatGPT plan for illustrations. The two OpenAI API options share an OpenAI API key.

**Apply** saves the instruction and image choices for new tabs in this browser, including after a restart. Each open tab keeps its own selections. Switching back to a provider restores its last applied ID. The browser stores these preferences separately from [API keys](#save-api-keys-with-a-master-password). If a key expires or the server restarts, reconnect or unlock it to use the remembered model.

When you open settings, switch to a provider with a key, or unlock saved keys, Whitescroll requests the selected provider’s model list. This lookup sends no lesson content. The slider updates by model ID, so the order can change without switching your selection. If the lookup fails, you can still choose a preset or **Custom ID**. A saved ID missing from the list stays available as a custom ID. The provider checks generation access when you use the model.

A hosted instruction model receives prompts and relevant text, which can include slide content, recent questions and answers. ImageGen receives each requested scene. API charges may apply. Krea2, chart geometry, built-in graphics and speech playback stay local.

### Connect a coding plan

1. Open the model menu, **New class** or **Create an illustration**. Whitescroll checks the installed Codex CLI for a [ChatGPT sign-in](https://developers.openai.com/codex/auth/) and image access independently of the instruction model and API keys. The server reuses the result for up to a minute. To check again right away, use **Model settings → Image model → Check login**. On Windows, Whitescroll also looks for the Codex executable in the VS Code extension.
2. If signed out, click **Sign in with ChatGPT**, then **Continue to ChatGPT**. Complete sign-in on the official website in the same computer's browser. Keep Model settings open until the connection appears. Closing the dialog cancels a pending sign-in.
3. Select **Use for instructions**, **Use ChatGPT login** under **Image model**, or both. Click **Apply**. You can also choose **ImageGen · ChatGPT login** for a single picture or class. Each request uses a temporary read-only [Codex app-server](https://developers.openai.com/codex/app-server/) session. The CLI manages the login and chooses its built-in image tool. A failed plan request does not retry with an API key.

The manual **Find local logins** and **Check login** actions also report installed Kimi and Gemini clients and the [Claude Code login status](https://code.claude.com/docs/en/cli-reference) when available. Whitescroll uses API keys for these providers, DeepSeek and MiniMax. See [Anthropic's authentication guidance](https://code.claude.com/docs/en/legal-and-compliance). Use **Sign in on a provider website** for official account links, then enter the API key in Whitescroll. The app never imports browser cookies or reads CLI token files.

### API providers

| Provider | Server environment variable | API |
| --- | --- | --- |
| Kimi | `MOONSHOT_API_KEY` or `KIMI_API_KEY` | [Moonshot Chat Completions](https://platform.kimi.ai/docs/api/chat) |
| MiniMax | `MINIMAX_API_KEY` | [MiniMax Chat Completions](https://platform.minimax.io/docs/api-reference/text-openai-api) |
| DeepSeek | `DEEPSEEK_API_KEY` | [DeepSeek Chat Completions](https://api-docs.deepseek.com/) |
| Claude | `ANTHROPIC_API_KEY` or `CLAUDE_API_KEY` | [Anthropic Messages](https://platform.claude.com/docs/en/api/messages/create) |
| Codex | `OPENAI_API_KEY` or `CODEX_API_KEY` | [OpenAI Responses](https://developers.openai.com/api/docs/guides/streaming-responses) |
| Gemini | `GEMINI_API_KEY` or `GOOGLE_API_KEY` | [Gemini streamGenerateContent](https://ai.google.dev/api/generate-content) |

Kimi requires a Moonshot API key for `api.moonshot.ai`. The slider uses the [Kimi model list](https://platform.kimi.ai/docs/api/list-models) or [MiniMax model list](https://platform.minimax.io/docs/api-reference/models/openai/list-models) when the corresponding provider is selected. DeepSeek uses [JSON Output](https://api-docs.deepseek.com/guides/json_mode/) for lesson pages. For these three providers, Whitescroll uses the assigned layout, skips unrecognized icons and accepts a slide without a worked example if the diagram, summary, narrative and quiz pass validation. MiniMax can also return a single slide inside an array and use named label and fact fields for cards. Incomplete streams and replies containing several slides are rejected.

### Save API keys with a master password

1. On a fresh checkout, run `.\run.cmd dependencies` once before starting the server. This installs [the encryption dependency](../requirements.txt) inside `.venv/whitescroll/`. Local models, session keys and environment variables work without it.
2. In **Model settings**, enter one or both API keys, check **Remember entered keys** and click **Apply** after filling in the password fields. The first save creates a master password for this project. Choose a unique passphrase of at least 12 characters and keep it in a password manager. Whitescroll cannot recover a lost password.
3. After a restart, select any API provider and click **Unlock saved keys**. Enter your password, click **Unlock**, then choose the provider and click **Apply**. **Lock saved keys** locks all saved keys again. **Remove saved key** requires your password and removes just the selected provider. Removing the last key resets the file to its empty state.

Whitescroll creates `api-tokens.json` beside the active machine profile, including when you set `WHITESCROLL_CONFIG`. Git ignores the file. [The empty example](../api-tokens.example.json) contains no secrets. Enter keys through Model settings and keep them out of source files. For an older file with plaintext keys, run `.\run.cmd encrypt-tokens` in an interactive terminal before startup. It prompts for a new password and replaces the file with an encrypted copy. Whitescroll rejects plaintext keys during normal startup.

The server encrypts the provider map with [AES-256-GCM](https://cryptography.io/en/stable/hazmat/primitives/aead/#cryptography.hazmat.primitives.ciphers.aead.AESGCM) and derives the key from the password with [Argon2id](https://www.rfc-editor.org/rfc/rfc9106.html#section-7.4) using 64 MiB, three passes and four lanes. Each save generates a fresh 16-byte salt and 12-byte nonce. The password is independent of your Windows login. Anyone with the file and password can unlock it. Once unlocked, the server keeps the provider keys in memory and all clients of this single-user server can use them, including MCP. Locking affects future requests.

Uncheck **Remember entered keys** for session keys. Session keys override environment variables, which override saved keys. **Forget session key** or a restart clears the session override. Saving a replacement also clears that provider's session override.

For a terminal or MCP workflow, run `.\run.cmd --unlock` to enter the password at startup. Use `.\run.cmd check --unlock` to verify decryption in a separate process. A plain `.\run.cmd check` reports the file's startup state in `token_state` and available sources in `key_sources`. It leaves encrypted keys locked. Checks never print keys or contact a provider. The first generation request checks provider access.

**Codex usage** shows the percentage used and local reset time for each available window when the CLI is signed in with ChatGPT. Windows the account omits show **Not reported**. The panel refreshes about once a minute while open. **Codex · OpenAI** uses the Responses API with your key. **Codex · ChatGPT plan** uses the local Codex login.

**API requests** shows the selected provider's rolling five-hour and seven-day counts when a key is configured. Counts include requests accepted by the provider from this Whitescroll server across all models for that key. Cache hits are excluded. These counters live in memory and reset on restart or key change. They measure activity in Whitescroll separately from subscription limits.

To start without loading Qwen, run `.\run.cmd --no-model` and choose an API in the tab. For the default used by MCP and browsers without a saved choice, set `model_api.provider` in [machine.json](../machine.json) or set `$env:WHITESCROLL_PROVIDER = 'gemini'` before starting the server. Run `.\run.cmd check` to verify configuration without sending a request. Set `krea2.enabled` to `false` on machines without local image generation. An API startup skips llama.cpp and SSD snapshots. Switching an already running Qwen session to an API leaves Qwen loaded for a quick switch back.

## Take a class

1. Scroll down through the built-in **Photosynthesis** class. In **Narrative**, follow one carbon atom from the air into an oak tree. Switch to **Summary** to skim the key idea. Each slide has an editable diagram and a **Quick check** with a hidden answer. Use the arrows or click the section count to jump. Scrolling preserves the position of drawings and zoom in each section.
2. Choose **New class**, enter a topic such as **Understanding fractions**, and select a level. When you click **Create class**, a local check can ask you to narrow a broad topic like **Math**. Pick a suggestion, edit the topic, or choose **Use original** to keep your wording. The teacher chooses **3–12 slides** for your topic and level while writing the first slide. The progress indicator shows the chosen length. Each slide adds its heading to the outline as it finishes. **Pause** lets the current slide finish. **Resume** keeps the chosen length and continues from the next slide. Older classes retain their ten-slide sequence.
3. Ask **Why does this happen?**, then **Can you give a different example?** The tutor writes each question and answer in handwriting below the drawing on the same slide. For a worked example or a longer explanation, the tutor can widen that slide's board automatically. Scroll down to find the lesson notes and quick check below a wide board. The board stays wide while it contains an exchange that needs the space.
4. Open **Library** to see past classes. Search by topic or the last section you viewed, then select a class to return to its saved board, reading position and chat. If you reload during generation, select **Resume**. Earlier standalone whiteboards are retained as **My whiteboard**.
5. Check the generated content. The tutor can make factual mistakes. It uses lesson text, selected forces and supported algebra selections. It cannot interpret freehand strokes.

For a worked physics lesson, open **Library → Resources → Friction on a ramp**, or type **friction** in **New class** and choose **Try the 30° friction calculator**. Change the mass, gravity, kinetic friction coefficient or sliding direction, then choose **Create lesson**. The three editable slides cover the force diagram, acceleration and a review. They use local equations and vectors generated by Lean. The calculator accepts positive mass and gravity and a nonnegative coefficient, each below 1000 with up to 18 decimal places.

On the first slide, choose **Switch to uphill**. In a model-enabled lesson, you can also request a direction change in Chat. Draw an arrow along the ramp or select **Uphill**, **Downhill** or **No friction**, then choose **Check prediction**. If your arrow points the wrong way, a purple dashed arrow shows your guess beside the red correction. Choose **Continue** to update the lesson, or **Cancel** to leave it unchanged.

With the default 2 kg block, g = 9.8 m/s² and μₖ = 0.20, friction stays at 3.39 N and reverses from uphill to downhill. Acceleration remains downhill and increases from 3.20 to 6.60 m/s². At μₖ = 0 there is no friction arrow.

**Continue** rebuilds the three diagrams, calculations, narratives and quizzes in the same class. It keeps your handwriting, sticky notes, summaries and added sections, and clears tutor replies for the previous motion. **Resume** starts from the new opening sentence. A single **Undo** restores the previous lesson and replies. To keep two separate copies, create a new lesson instead.

On the first slide, choose **Listen** to watch the blue weight arrow grow, the green **Normal** label get circled and the red friction arrow appear as the teacher explains each force. The pen follows the audio playback clock. Weight and support share one audio clip. The player looks for a pause between the two sentences and falls back to 40% of the clip when it cannot find one. **Replay** uses the same sequence at a silent reading pace. Pausing clears the temporary marks and restores the diagram. The circle stays out of undo history and exports.

On the first slide, select the red **Friction** arrow or its label and choose **Why this direction?** Then select the green **Normal** arrow and ask the same question. Friction opposes sliding. The normal force points perpendicular to the ramp, away from the surface. Try **Weight** for the third direction. You can also focus a label with Tab and press Enter or Space. These direction questions work locally in English and Chinese, even with `--no-model`.

In the full app, select **Friction** and ask *Draw the selected friction arrow* or *画出选中的摩擦力箭头*. The board redraws the block and friction arrow using the lesson’s measurements. The arrow points uphill when the block slides downhill and reverses when the block slides uphill. This sketch works in both ramp lessons and carries the **Tutor · Local rule** label.

For other questions, the selected tutor receives the force name, arrow geometry and related card along with the usual lesson context. The saved reply names the force you asked about. Switching targets or leaving the slide cancels an unfinished targeted answer. Choose **Resume** to return to an interrupted explanation.

**New class** also uses measured vectors automatically for a sliding block on a 30° ramp. Try **Friction on a 2 kg wooden block sliding down a 30° ramp with μₖ = 0.20 and g = 9.8 m/s²**. The opening and first force calculation use the same scale and direction rules with the local model or MiniMax. These diagrams replace generated pictures on those slides. When omitted, the worked example assumes the values above. Other slopes, applied forces and static friction need a separate solution.

In **Chat**, try **Draw an arrow of length 87.5 at 30 degrees** or **Draw two arrows from (300, 200). Blue has length 125.5 and points up. Red has length 72.25 and points left.** Angles run counterclockwise from right. Lengths use board units before zoom. The server calculates the endpoints and checks that each measured vector fits.

To remove a past class, open **Library**, click the trash icon beside the class and confirm **Remove class**. This permanently deletes its saved board and chat from this browser and stops any remaining slides for that class. Shared images and templates stay in **Resources**.

In **Chat**, choose **Draw this** or ask for a specific sketch, such as **Draw water moving from soil to roots to a leaf**. The tutor can also choose to draw when a picture helps. The slide widens automatically. Below the handwritten explanation, the tutor draws shapes and illustrations in the requested order, connects them with arrows, then adds labels in the same order as the subjects. You can edit each part with the usual board tools.

In ordinary board Chat the selected model interprets the question, including requests for measured sketches. A hosted model receives the question and class context. Try **Plot one cycle of a sine wave in four seconds**. With the sine operation selected, Whitescroll computes the curve locally at 0.25 Hz. You can move the curve as a single stroke. Simple sine and cosine examples share the same time scale. Whitescroll also calculates **Plot y = x²** locally, using x from −2 to 2 by default. Other equations and custom wave parameters go to the selected tutor.

For [rotary position embeddings](https://arxiv.org/abs/2104.09864), try **query rotation key**. The board shows the original and rotated query and key vectors for one coordinate pair. This example uses 30° per position. Older sketches retain their stored strokes. Empty frames remain empty when displayed or exported.

The tutor writes each step on the board as the answer arrives. Once complete, the question and answer form one text object. Drag it or double-click to edit it. A single **Undo** removes the new reply and its sketch together. **Chat** keeps the original conversation even if you change the board. Cancelling a reply removes the unfinished writing and drawing. The tutor sees the class topic, level, outline, current section text and up to four recent exchanges within a context budget.

Local drawings work even while a lesson is generating or Qwen is off. Try **Plot y = x²**, **画正弦波** or **Draw an arrow of length 87.5 at 30 degrees** in Chat. For other questions, a local lesson can yield the model to Chat. After the reply finishes or you cancel it, Whitescroll retries just the interrupted section. Finished sections and your notes stay in place. Chat waits for hosted generation, an active narrative request or a section that has already started an illustration.

**Replay** starts the slide from the beginning without audio. Each sentence reveals its card, connecting arrows and drawing strokes. The worked example and quick check follow the story. Use the numbered **Card** buttons to replay a single step, or right-click a diagram card and choose **Replay card**. A saved lesson from an earlier version uses label mentions and sentence order to match cards to the story.

**Listen** reads the same sequence aloud with [Kokoro](https://k2-fsa.github.io/sherpa/onnx/tts/all/Chinese-English/kokoro-multi-lang-v1_0.html). On a fresh checkout, stop the server and run `.\run.cmd kokoro` once. This installs the CPU runtime and verifies a 350 MB model download before placing it under `caches/models/`. Run `.\run.cmd check` and look for `"kokoro": true`, then start Whitescroll. The first sentence can take a few seconds while the model loads. English and Mandarin narration work offline, including with `--no-model`.

Select **Summary** before listening to hear just the summary. During narration, **Replay** and the numbered buttons restart with the voice on. Right-click a handwritten reply or its sketch and choose **Replay answer** to see that answer again. Replays reuse the saved board without calling the tutor.

Choose **Pause**, open **Chat** or ask a question during playback. Ask as many follow-ups as you like, then choose **Resume** beside the prompt to restart the interrupted sentence, with or without audio as before. Editing an earlier step or its card text moves the starting point back to that step. If you change sections, return to the original section to resume. **Stop** clears your place. Whitescroll keeps one playback position in memory until you start another lesson playback, switch classes or reload.

For a saved slide that predates narratives, select **Add narrative**. The tutor writes the passage from the existing lesson and card text. The original notes remain under **Summary**. This one-time request leaves your drawings and chat history alone. If you stop it, the previous notes stay visible. The bundled examples receive their narratives automatically.

For new classes, the tutor writes the narrative alongside each diagram in a single request. The opening scene and previous takeaway help connect the slides. API models and the local 27B teacher also add a worked example to each new section.

For a new lesson, the first preview shows the sentences, numbered points and drawing as they arrive. Answers stay hidden until you reveal them on the completed slide. **Keep working** hides the first preview while you edit the previous board. Use **Show** to return to the progress dialog or **Open** when the first section is ready.

The friction calculator and cached lessons open on the board without waiting for a preview animation. When the first slide has saved steps, it plays silently on opening unless you prefer reduced motion. Use **Stop** to see the complete board or **Replay** to watch again.

Later slides build in the background. Click the progress label to open or close the live preview. Scroll back inside the preview to read at your own pace.

Turn on **New class → SVG only** to have the teaching model design a vector illustration in the same request as each lesson. Whitescroll draws the shapes, labels, arrows and library symbols in your browser. This mode skips ImageGen and Krea2 entirely. If the model omits a usable drawing, Whitescroll arranges its labels and symbols locally. The review keeps its answers hidden. The browser remembers this choice for new classes and each saved class keeps its original mode.

With **SVG only** off, **Illustrate slides** defaults to **Key slides**. New classes and individual pictures start with the image model from **Model settings**. You can override the engine for one class or picture. A class remembers its image engine and model ID when resumed. Older classes without an engine keep Krea2. Select **Spotlight slides** for the opening and any prediction slide, **Every slide** for the entire class, or uncheck **Illustrate slides** to skip pictures. Each uncached ImageGen request may incur API charges.

For MiniMax classes, including M4 and Flash, each slide opens and saves as soon as its text and diagram pass validation. The next slide can start while illustrations render in the background. A local graphic occupies each picture's space until the image arrives. While this tab remains open, a picture can finish in the background. Reloading the tab leaves unfinished pictures paused. Reopening a class or resuming its remaining slides never submits an older image request. The local diagram stays visible. Check **Library → Resources** for completed pictures.

Other tutors can start the image as soon as they finish the scene description. The browser waits for both text and image before adding the slide and starting the next one. All tutors use a single text request for each slide's diagram, teaching notes and questions. Chat can run while only an image is pending. See the [OpenMAIC checklist review](../RESEARCH.md#what-the-openmaic-content-checklists-cover).

If generation fails during the first slide preview, choose **Retry slide** to keep the topic and settings or **Edit setup** to change them. The preview is saved only after validation. If a later slide fails, **Resume** retries it and keeps the completed pages.

The top left shows the class and active section. Long names wrap in the lesson and chat panels. Double-click a diagram heading or use **Rename section** to update the drawing, outline and chat focus together. When an older class has placeholders such as `title1`, the browser uses saved card labels or lesson text to recover headings. A section without usable text gets a topic and teaching role. Existing drawings stay in place.

Use **View illustration** in the teaching notes to inspect the picture at full size. Verify details such as anatomy and physical relationships before sharing a lesson.

## Find a resource

Open **Library → Resources** to browse previews, search by name or keyword in English or Chinese, or filter by subject. Select a template to add a diagram or an illustration to place it on the current drawing. You can also open the **How volcanoes build islands** sample here. Once you switch away from it, it appears in your past classes.

Use **Library → Resources → + Illustration** or **Draw → Auto layout → Illustration** to describe a scene up to 600 characters. Try “Illustrate a sea turtle swimming above a coral reef” in Chat or Draw. Review the scene and image model, then choose **Generate**. The picture goes into **Generated images** and onto the original section if it is still active and free to edit. Reusing a completed scene with the same engine, model and settings uses the cached PNG. SVG and PNG exports embed the image.

Send `{"scene":"Sea turtle above a coral reef","engine":"imagegen"}` to `POST /api/illustrate`. Use `"engine":"krea2"` to require local rendering. Omitting `engine` selects ImageGen when the server has a Codex API key and Krea2 otherwise. The server never switches engines after a failure. Poll `GET /api/illustrations/<id>` until `state` is `ready` or `failed`. Read the completed PNG at `GET /api/illustrations/<id>.png`. `GET /api/status` reports `imagegen` for key availability and `krea` for local installation.

The catalog has 50 reusable vector illustrations across seven subject groups. The tutor can choose these even with Krea2 off. Draw Auto accepts explicit subject and card icon IDs from the model. If it omits a subject illustration, a spotlight uses a magnifying glass.

The eight layouts are **Flowchart**, **Mind map**, **Cycle**, **Comparison**, **Spotlight**, **Reference table**, **Timeline** and **Flashcards**. In Select mode, click a flashcard or focus it and press Enter or Space to reveal its answer. Export includes all answers. Generated classes use seven of the layouts. Choose **Cycle** in Draw mode for a repeating process.

### Following an illustration

During replay Whitescroll frames the main illustration when the whole board would make labels small. Use **Fit to content** to switch between the full board and following the illustration. Manual zoom pauses automatic fitting. Replay uses the same object coordinates, so annotations remain attached.

Guided slides support two to six spoken steps. A continuation can share a card with an earlier sentence. A step can hold new marks until the end of its sentence. A ready illustration with an explicit cue appears on the sentence that first needs it. An illustration flagged as an answer stays hidden during replay. Open **Show answer** after playback to see it. Older illustrations without cue information keep their previous timing.

Versioned SVG slides can reuse a quadratic, flow network, simple circuit or annotated sentence. The server checks the preceding page version and derives a new drawing in the same response as the text. Shared class files retain the rendered marks, ownership and playback schedule. They also retain [supported measurement inputs](#share-an-editable-class). The extra sentence analysis stays local. The browser waits for whole-page validation before automatic teaching. Browser performance marks under `whitescroll.lesson.*` record submission, validation, board display, first audio readiness and audio scheduling.

## Charts and directed graphs

When a graph would shrink labels below 14 CSS pixels, the board can open in a detail view. Use the arrows above the diagram to move through overlapping regions. The outline in the miniature shows the current region. Select the miniature or press **F** for the full board. Press **F** again to read the details. On a narrow screen, a lesson can open focused on its main vector drawing. Use the same shortcut to see the other cards. Changing views leaves the saved positions alone.

For a DC schematic, the editable graph stores component roles in `circuit.components`. Use `lamp`, `resistor`, `switch`, `junction` or `wire` between the `positive` and `negative` terminals. Each route in `paths` runs between those two terminals. Keep the directed `edges` consistent with the routes. To open a switch, put its ID in `blocked`. To close the last open switch, remove the `blocked` field and preview the graph. The circuit keeps all its wires. Current arrows mark only complete conducting paths. Enter known ratings as `circuit.volts` and `circuit.ohms`. The renderer does not estimate lamp brightness.

Hosted Draw Auto and ordinary board Chat can declare the common leads and each branch separately. A second model request reads the devices, their order and the switch states from the original request using a list of references and names. It receives no proposed wiring. The shared checker compares the two readings before displaying the schematic. A disagreement stops generation. Specify the order from positive to negative and the position and state of each switch. Direct typed MCP rendering and saved diagrams use the local checks without requesting a model review. See the [two input formats](../README.md#reuse-from-an-mcp-client).

Open **Library → Resources → + Graph** or **Draw → Auto layout → Chart or graph**. Choose **Bars**, **Line** or **Network** to try example data. Change the instruction or JSON, select **Preview**, then **Add to board**. Drag individual elements, double-click labels or export the section as SVG or PNG. Links follow their nodes.

Watch the chart build as each point, bar or connection arrives. For pasted data, the preview sets the scale first, then plots the values in order. In chat, try “Plot a sine wave” to see the axes and labels appear before the curve is traced. Lesson slides and Draw previews also connect diagram cards as the tutor writes them. Cancelling discards the unfinished drawing.

In **Chat** or **Draw → Auto layout**, explicit requests such as “Draw a green bar chart for Apples 8, Pears 3, Plums 6” open an editable preview. Bar charts, line graphs and scatter plots use text instructions and locally computed positions. Use **Chart or graph** in the illustration editor to switch manually. For exact source values, paste the data directly.

- **With graph data alone**, Whitescroll renders locally, including with `--no-model`. Set `color` and `type`, `showValues` or `layout` directly in the graph JSON to style it offline.
- **With both data and an instruction**, the selected text model receives only the instruction. This may incur API charges. The renderer accepts supported presentation fields from the model and keeps the original points, labels, directions and checks. Clear the instruction for local rendering.
- **With only an instruction**, the selected text model plans the graph. An API provider receives the instruction and may charge for the request. Try “Draw a bar chart of apples 8, pears 3 and plums 6.” Check the generated numbers and connections in **Graph JSON**. Subsequent previews with that data use the local renderer.
- **To revise the source**, open the section title menu and choose **Edit graph data**. Updating rebuilds the graphic from the JSON and resets manual changes to its parts. Other annotations stay on the board. Undo restores the previous version.

Send JSON to `POST /api/graphic` on the local board server or use [MCP](#reuse-from-an-mcp-client) with the same arguments. Supply `graph`, `instruction` (1–600 characters), or both. For example, this request draws a line using the actual time intervals.

```json
{
  "graph": {
    "title": "Distance from home",
    "xLabel": "Time (min)",
    "yLabel": "Distance (m)",
    "points": [[0, 0], [2, 120], [5, 450], [8, 450], [10, 630]],
    "type": "line",
    "color": "green",
    "showValues": true
  }
}
```

A directed graph can branch, join or form a cycle.

### Independent relation checks

For generated Draw and Chat diagrams the model reads the request separately from the draft. When the diagram and reading differ on decision labels, text references, passage boundaries or coordinate guides, a second reading can confirm a limited correction. Each check preserves its original context, such as directed endpoints, the full source text or named coordinates. The app rejects conflicting readings and reruns the renderer after a change. Typed MCP operations and saved diagrams still validate the data you supplied directly.

For hosted **Draw → Auto** and board **Chat**, Whitescroll can ask the same model for an independent list of requested relationships. This separate request receives the original prompt or question and a format description. For directed graphs it also receives an unordered vocabulary of node IDs, labels and event names. For flow diagrams it receives the available IDs. The reader has no rendering or board commands and receives no proposed edges, routes, blocked list, chat history or saved board data. It runs after local validation and any field repair, before a diagram can appear on the board or enter the Draw cache.

The check covers directed links with or without labels, state transitions, physical flow restrictions, valve order and text annotations. The app resolves references locally and compares endpoints with the predicates in `src/lean/Intent.lean`. A valve can appear directly in a route or have a specified position next to a device on that route. An unnamed valve needs a unique position. If the order is unclear, specify which device comes first along the flow.

For a free sketch, a separate review receives the original request and the final numbered shapes, captions and connectors. It checks coverage, placement, labels and connections. Whitescroll checks explicit positions using mark centers, containment using shape boundaries, and arrows using declared endpoints or the drawn tail and head. It checks literal captions against the original wording, including repeated spaces. For objects hanging from a beam, the reader receives the request and an unordered vocabulary of labels. The app compares positions, hanging order and pivot separately.

For ordinary annotations the reader first separates the marking instruction from the complete original passages. It reads these directly from the request, including final punctuation. The next check receives original lines with character IDs independent of the planner's layout, plus a vocabulary of role labels. It selects the first and last character IDs of each range on one line. The app takes the visible text directly from that line and counts spaces and punctuation when assigning IDs. A supplied ID that points to a different occurrence fails validation. Inserted words are handled separately with explicit neighbors.

The app checks the proposed arrows against the independently selected occurrences. A directed arrow must satisfy every direction constraint. Brackets stay on one line and may nest. Each attributed quotation needs one incoming arrow from its own speaker outside that quotation. Up to three consecutive punctuation marks on one edge can be aligned locally when the role and word positions agree. For other disputed boundaries, the model receives just the alternatives for those roles. A choice that contradicts the first independent reading requires another independent check. Only a matching speaker and opening can identify the same quotation arrow. The original strings, including internal spaces, stay intact when the display is split into smaller cells.

For a single copied word and one arrow, the planner can give the original sentence, word, gap prefix and arrow endpoints in `args.copy`. The app builds the fragments and insertion neighbors locally. If the supplied word occurs more than once, the planner must also identify the original occurrence by its exact prefix. The app rejects a prefix that points elsewhere. The resulting passage goes through the same validation as named fragments.

For a single copied word, the independent reader receives the original request and any role names. It returns the original sentence and delimiters, the missing word, the requested arrow direction and each label with its printed or inserted occurrence. The reader gives the exact text preceding both the gap and the original printed word. The app checks both prefixes against the sentence and its fragment boundaries. This distinguishes repeated words. If exactly one position is disputed, the app asks for its prefix in isolation. The response must confirm the proposed position. The app keeps the word, sentence and other position fixed. A disagreement about both positions stops the drawing. A draft that repeats one sentence with and without the insertion can share a single line when both copies have the same original fragments and the independent reader confirms a single version.

For a shared set of objects illustrating quantified sentences, a separate reading identifies each original sentence, its quantifier, predicate, requested truth value and the set size. The renderer computes a single example satisfying every claim. A separate bracket check verifies the marked scope. When there are multiple brackets the app also checks their exact text and counts per sentence without giving the reader the proposed labels or part IDs. The app can remove a surplus bracket or arrow only if a second reading independently confirms the remaining marks and they pass validation.

For each independent reading DeepSeek must submit exactly one call to the selected MCP validator using [strict tool mode](https://api-docs.deepseek.com/guides/tool_calls/#strict-mode-beta). An incomplete call or accompanying prose stops verification. Other providers return JSON arguments. Both paths use the same local validator, which checks field names, types, limits and allowed values. An unclear reading cannot authorize a repair. Verification metadata distinguishes strict tool calls from JSON responses. The [client examples](../README.md#reuse-from-an-mcp-client) include the schemas for text, relationships, measured operands and individual disputed components.

On a hosted draft the app can request evidence for a disputed speed magnitude, part and total, or interval boundaries. The original excerpt must be present in the request. A correction must preserve numeric magnitudes and unrelated fields, and the full renderer validates the result. A client issuing a typed geometry command directly receives an error for conflicting operands.

When a generated fragment list repeats the same invalid answer, the app can request the original sentence boundaries as character IDs. It fills gaps directly from the original only when the retained fragments have a unique placement. If a repeated bracket literal mistakenly includes display brackets, the verifier must confirm the exact original endpoints. Conflicting words and ambiguous occurrences still fail.

In generated networks a display name may identify an existing node only when the match is exact and unique. The independent verifier checks every directed pair, including multiplicity. An unlabeled association cannot stand in for an ordered walk, a legend or a state transition.

When the readings disagree, the app can send the original request and one disputed relation to the same model for confirmation.

- A transition can be removed only if the model confirms it is unstated and all states and self-loops remain.
- For a disputed range, the app can ask for one role in isolation. A shorter range must occur uniquely within the same boundary parts. For a shared example without arrows, the app can also correct one endpoint if the exact text occurs once on the same line and the other endpoint stays fixed. Changing the declared text to a shorter scope requires independent confirmation. The app checks all marks again after splitting the fragments and preserves every source character.
- If the reader missed one connection, the app can ask for just the links. All previous connections must still agree. A single reversed text arrow can change direction only if a second independent reading confirms the same endpoints and direction. For copied words the app checks both original neighbors and the printed occurrence separately. To settle a disagreement about direction, it requires a verbatim excerpt from the request and distinct head and tail assignments for the two verified occurrences.
- A source correction may add or remove one final punctuation mark. For a unique, independently delimited passage, one punctuation run of up to three characters may also change within the line or at its end. All surrounding characters, including spaces, must match. Extra instructions around a quoted passage can be removed only when the excerpt is unambiguous and the referenced text stays intact. The corrected passage must still pass the span and pointer checks. An invented sentence needs independent confirmation that the user requested an example.
- For a missing quotation arrow, the speaker and quotation must resolve to unique existing parts. If a speaker’s part includes extra text, the app can isolate a unique name within that part while preserving the original sentence and pointer IDs. Both repairs require separate confirmation.
- A shut valve can leave a filter idle. Only the valve is blocked in that case. If a named device is missing from its path or an empty route conflicts with the branch count, the app can ask for the routes alone. If all paths and placements agree but the independent reading omitted all closures, the app can ask which devices are shut. It withholds the proposed paths and blocked list. The completion event reports the extra check as `verification.rechecked` with the value `branches` or `blocked`.

The app compares the corrected relations again and runs the renderer's validation before publishing. The `repaired` list records changed proposal fields. An unresolved disagreement or invalid response stops the proposal. A model can repeat its own mistake, so review the result and layout.

The HTTP completion event reports `verification.kind`, `relations` and `ms` under `stats.verification` for Draw or `verification` for Chat. A missing or malformed annotation reading stops the proposal. Local inference, explicit renderer arguments, pasted graph data, selected-object questions and lesson playback do not make this extra request.

In **Draw → Auto** and ordinary board **Chat**, the model chooses a structured operation. Whitescroll checks the arguments locally before adding marks. If the operation is known, one follow-up can supply missing fields such as a pointer endpoint or a link label. The reply must contain exactly the requested fields. Whitescroll merges them into a copy and runs the same tool validation again. If the first response has no recognizable operation, the planner can ask once for that operation. Transport failures stop the request. Explicit card layouts retain their existing planner.

Versioned guided lessons check the previous study, steps, cards and quiz before presenting the steps. Measured studies generate readings, narration and cards from checked inputs. A comparison with more than two complete cards can ask for two step indices and keep all the spoken steps. A follow-up can include the original request and relevant draft content for context. Only the listed fields can change. The model can still misunderstand a request or omit a requirement when it first describes the task.

The app assigns each missing value a numbered key and keeps the mapping to the draft locally. It rejects extra keys, duplicates and missing values. On a successful repair, `repaired` lists the field paths in the final event for Chat and guided lessons, or in `stats` for Draw. For example, `args.links.1.2` identifies the label on the second link. Direct MCP tool calls use the same validators and return errors directly to the caller.

Each fresh proposal goes through an offline MCP tool. DeepSeek uses a required native function call with thinking disabled. The adapter rejects plain text, mixed answers and multiple calls. Other model adapters supply a structured operation that selects the same handler. The planner cannot use tools to change the active board, call another model or start an image job. Look for `tool`, `operation` and `transport` in the final HTTP event under `stats` for Draw or at the top level for Chat. A Draw cache hit reports `source: memory` and makes no new call.

The model still chooses the tool, operands and descriptive text. Review the selected inputs and labels for fidelity to the question.

A freehand or calculated Draw result creates an editable section. Its 900 × 400 drawing uses the same lines, arrows, text, icons and links as a Chat sketch. Each local `id` names one subject. A label references its `owner` and a link references `from` and `to`. These references are distinct from the editable object's browser ID. Chat sketches stay private.

For a quadratic, the server computes points, secant slopes and the tangent from the supplied coefficients. Coincident points never define a secant. Other operations cover number lines, piecewise constant functions, series intersections, projections, displacements, fractions, rectangular insets, message sequences and [text annotations](#text-annotations). The circuit adapter covers one ideal DC source, common leads and a single group of independent branches with positive resistances. It calculates current only when the required values are known. Check that the model chose the correct inputs, direction, endpoints and labels. The validator cannot prove the original request was interpreted correctly.

When placing a sketch, the browser keeps nearby labels aligned with a ticked axis. A label may move away from the axis to clear a tick. Point labels stay near their original markers. Only explicit `owner` references create lasting attachments. For a perpendicular projection, use the fixed coordinate of the line as `axis`. A horizontal line has `axis` set to `y` and a vertical line has it set to `x`.

In **Draw → Auto**, ask for a flowchart with a retry, a split and merge, or a directed graph. Check the generated data in the graph editor before adding it. Choosing a card layout explicitly keeps the card planner. Ordinary **Chat** sketches remain private. A graph proposed in Chat becomes a board section only when you choose **Add to board**.

```json
{
  "graph": {
    "title": "Stream channels",
    "nodes": [{"id":"a","label":"Spring"}, {"id":"b","label":"East"}, {"id":"c","label":"West"}],
    "edges": [{"source":"a","target":"b"}, {"source":"a","target":"c"}]
  },
  "instruction": "Vertical diagram"
}
```

| Input | Options |
| --- | --- |
| Charts | Use 1–96 `[x,y]` pairs in drawing order. Use finite numbers within ±10¹². For categories, use distinct strings for all x values. Limit categories and bars to 12. Numeric x defaults to a line for two or more points. A single numeric point defaults to scatter. Categories default to bars. |
| Chart settings | Optional `type` accepts `bar`, `line` or `scatter`. Bars space categories equally. Lines need two points and scatter needs numeric x. Optional `xLabel`, `yLabel` and boolean `showValues` control labels. An instruction can change the type or say “show values” or “hide values”. |
| Diagrams | Supply 1–12 nodes with unique string IDs and up to 24 directed edges. Each ordered pair of existing IDs may appear once. The optional `layout` field or the model selects `horizontal` (default), `vertical` or `circular`. Cycles always use the circular layout. |
| Self-loops | When an event leaves a state unchanged, use the same ID in `source` and `target` and give the event a nonblank `label`. The curved arrow stays attached when you move the node. Self-loops are unavailable in blocked flow diagrams and physical routes. |
| Edge labels | Add a short `label` of up to 24 characters to an edge for a condition or leg number. It follows the link when a node moves. |
| Required paths | Optional `paths` lists up to 24 walks of 2–25 node IDs each. Every consecutive pair must be a direct edge in that order. IDs can repeat to express a return visit. Other edges are allowed. |
| Graph checks | Optional `checks` lists distinct structural requirements. See the examples below. |
| Both | Optional `title` and `color`. Supported color words are blue, green, orange, red and purple. Recognized instruction keywords override the corresponding settings. |

For example, add `"checks":["split"],"paths":[["a","b"],["a","c"]]` inside the stream graph above. Remove either edge to test rejection. For a labeled loop, see the [retry example](../README.md#reuse-from-an-mcp-client).

| Check | Required structure |
| --- | --- |
| `split` / `merge` | One node has two distinct successors or two distinct predecessors, respectively. |
| `parallel` | Two branches from one node reach the same distinct destination. Neither branch may use the original split or the opposite first successor as an intermediate stop. |
| `return` | At least one node can return to itself along one or more directed edges. A labeled self-loop qualifies. |
| `choice` | Two edges leave the same node for different destinations with distinct nonempty labels, ignoring case. |
| `retry` | At one labeled choice, one successor can reach the decision again and the other cannot. |
| `ordered` | Each edge has one unique leg number. Numbers start at 1 and have no gaps. Each leg starts where the previous leg ended. |
| `blockage` | Supply `blocked` with at least one existing node ID in a directed acyclic network with one inlet and one outlet. |

For a closed route, keep every connection in `edges` and list the unavailable nodes in `blocked`. The renderer marks each with ×. It draws arrows only along complete inlet-to-outlet paths avoiding every blocked node. Other connections appear dashed with `arrow: false` in the link marks. This is a reachability calculation. It does not estimate flow rates or solve an electric circuit.

```json
{"graph":{"nodes":[{"id":"i","label":"Intake"},{"id":"a","label":"Gate A"},{"id":"b","label":"Gate B"},{"id":"o","label":"Outlet"}],"edges":[{"source":"i","target":"a"},{"source":"i","target":"b"},{"source":"a","target":"o"},{"source":"b","target":"o"}],"blocked":["a"],"checks":["parallel","blockage"]}}
```

The model supplies the operation and its arguments together. For a single-inlet, single-outlet network it can supply complete routes. The server derives the union of the directed edges, checking that the routes cover every declared node and share both ends. Saved data contains these edges so the editor can check later changes against the paths. For physical routes the model declares blocked IDs. The server derives path and blockage checks. General networks can request additional structural checks. The editor omits empty lists from the saved JSON. The renderer validates the declared relationships and computes flow locally. The checks cannot detect a mistaken interpretation of the prompt, such as naming the wrong branch. Verify the highlighted components and arrow directions in the preview. Use `paths` to pin specific connections.

The default response is a single JSON object. Reuse `graph` for edits, save `svg` as a standalone image, or use `marks` for individual shapes. Positions are in board units with y increasing downward. Text, nodes, bars and dots use centers. Lines use flat coordinate pairs. Links reference zero-based node indices `a` and `b`, with intermediate coordinates in `via`. Whitescroll accepts data only and builds the SVG itself. See [the comparison of local rendering options](../RESEARCH.md#how-local-models-can-generate-graphics).

For HTTP previews, send `Accept: application/x-ndjson`. Each `preview` event contains a replacement `svg` and a short `status`. Use only the `done` event’s `result` for edits or storage. Discard the preview if an `error` event arrives or the stream is interrupted.

## Draw and edit

- **Edit** sends the instruction and the current section's object descriptions, IDs, text, selection and geometry to the selected instruction model. A cloud model receives that data. Review the proposed section and tool arguments before choosing **Apply edit**. Try selecting a card, then asking “Move the selected card 60 units to the right.” One request proposes one tool call. Cancel leaves the page unchanged.
- Right-click an object to **Lock position** or **Unlock object**. Right-click a selection and choose **Repair selection** to try moving just those objects clear of surrounding rectangles without a model. A lock prevents automated edits and dragging. Use **Undo** to revert a whole edit.
- **Draw** creates a separate diagram using an automatic or chosen layout. For example, try **Explain how rain forms in three steps**. Enable **Use current page text** for a diagram based on the current section. Chat uses section context automatically.
- With **Select** (V), drag from empty space to select objects whose bounds touch the box. **Shift-click** an object to add or remove it, or **Shift-drag** from empty space to add more. Click empty space to clear the selection.
- Drag any selected object to move the whole selection. Right-click a selected object to duplicate or delete the selection. **Undo** reverses the whole edit in one step. Double-click text to edit it.
- In **Chat**, try “Draw three icons for roots, a plant and a leaf. Connect them with arrows and label each one.” When the tutor supplies icon references, dragging an icon moves its labels and redraws its connections. Drag a label on its own to change its offset. Click a connection to replay the answer or remove the connection. Deleting an icon leaves its labels as editable text. Older coordinate sketches and free arrows keep their original behavior.
- Clearing or deleting a section or changing its title or lesson content cancels a pending Chat reply there. Adding ink, moving cards or navigating to another section lets the reply finish on its original page.
- Open the section title and choose **Arrange diagram** to change the layout or select the current one to reset positions. The menu shows compatible layouts for the current card count and artwork. Ink, notes and loose copies stay where you put them. Saved diagrams retain their positions until you explicitly rearrange them.
- Choose **Inspect layers** from the section title menu to check the visible board. Magenta marks show where painted pixels overlap. The inspector counts pixels at half opacity or more, adjusted for translucent highlighters. Touching arrowheads and crossing lines can be intentional. The illustration background stays out of the overlap counts.
- Choose an overlapping pair to see both objects, or **Solo** to see one. Visibility and **Reverse order** affect only the preview. Use **Select** to reach a covered object on the board. Selecting part of a grouped illustration selects the whole illustration. Reopen the inspector after moving objects, scrolling or zooming to measure the new view.
- On localhost or HTTPS, the inspector shows the first eight characters of each local SHA-256 hash. Hover for the full value. **Object** includes the visible SVG, position, size and text. **Text** uses the exact source string for a text object, including spaces, or the visible SVG text for other objects. A move changes the object hash while zoom leaves both unchanged. The hashes stay in the browser.
- In a fully revealed guided lesson, select a measured point, resistor or worksheet input in the original illustration. Choose **Try value**, enter a number in the displayed unit and choose **Compare**. **Listen** reads the recalculated steps as the diagram changes. Closing the comparison preserves the original lesson, its history and the saved board.
- If the tutor asks you to describe a selected object, send just the missing description. The tutor keeps your original question and uses the description to identify the object.
- Double-click a card to change its label, detail or icon. Use **Edit lesson text** in the section menu to correct the spoken steps, summary, example and quiz. Card text and spoken steps can differ.
- Right-click a generated SVG and choose **Ungroup illustration** to edit individual labels, arrows and shapes. The pieces keep their reveal steps. Arrange the diagram before ungrouping or undo the ungroup to restore the illustration as a single object.
- **+** adds a blank section. **Library → Resources** contains individual templates, illustrations and diagram JSON import.
- **Export** saves the active whiteboard as a PNG or SVG, including handwritten follow-ups and tutor sketches. On pages with flashcards, choose **Omit flashcard answers** or **Include flashcard answers** regardless of which cards are open. Omitting answers removes the cards' answer text and icons from the file. Any answers written separately on the board remain visible. The lesson panel and separate chat history stay out of the export.
- Click the model name for **Model settings**, model status and timings for the last standalone diagram.

Classes, drawing changes and chat history are stored in this browser's local storage on this origin. Use one editing tab. Switching between localhost and 127.0.0.1 or changing ports opens a separate library. Clearing site data removes saved classes. Generated pictures live in the local image library. Imported pictures count towards browser storage.

Wait for the save indicator before closing the tab. If storage is full, free space without clearing this site's data and retry. If another tab saved first, keep this tab open and export your edits before reloading. When a new slide fails to save, **Export pending board (SVG)** downloads a flat copy of that board without switching classes. It excludes the lesson panel and chat. A class file is a shareable subset of your work. For an unfinished or oversized class, you can still export individual boards with available images. If the library cannot be read, the app leaves the original data untouched. A sample shown in its place does not mean your classes were deleted.

Undo and redo cover up to 75 edits in the active class and reset when switching classes. The server keeps generated plans in memory only.

| Action | Shortcut |
| --- | --- |
| Select, pan | V, H or hold Space and drag |
| Pen, highlighter, eraser | P, M, E |
| Text, rectangle, arrow, sticky note | T, R, A, N |
| Scroll through class | Mouse wheel, trackpad, touch, Page Up or Page Down |
| Fit, zoom active drawing | F, Ctrl/Cmd + wheel, pinch or zoom buttons |
| Edit one selected text object | Enter |
| Duplicate or delete the selection | Ctrl/Cmd+D, Delete or Backspace |
| Undo, redo | Ctrl+Z, Ctrl+Y |
| Focus prompt, cancel | /, Escape on canvas |

## Machine settings

[machine.json](../machine.json) is the shared startup configuration for the board, the local Qwen and Krea2 processes, the converter and the MCP adapter. The two servers listen on loopback only. Changes take effect at the next launch. Stop the running instance **before** editing the port, launcher path or configuration file so the stop command can still reach it.

1. Run `.\run.cmd stop` if the app is running.
2. Edit the file and save it as UTF-8 JSON. Use forward slashes for Windows paths.
3. Run `.\run.cmd check` to validate the settings, check the selected runtime files and see an estimate based on currently free GPU memory. This command does not load a model or reserve ports. A running teacher reduces free memory, so its active layer count can differ from the estimate.
4. Run `.\run.cmd` and open the reported address. Restart any MCP adapter that uses these settings. Click the model indicator to see the actual GPU layers, thread count and prompt cache.

| Section | Tuning guide |
| --- | --- |
| `paths` | Set Python, llama.cpp, the Q8 source, Krea2 and CUDA paths. `browser_python` is for Playwright tests. Paths resolve from the project folder, except `krea_diffusion`, `krea_encoder` and `krea_vae`, which resolve from `krea_root`. Absolute paths also work. Fast mode shares the Krea2 encoder. |
| `server` | Use distinct ports for `port` (board) and `model_port` (private llama.cpp). |
| `kokoro` | Set CPU `threads` (default 4) and [speaker IDs](https://k2-fsa.github.io/sherpa/onnx/tts/all/Chinese-English/kokoro-multi-lang-v1_0.html). `english_voice` accepts 0–27 and defaults to 3 (`af_heart`). `chinese_voice` accepts 45–52 and defaults to 47 (`zf_xiaoxiao`). |
| `model_api` | Choose `local` (default), `kimi`, `minimax`, `deepseek`, `claude`, `codex` or `gemini` for `provider`. Override each provider's model ID under `models`. `timeout_seconds` and `max_output_tokens` bound API calls. Older profiles default to local Qwen. |
| `model_api.image_model` | The [OpenAI image generation tool](https://developers.openai.com/api/docs/guides/tools-image-generation) defaults here to `gpt-image-2.5-sunburst`. The Responses request uses `model_api.models.codex` as its main model and requests one 1024 × 1024 PNG at medium quality. The server sends the scene with a textbook illustration prompt and sets `store` to `false`. |
| `qwen` | `model` accepts `"auto"` (prefer local Q4, fall back to Q8), `"compact"`, `"quality"`, `"fast"` or a GGUF path. Start with `threads` and `gpu_layers`. Use `"adaptive"` or a fixed integer, including `0` for CPU layers. Fixed counts bypass the adaptive memory reserve. |
| `qwen.compact`, `quality`, `fast` | Adaptive mode subtracts `reserve_mib` from free GPU memory, divides by `layer_mib` and caps the count at `max_layers`. Increase the reserve if Krea2 runs short of VRAM. `cache_mib` and `checkpoints` control prompt reuse. Set `compact.draft_tokens` to `0` to disable speculative decoding. Unrecognized GGUF names use `custom` and llama.cpp's own placement in adaptive mode. |
| `krea2` | Set `enabled` to `false` to disable new renders. Existing images remain available. For faster previews, try `size` of 512 and `steps` of 6. Size and tile size are multiples of 32. Changing size or steps produces new cache entries. |
| `krea2` memory | `max_vram_mib` caps diffusion. `reserve_vram_mib` leaves space for other work. Rendering requires at least `min_budget_mib` of usable VRAM and `min_ram_mib` of free system RAM. Below `gpu_encoder_threshold_mib` the encoder uses CPU and the decoder uses GPU tiles. The two `stop_*` thresholds protect free memory during rendering. |
| `ssd_kv` | `enabled` controls SSD snapshots. `min_free_mib` blocks new writes when space is low. Verified snapshots remain readable. |
| `conversion` | `threads` and `buffer_mib` apply only while preparing the Q4 copy. |

The teacher uses one slot. Set `context_tokens` to at least 4096 for the class prompts. Keep `micro_batch_size` at or below `batch_size`. Available `kv_type` values are `q8_0`, `q4_0`, `f16` and `f32`. Increasing context size or precision can raise memory use. Changes to context size, KV format or draft mode can trigger a rebuild of the SSD snapshots.

For a separate profile, copy the complete file and set `$env:WHITESCROLL_CONFIG = 'tmp/test-machine.json'` in PowerShell. Use that same environment for start and stop. Clear the override with `Remove-Item Env:WHITESCROLL_CONFIG`. Launch flags such as `--fast`, `--quality`, `--cold` and `--no-model` take priority over environment overrides, which take priority over JSON.

| Environment override | Setting |
| --- | --- |
| `WHITESCROLL_PYTHON` | `paths.python` in the launcher, with a fallback to Python on PATH |
| `WHITESCROLL_PROVIDER` | `model_api.provider`. An explicit GGUF in `WHITESCROLL_MODEL` selects local inference unless this variable is set. |
| `WHITESCROLL_LLAMA`, `WHITESCROLL_MODEL` | `paths.llama_server`, `qwen.model` (GGUF path) |
| `WHITESCROLL_KREA_ROOT`, `WHITESCROLL_KREA_CLI`, `WHITESCROLL_CUDA` | `paths.krea_root`, `paths.krea_cli`, `paths.cuda` |
| `WHITESCROLL_GPU_LAYERS` | `qwen.gpu_layers` |
| `WHITESCROLL_PORT`, `WHITESCROLL_MODEL_PORT` | `server.port`, `server.model_port` |

## Local runtime

On a fresh checkout, run this once with the server stopped to prepare the smaller checkpoint locally. Allow 18 GiB free disk space. The converter uses the installed `llama-quantize.exe` and Q8 source. It publishes the Q4 file only after conversion succeeds. Progress is in `tmp/quantize.log`.

```powershell
.\run.cmd prepare
```

| Directory | Contents |
| --- | --- |
| `src/` | Python application modules and scripts launched by `run.cmd` |
| `web/` | Browser entry points `index.html`, `app.js` and `style.css` |
| `web/board/` | Scene rendering, graph editor, layout repair, viewport, selection and gestures |
| `web/lessons/` | Classroom UI, lesson streaming, playback and narration |
| `web/labs/` | Interactive ramp and completing-the-square activities |
| `web/storage/` | Saved classes, shelf, transfers, drafts and file limits |
| `web/library/` | Resource browser and library styles |
| `web/models/` | Model settings and image generation UI |
| `web/shared/` | Shared icons and the live or offline API adapter |
| `web/demo/` | Public demo data adapter and startup styles |
| `tests/` | Unit tests, browser checks and benchmark code |
| `tmp/` | Runtime logs, stop token, screenshots and `benchmark.jsonl`. Stop the app before clearing temporary files. |
| `caches/models/` | Reusable 27B Q4 checkpoint. Keep this file when clearing KV. |
| `caches/kv/` | Generated llama.cpp KV snapshots and metadata, including `prefix-27b-q4-slides.*` and `prefix-27b-q4-chat.*`. These can be rebuilt on startup. |
| `caches/resources/` | Templates, SVGs, starter lessons and cached PNGs under `krea2/` and `imagegen/`. Keep these files when clearing caches. Saved boards refer to images by content ID. |

The shipped Q4 settings use the checkpoint's prediction head to propose up to two tokens at a time. The main model verifies them in the same process. Two context checkpoints and a 640 MiB prompt cache support reuse. Model weights, working buffers and the active KV slot require additional memory.

Krea2 streams weights from disk for one image at a time. The defaults use 576 × 576 pixels, eight steps and a 3,900 MiB threshold for GPU text encoding. A failed image leaves the lesson diagram available. Check `tmp/llama.log` and `tmp/krea.log` if inference is unavailable.

### SSD prefix cache

The default Q4 installation stores three reusable instruction prefixes in `caches/kv/` on the project SSD. They take about 1.36 GiB together. Only synthetic requests with empty inputs are saved, while startup blocks public inference. The first start builds missing files. Subsequent launches check the model, runtime, settings, instructions, file sizes and SHA-256 checksums. Keep at least 1 GiB of free space when a new snapshot needs to be written.

The server begins with Draw in the live slot. On switching to slide generation or tutoring, it loads the corresponding prefix through llama.cpp. Consecutive slides and follow-up questions stay in the live slot. A result-cache hit bypasses both disk and decoding. No user conversation, topic, board text or generated plan goes into these KV files. Saved boards in the browser and the Krea2 image library are separate.

Click the model indicator to see the size, active task and last restore time. `GET /api/status` also exposes `ssd_kv`. A failed restore falls back to ordinary prompt evaluation. Stop the server before clearing snapshots. Use `.\run.cmd --cold` to skip all SSD KV warmup and switching for a run. See the [MFlashKV compatibility review](../RESEARCH.md#ssd-access-and-mflashkv) for the hardware constraints.

## Reuse from an MCP client

[mcp.example.json](../mcp.example.json) starts `run.cmd mcp` with the same machine settings. If you move the checkout, update the absolute launcher path in your MCP client. Pass the same profile and web port overrides to the adapter and server. The adapter uses [MCP stdio](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio). To let local clients read and change one section, open its title and select **Allow MCP edits**. Sharing is off by default. The browser executes authorized MCP calls immediately. Click **MCP ×**, change sections or close the tab to end sharing. Use one sharing tab per server.

Use `tools/list` to discover the [tools and their schemas](https://modelcontextprotocol.io/specification/2026-07-28/server/tools). Call them with `tools/call`. The same arguments work across local and hosted models. Text generation uses the running server's default provider, independently of the browser selection. A cloud provider can receive the supplied prompts, class material and conversation history. Use `get_status` to check the provider first.

| Tool | Use |
| --- | --- |
| `plan_diagram` | Supply a `prompt` and optional `layout` and `context`. With auto layout, `visuals: true` allows a card plan, an editable `title` and `drawing`, a validated `graphic` or an `image: true` suggestion. Auto cards can include an optional `art` ID and a parallel `icons` array of library IDs or `-`. The default remains cards. |
| `validate_diagram` | Pass the diagram's `layout`, `title` and `items` directly. Works offline. |
| `plan_outline` | Supply `topic` and `level` for ten headings in `outline`. |
| `generate_lesson` | Supply `topic`, `level`, zero-based `index` and `outline`. Start with `[]` and append each returned `plan.title`, or pass a complete outline. For an automatic length, send `slide_count: "auto"` on slide zero and reuse the returned count. Use `svg: true` with `images: "none"` to request optional `drawing` strokes in a 400 × 400 square with the origin at the top left. Add `guided: true` and `sceneVersion: 1` to request steps with stable IDs. Pass the previous page’s optional `study` unchanged as `priorStudy` on the next SVG request. For full continuity include `stepHistory` as shown below. |
| `ask_tutor` | Supply `topic`, `level`, `page` and `question`. Optional `board: true` allows a sketch. Add `visuals: true` to let the model choose a private sketch, a calculated plot or a graph or image proposal. An optional `rampMotion` of `up` or `down` enables direction proposals on a ramp lesson. |
| `render_relationships` | Supply a `network`, `flow` or `circuit` operation with its title and arguments. The tool validates typed links or complete routes and renders them offline. Declared split and merge IDs must have at least two distinct outgoing and incoming neighbors respectively. |
| `render_shadow` | Supply the [aligned source, blocker and receiver](#shadow-diagrams). The tool calculates the rays and returns an editable drawing offline. |
| `render_geometry` | Pass a [measured diagram](#measured-diagrams) as `op`, `title` and `args`. The tool computes the drawing locally. |
| `render_plot` | Choose `chart`, `wave`, `square`, `rotary`, `secant` or `vectors`. Charts return a graphic. Other plots return editable marks. |
| `calculate` | Calculate ordered [arithmetic steps](#arithmetic-and-plots) with exact rational intermediates. |
| `solve_science` | Calculate a [science or algebra problem](#science-and-measured-objects) from quantities in specified units. |
| `measure_study` | Read a measured object or preview a change with synchronized diagram and narration cues. |
| `compose_board` | Validate an image suggestion, message sequence, text annotation or free sketch. |
| `validate_sketch` | Check numbered sketch references and spatial relations or an ordered set of hanging chains and a pivot. |
| `validate_sources` | Check a separate marking instruction and complete source passages with their punctuation and enclosing delimiters. |
| `compose_cards` | Validate Draw cards with a layout and label/detail pairs. |
| `compose_reply` | Validate a conversational answer or propose a direction change for a ramp. |
| `render_graphic` | Supply [graph JSON](#charts-and-directed-graphs) with optional edge labels, paths, blockages and checks for offline SVG and editable marks. Any instruction uses the server's default text model. Pasted graph data stays local. |
| `generate_illustration` | Supply a `scene` and optional `engine`. `imagegen` sends the scene to OpenAI. `krea2` renders locally. Omitting the engine prefers ImageGen when configured. |
| `illustration_status` | Pass the returned `id` to check progress. Once ready, read the returned `uri` with `resources/read`. |
| `get_status` | Send empty arguments for provider, model and renderer readiness. |
| `wb_get_scene` | Send `{}` to read the shared page, current revision, canvas and editable objects. Rendered text reports bounds, minimum font size in board units and overflow. |
| `wb_move` | Translate `target` by `dx` and `dy`. Positive y points down. |
| `wb_move_group` | Move `target` and optional additional IDs in `members`. By default follow explicit dependents recursively. Setting `preserveRelations` to false requires naming any necessary dependents yourself. |
| `wb_resize` | Set absolute `width` and `height`, keeping the top left fixed. Fixed-size objects reject unsupported changes. |
| `wb_update_text` | Set `text` on an editable target. Omit `detail` to preserve it. Text edits and resizes on supported labels and cards reject unreadable fits below 12 board units. |
| `wb_connect` | Connect object IDs `a` and `b`. Set `arrow` to false for an undirected line. |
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

The browser includes every committed guided step from the current class when stable step IDs are available. MCP clients can do the same by supplying `stepHistory` on each continuation. For example, after a first page with two spoken steps and no marks, the next call could use these arguments.

```json
{"topic":"Forest canopy","level":"Beginner","index":1,"outline":["Layers of a forest"],"slide_count":4,"svg":true,"images":"none","guided":true,"sceneVersion":1,"stepHistory":[{"steps":[{"stepId":"1.1","strokes":0,"cue":"Light at the treetops"},{"stepId":"1.2","strokes":0,"cue":"Shade beneath the canopy"}]}]}
```

Copy the original step IDs and cumulative stroke counts from the response. Use the public card label or a short spoken excerpt (up to 36 characters) for each cue. Include the returned `study` alongside `steps` on each page that has one. Also copy the immediately preceding page’s study to `priorStudy` when present. Send exactly `index` pages, excluding inserted boards, chat, edits and draft steps. Omit `stepHistory` for legacy lessons without stable IDs.

The server summarizes the steps in playback order within a fixed byte budget. It rebuilds quadratic point names, active connections, blocked nodes, sentence spans and arrows from the supplied diagram data. For a quadratic study it replaces earlier headings and prose excerpts with calculated slopes, vertical intercepts and distances from the anchor. It retains the assigned heading and future outline.

When the model chooses an approach to the tangent, Whitescroll starts at the proposed moving point and halves the horizontal gap twice. The returned `study` uses the normal `secant` format with the three sample coordinates and a tangent. Explicit comparisons keep their own coordinates. On a worked timeline with one sample per spoken card, the server computes the fraction and slope on each card from the displayed points. The history records whether the samples actually get closer. These checks cannot establish that the model chose the intended inputs or that every spoken sentence is accurate. The summary travels with the existing slide request, including when you select a cloud model.

Check for a JSON-RPC `error` or `result.isError` before using a reply. Successful calls return JSON text in `result.content[0].text` and the same object in `result.structuredContent` from revision 2025-06-18 onward. Paste diagram JSON into **Library → Resources → Paste diagram JSON**. For a layout resource, use `result.contents[0].text`.

### Text annotations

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

### Science and measured objects

For classical mechanics, Einstein relativity, quantum mechanics, mathematics, chemistry and biology, select Auto Draw or ask board Chat for a calculation with the original measurements and units. For example, ask “A clock on a ship moving at 0.6c measures 8 seconds. How much time passes in the lab?” A client can use the [Lean subject library](../README.md#lean-subject-library) to make the same calculation directly. The catalogue lists the assumptions and available result quantities.

For a numerical example, ask “What is the small-angle period of a 1 m pendulum if gravity is 9.81 m/s²?” The [Python subject library](../README.md#python-subject-library) uses ≈ for estimates. In a guided lesson, select the length and choose **Try value** to compare periods. Enter angles in the stated unit and supply physical constants when required.

In **New class**, ordinary guided slides can use the same calculators as Chat. Choose a numerical topic and supply the measurements and units. SVG and illustrations are optional. The tool supplies the worked steps and quiz answer. A request for missing measurements stops the slide so you can supply the missing details. For a conceptual topic the model can still teach without a calculation. A successful call checks the calculation for its submitted inputs. Check that the selected inputs and requested quantities match the question.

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
| `series_dc` | `volts`, `ohms` | Ideal DC source, total resistance, current and voltage drops across one to six positive resistances in order |

For `series_dc`, supply `ohms` as an array. Optionally include `"change":{"index":0,"ohms":8}` in `args` to compare the circuit with an 8 Ω first resistor. Guided lessons use a `circuit` study with component IDs for this case.

For `measure_study`, set `op` to `study_reading`. Include the original `study` and a `target` in `args`. Omit `value` to read the current result. Supply a new numeric `value` for a comparison with `before` readings and a `preview`. Each preview cue gives the spoken text and cumulative drawing count in `strokes`. Set `language` to `en` (default) or `zh`.

- On a worksheet, `q0`, `q1` and so on identify inputs in the table's order or the subject resource's `inputs` order, starting at zero. Changing a selected input rechecks the complete set of conditions. For a normalized state, changing just one component can make the new state invalid.
- On a quadratic, use `anchor` or a sample such as `p0` in displayed order. Specify an x coordinate within the domain. A secant needs two distinct points.
- In a closed series `circuit`, use the resistor's ID and its proposed resistance in ohms. The source voltage and every load resistance must be known.

When a replacement changes a circuit or quadratic study, `trend` gives the original and proposed readings as exact strings in `before` and `after`. The `metric` is `current` in amperes for a series resistor, `secant` for the slope at a sample or `tangent` for the slope at the anchor. The server compares the exact values before formatting and returns `lower`, `same` or `higher` in `direction`. Read-only requests and worksheet changes omit `trend`. The browser keeps an optional prediction local to the open comparison.

The [Lean specification](../src/lean/Science.lean) checks algebraic identities used by these calculations. Run `python -B -m src.lean check` at the repository root to check the proofs and compare the generated Python rules with the specification. The model still chooses the operation and supplies the quantities. Check that the inputs match the question.

### Arithmetic and plots

For `calculate`, set `op` to `calculate` and supply a title and one to eight entries in `args.steps`. Each step contains `kind`, `left` and `right`. Use `add`, `subtract`, `multiply`, `divide`, `percent` (left percent of right) or `power` (integer exponents from −12 to 12). An operand is a number within ±10¹² or a previous result such as `"r1"`. An optional `args.unit` labels the final result without converting units. The tool rejects division by zero, forward references and excessively large results. It shows nonterminating values as fractions.

For `render_plot`, use `square` with an integer `domain` for y = x². Use `secant` for a requested slope or tangent with `coefficients`, `anchor`, `samples` and `tangent`. Use `wave` with `function`, `initial` and `cycles` for sine and cosine. Each `vectors` arrow takes a board-space `origin`, positive `length`, `angle` in degrees counterclockwise from right and a `color`. The frame is 900 × 400 and y increases down the board. The tool rejects arrows that would be clipped.

### Measured diagrams

The same operations work through the local `render_geometry` tool and the automatic Draw and board Chat planners. Each call produces a bounded, editable drawing. Supply coordinates in data units. The application computes positions on the board.

| Operation | Arguments |
| --- | --- |
| `plane` | Supply a `points` map from names to `[x,y]`. Optional `paths` lists sequences of names. Repeat the first name to close a path. Optional `origin` labels the zero point. Both axes use the same scale. Use `guides` for up to four distinct reference lines. Each has an `axis` of `x` or `y` and a fixed numeric `value`. |
| `projection` | Give a `point`, the fixed `axis` (`x` or `y`), its `value`, and optionally the point's `name`. A separate `footName` labels the perpendicular foot. The drawing shows the distance and right angle. |
| `attachments` | List `anchors` as `{position,items}`. Positions can be `left`, `center`, `right` or a fraction along the rail from 0 to 1. Each item hangs from the one above it. An optional `pivot` takes `position` and `label`. |
| `series` | Each of up to three `lines` takes `name` and ordered `points`. For uniform motion starting at time zero, use `name`, `initial`, signed `rate` and final position `target`. Use `intersection: true` for a unique crossing of two finite paths. Optional `units` gives the horizontal and vertical units. |
| `interval` | Give `lower`, `upper`, `includeLower` and `includeUpper`. |
| `piecewise` | Each row of `segments` contains the lower bound, upper bound, height and two inclusion flags. An optional `domain` supplies the outer bounds and flags and requires exact coverage. |
| `displacement` | Give `start`, ordered `moves` and an optional `unit`. Each move has a `direction` of `up` or `down` and a positive `distance`. For `hold` use zero. The tool also accepts signed `changes` in place of `moves`. |
| `shares` | Supply `groups` as rows of `[name,part,total]` for equal-length bars. |
| `inset` | Give `width`, `height`, a uniform positive `margin` and an optional `unit`. |

In a plane, use `construct` to define up to four additional points. A midpoint takes two references, a foot takes a point followed by the two points on the line, and an intersection takes two pairs defining lines. Each name must be unique and each reference must already exist. The plane supports eight distinct points in all. The renderer rejects ambiguous intersections, degenerate lines and positions that cannot be distinguished at the drawing scale.

```json
{"op":"plane","title":"Locate a midpoint","args":{"points":{"A":[-2,1],"B":[4,3]},"construct":[{"kind":"midpoint","name":"M","refs":["A","B"]}]}}
```

[Geometry.lean](../src/lean/Geometry.lean) proves identities for planar projections, crossings, circle contact, affine scales, subdivisions and inset area. It also checks interval endpoint semantics. It generates [geometry_rules.py](../src/lean/generated/geometry_rules.py), used by [the shared constructions](../src/subjects/geometry.py), the measured figures and the shadow renderer. Python resolves names, checks bounds and chooses a scale. Line constructions use rational arithmetic before rendering. The proofs cover the arithmetic identities under their stated assumptions. They do not certify the model's interpretation, the readability of labels or the browser output.

### Shadow diagrams

Use `render_shadow` with `op: "shadow"`, a short `title` and an `args` object. Give the four labels `source`, `blocker`, `receiver` and `umbra` in the intended language, each up to 16 characters. Choose `surface: "sphere"` for a round receiver or `"screen"` for a flat screen perpendicular to the light axis. A purple segment marks the full shadow. Supplying a `penumbra` label adds the two crossing tangents and marks any partial shadow on the surface in green.

Without dimensions the drawing is marked as schematic. For a sphere, set `receiverSize` relative to the blocker to `smaller`, `larger` or `unspecified`. The last option uses equal symbols without asserting their real sizes. Omit this option for a screen or a measured drawing. Changing which rays are visible preserves the size relation. When outer rays pass outside the sphere, the diagram shows their extent at the plane through the receiver's center. It draws no false point of contact.

To preserve proportions, supply all five positive measurements in `args.geometry` in one unit. Both distances are measured from the center of the blocker. Use the half-height of a screen as its receiver radius.

```json
{"op":"shadow","title":"Shadow on a curved surface","args":{"source":"Emitter","blocker":"Disk","receiver":"Sphere","surface":"sphere","umbra":"Umbra","geometry":{"sourceRadius":7,"blockerRadius":4,"receiverRadius":11,"sourceDistance":42,"receiverDistance":24}}}
```

The operation covers a side view with all centers on one axis and a shadow that reaches the receiver. It reports an error for overlapping bodies, missing measurements in a supplied geometry, boundaries that miss the receiver in measured diagrams, or features too small to draw. It does not model off-axis or annular eclipses.

[Shadow.lean](../src/lean/Shadow.lean) adds the common tangent, axial shadow margin, flat screen and separation rules to the shared geometry. It generates [the shadow-specific arithmetic](../src/lean/generated/shadow_rules.py). The model chooses the roles. Python selects the roots, scales the scene and checks tangency and first contact again on the rounded coordinates to within 0.005 board units. The proofs assume the specified unit normal and roots.

### Editing a shared section

Read the scene first and substitute real IDs for the sample IDs. Include the latest `revision` when editing to detect intervening edits. After each successful edit use its returned revision. The result lists changed IDs, affected links and the sum of absolute x and y displacements in board units. No-op calls add no history entry. If an acknowledgement times out, read the scene again before retrying a relative move.

Modern client example

```jsonl
{"jsonrpc":"2.0","id":21,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"wb_get_scene","arguments":{}}}
{"jsonrpc":"2.0","id":22,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"wb_relate","arguments":{"target":"velocity","relation":"attached_to","other":"car-01","revision":"v1"}}}
{"jsonrpc":"2.0","id":23,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"wb_move_group","arguments":{"target":"car-01","dx":120,"dy":0,"preserveRelations":true,"revision":"v2"}}}
{"jsonrpc":"2.0","id":27,"method":"tools/call","params":{"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientCapabilities":{}},"name":"wb_place_relative","arguments":{"target":"annotation","anchor":"last-row","side":"below","gap":16,"align":"center","revision":"v3"}}}
```

Earlier clients after initialization

```jsonl
{"jsonrpc":"2.0","id":24,"method":"tools/call","params":{"name":"wb_get_scene","arguments":{}}}
{"jsonrpc":"2.0","id":25,"method":"tools/call","params":{"name":"wb_move_group","arguments":{"target":"car-01","members":["speed-label"],"dx":120,"dy":0,"preserveRelations":true,"revision":"v3"}}}
{"jsonrpc":"2.0","id":26,"method":"tools/call","params":{"name":"wb_repair_layout","arguments":{"movable":["label-1","label-2"],"locked":["cell","nucleus"],"constraints":{"preserveContent":true,"avoidOverlap":true,"stayInsideCanvas":true,"minimizeMovement":true,"gap":4,"minFontSize":14},"revision":"v4"}}}
{"jsonrpc":"2.0","id":27,"method":"tools/call","params":{"name":"wb_place_relative","arguments":{"target":"annotation","anchor":"last-row","side":"below","gap":16,"align":"center","revision":"v5"}}}
```

Use `attached_to` and `moves_with` to preserve relative positions. For a nested group, attach the wheels and velocity arrow to the car, then attach its label to the arrow. A `points_to` arrow aims at a rectangular target's boundary. The `inside`, `below` and `aligned_with` checks enforce containment, vertical order and equal center y respectively. A contained child follows its container on group moves. Links update from endpoint IDs. For old drawings without explicit relationships, supply `members` or set the relationships first. Template rearrangement is unavailable when locks or explicit relations involve the diagram.

To move an annotation below a table, use its last row as the anchor. `wb_place_relative` starts at the requested minimum gap (default 0) and scans away from the anchor to the first clear position. It holds the perpendicular alignment fixed. For above and below, `start`, `center` (default) and `end` align the left edges, centers and right edges respectively. For left and right they align the top edges, centers and bottom edges. The operation preserves text and sizes and creates no lasting relation. A placement that violates a relation or hides a link is rejected.

Placement and repair accept a `{x,y,w,h}` canvas, defaulting to 1050 × 640 at the origin. Their clearance checks include timeline circles and stems, plus horizontal or vertical timeline connections with two fixed endpoints. Other links and explicit containment pairs are excluded from rectangle checks. Existing overlaps between fixed objects are left alone. The four boolean safeguards in the repair example are always on. A positive repair `gap` adds clearance around movable objects. Optional `minFontSize` allows a movable card to grow in height using Chrome's SVG measurements. The bounded repair search tries translations at conflicting edges, preferring smaller total Manhattan displacement. It can fail to find a feasible solution and gives no global optimality guarantee.

Failed validation leaves the page unchanged. For placement failures with `isError: true`, inspect `details.code` when present. A `blocked` result includes `blockers` with the IDs in the way. An `out_of_bounds` result reports the canvas `edge` and `overflow` in board units. `locked` identifies the object to unlock or exclude. A `search_limit` means repair stopped with candidates left to check. Try fewer movable objects. A `no_placement` means repair exhausted its candidates.

## Development and checks

The local `tests/` and `tmp/` directories are ignored by Git. On a fresh checkout, use the [static demo](#try-the-static-demo) to exercise the two lessons. The `tests.*` commands below require a separate local test suite.

### Single-board acceptance on 25 December 2026

The frozen source snapshot `D90EE4E5B6AA531F` based on `c4c953a` missed the release threshold. Both entries must reach 27/30 with zero hard errors. The implementing agent reviewed the 24 development tasks. A separate AI reviewer prepared six unseen tasks and scored shuffled screenshots before seeing the full responses. Human sign-off remains open.

| Entry | Development | Independent | Combined | Hard errors | Blank boards | Incomplete drawings |
|---|---:|---:|---:|---:|---:|---:|
| Draw Auto | 22/24 | 2/6 | 24/30 | 0 | 5 | 1 |
| Chat | 24/24 | 4/6 | 28/30 | 0 | 2 | 0 |

Each first submission used an empty board and `deepseek-flash` with thinking off, an 8192-token output limit, a 240-second timeout and a 1440 × 900 viewport at 100% scale. Five requests stopped over text or reference disagreements, two lacked required link data and one drawing omitted a requested line.

Both entries passed the unseen circuit task. Separate circuit controls passed 5/6 on `deepseek-flash` and 6/6 on `gpt-6.2-sol`. DeepSeek Draw could not verify one parallel circuit and returned no diagram. All four pipe controls passed. These controls are excluded from the acceptance scores.

### Local verification

[BoardLayout.lean](../src/lean/BoardLayout.lean) generates the placement table, timeline anchors and directed links in `web/board/scene.js`. [BoardRepair.lean](../src/lean/BoardRepair.lean) generates the containment and clearance tests in `web/board/repair.js` and proves the integer checker equivalent to its geometric specification for arbitrary lists of supplied rectangles. The search, obstacle selection, DOM measurements and JS execution are outside that proof. [Incline.lean](../src/lean/Incline.lean) generates the fixed-point calculator, force scale and axes in `web/lessons/classroom.js` and `src/drawing/vectors.py`. [LessonHistory.lean](../src/lean/LessonHistory.lean) generates the step order and stroke bounds check and the quadratic line equations in `src/lean/generated/history_rules.py`. Its proofs cover consecutive indices, nondecreasing stroke counts, both points on the secant and the tangent formula. The approach operation also verifies that each midpoint halves the signed gap. See the [runtime guide](lean-runtime.md) for the subject rules, backend selection and package layout. Run these commands from the repository root with Lean 4.22.0 on PATH or `WHITESCROLL_LEAN` set to the executable. The first command verifies all specifications and compares the generated files. The second regenerates the files after you edit a specification.

```powershell
python -B -m src.lean check
python -B -m src.lean write
```

With the local test suite and browser Python, run `python -B -m tests.board_browser` for both MCP client generations and the Edit preview using a simulated model. Run `python -B -m tests.board_eval --lean lean` for synthetic classroom cases, a small exhaustive search comparison and an independent Lean replay. Omit `--lean lean` to skip replay. See `tmp/board-edits/` for screenshots, scene inputs, sample tools/call parameters and results. Use `--trace path/to/calls.json` to score one candidate call per case with the same evaluator. The repository ignores local test and output directories.

Use the browser Python for `python -B -m tests.lean_layout_browser` with Lean on PATH or pass the executable as the last argument. Run `python -B -m tests.friction_browser` to compare the calculator with Python Decimal and exercise all nine steps, edits and exports under `tmp/friction/`. With the local server ready, `python -B -m tests.friction_live` checks three Qwen slides. The opening and calculation use measured SVGs even when an image was requested. [Layout checks and findings](../RESEARCH.md#lean-4-for-whiteboard-layout) describe the limits of the proofs.

- Register browser files in [the shared asset list](../src/web_assets.py). Keep demo-only assets out of the live list. Resolve module imports relative to the importing file. Restart the server after changing the list and rebuild the offline exports.
- Edit `web/` and reload the browser for UI changes. Restart the server and any running MCP adapter after changing Python code or the resource library.
- Lesson results contain a `narrative` paragraph and a short `notes` summary. Each streamed `narrative` event contains the full paragraph so far. Sequential requests may include `opening` (up to 240 characters) and `previous` (up to 220 characters) from earlier slides.
- The browser sends `guided: true` on sequential lessons. In this mode each `step` event contains a zero-based `index` and the current sentence so far in `text`. The matching card and SVG events arrive before the next step. The result also includes `steps` in card order. Each entry has the spoken `text` and the cumulative number of `strokes` visible at that step.
- New classes call `POST /api/lesson` with `sequential: true`, a zero-based `index`, the topic, level, previous `outline` headings and an `images` setting of `none`, `spotlight`, `visual` (default) or `all`. Start with `index: 0`, `outline: []` and `slide_count: "auto"`. The teacher chooses a length in the same request. A `slide_count` event previews the count. Pass the integer `result.slide_count` with all later requests. Omitting the field keeps the legacy length of ten. A complete outline of the given length also works.
- SVG classes send `svg: true` and `images: "none"` on every slide. The response may include a validated `drawing` array of up to 12 vector strokes. Icon names refer to the bundled illustration library. No raw model markup is inserted into the page.
- The response streams the title, optional scene, cards, notes and practice content. Each `card_preview` replaces the current unfinished point. A `card` event completes it with a library `icon` ID or null. Each `question` event contains the question so far. For SVG slides, `drawing` events contain the validated strokes so far. The final result keeps `icons` parallel to `plan.items`, preserving the shared diagram schema. A cache hit can go straight to the final validated result. `POST /api/outline` remains available to clients that want to plan all ten titles up front.
- `POST /api/chat` streams plain text by default. For handwritten follow-ups, the browser sends `board: true`. The teacher chooses the layout in the same model response. Each text delta and the final result include an `expand` boolean. An unmarked reply keeps the current width.
- A tutor sketch starts with a caption. The local grammar orders the vectors into `[SHAPES]` (icons, circles, boxes and lines), `[ARROWS]`, then `[LABELS]`. Each stage allows up to eight commands. Direct plot requests require a shape. The server streams only validated `stroke` events, holding early arrows and labels until their stage. Stage headers stay out of the chat. The final `drawing` array matches the stream order. A `line` contains 2–97 coordinate pairs in a flat `points` array, with x from 0 to 900 and y from 0 to 400.
- In `ask_tutor` results an icon may carry a short `id`, unique within the reply. A `link` stroke has `color`, `from` and `to` referencing two icons. A text stroke can specify an icon as `owner`. The browser resolves these to board IDs. In `wb_get_scene`, links reference `a` and `b`, and attached text references `labelFor`. Use `wb_move_group` to move an icon with its labels.
- In tutor and slide drawings the model can express an arrow as `vector blue 200 200 87.5 up` or use an angle in degrees. The shared parser returns an ordinary editable `arrow` with numeric coordinates, which may be fractional. A vector that would leave the canvas is rejected. Run `python -B -m unittest tests.test_vectors` for local and MiniMax stream tests. Use the browser Python for `python -B -m tests.native_vectors_browser` to check the ordinary New class path with simulated providers.
- The classroom player sends one cue at a time to the loopback server with `POST /api/speech`. It sends `text` (up to 600 characters) and `lang` (`en` or `zh`) and receives mono WAV audio. The player prepares the next cue during playback. The server keeps speech in memory and never sends it to the selected instruction provider.
- `GET /api/status` reports readiness. `POST /api/plan` takes the same arguments as the tool and streams newline-delimited JSON previews followed by a validated plan and timings. `POST /api/validate` validates an existing plan without inference.
- To check local image access, the browser sends `X-Whitescroll-Image-Auth: codex-plan` to `GET /api/status` and checks `codex_plan.state` and `codex_plan.imagegen`. The separate `imagegen` flag reports API key availability. A plan illustration sends the same header to `POST /api/illustrate` without an API model ID. Instruction requests select a plan separately with `X-Whitescroll-Provider: codex-plan`. Interactive sign-in stays in Model settings. Login actions and account data are excluded from MCP.
- Model settings uses `GET /api/model-choices` with `X-Whitescroll-Settings: 1` and `X-Whitescroll-Provider` to retrieve the selected API provider's instruction IDs. Model lookups do not count toward the generation request totals. Status checks and MCP discovery never trigger these lookups.
- The board includes `X-Whitescroll-Provider` and, for API models, `X-Whitescroll-Model` on status and text requests. A request to `POST /api/illustrate` with `engine: "imagegen"` can independently set `X-Whitescroll-Image-Model` to one of the `image_models` returned by `GET /api/status`. The default is `image_model`. Image selection changes the image tool and its cache key. It leaves the server's instruction model and other tabs unchanged.
- `POST /api/model-settings` accepts a provider ID and a `key` string, or `null` to forget the session key. The same local endpoint accepts an `action` of `lock`, `unlock`, `save` or `remove`. All except `lock` require a `password`. Both `save` and `remove` require a `provider`, and `save` requires a `key`. Responses omit secret values.
- The `kv_prefix` field in `/api/status` reports the startup result for Draw. `ssd_kv` reports the available Q4 snapshots and task switches. User requests and the 64-entry plan cache stay in memory. A busy slot still permits cached plan reads.

Run these checks in PowerShell from this folder. Browser checks use the existing Playwright installation and a fresh Chrome profile.

```powershell
$config = if ($env:WHITESCROLL_CONFIG) { $env:WHITESCROLL_CONFIG } else { '.\machine.json' }
$paths = (Get-Content -LiteralPath $config -Raw -Encoding UTF8 | ConvertFrom-Json).paths
$python = $paths.python
$browser = $paths.browser_python
& $python -B -m unittest -v
& $python -B -m tests.profile_inference draw
& $python -B -m tests.profile_inference slide
& $python -B -m tests.benchmark
& $python -B -m tests.classroom_live 'Understanding fractions'
& $python -B -m tests.slide_live
& $browser -B -m tests.browser_smoke
& $browser -B -m tests.classroom_browser
& $browser -B -m tests.clarification_browser
& $browser -B -m tests.followup_browser
& $browser -B -m tests.sketch_browser
& $browser -B -m tests.placement_browser
& $browser -B -m tests.board_browser
& $browser -B -m tests.plot_browser
& $browser -B -m tests.graphics_browser
& $browser -B -m tests.streaming_browser
& $browser -B -m tests.illustration_routes_browser
& $browser -B -m tests.tutor_live_browser
& $browser -B -m tests.model_api_browser
& $browser -B -m tests.model_choices_browser
& $browser -B -m tests.coding_plans_browser
& $browser -B -m tests.resources_browser
& $browser -B -m tests.background_browser
& $browser -B -m tests.slide_browser
& $browser -B -m tests.narrative_browser
& $browser -B -m tests.kokoro_browser
& $browser -B -m tests.friction_browser
& $browser -B -m tests.ramp_sketch_browser
& $browser -B -m tests.ramp_session_browser
& $browser -B -m tests.lesson_file_browser http://127.0.0.1:8787 --graph
& $python -B -m src.trial
& $browser -B -m tests.trial_browser --graph
& $python -B -m src.demo
& $browser -B -m tests.issue3_static
& $browser -B -m tests.guided_browser
& $browser -B -m tests.illustrated_browser
```

Run the Windows memory checks against an idle instance. Each samples the combined working set of the HTTP server and its child processes, plus free memory for the whole system and first GPU. Results go to `tmp/memory-draw.jsonl` and `tmp/memory-slide.jsonl`. Use a fresh prompt such as `tests.profile_inference slide --topic "How solar panels generate electricity"` when the default scene is already cached. A cache hit cannot measure active image generation.

With an image-capable ChatGPT login, run `& $browser -B -m tests.image_login_live` to check discovery and saved image choices against the running server without generating an image. The illustrated test uses 27B and Krea2 for one spotlight section. Add `--replay` to reuse its text files in `tmp/`. Full classroom tests can take an hour or more on 27B. For a cold-slot measurement, restart with `.\run.cmd --cold` before the benchmark. This skips snapshot restore, warmup and saving. Subsequent runs can hit the plan cache on every request.
