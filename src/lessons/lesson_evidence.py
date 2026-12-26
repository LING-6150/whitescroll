"""Compare two readings of the same original request before binding a hosted slide."""
from copy import deepcopy

from ..drawing.figures import array, fields, number, passage, require
from ..engine.completeness import Missing, local_defaults, preserved_branches
from ..lean import guards, lesson as rules
from ..subjects.science import MEASURED
from ..subjects import trajectories
from . import page_requirements


# The generator gets the operation and format, but must independently locate
# these inputs. An absent field is not an instruction to invent a value.
PRIVATE = {
    "trajectories": ("motion",),
    "secant": ("anchor", "samples", "coefficients", "tangent"),
    "annotate": ("ranges",),
    "circuit": ("volts", "ohms"),
    "flow": ("waypoints",),
}


def public(contract):
    private = PRIVATE.get(contract["op"], ())
    return {k:v for k,v in contract.items() if k not in private}


def routes_match(contract, args):
    """Each prescribed sequence must occur, in order, on a distinct physical path."""
    if "waypoints" not in contract:
        return True
    labels, routes = args.get("labels"), args.get("routes")
    if not (isinstance(labels,dict) and isinstance(routes,list)
            and len(routes) == len(contract["waypoints"])
            and all(isinstance(row,list) and 2 <= len(row) <= 12 and all(
                isinstance(k,str) and isinstance(labels.get(k),str) for k in row) for row in routes)):
        return False
    expected = [[name.casefold() for name in row] for row in contract["waypoints"]]
    actual = [[labels[k].casefold() for k in row] for row in routes]
    return preserved_branches(expected, actual)


def _marks(args, source):
    """Read the draft's own visible brackets without the reader's target locations."""
    args = deepcopy(args)
    local_defaults("annotate", args)
    parsed = passage(args)
    if parsed.insertions or parsed.breaks or parsed.source != source:
        return None
    ranges = []
    for a,b,_ in parsed.spans:
        visible = "".join(parsed.tokens[a:b+1])
        offset = sum(len(x) for x in parsed.tokens[:a]) + len(visible)-len(visible.lstrip())
        text = visible.strip()
        occurrence = sum(source.startswith(text,i) for i in range(offset+1))
        ranges.append(dict(text=text, occurrence=occurrence, mode="literal"))
    return ranges


def _facts(key, value):
    if key == "motion":
        return trajectories.operands(value)
    if key == "ranges":
        return [s for r in value for s in (r["text"],str(r["occurrence"]))]
    if key == "tangent":
        require(type(value) is bool, "Invalid tangent flag.")
        return [str(value)]
    values = value if key in ("samples","coefficients","ohms") else [value]
    return [str(number(n)) for n in array(values,1,4)]


def _draft_values(contract, change):
    op = contract["op"]
    if not isinstance(change,dict) or change.get("op") != op or not isinstance(change.get("args"),dict):
        return {}
    args = change["args"]
    if op == "trajectories" and "motion" in contract:
        return {"motion": args}
    values = {k:args[k] for k in PRIVATE.get(op,()) if k in contract and k in args
              and k not in ("ranges","ohms","waypoints")}
    if op == "annotate" and "ranges" in contract and "lines" in args and "spans" in args:
        marks = _marks(args, contract["source"])
        if marks:
            values["ranges"] = marks
    if op == "circuit" and "ohms" in contract and isinstance(args.get("ohms"),dict):
        routes = args.get("routes")
        if isinstance(routes,list) and len(routes)==1 and isinstance(routes[0],list):
            keys = [k for k in routes[0] if isinstance(k,str) and k in args["ohms"]]
            if keys and len(keys)==len(args["ohms"]):
                values["ohms"] = [args["ohms"][k] for k in keys]
    return values


DESCRIPTIONS = {
    "motion": trajectories.SPEC + " Return only {duration, units, tracks}.",
    "anchor": "The explicitly fixed x-coordinate for this page.",
    "samples": "The complete ordered array of moving x values for this page.",
    "coefficients": "The three quadratic coefficients in descending powers of x.",
    "tangent": "JSON boolean. Is a tangent requested on this page?",
    "volts": "The specified supply voltage.",
    "ohms": "Array of explicit resistances in physical series order.",
    "ranges": "Array of {mode,text,occurrence} in source order. Copy each exact target. "
              "Use literal for requested punctuation, content for a clause with outer marks excluded. "
              "Respect explicit exclusions and inclusions. Count matching occurrences from one.",
}


def _apply_samples(previous, edit, topic):
    """Only the previously numbered positions selected by the reader are writable."""
    replace = isinstance(edit, dict) and "replace" in edit
    fields(edit, "replace evidence" if replace else "positions evidence")
    require(guards.quoted(topic, edit["evidence"]), "Missing sample edit evidence.")
    if replace:
        return array(edit["replace"], 1, 4)
    positions = edit["positions"]
    require(isinstance(positions, dict) and guards.selection(list(previous), list(positions)),
            "Unknown sample position.")
    return [positions.get(key, value) for key, value in previous.items()]


def review_inputs(contract, keys, data, complete):
    """Ask about unresolved inputs without providing either candidate or the slide."""
    context = dict(topic=data["topic"], page=contract["page"], total=data["slide_count"])
    if data.get("focus"):
        context["heading"] = data["focus"]
    numbered = {}
    if contract["op"] == "secant" and contract.get("action") == "update":
        prior = page_requirements.previous_secant(data)
        context["previousSecant"] = prior
        if "samples" in keys and prior.get("samples"):
            numbered = {str(i): v for i, v in enumerate(prior.pop("samples"), 1)}
            prior["sampleByPosition"] = numbered
    gaps = Missing()
    for key in keys:
        spec = DESCRIPTIONS[key]
        if key == "samples" and numbered:
            spec = ('Return {"positions":{...},"evidence":"..."} for edits. Use only the changed '
                    'one-based position keys from sampleByPosition and their new x values. The first '
                    'moving sample is position "1", the second is "2". The anchor is never counted. '
                    'For explicit list replacement, addition or deletion use {"replace":[...],'
                    '"evidence":"..."}. Copy the exact instruction for the edit from topic into evidence.')
        gaps.add((key,), spec)
    reviewed = gaps.fill({}, dict(json_object=True), complete, context)
    if numbered:
        reviewed["samples"] = _apply_samples(numbered, reviewed["samples"], data["topic"])
    return reviewed


def resolve(contract, values, reviewed, data):
    """A third answer must agree with one of the two proposed readings for every disputed field."""
    require(reviewed.keys() == values.keys(), "Incomplete review of disputed inputs.")
    result = page_requirements.validate(dict(deepcopy(contract), **reviewed), data)
    for key, draft in values.items():
        vote = _facts(key,result[key])
        require(any(rules.operands(vote, _facts(key,candidate)) for candidate in (contract[key],draft)),
                "The requested inputs remain ambiguous after independent review.")
    return result


def reconcile(contract, change, data, complete, trace):
    if contract["op"] not in ("secant","annotate","circuit","trajectories"):
        return contract
    try:
        values = _draft_values(contract,change)
        conflicts = {k:v for k,v in values.items() if not rules.operands(_facts(k,contract[k]),_facts(k,v))}
    except (ValueError, TypeError, KeyError, IndexError):
        # An invalid draft is not evidence. Normal component validation and
        # the final comparison against the original reading remain mandatory.
        return contract
    if trace is not None and values:
        trace["comparedInputs"] = list(values)
    if not conflicts:
        return contract
    reviewed = review_inputs(contract, conflicts, data, complete)
    if trace is not None:
        trace["reviewedInputs"] = list(conflicts)
    return resolve(contract,conflicts,reviewed,data)


def measured_prior(data):
    return data.get("priorStudy",{}).get("op") in MEASURED


def continuation(contract, controls, data):
    """For an unchanged measurement, the checked study already supplies every mark and spoken value."""
    if not measured_prior(data) or contract.get("action") != "keep" or controls is None:
        return None
    prior = data["priorStudy"]
    fields(controls, "steps views language", "title")
    require(controls["language"] in ("en","zh"), "Invalid lesson language.")
    slide = dict(layout=data["layout"],steps=controls["steps"],views=controls["views"],
                 study=dict(base=prior["version"],op=prior["op"],args={},language=controls["language"]))
    if not data.get("focus") and "title" in controls:
        slide["title"] = controls["title"]
    return slide
