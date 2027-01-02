import LinglibUD
import Guards
import Geometry

namespace Annotation

-- A single comparison uses one vocabulary. Non-grammatical descriptions
-- remain open terms. Tokenization and which question was asked are model data.
def vocabularies : List (String × List String) :=
  [("upos", UD.UPOS.codes.map Prod.fst), ("deprel", UD.DepRel.codes.map Prod.fst)]

-- Interpret this expression over values in the worker and over source
-- expressions in the portable emitter. Only the primitive operations vary.
def freeScheme := "category"

structure Ops (Rows B : Type) where
  both : B → B → B
  either : B → B → B
  equal : String → String → B
  append : String → String → String
  member : String → String → B
  literal : String → String
  hasText : String → B
  nonempty : Rows → B
  every : Rows → (String → String → B) → B

variable {Rows B : Type}

def allowed (o : Ops Rows B) (scheme label : String) :=
  o.either (o.member scheme label) (o.both (o.equal scheme (o.literal freeScheme)) (o.hasText label))

def classify (o : Ops Rows B) (scheme : String) (rows : Rows) :=
  o.both (o.nonempty rows) (o.every rows fun key label =>
    o.both (o.equal key scheme) (allowed o scheme label))

def native : Ops (List (String × String)) Bool where
  both := (· && ·)
  either := (· || ·)
  equal := (· == ·)
  append := (· ++ ·)
  member scheme label := ((vocabularies.lookup scheme).getD []).contains label
  literal := id
  hasText label := label != ""
  nonempty rows := !rows.isEmpty
  every rows test := rows.all fun r => test r.1 r.2

def allows := allowed native

def classified := classify native

theorem classified_spec (scheme : String) (rows : List (String × String)) :
    classified scheme rows = true ↔ rows ≠ [] ∧
      ∀ r ∈ rows, r.1 = scheme ∧ allows scheme r.2 = true := by
  cases rows <;> simp [classified, classify, allows, native, List.all_eq_true]

theorem upos_spec (tag : String) :
    allows "upos" tag = true ↔ tag ∈ UD.UPOS.codes.map Prod.fst := by
  change ((UD.UPOS.codes.map Prod.fst).contains tag || (false && (tag != ""))) = true ↔ _
  simp

theorem relation_spec (tag : String) :
    allows "deprel" tag = true ↔ tag ∈ UD.DepRel.codes.map Prod.fst := by
  change ((UD.DepRel.codes.map Prod.fst).contains tag || (false && (tag != ""))) = true ↔ _
  simp

theorem category_spec (label : String) : allows "category" label = true ↔ label ≠ "" := by
  change (false || (true && (label != ""))) = true ↔ _
  simp

def portable : Ops String String where
  both a b := "(" ++ a ++ " and " ++ b ++ ")"
  either a b := "(" ++ a ++ " or " ++ b ++ ")"
  equal a b := a ++ " == " ++ b
  append a b := "(" ++ a ++ " + " ++ b ++ ")"
  member scheme label := label ++ " in VOCABULARIES.get(" ++ scheme ++ ", ())"
  literal name := "'" ++ name ++ "'"
  hasText label := label ++ " != ''"
  nonempty rows := "bool(" ++ rows ++ ")"
  every rows test := "all(\n        " ++ test "key" "label" ++ "\n        for key, label in " ++ rows ++ ")"

-- A bar annotation points from its result category to each operand category.
-- The host proposes a calculation order independently of the displayed order.
structure BindingOps (Names Links B : Type) where
  both : B → B → B
  same : Names → Names → B
  every : Links → (String → String → B) → B
  earlier : Names → String → String → B

def binding {N L B} (o : BindingOps N L B) (names order : N) (links : L) :=
  o.both (o.same order names) (o.every links fun owner ref => o.earlier order ref owner)

def bindings : BindingOps (List String) (List (String × String)) Bool where
  both := (· && ·)
  same := Guards.sameRows Guards.native
  every := native.every
  earlier order ref owner := order.contains owner && decide (order.idxOf ref < order.idxOf owner)

theorem binding_spec (names order : List String) (links : List (String × String)) :
    binding bindings names order links = true ↔
      (names.Nodup ∧ order.Nodup ∧ names ⊆ order ∧ order ⊆ names) ∧
      ∀ edge ∈ links, edge.1 ∈ order ∧ order.idxOf edge.2 < order.idxOf edge.1 := by
  simp [binding, bindings, Guards.same_rows_spec, native, List.all_eq_true]

theorem reference_bound (names order : List String) (links : List (String × String))
    (valid : binding bindings names order links = true)
    (owner ref : String) (edge : (owner,ref) ∈ links) :
    ref ∈ names ∧ ref ≠ owner := by
  obtain ⟨⟨_, _, _, included⟩, earlier⟩ := (binding_spec names order links).mp valid
  have h : order.idxOf ref < order.idxOf owner := (earlier _ edge).2
  have bound : order.idxOf ref < order.length :=
    Nat.lt_of_lt_of_le h (List.idxOf_le_length ..)
  exact ⟨included (List.idxOf_lt_length_iff.mp bound), fun e => by subst ref; exact (Nat.lt_irrefl _ h)⟩

def portableBindings : BindingOps String String String where
  both := portable.both
  same order names := "same_rows(" ++ order ++ ", " ++ names ++ ")"
  every links test := "all(\n        " ++ test "owner" "ref" ++ "\n        for owner, ref in " ++ links ++ ")"
  earlier order ref owner := owner ++ " in " ++ order ++ " and " ++ ref ++ " in " ++ order ++
    " and " ++ order ++ ".index(" ++ ref ++ ") < " ++ order ++ ".index(" ++ owner ++ ")"

-- The subject describes the series. Only an attached count or a measurement
-- can label its values. A change of scale also needs an exact unitScale check
-- for each ordinate, including any initial level and reference mark.
def family (symbol : String) : String :=
  ((Geometry.worksheetScales.lookup symbol).map Prod.fst).getD ""

-- A count may be captioned with its subject, or with a classifier
-- immediately followed by that subject. This never authorizes conversion.
def countCaption (o : Ops Rows B) (role subject unit claim : String) : B :=
  o.both (o.equal role (o.literal "count"))
    (o.both (o.hasText subject) (o.both (o.hasText unit) (o.both (o.hasText claim)
      (o.either (o.equal claim subject)
        (o.either (o.equal claim (o.append unit subject)) (o.equal unit (o.append claim subject)))))))

theorem count_caption_spec (role subject unit claim : String) :
    countCaption native role subject unit claim = true ↔
      role = "count" ∧ subject ≠ "" ∧ unit ≠ "" ∧ claim ≠ "" ∧
        (claim = subject ∨ claim = unit ++ subject ∨ unit = claim ++ subject) := by
  simp [countCaption, native]

def plotUnit (o : Ops Rows B) (dimension : String → String)
    (role subject src target proposed : String) : B :=
  let empty := o.literal ""
  let unchanged := o.equal src target
  let compatible := o.both (o.hasText (dimension src)) (o.equal (dimension src) (dimension target))
  let absent := o.equal proposed empty
  let bare := o.both (o.equal role (o.literal "bare"))
    (o.both (o.both (o.equal src empty) (o.equal target empty))
      (o.either absent (o.equal proposed subject)))
  let named := o.either (o.both (o.equal role (o.literal "count")) unchanged)
    (o.both (o.equal role (o.literal "measure")) (o.either unchanged compatible))
  o.either bare (o.both (o.both (o.hasText src) (o.hasText target))
    (o.both named (o.either absent (o.either (o.equal proposed src) (o.equal proposed target)))))

-- Compare two already validated fields. No conversion of values, caption
-- rewriting or substitution inside a compound unit is allowed here.
def measureSymbol (name : String) :=
  (Geometry.measureSpellings.lookup name).getD name

def workUnit (o : Ops Rows B) (symbol : String → String) (role plotted work : String) : B :=
  o.either (o.equal plotted work) (o.both (o.equal role (o.literal "measure"))
    (o.equal (symbol plotted) (symbol work)))

theorem work_unit_spec (role plotted work : String) :
    workUnit native measureSymbol role plotted work = true ↔
      plotted = work ∨ (role = "measure" ∧ measureSymbol plotted = measureSymbol work) := by
  simp [workUnit, native]

-- Python emits a dictionary. Both lookup orders must give the same answer
-- and the vocabulary cannot give an existing unit symbol a new meaning.
theorem spelling_keys :
    (Geometry.measureSpellings.map Prod.fst).Nodup ∧
    Geometry.measureSpellings.all (fun p =>
      (Geometry.worksheetScales.lookup p.1).isNone) = true := by decide

theorem plot_unit_spec (role subject src target proposed : String) :
    plotUnit native family role subject src target proposed = true ↔
      (role = "bare" ∧ (src = "" ∧ target = "") ∧ (proposed = "" ∨ proposed = subject)) ∨
      ((src ≠ "" ∧ target ≠ "") ∧
       ((role = "count" ∧ src = target) ∨
        (role = "measure" ∧ (src = target ∨ (family src ≠ "" ∧ family src = family target)))) ∧
       (proposed = "" ∨ proposed = src ∨ proposed = target)) := by
  simp [plotUnit, native]

theorem conversion_requires_measure (role subject src target proposed : String)
    (ok : plotUnit native family role subject src target proposed = true) (changed : src ≠ target) :
    role = "measure" ∧ family src ≠ "" ∧ family src = family target := by
  rcases (plot_unit_spec ..).mp ok with ⟨_, ⟨a,b⟩, _⟩ | ⟨_, named, _⟩
  · exact (changed (a.trans b.symm)).elim
  · simp [changed] at named
    exact named

-- When a channel encodes a partition, equal roles must have equal colors
-- and distinct roles must remain visually distinguishable. The host chooses
-- the available palette after reserving colors for explicit links.
def palette {R B : Type} (pairs : R → ((String × String) → (String × String) → B) → B)
    (equiv : String → String → String → String → B) (marks : R) : B :=
  pairs marks fun a b => equiv a.1 b.1 a.2 b.2

def colors := palette
  (fun (marks : List (String × String)) test =>
    marks.all fun a => marks.all fun b => test a b)
  (fun a b c d => (a == b) == (c == d))

theorem colors_spec (marks : List (String × String)) :
    colors marks = true ↔
      ∀ a ∈ marks, ∀ b ∈ marks, (a.1 = b.1 ↔ a.2 = b.2) := by
  have eqv (a b c d : String) :
      ((a == b) == (c == d)) = true ↔ (a = b ↔ c = d) := by
    rw [beq_iff_eq, Bool.eq_iff_iff]
    simp only [beq_iff_eq]
  simp only [colors, palette, List.all_eq_true, eqv]

def portableColors := palette
  (fun (rows : String) test =>
    "all(" ++ test ("left","a") ("right","b") ++
    " for left, a in " ++ rows ++ " for right, b in " ++ rows ++ ")")
  (fun x y c d => "(" ++ x ++ " == " ++ y ++ ") == (" ++ c ++ " == " ++ d ++ ")")

def python : String :=
  let fields := vocabularies.map fun (key, names) =>
    "    '" ++ key ++ "': ('" ++ String.intercalate "', '" names ++ "'),"
  "# Generated by src/lean/Annotation.lean from Linglib UD. Run python -B -m src.lean write.\n\n" ++
  "from .geometry_rules import MEASURE_SPELLINGS, WORKSHEET_SCALES\nfrom .guard_rules import same_rows\n\n" ++
  "VOCABULARIES = {\n" ++ String.intercalate "\n" fields ++ "\n}\n\n\n" ++
  "def classified(scheme, rows):\n    return " ++ classify portable "scheme" "rows" ++ "\n\n\n" ++
  "def bar_binding(names, order, links):\n    return " ++
    binding portableBindings "names" "order" "links" ++ "\n\n\n" ++
  "def colors(marks):\n    return " ++ portableColors "marks" ++ "\n\n\n" ++
  "def count_caption(role, subject, unit, claim):\n    return " ++
    countCaption portable "role" "subject" "unit" "claim" ++ "\n\n\n" ++
  "def work_unit(role, plotted, work):\n    return " ++
    workUnit portable (fun u => "MEASURE_SPELLINGS.get(" ++ u ++ ", " ++ u ++ ")")
      "role" "plotted" "work" ++ "\n\n\n" ++
  "def plot_unit(role, subject, src, target, proposed):\n    return " ++
    plotUnit portable (fun u => "WORKSHEET_SCALES.get(" ++ u ++ ", ('',))[0]")
      "role" "subject" "src" "target" "proposed" ++ "\n"

end Annotation
