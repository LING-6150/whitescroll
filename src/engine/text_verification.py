"""Independent annotation evidence bound to visible occurrences, never to word searches."""
from collections import Counter
from dataclasses import dataclass
from unicodedata import category

from ..drawing.figures import passage
from ..drawing.graphics import GraphError
from ..lean import guards, runtime as rules
from ..subjects.geometry import InvalidFigure
from .completeness import Missing, split_span_boundaries


def marked_passage(args):
    """Project the text of a validated annotation. Its illustration has a separate contract."""
    return passage({k: v for k, v in args.items() if k != "example"} if "example" in args else args)


FORMAT = """Independently solve this text annotation request. The unmarked lines contain
[ID,original fragment] pairs in reading order. Supplied words have separate IDs without positions.
Roles are an unordered vocabulary of possible bracket labels, never proof that a mark is correct.
Return exactly {"sources":[],"spans":[],"links":[],"owners":[],"gaps":[]} using arrays of strings
or rows of strings. Copy every ID verbatim, including its letter prefix, as a JSON string.
Never use a numeric position. Use [] for unused fields. Never omit a required mark or add unrelated ones.
sources: the original sentences being annotated, verbatim, in order, excluding surrounding
instruction delimiters. Keep punctuation and spaces. For a requested invented example copy the given lines.
spans: [role,firstID,lastID,exact text] per bracket. Use the matching role verbatim when applicable.
Exclude separator whitespace before the first and after the last character of a bracket.
Preserve every internal space exactly as printed in the source.
Include labeled ranges illustrating the requested concepts, even when the user also asks to link them.
Identify the entire requested unit. Include determiners and modifiers for complete phrases.
When asked for a single lexical word, exclude adjacent particles or punctuation
unless part of the requested range. If only part of a fragment qualifies, give its ID and the exact
substring. When marking a lexical verb, exclude separate aspect particles even if they are
attached without a space and share the same ID. First and last IDs are inclusive and may coincide. For inserted words only, use [word].
links: [tailID,headID,"directed"] for each requested arrow. Use "either" ONLY for a directionless
association. Follow explicit direction. Link each corresponding occurrence across versions directly,
including replacements with different spelling. Account for every requested correspondence.
owners: [speakerID,exact speaker name,openingID] for each attributed quotation. Include nested
quotations. Choose the occurrence doing the speaking. Exclude reporting verbs. Include the entire
quoted range with both quotation marks in spans. Include the arrow from speaker to opening in links
for an attribution, unless explicitly directed otherwise.
gaps: [suppliedID,word,leftOriginalID,rightOriginalID,printedID] per insertion. Use ^ and $ for
line boundaries. Use "" for printedID only when no word is copied. Include any requested arrow
in links, independently of copy direction. Do not invent a bracket merely to show an insertion.
Return null for facts you cannot establish, including any missing occurrence."""
SINGLE_COPY = """Independently read the requested connection between one supplied word and its
printed original. Return a single "reading" containing source, delimiters, word, beforeGap,
beforePrinted, direction and labels. Copy source verbatim with its punctuation and internal
spaces, without adding the supplied word. In delimiters give the two outer quotation marks
together, excluded from source, or "" for an unquoted source. Give the plain missing word.
Copy the exact source prefixes up to the gap (beforeGap) and up to the original printed
occurrence (beforePrinted). Exclude the printed word from beforePrinted. Omit trailing spaces.
Use "" at the start. Keep all internal spaces. Decide where the arrowhead lands. The original
is the word already printed in the sentence. The gap is where a missing word is supplied.
If the arrow points back at the already printed word, use "gap_to_original". If it points at the
new insertion, use "original_to_gap". Use "either" only for an undirected association.
The act of copying does not determine arrow direction. In labels, associate
each applicable role with its occurrence as {"role":"...", "occurrence":"printed"} or
{"role":"...", "occurrence":"inserted"}. Use [] if no labels are supplied or requested.
Return {"reading":{"status":"unclear"}} for ambiguous facts, additional relations, separate
versions or other requested marks."""
COPY_PRINTED = """Locate only the original printed occurrence that the request connects to the
supplied word. Read the order of occurrences from source. Return {"beforePrinted":"..."} with the
entire verbatim prefix of source up to, but EXCLUDING, that occurrence. Keep all earlier occurrences
and internal spaces. Omit trailing spaces. Use "" at the start or null if ambiguous."""
COPY_GAP = """Locate only the requested insertion point in the original sentence. Return
{"beforeGap":"..."} containing the exact prefix of source ending immediately before the missing
word. Begin at the start of source. Keep the original internal spaces. Exclude the inserted word,
trailing spaces and all following words. Use "" for the start or null if uncertain."""
EXAMPLE_RANGES = """List the exact text explicitly requested for brackets in each sentence.
Return {"brackets":[[...]]} with one list of verbatim substrings per source line, in line order.
Use [] for a sentence to be displayed without brackets. Keep internal spaces. Showing or comparing
a sentence and illustrating its truth value do not by themselves request a bracket."""
EXAMPLE_MARKS = """Identify only the requested text brackets and arrows. Return
{"spans":[[role,firstID,lastID,exact text]],"links":[[tailID,headID,mode]]}. Use the given
IDs and applicable role names. Use mode "directed" or "either" for a directionless association.
For negation scope give the full proposition governed by the negator. Exclude the negator itself
and terminal punctuation. A shared illustration by itself requires no connections or extra
brackets. Use [] for absent marks."""
CLAIMS_ONLY = """Extract the shared set size and the original sentences to illustrate.
Return one JSON argument object with a single key "reading". For a determinate request its value
contains integer count and array claims, with one entry per original sentence in order. Each entry
has exactly source, delimiters, requestedTruth (JSON boolean), quantifier and state.
Copy each source verbatim, including punctuation inside its delimiters. In delimiters copy the two
outer quotation marks as one string, opening then closing. Exclude these from source. Use "" for
an unquoted source. Do not add punctuation.
requestedTruth is the truth value that the USER WANTS FOR THE WHOLE SENTENCE including any negation.
Do not reverse a requested truth value because the sentence contains a negator. Use quantifier
all, none, some or notAll for the original statement and state on or off for the predicate in it.
Preserve the stated predicate even when the user wants a false statement. Do not solve for the
object counts. If a required fact is ambiguous return {"reading":{"status":"unclear"}}."""
CLAIM_FIELD = {
    "count": "What total number of objects does the user ask to illustrate? Return an integer.",
    "quantifier": "Which quantifier governs the original statement? Use all, none, some or notAll.",
    "state": "Which predicate is stated, on or off? Keep the original predicate even if the statement is false.",
    "requestedTruth": ("Which truth value does the user explicitly want for this entire statement? "
                       "Return true or false. Negation is already part of the statement."),
}
SCOPE = """
This reading checks only the marks on the supplied sentences. Treat a quoted reference
to a word in a sentence as a location in that sentence. The illustrated set, its size,
states and truth values have a separate check and need no character IDs.
When marking negation scope, select the complete proposition governed by the negator, including
its quantifier and predicate, excluding the negator itself. Omit sentence-final punctuation.
Only include ranges the request explicitly asks to mark. Displaying a statement or illustrating
its truth value does not request a bracket. Unused role names must be ignored."""
COPY_FORMAT = """Independently analyze this request for a missing word linked to another occurrence.
Unmarked source fragments are [ID,text] pairs. Original IDs start with p. Supplied IDs start with i.
Return exactly {"sources":[],"spans":[],"copies":[]}. The sources array contains the verbatim original
sentences, in order, without any insertions. Include punctuation. Use spans: [] if no roles are given
and no bracket is requested. Include the applicable role labels for the printed and supplied words.
For brackets use [role,firstID,lastID,exact text] using the role vocabulary and [word]
for a supplied word. In copies give one row per requested connection:
[suppliedID,word,leftID,rightID,printedID,arrowTail].
Left and right are the immediately adjacent ORIGINAL fragments before and after the gap (^ or $ at line
boundaries). The printedID is the p ID of the same word already in the original sentence. Never use
the supplied ID there. arrowTail is "inserted" for an arrow from the supplied word to the original,
"printed" for the reverse, or "either" only if the user requests a directionless connection. Preserve
the stated order when linking one occurrence to another. Copying alone does not imply arrow direction.
Return null for missing or ambiguous facts or additional unrelated marks."""
COPY_DIRECTION = """Resolve only the link between two occurrences. Return a single reading with
evidence, tail and head. In evidence copy a continuous, literal excerpt from request containing the
link instruction. Do not translate, paraphrase, change case or add punctuation. Use "printed" for
the word already present in the original sentence and "inserted" for the new word at the gap.
For an instruction to link one occurrence to another, the first is the tail and the second is
the head. The arrowhead points at the destination. The act of copying does not determine direction.
Use {"reading":{"status":"unclear"}} only when the link direction cannot be established."""
LINKS_ONLY = """Return only {"links":[[tailID,headID,mode]]} for each requested connection using
the given fragment IDs. Preserve direction with mode "directed". For a directionless association
use "either". Include corresponding replacements even if their spelling or position has changed."""
RANGE_ONLY = """Return only {"span":[role,firstID,lastID,exact text]} for the given role.
Use the unmarked fragment IDs. Select the full requested constituent, including determiners and
modifiers for a complete phrase. For a single word exclude neighboring particles. If the role is
not requested or not a label for a requested endpoint, or the occurrence is unclear, return null."""
SOURCES_ONLY = """Submit exactly one field called reading. For provided passages use
{"reading":{"directive":"...","lines":[{"literal":"...","wrapped":true}]}}.
Never combine this with status at any level. A passage with arrows or marks remains
a text annotation. For uncertain passage boundaries use only reading with status unclear.
Separate the material being annotated from the instructions about it.
First give directive, the shortest verbatim action phrase telling what to mark.
Never include the passage or a reference to it in directive. Then give lines, one per
passage to display, in the original order. Keep consecutive sentences between the
same two outer delimiters together as one literal. Do not split at sentence endings.
First copy the entire literal. Inspect its two ends. Set wrapped true only if the FIRST and LAST
characters are enclosing punctuation for the entire literal. Text before a quotation, including
a speaker introduction, makes wrapped false unless the introduction itself is inside an outer pair.
Copy the outermost matched pair with all internal punctuation and quotations.
An opening quote and a sentence-final stop do not form a pair. Stop at the
matching closing delimiter even if another quoted
word follows. Copy the whole passage, even when asked to mark only one word in it.
Keep all punctuation and repeated spaces. Exclude introductory instructions, background,
and target words quoted separately in the instructions. For an unquoted passage use
wrapped false. Speaker introductions and nested speech belong together on ONE line.
Use status invented only for a requested new example with no supplied text. Use status unclear
if the complete source is uncertain."""
LINK_UNITS = """Read just the requested connection from the original instruction. Return
{"units":["...","..."]} with the two exact pieces of printed text that should touch the arrow.
Distinguish connecting individual words from connecting complete bracketed passages. Copy each
endpoint verbatim, in textual order. Return {"units":null} if there is no single clear pair."""
BOUNDARY = """Identify only the exact text to bracket for the indicated role, from the original request.
Copy the smallest complete requested unit verbatim, excluding unrelated particles and punctuation.
Return {"exact":"..."} or {"exact":null} when ambiguous."""


def validate_copy_link(args):
    """Check an isolated arrow reading without access to a board or a proposed direction."""
    data = _reading(args)
    if data == {"status": "unclear"}:
        return args
    if (data.keys() != {"evidence", "head", "tail"} or not isinstance(data["evidence"], str)
            or not data["evidence"].strip() or len(data["evidence"]) > 1024):
        raise GraphError("Give the exact instruction with the two arrow endpoints.")
    if (data["tail"], data["head"]) not in (("inserted", "printed"), ("printed", "inserted")):
        raise GraphError("Give distinct printed and inserted endpoints for the arrow.")
    return args


def copy_endpoints(data, request, inserted, printed):
    """Bind a disputed arrow to a verbatim instruction and the two verified occurrences."""
    validate_copy_link({"reading": data})
    if data == {"status": "unclear"}:
        raise GraphError("The direction between the inserted and printed words is unclear.")
    if data["evidence"] not in request:
        raise GraphError("The quoted arrow instruction does not match the request.")
    ids = {"inserted": inserted, "printed": printed}
    return ids[data["tail"]], ids[data["head"]]


def _compact_copy_line(line):
    """Only separator spacing can be implicit. Never change the source or internal text."""
    parts = line["parts"]
    if not any("insert" in p for p in parts):
        return line
    originals = [p for p in parts if "text" in p]
    if not originals or not all(isinstance(p["text"], str) and p["text"].strip() for p in originals):
        return line
    compact = []
    for part in parts:
        if "text" in part:
            value = part["text"]
            if part is not originals[0]:
                value = value.lstrip()
            if part is not originals[-1]:
                value = value.rstrip()
            part = dict(part, text=value)
        compact.append(part)
    return dict(line, parts=compact)


def _copy_overlay(args, *, compact=False):
    """Unify duplicate tokenizations of the same source while keeping each occurrence.

    This is a hosted draft only. The independent reader still has to confirm
    that a single line and one arrow are what the user requested.
    """
    lines = args["lines"]
    if (len(lines) not in (1, 2) or "example" in args or not isinstance(args.get("pointers"), list)
            or len(args["pointers"]) != 1 or not isinstance(args["pointers"][0], dict)
            or not isinstance(args.get("spans"), list) or len(args["spans"]) > 2
            or not all(isinstance(s, dict) and "speaker" not in s for s in args["spans"])):
        return None
    if not all(isinstance(line, dict) and isinstance(line.get("parts"), list)
               and 1 <= len(line["parts"]) <= 32 and line.get("source") == lines[0].get("source")
               and all(isinstance(p, dict) for p in line["parts"]) for line in lines):
        return None
    if compact:
        lines = [_compact_copy_line(line) for line in lines]
    inserts = [(line, p) for line in lines for p in line["parts"] if "insert" in p]
    if len(inserts) != 1 or not isinstance(inserts[0][1].get("id"), str):
        return None
    overlay, gap = inserts[0]
    original = [p for p in overlay["parts"] if p is not gap]
    aliases = {}
    if len(lines) == 2:
        base = next(line for line in lines if line is not overlay)
        # Both sides must reproduce exactly the same source fragments. Map
        # occurrences by position, never by looking up a repeated word.
        a = passage(dict(lines=[base], spans=[], pointers=[]), check_marks=False)
        b = passage(dict(lines=[dict(overlay, parts=original)], spans=[], pointers=[]), check_marks=False)
        if ([t.strip() for t in a.tokens] != [t.strip() for t in b.tokens]
                or len(a.ids) != len(base["parts"]) or len(b.ids) != len(original)):
            return None
        aliases = dict(zip(a.ids, b.ids))
        if gap.get("id") in aliases or any(aliases.get(k, k) != k for k in b.ids):
            return None

    def mapped(item, keys):
        return {k: aliases.get(v, v) if k in keys and isinstance(v, str) else v for k, v in item.items()}

    pointer = mapped(args["pointers"][0], ("from", "to"))
    tail, head = pointer.get("from"), pointer.get("to")
    if not all(isinstance(k, str) for k in (tail, head)) or gap.get("id") not in (tail, head):
        return None
    printed = head if tail == gap["id"] else tail
    match = [part for part in original if part.get("id") == printed]
    if len(match) != 1 or not isinstance(match[0].get("text"), str) or match[0]["text"].strip() != gap["insert"]:
        return None
    spans = [mapped(s, ("start", "end")) for s in args["spans"]]
    if any(s.get("start") not in (head, tail) or s.get("end", s["start"]) != s["start"] for s in spans):
        return None
    copy = mapped(gap, ("copyFrom",))
    if copy.get("copyFrom", printed) != printed:
        return None
    copy["copyFrom"] = printed
    if isinstance(copy.get("between"), list):
        copy["between"] = [aliases.get(k, k) if isinstance(k, str) else k for k in copy["between"]]
    # A missing ID has a unique structural replacement only at the declared
    # insertion position. Never override a different known source anchor.
    if all(isinstance(p.get("text"), str) and p["text"].strip() for p in original):
        boundary = ["^", *(p.get("id") for p in original), "$"]
        index = overlay["parts"].index(gap)
        adjacent = boundary[index:index+2]
        pair = copy.get("between")
        if "between" not in copy or (isinstance(pair, list) and len(pair) == 2
                and all(isinstance(k, str) and (k == neighbor or k not in boundary)
                        for k, neighbor in zip(pair, adjacent))):
            copy["between"] = adjacent
    parts = [copy if part is gap else part for part in overlay["parts"]]
    candidate = dict(args, lines=[dict(overlay, parts=parts)], spans=spans, pointers=[pointer])
    passage(candidate)
    return candidate


def prepare_copy(args):
    """Leave malformed or ambiguous operands for the normal component checks."""
    try:
        return _copy_overlay(args)
    except InvalidFigure:
        try:
            return _copy_overlay(args, compact=True)
        except InvalidFigure:
            return None


def source_literal(line):
    """Only the independent reader can declare external quotation boundaries."""
    raw = line["literal"]
    if line["wrapped"]:
        if len(raw) < 3 or not guards.passage_frame([raw[0]+raw[-1]], ["declared"]):
            raise GraphError("Include both enclosing marks in a wrapped passage.")
        source, pair = raw[1:-1], raw[0]+raw[-1]
        depth = 0
        for i, c in enumerate(source):
            if c not in pair:
                continue
            if 0 < i < len(source)-1 and guards.word_apostrophe(
                    [c], ["letter" if source[i-1].isalpha() else "other"],
                    ["letter" if source[i+1].isalpha() else "other"]):
                continue
            if c == pair[1]:
                depth -= 1
            elif c == pair[0]:
                depth += 1
            if depth < 0:
                raise GraphError("Stop at the matching closing delimiter of each passage.")
        if depth:
            raise GraphError("Unbalanced nested passage delimiters.")
    else:
        source, pair = raw, ""
    _literal(dict(source=source,delimiters=pair))
    return source, pair


def _enclosed_literal(row, request):
    """Recover omitted outer marks only for a declared, uniquely enclosed literal."""
    raw = row["literal"]
    if not row["wrapped"] or not raw or request.find(raw) != request.rfind(raw):
        return row
    start = request.find(raw)
    end = start + len(raw)
    if start < 1 or end >= len(request):
        return row
    # Do not promote arbitrary adjacent punctuation into delimiters. In
    # particular, a sentence-ending stop and a comma are not a matched pair.
    if not guards.passage_frame([request[start-1]+request[end]], ["adjacent"]):
        return row
    return dict(row, literal=request[start-1:end+1])


def enclosed_lines(lines, request):
    # A complete inner quotation may itself be the entire content.
    return [_enclosed_literal(row, request) for row in lines]


def source_lines(reading, request):
    """Bind the directive and ordered lines to disjoint excerpts of the original."""
    directive = reading["directive"]
    if not directive.strip() or directive not in request:
        raise GraphError("Identify the annotation instruction verbatim.")
    entries, outside, cursor = [], [], 0
    for row in enclosed_lines(reading["lines"], request):
        raw, pair = source_literal(row)
        line = _bound_source(raw, pair, request)
        literal = pair[0]+line+pair[1] if pair else line
        start = request.find(literal, cursor)
        if start < 0:
            raise GraphError("Keep the original order of the supplied passages.")
        outside.append(request[cursor:start])
        entries.append((line, pair))
        cursor = start+len(literal)
    if not any(directive in segment for segment in [*outside, request[cursor:]]):
        raise GraphError("Keep the annotation instruction outside the displayed passages.")
    return entries


def trim_passages(args, entries, request):
    """Drop surplus context only outside independently delimited, unique excerpts."""
    from copy import deepcopy
    from .occurrences import Range, slice_parts

    if len(entries) != len(args["lines"]) or any(
            "insert" in p for line in args["lines"] for p in line["parts"]):
        return None
    original = {p["id"]: p["text"] for line in args["lines"] for p in line["parts"]}
    used = set(original)
    candidate = deepcopy(args)
    for i,(line,(expected,pair)) in enumerate(zip(candidate["lines"],entries),1):
        old = line["source"]
        if old == expected:
            continue
        if (not pair or old not in request or request.count(pair[0]+expected+pair[1]) != 1
                or expected not in old or old.find(expected) != old.rfind(expected)):
            return None
        start = old.index(expected)
        line["parts"] = slice_parts(line, Range(i,start,start+len(expected)), used)
        used.update(p["id"] for p in line["parts"])
        line["source"] = expected
    kept = {p["id"]: p["text"] for line in candidate["lines"] for p in line["parts"]}
    for row in args["spans"] + args["pointers"]:
        for key in ("start","end","speaker","from","to"):
            if key in row and (row[key] not in kept or kept[row[key]] != original[row[key]]):
                return None
    marked_passage(candidate)
    return candidate


def _punctuation_edit(old, new):
    """Return a single bounded edit. Both surrounding strings must stay byte-for-byte equal."""
    start = 0
    while start < min(len(old),len(new)) and old[start] == new[start]:
        start += 1
    end, stop = len(old), len(new)
    while end > start and stop > start and old[end-1] == new[stop-1]:
        end -= 1
        stop -= 1
    removed, added = old[start:end], new[start:stop]
    if (not 1 <= max(len(removed),len(added)) <= 3 or
            any(category(c) != "Po" for c in removed+added) or
            not rules.anchored(old[:start], old[end:], new[:start], new[stop:])):
        return None
    return start, end, added


def align_sources(args, originals, request, delimiters=None):
    """Preserve words, marks and insertions across line and punctuation corrections."""
    from copy import deepcopy

    if (isinstance(originals,list) and len(originals)==1 and len(args["lines"])==2
            and isinstance(delimiters,list) and len(delimiters)==1
            and isinstance(delimiters[0],str) and len(delimiters[0])==2
            and "example" not in args):
        # A model may use separate rows for parts of one quoted passage.
        # The enclosing quote must be unique. Never join distinct excerpts.
        whole, pair = originals[0], delimiters[0]
        left, right = (row["source"] for row in args["lines"])
        parts = [p for row in args["lines"] for p in row["parts"]]
        if (not isinstance(whole,str)
                or request.count(pair[0]+whole+pair[1]) != 1
                or any("insert" in p for p in parts)
                or not rules.reflow(left,whole[len(left):len(whole)-len(right)],right,whole)):
            return None
        result = dict(args, lines=[dict(source=whole,parts=deepcopy(parts))])
        marked_passage(result)
        return result
    if (not isinstance(originals, list) or len(originals) != len(args["lines"])
            or not all(isinstance(s, str) and s.strip() and s in request for s in originals)):
        return None
    candidate = deepcopy(args)
    if delimiters is not None and (not isinstance(delimiters, list) or len(delimiters) != len(originals)
                                   or not all(isinstance(d, str) and len(d) in (0, 2) for d in delimiters)):
        return None
    used = {part["id"] for line in args["lines"] for part in line["parts"]}
    ids = (f"p{i}" for i in range(64) if f"p{i}" not in used)
    for index, (line, expected) in enumerate(zip(candidate["lines"], originals)):
        old = line["source"]
        if old == expected:
            continue
        edit = _punctuation_edit(old, expected)
        if not edit:
            return None
        start, end, added = edit
        pair = delimiters[index] if delimiters else ""
        # Internal changes, substitutions and runs need a unique delimited
        # original. A bare substring does not establish either boundary.
        if pair:
            literal = pair[0] + expected + pair[1]
            if (not guards.passage_frame([pair], ["declared"])
                    or request.count(literal) != 1 or old in request.replace(literal,"",1)):
                return None
        elif end != len(old) or end-start+len(added) != 1:
            return None
        cursor = 0
        for i, part in enumerate(line["parts"]):
            if "text" not in part or not part["text"].strip():
                continue
            word = part["text"].strip()
            while cursor < len(old) and old[cursor].isspace():
                cursor += 1
            if not old.startswith(word,cursor):
                return None
            stop = cursor+len(word)
            if cursor <= start <= end <= stop:
                if start == end and start in (cursor,stop):
                    # Keep a marked or copied word intact when adding a separator.
                    line["parts"].insert(i + int(start == stop), dict(id=next(ids),text=added))
                else:
                    offset = len(part["text"])-len(part["text"].lstrip())-cursor
                    updated = part["text"][:offset+start] + added + part["text"][offset+end:]
                    if updated.strip():
                        part["text"] = updated
                    else:
                        line["parts"].pop(i)
                break
            cursor = stop
        else:
            return None
        line["source"] = expected
    try:
        marked_passage(candidate)
    except InvalidFigure:
        return None
    return candidate


def linked_cells(args):
    """Identify a single link whose two endpoints each occupy an entire bracket."""
    if len(args["pointers"]) != 1 or len(args["lines"]) != 1 or "example" in args:
        return None
    parts = args["lines"][0]["parts"]
    if any("insert" in p for p in parts) or any("speaker" in s for s in args["spans"]):
        return None
    endpoints = set(args["pointers"][0].values())
    cells = [p for p in parts if p["id"] in endpoints]
    bracketed = {s["start"] for s in args["spans"] if s.get("end", s["start"]) == s["start"]}
    if len(cells) == 2 and endpoints <= bracketed:
        return cells


def align_link_units(args, cells, reading):
    """Split checked cells without moving either occurrence or changing any bracket text."""
    units = reading.get("units") if isinstance(reading, dict) and reading.keys() == {"units"} else None
    if (not isinstance(units, list) or len(units) != 2
            or not all(isinstance(unit, str) and unit and unit == unit.strip() for unit in units)):
        raise GraphError("Identify both exact words or phrases to connect.")
    line = args["lines"][0]
    ids = {p["id"] for p in line["parts"]}
    names = (f"u{i}" for i in range(64) if f"u{i}" not in ids)
    split = {}
    for cell, unit in zip(cells, units):
        token = cell["text"]
        if token.strip() == unit:
            continue
        start = token.find(unit)
        if start < 0 or start != token.rfind(unit):
            raise GraphError("The requested link does not identify a unique occurrence within its endpoint.")
        left, right = token[:start], token[start+len(unit):]
        parts = [dict(id=cell["id"], text=unit)]
        if left.strip():
            parts.insert(0, dict(id=next(names), text=left))
        else:
            parts[0]["text"] = left + unit
        if right.strip():
            parts.append(dict(id=next(names), text=right))
        else:
            parts[-1]["text"] += right
        split[cell["id"]] = parts
    if not split:
        return None
    spans = []
    for span in args["spans"]:
        a, b = span["start"], span.get("end", span["start"])
        adjusted = dict(span)
        if a in split:
            adjusted["start"] = split[a][0]["id"]
        if b in split:
            adjusted["end"] = split[b][-1]["id"]
        spans.append(adjusted)
    parts = [piece for p in line["parts"] for piece in split.get(p["id"], [p])]
    result = dict(args, lines=[dict(line, parts=parts)], spans=spans)
    passage(result)
    return result


def expand_copy(args):
    """Expand a single explicit copy and arrow into the normal named passage."""
    if not isinstance(args, dict) or args.keys() != {"copy"} or not isinstance(args["copy"], dict):
        raise GraphError("Use the single-copy form alone.")
    item = args["copy"]
    fields = {"source", "word", "beforeGap", "from", "to"}
    if item.keys() not in (fields, fields | {"beforePrinted"}):
        raise GraphError("Supply the exact source, copied word, gap prefix and both endpoints.")
    endpoints = item["from"], item["to"]
    if endpoints not in (("inserted", "printed"), ("printed", "inserted")):
        raise GraphError("Connect the inserted and printed occurrences in the requested order.")
    _literal(item)
    printed, gap = _copy_locations(item)
    source, word = item["source"], item["word"]
    # Prefixes fix the occurrences even when the same word occurs many times.
    # Keep each original separator exactly once, including at the gap.
    stop = printed + len(word)
    if gap == len(source.rstrip()):
        gap = len(source)
    if word != word.strip() or not (source[gap:printed].strip() or source[stop:gap].strip()):
        raise GraphError("Copy a whole visible word into a separate phrase.")
    if not source[:printed].strip():
        printed = 0
    if not source[stop:].strip():
        stop = len(source)
    cuts = sorted({0, printed, stop, gap, len(source)})
    parts, index = [], 0
    for left, right in zip(cuts, cuts[1:]):
        if left == printed:
            parts.append(dict(id="printed", text=source[left:right]))
        else:
            for pos in range(left, right, 24):
                parts.append(dict(id=f"p{len(parts)}", text=source[pos:min(pos+24, right)]))
        if right == gap:
            index = len(parts)
    anchors = [parts[index-1]["id"] if index else "^", parts[index]["id"] if index < len(parts) else "$"]
    parts.insert(index, dict(id="inserted", insert=word, copyFrom="printed", between=anchors))
    return dict(lines=[dict(source=source, parts=parts)], spans=[],
                pointers=[{"from": endpoints[0], "to": endpoints[1]}])


def single_copy(args):
    """Select the compact reader only for a single copy with endpoint labels."""
    if len(args["lines"]) != 1 or len(args["pointers"]) != 1:
        return False
    gaps = [p for p in args["lines"][0]["parts"] if "insert" in p]
    if len(gaps) != 1 or "copyFrom" not in gaps[0]:
        return False
    endpoints = {gaps[0]["id"], gaps[0]["copyFrom"]}
    return all(s["start"] in endpoints and s.get("end", s["start"]) == s["start"]
               and "speaker" not in s for s in args["spans"])


def trim_example_marks(args, marks):
    """Propose removing at most one surplus bracket and arrow on a shared illustration."""
    if marks.owners or marks.gaps or not marks.spans or any("speaker" in s for s in args["spans"]):
        return None
    ranges = _ranges(args)
    extra = Counter(ranges) - Counter(marks.spans)
    if extra.total() > 1 or Counter(marks.spans) - Counter(ranges):
        return None
    spans = [span for row, span in zip(ranges, args["spans"]) if row not in extra]
    remaining = list(args["pointers"])
    for tail, head, mode in sorted(marks.links, key=lambda row: row[2] == "either"):
        match = next((p for p in remaining
                      if rules.linked(p["from"], p["to"], tail, head, mode == "either")), None)
        if match is None:
            return None
        remaining.remove(match)
    if len(remaining) > 1 or not (extra or remaining):
        return None
    candidate = dict(args, spans=spans, pointers=[p for p in args["pointers"] if p not in remaining])
    if "requirements" in args:
        candidate["requirements"] = dict(args["requirements"])
        for key in ("spans", "pointers"):
            if key in candidate["requirements"]:
                candidate["requirements"][key] = len(candidate[key])
    marks.check(candidate)
    return candidate


def copy_source(data, request):
    if data == {"status": "unclear"}:
        raise GraphError("The missing word, its original occurrence or the arrow direction is unclear.")
    return _bound_source(data["source"], data["delimiters"], request)


def copy_evidence(data, args, ids, clarify=None):
    """Translate exact source prefixes into occurrences without disclosing proposed IDs."""
    validate_copy({"reading": data})
    if data == {"status": "unclear"}:
        raise GraphError("Cannot verify an ambiguous word copy.")
    line, word = args["lines"][0], data["word"]
    if (line["source"] != data["source"] or not word
            or not any(p.get("insert") == word for p in line["parts"])):
        raise GraphError("The restored sentence must preserve the exact original source.")
    parsed = passage(args)
    opaque = {key: ref for ref, key in ids.items()}
    keys = [opaque[key] for i, key in enumerate(parsed.ids) if i not in parsed.insertions]
    tokens = [token for i, token in enumerate(parsed.tokens) if i not in parsed.insertions]
    insertion, = (p for p in line["parts"] if "insert" in p)
    inserted = opaque[insertion["id"]]
    boundaries = {"".join(tokens[:i]).rstrip(): i for i in range(len(keys)+1)}
    gap = boundaries.get(data["beforeGap"].rstrip())
    original = boundaries.get(data["beforePrinted"].rstrip())
    proposed_gap, = parsed.insertions
    gap_ok = gap == proposed_gap
    original_ok = (original is not None and original < len(keys) and tokens[original].strip() == word
                   and ids[keys[original]] == insertion["copyFrom"])
    if not gap_ok or not original_ok:
        # One blind recheck may confirm a single disputed prefix. Never
        # propose a new position or accept a change to both occurrences.
        if clarify is None or (not gap_ok and not original_ok):
            raise GraphError("The gap or printed occurrence differs from the independent reading.")
        field = "beforePrinted" if gap_ok else "beforeGap"
        reply = clarify(field)
        if not isinstance(reply, dict) or reply.keys() != {field}:
            raise GraphError("Give only the requested original prefix.")
        return copy_evidence({**data, **reply}, args, ids)
    printed = keys[original]
    left = keys[gap-1] if gap else "^"
    right = keys[gap] if gap < len(keys) else "$"
    spans = []
    for label in data["labels"]:
        key, exact = (inserted, "["+word+"]") if label["occurrence"] == "inserted" else (printed, word)
        spans.append([label["role"], key, key, exact])
    return dict(sources=[data["source"]], spans=spans,
                copies=[[inserted, word, left, right, printed, COPY_DIRECTIONS[data["direction"]]]])


def _bound_source(sentence, delimiters, request):
    """Use only the delimiters declared by the reader to verify a complete literal."""
    if not isinstance(delimiters, str) or len(delimiters) not in (0, 2) or not sentence.strip():
        raise ValueError
    if delimiters:
        left, right = delimiters
        if not guards.passage_frame([delimiters], ["declared"]):
            raise GraphError("Use a matching pair of external delimiters.")
        if left + sentence + right in request:
            return sentence
        # Resolve only a unique terminal run at the two declared boundaries.
        stem = sentence
        while stem and category(stem[-1]) == "Po":
            stem = stem[:-1]
        prefix = left + stem
        start = request.find(prefix)
        if stem and start >= 0 and start == request.rfind(prefix):
            tail = request[start+len(prefix):start+len(prefix)+4]
            end = tail.find(right)
            if end >= 0 and _punctuation_edit(sentence, stem+tail[:end]):
                return stem+tail[:end]
    elif sentence in request:
        return sentence
    raise GraphError("The quoted statement does not match the supplied text and its delimiters.")


QUANTIFIERS = ("all", "none", "some", "notAll")
STATES = ("on", "off")


COPY_DIRECTIONS = {"gap_to_original": "inserted", "original_to_gap": "printed", "either": "either"}


def _reading(args):
    if not isinstance(args, dict) or args.keys() != {"reading"} or not isinstance(args["reading"], dict):
        raise GraphError("Supply exactly one structured reading.")
    return args["reading"]


def _literal(row):
    source, delimiters = row["source"], row.get("delimiters", "")
    if (not isinstance(source, str) or not source.strip() or len(source) > 256
            or not source.replace("\t", " ").isprintable() or not isinstance(delimiters, str)
            or len(delimiters) not in (0, 2) or not delimiters.isprintable()):
        raise GraphError("Supply the exact sentence and either zero or two delimiter characters.")


def _copy_locations(data):
    source, word = data["source"], data["word"]
    if not isinstance(word, str) or not word.strip() or not word.isprintable() or len(word) > 24:
        raise GraphError("Give a plain missing word.")
    prefix = data["beforeGap"]
    if not isinstance(prefix, str) or not source.startswith(prefix):
        raise GraphError("The gap prefix must be an exact initial part of the original sentence.")
    if "beforePrinted" in data:
        before = data["beforePrinted"]
        if not isinstance(before, str) or not source.startswith(before):
            raise GraphError("Supply the exact prefix before the printed occurrence.")
        suffix = source[len(before):].lstrip()
        if not suffix.startswith(word):
            raise GraphError("The printed word must follow its exact prefix.")
        printed = len(source) - len(suffix)
    else:
        # Only the compact planner may omit this field. Never choose the
        # first of several occurrences. The independent verifier always supplies it.
        printed = source.find(word)
        if printed < 0 or printed != source.rfind(word):
            raise GraphError("Identify one printed occurrence using beforePrinted.")
    return printed, len(prefix.rstrip())


def validate_copy(args):
    """Require literal prefixes and a direction independent of which word was copied."""
    data = _reading(args)
    if data == {"status": "unclear"}:
        return args
    if data.keys() != {"source", "delimiters", "word", "beforeGap", "beforePrinted", "direction", "labels"}:
        raise GraphError("Supply the sentence, delimiters, missing word, both prefixes, direction and labels.")
    _literal(data)
    _copy_locations(data)
    if not isinstance(data["direction"], str) or data["direction"] not in COPY_DIRECTIONS:
        raise GraphError("Give a supported arrow direction.")
    labels = data["labels"]
    if not isinstance(labels, list) or len(labels) > 10:
        raise GraphError("Supply at most ten labels for the printed and inserted words.")
    for label in labels:
        if (not isinstance(label, dict) or label.keys() != {"role", "occurrence"}
                or label["occurrence"] not in ("printed", "inserted")
                or not isinstance(label["role"], str) or not label["role"].strip()
                or len(label["role"]) > 18 or not label["role"].isprintable()):
            raise GraphError("Each label needs a role and a printed or inserted occurrence.")
    return args


def validate_claims(args):
    """Validate MCP and hosted readings identically, without coercing or rewriting operands."""
    data = _reading(args)
    if data == {"status": "unclear"}:
        return args
    if (data.keys() != {"count", "claims"}
            or type(data["count"]) is not int or not 1 <= data["count"] <= 8
            or not isinstance(data["claims"], list) or not 1 <= len(data["claims"]) <= 2):
        raise GraphError("A reading needs a set size from 1 to 8 and one or two statements.")
    for row in data["claims"]:
        if (not isinstance(row, dict)
                or row.keys() != {"source", "delimiters", "quantifier", "state", "requestedTruth"}
                or type(row["requestedTruth"]) is not bool or row["quantifier"] not in QUANTIFIERS
                or row["state"] not in STATES):
            raise GraphError("Each statement needs a quantifier, a state and a Boolean truth value.")
        _literal(row)
    return args


def check_example(data, example, request, clarify=None):
    """Check the truth of each complete sentence separately from its quantifier."""
    validate_claims({"reading": data})
    if data == {"status": "unclear"}:
        raise GraphError("The requested set size or the truth of a statement is unclear.")
    if len(data["claims"]) != len(example["claims"]):
        raise GraphError("The number of statements differs from the requested example.")
    sources, disputed = [], []
    if data["count"] != example["count"]:
        disputed.append(("count", None))
    for i, (row, claim) in enumerate(zip(data["claims"], example["claims"])):
        if not rules.relation(data["count"], row["quantifier"], row["state"], row["requestedTruth"],
                              example["count"], claim["rule"], claim["state"], claim["truth"]):
            for field, key in (("quantifier", "rule"), ("state", "state"), ("requestedTruth", "truth")):
                if row[field] != claim[key]:
                    disputed.append((field, i))
        sources.append(_bound_source(row["source"], row["delimiters"], request))
    if not disputed:
        return sources
    if len(disputed) != 1 or clarify is None:
        raise GraphError("The set size, quantifier, state or truth value differs from the requested example.")
    field, index = disputed[0]
    context = {} if index is None else dict(statement=sources[index], ordinal=index + 1)
    reply = clarify(field, context)
    if not isinstance(reply, dict) or reply.keys() != {field}:
        raise ValueError
    # Replace only the disputed field of the independent reading. Validate
    # types and agreement with the unchanged proposal again, without recursion into the model.
    if index is None:
        checked = dict(data, count=reply[field])
    else:
        rows = list(data["claims"])
        rows[index] = {**rows[index], field: reply[field]}
        checked = dict(data, claims=rows)
    return check_example(checked, example, request)


def reference(source, args):
    """Opaque occurrence IDs hide semantic part names, arrows and insertion positions."""
    lines, supplied, ids = [], {}, {}
    for line in args["lines"]:
        fragments = []
        for part in line["parts"]:
            if "insert" in part:
                ref = f"i{len(supplied)+1}"
                supplied[ref] = part["insert"]
            elif part["text"].strip():
                ref = f"p{len(ids)-len(supplied)+1}"
                # The full source carries all separators. A visible endpoint
                # excludes boundary whitespace, just as passage() requires.
                fragments.append([ref, part["text"].strip()])
            else:
                continue
            ids[ref] = part["id"]
        lines.append(dict(source=line["source"], fragments=fragments))
    roles = sorted({s["label"] for s in args["spans"]})
    return dict(request=source, lines=lines, supplied=supplied, roles=roles), ids


def unknown_occurrences(reading, ids):
    """Only unresolved references in an otherwise structured independent reading are writable."""
    gaps = Missing()
    if (not isinstance(reading, dict) or reading.keys() != {"sources", "spans", "links", "owners", "gaps"}
            or reading["gaps"] != []):
        return gaps
    for field, width, indices in (("spans", 4, (1, 2)), ("links", 3, (0, 1)), ("owners", 3, (0, 2))):
        rows = reading[field]
        if not isinstance(rows, list) or len(rows) > (4 if field == "links" else 10):
            return Missing()
        for i, row in enumerate(rows):
            if not isinstance(row, list) or len(row) != width:
                return Missing()
            for j in indices:
                if type(row[j]) not in (str, int):
                    return Missing()
                if row[j] not in ids:
                    gaps.add((field, i, j), dict(type="string", enum=list(ids),
                        description="Copy the exact fragment ID for this occurrence from the unmarked lines. "
                                    "Use the existing words, roles and direction. Return null if uncertain."))
    return gaps


@dataclass(frozen=True)
class Marks:
    spans: list
    links: list
    owners: list
    gaps: list

    @classmethod
    def parse(cls, data, args, ids, *, copies=False):
        if copies:
            data = _copy_rows(data)
        if not isinstance(data, dict) or data.keys() != {"sources", "spans", "links", "owners", "gaps"}:
            raise ValueError
        if data["sources"] != [line["source"] for line in args["lines"]]:
            raise GraphError("The annotated sentences differ from the independent reading of the original text.")

        def rows(key, size, limit):
            values = data[key]
            if not isinstance(values, list) or len(values) > limit:
                raise ValueError
            for row in values:
                if (not isinstance(row, list) or len(row) != size
                        or not all(isinstance(v, str) for v in row)):
                    raise ValueError
                yield row

        def part(key, boundary=None):
            if key == boundary:
                return key
            if key not in ids:
                raise GraphError("The independent reading identified a missing or unknown text occurrence.")
            return ids[key]

        spans = [(role, part(a), part(b), text) for role, a, b, text in rows("spans", 4, 10)]
        links = [(part(a), part(b), mode) for a, b, mode in rows("links", 3, 4)]
        owners = [(part(who), name, part(first)) for who, name, first in rows("owners", 3, 10)]
        gaps = [(part(i), word, part(a, "^"), part(b, "$"), part(copy, ""))
                for i, word, a, b, copy in rows("gaps", 5, 32)]
        if (not (spans or links) or any(mode not in ("directed", "either") for _, _, mode in links)
                or any(not role.strip() or not text.strip() for role, _, _, text in spans)):
            raise ValueError
        return cls(spans, links, owners, gaps)

    def quotations(self):
        """The older narrow repair needs a name and a complete, unambiguous quote."""
        rows = []
        for who, name, first in self.owners:
            texts = [text for _, a, _, text in self.spans if a == first]
            if len(texts) != 1 or not any((a, b) == (who, first) for a, b, _ in self.links):
                return None
            rows.append([name, texts[0], "speaker", "opening"])
        return {"quotes": rows}

    def quoted_range(self, args):
        """Check one omitted pair of delimiters at already linked speaker and opening IDs."""
        actual = _ranges(args)
        missing = Counter(self.spans) - Counter(actual)
        surplus = Counter(actual) - Counter(self.spans)
        if missing.total() != 1 or surplus.total() != 1:
            return None
        role, first, last, quoted = next(iter(missing))
        old = next(iter(surplus))
        if (role != old[0] or quoted[1:-1] != old[3]
                or not guards.passage_frame([quoted[0]+quoted[-1]], ["declared"])):
            return None
        owners = [(who, name) for who, name, opening in self.owners if opening == first]
        if len(owners) != 1:
            return None
        who, name = owners[0]
        positions = {p["id"]: i for line in args["lines"] for i, p in enumerate(line["parts"])}
        if positions[first] + 1 != positions[old[1]] or positions[last] - 1 != positions[old[2]]:
            return None
        spans = list(args["spans"])
        i = actual.index(old)
        if spans[i].get("speaker", who) != who:
            return None
        spans[i] = dict(spans[i], start=first, end=last, exact=quoted, speaker=who)
        candidate = dict(args, spans=spans)
        self.check(candidate)
        return candidate, quoted, name

    def disputed(self, args, *, split_link=False):
        """A single omitted arrow or one disputed role can be read again in isolation."""
        actual = _ranges(args)
        missing = Counter(self.spans) - Counter(actual)
        surplus = Counter(actual) - Counter(self.spans)
        if not missing and not surplus and len(self.links) + 1 == len(args["pointers"]):
            return "links", None
        if surplus.total() == 1 and missing.total() <= 1:
            role, a, b, text = next(iter(surplus))
            if sum(label == role for label, *_ in actual) != 1:
                return None
            if missing:
                other, x, y, expected = next(iter(missing))
                # Never arbitrate competing labels or two identical occurrences.
                if other != role or text == expected or not (text in expected or expected in text):
                    return None
                # An independently isolated link can leave a separator just
                # outside the bracket. Never drop words to settle this case.
                separator = split_link and all(category(c).startswith("P") or c.isspace()
                                               for c in text.replace(expected, "", 1))
                anchored = (not self.owners and (a == x or b == y)
                            and (separator or "example" in args and not args["pointers"]))
                if expected in text and ((a, b) == (x, y) or anchored):
                    return "boundary", role
            return "span", role
        return None

    def reversed_arrow(self, args):
        """Isolate a single reversed arrow without changing either occurrence."""
        if self.owners or len(self.links) != 1 or len(args["pointers"]) != 1:
            return None
        tail, head, mode = self.links[0]
        pointer = args["pointers"][0]
        if mode != "directed" or (pointer["from"], pointer["to"]) != (head, tail):
            return None
        fixed = dict(args, pointers=[{"from": tail, "to": head}])
        self.check(fixed)
        return fixed

    def narrow(self, args, confirm):
        """Require a unique substring, independently confirmed text and matching final IDs."""
        actual = _ranges(args)
        role, start, end, text = next(iter(Counter(self.spans) - Counter(actual)))
        old = next(iter(Counter(actual) - Counter(self.spans)))
        if old[3].find(text) != old[3].rfind(text):
            return None
        spans = list(args["spans"])
        index = actual.index(old)
        spans[index] = dict(spans[index], exact=text)
        candidate = dict(args, spans=spans)
        if "example" not in args and (start, end) != old[1:3]:
            # Only use already identified subranges. passage() and check()
            # still require the independent exact text at these occurrences.
            spans[index].update(start=start, end=end)
        else:
            split_span_boundaries(candidate)
            if candidate["lines"] is args["lines"]:
                return None
        self.check(candidate)
        if confirm(role) == {"exact": text}:
            return candidate

    def check(self, args):
        try:
            parsed = marked_passage(args)
        except InvalidFigure as exc:
            raise GraphError(str(exc)) from None
        actual = _ranges(args)
        if len(actual) != len(self.spans) or not all(
                rules.relation(*a, *b) for a, b in zip(sorted(actual), sorted(self.spans))):
            raise GraphError("The bracket roles, occurrences or exact text differ from the independent reading.")
        # Consume directed arrows first so a symmetric match cannot steal one.
        remaining = [(p["from"], p["to"]) for p in args["pointers"]]
        for tail, head, mode in sorted(self.links, key=lambda row: row[2] == "either"):
            match = next((pair for pair in remaining
                          if rules.linked(*pair, tail, head, mode == "either")), None)
            if match is None:
                raise GraphError("A text arrow has different endpoints or direction from the independent reading.")
            remaining.remove(match)
        if remaining:
            raise GraphError("The annotation includes an unrequested arrow.")
        self._check_owners(args, parsed)
        actual_gaps = [(p["id"], p["insert"], *p["between"], p.get("copyFrom", ""))
                       for line in args["lines"] for p in line["parts"] if "insert" in p]
        if len(actual_gaps) != len(self.gaps) or not all(
                rules.relation(i, word, (a, b), copy, j, text, (x, y), original)
                for (i, word, a, b, copy), (j, text, x, y, original)
                in zip(sorted(actual_gaps), sorted(self.gaps))):
            raise GraphError("The inserted word, its neighbors or its original occurrence differ.")
        return len(self.spans) + len(self.links) + len(self.gaps)

    def _check_owners(self, args, parsed):
        positions = {k: i for i, k in enumerate(parsed.ids)}
        declared = {(s["speaker"], s["start"]) for s in args["spans"] if "speaker" in s}
        if not declared <= {(who, first) for who, _, first in self.owners}:
            raise GraphError("The declared speaker differs from the independent attribution.")
        for who, name, first in self.owners:
            starts = [s for s in args["spans"] if s["start"] == first]
            incoming = [(a, b) for a, b in parsed.pairs if b == positions[first]]
            claims = sum(opening == first for _, _, opening in self.owners)
            if len(starts) != 1 or not rules.unique_owner(claims, len(incoming)):
                raise GraphError("Each quotation needs one speaker and one incoming arrow.")
            owner, start = positions[who], positions[first]
            end = positions[starts[0].get("end", first)]
            if (not rules.bracket(name, parsed.tokens[owner].strip(), owner not in parsed.insertions)
                    or not rules.attribution(owner, start, end, *incoming[0], owner not in parsed.insertions)):
                raise GraphError("Link the exact speaker occurrence to the opening of their own quotation.")


def _copy_rows(data):
    """Expand the requested arrow and its copy witness from one occurrence pair."""
    if not isinstance(data, dict) or data.keys() != {"sources", "spans", "copies"}:
        raise ValueError
    rows = data["copies"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 4:
        raise ValueError
    gaps, links = [], []
    for row in rows:
        if not isinstance(row, list) or len(row) != 6 or not all(isinstance(v, str) for v in row):
            raise ValueError
        inserted, word, left, right, printed, tail = row
        if tail not in ("inserted", "printed", "either") or not printed:
            raise ValueError
        a, b = (printed, inserted) if tail == "printed" else (inserted, printed)
        gaps.append([inserted, word, left, right, printed])
        links.append([a, b, "either" if tail == "either" else "directed"])
    return dict(sources=data["sources"], spans=data["spans"], links=links, gaps=gaps, owners=[])


def check_example_ranges(data, args):
    """Cross-check multiple brackets without giving the reader proposed labels or IDs."""
    if (not isinstance(data, dict) or data.keys() != {"brackets"} or not isinstance(data["brackets"], list)
            or len(data["brackets"]) != len(args["lines"])):
        raise GraphError("Give one bracket list per original sentence.")
    for line, wanted in zip(args["lines"], data["brackets"]):
        ids = {p["id"] for p in line["parts"]}
        actual = [s["exact"] for s in args["spans"] if s["start"] in ids]
        if (not isinstance(wanted, list) or not all(isinstance(s, str) for s in wanted)
                or Counter(wanted) != Counter(actual)):
            raise GraphError("The brackets differ from the requested ranges on this line.")


def _ranges(args):
    inserts = {p["id"]: p["insert"] for line in args["lines"] for p in line["parts"] if "insert" in p}
    result = []
    for span in args["spans"]:
        a, b, text = span["start"], span.get("end", span["start"]), span["exact"]
        if a == b and inserts.get(a) == text:
            text = "[" + text + "]"
        result.append((span["label"], a, b, text))
    return result
