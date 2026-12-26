"""Immutable source occurrences shared by annotations and their readers."""
from dataclasses import dataclass
from unicodedata import category

from ..lean import runtime as rules
from . import GraphError

# Up to two one-line explanations fit below the passage on a 400-unit canvas.
MAX_NOTES = 2


class MissingStart(GraphError):
    def __init__(self, item, choices):
        super().__init__("A repeated range requires its first character ID.")
        self.item, self.choices = item, choices


@dataclass(frozen=True, order=True)
class Range:
    line: int
    start: int
    stop: int

    def contains(self, other):
        return self.line == other.line and self.start <= other.start < other.stop <= self.stop


@dataclass(frozen=True)
class PassageText:
    lines: tuple[str, ...]

    def characters(self):
        return [[[f"c{i+1}", ch] for i, ch in enumerate(line) if not ch.isspace()]
                for line in self.lines]

    def runs(self):
        """Show unbroken source runs and their bounds, without guessing semantic units."""
        result = []
        for n,line in enumerate(self.lines,1):
            start = None
            for i,c in enumerate(line+" "):
                if c.isalnum() or category(c).startswith("M"):
                    if start is None:
                        start = i
                elif start is not None:
                    if i-start > 1:
                        result.append(dict(line=n, first=f"c{start+1}", last=f"c{i}", text=line[start:i]))
                    start = None
        return result

    def locate(self, item):
        if (not isinstance(item, dict) or item.keys() != {"line","exact","at"}
                or type(item["line"]) is not int or not isinstance(item["exact"],str)
                or not isinstance(item["at"],str)):
            raise GraphError("Supply a source line, exact text and its starting character ID.")
        line, exact, at = item["line"], item["exact"], item["at"]
        if not 1 <= line <= len(self.lines) or exact != exact.strip() or not exact:
            raise GraphError("Choose a visible range on one original line.")
        original = self.lines[line-1]
        if at:
            i = next((i for i in range(len(original)) if at == f"c{i+1}"), -1)
        else:
            i = original.find(exact)
            if i != original.rfind(exact):
                raise MissingStart(item, [f"c{n+1}" for n in range(len(original))
                                          if original.startswith(exact,n)])
        if i < 0 or not original.startswith(exact, i):
            raise GraphError("The identified character does not start the exact requested text.")
        return Range(line, i, i+len(exact))

    def text(self, r):
        return self.lines[r.line-1][r.start:r.stop]

    def location(self, r):
        return dict(line=r.line, exact=self.text(r), at=f"c{r.start+1}")

    def note_pairs(self, notes):
        """Resolve both ends of every explanation against the original passages."""
        if not isinstance(notes, list) or len(notes) > MAX_NOTES:
            raise GraphError(f"Supply at most {MAX_NOTES} written references.")
        pairs = []
        for note in notes:
            if not isinstance(note, dict) or note.keys() != {"term", "referent"}:
                raise GraphError("A written reference needs a term and its referent.")
            term, target = self.locate(note["term"]), self.locate(note["referent"])
            if not rules.separate(term.line, term.start, term.stop, target.line, target.start, target.stop):
                raise GraphError("The term and its referent must be separate occurrences.")
            if any(term == other for other, _ in pairs):
                raise GraphError("Explain each occurrence only once.")
            pairs.append((term, target))
        return tuple(pairs)
