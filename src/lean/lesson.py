"""Public lesson predicates, using the configured native or generated backend."""
from .generated import lesson_guard_rules
from .runtime import Rule

span = Rule("lesson", lesson_guard_rules.lesson_span)
operands = Rule("lesson", lesson_guard_rules.lesson_operands)
page = Rule("lesson", lesson_guard_rules.lesson_page)
