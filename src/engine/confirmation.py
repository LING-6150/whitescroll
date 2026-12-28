"""Confirm model-derived facts without disclosing proposed answers to the reader."""
import json
from collections import Counter
from copy import deepcopy
from itertools import combinations
from unicodedata import decimal

from ..drawing.graphics import GraphError
from ..lean import guards


def decimal_literals(text):
    """Lex decimal literals for provenance only. Never infer a task or an operation."""
    token = ""
    for i, c in enumerate(text):
        if c.isdecimal():
            token += str(decimal(c))
        elif c in ".．٫" and token and "." not in token and text[i+1:i+2].isdecimal():
            token += "."
        elif token:
            yield token
            token = ""
    if token:
        yield token


def supplied_literals(source, fields, *, require_all=False):
    """Dispute additions and, for direct replies, omissions. A reader decides their meaning."""
    supplied = sorted(set(decimal_literals(source)))
    displayed = sorted({n for field in fields if isinstance(field, str) for n in decimal_literals(field)})
    return guards.same_rows(displayed, supplied) if require_all else guards.selection(supplied, displayed)


def _rows(values):
    # Typed rows keep direction, position, multiplicity and literal boundaries.
    # An adapter must include an ordinal when row order is meaningful.
    return [json.dumps(row, ensure_ascii=False, allow_nan=False, sort_keys=True,
                       separators=(",", ":")) for row in values]


def clean_context(document, excluded):
    """Remove writable draft occurrences without removing matching user data.

    Each typed path locates one subtree. An omitted array item leaves a null
    placeholder so later positions never shift. Map members disappear entirely.
    The original document remains local for comparison and merging.
    """
    paths = {tuple(path) for path in excluded}
    if () in paths or not isinstance(document, (dict, list)):
        raise GraphError("A repair needs a document and explicit field paths.")
    prefixes = {path[:i] for path in paths for i in range(len(path))}

    def project(value, path=()):
        if path in paths:
            return None
        if path in prefixes and isinstance(value, dict):
            return {key: project(child, (*path, key)) for key, child in value.items()
                    if (*path, key) not in paths}
        if path in prefixes and isinstance(value, list):
            return [project(child, (*path, i)) for i, child in enumerate(value)]
        return deepcopy(value)

    def inventory(value, path=(), *, output=False):
        # Include container type and list length when we have to descend.
        # All other branches are kept as exact values, including empty ones.
        if path in paths or path not in prefixes or not isinstance(value, (dict, list)):
            yield path, ("value", value)
            return
        array = isinstance(value, list)
        yield path, ("array", len(value)) if array else ("object",)
        for key, child in (enumerate(value) if array else value.items()):
            sub = (*path, key)
            if output and array and sub in paths and child is None:
                continue
            yield from inventory(child, sub, output=output)

    projected = project(document)
    source = dict(inventory(document))
    hidden = [key for key in source if key in paths]
    kept = [key for key in source if key not in paths]
    shown = dict(inventory(projected, output=True))
    if not guards.clean_context(_rows(source), _rows(hidden), _rows(kept), _rows(shown),
                                _rows(source[k] for k in kept), _rows(shown.values())):
        raise GraphError("The repair context retained a disputed value or changed protected data.")
    return projected


def agree(before, after, requested, witness, projected):
    """Compare two available readings with an unchanged projection."""
    return guards.confirmation(*map(_rows, (before, after, requested, witness, projected)))


def same_facts(expected, observed):
    """Compare distinct typed facts, allowing only row order to differ."""
    return guards.same_rows(_rows(observed), _rows(expected))


def same_counts(expected, observed):
    """Bind each distinct typed row to its multiplicity before Lean compares the sets."""
    def counts(rows):
        return Counter(_rows(rows)).items()

    return same_facts(counts(expected), counts(observed))


def selected_facts(confirmed, observed):
    """A repeated declaration must match an existing fact and occur at most once."""
    return guards.selection(_rows(confirmed), _rows(observed))


def confirmed_subset(candidates, optional, requested, witness):
    """Keep candidate order. Only omit eligible keys absent from both readings."""
    rows = list(candidates)
    proposed, allowed, first, second = map(_rows,(rows,optional,requested,witness))
    chosen = set(first)
    kept = [key for key in proposed if key in chosen]
    omitted = [key for key in proposed if key not in chosen]
    if not guards.confirmed_subset(proposed,allowed,omitted,first,second,kept):
        raise GraphError("The independent readings do not confirm the proposed subset.")
    return [row for key,row in zip(proposed,rows) if key in chosen]


def _caption_groups(items, claims, categories):
    """Project equality relations on occurrence IDs, independent of reader order."""
    sources = {item["id"]:item.get("line") for item in items}
    roles = [(row["id"],guards.category_key(row)) for row in categories]

    def pairs(rows):
        return [(i,j) for (i,a),(j,b) in combinations(sorted(rows),2) if a == b]

    related = pairs(roles)
    local = [(i,j) for i,j in related if sources.get(i) == sources.get(j)]
    return guards.caption_groups(_rows(sources), _rows(i for i,_ in roles),
                                 _rows(pairs(claims)), _rows(related), _rows(local))


def annotation_spans(plain, quotations):
    """Bind marks to Unicode intervals. A speaker attribution owns its opening."""
    def position(r):
        return r.line, r.start, r.stop

    def keys(marks):
        return _rows((name, *position(r)) for name, r in marks)

    spans = list(dict.fromkeys(plain + quotations))
    if not guards.annotation_cover(
            keys(plain), keys(quotations), _rows((r.line, r.start) for _, r in quotations),
            _rows(position(r) for name, r in plain if (name, r) not in quotations),
            _rows(position(r) for _, r in quotations), keys(spans)):
        raise GraphError("Supply distinct text marks with one consistent caption and speaker per quotation.")
    return spans


def confirm_subjects(subjects, read, evidence, *, lines=None, classify=None):
    """Bind each visible name to its own occurrence, including repeated names."""
    items = [dict(row, id=i) for i, row in enumerate(subjects, 1)]
    if not items:
        return
    # Keep the proposed assignments private. A reviewer sees the subjects
    # and an unordered vocabulary without counts, pairings or draft order.
    claims = [(row["id"], row.pop("shown")) for row in items]
    names = sorted({name for _, name in claims})
    context = dict(subjects=items, names=names)
    if lines is not None:
        context["lines"] = lines
    before = _rows([context])
    shared = lines is not None and len(names) < len(items)
    reviews = read(context, shared).get("assessments", [])
    # Shape-only marks have no caption to classify. They still need a
    # one-to-one owner and a confirmed display decision at the call site.
    bare = {r["id"] for r in reviews if r.get("showLabel") is False}
    if bare:
        if lines is None or not guards.permutation(_rows(i for i,_ in claims),
                                                    _rows(r["id"] for r in reviews)):
            raise GraphError("Only an explicitly reviewed text mark may omit its caption.")
        items = [row for row in items if row["id"] not in bare]
        claims = [(i,name) for i,name in claims if i not in bare]
    captions = [r for r in reviews if r["id"] not in bare]
    expected = _rows(claims)
    returned = _rows((row["id"], row["shown"]) for row in captions)
    verdicts = [row["verdict"] for row in captions]
    if not guards.reviewed(before, _rows([context]), expected, returned, verdicts):
        counts = Counter(verdicts)
        raise GraphError("Could not confirm every occurrence and its assigned name "
                         f"({len(claims)} expected, {len(reviews)} reviewed, "
                         f"{counts['mismatch']} mismatched, {counts['unclear']} unclear).")
    if lines is not None and (not guards.distinct([name for _,name in claims])
                              or not guards.distinct([row["marked"] for row in items])):
        # Check both merging different senses and splitting equivalent ones.
        # A separate reader groups occurrences without seeing any captions or
        # verdicts. Never decide equivalence by comparing free-form explanations.
        if classify is None:
            raise GraphError("Repeated text labels need an independent classification.")
        # Excluding bare marks may leave a gap in the visible IDs.
        visible = [dict(item,id=i) for i,item in enumerate(items,1)]
        names = [(i,name) for i,(_,name) in enumerate(claims,1)]
        categories = classify(deepcopy(dict(subjects=visible, lines=lines))).get("categories", [])
        if not _caption_groups(visible, names, categories):
            raise GraphError("The independently classified occurrences disagree with the repeated labels.")
        if evidence is not None:
            keys = list(map(guards.category_key, categories))
            evidence["roleGroups"] = len(set(keys))
            evidence["vocabulary"] = keys[0][0]
    if evidence is not None:
        evidence["subjects"] = len(items)
    return reviews


def confirm_display(subject, draft, reading, *, protected, choices, reread, revise, evidence):
    """Only change display choices. Bind every reading to the same ordered inputs."""
    original = _rows(protected(draft))

    def requested(data):
        if not guards.confirmation(original, _rows(protected(data)), [], [], []):
            raise GraphError(f"The inputs for {subject} differ from the request.")
        return choices(data)

    wanted = requested(reading)
    return confirm(subject, draft, wanted, project=choices, protected=protected,
                   reread=lambda: requested(reread()), revise=lambda d: revise(d, wanted),
                   evidence=evidence)


def confirm_defaults(subject, draft, reading, *, collection, identity, defaults, display,
                     reread, evidence):
    """Bind optional display fields to a unique, ordered identity in each reading.

    Both readers must request the default before an extra decoration can be
    removed. Repeated identities have no unique owner, so freeze their entire
    rows. Reordering whole rows never changes their meaning.
    """
    def indexed(data):
        rows = data[collection]
        return zip(_rows(row[identity] for row in rows), rows)

    counts = Counter(k for k,_ in indexed(reading))
    optional = {(k, field) for k,row in indexed(reading)
                for field, value in defaults.items() if counts[k] == 1 and row[field] == value}

    def protected(data):
        return sorted(_rows({f:v for f,v in row.items() if (k,f) not in optional}
                            for k,row in indexed(data)))

    def choices(data):
        return [[display, data[display]],
                *[[k, f, row[f]] for k,row in indexed(data)
                  for f in defaults if (k,f) in optional]]

    def revise(data, values):
        data[display] = values[0][1]
        for k,row in indexed(data):
            for f,value in defaults.items():
                if (k,f) in optional:
                    row[f] = value
        return data

    return confirm_display(subject, draft, reading, protected=protected, choices=choices,
                           reread=reread, revise=revise, evidence=evidence)


def confirm(subject, draft, requested, *, project, protected, reread, revise, evidence=None):
    """Permit one scoped change only after a fresh, independent reading agrees.

    Callers bind both readings to the same original request. Neither a disagreement
    nor a failed projection can trigger a weaker comparison or a second edit.
    """
    before = _rows(protected(draft))
    wanted = _rows(requested)
    observed = _rows(project(draft))
    changed = sorted(observed) != sorted(wanted)
    if changed:
        witness = _rows(reread())
        if not guards.confirmation(before, before, wanted, witness, wanted):
            raise GraphError(f"Independent readings disagree on {subject}.")
        result = revise(deepcopy(draft))
        observed = _rows(project(result))
    else:
        result, witness = draft, observed
    if not guards.confirmation(before, _rows(protected(result)), wanted, witness, observed):
        raise GraphError(f"Could not confirm {subject} without changing protected inputs.")
    if evidence is not None:
        evidence.setdefault("confirmations", []).append(
            dict(subject=subject, facts=len(wanted), readings=1+int(changed), revised=changed))
    return result
