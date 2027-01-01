"""Check source-bound units and decimal display requests for worksheets."""
from ..drawing.graphics import GraphError
from ..lean import guards
from ..subjects import reporting
from .confirmation import confirm


_INSTRUCTIONS = """Read only the measurement scale and decimal display instructions.
Return numericalReport with lengthUnit and rounding, plus lengthWord and evidence.
Use only the output symbol IDs given in available. For each result explicitly assigned
a decimal precision give {symbol,places} once. places counts digits AFTER the decimal
point (nearest integer 0, tenths 1, hundredths 2 and so on). A precision on one result
does not apply to others unless stated. Do not infer precision from the input decimals.
Use [] for no rounding, exact answers or no stated precision. Never calculate a result. Return status unclear for significant
figures, unsupported precision or uncertain scope.
If lengthInputs is empty, use "" for both length fields. Otherwise copy the common
length word or symbol verbatim as lengthWord, use the matching standard length symbol
at that exact scale as lengthUnit. Never use area units or an angle as a length.
Use "" for both if lengths are unitless. A quantity in words can denote a length scale. Reject mixed length scales or conversions
with status unclear. Copy evidence as one verbatim excerpt of the request."""


def clarify_report(op, args, source, request, complete, trace):
    """Only hosted drafts may replace an invalid report before tool execution."""
    from ..subjects.geometry import InvalidFigure
    from ..subjects.library import REPORTS
    from ..subjects.science import QUANTITIES
    if (not request.get("json_object") or op not in REPORTS or not isinstance(args,dict)
            or "report" not in args or not guards.permutation([*QUANTITIES[op],"report"],list(args))):
        return args
    try:
        reporting.policy(REPORTS[op],args["report"])
    except InvalidFigure as error:
        evidence = dict(rejected=str(error))
        if trace is not None:
            trace["reportClarification"] = evidence
        return review_report(source, REPORTS[op], args, None, complete, evidence, invalid=True)
    return args


def review_report(source, spec, args, selected, complete, evidence, *, invalid=False):
    from ..mcp_tools import OPERANDS_TOOL
    from .intent_verification import clarified_read, _confirm_unit_name
    all_outputs = {s:dict(unit=u,formula=f) for s,u,f in spec["outputs"]}
    available = {s:all_outputs[s] for s in selected or all_outputs}
    data = dict(request=source, lengthInputs=spec.get("lengthInputs",[]), available=available)

    def read():
        result = clarified_read("operands", _INSTRUCTIONS, data, complete,
            verification_tool=OPERANDS_TOOL, component="numericalReport",
            quote_source=source, evidence=evidence,
            clarification="Check which final reading each precision modifies. Distinguish "
                          "units on the supplied lengths from the angular or area output unit.")
        if ("numericalReport" not in result or not guards.quoted(source,result.get("evidence"))
                or result["lengthWord"] and not guards.quoted(source,result["lengthWord"])):
            raise GraphError("Cannot confirm the original units and precision.")
        report = result["numericalReport"]
        _, rounding = reporting.policy(spec, report)
        if not guards.selection(list(available), list(rounding)):
            raise GraphError("The requested precision names an unavailable result.")
        return report, result["lengthWord"]

    def facts(report):
        unit, places = reporting.policy(spec,report)
        return [("length",unit), *[("places",s,n) for s,n in places.items()]]

    empty = dict(lengthUnit="",rounding=[])
    requested, spelling = read()
    witness = None

    def check_word():
        report, word = read()
        if not guards.ordered_rows([spelling], [word]):
            raise GraphError("The original length expressions disagree.")
        return facts(report)

    if spelling != requested["lengthUnit"]:
        from .confirmation import same_facts
        witness = check_word()
        if not same_facts(facts(requested), witness):
            raise GraphError("The original units or precision disagree.")
        _confirm_unit_name("operands", source, requested["lengthUnit"], spelling, complete, evidence)

    def revise(draft):
        if requested == empty:
            draft.pop("report",None)
        else:
            draft["report"] = requested
        return draft
    return confirm("worksheet units and rounding", args, facts(requested),
        project=lambda a:[("invalid",)] if invalid and a is args else facts(a.get("report",empty)),
        protected=lambda a:[{k:v for k,v in a.items() if k!="report"}],
        reread=lambda: witness if witness is not None else check_word(), revise=revise, evidence=evidence)
