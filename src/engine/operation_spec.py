"""One versioned request language for local and hosted automatic whiteboard generation."""
import json

from ..subjects.numerical import LIBRARY as EXACT, NUMERICAL, WORKSHEETS as LIBRARY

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

OPERATIONS = {
    "linear_theorem": """formalize or prove a universally quantified linear equality or inequality.
Call formalize_linear. Supply only domain, variables, assumptions and conclusion in args.
For a numerical solution of one equation use linear_equation instead. """ + LINEAR_STATEMENT,
    "amount": "amount of substance. args: massG, molarMassGPerMol.",
    "molarity": "molar concentration. args: moles, volumeL.",
    "dilution": "final concentration with conserved solute. args: initialMolPerL, initialML, finalML.",
    "net_force": "net force along one axis. args: massKg, accelerationMps2.",
    "kinetic_energy": "translational kinetic energy. args: massKg, velocityMps.",
    "motion_1d": "final velocity and displacement at constant acceleration. args: initialMps, accelerationMps2, seconds.",
    "linear_equation": "solve a x + b = c. args: a, b, c.",
    "series_dc": """closed series circuit readings. args: volts, ohms (ordered array of 1–6 resistances).
For a replacement include change:{index:zero-based resistor position,ohms:new resistance}. Use the original values in ohms.""",
    "calculate": """numerical answer or arithmetic working. args: steps (1–8 ordered objects with
kind, left, right) and optional unit (short label only). kind is add, subtract, multiply, divide,
power (integer exponent −12 to 12), or percent (left percent of right). Each operand is a supplied
number or the string r1 for the first result, r2 for the second, etc. Never supply precomputed answers.
Use the original operands and one step for each operation. The tool computes all intermediate values.""",
    "vectors": """measured arrows. args: arrows array of {origin:[x,y],length,angle,color}.
Use a 900 by 400 board, y increasing downwards. Angle is in degrees counterclockwise from right.
Copy lengths exactly. The tool calculates endpoints. Colors ink, blue, green, orange, red, purple.""",
    "shadow": """side view of a full shadow or eclipse from an extended light source. Three aligned
bodies in light order. args: source, blocker, receiver, umbra (short display labels up to 16 characters
each in the user's language), surface ("sphere" for a round receiver, "screen" for a flat one).
For the two bounding rays supply just these five fields. Add penumbra (label) only to show partial
shadow as well. The renderer computes tangents and shadow footprints. Use a schematic by default.
Only for explicit dimensions give geometry with all five positive values in one unit: sourceRadius,
blockerRadius, receiverRadius (screen half-height), sourceDistance and receiverDistance (both center
distances from blocker). Never invent measurements. Off-axis and annular configurations are unsupported.""",
    "flow": """acyclic physical transport only. For process diagrams and returns use network.
args: routes (list of COMPLETE paths of short string IDs, same inlet
and outlet, including idle branches), labels (ID to displayed name), blocked (unavailable IDs NOW,
[] if all open), optional parallel (boolean). A closed component is an existing ID, never add a
node for a condition. Reuse IDs at junctions. Keep each supplied component ID exactly as written.
Include all routes in physical order. Give a separate ID to each specified device, including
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
Give terminals plain names without polarity signs. The renderer adds the signs.
Set components to an ID-to-type object for every part (positive, negative, lamp, resistor, switch,
junction, wire). Only a terminal or junction can split or merge. Supply blocked with only OPEN switch IDs,
[] when closed. List every lamp and resistor in loads. Optional volts and ohms (load ID to positive
resistance). Use stable names for components, without changing readings in their names. Use this
operation for a schematic even if the request also asks for a numerical reading. Do not guess ratings.""",
    "network": """directed relationships. args: labels (ID to name), links (list of [fromID,toID]
or [fromID,toID,short condition]), checks (default []), optional layout horizontal/vertical/circular.
In a decision workflow connect every state. Put outcomes on links and do not repeat them as spare nodes.
Only for an explicitly unchanged state, declare stays:[{node,event,evidence}] and add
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
    "chart": """args: type bar/line/scatter, points as [x,y] pairs, optional xLabel, yLabel, color,
showValues. Copy measurements exactly.""",
    "wave": """args: function sin or cos, initial (numeric unit value at time zero), cycles (1–8
whole cycles over four seconds), optional chinese boolean. Determine starting value independently.""",
    "square": """graph the parabola y = x². args: domain [integer lower,integer upper].
For the curve alone use square, which needs no extra sample points.""",
    "rotary": "rotary position vectors. args: optional chinese boolean.",
    "secant": """only for a requested secant, slope, derivative or tangent to a quadratic or linear
function. Never invent a secant for a plain curve. args: coefficients [a,b,c] in descending powers,
anchor (x coordinate), samples (array of 1–4 x coordinates), tangent (boolean). Optional domain
[low,high] and names [anchorName,movingName] defaulting to A and B. Do not calculate y or slopes. Use for varying sample points and derivatives.""",
    "interval": """number line. args: lower, upper (numbers), includeLower, includeUpper (booleans).""",
    "plane": """Cartesian points and paths on numbered axes, equal scale. args: points (map of short
names to [x,y]), optional origin (label), paths (list of lists of point names, repeat first to close).
Optional construct list of {kind,name,refs} defining new named points. refs are existing names in order:
midpoint [A,B], foot [point,A,B] onto line AB, intersection [A,B,C,D] of lines AB and CD.
For displayed reference lines, including axes of symmetry, supply guides as an array of
{axis,value} where axis is the fixed coordinate x or y and value is its number. Do not
invent points to extend a reference line. Include the original and image paths.
Use up to 8 points total. Never estimate constructed coordinates.""",
    "attachments": """side view of objects suspended from a horizontal rail, beam or bar, including
a pivoted lever or balance with hanging chains. Prefer this over sketch for suspension. args: anchors
array of {position,items}. Use position "left", "center" or "right" for named positions, or a
fraction from 0 to 1 for measured positions. One station per position, including the pivot.
items lists short labels top to bottom, each hanging from the one before it. Optional pivot
{position,label} marks a support. Never list that support in anchors. A hanging chain is ONE
anchor with multiple items, never two anchors at the same position.""",
    "series": """shared axes. args: lines as array of {name,points:[[x,y],...]}, one to three series
with increasing x. For continuous movement with turns or stops give one points list including
each change in order. Keep a stop horizontal. For uniform motion with unsigned speed toward
a specified position use {name,initial,speed,target}. The tool determines the sign from endpoints.
Use {name,initial,rate,target} only for an explicitly signed rate. Start at time zero and
use the same reference point for all positions. Keep each rate bound to its own series.
For uniform motion leave durations and crossing coordinates to the renderer.
Optional units [xUnit,yUnit], intersection true to calculate and mark where two series meet.""",
    "piecewise": """horizontal steps only. For any sloped segment use series with points instead.
args: segments array of [low,high,yValue,includeLow,includeHigh]
with boolean endpoint flags in increasing order. Verify to which interval each exact boundary belongs.
includeLow means equality at the LEFT endpoint. includeHigh means equality at the RIGHT endpoint.
If a continuous domain is specified, first copy it as domain [low,high,includeLow,includeHigh]. Optional units [xUnit,yUnit].""",
    "displacement": """vertical scale. args: signed start relative to zero, moves (ordered array of
{direction,distance}), optional unit. Copy each movement's direction as up or down and give a
positive magnitude. For a pause use hold with distance 0. Only when the input already gives signed
offsets may you supply changes (array of signed numbers) instead of moves.""",
    "inset": "nested rectangles. args: width, height, margin (uniform inward offset), optional unit.",
    "shares": """aligned fraction bars. args: groups (array of [label,part,total] triples).
Use a short string label and the original two numeric counts in that order. Never precompute percentages.""",
    "projection": """perpendicular to horizontal or vertical line. args: point [x,y], axis
(copy the left side of the line equation: y for horizontal y=value, x for vertical x=value),
value (number on the right side), name (copy given point's name exactly).
Only use optional footName for a separately named foot. Compute no coordinates.""",
    "sequence": """time downward between two participants. args: actors [name,name],
messages array of [sender index 0 or 1,short message] in time order.""",
    "annotate": """annotate text with named parts. args has lines, spans, pointers and optional requirements.
Declare requested counts in requirements {spans, pointers}. Count the requested marks before writing them.
lines: one or two {source,parts} objects. Select each complete source sentence from the user
verbatim, without its surrounding instructions or external delimiters. Never change source.
When marking a word inside a quoted sentence, source is the entire sentence. Stop at its
own closing delimiter, even if later instructions quote the word a second time.
Copy each passage out of the request before segmenting it. Keep any punctuation
inside the passage in its own part. Never include an enclosing instruction delimiter,
title, explanation or role label in source or parts.
Use a separate line per version. Every bracket lies on ONE line. For each pair across versions
give one separate bracket per occurrence and one pointer, never a span across the two lines.
Copy through the last character inside the supplied delimiters,
including any final comma. Never normalize, replace or add punctuation.
parts: ordered {id,text} objects that cover the source exactly once.
Copy punctuation and internal spacing. Omit spaces between parts, the tool reads those from source.
Use unique short IDs (lowercase letter then up to
7 lowercase letters or digits) across both lines. Different occurrences need different IDs.
Split only at required boundaries. Isolate each pointer endpoint, speaker or word being labeled.
If the requested arrow connects words inside larger brackets, give each word its own ID,
then use a range of IDs for the enclosing bracket. Keep adjacent punctuation outside word IDs.
When the link joins two whole passages, keep each endpoint together as a unit. Add exactly
the requested brackets. Linking words within a bracket does not require a second bracket.
Give each complete link endpoint a single ID. Reuse that ID on every arrow that refers to
the same occurrence. Plan the requested brackets independently of the arrows. A box around
a phrase covers all its parts, including determiners and modifiers. An endpoint inside
that phrase has its own ID within the span. Leave unrequested endpoint brackets out.
For a lexical verb isolate the verb alone, splitting off grammatical particles and complements
even when written without spaces. Connect each speaker to the opening mark of their quotation.
Speaker identity is an endpoint, not an additional bracket unless the user asks to mark the name.
Every speaker field requires an actual entry in pointers from that speaker to the opening mark.
Keep opening and closing marks separate from adjacent punctuation in the part list.
For each speaker's quotation, set start to the opening quote and end to the closing quote.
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
Do not return exact or add bracket characters. The tool extracts the literal from the source.
For a span containing an inserted part also give exact including [word] for the insertion.
Separate the smallest requested units from surrounding particles and punctuation. For a quotation
include speaker (ID), exclude the introduction, include both quotation marks in the range and link
that speaker to the opening mark. Give each speaker name and each opening mark its own part.
Put the reporting verb in a separate part, even when there is no space after the name.
Use part IDs, only the requested ranges and short role labels (1–18 characters). Put inner spans first.
Name each distinct function separately. Reuse the same caption only for the same function.
pointers: array of {from,to} using exact part IDs. When asked to link one word to another,
point from the first named word to the second, even for a grammatical dependency.
Link corresponding parts directly across versions.
Use [] for unused spans or pointers. At least one mark. No indices or newline tokens.""",
    "sketch": """general spatial drawing. args: commands array of single strings on a 900x400 canvas,
y downward, integers. Draw real geometry and short labels. Allowed commands:
line COLOR x y x y ... | arrow COLOR x y x y | box COLOR left top width height | circle COLOR cx cy radius
text COLOR cx cy content | vector COLOR x y length bearing | icon NAME cx cy size id
link COLOR fromID toID | label COLOR ownerID cx cy text. Icon IDs short lowercase. Colors ink, blue,
green, orange, red, purple. Use explicit links for icons. Keep coordinates as flat integers without
parentheses. Copy literal labels including internal spaces and punctuation exactly. Give each
requested subject a separate shape. No empty frames as substitutes for content.""",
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

# Keep the selection prompt small. The independent reader gets the full
# description and the precise units of just the proposed operation.
def _signatures(entries):
    return "\n".join(op + "(" + ",".join(p[0] for p in entry["inputs"]) + ")"
                     for op, entry in entries.items())


_EXACT = """Parentheses list the exact args keys.
All beta values are signed speeds divided by c, with magnitude below 1. Use the supplied constants
and field units. born_probability requires normalized amplitudes. qubit_weights normalizes weights.
For gravitational_time and gravitational_redshift use a stationary Schwarzschild exterior.
""" + _signatures(EXACT)
_NUMERICAL = "Numerical estimates. Deg means degrees, Rad means radians.\n" + _signatures(NUMERICAL)
WORKSHEETS = _EXACT + "\n" + _NUMERICAL
LIBRARY_SIGNATURES = ("Use lean_library for the following operations. " + _EXACT +
                      "\nUse python_library for the following operations. " + _NUMERICAL)

OPERATIONS.update({
    op: entry["description"] + ". args: " + ", ".join(
        f"{key} ({unit or 'dimensionless'}, {domain})" for key, _, unit, domain in entry["inputs"])
    for op, entry in LIBRARY.items()
})

ENVELOPE = """Choose ONE operation from the user's goal. When tools are available, call exactly one
matching tool with the following arguments and no other text. Otherwise emit only this JSON object
for the local tool dispatcher:
{"op":"operation name","title":"brief heading","args":{}}
Fill args according to the selected operation. Use precisely the field names and JSON types given.
Use the user's language. No markup. Respect negation, requested time and units. Use context only
as reference. Use a typed calculation when one is available. In particular, use a geometric operation for
measurements and a network for directed links. Use shadow for aligned cast shadows and eclipses.
Light rays are physical lines, never graph nodes. Only use sketch when no other operation covers the task. Use sketch for composite
drawings beyond one typed operation. Use compact single-line labels. Verify all values and endpoints. Never add example values.
"""
RULES = ENVELOPE + """
For network only set legend:true when a key is requested. In that case label every edge by type.
Otherwise leave plain links as two IDs. For decisions include choice in checks and supply a distinct
condition in the user's language on every exit. Keep captions in the same language as the
request, including short outcomes. Copy explicitly named outcomes exactly. Reuse the same
pair for a repeated traversal.
Blockage applies only to physical flow or circuits.
For network or flow, supply split and merge IDs in args when showing junctions. A split is one
shared ID with multiple outgoing neighbors. A merge needs two DISTINCT incoming neighbors.
Repeating the same approach after a retry does not create a merge.
Reuse those IDs on every branch. If render_relationships is available, call it once with the operation
object for these three operations. For shadow call render_shadow when available. For plane, attachments,
series, piecewise, interval, displacement, shares, inset or projection call render_geometry when available.
For chart, wave, square, rotary, vectors and secant call render_plot. For arithmetic call calculate.
For a linear proof or theorem translation use formalize_linear. Never supply proof code.
Use solve_science for amount, molarity, dilution, net_force, kinetic_energy, motion_1d, linear_equation
and series_dc. Respect field units. Never supply an unstated physical constant.
With native tools, for ONE specified ideal supply and only unnamed series resistors with known
resistances, prefer series_dc with the resistances in physical order. A requested schematic can
be drawn directly from these inputs. Without native tools or for any other circuit diagram use
the circuit operation.
Every numerical result must come from a tool. Copy given inputs and delegate computations. For a
requested diagram choose the corresponding rendering tool. Give it a topic title without measurements
or answers. Do not put calculations in free text, cards, labels or sketch commands. Use compose_board
for sequence, annotate, sketch and image. If a computation is unsupported or
missing data, state what is needed without guessing a result.
""" + LIBRARY_SIGNATURES + "\n" + "\n".join(
    f"{op}: {rule}" for op, rule in OPERATIONS.items() if op != "circuit" and op not in LIBRARY) + """
circuit: one ideal DC source. Supply exactly feed, branches, tail and optional volts in args.
All three arrays are mandatory, including both terminal arrays. Encode all topology in
these arrays alone. Never add parallel, connections, blocked or current direction fields.
Declare each part ONCE as an object with id (unique short string), label (plain name) and role
(positive, negative, wire, junction, lamp, resistor or switch). A switch must also have open
(boolean, true for broken contact, false for conducting). Only loads may include ohms. Use given
ratings only. Keep names free of readings and polarity signs. No separate maps or routes.
feed is a nonempty array starting with the positive terminal. tail is a nonempty array ending
with the negative terminal. Put any common wiring or switches in those arrays in current order.
branches is an array of nonempty arrays of parts between feed and tail. Use one array for series,
one per parallel branch from top to bottom, including open branches. Each needs its own lamp or
resistor. Keep devices in positive-to-negative order. Never repeat terminals or junctions inside
branches. For parallel wiring, end feed and begin tail with either the respective terminal or a
junction. Do not invent switches or loads. The renderer connects the parts and computes current.
""" + "\n" + BOARD_EXAMPLE + "\n" + BOARD_COPY

CARDS = """Draw mode. Use compose_cards for cards: summaries and lists. args: layout
(flow/map/table/spotlight/timeline/cycle/compare/recall), items (2–6 pairs [label,detail],
compare exactly two, cycle at least three), optional art and icons (one library ID per pair or "-")."""
ANSWER = """Chat mode. Use compose_reply for answer: explanation, question, discussion or insufficient information. args: answer (string),
optional expand (boolean). Use for non-numerical conversation only. For drawing requests use the most
precise operation above. A sketch may include a short explanation in its title."""


def system(art, *, chat=False, motion=False):
    extra = "\nmotion: only for a direct change of direction. args: motion up or down." if motion else ""
    return RULES + "\n" + (ANSWER if chat else CARDS) + extra + "\nLibrary IDs: " + " ".join(art)


def grammar(*, chat=False, motion=False, selected=None):
    names = list(selected) if selected else [*OPERATIONS, "answer" if chat else "cards"]
    if motion:
        names.append("motion")
    return (r'''root ::= "{\"op\":\"" operation "\",\"title\":" string ",\"args\":" object "}"
operation ::= ''' + ' | '.join(map(json.dumps, names)) + "\n" + JSON_GRAMMAR)


def compact_menu(chat, motion):
    """Keep one proposal for calculations. Larger contracts are loaded by exact operation ID."""
    from ..mcp_tools import CALCULATION_TOOLS, OPERATION_TOOLS

    direct = [op for op in OPERATIONS if OPERATION_TOOLS[op] in CALCULATION_TOOLS]
    deferred = [op for op in OPERATIONS if op not in direct]
    prompt = ENVELOPE + """For calculations, use only the original givens. Never supply an answer or
an unstated physical constant. For diagrams, proofs and other operations listed under DETAILS,
return ONLY {"op":"name"} to request the complete argument contract.
""" + LIBRARY_SIGNATURES + "\n" + "\n".join(
        op + ": " + OPERATIONS[op] for op in direct if op not in LIBRARY)
    direct.append("answer" if chat else "cards")
    prompt += "\n" + (ANSWER if chat else CARDS)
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
value ::= string | object | "[" (value ("," value)*)? "]" | number | "true" | "false"
number ::= "-"? ("0" | [1-9] [0-9]*) ("." [0-9]+)? ([eE] [+-]? [0-9]+)?
string ::= "\"" ([^\x00-\x1f\x22\x5c] | "\\" ["\\/bfnrt])* "\""
'''
