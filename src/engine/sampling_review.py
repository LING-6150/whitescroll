"""Source-bound verification of exact probabilities for uniform finite draws."""
from ..drawing.graphics import GraphError
from ..lean import guards, runtime as rules
from ..subjects.calculations import LIMIT, MAX_STEPS
from ..subjects.sampling import MAX_DRAWS, MAX_GROUPS, _ERROR, event_fields, operands, probability as _event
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
        return gaps.optional_record(request, complete, dict(request=source),
                                    lambda row: _inventory(row, source, count), trace=trace)

    first = reading()
    if first is None:
        return None
    gaps.instruction += " Check every group, ordering restriction and replacement condition again."
    witness = reading()
    if not same_facts([first], [witness]):
        raise GraphError(_ERROR)
    return first, witness


def verify_sampling(args, source, request, complete):
    """Only verified source counts and their depletion may explain new integer operands."""
    from ..mcp_tools import TOOLS
    if (not args.get("results") or any(row["unit"] for row in args["results"])
            or any(s["kind"] not in ("add", "subtract", "multiply", "divide", "power") for s in args["steps"])):
        return None
    literals = {s[k] for s in args["steps"] for k in ("left", "right") if not isinstance(s[k], str)}
    if not all(type(n) is int and n > 0 for n in literals):
        return None
    readings = _readings(source, len(args["results"]), request, complete)
    if not readings:
        return None
    facts, _ = readings
    sizes = [group["size"] for group in facts["groups"]]
    total = 0
    for size in sizes:
        total = rules.ARITHMETIC["add"](total, size)
    allowed = {1, int(total), *sizes}
    equations, answers = [], []
    for event in facts["events"]:
        line, answer, counts = _event(sizes, total, facts["replacement"], event)
        allowed.update(counts)
        allowed.add(len(event["sequence"]))
        equations.append(line)
        answers.append(answer)
    if not guards.selection(sorted(map(str, allowed)), sorted(map(str, literals))):
        raise GraphError(_ERROR)
    draft = TOOLS["calculate"].call(dict(op="calculate", title="Named probabilities", args=args))
    values = [r["value"] for r in draft["results"]]
    if not guards.ordered_rows(answers, values):
        raise GraphError(_ERROR)
    return dict(**facts, factors=equations, answers=answers)


def present_sampling(result, verification):
    """Keep the original labels and answers, separate coincidentally equal factors by event."""
    values, equations = verification["answers"], verification["factors"]
    original = [result["answer"], *result["results"]]
    revised = dict(result, steps=[f"{expr} = {n}" for expr,n in zip(equations, values, strict=True)])
    expected = list(enumerate(values))
    actual = list(enumerate(row["value"] for row in revised["results"]))
    if not agree(original, [revised["answer"], *revised["results"]], expected, actual, actual):
        raise GraphError(_ERROR)
    return revised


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
