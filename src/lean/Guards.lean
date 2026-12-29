import Lean.Data.Json

/- Decisions over bounded lists of identifiers. Operand extraction belongs
   to the host. Native execution and both portable targets use this catalogue. -/
namespace Guards

def components := ["lamp", "resistor", "switch", "junction", "wire", "positive", "negative"]
def devices := ["lamp", "resistor"]
-- Only exact multiplication admits the factor permutation in Geometry.
def productOperations := ["multiply"]
-- Bound the expanded source leaves independently of the calculator step limit.
def productLimit : Nat := 16
def repetitions := (List.range (productLimit - 1)).map fun i => toString (i + 2)
def nonSwitchRoles := components.erase "switch"
-- Class topics share the input budget of Draw and Chat. Count Unicode
-- scalar values in the complete source before sending or saving it.
def classTopicLimit : Nat := 600
-- Independent requests may inspect a short prefix of the pending IDs.
-- This bounds the number of judgments per call, not the size of the page.
def reviewBatchLimit : Nat := 3
def pathLabelLimit : Nat := 12
def stageLabelLimit : Nat := 24
def sketchCaptionLimit : Nat := 48
def axisLabelLimit : Nat := 8
def seriesNameLimit : Nat := 16
-- A directionally unrestricted input calls for both directions of effect.
def openChanges := ["vary"]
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
  openChanges : L
  firstViews : L
  allViews : L
  first : L → L
  batchCount : Nat → L → B
  frameCount : L → B
  pairCount : L → B
  kind : L → List String → B

variable {L B : Type}

-- A calculation can expose its solution in a teaching example or a
-- deliberately opened answer. During recall, every public cue is a prompt.
def solutionVisible (o : Ops L B) (layout channel : L) : B :=
  o.either (o.kind channel ["answer"])
    (o.both (o.kind channel ["example", "narration"])
      (o.negate (o.kind layout ["recall"])))

-- Only whole confirmed result names may identify quantities in a
-- generated worksheet heading. A role without quantities remains possible.
def worksheetHeading (o : Ops L B) (bound shown heading : L) : B :=
  o.both (o.bounded 90 heading) (o.equal bound shown)

def sameIds (o : Ops L B) (xs ys : L) : B :=
  o.both (o.subset xs ys) (o.subset ys xs)

def permutation (o : Ops L B) (names order : L) : B :=
  o.both (o.distinct order) (sameIds o names order)

def selection (o : Ops L B) (names selected : L) : B :=
  o.both (o.distinct selected) (o.subset selected names)

-- A displayed port must have its own caption and a directed connection
-- at that subject. In particular two ports cannot reuse one endpoint.
-- Faces are the perpendicular projections of a caption onto its device.
-- A contact must coincide with one projection without covering the caption.
def portAnchor (o : Ops L B) (faces endpoint caption : L) : B :=
  o.both (o.subset endpoint faces) (o.apart endpoint caption)

-- A repeated caption must lie in exactly its specified device. If the
-- renderer already declares an owner, it must identify that device too.
def portOccurrence (o : Ops L B) (owner containers assigned : L) : B :=
  o.both (o.equal owner containers) (selection o owner assigned)

def portBindings (o : Ops L B) (contacts required notes captions : L) : B :=
  o.both (selection o contacts required) (selection o notes captions)

-- The host projects straight strokes onto the rectangle's four sides.
-- One side may be interrupted by an opening between its two corners.
def frameOutline (o : Ops L B) (corners visited sides traced : L) : B :=
  o.both (permutation o corners visited) (permutation o sides traced)

-- Every intermediate must feed a later step or be a named output. A
-- requested intermediate can do both. References already point backwards.
def resultCoverage (o : Ops L B) (steps used names outputs : L) : B :=
  o.both (o.distinct names)
    (o.both (selection o steps outputs)
      (sameIds o steps (o.append used outputs)))

-- References point strictly backwards, so the dependency closure is the
-- unique subset containing exactly the outputs and their transitive inputs.
-- The host restores the original IDs before comparing retained instructions.
def projectedPlan (o : Ops L B) (available kept deps outputs witness before after : L) : B :=
  o.both (selection o available kept)
    (o.both (selection o kept outputs)
      (o.both (sameIds o kept (o.append deps outputs))
        (o.both (o.equal outputs witness) (o.equal before after))))

-- Each literal occurrence in a worksheet has its own ID. A cited
-- intermediate expands to its input occurrences. Shared subexpressions may
-- repeat in that expansion, but the result cannot be its own explanation.
def dependencyCoverage (o : Ops L B) (result available cited required expanded : L) : B :=
  o.both (o.batchCount 1 result)
    (o.both (selection o available cited)
      (o.both (o.apart result cited)
        (o.both (o.single (o.first cited))
          (o.both (o.single (o.first required)) (sameIds o required expanded)))))

-- One optional display unit may be omitted in a generated named plan
-- only when empty or already represented by a per-output unit.
def coveredUnit (o : Ops L B) (shared units : L) : B :=
  o.both (o.both (o.single shared) (o.distinct shared))
    (o.either (o.kind shared [""]) (o.subset shared units))

-- A subject may own several labels and participate in several edges.
-- References may repeat, but each name must have a unique declaration.
def boundReferences (o : Ops L B) (declared refs : L) : B :=
  o.both (o.distinct declared) (o.subset refs declared)

-- Each role has one object type. The selected IDs alone do not establish
-- which of the two objects the placement tool may move.
def placementText (o : Ops L B) (target : L) : B :=
  o.kind target textKinds

-- A fresh edit reading must match the entire typed command for the same scene.
def editAgreement (o : Ops L B) (before after allowed refs proposed confirmed : L) : B :=
  o.both (o.equal before after)
    (o.both (o.distinct allowed)
      (o.both (selection o allowed refs)
        (o.both (o.batchCount 1 proposed) (o.equal proposed confirmed))))

-- Endpoints are opaque object IDs or serialized local coordinate pairs.
def reversedDirection (o : Ops L B) (kind tail head newTail newHead : L) : B :=
  o.both (o.kind kind ["link", "arrow"])
    (o.both (o.batchCount 1 tail)
      (o.both (o.batchCount 1 head)
        (o.both (o.negate (o.equal tail head))
          (o.both (o.equal tail newHead) (o.equal head newTail)))))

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

-- Each object in a requested scope belongs to exactly one of two roles.
def scopedPartition (o : Ops L B) (scope direct shared : L) : B :=
  sameRows o (o.append direct shared) scope

-- The host identifies occurrences by their typed paths. An omitted branch
-- is one occurrence. A surviving branch carries its exact serialized value.
def cleanContext (o : Ops L B) (scope hidden kept shown before after : L) : B :=
  o.both (scopedPartition o scope hidden kept)
    (o.both (o.apart hidden shown)
      (o.both (o.equal kept shown) (o.equal before after)))

-- One quiz question is the task and one answer is the candidate.
-- The host encodes each role with its occurrence ID and exact content.
def quizBinding (o : Ops L B) (scope questions answers reference before after : L) : B :=
  o.both (o.batchCount 1 questions)
    (o.both (o.batchCount 1 answers)
      (o.both (scopedPartition o scope (o.append questions answers) reference)
        (o.equal before after)))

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

-- A system row includes the two (variable, coefficient) pairs and its
-- right-hand side. Equations may be reordered, requested answers may not.
def systemBinding (o : Ops L B) (names wanted checked rows witness issued : L) : B :=
  o.both (o.pairCount names)
    (o.both (o.distinct names)
      (o.both (o.negate (o.apart wanted wanted))
        (o.both (selection o names wanted)
          (o.both (o.pairCount rows) (confirmation o wanted checked rows witness issued)))))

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

-- Only the requested prefix may be discharged. A reply can reorder the
-- rows, but cannot borrow a later ID, drop a judgment or change the page.
def reviewBatch (o : Ops L B) (before after pending requested rest witness : L) : B :=
  o.both (o.distinct pending)
    (o.both (o.equal pending (o.append requested rest))
      (o.both (o.batchCount reviewBatchLimit requested)
        (agreement o before after requested witness)))

-- A cited contradiction may nominate just one independently writable field.
-- Occurrences include the request and protected fields. Duplicates, an unclear
-- judgment or a dispute about units can never nominate a field.
def premiseDispute (o : Ops L B) (goal givens conditions : L) : B :=
  o.both (o.kind goal ["match"])
    (o.either
      (o.both (o.kind givens ["mismatch"]) (o.kind conditions ["match", "mismatch"]))
      (o.both (o.kind givens ["match"]) (o.kind conditions ["mismatch"])))

def draftDispute (o : Ops L B) (goal givens conditions units occurrences : L) : B :=
  o.both (o.kind units ["match"])
    (o.both (premiseDispute o goal givens conditions)
      (o.kind occurrences ["answer", "notes", "example"]))

-- A continuation may nominate a single passage for a second independent
-- reading. A goal objection never makes the lesson objective writable.
def continuationDispute (o : Ops L B) (goal givens conditions units occurrences : L) : B :=
  o.both (o.kind occurrences ["answer", "notes", "example", "step"])
    (o.both (o.kind units ["match"])
      (o.either
        (o.both (o.kind goal ["mismatch"])
          (o.both (o.kind givens ["match"]) (o.kind conditions ["match", "mismatch"])))
        (premiseDispute o goal givens conditions)))

-- An isolated edit needs a single rejected requirement, the same independent
-- rejection on the frozen passage, and exactly one writable occurrence.
-- A quiz may be rephrased but never assigned a new objective.
def lessonObjection (o : Ops L B) (before after disputed verdict witness result hits : L) : B :=
  o.both (o.equal before after)
    (o.both (o.equal disputed witness)
      (o.both (o.kind verdict ["mismatch"])
        (o.both (o.equal verdict result)
          (o.either
            (o.both (o.kind hits ["step", "notes", "answer", "example"])
              (o.kind disputed ["goal", "givens", "conditions", "brevity", "novelty", "leakage", "factual"]))
            (o.either
              (o.both (o.kind hits ["question"])
                (o.kind disputed ["brevity", "leakage", "factual"]))
              (o.both (o.kind hits ["step", "question"])
                (o.kind disputed ["selection"])))))))

-- An unresolved axis cannot authorize a change, even with a veto on the other.
def definiteObjection (o : Ops L B) (verdict scope : L) : B :=
  o.either (o.both (o.kind verdict ["mismatch"]) (o.kind scope ["supported", "assumption"]))
    (o.both (o.kind verdict ["match"]) (o.kind scope ["assumption"]))

-- Both readers have already ruled out the claim on one axis. The other
-- axis remains unresolved. This permits discarding the claim, never approval.
def confirmedRejection (o : Ops L B) (oldVerdict oldScope verdict scope : L) : B :=
  o.both (o.equal oldVerdict verdict) (o.both (o.equal oldScope scope)
    (o.either (o.both (o.kind verdict ["mismatch"]) (o.kind scope ["unclear"]))
              (o.both (o.kind verdict ["unclear"]) (o.kind scope ["assumption"]))))

-- A second reader can reverse a veto while completing the other
-- axis. Such a draft must be discarded, even if the new row is positive.
def reversedVeto (o : Ops L B) (priorVerdict priorScope verdict scope : L) : B :=
  o.both (o.both (o.kind verdict ["match"]) (o.kind scope ["supported"]))
    (o.either (o.both (o.kind priorVerdict ["mismatch"]) (o.kind priorScope ["unclear"]))
              (o.both (o.kind priorVerdict ["unclear"]) (o.kind priorScope ["assumption"])))

-- A quiz key must answer every requested target in the same task.
-- A two-sided question can also be answered by one law valid in both directions.
def quizCoverage (o : Ops L B) (before after targets covered roles demand extent : L) : B :=
  o.both (agreement o before after targets covered)
    (o.both (o.negate (o.apart targets targets))
      (o.both (o.kind demand ["one", "both"])
        (o.either (o.kind extent ["both"])
          (o.both (o.apart roles o.openChanges)
            (o.both (o.kind demand ["one"]) (o.kind extent ["one"]))))))

-- A sufficient condition alone cannot establish a requirement or a guarantee.
def quizSupport (o : Ops L B) (conditions necessity guarantee : L) : B :=
  o.both (o.kind conditions ["supported"])
    (o.both (o.kind necessity ["absent", "justified"])
      (o.kind guarantee ["absent", "justified"]))

-- Each reviewed statement must hold throughout the domain it asserts.
-- Project the verdict and scope from the same row in the witness order.
def groundedReview (o : Ops L B) (before after requested witness verdicts scopes : L) : B :=
  o.both (reviewed o before after requested witness verdicts)
    (o.uniform witness scopes "supported")

-- A checkpoint binds the exact input projection and the ordered assignment.
-- Only the witness rows may be permuted. An empty review proves nothing.
def reviewCheckpoint (o : Ops L B) (saved current assigned requested witness verdicts scopes : L) : B :=
  o.both (o.equal assigned requested)
    (o.both (o.batchCount reviewBatchLimit requested)
      (groundedReview o saved current requested witness verdicts scopes))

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

-- An undirected edge has two distinct orientations. Their union must be
-- duplicate-free and cannot carry any direction-dependent obligations.
def simpleEdges (o : Ops L B) (forward reverse requirements : L) : B :=
  o.both (o.distinct (o.append forward reverse)) (o.apart requirements requirements)

-- A row represents one complete observation. Ordered comparison preserves
-- multiplicity. An unordered set must contain distinct observations.
-- For a rate-defined line the proposed ordinate may be the local
-- signed change. Both alternatives must use the same verified abscissa.
def stageVertex (o : Ops L B) (proposed endpoint delta : L) : B :=
  o.both (o.pairCount endpoint) (o.both (o.pairCount delta)
    (o.both (o.equal (o.first endpoint) (o.first delta))
      (o.either (o.equal proposed endpoint) (o.equal proposed delta))))

def compareRows (o : Ops L B) (observed expected : L) (ordered : Bool) : B :=
  if ordered then o.equal observed expected
  else sameRows o observed expected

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
  openChanges := openChanges
  firstViews := firstViews
  allViews := views
  first xs := xs.take 1
  batchCount limit xs := decide (0 < xs.length ∧ xs.length ≤ limit)
  frameCount xs := decide (2 ≤ xs.length ∧ xs.length ≤ 6)
  pairCount xs := decide (xs.length = 2)
  kind xs kinds := match xs with
    | [x] => kinds.contains x
    | _ => false

theorem solution_visible_spec (layout channel : String) :
    solutionVisible native [layout] [channel] = true ↔
      channel = "answer" ∨ (channel = "example" ∨ channel = "narration") ∧ layout ≠ "recall" := by
  simp [solutionVisible, native]

theorem recall_no_solution (channel : String) (closed : channel ≠ "answer") :
    solutionVisible native ["recall"] [channel] = false := by
  simp [solutionVisible, native, closed]

theorem worksheet_heading_spec (bound shown : Ids) (heading : String) :
    worksheetHeading native bound shown [heading] = true ↔
      (0 < heading.length ∧ heading.length ≤ 90) ∧ bound = shown := by
  simp [worksheetHeading, native]

theorem port_anchor_spec (faces : Ids) (point label : String) :
    portAnchor native faces [point] [label] = true ↔ point ∈ faces ∧ point ≠ label := by
  simp [portAnchor, native]

theorem port_occurrence_spec (owner : String) (containers assigned : Ids) :
    portOccurrence native [owner] containers assigned = true ↔
      [owner] = containers ∧ assigned.Nodup ∧ assigned ⊆ [owner] := by
  simp only [portOccurrence, selection, native, Bool.and_eq_true, decide_eq_true_eq]

theorem port_bindings_spec (contacts required notes captions : Ids) :
    portBindings native contacts required notes captions = true ↔
      (required.Nodup ∧ required ⊆ contacts) ∧ (captions.Nodup ∧ captions ⊆ notes) := by
  simp only [portBindings, selection, native, Bool.and_eq_true, decide_eq_true_eq]

theorem frame_outline_spec (corners visited sides traced : Ids) :
    frameOutline native corners visited sides traced = true ↔
      (visited.Nodup ∧ corners ⊆ visited ∧ visited ⊆ corners) ∧
      (traced.Nodup ∧ sides ⊆ traced ∧ traced ⊆ sides) := by
  simp only [frameOutline, permutation, sameIds, native, Bool.and_eq_true, decide_eq_true_eq]

theorem result_coverage_spec (steps used names outputs : Ids) :
    resultCoverage native steps used names outputs = true ↔
      names.Nodup ∧ (outputs.Nodup ∧ outputs ⊆ steps) ∧
      steps ⊆ used ++ outputs ∧ used ++ outputs ⊆ steps := by
  simp only [resultCoverage, selection, sameIds, native, Bool.and_eq_true, decide_eq_true_eq]

theorem projected_plan_spec (available kept deps outputs witness before after : Ids) :
    projectedPlan native available kept deps outputs witness before after = true ↔
      (kept.Nodup ∧ kept ⊆ available) ∧ (outputs.Nodup ∧ outputs ⊆ kept) ∧
      (kept ⊆ deps ++ outputs ∧ deps ++ outputs ⊆ kept) ∧
      outputs = witness ∧ before = after := by
  simp only [projectedPlan, selection, sameIds, native, Bool.and_eq_true, decide_eq_true_eq]

theorem dependency_coverage_spec (result : String) (available cited required expanded : Ids) :
    dependencyCoverage native [result] available cited required expanded = true ↔
      (cited.Nodup ∧ cited ⊆ available) ∧ result ∉ cited ∧ cited ≠ [] ∧
      required ≠ [] ∧ required ⊆ expanded ∧ expanded ⊆ required := by
  cases cited <;> cases required <;>
    simp [dependencyCoverage, selection, sameIds, native, and_assoc]

theorem dependency_missing {result input : String} {available cited required expanded : Ids}
    (needed : input ∈ required) (absent : input ∉ expanded) :
    dependencyCoverage native [result] available cited required expanded ≠ true := by
  intro ok
  exact absent (((dependency_coverage_spec ..).mp ok).2.2.2.2.1 needed)

theorem covered_unit_spec (label : String) (units : Ids) :
    coveredUnit native [label] units = true ↔ label = "" ∨ label ∈ units := by
  simp [coveredUnit, native]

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

def classTopic (o : Ops L B) (topic : L) : B :=
  o.both (oneTarget o topic) (o.bounded classTopicLimit topic)

theorem class_topic_spec (xs : Ids) :
    classTopic native xs = true ↔
      xs.length = 1 ∧ ∀ x ∈ xs, 0 < x.length ∧ x.length ≤ classTopicLimit := by
  change (oneTarget native xs && native.bounded classTopicLimit xs) = true ↔ _
  simp only [Bool.and_eq_true, one_target_exact, caption_bound]

def quotePairs := ["\"\"", "''", "“”", "‘’", "「」", "『』"]

-- An omitted frame can only be recovered from adjacent quotation marks.
-- Brackets and title marks require an explicit declaration by the reader.
def passageQuotes := quotePairs ++ ["«»", "‹›", "„“", "‚‘", "„”", "‚’", "»«", "›‹", "〝〞", "〝〟"]
def passageBrackets := ["()", "[]", "{}", "（）", "［］", "｛｝", "【】", "〔〕", "〖〗",
                        "〘〙", "〚〛", "〈〉", "《》", "｢｣", "⟨⟩", "⟪⟫"]

def passageFrame (o : Ops L B) (pair mode : L) : B :=
  o.either (o.both (o.kind mode ["adjacent"]) (o.kind pair passageQuotes))
    (o.both (o.kind mode ["declared"]) (o.kind pair (passageQuotes ++ passageBrackets)))

theorem passage_frame_spec (pair mode : String) :
    passageFrame native [pair] [mode] = true ↔
      (mode = "adjacent" ∧ pair ∈ passageQuotes) ∨
      (mode = "declared" ∧ (pair ∈ passageQuotes ∨ pair ∈ passageBrackets)) := by
  simp [passageFrame, native]

-- A point difference is defined only on the same affine axis.
def coordinateDifference (o : Ops L B) (kind left right : L) : B :=
  o.both (o.kind kind ["subtract"]) (o.both (oneTarget o left) (o.equal left right))

theorem coordinate_difference_spec (kind : String) (left right : Ids) :
    coordinateDifference native [kind] left right = true ↔
      kind = "subtract" ∧ left.length = 1 ∧ left = right := by
  cases left with
  | nil => simp [coordinateDifference, oneTarget, native]
  | cons x tail =>
    cases tail <;> simp [coordinateDifference, oneTarget, native]

-- An empty sequence places no constraint on evaluation. Otherwise both
-- readers must identify the same distinct output positions in the same
-- order, and the subsequence of work for those outputs must agree.
def workingOrder (o : Ops L B) (outputs first second actual : L) : B :=
  o.both (selection o outputs first) (o.both (o.negate (oneTarget o first))
    (o.both (o.equal first second) (o.equal first actual)))

theorem working_order_spec (os a b xs : Ids) :
    workingOrder native os a b xs = true ↔
      (a.Nodup ∧ a ⊆ os) ∧ a.length ≠ 1 ∧ a = b ∧ a = xs := by
  cases a with
  | nil => simp [workingOrder, selection, oneTarget, native]
  | cons x xs =>
    cases xs <;> simp [workingOrder, selection, oneTarget, native]

-- A scale may be checked at each complete product if its intermediate
-- is private and every use is once in a named multiplication.
def scaleProducts (o : Ops L B) (prior visible uses kinds : L) : B :=
  o.both (o.apart prior visible) (o.both (o.single (o.first uses))
    (o.both (selection o visible uses) (o.uniform uses kinds "multiply")))

theorem scale_products_spec (prior : String) (visible uses kinds : Ids) :
    scaleProducts native [prior] visible uses kinds = true ↔
      prior ∉ visible ∧ uses ≠ [] ∧ (uses.Nodup ∧ uses ⊆ visible) ∧
      (uses.length = kinds.length ∧ ∀ k ∈ kinds, k = "multiply") := by
  cases uses <;> simp [scaleProducts, selection, native]

-- A private product or quotient can feed the reciprocal operation.
-- The sole use must be the specified operand. A published intermediate
-- has its own unit obligations and cannot carry an implicit factor.
def reciprocalPair (o : Ops L B) (first second prior visible uses target : L) : B :=
  o.both (o.either
    (o.both (o.kind first ["multiply"]) (o.kind second ["divide"]))
    (o.both (o.kind first ["divide"]) (o.kind second ["multiply"])))
    (o.both (o.apart prior visible) (o.equal uses target))

theorem reciprocal_pair_spec (a b prior target : String) (visible uses : Ids) :
    reciprocalPair native [a] [b] [prior] visible uses [target] = true ↔
      ((a = "multiply" ∧ b = "divide") ∨ (a = "divide" ∧ b = "multiply")) ∧
      prior ∉ visible ∧ uses = [target] := by
  simp [reciprocalPair, native]

-- Unicode categories come from the host. An automatic break cannot
-- strand an opening mark or detach a closing mark from its base.
def opensLinePair := ["Ps", "Pi"]
def followsBase := ["Pe", "Pf", "Po", "Mn", "Mc", "Me"]

def wrapBoundary (o : Ops L B) (left right : L) : B :=
  o.both (o.negate (o.kind left opensLinePair)) (o.negate (o.kind right followsBase))

theorem wrap_boundary_spec (left right : String) :
    wrapBoundary native [left] [right] = true ↔
      left ∉ opensLinePair ∧ right ∉ followsBase := by
  simp [wrapBoundary, native]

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

theorem authorized_selection (names selected : Ids) :
    selection native names selected = true ↔ selected.Nodup ∧ selected ⊆ names := by
  simp [selection, native]

theorem bound_references_spec (declared refs : Ids) :
    boundReferences native declared refs = true ↔ declared.Nodup ∧ refs ⊆ declared := by
  simp [boundReferences, native]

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

theorem edit_agreement_spec (before after allowed refs proposed confirmed : Ids) :
    editAgreement native before after allowed refs proposed confirmed = true ↔
      before = after ∧ allowed.Nodup ∧ (refs.Nodup ∧ refs ⊆ allowed) ∧
      (0 < proposed.length ∧ proposed.length ≤ 1) ∧ proposed = confirmed := by
  simp [editAgreement, selection, native, and_assoc]

theorem reversed_direction_endpoints {kind tail head newTail newHead : Ids}
    (ok : reversedDirection native kind tail head newTail newHead = true) :
    tail ≠ head ∧ newTail = head ∧ newHead = tail := by
  simp [reversedDirection, native, and_assoc] at ok
  grind

theorem quiz_binding_spec (scope questions answers reference before after : Ids) :
    quizBinding native scope questions answers reference before after = true ↔
      (0 < questions.length ∧ questions.length ≤ 1) ∧
      (0 < answers.length ∧ answers.length ≤ 1) ∧
      (scope.Nodup ∧ (questions ++ answers ++ reference).Nodup ∧
       scope ⊆ questions ++ answers ++ reference ∧
       questions ++ answers ++ reference ⊆ scope) ∧ before = after := by
  simp [quizBinding, scopedPartition, sameRows, permutation, sameIds, native, and_assoc]

theorem quiz_binding_separates {scope reference before after : Ids} {q a : String}
    (ok : quizBinding native scope [q] [a] reference before after = true) :
    q ≠ a ∧ q ∉ reference ∧ a ∉ reference ∧ before = after := by
  obtain ⟨_, _, ⟨_, distinct, _, _⟩, fixed⟩ := (quiz_binding_spec ..).mp ok
  simp at distinct
  exact ⟨distinct.1.1, distinct.1.2, distinct.2.1, fixed⟩

theorem clean_context_spec (scope hidden kept shown before after : Ids) :
    cleanContext native scope hidden kept shown before after = true ↔
      (scope.Nodup ∧ (hidden ++ kept).Nodup ∧
        scope ⊆ hidden ++ kept ∧ hidden ++ kept ⊆ scope) ∧
      (∀ x ∈ hidden, x ∉ shown) ∧ kept = shown ∧ before = after := by
  simp [cleanContext, scopedPartition, sameRows, permutation, sameIds, native, and_assoc]

theorem clean_context_membership {scope hidden kept shown before after : Ids}
    (ok : cleanContext native scope hidden kept shown before after = true) (key : String) :
    key ∈ shown ↔ key ∈ scope ∧ key ∉ hidden := by
  obtain ⟨⟨_, _, cover, subset⟩, disjoint, rfl, _⟩ := (clean_context_spec ..).mp ok
  constructor
  · intro h
    exact ⟨subset (List.mem_append.mpr (.inr h)), fun bad => disjoint key bad h⟩
  · rintro ⟨h, valid⟩
    exact (List.mem_append.mp (cover h)).resolve_left valid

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

theorem system_binding_spec (names wanted checked rows witness issued : Ids) :
    systemBinding native names wanted checked rows witness issued = true ↔
      names.length = 2 ∧ names.Nodup ∧ wanted ≠ [] ∧
      (wanted.Nodup ∧ wanted ⊆ names) ∧ rows.length = 2 ∧
      wanted = checked ∧ rows.Nodup ∧
      (witness.Nodup ∧ rows ⊆ witness ∧ witness ⊆ rows) ∧
      (issued.Nodup ∧ rows ⊆ issued ∧ issued ⊆ rows) := by
  have nonempty : native.negate (native.apart wanted wanted) = true ↔ wanted ≠ [] := by
    cases wanted <;> simp [native]
  simp only [systemBinding, show native.both = Bool.and from rfl, Bool.and_eq_true,
    nonempty, authorized_selection, confirmation_spec]
  simp [native]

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

theorem stage_vertex_spec (proposed : Ids) (x y t d : String) :
    stageVertex native proposed [x,y] [t,d] = true ↔
      x = t ∧ (proposed = [x,y] ∨ proposed = [x,d]) := by
  by_cases h : x = t <;> simp [stageVertex, native, h]

theorem review_batch_spec (before after pending requested rest witness : Ids) :
    reviewBatch native before after pending requested rest witness = true ↔
      pending.Nodup ∧ pending = requested ++ rest ∧
      0 < requested.length ∧ requested.length ≤ reviewBatchLimit ∧
      before = after ∧ requested.Nodup ∧ witness.Nodup ∧
      requested ⊆ witness ∧ witness ⊆ requested := by
  simp [reviewBatch, agreement, sameRows, permutation, sameIds, native, and_assoc]

theorem review_batch_progress {before after pending requested rest witness : Ids}
    (h : reviewBatch native before after pending requested rest witness = true) :
    rest.length < pending.length ∧ ∀ id ∈ witness, id ∉ rest := by
  obtain ⟨nd, rfl, pos, _, _, _, _, _, covered⟩ := (review_batch_spec ..).mp h
  refine ⟨?_, fun id seen later => (List.nodup_append.mp nd).2.2 id (covered seen) id later rfl⟩
  rw [List.length_append]
  omega

-- Joining a checked batch to the checked remainder preserves exact coverage.
-- Either reader may return its rows in any order. No ID can occur in both.
theorem review_batch_join {before after pending requested rest witness checked : Ids}
    (head : reviewBatch native before after pending requested rest witness = true)
    (tail : sameRows native checked rest = true) :
    sameRows native (witness ++ checked) pending = true := by
  obtain ⟨nd, rfl, _, _, _, _, wn, intoW, fromW⟩ := (review_batch_spec ..).mp head
  obtain ⟨_, cn, intoC, fromC⟩ := (same_rows_spec ..).mp tail
  refine (same_rows_spec ..).mpr ⟨nd, List.nodup_append.mpr ⟨wn, cn, ?_⟩, ?_, ?_⟩
  · exact fun x hx y hy => (List.nodup_append.mp nd).2.2 x (fromW hx) y (fromC hy)
  · intro id h
    exact List.mem_append.mpr ((List.mem_append.mp h).imp (fun m => intoW m) (fun m => intoC m))
  · intro id h
    exact List.mem_append.mpr ((List.mem_append.mp h).imp (fun m => fromW m) (fun m => fromC m))

theorem draft_dispute_spec (g v c u : String) (hits : Ids) :
    draftDispute native [g] [v] [c] [u] hits = true ↔
      (g = "match" ∧ u = "match") ∧
      ((v = "mismatch" ∧ (c = "match" ∨ c = "mismatch")) ∨
        (v = "match" ∧ c = "mismatch")) ∧
      (hits = ["answer"] ∨ hits = ["notes"] ∨ hits = ["example"]) := by
  match hits with
  | [] | [_] | _ :: _ :: _ => simp [draftDispute, premiseDispute, native, and_assoc, and_left_comm, and_comm]

theorem continuation_dispute_spec (g v c u : String) (hits : Ids) :
    continuationDispute native [g] [v] [c] [u] hits = true ↔
      (hits = ["answer"] ∨ hits = ["notes"] ∨ hits = ["example"] ∨ hits = ["step"]) ∧
      u = "match" ∧
      ((g = "mismatch" ∧ v = "match" ∧ (c = "match" ∨ c = "mismatch")) ∨
       (g = "match" ∧ ((v = "mismatch" ∧ (c = "match" ∨ c = "mismatch")) ∨
        (v = "match" ∧ c = "mismatch")))) := by
  match hits with
  | [] | [_] | _ :: _ :: _ => simp [continuationDispute, premiseDispute, native]

theorem lesson_objection_spec (before after disputed verdict witness result hits : Ids) :
    lessonObjection native before after disputed verdict witness result hits = true →
      before = after ∧ disputed = witness ∧ verdict = ["mismatch"] ∧
      result = ["mismatch"] ∧ disputed.length = 1 ∧ hits.length = 1 := by
  intro h
  cases verdict with
  | nil => simp [lessonObjection, native] at h
  | cons v vs =>
    cases vs with
    | cons => simp [lessonObjection, native] at h
    | nil =>
      match disputed, hits with
      | [_], [_] =>
        simp [lessonObjection, native] at h
        exact ⟨h.1, h.2.1, by simp [h.2.2.1], by rw [← h.2.2.2.1, h.2.2.1], rfl, rfl⟩
      | [], _ | _ :: _ :: _, _ | _, [] | _, _ :: _ :: _ =>
        simp [lessonObjection, native] at h

theorem definite_objection_spec (v s : String) :
    definiteObjection native [v] [s] = true ↔
      (v = "mismatch" ∧ (s = "supported" ∨ s = "assumption")) ∨
      (v = "match" ∧ s = "assumption") := by
  simp [definiteObjection, native]

theorem reversed_veto_spec (v s v' s' : String) :
    reversedVeto native [v] [s] [v'] [s'] = true ↔
      (v' = "match" ∧ s' = "supported") ∧
      ((v = "mismatch" ∧ s = "unclear") ∨ (v = "unclear" ∧ s = "assumption")) := by
  simp [reversedVeto, native]

theorem confirmed_rejection_spec (oldVerdict oldScope verdict scope : String) :
    confirmedRejection native [oldVerdict] [oldScope] [verdict] [scope] = true ↔
      oldVerdict = verdict ∧ oldScope = scope ∧
      ((verdict = "mismatch" ∧ scope = "unclear") ∨
       (verdict = "unclear" ∧ scope = "assumption")) := by
  simp [confirmedRejection, native]

theorem quiz_coverage_spec (before after targets covered roles : Ids) (need given : String) :
    quizCoverage native before after targets covered roles [need] [given] = true ↔
      (before = after ∧ targets.Nodup ∧ covered.Nodup ∧ targets ⊆ covered ∧ covered ⊆ targets) ∧
      targets ≠ [] ∧ (need = "one" ∨ need = "both") ∧
      (given = "both" ∨ "vary" ∉ roles ∧ need = "one" ∧ given = "one") := by
  cases targets <;> simp [quizCoverage, agreement, sameRows, permutation, sameIds, native,
    openChanges, and_assoc] <;> grind

theorem quiz_coverage_both {before after targets covered roles : Ids} {need given : String}
    (openEffect : need = "both" ∨ "vary" ∈ roles)
    (ok : quizCoverage native before after targets covered roles [need] [given] = true) :
    given = "both" ∧ ∀ t ∈ targets, t ∈ covered := by
  obtain ⟨⟨_, _, _, incl, _⟩, _, _, h⟩ := (quiz_coverage_spec ..).mp ok
  exact ⟨by grind, fun _ ht => incl ht⟩

theorem quiz_support_spec (conditions necessity guarantee : String) :
    quizSupport native [conditions] [necessity] [guarantee] = true ↔
      conditions = "supported" ∧ (necessity = "absent" ∨ necessity = "justified") ∧
      (guarantee = "absent" ∨ guarantee = "justified") := by
  simp [quizSupport, native]

theorem grounded_review_spec (before after subjects reviews verdicts scopes : Ids) :
    groundedReview native before after subjects reviews verdicts scopes = true ↔
      before = after ∧ subjects.Nodup ∧ reviews.Nodup ∧
      subjects ⊆ reviews ∧ reviews ⊆ subjects ∧ reviews.length = verdicts.length ∧
      (∀ v ∈ verdicts, v = "match") ∧ reviews.length = scopes.length ∧
      ∀ s ∈ scopes, s = "supported" := by
  simp [groundedReview, reviewed, agreement, sameRows, permutation, sameIds, native, and_assoc]

theorem review_checkpoint_spec (saved current assigned requested witness verdicts scopes : Ids) :
    reviewCheckpoint native saved current assigned requested witness verdicts scopes = true ↔
      assigned = requested ∧ 0 < requested.length ∧ requested.length ≤ reviewBatchLimit ∧
      saved = current ∧ requested.Nodup ∧ witness.Nodup ∧
      requested ⊆ witness ∧ witness ⊆ requested ∧ witness.length = verdicts.length ∧
      (∀ v ∈ verdicts, v = "match") ∧ witness.length = scopes.length ∧
      ∀ s ∈ scopes, s = "supported" := by
  simp [reviewCheckpoint, groundedReview, reviewed, agreement, sameRows, permutation, sameIds, native, and_assoc]

theorem reversed_veto_excludes_approval
    {before after subjects reviews verdicts scopes : Ids} {v s v' s' : String}
    (h : reversedVeto native [v] [s] [v'] [s'] = true) (member : v ∈ verdicts) :
    groundedReview native before after subjects reviews verdicts scopes ≠ true := by
  intro ok
  have accepted := ((grounded_review_spec ..).mp ok).2.2.2.2.2.2.1 v member
  obtain ⟨_, prior⟩ := (reversed_veto_spec ..).mp h
  simp [accepted] at prior

theorem confirmed_rejection_excludes_approval
    {before after subjects reviews verdicts scopes : Ids}
    {oldVerdict oldScope verdict scope : String}
    (h : confirmedRejection native [oldVerdict] [oldScope] [verdict] [scope] = true)
    (member : verdict ∈ verdicts) :
    groundedReview native before after subjects reviews verdicts scopes ≠ true := by
  intro ok
  have accepted := ((grounded_review_spec ..).mp ok).2.2.2.2.2.2.1 verdict member
  obtain ⟨_, _, either⟩ := (confirmed_rejection_spec ..).mp h
  rcases either with ⟨v, _⟩ | ⟨v, _⟩ <;> simp [v] at accepted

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

-- A source-only decision can authorize a tool to supply the whole page
-- only when there are no unsatisfied header or illustration obligations.
def worksheetPage (o : Ops L B) (task language operation allowed pending : L) : B :=
  o.both (o.kind task ["required"]) (o.both (o.kind language ["en", "zh"])
    (o.both (o.both (oneTarget o operation) (o.subset operation allowed))
      (o.negate (o.single (o.first pending)))))

theorem worksheet_page_spec (task lang : String) (ops allowed pending : Ids) :
    worksheetPage native [task] [lang] ops allowed pending = true ↔
      task = "required" ∧ (lang = "en" ∨ lang = "zh") ∧ (ops.length = 1 ∧ ops ⊆ allowed) ∧ pending = [] := by
  cases ops <;> cases pending <;> simp [worksheetPage, oneTarget, native]

-- A completed response can be discarded for a format clarification
-- only before dispatch, once, and only for a recognized envelope.
-- The stream adapter checks termination and validates any call framing.
def clarifyEnvelope (o : Ops L B) (body finish published attempts : L) : B :=
  let shape := o.either (o.both (o.kind body ["text"]) (o.kind finish ["stop"]))
                        (o.both (o.kind body ["mixed"]) (o.kind finish ["tool_calls"]))
  o.both shape (o.negate (o.single (o.first (o.append published attempts))))

theorem clarify_envelope_spec (b f : String) (p a : Ids) :
    clarifyEnvelope native [b] [f] p a = true ↔
      ((b = "text" ∧ f = "stop") ∨ (b = "mixed" ∧ f = "tool_calls")) ∧ p = [] ∧ a = [] := by
  cases p <;> cases a <;> simp [clarifyEnvelope, native] <;> grind

-- A directed polyline has at least one segment. Both endpoints and every
-- joint must coincide exactly. An internal cycle cannot witness a connection.
def directedChain (o : Ops L B) (start tails heads finish : L) : B :=
  let vertices := o.append start heads
  o.both (o.single start) (o.both (o.single finish)
    (o.both (o.single (o.first tails))
      (o.both (o.distinct vertices) (o.equal vertices (o.append tails finish)))))

theorem directed_chain_spec (a b : String) (ts hs : Ids) :
    directedChain native [a] ts hs [b] = true ↔
      ts ≠ [] ∧ (a :: hs).Nodup ∧ a :: hs = ts ++ [b] := by
  cases ts <;> simp [directedChain, native]

-- A shared conversion can reach a group of named products only if
-- the outputs have one common physical scale attainable by the factor.
def productScaleAllowed (o : Ops L B) (targets attainable : L) : B :=
  o.both (o.single targets) (o.subset targets attainable)

theorem product_scale_allowed_spec (ts allowed : Ids) :
    productScaleAllowed native ts allowed = true ↔
      (ts ≠ [] ∧ ∀ t ∈ ts, t = ts.headD "") ∧ ts ⊆ allowed := by
  cases ts <;> simp [productScaleAllowed, native]

-- Each connected count must have its own source identity. Both readings
-- must preserve the ordered excerpts and the exact intervening text.
def linkedCounts (o : Ops L B) (names units first second projected : L) : B :=
  o.both (o.pairCount names) (o.both (o.distinct names)
    (o.both (o.uniform names units "ratio")
      (o.both (o.equal first second) (o.equal first projected))))

theorem linked_counts_spec (ns us a b xs : Ids) :
    linkedCounts native ns us a b xs = true ↔
      ns.length = 2 ∧ ns.Nodup ∧ (ns.length = us.length ∧ ∀ u ∈ us, u = "ratio") ∧
        a = b ∧ a = xs := by
  unfold linkedCounts
  change (decide (ns.length = 2) && (decide ns.Nodup &&
      (decide (ns.length = us.length ∧ ∀ u ∈ us, u = "ratio") &&
       (decide (a = b) && decide (a = xs))))) = true ↔ _
  simp only [Bool.and_eq_true, decide_eq_true_eq]

-- Compare canonical addend lists without erasing duplicate occurrences.
-- The host expands additions up to named results and sorts the IDs.
def repeatedTerms (o : Ops L B) (kind count names first second projected : L) : B :=
  o.both (o.kind kind ["multiply"]) (o.both (o.kind count repetitions)
    (o.both (o.branches projected) (o.both (o.subset projected names)
      (o.both (o.equal first second) (o.equal first projected)))))

theorem repeated_terms_spec (k c : String) (ns a b xs : Ids) :
    repeatedTerms native [k] [c] ns a b xs = true ↔
      k = "multiply" ∧ c ∈ repetitions ∧ native.branches xs = true ∧
        xs ⊆ ns ∧ a = b ∧ a = xs := by
  unfold repeatedTerms
  change (native.kind [k] ["multiply"] && (native.kind [c] repetitions &&
          (native.branches xs && (decide (xs ⊆ ns) && (decide (a = b) && decide (a = xs)))))) = true ↔ _
  simp only [Bool.and_eq_true, single_kind, decide_eq_true_eq]
  change (_ ∧ repetitions.contains c = true ∧ _) ↔ _
  simp

-- Only an integral multiplicity on the exponent side of a power can
-- stand for a repeated source factor. It has no physical scale of its own.
def factorExponent (o : Ops L B) (kind side count : L) : B :=
  o.both (o.kind kind ["power"]) (o.both (o.kind side ["right"]) (o.kind count repetitions))

theorem factor_exponent_spec (k s c : String) :
    factorExponent native [k] [s] [c] = true ↔
      k = "power" ∧ s = "right" ∧ ∃ i < productLimit - 1, toString (i + 2) = c := by
  change (native.kind [k] ["power"] && (native.kind [s] ["right"] &&
          repetitions.contains c)) = true ↔ _
  simp only [Bool.and_eq_true, single_kind, List.contains_iff_mem, repetitions,
    List.mem_map, List.mem_range]
  simp

-- A direct sum or difference can be reconstructed only from two
-- available source quantities. The host checks signed evidence separately.
def sourcePair (o : Ops L B) (kind operands givens : L) : B :=
  o.both (o.kind kind ["add","subtract"]) (o.both (o.pairCount operands) (o.subset operands givens))

theorem source_pair_spec (k : String) (xs gs : Ids) :
    sourcePair native [k] xs gs = true ↔
      (k = "add" ∨ k = "subtract") ∧ xs.length = 2 ∧ xs ⊆ gs := by
  simp [sourcePair, native]

-- A missing magnitude must be unique in the proposed operands. Replacing
-- it must preserve every ordered expression read independently.
def expandOperand (o : Ops L B) (slots projected witness : L) : B :=
  o.both (oneTarget o slots) (o.both (o.single (o.first projected)) (o.equal projected witness))

theorem expand_operand_spec (ss ps ws : Ids) :
    expandOperand native ss ps ws = true ↔ ss.length = 1 ∧ ps ≠ [] ∧ ps = ws := by
  unfold expandOperand
  change (oneTarget native ss && (native.single (native.first ps) && decide (ps = ws))) = true ↔ _
  simp only [Bool.and_eq_true, one_target_exact]
  cases ps <;> simp [native]

-- Equivalent products do not establish permission to change an explicit method.
def regroupProducts (o : Ops L B) (first second : L) : B :=
  o.both (o.kind first ["unspecified"]) (o.equal first second)

theorem regroup_products_spec (a b : Ids) :
    regroupProducts native a b = true ↔ a = ["unspecified"] ∧ a = b := by
  change (native.kind a ["unspecified"] && decide (a = b)) = true ↔ _
  simp only [Bool.and_eq_true, single_kind, decide_eq_true_eq]

-- The reader binds the written spelling and a same-scale standard symbol
-- to a single output. Empty symbols cannot license a different count label.
def translatedUnit (o : Ops L B) (spelling symbol shown : L) : B :=
  o.both (oneTarget o shown) (o.both (o.negate (o.kind shown [""]))
    (o.either (o.equal spelling shown) (o.equal symbol shown)))

theorem translated_unit_spec (a b c : Ids) :
    translatedUnit native a b c = true ↔
      c.length = 1 ∧ c ≠ [""] ∧ (a = c ∨ b = c) := by
  change (oneTarget native c && (!native.kind c [""] && (decide (a = c) || decide (b = c)))) = true ↔ _
  simp only [Bool.and_eq_true, Bool.or_eq_true, one_target_exact, decide_eq_true_eq,
             Bool.not_eq_true', Bool.eq_false_iff, single_kind, ne_eq]

-- A discrepancy in one output can ask for a common unit only if a
-- single explicit change of scale connects identical operand trees.
def scaleWitness (o : Ops L B) (differences kind input other : L) : B :=
  o.both (oneTarget o differences) (o.both (o.kind kind ["multiply","divide"])
    (o.both (oneTarget o input) (o.equal input other)))

theorem scale_witness_spec (ds : Ids) (k : String) (a b : Ids) :
    scaleWitness native ds [k] a b = true ↔
      ds.length = 1 ∧ (k = "multiply" ∨ k = "divide") ∧ a.length = 1 ∧ a = b := by
  unfold scaleWitness
  change (oneTarget native ds && (native.kind [k] ["multiply","divide"] &&
    (oneTarget native a && decide (a = b)))) = true ↔ _
  simp only [Bool.and_eq_true, one_target_exact, decide_eq_true_eq]
  simp [native]

-- Percent-of and the percentage represented by a share have different
-- operations. Only one terminal output may request this clarification.
def shareReading (o : Ops L B) (disputed terminal kind unit quotient display : L) : B :=
  o.both (oneTarget o disputed) (o.both (o.equal disputed terminal)
    (o.both (o.kind kind ["percent"]) (o.both (o.kind unit ["%"])
      (o.both (o.kind quotient ["divide"]) (o.kind display ["multiply"])))))

theorem share_reading_spec (ds ts op u q d : Ids) :
    shareReading native ds ts op u q d = true ↔
      ds.length = 1 ∧ ds = ts ∧ op = ["percent"] ∧ u = ["%"] ∧
      q = ["divide"] ∧ d = ["multiply"] := by
  unfold shareReading
  change (oneTarget native ds && (decide (ds = ts) && (native.kind op ["percent"] &&
    (native.kind u ["%"] && (native.kind q ["divide"] && native.kind d ["multiply"]))))) = true ↔ _
  simp only [Bool.and_eq_true, one_target_exact, single_kind, decide_eq_true_eq]

-- A record in place of an array can trigger one fresh reading only.
-- JSON decoding rejects duplicate keys. Compare the complete field sets
-- before validating the typed record and binding its facts across readings.
def completeRecord (o : Ops L B) (required supplied attempts : L) : B :=
  o.both (o.single (o.first required))
    (o.both (permutation o required supplied) (o.negate (o.single (o.first attempts))))

def clarifyCollection (o : Ops L B) (expected actual required supplied attempts : L) : B :=
  o.both (o.both (o.kind expected ["array"]) (o.kind actual ["object"]))
    (completeRecord o required supplied attempts)

theorem clarify_collection_spec (e a : String) (r s t : Ids) :
    clarifyCollection native [e] [a] r s t = true ↔
      (e = "array" ∧ a = "object") ∧ r ≠ [] ∧
        (s.Nodup ∧ r ⊆ s ∧ s ⊆ r) ∧ t = [] := by
  cases r <;> cases t <;> simp [clarifyCollection, completeRecord, permutation, sameIds, native]

-- A copy of a display label can trigger an independent code reading once.
-- A recognized code, a different label or an empty value is not an echo.
def clarifyEcho (o : Ops L B) (label supplied codes attempts : L) : B :=
  o.both (oneTarget o label) (o.both (o.negate (o.kind label [""]))
    (o.both (o.equal label supplied) (o.both (o.apart supplied codes)
      (o.negate (o.single (o.first attempts))))))

theorem clarify_echo_spec (label value : String) (codes tried : Ids) :
    clarifyEcho native [label] [value] codes tried = true ↔
      label ≠ "" ∧ label = value ∧ value ∉ codes ∧ tried = [] := by
  cases tried <;> simp [clarifyEcho, oneTarget, native]

-- A bare object can identify exactly one requested component, only when
-- its complete schema leaves no ambiguity with the enclosing field name.
def clarifyRecord (o : Ops L B) (wrapper required supplied attempts : L) : B :=
  o.both (oneTarget o wrapper) (o.both (o.negate (o.subset wrapper supplied))
    (completeRecord o required supplied attempts))

theorem clarify_record_spec (w r s t : Ids) :
    clarifyRecord native w r s t = true ↔
      w.length = 1 ∧ (¬ w ⊆ s) ∧ r ≠ [] ∧ (s.Nodup ∧ r ⊆ s ∧ s ⊆ r) ∧ t = [] := by
  unfold clarifyRecord
  change (oneTarget native w && (!decide (w ⊆ s) && completeRecord native r s t)) = true ↔ _
  simp only [Bool.and_eq_true, one_target_exact]
  cases r <;> cases t <;> simp [completeRecord, permutation, sameIds, native]

structure Rule (L B : Type) where
  name : String
  params : List String
  apply : List L → Option B

def catalogue (o : Ops L B) : List (Rule L B) := [
  ⟨"worksheet_page", ["task", "language", "operation", "allowed", "pending"],
    fun | [t,l,c,a,p] => some (worksheetPage o t l c a p) | _ => none⟩,
  ⟨"directed_chain", ["start", "tails", "heads", "finish"],
    fun | [a,t,h,b] => some (directedChain o a t h b) | _ => none⟩,
  ⟨"regroup_products", ["first", "second"],
    fun | [a,b] => some (regroupProducts o a b) | _ => none⟩,
  ⟨"translated_unit", ["spelling", "symbol", "shown"],
    fun | [a,b,c] => some (translatedUnit o a b c) | _ => none⟩,
  ⟨"scale_witness", ["differences", "operation", "operand", "other"],
    fun | [d,k,a,b] => some (scaleWitness o d k a b) | _ => none⟩,
  ⟨"share_reading", ["disputed", "terminal", "kind", "unit", "quotient", "display"],
    fun | [ds,ts,k,u,q,d] => some (shareReading o ds ts k u q d) | _ => none⟩,
  ⟨"class_topic", ["topic"], fun | [t] => some (classTopic o t) | _ => none⟩,
  ⟨"working_order", ["outputs", "first", "second", "actual"],
    fun | [os,a,b,xs] => some (workingOrder o os a b xs) | _ => none⟩,
  ⟨"scale_products", ["prior", "visible", "uses", "kinds"],
    fun | [p,v,u,k] => some (scaleProducts o p v u k) | _ => none⟩,
  ⟨"product_scale_allowed", ["targets", "attainable"],
    fun | [ts,allowed] => some (productScaleAllowed o ts allowed) | _ => none⟩,
  ⟨"linked_counts", ["names", "units", "first", "second", "projected"],
    fun | [ns,us,a,b,xs] => some (linkedCounts o ns us a b xs) | _ => none⟩,
  ⟨"repeated_terms", ["kind", "count", "names", "first", "second", "projected"],
    fun | [k,c,ns,a,b,xs] => some (repeatedTerms o k c ns a b xs) | _ => none⟩,
  ⟨"factor_exponent", ["kind", "side", "count"],
    fun | [k,s,c] => some (factorExponent o k s c) | _ => none⟩,
  ⟨"source_pair", ["kind", "operands", "givens"],
    fun | [k,xs,gs] => some (sourcePair o k xs gs) | _ => none⟩,
  ⟨"expand_operand", ["slots", "projected", "witness"],
    fun | [ss,ps,ws] => some (expandOperand o ss ps ws) | _ => none⟩,
  ⟨"clarify_echo", ["label", "supplied", "codes", "attempts"],
    fun | [l,s,cs,t] => some (clarifyEcho o l s cs t) | _ => none⟩,
  ⟨"clarify_record", ["wrapper", "required", "supplied", "attempts"],
    fun | [w,r,s,t] => some (clarifyRecord o w r s t) | _ => none⟩,
  ⟨"clarify_collection", ["expected", "actual", "required", "supplied", "attempts"],
    fun | [e,a,r,s,t] => some (clarifyCollection o e a r s t) | _ => none⟩,
  ⟨"clarify_envelope", ["body", "finish", "published", "attempts"],
    fun | [b,f,p,a] => some (clarifyEnvelope o b f p a) | _ => none⟩,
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
  ⟨"quiz_binding", ["scope", "questions", "answers", "reference", "before", "after"],
    fun | [s,q,a,r,b,x] => some (quizBinding o s q a r b x) | _ => none⟩,
  ⟨"clean_context", ["scope", "hidden", "kept", "shown", "before", "after"],
    fun | [s,h,k,v,b,a] => some (cleanContext o s h k v b a) | _ => none⟩,
  ⟨"scoped_partition", ["scope", "direct", "shared"],
    fun | [s,d,h] => some (scopedPartition o s d h) | _ => none⟩,
  ⟨"port_anchor", ["faces", "endpoint", "caption"],
    fun | [f,e,c] => some (portAnchor o f e c) | _ => none⟩,
  ⟨"port_occurrence", ["owner", "containers", "assigned"],
    fun | [t,c,a] => some (portOccurrence o t c a) | _ => none⟩,
  ⟨"port_bindings", ["contacts", "required", "notes", "captions"],
    fun | [c,r,n,l] => some (portBindings o c r n l) | _ => none⟩,
  ⟨"frame_outline", ["corners", "visited", "sides", "traced"],
    fun | [c,v,s,t] => some (frameOutline o c v s t) | _ => none⟩,
  ⟨"dependency_coverage", ["result", "available", "cited", "required", "expanded"],
    fun | [r,a,c,n,e] => some (dependencyCoverage o r a c n e) | _ => none⟩,
  ⟨"projected_plan", ["available", "kept", "deps", "outputs", "witness", "before", "after"],
    fun | [a,k,d,r,w,b,p] => some (projectedPlan o a k d r w b p) | _ => none⟩,
  ⟨"solution_visible", ["layout", "channel"],
    fun | [l,c] => some (solutionVisible o l c) | _ => none⟩,
  ⟨"worksheet_heading", ["bound", "shown", "heading"],
    fun | [b,s,h] => some (worksheetHeading o b s h) | _ => none⟩,
  ⟨"covered_unit", ["shared", "units"],
    fun | [s,u] => some (coveredUnit o s u) | _ => none⟩,
  ⟨"result_coverage", ["steps", "used", "names", "outputs"],
    fun | [s,u,n,r] => some (resultCoverage o s u n r) | _ => none⟩,
  ⟨"bound_references", ["declared", "refs"],
    fun | [d,r] => some (boundReferences o d r) | _ => none⟩,
  ⟨"placement_text", ["target"], fun | [t] => some (placementText o t) | _ => none⟩,
  ⟨"edit_agreement", ["before", "after", "allowed", "refs", "proposed", "confirmed"],
    fun | [b,a,s,r,p,c] => some (editAgreement o b a s r p c) | _ => none⟩,
  ⟨"reversed_direction", ["kind", "tail", "head", "newTail", "newHead"],
    fun | [k,t,h,u,v] => some (reversedDirection o k t h u v) | _ => none⟩,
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
  ⟨"draft_dispute", ["goal", "givens", "conditions", "units", "occurrences"],
    fun | [g,v,c,u,h] => some (draftDispute o g v c u h) | _ => none⟩,
  ⟨"definite_objection", ["verdict", "scope"],
    fun | [v,s] => some (definiteObjection o v s) | _ => none⟩,
  ⟨"continuation_dispute", ["goal", "givens", "conditions", "units", "occurrences"],
    fun | [g,v,c,u,h] => some (continuationDispute o g v c u h) | _ => none⟩,
  ⟨"lesson_objection", ["before", "after", "disputed", "verdict", "witness", "result", "hits"],
    fun | [a,b,d,v,w,r,h] => some (lessonObjection o a b d v w r h) | _ => none⟩,
  ⟨"reversed_veto", ["priorVerdict", "priorScope", "verdict", "scope"],
    fun | [a,b,v,s] => some (reversedVeto o a b v s) | _ => none⟩,
  ⟨"confirmed_rejection", ["priorVerdict", "priorScope", "verdict", "scope"],
    fun | [a,b,v,s] => some (confirmedRejection o a b v s) | _ => none⟩,
  ⟨"review_batch", ["before", "after", "pending", "requested", "rest", "witness"],
    fun | [a,b,p,r,s,w] => some (reviewBatch o a b p r s w) | _ => none⟩,
  ⟨"quiz_coverage", ["before", "after", "targets", "covered", "roles", "demand", "extent"],
    fun | [a,b,t,c,r,d,e] => some (quizCoverage o a b t c r d e) | _ => none⟩,
  ⟨"quiz_support", ["conditions", "necessity", "guarantee"],
    fun | [c,n,g] => some (quizSupport o c n g) | _ => none⟩,
  ⟨"grounded_review", ["before", "after", "requested", "witness", "verdicts", "scopes"],
    fun | [a,b,r,w,v,s] => some (groundedReview o a b r w v s) | _ => none⟩,
  ⟨"review_checkpoint", ["saved", "current", "assigned", "requested", "witness", "verdicts", "scopes"],
    fun | [a,b,i,r,w,v,s] => some (reviewCheckpoint o a b i r w v s) | _ => none⟩,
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
  ⟨"caption_frame", ["pair", "body", "confirmed"],
    fun | [p,b,c] => some (captionFrame o p b c) | _ => none⟩,
  ⟨"coordinate_difference", ["kind", "left", "right"],
    fun | [k,l,r] => some (coordinateDifference o k l r) | _ => none⟩,
  ⟨"reciprocal_pair", ["first", "second", "prior", "visible", "uses", "target"],
    fun | [a,b,k,v,u,t] => some (reciprocalPair o a b k v u t) | _ => none⟩,
  ⟨"wrap_boundary", ["left", "right"], fun | [l,r] => some (wrapBoundary o l r) | _ => none⟩,
  ⟨"passage_frame", ["pair", "mode"], fun | [p,m] => some (passageFrame o p m) | _ => none⟩,
  ⟨"sketch_captions", ["captions"], fun | [xs] => some (o.bounded sketchCaptionLimit xs) | _ => none⟩,
  ⟨"axis_labels", ["labels"], fun | [xs] => some (o.bounded axisLabelLimit xs) | _ => none⟩,
  ⟨"framing", ["views"], fun | [xs] => some (framing o xs) | _ => none⟩,
  ⟨"same_ids", ["left", "right"], fun | [x,y] => some (sameIds o x y) | _ => none⟩,
  ⟨"system_binding", ["names", "wanted", "checked", "rows", "witness", "issued"],
    fun | [a,b,c,d,e,f] => some (systemBinding o a b c d e f) | _ => none⟩,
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
  ⟨"loaded_branch", ["branch", "devices"],
    fun | [b,d] => some (loadedBranch o b d) | _ => none⟩,
  ⟨"simple_edges", ["forward", "reverse", "requirements"],
    fun | [f,r,c] => some (simpleEdges o f r c) | _ => none⟩,
  ⟨"stage_vertex", ["proposed", "endpoint", "delta"],
    fun | [p,f,d] => some (stageVertex o p f d) | _ => none⟩,
  ⟨"ordered_rows", ["observed", "expected"],
    fun | [a,b] => some (compareRows o a b true) | _ => none⟩,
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
  openChanges := "OPEN_CHANGES"
  firstViews := "FIRST_VIEWS"
  allViews := "STEP_VIEWS"
  first a := a ++ "[:1]"
  batchCount n a := "0 < len(" ++ a ++ ") <= " ++ toString n
  frameCount a := "2 <= len(" ++ a ++ ") <= 6"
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
  openChanges := "OPEN_CHANGES"
  firstViews := "FIRST_VIEWS"
  allViews := "STEP_VIEWS"
  first a := a ++ ".slice(0, 1)"
  batchCount n a := a ++ ".length > 0 && " ++ a ++ ".length <= " ++ toString n
  frameCount a := a ++ ".length >= 2 && " ++ a ++ ".length <= 6"
  pairCount a := a ++ ".length === 2"
  kind a kinds := a ++ ".length === 1 && " ++ (Lean.toJson kinds).compress ++ ".includes(" ++ a ++ "[0])"

def emit (browser : Bool) : Except String String := do
  let header := " Generated by src/lean/Guards.lean. Run python -B -m src.lean write.\n"
  let mut result := if browser then "// @ts-check\n//" ++ header else "#" ++ header
  for (name, n) in [("CLASS_TOPIC_LIMIT", classTopicLimit), ("PRODUCT_LIMIT", productLimit),
                     ("REVIEW_BATCH_LIMIT", reviewBatchLimit),
                     ("PATH_LABEL_LIMIT", pathLabelLimit), ("STAGE_LABEL_LIMIT", stageLabelLimit),
                    ("SKETCH_CAPTION_LIMIT", sketchCaptionLimit),
                    ("AXIS_LABEL_LIMIT", axisLabelLimit), ("SERIES_NAME_LIMIT", seriesNameLimit)] do
    let value := name ++ " = " ++ toString n
    result := result ++ if browser then "export const " ++ value ++ ";\n" else value ++ "\n"
  for (name, values) in [("COMPONENTS", components), ("DEVICES", devices),
      ("PRODUCT_OPERATIONS", productOperations),
      ("SELECTABLE_KINDS", selectableKinds),
      ("NON_SWITCH_ROLES", nonSwitchRoles), ("OPEN_CHANGES", openChanges),
      ("FIRST_VIEWS", firstViews), ("STEP_VIEWS", views)] do
    let items := String.intercalate ", " (values.map fun v => "\"" ++ v ++ "\"")
    result := result ++ if browser then
      "export const " ++ name ++ " = Object.freeze([" ++ items ++ "]);\n"
    else name ++ " = (" ++ items ++ (if values.length = 1 then "," else "") ++ ")\n"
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
