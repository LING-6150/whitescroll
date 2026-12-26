# Whitescroll

**一堂随时可以打断的 AI 白板课。** AI 边画电路图，边讲两个电阻如何分压。点一下图上的 **4 Ω**，问「为什么这里是 4 V？」看完回答，点 **Resume**，从刚才打断的那句话重新听。

[看 30 秒宣传片](docs/whitescroll-trailer.mp4) · [离线试玩](#离线试玩) · [接入模型](#接入模型自由追问) · [完整指南](docs/guide.md) · [English](README.md)

[![木块沿斜面上滑。学生画出摩擦力箭头，点击检查，看到正确的下坡方向。点击观看完整宣传片。](docs/whitescroll-trailer.gif)](docs/whitescroll-trailer.mp4)

*斜面和抛物线是内置课，电路问答使用预生成的 AI 回复。片中的 Calculated 验算标识来自预览版。* [中英对照文字版](docs/demo.md#whitescroll-trailer)

## 离线试玩

离线版提供 **斜面摩擦力** 和 **配方法** 两堂互动课，使用内置的中英文回答。试玩不含视频中的电路课，也不支持和 AI 自由对话。

在仓库根目录用 Python 3.11 或更高版本运行下面这条命令。无需安装额外依赖、下载模型或配置 API 密钥。

```sh
python -B -m src.trial
```

用桌面版 Chrome 打开 **`tmp/whitescroll-trial.html`**。如果你的命令是 `python3`，把上面的 `python` 换成 `python3`。首次打开也无需联网。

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

完整版支持自由提问、生成课程、[本地语音](docs/guide.md#take-a-class)和 MCP。先检查 [machine.json](machine.json) 里的 Windows 示例路径。没有安装 Krea2 时，将 `krea2.enabled` 设为 `false`，否则检查时会提示缺少文件。如果服务已在运行，请先停止服务再改配置。

先用白板或接入云端模型时，在项目根目录执行以下命令，跳过本地 Qwen。

```sh
python -B -m src.server check --no-model
python -B -m src.server --no-model
```

在 Windows PowerShell 里也可依次运行 `.\run.cmd check --no-model` 和 `.\run.cmd --no-model`。打开终端显示的地址，默认是[本机白板](http://127.0.0.1:8787/)。按 Ctrl+C 停止服务。 使用 `check --no-model` 时会跳过本地模型和图像生成硬件检查。如果没有可用的图像服务，新建课程时会默认关闭自动配图。

- **云端模型**　点 **Chat** 旁的模型名，进入 **Model settings → Instruction model**，选择可用的服务，填写 API 密钥或使用已登录的 Codex CLI，点 **Apply**。服务商会收到问题和相关课堂上下文，可能产生费用。详见[模型设置](docs/guide.md#model-settings)和[密钥管理](docs/guide.md#save-api-keys-with-a-master-password)。
- **本地 Qwen**　仓库不含模型权重或 llama.cpp。先停服，再按[机器配置](docs/guide.md#machine-settings)填写本机路径。在 Windows PowerShell 运行 `.\run.cmd check`，检查通过后运行 `.\run.cmd`。默认优先使用已转换的 27B Q4，缺少时回退到 Q8。详见[本地运行环境](docs/guide.md#local-runtime)。

接好模型后，点 **New class**，输入主题并选择难度。想试试视频里的例子，可以问「在 12 V 串联电路中，为什么 8 Ω 电阻两端的电压是 4 Ω 电阻的两倍？」

点 **Replay** 看板书逐步展开，或配置好 [Kokoro](docs/guide.md#take-a-class) 后点 **Listen** 听讲解。点选图上的标签再提问，模型就能知道你指的是哪一处。点 **Resume** 会从刚才打断的那句话开始重读。

想用现成的课验证实时问答，选 **Library → Resources → Friction on a ramp → Create lesson**，点 **Friction**，输入 `如果木块质量加倍，摩擦力的大小和方向分别会怎么变？`。看回答旁是否出现 **Tutor · Model**。即使接了模型，**Ramp demo · No model** 和 **Why this direction?** 快捷提问仍使用本地规则。

更多操作见英文文档中的[白板编辑与快捷键](docs/guide.md#draw-and-edit)、[课程分享](docs/guide.md#share-an-editable-class)、[白板布局检查](docs/layout-audit.md)、[MCP 客户端示例](docs/mcp.md)、[开发检查](docs/guide.md#development-and-checks)和[设计与实测](RESEARCH.md)。

## Lean 运行时

用 MCP 调用 `calculate` 时，可以把 `args.format` 设为 `grid_zh`，用一次乘法画出带标注的方格图。第一个因数为行数，第二个为列数。工具返回运算步骤、结果和可编辑的图形。要用中文数字显示结果，选 `words_zh`。只需要数值时选 `value`，需要保留单位时选 `quantity`。

已知电阻的电流和阻值，用 `lean_library` 的 `ohm_ir`。已知电压和阻值，用 `ohm_vr`。已知电压和电流的正值，用 `ohm_vi`。这三种运算都会给出剩余的物理量和功率。已知电源电压、需要按顺序核对各电阻分压时，用 `solve_science` 的 `series_dc`。

[公式有多个结果时](docs/mcp.md#lean-subject-library)，在 `validate_operands` 和 `validate_statement` 的两次独立解读中都加上 `outputs`，按题目要求的顺序列出所求量的符号。例如，`"outputs":["U"]` 表示只取 `ohm_ir` 的电压结果。两次解读的符号及顺序须一致。直接调用公式库仍会返回所有读数。

缺少必要条件时，模型可以通过 `validate_response` 提交追问和题目原文片段。程序核对引文后才显示追问。模型仍可能读错题意，请对照题目复查已知量和所求量。

[Lean 运行时](docs/lean-runtime.md) 负责各学科的结构化计算及校验。默认从 PATH 查找 Lean，也可以在 `paths.lean` 或 `WHITESCROLL_LEAN` 中指定 Lean 4.22.0 可执行文件。通过 `run.cmd check` 查看当前后端。未安装 Lean 时，自动模式使用随项目提供的本地规则。

普通引导课无需开启 SVG 或配图也可以调用计算工具。调用 `generate_lesson` 时，设置 `guided: true` 和 `sceneVersion: 1`。模型只提交计算操作和已知量，程序用同一次工具调用的结果生成计算步骤、例题和测验答案。纯概念页可以引用题目中的数字。工具失败时停止生成该页。

调用 `render_shadow` 时，按光线传播方向给出光源、遮挡物和接收面的名称。球形接收面的示意图可用 `receiverSize` 表示它相对遮挡物更小（`smaller`）、更大（`larger`）或大小未知（`unspecified`）。未给尺寸时，图中会注明“非按比例”。要按比例绘制，请在 `geometry` 中给出全部五个尺寸，省略 `receiverSize`。详见[投影示意图](docs/mcp.md#shadow-diagrams)。

## 许可证

Whitescroll 的原创代码、图标、矢量插画和课程模板采用 [MIT + No Capture 许可证（MITNC-1.1）](LICENSE)。该许可证允许查看源码和商业使用，具体排除条款见第 2 节。录屏、模型生成内容和外部工具的使用条件见[授权范围与第三方材料](THIRD_PARTY.md)。
