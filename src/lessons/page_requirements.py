"""Independent page requirements. Only typed fields select checks and repairs."""
from copy import deepcopy
import json
from unicodedata import category

from ..drawing.figures import array, fields, flag, number, passage, require
from ..engine.completeness import local_defaults
from ..lean import guards, lesson as rules
from ..subjects import trajectories
from ..planner import verbatim
from .lesson_prompts import STUDY_OPS


def _content(text):
    """Remove only exterior punctuation and spacing from a declared content range."""
    start, end = 0, len(text)
    def separator(c):
        return c.isspace() or category(c).startswith("P")
    while start < end and separator(text[start]):
        start += 1
    while end > start and separator(text[end-1]):
        end -= 1
    return text[start:end]


def _location(source, item):
    text = item["text"]
    starts = [i for i in range(len(source)) if source.startswith(text, i)]
    n = item["occurrence"]
    require(type(n) is int and 1 <= n <= len(starts), "Unknown bracket occurrence in the source.")
    return starts[n-1]


def previous_secant(data):
    """Only the public, immediately preceding version may supply unchanged operands."""
    prior = data.get("priorStudy")
    index = data.get("index")
    if (type(index) is int and index > 0 and isinstance(prior, dict)
            and prior.get("op") == "secant" and type(prior.get("version")) is int and prior["version"] == index
            and isinstance(prior.get("args"), dict)):
        return {k: prior["args"][k] for k in ("coefficients", "anchor", "samples", "tangent")
                if k in prior["args"]}
    return {}


def _operand(value, topic, *, previous=None, slot=0, size=1):
    # Check evidence for an already selected operand. Never scan for candidate inputs.
    require(type(value) in (str, int, float), "Expected a numeric operand.")
    literal = str(value)
    if type(value) is float and value.is_integer() and literal not in topic:
        literal = str(int(value))
    require(0 < len(literal) <= 32, "Invalid numeric evidence.")
    if isinstance(value, str):
        value = json.loads(value.replace("−", "-"))
    exact = number(value)
    if isinstance(previous, list) and slot < len(previous):
        # Project the same slot. A changed width or rational value needs new evidence.
        old = [str(len(previous)), str(number(previous[slot]))]
        if rules.operands(old, [str(size), str(exact)]):
            return value
    def complete_at(i):
        end = i + len(literal)
        # A substring of a signed number or a decimal cannot justify another value.
        left, right = topic[:i], topic[end:]
        return not (left and (left[-1].isdecimal() or left[-1] in "-−")
                    or len(left) >= 2 and left[-1]=="." and left[-2].isdecimal()
                    or right and right[0].isdecimal()
                    or len(right) >= 2 and right[0]=="." and right[1].isdecimal())
    require(any(complete_at(i) for i in range(len(topic)) if topic.startswith(literal,i)),
            "A required measurement lacks original evidence.")
    return value


OPTIONAL_FIELDS = {"annotate":"source ranges", "secant":"anchor samples tangent coefficients", "trajectories":"motion",
                   "flow":"paths", "circuit":"paths volts ohms", "workflow":"stages"}


def validate(contract, data):
    require(isinstance(contract, dict), "Expected one page specification.")
    op = contract.get("op")
    require(isinstance(op, str) and op in (*STUDY_OPS, "free"), "Unknown requested diagram.")
    fields(contract, "page op", ("action " + OPTIONAL_FIELDS.get(op, "")).strip())
    require(type(contract["page"]) is int and contract["page"] == data["index"]+1,
            "The reading describes another lesson page.")
    topic = data["topic"]
    inherited = {}
    if "action" in contract:
        prior = data.get("priorStudy")
        action = contract["action"]
        require(action in ("keep","update","switch") and prior and
                (action=="switch" or prior["op"]==op), "Invalid continuity instruction.")
        if op == "secant" and action in ("keep", "update"):
            inherited = previous_secant(data)
    if op == "trajectories" and (contract.get("action") != "keep" or "motion" in contract):
        motion = contract.get("motion")
        trajectories.operands(motion)
        _operand(motion["duration"], topic)
        for row in motion["tracks"]:
            require(guards.quoted(topic, row["name"]), "A trajectory name lacks source evidence.")
            _operand(row["initial"], topic)
            _operand(row["speed"], topic)
    if "coefficients" in contract:
        for coefficient in array(contract["coefficients"],3,3):
            number(coefficient)
    for key in ("anchor","volts"):
        if key in contract:
            contract[key] = _operand(contract[key], topic, previous=[inherited[key]] if key in inherited else None)
    for key in ("samples","ohms"):
        if key in contract:
            row = array(contract[key], 1, 4)
            values = [_operand(v, topic, previous=inherited.get(key), slot=i, size=len(row))
                      for i, v in enumerate(row)]
            if key == "samples":
                require(len(set(values)) == len(values), "Duplicate required sample.")
            else:
                require(all(v > 0 for v in values), "Expected positive resistances.")
            contract[key] = values
    if "tangent" in contract:
        flag(contract["tangent"])
    if "paths" in contract:
        require(type(contract["paths"]) is int and 1 <= contract["paths"] <= 3,
                "Invalid requested path count.")
    if "stages" in contract:
        for stage in array(contract["stages"],2,6):
            require(verbatim(stage,24) in topic, "Each declared stage needs its original wording.")
    source = contract.get("source")
    if "source" in contract:
        require(verbatim(source, 200) in topic, "The annotation source must be copied verbatim.")
    if "ranges" in contract:
        require(source, "Identify the source sentence before selecting ranges.")
        for item in array(contract["ranges"], 1, 10):
            fields(item, "text mode occurrence")
            require(item["mode"] in ("content","literal"), "Choose a content or literal bracket.")
            text = verbatim(item["text"], 200)
            start = _location(source, item)
            if item["mode"] == "content":
                core = _content(text)
                require(core, "A punctuation-only range needs a literal bracket.")
                start += text.index(core)
                item["text"] = core
                item["occurrence"] = sum(source.startswith(core,i) for i in range(start+1))
    return contract


def _same_numbers(required, supplied):
    def canonical(values):
        return [str(number(v)) for v in values]
    return isinstance(supplied, list) and rules.operands(canonical(required), canonical(supplied))


def _range_data(args):
    original = passage(dict(lines=args["lines"], spans=[], pointers=[]), check_marks=False)
    require(not original.insertions and not original.breaks, "Use an unmodified source for bracket ranges.")
    return original


def _align_ranges(args, contract):
    """Resolve only exterior separators at the same occurrence, never move a bracket to another word."""
    ranges = contract["ranges"]
    if not isinstance(args.get("spans"), list) or len(args["spans"]) != len(ranges) or "lines" not in args:
        return
    try:
        parsed = _range_data(args)
    except ValueError:
        return  # Normal component validation can still request unresolved parts.
    if parsed.source != contract["source"]:
        return
    positions = [0]
    for token in parsed.tokens:
        positions.append(positions[-1] + len(token))
    for span, target in zip(args["spans"], ranges):
        if not isinstance(span, dict) or "speaker" in span or "start" not in span:
            continue
        first, last = span["start"], span.get("end",span["start"])
        if first not in parsed.ids or last not in parsed.ids:
            continue
        left, right = positions[parsed.ids.index(first)], positions[parsed.ids.index(last)+1]
        start = _location(parsed.source, target)
        end = start + len(target["text"])
        current = parsed.source[left:right]
        if not (left <= start < end <= right and _content(current) == _content(target["text"])):
            continue
        if "exact" in span and (not isinstance(span["exact"],str)
                               or _content(span["exact"]) != _content(target["text"])):
            continue
        a = next(i for i,v in enumerate(positions[1:]) if v > start)
        b = next(i for i,v in enumerate(positions[1:]) if v >= end)
        span.update(start=parsed.ids[a], end=parsed.ids[b], exact=target["text"])
    local_defaults("annotate",args)


def align(change, contract, prior, trace):
    """Bind explicit numeric inputs before local narration and geometry are computed together."""
    args = change.get("args")
    if not isinstance(args,dict):
        return
    op = contract["op"]
    previous = prior["args"] if prior and prior["op"] == op and "reason" not in change else {}
    bound = []
    if prior and contract.get("action") in ("keep","update") and change["op"] == op:
        previous = prior["args"]
        if "reason" in change:
            # A change of inputs on the same diagram cannot bypass identity checks.
            change.pop("reason")
            bound.append("continuity")
    if op == "secant" and "samples" in contract and change["op"] == "approach" and "start" in args:
        fields(args, "coefficients anchor start", "names domain")
        change["op"] = "secant"
        args.pop("start")
        args["tangent"] = contract.get("tangent",True)
        bound.append("op")
    if op != change["op"]:
        return
    if op == "secant":
        for key in ("anchor","samples","tangent"):
            if key not in contract:
                continue
            old = args.get(key,previous.get(key))
            value = contract[key]
            if old is None:
                same = False
            elif key == "tangent":
                same = old is value
            elif key == "samples":
                same = _same_numbers(value,old)
            else:
                same = _same_numbers([value],[old])
            if not same:
                args[key] = deepcopy(value)
                bound.append(key)
    if op == "annotate" and "ranges" in contract and not previous:
        before = deepcopy(args)
        local_defaults(op,args)
        _align_ranges(args,contract)
        if before != args:
            bound.append("spans")
    if bound and trace is not None:
        trace["boundInputs"] = bound


def verify_motion(contract, args):
    require("motion" in contract and rules.operands(trajectories.operands(contract["motion"]),
                                                   trajectories.operands(args)),
            "The independent readings disagree on the time window, axes or moving objects.")


def verify(contract, state, reason, data):
    """Check the actual versioned state after all corrections, inheritance and expansions."""
    op = state["op"] if state else "sketch"
    expected = contract["op"]
    if expected == "free":
        expected = op
    if expected == "approach":
        expected = "secant"
    prior = data.get("priorStudy")
    previous = prior["op"] if prior else None
    continuing = (not data["index"] or previous == op or
                  not previous and (op == "sketch" or not data.get("pastSteps")))
    require(rules.page(str(contract["page"]),str(state["version"] if state else data["index"]+1),
                       expected,op,continuing and contract.get("action") != "switch",bool(reason)),
            "Wrong page, diagram or missing change reason.")
    args = state["args"] if state else {}
    if op == "trajectories" and contract.get("action") != "keep":
        verify_motion(contract, args)
    if contract.get("action") in ("keep","update"):
        require(not reason and previous == op, "An existing diagram cannot be reset during an update.")
        if contract["action"] == "keep":
            require(args == prior["args"], "The lesson changed a diagram that should be unchanged.")
        elif op == "flow" and len(args["routes"]) > len(prior["args"]["routes"]):
            require(all(path in args["routes"] for path in prior["args"]["routes"]),
                    "Retain existing paths when adding a branch.")
    for key in ("anchor","volts"):
        if key in contract:
            require(key in args and _same_numbers([contract[key]],[args[key]]), "A fixed input changed.")
    if "samples" in contract:
        require(_same_numbers(contract["samples"],args["samples"]), "Keep every requested sample in order.")
    if "coefficients" in contract:
        require(_same_numbers(contract["coefficients"],args["coefficients"]), "The polynomial changed.")
    if "tangent" in contract:
        require(args["tangent"] is contract["tangent"], "Tangent selection changed.")
    if "paths" in contract:
        require(rules.operands([str(contract["paths"])],[str(len(args["routes"]))]),
                "Wrong number of paths on this page.")
    if "stages" in contract:
        require(rules.operands([s.casefold() for s in contract["stages"]],
                               [args["labels"][k].casefold() for k in args["order"]]),
                "Keep the requested stage names in order.")
    if "ohms" in contract:
        from ..subjects.circuits import load_ids
        loads = load_ids(args)
        keys = [k for k in args["routes"][0] if k in loads]
        require(len(args["routes"]) == 1 and all(k in args.get("ohms",{}) for k in keys)
                and _same_numbers(contract["ohms"],[args["ohms"][k] for k in keys]),
                "Keep the requested series resistances in path order.")
    if "source" not in contract:
        return
    parsed = passage(args)
    require(parsed.source == contract["source"], "The lesson changed the original sentence.")
    if "ranges" in contract:
        require(not parsed.insertions and len(parsed.spans)==len(contract["ranges"]),
                "Use exactly the requested original brackets.")
        for (a,b,_),target in zip(parsed.spans, contract["ranges"]):
            selected = "".join(parsed.tokens[a:b+1])
            at = sum(len(token) for token in parsed.tokens[:a]) + len(selected)-len(selected.lstrip())
            require(rules.span(target["text"],selected.strip(),_content(selected),
                               str(_location(parsed.source,target)),str(at),target["mode"]=="literal"),
                    "A bracket changed its occurrence, wording or punctuation.")
