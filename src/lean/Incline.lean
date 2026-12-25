import Lean.Data.Json

/- Fixed-point arithmetic and screen-space vectors for a sliding block on a
   30° ramp. Lean evaluates the same equations it emits for the browser. -/
namespace Incline

-- Inputs may each have 18 decimal places. Products and near cancellations
-- need guard digits, particularly at the half-cent and sign boundaries.
def precision : Nat := 144
def scale : Int := Int.ofNat (10^precision)
def cosLo : Int :=
  866025403784438646763723170752936183471402626905190314027903489725966508454400018540573093378624287837813070707703351514984972547499476239405827
def cosHi := cosLo + 1

-- cos(30°) is the positive root of 4 x² = 3. Evaluate both endpoints.
theorem cosineBounds :
    0 < cosLo ∧ 4*cosLo^2 < 3*scale^2 ∧ 3*scale^2 < 4*cosHi^2 := by decide

-- A positive component points downhill. The coefficient is nonnegative.
-- Products retain all places until display. All force numerators use scale⁴.
structure Reading (α : Type) where
  name : String
  value : α
  divisor : α

def equations {α : Type} [Mul α] [Add α] (s half mass gravity mu cosine sign : α) :
    List (Reading α) :=
  let unit := s*s*s*s
  let weight := mass*gravity
  let normal := weight*cosine
  let parallel := weight*half*s
  let friction := sign*mu*normal
  let net := parallel + friction
  [⟨"weight", weight*s*s, unit⟩, ⟨"normal", normal*s, unit⟩,
   ⟨"parallel", parallel, unit⟩, ⟨"friction", friction, unit⟩,
   ⟨"net", net, unit⟩, ⟨"acceleration", net, mass*s*s*s⟩]

-- Round the magnitude to nearest hundredth, ties away from zero. Determine
-- direction from the original signed numerator, including sub-cent values.
def cents {α : Type} [Mul α] [Add α] [Div α] (two hundred magnitude divisor : α) : α :=
  (two*hundred*magnitude + divisor) / (two*divisor)

def downhillSign (up : Bool) : Int := if up then -1 else 1
def frictionSign (up : Bool) := -(downhillSign up)

theorem opposesSliding (up : Bool) (force : Int) (h : 0 < force) :
    downhillSign up * (frictionSign up * force) < 0 := by
  cases up <;> simp [downhillSign, frictionSign, h]

-- Both readings share the signed numerator before rounding. Their
-- denominators differ by the mass factor in the fixed-point units.
theorem netAndAcceleration (s half mass g mu cosine : Int) (up : Bool) :
    let drive := mass*g*half*s
    let resistance := mu*(mass*g*cosine)
    let net := if up then drive + resistance else drive - resistance
    let rows := equations s half mass g mu cosine (frictionSign up)
    (rows.drop 4).map (fun r => (r.value, r.divisor)) =
      [(net, s*s*s*s), (net, mass*s*s*s)] := by
  cases up <;> simp [equations, frictionSign, downhillSign, Int.sub_eq_add_neg, Int.neg_mul]

-- In downhill motion the sign changes exactly at force balance, even
-- when the magnitude is too small to survive rounding for display.
theorem reversal (drive resistance : Int) :
    (drive - resistance).sign =
      if drive < resistance then -1 else if drive = resistance then 0 else 1 := by
  split
  · exact Int.sign_eq_neg_one_of_neg (by omega)
  · split
    · subst drive
      simp
    · exact Int.sign_eq_one_of_pos (by omega)

theorem belowHalfCent (magnitude divisor : Int)
    (nonneg : 0 ≤ magnitude) (small : 200 * magnitude < divisor) :
    cents 2 100 magnitude divisor = 0 := by
  unfold cents
  apply Int.ediv_eq_zero_of_lt <;> omega

-- Reify only closed arithmetic on named inputs. No user text becomes code.
structure JS where
  code : String
instance : Mul JS := ⟨fun x y => ⟨"(" ++ x.code ++ "*" ++ y.code ++ ")"⟩⟩
instance : Add JS := ⟨fun x y => ⟨"(" ++ x.code ++ "+" ++ y.code ++ ")"⟩⟩
instance : Div JS := ⟨fun x y => ⟨"(" ++ x.code ++ "/" ++ y.code ++ ")"⟩⟩

-- Compare like units only. All five forces use the same denominator.
-- Use a single scale for the whole lesson, even when friction exceeds weight.
def span : Int := 148
def ticks : Int := 10^12
def forceLength {α : Type} [Mul α] [Div α] (size resolution magnitude largest : α) : α :=
  size * resolution * magnitude / largest

theorem commonScale (size resolution largest : Int) (positive : 0 < largest) :
    forceLength size resolution 0 largest = 0 ∧
    forceLength size resolution largest largest = size * resolution := by
  simp [forceLength, Int.mul_ediv_cancel _ (Int.ne_of_gt positive)]

-- An exact tick count scales linearly. Truncation can break this
-- identity when the original count has a fractional tick.
theorem proportional (size resolution magnitude largest k : Int)
    (ticksExact : largest ∣ size * resolution * magnitude) :
    forceLength size resolution (k * magnitude) largest =
      k * forceLength size resolution magnitude largest := by
  unfold forceLength
  rw [Int.mul_left_comm (size * resolution) k, Int.mul_ediv_assoc _ ticksExact]

def calculator : String :=
  let sign := s!"(up?{frictionSign true}n:{frictionSign false}n)"
  let rows := equations (JS.mk "s") ⟨"(s/2n)"⟩ ⟨"m"⟩ ⟨"g"⟩ ⟨"mu"⟩ ⟨"cos"⟩ ⟨sign⟩
  let round := cents (JS.mk "2n") ⟨"100n"⟩ ⟨"magnitude"⟩ ⟨"unit"⟩
  let len := forceLength (JS.mk s!"{span}n") ⟨s!"{ticks}n"⟩ ⟨"q.magnitude"⟩ ⟨"largest"⟩
  let fields := rows.map fun r =>
    "    " ++ r.name ++ ":read(" ++ r.value.code ++ "," ++ r.divisor.code ++ ")"
  "const rampScale=10n**" ++ toString precision ++ "n;\n" ++
  "const cosLo=" ++ toString cosLo ++ "n;\n" ++
  "const rampCosines=[cosLo,cosLo+1n];\n" ++
  "const rampMotion={up:" ++ toString (downhillSign true) ++ ",down:" ++ toString (downhillSign false) ++ "};\n" ++
  "function rampValues(m,g,mu,up,cos){\n" ++
  "  const s=rampScale;\n" ++
  "  function read(value,unit){\n" ++
  "    const magnitude=value<0n?-value:value;\n" ++
  "    const cents=" ++ round.code ++ ";\n" ++
  "    return {magnitude,cents,sign:value<0n?-1:value>0n?1:0};\n  }\n" ++
  "  const result={\n" ++ String.intercalate ",\n" fields ++ "\n  };\n" ++
  "  const {acceleration,...forces}=result;\n" ++
  "  const largest=Object.values(forces).reduce((a,q)=>a>q.magnitude?a:q.magnitude,0n);\n" ++
  "  for(const q of Object.values(forces))q.length=Number(" ++ len.code ++ ")/" ++ toString ticks ++ ";\n" ++
  "  return result;\n}\n"

-- Integer division has the same meaning for these nonnegative numerators
-- and positive denominators in Lean, JavaScript BigInt and Python.
def python : String :=
  let sign := s!"({frictionSign true} if up else {frictionSign false})"
  let rows := equations (JS.mk "s") ⟨"(s//2)"⟩ ⟨"m"⟩ ⟨"g"⟩ ⟨"mu"⟩ ⟨"cos"⟩ ⟨sign⟩
  let round := cents (JS.mk "2") ⟨"100"⟩ ⟨"magnitude"⟩ ⟨"unit"⟩
  let len := forceLength (JS.mk (toString span)) ⟨toString ticks⟩ ⟨"magnitude"⟩ ⟨"largest"⟩
  let fields := rows.map fun r =>
    "        '" ++ r.name ++ "': (" ++ r.value.code ++ ", " ++ r.divisor.code ++ "),"
  "SCALE = 10**" ++ toString precision ++ "\n" ++
  "COS_LO = " ++ toString cosLo ++ "\n\n\n" ++
  "def ramp_values(m, g, mu, up, cos):\n    s = SCALE\n    return {\n" ++
  String.intercalate "\n" fields ++ "\n    }\n\n\n" ++
  "def cents(magnitude, unit):\n    return " ++ round.code.replace "/" "//" ++ "\n\n\n" ++
  "def force_length(magnitude, largest):\n    return " ++ len.code.replace "/" "//" ++
  " / " ++ toString ticks ++ "\n\n\n"

-- Screen y increases downwards. Draw the block and every force from the
-- same tangent and outward normal. Use the proved cosine interval for
-- projection too, keeping twelve decimal places when emitting the SVG.
structure V where
  x : Int
  y : Int
  deriving DecidableEq

def V.add (a b : V) : V := ⟨a.x+b.x, a.y+b.y⟩
def V.mul (a : V) (k : Int) : V := ⟨k*a.x, k*a.y⟩
def dot (a b : V) := a.x*b.x + a.y*b.y
def places : Nat := 12
def svgUnit : Int := Int.ofNat (10^places)
def pos (x y : Int) : V := ⟨x*svgUnit,y*svgUnit⟩
def tangent : V := ⟨cosLo*svgUnit/scale,svgUnit/2⟩
def normal : V := ⟨tangent.y,-tangent.x⟩
def center := pos 197 192
def point (along away : Int) := (center.add (tangent.mul along)).add (normal.mul away)
def low := point 220 (-30)
def high := point (-180) (-30)
def ramp := [high,low,⟨high.x,low.y⟩,high]
def block := [point (-50) (-30),point 50 (-30),point 50 30,point (-50) 30,point (-50) (-30)]

def down := pos 0 1
def weight := down.mul span
def support := normal.mul span
def slide (up : Bool) := tangent.mul (downhillSign up)
def along (up : Bool) := (slide up).mul span
def drag (up : Bool) := tangent.mul (span * frictionSign up)
def rows := [pos 256 84, pos 256 200, pos 256 316]

abbrev visible (p : V) : Prop :=
  0 ≤ p.x ∧ p.x ≤ 400 * svgUnit ∧ 0 ≤ p.y ∧ p.y ≤ 400 * svgUnit

theorem directions :
    high.x < low.x ∧ high.y < low.y ∧ weight.x = 0 ∧ weight.y > 0 ∧
    dot tangent support = 0 ∧ support.y < 0 ∧
    dot normal normal = dot tangent tangent ∧
    (∀ p ∈ ramp ++ block, visible p) ∧
    (∀ up : Bool, dot (slide up) (drag up) < 0 ∧ dot normal (drag up) = 0 ∧
      dot tangent (along up) * downhillSign up > 0 ∧ dot normal (along up) = 0 ∧
      along (!up) = drag up ∧
      (∀ v ∈ [weight, support, along up], visible (center.add v)) ∧
      (∀ p ∈ rows, visible p ∧ visible (p.add (along up)))) := by decide

def coords (ps : List V) : Lean.Json :=
  .arr ((ps.flatMap fun p => [p.x,p.y]).map fun n =>
    if n = 0 then Lean.toJson 0 else Lean.Json.num ⟨n,places⟩).toArray

def diagram : Lean.Json :=
  let direction := fun up =>
    (toString (downhillSign up), Lean.Json.mkObj [
      ("label", .str (if up then "uphill" else "downhill")),
      ("caption", coords [if up then pos 81 94 else pos 321 205]),
      ("axis", coords [slide up])])
  Lean.Json.mkObj [("ramp",coords ramp), ("block",coords block), ("weight",coords [down]),
    ("center",coords [center]), ("rows",.arr (rows.map fun p => coords [p]).toArray),
    ("normal",coords [normal]), ("directions", Lean.Json.mkObj [direction true, direction false])]
end Incline

def embed (args : List String) (file comment data : String) : IO Unit := do
  let marker := comment ++ " Generated by src/lean/Incline.lean"
  let tail := comment ++ " End generated incline"
  let source := (← IO.FS.readFile file).replace "\r\n" "\n"
  let [before, rest] := source.splitOn marker | throw (IO.userError "Missing calculator marker")
  let [_, after] := rest.splitOn tail | throw (IO.userError "Missing end marker")
  let result := before ++ marker ++ "\n" ++ data ++ "\n" ++ tail ++ after
  if args == ["--write"] then IO.FS.writeFile file result
  else if args != ["--check"] then throw (IO.userError "Expected --write or --check")
  else if result != source then throw (IO.userError "Run lean --run src/lean/Incline.lean --write")

def main (args : List String) : IO Unit := do
  let data := Incline.calculator ++ "const rampDrawing=" ++ Incline.diagram.compress ++ ";"
  if args.isEmpty then return ← IO.println data
  embed args "web/lessons/classroom.js" "//" data
  embed args "src/drawing/vectors.py" "#" (Incline.python ++ "RAMP = " ++ Incline.diagram.compress)
