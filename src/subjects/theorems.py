"""Bounded, informal explanations. Only the structure can be checked here."""
from ..drawing.figures import array, fields, require
from ..lean import guards
from ..planner import clean, verbatim, visual_cards

OP = "theorem_explanation"
PROSE = ("hypotheses", "conclusion", "intuition", "example", "scope")
OUTLINES = {"theorem": "proofSketch", "conjecture": "progress", "conditional": "deduction"}
SECTIONS = tuple(OUTLINES.values())
REVIEW_AXES = ("goal", "statement", "reasoning", "example", "scope")
# Three numbered ideas fit one 210-character card. The expanded answer,
# including every justification and all headings, fits the 2500-character tutor limit.
IDEA_LIMIT, WHY_LIMIT = 65, 240
MAX_STEPS = 3
LABELS = {
    "en": dict(hypotheses="Setting and assumptions", theorem="Theorem", conjecture="Open conjecture",
               given="Given premises", conditional="What follows", deduction="Reasoning",
               intuition="Intuition", example="Example", proofSketch="Proof sketch",
               progress="Partial results", scope="Limits", gap="What remains open"),
    "zh": dict(hypotheses="背景与条件", theorem="定理", conjecture="未解决的猜想",
               given="给定前提", conditional="可推出的结论", deduction="推理过程",
               intuition="直观理解", example="例子", proofSketch="证明思路",
               progress="已有进展", scope="适用范围", gap="尚未解决的问题"),
}


def review_fields(args):
    """Expose prose for response review. Status and structural tags are immutable."""
    for key in PROSE:
        yield ("args", key), args[key], 210
    for section in SECTIONS:
        for index, step in enumerate(args.get(section, [])):
            for key, limit in (("idea", IDEA_LIMIT), ("why", WHY_LIMIT)):
                yield ("args", section, index, key), step[key], limit


def matches_review(source, args, reading):
    """Compare a closed, validated statement reading with the final explanation."""
    if reading.get("status") == "unclear":
        return False
    checks = reading["checks"]
    return (guards.quoted(source, reading["evidence"]) and
            guards.reviewed([args["status"], args["language"]],
                            [reading["resultStatus"], reading["language"]],
                            list(REVIEW_AXES), list(checks), list(checks.values())))


def explain(value):
    fields(value, "op title args")
    require(value["op"] == OP, "Choose theorem_explanation.")
    title = verbatim(value["title"], 110)
    args = value["args"]
    fields(args, "status language " + " ".join(PROSE), " ".join(SECTIONS))
    language = verbatim(args["language"], 2)
    require(language in LABELS, "Choose en or zh for the headings.")
    status = verbatim(args["status"], max(map(len, OUTLINES)))
    sections = [key for key in SECTIONS if key in args]
    require(len(sections) == 1, "Supply exactly one of proofSketch, progress or deduction.")
    section, = sections
    steps = array(args[section], 2, MAX_STEPS)
    for step in steps:
        fields(step, "idea why")
    ideas = [verbatim(step["idea"], IDEA_LIMIT) for step in steps]
    reasons = [verbatim(step["why"], WHY_LIMIT) for step in steps]
    require(guards.theorem_outline([status], sections, [clean(s, IDEA_LIMIT) for s in ideas]),
            "Use distinct ideas and pair theorem with proofSketch, conjecture with progress "
            "or conditional with deduction.")
    labels = LABELS[language]
    headings = dict(labels, conclusion=labels[status])
    if status == "conjecture":
        headings["scope"] = labels["gap"]
    elif status == "conditional":
        headings["hypotheses"] = labels["given"]
    short = {key: verbatim(args[key], 210) for key in PROSE}
    numbered = [f"{i}. {idea}" for i, idea in enumerate(ideas, 1)]
    short[section] = " ".join(numbered)
    order = ("hypotheses", "conclusion", "intuition", "example", section, "scope")
    board = visual_cards(dict(title=title, layout="table", items=[
        dict(label=headings[key], detail=short[key]) for key in order]))
    expanded = dict(short)
    expanded[section] = "\n".join(f"{item}\n{why}" for item, why in zip(numbered, reasons))
    answer = "\n\n".join([title, *(f"{headings[k]}\n{expanded[k]}" for k in order)])
    return dict(status=status, verified=False, board=board, answer=verbatim(answer, 2500))
