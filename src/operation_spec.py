"""One versioned request language for local and hosted automatic whiteboard generation."""
import json

# The grammar controls the envelope. Semantic bounds are enforced by the same
# dispatcher for providers with and without constrained decoding.
OPERATIONS = {
    "flow": """physical network. args: routes (list of COMPLETE paths of short string IDs, same inlet
and outlet, including idle branches), labels (ID to displayed name), blocked (unavailable IDs NOW,
[] if all open), optional parallel (boolean). A closed component is an existing ID, never add a
node for a condition. Reuse IDs at junctions. Include all routes in physical order.""",
    "circuit": """one ideal DC source with parallel or series branches. Same fields as flow. Each route
goes from positive to negative terminal, with a separate ID per load or switch. Optional volts and
ohms (ID to positive resistance). ALWAYS specify loads (list of load IDs). Shared junctions
are allowed before splitting and after merging. Use this operation for current flow. Do not guess ratings.""",
    "network": """directed relationships. args: labels (ID to name), links (list of [fromID,toID]
or [fromID,toID,short condition]), checks (default []), optional layout horizontal/vertical/circular.
Use only relevant checks: split, merge, parallel (one common start AND one common end), return
(cycle), choice (distinct exit labels), retry (a decision with labeled exit and return edge).
Use ordered ONLY for a single continuous walk with every link labeled by consecutive leg number.
Keep checks empty for arbitrary associations. Preserve exact direction.""",
    "chart": """args: type bar/line/scatter, points as [x,y] pairs, optional xLabel, yLabel, color,
showValues. Copy measurements exactly.""",
    "wave": """args: function sin or cos, initial (numeric unit value at time zero), cycles (1–8
whole cycles over four seconds), optional chinese boolean. Determine starting value independently.""",
    "square": "args: domain [integer lower,integer upper] for a square function.",
    "rotary": "rotary position vectors. args: optional chinese boolean.",
    "secant": """quadratic or linear graph. args: coefficients [a,b,c] in descending powers,
anchor (x coordinate), samples (array of 1–4 x coordinates), tangent (boolean). Optional domain
[low,high] and names [anchorName,movingName] defaulting to A and B. Do not calculate y or slopes. Use for varying sample points and derivatives.""",
    "interval": """number line. args: lower, upper (numbers), includeLower, includeUpper (booleans).""",
    "series": """shared axes. args: lines as array of {name,points:[[x,y],...]}, one to three series
with increasing x. Optional units [xUnit,yUnit], intersection true to compute a crossing of two lines.""",
    "piecewise": """step function. args: segments array of [low,high,yValue,includeLow,includeHigh]
with boolean endpoint flags in increasing order. Verify to which interval each exact boundary belongs.
includeLow means equality at the LEFT endpoint. includeHigh means equality at the RIGHT endpoint.
If a continuous domain is specified, first copy it as domain [low,high,includeLow,includeHigh]. Optional units [xUnit,yUnit].""",
    "displacement": "vertical scale. args: start, changes (ordered list of signed offsets), optional unit.",
    "inset": "nested rectangles. args: width, height, margin (uniform inward offset), optional unit.",
    "shares": """aligned fraction bars. args: groups (array of [label,part,total]).""",
    "projection": """perpendicular to horizontal or vertical line. args: point [x,y], axis x or y
(the fixed coordinate of the line), value (number), optional name.""",
    "sequence": """time downward between two participants. args: actors [name,name],
messages array of [sender index 0 or 1,short message] in time order.""",
    "annotate": """annotate original text. args: tokens (array of exact fragments, including spaces
and punctuation), spans (array of [first token index,last token index inclusive,role label]),
pointers (array of [source token index,destination token index]). Index tokens directly starting at zero.
Put any spaces INSIDE adjacent fragments. Use short labels. For nested spans put inner spans first.
Link the exact words requested independently of bracketed phrases. Keep repeated words
as distinct tokens. Split at every boundary. Preserve the text in order, use nested spans if needed.""",
    "sketch": """general spatial drawing. args: commands array of single strings on a 900x400 canvas,
y downward, integers. Draw real geometry and short labels. Allowed commands:
line COLOR x y x y ... | arrow COLOR x y x y | box COLOR left top width height | circle COLOR cx cy radius
text COLOR cx cy content | vector COLOR x y length bearing | icon NAME cx cy size id
link COLOR fromID toID | label COLOR ownerID cx cy text. Icon IDs short lowercase. Colors ink, blue,
green, orange, red, purple. Use explicit links for icons. No empty frames as substitutes for content.""",
    "image": "explicit request for a pictorial illustration or photo. args: {}.",
}

RULES = """Choose ONE operation from the user's goal and return only this compact JSON object:
{"op":"operation name","title":"brief heading","args":{}}
Fill args according to the selected operation. Use precisely the field names and JSON types given.
Use the user's language. No markup. Respect negation, requested time and units. Use context only
as reference. Use a typed calculation when one is available. In particular, use a geometric operation for
measurements and a network for directed links. Only use sketch when no other operation covers the task. Use sketch for composite
drawings beyond one typed operation. Use compact single-line labels. Verify all values and endpoints. Never add example values.
""" + "\n".join(f"{op}: {rule}" for op, rule in OPERATIONS.items())

CARDS = """cards: summaries and lists even when the topic has relationships. args: layout
(flow/map/table/spotlight/timeline/cycle/compare/recall), items (2–6 pairs [label,detail],
compare exactly two, cycle at least three), optional art and icons (one library ID per pair or "-")."""
ANSWER = """answer: explanation, question, discussion or insufficient information. args: answer (string),
optional expand (boolean). Use this for ordinary conversation. For drawing requests use the most
precise operation above. A sketch may include a short explanation in its title."""


def system(art, *, chat=False, motion=False):
    extra = "\nmotion: only for a direct change of direction. args: motion up or down." if motion else ""
    return RULES + "\n" + (ANSWER if chat else CARDS) + extra + "\nLibrary IDs: " + " ".join(art)


def grammar(*, chat=False, motion=False):
    names = [*OPERATIONS, "answer" if chat else "cards"]
    if motion:
        names.append("motion")
    return (r'''root ::= "{\"op\":\"" operation "\",\"title\":" string ",\"args\":" object "}"
operation ::= ''' + ' | '.join(map(json.dumps, names)) + "\n" + JSON_GRAMMAR)


JSON_GRAMMAR = r'''object ::= "{" (field ("," field)*)? "}"
field ::= string ":" value
value ::= string | object | "[" (value ("," value)*)? "]" | number | "true" | "false"
number ::= "-"? ("0" | [1-9] [0-9]*) ("." [0-9]+)? ([eE] [+-]? [0-9]+)?
string ::= "\"" ([^\x00-\x1f\x22\x5c] | "\\" ["\\/bfnrt])* "\""
'''
