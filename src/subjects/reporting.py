"""Typed display policy for numerical results. Keep the original estimate intact."""
from fractions import Fraction
from math import isqrt

from ..drawing.figures import array, fields, require
from ..lean import guards, runtime


# Numerical outputs have a twelve-significant-digit default display. Up to
# nine fractional places may be selected independently per result. Refuse
# requests whose last displayed digit lies beyond that precision budget.
MAX_PLACES = 9
SIGNIFICANT_DIGITS = 12


# The scale table is generated from the Lean unit specification. A coordinate
# unit denotes one length, even when its only use is a squared result.
LENGTHS = tuple(k for k,(dimension,_) in runtime.WORKSHEET_SCALES.items() if dimension == "length")


def length_unit(unit):
    return not unit or unit.isalpha() and (unit not in runtime.WORKSHEET_SCALES or unit in LENGTHS)


def unit_binding(literal, symbol):
    """Require the same scale for literal symbols. Unknown spellings stay literal."""
    if not length_unit(literal) or not length_unit(symbol):
        return False
    if literal == symbol:
        return True
    return bool(literal and literal not in LENGTHS and symbol in LENGTHS)


def policy(spec, report):
    fields(report, "lengthUnit rounding")
    unit = report["lengthUnit"]
    require(isinstance(unit,str) and (not unit or spec.get("lengthInputs") and unit in LENGTHS),
            "Supply one shared length symbol only for a homogeneous length worksheet.")
    symbols = [s for s,_,_ in spec["outputs"]]
    rows = array(report["rounding"],0,len(symbols))
    for row in rows:
        fields(row,"symbol places")
        require(isinstance(row["symbol"],str) and type(row["places"]) is int and
                runtime.contains(0,MAX_PLACES,True,True,row["places"]),
                "Use a declared output and a supported number of decimal places.")
    require(guards.selection(symbols,[r["symbol"] for r in rows]),
            "Specify precision once per declared output symbol.")
    return unit, {r["symbol"]:r["places"] for r in rows}


def display_estimate(estimate, places):
    if places is None:
        value = format(estimate, f".{SIGNIFICANT_DIGITS}g") if estimate else "0"
        # An apparent integer can hide a strict bound.
        return repr(estimate) if not estimate.is_integer() and float(value).is_integer() else value
    # Use the shortest round-trip decimal for the binary64 estimate. The
    # guard certifies the presentation of that decimal, not a transcendental.
    scaled = abs(Fraction(str(estimate))) * 10**places
    return _fixed(scaled, estimate < 0, places)


def display_exact(factor, root, places):
    """Round a rational times a square root without converting to binary64."""
    # Truncation in half-ticks preserves both the integer part and which
    # side of the midpoint the exact value occupies, including ties.
    square = (2 * factor * 10**places)**2 * root
    n, d = square.as_integer_ratio()
    half_ticks = isqrt(n // d)
    require(runtime.root_floor(n,d,half_ticks), "Unverified square root interval.")
    return _fixed(Fraction(half_ticks,2), factor < 0, places, exact=True)


def _fixed(scaled, negative, places, *, exact=False):
    n, d = scaled.as_integer_ratio()
    magnitude = (2*n + d) // (2*d)
    require((exact or magnitude < 10**SIGNIFICANT_DIGITS) and runtime.nearest_magnitude(n,d,magnitude),
            "Requested precision exceeds the available estimate.")
    digits = str(magnitude).zfill(places+1)
    value = digits[:-places] + "." + digits[-places:] if places else digits
    return "-" + value if negative and magnitude else value


def output_unit(spec, position, fixed, length):
    if not length:
        return fixed
    power = spec["lengthPowers"][position]
    return ("",length,length+"²")[power] if power else fixed
