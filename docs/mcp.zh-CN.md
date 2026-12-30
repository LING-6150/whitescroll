# WhiteScroll MCP 调用示例

[中文首页](../README.zh-CN.md) · [使用指南](guide.zh-CN.md) · [Lean 操作索引](lean-operations.md) · [MCP reference](mcp.md)

在仓库根目录运行 `python -B -m src.mcp tools` 查看工具列表，或在命令后加上工具名查看参数。下方的 JSON 示例对应 `tools/call` 中的 `arguments`。完整请求格式见[客户端设置](mcp.md#setup)和[协议示例](mcp.md#protocol-examples)。

[课程](#课程与追问) · [算术](#算术与单位) · [图表](#图表与坐标) · [物理](#物理与测量) · [概率与统计](#概率与统计) · [标注与关系](#标注与关系) · [独立复核](#独立复核)

## 课程与追问

调用 [MCP 课程工具](mcp.md#lessons-and-follow-ups) 时，`plan_outline`、`generate_lesson` 和 `ask_tutor` 共用同一个 `topic`。主题最多可包含 600 个 Unicode 码点，保留原文空格。用 `plan_outline` 生成提纲时，可以传入以下参数。

```json
{"topic":"地图怎样表示弯曲的小路？","level":"Beginner"}
```

普通引导课无需开启 SVG 或配图也可以调用计算工具。调用 `generate_lesson` 时，设置 `guided: true` 和 `sceneVersion: 1`。模型只提交计算操作和已知量，程序用同一次工具调用的结果生成计算步骤、例题和测验答案。纯概念页可以引用题目中的数字。工具失败时停止生成该页。

续课时，按播放顺序传入 `stepHistory`，保留原始步骤编号和累计笔画数。每条公开提示最多包含 210 个 Unicode 码点。不要传入答案或后续页面。引导式非 SVG 课程还要在 `priorQuestions` 中按顺序提供每个已完成页面的公开测验题。详见[课程历史](mcp.md#lesson-history)。

## 定理讲解

自动绘图和白板聊天可调用 `explain_theorem`。客户端可读取 `whitescroll://schema/theorem-explanation`，提交 `op` 为 `theorem_explanation` 的对象，另附 `title`（最多 110 个字符）和 `args`。工具根据提交的内容排版，不查询定理。

`args` 中的 `language` 选择 `zh` 或 `en`。用 `hypotheses` 说明对象与条件，`conclusion` 陈述结论，`intuition` 解释直观原因，`example` 举例，`scope` 指出适用范围或未解决的问题。每项最多 210 个字符。

已证明的定理用 `status` 值 `theorem` 和 `proofSketch` 数组。未解决的猜想用 `conjecture` 和 `progress` 数组。数组按顺序列出两到三步，每步包含单独的 `idea`（最多 65 个字符，不能重复）和 `why`（最多 240 个字符）。返回的 `board` 含六张卡片，`answer` 展开每一步的理由。结构检查不能核实数学内容或证明状态，结果始终包含 `verified: false`。线性命题的形式化证明请用 `formalize_linear`。

若用户给出了前提并询问可推出什么，使用 `conditional` 和 `deduction` 数组。把给定结果及其条件写入 `hypotheses`，推论写入 `conclusion`，用两到三步解释推理过程，在 `scope` 中说明仍不能确定的内容。这种讲解不核实前提本身。讨论界限、不等式和端点属于逻辑推理，代入具体数值求解仍须调用计算工具。

模型生成讲解后，系统还会调用 `validate_statement` 独立复核。复核者须确认讲解类型和所需语言，并用原文摘录标明依据。目标、命题、推理、例子和适用范围五项都须通过。直接调用 `explain_theorem` 不会触发模型复核。

## 算术与单位

需要多个结果时，调用 `calculate` 并按顺序填写 [`args.results`](mcp.md#arithmetic-and-plots)。

```json
{
  "op": "calculate",
  "title": "长度",
  "args": {
    "steps": [
      {
        "kind": "add",
        "left": 35,
        "right": 45
      },
      {
        "kind": "multiply",
        "left": "r1",
        "right": 2
      }
    ],
    "results": [
      {
        "step": "r1",
        "name": "单边",
        "unit": "cm"
      },
      {
        "step": "r2",
        "name": "双边合计",
        "unit": "cm"
      }
    ]
  }
}
```

第一步得到单边长度 80 cm，第二步引用第一步的结果，得到双边合计 160 cm。请分别填写两个结果的单位。

需要标注单位时，在 `args.unit` 中填写完整的标签，最多 12 个字符。复合单位须保留分母，例如 `"千米/小时"`。这个字段只标注结果，不会换算数值。

用 MCP 调用 `calculate` 时，可以把 `args.format` 设为 `grid_zh`，用一次乘法画出带标注的方格图。第一个因数为行数，第二个为列数。工具返回运算步骤、结果和可编辑的图形。要用中文数字显示结果，选 `words_zh`。只需要数值时选 `value`，需要保留单位时选 `quantity`。

要用实心圆点逐个表示物品，可调用 `calculate`。

```json
{"op":"calculate","title":"点阵","args":{"format":"dots_zh","steps":[{"kind":"multiply","left":4,"right":6}]}}
```

图中有 4 行，每行 6 个可单独编辑的点。

把 `args.format` 设为 `diagram` 可以逐行画出计算过程。每行显示两个操作数、运算符和指向结果的箭头，最后一行保留单位。调用 `validate_component` 时，用 `captionRoles` 确认遗漏的文字归属，用 `explanation` 标明哪些可见文字回答了用户的说明要求。

需要指定单位和小数位数时，先检查该操作是否支持 [`args.report`](mcp.md#worksheet-units-and-precision)。以下参数用于 `lean_library`。

```json
{
  "op": "vector_magnitude",
  "title": "位移",
  "args": {
    "x": 2,
    "y": 3,
    "report": {
      "lengthUnit": "cm",
      "rounding": [
        {
          "symbol": "r",
          "places": 2
        }
      ]
    }
  }
}
```

结果同时显示精确值和近似值 `r = √(13) cm ≈ 3.61 cm`。

## 图表与坐标

要[画直线并显示计算过程](mcp.md#straight-line-graphs)，调用 `render_algebra`，把 `op` 设为 `linear_plot`。传入题目中的两个点，或初始值和带正负号的变化率。工具会推导解析式、标注指定的交点，还能核对在闭区间内首次达到指定条件的时刻。

要在[坐标图上显示计算过程](mcp.md#cartesian-working)，调用 `render_geometry`，把 `op` 设为 `plane`，并在 `args.work` 中指定计算任务。工具可以根据已知点计算线段长度和三角形面积，也可以在闭区间上求二次函数的最值和零点。图中的步骤与文字答案使用同一组计算结果。

用 `render_plot` 绘制变化率图时，传入原始数据，在 `args` 中设置 `"change":{"kind":"percent","unit":""}`，用 `yLabel` 标明计量单位。图中同时显示带正负号的变化量和变化率。起始值为零时，仍显示变化量，并标明变化率无定义。只要求作图时省略 `change`。

调用 `render_plot`，求整段折线的净变化量和平均变化率。

```json
{
  "op": "chart",
  "title": "水位",
  "args": {
    "type": "line",
    "points": [
      [2,5],
      [4,5],
      [8,14]
    ],
    "work": {
      "queries": ["netChange","averageRate"],
      "language": "zh",
      "xUnit": "h",
      "yUnit": "cm"
    }
  }
}
```

水位在 6 h 内升高了 9 cm，全程平均变化率为 1.5 cm/h，包含水位保持不变的时段。若要求每一段的斜率，请用 `rates`。若还要求起点或终点的纵坐标，请添加 `initialValue` 或 `finalValue`，即使它恰好也是最小值或最大值。

## 物理与测量

已知电阻的电流和阻值，用 `lean_library` 的 `ohm_ir`。已知电压和阻值，用 `ohm_vr`。已知电压和电流的正值，用 `ohm_vi`。这三种运算都会给出剩余的物理量和功率。已知电源电压、需要按顺序核对各电阻分压时，用 `solve_science` 的 `series_dc`。如果每条并联支路上只有一个电阻，可按下例调用 `solve_science`。

```json
{"op":"parallel_dc","title":"支路电流","args":{"volts":12,"ohms":[4,6,6]}}
```

结果依次为 3 A、2 A 和 2 A，干路总电流为 7 A。电源电压应为正值（伏），按顺序传入二至六个正电阻值（欧姆）。

[公式有多个结果时](mcp.md#lean-subject-library)，在 `validate_operands` 和 `validate_statement` 的两次独立解读中都加上 `outputs`，按题目要求的顺序列出所求量的符号。例如，`"outputs":["U"]` 表示只取 `ohm_ir` 的电压结果。两次解读的符号及顺序须一致。直接调用公式库仍会返回所有读数。

对匀加速直线运动，调用 `solve_science`。

```json
{"op":"motion_1d","title":"运动","args":{"initialMps":7,"accelerationMps2":-2,"seconds":5}}
```

工具同时返回末速度和位移。若只求末速度，两次解读都应选择 `"outputs":["v"]`。测量课页会把这个选择保存在 `study` 中。将完整的 `study` 传给 `measure_study`，即可在修改初始条件后继续比较同一物理量。

调用 `measure_study` 时，使用 `study_reading`，保留原始 `study`，将 `target` 设为开关标识。用 `"open":true` 预览断开，用 `"open":false` 预览闭合。只读原状态时，省略 `open` 和 `value`。参见[开关对比示例](mcp.md#switch-comparisons)。

查看[两个物体的位置与时间关系图](mcp.md#position-and-time)时，将原始 `trajectories` 数据传给 `measure_study`。只读时将 `target` 设为 `pair`。预览时用 `v0` 或 `v1` 选择物体，并用 `value` 指定新速率。聊天中，模型会先通过 `validate_operands` 独立列出所有要求的改动。只有目标与选区一致且仅改一项时，才会显示对比。

调用 `render_shadow` 时，按光线传播方向给出光源、遮挡物和接收面的名称。球形接收面的示意图可用 `receiverSize` 表示它相对遮挡物更小（`smaller`）、更大（`larger`）或大小未知（`unspecified`）。未给尺寸时，图中会注明“非按比例”。要按比例绘制，请在 `geometry` 中给出全部五个尺寸，省略 `receiverSize`。详见[投影示意图](mcp.md#shadow-diagrams)。

## 概率与统计

[等概率抽取](mcp.md#uniform-draws)可调用 `solve_sampling`。

```json
{
  "op": "finite_draws",
  "title": "连续抽两次",
  "args": {
    "sizes": [4,2],
    "replacement": false,
    "events": [
      {
        "name": "各抽一个",
        "sequence": [1,2],
        "order": "any",
        "complement": false
      }
    ]
  }
}
```

两组各抽一个且顺序不限的概率为 8/15。把顺序改为 `"order":"fixed"`，只计算先抽第 1 组再抽第 2 组的情况，概率为 4/15。

从[连续整数编号](mcp.md#uniform-draws)中等可能地抽取一个号码时，可调用 `solve_sampling`。

```json
{
  "op": "integer_draw",
  "title": "中奖号码",
  "args": {
    "first": 5,
    "last": 16,
    "conditions": [
      {
        "kind": "remainder",
        "divisor": 3,
        "remainder": 0
      },
      {
        "kind": "ending",
        "digits": "6"
      }
    ],
    "match": "any",
    "language": "zh"
  }
}
```

号码 6 同时满足两个条件，只计一次。中奖号码为 6、9、12、15 和 16，中奖概率为 5/12。

要[给读数排序并计算统计量](mcp.md#calculations-on-measurements)，可调用 `solve_science`。

```json
{
  "op": "statistics",
  "title": "长度",
  "args": {
    "values": [5,2,2,7],
    "work": {
      "queries": ["ascending","median","range"],
      "language": "zh",
      "xUnit": "",
      "yUnit": "cm"
    }
  }
}
```

按原顺序保留所有读数，包括重复值。用 `render_plot` 画图或用 `render_geometry` 绘制实测值的条形图时，也可传入同样的 `work` 对象。

## 标注与关系

做[文本标注](mcp.md#annotation-spans-and-references)时，调用 `compose_board`，将 `op` 设为 `annotate`。同一个词每出现一次都要分配独立的 ID。用 [`validate_text_marks`](mcp.md#text-marks-and-quotations) 提交独立解读时，可以用字符位置指定每一处。

使用 `validate_component` 的 `spatialOrder` 确认严格相对位置。`x` 轴先列左侧物体，`y` 轴先列上方物体。中心对齐要求单独写在 `alignments` 中。

调用 [`validate_sketch`](mcp.md#sketch-objects-and-pointers) 时，每个物体用一个 `mark` 标明主体，其余组成图形的编号放在 `parts` 中。图注与所属图形之间的指示箭头用 `pointer`，两个物体之间的箭头用 `arrow`。连接线编号单独填在 `via` 中。

### 流向图

用 `validate_relations` 复核流向图时，先说明分流和汇合的位置。

```json
{"reading":{"flowTopology":{"inlet":"splitAfterSource","outlet":"mergeAtSink"}}}
```

上例表示离开源头后才分流，各支路直接抵达终点。用 [`flowStops` 和 `flowSections`](mcp.md#networks-and-routes) 核对独立节点和连接顺序。对象的内部 ID 留在本地。

用两次 [`validate_relations` 调用](mcp.md#networks-and-routes)分别核对实际归属和绘图要求。第一次确认各条管道是否独立，第二次确认是否需要单独标注。两次调用分别引用请求原文。

```json
{"reading":{"flowOwnership":"individual","kind":"segment","evidence":"每条支路各有一根管道"}}
```

```json
{"reading":{"flowDisplay":"showPart","evidence":"标明每根管道的名称"}}
```

遇到压缩后的名称，可以调用 `validate_relations`，例如 `{"reading":{"flowCaption":"进水阀","evidence":"打开上方的进水阀"}}`。独立复核时仅提供原文和相邻节点，保留内部编号和草稿名称。几何条件与计算结果的检查见[复核示例](mcp.md#source-and-geometry-checks)。

## 独立复核

直接调用工具时，系统按规则核对传入的参数，跳过模型读题环节。以下示例说明模型在独立复核时如何使用 `validate_statement`。

### 格式和单位

计算的展示格式与要求不符时，复核方可调用 `validate_statement` 提交分歧，例如 `{"reading":{"requestedFormat":"working","evidence":"写出每一步。"}}`。WhiteScroll 先用 Lean 检查格式，再让模型根据原文独立确认。只有两次解读一致，才会按原参数重新计算并复核。

即使算式通过复核，系统也会独立核对原文要求的展示形式。如果没有可用格式，可将 `requestedFormat` 设为 `unavailable`，并提供原文依据。选择只显示答案时，聊天、绘图和课堂都隐藏中间算式。直接调用 `calculate` 仍可取得计算步骤。

如果模型生成的计算请求缺少 `args.unit`，且显示格式允许标注单位，调用 `validate_statement` 时须同时给出四项判断和题目所要求的单位。

```json
{
  "reading": {
    "resultUnit": "千克",
    "goal": "match",
    "givens": "match",
    "conditions": "match",
    "units": "match",
    "evidence": "总质量是多少千克？"
  }
}
```

无单位时填 `""`，无法确定时返回 `{"reading":{"status":"unclear"}}`。WhiteScroll 核对原文后，会用补全的单位重新调用 `calculate`，再次独立核验通过后才显示结果。

### 课程内容

复核引导式课堂时，调用 `validate_statement` 并提交 `claimChecks`。若请求中有 `inspect`，请结合本次提供的内容判断，只返回指定编号的结果，保留原编号。每组内容独立检查事实和适用范围。

```json
{
  "reading": {
    "claimChecks": [
      {
        "id": 1,
        "constraint": "反向作用占优时结果可变号。",
        "verdict": "match",
        "scope": "assumption"
      }
    ],
    "evidence": "比较两种作用。"
  }
}
```

这里的 `match` 和 `assumption` 表示基础事实无误，但结论缺少前提。只有每组都返回 `match` 和 `supported` 才能展示。

复习卡片先隐藏答案，单独核对口头提问和标题。问某个说法是否成立时，答案可以是否定的。问它为什么成立时，需要先验证这个前提。随后再复核整页内容。若改写后的讲解涉及单位换算，还要核对运算方向、单位和换算比的分子与分母。

缺少必要条件时，模型可以通过 `validate_response` 提交追问和题目原文片段。程序核对引文后才显示追问。模型仍可能读错题意，请对照题目复查已知量和所求量。

有关题目选项、篇幅限制和修改建议，见[课程复核示例](mcp.md#lesson-reviews)。
