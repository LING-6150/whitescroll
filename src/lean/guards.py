"""Typed boundaries for the shared Lean guards. Keep user text and IDs verbatim."""
import json

from .generated import annotation_rules, flow_rules, guard_rules as ids, intent_rules as intent
from .runtime import Rule

COMPONENTS, DEVICES = ids.COMPONENTS, ids.DEVICES
STEP_VIEWS, FIRST_VIEWS = ids.STEP_VIEWS, ids.FIRST_VIEWS

STATEMENT_AXES = ids.STATEMENT_AXES
QUIZ_FIELDS = ids.QUIZ_FIELDS
SELECTABLE_KINDS = ids.SELECTABLE_KINDS
object_kind = Rule("guard", ids.object_kind)
recognized_marks = Rule("guard", ids.recognized_marks)
pending_captions = Rule("guard", ids.pending_captions)
explanation = Rule("guard", ids.explanation)
more_givens = Rule("guard", ids.more_givens)
incomplete_goal = Rule("guard", ids.incomplete_goal)
continued_steps = Rule("guard", ids.continued_steps)

distinct = Rule("guard", ids.distinct_ids)
one_target = Rule("guard", ids.one_target)
redundant_tag = Rule("guard", ids.redundant_tag)
shared_junction = Rule("guard", ids.shared_junction)
result_binding = Rule("guard", ids.result_binding)
confirmation = Rule("guard", ids.confirmation)
confirmed_subset = Rule("guard", ids.confirmed_subset)
reviewed = Rule("guard", ids.reviewed)
caption_groups = Rule("guard", ids.caption_groups)
VOCABULARIES = annotation_rules.VOCABULARIES
classified = Rule("language", annotation_rules.classified)
bar_binding = Rule("language", annotation_rules.bar_binding)
colors = Rule("language", annotation_rules.colors)
count_caption = Rule("language", annotation_rules.count_caption)
work_unit = Rule("language", annotation_rules.work_unit)
plot_unit = Rule("language", annotation_rules.plot_unit)
plot_series = Rule("guard", ids.plot_series)
same_ids = Rule("guard", ids.same_ids)
premise_scope = Rule("guard", ids.premise_scope)
quantity_comparison = Rule("guard", ids.quantity_comparison)
scale_trend = Rule("guard", ids.scale_trend)
mean_weight = Rule("guard", ids.mean_weight)
quiz_only = Rule("guard", ids.quiz_only)
quiz_revision = Rule("guard", ids.quiz_revision)
ratio_display = Rule("guard", ids.ratio_display)
uniform_multiplicity = Rule("guard", ids.uniform_multiplicity)
role_projection = Rule("guard", ids.role_projection)
result_coverage = Rule("guard", ids.result_coverage)
stage_vertex = Rule("guard", ids.stage_vertex)
selection = Rule("guard", ids.selection)
same_boundary = Rule("guard", ids.same_boundary)
plain_link = Rule("guard", ids.plain_link)
separate_link = Rule("guard", ids.separate_link)
display_evidence = Rule("guard", ids.display_evidence)
inline_stop = Rule("guard", ids.inline_stop)
scoped_partition = Rule("guard", ids.scoped_partition)
bound_references = Rule("guard", ids.bound_references)
theorem_outline = Rule("guard", ids.theorem_outline)
placement_pair = Rule("guard", ids.placement_pair)
card_schedule = Rule("guard", ids.card_schedule)
edit_list = Rule("guard", ids.edit_list)
mark_direction = Rule("guard", ids.mark_direction)
permutation = Rule("guard", ids.permutation)
disjoint = Rule("guard", ids.disjoint)
branching = Rule("guard", ids.branching)
terminals = Rule("guard", ids.terminals)
distribution = Rule("guard", ids.distribution)
open_transport = Rule("guard", ids.open_transport)
annotation_cover = Rule("guard", ids.annotation_cover)
mark_display = Rule("guard", ids.mark_display)
polarity = Rule("guard", ids.polarity)
loads = Rule("guard", ids.loads)
circuit_partition = Rule("guard", ids.circuit_partition)
route_cover = Rule("guard", ids.route_cover)
powered_on_path = Rule("guard", ids.powered_on_path)
parallel_resistors = Rule("guard", ids.parallel_resistors)
loaded_branch = Rule("guard", ids.loaded_branch)
simple_edges = Rule("guard", ids.simple_edges)
ordered_rows = Rule("guard", ids.ordered_rows)
same_rows = Rule("guard", ids.same_rows)
no_switch = Rule("guard", ids.no_switch)
switch_change = Rule("guard", ids.switch_change)
stays = Rule("graph", intent.stays)
stay_repair = Rule("graph", intent.stay_repair)
complete_path = Rule("graph", intent.complete_path)
_quoted = Rule("language", intent.quoted)
clarification = Rule("language", intent.clarification)
shows_unit = Rule("language", intent.shows_unit)
answer_only = Rule("language", intent.answer_only)
omitted_unit = Rule("language", intent.omitted_unit)
_label_series = Rule("language", intent.label_series)
stage_labels = Rule("language", intent.stage_labels)
flow_diagram = Rule("language", intent.flow_diagram)
flow_reading = Rule("language", flow_rules.flow_reading)
flow_instructions = Rule("graph", flow_rules.flow_instructions)
flow_binding = Rule("graph", flow_rules.flow_binding)
caption = Rule("language", intent.caption)
_stage_labels = Rule("guard", ids.stage_labels)
SERIES_NAME_LIMIT = ids.SERIES_NAME_LIMIT
series_names = Rule("guard", ids.series_names)
SKETCH_CAPTION_LIMIT = ids.SKETCH_CAPTION_LIMIT
sketch_captions = Rule("guard", ids.sketch_captions)
word_apostrophe = Rule("guard", ids.word_apostrophe)
passage_frame = Rule("guard", ids.passage_frame)
caption_frame = Rule("guard", ids.caption_frame)
AXIS_LABEL_LIMIT = ids.AXIS_LABEL_LIMIT
uncertain_reading = Rule("guard", ids.uncertain_reading)
axis_labels = Rule("guard", ids.axis_labels)
_path_labels = Rule("guard", ids.path_labels)
_framing = Rule("guard", ids.framing)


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
