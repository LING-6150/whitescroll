"""Exact descriptive statistics and working for measured charts."""
from fractions import Fraction

from ..drawing.figures import array, fields, number, require
from ..lean import guards, runtime
from ..planner import verbatim
from .calculations import display


# A board has room for eight work lines under an ordinary graph. Inline
# drawings also reserve space for their original labels and plotted marks.
MAX_ROWS = 8
MAX_QUERIES = 6
MAX_COLUMNS = 56
QUERIES = runtime.SAMPLE_QUERIES + runtime.INTERVAL_QUERIES

_LABELS = {
    "ascending": ("Ascending", "升序"), "descending": ("Descending", "降序"),
    "mode": ("Mode", "众数"),
    "median": ("Median", "中位数"), "mean": ("Mean", "平均值"), "sum": ("Sum", "总和"),
    "range": ("Range", "极差"), "minimum": ("Min", "最小值"), "maximum": ("Max", "最大值"),
    "initialValue": ("Initial value", "初始值"), "finalValue": ("Final value", "最终值"),
    "netChange": ("Net change", "净变化量"), "averageRate": ("Average rate", "平均变化率"),
    "rates": ("Slope", "斜率"), "decreaseRates": ("Decrease rate", "下降速率"),
    "area": ("Signed area", "有向面积"), "distance": ("Distance", "路程"),
}


def stage_points(line):
    """An ordered chain of exact endpoints, including both ends of a hold."""
    from ..drawing.graphics import LIMIT

    def operand(value):
        require(type(value) in (int, float) and -LIMIT <= value <= LIMIT,
                "Use a finite numeric line operand within the chart bounds.")
        return Fraction(str(value))

    fields(line, "xStart yStart stages")
    x, y = operand(line["xStart"]), operand(line["yStart"])
    points = [(x, y)]
    for stage in array(line["stages"], 1, runtime.SAMPLE_LIMIT - 1):
        fields(stage, "duration rate excerpt")
        duration, rate = operand(stage["duration"]), operand(stage["rate"])
        require(duration > 0, "Each line interval needs a positive duration.")
        x, y = runtime.rate_endpoint(x, y, duration, rate)
        require(abs(x) <= LIMIT and abs(y) <= LIMIT, "Line endpoint exceeds the chart bounds.")
        points.append((x, y))
    return points


def measured_intervals(graph):
    """Recover exact widths and signed rates from a rendered numeric line."""
    points = graph["points"]
    if graph["type"] != "line" or not all(type(x) in (int,float) for x,_ in points):
        return []
    xy = [(Fraction(str(x)), Fraction(str(y))) for x,y in points]
    # General polylines may backtrack or include vertical edges. Only a
    # strictly increasing domain represents ordered positive durations.
    if any(x >= u for (x,_),(u,_) in zip(xy,xy[1:])):
        return []
    rows = []
    for (x,y),(u,v) in zip(xy,xy[1:]):
        _,_,width = runtime.span_values(x,u)
        rate,_,_ = runtime.interval(x,y,u,v)
        require(runtime.rate_endpoint(x,y,width,rate) == (u,v),
                "The interval must reconstruct its displayed endpoint.")
        rows.append(dict(width=str(width),signedRate=str(rate)))
    return rows


def validate(work, *, allow_empty=False):
    fields(work, "queries language xUnit yUnit","resultsOnly")
    require(type(work.get("resultsOnly",False)) is bool, "Choose whether to show working.")
    queries = array(work["queries"], 0 if allow_empty else 1, MAX_QUERIES)
    require(all(isinstance(k,str) for k in queries) and guards.selection(list(QUERIES),queries),
            "Choose each supported calculation at most once.")
    require(work["language"] in ("en","zh"), "Choose the worksheet language.")
    for key in ("xUnit","yUnit"):
        unit = verbatim(work[key],12,optional=True)
        require(unit.strip() == unit and unit.isprintable(), "Supply a short, printable unit.")
    require(not {"ascending","descending"} <= set(queries), "Choose one ordering for the observations.")
    return queries


def _suffix(unit):
    return " " + unit if unit else ""


def _term(q):
    return "(" + display(q) + ")" if q < 0 else display(q)


def _values(values):
    return ", ".join(map(display,values))


def mode_line(label, values, unit, zh, brief):
    hits = runtime.modes(values)
    if not hits:
        return label + ("：无重复值" if zh else " = no repeated value")
    shown = sorted(set(hits))
    frequency = hits.count(shown[0])
    detail = f"（各 {frequency} 次）" if zh else f" (frequency {frequency})"
    return f"{label} = {_values(shown)}{unit}" + ("" if brief else detail)


def _sample_lines(query, label, values, stats, unit, brief, zh):
    ordered,total,mean,median,span = stats
    n = len(values)
    if query in ("ascending","descending"):
        data = ordered if query == "ascending" else reversed(ordered)
        return [f"{label}  {_values(data)}" + unit]
    if query == "mode":
        return [mode_line(label, values, unit, zh, brief)]
    if query == "median":
        if n % 2:
            step = (f"排序后第{n//2+1}项" if zh else f"sorted[{n//2+1}]")
        else:
            step = f"({_term(ordered[n//2-1])} + {_term(ordered[n//2])}) / 2"
        value = median
    elif query == "range":
        step = display(ordered[-1]) + " − " + _term(ordered[0])
        value = span
    elif query in ("minimum","maximum"):
        return [f"{label} = " + display(ordered[0 if query=="minimum" else -1]) + unit]
    else:
        terms = " + ".join(_term(v) for v in values)
        if query == "mean":
            step, value = f"({terms}) / {n}", mean
            if len(label + step + display(value) + unit) + 6 > MAX_COLUMNS:
                step = f"{display(total)} / {n}"
        else:
            step, value = terms,total
    prefix = label if brief else f"{label} = {step}"
    return [f"{prefix} = {display(value)}" + unit]


def derived_unit(x, y, rate):
    # A matching linear denominator cancels against the abscissa or
    # acquires a second power. Do not convert between different scales.
    if not x:
        return y
    if not y:
        return "1/" + x if rate else x
    if rate and x == y:
        return ""
    if "/" not in x and y.count("/") == 1:
        top, bottom = y.split("/")
        if bottom == x:
            return y + "²" if rate else top
    factor = "(" + x + ")" if "/" in x else x
    return y + ("/" if rate else "·") + factor


def _uses_horizontal_unit(query):
    return (query in runtime.INTERVAL_QUERIES
            and (query not in runtime.SPAN_QUERIES or query == "averageRate"))


def checks_axis(work, axis):
    """Statistics may omit x units. Rates and areas need both original scales."""
    return axis == "y" or bool(work["xUnit"]) or any(map(_uses_horizontal_unit, work["queries"]))


def result_unit(work, query):
    """The physical unit of each reported row, independent of axis captions."""
    if not _uses_horizontal_unit(query):
        return work["yUnit"]
    return derived_unit(work["xUnit"], work["yUnit"], query in ("rates","decreaseRates","averageRate"))


def _span_line(query, label, segments, work):
    """Use the entire measured domain, including every flat interval."""
    x,y = segments[0][:2]
    u,v = segments[-1][2:4]
    first, last, change = runtime.span_values(y, v)
    unit = result_unit(work,query)
    if query in ("initialValue", "finalValue"):
        value = first if query == "initialValue" else last
        return f"{label} = {display(value)}" + _suffix(unit)
    step = f"{display(last)} − {_term(first)}"
    if query == "averageRate":
        value = runtime.interval(x,y,u,v)[0]
        step = f"({step}) / ({display(u)} − {_term(x)})"
    else:
        value = change
    prefix = label if work.get("resultsOnly") else f"{label} = {step}"
    return f"{prefix} = {display(value)}" + _suffix(unit)


def _interval_lines(query, label, segments, work):
    rate = query in ("rates","decreaseRates")
    unit = _suffix(result_unit(work,query))
    backwards = query == "decreaseRates"
    total = Fraction()
    rows = []
    for i,(x,y,u,v,(slope,area,distance)) in enumerate(segments,1):
        title = label if len(segments)==1 else f"{label} {i}"
        width = display(u) if x == 0 else f"({display(u)} − {_term(x)})"
        if rate:
            start,end = (v,y) if backwards else (y,v)
            value = -slope if backwards else slope
            step = f"({display(end)} − {_term(start)}) / {width}"
        else:
            absolute = query == "distance"
            value = distance if absolute else area
            a,b = (abs(y),abs(v)) if absolute else (y,v)
            if absolute and y*v < 0:
                width = display(runtime.ARITHMETIC["subtract"](u,x))
                step = f"{width} × ({display(a)}² + {display(b)}²) / (2 × ({display(a)} + {display(b)}))"
            else:
                step = f"({_term(a)} + {_term(b)}) × {width} / 2"
            total = runtime.ARITHMETIC["add"](total,value)
        prefix = title if work.get("resultsOnly") else f"{title} = {step}"
        rows.append(f"{prefix} = {display(value)}" + unit)
    if not rate and len(rows) > 1:
        rows.append(f"{label} = {display(total)}" + unit)
    return rows


def working(work, values, xs=None, *, connected=True):
    queries = validate(work)
    require(1 <= len(values) <= runtime.SAMPLE_LIMIT, "Reduce the number of observations.")
    if xs is None:
        require(not work["xUnit"], "A sample has no horizontal measurement unit.")
    elif not connected:
        # Coordinates establish an axis. Only a connected line defines
        # intervals between observations, even if the x values are sorted.
        require(guards.selection(list(runtime.SAMPLE_QUERIES), queries),
                "Supply a numeric line chart for interval working.")
    if "distance" in queries:
        require((work["xUnit"],work["yUnit"]) in runtime.DISTANCE_AXES,
                "Distance requires registered speed and matching time units.")
    stats, segments = None, []
    if any(k in runtime.SAMPLE_QUERIES for k in queries):
        stats = runtime.sample(values)
    if any(k in runtime.INTERVAL_QUERIES for k in queries):
        require(xs is not None and len(xs) == len(values) >= 2, "Supply a numeric line chart for interval working.")
        for x,y,u,v in zip(xs,values,xs[1:],values[1:]):
            segments.append((x,y,u,v,runtime.interval(x,y,u,v)))
    lines = []
    for query in queries:
        label = _LABELS[query][work["language"]=="zh"]
        if query in runtime.SAMPLE_QUERIES:
            lines.extend(_sample_lines(query,label,values,stats,_suffix(result_unit(work,query)),work.get("resultsOnly"), work["language"] == "zh"))
        elif query in runtime.SPAN_QUERIES:
            lines.append(_span_line(query,label,segments,work))
        else:
            lines.extend(_interval_lines(query,label,segments,work))
    require(len(lines) <= MAX_ROWS and all(len(line) <= MAX_COLUMNS for line in lines),
            "Reduce the number of intervals or the length of the displayed calculations.")
    return lines


def chart(graph):
    points = graph["points"]
    values = [Fraction(str(y)) for x,y in points]
    xs = None
    if graph["type"] in ("line", "scatter") and all(type(x) in (float,int) for x,y in points):
        xs = [Fraction(str(x)) for x,y in points]
    return working(graph["work"], values, xs, connected=graph["type"] == "line")
