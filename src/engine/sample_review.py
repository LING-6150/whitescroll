"""Independent, source-only review of calculations on measured data."""
from fractions import Fraction

from ..drawing import GraphError
from ..lean import guards, runtime
from ..subjects import samples
from .confirmation import agree, confirm, decimal_literals, same_counts, same_facts


_WORK = """Independently identify the requested chart and ALL additional calculations.
Return chartView (bar, line, scatter, unspecified for an unspecified plot, or sample
if no plot is requested), chartWork, observations, rateUnit, scales and verbatim evidence.
First separate the chart's own tasks from extra queries. Plotting, highlighting
an extreme, guides, largest adjacent rise or fall and percentage change have
dedicated fields checked separately. Percentage increase or decrease is supported
there. Never encode a percent comparison as a rate or netChange here.
If ONLY these chart tasks are requested, return the requested chartView and
a full chartWork containing queries:[]. Set top-level observations:[] and rateUnit:"".
Otherwise include every additional requested calculation in queries.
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
Limit xUnit and yUnit to 12 characters each. Copy the unit alone. For counts,
use only the counted unit without the surrounding description, verbs or time period.
Never truncate a unit to fit. For statistics or ordering use the exact original unit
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
(arithmetic average of individual observations), median, mode (most frequent repeated values), range (max minus min),
initialValue or finalValue (first or last y on a numeric line, even if that
reading is also an extreme, but only when explicitly requested),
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
Do not turn the span of an axis into a range calculation.
With empty queries use observations:[]. With nonempty queries copy
all original numeric observations (vertical readings) in original order including
repeats. For a line, give one vertical reading at EACH plotted point. A value held constant
through an interval is present at both endpoints. Never include horizontal values, sort
numbers or calculate results.
Use status unclear if other calculations, conversions, subsets, or scope are uncertain."""


STAGE_INSTRUCTIONS = """First distinguish direct measurements from a line DEFINED by
successive durations and constant rates. Explicit coordinate pairs are direct
measurements even if the graph is straight and a rate or distance is requested.
Use chartType and points for those. Never derive a duration or a rate from endpoints.
ONLY for given durations and rates use this alternative
instead of chartType or points. Return lineStages {xStart,yStart,stages}, stageWork
{queries,language,xUnit,yUnit,resultsOnly}, scales and evidence. Never calculate
vertices. Give the numeric starting coordinates (xStart zero for elapsed time),
then one {duration,rate,excerpt} per interval. Use the signed rate in the original
units, negative for a decrease and zero for an explicit hold. Copy a nonoverlapping,
verbatim excerpt containing just that stage including its duration and rate.
Keep both axis units verbatim in stageWork. Use en or zh, resultsOnly true only if
workings are explicitly excluded. List each requested calculation in order, including
initialValue and finalValue for requested endpoint readings, minimum, maximum,
range, netChange for the signed overall difference, averageRate, or rates for every
interval slope. Use [] for no calculations. Use scales [] unless explicit bounds AND
tick spacing were requested. Use unclear for conversions, subsets, comparisons
outside these options, missing data or uncertain signs. For all other charts use
the direct measurement instructions below.
"""


def _numbers(values):
    return [str(Fraction(str(n))) for n in values]


def _stage_facts(source, data):
    """Bind every operand to its occurrence before comparing derived vertices."""
    if "lineStages" not in data or not guards.quoted(source, data.get("evidence")):
        raise GraphError("The line definition needs an independent source reading.")
    line, work = data["lineStages"], data["stageWork"]
    points = samples.stage_points(line)
    samples.validate(work, allow_empty=True)
    if not all(guards.quoted(source,work[k]) for k in ("xUnit","yUnit")):
        raise GraphError("Copy both original measurement units for the rates.")

    def literals(text):
        return [str(Fraction(token)) for token in decimal_literals(text)]

    # Bind by ordinal number, independent of punctuation around the excerpt.
    x, y = points[0]
    facts = [("origin",str(x),str(y))]
    cursor = 0
    remaining = []
    for i,stage in enumerate(line["stages"]):
        quote = stage["excerpt"]
        start = source.find(quote,cursor)
        if start < 0 or not guards.quoted(source,quote):
            raise GraphError("Quote each interval in source order without overlap.")
        remaining.extend(literals(source[cursor:start]))
        duration, rate = _numbers((stage["duration"],stage["rate"]))
        tokens = literals(quote)
        operands = [duration]
        if rate != "0" or len(tokens) > 1:
            operands.append(str(abs(Fraction(rate))))
        if not same_counts(tokens,operands):
            raise GraphError("A quoted interval does not establish its duration and rate.")
        facts.append(("stage",i,len(literals(source[:start])),duration,rate))
        cursor = start + len(quote)
    remaining.extend(literals(source[cursor:]))
    supplied = [str(abs(y))]
    for tick in data["scales"]:
        supplied.extend(str(abs(Fraction(str(tick[k])))) for k in ("lower","upper","step"))
    if x or len(remaining) > len(supplied):
        supplied.append(str(abs(x)))
    if not same_counts(remaining,supplied):
        raise GraphError("The declared origin and intervals must account for all measurements.")
    return facts, points


def _stage_vertices(proposed, verified):
    """Retain absolute readings. Only a local signed change can stand in for a level."""
    from ..drawing import graphics

    if len(proposed) != len(verified):
        raise GraphError("The line must include each verified endpoint in order.")
    actual = [_numbers([graphics._number(x), graphics._number(y)]) for x,y in proposed]
    if not guards.ordered_rows(actual[0], _numbers(verified[0])):
        raise GraphError("The starting point must match the original line.")
    points = list(proposed)
    for i, (x, y) in enumerate(verified[1:], 1):
        endpoint = _numbers((x, y))
        if actual[i] == endpoint:
            continue
        _, _, change = runtime.span_values(verified[i-1][1], y)
        if not guards.stage_vertex(actual[i], endpoint, _numbers((x, change))):
            raise GraphError("The line must include each verified endpoint in order.")
        number = int(y) if y.denominator == 1 else float(y)
        if Fraction(str(number)) != y:
            raise GraphError("The verified line needs more precision than the chart supports.")
        points[i] = [proposed[i][0], number]
    return points


def review_stages(kind, args, source, complete, evidence, reading, reread):
    """Bind the source twice before deriving levels or worksheet fields."""
    from ..drawing import graphics
    from .intent_verification import _confirm_unit_name
    if (kind != "chart" or args.get("type") != "line" or
            args.get("change",graphics.NO_CHANGE) != graphics.NO_CHANGE):
        raise GraphError("A sequence of rates needs a numeric line chart.")

    def coordinates(points):
        return [(i,*_numbers((x,y))) for i,(x,y) in enumerate(points)]

    def requested(data):
        facts, points = _stage_facts(source,data)
        work = data["stageWork"]
        return [*facts,("work",work),("scales",data["scales"])], points

    first, points = requested(reading)
    second, witness = requested(reread())
    if not same_facts(first,second) or not same_facts(coordinates(points),coordinates(witness)):
        raise GraphError("Independent readings of the line intervals disagree.")
    vertices = _stage_vertices(args["points"], points)
    work, scales = reading["stageWork"], reading["scales"]
    for axis in ("x","y"):
        _confirm_unit_name(kind,source,args.get(axis+"Label",""),work[axis+"Unit"],complete,evidence)

    def protected(graph):
        return [{k:v for k,v in graph.items() if k not in ("work","scales","points")},
                graph["points"][0], [x for x,_ in graph["points"]]]

    target = dict(protected(args)[0], points=vertices)
    if work["queries"]:
        target["work"] = {k:v for k,v in work.items() if k != "resultsOnly" or v}
    if scales:
        target["scales"] = scales
    result = graphics.normalize(target)
    projected = dict(work)
    projected.update(result.get("work",{}))
    projected["queries"] = result.get("work",{}).get("queries",[])
    projected["resultsOnly"] = result.get("work",{}).get("resultsOnly",False)
    facts, derived = _stage_facts(source,reading)
    if (not same_facts(coordinates(derived),coordinates(result["points"])) or
            not agree(protected(args),protected(target),first,second,
                      [*facts,("work",projected),("scales",result.get("scales",[]))])):
        raise GraphError("The rendered chart must preserve every confirmed measurement.")
    if evidence is not None:
        evidence.setdefault("confirmations",[]).append(
            dict(subject="constant rate intervals",facts=len(first),readings=2,revised=target!=args,
                 endpointCorrections=sum(a != b for a,b in zip(args["points"], vertices))))
    return args if target == args else target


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
            "observations": "Observations are required only for nonempty queries. "
                            "For those include every plotted reading in order. "
                            "For chart tasks alone leave both lists empty.",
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
                quote_source=source,clarification="Separate dedicated chart fields including percentage "
                "change from extra queries. Only for nonempty queries copy all "
                "observations including duplicates.")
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
