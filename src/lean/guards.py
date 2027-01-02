"""Typed boundaries for the shared Lean guards. Keep user text and IDs verbatim."""
import json

from .generated import annotation_rules, flow_rules, guard_rules as ids, intent_rules as intent
from .runtime import Rule

COMPONENTS, DEVICES = ids.COMPONENTS, ids.DEVICES
STEP_VIEWS, FIRST_VIEWS = ids.STEP_VIEWS, ids.FIRST_VIEWS

SELECTABLE_KINDS = ids.SELECTABLE_KINDS
object_kind = Rule("guard", ids.object_kind, 2)
recognized_marks = Rule("guard", ids.recognized_marks, 6)
pending_captions = Rule("guard", ids.pending_captions, 7)
explanation = Rule("guard", ids.explanation, 3)
more_givens = Rule("guard", ids.more_givens, 2)
incomplete_goal = Rule("guard", ids.incomplete_goal, 6)
continued_steps = Rule("guard", ids.continued_steps, 5)

distinct = Rule("guard", ids.distinct_ids, 1)
one_target = Rule("guard", ids.one_target, 1)
redundant_tag = Rule("guard", ids.redundant_tag, 3)
shared_junction = Rule("guard", ids.shared_junction, 4)
result_binding = Rule("guard", ids.result_binding, 3)
confirmation = Rule("guard", ids.confirmation, 5)
confirmed_subset = Rule("guard", ids.confirmed_subset, 6)
reviewed = Rule("guard", ids.reviewed, 5)
caption_groups = Rule("guard", ids.caption_groups, 5)
VOCABULARIES = annotation_rules.VOCABULARIES
classified = Rule("language", annotation_rules.classified, 2)
bar_binding = Rule("language", annotation_rules.bar_binding, 3)
colors = Rule("language", annotation_rules.colors, 1)
count_caption = Rule("language", annotation_rules.count_caption, 4)
work_unit = Rule("language", annotation_rules.work_unit, 3)
plot_unit = Rule("language", annotation_rules.plot_unit, 5)
plot_series = Rule("guard", ids.plot_series, 3)
same_ids = Rule("guard", ids.same_ids, 2)
premise_scope = Rule("guard", ids.premise_scope, 2)
quantity_comparison = Rule("guard", ids.quantity_comparison, 2)
scale_trend = Rule("guard", ids.scale_trend, 3)
mean_weight = Rule("guard", ids.mean_weight, 3)
quiz_revision = Rule("guard", ids.quiz_revision, 5)
ratio_display = Rule("guard", ids.ratio_display, 6)
uniform_multiplicity = Rule("guard", ids.uniform_multiplicity, 2)
role_projection = Rule("guard", ids.role_projection, 6)
result_coverage = Rule("guard", ids.result_coverage, 4)
stage_vertex = Rule("guard", ids.stage_vertex, 3)
selection = Rule("guard", ids.selection, 2)
same_boundary = Rule("guard", ids.same_boundary, 2)
plain_link = Rule("guard", ids.plain_link, 2)
separate_link = Rule("guard", ids.separate_link, 3)
display_evidence = Rule("guard", ids.display_evidence, 2)
inline_stop = Rule("guard", ids.inline_stop, 4)
scoped_partition = Rule("guard", ids.scoped_partition, 3)
bound_references = Rule("guard", ids.bound_references, 2)
theorem_outline = Rule("guard", ids.theorem_outline, 3)
placement_pair = Rule("guard", ids.placement_pair, 2)
card_schedule = Rule("guard", ids.card_schedule, 3)
edit_list = Rule("guard", ids.edit_list, 2)
mark_direction = Rule("guard", ids.mark_direction, 2)
permutation = Rule("guard", ids.permutation, 2)
disjoint = Rule("guard", ids.disjoint, 2)
branching = Rule("guard", ids.branching, 1)
terminals = Rule("guard", ids.terminals, 2)
distribution = Rule("guard", ids.distribution, 4)
open_transport = Rule("guard", ids.open_transport, 8)
annotation_cover = Rule("guard", ids.annotation_cover, 6)
mark_display = Rule("guard", ids.mark_display, 4)
polarity = Rule("guard", ids.polarity, 4)
loads = Rule("guard", ids.loads, 3)
circuit_partition = Rule("guard", ids.circuit_partition, 4)
route_cover = Rule("guard", ids.route_cover, 6)
powered_on_path = Rule("guard", ids.powered_on_path, 3)
parallel_resistors = Rule("guard", ids.parallel_resistors, 3)
loaded_branch = Rule("guard", ids.loaded_branch, 2)
simple_edges = Rule("guard", ids.simple_edges, 3)
ordered_rows = Rule("guard", ids.ordered_rows, 2)
same_rows = Rule("guard", ids.same_rows, 2)
no_switch = Rule("guard", ids.no_switch, 3)
switch_change = Rule("guard", ids.switch_change, 5)
stays = Rule("graph", intent.stays, 2)
stay_repair = Rule("graph", intent.stay_repair, 6)
complete_path = Rule("graph", intent.complete_path, 2)
_quoted = Rule("language", intent.quoted, 2)
clarification = Rule("language", intent.clarification, 4)
shows_unit = Rule("language", intent.shows_unit, 1)
answer_only = Rule("language", intent.answer_only, 1)
omitted_unit = Rule("language", intent.omitted_unit, 5)
_label_series = Rule("language", intent.label_series, 4)
stage_labels = Rule("language", intent.stage_labels, 3)
flow_diagram = Rule("language", intent.flow_diagram, 3)
flow_reading = Rule("language", flow_rules.flow_reading, 2)
flow_instructions = Rule("graph", flow_rules.flow_instructions, 3)
flow_binding = Rule("graph", flow_rules.flow_binding, 7)
caption = Rule("language", intent.caption, 6)
_stage_labels = Rule("guard", ids.stage_labels, 1)
SERIES_NAME_LIMIT = ids.SERIES_NAME_LIMIT
series_names = Rule("guard", ids.series_names, 1)
SKETCH_CAPTION_LIMIT = ids.SKETCH_CAPTION_LIMIT
sketch_captions = Rule("guard", ids.sketch_captions, 1)
word_apostrophe = Rule("guard", ids.word_apostrophe, 3)
passage_frame = Rule("guard", ids.passage_frame, 2)
caption_frame = Rule("guard", ids.caption_frame, 3)
AXIS_LABEL_LIMIT = ids.AXIS_LABEL_LIMIT
uncertain_reading = Rule("guard", ids.uncertain_reading, 2)
axis_labels = Rule("guard", ids.axis_labels, 1)
_path_labels = Rule("guard", ids.path_labels, 1)
_framing = Rule("guard", ids.framing, 1)


def framing(views, size):
    return (isinstance(views, list) and len(views) == size
            and all(isinstance(v, str) for v in views) and _framing(views))


def valid_cards(layout, schedule, count):
    """Project a typed card mask onto its ordered step positions."""
    if (not isinstance(layout, str) or not isinstance(schedule, list) or len(schedule) != count
            or not all(type(show) is bool for show in schedule)):
        return False
    steps = [str(i) for i in range(1, count + 1)]
    return card_schedule([layout], steps, [s for s, show in zip(steps, schedule) if show])


def caption_guard(op):
    if op == "workflow":
        return ids.STAGE_LABEL_LIMIT, _stage_labels
    if op in ("flow", "circuit"):
        return ids.PATH_LABEL_LIMIT, _path_labels
    raise ValueError("Unknown study caption type.")


def category_key(row):
    """Extract one typed category from a closed MCP occurrence row."""
    fields = row.keys() - {"id"}
    if len(fields) != 1:
        raise ValueError("Use one classification per occurrence.")
    key = next(iter(fields))
    return key, row[key]


def quoted(source, excerpt):
    """Reject blank evidence without trimming or normalizing the matched text."""
    return (isinstance(source, str) and isinstance(excerpt, str) and bool(excerpt.strip())
            and _quoted(source, excerpt))


def spelling(source, draft, copy):
    """Compare typed labels. Only the exact source spelling can be published."""
    return label_series(source, [draft], [copy])


def field_citation(fields, evidence):
    """Recognize a field ID followed by a JSON string containing its exact excerpt."""
    if not isinstance(fields, dict) or not isinstance(evidence, str):
        return None
    key, separator, encoded = evidence.partition(": ")
    if not separator or key not in fields or not isinstance(fields[key], str) or not encoded.startswith('"'):
        return None
    try:
        excerpt = json.loads(encoded)
    except ValueError:
        return None
    if isinstance(excerpt, str) and excerpt.strip() and excerpt in fields[key] and quoted(fields[key], excerpt):
        return key
    return None


def label_series(source, draft, copy, *, numbered=False):
    """Send the source once. Keep literal and folded spellings paired by index."""
    if (type(numbered) is not bool or not isinstance(draft, list) or not isinstance(copy, list)
            or not all(isinstance(s, str) and s.strip() for s in (source, *draft, *copy))):
        return False
    def paired(names):
        return [(name, name.casefold()) for name in names]
    return _label_series(source, paired(draft), paired(copy), numbered)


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
