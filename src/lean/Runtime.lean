import Std.Internal.Rat
import Science
import Library
import Numerical
import Geometry
import Shadow
import DirectedGraph
import Guards
import Intent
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
def lt (a b : Nat) := decide (a < b)

def arithmetic : Science.Ops Rat := ⟨(· + ·), (· - ·), (· * ·)⟩
def plane : Geometry.Ops Rat := ⟨(· + ·), (· - ·), (· * ·)⟩
def history : LessonHistory.Arithmetic Rat := ⟨(· + ·), (· - ·), (· * ·)⟩
def shadow : Shadow.Ops Rat := ⟨(· + ·), (· - ·), (· * ·)⟩

def calculate (subject op : String) (inputs : List Json) : Result := do
  let qs ← inputs.mapM rational
  match subject, op, qs with
  | "numerical", name, values =>
    let some k := Numerical.contracts.find? (·.name == name) | throw "Unknown numerical kernel"
    if k.inputs.length != values.length then throw "Wrong numerical arity"
    if k.accepts values then return toJson true
    return toJson (k.checks.findIdx fun g => !g.holds values)
  | "library", name, values =>
    let some law := Library.find? name | throw "Unknown library operation"
    if law.inputs.length != values.length then throw "Wrong library arity"
    match law.run values with
    | none => return toJson (law.checks.findIdx fun g => !g.holds values)
    | some readings => return Json.arr (readings.map pair).toArray
  | "arithmetic", "add", [a, b] => return number (arithmetic.add a b)
  | "arithmetic", "subtract", [a, b] => return number (arithmetic.sub a b)
  | "arithmetic", "multiply", [a, b] => return number (arithmetic.mul a b)
  | "arithmetic", "divide", [a, b] =>
    if b.num == 0 then throw "Zero divisor"
    return number (a / b)
  | "arithmetic", "percent", [a, b] => return number (a * b / (mkRat 100 1))
  | "arithmetic", "power", [a, b] =>
    if b.den != 1 || b.num.natAbs > 12 || (a.num == 0 && b.num ≤ 0) then
      throw "Invalid exponent"
    let base := if b.num < 0 then a.inv else a
    return number ((List.range b.num.natAbs).foldl (fun v _ => v * base) (mkRat 1 1))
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
  | "geometry", "affine", [x, v, t] => return number (Geometry.affine plane x v t)
  | "geometry", "inset", [w, h, d] =>
    let (a, b, area) := Geometry.inset plane w h d
    return Json.arr #[number a, number b, number area]
  | "geometry", "radicand", [r, h] => return number (Geometry.radicand plane r h)
  | "geometry", "point", [x, h, p, q, t] => return pair (Geometry.point plane x h p q t)
  | "geometry", "project", [a, b, x, y] => return pair (Geometry.project plane a b x y)
  | "optics", "offset", [s, p, x] => return number (Shadow.offset shadow s p x)
  | "optics", "margin", [s, b, d, x] => return number (Shadow.margin shadow s b d x)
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
  | "guard", name, rows =>
    return toJson (← Guards.check name (← rows.mapM (fromJson? (α := Guards.Ids))))
  | "geometry", "contains", [a, b, l, r, x] =>
    return toJson (Geometry.contains ⟨Rat.lt, (· == ·), (· || ·), (· && ·)⟩
      (← rational a) (← rational b) (← l.getBool?) (← r.getBool?) (← rational x))
  | "geometry", "compatible", [a, b, c] =>
    return toJson (Directed.compatible Directed.truth (← a.getBool?) (← b.getBool?) (← c.getBool?))
  | "language", "anchored", [l, r, a, b] =>
    return toJson (Intent.anchored Intent.truth (← l.getStr?) (← r.getStr?) (← a.getStr?) (← b.getStr?))
  | "language", "within_line", [a, b, c, d] =>
    return toJson (Intent.withinLine Intent.truth (fun x y => decide (x ≤ y))
      (← a.getNat?) (← b.getNat?) (← c.getNat?) (← d.getNat?))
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
  | "language", "quoted", [source, excerpt] =>
    return toJson (Intent.quoted (← source.getStr?) (← excerpt.getStr?))
  | "graph", "extends_path", [a, b] =>
    return toJson (Intent.extendsPath (A := String) (← fromJson? a) (← fromJson? b))
  | "graph", "complete_path", [a, b] =>
    return toJson (Intent.completePath (A := String) (← fromJson? a) (← fromJson? b))
  | "graph", "unique_pairs", [pairs] =>
    return toJson (Directed.uniquePairs (← fromJson? pairs))
  | "graph", "condition_labels", [labels] =>
    return toJson (Directed.conditionLabels (← fromJson? labels))
  | "graph", "closure", [nodes, edges, exclude] =>
    let ns : List String ← fromJson? nodes
    if ns.length > 12 then throw "Too many vertices"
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
  generatedFile write "web/storage/guard-rules.js" (← IO.ofExcept (Guards.emit true))
  for (name, contents) in [("science", Science.python), ("history", LessonHistory.python),
      ("intent", Intent.python), ("shadow", Shadow.python), ("geometry", Geometry.python),
      ("graph", Directed.python), ("lesson_guard", LessonGuard.python)] do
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
