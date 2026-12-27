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

def classical := [
  contract "pendulum_period" [pos "lengthM" "L" "m", gravity],
  contract "projectile_range" [pos "speedMps" "v" "m/s", angle, gravity] [.le b 90],
  contract "work_angle" [nn "forceN" "F" "N", nn "distanceM" "s" "m", angle] [.le c 180],
  contract "orbital_period" [pos "gmKm3PerS2" "μ" "km³/s²", pos "semiMajorKm" "a" "km"],
  contract "harmonic_position" [nn "amplitudeM" "A" "m", pos "omegaRadPerS" "ω" "rad/s",
    time, val "phaseRad" "φ" "rad"] [.le (b*c) 1000000],
  contract "damped_envelope" [nn "amplitudeM" "A₀" "m", nn "decayPerS" "λ" "1/s", time]
    [.le (b*c) 600]]

def relativity := [
  contract "rapidity" [beta "beta" "β"],
  -- Beyond this rapidity the returned speed approaches binary64 saturation.
  contract "speed_from_rapidity" [val "rapidity" "η"] (bounded a 15),
  contract "relative_rapidity" [beta "objectBeta" "u", beta "frameBeta" "v"],
  contract "aberration" [beta "beta" "β", angle] [.le b 180],
  contract "relativistic_kinetic" [pos "restEnergyMeV" "E₀" "MeV", beta "beta" "β"],
  -- Only the leading weak-field term. Restrict rₛ/b to at most one percent.
  contract "light_deflection" [pos "schwarzschildKm" "rₛ" "km", pos "impactKm" "b" "km"]
    [.le (100*a) b]]

def quantum := [
  contract "spin_projection" [angle] [.le a 180],
  contract "phase_interference" [nn "intensity1" "I₁", nn "intensity2" "I₂",
    val "phaseDeg" "δ" "°"],
  contract "rabi_transition" [nn "rabiRadPerS" "Ω" "rad/s", time] [.le (a*b) 1000000],
  contract "box_density" [⟨"level", "n", "", .index⟩, pos "widthNm" "L" "nm",
    nn "positionNm" "x" "nm"] [.le c b],
  contract "bloch_vector" [nn "polarDeg" "θ" "°", val "azimuthDeg" "φ" "°"] [.le a 180],
  contract "fringe_visibility" [nn "intensity1" "I₁", nn "intensity2" "I₂"] [.lt 0 (a+b)]]

-- Swapping the two adjacent sides leaves both arguments of the
-- angle kernel unchanged, including the sign of the cosine numerator.
theorem adjacent_symmetry {R : Type} [Lean.Grind.CommRing R] (x y z : R) :
    (x+y+z)*(x+y-z)*(x+z-y)*(y+z-x) = (y+x+z)*(y+x-z)*(y+z-x)*(x+z-y) ∧
    x*x+y*y-z*z = y*y+x*x-z*z := by
  grind

def mathematics := [
  contract "log_base" [pos "value" "x", pos "base" "b"] [.ne b 1],
  contract "polar_coordinates" [val "x" "x", val "y" "y"] [.lt 0 (a*a+b*b)]
    (lengths := ["x","y"]) (powers := [1,0]),
  -- The standard normal lower tail stays in the normal binary64 range.
  contract "normal_cdf" [val "value" "x", val "mean" "μ", pos "stdDev" "σ"]
    [.le (b-37*c) a],
  contract "triangle_angle" [pos "sideA" "a", pos "sideB" "b", pos "opposite" "c"]
    (triangleChecks a b c) (lengths := ["sideA","sideB","opposite"]) (powers := [0]) (interchangeable := ["sideA","sideB"]),
  contract "regular_polygon" [⟨"sides", "n", "", .index⟩, pos "side" "a"] [.le 3 a] (lengths := ["side"]) (powers := [2]),
  contract "circular_sector" [pos "radius" "r", angle] [.le b 360] (lengths := ["radius"]) (powers := [1,2])]

def chemistry :=
  let temp := pos "temperatureK" "T" "K"
  let gas := pos "gasConstantJPerMolK" "R" "J/(mol·K)"
  [
    contract "ph_from_activity" [pos "hydrogenActivity" "aH"],
    contract "buffer_ph" [val "pKa" "pKa", pos "baseActivity" "B", pos "acidActivity" "A"],
    contract "beer_lambert" [⟨"transmittance", "T", "", .probability⟩] [.lt 0 a],
    contract "first_order_remaining" [nn "initialMol" "n₀" "mol", nn "ratePerS" "k" "1/s", time]
      [.le (b*c) 600],
    contract "arrhenius_rate" [pos "prefactorPerS" "A" "1/s", nn "activationJPerMol" "Eₐ" "J/mol",
      gas, temp] [.le b (600*c*d)],
    contract "equilibrium_gibbs" [pos "equilibriumK" "K", gas, temp]]

def biology := [
  contract "shannon_diversity" [count "group1" "a", count "group2" "b", count "group3" "c"]
    [.lt 0 (a+b+c)],
  contract "species_area" [⟨"species", "S", "", .index⟩, pos "areaKm2" "A" "km²",
    pos "newAreaKm2" "B" "km²", ⟨"exponent", "z", "", .probability⟩],
  contract "population_projection" [population, rate, years] (bounded (b*c) 600),
  contract "population_doubling" [pos "annualMultiplier" "λ"] [.lt 1 a],
  contract "population_logistic" [population, ⟨"capacity", "K", "", .index⟩,
    nn "annualRate" "r" "1/yr", years] [.le (c*d) 600],
  contract "canopy_light" [nn "extinction" "k", nn "leafAreaIndex" "L"] [.le (a*b) 600]]

def database : List (String × List Contract) := [
  ("classical", classical), ("relativity", relativity), ("quantum", quantum),
  ("mathematics", mathematics), ("chemistry", chemistry), ("biology", biology)]

def contracts := database.flatMap Prod.snd

def validate (exact : List Contract) : Except String Unit := do
  let names := (contracts ++ exact).map Contract.name
  unless names.eraseDups.length == names.length do throw "Duplicate worksheet operation"
  for k in contracts do
    let keys := k.inputs.map Input.name
    unless k.lengths.eraseDups == k.lengths && k.lengths.isEmpty == k.powers.isEmpty &&
        k.lengths.all (fun key => k.inputs.any (fun i => i.name == key && i.unit == "")) &&
        k.powers.all (· ≤ 2) do throw ("Invalid shared length scale " ++ k.name)
    unless k.interchangeable.eraseDups == k.interchangeable &&
        k.interchangeable.all keys.contains do throw ("Invalid exchange group " ++ k.name)
    unless keys.length > 0 && keys.length ≤ 8 && keys.eraseDups == keys &&
        (k.checks.flatMap Check.slots).all (· < keys.length) do
      throw ("Invalid numerical contract " ++ k.name)

def python : String := Id.run do
  let mut data := "# Generated by src/lean/Numerical.lean. Run python -B -m src.lean write.\n" ++
    "from fractions import Fraction as F\n\nCONTRACTS = {\n"
  let mut code := "def check(op, values):\n"
  for (subject, kernels) in database do
    for k in kernels do
      data := data ++ "    " ++ quoteText k.name ++ ": " ++
        (Lean.Json.mkObj (k.metadata subject)).compress ++ ",\n"
      code := code ++ k.python ++ "        return True\n"
  return data ++ "}\n\n\n" ++ code ++ "    raise ValueError('Unknown numerical operation.')\n"

end Numerical
