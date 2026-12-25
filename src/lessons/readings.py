"""Give each measured lesson cue exactly the marks it reveals."""
from ..drawing.figures import fmt, number, require, secant_data
from ..subjects.science import QUANTITIES, series_readings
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


def _circuit(state, marks, zh):
    args = state["args"]
    resistance = args.get("ohms", {})
    series = series_readings(args)
    if series:
        total, current, drops = series
        notes = ("串联电路中的电流处处相等。各电阻两端的电压之和等于电源电压。" if zh else
                 "Series components carry the same current. Their voltage drops add up to the supply voltage.")
        question = "串联电路的总电阻和电流是多少？" if zh else "What are the total resistance and series current?"
        answer = f"ΣR = {fmt(total)} Ω, I = {fmt(current)} A"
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
            say = (f"回到负极 {label}。各电压降之和等于电源电压。" if zh else
                   f"Return to {label}. The voltage drops add up to the supply voltage.")
        else:
            if key in resistance:
                label += f" · {fmt(number(resistance[key]))} Ω"
            say = f"沿电路观察 {label}。" if zh else f"Trace the path through {label}."
        readings.append((i, args["labels"][key], say, label))
    return readings, notes, question, answer


def _worksheet(state, marks, zh):
    notes = {
        "amount": ("Divide the mass by the molar mass to obtain the amount of substance.", "物质的量等于质量除以摩尔质量。"),
        "molarity": ("Divide moles of solute by the total solution volume in litres.", "物质的量浓度等于溶质的物质的量除以溶液的体积。"),
        "dilution": ("Adding solvent conserves the amount of solute. Both volumes must use the same units.", "稀释时溶质的物质的量保持不变，两个体积要使用相同单位。"),
        "net_force": ("Mass times acceleration gives the signed force along the chosen axis.", "沿指定方向，合力等于质量与加速度的乘积。"),
        "kinetic_energy": ("Reversing velocity leaves the kinetic energy unchanged because the speed is squared.", "动能与速率的平方成正比，速度方向反转不会改变动能。"),
        "motion_1d": ("For constant acceleration, displacement equals average velocity times elapsed time.", "匀加速直线运动的位移等于平均速度与时间的乘积。"),
        "linear_equation": ("Subtract the constant from each side, then divide by the nonzero coefficient.", "等式两边先减去常数项，再除以非零的未知数系数。"),
    }
    labels = ("条件","计算","结果") if zh else ("Given","Calculation","Result")
    readings = []
    for i,m in enumerate(marks,1):
        label = labels[0 if "id" in m else 2 if i==len(marks) else 1]
        readings.append((i,label,m["text"],m["text"]))
    op = state["op"]
    if op in WORKSHEETS:
        formulas = " · ".join(f"{s} = {expr}" for s, _, expr in WORKSHEETS[op]["outputs"])
        note = f"把已知量代入公式 {formulas}。" if zh else f"Substitute the given values into {formulas}."
    else:
        note = notes[op][int(zh)]
    return (readings, note,
            "根据已知条件，计算结果是多少？" if zh else "What result follows from the given quantities?",
            marks[-1]["text"])


def measured_steps(rows, count):
    """Retain only the positions of explicit card-free steps in a measured lesson."""
    steps = [{} for _ in range(count)]
    if isinstance(rows, list) and len(rows) == count:
        for step, row in zip(steps, rows):
            if row is False or (isinstance(row, dict) and row.keys() <= {"say", "add", "hold"}
                                and isinstance(row.get("say"), str) and row["say"].strip()):
                step["card"] = None
    return steps


def bind(raw, state, drawing, steps, language):
    """No model-supplied amounts enter speech, cards, summary or quiz."""
    require(language in ("en", "zh"), "Choose en or zh for measured narration.")
    zh = language == "zh"
    source = _curve if state["op"] == "secant" else _worksheet if state["op"] in QUANTITIES else _circuit
    readings, notes, question, answer = source(state, drawing, zh)
    # A numerical study supplies its own cards, including on pages where the
    # model used continuation steps only. Keep explicit pauses when possible.
    slots = [i for i, s in enumerate(steps) if s.get("card", i) is not None]
    if raw["layout"] == "compare" and len(slots) != 2:
        slots = [0, len(steps)-1]
    elif len(slots) < 2:
        slots = list(range(len(steps)))
    cards = []
    start = 0
    for i, step in enumerate(steps):
        end = step["strokes"]
        group = [r for r in readings if start < r[0] <= end]
        if group:
            label = group[-1][1]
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
        step.update(text=say, card=len(cards) if i in slots else None)
        step.pop("hold", None)
        if i in slots:
            cards.append([label, detail, "-"])
        start = end
    if raw["layout"] == "timeline" and (worked := worked_cards(state, steps)):
        cards = [[a,b,"-"] for a,b in worked]
    require(all(len(s["text"]) <= 178 for s in steps), "Split the readings across more steps.")
    raw.update(items=cards, narrative=" ".join(s["text"] for s in steps), notes=notes,
               question=question, answer=answer)
    if state["op"] == "circuit":
        raw["example"] = " / ".join(r[3] for r in readings)
