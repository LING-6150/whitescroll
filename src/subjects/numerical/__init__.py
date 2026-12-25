"""Importable worksheet API for the six Whitescroll subjects.

Use solve(subject, op, **inputs) for any numerical or exact worksheet. Numerical
functions are also available on the corresponding subject module.
"""
from ...lean.generated.library_rules import LIBRARY
from ...lean.generated.numerical_rules import CONTRACTS
from ._registry import KERNELS, NUMERICAL
from . import classical, relativity, quantum, mathematics, chemistry, biology

if NUMERICAL.keys() != CONTRACTS.keys() or NUMERICAL.keys() & LIBRARY.keys():
    raise RuntimeError("Numerical operations must be complete and unique.")

WORKSHEETS = {**LIBRARY, **NUMERICAL}


def solve(subject, op, **inputs):
    """Resolve an explicit subject and operation. Use the same handler as MCP."""
    from ..library import call, python_call
    if not isinstance(op, str) or op not in WORKSHEETS or WORKSHEETS[op]["subject"] != subject:
        raise ValueError("Choose an operation belonging to this subject.")
    return (python_call if op in NUMERICAL else call)(dict(op=op, title=op, args=inputs))
