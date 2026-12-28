"""Bind a source quantity to a named worksheet input before statement review."""
from fractions import Fraction

from ..drawing.graphics import GraphError
from ..lean import guards, runtime as rules
from .completeness import Missing


_SCALES = rules.WORKSHEET_SCALES
_COORDINATES = rules.COORDINATE_UNITS
_INPUT_UNITS = _SCALES.keys() | _COORDINATES.keys()


def unit_symbol(unit):
    """Compare registered exponent spellings without rewriting a displayed unit."""
    return rules.WORKSHEET_ALIASES.get(unit, unit)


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


def conversion_method(source, target):
    """Name the operation on one quantity, without evaluating a numerical answer."""
    source, target = unit_symbol(source), unit_symbol(target)
    if source not in _SCALES or target not in _SCALES:
        raise GraphError("A conversion method needs two registered multiplicative units.")
    family, p = _SCALES[source]
    other, q = _SCALES[target]
    if not guards.ordered_rows([family], [other]):
        raise GraphError("A conversion cannot change the quantity being measured.")
    if rules.unit_direction(p, q, 1):
        return dict(operation="multiply", count=target, per=source)
    if rules.unit_direction(p, q, 0):
        return dict(operation="divide", count=source, per=target)
    raise GraphError("A directional conversion needs distinct positive unit scales.")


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


def _literal_amount(literal):
    """Validate a signed decimal in a selected quote, including complete thousands groups."""
    literal = literal.replace("−", "-")
    unsigned = literal[1:] if literal.startswith(("+", "-")) else literal
    if "," in unsigned:
        whole, _, part = unsigned.partition(".")
        head, *tail = whole.split(",")
        if (not 1 <= len(head) <= 3 or head.startswith("0") or not tail or "," in part
                or any(len(group) != 3 or not group.isdecimal() for group in tail)):
            return None
        literal, unsigned = literal.replace(",", ""), unsigned.replace(",", "")
    if unsigned.replace(".", "", 1).isdecimal():
        return Fraction(literal)


def _bare_ratio(source, quote, raw, *, continuation=None):
    """Only an independently confirmed, delimited unitless scalar may omit its suffix."""
    if not (isinstance(quote, str) and 0 < len(quote) <= 80 and quote.isprintable()
            and guards.quoted(source, quote)
            and _literal_amount(quote) == Fraction(str(raw))):
        return False
    # Count complete tokens, so an integer inside a longer decimal cannot
    # hide an otherwise unambiguous list entry. Keep all sign checks below.
    from .confirmation import decimal_literals
    if source.count(quote) == 1:
        start = source.index(quote)
    elif list(decimal_literals(source)).count(quote) != 1:
        return False
    else:
        positions = [i for i in range(len(source)) if source.startswith(quote, i)
                     and not source[max(0, i-1):i].isdecimal()
                     and not source[i+len(quote):i+len(quote)+1].isdecimal()
                     and not (i >= 2 and source[i-1] in ".．٫" and source[i-2].isdecimal())]
        if len(positions) != 1:
            return False
        start = positions[0]
    left, right = source[:start], source[start+len(quote):]
    if left and (left[-1].isalnum() or left.endswith(",") or left.rstrip().endswith(("+", "-", "−", ".", "/"))):
        return False
    if continuation is not None:
        return right.startswith(continuation) and guards.quoted(source, quote + continuation)
    rest = right.lstrip()
    return not rest or (rest[0] in ",.;:!?)]}，。；：！？、）"
                        and not (rest[0] in ",." and rest[1:2].isdecimal()))


def source_amount(source, row, raw, *, context=False, verified_suffix=None, coordinate=False):
    """Validate only the model-selected evidence. Never locate a quantity by scanning the task."""
    if not isinstance(row, dict) or set(row) != {"quote", "unit"}:
        return False
    quote, symbol = row["quote"], row["unit"]
    unit = verified_suffix if verified_suffix is not None else symbol
    if not (isinstance(symbol, str) and symbol in (_COORDINATES if coordinate else _SCALES)
            and isinstance(unit, str) and unit and unit.strip() == unit
            and isinstance(quote, str) and len(quote) <= 80 and quote.isprintable()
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
    if right and not (right[0].isspace() or right[0] in ",.;:!?)]}，。；：！？、）"):
        # A confirmed written unit can abut the next word in an unspaced script.
        if verified_suffix is None or right[0].isascii() or unit.isascii():
            return False
    return _literal_amount(quote.removesuffix(unit).rstrip()) == Fraction(str(raw))


def complete_amount_quotes(reply, values, source, request, complete):
    """A bare source number can request its full quote. Units and amounts stay fixed."""
    from ..subjects.calculations import display
    gaps = Missing(instruction=(
        "Copy a continuous excerpt for each listed quantity. Include its signed number, original "
        "spacing and complete original unit including denominators. No surrounding words. "
        "If the exact quantity is missing or ambiguous return null. Do not convert anything."))
    for key, raw in values.items():
        row = reply.get(key)
        if not isinstance(row, dict) or set(row) not in (
                {"quote", "unit"}, {"quote", "unit", "target"}, {"quote", "unit", "role"}):
            continue
        number, unit = row["quote"], row["unit"]
        if (isinstance(number, str) and isinstance(unit, str) and unit in _INPUT_UNITS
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


def _written_operands(source, missing, request, complete):
    """Blindly transcribe number words. No proposed numbers or steps reach this reader."""
    from ..subjects.calculations import LIMIT
    from .confirmation import decimal_literals
    error = GraphError("Use only the original numbers and references to earlier results.")
    if not request or not complete:
        raise error
    gaps = Missing(instruction=(
        "Transcribe explicit counts and fractions written as words in the original request. "
        "Include counts of objects even when there is no unit. Check the beginning of each "
        "sentence as well. Copy just the number words as quote. Write the exact signed "
        "integer numerator and positive integer denominator, denominator 1 for a whole "
        "number. Digit quantities were already read. Exclude inferred counts, articles, "
        "conversion factors and derived values. Use [] if none. Never estimate or calculate."))
    fields = dict(quote=dict(type="string", minLength=1, maxLength=80),
                  numerator=dict(type="integer", minimum=-LIMIT, maximum=LIMIT),
                  denominator=dict(type="integer", minimum=1, maximum=LIMIT))
    gaps.add(("quantities",), dict(type="array", maxItems=16, items=dict(
        type="object", required=list(fields), properties=fields, additionalProperties=False)))
    rows = gaps.fill({}, request, complete, dict(request=source))["quantities"]
    if rows == []:
        # An empty transcription cannot account for the disputed literals.
        # Reopen only that reading. Never prime either reader with the disputed numbers.
        from .confirmation import same_facts
        original = gaps.instruction
        readings = []
        for focus in ("Read every phrase for an explicitly spelled-out number.",
                      "Verify the explicit counts, including whole numbers before count nouns."):
            gaps.instruction = focus + " " + original
            values = gaps.fill({}, request, complete, dict(request=source))["quantities"]
            if not isinstance(values, list) or not 1 <= len(values) <= 16:
                raise error
            readings.append(values)
        if not same_facts(*readings):
            raise error
        rows = readings[0]
    if not isinstance(rows, list) or len(rows) > 16:
        raise error
    allowed = set()
    for row in rows:
        if not isinstance(row, dict) or row.keys() != fields.keys():
            raise error
        quote, n, d = row["quote"], row["numerator"], row["denominator"]
        if not (type(n) is int and abs(n) <= LIMIT and type(d) is int and 1 <= d <= LIMIT
                and isinstance(quote, str) and 1 <= len(quote) <= 80 and quote.isprintable()
                and quote.strip() and guards.quoted(source, quote)):
            raise error
        digits = list(decimal_literals(quote))
        if digits:
            # Some readers repeat givens. A decimal can corroborate an existing
            # literal but must never authorize a new number, factor or divisor.
            if not guards.one_target(digits) or not rules.unit_scale(
                    abs(n), 1, Fraction(digits[0]), d):
                raise error
            continue
        allowed.add(("amount", Fraction(n, d)))
        if d > 1:
            allowed.add(("divisor", Fraction(d)))
            if abs(n) > 1:
                allowed.add(("factor", Fraction(n)))
    def keys(items):
        return sorted(f"{role}:{value}" for role, value in items)
    required = {("amount", value) if ("amount", value) in allowed else (role, value)
                for role, value in missing}
    if not guards.selection(keys(allowed), keys(required)):
        raise error
    return rows


def _product_uses(key, steps, labels):
    """Collect all uses, including repeated inputs to the same operation."""
    uses = [(f"r{i}", step["kind"]) for i, step in enumerate(steps, 1)
            for side in ("left", "right") if step[side] == key]
    refs = [ref for ref, _ in uses]
    if guards.scale_products([key], list(labels), refs, [kind for _, kind in uses]):
        return refs
    return []


def _scale_bindings(data, pending, labels, *, allow_reorder, products=None):
    """Project unit pairs onto their directed scales, without changing any pair."""
    error = GraphError("Cannot confirm the conversion of an intermediate quantity.")
    if not guards.permutation(list(pending), list(data)):
        raise error
    products = products or {}
    scoped = {}
    for key, row in data.items():
        fields = {"unit", "target", "scope"} if key in products else {"unit", "target"}
        if (not isinstance(row, dict) or row.keys() != fields
                or not all(isinstance(row[k], str) and row[k] in _SCALES for k in ("unit", "target"))):
            raise error
        if key in products:
            if row["scope"] not in ("step", "products"):
                raise error
            if row["scope"] == "products":
                scoped[key] = products[key]

    def fits(key, row):
        ref, (x, y) = pending[key]
        unit, target = row["unit"], row["target"]
        if key in scoped:
            # Recheck every output after resolving localized labels in _verify_measures.
            return equivalent(x, unit, y, target) and all(
                labels[k] not in _SCALES or labels[k] == target for k in scoped[key])
        return (equivalent(x, unit, y, target)
                and guards.ordered_rows([labels.get(ref, unit), labels.get(key, target)],
                                        [unit, target]))

    assignment = list(pending)
    moved = not all(fits(k, data[k]) for k in pending)
    if moved:
        if not allow_reorder or products:
            raise error
        assignment = []
        for key in pending:
            choices = [name for name, row in data.items() if fits(key, row)]
            if not guards.one_target(choices):
                raise error
            assignment.append(choices[0])
        if not guards.permutation(list(pending), assignment):
            raise error
    rows = {k: dict(step=pending[k][0], unit=data[name]["unit"], target=data[name]["target"])
            for k, name in zip(pending, assignment, strict=True)}
    for k, refs in scoped.items():
        rows[k]["products"] = refs
    return rows, moved


def _collapsed_scale(row, key, pending, labels):
    """Only a known target repeated in place of a uniquely defined input may be reread."""
    ref, (x, y) = pending[key]
    target = labels.get(key)
    if (not isinstance(row, dict) or row.keys() != {"unit", "target"}
            or not all(isinstance(v, str) and v in _SCALES for v in row.values())
            or target not in _SCALES or ref in labels or not _possible(x, y)
            or not guards.ordered_rows([row["unit"], row["target"]], [target, target])):
        return False
    return guards.one_target([u for u in _SCALES if equivalent(x, u, y, target)])


def _read_scales(keys, pending, labels, read, focus):
    data = read(keys, focus)
    for k in keys:
        if _collapsed_scale(data[k], k, pending, labels):
            # Do not infer the input from the ratio. Ask once, without
            # disclosing either unit. A separate reading must still agree.
            fresh = read([k], "The previous record repeated the output scale. Read the "
                         "input BEFORE the scale operation and the distinct output after it. "
                         "Return null if this is not a genuine scale conversion. ")
            _scale_bindings(fresh, {k: pending[k]}, labels, allow_reorder=False)
            data[k] = fresh[k]
    return data


def _output_symbols(labels, answers, source, request, complete):
    """Bind standardized codes to immutable display units at the requested positions."""
    from .confirmation import confirm
    error = GraphError("An exact output unit is required for combined conversions.")
    if not answers or not guards.selection(list(labels), list(answers)):
        raise error
    pending = {}
    for position, (key, label) in enumerate(labels.items(), 1):
        if key not in answers:
            continue
        value = answers[key]
        if _physical_label(label, value):
            continue
        # An incorrect registered code is a physical disagreement. A
        # literal copied into the code field is a different, typed error.
        if (not request or not complete or not isinstance(value, str)
                or not isinstance(label, str) or len(label) > 12 or not label.isprintable()
                or not guards.clarify_echo([label], [value], sorted(_SCALES), [])
                or not guards.quoted(source, label)):
            raise error
        pending[key] = position
    if not pending:
        return answers

    gap = Missing(instruction=(
        "Read the original problem alone. Count all requested numerical outputs in request "
        "order. Exclude intermediate values. At each indicated one-based output position, "
        "copy its exact unit or counting word from the request into literal. In symbol choose "
        "the standard code at exactly the same physical scale. A count uses ratio. Preserve "
        "the entire numerator, denominator and powers for a rate. Never put a localized "
        "word in symbol. Return null if a unit is unsupported, absent or ambiguous."))
    fields = dict(literal=dict(type="string", minLength=1, maxLength=12),
                  symbol=dict(type="string", enum=sorted(_SCALES)))
    gap.add(("count",), dict(type="integer", minimum=1, maximum=16))
    for position in pending.values():
        gap.add((str(position),), dict(type="object", additionalProperties=False,
                                     required=list(fields), properties=fields))

    def read():
        rows = gap.fill({}, request, complete, dict(request=source, positions=list(pending.values())))
        if type(rows["count"]) is not int or rows["count"] != len(labels):
            raise error
        facts = []
        for key, position in pending.items():
            row = rows[str(position)]
            if (not isinstance(row, dict) or row.keys() != fields.keys()
                    or not isinstance(row["literal"], str)
                    or not guards.ordered_rows([labels[key]], [row["literal"]])
                    or not _physical_label(labels[key], row["symbol"])):
                raise error
            facts.append((position, key, labels[key], row["symbol"]))
        return facts

    wanted = read()
    gap.instruction += " Recheck the requested object, unit and scale for each position."
    return confirm("output unit codes", answers, wanted, reread=read,
                   protected=lambda codes: [source, list(labels.items()),
                                            [(k, v) for k, v in codes.items() if k not in pending]],
                   revise=lambda codes: {**codes, **{k: unit for _, k, _, unit in wanted}},
                   project=lambda codes: [(pos, k, labels[k], codes[k]) for k, pos in pending.items()])


def _product_scopes(pending, args, labels, source, request, complete):
    """Only offer a common product scale if it can reach every final unit."""
    uses = {k: refs for k in pending if (refs := _product_uses(k, args["steps"], labels))}
    needed = dict.fromkeys(ref for refs in uses.values() for ref in refs if labels[ref] not in _SCALES)
    resolved = dict(labels)
    if needed:
        gap = Missing(instruction=(
            "Read the complete displayed output units at their original scale. For each "
            "give its exact standard symbol, including denominator and exponent. Use ratio "
            "for a count, never for a rate. Choose only a code from the supplied enum. "
            "A copied local counting word is not a code. Return null if the unit is ambiguous."))
        for ref in needed:
            gap.add((ref,), dict(type="string", enum=sorted(_SCALES)))
        answers = gap.fill({}, request, complete,
                           dict(request=source, outputUnits={k: labels[k] for k in needed}))
        resolved.update(_output_symbols(labels, answers, source, request, complete))
    scopes = {}
    for key, refs in uses.items():
        _, (x, y) = pending[key]
        targets = _TARGETS.get(Fraction(str(y)) / Fraction(str(x)), {})
        if guards.product_scale_allowed([resolved[k] for k in refs], sorted(targets)):
            scopes[key] = refs
    return scopes


def _conversion_facts(rows):
    """Equal-scale aliases preserve the physical reading, never the change of scope."""
    return [(key, row["step"], _SCALES[row["unit"]], _SCALES[row["target"]],
             row.get("products")) for key, row in rows.items()]


def _intermediate_scales(pending, args, source, request, complete, labels):
    """Confirm unlabelled conversions, then require dimensional propagation from the givens."""
    from .confirmation import same_facts
    error = GraphError("Cannot confirm the conversion of an intermediate quantity.")
    instruction = (
        "Determine whether each listed operation only converts a quantity to a different scale. "
        "An input like rN.left is the original left operand of that step. An input rN is the "
        "result of that earlier step. Return unit before conversion and target after "
        "conversion. Bind each reply to its step ID in conversions. The requested output "
        "order can differ from the order of evaluation. Use ratio for a dimensionless "
        "fraction and % for percent. Do not use a unit conversion to justify a count, "
        "formula constant, or a change in quantity. Return null if unsupported or uncertain. "
        "Do not compute any answers.")
    options = dict(type="string", enum=sorted(_SCALES))
    scope = dict(type="string", enum=["step", "products"])
    products = _product_scopes(pending, args, labels, source, request, complete)
    if products:
        instruction += (
            " For a record with productSteps, state the scope of the conversion. Choose step "
            "for a direct change in the intermediate's unit. Choose products when a common "
            "conversion factor is applied in advance to one input of every listed product. "
            "Then give the same unit BEFORE scaling each COMPLETE product, and target for "
            "each complete product AFTER scaling. This includes applying a scale change to a "
            "unitless ratio in advance of multiplying it by a measurement. Choose step if the "
            "input itself changes unit, independently of the products. In that case outputUnits "
            "on later steps can be different. For products the target must be the actual final "
            "unit of EVERY listed product. Check dimensions, not just numerical factors. "
            "Return null unless the same conversion covers every listed use.")
    # Use the output order for named quantities. Never renumber the graph.
    order = [k for k in labels if k in pending] + [k for k in pending if k not in labels]
    if not guards.permutation(list(pending), order):
        raise error

    def read(keys, focus):
        # Each enum gets a scalar slot. Only the host constructs the records
        # and binds their fields to step IDs. No model-supplied paths or keys.
        gap = Missing(instruction=focus + instruction + (
            " Return one string per requested field. Keep each input unit, target unit "
            "and any requested scope in its own value slot."))
        conversions = {}
        for key in keys:
            gap.add((key, "unit"), options)
            gap.add((key, "target"), options)
            conversions[key] = dict(input=pending[key][0], output=key)
            if key in products:
                gap.add((key, "scope"), scope)
                conversions[key]["productSteps"] = products[key]
        context = dict(request=source, steps=args["steps"], conversions=conversions,
                       outputUnits=labels)
        return gap.fill({k:{} for k in keys}, request, complete, context)

    def reading(keys, focus):
        return _read_scales(keys, pending, labels, read, focus)

    first, moved = _scale_bindings(reading(order, ""), pending, labels, allow_reorder=True,
                                    products=products)
    if not moved:
        data = reading(order, "Verify every physical dimension and the required final scale. ")
        second, moved = _scale_bindings(data, pending, labels, allow_reorder=True, products=products)
        if not same_facts(_conversion_facts(first), _conversion_facts(second)):
            raise error
    if moved:
        # A unique bijection permits clarification only. The reader sees
        # one conversion at a time and no proposed unit or earlier verdict.
        direct = {}
        for key in order:
            direct.update(reading([key], "Independently check only the indicated step. "))
        confirmed, _ = _scale_bindings(direct, pending, labels, allow_reorder=False)
        if not same_facts(_conversion_facts(first), _conversion_facts(confirmed)):
            raise error
        return confirmed
    return first


def _reciprocal_pairs(args, supplied):
    """Find a private two-step quotient containing an unexplained unit factor."""
    visible = [row["step"] for row in args["results"]]
    steps = {f"r{i}":s for i,s in enumerate(args["steps"], 1)}
    uses = {key: [] for key in steps}
    for key, step in steps.items():
        for side in ("left", "right"):
            if isinstance(step[side], str):
                uses[step[side]].append(key + "." + side)
    for prior, destinations in uses.items():
        if steps[prior]["kind"] not in ("multiply", "divide") or not guards.one_target(destinations):
            continue
        target, = destinations
        key, side = target.split(".")
        a, b = steps[prior], steps[key]
        if not guards.reciprocal_pair([a["kind"]], [b["kind"]], [prior], visible, destinations, [target]):
            continue
        if b["kind"] == "divide":
            if side != "left":
                continue
            mul, div = prior, key
        else:
            mul, div = key, prior
        denominator = steps[div]["right"]
        if (type(denominator) not in (float, int) or not denominator
                or abs(Fraction(str(denominator))) not in supplied):
            continue
        for place, other in (("left", "right"), ("right", "left")):
            factor, operand = steps[mul][place], steps[mul][other]
            if (type(factor) not in (float, int) or factor <= 1 or Fraction(str(factor)) in supplied
                    or not isinstance(operand, str) and abs(Fraction(str(operand))) not in supplied):
                continue
            symbols = [u for u,(family,_) in _SCALES.items()
                       if family == _SCALES["ratio"][0] and equivalent(factor, u, 1, "ratio")]
            if symbols:
                yield mul + "." + place, div + ".right", denominator, symbols


def _reciprocal_units(args, supplied, source, request, complete, evidence):
    """Bind an implicit unit factor to a uniquely attested dimensionless divisor."""
    from .confirmation import decimal_literals, same_facts
    pairs = list(_reciprocal_pairs(args, supplied))
    if not pairs:
        return {}
    gap = Missing(instruction=(
        "Read only the original task. List scaled dimensionless givens written with an "
        "explicit unit symbol, each as the exact number and unit in quote and its "
        "original symbol in unit. Preserve sign, spacing and scale. Do not derive "
        "numbers or supply unstated constants. Return [] if there are none."))
    fields = dict(quote=dict(type="string",maxLength=80), unit=dict(type="string",maxLength=12))
    gap.add(("givens",), dict(type="array",maxItems=16,items=dict(
        type="object",properties=fields,required=list(fields),additionalProperties=False)))
    error = GraphError("Could not verify the scale of the divisor.")
    magnitudes = [Fraction(n) for n in decimal_literals(source)]

    def reading():
        rows = gap.fill({}, request, complete, dict(request=source))["givens"]
        found = {}
        if not isinstance(rows, list) or len(rows) > 16:
            raise error
        for factor, key, raw, symbols in pairs:
            valid = [row for row in rows if source_amount(source, row, raw) and row["unit"] in symbols]
            if valid:
                if (len(valid) != 1 or magnitudes.count(abs(Fraction(str(raw)))) != 1
                        or factor in found or any(v["divisor"] == key for v in found.values())):
                    raise error
                found[factor] = dict(divisor=key, **valid[0])
        return found

    first = reading()
    if not first:
        return {}
    gap.instruction += " Check every scaled divisor against the exact original symbol."
    if not same_facts(first.items(), reading().items()):
        raise error
    evidence["divisorUnits"] = first
    return {field:row["unit"] for factor,row in first.items() for field in (factor,row["divisor"])}


def _reference_scale(step):
    ref, scale = step["left"], step["right"]
    if step["kind"] == "multiply" and isinstance(scale, str):
        ref, scale = scale, ref
    if (isinstance(ref, str) and step["kind"] in ("divide", "multiply")
            and type(scale) in (int, float) and scale > 0 and _possible(1, scale)):
        return ref, (1, scale) if step["kind"] == "multiply" else (scale, 1)


def _named_scales(args, supplied, source, request, complete, constants=()):
    """Resolve only the labels of potential conversions. Preserve the displayed text."""
    labels = {row["step"]: row["unit"] for row in args.get("results", [])}
    references, pending = {}, {}
    if not labels:
        return labels, references
    gaps = Missing(instruction=(
        "For each complete output unit label return its exact standard symbol using "
        "the original scale, dimension and denominator. Use ratio for a count. "
        "Never copy a localized label into the standard symbol field. Do not convert any quantity. "
        "Return null for an ambiguous, missing or unavailable unit."))
    for i, step in enumerate(args["steps"], 1):
        key = f"r{i}"
        if step["kind"] == "multiply" and any(key+"."+s in constants for s in ("left", "right")):
            continue
        pair = _reference_scale(step)
        if pair is None or any(type(v) in (int, float) and Fraction(str(v)) in supplied
                               for v in (step["left"], step["right"])):
            continue
        ref, _ = pair
        if (ref not in labels or key not in labels) and not request:
            continue
        table = references if ref in labels and key in labels else pending
        table[key] = pair
        for name in (ref, key):
            if request and labels.get(name) and labels[name] not in _SCALES and name not in gaps.fields:
                gaps.add((name,), dict(type="string", enum=sorted(_SCALES)))
    if gaps:
        fixed = gaps.fill({}, request, complete, dict(request=source, outputUnits=labels))
        labels.update(_output_symbols(labels, fixed, source, request, complete))
    checked = {key: dict(step=ref, unit=labels[ref], target=labels[key])
               for key, (ref, (x, y)) in references.items()
               if equivalent(x, labels[ref], y, labels[key])}
    if pending:
        checked.update(_intermediate_scales(pending, args, source, request, complete, labels))
    return labels, checked


def _disambiguate_conversions(disputed, source, request, complete):
    """Choose a source by its dimension, never by proximity or its position in the task."""
    candidates = sorted({n for values in disputed.values() for n in values})
    error = GraphError("Cannot establish a unique original measurement for the converted operand.")
    # The competing numbers can come from counts, written unit names or
    # standard symbols. Resolve every source independently before testing
    # any scale. A missing reading cannot silently remove an alternative.
    claims = {f"given{i}": (number, None) for i, number in enumerate(candidates)}
    first = _original_symbols(claims, source, request, complete)
    matches = {}
    for key, values in disputed.items():
        possible = []
        for i, number in enumerate(candidates):
            if number not in values:
                continue
            origin = first[f"given{i}"]["unit"]
            if any(equivalent(number, origin, values[number], target)
                   for target in _TARGETS[values[number] / number]):
                possible.append(number)
        if not guards.one_target(list(map(str, possible))):
            raise error
        number = possible[0]
        matches[key] = number, number, values[number]
    return matches


def additive_source(step, ref, implicit):
    """Return the operand preserved by a missing literal zero in a proved identity."""
    for side in ("left", "right"):
        if step[side] == 0 and f"{ref}.{side}" in implicit:
            other = rules.ADDITIVE_IDENTITIES.get((step["kind"], side))
            if other and step[other] != 0:
                return other


def _exponent(step, side):
    n = step[side]
    return type(n) is int and guards.factor_exponent([step["kind"]], [side], [str(n)])


def _structural_factors(steps, implicit):
    """Check eligibility before soliciting an independent product reading."""
    for i, step in enumerate(steps, 1):
        for side in ("left", "right"):
            if f"r{i}.{side}" not in implicit:
                continue
            kind, value = step["kind"], Fraction(str(step[side]))
            if not value and additive_source(step, f"r{i}", implicit):
                continue
            if _exponent(step, side):
                continue
            if kind == "divide" and side == "right" and value > 1:
                value = 1 / value
            elif kind != "multiply" or not 0 < value < 1:
                return False
            if not any(rules.unit_scale(value, q, 1, p) for p, q in rules.PRODUCT_LAWS.values()):
                return False
    return True


def _sum_projection(args, supplied):
    """Expand only additive references to independently named answers.

    Internal steps and result references are backward IDs. A scale change,
    subtraction, unknown operand or unlabelled leaf cannot supply an addend.
    """
    outputs = {row["step"]: f"q{i}" for i, row in enumerate(args["results"], 1)}
    terms, candidates = {}, {}
    for i, step in enumerate(args["steps"], 1):
        ref = f"r{i}"
        left, right = step["left"], step["right"]
        if ref in outputs:
            if step["kind"] == "multiply":
                if isinstance(right, str):
                    left, right = right, left
                    side = "left"
                else:
                    side = "right"
                if (type(right) in (int, float) and 2 <= right <= guards.PRODUCT_LIMIT
                        and int(right) == right and right not in supplied and left in terms
                        and not _possible(1, right)):
                    right = int(right)
                    items = terms[left] * right
                    if len(items) <= guards.PRODUCT_LIMIT and guards.branching(items):
                        candidates[ref] = (f"{ref}.{side}", right, sorted(items))
            terms[ref] = [outputs[ref]]
        elif step["kind"] == "add" and left in terms and right in terms:
            items = terms[left] + terms[right]
            if len(items) <= guards.PRODUCT_LIMIT:
                terms[ref] = items
    return outputs, candidates


def _sum_multipliers(args, supplied, source, request, complete, evidence):
    """Check multiplicity without sending the proposed operations, labels or values."""
    outputs, candidates = _sum_projection(args, supplied)
    if not candidates:
        return {}
    names = list(outputs.values())
    error = GraphError("The implicit multiplier needs an independently confirmed sum of named quantities.")
    gap = Missing(instruction=(
        "Read the question alone. Number the requested numerical answers q1, q2, ... in request "
        "order, one ID per quantity even if several are requested together. For each indicated "
        "answer, can it be written exactly as a sum of OTHER requested answers? List their IDs "
        "as individual addends. List each occurrence, including all repeated occurrences from "
        "the defining relation. Do not include conversion factors, arithmetic, values or the "
        "answer itself. Use null if there is no such sum, the relation is ambiguous or the "
        "units do not agree."))
    for ref in candidates:
        gap.add((outputs[ref],), dict(type="array", minItems=2, maxItems=guards.PRODUCT_LIMIT,
                                      items=dict(type="string", enum=names)))

    def read():
        reply = gap.fill({}, request, complete, dict(request=source, answerIDs=names))
        rows = {}
        for ref in candidates:
            row = reply[outputs[ref]]
            if (not isinstance(row, list) or not 2 <= len(row) <= guards.PRODUCT_LIMIT
                    or not all(isinstance(v, str) and v in names for v in row)):
                raise error
            rows[ref] = sorted(row)
        return rows

    first = read()
    gap.instruction += " Verify the contribution of each separate part and its multiplicity."
    second = read()
    constants = {}
    for ref, (key, count, terms) in candidates.items():
        kind = args["steps"][int(ref[1:])-1]["kind"]
        if not guards.repeated_terms([kind], [str(count)], names, first[ref], second[ref], terms):
            raise error
        constants[key] = "ratio"
    evidence["repeatedTerms"] = first
    return constants


def arithmetic_units(args, source, request, complete, *, lesson, established=None, evidence=None):
    """Bind each unsupplied scale factor to its own verified conversion."""
    from .confirmation import decimal_literals
    unit = unit_symbol(args.get("unit"))
    if not lesson and (not request or unit not in rules.WORKSHEET_SCALES):
        return {}
    supplied = {Fraction(v) for v in decimal_literals(source)}
    # A grouped integer is only a candidate. It still needs a signed, whole
    # quantity quote and a dimension check, even without a scale change.
    grouped = set()
    if request and args.get("results"):
        for step in args["steps"]:
            for value in (step["left"], step["right"]):
                if (type(value) is int and abs(value) >= 1000 and abs(value) not in supplied
                        and guards.quoted(source, format(value, ","))):
                    grouped.add(abs(Fraction(value)))
    supplied.update(grouped)
    # A derived population size can coincide with a registered scale.
    # Resolve the dimensionless relationship before proposing conversions.
    if (request and complete and lesson and evidence is not None and args.get("results") and not grouped
            and any(type(v) is int and abs(v) not in supplied
                    for step in args["steps"] for v in (step["left"], step["right"]))):
        from .sampling_review import verify_sampling
        sampling = verify_sampling(args, source, request, complete)
        if sampling:
            evidence["sampling"] = sampling
            return {}
    constants = {}
    if request and complete and lesson and evidence is not None and args.get("results"):
        constants = _reciprocal_units(args, supplied, source, request, complete, evidence)
        constants.update(_sum_multipliers(args, supplied, source, request, complete, evidence))
    by_step, references = _named_scales(args, supplied, source, request, complete, constants)
    pending, missing, implicit, disputed = {}, set(), set(), {}
    for i, step in enumerate(args["steps"], 1):
        key = f"r{i}"
        if key in references:
            continue
        used = {abs(Fraction(str(step[side]))) for side in ("left", "right")
                if type(step[side]) in (int, float) and key+"."+side not in constants}
        if guards.selection(sorted(map(str, supplied)), sorted(map(str, used))):
            continue
        candidate = _scale_step(step, supplied) if request and (unit or by_step) else None
        if candidate:
            pending[f"r{i}"] = candidate
            continue
        for side in ("left", "right"):
            if type(step[side]) not in (int, float) or key + "." + side in constants:
                continue
            value = Fraction(str(step[side]))
            if abs(value) in supplied:
                continue
            # A repetition count can coincide numerically with a scaled given.
            # Only a verified product reading can supply an implicit exponent.
            exponent = _exponent(step, side)
            converted = None
            if request and (unit or by_step) and not exponent:
                converted = _converted_operand(value, supplied)
            if converted:
                pending[f"r{i}.{side}"] = converted
            elif lesson:
                if request and by_step and evidence is not None and not exponent:
                    options = {n if value > 0 else -n: value for n in supplied if _possible(n, abs(value))}
                    if len(options) > 1:
                        disputed[f"{key}.{side}"] = options
                        continue
                role = ("divisor" if step["kind"] == "divide" and side == "right" else
                        "factor" if step["kind"] == "multiply" else "amount")
                missing.add((role, value))
                implicit.add(f"{key}.{side}")
    if disputed:
        pending.update(_disambiguate_conversions(disputed, source, request, complete))
        evidence["disambiguatedOperands"] = list(disputed)
    if (missing and request and complete and by_step and evidence is not None
            and all(s["kind"] in ("multiply", "divide", "power", "add", "subtract")
                    for s in args["steps"])
            and _structural_factors(args["steps"], implicit)):
        from .product_review import confirm_products
        evidence["productReadings"] = confirm_products(args, pending, references, implicit,
                                                       source, request, complete)
        constants.update(dict.fromkeys(implicit, "ratio"))
    elif missing:
        words = _written_operands(source, missing, request, complete)
        if evidence is not None:
            evidence["numberReadings"] = words

    def finish(reply, *, check):
        if established and any(reply.get(k) != v for k, v in established.items()):
            raise GraphError("The continued calculation changed a confirmed conversion.")
        if check:
            _verify_measures(args, reply, source, request, complete, by_step, constants)
        return reply

    if not pending:
        check = grouped or constants or any(k not in by_step or row["step"] not in by_step
                                             for k, row in references.items())
        return finish(references, check=check)
    # A literal can carry a conversion for subsequent products just as an
    # earlier reference can. Keep the source operand as an independent leaf.
    applied = {}
    if by_step and request and complete:
        for key, (raw, x, y) in pending.items():
            previous = (established or {}).get(key)
            if ("." in key or isinstance(previous, dict) and "quote" in previous
                    or not _product_uses(key, args["steps"], by_step)):
                continue
            step = args["steps"][int(key[1:])-1]
            side = "left" if step["left"] == raw else "right"
            applied[key] = (key + "." + side, (x, y))
    if applied:
        references.update(_intermediate_scales(applied, args, source, request, complete, by_step))
        for key in applied:
            del pending[key]
    gaps = Missing(instruction="Check the units of the listed fields. Steps are numbered r1, r2 and "
                   "so on. For rN copy the given with the specified source number, never the scale "
                   "factor. Identify its unit AFTER the step. For rN.left or rN.right the named "
                   "operand was already converted BEFORE "
                   "the operation. Identify the given and its unit at that operand, independently "
                   "of the step's result. Copy the signed decimal AND the complete original unit "
                   "together as a single verbatim string in quote. A number by itself is invalid. "
                   "In unit give the standard symbol for the original unit at the identical scale. "
                   "Keep local spellings in quote. In target use the NEW unit after scaling. "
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
        context = dict(request=source, steps=args["steps"], resultUnit=by_step or unit)
        if reply:
            context["establishedConversions"] = reply
        fresh = gaps.fill({}, request, complete, context, confirm_record=True)
        values = {key:pending[key][0] for key in fresh}
        reply.update(complete_amount_quotes(fresh, values, source, request, complete))
    localized = {}
    for key, (raw, _, _) in pending.items():
        row = reply[key]
        if (not isinstance(row, dict) or row.keys() != {"quote", "unit", "target"}
                or not all(isinstance(v, str) for v in row.values())):
            raise GraphError("Expected a complete conversion for " + key + ".")
        witness = dict(quote=row["quote"], unit=row["unit"])
        if not source_amount(source, witness, raw):
            if not request or not complete:
                raise GraphError("Cannot confirm a localized conversion without a source reading.")
            localized[key] = raw, witness
    if localized:
        confirmed = _original_symbols(localized, source, request, complete)
        for key, item in confirmed.items():
            reply[key] = dict(reply[key], unit=item["unit"], quote=item["quote"])
    for key, (_, x, y) in pending.items():
        row = reply[key]
        target = row["target"]
        if (not equivalent(x, row["unit"], y, target)
                or (key in by_step and not guards.ordered_rows([target], [by_step[key]]))
                or (not by_step and key == f"r{len(args['steps'])}" and not guards.ordered_rows([target], [unit]))):
            raise GraphError("Could not verify the conversion direction or source unit for " + key + ".")
    reply.update(references)
    return finish(reply, check=len(args["steps"]) > 1)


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


def _combined_measure(kind, left, right):
    combine = rules.ARITHMETIC["add" if kind == "multiply" else "subtract"]
    powers = [combine(a, b) for a,b in zip(left[0], right[0], strict=True)]
    return powers, rules.ARITHMETIC[kind](left[1], right[1])


# The reader selects a physical quantity, never arbitrary caption text. The
# first field is its dimension family in Geometry.worksheetScales.
_RATE_SUBJECTS = {
    "velocity": ("speed", "速度"), "speed": ("speed", "速率"),
    "data": ("information", "数据量"), "energy": ("energy", "能量"),
    "displacement": ("length", "位移"), "distance": ("length", "路程"),
    "length": ("length", "长度"), "volume": ("volume", "体积"),
    "mass": ("mass", "质量"), "force": ("force", "力"),
    "temperature": ("temperature interval", "温度"), "pressure": ("pressure", "压强"),
    "amount of substance": ("amount", "物质的量"), "time": ("time", "时间"),
}


def rate_explanation(args, source, request, complete, evidence):
    """Bind an explicitly requested interpretation to a quotient of registered units."""
    from .confirmation import same_facts
    unit = unit_symbol(args.get("unit"))
    if (args.get("format", "working") != "working" or unit not in _SCALES
            or _SCALES[unit][0] == "dimensionless" or args["steps"][-1]["kind"] != "divide"):
        return None
    symbols = [k for k,(family,_) in _SCALES.items() if family != "dimensionless"]
    fields = dict(subject=dict(type="string", enum=list(_RATE_SUBJECTS)),
                  language=dict(type="string", enum=["zh", "en"]),
                  numerator=dict(type="string", enum=symbols),
                  denominator=dict(type="string", enum=symbols),
                  relation=dict(type="string", enum=["change", "amount"]))
    spec = dict(type="object", properties=fields, required=list(fields), additionalProperties=False)
    gap = Missing(instruction=(
        "Read only the original task. Return [] unless it explicitly requests a verbal explanation "
        "of the meaning of one numerical rate or quantity per unit. A request to show steps alone "
        "is not a request for an interpretation. Otherwise give one record in an array. Choose the "
        "physical subject from the defined options even if implicit. Use velocity for a signed "
        "component of motion. Select the requested answer language or the question's language. "
        "Give the numerator and denominator unit symbols whose quotient has exactly the requested "
        "scale. For a rate of change use relation change and name the underlying changing quantity "
        "in its own units. For an amount per unit use amount. Never supply an answer, a numerical "
        "value or a derived token. Return null if uncertain."))
    gap.add(("meaning",), dict(type="array", maxItems=1, items=spec))

    def project(row):
        if (not isinstance(row, dict) or row.keys() != fields.keys()
                or not all(isinstance(x, str) and x.isprintable() for x in row.values())):
            raise GraphError("Expected a complete rate interpretation.")
        row = dict(row, numerator=unit_symbol(row["numerator"]), denominator=unit_symbol(row["denominator"]))
        if (row["subject"] not in _RATE_SUBJECTS
                or not guards.selection(["en", "zh"], [row["language"]])
                or not guards.selection(["change", "amount"], [row["relation"]])
                or any(k not in symbols for k in (row["numerator"], row["denominator"]))):
            raise GraphError("The rate needs a source quantity and two registered units.")
        # Compare the coherent dimensions and scale, independently of the numerical value.
        measure = _combined_measure("divide", _measure(row["numerator"]), _measure(row["denominator"]))
        if (not guards.ordered_rows([_RATE_SUBJECTS[row["subject"]][0]], [_SCALES[row["numerator"]][0]])
                or not _same_measure(measure, _measure(unit))):
            raise GraphError("The rate sentence would change the result dimension or scale.")
        return row

    def reading():
        return gap.optional_record(request, complete, dict(request=source), project, trace=evidence)

    first = reading()
    if first is None:
        return None
    gap.instruction += " Verify the changing or measured quantity and the direction of the ratio."
    if not same_facts([first], [reading()]):
        raise GraphError("Independent readings disagree on the rate interpretation.")
    evidence["rateMeaning"] = first
    return first


def rate_sentence(reading, value):
    """The only numerical slot comes from the calculator, including its original sign."""
    subject, top, bottom = (reading[k] for k in ("subject", "numerator", "denominator"))
    interval = {"ms": ("millisecond", "毫秒"), "s": ("second", "秒"),
                "min": ("minute", "分钟"), "h": ("hour", "小时")}.get(bottom, (bottom, bottom))
    if reading["language"] == "zh":
        name = _RATE_SUBJECTS[subject][1]
        if reading["relation"] == "change":
            return f"{name}平均每{interval[1]}变化 {value} {top}。"
        return f"每{interval[1]}对应的{name}为 {value} {top}。"
    if reading["relation"] == "change":
        return f"{subject.capitalize()} changes by {value} {top} per {interval[0]} on average."
    return f"The {subject} per {interval[0]} is {value} {top}."


def check_measures(steps, units, result_unit, *, conversions=None, implicit=()):
    """Propagate exact unit exponents and scales along validated tool references."""
    expected = result_unit if isinstance(result_unit, dict) else {f"r{len(steps)}": result_unit}
    results, deferred = {}, {}
    for i, step in enumerate(steps, 1):
        key = f"r{i}"
        if key in units:  # A separately proved scale change.
            row = (conversions or {}).get(key, {})
            ref = row.get("step")
            if ref in (key + ".left", key + ".right"):
                # Reproject the chosen source operand as a reference. The
                # original step must still scale it in the confirmed direction.
                side = ref.partition(".")[2]
                pair = _reference_scale(dict(step, **{side: ref}))
                if type(step[side]) not in (int, float) or ref not in units:
                    raise GraphError("A literal conversion needs its original measurement.")
                results[ref] = _measure(units[ref])
            else:
                pair = _reference_scale(step) if ref is not None else None
            if ref is not None and (pair is None or pair[0] != ref or units[key] != row["target"]
                                    or not equivalent(pair[1][0], row["unit"], pair[1][1], row["target"])):
                raise GraphError("The conversion must preserve its source and direction.")
            if "products" in row:
                ref, uses = row["step"], _product_uses(key, steps, expected)
                # Keep the original measure until the complete product. Never
                # apply a conversion twice or allow one branch to omit it.
                if (not uses or not guards.ordered_rows(uses, row["products"]) or ref not in results
                        or any(k in deferred or k in units for k in uses)):
                    raise GraphError("The scale must apply once to every named product.")
                results[key] = results[ref]
                deferred.update(dict.fromkeys(uses, row))
                continue
            if "step" in row:
                ref = row["step"]
                if ref not in results or not _same_measure(results[ref], _measure(row["unit"])):
                    raise GraphError("The input dimension or scale disagrees with " + ref + ".")
            results[key] = _measure(units[key])
            continue

        def operand(side):
            ref = step[side]
            return results[ref] if isinstance(ref, str) else _measure(units[f"{key}.{side}"])

        # A scale with an offset can contribute a difference, never a
        # multiplicative operand. Both inputs must share the same origin and tick.
        left_point = _COORDINATES.get(units.get(key + ".left"))
        right_point = _COORDINATES.get(units.get(key + ".right"))
        if left_point or right_point:
            if (not guards.coordinate_difference([step["kind"]],
                    [left_point[0]] if left_point else [], [right_point[0]] if right_point else [])
                    or not guards.ordered_rows([left_point[1]], [right_point[1]])):
                raise GraphError("Subtract readings on the same scale to obtain a difference.")
            results[key] = _measure(left_point[1])
            continue
        preserved = additive_source(step, key, implicit)
        if preserved:
            results[key] = operand(preserved)
            continue
        left, right = operand("left"), operand("right")
        kind = step["kind"]
        if kind in ("add", "subtract"):
            if not _same_measure(left, right):
                raise GraphError("Use a common unit for both operands of " + key + ".")
            results[key] = left
        elif kind in ("multiply", "divide"):
            results[key] = _combined_measure(kind, left, right)
            if key in deferred:
                row = deferred[key]
                if not _same_measure(results[key], _measure(row["unit"])):
                    raise GraphError("The unscaled product disagrees with the conversion for " + key + ".")
                results[key] = _measure(row["target"])
        elif kind == "percent":
            if not _same_measure(left, _measure("%")):
                raise GraphError("The percent operation needs a percentage on the left.")
            results[key] = right
        elif kind == "power":
            n = step["right"]
            if type(n) is not int or not _same_measure(right, _measure("ratio")):
                raise GraphError("Use a dimensionless integer exponent.")
            scale = rules.ARITHMETIC["power"](left[1], Fraction(n))
            if max(scale.numerator.bit_length(), scale.denominator.bit_length()) > 512:
                raise GraphError("The compound scale is too large.")
            results[key] = [rules.ARITHMETIC["multiply"](k, n) for k in left[0]], scale
        else:
            raise GraphError("This operation cannot establish a compound unit after conversion.")
    for ref, unit in expected.items():
        if (ref not in results or unit not in _SCALES
                or not _same_measure(results[ref], _measure(unit))):
            raise GraphError("The combined input units do not produce the requested dimension and scale.")


def _compatible_excerpt(old, new, source):
    """Confirm a missing excerpt without crossing a quantity or changing its symbol."""
    quote, unit = old["quote"], old["unit"]
    if not (isinstance(quote, str) and quote and isinstance(unit, str) and unit
            and isinstance(new["quote"], str) and isinstance(new["unit"], str)):
        return False
    # A real source span cannot be replaced by a different occurrence.
    # For an invalid quotation the two blind readings must re-establish the
    # complete literal, including sign, following unit and exact scale.
    if not new["quote"].startswith(quote):
        if guards.quoted(source, quote) or unit != new["unit"]:
            return False
        if quote[:1] in "+-−" or new["quote"][:1] in "+-−":
            return False
    from .confirmation import decimal_literals
    if not guards.ordered_rows(list(decimal_literals(quote)), list(decimal_literals(new["quote"]))):
        return False
    if unit in _SCALES:
        return equivalent(1, unit, 1, new["unit"])
    return guards.quoted(new["suffix"], unit)


def _decimal_excerpt(source, old, row, raw):
    """Restore insignificant trailing zeros only in a missing quote, at the same signed scale."""
    before, after, unit = old["quote"], row["quote"], row["unit"]
    if not (isinstance(unit, str) and unit == old["unit"] == row["suffix"] and unit in _SCALES
            and isinstance(before, str) and before.endswith(unit) and not guards.quoted(source, before)
            and _literal_amount(before.removesuffix(unit).rstrip()) == Fraction(str(raw))
            and source_amount(source, dict(quote=after, unit=unit), raw)):
        return False

    def canonical(quote):
        number = quote.removesuffix(unit).rstrip()
        return number.rstrip("0").removesuffix(".") if "." in number else number

    return guards.ordered_rows([canonical(before)], [canonical(after)])


def _measured_prefix(old, row, source, raw):
    """Check a boundary selected by the reader, never search for a unit in the task."""
    full, before = old["quote"], old["unit"]
    short, suffix, unit = row["quote"], row["suffix"], row["unit"]
    if not (all(isinstance(x, str) for x in (full, before, short, suffix, unit))
            and len(full) <= 80 and full.isprintable() and short.endswith(suffix)
            and unit in _SCALES and (suffix not in _INPUT_UNITS or suffix == unit)):
        return False
    tail = full[len(short):]
    if not (tail.strip() and all(c.isalpha() or c.isspace() for c in tail)
            and guards.measured_prefix(source, full, short.removesuffix(suffix), suffix,
                                       tail, before, unit)):
        return False
    return source_amount(source, dict(quote=short, unit=unit), raw,
                         verified_suffix=None if suffix == unit else suffix)


def _unit_boundary(row, source):
    """Keep the exact quote. Its separator may also occur in the unit field."""
    suffix, quote = row["suffix"], row["quote"]
    if not isinstance(suffix, str) or not suffix.startswith(" "):
        return row
    unit = suffix.lstrip(" ")
    if not (isinstance(quote, str) and len(quote) <= 80 and quote.endswith(suffix)
            and guards.quoted(source, quote) and guards.space_omission(suffix, unit)):
        raise GraphError("The unit separator must belong to the quoted measurement.")
    return dict(row, suffix=unit)


def _count_bridge(source, left, right, raw):
    """Only a single connecting word can join consecutive separately grounded counts."""
    if not left or not right or source.count(left) != 1 or source.count(right) != 1:
        return None
    bridge, match, _ = source.partition(left)[2].partition(right)
    if (match and bridge.strip().isalpha() and len(bridge) <= 32
            and _bare_ratio(source, left, raw, continuation=bridge + right)):
        return left + bridge + right


def _count_phrases(rows, bare, source, request, complete):
    """Bind a bare list item to the next explicitly counted object, in source order."""
    if not bare:
        return
    error = GraphError("The count needs a confirmed list connection to another count.")
    candidates = {}
    for key, raw in bare.items():
        left = rows[key]["quote"]
        if not isinstance(left, str) or not left or source.count(left) != 1:
            raise error
        for other, row in rows.items():
            right = row["quote"]
            if key == other or not row["suffix"] or row["unit"] != "ratio":
                continue
            phrase = _count_bridge(source, left, right, raw)
            if phrase:
                if key in candidates:
                    raise error
                candidates[key] = other, phrase
        if key not in candidates:
            raise error

    gap = Missing(instruction=(
        "For each given number, is it a separate count in a list with a single joining "
        "word followed immediately by another count of the same objects? Only then copy "
        "the entire continuous phrase with BOTH numbers. Start with this number, include the linking word "
        "and the next number through its counted noun. Return null for a unit of measure, "
        "a comparison, a different object, an operation, a missing noun or any uncertainty."))
    for key in bare:
        gap.add((key,), dict(type="string", minLength=len(rows[key]["quote"])+3, maxLength=192,
                             description="Exact phrase with two counts, one connector and the counted noun."))

    def read():
        reply = gap.fill({}, request, complete,
                         dict(request=source, givens={k: rows[k]["quote"] for k in bare}))
        if not all(isinstance(reply[k], str) and guards.quoted(source, reply[k]) for k in bare):
            raise error
        return reply

    first = read()
    gap.instruction += " Independently check that no physical unit or intervening fact was skipped."
    second = read()
    for key, (other, phrase) in candidates.items():
        if not guards.linked_counts([key, other], [rows[key]["unit"], rows[other]["unit"]],
                                    [first[key]], [second[key]], [phrase]):
            raise error


def _original_symbols(uncertain, source, request, complete):
    """Read the source twice. A previous claim binds its original spelling and scale."""
    from ..subjects.calculations import display
    from .confirmation import same_facts
    error = GraphError("Could not confirm the original quantity and unit.")
    gap = Missing(instruction=(
        "Identify the listed givens from the source. Return quote containing the exact "
        "number and complete unit as written, suffix containing just that verbatim "
        "unit, and unit containing the corresponding standard symbol at identical scale. "
        "For measurements END quote at the last character of suffix. Include all factors, "
        "powers and denominators. Exclude any following material name even when adjacent. "
        "For a count include the complete noun phrase in suffix, including any modifiers "
        "between the number and noun, and use symbol ratio. For a number in a list of "
        "counts with no adjacent noun, a ratio component or another unitless scalar, "
        "copy only that number, with empty suffix and symbol ratio. Never borrow a "
        "unit or noun from elsewhere. Check each list element separately. If the final "
        "number is followed by a classifier or counted noun, copy that number together "
        "with the complete counted phrase even if all preceding numbers are bare. "
        "For events per second use Hz, for bytes per item use B. Never convert the "
        "number. Return null for missing or ambiguous quantities."))
    fields = dict(quote=dict(type="string"), suffix=dict(type="string"),
                  unit=dict(type="string", enum=sorted(_SCALES)))
    for key in uncertain:
        gap.add((key,), dict(type="object", additionalProperties=False, properties=fields,
                            required=list(fields)))

    def reading():
        values = {k:display(raw) if isinstance(raw, Fraction) else raw for k,(raw,_) in uncertain.items()}
        reply = gap.fill({}, request, complete, dict(request=source, givens=values),
                         confirm_record=True)
        bare = {}
        for k, (raw, old) in uncertain.items():
            row = reply[k]
            if not isinstance(row, dict) or row.keys() != fields.keys():
                raise error
            row = reply[k] = _unit_boundary(row, source)
            suffix = row["suffix"]
            if not all(isinstance(v, str) for v in row.values()) or row["unit"] not in _SCALES:
                raise error
            claim = dict(quote=row["quote"], unit=row["unit"])
            if old is not None and (_measured_prefix(old, row, source, raw)
                                    or _decimal_excerpt(source, old, row, raw)):
                continue
            if not suffix:
                if row["unit"] != "ratio" or old is not None and old != claim:
                    raise error
                if not _bare_ratio(source, row["quote"], raw):
                    bare[k] = raw
                continue
            if suffix in _INPUT_UNITS:
                if suffix != row["unit"] or old is not None and old != claim:
                    raise error
            elif old is not None and not _compatible_excerpt(old, row, source):
                raise error
            if not source_amount(source, claim, raw, verified_suffix=suffix):
                raise error
        return reply, bare

    def facts(rows):
        # The original spelling is immutable. Different standard symbols
        # can denote the same coherent dimension and exact scale.
        return [(k, row["quote"], row["suffix"], _SCALES[row["unit"]]) for k, row in rows.items()]

    first, bare = reading()
    gap.instruction += " Recheck the entire unit including denominator and exact scale."
    second, follow = reading()
    if bare != follow or not same_facts(facts(first), facts(second)):
        raise error
    _count_phrases(first, bare, source, request, complete)
    return first


def _coordinate_units(rows, values, source, request, complete):
    """Distinguish readings from intervals without showing proposed operations."""
    from .confirmation import same_facts
    error = GraphError("Could not verify a scale reading or temperature difference.")
    gap = Missing(instruction=(
        "Read the original quantities in context. Copy each full signed measurement "
        "with its original spacing and exact unit symbol. Classify the quantity itself "
        "as point for a reading on a scale or interval for a stated change or difference. "
        "Initial and final readings are points even if the task asks for their difference. "
        "Never convert a reading or infer an unstated value. Return null if uncertain."))
    fields = dict(quote=dict(type="string", maxLength=80),
                  unit=dict(type="string", enum=sorted(_COORDINATES)),
                  role=dict(type="string", enum=["point", "interval"]))
    givens = {}
    for key, row in rows.items():
        if not source_amount(source, row, values[key], verified_suffix=row["unit"], coordinate=True):
            raise error
        givens[key] = values[key]
        gap.add((key,), dict(type="object", required=list(fields), properties=fields,
                            additionalProperties=False))

    def reading():
        fresh = gap.fill({}, request, complete, dict(request=source, givens=givens),
                         confirm_record=True)
        fresh = complete_amount_quotes(fresh, givens, source, request, complete)
        for key, old in rows.items():
            row = fresh[key]
            if (not isinstance(row, dict) or row.keys() != fields.keys()
                    or row["role"] not in ("point", "interval")
                    or not same_facts(old.items(), ((k, row[k]) for k in old))):
                raise error
        return fresh

    first = reading()
    gap.instruction += " Verify each quantity's role, sign and original scale again."
    if not same_facts(first.items(), reading().items()):
        raise error
    return {k: row["unit"] if row["role"] == "point" else _COORDINATES[row["unit"]][1]
            for k, row in first.items()}


def _verify_measures(args, conversions, source, request, complete, named=None, constants=None):
    """Bind each remaining literal to a source unit without revealing intermediate answers."""
    units = {key: row["target"] for key,row in conversions.items()}
    units.update(constants or {})
    result = unit_symbol(args.get("unit"))
    named = dict(named or {})
    gaps = Missing(instruction=(
        "Identify each listed ORIGINAL given in the task. For each one return its exact unit "
        "symbol including the denominator. Preserve a Celsius scale as written, including "
        "in compound units. Never convert an offset scale to an absolute one. "
        "In quote copy only the signed number AND full unit "
        "together, with the original spacing. Do not convert it. For a result symbol, translate the stated "
        "output label exactly without changing its scale. Keep localized unit spellings in quote "
        "and standard symbols in unit. End a measurement quote at its full unit, before the "
        "name of the material measured. Copy all trailing zeros in the ORIGINAL decimal, "
        "even when the numeric operand omits them. Use ratio for counts. For a count include every "
        "word from the number through its object noun in quote, including adjectives. "
        "For a count in a list without an adjacent noun or a dimensionless scalar including "
        "a component of a written ratio, quote just its number with unit ratio. Keep the "
        "full counted phrase on any list element followed by a noun or classifier. Do not infer "
        "a unit from a later list element. For a count per area use 1/ followed by its area unit. "
        "Use Hz for events per second, B for bytes per item. Keep thousands separators in quotes. "
        "Return null for unsupported or ambiguous units."))
    values = {}
    for i, step in enumerate(args["steps"], 1):
        output = f"r{i}"
        for side in ("left", "right"):
            value, key = step[side], f"{output}.{side}"
            if output in units and conversions.get(output, {}).get("step") != key:
                continue
            if type(value) in (int, float) and key not in units:
                values[key] = value
                fields = dict(quote=dict(type="string", description=f"Copy {value} with any written unit."),
                              unit=dict(type="string", enum=sorted(_INPUT_UNITS),
                                        description="Exact symbol at original scale, ratio for a count."))
                gaps.add((key,), dict(type="object", required=list(fields), properties=fields,
                                      additionalProperties=False))
    if not named and result not in _SCALES:
        gaps.add(("result",), dict(type="string", enum=sorted(_SCALES)))
    labels = {k:v for k,v in named.items() if v not in _SCALES}
    for key in labels:
        gaps.add((key,), dict(type="string", enum=sorted(_SCALES),
                              description="Exact symbol of the output label, ratio for counts."))
    if gaps:
        reply = gaps.fill({}, request, complete, dict(request=source, operands=values,
                                                       resultLabel=labels or result), confirm_record=True)
        if labels:
            named.update(_output_symbols(named, {k: reply[k] for k in labels}, source, request, complete))
        amounts = {k:v for k,v in values.items()
                   if not (isinstance(reply[k], dict) and reply[k].get("unit") == "ratio")}
        reply = complete_amount_quotes(reply, amounts, source, request, complete)
        uncertain, coordinates = {}, {}
        for key, value in values.items():
            row = reply[key]
            if (isinstance(row, dict) and isinstance(row.get("unit"), str)
                    and row["unit"] in _COORDINATES):
                coordinates[key] = row
            elif source_amount(source, row, value, context=True):
                units[key] = row["unit"]
            elif isinstance(row, dict) and row.keys() == {"quote", "unit"}:
                uncertain[key] = value, row
            else:
                raise GraphError("Could not establish the original units of " + key + ".")
        if coordinates:
            units.update(_coordinate_units(coordinates, values, source, request, complete))
        if uncertain:
            confirmed = _original_symbols(uncertain, source, request, complete)
            units.update({k:row["unit"] for k, row in confirmed.items()})
        if "result" in reply:
            result = _output_symbols({"result": args.get("unit", "")}, {"result": reply["result"]},
                                     source, request, complete)["result"]
    check_measures(args["steps"], units, named or result, conversions=conversions, implicit=constants or ())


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


def _physical_label(label, symbol):
    """A model may translate a label, never change an explicit scale or power."""
    if not isinstance(label, str) or not isinstance(symbol, str) or symbol not in _SCALES:
        return False
    direct = unit_symbol(label)
    if direct in _SCALES:
        return equivalent(1, direct, 1, symbol)
    head, slash, tail = label.partition("/")
    if not slash:
        return True
    numerator, denominator = unit_symbol(head.strip()), unit_symbol(tail.strip())
    top, _, bottom = symbol.partition("/")
    if top == "1":
        # The source noun may be localized. The registered denominator
        # and any explicitly physical numerator remain binding.
        return (bool(numerator) and equivalent(1, denominator, 1, bottom)
                and (numerator not in _SCALES or equivalent(1, numerator, 1, "ratio")))
    if denominator not in _SCALES:
        return True
    if numerator in _SCALES:
        return _same_measure(_combined_measure("divide", _measure(numerator), _measure(denominator)),
                             _measure(symbol))
    if bottom in _SCALES:
        return equivalent(1, denominator, 1, bottom)
    # A counted item over a known unit must reconstruct a count.
    return _same_measure(_combined_measure("multiply", _measure(symbol), _measure(denominator)),
                         _measure("ratio"))


def _preserves_count_unit(original, shown, symbol):
    """A reciprocal scale alone cannot authorize dropping an explicit counted item."""
    noun, slash, _ = original.partition("/")
    noun = noun.strip()
    if not symbol:
        return (not slash and "/" not in shown and unit_symbol(original) not in _SCALES
                and unit_symbol(shown) not in _SCALES)
    if not _physical_label(original, symbol) or not _physical_label(shown, symbol):
        return False
    return (not slash or not symbol.startswith("1/") or noun == "1"
            or guards.quoted(shown, noun))


def _requested_units(rows, source, request, complete):
    """Both readers see only the original task and output count."""
    error = GraphError("Could not independently verify equivalent result units.")
    fields = dict(unit=dict(type="string", minLength=1, maxLength=12),
                  symbol=dict(type="string", enum=["", *sorted(_SCALES)]))
    schema = dict(type="array", minItems=len(rows), maxItems=len(rows), items=dict(
        type="object", required=list(fields), properties=fields, additionalProperties=False))

    def reading(focus):
        gaps = Missing(instruction=focus + (
            " For every requested final quantity in original order, copy just its explicitly "
            "written output unit or counting word verbatim into unit. Preserve scale, exponent, "
            "case and compound units. If the quantity itself already identifies the group, "
            "give the counting word of the counted objects. Use symbol for the equivalent "
            "standard unit at the same scale. Use an empty symbol only for counting words. "
            "A count per unit requires the counted item AND its denominator, in source order. "
            "Do not return a bare denominator. Preserve the entire rate. "
            "Return null for any unspecified, unsupported or ambiguous unit."))
        gaps.add(("units",), schema)
        labels = gaps.fill({}, request, complete, dict(request=source))["units"]
        if not isinstance(labels, list) or len(labels) != len(rows):
            raise error
        for row in labels:
            if not isinstance(row, dict) or row.keys() != fields.keys():
                raise error
            unit, symbol = row["unit"], row["symbol"]
            if not (isinstance(unit, str) and 1 <= len(unit) <= 12 and unit.isprintable()
                    and unit.strip() == unit and guards.quoted(source, unit)
                    and isinstance(symbol, str) and (not symbol or symbol in _SCALES)):
                raise error
        return list(enumerate(labels))

    first = reading("Identify the requested written units from the user's question.")
    return first, reading("Independently establish the object and unit for each answer.")


def _convert_exact(row, target, places):
    """Keep the radical fixed and scale its exact coefficient before display rounding."""
    from ..subjects import library, reporting
    old, new = unit_symbol(row["unit"]), unit_symbol(target)
    if old not in _SCALES or new not in _SCALES or "factor" not in row:
        raise GraphError("Choose registered units for an exact worksheet result.")
    factor, root = Fraction(row["factor"]), Fraction(row["radicand"])
    scaled = factor * Fraction(_SCALES[old][1], _SCALES[new][1])
    if not equivalent(factor, old, scaled, new):
        raise GraphError("The requested unit is incompatible with the worksheet quantity.")
    converted = dict(row, unit=target, factor=str(scaled), value=library.exact_text(scaled, root))
    if "rounded" in row:
        converted["rounded"] = reporting.display_exact(scaled, root, places[row["symbol"]])
    return converted


def convert_outputs(op, args, result, source, request, complete):
    """Reproject only explicitly requested, independently confirmed exact output units."""
    from .confirmation import agree
    from ..subjects import library, science
    rows = result.get("readings")
    if not rows:
        # A single science answer normally exposes only formatted working.
        exact = science.solve(dict(op=op, args=args, title=op), include_readings=True)
        if exact["steps"] != result["steps"] or exact["answer"] != result["answer"]:
            raise GraphError("The exact worksheet no longer matches its original calculation.")
        rows = exact["readings"]
    first, second = _requested_units(rows, source, request, complete)
    places = {r["symbol"]:r["places"] for r in args.get("report", {}).get("rounding", [])}
    revised = [_convert_exact(row, label["unit"], places) for row, (_,label) in zip(rows, first, strict=True)]

    def protected(values):
        return [(i, row["symbol"], row["radicand"]) for i,row in enumerate(values)]

    shown = [(i, dict(unit=row["unit"], symbol=unit_symbol(row["unit"]))) for i,row in enumerate(revised)]
    if revised == rows or not agree(protected(rows), protected(revised), first, second, shown):
        raise GraphError("Could not independently confirm the requested output units.")
    if len(rows) == 1:
        updated = dict(result, answer=library.result_line(revised[0]))
        if "readings" in result:
            updated["readings"] = revised
    else:
        updated = library.select_outputs(dict(result, readings=revised), args, [r["symbol"] for r in rows])
    return updated, [dict(symbol=r["symbol"], unit=r["unit"]) for r in revised]


def clarify_result_units(args, source, request, complete, *, translated=None):
    """Resolve presentation only. Never rescale a named arithmetic step by relabeling it."""
    from .confirmation import agree
    from ..subjects.calculations import validate_plan
    rows = args["results"]
    error = GraphError("Could not independently verify equivalent result units.")
    first, second = _requested_units(rows, source, request, complete)
    changed = []
    for old, (_, label) in zip(rows, first):
        new, symbol = label["unit"], label["symbol"]
        # A blank count label can repeat a noun already visible in the
        # immutable name. It cannot authorize an inferred physical scale.
        if not old["unit"] and (symbol or not guards.quoted(old["name"], new)):
            raise error
        if not _preserves_count_unit(old["unit"], new, symbol):
            raise error
        changed.append(dict(old, unit=new))
    if rows == changed:
        raise error
    revised = dict(args, results=changed)
    validate_plan(revised)

    def protected(plan):
        return [plan["steps"], plan.get("format")] + [
            (i, row["step"], row["name"]) for i,row in enumerate(plan["results"])]

    projected = [(i, dict(unit=row["unit"], symbol=first[i][1]["symbol"]))
                 for i,row in enumerate(changed)]
    if not agree(protected(args), protected(revised), first, second, projected):
        raise error
    if translated is not None:
        # Language review has already checked the proposed wording. An exact
        # standard symbol may stand for the independently confirmed spelling.
        if len(translated) != len(changed) or not all(isinstance(s, str) for s in translated):
            raise error
        for (i, label), shown in zip(first, translated):
            if (not guards.translated_unit([label["unit"]], [label["symbol"]], [shown])
                    or not _preserves_count_unit(rows[i]["unit"], shown, label["symbol"])):
                raise error
        changed = [dict(row, unit=shown) for row, shown in zip(rows, translated)]
        revised = dict(args, results=changed)
        validate_plan(revised)
    check = Missing(instruction=(
        "Read each label together with its quantity name and source. Confirm only an equivalent "
        "display change. Both forms must express the same unit, scale, denominator and scope. "
        "A blank counting unit may repeat a noun already present in the quantity name. "
        "A repeated group may be omitted only when it remains explicit in the quantity name. "
        "Do not remove an explicitly requested rate or change any exact wording requirement. "
        "Return null if either reading changes meaning or is uncertain."))
    check.add(("equivalent",), dict(type="boolean", enum=[True]))
    pairs = [dict(name=a["name"], before=a["unit"], after=b["unit"])
             for a,b in zip(rows, changed) if a["unit"] != b["unit"]]
    if check.fill({}, request, complete, dict(request=source, changes=pairs))["equivalent"] is not True:
        raise error
    return revised
