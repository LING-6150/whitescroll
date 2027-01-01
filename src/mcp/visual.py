"""Typed inputs and results for drawings, calculations and measured figures."""
from ..drawing import constraints, constructions, data_plots, figures, graphics, layers, physics, plane_work, polygons
from ..drawing.locations import MAX_NOTES
from ..drawing.plots import MAX_LINE_POINTS
from ..engine import text_verification
from ..engine.operation_spec import BAR_UNIT, OUTPUT_UNIT
from ..engine.operations import MAX_MARKS
from ..lean import guards, runtime
from ..lessons.classroom import INKS
from ..planner import STRING, VISUAL_CARDS, obj
from ..subjects import calculations, library, logic, optics, reporting, science
from .core import operation_schema, optional, row, sequence, text

STROKE = optional(
    obj(type={"type": "string", "enum": ["icon", "circle", "box", "line", "arrow", "text"]},
        points={"type": "array", "minItems": 2, "maxItems": 2 * MAX_LINE_POINTS,
                "items": {"type": "number", "minimum": 0, "maximum": 900}}),
    name=STRING, color={"type": "string", "enum": list(INKS)}, text=text(48))
SKETCH_ID = {**text(8), "pattern": "^[a-z][a-z0-9]{0,7}$"}
SKETCH_LINK = obj(type={"const": "link"}, color=STROKE["properties"]["color"],
                  **{"from": SKETCH_ID, "to": SKETCH_ID})
BOUND = dict(type={"const":"line"}, color=STROKE["properties"]["color"],
             points={**STROKE["properties"]["points"], "minItems":4, "maxItems":4}, a=SKETCH_ID, b=SKETCH_ID)
SKETCH = {"type": "array", "minItems": 1, "maxItems": MAX_MARKS,
          "items": {"oneOf": [optional(STROKE, id=SKETCH_ID, owner=SKETCH_ID, mount=SKETCH_ID,
                                      cell={"type":"number", "exclusiveMinimum":0, "maximum":900}), SKETCH_LINK,
                              obj(**BOUND, constraint={"const":"hanging"}),
                              obj(**BOUND, constraint={"enum":list(constraints.RAY_EDGES)}, screen=SKETCH_ID),
                              obj(**BOUND, constraint={"const":"section"}, screen=SKETCH_ID,
                                  at={"type":"number","exclusiveMinimum":0,"maximum":1})]},
          "description": "Local IDs bind links (from, to) and labels (owner) on a 900 by 400 board."}
DOT_ROW = obj(type={"const":"dots"}, color=STROKE["properties"]["color"],
              points={**STROKE["properties"]["points"], "maxItems":2 * calculations.GRID_LIMIT,
                      "description":"Ordered x,y center pairs for one row of individually editable dots."},
              radius={"type":"number", "exclusiveMinimum":0, "maximum":200})
ARRAY_DRAWING = {**SKETCH, "items":{"oneOf":[*SKETCH["items"]["oneOf"], DOT_ROW]}}

LITERAL = dict(source={**text(256), "description": "Exact sentence without enclosing quotation marks."},
               delimiters={**text(2, 0), "pattern": "^(..)?$",
                           "description": "Opening and closing marks together, or an empty string."})
COPY_FIELDS = dict(word=text(24), beforeGap=text(256, 0), beforePrinted=text(256, 0))
COPY_ENDPOINT = {"type": "string", "enum": ["printed", "inserted"]}
COPY_PLAN = optional(obj(source=LITERAL["source"], word=COPY_FIELDS["word"],
                         beforeGap={**COPY_FIELDS["beforeGap"], "description": "Exact source prefix up to the insertion point."},
                         **{"from": COPY_ENDPOINT, "to": COPY_ENDPOINT}),
                     beforePrinted={**COPY_FIELDS["beforePrinted"],
                                    "description": "Only for a repeated word. Exact prefix excluding the printed word."})
COPY_PLAN["description"] = ("One copied word and one arrow only. Use distinct from and to roles. "
                            "Omit beforePrinted for a unique word.")
LOCATION = obj(line={"type":"integer", "minimum":1, "maximum":2}, exact=text(256),
               at={**text(4,0), "description":"First character ID cN for repeated text. Empty if unique."})
POSITION = obj(line={"type":"integer", "minimum":1, "maximum":2},
               first=text(4), last=text(4))
REFERENCE_NOTES = sequence(obj(term=LOCATION, referent=LOCATION), 0, MAX_NOTES)


def result_binding():
    return obj(step={"type":"string", "enum":list(calculations.REFERENCES)},
               name=text(32), unit=text(12, 0))


def calculation_schema():
    operand = {"oneOf": [{"type": "number", "minimum": -calculations.LIMIT, "maximum": calculations.LIMIT},
                         {"type": "string", "enum": list(calculations.REFERENCES[:-1])}]}
    step = obj(kind={"type": "string", "enum": list(calculations.SYMBOLS)}, left=operand, right=operand)
    args = optional(obj(steps=sequence(step, 1, calculations.MAX_STEPS)),
                    results={**sequence(result_binding(), 2, calculations.MAX_STEPS),
                             "description":"Ordered named outputs for working. Omit top-level unit."},
                    unit={**text(12, 0), "description": OUTPUT_UNIT},
                    format={"type": "string", "enum": list(calculations.FORMATS)})
    return obj(op={"type": "string", "enum": ["calculate"]}, title=text(110), args=args)


def sample_schema(*, reading=False):
    # The independent reader must decide whether working is requested.
    # An explicit worksheet defaults to showing it.
    work = obj(queries=sequence({"type": "string", "enum": list(runtime.SAMPLE_QUERIES)},
                                1, science.MAX_STATISTICS),
               xUnit={"type": "string", "enum": [""]}, yUnit=text(12, 0),
               language={"type": "string", "enum": ["en", "zh"]})
    work = optional(work, resultsOnly={"type": "boolean"})
    if reading:
        work["required"] = list(work["properties"])
    return obj(values=sequence({"type": "number", "minimum": -1000000, "maximum": 1000000},
                               1, runtime.SAMPLE_LIMIT), work=work)

def science_schema():
    def parameter(key):
        n = {"type": "number", "minimum": -1000000, "maximum": 1000000}
        if key in science.POSITIVE:
            n.update(exclusiveMinimum=0)
        if key in science.NONNEGATIVE:
            n.update(minimum=0)
        return n
    choices = {name: optional(obj(**{k: parameter(k) for k in keys}), report=report_schema(library.REPORTS[name]))
               for name, keys in science.SCIENCE_INPUTS.items()}
    choices["statistics"] = sample_schema()
    bound = {"type": "integer", "minimum": -runtime.UNIFORM_MAGNITUDE, "maximum": runtime.UNIFORM_MAGNITUDE}
    divisors = sequence({**bound, "minimum": 1}, 1, runtime.MAX_DIVISORS)
    choices["divisibility_probability"] = {"type": "object", "oneOf": [
        obj(lower=bound, upper=bound, **{key: divisors}) for key in ("allOf", "anyOf")
    ]}
    choices["parallel_dc"] = obj(volts=parameter("volts"),
                                 ohms=sequence(parameter("ohms"), 2, len(science.BRANCH_INDICES)))
    change = obj(index={"type": "integer", "minimum": 0, "maximum": 5}, ohms=parameter("ohms"))
    choices["series_dc"] = optional(obj(volts=parameter("volts"), ohms=sequence(parameter("ohms"),1,6)),
                                    change=change)
    return operation_schema(choices)


READING = optional(obj(answer=STRING, steps=sequence(STRING,1,8)), before=sequence(STRING,1,8))
EXACT_READINGS = sequence(optional(obj(symbol=STRING, unit=STRING, value=STRING, factor=STRING,
                                       radicand=STRING), rounded=STRING), 1, 3)
SCIENCE_RESULT = {"type":"object", "oneOf":[
    optional(READING, steps=sequence(STRING, 0, 8)),
    obj(op={"enum":[op for op in library.SCIENCE_OUTPUTS if op in library.OUTPUT_CHOICES]},
        answer=STRING, steps=sequence(STRING,1,8),
        readings=EXACT_READINGS)]}


def report_schema(spec=None):
    symbols = text(48) if spec is None else {"type":"string","enum":[s for s,_,_ in spec["outputs"]]}
    maximum = 3 if spec is None else len(spec["outputs"])
    lengths = reporting.LENGTHS if spec is None or spec.get("lengthInputs") else ()
    return obj(lengthUnit={"type":"string","enum":["",*lengths]},
               rounding=sequence(obj(symbol=symbols,places={"type":"integer","minimum":0,
                                 "maximum":reporting.MAX_PLACES}),0,maximum))


def library_schema(entries):
    bounds = {
        "signed": {}, "positive": {"exclusiveMinimum": 0}, "nonnegative": {"minimum": 0},
        "count": {"type": "integer", "minimum": 0}, "index": {"type": "integer", "minimum": 1},
        "probability": {"minimum": 0, "maximum": 1},
        "beta": {"exclusiveMinimum": -1, "exclusiveMaximum": 1},
    }
    choices = {}
    for name, entry in entries.items():
        args = {key: {"type": "number", "minimum": -1000000, "maximum": 1000000,
                      **bounds[domain], "description": symbol + (" (" + unit + ")" if unit else "")}
                for key, symbol, unit, domain in entry["inputs"]}
        description = entry["description"]
        if len(entry["outputs"]) > 1:
            description += ". Available results: " + ", ".join(row[0] for row in entry["outputs"])
        inputs = obj(**args)
        if name in library.REPORTS:
            inputs = optional(inputs, report=report_schema(entry))
        choices[name] = {**inputs, "description": description}
    return operation_schema(choices)


LIBRARY_RESULT = obj(op={"enum": list(library.LIBRARY)}, subject={"enum": list(library.SUBJECTS)},
                     backend={"enum": ["lean", "generated"]}, answer=STRING, steps=sequence(STRING, 1, 13),
                     readings=EXACT_READINGS)
PYTHON_RESULT = obj(op={"enum": list(library.NUMERICAL)}, subject={"enum": list(library.PYTHON_SUBJECTS)},
                    backend={"const": "python"}, guardBackend={"enum": ["lean", "generated"]},
                    approximate={"const": True}, answer=STRING, steps=sequence(STRING, 1, 13),
                    readings=sequence(optional(obj(symbol=STRING, unit=STRING, value=STRING,
                                                   estimate={"type": "number"}), piCoefficient=STRING), 1, 3))


def plot_schema():
    n = {"type": "number", "minimum": -1000000, "maximum": 1000000}
    boolean = {"type": "boolean"}
    chart = {**graphics.CHART, "required": ["type", "points"],
             "properties": {k: v for k, v in graphics.CHART["properties"].items() if k != "title"}}
    secant = optional(obj(coefficients=sequence(n,3,3), anchor=n, samples=sequence(n,1,4),
                          tangent=boolean), domain=sequence(n,2,2), names=sequence(text(4),2,2))
    wave = optional(obj(function={"enum": ["sin", "cos"]}, initial={"enum": [0,1]},
                        cycles={"type":"integer","minimum":1,"maximum":8}), chinese=boolean)
    square = obj(domain=sequence({"type":"integer","minimum":-99,"maximum":99},2,2))
    vector = obj(origin=sequence(n,2,2), length={**n,"exclusiveMinimum":0}, angle=n,
                 color={"type": "string", "enum": list(INKS)})
    return operation_schema(dict(chart=chart, secant=secant, wave=wave, square=square,
                                 rotary=optional(obj(), chinese=boolean), vectors=obj(arrows=sequence(vector,1,8))))


def cards_schema():
    cards = optional(obj(layout=VISUAL_CARDS["properties"]["layout"],
                         items=sequence(row(text(80), text(210)), 2, 6)),
                     **{k: VISUAL_CARDS["properties"][k] for k in ("art", "icons")})
    return operation_schema(dict(cards=cards))


SPAN_STYLE = {"type":"string", "enum":list(figures.SPAN_STYLES)}


def composition_schema():
    actor = {"type":"integer", "minimum":0, "maximum":figures.MAX_ACTORS-1}
    message = {"oneOf":[row({"enum":[0,1]}, text(22)), row(actor, actor, text(22))]}
    idx = {"type": "integer", "minimum": 0, "maximum": 31}
    pointer = sequence(sequence(idx, 2, 2), 0, 4)
    labels = obj(tokens=sequence(text(32), 1, 32), spans=sequence(row(idx, idx, text(18)), 1, 10))
    neighbors = sequence({"oneOf":[SKETCH_ID, {"enum":["^","$"]}]},2,2)
    part = {"oneOf": [obj(id=SKETCH_ID, text=text(32)),
                      optional(obj(id=SKETCH_ID, insert=text(24)), between=neighbors, copyFrom=SKETCH_ID)]}
    passage = obj(
        lines=sequence(obj(source=text(256), parts=sequence(part, 1, 32)), 1, 2),
        spans=sequence(optional(obj(start=SKETCH_ID, label=text(18)), end=SKETCH_ID,
                                exact=text(320), speaker=SKETCH_ID, style=SPAN_STYLE, showLabel={"type":"boolean"}), 0, 10),
        pointers=sequence(obj(**{"from": SKETCH_ID, "to": SKETCH_ID}), 0, 4))
    count = {"type":"integer", "minimum":0}
    claim = obj(rule={"enum": list(text_verification.QUANTIFIERS)},
                state={"enum": list(text_verification.STATES)},
                truth={"type":"boolean"})
    passage = optional(passage, notes=REFERENCE_NOTES, requirements=optional(obj(), spans={**count,"maximum":10},
                                                      pointers={**count,"maximum":4}, example={"type":"boolean"}),
                       example=obj(count={"type":"integer","minimum":1,"maximum":8}, subject=text(16),
                                   on=text(16), off=text(16), claims=sequence(claim,1,2)))
    passage["description"] = ("Use distinct IDs for up to 32 parts in total. Cover each source exactly "
                              "in order. Omit spaces between parts, which come from source. Supply missing "
                              "words in insert, separate from the original text. Brackets "
                              "use inclusive IDs on one line. Omit exact for source ranges. "
                              "A speaker points to the first quoted part. For insertions supply between "
                              "with both neighboring source IDs. Use copyFrom for a linked ellipsis. "
                              "Declare requested counts in requirements. Use notes for an explicit written "
                              "reference below the passage. Bind term and referent to exact occurrences. "
                              "A written reference alone requires no pointer or bracket. For plain marks without "
                              "a requested caption set showLabel to false and use the marked literal as label. "
                              "For a shared binary example include example with one claim per line in order. "
                              "Each rule quantifies objects in that claim's state. The tool computes the assignment.")
    legacy = [{**labels, "properties": {**labels["properties"], k:pointer},
               "required": [*labels["required"],k]} for k in ("pointers","links")]
    return operation_schema(dict(
        image=obj(),
        sequence=obj(actors=sequence(text(16), 2, figures.MAX_ACTORS),
                     messages=sequence(message, 1, figures.MAX_MESSAGES)),
        annotate={"oneOf":[passage, *legacy, obj(copy=COPY_PLAN)]},
        sketch=obj(commands=sequence(text(12+8*MAX_LINE_POINTS), 1, MAX_MARKS))))


ROUTES = obj(services=graphics.service_schema([*graphics.COLORS,"auto"]),
             layout={"type":"string","enum":list(graphics.LAYOUTS)})
LOGIC = obj(inputs=sequence(obj(name=text(32), value={"anyOf":[
                {"type":"integer","minimum":0,"maximum":1}, {"type":"null"}]}), 1, graphics.MAX_NODES),
            gates=sequence(obj(id=text(32), kind={"type":"string","enum":list(runtime.GATES)},
                               sources=sequence(text(32),1,graphics.MAX_NODES)),1,graphics.MAX_NODES),
            outputs=sequence(obj(name=text(32), source=text(32)),1,graphics.MAX_NODES),
            layout={"type":"string","enum":list(logic.LAYOUTS)})


def relationship_schema():
    """Describe the operation arguments once for MCP and native function calls."""
    node = text(32)
    def mapping(items, minimum):
        return {"type": "object", "propertyNames": node, "additionalProperties": items,
                "minProperties": minimum, "maxProperties": graphics.MAX_NODES}

    junctions = dict(split={**node, "description": "Only if named, a node with two distinct outgoing neighbors."},
                     merge={**node, "description": "Only if named, a node with two distinct incoming neighbors. A cycle alone has no merge."})
    link = {**sequence(node, 2, 3), "prefixItems": [node, node, text(24)],
            "description": "[source, target, optional condition]. A self-loop needs a condition."}
    checks = {"type": "string", "enum": [k for k in graphics.CHECKS if k != "blockage"]}
    network = optional(obj(labels=mapping(text(48), 1), links=sequence(link, 1, graphics.MAX_EDGES),
                           checks={**sequence(checks, 0, len(checks["enum"])), "uniqueItems": True,
                                   "description":"Use [] for plain edges. Never put a highlight query here. "
                                                 "Split requires two arrowheads from one node, merge the reverse."}),
                       stays=sequence(obj(node=node,event=text(24),evidence=text(256)),0,graphics.MAX_NODES),
                       layout={"type": "string", "enum": list(graphics.LAYOUTS)},
                       nodeMark=graphics.NODE_MARK, directed=graphics.DIRECTED,
                       legend={"type":"boolean","description":"Only for an explicit key to edge types. Every link must have a caption."}, **junctions)
    route = {**sequence(node, 2, graphics.MAX_NODES), "uniqueItems": True,
             "description": "Complete path. Use each ID at most once. Circuits, blocked or parallel paths require shared terminals. Open transport must connect real origins and destinations in one acyclic network."}
    routes = sequence(route, 1, graphics.MAX_EDGES)
    flow = optional(obj(labels=mapping(text(48), 2), routes=routes,
                        blocked={**sequence(node, 0, graphics.MAX_NODES), "uniqueItems": True}),
                    parallel={"type": "boolean"}, **junctions)
    circuit = optional(flow, loads={**sequence(node, 1, 10), "uniqueItems": True},
                       **graphics.CIRCUIT["properties"])
    def part(*roles, **attributes):
        return obj(id=node, label=text(48), role={"type":"string","enum":list(roles)}, **attributes)
    def segment(*terminals):
        return sequence({"oneOf":[part("wire","junction",*terminals),
                                  part("switch",open={"type":"boolean"}),
                                  optional(part("lamp","resistor"),ohms=graphics.RATING)]},
                        1, graphics.MAX_NODES)
    # JSON Schema has no suffixItems. The shared polarity guard checks the last position.
    feed = dict(segment(), prefixItems=[part("positive")])
    tail = dict(segment("negative"), contains=part("negative"), maxContains=1)
    factored = optional(obj(feed=feed, branches=sequence(segment(),1,graphics.MAX_NODES), tail=tail),
                        volts=graphics.RATING)
    factored["description"] = ("Declare each component once. Feed starts at positive, tail ends at negative. "
                               "Each branch is an ordered array with its own load. Use a junction or terminal "
                               "at both boundaries of parallel branches. At most 12 components in total.")
    return operation_schema(dict(network=network,flow=flow,circuit={"oneOf":[factored,circuit]},
                                 logic=LOGIC,routes=ROUTES))


OPERAND = {"type":"number","minimum":-1000000,"maximum":1000000}
CATEGORY_PLOT = obj(
    categories=sequence(text(16),2,figures.MAX_CATEGORIES),
    lines=sequence(obj(name=text(guards.SERIES_NAME_LIMIT),
                       values=sequence(OPERAND,2,figures.MAX_CATEGORIES)),1,figures.MAX_TRACES),
    yLabel=text(24,0))
# Up to 15 durations produce the same 16 endpoints as an explicit trace.
RATE_TRACE = obj(name=text(guards.SERIES_NAME_LIMIT), initial=OPERAND,
                 phases=sequence(obj(duration={**OPERAND,"exclusiveMinimum":0},rate=OPERAND),1,15))
CROSSINGS = {"anyOf":[{"type":"boolean"},{"type":"string","enum":["all"]},obj(level=OPERAND)]}
METRIC = {"type":"string","enum":list(runtime.UNITS)}
SCALE = obj(unit=METRIC, start=OPERAND, end=OPERAND, step=OPERAND)
TRAPEZOID_DISPLAY = dict(areas={"type":"boolean"}, rightAngle={"type":"boolean"})
DIMENSIONS = dict(
    gauge=dict(scales=sequence(SCALE,1,2), level=obj(value=OPERAND,unit=METRIC), vessel={"type":"boolean"}),
    trapezoid=dict(top=OPERAND, bottom=OPERAND, height=OPERAND, unit=text(6,0),
                   offset={"anyOf":[OPERAND,{"type":"string","enum":["center"]}]}),
    inset=dict(width=OPERAND, height=OPERAND, margin=OPERAND, unit=text(6,0)))
DIMENSION_READINGS = dict(DIMENSIONS, trapezoid=dict(
    longer={"type":"string","enum":["upper","lower","equal"]}, wide=OPERAND, narrow=OPERAND,
    height=OPERAND, offset=DIMENSIONS["trapezoid"]["offset"], unit=text(6,0)))
GUIDE = obj(axis={"type":"string","enum":["x","y"]}, value=OPERAND)
MIRROR_LINE = {"anyOf":[{"type":"string","enum":list(constructions.AXIS_LINES)}, GUIDE]}
PLANE_PATHS = sequence(sequence(text(8),2,9),0,8)
POLYGON = dict(boundary=sequence(text(4),3,polygons.LIMIT),
               rightAngles=sequence(text(4),0,polygons.LIMIT),
               sides=sequence(obj(start=text(4),end=text(4),label=text(16)),0,polygons.LIMIT))
LENGTH = {**OPERAND, "exclusiveMinimum":0}
MEASURED_POLYGONS = (
    dict(width=LENGTH, height=LENGTH, unit=text(6,0),
         cuts=sequence(obj(corner={"type":"string","enum":list(polygons.CORNERS)},
                           width=LENGTH,height=LENGTH),0,len(polygons.CORNERS))),
    dict(unit=text(6,0), steps=sequence(
        obj(direction={"type":"string","enum":list(polygons.DIRECTIONS)},
            length={"anyOf":[LENGTH,{"type":"null"}]}),4,polygons.MAX_RUNS)),
)
GUIDES = sequence(GUIDE,0,4)
AMOUNT = {"anyOf":[{**OPERAND,"minimum":0},{"type":"null"}]}
BARS = dict(initial={"anyOf":[OPERAND,{"type":"null"}],
                     "description":"Explicit origin for changes, null for independent values."},
            readings={**sequence(OPERAND,1,runtime.MAX_BARS),
                      "description":"Copy the original observations after the origin. Never subtract."},
            labels={**sequence(text(16),0,runtime.MAX_BARS),
                    "description":"Use [] for numbered or unnamed items. Never generate names from a "
                                  "shared noun and index. Otherwise copy exact individual names."},
            unit={**text(12,0),"description":BAR_UNIT},
            highlight={"type":"string","enum":list(runtime.BAR_CHOICES)})
LEVEL_BARS = {k:BARS[k] for k in ("unit","highlight")}
LEVEL_BARS.update(initial={**OPERAND,"description":"Stated level before any change. Display this stage first."},
              changes={**sequence(OPERAND,1,runtime.MAX_BARS-1),
                       "description":"Signed increments in order. Decreases are negative. Never supply computed totals."},
              labels={**sequence(text(16),0,runtime.MAX_BARS),
                      "description":"Exact stage names including the initial stage, or [] to number every stage."})
BAR_DISPLAY = dict(orientation={"type":"string","enum":list(data_plots.BAR_AXES),
                               "description":"Always specify the bar direction in a model reading. "
                                             "Use vertical unless horizontal bars or a vertical guide are requested."},
                   guide={"description":"Use null for no line. Default to dashed and an empty label. "
                                        "Copy any explicitly requested caption. The value and unit render automatically.",
                          "anyOf":[obj(value=OPERAND, label=text(16,0),
                                        pattern={"type":"string","enum":list(data_plots.LINE_PATTERNS)}),
                                   {"type":"null"}]})
PIE_ANGLES = dict(sequence(dict(type="integer", minimum=1, maximum=len(figures.PALETTE)),
                           0, len(figures.PALETTE)), uniqueItems=True)
PIE = dict(total=AMOUNT, unit=text(12,0), parts=sequence(obj(name=text(16),value=AMOUNT),2,len(figures.PALETTE)))
SCATTER = dict(samples=sequence(obj(name=text(16),x=OPERAND,y=OPERAND),1,8),
               xLabel=text(36,0), yLabel=text(36,0),
               guide={"anyOf":[obj(**GUIDE["properties"],select={"type":"string","enum":list(data_plots.SIDES)}),
                               {"type":"null"}]})
CUT_LABELS = dict(xName=text(8,0), yName=text(8,0), drawLine={"type":"boolean"})
INTERCEPTS = dict(a=OPERAND, b=OPERAND, c=OPERAND, **CUT_LABELS)
POINT_CUTS = dict(through=sequence(sequence(OPERAND,2,2),2,2), **CUT_LABELS)
BAR_OPERAND = {"anyOf":[OPERAND, obj(ref=text(16))],
               "description":"A source number or a reference to another bar by its exact name."}
BAR_ROW = {"anyOf":[obj(name=text(16), value=OPERAND),
                    obj(name=text(16), operation={"type":"string","enum":list(runtime.BAR_OPERATIONS)},
                        left=BAR_OPERAND, right=BAR_OPERAND)]}
COMPUTED_BARS = dict(rows=sequence(BAR_ROW, 1, runtime.MAX_BARS),
                     unit=text(12,0), orientation=BAR_DISPLAY["orientation"], highlight=BARS["highlight"])
DEVIATIONS = dict(COMPUTED_BARS, rows=sequence(obj(name=text(16),value=OPERAND),1,runtime.MAX_BARS),
                  deviations=obj(reference=OPERAND, order={"type":"string","enum":list(data_plots.DIFFERENCE_ORDER)}))
BOUND = {"anyOf":[OPERAND, text(5,4)]}
RANGES = dict(bars=sequence(obj(name=text(16),start=BOUND,end=BOUND),2,6),
              unit={**text(8,0),"description":"clock for H:MM values, otherwise a common numeric unit or empty."},
              overlap={"type":"boolean"})
OBLIQUE = {"type":"number", "minimum":1, "maximum":89}
LANGUAGE = {"type":"string", "enum":["en","zh"]}
SIDE = {"type":"string", "enum":list(physics.SIDES)}
INCLINE = obj(angle=OBLIQUE, rises=SIDE, motion={"type":"string", "enum":["up","down"]}, rough={"type":"boolean"},
              velocity={"type":"string", "enum":["dashed","solid","hidden"]}, language=LANGUAGE)
INDEX = {"type":"number", "exclusiveMinimum":0, "maximum":1000000}
RAY = dict(angle=OBLIQUE, incidentFrom={"type":"string", "enum":list(physics.QUADRANTS)},
           normal={"type":"boolean"}, angles={"type":"boolean"}, language=LANGUAGE)
MIRROR = obj(**RAY, mirror={"type":"string", "enum":list(physics.MIRRORS)})
REFRACTION = obj(**RAY, n1=INDEX, n2=INDEX, medium1=text(16,0), medium2=text(16,0), reflection={"type":"boolean"})
CAST_DIMENSIONS = obj(**{k:{**OPERAND, "minimum":0} for k in physics.HEIGHTS},
                      **{k:INDEX for k in physics.DISTANCES}, unit=text(6))
ROLE_NAME = {**text(optics.LABEL_LIMIT, 0), "description":"Exact user-supplied name or empty if unnamed."}
CAST = obj(source=ROLE_NAME, blocker=ROLE_NAME, receiver=ROLE_NAME,
           projection=obj(lightSide=SIDE, language=LANGUAGE,
               measurements={**sequence(CAST_DIMENSIONS, 0, 1),
                             "description":"Empty for a schematic. One complete set for a measured shadow."}))

COORDINATE = sequence(OPERAND, 2, 2)
LAYER = {"anyOf":[
    obj(kind={"type":"string","enum":["line"]}, a=OPERAND, b=OPERAND, c=OPERAND,
        marks=sequence({"type":"string", "enum":list(layers.MARKS)}, 0, len(layers.MARKS))),
    obj(kind={"type":"string","enum":["route"]}, start=COORDINATE, steps=sequence(COORDINATE, 1, layers.STEPS),
        labels={"type":"string", "enum":list(layers.LABELS)}),
    obj(kind={"type":"string","enum":["point"]}, name=text(8), at=COORDINATE)]}
LAYERS = dict(layers=sequence(LAYER, 1, layers.LIMIT), intersections={"type":"boolean"})

CURVE_FIELDS = dict(coefficients=sequence(OPERAND,3,3),
                    domain={"anyOf":[sequence(OPERAND,2,2), {"type":"string","enum":["auto"]}]},
                    features=sequence({"type":"string","enum":list(constructions.CURVE_FEATURES)},
                                      0,len(constructions.CURVE_FEATURES)))
CURVE = {"anyOf":[obj(**CURVE_FIELDS),
                  obj(**CURVE_FIELDS,lines=sequence(obj(slope=OPERAND,intercept=OPERAND),
                                                    1,constructions.LINE_LIMIT))]}
CURVE_WORK = obj(symbols=sequence(text(5,0),2,2), units=sequence(text(12,0),2,2),
                 solve=sequence({"type":"string","enum":list(plane_work.CURVE_TASKS)},0,plane_work.MAX_QUERIES))
POINT_WORK = obj(unit={"type":"string","enum":["",*plane_work.LENGTHS]}, measures=sequence(
    obj(kind={"type":"string","enum":list(plane_work.POINT_ARITY)}, refs=sequence(text(8),2,3)),
    0,plane_work.MAX_QUERIES))

LOWER = dict(lower=OPERAND,includeLower={"type":"boolean"})
UPPER = dict(upper=OPERAND,includeUpper={"type":"boolean"})
BOUNDED = obj(**LOWER,**UPPER)
INTERVALS = sequence({"anyOf":[BOUNDED,obj(**LOWER),obj(**UPPER)]},1,figures.INTERVAL_LIMIT)


def geometry_schema():
    n = OPERAND
    ratio = {"oneOf":[{"enum":list(constructions.POSITIONS)}, {"type":"number","minimum":0,"maximum":1}]}
    point, name, switch = sequence(n,2,2), text(8), {"type":"boolean"}
    units = sequence(text(guards.AXIS_LABEL_LIMIT),2,2)
    line = {"oneOf": [obj(name=text(guards.SERIES_NAME_LIMIT),points=sequence(point,2,16)),
                      RATE_TRACE,
                      obj(name=text(guards.SERIES_NAME_LIMIT),initial=n,speed={**n,"exclusiveMinimum":0},target=n),
                      obj(name=text(guards.SERIES_NAME_LIMIT),initial=n,rate=n,target=n)]}
    params = {"reflection":dict(line=MIRROR_LINE), "translation":dict(delta=point)}
    construct = {"oneOf": [obj(kind={"const":kind}, name=name, refs=sequence(name,size,size),
                              **params.get(kind, {}))
                           for kind,size in constructions.ARITY.items()]}
    points = {"type":"object", "propertyNames":name, "additionalProperties":point,
              "minProperties":1, "maxProperties":8}
    station = obj(position=ratio, items=sequence(text(16),1,3))
    movement = obj(direction={"enum":list(figures.DIRECTIONS)},distance={**n,"minimum":0})
    kinds = dict(
        incline=INCLINE, refraction={"anyOf":[MIRROR,REFRACTION]},
        bars={"oneOf":[optional(obj(**form), **BAR_DISPLAY, work=graphics.work_schema(sample=True),
                                 scales=graphics.SCALES) for form in (BARS, LEVEL_BARS)]},
        pie=optional(obj(**PIE), angles=PIE_ANGLES), scatter=obj(**SCATTER),
        polygon={"oneOf":[obj(**form) for form in (POLYGON, *MEASURED_POLYGONS)]},
        plane={"oneOf":[optional(obj(curve=CURVE), work=CURVE_WORK), obj(**LAYERS),
                        optional(obj(points=points), paths=PLANE_PATHS, work=POINT_WORK,
                                 origin=name, construct=sequence(construct,0,4), guides=GUIDES)]},
        attachments={"oneOf":[
            optional(obj(anchors=sequence(station,1,5)),pivot=obj(position=ratio,label=text(16))),
            obj(anchors=sequence(station,1,5), supports=sequence(
                obj(position=ratio,label={**text(16,0),"description":"Exact name or empty for unnamed."}),
                0,constructions.MAX_SUPPORTS))]},
        series={"oneOf":[CATEGORY_PLOT,
                         optional(obj(lines=sequence(line,1,figures.MAX_TRACES)),units=units,
                                  intersection=CROSSINGS,turnsOnly=switch)]},
        ranges=obj(**RANGES),
        piecewise=optional(obj(segments=sequence({"anyOf":[row(n,n,n,switch,switch),
                                                           row(n,n,n,n,switch,switch)]},1,5)),
                           units=units,domain=row(n,n,switch,switch)),
        interval={"oneOf":[BOUNDED,obj(intervals=INTERVALS)]},
        displacement={"oneOf":[optional(obj(start=n,moves=sequence(movement,1,5)),unit=text(6,0)),
                               optional(obj(start=n,changes=sequence(n,1,5)),unit=text(6,0))]},
        shares=obj(groups=sequence(row(text(12),n,n),1,4)),
        projection={"oneOf":[optional(obj(point={**point, "description":"Supplied off-line point."}, **line_fields),
                                     name={**name, "description":"Given point name. Copy exactly."},
                                     footName={**name, "description":"Separate name for the computed foot."})
                             for line_fields in (dict(axis={"enum":["x","y"]}, value=n),
                                                 dict(a={**n, "description":"Line a*x + b*y = c."}, b=n, c=n))]})
    kinds.update({k:obj(**v) for k,v in DIMENSIONS.items()})
    kinds["trapezoid"] = optional(kinds["trapezoid"], **TRAPEZOID_DISPLAY)
    kinds["inset"]["required"] = ["width","height","margin"]
    return operation_schema(kinds)


def shadow_schema():
    label = text(optics.LABEL_LIMIT)
    size = {"type": "number", "exclusiveMinimum": 0, "maximum": 1000000}
    geometry = obj(**{key: size for key in optics.DIMENSIONS})
    geometry["description"] = ("Omit for a schematic. Use one unit. Both distances are from the blocker's "
                               "center. For a screen, receiverRadius is its half-height.")
    args = optional(obj(source=label, blocker=label, receiver=label, umbra=label,
                        surface={"type": "string", "enum": list(optics.SURFACES)}),
                    receiverSize={"type":"string", "enum":list(optics.RECEIVER_SIZES),
                                  "description":"Schematic sphere radius compared to the blocker. "
                                                "Omit for a screen or measured geometry."},
                    penumbra={**label, "description": "Label only when adding two partial-shadow rays."},
                    geometry=geometry)
    point = obj(**CAST["properties"], surface={"type":"string", "enum":["screen"]}, umbra=label)
    return obj(op={"type": "string", "enum": ["shadow"]}, title=text(110), args={"oneOf":[args, point]})


_SERIES = dict(language={"type":"string","enum":["en","zh"]}, steps=sequence(STRING,3,8), explanation=STRING)
VISUAL_GRAPHIC = optional(graphics.OUTPUT, series={"oneOf":[
    obj(**_SERIES),
    obj(**_SERIES, change=obj(target=STRING, ohms={"type":"number","exclusiveMinimum":0}),
        proposed=graphics.OUTPUT, after=sequence(STRING,3,8))]})
VISUAL_PLAN = {"type": "object", "oneOf": [
    VISUAL_CARDS, obj(title=text(110), drawing=ARRAY_DRAWING), obj(graphic=VISUAL_GRAPHIC), obj(image={"type": "boolean", "const": True})]}
MEASURED = optional(obj(title=text(110), drawing=SKETCH), answer=STRING)
CHECKED = obj(title=text(110), drawing=SKETCH, answer=STRING,
              verification=obj(rule={"type":"string","enum":["axis_cut","bar_checks"]},
                               count={"type":"integer","minimum":1,"maximum":runtime.MAX_BARS},
                               backend={"type":"string","enum":["native","generated"]}))
