import Lean.Data.Json

/- Coordinate-free planar identities in a local frame. The operations emit
   the same formulas for the drawing engines. Division is handled by the
   caller after checking nonzero lengths and determinants. -/
namespace Geometry

structure Ops (A : Type) where
  add : A → A → A
  sub : A → A → A
  mul : A → A → A

def radicand {A} (o : Ops A) (r h : A) := o.sub (o.mul r r) (o.mul h h)

def affine {A} (o : Ops A) (x v t : A) := o.add x (o.mul v t)

-- A perpendicular partition between parallel bases. The sides are
-- independently specified by the overhang of the longer base on the left
-- and the remaining width on the right. Height is supplied in half units.
def sections {A} (o : Ops A) (narrow wide left halfHeight : A) :=
  let right := o.sub (o.sub wide narrow) left
  (o.mul left halfHeight, o.mul narrow (o.add halfHeight halfHeight), o.mul right halfHeight)

-- Quantities in each family share one exact reference unit.
def units : List (String × String × Nat) :=
  [("mL","volume",1), ("cL","volume",10), ("dL","volume",100), ("L","volume",1000),
   ("mm","length",1), ("cm","length",10), ("dm","length",100), ("m","length",1000),
   ("mg","mass",1), ("g","mass",1000), ("kg","mass",1000000)]

-- A point unit has an origin as well as a tick size. Register its interval
-- unit separately so it can never be used as a multiplicative conversion.
def coordinateUnits : List (String × String × String) :=
  [("°C", "Celsius", "K"), ("℃", "Celsius", "K")]

-- A denominator in a heat capacity measures a difference on its scale.
def thermalScales (tick : String) : List (String × String × Nat) :=
  [("J/(kg·" ++ tick ++ ")", "specific heat", 1),
   ("J/(g·" ++ tick ++ ")", "specific heat", 1000),
   ("kJ/(kg·" ++ tick ++ ")", "specific heat", 1000),
   ("J/" ++ tick, "heat capacity", 1)]

theorem coordinate_difference {R : Type} [Lean.Grind.CommRing R]
    (origin tick first last : R) :
    (origin + last * tick) - (origin + first * tick) = (last - first) * tick := by
  grind

theorem force_per_mass {R : Type} [Lean.Grind.CommRing R]
    (mass acceleration force : R) (law : force = mass * acceleration) :
    acceleration * mass = force := by grind

-- The chart tool keeps its fixed vocabulary above. Worksheet prefixes use
-- integer nanounits, including both Unicode spellings of the micro sign.
private def small : List (String × Nat) :=
  [("n",1), ("µ",10^3), ("μ",10^3), ("m",10^6), ("",10^9)]

private def engineering := small ++ [("k",10^12), ("M",10^15), ("G",10^18)]
private def metric := small ++ [("c",10^7), ("d",10^8), ("da",10^10), ("h",10^11), ("k",10^12)]

private def family (name suffix : String) (ticks : List (String × Nat)) :=
  ticks.map fun (sym, scale) => (sym ++ suffix, name, scale)

-- Length, area and volume share the same prefix. The reciprocal area
-- denominator is a square kilometre, the largest supported surface.
private def spatial (suffix : String) (power : Nat) :=
  metric.map fun (sym, scale) => (sym ++ "m" ++ suffix, scale ^ power)

def areaFactors := spatial "²" 2 ++ [("a",10^20), ("ha",10^22)]
def areaReference : Nat := (10^12)^2

def areaScales := areaFactors.map fun (symbol, scale) => (symbol, "area", scale)
def perAreaScales := areaFactors.map fun (symbol, scale) =>
  ("1/" ++ symbol, "count per area", areaReference / scale)

theorem reciprocal_area_scale {symbol : String} {scale : Nat}
    (h : (symbol, scale) ∈ areaFactors) :
    0 < scale ∧ (areaReference / scale) * scale = areaReference := by
  have valid : areaFactors.all (fun row => decide (0 < row.2 ∧
      (areaReference / row.2) * row.2 = areaReference)) = true := by decide
  exact of_decide_eq_true (List.all_eq_true.mp valid (symbol, scale) h)

theorem count_per_area {R : Type} [Lean.Grind.CommRing R]
    (count surface density scale inverse : R)
    (h : density * surface = count) (units : inverse * scale = 1) :
    (density * inverse) * (surface * scale) = count := by
  calc
    _ = (density * surface) * (inverse * scale) := by grind
    _ = count := by rw [h, units] <;> grind

-- A litre is a cubic decimetre. One nanolitre contains 10^15 cubic
-- nanometres. Per-second speeds use 3600 ticks per hourly tick.
private def spatialScales :=
  family "length" "m" metric ++ areaScales ++ perAreaScales ++
  family "volume" "" (spatial "³" 3) ++
  family "volume" "L" ((metric ++ [("M",10^15)]).map fun (p,s) => (p,s * 10^15)) ++
  family "speed" "m/s" (metric.map fun (p,s) => (p,s * 3600)) ++
  family "acceleration" "m/s²" metric ++
  [("m/h","speed",10^9), ("km/h","speed",10^12),
   ("m/min","speed",60*10^9), ("km/min","speed",60*10^12),
   ("N/kg","acceleration",10^9), ("N/g","acceleration",10^12), ("kN/kg","acceleration",10^12)]

-- Mass concentration uses the mass prefix in the numerator. Divide by
-- litres, millilitres or their cubic equivalents at the same physical scale.
private def densityScales :=
  [("m³",1), ("L",1000), ("dm³",1000), ("mL",10^6), ("cm³",10^6)].flatMap
    fun (denom, factor) => family "density" ("g/" ++ denom)
      ((small ++ [("k",10^12)]).map fun (p,s) => (p,s * factor))

def worksheetScales : List (String × String × Nat) :=
  spatialScales ++ densityScales ++ family "mass" "g" metric ++
  family "time" "s" small ++ family "amount" "mol" (small ++ [("k",10^12)]) ++
  family "molar mass" "g/mol" metric ++
  [("A","current"), ("V","voltage"), ("Ω","resistance"), ("W","power"),
   ("J","energy"), ("N","force"), ("Pa","pressure"), ("Hz","frequency"),
   ("N/m","force per length"), ("J/mol","molar energy")].flatMap
    (fun (symbol, name) => family name symbol engineering) ++
  [("ratio","dimensionless",100), ("%","dimensionless",1),
   ("B","information",1), ("kB","information",1000), ("MB","information",1000000),
   ("GB","information",1000000000), ("KiB","information",1024), ("MiB","information",1048576),
   ("B/s","information rate",1), ("kB/s","information rate",1000), ("MB/s","information rate",1000000),
   ("t","mass",10^15), ("min","time",60*10^9), ("h","time",3600*10^9),
   ("hPa","pressure",10^11), ("mbar","pressure",10^11), ("bar","pressure",10^14),
   ("Wh","energy",3600*10^9), ("kWh","energy",3600*10^12), ("MWh","energy",3600*10^15),
   ("THz","frequency",10^21), ("1/s","frequency",10^9),
   ("eV","electron volts",1), ("keV","electron volts",1000), ("MeV","electron volts",1000000),
   ("GeV","electron volts",10^9), ("K","temperature interval",1),
   ("kg·m/s","momentum",1000), ("g·m/s","momentum",1), ("N·s","momentum",1000),
   ("mol/m³","amount concentration",1000000), ("mol/mL","amount concentration",10^12)] ++
  family "amount concentration" "mol/L" small ++
  ("K" :: coordinateUnits.map Prod.fst).flatMap thermalScales

-- Alternate spellings are generated only for the registered symbols.
-- Each alias must have a unique owner and may never shadow another unit.
def asciiUnit (name : String) : String :=
  String.mk (name.toList.flatMap fun
    | '²' => ['^', '2']
    | '³' => ['^', '3']
    | c => [c])

def unitAliases (table : List (String × String × Nat)) : List (String × String) :=
  table.filterMap fun row =>
    let key := asciiUnit row.1
    if key == row.1 then none else some (key, row.1)

theorem alias_owner (table : List (String × String × Nat)) (key unit : String)
    (h : (key, unit) ∈ unitAliases table) :
    key = asciiUnit unit ∧ key ≠ unit ∧ ∃ family scale, (unit, family, scale) ∈ table := by
  obtain ⟨⟨name, family, scale⟩, member, eq⟩ := List.mem_filterMap.mp h
  simp only at eq
  split at eq
  · contradiction
  · simp only [Option.some.injEq, Prod.mk.injEq] at eq
    obtain ⟨rfl, rfl⟩ := eq
    exact ⟨rfl, by grind, family, scale, member⟩

-- Check every pair of spellings in the complete generated catalogue at build time.
theorem unit_spelling_unique :
    (coordinateUnits.map Prod.fst ++ worksheetScales.map Prod.fst ++ (unitAliases worksheetScales).map Prod.fst).Nodup := by
  native_decide

-- Each family has a coherent reference and integer exponents of kg, m, s,
-- A, K, mol, eV and bytes. No conversion constant between eV and J is assumed.
-- A stored factor divided by the reference factor gives the coherent scale.
private def physicalBases : List (String × List Int) :=
  [("ratio", [0,0,0,0,0,0,0]), ("N/m", [1,0,-2,0,0,0,0]),
   ("kg", [1,0,0,0,0,0,0]), ("m", [0,1,0,0,0,0,0]), ("s", [0,0,1,0,0,0,0]),
   ("A", [0,0,0,1,0,0,0]), ("K", [0,0,0,0,1,0,0]), ("mol", [0,0,0,0,0,1,0]),
   ("eV", [0,0,0,0,0,0,1]), ("m²", [0,2,0,0,0,0,0]), ("m³", [0,3,0,0,0,0,0]),
   ("1/m²", [0,-2,0,0,0,0,0]),
   ("m/s", [0,1,-1,0,0,0,0]), ("m/s²", [0,1,-2,0,0,0,0]), ("Hz", [0,0,-1,0,0,0,0]),
   ("N", [1,1,-2,0,0,0,0]), ("Pa", [1,-1,-2,0,0,0,0]), ("J", [1,2,-2,0,0,0,0]),
   ("W", [1,2,-3,0,0,0,0]), ("V", [1,2,-3,-1,0,0,0]), ("Ω", [1,2,-3,-2,0,0,0]),
   ("J/mol", [1,2,-2,0,0,-1,0]), ("J/(kg·K)", [0,2,-2,0,-1,0,0]),
   ("J/K", [1,2,-2,0,-1,0,0]), ("kg·m/s", [1,1,-1,0,0,0,0]), ("kg/m³", [1,-3,0,0,0,0,0]),
   ("mol/m³", [0,-3,0,0,0,1,0]), ("kg/mol", [1,0,0,0,0,-1,0])]

def worksheetBases : List (String × List Int) :=
  physicalBases.map (fun (unit, powers) => (unit, powers ++ [0])) ++
  [("B", [0,0,0,0,0,0,0,1]), ("B/s", [0,0,-1,0,0,0,0,1])]

theorem worksheet_dimension_count (row : String × List Int) (h : row ∈ worksheetBases) :
    row.2.length = 8 := by
  have all : worksheetBases.all (fun r => r.2.length == 8) = true := by decide
  exact eq_of_beq (List.all_eq_true.mp all row h)

-- Compare scales independently of the operand values, even at zero.
theorem scaled_product {R : Type} [Lean.Grind.CommRing R] (a b p q r : R)
    (h : p * q = r) : (a*p)*(b*q) = (a*b)*r := by
  grind

-- After matching the signed multiset of source factors, only the
-- dimensionless coefficient remains. A split into equal parts and the
-- area under a linear ramp have different premises even at the same scale.
def productLaws : List (String × Nat × Nat) :=
  [("product",1,1), ("equal_halves",1,2), ("linear_ramp",1,2)]

-- The other operand supplies the measure of an additive identity.
-- There is no rule for a zero minuend.
def additiveIdentities : List (String × String × String) :=
  [("add","left","right"), ("add","right","left"), ("subtract","right","left")]

theorem additive_identities {R : Type} [Lean.Grind.CommRing R] (x : R) :
    0 + x = x ∧ x + 0 = x ∧ x - 0 = x := by grind

theorem equal_parts (a b total : Int) (same : a = b) (whole : a + b = total) :
    2 * a = total := by omega

theorem ramp_product {R : Type} [Lean.Grind.CommRing R] (slope x y area : R)
    (line : y = slope * x) (triangle : area + area = x * y) :
    2 * area = slope * x * x := by grind

-- Multiplication by a natural count expands to that many complete copies
-- of the ordered addends. The identity also holds with signed addends.
private def termSum (xs : List Int) := xs.foldr (· + ·) 0

private theorem term_sum_append (xs ys : List Int) :
    termSum (xs ++ ys) = termSum xs + termSum ys := by
  unfold termSum
  induction xs with
  | nil => simp
  | cons x xs ih => simp [ih, Int.add_assoc]

theorem repeated_sum (xs : List Int) (n : Nat) :
    termSum (List.replicate n xs).flatten = (n : Int) * termSum xs := by
  induction n with
  | zero => simp [termSum]
  | succ n ih =>
    simp only [List.replicate_succ, List.flatten_cons, term_sum_append, ih]
    grind

-- The engine projects the factors separately, retaining multiplicity.
-- Coefficients must agree even for a zero-valued operand.
theorem product_coefficient {R : Type} [Lean.Grind.CommRing R] (a b p q x : R)
    (coeff : a * q = p * b) : (a * x) * q = (p * x) * b := by grind

-- Flattening a product and permuting its factors preserve the result.
-- Neither law permits deleting a repeated factor or crossing a quotient.
def factorProduct {R : Type} [Lean.Grind.CommRing R] (xs : List R) : R :=
  xs.foldr (· * ·) 1

theorem product_append {R : Type} [Lean.Grind.CommRing R] (xs ys : List R) :
    factorProduct (xs ++ ys) = factorProduct xs * factorProduct ys := by
  unfold factorProduct
  induction xs with
  | nil => simp [Lean.Grind.Semiring.one_mul]
  | cons x xs ih =>
    simp only [List.cons_append, List.foldr_cons, ih]
    grind

theorem product_permutation {R : Type} [Lean.Grind.CommRing R] {xs ys : List R}
    (p : xs.Perm ys) : factorProduct xs = factorProduct ys := by
  unfold factorProduct
  induction p with
  | nil => rfl
  | cons _ _ ih => simp only [List.foldr_cons, ih]
  | swap => simp only [List.foldr_cons]; grind
  | trans _ _ ih jh => exact ih.trans jh

-- A scale factor may be applied to either input of a product. The
-- cleared equality does not assume nonzero measurements or multipliers.
theorem scale_on_factor {R : Type} [Lean.Grind.CommRing R]
    (x scaled p q y : R) (change : scaled * q = x * p) :
    (scaled * y) * q = (x * y) * p ∧ (y * scaled) * q = (y * x) * p := by
  grind

-- Expansion repeats the whole operand. In particular, a difference keeps
-- its two signed arguments inside each copy, regardless of the outer order.
theorem product_replicate {R : Type} [Lean.Grind.CommRing R] (x : R) (n : Nat) :
    factorProduct (List.replicate n x) = x ^ n := by
  unfold factorProduct
  induction n with
  | zero => simp [Lean.Grind.Semiring.pow_zero]
  | succ n ih =>
    simp only [List.replicate_succ, List.foldr_cons, ih, Lean.Grind.Semiring.pow_succ]
    grind

-- The calculator checks the divisor before establishing the quotient.
theorem measured_share {R : Type} [Lean.Grind.CommRing R] (part whole share scale : R)
    (quotient : share * whole = part) :
    (share * scale) * whole = part * scale := by grind

-- Restoring a literal sum or difference in any common linear unit
-- leaves the measured quantity unchanged at that scale.
theorem scaled_pair {R : Type} [Lean.Grind.CommRing R] (x y p : R) :
    (x + y) * p = x*p + y*p ∧ (x - y) * p = x*p - y*p := by grind

theorem scaled_power {R : Type} [Lean.Grind.CommRing R] (x p : R) (n : Nat) :
    (x * p) ^ n = x ^ n * p ^ n := by
  induction n with
  | zero => simp [Lean.Grind.Semiring.pow_zero, Lean.Grind.Semiring.one_mul]
  | succ n ih =>
    simp only [Lean.Grind.Semiring.pow_succ, ih]
    grind

theorem scaled_quotient {R : Type} [Lean.Grind.CommRing R] (a b p q r c : R)
    (value : c * b = a) (scale : r * q = p) : (c*r)*(b*q) = a*p := by
  rw [scaled_product c b r q p scale, value]

def inset {A} (o : Ops A) (w h d : A) :=
  let a := o.sub w (o.add d d)
  let b := o.sub h (o.add d d)
  (a, b, o.mul a b)

-- Project from (x,0) to the line, then move t units along the ray.
def point {A} (o : Ops A) (x h p q t : A) :=
  (o.add (o.add x (o.mul p h)) (o.mul q t), o.sub (o.mul q h) (o.mul p t))

-- Independent check of a center relative to a rendered segment. x and y
-- are measured from the first endpoint, (a,b) is the segment direction.
def project {A} (o : Ops A) (a b x y : A) :=
  (o.add (o.mul a x) (o.mul b y), o.sub (o.mul a y) (o.mul b x))

-- Rational parametrization of the circle. Divide both coordinates
-- by the common denominator after choosing the half-angle parameter.
def unitNormal {A} (o : Ops A) (one t : A) :=
  let square := o.mul t t
  (o.sub one square, o.add t t, o.add one square)

variable {R : Type} [Lean.Grind.CommRing R]
def ops : Ops R := ⟨(· + ·), (· - ·), (· * ·)⟩

-- A uniform draw from an inclusive interval of nonnegative integer labels.
-- Enumerate each label once, independently of how many predicates accept it.
-- Bounds keep the enumerated response and decimal suffix widths finite.
def labelLimit := 9999
def populationLimit := 1000
def predicateLimit := 4
def digitLimit := 4

abbrev NumberTest := String × Nat × Nat

structure TestOps (A B : Type) where
  eq : A → A → B
  lt : A → A → B
  le : A → A → B
  both : B → B → B
  either : B → B → B
  mul : A → A → A
  rem : A → A → A
  pow : A → A → A

-- For a decimal ending a is the digit value, b is its original width.
-- A shorter unpadded label cannot match a longer suffix with leading zeros.
def numberTests {A B} (o : TestOps A B) (one ten x a b : A) : List (String × B) :=
  let base := o.pow ten b
  [("remainder", o.eq (o.rem x a) b),
   ("ending", o.both (o.either (o.eq b one) (o.le base (o.mul ten x)))
      (o.eq (o.rem x base) a)),
   ("range", o.both (o.le a x) (o.le x b))]

def drawModes {A B} (o : TestOps A B) (zero one hits total : A) : List (String × B) :=
  [("any", o.le one hits), ("all", o.eq hits total),
   ("exactlyOne", o.eq hits one), ("none", o.eq hits zero)]

def testNat : TestOps Nat Bool :=
  ⟨(· == ·), (fun a b => decide (a < b)), (fun a b => decide (a ≤ b)), (· && ·), (· || ·), (· * ·), (· % ·), (fun a b => a ^ min b digitLimit)⟩

-- Inputs are natural numbers at both transport boundaries.
def testBounds {A B} (o : TestOps A B) (one ten labelMax widthMax a b : A) :
    List (String × B) :=
  [("remainder", o.both (o.lt b a) (o.le a labelMax)),
   ("ending", o.both (o.both (o.le one b) (o.le b widthMax)) (o.lt a (o.pow ten b))),
   ("range", o.both (o.le a b) (o.le b labelMax))]

def validTest (t : NumberTest) : Bool :=
  ((testBounds testNat 1 10 labelLimit digitLimit t.2.1 t.2.2).lookup t.1).getD false
def accepts (t : NumberTest) (x : Nat) : Bool :=
  ((numberTests testNat 1 10 x t.2.1 t.2.2).lookup t.1).getD false

theorem remainder_spec (x a b : Nat) :
    accepts ("remainder", a, b) x = true ↔ x % a = b := by
  change (x % a == b) = true ↔ _
  exact beq_iff_eq

theorem ending_spec (x digits width : Nat) (h : width ≤ digitLimit) :
    accepts ("ending", digits, width) x = true ↔
    (width = 1 ∨ 10 ^ width ≤ 10 * x) ∧ x % 10 ^ width = digits := by
  change ((width == 1 || decide (10 ^ min width digitLimit ≤ 10*x)) &&
          (x % (10 ^ min width digitLimit) == digits)) = true ↔ _
  simp [Nat.min_eq_left h]

theorem subrange_spec (x a b : Nat) :
    accepts ("range", a, b) x = true ↔ a ≤ x ∧ x ≤ b := by
  change (decide (a ≤ x) && decide (x ≤ b)) = true ↔ _
  simp

def hitCount (ts : List NumberTest) (x : Nat) :=
  (ts.filter (fun t => accepts t x)).length

def wins (mode : String) (ts : List NumberTest) (x : Nat) : Bool :=
  ((drawModes testNat 0 1 (hitCount ts x) ts.length).lookup mode).getD false

def labelsWhere (lo hi : Nat) (p : Nat → Bool) :=
  (List.range' lo (hi + 1 - lo)).filter p

def integerDraw (lo hi : Nat) (mode : String) (ts : List NumberTest) : List (List Nat) :=
  let labels := labelsWhere lo hi
  ts.map (fun t => labels (accepts t)) ++
    [labels (fun x => decide (2 ≤ hitCount ts x)), labels (wins mode ts)]

theorem labels_where_spec (lo hi x : Nat) (p : Nat → Bool) :
    x ∈ labelsWhere lo hi p ↔ lo ≤ x ∧ x ≤ hi ∧ p x = true := by
  simp only [labelsWhere, List.mem_filter, List.mem_range', Nat.one_mul]
  constructor
  · rintro ⟨⟨i, bound, h⟩, hp⟩
    exact ⟨by omega, by omega, hp⟩
  · rintro ⟨h₁, h₂, hp⟩
    exact ⟨⟨x-lo, by omega, by omega⟩, hp⟩

theorem overlap_spec (lo hi x : Nat) (ts : List NumberTest) :
    x ∈ labelsWhere lo hi (fun n => decide (2 ≤ hitCount ts n)) ↔
    lo ≤ x ∧ x ≤ hi ∧ 2 ≤ hitCount ts x := by
  simp only [labels_where_spec, decide_eq_true_eq]

theorem labels_unique (lo hi : Nat) (p : Nat → Bool) :
    (labelsWhere lo hi p).Nodup :=
  List.Nodup.sublist List.filter_sublist (List.nodup_range' 1)

theorem winners_bounded (lo hi : Nat) (mode : String) (ts : List NumberTest) :
    (labelsWhere lo hi (wins mode ts)).length ≤ hi + 1 - lo := by
  unfold labelsWhere
  simpa using List.length_filter_le (wins mode ts) (List.range' lo (hi + 1 - lo))

theorem any_winner (x : Nat) (ts : List NumberTest) :
    wins "any" ts x = true ↔ ∃ t ∈ ts, accepts t x = true := by
  change (decide (1 ≤ hitCount ts x) = true) ↔ _
  rw [decide_eq_true_eq]
  exact List.length_filter_pos_iff

theorem all_winner (x : Nat) (ts : List NumberTest) :
    wins "all" ts x = true ↔ ∀ t ∈ ts, accepts t x = true := by
  change (hitCount ts x == ts.length) = true ↔ _
  rw [beq_iff_eq]
  exact List.length_filter_eq_length_iff

theorem sole_winner (x : Nat) (ts : List NumberTest) :
    wins "exactlyOne" ts x = true ↔ hitCount ts x = 1 := by
  change (hitCount ts x == 1) = true ↔ _
  exact beq_iff_eq

theorem excluded_winner (x : Nat) (ts : List NumberTest) :
    wins "none" ts x = true ↔ ∀ t ∈ ts, accepts t x = false := by
  change (hitCount ts x == 0) = true ↔ _
  simp [hitCount, List.filter_eq_nil_iff]

-- A draw has weight remaining-in-group / remaining-total. For an
-- unordered composition the insertion count is (drawn+1)/(seen+1).
-- A replacement or an ordered sequence suppresses the respective change.
def drawWeight {A} (o : Ops A) (one total group drawn seen remove permute : A) :=
  (o.mul (o.sub group (o.mul remove seen)) (o.add one (o.mul permute drawn)),
   o.mul (o.sub total (o.mul remove drawn)) (o.add one (o.mul permute seen)))

-- A complement is authorized only for a partition of the same sample space.
theorem draw_complement (ways rest total inv : R)
    (partition : ways + rest = total) (normalization : total * inv = 1) :
    1 - ways * inv = rest * inv := by grind

theorem draw_fixed (total group drawn seen : R) :
    drawWeight ops 1 total group drawn seen 1 0 = (group - seen, total - drawn) := by
  apply Prod.ext <;> simp only [drawWeight, ops] <;> grind

theorem draw_replaced (total group drawn seen : R) :
    drawWeight ops 1 total group drawn seen 0 0 = (group, total) := by
  apply Prod.ext <;> simp only [drawWeight, ops] <;> grind

-- Double counting insertions of one marked item into all shorter words:
-- each longer word is obtained once per occurrence of the selected group.
theorem draw_composition (total group drawn seen remove prior next : R)
    (insertions : next * (1 + seen) = prior * (1 + drawn)) :
    let w := drawWeight ops 1 total group drawn seen remove 1
    w.1 * prior = (group - remove * seen) * next * (1 + seen) ∧
    w.2 = (total - remove * drawn) * (1 + seen) := by
  simp only [drawWeight, ops]
  grind


-- Apply the same affine primitive used by the planar construction renderer.
def translate (p d : R × R) : R × R :=
  (affine ops p.1 d.1 1, affine ops p.2 d.2 1)

theorem translate_spec (p d : R × R) :
    (translate p d).1 - p.1 = d.1 ∧ (translate p d).2 - p.2 = d.2 ∧
    translate (translate p d) (-d.1, -d.2) = p := by
  obtain ⟨x,y⟩ := p
  simp only [translate, affine, ops, Prod.mk.injEq]
  grind

-- In the normal/tangent frame the mirror fixes the tangent coordinate.
-- Use the existing affine primitive for exact arithmetic on both backends.
def mirror (p : R × R) (fixed : R) : R × R :=
  (affine ops (-p.1) 2 fixed, p.2)

theorem mirror_spec (p : R × R) (fixed : R) :
    (mirror p fixed).1 - fixed = fixed - p.1 ∧
    (mirror p fixed).2 = p.2 ∧ mirror (mirror p fixed) fixed = p := by
  obtain ⟨x,y⟩ := p
  simp only [mirror, affine, ops, Prod.mk.injEq]
  grind

-- Translating each rigid subject so its center reflects across a common
-- axis reverses the order of all distinct centers and keeps all ties.
theorem mirror_difference (p q : R × R) (fixed : R) :
    (mirror p fixed).1 - (mirror q fixed).1 = q.1 - p.1 := by
  simp only [mirror, affine, ops]
  grind

theorem mirror_order [LT R] (negative : ∀ x y : R, x < y ↔ x - y < 0)
    (p q : R × R) (fixed : R) :
    (mirror p fixed).1 < (mirror q fixed).1 ↔ q.1 < p.1 := by
  rw [negative, mirror_difference, ← negative]

theorem unit_normal_spec (t : R) :
    let (x, y, d) := unitNormal ops 1 t
    x*x + y*y = d*d ∧ project ops x y (-y) x = (0, d*d) := by
  simp only [unitNormal, project, ops, Prod.mk.injEq]
  grind

theorem clearance (a b x y t : R) (unit : a*a + b*b = 1) :
    let (along, side) := project ops a b x y
    (x-a*t)^2 + (y-b*t)^2 = (along-t)^2 + side^2 := by
  simp only [project, ops]
  grind

-- The orthogonal foot minimizes distance on an arbitrary nonzero line:
-- changing the parameter adds a square times the squared direction length.
theorem perpendicular (a b x y k t : R)
    (foot : k*(a*a+b*b) = (project ops a b x y).1) :
    let u := affine ops 0 a k
    let v := affine ops 0 b k
    (project ops a b (x-u) (y-v)).1 = 0 ∧
    (x-a*t)^2+(y-b*t)^2 = (x-u)^2+(y-v)^2+(t-k)^2*(a*a+b*b) := by
  simp only [project, affine, ops] at *
  grind

-- The determinant ratio for a crossing puts the point on the second
-- supporting line. The renderer checks segment bounds in both directions.
theorem crossing (a b u v x y t : R)
    (ratio : t*(project ops a b u v).2 = (project ops x y u v).2) :
    (project ops u v (affine ops 0 a t-x) (affine ops 0 b t-y)).2 = 0 := by
  simp only [project, affine, ops] at *
  grind

-- Two constant velocities meet precisely when relative motion closes the
-- initial gap. This equivalence also covers zero and equal velocities.
theorem meeting_iff (x y v w t : R) :
    affine ops x v t = affine ops y w t ↔ (v-w)*t = y-x := by
  simp only [affine, ops]
  constructor <;> intro <;> grind

theorem scale (x v t k : R) :
    affine ops x v t - affine ops x v k = v * (t-k) := by
  simp only [affine, ops]
  grind

theorem subdivision (x w t : R) :
    let cut := affine ops x w t
    cut-x = w*t ∧ x+w-cut = w*(1-t) := by
  simp only [affine, ops]
  grind

theorem sections_spec (n w l h k : R) (half : k + k = h) :
    let (a,b,c) := sections ops n w l k
    2*a = l*h ∧ b = n*h ∧ 2*c = (w-n-l)*h ∧
    2*(a+b+c) = (n+w)*h ∧ (l+l = w-n → a = c) := by
  simp only [sections, ops]
  refine ⟨?_, ?_, ?_, ?_, ?_⟩
  · grind
  · rw [half]
  · grind
  · grind
  · intro centered
    rw [← centered]
    grind

-- Two scales with common physical endpoints show the same quantity
-- at every fractional position. Factors convert to the reference unit.
theorem calibration (a b p q u v t : R) (lo : a*u = p*v) (hi : b*u = q*v) :
    affine ops a (b-a) t * u = affine ops p (q-p) t * v := by
  simp only [affine, ops]
  grind

theorem frame (w h d : R) :
    let (a,b,area) := inset ops w h d
    d+a+d = w ∧ d+b+d = h ∧ w*h-area = 2*d*(w+h-2*d) := by
  simp only [inset, ops]
  grind

-- At t=0 the radius is perpendicular to the ray. At any other t the
-- squared distance increases by t². This holds at either tangent point.
theorem ray (h p q x t : R) (unit : p*p + q*q = 1) :
    let (u,v) := point ops x h p q t
    p*u + q*v = p*x+h ∧ q*(u-x) - p*v = t ∧
      (u-x)^2 + v^2 = h^2 + t^2 := by
  simp only [point, ops]
  grind

-- Choose the negative root. The coordinate along the incoming ray is
-- -z, so positive z selects the first of the two surface intersections.
theorem contact (h p q x r z : R) (unit : p*p + q*q = 1)
    (root : z*z = radicand ops r h) :
    let (u,v) := point ops x h p q (-z)
    p*u + q*v = p*x+h ∧ (u-x)^2 + v^2 = r^2 ∧ q*(u-x) - p*v = -z := by
  have spec := ray h p q x (-z) unit
  simp only [radicand, point, ops] at *
  grind

def bin (op x y : String) := "(" ++ x ++ " " ++ op ++ " " ++ y ++ ")"

structure Order (A B : Type) where
  lt : A → A → B
  eq : A → A → B
  either : B → B → B
  both : B → B → B

def contains {A B} (o : Order A B) (lo hi : A) (left right : B) (x : A) :=
  o.both (o.either (o.lt lo x) (o.both left (o.eq x lo)))
         (o.either (o.lt x hi) (o.both right (o.eq x hi)))

def intOrder : Order Int Bool :=
  ⟨fun a b => decide (a < b), (· == ·), (· || ·), (· && ·)⟩

-- A rational square root lies in [k, k + 1) precisely when its
-- nonnegative square lies between the corresponding integer squares.
def rootFloor {A B} (o : Ops A) (ord : Order A B) (zero one n d k : A) :=
  let square := fun x => o.mul (o.mul x x) d
  ord.both (ord.lt zero d)
    (ord.both (ord.either (ord.lt zero k) (ord.eq zero k))
      (ord.both (ord.either (ord.lt (square k) n) (ord.eq (square k) n))
        (ord.lt n (square (o.add k one)))))

theorem root_floor_spec (n d k : Int) :
    rootFloor ops intOrder 0 1 n d k = true ↔
      0 < d ∧ 0 ≤ k ∧ k*k*d ≤ n ∧ n < (k+1)*(k+1)*d := by
  simp [rootFloor, ops, intOrder]
  omega

-- The host supplies a nonnegative rational magnitude n/d in display ticks
-- and an integer candidate k. At the halfway point increase the magnitude.
def nearestMagnitude {A B} (o : Ops A) (ord : Order A B) (zero n d k : A) :=
  let delta := o.sub n (o.mul k d)
  let twice := o.add delta delta
  let low := o.sub zero d
  ord.both (ord.lt zero d)
    (ord.both (ord.either (ord.lt zero n) (ord.eq zero n))
      (ord.both (ord.either (ord.lt low twice) (ord.eq low twice)) (ord.lt twice d)))

theorem nearest_magnitude_spec (n d k : Int) :
    nearestMagnitude ops intOrder 0 n d k = true ↔
      0 < d ∧ 0 ≤ n ∧ 2 * (k*d) ≤ 2*n + d ∧ 2*n + d < 2 * (k*d) + 2*d := by
  simp [nearestMagnitude, ops, intOrder]
  omega

theorem nearest_magnitude_unique (n d k j : Int)
    (hk : nearestMagnitude ops intOrder 0 n d k = true)
    (hj : nearestMagnitude ops intOrder 0 n d j = true) : k = j := by
  rw [nearest_magnitude_spec] at hk hj
  have ordered (u v : Int) (h : u < v) : u*d + d ≤ v*d := by
    have step := Int.mul_le_mul_of_nonneg_right (show u+1 ≤ v by omega) (show 0 ≤ d by omega)
    simpa [Int.add_mul] using step
  by_cases h : k < j
  · have := ordered k j h
    omega
  by_cases h' : j < k
  · have := ordered j k h'
    omega
  omega

-- Compare two readings in their common reference unit without rounding.
def unitScale {A B} (o : Ops A) (ord : Order A B) (zero x p y q : A) :=
  ord.both (ord.both (ord.lt zero p) (ord.lt zero q))
    (ord.eq (o.mul x p) (o.mul y q))

theorem unit_scale_spec (x p y q : Int) :
    unitScale ops intOrder 0 x p y q = true ↔
      (0 < p ∧ 0 < q) ∧ x * p = y * q := by
  simp [unitScale, ops, intOrder]

-- A verbal conversion uses the count of smaller units in one larger
-- unit. A flag of one means multiplication and zero means division.
-- Equal scales have no such directional instruction.
def unitDirection {A B} (ord : Order A B) (zero one p q flag : A) :=
  ord.either
    (ord.both (ord.eq flag one) (ord.both (ord.lt zero q) (ord.lt q p)))
    (ord.both (ord.eq flag zero) (ord.both (ord.lt zero p) (ord.lt p q)))

theorem unit_direction_spec (p q flag : Int) :
    unitDirection intOrder 0 1 p q flag = true ↔
      (flag = 1 ∧ 0 < q ∧ q < p) ∨ (flag = 0 ∧ 0 < p ∧ p < q) := by
  simp [unitDirection, intOrder]

-- Clear the common denominator of the two readings and use n/d
-- for the larger-to-smaller scale ratio. No rounding is allowed.
theorem unit_direction_preserves (p q flag x y n d : Int) (hd : d ≠ 0)
    (ok : unitDirection intOrder 0 1 p q flag = true)
    (multiply : flag = 1 → p * d = n * q ∧ y * d = x * n)
    (divide : flag = 0 → q * d = n * p ∧ x * d = y * n) :
    x * p = y * q := by
  suffices x * p * d = y * q * d from Int.eq_of_mul_eq_mul_right hd this
  rcases (unit_direction_spec ..).mp ok with h | h
  · obtain ⟨hp, hy⟩ := multiply h.1
    grind
  · obtain ⟨hq, hx⟩ := divide h.1
    grind

-- A divisor in a scaled dimensionless unit has physical magnitude d*p/q.
-- The old unitScale rule certifies f copies of that unit equal one ratio.
-- Both orders of multiplication and division have the same cleared equation.
theorem scaled_divisor_spec (x d f p q v : R) (scale : f * p = q)
    (result : v * d = x * f) : v * (d * p) = x * q := by
  grind

theorem scaled_quotient_spec (x d f p q t : R) (scale : f * p = q)
    (quotient : t * d = x) : (t * f) * (d * p) = x * q := by
  grind

def aligned {A B} (o : Order A B) (a b p q : A) :=
  o.both (o.eq a p) (o.eq b q)

-- A cut is eligible for extension only strictly inside a uniform journey.
-- The host binds the cut to the shared endpoint of the plotted traces.
def motionPrefix {A B} (o : Ops A) (ord : Order A B) (zero start rate finish cut y : A) :=
  ord.both (ord.both (ord.lt zero cut) (ord.lt cut finish))
    (ord.eq (affine o start rate cut) y)

theorem motion_prefix_spec (start rate finish cut y : Int) :
    motionPrefix ⟨(· + ·), (· - ·), (· * ·)⟩ intOrder 0 start rate finish cut y = true ↔
      0 < cut ∧ cut < finish ∧ start + rate * cut = y := by
  simp [motionPrefix, affine, intOrder, and_assoc]

-- A source reading must preserve both operands. Addition and multiplication
-- permit a different order. Keep the per-hundred rate in its declared role.
def barOperands {A B} (ord : Order A B) (op : String) (a b p q : A) :=
  if op = "add" ∨ op = "multiply" then
    ord.either (aligned ord a b p q) (aligned ord a b q p)
  else aligned ord a b p q

theorem bar_operands_spec (op : String) (a b p q : Int) :
    barOperands intOrder op a b p q = true ↔
      (a = p ∧ b = q) ∨ ((op = "add" ∨ op = "multiply") ∧ a = q ∧ b = p) := by
  unfold barOperands
  split <;> simp [aligned, intOrder] <;> grind

theorem swapped_bar_values (a b : R) : a+b = b+a ∧ a*b = b*a := by grind

-- Check the proposed output by an equation in the original operands.
-- A quotient needs a nonzero divisor even when its numerator is zero.
def nonzero {A B} (ord : Order A B) (zero x : A) :=
  ord.either (ord.lt zero x) (ord.lt x zero)

def barChecks {A B} (o : Ops A) (ord : Order A B) (zero hundred a b value : A) :=
  [("add", ord.eq (o.sub value b) a),
   ("subtract", ord.eq (o.add value b) a),
   ("multiply", ord.eq (o.mul a b) value),
   ("divide", ord.both (nonzero ord zero b) (ord.eq (o.mul value b) a)),
   ("percent", ord.eq (o.mul value hundred) (o.mul a b))]

theorem bar_checks_spec (a b v : Int) :
    barChecks ops intOrder 0 100 a b v =
      [("add", decide (v = a + b)), ("subtract", decide (v = a - b)),
       ("multiply", decide (v = a*b)), ("divide", decide (b ≠ 0 ∧ v*b = a)),
       ("percent", decide (v*100 = a*b))] := by
  simp [barChecks, ops, intOrder, nonzero]
  grind

-- A rectangular array is a witness for a product. The first factor counts
-- rows, the second columns. One line per boundary leaves room for captions.
def gridLimit : Nat := 28

def countedGrid {A B} (o : Ops A) (ord : Order A B) (whole : A → B)
    (zero limit rows cols total : A) :=
  let valid := fun n => ord.both (whole n)
    (ord.both (ord.lt zero n) (ord.either (ord.lt n limit) (ord.eq n limit)))
  ord.both (ord.both (valid rows) (valid cols)) (ord.eq (o.mul rows cols) total)

theorem counted_grid_spec (whole : Int → Bool) (r c n : Int) :
    countedGrid ops intOrder whole 0 gridLimit r c n = true ↔
      whole r = true ∧ 0 < r ∧ r ≤ gridLimit ∧ whole c = true ∧ 0 < c ∧
      c ≤ gridLimit ∧ r * c = n := by
  simp [countedGrid, ops, intOrder, and_assoc]
  grind

theorem grid_mark_budget (r c : Nat) (hr : r ≤ gridLimit) (hc : c ≤ gridLimit) :
    (r+1) + (c+1) + 3 ≤ 64 := by
  unfold gridLimit at *
  omega

-- One transport mark per row. On the board each dot is a separate object.
-- Reserve the three labels and the section title or reply on a new page.
def dotLimit : Nat := 512 - 4

def dotCapacity {A B} (ord : Order A B) (limit total : A) :=
  ord.either (ord.lt total limit) (ord.eq total limit)

theorem dot_budget (r c n : Nat) (hr : r ≤ gridLimit) (count : r * c = n)
    (fits : dotCapacity intOrder dotLimit n = true) :
    r + 3 ≤ 64 ∧ r * c + 4 ≤ 512 := by
  simp [dotCapacity, intOrder, dotLimit] at fits
  unfold gridLimit at hr
  omega

-- A closed level query has direction 0 (=), 1 (≥) or -1 (≤).
-- A qualifying start takes precedence even when the line later leaves the set.
def reached {A B} (o : Ops A) (ord : Order A B) (zero sense level y : A) :=
  ord.either (ord.eq y level) (ord.lt zero (o.mul sense (o.sub y level)))

def firstLevel {A B} (o : Ops A) (ord : Order A B) (zero lo hi b m sense level x : A) :=
  let y := affine o b m x
  let start := affine o b m lo
  ord.both (ord.lt lo hi) (ord.either
    (ord.both (ord.eq lo x) (reached o ord zero sense level start))
    (ord.both (ord.both (ord.lt lo x) (ord.either (ord.lt x hi) (ord.eq x hi)))
      (ord.both (ord.eq y level) (ord.either
        (ord.both (ord.eq sense zero) (nonzero ord zero m))
        (ord.lt zero (o.mul sense m))))))

theorem first_level_spec (lo hi b m sense level x : Int) :
    firstLevel ops intOrder 0 lo hi b m sense level x = true ↔
    lo < hi ∧ ((x = lo ∧ (b + m*lo = level ∨ 0 < sense * (b + m*lo - level))) ∨
      (lo < x ∧ x ≤ hi ∧ b + m*x = level ∧ ((sense = 0 ∧ m ≠ 0) ∨ 0 < sense*m))) := by
  simp [firstLevel, reached, affine, ops, intOrder, nonzero] <;> omega

-- For any earlier argument the signed residual is the signed slope
-- times a strictly negative displacement. Equality uses the same identity.
theorem level_residual (b m sense level x t : R) (hit : affine ops b m x = level) :
    sense * (affine ops b m t - level) = (sense*m) * (t-x) := by
  simp only [affine, ops] at *
  grind

theorem first_level_minimal (lo hi b m sense level x t : Int)
    (ok : firstLevel ops intOrder 0 lo hi b m sense level x = true)
    (earlier : lo ≤ t ∧ t < x) :
    reached ops intOrder 0 sense level (affine ops b m t) = false := by
  have h := (first_level_spec lo hi b m sense level x).mp ok
  rcases h.2 with start | ⟨_, _, hit, dir⟩
  · omega
  have residual := level_residual b m sense level x t hit
  have gap : t - x < 0 := by omega
  simp only [affine, ops] at residual
  simp only [reached, affine, ops, intOrder, Bool.or_eq_false_iff, beq_eq_false_iff_ne,
    decide_eq_false_iff_not]
  rcases dir with ⟨equal, slope⟩ | rising
  · have dif := level_residual b m 1 level x t hit
    have nz := Int.mul_ne_zero slope (show t - x ≠ 0 by omega)
    simp only [affine, ops, Int.one_mul] at dif
    rw [equal, Int.zero_mul]
    omega
  · have neg := Int.mul_neg_of_pos_of_neg rising gap
    constructor
    · intro e
      rw [e, Int.sub_self, Int.mul_zero] at residual
      omega
    · omega

-- Both axis intersections reduce to k*t = c. The other coordinate is
-- zero. A line parallel to or coinciding with the axis has no unique cut.
def axisCut {A B} (o : Ops A) (ord : Order A B) (zero k c t other : A) :=
  ord.both (nonzero ord zero k) (ord.both (ord.eq other zero) (ord.eq (o.mul k t) c))

theorem axis_cut_spec (k c t other : Int) :
    axisCut ops intOrder 0 k c t other = true ↔ k ≠ 0 ∧ other = 0 ∧ k*t = c := by
  simp [axisCut, ops, intOrder, nonzero]
  omega

theorem cut_on_line (a b c x y : R) (hx : a*x = c) (hy : y = 0) :
    a*x + b*y = c := by grind

-- Equality up to nonzero scale, including a change of sign. Only compare
-- valid lines. This also distinguishes lines through the same origin.
def sameLine {A B} (o : Ops A) (ord : Order A B) (zero a b c d e f : A) :=
  let valid := fun u v => ord.either (nonzero ord zero u) (nonzero ord zero v)
  ord.both (valid a b) (ord.both (valid d e)
    (ord.both (ord.eq (o.mul a e) (o.mul d b))
      (ord.both (ord.eq (o.mul a f) (o.mul d c)) (ord.eq (o.mul b f) (o.mul e c)))))

theorem same_line_spec (a b c d e f : Int) :
    sameLine ops intOrder 0 a b c d e f = true ↔
      (a ≠ 0 ∨ b ≠ 0) ∧ (d ≠ 0 ∨ e ≠ 0) ∧ a*e = d*b ∧ a*f = d*c ∧ b*f = e*c := by
  simp [sameLine, nonzero, ops, intOrder]
  omega

-- After orienting a boundary, each other vertex must lie strictly on
-- its interior side. A square marker additionally certifies orthogonality.
def interiorTurn {A B} (arith : Ops A) (ord : Order A B) (zero a b x y : A) (plain : B) :=
  let (dot, det) := project arith a b x y
  ord.both (ord.lt zero det) (ord.either plain (ord.eq dot zero))

theorem interior_turn_spec (a b x y : Int) (plain : Bool) :
    interiorTurn ops intOrder 0 a b x y plain = true ↔
    0 < a*y-b*x ∧ (plain = true ∨ a*x+b*y = 0) := by
  simp [interiorTurn, project, ops, intOrder]

theorem square_marker (a b x y : Int)
    (ok : interiorTurn ops intOrder 0 a b x y false = true) :
    (a-x)^2 + (b-y)^2 = a^2 + b^2 + x^2 + y^2 := by
  have dot := ((interior_turn_spec ..).mp ok).2
  simp at dot
  grind

theorem aligned_spec (a b p q : Int) :
    aligned intOrder a b p q = true ↔ a = p ∧ b = q := by
  simp [aligned, intOrder]

-- The parent anchor is fixed by the preceding item in the chain. The
-- connector must start there and end on the child's upper edge.
def suspended {A B} (o : Order A B) (x y left right top a b c d : A) :=
  o.both (aligned o x y a b) (o.both (aligned o x top c d)
    (o.both (o.lt y top) (o.both (o.lt left x) (o.lt x right))))

theorem suspended_spec (x y l r t a b c d : Int) :
    suspended intOrder x y l r t a b c d = true ↔
      (x = a ∧ y = b) ∧ (x = c ∧ t = d) ∧ y < t ∧ l < x ∧ x < r := by
  simp [suspended, aligned, intOrder]

theorem endpoints (lo hi : Int) (left right : Bool) (h : lo < hi) :
    contains intOrder lo hi left right lo = left ∧
    contains intOrder lo hi left right hi = right := by
  simp [contains, intOrder, h]

-- Signed offsets from the anchor describe a point, a centre or a corner.
-- The closed anchor interval keeps the entire span inside the canvas.
theorem anchor_bounds (limit low high x : Int) :
    contains intOrder (-low) (limit - high) true true x = true ↔
      0 ≤ x + low ∧ x + high ≤ limit := by
  simp [contains, intOrder] <;> omega

-- Keep the raw bounds even for an empty intersection so a fold over
-- additional ranges can never turn an empty span into a positive one.
def shared {A} (larger smaller sub : A → A → A) (zero a b c d : A) :=
  let lo := larger a c
  let hi := smaller b d
  (lo, hi, larger zero (sub hi lo))

theorem shared_span (a b c d t : Int) :
    let (lo, hi, size) := shared max min (· - ·) 0 a b c d
    (lo ≤ t ∧ t < hi ↔ (a ≤ t ∧ t < b) ∧ (c ≤ t ∧ t < d)) ∧
    (0 < size ↔ lo < hi) ∧ 0 ≤ size ∧ (lo ≤ hi → lo + size = hi) := by
  simp only [shared]
  omega

-- One partition of a positive total. Each supplied amount is checked
-- against [0,total] separately. Only one missing amount is determined.
def balanced {A B} (o : Order A B) (zero one total known missing : A) :=
  o.both (o.lt zero total)
    (o.either (o.both (o.eq missing zero) (o.eq known total))
      (o.both (o.eq missing one) (o.either (o.lt known total) (o.eq known total))))

theorem balanced_spec (total known missing : Int) :
    balanced intOrder 0 1 total known missing = true ↔
      0 < total ∧ ((missing = 0 ∧ known = total) ∨ (missing = 1 ∧
        ∃ r : Int, 0 ≤ r ∧ known + r = total ∧ ∀ x : Int, known + x = total → x = r)) := by
  have rest : (∃ r : Int, 0 ≤ r ∧ known + r = total ∧ ∀ x : Int, known + x = total → x = r)
      ↔ known ≤ total := by
    constructor
    · rintro ⟨r, hr, he, _⟩
      omega
    · intro h
      exact ⟨total-known, by omega, by omega, by intros; omega⟩
  rw [rest]
  simp [balanced, intOrder]
  omega

-- Guide comparisons are made in data coordinates, before axis projection.
def selected {A B} (o : Order A B) (value guide : A) (below equal above : B) :=
  o.either (o.both below (o.lt value guide))
    (o.either (o.both equal (o.eq value guide)) (o.both above (o.lt guide value)))

theorem selected_spec (x t : Int) (a b c : Bool) :
    selected intOrder x t a b c = (if x < t then a else if x = t then b else c) := by
  by_cases lt : x < t
  · have ne : x ≠ t := by omega
    have gt : ¬ t < x := by omega
    simp [selected, intOrder, lt, ne, gt, beq_iff_eq]
  by_cases eq : x = t
  · subst t
    simp [selected, intOrder]
  have gt : t < x := by omega
  simp [selected, intOrder, lt, eq, gt, beq_iff_eq]

-- Consecutive signed changes recover every reading by addition, even when
-- a series falls or stays flat. A missing origin denotes independent values.
def changes {A} (o : Ops A) (previous : A) : List A → List A
  | [] => []
  | x :: xs => o.sub x previous :: changes o x xs

def cumulative {A} (o : Ops A) (start : A) : List A → List A
  | [] => []
  | d :: ds => o.add start d :: cumulative o (o.add start d) ds

theorem changes_spec (start : R) (xs : List R) :
    cumulative ops start (changes ops start xs) = xs := by
  induction xs generalizing start with
  | nil => rfl
  | cons x xs ih =>
    have cancel : start + (x - start) = x := by grind
    rw [changes, cumulative, show ops.add start (ops.sub x start) = x from cancel, ih]

-- A level plot includes its origin. Differencing its remaining stages
-- recovers the exact signed operands, including zero and repeated values.
theorem cumulative_spec (start : R) (ds : List R) :
    changes ops start (cumulative ops start ds) = ds := by
  induction ds generalizing start with
  | nil => rfl
  | cons d ds ih =>
    have cancel : (start + d) - start = d := by grind
    rw [cumulative, changes, show ops.sub (ops.add start d) start = d from cancel, ih]

def extreme {A} (o : Order A Bool) (xs : List A) (low high : Bool) (x : A) :=
  (low && xs.all fun y => !o.lt y x) || (high && xs.all fun y => !o.lt x y)

theorem extreme_spec (xs : List Int) (low high : Bool) (x : Int) :
    extreme intOrder xs low high x = true ↔
    (low = true ∧ ∀ y ∈ xs, x ≤ y) ∨ (high = true ∧ ∀ y ∈ xs, y ≤ x) := by
  simp [extreme, intOrder, List.all_eq_true, Int.not_lt]

def comparisonBars {A} (o : Ops A) (ord : Order A Bool) (initial : Option A)
    (readings : List A) (low high : Bool) :=
  let values := initial.elim readings (fun x => changes o x readings)
  values.map fun v => (v, extreme ord values low high v)

-- Samples preserve every occurrence. The midpoint ranks below use
-- zero-based indices, even when adjacent observations are equal.
def sampleOrder {A} (le : A → A → Bool) (xs : List A) := xs.mergeSort le

theorem sample_order_spec {A} (le : A → A → Bool)
    (trans : ∀ a b c, le a b → le b c → le a c)
    (total : ∀ a b, le a b || le b a) (xs : List A) :
    (sampleOrder le xs).Perm xs ∧
    (sampleOrder le xs).Pairwise (fun a b => le a b = true) := by
  exact ⟨List.mergeSort_perm xs le, List.sorted_mergeSort trans total xs⟩

def middleRanks (n : Nat) := ((n - 1) / 2, n / 2)

theorem middle_ranks_spec (n : Nat) (positive : 0 < n) :
    let (i,j) := middleRanks n
    i ≤ j ∧ j < n ∧ i+j+1 = n ∧ (if n%2 = 1 then j = i else j = i+1) := by
  simp only [middleRanks]
  split <;> omega

def sampleResults {A} (o : Ops A) (div : A → A → A)
    (two n total low high left right : A) :=
  (div total n, div (o.add left right) two, o.sub high low)

-- Net change and the slope across the entire domain are endpoint
-- quantities. An interior sample can split either interval recursively.
def spanResults {A} (o : Ops A) (div : A → A → A) (x y u v : A) :=
  let delta := o.sub v y
  (delta, div delta (o.sub u x))

theorem span_refinement (x y t w u v first second average : R)
    (left : first * (t - x) = w - y) (right : second * (u - t) = v - w) :
    (w - y) + (v - w) = v - y ∧
    (average * (u - x) = v - y ↔
     average * (u - x) = first * (t - x) + second * (u - t)) := by
  rw [left, right]
  have telescope : (w - y) + (v - w) = v - y := by grind
  rw [telescope]
  simp

-- Signed rates act on durations in source order. Include both ends of
-- a flat stage even when the vertical values are equal.
def rateEndpoint {A} (o : Ops A) (x y duration rate : A) : A × A :=
  (o.add x duration, affine o y rate duration)

theorem rate_endpoint_spec (x y d r u v : R) :
    rateEndpoint ops x y d r = (u,v) ↔ u - x = d ∧ v - y = r * d := by
  simp only [rateEndpoint, affine, ops, Prod.mk.injEq]
  grind

def spanValues {A} (o : Ops A) (first last : A) : A × A × A :=
  (first, last, o.sub last first)

theorem span_values_spec (a b first last change : R) :
    spanValues ops a b = (first, last, change) ↔
    first = a ∧ last = b ∧ change + first = last := by
  simp only [spanValues, ops, Prod.mk.injEq]
  grind

-- The rate on an interval is signed. The trapezoid integral is signed
-- too. For absolute area a sign change splits it at the zero crossing.
def intervalResults {A} (o : Ops A) (div : A → A → A) (abs : A → A)
    (choose : A → (Unit → A) → A → A) (two x y u v : A) :=
  let dx := o.sub u x
  let integral := div (o.mul dx (o.add y v)) two
  let squares := o.add (o.mul y y) (o.mul v v)
  let heights := o.add (abs y) (abs v)
  let split := fun (_ : Unit) => div (o.mul dx squares) (o.mul two heights)
  ((spanResults o div x y u v).2, integral, choose (o.mul y v) split (abs integral))

theorem line_rate_spec (x y u v slope : R) :
    slope * (u-x) = v-y ↔ y + slope * (u-x) = v := by grind

theorem trapezoid_spec (x u y v area : R) :
    2*area = (u-x)*(y+v) ↔ 2*area = 2*((u-x)*y) + (u-x)*(v-y) := by grind

theorem split_area_spec (dx left right a b twice : R)
    (first : left * (a+b) = dx*a) (last : right * (a+b) = dx*b)
    (triangles : twice = left*a + right*b) :
    twice * (a+b) = dx * (a*a+b*b) := by grind

-- A speed integrated over its own time scale has length units. Generate
-- admissible pairs from registered speeds, without rescaling either axis.
def distanceAxes (scales : List (String × String × Nat)) : List (String × String) :=
  scales.filterMap fun (unit, family, _) =>
    if family = "speed" then
      match unit.splitOn "/" with
      | [_, time] => some (time, unit)
      | _ => none
    else none

theorem distance_axes_spec (scales : List (String × String × Nat)) (x y : String) :
    (x,y) ∈ distanceAxes scales ↔
    ∃ n length, (y,"speed",n) ∈ scales ∧ y.splitOn "/" = [length,x] := by
  rw [distanceAxes, List.mem_filterMap]
  constructor
  · rintro ⟨⟨u,f,n⟩, mem, pair⟩
    dsimp only at pair
    split at pair
    · subst f
      split at pair
      · rename_i length time h
        simp only [Option.some.injEq, Prod.mk.injEq] at pair
        rcases pair with ⟨rfl,rfl⟩
        exact ⟨n,length,mem,h⟩
      · contradiction
    · contradiction
  · rintro ⟨n,length,mem,h⟩
    exact ⟨(y,"speed",n),mem,by simp [h]⟩

-- Every numeric chart axis can display at most eleven labeled ticks.
-- Each admissible interval count produces both endpoints exactly, with
-- the same positive increment between consecutive marks.
def axisCounts : List Nat := (List.range 10).map (· + 1)

theorem axis_count_spec (n : Nat) : n ∈ axisCounts ↔ 1 ≤ n ∧ n ≤ 10 := by
  simp only [axisCounts, List.mem_map, List.mem_range]
  constructor
  · rintro ⟨k,h,rfl⟩
    omega
  · intro h
    exact ⟨n-1,by omega,by omega⟩

theorem axis_tick_spec (lo hi step count i : R) (last : affine ops lo step count = hi) :
    affine ops lo step 0 = lo ∧
    affine ops lo step (i+1) - affine ops lo step i = step ∧
    hi - lo = step * count := by
  simp only [affine, ops] at *
  grind

-- A worksheet uses whole-sample queries and, on numeric line graphs,
-- queries for all consecutive intervals. The display fits 12 observations.
def sampleLimit : Nat := 12
def sampleQueries := ["ascending","descending","minimum","maximum","sum","mean","median","range"]
def spanQueries := ["initialValue","finalValue","netChange","averageRate"]
def intervalQueries := ["rates","decreaseRates","area","distance"] ++ spanQueries

-- The numerator and reference value stay exact until the display step.
def percentNumerator {A} (o : Ops A) (hundred start finish : A) :=
  o.mul hundred (o.sub finish start)

-- The signed change shown beside a rate is defined even at a zero baseline.
theorem change_numerator (start finish : R) :
    changes ops start [finish] = [finish - start] ∧
    percentNumerator ops 100 start finish = 100 * (finish - start) := by
  exact ⟨rfl, rfl⟩

-- A zero baseline is a defined chart input with no relative rate. A
-- negative baseline remains outside the supported percentage convention.
def percentBasis {A B} (ord : Order A B) (zero start : A) :=
  (ord.lt zero start, ord.eq start zero)

theorem percent_basis_spec (start : Int) :
    (percentBasis intOrder 0 start).1 = true ↔ 0 < start := by
  simp [percentBasis, intOrder]

theorem zero_basis_spec (start : Int) :
    (percentBasis intOrder 0 start).2 = true ↔ start = 0 := by
  simp [percentBasis, intOrder]

theorem percent_spec (start finish p : R) :
    p * start = percentNumerator ops 100 start finish ↔
    (100 + p) * start = 100 * finish := by
  unfold percentNumerator ops
  simp only
  constructor <;> intro h <;> grind

def drawPython : String :=
  let o : TestOps String String :=
    ⟨bin "==", bin "<", bin "<=", bin "and", bin "or", bin "*", bin "%",
      fun a b => bin "**" a ("min(" ++ b ++ ", DIGIT_LIMIT)")⟩
  let bounds := testBounds o "1" "10" "LABEL_LIMIT" "DIGIT_LIMIT" "a" "b"
  let tests := numberTests o "1" "10" "x" "a" "b"
  let modes := drawModes o "0" "1" "hits" "total"
  let choices := fun (items : List (String × String)) =>
    String.join (items.map fun (key, test) =>
      "    if kind == '" ++ key ++ "':\n        return " ++ test ++ "\n") ++
    "    raise ValueError('Unknown draw rule.')\n\n\n"
  "LABEL_LIMIT = " ++ toString labelLimit ++ "\n" ++
  "POPULATION_LIMIT = " ++ toString populationLimit ++ "\n" ++
  "PREDICATE_LIMIT = " ++ toString predicateLimit ++ "\n" ++
  "DIGIT_LIMIT = " ++ toString digitLimit ++ "\n" ++
  "DRAW_MODES = " ++ (Lean.toJson (modes.map Prod.fst)).compress ++ "\n\n\n" ++
  "def valid_test(kind, a, b):\n" ++ choices bounds ++
  "def _label_matches(kind, a, b, x):\n" ++ choices tests ++
  "def _wins(kind, hits, total):\n" ++ choices modes ++
  "def integer_draw(lo, hi, mode, tests):\n" ++
  "    domain = range(lo, hi + 1)\n" ++
  "    groups = [[x for x in domain if _label_matches(*t, x)] for t in tests]\n" ++
  "    counts = [sum(_label_matches(*t, x) for t in tests) for x in domain]\n" ++
  "    overlap = [x for x, n in zip(domain, counts) if n >= 2]\n" ++
  "    winners = [x for x, n in zip(domain, counts) if _wins(mode, n, len(tests))]\n" ++
  "    return [*groups, overlap, winners]\n\n\n"

def python : String :=
  let o := Ops.mk (bin "+") (bin "-") (bin "*")
  let ord := Order.mk (bin "<") (bin "==") (bin "or") (bin "and")
  let (positive, zero) := percentBasis ord "0" "start"
  let bars := barChecks o ord "0" "100" "a" "b" "value"
  let pairs := bars.map fun (key, _) =>
    "    '" ++ key ++ "': lambda a, b, p, q: " ++ barOperands ord key "a" "b" "p" "q" ++ ","
  let checks := bars.map fun (key, test) =>
    "    '" ++ key ++ "': lambda a, b, value: " ++ test ++ ","
  let (avg,midpoint,span) := sampleResults o (bin "/") "2" "n" "total"
    "ordered[0]" "ordered[-1]" "ordered[(n-1)//2]" "ordered[n//2]"
  let (rate,integral,distance) := intervalResults o (bin "/") (fun a => "abs(" ++ a ++ ")")
    (fun sign yes no => "(" ++ yes () ++ " if " ++ sign ++ " < 0 else " ++ no ++ ")")
    "2" "x" "y" "u" "v"
  let (nextX,nextY) := rateEndpoint o "x" "y" "duration" "rate"
  let (firstY,lastY,deltaY) := spanValues o "first" "last"
  let (drawNum,drawDen) := drawWeight o "1" "total" "group" "drawn" "seen" "remove" "permute"
  let (w,h,area) := inset o "w" "h" "d"
  let (left,mid,right) := sections o "narrow" "wide" "left" "half_height"
  let factors := fun (rows : List (String × String × Nat)) => rows.map fun (name, family, factor) =>
    "    \"" ++ name ++ "\": (\"" ++ family ++ "\", " ++ toString factor ++ "),"
  let (u,v) := point o "x" "h" "p" "q" "t"
  let (along,side) := project o "a" "b" "x" "y"
  let (nx,ny,den) := unitNormal o "1" "t"
  let call := fun f x y => f ++ "(" ++ x ++ ", " ++ y ++ ")"
  let (lo,hi,size) := shared (call "max") (call "min") o.sub "0" "a" "b" "c" "d"
  "# Generated by src/lean/Geometry.lean. Run python -B -m src.lean write after editing.\n\n\n" ++
  "UNITS = {\n" ++ String.intercalate "\n" (factors units) ++ "\n}\n\n\n" ++
  "COORDINATE_UNITS = {\n" ++ String.intercalate "\n" (coordinateUnits.map fun (symbol, origin, delta) =>
    "    '" ++ symbol ++ "': ('" ++ origin ++ "', '" ++ delta ++ "'),") ++ "\n}\n\n\n" ++
  "WORKSHEET_SCALES = {\n" ++ String.intercalate "\n" (factors worksheetScales) ++ "\n}\n\n\n" ++
  "WORKSHEET_ALIASES = {\n" ++ String.intercalate "\n" ((unitAliases worksheetScales).map fun (key, name) =>
    "    \"" ++ key ++ "\": \"" ++ name ++ "\",") ++ "\n}\n\n\n" ++
  "WORKSHEET_BASES = {\n" ++ String.intercalate "\n" (worksheetBases.map fun (name, powers) =>
    "    \"" ++ name ++ "\": " ++ (Lean.toJson powers).compress ++ ",") ++ "\n}\n\n\n" ++
  "AXIS_COUNTS = " ++ (Lean.toJson axisCounts).compress ++ "\n" ++
  "ADDITIVE_IDENTITIES = {\n" ++ String.intercalate "\n" (additiveIdentities.map fun (kind, side, other) =>
    "    ('" ++ kind ++ "', '" ++ side ++ "'): '" ++ other ++ "',") ++ "\n}\n" ++
  "PRODUCT_LAWS = {\n" ++ String.intercalate "\n" (productLaws.map fun (name, p, q) =>
    "    '" ++ name ++ "': (" ++ toString p ++ ", " ++ toString q ++ "),") ++ "\n}\n" ++
  "AXIS_TICK = \"" ++ affine o "lo" "step" "i" ++ "\"\n" ++
  "SAMPLE_LIMIT = " ++ toString sampleLimit ++ "\n" ++
  "SAMPLE_QUERIES = " ++ (Lean.toJson sampleQueries).compress ++ "\n" ++
  "DISTANCE_AXES = " ++ (Lean.toJson (distanceAxes worksheetScales)).compress ++ "\n" ++
  "SPAN_QUERIES = " ++ (Lean.toJson spanQueries).compress ++ "\n" ++
  "INTERVAL_QUERIES = " ++ (Lean.toJson intervalQueries).compress ++ "\n\n\n" ++
  "def sample(values):\n    ordered = sorted(values)\n    total = sum(values)\n    n = len(values)\n" ++
  "    return ordered, total, " ++ avg ++ ", " ++ midpoint ++ ", " ++ span ++ "\n\n\n" ++
  "def rate_endpoint(x, y, duration, rate):\n    return " ++ nextX ++ ", " ++ nextY ++ "\n\n\n" ++
  "def span_values(first, last):\n    return " ++ firstY ++ ", " ++ lastY ++ ", " ++ deltaY ++ "\n\n\n" ++
  "def interval(x, y, u, v):\n    return " ++ rate ++ ", " ++ integral ++ ", " ++ distance ++ "\n\n\n" ++
  "def root_floor(n, d, k):\n    return " ++ rootFloor o ord "0" "1" "n" "d" "k" ++ "\n\n\n" ++
  "def nearest_magnitude(n, d, k):\n    return " ++ nearestMagnitude o ord "0" "n" "d" "k" ++ "\n\n\n" ++
  drawPython ++
  "def draw_weight(total, group, drawn, seen, remove, permute):\n    return " ++ drawNum ++ ", " ++ drawDen ++ "\n\n\n" ++
  "def unit_direction(p, q, flag):\n    return " ++ unitDirection ord "0" "1" "p" "q" "flag" ++ "\n\n\n" ++
  "def unit_scale(x, p, y, q):\n    return " ++ unitScale o ord "0" "x" "p" "y" "q" ++ "\n\n\n" ++
  "BAR_OPERANDS = {\n" ++ String.intercalate "\n" pairs ++ "\n}\n\n\n" ++
  "BAR_CHECKS = {\n" ++ String.intercalate "\n" checks ++ "\n}\n\n\n" ++
  "GRID_LIMIT = " ++ toString gridLimit ++ "\n" ++
  "DOT_LIMIT = " ++ toString dotLimit ++ "\n\n\n" ++
  "def dot_capacity(total):\n    return " ++ dotCapacity ord "DOT_LIMIT" "total" ++ "\n\n\n" ++
  "def counted_grid(rows, cols, total):\n    return " ++
    countedGrid o ord (fun n => ord.eq n ("int(" ++ n ++ ")"))
      "0" "GRID_LIMIT" "rows" "cols" "total" ++ "\n\n\n" ++
  "def percent_change(start, finish):\n    return (" ++
    percentNumerator o "100" "start" "finish" ++ " / start if " ++ positive ++
    " else 'undefined' if " ++ zero ++ " else None)\n\n\n" ++
  "def reached(sense, level, y):\n    return " ++ reached o ord "0" "sense" "level" "y" ++ "\n\n\n" ++
  "def first_level(lo, hi, b, m, sense, level, x):\n    return " ++
    firstLevel o ord "0" "lo" "hi" "b" "m" "sense" "level" "x" ++ "\n\n\n" ++
  "def axis_cut(k, c, t, other):\n    return " ++ axisCut o ord "0" "k" "c" "t" "other" ++
  "\n\n\ndef same_line(a, b, c, d, e, f):\n    return " ++
    sameLine o ord "0" "a" "b" "c" "d" "e" "f" ++ "\n\n\n" ++
  "def motion_prefix(start, rate, finish, cut, y):\n    return " ++
    motionPrefix o ord "0" "start" "rate" "finish" "cut" "y" ++ "\n\n\n" ++
  "def affine(x, v, t):\n    return " ++ affine o "x" "v" "t" ++
  "\n\n\ndef sections(narrow, wide, left, half_height):\n    return " ++ left ++ ", " ++ mid ++ ", " ++ right ++
  "\n\n\ndef aligned(a, b, p, q):\n    return " ++ aligned ord "a" "b" "p" "q" ++
  "\n\n\ndef suspended(x, y, left, right, top, a, b, c, d):\n    return " ++
    suspended ord "x" "y" "left" "right" "top" "a" "b" "c" "d" ++
  "\n\n\ndef inset(w, h, d):\n    return " ++ w ++ ", " ++ h ++ ", " ++ area ++
  "\n\n\ndef radicand(r, h):\n    return " ++ radicand o "r" "h" ++
  "\n\n\ndef point(x, h, p, q, t):\n    return " ++ u ++ ", " ++ v ++
  "\n\n\ndef project(a, b, x, y):\n    return " ++ along ++ ", " ++ side ++
  "\n\n\ndef unit_normal(t):\n    return " ++ nx ++ ", " ++ ny ++ ", " ++ den ++
  "\n\n\ndef interior_turn(a, b, x, y, plain):\n    return " ++
    interiorTurn o ord "0" "a" "b" "x" "y" "plain" ++
  "\n\n\ndef shared(a, b, c, d):\n    return " ++ lo ++ ", " ++ hi ++ ", " ++ size ++
  "\n\n\ndef balanced(total, known, missing):\n    return " ++
  balanced ord "0" "1" "total" "known" "missing" ++
  "\n\n\ndef selected(value, guide, below, equal, above):\n    return " ++
  selected ord "value" "guide" "below" "equal" "above" ++
  "\n\n\ndef levels(initial, changes):\n" ++
  "    values = [initial]\n    for delta in changes:\n" ++
  "        values.append(" ++ o.add "values[-1]" "delta" ++ ")\n    return values\n" ++
  "\n\ndef comparison_bars(initial, readings, low, high):\n" ++
  "    values = readings if initial is None else [" ++ o.sub "x" "prev" ++
  " for x, prev in zip(readings, [initial, *readings])]\n" ++
  "    target = min(values) if low else max(values) if high else None\n" ++
  "    return [(v, v == target) for v in values]" ++
  "\n\n\ndef contains(lo, hi, left, right, x):\n    return " ++
  contains ord "lo" "hi" "left" "right" "x" ++ "\n"

end Geometry
