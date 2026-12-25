"""Public lesson predicates, using the configured native or generated backend."""
from .generated import lesson_guard_rules
from .runtime import Rule

span = Rule("lesson", lesson_guard_rules.lesson_span, 6)
operands = Rule("lesson", lesson_guard_rules.lesson_operands, 2)
page = Rule("lesson", lesson_guard_rules.lesson_page, 6)
