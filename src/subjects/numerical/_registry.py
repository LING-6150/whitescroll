"""Trusted numerical kernels share their argument order with the Lean declarations."""
from fractions import Fraction
from functools import wraps
from typing import NamedTuple
from inspect import signature
from math import radians, sin, log, log1p

from ...lean.generated.numerical_rules import CONTRACTS, PRESENTATIONS

KERNELS = {}
NUMERICAL = {}


class PiFactors(NamedTuple):
    """Exact rational coefficients, before estimating the common factor π."""
    values: tuple[Fraction, ...]


def worksheet(*outputs):
    """Bind one Python implementation and its display formulas to a typed contract."""
    def register(fn):
        op = fn.__name__
        spec = CONTRACTS[op]
        params = signature(fn)
        if (op in KERNELS or not 1 <= len(outputs) <= 3 or not fn.__doc__
                or len(PRESENTATIONS[op]["inputs"]) != len(spec["inputs"]) + 2 * len(outputs)
                or spec["subject"] != fn.__module__.rsplit(".", 1)[-1]
                or list(params.parameters) != [p[0] for p in spec["inputs"]]):
            raise RuntimeError(f"Incorrect numerical signature for {op}.")
        if "lengthInputs" in spec and (len(spec["lengthPowers"]) != len(outputs)
                or any(power and row[1] for power,row in zip(spec["lengthPowers"],outputs))):
            raise RuntimeError(f"Invalid output dimensions for {op}.")
        KERNELS[op] = fn
        NUMERICAL[op] = dict(spec, description=fn.__doc__, outputs=[list(row) for row in outputs])

        @wraps(fn)
        def checked(*args, **kwargs):
            from ..library import python_call
            return python_call(dict(op=op, title=fn.__doc__, args=params.bind(*args, **kwargs).arguments))
        return checked
    return register


def sin_deg(degrees):
    # Reduce the exact phase first, including exact zeros on the axes.
    turn = degrees % 360
    return sin(radians(min(turn, 180-turn))) if turn < 180 else -sin(radians(min(turn-180, 360-turn)))


def cos_deg(degrees):
    return sin_deg(90 - degrees)


def ln(x):
    # Subtract one before conversion so a ratio close to one keeps its significant digits.
    return log1p(float(x - 1)) if 0.5 <= x <= 2 else log(x)
