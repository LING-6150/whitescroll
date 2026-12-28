# Whitescroll

**一款用 Lean 4 做验证的交互式 AI 白板。** 你可以随时打断讲解，追问一个词的用法，或改动图上的测量值。大语言模型（LLM）负责读题，Whitescroll 用 Lean 定义的规则核对模型标注了哪个词、计算时用了哪些数值、白板上显示了哪个结果。

[自然语言标注](#自然语言标注) · [物理计算](#物理计算) · [离线试玩](#离线试玩) · [接入模型](#接入模型自由追问) · [完整指南](docs/guide.md) · [English](README.md)

[![木块沿斜面上滑。学生画出摩擦力箭头，点击检查，看到正确的下坡方向。点击观看完整宣传片。](docs/whitescroll-trailer.gif)](docs/whitescroll-trailer.mp4)

*斜面和抛物线是内置课，电路问答使用预生成的 AI 回复。片中的 Calculated 验算标识来自预览版。* [看 30 秒宣传片](docs/whitescroll-trailer.mp4) · [中英对照文字版](docs/demo.md#whitescroll-trailer)

## Lean 如何核验模型的输入和输出

在[完整版](#接入模型自由追问)中，模型先提出工具调用方案。对于支持独立复核的任务，Whitescroll 会另行调用模型，让它在看不到候选答案的情况下重读原文，再用 [Lean 规则](src/lean/Guards.lean)比较两次解读。需要纠正时，系统会再次独立确认并复核改动。分歧仍未解决时，白板不会展示该结果。

### 自然语言标注

> 请在“她画了一幅画。”中分别标出两个“画”的词性。

第一个“画”是动词，第二个“画”是名词。Whitescroll 按原文中的位置区分这两个字。标记要分别落在**第 2 个字**和**第 6 个字**上，每个标签都要与该位置的独立复核结果一致。

如果模型把两处都标成“动词”，独立分类时却分别给出 `VERB` 和 `NOUN`，系统就会拒绝共用这个标签。[Lean 核对](src/lean/Annotation.lean)词性代码是否属于 [Linglib 词表](docs/lean-runtime.md#linglib-vocabularies)，并检查标签分组是否与分类一致。具体词性仍由模型根据上下文判断。

### 物理计算

> 一辆小车的初速度为 7 m/s，以 −2 m/s² 的恒定加速度行驶 5 s。只求这段时间内的位移。

1. 模型在看不到候选数值的情况下，独立提取**初速度、加速度和时间**。如果工具参数把 −2 m/s² 写成了 +2 m/s²，就无法通过比对。
2. `motion_1d` 同时算出末速度和位移。两次复核都必须**只选位移**。即使末速度 −3 m/s 算对了，也没有回答位移是多少。
3. 白板显示公式 `Δx = u t + a t² / 2` 和工具算出的结果 **Δx = 10 m**。[Lean 已证明](src/lean/Science.lean)，在加速度恒定的条件下，这个公式与工具按平均速度计算位移的公式等价。

这些检查能确认两次解读给出的结构化信息一致。模型仍可能两次都读错题意。[了解其他核验项目](#白板能核对什么)。

## 离线试玩

离线版包含两堂已保存的英文课，提供预先算好的对比结果。另有 **斜面摩擦力** 和 **配方法** 两堂内置课，支持部分中英文提问。自由追问、新建课程和语音朗读需要完整版。

在仓库根目录用 Python 3.11 或更高版本运行下面这条命令。无需安装额外依赖、下载模型或配置 API 密钥。

```sh
python -B -m src.trial
```

用桌面版 Chrome 打开 **`tmp/whitescroll-trial.html`**。如果你的命令是 `python3`，把上面的 `python` 换成 `python3`。首次打开也无需联网。

- **电流怎么变？** 选 **Examples → Series circuit**，点 **4 Ω**，选 **8**，再点 **Compare**。电流从 1 A 降到 0.75 A，两个电阻各分得 6 V。点 **Close** 返回原题。也可以在第一页跳到最后一步，等图画完整后进行对比，关闭后点 **Resume** 继续播放。
- **速度如何影响动能？** 在同一菜单选择 **Kinetic energy**，点 **v (m/s) = 4**，选 **6** 后对比。动能从 48 J 变为 108 J。窄屏下可用缩略图两侧的箭头查看其他标签。

界面和快捷提问为英文，也可以输入下面的中文例句。[离线试玩视频](docs/whitescroll.mp4)含可选中文字幕，另有[中英对照文字版](docs/demo.md#offline-demo)。

### 木块上滑时，摩擦力指向哪里？

1. 图中木块沿 30° 斜面下滑。等红色 **Friction** 标签出现，点它暂停讲解。试着问 `为什么摩擦力向下？`，白板会先纠正方向，再解释为什么摩擦力沿斜面向上。你也可以直接点 **Why this direction?**。
2. 点 **Switch to uphill**，或发送 `改成上滑`。从木块出发，沿斜面画一支箭头表示你预测的摩擦力方向，也可以直接选 **Uphill** 或 **Downhill**。
3. 点 **Check prediction**。如果你猜的是 **Uphill**，对比一下紫色虚线和红色箭头。木块上滑时，滑动摩擦力沿斜面向下。也可以取消后重试，选 **No friction**，看看摩擦系数在这里起什么作用。点 **Continue** 更新白板，再点 **Resume** 回放。此时点 **Undo** 可以恢复下滑的场景和原来的回答。

要从头再试，选 **Library → Resources → Ramp demo · No model**。同一菜单里的 **Friction on a ramp** 还能调整质量、重力加速度和摩擦系数。

### 配方时，为什么加了 4 又要减 4？

1. 点 **Try algebra**，或从 **Library → Resources → Complete the square** 新开一堂课。在第二行点 **+ 4**，发送 `这个 4 是怎么来的？` 或 `为什么不加 16？`。如果回答后 **Class chat** 仍然开着，点右上角的 **×（Back to lesson）** 返回课程笔记。再点 **− 4**，问 `为什么又要减 4？`。离线版支持和选中项相关的部分中英文问法，也可以点 **Why this term?** 快捷提问。一次项系数 −4 的一半是 −2，平方得 4。加上它能凑成完全平方，再减去它就保持了原式的值。
2. 点行标题，选 **Why this step?** 了解整步推导。回到课程笔记后，如果讲解已暂停，点 **Resume** 继续。点 **Replay** 旁的 **Line 2**，看下划线标出加、减的两个 4，右上角会显示它们如何抵消。原式 `y = x² − 4x + 3` 变成了 `y = (x − 2)² − 1`，顶点就在 (2, −1)。
3. 在课程笔记里点 **Explore graph**。手机上往下滚动到公式下方就能找到它。拖动顶点或调整 **h**、**k** 滑块。把顶点从 (2, −1) 移到 (−2, 3)，图下会显示向左 4 个单位、向上 4 个单位。看看公式是否变成 `y = (x + 2)² + 3`。也可以点参数旁的 **Write**，手写 −5 到 5 之间的整数，用 **Lasso** 连同负号一起圈选。核对识别结果，必要时从列表中改选，再点 **Confirm**。
4. 在 **Explore graph** 里点 **Predict vertex**。试着判断 `y = (x + 3)² − 2` 的顶点在哪里。选一个坐标，点 **Verify on graph** 看图验证。点 **Back to graph** 回到刚才编辑的图。
5. 点 **Save graph** 把图像保存在这堂课里。下次还能接着调，原题的推导和测验保持不变。点 **Try ramp** 可回到斜面课。

## 改白板，分享可编辑的课程

用 **Pen** 画批注，用 **Sticky note** 加便签。切回 **Select** 就能拖动对象、双击修改文字，或继续点选箭头和公式提问。要修改讲解和测验，点小节标题，选 **Edit lesson text**。配方课的引导提问依赖原来的三行公式，改动后若提问消失，可用 **Undo** 恢复。

浏览器会按站点保存课程，静态演示和完整版的课程库各自独立。换设备或清除站点数据前，请先备份。

1. 点 **Export → Save editable class**，下载整堂课的 `.whitescroll.json` 文件。
2. 在另一个浏览器或完整版里选 **Library → Import class**，核对标题和小节数，点 **Import copy**。原课保留，副本可以重新做预测或调整已保存的抛物线。

**分享前请检查笔记和答案。** 文件包含所有小节、讲解、测验答案、便签、笔迹、已完成的图片和图表源数据。请检查每张图片。擦掉图上的标记后，数据点和标签仍可能保留，可在完整版的 **Edit graph data** 里核对。文件不含聊天记录、对追问的回答及其配图、预测结果、撤销历史、机器设置或密钥。旧版课程里已和回答分离的图形可能仍在白板上，请一并检查。

课程文件最多包含 64 个小节、2,000 个对象，嵌入的 PNG 图片也计入 2 MiB 上限。导出前请完成课程生成，恢复缺失的教学小节，补齐或移除未完成的图片。火山岛示例只分享已完成的小节，不包含后续生成计划。导入副本需要浏览器有足够的存储空间。

只需当前白板的图片时，选 **Export → PNG image** 或 **SVG vector**，注意图片会保留板上可见的问答和批注。

[搭建静态试玩站](docs/guide.md#try-the-static-demo) · [生成更小的单文件](docs/guide.md#share-a-single-offline-file)

## 接入模型，自由追问

在完整版中，按住 Shift 依次点选一段独立文字或便签和一张参照卡，选择 **Edit**，说明要把文字移到卡片的哪一侧。虚线框表示原位置，实线框表示新位置。[确认移动](docs/guide.md#draw-and-edit)后，参照卡和文字内容保持不变。这个操作与 MCP 客户端共用 `wb_place_relative`。

完整版支持自由提问、生成课程、[本地语音](docs/guide.md#take-a-class)和 MCP。先检查 [machine.json](machine.json) 里的 Windows 示例路径。没有安装 Krea2 时，将 `krea2.enabled` 设为 `false`，否则检查时会提示缺少文件。如果服务已在运行，请先停止服务再改配置。

先用白板或接入云端模型时，在项目根目录执行以下命令，跳过本地 Qwen。

```sh
python -B -m src.server check --no-model
python -B -m src.server --no-model
```

在 Windows PowerShell 里也可依次运行 `.\run.cmd check --no-model` 和 `.\run.cmd --no-model`。打开终端显示的地址，默认是[本机白板](http://127.0.0.1:8787/)。按 Ctrl+C 停止服务。 使用 `check --no-model` 时会跳过本地模型和图像生成硬件检查。如果没有可用的图像服务，新建课程时会默认关闭自动配图。

- **云端模型**　点 **Chat** 旁的模型名，进入 **Model settings → Instruction model**，选择可用的服务，填写 API 密钥或使用已登录的 Codex CLI，点 **Apply**。服务商会收到问题和相关课堂上下文，可能产生费用。详见[模型设置](docs/guide.md#model-settings)和[密钥管理](docs/guide.md#save-api-keys-with-a-master-password)。
- **本地 Qwen**　仓库不含模型权重或 llama.cpp。先停服，再按[机器配置](docs/guide.md#machine-settings)填写本机路径。在 Windows PowerShell 运行 `.\run.cmd check`，检查通过后运行 `.\run.cmd`。默认优先使用已转换的 27B Q4，缺少时回退到 Q8。详见[本地运行环境](docs/guide.md#local-runtime)。

接好教学模型后，点 **New class**，选择难度，关闭配图，试试另一道题。

> 一辆质量为 3 kg 的小车以 5 m/s 的速度行驶。解释速度如何影响动能，并算出动能是多少焦耳。

点 **Replay** 看板书逐步展开，或配置好 [Kokoro](docs/guide.md#take-a-class) 后点 **Listen** 听讲解。点选图上的标签再提问，模型就能知道你指的是哪一处。点 **Resume** 会从刚才打断的那句话开始重读。

想用现成的课验证实时问答，选 **Library → Resources → Friction on a ramp → Create lesson**，点 **Friction**，输入 `如果木块质量加倍，摩擦力的大小和方向分别会怎么变？`。看回答旁是否出现 **Tutor · Model**。即使接了模型，**Ramp demo · No model** 和 **Why this direction?** 快捷提问仍使用本地规则。

更多操作见英文文档中的[白板编辑与快捷键](docs/guide.md#draw-and-edit)、[课程分享](docs/guide.md#share-an-editable-class)、[白板布局检查](docs/layout-audit.md)、[MCP 客户端示例](docs/mcp.md)、[开发检查](docs/guide.md#development-and-checks)和[设计与实测](RESEARCH.md)。

要全程留在本机，请使用本地 Qwen，关闭云端配图或使用本地 Krea2。即使教学模型在本机，选择云端配图也会发送场景描述。

## 白板能核对什么

| 任务 | 核验规则 |
| --- | --- |
| [文本标注](docs/mcp.md#text-annotations) | 括号可以嵌套，但不能跨行。说话人的箭头必须从指定的说话人指向引文开头。 |
| [计算与课程](docs/lean-runtime.md#guard-audit) | 复核时要确认目标、已知量、条件和单位。引导课中的计算例题和测验答案采用同一次工具调用的结果。 |
| [电路对比](docs/mcp.md#switch-comparisons) | 改动一个开关时，其他开关必须保持原来的状态。 |
| [有向图](docs/mcp.md#networks-and-routes) | 重复的有向边会被拒绝。只有启用相应检查时，系统才会核对是否缺少分支。 |
| [图表](docs/lean-runtime.md#checked-charts-and-axis-crossings) | 初始值为零时，图中须注明百分比变化无定义。 |
| [线性命题证明](docs/lean-runtime.md#linear-theorems) | 两次解读中的数域、变量、假设和结论须一致。只有原生 Lean 证明了形式化命题，Draw 或 Chat 才会将其标为已验证。 |

[学科库](docs/mcp.md#python-subject-library)包含 84 个精确运算和 36 个浮点运算。两类运算都按 Lean 定义的规则检查输入约束。**普通讲解和浮点近似值没有形式化证明。** [试试一个正常输入和一个被拒绝的输入](docs/mcp.md#check-an-input-boundary)。

## Lean 运行时

[Lean 运行时](docs/lean-runtime.md#choose-a-backend)默认从 PATH 查找 Lean，也可以在 `paths.lean` 或 `WHITESCROLL_LEAN` 中指定 Lean 4.22.0 可执行文件。启动检查显示 `"lean": "lean"` 时使用原生 Lean，显示 `"lean": "generated"` 时使用由 Lean 生成的本地规则。只有原生 Lean 能核验新的证明。

调用 [MCP 课程工具](docs/mcp.md) 时，`plan_outline`、`generate_lesson` 和 `ask_tutor` 共用同一个 `topic`。主题最多可包含 600 个 Unicode 码点，保留原文空格。生成提纲时可以传入 `{"topic":"地图怎样表示弯曲的小路？","level":"Beginner"}`。

直接调用 MCP 工具时，系统按相同的规则检查传入的参数，跳过模型读题环节。做[文本标注](docs/mcp.md#annotation-spans-and-references)时，调用 `compose_board`，将 `op` 设为 `annotate`。同一个词每出现一次都要分配独立的 ID。用 [`validate_text_marks`](docs/mcp.md#text-marks-and-quotations) 提交独立解读时，可以用字符位置指定每一处。

需要多个结果时，调用 `calculate` 并按顺序填写 [`args.results`](docs/mcp.md#arithmetic-and-plots)。例如，`{"op":"calculate","title":"长度","args":{"steps":[{"kind":"add","left":35,"right":45},{"kind":"multiply","left":"r1","right":2}],"results":[{"step":"r1","name":"单边","unit":"cm"},{"step":"r2","name":"双边合计","unit":"cm"}]}}` 会返回 80 cm 和 160 cm。每项单独填写单位，数值由工具计算。

要[画直线并显示计算过程](docs/mcp.md#straight-line-graphs)，调用 `render_algebra`，把 `op` 设为 `linear_plot`。传入题目中的两个点，或初始值和带正负号的变化率。工具会推导解析式、标注指定的交点，还能核对在闭区间内首次达到指定条件的时刻。

要在[坐标图上显示计算过程](docs/mcp.md#cartesian-working)，调用 `render_geometry`，把 `op` 设为 `plane`，并在 `args.work` 中指定计算任务。工具可以根据已知点计算线段长度和三角形面积，也可以在闭区间上求二次函数的最值和零点。图中的步骤与文字答案使用同一组计算结果。

用 MCP 调用 `calculate` 时，可以把 `args.format` 设为 `grid_zh`，用一次乘法画出带标注的方格图。第一个因数为行数，第二个为列数。工具返回运算步骤、结果和可编辑的图形。要用中文数字显示结果，选 `words_zh`。只需要数值时选 `value`，需要保留单位时选 `quantity`。

把 `args.format` 设为 `diagram` 可以逐行画出计算过程。每行显示两个操作数、运算符和指向结果的箭头，最后一行保留单位。调用 `validate_component` 时，用 `captionRoles` 确认遗漏的文字归属，用 `explanation` 标明哪些可见文字回答了用户的说明要求。

要用实心圆点逐个表示物品，可调用 `calculate` 并传入 `{"op":"calculate","title":"点阵","args":{"format":"dots_zh","steps":[{"kind":"multiply","left":4,"right":6}]}}`。图中有 4 行，每行 6 个可单独编辑的点。用 `render_plot` 绘制变化率图时，传入原始数据，在 `args` 中设置 `"change":{"kind":"percent","unit":""}`，用 `yLabel` 标明计量单位。图中同时显示带正负号的变化量和变化率。起始值为零时，仍显示变化量，并标明变化率无定义。只要求作图时省略 `change`。

用 `validate_relations` 复核流向图时，先说明分流和汇合的位置。例如 `{"reading":{"flowTopology":{"inlet":"splitAfterSource","outlet":"mergeAtSink"}}}` 表示离开源头后才分流，各支路直接抵达终点。用 [`flowStops` 和 `flowSections`](docs/mcp.md) 核对独立节点和连接顺序。对象的内部 ID 留在本地。

用两次 [`validate_relations` 调用](docs/mcp.md) 分别核对实际归属和绘图要求。例如，`{"reading":{"flowOwnership":"individual","kind":"segment","evidence":"每条支路各有一根管道"}}` 表示管道各自独立，`{"reading":{"flowDisplay":"showPart","evidence":"标明每根管道的名称"}}` 表示需要单独标注。两次调用分别引用请求原文。

遇到压缩后的名称，可以调用 `validate_relations`，例如 `{"reading":{"flowCaption":"进水阀","evidence":"打开上方的进水阀"}}`。独立复核时仅提供原文和相邻节点，保留内部编号和草稿名称。几何条件与计算结果的检查见[复核示例](docs/mcp.md#source-and-geometry-checks)。

已知电阻的电流和阻值，用 `lean_library` 的 `ohm_ir`。已知电压和阻值，用 `ohm_vr`。已知电压和电流的正值，用 `ohm_vi`。这三种运算都会给出剩余的物理量和功率。已知电源电压、需要按顺序核对各电阻分压时，用 `solve_science` 的 `series_dc`。如果每条并联支路上只有一个电阻，可向同一工具传入 `{"op":"parallel_dc","title":"支路电流","args":{"volts":12,"ohms":[4,6,6]}}`。结果依次为 3 A、2 A 和 2 A，干路总电流为 7 A。电源电压应为正值（伏），按顺序传入二至六个正电阻值（欧姆）。

使用 `validate_component` 的 `spatialOrder` 确认严格相对位置。`x` 轴先列左侧物体，`y` 轴先列上方物体。中心对齐要求单独写在 `alignments` 中。

调用 [`validate_sketch`](docs/mcp.md#sketch-objects-and-pointers) 时，每个物体用一个 `mark` 标明主体，其余组成图形的编号放在 `parts` 中。图注与所属图形之间的指示箭头用 `pointer`，两个物体之间的箭头用 `arrow`。连接线编号单独填在 `via` 中。

计算的展示格式与要求不符时，复核方可调用 `validate_statement` 提交分歧，例如 `{"reading":{"requestedFormat":"working","evidence":"写出每一步。"}}`。Whitescroll 先用 Lean 检查格式，再让模型根据原文独立确认。只有两次解读一致，才会按原参数重新计算并复核。

即使算式通过复核，系统也会独立核对原文要求的展示形式。如果没有可用格式，可将 `requestedFormat` 设为 `unavailable`，并提供原文依据。选择只显示答案时，聊天、绘图和课堂都隐藏中间算式。直接调用 `calculate` 仍可取得计算步骤。

调用 `measure_study` 时，使用 `study_reading`，保留原始 `study`，将 `target` 设为开关标识。用 `"open":true` 预览断开，用 `"open":false` 预览闭合。只读原状态时，省略 `open` 和 `value`。参见[开关对比示例](docs/mcp.md#switch-comparisons)。

查看[两个物体的位置与时间关系图](docs/mcp.md#position-and-time)时，将原始 `trajectories` 数据传给 `measure_study`。只读时将 `target` 设为 `pair`。预览时用 `v0` 或 `v1` 选择物体，并用 `value` 指定新速率。聊天中，模型会先通过 `validate_operands` 独立列出所有要求的改动。只有目标与选区一致且仅改一项时，才会显示对比。

需要标注单位时，在 `args.unit` 中填写完整的标签，最多 12 个字符。复合单位须保留分母，例如 `"千米/小时"`。这个字段只标注结果，不会换算数值。

复核引导式课堂时，调用 `validate_statement` 并提交 `claimChecks`。若请求中有 `inspect`，请结合本次提供的内容判断，只返回指定编号的结果，保留原编号。每组内容独立检查事实和适用范围。例如 `{"reading":{"claimChecks":[{"id":1,"constraint":"反向作用占优时结果可变号。","verdict":"match","scope":"assumption"}],"evidence":"比较两种作用。"}}` 表示基础事实无误，但结论缺少前提。只有每组都返回 `match` 和 `supported` 才能展示。

复习卡片先隐藏答案，单独核对口头提问和标题。问某个说法是否成立时，答案可以是否定的。问它为什么成立时，需要先验证这个前提。随后再复核整页内容。若改写后的讲解涉及单位换算，还要核对运算方向、单位和换算比的分子与分母。

如果模型生成的计算请求缺少 `args.unit`，且显示格式允许标注单位，调用 `validate_statement` 时须同时给出四项判断和题目所要求的单位。例如 `{"reading":{"resultUnit":"千克","goal":"match","givens":"match","conditions":"match","units":"match","evidence":"总质量是多少千克？"}}`。无单位时填 `""`，无法确定时返回 `{"reading":{"status":"unclear"}}`。Whitescroll 核对原文后，会用补全的单位重新调用 `calculate`，再次独立核验通过后才显示结果。

需要指定单位和小数位数时，先检查该操作是否支持 [`args.report`](docs/mcp.md#worksheet-units-and-precision)。例如，调用 `lean_library` 时传入 `{"op":"vector_magnitude","title":"位移","args":{"x":2,"y":3,"report":{"lengthUnit":"cm","rounding":[{"symbol":"r","places":2}]}}}`，结果会同时显示精确值和近似值 `r = √(13) cm ≈ 3.61 cm`。

[等概率抽取](docs/mcp.md#uniform-draws)可调用 `solve_sampling`，传入 `{"op":"finite_draws","title":"连续抽两次","args":{"sizes":[4,2],"replacement":false,"events":[{"name":"各抽一个","sequence":[1,2],"order":"any","complement":false}]}}`。两组各抽一个且顺序不限的概率为 8/15。把顺序改为 `"order":"fixed"`，只计算先抽第 1 组再抽第 2 组的情况，概率为 4/15。

从[连续整数编号](docs/mcp.md#uniform-draws)中等可能地抽取一个号码时，可调用 `solve_sampling`，传入 `{"op":"integer_draw","title":"中奖号码","args":{"first":5,"last":16,"conditions":[{"kind":"remainder","divisor":3,"remainder":0},{"kind":"ending","digits":"6"}],"match":"any","language":"zh"}}`。号码 6 同时满足两个条件，只计一次。中奖号码为 6、9、12、15 和 16，中奖概率为 5/12。

要求整段折线的净变化量和平均变化率，可调用 `render_plot` 并传入 `{"op":"chart","title":"水位","args":{"type":"line","points":[[2,5],[4,5],[8,14]],"work":{"queries":["netChange","averageRate"],"language":"zh","xUnit":"h","yUnit":"cm"}}}`。水位在 6 h 内升高了 9 cm，全程平均变化率为 1.5 cm/h，包含水位保持不变的时段。若要求每一段的斜率，请用 `rates`。若还要求起点或终点的纵坐标，请添加 `initialValue` 或 `finalValue`，即使它恰好也是最小值或最大值。

要[给读数排序并计算统计量](docs/mcp.md#calculations-on-measurements)，可调用 `solve_science`，传入 `{"op":"statistics","title":"长度","args":{"values":[5,2,2,7],"work":{"queries":["ascending","median","range"],"language":"zh","xUnit":"","yUnit":"cm"}}}`。按原顺序保留所有读数，包括重复值。用 `render_plot` 画图或用 `render_geometry` 绘制实测值的条形图时，也可传入同样的 `work` 对象。

[公式有多个结果时](docs/mcp.md#lean-subject-library)，在 `validate_operands` 和 `validate_statement` 的两次独立解读中都加上 `outputs`，按题目要求的顺序列出所求量的符号。例如，`"outputs":["U"]` 表示只取 `ohm_ir` 的电压结果。两次解读的符号及顺序须一致。直接调用公式库仍会返回所有读数。

匀加速直线运动可用 `solve_science`，传入 `{"op":"motion_1d","title":"运动","args":{"initialMps":7,"accelerationMps2":-2,"seconds":5}}`。工具同时返回末速度和位移。若只求末速度，两次解读都应选择 `"outputs":["v"]`。测量课页会把这个选择保存在 `study` 中。将完整的 `study` 传给 `measure_study`，即可在修改初始条件后继续比较同一物理量。

缺少必要条件时，模型可以通过 `validate_response` 提交追问和题目原文片段。程序核对引文后才显示追问。模型仍可能读错题意，请对照题目复查已知量和所求量。

普通引导课无需开启 SVG 或配图也可以调用计算工具。调用 `generate_lesson` 时，设置 `guided: true` 和 `sceneVersion: 1`。模型只提交计算操作和已知量，程序用同一次工具调用的结果生成计算步骤、例题和测验答案。纯概念页可以引用题目中的数字。工具失败时停止生成该页。

调用 `render_shadow` 时，按光线传播方向给出光源、遮挡物和接收面的名称。球形接收面的示意图可用 `receiverSize` 表示它相对遮挡物更小（`smaller`）、更大（`larger`）或大小未知（`unspecified`）。未给尺寸时，图中会注明“非按比例”。要按比例绘制，请在 `geometry` 中给出全部五个尺寸，省略 `receiverSize`。详见[投影示意图](docs/mcp.md#shadow-diagrams)。

## 许可证

Whitescroll 的原创代码、图标、矢量插画和课程模板采用 [MIT + No Capture 许可证（MITNC-1.1）](LICENSE)。该许可证允许查看源码和商业使用，具体排除条款见第 2 节。录屏、模型生成内容和外部工具的使用条件见[授权范围与第三方材料](THIRD_PARTY.md)。
