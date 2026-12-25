import Lean.Data.Json

/- Decisions over bounded lists of identifiers. Operand extraction belongs
   to the host. Native execution and both portable targets use this catalogue. -/
namespace Guards

def components := ["lamp", "resistor", "switch", "junction", "wire", "positive", "negative"]
def devices := ["lamp", "resistor"]
def nonSwitchRoles := components.erase "switch"
def pathLabelLimit : Nat := 12
def stageLabelLimit : Nat := 24
def firstViews := ["figure", "change"]
def views := firstViews ++ ["keep"]

structure Ops (L B : Type) where
  nonSwitch : L
  both : B → B → B
  subset : L → L → B
  apart : L → L → B
  distinct : L → B
  single : L → B
  branches : L → B
  bounded : Nat → L → B
  firstViews : L
  allViews : L
  first : L → L
  frameCount : L → B

variable {L B : Type}

def sameIds (o : Ops L B) (xs ys : L) : B :=
  o.both (o.subset xs ys) (o.subset ys xs)

def permutation (o : Ops L B) (names order : L) : B :=
  o.both (o.distinct order) (sameIds o names order)

def selection (o : Ops L B) (names selected : L) : B :=
  o.both (o.distinct selected) (o.subset selected names)

def terminals (o : Ops L B) (starts ends : L) : B :=
  o.both (o.both (o.single starts) (o.single ends)) (o.apart starts ends)

-- Infer missing polarity only at the two route endpoints. After inference
-- the sets of IDs with each polarity must be exactly the respective ends.
def polarity (o : Ops L B) (starts ends positive negative : L) : B :=
  o.both (sameIds o starts positive) (sameIds o ends negative)

def loads (o : Ops L B) (devices declared rated : L) : B :=
  o.both (permutation o devices declared) (o.subset rated devices)

def noSwitch (o : Ops L B) (nodes typed roles : L) : B :=
  o.both (sameIds o nodes typed) (o.subset roles o.nonSwitch)

def framing (o : Ops L B) (xs : L) : B :=
  o.both (o.frameCount xs)
    (o.both (o.subset (o.first xs) o.firstViews) (o.subset xs o.allViews))

abbrev Ids := List String

def native : Ops Ids Bool where
  nonSwitch := nonSwitchRoles
  both := (· && ·)
  subset xs ys := decide (xs ⊆ ys)
  apart xs ys := xs.all fun k => !ys.contains k
  distinct xs := decide xs.Nodup
  single xs := !xs.isEmpty && xs.all (· == xs.headD "")
  branches xs := xs.any (· != xs.headD "")
  bounded limit xs := xs.all fun x => decide (0 < x.length ∧ x.length ≤ limit)
  firstViews := firstViews
  allViews := views
  first xs := xs.take 1
  frameCount xs := decide (2 ≤ xs.length ∧ xs.length ≤ 6)

theorem no_initial_keep (rest : Ids) : framing native ("keep" :: rest) = false := by
  have bad : ¬ (["keep"] : Ids) ⊆ firstViews := by decide
  simp [framing, native, bad]

theorem caption_bound (xs : Ids) (limit : Nat) :
    native.bounded limit xs = true ↔ ∀ x ∈ xs, 0 < x.length ∧ x.length ≤ limit := by
  simp [native]

theorem exact_coverage (xs ys : Ids) :
    sameIds native xs ys = true ↔ xs ⊆ ys ∧ ys ⊆ xs := by
  simp [sameIds, native]

theorem stage_order (names order : Ids) :
    permutation native names order = true ↔
    order.Nodup ∧ names ⊆ order ∧ order ⊆ names := by
  simp [permutation, sameIds, native]

theorem authorized_selection (names selected : Ids) :
    selection native names selected = true ↔ selected.Nodup ∧ selected ⊆ names := by
  simp [selection, native]

theorem cannot_share_terminal (starts ends : Ids) (h : terminals native starts ends = true)
    (k : String) (first : k ∈ starts) : k ∉ ends := by
  have sep := (Bool.and_eq_true_iff.mp h).2
  simpa [native] using (List.all_eq_true.mp sep k first)

theorem loads_accounted (parts declared rated : Ids) :
    loads native parts declared rated = true ↔
    (declared.Nodup ∧ parts ⊆ declared ∧ declared ⊆ parts) ∧ rated ⊆ parts := by
  simp [loads, permutation, sameIds, native]

theorem no_branch_from_repetition (k : String) (n : Nat) :
    native.branches (List.replicate n k) = false := by
  cases n <;> simp [native, List.replicate_succ]

theorem no_inference_with_switch (nodes typed roles : Ids)
    (valid : noSwitch native nodes typed roles = true) : "switch" ∉ roles := by
  have allowed : roles ⊆ nonSwitchRoles := by
    simpa [native] using (Bool.and_eq_true_iff.mp valid).2
  exact fun h => (by decide : "switch" ∉ nonSwitchRoles) (allowed h)

structure Rule (L B : Type) where
  name : String
  params : List String
  apply : List L → Option B

def catalogue (o : Ops L B) : List (Rule L B) := [
  ⟨"distinct_ids", ["ids"], fun | [xs] => some (o.distinct xs) | _ => none⟩,
  ⟨"path_labels", ["labels"], fun | [xs] => some (o.bounded pathLabelLimit xs) | _ => none⟩,
  ⟨"stage_labels", ["labels"], fun | [xs] => some (o.bounded stageLabelLimit xs) | _ => none⟩,
  ⟨"framing", ["views"], fun | [xs] => some (framing o xs) | _ => none⟩,
  ⟨"same_ids", ["left", "right"], fun | [x,y] => some (sameIds o x y) | _ => none⟩,
  ⟨"selection", ["names", "selected"], fun | [x,y] => some (selection o x y) | _ => none⟩,
  ⟨"permutation", ["names", "order"], fun | [x,y] => some (permutation o x y) | _ => none⟩,
  ⟨"disjoint", ["left", "right"], fun | [x,y] => some (o.apart x y) | _ => none⟩,
  ⟨"branching", ["neighbors"], fun | [xs] => some (o.branches xs) | _ => none⟩,
  ⟨"no_switch", ["nodes", "typed", "roles"],
    fun | [x,y,z] => some (noSwitch o x y z) | _ => none⟩,
  ⟨"terminals", ["starts", "ends"], fun | [x,y] => some (terminals o x y) | _ => none⟩,
  ⟨"polarity", ["starts", "ends", "positive", "negative"],
    fun | [x,y,p,n] => some (polarity o x y p n) | _ => none⟩,
  ⟨"loads", ["devices", "declared", "rated"],
    fun | [x,y,z] => some (loads o x y z) | _ => none⟩
]

def check (name : String) (args : List Ids) : Except String Bool := do
  let some rule := (catalogue native).find? (·.name == name) | throw "Unknown guard"
  let some result := rule.apply args | throw "Wrong guard arity"
  return result

def pythonOps : Ops String String where
  nonSwitch := "NON_SWITCH_ROLES"
  both a b := "(" ++ a ++ " and " ++ b ++ ")"
  subset a b := "set(" ++ a ++ ") <= set(" ++ b ++ ")"
  apart a b := "set(" ++ a ++ ").isdisjoint(" ++ b ++ ")"
  distinct a := "len(set(" ++ a ++ ")) == len(" ++ a ++ ")"
  single a := "len(set(" ++ a ++ ")) == 1"
  branches a := "len(set(" ++ a ++ ")) >= 2"
  bounded n a := "all(0 < len(x) <= " ++ toString n ++ " for x in " ++ a ++ ")"
  firstViews := "FIRST_VIEWS"
  allViews := "STEP_VIEWS"
  first a := a ++ "[:1]"
  frameCount a := "2 <= len(" ++ a ++ ") <= 6"

def browserOps : Ops String String where
  nonSwitch := "NON_SWITCH_ROLES"
  both a b := "(" ++ a ++ " && " ++ b ++ ")"
  subset a b := a ++ ".every(id => " ++ b ++ ".includes(id))"
  apart a b := a ++ ".every(id => !" ++ b ++ ".includes(id))"
  distinct a := "new Set(" ++ a ++ ").size === " ++ a ++ ".length"
  single a := "new Set(" ++ a ++ ").size === 1"
  branches a := "new Set(" ++ a ++ ").size >= 2"
  bounded n a := a ++ ".every(x => x.length > 0 && Array.from(x).length <= " ++ toString n ++ ")"
  firstViews := "FIRST_VIEWS"
  allViews := "STEP_VIEWS"
  first a := a ++ ".slice(0, 1)"
  frameCount a := a ++ ".length >= 2 && " ++ a ++ ".length <= 6"

def emit (browser : Bool) : Except String String := do
  let header := " Generated by src/lean/Guards.lean. Run python -B -m src.lean write.\n"
  let mut result := if browser then "// @ts-check\n//" ++ header else "#" ++ header
  for (name, n) in [("PATH_LABEL_LIMIT", pathLabelLimit), ("STAGE_LABEL_LIMIT", stageLabelLimit)] do
    let value := name ++ " = " ++ toString n
    result := result ++ if browser then "export const " ++ value ++ ";\n" else value ++ "\n"
  for (name, values) in [("COMPONENTS", components), ("DEVICES", devices),
      ("NON_SWITCH_ROLES", nonSwitchRoles), ("FIRST_VIEWS", firstViews), ("STEP_VIEWS", views)] do
    let items := String.intercalate ", " (values.map fun v => "\"" ++ v ++ "\"")
    result := result ++ if browser then
      "export const " ++ name ++ " = Object.freeze([" ++ items ++ "]);\n"
    else name ++ " = (" ++ items ++ ")\n"
  for rule in catalogue (if browser then browserOps else pythonOps) do
    let some body := rule.apply rule.params | throw ("Invalid parameters of " ++ rule.name)
    let signature := rule.name ++ "(" ++ String.intercalate ", " rule.params ++ ")"
    if browser then
      result := result ++ "\n/**\n" ++ String.join (rule.params.map fun p =>
        " * @param {readonly string[]} " ++ p ++ "\n") ++ " */\nexport function " ++
        signature ++ " {\n  return " ++ body ++ ";\n}\n"
    else
      result := result ++ "\n\ndef " ++ signature ++ ":\n    return " ++ body ++ "\n"
  return result

end Guards
