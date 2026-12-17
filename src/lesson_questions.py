"""Bilingual questions shared by the server and offline lessons."""
from itertools import product
import re


# The offline demo ships the same finite phrases and selection keys. Match the
# whole question so another number, force or condition cannot slip through.
def _phrases(*choices):
    return ["".join(words) for words in product(*(choice.split("|") for choice in choices))]


def _direction_questions(en, zh, direction, pointing, *, extra=()):
    return (
        _phrases("why does ", en, " point | act ", direction)
        + _phrases("why is ", en, " pointing ", direction) + list(extra),
        _phrases(zh, "为什么", pointing) + _phrases("为什么", zh, pointing),
    )


QUESTIONS = {
    "step": (
        ["why this step", "why do we do this", "why do we do this step", "what does this step mean",
         "how did we get this step", "how did we get this line", "explain this step", "can you explain this step"],
        _phrases("这一步|这步|这一行", "为什么|怎么来的|是怎么来的|是什么意思|为什么这样做")
        + ["为什么这样做", "为什么要这样做", "解释一下这一步"]),
    "term": (
        ["why this term", "why is this term here", "where did this term come from", "where does this term come from",
         "what does this term mean", "how did we get this term", "explain this term", "can you explain this term"],
        _phrases("这项|这一项", "是什么意思|怎么来的|是怎么来的|从哪里来的|是干什么的")
        + ["为什么这一项", "为什么有这一项", "解释一下这一项"]),
    "four": (
        ["why 4", "why four", "how did we get 4", "how did you get 4"]
        + _phrases("where did |where does ", "4|the 4|this 4|that 4|the four", " come from"),
        _phrases("4|四|这个4|这个四|这里的4", "怎么来的|是怎么来的|从哪来的|从哪里来的|是怎么算出来的")
        + ["4从哪来", "4从哪里来"]),
    "add": (
        _phrases("why |why do we |why did we |why did you |why do you |why do we need to ", "add ", "4|four|4 here")
        + _phrases("where did |where does ", "the extra 4|that extra 4|the extra four|the +4|+4", " come from")
        + ["why +4", "why plus 4", "why are we adding 4", "why is it 4", "why add the extra 4"],
        _phrases("为什么|为什么要|为什么要再|为什么要多|这里为什么要|为什么要在这里", "加4|加四|加上4")
        + ["为什么加了4", "为什么要补4", "为什么补4", "为什么是+4", "为什么+4", "为什么是4", "为什么是四"]
        + _phrases("这个+4|+4|多出来的4", "怎么来的|是怎么来的|从哪来的")),
    "subtract": (
        _phrases("why |why do we |why did we |why did you |why do we need to ",
                 "subtract 4|subtract four|subtract 4 again|subtract 4 here|take 4 back out|take 4 away|subtract the 4 we just added")
        + ["why -4", "why minus 4", "why are we subtracting 4", "why are we taking 4 back out"]
        + _phrases("where did |where does ", "the -4|-4", " come from"),
        _phrases("为什么|为什么要|为什么还要|为什么又要|为什么要再|为什么再|为什么又", "减4|减四|减去4|减掉4")
        + ["为什么是-4", "为什么-4", "为什么又减了4", "为什么要把4减回去", "为什么要把4减掉"]
        + _phrases("这个-4|-4|负四", "怎么来的|是怎么来的|从哪来的")),
    "step-2": (
        _phrases("why |why do we |why did we ", "add and subtract 4|add 4 and subtract 4|add 4 then subtract 4")
        + ["why does the value stay the same"],
        _phrases("为什么|为什么要|配方时，为什么", "加了4又要减4|加4又减4|先加4再减4|加4又要减4")
        + ["为什么值不变", "为什么等式仍然成立"]),
    "linear": (["why -4x", "what does -4x mean", "why is b -2"], ["为什么是-4x", "为什么b是-2", "一次项有什么用"]),
    "square": (_phrases("why |how do we get ", "(x-2)²|(x -2)²") + ["how do we expand this square"],
               ["为什么是(x-2)²", "怎么展开这个平方", "这个平方是怎么来的"]),
    "constant": (["why -1", "why minus 1", "where did the -1 come from", "where does the -1 come from"],
                 _phrases("-1|这个-1|负一", "怎么来的|是怎么来的|从哪里来的") + ["为什么是-1", "为什么是负一"]),
    "arrow": (
        ["why this direction", "why does it point that way", "why is it pointing this way",
         "why does this force point this way", "which way does it point"]
        + _phrases("why does ", "it|this arrow|the arrow", " point ", "this way|in this direction"),
        _phrases("它|这个箭头|这支箭头|这个力", "为什么朝这个方向|为什么指向这个方向|为什么朝这边|为什么这样指")
        + ["为什么是这个方向", "为什么朝这个方向", "为什么指向这个方向"]),
}


def _alternative_addend(en, zh):
    return (
        _phrases("why not |why don't we |why can't we |shouldn't we |can we ", "add ", en, "| instead| instead of 4")
        + _phrases("why add 4 instead of |why 4 and not |why not ", en),
        _phrases("为什么不|为什么不能|为什么不是", "加|加上|补", zh, "|呢")
        + _phrases("不应该|是不是应该|可以", "加|补", zh, "吗")
        + _phrases("为什么不是|为什么加4而不是|为什么加4而不是加|为什么补4而不是补", zh),
    )


QUESTIONS["add-16"] = _alternative_addend("16|sixteen", "16|十六")
QUESTIONS["add-2"] = _alternative_addend("2|two", "2|二")
QUESTIONS["vertex"] = (
    _phrases("is the vertex |isn't the vertex |why isn't the vertex |shouldn't the vertex be ",
             "|at ", "(-2,-1)|(-2, -1)|(2,1)|(2, 1)|(-2,1)|(-2, 1)")
    + ["why is the vertex at 2 and not -2", "why is the vertex at 2 instead of -2",
       "why is the vertex at 2", "is the vertex at -2", "why isn't the vertex at -2"],
    _phrases("顶点是|顶点在|顶点不是|顶点不应该是", "(-2,-1)|(2,1)|(-2,1)", "吗")
    + _phrases("为什么顶点不是|顶点为什么不是", "(-2,-1)|(2,1)|(-2,1)")
    + _phrases("顶点|顶点的横坐标", "为什么是2|为什么不是-2|不是-2吗|为什么是2而不是-2")
    + ["为什么顶点的横坐标是2", "为什么顶点是2而不是-2"],
)


_FRICTION = "friction|the friction force|kinetic friction|the friction arrow"
_DRAG = "摩擦力|滑动摩擦力|摩擦力箭头"
QUESTIONS["Friction"] = (
    _phrases("why does ", _FRICTION, " point this way| point in this direction| oppose motion| oppose the motion")
    + _phrases("which way does ", _FRICTION, " point| act")
    + ["what is the direction of friction", "why does friction oppose sliding", "why is friction opposite to motion"],
    _phrases(_DRAG, "为什么朝这个方向|为什么指向这个方向|的方向是什么|指向哪里|的方向怎么判断|为什么和运动方向相反")
    + ["为什么摩擦力是这个方向", "摩擦力方向怎么判断", "怎么判断摩擦力的方向", "摩擦力为什么是这个方向"])


def _friction_questions(hill, side, direction, corner):
    return _direction_questions(
        _FRICTION + "|it|this arrow", _DRAG + "|它|这个箭头",
        f"{hill}hill|{hill} the ramp|{hill} the slope|{hill}|{hill}hill to the {side}",
        f"向{direction}|朝{direction}|沿斜面向{direction}|指向{direction}坡|指向{corner}方|朝{corner}方",
        extra=_phrases("why is friction ", f"{hill}hill|going {hill}hill|directed {hill}hill"))


QUESTIONS["down"] = _friction_questions("down", "right", "下", "右下")
QUESTIONS["up"] = _friction_questions("up", "left", "上", "左上")
QUESTIONS["Weight"] = _direction_questions(
    "weight|the weight|gravity|the weight arrow|it|this arrow", "重力|重力箭头|它|这个箭头",
    "down|straight down|vertically down|downward|this way|in this direction",
    "向下|朝下|竖直向下|垂直向下|指向正下方|指向这个方向")
QUESTIONS["Normal"] = _direction_questions(
    "the normal|the normal force|normal force|the normal arrow|it|this arrow", "支持力|法向力|支持力箭头|它|这个箭头",
    "up and to the right|up and right|outward|perpendicular to the ramp|this way|in this direction",
    "向右上方|指向右上方|朝右上方|垂直于斜面|垂直斜面|指向这个方向",
    extra=_phrases("why is the normal force perpendicular", "| to the ramp| to the surface| to the slope"))


def question_groups(obj, step, motion=None):
    """Map accepted question groups to optional corrections in English and Chinese."""
    if obj["type"] == "formula":
        part = obj["part"]
        groups = ["step"] if part == "line" else ["term", part]
        if step == "step-2":
            groups.append("four")
            if part == "line":
                groups.extend(("step-2", "add", "subtract"))
        groups = dict.fromkeys(groups)
        if step == "step-2" and part in ("add", "line"):
            groups["add-16"] = ("(x − 4)² gives the 16, but its middle term is −8x. We need −4x. ",
                                "用 16 配成 (x − 4)²，展开后一次项是 −8x，原式需要的是 −4x。")
            groups["add-2"] = ("Adding 2 leaves us 2 short. The constant comes from (−2) × (−2). ",
                               "只加 2 还差 2。展开后的常数项来自 (−2) × (−2)。")
        if step == "step-3" and part in ("square", "line"):
            groups["vertex"] = ("The vertex is (2, −1). The square reaches its minimum of 0 when x − 2 = 0, "
                                "so x = 2 and y = −1. ",
                                "顶点是 (2, −1)。当 x − 2 = 0 时，平方项取最小值 0，此时 x = 2，y = −1。")
        return groups
    groups = dict.fromkeys(("arrow", obj["label"]))
    if obj["label"] == "Friction":
        # Group names describe the direction asked about. If it agrees with
        # the block's motion it is the opposite of the measured friction.
        groups["up"] = groups["down"] = None
        groups[motion] = (("Here friction actually points downhill. ", "这里摩擦力实际沿斜面向下。")
                          if motion == "up" else
                          ("Here friction actually points uphill. ", "这里摩擦力实际沿斜面向上。"))
    return groups


_MATH_CHARS = str.maketrans("−－＋０１２３４５６７８９（），’", "--+0123456789(),'")


def question_match(question, groups):
    q = question.strip().lower().translate(_MATH_CHARS)
    q = re.sub(r"[?.？。！!]$", "", q).strip()
    q = re.sub(r"\s+", "" if re.search("[\u4e00-\u9fff]", q) else " ", q)
    q = re.sub(r"([+-]) ", r"\1", q)
    for key, correction in groups.items():
        for lang, phrases in enumerate(QUESTIONS[key]):
            if q in phrases:
                return lang, correction[lang] if correction else ""
    return None
