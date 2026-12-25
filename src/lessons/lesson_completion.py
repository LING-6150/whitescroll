"""Resolve incomplete versioned slides before publishing or scheduling any cues."""
from ..engine.completeness import Missing, arguments, check_repair, local_defaults
from ..drawing.drawing_commands import SKETCH_REF, SLIDE_CHARS, step_drawings
from .lesson_prompts import STUDY_OPS, SVG_COMMANDS
from .lesson_validation import STEP_VIEWS, SlideError, lesson_text, titles
from ..planner import ART
from ..subjects.science import QUANTITIES
from ..subjects.circuits import COMPONENTS


def _usable(value, limit, minimum=1):
    try:
        return len(lesson_text(value, limit)) >= minimum
    except ValueError:
        return False


def _local_ids(args):
    """Rename only invalid internal IDs of a new diagram. Never alter a label or a prior ID."""
    labels = args.get("labels")
    if not isinstance(labels,dict) or not all(isinstance(k,str) and k.strip() and len(k)<=32 for k in labels):
        return
    invalid = [k for k in labels if not SKETCH_REF.fullmatch(k)]
    if not invalid:
        return
    # Do not let a fresh ID accidentally resolve a dangling reference.
    routes = args.get("routes", [])
    refs = [args.get(k,[]) for k in ("loads","blocked","order")]
    ratings = args.get("ohms",{})
    roles = args.get("components",{})
    if not isinstance(routes,list) or not isinstance(ratings,dict) or not isinstance(roles,dict):
        return
    if not all(isinstance(row,list) and all(isinstance(k,str) and k in labels for k in row)
               for row in [*routes,*refs,list(ratings),list(roles),[args[k] for k in ("split","merge") if k in args]]):
        return
    spare = (f"n{i}" for i in range(2*len(labels)) if f"n{i}" not in labels)
    mapping = {k:next(spare) for k in invalid}
    def key(k):
        return mapping.get(k,k)
    for name in ("labels","ohms","components"):
        if name in args:
            args[name] = {key(k):v for k,v in args[name].items()}
    for name in ("split","merge"):
        if name in args:
            args[name] = key(args[name])
    for name in ("loads","blocked","order"):
        if name in args:
            args[name] = list(map(key,args[name]))
    if "routes" in args:
        args["routes"] = [list(map(key,row)) for row in routes]


def _role_options(args):
    """Limit a role correction to the IDs and constraints established by the circuit."""
    routes, labels = args.get("routes"), args.get("labels")
    if (not isinstance(labels, dict) or not isinstance(routes, list) or not routes
            or not all(isinstance(r, list) and len(r) >= 2
                       and all(isinstance(k, str) and k in labels for k in r) for r in routes)):
        return {}
    positive, negative = routes[0][0], routes[0][-1]
    if positive == negative or any(r[0] != positive or r[-1] != negative for r in routes):
        return {}
    allowed = {}
    for k in labels:
        if k in (positive, negative):
            allowed[k] = ["positive" if k == positive else "negative"]
        elif isinstance(args.get("blocked"), list) and k in args["blocked"]:
            allowed[k] = ["switch"]
        elif (isinstance(args.get("ohms"), dict) and k in args["ohms"]
              or isinstance(args.get("loads"), list) and k in args["loads"]):
            allowed[k] = ["lamp", "resistor"]
        else:
            allowed[k] = [v for v in COMPONENTS if v not in ("positive", "negative")]
    return allowed


def _circuit_roles(args, gaps):
    allowed = _role_options(args)
    if not allowed:
        return
    roles = args["components"]
    path = ("study", "args", "components")
    if not isinstance(roles, dict) or roles.keys() - allowed.keys():
        gaps.add(path, {"type":"object", "additionalProperties":False, "required":list(allowed),
                        "properties":{k:{"enum":choices} for k,choices in allowed.items()},
                        "description":"Use these IDs only. Preserve every valid role."})
    else:
        for k, choices in allowed.items():
            if choices in (["positive"], ["negative"]) and k not in roles:
                continue  # Supply terminals are determined by route order.
            if roles.get(k) not in choices:
                gaps.add((*path, k), {"type":"string", "enum":choices})


def _bind_base(change, prior):
    """A repair to arguments must still target the original public revision."""
    base = prior["version"] if prior else 0
    if type(change.get("base",base)) is not int or change.get("base",base) != base:
        raise SlideError("Stale lesson operation.")
    change.setdefault("base",base)


def _study(raw, data, gaps):
    prior = data.get("priorStudy")
    change = raw.get("study")
    if not isinstance(change,dict):
        steps = raw.get("steps")
        freehand = isinstance(steps,list) and any(isinstance(s,dict) and s.get("add") for s in steps)
        if prior or "study" in raw or not freehand:
            gaps.add(("study",), "Study {base,op,args} for this diagram. Use an operation from "
                     + ", ".join(STUDY_OPS) + ". Continue the previous study when present.")
        return False
    op = change.get("op")
    if not isinstance(op,str):
        gaps.add(("study","op"), "Study operation matching the supplied arguments from "+", ".join(STUDY_OPS))
        return False
    if op not in STUDY_OPS:
        raise SlideError("Unknown lesson operation.")
    _bind_base(change,prior)
    previous = prior["args"] if prior and prior["op"]==op and "reason" not in change else None
    args = change.get("args")
    # A field beside args has exactly one destination for these operations.
    # Never overwrite an existing declaration, even with a similar one.
    misplaced = {"annotate": ("lines","spans","pointers","requirements"),
                 "workflow": ("labels","order")}.get(op, ())
    for key in misplaced:
        if key in change:
            args = change.setdefault("args", {})
            if not isinstance(args,dict) or key in args:
                raise SlideError("Declare each study argument once inside args.")
            args[key] = change.pop(key)
    if change.keys() - {"op","args","base","reason","language"}:
        raise SlideError("Unexpected study fields. Put operation inputs inside args.")
    if not isinstance(args,dict):
        gaps.add(("study","args"), "Only the arguments for "+op+" based on the original inputs")
    else:
        local_defaults(op, args)
        if op in ("workflow","flow","circuit"):
            if previous is None:
                _local_ids(args)
            labels = args.get("labels")
            if previous and "labels" in args and (not isinstance(labels,dict)
                    or not previous["labels"].items() <= labels.items()):
                gaps.add(("study","args","labels"), "Complete labels object. Copy every existing ID and "
                         "label from priorStudy.args.labels unchanged. Keep any new IDs used in this study.")
            elif isinstance(labels,dict):
                limit = 24 if op == "workflow" else 12
                for k,label in labels.items():
                    if SKETCH_REF.fullmatch(k) and not _usable(label,limit):
                        gaps.add(("study","args","labels",k),f"Short name, up to {limit} characters including spaces")
        if op == "annotate" and previous and "lines" in previous:
            # Counts describe this revision. A new array supersedes the old
            # count unless the model explicitly declares the new count too.
            if "requirements" in previous and "requirements" not in args:
                args["requirements"] = {k:v for k,v in previous["requirements"].items() if k not in args}
            if isinstance(args.get("requirements"),dict):
                from copy import deepcopy
                for key in ("spans","pointers"):
                    if key in args["requirements"] and key not in args:
                        args[key] = deepcopy(previous[key])
            # The prior source is authoritative. A different sentence or a
            # reassignment of IDs still needs an explicit new study.
            from .study import _sentence_identity
            merged = {**previous, **args}
            if "lines" in args and args["lines"] != previous["lines"]:
                try:
                    equal = _sentence_identity(merged) == _sentence_identity(previous)
                except ValueError:
                    equal = False
                if not equal:
                    raise SlideError("Preserve the sentence and part IDs or explain the change.")
                args["lines"] = previous["lines"]
        if op == "approach":
            for key in ("coefficients","anchor","start"):
                if key not in args:
                    gaps.add(("study","args",key), "Three quadratic coefficients" if key=="coefficients"
                             else "Specified x-coordinate")
        elif op == "workflow":
            source = {**(previous or {}), **args}
            if not previous and not isinstance(source.get("labels"), dict):
                gaps.add(("study","args","labels"), "Stage IDs to short names, one per stage in order")
            if not isinstance(source.get("order"), list):
                gaps.add(("study","args","order"), "Each stage ID exactly once in the requested order")
        elif op != "sketch":
            inputs = args
            if op == "circuit" and "components" in args:
                # Check roles separately, including undeclared keys and invalid terminal types.
                _circuit_roles({**(previous or {}), **args}, gaps)
                inputs = {k:v for k,v in args.items() if k != "components"}
            arguments(gaps, op, inputs, ("study","args"), prior=previous, schematic=op=="annotate")
    return op in ("approach","secant","circuit",*QUANTITIES)


def _compact(rows):
    """Join adjacent speech when it keeps every card, drawing and reveal boundary."""
    while len(rows)>6:
        choices = []
        for i,(a,b) in enumerate(zip(rows,rows[1:])):
            if not all(isinstance(r,dict) and _usable(r.get("say"),178)
                       and "fold" not in r and not r.get("hold") and not r.get("add") for r in (a,b)):
                continue
            if all("label" in r or "fact" in r for r in (a,b)):
                continue
            size = len(a["say"])+len(b["say"])+1
            if size <= 178:
                choices.append((size,i))
        if not choices:
            break
        _,i = min(choices)
        a,b = rows[i:i+2]
        rows[i:i+2] = [{**a,**b,"say":a["say"]+" "+b["say"]}]


def _steps(raw, gaps, measured, *, repair_schedule=False):
    rows = raw.get("steps")
    if measured:
        # bind() owns every word, card and reading. Only use the model's
        # scheduling information, never provisional amounts or incomplete prose.
        if isinstance(rows, list) and any(not isinstance(row, dict) for row in rows):
            if (not 2 <= len(rows) <= 6 or not all(type(row) is bool for row in rows)
                    or sum(rows) < 2 or raw["layout"] == "compare" and sum(rows) != 2):
                if not repair_schedule:
                    raise SlideError("Use two to six booleans with at least two cards, exactly two for compare.")
                count = len(rows) if 2 <= len(rows) <= 6 else 4
                gaps.add(("steps",), f"Exactly {count} JSON booleans, one per step. "
                         "At least two true, exactly two true for compare. Preserve continuation positions.")
            else:
                count = len(rows)
            if "study" not in gaps.fields and raw["study"].get("language") not in ("en", "zh"):
                gaps.add(("study", "language"), "Language of the requested lesson, en or zh")
            return count
        count = len(rows) if isinstance(rows,list) and 2<=len(rows)<=6 else 4
        return count
    compare = raw["layout"] == "compare"
    if isinstance(rows,list):
        if len(rows)>12:
            raise SlideError("Too many lesson steps to combine.")
        _compact(rows)
    if not isinstance(rows,list) or not rows:
        gaps.add(("steps",), "2 to 6 ordered {say,label,fact,icon} steps. "+
                 ("Exactly two cards, all other steps say only." if compare else "At least two cards."))
        return 0
    if len(rows)==1:
        gaps.add(("steps",1),"One additional step with say, label, fact and icon")
    cards = [i for i,row in enumerate(rows) if isinstance(row,dict) and ("label" in row or "fact" in row)]
    for i,row in enumerate(rows):
        if not isinstance(row,dict):
            gaps.add(("steps",i),"One complete step with say, label, fact, icon")
            continue
        if not _usable(row.get("say"),178):
            gaps.add(("steps",i,"say"),"One spoken sentence, up to 178 characters")
        if i not in cards and len(cards)<2:
            cards.append(i)
        if i in cards:
            if not isinstance(row.get("icon"),str) or row["icon"] not in ART:
                row["icon"] = "-"
            for k,n in (("label",80),("fact",210)):
                if not _usable(row.get(k),n):
                    gaps.add(("steps",i,k),f"Card {k}, 1–{n} characters")
        elif row.get("icon") in (None, "-"):
            row.pop("icon", None)  # No icon on a narration-only continuation.
    if repair_schedule and all(isinstance(r,dict) and _usable(r.get("say"),178) for r in rows):
        lengths = [len(lesson_text(r["say"],178)) for r in rows]
        total = sum(lengths)+len(rows)-1
        if total < 40 and len(rows) >= 2 and raw["layout"] != "recall":
            i = lengths.index(min(lengths))
            gaps.add(("steps",i,"say"),f"Expand this explanation to {lengths[i]+50-total}–85 characters. "
                     "Use only this step's content. Keep the original language.")
        excess = total-540
        for i in sorted(range(len(rows)),key=lengths.__getitem__,reverse=True):
            if excess <= 0:
                break
            limit = max(60,lengths[i]-excess)
            gaps.add(("steps",i,"say"),f"Shorten this sentence to at most {limit} characters. "
                     "Keep its meaning, names and language.")
            excess -= lengths[i]-limit
    limit = 2 if compare else 6
    if len(cards)>limit:
        gaps.add(("cardSlots",), f"Choose {limit} distinct existing card steps by zero-based index in ascending order. "
                 "Other steps retain their narration.")
    elif len(rows)>6:
        raise SlideError("Cannot combine these steps without losing a drawing or reveal boundary.")
    return 0


def _valid_views(views, rows, count):
    size = count or (len(rows) if isinstance(rows, list) else 0)
    return (isinstance(views, list) and 2 <= len(views) == size <= 6 and views[0] != "keep"
            and all(view in STEP_VIEWS for view in views))


def _bind_initial_view(raw, trace):
    views = raw.get("views")
    # LessonView.initial_keep proves this equality only at page start.
    # Incoming history still has to supply a valid, explicit first view.
    if isinstance(views,list) and views[:1] == ["keep"]:
        views[0] = "figure"
        if trace is not None:
            trace["initialViewBound"] = True


def _view_gaps(views, rows, count, gaps, *, partial):
    size = count or (len(rows) if isinstance(rows,list) else 0)
    if partial and isinstance(views,list) and 2 <= size == len(views) <= 6:
        for i,v in enumerate(views):
            if v not in STEP_VIEWS:
                gaps.add(("views",i),dict(type="string",enum=list(STEP_VIEWS if i else ("figure","change"))))
        return
    length = f"exactly {size} entries" if 2 <= size <= 6 else "one entry per final step"
    gaps.add(("views",), f"JSON string array with {length}, including continuations. "
             'First entry "figure" or "change". Later entries "figure", "change" or "keep".')


def _sketch_gaps(raw, gaps):
    rows = raw.get("steps")
    study = raw.get("study", {})
    if (not isinstance(study, dict) or study.get("op", "sketch") != "sketch"
            or not isinstance(rows, list) or not rows or not all(isinstance(r,dict) for r in rows)):
        return
    rejected = {}
    groups = list(step_drawings([r.get("add") for r in rows], references=True, rejected=rejected))
    if not rejected and not any(groups) and study.get("op") == "sketch":
        rejected[0] = "Missing illustration"
    for i, reason in rejected.items():
        gaps.add(("steps",i,"add"), f"{reason}. Supply a nonempty corrected command string for this step only. "
                 "Preserve the subject and existing IDs. Use 1–4 commands separated by |, at most 158 characters. "
                 "Stay within 12 commands and 480 characters across all steps. Follow context.drawingSyntax.")


def _flow_paths(args, count, trace):
    """Check the page's complete labeled paths before accepting a proposed revision."""
    labels, routes = args.get("labels"), args.get("routes")
    if not isinstance(routes,list) or not isinstance(labels,dict):
        return False
    if len(routes) != count or not all(isinstance(r,list) and len(r)>=2
            and all(isinstance(k,str) and k in labels for k in r) for r in routes):
        return False
    if set(k for r in routes for k in r) != labels.keys():
        return False
    if count == 1 and ("split" in args or "merge" in args):
        # A future junction already on this single path has no branching
        # role yet. Preserve the physical node, its position and all edges.
        route = routes[0]
        roles = [args[k] for k in ("split","merge") if k in args]
        if (args.get("parallel") or len(set(route)) != len(route)
                or not all(k in route for k in roles)
                or len(roles)==2 and route.index(roles[0]) >= route.index(roles[1])):
            return False
        args.pop("split",None)
        args.pop("merge",None)
        if trace is not None:
            trace["unbranchedJunctions"] = len(roles)
    return True


def _unchanged_update(change, prior, contract):
    if not (prior and contract and contract.get("action") == "update"
            and isinstance(change,dict) and change.get("op") == prior["op"]
            and isinstance(change.get("args"),dict)):
        return False
    return {**prior["args"], **change["args"]} == prior["args"]


def _constrained_study(raw, data, gaps, contract, trace):
    from .page_requirements import align, _content
    change = raw.get("study")
    prior = data.get("priorStudy")
    expected = contract["op"]
    if isinstance(change,dict) and isinstance(change.get("op"),str):
        _bind_base(change,prior)
        if expected == change["op"] == "annotate" and contract.get("ranges") and not prior:
            args = change.get("args")
            if isinstance(args,dict):
                lines = args.get("lines")
                if isinstance(lines,list) and len(lines)==1 and isinstance(lines[0],dict):
                    original, draft = contract["source"], lines[0].get("source")
                    if (isinstance(draft,str) and draft != original and _content(original)
                            and _content(original)==_content(draft)):
                        # The independently copied sentence determines its outer
                        # marks. Parts must still reconstruct it exactly.
                        lines[0]["source"] = original
                        if trace is not None:
                            trace["sourceBound"] = True
                spans = args.get("spans")
                count = len(contract["ranges"])
                # A repeated declaration of the same single bracket is redundant.
                # Never renumber distinct brackets or reinterpret a fold index.
                if (count == 1 and isinstance(spans,list) and 1 < len(spans) <= 10
                        and isinstance(spans[0],dict) and all(s == spans[0] for s in spans)):
                    args["spans"] = spans[:1]
                    if trace is not None:
                        trace["duplicateSpans"] = len(spans)-1
                limits = args.get("requirements")
                if isinstance(limits,dict) and type(limits.get("spans")) is int and 0 <= limits["spans"] <= 10:
                    limits["spans"] = count
                if isinstance(args.get("spans"),list) and len(args["spans"]) != count:
                    gaps.add(("study","args","spans"),f"Exactly {count} spans, one per pageContract range "
                             "in order. Include start and end using existing part IDs, exact and a short label.")
                    return False
        align(change, contract, prior, trace)
    if expected != "free" and (not isinstance(change,dict) or change.get("op") != expected):
        gaps.add(("study",), f"Only the required {expected} study with base, op, args. "
                 "Follow pageContract. Supply language for measurements and reason for a new diagram.")
        return expected in ("approach","secant","circuit",*QUANTITIES)
    if isinstance(change,dict) and isinstance(change.get("op"),str):
        if _unchanged_update(change, prior, contract):
            gaps.add(("study","args"),"Only the changed inputs for this page. The draft repeated "
                     "the previous state. Preserve established IDs and include every path when adding a branch.")
            return expected in ("secant","circuit",*QUANTITIES)
        switching = (contract.get("action") == "switch" or prior and prior["op"] != change["op"]
                     or not prior and data.get("pastSteps") and change["op"] != "sketch")
        if ("reason" in change or data["index"] and switching) and not _usable(change.get("reason"),110):
            gaps.add(("study","reason"),"One short reason for this change of representation, at most 90 characters.")
        if expected == "workflow" and "stages" in contract and isinstance(change.get("args"),dict):
            args = change["args"]
            labels, order = args.get("labels"),args.get("order")
            if (isinstance(labels,dict) and isinstance(order,list)
                    and all(isinstance(k,str) and isinstance(labels.get(k),str) for k in order)
                    and [labels[k].casefold() for k in order] != [s.casefold() for s in contract["stages"]]):
                gaps.add(("study","args"),"Use labels and order for exactly pageContract.stages. "
                         "Preserve the listed names, order and any established IDs.")
                return False
        if change["op"] in ("flow","circuit") and "paths" in contract and isinstance(change.get("args"),dict):
            previous = prior["args"] if prior and prior["op"] == change["op"] and "reason" not in change else {}
            source = {**previous, **change["args"]}
            if change["op"] == "flow" and not previous and {"routes","labels"} <= source.keys():
                repair = not _flow_paths(change["args"],contract["paths"],trace)
            else:
                repair = (isinstance(source.get("routes"),list) and len(source["routes"]) != contract["paths"]
                          or contract["paths"] == 1 and ("split" in source or "merge" in source))
            if not repair and "waypoints" in contract:
                from .lesson_evidence import routes_match
                repair = not routes_match(contract,source)
            if repair:
                gaps.add(("study","args"),"Correct the path configuration for pageContract.paths. "
                         "Preserve the exact ordered device names in pageContract.waypoints when present. "
                         "Keep all previously established IDs, labels and readings. Include complete paths. "
                         "Use exactly the IDs on those paths as labels. Include blocked, even when empty. "
                         "Omit split and merge fields on a single route but retain the junction nodes. "
                         "Do not introduce future branches or their labels.")
                return change["op"] == "circuit"
    return _study(raw, data, gaps)


def prepare(raw, data, title, need_title, detailed, request, complete, trace, *, contract=None):
    """Collect all addressable gaps before spending the one permitted follow-up."""
    gaps = Missing()
    if "cardSlots" in raw:
        raise SlideError("Unexpected card selection.")
    if need_title:
        gaps.add(("title",),"Distinct descriptive heading, up to 90 characters")
    if data["slide_count"]=="auto" and "slide_count" not in raw:
        gaps.add(("slide_count",),"Integer class length from 3 to 12")
    measured = (_constrained_study(raw,data,gaps,contract,trace) if contract
                else data.get("svg") and _study(raw, data, gaps))
    count = _steps(raw,gaps,measured,repair_schedule=bool(contract))
    if data.get("svg") and not measured and "study" not in gaps.fields:
        _sketch_gaps(raw, gaps)
    rows = raw.get("steps")
    if data.get("svg") and isinstance(rows, list) and any(isinstance(r,dict) and "view" in r for r in rows):
        inline = [r.pop("view", None) if isinstance(r,dict) else None for r in rows]
        # Equal declarations have a single interpretation. Conflicting ones
        # need a correction to just the framing sequence, never the study.
        if "views" in raw and raw["views"] != inline:
            raw["views"] = {"inline": inline, "separate": raw["views"]}
        else:
            raw["views"] = inline
    framed = data.get("svg") and ("views" in raw or request.get("json_object"))
    if framed and contract:
        _bind_initial_view(raw,trace)
    if framed and not _valid_views(raw.get("views"), rows, count):
        _view_gaps(raw.get("views"),rows,count,gaps,partial=bool(contract))
    if not measured:
        fields = dict(notes=(12,220),question=(1,250),answer=(1,250))
        if detailed:
            fields["example"] = (1,420)
        for k,(low,high) in fields.items():
            if not _usable(raw.get(k),high,low):
                gaps.add((k,), f"Slide {k}, {low}–{high} characters")
    if data.get("illustrate") and not _usable(raw.get("scene"),360):
        gaps.add(("scene",), "Illustration description, up to 360 characters")
    if data.get("illustrate") and "imageCue" not in raw:
        gaps.add(("imageCue",), 'Object with first (zero-based first step discussing the image) and '
                 'containsAnswer (boolean, true if it gives away an answer).')
    if gaps:
        context = dict(topic=data["topic"], layout=data["layout"], heading=title,
                       previous=data["outline"], draft=raw)
        if contract:
            context["pageContract"] = contract
        if data.get("priorStudy"):
            context["priorStudy"] = data["priorStudy"]
        if any(path[0] == "steps" and path[-1] == "add" for path,_ in gaps.fields.values()):
            context["drawingSyntax"] = (SVG_COMMANDS+" Use only declared references. "
                "Use icon NAME cx cy size id, label COLOR id cx cy text or link COLOR fromID toID. "
                "Available icon names: " + ", ".join(ART))
        initial = raw.get("study")
        raw = gaps.fill(raw,request,complete,context)
        if framed and contract:
            _bind_initial_view(raw,trace)
        if measured and "steps" in gaps.fields:
            schedule = raw["steps"]
            if (not isinstance(schedule,list) or len(schedule)!=count or
                    not all(type(x) is bool for x in schedule) or sum(schedule)<2
                    or raw["layout"] == "compare" and sum(schedule)!=2):
                raise SlideError("Invalid corrected card schedule.")
        for path, _ in gaps.fields.values():
            if path[0] == "steps" and path[-1] == "add" and not _usable(raw["steps"][path[1]]["add"],SLIDE_CHARS):
                raise SlideError("A corrected drawing step must include its commands.")
        change = raw.get("study")
        if contract and isinstance(change,dict):
            _bind_base(change,data.get("priorStudy"))
        if _unchanged_update(change, data.get("priorStudy"), contract):
            raise SlideError("A requested diagram update repeated the previous inputs.")
        if isinstance(initial, dict) and isinstance(change, dict):
            changed = {key.removeprefix("study.") for key in gaps.fields if key.startswith("study.args.")}
            check_repair(initial.get("op"), initial.get("args"), change.get("args"), changed)
            if initial.get("op") == "circuit" and "args.components" in changed:
                prior = data.get("priorStudy", {})
                old = prior["args"] if prior.get("op") == "circuit" and "reason" not in initial else {}
                allowed = _role_options({**old, **initial["args"]})
                before = initial["args"]["components"]
                roles = change["args"]["components"]
                if not isinstance(roles,dict) or isinstance(before,dict) and any(
                        before.get(k) in options and roles.get(k) != before[k] for k,options in allowed.items()):
                    raise SlideError("Keep valid circuit component types unchanged.")
        if (not data.get("priorStudy") and isinstance(change,dict)
                and change.get("op") in ("workflow","flow","circuit") and isinstance(change.get("args"),dict)):
            _local_ids(change["args"])
        if trace is not None:
            trace.update(corrections=1, repaired=list(gaps.fields))
    if need_title:
        title = titles([*data["outline"],raw.pop("title")],len(data["outline"])+1)[-1]
    if "cardSlots" in gaps.fields:
        slots = raw.pop("cardSlots")
        rows = raw["steps"]
        limit = 2 if raw["layout"]=="compare" else 6
        if (not isinstance(slots,list) or len(slots)!=limit
                or not all(type(i) is int and 0<=i<len(rows) for i in slots) or slots!=sorted(set(slots))
                or not all(isinstance(rows[i],dict) and "label" in rows[i] and "fact" in rows[i] for i in slots)):
            raise SlideError("Choose distinct existing cards in order.")
        for i,row in enumerate(rows):
            if i not in slots and isinstance(row,dict):
                for k in ("label","fact","icon"):
                    row.pop(k,None)
        _compact(rows)
    if framed and not _valid_views(raw.get("views"), raw.get("steps"), count):
        raise SlideError("Invalid lesson framing sequence.")
    return raw, title, count
