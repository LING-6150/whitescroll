"""One versioned request language for local and hosted automatic whiteboard generation."""
import json

from ..lean.generated.geometry_rules import DOT_LIMIT, GRID_LIMIT, SKETCH_HEIGHT, SKETCH_RADIUS_MIN, UNITS
from ..lean.generated.guard_rules import AXIS_LABEL_LIMIT, SERIES_NAME_LIMIT
from ..subjects.numerical import LIBRARY as EXACT, NUMERICAL, WORKSHEETS as LIBRARY

REFERENCE_SCOPE = """Choose each link endpoint independently of the enclosing brackets.
When the request identifies an individual word by grammatical category, such as a noun,
pronoun, verb or head, use that word alone even without quotation marks. For a phrase
or the words naming a referent without a specified word, include the whole naming
phrase with its determiner and modifiers. Preserve explicitly quoted endpoints in full.
Exclude surrounding punctuation. Follow the requested arrow direction."""

# Both model calls get the same notation without seeing each other's choices.
IMAGE_NAMES = """For a translation or reflection of a figure, describe the image of every
vertex separately. Preserve all supplied names exactly. For an unnamed image point
append one mathematical prime (′, U+2032) to its original name. If already in use,
append another prime until the name is unique. Reuse the same names in paths.
Correspondence alone does not add a segment from a point to its image."""

BRANCH_OUTCOMES = """Preserve each intermediate action as a separate node on the corresponding
branch. A condition describes the exit, never a substitute for its next action.
When an explicit choice is between named destinations
and the destination itself is the entire outcome, use its exact node name as the
exit caption if captions are allowed. Preserve any separately supplied condition
or outcome instead.
Multiple available connections alone do not imply a choice or require captions."""

FLOW_NAMES = """Use a distinct, contiguous verbatim name from the request for each flow stop.
Choose the names once. Reuse the identical spelling for each reference to a stop.
When several identifiers share a device noun, use just the identifiers throughout the
group. Drop that shared noun from the adjacent identifier too. Keep it when it is part
of an individual name. For a device identified only by its position relative to a
neighbor, use its own distinct noun alone. Never join its neighbor's name to that noun.
Express position by route order and state by the blocked list. Keep state descriptions
out of stop names. Check that every name occurs in a single user message. Splitting or joining
at a terminal uses that terminal directly. Add a separate junction only when specified."""

# The grammar controls the envelope. Semantic bounds are enforced by the same
# dispatcher for providers with and without constrained decoding.
LINEAR_STATEMENT = """Use domain natural, integer, rational or real. variables is an ordered list of
1–3 distinct single lowercase Latin names. assumptions is a list of 0–4 comparisons. conclusion
is ONE comparison. Each comparison is {left,relation,right}. relation is <, <=, =, >= or >.
Each side is an integer coefficient array in variables order, then the constant LAST. Always
include zero coefficients and zero constants. For variables [x,y], [2,0,3] means 2*x+3 and
[0,0,5] is the constant 5. Keep terms on their original sides. Copy each hypothesis and the
exact strictness. Never move all terms to one side. Do not solve or simplify
the claim. No natural subtraction, nonlinear terms, mixed domains or existential claims."""

MARK_REQUEST = """Set nodeMark only for an explicit highlight. A request to make
common links easy to see is a layout preference. Leave nodeMark unset (or "none" when required) unless the
user also requests a specific supported mark. For undirected links, use
{"kind":"neighbors","node":ID} to circle all direct partners of one node, regardless of edge order.
On directed graphs use "sources" for all nodes with no incoming edges (including tasks without prerequisites)
or "sinks" for all nodes with no outgoing edges. To circle direct neighbors of a named node,
use {"kind":"outgoing","node":ID} for arrowheads reached from it, or
{"kind":"incoming","node":ID} for arrow tails pointing into it. If a directed route must pass
through one or more places, use {"kind":"via","stops":[startID,requiredID,...,endID]}.
Include every required stop in order. Leave intermediate connections for the renderer.
Use {"kind":"shortest","source":ID,"target":ID} only for a minimum-hop path without required stops.
Supply the question's node IDs only.
Do not solve the query, decorate names, add links or put the answer on edges. Otherwise use "none"."""

OUTPUT_UNIT = ("Copy the complete requested result label into unit, up to 12 characters. "
               "Preserve the denominator or counted category of a compound label, including "
               "its spacing. Do not shorten it to the numerator or include the answer.")

ARITHMETIC = """arithmetic working and final result. For charts use the requested
visual operation even when its values require arithmetic. For probabilities about a
sum of independent uniform integer draws use sum_draw. For probability from a
weighted population choose weighted_integer or weighted_draws. For a uniform
finite group inventory choose finite_draws even if each draw is independent and
the same event repeats. Never insert a derived population total. args: steps (1–8 ordered objects with
kind, left, right) and optional unit (short label only). kind is add, subtract, multiply, divide,
power (integer exponent −12 to 12), or percent (left is the percentage in percentage points, right is the original base
amount regardless of mention order). Never reverse these roles. Each operand is a supplied
number or the string r1 for the first result, r2 for the second, etc. Never supply precomputed answers.
Use the original operands and one step for each operation. The tool computes all intermediate values.
For a scalar result in a different unit, keep compatible givens in their original units.
Convert the resulting reference once, as the final multiply or divide step with the exact
combined scale factor. Do not preconvert a given to an unstated compound unit.
Use a single shared unit and OMIT results for ONE requested quantity, even when many
steps or separate components are needed to derive it. Intermediate values are shown
automatically. For several answers use format working, omit the shared unit, and provide results
in request order. Use only original operands for named calculations. A final
percentage uses a divide step followed by multiplying that reference by 100
with output unit %. For per mille use 1000 and ‰. Do not use a display scale
as data in another calculation. For explicit overlapping group sums, you may divide
their sum by the common number of groups containing each member only if every
member occurs equally often. Do not invent other factors.
Each step has ONLY kind, left and right. Put name and unit only in the separate
results array. Each result has step (r1, r2, etc.), name (at most 32 characters,
concise quantity or object in the requested language, no equation or answer),
unit (at most 12 characters, exact unit or counting noun, empty only
for a dimensionless value). A requested result may also feed a later
step. Copy short quantity names from the question when possible. Preserve the language
of the requested answer and every explicit count in a name. Keep results inside args
with steps. Put steps in dependency order. Give each requested numerical answer
its own step and list results in request order, even when those orders differ.
For multiple numerical answers, include any requested object identity in the
corresponding result name. Do not add other objects unless their quantities were
requested too. Exclude unrequested working from results. Every step must feed another step or be a
requested answer. For counts, put the object distinction in name and just the counting
noun in unit. Use earlier step references for subtotals instead of calculated literals.""" + " " + OUTPUT_UNIT

TEXT_FORMAT_GUIDE = """working (default) shows one numeric equation per operation and the final
answer with its unit. For multiple requested quantities, working shows a distinct
entry for each object's name, number and unit in the requested order.
This includes identifying which object a reported quantity belongs to. The equations
themselves contain only operands, operator and result. Step references are internal.
Working does not supply symbolic algebra or explanatory prose.
Use value for bare digits without a unit and quantity for the final number with a unit but no steps.
Asking for a unit alone does not exclude steps. Keep working unless the request restricts the output.
For a spelled-out result use words_en for English number words or words_zh for ordinary Chinese
numerals. Both show only the result in words and retain any unit unless explicitly excluded.
Choose the requested presentation. Never supply a result as a unit or label."""
DRAWING_FORMAT_GUIDE = f"""Choose diagram for an illustrated calculation process. Each row shows the
two numeric operands and operator in order, with an arrow to the computed result and the final unit.
It does not draw the physical scene, graphs, custom pictures, or prose explanations.
For an explicitly requested rectangular drawing, choose dots_en or dots_zh
to show one filled dot per item (at most {DOT_LIMIT} dots). Choose grid_en or grid_zh for empty
cells separated by lines. Both forms label the dimensions and show the multiplication equation
with the total, in English or Chinese. Supply one multiply step with left = rows, right = columns,
each a positive integer up to {GRID_LIMIT}."""
TEXT_ARITHMETIC = ARITHMETIC + "\nOptional args.format: " + TEXT_FORMAT_GUIDE


def format_guide(allowed, *, unavailable="null"):
    """Reuse the planner's format definitions for the same advertised choices."""
    from ..subjects.calculations import FORMATS, TEXT_FORMATS
    guide = " " + TEXT_FORMAT_GUIDE
    if allowed == TEXT_FORMATS:
        return guide + f" Text only. Return {unavailable} if a drawing is essential."
    if allowed == FORMATS:
        return guide + " " + DRAWING_FORMAT_GUIDE
    return ""


AXIS_UNITS = (f"Optional units [xUnit,yUnit] use at most {AXIS_LABEL_LIMIT} characters per axis. "
              "Use compact unit symbols without changing scale.")

SERIES_CROSSINGS = """Use {name,initial,phases:[{duration,rate}]} when rates and durations
are given from time zero, including a zero rate for a pause. For successive positions
use ordered samples including both ends of every stop. Never invent rates or durations.
For uniform motion to a destination keep the target even beyond a meeting.
Preserve the original units. Do not insert crossing points. Each vertex of one trace
is labeled automatically. Use intersection false for turns, stops or endpoints.
Set turnsOnly true only for an explicit request to mark just the changes of slope on
one trace. Otherwise omit it when optional or give false. For crossings of two traces
set intersection to true for a unique meeting or "all" for every isolated
meeting. Use {level:number} only when asked to mark where a single trace reaches a
specific level. Never use a level to mark a turn."""

MEASURED_OUTLINE = """For a measured rectilinear outline, use exactly one of these forms. Label all sides.
If the givens are an outer rectangle with rectangular corners removed, use
{width,height,unit,cuts:[{corner,width,height}]}. Outer dimensions describe the
uncut rectangle. Each cut gives its own horizontal width and vertical height,
corner topLeft, topRight, bottomRight or bottomLeft, once each. Use [] for no cuts.
Otherwise for a walk use {unit,steps:[{direction,length}]}, 4–12 successive
edges around the entire perimeter including the closing edge. Directions are
right, down, left, up on the page. Turn at every corner. Use null for an unknown
length, at most one per axis. Use only supplied positive numbers in a single unit
(copy its symbol or "" if absent). Never calculate a length yourself. No holes,
diagonals, crossings, touching or extra annotations."""


BAR_UNIT = """Inspect the amounts, including any reference value. Copy a shared measurement
unit, counted noun or classifier attached to an amount, even if it occurs only on the
reference line. When both a classifier and counted noun appear together, use only
the classifier as the suffix. Preserve original spelling and number. If all
counts are bare numbers, use "" unless the user explicitly requests a suffix. Never
infer a count unit solely from the subject of the chart. For a requested scale conversion
in an automatic plan, copy every original number unchanged, including the guide. Give
the requested output symbol in unit. The verifier checks the original scales."""

SECTION_ROLES = """Use these roles for the fields of the new section.
Title names the relationship in a neutral phrase. Avoid a prediction or a restriction
that applies only to one step. Every field must fit the scope of the title.
Notes summarize the new inference with its assumptions. The example illustrates
a teaching step using the same objects, reference point and rule. State what stays
fixed and what varies in the example itself. Keep the final quiz solution separate.
In recall, each spoken question and its label ask the same thing. Its fact gives the
answer and reason. The example sets up a situation without giving the answers away.
The final question and answer form a separate test. Name what stays unchanged
throughout each scenario in the question itself. A shared starting value does
not guarantee it stays fixed. State that only the named input changes if that
is the intended assumption. Do not rely on a previous card. Identify the fixed inputs, the
change and the conclusion in each question. Compare these roles with earlier cards
and quizzes. Renaming objects or reversing a question can repeat the same inference.
Name original objects explicitly when relying on their given properties. For new
objects, distinct identities do not guarantee different measured values. Fixed values
can be equal. Test ties before predicting a strict change in a gap, ratio or ranking.
Equal differences may all vanish. A common multiplier can leave values unchanged.
For a strict comparison, put the necessary nonzero or ordering premise directly in
the question or cover the equality case in the answer. Check every reason as well
as its conclusion. An assumption introduced in an answer cannot justify it."""

CHART_WORK = """For a chart AND statistics, always include work in the same chart or bars
arguments. Keep only the original readings on the axes. A separate mean, median, mode,
range, sum, minimum, maximum, ascending or descending result belongs in work.queries
in request order, even if equal to a plotted value. Set work.language to en or zh,
work.xUnit to "" for categories and work.yUnit to the exact common measurement unit.
Set work.resultsOnly true only if explicitly requested. For numeric lines use the
original axis units. For slopes between measured points use type line and
work.queries ["rates"], with xUnit and yUnit from the respective axes. Never
supply the ratio as yUnit. Other interval tasks allow decreaseRates, area, distance,
initialValue, finalValue, netChange and averageRate. Supply scales [{axis,lower,upper,step}]
only for explicit tick specifications. For a line defined by rates and durations supply
the start and each segment endpoint in order. Omit work when no calculation is requested."""

BAR_FORMS = """For direct vertical bar heights with a requested axis title or axis unit,
use render_plot with op chart, type bar and xLabel or yLabel for the named axis.
Put the requested vertical unit or classifier in yLabel even for counts.
The bars operation only puts units next to values and cannot label an axis.
Otherwise choose bars for a stated unit, orientation, guide or highlight. For bars,
always give orientation and guide. Use vertical unless the user asks for horizontal
bars or a vertical guide. With no guide use null. Use chart
for plain unitless totals. For percentage change or largest rise or fall between
observations, use chart with change and keep the unit on yLabel. For a requested
conversion in an automatic plan, keep the original numbers and give the requested
display unit in unit (bars) or yLabel (chart). Never preconvert the data in a plan.
A subject alone is no suffix. For independent bars include initial null.
A direct rendering call takes one display scale."""

CIRCUIT_ORDER = """Honor all specified positions and sequences from positive to negative.
Only where series order is left free within a branch or shared lead, list switches
before loads, then preserve mention order within each group. Keep each part on its
own branch or shared lead. A switch in series with a load implies no order by itself."""

MEDIUM_NAMES = """For medium1 and medium2 copy only the exact material words from
the request, preserving case, even at the start of a sentence. Exclude index values,
articles and delimiters. Use an empty string for each unnamed medium."""

GENERAL_BARS = """A unit conversion alone uses bars. Never supply a conversion factor as a bar operand.
args: rows in display order, unit (verbatim result unit or ""), orientation (default vertical),
highlight (none unless min or max is requested). Include every given and derived category.
Copy just the category name verbatim. Use {name,value} for a supplied height and
{name,operation,left,right} for one calculation. Each operand is a source number or
{"ref":"exact category name"}. Always reference a named base, even if its height is given
or its row comes later. Follow chains without cycles. Never precompute a height.
Use add for an increase, subtract for a decrease, with the base left and amount right.
Use divide for a ratio. For a unit fraction of another bar, divide that bar by the
denominator. Preserve an explicit decimal multiplier with multiply and an explicit
percentage with percent (base left, percentage right). For rate times quantity, use
multiply with rate left. Use bars for running levels."""

DEVIATION_BARS = """When every bar is a signed difference from ONE shared quantity use
deviations:{reference:number,order:"valueMinusReference"|"referenceMinusValue"},
rows:[{name,value}], unit, orientation, highlight. The rows are ONLY the categories
in requested display order. Keep the original observed value in each row, including
values equal to the reference. Do not add the reference as a category. Copy the result
unit verbatim or use "", default orientation vertical and highlight none.
The tool draws the zero baseline and labels each signed result."""

PLANE_LAYERS = """Use plane with layers for multiple straight lines on the same axes or a directed
coordinate route. Supply layers (1–4 objects) and intersections (true only to mark
all pairwise line crossings). Keep every requested object on this one plane.
Use a short topic title in the request language. Leave all equations and numbers to the renderer.
Line: {kind:"line",a,b,c,marks} for a*x+b*y=c. For y=m*x+k use a=-m,b=1,c=k.
marks lists only requested axis cuts, "xIntercept" and/or "yIntercept", or [].
Each line is labelled by its equation. Never fabricate a quadratic or compute cuts.
Route: {kind:"route",start:[x,y],steps:[[dx,dy],...],labels:"all"|"ends"|"none"}.
Give signed displacements in travel order, positive right/east and up/north. Use one
step per arrow (at most seven). Do not supply destinations as displacements.
Point: {kind:"point",name,at:[x,y]} for an explicitly named independent point.
Keep named constructions, disconnected segments and quadratic curves in their own forms."""

THEOREM_STATUS = """Choose the status by the mathematical task. Use conditional when the
request supplies a result as a premise and asks what it means, implies or leaves undecided.
This includes interpreting a reported claim without verifying the report. Keep the premise
explicit, reason from it and leave its truth and provenance unverified. For questions about
the result itself, use theorem for an established result or conjecture for an open claim
regardless of its historical name. Never use conditional to evade a request for a proof
or a status judgment."""

THEOREM_TEACHING = """When teaching a mathematical theorem, specify the objects, quantifiers and
essential hypotheses before the conclusion. Define unfamiliar symbols in words. Give a concrete
example and explain the mechanism behind the result at the learner's level. Distinguish an
illustration from a proof. In a proof sketch name the key intermediate result and say how it
leads to the conclusion. Explain a limit or what fails without a hypothesis. For an open
conjecture distinguish known partial results from the unresolved step. Never invent a proof,
attribution or citation. Acknowledge uncertainty about the statement or its status."""

OPERATIONS = {
    "theorem_explanation": """explain a theorem, a consequence of supplied premises or an open conjecture.
Call explain_theorem for an English or Chinese walkthrough, including advanced modern results.
""" + THEOREM_STATUS + """
Use a short mathematical name as title. Supply language (en or zh), status,
and five plain text fields of at most 210 characters each: hypotheses (setting and assumptions),
conclusion (precise statement), intuition (why plausible), example (illustrative case),
scope (limits or the exact open gap). Preserve constants, bounds, strict inequalities and
quantifier dependencies. Explain the example by checking a hypothesis or showing why its
omission matters. Logical consequences may contain numbers. Omit worked calculations.
Use readable Unicode notation. Also give exactly one array:
proofSketch for theorem, progress for conjecture, deduction for conditional.
For a deduction state the supplied result in hypotheses, then put only its consequences
in conclusion. Explain the inference, without claiming to prove the premise.
Provide 2 or 3 ordered objects, each with
idea (distinct self-contained board step up to 65 characters) and why (up to 240 characters
explaining the mathematical connection in chat). Do not use for numerical answers, formal proof,
or if unsure which result is meant. """ + THEOREM_TEACHING,
    "linear_theorem": """formalize or prove a universally quantified linear equality or inequality.
Call formalize_linear. Supply only domain, variables, assumptions and conclusion in args.
For a numerical solution of one equation use linear_equation instead. """ + LINEAR_STATEMENT,
    "divisibility_probability": """Probability of divisibility for a uniformly chosen integer.
Use this operation when the favorable count must be derived. Supply inclusive integer endpoints
lower, upper (within ±1000000, 1–4096 integers) and exactly one array of 1–8 positive integer
divisors up to 1000000, in source order including repeats. Use allOf for simultaneous
divisibility or a single divisor, anyOf for at least one (inclusive union). Never supply a
derived common multiple, remainder, count or ratio. Shows the event, matching integers
(abbreviated if long), both counts and the exact probability. Requires equal likelihood.
Exclusive alternatives, weighted draws and additional constraints are outside this operation.""",
    "sum_draw": """probability of a sum of independent uniform integer draws.
Use args {draws,comparison,target,language}. Give 2–4 inclusive intervals {first,last},
one per draw in source order. Repeat identical intervals. Bounds are nonnegative
integers up to 9999, with at most 1000 labels per draw and 4096 ordered tuples.
Use comparison equal, below, above, atMost or atLeast with the original integer
target. Language en or zh. Never compute winning cases or totals yourself.
Exclude dependent draws, unequal weights and conditional events.""",
    "integer_draw": """one uniform random draw from consecutive integer labels.
For a single or joint divisibility event with any/all use divisibility_probability instead.
Use op integer_draw with args {first,last,conditions,match,language}. Include both endpoints,
0 through 9999, up to 1000 labels. Give 1–4 conditions in source order. Each is exactly
{kind:"remainder",divisor,remainder} (zero remainder for multiples), {kind:"ending",digits}
(digits is a string preserving leading zeros), or {kind:"range",first,last} inclusive.
Use match "any" for inclusive OR or a single test, "all" for every condition, "exactlyOne"
for precisely one, "none" for zero. Use language en or zh. The tool lists matches,
overlaps and favorable labels and gives the exact reduced probability. Never derive counts.""",
    "weighted_integer": """one weighted draw from consecutive integer labels. Use
integer_draw fields first, last, conditions, match and language, plus weighting
{condition,matched,otherwise}. condition is ONE remainder, ending or range rule
assigning matched weight to each qualifying item and otherwise weight to every
other item. Express parity with divisor 2. A relative multiple compares that
weight to 1. Keep this rule separate from the event conditions. Never infer
weights from counts or supply totals. Use match all for joint divisibility.
Copy EACH original divisor separately. Never combine them into a new divisor.""",
    "weighted_draws": """draws from a list of outcomes or disjoint groups with
explicit relative weights. Use finite_draws fields sizes, replacement and events
plus weights in source order. Include one size (1–125) and one per-item weight
(0–1000, up to six decimal places) per group. Keep group counts intact. Never
expand a category into individual items. Standalone named outcomes have size 1.
Use order fixed, any for unordered compositions or oneOf for alternative IDs in
a SINGLE draw. For one draw with replacement unspecified set replacement false.
No normalization, group-total weights, hidden populations or conditional tasks.""",
    "finite_draws": """probabilities for uniform random draws from explicit disjoint groups.
Use op finite_draws with args {sizes,replacement,events}.
sizes lists 2–8 given group counts in original order. replacement is true only if each
drawn item is put back before the next draw. events lists 1–6 requested probabilities
in order. Each event has name (up to 64 characters, concise in the requested language,
no answer), sequence (1–4 group IDs, one per draw, using 1 for the first supplied group,
2 for the second, etc., repeating the ID for repeated draws), order ("fixed" for one
specified order, "any" for all arrangements), complement (true only for exclusion of
that entire pattern, otherwise false). Preserve each specific group even if a broader
description seems similar. Do not calculate totals, depleted counts or multiplicities.
Use only for exact sequences, compositions or their complements. No conditional
probability, open populations or additional required visualizations. Keep each event
within eight binary steps including the ordering factor and complement.""",
    "statistics": """Descriptive statistics or sorting of one sample without a plot.
Return args with exactly two keys: values and work. values is a list of 1–12 original
observations in source order, retaining duplicates. Do not sort or precompute them.
work is an object. Always include all four required keys inside work, even if the
surrounding request also has a language field:
- queries: list of 1–6 distinct requested results in order from ascending, descending,
  minimum, maximum, sum, mean, median, mode, range. Mode reports all tied most frequent repeated values or no repeats. Use at most one sorting direction.
- language: "en" or "zh". Match the question unless another language was requested.
- xUnit: always the empty string "".
- yUnit: verbatim shared unit or counted noun with the original spelling and plurality,
  or "" for unnamed observations.
Only optional work key: resultsOnly. Set true only when asked to omit steps. Requests
for labels alone keep the working. For a graph use chart or bars.""",
    "amount": "amount of substance. args: massG, molarMassGPerMol.",
    "molarity": "molar concentration. args: moles, volumeL.",
    "dilution": "final concentration with conserved solute. args: initialMolPerL, initialML, finalML.",
    "net_force": "net force along one axis. args: massKg, accelerationMps2.",
    "kinetic_energy": "translational kinetic energy. args: massKg, velocityMps.",
    "motion_1d": "constant acceleration. Available outputs are final velocity v (m/s) and displacement Δx (m), "
                 "individually or in requested order. args: initialMps, accelerationMps2, seconds.",
    "linear_equation": "solve a x + b = c for x. args: a (nonzero), b, c. Shows substitution in x = (c − b) / a and the solution.",
    "parallel_dc": """ideal DC source with 2–6 parallel branches, one positive resistor per branch.
args: volts (positive source voltage), ohms (resistances in source order, keeping repeated values).
Shows the shared voltage, all currents I₁, I₂, ... with their respective resistances by Ohm's law
and the total supply current I as their sum. Indices follow branch order or first mention.
No custom labels, power, equivalent resistance, switches, series segments, changes or drawing.""",
    "series_dc": """closed series circuit with a given voltage, never current, in volts.
Outputs only total resistance, current, ordered voltage drops and voltage sum. It cannot report power.
args: volts, ohms (ordered array of 1–6 resistances). Follow the stated physical path from
positive to negative. When no position is specified, preserve the order of first mention.
For one replacement include change:{index:zero-based resistor position,ohms:new resistance}.
Use the original values in ohms. The renderer can show both circuits and explain the current
change. Never guess which of several equal resistors is the target.""",
    "calculate": TEXT_ARITHMETIC + "\n" + DRAWING_FORMAT_GUIDE,
    "vectors": """measured arrows. args: arrows array of {origin:[x,y],length,angle,color}.
Use a 900 by 400 board, y increasing downwards. Angle is in degrees counterclockwise from right.
Copy lengths exactly. The tool calculates endpoints. Colors ink, blue, green, orange, red, purple.""",
    "shadow": """Side view of a point-light shadow on a screen or an extended-source shadow or eclipse.
For a point source, vertical opaque strip and parallel flat screen use args: source, blocker, receiver
(only explicitly assigned names or symbols verbatim, empty string for each unnamed role),
surface "screen", umbra (short shadow label), projection. projection has exactly lightSide
(left/right, default left), language (en/zh for generic labels) and measurements (array).
For an unmeasured schematic use an empty
measurements array. For a measured shadow give one object in the array with sourceHeight, blockerBottom,
blockerTop, screenHeight (heights above one baseline), sourceDistance, receiverDistance (horizontal
distances from blocker) and unit. Never fill missing measurements or discard a partial set.
The renderer computes both endpoint heights and hatches the shadow. Omit geometry, penumbra
and receiverSize for point lights.
For an extended source use three aligned
bodies in light order. args: source, blocker, receiver, umbra (short display labels up to 16 characters
each in the user's language), surface ("sphere" for a round receiver, "screen" for a flat one).
For an unmeasured sphere include receiverSize relative to the blocker. Use smaller or larger
for an established size order and unspecified for unknown or equal sizes. Omit receiverSize for
a screen or explicit dimensions. Add penumbra (label) only to show partial
shadow as well. The renderer computes tangents and shadow footprints. Use a schematic by default.
Only for explicit dimensions give geometry with all five positive values in one unit: sourceRadius,
blockerRadius, receiverRadius (screen half-height), sourceDistance and receiverDistance (both center
distances from blocker). Never invent measurements. Off-axis and annular configurations are unsupported.""",
    "routes": """ordered journeys along colored transit lines, itineraries or shared corridors.
Each successive stop must be reached from the previous stop. Use network for independent
pairings or memberships. Shared destinations alone do not establish travel order.
args: services and layout. services is an array of {name,color,stops}. One service per line.
name defaults to "". Use a nonempty name ONLY for an explicit proper name or line ID,
copied exactly. Color descriptions, vehicle types and generic nouns are never proper names.
color defaults to "auto". If asked for distinct colors, use "auto" on every unspecified
service. The renderer assigns distinct colors. Copy a specified hue as blue, green, orange,
red or purple. A key is produced from all nonempty names.
stops is the complete array of stop names in travel order. Copy names literally and repeat
the exact same name at a shared stop. Include every intermediate stop for every service.
Same or opposite directions on a shared segment get separate lanes and arrows automatically.
layout is horizontal by default, vertical for top to bottom or circular for loops.
At most five services with distinct colors, twelve unique stops and 24 legs in total.""",
    "logic": """combinational logic circuit with Boolean gates and computed signal levels.
args: inputs, gates, outputs and layout. inputs is an array of {name,value} for primary inputs.
Use integers 0 or 1 for stated bits and null for an unspecified input. gates is an array of
{id,kind,sources}. kind is not, and, or, xor, nand, nor or xnor. Give each gate a unique
internal string id. sources lists input names or gate IDs feeding that gate. NOT takes
one source, other gates at least two distinct sources. Reuse a gate ID for fan-out.
outputs is an array of {name,source} linking each output name to its driving signal ID.
Keep port names verbatim. Use OUT for an unnamed output. layout is horizontal for
left-to-right flow (default), vertical for top-to-bottom. At most 12 ports and gates
combined and 24 wires. Never supply computed levels or add a power source.""",
    "flow": """one connected, acyclic system of complete physical paths. Prefer network for multiple
origins or destinations. Only unrestricted paths may have separate terminals. Blockage
and parallel:true require the same inlet and outlet for every path.
args: routes (list of COMPLETE paths of short string IDs, each from a real source to a real sink),
labels (ID to displayed name), blocked (unavailable IDs NOW,
[] if all open), optional parallel (boolean). A closed component is an existing ID, never add a
node for a condition. Reuse IDs at junctions. Keep each supplied component ID exactly as written.
""" + FLOW_NAMES + """
Keep generated keys separate from these names. Include all routes in physical order. Keep every shared segment
on EVERY path that uses it.
A source feeding a separate split, or a merge feeding a sink, needs a connecting edge.
If a terminal itself splits or joins, use that ID directly. Keep a separate junction
only when the request identifies a distinct shared stop or a common lead. Route
count, branch direction and a common origin or destination do not add stops.
For paths between the same devices use flow even if they use different ports. Keep a
single ID for each device unless individual ports are explicitly named or requested.
Use an edge for an unnamed port or passive conduit between two stops. Do not make up
a label for it. Retain every independently named, controlled or measured component.
Give a separate ID to each specified device, including
any valve. Never add matching devices on other branches for symmetry. Prefer the user's short
device names as IDs, and descriptive IDs for unnamed devices. Include ONLY the valves explicitly
specified. An open route needs no added valve or status node.""",
    "circuit": """one ideal DC source with parallel or series branches. Same fields as flow. Give the
supply two DIFFERENT terminal IDs. Every complete route starts at the positive terminal and ends at
the negative terminal. Never repeat an ID on one route. Reuse the same split and merge IDs across
parallel routes. Series means parallel:false with ONE route through ALL loads in physical order.
Parallel means parallel:true with one complete route per branch. Use a separate ID per load or switch.
List every declared junction in the routes. If branches run directly between terminals, use the
terminals as endpoints and omit separate junctions. Never create a spare label for the supply.
Preserve stated junction names. Use neutral J1, J2 in traversal order for unnamed junctions.
Give terminals plain names without polarity signs. The renderer adds the signs.
Set components to an ID-to-type object for every part (positive, negative, lamp, resistor, switch,
junction, wire). Only a terminal or junction can split or merge. Supply blocked with only OPEN switch IDs,
[] when closed. List every lamp and resistor in loads. Optional volts and ohms (load ID to positive
resistance). Use stable names for components, without changing readings in their names.
Lamp states come from the complete conducting paths. Omit state suffixes from names.
""" + CIRCUIT_ORDER + """
For a measured series of unnamed resistors use series_dc, including requests to draw a diagram
or compare a replacement. This circuit operation depicts a single state. Do not guess ratings.""",
    "network": """connections between named entities. args: labels (ID to name), links (list of [fromID,toID]
or [fromID,toID,short condition]), checks (default []), optional layout horizontal/vertical/circular.
Use directed:false for simple connections without arrows. Include each unordered pair once,
checks:[], no stays, split or merge. Only the neighbors query applies. For arrows use directed:true (default).
Use checks:[] for plain directed links and for a highlight alone. A query belongs in nodeMark only.
Use network for physical transport with multiple source or sink devices. Count each
device once across its ports. Give one link per immediate directed connection, including shared segments once.
Keep junctions in physical order. A merge may precede a split.
""" + MARK_REQUEST + """
For many-to-many associations give each distinct entity one ID and each pair one link.
Shared endpoints keep their original IDs. Independent pairs have no travel order.
In a decision workflow connect every state. Put outcomes on links and do not repeat them as spare nodes.
For a new decision after a return, the decision and the preceding step are distinct nodes.
Show the path back and the connection to the next decision. Repeating a process is not staying
in one state. Only for an explicitly unchanged state, declare stays:[{node,event,evidence}] and add
[node,node,event]. Copy the SAME event string verbatim into both places. Copy evidence verbatim
from the request describing that unchanged state. Do not add an incoming edge for its starting condition.
For a repeated command, use the state already active immediately before this occurrence as its source.
An explicit stay uses the check "return". Never put an event name or "self-loop" in checks.
A return to a different earlier state uses the original directed edges, with no extra self-loop.
Only include requested states and events. A starting state is a condition, not an event entering
that state. For each stated event draw one link from the state just before it to the state just
after it. Do not complete an implied cycle. Each directed pair is unique. A repeated traversal
uses the existing edge even if the action happens again after a return. Never add a second
caption for that pair. Give EVERY decision exit a different nonempty outcome label (1–24
characters). A requested branch action can itself be the outcome. Preserve the original language.
""" + BRANCH_OUTCOMES + """
Omit absent link labels entirely. A route may have both plain links and labeled links.
Mark a distinguished edge with its own short caption. A single caption does not require a legend.
Omit split and merge IDs unless a named junction is requested. A merge needs distinct predecessors.
Only mutually exclusive outcomes require choice. Connectivity alone, including a cycle with
an exit, never implies a condition or retry. Use return for an ordinary cycle.
Use only relevant checks: split, merge, parallel (one common start AND one common end), return
(cycle, including a self-loop), choice (two or more differently labelled exits FROM ONE STATE), retry (one labeled branch can
return to the decision and the other cannot). Two opposite transitions alone use only return.
Use ordered ONLY for a single continuous walk with every link labeled by consecutive leg number.
Use network for a numbered walk. Reuse the same node ID on every visit and give opposite
directions separate links so the renderer can separate their paths and label each leg.
Keep checks empty for arbitrary associations. Preserve exact direction. For a single kind of
association shared by all pairs, use two IDs per edge unless the user requests edge captions.
Keep labels for distinct relations, conditions, events and numbered legs.""",
    "pie": """pie chart with one labeled sector per category, amounts and percentages.
args: total (number if stated, null if omitted), parts (2–5 objects {name,value} in source order),
unit (verbatim unit attached to the amounts, including an explicit count unit).
Read each data clause by grammatical role before copying any text. Separate the
category phrase, the grammatical link to the count, the amount and the count unit.
Keep these roles internal. Only the category phrase becomes name.
- An explicit label takes precedence. Copy the entire label including any particles.
- In prose use the complete noun phrase or action phrase in the original list.
  For an action keep its verb even when repeated across categories, its object and
  all qualifiers. Keep internal grammar. Stop before a trailing nominalizer that
  turns the action into a group of people, and exclude the link to the count.
  Check the boundaries across parallel clauses. A later abbreviation can select
  a part but cannot replace its original name. Never translate or shorten labels.
- Identify the original unit of each amount before choosing a shared unit.
  Preserve an explicit count suffix. When both classifier and noun follow an
  amount use the classifier. For bare amounts use "" even if the topic names
  what was counted. Never extract a suffix from the name of a quantity.
  Incompatible units cannot form a partition. Never discard or convert units
  to make them agree. Ask for amounts in one unit or return unclear in review.
Preserve amounts in that unit. For the one remaining category give
value null and the stated total. Never guess or calculate the remainder.
For requested central angles give angles, the one-based positions of just those
parts in source order. Otherwise use angles []. Do not compute angles. Use pie even if
calculations are needed. Do not substitute bars, shares or a text calculation.""",
    "scatter": """labeled scatter plot with optional reference line and circled subset.
args: samples (1–8 {name,x,y} in source order with exact names and numbers), xLabel, yLabel
(copy stated axis names verbatim, empty string if absent), guide (null or {axis,value,select}).
Use axis y for a horizontal line, x for vertical. select is lt, le, eq, ge, gt or none,
comparing the fixed coordinate with the threshold. Use none for a line without a selection.
Do not list matching points yourself. Repeated x or y values are allowed.""",
    "computed_bars": """bar chart where any height needs arithmetic or depends on another bar.
""" + DEVIATION_BARS + """
For other calculations use the following general form.
""" + GENERAL_BARS,
    "intercepts": """named axis crossings of a straight line. args: xName, yName, drawLine and
either a,b,c for a*x+b*y=c or through:[[x1,y1],[x2,y2]] for two given points.
Copy the original line data. Do not derive an equation from supplied points. Keep their order.
This includes a vertical or horizontal line crossing the other axis. For y=m*x+k
use a=-m,b=1,c=k. Give the requested labels verbatim. Use X or Y for a
requested but unnamed crossing and "" for an omitted crossing. Set drawLine true only if drawing
the line itself is requested. The tool computes each requested intercept and visibly
labels its exact coordinates beside its name. Supply only line data and display choices.""",
    "bars": """vertical or horizontal bars with units alongside values, highlights and optional reference lines.
For explicit axis labels use chart with xLabel or yLabel instead.
Use computed_bars if any category requires arithmetic or refers to another category's height.
Changing display units alone uses bars with the original numbers.
""" + BAR_UNIT + "\n" + CHART_WORK + """
For running totals starting with an original amount use initial and changes IN PLACE OF
readings. Supply 1–7 signed changes in event order. A loss is negative, a gain positive.
Do not compute levels. Include the initial stage and every following stage in labels,
copying each full stage name verbatim in the requested order. Use [] for unnamed stages.
For direct values or differences between given observations use readings instead.
args: readings (1–8 original numbers in order), initial (number or null), labels (array),
unit (exact shared unit, "" if absent), highlight (min, max or none). Always include
orientation (vertical unless horizontal bars or a vertical guide are requested) and
guide (null or {value,label,pattern}). A target is a guide
across the bars on their shared scale. Copy its value. Set label to "" unless the user
explicitly requests a caption, then copy that caption verbatim. The line's role is not
a caption. Value and unit appear automatically. Use dashed unless solid is requested.
A horizontal reference line requires vertical bars and vice versa.
Never put the reference in readings. For changes from successive
cumulative measurements supply the stated initial reading separately and ALL later readings,
never precomputed differences. Require an explicit starting value for changes. For independent
amounts set initial to null. Use [] for unnamed or sequentially numbered items starting at 1,
otherwise copy one distinct short label per reading. Select min for the smallest displayed
quantity (including shortest duration), max for largest, none if no highlight is requested.""",
    "chart": """bar, line or unlabeled scatter chart. """ + BAR_FORMS + "\n" + CHART_WORK + """
Use pie for pie charts and scatter
for named points or guides. args: type bar/line/scatter, points as [x,y] pairs, optional xLabel, yLabel, color,
showValues. For an axis without a label, omit the optional field. Use xLabel and yLabel
for the requested horizontal and vertical units. Supply original coordinates even when
changing scales. For named categories, including ordinal names, copy
each full original label as x. Never replace names with index numbers. Use numeric x for
actual numerical coordinates. To also show the percent change from first to last,
use change:{kind:"percent",unit:""} on the same chart. This includes the signed
difference in the original units, even at a zero baseline. Put only the original shared
unit or count classifier on yLabel. Do not append the counted subject or percentage sign.
Never compute the result yourself.
For a requested largest increase or decrease between
consecutive readings keep the original points and add change:{kind:"rise" or "fall",unit}.
Copy the unit from the request or use "". Do not compute or name the winning interval.
For a consecutive range of categories expand the labels in order only when unambiguous.""",
    "wave": """args: function sin or cos, initial (numeric unit value at time zero), cycles (1–8
whole cycles over four seconds), optional chinese boolean. Determine starting value independently.""",
    "square": """graph the parabola y = x². args: domain [integer lower,integer upper].
For the curve alone use square, which needs no extra sample points.""",
    "rotary": "rotary position vectors. args: optional chinese boolean.",
    "secant": """only for a requested unitless secant, slope, derivative or tangent to a
quadratic or linear function. For measurements, axis units or a slope in physical
units use a line chart with work.queries ["rates"] and original axis units. Never invent a secant for a plain curve. args: coefficients [a,b,c] in descending powers,
anchor (x coordinate), samples (array of 1–4 x coordinates), tangent (boolean). Optional domain
[low,high] and names [anchorName,movingName] defaulting to A and B. Do not calculate y or slopes. Use for varying sample points and derivatives.""",
    "incline": """Free-body diagram of a released block sliding on an inclined plane. Use this for
force directions. args: angle (degrees from horizontal, 1–89), rises (left/right, default right),
motion (up/down the slope), rough (true with kinetic friction, false for smooth), velocity
(dashed/solid/hidden, default hidden), language (en/zh). No applied force or magnitudes.""",
    "refraction": """For a plane mirror give ONLY mirror (horizontal or vertical), incidentFrom
(source quadrant), angle (degrees to normal), normal and angles (requested marks as booleans),
language (en/zh). No transmission or indices. For a ray across a horizontal interface, including
reflection and total internal reflection, args: angle (degrees to normal, 1–89), incidentFrom (upperLeft, upperRight, lowerLeft or
lowerRight), n1 and n2 (given refractive indices in travel order), medium1 and medium2 (copy given
names exactly, empty string if unnamed), reflection, normal and angles (booleans for requested marks),
language (en/zh). The renderer computes the transmitted angle. Never supply invented indices.
""" + MEDIUM_NAMES,
    "interval": """Number line, including unions of intervals and rays. args: intervals, an array of
1–4 separate intervals ordered left to right. Each has lower and includeLower for a finite
lower bound, upper and includeUpper for a finite upper bound. Include both pairs for a bounded
interval. For a ray omit the infinite bound AND its flag. Flags are booleans, true for a
closed endpoint. Keep every component on the same number line. Never replace infinity by a number.
Give the final solution set. Apply any exclusions before listing components. Check each new
boundary against all conditions. Write a short topic title in the requested language.""",
    "plane": PLANE_LAYERS + """\nFor a quadratic, including a graph with straight lines,
args contains curve {coefficients:[a,b,c], domain:[lower,upper] or "auto", features:[]}
for ax²+bx+c. Use "auto" when no domain was given. Include curve.lines for one or two
additional lines y=m*x+k as [{slope:m,intercept:k}]. A horizontal line has slope zero.
Use features vertex, zeros (x-intercepts), yIntercept, endpoints (explicit domain only),
symmetryAxis and intersections (with the supplied lines) only when requested. Never substitute
zeros for line intersections. The tool computes all coordinates. Never approximate a curve
with a path, scatter plot or chart. For custom axes or quadratic calculations add
work:{symbols:[horizontal,vertical],units:[horizontal,vertical],solve:[]} beside curve.
Keep the original variable names and axis units. For function notation use the
argument and bare function symbol. Use empty strings for unspecified labels.
Only on an explicit interval list up to 3 requested calculations in solve, in order:
vertex, minimum, maximum, zeros, laterZero (strictly after the left endpoint),
yIntercept. A label alone does not request solving. Do not calculate values.
For straight segments or isolated points use
equal scale axes. args: points (map of short
names to [x,y]), optional origin (label), paths (list of lists of point names, repeat first to close).
Use the point name alone as the key. Put its coordinate pair only in the value, even
when the pair immediately follows the name in the input. The tool prints the coordinates.
Preserve the exact case, punctuation, primes and subscripts of each name in points, construct
and paths. List only the requested segments, including each edge of a transformed figure.
Omit paths for unconnected points. A request to calculate a distance does not by
itself require a connecting segment. A calculation of area on three plotted points
does not by itself request a polygon. Include paths when connections or figures
are requested, including a request to draw a triangle.
When measurements are requested include
work:{unit,measures:[{kind,refs}]}. Use at most 3 requests in order. Use distance
with two names or triangleArea with three names. Reference given points only.
Supply a shared length symbol from the registered scales or "" when unitless.
The renderer derives the area unit. No work for layers.
Optional construct list of {kind,name,refs} defining new named points. refs are existing names in order:
midpoint [A,B], foot [point,A,B] onto line AB, intersection [A,B,C,D] of lines AB and CD.
Use foot only when two specified points define the supporting line. For a perpendicular
to a line given by an equation, choose projection.
Never invent two points to stand in for a line equation.
These constructions draw their supporting segments. A midpoint already draws the whole
parent segment. Do not split that segment into paths through the midpoint.
For movement by a displacement use {kind:"translation",name,refs:[original],delta:[dx,dy]}.
Use signed coordinate increments, positive right and up. Put the given starting points
in points and let the tool compute their images. Omit paths unless a connection or
figure is requested. """ + IMAGE_NAMES + """
For a reflection use {kind:"reflection",name,refs:[original],line}. Put only the supplied
coordinates in points. The tool computes the image. Refer to its new name in paths when
a connecting segment is requested. Use line "xAxis" or "yAxis" for a named coordinate
axis. For an equation use line {axis,value} where axis is the fixed coordinate.
Reflecting a point alone does not connect it to its image. Include the mirror equation
in guides when asked to display it, unless it is an ordinary coordinate axis.
The coordinate axes, origin and ticks are automatic. Never list ordinary axes in guides.
For additional reference lines, including axes of symmetry, supply guides as an array of
{axis,value} where axis is the fixed coordinate x or y and value is its number. Do not
invent points to extend a reference line.
Use up to 8 points total. Never estimate constructed coordinates.""",
    "attachments": """side view of objects suspended from a horizontal rail, beam or bar, including
a pivoted lever or balance with hanging chains. Prefer this over sketch for suspension. args: anchors
array of {position,items}. Use position "left", "center" or "right" for named positions, or a
fraction from 0 to 1 for measured positions. One station per position. items lists short labels
top to bottom, each hanging from the one before it. Supply every physical beam support in
supports: an array of {position,label}, using "" for an unnamed support. No supports unless stated.
For one labeled pivot, pivot:{position,label} is also accepted instead of supports. Never put
supports in anchors. A hanging chain is ONE anchor with multiple items, never two anchors at the same position.""",
    "ranges": """horizontal interval bars on a common clock or numeric scale, including overlap.
args: bars (2–6 objects {name,start,end} in requested order), unit, overlap (boolean).
For same-day clock readings use unit "clock" and 24-hour H:MM strings. Otherwise use numbers
in one original unit, or unit "" for unitless ranges. Copy both endpoints and the short name
verbatim, including its exact capitalization. Preserve order of mention unless otherwise specified.
Set overlap true only to show the span common to all bars and its length. Never calculate it.
Use series for crossings of plotted lines.""",
    "series": """shared axes. For named categorical lines use ONLY categories (2–7 distinct labels),
yLabel (exact vertical quantity phrase or ""), and lines (1–3 objects {name,values}).
Keep every name and value in source order. Each trace provides one value per category.
All point values are displayed automatically. Never replace categories with positions.
For numeric coordinates use lines as array of {name,points:[[x,y],...]}, one to three series
with increasing x. Give every trace a nonempty subject or quantity name of at most """ +
              str(SERIES_NAME_LIMIT) + """ characters from the request. For observations give a single points list per trace.
Keep a stop horizontal. For uniform motion with unsigned speed toward
a specified position use {name,initial,speed,target}. The tool determines the sign from endpoints.
Use {name,initial,rate,target} only for an explicitly signed rate. Start at time zero and
use the same reference point for all positions. Keep each rate bound to its own series.
Keep each full journey to its own destination unless the request explicitly limits its domain.
A crossing to mark does not end either trace. Leave computed crossing coordinates to the renderer.
""" + SERIES_CROSSINGS + " " + AXIS_UNITS,
    "piecewise": """Graph linear functions on bounded intervals with open and closed endpoints.
Use render_geometry piecewise for sloped branches and horizontal steps, including holes.
args: segments in increasing order. For y = m*x + c give [low,high,m,c,includeLow,includeHigh]
with signed slope and intercept. For constant levels give [low,high,yValue,includeLow,includeHigh].
Use JSON booleans for membership on each individual branch, including at coincident endpoints.
Omit domain for gaps or excluded internal points.
At every junction in a full domain exactly one adjoining interval must include the boundary.
includeLow means equality at the LEFT endpoint. includeHigh means equality at the RIGHT endpoint.
If a full interval is specified, copy it as domain [low,high,includeLow,includeHigh]. """ + AXIS_UNITS,
    "displacement": """vertical scale. args: signed start relative to zero, moves (ordered array of
{direction,distance}), optional unit. Copy each movement's direction as up or down and give a
positive magnitude. For a pause use hold with distance 0. Only when the input already gives signed
offsets may you supply changes (array of signed numbers) instead of moves.""",
    "inset": """rectangular interior and its area after a uniform border on all four sides.
args: width (original length), height (original breadth), margin (inward distance per side),
unit (standard length symbol or ""). Keep both OUTER dimensions. Never subtract the border yourself.""",
    "polygon": MEASURED_OUTLINE + """

For a named convex polygon, including triangles, with right angles and side annotations:
For a schematic without axes use boundary (3–8 unique vertex names in cyclic order,
each up to 4 characters). Never supply coordinates or repeat the first name at the end.
rightAngles lists the vertex names to mark with a square. sides lists {start,end,label}
with both endpoint names and the exact supplied side caption including spaces and units.
Use [] for unused arrays. No inferred lengths, extra labels, scale drawing or calculations.""",
    "trapezoid": """trapezoid divided by perpendiculars, with dimensions.
args: top, bottom, height, offset, unit (standard length symbol or ""), areas and rightAngle.
Set areas true only for requested region areas. Set rightAngle true only for a requested
right-angle symbol at the foot of the height. Include both booleans. Copy the edge
at the TOP into top and the edge at the BOTTOM into bottom. Either edge may be longer.
Never sort lengths or turn the figure over. offset is "center" for isosceles or symmetric
figures. Otherwise provide the specified horizontal distance from the longer base's left end
to the foot of the shorter base's left end. Its projection must lie inside the longer base.
Do not supply projected points, area values or labels. The renderer derives all regions.""",
    "gauge": """vertical calibrated scales, graduated measuring vessels and shaded levels.
args: scales (one or two rows from left to right, each {unit,start,end,step}), level
({unit,value} with the single given amount) and vessel. Set vessel to false for scales,
level bars and gauges. Set it to true only when a physical container is requested.
Use standard metric symbols """ + ", ".join(UNITS) + """ from one physical family.
Use decimal numbers for fractions. Use 1–8 equal intervals per side, common physical bounds
and zero start for a vessel. Supply no derived conversions. All ticks and the level are drawn.""",
    "shares": """aligned fraction bars. args: groups (array of [label,part,total] triples).
Use a short string label and the original two numeric counts in that order. Never precompute percentages.""",
    "projection": """perpendicular from a supplied point to a straight line given by its equation.
Draws the given point and line, the segment to the computed foot, its coordinates, the
distance and a right angle. Use this single operation for any combination of these marks.
Never invent an origin or point. For an axis crossing use intercepts. args: point [x,y],
optional name (copy the given point's name exactly) and exactly one line form:
axis and value for x=value or y=value, OR a,b,c for a*x+b*y=c with nonzero normal.
For y=m*x+k use a=-m, b=1, c=k. Use plane.foot for two supplied points.
Only use optional footName for a separately named foot. Compute no coordinates.""",
    "sequence": """chronological exchanges on vertical lifelines, time downward. args: actors
(2–5 distinct participant names) and messages (1–5 rows). Use [senderIndex,recipientIndex,content]
per transmission. Indices start at 0. Give each participant just one column even when messages
return to them. Preserve every direction, forwarded payload and literal reply. Keep each caption
within 22 characters. Only with two participants may [senderIndex,content] omit the recipient.""",
    "annotate": """label, bracket or connect words in a passage, including labels below words. Use a short title in the requested language. Keep the passage,
punctuation and mark counts out of the title. args has lines, spans, pointers and optional requirements.
Declare requested counts in requirements {spans, pointers}. Count the requested marks before writing them.
lines: one or two {source,parts} objects. Select each complete source sentence from the user
verbatim, without its surrounding instructions or external delimiters. Never change source.
Keep a continuous quoted passage in one source even when it contains several sentences.
""" + REFERENCE_SCOPE + """
For a written identification below the passage use notes:[{term,referent}]. Each is
{line,exact,at}, with a one-based line and the complete literal copied from that source.
For a unique match always give at:"" and never count its position. Only repeated text
needs its first character ID cN, counting
characters from 1 on that line including punctuation and spaces. Supply up to two notes.
An explanation alone uses spans:[] and pointers:[]. Never add a mark for a note. Include each
separately requested underline, arrow or other mark. Use notes only on original text.
Keep sentence punctuation outside a marked phrase in a separate part.
When marking a word inside a quoted sentence, source is the entire sentence. Stop at its
own closing delimiter, even if later instructions quote the word a second time.
Copy each passage out of the request before segmenting it. Keep any punctuation
inside the passage in its own part. Never include an enclosing instruction delimiter,
title, explanation or role label in source or parts.
Use a separate line per version. Every bracket lies on ONE line. For each pair across versions
give one separate bracket per occurrence and one pointer, never a span across the two lines.
Copy through the last character inside the supplied delimiters,
including any final comma. Never normalize, replace or add punctuation.
parts: ordered {id,text} objects, each with 1 to 32 characters, covering the source exactly once.
Walk the source left to right, regardless of the order of the instructions. Adjacent identical
characters may belong to separate occurrences. Check that every character is consumed once.
For corresponding marks across versions use the identical label for both occurrences and
different labels for distinct functions. Keep labels outside the source and parts.
Use text for every original word and every punctuation mark. Never use insert for original text.
Isolate each pointer source and target first. Give each whole endpoint its own part.
Split remaining text into short parts, with no leading or trailing spaces.
Copy punctuation and internal spacing. Omit spaces between parts, the tool reads those from source.
Use unique short IDs (lowercase letter then up to
7 lowercase letters or digits) across both lines. Different occurrences need different IDs.
Split only at required boundaries. Isolate each pointer endpoint, speaker or word being labeled.
If the requested arrow connects words inside larger brackets, give each word its own ID,
then use a range of IDs for the enclosing bracket. Keep adjacent punctuation outside word IDs.
A quoted multiword endpoint needs ONE part containing the full literal and ONE ID. Add exactly
the requested brackets. Linking words within a bracket does not require a second bracket.
Give each complete link endpoint a single ID. Reuse that ID on every arrow that refers to
the same occurrence. Plan the requested brackets independently of the arrows. A box around
a phrase covers all its parts, including determiners and modifiers. An endpoint inside
that phrase has its own ID within the span. Leave unrequested endpoint brackets out.
When marking separate members of a discontinuous unit, give each its own span and
grammatical role. Exclude intervening words from both spans even when the members are linked.
For a lexical verb isolate the verb alone, splitting off grammatical particles and complements
even when written without spaces. Connect each speaker to the opening mark of their quotation.
Speaker identity is an endpoint, not an additional bracket unless the user asks to mark the name.
Every speaker field requires an actual entry in pointers from that speaker to the opening mark.
Keep opening and closing marks separate from adjacent punctuation in the part list.
For each speaker's quotation, set start to the opening quote and end to the closing quote.
Nested brackets share ONE partition. Use each source character only once and reuse the
interior IDs in all enclosing ranges. Copy each delimiter verbatim in a part by itself.
Mark each quoted range exactly once. Match each compared unit in each version to its own role,
including the complete unchanged part, and link counterparts directly.
For a single sentence with a missing word give ONE line only. Keep the source untouched. In its
parts put {id,insert,between:[leftID,rightID],copyFrom:printedID} directly in the gap. Omit
copyFrom only if there is no printed original. Use the two
adjacent original IDs around the gap, ^ for line start and $ for line end. For an ellipsis copied
from a separate phrase supply copyFrom with the original word ID and connect those two IDs
by a pointer. Never duplicate an adjacent word. Use the plain missing word without brackets.
A supplied word is already visually distinct. Unless separately asked for brackets, set spans
to [] for an ellipsis. Always give both neighbors of the gap, using $ only after the last word. Keep the word immediately before each insertion as its own part. Follow the requested arrow
direction independently of copyFrom. When asked to link one occurrence to another, use the
first as the tail and the second as the head. Keep supplied words out of source.
spans: {start,label} or {start,end,label}. Select ONLY inclusive boundary IDs for original text.
For independent marks, repeat the identical role label for the same meaning, use a distinct
label for each different meaning. Roles share one color. Do not add pointers for color grouping.
For a plain mark without a requested caption or classification set showLabel:false. Its
internal label is the exact marked text if short, otherwise a brief description. Never use the
name of the shape for that label. For marked roles, requested captions or classifications keep
the label visible. Include style when the request specifies the mark. Choose box for a closed
frame, circle for an encircled range, underline for a plain line, or bracket for a labeled
range without a specified shape. A circled or boxed arrow endpoint needs its own span.
Do not return exact or add bracket characters. The tool extracts the literal from the source.
For a span containing an inserted part also give exact including [word] for the insertion.
Separate the smallest requested units from surrounding particles and punctuation. For a quotation
include speaker (ID), exclude the introduction, include both quotation marks in the range and link
that speaker to the opening mark. Give each speaker name and each opening mark its own part.
Put the reporting verb in a separate part, even when there is no space after the name.
Use part IDs, only the requested ranges and short role labels (1–18 characters). Put inner spans first.
Preserve requested labels verbatim. Otherwise use the shortest standard name for the role
of the marked text itself in its sentence. For grammar, prefer a single part of speech
for a word and a syntactic function for a phrase. Never invent a compound term to indicate
position in a larger unit. For comparisons reuse a label across versions for the same role.
When attributing a quotation, use its speaker's name as the internal label. The arrow
already shows who spoke. Set showLabel:false unless a separate written
caption is requested. Use style "bracket" for an unspecified shape.
pointers: array of {from,to} using exact part IDs. A single arrow to a phrase has one
pointer ending on the ID of the whole phrase. When asked to link one word to another,
point from the first named word to the second, even for a grammatical dependency.
For each correspondence across versions use one pointer from the entire source phrase
to the entire target phrase. Give each endpoint one ID even when it contains several
characters or words. Never make separate arrows for its first and last characters.
Use [] for unused spans or pointers. Include at least one mark or written reference.""",
    "sketch": """spatial drawing with object captions or independent notes. args: commands array of single strings on a 900x400 canvas,
y downward. The only argument is commands. Every x is an integer from 0 to 900, every y from 0 to 400.
Keep entire shapes inside the canvas. Circle radii must be integers from """ + str(SKETCH_RADIUS_MIN) + """ to """ + str(SKETCH_HEIGHT // 2) + """ inclusive.
This includes small point markers. Leave at least one radius to every edge for circles.
For boxes keep left + width at most 900 and top + height at most 400.
Use real geometry and captions of at most 48 characters. Allowed commands:
line COLOR x y x y ... | arrow COLOR x y x y | box COLOR left top width height | circle COLOR cx cy radius
text COLOR cx cy content | vector COLOR x y length bearing | icon NAME cx cy size id
link COLOR fromID toID | label COLOR ownerID cx cy text. Icon IDs short lowercase. Colors ink, blue,
green, orange, red, purple. Use an ID on each icon, label with that ownerID for each of its
captions, and link for attached arrows. Only icons declare IDs. Use text for captions on other
shapes and independent notes. Give each subject at most one identifying caption. Do not repeat
a caption as free text. Put a requested brief explanation in the title (110 characters maximum,
including spaces). Include the substance once. Use one exact icon per available subject.
Keep a note requested beside a shape close to its edge without overlapping.
Keep coordinates as flat integers without
parentheses. Copy literal labels including internal spaces and punctuation exactly. Give each
requested subject a separate shape. Use a catalog icon only for the exact object it depicts.
Plan rows with the same center y and columns with the same center x. Directly above or
below requires identical center x. For each box subtract half its width and height from
the desired center before giving left and top. Center its caption at the planned center.
Use colored geometric strokes for shapes absent from the catalog. No empty frames as substitutes for content.""",
    "image": "explicit request for a pictorial illustration or photo. args: {}.",
}

BOARD_COPY = """For ONE missing word copied from the same sentence, with a single link and no
other marks, use annotate with args containing ONLY copy. This replaces lines, spans and pointers.
copy has five fields: source, word, beforeGap, from and to. Give the original sentence verbatim in
source without enclosing quotes or the insertion. Keep its exact punctuation and internal spaces.
Give the plain missing word and copy the original sentence from its start to the insertion point
into beforeGap. Omit trailing spaces. Use "" for an initial gap. Only if the same word occurs
multiple times also give beforePrinted, the exact prefix EXCLUDING the chosen printed occurrence.
Give distinct endpoints "inserted" and "printed". The arrow points FROM the tail TO the head.
An ordered link from the gap back to the printed word starts at "inserted". Reverse the endpoints
when requested. The tool places and highlights the new word. Use lines for additional marks."""

BOARD_EXAMPLE = """For a requested shared set of binary objects illustrating quantified statements use
annotate with requirements.example=true and args.example {count, subject, on, off, claims}.
Use the given set size, short subject and two state labels. claims has one {rule,state,truth} per source
line in order. Copy its quantifier (all, none, some or notAll) and its predicate state (on or off)
separately. Keep the original predicate even for false statements. truth is the requested Boolean.
For negation scope bracket the complete proposition governed by the negator, including its
quantifier and predicate. Keep the negator and terminal punctuation in separate parts.
Use a single part for each unmarked sentence up to 32 characters. For a marked sentence
use one part for the entire scope when it fits. Otherwise set start and end to the first
and last part of the exact scope, inclusive. Give spans only for expressly requested brackets.
Merely displaying, comparing or illustrating a statement needs no extra labels. Do not add
arrows between statements unless asked. Use a one-word role label, at most 10
characters. Copy punctuation inside the supplied sentences exactly, even when only one has a
final punctuation mark. The renderer computes a witness and draws the objects."""

# Preserve the argument signature. Show units separately so the model can
# normalize the givens before its first call without renaming any fields.
def _signatures(entries):
    def signature(op, entry):
        inputs = ",".join(p[0] for p in entry["inputs"])
        outputs = entry["outputs"]
        suffix = " → " + ",".join(p[0] for p in outputs) if len(outputs) > 1 else ""
        units = ", ".join(f"{key} in {unit}" for key, _, unit, _ in entry["inputs"] if unit)
        return f"{op}({inputs}){suffix}" + (" | " + units if units else "")

    return "\n".join(signature(op, entry) for op, entry in entries.items())


_EXACT = """Parentheses list the exact args keys. Arrows list available results for multi-output formulas.
After | are input units, outside the keys. Convert all givens to these units including denominator scales.
Choose the formula whose inputs match the supplied givens directly, even if only one of its results
is requested. Never introduce auxiliary inputs to use an equivalent formula.
Use point_reflection for a segment endpoint from the midpoint and other endpoint.
For constant acceleration from both velocities and duration use velocity_interval.
Rest specifies zero velocity. Displacement equals distance for nonnegative motion.
For linear_system keep explicit x and y or assign by first mention of each unknown.
Use the original equation order and scales.
All beta values are signed speeds divided by c, with magnitude below 1. Use the supplied constants
and field units. born_probability requires normalized amplitudes. qubit_weights normalizes weights.
For gravitational_time and gravitational_redshift use a stationary Schwarzschild exterior.
""" + _signatures(EXACT)
_NUMERICAL = ("Numerical estimates. Deg means degrees, Rad means radians. "
              "Use original inputs. Never round inputs or supply a precomputed result.\n"
              + _signatures(NUMERICAL))
WORKSHEET_ROLES = """Match every given by quantity and unit before choosing a worksheet. Never put
a requested unknown among inputs, even as a placeholder. For exact lengths use an exact formula
with only the given coordinates. For polar angles use polar coordinates. Give only the declared
inputs. A separate reader checks display units and decimal precision. Do not generate report or
use units as result symbols. Preserve case. When exactly two
mutually exclusive alternatives exhaust a whole, the fraction for the other alternative
is one minus the given fraction. Supply the fraction for the precise named input."""
WORKSHEETS = _EXACT + "\n" + _NUMERICAL
LIBRARY_SIGNATURES = ("Use lean_library for the following operations. " + _EXACT +
                      "\nUse python_library for the following operations. " + _NUMERICAL)

def _worksheet_contract(entry):
    lengths = entry.get("lengthInputs",())
    inputs = [f"{k} ({'shared length' if k in lengths else u or 'dimensionless'}, {domain})"
              for k,_,u,domain in entry["inputs"]]
    results = []
    for i,(symbol,unit,_) in enumerate(entry["outputs"]):
        power = entry["lengthPowers"][i] if lengths else 0
        dimension = ("dimensionless","shared length","shared length squared")[power]
        results.append(f"{symbol} ({unit or dimension})")
    return entry["description"] + ". args: " + ", ".join(inputs) + ". Available results: " + ", ".join(results)


OPERATIONS.update({op:_worksheet_contract(entry) for op,entry in LIBRARY.items()})
# Algebraic coefficients can carry different dimensions in each equation.
OPERATIONS["linear_system"] = (
    "Unique solution of a·x + b·y = r and c·x + d·y = s. Supply a, b, c, d, r, s "
    "in the original scales in equation order. Preserve explicit x and y, otherwise "
    "assign unknowns in first mention order. Available results x and y carry the units "
    "of their respective unknowns when variableLabels is provided. Coefficients and "
    "totals are scalars in each equation's original units. No scale conversion.")

NETWORK_SCOPE = """Use sequence for messages ordered in time between participants.
A network shows named entities and their connections. Names identify nodes,
even when the user asks for an informal diagram. All links must be representable as
arrows (two opposite arrows for a two-way link) or all as undirected lines.
Use a spatial drawing for explicit freehand strokes, custom shapes, exact placement
or a mixture of arrows and plain lines. Preserve specialized subject diagrams."""

MARK_OWNERS = ("Use annotate for marks on words within supplied text. Labels above or below words "
               "are spans on those occurrences, even without arrows. Keep the whole original passage "
               "including punctuation. For connections alone call render_relationships with op network. "
               + NETWORK_SCOPE + " Use sketch for spatial object captions or independent notes.")

CALL_FORMAT = """Choose ONE operation from the user's goal. When tools are available, call exactly one
matching tool with the following arguments and no other text. Otherwise emit only this JSON object
for the local tool dispatcher:
{"op":"operation name","title":"brief heading","args":{}}
Fill args according to the selected operation. Use precisely the field names and JSON types given.
Use the user's language. No markup. Respect negation, requested time and units. Use context only
as reference. """

ENVELOPE = CALL_FORMAT + """Use a typed calculation when one is available. In particular, use a geometric operation for
named triangles and polygons (polygon for labeled sides or right angles).
For measured rectilinear outlines, including concave plans, call render_geometry
with op polygon. Use the uncut width and height with corner cuts, or directed
perimeter steps. The renderer derives every missing length and draws it to scale.
Use compose_board with op sequence for messages on a time axis. An ordered exchange
needs an arrow per message, even if the participants also form a cycle.
For a named line or multiple lines over categories use render_geometry series with
categories, lines:[{name,values}], yLabel. Use chart for individual numeric observations
and unit conversions. Supply original numbers and use the requested display units as labels.
For several equations of straight lines, or movement in two coordinates with arrows,
use render_geometry plane with layers. For reflection at a mirror use refraction with mirror.
For signed differences relative to one common baseline choose computed_bars with deviations.
Use projection for the perpendicular from a supplied point to any straight line equation.
Use a,b,c for a*x+b*y=c. It draws the foot, distance and right angle. Use plane with a
foot construction when the line is defined by two given points.
Use series for a quantity changing continuously over time, including turns, pauses
and repeated crossings of a fixed level. Turns are already labeled without any
intersection request. Preserve every action along each branch
of a process before merging paths.
Use the appropriate tool for
measurements (gauge for calibrated levels, trapezoid for parallel bases and inset for
uniform borders), routes only for journeys with ordered stops, and network for
connections between named places or objects with or without arrows. In a many-to-many
association link each subject directly to each of its objects. Never chain the objects. Use shadow for cast shadows and eclipses. Use incline for sliding force diagrams and refraction for optical ray diagrams.
For physical transport, count distinct source and destination devices before choosing.
Several openings on one device still belong to one terminal. Never invent port numbers.
Use flow when all paths share both devices. Use network with directed links for multiple
source or destination devices.
For a chart with a percentage change from the first to last reading, make one render_plot call
with op chart, original points and change:{kind:"percent",unit:""}. Never omit the comparison.
Keep a zero starting value. The renderer shows the signed difference and labels only the
percentage undefined. Use the same call when both the difference and rate are requested.
Use calculate for rectangular arrays of dots or grid cells. Do not draw their individual strokes by hand.
For a starting quantity and signed events, use bars with initial and changes to show running totals.
Light rays are physical lines, never graph nodes. Only use sketch when no other operation covers the task. Use sketch for composite
drawings beyond one typed operation. Use compact single-line labels. Verify all values and endpoints. Never add example values.
"""
RULES = ENVELOPE + MARK_OWNERS + """
For network only set legend:true when a key is requested. In that case label every edge by type.
Otherwise leave plain links as two IDs. For decisions include choice in checks and supply a distinct
condition in the user's language on every exit. Keep captions in the same language as the
request, including short outcomes. Copy explicitly named outcomes exactly. Reuse the same
pair for a repeated traversal.
Blockage applies only to physical flow or circuits.
For a directed network or flow, supply split and merge IDs in args when showing junctions. A split is one
shared ID with multiple outgoing neighbors. A merge needs two DISTINCT incoming neighbors.
Repeating the same approach after a retry does not create a merge.
Reuse those IDs on every branch. If render_relationships is available, call it once with the operation
object for network, routes, logic, circuit or flow. For shadow call render_shadow when available. For plane, attachments,
bars, pie, scatter, series, ranges, piecewise, interval, incline, refraction, displacement, shares, inset, polygon, trapezoid, gauge or projection call render_geometry when available.
For linear axis crossings call render_algebra with intercepts. If any bar depends on another
or requires arithmetic, call render_derived_chart with computed_bars. Give all literal and
derived rows together, using {"ref":"category name"} for a dependency, even in a chain.
For chart, wave, square, rotary, vectors and secant call render_plot. For arithmetic, number words
and rectangular grids with a count use calculate with the requested format.
When a symbolic formula or worksheet is requested, choose the named worksheet matching
the given inputs and requested units. It displays the formula and labelled result.
Generic arithmetic gives numerical working without a symbolic formula.
For a formal linear proof or translation use formalize_linear. Never supply proof code.
For a theorem walkthrough or the logical consequences of a supplied mathematical result
use explain_theorem with op theorem_explanation.
Use solve_science with divisibility_probability to count multiples in a uniform integer draw.
Use solve_science for statistics, amount, molarity, dilution, net_force, kinetic_energy, motion_1d, linear_equation,
series_dc and parallel_dc. Respect field units. Never supply an unstated physical constant.
For a given ideal supply voltage and only unnamed series resistors with known
resistances, prefer series_dc with the resistances in physical order. A requested schematic can
be drawn directly from these inputs. For branch and supply currents in a simple parallel
resistor network with given voltage, use parallel_dc. Use circuit for a requested parallel
diagram, custom component labels or other single-source wiring. For digital
logic and Boolean signal diagrams use logic.
Every numerical result must come from a tool. Copy given inputs and delegate computations. For a
requested diagram choose the corresponding rendering tool. Give it a topic title without measurements
or answers. Do not put calculations in free text, cards, labels or sketch commands. Use compose_board
for sequence, annotate, sketch and image. If a computation is unsupported or
missing data, state what is needed without guessing a result.
""" + LIBRARY_SIGNATURES + "\n" + "\n".join(
    f"{op}: {rule}" for op, rule in OPERATIONS.items() if op != "circuit" and op not in LIBRARY) + """
circuit: one ideal DC source. Supply exactly feed, branches, tail and optional volts in args.
All three arrays are mandatory, including both terminal arrays. Encode all topology in
these arrays alone. Never add split, merge, parallel, connections, blocked or current direction
fields to circuit args. Omit volts and ohms entirely when unspecified. A cell has no default rating.
Declare each part ONCE as an object with id (unique short string), label (plain name) and role
(positive, negative, wire, junction, lamp, resistor or switch). A switch must also have open
(boolean, true for broken contact, false for conducting). Only loads may include ohms. Omit
ohms and volts entirely unless the user supplies that particular rating. A symbol or an arrow
needs no assumed value. The renderer derives ON or OFF for each lamp from its paths.
Keep names free of readings, states and polarity signs. Preserve specified device names.
For otherwise identical unnamed parts, distinguish them by the positions given in the request.
No separate maps or routes.
""" + CIRCUIT_ORDER + """
Partition the components before listing them. Keep positive-to-negative order throughout.
feed starts with the positive terminal and contains ALL common parts before the split,
including any shared switch, then the split contact. tail contains the merge contact and
ALL common parts after it, ending with the negative terminal. A terminal itself may be the
contact. Use distinct terminal IDs. Never copy any of these parts into a branch.
Place shared junctions once only. Put the split at the end of feed and the merge at the start of tail.
branches contains one array for series or one per parallel branch from top to bottom,
including open branches. Each array lists only its own parts and needs its own lamp or
resistor. A conducting or interrupted path describes connectivity. Add a switch only for an
actual switch specified by the user. The renderer connects the parts and computes current.
When a contact is named, put a separate junction part there and copy its exact name including
spaces into label. For an unnamed contact use a neutral J1, J2 in traversal order or its
complete role phrase. Never use branch positions as contact labels.
""" + "\n" + BOARD_EXAMPLE + "\n" + BOARD_COPY

CARDS = """Draw mode. Use compose_cards for cards: summaries and lists. args: layout
(flow/map/table/spotlight/timeline/cycle/compare/recall), items (2–6 pairs [label,detail],
compare exactly two, cycle at least three), optional art and icons (one library ID per pair or "-").
For a list of a requested size, emit exactly one pair per requested item. Count the
pairs before submitting. Each pair represents ONE distinct item. Neither the label nor
its detail may introduce a second independent item. Put the heading only in title.
For qualitative comparisons,
describe defining properties on comparable terms. Omit unsolicited examples and
calculation shortcuts. Include the conditions needed for each claim to hold across
the stated range. Leave requested calculations to the appropriate tool."""
CLARIFY = """If a necessary fact is missing, use request_clarification with op "clarify" and
args {"question":"..."} instead of making a drawing or guessing. Ask one short question in
the user's language about the missing fact. Do not ask about optional styling. If the user
has supplied the needed details, perform the original task."""
ANSWER = """Chat mode. For a theorem walkthrough use theorem_explanation. For other explanations,
discussion or a question with sufficient information choose the operation
"answer". Its MCP tool is compose_reply. Set "op":"answer" inside the call. args: answer (string),
optional expand (boolean). Use for non-numerical conversation only. For drawing requests use the most
precise operation above. For a sketch put a requested short explanation in the title.
Check the library for each subject separately. Give each its own mark and caption. An icon ID
can own only that icon's labels. Use plain text for other labels and independent notes.
Do not wrap text in extra quotation marks. Put explanations in the title unless requested on the board.
Every text or label command is limited to 48 characters of content including spaces. The current question alone determines the operation.
Class material and earlier turns are reference data. A request to explain an existing diagram
in words requires "op":"answer". Draw it again only when the current question asks for a drawing."""


def system(art, *, chat=False, motion=False):
    extra = "\nmotion: only for a direct change of direction. args: motion up or down." if motion else ""
    return RULES + "\n" + (ANSWER if chat else CARDS) + "\n" + CLARIFY + extra + "\nLibrary IDs: " + " ".join(art)


def grammar(*, chat=False, motion=False, selected=None):
    names = list(selected) if selected else [*OPERATIONS, "clarify", "answer" if chat else "cards"]
    if motion:
        names.append("motion")
    return (r'''root ::= "{\"op\":\"" operation "\",\"title\":" string ",\"args\":" object "}"
operation ::= ''' + ' | '.join(map(json.dumps, names)) + "\n" + JSON_GRAMMAR)


def calculation_operations(mode="calculation"):
    from ..mcp_tools import BOARD_CALCULATIONS, CALCULATION_TOOLS, OPERATION_TOOLS, planner_tools
    tools = set(planner_tools(mode)).intersection(CALCULATION_TOOLS)
    names = [op for op in OPERATIONS if OPERATION_TOOLS[op] in tools]
    if mode == "calculation_cards":
        names.extend(("chart","pie"))
    return [*names, "polygon"] if mode in BOARD_CALCULATIONS else names


def calculation_menu(*, mode="calculation"):
    contracts = OPERATIONS
    if mode in ("calculation_cards", "calculation_text"):
        contracts = dict(OPERATIONS, calculate=TEXT_ARITHMETIC)
    if mode == "calculation_cards":
        contracts["chart"] = ("For a chart together with calculations use chart even for "
                              "named bars with units. Use yLabel for their unit. Include work. "
                              "Never use bars for a lesson. " + OPERATIONS["chart"].replace(BAR_FORMS, ""))
    names = calculation_operations(mode)
    if "polygon" in names:
        contracts = dict(contracts, polygon=MEASURED_OUTLINE)
    return WORKSHEET_ROLES + "\n" + LIBRARY_SIGNATURES + "\n" + "\n".join(
        op + ": " + contracts[op] for op in names if op not in LIBRARY)


def compact_menu(chat, motion):
    """Keep one proposal for calculations. Larger contracts are loaded by exact operation ID."""
    direct = calculation_operations()
    deferred = [op for op in OPERATIONS if op not in direct]
    prompt = ENVELOPE + """For calculations, use only the original givens. Never supply an answer or
an unstated physical constant. For diagrams, proofs and other operations listed under DETAILS,
return ONLY {"op":"name"} to request the complete argument contract.
""" + calculation_menu()
    direct.extend(["clarify", "answer" if chat else "cards"])
    prompt += "\n" + (ANSWER if chat else CARDS) + "\n" + CLARIFY
    if motion:
        prompt += "\nmotion: change ramp direction. args: motion up or down."
        direct.append("motion")
    prompt += "\nDETAILS\n" + "\n".join(
        op + " — " + OPERATIONS[op].partition(".")[0].replace("\n", " ") for op in deferred)
    names = " | ".join(map(json.dumps, deferred))
    rules = grammar(selected=direct).replace("root ::=", "root ::= details |", 1)
    rules += r'''details ::= "{\"op\":\"" detailop "\"}"
detailop ::= ''' + names + "\n"
    return prompt, rules, deferred


def operation_detail(op, art):
    instructions = ENVELOPE + "\nUse exactly this operation and supply its complete arguments.\n"
    if op == "circuit":
        instructions += "flow: " + OPERATIONS["flow"] + "\n"
    instructions += op + ": " + OPERATIONS[op]
    if op == "annotate":
        instructions += "\n" + BOARD_COPY + "\n" + BOARD_EXAMPLE
    if op == "sketch":
        instructions += "\nLibrary IDs: " + " ".join(art)
    return instructions


JSON_GRAMMAR = r'''object ::= "{" (field ("," field)*)? "}"
field ::= string ":" value
value ::= string | object | "[" (value ("," value)*)? "]" | number | "true" | "false" | "null"
number ::= "-"? ("0" | [1-9] [0-9]*) ("." [0-9]+)? ([eE] [+-]? [0-9]+)?
string ::= "\"" ([^\x00-\x1f\x22\x5c] | "\\" ["\\/bfnrt])* "\""
'''
