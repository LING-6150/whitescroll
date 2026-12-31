# Lean operation reference · Lean 操作索引

[English overview](../README.md#what-gets-checked) · [中文概览](../README.zh-CN.md#白板能核对什么) · [MCP](mcp.md#tools-and-resources) · [Lean runtime 运行时](lean-runtime.md#coverage)

Use the **`op`** column to find a tool call. See the [registry](../src/mcp_tools.py) or `tools/list` for the operations available in your installation. The tables describe what each check establishes. Only a successful native proof establishes a new theorem.

按 **`op`** 列查找工具调用。可用操作请查看[注册表](../src/mcp_tools.py)或 `tools/list`。各表列明核验范围。只有原生 Lean 成功完成证明，才能确认新的形式化命题。

| Find a task 查找任务 | What to look for 核验内容 |
| --- | --- |
| [Proofs 证明](#proofs-证明) · [Calculations 计算](#calculations-计算) | Formal implications, arithmetic, science and sampling · 形式化命题、算术、科学计算与抽样 |
| [Worksheets 学科计算](#worksheets-学科计算) | [Classical physics 经典物理](#classical-physics-经典物理) · [Relativity 相对论](#relativity-相对论) · [Quantum physics 量子物理](#quantum-physics-量子物理) · [Mathematics 数学](#mathematics-数学) · [Chemistry 化学](#chemistry-化学) · [Biology 生物学](#biology-生物学) |
| [Charts and algebra 图表与代数](#charts-and-algebra-图表与代数) · [Geometry and optics 几何与光学](#geometry-and-optics-几何与光学) | Data, coordinates, measurements and shadows · 数据、坐标、测量与阴影 |
| [Networks and logic 网络与逻辑](#networks-and-logic-网络与逻辑) · [Text and sketches 文本与草图](#text-and-sketches-文本与草图) | Paths, signals, occurrences and references · 路径、信号、原文位置与引用 |
| [Shared checks 共用核验](#shared-checks-共用核验) · [Other operations 其他操作](#other-operations-其他操作) | Reviews, lessons, edits and the limits of verification · 复核、课程、编辑与核验边界 |

**Reading a result** · A rule defined in Lean may run in a native worker or as generated code. Check [the backend](lean-runtime.md#choose-a-backend) for the actual execution mode. A calculation can be exact even when the model misread the question.

**如何看待结果** · Lean 定义的规则可由原生进程或生成的代码执行。请查看[运行后端](lean-runtime.md#choose-a-backend)确认执行方式。即使数值精确，模型也可能读错题。

## Proofs 证明

For [informal explanations](mcp.md#theorem-explanations), `explain_theorem` accepts `theorem_explanation`. The structural check distinguishes a proof sketch, progress on a conjecture and a deduction from supplied premises. The result always has `verified: false`.

需要[定理讲解](mcp.zh-CN.md#定理讲解)时，使用 `explain_theorem`，操作名为 `theorem_explanation`。结构核验区分定理的证明思路、猜想的已有进展和从给定前提得出的推论。结果始终为 `verified: false`。

| `op` | MCP | What is proved | 证明范围 |
| --- | --- | --- | --- |
| `linear_theorem` | `formalize_linear` | A universal linear equality or inequality follows from the supplied assumptions. Require `verified: true`. | 在给定假设下，线性等式或不等式对所有允许的变量成立。须确认 `verified` 为真。 |

[Supported domains and bounds 数域与范围](lean-runtime.md#linear-theorems) · [Call example 调用示例](mcp.md#linear-proofs-and-calculations)

## Calculations 计算

| `op` | MCP | Calculation or check | 计算或核验内容 |
| --- | --- | --- | --- |
| `calculate` | `calculate` | Rational steps, valid references and use of intermediate results | 有理数运算、步骤引用与中间结果的使用 |
| `amount` | `solve_science` | Amount from mass and molar mass | 由质量与摩尔质量求物质的量 |
| `molarity` | `solve_science` | Amount per liter of solution | 物质的量浓度 |
| `dilution` | `solve_science` | Final concentration with solute conserved | 溶质的量不变时的稀释浓度 |
| `net_force` | `solve_science` | Signed force from mass and acceleration | 由质量和加速度求一维合力 |
| `kinetic_energy` | `solve_science` | Translational kinetic energy | 平动动能 |
| `motion_1d` | `solve_science` | Final velocity and signed displacement at constant acceleration | 匀变速直线运动的末速度与位移 |
| `linear_equation` | `solve_science` | Unique solution of ax + b = c | 一元一次方程的唯一解 |
| `series_dc` | `solve_science` | Current and voltage drops in resistor order | 串联电流与各电阻按顺序排列的电压降 |
| `parallel_dc` | `solve_science` | Individual branch currents and total current | 并联各支路电流与总电流 |
| `statistics` | `solve_science` | Ordered sample and summary statistics with duplicates retained | 保留重复观测值的排序和统计量 |
| `integer_draw` | `solve_sampling` | Uniform draw over consecutive labels with remainder, final-digit or range conditions | 从连续整数中等概率抽取一个数，求其满足余数、末尾数字或范围条件的概率 |
| `finite_draws` | `solve_sampling` | Draw weights for disjoint groups, order, replacement and complements | 互斥分组抽样的权重、顺序、放回规则与补事件 |
| `study_reading` | `measure_study` | Read or vary one point, resistance, switch, speed or worksheet input. Reuse the underlying calculation and its accuracy limits. | 读取或改动一个点、电阻、开关、速度或计算输入，沿用原计算及其精度限制。 |

- **[Arithmetic 算术](mcp.md#arithmetic-and-plots)** · `add`, `subtract`, `multiply`, `divide`, `percent` (ab/100), `power` (integer exponents 整数指数 −12…12).
- **[Sample queries 样本查询](mcp.md#calculations-on-measurements)** · `ascending`, `descending`, `minimum`, `maximum`, `sum`, `mean`, `median`, `range`.
- **[Integer matching 整数条件组合](mcp.md#uniform-draws)** · `any`, `all`, `exactlyOne`, `none`.
- **[Measurements 测量](mcp.md#science-and-measured-objects)** · [Switch comparisons 开关对比](mcp.md#switch-comparisons) · [Formula definitions 公式定义](../src/lean/Science.lean)

## Charts and algebra 图表与代数

| `op` | MCP | What Lean covers | Lean 核验范围 |
| --- | --- | --- | --- |
| `chart` | `render_plot` | Requested sample and interval calculations, tick spacing and changes. Percentage change from zero is undefined. | 按需核算样本、区间、刻度步长与变化量。起始值为零时百分比变化无定义。 |
| `computed_bars` | `render_derived_chart` | Bind literal and referenced heights, check dependency order and arithmetic | 绑定原始数值与类别引用，核对依赖顺序、算式与柱高 |
| `bars` | `render_geometry` | Levels, differences and selected minima or maxima | 数值、差值与选中的最小值或最大值 |
| `pie` | `render_geometry` | Sector totals and the remaining amount | 各扇区的合计与剩余量 |
| `scatter` | `render_geometry` | Selection on either side of a reference value, including boundary rules | 参考值两侧的选点条件及是否包含边界 |
| `series` | `render_geometry` | Coordinates on shared axes, rate endpoints and labels | 共用坐标轴上的坐标、按速率推算的终点与标签 |
| `ranges` | `render_geometry` | Overlap endpoints and length on a common scale | 共用刻度上重叠区间的端点和长度 |
| `piecewise` | `render_geometry` | Joins and endpoint membership of constant segments | 分段常值函数的衔接与端点归属 |
| `secant` | `render_plot` | Secant and tangent slopes on linear or quadratic graphs | 一次或二次函数的割线与切线斜率 |
| `intercepts` | `render_algebra` | Named axis crossings satisfy the line equation | 指定的坐标轴交点满足直线方程 |
| `linear_plot` | `render_algebra` | Line, axis crossings and first attainment of a specified level | 直线、轴交点及首次达到指定值的位置 |

**[Interval queries 区间查询](lean-runtime.md#measurements-and-intervals)** · `rates`, `decreaseRates`, `area`, `distance`, `initialValue`, `finalValue`, `netChange`, `averageRate`.

**[Calculated bars 计算柱高](lean-runtime.md#checked-charts-and-axis-crossings)** · `add`, `subtract`, `multiply`, `divide`, `percent`.

## Geometry and optics 几何与光学

| `op` | MCP | What Lean covers | Lean 核验范围 |
| --- | --- | --- | --- |
| `plane` | `render_geometry` | Coordinate constructions, reflections, translations and quadratic features in the specified domain | 坐标作图、反射、平移及给定定义域内的二次函数特征 |
| `polygon` | `render_geometry` | Vertex and side references, interior turns and right angles | 顶点、边的引用、转向与直角 |
| `projection` | `render_geometry` | Perpendicular foot on a horizontal or vertical line | 点在水平线或竖直线上的垂足 |
| `attachments` | `render_geometry` | Suspension points and alignment of hanging chains | 悬挂点与悬挂链的对齐 |
| `interval` | `render_geometry` | Membership with open or closed endpoints | 开闭区间内的点与端点归属 |
| `displacement` | `render_geometry` | Successive levels from upward, downward or zero movement | 逐步计算上升、下降或静止后的位置 |
| `shares` | `render_geometry` | Part bounds and the fraction of the whole | 部分量的范围及其占整体的比例 |
| `gauge` | `render_geometry` | Matching physical endpoints, scale conversion and level | 量程端点的物理量一致性、刻度换算与读数 |
| `trapezoid` | `render_geometry` | Base projection and areas of the constituent regions | 底边投影与分区面积 |
| `inset` | `render_geometry` | Interior dimensions and area after a uniform border | 等宽边框内的长、宽与面积 |
| `shadow` | `render_shadow` | Source, blocker and receiver separation, ray offsets and umbra margins | 光源、遮挡物和接收面的间距、光线偏移及本影余量 |

[Measured diagrams 测量图](mcp.md#measured-diagrams) · [Coordinates and transformations 坐标与变换](mcp.md#coordinates-and-transformations) · [Shadows 阴影](mcp.md#shadow-diagrams) · [Geometry.lean](../src/lean/Geometry.lean) · [Shadow.lean](../src/lean/Shadow.lean)

## Networks and logic 网络与逻辑

| `op` | MCP | What Lean covers | Lean 核验范围 |
| --- | --- | --- | --- |
| `network` | `render_relationships` | Unique links, declared self-loops, reachability, neighbors, shortest paths, waypoints and requested branch checks | 连线唯一性、自环声明、可达性、邻接点、最短路径、途经点和指定的分支检查 |
| `flow` | `render_relationships` | Route coverage, direction, junctions and blocked paths | 路径覆盖、方向、交汇点与阻断路径 |
| `circuit` | `render_relationships` | Terminal order, polarity, switch state, load references and branch independence | 接线端顺序、极性、开关状态、负载引用与支路独立性 |
| `routes` | `render_relationships` | Stop and directed leg coverage, distinct colors and unique legs per service | 站点与有向路段的覆盖、线路颜色区分及单条线路内路段的唯一性 |
| `logic` | `render_relationships` | Gate input counts and signal propagation with known or unknown levels | 逻辑门输入数量及已知、未知电平的传播 |

**[Gates 逻辑门](../src/lean/Gates.lean)** · `not`, `and`, `or`, `xor`, `nand`, `nor`, `xnor`.

[Networks and routes 网络与路线](mcp.md#networks-and-routes) · [Circuit checks 电路核验](mcp.md#circuit-checks-and-legends) · [DirectedGraph.lean](../src/lean/DirectedGraph.lean)

## Text and sketches 文本与草图

| `op` | MCP | What Lean covers | Lean 核验范围 |
| --- | --- | --- | --- |
| `annotate` | `compose_board` | Literal occurrences, line boundaries, nested spans, insertion anchors, copies, speaker arrows and allowed grammatical tags | 逐处核对原文、行界、标注嵌套、插入点、复制的词、说话人箭头与语法标签词表 |
| `sketch` | `compose_board` | Caption limits and declared references. Independent reviews can also check ownership, positions and arrow direction. | 图注长度与已声明的引用。独立复核还可检查图注归属、相对位置和箭头方向。 |

[Text examples 文本示例](mcp.md#text-annotations) · [Sketch references 草图引用](mcp.md#sketch-objects-and-pointers) · [Linglib vocabulary 词表](lean-runtime.md#linglib-vocabularies) · [Intent.lean](../src/lean/Intent.lean)

## Shared checks 共用核验

These [MCP tools](mcp.md#tools-and-resources) also participate in checks outside the `op` list. A `validate_*` call checks a structured reading. The application separately compares it with the source and the proposed result. Direct tool arguments skip model review.

以下工具还参与跨操作核验。`validate_*` 检查结构化解读，应用再把解读与原文、候选结果进行比对。直接传给工具的参数跳过模型复核。

| Tools or feature 工具或功能 | Scope | 核验范围 |
| --- | --- | --- |
| `validate_statement`, `validate_operands` | [Independent readings](lean-runtime.md#guard-audit) of hypotheses, quantities, units, requested outputs and quiz targets | 独立核对假设、数值、单位、所求结果及测验目标 |
| `validate_sources`, `validate_text_marks`, `validate_word_copy`, `validate_copy_link` | [Source and occurrence checks](mcp.md#text-marks-and-quotations), copied words, gaps and arrow direction | 原文、词语位置、复制内容、插入点和箭头方向 |
| `validate_claims`, `validate_component`, `validate_response` | [Readings](mcp.md#reading-checks) of claims, cited evidence, selected fields, language and explicit self-loops | 量化陈述、引文证据、所选字段、语言及明确声明的自环 |
| `validate_relations`, `validate_network`, `validate_sketch` | Link endpoints, directed edges, branch roles, object references and [spatial relations](mcp.md#relationship-checks) | 连线端点、有向边、分支角色、对象引用与空间关系 |
| `render_graphic` | Reuses applicable chart and graph checks for supplied data. Rendering and text measurement remain outside the proof. | 对传入数据复用图表和图论检查，证明范围不包括渲染和文本测量 |
| `generate_lesson`, `ask_tutor` | [Page and step order](../src/lean/LessonHistory.lean), [lesson checks](../src/lean/LessonGuard.lean) and [which marks replay reveals](../src/lean/LessonView.lean) | 页码与步骤顺序、课程内容约束、回放时可见的笔画 |
| [30° ramp 斜面](../src/lean/Incline.lean) | Generated equations and force directions for the built-in lesson | 内置斜面课使用生成的方程和力的方向规则 |
| [Card layouts 卡片布局](../src/lean/BoardLayout.lean) | Generated frame and connector positions for supported layouts | 为支持的布局生成卡片位置与连接点 |
| `wb_reverse`, `wb_place_relative`, `wb_repair_layout` | Reversed endpoints, eligible object pairs and [rectangle containment and separation](../src/lean/BoardRepair.lean). The browser measures boxes and chooses candidates. | 连线端点反向、对象配对、矩形包含与间距。浏览器测量边界并选择候选位置。 |

## Other operations 其他操作

The following IDs complete the registry. The direct calls rely on host code for the results below. A separate review or a later rendering step can still apply shared rules.

以下操作的直接调用由应用代码处理。独立复核或后续渲染仍可使用共用规则。

| `op` | MCP | Host responsibility | 应用负责的部分 |
| --- | --- | --- | --- |
| `wave` | `render_plot` | Sine and cosine samples | 正弦与余弦采样 |
| `square` | `render_plot` | Plotting y = x² | 绘制抛物线 y = x² |
| `rotary` | `render_plot` | Rotating position vectors | 旋转位置向量示意图 |
| `vectors` | `render_plot` | Arrow coordinates from length and angle | 按长度和角度计算箭头坐标 |
| `sequence` | `compose_board` | Message order and drawing for two participants | 两人之间的消息顺序和时序图 |
| `image` | `compose_board` | Suggesting an illustration | 提出配图建议 |
| `cards` | `compose_cards` | Card fields and content | 卡片字段和内容 |
| `answer` | `compose_reply` | Free-form text | 自由文本回答 |
| `motion` | `compose_reply` | Request to switch the direction of motion on the ramp | 提出改变斜面运动方向的请求 |

Planning and service tools (`plan_diagram`, `validate_diagram`, `plan_outline`, `generate_illustration`, `illustration_status`, `get_status`) make no proof claim. The browser handles [scene access and edits](mcp.md#editing-a-shared-section) through `wb_get_scene`, `wb_move`, `wb_move_group`, `wb_resize`, `wb_update_text`, `wb_connect`, `wb_delete` and `wb_relate`. Shared checks on object kinds do not certify an entire edit.

规划、配图与状态查询工具不提供形式化证明。场景读取、移动、缩放、改字、连线、删除和关系编辑由浏览器执行。对象类型通过核验，也不能证明整次编辑正确。

## Worksheets 学科计算

| Subject 学科 | Exact 精确 · `lean_library` | Estimates 估算 · `python_library` | Resource ID 资源 ID |
| --- | ---: | ---: | --- |
| [Classical physics 经典物理](#classical-physics-经典物理) | 20 | 6 | `classical` |
| [Relativity 相对论](#relativity-相对论) | 13 | 6 | `relativity` |
| [Quantum physics 量子物理](#quantum-physics-量子物理) | 10 | 6 | `quantum` |
| [Mathematics 数学](#mathematics-数学) | 16 | 6 | `mathematics` |
| [Chemistry 化学](#chemistry-化学) | 13 | 6 | `chemistry` |
| [Biology 生物学](#biology-生物学) | 12 | 6 | `biology` |
| **Total 合计** | **84** | **36** | |

**Exact** worksheets use [Lean formulas](../src/lean/Library.lean) and retain rational numbers and square roots. **Estimates** use [Lean rules](../src/lean/Numerical.lean) to check the inputs, output bounds and displayed precision of [Python floating-point calculations](../src/subjects/numerical). Each result symbol is shown in the order returned. Where a worksheet accepts a shared length unit, the corresponding area uses its square.

**精确计算**按 Lean 公式保留分数和根式。**数值估算**先按 Lean 规则核验输入，Python 计算浮点近似值后再核验结果范围和显示精度。表中符号按返回顺序列出。若指定了共用长度单位，对应面积使用该单位的平方。

For input names, domains, units and formulas, append the resource ID to `whitescroll://lean/` or `whitescroll://python/`. These [MCP commands](mcp.md#try-a-local-call) list all exact and numerical mathematics worksheets without a model.

要查看参数名、取值范围、单位和公式，请将资源 ID 接在上述地址后。以下命令可离线查看数学学科的两类计算，无需调用模型。

```sh
python -B -m src.mcp resources whitescroll://lean/mathematics
python -B -m src.mcp resources whitescroll://python/mathematics
```

[Exact call 精确计算示例](mcp.md#lean-subject-library) · [Numerical call 数值估算示例](mcp.md#python-subject-library) · [Units and rounding 单位与舍入](mcp.md#worksheet-units-and-precision) · [Input limits 输入限制](lean-runtime.md#subject-library)

### Classical physics 经典物理

**Exact 精确计算** · `lean_library`

| `op` | Result | 计算内容 | Output 输出 |
| --- | --- | --- | --- |
| `ohm_ir` | Voltage drop and power from current and resistance | 由电流和电阻求电压降与功率 | `U` V, `P` W |
| `ohm_vr` | Current and power from voltage and resistance | 由电压和电阻求电流与功率 | `I` A, `P` W |
| `ohm_vi` | Resistance and power from positive voltage and current | 由正电压和正电流求电阻与功率 | `R` Ω, `P` W |
| `momentum` | Signed linear momentum | 一维动量 | `p` kg·m/s |
| `impulse` | Impulse from constant or average force | 恒力或平均力的冲量 | `J` N·s |
| `relative_velocity` | Velocity in a moving frame (Galilean) | 伽利略变换下的相对速度 | `v′` m/s |
| `force_components` | Components and magnitude of two forces combined | 两个共面力的合力分量与大小 | `Fₓ` N, `Fᵧ` N, `\|F\|` N |
| `acceleration` | Acceleration from net force | 由合力求加速度 | `a` m/s² |
| `projectile` | Displacement and vertical velocity without drag | 无阻力抛体的位移与竖直速度 | `Δx` m, `Δy` m, `vᵧ` m/s |
| `work_2d` | Work by a constant planar force | 平面内恒力做的功 | `W` J |
| `mean_power` | Average mechanical power | 平均机械功率 | `P` W |
| `gravity_energy` | Potential energy change in uniform gravity | 匀强重力场中的势能变化 | `ΔU` J |
| `spring` | Hooke’s law and stored energy | 弹簧的回复力与弹性势能 | `F` N, `U` J |
| `spring_frequency` | Angular frequency of an undamped spring oscillator | 无阻尼弹簧振子的角频率 | `ω` rad/s |
| `circular_motion` | Centripetal acceleration and force | 向心加速度与向心力 | `aᵣ` m/s², `Fᵣ` N |
| `torque_2d` | Torque about the origin, positive counterclockwise | 相对原点的力矩，逆时针为正 | `τ` N·m |
| `rigid_rotation` | Angular momentum and kinetic energy about a fixed principal axis | 绕固定主轴的角动量与转动动能 | `L` kg·m²/s, `K` J |
| `center_of_mass` | Center of mass of two points on a line | 直线上两个质点的质心位置 | `x_cm` m |
| `inelastic_collision` | Shared velocity and energy lost when two bodies stick | 完全非弹性碰撞后的共同速度与动能损失 | `v` m/s, `K_lost` J |
| `orbital_speed` | Speed in a circular Newtonian orbit | 牛顿力学下的圆轨道速率 | `v` km/s |

**Estimates 数值估算** · `python_library`

| `op` | Result | 计算内容 | Output 输出 |
| --- | --- | --- | --- |
| `pendulum_period` | Small-angle pendulum period | 小角度单摆周期 | `T` s |
| `projectile_range` | Range at equal launch and landing heights, without drag | 无阻力、等高起落的抛体射程 | `R` m |
| `work_angle` | Work from force, distance and included angle | 由力、位移大小和夹角求功 | `W` J |
| `orbital_period` | Keplerian period from the semi-major axis and GM | 由半长轴和 GM 求轨道周期 | `T` s |
| `harmonic_position` | Displacement in simple harmonic motion | 简谐运动的位移 | `x` m |
| `damped_envelope` | Amplitude of an exponentially damped oscillation | 指数衰减振动的振幅包络 | `A` m |

### Relativity 相对论

**Exact 精确计算** · `lean_library`

| `op` | Result | 计算内容 | Output 输出 |
| --- | --- | --- | --- |
| `lorentz_factor` | Lorentz factor from velocity in units of c | 由速度与光速之比求洛伦兹因子 | `γ` |
| `time_dilation` | Lab time from a moving clock’s proper time | 由运动时钟的固有时求实验室时间 | `Δt` s |
| `length_contraction` | Length parallel to the motion in the lab frame | 实验室系中沿运动方向收缩后的长度 | `L` m |
| `velocity_addition` | Collinear relativistic velocity addition | 共线速度的相对论合成 | `β_lab` c |
| `spacetime_interval` | Squared spacetime interval with positive time term | 时间项取正的时空间隔平方 | `s²` m² |
| `lorentz_boost` | Time and position under a one-axis Lorentz boost | 一维洛伦兹变换后的时空坐标 | `ct′` m, `x′` m |
| `relativistic_motion` | Total energy and signed momentum of a massive particle | 有质量粒子的总能量与一维动量 | `E` MeV, `p` MeV/c |
| `mass_energy` | Rest energy from mass and light speed | 由质量和光速求静能 | `E₀` MJ |
| `energy_momentum` | Total energy from rest energy and momentum | 由静能和动量求总能量 | `E` MeV |
| `relativistic_doppler` | Longitudinal Doppler frequency, positive β for recession | 纵向多普勒接收频率，远离时 β 为正 | `f` Hz |
| `schwarzschild_radius` | Schwarzschild radius from GM and light speed | 由 GM 和光速求史瓦西半径 | `rₛ` km |
| `gravitational_time` | Local static clock time from time at infinity | 由无穷远处时间求静止时钟的固有时 | `Δτ` s |
| `gravitational_redshift` | Frequency at infinity from a static emitter | 静止光源在无穷远处观测到的频率 | `f∞` Hz |

**Estimates 数值估算** · `python_library`

| `op` | Result | 计算内容 | Output 输出 |
| --- | --- | --- | --- |
| `rapidity` | Signed rapidity from velocity | 由速度求快度 | `η` |
| `speed_from_rapidity` | Velocity in units of c from rapidity | 由快度求以光速为单位的速度 | `v` c |
| `relative_rapidity` | Rapidity in a collinear moving frame | 共线运动参考系中的相对快度 | `Δη` |
| `aberration` | Photon direction in a moving frame | 运动参考系中的光行差角 | `θ′` ° |
| `relativistic_kinetic` | Kinetic energy from rest energy and β | 由静能和 β 求相对论动能 | `K` MeV |
| `light_deflection` | Weak-field deflection for impact parameter ≥ 100 Schwarzschild radii | 瞄准距离至少为史瓦西半径 100 倍时的弱场光偏折角 | `α` rad |

### Quantum physics 量子物理

**Exact 精确计算** · `lean_library`

| `op` | Result | 计算内容 | Output 输出 |
| --- | --- | --- | --- |
| `born_probability` | Basis probabilities of a normalized qubit | 已归一化量子比特的测量概率 | `P(0)`, `P(1)` |
| `qubit_weights` | Basis probabilities after normalizing nonzero amplitudes | 将非零态归一化后的测量概率 | `P(0)`, `P(1)` |
| `spin_z` | Mean and variance of Pauli Z | 泡利 Z 算符的期望与方差 | `⟨Z⟩`, `Var(Z)` |
| `two_level_energy` | Mean and variance of energy in a two-level system | 二能级系统的能量期望与方差 | `⟨E⟩` eV, `Var(E)` eV² |
| `interference` | Intensity from two coherent complex amplitudes | 两个相干复振幅叠加后的强度 | `I` a.u. |
| `photon_energy` | Photon energy from frequency and Planck’s constant | 由频率和普朗克常量求光子能量 | `E` eV |
| `de_broglie` | Matter wavelength from momentum | 由动量求德布罗意波长 | `λ` nm |
| `box_energy` | Energy level in a 1D infinite well, starting at n = 1 | 一维无限深势阱能级，n 从 1 开始 | `Eₙ` eV |
| `oscillator_energy` | Harmonic oscillator energy, starting at n = 0 | 谐振子能级，n 从 0 开始 | `Eₙ` eV |
| `uncertainty_bound` | Lower bound on momentum uncertainty | 动量不确定度下限 | `min σₚ` eV·fs/nm |

**Estimates 数值估算** · `python_library`

| `op` | Result | 计算内容 | Output 输出 |
| --- | --- | --- | --- |
| `spin_projection` | Spin-up probability along a rotated axis for spin ½ | 自旋 ½ 粒子沿旋转后轴向测得向上的概率 | `P(+)` |
| `phase_interference` | Interference intensity from a relative phase | 由相位差求干涉强度 | `I` a.u. |
| `rabi_transition` | Resonant two-level transition probability | 共振驱动下的二能级跃迁概率 | `P` |
| `box_density` | Position probability density in an infinite well | 无限深势阱内的位置概率密度 | `ρ` 1/nm |
| `bloch_vector` | Cartesian components of a pure qubit’s Bloch vector | 纯态量子比特的布洛赫向量分量 | `X`, `Y`, `Z` |
| `fringe_visibility` | Fringe visibility of two coherent beams | 两束相干光的条纹可见度 | `V` |

### Mathematics 数学

**Exact 精确计算** · `lean_library`

| `op` | Result | 计算内容 | Output 输出 |
| --- | --- | --- | --- |
| `determinant` | Determinant of a 2 × 2 matrix | 二阶行列式 | `det` |
| `linear_system` | Unique solution of two linear equations in two unknowns | 二元一次方程组的唯一解 | `x`, `y` |
| `quadratic_vertex` | Discriminant and vertex coordinates | 二次函数的判别式与顶点坐标 | `D`, `xᵥ`, `yᵥ` |
| `quadratic_derivative` | Quadratic value and derivative at a point | 二次函数在指定点的函数值与导数 | `f(x)`, `f′(x)` |
| `quadratic_integral` | Signed definite integral of a quadratic | 二次函数的定积分 | `∫f dx` |
| `vector_products` | Planar dot product and signed determinant | 平面向量点积与有向行列式 | `u·v`, `det` |
| `vector_magnitude` | Magnitude from two Cartesian components | 由两个直角坐标分量求向量长度 | `r` |
| `point_distance` | Distance between two points in the plane | 平面两点间的距离 | `d` |
| `line_slope` | Slope and vertical intercept of a nonvertical line | 非竖直直线的斜率与纵截距 | `m`, `k` |
| `rectangle_area` | Area from perpendicular sides in metres | 长方形的长和宽以米表示，面积以平方米表示 | `A` |
| `triangle_area` | Area from three sides using Heron’s formula | 用海伦公式由三边求面积 | `A` |
| `complex_product` | Real and imaginary parts of a complex product | 复数乘积的实部与虚部 | `Re`, `Im` |
| `arithmetic_series` | Nth term and partial sum of an arithmetic progression | 等差数列第 n 项与前 n 项和 | `aₙ`, `Sₙ` |
| `weighted_mean` | Weighted mean of two values | 两个数的加权平均值 | `μ` |
| `event_union` | Probability of a union accounting for overlap | 考虑交集的并集概率 | `P(A∪B)` |
| `conditional_probability` | Conditional probability from joint and marginal probabilities | 由联合概率和边缘概率求条件概率 | `P(A\|B)` |
| `bayes` | Posterior probability from a prior and two likelihoods | 由先验概率和两个似然值求后验概率 | `P(A\|B)` |

**Estimates 数值估算** · `python_library`

| `op` | Result | 计算内容 | Output 输出 |
| --- | --- | --- | --- |
| `log_base` | Logarithm in a specified base | 指定底数的对数 | `y` |
| `polar_coordinates` | Radius and principal angle from Cartesian coordinates | 直角坐标对应的极径与极角主值 | `r`, `θ` ° |
| `normal_cdf` | Normal cumulative probability | 正态分布累积概率 | `P(X≤x)` |
| `triangle_angle` | Angle between two sides given all three lengths | 由三边求指定夹角 | `θ` ° |
| `regular_polygon` | Regular polygon area from side count and length | 由边数和边长求正多边形面积 | `A` |
| `circular_sector` | Arc length and sector area from radius and angle | 由半径和圆心角求弧长与扇形面积 | `s`, `A` |

### Chemistry 化学

**Exact 精确计算** · `lean_library`

| `op` | Result | 计算内容 | Output 输出 |
| --- | --- | --- | --- |
| `molar_mass` | Molar mass from mass and amount | 由质量和物质的量求摩尔质量 | `M` g/mol |
| `sample_mass` | Sample mass from amount and molar mass | 由物质的量和摩尔质量求样品质量 | `m` g |
| `density` | Mass per unit volume | 质量密度 | `ρ` g/mL |
| `mass_percent` | Mass percentage of a component | 组分的质量百分比 | `w` % |
| `mole_fraction` | Mole fraction of the first component in a binary mixture | 二元混合物中第一组分的摩尔分数 | `x₁` |
| `stoichiometry` | Product amount from reactant consumption and coefficients | 由反应物消耗量和化学计量数求产物的物质的量 | `nₚ` mol |
| `percent_yield` | Actual yield as a percentage of theoretical yield | 实际产量占理论产量的百分比 | `Y` % |
| `mix_concentration` | Concentration after mixing the same solute with additive volumes | 同种溶质且体积可加时的混合浓度 | `c` mol/L |
| `ideal_gas_pressure` | Ideal gas pressure | 理想气体压强 | `P` kPa |
| `combined_gas` | Final pressure of a fixed amount of ideal gas | 一定量理想气体的末态压强 | `P₂` kPa |
| `calorimetry` | Heat transfer at constant specific heat without phase change | 比热容恒定且无相变时的吸放热量 | `Q` J |
| `gibbs_energy` | Molar Gibbs energy change at constant temperature | 恒温下的摩尔吉布斯能变 | `ΔG` J/mol |
| `equilibrium_ratio` | Equilibrium constant from activities for A + B ⇌ C | 由平衡活度求 A + B ⇌ C 的平衡常数 | `K` |

**Estimates 数值估算** · `python_library`

| `op` | Result | 计算内容 | Output 输出 |
| --- | --- | --- | --- |
| `ph_from_activity` | pH from hydrogen ion activity | 由氢离子活度求 pH | `pH` |
| `buffer_ph` | Buffer pH from pKa and a conjugate pair’s activities | 由 pKa 和共轭酸碱对的活度求缓冲液 pH | `pH` |
| `beer_lambert` | Decadic absorbance from transmittance | 由透射比求吸光度 | `A` |
| `first_order_remaining` | Amount remaining under first-order decay | 一级反应后剩余的物质的量 | `n` mol |
| `arrhenius_rate` | First-order Arrhenius rate coefficient | 按阿伦尼乌斯方程求一级反应速率常数 | `k` 1/s |
| `equilibrium_gibbs` | Standard molar Gibbs energy change from equilibrium constant | 由平衡常数求标准摩尔吉布斯能变 | `ΔG°` J/mol |

### Biology 生物学

**Exact 精确计算** · `lean_library`

| `op` | Result | 计算内容 | Output 输出 |
| --- | --- | --- | --- |
| `population_density` | Population per unit area | 单位面积的种群数量 | `D` individuals/km² |
| `population_balance` | Final census after births, deaths and migration | 计入出生、死亡和迁移后的种群数量 | `N′` |
| `mark_recapture` | Lincoln–Petersen estimate for a closed population | 用标志重捕法估计封闭种群数量 | `N̂` |
| `survival_fraction` | Fraction of the initial cohort surviving | 初始群体的存活比例 | `s` |
| `trophic_efficiency` | Energy transfer between trophic levels | 营养级间的能量传递效率 | `η` % |
| `net_productivity` | Net primary productivity after respiration | 扣除呼吸消耗后的净初级生产力 | `NPP` g C/m²/yr |
| `leaf_area_index` | One-sided leaf area per ground area | 单位地面面积上的单面叶面积 | `LAI` |
| `allele_frequency` | Frequency of allele A in a diploid population | 二倍体种群中等位基因 A 的频率 | `p` |
| `hardy_weinberg` | Genotype probabilities at Hardy–Weinberg equilibrium | 哈代–温伯格平衡下的基因型概率 | `P(AA)`, `P(Aa)`, `P(aa)` |
| `mendelian_cross` | Genotype probabilities from independent parental transmission | 双亲独立传递等位基因时的基因型概率 | `P(AA)`, `P(Aa)`, `P(aa)` |
| `simpson_diversity` | Gini–Simpson diversity of three groups | 三组的基尼–辛普森多样性指数 | `1−D` |
| `microscope_scale` | Linear magnification from image and object lengths | 由像长与物长求线放大率 | `M` × |

**Estimates 数值估算** · `python_library`

| `op` | Result | 计算内容 | Output 输出 |
| --- | --- | --- | --- |
| `shannon_diversity` | Shannon diversity of three groups in nats | 三组的香农多样性指数，采用自然对数 | `H` nat |
| `species_area` | Expected species richness after an area change | 面积变化后的预期物种数 | `S′` |
| `population_projection` | Continuous growth at a constant per-capita rate | 种群个体平均增长率恒定时的连续增长预测 | `N` |
| `population_doubling` | Doubling time from an annual growth factor | 由年增长倍数求种群翻倍时间 | `t₂` yr |
| `population_logistic` | Logistic growth with a fixed carrying capacity | 环境容纳量固定时的逻辑斯蒂增长预测 | `N` |
| `canopy_light` | Fraction of light transmitted through a uniform canopy | 均匀冠层的透光率 | `T` |

## Worked examples 核验示例

In the [full app](../README.md#set-up-the-full-app), the model proposes a tool call. For supported tasks, a separate call asks the model to read the original request without seeing the proposed answer. WhiteScroll uses [rules defined in Lean](../src/lean/Guards.lean) to compare specific details from both readings. If they disagree, WhiteScroll requires fresh confirmation before applying a correction, then checks the result again. Unresolved disagreements block the result.

在[完整版](../README.zh-CN.md#接入模型自由追问)中，模型先提出工具调用方案。对于支持独立复核的任务，WhiteScroll 会另行调用模型，让它在看不到候选答案的情况下重读原文，再用 [Lean 规则](../src/lean/Guards.lean)比较两次解读。需要纠正时，系统会再次独立确认并复核改动。分歧仍未解决时，白板不会展示该结果。

### Natural-language annotation 自然语言标注

> Label both uses of “fish” by part of speech in the sentence “We fish for fish.”

The first **fish** is a verb and the second is a noun. [`annotate`](#text-and-sketches-文本与草图) tracks each occurrence by its character positions in the original sentence, counting spaces. The marks must cover **4–7** and **13–16**, and each label must match the independent review of that occurrence.

Suppose the draft labels both words “verb” but an independent reading assigns `VERB` and `NOUN`. WhiteScroll rejects the shared label. [Lean checks](../src/lean/Annotation.lean) that the tags belong to the [Linglib vocabulary](lean-runtime.md#linglib-vocabularies). The model still makes the grammatical judgment.

> 请在“她画了一幅画。”中分别标出两个“画”的词性。

第一个“画”是动词，第二个“画”是名词。WhiteScroll 的 [`annotate`](#text-and-sketches-文本与草图) 操作按原文中的位置区分这两个字。标记要分别落在**第 2 个字**和**第 6 个字**上，每个标签都要与该位置的独立复核结果一致。

如果模型把两处都标成“动词”，独立分类时却分别给出 `VERB` 和 `NOUN`，系统就会拒绝共用这个标签。[Lean 核对](../src/lean/Annotation.lean)词性代码是否属于 [Linglib 词表](lean-runtime.md#linglib-vocabularies)，并检查标签分组是否与分类一致。具体词性仍由模型根据上下文判断。

### Physics calculations 物理计算

> A cart has an initial velocity of 7 m/s and a constant acceleration of −2 m/s². Find only its displacement after 5 s.

1. An independent reading extracts the **initial velocity, acceleration and duration** without seeing the proposed values. A proposal using +2 m/s² fails the comparison with −2 m/s².
2. [`motion_1d`](#calculations-计算) computes both final velocity and displacement. Both reviews must select **displacement alone**. A correct velocity of −3 m/s would answer a different question.
3. The board shows `Δx = u t + a t² / 2` and the tool’s result, **Δx = 10 m**. [Lean proves](../src/lean/Science.lean) that this formula agrees with the tool’s average-velocity calculation for constant acceleration.

> 一辆小车的初速度为 7 m/s，以 −2 m/s² 的恒定加速度行驶 5 s。只求这段时间内的位移。

1. 模型在看不到候选数值的情况下，独立提取**初速度、加速度和时间**。如果工具参数把 −2 m/s² 写成了 +2 m/s²，就无法通过比对。
2. [`motion_1d`](#calculations-计算) 同时算出末速度和位移。两次复核都必须**只选位移**。即使末速度 −3 m/s 算对了，也没有回答位移是多少。
3. 白板显示公式 `Δx = u t + a t² / 2` 和工具算出的结果 **Δx = 10 m**。[Lean 已证明](../src/lean/Science.lean)，在加速度恒定的条件下，这个公式与工具按平均速度计算位移的公式等价。

### Input boundaries 输入范围

**The same input can pass one check and fail another.** For (3, 4), `vector_magnitude` returns **5** exactly and `polar_coordinates` estimates the angle as **53.13°**. At (0, 0), the length is **0** and the angle is undefined, so the polar calculation rejects the input.

**同一组输入能否通过核验，取决于要求的量。** 对于 (3, 4)，`vector_magnitude` 算出的长度恰好是 **5**，`polar_coordinates` 算出的极角约为 **53.13°**。对于 (0, 0)，长度为 **0**，但极角无定义，因此极坐标计算会拒绝这组输入。

[Try a relativity input boundary in Python · 用 Python 验证相对论公式的输入范围](mcp.md#check-an-input-boundary)
