"""Source-bound verification of exact probabilities for uniform finite draws."""
from ..drawing.graphics import GraphError
from ..lean import guards, runtime as rules
from ..subjects.calculations import LIMIT, MAX_STEPS
from ..subjects.sampling import MAX_DRAWS, MAX_GROUPS, _ERROR, event_fields, operands
from .completeness import Missing
from .confirmation import agree, same_facts


def _inventory(data, source, count):
    from .worksheet_units import source_amount
    if (not isinstance(data, dict) or data.keys() != {"groups", "replacement", "events", "evidence"}
            or type(data["replacement"]) is not bool or not guards.quoted(source, data["evidence"])):
        raise GraphError(_ERROR)
    groups, events = data["groups"], data["events"]
    if (not isinstance(groups, list) or not 2 <= len(groups) <= MAX_GROUPS
            or not isinstance(events, list) or len(events) != count):
        raise GraphError(_ERROR)
    end = 0
    for group in groups:
        if not isinstance(group, dict) or group.keys() != {"size", "quote"}:
            raise GraphError(_ERROR)
        n, text = group["size"], group["quote"]
        if (type(n) is not int or not 1 <= n <= LIMIT // MAX_GROUPS
                or not isinstance(text, str) or not text.startswith(str(n)) or source.find(text) < end):
            raise GraphError(_ERROR)
        suffix = text[len(str(n)):].lstrip()
        if (not suffix or suffix[0].isnumeric() or not any(c.isalpha() for c in suffix)
                or any(c.isdecimal() for c in suffix)
                or not source_amount(source, dict(unit="ratio", quote=text), n, verified_suffix=suffix)):
            raise GraphError(_ERROR)
        end = source.index(text) + len(text)
    facts = [event_fields(event,len(groups)) for event in events]
    return dict(groups=groups, replacement=data["replacement"], events=facts)


def _readings(source, count, request, complete, trace=None):
    """Both readers see just the task. Indices name groups in source occurrence order."""
    def obj(**fields):
        return dict(type="object", properties=fields, required=list(fields), additionalProperties=False)

    group = obj(size=dict(type="integer", minimum=1), quote=dict(type="string", maxLength=80))
    event = obj(order=dict(type="string", enum=["fixed", "any"]), complement=dict(type="boolean"),
                sequence=dict(type="array", minItems=1, maxItems=MAX_DRAWS,
                              items=dict(type="integer", minimum=1, maximum=MAX_GROUPS)))
    schema = obj(groups=dict(type="array", minItems=2, maxItems=MAX_GROUPS, items=group),
                 events=dict(type="array", minItems=1, maxItems=MAX_STEPS, items=event),
                 replacement=dict(type="boolean"), evidence=dict(type="string"))
    gaps = Missing(instruction=(
        "Read only the request. Return [] unless EVERY requested answer is a probability of "
        "an exact group sequence, a composition, or the complement of one such event, "
        "in uniform random draws from one finite population partitioned into explicit disjoint "
        "groups. Exclude conditional questions and events requiring multiple patterns. "
        'For a supported task use {"value1":[{...}]}. Always include the square brackets. '
        "Use an empty array if the request is outside this domain. "
        "List all groups in occurrence order, never a derived total. For quote copy the exact "
        "digit count through its group noun, including spaces and modifiers. Groups are numbered "
        "from 1. Replacement is true only when each item goes back before the next draw. "
        "Copy the original sampling clause as evidence. For each requested probability in "
        "question order give one sequence of GROUP NUMBERS, one number for every draw. "
        "Repeat group numbers for repetition. Use order fixed for a specified order, any for "
        "any ordering of the given composition. Set complement false for the event itself. "
        "Use complement true only when exactly the listed pattern is EXCLUDED, for example "
        "the complement of drawing only from one group. Prefer a direct event when possible. "
        "Never calculate an answer. Return null if unclear."))
    gaps.add(("sampling",), dict(type="array", maxItems=1, items=schema))

    def reading():
        rows = gaps.fill({}, request, complete, dict(request=source))["sampling"]
        if not isinstance(rows, list) or len(rows) != 1:
            raise GraphError(_ERROR)
        return _inventory(rows[0], source, count)

    first = reading()
    if first is None:
        return None
    gaps.instruction += " Check every group, ordering restriction and replacement condition again."
    witness = reading()
    if not same_facts([first], [witness]):
        raise GraphError(_ERROR)
    return first, witness


def confirm_sum_draw(args, source, request, complete, evidence, *, language=None):
    """Confirm every interval and the sum event without exposing a proposed solution."""
    from ..subjects.sampling import sum_schema
    gap = Missing(instruction=(
        "Read the original request independently. Require independent uniform draws "
        "from consecutive nonnegative integer intervals, with a single probability "
        "question about the sum. Reject uneven weights, dependent or conditional draws, "
        "missing ranges or other tasks. Copy one inclusive {first,last} per draw in "
        "source order, repeating an identical interval for each repetition. Keep the "
        "original target. Use equal, below or above for equality or strict comparisons, "
        "atLeast or atMost for inclusive bounds. Use the requested worksheet language "
        "or that of the question. Copy a continuous excerpt of the request as evidence. "
        "Never give a count or solution. Return null if unclear."))
    gap.add(("population",), sum_schema())
    gap.add(("evidence",), dict(type="string", minLength=1))

    def read():
        row = gap.fill({}, request, complete, dict(request=source))
        if not guards.quoted(source, row["evidence"]):
            raise GraphError("The sum event needs an exact source excerpt.")
        return row["population"]

    first, second = read(), read()
    if not agree([source], [source], [first], [second], [args]):
        raise GraphError("The independent draw intervals or sum comparison disagree.")
    if language and language != args["language"]:
        raise GraphError("The worksheet language differs from the requested language.")
    evidence["sumDraw"] = dict(readings=2)
    return args


def confirm_integer_draw(args, source, request, complete, evidence, *, allow_change, language=None):
    """Keep every operand fixed. Only the connective and display language are repairable."""
    from ..subjects.sampling import integer_inputs, integer_schema
    gap = Missing(instruction=(
        "Read the original task independently. Return null unless it describes one uniform "
        "draw from an inclusive interval of consecutive unpadded nonnegative integer labels "
        "with a single event. Reject missing bounds, conditional probabilities, mixed logical "
        "operators or required visuals. Copy the bounds and all conditions in mention order. "
        "Use kind remainder with divisor and remainder (zero for multiples), kind ending "
        "with digits as a string preserving leading zeros, or kind range with inclusive first "
        "and last. Use match any for inclusive OR or a single test, all for every condition, "
        "exactlyOne for one and only one, none for zero. Use the requested teaching language "
        "or the language of the question. Never supply counts, derived groups or answers."))
    gap.add(("draw",), integer_schema())

    def reading():
        row = gap.fill({}, request, complete, dict(request=source))["draw"]
        rules.validate_draw(*integer_inputs(row))
        return row

    def protected(row):
        return [dict(source=source, first=row["first"], last=row["last"], conditions=row["conditions"])]

    rules.validate_draw(*integer_inputs(args))
    first, second = reading(), reading()
    if not same_facts(protected(args), protected(first)):
        raise GraphError("The numbered population or a condition differs from the request.")
    if language and not guards.ordered_rows([language], [first["language"]]):
        raise GraphError("The worksheet language differs from the requested language.")
    changed = not same_facts([args], [first])
    if changed and not allow_change:
        raise GraphError(_ERROR)
    updated = dict(args, match=first["match"], language=first["language"]) if changed else args
    if not agree(protected(args), protected(updated), [first], [second], [updated]):
        raise GraphError("Independent readings disagree about the integer draw.")
    evidence["integerDraw"] = dict(readings=2, corrected=changed, match=updated["match"])
    return updated


def confirm_weighted(op, args, source, request, complete, evidence, *, allow_change, language=None):
    """Protect weights and event membership when restoring source predicates."""
    from ..subjects import sampling
    integer = op == "weighted_integer"
    if integer:
        if language and not guards.ordered_rows([language], [args["language"]]):
            raise GraphError("The weighted worksheet must use the teaching language.")
        schema = sampling.integer_schema(weighted=True)
        domain = (
            "One nonuniform draw from a consecutive integer interval. Use 1–4 conditions in "
            "mention order for the requested event only. Multiples use remainder zero. "
            "Use match all when each must hold, any for inclusive OR or one condition, "
            "exactlyOne for exclusive OR and none for no matches. Keep the weight rule in "
            "weighting only. Use matched for the relative weight of each label satisfying "
            "weighting.condition and otherwise for each other label. Preserve a comparison "
            "to one as stated. Use the requested teaching language or the question language.")
    else:
        schema = sampling.finite_schema(weighted=True, names=False)
        domain = (
            "Finite draws with explicit per-item relative weights. Give the sizes and weights "
            "of ALL groups in source order. One group for each supplied category, with "
            "its original count. Never split a group into separate entries per item. Only "
            "individually named outcomes without a count have size 1. Use one event per "
            "requested probability, never separate events for its possible paths. No "
            "conversion from group totals to per-item weights. Number groups from 1. "
            "Keep all events in question order. Give each sequence as group IDs, one per draw. "
            "Use fixed for specified order or a repeated group, any for all distinct orders, "
            "oneOf for alternative groups on a single draw. Use complement only for the "
            "exclusion of the entire event. Replacement means returning the item before "
            "the next draw. For one draw alone with no stated replacement use false.")
    gap = Missing(instruction=(
        "Read the original request independently. Never calculate an answer. " + domain +
        " Copy the given weights exactly, with no normalization. Return null for uniform "
        "sampling, unclear or missing weights, unsupported additional tasks, or conditional "
        "questions. Use one verbatim excerpt containing the weight relationship as evidence."))
    gap.add(("population",), schema)
    gap.add(("evidence",), dict(type="string", minLength=1))

    def facts(data, *, proposed=False):
        if integer:
            sampling.solve(dict(op=op, title="Check", args=data))
            weighting = data["weighting"]
            a, b = sampling._weights([weighting["matched"], weighting["otherwise"]])
            return dict(data, weighting=dict(weighting, matched=str(a), otherwise=str(b)))
        if not proposed:
            from ..mcp.readings import _conforms
            if not _conforms(data, schema):
                raise GraphError("Supply exactly the original weighted groups and events.")
            data = dict(data, events=[dict(row, name=str(i)) for i,row in enumerate(data["events"])])
        sizes, weights, replacement, _, events = sampling.weighted_fields(data)
        return dict(sizes=sizes, weights=list(map(str,weights)), replacement=replacement, events=events)

    expected = facts(args, proposed=True)
    def read():
        response = gap.fill({}, request, complete, dict(request=source))
        if not guards.quoted(source, response["evidence"]):
            raise GraphError("The weight rule needs a verbatim source excerpt.")
        return facts(response["population"])

    first, second = read(), read()
    updated = args
    if integer and allow_change and not same_facts([first], [expected]):
        # Restore separately stated tests only if the entire set of winning
        # labels is identical on the original domain. Preserve all weights.
        def fixed(row):
            inputs = sampling.integer_inputs(row, weighted=True)
            return [{k:v for k,v in row.items() if k not in ("conditions","match")},
                    rules.integer_draw(*inputs)[-1]]
        updated = dict(args, conditions=first["conditions"], match=first["match"])
        if not same_facts(fixed(args), fixed(updated)):
            raise GraphError("The weighted event selects different labels from the source.")
    projected = expected if updated is args else facts(updated, proposed=True)
    if not agree([source], [source], [first], [second], [projected]):
        raise GraphError("The original weights, population or event could not be confirmed.")
    evidence["weighted"] = dict(readings=2, corrected=updated is not args)
    return updated


def confirm_draws(args, source, request, complete, evidence, *, allow_change):
    """Reconcile the event description while protecting the supplied population and labels."""
    sizes, replacement, names, events = operands(args)
    count = len(events)
    readings = _readings(source, count, request, complete, evidence)
    if not readings:
        raise GraphError(_ERROR)
    facts, witness = readings
    wanted = [g["size"] for g in facts["groups"]]
    if not guards.ordered_rows(list(map(str,sizes)),list(map(str,wanted))):
        raise GraphError("The population groups differ from their source occurrences.")
    before = [dict(source=source,sizes=sizes,names=names)]
    def project(replace, rows):
        return [dict(replacement=replace,events=rows)]
    expected = project(facts["replacement"],facts["events"])
    corrected = not same_facts(expected, project(replacement,events))
    if corrected and not allow_change:
        raise GraphError(_ERROR)
    updated = dict(args,replacement=facts["replacement"],events=[
        dict(event,name=name) for event,name in zip(facts["events"],names,strict=True)]) if corrected else args
    actual, replace, labels, rows = operands(updated)
    after = [dict(source=source,sizes=actual,names=labels)]
    second = project(witness["replacement"], witness["events"])
    if not agree(before,after,expected,second,project(replace,rows)):
        raise GraphError(_ERROR)
    evidence["draws"] = dict(readings=2,groups=facts["groups"],corrected=corrected)
    return updated
