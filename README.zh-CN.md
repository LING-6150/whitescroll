# WhiteScroll

**一款用 Lean 4 做验证的交互式 AI 白板。**
随时打断讲解，追问一个词的用法，画出你的预测，或改动图上的测量值。WhiteScroll 用大语言模型理解问题，再用 Lean 4 规则核对支持的计算和白板操作。

> **[Lean 4 核验范围](#白板能核对什么)** · **84 项精确计算** · **36 项核验输入与结果的数值估算** · **6 门学科** · [完整操作索引](docs/lean-operations.md)

[在线试玩](https://ling-6150.github.io/whitescroll/board.html#friction) · [离线试玩](#离线试玩) · [接入模型](#接入模型自由追问) · [使用指南](docs/guide.zh-CN.md) · [MCP](#使用-mcp-客户端) · [English](README.md)

点 **Switch to uphill** 让木块上滑，从木块出发画出摩擦力箭头，再点 **Check prediction** 查看反馈。在线试玩使用预置课程，无需安装、登录或配置 API 密钥。自由提问需在完整版中接入模型。

[![从斜面上的摩擦力预测，到电路追问、拖动抛物线、作正十七边形，再到十点选五的数学难题。](docs/whitescroll-trailer.gif)](docs/whitescroll-trailer.mp4)

[看 30 秒宣传片](docs/whitescroll-trailer.mp4) · [中英对照文字版](docs/demo.md#whitescroll-trailer) · [几何](#高斯的正十七边形) · [现代数学定理](#任意三点不共线)

## 高斯的正十七边形

只用圆规和无刻度直尺，能把圆周分成 17 等份吗？

[![用圆规依次截取等长的弦，完成正十七边形。](docs/gauss-17-preview.gif)](https://ling-6150.github.io/whitescroll/demo/gauss-17.html)

[**在线打开英文互动课**](https://ling-6150.github.io/whitescroll/demo/gauss-17.html) · [看 19 秒 GIF 预览](docs/gauss-17-preview.gif)

点 **Play lesson** 观看两分钟演示，也可以直接跳到第 9 步，自己试着用圆规作图。

## 任意三点不共线

能从十个点中选出五个，让其中任意三点都不共线吗？这道小题引出了 **Erdős 第 846 号问题**。[《科学》论文](https://www.science.org/doi/10.1126/science.aej2213)介绍了这个问题的解答。

[![从十点中选出五点，把图的边对应到平面上的点，再切换边的颜色，观察新出现的同色三角形。](docs/erdos-846-preview.gif)](https://ling-6150.github.io/whitescroll/demo/erdos-846.html)

[**在线打开英文互动课**](https://ling-6150.github.io/whitescroll/demo/erdos-846.html) · [看 20 秒 GIF 预览](docs/erdos-846-preview.gif) · [证明与来源](docs/demo.md#interactive-lessons)

在第 2 步挑选点，在第 7 步给边换色。打开 **Lesson notes**，看看为什么同一个无限点集能同时满足下面两个条件。

- 从中任取有限个点，都能保留至少一半，使其中任意三点不共线。
- 用任意有限种颜色给整个点集染色，总有三个同色的点在同一条直线上。

## 离线试玩

在仓库根目录用 Python 3.11 或更高版本运行以下命令。无需安装额外依赖、下载模型或配置 API 密钥。

```sh
python -B -m src.trial
```

用桌面版 Chrome 打开 **`tmp/whitescroll-trial.html`**。选 **Examples → Series circuit**，点 **4 Ω**，改成 **8**，再点 **Compare**。电流会从 1 A 降到 0.75 A。

还可以[比较动能](docs/guide.zh-CN.md#对比测量值)、[预测摩擦力方向](docs/guide.zh-CN.md#斜面摩擦力)，或[拖动抛物线顶点](docs/guide.zh-CN.md#配方法)。离线版支持预设的提问和数值对比。

## 接入模型，自由追问

如需新建课程或自由提问，运行以下命令启动服务，跳过本地模型加载。

```sh
python -B -m src.server check --no-model
python -B -m src.server --no-model
```

打开终端显示的地址，在 **Model settings** 中选择云端教学模型，再点 **New class**。详见[接入模型与配图设置](docs/guide.zh-CN.md#接入模型自由追问)。

课程保存在当前浏览器中。清除站点数据前请先[导出备份](docs/guide.zh-CN.md#编辑与分享)。云端教学服务会收到问题和相关课堂内容，云端配图服务会收到场景描述，可能产生费用。

### 机器设置

[路径与启动检查](docs/guide.md#machine-settings) · [选择模型](docs/guide.md#model-settings) · [本地运行](docs/guide.md#local-runtime) · [Lean 运行时](docs/guide.zh-CN.md#lean-运行时)

## 白板能核对什么

复核计算时，模型会在看不到候选结果的情况下重新读题，系统再用 Lean 规则比对两次解读。复核普通回复和卡片时，模型会对照原问题检查最终文字，系统再核对各项判定和引文。例如，题目只求位移，即使末速度算对了，单独给出末速度也无法通过核验。[查看核验示例](docs/lean-operations.md#worked-examples-核验示例)。

| 任务 | Lean 核验范围 |
| --- | --- |
| [**线性命题证明**](docs/lean-operations.md#proofs-证明) | 原生 Lean 证明形式化命题，复核时还会比对数域、变量、假设和结论。 |
| [**学科计算**](docs/lean-operations.md#worksheets-学科计算) | `lean_library` 计算精确值。使用 `python_library` 时，先核对输入，再核验 Python 估算结果的范围和显示精度。 |
| **聊天回复与卡片** | 模型按原问题复核最终文字。Lean 规则核对目标、已知量、条件和单位四项判定，并检查引文是否来自原问题。 |
| [**算术、科学与概率**](docs/lean-operations.md#calculations-计算) | 精确计算运动、电路、化学量、方程、样本统计和等概率抽样的结果。 |
| [**图表与代数**](docs/lean-operations.md#charts-and-algebra-图表与代数) | 核对变化率、面积、斜率、截距和柱高。初始值为零时，百分比变化无定义。 |
| [**几何与光学**](docs/lean-operations.md#geometry-and-optics-几何与光学) | 核对坐标、几何变换、区间、刻度读数、面积及本影能否到达接收面。 |
| [**网络、电路与逻辑**](docs/lean-operations.md#networks-and-logic-网络与逻辑) | 核对连线、路线、开关状态和逻辑门输出。改变一个开关时，其他开关须保持原状。 |
| [**文本与草图**](docs/lean-operations.md#text-and-sketches-文本与草图) | 核对原文位置、标签、括号和箭头指向。具体词性由模型判断。 |
| [**课程与白板编辑**](docs/lean-operations.md#shared-checks-共用核验) | 核对所求结果、测验目标、回放顺序、连线方向和排版约束。 |

按学科查找 · [经典物理](docs/lean-operations.md#classical-physics-经典物理) · [相对论](docs/lean-operations.md#relativity-相对论) · [量子物理](docs/lean-operations.md#quantum-physics-量子物理) · [数学](docs/lean-operations.md#mathematics-数学) · [化学](docs/lean-operations.md#chemistry-化学) · [生物学](docs/lean-operations.md#biology-生物学)

**普通讲解和浮点近似值没有形式化证明。** 模型也可能两次都读错题。[试试一个正常输入和一个被拒绝的输入](docs/mcp.md#check-an-input-boundary)。

### 为什么要用 Lean 核验

模型算对了，也可能答非所问。[Lean 规则](docs/lean-runtime.md#guard-audit)能帮助白板在显示结果前发现这类偏差。

| 建模错误 | 示例 | 每组拦截数 |
| --- | --- | --- |
| [单位换算](docs/deepseek-confirmation-audit.md#final-unit-checks) | DeepSeek 混用克和千克，算出的[热量是正确值的 1,000 倍](docs/deepseek-confirmation-audit.md#unit-errors-and-final-checks)。 | `●●●●●●●●●●●` 11/11 |
| [已知量与所求量](docs/issue-audit.md#follow-up-on-calculation-inputs-26-december-2026) | 改动题目给出的电压，或求错了物理量。 | `●●●●●` 5/5 |
| [推理不完整](docs/deepseek-confirmation-audit.md#results) | 题目要求体积，模型只算了底面积。 | `●●●●` 4/4 |
| [电路连接](docs/deepseek-confirmation-audit.md#results) | 两条支路给同一个节点标了不同名称。 | `●●●` 3/3 |
| [图示关系](docs/deepseek-confirmation-audit.md#paired-sketch-review) | 箭头方向画反，或两个标签位置对调。 | `●●●` 3/3 |

每个圆点代表一个预设的错误方案。WhiteScroll 分别接入 DeepSeek Flash 和 GPT-6.2 Sol，两组都拦截了这些方案。测试数量不能代表模型犯错的频率。

## 使用 MCP 客户端

运行 `python -B -m src.mcp tools` 即可列出工具，无需模型。直接调用时，系统按规则核对传入的参数，跳过模型读题环节。编辑共享小节前，先打开 **Allow MCP edits**，每次编辑前用 `wb_get_scene` 读取当前白板。

做[只读排版检查](docs/layout-audit.md)时，先调到想检查的缩放比例再读取白板。浏览器能测量可见文字时，`render.view` 会给出每个对象的最小可见字号（CSS 像素）和内部各行文字的重叠程度。

[接入客户端](docs/mcp.md#setup) · [中文调用示例](docs/mcp.zh-CN.md) · [编辑共享小节](docs/mcp.md#editing-a-shared-section) · [开发检查](docs/guide.md#development-and-checks) · [设计与实测](RESEARCH.md)

## 许可证

WhiteScroll 的原创代码、图标、矢量插画和课程模板采用 [MIT + No Capture 许可证（MITNC-1.1）](LICENSE)。该许可证允许查看源码和商业使用，具体排除条款见第 2 节。录屏、模型生成内容和外部工具的使用条件见[授权范围与第三方材料](THIRD_PARTY.md)。

在线试玩版单独构建，适用的许可证见[试玩首页页脚](https://ling-6150.github.io/whitescroll/#run)。
