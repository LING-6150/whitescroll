"""Independent, source-only review of calculations on measured data."""
from fractions import Fraction

from ..drawing import GraphError
from ..lean import guards, runtime
from ..subjects import samples
from .confirmation import confirm, same_facts


_WORK = """Independently identify the requested chart and ALL additional calculations.
Return chartView (bar, line, scatter, unspecified for an unspecified plot, or sample
if no plot is requested), chartWork, observations, rateUnit, scales and verbatim evidence.
Use scales [] unless the question explicitly requests BOTH limits AND a tick step
on a numeric axis. Then include {axis:"x" or "y",lower,upper,step} for EACH such axis.
Never infer scale instructions from the measurements or sampling interval alone.
Keep the INPUT units of the axes separate from the requested OUTPUT unit of a slope.
Use rateUnit only for an explicitly stated rate result unit. Otherwise return rateUnit "".
The entire rateUnit string must occur verbatim in the question. For a rate expressed
only in prose leave rateUnit empty. Never assemble a unit from separate words. Keep the original measured unit in chartWork.yUnit.
chartWork is {language,queries,xUnit,yUnit,resultsOnly}. Use resultsOnly true ONLY
for an explicit request to give final results without working. Otherwise use false. Choose en or zh from the requested output
language or the language of the question. Keep the original measurement scales.
Use yUnit for the measured values. For statistics or ordering use the exact original unit
as written, preferring a supplied symbol. Set xUnit to "" unless calculating intervals.
For interval calculations use the horizontal scale as xUnit and the vertical scale as
yUnit. Keep explicit unit symbols verbatim. For rate calculations requested in words
alone, keep both original axis unit spellings together. When a compound symbol is
supplied, use the matching symbols on both axes. For a rate requested in Y/X express the measured vertical
unit as Y and the horizontal unit as X. When differentiating velocity use the
original speed unit on the vertical axis and the time unit on the horizontal axis.
For a measured Y/X and a requested Y/X² use the single matching time symbol X
as xUnit, even if the question also spells it out. Keep all scales unchanged.
Do not change scales. Use "" for a dimensionless quantity.
In queries preserve request order and include each required task once:
ascending or descending only for explicit ordering, minimum, maximum, sum, mean
(arithmetic average of individual observations), median, range (max minus min),
netChange (last y minus first y over the full span), averageRate (that change
divided by last x minus first x), rates (signed slope of each
successive interval, including acceleration), decreaseRates (positive rate of
decline per interval), distance (total distance travelled from velocity or speed),
area (signed integral or displacement). For cumulative readings use netChange
for total accumulated during the observation and averageRate for the overall
rate including any stops. Use both axis units for these queries. Reserve sum and
mean for requests about individual sample values. For average speed on a
distance-time graph use averageRate. On a position graph with reversals this
would give signed velocity, so mark an unsupported speed calculation unclear.
Distinguish the requested result from the
calculation method. If area is the method to find distance travelled, use distance
alone for that result, even on an entirely positive trace. Only include both
area and distance if both signed and absolute results are independently requested.
Use all intervals of the piecewise linear trace for rates, area and distance.
Do not turn the span of an axis into a range calculation. Plotting, highlighting
an extreme, drawing a guide, reporting largest adjacent rise or fall and percentage
change have their own chart fields. Exclude these from queries. When there are no
additional calculations use [] for BOTH queries and observations. Otherwise copy
all original numeric observations (vertical readings) in original order including
repeats. For a line, give one vertical reading at EACH plotted point. A value held constant
through an interval is present at both endpoints. Never include horizontal values, sort
numbers or calculate results.
Use status unclear if other calculations, conversions, subsets, or scope are uncertain."""


def _numbers(values):
    return [str(Fraction(str(n))) for n in values]


def review_work(kind, args, source, complete, evidence, *, allow_change=True):
    from .intent_verification import _confirm_unit_name, _read, clarified_read
    from ..mcp.readings import ChartWorkFormat
    from ..mcp_tools import OPERANDS_TOOL
    if kind == "chart":
        view = args["type"]
        values = [y for x,y in args["points"]]
    elif kind == "bars":
        view = "bar"
        values = args.get("readings",[])
    else:
        view = "sample"
        values = args["values"]

    boundary = dict(verification_tool=OPERANDS_TOOL,component="chartWork",evidence=evidence)

    def clarify(dispute):
        original = dispute.reading
        if not guards.quoted(source,original["evidence"]):
            raise GraphError("The measurement excerpt must be copied verbatim.")
        if original["observations"] and not guards.ordered_rows(
                _numbers(values),_numbers(original["observations"])):
            raise GraphError("The measurements or their order differ from the request.")
        hint = {
            "observations": "Without calculations leave observations and queries empty. "
                            "For calculations include every plotted reading in order.",
            "yUnit": "Read the physical unit of each plotted value before taking a slope. "
                     "Give the requested derivative unit separately in rateUnit.",
            "rateUnit": "Use only a verbatim requested slope symbol, with its complete denominator. "
                        "If the user describes a rate in words, give an empty rateUnit.",
            "xUnit": "Use the standard symbol for the horizontal scale in the requested rate. "
                     "Keep its original magnitude. For different scales return status unclear.",
        }[dispute.field]
        contract = (dict(boundary,component="chartWorkSymbols")
                    if dispute.field == "xUnit" else boundary)
        fresh = _read("chart",_WORK+"\n"+hint,dict(request=source),complete,**contract)
        if "chartWork" not in fresh:
            raise GraphError("The requested measurements are unclear.")

        # A prose rate can be written with a spelled-out time or an equivalent
        # symbol. Require the original token, a registered counterpart and
        # independent confirmation before comparing the remaining fields.
        alias = None
        if dispute.field == "rateUnit":
            a,b = original["chartWork"]["xUnit"],fresh["chartWork"]["xUnit"]
            if a != b:
                literal,symbol = (b,a) if a in runtime.WORKSHEET_SCALES else (a,b)
                if (literal in runtime.WORKSHEET_SCALES or symbol not in runtime.WORKSHEET_SCALES
                        or not literal or not guards.quoted(source,literal)):
                    raise GraphError("The horizontal scale changed while checking the rate.")
                alias = literal,symbol

        def protected(row):
            work = row["chartWork"]
            if not work["queries"]:
                # With no calculations, neither rendering includes any steps.
                work = dict(work,resultsOnly=False)
            if alias:
                work = dict(work,xUnit=alias[1])
            if dispute.field in ("xUnit","yUnit"):
                # The tool checks that the new axes reproduce the exact rate.
                work = {k:v for k,v in work.items() if k!=dispute.field}
            rate = None if dispute.field=="rateUnit" else row["rateUnit"]
            return [dict(view=row["chartView"],rate=rate,work=work,scales=row["scales"])]

        if not same_facts(protected(original),protected(fresh)):
            raise GraphError("Clarification changed the requested calculation or scale.")
        if alias:
            _confirm_unit_name("chart",source,*alias,complete,evidence)
        if dispute.field == "xUnit":
            literal = original["chartWork"]["xUnit"]
            symbol = fresh["chartWork"]["xUnit"]
            if (not guards.quoted(source,literal) or symbol not in runtime.WORKSHEET_SCALES
                    or not guards.quoted(original["rateUnit"],symbol)):
                raise GraphError("The horizontal unit needs a matching symbol at the same scale.")
            _confirm_unit_name("chart",source,literal,symbol,complete,evidence)
        if evidence is not None:
            evidence.setdefault("formatClarifications",[]).append([dispute.field])
        return fresh

    def read():
        try:
            data = clarified_read("chart",_WORK,dict(request=source),complete,**boundary,
                quote_source=source,clarification="Separate graph marks from requested arithmetic. "
                "Check every original observation and preserve duplicate readings.")
        except ChartWorkFormat as dispute:
            data = clarify(dispute)
        else:
            if data.get("rateUnit") and not guards.quoted(source,data["rateUnit"]):
                data = clarify(ChartWorkFormat(data,"rateUnit"))
        if "chartWork" not in data or not guards.quoted(source,data.get("evidence")):
            raise GraphError("Could not verify the requested calculations on the data.")
        work = data["chartWork"]
        if data["rateUnit"] and not guards.quoted(source,data["rateUnit"]):
            raise GraphError("Copy the requested rate unit from the source.")
        views = [view] if view=="sample" else [view,"unspecified"]
        if not guards.selection(views,[data["chartView"]]):
            raise GraphError("The chosen presentation cannot show the requested results.")
        scales = data["scales"]
        if not work["queries"] and view != "sample":
            return None,scales
        if not guards.ordered_rows(_numbers(values),_numbers(data["observations"])):
            raise GraphError("The measurements or their order differ from the request.")
        if kind == "bars" and (args["initial"] is not None or "changes" in args):
            raise GraphError("Specify directly measured bars for these calculations.")
        for k in ("xUnit","yUnit"):
            unit = work[k]
            if unit and not (guards.quoted(source,unit) or unit in runtime.WORKSHEET_SCALES):
                raise GraphError("The source does not establish the measurement unit.")
        if not work.get("resultsOnly"):
            work = {k:v for k,v in work.items() if k!="resultsOnly"}
        return work,scales

    def facts(result):
        work,scales = result
        rows = [("ticks",row["axis"],*_numbers(row[k] for k in ("lower","upper","step")))
                for row in scales]
        if work:
            rows.extend([("axis",work["xUnit"],work["yUnit"]),("language",work["language"]),
                         ("resultsOnly",work.get("resultsOnly",False)),
                         *[("query",i,q) for i,q in enumerate(work["queries"])]])
        return rows

    wanted = read()
    def revise(draft):
        if not allow_change:
            raise GraphError("The supplied calculations disagree with the original request.")
        for key,value in zip(("work","scales"),wanted):
            if value:
                draft[key] = value
            else:
                draft.pop(key,None)
        return draft

    return confirm("requested data calculations",args,facts(wanted),
        project=lambda draft:facts((draft.get("work"),draft.get("scales",[]))),
        protected=lambda draft:[{k:v for k,v in draft.items() if k not in ("work","scales")}],
        reread=lambda:facts(read()), revise=revise,evidence=evidence)
