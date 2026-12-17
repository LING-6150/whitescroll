# Whitescroll

[English](README.md) · 简体中文

Whitescroll 是一款单人教学白板。你可以随时打断讲解，点一下斜面上的摩擦力箭头，问它为什么朝上。把木块改成上滑，先画出你的预测，再看受力图怎么变。你还可以回放讲解、在白板上批注，或把整堂课交给别人继续编辑。

[**观看 70 秒真实模型录屏**](docs/ramp.mp4) · [中英文时间轴与实测说明](docs/ramp.md)

[![点选摩擦力箭头后，本地模型在白板上解释方向](docs/ramp.png)](docs/ramp.mp4)

录屏使用本地 Qwen3-4B 和 Kokoro 语音。下面的免密钥演示使用内置解释和静音回放。

## 先试两堂课

克隆仓库或解压源码后，在项目根目录打开终端。只需 Python 3.11 或更高版本和现代浏览器，无需安装额外依赖、下载模型或填写 API 密钥。如果系统里的命令是 `python3`，把下面两处 `python` 都换成 `python3`。

```sh
python -B -m src.demo
python -B -m http.server --bind 127.0.0.1 --directory tmp/demo
```

保持终端打开，访问 [http://127.0.0.1:8000/](http://127.0.0.1:8000/)。首次进入会看到 **Guided demo · No model** 和一个斜面上的木块。如未自动播放，点 **Replay**。结束时在终端按 Ctrl+C。

页面加载完毕后，在当前标签页断网也能操作。刷新或重新打开时，需能访问静态站点。演示只用内置的中英文问答，界面和快捷提问为英文。两堂课中的中文例句可以直接输入。若自行部署到 HTTPS 静态站点，只发布生成的 `tmp/demo/` 目录。

### 分享一个离线文件

如果收到的是 **whitescroll.html**，用桌面版 Chrome 直接打开即可。第一次打开就可以断网，无需安装 Python 或模型。课程修改保存在浏览器里，移动文件后可能读不到原来的记录。要带走笔记和进度，请另行导出课程文件。

只用 Python 也可以打包。运行 `python -B -m src.trial`，再用桌面版 Chrome 打开 `tmp/whitescroll-trial.html`。这个版本通过浏览器的导入映射加载模块。

要生成更小的文件，将可选的 `esbuild` 命令行工具加入 PATH（实测版本为 0.27.7），在项目根目录运行 `python -B -m src.demo --single-file`。只需分享 `tmp/whitescroll.html`，其中包含两堂引导课和内置素材，不含个人课程库。上面的普通静态站点构建只需要 Python。

### 木块上滑时，摩擦力指向哪里？

1. 图中木块沿 30° 斜面下滑。等红色 **Friction** 标签出现，点它暂停讲解。点 **Why this direction?**，或在输入框里发送 `它为什么朝这个方向？`。白板上会出现标有 **Tutor · Local rule** 的解释。
2. 点 **Switch to uphill**，或发送 `改成上滑`。从木块出发，沿斜面画一支箭头表示你预测的摩擦力方向，也可以直接选 **Uphill** 或 **Downhill**。
3. 点 **Check prediction**。如果你猜的是 **Uphill**，对比一下紫色虚线和红色箭头。木块上滑时，滑动摩擦力沿斜面向下。点 **Continue** 更新白板，再点 **Resume** 回放。此时点 **Undo** 可以恢复下滑的场景和原来的回答。

要从头再试，选 **Library → Resources → Ramp demo · No model**。同一菜单里的 **Friction on a ramp** 还能调整质量、重力加速度和摩擦系数。

### 配方时，为什么加了 4 又要减 4？

1. 点 **Try algebra**，或从 **Library → Resources → Complete the square** 新开一堂课。在第二行点 **+ 4**，发送 `为什么要加 4？`。再点 **− 4**，选 **Why this term?**。一次项系数 −4 的一半是 −2，平方得 4。加上它能凑成完全平方，再减去它就保持了原式的值。
2. 点行标题，选 **Why this step?** 了解整步推导。点 **Resume** 继续，或点 **Replay** 旁的 **Line** 编号重看某一步。原式 `y = x² − 4x + 3` 变成了 `y = (x − 2)² − 1`，顶点就在 (2, −1)。
3. 点 **Explore graph**，拖动顶点或调整 **h**、**k** 滑块。移到 (−2, 3) 时，看看公式是否变成 `y = (x + 2)² + 3`。也可以点参数旁的 **Write**，手写 −5 到 5 之间的整数，用 **Lasso** 连同负号一起圈选。核对识别结果，必要时从列表中改选，再点 **Confirm**。
4. 点 **Save graph** 把图像保存在这堂课里。下次还能接着调，原题的推导和测验保持不变。点 **Try ramp** 可回到斜面课。

## 改白板，分享可编辑的课程

用 **Pen** 画批注，用 **Sticky note** 加便签。切回 **Select** 就能拖动对象、双击修改文字，或继续点选箭头和公式提问。要修改讲解和测验，点小节标题，选 **Edit lesson text**。配方课的引导提问依赖原来的三行公式，改动后若提问消失，可用 **Undo** 恢复。

浏览器会按站点保存课程，静态演示和完整版的课程库各自独立。换设备或清除站点数据前，请先备份。

1. 点 **Export → Save editable class**，下载整堂课的 `.whitescroll.json` 文件。
2. 在另一个浏览器或完整版里选 **Library → Import class**，核对标题和小节数，点 **Import copy**。原课保留，副本可以重新做预测或调整已保存的抛物线。

**分享前请检查笔记和答案。** 文件包含所有小节、讲解、测验答案、便签、笔迹、已完成的图片和图表源数据。请检查每张图片。擦掉图上的标记后，数据点和标签仍可能保留，可在完整版的 **Edit graph data** 里核对。文件不含聊天记录、对追问的回答及其配图、预测结果、撤销历史、机器设置或密钥。旧版课程里已和回答分离的图形可能仍在白板上，请一并检查。

课程文件最多包含 64 个小节、2,000 个对象，嵌入的 PNG 图片也计入 2 MiB 上限。导出前请完成课程生成，恢复缺失的教学小节，补齐或移除未完成的图片。火山岛示例只分享已完成的小节，不包含后续生成计划。导入副本需要浏览器有足够的存储空间。

只需当前白板的图片时，选 **Export → PNG image** 或 **SVG vector**，注意图片会保留板上可见的问答和批注。

## 接入模型，自由追问

完整版支持自由提问、生成课程、[本地语音](README.md#take-a-class)和 MCP。先检查 [machine.json](machine.json) 里的 Windows 示例路径。没有安装 Krea2 时，将 `krea2.enabled` 设为 `false`，否则检查时会提示缺少文件。如果服务已在运行，请先停止服务再改配置。

先用白板或接入云端模型时，在项目根目录执行以下命令，跳过本地 Qwen。

```sh
python -B -m src.server check --no-model
python -B -m src.server --no-model
```

在 Windows PowerShell 里也可依次运行 `.\run.cmd check --no-model` 和 `.\run.cmd --no-model`。打开终端显示的地址，默认是[本机白板](http://127.0.0.1:8787/)。按 Ctrl+C 停止服务。

- **云端模型**　点 **Chat** 旁的模型名，进入 **Model settings → Instruction model**，选择可用的服务，填写 API 密钥或使用已登录的 Codex CLI，点 **Apply**。服务商会收到问题和相关课堂上下文，可能产生费用。详见[模型设置](README.md#model-settings)和[密钥管理](README.md#save-api-keys-with-a-master-password)。
- **本地 Qwen**　仓库不含模型权重或 llama.cpp。先停服，再按[机器配置](README.md#machine-settings)填写本机路径。在 Windows PowerShell 运行 `.\run.cmd check`，检查通过后运行 `.\run.cmd`。默认优先使用已转换的 27B Q4，缺少时回退到 Q8。详见[本地运行环境](README.md#local-runtime)。

验证实时问答时，选 **Library → Resources → Friction on a ramp → Create lesson**，点 **Friction**，输入 `如果木块质量加倍，摩擦力的大小和方向分别会怎么变？`。看回答旁是否出现 **Tutor · Model**。即使接了模型，**Ramp demo · No model** 和 **Why this direction?** 快捷提问仍使用本地规则。

更多操作见英文文档中的[白板编辑与快捷键](README.md#draw-and-edit)、[课程分享](README.md#share-an-editable-class)和 [MCP 客户端示例](README.md#reuse-from-an-mcp-client)。

## 许可证

Whitescroll 的原创代码、图标、矢量插画和课程模板采用 [MIT 许可证](LICENSE)。录屏、模型生成内容和外部工具的使用条件见[授权范围与第三方材料](THIRD_PARTY.md)。
