"""Compile a closed affine language into a Lean declaration and fixed tactics."""
from dataclasses import dataclass
import hashlib
from string import ascii_lowercase
import subprocess

from ..drawing.figures import array, fields, require
from ..planner import ROOT, verbatim
from ..settings import LEAN
from .worker import FLAGS


DOMAINS = {"natural": "ℕ", "integer": "ℤ", "rational": "ℚ", "real": "ℝ"}
RELATIONS = {"<": "<", "<=": "≤", "=": "=", ">=": "≥", ">": ">"}
MAX_VARIABLES = 3
MAX_ASSUMPTIONS = 4
LIMIT = 999


@dataclass(frozen=True)
class Comparison:
    left: tuple[int, ...]
    relation: str
    right: tuple[int, ...]

    def key(self, order):
        """Allow swapping sides with the converse relation. Keep every term."""
        left, right = (tuple(row[i] for i in order) for row in (self.left, self.right))
        if self.relation in (">", ">="):
            return right, "<" + self.relation[1:], left
        if self.relation == "=" and right < left:
            return right, "=", left
        return left, self.relation, right


@dataclass(frozen=True)
class Statement:
    domain: str
    variables: tuple[str, ...]
    assumptions: tuple[Comparison, ...]
    conclusion: Comparison

    @classmethod
    def parse(cls, args):
        fields(args, "domain variables assumptions conclusion")
        domain = args["domain"]
        require(isinstance(domain, str) and domain in DOMAINS, "Specify one supported number domain.")
        names = tuple(array(args["variables"], 1, MAX_VARIABLES))
        require(all(isinstance(s, str) and len(s) == 1 and s in ascii_lowercase for s in names)
                and len(set(names)) == len(names), "Use distinct single lowercase Latin variables.")

        def side(row):
            values = tuple(array(row, len(names)+1, len(names)+1))
            require(all(type(n) is int and abs(n) <= LIMIT for n in values),
                    "Use bounded integer coefficients and a final constant.")
            require(domain != "natural" or min(values) >= 0,
                    "Natural-number subtraction is unsupported. Supply nonnegative coefficients.")
            return values

        def comparison(row):
            fields(row, "left relation right")
            rel = row["relation"]
            require(isinstance(rel, str) and rel in RELATIONS, "Specify a supported comparison.")
            return Comparison(side(row["left"]), rel, side(row["right"]))

        given = tuple(comparison(row) for row in array(args["assumptions"], 0, MAX_ASSUMPTIONS))
        goal = comparison(args["conclusion"])
        require(all(any(row.left[i] or row.right[i] for row in (*given, goal))
                    for i in range(len(names))), "Each declared variable must occur in the statement.")
        return cls(domain, names, given, goal)

    def components(self):
        """Independent readings can list the binders and hypotheses in any order."""
        names = sorted(self.variables)
        order = [self.variables.index(s) for s in names] + [-1]
        return dict(domain=self.domain, variables=names,
                    assumptions=sorted(h.key(order) for h in self.assumptions),
                    conclusion=self.conclusion.key(order))

    @property
    def carrier(self):
        return {"natural": "Nat", "integer": "Int"}.get(self.domain, "R")

    def comparison(self, row, *, lean=False):
        def expression(coeffs):
            parts = []
            for n, name in zip(coeffs, (*self.variables, "")):
                if n == 0:
                    continue
                sign = (" - " if n < 0 else " + ") if parts else ("-" if n < 0 else "")
                term = str(abs(n))
                if name:
                    term = name if abs(n) == 1 else term + (" * " if lean else "") + name
                parts.append(sign + term)
            return "".join(parts) or "0"

        left, right = expression(row.left), expression(row.right)
        if lean:
            # Constant-only sides must also be elaborated in the chosen carrier.
            left = f"({left} : {self.carrier})"
        return f"{left} {RELATIONS[row.relation]} {right}"

    def declaration(self):
        # Only enum values, checked single letters and int literals enter the source.
        # In particular the model cannot supply a theorem name, import or tactic.
        generic = (" {R : Type} [CommRing R] [LinearOrder R] [OrderedRing R]"
                   if self.carrier == "R" else "")
        variables = " ".join(self.variables)
        hypotheses = "".join(f"\n    (h{i} : {self.comparison(h, lean=True)})"
                             for i,h in enumerate(self.assumptions, 1))
        return (f"theorem checked_{self.domain}{generic} ({variables} : {self.carrier})"
                f"{hypotheses} :\n    {self.comparison(self.conclusion, lean=True)}")

    def script(self):
        # Lean's 'first' backtracks inside one declaration. No tactic can replace
        # the statement or ask a model to relax an assumption to make it pass.
        tactics = "grind" if self.carrier == "R" else "omega | grind"
        return ("import Std\nopen Lean.Grind\nset_option autoImplicit false\n"
                "set_option warningAsError true\nset_option linter.unusedVariables false\n\n"
                + self.declaration() + " := by\n"
                + f"  fail_if_success (exfalso; first | {tactics})\n"
                + f"  first | assumption | {tactics}\n")


def formalize(value):
    fields(value, "op title args")
    require(value["op"] == "linear_theorem", "Expected a linear theorem.")
    verbatim(value["title"], 110)
    statement = Statement.parse(value["args"])
    script = statement.script()
    digest = hashlib.sha256(statement.declaration().encode()).hexdigest()
    if LEAN:
        try:
            run = subprocess.run([LEAN, "--stdin"], input=script.encode(),
                                 cwd=ROOT, capture_output=True, timeout=15, creationflags=FLAGS)
        except (OSError, subprocess.TimeoutExpired):
            raise ValueError("Could not complete native Lean verification.") from None
        require(run.returncode == 0, "Lean could not prove this conclusion with the supplied assumptions. "
                "Check for contradictory hypotheses or an unsupported inference.")
    return dict(lean=script, statementId=digest, verified=bool(LEAN),
                steps=[f"∀ {', '.join(statement.variables)} ∈ {DOMAINS[statement.domain]}",
                       *(statement.comparison(h) for h in statement.assumptions)],
                answer=statement.comparison(statement.conclusion))
