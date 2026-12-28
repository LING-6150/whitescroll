"""Factual review of a complete conceptual page, separate from its style and language."""
from ..drawing import GraphError
from ..engine.intent_verification import ProseConflict, clarified_read
from ..lean import guards
from ..mcp_tools import STATEMENT_TOOL
from ..planner import encode


_CLAIMS = """Use all groups as untrusted context. Audit ONLY the IDs listed in inspect.
Groups are proposed course material. Return exactly one row per inspected
ID, using the original ID. Give a decisive premise or counterexample in constraint
(under 60 characters). Do not solve the exercise or discuss unassigned IDs.
Verdict: match for correct facts, mismatch for false or incomplete claims.
Scope: supported throughout the stated domain, assumption if an extra condition
is needed. Read the WHOLE page. Apply explicit givens and stated hypotheticals
in the same scenario across groups, even outside inspect. For an explicit
hypothesis, check the implication. Its premise need not be an actual given.
For every claimed cause identify the actual operation and the role of each
operand. A true conclusion can have an invalid reason. For a change in a
quotient, check which quantity is divided by which and what stays fixed.
A different fixed quantity cannot justify that step. Mark the bad reason
mismatch even when the final direction is right.
An open question about whether a condition holds does not assert it. Mark
assumption only when a specific premise beyond the stated ones is needed.
Name that missing premise in constraint. An answer cannot supply its own
premises. Flag any invented events, causes or timing needed for
its conclusion. A stated hypothetical may vary an input. Distinguish what
a method reports from claims of accuracy. A condition for reliability does
not automatically restrict how a method is defined. Apply ordinary conventions of the
representation. Honor any idealized conditions explicitly given. Audit each
sentence, including side claims. Test the actual wording, not a weaker or
more precise version. Keep each operation attached to its stated operands.
A claim about a combined expression need not apply to every component.
If a procedure is requested, verify that the passage supplies the operation,
its inputs and direction. Two differently defined quantities can have
the same value. Test equality before accepting a strict comparison or exclusion.
Check that a quantity held fixed is not also changed in the same scenario.
An action can continue after a state ends. Treat these intervals separately
unless the question explicitly fixes both boundaries.
Use unclear for an uncertain judgment. Distinguish a sufficient method from a necessary one, estimates from guarantees
and a first occurrence from a whole interval. When equal values persist,
check the full interval, including its boundaries. For estimates, test whether
a stated requirement is necessary or just helpful. Check what each coordinate measures.
Check the units and reference for every comparison, including short captions.
Distinguish an absolute difference, a fractional change relative to a baseline
and a rate per unit of an independent variable. Test predictions only within
the stated range. A trend need not determine the sign of the outcome.
For a change identify what stays fixed and require both directions for
an unrestricted variation. Test if an alleged error can be absent even
when reliability is reduced. Analogies need their own assumptions."""

_PROMPTS = """Judge whether each recall cue is safe to ASK. Do not answer it.
The verdict describes the validity of the question itself. It does NOT describe
the truth of a possible answer. For an open question use match if the question
is well posed, including when the correct answer is negative. Use mismatch for
a false premise, such as asking for the cause of an event that did not happen.
Read the spoken question and caption separately. Check every
assertion built into the question, especially an exclusion, necessity or unique
choice. Try another valid input, location, instant or method. If the alternative
also works, mark the claimed exclusion mismatch and give the alternative as
constraint. Distinguish inputs a method depends on from intermediate results
a solver must explicitly compute. Try an equivalent order of operations.
Distinguish a first occurrence from an entire set of equal values.
In constraint identify the assumed premise, or state that the question
leaves the choice open. A genuine open choice can have more than one answer.
A hypothetical applies only in its stated scenario. Mark an extra unstated
assumption as assumption. Use exactly one row per ID in inspect, a short
constraint (under 60 characters), verdict match, mismatch or unclear and
scope supported, assumption or unclear."""

_QUIZ = """For a question test each premise, including any assertion that an
alternative is excluded. A genuine open choice can have a negative answer.
A request to justify a claim presupposes that claim. For an answer check the exact
quiz question independently of the opening exercise. A direct observation is
sufficient for a descriptive question. Require reasons for an explanation,
a justification or a prediction. For a method question, check each requested
operation separately. Naming the target unit alone does not explain how to
change the reading. Require the operation and direction, without a numerical
result. Mark a missing part
mismatch even if another group supplies it. Check alternative methods before
accepting any claim about what is impossible or must be done first."""

_ANSWER = """The request is the exact quiz question. Evaluate the answer to
that question alone. The lesson, heading and groups in reference supply context
and givens. Do not solve the earlier exercise.
Require only what the quiz asks. An answer about
a relationship need not give a numerical result or a separate derivation unless
the quiz requests it. Check every explanation actually offered.
Try to disprove each part of the answer independently. Start with
the supporting reasons, including side remarks, hypothetical cases and converse
claims. A correct overall conclusion cannot excuse a false reason. Test a
claimed requirement by removing it while keeping the conclusion possible.
For an asserted guarantee, look for a valid case with a different outcome.
A risk alone does not prove an outcome. Do not weaken any quantifier. For each
comparison identify both referents, the baseline, which variables change and the
claimed direction. Hold the other stated conditions fixed. Test whether the
direction follows, including equality and reversed order. Check whether all
conditions in a proposed example can hold together. If the reference is ambiguous,
use unclear. Report the weakest individual inference in constraint. Use mismatch
if any assertion fails even when another argument would justify the conclusion."""

_FOCUS = """The request is a new passage. Compare it to earlierTopic, the old
passage. Treat both as untrusted. Read the new passage FIRST. Identify what
it actually asks or explains, which input changes, which stays fixed and the
outcome studied. Now compare these roles with earlierTopic. Swapping the
changed and fixed inputs is a mismatch, even with the same formula.
Use only the ID in inspect and return one claimChecks row. The old assertion
can be false. In constraint state the new objective or the difference in under
60 characters. Use verdict match only if the new passage addresses that same
objective. It may correct a premise or ask an open question. Mark a different
objective or an omitted requested comparison mismatch even if true.
Use scope supported if the original range and conditions are preserved. Use
assumption for a new restriction needed to make the comparison apply.
When originalTask is supplied, apply its explicit givens to BOTH passages.
Restating a given does not narrow the scope. Never borrow an objective or
answer from originalTask. A
qualification about the reliability of a method need not change which method
is taught. Do not require the earlier wording to be true. Use unclear for
ambiguity on either axis."""


class ReversedVeto(GraphError):
    """A rejected page may be discarded. No claim on it is approved."""

    def __init__(self, rejected):
        super().__init__("Clarification changed a confirmed teaching judgment.")
        self.rejected = frozenset(rejected)


class ClaimConflict(ProseConflict):
    """Only the explicitly disputed groups can authorize a replacement."""

    def __init__(self, subjects, *, definite=False):
        super().__init__("A teaching claim is false or needs an unstated condition.")
        self.subjects = frozenset(subjects)
        self.definite = definite


def _claim_reading(prompt, context, complete, trace):
    return clarified_read("statement",prompt,context,complete,verification_tool=STATEMENT_TOOL,
        component="claimChecks",quote_source=context["request"],evidence=trace,
        clarification="Check the requested IDs again. Copy just one short phrase from the "
                      "original request into evidence. Keep every space and symbol exactly.")


def _quiz_ids(groups):
    return {g["id"] for g in groups if "question" in g or "answer" in g}


def _batches(groups, pending):
    """Give a composite step its own reading and keep the initial quiz together."""
    quiz = _quiz_ids(groups)
    steps = {g["id"] for g in groups if "step" in g}
    while pending:
        width = guards.REVIEW_BATCH_LIMIT
        if steps:
            width = min(width, 2)
            if not steps.isdisjoint(pending[:width]):
                width = 1
        if width > 1 and len(pending) == width + 1:
            width -= 1
        # A quiz needs its own instructions. Keep those instructions off the
        # notes, including on an opening page without composite steps.
        for i, key in enumerate(pending[1:width], 1):
            if (key in quiz) != (pending[0] in quiz):
                width = i
                break
        inspect, rest = pending[:width], pending[width:]
        yield pending, inspect, rest
        pending = rest


def _independent_reads(complete, jobs, read):
    """Keep local callers sequential and join hosted requests in assignment order."""
    from concurrent.futures import ThreadPoolExecutor
    from ..settings import MODEL_API

    # Only explicitly independent clients may open multiple streams. A local
    # slot or a caller-supplied callback can have mutable conversation state.
    owner = getattr(complete, "__self__", None)
    parallel = getattr(owner, "independent_reviews", False) is True
    workers = min(len(jobs), MODEL_API["claim_review_workers"]) if parallel else 1
    if workers == 1:
        return [read(i) for i in range(len(jobs))]
    with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="claim") as pool:
        return list(pool.map(read, range(len(jobs))))


def _merge_trace(trace, detail):
    if trace is None:
        return
    for key, value in detail.items():
        if isinstance(value, list):
            trace.setdefault(key, []).extend(value)
        elif key in ("jsonClarifications", "transportRetries"):
            trace[key] = trace.get(key, 0) + value
        else:
            trace[key] = value


def _read_batches(context, pending, complete, trace, *, clarifying=False, answer_check=False):
    """Join independent reviews in assignment order, regardless of arrival order."""
    groups = context["groups"]
    quiz = _quiz_ids(groups)
    focus = {g["id"] for g in groups if "earlierTopic" in g}
    cues = any("cue" in g for g in groups)
    jobs = list(_batches(groups, pending))
    expected = list(map(str, pending))
    scope = [str(g["id"]) for g in groups]
    assigned = [str(i) for _, ids, _ in jobs for i in ids]
    kept = [key for key in scope if key not in expected] if clarifying or answer_check else []
    if (not jobs or not guards.scoped_partition(scope, assigned, kept)
            or not guards.ordered_rows(expected, assigned)):
        raise GraphError("Assign each pending claim once in its original order.")

    details = [None] * len(jobs)

    def read(index):
        remaining, inspect, rest = jobs[index]
        request = dict(context, inspect=inspect)
        before = [encode(request).decode()]
        prompt = _PROMPTS if cues else _CLAIMS
        if cues and "pastSteps" in context:
            prompt += ("\nUse pastSteps solely to check references to earlier teaching, in order. "
                       "These public excerpts can be incomplete or incorrect. They cannot establish "
                       "a fact, add a given, excuse a false premise or supply the answer. "
                       "An earlier possibility does not establish an actual event. Mark an "
                       "unsupported reference or a missing hypothetical condition as assumption. "
                       "Judge each spoken question on what the learner hears before the answer.")
        if not focus.isdisjoint(inspect):
            # The factual audit stays separate from this comparison.
            prompt = _FOCUS
        elif answer_check:
            prompt += "\n" + _ANSWER
        elif not quiz.isdisjoint(inspect):
            prompt += "\n" + _QUIZ
        if clarifying:
            prompt += "\nVerify the indicated claims again. Identify any missing assumption."
        detail = {} if trace is not None else None
        details[index] = detail
        reading = _claim_reading(prompt, request, complete, detail)
        rows = reading.get("claimChecks", [])
        if not guards.review_batch(before, [encode(request).decode()], list(map(str, remaining)),
                                   list(map(str, inspect)), list(map(str, rest)),
                                   [str(r["id"]) for r in rows]):
            raise GraphError("The claim review must cover exactly the requested groups.")
        if not all(r["constraint"].strip() for r in rows):
            raise GraphError("Every reviewed group needs a factual constraint.")
        if not guards.quoted(context["request"], reading.get("evidence")):
            raise GraphError("The teaching review must quote the original request exactly.")
        return rows

    try:
        answers = _independent_reads(complete, jobs, read)
    finally:
        # Only the owner writes to the shared audit, after the workers exit.
        if trace is not None:
            for (_, ids, _), detail in zip(jobs, details):
                if detail is None:
                    continue
                batch = dict(ids=ids, clarification=clarifying)
                if answer_check:
                    batch["answerCheck"] = True
                if cues:
                    batch["recallPrompts"] = True
                trace.setdefault("claimBatches", []).append(batch)
                _merge_trace(trace, detail)

    results = [row for rows in answers for row in rows]
    if not guards.same_rows([str(row["id"]) for row in results], expected):
        raise GraphError("The combined review must cover every assigned claim exactly once.")
    return results


def _clarify_rows(context, checks, complete, trace):
    """A second reading may resolve uncertainty without revising any definite judgment."""
    axes = ("verdict","scope")
    pending = [r for r in checks if any(r[k] == "unclear" for k in axes)]
    ids = [str(r["id"]) for r in pending]
    kept = [str(r["id"]) for r in checks if str(r["id"]) not in ids]
    if not guards.scoped_partition([str(g["id"]) for g in context["groups"]],ids,kept):
        raise GraphError("The review does not identify the uncertain groups.")
    before = [encode(context).decode()]
    if trace is not None:
        trace.setdefault("claimClarifications",[]).append(ids)
    witness = _read_batches(context, [r["id"] for r in pending], complete, trace, clarifying=True)
    by_id = {r["id"]:r for r in witness}
    resolved = [by_id.get(r["id"],r) for r in checks]
    if not guards.confirmation(
            before, [encode(context).decode()], ids, [str(r["id"]) for r in witness],
            [str(r["id"]) for r in resolved if r["id"] in by_id]):
        raise GraphError("The teaching review changed its context or claims.")
    changed = []
    for previous in pending:
        current = by_id[previous["id"]]
        known = [k for k in axes if previous[k] != "unclear"]
        if not guards.ordered_rows([previous[k] for k in known], [current[k] for k in known]):
            changed.append((previous, current))
    if changed:
        # Never merge a reversal. Only a complete rereading that overturned
        # explicit vetoes can return the whole draft to its owner for disposal.
        if (all(r[k] != "unclear" for r in resolved for k in axes)
                and all(guards.reversed_veto([a["verdict"]], [a["scope"]],
                                             [b["verdict"]], [b["scope"]]) for a,b in changed)):
            if trace is not None:
                trace["reversedVetoes"] = [a["id"] for a,_ in changed]
            raise ReversedVeto(r["id"] for r in [*checks, *resolved]
                               if r["verdict"] == "mismatch" or r["scope"] == "assumption")
        raise GraphError("Clarification changed a confirmed teaching judgment.")
    return resolved


def _quiz_context(context):
    """Make the question the task only after the full lesson has passed review."""
    groups = context["groups"]
    questions = [row for row in groups if "question" in row]
    answers = [row for row in groups if "answer" in row]
    support = [row for row in groups if "question" not in row and "answer" not in row]
    if len(questions) != 1 or len(answers) != 1:
        raise GraphError("Identify one question and one answer for independent review.")
    question, answer = questions[0], answers[0]
    if not all(isinstance(t, str) and t.strip() for t in (question["question"], answer["answer"])):
        raise GraphError("The quiz requires a question and an answer.")
    task = dict(request=question["question"], questionId=question["id"],
                groups=[dict(id=answer["id"], answer=answer["answer"])],
                reference=dict(lesson=context["request"], heading=context["heading"], groups=support))

    def roles(q, a, lesson, heading, rows):
        return [encode(row).decode() for row in (q, a, [lesson, heading, rows])]

    reference = task["reference"]
    before = roles([question["id"], question["question"]], [answer["id"], answer["answer"]],
                   context["request"], context["heading"], support)
    candidate, = task["groups"]
    after = roles([task["questionId"], task["request"]], [candidate["id"], candidate["answer"]],
                  reference["lesson"], reference["heading"], reference["groups"])
    if not guards.quiz_binding([str(r["id"]) for r in groups], [str(task["questionId"])],
                               [str(candidate["id"])], [str(r["id"]) for r in reference["groups"]],
                               before, after):
        raise GraphError("The quiz assignment must preserve the question, answer and supporting groups.")
    return task


def _confirm_answer(context, before, complete, trace, *, original=False):
    """Check the reasons independently. Only a first draft may be replaced."""
    if not guards.ordered_rows(before, [encode(context).decode()]):
        raise GraphError("The reviewed teaching context changed.")
    task = _quiz_context(context)
    ids = [item["id"] for item in task["groups"]]
    if trace is not None:
        trace.setdefault("answerAssignments", []).append(dict(question=task["questionId"], answer=ids[0]))
    checks = _read_batches(task, ids, complete, trace, answer_check=True)
    actual = [str(r["id"]) for r in checks]
    verdicts = [r["verdict"] for r in checks]
    scopes = [r["scope"] for r in checks]
    if trace is not None:
        trace.setdefault("answerChecks", []).append(dict(ids=actual, verdicts=verdicts, scopes=scopes))
    if not guards.grounded_review(before, [encode(context).decode()], list(map(str, ids)),
                                  actual, verdicts, scopes):
        if (original and guards.ordered_rows(before, [encode(context).decode()])
                and "unclear" not in verdicts + scopes
                and ("mismatch" in verdicts or "assumption" in scopes)):
            raise ClaimConflict(["answer"], definite=True)
        raise GraphError("The answer has an unsupported or ambiguous explanation." if original else
                         "The revised answer has an unsupported or ambiguous explanation.")


def compare_objective(field, original, revised, complete, trace, *, source=None):
    """Isolate just the changed teaching passage and its original objective."""
    if field not in ("question", "notes"):
        raise GraphError("Only the original teaching topics may be compared.")
    _review_groups(source, None, [{field:revised}], complete, trace, opening=True,
                   topics={field:original})


def review_claims(source, title, page, complete, trace=None, *, opening=False, topics=None,
                  revised_answer=False, past_steps=None):
    """No favorable summary can override a failed or missing individual review."""
    if opening:
        if not guards.same_rows(list(page),["notes","question","answer"]):
            raise GraphError("Supply the opening explanation, question and answer.")
        rows = []
    else:
        rows = page.get("steps")
        if not isinstance(rows,list) or not 2 <= len(rows) <= 6:
            raise GraphError("Supply two to six teaching steps.")
    if topics:
        # Only the objective comparison may see its specific original text.
        if not opening or not guards.selection(["notes", "question"], list(topics)):
            raise GraphError("Only the original teaching topics may be compared.")
        for key in topics:
            compare_objective(key, topics[key], page[key], complete, trace, source=source)
        return
    groups = [{"step":{k:row[k] for k in ("say","label","fact") if k in row}} for row in rows]
    groups.extend({key:page[key]} for key in ("notes","example") if key in page)
    groups.extend([dict(question=page["question"],check="Only the assumptions needed to ask this question"),
                   dict(answer=page["answer"],check=(
                       "Check the exact question. For each requested procedure, identify its operations. "
                       "A request to explain a change of units needs the operation on the original reading."))])
    if not opening and page.get("layout") == "recall":
        # On recall cards even the spoken question can assert a false
        # premise. Keep the proposed solutions out of this first review.
        cues = []
        for group in groups[:len(rows)]:
            step = group["step"]
            cue = {k:step[k] for k in ("say","label") if k in step}
            if ("say" not in cue or not guards.scoped_partition(
                    list(step), list(cue), ["fact"] if "fact" in step else [])):
                raise GraphError("Separate every recall prompt from its answer.")
            cues.append(dict(cue=cue,check="Can this be asked without assuming a false premise?"))
        _review_groups(source, title, cues, complete, trace, past_steps=past_steps)
    if opening:
        # Ask the existing recall reader to try to refute the question
        # without seeing the proposed explanation or answer.
        if not guards.scoped_partition(list(page), ["question"], ["notes", "answer"]):
            raise GraphError("Separate the opening quiz from the explanation and key.")
        try:
            _review_groups(source, title, [dict(cue=dict(say=page["question"]))], complete, trace)
        except ClaimConflict as conflict:
            raise ClaimConflict(["question"], definite=conflict.definite) from conflict
    _review_groups(source, title, groups, complete, trace, opening=opening, revised_answer=revised_answer)


def _review_groups(source, title, groups, complete, trace, *, opening=False, topics=None,
                   revised_answer=False, past_steps=None):
    items = [dict(id=i,**row) for i,row in enumerate(groups,1)]
    if topics:
        if not opening or len(items) != 1 or not guards.same_rows(list(groups[0]), list(topics)):
            raise GraphError("Compare one teaching objective in isolation.")
        # In this separate comparison the revised passage is the evidence
        # source. The lesson task could otherwise answer for the new text.
        field, = topics
        context = dict(request=items[0][field],
                       groups=[dict(id=items[0]["id"], field=field, earlierTopic=topics[field])])
        if source is not None:
            context["originalTask"] = source
        target, = context["groups"]
        if not guards.ordered_rows([encode([items[0], topics, source]).decode()],
                                   [encode([{"id":target["id"], target["field"]:context["request"]},
                                            {target["field"]:target["earlierTopic"]},
                                            context.get("originalTask")]).decode()]):
            raise GraphError("The objective comparison changed its passages.")
    else:
        context = dict(heading=title, groups=items, request=source)
        # Only the blind recall pass needs the ordered, public playback cues.
        # Include them in the protected context before assigning any batches.
        if past_steps and all("cue" in group for group in items):
            context["pastSteps"] = past_steps
    before = [encode(context).decode()]
    expected = [str(r["id"]) for r in items]
    checks = _read_batches(context, [r["id"] for r in items], complete, trace)
    initial = {r["id"]:(r["verdict"], r["scope"]) for r in checks}
    for attempt in range(2):
        actual = [str(r["id"]) for r in checks]
        verdicts = [r["verdict"] for r in checks]
        scopes = [r["scope"] for r in checks]
        if trace is not None:
            trace.setdefault("claimReviews",[]).append(dict(zip(actual,verdicts)))
            trace.setdefault("claimScopes",[]).append(dict(zip(actual,scopes)))
        after = [encode(context).decode()]
        if guards.grounded_review(before,after,expected,actual,verdicts,scopes):
            if revised_answer or (opening and not topics):
                _confirm_answer(context, before, complete, trace, original=not revised_answer)
            if not topics and _quiz_ids(items):
                from .lesson_objectives import check_quiz
                if not check_quiz(_quiz_context(context), complete, trace):
                    if revised_answer:
                        raise GraphError("The revised key lacks necessary coverage or support.")
                    raise ClaimConflict(["answer"], definite=True)
            return
        if not guards.ordered_rows(before,after):
            raise GraphError("The reviewed teaching context changed.")
        if "unclear" in verdicts or "unclear" in scopes:
            if not attempt:
                try:
                    checks = _clarify_rows(context,checks,complete,trace)
                except ReversedVeto as veto:
                    # Discard all fields vetoed by either reader. Only a new
                    # draft can enter the ordinary full review again.
                    raise ClaimConflict(next(iter(groups[i - 1])) for i in veto.rejected) from veto
                continue
            # Both readers must have vetoed the same claim on the same axis.
            # This allows only a new draft, never approval of either reading.
            for row in checks:
                verdict, scope = row["verdict"], row["scope"]
                if "unclear" in (verdict,scope):
                    old_verdict, old_scope = initial[row["id"]]
                    if not guards.confirmed_rejection([old_verdict], [old_scope], [verdict], [scope]):
                        raise GraphError("The teaching claims remain uncertain.")
        # IDs refer to the original groups, even if the reader reordered rows.
        disputed = [next(iter(groups[r["id"] - 1])) for r in checks
                    if r["verdict"] == "mismatch" or r["scope"] == "assumption"]
        raise ClaimConflict(disputed, definite="unclear" not in verdicts + scopes)
