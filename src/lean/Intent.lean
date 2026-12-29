import Lean.Data.Json

/- The model supplies witnesses as data. These definitions check agreement
   between those witnesses and the independently resolved board objects. -/
namespace Intent

structure Logic (A B : Type) where
  eq : A → A → B
  both : B → B → B
  either : B → B → B

variable {A B : Type}

def anchored (l : Logic A B) (left right before after : A) : B :=
  l.both (l.eq left before) (l.eq right after)

-- Inclusive ranges on a single line. Sharing just one endpoint is a
-- crossing unless one of the ranges contains the other.
def withinLine (l : Logic A B) (le : A → A → B) (lo first last hi : A) : B :=
  l.both (le lo first) (l.both (le first last) (le last hi))

-- A written reference binds two nonempty half-open ranges. Equal offsets
-- on distinct source lines are independent. Touching is allowed.
def separate (l : Logic A B) (lt le : A → A → B) (i a b j c d : A) : B :=
  l.both (l.both (lt a b) (lt c d))
    (l.either (l.either (lt i j) (lt j i)) (l.either (le b c) (le d a)))

-- The visible speaker can occupy several characters. Its complete range
-- must lie outside the utterance on the same original line.
def quotedBy (l : Logic A B) (lt le : A → A → B) (i a b j c d : A) : B :=
  l.both (l.eq i j) (separate l lt le i a b j c d)

def nested (l : Logic A B) (le : A → A → B) (a b c d : A) : B :=
  l.either (l.both (le a c) (le d b)) (l.both (le c a) (le b d))

-- For a change of phrase boundary the shorter literal must have one
-- placement in the longer one. The host resolves the literal offsets.
def sameOccurrence (l : Logic A B) (lt le : A → A → B)
    (i a b j c d : A) (unique : B) : B :=
  l.both (l.both unique (l.eq i j))
    (l.both (l.both (lt a b) (lt c d))
      (nested l le a b c d))

def laminar (l : Logic A B) (lt le : A → A → B) (a b c d : A) : B :=
  l.either (l.either (lt b c) (lt d a))
    (nested l le a b c d)

def linked (l : Logic A B) (tail head expectedTail expectedHead : A) (symmetric : B) : B :=
  l.either (anchored l tail head expectedTail expectedHead)
    (l.both symmetric (anchored l tail head expectedHead expectedTail))

def uniqueOwner (l : Logic A B) (claims arrows one : A) : B :=
  l.both (l.eq claims one) (l.eq arrows one)

def bracket (l : Logic A B) (claimed visible : A) (speakerOk : B) : B :=
  l.both (l.eq claimed visible) speakerOk

-- Positions refer to occurrences, so a name inside an outer quotation can
-- own an inner quotation without being allowed to own the outer one.
def speakerOutside (l : Logic A B) (lt : A → A → B)
    (who first last : A) (original : B) : B :=
  l.both original (l.either (lt who first) (lt last who))

def attribution (l : Logic A B) (lt : A → A → B)
    (who first last tail head : A) (original : B) : B :=
  l.both (speakerOutside l lt who first last original) (anchored l tail head who first)

def copied (l : Logic A B) (word original : A) (separate linked : B) : B :=
  l.both (l.eq word original) (l.both separate linked)

def transition (l : Logic A B) (source target : A) (moves declared : B) : B :=
  l.either moves (l.both (l.eq source target) declared)

-- Only the starting state can change when repairing a mislabeled entry.
def stayRepair (l : Logic A B) (oldTarget oldEvent source target event : A) (wasMove : B) : B :=
  l.both wasMove (l.both (l.eq source target) (anchored l oldTarget oldEvent target event))

def quoted (source excerpt : String) : Bool :=
  !excerpt.isEmpty && (source.splitOn excerpt).length > 1

-- The model identifies the primary operation and any text used as data.
-- A rewrite may move an example within the question, never swap two examples.
def lessonOperations := ["identify", "define", "classify", "compare", "explain",
  "predict", "calculate", "construct", "evaluate", "transform", "describe", "recall"]

def taskPassages (source : String) : List String → Bool
  | [] => true
  | p :: ps =>
    if p.isEmpty then false else
    match source.splitOn p with
    | [_, after] => taskPassages after ps
    | _ => false

def lessonBinding (s op evidence : String) (passages : List String)
    (t action cite : String) (copies : List String) : Bool :=
  lessonOperations.contains op && quoted s evidence && quoted t cite &&
  taskPassages s passages && taskPassages t copies && decide (op = action ∧ passages = copies)

theorem lesson_binding_spec (s op evidence : String) (passages : List String)
    (t action cite : String) (copies : List String) :
    lessonBinding s op evidence passages t action cite copies = true ↔
      op ∈ lessonOperations ∧ quoted s evidence = true ∧ quoted t cite = true ∧
      taskPassages s passages = true ∧ taskPassages t copies = true ∧
      op = action ∧ passages = copies := by
  simp [lessonBinding, and_assoc]

-- A generated evidence field can lose the capital at the beginning of a
-- sentence. Restore only a unique source prefix. Restrict this operation to
-- multiword excerpts starting with an ASCII title-case word of at least
-- three letters. Single symbols, short units and initialisms stay exact.
def initialQuote (source draft literal : String) : Bool :=
  let word := literal.takeWhile (· != ' ')
  decide (literal = source.take draft.length ∧
    3 ≤ word.length ∧ word.length + 1 < literal.length ∧
    literal.front.isUpper = true ∧ (word.drop 1).toList.all Char.isLower = true ∧
    draft = String.singleton literal.front.toLower ++ literal.drop 1 ∧
    quoted source draft = false ∧ quoted (source.drop 1).toLower literal.toLower = false)

theorem initial_quote_spec (source draft literal : String)
    (h : initialQuote source draft literal = true) :
    literal = source.take draft.length ∧
    draft = String.singleton literal.front.toLower ++ literal.drop 1 ∧
    quoted source draft = false ∧ quoted (source.drop 1).toLower literal.toLower = false := by
  simp only [initialQuote, decide_eq_true_eq] at h
  obtain ⟨sourceStart, _, _, _, _, spelling, missing, unique⟩ := h
  exact ⟨sourceStart, spelling, missing, unique⟩

-- A report selects the objects identified by the source. A classification
-- considers all objects satisfying the property in the declared domain.
-- The reader owns those interpretations and counts. Check their consequences.
abbrev choiceDomain (basis demand count : String) : Prop :=
  ((basis = "reported" ∨ basis = "classified") ∧
   (demand = "unique" ∨ demand = "any" ∨ demand = "all") ∧
   (count = "zero" ∨ count = "one" ∨ count = "many")) ∨
  ((basis = "other" ∨ basis = "ambiguous") ∧ demand = "none" ∧ count = "na")

abbrev choiceSupported (basis demand count : String) : Prop :=
  basis ≠ "ambiguous" ∧ (demand = "unique" → count = "one") ∧
  (demand = "any" → count ≠ "zero")

def questionChoice (basis demand count verdict : String) : Bool :=
  decide (choiceDomain basis demand count ∧
    ((verdict = "match" ∧ choiceSupported basis demand count) ∨
     (verdict = "mismatch" ∧ ¬ choiceSupported basis demand count)))

theorem question_choice_match (basis demand count : String) :
    questionChoice basis demand count "match" = true ↔
      choiceDomain basis demand count ∧ choiceSupported basis demand count := by
  simp only [questionChoice, decide_eq_true_eq]
  simp

theorem question_choice_mismatch (basis demand count : String) :
    questionChoice basis demand count "mismatch" = true ↔
      choiceDomain basis demand count ∧ ¬ choiceSupported basis demand count := by
  simp only [questionChoice, decide_eq_true_eq]
  simp

theorem unique_choice (basis count : String) :
    questionChoice basis "unique" count "match" = true →
      (basis = "reported" ∨ basis = "classified") ∧ count = "one" := by
  rw [question_choice_match]
  simp [choiceDomain, choiceSupported]
  grind

-- Count generated prose per field. A run of sentence marks ends one
-- nonempty span. A period inside a number or token is not a boundary.
-- Spaces and closing punctuation cannot create a trailing sentence.
def endMarks := ".?!。？！"
def sentencePadding := " \t\r\n\"'”’»)]}」』】）"
def sentenceCount (text : String) : Nat :=
  let chars := text.toList
  let pairs := chars.zip (chars.drop 1 ++ [' '])
  let state := pairs.foldl (fun (acc : Nat × Bool) (c, next) =>
    if endMarks.contains c && !(c == '.' && (next.isAlpha || next.isDigit)) then
      (acc.1, false)
    else if sentencePadding.contains c || acc.2 then acc
    else (acc.1 + 1, true)) (0, false)
  state.1

def withinLimit (n : Nat) (relation : String) (bound : Nat) : Bool :=
  decide ((relation = "atMost" ∧ n ≤ bound) ∨ (relation = "atLeast" ∧ bound ≤ n) ∨
          (relation = "exactly" ∧ n = bound))

def textBound (parts : List String) (unit relation : String) (bound : Nat) : Bool :=
  decide (parts ≠ []) &&
    ((unit == "characters" && withinLimit (parts.map String.length).sum relation bound) ||
     (unit == "sentences" && withinLimit (parts.map sentenceCount).sum relation bound))

theorem text_bound_spec (parts : List String) (unit relation : String) (bound : Nat) :
    textBound parts unit relation bound = true ↔
      parts ≠ [] ∧ ((unit = "characters" ∧ withinLimit (parts.map String.length).sum relation bound = true) ∨
                    (unit = "sentences" ∧ withinLimit (parts.map sentenceCount).sum relation bound = true)) := by
  simp only [textBound, Bool.and_eq_true, Bool.or_eq_true, decide_eq_true_eq, beq_iff_eq]

theorem exact_limit (n bound : Nat) :
    withinLimit n "exactly" bound = true ↔ n = bound := by
  simp [withinLimit]

-- A stylistic objection alone cannot commit an edit. Require a strict
-- reduction and affirmative independent judgments on both semantic axes.
def shorterRevision (original candidate meaning improvement : String) : Bool :=
  decide (0 < candidate.length ∧ candidate.length < original.length ∧
          meaning = "match" ∧ improvement = "match")

theorem shorter_revision_spec (original candidate meaning improvement : String) :
    shorterRevision original candidate meaning improvement = true ↔
      0 < candidate.length ∧ candidate.length < original.length ∧
      meaning = "match" ∧ improvement = "match" := by
  simp only [shorterRevision, decide_eq_true_eq]

-- The comparison reader judges fidelity. A second reader sees only the
-- revised page and must find the nominated requirement satisfied there.
def resolvedRedundancy (original candidate citation evidence meaning improvement
    requirement verdict : String) : Bool :=
  shorterRevision original candidate meaning improvement &&
  quoted original citation && quoted candidate evidence &&
  decide (requirement = "redundancy" ∧ verdict = "match")

theorem resolved_redundancy_spec (original candidate citation evidence meaning improvement
    requirement verdict : String) :
    resolvedRedundancy original candidate citation evidence meaning improvement requirement verdict = true ↔
      0 < candidate.length ∧ candidate.length < original.length ∧
      meaning = "match" ∧ improvement = "match" ∧
      quoted original citation = true ∧ quoted candidate evidence = true ∧
      requirement = "redundancy" ∧ verdict = "match" := by
  simp only [resolvedRedundancy, Bool.and_eq_true, shorter_revision_spec,
             decide_eq_true_eq, and_assoc]

-- An independently delimited measurement may exclude a trailing description.
-- Both spans must identify the very same occurrence and the same scale.
def measuredPrefix (source full amount suffix tail old unit : String) : Bool :=
  decide (amount ≠ "" ∧ suffix ≠ "" ∧ tail ≠ "" ∧ unit ≠ "" ∧ unit ≠ "ratio" ∧
          old = unit ∧ full = amount ++ suffix ++ tail ∧
          (source.splitOn full).length = 2 ∧ (source.splitOn (amount ++ suffix)).length = 2)

theorem measured_prefix_spec (s q a u t old unit : String) :
    measuredPrefix s q a u t old unit = true ↔
      a ≠ "" ∧ u ≠ "" ∧ t ≠ "" ∧ unit ≠ "" ∧ unit ≠ "ratio" ∧ old = unit ∧
      q = a ++ u ++ t ∧ (s.splitOn q).length = 2 ∧ (s.splitOn (a ++ u)).length = 2 := by
  simp only [measuredPrefix, decide_eq_true_eq]

-- Only omitted characters can open a quotation clarification. This does not
-- accept the draft as evidence. The repaired span must still be verbatim.
def omittedQuote (source fragment : String) : Bool :=
  decide (0 < fragment.length ∧ fragment.length < source.length ∧
          List.Sublist fragment.toList source.toList)

theorem omitted_quote_spec (s f : String) :
    omittedQuote s f = true ↔
      0 < f.length ∧ f.length < s.length ∧ List.Sublist f.toList s.toList := by
  simp [omittedQuote]

-- Formatting rescue is limited to dropped ordinary spaces in a complete
-- citation. Newlines, symbols, case and every other character are fixed.
def spaceOmission (source fragment : String) : Bool :=
  omittedQuote source fragment &&
    source.toList.filter (· != ' ') == fragment.toList.filter (· != ' ')

theorem space_omission_spec (source fragment : String) :
    spaceOmission source fragment = true ↔
      (0 < fragment.length ∧ fragment.length < source.length ∧
       List.Sublist fragment.toList source.toList) ∧
      source.toList.filter (· != ' ') = fragment.toList.filter (· != ' ') := by
  simp only [spaceOmission, Bool.and_eq_true, omitted_quote_spec, beq_iff_eq]

theorem omitted_quote_trans (s restored draft : String)
    (h₁ : omittedQuote s restored = true) (h₂ : omittedQuote restored draft = true) :
    omittedQuote s draft = true := by
  obtain ⟨_, length₁, sub₁⟩ := (omitted_quote_spec _ _).mp h₁
  obtain ⟨nonempty, length₂, sub₂⟩ := (omitted_quote_spec _ _).mp h₂
  exact (omitted_quote_spec _ _).mpr ⟨nonempty, Nat.lt_trans length₂ length₁, sub₂.trans sub₁⟩

def bareFormat := "value"

def showsUnit (style : String) : Bool := style != bareFormat

def answerOnlyFormats := [bareFormat, "quantity", "words_en", "words_zh"]

def answerOnly (style : String) : Bool := answerOnlyFormats.contains style

theorem answer_only_spec (style : String) :
    answerOnly style = true ↔ style = "value" ∨ style = "quantity" ∨
      style = "words_en" ∨ style = "words_zh" := by
  simp [answerOnly, answerOnlyFormats, bareFormat]

-- An omitted output label can be proposed only for a display that shows
-- units. Even an explicitly empty field is supplied and therefore immutable.
def omittedUnit (supplied : Bool) (style source excerpt label : String) : Bool :=
  !supplied && showsUnit style && quoted source excerpt && quoted excerpt label

theorem omitted_unit_spec (supplied : Bool) (style source excerpt label : String) :
    omittedUnit supplied style source excerpt label = true ↔
      supplied = false ∧ style ≠ "value" ∧
      quoted source excerpt = true ∧ quoted excerpt label = true := by
  simp [omittedUnit, showsUnit, bareFormat, and_assoc]

-- Two independent readings must identify the same concern in the same
-- part of the source. Either excerpt may contain additional context.
def concern (source a b x y : String) : Bool :=
  a == b && quoted source x && quoted source y && (quoted x y || quoted y x)

theorem concern_spec (s a b x y : String) :
    concern s a b x y = true ↔ a = b ∧ quoted s x = true ∧ quoted s y = true ∧
      (quoted x y = true ∨ quoted y x = true) := by
  simp [concern, and_assoc]

-- Only complete mathematical references in model-owned plain text. The
-- replacements cannot introduce another reference. No HTML is parsed.
def displaySymbols : List (String × String) :=
  [("&lt;", "<"), ("&gt;", ">"), ("&le;", "≤"), ("&ge;", "≥"), ("&ne;", "≠"),
   ("&times;", "×"), ("&divide;", "÷"), ("&minus;", "−"), ("&plusmn;", "±"),
   ("&#60;", "<"), ("&#62;", ">"), ("&#x3c;", "<"), ("&#x3e;", ">"),
   ("&#x3C;", "<"), ("&#x3E;", ">")]

-- Escaped references share the same source protection. Emit the longer
-- spelling first so a single pass can consume the optional escape.
def displaySpellings (token : String) : List String := ["\\" ++ token, token]

def displayTokens (source draft : String) : List String :=
  if quoted draft "`" || quoted draft "\\\\" then [] else
    (displaySymbols.map Prod.fst).flatMap fun t =>
      if quoted source t then [] else (displaySpellings t).filter (quoted draft)

theorem display_token_iff (source draft t : String) :
    t ∈ displayTokens source draft ↔
      quoted draft "`" = false ∧ quoted draft "\\\\" = false ∧
      ∃ base ∈ displaySymbols.map Prod.fst, quoted source base = false ∧
        t ∈ displaySpellings base ∧ quoted draft t = true := by
  unfold displayTokens
  cases quoted draft "`" <;> cases quoted draft "\\\\" <;> simp

-- A visual line break can only occupy an exact gap in a single passage.
def reflow (left gap right whole : String) : Bool :=
  (left ++ gap ++ right == whole) && gap.toList.all (fun c => c == ' ' || c == '\t')

theorem reflow_spec (left gap right whole : String) :
    reflow left gap right whole = true ↔
    left ++ gap ++ right = whole ∧ ∀ c ∈ gap.toList, c = ' ' ∨ c = '\t' := by
  simp [reflow]

-- Ordinary labels require individual quotations. An explicitly bounded
-- sequence may leave the interior implicit. Two independent enumerations
-- must agree on the entire ordered list, including the named endpoints.
def needsEvidence (source : String) (names : List String) : Bool :=
  names.any (fun name => !quoted source name)

theorem needs_evidence_spec (source : String) (names : List String) :
    needsEvidence source names = true ↔ ∃ name ∈ names, quoted source name = false := by
  simp [needsEvidence]

def boundedSeries (source span : String) (names witness : List String) : Bool :=
  match names with
  | a :: b :: rest =>
    let z := (b :: rest).getLastD b
    quoted source span && span.startsWith a && span.endsWith z &&
      decide (a.length + z.length < span.length) && decide names.Nodup && names == witness
  | _ => false

theorem bounded_series_spec (source span : String) (names witness : List String)
    (h : boundedSeries source span names witness = true) :
    quoted source span = true ∧ 2 ≤ names.length ∧ names.Nodup ∧ names = witness := by
  match names with
  | [] | [_] => simp [boundedSeries] at h
  | a :: b :: rest =>
    simp only [boundedSeries, Bool.and_eq_true, decide_eq_true_eq, beq_iff_eq] at h
    exact ⟨h.1.1.1.1.1, by simp, h.1.2, h.2⟩

-- A source-backed name is immutable. A capitalization correction can
-- only restore a quoted spelling of the same name. The host supplies
-- the Unicode case folds of the two labels, never of the request.
def spelling (l : Logic A B) (draft copy foldedDraft foldedCopy : A)
    (missing supplied : B) : B :=
  l.both supplied (l.either (l.eq draft copy) (l.both missing (l.eq foldedDraft foldedCopy)))

-- A name takes priority. An unnamed mark may retain its own independently
-- attributed role word. Other source-backed wording cannot be overwritten.
def caption (l : Logic A B) (empty draft literal neutral shown role : A)
    (unquoted supplied described : B) : B :=
  l.either (l.both supplied (anchored l draft shown literal literal))
    (l.both (l.eq literal empty)
      (l.either (l.both described (anchored l draft shown role role))
        (l.both (l.eq shown neutral) (l.either unquoted (l.eq draft neutral)))))

theorem empty_is_not_evidence (source : String) : quoted source "" = false := by
  rfl

-- Keep the ID and the event together. Matching the two projections
-- independently could let two declarations exchange their events.
def stays (actual declared : List (String × String)) : Bool :=
  decide (actual.Nodup ∧ declared.Nodup ∧ actual ⊆ declared ∧ declared ⊆ actual)

theorem exactly_declared (actual declared : List (String × String)) :
    stays actual declared = true ↔
    actual.Nodup ∧ declared.Nodup ∧ ∀ pair, pair ∈ actual ↔ pair ∈ declared := by
  simp only [stays, decide_eq_true_eq]
  constructor
  · rintro ⟨a,b,c,d⟩
    exact ⟨a,b,fun _ => ⟨fun h => c h, fun h => d h⟩⟩
  · rintro ⟨a,b,f⟩
    exact ⟨a,b,fun {x} => (f x).mp, fun {x} => (f x).mpr⟩

-- A relation has a subject, an ordered pair of endpoints and a qualifier.
-- Checking each component also distinguishes a reversed edge on equal labels.
def relation (l : Logic A B) (a b c d w x y z : A) : B :=
  l.both (l.both (l.eq a w) (l.eq b x)) (l.both (l.eq c y) (l.eq d z))

def truth [DecidableEq A] : Logic A Bool := ⟨fun a b => decide (a = b), (· && ·), (· || ·)⟩

-- Allocate strict subranges first. Reordering declarations cannot change
-- the precedence of two brackets with a common left or right endpoint.
theorem inner_span_shorter (lo a b hi : Nat)
    (inside : withinLine truth (fun x y => decide (x ≤ y)) lo a b hi = true)
    (proper : lo ≠ a ∨ b ≠ hi) : b - a < hi - lo := by
  simp [withinLine, truth] at inside
  omega

theorem separate_spec (i a b j c d : Nat) :
    separate truth (fun x y => decide (x < y)) (fun x y => decide (x ≤ y))
      i a b j c d = true ↔
    a < b ∧ c < d ∧ (i = j → b ≤ c ∨ d ≤ a) := by
  simp [separate, truth]
  omega

theorem quoted_by_spec (i a b j c d : Nat) :
    quotedBy truth (fun x y => decide (x < y)) (fun x y => decide (x ≤ y))
      i a b j c d = true ↔ i = j ∧ a < b ∧ c < d ∧ (b ≤ c ∨ d ≤ a) := by
  simp [quotedBy, separate, truth]
  omega

theorem same_occurrence_spec (i a b j c d : Nat) (unique : Bool) :
    sameOccurrence truth (fun x y => decide (x < y)) (fun x y => decide (x ≤ y))
      i a b j c d unique = true ↔
    unique = true ∧ i = j ∧ a < b ∧ c < d ∧ ((a ≤ c ∧ d ≤ b) ∨ (c ≤ a ∧ b ≤ d)) := by
  simp [sameOccurrence, nested, truth, and_assoc]

theorem spelling_spec (source draft copy fd fc : String) :
    spelling truth draft copy fd fc (!(quoted source draft)) (quoted source copy) = true ↔
    quoted source copy = true ∧ (draft = copy ∨ (quoted source draft = false ∧ fd = fc)) := by
  simp [spelling, truth]

-- Submit the request once for the entire ordered series. Only an explicit
-- numbering decision can drop a list of captions, and none may be quoted.
def labelSeries (source : String) (draft copy : List (String × String)) (numbered : Bool) :=
  if numbered && copy.isEmpty then
    draft.all fun p => !(quoted source p.1)
  else
    draft.length == copy.length && (draft.zip copy).all fun (d,c) =>
      spelling truth d.1 c.1 d.2 c.2 (!(quoted source d.1)) (quoted source c.1)

-- A short stage name may expand to a source caption only in its own
-- position and only when it cannot also designate another stage.
def stageLabels (source : String) (draft copy : List String) :=
  draft.length == copy.length && (draft.zip copy).all fun (d,c) =>
    quoted source c && (d == c || (copy.filter fun name => quoted name d) == [c])

theorem stage_labels_spec (source : String) (draft copy : List String)
    (h : stageLabels source draft copy = true) :
    draft.length = copy.length ∧ ∀ p ∈ draft.zip copy,
      quoted source p.2 = true ∧
      (p.1 = p.2 ∨ (copy.filter fun name => quoted name p.1) = [p.2]) := by
  simpa [stageLabels, List.all_eq_true] using h

theorem discard_spec (source : String) (draft : List (String × String)) :
    labelSeries source draft [] true = true ↔
    ∀ p ∈ draft, quoted source p.1 = false := by
  simp [labelSeries, List.all_eq_true]

theorem label_count (source : String) (draft copy : List (String × String)) (numbered : Bool)
    (h : labelSeries source draft copy numbered = true) :
    draft.length = copy.length ∨ (numbered = true ∧ copy = []) := by
  unfold labelSeries at h
  split at h
  · right
    simpa using ‹(numbered && copy.isEmpty) = true›
  · exact Or.inl (beq_iff_eq.mp (Bool.and_eq_true_iff.mp h).1)

theorem caption_spec (s draft literal neutral shown role : String) :
    caption truth "" draft literal neutral shown role
      (!(quoted s draft)) (quoted s literal) (quoted s role) = true ↔
    (quoted s literal = true ∧ draft = literal ∧ shown = literal) ∨
    (literal = "" ∧ ((quoted s role = true ∧ draft = role ∧ shown = role) ∨
      (shown = neutral ∧ (quoted s draft = false ∨ draft = neutral)))) := by
  simp [caption, anchored, truth]

variable [DecidableEq A]

theorem correct_gap (a b x y : A) :
    anchored truth a b x y = true ↔ a = x ∧ b = y := by
  simp [anchored, truth]

theorem single_line (lo first last hi : Nat) :
    withinLine truth (fun x y => decide (x ≤ y)) lo first last hi = true ↔
    lo ≤ first ∧ first ≤ last ∧ last ≤ hi := by
  simp [withinLine, truth]

theorem disjoint_or_nested (a b c d : Nat) :
    laminar truth (fun x y => decide (x < y)) (fun x y => decide (x ≤ y)) a b c d = true ↔
    (b < c ∨ d < a) ∨ (a ≤ c ∧ d ≤ b) ∨ (c ≤ a ∧ b ≤ d) := by
  simp [laminar, nested, truth]

theorem allowed_endpoints (a b x y : A) (s : Bool) :
    linked truth a b x y s = true ↔
    (a = x ∧ b = y) ∨ (s = true ∧ b = x ∧ a = y) := by
  simp [linked, anchored, truth, and_comm]

theorem one_attribution (claims arrows : Nat) :
    uniqueOwner truth claims arrows 1 = true ↔ claims = 1 ∧ arrows = 1 := by
  simp [uniqueOwner, truth]

theorem exact_range (a b : A) (s : Bool) :
    bracket truth a b s = true ↔ a = b ∧ s = true := by
  simp [bracket, truth]

theorem correct_attribution (who first last tail head : Nat) (original : Bool) :
    attribution truth (fun x y => decide (x < y)) who first last tail head original = true ↔
    (original = true ∧ (who < first ∨ last < who)) ∧ (tail = who ∧ head = first) := by
  simp [attribution, speakerOutside, anchored, truth]

theorem copy_has_source (a b : A) (s p : Bool) :
    copied truth a b s p = true ↔ a = b ∧ s = true ∧ p = true := by
  simp [copied, truth]

theorem stationary_requires_declaration (a : A) (declared : Bool) :
    transition truth a a (decide (a ≠ a)) declared = declared := by
  simp [transition, truth]

theorem stay_repair_preserves_event (a b e x y f : A) :
    stayRepair truth b e x y f (decide (a ≠ b)) = true ↔
    a ≠ b ∧ x = y ∧ b = y ∧ e = f := by
  simp [stayRepair, anchored, truth]

theorem same_relation (a b c d w x y z : A) :
    relation truth a b c d w x y z = true ↔
    (a = w ∧ b = x) ∧ (c = y ∧ d = z) := by
  simp [relation, truth]

-- A completion may insert missing nodes. The original ordered path must
-- still be recoverable, even across successive changes to the same study.
def extendsPath (old new : List A) := old.isSublist new

-- The short name may be the confirmed head of a longer description.
-- If the reader picked the full name instead, it must separately identify
-- the short mention outside all occurrences of the full name.
def stopAlias (source short long kind name phrase reuse : String) : Bool :=
  kind == "stop" && short != long && quoted source phrase &&
  quoted phrase long && quoted long short &&
  ((name == short && reuse.isEmpty) ||
    ((name == short || name == long) && reuse == short &&
      (source.splitOn long).any fun part => quoted part reuse))

theorem stop_alias_spec (s a b k n p r : String) :
    stopAlias s a b k n p r = true ↔
      k = "stop" ∧ a ≠ b ∧ quoted s p = true ∧ quoted p b = true ∧
      quoted b a = true ∧ ((n = a ∧ r.isEmpty = true) ∨
        ((n = a ∨ n = b) ∧ r = a ∧ ∃ part ∈ s.splitOn b, quoted part r = true)) := by
  simp [stopAlias, List.any_eq_true, and_assoc]

-- A display annotation may put an exact source phrase after the name.
-- The caller must still independently confirm identity and display obligations.
def qualifierFrames : List (String × String) :=
  [("(", ")"), ("（", "）"), ("[", "]"), ("【", "】")]

def qualifiedCaption (source draft name detail evidence : String) : Bool :=
  !quoted source draft && quoted source evidence && quoted evidence name &&
  quoted evidence detail && !quoted name detail && !quoted detail name &&
  qualifierFrames.any fun (a,b) =>
    let extra := a ++ detail ++ b
    draft == name ++ extra || draft == name ++ " " ++ extra

theorem qualified_caption_spec (s d n q e : String) :
    qualifiedCaption s d n q e = true ↔
      quoted s d = false ∧ quoted s e = true ∧ quoted e n = true ∧ quoted e q = true ∧
      quoted n q = false ∧ quoted q n = false ∧
      ∃ p ∈ qualifierFrames, d = n ++ (p.1 ++ q ++ p.2) ∨ d = n ++ " " ++ (p.1 ++ q ++ p.2) := by
  simp [qualifiedCaption, List.any_eq_true, and_assoc]

-- A shortened draft may be discarded in favor of an independently
-- quoted name. Character order alone never establishes identity.
def sourceCaption (source draft name evidence : String) : Bool :=
  !quoted source draft && quoted source evidence && quoted evidence name &&
    !draft.isEmpty && (quoted draft name || extendsPath draft.toList name.toList) &&
    extendsPath draft.toList evidence.toList

theorem source_caption_spec (source draft name evidence : String) :
    sourceCaption source draft name evidence = true ↔
      quoted source draft = false ∧ quoted source evidence = true ∧
      quoted evidence name = true ∧ draft.isEmpty = false ∧
      (quoted draft name = true ∨ draft.toList.Sublist name.toList) ∧
      draft.toList.Sublist evidence.toList := by
  simp [sourceCaption, extendsPath, List.isSublist_iff_sublist, and_assoc]

-- With an independently determined series path, either insert missing
-- components in order, or bind undeclared slots without moving named IDs.
def completePath (old proposed : List A) : Bool :=
  if old.length == proposed.length then
    (old.zip proposed).all fun (x,y) => !proposed.contains x || x == y
  else extendsPath old proposed

theorem completion_keeps_slots (old proposed : List A)
    (size : old.length = proposed.length) (valid : completePath old proposed = true)
    (x y : A) (slot : (x,y) ∈ old.zip proposed) (known : x ∈ proposed) : x = y := by
  simp only [completePath, size, beq_self_eq_true, ↓reduceIte] at valid
  have h := List.all_eq_true.mp valid (x,y) slot
  simpa [known] using h

theorem insertion_keeps_order (old proposed : List A)
    (size : old.length ≠ proposed.length) (valid : completePath old proposed = true) :
    old.Sublist proposed := by
  simpa [completePath, size, extendsPath] using valid

theorem path_order (old middle final : List A)
    (first : extendsPath old middle) (next : extendsPath middle final) :
    old.Sublist final := by
  exact (List.isSublist_iff_sublist.mp first).trans (List.isSublist_iff_sublist.mp next)

def py : Logic String String :=
  ⟨fun a b => a ++ " == " ++ b,
   fun a b => "(" ++ a ++ " and " ++ b ++ ")",
   fun a b => "(" ++ a ++ " or " ++ b ++ ")"⟩

def pyLt (a b : String) := a ++ " < " ++ b

def pyLe (a b : String) := a ++ " <= " ++ b

def python : String :=
  "# Generated by src/lean/Intent.lean. Run python -B -m src.lean write after editing.\n\n\n" ++
  "def anchored(left, right, before, after):\n    return " ++
    anchored py "left" "right" "before" "after" ++ "\n\n\n" ++
  "def within_line(lo, first, last, hi):\n    return " ++
    withinLine py pyLe "lo" "first" "last" "hi" ++ "\n\n\n" ++
  "def separate(i, a, b, j, c, d):\n    return " ++
    separate py pyLt pyLe "i" "a" "b" "j" "c" "d" ++ "\n\n\n" ++
  "def quoted_by(i, a, b, j, c, d):\n    return " ++
    quotedBy py pyLt pyLe "i" "a" "b" "j" "c" "d" ++ "\n\n\n" ++
  "def same_occurrence(i, a, b, j, c, d, unique):\n    return " ++
    sameOccurrence py pyLt pyLe "i" "a" "b" "j" "c" "d" "unique" ++ "\n\n\n" ++
  "def laminar(a, b, c, d):\n    return " ++
    laminar py pyLt pyLe "a" "b" "c" "d" ++ "\n\n\n" ++
  "def linked(tail, head, expected_tail, expected_head, symmetric):\n    return " ++
    linked py "tail" "head" "expected_tail" "expected_head" "symmetric" ++ "\n\n\n" ++
  "def unique_owner(claims, arrows):\n    return " ++
    uniqueOwner py "claims" "arrows" "1" ++ "\n\n\n" ++
  "def bracket(claimed, visible, speaker_ok):\n    return " ++
    bracket py "claimed" "visible" "speaker_ok" ++ "\n\n\n" ++
  "def speaker_outside(who, first, last, original):\n    return " ++
    speakerOutside py pyLt "who" "first" "last" "original" ++ "\n\n\n" ++
  "def attribution(who, first, last, tail, head, original):\n    return " ++
    attribution py pyLt "who" "first" "last" "tail" "head" "original" ++ "\n\n\n" ++
  "def copied(word, original, separate, linked):\n    return " ++
    copied py "word" "original" "separate" "linked" ++ "\n\n\n" ++
  "def transition(source, target, declared):\n    return " ++
    transition py "source" "target" "source != target" "declared" ++ "\n\n\n" ++
  "def stay_repair(a, b, old_event, x, y, event):\n    return " ++
    stayRepair py "b" "old_event" "x" "y" "event" "a != b" ++ "\n\n\n" ++
  "def quoted(source, excerpt):\n    return bool(excerpt) and excerpt in source\n\n\n" ++
  "_ASCII_LOWER = str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz')\n\n\n" ++
  "def initial_quote(source, draft, literal):\n" ++
  "    word = literal.partition(' ')[0]\n" ++
  "    return (literal == source[:len(draft)] and 3 <= len(word) and len(word) + 1 < len(literal)\n" ++
  "            and 'A' <= literal[0] <= 'Z' and all('a' <= c <= 'z' for c in word[1:])\n" ++
  "            and draft == literal[0].lower() + literal[1:] and not quoted(source, draft)\n" ++
  "            and not quoted(source[1:].translate(_ASCII_LOWER), literal.translate(_ASCII_LOWER)))\n\n\n" ++
  "_END_MARKS = " ++ (Lean.toJson endMarks).compress ++ "\n" ++
  "_SENTENCE_PADDING = " ++ (Lean.toJson sentencePadding).compress ++ "\n\n\n" ++
  "def _sentence_count(text):\n" ++
  "    count, active = 0, False\n" ++
  "    for c, following in zip(text, text[1:] + ' '):\n" ++
  "        if c in _END_MARKS and not (c == '.' and following.isascii() and following.isalnum()):\n" ++
  "            active = False\n" ++
  "        elif c not in _SENTENCE_PADDING and not active:\n" ++
  "            count, active = count + 1, True\n" ++
  "    return count\n\n\n" ++
  "def question_choice(basis, demand, count, verdict):\n" ++
  "    selection = (basis in ('reported', 'classified') and demand in ('unique', 'any', 'all')\n" ++
  "                 and count in ('zero', 'one', 'many'))\n" ++
  "    other = basis in ('other', 'ambiguous') and demand == 'none' and count == 'na'\n" ++
  "    supported = (basis != 'ambiguous' and (demand != 'unique' or count == 'one')\n" ++
  "                 and (demand != 'any' or count != 'zero'))\n" ++
  "    return (selection or other) and ((verdict == 'match' and supported)\n" ++
  "                                     or (verdict == 'mismatch' and not supported))\n" ++
  "\n" ++
  "\n" ++
  "def text_bound(parts, unit, relation, bound):\n" ++
  "    if not parts or unit not in ('characters', 'sentences'):\n        return False\n" ++
  "    n = sum(map(len if unit == 'characters' else _sentence_count, parts))\n" ++
  "    return ((relation == 'atMost' and n <= bound) or (relation == 'atLeast' and bound <= n)\n" ++
  "            or (relation == 'exactly' and n == bound))\n\n\n" ++
  "LESSON_OPERATIONS = " ++ reprStr lessonOperations ++ "\n\n\n" ++
  "def _task_passages(source, passages):\n" ++
  "    for p in passages:\n" ++
  "        if not p or source.count(p) != 1:\n            return False\n" ++
  "        source = source.partition(p)[2]\n" ++
  "    return True\n\n\n" ++
  "def lesson_binding(s, op, evidence, passages, t, action, cite, copies):\n" ++
  "    return (op in LESSON_OPERATIONS and quoted(s, evidence) and quoted(t, cite)\n" ++
  "            and _task_passages(s, passages) and _task_passages(t, copies)\n" ++
  "            and op == action and passages == copies)\n\n\n" ++
  "def shorter_revision(original, candidate, meaning, improvement):\n" ++
  "    return 0 < len(candidate) < len(original) and meaning == improvement == 'match'\n\n\n" ++
  "def resolved_redundancy(original, candidate, citation, evidence, meaning, improvement, requirement, verdict):\n" ++
  "    return (shorter_revision(original, candidate, meaning, improvement) and quoted(original, citation)\n" ++
  "            and quoted(candidate, evidence) and requirement == 'redundancy' and verdict == 'match')\n\n\n" ++
  "def space_omission(source, fragment):\n" ++
  "    return omitted_quote(source, fragment) and source.replace(' ', '') == fragment.replace(' ', '')\n\n\n" ++
  "def omitted_quote(source, fragment):\n" ++
  "    chars = iter(source)\n" ++
  "    return 0 < len(fragment) < len(source) and all(ch in chars for ch in fragment)\n\n\n" ++
  "def shows_unit(style):\n    return style != " ++ reprStr bareFormat ++ "\n\n\n" ++
  "ANSWER_ONLY = " ++ reprStr answerOnlyFormats ++ "\n\n\n" ++
  "def answer_only(style):\n    return style in ANSWER_ONLY\n\n\n" ++
  "def omitted_unit(supplied, style, source, excerpt, label):\n" ++
  "    return not supplied and shows_unit(style) and quoted(source, excerpt) and quoted(excerpt, label)\n\n\n" ++
  "def concern(source, a, b, x, y):\n" ++
  "    return a == b and quoted(source, x) and quoted(source, y) and (quoted(x, y) or quoted(y, x))\n\n\n" ++
  "DISPLAY_REFERENCES = " ++ (Lean.toJson (displaySymbols.map fun (k,v) =>
    [k, v] ++ displaySpellings k)).compress ++ "\n" ++
  "DISPLAY_SYMBOLS = {t: symbol for _, symbol, *forms in DISPLAY_REFERENCES for t in forms}\n\n\n" ++
  "def display_tokens(source, draft):\n" ++
  "    if quoted(draft, '`') or quoted(draft, '\\\\\\\\'):\n        return []\n" ++
  "    return [t for base, _, *forms in DISPLAY_REFERENCES if not quoted(source, base)\n" ++
  "            for t in forms if quoted(draft, t)]\n\n\n" ++
  "def reflow(left, gap, right, whole):\n" ++
  "    return left + gap + right == whole and all(c in ' \\t' for c in gap)\n\n\n" ++
  "def needs_evidence(source, names):\n" ++
  "    return any(not quoted(source, name) for name in names)\n\n\n" ++
  "def bounded_series(source, span, names, witness):\n" ++
  "    return (len(names) >= 2 and quoted(source, span) and span.startswith(names[0])\n" ++
  "            and span.endswith(names[-1]) and len(names[0]) + len(names[-1]) < len(span)\n" ++
  "            and len(set(names)) == len(names) and names == witness)\n\n\n" ++
  "def spelling(source, draft, copy, fd, fc):\n    return " ++
    spelling py "draft" "copy" "fd" "fc" "not quoted(source, draft)" "quoted(source, copy)" ++ "\n\n\n" ++
  "def stage_labels(source, draft, copy):\n" ++
  "    return len(draft) == len(copy) and all(quoted(source, c) and (d == c or\n" ++
  "        [name for name in copy if quoted(name, d)] == [c]) for d, c in zip(draft, copy))\n\n\n" ++
  "def label_series(source, draft, copy, numbered):\n" ++
  "    if numbered and not copy:\n        return all(not quoted(source, d) for d, _ in draft)\n" ++
  "    return len(draft) == len(copy) and all(spelling(source, d, c, fd, fc)\n" ++
  "        for (d, fd), (c, fc) in zip(draft, copy))\n\n\n" ++
  "def caption(source, draft, literal, neutral, shown, role):\n    return " ++
    caption py "''" "draft" "literal" "neutral" "shown" "role"
      "not quoted(source, draft)" "quoted(source, literal)" "quoted(source, role)" ++ "\n\n\n" ++
  "def stays(actual, declared):\n    left, right = set(map(tuple, actual)), set(map(tuple, declared))\n" ++
  "    return len(left) == len(actual) and len(right) == len(declared) and left == right\n\n\n" ++
  "def relation(a, b, c, d, w, x, y, z):\n    return " ++
    relation py "a" "b" "c" "d" "w" "x" "y" "z" ++ "\n\n\n" ++
  "def extends_path(old, new):\n    remaining = iter(new)\n" ++
  "    return all(node in remaining for node in old)\n\n\n" ++
  "QUALIFIER_FRAMES = " ++ (Lean.toJson qualifierFrames).compress ++ "\n\n\n" ++
  "def measured_prefix(source, full, amount, suffix, tail, old, unit):\n" ++
  "    return (bool(amount and suffix and tail and unit) and unit != 'ratio' and old == unit\n" ++
  "            and full == amount + suffix + tail and source.count(full) == 1\n" ++
  "            and source.count(amount + suffix) == 1)\n\n\n" ++
  "def stop_alias(source, short, long, kind, name, phrase, reuse):\n" ++
  "    return (kind == 'stop' and short != long and quoted(source, phrase)\n" ++
  "            and quoted(phrase, long) and quoted(long, short)\n" ++
  "            and ((name == short and not reuse) or (name in (short, long) and reuse == short\n" ++
  "                 and any(quoted(part, reuse) for part in source.split(long)))))\n\n\n" ++
  "def qualified_caption(source, draft, name, detail, evidence):\n" ++
  "    return (not quoted(source, draft) and quoted(source, evidence) and quoted(evidence, name)\n" ++
  "            and quoted(evidence, detail) and not quoted(name, detail) and not quoted(detail, name)\n" ++
  "            and any(draft in (name+a+detail+b, name+' '+a+detail+b) for a,b in QUALIFIER_FRAMES))\n\n\n" ++
  "def source_caption(source, draft, name, evidence):\n" ++
  "    return (not quoted(source, draft) and quoted(source, evidence) and quoted(evidence, name)\n" ++
  "            and bool(draft) and (quoted(draft, name) or extends_path(draft, name)) and extends_path(draft, evidence))\n\n\n" ++
  "def complete_path(old, proposed):\n" ++
  "    if len(old) == len(proposed):\n" ++
  "        return all(x not in proposed or x == y for x, y in zip(old, proposed))\n" ++
  "    return extends_path(old, proposed)\n"

end Intent
