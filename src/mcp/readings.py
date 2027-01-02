"""Schemas and validation for independent readings of a source request."""
from ..drawing import constructions, data_plots, figures, graphics, layers, measurements, physics, plane_work, polygons, routes
from ..engine import occurrences, spatial, text_verification
from ..engine.confirmation import supplied_literals
from ..engine.operations import MAX_MARKS
from ..lean import guards, linear, runtime
from ..planner import VISUAL_CARDS, encode, obj
from ..subjects import calculations, circuits, logic, optics, reporting, science, theorems
from .core import Tool, sequence, text
from .visual import (
    CAST, CATEGORY_PLOT, CROSSINGS, DEVIATIONS, INCLINE, MIRROR, RATE_TRACE, REFRACTION,
    BARS, BAR_DISPLAY, COMPUTED_BARS, COPY_ENDPOINT, COPY_FIELDS, CURVE, CURVE_WORK, POINT_WORK, DIMENSION_READINGS, INTERVALS, LAYERS,
    GUIDE, GUIDES, INTERCEPTS, POINT_CUTS, LEVEL_BARS, LITERAL, LOCATION, LOGIC, MIRROR_LINE, OPERAND, PIE, PIE_ANGLES, TRAPEZOID_DISPLAY,
    MEASURED_POLYGONS, PLANE_PATHS, POLYGON, POSITION, RANGES, REFERENCE_NOTES, ROUTES, SCATTER, SPAN_STYLE, report_schema, sample_schema,
)

UNCLEAR = obj(status={"type": "string", "enum": ["unclear"]})
SOURCE_READING = obj(reading={"anyOf":[
    obj(directive={**text(256),"description":"Exact marking instruction, separate from the passage."},
        lines=sequence(obj(literal={**text(258),"description":"Complete passage, including any outer delimiters."},
                           wrapped={"type":"boolean", "description":"True only if the very first and last "
                                    "characters are a pair enclosing the entire passage. Internal speech "
                                    "or a quoted ending alone leaves this false."}),1,2)),
    obj(status={"type":"string", "enum":["graphic","network","suspension","invented","unclear"]})]})
COEFFICIENTS = sequence({"type":"integer", "minimum":-linear.LIMIT, "maximum":linear.LIMIT},
                        2, linear.MAX_VARIABLES+1)
COMPARISON = obj(left=COEFFICIENTS, relation={"type":"string", "enum":list(linear.RELATIONS)},
                 right=COEFFICIENTS)
LINEAR_STATEMENT = obj(domain={"type":"string", "enum":list(linear.DOMAINS)},
                       variables=sequence(text(1), 1, linear.MAX_VARIABLES),
                       assumptions=sequence(COMPARISON, 0, linear.MAX_ASSUMPTIONS),
                       conclusion=COMPARISON)
LINEAR_INPUT = obj(op={"type":"string", "enum":["linear_theorem"]}, title=text(110), args=LINEAR_STATEMENT)
REVIEW_AXIS = {"type":"string", "enum":["match", "mismatch", "unclear"]}
MARK_NUMBER = {"type":"integer", "minimum":1, "maximum":MAX_MARKS}
OPTIONAL_MARK = dict(MARK_NUMBER, minimum=0)
STATION_POSITION = {"type":"number", "minimum":0, "maximum":1}
SKETCH_OBJECT = dict(mark={**MARK_NUMBER,"description":"Representative shape number only."},
                     label={**OPTIONAL_MARK,"description":"Caption number or zero when absent."},
                     literal=text(48,0), evidence=text(600))
SKETCH_PARTS = {**sequence(MARK_NUMBER,0,MAX_MARKS),
                "description":"Additional shape IDs for this subject. Exclude the representative and text."}
SKETCH_SCENE = dict(
    objects=sequence({"anyOf":[obj(**SKETCH_OBJECT,parts=SKETCH_PARTS),obj(**SKETCH_OBJECT)]},1,MAX_MARKS),
    relations=sequence(obj(first=MARK_NUMBER, second=MARK_NUMBER, via=OPTIONAL_MARK,
                           kind={"type":"string","enum":list(spatial.RELATIONS)},
                           evidence=text(600)),0,MAX_MARKS),
    **dict.fromkeys(spatial.AXES,REVIEW_AXIS))
SKETCH_READING = obj(reading={"anyOf":[
    obj(**SKETCH_SCENE,notes=sequence(obj(mark=MARK_NUMBER,literal=text(48,0),evidence=text(600)),0,MAX_MARKS)),
    obj(**SKETCH_SCENE),
    obj(stations=sequence(obj(position=STATION_POSITION,items=sequence(text(16),1,3)),1,5),
        supports=sequence(obj(position=STATION_POSITION,label=text(16,0)),0,constructions.MAX_SUPPORTS)), UNCLEAR]})
OUTPUT_SYMBOLS = dict(sequence(text(48), 1, 16), description=(
    "Only results the user asks for, in the user's order. Copy their exact symbols. "
    "For a single target give one symbol even when the worksheet computes more."))
CALCULATION_REVIEW = dict(goal=REVIEW_AXIS, givens=REVIEW_AXIS, conditions=REVIEW_AXIS,
                          units=REVIEW_AXIS, evidence=text(600))
# Bound the review of a 250-character question and answer. If eight premises
# cannot cover every claim, the reader must return unclear.
QUIZ_PREMISE = obj(claim=text(250), condition=text(120),
                   need={"type":"string", "enum":["given","fixed"]},
                   support={"type":"string", "enum":["initial","maintained","missing"]},
                   quote=text(250,0))
STATEMENT_FORMS = {
    "theoremReview": obj(resultStatus={"type":"string", "enum":list(theorems.OUTLINES)},
                         language={"type":"string", "enum":list(theorems.LABELS)},
                         checks=obj(**dict.fromkeys(theorems.REVIEW_AXES, REVIEW_AXIS)), evidence=text(600)),
    "statement": obj(statement=LINEAR_STATEMENT, evidence=text(600)),
    "verdict": obj(**CALCULATION_REVIEW),
    "sectionVerdict": obj(premises=sequence(QUIZ_PREMISE, 1, 8), **CALCULATION_REVIEW),
    "outputs": obj(outputs=OUTPUT_SYMBOLS, **CALCULATION_REVIEW),
    "resultUnit": obj(resultUnit={**text(12,0), "description": "Exact requested output unit or counted noun "
                                 "from evidence. Use an empty string for an unlabeled result."}, **CALCULATION_REVIEW),
    "requestedFormat": obj(requestedFormat={"type":"string", "enum":[*calculations.FORMATS, "unavailable"]},
                           evidence=text(600)),
}
STATEMENT_READING = obj(reading={"anyOf":[*STATEMENT_FORMS.values(), UNCLEAR]})
CLAIM_ROW = obj(
    **LITERAL,
    requestedTruth={"type": "boolean", "description": "Requested truth of the whole sentence including negation."},
    quantifier={"type": "string", "enum": list(text_verification.QUANTIFIERS)},
    state={"type": "string", "enum": list(text_verification.STATES)})
CLAIM_READING = obj(reading={"anyOf": [
    obj(count={"type": "integer", "minimum": 1, "maximum": 8}, claims=sequence(CLAIM_ROW, 1, 2)),
    UNCLEAR,
]})
COPY_LINK_READING = obj(reading={"anyOf": [
    obj(evidence={**text(1024), "description": "Exact excerpt giving the requested link."},
        tail={**COPY_ENDPOINT, "description": "Start of the arrow."},
        head={**COPY_ENDPOINT, "description": "Occurrence that the arrow points to."}),
    UNCLEAR,
]})
COPY_READING = obj(reading={"anyOf": [
    obj(**LITERAL, **COPY_FIELDS,
        direction={"type": "string", "enum": list(text_verification.COPY_DIRECTIONS)},
        labels=sequence(obj(role=text(18), occurrence=COPY_ENDPOINT), 0, 10)),
    UNCLEAR,
]})


def _mark_readings(endpoint, **fields):
    # Both forms remain closed for strict clients, including legacy readings.
    marks = dict(spans=sequence(obj(role=text(18),range=endpoint),0,10),
                 quotations=sequence(obj(role=text(18),range=endpoint,speaker=endpoint),0,4),
                 links=sequence(obj(tail=endpoint,head=endpoint,
                                mode={"type":"string","enum":["directed","either"]}),0,4))
    return obj(**fields, **marks, notes=REFERENCE_NOTES), obj(**fields, **marks)


MARK_READING = obj(reading={"anyOf":[*_mark_readings(POSITION),
    *_mark_readings(LOCATION, sources=sequence(text(256),1,2)), UNCLEAR]})
TRIPLES = sequence(sequence(text(128,0),3,3),1,graphics.MAX_EDGES)
DECISION = {"type":"string","enum":["none","choice","retry"]}


def _node_readings(**fields):
    """Advertise both closed forms so strict clients can omit a node selection."""
    return obj(**fields, nodeMark=graphics.NODE_MARK), obj(**fields)


def _link_readings(**fields):
    """Read direction and endpoints together. Older clients can omit direction."""
    return (*_node_readings(**fields, directed=graphics.DIRECTED), *_node_readings(**fields))


NETWORK_READING = obj(reading={"anyOf":[*_link_readings(
    edges=sequence(obj(source=text(32),target=text(32),caption=text(24,0)),1,graphics.MAX_EDGES),
    decision=DECISION, legend={"type":"boolean"},
    requiredJunctions=sequence({"type":"string","enum":["split","merge"]},0,2)), UNCLEAR]})
DEVICE_REFS = [f"d{i+1}" for i in range(graphics.MAX_NODES)]
DEVICE_ID = {"type":"string","enum":DEVICE_REFS}
DEVICE_READING = obj(id=DEVICE_ID,
                     kind={"type":"string","enum":["lamp","resistor","open","closed"]})
RATING_READING = dict(volts={"anyOf":[graphics.RATING, {"type":"null"}]},
                      resistances=sequence(obj(id=DEVICE_ID, ohms=graphics.RATING),0,graphics.MAX_NODES))
CIRCUIT_READING = dict(feed=sequence(DEVICE_READING,0,graphics.MAX_NODES),
                       devicePaths=sequence(sequence(DEVICE_READING,1,graphics.MAX_NODES),1,graphics.MAX_NODES),
                       tail=sequence(DEVICE_READING,0,graphics.MAX_NODES), ordered={"type":"boolean"})
CONTACTS = obj(split=text(48,0),merge=text(48,0))
CONTACT_READING = dict(junctions=CONTACTS,contactRoles=CONTACTS)
# Each optional pair names the terminal and a separate common junction, in travel order.
FLOW_END = {"anyOf":[sequence(text(48), 0, 0), sequence(text(48), 2, 2)]}
FLOW_TOPOLOGY = obj(inlet={"type":"string","enum":["splitAtSource","splitAfterSource"]},
                    outlet={"type":"string","enum":["mergeAtSink","mergeBeforeSink"]})
FLOW_STOP = obj(side={"type":"string","enum":["inlet","outlet"]}, terminal=text(48), junction=text(48))
FLOW_LINK = obj(start=text(48), end=text(48), literal=text(48,0),
                kind={"type":"string","enum":["port","segment","stop","direct"]})
FLOW_SECTION = sequence(text(48), 1, graphics.MAX_NODES)
FLOW_SECTIONS = obj(
    fromSource=FLOW_SECTION,
    paths=sequence(sequence(text(48), 0, graphics.MAX_NODES), 2, graphics.MAX_EDGES),
    toSink=FLOW_SECTION,
    blocked=sequence(text(48,0), 0, graphics.MAX_NODES),
    placements=sequence(sequence(text(48,0), 3, 3), 0, graphics.MAX_EDGES))
RELATION_READING = obj(reading={"anyOf":[
    obj(networkOwners=obj(sources=sequence(text(64), 0, graphics.MAX_NODES),
                          sinks=sequence(text(64), 0, graphics.MAX_NODES))),
    obj(flowSections=FLOW_SECTIONS),
    obj(flowOwnership={"type":"string","enum":["individual","shared"]},
        kind={"type":"string","enum":["port","segment","stop"]}, evidence=text(600)),
    obj(flowDisplay={"type":"string","enum":["plainLink","showPart","unspecified"]},
        evidence=text(600,0)),
    # Earlier direct MCP clients may still validate a combined reading.
    obj(flowUsage={"type":"string","enum":["separateLinks","shared","devices"]}, evidence=text(600)),
    obj(flowLinks=sequence(FLOW_LINK, 1, graphics.MAX_NODES)),
    obj(flowTopology=FLOW_TOPOLOGY),
    obj(flowStops=sequence(FLOW_STOP, 1, 2)),
    obj(flowEnds=obj(inlet=FLOW_END, outlet=FLOW_END)),
    *_link_readings(links=TRIPLES), *_link_readings(events=TRIPLES), LOGIC, ROUTES,
    obj(edges=TRIPLES, decision=DECISION),
    obj(**CIRCUIT_READING, **CONTACT_READING, **RATING_READING),
    obj(**CIRCUIT_READING, **CONTACT_READING),
    obj(**CIRCUIT_READING, junctions=CONTACTS),
    obj(**CIRCUIT_READING),
    *_link_readings(pairs=sequence(sequence(text(128),2,2),1,graphics.MAX_EDGES)),
    obj(blocked=sequence(text(128,0),0,graphics.MAX_NODES),
        placements=sequence(sequence(text(128,0),3,3),0,graphics.MAX_EDGES),
        branches=sequence(sequence(text(128),0,graphics.MAX_NODES),1,graphics.MAX_EDGES)), UNCLEAR]})
RESPONSE_FIELDS = dict(
    language=text(48),
    edits=sequence(obj(field=text(4), replacement=text(2500)), 0, 40),
    loops=sequence(obj(id=text(4), support={"type":"string","enum":["explicit","absent"]},
                       evidence=text(256,0)), 0, graphics.MAX_NODES))
CALCULATION_FIELDS = dict(**RESPONSE_FIELDS,
                          calculation={"type":"string","enum":["required","qualitative","missing"]})
# One entry per visible lesson field, with at most eight direct comparisons
# per field. A reader that cannot cover all of them must return unclear.
QUANTITY_KIND = {"type":"string","enum":["scalar","measured","zero"]}
FIELD_COMPARISONS = obj(field=text(4), pairs=sequence(obj(left=QUANTITY_KIND, right=QUANTITY_KIND),0,8))
# Bound each relation table separately. Read the actual comparison, even
# when it is wrong. The page reviewer checks field identity and evidence.
SCALE_CLAIM = obj(field=text(4), quote=text(250),
                  sign={"type":"string","enum":["positive","negative","zero","unknown"]},
                  factor={"type":"string","enum":["aboveOne","belowOne","one","positive"]},
                  trend={"type":"string","enum":["rises","falls","same"]})
WEIGHT_CLAIM = obj(field=text(4), quote=text(250), coefficient=text(48), named=text(48),
                   role={"type":"string","enum":["coefficient","share","value","product","total","other"]})
RESPONSE_READING = obj(reading={"anyOf":[obj(**RESPONSE_FIELDS),
    obj(**CALCULATION_FIELDS),
    obj(**CALCULATION_FIELDS, comparisons=sequence(FIELD_COMPARISONS,1,40)),
    obj(**CALCULATION_FIELDS, comparisons=sequence(FIELD_COMPARISONS,1,40),
        scales=sequence(SCALE_CLAIM,0,16), weights=sequence(WEIGHT_CLAIM,0,16)),
    obj(clarification=text(160), evidence=text(600)), UNCLEAR]})
FOOT_VERTEX = obj(name=text(8), coordinates={"anyOf":[sequence(OPERAND,2,2), sequence(OPERAND,0,0)]})
FEET = sequence(obj(point=FOOT_VERTEX, first=FOOT_VERTEX, second=FOOT_VERTEX, footName=text(8)),1,4)
PLANE_READING = dict(guides=GUIDES, reflections=sequence(obj(original=text(8),image=text(8),line=MIRROR_LINE),0,8),
                     evidence=text(1024))
TRANSLATIONS = sequence(obj(original=text(8),image=text(8),start=sequence(OPERAND,2,2),
                            delta=sequence(OPERAND,2,2)),0,8)
CHART_READING = dict(chartType={"type":"string","enum":[*graphics.CHARTS,"unspecified"]},
                     points=sequence(obj(x={"anyOf":[graphics.NUMBER,text(32)]}, y=graphics.NUMBER),
                                     1,graphics.MAX_POINTS), evidence=text(1024))
PLOT_LABEL = dict(target=text(12), basis=text(512))
PLOT_MEASURE = obj(subject=text(96,0), values=sequence(graphics.NUMBER,1,graphics.MAX_POINTS),
                   reference={"anyOf":[graphics.NUMBER,{"type":"null"}]},
                   scale={"anyOf":[
                       obj(role={"type":"string","enum":["bare"]}),
                       obj(role={"type":"string","enum":["count"]}, **PLOT_LABEL),
                       obj(role={"type":"string","enum":["measure"]}, **PLOT_LABEL,
                           inputUnits=sequence(text(12),1,graphics.MAX_POINTS+1))]})
NAMED_INPUTS = dict(quantities=sequence(obj(field=text(80), value=OPERAND), 1, 32), evidence=text(1024))
SERIES_READING = dict(traces=sequence({"anyOf":[RATE_TRACE,
    obj(name=text(guards.SERIES_NAME_LIMIT),initial=OPERAND,rate=OPERAND,target=OPERAND),
    obj(name=text(guards.SERIES_NAME_LIMIT),samples=sequence(obj(x=OPERAND,y=OPERAND),2,16))]},1,3),
    intersection=CROSSINGS,evidence=text(1024))
CARD_ITEMS = VISUAL_CARDS["properties"]["items"]
# One origin and one endpoint per phase must fit the worksheet sample limit.
LINE_STAGES = obj(xStart=graphics.NUMBER, yStart=graphics.NUMBER,
                  stages=sequence(obj(duration={**graphics.NUMBER, "exclusiveMinimum": 0},
                                      rate=graphics.NUMBER, excerpt=text(256)),
                                  1, runtime.SAMPLE_LIMIT - 1))

OPERAND_READING = obj(reading={"anyOf":[
    obj(numericalReport=report_schema(), lengthWord=text(24,0), evidence=text(1024)),
    obj(lineStages=LINE_STAGES, stageWork=graphics.work_schema(reading=True, detailed=True),
        scales=graphics.SCALES, evidence=text(1024)),
    *(obj(chartWork=graphics.work_schema(reading=True,detailed="scales" in extra),
          chartView={"type":"string","enum":["sample","bar","line","scatter","unspecified"]},
          observations=sequence(graphics.NUMBER,0,graphics.MAX_POINTS), evidence=text(1024), **extra)
      for extra in ({},dict(rateUnit=text(28,0)),dict(scales=graphics.SCALES,
          rateUnit={**text(28,0),"description":
          "Quote a literal requested slope unit, otherwise use an empty string."}))),
    obj(itemCount={"anyOf":[{"type":"integer","minimum":CARD_ITEMS["minItems"],
                             "maximum":CARD_ITEMS["maxItems"]},{"type":"null"}]}, evidence=text(1024)),
    obj(exchanges=sequence(obj(sender=text(16),recipient=text(16),content=text(96)),
                           1,figures.MAX_MESSAGES), evidence=text(1024)),
    obj(categoryPlot=CATEGORY_PLOT, evidence=text(1024)),
    obj(sample=sample_schema(reading=True), evidence=text(1024)),
    obj(plotMeasure=PLOT_MEASURE, evidence=text(1024)),
    obj(branchQuestion={"type":"string","enum":[*circuits.BRANCH_READINGS,"explain","unsupported"]},
        peer=text(8,0), language={"type":"string","enum":["en","zh"]}, evidence=text(1024)),
    obj(studyAction={"enum":["change","read","explain","unsupported"], "type":"string"},
        editsRequested=sequence(obj(target=text(8), literal=text(48)), 0, 8), evidence=text(1024)),
    obj(switchState={"enum":["open","closed","read","explain"], "type":"string"}, evidence=text(1024)),
    obj(**NAMED_INPUTS), obj(outputs=OUTPUT_SYMBOLS, **NAMED_INPUTS),
    obj(**INTERCEPTS, evidence=text(1024)), obj(**POINT_CUTS, evidence=text(1024)),
    obj(**COMPUTED_BARS, evidence=text(1024)),
    obj(**DEVIATIONS, evidence=text(1024)),
    obj(point=sequence(OPERAND,2,2),axis=GUIDE["properties"]["axis"],value=OPERAND,
        name=text(8,0),footName=text(8,0),evidence=text(1024)),
    obj(point=sequence(OPERAND,2,2), a=OPERAND, b=OPERAND, c=OPERAND,
        name=text(8,0),footName=text(8,0),evidence=text(1024)),
    obj(**POLYGON,evidence=text(1024)),
    *(obj(**form,evidence=text(1024)) for form in MEASURED_POLYGONS),
    *(obj(**fields,evidence=text(1024)) for fields in DIMENSION_READINGS.values()),
    obj(**DIMENSION_READINGS["trapezoid"], **TRAPEZOID_DISPLAY, evidence=text(1024)),
    *(obj(**form,**display,evidence=text(1024)) for form in (BARS, LEVEL_BARS) for display in ({}, BAR_DISPLAY)),
    obj(**PIE,evidence=text(1024)),
    obj(**PIE,angles=PIE_ANGLES,evidence=text(1024)),
    obj(**SCATTER,evidence=text(1024)),
    obj(**CHART_READING, change=graphics.CHANGE, categorySpan=text(256,0)), obj(**CHART_READING),
    obj(**RANGES,evidence=text(1024)),
    obj(curve=CURVE,evidence=text(1024)), obj(**LAYERS, evidence=text(1024)),
    obj(curveWork=CURVE_WORK,evidence=text(1024)),
    obj(pointWork=POINT_WORK,lengthUnit=text(12,0),coordinates=sequence(obj(name=text(8),xy=sequence(OPERAND,2,2)),1,8),
        evidence=text(1024)),
    obj(incline=INCLINE,evidence=text(1024)),
    obj(refraction=REFRACTION,evidence=text(1024)), obj(mirror=MIRROR,evidence=text(1024)),
    obj(cast=CAST,evidence=text(1024)),
    obj(intervals=INTERVALS,evidence=text(1024)),
    obj(**SERIES_READING,turnsOnly={"type":"boolean"}), obj(**SERIES_READING),
    # Strict tool schemas require all properties. Keep guide-only clients valid.
    obj(**PLANE_READING, paths=PLANE_PATHS, translations=TRANSLATIONS),
    obj(**PLANE_READING, paths=PLANE_PATHS, translations=TRANSLATIONS, feet=FEET),
    obj(**PLANE_READING, paths=PLANE_PATHS), obj(**PLANE_READING),
    obj(name=text(16),initial=OPERAND, target=OPERAND, speed=OPERAND, evidence=text(1024)),
    obj(groups=sequence(obj(name=text(12),part=OPERAND,total=OPERAND),1,4), evidence=text(1024)),
    obj(segments=sequence({"anyOf":[
            obj(low=OPERAND,high=OPERAND,value=OPERAND,
                includeLow={"type":"boolean"},includeHigh={"type":"boolean"}),
            obj(low=OPERAND,high=OPERAND,slope=OPERAND,intercept=OPERAND,
                includeLow={"type":"boolean"},includeHigh={"type":"boolean"})]},1,5),
        evidence=text(1024)), UNCLEAR]})
SOURCES = sequence(text(256),1,2)
SPAN_ROW = sequence(text(320),4,4)
SPANS = sequence(SPAN_ROW,0,10)
LINK_ROWS = sequence(sequence(text(128),3,3),0,4)
ASSESSMENT = dict(id=MARK_NUMBER, meaning=text(96), shown=text(64), verdict=REVIEW_AXIS)
CATEGORY_ID = {"type":"integer","minimum":1,"maximum":10}
CATEGORY_ROW = {"anyOf":[obj(id=CATEGORY_ID,category=text(36)),
    *(obj(id=CATEGORY_ID, **{field:{"type":"string","enum":list(labels)}})
      for field, labels in guards.VOCABULARIES.items())]}
COMPONENT_READING = obj(reading={"anyOf":[obj(at=text(4)),
    obj(cardCuts=sequence(obj(row={"type":"integer","minimum":1,"maximum":CARD_ITEMS["maxItems"]},
                              label=text(80),detail=text(210)), 0, CARD_ITEMS["maxItems"])),
    obj(requestedMark=obj(include={"type":"boolean"}, evidence=text(256))),
    obj(shadowScene=obj(lightOrder=sequence(text(optics.LABEL_LIMIT), 3, 3),
                        surface={"type":"string", "enum":list(optics.SURFACES)},
                        receiverSize={"type":"string", "enum":list(optics.RECEIVER_SIZES)},
                        partial={"type":"boolean"})),
    obj(coordinateAxis=obj(axis=text(48), ticks=sequence(obj(label=text(32), value=graphics.NUMBER,
        gap=text(12,0), axisFirst={"type":"boolean"}), 1, graphics.MAX_CATEGORIES))),
    obj(heading=obj(verdict={"type":"string","enum":["supported","relation","style","quantity"]},
                    evidence=text(110,0))),
    obj(notes=REFERENCE_NOTES),
    obj(categorySpan=text(256),orderedLabels=sequence(text(32),2,graphics.MAX_CATEGORIES)),
    obj(nodeMark=graphics.NODE_MARK),
    obj(directed=graphics.DIRECTED),
    obj(assessments=sequence({"anyOf":[obj(**ASSESSMENT),obj(**ASSESSMENT,style=SPAN_STYLE),
        obj(id=MARK_NUMBER,style=SPAN_STYLE,showLabel={"type":"boolean","enum":[False]})]},1,MAX_MARKS)),
    obj(styles=sequence({"anyOf":[obj(id=MARK_NUMBER,style=SPAN_STYLE),
        obj(id=MARK_NUMBER,style=SPAN_STYLE,showLabel={"type":"boolean"})]},1,10)),
    obj(categories=sequence(CATEGORY_ROW,1,10)),
    obj(**CONTACT_READING),
    obj(captions=sequence(OPTIONAL_MARK,1,MAX_MARKS)),
    obj(captionRoles=sequence(obj(mark=MARK_NUMBER, owner=OPTIONAL_MARK, literal=text(48,0),
                                  evidence=text(600)),1,MAX_MARKS)),
    obj(explanation=obj(status={"type":"string", "enum":["supported","unrequested","missing"]},
                        evidence=text(600,0), cited=sequence(OPTIONAL_MARK,0,MAX_MARKS+1))),
    obj(selections=sequence({"type":"string","enum":[f"r{i}" for i in range(1,21)]},1,10)),
    obj(bounds=sequence(POSITION,1,2)),
    obj(label=text(128)), obj(speaker=text(256)), obj(support={"type":"string","enum":["explicit","absent"]}),
    obj(blocked=sequence(text(128),0,graphics.MAX_NODES)),
    obj(branches=sequence(sequence(text(128),0,graphics.MAX_NODES),1,graphics.MAX_EDGES)),
    obj(sources=SOURCES,delimiters=sequence(text(2,0),1,2)), obj(invented={"type":"boolean"}),
    obj(beforeGap=text(256,0)), obj(beforePrinted=text(256,0)), obj(exact=text(320)),
    obj(span=SPAN_ROW), obj(links=LINK_ROWS), obj(spans=SPANS,links=LINK_ROWS),
    obj(brackets=sequence(sequence(text(256),0,10),1,2)),
    obj(count={"type":"integer","minimum":1,"maximum":8}),
    obj(transitions=sequence(obj(evidence=text(256), before=text(32), after=text(32)),1,graphics.MAX_EDGES)),
    *(obj(**{key: CLAIM_ROW["properties"][key]}) for key in ("quantifier","state","requestedTruth")),
    obj(sources=SOURCES, spans=SPANS, copies=sequence(sequence(text(128),6,6),1,4)),
    obj(sources=SOURCES, spans=SPANS, links=LINK_ROWS, owners=sequence(sequence(text(128),3,3),0,4),
        gaps=sequence(sequence(text(128,0),5,5),0,32)), UNCLEAR]})


def _conforms(value, spec):
    """Check the closed, all-required subset used by the strict reading tools."""
    if "anyOf" in spec:
        return any(_conforms(value, choice) for choice in spec["anyOf"])
    kind = spec["type"]
    if kind == "null":
        return value is None
    if kind == "object":
        return (isinstance(value,dict) and value.keys() == spec["properties"].keys()
                and all(_conforms(value[k], child) for k,child in spec["properties"].items()))
    if kind == "array":
        return (isinstance(value,list) and spec["minItems"] <= len(value) <= spec["maxItems"]
                and all(_conforms(item,spec["items"]) for item in value))
    if kind == "string":
        return (isinstance(value,str) and spec.get("minLength",0) <= len(value) <= spec.get("maxLength",256)
                and (not value or value.replace("\t"," ").isprintable())
                and ("enum" not in spec or value in spec["enum"]))
    if kind == "boolean":
        return type(value) is bool and ("enum" not in spec or value in spec["enum"])
    return (kind in ("integer","number") and (type(value) is int or kind == "number" and type(value) is float)
            and value <= spec["maximum"]
            and (value > spec["exclusiveMinimum"] if "exclusiveMinimum" in spec else value >= spec["minimum"]))


class CommonBoundary(graphics.GraphError):
    """Otherwise valid branches include a common first or last stop."""

    def __init__(self, parts):
        super().__init__("Put common stops outside the individual branches.")
        self.parts = parts


class FlowEvidenceFormat(graphics.GraphError):
    """A complete flow decision needs its own correctly formatted citation."""

    def __init__(self, reading):
        super().__init__("Quote the relevant instruction. Only unspecified display has empty evidence.")
        self.reading = reading


class PlanePathsFormat(graphics.GraphError):
    """An isolated vertex cannot stand for a segment."""

    def __init__(self, reading, singles):
        super().__init__("Each Cartesian path must contain at least two names.")
        self.reading, self.singles = reading, singles


class ConnectorFormat(graphics.GraphError):
    """A well-typed connection has no excerpt for its reported part."""

    def __init__(self, row):
        super().__init__("A reported part needs a literal from the request.")
        self.row = row


class JunctionFormat(graphics.GraphError):
    """A terminal is also listed as its own separate junction."""

    def __init__(self, ends, repeated):
        super().__init__("A terminal and its separate junction need distinct labels.")
        self.ends = ends
        self.repeated = repeated


class QuestionFormat(graphics.GraphError):
    """A complete clarification question violates the no-quantity format."""


class ChartWorkFormat(graphics.GraphError):
    """Only a complete typed reading can ask to clarify its measurement roles."""

    def __init__(self, reading, field):
        super().__init__("Check the plotted observations and distinguish measured units from rate units.")
        self.reading = reading
        self.field = field


class EditListFormat(graphics.GraphError):
    """A typed edit list has inconsistent presence or unquoted values."""

    def __init__(self, reading):
        super().__init__("For a change, quote every replacement from the original excerpt.")
        self.reading = reading


class ExcerptFormat(graphics.GraphError):
    """A well-shaped reading supplied a multi-line source excerpt."""


def reading_tool(description, schema, *, contract=None, relations=None):
    """Apply the declared contract before checking the referenced objects and facts."""
    if schema is NETWORK_READING and relations is None:
        raise ValueError("Network readings require the registered relations validator.")
    if contract is None:
        contract = schema

    def validate(args):
        if not _conforms(args, contract):
            reading = args.get("reading")
            if schema is OPERAND_READING and isinstance(reading,dict) and isinstance(reading.get("paths"),list):
                paths = reading["paths"]
                singles = [p[0] for p in paths if isinstance(p,list) and len(p)==1]
                valid = dict(reading,paths=[p for p in paths if not isinstance(p,list) or len(p)!=1])
                if (singles and len(paths) <= PLANE_PATHS["maxItems"]
                        and all(isinstance(s,str) and s.strip() and len(s)<=8 for s in singles)
                        and _conforms(dict(args,reading=valid),contract)):
                    raise PlanePathsFormat(valid,singles)
            quote = reading.get("evidence") if isinstance(reading, dict) else None
            if isinstance(quote, str) and ("\n" in quote or "\r" in quote):
                # Diagnose only the format. Never publish a joined or trimmed excerpt.
                line = quote.replace("\n", " ").replace("\r", " ")
                if _conforms(dict(args, reading=dict(reading, evidence=line)), contract):
                    raise ExcerptFormat("Quote a single line of the source.")
            raise ValueError("Invalid reading. Check fields, types, bounds and references.")
        data = args["reading"]
        if data == {"status":"unclear"}:
            return args
        if "outputs" in data and (schema is OPERAND_READING or schema is STATEMENT_READING):
            if not all(s.strip() for s in data["outputs"]) or not guards.distinct(data["outputs"]):
                raise ValueError("Give each requested output symbol exactly once.")
        if "junctions" in data and (schema is COMPONENT_READING or schema is RELATION_READING):
            if any(v and not v.strip() for k in CONTACT_READING for v in data.get(k, {}).values()):
                raise ValueError("Use a literal contact name, role or an empty string.")
        if schema is SOURCE_READING:
            if "directive" in data and not data["directive"].strip():
                raise ValueError("Identify the instruction separately from its passages.")
            for line in data.get("lines", []):
                text_verification.source_literal(line)
        elif schema is SKETCH_READING:
            spatial.validate_reading(data)
        elif schema is MARK_READING:
            occurrences.Reading.parse(data)
        elif schema is RESPONSE_READING and "clarification" in data:
            question = data["clarification"]
            if not question.strip() or not data["evidence"].strip() or len(question.splitlines()) != 1:
                raise ValueError("Ask one short clarification question without numerical assertions.")
            if not supplied_literals("", [question]):
                raise QuestionFormat("Ask for the missing information without numbers.")
        elif schema is RESPONSE_READING:
            if not data["language"].strip():
                raise ValueError("Specify the requested response language.")
            for rows, key in ((data["edits"], "field"), (data["loops"], "id"),
                              (data.get("comparisons", []), "field")):
                ids = {row[key] for row in rows}
                if len(ids) != len(rows) or any(not k.strip() for k in ids):
                    raise ValueError("Use each review ID once.")
            if "scales" in data:
                fields = {row["field"] for row in data["comparisons"]}
                for row in [*data["scales"], *data["weights"]]:
                    if row["field"] not in fields or any(not s.strip() for s in row.values()):
                        raise ValueError("Bind each relation to a reviewed field with nonempty evidence.")
            if any(not edit["replacement"].strip() for edit in data["edits"]):
                raise ValueError("A language correction cannot be empty.")
            for row in data["loops"]:
                if (not row["evidence"].strip() if row["support"] == "explicit" else row["evidence"] != ""):
                    raise ValueError("Only confirmed self-loops require a verbatim excerpt.")
        elif schema is COMPONENT_READING:
            if "cardCuts" in data and data["cardCuts"]:
                rows = data["cardCuts"]
                if (not guards.distinct([str(row["row"]) for row in rows])
                        or any(not row[k].strip() for row in rows for k in ("label", "detail"))):
                    raise ValueError("Give each selected row once with a nonempty topic and detail.")
            if "captionRoles" in data:
                rows = data["captionRoles"]
                if (not guards.distinct([str(r["mark"]) for r in rows]) or
                        not guards.distinct([str(r["owner"]) for r in rows if r["owner"]]) or
                        any(not r["evidence"].strip() for r in rows)):
                    raise ValueError("Identify each caption once with a distinct subject or an independent note.")
            if "explanation" in data:
                row = data["explanation"]
                cited = list(map(str, row["cited"]))
                if ((row["status"] == "unrequested") != (row["evidence"] == "") or
                        (row["status"] == "supported") != bool(cited) or not guards.distinct(cited)):
                    raise ValueError("Cite visible text only for supported explanations and quote each request.")
            if "heading" in data:
                item = data["heading"]
                if (item["verdict"] == "supported" and item["evidence"] != "" or
                        item["verdict"] != "supported" and not item["evidence"].strip()):
                    raise ValueError("Quote only disputed heading text.")
            if "categories" in data or "styles" in data:
                ids = [str(row["id"]) for row in data.get("categories", data.get("styles"))]
                if not guards.permutation([str(i+1) for i in range(len(ids))], ids):
                    raise ValueError("Classify every occurrence from 1 through the subject count exactly once.")
                if "categories" in data:
                    rows = list(map(guards.category_key, data["categories"]))
                    if any(not label.strip() for _, label in rows) or not guards.classified(rows[0][0], rows):
                        raise ValueError("Use one vocabulary across all occurrences and valid labels in that vocabulary.")
            if "assessments" in data:
                rows = data["assessments"]
                if (not guards.distinct([str(r["id"]) for r in rows]) or
                        any(not r["meaning"].strip() or not r["shown"].strip()
                            for r in rows if r.get("showLabel",True))):
                    raise ValueError("Review each subject once with a meaning and the exact displayed name.")
            if "selections" in data and any(key not in (f"r{2*i+1}",f"r{2*i+2}")
                                             for i,key in enumerate(data["selections"])):
                raise ValueError("Select one offered range ID per dispute, in order.")
            for item in data.get("bounds", []):
                occurrences.interval(item)
            if "delimiters" in data and (len(data["sources"]) != len(data["delimiters"]) or
                                          any(len(d) not in (0,2) for d in data["delimiters"])):
                raise ValueError("Supply one delimiter pair per sentence.")
            if "invented" in data and not data["invented"]:
                raise ValueError("Supply the source or return unclear.")
        elif schema is NETWORK_READING:
            edges = [[e["source"],e["target"],e["caption"]] for e in data["edges"]]
            relations.call(dict(reading=dict(edges=edges,decision=data["decision"])))
            roles = data["requiredJunctions"]
            if "nodeMark" in data:
                graphics.check_mark(data, {v for row in edges for v in row[:2]})
            if not data.get("directed", True):
                constraints = [*roles]
                if data["decision"] != "none":
                    constraints.append("direction")
                graphics.check_simple_edges((row[:2] for row in edges), constraints)
            if not guards.distinct(roles) or any(not guards.junctions(guards.neighbors(edges,k)) for k in roles):
                raise ValueError("Each required junction needs distinct neighbors in the specified direction.")
            if data["legend"] and not all(e[2] for e in edges):
                raise ValueError("A key to edge types requires a caption on each edge.")
        elif schema is RELATION_READING:
            if "networkOwners" in data:
                owners = data["networkOwners"]
                names = owners["sources"] + owners["sinks"]
                if not names or not guards.distinct(names) or any(not name.strip() for name in names):
                    raise ValueError("List each distinct terminal owner once.")
                return args
            if "flowDisplay" in data:
                quote = data["evidence"]
                if ((quote and not quote.strip())
                        or not guards.display_evidence([data["flowDisplay"]], [quote])):
                    raise FlowEvidenceFormat(data)
                return args
            if "flowOwnership" in data or "flowUsage" in data:
                if not data["evidence"].strip():
                    raise FlowEvidenceFormat(data)
                return args
            if "flowLinks" in data:
                links = data["flowLinks"]
                scope = [encode([r["start"], r["end"]]).decode() for r in links]
                if not guards.distinct(scope):
                    raise ValueError("Review each directed connection only once.")
                direct, quoted, missing = [], [], []
                for pair, row in zip(scope, links, strict=True):
                    a, b = row["start"], row["end"]
                    if not a.strip() or not b.strip() or not guards.distinct([a, b]):
                        raise ValueError("Each connection needs two distinct endpoints.")
                    if row["kind"] == "direct":
                        direct.append(pair)
                    if row["literal"]:
                        if not row["literal"].strip():
                            raise ValueError("A part name cannot be blank.")
                        quoted.append(pair)
                    elif row["kind"] != "direct":
                        missing.append(row)
                if not guards.scoped_partition(scope, direct, quoted):
                    if len(missing) == 1 and guards.disjoint(direct, quoted):
                        raise ConnectorFormat(missing[0])
                    raise ValueError("Only a direct connection takes an empty part name.")
                return args
            if "flowSections" in data:
                parts = data["flowSections"]
                paths = []
                for path in parts["paths"]:
                    # Some readers include the common boundary on both sides
                    # of a cut. Remove one exact overlap at that cut only.
                    branch = path
                    if guards.same_boundary(parts["fromSource"][-1:], branch[:1]):
                        branch = branch[1:]
                    if guards.same_boundary(branch[-1:], parts["toSink"][:1]):
                        branch = branch[:-1]
                    if path and not branch:
                        raise ValueError("Use an explicit empty path for a bypass.")
                    paths.append(branch)
                if not guards.distinct([encode(p).decode() for p in paths]):
                    raise ValueError("Separate paths must be distinct.")
                for path in paths:
                    route = parts["fromSource"] + path + parts["toSink"]
                    if len(route) > graphics.MAX_NODES or not guards.distinct(route) or any(
                            not name.strip() for name in route):
                        raise ValueError("Each complete route needs distinct named stops within the limit.")
                parts = dict(parts, paths=paths)
                if not all(guards.branching([p[i] if p else "" for p in paths]) for i in (0, -1)):
                    raise CommonBoundary(parts)
                return dict(reading=dict(flowSections=parts))
            if "flowTopology" in data:
                # Both sides are required with disjoint, side-specific enums.
                return args
            if "flowEnds" in data or "flowStops" in data:
                if "flowStops" in data:
                    rows = data["flowStops"]
                    if not guards.distinct([r["side"] for r in rows]):
                        raise ValueError("Each shared side needs exactly one stop.")
                    ends = {r["side"]: [r["terminal"], r["junction"]] for r in rows}
                else:
                    ends = data["flowEnds"]
                if any(not label.strip() for pair in ends.values() for label in pair):
                    raise ValueError("Supply a name for each separate terminal and junction.")
                repeated = [side for side, pair in ends.items() if pair and not guards.distinct(pair)]
                if repeated:
                    raise JunctionFormat(ends, repeated)
            elif "services" in data:
                graphics.normalize(routes.graph(data))
            elif "gates" in data:
                logic.parse(data)
            elif "devicePaths" in data:
                paths = [data["feed"], *data["devicePaths"], data["tail"]]
                devices = [part for path in paths for part in path]
                if not guards.distinct([part["id"] for part in devices]):
                    raise ValueError("Use each device ID once. Place shared devices in feed or tail.")
                if data.get("resistances") and not guards.selection(
                        [part["id"] for part in devices if part["kind"] in guards.DEVICES],
                        [item["id"] for item in data["resistances"]]):
                    raise ValueError("Give a resistance at most once per lamp or resistor.")
            elif "edges" in data:
                for a,b,caption in data["edges"]:
                    if (not a.strip() or not b.strip() or a == b or len(caption)>24
                            or caption and not caption.strip()):
                        raise ValueError("Use distinct endpoints and a short caption or empty string.")
                if not guards.distinct([encode([a,b]).decode() for a,b,_ in data["edges"]]):
                    raise ValueError("A directed pair can occur only once.")
            elif "placements" in data:
                if any(row[2] not in ("before","after","unknown") for row in data["placements"]):
                    raise ValueError("Invalid placement side.")
            else:
                rows = data.get("events", data.get("links",data.get("pairs")))
                if "nodeMark" in data:
                    graphics.check_mark(data, {v for row in rows for v in (row[1:3] if "events" in data else row[:2])})
                if not data.get("directed", True):
                    constraints = ["events"] if "events" in data else []
                    graphics.check_simple_edges((row[:2] for row in rows), constraints)
                for values in rows:
                    if "pairs" in data and values[0] == values[1]:
                        raise ValueError("A self-loop requires an explicitly labeled event.")
                    if not all(s.strip() for s in (values if "events" in data else values[:2])):
                        raise ValueError("Missing relation endpoint or event.")
        elif not data["evidence"].strip():
            raise ValueError("Supply the original excerpt.")
        elif schema is STATEMENT_READING:
            for row in data.get("premises", []):
                if (not row["condition"].strip() or not row["claim"].strip()
                        or (row["quote"] != "" if row["support"] == "missing" else not row["quote"].strip())):
                    raise ValueError("Give the premise and claim. Only missing support uses an empty quote.")
            if "statement" in data:
                linear.Statement.parse(data["statement"])
            if label := data.get("resultUnit"):
                if (label != label.strip() or not label.isprintable() or any(c.isdecimal() for c in label)
                        or not guards.quoted(data["evidence"], label)):
                    raise ValueError("Copy a short result unit without numbers from its exact excerpt.")
        elif schema is OPERAND_READING and "branchQuestion" in data:
            if data["peer"] and data["branchQuestion"] != "compare":
                raise ValueError("Only comparisons can have another branch ID.")
        elif schema is OPERAND_READING and "studyAction" in data:
            edits = data["editsRequested"]
            if not guards.edit_list([data["studyAction"]], [row["target"] for row in edits]):
                raise EditListFormat(data)
            for edit in edits:
                literal = edit["literal"]
                if not edit["target"].strip() or literal != literal.strip():
                    raise ValueError("Supply an input ID and an exact replacement.")
                if not guards.quoted(data["evidence"], literal):
                    raise EditListFormat(data)
        elif schema is OPERAND_READING and "quantities" in data:
            fields = [row["field"] for row in data["quantities"]]
            if not all(name.strip() for name in fields) or not guards.distinct(fields):
                raise ValueError("Give each named input once.")
        elif schema is OPERAND_READING and "categoryPlot" in data:
            figures.categorical_rows(data["categoryPlot"])
        elif schema is OPERAND_READING and "exchanges" in data:
            for message in data["exchanges"]:
                if not guards.distinct([message["sender"],message["recipient"]]):
                    raise ValueError("Messages need distinct endpoints.")
        elif schema is OPERAND_READING and "sample" in data:
            science.sample_values(data["sample"])
        elif schema is OPERAND_READING and "plotMeasure" in data:
            from ..engine.plot_units import validate_measure
            validate_measure(data["plotMeasure"])
        elif schema is OPERAND_READING and "rows" in data:
            form = DEVIATIONS if "deviations" in data else COMPUTED_BARS
            data_plots.computed_values({k:data[k] for k in form})
        elif schema is OPERAND_READING and "xName" in data:
            constructions.axis_points({k:v for k,v in data.items() if k != "evidence"})
        elif schema is OPERAND_READING and "point" in data:
            figures.projection({k:v for k,v in data.items() if k != "evidence" and v != ""})
        elif "boundary" in data:
            polygons.claims(data["boundary"],data["rightAngles"],data["sides"])
        elif schema is OPERAND_READING and ("cuts" in data or "steps" in data):
            polygons.measured({k:v for k,v in data.items() if k != "evidence"})
        elif schema is OPERAND_READING and (kind := next((op for op,fields in DIMENSION_READINGS.items()
                                                        if fields.keys() <= data.keys()), None)):
            measurements.READERS[kind](measurements.dimensions(data))
        elif "readings" in data or "changes" in data:
            data_plots.bar_data({k:v for k,v in data.items() if k != "evidence"})
        elif "parts" in data:
            data_plots.partition({k:data[k] for k in (*PIE, "angles") if k in data})
        elif "samples" in data:
            data_plots.scatter_data({k:data[k] for k in SCATTER})
        elif "lineStages" in data:
            from ..subjects import samples
            samples.stage_points(data["lineStages"])
            samples.validate(data["stageWork"], allow_empty=True)
            if data["scales"]:
                graphics.axis_ticks(data["scales"], {"x": [], "y": []})
        elif "chartWork" in data:
            from ..subjects import samples as stats
            queries = stats.validate(data["chartWork"],allow_empty=True)
            if data.get("scales"):
                if data["chartView"] == "sample":
                    raise ValueError("A sample without a plot has no axes.")
                graphics.axis_ticks(data["scales"],{"x":[],"y":[]})
            if bool(queries) != bool(data["observations"]):
                raise ChartWorkFormat(data,"observations")
            unit = data.get("rateUnit")
            if unit:
                work = data["chartWork"]
                if not {"rates","decreaseRates","averageRate"}.intersection(queries):
                    raise ValueError("A requested rate unit requires a rate calculation.")
                derived = stats.derived_unit(work["xUnit"],work["yUnit"],True)
                if not guards.ordered_rows([derived],[unit]):
                    # A single word or denominator cannot bind a complete
                    # compound rate. Require the full ratio or an empty field.
                    if "/" not in unit and "/" in derived:
                        raise ChartWorkFormat(data,"rateUnit")
                    if guards.ordered_rows([work["yUnit"]],[unit]):
                        raise ChartWorkFormat(data,"yUnit")
                    if work["xUnit"] and work["xUnit"] not in runtime.WORKSHEET_SCALES:
                        raise ChartWorkFormat(data,"xUnit")
                    raise ValueError("The slope unit differs from the requested scale.")
        elif "chartType" in data:
            graph = dict(points=graphics.chart_points(data))
            if data["chartType"] != "unspecified":
                graph["type"] = data["chartType"]
            if "change" in data:
                graph["change"] = data["change"]
            graphics.normalize(graph)
        elif "bars" in data:
            figures.range_data({k:data[k] for k in RANGES})
        elif "traces" in data:
            rows = data["traces"]
            if not guards.distinct([r["name"] for r in rows]):
                raise ValueError("Use distinct series names.")
            figures.crossing_request(data["intersection"],len(rows),data.get("turnsOnly",False))
            for row in rows:
                figures.series_points(figures.measurements(row))
        elif "incline" in data:
            physics.incline(data["incline"])
        elif "refraction" in data:
            physics.refraction(data["refraction"])
        elif "mirror" in data:
            physics.refraction(data["mirror"])
        elif "cast" in data:
            physics.footprint(data["cast"]["projection"])
        elif "intervals" in data:
            figures.interval_rows(dict(intervals=data["intervals"]))
        elif "numericalReport" in data:
            report = data["numericalReport"]
            names = [r["symbol"] for r in report["rounding"]]
            if not (reporting.unit_binding(data["lengthWord"],report["lengthUnit"])
                    and guards.distinct(names) and all(s.strip() for s in names)):
                raise ValueError("Supply a supported length scale and one precision per symbol.")
        elif schema is OPERAND_READING and "layers" in data:
            layers.frame({k:data[k] for k in LAYERS})
        elif "curveWork" in data:
            plane_work.curve_fields(data["curveWork"])
        elif "pointWork" in data:
            names = [r["name"] for r in data["coordinates"]]
            if not guards.distinct(names) or not all(k.strip() for k in names):
                raise ValueError("Supply each given point exactly once.")
            plane_work.point_fields(data["pointWork"], names)
            if not plane_work.unit_binding(data["lengthUnit"],data["pointWork"]["unit"]):
                raise ValueError("The plotted length unit and its scale disagree.")
        elif "curve" in data:
            constructions.curve_data(data["curve"])
        elif "guides" in data:
            constructions.guide_lines(data["guides"])
            paths = data.get("paths", [])
            names = {name for path in paths for name in path if name.strip()}
            if len(names) > 8 or len(constructions.path_segments(paths, names)) > 12:
                raise ValueError("Use at most eight vertices and twelve segments.")
            for foot in data.get("feet", []):
                vertices = [foot[k] for k in ("point","first","second")]
                if not guards.distinct([foot["footName"], *(v["name"] for v in vertices)]):
                    raise ValueError("Supply distinct point names for each perpendicular.")
                if all(v["coordinates"] for v in vertices):
                    constructions.construct({v["name"]:tuple(map(figures.number, v["coordinates"]))
                                             for v in vertices},
                                            [dict(kind="foot", name=foot["footName"],
                                                  refs=[v["name"] for v in vertices])])
            for item in (*data["reflections"],*data.get("translations",[])):
                if "line" in item:
                    constructions.mirror_line(item["line"])
                if (not item["original"].strip() or not item["image"].strip()
                        or item["original"] == item["image"]):
                    raise ValueError("Use distinct named transformation endpoints.")
        elif "speed" in data:
            if data["speed"] <= 0 or data["initial"] == data["target"]:
                raise ValueError("Use a positive speed between distinct endpoints.")
        elif "groups" in data:
            figures.shares(dict(groups=[[r["name"],r["part"],r["total"]] for r in data["groups"]]))
        elif "segments" in data:
            figures.piecewise(dict(segments=figures.step_segments(data)))
        elif schema is not OPERAND_READING or not ("switchState" in data or "itemCount" in data):
            raise ValueError("Unrecognized reading.")
        return args
    return Tool(description, contract, contract, validate)
