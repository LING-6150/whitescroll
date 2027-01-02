"""One typed calculation per ordinary guided page, independent of illustrations."""
from fractions import Fraction
from itertools import combinations

from .. import lesson_diagnostics as diagnostics
from ..lean import guards
from ..engine.confirmation import decimal_literals, supplied_literals
from ..engine.operation_spec import SECTION_ROLES, calculation_operations as operations, calculation_menu
from .lesson_validation import SlideError, lesson_text, slide_field


def uses_call(data):
    return bool(data.get("sceneVersion") and not data.get("svg") and not data.get("ramp"))


def followup(data):
    """A continuation has an ordered public history. It cannot supply calculation inputs."""
    return bool(uses_call(data) and data.get("pastSteps") and not data.get("priorStudy")
                and data.get("priorQuestions"))


def instructions():
    return """
You teach the requested topic by selecting a typed tool. Identify the task from topic
before considering the purpose of the current slide. Build a separate heading for each
page of the class. For Auto choose a slide_count from 3 to 12. Use only JSON.
Choose the calculation field BEFORE composing a lesson. It is required on every page.
For a numerical task solve the complete problem on the opening page. For a single
worked example, the minimum Auto length provides room for the full solution, a
conceptual application and a self-test. Add sections only for distinct learning goals.
Never use a page just to repeat the worksheet or its conclusion.
Use rectangle_area to find a rectangle's area in square metres from two known
perpendicular sides. It explains the square unit. Preserve the stated width as widthM
and use the other dimension for lengthM. Never swap named inputs to make one the
longer side. The calculator only shows arithmetic.
Use density for mass in grams and volume in mL or cm³. Each mL is one cm³.
Use volumeML for either volume unit. The ordinary lesson shows both g/mL and
g/cm³ on its result card. Never put a unit in a format field.
For a pie chart use pie with angles listing only requested central angles.
For a line or bar plot and calculations on the same observations use chart with work, never
statistics alone. Use type bar for categories. Include the matching shared measurement
unit as yLabel and work.yUnit. Use the original category names and measurements.
Use divisibility_probability for inclusive or joint uniform divisibility tests.
Use sum_draw for a probability about the sum of independent uniform integer draws.
Use integer_draw for exclusive conditions, endings and other supported integer tests.
Use finite_draws for uniform draws from disjoint groups. Use weighted_integer for a weight
rule on labels and weighted_draws for explicit per-item weights on groups or outcomes.
Give the inclusive endpoints and original divisors. Let the worksheet count the outcomes.
The kinetic energy worksheet explains the square law at fixed mass. The series_dc
worksheet includes a labelled circuit, current, individual drops and their explanation
for a single unmodified circuit. For a given voltage across parallel resistors,
parallel_dc shows all branch currents and their sum. Supply resistances in the order
of the branches. Never split requested outputs between pages.
For a vector quantity, preserve any given direction of the input in the heading,
including its physical reference. When a positive direction is given, state that
convention explicitly in the heading. A signed number alone does not name a direction.
When op is calculate, each item in args.steps has exactly kind, left, right.
For multiple answers, put the separate list of {step,name,unit} in args.results
alongside args.steps. The tool supplies every result value.
Never calculate in prose, supply computed operands or put an answer in a heading.
For a calculation keep the same opening fields through layout and imageCue if needed,
then end the JSON object with "calculation":{"op":"operation","args":{},"language":"code"}.
Use exactly the assigned header keys. Omit any top-level type or other metadata.
Set the code to zh for Chinese or en for English. Follow the requested teaching language,
otherwise use the language of the question. Provide only the original named inputs and their
units as required below. Preserve variable case and meaning across the class. Convert
each input to its named field unit, including any denominators. For each numeric
measurement field use a finite JSON number. Keep units, quotes and expressions
out of numeric fields. Never assign a derived answer to an input field or use a
heading to reinterpret a symbol. Include every
requested output. Omit steps, notes, example, question and answer. The selected
MCP tool supplies them. Prefer a matching named worksheet over generic arithmetic.
For calculate use only the necessary steps, even on a review page. Step count is independent
of the page layout. Never pad a derivation with neutral operations or invented constants.
Keep the original quantities and their units whenever compatible.
For a qualitative page set calculation to null and complete the ordinary steps and
quiz. Explain general relationships without evaluated examples, ratios or scale factors,
including quantities written in words. When necessary quantities are missing,
end the header with "calculation":{"missing":"short question about the missing facts"}.
Ask for just those inputs without numbers. End the page there, omitting all lesson
prose and quiz fields. Do not substitute a result that can be calculated from a subset.
Never invent a value or change a divisor to make an operation possible.
Never replace a worksheet with arithmetic on earlier page results.
For repeated quantities reuse the original operand or the same result ID as needed.
Do not introduce a multiplier that was never supplied.
For calculate, operands are JSON numbers from the topic (never quoted) or earlier result
IDs within the same call. A scalar answer has one unit. Use a named worksheet for
several requested quantities.
""" + calculation_menu(mode="calculation_cards")


RECALL_EXAMPLE = "concrete setup with fixed conditions and one change, no numbers, solution or answer cues"


CONTINUATION = """Teach a new conceptual section of the course in the requested language.
The opening addressed the original task. Before choosing a heading, compare the proposed
conclusion with previous (the preceding summary), earlier headings, pastSteps and priorQuestions.
Use that coverage only to avoid repetition. The original request supplies the givens.
Choose a new inference for the assigned purpose. When the learner asks how a change affects
an outcome, keep that relationship central and apply it under a different stated condition.
""" + SECTION_ROLES + """
Swapping names, describing the original trend backwards or changing only the quiz
leaves the teaching unchanged. For a comparison, ask how the same outcome differs
across two stated situations. Compare magnitudes only for like quantities in compatible
units. A change in one variable may explain a change in another without their sizes
being comparable. Check that the heading itself makes a valid claim before drafting
the notes, cards and narration. Clearly mark each hypothetical and its assumptions. Explain the
mechanism and what stays fixed. Choose a situation whose outcome follows without assuming
missing facts. A recall section applies prior ideas to new situations. Ask a different
inference in the final quiz, with its own self-contained answer. Avoid restating a card or
asking for known facts. Use calculation=null. Do not repeat the worksheet or introduce
numerical givens, answers, ratios or evaluated examples even in words. Avoid digits in new
labels and headings. Use plain descriptions instead of numbering steps. Keep the original
subject and vocabulary. Change just one relevant condition in a hypothetical, name what
stays fixed, then trace the consequence. Do not introduce a new mechanism or a new law
to explain the change. Use short, direct sentences.
Keep a measured amount separate from any unitless multiplier. Name the subject
of each comparison explicitly. Include every necessary factor when defining a
quantity. A positive factor can reduce, preserve or increase a positive
amount. In a weighted average, distinguish each weight from its product
with the value. In a quiz, prefer one directional prediction with one short reason.
State what is positive and what stays unchanged throughout the comparison.
Avoid numerical thresholds, case splits or any need to recompute the original
example. The answer should follow without knowing the original numbers.
Prefer an inference that holds for every example satisfying the stated assumptions.
When introducing new objects in a quiz or example, state the conditions they share.
Keep each claimed invariant with all its necessary conditions in the same field.
For a comparison specify what changes together and what stays fixed. A premise
introduced in notes cannot qualify a separate card or quiz.
Before inferring a strict ordering or reasoning backwards from equality, test boundary
cases such as a vanishing factor. State any necessary restriction in the question itself.
If a conclusion depends on inspecting specific values, use a different conceptual
question. Keep every original constraint unless explicitly varied. Check whether
the other quantities could also change. For each possibility you mention, make
sure it can actually happen under these conditions, including in the final quiz.
Use a neutral topic heading. The title, narration and notes are read separately.
Each must include the assumptions needed for its claims. A condition in a card
or example cannot qualify a broader claim elsewhere. When order matters, say
which positions must be preserved throughout the change. Distinguish a change
by a multiplicative factor from a percentage change. For an inverse relation
describe multiplication and division by the same factor. A positive factor may
shrink, preserve or enlarge a magnitude. State any restrictions for strict changes.
Check the smallest valid sample and any overlap between positions before generalizing.
A spoken question must state its own restrictions. For a rank comparison specify
whether an item stays on the same side of the relevant positions after sorting.
Do not infer unchanged ranks from the changed item's final position alone.
For uniform sampling, distinguish the sample space from the event. With the same
possible outcomes, explain which outcomes qualify under each rule. A relaxed rule
can leave the probability unchanged. A strict increase requires additional matches.
If the sample space changes, account for both counts, including the cases when
every outcome qualifies or none do. Keep assumptions in the quiz itself.
For symbolic problems, explain why a transformation is valid or how to check it.
Present a useful method as one option. A sequence of steps that works does not
establish that every method must follow that order. Before ruling out an alternative,
try an equivalent expression and another order of operations. Scope any criticism
to the particular invalid step and explain what it changes. Check the premise of
each question. Ask for reasoning without evaluating an example.
Distinguish two snapshots from a claim about an entire process. For constancy,
check that every intermediate state is possible. If the setup changes, specify
which objects still share a constraint and which quantities increase or decrease.
When a contribution is removed, state what remains and why it has the asserted effect.
Unchanged contributions need not cancel. State any necessary neutrality assumption
explicitly in the hypothetical. For self-tests use a neutral topic heading.
Ask each card question aloud. Leave the answer and reason for the card fact.
The fact must answer the short label and the spoken question independently.
Keep the same direction and polarity in both. State what happens in the answer
instead of leading with yes or no. With an assigned heading, ask about inferences
it leaves open.
Keep examples within the range where the original model holds. If a change would
cross a boundary where a mechanism changes direction or stops acting, choose a
comparison on the same side of that boundary. Use the same assumptions in the
example as in the explanation. A hypothetical must still be physically possible."""


def _sample_principle(work, zh):
    """Explain each validated query in the same order as its displayed result."""
    if not work or work.get("resultsOnly"):
        return None
    from ..subjects.science import statistic_label

    # Up to six measures share the notes field (220 characters).
    definitions = {
        "ascending": ("从小到大排列", "order from low to high"),
        "descending": ("从大到小排列", "order from high to low"),
        "minimum": ("取最小的数", "take the least value"),
        "maximum": ("取最大的数", "take the greatest value"),
        "sum": ("把所有观测值相加", "add all values"),
        "mean": ("总和除以个数", "divide the sum by the count"),
        "mode": ("比较每个数出现的次数", "compare how often each value occurs"),
        "median": ("排序后取正中间的数或中间两个数的平均值",
                   "sort and take the middle value or the mean of the middle pair"),
        "range": ("用最大值减去最小值", "subtract the minimum from the maximum"),
    }
    names = [statistic_label(q, "zh" if zh else "en") for q in work["queries"]]
    clauses = [name + ("，" if zh else " — ") + definitions[q][0 if zh else 1]
               for name, q in zip(names, work["queries"], strict=True)]
    note = "。".join(clauses) + "。" if zh else ". ".join(clauses) + "."
    if not zh and len(note) > 220:
        # Keep all operations, aligned to the named questions by position.
        note = ". ".join(definitions[q][1].capitalize() for q in work["queries"]) + "."
    # Even a single observation may supply only a few characters of working.
    # Make short explanations self-contained for the 40-character narration.
    if len(note) < 40:
        note = (("先保留每一次观测记录。同一个数值出现多次时，每一次都算作一项。"
                 if zh else "Keep every observation, including repeated values. ") + note)
    question = ("请依次说明下列各项的求法。" + "、".join(names) + "。" if zh else
                "How do you obtain each requested result in order (" + ", ".join(names) + ")?")
    return note, question


def _principle(op, zh, readings=(), *, work=None):
    """Return the law and a conceptual check for a typed worksheet, independent of values."""
    if op == "sum_draw":
        return (("等可能的有序结果要逐个计数。将总和满足条件的结果数除以全部结果数。", "不同次序产生相同的总和时怎样计数？")
                if zh else ("Count each equally likely ordered outcome once. Divide the number "
                            "whose sum qualifies by the total number of outcomes.",
                            "How should different orders giving the same sum be counted?"))
    if op == "weighted_integer":
        return (("把每个编号的权重计入总权重。将符合条件的所有编号的权重之和除以总权重，得到所求概率。", "为什么要按权重计算概率？")
                if zh else ("Sum the weights of all winning labels and divide by the total weight of all labels.",
                            "How does each label contribute to the winning probability?"))
    if op == "weighted_draws":
        return (("将选中组的权重除以总权重。不放回时扣除抽中物品的权重，放回则不变。各步相乘，不同路径相加。",
                 "每次抽取怎样按权重计算概率？") if zh else
                ("Divide group weight by total weight. Subtract the item's weight only without replacement. "
                 "Multiply along a path and add distinct paths.", "How do weights give each draw's probability?"))
    if op == "finite_draws":
        return (("按次序相乘各次的条件概率。顺序不限时，计入每一种不同的排列。", "怎样计算连续抽取的概率？")
                if zh else ("Multiply conditional probabilities in draw order. Count every distinct "
                            "order for an unordered event.", "How do we find the probability of successive draws?"))
    if op == "divisibility_probability":
        return (("每个整数等可能。把符合条件的整数各数一次，再除以区间内整数的总数，两个端点都要计入。",
                 "怎样从符合条件的整数个数求出概率？") if zh else
                ("Each integer is equally likely. Count each match once and divide by the number of integers, including both endpoints.",
                 "How do you turn the count of matching integers into a probability?"))
    if op == "parallel_dc":
        return (("各并联支路两端的电压相同。用 I = U/R 分别求各支路电流，再把它们相加得到电源总电流。",
                 "怎样从电源电压和各支路的电阻求出总电流？") if zh else
                ("All branches share the source voltage. Use I = U/R for each branch and add the "
                 "branch currents to find the supply current.",
                 "How do you find the supply current from the source voltage and branch resistances?"))
    if op == "series_dc":
        from ..subjects.science import series_principle
        return series_principle(zh), (
            "串联电路中，电阻两端的电压和电阻值有什么关系？" if zh else
            "How does a resistor’s voltage drop depend on its resistance in a series circuit?")
    if op == "statistics":
        return _sample_principle(work, zh)
    if op == "linear_equation":
        # The solver requires a nonzero coefficient and checks (c − b) / a.
        return (("等式两边同时减去常数项。减去负数就是加上它的相反数。再将两边同时除以未知数的非零系数。两边做相同的可逆运算，解不变。",
                 "解一元一次方程时，怎样单独留下未知数并保持等式等价？") if zh else
                ("Add the opposite of the constant to both sides. Divide both sides by the "
                 "nonzero coefficient. Both operations are reversible and preserve equality.",
                 "How can you isolate the unknown without changing the solution?"))
    if op == "rectangle_area":
        from .readings import rectangle_principle
        return rectangle_principle(zh)
    if op == "kinetic_energy":
        return (("质量不变时，动能与速度的平方成正比，因为公式中的速度要与自身相乘。",
                 "质量不变时，动能公式怎样体现速度对动能的影响？") if zh else
                ("At fixed mass, kinetic energy is proportional to speed squared because the formula "
                 "multiplies speed by itself.",
                 "At fixed mass, how does the formula relate kinetic energy to speed?"))
    if op == "density":
        return (("密度是单位体积的质量。把测得的密度和相同条件下的参考值比较，可以筛选材料，但密度相同的材料未必相同。",
                 "如何用密度筛选可能的材料？为什么不能只凭密度确定材料？") if zh else
                ("Density is mass per unit volume. Compare it with reference values under the same "
                 "conditions. Different materials can share a density.",
                 "How can density narrow down the possible materials without identifying one uniquely?"))
    if op == "amount":
        return (("摩尔质量是每摩尔物质的质量。用样品质量除以摩尔质量，克与克约去，剩下的单位是摩尔。",
                 "为什么用质量除以摩尔质量就能得到物质的量？") if zh else
                ("Molar mass is mass per mole. Divide sample mass by molar mass. "
                 "Grams cancel in g ÷ (g/mol), leaving moles.",
                 "Why divide the sample mass by the molar mass to find the amount in moles?"))
    if op == "molarity":
        return (("物质的量浓度表示每升溶液中溶质的物质的量。分母是配好后溶液的总体积，而不是加入的溶剂体积。",
                 "计算物质的量浓度时，分母应该用哪种体积？为什么？") if zh else
                ("Molarity measures moles of solute per litre of solution. Use the total solution "
                 "volume, which can differ from the volume of solvent added.",
                 "Which volume belongs in the denominator when calculating molarity, and why?"))
    if op == "dilution":
        return (("只添加溶剂且溶质没有损失或反应时，溶质的物质的量不变，因此稀释前后浓度与溶液体积的乘积相等。",
                 "只添加溶剂时，为什么可以把稀释前后浓度与溶液体积的乘积写成等式？") if zh else
                ("When only solvent is added and no solute reacts or escapes, the amount of solute "
                 "stays fixed. Molarity times solution volume gives that amount.",
                 "Why can we equate molarity times solution volume before and after dilution?"))
    if op == "motion_1d":
        # Use the verified projection. A formula can offer more readings than
        # the learner requested, and the output order is independently chosen.
        symbols = {r["symbol"] for r in readings}
        if symbols == {"v"}:
            return (("加速度恒定时，初速度加上加速度与时间的乘积就是末速度。末速度为正表示沿正方向运动，为负则沿反方向运动，为零时瞬时静止。",
                     "加速度恒定时，怎样从初速度求出末速度？") if zh else
                    ("At constant acceleration, final velocity is u + at. Its sign gives direction "
                     "along the chosen axis. Zero means rest.",
                     "How do you find the final velocity from the initial velocity at constant acceleration?"))
        if symbols == {"Δx"}:
            return (("位移等于平均速度乘以经过的时间。加速度恒定时，平均速度等于这段时间中点的瞬时速度。",
                     "加速度恒定时，怎样用平均速度求出位移？") if zh else
                    ("Displacement is average velocity times elapsed time. At constant acceleration, "
                     "use the velocity halfway through the interval.",
                     "How can you use average velocity to find displacement at constant acceleration?"))
        return (("加速度恒定时，末速度等于初速度加上加速度与时间的乘积。末速度为正表示沿正方向运动，为负则沿反方向运动。位移等于平均速度乘以时间。",
                 "加速度恒定时，如何区分末速度和整段时间的位移？") if zh else
                ("With constant acceleration, final velocity is u + at. Its sign gives direction. "
                 "Mean velocity × time gives displacement.",
                 "With constant acceleration, how do the calculations for final velocity and displacement differ?"))
    if op == "net_force":
        return (("合力等于质量乘以加速度。质量为正，因此加速度非零时，合力与加速度同向。加速度为零时，合力为零。",
                 "知道质量和加速度后，怎样判断合力的大小和方向？") if zh else
                ("Net force is mass times acceleration. It points along the given acceleration "
                 "when nonzero. Zero acceleration gives zero net force.",
                 "How do mass and acceleration determine the magnitude and direction of net force?"))


def _groups(lines, layout):
    """A comparison has two cards. Other layouts can use up to six."""
    count = min(2 if layout == "compare" else 6, len(lines))
    return [" · ".join(lines[i*len(lines)//count:(i+1)*len(lines)//count]) for i in range(count)]


def _arithmetic_groups(lines, layout, pause):
    """Minimize the longest card without reordering or splitting an equation."""
    # calculate supplies one to eight equations and one answer. Reserve the
    # last card for the answer unless both comparison columns are needed.
    compare = layout == "compare"
    size = len(lines) if compare else len(lines) - 1
    slots = min(2 if compare else 5, size)

    def partition(cuts):
        return [lines[a:b] for a, b in zip((0, *cuts), (*cuts, size))]

    # At most C(7,4) partitions for the five working cards.
    choices = (partition(cuts) for cuts in combinations(range(1, size), slots - 1))
    rows = min(choices, key=lambda parts: max(len(pause.join(p)) for p in parts))
    if not compare:
        rows.append(lines[-1:])
    if not guards.ordered_rows([line for group in rows for line in group], lines):
        raise SlideError("The calculation cards must preserve every step and result in order.")
    return [pause.join(group) for group in rows]


def _cards(result, layout, zh, *, op=None, work=None):
    """Use actual tool lines for every channel, including every intermediate result."""
    if op == "statistics" and work and work.get("resultsOnly"):
        from ..subjects.science import statistic_label
        # Every row is a final result. For a single row reveal its label first
        # so the guided layout has two cues without adding a prediction or working.
        labels = [statistic_label(q, work["language"]) for q in work["queries"]]
        rows = [*result["steps"], result["answer"]]
        summary = " · ".join(rows)
        facts = [labels[0], rows[0]] if len(rows) == 1 else rows
        steps = []
        for i, group in enumerate(_groups(facts, layout)):
            heading = not i and len(rows) == 1
            if heading:
                say = f"本题要求报告的统计量是这组观测数据的{group}。" if zh else f"The requested statistic for this sample is the {group}."
            elif zh:
                say = (f"对于题目给出的这组观测数据，统计结果为{group}。" if not i or len(rows) == 1 else
                       f"同一组观测数据还有以下统计结果。{group}。")
            else:
                say = f"For the supplied observations, {group}."
            label = ("统计量" if zh else "Statistic") if heading else ("结果" if zh else "Result")
            steps.append(dict(say=say, label=label, fact=group, icon="-"))
        question = ("、" if zh else ", ").join(labels) + ("？" if zh else "?")
        notes = ("这组数据的统计结果为 " if zh else "Sample results · ") + summary
        return dict(steps=steps, notes=notes, question=question, answer=summary, example=summary)
    if not result["steps"] and "before" not in result:
        # A guided page needs two cues. Keep the first one free of working,
        # operands and hints about the result, including in the narration.
        answer = result["answer"]
        question, note, ask, show = (
            ("揭晓答案之前，请先想一想，这道题的结果是什么？", "把你的预测和给出的最终结果进行比较。", "预测", "结果")
            if zh else ("What result do you expect before revealing the answer?",
                        "Compare your prediction with the final result.", "Predict", "Result"))
        reveal = ("现在揭晓答案，请和你的预测进行比较。" if zh else "Compare your prediction with the result. ")
        return dict(steps=[dict(say=question, label=ask, fact=question, icon="-"),
                           dict(say=reveal+answer, label=show, fact=answer, icon="-")],
                    notes=note, question=question, answer=answer, example=answer)
    lines = [*result["steps"], result["answer"]]
    if op == "density":
        # This exact worksheet uses grams per millilitre. Preserve that reading
        # and show the equivalent volume convention on the same card.
        from ..engine.worksheet_units import equivalent
        row, = result["readings"]
        if row["unit"] != "g/mL" or not equivalent(1, "mL", 1, "cm³"):
            raise SlideError("The density volume units could not be verified.")
        lines[-1] += f" = {row['value']} g/cm³"
    if "before" in result:
        lines = [("原条件 " if zh else "Original ") + " · ".join(result["before"]),
                 ("新条件 " if zh else "Updated ") + " · ".join(lines)]
    pause = " · "
    if op == "calculate":
        # A dot between equations looks like multiplication. Join typed rows
        # without replacing punctuation inside a user's names or units.
        from ..subjects.calculations import output_lines
        pause = "，" if zh else ", "
        if "results" in result:
            lines[-1] = pause.join(output_lines(result))
        groups = _arithmetic_groups(lines, layout, pause)
    else:
        groups = _groups(lines, layout)
    count = len(groups)
    if zh:
        note = "按顺序核对各步的运算、数值和单位。"
        question = "从给定条件出发，各步计算得到什么结果？"
        labels = ("计算", "结果")
    else:
        note = "Check the operations, values and units in order."
        question = "What does each step give from the supplied quantities?"
        labels = ("Working", "Result")
    if op == "integer_draw":
        note = ("逐个检查编号。符合要求的编号只计一次，再除以编号总数。" if zh else
                "Check each label against the conditions. Count each favorable label once "
                "and divide by the number of labels.")
        question = ("哪些编号符合要求？抽中的概率是多少？" if zh else
                    "Which labels qualify and what is the probability of drawing one?")
    concept = _principle(op, zh, result.get("readings", ()), work=work)
    if concept:
        note, quiz = concept
    if op == "study_reading":
        prompts = (("观察的时间段是多少？", "第一条轨迹从哪里出发，怎样运动？", "第二条轨迹从哪里出发，怎样运动？",
                    "最后两个位置相距多远？", "在这段时间内，两者何时何地相遇？") if zh else
                   ("Which time interval are we observing?", "Where does the first object start and how does it move?",
                    "Where does the second object start and how does it move?", "How far apart are the final positions?",
                    "When and where do the objects meet within the given interval?"))
        note = ("同一时刻位置相同时才相遇，请核对交点是否在指定的时间段内。" if zh else
                "A meeting requires equal positions at the same time. Check whether the crossing falls inside the interval.")
        return dict(steps=[dict(say=q, label=q, fact=value, icon="-")
                           for q, value in zip(prompts, lines, strict=True)],
                    notes=note, question=prompts[-1], answer=result["answer"], example=" · ".join(lines))
    steps = []
    for i, group in enumerate(groups, 1):
        label = labels[1] if i == count else f"{labels[0]} {i}"
        if op in ("series_dc", "parallel_dc") and layout == "recall" and i == count:
            say = note
        elif layout == "recall":
            say = f"你能复现第 {i} 步的运算并解释结果吗？" if zh else f"Can you reconstruct step {i} and explain its result?"
        else:
            say = (f"请核对第 {i} 步的运算结果和单位，{group}。" if zh else
                   f"Check the values in step {i}. {group}.")
        if op == "series_dc" and "before" in result and len(say) > 178:
            # Keep the electrical readings intact on each comparison card.
            say = (("先核对原电路的总电阻、电流和各个电阻上的电压。", "替换后再逐项比较电流和各个电阻上的电压变化。") if zh else
                   ("Check the original current and voltage drops.",
                    "Compare the current and voltage drops after the replacement."))[i-1]
        steps.append(dict(say=say, label=label, fact=group, icon="-"))
    working = pause.join(lines)
    answer = " · ".join(lines[-2:]) if op in ("integer_draw", "weighted_integer") else working
    recall = op in ("parallel_dc", "divisibility_probability", "finite_draws",
                    "weighted_integer", "weighted_draws", "sum_draw") and layout == "recall"
    if recall or (op == "series_dc" and len(working) > 250):
        # The cards and worked example already carry the full ordered calculation.
        # Ask for the method so the answer fits even at the worksheet limit.
        question, answer = quiz, note
    if concept and layout != "recall" and "before" not in result:
        question = quiz
        answer = note
        # Keep every fact audible. If the opening card is full, the principle
        # can accompany a shorter card or remain in the summary and quiz.
        spoken = False
        for step in steps:
            fact = step["fact"]
            sentence = fact + ("。" if zh else ".")
            if not spoken and len(note) + 1 + len(sentence) <= 178:
                step["say"] = note + " " + sentence
                spoken = True
            else:
                step["say"] = sentence
    return dict(steps=steps, notes=note, question=question, answer=answer, example=working)


def check_prose(raw, topic):
    """A qualitative page can quote supplied data, never introduce new numerical results."""
    fields = [raw.get(k) for k in ("title", "notes", "question", "answer", "example", "narrative")]
    fields.extend(value for pair in raw["items"] for value in pair)
    if not supplied_literals(topic, fields):
        diagnostics.problem("Unsupported page quantity")
        raise SlideError("A qualitative page added quantities. Use a calculation tool with the original inputs.")


class MissingInputs(SlideError):
    """A model's request for more data still needs independent confirmation."""


HEADER = {"slide_count", "title", "layout", "scene", "imageCue"}


def clarify_page(raw, data, request, complete, trace):
    """Clarify complete declarations only. Broken JSON and invalid calls stay failures."""
    from ..engine.completeness import clarify_format
    from ..subjects.calculations import TEXT_FORMATS
    if not isinstance(raw, dict) or "layout" not in raw:
        return raw
    domains = {("layout",): [data["layout"]]}
    call = raw.get("calculation")
    keep = None
    prose = ["steps", "notes", "question", "answer", "example"]
    if uses_call(data) and not guards.selection(list(raw), ["calculation"]):
        # Recover a missing declaration only from an otherwise complete page.
        # Ask from the original task, without disclosing any draft answer.
        if (not guards.selection(list(raw), prose[:-1])
                or not guards.selection(sorted(HEADER) + prose, list(raw))
                or not isinstance(raw["steps"], list) or not raw["steps"]
                or not all(isinstance(raw[k], str) and raw[k].strip() for k in prose[1:-1])):
            raise SlideError("Incomplete lesson page without a tool decision.")
        if trace is not None:
            trace.setdefault("formatClarifications", []).append(["calculation"])
        if followup(data):
            raise SlideError("The new conceptual section omitted its calculation declaration. Resume this section.")
        decision = plan_review(data, request, complete, trace)
        if decision:
            raw = {k:v for k,v in raw.items() if k in HEADER}
            call = decision["calculation"]
        raw = dict(raw, calculation=call)
    # An omitted presentation language leaves the tool and arguments intact.
    # Only a complete registered operation may request a blind language reading.
    missing_language = (uses_call(data) and isinstance(call, dict)
                        and guards.same_rows(list(call), ["op", "args"])
                        and isinstance(call["op"], str) and isinstance(call["args"], dict)
                        and guards.selection(list(operations("calculation_cards")), [call["op"]]))
    if isinstance(call, dict) and (missing_language or set(call) in ({"op", "args", "language"}, {"missing"})):
        if "missing" in call:
            # A complete question can have extra page fields. Never repair its content here.
            missing_question(call)
        else:
            if not isinstance(call["op"], str) or not isinstance(call["args"], dict):
                return raw
            domains[("calculation","language")] = ("en", "zh")
            if call["op"] == "calculate":
                domains[("calculation","args","format")] = TEXT_FORMATS
        keep = [key for key in raw if key in HEADER or key == "calculation"]
        if not guards.selection(keep + prose, list(raw)):
            # Confirm the retained field names below. Do not silently drop an
            # unknown declaration or reinterpret a request for missing inputs.
            extras = [k for k in raw if k not in keep and k not in prose]
            tag = raw.get("type")
            if (not uses_call(data) or call.get("op") not in operations("calculation_cards")
                    or not isinstance(tag, str) or len(tag) > 64
                    or not guards.redundant_tag(extras, [tag], ["calculation"])):
                raise SlideError("Unexpected fields on a calculation page.")
        language = ("calculation", "language")
        if missing_language or (language in domains and isinstance(call["language"], str)
                and guards.selection(list(domains[language]), [call["language"]])):
            from ..engine.intent_verification import review_client
            from ..engine.response_review import requested_language
            expected = requested_language(data["topic"], call, review_client(request, complete))
            if not guards.selection(list(domains[language]), [expected]):
                raise SlideError("Choose a supported calculation language.")
            if missing_language:
                raw = dict(raw, calculation=dict(call, language=expected))
                if trace is not None:
                    trace.setdefault("formatClarifications", []).append(["calculation.language"])
            # A valid code can still disagree with the source. The same bounded
            # format clarification must confirm the assignment before any change.
            domains[language] = (expected,)
    return clarify_format(raw, domains, data["topic"], request, complete, trace, keep=keep)


def missing_question(call):
    question = lesson_text(call["missing"], 160)
    if any(decimal_literals(question)):
        raise SlideError("Supply the missing quantities before calculating.")
    return question


def take_call(raw):
    """Remove the typed decision before preparing any prose or heading."""
    if not isinstance(raw, dict) or "calculation" not in raw:
        raise SlideError("Declare a calculation tool or explicitly choose a qualitative page.")
    call = raw.pop("calculation")
    if call is None:
        return None
    if isinstance(call, dict) and set(call) == {"missing"}:
        if raw.keys() - HEADER:
            raise SlideError("Supply the missing quantities before calculating.")
        raise MissingInputs(missing_question(call))
    if (not isinstance(call, dict) or set(call) != {"op", "args", "language"}
            or not isinstance(call["op"], str) or not isinstance(call["args"], dict)
            or call["language"] not in ("en", "zh")
            or raw.keys() - HEADER):
        raise SlideError("Supply only the calculation inputs and page header.")
    return call


def request_call(request, complete, topic, trace, language, *, measured=False):
    from ..engine.operations import calculation_proposal
    if language not in ("en", "zh"):
        raise SlideError("Choose a supported calculation language.")
    mode = "measured_review" if measured else "calculation_cards"
    proposal = calculation_proposal(request, complete, topic, trace, mode=mode)
    return proposal["title"], dict(op=proposal["op"], args=proposal["args"], language=language)


def review_diagram(data):
    """Only the previous study bound to the complete step history can supply visual context."""
    if data.get("pastSteps") and data["layout"] == "recall":
        return data.get("priorStudy")


def measured_review(study):
    from ..subjects.science import MEASURED
    return study["op"] in MEASURED


def confirm_review(study, op, args):
    """Project shared measurement roles into the existing Lean equality and selection rules."""
    from ..drawing.figures import secant_data
    from ..engine.confirmation import same_facts
    from ..subjects.science import QUANTITIES, series_path

    kind, prior = study["op"], study["args"]

    def exact(value):
        return str(Fraction(str(value)))

    if kind == op and op in QUANTITIES:
        def quantities(values):
            return [(key, exact(values[key])) for key in QUANTITIES[op]]
        from ..subjects import reporting, library
        def facts(values):
            rows = quantities(values)
            if "report" in values:
                unit, places = reporting.policy(library.REPORTS[op],values["report"])
                if unit:
                    rows.append(("lengthUnit",unit))
                rows.extend(("rounding",s,p) for s,p in places.items())
            return rows
        agrees = same_facts(facts(prior), facts(args))
    elif kind == "circuit" and op in ("series_dc", "parallel_dc"):
        if op == "series_dc":
            path = series_path(prior)
            if not path:
                raise SlideError("The review requires a measured closed series circuit.")
        else:
            from ..subjects import circuits
            group = circuits.parallel_readings(prior)
            # The diagram solver also supports groups behind shared loads and
            # switches. A direct-source worksheet may represent neither.
            if (not group or group.voltage is None
                    or not guards.disjoint(list(prior["components"].values()), ["switch"])
                    or not guards.permutation(list(group.ids), list(circuits.load_ids(prior)))
                    or not guards.permutation(list(group.ids), list(group.resistance))):
                raise SlideError("The review requires fully rated resistors directly across the source.")
            path = group.ids
        agrees = guards.ordered_rows([exact(prior["volts"]), *(exact(prior["ohms"][k]) for k in path)],
                                     [exact(args["volts"]), *map(exact, args["ohms"])])
    elif kind == "secant" and {"x1", "y1", "x2", "y2"} <= args.keys():
        curve = secant_data(prior)

        def pair(x, y, u, v):
            # Swapping endpoints preserves the line. Keep each coordinate pair intact.
            return ";".join(sorted((f"{exact(x)},{exact(y)}", f"{exact(u)},{exact(v)}")))

        pairs = [pair(curve.anchor, curve.value(curve.anchor), x, curve.value(x))
                 for x, _, _ in curve.lines]
        agrees = guards.selection(pairs, [pair(args["x1"], args["y1"], args["x2"], args["y2"])])
    elif measured_review(study):
        raise SlideError("The calculation does not bind the diagram's measured inputs.")
    else:
        return  # A qualitative drawing supplies no measurement roles.
    if not agrees:
        raise SlideError("The review inputs disagree with the preceding diagram.")


def plan_review(data, request, complete, trace):
    """Separate the closing quiz's tool decision from any earlier diagram or answer."""
    from ..engine.intent_verification import review_client
    from ..engine.response_review import clarify_missing, source_decision
    topic = data["topic"]
    read = review_client(request, complete)
    decision = source_decision(topic, read, trace)
    kind = decision["calculation"]
    if kind == "missing":
        raise MissingInputs(clarify_missing(topic, read, trace))
    if kind == "qualitative":
        return None  # The completed prose still requires independent review.
    prior = review_diagram(data)
    if prior and prior["op"] == "trajectories":
        # The closing page has no diagram. Keep the original time window and
        # ask for a fresh reading of the givens before using the bound study.
        title = data.get("focus") or distinct_heading(data, request, complete)
        return dict(layout=data["layout"], title=title,
                    calculation=dict(op="study_reading", args={}, language=decision["language"]))
    title, call = request_call(request, complete, topic, trace, decision["language"],
                               measured=bool(prior and measured_review(prior)))
    return dict(layout=data["layout"], title=title, calculation=call)


def distinct_heading(data, request, complete):
    """Request one heading for the assigned teaching purpose, excluding all prior titles."""
    from ..engine.completeness import Missing
    from .lesson_validation import titles
    previous = data["outline"]
    gaps = Missing()
    gaps.add(("title",), "A new descriptive heading in the topic's language, up to 90 characters. "
             "Name the teaching action for this page and the concept it applies to. Exclude every "
             "title in previous. Omit page numbers, measurements, computed answers and formulas.")
    context = dict(topic=data["topic"], layout=data["layout"], previous=previous)
    if data.get("purpose"):
        context["purpose"] = data["purpose"]
    header = gaps.fill({}, request, complete, context)
    return titles([*previous, header["title"]], len(previous)+1)[-1]


def _section_context(data):
    """Public coverage only. This context never supplies a premise or a calculation."""
    return dict(purpose=data["purpose"], layout=data["layout"], priorQuestions=data["priorQuestions"],
                earlierHeadings=data["outline"][:len(data["pastSteps"])], pastSteps=data["pastSteps"],
                previous=data.get("previous", ""))


def _qualitative_steps(raw):
    rows = raw.get("steps")
    if (not isinstance(rows, list) or not 2 <= len(rows) <= 6
            or any(not isinstance(row, dict) or "say" not in row for row in rows)):
        raise SlideError("Expected complete qualitative steps.")
    return rows


def _replace_quiz(raw, title, data, request, complete, dispute):
    """Generate only a new question and answer. Never send the rejected pair to its writer."""
    from ..engine.completeness import Missing
    from ..planner import encode

    def protected(page):
        return [encode([title, data["topic"], _section_context(data),
                        {k:v for k,v in page.items() if k not in ("question", "answer")}]).decode()]

    rows = _qualitative_steps(raw)
    slide_field("answer", raw.get("answer"), 250)
    original = protected(raw)
    gaps = Missing(instruction=(
        "Write one new self-contained conceptual quiz in the lesson language. Keep the assigned "
        "teaching point. Ask about one change, with a unique qualitative conclusion and a short "
        "reason. In the question name exactly what changes and what stays fixed throughout. "
        "State any required sign, ordering and nonzero assumptions there in plain words. "
        "Use no digits in either text, even for signs, limits, labels or subscripts. "
        "Use no numerical examples, new quantities, computed comparisons or evaluated factors. "
        "Ask for a new inference beyond the retained steps and earlier quizzes. "
        "Aim for at most 160 characters per field. "
        + str(dispute)))
    for key in ("question", "answer"):
        gaps.add((key,), dict(type="string", minLength=1, maxLength=250))
    diagnostics.replacement()
    quiz = gaps.fill({}, request, complete, dict(request=data["topic"], title=title,
                      section=_section_context(data), notes=raw.get("notes"), steps=rows))
    revised = dict(raw, **{k: slide_field(k, quiz[k], 250) for k in ("question", "answer")})
    if not guards.quiz_revision([dispute.role], original, protected(revised),
                                [raw["question"], raw["answer"]], [revised["question"], revised["answer"]]):
        raise SlideError("The replacement must change only the final quiz.")
    return revised


def _replace_prose(raw, title, data, request, complete, *, section_issue=""):
    """Keep page structure and metadata immutable. Request only the textual fields."""
    from copy import deepcopy
    from ..engine.completeness import Missing

    rows = _qualitative_steps(raw)
    recall = data["layout"] == "recall"
    speech = "spoken question" if recall else "spoken sentence"
    step_fields = dict(say=f"{speech}, 24 to 85 characters",
                       label="same question without the answer" if recall else "short caption",
                       fact="answer and reason" if recall else "brief explanation")
    fields = dict(notes="one self-contained conclusion, aim for 12 to 150 characters",
                  example=RECALL_EXAMPLE if recall and followup(data) else "concrete nonnumerical situation",
                  question="conceptual question", answer="brief reason")
    shape = {k:v for k,v in fields.items() if k in raw}
    shape["steps"] = []
    for row in rows:
        shape["steps"].append({k:v for k,v in step_fields.items() if k in row})

    gaps = Missing(instruction=(
        "Create a fresh qualitative "
        "explanation in the requested language. Discuss causes and directions of change only. "
        "Exclude numerical illustrations, fractions, ratios and comparisons by specific factors "
        "even when spelled out. This includes the quiz and all card text. "
        f"Inside value1 include exactly {', '.join(shape)}. Use a nonnumerical illustration "
        f"for any example. Supply exactly {len(rows)} steps with the fields shown in shape. "
        "Keep the sentences short and give each step a distinct purpose."))
    gaps.add(("prose",), dict(type="object", shape=shape))
    context = dict(request=data["topic"], title=title, layout=data["layout"])
    if followup(data):
        context.update(_section_context(data))
        # Give the writer the section contract and the failed constraint only.
        # The writer never sees the disputed answer or a proposed correction.
        gaps.instruction += (
            " " + CONTINUATION + " " + section_issue +
            " The supplied title is fixed. Keep its exact teaching point in every step, "
            "example and quiz. A different example must still illustrate that point. "
            "Keep each condition explicit and distinguish the quantities held fixed from "
            "those that change. Address the current purpose in the existing step count. "
            "Summarize one idea in the notes. Keep all assumptions needed for that idea. "
            "Aim for labels of 45 characters and short quiz questions. "
            "Limit notes to 220 characters, each label to 80, each fact to 210, the example to 420, "
            "and the quiz question and answer to 250 characters each.")
    diagnostics.replacement()
    prose = gaps.fill({}, request, complete, context)["prose"]
    if (not isinstance(prose, dict) or not guards.same_rows(list(shape), list(prose))
            or not isinstance(prose["steps"], list) or len(prose["steps"]) != len(rows)):
        raise SlideError("Preserve the qualitative page fields and step count.")
    fixed = deepcopy(raw)
    prose = _fit_replacement(prose, shape, context, request, complete)
    for row, update in zip(fixed["steps"], prose.pop("steps")):
        row.update(update)
    fixed.update(prose)
    return fixed


def _fit_replacement(prose, shape, context, request, complete):
    """Shorten only oversized fields of a new draft before its full section review."""
    from ..engine.completeness import Missing

    fields = []
    for i, (expected, update) in enumerate(zip(shape["steps"], prose["steps"], strict=True)):
        if not isinstance(update, dict) or not guards.same_rows(list(expected), list(update)):
            raise SlideError("Preserve the qualitative step fields.")
        for key in expected:
            limit = {"say": 178, "label": 80, "fact": 210}[key]
            fields.append((("steps", i, key), f"steps[{i}].{key}", limit))
    for key, limit in (("notes", 220), ("example", 420), ("answer", 250), ("question", 250)):
        if key in prose:
            fields.append(((key,), key, limit))

    gaps = Missing(instruction=(
        "Shorten only the listed overlong prose. Use the same language and preserve all "
        "premises, meaning and polarity. Keep questions aligned with their answers. "
        "Aim for at most two thirds of each limit. Do not add quantities or omit conditions."))
    for path, name, limit in fields:
        value = (prose if len(path) == 1 else prose["steps"][path[1]])[path[-1]]
        if isinstance(value, str) and len(value) > limit:
            gaps.add(path, dict(type="string", minLength=1, maxLength=limit))
    if gaps:
        prose = gaps.fill(prose, request, complete, dict(context, draft=prose))
    for path, name, limit in fields:
        target = prose if len(path) == 1 else prose["steps"][path[1]]
        key = path[-1]
        target[key] = slide_field(name, target[key], limit)
    return prose


def review_page(raw, title, data, request, complete, trace, *, budget=None, rewritten=False):
    from ..engine.intent_verification import ProseConflict, QuizConflict
    from ..engine.response_review import CalculationRequired
    topic = data["topic"]
    if followup(data):
        diagnostics.stage("section validation")
        section = _section_context(data)
        previous = [" ".join(q.casefold().split()) for q in data["priorQuestions"]]

        if not supplied_literals(topic, [title]):
            diagnostics.problem("Unsupported heading quantity")
            raise SlideError("The section heading introduces a number absent from the original problem. "
                             "Resume with a descriptive heading.")

        def check_section(page, *, replacement):
            diagnostics.stage("section validation")
            question = slide_field("question", page.get("question"), 250)
            # Validate available fields before choosing the scope of a rewrite.
            if "answer" in page:
                slide_field("answer", page["answer"], 250)
            # Run the same provenance check as the final renderer while the
            # scoped prose replacement is still available. Keep the title fixed.
            fields = [page.get(k) for k in ("notes", "example")]
            if "steps" in page:
                fields.extend(row.get(k) for row in _qualitative_steps(page) for k in ("say", "label", "fact"))
            if not supplied_literals(topic, fields):
                diagnostics.problem("Unsupported section quantity")
                raise ProseConflict("The section adds numbers absent from the problem. "
                                    "Explain the relationship without introducing values or numbered labels.")
            # A broader failure must take precedence over a quiz-only edit.
            if not guards.disjoint(previous, [" ".join(question.casefold().split())]):
                diagnostics.problem("Repeated quiz")
                raise QuizConflict("question", "The quiz repeats an earlier question.")
            if "steps" not in page or "answer" not in page:
                raise SlideError("Expected complete qualitative steps and quiz.")
            for role in ("question", "answer"):
                if not supplied_literals(topic, [page[role]]):
                    diagnostics.problem("Unsupported quiz " + role + " quantity")
                    raise QuizConflict(role, "The quiz " + role + " adds a number absent from the problem. "
                                       "Use a purely qualitative comparison without digits.")
            if budget:
                budget.reviewing_section(page, title, rewritten=replacement)
            check_draft(page, title, topic, request, complete, trace, route=False, section=section)

        def problem(error):
            if isinstance(error, CalculationRequired):
                return "The section requires a new calculation. Use a conceptual example and quiz."
            return str(error)

        if rewritten:
            diagnostics.replacement()
            if trace is not None:
                trace["proseClarifications"] = 1
        try:
            check_section(raw, replacement=rewritten)
        except (ProseConflict, CalculationRequired) as exc:
            if rewritten:
                raise SlideError(problem(exc) + " Resume to try this section again.") from exc
            # Keep the page, step count and all references fixed. The rejected
            # text is never published or used as input to its replacement.
            if trace is not None:
                category = "ProseConflict" if isinstance(exc, ProseConflict) else type(exc).__name__
                trace.update(rejectedProse=trace.get("qualitativeChecks", category), proseClarifications=1)
            if isinstance(exc, QuizConflict):
                fixed = _replace_quiz(raw, title, data, request, complete, exc)
                if trace is not None:
                    trace["quizReplacement"] = True
            else:
                fixed = _replace_prose(raw, title, data, request, complete, section_issue=problem(exc))
            try:
                check_section(fixed, replacement=True)
            except (ProseConflict, CalculationRequired) as conflict:
                raise SlideError(problem(conflict) + " Resume to try this section again.") from conflict
            raw.update(fixed)
        return

    try:
        return check_draft(raw, title, topic, request, complete, trace, route=False)
    except (ProseConflict, CalculationRequired) as exc:
        if trace is not None:
            trace["rejectedProse"] = trace.get("qualitativeChecks", type(exc).__name__)

    # A calculation can be required by the task, or introduced only by the draft.
    # Read the source without the draft before selecting either operation.
    decision = plan_review(data, request, complete, trace)
    if decision:
        for key in raw.keys() - HEADER:
            del raw[key]
        return decision["calculation"]

    if trace is not None:
        trace["proseClarifications"] = 1
    fixed = _replace_prose(raw, title, data, request, complete)
    check_draft(fixed, title, topic, request, complete, trace, route=False)
    raw.update(fixed)


def check_draft(raw, title, topic, request, complete, trace, missing=None, *, route=True, section=None):
    """Independently classify the final page, including repaired text and the quiz."""
    from ..engine.intent_verification import confirm_qualitative, review_client
    from ..engine.response_review import CalculationRequired, clarify_missing, review_prose

    def texts(value, path=""):
        if isinstance(value, str):
            yield path, value
        elif isinstance(value, dict):
            for key, item in value.items():
                if key not in ("layout", "icon", "title"):
                    yield from texts(item, f"{path}.{key}" if path else key)
        elif isinstance(value, list):
            for i, item in enumerate(value):
                yield from texts(item, f"{path}[{i}]")

    try:
        rows = [("missing", str(missing))] if missing else [("title", title), *texts(raw)]
        visible = [text for _, text in rows]
        if section:
            # Both reviews receive the same field order. A quiz and its answer
            # are a pair, distinct from earlier quizzes and the teaching steps.
            section = dict(section, fieldRoles={f"f{i}": role for i, (role, _) in enumerate(rows, 1)})
        verdict = review_prose(topic, visible, review_client(request, complete), trace,
                               missing=missing is not None, lesson=True, section=section)
    except CalculationRequired as need:
        if not route:
            diagnostics.problem("New calculation required")
            raise
        _, call = request_call(request, complete, topic, trace, need.language)
        for key in raw.keys() - HEADER:
            del raw[key]
        return call
    if verdict == "missing":
        if section:
            from ..engine.intent_verification import ProseConflict
            diagnostics.problem("Unstated section condition")
            raise ProseConflict("The new section depends on an unstated condition. "
                                "State the hypothetical assumptions or choose a self-contained example.")
        raise MissingInputs(clarify_missing(topic, review_client(request, complete), trace))
    if missing or verdict != "qualitative":
        diagnostics.problem("Incomplete qualitative page")
        raise SlideError("The independent check could not confirm a complete qualitative page.")
    confirm_qualitative(topic, visible, review_client(request, complete), trace, section=section)


def track_reading(study, title, language, trace):
    from ..mcp_tools import TOOLS
    args = dict(study=study, target="pair", language=language)
    result = TOOLS["measure_study"].call(dict(op="study_reading", title=title, args=args))
    if trace is not None:
        trace.update(tool="measure_study", operation="study_reading", calculation=dict(inputs=args, result=result))
    return result


def checked_call(call, data, title, request, complete, trace, *, fixed_layout=False, measured_cards=None):
    """Use the same registered tool and independent readings for cards and measured worksheets."""
    from ..engine.completeness import bind_targets, clarify_format, clarify_worksheet, scalar_targets
    from ..engine.intent_verification import review_statement
    from ..mcp_tools import CALCULATION_TOOLS, OPERATION_TOOLS, TOOLS
    measured = measured_cards is not None
    op, args = call["op"], call["args"]
    tool = OPERATION_TOOLS.get(op)
    if tool == "measure_study":
        from . import lesson_evidence, page_requirements
        prior = review_diagram(data)
        if measured or args or not prior or prior["op"] != "trajectories" or prior["version"] != data["index"]:
            raise SlideError("This review requires the previous pair of trajectories, unchanged.")
        contract = dict(page=data["index"] + 1, op=prior["op"])
        witness = lesson_evidence.review_inputs(contract, ["motion"], data, complete)
        contract = page_requirements.validate(dict(contract, **witness), data)
        page_requirements.verify_motion(contract, prior["args"])
        return track_reading(prior, title, call["language"], trace)
    if not tool or not guards.selection(list(CALCULATION_TOOLS), [tool]):
        raise SlideError("Choose a registered calculation tool.")
    try:
        prior = None if measured else review_diagram(data)
        if not measured and not prior:
            op, args = clarify_worksheet(op, args, data["topic"], request, complete, trace)
        else:
            from ..engine.numerical_review import clarify_report
            args = clarify_report(op,args,data["topic"],request,complete,trace)
        formats = ()
        if op == "calculate":
            # Fixed-layout and older clients can reach the binder without a page envelope.
            from ..subjects.calculations import TEXT_FORMATS
            original = args
            args = clarify_format(args, {("format",): TEXT_FORMATS}, data["topic"], request, complete, trace)
            if args is original:
                formats = TEXT_FORMATS
        proposal = dict(op=op, title=title, args=args)
        diagnostics.stage("worksheet", operation=op)
        result = TOOLS[tool].call(proposal)
        targets = []
        if (op == "calculate" and "results" not in args and not measured and not prior
                and request.get("json_object")):
            targets = scalar_targets(args, data["topic"], request, complete, trace)
            if targets:
                from ..engine.operations import calculation_proposal
                candidate = calculation_proposal(request, complete, data["topic"], trace,
                                                 mode="calculation_cards", multiple=True)
                op, args = candidate["op"], candidate["args"]
                tool = OPERATION_TOOLS[op]
                if tool not in CALCULATION_TOOLS:
                    raise SlideError("A registered worksheet is required.")
                proposal = dict(op=op, title=title, args=args)
                formats = ()
                diagnostics.stage("worksheet", operation=op)
                result = TOOLS[tool].call(proposal)

        # A sample's confirmed work can differ from the original display request.
        teach = op == "statistics" or _principle(op, call["language"] == "zh")

        def presentation(checked, operands):
            zh = call["language"] == "zh"
            if measured:
                from ..subjects.library import OUTPUT_CHOICES
                from .readings import worksheet_note
                selected = [row["symbol"] for row in checked["readings"]] if op in OUTPUT_CHOICES else None
                return dict(layout=data["layout"], count=measured_cards, measuredWorksheet=True,
                            principle=worksheet_note(op, zh, selected))
            work = operands.get("work")
            cards = _cards(checked, data["layout"], zh, op=op, work=work)
            page = dict(layout=data["layout"], count=len(cards["steps"]))
            if op == "statistics" and work.get("resultsOnly"):
                page["resultsOnly"] = work["queries"]
                page["cardRoles"] = [step["label"] for step in cards["steps"]]
            if _principle(op, zh, checked.get("readings", ()), work=work):
                page["principle"] = cards["notes"]
            if op == "density":
                page["equivalentDisplayUnit"] = "g/cm³"
            if op == "series_dc" and not (prior or measured or fixed_layout or "change" in operands):
                page["seriesCircuit"] = _series_figure(operands, title)[1]
            if prior:
                page["previousDiagram"] = prior
                if prior["op"] == "circuit" and op == "series_dc":
                    from ..subjects.science import series_path
                    page["orderedDropLabels"] = series_path(prior["args"])
            return page

        result = review_statement(proposal, data["topic"], request, complete, trace, lesson=True,
                                  result=result, formats=formats, teaching_language=call["language"],
                                  bound_inputs=bool(measured or prior),
                                  cards=presentation if measured or fixed_layout or prior or teach else None)
        args = proposal["args"]
        if targets:
            bind_targets(targets, proposal, result, data["topic"], request, complete, trace)
            call.update(op=op, args=args)
            if trace is not None:
                trace.setdefault("repaired", []).append("calculation")
        if prior:
            confirm_review(prior, op, args)
            if "outputs" in prior and not guards.ordered_rows(
                    prior["outputs"], [row["symbol"] for row in result.get("readings", [])]):
                raise SlideError("The review changed the requested worksheet outputs.")
        if op == call["op"] and args is not call["args"]:
            call["args"] = args
    except (ValueError, ArithmeticError) as exc:
        raise SlideError(str(exc)) from None
    if trace is not None:
        trace.update(tool=tool, operation=op, calculation=dict(inputs=args, result=result))
    return result


def _series_figure(args, title):
    """Project the complete closed path and its checked per-device readings together."""
    from ..drawing.figures import line, mark, text
    from ..subjects import circuits, science
    spec = science.series_schematic(dict(args=args, title=title))["args"]
    state = circuits.solve(spec, spec["routes"], spec["labels"], spec["blocked"])
    keys = spec["loads"]
    # Long plate on the positive side. Reserve the centre for readings
    # and the right rail for up to six series symbols (the tool limit).
    out = [text(200, 20, f"−   {args['volts']} V   +", cell=230),
           line("ink", 192, 42, 192, 68, 192, 55, 36, 55, 36, 375, 364, 375),
           line("ink", 208, 33, 208, 77, 208, 55, 364, 55),
           mark("arrow", "green", 36, 247, 36, 185)]
    y = 55
    for i, key in enumerate(keys):
        mid = 55 + (i + 0.5) * 320 / len(keys)
        out += [line("ink", 364, y, 364, mid-16),
                mark("box", "blue", 355, mid-16, 18, 32),
                text(197, mid, state.labels[key], "blue", cell=286)]
        y = mid+16
    out.append(line("ink", 364, y, 364, 375))
    return out, dict(supply=spec["volts"], path=spec["routes"][0], components=spec["components"],
                     ohms=spec["ohms"], shown=["current", "resistance", "voltage drop"])


def _plot_drawing(graph, marks):
    """Project the tool's chart primitives into the square lesson viewport."""
    from ..drawing import graphics
    from ..drawing.figures import mark, text
    from ..engine.operations import validate_drawing
    sx, sy = 400 / graphics.CHART_WIDTH, 400 / graphics.CHART_HEIGHT
    drawing = []
    for row in marks:
        kind = row["type"]
        color = graph["color"] if row["color"] == graphics.COLORS[graph["color"]] else "ink"
        if kind == "line":
            stroke = mark("line",color,*(v * (sy if i % 2 else sx)
                                        for i,v in enumerate(row["points"])))
        else:
            x, y = row["x"] * sx, row["y"] * sy
            if kind == "text":
                stroke = text(x,y,row["text"],color,cell=row["w"]*sx)
            elif kind == "dot":
                stroke = mark("circle",color,x,y,row["w"]*sx/2)
            elif kind == "bar":
                w, h = row["w"]*sx, row["h"]*sy
                stroke = (mark("box",color,x-w/2,y-h/2,w,h) if h else
                          mark("line",color,x-w/2,y,x+w/2,y))
            else:
                raise SlideError("Unsupported chart mark in a guided lesson.")
        drawing.append(stroke)
    if len(drawing) > 64:
        raise SlideError("Reduce the chart to fit the lesson drawing limit.")
    return validate_drawing(drawing)


def _chart_call(call, data, title, request, complete, trace, drawing):
    from ..drawing import graphics
    from ..engine.intent_verification import review_statement, verify
    from ..mcp_tools import OPERATION_TOOLS, TOOLS
    if not uses_call(data) or data.get("priorStudy") or data["layout"] == "recall":
        raise SlideError("A plotted calculation needs a guided page without a previous study.")
    if call["op"] == "pie":
        from ..drawing import data_plots
        proposal = dict(op="pie", title=title, args=call["args"])
        proposal = verify(proposal, data["topic"], complete, trace) or proposal
        if proposal["op"] != "pie":
            raise SlideError("The confirmed chart type differs from the lesson.")
        tool = OPERATION_TOOLS["pie"]
        from ..engine.operations import validate_drawing
        TOOLS[tool].call(proposal)
        args = proposal["args"]
        sketch, _ = data_plots.pie(args, square=True)
        validate_drawing(sketch)
        drawing.extend(sketch)
        rows = data_plots.partition(args)
        angles = data_plots.sector_labels(args, rows)
        lines = []
        for i, (name, amount, ratio, percent) in enumerate(rows, 1):
            if angles and i not in angles:
                continue
            line = f"{name} · {amount} {args['unit']} · {percent}"
            if i in angles:
                line = f"{name} · 360° × ({ratio}) = {angles[i]}"
            lines.append(line)
        if trace is not None:
            trace.update(tool=tool, operation="pie", calculation=dict(inputs=args, result=lines))
        call["args"] = args

        def pie_page(result, operands):
            cards = _cards(result, data["layout"], call["language"] == "zh", op="pie")
            return dict(layout=data["layout"], count=len(cards["steps"]), plot=bool(drawing),
                        worksheetRows=lines)

        return review_statement(proposal, data["topic"], request, complete, trace, lesson=True,
                                result=dict(steps=lines[:-1], answer=lines[-1]), cards=pie_page,
                                teaching_language=call["language"], bound_inputs=True)
    proposal = dict(op="chart", title=title, args=call["args"])
    graphics.normalize(proposal["args"], draft=True)
    proposal = verify(proposal,data["topic"],complete,trace) or proposal
    if proposal["op"] != "chart":
        raise SlideError("The confirmed calculation requires a different chart.")
    tool = OPERATION_TOOLS["chart"]
    graphic = TOOLS[tool].call(proposal)["graphic"]
    graph, marks = graphic["graph"], graphic["marks"]
    if "work" in graph and graph["work"]["language"] != call["language"]:
        raise SlideError("The chart and lesson languages must agree.")
    lines = graphics.chart_captions(graph)
    if (not lines or marks[0]["type"] != "title" or
            not guards.ordered_rows(lines,[row.get("text","") for row in marks[-len(lines):]])):
        raise SlideError("A plotted worksheet requires matching chart results.")
    # The heading and answer cards already have their own places on the page.
    drawing.extend(_plot_drawing(graph,marks[1:-len(lines)]))
    if trace is not None:
        trace.update(tool=tool,operation="chart",calculation=dict(inputs=proposal["args"],result=lines))
    call["args"] = proposal["args"]

    def presentation(result, operands):
        cards = _cards(result,data["layout"],call["language"]=="zh",op="chart")
        page = dict(layout=data["layout"],count=len(cards["steps"]),plot=bool(drawing))
        if "work" in graph:
            from ..subjects.samples import result_unit
            work = graph["work"]
            if page["plot"]:
                page["axes"] = {a:dict(caption=graphics.axis_caption(graph,a),unit=work[a+"Unit"])
                                for a in ("x","y")}
            page["resultUnits"] = [dict(query=q,unit=result_unit(work,q)) for q in work["queries"]]
            # Interval queries can produce several rows, including a total.
            page["worksheetRows"] = lines
        return page

    return review_statement(proposal,data["topic"],request,complete,trace,lesson=True,
                            result=dict(steps=lines[:-1],answer=lines[-1]),cards=presentation,
                            teaching_language=call["language"],bound_inputs=True)


def bind(raw, call, data, title, request, complete, trace, *, fixed_layout=False):
    """Publish only the result of a validated call with a confirmed statement."""
    if call["op"] in ("chart","pie"):
        if fixed_layout:
            raise SlideError("A chart needs a page with a drawing area.")
        drawing = []
        result = _chart_call(call, data, title, request, complete, trace, drawing)
        raw.update(_cards(result, data["layout"], call["language"] == "zh", op=call["op"]))
        return drawing
    result = checked_call(call, data, title, request, complete, trace, fixed_layout=fixed_layout)
    raw.update(_cards(result, data["layout"], call["language"] == "zh", op=call["op"],
                      work=call["args"].get("work")))
    if (call["op"] == "series_dc" and not fixed_layout and not review_diagram(data)
            and "change" not in call["args"]):
        return _series_figure(call["args"], title)[0]


def review_legacy(page, data, request, complete, trace):
    """Older clients supply neither a decision nor a scene contract. Check the parsed page."""
    from .lesson_validation import parse_page, unpack_steps
    title = page["plan"]["title"]
    raw = dict(page, layout=data["layout"])
    call = check_draft(raw, title, data["topic"], request, complete, trace)
    if call is None:
        return page
    raw.pop("slide_count", None)
    bind(raw, call, data, title, request, complete, trace)
    steps, _ = unpack_steps(raw, False)
    raw["items"] = [pair[:2] for pair in raw["items"]]
    checked = parse_page(raw, title, True, image="scene" in page, review_steps=steps)
    if data.get("sequential"):
        checked.update(slide_count=page["slide_count"], icons=[None] * len(steps))
        if data.get("guided"):
            checked["steps"] = steps
    return checked
