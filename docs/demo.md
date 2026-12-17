# Whitescroll in 30 seconds

[Watch the film](whitescroll.mp4) · [Read the English guide](guide.md) · [中文试玩指南](../README.zh-CN.md)

The video begins just after **Switch to uphill**. The short [README loop](whitescroll.gif) skips ahead from friction to handwriting and graphing. Both show the offline demo.

| Time | What to look for | 画面与操作 |
| --- | --- | --- |
| 00:00 | The block slides uphill. Draw an uphill arrow from the block, then check it. The dashed arrow is your guess. The red arrow points downhill because kinetic friction opposes sliding. | 木块上滑。先从木块画一支向上的箭头，再检查。虚线保留你的预测，红箭头显示滑动摩擦力沿斜面向下。 |
| 00:05 | Select **Friction** and ask **Why this direction?** The explanation stays under the diagram. | 点 **Friction**，选 **Why this direction?**，解释会留在图下方。 |
| 00:10 | Switch to algebra. Select **+ 4** and ask **Why this term?** Half of −4 is −2. Squaring −2 gives the 4 that completes the square. | 切换到配方课，点 **+ 4**，选 **Why this term?**。−4 的一半是 −2，平方得到 4，正好凑成完全平方。 |
| 00:14 | If **Class chat** is open, select **× (Back to lesson)**. In the lesson notes, open **Explore graph**. Write −2 for *h*. Lasso the minus sign and digit together, check the suggestion and confirm. | 如果 **Class chat** 仍然开着，点右上角的 **×（Back to lesson）**。在课程笔记里打开 **Explore graph**。把 *h* 手写成 −2，圈住负号和数字，核对后确认。 |
| 00:22 | Drag the vertex to (3, 0). Compare the two forms of the same curve, `y = (x − 3)²` and `y = x² − 6x + 9`. | 把顶点拖到 (3, 0)，比较同一条曲线的顶点式与一般式。 |
| 00:26 | Run `python -B -m src.trial` from the repository root and open `tmp/whitescroll-trial.html` in desktop Chrome. | 在仓库根目录运行左侧命令，用桌面版 Chrome 打开生成的 HTML。 |

## About the capture

Playwright drove Chrome with networking disabled. The edit uses cropped frames of the working app, a cursor overlay and shorter pauses. The prediction, explanation, handwriting suggestion and plot all came from the app. The guided questions use built-in responses. Handwriting here recognizes one signed digit from −5 to 5.

The English captions are part of the picture. A selectable Simplified Chinese subtitle track is included for compatible players. The soundtrack is an original instrumental with synthesized interaction sounds. There is no narration in this clip.

For an example with open-ended model answers and spoken narration, see the [full-app walkthrough and timing notes](ramp.md).
