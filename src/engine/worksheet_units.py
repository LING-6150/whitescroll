"""Bind a source quantity to a named worksheet input before statement review."""
from fractions import Fraction

from ..drawing.graphics import GraphError
from ..lean import guards, runtime as rules
from .completeness import Missing


_SCALES = rules.WORKSHEET_SCALES
_PAIRS = {Fraction(p, q):(p, q) for family, p in _SCALES.values()
          for other, q in _SCALES.values() if family == other and p != q}


def _possible(x, y):
    """Index candidate scales by exact ratio. Lean verifies the selected equation."""
    x, y = Fraction(str(x)), Fraction(str(y))
    pair = _PAIRS.get(y / x) if x else None
    return pair is not None and rules.unit_scale(x, pair[0], y, pair[1])


def equivalent(raw, unit, normalized, target):
    """The numeric ratio alone cannot establish the physical dimension."""
    if unit not in _SCALES or target not in _SCALES:
        return False
    family, p = _SCALES[unit]
    other, q = _SCALES[target]
    return (guards.ordered_rows([family], [other])
            and rules.unit_scale(Fraction(str(raw)), p, Fraction(str(normalized)), q))


def source_amount(source, row, raw):
    """Check a verbatim source quantity, never extract quantities from a prompt."""
    if not isinstance(row, dict) or set(row) != {"quote", "unit"}:
        return False
    quote, unit = row["quote"], row["unit"]
    if not (isinstance(unit, str) and unit in rules.WORKSHEET_SCALES
            and isinstance(quote, str) and len(quote) <= 80 and quote.isprintable()
            and quote.endswith(unit) and guards.quoted(source, quote) and source.count(quote) == 1):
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
        return False
    literal = quote.removesuffix(unit).rstrip().replace("−", "-")
    unsigned = literal[1:] if literal.startswith(("+", "-")) else literal
    if not unsigned.replace(".", "", 1).isdecimal():
        return False
    return Fraction(literal) == Fraction(str(raw))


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


def arithmetic_units(args, source, request, complete, *, lesson):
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
    for key, (raw, _, _) in pending.items():
        fields = {k:dict(type="string") for k in ("quote", "unit", "target")}
        original = display(Fraction(str(raw)))
        fields["quote"]["description"] = f"Copy the source number {original} with its original unit."
        gaps.add((key,), dict(type="object", required=["quote", "unit", "target"],
                              properties=fields, additionalProperties=False))
    reply = gaps.fill({}, request, complete, dict(request=source, steps=args["steps"], resultUnit=unit))
    for key, (raw, x, y) in pending.items():
        row = reply[key]
        if not isinstance(row, dict) or not isinstance(row.get("target"), str):
            raise GraphError("Expected a complete conversion for " + key + ".")
        target = row["target"]
        witness = {k:v for k,v in row.items() if k != "target"}
        if (not source_amount(source, witness, raw) or not equivalent(x, row["unit"], y, target)
                or (key == f"r{len(args['steps'])}" and not guards.ordered_rows([target], [unit]))):
            raise GraphError("Could not verify the conversion direction or source unit for " + key + ".")
    return reply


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
    for key, value in changes.items():
        if not witnessed(source, reply[key], args[key], value, units[key]):
            raise GraphError("Could not confirm the source value and unit for " + key + ".")
    return {**args, **changes}
