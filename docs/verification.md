# What Whitescroll checks

[Overview](../README.md) · [中文说明](#中文说明)

## How Lean checks LLM inputs and outputs

In the [full app](../README.md#set-up-the-full-app), the model proposes a tool call. For supported tasks, a separate call asks the model to read the original request without seeing the proposed answer. Whitescroll uses [rules defined in Lean](../src/lean/Guards.lean) to compare specific details from both readings. If they disagree, Whitescroll requires fresh confirmation before applying a correction, then checks the result again. Unresolved disagreements block the result.

### Natural-language annotation

> Label both uses of “fish” by part of speech in the sentence “We fish for fish.”

The first **fish** is a verb and the second is a noun. Whitescroll tracks each occurrence by its character positions in the original sentence, counting spaces. The marks must cover **4–7** and **13–16**, and each label must match the independent review of that occurrence.

Suppose the draft labels both words “verb” but an independent reading assigns `VERB` and `NOUN`. Whitescroll rejects the shared label. [Lean checks](../src/lean/Annotation.lean) that the tags belong to the [Linglib vocabulary](lean-runtime.md#linglib-vocabularies). The model still makes the grammatical judgment.

### Physics calculations

> A cart has an initial velocity of 7 m/s and a constant acceleration of −2 m/s². Find only its displacement after 5 s.

1. An independent reading extracts the **initial velocity, acceleration and duration** without seeing the proposed values. A proposal using +2 m/s² fails the comparison with −2 m/s².
2. The `motion_1d` operation computes both final velocity and displacement. Both reviews must select **displacement alone**. A correct velocity of −3 m/s would answer a different question.
3. The board shows `Δx = u t + a t² / 2` and the tool’s result, **Δx = 10 m**. [Lean proves](../src/lean/Science.lean) that this formula agrees with the tool’s average-velocity calculation for constant acceleration.

These checks establish consistency between structured readings. Two model calls can still share a misreading. [See what else gets checked](#what-gets-checked).

## What gets checked

| Task | What the rules check |
| --- | --- |
| [Text annotations](mcp.md#text-annotations) | Brackets stay on one line and can nest. A speaker arrow must start at the declared speaker and point to the opening of the quotation. |
| [Calculations and lessons](lean-runtime.md#guard-audit) | The reviewer must confirm the goal, givens, conditions and units. A guided calculation uses the same tool result for the worked example and quiz answer. |
| [Circuit comparisons](mcp.md#switch-comparisons) | Changing one switch must leave every other switch in its original state. |
| [Directed graphs](mcp.md#networks-and-routes) | Duplicate directed edges are rejected. Missing branches are checked when the corresponding checks are enabled. |
| [Charts](lean-runtime.md#checked-charts-and-axis-crossings) | A percentage change from zero must appear as undefined. |
| [Linear proofs](lean-runtime.md#linear-theorems) | Both readings must agree on the domain, variables, assumptions and conclusion. Native Lean must prove the formal implication before Draw or Chat presents it as verified. |

The [subject library](mcp.md#python-subject-library) has 83 exact and 36 floating-point operations. Both use input constraints defined in Lean. **Ordinary prose and floating-point estimates have no formal proof.** [Try one accepted and one rejected input](mcp.md#check-an-input-boundary).

The startup check reports `"lean": "lean"` for native Lean or `"lean": "generated"` for portable execution with generated rules. Only native Lean can verify a new proof. [Choose a backend](lean-runtime.md#choose-a-backend).

## 中文说明

## Lean 如何核验模型的输入和输出

在[完整版](../README.zh-CN.md#接入模型自由追问)中，模型先提出工具调用方案。对于支持独立复核的任务，Whitescroll 会另行调用模型，让它在看不到候选答案的情况下重读原文，再用 [Lean 规则](../src/lean/Guards.lean)比较两次解读。需要纠正时，系统会再次独立确认并复核改动。分歧仍未解决时，白板不会展示该结果。

### 自然语言标注

> 请在“她画了一幅画。”中分别标出两个“画”的词性。

第一个“画”是动词，第二个“画”是名词。Whitescroll 按原文中的位置区分这两个字。标记要分别落在**第 2 个字**和**第 6 个字**上，每个标签都要与该位置的独立复核结果一致。

如果模型把两处都标成“动词”，独立分类时却分别给出 `VERB` 和 `NOUN`，系统就会拒绝共用这个标签。[Lean 核对](../src/lean/Annotation.lean)词性代码是否属于 [Linglib 词表](lean-runtime.md#linglib-vocabularies)，并检查标签分组是否与分类一致。具体词性仍由模型根据上下文判断。

### 物理计算

> 一辆小车的初速度为 7 m/s，以 −2 m/s² 的恒定加速度行驶 5 s。只求这段时间内的位移。

1. 模型在看不到候选数值的情况下，独立提取**初速度、加速度和时间**。如果工具参数把 −2 m/s² 写成了 +2 m/s²，就无法通过比对。
2. `motion_1d` 同时算出末速度和位移。两次复核都必须**只选位移**。即使末速度 −3 m/s 算对了，也没有回答位移是多少。
3. 白板显示公式 `Δx = u t + a t² / 2` 和工具算出的结果 **Δx = 10 m**。[Lean 已证明](../src/lean/Science.lean)，在加速度恒定的条件下，这个公式与工具按平均速度计算位移的公式等价。

这些检查能确认两次解读给出的结构化信息一致。模型仍可能两次都读错题意。[了解其他核验项目](#白板能核对什么)。

## 白板能核对什么

| 任务 | 核验规则 |
| --- | --- |
| [文本标注](mcp.md#text-annotations) | 括号可以嵌套，但不能跨行。说话人的箭头必须从指定的说话人指向引文开头。 |
| [计算与课程](lean-runtime.md#guard-audit) | 复核时要确认目标、已知量、条件和单位。引导课中的计算例题和测验答案采用同一次工具调用的结果。 |
| [电路对比](mcp.md#switch-comparisons) | 改动一个开关时，其他开关必须保持原来的状态。 |
| [有向图](mcp.md#networks-and-routes) | 重复的有向边会被拒绝。只有启用相应检查时，系统才会核对是否缺少分支。 |
| [图表](lean-runtime.md#checked-charts-and-axis-crossings) | 初始值为零时，图中须注明百分比变化无定义。 |
| [线性命题证明](lean-runtime.md#linear-theorems) | 两次解读中的数域、变量、假设和结论须一致。只有原生 Lean 证明了形式化命题，Draw 或 Chat 才会将其标为已验证。 |

[学科库](mcp.md#python-subject-library)包含 83 个精确运算和 36 个浮点运算。两类运算都按 Lean 定义的规则检查输入约束。**普通讲解和浮点近似值没有形式化证明。** [试试一个正常输入和一个被拒绝的输入](mcp.md#check-an-input-boundary)。

## Lean 运行时

[Lean 运行时](lean-runtime.md#choose-a-backend)默认从 PATH 查找 Lean，也可以在 `paths.lean` 或 `WHITESCROLL_LEAN` 中指定 Lean 4.22.0 可执行文件。启动检查显示 `"lean": "lean"` 时使用原生 Lean，显示 `"lean": "generated"` 时使用由 Lean 生成的本地规则。只有原生 Lean 能核验新的证明。
