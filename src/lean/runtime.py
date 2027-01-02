"""Subject-specific rules shared by Draw, Chat, lessons and MCP.

The application selects only declared predicates and arithmetic kernels.
A configured Lean process owns those results. Portable mode uses exact
Python arithmetic and the predicates emitted by the Lean specifications.
"""
from dataclasses import dataclass, field
from fractions import Fraction
from types import FunctionType

from ..settings import LEAN
from .generated import geometry_rules, graph_rules, history_rules, intent_rules, science_rules, shadow_rules
from .worker import LeanError, worker
from .generated import gates_rules, library_rules, numerical_rules


GATES = tuple(gates_rules.GATES)
BAR_CHOICES = ("none", "min", "max")
UNIFORM_LIMIT = science_rules.UNIFORM_LIMIT
UNIFORM_MAGNITUDE = science_rules.UNIFORM_MAGNITUDE
MAX_DIVISORS = science_rules.MAX_DIVISORS
AXIS_COUNTS = tuple(geometry_rules.AXIS_COUNTS)
SAMPLE_LIMIT = geometry_rules.SAMPLE_LIMIT
JOINT_LIMIT = geometry_rules.JOINT_LIMIT
SUM_DRAW_LIMIT = geometry_rules.SUM_DRAW_LIMIT
SUM_COMPARISONS = tuple(geometry_rules.SUM_COMPARISONS)
LABEL_LIMIT = geometry_rules.LABEL_LIMIT
POPULATION_LIMIT = geometry_rules.POPULATION_LIMIT
PREDICATE_LIMIT = geometry_rules.PREDICATE_LIMIT
DIGIT_LIMIT = geometry_rules.DIGIT_LIMIT
DRAW_MODES = tuple(geometry_rules.DRAW_MODES)
SAMPLE_QUERIES = tuple(geometry_rules.SAMPLE_QUERIES)
INTERVAL_QUERIES = tuple(geometry_rules.INTERVAL_QUERIES)
SPAN_QUERIES = tuple(geometry_rules.SPAN_QUERIES)
DISTANCE_AXES = tuple(map(tuple, geometry_rules.DISTANCE_AXES))
MAX_BARS = 8
MAX_CATEGORIES = 12
MAX_NODES = graph_rules.MAX_NODES


def flow_aliases(source, labels, extras):
    """Transport candidate pairs only. The caller must confirm physical identity."""
    # A stop may have its declared spelling and one independent alternative.
    if (not isinstance(source, str) or not isinstance(labels, list) or not isinstance(extras, list)
            or len(labels) + len(extras) > 2 * MAX_NODES
            or not all(isinstance(s, str) and s for s in labels + extras)):
        raise ValueError("Invalid flow vocabulary.")
    pairs = (intent_rules.flow_aliases(source, labels, extras) if LEAN is None else
             worker.call("language", "flow_aliases", (source, labels, extras)))
    if (not isinstance(pairs, list) or len(pairs) > len(extras)
            or not all(isinstance(pair, list) and len(pair) == 2 and
                       pair[0] in extras and pair[1] in labels for pair in pairs)):
        raise LeanError("Invalid flow aliases from Lean.")
    return pairs


def check_arity(kind, count):
    if kind not in GATES or not gates_rules.arity(kind, count):
        raise ValueError("NOT needs one input. Other supported gates need at least two.")


def signal(kind, values):
    """Transport a validated vector of known or undetermined digital levels."""
    check_arity(kind, len(values))
    if any(x is not None and type(x) is not bool for x in values):
        raise ValueError("Use Boolean or unknown signal levels.")
    value = (gates_rules.signal(kind, values) if LEAN is None else
             worker.call("logic", "signal", (kind, values)))
    if value is not None and type(value) is not bool:
        raise LeanError("Invalid signal level from Lean.")
    return value


def display_text(source, draft):
    """Apply only the complete, source-free spellings selected by Lean."""
    if not isinstance(source, str) or not isinstance(draft, str):
        raise ValueError("Expected the request and a validated display string.")
    if "&" not in draft or not source:
        return draft
    tokens = (intent_rules.display_tokens(source, draft) if LEAN is None else
              worker.call("language", "display_tokens", (source, draft)))
    symbols = intent_rules.DISPLAY_SYMBOLS
    if (not isinstance(tokens, list) or len(tokens) > len(symbols)
            or any(type(t) is not str or t not in symbols or t not in draft for t in tokens)
            or tokens != [t for t in symbols if t in tokens]):
        raise LeanError("Invalid display tokens from Lean.")
    for token in tokens:
        draft = draft.replace(token, symbols[token])
    return draft


def _fraction(pair):
    if (not isinstance(pair, list) or len(pair) != 2 or any(type(n) is not int for n in pair)
            or pair[1] <= 0):
        raise LeanError("Invalid rational result from Lean.")
    return Fraction(*pair)


def divisibility(lower, upper, all_of, divisors):
    """Enumerate the event once in the configured backend. Keep JSON booleans out of integers."""
    if (type(all_of) is not bool or not isinstance(divisors, list)
            or not 1 <= len(divisors) <= MAX_DIVISORS
            or not all(type(x) is int and abs(x) <= UNIFORM_MAGNITUDE for x in (lower, upper, *divisors))):
        raise ValueError(f"Use integer endpoints and 1–{MAX_DIVISORS} integer divisors within ±{UNIFORM_MAGNITUDE}.")
    operands = (lower, upper, all_of, divisors)
    if LEAN is None:
        result = science_rules.divisibility(*operands)
    else:
        result = worker.call("probability", "divisibility", operands)
    if result is None:
        raise ValueError(f"Use positive divisors and an inclusive range of 1–{UNIFORM_LIMIT} integers.")
    if (not isinstance(result, list) or len(result) != 2 or not isinstance(result[0], list)
            or type(result[1]) is not int or result[1] != upper - lower + 1
            or not 1 <= result[1] <= UNIFORM_LIMIT or len(result[0]) > result[1]
            or not all(type(x) is int and lower <= x <= upper for x in result[0])
            or any(a >= b for a, b in zip(result[0], result[0][1:]))):
        raise LeanError("Invalid divisibility count from Lean.")
    return result[0], result[1]


def validate_draw(lo, hi, mode, tests):
    """Validate the wire form before allocating the label domain on either backend."""
    if (type(lo) is not int or type(hi) is not int or not 0 <= lo <= hi <= LABEL_LIMIT
            or hi - lo >= POPULATION_LIMIT or mode not in DRAW_MODES
            or not isinstance(tests, list) or not 1 <= len(tests) <= PREDICATE_LIMIT):
        raise ValueError("Invalid numbered population or selection.")
    for t in tests:
        if (not isinstance(t, tuple) or len(t) != 3 or not isinstance(t[0], str)
                or any(type(n) is not int or n < 0 for n in t[1:])
                or not geometry_rules.valid_test(*t)):
            raise ValueError("Invalid integer condition.")
    if len(set(tests)) != len(tests):
        raise ValueError("Use distinct integer conditions.")


def sum_counts(draws, comparison, target):
    """Check the size of the Cartesian product before either backend builds it."""
    if (not isinstance(draws, list) or not 2 <= len(draws) <= SUM_DRAW_LIMIT
            or comparison not in SUM_COMPARISONS or type(target) is not int
            or not 0 <= target <= SUM_DRAW_LIMIT * LABEL_LIMIT):
        raise ValueError("Invalid independent sum event.")
    total = 1
    for pair in draws:
        if (not isinstance(pair, tuple) or len(pair) != 2
                or any(type(x) is not int for x in pair)
                or not 0 <= pair[0] <= pair[1] <= LABEL_LIMIT
                or pair[1] - pair[0] >= POPULATION_LIMIT):
            raise ValueError("Invalid independent draw interval.")
        total *= pair[1] - pair[0] + 1
    if total > JOINT_LIMIT:
        raise ValueError(f"Use at most {JOINT_LIMIT} joint outcomes.")
    args = draws, comparison, target
    counts = (geometry_rules.sum_counts(*args) if LEAN is None else
              worker.call("geometry", "sum_counts", args))
    width = draws[0][1] - draws[0][0] + 1
    if (not isinstance(counts, list) or len(counts) != width + 2
            or any(type(x) is not int or x < 0 for x in counts)
            or counts[1] != total or counts[0] != sum(counts[2:])
            or any(x > total // width for x in counts[2:])):
        raise LeanError("Invalid independent draw counts from Lean.")
    return counts


def integer_draw(lo, hi, mode, tests):
    """Return one sorted set per condition, then the overlap and favorable set."""
    validate_draw(lo, hi, mode, tests)
    args = lo, hi, mode, tests
    rows = (geometry_rules.integer_draw(*args) if LEAN is None else
            worker.call("geometry", "integer_draw", args))
    if (not isinstance(rows, list) or len(rows) != len(tests) + 2
            or any(not isinstance(row, list) or len(row) > hi - lo + 1
                   or any(type(x) is not int or not lo <= x <= hi for x in row)
                   or row != sorted(set(row)) for row in rows)):
        raise LeanError("Invalid integer sets from Lean.")
    return rows


def sample(values):
    """Return the ordered multiset, total, arithmetic mean, median and range."""
    if not 1 <= len(values) <= SAMPLE_LIMIT or not all(isinstance(q,Fraction) for q in values):
        raise ValueError("Supply a nonempty sample of exact measurements.")
    if LEAN is None:
        return geometry_rules.sample(values)
    result = worker.call("geometry","sample",([[*q.as_integer_ratio()] for q in values],))
    if (not isinstance(result,list) or len(result) != 3 or not isinstance(result[0],list)
            or len(result[0]) != len(values) or not isinstance(result[2],list) or len(result[2]) != 3):
        raise LeanError("Invalid sample output from Lean.")
    return list(map(_fraction,result[0])), _fraction(result[1]), *map(_fraction,result[2])


def interval(x, y, u, v):
    """Return the slope, signed integral and absolute area of a line segment."""
    values = x,y,u,v
    if not all(isinstance(q,Fraction) for q in values) or not x < u:
        raise ValueError("Use strictly increasing horizontal coordinates for interval calculations.")
    if LEAN is None:
        return geometry_rules.interval(*values)
    result = worker.call("geometry","interval",[q.as_integer_ratio() for q in values])
    if not isinstance(result,list) or len(result) != 3:
        raise LeanError("Invalid interval output from Lean.")
    return tuple(map(_fraction,result))


def modes(values):
    """Return all occurrences of every repeated maximum-frequency value."""
    if not 1 <= len(values) <= SAMPLE_LIMIT or not all(isinstance(q, Fraction) for q in values):
        raise ValueError("Supply a nonempty sample of exact measurements.")
    if LEAN is None:
        return geometry_rules.modes(values)
    result = worker.call("geometry", "modes", ([q.as_integer_ratio() for q in values],))
    if not isinstance(result, list) or len(result) > len(values):
        raise LeanError("Invalid mode output from Lean.")
    return list(map(_fraction, result))


def percent_change(start, finish, *, allow_undefined=False):
    """Only an explicit zero-basis decision can yield an undefined chart label."""
    if not all(isinstance(v, Fraction) for v in (start, finish)):
        raise ValueError("Supply two exact chart readings.")
    if LEAN is None:
        value = geometry_rules.percent_change(start, finish)
    else:
        pair = worker.call("geometry", "percent_change",
                           (start.as_integer_ratio(), finish.as_integer_ratio()))
        value = pair if pair in (None, "undefined") else _fraction(pair)
    if value == "undefined":
        if allow_undefined:
            return None
        raise ValueError("Percentage change is undefined from zero.")
    if value is None:
        raise ValueError("Percentage change requires a positive starting value.")
    if not isinstance(value, Fraction):
        raise LeanError("Invalid relative change from Lean.")
    return value


def levels(initial, changes):
    """Return the initial level followed by every signed update."""
    if (not isinstance(initial, Fraction) or not isinstance(changes, list)
            or not 1 <= len(changes) < MAX_BARS or not all(isinstance(x, Fraction) for x in changes)):
        raise ValueError("Expected an exact origin and signed changes.")
    if LEAN is None:
        return geometry_rules.levels(initial, changes)
    result = worker.call("geometry", "levels", (initial.as_integer_ratio(),
                         [x.as_integer_ratio() for x in changes]))
    if not isinstance(result, list) or len(result) != len(changes) + 1:
        raise LeanError("Invalid cumulative series from Lean.")
    return [_fraction(v) for v in result]


def comparison_bars(initial, readings, highlight):
    """Compute the entire ordered series in one worker call."""
    if (highlight not in BAR_CHOICES or not isinstance(readings, list)
            or not 1 <= len(readings) <= (MAX_CATEGORIES - 1 if initial is not None else MAX_BARS)
            or initial is not None and not isinstance(initial, Fraction)
            or not all(isinstance(x, Fraction) for x in readings)):
        raise ValueError("Expected exact readings and a valid highlight.")
    flags = highlight == "min", highlight == "max"
    if LEAN is None:
        return geometry_rules.comparison_bars(initial, readings, *flags)
    result = worker.call("geometry", "comparison_bars", (
        None if initial is None else initial.as_integer_ratio(),
        [x.as_integer_ratio() for x in readings], *flags))
    if (not isinstance(result, list) or len(result) != len(readings)
            or any(not isinstance(p, list) or len(p) != 2 or type(p[1]) is not bool for p in result)):
        raise LeanError("Invalid bar comparison from Lean.")
    return [(_fraction(v), chosen) for v, chosen in result]


def _worksheet(group, specs, portable, op, values):
    if not isinstance(op, str) or op not in specs:
        raise ValueError("Unknown worksheet operation.")
    spec = specs[op]
    if len(values) != len(spec["inputs"]) or not all(isinstance(x, Fraction) for x in values):
        raise ValueError("Expected the declared rational operands.")
    if LEAN is None:
        result = portable(op, values)
    else:
        result = worker.call(group, op, [x.as_integer_ratio() for x in values])
    if type(result) is int and 0 <= result < len(spec["checks"]):
        raise ValueError(f"{op} requires {spec['checks'][result]}.")
    return result


def numerical_inputs(op, values):
    """Only an explicit positive verdict authorizes the numerical kernel."""
    result = _worksheet("numerical", numerical_rules.CONTRACTS, numerical_rules.check, op, values)
    if result is not True:
        raise LeanError("Invalid numerical guard result.")


def numerical_results(op, values, estimates, displayed):
    """Bind the complete ordered, finite estimates and display decimals to the same inputs."""
    if op not in numerical_rules.CONTRACTS or len(values) != len(numerical_rules.CONTRACTS[op]["inputs"]):
        raise ValueError("Expected the declared numerical inputs.")
    if len(estimates) != len(displayed):
        raise ValueError("Each numerical estimate requires its displayed value.")
    result = _worksheet("estimate", numerical_rules.PRESENTATIONS, numerical_rules.check_presentation,
                        op, [*values, *estimates, *displayed])
    if result is not True:
        raise LeanError("Invalid numerical result guard.")


def library(op, values):
    """A typed worksheet returns one to three exact factor/radicand pairs."""
    result = _worksheet("library", library_rules.LIBRARY, library_rules.evaluate, op, values)
    spec = library_rules.LIBRARY[op]
    if (not isinstance(result, (tuple, list)) or len(result) != len(spec["outputs"])
            or any(not isinstance(p, (tuple, list)) or len(p) != 2 for p in result)):
        raise LeanError("Invalid library result.")
    if LEAN is not None:
        result = tuple((_fraction(x), _fraction(y)) for x, y in result)
    if any(not isinstance(x, Fraction) or not isinstance(y, Fraction) or y < 0 for x, y in result):
        raise LeanError("Invalid exact reading.")
    return result


@dataclass(frozen=True)
class Rule:
    subject: str
    emitted: FunctionType
    # A predicate, a directed relation or a fixed number of rational coordinates.
    outputs: int | str = field(default="bool", kw_only=True)

    @property
    def arity(self):
        # Lean emits plain positional functions. The wire protocol supplies
        # every slot, including any with a Python convenience default.
        return self.emitted.__code__.co_argcount

    @property
    def name(self):
        return self.emitted.__name__

    def __call__(self, *args):
        if len(args) != self.arity:
            raise ValueError(f"{self.subject}.{self.name} expects {self.arity} operands.")
        if self.subject == "arithmetic":
            _check_arithmetic(self.name, *args)
        elif self.outputs == "edges":
            graph_rules.check_nodes(args[0])
        if LEAN is None:
            return self.emitted(*args)
        if isinstance(self.outputs, int) or self.subject in ("geometry", "optics"):
            # Preserve exact fractions across stdio. Floats are used only for
            # approximations such as the point of contact on a circle.
            operands = [v if type(v) is bool else v.as_integer_ratio() for v in args]
        else:
            operands = args
        result = worker.call(self.subject, self.name, operands)
        if self.outputs == "edges":
            nodes = set(args[0])
            if not isinstance(result, list) or not all(
                    isinstance(edge, list) and len(edge) == 2 and
                    all(isinstance(k, str) and k in nodes for k in edge) for edge in result):
                raise LeanError("Invalid reachability result from Lean.")
            return {tuple(edge) for edge in result}
        if self.outputs == "bool":
            if type(result) is not bool:
                raise LeanError("Invalid predicate result from Lean.")
            return result
        convert = float if any(type(v) is float for v in args) else Fraction
        if self.outputs == 1:
            return convert(_fraction(result))
        if not isinstance(result, list) or len(result) != self.outputs:
            raise LeanError("Invalid coordinate count from Lean.")
        return tuple(convert(_fraction(v)) for v in result)


def _check_arithmetic(operation, a, b):
    """Accept only exact scalar operands. UI decimals are normalized at ingestion."""
    if type(a) not in (int, Fraction) or type(b) not in (int, Fraction):
        raise ValueError("Use integers or exact fractions.")
    if operation == "divide" and not b:
        raise ValueError("Division by zero is undefined.")
    if operation == "power":
        limit = science_rules.EXPONENT_LIMIT
        if b.denominator != 1 or abs(b) > limit:
            raise ValueError(f"Use an integer exponent from −{limit} to {limit}.")
        if not a and b <= 0:
            raise ValueError("Zero needs a positive exponent.")


ARITHMETIC = {fn.__name__: Rule("arithmetic", fn, outputs=1)
              for fn in science_rules.ARITHMETIC}


ratio = Rule("chemistry", science_rules.ratio, outputs=1)
dilute = Rule("chemistry", science_rules.dilute, outputs=1)
product = Rule("physics", science_rules.product, outputs=1)
energy = Rule("physics", science_rules.energy, outputs=1)
motion = Rule("physics", science_rules.motion, outputs=2)
solve = Rule("algebra", science_rules.solve, outputs=1)
direction = Rule("algebra", science_rules.direction, outputs=1)
quadratic_line = Rule("algebra", history_rules.quadratic_line, outputs=2)
toward = Rule("algebra", history_rules.toward, outputs=1)
rate_endpoint = Rule("geometry", geometry_rules.rate_endpoint, outputs=2)
span_values = Rule("geometry", geometry_rules.span_values, outputs=3)
weighted_step = Rule("geometry", geometry_rules.weighted_step, outputs=2)


def draw_orders(mode, ids):
    """Only bounded sequences of group IDs cross the worker boundary."""
    if (mode not in ("fixed", "any", "oneOf") or not isinstance(ids, list)
            or not 1 <= len(ids) <= 4 or not all(type(x) is int and 1 <= x <= 8 for x in ids)
            or mode == "oneOf" and len(set(ids)) != len(ids)):
        raise ValueError("Invalid weighted event.")
    rows = (geometry_rules.draw_orders(mode, ids) if LEAN is None else
            worker.call("geometry", "draw_orders", (mode, ids)))
    if (not isinstance(rows, list) or not 1 <= len(rows) <= 24
            or not all(isinstance(row, list) and len(row) == (1 if mode == "oneOf" else len(ids))
                       and all(type(i) is int and i in ids for i in row) for row in rows)
            or len(set(map(tuple, rows))) != len(rows)):
        raise LeanError("Invalid weighted draw paths from Lean.")
    # Independently validate the worker's finite enumeration before summing it.
    # Every returned path must be disjoint and every legal path accounted for.
    from math import factorial
    if mode == "any":
        count = factorial(len(ids))
        for i in set(ids):
            count //= factorial(ids.count(i))
        valid = len(rows) == count and all(sorted(row) == sorted(ids) for row in rows)
    elif mode == "oneOf":
        valid = sorted(rows) == sorted([i] for i in ids)
    else:
        valid = rows == [ids]
    if not valid:
        raise LeanError("Weighted draw paths do not cover the event.")
    return sorted(rows)


draw_weight = Rule("geometry", geometry_rules.draw_weight, outputs=2)
sector_factors = Rule("geometry", geometry_rules.sector_factors, outputs=2)
affine = Rule("geometry", geometry_rules.affine, outputs=1)
motion_prefix = Rule("geometry", geometry_rules.motion_prefix)
sections = Rule("geometry", geometry_rules.sections, outputs=3)
unit_normal = Rule("geometry", geometry_rules.unit_normal, outputs=3)
aligned = Rule("geometry", geometry_rules.aligned)
counted_grid = Rule("geometry", geometry_rules.counted_grid)
dot_capacity = Rule("geometry", geometry_rules.dot_capacity)
line_mark = Rule("geometry", geometry_rules.line_mark)
directed_step = Rule("geometry", geometry_rules.directed_step)
reflected_ray = Rule("geometry", geometry_rules.reflected_ray)
axis_cut = Rule("geometry", geometry_rules.axis_cut)
same_line = Rule("geometry", geometry_rules.same_line)
BAR_OPERATIONS = tuple(geometry_rules.BAR_CHECKS)


def same_bar_operands(operation, a, b, p, q):
    if operation not in BAR_OPERATIONS:
        raise ValueError("Choose a supported bar calculation.")
    if LEAN is None:
        return geometry_rules.BAR_OPERANDS[operation](a, b, p, q)
    result = worker.call("bar_operands", operation, [x.as_integer_ratio() for x in (a, b, p, q)])
    if type(result) is not bool:
        raise LeanError("Invalid operand comparison from Lean.")
    return result


def checked_bar(operation, left, right):
    """Compute the ordinate and check its defining equation on the selected backend."""
    if operation not in BAR_OPERATIONS:
        raise ValueError("Choose a supported bar calculation.")
    value = ARITHMETIC[operation](left, right)
    if LEAN is None:
        valid = geometry_rules.BAR_CHECKS[operation](left, right, value)
    else:
        valid = worker.call("chart", operation, [x.as_integer_ratio() for x in (left, right, value)])
    if valid is not True:
        raise LeanError("Bar value failed its operand check.")
    return value


between = Rule("geometry", geometry_rules.between)
hanging = Rule("geometry", geometry_rules.hanging)
suspended = Rule("geometry", geometry_rules.suspended)
UNITS = geometry_rules.UNITS
WORKSHEET_SCALES = geometry_rules.WORKSHEET_SCALES
MEASURE_SPELLINGS = geometry_rules.MEASURE_SPELLINGS
WORKSHEET_BASES = geometry_rules.WORKSHEET_BASES
above_root = Rule("geometry", geometry_rules.above_root)
root_floor = Rule("geometry", geometry_rules.root_floor)
nearest_magnitude = Rule("geometry", geometry_rules.nearest_magnitude)
unit_scale = Rule("geometry", geometry_rules.unit_scale)
inset = Rule("geometry", geometry_rules.inset, outputs=3)
shared = Rule("geometry", geometry_rules.shared, outputs=3)
balanced = Rule("geometry", geometry_rules.balanced)
slope_change = Rule("geometry", geometry_rules.slope_change)
crossing_budget = Rule("geometry", geometry_rules.crossing_budget)
closed_run = Rule("geometry", geometry_rules.closed_run)
axis_turn = Rule("geometry", geometry_rules.axis_turn)
box_gap = Rule("geometry", geometry_rules.box_gap)
selected = Rule("geometry", geometry_rules.selected)
radicand = Rule("geometry", geometry_rules.radicand, outputs=1)
point = Rule("geometry", geometry_rules.point, outputs=2)
project = Rule("geometry", geometry_rules.project, outputs=2)
interior_turn = Rule("geometry", geometry_rules.interior_turn)
contains = Rule("geometry", geometry_rules.contains)
residual = Rule("geometry", geometry_rules.residual, outputs=2)
open_join = Rule("geometry", geometry_rules.open_join)
endpoint_gap = Rule("geometry", geometry_rules.endpoint_gap)
spans_apart = Rule("geometry", geometry_rules.spans_apart)
compatible = Rule("geometry", graph_rules.compatible)
step_join = Rule("geometry", graph_rules.step_join)
cross_section = Rule("optics", shadow_rules.cross_section, outputs=3)
projected = Rule("optics", shadow_rules.projected, outputs=1)
transmitted = Rule("optics", shadow_rules.transmitted, outputs=1)
along = Rule("optics", shadow_rules.along, outputs=2)
outward = Rule("optics", shadow_rules.outward, outputs=2)
offset = Rule("optics", shadow_rules.offset, outputs=1)
margin = Rule("optics", shadow_rules.margin, outputs=1)
misses = Rule("optics", shadow_rules.misses)
separated = Rule("optics", shadow_rules.separated)
concern = Rule("language", intent_rules.concern)
anchored = Rule("language", intent_rules.anchored)
within_line = Rule("language", intent_rules.within_line)
separate = Rule("language", intent_rules.separate)
quoted_by = Rule("language", intent_rules.quoted_by)
same_occurrence = Rule("language", intent_rules.same_occurrence)
laminar = Rule("language", intent_rules.laminar)
unique_owner = Rule("language", intent_rules.unique_owner)
linked = Rule("relations", intent_rules.linked)
bracket = Rule("language", intent_rules.bracket)
reflow = Rule("language", intent_rules.reflow)
needs_evidence = Rule("language", intent_rules.needs_evidence)
bounded_series = Rule("language", intent_rules.bounded_series)
speaker_outside = Rule("language", intent_rules.speaker_outside)
attribution = Rule("language", intent_rules.attribution)
copied = Rule("language", intent_rules.copied)
relation = Rule("relations", intent_rules.relation)
transition = Rule("graph", intent_rules.transition)
unique_pairs = Rule("graph", graph_rules.unique_pairs)
condition_labels = Rule("graph", graph_rules.condition_labels)
extends_path = Rule("graph", intent_rules.extends_path)
_closure = Rule("graph", graph_rules.closure, outputs="edges")
shortest = Rule("graph", graph_rules.shortest, outputs="edges")
via = Rule("graph", graph_rules.via, outputs="edges")
appendable = Rule("lesson", history_rules.appendable)


def closure(nodes, edges, exclude=()):
    return _closure(list(nodes), list(edges), list(exclude))


def _vertices(rule, nodes, edges, *params):
    if rule is not graph_rules.adjacent and type(params[-1]) is not bool:
        raise ValueError("Select incoming or outgoing incidence.")
    args = list(nodes), list(edges), *params
    graph_rules.check_nodes(args[0])
    values = rule(*args) if LEAN is None else worker.call("graph", rule.__name__, args)
    if (not isinstance(values, list) or any(not isinstance(v, str) or v not in args[0] for v in values)
            or len(values) != len(set(values))):
        raise LeanError("Invalid vertex selection from Lean.")
    return set(values)


def boundary(nodes, edges, *, sources):
    return _vertices(graph_rules.boundary, nodes, edges, sources)


def neighbors(nodes, edges, pivot, *, outgoing):
    return _vertices(graph_rules.neighbors, nodes, edges, pivot, outgoing)


def adjacent(nodes, edges, pivot):
    return _vertices(graph_rules.adjacent, nodes, edges, pivot)


# Keep inner-loop predicates in-process. Graph validation can call these
# thousands of times for one small graph, after computing its reachability.
fork = graph_rules.fork
choice = graph_rules.choice
retry = graph_rules.retry
parallel = graph_rules.parallel
usable = graph_rules.usable
active = graph_rules.active


def check():
    if not (ratio(Fraction(3, 5), Fraction(5, 3)) == 1
            and attribution(0, 1, 2, 0, 1, True)
            and not transition("a", "a", False)):
        raise LeanError("Lean runtime self-check failed.")
    return "lean" if LEAN else "generated"
