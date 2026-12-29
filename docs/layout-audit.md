# Check a board layout offline

Use the scene that the browser measured to find labels worth inspecting. The audit runs locally, needs no model and leaves the board unchanged.

1. In an MCP client connected to a shared board, call [`wb_get_scene`](mcp.md#editing-a-shared-section).
2. Save the `structuredContent` object as UTF-8 JSON in `tmp/scene.json`. A JSON array lets you compare multiple scenes.
3. From the repository root, run the command below with Python 3.11 or later.

```sh
python -B -m src.layout_audit tmp/scene.json --html tmp/layout.html
```

The command prints JSON. It accepts up to 2 MiB, 256 scenes and 512 objects per scene. The report counts all findings and lists the first 256 per scene. Open the optional HTML report locally. Pick a new filename each time to avoid overwriting an earlier report. Both outputs can contain board text.

## Review the current view

Wait for fonts to load and capture the board at each zoom and window size you want to check. The optional `render.view` describes visible SVG text within each object. It excludes hidden answers and text inside nested SVG artwork. Older scenes and browsers without visibility measurements skip these two checks.

- `small-screen-text` means `minFontPx` is below 8 CSS pixels at this zoom. The existing `minFontSize` uses board units.
- `crowded-lines` means two line boxes in one object overlap by more than one third in both directions. For each pair, divide the shared width by the narrower width and the shared height by the shorter height. The highest of the pairs' smaller fractions is `lineOverlap`.

These are review thresholds. Browser boxes can include empty space above or below the letters, especially with mixed fonts. Inspect the original before deciding to move anything. The audit never edits an object, changes a revision or resizes the board.

## Try a small example

Use this scene as `tmp/scene.json` to see a straight arrow cross the middle of a label. The arrow endpoints are relative to the arrow's origin. The browser's text bounds use board coordinates.

```json
{
  "name": "Water cycle",
  "canvas": {"x": 0, "y": 0, "w": 420, "h": 160},
  "objects": [
    {"type": "text", "id": "stage", "text": "Condensation",
     "x": 120, "y": 55, "w": 180, "h": 50,
     "render": {"bounds": {"x": 135, "y": 65, "w": 150, "h": 30}, "overflow": false}},
    {"type": "arrow", "id": "flow", "x": 40, "y": 80, "ax": 0, "ay": 0, "bx": 340, "by": 0}
  ]
}
```

Expect one `arrow-through-text` finding for `flow` and `stage`. Change the arrow's `y` to 125 and run again with a new report name. The finding should disappear.

## Read the results

A grouped vector illustration appears as one object in `wb_get_scene`. Its internal labels and arrows are hidden from the audit. To inspect individual forces on the ramp, ungroup the illustration in a **copy** of the lesson and capture a fresh scene.

- A red outline points to an object involved in a finding. Check the original slide before moving anything.
- A solid box spans all the measured text in one object. Whitespace between lines or text inside an embedded icon can enlarge it. Even a clean slide can trigger a warning.
- A dashed box uses the object's frame when browser metrics are missing. The audit skips overflow checks for that label. Browser overflow can include text squeezed to fit.
- The audit checks label overlap, text outside the canvas and straight arrow shafts crossing text. It skips ink, links and arrowheads. A slide with no findings still needs a visual check.
