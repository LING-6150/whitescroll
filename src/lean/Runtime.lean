import Std.Internal.Rat
import Science
import Library
import Numerical
import Geometry
import Shadow
import DirectedGraph
import Guards
import Gates
import Annotation
import Intent
import Flow
import LessonHistory
import LessonGuard

/- Each line carries one internal (subject, operation, operands) tuple.
   No code, proof scripts, or model instructions are evaluated here. -/
open Lean Std.Internal

namespace Runtime

abbrev Result := Except String Json

def rational (j : Json) : Except String Rat := do
  let (n, d) ← fromJson? (α := Int × Nat) j
  if d == 0 then throw "Zero denominator"
  return mkRat n d

def number (q : Rat) : Json := toJson (q.num, q.den)
def pair (v : Rat × Rat) : Json := Json.arr #[number v.1, number v.2]
def triple (v : Rat × Rat × Rat) : Json := Json.arr #[number v.1, number v.2.1, number v.2.2]
def lt (a b : Nat) := decide (a < b)

def arithmetic : Science.Ops Rat := ⟨(· + ·), (· - ·), (· * ·)⟩
def plane : Geometry.Ops Rat := ⟨(· + ·), (· - ·), (· * ·)⟩
def order : Geometry.Order Rat Bool := ⟨Rat.lt, (· == ·), (· || ·), (· && ·)⟩
def history : LessonHistory.Arithmetic Rat := ⟨(· + ·), (· - ·), (· * ·)⟩
def shadow : Shadow.Ops Rat := ⟨(· + ·), (· - ·), (· * ·), (-·)⟩

def power (a b : Rat) : Rat :=
  let base := if b.num < 0 then a.inv else a
  (List.range b.num.natAbs).foldl (fun v _ => v * base) (mkRat 1 1)

def calculator := Science.kernels arithmetic (· / ·) power (mkRat 100 1)

def calculate (subject op : String) (inputs : List Json) : Result := do
  let qs ← inputs.mapM rational
  match subject, op, qs with
  | "numerical", name, values | "estimate", name, values =>
    let specs := if subject == "numerical" then Numerical.contracts else Numerical.presentations
    let some k := specs.find? (·.name == name) | throw "Unknown numerical kernel"
    if k.inputs.length != values.length then throw "Wrong numerical arity"
    if k.accepts values then return toJson true
    return toJson (k.checks.findIdx fun g => !g.holds values)
  | "library", name, values =>
    let some law := Library.find? name | throw "Unknown library operation"
    if law.inputs.length != values.length then throw "Wrong library arity"
    match law.run values with
    | none => return toJson (law.checks.findIdx fun g => !g.holds values)
    | some readings => return Json.arr (readings.map pair).toArray
  | "arithmetic", name, [a, b] =>
    let some kernel := calculator.lookup name | throw "Unknown arithmetic operation"
    if name == "divide" && b.num == 0 then throw "Zero divisor"
    if name == "power" && (b.den != 1 || b.num.natAbs > Science.exponentLimit ||
        (a.num == 0 && b.num ≤ 0)) then
      throw "Invalid exponent"
    return number (kernel a b)
  | "chemistry", "ratio", [q, inv] => return number (Science.Chemistry.ratio arithmetic q inv)
  | "chemistry", "dilute", [c, v, inv] => return number (Science.Chemistry.dilute arithmetic c v inv)
  | "physics", "product", [a, b] => return number (Science.Physics.product arithmetic a b)
  | "physics", "energy", [m, v, half] => return number (Science.Physics.energy arithmetic m v half)
  | "physics", "motion", [u, a, t, half] => return pair (Science.Physics.motion arithmetic u a t half)
  | "algebra", "solve", [inv, b, c] => return number (Science.Algebra.solve arithmetic inv b c)
  | "algebra", "direction", [a, b] =>
    return number (Science.direction Rat.lt (fun c x y => if c then x else y) (-1) 0 1 a b)
  | "algebra", "quadratic_line", [a, b, c, u, v] =>
    return pair (LessonHistory.line history a b c u v)
  | "algebra", "toward", [u, v] => return number (LessonHistory.toward history u v (mkRat 1 2))
  | "geometry", "slope_change", [dx, dy, ux, uy] =>
    return toJson (Geometry.slopeChange plane order dx dy ux uy)
  | "geometry", "crossing_budget", [count, capacity, slots] =>
    return toJson (Geometry.crossingBudget plane order 0 count capacity slots)
  | "geometry", "closed_run", [total, known, missing] =>
    return toJson (Geometry.closedRun order 0 1 total known missing)
  | "geometry", "axis_turn", [a, b] => return toJson (Geometry.axisTurn order a b)
  | "geometry", "box_gap", [l, r, t, b, x, y, u, v] =>
    return toJson (Geometry.boxGap order l r t b x y u v)
  | "geometry", "rate_endpoint", [x, y, d, r] =>
    let p := Geometry.rateEndpoint plane x y d r
    return Json.arr #[number p.1, number p.2]
  | "geometry", "span_values", [first, last] => return triple (Geometry.spanValues plane first last)
  | "geometry", "weighted_step", [total, size, weight, seen, remove] =>
    return pair (Geometry.weightedStep plane total size weight seen remove)
  | "geometry", "draw_weight", [total, group, drawn, seen, remove, permute] =>
    return pair (Geometry.drawWeight plane 1 total group drawn seen remove permute)
  | "geometry", "affine", [x, v, t] => return number (Geometry.affine plane x v t)
  | "geometry", "residual", [b, c, m, k] => return pair (Geometry.residual plane b c m k)
  | "geometry", "endpoint_gap", [l, r, span, width, gap] =>
    return toJson (Geometry.endpointGap plane order l r span width gap)
  | "geometry", "spans_apart", [l, r, a, b, gap] =>
    return toJson (Geometry.spansApart plane order l r a b gap)
  | "geometry", "sector_factors", [r, share] => return pair (Geometry.sectorFactors plane r share)
  | "geometry", "sections", [n, w, l, k] => return triple (Geometry.sections plane n w l k)
  | "geometry", "unit_normal", [t] => return triple (Geometry.unitNormal plane 1 t)
  | "geometry", "aligned", [a, b, p, q] => return toJson (Geometry.aligned order a b p q)
  | "geometry", "counted_grid", [r, c, n] =>
    let limit := mkRat (Int.ofNat Geometry.gridLimit) 1
    return toJson (Geometry.countedGrid plane order (fun x => x.den == 1) 0 limit r c n)
  | "geometry", "dot_capacity", [n] =>
    return toJson (Geometry.dotCapacity order (mkRat (Int.ofNat Geometry.dotLimit) 1) n)
  | "geometry", "line_mark", [a, b, c, x, y] =>
    return toJson (Geometry.lineMark plane order 0 a b c x y)
  | "geometry", "directed_step", [x, y, dx, dy, u, v] =>
    return toJson (Geometry.directedStep plane order 0 x y dx dy u v)
  | "geometry", "reflected_ray", [t, n, u, v] =>
    return toJson (Geometry.reflectedRay plane order 0 t n u v)
  | "geometry", "axis_cut", [k, c, t, other] =>
    return toJson (Geometry.axisCut plane order 0 k c t other)
  | "geometry", "same_line", [a, b, c, d, e, f] =>
    return toJson (Geometry.sameLine plane order 0 a b c d e f)
  | "bar_operands", name, [a, b, p, q] =>
    return toJson (Geometry.barOperands order name a b p q)
  | "chart", name, [a, b, v] =>
    let some valid := (Geometry.barChecks plane order 0 100 a b v).lookup name
      | throw "Unknown bar calculation"
    return toJson valid
  | "geometry", "between", [s, b, r] => return toJson (Geometry.between order s b r)
  | "geometry", "hanging", [x, y, u, v, a, b, c, d] =>
    return toJson (Geometry.hanging order x y u v a b c d)
  | "geometry", "suspended", [x, y, l, r, t, a, b, c, d] =>
    return toJson (Geometry.suspended order x y l r t a b c d)
  | "geometry", "balanced", [total, known, missing] =>
    return toJson (Geometry.balanced order 0 1 total known missing)
  | "geometry", "inset", [w, h, d] => return triple (Geometry.inset plane w h d)
  | "geometry", "shared", [a, b, c, d] =>
    return triple (Geometry.shared (fun x y => if Rat.lt x y then y else x)
      (fun x y => if Rat.lt x y then x else y) plane.sub 0 a b c d)
  | "geometry", "radicand", [r, h] => return number (Geometry.radicand plane r h)
  | "geometry", "point", [x, h, p, q, t] => return pair (Geometry.point plane x h p q t)
  | "geometry", "project", [a, b, x, y] => return pair (Geometry.project plane a b x y)
  | "optics", "cross_section", [x, y, b, u, v, r, t] =>
    if b == x then throw "Coincident source and blocker"
    return triple (Shadow.crossSection shadow (· / ·) x y b u v r t)
  | "optics", "projected", [s, b, r] => return number (Shadow.projected shadow s b r)
  | "optics", "transmitted", [n, sine, inv] => return number (Shadow.transmitted shadow n sine inv)
  | "optics", "along", [side, c, s, m] => return pair (Shadow.along shadow side c s m)
  | "optics", "outward", [side, c, s] => return pair (Shadow.outward shadow side c s)
  | "optics", "offset", [s, p, x] => return number (Shadow.offset shadow s p x)
  | "optics", "margin", [s, b, d, x] => return number (Shadow.margin shadow s b d x)
  | "optics", "misses", [s, b, r, d, x] =>
    return toJson (Shadow.misses shadow Rat.lt s b r d x)
  | "optics", "separated", [s, b, depth, d, gap] =>
    return toJson (Shadow.separated ⟨(· + ·), Rat.lt, (· && ·)⟩ s b depth d gap)
  | _, _, _ => throw "Unsupported numeric rule or arity"

-- Materialize each intermediate relation once. A recursive call to reach for
-- every pair would repeatedly expand the same subproblems.
def closure (nodes : List String) (edges : List (String × String)) (exclude : List String) :=
  let pairs := nodes.flatMap fun a => nodes.map fun b => (a,b)
  nodes.foldr (fun k old =>
    if exclude.contains k then old
    else pairs.filter fun (a,b) =>
      Directed.advance Directed.truth (old.contains (a,b)) (old.contains (a,k)) (old.contains (k,b)))
    edges

def dispatch (subject op : String) (args : List Json) : Result := do
  match subject, op, args with
  | "language", "classified", [scheme, rows] =>
    return toJson (Annotation.classified (← scheme.getStr?) (← fromJson? rows))
  | "language", "bar_binding", [names, order, links] =>
    return toJson (Annotation.binding Annotation.bindings (← fromJson? names)
      (← fromJson? order) (← fromJson? links))
  | "language", "colors", [marks] =>
    return toJson (Annotation.colors (← fromJson? marks))
  | "language", "count_caption", [role, topic, unit, claim] =>
    return toJson (Annotation.countCaption Annotation.native
      (← role.getStr?) (← topic.getStr?) (← unit.getStr?) (← claim.getStr?))
  | "language", "work_unit", [role, plotted, work] =>
    return toJson (Annotation.workUnit Annotation.native Annotation.measureSymbol
      (← role.getStr?) (← plotted.getStr?) (← work.getStr?))
  | "language", "plot_unit", [role, topic, src, target, proposed] =>
    return toJson (Annotation.plotUnit Annotation.native Annotation.family
      (← role.getStr?) (← topic.getStr?) (← src.getStr?) (← target.getStr?) (← proposed.getStr?))
  | "logic", "signal", [name, values] =>
    return toJson (← Gates.run (← name.getStr?) (← fromJson? values))
  | "guard", name, rows =>
    return toJson (← Guards.check name (← rows.mapM (fromJson? (α := Guards.Ids))))
  | "geometry", "above_root", [d, gap] =>
    return toJson (Geometry.aboveRoot plane order 0 (← rational d) (← rational gap))
  | "geometry", "root_floor", [n, d, k] =>
    return toJson (Geometry.rootFloor plane order 0 1
      (← rational n) (← rational d) (← rational k))
  | "geometry", "nearest_magnitude", [n, d, k] =>
    return toJson (Geometry.nearestMagnitude plane order 0
      (← rational n) (← rational d) (← rational k))
  | "geometry", "unit_scale", [x, p, y, q] =>
    return toJson (Geometry.unitScale plane order 0
      (← rational x) (← rational p) (← rational y) (← rational q))
  | "geometry", "open_join", [a, b, hi, lo] =>
    return toJson (Geometry.openJoin order Bool.not
      (← rational a) (← rational b) (← hi.getBool?) (← lo.getBool?))
  | "geometry", "contains", [a, b, l, r, x] =>
    return toJson (Geometry.contains order
      (← rational a) (← rational b) (← l.getBool?) (← r.getBool?) (← rational x))
  | "geometry", "motion_prefix", [start, rate, finish, cut, y] =>
    return toJson (Geometry.motionPrefix plane order 0
      (← rational start) (← rational rate) (← rational finish) (← rational cut) (← rational y))
  | "geometry", "interior_turn", [a, b, x, y, plain] =>
    return toJson (Geometry.interiorTurn plane order 0
      (← rational a) (← rational b) (← rational x) (← rational y) (← plain.getBool?))
  | "probability", "divisibility", [lower, upper, allOf, divisors] =>
    let lo : Int ← fromJson? lower
    let hi : Int ← fromJson? upper
    let every ← allOf.getBool?
    let ds : List Int ← fromJson? divisors
    if !(Science.Uniform.domain lo hi ds) then return Json.null
    return Json.arr #[toJson (Science.Uniform.favorable lo hi every ds), toJson (Science.Uniform.size lo hi)]
  | "geometry", "draw_orders", [mode, ids] =>
    let m ← mode.getStr?
    let xs ← fromJson? (α := List Nat) ids
    if !["oneOf","fixed","any"].contains m || xs.isEmpty || xs.length > 4 ||
        xs.any (fun i => i == 0 || i > 8) then throw "Invalid weighted event"
    return toJson (Geometry.drawOrders m xs)
  | "geometry", "sum_counts", [input,comparison,target] =>
    let raw ← input.getArr?
    let kind ← comparison.getStr?
    let t ← target.getNat?
    if raw.size < 2 || raw.size > Geometry.sumDrawLimit ||
        t > Geometry.sumDrawLimit * Geometry.labelLimit ||
        !((Geometry.sumTests Geometry.testNat 0 0).map Prod.fst).contains kind then
      throw "Invalid independent sum event"
    let bounds ← raw.toList.mapM fun row => do
      let [a,b] := (← row.getArr?).toList | throw "Supply two endpoints"
      let lo ← a.getNat?
      let hi ← b.getNat?
      if lo > hi || hi > Geometry.labelLimit || hi + 1 - lo > Geometry.populationLimit then
        throw "Invalid draw interval"
      pure (lo,hi)
    if Geometry.spaceSize bounds > Geometry.jointLimit then throw "Too many joint outcomes"
    let (lo,hi)::more := bounds | throw "Missing draw interval"
    return toJson (Geometry.sumCounts lo hi more fun x =>
      ((Geometry.sumTests Geometry.testNat x t).lookup kind).getD false)
  | "geometry", "integer_draw", [first,last,selection,tests] =>
    let lo ← first.getNat?
    let hi ← last.getNat?
    let mode ← selection.getStr?
    let rows ← tests.getArr?
    if lo > hi || hi > Geometry.labelLimit || hi + 1 - lo > Geometry.populationLimit ||
        rows.isEmpty || rows.size > Geometry.predicateLimit ||
        !((Geometry.drawModes Geometry.testNat 0 1 0 0).map Prod.fst).contains mode then
      throw "Invalid integer draw domain"
    let ts ← rows.toList.mapM fun raw => do
      let [key, left, right] := (← raw.getArr?).toList | throw "Invalid predicate"
      let k ← key.getStr?
      let a ← left.getNat?
      let b ← right.getNat?
      if !Geometry.validTest (k, a, b) then throw "Invalid draw condition"
      pure (k, a, b)
    return toJson (Geometry.integerDraw lo hi mode ts)
  | "geometry", "sample", [data] =>
    let values ← (← data.getArr?).toList.mapM rational
    let n := values.length
    if n == 0 || n > Geometry.sampleLimit then throw "Invalid sample size"
    let xs := Geometry.sampleOrder (fun x y => !(Rat.lt y x)) values
    let (i,j) := Geometry.middleRanks n
    let total := values.foldl (· + ·) 0
    let stats := Geometry.sampleResults plane (· / ·) 2 (mkRat (Int.ofNat n) 1) total
      xs[0]! xs[n-1]! xs[i]! xs[j]!
    return Json.arr #[Json.arr (xs.map number).toArray, number total, triple stats]
  | "geometry", "interval", [a,b,c,d] =>
    let x ← rational a
    let u ← rational c
    if !Rat.lt x u then throw "Interval must increase"
    return triple (Geometry.intervalResults plane (· / ·) (fun q => if Rat.lt q 0 then 0-q else q)
      (fun sign yes no => if Rat.lt sign 0 then yes () else no) 2 x (← rational b) u (← rational d))
  | "geometry", "modes", [data] =>
    let values ← (← data.getArr?).toList.mapM rational
    if values.isEmpty || values.length > Geometry.sampleLimit then throw "Invalid sample size"
    return Json.arr ((Geometry.modes values).map number).toArray
  | "geometry", "percent_change", [first, last] =>
    let start ← rational first
    let finish ← rational last
    let (positive, zero) := Geometry.percentBasis order 0 start
    if zero then return toJson "undefined"
    if !positive then return Json.null
    return number (Geometry.percentNumerator plane 100 start finish / start)
  | "geometry", "levels", [start, changes] =>
    let origin ← rational start
    let ds ← (← changes.getArr?).toList.mapM rational
    return Json.arr ((origin :: Geometry.cumulative plane origin ds).map number).toArray
  | "geometry", "comparison_bars", [start, readings, low, high] =>
    let initial ← if start == Json.null then pure none else some <$> rational start
    let values ← (← readings.getArr?).toList.mapM rational
    let bars := Geometry.comparisonBars plane order initial values (← low.getBool?) (← high.getBool?)
    return Json.arr (bars.map fun p => Json.arr #[number p.1, toJson p.2]).toArray
  | "geometry", "selected", [v, t, a, b, c] =>
    return toJson (Geometry.selected order (← rational v) (← rational t)
      (← a.getBool?) (← b.getBool?) (← c.getBool?))
  | "geometry", "compatible", [a, b, c] =>
    return toJson (Directed.compatible Directed.truth (← a.getBool?) (← b.getBool?) (← c.getBool?))
  | "geometry", "step_join", [full, touch, left, right] =>
    return toJson (Directed.stepJoin Directed.truth
      (← full.getBool?) (← touch.getBool?) (← left.getBool?) (← right.getBool?))
  | "language", "anchored", [l, r, a, b] =>
    return toJson (Intent.anchored Intent.truth (← l.getStr?) (← r.getStr?) (← a.getStr?) (← b.getStr?))
  | "language", "within_line", [a, b, c, d] =>
    return toJson (Intent.withinLine Intent.truth (fun x y => decide (x ≤ y))
      (← a.getNat?) (← b.getNat?) (← c.getNat?) (← d.getNat?))
  | "language", "separate", [i, a, b, j, c, d] =>
    return toJson (Intent.separate Intent.truth lt (fun x y => decide (x ≤ y))
      (← i.getNat?) (← a.getNat?) (← b.getNat?) (← j.getNat?) (← c.getNat?) (← d.getNat?))
  | "language", "quoted_by", [i, a, b, j, c, d] =>
    return toJson (Intent.quotedBy Intent.truth lt (fun x y => decide (x ≤ y))
      (← i.getNat?) (← a.getNat?) (← b.getNat?) (← j.getNat?) (← c.getNat?) (← d.getNat?))
  | "language", "same_occurrence", [i, a, b, j, c, d, unique] =>
    return toJson (Intent.sameOccurrence Intent.truth lt (fun x y => decide (x ≤ y))
      (← i.getNat?) (← a.getNat?) (← b.getNat?) (← j.getNat?) (← c.getNat?) (← d.getNat?)
      (← unique.getBool?))
  | "language", "laminar", [a, b, c, d] =>
    return toJson (Intent.laminar Intent.truth lt (fun x y => decide (x ≤ y))
      (← a.getNat?) (← b.getNat?) (← c.getNat?) (← d.getNat?))
  | "language", "unique_owner", [a, b] =>
    return toJson (Intent.uniqueOwner Intent.truth (← a.getNat?) (← b.getNat?) 1)
  | "relations", "linked", [a, b, c, d, s] =>
    return toJson (Intent.linked Intent.truth (← a.getStr?) (← b.getStr?)
      (← c.getStr?) (← d.getStr?) (← s.getBool?))
  | "language", "bracket", [a, b, c] =>
    return toJson (Intent.bracket Intent.truth (← a.getStr?) (← b.getStr?) (← c.getBool?))
  | "language", "speaker_outside", [a, b, c, valid] =>
    return toJson (Intent.speakerOutside Intent.truth lt (← a.getNat?) (← b.getNat?)
      (← c.getNat?) (← valid.getBool?))
  | "language", "attribution", [a, b, c, d, e, valid] =>
    return toJson (Intent.attribution Intent.truth lt (← a.getNat?) (← b.getNat?)
      (← c.getNat?) (← d.getNat?) (← e.getNat?) (← valid.getBool?))
  | "language", "copied", [a, b, c, d] =>
    return toJson (Intent.copied Intent.truth (← a.getStr?) (← b.getStr?) (← c.getBool?) (← d.getBool?))
  | "graph", "transition", [a, b, d] =>
    let x ← a.getStr?
    let y ← b.getStr?
    return toJson (Intent.transition Intent.truth x y (x != y) (← d.getBool?))
  | "graph", "stays", [actual, declared] =>
    return toJson (Intent.stays (← fromJson? actual) (← fromJson? declared))
  | "graph", "stay_repair", [a, b, e, x, y, f] =>
    let old ← b.getStr?
    return toJson (Intent.stayRepair Intent.truth old (← e.getStr?) (← x.getStr?) (← y.getStr?)
      (← f.getStr?) ((← a.getStr?) != old))
  | "language", "concern", [s, a, b, x, y] =>
    return toJson (Intent.concern (← s.getStr?) (← a.getStr?) (← b.getStr?) (← x.getStr?) (← y.getStr?))
  | "language", "display_tokens", [source, draft] =>
    return toJson (Intent.displayTokens (← source.getStr?) (← draft.getStr?))
  | "language", "quoted", [source, excerpt] =>
    return toJson (Intent.quoted (← source.getStr?) (← excerpt.getStr?))
  | "language", "shows_unit", [style] =>
    return toJson (Intent.showsUnit (← style.getStr?))
  | "language", "answer_only", [style] =>
    return toJson (Intent.answerOnly (← style.getStr?))
  | "language", "omitted_unit", [supplied, style, source, excerpt, label] =>
    return toJson (Intent.omittedUnit (← supplied.getBool?) (← style.getStr?)
      (← source.getStr?) (← excerpt.getStr?) (← label.getStr?))
  | "language", "reflow", [left, gap, right, whole] =>
    return toJson (Intent.reflow (← left.getStr?) (← gap.getStr?) (← right.getStr?) (← whole.getStr?))
  | "language", "needs_evidence", [source, names] =>
    return toJson (Intent.needsEvidence (← source.getStr?) (← fromJson? names))
  | "language", "bounded_series", [source, span, names, witness] =>
    return toJson (Intent.boundedSeries (← source.getStr?) (← span.getStr?)
      (← fromJson? names) (← fromJson? witness))
  | "language", "caption", [s, d, l, n, v, r] =>
    let source ← s.getStr?
    let draft ← d.getStr?
    let literal ← l.getStr?
    let role ← r.getStr?
    return toJson (Intent.caption Intent.truth "" draft literal (← n.getStr?) (← v.getStr?)
      role (!(Intent.quoted source draft)) (Intent.quoted source literal) (Intent.quoted source role))
  | "language", "stage_labels", [s, a, b] =>
    return toJson (Intent.stageLabels (← s.getStr?) (← fromJson? a) (← fromJson? b))
  | "language", "flow_aliases", [s, labels, extras] =>
    return toJson (Intent.flowAliases (← s.getStr?) (← fromJson? labels) (← fromJson? extras))
  | "language", "clarification", [s, verdict, evidence, question] =>
    return toJson (Intent.clarification (← s.getStr?) (← verdict.getStr?) (← evidence.getStr?)
      (← question.getStr?))
  | "language", "flow_diagram", [stops, draft, read] =>
    return toJson (Intent.flowDiagram (← fromJson? stops) (← fromJson? draft) (← fromJson? read))
  | "language", "flow_reading", [s, r] =>
    return toJson (Flow.reading (← s.getStr?) (← fromJson? r))
  | "graph", "flow_instructions", [ids, paths, blocked] =>
    return toJson (Flow.instructions (← fromJson? ids) (← fromJson? paths) (← fromJson? blocked))
  | "graph", "flow_binding", [s, r, labels, aliases, paths, blocked, witness] =>
    return toJson (Flow.binding (← s.getStr?) (← fromJson? r) (← fromJson? labels)
      (← fromJson? aliases) (← fromJson? paths) (← fromJson? blocked) (← fromJson? witness))
  | "language", "label_series", [s, a, b, numbered] =>
    return toJson (Intent.labelSeries (← s.getStr?) (← fromJson? a) (← fromJson? b)
      (← numbered.getBool?))
  | "graph", "extends_path", [a, b] =>
    return toJson (Intent.extendsPath (A := String) (← fromJson? a) (← fromJson? b))
  | "graph", "complete_path", [a, b] =>
    return toJson (Intent.completePath (A := String) (← fromJson? a) (← fromJson? b))
  | "graph", "unique_pairs", [pairs] =>
    return toJson (Directed.uniquePairs (← fromJson? pairs))
  | "graph", "condition_labels", [labels] =>
    return toJson (Directed.conditionLabels (← fromJson? labels))
  | "graph", "boundary", [nodes, edges, sources] =>
    return toJson (Directed.boundary (← fromJson? nodes) (← fromJson? edges) (← sources.getBool?))
  | "graph", "neighbors", [nodes, edges, pivot, outgoing] =>
    return toJson (Directed.neighbors (← fromJson? nodes) (← fromJson? edges)
      (← pivot.getStr?) (← outgoing.getBool?))
  | "graph", "adjacent", [nodes, edges, pivot] =>
    return toJson (Directed.adjacent (← fromJson? nodes) (← fromJson? edges) (← pivot.getStr?))
  | "graph", "via", [nodes, edges, stops] =>
    return toJson (Directed.via (← fromJson? nodes) (← fromJson? edges) (← fromJson? stops))
  | "graph", "shortest", [nodes, edges, start, target] =>
    return toJson (Directed.shortest (← fromJson? nodes) (← fromJson? edges)
      (← start.getStr?) (← target.getStr?))
  | "graph", "closure", [nodes, edges, exclude] =>
    let ns : List String ← fromJson? nodes
    unless Directed.withinLimit ns do throw "Too many vertices"
    return toJson (closure ns (← fromJson? edges) (← fromJson? exclude))
  | "relations", "relation", [a, b, c, d, w, x, y, z] =>
    -- Fields are exact strings or ordered paths. Preserve their JSON types.
    return toJson (Intent.relation Intent.truth a.compress b.compress c.compress d.compress
      w.compress x.compress y.compress z.compress)
  | "lesson", "lesson_span", [r, v, c, a, b, literal] =>
    return toJson (LessonGuard.span LessonGuard.truth (← r.getStr?) (← v.getStr?) (← c.getStr?)
      (← a.getStr?) (← b.getStr?) (← literal.getBool?))
  | "lesson", "lesson_operands", [a, b] =>
    return toJson (LessonGuard.operands (A := List String) LessonGuard.truth (← fromJson? a) (← fromJson? b))
  | "lesson", "lesson_page", [i, j, r, op, same, reason] =>
    return toJson (LessonGuard.page LessonGuard.truth (← i.getStr?) (← j.getStr?) (← r.getStr?)
      (← op.getStr?) (← same.getBool?) (← reason.getBool?))
  | "lesson", "appendable", [a, b, c, d, e, f, g] =>
    if (← f.getInt?) < 0 then return toJson false
    return toJson (LessonHistory.appendable LessonHistory.check (← a.getNat?) (← b.getNat?)
      (← c.getNat?) (← d.getNat?) (← e.getNat?) (← f.getNat?) (← g.getNat?))
  | _, _, _ => calculate subject op args

def request (line : String) : Result := do
  let j ← Json.parse line
  let [subject, op, args] := (← j.getArr?).toList | throw "Invalid request"
  dispatch (← subject.getStr?) (← op.getStr?) (← args.getArr?).toList

def generatedFile (write : Bool) (file contents : String) : IO Unit := do
  if write then IO.FS.writeFile file contents
  else unless (← IO.FS.readFile file).replace "\r\n" "\n" == contents do
    throw (IO.userError ("Outdated Lean rules in " ++ file))

def exactContracts := Library.database.flatMap fun (_, laws) => laws.map Formulas.Law.contract

def generate (write : Bool) : IO Unit := do
  generatedFile write "src/lean/generated/library_rules.py" (Formulas.python Library.database)
  generatedFile write "src/lean/generated/numerical_rules.py" Numerical.python
  generatedFile write "web/storage/library-rules.js" (Formulas.browser (exactContracts ++ Numerical.contracts))
  generatedFile write "src/lean/generated/guard_rules.py" (← IO.ofExcept (Guards.emit false))
  generatedFile write "web/storage/constraint-rules.js" (Geometry.constraintJS ++ Shadow.constraintJS)
  generatedFile write "web/storage/guard-rules.js" (← IO.ofExcept (Guards.emit true))
  for (name, contents) in [("science", Science.python), ("history", LessonHistory.python),
      ("intent", Intent.python), ("shadow", Shadow.python), ("geometry", Geometry.python),
      ("graph", Directed.python), ("gates", Gates.python), ("annotation", Annotation.python),
      ("flow", Flow.python), ("lesson_guard", LessonGuard.python)] do
    generatedFile write ("src/lean/generated/" ++ name ++ "_rules.py") contents

end Runtime

def main (args : List String) : IO Unit := do
  IO.ofExcept (Formulas.validate Library.database)
  IO.ofExcept (Numerical.validate Runtime.exactContracts)
  if args == ["--check"] then return ← Runtime.generate false
  if args == ["--write"] then return ← Runtime.generate true
  unless args.isEmpty do throw (IO.userError "Expected --check or --write")
  let input ← IO.getStdin
  let output ← IO.getStdout
  repeat
    let line ← input.getLine
    if line.isEmpty then break
    let reply := match Runtime.request line with
      | .ok value => Json.mkObj [("result", value)]
      | .error _ => Json.mkObj [("error", toJson "Invalid rule or operands")]
    output.putStrLn reply.compress
    output.flush
