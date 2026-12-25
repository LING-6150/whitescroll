"""Typed boundaries for the shared Lean guards. Keep user text and IDs verbatim."""
from .generated import guard_rules as ids, intent_rules as intent
from .runtime import Rule

COMPONENTS, DEVICES = ids.COMPONENTS, ids.DEVICES
STEP_VIEWS, FIRST_VIEWS = ids.STEP_VIEWS, ids.FIRST_VIEWS

distinct = Rule("guard", ids.distinct_ids, 1)
confirmation = Rule("guard", ids.confirmation, 5)
same_ids = Rule("guard", ids.same_ids, 2)
selection = Rule("guard", ids.selection, 2)
permutation = Rule("guard", ids.permutation, 2)
disjoint = Rule("guard", ids.disjoint, 2)
branching = Rule("guard", ids.branching, 1)
terminals = Rule("guard", ids.terminals, 2)
polarity = Rule("guard", ids.polarity, 4)
loads = Rule("guard", ids.loads, 3)
circuit_partition = Rule("guard", ids.circuit_partition, 4)
loaded_branch = Rule("guard", ids.loaded_branch, 2)
ordered_circuit = Rule("guard", ids.ordered_circuit, 2)
unordered_circuit = Rule("guard", ids.unordered_circuit, 2)
no_switch = Rule("guard", ids.no_switch, 3)
stays = Rule("graph", intent.stays, 2)
stay_repair = Rule("graph", intent.stay_repair, 6)
complete_path = Rule("graph", intent.complete_path, 2)
_quoted = Rule("language", intent.quoted, 2)
_stage_labels = Rule("guard", ids.stage_labels, 1)
_path_labels = Rule("guard", ids.path_labels, 1)
_framing = Rule("guard", ids.framing, 1)


def framing(views, size):
    return (isinstance(views, list) and len(views) == size
            and all(isinstance(v, str) for v in views) and _framing(views))


def caption_guard(op):
    if op == "workflow":
        return ids.STAGE_LABEL_LIMIT, _stage_labels
    if op in ("flow", "circuit"):
        return ids.PATH_LABEL_LIMIT, _path_labels
    raise ValueError("Unknown study caption type.")


def quoted(source, excerpt):
    """Reject blank evidence without trimming or normalizing the matched text."""
    return (isinstance(source, str) and isinstance(excerpt, str) and bool(excerpt.strip())
            and _quoted(source, excerpt))


def routes(value, names=None, *, minimum=2):
    """Validate untrusted route shapes before passing IDs to the worker."""
    return (isinstance(value, list) and bool(value)
            and all(isinstance(p, list) and len(p) >= minimum and all(
                isinstance(k, str) and (names is None or k in names) for k in p) for p in value))


def covered(paths, labels):
    return same_ids(list(labels), [k for p in paths for k in p])


def endpoint_pair(paths):
    """Return a common directed terminal pair only for consistent routes."""
    if terminals([p[0] for p in paths], [p[-1] for p in paths]):
        return paths[0][0], paths[0][-1]


def neighbors(edges, role):
    """A stationary event is not a second physical connection."""
    adjacent = {}
    for a, b, *_ in edges:
        if a != b:
            node, other = (a,b) if role == "split" else (b,a)
            adjacent.setdefault(node, []).append(other)
    return adjacent


def junctions(adjacent):
    return [node for node, group in adjacent.items() if len(group) >= 2 and branching(group)]
