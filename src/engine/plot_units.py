"""Bind a model-generated plot's value axis to a blind reading of the source."""
from copy import deepcopy
from fractions import Fraction

from ..drawing import GraphError
from ..lean import guards, runtime as rules
from .confirmation import confirm_display


ORIGINALS = """
For a requested conversion keep ALL original numeric values in order, including any
reference. Give the requested display unit. Never compute the converted numbers.
"""

INSTRUCTIONS = """Identify the value axis of the requested chart. Give the original
ordinates or bar lengths in plotting order. Include a stated initial level first
and signed changes as supplied. Exclude x coordinates and results. Reference is
the original numeric reference level, or null if no guide was requested."""

PARTS = """Read the source amounts of a partition independently of any chart.
In values give each explicitly stated part amount in listed order, skipping the
unknown part. Put an explicitly stated whole in reference, otherwise null. Do not
sum, infer a remainder, include a sector angle or convert units. Check the unit of
each amount including the whole. A shared heading can specify a common measurement
unit. A noun naming the subject alone never supplies a suffix for bare counts.
For incompatible dimensions or different scales return status unclear. A partition
cannot mix scales or drop units. The following axis fields refer to the amounts."""

HORIZONTAL = """Identify ONLY the horizontal numeric coordinates of the requested graph.
Give the x values in plotting order, never the heights or elapsed differences. Use
reference null. Copy the exact horizontal quantity name as subject, excluding the unit.
Only units stated for this axis apply. Never infer a unit from the name of a quantity."""

FIELDS = """
Return reading with plotMeasure and evidence. For evidence copy one short continuous
excerpt containing the FIRST original reading on this axis. Never join separate excerpts.
subject: copy the first explicit quantity name for this axis from the original data.
Preserve its exact spelling and case. Otherwise give the head noun naming what is
counted or measured. Use "" if absent or identified only by axis position or by
generic words for readings, numbers or coordinates. Never borrow the other axis's subject.
Exclude determiners, quantity words and category names. Ignore other axes. If both
axes change scale, give only this axis's original readings and target.
values: the original numbers on this axis in order. Keep reference separate.
scale: select exactly one form.
* {"role":"bare"} for unlabeled numbers, including counts with a topic alone.
* {"role":"count","target":...,"basis":...} only for a noun or classifier attached
to an amount (including a guide) or explicitly requested as a suffix. When a
classifier precedes the subject, copy the classifier alone as the shared target
and the noun alone as subject. Preserve the whole amount in basis.
* {"role":"measure","target":...,"basis":...,"inputUnits":[...]} for measurements.
Give the original unit symbol once for a shared input scale. For mixed scales supply
one input unit per value in the same order, then the reference unit if present.
target is the exact requested display symbol or the shared unit. For basis copy the
shortest continuous phrase naming the target for this axis, including the display
instruction or a single amount with its unit. For a shared instruction copy it whole,
including other symbols between its words. Preserve capitalization and punctuation.
An instruction to label values alone requires no suffix. Never use a topic as
evidence of a suffix. Never convert or calculate. For mixed
scales without an explicit output unit or ambiguous quantities use status unclear."""


def validate_measure(measure):
    """Check typed claims even for a standalone validate_operands call."""
    scale = measure["scale"]
    subject, role = measure["subject"], scale["role"]
    target, basis = scale.get("target", ""), scale.get("basis", "")
    n = len(measure["values"]) + int(measure["reference"] is not None)
    units = scale.get("inputUnits", [target])
    if len(units) == 1:
        units = units * n
    if len(units) != n:
        raise GraphError("Give one shared input unit or a unit for every value and guide.")
    if any(s and not s.strip() for s in (subject, target, basis, *units)):
        raise GraphError("Use verbatim names and unit evidence.")
    if target and (not guards.quoted(basis, target) or basis in (target, subject)):
        raise GraphError("Quote the amount or display instruction that specifies the unit.")
    if not all(guards.plot_unit(role, subject, u, target, target) for u in set(units)):
        raise GraphError("The source and display units must describe the same quantity.")
    return dict(subject=subject, role=role, target=target, units=units,
                values=[str(_exact(v)) for v in measure["values"]],
                reference=None if measure["reference"] is None else str(_exact(measure["reference"])))


def _exact(value):
    return Fraction(str(value))


def _convert(value, symbol, target):
    if symbol == target:
        return value
    # The Lean role and family check precedes this lookup, including at zero.
    p, q = (rules.WORKSHEET_SCALES[s][1] for s in (symbol, target))
    scaled = _exact(value) * p / q
    result = int(scaled) if scaled.denominator == 1 else float(scaled)
    if not rules.unit_scale(_exact(value), p, _exact(result), q):
        raise GraphError("The converted value cannot be displayed exactly.")
    return result


def _values(args, horizontal=False):
    if "points" in args:
        return [x if horizontal else y for x, y in args["points"]]
    prefix = [] if args["initial"] is None else [args["initial"]]
    return [*prefix, *args["changes" if "changes" in args else "readings"]]


def _replace_values(args, values, reference, horizontal=False):
    result = deepcopy(args)
    if "points" in args:
        result["points"] = [[v, y] if horizontal else [x, v]
                            for (x, y), v in zip(args["points"], values, strict=True)]
    else:
        if args["initial"] is not None:
            result["initial"], *values = values
        result["changes" if "changes" in args else "readings"] = values
        if args.get("guide") is not None:
            result["guide"]["value"] = reference
    return result


def _scaled(values, reference, measure):
    target, units = measure["target"], measure["units"]
    amounts = [_convert(v, u, target) for v, u in zip(values, units[:len(values)], strict=True)]
    return amounts, None if reference is None else _convert(reference, units[-1], target)


def originals(args, measure, evidence, *, horizontal=False):
    """Bind either representation to one source before comparing chart operands."""
    if all(u == measure["target"] for u in measure["units"]):
        return args
    guide = args.get("guide")
    values, reference = measure["raw"]
    if guide is None:
        # A missing guide is a separate display decision, confirmed independently.
        reference = None

    def rows(amounts, level):
        return [*(str(_exact(v)) for v in amounts),
                "reference" if level is None else "reference:" + str(_exact(level))]

    observed = rows(_values(args, horizontal), None if guide is None else guide["value"])
    source = rows(values, reference)
    displayed = rows(*_scaled(values, reference, measure))
    if not guards.plot_series(observed, source, displayed):
        raise GraphError("Use the original series or its exact conversion in one display unit.")
    if guards.ordered_rows(observed, source):
        return args
    if args.get("unit", measure["target"]) != measure["target"]:
        raise GraphError("The converted values need the requested display unit.")
    if evidence is not None:
        evidence["convertedSeries"] = evidence.get("convertedSeries", 0) + 1
    return _replace_values(args, list(values), reference, horizontal)


def _project(args, measure, *, horizontal=False):
    """Write only the confirmed value axis. Preserve order, marks and all other axes."""
    from ..drawing import data_plots, graphics
    target = measure["target"]
    guide = args.get("guide")
    reference = None if guide is None else guide["value"]
    scaled = _scaled(_values(args, horizontal), reference, measure)
    result = _replace_values(args, *scaled, horizontal)
    if "points" in args:
        label = "xLabel" if horizontal else "yLabel"
        if measure["role"] == "bare" and label in args:
            if measure["subject"]:
                result[label] = measure["subject"]
            else:
                del result[label]
        elif target and (measure["role"] == "count" or not args.get(label)
                         or args[label] in measure["units"]):
            result[label] = target
        if not horizontal and args.get("change", {}).get("kind") in ("rise", "fall"):
            result["change"]["unit"] = target
        graphics.normalize(result)
    else:
        result["unit"] = target
        data_plots.bar_data(result)
    return result


def extract(source, reading):
    if "plotMeasure" not in reading or not guards.quoted(source, reading["evidence"]):
        raise GraphError("Specify what the chart measures and the unit to display.")
    m = reading["plotMeasure"]
    facts = validate_measure(m)
    for literal in (m["subject"], m["scale"].get("basis", ""), *facts["units"]):
        if literal and not guards.quoted(source, literal):
            raise GraphError("Copy the original subject, units and their evidence verbatim.")
    return dict(facts, raw=(m["values"], m["reference"]))


def check_partition(args, measure, evidence):
    """Bind the confirmed parts to original quantities in one literal unit, without conversion."""
    values = [str(_exact(p["value"])) for p in args["parts"] if p["value"] is not None]
    total = args["total"]
    reference = [] if total is None else [str(_exact(total))]
    observed = [] if measure["reference"] is None else [measure["reference"]]
    if (not guards.ordered_rows(values, measure["values"])
            or not guards.ordered_rows(reference, observed)):
        raise GraphError("The part amounts and any stated total must match the source in order.")
    # extract has already checked the scale, source citations and count role.
    # A partition has no conversion step. The display and every input must agree.
    if not guards.ordered_rows([measure["target"], *measure["units"]],
                               [args["unit"]] * (1 + len(values) + len(reference))):
        raise GraphError("Supply the parts and total in a single common unit.")
    if evidence is not None:
        evidence["plotMeasure"] = {k: measure[k] for k in ("role", "subject", "target", "units")}


def annotate(args, requested, reported_units, reread, alias, evidence, *, source, horizontal=False):
    """A correction requires two independent annotations of the same ordered quantities."""
    axis = "xLabel" if horizontal else "yLabel" if "points" in args else "unit"
    shown = args.get(axis, "")
    guide = args.get("guide")
    values = [str(_exact(v)) for v in _values(args, horizontal)]
    reference = None if guide is None else str(_exact(guide["value"]))

    role, subject, target = (requested[k] for k in ("role", "subject", "target"))
    units = requested["units"]
    claims = [shown, *reported_units]
    # The generated value-axis title is not an extra measurement. Restore
    # the actual count suffix only after independent agreement on the full
    # series, subject and scale. Never reinterpret an explicit unit.
    restore_count = (role == "count" and "points" in args and bool(shown)
                     and shown not in rules.WORKSHEET_SCALES and not guards.quoted(source, shown))
    change = args.get("change", {})
    if not horizontal and change.get("kind") in ("rise", "fall"):
        claims.append(change["unit"])
    for index, claim in enumerate(claims):
        # Only the generated axis caption is revisable. Keep count suffixes,
        # change units and explicit source labels protected on both axes.
        if index == 0 and restore_count:
            claim = target
        if (index == 0 and "points" in args and role == "bare" and claim
                and not guards.quoted(source, claim)):
            claim = subject
        # A generated count caption can name the subject or attach its classifier.
        # Only literal source captions qualify. Keep the original claims in the
        # display projection so a different suffix must be independently reread.
        if (index <= len(reported_units) and claim and claim != target
                and guards.quoted(source, claim)
                and guards.count_caption(role, subject, target, claim)):
            claim = target
        # Resolve a descriptive caption before validating its canonical unit.
        # A known input symbol is never reinterpreted as an alias.
        if (role == "measure" and claim and claim != target and claim not in units
                and (claim == shown or all(u == target for u in units))):
            alias(claim, target)
            claim = target
        if not all(guards.plot_unit(role, subject, u, target, claim) for u in set(units)):
            raise GraphError("The chart subject and measurement labels disagree.")

    draft = dict(requested, values=values, reference=reference)
    # The draft represents raw inputs. If any displayed unit differs or any
    # scale changes, bind the entire annotation to a second source-only read.
    draft["display"] = claims + units

    def choices(data):
        display = [data["target"]] * len(draft["display"])
        if "points" in args and data["role"] == "bare" and shown:
            display[0] = data["subject"]
        return [[data["subject"], data["role"], data["units"], data["target"]],
                data.get("display", display)]

    def revise(data, wanted):
        data["display"] = wanted[1]
        return data

    confirmed = confirm_display("horizontal units" if horizontal else "plot units", draft, requested,
                                protected=lambda d: [d["values"], d["reference"]],
                                choices=choices, reread=reread, revise=revise, evidence=evidence)
    result = _project(args, confirmed, horizontal=horizontal)
    if role == "count" and result.get(axis) != confirmed["display"][0]:
        raise GraphError("The displayed count unit differs from the confirmed axis.")
    if evidence is not None:
        evidence["horizontalMeasure" if horizontal else "plotMeasure"] = dict(
            role=role, subject=subject, target=target, units=units)
        if target and not horizontal:
            evidence["confirmedUnit"] = target
    return args if result == args else result
