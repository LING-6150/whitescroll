"""Review generated arithmetic bindings before dispatching the normal MCP tool."""
from ..drawing.figures import array, fields, require
from ..lean import guards
from ..subjects.calculations import MAX_STEPS, REFERENCES, validate_plan
from . import confirmation


def _restore(step, names):
    """Apply an ID renaming to references only, preserving literal values and order."""
    def rename(value):
        return names[value] if isinstance(value, str) else value
    return dict(kind=step["kind"], left=rename(step["left"]), right=rename(step["right"]))


def _slice(steps, rows, witness):
    """Project onto the dependency closure. All step references must point backwards."""
    validate_plan(dict(steps=steps))
    table = dict(zip(REFERENCES, steps))
    outputs = [r["step"] for r in rows]
    require(guards.selection(list(table), outputs), "Each answer needs a distinct existing step.")
    live = set(outputs)
    deps = []
    for key, step in reversed(table.items()):
        if key in live:
            for side in ("left", "right"):
                ref = step[side]
                if isinstance(ref, str):
                    live.add(ref)
                    deps.append(ref)
    kept = [key for key in table if key in live]
    forward = dict(zip(kept, REFERENCES))
    backward = {new:old for old,new in forward.items()}
    projected = [_restore(table[key], forward) for key in kept]
    selected = [dict(row, step=forward[row["step"]]) for row in rows]
    # Compare both the operand graph and result order back in the original namespace.
    before = [(key, table[key]) for key in kept] + rows
    after = [(backward[key], _restore(step, backward)) for key,step in zip(REFERENCES, projected)]
    after.extend(dict(row, step=backward[row["step"]]) for row in selected)
    require(guards.projected_plan(list(table), kept, deps, outputs, witness,
                                  confirmation._rows(before), confirmation._rows(after)),
            "The confirmed results do not preserve the original arithmetic dependencies.")
    return projected, selected


def _read_bindings(steps, targets, source, request, complete, focus):
    """Only the original source, unevaluated steps and blind target list are visible."""
    from .completeness import Missing
    refs = list(REFERENCES[:len(steps)])
    gaps = Missing(instruction=focus + " Identify the step for each requested quantity in "
                   "target order, including its scope and unit. Use a different ID per output. "
                   "An output may also feed another step. Omit everything else. Return null "
                   "if the inputs, units or dependencies are wrong or ambiguous.")
    gaps.add(("outputs",), dict(type="array", minItems=len(targets), maxItems=len(targets),
                                items=dict(type="string", enum=refs)))
    context = dict(request=source, targets=targets, steps=dict(zip(refs, steps)))
    ids = gaps.fill({}, request, complete, context)["outputs"]
    require(isinstance(ids, list) and len(ids) == len(targets)
            and all(isinstance(k, str) for k in ids) and guards.selection(refs, ids),
            "The independent reading could not bind each quantity to a separate step.")
    return ids


def scalar_plan(args, source, request, complete, trace):
    """Remove display bindings only if the sole answer uses the entire original calculation."""
    from .completeness import Missing
    from .worksheet_units import unit_symbol
    validate_plan(args, partial=True)
    rows, steps = args["results"], args["steps"]
    keys = list(REFERENCES[:len(steps)])
    final = keys[-1]
    used = [step[k] for step in steps for k in ("left", "right") if isinstance(step[k], str)]
    require(guards.result_coverage(keys, used, [], [final])
            and guards.selection([r["step"] for r in rows], [final]),
            "A single answer must use every original step and have its own output binding.")
    row, = (v for v in rows if v["step"] == final)

    def read(focus):
        gap = Missing(instruction=focus + (
            " Use only the original request and unevaluated operations. Return the step ID and "
            "compact unit symbol for the sole requested numerical result. An intermediate shown "
            "in the working is not a separate answer. Use an empty unit only for a pure number. "
            "Return null for multiple requested values, missing work, required literal output "
            "labels, inconsistent inputs or uncertainty. Never calculate an answer."))
        gap.add(("step",), dict(type="string", enum=keys))
        gap.add(("unit",), dict(type="string", maxLength=12))
        found = gap.fill({}, request, complete, dict(request=source, steps=dict(zip(keys, steps))))
        require(isinstance(found["step"], str) and isinstance(found["unit"], str),
                "Expected a confirmed result and unit.")
        return [dict(found, unit=unit_symbol(found["unit"]))]

    first = read("Identify the final requested quantity.")
    witness = read("Check which result answers the whole question, preserving its scale.")
    projected, selected = _slice(steps, [row], [witness[0]["step"]])
    fixed = dict(steps=projected, unit=selected[0]["unit"])
    if "format" in args:
        fixed["format"] = args["format"]
    if confirmation.same_facts(first, witness) and first[0]["unit"] != unit_symbol(fixed["unit"]):
        from ..lean.runtime import WORKSHEET_SCALES, WORKSHEET_ALIASES
        from .response_review import _unit_word
        original, symbol = fixed["unit"], first[0]["unit"]
        # Do not let a second spelling review reinterpret a registered
        # symbol, even a case-only variant, as a written unit name.
        spellings = [x.casefold() for x in (*WORKSHEET_SCALES, *WORKSHEET_ALIASES)]
        require(original and symbol in WORKSHEET_SCALES
                and guards.disjoint([original.casefold()], spellings)
                and not guards.quoted(source, original),
                "The requested unit must retain its original scale and spelling.")
        _unit_word(original, symbol, complete, whole=True)
        fixed["unit"] = symbol
    validate_plan(fixed)
    require(confirmation.agree([source, steps, args.get("format")],
                               [source, projected, fixed.get("format")],
                               first, witness, [dict(step=final, unit=unit_symbol(fixed["unit"]))]),
            "Independent readings disagree on the single requested result or its unit.")
    if trace is not None:
        trace.setdefault("repaired", []).append("args.results")
    return fixed, []


def reorder_results(proposal, result, targets, requested, source, request, complete):
    """Move whole named rows only after a blind reading of the unevaluated steps."""
    from ..mcp_tools import TOOLS
    args = proposal["args"]
    validate_plan(args)
    rows = args["results"]
    by_id = {r["step"]: r for r in rows}
    require(guards.permutation(list(by_id), requested),
            "A change of order cannot replace or remove a result.")
    witness = _read_bindings(args["steps"], targets, source, request, complete,
                             "Read the original problem. Follow the order of the requested quantities.")
    fixed = dict(args, results=[by_id[k] for k in requested])

    def protected(data):
        return [dict(source=source, targets=targets, calculation={k:v for k,v in data.items() if k != "results"},
                     rows=sorted(data["results"], key=lambda r:r["step"]))]

    def order(data):
        return list(enumerate(row["step"] for row in data["results"]))

    require(confirmation.agree(protected(args), protected(fixed), list(enumerate(requested)),
                               list(enumerate(witness)), order(fixed)),
            "Independent readings disagree about the requested result order.")
    checked = TOOLS["calculate"].call(dict(proposal, args=fixed))
    require(guards.ordered_rows(result["steps"], checked["steps"])
            and guards.ordered_rows(requested, [r["step"] for r in checked["results"]])
            and confirmation.same_facts(result["results"], checked["results"]),
            "Reordering would change the original calculation.")
    return fixed, checked


def finish_plan(args, targets, source, request, complete, trace, *, changed=False):
    """Confirm missing references or incomplete coverage before projecting the work."""
    if not targets:
        validate_plan(args)
        return args, targets
    steps = args["steps"]
    validate_plan(dict(steps=steps))
    rows = array(args["results"], len(targets), len(targets))
    for row in rows:
        fields(row, "step name unit")
        require(isinstance(row["step"], str) and row["step"] in REFERENCES,
                "Use a calculator step ID for each named output.")
    keys = list(REFERENCES[:len(steps)])
    outputs = [row["step"] for row in rows]
    # With missing or ambiguous IDs, keep every unique in-range claim fixed.
    unresolved = {i for i,key in enumerate(outputs) if key not in keys or outputs.count(key) > 1}
    used = [s[side] for s in steps for side in ("left", "right") if isinstance(s[side], str)]
    missing = not guards.selection(keys, outputs)
    # If the references exist but leave a terminal operation unclaimed,
    # two readers can establish a new ordered binding. A result remap may
    # not discard steps or reopen an explicitly selected subset.
    covered = guards.result_coverage(keys, used, [], outputs)
    if not changed and not missing and covered:
        validate_plan(args)
        return args, targets
    first = _read_bindings(steps, targets, source, request, complete, "Read the requested results.")
    rebind = (not missing and not changed and not covered
              and not guards.ordered_rows(outputs, first))
    if rebind:
        require(guards.result_coverage(keys, used, [], first),
                "Reassigning result references must account for every arithmetic step.")
        unresolved = set(range(len(rows)))
    if missing or rebind:
        second = _read_bindings(steps, targets, source, request, complete,
                                "Check the dependency chain from the givens through each final result.")
        fixed = [dict(row, step=first[i]) if i in unresolved else row for i,row in enumerate(rows)]

        def protected(items):
            return [source, steps, targets, [(r["name"],r["unit"]) for r in items],
                    [(i,r["step"]) for i,r in enumerate(items) if i not in unresolved]]

        require(confirmation.agree(protected(rows), protected(fixed), list(enumerate(first)),
                                   list(enumerate(second)), list(enumerate(r["step"] for r in fixed))),
                "Independent readings disagree on the result step references.")
        rows = fixed
    projected, results = _slice(steps, rows, first)
    final = dict(args, steps=projected, results=results)
    validate_plan(final)
    if trace is not None:
        if missing or rebind:
            trace.setdefault("repaired", []).append("args.results.step")
        if len(projected) != len(steps):
            trace["unusedStepsRemoved"] = len(steps) - len(projected)
    return final, targets


def move_results(call, source, request, complete, trace):
    """Keep a misplaced generated declaration intact until its worksheet can check it."""
    from ..subjects.library import OUTPUT_CHOICES
    if not (request.get("json_object") and isinstance(call, dict) and isinstance(call.get("op"), str)
            and "results" in call and isinstance(call.get("args"), dict)
            and "results" not in call["args"]):
        return call
    from .completeness import Missing
    rows = array(call["results"], 1, MAX_STEPS)
    for row in rows:
        fields(row, "step name unit")
    if call["op"] != "calculate":
        if call["op"] not in OUTPUT_CHOICES and call["op"] not in ("series_dc", "parallel_dc"):
            return call
        # Never remove a declaration here. Its retained position still
        # fails the tool schema until clarify_worksheet confirms the source.
        packed = {k: v for k, v in call.items() if k != "results"}
        return dict(packed, args=dict(call["args"], results=rows))
    steps = call["args"].get("steps")
    validate_plan(dict(steps=steps))
    gaps = Missing(instruction=(
        "Read only the original request. Does the user require multiple distinct numerical "
        "results, possibly one quantity in multiple units, in a single calculation? "
        "Return true only if so. For a single answer, conflicting or unclear task return null."))
    gaps.add(("multiple",), dict(type="boolean", enum=[True]))
    decision = gaps.fill({}, request, complete, dict(request=source))
    require(decision["multiple"] is True, "The requested result layout is unclear.")
    fixed = {k:v for k,v in call.items() if k != "results"}
    fixed["args"] = dict(fixed["args"], results=rows)
    if trace is not None:
        trace.setdefault("formatClarifications", []).append(["args.results"])
    return fixed


def _expressions(plan, *, regroup=True):
    """Compare each ordered result in the source namespace, independent of step IDs."""
    from fractions import Fraction
    table = {}

    def operand(value):
        return table[value] if isinstance(value, str) else ("number", str(Fraction(str(value))))

    for ref, step in zip(REFERENCES, plan["steps"]):
        kind = step["kind"]
        operands = (operand(step["left"]), operand(step["right"]))
        if regroup and kind in guards.PRODUCT_OPERATIONS:
            # Flatten only shared product nodes. Keep both occurrences of
            # repeated factors and the ordered inputs inside every other node.
            factors = [factor for node in operands
                       for factor in (node[1] if node[0] == kind else (node,))]
            table[ref] = kind, tuple(sorted(factors))
        else:
            table[ref] = kind, operands
    return confirmation._rows(table[row["step"]] for row in plan["results"])


def reference_plan(args, witness, values, answers):
    """Allow one different backward edge, preserving the entire remaining plan."""
    steps, other = args["steps"], witness["steps"]
    outputs = [row["step"] for row in args["results"]]
    changed = [ref for ref, a, b in zip(outputs, values, answers, strict=True) if a != b]
    if (not guards.one_target(changed)
            or not guards.ordered_rows(outputs, [r["step"] for r in witness["results"]])
            or not guards.ordered_rows([s["kind"] for s in steps], [s["kind"] for s in other])):
        return None
    slots = [(i, side) for i, (a,b) in enumerate(zip(steps, other))
             for side in ("left", "right") if a[side] != b[side]]
    if not guards.one_target([str(i) + "." + side for i,side in slots]):
        return None
    (i, side), = slots
    before, after = steps[i][side], other[i][side]
    if (not isinstance(before, str) or not isinstance(after, str)
            or not guards.selection(list(REFERENCES[:i]), [before, after])):
        return None
    fixed = [dict(step) for step in steps]
    fixed[i][side] = after
    if not confirmation.same_facts([fixed], [other]):
        return None
    revised = dict(args, steps=fixed)
    validate_plan(revised)
    return revised


def _step_order(plan, order):
    """Permute complete steps and rename all references, preserving the output expressions."""
    table = dict(zip(REFERENCES, plan["steps"]))
    if not guards.permutation(list(table), order):
        return None
    mapping = dict(zip(order, REFERENCES))
    revised = dict(plan, steps=[_restore(table[key], mapping) for key in order],
                   results=[dict(row, step=mapping[row["step"]]) for row in plan["results"]])
    validate_plan(revised)
    if not guards.ordered_rows(_expressions(plan, regroup=False), _expressions(revised, regroup=False)):
        return None
    return revised


def _working_sequence(plan):
    """Name each calculation by its answer position, independent of the step IDs."""
    positions = {row["step"]: f"q{i}" for i, row in enumerate(plan["results"], 1)}
    return [positions[ref] for ref in REFERENCES if ref in positions]


def _schedule(plan, first, second, *, change):
    """Move only named operations with verified precedence. Keep all other slots fixed."""
    outputs = {f"q{i}": row["step"] for i, row in enumerate(plan["results"], 1)}
    error = "Could not confirm the required order of calculation."

    def selected(data):
        return [q for q in _working_sequence(data) if q in first]

    if guards.working_order(list(outputs), first, second, selected(plan)):
        return plan
    require(change and guards.selection(list(outputs), first)
            and guards.ordered_rows(first, second), error)
    steps = [outputs[q] for q in first]
    replacements = iter(steps)
    order = [next(replacements) if ref in steps else ref for ref in REFERENCES[:len(plan["steps"])]]
    revised = _step_order(plan, order)
    require(revised is not None and guards.working_order(list(outputs), first, second, selected(revised)),
            error)
    return revised


def confirm_working_order(args, witness, targets, source, request, complete, trace, *, change):
    """Clarify a difference between evaluation order and answer order from the question alone."""
    from .completeness import Missing

    names = {f"q{i}": target for i, target in enumerate(targets, 1)}
    if all(guards.ordered_rows(list(names), _working_sequence(plan)) for plan in (args, witness)):
        return args
    gaps = Missing(instruction=(
        "Read the original request. Does it prescribe the order of finding the numerical "
        "quantities, independently of the order of listing the answers? A direction to find "
        "one result first and then find another specifies calculation order. Return the "
        "corresponding target IDs in that required calculation sequence. Include only "
        "quantities whose evaluation is explicitly ordered. A list of quantities, a direction "
        "only about reporting, or permission to calculate in any order gives []. Do not use "
        "physical dependencies to infer an instruction. Return null for conflicting or unclear "
        "directions. Never supply answers or formulas."))
    gaps.add(("sequence",), dict(type="array", maxItems=len(names), uniqueItems=True,
                                 items=dict(type="string", enum=list(names))))

    def reading():
        order = gaps.fill({}, request, complete, dict(request=source, targets=names))["sequence"]
        require(isinstance(order, list) and len(order) <= len(names)
                and all(isinstance(k, str) and k in names for k in order),
                "Expected a sequence of requested calculation IDs.")
        return order

    first = reading()
    gaps.instruction += " Recheck the distinction between performing work and displaying answers."
    second = reading()
    if trace is not None:
        trace["workingOrder"] = dict(readings=[first, second], before=_working_sequence(args))
    revised = _schedule(args, first, second, change=change)
    if trace is not None:
        trace["workingOrder"]["after"] = _working_sequence(revised)
    return revised


def _align_working(plan, prefix):
    """Place unchanged dependencies first without altering any operand or output."""
    table = dict(zip(REFERENCES, plan["steps"]))
    order = []
    for step in prefix:
        original = _restore(step, dict(zip(REFERENCES, order)))
        choices = [key for key, row in table.items() if row == original]
        if not guards.one_target(choices):
            return None
        order.append(choices[0])
    order.extend(key for key in table if key not in order)
    return _step_order(plan, order)


def share_plan(args, witness, values, answers, source):
    """Check a terminal percent-of proposal against a source-derived part/whole ratio."""
    from fractions import Fraction
    from .worksheet_units import _scale_step, equivalent
    from ..mcp_tools import TOOLS

    indices = [i for i, (a, b) in enumerate(zip(values, answers, strict=True)) if a != b]
    if not guards.one_target(list(map(str, indices))):
        return None
    i, = indices
    old, rows = args["steps"], args["results"]
    steps, outputs = witness["steps"], witness["results"]
    output = outputs[i]["step"]
    display = steps[REFERENCES.index(output)]
    ref, multiplier = display["left"], display["right"]
    if isinstance(multiplier, str):
        ref, multiplier = multiplier, ref
    if not isinstance(ref, str) or type(multiplier) not in (float, int):
        return None
    quotient = steps[REFERENCES.index(ref)]
    if not guards.share_reading([rows[i]["step"]], [REFERENCES[len(old)-1]],
                                [old[-1]["kind"]], [rows[i]["unit"]],
                                [quotient["kind"]], [display["kind"]]):
        return None
    if not equivalent(1, "ratio", multiplier, "%"):
        return None
    aligned = _align_working(witness, old[:-1])
    if aligned is None:
        return None
    steps, outputs = aligned["steps"], aligned["results"]
    if (not confirmation.same_facts([old[:-1]], [steps[:len(old)-1]])
            or any(a["step"] != b["step"] for j,(a,b) in enumerate(zip(rows, outputs)) if j != i)):
        return None
    display = steps[REFERENCES.index(outputs[i]["step"])]
    ref = display["left"] if isinstance(display["left"], str) else display["right"]
    quotient = steps[REFERENCES.index(ref)]

    # Neither the order nor the magnitude of part and whole can change.
    # An inlined measurement may be restored only by an explicit conversion
    # of a source literal. The usual unit review must still confirm that step.
    given = {Fraction(n) for n in confirmation.decimal_literals(source)}
    for side in ("left", "right"):
        before, after = old[-1][side], quotient[side]
        if before == after:
            continue
        if isinstance(before, str) or not isinstance(after, str) or abs(Fraction(str(before))) in given:
            return None
        conversion = steps[REFERENCES.index(after)]
        if not _scale_step(conversion, given):
            return None
        result = TOOLS["calculate"].call(dict(op="calculate", title="Check input scale",
                                             args=dict(steps=[conversion])))
        if Fraction(result["answer"].replace("−", "-")) != Fraction(str(before)):
            return None
    revised = dict(args, steps=steps, results=[dict(row, step=outputs[j]["step"])
                                              for j,row in enumerate(rows)])
    validate_plan(revised)
    return revised


def common_scale(args, witness, values, answers, source, request, complete):
    """Find one explicit scale edge between two independent tool calculations."""
    from fractions import Fraction
    from .worksheet_units import _SCALES, _intermediate_scales, _possible, equivalent, unit_symbol

    disputed = [i for i, (a, b) in enumerate(zip(values, answers, strict=True)) if a != b]
    ids = list(map(str, disputed))
    if not guards.one_target(ids):
        return None
    i, = disputed
    symbol = unit_symbol(args["results"][i]["unit"])
    if symbol not in _SCALES:
        return None
    # Compare both directions. The raw output must precede an explicit,
    # positive scale step, with the very same expression in the other plan.
    options = []
    for scaled, raw in ((args, witness), (witness, args)):
        key = scaled["results"][i]["step"]
        step = scaled["steps"][REFERENCES.index(key)]
        ref, factor = step["left"], step["right"]
        if step["kind"] == "multiply" and isinstance(factor, str):
            ref, factor = factor, ref
        if not isinstance(ref, str) or type(factor) not in (int, float) or factor <= 0:
            continue
        before = _expressions(dict(steps=scaled["steps"], results=[dict(step=ref)]), regroup=False)
        other = _expressions(raw, regroup=False)[i]
        if not guards.scale_witness(ids, [step["kind"]], before, [other]):
            continue
        x, y = (1, factor) if step["kind"] == "multiply" else (factor, 1)
        if _possible(x, y):
            options.append((scaled, key, ref, x, y))
    if not guards.one_target([k for _, k, *_ in options]):
        return None
    scaled, key, ref, x, y = options[0]
    labels = {key if scaled is args else ref: symbol}
    bound = _intermediate_scales({key: (ref, (x, y))}, scaled, source, request, complete, labels)[key]
    old, new = (answers[i], values[i]) if scaled is args else (values[i], answers[i])
    if not equivalent(Fraction(old.replace("−", "-")), bound["unit"],
                      Fraction(new.replace("−", "-")), bound["target"]):
        return None
    return i, symbol


def _expanded_plan(args, witness, source):
    """Identify a single omitted sum or difference without changing any output."""
    from fractions import Fraction
    from ..lean import runtime as rules

    steps = args["steps"]
    if len(steps) >= MAX_STEPS:
        return None
    given = sorted({str(Fraction(n)) for n in confirmation.decimal_literals(source)})
    missing = {}
    for i, step in enumerate(steps):
        for side in ("left", "right"):
            value = step[side]
            if type(value) in (int, float) and str(abs(Fraction(str(value)))) not in given:
                missing.setdefault(Fraction(str(value)), []).append((i, side))
    if not missing:
        return None
    matches = []
    for step in witness["steps"]:
        operands = [Fraction(str(step[k])) for k in ("left", "right") if type(step[k]) in (int, float)]
        if not guards.source_pair([step["kind"]], [str(abs(x)) for x in operands], given):
            continue
        value = rules.ARITHMETIC[step["kind"]](*operands)
        for pos in missing.get(value, ()):
            matches.append((pos, step))
    if not guards.one_target([str(pos) for pos, _ in matches]):
        return None
    (index, side), pair = matches[0]
    rename = dict(zip(REFERENCES, REFERENCES[1:]))
    shifted = [_restore(step, rename) for step in steps]
    shifted[index][side] = REFERENCES[0]
    rows = [dict(row, step=rename[row["step"]]) for row in args["results"]]
    revised = dict(args, steps=[pair, *shifted], results=rows)
    validate_plan(revised)
    if not guards.expand_operand([str(index) + "." + side], _expressions(revised), _expressions(witness)):
        return None
    return revised, index, side


def expand_operand(args, witness, source, request, complete):
    """Require an independent source reading before replacing an unsupported literal."""
    from .completeness import Missing
    from .worksheet_units import _INPUT_UNITS, complete_amount_quotes, equivalent, source_amount
    from ..lean import runtime as rules

    match = _expanded_plan(args, witness, source)
    if match is None:
        return args
    revised, index, side = match
    if not guards.ordered_rows(_expressions(revised, regroup=False), _expressions(witness, regroup=False)):
        order = Missing(instruction=(
            "Read the original request for any prescribed grouping, sequence of mathematical "
            "operations, intermediate result or required method. Return constrained if any "
            "such requirement can restrict multiplication order, even when the products have "
            "the same value. The order of requested outputs alone does not specify the "
            "calculation method. Return unspecified only when regrouping is free, else null."))
        order.add(("method",), dict(type="string", enum=["unspecified", "constrained"]))
        first = order.fill({}, request, complete, dict(request=source))["method"]
        order.instruction += " Check for instructions about what to multiply first or next."
        second = order.fill({}, request, complete, dict(request=source))["method"]
        require(isinstance(first, str) and isinstance(second, str)
                and guards.regroup_products([first], [second]),
                "The requested method does not authorize regrouping factors.")
    pair = revised["steps"][0]
    gap = Missing(instruction=(
        "Independently read the original question. Identify the unique sum or difference "
        "of two explicit measurements needed as an intermediate quantity. Give its operation "
        "and both signed inputs in operation order. For each input quote the exact number "
        "and full unit together as written. Preserve original spacing and unit symbols. "
        "Never supply derived amounts or converted numbers. If missing or ambiguous return null."))
    gap.add(("kind",), dict(type="string", enum=["add", "subtract"]))
    fields = dict(quote=dict(type="string", maxLength=80),
                  unit=dict(type="string", enum=sorted(_INPUT_UNITS)))
    values = {k:pair[k] for k in ("left", "right")}
    for key in values:
        gap.add((key,), dict(type="object", properties=fields, required=list(fields),
                             additionalProperties=False))
    reply = gap.fill({}, request, complete, dict(request=source))
    reply = complete_amount_quotes(reply, values, source, request, complete)
    for key, value in values.items():
        row = reply[key]
        coordinate = isinstance(row, dict) and isinstance(row.get("unit"), str) and (
            row["unit"] in rules.COORDINATE_UNITS)
        require(source_amount(source, row, value, coordinate=coordinate),
                "The omitted step needs both original signed measurements.")
    left, right = (reply[k]["unit"] for k in values)
    require(equivalent(1, left, 1, right) or (
                left in rules.COORDINATE_UNITS and right in rules.COORDINATE_UNITS
                and guards.coordinate_difference([pair["kind"]], [rules.COORDINATE_UNITS[left][0]],
                                                  [rules.COORDINATE_UNITS[right][0]])),
            "The omitted step needs compatible measurements at the same scale.")
    reverse = dict(zip(REFERENCES[1:], REFERENCES))
    unshifted = [dict(step) for step in revised["steps"][1:]]
    unshifted[index][side] = args["steps"][index][side]
    restored = dict(revised, steps=[_restore(step, reverse) for step in unshifted],
                    results=[dict(row, step=reverse[row["step"]]) for row in revised["results"]])
    reading = dict(values, kind=reply["kind"])
    require(confirmation.agree([args], [restored], [pair], [reading], [revised["steps"][0]]),
            "The independent reading disagrees on the omitted operation.")
    return revised


def compile_reading(plan, names, targets):
    """Lower a verifier-only namespace to the public calculator's backward IDs."""
    items = array(plan, len(targets), MAX_STEPS)
    for item in items:
        fields(item, "id kind left right")
        require(all(type(item[k]) in (int, float, str) for k in ("left", "right")),
                "A witness operand must be numeric or an earlier identifier.")
    keys = [s["id"] for s in items]
    require(all(isinstance(key, str) for key in keys) and guards.selection(names, keys)
            and guards.selection(keys, targets), "Each requested quantity needs its own definition.")
    compiled, declared = [], {}
    for step, ref in zip(items, REFERENCES):
        refs = [step[k] for k in ("left", "right") if isinstance(step[k], str)]
        require(guards.bound_references(list(declared), refs),
                "The independent plan refers to an unavailable quantity.")
        compiled.append(_restore(step, declared))
        declared[step["id"]] = ref
    reverse = {ref:key for key,ref in declared.items()}
    restored = [dict(id=key, **_restore(step, reverse)) for key,step in zip(keys,compiled)]
    # Labels are private identifiers. They never replace user-facing names or units.
    rows = [dict(step=declared[key], name=key, unit="") for key in targets]
    ordered = list(enumerate(targets))
    projected = list(enumerate(reverse[row["step"]] for row in rows))
    require(confirmation.agree(items, restored, ordered, ordered, projected),
            "The compiled calculation changed its operands or target order.")
    return dict(steps=compiled, results=rows)
