"""Verify implicit coefficients against independently read source products."""
from fractions import Fraction

from ..drawing.graphics import GraphError
from ..lean import guards, runtime as rules
from ..subjects.calculations import LIMIT
from .completeness import Missing
from .confirmation import agree, decimal_literals, same_facts


def _size(factors):
    return sum(2 if isinstance(x, dict) else 1 for x in factors)


def _factors(top, bottom):
    """Sort whole factors only. Keep the operator, signs and order inside a pair."""
    def key(x):
        if isinstance(x, dict):
            return x["kind"], str(Fraction(str(x["left"]))), str(Fraction(str(x["right"])))
        return "literal", str(Fraction(str(x)))

    return sorted(map(key, top)), sorted(map(key, bottom))


def _source_factor(value, givens):
    def scalar(x):
        return type(x) in (int, float) and -LIMIT <= x <= LIMIT

    if scalar(value):
        return True  # The projection also checks the exact signed value.
    if (not isinstance(value, dict) or value.keys() != {"kind", "left", "right"}
            or not isinstance(value["kind"], str)
            or not scalar(value["left"]) or not scalar(value["right"])):
        return False
    magnitudes = [str(abs(Fraction(str(value[side])))) for side in ("left", "right")]
    return guards.source_pair([value["kind"]], magnitudes, givens)


def _products(args, conversions, implicit):
    """Expand references without cancelling factors or evaluating source values."""
    from .worksheet_units import additive_source
    results = {}
    error = GraphError("Cannot establish the original factors of the requested result.")

    def operand(key, value):
        if isinstance(value, str):
            return results[value]
        if key in implicit:
            return [], [], Fraction(str(value))
        return [conversions.get(key, value)], [], Fraction(1)

    for i, step in enumerate(args["steps"], 1):
        ref = f"r{i}"
        if ref in conversions:
            original = conversions[ref]
            results[ref] = results[original] if isinstance(original, str) else ([original], [], Fraction(1))
            continue
        preserved = additive_source(step, ref, implicit)
        if preserved:
            results[ref] = operand(ref + "." + preserved, step[preserved])
            continue
        a, b, p = operand(ref + ".left", step["left"])
        kind = step["kind"]
        if kind == "power":
            n = step["right"]
            if type(n) is not int or not 1 <= n <= guards.PRODUCT_LIMIT:
                raise error
            top, bottom, factor = a*n, b*n, rules.ARITHMETIC["power"](p, Fraction(n))
        else:
            c, d, q = operand(ref + ".right", step["right"])
            if kind in ("add", "subtract"):
                # A single pair of original quantities is a factor in its own
                # right. No expansion across addition or numerical cancellation.
                if (len(a) != 1 or len(c) != 1 or b or d or p != 1 or q != 1
                        or isinstance(a[0], dict) or isinstance(c[0], dict)):
                    raise error
                top = [dict(kind=kind, left=a[0], right=c[0])]
                bottom, factor = [], Fraction(1)
            elif kind in ("multiply", "divide"):
                if kind == "divide":
                    c, d = d, c
                top, bottom = a + c, b + d
                factor = rules.ARITHMETIC[kind](p, q)
            else:
                raise error
        if _size(top + bottom) > guards.PRODUCT_LIMIT or factor <= 0 or factor > 1:
            raise error
        results[ref] = top, bottom, factor
    return [results[row["step"]] for row in args["results"]]


def confirm_products(args, pending, references, implicit, source, request, complete):
    """Only the reader chooses the physical premise. It sees no steps or proposed constants."""
    conversions = {key: raw for key, (raw, _, _) in pending.items()}
    conversions.update({key: row["step"] for key, row in references.items()})
    products = _products(args, conversions, implicit)
    error = GraphError("The source relationships do not confirm the calculation factors.")
    scalar = dict(type="number", minimum=-LIMIT, maximum=LIMIT)
    pair = dict(type="object", properties=dict(kind=dict(type="string", enum=["add", "subtract"]),
                                                left=scalar, right=scalar),
                required=["kind", "left", "right"], additionalProperties=False)
    factors = dict(type="array", items=dict(oneOf=[scalar, pair]), maxItems=guards.PRODUCT_LIMIT)
    givens = sorted({str(Fraction(n)) for n in decimal_literals(source)})
    fields = dict(law=dict(type="string", enum=list(rules.PRODUCT_LAWS)),
                  numerator=dict(factors, minItems=1), denominator=factors)
    schema = dict(type="object", properties=fields, required=list(fields), additionalProperties=False)
    gaps = Missing(instruction=(
        "Independently describe each requested answer as a product or quotient of ORIGINAL "
        "measurements, in question order. Expand all intermediate quantities. Place original "
        "signed numbers in numerator or denominator. For a sum or difference of two givens "
        "use a single object with kind, left and right as a factor. Preserve subtraction "
        "order. Even a standalone difference has one object in numerator. Never evaluate it. "
        "Repeat the complete factor for each power, twice for a square. "
        "Ignore unit changes and write the numbers as "
        "given BEFORE conversion, without thousands separators. Use [] for no denominator. "
        "Choose product for ordinary multiplication or division, equal_halves for one of two "
        "equal parts of a whole, linear_ramp for the area under a proportional relation "
        "starting at zero. The latter two laws already supply the half, so omit that factor. "
        "Exclude conversion constants, exponents and derived values. Return null for any "
        "unjustified law, ambiguous quantity or unsupported operation."))
    gaps.add(("relationships",), dict(type="array", minItems=len(products), maxItems=len(products),
                                     items=schema))

    def reading():
        rows = gaps.fill({}, request, complete, dict(request=source))["relationships"]
        if not isinstance(rows, list) or len(rows) != len(products):
            raise error
        facts = []
        for i, row in enumerate(rows):
            if (not isinstance(row, dict) or row.keys() != fields.keys()
                    or not isinstance(row["law"], str) or row["law"] not in rules.PRODUCT_LAWS):
                raise error
            top, bottom = row["numerator"], row["denominator"]
            if (not isinstance(top, list) or not top or not isinstance(bottom, list)
                    or _size(top + bottom) > guards.PRODUCT_LIMIT
                    or not all(_source_factor(x, givens) for x in top + bottom)):
                raise error
            facts.append((i, row["law"], *_factors(top, bottom)))
        return rows, facts

    rows, first = reading()
    gaps.instruction += " Recheck the physical premise for each part and every repeated measurement."
    _, second = reading()
    projected = []
    for i, (top, bottom, factor) in enumerate(products):
        law = rows[i]["law"]
        p, q = rules.PRODUCT_LAWS[law]
        if not rules.unit_scale(factor, q, 1, p):
            raise error
        projected.append((i, law, *_factors(top, bottom)))
    if not same_facts(first, second) or not same_facts(first, projected):
        raise error
    return rows


def _geometric_work(row, source, result):
    """Check the index convention, originals and every named evaluation through calculate."""
    from ..mcp_tools import TOOLS
    from ..subjects.calculations import display
    from ..lean import guards
    from .confirmation import decimal_literals
    from .worksheet_units import source_amount, _bare_ratio
    error = GraphError("The general term is inconsistent with the original measurements or outputs.")
    if not isinstance(row, dict) or set(row) != {
            "symbol", "index", "initial", "unit", "initialQuote", "multiplier", "scale", "factorQuote", "indices"}:
        raise error
    zero, factor = row["initial"], row["multiplier"]
    symbol, index, unit, scale = (row[k] for k in ("symbol", "index", "unit", "scale"))
    indices = row["indices"]
    if (not all(isinstance(k, str) and len(k) == 1 and k.isalpha()
                and not k.isnumeric() and guards.quoted(source, k) for k in (symbol, index))
            or symbol == index or not isinstance(unit, str) or unit not in rules.WORKSHEET_SCALES
            or scale not in ("%", "ratio") or not isinstance(indices, list)
            or len(indices) != len(result["results"])
            or not all(type(v) in (int, float) and -LIMIT <= v <= LIMIT for v in (zero, factor))
            or not source_amount(source, dict(unit=unit, quote=row["initialQuote"]), zero)):
        raise error
    literal = row["factorQuote"]
    if scale == "%":
        if not source_amount(source, dict(unit=scale, quote=literal), factor):
            raise error
        ratio = rules.ARITHMETIC["divide"](Fraction(str(factor)), 100)
    else:
        if not _bare_ratio(source, literal, factor):
            raise error
        ratio = Fraction(str(factor))
    given = set(decimal_literals(source))
    if not all(type(n) is int and 0 <= n <= rules.EXPONENT_LIMIT and str(n) in given for n in indices):
        raise error
    expected = []
    for n in indices:
        steps = []
        if scale == "%":
            steps.append(dict(kind="divide", left=factor, right=100))
        steps.append(dict(kind="power", left="r1" if steps else factor, right=n))
        steps.append(dict(kind="multiply", left=zero, right=f"r{len(steps)}"))
        evaluated = TOOLS["calculate"].call(dict(op="calculate", title="General term",
                                                 args=dict(steps=steps, unit=unit)))
        expected.append(evaluated["answer"])
    actual = [r["value"] + " " + r["unit"] for r in result["results"]]
    if not guards.ordered_rows(expected, actual):
        raise error
    base = display(ratio)
    if "/" in base or ratio < 0:
        base = "(" + base + ")"
    line = f"{symbol}({index}) = {display(Fraction(str(zero)))} × {base}^{index} {unit}"
    if not rules.contains(1, 48, True, True, len(line)):
        raise error
    return line


def _quoted_term(row):
    """Use one exact spelling per amount. A separately normalized scalar is ambiguous."""
    from .worksheet_units import _literal_amount
    error = GraphError("Invalid general term declaration.")
    if (not isinstance(row, dict) or set(row) != {
            "symbol", "index", "unit", "initialQuote", "factorQuote", "scale", "indices"}
            or row["scale"] not in ("%", "ratio") or not isinstance(row["unit"], str)):
        raise error

    def scalar(quote, suffix):
        if not (isinstance(quote, str) and 0 < len(quote) <= 80 and quote.endswith(suffix)):
            raise error
        amount = _literal_amount(quote.removesuffix(suffix).rstrip())
        if amount is None or not -LIMIT <= amount <= LIMIT:
            raise error
        value = int(amount) if amount.denominator == 1 else float(amount)
        # The calculator's JSON boundary must preserve every decimal place.
        if not rules.unit_scale(amount, 1, Fraction(str(value)), 1):
            raise error
        return value

    suffix = "%" if row["scale"] == "%" else ""
    return dict(row, initial=scalar(row["initialQuote"], row["unit"]),
                multiplier=scalar(row["factorQuote"], suffix))


def geometric_work(source, request, complete, result):
    """A missing symbolic answer cannot authorize edits to numeric work or its units."""
    from ..subjects.calculations import MAX_STEPS
    if len(result["steps"]) >= MAX_STEPS:
        return None
    text = dict(type="string")
    fields = dict(symbol=text, index=text, initialQuote=text, unit=text,
                  factorQuote=text, scale=dict(type="string", enum=["%", "ratio"]),
                  indices=dict(type="array", items=dict(type="integer"), maxItems=MAX_STEPS))
    gap = Missing(instruction=(
        "Read only the original problem. If it explicitly asks for a general expression for "
        "a quantity with the SAME multiplicative factor each step AND specific evaluations, "
        "return a one-element array. For any other goal return []. The initial value is at "
        "index zero. Copy the single-letter quantity symbol and index variable verbatim. "
        "Give the exact unit and copy the initial number together with its unit in initialQuote. "
        "Copy the retained multiplier verbatim in factorQuote. For scale % include the percent "
        "sign in the quote. For scale ratio copy the bare decimal. No converted values or extra keys. "
        "An amount lost is not an amount retained. Put only requested evaluation indices in "
        "indices in question order. Never supply computed results. Return null for uncertainty."))
    gap.add(("generalTerm",), dict(type="array", maxItems=1, items=dict(type="object",
            properties=fields, required=list(fields), additionalProperties=False)))

    def reading():
        row = gap.optional_record(request, complete, dict(request=source), _quoted_term)
        return [] if row is None else [row]

    first = reading()
    if not first:
        return None
    gap.instruction += " Verify the starting value, factors, variable roles and every requested index."
    second = reading()
    formula = _geometric_work(first[0], source, result)
    if not same_facts(first, second):
        raise GraphError("Independent readings disagree on the general term.")
    return formula, first[0]


def named_presentation(source, request, complete, result, evidence):
    """Select the display from the original task alone. Retain the full tool result."""
    from ..lean import guards
    from ..subjects.calculations import presentation
    gaps = Missing(instruction=(
        "Determine the scope of the numerical response. Use working by default, including "
        "when the only requirement concerns the medium (for example plain text). Choose "
        "results_only ONLY if an explicit restriction excludes the intermediate steps or "
        "limits the response to the final answers themselves. Asking for values or naming "
        "a medium is insufficient. Choose geometric when a general formula for a constant "
        "per-step multiplier and specific evaluations are both requested. A request for "
        "methods, equations or explanations cannot use results_only. Copy the exact clause "
        "establishing the restriction as evidence, or the question for the default. "
        "Do not solve the problem. Return null for contradictory instructions."))
    modes = ["working", "results_only", "geometric"]
    gaps.add(("presentation",), dict(type="string", enum=modes))
    gaps.add(("evidence",), dict(type="string", minLength=1))
    error = GraphError("Cannot confirm the requested presentation for the named results.")

    def reading():
        data = gaps.fill({}, request, complete, dict(request=source))
        if data["presentation"] not in modes:
            raise error
        from .completeness import confirm_target_evidence
        checked = confirm_target_evidence(dict(data, targets=result["results"]), source, request,
                                          complete, evidence, scope=gaps)
        return checked["presentation"]

    mode = evidence["namedPresentation"] = reading()
    if mode == "working":
        return result
    if mode == "geometric":
        term = geometric_work(source, request, complete, result)
        if not term:
            raise error
        formula, declaration = term
        evidence["generalTerm"] = declaration
        return dict(result, steps=[formula, *result["steps"]])
    gaps.instruction += " Verify the scope of any restriction independently of the medium."
    visible = presentation(dict(format="quantity"), result)

    def answers(data):
        return [data["answer"], *data["results"]]

    if not agree(answers(result), answers(visible), [mode], [reading()],
                 ["working" if visible["steps"] else "results_only"]):
        raise error
    return visible
