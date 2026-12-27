"""Bind an exact two-variable worksheet to the user's notation."""

from dataclasses import dataclass
from fractions import Fraction
import json

from ..drawing.figures import array, fields, number, require
from ..drawing.graphics import GraphError
from ..lean import guards, runtime
from ..subjects.calculations import display
from ..subjects.library import OUTPUTS, QUANTITIES
from .completeness import Missing


@dataclass(frozen=True)
class Reading:
    names: list[str]
    targets: list[str]
    method: str
    equations: list[tuple[Fraction, ...]]

    @property
    def presentation(self):
        return self.method or "elimination"

    @property
    def rows(self):
        return _rows(self.names, self.equations)


def _rows(names, equations):
    """Move each coefficient with its identifier, keeping the constant in its own row."""
    return [json.dumps([sorted(zip(names, (str(u), str(v)), strict=True)), str(rhs)])
            for u, v, rhs in equations]


def _parse(source, value):
    if value == []:
        return None
    fields(value, "variables outputs equations method evidence")
    # Only an explicit method has a source quote. The renderer supplies the default.
    method = value["method"]
    if method != []:
        fields(method, "kind quote")
        require(method["kind"] in ("elimination", "determinants")
                and guards.quoted(source, method["quote"]), "Unsupported or unquoted solution method.")
    names = array(value["variables"], 2, 2)
    targets = array(value["outputs"], 1, 2)
    # Display identifiers only. A sign, operator or superscript is never part
    # of the name of a linear unknown. Keep case and numeric subscripts.
    for name in names + targets:
        require(isinstance(name, str) and 1 <= len(name) <= 16 and name[0].isalpha()
                and all(c.isalpha() or c.isdecimal() or c in "_₀₁₂₃₄₅₆₇₈₉" for c in name)
                and guards.quoted(source, name), "Expected a short variable copied from the problem.")
    require(guards.quoted(source, value["evidence"]), "Missing source evidence for the system.")
    equations = [tuple(number(x) for x in array(row, 3, 3))
                 for row in array(value["equations"], 2, 2)]
    return Reading(names, targets, method["kind"] if method else "", equations)


def _combination(names, coefficients):
    terms = []
    for name, coefficient in zip(names, coefficients, strict=True):
        if not coefficient:
            continue
        prefix = (" − " if terms else "−") if coefficient < 0 else (" + " if terms else "")
        factor = "" if abs(coefficient) == 1 else display(abs(coefficient)) + "·"
        terms.append(prefix + factor + name)
    return "".join(terms)


def _equation(names, row):
    return _combination(names, row[:2]) + " = " + display(row[2])


def _eliminate(names, equations, i, solution):
    """Combine whole rows, including constants. Confirm the canceled and surviving columns."""
    mul, add = runtime.ARITHMETIC["multiply"], runtime.ARITHMETIC["add"]
    (a, b, _), (c, d, _) = equations
    left, right = ((d, -b), (-c, a))[i]
    reduced = [add(mul(left, x), mul(right, y)) for x, y in zip(*equations, strict=True)]
    actual = [str(reduced[1-i]), str(mul(reduced[i], solution))]
    if not reduced[i] or not guards.ordered_rows(actual, ["0", str(reduced[2])]):
        raise GraphError("The elimination step does not preserve the confirmed solution.")
    operation = _combination(("①", "②"), (left, right))
    return operation + " ⇒ " + _equation(names, reduced)


def _project(result, values, names, targets, equations, method):
    """Use only the exact registered tool readings, checked against both source equations."""
    op = result["op"]
    specs = OUTPUTS[op]
    readings = result["readings"]
    if not guards.ordered_rows([symbol for symbol, _, _ in specs], [r["symbol"] for r in readings]):
        raise GraphError("The system solver changed the order of its answer slots.")
    solutions = [Fraction(row["factor"]) for row in readings]
    if any(Fraction(row["radicand"]) != 1 or row["unit"] or row["value"] != display(q)
           for row, q in zip(readings, solutions, strict=True)):
        raise GraphError("The displayed solution differs from the exact tool reading.")
    add, mul = runtime.ARITHMETIC["add"], runtime.ARITHMETIC["multiply"]
    x, y = solutions
    lhs = [str(add(mul(a, x), mul(b, y))) for a, b, _ in equations]
    if not guards.ordered_rows(lhs, [str(rhs) for _, _, rhs in equations]):
        raise GraphError("The exact solution does not satisfy the confirmed equations.")

    # The generated system formulas have single-letter coefficient slots.
    # Substitute simultaneously, never into the user's identifiers.
    replace = str.maketrans({key: display(q) if q.denominator == 1 and q >= 0 else
                             "(" + display(q) + ")" for key, q in values.items()})
    lines = [_equation(names, row) for row in equations]
    if method == "elimination":
        lines = [label + " " + line for label, line in zip(("①", "②"), lines, strict=True)]
    public = []
    for target in targets:
        i = names.index(target)
        row = dict(readings[i], symbol=target)
        public.append(row)
        working = (_eliminate(names, equations, i, solutions[i]) if method == "elimination" else
                   target + " = " + specs[i][2].translate(replace))
        lines.extend([working, target + " = " + row["value"]])
    return dict(result, readings=public, steps=lines[:-1], answer=lines[-1])


def _matrix(args):
    values = {key: number(args[key]) for key in QUANTITIES["linear_system"]}
    a, b, c, d, r, s = values.values()
    return values, [(a, b, r), (c, d, s)]


def _binding(first, witness, equations):
    """Try the two bijections between internal solution slots and external variables."""
    if not guards.ordered_rows([first.method], [witness.method]):
        raise GraphError("The independent readings disagree on the required solution method.")
    for names in (first.names, first.names[::-1]):
        if guards.system_binding(names, first.targets, witness.targets, first.rows, witness.rows,
                                 _rows(names, equations)):
            return names
    return None


def bind(first, witness, args, result):
    values, equations = _matrix(args)
    names = _binding(first, witness, equations)
    if names is None:
        raise GraphError("The independent readings and the system call disagree on variables or equations.")
    return _project(result, values, names, first.targets, equations, first.presentation)


def _protected(equations):
    # Retain row order, multiplicity, exact signed coefficients and each
    # right-hand side. Only assignment to columns can be clarified.
    return [json.dumps([str(min(a, b)), str(max(a, b)), str(rhs)]) for a, b, rhs in equations]


def align_columns(first, witness, args):
    values, equations = _matrix(args)
    if _binding(first, witness, equations) is not None:
        return args
    a, b, c, d, _, _ = values
    fixed = dict(args)
    for (left, right), row in zip(((a, b), (c, d)), _rows(first.names, equations), strict=True):
        if not guards.selection(first.rows, [row]):
            fixed[left], fixed[right] = args[right], args[left]
    _, corrected = _matrix(fixed)
    if not guards.confirmation(_protected(equations), _protected(corrected), first.rows,
                               witness.rows, _rows(first.names, corrected)):
        raise GraphError("The source readings cannot confirm the coefficient assignment.")
    if _binding(first, witness, corrected) is None:
        raise GraphError("The requested variables or outputs disagree.")
    return fixed


def confirm_system(source, request, read, proposal, result, evidence):
    """Neither source reader sees the tool vocabulary, the proposed equations or any answers."""
    gap = Missing(instruction=(
        "Read the original problem alone. Identify the two mathematical identifiers explicitly "
        "assigned to unknowns in equations or prose. If neither is assigned return [] for value1. "
        'Otherwise wrap the entire object inside {"value1":{...}}. Use "method":[] when '
        'no method is explicitly named. Do not choose a method. A request to solve or show '
        'working specifies no method. Only if a particular solution method is required, give '
        'method as {"kind":"elimination" or "determinants","quote":"verbatim method phrase"}. '
        "If another method is required return null. In variables copy both identifiers in definition "
        "order. In outputs copy only the requested unknowns, in requested order (definition order "
        "if both are requested together). For each original linear equation supply three numbers "
        "in this order: coefficient of the first variable, coefficient of the second variable, "
        "right hand side. Keep implicit ones, zeros and signs. Do not eliminate, scale, convert "
        "units, solve, or invent names. For evidence copy one continuous excerpt from the request. "
        "If unclear, incomplete, nonlinear or requiring unit labels, return null."))
    gap.add(("system",), dict(oneOf=[
        dict(type="array", maxItems=0),
        dict(type="object", required=["variables", "outputs", "equations", "method", "evidence"],
             properties=dict(variables=dict(type="array", items=dict(type="string")),
                             outputs=dict(type="array", items=dict(type="string")),
                             equations=dict(type="array", items=dict(type="array", items=dict(type="number"))),
                             method=dict(oneOf=[
                                 dict(type="array", maxItems=0),
                                 dict(type="object", required=["kind", "quote"], additionalProperties=False,
                                      properties=dict(kind=dict(enum=["elimination", "determinants"]),
                                                      quote=dict(type="string")))]),
                             evidence=dict(type="string")), additionalProperties=False)]))

    def extract():
        return _parse(source, gap.fill({}, request, read, dict(request=source))["system"])

    first = extract()
    if first is None:
        return None
    gap.instruction += " Recheck the role of each named quantity, including its sign in each row."
    witness = extract()
    if witness is None:
        raise GraphError("The independent readings disagree on whether variables are assigned.")
    args = align_columns(first, witness, proposal["args"])
    if args is not proposal["args"]:
        from ..mcp_tools import OPERATION_TOOLS, TOOLS
        result = TOOLS[OPERATION_TOOLS[proposal["op"]]].call(dict(proposal, args=args))
    projected = bind(first, witness, args, result)
    evidence.update(explicitOutputs=first.targets, inputRoles=len(args), solutionMethod=first.presentation,
                    verifiedEquations=len(first.equations))
    return projected, first, args
