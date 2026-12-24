"""Independent annotation evidence bound to visible occurrences, never to word searches."""
from collections import Counter
from dataclasses import dataclass

from ..drawing.figures import passage
from ..drawing.graphics import GraphError
from ..lean import runtime as rules
from ..subjects.geometry import InvalidFigure
from .completeness import split_span_boundaries


FORMAT = """Independently solve this text annotation request. The unmarked lines contain
[ID,original fragment] pairs in reading order. Supplied words have separate IDs without positions.
Roles are an unordered vocabulary of possible bracket labels, never proof that a mark is correct.
Return exactly {"sources":[],"spans":[],"links":[],"owners":[],"gaps":[]} using arrays of strings
or rows of strings. Use [] for unused fields. Never omit a required mark or add unrelated ones.
sources: the original sentences being annotated, verbatim, in order, excluding surrounding
instruction delimiters. Keep punctuation and spaces. For a requested invented example copy the given lines.
spans: [role,firstID,lastID,exact text] per bracket. Use the matching role verbatim when applicable.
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
printed original. Return exactly {"source":"...", "word":"...", "beforeGap":"...",
"beforePrinted":"...", "direction":"...", "labels":[]}. Copy the source verbatim with its
punctuation, without adding the supplied word. Give the plain missing word. For beforeGap copy
the entire original sentence from the start up to the insertion point, omitting trailing spaces.
For beforePrinted copy the entire original sentence from the start up to, but excluding, the
printed word. Use "" for a prefix at the start. Keep all internal spaces. Identify the exact occurrence
even if the word repeats. Use direction "gap_to_original" for a link from the gap to the printed
word and "original_to_gap" for the reverse. Use "either" only for an undirected association.
Follow the order of linking, independent of the direction of copying. In labels, associate
each applicable role with its occurrence as [role,"printed"] or [role,"inserted"]. Use [] if no
labels are supplied or requested. Return null for ambiguous facts, additional relations, separate
versions or other requested marks."""
CLAIMS_ONLY = """Extract the requested size of the shared set of objects and the exact original
sentences to illustrate. Return {"count":integer,"claims":[{"source":string,"requestedTruth":boolean,
"quantifier":string,"state":string}]} with one claim for each original sentence in order.
Copy each source verbatim, including punctuation inside its delimiters. Do not add punctuation.
requestedTruth is the truth value that the USER WANTS FOR THE WHOLE SENTENCE including any negation.
Do not reverse a requested truth value because the sentence contains a negator. Use quantifier
all, none, some or notAll for the original statement and state on or off for the predicate in it.
Preserve the stated predicate even when the user wants a false statement. Do not solve for the
object counts. Return null if a required field is ambiguous."""
SCOPE = """
When marking negation scope, select the complete proposition governed by the negator, including
its quantifier and predicate, excluding the negator itself. Omit sentence-final punctuation."""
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
COPY_DIRECTION = """Which direction does the request give for the link? Return only
{"direction":"gap_to_original"} for a link from the supplied word to the printed one or
{"direction":"original_to_gap"} from the printed one to the supplied one. Use null when
unspecified. Follow the order of linking, independent of the direction of copying."""
LINKS_ONLY = """Return only {"links":[[tailID,headID,mode]]} for each requested connection using
the given fragment IDs. Preserve direction with mode "directed". For a directionless association
use "either". Include corresponding replacements even if their spelling or position has changed."""
RANGE_ONLY = """Return only {"span":[role,firstID,lastID,exact text]} for the given role.
Use the unmarked fragment IDs. Select the full requested constituent, including determiners and
modifiers for a complete phrase. For a single word exclude neighboring particles. If the role is
not requested or not a label for a requested endpoint, or the occurrence is unclear, return null."""
SOURCES_ONLY = """Identify only the exact source sentences that the user supplied to be annotated,
in order. Do not add punctuation, translate, correct or complete them. Return {"sources":["..."]}.
Use {"invented":true} only if the user requested a newly created example without supplying text."""
BOUNDARY = """Identify only the exact text to bracket for the indicated role, from the original request.
Copy the smallest complete requested unit verbatim, excluding unrelated particles and punctuation.
Return {"exact":"..."} or {"exact":null} when ambiguous."""


def _copy_overlay(args):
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
    parts = [copy if part is gap else part for part in overlay["parts"]]
    candidate = dict(args, lines=[dict(overlay, parts=parts)], spans=spans, pointers=[pointer])
    passage(candidate)
    return candidate


def prepare_copy(args):
    """Leave malformed or ambiguous operands for the normal component checks."""
    try:
        return _copy_overlay(args)
    except InvalidFigure:
        return None


def align_sources(args, originals, request):
    """Apply only an independently attested change of one terminal punctuation mark."""
    from copy import deepcopy
    from unicodedata import category

    if (not isinstance(originals, list) or len(originals) != len(args["lines"])
            or not all(isinstance(s, str) and s.strip() and s in request for s in originals)):
        return None
    candidate = deepcopy(args)
    for line, expected in zip(candidate["lines"], originals):
        old = line["source"]
        if old == expected:
            continue
        end = line["parts"][-1]
        if "text" not in end:
            return None
        if old[:-1] == expected and category(old[-1]).startswith("P") and end["text"].endswith(old[-1]):
            if end["text"] == old[-1]:
                line["parts"].pop()
            else:
                end["text"] = end["text"][:-1]
        elif expected[:-1] == old and category(expected[-1]).startswith("P"):
            end["text"] += expected[-1]
        else:
            return None
        line["source"] = expected
    try:
        passage({k: v for k, v in candidate.items() if k != "example"})
    except InvalidFigure:
        return None
    return candidate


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


def copy_evidence(data, args, ids):
    """Translate exact source prefixes into occurrences without disclosing proposed IDs."""
    if (not isinstance(data, dict)
            or data.keys() != {"source", "word", "beforeGap", "beforePrinted", "direction", "labels"}
            or not all(isinstance(data[k], str) for k in data if k != "labels")
            or not isinstance(data["labels"], list) or len(data["labels"]) > 10):
        raise ValueError
    directions = {"gap_to_original": "inserted", "original_to_gap": "printed", "either": "either"}
    if data["direction"] not in directions:
        raise ValueError
    line, word = args["lines"][0], data["word"]
    if line["source"] != data["source"] or not word:
        raise GraphError("The restored sentence must preserve the exact original source.")
    parsed = passage(args)
    opaque = {key: ref for ref, key in ids.items()}
    keys = [opaque[key] for i, key in enumerate(parsed.ids) if i not in parsed.insertions]
    tokens = [token for i, token in enumerate(parsed.tokens) if i not in parsed.insertions]
    inserted = next(opaque[p["id"]] for p in line["parts"] if "insert" in p)
    boundaries = {"".join(tokens[:i]).rstrip(): i for i in range(len(keys)+1)}
    gap = boundaries.get(data["beforeGap"].rstrip())
    original = boundaries.get(data["beforePrinted"].rstrip())
    if (gap is None or original is None or original >= len(keys)
            or tokens[original].strip() != word):
        raise GraphError("The gap or printed word does not match an exact source boundary.")
    printed = keys[original]
    left = keys[gap-1] if gap else "^"
    right = keys[gap] if gap < len(keys) else "$"
    spans = []
    for label in data["labels"]:
        if (not isinstance(label, list) or len(label) != 2 or not isinstance(label[0], str)
                or label[1] not in ("inserted", "printed")):
            raise ValueError
        key, exact = (inserted, "["+word+"]") if label[1] == "inserted" else (printed, word)
        spans.append([label[0], key, key, exact])
    return dict(sources=[data["source"]], spans=spans,
                copies=[[inserted, word, left, right, printed, directions[data["direction"]]]])


def check_example(data, example):
    """Check the truth of each complete sentence separately from its quantifier."""
    if (not isinstance(data, dict) or data.keys() != {"count", "claims"}
            or type(data["count"]) is not int or not isinstance(data["claims"], list)
            or len(data["claims"]) != len(example["claims"])):
        raise ValueError
    sources = []
    for row, claim in zip(data["claims"], example["claims"]):
        if (not isinstance(row, dict) or row.keys() != {"source", "quantifier", "state", "requestedTruth"}
                or type(row["requestedTruth"]) is not bool
                or not all(isinstance(row[k], str) for k in ("source", "quantifier", "state"))):
            raise ValueError
        if not rules.relation(data["count"], row["quantifier"], row["state"], row["requestedTruth"],
                              example["count"], claim["rule"], claim["state"], claim["truth"]):
            raise GraphError("The set size, quantifier, state or truth value differs from the requested example.")
        sources.append(row["source"])
    return sources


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
                fragments.append([ref, part["text"]])
            else:
                continue
            ids[ref] = part["id"]
        lines.append(dict(source=line["source"], fragments=fragments))
    roles = sorted({s["label"] for s in args["spans"]})
    return dict(request=source, lines=lines, supplied=supplied, roles=roles), ids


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

    def disputed(self, args):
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
                if (a, b) == (x, y) and expected in text:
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
        """Only a unique substring at unchanged endpoints can be rechecked and split."""
        actual = _ranges(args)
        role, start, end, text = next(iter(Counter(self.spans) - Counter(actual)))
        old = next(iter(Counter(actual) - Counter(self.spans)))
        if old[3].find(text) != old[3].rfind(text):
            return None
        spans = list(args["spans"])
        index = actual.index(old)
        spans[index] = dict(spans[index], exact=text)
        candidate = dict(args, spans=spans)
        split_span_boundaries(candidate)
        if candidate["lines"] is args["lines"]:
            return None
        self.check(candidate)
        if confirm(role) == {"exact": text}:
            return candidate

    def check(self, args):
        try:
            parsed = passage({k: v for k, v in args.items() if k != "example"})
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


def _ranges(args):
    inserts = {p["id"]: p["insert"] for line in args["lines"] for p in line["parts"] if "insert" in p}
    result = []
    for span in args["spans"]:
        a, b, text = span["start"], span.get("end", span["start"]), span["exact"]
        if a == b and inserts.get(a) == text:
            text = "[" + text + "]"
        result.append((span["label"], a, b, text))
    return result
