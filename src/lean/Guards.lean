import Lean.Data.Json

/- Decisions over bounded lists of identifiers. Operand extraction belongs
   to the host. Native execution and both portable targets use this catalogue. -/
namespace Guards

def components := ["lamp", "resistor", "switch", "junction", "wire", "positive", "negative"]
def devices := ["lamp", "resistor"]
def nonSwitchRoles := components.erase "switch"
def pathLabelLimit : Nat := 12
def stageLabelLimit : Nat := 24
def sketchCaptionLimit : Nat := 48
def axisLabelLimit : Nat := 8
def seriesNameLimit : Nat := 16
def firstViews := ["figure", "change"]
def views := firstViews ++ ["keep"]
def textKinds := ["text", "note"]
def referenceKinds := ["card", "node", "hub", "box", "circle", "picture", "art"]

-- A private follow-up can be selected but never serialized. Nested drawings
-- have a smaller vocabulary than top-level editable objects.
def primitiveKinds := ["art", "text", "box", "circle", "arrow", "pen", "link"]
def savedKinds := primitiveKinds ++ ["marker", "note", "bar", "dot", "node", "curve",
  "title", "label", "equation", "hub", "vector", "card", "picture"]
def selectableKinds := savedKinds ++ ["followup"]

structure Ops (L B : Type) where
  nonSwitch : L
  both : B → B → B
  either : B → B → B
  subset : L → L → B
  apart : L → L → B
  append : L → L → L
  equal : L → L → B
  uniform : L → L → String → B
  negate : B → B
  distinct : L → B
  single : L → B
  branches : L → B
  bounded : Nat → L → B
  firstViews : L
  allViews : L
  first : L → L
  frameCount : L → B
  sameLength : L → L → B
  pairCount : L → B
  kind : L → List String → B

variable {L B : Type}

def sameIds (o : Ops L B) (xs ys : L) : B :=
  o.both (o.subset xs ys) (o.subset ys xs)

def permutation (o : Ops L B) (names order : L) : B :=
  o.both (o.distinct order) (sameIds o names order)

-- For a rate-defined line the proposed ordinate may be the local
-- signed change. Both alternatives must use the same verified abscissa.
def stageVertex (o : Ops L B) (proposed endpoint delta : L) : B :=
  o.both (o.pairCount endpoint) (o.both (o.pairCount delta)
    (o.both (o.equal (o.first endpoint) (o.first delta))
      (o.either (o.equal proposed endpoint) (o.equal proposed delta))))

def selection (o : Ops L B) (names selected : L) : B :=
  o.both (o.distinct selected) (o.subset selected names)

-- Every computation feeds a later step or a uniquely named visible result.
def resultCoverage (o : Ops L B) (steps used names outputs : L) : B :=
  o.both (o.distinct names)
    (o.both (selection o steps outputs)
      (sameIds o steps (o.append used outputs)))

-- A subject may own several labels and participate in several edges.
-- References may repeat, but each name must have a unique declaration.
def boundReferences (o : Ops L B) (declared refs : L) : B :=
  o.both (o.distinct declared) (o.subset refs declared)

-- Each explanation has exactly the outline appropriate to its status.
-- Deductions from premises do not establish the premises themselves.
def theoremOutline (o : Ops L B) (status sections ideas : L) : B :=
  o.both (o.both (o.branches ideas) (o.distinct ideas))
    (o.either (o.both (o.kind status ["theorem"]) (o.kind sections ["proofSketch"]))
      (o.either (o.both (o.kind status ["conjecture"]) (o.kind sections ["progress"]))
                (o.both (o.kind status ["conditional"]) (o.kind sections ["deduction"]))))

-- Each role has one object type. The selected IDs alone do not establish
-- which of the two objects the placement tool may move.
def placementText (o : Ops L B) (target : L) : B :=
  o.kind target textKinds

def placementPair (o : Ops L B) (target reference : L) : B :=
  o.both (placementText o target) (o.kind reference referenceKinds)

-- The layout is a single tag. Card IDs are the positions which introduce
-- a new card, as distinct from a continuation of the previous step.
def cardSchedule (o : Ops L B) (layout steps cards : L) : B :=
  o.both (o.frameCount steps)
    (o.both (selection o steps cards)
      (o.both (o.frameCount cards)
        (o.either (o.negate (o.uniform layout layout "compare")) (o.pairCount cards))))

-- The schema supplies one action. Preserve the full list until checking
-- the requested IDs against the selection, including duplicate targets.
def editList (o : Ops L B) (action edits : L) : B :=
  let change := o.uniform action action "change"
  let empty := o.apart edits edits
  o.either (o.both change (o.negate empty)) (o.both (o.negate change) empty)

-- A hypothetical switch state is a singleton or the empty list. Adding the
-- target to both snapshots exposes a change to any other switch.
def switchChange (o : Ops L B) (switches target before after requested : L) : B :=
  o.both (o.both (o.single target) (selection o switches target))
    (o.both (o.both (selection o switches before) (selection o switches after))
      (o.both (sameIds o (o.append before target) (o.append after target))
        (o.either (o.both (o.equal requested target) (o.subset target after))
          (o.both (o.apart requested requested) (o.apart target after)))))

-- A query and the graph mode are singleton tags, checked by the schema.
def markDirection (o : Ops L B) (kind mode : L) : B :=
  let symmetric := o.uniform kind kind "neighbors"
  o.either (o.uniform kind kind "none")
    (o.either (o.both symmetric (o.uniform mode mode "undirected"))
      (o.both (o.negate symmetric) (o.uniform mode mode "directed")))

-- Keep ordered context immutable. Facts are canonical, typed rows: order
-- inside a row matters, presentation order between distinct rows does not.
def sameRows (o : Ops L B) (observed expected : L) : B :=
  o.both (o.distinct expected) (permutation o expected observed)

-- A role is a typed input or variable slot. The host encodes one row
-- per slot with its identity, exact operands, source label and unit.
-- Readers may enumerate rows differently. Answers keep the requested order.
def roleProjection (o : Ops L B) (slots declared facts witness requested shown : L) : B :=
  o.both (o.sameLength declared facts)
    (o.both (sameRows o declared slots)
      (o.both (sameRows o witness facts)
        (o.both (selection o slots requested)
          (o.both (o.single (o.first requested)) (o.equal requested shown)))))

-- A premise true in the starting state is not a promise that it survives
-- an intervention. Each requirement and its evidence refer to the same
-- occurrence in one question, paired by the independent reader.
def premiseScope (o : Ops L B) (need support : L) : B :=
  o.either (o.both (o.kind need ["given"]) (o.kind support ["initial", "maintained"]))
    (o.both (o.kind need ["fixed"]) (o.kind support ["maintained"]))

-- Each side denotes a complete expression. An unqualified zero can be
-- the origin of either scale. Equal classes alone do not prove equal units.
def quantityComparison (o : Ops L B) (lhs rhs : L) : B :=
  let valid := fun xs => o.kind xs ["scalar", "measured", "zero"]
  o.both (o.both (valid lhs) (valid rhs))
    (o.either (o.equal lhs rhs) (o.either (o.kind lhs ["zero"]) (o.kind rhs ["zero"])))

-- For a direct rescaling x ↦ kx, the sign of the change is the
-- sign of x(k - 1). Positivity of k alone cannot imply a strict trend.
def scaleTrend (o : Ops L B) (sign factor trend : L) : B :=
  let rising := o.either
    (o.both (o.kind sign ["positive"]) (o.kind factor ["aboveOne"]))
    (o.both (o.kind sign ["negative"]) (o.kind factor ["belowOne"]))
  let falling := o.either
    (o.both (o.kind sign ["negative"]) (o.kind factor ["aboveOne"]))
    (o.both (o.kind sign ["positive"]) (o.kind factor ["belowOne"]))
  let fixed := o.either
    (o.both (o.kind sign ["zero"]) (o.kind factor ["aboveOne", "belowOne", "one", "positive"]))
    (o.both (o.kind factor ["one"]) (o.kind sign ["positive", "negative", "zero", "unknown"]))
  o.either (o.both (o.kind trend ["rises"]) rising)
    (o.either (o.both (o.kind trend ["falls"]) falling) (o.both (o.kind trend ["same"]) fixed))

-- In Σ(wᵢ xᵢ) / Σwᵢ a weight may denote the coefficient wᵢ or
-- the normalized share wᵢ / Σwᵢ. The product wᵢ xᵢ is a contribution.
-- Compare quantity kinds after removing a common normalization. Matching
-- a role alone cannot distinguish a weight from a mislabelled product.
def meanWeight (o : Ops L B) (role named coefficient : L) : B :=
  o.both (o.kind role ["coefficient", "share"])
    (o.both (o.both (o.single named) (o.distinct named)) (o.equal named coefficient))

-- A conflict confined to a quiz may replace that ordered pair exactly
-- once in the host. The surrounding page and its assignment stay fixed.
def quizRevision (o : Ops L B) (field before after original revised : L) : B :=
  o.both (o.kind field ["question", "answer"])
    (o.both (o.equal before after)
      (o.both (o.pairCount original) (o.both (o.pairCount revised)
        (o.negate (o.equal original revised)))))

-- Display scales belong to an explicitly labelled, terminal result. They
-- cannot justify an extra coefficient anywhere else in the calculation.
def ratioDisplay (o : Ops L B) (kind prior factor unit step used : L) : B :=
  o.both (o.both (o.kind kind ["multiply"]) (o.kind prior ["divide"]))
    (o.both (o.apart step used)
      (o.either (o.both (o.kind factor ["100"]) (o.kind unit ["%", "％"]))
        (o.both (o.kind factor ["1000"]) (o.kind unit ["‰"]))))

-- Counts are projected from distinct group memberships, one per subject.
-- A common divisor must agree with every count, including the first.
def uniformMultiplicity (o : Ops L B) (divisor counts : L) : B :=
  o.both (o.single (o.first counts)) (o.single (o.append divisor counts))

-- Each object in a requested scope belongs to exactly one of two roles.
def scopedPartition (o : Ops L B) (scope direct shared : L) : B :=
  sameRows o (o.append direct shared) scope

-- Overlap is legal only at a join between two nonempty sections.
def sameBoundary (o : Ops L B) (left right : L) :=
  o.both (o.pairCount (o.append left right)) (o.equal left right)

-- A connector must have one predecessor and one successor across every
-- occurrence. Never contract a protected device, a loop or a junction.
def inlineStop (o : Ops L B) (node incoming outgoing keep : L) :=
  o.both (o.single incoming) (o.both (o.single outgoing)
    (o.both (o.apart incoming outgoing)
      (o.apart node (o.append keep (o.append incoming outgoing)))))

-- Display intent is a separate fact. It cannot change the physical role
-- of a stop, or turn one shared object into several independent links.
def plainLink (o : Ops L B) (kind display : L) : B :=
  o.both (o.kind kind ["port", "segment"]) (o.kind display ["plainLink", "unspecified"])

def separateLink (o : Ops L B) (ownership kind display : L) : B :=
  o.both (o.kind ownership ["individual"]) (plainLink o kind display)

def objectKind (o : Ops L B) (scope tag : L) : B :=
  o.either (o.both (o.kind scope ["nested"]) (o.kind tag primitiveKinds))
    (o.either (o.both (o.kind scope ["saved"]) (o.kind tag savedKinds))
      (o.both (o.kind scope ["selection"]) (o.kind tag selectableKinds)))

-- Each numbered drawing mark has exactly one role. Parts are additional
-- shapes within a subject. Labels and free notes share the text inventory.
def recognizedMarks (o : Ops L B) (shapes texts edges bodies captions connectors : L) : B :=
  o.both (o.distinct (o.append shapes (o.append texts edges)))
    (o.both (sameRows o shapes bodies)
      (o.both (sameRows o texts captions) (sameRows o edges connectors)))

-- This authorizes a question only. Pending IDs must fill exactly the gaps in
-- the text partition, leaving both other partitions complete.
def pendingCaptions (o : Ops L B) (s t e b c k pending : L) : B :=
  o.both (o.negate (o.subset t c))
    (recognizedMarks o s t e b (o.append c pending) k)

-- A text-only reviewer cites actual displayed passages. ID zero denotes
-- the title when present. Omitted prose cannot be certified by an empty list.
def explanation (o : Ops L B) (status visible cited : L) : B :=
  let present := o.single (o.first cited)
  o.either (o.both (o.kind status ["unrequested"]) (o.negate present))
    (o.both (o.kind status ["supported"]) (o.both present (selection o visible cited)))

-- A possibly omitted input must strictly enlarge the set of magnitudes used
-- without introducing any outside the source. This only permits a question.
def moreGivens (o : Ops L B) (available used : L) : B :=
  o.both (o.subset used available) (o.negate (o.subset available used))

def incompleteGoal (o : Ops L B) (goal givens conditions units available used : L) : B :=
  let eligible := o.either (o.kind givens ["match"])
    (o.both (o.kind givens ["mismatch"]) (moreGivens o available used))
  o.both (o.kind goal ["mismatch"]) (o.both eligible
    (o.both (o.kind conditions ["match","mismatch"]) (o.kind units ["match","mismatch"])))

-- Operand references point strictly backwards in a validated calculator
-- call. If every nonfinal result is used, all paths terminate at the answer.
def continuedSteps (o : Ops L B) (original retained extra prior used : L) : B :=
  o.both (o.equal original retained)
    (o.both (o.negate (o.apart extra extra)) (sameIds o prior used))

def agreement (o : Ops L B) (before after requested witness : L) : B :=
  o.both (o.equal before after) (sameRows o witness requested)

-- Keep the ordered call identity and result together. An empty set of
-- input fields cannot witness a computed answer.
def resultBinding (o : Ops L B) (issued displayed inputs : L) : B :=
  o.both (o.equal issued displayed) (o.both (o.single (o.first inputs)) (o.distinct inputs))

def confirmation (o : Ops L B) (before after requested witness projected : L) : B :=
  o.both (agreement o before after requested witness) (permutation o requested projected)

-- A correction by omission partitions the candidate keys without duplicates.
-- The two independent readings must name exactly the keys that remain.
def confirmedSubset (o : Ops L B) (candidates optional omitted requested witness kept : L) : B :=
  o.both (sameRows o candidates (o.append omitted kept))
    (o.both (selection o optional omitted)
      (o.both (sameRows o requested witness) (permutation o requested kept)))

-- The host projects keys and verdicts from the same rows. Check both
-- cardinality and value so an absent judgement cannot count as approval.
def reviewed (o : Ops L B) (before after requested witness verdicts : L) : B :=
  o.both (agreement o before after requested witness) (o.uniform witness verdicts "match")

-- Equal labels imply equal roles. Within a single source, equal roles
-- also require equal labels. The operands are unordered occurrence pairs.
def captionGroups (o : Ops L B) (subjects classified repeated roles withinSource : L) : B :=
  o.both (sameRows o subjects classified)
    (o.both (selection o roles repeated) (selection o repeated withinSource))

-- Every occurrence has exactly one display decision. Only the visible
-- subset may carry captions and each of those needs its own assessment.
def markDisplay (o : Ops L B) (subjects styled visible assessed : L) : B :=
  o.both (sameRows o styled subjects)
    (o.both (selection o subjects visible) (sameRows o assessed visible))

def terminals (o : Ops L B) (starts ends : L) : B :=
  o.both (o.both (o.single starts) (o.single ends)) (o.apart starts ends)

-- An open distribution has a common origin and several distinct sinks.
-- Only an unobstructed network can be expressed by ordinary directed links.
def distribution (o : Ops L B) (starts ends upstream blocked : L) : B :=
  o.both (o.both (o.single starts) (o.branches ends))
    (o.both (o.distinct ends) (o.both (o.apart ends upstream) (o.apart blocked blocked)))

-- An open physical network may have several roots, with shared downstream
-- segments. A declared origin cannot have an incoming edge, nor can a
-- destination have an outgoing one. Keep the union of immediate legs.
def openTransport (o : Ops L B) (starts ends tails heads blocked paths legs edges : L) : B :=
  let openEnds := o.either (o.branches starts) (distribution o starts ends tails blocked)
  o.both openEnds (o.both (o.apart starts heads) (o.both (o.apart ends tails)
    (o.both (o.apart blocked blocked) (o.both (o.distinct paths) (permutation o legs edges)))))

-- A quotation can also be listed as a plain span. Collapse that overlap
-- only for identical (line, start, stop, role) keys. Each opening has one
-- owner, and another caption at the same quotation range is ambiguous.
def annotationCover (o : Ops L B) (plain quotes openings otherRanges quoteRanges visible : L) :=
  o.both (o.distinct plain) (o.both (o.distinct openings)
    (o.both (o.apart otherRanges quoteRanges) (permutation o (o.append plain quotes) visible)))

-- Infer missing polarity only at the two route endpoints. After inference
-- the sets of IDs with each polarity must be exactly the respective ends.
def polarity (o : Ops L B) (starts ends positive negative : L) : B :=
  o.both (sameIds o starts positive) (sameIds o ends negative)

def loads (o : Ops L B) (devices declared rated : L) : B :=
  o.both (permutation o devices declared) (o.subset rated devices)

-- Factor the two common leads out once. Concatenate branch interiors
-- without deduplicating them, so reuse anywhere invalidates the partition.
def circuitPartition (o : Ops L B) (declared feed branches tail : L) : B :=
  permutation o declared (o.append feed (o.append branches tail))

-- The graph stores a directed pair once. Several routes can traverse
-- that pair, but each (route, source, target) must remain distinguishable.
def routeCover (o : Ops L B) (nodes stops edges legs trips colors : L) : B :=
  o.both (permutation o stops nodes)
    (o.both (permutation o legs edges) (o.both (o.distinct trips) (o.distinct colors)))

def loadedBranch (o : Ops L B) (branch devices : L) : B :=
  o.negate (o.apart branch devices)

-- State belongs to a device on a complete conducting path, even when
-- another path shares that device. No inference about power or brightness.
def poweredOnPath (o : Ops L B) (path blocked device : L) : B :=
  o.both (o.apart path blocked) (o.both (o.single device) (o.subset device path))

-- The partition gives disjoint branch interiors, each with at least
-- one load. Equal counts then give exactly one resistor per branch.
def parallelResistors (o : Ops L B) (starts roles blocked : L) : B :=
  o.both (o.branches starts)
    (o.both (o.uniform starts roles "resistor") (o.apart blocked blocked))

-- An undirected edge has two distinct orientations. Their union must be
-- duplicate-free and cannot carry any direction-dependent obligations.
def simpleEdges (o : Ops L B) (forward reverse requirements : L) : B :=
  o.both (o.distinct (o.append forward reverse)) (o.apart requirements requirements)

-- A row represents one complete observation. Ordered comparison preserves
-- multiplicity. An unordered set must contain distinct observations.
def compareRows (o : Ops L B) (observed expected : L) (ordered : Bool) : B :=
  if ordered then o.equal observed expected
  else sameRows o observed expected

-- After each conversion is checked, a single plot may supply the whole
-- original series or its whole projection. Never select a scale per value.
def plotSeries (o : Ops L B) (observed source displayed : L) : B :=
  o.either (o.equal observed source) (o.equal observed displayed)

def noSwitch (o : Ops L B) (nodes typed roles : L) : B :=
  o.both (sameIds o nodes typed) (o.subset roles o.nonSwitch)

def framing (o : Ops L B) (xs : L) : B :=
  o.both (o.frameCount xs)
    (o.both (o.subset (o.first xs) o.firstViews) (o.subset xs o.allViews))

abbrev Ids := List String

def native : Ops Ids Bool where
  nonSwitch := nonSwitchRoles
  both := (· && ·)
  either := (· || ·)
  subset xs ys := decide (xs ⊆ ys)
  apart xs ys := xs.all fun k => !ys.contains k
  append := (· ++ ·)
  equal xs ys := decide (xs = ys)
  uniform xs ys value := decide (xs.length = ys.length ∧ ∀ y ∈ ys, y = value)
  negate := (!·)
  distinct xs := decide xs.Nodup
  single xs := !xs.isEmpty && xs.all (· == xs.headD "")
  branches xs := xs.any (· != xs.headD "")
  bounded limit xs := xs.all fun x => decide (0 < x.length ∧ x.length ≤ limit)
  firstViews := firstViews
  allViews := views
  first xs := xs.take 1
  frameCount xs := decide (2 ≤ xs.length ∧ xs.length ≤ 6)
  sameLength xs ys := decide (xs.length = ys.length)
  pairCount xs := decide (xs.length = 2)
  kind xs kinds := match xs with
    | [x] => kinds.contains x
    | _ => false

theorem placement_roles (t a : String) :
    placementPair native [t] [a] = true ↔ t ∈ textKinds ∧ a ∈ referenceKinds := by
  simp [placementPair, placementText, native]

theorem placement_roles_asymmetric (t a : String)
    (h : placementPair native [t] [a] = true) :
    placementPair native [a] [t] = false := by
  have member := ((placement_roles t a).mp h).1
  simp [textKinds] at member
  rcases member with rfl | rfl <;> simp [placementPair, placementText, native, referenceKinds]

theorem no_initial_keep (rest : Ids) : framing native ("keep" :: rest) = false := by
  have bad : ¬ (["keep"] : Ids) ⊆ firstViews := by decide
  simp [framing, native, bad]

-- A scalar tool can display exactly one independently identified target.
def oneTarget (o : Ops L B) (targets : L) : B :=
  o.both (o.single (o.first targets)) (o.equal targets (o.first targets))

-- An explicit display instruction needs an excerpt. An unspecified
-- instruction has exactly the empty string as its evidence.
def displayEvidence (o : Ops L B) (display excerpt : L) : B :=
  o.either (o.both (o.kind display ["unspecified"]) (o.kind excerpt [""]))
    (o.both (o.kind display ["plainLink", "showPart"])
      (o.both (oneTarget o excerpt) (o.negate (o.kind excerpt [""]))))

-- Only a discriminator naming the existing typed payload can be redundant.
def redundantTag (o : Ops L B) (keys tag payload : L) : B :=
  o.both (o.kind keys ["type"]) (o.both (oneTarget o payload) (o.equal tag payload))

-- Each path contributes one end component. The host encodes complete typed
-- components, and full paths in order, including ratings and switch states.
def sharedJunction (o : Ops L B) (roles contacts before after : L) : B :=
  o.both (o.branches before)
    (o.both (o.uniform before roles "junction")
      (o.both (o.uniform contacts roles "junction")
        (o.both (o.single contacts) (o.equal before after))))

-- A complete uncertainty reply may be clarified once. A partial reading
-- with other fields is never such a reply.
def uncertainReading (o : Ops L B) (fields status : L) : B :=
  o.both (o.kind fields ["status"]) (o.kind status ["unclear"])

private theorem single_kind (xs : Ids) (k : String) :
    native.kind xs [k] = true ↔ xs = [k] := by
  cases xs with
  | nil => simp [native]
  | cons x rest => cases rest <;> simp [native]

theorem one_target_exact (targets : Ids) :
    oneTarget native targets = true ↔ targets.length = 1 := by
  cases targets with
  | nil => simp [oneTarget, native]
  | cons x rest => simp [oneTarget, native]

theorem redundant_tag_exact (keys tag payload : Ids) :
    redundantTag native keys tag payload = true ↔
      keys = ["type"] ∧ payload.length = 1 ∧ tag = payload := by
  change (native.kind keys ["type"] && (oneTarget native payload && decide (tag = payload))) = true ↔ _
  simp only [Bool.and_eq_true, single_kind, one_target_exact, decide_eq_true_eq]

theorem shared_junction_spec (roles contacts before after : Ids) :
    sharedJunction native roles contacts before after = true ↔
      (∃ row ∈ before, row ≠ before.headD "") ∧
      (before.length = roles.length ∧ ∀ role ∈ roles, role = "junction") ∧
      (contacts.length = roles.length ∧ ∀ role ∈ roles, role = "junction") ∧
      (contacts ≠ [] ∧ ∀ item ∈ contacts, item = contacts.headD "") ∧ before = after := by
  simp [sharedJunction, native]

theorem factor_contact (feed path tail : Ids) (contact : String) :
    feed ++ (contact :: path) ++ tail = (feed ++ [contact]) ++ path ++ tail ∧
    feed ++ (path ++ [contact]) ++ tail = feed ++ path ++ (contact :: tail) := by
  simp [List.append_assoc]

theorem uncertain_reading_exact (fields status : Ids) :
    uncertainReading native fields status = true ↔
      fields = ["status"] ∧ status = ["unclear"] := by
  change (native.kind fields ["status"] && native.kind status ["unclear"]) = true ↔ _
  simp only [Bool.and_eq_true, single_kind]

theorem caption_bound (xs : Ids) (limit : Nat) :
    native.bounded limit xs = true ↔ ∀ x ∈ xs, 0 < x.length ∧ x.length ≤ limit := by
  simp [native]

def quotePairs := ["\"\"", "''", "“”", "‘’", "「」", "『』"]

-- A reader may explicitly wrap a passage in brackets. Only quotation
-- pairs may be restored from the two adjacent source characters.
def passageQuotes := quotePairs ++ ["«»", "‹›", "„“", "‚‘", "„”", "‚’", "»«", "›‹", "〝〞", "〝〟"]
def passageBrackets := ["()", "[]", "{}", "（）", "［］", "｛｝", "【】", "〔〕", "〖〗",
                        "〘〙", "〚〛", "〈〉", "《》", "｢｣", "⟨⟩", "⟪⟫"]

-- Unicode letter classes come from the host. An apostrophe flanked by
-- letters belongs to the text even when the outer closing mark is identical.
def wordApostrophe (o : Ops L B) (mark left right : L) : B :=
  o.both (o.kind mark ["'", "’"]) (o.both (o.kind left ["letter"]) (o.kind right ["letter"]))

theorem word_apostrophe_spec (mark left right : String) :
    wordApostrophe native [mark] [left] [right] = true ↔
      (mark = "'" ∨ mark = "’") ∧ left = "letter" ∧ right = "letter" := by
  simp [wordApostrophe, native]

def passageFrame (o : Ops L B) (pair mode : L) : B :=
  o.either (o.both (o.kind mode ["adjacent"]) (o.kind pair passageQuotes))
    (o.both (o.kind mode ["declared"]) (o.kind pair (passageQuotes ++ passageBrackets)))

theorem passage_frame_spec (pair mode : String) :
    passageFrame native [pair] [mode] = true ↔
      (mode = "adjacent" ∧ pair ∈ passageQuotes) ∨
      (mode = "declared" ∧ (pair ∈ passageQuotes ∨ pair ∈ passageBrackets)) := by
  simp [passageFrame, native]

-- The host supplies the first and last character and the untouched interior.
def captionFrame (o : Ops L B) (pair body confirmed : L) : B :=
  o.both (o.kind pair quotePairs) (o.both (oneTarget o body)
    (o.both (o.bounded sketchCaptionLimit body) (o.equal body confirmed)))

theorem caption_frame_spec (pair body result : String) :
    captionFrame native [pair] [body] [result] = true ↔
      pair ∈ quotePairs ∧ (0 < body.length ∧ body.length ≤ sketchCaptionLimit) ∧ body = result := by
  simp [captionFrame, oneTarget, native]

theorem sketch_caption_bound (captions : Ids) :
    native.bounded sketchCaptionLimit captions = true ↔
      ∀ c ∈ captions, 0 < c.length ∧ c.length ≤ sketchCaptionLimit :=
  caption_bound captions sketchCaptionLimit

theorem axis_label_bound (label : String) :
    native.bounded axisLabelLimit [label] = true ↔
      0 < label.length ∧ label.length ≤ axisLabelLimit := by
  simp [caption_bound]

theorem exact_coverage (xs ys : Ids) :
    sameIds native xs ys = true ↔ xs ⊆ ys ∧ ys ⊆ xs := by
  simp [sameIds, native]

theorem stage_order (names order : Ids) :
    permutation native names order = true ↔
    order.Nodup ∧ names ⊆ order ∧ order ⊆ names := by
  simp [permutation, sameIds, native]

theorem result_coverage_spec (steps used names outputs : Ids) :
    resultCoverage native steps used names outputs = true ↔
      names.Nodup ∧ (outputs.Nodup ∧ outputs ⊆ steps) ∧
      steps ⊆ used ++ outputs ∧ used ++ outputs ⊆ steps := by
  simp only [resultCoverage, selection, sameIds, native, Bool.and_eq_true, decide_eq_true_eq]

theorem stage_vertex_spec (proposed : Ids) (x y t d : String) :
    stageVertex native proposed [x,y] [t,d] = true ↔
      x = t ∧ (proposed = [x,y] ∨ proposed = [x,d]) := by
  by_cases h : x = t <;> simp [stageVertex, native, h]

theorem authorized_selection (names selected : Ids) :
    selection native names selected = true ↔ selected.Nodup ∧ selected ⊆ names := by
  simp [selection, native]

theorem bound_references_spec (declared refs : Ids) :
    boundReferences native declared refs = true ↔ declared.Nodup ∧ refs ⊆ declared := by
  simp [boundReferences, native]

theorem theorem_outline_spec (status sectionName : String) (ideas : Ids) :
    theoremOutline native [status] [sectionName] ideas = true ↔
      ((∃ idea ∈ ideas, idea ≠ ideas.headD "") ∧ ideas.Nodup) ∧
        ((status = "theorem" ∧ sectionName = "proofSketch") ∨
         (status = "conjecture" ∧ sectionName = "progress") ∨
         (status = "conditional" ∧ sectionName = "deduction")) := by
  simp [theoremOutline, native]

theorem card_schedule_spec (layout : String) (steps cards : Ids) :
    cardSchedule native [layout] steps cards = true ↔
      (2 ≤ steps.length ∧ steps.length ≤ 6) ∧ (cards.Nodup ∧ cards ⊆ steps) ∧
      (2 ≤ cards.length ∧ cards.length ≤ 6) ∧ (layout = "compare" → cards.length = 2) := by
  by_cases h : layout = "compare" <;> simp [cardSchedule, selection, native, h]

theorem edit_list_spec (action : String) (edits : Ids) :
    editList native [action] edits = true ↔ (action = "change" ↔ edits ≠ []) := by
  cases edits <;> simp [editList, native]

theorem result_binding_iff (issued displayed inputs : Ids) :
    resultBinding native issued displayed inputs = true ↔
      issued = displayed ∧ inputs ≠ [] ∧ inputs.Nodup := by
  cases inputs <;> simp [resultBinding, native]

-- A key identifies a source position within one scope. Claims that require
-- separate witnesses cannot spend the same position in both roles.
theorem separate_support (left right : Ids) :
    native.apart left right = true ↔ ∀ k ∈ left, k ∉ right := by
  simp [native]

theorem switch_change_scope (switches before after : Ids) (key : String) (opened : Bool)
    (h : switchChange native switches [key] before after (if opened then [key] else []) = true) :
    key ∈ switches ∧ (key ∈ after ↔ opened = true) ∧
      ∀ k, k ≠ key → (k ∈ before ↔ k ∈ after) := by
  simp only [switchChange, show native.both = Bool.and from rfl, Bool.and_eq_true,
    authorized_selection, exact_coverage] at h
  obtain ⟨⟨_, _, allowed⟩, _, ⟨forward, backward⟩, state⟩ := h
  refine ⟨allowed (by simp), ?_, ?_⟩
  · cases opened <;> simp [native] at state ⊢ <;> exact state
  · intro k ne
    constructor
    · intro member
      have := forward (List.mem_append_left [key] member)
      simpa [native, ne] using this
    · intro member
      have := backward (List.mem_append_left [key] member)
      simpa [native, ne] using this

-- Each group is encoded as one canonical row of occurrence IDs. Reordering
-- entire groups preserves membership. Merging or splitting a group does not.
theorem same_rows_spec (observed expected : Ids) :
    sameRows native observed expected = true ↔
      expected.Nodup ∧ observed.Nodup ∧ expected ⊆ observed ∧ observed ⊆ expected := by
  simp [sameRows, permutation, sameIds, native]

theorem role_projection_spec (slots declared facts witness requested shown : Ids) :
    roleProjection native slots declared facts witness requested shown = true ↔
      declared.length = facts.length ∧
      (slots.Nodup ∧ declared.Nodup ∧ slots ⊆ declared ∧ declared ⊆ slots) ∧
      (facts.Nodup ∧ witness.Nodup ∧ facts ⊆ witness ∧ witness ⊆ facts) ∧
      (requested.Nodup ∧ requested ⊆ slots) ∧ requested ≠ [] ∧ requested = shown := by
  have nonempty : native.single (native.first requested) = true ↔ requested ≠ [] := by
    cases requested <;> simp [native]
  have size : native.sameLength declared facts = true ↔ declared.length = facts.length := by simp [native]
  have eq : native.equal requested shown = true ↔ requested = shown := by simp [native]
  simp only [roleProjection, show native.both = Bool.and from rfl, Bool.and_eq_true,
    size, same_rows_spec, authorized_selection, nonempty, eq]

theorem premise_scope_spec (need support : String) :
    premiseScope native [need] [support] = true ↔
      (need = "given" ∧ (support = "initial" ∨ support = "maintained")) ∨
      (need = "fixed" ∧ support = "maintained") := by
  simp [premiseScope, native]

theorem fixed_requires_maintenance (support : String) :
    premiseScope native ["fixed"] [support] = true ↔ support = "maintained" := by
  simp [premise_scope_spec]

theorem quantity_comparison_spec (lhs rhs : String) :
    quantityComparison native [lhs] [rhs] = true ↔
      (lhs = "scalar" ∨ lhs = "measured" ∨ lhs = "zero") ∧
      (rhs = "scalar" ∨ rhs = "measured" ∨ rhs = "zero") ∧
      (lhs = rhs ∨ lhs = "zero" ∨ rhs = "zero") := by
  simp [quantityComparison, native, and_assoc]

-- x has any fixed positive scale denominator, which cancels. n/d is the
-- positive multiplier. Compare the two amounts over the same denominator.
theorem scale_trend_sound (x n d : Int) (_hn : 0 < n) (_hd : 0 < d)
    (sign factor trend : String)
    (hp : sign = "positive" → 0 < x) (hm : sign = "negative" → x < 0)
    (hz : sign = "zero" → x = 0)
    (ha : factor = "aboveOne" → d < n) (hb : factor = "belowOne" → n < d)
    (he : factor = "one" → n = d)
    (ok : scaleTrend native [sign] [factor] [trend] = true) :
    (trend = "rises" ∧ x*d < x*n) ∨ (trend = "falls" ∧ x*n < x*d) ∨
      (trend = "same" ∧ x*n = x*d) := by
  simp [scaleTrend, native] at ok
  rcases ok with ⟨t, (⟨s, f⟩ | ⟨s, f⟩)⟩ | ⟨t, (⟨s, f⟩ | ⟨s, f⟩)⟩ | ⟨t, (⟨s, _⟩ | ⟨f, _⟩)⟩
  · exact .inl ⟨t, Int.mul_lt_mul_of_pos_left (ha f) (hp s)⟩
  · have h := Int.mul_lt_mul_of_pos_left (hb f) (show 0 < -x by have := hm s; omega)
    simp only [Int.neg_mul] at h
    exact .inl ⟨t, by omega⟩
  · have h := Int.mul_lt_mul_of_pos_left (ha f) (show 0 < -x by have := hm s; omega)
    simp only [Int.neg_mul] at h
    exact .inr (.inl ⟨t, by omega⟩)
  · exact .inr (.inl ⟨t, Int.mul_lt_mul_of_pos_left (hb f) (hp s)⟩)
  · exact .inr (.inr ⟨t, by simp [hz s]⟩)
  · exact .inr (.inr ⟨t, by rw [he f]⟩)

theorem mean_weight_spec (role named coefficient : String) :
    meanWeight native [role] [named] [coefficient] = true ↔
      (role = "coefficient" ∨ role = "share") ∧ named = coefficient := by
  simp [meanWeight, native]

theorem quiz_revision_spec (field : String) (before after original revised : Ids) :
    quizRevision native [field] before after original revised = true ↔
      (field = "question" ∨ field = "answer") ∧ before = after ∧
      original.length = 2 ∧ revised.length = 2 ∧ original ≠ revised := by
  simp [quizRevision, native]

theorem ratio_display_spec (op prior factor unit step : String) (used : Ids) :
    ratioDisplay native [op] [prior] [factor] [unit] [step] used = true ↔
      (op = "multiply" ∧ prior = "divide") ∧ step ∉ used ∧
        ((factor = "100" ∧ (unit = "%" ∨ unit = "％")) ∨
         (factor = "1000" ∧ unit = "‰")) := by
  simp [ratioDisplay, native]

theorem uniform_multiplicity_spec (divisor : String) (counts : Ids) :
    uniformMultiplicity native [divisor] counts = true ↔
      counts ≠ [] ∧ ∀ c ∈ counts, c = divisor := by
  cases counts <;> simp [uniformMultiplicity, native]

-- After regrouping a sum by subject, the contributions have the following
-- identity in any common integer scale, including signed quantities.
theorem uniform_contributions (rows : List (Int × Int)) (d : Int)
    (h : ∀ row ∈ rows, row.1 = d) :
    (rows.map fun row => row.1 * row.2).sum = d * (rows.map Prod.snd).sum := by
  induction rows with
  | nil => simp
  | cons row rows ih =>
    have tail : ∀ r ∈ rows, r.1 = d := fun r hr => h r (List.mem_cons_of_mem _ hr)
    simp [h row (by simp), ih tail, Int.mul_add]

theorem same_boundary_spec (a b : String) :
    sameBoundary native [a] [b] = true ↔ a = b := by
  simp [sameBoundary, native]

theorem inline_stop_spec (node : String) (incoming outgoing keep : Ids) :
    inlineStop native [node] incoming outgoing keep = true ↔
      (incoming ≠ [] ∧ ∀ x ∈ incoming, x = incoming.headD "") ∧
      (outgoing ≠ [] ∧ ∀ x ∈ outgoing, x = outgoing.headD "") ∧
      (∀ x ∈ incoming, x ∉ outgoing) ∧
        node ∉ keep ∧ node ∉ incoming ∧ node ∉ outgoing := by
  simp [inlineStop, native, List.all_eq_true, and_assoc]

theorem scoped_partition_spec (scope direct shared : Ids) :
    scopedPartition native scope direct shared = true ↔
      scope.Nodup ∧ (direct ++ shared).Nodup ∧
      scope ⊆ direct ++ shared ∧ direct ++ shared ⊆ scope := by
  exact same_rows_spec (direct ++ shared) scope

-- The host serializes each complete directed path as one unambiguous row.
-- Reordering rows is harmless. Removing even a shared endpoint changes a path.
theorem complete_path_membership (row : Ids → String)
    (faithful : ∀ a b, row a = row b → a = b) (seen proposed : List Ids)
    (ok : sameRows native (seen.map row) (proposed.map row) = true) (path : Ids) :
    path ∈ seen ↔ path ∈ proposed := by
  obtain ⟨_, _, forward, back⟩ := (same_rows_spec ..).mp ok
  have keep (xs ys : List Ids) (sub : xs.map row ⊆ ys.map row) (h : path ∈ xs) :
      path ∈ ys := by
    obtain ⟨p, hp, he⟩ := List.mem_map.mp (sub (List.mem_map.mpr ⟨path, h, rfl⟩))
    exact faithful p path he ▸ hp
  exact ⟨keep seen proposed back, keep proposed seen forward⟩

theorem plain_link_spec (k d : String) :
    plainLink native [k] [d] = true ↔
      k ∈ ["port", "segment"] ∧ d ∈ ["plainLink", "unspecified"] := by
  simp [plainLink, native]

theorem separate_link_spec (a k d : String) :
    separateLink native [a] [k] [d] = true ↔
      a = "individual" ∧ k ∈ ["port", "segment"] ∧ d ∈ ["plainLink", "unspecified"] := by
  simp [separateLink, plainLink, native]

theorem display_evidence_spec (d q : String) :
    displayEvidence native [d] [q] = true ↔
      (d = "unspecified" ∧ q = "") ∨ (d ∈ ["plainLink", "showPart"] ∧ q ≠ "") := by
  simp [displayEvidence, oneTarget, native]

theorem object_kind_spec (s t : String) :
    objectKind native [s] [t] = true ↔
    (s = "nested" ∧ t ∈ primitiveKinds) ∨ (s = "saved" ∧ t ∈ savedKinds) ∨
    (s = "selection" ∧ t ∈ selectableKinds) := by
  simp [objectKind, native]

theorem recognized_marks_exact (s t e b c k : Ids) :
    recognizedMarks native s t e b c k = true ↔
    (s ++ (t ++ e)).Nodup ∧
    (b.Nodup ∧ s.Nodup ∧ b ⊆ s ∧ s ⊆ b) ∧
    (c.Nodup ∧ t.Nodup ∧ c ⊆ t ∧ t ⊆ c) ∧
    (k.Nodup ∧ e.Nodup ∧ k ⊆ e ∧ e ⊆ k) := by
  simp only [recognizedMarks, show native.both = Bool.and from rfl,
    Bool.and_eq_true, same_rows_spec]
  simp [native]

theorem pending_captions_spec (s t e b c k p : Ids) :
    pendingCaptions native s t e b c k p = true ↔
    (¬ t ⊆ c) ∧ recognizedMarks native s t e b (c ++ p) k = true := by
  simp [pendingCaptions, native]

theorem explanation_spec (status : String) (visible cited : Ids) :
    explanation native [status] visible cited = true ↔
    (status = "unrequested" ∧ cited = []) ∨
    (status = "supported" ∧ cited ≠ [] ∧ cited.Nodup ∧ cited ⊆ visible) := by
  cases cited <;> simp [explanation, selection, native, and_assoc]

theorem more_givens_spec (available used : Ids) :
    moreGivens native available used = true ↔ used ⊆ available ∧ ¬available ⊆ used := by
  simp [moreGivens, native]

theorem incomplete_goal_spec (g v c u : String) (available used : Ids) :
    incompleteGoal native [g] [v] [c] [u] available used = true ↔
    g = "mismatch" ∧ (v = "match" ∨
      (v = "mismatch" ∧ used ⊆ available ∧ ¬available ⊆ used)) ∧
    (c = "match" ∨ c = "mismatch") ∧ (u = "match" ∨ u = "mismatch") := by
  simp [incompleteGoal, moreGivens, native]

theorem continued_steps_spec (a b extra prior used : Ids) :
    continuedSteps native a b extra prior used = true ↔
    a = b ∧ extra ≠ [] ∧ prior ⊆ used ∧ used ⊆ prior := by
  cases extra <;> simp [continuedSteps, sameIds, native]

theorem preserves_groups {observed expected : Ids}
    (h : sameRows native observed expected = true) (group : String) :
    group ∈ observed ↔ group ∈ expected := by
  obtain ⟨_, _, forward, back⟩ := (same_rows_spec ..).mp h
  exact ⟨fun p => back p, fun p => forward p⟩

theorem confirmation_spec (before after requested witness projected : Ids) :
    confirmation native before after requested witness projected = true ↔
      before = after ∧ requested.Nodup ∧
      (witness.Nodup ∧ requested ⊆ witness ∧ witness ⊆ requested) ∧
      (projected.Nodup ∧ requested ⊆ projected ∧ projected ⊆ requested) := by
  simp [confirmation, agreement, sameRows, permutation, sameIds, native, and_assoc]

theorem confirmed_coverage {before after requested witness projected : Ids}
    (h : confirmation native before after requested witness projected = true) (k : String) :
    (k ∈ projected ↔ k ∈ requested) ∧ (k ∈ projected ↔ k ∈ witness) := by
  obtain ⟨_, _, ⟨_, rw', wr⟩, _, rp, pr⟩ := (confirmation_spec ..).mp h
  exact ⟨⟨fun x => pr x, fun x => rp x⟩, ⟨fun x => rw' (pr x), fun x => rp (wr x)⟩⟩

theorem confirmed_subset_spec (candidates optional omitted requested witness kept : Ids) :
    confirmedSubset native candidates optional omitted requested witness kept = true ↔
      ((omitted ++ kept).Nodup ∧ candidates.Nodup ∧
        omitted ++ kept ⊆ candidates ∧ candidates ⊆ omitted ++ kept) ∧
      (omitted.Nodup ∧ omitted ⊆ optional) ∧
      (witness.Nodup ∧ requested.Nodup ∧ witness ⊆ requested ∧ requested ⊆ witness) ∧
      (kept.Nodup ∧ requested ⊆ kept ∧ kept ⊆ requested) := by
  simp only [confirmedSubset, show native.both = Bool.and from rfl,
    show native.append = (· ++ ·) from rfl, Bool.and_eq_true,
    same_rows_spec, authorized_selection, stage_order]

theorem absent_from_both {candidates optional omitted requested witness kept : Ids}
    (h : confirmedSubset native candidates optional omitted requested witness kept = true)
    {k : String} (hk : k ∈ omitted) :
    k ∈ optional ∧ k ∉ requested ∧ k ∉ witness := by
  obtain ⟨⟨nd, _⟩, ⟨_, allowed⟩, ⟨_, _, wr, _⟩, _, rk, _⟩ := (confirmed_subset_spec ..).mp h
  have absent : k ∉ kept := fun member => (List.nodup_append.mp nd).2.2 k hk k member rfl
  exact ⟨allowed hk, fun r => absent (rk r), fun w => absent (rk (wr w))⟩

theorem reviewed_spec (before after subjects reviews verdicts : Ids) :
    reviewed native before after subjects reviews verdicts = true ↔
      before = after ∧ subjects.Nodup ∧ reviews.Nodup ∧
      subjects ⊆ reviews ∧ reviews ⊆ subjects ∧ reviews.length = verdicts.length ∧
      ∀ v ∈ verdicts, v = "match" := by
  simp [reviewed, agreement, sameRows, permutation, sameIds, native, and_assoc]

theorem caption_groups_spec (subjects classified repeated roles withinSource : Ids) :
    captionGroups native subjects classified repeated roles withinSource = true ↔
      (classified.Nodup ∧ subjects.Nodup ∧ classified ⊆ subjects ∧ subjects ⊆ classified) ∧
      (repeated.Nodup ∧ repeated ⊆ roles) ∧
      (withinSource.Nodup ∧ withinSource ⊆ repeated) := by
  simp only [captionGroups, show native.both = Bool.and from rfl, Bool.and_eq_true,
    same_rows_spec, authorized_selection]

theorem mark_display_spec (subjects styled visible assessed : Ids) :
    markDisplay native subjects styled visible assessed = true ↔
      (subjects.Nodup ∧ styled.Nodup ∧ subjects ⊆ styled ∧ styled ⊆ subjects) ∧
      (visible.Nodup ∧ visible ⊆ subjects) ∧
      (visible.Nodup ∧ assessed.Nodup ∧ visible ⊆ assessed ∧ assessed ⊆ visible) := by
  simp only [markDisplay, show native.both = Bool.and from rfl, Bool.and_eq_true,
    same_rows_spec, authorized_selection]

theorem circuit_partition_spec (declared feed branches tail : Ids) :
    circuitPartition native declared feed branches tail = true ↔
      let parts := feed ++ (branches ++ tail)
      parts.Nodup ∧ declared ⊆ parts ∧ parts ⊆ declared := by
  exact stage_order _ _

theorem route_cover_spec (nodes stops edges legs trips colors : Ids) :
    routeCover native nodes stops edges legs trips colors = true ↔
    (nodes.Nodup ∧ stops ⊆ nodes ∧ nodes ⊆ stops) ∧
    (edges.Nodup ∧ legs ⊆ edges ∧ edges ⊆ legs) ∧ trips.Nodup ∧ colors.Nodup := by
  simp [routeCover, permutation, sameIds, native]

theorem poweredOnPath_spec (paths : List Ids) (blocked : Ids) (device : String) :
    (paths.any fun path => poweredOnPath native path blocked [device]) = true ↔
      ∃ path ∈ paths, (∀ k ∈ path, k ∉ blocked) ∧ device ∈ path := by
  simp [poweredOnPath, native]

theorem parallelResistors_spec (starts roles blocked : Ids) :
    parallelResistors native starts roles blocked = true ↔
      (∃ x ∈ starts, x ≠ starts.headD "") ∧
      (starts.length = roles.length ∧ ∀ x ∈ roles, x = "resistor") ∧
      ∀ x ∈ blocked, x ∉ blocked := by
  simp [parallelResistors, native]

theorem loaded_branch_spec (branch devices : Ids) :
    loadedBranch native branch devices = true ↔ ∃ id ∈ branch, id ∈ devices := by
  simp [loadedBranch, native]

theorem distribution_sinks {starts ends upstream blocked : Ids}
    (ok : distribution native starts ends upstream blocked = true) :
    ends.Nodup ∧ (∀ x ∈ ends, x ∉ upstream) ∧ blocked = [] := by
  have valid := (Bool.and_eq_true _ _ |>.mp ok).2
  cases blocked <;> simp [native] at valid ⊢
  exact valid

theorem open_transport_spec {starts ends tails heads blocked paths legs edges : Ids}
    (ok : openTransport native starts ends tails heads blocked paths legs edges = true) :
    (∀ x ∈ starts, x ∉ heads) ∧ (∀ x ∈ ends, x ∉ tails) ∧ blocked = [] ∧
    paths.Nodup ∧ edges.Nodup ∧ legs ⊆ edges ∧ edges ⊆ legs := by
  have valid := (Bool.and_eq_true _ _ |>.mp ok).2
  cases blocked <;> simp [native, permutation, sameIds] at valid ⊢
  exact valid

theorem annotation_cover_spec (plain quotes openings others ranges visible : Ids) :
    annotationCover native plain quotes openings others ranges visible = true ↔
    plain.Nodup ∧ openings.Nodup ∧ (∀ r ∈ others, r ∉ ranges) ∧
    visible.Nodup ∧ plain ++ quotes ⊆ visible ∧ visible ⊆ plain ++ quotes := by
  simp [annotationCover, permutation, sameIds, native]

theorem mark_direction_spec (k d : String) :
    markDirection native [k] [d] = true ↔
      k = "none" ∨ (k = "neighbors" ∧ d = "undirected") ∨
        (k ≠ "neighbors" ∧ d = "directed") := by
  simp [markDirection, native]

theorem simple_edges_spec (forward reverse requirements : Ids) :
    simpleEdges native forward reverse requirements = true ↔
    (forward ++ reverse).Nodup ∧ requirements = [] := by
  cases requirements <;> simp [simpleEdges, native]

theorem no_reverse_duplicate {forward reverse requirements : Ids}
    (valid : simpleEdges native forward reverse requirements = true)
    (edge : String) (present : edge ∈ forward) : edge ∉ reverse := by
  have h := ((simple_edges_spec ..).mp valid).1
  exact fun back => (List.nodup_append.mp h).2.2 edge present edge back rfl

theorem plot_series_spec (observed source displayed : Ids) :
    plotSeries native observed source displayed = true ↔
      observed = source ∨ observed = displayed := by
  simp [plotSeries, native]

theorem compare_rows_spec (observed expected : Ids) (ordered : Bool) :
    compareRows native observed expected ordered = true ↔
      if ordered then observed = expected
      else expected.Nodup ∧ observed.Nodup ∧ expected ⊆ observed ∧ observed ⊆ expected := by
  cases ordered
  · exact same_rows_spec observed expected
  · simp [compareRows, native]

-- A categorical bar may use one-based display positions in the draft.
-- Every position must be present in order. The independent label readings
-- must agree, and the distinct label check excludes ambiguous owners.
theorem category_positions_spec (slots names witness : Ids) :
    (compareRows native slots ((List.range names.length).map fun i => toString (i+1)) true = true ∧
     native.distinct names = true ∧ compareRows native names witness true = true) ↔
    (slots = (List.range names.length).map (fun i => toString (i+1)) ∧
     names.Nodup ∧ names = witness) := by
  simp [compareRows, native]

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
  ⟨"object_kind", ["scope", "tag"], fun | [s,t] => some (objectKind o s t) | _ => none⟩,
  ⟨"recognized_marks", ["shapes", "texts", "edges", "bodies", "captions", "connectors"],
    fun | [s,t,e,b,c,k] => some (recognizedMarks o s t e b c k) | _ => none⟩,
  ⟨"pending_captions", ["shapes", "texts", "edges", "bodies", "captions", "connectors", "pending"],
    fun | [s,t,e,b,c,k,p] => some (pendingCaptions o s t e b c k p) | _ => none⟩,
  ⟨"explanation", ["status", "visible", "cited"],
    fun | [s,v,c] => some (explanation o s v c) | _ => none⟩,
  ⟨"more_givens", ["available", "used"],
    fun | [a,b] => some (moreGivens o a b) | _ => none⟩,
  ⟨"incomplete_goal", ["goal", "givens", "conditions", "units", "available", "used"],
    fun | [g,v,c,u,a,b] => some (incompleteGoal o g v c u a b) | _ => none⟩,
  ⟨"continued_steps", ["original", "retained", "extra", "prior", "used"],
    fun | [a,b,e,p,u] => some (continuedSteps o a b e p u) | _ => none⟩,
  ⟨"same_boundary", ["left", "right"],
    fun | [l,r] => some (sameBoundary o l r) | _ => none⟩,
  ⟨"plain_link", ["kind", "display"],
    fun | [k,d] => some (plainLink o k d) | _ => none⟩,
  ⟨"separate_link", ["ownership", "kind", "display"],
    fun | [a,k,d] => some (separateLink o a k d) | _ => none⟩,
  ⟨"display_evidence", ["display", "excerpt"],
    fun | [d,q] => some (displayEvidence o d q) | _ => none⟩,
  ⟨"inline_stop", ["node", "incoming", "outgoing", "keep"],
    fun | [n,i,j,k] => some (inlineStop o n i j k) | _ => none⟩,
  ⟨"scoped_partition", ["scope", "direct", "shared"],
    fun | [s,d,h] => some (scopedPartition o s d h) | _ => none⟩,
  ⟨"bound_references", ["declared", "refs"],
    fun | [d,r] => some (boundReferences o d r) | _ => none⟩,
  ⟨"theorem_outline", ["status", "sections", "ideas"],
    fun | [s,t,i] => some (theoremOutline o s t i) | _ => none⟩,
  ⟨"placement_text", ["target"], fun | [t] => some (placementText o t) | _ => none⟩,
  ⟨"placement_pair", ["target", "reference"],
    fun | [t,a] => some (placementPair o t a) | _ => none⟩,
  ⟨"card_schedule", ["layout", "steps", "cards"],
    fun | [l,s,c] => some (cardSchedule o l s c) | _ => none⟩,
  ⟨"edit_list", ["action", "edits"],
    fun | [a,e] => some (editList o a e) | _ => none⟩,
  ⟨"result_binding", ["issued", "displayed", "inputs"],
    fun | [i,d,a] => some (resultBinding o i d a) | _ => none⟩,
  ⟨"confirmation", ["before", "after", "requested", "witness", "projected"],
    fun | [a,b,r,w,p] => some (confirmation o a b r w p) | _ => none⟩,
  ⟨"confirmed_subset", ["candidates", "optional", "omitted", "requested", "witness", "kept"],
    fun | [c,a,d,r,w,p] => some (confirmedSubset o c a d r w p) | _ => none⟩,
  ⟨"reviewed", ["before", "after", "requested", "witness", "verdicts"],
    fun | [a,b,r,w,v] => some (reviewed o a b r w v) | _ => none⟩,
  ⟨"caption_groups", ["subjects", "classified", "repeated", "roles", "within_source"],
    fun | [s,c,r,g,w] => some (captionGroups o s c r g w) | _ => none⟩,
  ⟨"mark_display", ["subjects", "styled", "visible", "assessed"],
    fun | [s,d,v,a] => some (markDisplay o s d v a) | _ => none⟩,
  ⟨"distinct_ids", ["ids"], fun | [xs] => some (o.distinct xs) | _ => none⟩,
  ⟨"path_labels", ["labels"], fun | [xs] => some (o.bounded pathLabelLimit xs) | _ => none⟩,
  ⟨"stage_labels", ["labels"], fun | [xs] => some (o.bounded stageLabelLimit xs) | _ => none⟩,
  ⟨"one_target", ["targets"], fun | [xs] => some (oneTarget o xs) | _ => none⟩,
  ⟨"redundant_tag", ["keys", "tag", "payload"],
    fun | [k,t,p] => some (redundantTag o k t p) | _ => none⟩,
  ⟨"shared_junction", ["roles", "contacts", "before", "after"],
    fun | [r,c,b,a] => some (sharedJunction o r c b a) | _ => none⟩,
  ⟨"uncertain_reading", ["fields", "status"], fun | [fs, s] => some (uncertainReading o fs s) | _ => none⟩,
  ⟨"series_names", ["names"], fun | [xs] => some (o.bounded seriesNameLimit xs) | _ => none⟩,
  ⟨"word_apostrophe", ["mark", "left", "right"],
    fun | [m,l,r] => some (wordApostrophe o m l r) | _ => none⟩,
  ⟨"passage_frame", ["pair", "mode"], fun | [p,m] => some (passageFrame o p m) | _ => none⟩,
  ⟨"caption_frame", ["pair", "body", "confirmed"],
    fun | [p,b,c] => some (captionFrame o p b c) | _ => none⟩,
  ⟨"sketch_captions", ["captions"], fun | [xs] => some (o.bounded sketchCaptionLimit xs) | _ => none⟩,
  ⟨"axis_labels", ["labels"], fun | [xs] => some (o.bounded axisLabelLimit xs) | _ => none⟩,
  ⟨"framing", ["views"], fun | [xs] => some (framing o xs) | _ => none⟩,
  ⟨"same_ids", ["left", "right"], fun | [x,y] => some (sameIds o x y) | _ => none⟩,
  ⟨"premise_scope", ["need", "support"],
    fun | [n,s] => some (premiseScope o n s) | _ => none⟩,
  ⟨"quantity_comparison", ["lhs", "rhs"],
    fun | [a,b] => some (quantityComparison o a b) | _ => none⟩,
  ⟨"scale_trend", ["sign", "factor", "trend"],
    fun | [s,f,t] => some (scaleTrend o s f t) | _ => none⟩,
  ⟨"mean_weight", ["role", "named", "coefficient"],
    fun | [r,n,c] => some (meanWeight o r n c) | _ => none⟩,
  ⟨"quiz_revision", ["field", "before", "after", "original", "revised"],
    fun | [f,b,a,x,y] => some (quizRevision o f b a x y) | _ => none⟩,
  ⟨"ratio_display", ["kind", "prior", "factor", "unit", "step", "used"],
    fun | [k,p,f,u,s,r] => some (ratioDisplay o k p f u s r) | _ => none⟩,
  ⟨"uniform_multiplicity", ["divisor", "counts"],
    fun | [d,c] => some (uniformMultiplicity o d c) | _ => none⟩,
  ⟨"role_projection", ["slots", "declared", "facts", "witness", "requested", "shown"],
    fun | [s,d,f,w,r,v] => some (roleProjection o s d f w r v) | _ => none⟩,
  ⟨"result_coverage", ["steps", "used", "names", "outputs"],
    fun | [s,u,n,r] => some (resultCoverage o s u n r) | _ => none⟩,
  ⟨"stage_vertex", ["proposed", "endpoint", "delta"],
    fun | [p,f,d] => some (stageVertex o p f d) | _ => none⟩,
  ⟨"selection", ["names", "selected"], fun | [x,y] => some (selection o x y) | _ => none⟩,
  ⟨"switch_change", ["switches", "target", "before", "after", "requested"],
    fun | [s,t,b,a,r] => some (switchChange o s t b a r) | _ => none⟩,
  ⟨"mark_direction", ["kind","mode"], fun | [k,m] => some (markDirection o k m) | _ => none⟩,
  ⟨"permutation", ["names", "order"], fun | [x,y] => some (permutation o x y) | _ => none⟩,
  ⟨"disjoint", ["left", "right"], fun | [x,y] => some (o.apart x y) | _ => none⟩,
  ⟨"branching", ["neighbors"], fun | [xs] => some (o.branches xs) | _ => none⟩,
  ⟨"no_switch", ["nodes", "typed", "roles"],
    fun | [x,y,z] => some (noSwitch o x y z) | _ => none⟩,
  ⟨"terminals", ["starts", "ends"], fun | [x,y] => some (terminals o x y) | _ => none⟩,
  ⟨"distribution", ["starts", "ends", "upstream", "blocked"],
    fun | [s,e,u,b] => some (distribution o s e u b) | _ => none⟩,
  ⟨"open_transport", ["starts","ends","tails","heads","blocked","paths","legs","edges"],
    fun | [s,e,t,h,b,p,l,v] => some (openTransport o s e t h b p l v) | _ => none⟩,
  ⟨"annotation_cover", ["plain","quotes","openings","others","ranges","visible"],
    fun | [p,q,a,b,c,v] => some (annotationCover o p q a b c v) | _ => none⟩,
  ⟨"polarity", ["starts", "ends", "positive", "negative"],
    fun | [x,y,p,n] => some (polarity o x y p n) | _ => none⟩,
  ⟨"circuit_partition", ["declared", "feed", "branches", "tail"],
    fun | [d,f,b,t] => some (circuitPartition o d f b t) | _ => none⟩,
  ⟨"route_cover", ["nodes", "stops", "edges", "legs", "trips", "colors"],
    fun | [n,s,e,l,t,c] => some (routeCover o n s e l t c) | _ => none⟩,
  ⟨"powered_on_path", ["path", "blocked", "device"],
    fun | [p,b,d] => some (poweredOnPath o p b d) | _ => none⟩,
  ⟨"parallel_resistors", ["starts", "roles", "blocked"],
    fun | [s,r,b] => some (parallelResistors o s r b) | _ => none⟩,
  ⟨"loaded_branch", ["branch", "devices"],
    fun | [b,d] => some (loadedBranch o b d) | _ => none⟩,
  ⟨"simple_edges", ["forward", "reverse", "requirements"],
    fun | [f,r,c] => some (simpleEdges o f r c) | _ => none⟩,
  ⟨"ordered_rows", ["observed", "expected"],
    fun | [a,b] => some (compareRows o a b true) | _ => none⟩,
  ⟨"plot_series", ["observed", "source", "displayed"],
    fun | [v,s,d] => some (plotSeries o v s d) | _ => none⟩,
  ⟨"same_rows", ["observed", "expected"],
    fun | [a,b] => some (sameRows o a b) | _ => none⟩,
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
  either a b := "(" ++ a ++ " or " ++ b ++ ")"
  subset a b := "set(" ++ a ++ ") <= set(" ++ b ++ ")"
  apart a b := "set(" ++ a ++ ").isdisjoint(" ++ b ++ ")"
  append a b := "(" ++ a ++ " + " ++ b ++ ")"
  equal a b := a ++ " == " ++ b
  uniform a b value := "len(" ++ a ++ ") == len(" ++ b ++ ") and all(v == \"" ++ value ++ "\" for v in " ++ b ++ ")"
  negate b := "not (" ++ b ++ ")"
  distinct a := "len(set(" ++ a ++ ")) == len(" ++ a ++ ")"
  single a := "len(set(" ++ a ++ ")) == 1"
  branches a := "len(set(" ++ a ++ ")) >= 2"
  bounded n a := "all(0 < len(x) <= " ++ toString n ++ " for x in " ++ a ++ ")"
  firstViews := "FIRST_VIEWS"
  allViews := "STEP_VIEWS"
  first a := a ++ "[:1]"
  frameCount a := "2 <= len(" ++ a ++ ") <= 6"
  sameLength a b := "len(" ++ a ++ ") == len(" ++ b ++ ")"
  pairCount a := "len(" ++ a ++ ") == 2"
  kind a kinds := "len(" ++ a ++ ") == 1 and " ++ a ++ "[0] in " ++ (Lean.toJson kinds).compress

def browserOps : Ops String String where
  nonSwitch := "NON_SWITCH_ROLES"
  both a b := "(" ++ a ++ " && " ++ b ++ ")"
  either a b := "(" ++ a ++ " || " ++ b ++ ")"
  subset a b := a ++ ".every(id => " ++ b ++ ".includes(id))"
  apart a b := a ++ ".every(id => !" ++ b ++ ".includes(id))"
  append a b := a ++ ".concat(" ++ b ++ ")"
  equal a b := a ++ ".length === " ++ b ++ ".length && " ++ a ++ ".every((x, i) => x === " ++ b ++ "[i])"
  uniform a b value := a ++ ".length === " ++ b ++ ".length && " ++ b ++ ".every(v => v === \"" ++ value ++ "\")"
  negate b := "!(" ++ b ++ ")"
  distinct a := "new Set(" ++ a ++ ").size === " ++ a ++ ".length"
  single a := "new Set(" ++ a ++ ").size === 1"
  branches a := "new Set(" ++ a ++ ").size >= 2"
  bounded n a := a ++ ".every(x => x.length > 0 && Array.from(x).length <= " ++ toString n ++ ")"
  firstViews := "FIRST_VIEWS"
  allViews := "STEP_VIEWS"
  first a := a ++ ".slice(0, 1)"
  frameCount a := a ++ ".length >= 2 && " ++ a ++ ".length <= 6"
  sameLength a b := a ++ ".length === " ++ b ++ ".length"
  pairCount a := a ++ ".length === 2"
  kind a kinds := a ++ ".length === 1 && " ++ (Lean.toJson kinds).compress ++ ".includes(" ++ a ++ "[0])"

def emit (browser : Bool) : Except String String := do
  let header := " Generated by src/lean/Guards.lean. Run python -B -m src.lean write.\n"
  let mut result := if browser then "// @ts-check\n//" ++ header else "#" ++ header
  for (name, n) in [("PATH_LABEL_LIMIT", pathLabelLimit), ("STAGE_LABEL_LIMIT", stageLabelLimit),
                    ("SKETCH_CAPTION_LIMIT", sketchCaptionLimit),
                    ("AXIS_LABEL_LIMIT", axisLabelLimit), ("SERIES_NAME_LIMIT", seriesNameLimit)] do
    let value := name ++ " = " ++ toString n
    result := result ++ if browser then "export const " ++ value ++ ";\n" else value ++ "\n"
  for (name, values) in [("COMPONENTS", components), ("DEVICES", devices),
      ("SELECTABLE_KINDS", selectableKinds),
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
