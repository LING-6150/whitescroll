import Formulas

/- Domain contracts for the Python numerical library. Lean checks each original
   decimal as a rational. The transcendental values themselves are estimates.
   Bound exponential arguments to ±600 to leave room for unit scaling in
   binary64, and angular products to 10^6 radians for phase resolution. -/
namespace Numerical
open Formulas

private def a := Poly.slot 0
private def b := Poly.slot 1
private def c := Poly.slot 2
private def d := Poly.slot 3

private def val (key symbol : String) (unit := "") : Input := ⟨key, symbol, unit, .signed⟩
private def pos (key symbol : String) (unit := "") : Input := ⟨key, symbol, unit, .positive⟩
private def nn (key symbol : String) (unit := "") : Input := ⟨key, symbol, unit, .nonnegative⟩
private def count (key symbol : String) : Input := ⟨key, symbol, "", .count⟩
private def beta (key symbol : String) : Input := ⟨key, symbol, "", .beta⟩
private def angle := nn "angleDeg" "θ" "°"
private def time := nn "seconds" "t" "s"
private def gravity := pos "gravityMps2" "g" "m/s²"
private def years := nn "years" "t" "yr"
private def rate := val "annualRate" "r" "1/yr"
private def population : Input := ⟨"population", "N₀", "", .index⟩
private def bounded (x limit : Poly) := [Check.le (0-limit) x, Check.le x limit]

/- A worksheet must admit its operands before evaluation. Afterwards check
   the complete vector of binary64 values (as exact rationals), followed by
   the displayed decimals in the same order. These are necessary conditions,
   not an implementation or a proof of a transcendental function. -/
structure Kernel where
  input : Contract
  outputs : List Domain
  limits : List Check

private def sq (x : Poly) := x * x

-- Closed algebraic bounds on floating results allow a relative 10⁻¹²
-- margin. The declared domains themselves, including probabilities, are exact.
private def atMost (x hi : Poly) : Check :=
  .le (1000000000000*x) (1000000000001*hi)

private def near (x target : Poly) : Check :=
  .le (sq (1000000000000*(x-target))) (sq target)

private def signOf (y x : Poly) : Check := .le 0 (y*x)

private def kernel (name : String) (outputs : List Domain) (inputs : List Input)
    (conditions : List Check := []) (limits : List Check := [])
    (lengths : List String := []) (powers : List Nat := []) : Kernel :=
  ⟨contract name inputs conditions lengths powers, outputs, limits⟩

-- Twelve significant decimal digits incur at most 5·10⁻¹² relative error.
-- The squared form handles negative readings and requires zero to stay zero.
def displayCheck (x shown : Poly) : Check :=
  .le (sq (200000000000*(shown-x))) (sq x)

def Kernel.presentation (k : Kernel) : Contract :=
  let n := k.input.inputs.length
  let size := k.outputs.length
  let columns := fun (label : String) => k.outputs.zipIdx.map fun (d,i) =>
    Input.mk (label ++ toString i) (label ++ toString i) "" d
  let display := (List.range size).map fun i =>
    displayCheck (.slot (n+i)) (.slot (n+size+i))
  let checked := contract k.input.name (k.input.inputs ++ columns "estimate" ++ columns "display")
    (k.input.checks ++ k.limits)
  {checked with checks := checked.checks ++ display}

theorem display_checked (k : Kernel) (xs : List Std.Internal.Rat)
    (h : k.presentation.accepts xs = true) (i : Nat) (hi : i < k.outputs.length) :
    (displayCheck (.slot (k.input.inputs.length+i))
      (.slot (k.input.inputs.length+k.outputs.length+i))).holds xs = true := by
  apply ((Contract.accepts_iff ..).mp h).2
  simp only [Kernel.presentation, List.mem_append]
  exact Or.inr (List.mem_map.mpr ⟨i, List.mem_range.mpr hi, rfl⟩)

-- Inputs occupy slots a through d. Additional slots hold the longer tuples.
private def e := Poly.slot 4

def classical := [
  kernel "pendulum_period" [.positive] [pos "lengthM" "L" "m", gravity]
    [] [.le (36*a) (sq c*b), .le (sq c*b) (40*a)],
  kernel "projectile_range" [.nonnegative] [pos "speedMps" "v" "m/s", angle, gravity] [.le b 90]
    [atMost (d*c) (sq a)],
  kernel "work_angle" [.signed] [nn "forceN" "F" "N", nn "distanceM" "s" "m", angle] [.le c 180]
    [atMost d (a*b), atMost (0-d) (a*b), signOf d (90-c)],
  kernel "orbital_period" [.positive] [pos "gmKm3PerS2" "μ" "km³/s²", pos "semiMajorKm" "a" "km"]
    [] [.le (36*sq b*b) (sq c*a), .le (sq c*a) (40*sq b*b)],
  kernel "harmonic_position" [.signed] [nn "amplitudeM" "A" "m", pos "omegaRadPerS" "ω" "rad/s",
    time, val "phaseRad" "φ" "rad"] [.le (b*c) 1000000]
    [atMost e a, atMost (0-e) a],
  kernel "damped_envelope" [.nonnegative] [nn "amplitudeM" "A₀" "m", nn "decayPerS" "λ" "1/s", time] [.le (b*c) 600]
    [atMost d a]]

def relativity := [
  kernel "rapidity" [.signed] [beta "beta" "β"]
    [] [signOf b a, atMost (sq a) (sq b)],
  -- Beyond this rapidity the returned speed approaches binary64 saturation.
  kernel "speed_from_rapidity" [.beta] [val "rapidity" "η"] (bounded a 15)
    [signOf b a],
  kernel "relative_rapidity" [.signed] [beta "objectBeta" "u", beta "frameBeta" "v"]
    [] [signOf c (a-b)],
  kernel "aberration" [.nonnegative] [beta "beta" "β", angle] [.le b 180]
    [.le c 180],
  kernel "relativistic_kinetic" [.nonnegative] [pos "restEnergyMeV" "E₀" "MeV", beta "beta" "β"]
    [] [near (sq (a+c)*(1-sq b)) (sq a)],
  -- Only the leading weak-field term. Restrict rₛ/b to at most one percent.
  kernel "light_deflection" [.positive] [pos "schwarzschildKm" "rₛ" "km", pos "impactKm" "b" "km"] [.le (100*a) b]
    [near (b*c) (2*a)]]

def quantum := [
  kernel "spin_projection" [.probability] [angle] [.le a 180]
    [signOf (2*b-1) (90-a)],
  kernel "phase_interference" [.nonnegative] [nn "intensity1" "I₁", nn "intensity2" "I₂",
    val "phaseDeg" "δ" "°"]
    [] [atMost d (2*(a+b))],
  kernel "rabi_transition" [.probability] [nn "rabiRadPerS" "Ω" "rad/s", time] [.le (a*b) 1000000],
  kernel "box_density" [.nonnegative] [⟨"level", "n", "", .index⟩, pos "widthNm" "L" "nm",
    nn "positionNm" "x" "nm"] [.le c b]
    [atMost (d*b) 2],
  kernel "bloch_vector" [.signed, .signed, .signed] [nn "polarDeg" "θ" "°", val "azimuthDeg" "φ" "°"] [.le a 180]
    [near (sq c+sq d+sq e) 1],
  kernel "fringe_visibility" [.probability] [nn "intensity1" "I₁", nn "intensity2" "I₂"] [.lt 0 (a+b)]
    [near (sq (c*(a+b))) (4*a*b)]]

-- For a right triangle the area is half the leg product and also
-- inradius times semiperimeter. Avoid subtracting nearly equal lengths.
theorem right_triangle_inradius {R : Type} [Lean.Grind.CommRing R]
    (x y h r inv : R) (pythagoras : h*h = x*x+y*y)
    (nonzero : (x+y+h)*inv = 1) (area : r*(x+y+h) = x*y) :
    r = x*y*inv ∧ 2*r = x+y-h := by
  have factor : (x+y-h)*(x+y+h) = 2*x*y := by grind
  constructor
  · grind
  · have equal : 2*r*(x+y+h) = (x+y-h)*(x+y+h) := by grind
    grind

-- Vieta's identities characterize the complete pair, including multiplicity.
-- The kernel checks their numerical residuals and the signed root separation.
theorem quadratic_factorization {R : Type} [Lean.Grind.CommRing R]
    (a b c u v x : R) (sum : a*(u+v) + b = 0) (product : a*u*v = c) :
    a*x*x + b*x + c = a*(x-u)*(x-v) ∧
    (a*(v-u))*(a*(v-u)) = b*b - 4*a*c := by
  have h : b = 0-a*(u+v) := by grind
  rw [h, ← product]
  constructor <;> grind

def mathematics := [
  kernel "quadratic_roots" [.signed, .signed] [val "a" "a", val "b" "b", val "c" "c"]
    [.ne a 0, .le (4*a*c) (sq b)]
    -- Scale the sum by both terms so opposite signs cannot cause a
    -- spurious rejection from cancellation. The product must preserve zero.
    [.le (sq (1000000000000*(a*(d+e)+b))) (sq (a*d)+sq (a*e)+sq b),
     near (a*d*e) c, .le 0 (a*(e-d)), near (sq (a*(e-d))) (sq b-4*a*c)],
  kernel "right_triangle" [.positive, .positive] [pos "legA" "a", pos "legB" "b"]
    [] [near (sq c) (sq a+sq b), near (d*(a+b+c)) (a*b)]
    (lengths := ["legA","legB"]) (powers := [1,1]),
  kernel "log_base" [.signed] [pos "value" "x", pos "base" "b"] [.ne b 1]
    [signOf c ((a-1)*(b-1))],
  kernel "polar_coordinates" [.positive, .signed] [val "x" "x", val "y" "y"] [.lt 0 (a*a+b*b)]
    [near (sq c) (sq a+sq b), .le (0-180) d, .le d 180]
    (lengths := ["x","y"]) (powers := [1,0]),
  -- The standard normal lower tail stays in the normal binary64 range.
  kernel "normal_cdf" [.probability] [val "value" "x", val "mean" "μ", pos "stdDev" "σ"] [.le (b-37*c) a]
    -- Write z = (x-μ)/σ. The density on [0,1] lies between 1/6 and 1/2.
    -- Bound |2p-1| above by 2|z| (allow rounding, keep the exact centre)
    -- and below by |z|/(3√(1+z²)), allowing absolute error near the centre.
    [signOf (2*d-1) (a-b), .le (sq (c*(2*d-1))) (4*sq (a-b)),
     .le (sq (1000000000000*(a-b)))
       (9*(sq (a-b)+sq c)*(sq (1000000000000*(2*d-1))+1))],
  kernel "triangle_angle" [.nonnegative] [pos "sideA" "a", pos "sideB" "b", pos "opposite" "c"] (triangleChecks a b c)
    [.le d 180, signOf (90-d) (sq a+sq b-sq c)]
    (lengths := ["sideA","sideB","opposite"]) (powers := [0]),
  kernel "regular_polygon" [.positive] [⟨"sides", "n", "", .index⟩, pos "side" "a"] [.le 3 a]
    (lengths := ["side"]) (powers := [2]),
  kernel "circular_sector" [.nonnegative, .nonnegative] [pos "radius" "r", angle] [.le b 360]
    [near (2*d) (a*c), .le (3*a*b) (180*c), .le (180*c) (4*a*b)]
    (lengths := ["radius"]) (powers := [1,2])]

def chemistry :=
  let temp := pos "temperatureK" "T" "K"
  let gas := pos "gasConstantJPerMolK" "R" "J/(mol·K)"
  [
    kernel "ph_from_activity" [.signed] [pos "hydrogenActivity" "aH"]
    [] [signOf b (1-a)],
    -- For t > 0 the magnitude of log₁₀(t) is bounded by t + 1/t.
    kernel "buffer_ph" [.signed] [val "pKa" "pKa", pos "baseActivity" "B", pos "acidActivity" "A"]
      [] [.le (sq ((d-a)*b*c)) (sq (sq b+sq c))],
    kernel "beer_lambert" [.nonnegative] [⟨"transmittance", "T", "", .probability⟩] [.lt 0 a],
    kernel "first_order_remaining" [.nonnegative] [nn "initialMol" "n₀" "mol", nn "ratePerS" "k" "1/s", time] [.le (b*c) 600]
    [atMost d a],
    kernel "arrhenius_rate" [.positive] [pos "prefactorPerS" "A" "1/s", nn "activationJPerMol" "Eₐ" "J/mol",
      gas, temp] [.le b (600*c*d)]
    [atMost e a],
    kernel "equilibrium_gibbs" [.signed] [pos "equilibriumK" "K", gas, temp]
    [] [signOf d (1-a)]]

def biology := [
  kernel "shannon_diversity" [.nonnegative] [count "group1" "a", count "group2" "b", count "group3" "c"] [.lt 0 (a+b+c)]
    [.le d 2],
  kernel "species_area" [.positive] [⟨"species", "S", "", .index⟩, pos "areaKm2" "A" "km²",
    pos "newAreaKm2" "B" "km²", ⟨"exponent", "z", "", .probability⟩]
    [] [signOf (e-a) (c-b)],
  kernel "population_projection" [.positive] [population, rate, years] (bounded (b*c) 600)
    [signOf (d-a) b],
  kernel "population_doubling" [.positive] [pos "annualMultiplier" "λ"] [.lt 1 a],
  kernel "population_logistic" [.positive] [population, ⟨"capacity", "K", "", .index⟩,
    nn "annualRate" "r" "1/yr", years] [.le (c*d) 600]
    [.le (0-sq (a+b)) (1000000000000*(e-a)*(b-e))],
  kernel "canopy_light" [.probability] [nn "extinction" "k", nn "leafAreaIndex" "L"] [.le (a*b) 600]
    [.lt 0 c]]

def database : List (String × List Kernel) := [
  ("classical", classical), ("relativity", relativity), ("quantum", quantum),
  ("mathematics", mathematics), ("chemistry", chemistry), ("biology", biology)]

def kernels := database.flatMap Prod.snd
def contracts := kernels.map Kernel.input
def presentations := kernels.map Kernel.presentation

def validate (exact : List Contract) : Except String Unit := do
  let names := (contracts ++ exact).map Contract.name
  unless names.eraseDups.length == names.length do throw "Duplicate worksheet operation"
  for entry in kernels do
    let k := entry.input
    let n := k.inputs.length + entry.outputs.length
    unless entry.outputs.length > 0 && entry.outputs.length ≤ 3 &&
        (entry.limits.flatMap Check.slots).all (· < n) &&
        entry.limits.all (fun check => check.slots.any (· ≥ k.inputs.length)) do
      throw ("Invalid numerical output contract " ++ k.name)
    unless k.lengths.eraseDups == k.lengths && k.lengths.isEmpty == k.powers.isEmpty &&
        (k.powers.isEmpty || k.powers.length == entry.outputs.length) &&
        k.lengths.all (fun key => k.inputs.any (fun i => i.name == key && i.unit == "")) &&
        k.powers.all (· ≤ 2) do throw ("Invalid shared length scale " ++ k.name)
    let keys := k.inputs.map Input.name
    unless keys.length > 0 && keys.length ≤ 8 && keys.eraseDups == keys &&
        (k.checks.flatMap Check.slots).all (· < keys.length) do
      throw ("Invalid numerical contract " ++ k.name)

private def table (name function : String) (select : Kernel → Contract) : String := Id.run do
  let mut data := name ++ " = {\n"
  let mut code := "def " ++ function ++ "(op, values):\n"
  for (subject, entries) in database do
    for entry in entries do
      let k := select entry
      data := data ++ "    " ++ quoteText k.name ++ ": " ++
        (Lean.Json.mkObj (k.metadata subject)).compress ++ ",\n"
      code := code ++ k.python ++ "        return True\n"
  return data ++ "}\n\n\n" ++ code ++ "    raise ValueError('Unknown numerical operation.')\n"

def python : String :=
  "# Generated by src/lean/Numerical.lean. Run python -B -m src.lean write.\n" ++
  "from fractions import Fraction as F\n\n" ++ table "CONTRACTS" "check" Kernel.input ++
  "\n\n" ++ table "PRESENTATIONS" "check_presentation" Kernel.presentation

end Numerical
