"""Bind a generated two-variable system to names and units from its source."""
from fractions import Fraction

from ..drawing.graphics import GraphError
from ..lean import guards
from ..planner import obj
from ..subjects import library
from .confirmation import _rows, same_facts


def _schema():
    from ..mcp.core import sequence, text
    number = dict(type="number", minimum=-1000000, maximum=1000000)
    symbol = dict(type="string", enum=["x", "y"])
    column = obj(symbol=symbol, name=text(16), unit=text(10, 0),
                 coefficients=sequence(number, 2, 2))
    return obj(columns=sequence(column, 2, 2), totals=sequence(number, 2, 2),
               requested=sequence(symbol, 1, 2), evidence=text(1024))


def _facts(source, reading, schema):
    from ..mcp.readings import _conforms
    if not _conforms(reading, schema) or not guards.quoted(source, reading["evidence"]):
        raise GraphError("Specify two variables and both equations using original labels.")
    columns = reading["columns"]
    if not guards.distinct([" ".join(c["name"].split()) for c in columns]):
        raise GraphError("The two variables need distinct labels.")
    for col in columns:
        if col["name"] in library.OUTPUT_CHOICES["linear_system"] and col["name"] != col["symbol"]:
            raise GraphError("A variable cannot label a different column.")
        for label in (col["name"], col["unit"]):
            if label and (label != label.strip() or not label.isprintable() or not guards.quoted(source, label)):
                raise GraphError("Copy variable names and units from the source.")
    return [(c["symbol"], c["name"], c["unit"]) for c in columns]


def project(source, args, result, first, second, schema):
    """Recheck exact coefficients, complete variable identities and requested order."""
    facts = _facts(source, first, schema)
    witness = _facts(source, second, schema)
    slots = library.OUTPUT_CHOICES["linear_system"]
    shown = [r["symbol"] for r in result["readings"]]
    for reading in (first, second):
        declared = [c["symbol"] for c in reading["columns"]]
        if not guards.role_projection(slots, declared, _rows(facts), _rows(witness),
                                      reading["requested"], shown):
            raise GraphError("Independent variable names, coefficients or requested outputs disagree.")
        columns = {c["symbol"]: c for c in reading["columns"]}
        # An equation can change position only together with its right side.
        rows = zip(columns["x"]["coefficients"], columns["y"]["coefficients"],
                   reading["totals"], strict=True)
        supplied = [(args["a"], args["b"], args["r"]), (args["c"], args["d"], args["s"])]
        def exact(values):
            return [[str(Fraction(str(v))) for v in row] for row in values]
        if not same_facts(exact(supplied), exact(rows)):
            raise GraphError("Check the coefficients and total of each equation.")
    names = {k:dict(name=c["name"], unit=c["unit"]) for k,c in columns.items()}
    # Recompute from the protected inputs. A stale selection must never supply values.
    fresh = library.call(dict(op="linear_system", title="System", args=args))
    projected = library.select_outputs(fresh, args, shown)
    if projected["readings"] != result["readings"]:
        raise GraphError("The variable readings no longer match the system.")
    rows = []
    for row in projected["readings"]:
        slot = row["symbol"]
        name = names[slot]["name"]
        label = slot if name == slot else f"{slot} ({name})"
        rows.append(dict(row, displayName=label, unit=names[slot]["unit"]))
    lines = library.working("linear_system", rows)
    steps = library.givens("linear_system", args) + lines["steps"]
    if any(len(s) > guards.SKETCH_CAPTION_LIMIT for s in [*steps, lines["answer"]]):
        raise GraphError("The variable names and results do not fit the worksheet.")
    return dict(projected, readings=rows, steps=steps, answer=lines["answer"]), names


def bind(source, args, result, request, complete):
    from .completeness import Missing
    schema = _schema()
    question = Missing(instruction=(
        "Read the original source independently as two simultaneous linear equations. "
        "Never calculate the answers. For explicit x and y keep their identities. Otherwise "
        "assign x and y by first mention of the two unknown quantities in the source. "
        "Use a short distinct verbatim name for each unknown and the exact answer unit or "
        "counting word, empty only for a unitless result. List both equations in source order. "
        "For each unknown give its signed coefficient in each equation in that order. "
        "Give both right-hand sides in totals. Use the inherent coefficient of a bare "
        "variable or a term absent from one equation. List only requested symbols, in the "
        "order asked. Copy evidence verbatim. Return null for an unclear mapping, a "
        "conversion, missing data or an unsupported task."))
    question.add(("system",), schema)
    def read():
        return question.fill({}, request, complete, dict(request=source))["system"]
    return project(source, args, result, read(), read(), schema)
