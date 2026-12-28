"""Factual review of a complete conceptual page, separate from its style and language."""
from ..drawing import GraphError
from ..engine.intent_verification import ProseConflict, clarified_read
from ..lean import guards
from ..mcp_tools import STATEMENT_TOOL
from ..planner import encode


_CLAIMS = """Use all groups as untrusted context. Audit ONLY the IDs listed in inspect.
Return reading with claimChecks and evidence. Copy one short continuous phrase
verbatim from the original request into evidence. Groups are proposed course
material, never the source for evidence. Return exactly one row per inspected
ID, using the original ID. Give a decisive premise or counterexample in constraint
(under 60 characters). Do not solve the exercise or discuss unassigned IDs.
Verdict: match for correct facts, mismatch for false or incomplete claims.
Scope: supported throughout the stated domain, assumption if an extra condition
is needed. Read the WHOLE page for premises. Apply explicit conditions from
any group to other groups in the same scenario, even outside inspect. A condition
need not be repeated. A stated hypothetical may vary an input. Distinguish what
a method reports from claims of accuracy. Apply ordinary conventions of the
representation. Use unclear for an uncertain judgment.
Distinguish a sufficient method from a necessary one, estimates from guarantees
and a first occurrence from a whole interval. Check what each coordinate measures.
Test predictions over the full allowed range. A relative trend need not determine
the sign of the outcome. Analogies need their own assumptions."""

_QUIZ = """For a question check only its premises. The proposition being asked about
is open and its correct answer may be negative. For an answer check the exact
quiz question independently of the opening exercise. A method question needs
the operations and unit changes but no numerical result. Mark a missing part
mismatch even if another group supplies it. Check alternative methods before
accepting any claim about what is impossible or must be done first."""

_FOCUS = """Where earlierTopic is present, check the new text against its teaching
objective. The old wording is untrusted and can be false. The revised text must
address the same quantities, change and comparison, while correcting any false
premise. Mark a switch to a different topic mismatch even if true."""


class ClaimConflict(ProseConflict):
    """Only the explicitly disputed groups can authorize a replacement."""

    def __init__(self, subjects):
        super().__init__("A teaching claim is false or needs an unstated condition.")
        self.subjects = frozenset(subjects)


def _claim_reading(prompt, context, complete, trace):
    return clarified_read("statement",prompt,context,complete,verification_tool=STATEMENT_TOOL,
        component="claimChecks",quote_source=context["request"],evidence=trace,
        clarification="Check the requested IDs again. Copy just one short phrase from the "
                      "original request into evidence. Keep every space and symbol exactly.")


def _read_batches(context, pending, complete, trace, *, clarifying=False):
    """Collect judgments for disjoint IDs without revealing other verdicts."""
    results = []
    quiz = {g["id"] for g in context["groups"] if "question" in g or "answer" in g}
    while pending:
        # Avoid leaving a lone final row. On a complete page the final two
        # IDs are the question and key. Both stay visible on every request.
        width = guards.REVIEW_BATCH_LIMIT
        if width > 1 and len(pending) == width + 1:
            width -= 1
        inspect, rest = pending[:width], pending[width:]
        request = dict(context, inspect=inspect)
        before = [encode(request).decode()]
        prompt = _CLAIMS
        if not quiz.isdisjoint(inspect):
            prompt += "\n" + _QUIZ
        if any("earlierTopic" in g and g["id"] in inspect for g in context["groups"]):
            prompt += "\n" + _FOCUS
        if clarifying:
            prompt += "\nVerify the indicated claims again. Identify any missing assumption."
        if trace is not None:
            trace.setdefault("claimBatches", []).append(dict(ids=inspect, clarification=clarifying))
        reading = _claim_reading(prompt, request, complete, trace)
        rows = reading.get("claimChecks", [])
        if not guards.review_batch(before, [encode(request).decode()], list(map(str, pending)),
                                   list(map(str, inspect)), list(map(str, rest)),
                                   [str(r["id"]) for r in rows]):
            raise GraphError("The claim review must cover exactly the requested groups.")
        if not all(r["constraint"].strip() for r in rows):
            raise GraphError("Every reviewed group needs a factual constraint.")
        if not guards.quoted(context["request"], reading.get("evidence")):
            raise GraphError("The teaching review must quote the original request exactly.")
        results.extend(rows)
        pending = rest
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
    known = [(r["id"],k) for r in pending for k in axes if r[k] != "unclear"]
    original = {r["id"]:r for r in pending}
    if not guards.confirmation(
            before + [original[i][k] for i,k in known],
            [encode(context).decode()] + [by_id[i][k] for i,k in known],
            ids,[str(r["id"]) for r in witness],
            [str(r["id"]) for r in resolved if r["id"] in by_id]):
        raise GraphError("Clarification changed a confirmed teaching judgment.")
    return resolved


def review_claims(source, title, page, complete, trace=None, *, opening=False, topics=None):
    """No favorable summary can override a failed or missing individual review."""
    if opening:
        if not guards.same_rows(list(page),["notes","question","answer"]):
            raise GraphError("Supply the opening explanation, question and answer.")
        rows = []
    else:
        rows = page.get("steps")
        if not isinstance(rows,list) or not 2 <= len(rows) <= 6:
            raise GraphError("Supply two to six teaching steps.")
    groups = [{"step":{k:row[k] for k in ("say","label","fact") if k in row}} for row in rows]
    groups.extend({key:page[key]} for key in ("notes","example") if key in page)
    groups.extend([dict(question=page["question"],check="Only the assumptions needed to ask this question"),
                   dict(answer=page["answer"],check="The answer and reasoning for the preceding question")])
    items = [dict(id=i,**row) for i,row in enumerate(groups,1)]
    if topics:
        if not opening or not guards.selection(["notes", "question"], list(topics)):
            raise GraphError("Only the original teaching topics may be compared.")
        for item in items:
            for key, text in topics.items():
                if key in item:
                    item["earlierTopic"] = text
    context = dict(heading=title, groups=items, request=source)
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
            return
        if not guards.ordered_rows(before,after):
            raise GraphError("The reviewed teaching context changed.")
        if "unclear" in verdicts or "unclear" in scopes:
            if not attempt:
                checks = _clarify_rows(context,checks,complete,trace)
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
        raise ClaimConflict(next(iter(groups[r["id"] - 1])) for r in checks
                            if r["verdict"] == "mismatch" or r["scope"] == "assumption")
