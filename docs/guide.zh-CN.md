# Whitescroll 中文操作指南

[项目首页](../README.zh-CN.md) · [在线试玩](https://ling-6150.github.io/whitescroll/) · [English](guide.md)

## 在线试玩

[打开试玩页](https://ling-6150.github.io/whitescroll/)，拖动图中黄色标记，观察题目里的数字怎样变化。也可以点黄色数字直接输入。点 **Copy link** 分享当前场景和参数。

- **自己改题**。点 **Fill in your own**（手机上为 **Fill in**），从日食、电路、摩擦力和抛物线中选一道，改动黄色部分，点 **Draw this**。试玩页不调用 AI，自由出题需要在完整版接入教学模型。
- **对照日食**。在[日食示例](https://ling-6150.github.io/whitescroll/#eclipse/30/250)中保持距离为 250，把半径从 30 改成 14。本影到不了地球，虚线标出半径为 20 时的参考阴影。点 **Use radius 20** 切到对照参数，或点 **Back to 30** 恢复原值。仅显示参考图时无法导出 SVG。再试试[半径 18](https://ling-6150.github.io/whitescroll/#eclipse/18/250)，此时本影仍能到达地球，但在当前比例下太细，画不出来。小屏幕上点 **Why?** 查看原因。
- **继续上课**。在摩擦力、电路或抛物线场景点 **Take the lesson**（手机上为 **Take lesson**）直达对应的白板课程。课程使用自己的参数。日食暂无对应课程。用浏览器的返回键可回到刚才的图。

## 离线试玩

离线版包含两堂已保存的英文课，提供预先算好的对比结果。另有 **斜面摩擦力** 和 **配方法** 两堂内置课，支持部分中英文提问。自由追问、新建课程和语音朗读需要完整版。

在仓库根目录用 Python 3.11 或更高版本运行下面这条命令。无需安装额外依赖、下载模型或配置 API 密钥。

```sh
python -B -m src.trial
```

用桌面版 Chrome 打开 **`tmp/whitescroll-trial.html`**。如果你的命令是 `python3`，把上面的 `python` 换成 `python3`。首次打开也无需联网。

- **电流怎么变？** 选 **Examples → Series circuit**，点 **4 Ω**，选 **8**，再点 **Compare**。电流从 1 A 降到 0.75 A，两个电阻各分得 6 V。点 **Close** 返回原题。也可以在第一页跳到最后一步，等图画完整后进行对比，关闭后点 **Resume** 继续播放。
- **速度如何影响动能？** 在同一菜单选择 **Kinetic energy**，点 **v (m/s) = 4**，选 **6** 后对比。动能从 48 J 变为 108 J。窄屏下可用缩略图两侧的箭头查看其他标签。

界面和快捷提问为英文，也可以输入下面的中文例句。[离线试玩视频](whitescroll.mp4)含可选中文字幕，另有[中英对照文字版](demo.md#offline-demo)。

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

[搭建静态试玩站](guide.md#try-the-static-demo) · [生成更小的单文件](guide.md#share-a-single-offline-file)

## 接入模型，自由追问

在完整版中，按住 Shift 依次点选一段独立文字或便签和一张参照卡，选择 **Edit**，说明要把文字移到卡片的哪一侧。虚线框表示原位置，实线框表示新位置。[确认移动](guide.md#draw-and-edit)后，参照卡和文字内容保持不变。这个操作与 MCP 客户端共用 `wb_place_relative`。

完整版支持自由提问、生成课程、[本地语音](guide.md#take-a-class)和 MCP。先检查 [machine.json](../machine.json) 里的 Windows 示例路径。没有安装 Krea2 时，将 `krea2.enabled` 设为 `false`，否则检查时会提示缺少文件。如果服务已在运行，请先停止服务再改配置。

先用白板或接入云端模型时，在项目根目录执行以下命令，跳过本地 Qwen。

```sh
python -B -m src.server check --no-model
python -B -m src.server --no-model
```

在 Windows PowerShell 里也可依次运行 `.\run.cmd check --no-model` 和 `.\run.cmd --no-model`。打开终端显示的地址，默认是[本机白板](http://127.0.0.1:8787/)。按 Ctrl+C 停止服务。使用 `check --no-model` 时会跳过本地模型和图像生成硬件检查。如果没有可用的图像服务，新建课程时会默认关闭自动配图。

- **云端模型**　点 **Chat** 旁的模型名，进入 **Model settings → Instruction model**，选择可用的服务，填写 API 密钥或使用已登录的 Codex CLI，点 **Apply**。服务商会收到问题和相关课堂上下文，可能产生费用。详见[模型设置](guide.md#model-settings)和[密钥管理](guide.md#save-api-keys-with-a-master-password)。
- **本地 Qwen**　仓库不含模型权重或 llama.cpp。先停服，再按[机器配置](guide.md#machine-settings)填写本机路径。在 Windows PowerShell 运行 `.\run.cmd check`，检查通过后运行 `.\run.cmd`。默认优先使用已转换的 27B Q4，缺少时回退到 Q8。详见[本地运行环境](guide.md#local-runtime)。

接好教学模型后，点 **New class**，选择难度，关闭配图，试试另一道题。

> 一辆质量为 3 kg 的小车以 5 m/s 的速度行驶。解释速度如何影响动能，并算出动能是多少焦耳。

点 **Replay** 看板书逐步展开，或配置好 [Kokoro](guide.md#take-a-class) 后点 **Listen** 听讲解。点选图上的标签再提问，模型就能知道你指的是哪一处。点 **Resume** 会从刚才打断的那句话开始重读。

想用现成的课验证实时问答，选 **Library → Resources → Friction on a ramp → Create lesson**，点 **Friction**，输入 `如果木块质量加倍，摩擦力的大小和方向分别会怎么变？`。看回答旁是否出现 **Tutor · Model**。即使接了模型，**Ramp demo · No model** 和 **Why this direction?** 快捷提问仍使用本地规则。

更多操作见英文文档中的[白板编辑与快捷键](guide.md#draw-and-edit)、[课程分享](guide.md#share-an-editable-class)、[白板布局检查](layout-audit.md)、[MCP 客户端示例](mcp.md)、[开发检查](guide.md#development-and-checks)和[设计与实测](../RESEARCH.md)。

要全程留在本机，请使用本地 Qwen，关闭云端配图或使用本地 Krea2。即使教学模型在本机，选择云端配图也会发送场景描述。
