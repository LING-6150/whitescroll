"""Confirm the divisor of a sum of overlapping, explicitly named groups."""
from collections import Counter
from fractions import Fraction

from ..drawing.graphics import GraphError
from ..lean import guards
from .completeness import Missing
from .confirmation import agree


def additive_inputs(steps, ref):
    """Collect only literal leaves of an addition tree without shared subtrees."""
    by_id = {f"r{i}": step for i, step in enumerate(steps, 1)}
    todo, seen, values = [ref], set(), []
    while todo:
        item = todo.pop()
        if type(item) in (int, float):
            values.append(item)
        elif isinstance(item, str) and item in by_id and item not in seen:
            step = by_id[item]
            if step["kind"] != "add":
                return []
            seen.add(item)
            todo.extend((step["right"], step["left"]))
        else:
            return []
    # Equal numbers cannot identify two different source measurements here.
    return values if guards.distinct([str(Fraction(str(v))) for v in values]) else []


def _span(text, excerpt):
    if (not isinstance(excerpt, str) or not excerpt.isprintable()
            or not guards.quoted(text, excerpt) or text.count(excerpt) != 1):
        raise GraphError("Use one unambiguous source excerpt for each group and member.")
    start = text.index(excerpt)
    return start, start + len(excerpt)


def _disjoint(spans):
    ordered = sorted(spans)
    if any(a[1] > b[0] for a, b in zip(ordered, ordered[1:])):
        raise GraphError("Group quantities and their members require separate occurrences.")


def _assignment(rows):
    """Find a rational consistency witness. Never send it to the model or the renderer.

    Rows are sums of distinct members. At most eight operand leaves fit the
    worksheet. Use free coordinates of zero and check the original rows below.
    """
    pivots = {}
    for names, amount in rows:
        terms = dict.fromkeys(names, Fraction(1))
        for name, (basis, value) in pivots.items():
            factor = terms.pop(name, None)
            if factor is None:
                continue
            amount -= factor * value
            for k, v in basis.items():
                terms[k] = terms.get(k, 0) - factor * v
        terms = {k: v for k, v in terms.items() if v}
        if terms:
            name = min(terms)
            scale = terms.pop(name)
            pivots[name] = ({k:v / scale for k,v in terms.items()}, amount / scale)
    assignment = {}
    for name, (terms, value) in reversed(pivots.items()):
        assignment[name] = value - sum(v * assignment.get(k, 0) for k,v in terms.items())
    return assignment


def _check_totals(rows):
    # Independently project every group onto the ORIGINAL measurements.
    # A dependent row omitted during elimination must agree as well.
    amounts = _assignment(rows)
    projected = [str(sum((amounts.get(n, 0) for n in names), Fraction())) for names, _ in rows]
    if not guards.ordered_rows(projected, [str(value) for _, value in rows]):
        raise GraphError("Group totals do not admit one consistent value per member.")


def membership(source, values, reply):
    from .worksheet_units import source_amount
    facts, spans, counts, rows = [], [], Counter(), []
    for key, value in values.items():
        row = reply[key]
        if not isinstance(row, dict) or set(row) != {"clause", "quote", "unit", "members"}:
            raise GraphError("Expected one explicit group total.")
        clause, names = row["clause"], row["members"]
        interval = _span(source, clause)
        spans.append(interval)
        if (not source_amount(source, dict(quote=row["quote"], unit=row["unit"]), value)
                or not isinstance(names, list) or not names or len(names) > 32
                or any(not isinstance(n, str) or not 0 < len(n) <= 32 or n != n.strip() for n in names)
                or not guards.distinct(names)):
            raise GraphError("Use distinct named members and a signed quantity with its unit.")
        members = [(_span(clause, name), name) for name in names]
        _disjoint([s for s, _ in members] + [_span(clause, row["quote"])])
        rows.append((names, Fraction(str(value))))
        counts.update(names)
        facts.append((key, interval, row["quote"], row["unit"], sorted(members)))
    _disjoint(spans)
    if not guards.ordered_rows([f[3] for f in facts], [facts[0][3]] * len(facts)):
        raise GraphError("Group totals require a common unit.")
    _check_totals(rows)
    return facts, counts


def confirmed_divisor(steps, index, source, request, complete):
    """An unsupplied divisor must equal the occurrence count of every contributor."""
    step = steps[index]
    divisor = step["right"]
    if (not request or step["kind"] != "divide" or not isinstance(step["left"], str)
            or type(divisor) not in (int, float) or not 1 < divisor <= index + 1
            or int(divisor) != divisor):
        return False
    leaves = additive_inputs(steps[:index], step["left"])
    if len(leaves) < divisor:
        return False
    gaps = Missing(instruction=(
        "Read the original measurements. Each listed number must be a sum for an explicit "
        "group of distinct named objects contributing once each. Copy only that group's "
        "short, nonoverlapping source clause including all its names and the amount. In members "
        "give just each object's exact identifying name in that clause. Preserve case. Use the "
        "same literal identifier for a repeated object. In quote copy just the signed number "
        "with the full original unit. If a member is implicit, a quantity is not a group "
        "sum, identities are ambiguous or any member occurs twice in one sum, return null."))
    values = {f"amount{i}": v for i, v in enumerate(leaves, 1)}
    text = dict(type="string")
    fields = dict(clause=text, quote=text, unit=text,
                  members=dict(type="array", items=dict(type="string", maxLength=32),
                               minItems=1, maxItems=32))
    for key in values:
        gaps.add((key,), dict(type="object", required=list(fields), properties=fields,
                              additionalProperties=False))

    def read():
        reply = gaps.fill({}, request, complete, dict(request=source, measurements=values))
        return membership(source, values, reply)

    first, counts = read()
    if not guards.uniform_multiplicity([str(int(divisor))], [str(n) for n in counts.values()]):
        raise GraphError("The proposed divisor does not match every member's multiplicity.")
    second, _ = read()
    fixed = [source, steps, index]
    if not agree(fixed, fixed, first, second, first):
        raise GraphError("Independent readings disagree on the groups being summed.")
    return True
