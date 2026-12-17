# Whitescroll 白板课堂

[English](README.md)

## 离线试玩

用 Chrome 或 Edge 打开 **whitescroll-trial.html**。无需安装模型、运行服务器、登录或提供 API 密钥。文件包含白板前端代码、内置课程素材和预设讲解，请只在允许访问这些内容的范围内分享。

如果你有项目源码，在项目根目录用 Python 3.11 或更高版本运行 `python -B -m src.trial`。生成的文件位于 `tmp/whitescroll-trial.html`。生成过程不会读取浏览器里的课程或账户密钥。

也可以用 `python -B -m src.demo` 生成静态站点，仅托管 `tmp/demo/` 下的文件。首次加载后，在当前标签页断网仍可完成两堂课的互动。

### 斜面上的摩擦力

1. 第一次打开时会进入 **Ramp demo · No model**。点 **Try algebra** 可切换到代数课，点 **Try ramp** 可返回之前的斜面课。
2. 点 **Replay**，等红色的 **Friction** 出现后，点它打断讲解，再点 **Why this direction?**。木块下滑时，滑动摩擦力沿斜面向上。
3. 点 **Switch to uphill**，或在聊天框输入“改成上滑”。先画出你预测的摩擦力方向，再点 **Check prediction**。如果画错，虚线会保留原来的猜测，方便和正确方向对照。
4. 点 **Continue**，再点 **Resume**。在默认算例里，摩擦力仍是 3.39 N，方向变为沿斜面向下。加速度从 3.20 m/s² 变为 6.60 m/s²，方向始终沿斜面向下。点 **Undo** 可恢复下滑时的整堂课。

### 配方法

在试玩版中点 **Try algebra**，在完整版中打开 **Library → Resources → Complete the square**。依次查看三行公式，选中第二行的 +4 或 −4，点 **Why this term?**。加 4 是为了配成完全平方式，减 4 是为了保持原式的值。选中整行可以问 **Why this step?**，点 **Resume** 从被打断的步骤继续。

点 **Explore graph**，拖动顶点或调节 **h** 和 **k**。也可以点 **Write** 手写 −5 到 5 的整数，用 **Lasso** 圈住整个数字和符号，核对后点 **Confirm**。点 **Save graph** 保存实验，原来的推导和测验保持不变。

## 分享可编辑的单堂课

在当前课程里选择 **Export → Save editable class**，下载一个以 `.whitescroll.json` 结尾的文件。对方可以在离线试玩或本地服务器中打开 **Library → Import class**，选择文件，核对标题和章节数量，再点 **Import copy**。每次导入都会新建独立副本，可以修改讲稿、板书、图表和笔记，重新预测，也可以撤销自己的操作。

- 分享前检查所有章节。白板文字、个人笔迹、图片、讲稿、笔记、测验答案和斜面参数都会随文件导出。
- 私聊记录、白板上的导师回复和附图、预测记录、撤销历史、账号设置和本机配置不会导出。请检查旧版里已与回复分离的笔迹，它们可能被当成普通手绘内容保留。
- 文件上限为 2 MiB，最多 64 节、2,000 个绘图对象，包含组合图形里的部件。请等课程生成完毕再导出。内置火山岛示例仅导出已完成的一节，不含后续生成计划。PNG 图片会嵌入文件，占用接收方浏览器的存储空间。空间不足时当前课程仍会保留，请先导出备份，再清理不需要的旧课。
- **PNG** 和 **SVG** 导出的是当前页图片。需要继续编辑整堂课时，请选择 **Save editable class**。

## 本地运行与硬件选择

离线版支持无声回放和预设问题。开放式追问、Kokoro 朗读和图表生成需要本地服务器。在 Windows PowerShell 中进入项目根目录，先检查 [机器配置](README.md#machine-settings) 和 `machine.json` 中的路径，再运行 `.\run.cmd check`。

| 使用场景 | 启动方式 |
| --- | --- |
| 只用白板和内置课程 | `.\run.cmd --no-model` |
| 需要更快的本地追问，且已有 4B 权重 | `.\run.cmd start --fast` |
| 使用当前配置的默认模型 | `.\run.cmd start` |

打开终端打印的本机地址。切换前用 `.\run.cmd stop` 停止当前服务。在 8 GiB 显存的 RTX 3070 上，[实测](RESEARCH.md#interrupting-a-lesson-on-windows)预热后空闲时，4B 和 27B 回答斜面追问的中位耗时分别为 0.30 秒和 10.16 秒。涉及数值计算时仍需核对答案。显存不足可退回免模型模式。需要中英文朗读时，先停止服务，运行 `.\run.cmd kokoro` 安装语音组件，检查后重新启动。
