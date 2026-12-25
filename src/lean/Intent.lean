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

def laminar (l : Logic A B) (lt le : A → A → B) (a b c d : A) : B :=
  l.either (l.either (lt b c) (lt d a))
    (l.either (l.both (le a c) (le d b)) (l.both (le c a) (le b d)))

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
  simp [laminar, truth]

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
  "def stays(actual, declared):\n    left, right = set(map(tuple, actual)), set(map(tuple, declared))\n" ++
  "    return len(left) == len(actual) and len(right) == len(declared) and left == right\n\n\n" ++
  "def relation(a, b, c, d, w, x, y, z):\n    return " ++
    relation py "a" "b" "c" "d" "w" "x" "y" "z" ++ "\n\n\n" ++
  "def extends_path(old, new):\n    remaining = iter(new)\n" ++
  "    return all(node in remaining for node in old)\n\n\n" ++
  "def complete_path(old, proposed):\n" ++
  "    if len(old) == len(proposed):\n" ++
  "        return all(x not in proposed or x == y for x, y in zip(old, proposed))\n" ++
  "    return extends_path(old, proposed)\n"

end Intent
