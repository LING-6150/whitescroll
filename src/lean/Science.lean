import Lean.Data.Json

/- The runtime supplies exact reciprocals after checking the domains.
   Both the proofs and the Python emitter use these same expressions. -/
namespace Science

structure Ops (A : Type) where
  add : A → A → A
  sub : A → A → A
  mul : A → A → A

variable {R : Type} [Lean.Grind.CommRing R]
def ringOps : Ops R := ⟨(· + ·), (· - ·), (· * ·)⟩

-- Keep the bounded calculator small enough for interactive worksheets.
-- A kernel is applied only after its operands pass the domain checks.
def exponentLimit : Nat := 12

def kernels {A} (o : Ops A) (divide power : A → A → A) (hundred : A) :
    List (String × (A → A → A)) :=
  [("add", o.add), ("subtract", o.sub), ("multiply", o.mul),
   ("divide", divide), ("power", power),
   ("percent", fun a b => divide (o.mul a b) hundred)]

-- A generated worksheet may add the general term only when the named
-- evaluations agree with the same base and the same per-step factor.
def geometric (initial factor : R) (n : Nat) := initial * factor ^ n

theorem geometric_recurrence (initial factor : R) (n : Nat) :
    geometric initial factor (n+1) = geometric initial factor n * factor := by
  simp only [geometric, Lean.Grind.Semiring.pow_succ]
  grind

theorem geometric_unique (u : Nat → R) (factor : R)
    (step : ∀ i, u (i+1) = u i * factor) (n : Nat) :
    u n = geometric (u 0) factor n := by
  induction n with
  | zero => simp [geometric, Lean.Grind.Semiring.pow_zero, Lean.Grind.Semiring.mul_one]
  | succ n ih => rw [step, ih, geometric_recurrence]

namespace Chemistry
def ratio {A} (o : Ops A) (quantity inverse : A) := o.mul quantity inverse
def dilute {A} (o : Ops A) (concentration initial inverseFinal : A) :=
  ratio o (o.mul concentration initial) inverseFinal

-- Applies to both n=m/M and C=n/V when the divisor is invertible.
theorem recovers_quantity (q d inv : R) (h : d * inv = 1) :
    ratio ringOps q inv * d = q := by
  simp only [ratio, ringOps]
  grind

theorem solute_conserved (c v w inv : R) (h : w * inv = 1) :
    dilute ringOps c v inv * w = c * v := by
  simp only [dilute, ratio, ringOps]
  grind
end Chemistry

namespace Physics
def product {A} (o : Ops A) (a b : A) := o.mul a b
def energy {A} (o : Ops A) (m v half : A) := o.mul (o.mul half m) (o.mul v v)
def motion {A} (o : Ops A) (u a t half : A) :=
  let v := o.add u (o.mul a t)
  (v, o.mul (o.mul (o.add u v) t) half)

-- An ideal parallel network uses one source voltage in every branch.
-- Inverses are exact reciprocals of validated positive resistances.
theorem parallel_ohm (u r inv : R) (h : r * inv = 1) :
    product ringOps (product ringOps u inv) r = u := by
  simp only [product, ringOps]
  grind

-- The sum of ordered branch currents equals source voltage times total
-- conductance, including repeated equal branches with their multiplicities.
theorem parallel_current (u : R) (inverses : List R) :
    ((inverses.map (product ringOps u)).foldr ringOps.add 0) =
      product ringOps u (inverses.foldr ringOps.add 0) := by
  induction inverses with
  | nil =>
    simp only [List.map_nil, List.foldr_nil, product, ringOps]
    grind
  | cons i rest ih =>
    rw [List.map_cons, List.foldr_cons, ih, List.foldr_cons]
    simp only [product, ringOps]
    grind

-- All series loads use the same current. Scaling a resistance by a
-- factor between two positions scales its drop by that same factor.
theorem series_drop_scale (i r₁ r₂ k : R) (h : r₂ = k * r₁) :
    product ringOps i r₂ = k * product ringOps i r₁ := by
  simp only [product, ringOps]
  grind

theorem voltage_sum (s r₁ r₂ inv : R) (h : (r₁ + r₂) * inv = 1) :
    let i := product ringOps s inv
    product ringOps i r₁ + product ringOps i r₂ = s := by
  simp only [product, ringOps]
  grind

theorem work_energy (m u a t half : R) :
    let (v, x) := motion ringOps u a t half
    energy ringOps m v half - energy ringOps m u half = product ringOps m a * x := by
  simp only [motion, energy, product, ringOps]
  grind

theorem velocity_distance (u a t half : R) (h : 2*half = 1) :
    let (v, x) := motion ringOps u a t half
    v^2 - u^2 = 2*a*x := by
  simp only [motion, ringOps]
  grind

-- A displacement-only answer can show the equation in the supplied inputs
-- without introducing final velocity as an additional displayed result.
theorem displacement_from_inputs (u a t half : R) (h : 2*half = 1) :
    (motion ringOps u a t half).2 = u*t + a*t^2*half := by
  simp only [motion, ringOps]
  grind
end Physics

namespace Algebra
def solve {A} (o : Ops A) (inv b c : A) := o.mul (o.sub c b) inv

theorem linear_solution (a b c inv : R) (h : a * inv = 1) :
    a * solve ringOps inv b c + b = c := by
  simp only [solve, ringOps]
  grind

theorem unique_solution (a b c inv x : R) (h : a * inv = 1) (s : a*x + b = c) :
    x = solve ringOps inv b c := by
  simp only [solve, ringOps]
  grind
end Algebra

-- Compare exact readings before formatting. Use the same two strict
-- comparisons in the native rational worker and the portable emitter.
def direction {A B D} (lt : A → A → B) (choose : B → D → D → D)
    (lower same higher : D) (old new : A) : D :=
  choose (lt old new) higher (choose (lt new old) lower same)

theorem direction_spec {A} (lt : A → A → Bool) (a b : A)
    (asym : lt a b = true → lt b a = false)
    (equal : a = b ↔ lt a b = false ∧ lt b a = false) :
    let d := direction lt (fun c x y => if c then x else y) (-1 : Int) 0 1 a b
    (d = 1 ↔ lt a b = true) ∧ (d = -1 ↔ lt b a = true) ∧ (d = 0 ↔ a = b) := by
  cases h : lt a b <;> cases k : lt b a <;> simp [direction, equal, h, k] at asym ⊢

def bin (op x y : String) := "(" ++ x ++ " " ++ op ++ " " ++ y ++ ")"
def python : String :=
  let o := Ops.mk (bin "+") (bin "-") (bin "*")
  let (v, x) := Physics.motion o "u" "a" "t" "half"
  let choose := fun c x y => "(" ++ x ++ " if " ++ c ++ " else " ++ y ++ ")"
  let functions := kernels o (bin "/") (fun a b => bin "**" a ("int(" ++ b ++ ")")) "100"
  "# Generated by src/lean/Science.lean. Run python -B -m src.lean write after editing.\n\n" ++
  "from fractions import Fraction\n\nEXPONENT_LIMIT = " ++ toString exponentLimit ++ "\n\n" ++
  "SCIENCE_OUTPUTS = {\n" ++
  "    'amount': (('n', 'mol', 'm / M'),),\n" ++
  "    'molarity': (('c', 'mol/L', 'n / V'),),\n" ++
  "    'dilution': (('c₂', 'mol/L', 'c₁ V₁ / V₂'),),\n" ++
  "    'net_force': (('F', 'N', 'm a'),),\n" ++
  "    'kinetic_energy': (('K', 'J', 'm v² / 2'),),\n" ++
  "    'linear_equation': (('x', '', '(c − b) / a'),),\n" ++
  "    'motion_1d': (('v', 'm/s', 'u + a t'), ('Δx', 'm', 'u t + a t² / 2')),\n}\n\n\n" ++
  String.join (functions.map fun (name, f) =>
    "def " ++ name ++ "(a, b):\n    return " ++ f "Fraction(a)" "b" ++ "\n\n\n") ++
  "ARITHMETIC = (" ++ String.intercalate ", " (functions.map Prod.fst) ++ ")\n\n\n" ++
  "def ratio(q, inverse):\n    return " ++ Chemistry.ratio o "q" "inverse" ++
  "\n\n\ndef dilute(c, initial, inverse_final):\n    return " ++ Chemistry.dilute o "c" "initial" "inverse_final" ++
  "\n\n\ndef product(a, b):\n    return " ++ Physics.product o "a" "b" ++
  "\n\n\ndef energy(m, v, half):\n    return " ++ Physics.energy o "m" "v" "half" ++
  "\n\n\ndef motion(u, a, t, half):\n    return " ++ v ++ ", " ++ x ++
  "\n\n\ndef solve(inverse, b, c):\n    return " ++ Algebra.solve o "inverse" "b" "c" ++
  "\n\n\ndef direction(old, new):\n    return " ++
    direction (bin "<") choose "-1" "0" "1" "old" "new" ++ "\n"

end Science
