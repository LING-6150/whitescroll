"""Read only the page requirements and resolve conflicts without showing the candidates."""
from contextlib import closing
from copy import deepcopy
import json

from .. import lesson_diagnostics as diagnostics
from ..drawing.figures import array, require
from ..engine.completeness import Missing
from ..lean.runtime import extends_path
from ..planner import verbatim
from ..subjects.science import QUANTITIES
from . import lesson_evidence, page_requirements
from .lesson_prompts import page_reading
from .lesson_validation import SlideError


def _shared_name(name, peer, topic):
    """Verify two declared names against one exact contraction in either order."""
    if name == peer or peer not in topic:
        return False
    for n in range(1, min(len(name),len(peer))):
        candidates = []
        if name[-n:] == peer[-n:]:
            candidates.append(name[:-n] + peer)
        if name[:n] == peer[:n]:
            candidates.append(peer + name[n:])
        for phrase in candidates:
            if (phrase in topic and extends_path(list(name),list(phrase))
                    and extends_path(list(peer),list(phrase))):
                return True
    return False


def validate(draft, data):
    if not isinstance(draft, dict) or draft.get("op") != "flow" or "waypoints" not in draft:
        return page_requirements.validate(draft, data)
    draft = dict(draft)
    routes = array(draft.pop("waypoints"), 1, 3)
    contract = page_requirements.validate(draft, data)
    require(contract.setdefault("paths",len(routes)) == len(routes), "Give one device list per requested path.")
    for row in routes:
        for label in array(row, 2, 12):
            verbatim(label,12)
    topic = data["topic"]
    for row in routes:
        for label in row:
            if label in topic:
                continue
            # Only consider names already independently declared on different
            # branches. A shared endpoint cannot witness a missing device.
            require(any(_shared_name(label, peer, topic)
                        for other in routes if label not in other
                        for peer in other if peer not in row),
                    "A device name lacks original evidence.")
    contract["waypoints"] = routes
    return contract


def _reading_keys(draft, data):
    """Only the page contract belongs here. A slide proposal supplies worksheet inputs."""
    op = draft.get("op") if isinstance(draft, dict) else None
    if not isinstance(op, str) or (op != "secant" and op not in QUANTITIES):
        return None
    allowed = {"page", "op", *page_requirements.OPTIONAL_FIELDS.get(op, "").split()}
    if data.get("priorStudy"):
        allowed.add("action")
        if lesson_evidence.measured_prior(data) and draft.get("action") == "keep":
            allowed.add("presentation")
    return allowed


def _check_structure(draft, revised, allowed):
    """A format correction may neither replace nor remove a declared field."""
    if not isinstance(revised, dict) or revised.keys() - allowed:
        raise SlideError("Unexpected fields in the corrected page reading.")
    for key in draft.keys() & allowed:
        # JSON equality distinguishes an integer page from true and preserves nested types.
        if key not in revised or json.dumps(revised[key], sort_keys=True) != json.dumps(draft[key], sort_keys=True):
            raise SlideError("The page reading changed while correcting its structure.")
    return revised


def read_page(data, complete, trace, *, compare_routes=False):
    """Read the current page independently of the slide proposal."""
    diagnostics.stage("page requirements")

    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("Duplicate page requirement.")
        return result

    request = page_reading(data)
    if compare_routes:
        request["messages"][0]["content"] += (
            "\nDecide specifically whether these are actions in time (workflow) or devices joined by "
            "physical connections (flow). Give only the operation and fields for this page as above.")
    def read():
        text = ""
        with closing(complete(request)) as stream:
            for token, _ in stream:
                text += token or ""
                if len(text) > 4096:
                    raise SlideError("The page requirements are too large.")
        return json.loads(text, object_pairs_hook=unique)

    try:
        draft = read()
        allowed = _reading_keys(draft, data)
        if allowed and draft.keys() - allowed:
            # Correct the shape once, then run the full validator. Never pass unexpected
            # fields to the proposal or accept a change to the original typed reading.
            request["messages"][0]["content"] += (
                f'\nReturn a flat JSON object for {draft["op"]}. Use only these keys: '
                + ", ".join(sorted(allowed)) + ". Omit args, input labels and all other keys.")
            draft = _check_structure(draft, read(), allowed)
            if trace is not None:
                trace["readingRepairs"] = ["structure"]
        controls = None
        if isinstance(draft,dict) and lesson_evidence.measured_prior(data) and draft.get("action")=="keep":
            controls = draft.pop("presentation", None)
        if data.get("priorStudy") and isinstance(draft,dict) and "action" not in draft:
            # First reject any other invalid fields. Only the missing action is writable.
            validate(deepcopy(draft), data)
            gap = Missing()
            gap.add(("action",), 'Choose "keep" for the same inputs, "update" for changes to the '
                    'existing diagram, or "switch" for a replacement. A new operation requires "switch".')
            context = json.loads(request["messages"][-1]["content"])
            draft = gap.fill(draft, request, complete, dict(context, draft=draft))
            if trace is not None:
                trace.setdefault("readingRepairs",[]).append("action")
        if isinstance(draft,dict) and draft.get("op")=="flow" and "waypoints" in draft:
            try:
                validate(deepcopy(draft), data)
            except ValueError:
                # The path count and operation must already be valid. A shared
                # noun can describe two devices without literally naming both.
                base = {k:v for k,v in draft.items() if k != "waypoints"}
                validate(deepcopy(base),data)
                gap = Missing()
                gap.add(("waypoints",),"An array of complete paths of verbatim device names. "
                        "Every name must occur as a continuous substring of topic. If names are "
                        "implicit, abbreviated, or shared, return [] for unspecified literal lists.")
                context = json.loads(request["messages"][-1]["content"])
                draft = gap.fill(base,request,complete,dict(context,paths=base.get("paths")))
                if draft["waypoints"] == []:
                    draft.pop("waypoints")
                if trace is not None:
                    trace.setdefault("readingRepairs",[]).append("waypoints")
        contract = validate(draft, data)
        previous = page_requirements.previous_secant(data)
        if (contract["op"] == "secant" and contract.get("action") == "update"
                and 0 < len(contract.get("samples", [])) < len(previous.get("samples", []))):
            # Distinguish a partial edit from a genuine deletion. Give the
            # reader the public context, without either candidate diagram.
            original = lesson_evidence._facts("samples", contract["samples"])
            reviewed = lesson_evidence.review_inputs(contract, ["samples"], data, complete)
            contract = validate(dict(contract, **reviewed), data)
            require(extends_path(original, lesson_evidence._facts("samples", contract["samples"])),
                    "An independently reviewed sample changed or disappeared.")
            if trace is not None:
                trace.setdefault("readingRepairs", []).append("samples")
        presentation = lesson_evidence.continuation(contract, controls, data)
    except (json.JSONDecodeError, RecursionError):
        raise SlideError("Invalid JSON in the page requirements.") from None
    except ValueError as exc:
        raise SlideError(str(exc)) from None
    return contract, presentation


def compare_page(contract, change, data, complete, trace):
    pair = ("flow","workflow")
    if (not data.get("priorStudy") and contract["op"] in pair and isinstance(change,dict)
            and change.get("op") in pair and change["op"] != contract["op"]):
        decision, _ = read_page(data,complete,trace,compare_routes=True)
        if decision["op"] not in pair:
            raise SlideError("Unable to confirm the type of diagram for this page.")
        if trace is not None:
            trace["reviewedInputs"] = ["op"]
        if decision["op"] != contract["op"]:
            return decision
    return lesson_evidence.reconcile(contract,change,data,complete,trace)
