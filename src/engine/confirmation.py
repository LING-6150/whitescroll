"""Confirm model-derived facts without disclosing proposed answers to the reader."""
import json
from copy import deepcopy

from ..drawing.graphics import GraphError
from ..lean import guards


def _rows(values):
    # Typed rows keep direction, position, multiplicity and literal boundaries.
    # An adapter must include an ordinal when row order is meaningful.
    return [json.dumps(row, ensure_ascii=False, allow_nan=False, sort_keys=True,
                       separators=(",", ":")) for row in values]


def agree(before, after, requested, witness, projected):
    """Compare two available readings with an unchanged projection."""
    return guards.confirmation(*map(_rows, (before, after, requested, witness, projected)))


def confirm(subject, draft, requested, *, project, protected, reread, revise, evidence=None):
    """Permit one scoped change only after a fresh, independent reading agrees.

    Callers bind both readings to the same original request. Neither a disagreement
    nor a failed projection can trigger a weaker comparison or a second edit.
    """
    before = _rows(protected(draft))
    wanted = _rows(requested)
    observed = _rows(project(draft))
    changed = sorted(observed) != sorted(wanted)
    if changed:
        witness = _rows(reread())
        if not guards.confirmation(before, before, wanted, witness, wanted):
            raise GraphError(f"Independent readings disagree on {subject}.")
        result = revise(deepcopy(draft))
        observed = _rows(project(result))
    else:
        result, witness = draft, observed
    if not guards.confirmation(before, _rows(protected(result)), wanted, witness, observed):
        raise GraphError(f"Could not confirm {subject} without changing protected inputs.")
    if evidence is not None:
        evidence.setdefault("confirmations", []).append(
            dict(subject=subject, facts=len(wanted), readings=1+int(changed), revised=changed))
    return result
