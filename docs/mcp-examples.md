# Whitescroll MCP examples

[Connect a client](mcp.md#setup) · [Tool reference](mcp.md) · [中文示例](#中文示例)

## English examples

### Edit a board and annotate text

MCP clients can draw diagrams, run calculations and edit a section you share through **Allow MCP edits**. Direct tool calls use the same domain checks. They take your arguments as supplied and skip the model’s natural-language review.

In the full app, Shift-click an independent note and a reference card, choose **Edit** and specify where the note should go. Review the outline and [apply the move](guide.md#draw-and-edit) to keep the card fixed and the text intact. This uses the same `wb_place_relative` command as MCP clients.

For [text annotations](mcp.md#annotation-spans-and-references), use `compose_board` with `op` set to `annotate`. Give each occurrence its own ID, even when two words have identical spelling. [`validate_text_marks`](mcp.md#text-marks-and-quotations) accepts character positions for an independent reading.

When calling [`validate_sketch`](mcp.md#sketch-objects-and-pointers), give each subject one main `mark`. Put any additional shape IDs in `parts`. Use `pointer` for a connector between a caption and its own shape and `arrow` between two shapes. Keep the connector ID in `via`.

Use `validate_component` with [`captionRoles` or `explanation`](mcp.md#sketch-objects-and-pointers) to identify unassigned text or cite the visible text that explains the drawing.

### Show working and units

For a labeled array, call `calculate` with `{"op":"calculate","title":"Array","args":{"format":"grid_en","steps":[{"kind":"multiply","left":4,"right":6}]}}`. The first factor counts rows. The second counts columns. The response includes an editable drawing and the same exact result used in the working. For [other arithmetic formats](mcp.md#arithmetic-and-plots), use `words_en`, `words_zh`, `value` or `quantity`.

Choose `dots_en` or `dots_zh` to draw one filled dot per item. The same factors give four rows of six editable dots. For a chart with a percentage change, pass the original values to `render_plot` with `"change":{"kind":"percent","unit":""}` inside `args`. Put any measurement unit on `yLabel`. The chart displays the signed difference and rate. At a zero baseline the difference remains visible and the rate is undefined. Omit `change` for a chart alone.

Choose `args.format` of `diagram` in `calculate` for an editable diagram of every arithmetic step. The inputs, operator, result and final unit come from the tool. A custom scene or graph needs its own supported renderer.

For a calculation with the wrong presentation, a reviewer can call `validate_statement` with `{"reading":{"requestedFormat":"working","evidence":"Show each step."}}`. This reports a disagreement. Whitescroll checks the format in Lean before asking the model for independent clarification. Only an agreed change can proceed to recalculation and review.

An independent reader checks presentation even when the arithmetic passes. Use `requestedFormat` set to `unavailable` with a supporting excerpt if none of the formats can fulfill the request. Answer-only formats hide intermediate steps in Chat, Draw and lessons. Direct `calculate` results retain those steps.

For a labeled result, put the complete label in `args.unit` (up to 12 characters). Keep any denominator, as in `"km/h"`. This field labels the answer without converting the value.

When a generated calculation can show a label and omits `args.unit`, call `validate_statement` with the four verdicts and the requested label. For example, send `{"reading":{"resultUnit":"kg","goal":"match","givens":"match","conditions":"match","units":"match","evidence":"Give the total mass in kg."}}`. Use `""` for a unitless result and `{"reading":{"status":"unclear"}}` for uncertainty. Whitescroll checks the excerpt, reruns `calculate` with the label and reviews the revised request before showing it. See the [MCP guide](mcp.md) for the verification steps.

### Check flow diagrams and compare states

With `validate_relations`, first report where branches split and merge. For example, `{"reading":{"flowTopology":{"inlet":"splitAfterSource","outlet":"mergeAtSink"}}}` describes a separate fork and a direct arrival. Use [`flowStops` and `flowSections`](mcp.md) to identify a separate stop and check the routes. Keep internal object IDs local.

Use separate [`validate_relations` readings](mcp.md) for physical ownership and drawing instructions. For example, `{"reading":{"flowOwnership":"individual","kind":"segment","evidence":"each branch has its own pipe"}}` and `{"reading":{"flowDisplay":"showPart","evidence":"label each pipe"}}` keep the physical connection and its requested label distinct. Quote each instruction from the original request.

To preview a switch with `measure_study`, use `study_reading` with the original study, the switch ID as `target` and `"open":true` or `"open":false`. Omit both `open` and `value` to read its current position. See the [switch example](mcp.md#switch-comparisons).

For a [two-object position graph](mcp.md#position-and-time), send the original `trajectories` study to `measure_study`. Use `target` set to `pair` for a reading, or `v0` or `v1` with a new speed in `value` for a preview. In Chat, a separate `validate_operands` reading identifies every requested change before the app can show a comparison.

### Select physics operations and outputs

The exact library includes three resistor operations. Use `ohm_ir` for current and resistance, `ohm_vr` for voltage and resistance, or `ohm_vi` for positive voltage and current magnitudes. Each returns the remaining quantity and power. For a series circuit with a known source voltage use `solve_science` with `series_dc` to keep the individual voltage drops in circuit order.

To validate an independent reading of formula inputs, call `validate_operands` with a `reading` object containing `quantities` and `evidence`. Give each quantity a unique `field` path and a numeric `value` in the operation's unit. Array positions start at zero, as in `ohms[0]`. Quote the source in `evidence`. Use `{"reading":{"status":"unclear"}}` for missing inputs. The tool validates the reading's shape. Whitescroll separately checks the quote against the original request and compares the input values before displaying a calculation.

For a [worksheet with several results](mcp.md#lean-subject-library), add `outputs` to both the operand and statement readings. List only the requested symbols, in order. For instance, `"outputs":["U"]` selects voltage from `ohm_ir`. Direct library calls still return all the readings.

For constant acceleration, call `solve_science` with `{"op":"motion_1d","title":"Motion","args":{"initialMps":7,"accelerationMps2":-2,"seconds":5}}`. The tool returns both velocity and displacement. To show velocity alone, both readings must select `"outputs":["v"]`. A measured lesson records that choice in its study. Pass the entire study to [`measure_study`](mcp.md#science-and-measured-objects) to keep the same result in a comparison.

If an essential input is missing, `validate_response` accepts a reading such as `{"reading":{"clarification":"What duration was measured?","evidence":"average speed"}}`. The planner checks the excerpt against the original request before displaying the question. The question alone cannot authorize a calculation.

## 中文示例

[连接客户端](mcp.md#setup) · [工具参考](mcp.md)

### 文本标注与示意图

直接调用 MCP 工具时，系统按相同的规则检查传入的参数，跳过模型读题环节。做[文本标注](mcp.md#annotation-spans-and-references)时，调用 `compose_board`，将 `op` 设为 `annotate`。同一个词每出现一次都要分配独立的 ID。用 [`validate_text_marks`](mcp.md#text-marks-and-quotations) 提交独立解读时，可以用字符位置指定每一处。

调用 [`validate_sketch`](mcp.md#sketch-objects-and-pointers) 时，每个物体用一个 `mark` 标明主体，其余组成图形的编号放在 `parts` 中。图注与所属图形之间的指示箭头用 `pointer`，两个物体之间的箭头用 `arrow`。连接线编号单独填在 `via` 中。

调用 `render_shadow` 时，按光线传播方向给出光源、遮挡物和接收面的名称。球形接收面的示意图可用 `receiverSize` 表示它相对遮挡物更小（`smaller`）、更大（`larger`）或大小未知（`unspecified`）。未给尺寸时，图中会注明“非按比例”。要按比例绘制，请在 `geometry` 中给出全部五个尺寸，省略 `receiverSize`。详见[投影示意图](mcp.md#shadow-diagrams)。

### 展示计算过程和单位

用 MCP 调用 `calculate` 时，可以把 `args.format` 设为 `grid_zh`，用一次乘法画出带标注的方格图。第一个因数为行数，第二个为列数。工具返回运算步骤、结果和可编辑的图形。要用中文数字显示结果，选 `words_zh`。只需要数值时选 `value`，需要保留单位时选 `quantity`。

把 `args.format` 设为 `diagram` 可以逐行画出计算过程。每行显示两个操作数、运算符和指向结果的箭头，最后一行保留单位。调用 `validate_component` 时，用 `captionRoles` 确认遗漏的文字归属，用 `explanation` 标明哪些可见文字回答了用户的说明要求。

要用实心圆点逐个表示物品，可调用 `calculate` 并传入 `{"op":"calculate","title":"点阵","args":{"format":"dots_zh","steps":[{"kind":"multiply","left":4,"right":6}]}}`。图中有 4 行，每行 6 个可单独编辑的点。用 `render_plot` 绘制变化率图时，传入原始数据，在 `args` 中设置 `"change":{"kind":"percent","unit":""}`，用 `yLabel` 标明计量单位。图中同时显示带正负号的变化量和变化率。起始值为零时，仍显示变化量，并标明变化率无定义。只要求作图时省略 `change`。

计算的展示格式与要求不符时，复核方可调用 `validate_statement` 提交分歧，例如 `{"reading":{"requestedFormat":"working","evidence":"写出每一步。"}}`。Whitescroll 先用 Lean 检查格式，再让模型根据原文独立确认。只有两次解读一致，才会按原参数重新计算并复核。

即使算式通过复核，系统也会独立核对原文要求的展示形式。如果没有可用格式，可将 `requestedFormat` 设为 `unavailable`，并提供原文依据。选择只显示答案时，聊天、绘图和课堂都隐藏中间算式。直接调用 `calculate` 仍可取得计算步骤。

需要标注单位时，在 `args.unit` 中填写完整的标签，最多 12 个字符。复合单位须保留分母，例如 `"千米/小时"`。这个字段只标注结果，不会换算数值。

如果模型生成的计算请求缺少 `args.unit`，且显示格式允许标注单位，调用 `validate_statement` 时须同时给出四项判断和题目所要求的单位。例如 `{"reading":{"resultUnit":"千克","goal":"match","givens":"match","conditions":"match","units":"match","evidence":"总质量是多少千克？"}}`。无单位时填 `""`，无法确定时返回 `{"reading":{"status":"unclear"}}`。Whitescroll 核对原文后，会用补全的单位重新调用 `calculate`，再次独立核验通过后才显示结果。

### 流向图和状态对比

用 `validate_relations` 复核流向图时，先说明分流和汇合的位置。例如 `{"reading":{"flowTopology":{"inlet":"splitAfterSource","outlet":"mergeAtSink"}}}` 表示离开源头后才分流，各支路直接抵达终点。用 [`flowStops` 和 `flowSections`](mcp.md) 核对独立节点和连接顺序。对象的内部 ID 留在本地。

用两次 [`validate_relations` 调用](mcp.md) 分别核对实际归属和绘图要求。例如，`{"reading":{"flowOwnership":"individual","kind":"segment","evidence":"每条支路各有一根管道"}}` 表示管道各自独立，`{"reading":{"flowDisplay":"showPart","evidence":"标明每根管道的名称"}}` 表示需要单独标注。两次调用分别引用请求原文。

调用 `measure_study` 时，使用 `study_reading`，保留原始 `study`，将 `target` 设为开关标识。用 `"open":true` 预览断开，用 `"open":false` 预览闭合。只读原状态时，省略 `open` 和 `value`。参见[开关对比示例](mcp.md#switch-comparisons)。

查看[两个物体的位置与时间关系图](mcp.md#position-and-time)时，将原始 `trajectories` 数据传给 `measure_study`。只读时将 `target` 设为 `pair`。预览时用 `v0` 或 `v1` 选择物体，并用 `value` 指定新速率。聊天中，模型会先通过 `validate_operands` 独立列出所有要求的改动。只有目标与选区一致且仅改一项时，才会显示对比。

### 物理计算、输出选择和引导课

已知电阻的电流和阻值，用 `lean_library` 的 `ohm_ir`。已知电压和阻值，用 `ohm_vr`。已知电压和电流的正值，用 `ohm_vi`。这三种运算都会给出剩余的物理量和功率。已知电源电压、需要按顺序核对各电阻分压时，用 `solve_science` 的 `series_dc`。

[公式有多个结果时](mcp.md#lean-subject-library)，在 `validate_operands` 和 `validate_statement` 的两次独立解读中都加上 `outputs`，按题目要求的顺序列出所求量的符号。例如，`"outputs":["U"]` 表示只取 `ohm_ir` 的电压结果。两次解读的符号及顺序须一致。直接调用公式库仍会返回所有读数。

匀加速直线运动可用 `solve_science`，传入 `{"op":"motion_1d","title":"运动","args":{"initialMps":7,"accelerationMps2":-2,"seconds":5}}`。工具同时返回末速度和位移。若只求末速度，两次解读都应选择 `"outputs":["v"]`。测量课页会把这个选择保存在 `study` 中。将完整的 `study` 传给 `measure_study`，即可在修改初始条件后继续比较同一物理量。

缺少必要条件时，模型可以通过 `validate_response` 提交追问和题目原文片段。程序核对引文后才显示追问。模型仍可能读错题意，请对照题目复查已知量和所求量。

普通引导课无需开启 SVG 或配图也可以调用计算工具。调用 `generate_lesson` 时，设置 `guided: true` 和 `sceneVersion: 1`。模型只提交计算操作和已知量，程序用同一次工具调用的结果生成计算步骤、例题和测验答案。纯概念页可以引用题目中的数字。工具失败时停止生成该页。
