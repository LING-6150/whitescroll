"""Read-only subject indexes and shared rendering of exact and numerical worksheets."""
from fractions import Fraction
from math import isfinite, isqrt, pi

from ..drawing.figures import fields, number, require
from ..lean import runtime
from ..lean.generated.library_rules import LIBRARY
from ..lean.generated.science_rules import SCIENCE_OUTPUTS
from ..planner import verbatim
from .calculations import display
from . import reporting
from .numerical import WORKSHEETS, KERNELS, NUMERICAL
from .numerical._registry import PiFactors


QUANTITIES = {op: tuple(p[0] for p in spec["inputs"]) for op, spec in WORKSHEETS.items()}
OUTPUTS = {**{op: spec["outputs"] for op, spec in WORKSHEETS.items()}, **SCIENCE_OUTPUTS}
REPORTS = {**NUMERICAL, **{op:spec for op,spec in LIBRARY.items() if spec.get("lengthInputs")},
           **{op:dict(outputs=rows) for op,rows in SCIENCE_OUTPUTS.items()}}
OUTPUT_CHOICES = {op: [row[0] for row in rows] for op, rows in OUTPUTS.items() if len(rows) > 1}


def _by_subject(entries):
    groups = {}
    for op, spec in entries.items():
        groups.setdefault(spec["subject"], {})[op] = spec
    return groups


SUBJECTS = _by_subject(LIBRARY)
PYTHON_SUBJECTS = _by_subject(NUMERICAL)


def resources():
    """Small index, then one self-describing resource per exact subject ID."""
    for name, groups in (("Lean", SUBJECTS), ("Python", PYTHON_SUBJECTS)):
        index = {}
        root, tool = "whitescroll://" + name.lower(), name.lower() + "_library"
        for subject, entries in groups.items():
            uri = root + "/" + subject
            index[subject] = dict(uri=uri, operations=list(entries))
            yield uri, (name + " · " + subject, dict(
                tool=tool, inputColumns=["name", "symbol", "unit", "domain"],
                outputColumns=["symbol", "unit", "formula"], operations=entries))
        yield root, (name + " subject index", dict(tool=tool, subjects=index))


def label(op, key, args=None):
    spec = WORKSHEETS[op]
    _, symbol, unit, _ = spec["inputs"][QUANTITIES[op].index(key)]
    if args and key in spec.get("lengthInputs",()):
        unit = args.get("report",{}).get("lengthUnit","")
    return f"{symbol} ({unit})" if unit else symbol


def exact_text(factor, radicand):
    """Display a rational root only when both integer roots are exact."""
    if not factor or not radicand:
        return "0"
    n, d = isqrt(radicand.numerator), isqrt(radicand.denominator)
    if n*n == radicand.numerator and d*d == radicand.denominator:
        return display(factor * Fraction(n, d))
    scalar = "" if factor == 1 else "−" if factor == -1 else display(factor) + "·"
    return f"{scalar}√({display(radicand)})"


def _estimates(op, values):
    runtime.numerical_inputs(op, values)
    try:
        result = KERNELS[op](*values)
        factors = None
        if isinstance(result, PiFactors):
            factors = result.values
            result = tuple(pi * float(q) for q in factors)
    except ArithmeticError as exc:
        raise ValueError("Result outside numerical precision.") from exc
    require(isinstance(result, tuple) and len(result) == len(NUMERICAL[op]["outputs"])
            and all(type(x) is float and isfinite(x) for x in result), "Invalid numerical result.")
    return result, factors


def evaluate(op, args):
    require(isinstance(op, str) and op in WORKSHEETS, "Choose a declared worksheet operation.")
    keys = QUANTITIES[op]
    spec = WORKSHEETS[op]
    fields(args, " ".join(keys), "report" if op in REPORTS else "")
    length, rounding = reporting.policy(spec,args["report"]) if "report" in args else ("",{})
    values = [number(args[k]) for k in keys]
    require(all(10**12 % q.denominator == 0 for q in values), "Use at most twelve decimal places.")
    approximate = op in NUMERICAL
    if approximate:
        outputs, factors = _estimates(op, values)
    else:
        outputs = runtime.library(op, values)
    readings = []
    for i,((symbol, unit, _), output) in enumerate(zip(spec["outputs"], outputs, strict=True)):
        unit = reporting.output_unit(spec,i,unit,length)
        if approximate:
            value = reporting.display_estimate(output, None)
            reading = dict(estimate=output)
            if factors is not None and symbol not in rounding:
                reading["piCoefficient"] = str(factors[i])
        else:
            factor, root = output
            value = exact_text(factor, root)
            reading = dict(factor=str(factor), radicand=str(root))
            if symbol in rounding:
                reading["rounded"] = reporting.display_exact(factor, root, rounding[symbol])
        readings.append(dict(symbol=symbol, unit=unit, value=value, **reading))
    if approximate:
        # Validate the original kernel output and its normal precision before
        # applying a separately checked, caller-selected decimal display.
        runtime.numerical_results(op, values, [Fraction.from_float(x) for x in outputs],
                                  [Fraction(row["value"]) for row in readings])
        for row in readings:
            if row["symbol"] in rounding:
                row["value"] = reporting.display_estimate(row["estimate"], rounding[row["symbol"]])
    return readings, working(op, readings)


def formulas(op):
    """The exact formula labels used in diagrams, narration and saved worksheets."""
    return {symbol: f"{symbol} = {formula}" for symbol, _, formula in OUTPUTS[op]}


def result_line(row, *, approximate=False, compact=False):
    sign = "≈" if approximate else "="
    unit = " " + row["unit"] if row["unit"] else ""
    label = row.get("displayName", row["symbol"])
    result = f"{label} {sign} {row['value']}{unit}"
    if "piCoefficient" in row:
        q = Fraction(row["piCoefficient"])
        exact = "0" if not q else ("π" if q.numerator == 1 else f"{q.numerator}π")
        if q.denominator != 1:
            exact += f"/{q.denominator}"
        from ..lean.guards import SKETCH_CAPTION_LIMIT
        equality = f"{row['symbol']} = {exact}{unit}"
        combined = f"{result} ({equality})"
        # Each measured result owns one caption. Keep the original estimate
        # if even the rational form alone is too long for that caption.
        if not compact or len(combined) <= SKETCH_CAPTION_LIMIT:
            result = combined
        elif len(equality) <= SKETCH_CAPTION_LIMIT:
            result = equality
    if "rounded" in row:
        result += f" ≈ {row['rounded']}{unit}"
    return result


def working(op, readings, *, compact=False):
    labels = formulas(op)
    lines = []
    for row in readings:
        lines.extend([labels[row["symbol"]], result_line(row, approximate=op in NUMERICAL, compact=compact)])
    return dict(answer=lines[-1], steps=lines[:-1])


def givens(op, args):
    # The lesson renderer already creates a selectable mark per given.
    from .science import QUANTITIES as inputs, input_label
    givens = []
    for key in inputs[op]:
        item = f"{input_label(op, key, args)} = {display(number(args[key]))}"
        if givens and len(givens[-1]) + len(item) + 3 <= 48:
            givens[-1] += "   " + item
        else:
            givens.append(item)
    return givens


def select_outputs(result, args, requested, *, include_givens=True, compact=False):
    """Project verified worksheet readings by symbol. Never parse or recompute a displayed value."""
    from ..lean import guards
    op = result["op"]
    rows = {row["symbol"]: row for row in result["readings"]}
    require(requested and guards.selection(list(rows), requested), "Choose existing output symbols once.")
    readings = [rows[symbol] for symbol in requested]
    lines = working(op, readings, compact=compact)
    inputs = givens(op, args) if include_givens else []
    return dict(result, readings=readings, steps=inputs + lines["steps"], answer=lines["answer"])


def _call(value, catalogue):
    fields(value, "op title args")
    verbatim(value["title"], 110)
    op, args = value["op"], value["args"]
    require(isinstance(op, str) and op in catalogue, "Choose a declared operation for this library.")
    readings, result = evaluate(op, args)
    guard = "lean" if runtime.LEAN else "generated"
    source = (dict(backend="python", guardBackend=guard, approximate=True)
              if catalogue is NUMERICAL else dict(backend=guard))
    return dict(op=op, subject=catalogue[op]["subject"], readings=readings,
                steps=givens(op, args) + result["steps"], answer=result["answer"], **source)


def call(value):
    return _call(value, LIBRARY)


def python_call(value):
    return _call(value, NUMERICAL)
