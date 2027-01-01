"""Bind a source quantity to a named worksheet input before statement review."""
from fractions import Fraction

from ..drawing.graphics import GraphError
from ..lean import guards, runtime as rules
from .completeness import Missing


_SCALES = rules.WORKSHEET_SCALES


def _targets():
    by_ratio = {}
    for family, p in _SCALES.values():
        for unit, (other, q) in _SCALES.items():
            if family == other and p != q:
                by_ratio.setdefault(Fraction(p, q), {})[unit] = (p, q)
    return by_ratio


_TARGETS = _targets()


def _possible(x, y):
    """Index candidate scales by exact ratio. Lean verifies the selected equation."""
    x, y = Fraction(str(x)), Fraction(str(y))
    choices = _TARGETS.get(y / x) if x else None
    if not choices:
        return False
    p, q = next(iter(choices.values()))
    return rules.unit_scale(x, p, y, q)


def equivalent(raw, unit, normalized, target):
    """The numeric ratio alone cannot establish the physical dimension."""
    if unit not in _SCALES or target not in _SCALES:
        return False
    family, p = _SCALES[unit]
    other, q = _SCALES[target]
    return (guards.ordered_rows([family], [other])
            and rules.unit_scale(Fraction(str(raw)), p, Fraction(str(normalized)), q))


def denominator_steps(conversion):
    """Project registered inverse-scale choices for a converted operand.

    Inspect only the controlled unit catalogue. The reader decides whether
    the request actually involves any of these coefficients.
    """
    if not conversion:
        return []
    old, new = conversion["unit"], conversion["target"]
    inverse = Fraction(_SCALES[new][1], _SCALES[old][1])
    if inverse == 1 or min(inverse.numerator, inverse.denominator) != 1:
        return []
    choices = []
    for symbol in _SCALES:
        top, _, bottom = symbol.partition("/")
        factors = bottom.strip("()").split("·")
        if old not in factors:
            continue
        factors[factors.index(old)] = new
        denominator = "·".join(factors)
        changed = top + "/" + (f"({denominator})" if bottom.startswith("(") else denominator)
        if not equivalent(1, symbol, inverse, changed):
            continue
        choices.append(dict(unit=symbol, target=changed,
                            kind="divide" if inverse < 1 else "multiply",
                            right=max(inverse.numerator, inverse.denominator)))
    return choices


def source_amount(source, row, raw, *, context=False, verified_suffix=None):
    """Validate only the model-selected evidence. Never locate a quantity by scanning the task."""
    if not isinstance(row, dict) or set(row) != {"quote", "unit"}:
        return False
    quote, unit = row["quote"], row["unit"]
    if verified_suffix is not None:
        if unit != "ratio" or not isinstance(verified_suffix, str) or not verified_suffix:
            return False
        unit = verified_suffix
    elif not isinstance(unit, str) or unit not in rules.WORKSHEET_SCALES:
        return False
    if not (isinstance(quote, str) and len(quote) <= 80 and quote.isprintable()
            and quote.endswith(unit) and guards.quoted(source, quote) and source.count(quote) == 1):
        return False
    if context:
        # A supporting excerpt may include words before the amount. Validate
        # the exact contained quantity again, including its sign and boundary.
        prefix = quote.removesuffix(unit).rstrip()
        parts = prefix.rsplit(maxsplit=1)
        if len(parts) == 2:
            if any(c.isdecimal() for c in parts[0]):
                return False
            quote = quote[len(prefix)-len(parts[1]):]
            if not guards.quoted(source, quote) or source.count(quote) != 1:
                return False
    # A substring such as the end of a decimal or the start of a compound
    # unit is not evidence for a different quantity.
    left, _, right = source.partition(quote)
    if left and (left[-1].isdecimal() or left[-1] in "./," or left.rstrip().endswith(("+", "-", "−"))
                 or left[-1].isascii() and left[-1].isalpha()):
        return False
    if right.lstrip().startswith(("/", "·", "*", "^", "²", "³")):
        return False
    # A confirmed group noun can touch the next word in unsegmented
    # writing. Preserve the full numeric boundary and reject digit tails.
    adjacent_word = (verified_suffix and right and not verified_suffix[-1].isascii()
                     and verified_suffix[-1].isalpha() and not right[0].isascii()
                     and right[0].isalpha() and not right[0].isnumeric())
    if right and not (adjacent_word or right[0].isspace() or right[0] in ",.;:!?)]}，。；：！？、）"):
        return False
    literal = quote.removesuffix(unit).rstrip().replace("−", "-")
    unsigned = literal[1:] if literal.startswith(("+", "-")) else literal
    if not unsigned.replace(".", "", 1).isdecimal():
        return False
    return Fraction(literal) == Fraction(str(raw))


def complete_amount_quotes(reply, values, source, request, complete):
    """A bare source number can request its full quote. Units and amounts stay fixed."""
    from ..subjects.calculations import display
    gaps = Missing(instruction=(
        "Copy a continuous excerpt for each listed quantity. Include its signed number, original "
        "spacing and complete original unit including denominators. No surrounding words. "
        "If the exact quantity is missing or ambiguous return null. Do not convert anything."))
    for key, raw in values.items():
        row = reply.get(key)
        if not isinstance(row, dict) or set(row) not in ({"quote", "unit"}, {"quote", "unit", "target"}):
            continue
        number, unit = row["quote"], row["unit"]
        if (isinstance(number, str) and isinstance(unit, str) and unit in _SCALES
                and guards.ordered_rows([number], [display(Fraction(str(raw)))])
                and guards.quoted(source, number)):
            gaps.add((key, "quote"), f"Verbatim {number} together with its original unit {unit}.")
    return gaps.fill(reply, request, complete, dict(request=source)) if gaps else reply


def witnessed(source, row, raw, normalized, target):
    return source_amount(source, row, raw) and equivalent(raw, row["unit"], normalized, target)


def _scale_step(step, supplied):
    """Identify a possible conversion of exactly one supplied operand."""
    left, right = step["left"], step["right"]
    if type(left) not in (int, float) or type(right) not in (int, float):
        return None
    if step["kind"] == "multiply" and abs(Fraction(str(right))) in supplied:
        left, right = right, left
    if (step["kind"] not in ("multiply", "divide") or right <= 0
            or abs(Fraction(str(left))) not in supplied):
        return None
    x, y = (1, right) if step["kind"] == "multiply" else (right, 1)
    if _possible(x, y):
        return left, x, y


def _converted_operand(value, supplied):
    """A preconverted literal needs one possible original and a signed source witness."""
    candidates = [v for v in supplied if _possible(v, abs(value))]
    if guards.one_target(list(map(str, candidates))):
        original = candidates[0] if value > 0 else -candidates[0]
        return original, original, value


def arithmetic_units(args, source, request, complete, *, lesson, established=None):
    """Bind each unsupplied scale factor to its own verified conversion."""
    from .confirmation import decimal_literals
    unit = args.get("unit")
    if not lesson and (not request or unit not in rules.WORKSHEET_SCALES):
        return {}
    supplied = {Fraction(v) for v in decimal_literals(source)}
    pending = {}
    for i, step in enumerate(args["steps"], 1):
        used = {abs(Fraction(str(v))) for v in (step["left"], step["right"])
                if type(v) in (int, float)}
        if guards.selection(sorted(map(str, supplied)), sorted(map(str, used))):
            continue
        candidate = _scale_step(step, supplied) if request and unit else None
        if candidate:
            pending[f"r{i}"] = candidate
            continue
        for side in ("left", "right"):
            if type(step[side]) not in (int, float):
                continue
            value = Fraction(str(step[side]))
            if abs(value) in supplied:
                continue
            converted = _converted_operand(value, supplied) if request and unit else None
            if converted:
                pending[f"r{i}.{side}"] = converted
            elif lesson:
                raise GraphError("Use only the original numbers and references to earlier results.")
    if not pending:
        return {}
    gaps = Missing(instruction="Check the units of the listed fields. Steps are numbered r1, r2 and "
                   "so on. For rN copy the given with the specified source number, never the scale "
                   "factor. Identify its unit AFTER the step. For rN.left or rN.right the named "
                   "operand was already converted BEFORE "
                   "the operation. Identify the given and its unit at that operand, independently "
                   "of the step's result. Copy the signed decimal AND the complete original unit "
                   "together as a single verbatim string in quote. A number by itself is invalid. "
                   "Put just the original unit in unit. Put the NEW unit after scaling in target. "
                   "Use different units. For a denominator the scale direction reverses. Never "
                   "change the given or fill in a missing number. Return null if the conversion "
                   "conflicts with the source or is unclear.")
    from ..subjects.calculations import display
    # An extension preserves all original steps. Keep their certified
    # witnesses, then validate every row again against the combined call.
    reply = {k: v for k, v in (established or {}).items() if k in pending}
    for key, (raw, x, y) in pending.items():
        if key in reply:
            continue
        fields = {k:dict(type="string") for k in ("quote", "unit", "target")}
        original = display(Fraction(str(raw)))
        fields["quote"]["description"] = f"Copy the source number {original} with its original unit."
        # Offer unit symbols only. The signed equality and family still have
        # to hold for the returned pair, independent of the offered choices.
        ratio = Fraction(str(y)) / Fraction(str(x))
        choices = _TARGETS[ratio]
        fields["target"].update(enum=sorted(choices), description="Unit symbol after conversion. Never a number.")
        gaps.add((key,), dict(type="object", required=["quote", "unit", "target"],
                              properties=fields, additionalProperties=False))
    if gaps:
        context = dict(request=source, steps=args["steps"], resultUnit=unit)
        if reply:
            context["establishedConversions"] = reply
        fresh = gaps.fill({}, request, complete, context)
        values = {key:pending[key][0] for key in fresh}
        reply.update(complete_amount_quotes(fresh, values, source, request, complete))
    for key, (raw, x, y) in pending.items():
        row = reply[key]
        if not isinstance(row, dict) or not isinstance(row.get("target"), str):
            raise GraphError("Expected a complete conversion for " + key + ".")
        target = row["target"]
        witness = {k:v for k,v in row.items() if k != "target"}
        if (not source_amount(source, witness, raw) or not equivalent(x, row["unit"], y, target)
                or (key == f"r{len(args['steps'])}" and not guards.ordered_rows([target], [unit]))):
            raise GraphError("Could not verify the conversion direction or source unit for " + key + ".")
    if len(args["steps"]) > 1:
        _verify_measures(args, reply, source, request, complete)
    return reply


# A family may use a convenient integer reference for conversions. Products
# and quotients need coherent scales across families, even for a zero value.
_BASES = {_SCALES[k][0]: (powers, _SCALES[k][1]) for k, powers in rules.WORKSHEET_BASES.items()}


def _measure(symbol):
    family, factor = _SCALES[symbol]
    powers, base = _BASES[family]
    return powers, Fraction(factor, base)


def _same_measure(a, b):
    return (guards.ordered_rows(list(map(str, a[0])), list(map(str, b[0])))
            and rules.unit_scale(1, a[1], 1, b[1]))


def check_measures(steps, units, result_unit):
    """Propagate exact unit exponents and scales along validated tool references."""
    results = {}
    for i, step in enumerate(steps, 1):
        key = f"r{i}"
        if key in units:  # A separately proved conversion of one source amount.
            results[key] = _measure(units[key])
            continue

        def operand(side):
            ref = step[side]
            return results[ref] if isinstance(ref, str) else _measure(units[f"{key}.{side}"])

        left, right = operand("left"), operand("right")
        kind = step["kind"]
        if kind in ("add", "subtract"):
            if not _same_measure(left, right):
                raise GraphError("Use a common unit for both operands of " + key + ".")
            results[key] = left
        elif kind in ("multiply", "divide"):
            combine = rules.ARITHMETIC["add" if kind == "multiply" else "subtract"]
            powers = [combine(a, b) for a,b in zip(left[0], right[0], strict=True)]
            results[key] = powers, rules.ARITHMETIC[kind](left[1], right[1])
        else:
            raise GraphError("This operation cannot establish a compound unit after conversion.")
    if not _same_measure(results[f"r{len(steps)}"], _measure(result_unit)):
        raise GraphError("The combined input units do not produce the requested dimension and scale.")


def _verify_measures(args, conversions, source, request, complete):
    """Bind each remaining literal to a source unit without revealing intermediate answers."""
    units = {key: row["target"] for key,row in conversions.items()}
    result = args["unit"]
    gaps = Missing(instruction=(
        "Identify each listed ORIGINAL given in the task. For each one return its exact unit "
        "symbol including the denominator. In quote copy only the signed number AND full unit "
        "together, with the original spacing. Do not convert it. For a result symbol, translate the stated "
        "output label exactly without changing its scale. Return null for unsupported or ambiguous units."))
    values = {}
    for i, step in enumerate(args["steps"], 1):
        if f"r{i}" in units:
            continue
        for side in ("left", "right"):
            value, key = step[side], f"r{i}.{side}"
            if type(value) in (int, float) and key not in units:
                values[key] = value
                fields = dict(quote=dict(type="string", description=f"Copy {value} together with its unit."),
                              unit=dict(type="string", description="The unconverted unit in that quote."))
                gaps.add((key,), dict(type="object", required=list(fields), properties=fields,
                                      additionalProperties=False))
    if result not in _SCALES:
        gaps.add(("result",), dict(type="string", enum=sorted(_SCALES)))
    if gaps:
        reply = gaps.fill({}, request, complete, dict(request=source, operands=values, resultLabel=result))
        reply = complete_amount_quotes(reply, values, source, request, complete)
        for key, value in values.items():
            if not source_amount(source, reply[key], value, context=True):
                raise GraphError("Could not establish the original units of " + key + ".")
            units[key] = reply[key]["unit"]
        result = reply.get("result", result)
        if not isinstance(result, str) or result not in _SCALES:
            raise GraphError("An exact output unit is required for combined conversions.")
    check_measures(args["steps"], units, result)


def clarify_units(proposal, quantities, source, request, complete, evidence):
    """Resolve only exact scale changes independently suggested by the operand reader."""
    from .operation_spec import LIBRARY
    args = proposal["args"]
    entry = LIBRARY.get(proposal["op"])
    if not entry or not guards.permutation(list(args), [row["field"] for row in quantities]):
        return args
    units = {key:unit for key, _, unit, _ in entry["inputs"]}
    changes = {}
    for row in quantities:
        key, value = row["field"], row["value"]
        if value == args[key]:
            continue
        target = units.get(key)
        if target not in _SCALES or not any(equivalent(args[key], name, value, target)
                                            for name, (family, _) in _SCALES.items()
                                            if family == _SCALES[target][0]):
            return args  # A different role, sign or unsupported ratio stays a disagreement.
        changes[key] = value
    if not changes:
        return args
    gaps = Missing(instruction="Identify each requested input in the original task. The field name "
                   "uses the worksheet unit, which can differ from the unit in the source. "
                   "Copy the given exactly as written BEFORE conversion. Preserve its original "
                   "denominator. Return one string per key. Return null for an ambiguous or absent given.")
    for key in changes:
        gaps.add((key, "quote"), "Exact signed number and unit together, including spaces.")
        gaps.add((key, "unit"), "Just the original unit from that quote, including any denominator.")
    evidence["unitClarifications"] = list(changes)
    reply = gaps.fill({k:{} for k in changes}, request, complete, dict(request=source, operation=proposal["op"]))
    reply = complete_amount_quotes(reply, {k:args[k] for k in changes}, source, request, complete)
    for key, value in changes.items():
        if not witnessed(source, reply[key], args[key], value, units[key]):
            raise GraphError("Could not confirm the source value and unit for " + key + ".")
    return {**args, **changes}
