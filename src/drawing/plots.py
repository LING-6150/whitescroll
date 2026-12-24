"""Calculate editable math sketches without evaluating user code."""
import math
import re


# One continuous pen stroke, including both endpoints. Keep the validator
# and MCP discovery in sync with the longest plot we emit.
MAX_LINE_POINTS = 97

_ASK = r"(?:(?:can|could|would) you )?(?:please )?"
_DRAW = r"(?:draw|sketch|plot|graph|show|illustrate)(?: me)? "
_FREQUENCY = r"(low|high)[ ‐‑-]freq(?:uency)?"
_WAVE = re.compile(
    _ASK + rf"(?:{_DRAW})?(?:a |the )?(?:(?:graph|plot) of (?:a |the )?)?"
    rf"(?:{_FREQUENCY} )?(sine|cosine|sinusoidal)(?: ?(?:wave|curve|graph|plot|signal))?"
    rf"(?: (?:on a graph|with axes|with (?:a )?{_FREQUENCY}))?[.!?]*", re.I)
_WAVE_ZH = re.compile(r"(?:请)?(?:帮我|给我)?(?:画出|画|绘制|显示)?(?:一[条个幅])?"
                      r"([低高]频)?(正弦|余弦)(?:波|曲线|图像)?[。！]*")
_SQUARE = re.compile(
    _ASK + _DRAW + r"(?:(?:a |the )?graph of )?y\s*=\s*x(?:²|\s*\^\s*2| squared)"
    r"(?: (?:for x )?from (-?\d{1,2}) to (-?\d{1,2}))?(?: on a graph)?[.!?]*", re.I)


def requests_plot(question):
    """Reserve plot mode for direct instructions, leaving discussion of graphs alone."""
    if re.search(r"\b(?:how to|graph theory|plot twist|python|matplotlib|code)\b", question, re.I):
        return False
    return bool(re.match(_ASK + r"(?:plot (?!of )|graph |" + _DRAW +
                         r".*\b(?:graph|plot|curve|waveform|sine|cosine)\b)", question, re.I)
                or re.match(r"(?:请)?(?:帮我|给我)?(?:画出|画|绘制).*(?:函数图|曲线|波形)", question))


def board_plot(data):
    question = data["question"]
    plot = function_plot(question)
    if plot:
        return plot
    # Short board requests often consist of the three labels alone. Keep
    # unrelated key management, prose questions and custom examples with the tutor.
    if re.search(r"\d|°|\b(?:api|secret|password|encryption|code|python)\b", question, re.I):
        return None
    short = re.fullmatch(r"(?:rope|rotary|query|queries|key|keys|q|k|vectors?|rotations?|and|[\s,→/&+-]|"
                         r"查询|键|旋转|向量|和)+[.!?]*", question, re.I)
    if not short and not re.match(_ASK + _DRAW + r"(?!how to\b)|(?:请)?(?:画出|画|绘制|显示)", question, re.I):
        return None
    focus = question
    context = " ".join((data["topic"], data["page"], data["context"]))
    if re.fullmatch(_ASK + _DRAW + r"(?:this|it|that)(?: again)?[.!?]*", question, re.I):
        history = data["history"]
        focus = history[-1]["answer"] if history else context
    pair = (re.search(r"\b(?:query|queries|q)\b|查询", focus, re.I) and
            re.search(r"\b(?:keys?|k)\b|键", focus, re.I))
    if pair and (re.search(r"\brotat\w*|旋转", focus, re.I) or
                 re.search(r"\b(?:rope|rotary position\w*)\b|旋转位置", focus+" "+context, re.I)):
        return _rotary_vectors(bool(re.search(r"[\u4e00-\u9fff]", question)))


def _rotary_vectors(chinese):
    # RoFormer, eq. 13 (https://arxiv.org/abs/2104.09864). One illustrative
    # coordinate pair, starting at (1, 0) for both Q and K, with theta = pi/6.
    shapes, arrows, labels = [], [], []
    for x, symbol, name, position, color in (
            (222, "Q", "查询" if chinese else "Query", 3, "blue"),
            (668, "K", "键" if chinese else "Key", 1, "green")):
        y, radius = 193, 118
        angle = position * math.pi/6

        def point(r, a):
            return [x + round(r*math.cos(a)), y - round(r*math.sin(a))]

        shapes.append(dict(type="circle", color="ink", points=[x, y, radius]))
        arc = [v for i in range(25) for v in point(62, angle*i/24)]
        shapes.append(dict(type="line", color="orange", points=arc))
        arrows.append(dict(type="arrow", color="ink", points=[x, y, *point(radius, 0)]))
        arrows.append(dict(type="arrow", color=color, points=[x, y, *point(radius, angle)]))
        caption = f"{name} · 位置 {position}" if chinese else f"{name} · position {position}"
        labels.extend([
            dict(type="text", color="ink", points=point(147, 0), text=symbol),
            dict(type="text", color=color, points=point(150 if position==3 else 174, angle), text=symbol+"′"),
            dict(type="text", color="orange", points=[x+60, y+49], text=f"{position*30}°"),
            dict(type="text", color=color, points=[x, 358], text=caption),
        ])
    answer = ("在这个 RoPE 示例中，Q 和 K 起初同向。每个位置旋转 30°，相隔两个位置就相差 60°。"
              if chinese else "In this RoPE example, Q and K start aligned. At 30° per position, "
              "the two-position gap puts them 60° apart.")
    return dict(answer=answer, expand=True, drawing=shapes+arrows+labels)


def function_plot(question):
    # Qwen sometimes mirrors curves vertically, even with accurate captions.
    # Only use known functions and fully matched parameters.
    if match := _SQUARE.fullmatch(question):
        start, end = map(int, match.groups()) if match[1] else (-2, 2)
        if start >= end:
            return None
        return calculated_plot(dict(function="square", domain=[start, end]))

    # Only full matches get an illustrative time scale. Leave equations,
    # specified parameters, comparisons and follow-up questions to the tutor.
    match = _WAVE.fullmatch(question)
    chinese = match is None
    if chinese:
        match = _WAVE_ZH.fullmatch(question)
    if not match:
        return None
    speed, name = match.group(1, 2)
    if not chinese and match[3]:
        if speed:
            return None
        speed = match[3]
    cycles = {"low": 1, "低频": 1, "high": 4, "高频": 4}.get((speed or "").lower(), 2)
    cosine = name.lower() in ("cosine", "余弦")
    return calculated_plot(dict(function="cos" if cosine else "sin", cycles=cycles, chinese=chinese))


def calculated_plot(value):
    """A model selects the function. Only the calculator supplies its coordinates."""
    kind = value["function"]
    if kind == "square" and set(value) == {"function", "domain"}:
        domain = value["domain"]
        if (not isinstance(domain, list) or len(domain) != 2 or
                not all(type(x) is int and -99 <= x <= 99 for x in domain) or domain[0] >= domain[1]):
            raise ValueError("Invalid function domain.")
        start, end = domain
        answer = f"The graph of y = x² shows the square of each x from {start} to {end}."
        return _plot(answer, lambda x: x*x, (start, end), (0, max(start*start, end*end)))
    chinese = value.get("chinese", False)
    if type(chinese) is not bool:
        raise ValueError("Invalid label option.")
    if kind == "rotary" and set(value) <= {"function", "chinese"}:
        return _rotary_vectors(chinese)
    cycles = value.get("cycles")
    if (kind not in ("sin", "cos") or value.keys() - {"function", "cycles", "chinese"}
            or type(cycles) is not int or not 1 <= cycles <= 8):
        raise ValueError("Unsupported function or cycle count.")
    cosine = kind == "cos"
    wave = math.cos if cosine else math.sin
    if chinese:
        label = "余弦波" if cosine else "正弦波"
        answer = f"这条{label}在 4 秒内完成 {cycles} 个周期，频率为 {cycles / 4:g} Hz。"
    else:
        label = "cosine" if cosine else "sine"
        answer = (f"This {cycles / 4:g} Hz {label} wave completes "
                  f"{cycles} cycle{'s' if cycles != 1 else ''} in 4 seconds.")

    return _plot(answer, lambda t: wave(math.tau*cycles*t/4), (0, 4), (-1, 1),
                 unit=" 秒" if chinese else " s")


def _plot(answer, function, domain, value_range, unit=""):
    # Keep the curve, axes, tick marks and labels in the same coordinate system.
    # Positive mathematical y points up, while board y increases downward.
    left, right = domain
    low, high = value_range

    def px(x):
        return round(96 + 752*(x-left)/(right-left))

    def py(y):
        return round(314 - 236*(y-low)/(high-low))

    points = []
    for i in range(MAX_LINE_POINTS):
        x = left + (right-left)*i/(MAX_LINE_POINTS-1)
        points.extend([px(x), py(function(x))])
    drawing = [{"type": "line", "color": "blue", "points": points}]
    x0, y0 = px(0 if left <= 0 <= right else left), py(0)
    xs = [left + (right-left)*i/4 for i in range(5)]
    ys = [high, (low+high)/2, low]
    for x in map(px, xs):
        if x != x0:
            drawing.append({"type": "line", "color": "ink", "points": [x, y0-7, x, y0+7]})
    for y in map(py, ys):
        if y != y0:
            drawing.append({"type": "line", "color": "ink", "points": [x0-7, y, x0+7, y]})
    for axis in ([x0, 344, x0, 32], [96, y0, 883, y0]):
        drawing.append({"type": "arrow", "color": "ink", "points": axis})
    for y in ys:
        if y or low < 0:
            label = f"{y:+g}" if low < 0 and y > 0 else f"{y:g}"
            drawing.append({"type": "text", "color": "ink", "points": [x0-48, py(y)],
                            "text": label.replace("-", "−")})
    for x in xs:
        drawing.append({"type": "text", "color": "ink", "points": [px(x), 366],
                        "text": f"{x:g}{unit}".replace("-", "−")})
    return {"answer": answer, "expand": True, "drawing": drawing}
