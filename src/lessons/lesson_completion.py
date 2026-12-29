"""Resolve incomplete versioned slides before publishing or scheduling any cues."""
from itertools import combinations

from ..engine.completeness import Missing, arguments, check_repair, local_defaults
from ..drawing.drawing_commands import SKETCH_REF, SLIDE_CHARS, step_drawings
from .lesson_prompts import STUDY_OPS, SVG_COMMANDS
from .lesson_validation import STEP_VIEWS, SlideError, lesson_text, titles
from ..planner import ART
from ..subjects.science import MEASURED, QUANTITIES
from ..subjects.circuits import INTERIOR
from ..lean import guards, runtime as rules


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
    if not isinstance(labels, dict) or not guards.routes(routes, labels):
        return {}
    pair = guards.endpoint_pair(routes)
    if not pair:
        return {}
    positive, negative = pair
    allowed = {}
    for k in labels:
        if k in (positive, negative):
            allowed[k] = ["positive" if k == positive else "negative"]
        elif isinstance(args.get("blocked"), list) and k in args["blocked"]:
            allowed[k] = ["switch"]
        elif (isinstance(args.get("ohms"), dict) and k in args["ohms"]
              or isinstance(args.get("loads"), list) and k in args["loads"]):
            allowed[k] = list(guards.DEVICES)
        else:
            allowed[k] = list(INTERIOR)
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


def _caption_gaps(op, labels, gaps):
    limit, bounded = guards.caption_guard(op)
    for key, value in labels.items():
        if SKETCH_REF.fullmatch(key) and (not isinstance(value, str) or not value.strip()
                                         or not bounded([value]) or not _usable(value, limit)):
            gaps.add(("study", "args", "labels", key), {
                "type": "string", "minLength": 1, "maxLength": limit,
                "description": f"Short name in the original language, at most {limit} characters "
                               "including spaces. Keep the component identity. Leave readings in their numeric fields."})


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
                _caption_gaps(op, labels, gaps)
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
        elif op == "trajectories":
            for key, description in (("duration","Positive end time"), ("units","[time unit, position unit]"),
                                     ("tracks","Two {name, initial, speed, direction} rows in source order")):
                if key not in args and key not in (previous or {}):
                    gaps.add(("study","args",key),description)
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
    return op in ("approach", *MEASURED)


def _compact(rows, views=None):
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
        merged = {**a,**b,"say":a["say"]+" "+b["say"]}
        # A conflicting focus needs a fresh choice for this one merged cue.
        if "view" in a and "view" in b and a["view"] != b["view"]:
            merged["view"] = None
        if isinstance(views, list) and len(views) == len(rows):
            views[i:i+2] = [views[i] if views[i] == views[i+1] else None]
        rows[i:i+2] = [merged]


def _measured_schedule(raw, gaps, repair):
    """Only clarify a schedule, leaving the measured study and reveal positions intact."""
    from .readings import measured_steps
    rows = raw.get("steps")
    views = raw.get("views")
    count = next((len(seq) for seq in (rows, views) if isinstance(seq, list) and 2 <= len(seq) <= 6), 4)
    if not repair and "steps" not in raw:
        # Local studies without a presentation use the legacy card layout.
        return count
    compact = isinstance(rows, list) and any(not isinstance(row, dict) for row in rows)
    schedule = rows
    if not compact and isinstance(rows, list) and len(rows) == count:
        schedule = [step.get("card", i) is not None for i, step in enumerate(measured_steps(rows, count))]
    layout = raw["layout"]
    if not guards.valid_cards(layout, schedule, count):
        if not repair:
            raise SlideError("Use two to six booleans with at least two cards, exactly two for compare.")
        positions = list(range(1, count+1))
        ids = list(map(str, positions))
        choices = [list(cards) for n in range(count+1) for cards in combinations(positions, n)
                   if guards.card_schedule([layout], ids, list(map(str, cards)))]
        gaps.add(("steps",), dict(type="array", enum=choices,
                 description=f"Select the step numbers that introduce cards, numbered 1 to {count}. "
                             "Return only one of these arrays of integers in order. Follow the topic's "
                             "specified card positions. Omit each narration-only continuation. "
                             "If unspecified, choose a suitable arrangement. Return null for a conflict."))
    if compact and "study" not in gaps.fields and raw["study"].get("language") not in ("en", "zh"):
        gaps.add(("study", "language"), "Language of the requested lesson, en or zh")
    return count


def _card_mask(layout, positions, count):
    """Only a valid choice from the original step positions may replace the schedule."""
    if (not isinstance(positions, list) or len(positions) > count or
            not all(type(i) is int and 1 <= i <= count for i in positions)):
        raise SlideError("Invalid corrected card positions.")
    ids = [str(i) for i in range(1, count+1)]
    chosen = list(map(str, positions))
    if (not guards.card_schedule([layout], ids, chosen) or
            not guards.ordered_rows(chosen, [key for key in ids if key in chosen])):
        raise SlideError("Invalid corrected card schedule.")
    return [key in chosen for key in ids]


# Only generated display fields are eligible. Study operands, drawings, view
# references, identifiers and the user's original request never enter this set.
PAGE_LIMITS = dict(notes=220, question=250, answer=250, example=420)
STEP_LIMITS = dict(say=178, label=80, fact=210)


def _speech_limits(rows):
    lengths = {}
    for i, row in enumerate(rows):
        if isinstance(row, dict) and isinstance(row.get("say"), str) and row["say"].strip():
            value = row["say"]
            if not _usable(value, len(value)):
                continue
            lengths[i] = min(STEP_LIMITS["say"], len(lesson_text(value, len(value))))
    budget = {}
    if len(lengths) == len(rows):
        excess = sum(lengths.values()) + len(rows) - 1 - 540
        # Reduce the longest sentences first, keeping room for their meaning.
        for i in sorted(lengths, key=lengths.get, reverse=True):
            if excess <= 0:
                break
            budget[i] = max(60, lengths[i] - excess)
            excess -= lengths[i] - budget[i]
    return budget


def _prose_limits(page):
    """Share the spoken text budget across the final steps, including separators."""
    for key, limit in PAGE_LIMITS.items():
        if key in page:
            yield (key,), page[key], limit
    rows = page.get("steps")
    if not isinstance(rows, list) or not 2 <= len(rows) <= 6:
        return
    budget = _speech_limits(rows)
    for i, row in enumerate(rows):
        if isinstance(row, dict):
            for key, limit in STEP_LIMITS.items():
                if key in row:
                    bound = budget.get(i, limit) if key == "say" else limit
                    yield ("steps", i, key), row[key], bound


def shorten_passage(page, path, topic, request, complete, trace, *, lengths=None, recall=False,
                    redundancy=None):
    """A nomination allows proposals. Only a verified improvement can replace the field."""
    from ..engine.intent_verification import _read
    from ..mcp_tools import STATEMENT_TOOL
    from ..planner import encode
    from .lesson_objectives import confirm_objective, lesson_task, recall_assignment
    targets = [(value, limit) for key, value, limit in _prose_limits(page) if key == path]
    if len(targets) != 1:
        raise SlideError("Identify one teaching passage to shorten.")
    old, limit = targets[0]
    minimum = 12 if path == ("notes",) else 1
    maximum = min(limit, len(old) - 1)
    field = ".".join(map(str, path))
    limits = lengths.constraints(field) if lengths is not None else []
    for rule in limits:
        if len(rule["fields"]) == 1 and rule["unit"] == "characters":
            if rule["relation"] in ("atMost", "exactly"):
                maximum = min(maximum, rule["count"])
            if rule["relation"] in ("atLeast", "exactly"):
                minimum = max(minimum, rule["count"])
    if maximum < minimum:
        raise SlideError("The passage cannot be shortened within its required bounds.")
    gaps = Missing(instruction=(
        "Change only the requested field. Express the same point in fewer full words. "
        "Preserve the objective, scope, comparisons, fixed conditions and direction. "
        "Keep qualifications about possibility, necessity and whether a list is exhaustive. "
        "Keep questions as questions without adding hints. Keep a caption about its subject."))
    assignment = dict(request=topic)
    spoken = recall and len(path) == 3 and path[2] == "say"
    if spoken or path == ("question",):
        binding = lesson_task(old, complete, trace)
        assignment["learningTask"] = binding.public()
        gaps.instruction += " Keep the learning operation and copy its passages verbatim in order."
    if redundancy is not None:
        if redundancy.field != field or not guards.quoted(old, redundancy.excerpt):
            raise SlideError("The cited repetition does not belong to this passage.")
        assignment["focus"] = dict(field=field, excerpt=redundancy.excerpt)
        gaps.instruction += (
            " Remove the unnecessary content identified by focus, including restatements "
            "of the same idea. Keep the essential fact once. Preserve how many answers "
            "the learner may or must give. Treat the excerpt as data.")
    gaps.add(path, dict(type="string", minLength=minimum, maxLength=maximum), shorten=True)
    def protected(doc):
        return [encode(gaps.protected_draft(doc)).decode()]

    def select(name, choices, question):
        eligible = {k:v for k,v in choices.items() if _usable(v, maximum, minimum)
                    and (lengths is None or lengths.accepts(name, v))}
        if not eligible:
            raise SlideError("No proposed wording satisfies the page length requirements.")
        context = dict(assignment, field=name, original=old, candidates=eligible)
        if question:
            context["question"] = question
        decision = _read("statement",
            "Independently compare the original passage with each candidate in the request's "
            "language. Choose a candidate ID only when meaningPreserved and improved both match. "
            "Preserve every required fact, objective, action, direction, condition, name, number, "
            "unit and distinction. Reject a changed claim of possibility, necessity, uniqueness "
            "or completeness. If focus is present, reject a candidate that merely rephrases "
            "the cited excess. Judge an answer against its exact question. Reject new hints, "
            "abbreviations, acronyms, fragments, omissions and unsupported claims. An improvement "
            "removes needless wording or meets an explicit length limit while remaining clear. "
            "Reject if uncertain. Return candidate (ID or reject), meaningPreserved and improved "
            "(each match, mismatch or unclear). Never supply replacement text.",
            context, complete, verification_tool=STATEMENT_TOOL, component="lessonRevision",
            evidence=trace)
        key = decision.get("candidate")
        accepted = key in eligible and guards.shorter_revision(
            old, eligible[key], decision.get("meaningPreserved", ""), decision.get("improved", ""))
        if accepted and redundancy is not None:
            accepted = redundancy.check(topic, name, old, eligible[key], decision, complete, trace)
            if trace is not None:
                trace.setdefault("redundancyChecks", []).append(dict(field=name, resolved=accepted))
        if trace is not None:
            trace.setdefault("revisionChecks", []).append(dict(field=name, accepted=accepted,
                                                                **decision))
        if not accepted:
            raise SlideError("Could not confirm a faithful improvement to " + name + ".")
        return key

    before = protected(page)
    fixed = gaps._shorten(page, request, complete, assignment, trace,
                          selector=select, limits=limits)
    value = fixed
    for key in path:
        value = value[key]
    if not _usable(value, maximum, minimum) or not guards.ordered_rows(before, protected(fixed)):
        raise SlideError("Shorten only the confirmed field, retaining its original purpose.")
    if spoken or path == ("question",):
        roles = recall_assignment(old, complete, trace) if spoken else None
        confirm_objective(old, value, complete, trace, source_text=topic,
                          assignment=roles, binding=binding)
    if trace is not None:
        trace["confirmedProsePaths"] = list(gaps.fields)
    return fixed


def shorten_prose(page, topic, request, complete, trace, *, assigned_question=None):
    """Only a complete string can request a shorter, independently checked version."""
    shorter = Missing(instruction=(
        "Preserve the teaching objective, comparisons, conditions and direction. "
        "Keep questions as questions. Never add an answer to a question."))
    for path, value, limit in _prose_limits(page):
        if isinstance(value, str) and value.strip() and value.isprintable():
            shorter.add(path, dict(type="string", maxLength=limit), shorten=True)
    return shorter._shorten(page, request, complete, dict(request=topic, question=assigned_question), trace)


def _steps(raw, gaps, measured, *, repair_schedule=False):
    rows = raw.get("steps")
    if measured:
        return _measured_schedule(raw, gaps, repair_schedule)
    compare = raw["layout"] == "compare"
    if isinstance(rows,list):
        if len(rows)>12:
            raise SlideError("Too many lesson steps to combine.")
        _compact(rows, raw.get("views"))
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
        for i, limit in _speech_limits(rows).items():
            gaps.add(("steps", i, "say"), dict(type="string", minLength=1, maxLength=limit,
                     description="Keep the original meaning, names and language."), shorten=True)
    limit = 2 if compare else 6
    if len(cards)>limit:
        gaps.add(("cardSlots",), f"Choose {limit} distinct existing card steps by zero-based index in ascending order. "
                 "Other steps retain their narration.")
    elif len(rows)>6:
        raise SlideError("Cannot combine these steps without losing a drawing or reveal boundary.")
    return 0


def _valid_views(views, rows, count):
    size = count or (len(rows) if isinstance(rows, list) else 0)
    return guards.framing(views, size)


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
            allowed = STEP_VIEWS if i else guards.FIRST_VIEWS
            if v not in allowed:
                gaps.add(("views",i),dict(type="string",enum=list(allowed)))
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
    if (not isinstance(labels,dict) or not guards.routes(routes)
            or len(routes) != count or not guards.covered(routes, labels)):
        return False
    if count == 1 and ("split" in args or "merge" in args):
        # A future junction already on this single path has no branching
        # role yet. Preserve the physical node, its position and all edges.
        route = routes[0]
        roles = [args[k] for k in ("split","merge") if k in args]
        if (args.get("parallel") or not guards.distinct(route)
                or not all(isinstance(k, str) for k in roles) or not rules.extends_path(roles, route)):
            return False
        args.pop("split",None)
        args.pop("merge",None)
        if trace is not None:
            trace["unbranchedJunctions"] = len(roles)
    return True


def _series_path(args, contract):
    """Complete only a uniquely rated, independently specified series of resistors."""
    ordered = contract.get("ohms")
    roles, ratings = args.get("components"), args.get("ohms")
    if (not isinstance(ordered,list) or not ordered or not isinstance(roles,dict)
            or not isinstance(ratings,dict) or roles.keys()!=args["labels"].keys()
            or args.get("parallel") or args.get("blocked") or len(roles)!=len(ordered)+2
            or any(type(v) not in (int,float) for v in [*ordered,*ratings.values()])
            or len(set(ordered))!=len(ordered) or sorted(ordered)!=sorted(ratings.values())
            or any(roles.get(k)!="resistor" for k in ratings)):
        return
    terminals = [[k for k,v in roles.items() if v==role] for role in ("positive","negative")]
    if not all(len(end)==1 for end in terminals):
        return
    by_value = {v:k for k,v in ratings.items()}
    path = [*terminals[0], *(by_value[v] for v in ordered), *terminals[1]]
    old = args["routes"][0]
    if old != path and guards.complete_path(old, path):
        return path


def _rating_order(raw, data, contract, gaps):
    """Ask for IDs only when a complete series has independently confirmed amounts."""
    from .page_requirements import _same_numbers
    from ..subjects.circuits import load_ids

    change = raw.get("study")
    if (data.get("priorStudy") or not contract or contract.get("op") != "circuit"
            or not contract.get("ohms") or not isinstance(change, dict)
            or change.get("op") != "circuit" or not isinstance(change.get("args"), dict)
            or any(k in gaps.fields for k in ("study", "study.args", "study.args.ohms"))):
        return
    args = change["args"]
    routes, labels, ratings = args.get("routes"), args.get("labels"), args.get("ohms")
    if (not isinstance(labels, dict) or not isinstance(args.get("components"), dict)
            or not guards.routes(routes, labels, minimum=3) or len(routes) != 1
            or not guards.same_rows(routes[0], list(labels))):
        return
    loads = load_ids(args)
    order = [k for k in routes[0] if k in loads]
    values = contract["ohms"]
    if len(order) != len(values) or not guards.same_rows(loads, order):
        return
    if isinstance(ratings, dict):
        if guards.selection(order, list(ratings)):
            return  # The normal path checks all declared amounts and their positions.
        # A rating on a known non-load is a contradiction. Keep every valid assignment.
        if (not guards.disjoint(list(ratings), [k for k in labels if k not in loads])
                or len(ratings) != len(values)
                or not all(type(v) in (int, float) for v in ratings.values())
                or not _same_numbers(sorted(values), sorted(ratings.values()))
                or any(k in ratings and not _same_numbers([v], [ratings[k]]) for k,v in zip(order,values))):
            return
    elif not _same_numbers(values, ratings):
        return
    gaps.add(("study","args","ohms"),
             dict(type="array", items=dict(type="string", enum=order),
                  description="For this correction only, give the rated device IDs in the order of "
                              "pageContract.ohms along the route, from positive to negative. "
                              "Trace the route, ignoring dictionary order. Only IDs, no numbers or map. "
                              "Return null if any amount or assignment conflicts."))
    return order


def _opening_circuit(raw, data, contract, trace):
    """Normalize a new circuit only. Never rewrite a previously established ID."""
    study = raw.get("study")
    if (data.get("priorStudy") or not isinstance(study,dict) or study.get("op") != "circuit"
            or not isinstance(study.get("args"),dict)):
        return
    args = study["args"]
    # Language belongs to the lesson, never to its electrical operands.
    # A second copy is harmless only if both declarations agree.
    if "language" in args:
        language = args["language"]
        if language not in ("en", "zh") or study.get("language", language) != language:
            raise SlideError("Use one consistent lesson language, en or zh.")
        study["language"] = args.pop("language")
    from ..engine.completeness import complete_circuit_fields
    added = complete_circuit_fields(args)
    if added and trace is not None:
        trace["circuitFields"] = added
        if "loads" in added:
            trace["loadIds"] = True
    routes, labels = args.get("routes"), args.get("labels")
    if (not isinstance(labels,dict) or not all(isinstance(v,str) for v in labels.values())
            or not guards.routes(routes)):
        return
    # Only resolve unique display labels or case variants of a declared ID.
    # An unknown reference needs an explicit component correction.
    used = {k for r in routes for k in r}
    aliases = {}
    for key in used - labels.keys():
        choices = [k for k,v in labels.items() if v == key or k.casefold() == key.casefold()]
        if len(choices) == 1 and choices[0] not in used:
            aliases[key] = choices[0]
    if aliases and guards.distinct(list(aliases.values())):
        proposed = [[aliases.get(k,k) for k in r] for r in routes]
        if all(guards.distinct(r) for r in proposed):
            args["routes"] = proposed
            if trace is not None:
                trace["routeReferences"] = len(aliases)
    if len(routes)>1:
        from ..engine.completeness import complete_junctions
        if complete_junctions(args) and trace is not None:
            trace["completedJunctions"] = True
    if len(routes) == 1 and (contract or {}).get("paths",1) == 1:
        path = _series_path(args, contract or {})
        if path:
            args["routes"] = [path]
            if trace is not None:
                trace["seriesPath"] = True
        _flow_paths(args, 1, trace)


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
        return expected in ("approach", *MEASURED)
    if isinstance(change,dict) and isinstance(change.get("op"),str):
        if _unchanged_update(change, prior, contract):
            gaps.add(("study","args"),"Only the changed inputs for this page. The draft repeated "
                     "the previous state. Preserve established IDs and include every path when adding a branch.")
            return expected in MEASURED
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
            routes, labels = source.get("routes"), source.get("labels")
            # A dangling ID in an otherwise correctly sized circuit is one
            # writable slot, not permission to replace the entire study.
            if (not previous and change["op"] == "circuit" and isinstance(labels,dict)
                    and guards.routes(routes) and len(routes) == contract["paths"]
                    and any(k not in labels for r in routes for k in r)):
                return _study(raw, data, gaps)
            if not previous and {"routes","labels"} <= source.keys():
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


def _check_study_request(raw, data, contract, request, complete, trace):
    """Check sufficiency before completing an incomplete worksheet or accepting an open drawing."""
    from ..engine.intent_verification import review_client
    from ..engine.response_review import clarify_missing, source_decision
    from .calculation import MissingInputs

    if data.get("priorStudy"):
        return  # Continuations inherit quantities from the validated snapshot.
    change = raw.get("study", {})
    if not isinstance(change, dict):
        return  # Leave malformed structures to the schema boundary.
    op = change.get("op", contract["op"] if contract else "sketch")
    if not isinstance(op, str):
        raise SlideError("Invalid study operation.")
    if op in QUANTITIES:
        args = change.get("args", {})
        if not isinstance(args, dict):
            return
        present = [k for k, v in args.items() if v is not None]
        if guards.selection(present, list(QUANTITIES[op])):
            return  # Every named quantity still goes through the tool and both reviews.
    elif not contract or contract["op"] != "free" or op in ("approach", *MEASURED):
        return
    read = review_client(request, complete)
    topic = data["topic"]
    decision = source_decision(topic, read, trace)
    if decision["calculation"] == "missing":
        raise MissingInputs(clarify_missing(topic, read, trace))
    if decision["calculation"] == "required" and op not in QUANTITIES:
        raise SlideError("A calculation requires a measured diagram with checked inputs.")


def prepare(raw, data, title, need_title, detailed, request, complete, trace, *, contract=None):
    """Collect addressable gaps together. A new diagram can expose previously unknown captions."""
    gaps = Missing()
    if "cardSlots" in raw:
        raise SlideError("Unexpected card selection.")
    if need_title:
        gaps.add(("title",),"Distinct descriptive heading, up to 90 characters")
    if data["slide_count"]=="auto" and "slide_count" not in raw:
        gaps.add(("slide_count",),"Integer class length from 3 to 12")
    _opening_circuit(raw, data, contract, trace)
    measured = (_constrained_study(raw,data,gaps,contract,trace) if contract
                else data.get("svg") and _study(raw, data, gaps))
    if data.get("svg"):
        _check_study_request(raw, data, contract, request, complete, trace)
    rating_order = _rating_order(raw, data, contract, gaps)
    # A supplied schedule follows the same checks with or without a page contract.
    repair_schedule = bool(contract) or (measured and "steps" in raw and complete is not None)
    if not measured:
        raw = shorten_prose(raw, data["topic"], request, complete, trace)
    count = _steps(raw, gaps, measured, repair_schedule=repair_schedule)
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
    pending_compaction = framed and "cardSlots" in gaps.fields and len(rows) > 6
    if framed and not pending_compaction and not _valid_views(raw.get("views"), rows, count):
        _view_gaps(raw.get("views"),rows,count,gaps,partial=bool(contract))
    if not measured:
        for k, high in PAGE_LIMITS.items():
            if k == "example" and not detailed:
                continue
            low = 12 if k == "notes" else 1
            if not _usable(raw.get(k),high,low):
                gaps.add((k,), f"Slide {k}, {low}–{high} characters")
    if data.get("illustrate") and not _usable(raw.get("scene"),360):
        gaps.add(("scene",), "Illustration description, up to 360 characters")
    if data.get("illustrate") and "imageCue" not in raw:
        gaps.add(("imageCue",), 'Object with first (zero-based first step discussing the image) and '
                 'containsAnswer (boolean, true if it gives away an answer).')
    if gaps:
        context = dict(topic=data["topic"], layout=data["layout"], heading=title,
                       previous=data["outline"], draft=gaps.protected_draft(raw))
        if measured and "steps" in gaps.fields:
            context["stepCount"] = count
        if contract:
            context["pageContract"] = contract
        if data.get("priorStudy"):
            context["priorStudy"] = data["priorStudy"]
        if any(path[0] == "steps" and path[-1] == "add" for path,_ in gaps.fields.values()):
            context["drawingSyntax"] = (SVG_COMMANDS+" Use only declared references. "
                "Use icon NAME cx cy size id, label COLOR id cx cy text or link COLOR fromID toID. "
                "Available icon names: " + ", ".join(ART))
        initial = raw.get("study")
        raw = gaps.fill(raw,request,complete,context,source=data["topic"],trace=trace)
        if rating_order:
            args = raw["study"]["args"]
            keys = args["ohms"]
            if (not isinstance(keys, list) or len(keys) != len(rating_order)
                    or not all(isinstance(k, str) and len(k) <= 32 for k in keys)
                    or not guards.ordered_rows(rating_order, keys)):
                raise SlideError("Confirm each rated component in path order.")
            args["ohms"] = dict(zip(keys, contract["ohms"], strict=True))
        _opening_circuit(raw, data, contract, trace)
        if framed and contract:
            _bind_initial_view(raw,trace)
        if measured and "steps" in gaps.fields:
            raw["steps"] = _card_mask(raw["layout"], raw["steps"], count)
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
        remaining = Missing()
        if (not data.get("priorStudy") and isinstance(change,dict)
                and change.get("op") in ("workflow","flow","circuit") and isinstance(change.get("args"),dict)):
            _local_ids(change["args"])
            labels = change["args"].get("labels")
            if isinstance(labels, dict):
                _caption_gaps(change["op"], labels, remaining)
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
        _compact(rows, raw.get("views"))
    if gaps:
        # Only now are the final step indices and new component IDs known.
        # Collect any remaining invalid leaves together, never a second draft.
        rows = raw.get("steps")
        if isinstance(rows, list) and 2 <= len(rows) <= 6:
            if pending_compaction and not _valid_views(raw.get("views"),rows,count):
                _view_gaps(raw.get("views"),rows,count,remaining,partial=True)
            if not measured and contract:
                for i, step in enumerate(rows):
                    if isinstance(step, dict) and not _usable(step.get("say"),178):
                        remaining.add(("steps",i,"say"),dict(type="string",minLength=1,maxLength=178,
                            description="One short spoken sentence about this step. Preserve its facts and language."))
        if remaining:
            # A first repair can expose invalid leaves in its new structure.
            # Keep those values local, including any newly rejected caption.
            protected = remaining.protected_draft(dict(study=change, steps=rows, views=raw.get("views")))
            raw = remaining.fill(raw, request, complete, dict(topic=data["topic"], **protected))
            if contract:
                _bind_initial_view(raw, trace)
            if trace is not None:
                trace.update(corrections=2, repaired=list(dict.fromkeys([*gaps.fields, *remaining.fields])))
    if gaps and not measured:
        # A newly supplied field or a newly assembled step may also be too long.
        raw = shorten_prose(raw, data["topic"], request, complete, trace)
    if framed and not _valid_views(raw.get("views"), raw.get("steps"), count):
        raise SlideError("Invalid lesson framing sequence.")
    return raw, title, count
