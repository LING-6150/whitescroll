"""Review directed edges before any conversion to a set or adjacency map."""
from collections import defaultdict
from dataclasses import dataclass
from itertools import combinations
import json

from ..lean import runtime as rules


def _mix(word):
    word = ((word ^ (word >> 16)) * 0x7feb352d) & 0xffffffff
    word = ((word ^ (word >> 15)) * 0x846ca68b) & 0xffffffff
    return word ^ (word >> 16)


def label_hash(label):
    """Match web/board/edits.js simHash({'text.label': label}), including non-BMP text."""
    votes = [0] * 64
    chars = ["", *label, ""]
    for i in range(2, len(chars)):
        feature = json.dumps(["text.label", *chars[i-2:i+1]], ensure_ascii=False, separators=(",", ":"))
        a, b = 2166136261, 5381
        units = feature.encode("utf-16-le")
        for lo, hi in zip(units[::2], units[1::2]):
            code = lo + (hi << 8)
            a = ((a ^ code) * 16777619) & 0xffffffff
            b = ((b * 33) ^ code) & 0xffffffff
        bits = _mix(a) | (_mix(b) << 32)
        for j in range(64):
            votes[j] += 1 if bits & (1 << j) else -1
    # The inspector presents the least significant nibble first.
    return f"{sum(1 << j for j, n in enumerate(votes) if n > 0):016x}"[::-1]


def condition_key(label):
    # Normalize comparison keys only. Keep the submitted caption and its fingerprint verbatim.
    return label.strip().casefold()


@dataclass
class Review:
    duplicates: list
    decisions: dict
    valid: set
    missing: list
    repeated: list
    nearest: list

    def summary(self):
        return dict(duplicatePairs=self.duplicates, missingConditions=self.missing,
                    repeatedConditions=self.repeated, closestLabels=self.nearest)


def review(rows, checks, *, measure=False):
    """Rows are (source, target, caption) in input order. Diagnostics use zero-based indices."""
    result = Review([], {}, set(), [], [], [])
    pairs = [(a, b) for a, b, _ in rows]
    unique = rules.unique_pairs(pairs)
    first, exits = {}, defaultdict(list)
    for i, pair in enumerate(pairs):
        if not unique and pair in first:
            result.duplicates.append([first[pair], i])
        else:
            first[pair] = i
            exits[pair[0]].append(i)
    hashes = {}

    def closest(indices):
        named = [i for i in indices if rows[i][2].strip()]
        if not measure or len(named) < 2:
            return
        for i in named:
            if i not in hashes:
                hashes[i] = int(label_hash(rows[i][2]), 16)
        distance, a, b = min(((hashes[i] ^ hashes[j]).bit_count(), i, j)
                             for i, j in combinations(named, 2))
        result.nearest.append(dict(edges=[a, b], bits=distance, identical=rows[a][2] == rows[b][2]))

    for pair in result.duplicates:
        closest(pair)
    if "choice" not in checks and "retry" not in checks:
        for indices in exits.values():
            closest(indices)
        return result
    # A retry needs both a return and an escape. Other forks can be unlabelled
    # parallel branches and must not be selected for a condition repair.
    if "retry" in checks:
        nodes = list(dict.fromkeys(x for pair in pairs for x in pair))
        reach = rules.closure(nodes, first)
    for source, indices in exits.items():
        if len(indices) < 2:
            continue
        if "retry" in checks and len({(rows[i][1], source) in reach for i in indices}) < 2:
            continue
        result.decisions[source] = indices
        labels = {i: condition_key(rows[i][2]) for i in indices}
        if rules.condition_labels(list(labels.values())):
            result.valid.add(source)
        else:
            seen = {}
            for i, label in labels.items():
                if not label:
                    result.missing.append(i)
                elif label in seen:
                    result.repeated.append([seen[label], i])
                else:
                    seen[label] = i
        # Similarity is advisory. Even distance zero cannot certify equality.
        closest(indices)
    return result


def draft_review(args, *, measure=False):
    """Inspect only bounded, typed proposals. Other errors belong to the schema validator."""
    from .graphics import MAX_EDGES, MAX_NODES
    links, checks, labels = args.get("links"), args.get("checks"), args.get("labels")
    if not (isinstance(links, list) and 1 <= len(links) <= MAX_EDGES and
            isinstance(labels, dict) and 1 <= len(labels) <= MAX_NODES and
            isinstance(checks, list) and all(isinstance(c, str) for c in checks)):
        return
    rows = []
    for link in links:
        if not (isinstance(link, list) and len(link) in (2, 3) and
                all(isinstance(k, str) and len(k) <= 32 and k in labels for k in link[:2])):
            return
        label = link[2] if len(link) == 3 else ""
        if not isinstance(label, str) or len(label) > 24:
            return
        rows.append((*link[:2], label))
    return review(rows, checks, measure=measure)
