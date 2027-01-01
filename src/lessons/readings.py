"""Give each measured lesson cue exactly the marks it reveals."""
from fractions import Fraction

from ..drawing.figures import fmt, number, require, secant_data
from ..lean import guards, runtime as rules
from ..subjects import circuits
from ..subjects.science import QUANTITIES, series_principle, series_readings
from ..subjects.library import formulas
from ..subjects.numerical import WORKSHEETS
from .study import secant_ends, worked_cards


def _curve(state, marks, zh):
    curve = secant_data(state["args"])
    ends = secant_ends(len(marks), bool(curve.tangent))
    readings = []
    fixed = curve.fixed
    x = fmt(curve.anchor)
    for i, end in enumerate(ends):
        # The final mark of each complete group is its actual caption.
        caption = marks[end-1]["text"]
        if i == 0:
            label = "固定点" if zh else "Fixed point"
            say = f"在曲线上固定 {caption}。" if zh else f"Keep {caption} fixed on the curve."
        elif i <= len(curve.lines):
            label = "割线" if zh else "Secant"
            previous = curve.lines[i-2][0] if i > 1 else None
            if previous is not None and abs(curve.lines[i-1][0]-curve.anchor) < abs(previous-curve.anchor):
                say = (f"动点更靠近 {fixed}，现在 {caption}。" if zh else
                       f"The horizontal gap to {fixed} decreases. Now {caption}.")
            else:
                say = (f"连接 {fixed} 与 {caption}，m 表示割线斜率。" if zh else
                       f"Join {fixed} to {caption}. Here m is the slope of the secant.")
        else:
            label = "切线" if zh else "Tangent"
            say = (f"在 {fixed} 处，切线的斜率为 {caption}。" if zh else
                   f"At {fixed}, the tangent slope is {caption}.")
        readings.append((end, label, say, caption))
    if curve.tangent:
        notes = ("动点沿曲线趋近固定点时，割线斜率的极限是该点的导数。" if zh else
                 "As the moving point approaches the fixed point along the curve, the secant slope tends to the derivative.")
        question = f"在 x = {x} 处切线斜率是多少？" if zh else f"What is the tangent slope at x = {x}?"
    else:
        notes = ("割线连接曲线上两个不同的点，斜率是纵坐标的变化量除以横坐标的变化量。" if zh else
                 "A secant joins distinct points. Divide the change in y by the change in x to find its slope.")
        question = "最后一条割线的斜率是多少？" if zh else "What is the last secant slope?"
    return readings, notes, question, readings[-1][3]


# A retained diagram keeps identical measurements. The section determines
# the new inference and quiz. Each pair contains English and Chinese text.
PARALLEL_LESSONS = {
    "terms": (
        ("Reading the units", "识别单位"),
        ("Read V across the branches, R on a resistor and I along a path.", "看支路两端的电压 V、电阻的阻值 R 和沿路径流动的电流 I。"),
        ("Use the voltage across a branch and its resistance to calculate a current in amperes.", "用支路电压和电阻求电流，电流的单位是安培。"),
        ("Which unit identifies the current in a branch?", "哪个单位表示支路电流？"),
        ("Amperes (A) measure current. Ohms (Ω) measure resistance.", "安培（A）表示电流，欧姆（Ω）表示电阻。")),
    "mechanism": (
        ("Splitting and rejoining", "分流与汇合"),
        ("Follow the current from the split through each path to the return.", "从分流点出发，沿各条支路追踪电流，直到汇合点。"),
        ("Count each conducting path once as the currents rejoin at the return.", "各支路电流在回路汇合，每条导通支路只计一次。"),
        ("How does the return current relate to the currents at the split?", "汇合后的电流与各支路电流有什么关系？"),
        ("The return carries the sum of the branch currents. Charge is conserved.", "回路中的总电流等于各支路电流之和，因为电荷守恒。")),
    "comparison": (
        ("Equal and unequal resistance", "相同与不同的电阻"),
        ("Compare two paths at the same positive voltage using I = V/R.", "在相同的正电压下，用 I = V/R 比较两条支路。"),
        ("Compare the resistance labels before comparing currents at the common voltage.", "在共同电压下，先比较电阻标注，再对照电流。"),
        ("When do two of these paths carry equal currents?", "在相同的正电压下，两条支路何时电流相等？"),
        ("Equal resistances give equal currents. The smaller resistance otherwise carries more.", "电阻相同时电流相等。电阻不同时，电阻较小的支路电流较大。")),
    "worked": (
        ("Finding the total", "计算总电流"),
        ("Use the branch voltage with each resistance separately before adding currents.", "先把支路电压分别除以各支路电阻，再把电流相加。"),
        ("Add the individual currents with their full precision, then round the total for display.", "逐条计算支路电流，先用精确值相加，再按显示精度给出总电流。"),
        ("Why would adding the resistances first give the wrong current?", "为什么不能先把各支路电阻相加再求电流？"),
        ("Adding resistances describes a series path. Here each branch spans the two junctions.", "电阻直接相加适用于串联。这里每条支路都承受两个节点之间的全部电压。")),
    "application": (
        ("Independent loads", "独立负载"),
        ("Imagine separate devices connected across the same two supply rails.", "设想不同用电器都接在同一对供电线上。"),
        ("An independent path can still conduct when another device is disconnected.", "当另一用电器断开时，独立支路仍可导通。"),
        ("What keeps a device’s current steady when another is disconnected?", "另一用电器断开时，什么条件能让本支路电流保持不变？"),
        ("Keeping the branch voltage and resistance fixed keeps V/R unchanged.", "本支路电阻和两端电压都保持不变时，V/R 保持不变。")),
    "misconception": (
        ("Voltage at the split", "分流处的电压"),
        ("Trace both ends of each branch back to the same pair of nodes.", "沿每条支路的两端回溯，找到共同的两个节点。"),
        ("The voltage across a branch is the difference in potential between its endpoints.", "每条支路的电压都是其两个端点之间的电势差。"),
        ("Do more parallel paths divide the voltage between those nodes?", "增加并联支路会把这两个节点之间的电压平分吗？"),
        ("No. Every path spans the same potential difference. Current divides at a junction.", "不会。每条支路跨接同一对节点，电势差相同。分流的是电流。")),
    "practice": (
        ("Checking a missing current", "核对缺失的支路电流"),
        ("Use the sum of currents as a check on any one branch reading.", "用电流之和核对任意一条支路的读数。"),
        ("Include every branch once when checking the current at the return terminal.", "核对回路电流时，每条支路都应计入一次。"),
        ("Given the total and every other branch current, how can you recover a missing reading?", "已知总电流及其余各支路电流，如何求出缺失的支路电流？"),
        ("Subtract the sum of the other branch currents from the total.", "从总电流中减去其余各支路电流之和。")),
    "prediction": (
        ("Changing the voltage", "改变支路电压"),
        ("Hold all resistances fixed and consider raising the common voltage.", "保持所有电阻不变，设想提高共同的支路电压。"),
        ("At fixed resistance, the current in a branch scales with the voltage across it.", "电阻不变时，每条支路的电流与其两端电压成正比。"),
        ("What happens to the total if the voltage across every branch doubles?", "如果每条支路两端的电压都变为原来的两倍，总电流会怎样？"),
        ("Doubling the common voltage at fixed resistances doubles each current and their sum.", "各支路的 V/R 都变为原来的两倍，所以总电流也变为原来的两倍。")),
    "conditions": (
        ("What a reading requires", "计算电流的条件"),
        ("Distinguish the voltage across the parallel group from a supply rating.", "区分并联部分两端的电压与电源电压。"),
        ("Shared loads can take part of the supply voltage before the paths split.", "分流前的公共负载可能分去部分电源电压。"),
        ("If a shared lead has a voltage drop, which voltage belongs in I = V/R?", "如果公共引线上有电压降，I = V/R 中应该用哪个电压？"),
        ("Use the voltage between the branch junctions after accounting for the shared drop.", "应扣除公共引线上的电压降，使用支路两端节点之间的电压。")),
    "transfer": (
        ("Adding another path", "增加一条支路"),
        ("Imagine a new positive resistance connected across the same two nodes.", "设想在同一对节点之间再接入一个阻值为正的电阻。"),
        ("A new branch contributes its own current. Check the voltage across the group again.", "新增支路会贡献自己的电流。要重新核对并联部分两端的电压。"),
        ("With a fixed positive branch voltage, how would you find the new total?", "保持支路电压为正且不变，怎样求接入新支路后的总电流？"),
        ("At fixed branch voltage, keep the existing currents and add V/R for the new path.", "支路电压不变时，原有各支路电流不变，在原总电流上加上新支路的 V/R。")),
}


def _reading(value):
    label = fmt(value)
    return label if Fraction(label) == value else "≈ " + label


def _parallel(args, branches, marks, steps, zh, goal):
    # Use the same IDs as playback, including when several resistors are
    # revealed together. Never name a branch before its caption appears.
    voltage = branches.voltage
    shared = "各支路连接相同的两个节点，因此电压相同" if zh else "Each branch joins the same two nodes, so all share the same voltage"
    if voltage is not None:
        shared += f" ({_reading(voltage)} V)"
    shared += "。" if zh else "."
    law = "用 I = V/R 计算每条支路的电流。" if zh else "Use I = V/R for each branch."
    r = branches.resistance
    equal = len(r) == len(branches.ids) and all(
        rules.direction(value, r[branches.ids[0]]) == 0 for value in r.values())
    if equal:
        relation = "电阻相同，电流也相同。" if zh else "Equal resistances give equal currents."
    else:
        relation = "电压相同时，电阻越小，电流越大。" if zh else "At equal voltage, less resistance means more current."
    notes = " ".join((shared, law, relation))
    question = ("若支路电压不变，电阻变为原来的两倍，电流如何变化？" if zh else
                "If a branch resistance doubles at the same voltage, what happens to its current?")
    answer = "由 I = V/R 可知，电流减半。" if zh else "The current halves because I = V/R."

    captions = {m["owner"]: m["text"] for m in marks if m.get("owner") and m["type"] == "text"}
    # The compact path layout omits ratings. The rail layout already puts
    # each typed rating alongside its current.
    if not any(m.get("wire") for m in marks):
        for k in branches.ids:
            if k in r:
                captions[k] += f" · {args['ohms'][k]} Ω"
    # The solver puts the total on the return terminal only when known.
    # Keep its exact/approximate sign and never sum rounded display values.
    terminal = captions[args["routes"][0][-1]]
    example = " / ".join([*(captions[k] for k in branches.ids), terminal])
    heading = "共同电压" if zh else "Shared voltage"
    if goal:
        heading, shared, relation, question, answer = (pair[int(zh)] for pair in PARALLEL_LESSONS[goal])
        notes = " ".join((shared, relation))
        example = " ".join((example, relation))

    readings = []
    start = 0
    for i, step in enumerate(steps):
        end = step["strokes"]
        keys = [m["owner"] for m in marks[start:end] if m.get("owner") in branches.ids]
        last = i == len(steps)-1
        if i == 0:
            label = heading
            say = detail = shared
        elif last or keys:
            label = ("支路比较" if zh else "Compare branches") if last or len(keys) > 1 else args["labels"][keys[0]]
            if last and goal:
                label = "核对结论" if zh else "Check the result"
                detail = terminal + " · " + relation
            else:
                values = " / ".join(captions[k] for k in (branches.ids if last else keys))
                detail = values + (("。" if zh else ". ") + relation if last else "")
            if keys and all(k in branches.current for k in keys):
                values = (", ".join(f"{args['labels'][k]} ({args['ohms'][k]} Ω)" +
                                    (f" 为 {_reading(branches.current[k])} A" if zh else
                                     f" carries {_reading(branches.current[k])} A") for k in keys))
                say = f"由 I = V/R，{values}。" if zh else f"By I = V/R, {values}."
            else:
                say = law
            if last:
                say += " " + relation
            if len(say) > 178:
                say = law + " " + relation
        elif any(m.get("owner") in branches.ids for m in marks[:end]):
            label = "回路" if zh else "Return path"
            say = detail = ("各支路的电流汇合后回到负极。" if zh else
                            "The branch currents rejoin and return to the negative terminal.")
        else:
            label = "欧姆定律" if zh else "Ohm’s law"
            say = detail = law
        readings.append((end, label, say, detail))
        start = end
    return readings, notes, question, answer, example


def _circuit(state, marks, zh):
    args = state["args"]
    resistance = args.get("ohms", {})
    series = series_readings(args)
    lamps = {}
    if not series and "lamp" in args.get("components", {}).values():
        lamps = circuits.solve(args, args["routes"], args["labels"], args.get("blocked", []),
                               compact=True).lamps
    if series:
        total, current, drops = series
        notes = series_principle(zh) + ("各电压降之和等于电源电压。" if zh else
                                        " Their voltage drops add up to the supply voltage.")
        question = "串联电路的总电阻和电流是多少？" if zh else "What are the total resistance and series current?"
        answer = f"ΣR = {fmt(total)} Ω, I = {fmt(current)} A"
    elif lamps:
        notes = ("沿电源正极到负极的完整路径检查每个灯泡。开关断开只会切断经过它的路径。" if zh else
                 "Trace each lamp from positive to negative. An open switch breaks only the paths that pass through it.")
        question = "哪些灯泡有完整的通路？" if zh else "Which lamps have a complete conducting path?"
        answer = " / ".join(m["text"] for m in marks if m.get("owner") in lamps)
    else:
        notes = ("从电源沿每条支路检查通断。开路支路中的电流为零。" if zh else
                 "Trace each path from the supply. An open path carries no current.")
        question = "开路支路中的电流是多少？" if zh else "What current flows through an open path?"
        answer = "0 A"
    readings = []
    for i, mark in enumerate(marks, 1):
        if mark["type"] != "text":
            continue
        key = mark["owner"]
        label = mark["text"]
        if key == args["routes"][0][0]:
            if not series and "volts" in args:
                label += f" · {fmt(number(args['volts']))} V"
            say = f"从正极开始。{label}。" if zh else f"Start at the positive terminal. {label}."
        elif series and key in drops:
            say = (f"{label}。电流乘以电阻得到电压降。" if zh else
                   f"{label}. Multiply current by resistance to get the voltage drop.")
        elif series and key == args["routes"][0][-1]:
            say = (f"回到负极 {label}。" if zh else f"Return to {label}. ") + series_principle(zh)
        else:
            if key in resistance:
                label += f" · {fmt(number(resistance[key]))} Ω"
            if key in lamps:
                reason = (("有完整通路，灯亮" if lamps[key] else "没有完整通路，灯灭") if zh else
                          ("The lamp has a complete path and lights." if lamps[key] else
                           "The lamp stays dark because its path is open."))
                say = f"{label}。{reason}。" if zh else f"{label}. {reason}"
            else:
                say = f"沿电路观察 {label}。" if zh else f"Trace the path through {label}."
        readings.append((i, args["labels"][key], say, label))
    return readings, notes, question, answer


def rectangle_principle(zh):
    """The same unit definition and check accompany card and measured lessons."""
    if zh:
        return ("边长为一米的正方形面积是一平方米。长方形的长和宽都用米表示时，长乘宽就能算出它占多少平方米。",
                "为什么长和宽用米表示，面积却用平方米表示？")
    return ("A square metre is the area of a square one metre on each side. Length times width in "
            "metres counts these squares, including partial ones.",
            "Why does multiplying two lengths in metres give square metres?")


def worksheet_note(op, zh, selected=None):
    """Describe the same measured work to reviewers and students, without computed answers."""
    if op == "rectangle_area":
        return rectangle_principle(zh)[0]
    if selected or op in WORKSHEETS:
        labels = formulas(op)
        working = " · ".join(labels[s] for s in (selected or labels))
        return f"把已知量代入公式 {working}。" if zh else f"Substitute the given values into {working}."
    notes = {
        "amount": ("Divide the mass by the molar mass to obtain the amount of substance.", "物质的量等于质量除以摩尔质量。"),
        "molarity": ("Divide moles of solute by the total solution volume in litres.", "物质的量浓度等于溶质的物质的量除以溶液的体积。"),
        "dilution": ("Adding solvent conserves the amount of solute. Both volumes must use the same units.", "稀释时溶质的物质的量保持不变，两个体积要使用相同单位。"),
        "net_force": ("Mass times acceleration gives the signed force along the chosen axis.", "沿指定方向，合力等于质量与加速度的乘积。"),
        "kinetic_energy": ("Reversing velocity leaves the kinetic energy unchanged because the speed is squared.", "动能与速率的平方成正比，速度方向反转不会改变动能。"),
        "motion_1d": ("For constant acceleration, displacement equals average velocity times elapsed time.", "匀加速直线运动的位移等于平均速度与时间的乘积。"),
        "linear_equation": ("Subtract the constant from each side, then divide by the nonzero coefficient.", "等式两边先减去常数项，再除以非零的未知数系数。"),
    }
    return notes[op][int(zh)]


def _worksheet(state, marks, zh):
    labels = ("条件","计算","结果") if zh else ("Given","Calculation","Result")
    readings = []
    for i,m in enumerate(marks,1):
        label = labels[0 if "id" in m else 2 if i==len(marks) else 1]
        readings.append((i,label,m["text"],m["text"]))
    op = state["op"]
    if "outputs" in state:
        # A projected worksheet has an input mark for each given, followed by
        # one formula and one result for each independently requested symbol.
        selected = state["outputs"]
        require(len(marks) == len(QUANTITIES[op]) + 2 * len(selected), "Incomplete worksheet results.")
        names = "、".join(selected) if zh else ", ".join(selected)
        answer = " · ".join(m["text"] for m in marks[len(QUANTITIES[op])+1::2])
        return (readings, worksheet_note(op, zh, selected),
                f"根据已知条件，{names} 的值是多少？" if zh else f"Calculate {names} from the given values.",
                answer)
    if op == "rectangle_area":
        note, question = rectangle_principle(zh)
        return readings, note, question, note
    return (readings, worksheet_note(op, zh),
            "根据已知条件，计算结果是多少？" if zh else "What result follows from the given quantities?",
            marks[-1]["text"])


def measured_steps(rows, count):
    """Retain only the positions of explicit card-free steps in a measured lesson."""
    steps = [{} for _ in range(count)]
    if isinstance(rows, list) and len(rows) == count:
        card = 0
        for step, row in zip(steps, rows):
            if row is False or (isinstance(row, dict) and row.keys() <= {"say", "add", "hold"}
                                and isinstance(row.get("say"), str) and row["say"].strip()):
                step["card"] = None
            else:
                step["card"] = card
                card += 1
    return steps


def _trajectories(marks, reading, zh):
    interval, first, second, gap = reading["steps"]
    answer = reading["answer"]
    principle = ("两条线的交点表示同一时刻两者位置相同。只检查指定的时间段。" if zh else
                 "The lines meet when both positions are equal at the same time. Check only the given interval.")
    question = "在这段时间内，两者何时何地相遇？" if zh else "When and where do they meet within this interval?"
    labels = ("时间段", "轨迹一", "轨迹二", "相遇") if zh else ("Time window", "First path", "Second path", "Meeting")
    ends = [i for i, mark in enumerate(marks, 1) if mark.get("id")]
    details = [interval, first, second, gap + " · " + answer]
    cues = [principle + " " + interval, first, second, details[-1]]
    return list(zip([ends[0]-2, *ends, len(marks)],labels,cues,details,strict=True)), principle, question, answer


def card_schedule(layout, steps):
    # A legacy renderer can supply bare reveal steps or narration to replace,
    # without any card assignment. A supplied mask has explicit card positions.
    implicit = all("card" not in s for s in steps) or all(
        "text" in s and s.get("card") is None for s in steps)
    if implicit:
        schedule = [layout != "compare" or i in (0, len(steps)-1) for i in range(len(steps))]
    else:
        schedule = [s.get("card", i) is not None for i, s in enumerate(steps)]
    require(guards.valid_cards(layout, schedule, len(steps)), "Invalid measured card schedule.")
    return schedule


def bind(raw, state, drawing, steps, language, *, reading=None, goal=None):
    """No model-supplied amounts enter speech, cards, summary or quiz."""
    require(language in ("en", "zh"), "Choose en or zh for measured narration.")
    zh = language == "zh"
    parallel = circuits.parallel_readings(state["args"]) if state["op"] == "circuit" else None
    if parallel:
        readings, notes, question, answer, example = _parallel(state["args"], parallel, drawing, steps, zh, goal)
    elif state["op"] == "trajectories":
        readings, notes, question, answer = _trajectories(drawing, reading, zh)
    else:
        source = _curve if state["op"] == "secant" else _worksheet if state["op"] in QUANTITIES else _circuit
        readings, notes, question, answer = source(state, drawing, zh)
    schedule = card_schedule(raw["layout"], steps)
    cards = []
    start = 0
    for i, step in enumerate(steps):
        end = step["strokes"]
        group = [readings[i]] if parallel else [r for r in readings if start < r[0] <= end]
        if group:
            label = group[-1][1]
            if state["op"] == "circuit" and len(group) > 1:
                # The cue covers every newly revealed device, even across branches.
                names = " / ".join(row[1] for row in group)
                label = names if len(names) <= 40 else ("电路元件" if zh else "Circuit components")
            detail = " · ".join(r[3] for r in group)
            say = " ".join(r[2] for r in group)
            if state["op"] in QUANTITIES:
                say = label + " · " + detail + ("。" if zh else ".")
                if start == 0:
                    say = notes + ("" if zh else " ") + say
            if len(say) > 178:
                say = f"读图中的标注。{detail}。" if zh else f"Read the marked values. {detail}."
        else:
            label = "观察" if zh else "Review"
            say = detail = ("观察已显示的标记，检查它们之间的关系。" if zh else
                            "Review the visible marks and how they relate to each other.")
        step.update(text=say, card=len(cards) if schedule[i] else None)
        step.pop("hold", None)
        if schedule[i]:
            cards.append([label, detail, "-"])
        start = end
    if raw["layout"] == "timeline" and (worked := worked_cards(state, steps)):
        cards = [[a,b,"-"] for a,b in worked]
    require(all(len(s["text"]) <= 178 for s in steps), "Split the readings across more steps.")
    raw.update(items=cards, narrative=" ".join(s["text"] for s in steps), notes=notes,
               question=question, answer=answer)
    if state["op"] == "circuit":
        raw["example"] = example if parallel else " / ".join(r[3] for r in readings)
