<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/preview/title-zh-dark.svg">
    <img width="100%" alt="Whitescroll — 一块会验算的 AI 白板" src="docs/preview/title-zh.svg">
  </picture>
</p>

<p align="center">
  把一道题变成一堂互动课。改个数看结果，点选公式接着问。
</p>

<p align="center">
  <a href="https://cdn.jsdelivr.net/gh/LING-6150/whitescroll@main/docs/whitescroll-trailer.mp4"><img width="158" src="docs/preview/play-zh.svg" alt="观看 30 秒宣传片"></a>
  &nbsp;
  <a href="https://ling-6150.github.io/whitescroll/"><img width="158" src="docs/preview/try-zh.svg" alt="打开浏览器试玩"></a>
</p>

<p align="center">
  <a href="#lean-4-验算什么">Lean 4 验算什么</a> · <a href="#接入模型自由追问">快速开始</a> · <a href="README.md">English</a>
</p>

<a href="https://ling-6150.github.io/whitescroll/"><img width="100%" src="docs/preview/sentence.gif" alt="拖动月亮改变距离，再把半径从 30 改到 14。虚线标出半径 20 时的参考阴影。点击试玩。"></a>

**改一个黄色的词，或直接拖图，另一边会跟着变。** [打开浏览器试玩](https://ling-6150.github.io/whitescroll/)，无需安装或 API 密钥。试玩界面为英文。

| 打开 | 试着操作 | 看看有什么变化 |
| --- | --- | --- |
| [日食](https://ling-6150.github.io/whitescroll/#eclipse/30/250) | 把月亮半径从 **30** 缩到 **14** | 本影到不了地球。虚线标出半径为 **20** 时的阴影，供对照 |
| [摩擦力](https://ling-6150.github.io/whitescroll/#friction) | 把红色箭头拉向你认为的摩擦力方向 | 白板用计算出的方向核对你的猜测 |
| [电路](https://ling-6150.github.io/whitescroll/#circuit) | 把 **4 Ω** 拖到 **8 Ω** | 电流从 1 A 降到 0.75 A |
| [抛物线](https://ling-6150.github.io/whitescroll/#parabola) | 拖动顶点 | 两种形式的表达式和句子同步变化 |

点 **Fill in your own**，任选上面四种题型之一，修改黄色参数后点 **Draw this** 出图。[试玩指南](docs/guide.zh-CN.md#在线试玩)

试玩版不调用模型。日食、电路和摩擦力的图由 Whitescroll 的引擎预先算好，抛物线由浏览器计算。

<a href="https://cdn.jsdelivr.net/gh/LING-6150/whitescroll@main/docs/whitescroll-trailer.mp4"><img width="100%" src="docs/preview/film.gif" alt="观看 30 秒宣传片 · 斜面摩擦力、拖动抛物线、修改计算结果"></a>

*[宣传片](docs/demo.md#whitescroll-trailer)中的电路问答使用预生成的 AI 回复，Calculated 标识是预览功能。*

<details>
<summary>到白板上继续 · 分步课程、串联电路和动能</summary>

[打开白板](https://ling-6150.github.io/whitescroll/board.html)，可以看分步课程、画批注和导出。在摩擦力、电路和抛物线场景点 **Take the lesson** 可直达对应课程。课程使用自己的参数。电路和动能课提供预先算好的几组数值供对比。[中文操作指南](docs/guide.zh-CN.md)

| 在白板里选择 | 试着操作 | 看看有什么变化 |
| --- | --- | --- |
| [抛物线](https://ling-6150.github.io/whitescroll/board.html#parabola) | 打开 **Explore graph**，拖动抛物线顶点 | 两种形式的二次函数表达式同步变化 |
| [串联电路](https://ling-6150.github.io/whitescroll/board.html#circuit) | 点 **4 Ω**，选 **8**，再点 **Compare** | 电流从 1 A 降到 0.75 A |
| **Examples → Kinetic energy** | 点 **v (m/s) = 4**，选 **6**，再点 **Compare** | 动能从 48 J 升到 108 J |

</details>

## Lean 4 验算什么

**算对了，也可能答非所问。** 小车初速度为 7 m/s，加速度恒为 −2 m/s²，求 5 秒内的位移。答案是 **10 m**。末速度 **−3 m/s** 也算对了，但题目没问速度。

![核验示意图。两次读题对所求量的判断不同，结果被拦下。](docs/preview/motion-zh.svg)

对支持独立复核的任务，模型会在看不到候选答案的情况下再次读题。[Lean 规则](src/lean/Guards.lean)核对所求量、正负号和单位等信息。分歧未解决时，白板会拦下该结果。模型仍可能两次都读错题。普通讲解和浮点近似值没有形式化证明。

[核验示例与边界](docs/verification.md#中文说明) · [原生 Lean 与生成规则](docs/verification.md#lean-运行时)

## 接入模型，自由追问

要生成自己的课程，在仓库根目录用 Python 3.11 或更高版本运行以下命令。若系统使用 `python3`，请替换命令中的 `python`。

```sh
python -B -m src.server check --no-model
python -B -m src.server --no-model
```

`--no-model` 会跳过本地 Qwen 的加载。打开终端显示的地址，在 [Model settings](docs/guide.md#model-settings) 里接入教学模型，点 **New class** 新建课程。可以先关闭配图。

点 **Replay** 看板书逐步展开，或配置好 [Kokoro](docs/guide.md#take-a-class) 后点 **Listen** 听讲解。点选图上的标签再提问，模型就能知道你指的是哪一处。点 **Resume** 会从刚才打断的那句话开始重读。

课程保存在浏览器中，清除站点数据前请先[导出备份](docs/guide.zh-CN.md#改白板分享可编辑的课程)。云端教学模型会收到问题和相关课堂内容。即使教学模型在本机，云端配图服务也会收到场景描述。这些服务可能产生费用。

<details>
<summary>离线试玩、MCP 与本地模型</summary>

## 离线试玩

在仓库根目录用 Python 3.11 或更高版本运行 `python -B -m src.trial`，用桌面版 Chrome 打开 `tmp/whitescroll-trial.html`。无需额外依赖。[离线试玩步骤](docs/guide.zh-CN.md#离线试玩) · [搭建静态试玩站](docs/guide.md#try-the-static-demo)

## 从 MCP 客户端调用

客户端可以画图、计算，或编辑你通过 **Allow MCP edits** 共享的小节。直接调用工具时，程序按同样的规则检查传入的参数，跳过模型读题复核。

[连接客户端](docs/mcp.md#setup) · [中文示例](docs/mcp-examples.md#中文示例) · [工具参考](docs/mcp.md#tools-and-resources)

## 更多文档

[本地 Qwen](docs/guide.md#local-runtime) · [机器配置](docs/guide.md#machine-settings) · [完整指南](docs/guide.md) · [开发检查](docs/guide.md#development-and-checks) · [设计与实测](RESEARCH.md)

</details>

## 许可证

Whitescroll 的原创代码、文档、图标、矢量插画、布局和课程模板采用 [Apache 许可证 2.0](LICENSE)。署名见 [NOTICE](NOTICE)。录屏、字体、模型输出等另有授权说明，详见[授权范围与第三方材料](THIRD_PARTY.md)。
