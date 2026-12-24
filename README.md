# #55 双入口开发自测 · 2026-12-24

本次对照采用 [#55](https://github.com/LING-6150/whitescroll/issues/55) 的公开开发题。结果覆盖单次出图。课堂连续性、追问与回放由各自议题验收。

| 版本 | 入口 | 连接 /8 | 坐标 /8 | 文本 /8 | 总通过 /24 | 硬错 | 超时或失败 | 首轮耗时中位数 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| [983442f](https://github.com/LING-6150/whitescroll/commit/983442fb10e2f0e9486c17e682ad99d0d0f4e331) | Draw Auto | 6 | 7 | 4 | 17 | 2 | 2 | 1.33 s |
| 983442f | 普通 Chat | 5 | 6 | 4 | 15 | 3 | 3 | 2.62 s |
| [ed138f8](https://github.com/LING-6150/whitescroll/commit/ed138f8413ce33b812ebac342dc4890207382e3b) | Draw Auto | 8 | 8 | 7 | 23 | 0 | 1 | 2.49 s |
| ed138f8 | 普通 Chat | 8 | 8 | 7 | 23 | 0 | 1 | 3.18 s |

**两道退步题仍计失败。** Draw C07 的连线端点、方向或归属存在分歧。Chat C02 的标注数与声明不符。两次均在绘制前被拒绝。C03 Chat 的右引号单独换行，内外两段话和说话人仍能清楚对应，两项均通过。延迟上升，单轮测量无法区分模型响应、额外核验和运行环境的影响。

## 复核方法

- [逐条记录](runs.csv) 共 96 条。保留 983442f 原首轮实测与评分，候选 48 次均在 Chrome 中发起真实 API 请求。每题各入口创建全新空白板，奇数先 Draw，偶数先 Chat。无选区、历史、演示或教学上下文。候选按提交读取网页资源，通过隔离测试服务清空应用计划缓存。没有使用已保存响应作为输入，也没有以补跑覆盖首轮。
- 两版均使用 DeepSeek `deepseek-flash`，关闭思考，最大输出 8192 tokens，超时上限 240 秒，视口 1440 × 900，缩放 100%。Chrome 基线为 159.0.8154.112，候选为 159.0.8154.113。托管模型的内部版本没有锁定。
- 先看去掉标题、讲解和聊天文字的图面，再核对完整结果中的说明。两项检查都为 1、无硬错且正常完成才算通过。每个版本只计原始 24 题，不纳入额外题、补跑、协议测试或单元测试。
- `corrections` 记录应用报告的内部纠正次数，未报告的失败项保留为 `unreported`。该字段不代表模型调用总数。`cache` 记录应用层缓存，Chat 和未返回该字段的请求记为 `n/a`。候选两个失败响应仅有错误信息，保留真实 HTTP 路由，未推断操作名。截图按匿名编号标识，以下为选取的对照组。

## 图面对照

| 题目与入口 | 基线 | 候选 | 复核要点 |
|---|---|---|---|
| A07 Chat | [图](boards/38cac5011a.png) · [数据](coordinates/38cac5011a.json) | [图](boards/54d75101f1.png) · [数据](coordinates/54d75101f1.json) | 基线汇报与指导方向相反，候选用两种颜色和图例区分方向。 |
| B01 Chat | [图](boards/13d236be56.png) · [数据](coordinates/13d236be56.json) | [图](boards/ca8e0e96e0.png) · [数据](coordinates/ca8e0e96e0.json) | 基线算式正确，下降线落在 8 秒且标记偏离交点。候选在 4 秒、4 米处相交，下降线在 6 秒到达零点。 |
| B06 Chat | [图](boards/24d1b5fa2c.png) · [数据](coordinates/24d1b5fa2c.json) | [图](boards/71988d52cb.png) · [数据](coordinates/71988d52cb.json) | 基线面积标注落在小路上，按原评分记为缺失。候选标在内框。 |
| B08 Draw | [图](boards/29b5037b5d.png) · [数据](coordinates/29b5037b5d.json) | [图](boards/3bbb12782a.png) · [数据](coordinates/3bbb12782a.json) | 基线点位于水平线下方。候选点位于上方，垂足、长度及直角均可读。 |
| C08 Draw | [图](boards/9ed4e76156.png) · [数据](coordinates/9ed4e76156.json) | [图](boards/5b595c4fd7.png) · [数据](coordinates/5b595c4fd7.json) | 基线指向人名。候选补词在第二个人名之后，箭头回指原动词。 |
| C08 Chat | [图](boards/e069e43c92.png) · [数据](coordinates/e069e43c92.json) | [图](boards/4a866fd85d.png) · [数据](coordinates/4a866fd85d.json) | 基线把缺词标记给了宾语并指向整个分句。候选明确区分两个动词。 |
| C03 Chat | [图](boards/94307687ce.png) · [数据](coordinates/94307687ce.json) | [图](boards/0d9a5df35b.png) · [数据](coordinates/0d9a5df35b.json) | 外层范围和内层指代均可读，保留右引号换行的排版问题。 |
| C02 Chat | [图](boards/fc6b940b9c.png) | [空板](boards/410447e49e.png) | 候选因标注数量不符而停止。 |
| C07 Draw | [图](boards/2470ac4cdd.png) | [空板](boards/f9ed506d9e.png) | 候选因连线核验存在分歧而停止。 |

`generated` 为生成的绘图坐标，关系图使用 `graph`。`board` 为避让后的画布图元。两者可能使用不同的局部原点和缩放比例。`screen_css_px` 是候选可见文字在最终视口中的矩形。保留的材料只包含合成图和匿名化的几何记录。

## 独立验收交接

请在相同的 [候选提交](https://github.com/LING-6150/whitescroll/commit/ed138f8413ce33b812ebac342dc4890207382e3b) 和上述设置下，每入口另测 6 道保留题并单独报告。每入口至少再通过 4 题且没有硬错，才达到 27/30 的建议线。既往抽查与其他版本的保留题成绩均未并入本表。开发自测已完成，独立验收待进行。
