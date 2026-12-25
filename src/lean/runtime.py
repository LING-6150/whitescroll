"""Subject-specific rules shared by Draw, Chat, lessons and MCP.

The application selects only declared predicates and arithmetic kernels.
A configured Lean process owns those results. Portable mode uses exact
Python arithmetic and the predicates emitted by the Lean specifications.
"""
from dataclasses import dataclass
from fractions import Fraction
from typing import Callable
import operator

from ..settings import LEAN
from .generated import geometry_rules, graph_rules, history_rules, intent_rules, science_rules, shadow_rules
from .worker import LeanError, worker
from .generated import library_rules, numerical_rules


def _fraction(pair):
    if (not isinstance(pair, list) or len(pair) != 2 or any(type(n) is not int for n in pair)
            or pair[1] <= 0):
        raise LeanError("Invalid rational result from Lean.")
    return Fraction(*pair)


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
    emitted: Callable
    arity: int
    # A predicate, a directed relation or a fixed number of rational coordinates.
    outputs: int | str = "bool"

    @property
    def name(self):
        return self.emitted.__name__

    def __call__(self, *args):
        if len(args) != self.arity:
            raise ValueError(f"{self.subject}.{self.name} expects {self.arity} operands.")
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


# The calculator validates precision, nonzero divisors and integer exponent
# bounds before it sends operands to either backend.
def subtract(a, b):
    return a - b


def multiply(a, b):
    return a * b


def divide(a, b):
    return a / b


def power(a, b):
    return a ** int(b)


def percent(a, b):
    return a * b / 100


ARITHMETIC = {fn.__name__: Rule("arithmetic", fn, 2, 1)
              for fn in (operator.add, subtract, multiply, divide, power, percent)}


ratio = Rule("chemistry", science_rules.ratio, 2, 1)
dilute = Rule("chemistry", science_rules.dilute, 3, 1)
product = Rule("physics", science_rules.product, 2, 1)
energy = Rule("physics", science_rules.energy, 3, 1)
motion = Rule("physics", science_rules.motion, 4, 2)
solve = Rule("algebra", science_rules.solve, 3, 1)
direction = Rule("algebra", science_rules.direction, 2, 1)
quadratic_line = Rule("algebra", history_rules.quadratic_line, 5, 2)
toward = Rule("algebra", history_rules.toward, 2, 1)
affine = Rule("geometry", geometry_rules.affine, 3, 1)
inset = Rule("geometry", geometry_rules.inset, 3, 3)
radicand = Rule("geometry", geometry_rules.radicand, 2, 1)
point = Rule("geometry", geometry_rules.point, 5, 2)
project = Rule("geometry", geometry_rules.project, 4, 2)
contains = Rule("geometry", geometry_rules.contains, 5)
compatible = Rule("geometry", graph_rules.compatible, 3)
offset = Rule("optics", shadow_rules.offset, 3, 1)
margin = Rule("optics", shadow_rules.margin, 4, 1)
separated = Rule("optics", shadow_rules.separated, 5)
anchored = Rule("language", intent_rules.anchored, 4)
within_line = Rule("language", intent_rules.within_line, 4)
laminar = Rule("language", intent_rules.laminar, 4)
unique_owner = Rule("language", intent_rules.unique_owner, 2)
linked = Rule("relations", intent_rules.linked, 5)
bracket = Rule("language", intent_rules.bracket, 3)
speaker_outside = Rule("language", intent_rules.speaker_outside, 4)
attribution = Rule("language", intent_rules.attribution, 6)
copied = Rule("language", intent_rules.copied, 4)
relation = Rule("relations", intent_rules.relation, 8)
transition = Rule("graph", intent_rules.transition, 3)
unique_pairs = Rule("graph", graph_rules.unique_pairs, 1)
condition_labels = Rule("graph", graph_rules.condition_labels, 1)
extends_path = Rule("graph", intent_rules.extends_path, 2)
_closure = Rule("graph", graph_rules.closure, 3, "edges")
appendable = Rule("lesson", history_rules.appendable, 7)


def closure(nodes, edges, exclude=()):
    return _closure(list(nodes), list(edges), list(exclude))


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
