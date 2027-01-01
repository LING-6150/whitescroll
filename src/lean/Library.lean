import Formulas

/- Subject catalogue. Quantities use the units on each field. No dimensional
   constant or measurement is inferred from a title or supplied by a model
   as executable code. The algebraic lemmas check consequences of the stated
   models, not empirical laws or the interpretation of a word problem. -/
namespace Library
open Formulas

private def a := Poly.slot 0
private def b := Poly.slot 1
private def c := Poly.slot 2
private def d := Poly.slot 3
private def e := Poly.slot 4
private def f := Poly.slot 5

private def val (key symbol : String) (unit := "") : Input := ⟨key, symbol, unit, .signed⟩
private def pos (key symbol : String) (unit := "") : Input := ⟨key, symbol, unit, .positive⟩
private def nn (key symbol : String) (unit := "") : Input := ⟨key, symbol, unit, .nonnegative⟩
private def count (key symbol : String) : Input := ⟨key, symbol, "", .count⟩
private def index (key symbol : String) : Input := ⟨key, symbol, "", .index⟩
private def prob (key symbol : String) : Input := ⟨key, symbol, "", .probability⟩
private def beta (key symbol : String) : Input := ⟨key, symbol, "", .beta⟩

variable {A : Type} {R : Type} [Lean.Grind.CommRing R]

def sq [Mul A] (x : A) := x*x
def norm [Mul A] [Add A] (x y : A) := sq x + sq y
def dot [Mul A] [Add A] (x y u v : A) := x*u + y*v
def det [Mul A] [Sub A] (x y u v : A) := x*v - y*u
def balance [Add A] [Sub A] (initial gained lost : A) := initial + gained - lost

namespace Classical

def relative [Sub A] (v frame : A) := v - frame

theorem frame_shift (v w shift : R) :
    relative (v+shift) (w+shift) = relative v w := by
  simp only [relative]; grind

-- For constant acceleration, eliminating the change in velocity gives
-- twice the signed displacement. Travel distance additionally needs direction.
theorem velocity_interval (u v t accel dx : R)
    (hv : v = u + accel*t) (hx : 2*dx = 2*u*t + accel*t*t) :
    v-u = accel*t ∧ (u+v)*t = 2*dx := by
  grind

theorem collision_momentum (m n u v after : R)
    (h : (m+n)*after = dot m n u v) :
    m*(after-u) + n*(after-v) = 0 := by
  simp only [dot] at h; grind

theorem work_additive (x y u v p q : R) :
    dot x y (u+p) (v+q) = dot x y u v + dot x y p q := by
  simp only [dot]; grind

-- Equivalent power formulas under Ohm's law and the passive sign convention.
theorem resistor_power (u i r : R) (h : u = i*r) :
    u*i = sq i*r ∧ (u*i)*r = sq u := by
  simp only [sq]
  grind

def laws : List Law :=
  let mass := pos "massKg" "m" "kg"
  let speed := val "velocityMps" "v" "m/s"
  let time := nn "seconds" "t" "s"
  let radius := pos "radiusM" "r" "m"
  let pair := [pos "mass1Kg" "m₁" "kg", pos "mass2Kg" "m₂" "kg"]
  let k := pos "springNPerM" "k" "N/m"
  let force := val "forceN" "F" "N"
  let resistance := pos "resistanceOhm" "R" "Ω"
  [
    law "ohm_ir" "Resistor voltage drop and power from current and resistance"
      [val "currentA" "I" "A", resistance] [out "U" "V" (a*b), out "P" "W" (sq a*b)],
    law "ohm_vr" "Resistor current and power from voltage drop and resistance"
      [val "voltageV" "U" "V", resistance] [out "I" "A" a b, out "P" "W" (sq a) b],
    law "ohm_vi" "Resistance and power from positive voltage and current magnitudes"
      [pos "voltageV" "U" "V", pos "currentA" "I" "A"] [out "R" "Ω" a b, out "P" "W" (a*b)],
    law "momentum" "Signed linear momentum" [mass,speed] [out "p" "kg·m/s" (a*b)],
    law "impulse" "Impulse of constant or mean force" [force,time] [out "J" "N·s" (a*b)],
    law "relative_velocity" "Galilean velocity in a moving frame" [speed,val "frameMps" "u" "m/s"]
      [out "v′" "m/s" (relative a b)],
    law "force_components" "Resultant of two planar forces"
      [val "fx1N" "X₁" "N",val "fy1N" "Y₁" "N",val "fx2N" "X₂" "N",val "fy2N" "Y₂" "N"]
      [out "Fₓ" "N" (a+c), out "Fᵧ" "N" (b+d), radical "|F|" "N" 1 (norm (a+c) (b+d))],
    law "velocity_interval"
      "Signed displacement and acceleration from initial and final velocities (rest means zero) and elapsed time at constant acceleration along one axis"
      [val "initialMps" "u" "m/s", val "finalMps" "v" "m/s", pos "seconds" "t" "s"]
      [out "Δx" "m" ((a+b)*c) 2, out "a" "m/s²" (b-a) c],
    law "acceleration" "Signed acceleration from net force" [val "netForceN" "F" "N",mass]
      [out "a" "m/s²" a b],
    law "projectile" "Constant gravity, up positive, no drag, displacement from launch"
      [val "vxMps" "uₓ" "m/s",val "vyMps" "uᵧ" "m/s",pos "gravityMps2" "g" "m/s²",time]
      [out "Δx" "m" (a*d),out "Δy" "m" (2*b*d-c*sq d) 2,out "vᵧ" "m/s" (b-c*d)],
    law "work_2d" "Work by a constant planar force"
      [val "fxN" "Fₓ" "N",val "fyN" "Fᵧ" "N",val "dxM" "x" "m",val "dyM" "y" "m"]
      [out "W" "J" (dot a b c d)],
    law "mean_power" "Average mechanical power" [val "workJ" "W" "J",pos "durationS" "t" "s"]
      [out "P" "W" a b],
    law "gravity_energy" "Potential energy change in a uniform field, up positive"
      [mass,pos "gravityMps2" "g" "m/s²",val "heightChangeM" "Δh" "m"] [out "ΔU" "J" (a*b*c)],
    law "spring" "Ideal Hooke spring force and stored energy from equilibrium"
      [k,val "extensionM" "x" "m"] [out "F" "N" (0-a*b),out "U" "J" (a*sq b) 2],
    law "spring_frequency" "Angular frequency of an ideal undamped mass on a spring"
      [k,mass] [radical "ω" "rad/s" 1 a b],
    law "circular_motion" "Inward acceleration and radial net force"
      [mass,speed,radius] [out "aᵣ" "m/s²" (sq b) c,out "Fᵣ" "N" (a*sq b) c],
    law "torque_2d" "Signed torque about the origin, counterclockwise positive"
      [val "xM" "x" "m",val "yM" "y" "m",val "fxN" "Fₓ" "N",val "fyN" "Fᵧ" "N"]
      [out "τ" "N·m" (det a b c d)],
    law "rigid_rotation" "Angular momentum and kinetic energy about a fixed principal axis"
      [pos "inertiaKgM2" "I" "kg·m²",val "omegaRadPerS" "ω" "rad/s"]
      [out "L" "kg·m²/s" (a*b),out "K" "J" (a*sq b) 2],
    law "center_of_mass" "Two point masses on a line"
      (pair ++ [val "x1M" "x₁" "m",val "x2M" "x₂" "m"]) [out "x_cm" "m" (dot a b c d) (a+b)],
    law "inelastic_collision" "Two bodies stick together, zero external impulse, one axis"
      (pair ++ [val "v1Mps" "v₁" "m/s",val "v2Mps" "v₂" "m/s"])
      [out "v" "m/s" (dot a b c d) (a+b),out "K_lost" "J" (a*b*sq (c-d)) (2*(a+b))],
    law "orbital_speed" "Newtonian circular test orbit, given gravitational parameter GM"
      [pos "gmKm3PerS2" "μ" "km³/s²",pos "radiusKm" "r" "km"] [radical "v" "km/s" 1 a b]
  ]

end Classical

namespace Relativity

def interval [Mul A] [Sub A] (ct x : A) := sq ct - sq x
def boost [Sub A] [Mul A] (v ct x : A) := ct - v*x
def composeDen [Add A] [Mul A] (one u v : A) := one + u*v

-- The two numerators take the same positive Lorentz factor. Coordinates
-- are ct and x in the same unit. The sign convention is (+,−).
theorem boost_interval (ct x v γ : R) (h : sq γ * (1 - sq v) = 1) :
    interval (γ*boost v ct x) (γ*boost v x ct) = interval ct x := by
  have identity : interval (γ*boost v ct x) (γ*boost v x ct) =
      sq γ * (1 - sq v) * interval ct x := by
    simp only [interval, boost, sq]; grind
  rw [identity, h]; grind

theorem composed_speed (u v : R) :
    sq (composeDen 1 u v) - sq (u+v) = (1-sq u)*(1-sq v) := by
  simp only [composeDen, sq]; grind

theorem mass_shell (rest v γ : R) (h : sq γ * (1 - sq v) = 1) :
    interval (γ*rest) (γ*(rest*v)) = sq rest := by
  have id : interval (γ*rest) (γ*(rest*v)) = sq γ*(1-sq v)*sq rest := by
    simp only [interval, sq]; grind
  rw [id, h]; grind

def lapseNumerator [Sub A] (radius schwarzschild : A) := radius - schwarzschild

theorem lapse_identity (radius rs : R) :
    lapseNumerator radius rs + rs = radius := by
  simp only [lapseNumerator]; grind

def laws : List Law :=
  let v := beta "beta" "β"
  let rest := pos "restEnergyMeV" "E₀" "MeV"
  let event := [val "ctM" "ct" "m",val "xM" "x" "m"]
  let exterior := [pos "radiusKm" "r" "km",pos "schwarzschildKm" "rₛ" "km"]
  [
    law "lorentz_factor" "Lorentz factor for signed beta = v/c" [v]
      [radical "γ" "" 1 1 (1-sq a)],
    law "time_dilation" "Inertial lab elapsed time from a moving clock's proper time"
      [v,nn "properSeconds" "Δτ" "s"] [radical "Δt" "s" b 1 (1-sq a)],
    law "length_contraction" "Lab length parallel to relative motion, simultaneous in lab"
      [v,pos "properLengthM" "L₀" "m"] [radical "L" "m" b (1-sq a)],
    law "velocity_addition" "Collinear Einstein addition, object in moving frame plus frame in lab"
      [beta "objectBeta" "u",beta "frameBeta" "v"] [out "β_lab" "c" (a+b) (composeDen 1 a b)],
    law "spacetime_interval" "Signed squared interval of a 1+1 displacement, time positive"
      event [out "s²" "m²" (interval a b)],
    law "lorentz_boost" "1+1 Lorentz transform into frame moving at beta, common origin"
      (event ++ [v]) [radical "ct′" "m" (boost c a b) 1 (1-sq c),
                       radical "x′" "m" (boost c b a) 1 (1-sq c)],
    law "relativistic_motion" "Total energy and signed momentum of a massive particle"
      [rest,v] [radical "E" "MeV" a 1 (1-sq b),radical "p" "MeV/c" (a*b) 1 (1-sq b)],
    law "mass_energy" "Rest energy from mass and supplied light speed"
      [nn "massKg" "m" "kg",pos "lightSpeedKmPerS" "c" "km/s"] [out "E₀" "MJ" (a*sq b)],
    law "energy_momentum" "Positive total energy from rest energy and momentum magnitude"
      [nn "restEnergyMeV" "E₀" "MeV",nn "momentumMeVPerC" "pc" "MeV"]
      [radical "E" "MeV" 1 (norm a b)],
    law "relativistic_doppler" "Longitudinal received frequency, receding beta positive"
      [v,pos "emittedHz" "f₀" "Hz"] [radical "f" "Hz" b (1-a) (1+a)],
    law "schwarzschild_radius" "Nonrotating uncharged mass with supplied GM and light speed"
      [pos "gmKm3PerS2" "μ" "km³/s²",pos "lightSpeedKmPerS" "c" "km/s"]
      [out "rₛ" "km" (2*a) (sq b)],
    law "gravitational_time" "Static Schwarzschild exterior clock from elapsed time at infinity"
      (exterior ++ [nn "infinitySeconds" "Δt" "s"])
      [radical "Δτ" "s" c (lapseNumerator a b) a] [.lt b a],
    law "gravitational_redshift" "Static Schwarzschild exterior emitter to observer at infinity"
      (exterior ++ [pos "emittedHz" "f₀" "Hz"])
      [radical "f∞" "Hz" c (lapseNumerator a b) a] [.lt b a]
  ]

end Relativity

namespace Quantum

def mean [Mul A] [Add A] [Sub A] (one p x y : A) := p*x + (one-p)*y

theorem normalized_pair (x y u v : R) (h : norm x y + norm u v = 1) :
    1 - norm x y = norm u v := by grind

theorem variance (p x y : R) :
    mean 1 p (sq x) (sq y) - sq (mean 1 p x y) = p*(1-p)*sq (x-y) := by
  simp only [sq, mean]; grind

theorem interference (x y u v : R) :
    norm (x+u) (y+v) = norm x y + norm u v + 2*dot x y u v := by
  simp only [norm, dot, sq]; grind

def laws : List Law :=
  let amplitudes := [val "alphaReal" "a",val "alphaImag" "b",val "betaReal" "c",val "betaImag" "d"]
  let planck := pos "hEvFs" "h" "eV·fs"
  [
    law "born_probability" "Born probabilities in the computational basis of a normalized qubit"
      amplitudes [out "P(0)" "" (norm a b),out "P(1)" "" (norm c d)] [.eq (norm a b + norm c d) 1],
    law "qubit_weights" "Normalize two complex amplitudes into basis probabilities, nonzero state"
      amplitudes [out "P(0)" "" (norm a b) (norm a b + norm c d),
                  out "P(1)" "" (norm c d) (norm a b + norm c d)],
    law "spin_z" "Pauli Z expectation and variance from spin-up probability in the z basis"
      [prob "upProbability" "p"] [out "⟨Z⟩" "" (2*a-1),out "Var(Z)" "" (4*a*(1-a))],
    law "two_level_energy" "Energy expectation and variance for two eigenvalues"
      [prob "probability1" "p",val "energy1Ev" "E₁" "eV",val "energy2Ev" "E₂" "eV"]
      [out "⟨E⟩" "eV" (mean 1 a b c),out "Var(E)" "eV²" (a*(1-a)*sq (b-c))],
    law "interference" "Coherent intensity of two complex amplitudes, arbitrary units"
      amplitudes [out "I" "a.u." (norm (a+c) (b+d))],
    law "photon_energy" "Photon energy with supplied Planck constant"
      [planck,pos "frequencyTHz" "ν" "THz"] [out "E" "eV" (a*b) 1000],
    law "de_broglie" "Matter wavelength from momentum magnitude and supplied Planck constant"
      [planck,pos "momentumEvFsPerNm" "p" "eV·fs/nm"] [out "λ" "nm" a b],
    law "box_energy" "1D infinite square well energy from its ground energy and level n ≥ 1"
      [pos "groundEv" "E₁" "eV",index "level" "n"] [out "Eₙ" "eV" (a*sq b)],
    law "oscillator_energy" "Harmonic oscillator level n ≥ 0 with level spacing ℏω"
      [pos "spacingEv" "ΔE" "eV",count "level" "n"] [out "Eₙ" "eV" (a*(2*b+1)) 2],
    law "uncertainty_bound" "Lower bound on momentum standard deviation from position spread and ℏ"
      [pos "hbarEvFs" "ℏ" "eV·fs",pos "sigmaXNm" "σₓ" "nm"] [out "min σₚ" "eV·fs/nm" a (2*b)]
  ]

end Quantum

namespace Mathematics

def rectangleArea [Mul A] (length width : A) := length * width

theorem rectangle_area_scale (length width scale : R) :
    rectangleArea (length * scale) (width * scale) = rectangleArea length width * sq scale := by
  simp only [rectangleArea, sq]; grind

theorem rectangle_area_swap (length width : R) :
    rectangleArea length width = rectangleArea width length := by
  simp only [rectangleArea]; grind

theorem cramer (x y u v r s : R) :
    x*det r y s v + y*det x r u s = r*det x y u v ∧
    u*det r y s v + v*det x r u s = s*det x y u v := by
  simp only [det]; grind

theorem lagrange (x y u v : R) :
    sq (dot x y u v) + sq (det x y u v) = norm x y * norm u v := by
  simp only [sq, norm, dot, det]; grind

def slope [Mul A] [Add A] (two x y t : A) := two*x*t + y

theorem reflected_coordinate (point center opposite : R) :
    point + opposite = center + center ↔ opposite = center + center - point := by
  constructor <;> intro h <;> grind

theorem quadratic_increment (x y z t h : R) :
    (x*sq (t+h)+y*(t+h)+z) - (x*sq t+y*t+z) =
    slope 2 x y t*h + x*sq h := by
  simp only [slope, sq]; grind

def laws : List Law :=
  let matrix := [val "a" "a",val "b" "b",val "c" "c",val "d" "d"]
  let quad := [val "a" "a",val "b" "b",val "c" "c"]
  let vectors := [val "x1" "x₁",val "y1" "y₁",val "x2" "x₂",val "y2" "y₂"]
  let events := [prob "pA" "P(A)",prob "pB" "P(B)",prob "pBoth" "P(AB)"]
  let joint := [Check.le c a,Check.le c b,Check.le (a+b-c) 1]
  [
    law "determinant" "Determinant of a 2 by 2 matrix in row order" matrix [out "det" "" (det a b c d)],
    law "linear_system" "Unique solution of ax+by=r and cx+dy=s"
      (matrix ++ [val "r" "r",val "s" "s"])
      [out "x" "" (det e b f d) (det a b c d),out "y" "" (det a e c f) (det a b c d)],
    law "quadratic_vertex" "Discriminant and vertex of ax²+bx+c"
      quad [out "D" "" (sq b-4*a*c),out "xᵥ" "" (0-b) (2*a),out "yᵥ" "" (4*a*c-sq b) (4*a)] [.ne a 0],
    law "quadratic_derivative" "Value and derivative of ax²+bx+c at x"
      (quad ++ [val "x" "x"]) [out "f(x)" "" (a*sq d+b*d+c),out "f′(x)" "" (slope 2 a b d)],
    law "quadratic_integral" "Signed definite integral of ax²+bx+c from u to v"
      (quad ++ [val "lower" "u",val "upper" "v"])
      [out "∫f dx" "" ((e-d)*(2*a*(sq d+d*e+sq e)+3*b*(d+e)+6*c)) 6],
    law "vector_products" "Planar dot product and signed determinant of ordered vectors"
      vectors [out "u·v" "" (dot a b c d),out "det" "" (det a b c d)]
      (lengths := vectors.map Input.name) (powers := [2,2]),
    law "vector_magnitude" "Exact magnitude from two Cartesian components. No origin or direction required"
      [val "x" "x", val "y" "y"] [radical "r" "" 1 (norm a b)]
      (lengths := ["x","y"]) (powers := [1]),
    law "point_reflection"
      "Find the opposite endpoint given a planar segment midpoint and one endpoint, equivalently the reflection of a point through a center. Return both coordinates for a requested point"
      [val "centerX" "mₓ", val "centerY" "mᵧ", val "pointX" "pₓ", val "pointY" "pᵧ"]
      [out "x" "" (a+a-c), out "y" "" (b+b-d)]
      (lengths := ["centerX", "centerY", "pointX", "pointY"]) (powers := [1,1]),
    law "point_distance" "Euclidean distance between two points in the plane"
      vectors [radical "d" "" 1 (norm (c-a) (d-b))]
      (lengths := vectors.map Input.name) (powers := [1]),
    law "line_slope" "Slope and intercept of a nonvertical line through two points"
      vectors [out "m" "" (d-b) (c-a),out "k" "" (b*c-a*d) (c-a)],
    law "rectangle_area" "Area of a rectangle from two perpendicular side lengths in metres"
      [pos "lengthM" "L" "m",pos "widthM" "W" "m"] [out "A" "m²" (rectangleArea a b)],
    law "triangle_area" "Heron area from three sides of a nondegenerate triangle"
      [pos "sideA" "a",pos "sideB" "b",pos "sideC" "c"]
      [radical "A" "" 1 ((a+b+c)*(b+c-a)*(a+c-b)*(a+b-c)) 16]
      (triangleChecks a b c) (lengths := ["sideA","sideB","sideC"]) (powers := [2]),
    law "complex_product" "Complex multiplication of a+bi by c+di"
      matrix [out "Re" "" (a*c-b*d),out "Im" "" (a*d+b*c)],
    law "arithmetic_series" "Nth term and partial sum of an arithmetic progression"
      [val "first" "a₁",val "difference" "d",index "terms" "n"]
      [out "aₙ" "" (a+(c-1)*b),out "Sₙ" "" (c*(2*a+(c-1)*b)) 2],
    law "weighted_mean" "Mean of two values with nonnegative weights"
      [val "x" "x",val "y" "y",nn "weightX" "u",nn "weightY" "v"]
      [out "μ" "" (dot a b c d) (c+d)],
    law "event_union" "Probability of the union including overlap"
      events [out "P(A∪B)" "" (a+b-c)] joint,
    law "conditional_probability" "Conditional probability of A given B"
      [prob "pBoth" "P(AB)",prob "pB" "P(B)"] [out "P(A|B)" "" a b] [.le a b],
    law "bayes" "Posterior P(A given B) from prior and both conditional likelihoods"
      [prob "priorA" "p",prob "bGivenA" "u",prob "bGivenNotA" "v"]
      [out "P(A|B)" "" (a*b) (Quantum.mean 1 a b c)]
  ]

end Mathematics

namespace Chemistry

def gibbs [Mul A] [Sub A] (enthalpy temperature entropy : A) :=
  enthalpy - temperature*entropy

theorem gibbs_reference (h t s offset : R) :
    gibbs (h+offset) t s = gibbs h t s + offset := by
  simp only [gibbs]; grind

theorem mixed_solute (x y u v z : R) (h : z*(u+v) = dot x y u v) :
    (z-x)*u = (y-z)*v := by
  simp only [dot] at h; grind

def laws : List Law :=
  let mass := nn "massG" "m" "g"
  let moles := nn "moles" "n" "mol"
  let molar := pos "molarMassGPerMol" "M" "g/mol"
  let temp := pos "temperatureK" "T" "K"
  [
    law "molar_mass" "Molar mass of a pure substance" [pos "massG" "m" "g",pos "moles" "n" "mol"]
      [out "M" "g/mol" a b],
    law "sample_mass" "Mass from amount and molar mass" [moles,molar] [out "m" "g" (a*b)],
    law "density" "Mass density" [mass,pos "volumeML" "V" "mL"] [out "ρ" "g/mL" a b],
    law "mass_percent" "Mass percent of a component in the total sample"
      [nn "componentG" "m" "g",pos "totalG" "M" "g"] [out "w" "%" (100*a) b] [.le a b],
    law "mole_fraction" "First component mole fraction in a binary mixture"
      [nn "moles1" "n₁" "mol",nn "moles2" "n₂" "mol"] [out "x₁" "" a (a+b)],
    law "stoichiometry" "Product amount from consumed reactant and balanced integer coefficients"
      [nn "consumedMol" "n" "mol",index "reactantCoeff" "a",index "productCoeff" "b"]
      [out "nₚ" "mol" (a*c) b],
    law "percent_yield" "Observed mass as percent of theoretical mass"
      [nn "actualG" "m" "g",pos "theoreticalG" "mₜ" "g"] [out "Y" "%" (100*a) b],
    law "mix_concentration" "Same solute, additive volumes, no reaction"
      [nn "c1MolPerL" "c₁" "mol/L",nn "c2MolPerL" "c₂" "mol/L",
       pos "v1L" "V₁" "L",pos "v2L" "V₂" "L"] [out "c" "mol/L" (dot a b c d) (c+d)],
    law "ideal_gas_pressure" "Ideal gas pressure with supplied gas constant"
      [moles,pos "gasConstantJPerMolK" "R" "J/(mol·K)",temp,pos "volumeL" "V" "L"]
      [out "P" "kPa" (a*b*c) d],
    law "combined_gas" "Final pressure of a fixed amount of ideal gas"
      [pos "pressure1KPa" "P₁" "kPa",pos "v1L" "V₁" "L",pos "t1K" "T₁" "K",
       pos "v2L" "V₂" "L",pos "t2K" "T₂" "K"] [out "P₂" "kPa" (a*b*e) (c*d)],
    law "calorimetry" "Sensible heat, constant specific heat and no phase change"
      [pos "massG" "m" "g",pos "specificHeatJPerGK" "c" "J/(g·K)",val "deltaK" "ΔT" "K"]
      [out "Q" "J" (a*b*c)],
    law "gibbs_energy" "Molar Gibbs energy change at constant temperature"
      [val "enthalpyJPerMol" "ΔH" "J/mol",temp,val "entropyJPerMolK" "ΔS" "J/(mol·K)"]
      [out "ΔG" "J/mol" (gibbs a b c)],
    law "equilibrium_ratio" "Dimensionless equilibrium constant for A+B ⇌ C from equilibrium activities"
      [pos "activityA" "a",pos "activityB" "b",pos "activityC" "c"] [out "K" "" c (a*b)]
  ]

end Chemistry

namespace Biology

def mixed [Mul A] [Add A] [Sub A] (one p q : A) := p*(one-q)+(one-p)*q

theorem mendelian_total (p q : R) :
    p*q + mixed 1 p q + (1-p)*(1-q) = 1 := by
  simp only [mixed]; grind

theorem heterozygosity (p : R) :
    mixed 1 p p = 1 - norm p (1-p) := by
  simp only [mixed, norm, sq]; grind

theorem population_balance (start births deaths arrivals exits : R) :
    balance start (births+arrivals) (deaths+exits) + deaths + exits =
      start + births + arrivals := by
  simp only [balance]; grind

def laws : List Law :=
  let population := count "population" "N"
  let energy := nn "availableKJ" "E₁" "kJ"
  let region := pos "areaKm2" "A" "km²"
  [
    law "population_density" "Population per unit habitat area" [population,region]
      [out "D" "individuals/km²" a b],
    law "population_balance" "End census after births, deaths and migration over one interval"
      [population,count "births" "B",count "deaths" "D",count "immigrants" "I",count "emigrants" "E"]
      [out "N′" "" (balance a (b+d) (c+e))] [.le (c+e) (a+b+d)],
    law "mark_recapture" "Lincoln–Petersen abundance estimate for a closed, well-mixed population"
      [index "marked" "M",index "secondSample" "C",index "recaptured" "R"]
      [out "N̂" "" (a*b) c] [.le c a,.le c b],
    law "survival_fraction" "Survivor fraction of an initial closed cohort"
      [count "survivors" "S",index "initial" "N"] [out "s" "" a b] [.le a b],
    law "trophic_efficiency" "Energy transferred to the next trophic level, closed budget"
      [energy,nn "transferredKJ" "E₂" "kJ"] [out "η" "%" (100*b) a] [.le b a],
    law "net_productivity" "Net primary productivity from gross production and producer respiration"
      [nn "gross" "GPP" "g C/m²/yr",nn "respiration" "R" "g C/m²/yr"]
      [out "NPP" "g C/m²/yr" (a-b)],
    law "leaf_area_index" "One-sided leaf area per ground area for flat leaves"
      [nn "leafAreaM2" "L" "m²",pos "groundAreaM2" "A" "m²"] [out "LAI" "" a b],
    law "allele_frequency" "Allele A frequency in a diploid census with two alleles"
      [count "homozygousA" "AA",count "heterozygous" "Aa",count "homozygousOther" "aa"]
      [out "p" "" (2*a+b) (2*(a+b+c))],
    law "hardy_weinberg" "Two-allele genotype probabilities at Hardy–Weinberg equilibrium"
      [prob "frequencyA" "p"]
      [out "P(AA)" "" (sq a),out "P(Aa)" "" (mixed 1 a a),out "P(aa)" "" (sq (1-a))],
    law "mendelian_cross" "Independent parental transmission probabilities for allele A"
      [prob "parent1A" "p",prob "parent2A" "q"]
      [out "P(AA)" "" (a*b),out "P(Aa)" "" (mixed 1 a b),out "P(aa)" "" ((1-a)*(1-b))],
    law "simpson_diversity" "Gini–Simpson diversity for three groups, sampling with replacement"
      [count "group1" "a",count "group2" "b",count "group3" "c"]
      [out "1−D" "" (2*(a*b+b*c+a*c)) (sq (a+b+c))],
    law "microscope_scale" "Linear magnification with lengths in the same units"
      [pos "imageMm" "L" "mm",pos "objectMm" "l" "mm"] [out "M" "×" a b]
  ]

end Biology

def database : Database := [
  ("classical", Classical.laws), ("relativity", Relativity.laws),
  ("quantum", Quantum.laws), ("mathematics", Mathematics.laws),
  ("chemistry", Chemistry.laws), ("biology", Biology.laws)]

def find? (name : String) := database.findSome? fun (_, laws) => laws.find? (·.name == name)

end Library
