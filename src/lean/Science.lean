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

-- A product scales linearly in either operand while the other is fixed.
theorem product_scale (a b k : R) :
    product ringOps (k * a) b = k * product ringOps a b ∧
    product ringOps a (k * b) = k * product ringOps a b := by
  simp only [product, ringOps]
  grind

-- At fixed mass, scaling speed scales kinetic energy quadratically.
theorem energy_speed_scale (m v k half : R) :
    energy ringOps m (k * v) half = k * k * energy ringOps m v half := by
  simp only [energy, ringOps]
  grind

-- All series loads use the same current. Scaling a resistance by a
-- factor between two positions scales its drop by that same factor.
theorem series_drop_scale (i r₁ r₂ k : R) (h : r₂ = k * r₁) :
    product ringOps i r₂ = k * product ringOps i r₁ := by
  simp only [product, ringOps]
  grind

-- Two conducting branches have the same potential difference, even
-- when the common leads include a further series load.
theorem parallel_current_ratio (u r₁ r₂ inv₁ inv₂ : R)
    (h₁ : r₁ * inv₁ = 1) (h₂ : r₂ * inv₂ = 1) :
    product ringOps u inv₁ * r₁ = u ∧ product ringOps u inv₂ * r₂ = u ∧
    product ringOps u inv₁ = product ringOps u inv₂ * product ringOps r₂ inv₁ := by
  simp only [product, ringOps]
  grind

-- Each conducting path contributes once, irrespective of its number
-- of series loads. The shared voltage can be the source voltage itself
-- or the voltage after a drop on common leads.
theorem parallel_conductance (u : R) (gs : List R) :
    (gs.map (product ringOps u)).foldr (· + ·) 0 =
      product ringOps u (gs.foldr (· + ·) 0) := by
  induction gs with
  | nil =>
    simp only [List.map_nil, List.foldr_nil, product, ringOps]
    grind
  | cons g gs ih =>
    rw [List.map_cons, List.foldr_cons, ih, List.foldr_cons]
    simp only [product, ringOps]
    grind

theorem parallel_current_sum (i rp : R) (conductances : List R)
    (h : rp * conductances.foldr (· + ·) 0 = 1) :
    (conductances.map (product ringOps (product ringOps i rp))).foldr (· + ·) 0 = i := by
  rw [parallel_conductance]
  simp only [product, ringOps]
  grind

-- At a fixed supply, replacing the total resistance rescales the current
-- by the old total times the inverse of the new one.
theorem series_current_scale (s r₁ inv₁ inv₂ : R) (h : r₁ * inv₁ = 1) :
    product ringOps s inv₂ = product ringOps s inv₁ * product ringOps r₁ inv₂ := by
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

namespace Uniform

-- Bound enumeration and the native worker reply for an interactive worksheet.
-- Even the longest list of signed endpoints fits the 64 KiB response limit.
def limit : Nat := 4096
def magnitude : Nat := 1000000
def maxDivisors : Nat := 8

def domain (lo hi : Int) (ds : List Int) : Bool :=
  decide (- (magnitude : Int) ≤ lo ∧ lo ≤ hi ∧ hi ≤ magnitude ∧ hi - lo < limit ∧
    1 ≤ ds.length ∧ ds.length ≤ maxDivisors) && ds.all (fun d => decide (0 < d ∧ d ≤ magnitude))

def size (lo hi : Int) := (hi - lo + 1).toNat

def space (lo hi : Int) : List Int :=
  (List.range (size lo hi)).map (fun i : Nat => lo + (i : Int))

def divides {A B : Type} (mod : A → A → A) (eq : A → A → B) (zero x d : A) :=
  eq (mod x d) zero

def hits (allOf : Bool) (ds : List Int) (x : Int) : Bool :=
  let test := divides (· % ·) (· == ·) 0 x
  if allOf then ds.all test else ds.any test

def favorable (lo hi : Int) (allOf : Bool) (ds : List Int) :=
  (space lo hi).filter (hits allOf ds)

theorem mem_space (lo hi x : Int) : x ∈ space lo hi ↔ lo ≤ x ∧ x ≤ hi := by
  simp only [space, size, List.mem_map, List.mem_range]
  constructor
  · rintro ⟨i, h, hx⟩
    omega
  · intro h
    exact ⟨(x - lo).toNat, by omega, by omega⟩

theorem mem_favorable (lo hi x : Int) (allOf : Bool) (ds : List Int) :
    x ∈ favorable lo hi allOf ds ↔ lo ≤ x ∧ x ≤ hi ∧
      (if allOf then ∀ d ∈ ds, d ∣ x else ∃ d ∈ ds, d ∣ x) := by
  cases allOf <;> simp [favorable, mem_space, hits, divides, Int.dvd_iff_emod_eq_zero, and_assoc]

-- Each eligible integer contributes exactly once, including when it
-- satisfies several divisors in an inclusive union.
theorem counts (lo hi : Int) (allOf : Bool) (ds : List Int) (h : lo ≤ hi) :
    let xs := space lo hi
    let ys := favorable lo hi allOf ds
    xs.Nodup ∧ ys.Nodup ∧ xs.length = size lo hi ∧ 0 < xs.length ∧ ys.length ≤ xs.length := by
  have unique : (space lo hi).Nodup := by
    unfold space List.Nodup
    rw [List.pairwise_map]
    simp only [Int.add_right_inj, Int.ofNat_inj, ne_eq]
    exact List.nodup_range
  have len : (space lo hi).length = size lo hi := by simp [space]
  exact ⟨unique, List.Pairwise.sublist List.filter_sublist unique, len,
    by rw [len]; unfold size; omega, List.length_filter_le _ _⟩

theorem probability_bounds (lo hi : Int) (allOf : Bool) (ds : List Int)
    (h : domain lo hi ds) :
    0 < size lo hi ∧ (favorable lo hi allOf ds).length ≤ size lo hi := by
  simp only [domain, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨_, _, len, pos, bound⟩ := counts lo hi allOf ds h.1.2.1
  exact len ▸ And.intro pos bound

def python (bin : String → String → String → String) : String :=
  let predicate := divides (bin "%") (bin "==") "0" "x" "d"
  "UNIFORM_LIMIT = " ++ toString limit ++ "\n" ++
  "UNIFORM_MAGNITUDE = " ++ toString magnitude ++ "\n" ++
  "MAX_DIVISORS = " ++ toString maxDivisors ++ "\n\n\n" ++
  "def divisibility(lo, hi, all_of, ds):\n" ++
  "    if not (-UNIFORM_MAGNITUDE <= lo <= hi <= UNIFORM_MAGNITUDE and hi - lo < UNIFORM_LIMIT\n" ++
  "            and 1 <= len(ds) <= MAX_DIVISORS and all(0 < d <= UNIFORM_MAGNITUDE for d in ds)):\n" ++
  "        return None\n" ++
  "    matches = all if all_of else any\n" ++
  "    return [[x for x in range(lo, hi + 1) if matches(" ++ predicate ++ " for d in ds)], hi - lo + 1]\n\n\n"

end Uniform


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
  Uniform.python bin ++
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
