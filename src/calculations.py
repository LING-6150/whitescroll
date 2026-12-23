"""Bounded arithmetic on structured operands. Never evaluate expression text."""
from fractions import Fraction

from .figures import array, fields, require
from .planner import verbatim


MAX_STEPS = 8
LIMIT = 10**12
REFERENCES = tuple(f"r{i+1}" for i in range(MAX_STEPS))
SYMBOLS = {"add": "+", "subtract": "−", "multiply": "×", "divide": "÷",
           "power": "^", "percent": "% of"}


def operand(value, results):
    if isinstance(value, str):
        require(value in results, "Only reference an earlier step, starting at r1.")
        return results[value]
    require(type(value) in (int, float) and -LIMIT <= value <= LIMIT,
            "Supply finite numbers within ±10¹² or a previous result.")
    return Fraction(str(value))


def display(value):
    """Use a terminating decimal when short, an exact fraction otherwise."""
    for digits in range(13):
        scaled = value * 10**digits
        if scaled.denominator == 1:
            if not digits:
                return str(scaled)
            s = str(abs(scaled.numerator)).zfill(digits+1)
            return ("−" if value < 0 else "") + s[:-digits] + "." + s[-digits:]
    return str(value)


def calculate(value):
    fields(value, "op title args")
    require(value["op"] == "calculate", "Choose calculate for arithmetic.")
    verbatim(value["title"], 110)
    args = value["args"]
    fields(args, "steps", "unit")
    unit = verbatim(args["unit"], 12) if "unit" in args else ""
    results, lines = {}, []
    for i, step in enumerate(array(args["steps"], 1, MAX_STEPS)):
        fields(step, "kind left right")
        kind = step["kind"]
        require(isinstance(kind, str) and kind in SYMBOLS, "Unknown arithmetic operation.")
        a, b = (operand(step[k], results) for k in ("left", "right"))
        if kind == "add":
            result = a+b
        elif kind == "subtract":
            result = a-b
        elif kind == "multiply":
            result = a*b
        elif kind == "divide":
            require(b, "Division by zero is undefined.")
            result = a/b
        elif kind == "power":
            require(b.denominator == 1 and -12 <= b <= 12, "Use an integer exponent from −12 to 12.")
            require(a or b > 0, "Zero needs a positive exponent.")
            result = a**int(b)
        else:
            result = a*b/100
        require(max(result.numerator.bit_length(), result.denominator.bit_length()) <= 192,
                "Arithmetic result exceeds the supported precision.")
        results[REFERENCES[i]] = result
        left, right = display(a), display(b)
        if a < 0 or "/" in left:
            left = f"({left})"
        if b < 0 or "/" in right:
            right = f"({right})"
        lines.append(f"{left} {SYMBOLS[kind]} {right} = {display(result)}")
    return dict(answer=display(result) + (" " + unit if unit else ""), steps=lines)
