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

-- Coefficients of π in the arc length and area for a fraction of a full turn.
def sectorFactors {A} (o : Ops A) (r share : A) :=
  let scaled := o.mul r share
  (o.add scaled scaled, o.mul r scaled)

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

-- Only multiplicative scales belong here. Keep the chart vocabulary fixed.
-- For quantities per unit mass the denominator reverses the prefix ratio.
def worksheetScales : List (String × String × Nat) := units ++
  [("km","length",1000000), ("m³","volume",1000000), ("cm³","volume",1),
   ("ms","time",1), ("s","time",1000), ("min","time",60000), ("h","time",3600000),
   ("mC","charge",1), ("C","charge",1000), ("kC","charge",1000000),
   ("mA","current",1), ("A","current",1000), ("mV","voltage",1), ("V","voltage",1000),
   ("kV","voltage",1000000), ("Ω","resistance",1), ("kΩ","resistance",1000),
   ("W","power",1000), ("mW","power",1), ("kW","power",1000000),
   ("J","energy",1), ("kJ","energy",1000), ("N","force",1), ("kN","force",1000),
   ("Pa","pressure",1), ("kPa","pressure",1000), ("MPa","pressure",1000000),
   ("m/s","speed",900), ("cm/s","speed",9), ("km/h","speed",250), ("km/s","speed",900000),
   ("cm/s²","acceleration",1), ("m/s²","acceleration",100),
   ("mm²","area",1), ("cm²","area",100), ("m²","area",1000000), ("km²","area",1000000000000),
   ("Hz","frequency",1), ("kHz","frequency",1000), ("MHz","frequency",1000000),
   ("GHz","frequency",1000000000), ("THz","frequency",1000000000000),
   ("eV","electron volts",1), ("keV","electron volts",1000), ("MeV","electron volts",1000000),
   ("mol","amount",1000), ("mmol","amount",1), ("J/mol","molar energy",1),
   ("kJ/mol","molar energy",1000), ("J/(kg·K)","specific heat",1),
   ("J/(g·K)","specific heat",1000), ("kJ/(kg·K)","specific heat",1000),
   ("mg/mol","molar mass",1), ("g/mol","molar mass",1000), ("kg/mol","molar mass",1000000),
   ("mL/mol","molar volume",1), ("L/mol","molar volume",1000), ("m³/mol","molar volume",1000000),
   ("mol/m³","concentration",1), ("mmol/L","concentration",1), ("mol/L","concentration",1000),
   ("K","temperature interval",1), ("J/K","heat capacity",1), ("kg·m/s","momentum",1),
   ("kg/m³","density",1), ("g/mL","density",1000)]

-- Full spellings are exact fields in model-selected measurement witnesses.
-- They are neither chart symbols nor patterns for searching the request.
def measureSpellings : List (String × String) :=
  [("second","s"), ("seconds","s"), ("秒","s"),
   ("minute","min"), ("minutes","min"), ("分钟","min"),
   ("hour","h"), ("hours","h"), ("小时","h"),
   ("coulomb","C"), ("coulombs","C"), ("库仑","C"),
   ("mole","mol"), ("moles","mol"), ("摩尔","mol")]

theorem spelling_has_scale (name symbol : String) (h : (name, symbol) ∈ measureSpellings) :
    (worksheetScales.lookup symbol).isSome = true := by
  have all : measureSpellings.all (fun p => (worksheetScales.lookup p.2).isSome) = true := by decide
  exact List.all_eq_true.mp all (name, symbol) h

-- Each family has a coherent reference and integer exponents of kg, m, s,
-- A, K, mol and eV. The latter is separate: no physical constant is assumed.
-- A stored factor divided by the reference factor gives the coherent scale.
def worksheetBases : List (String × List Int) :=
  [("kg", [1,0,0,0,0,0,0]), ("m", [0,1,0,0,0,0,0]), ("s", [0,0,1,0,0,0,0]),
   ("A", [0,0,0,1,0,0,0]), ("K", [0,0,0,0,1,0,0]), ("mol", [0,0,0,0,0,1,0]),
   ("C", [0,0,1,1,0,0,0]), ("kg/mol", [1,0,0,0,0,-1,0]),
   ("m³/mol", [0,3,0,0,0,-1,0]), ("mol/m³", [0,-3,0,0,0,1,0]),
   ("eV", [0,0,0,0,0,0,1]), ("m²", [0,2,0,0,0,0,0]), ("m³", [0,3,0,0,0,0,0]),
   ("m/s", [0,1,-1,0,0,0,0]), ("m/s²", [0,1,-2,0,0,0,0]), ("Hz", [0,0,-1,0,0,0,0]),
   ("N", [1,1,-2,0,0,0,0]), ("Pa", [1,-1,-2,0,0,0,0]), ("J", [1,2,-2,0,0,0,0]),
   ("W", [1,2,-3,0,0,0,0]), ("V", [1,2,-3,-1,0,0,0]), ("Ω", [1,2,-3,-2,0,0,0]),
   ("J/mol", [1,2,-2,0,0,-1,0]), ("J/(kg·K)", [0,2,-2,0,-1,0,0]),
   ("J/K", [1,2,-2,0,-1,0,0]), ("kg·m/s", [1,1,-1,0,0,0,0]), ("kg/m³", [1,-3,0,0,0,0,0])]

theorem worksheet_dimension_count (row : String × List Int) (h : row ∈ worksheetBases) :
    row.2.length = 7 := by
  have all : worksheetBases.all (fun r => r.2.length == 7) = true := by decide
  exact eq_of_beq (List.all_eq_true.mp all row h)

-- Compare scales independently of the operand values, even at zero.
theorem scaled_product {R : Type} [Lean.Grind.CommRing R] (a b p q r : R)
    (h : p * q = r) : (a*p)*(b*q) = (a*b)*r := by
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

-- The host establishes total > 0 and computes an exact share. The marker
-- uses the same share as the sector arc, before percentage rounding.
theorem sector_degrees (total share part : R) (h : share * total = part) :
    affine ops 0 360 share * total = 360 * part := by
  simp only [affine, ops]
  grind

theorem sector_factors_correct (r angle share : R) (h : 360 * share = angle) :
    let (arc, area) := sectorFactors ops r share
    180 * arc = r * angle ∧ 360 * area = r * r * angle := by
  simp only [sectorFactors, ops]
  grind

-- Intersections with y = m*x + k reduce to roots of a single quadratic.
def residual {A} (o : Ops A) (b c m k : A) := (o.sub b m, o.sub c k)

theorem residual_zero (a b c m k x : R) :
    a*x*x + (residual ops b c m k).1*x + (residual ops b c m k).2 = 0 ↔
    a*x*x + b*x + c = m*x + k := by
  simp only [residual, ops]
  constructor <;> intro h <;> grind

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

-- A phase and a pair of observations describe the same directed segment
-- exactly when both the elapsed time and signed change agree. Applying this
-- at every index preserves pauses, intermediate turns and the final point.
theorem phase_segment_spec (x y duration rate u v : R) :
    (x + duration = u ∧ affine ops y rate duration = v) ↔
    (u - x = duration ∧ v - y = rate * duration) := by
  simp only [affine, ops]
  constructor <;> intro <;> grind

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

-- For an irrational root the signed distance to a rational endpoint
-- can never equal the radical. Compare before rounding the mark.
def aboveRoot {A B} (o : Ops A) (ord : Order A B) (zero d gap : A) :=
  ord.both (ord.lt zero gap) (ord.lt d (o.mul gap gap))

theorem above_root_spec (d gap : Int) :
    aboveRoot ops intOrder 0 d gap = true ↔ 0 < gap ∧ d < gap * gap := by
  simp [aboveRoot, ops, intOrder]

theorem above_square (root gap : Int) (h : 0 ≤ root) :
    aboveRoot ops intOrder 0 (root * root) gap = true ↔ root < gap := by
  rw [above_root_spec]
  constructor
  · rintro ⟨hg, hsq⟩
    apply Int.lt_of_not_ge
    intro hn
    have h₁ := Int.mul_le_mul_of_nonneg_left hn (Int.le_of_lt hg)
    have h₂ := Int.mul_le_mul_of_nonneg_right hn h
    omega
  · intro hlt
    refine ⟨by omega, ?_⟩
    have h₁ := Int.mul_le_mul_of_nonneg_left (Int.le_of_lt hlt) h
    have h₂ := Int.mul_lt_mul_of_pos_right hlt (show 0 < gap by omega)
    omega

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

-- Closed projections of two label boxes, or two runs on a routing lane.
-- A positive gap separates every pair of points on the two spans.
def spansApart {A B} (o : Ops A) (ord : Order A B) (l r a b gap : A) :=
  let fits := fun x y => ord.either (ord.lt (o.add x gap) y) (ord.eq (o.add x gap) y)
  ord.either (fits r a) (fits b l)

theorem spansApart_spec (l r a b gap : Int) (lr : l ≤ r) (ab : a ≤ b) (pos : 0 < gap) :
    spansApart ops intOrder l r a b gap = true ↔
    ∀ x y : Int, l ≤ x → x ≤ r → a ≤ y → y ≤ b → gap ≤ y-x ∨ gap ≤ x-y := by
  simp only [spansApart, ops, intOrder, Bool.or_eq_true, decide_eq_true_eq, beq_iff_eq]
  constructor
  · intro h x y _ _ _ _
    omega
  · intro h
    have near := h (max l a) (max l a)
    have left := h r a lr (by omega) (by omega) ab
    have right := h l b (by omega) lr ab (by omega)
    omega

-- Adjacent components may meet at a puncture. The excluded point belongs
-- to neither interval and must get exactly one hollow mark.
def openJoin {A B} (ord : Order A B) (neg : B → B) (a b : A) (hi lo : B) :=
  ord.both (ord.eq a b) (ord.both (neg hi) (neg lo))

theorem openJoin_spec (a b : Int) (hi lo : Bool) :
    openJoin intOrder Bool.not a b hi lo = true ↔ a = b ∧ hi = false ∧ lo = false := by
  simp [openJoin, intOrder]

theorem openJoin_missing (l a b r : Int) (left hi lo right : Bool)
    (separate : openJoin intOrder Bool.not a b hi lo = true) :
    contains intOrder l a left hi a = false ∧ contains intOrder b r lo right a = false := by
  obtain ⟨rfl, rfl, rfl⟩ := (openJoin_spec a b hi lo).mp separate
  simp [contains, intOrder]

-- Check increasing number-line endpoints and the space between their
-- labels in a common projection, before dividing by the positive span.
def endpointGap {A B} (o : Ops A) (ord : Order A B) (l r span width gap : A) :=
  let available := o.mul (o.sub r l) width
  let needed := o.mul gap span
  ord.both (ord.lt l r) (ord.either (ord.lt needed available) (ord.eq needed available))

theorem endpointGap_spec (l r span width gap : Int) :
    endpointGap ops intOrder l r span width gap = true ↔
    l < r ∧ gap*span ≤ (r-l)*width := by
  simp [endpointGap, ops, intOrder] <;> omega

-- Compare two readings in their common reference unit without rounding.
def unitScale {A B} (o : Ops A) (ord : Order A B) (zero x p y q : A) :=
  ord.both (ord.both (ord.lt zero p) (ord.lt zero q))
    (ord.eq (o.mul x p) (o.mul y q))

theorem unit_scale_spec (x p y q : Int) :
    unitScale ops intOrder 0 x p y q = true ↔
      (0 < p ∧ 0 < q) ∧ x * p = y * q := by
  simp [unitScale, ops, intOrder]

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

-- Bind every coordinate annotation to its own supporting line. Scaling
-- all coefficients changes neither the line nor its labelled points.
def lineMark {A B} (o : Ops A) (ord : Order A B) (zero a b c x y : A) :=
  ord.both (ord.either (nonzero ord zero a) (nonzero ord zero b))
    (ord.eq (o.add (o.mul a x) (o.mul b y)) c)

theorem lineMark_spec (a b c x y : Int) :
    lineMark ops intOrder 0 a b c x y = true ↔
    (a ≠ 0 ∨ b ≠ 0) ∧ a*x+b*y = c := by
  simp [lineMark, nonzero, ops, intOrder]
  omega

theorem lineMark_unique (a b c d e f x y u v : Int)
    (independent : a*e ≠ b*d)
    (one : lineMark ops intOrder 0 a b c x y = true)
    (two : lineMark ops intOrder 0 d e f x y = true)
    (three : lineMark ops intOrder 0 a b c u v = true)
    (four : lineMark ops intOrder 0 d e f u v = true) : x = u ∧ y = v := by
  have h := (lineMark_spec ..).mp one
  have i := (lineMark_spec ..).mp two
  have j := (lineMark_spec ..).mp three
  have k := (lineMark_spec ..).mp four
  have hx : (a*e-b*d)*(x-u) = 0 := by grind
  have hy : (a*e-b*d)*(y-v) = 0 := by grind
  have nz : a*e-b*d ≠ 0 := by omega
  have := (Int.mul_eq_zero.mp hx).resolve_left nz
  have := (Int.mul_eq_zero.mp hy).resolve_left nz
  omega

-- A path is an ordered sequence of nonstationary displacements. The
-- checked difference is oriented. An unordered edge cannot attest to it.
def directedStep {A B} (o : Ops A) (ord : Order A B) (zero x y dx dy u v : A) :=
  ord.both (ord.either (nonzero ord zero dx) (nonzero ord zero dy))
    (aligned ord (o.sub u x) (o.sub v y) dx dy)

theorem directedStep_spec (x y dx dy u v : Int) :
    directedStep ops intOrder 0 x y dx dy u v = true ↔
    (dx ≠ 0 ∨ dy ≠ 0) ∧ u = x+dx ∧ v = y+dy := by
  simp [directedStep, aligned, nonzero, ops, intOrder]
  omega

-- Tangential travel is preserved and normal travel reversed. Use the
-- interface frame, so this law applies in every incident quadrant.
def reflectedRay {A B} (o : Ops A) (ord : Order A B) (zero t n u v : A) :=
  ord.both (nonzero ord zero n) (aligned ord t (o.sub zero n) u v)

theorem reflectedRay_spec (t n u v : Int) :
    reflectedRay ops intOrder 0 t n u v = true ↔ n ≠ 0 ∧ u = t ∧ v = -n := by
  simp [reflectedRay, aligned, nonzero, ops, intOrder]
  omega

theorem reflectedRay_length (t n u v : Int)
    (valid : reflectedRay ops intOrder 0 t n u v = true) :
    u*u+v*v = t*t+n*n := by
  obtain ⟨_,rfl,rfl⟩ := (reflectedRay_spec ..).mp valid
  grind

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

-- A derived segment binds to two ports. They may move horizontally
-- independently, but the child must remain below its parent.
def descends {A B} (o : Order A B) (y v : A) := o.lt y v

def hanging {A B} (o : Order A B) (x y u v a b c d : A) :=
  o.both (aligned o x y a b) (o.both (aligned o u v c d) (descends o y v))

theorem hanging_spec (x y u v a b c d : Int) :
    hanging intOrder x y u v a b c d = true ↔
      (x = a ∧ y = b) ∧ (u = c ∧ v = d) ∧ y < v := by
  simp [hanging, descends, aligned, intOrder]

-- A vertical blocker must strictly separate source and screen in either
-- orientation. The corresponding two hits may touch the screen ends.
def between {A B} (o : Order A B) (s b r : A) :=
  o.either (o.both (o.lt s b) (o.lt b r)) (o.both (o.lt r b) (o.lt b s))

theorem between_spec (s b r : Int) :
    between intOrder s b r = true ↔ (s < b ∧ b < r) ∨ (r < b ∧ b < s) := by
  simp [between, intOrder]

-- The parent anchor is fixed by the preceding item in the chain. The
-- connector must start there and end on the child's upper edge.
def suspended {A B} (o : Order A B) (x y left right top a b c d : A) :=
  o.both (hanging o x y x top a b c d) (o.both (o.lt left x) (o.lt x right))

theorem suspended_spec (x y l r t a b c d : Int) :
    suspended intOrder x y l r t a b c d = true ↔
      (x = a ∧ y = b) ∧ (x = c ∧ t = d) ∧ y < t ∧ l < x ∧ x < r := by
  simp [suspended, hanging, descends, aligned, intOrder, and_assoc]

theorem endpoints (lo hi : Int) (left right : Bool) (h : lo < hi) :
    contains intOrder lo hi left right lo = left ∧
    contains intOrder lo hi left right hi = right := by
  simp [contains, intOrder, h]

-- A sketch marker needs a visible radius. Bound the free radius by
-- the distance from its fixed centre to every canvas edge.
def sketchRadiusMin : Nat := 2
def sketchHeight : Nat := 400

theorem sketch_radius_fit (w h x y r : Int) :
    contains intOrder (Int.ofNat sketchRadiusMin)
      (min (min x (w-x)) (min y (h-y))) true true r = true ↔
      2 ≤ r ∧ 0 ≤ x-r ∧ x+r ≤ w ∧ 0 ≤ y-r ∧ y+r ≤ h := by
  simp [contains, intOrder, sketchRadiusMin] <;> omega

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

-- With strictly increasing sample times, comparing rise/run on adjacent
-- intervals amounts to cross multiplication. A flat run is a valid interval.
def slopeChange {A B} (o : Ops A) (ord : Order A B) (dx dy ux uy : A) :=
  let first := o.mul dy ux
  let second := o.mul uy dx
  ord.either (ord.lt first second) (ord.lt second first)

theorem slope_change_spec (dx dy ux uy : Int) :
    slopeChange ops intOrder dx dy ux uy = true ↔ dy * ux ≠ uy * dx := by
  simp [slopeChange, ops, intOrder]
  omega

-- Count distinct exact point intersections, not pairs of incident segments.
-- A mark consumes two slots (a ring and its coordinate label). A request
-- for one intersection must still fail when a second point is present.
def crossingBudget {A B} (o : Ops A) (ord : Order A B) (zero count capacity slots : A) :=
  ord.both (ord.lt zero count)
    (ord.both (ord.either (ord.lt count capacity) (ord.eq count capacity))
      (ord.either (ord.lt (o.add count count) slots) (ord.eq (o.add count count) slots)))

theorem crossing_budget_spec (count capacity slots : Int) :
    crossingBudget ops intOrder 0 count capacity slots = true ↔
      0 < count ∧ count ≤ capacity ∧ 2 * count ≤ slots := by
  simp [crossingBudget, ops, intOrder]
  omega

-- On a directed axis, total is the length traversed opposite the gap.
-- A missing edge must have positive length (unlike a missing chart part).
def closedRun {A B} (o : Order A B) (zero one total known missing : A) :=
  o.both (balanced o zero one total known missing)
    (o.either (o.eq missing zero) (o.lt known total))

theorem closed_run_spec (total known missing : Int) :
    closedRun intOrder 0 1 total known missing = true ↔
      0 < total ∧ ((missing = 0 ∧ known = total) ∨ (missing = 1 ∧
        ∃ r : Int, 0 < r ∧ known + r = total ∧ ∀ x : Int, known + x = total → x = r)) := by
  have rest : (∃ r : Int, 0 < r ∧ known + r = total ∧ ∀ x : Int, known + x = total → x = r)
      ↔ known < total := by
    constructor
    · rintro ⟨r, hr, he, _⟩
      omega
    · intro h
      exact ⟨total-known, by omega, by omega, by intros; omega⟩
  rw [rest]
  simp [closedRun, balanced, intOrder]
  omega

-- Adjacent sides of a rectilinear boundary change axes. Opposite
-- directions on the same axis would retrace an edge.
def axisTurn {A B} (o : Order A B) (a b : A) := o.either (o.lt a b) (o.lt b a)

theorem axis_turn_spec (a b : Int) :
    axisTurn intOrder a b = true ↔ a ≠ b := by
  simp [axisTurn, intOrder]
  omega

-- Each axis-aligned segment is exactly its closed bounding box.
-- Strict separation on either axis excludes touches as well as crossings.
def boxGap {A B} (o : Order A B) (l r t b x y u v : A) :=
  o.either (o.either (o.lt r x) (o.lt y l)) (o.either (o.lt b u) (o.lt v t))

theorem box_gap_spec (l r t b x y u v : Int)
    (lr : l ≤ r) (tb : t ≤ b) (xy : x ≤ y) (uv : u ≤ v) :
    boxGap intOrder l r t b x y u v = true ↔
      ¬ ∃ i j : Int, (l ≤ i ∧ i ≤ r ∧ t ≤ j ∧ j ≤ b) ∧
                      (x ≤ i ∧ i ≤ y ∧ u ≤ j ∧ j ≤ v) := by
  simp only [boxGap, intOrder, Bool.or_eq_true, decide_eq_true_eq]
  constructor
  · rintro h ⟨i, j, hi, hj⟩
    omega
  · intro h
    apply Classical.byContradiction
    intro bad
    exact h ⟨max l x, max t u, by omega⟩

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

-- Read-only warnings for the current view. A font below eight CSS pixels
-- or more than one third mutual line coverage is a reason to inspect.
-- The browser measures the two ratios independently of board placement.
def smallText {A B} (o : Order A B) (mul : A → A → A) (lit : Nat → A) (px scale : A) :=
  o.lt px (mul (lit 8) scale)

def crowdedLines {A B} (o : Order A B) (mul : A → A → A) (lit : Nat → A) (covered span : A) :=
  o.lt span (mul (lit 3) covered)

theorem readable_metrics (px scale covered span : Int) :
    (smallText intOrder (· * ·) Int.ofNat px scale = false ∧
     crowdedLines intOrder (· * ·) Int.ofNat covered span = false) ↔
    8 * scale ≤ px ∧ 3 * covered ≤ span := by
  simp [smallText, crowdedLines, intOrder]

-- Fit row boxes between the first and last centres. With positive height,
-- the integer pitch leaves at least gap units between every adjacent pair.
def rowHeight {A} (smaller divide sub : A → A → A) (span intervals gap preferred : A) :=
  smaller preferred (sub (divide span intervals) gap)

theorem row_height_spec (span intervals gap preferred height : Nat)
    (steps : 0 < intervals) (visible : 0 < height) :
    height ≤ rowHeight min (· / ·) (· - ·) span intervals gap preferred ↔
    height ≤ preferred ∧ (height + gap) * intervals ≤ span := by
  have space : height ≤ span / intervals - gap ↔ height + gap ≤ span / intervals := by omega
  rw [rowHeight, Nat.le_min, space, Nat.le_div_iff_mul_le steps]

-- Expand the centre span only when the preferred insets would crowd rows.
def rowSpan {A} (smaller larger mul : A → A → A) (preferred available pitch intervals : A) :=
  smaller available (larger preferred (mul pitch intervals))

theorem row_capacity (preferred available intervals gap box caption : Nat)
    (steps : 0 < intervals) (visible : 0 < caption) (fits : caption ≤ box) :
    let span := rowSpan min max (· * ·) preferred available (caption + gap) intervals
    caption ≤ rowHeight min (· / ·) (· - ·) span intervals gap box ↔
      (caption + gap) * intervals ≤ available := by
  simp [row_height_spec _ _ _ _ _ steps visible, fits, rowSpan, Nat.le_min]
  exact fun _ => Nat.le_max_right _ _

-- In the 400-unit study square the outer centres can move from 32 to 24
-- units inside the frame (half a 36-unit text cell plus six units of space).
-- Compact straight links reserve a 10-unit head and four units at each end.
def pathSpan : Nat := 400 - 2 * 32
def availableSpan : Nat := 400 - 2 * 24
def captionHeight : Nat := 32
def linkClearance : Nat := 2 * 4 + 10
def preferredHeight : Nat := 42

def constraintJS : String :=
  let o := Ops.mk (bin "+") (bin "-") (bin "*")
  let ord := Order.mk (bin "<") (bin "===") (bin "||") (bin "&&")
  "// Generated by python -B -m src.lean write from Geometry and Shadow.\n" ++
  "export const affine=(x,v,t)=>" ++ affine o "x" "v" "t" ++ ";\n" ++
  "export const between=(s,b,r)=>" ++ between ord "s" "b" "r" ++ ";\n" ++
  "export const onScreen=(lo,hi,x)=>" ++ contains ord "lo" "hi" "true" "true" "x" ++ ";\n" ++
  "export const descends=(y,v)=>" ++ descends ord "y" "v" ++ ";\n"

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
-- One entry per ordered outcome. Repeated totals are distinct events in
-- this list, even for identically distributed, independent draws.
def jointLimit := 4096
def sumDrawLimit := 4

def sumTests {A B} (o : TestOps A B) (x t : A) : List (String × B) :=
  [("equal", o.eq x t), ("below", o.lt x t), ("above", o.lt t x),
   ("atMost", o.le x t), ("atLeast", o.le t x)]

def addRows (xs ys : List Nat) :=
  xs.flatMap fun x => ys.map fun y => x + y

def totals : List (Nat × Nat) → List Nat
  | [] => [0]
  | (lo,hi)::more => addRows (List.range' lo (hi + 1 - lo)) (totals more)

def spaceSize (bounds : List (Nat × Nat)) :=
  bounds.foldr (fun b n => (b.2 + 1 - b.1) * n) 1

theorem addRows_length (xs ys : List Nat) :
    (addRows xs ys).length = xs.length * ys.length := by
  induction xs with
  | nil => simp [addRows]
  | cons x xs ih =>
    change (ys.map (fun y => x + y) ++ addRows xs ys).length = _
    simp only [List.length_append, List.length_map, ih, List.length_cons, Nat.succ_mul]
    omega

theorem totals_size (bounds : List (Nat × Nat)) :
    (totals bounds).length = spaceSize bounds := by
  induction bounds with
  | nil => rfl
  | cons b more ih =>
    rcases b with ⟨lo,hi⟩
    rw [totals, addRows_length, List.length_range', ih]
    rfl

-- Partition by the first label without losing multiplicity in the tail.
def sumRows (xs ys : List Nat) (p : Nat → Bool) :=
  xs.map fun x => ys.countP (fun y => p (x + y))

theorem sumRows_count (xs ys : List Nat) (p : Nat → Bool) :
    (sumRows xs ys p).sum = (addRows xs ys).countP p := by
  induction xs with
  | nil => simp [sumRows, addRows]
  | cons x xs ih =>
    change ((ys.countP (fun y => p (x + y))) :: sumRows xs ys p).sum =
      (ys.map (fun y => x + y) ++ addRows xs ys).countP p
    rw [List.sum_cons, ih, List.countP_append, List.countP_map]
    rfl

def sumCounts (lo hi : Nat) (more : List (Nat × Nat)) (p : Nat → Bool) :=
  let rows := sumRows (List.range' lo (hi + 1 - lo)) (totals more) p
  [rows.sum, spaceSize ((lo,hi)::more)] ++ rows

theorem sumCounts_correct (lo hi : Nat) (more : List (Nat × Nat)) (p : Nat → Bool) :
    let outcomes := totals ((lo,hi)::more)
    (sumCounts lo hi more p).take 2 =
      [(outcomes.filter p).length, outcomes.length] := by
  simp only [sumCounts, sumRows_count, List.countP_eq_length_filter, totals_size]
  rfl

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

-- Each item has a nonnegative mass. Removing an item reduces both
-- its group's mass and the total by the mass of that particular item.
def weightedStep {A} (o : Ops A) (total size weight seen remove : A) :=
  let remaining := o.sub size (o.mul remove seen)
  (o.mul remaining weight, o.sub total (o.mul remove weight))

theorem weighted_replacement (total size weight seen : R) :
    weightedStep ops total size weight seen 0 = (size * weight, total) := by
  apply Prod.ext <;> simp only [weightedStep, ops] <;> grind

theorem weighted_removal (rest size weight seen : R) :
    let mass := (size - seen) * weight
    let step := weightedStep ops (rest + mass) size weight seen 1
    step.1 = mass ∧ step.2 = rest + (size - (seen + 1)) * weight := by
  simp only [weightedStep, ops]
  grind

-- A common positive scale cancels. Normalization is defined only when
-- the two totals have inverses, including a zero-mass selected group.
theorem weighted_scale (mass total scale inv scaledInv : R)
    (h : total * inv = 1) (hs : total * scale * scaledInv = 1) :
    mass * scale * scaledInv = mass * inv := by
  calc
    _ = mass * scale * scaledInv * (total * inv) := by rw [h]; grind
    _ = mass * inv * (total * scale * scaledInv) := by grind
    _ = _ := by rw [hs]; grind

-- Inserting the next group in each position generates all the orders.
-- Repeated IDs do not make distinct events. OneOf denotes a single draw.
def insertPositions (x : Nat) : List Nat → List (List Nat)
  | [] => [[x]]
  | y::ys => (x::y::ys) :: (insertPositions x ys).map (y :: ·)

theorem insert_preserves (x : Nat) (xs ys : List Nat)
    (h : ys ∈ insertPositions x xs) : ys.Perm (x :: xs) := by
  induction xs generalizing ys with
  | nil => simp [insertPositions] at h; subst ys; exact .refl _
  | cons k ks ih =>
    simp only [insertPositions, List.mem_cons, List.mem_map] at h
    rcases h with eq | ⟨tail, ht, eq⟩
    · subst ys; exact .refl _
    · subst ys; exact (List.Perm.cons k (ih tail ht)).trans (.swap x k ks)

def allOrders : List Nat → List (List Nat)
  | [] => [[]]
  | x::xs => (allOrders xs).flatMap (insertPositions x)

def drawOrders (mode : String) (ids : List Nat) : List (List Nat) :=
  if mode == "oneOf" then ids.map (fun i => [i])
  else if mode == "any" then (allOrders ids).eraseDups
  else [ids]

theorem order_preserves (ids path : List Nat) (h : path ∈ allOrders ids) :
    path.Perm ids := by
  induction ids generalizing path with
  | nil => simp [allOrders] at h; subst path; exact .refl _
  | cons k ks ih =>
    rw [allOrders, List.mem_flatMap] at h
    obtain ⟨tail, ht, hp⟩ := h
    exact (insert_preserves k tail path hp).trans (.cons k (ih tail ht))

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
def sampleQueries := ["ascending","descending","minimum","maximum","sum","mean","median","mode","range"]
def spanQueries := ["initialValue","finalValue","netChange","averageRate"]
def intervalQueries := ["rates","decreaseRates","area","distance"] ++ spanQueries

-- Each mode is a repeated value of maximal multiplicity. Keep occurrences
-- here so both renderers can show the common frequency without recounting.
def modes {A} [BEq A] (xs : List A) :=
  xs.filter fun x => decide (1 < xs.count x) && xs.all fun y => decide (xs.count y ≤ xs.count x)

theorem modes_spec {A} [BEq A] (xs : List A) (x : A) :
    x ∈ modes xs ↔ x ∈ xs ∧ 1 < xs.count x ∧ ∀ y ∈ xs, xs.count y ≤ xs.count x := by
  simp [modes]

def drawPython : String :=
  let o : TestOps String String :=
    ⟨bin "==", bin "<", bin "<=", bin "and", bin "or", bin "*", bin "%",
      fun a b => bin "**" a ("min(" ++ b ++ ", DIGIT_LIMIT)")⟩
  let bounds := testBounds o "1" "10" "LABEL_LIMIT" "DIGIT_LIMIT" "a" "b"
  let tests := numberTests o "1" "10" "x" "a" "b"
  let modes := drawModes o "0" "1" "hits" "total"
  let sums := sumTests o "x" "target"
  let choices := fun (items : List (String × String)) =>
    String.join (items.map fun (key, test) =>
      "    if kind == '" ++ key ++ "':\n        return " ++ test ++ "\n") ++
    "    raise ValueError('Unknown draw rule.')\n\n\n"
  "LABEL_LIMIT = " ++ toString labelLimit ++ "\n" ++
  "POPULATION_LIMIT = " ++ toString populationLimit ++ "\n" ++
  "PREDICATE_LIMIT = " ++ toString predicateLimit ++ "\n" ++
  "DIGIT_LIMIT = " ++ toString digitLimit ++ "\n" ++
  "DRAW_MODES = " ++ (Lean.toJson (modes.map Prod.fst)).compress ++ "\n\n\n" ++
  "JOINT_LIMIT = " ++ toString jointLimit ++ "\n" ++
  "SUM_DRAW_LIMIT = " ++ toString sumDrawLimit ++ "\n" ++
  "SUM_COMPARISONS = " ++ (Lean.toJson (sums.map Prod.fst)).compress ++ "\n\n\n" ++
  "def _sum_matches(kind, x, target):\n" ++ choices sums ++
  "def sum_counts(draws, kind, target):\n" ++
  "    tail = [0]\n" ++
  "    for lo, hi in reversed(draws[1:]):\n" ++
  "        tail = [x + y for x in range(lo, hi + 1) for y in tail]\n" ++
  "    lo, hi = draws[0]\n" ++
  "    rows = [sum(_sum_matches(kind, x + y, target) for y in tail) for x in range(lo, hi + 1)]\n" ++
  "    return [sum(rows), len(rows) * len(tail), *rows]\n\n\n" ++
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
  let (w,h,area) := inset o "w" "h" "d"
  let (sectorArc,sectorArea) := sectorFactors o "radius" "share"
  let (left,mid,right) := sections o "narrow" "wide" "left" "half_height"
  let factors := fun (rows : List (String × String × Nat)) => rows.map fun (name, family, factor) =>
    "    \"" ++ name ++ "\": (\"" ++ family ++ "\", " ++ toString factor ++ "),"
  let (u,v) := point o "x" "h" "p" "q" "t"
  let (along,side) := project o "a" "b" "x" "y"
  let (nx,ny,den) := unitNormal o "1" "t"
  let call := fun f x y => f ++ "(" ++ x ++ ", " ++ y ++ ")"
  let (lo,hi,size) := shared (call "max") (call "min") o.sub "0" "a" "b" "c" "d"
  let span := rowSpan (call "min") (call "max") o.mul (toString pathSpan) (toString availableSpan)
    (toString (captionHeight + linkClearance)) "intervals"
  let height := rowHeight (call "min") (bin "//") o.sub "span" "intervals"
    (toString linkClearance) (toString preferredHeight)
  let (avg,midpoint,spread) := sampleResults o (bin "/") "2" "n" "total"
    "ordered[0]" "ordered[-1]" "ordered[(n-1)//2]" "ordered[n//2]"
  let (rate,integral,distance) := intervalResults o (bin "/") (fun a => "abs(" ++ a ++ ")")
    (fun sign yes no => "(" ++ yes () ++ " if " ++ sign ++ " < 0 else " ++ no ++ ")")
    "2" "x" "y" "u" "v"
  let (nextX,nextY) := rateEndpoint o "x" "y" "duration" "rate"
  let (firstY,lastY,deltaY) := spanValues o "first" "last"
  let (mass,rest) := weightedStep o "total" "size" "weight" "seen" "remove"
  let (drawNum,drawDen) := drawWeight o "1" "total" "group" "drawn" "seen" "remove" "permute"
  "# Generated by src/lean/Geometry.lean. Run python -B -m src.lean write after editing.\n\n\n" ++
  "UNITS = {\n" ++ String.intercalate "\n" (factors units) ++ "\n}\n\n\n" ++
  "WORKSHEET_SCALES = {\n" ++ String.intercalate "\n" (factors worksheetScales) ++ "\n}\n\n\n" ++
  "MEASURE_SPELLINGS = {\n" ++ String.intercalate "\n" (measureSpellings.map fun (name, symbol) =>
    "    \"" ++ name ++ "\": \"" ++ symbol ++ "\",") ++ "\n}\n\n\n" ++
  "WORKSHEET_BASES = {\n" ++ String.intercalate "\n" (worksheetBases.map fun (name, powers) =>
    "    \"" ++ name ++ "\": " ++ (Lean.toJson powers).compress ++ ",") ++ "\n}\n\n\n" ++
  "AXIS_COUNTS = " ++ (Lean.toJson axisCounts).compress ++ "\n" ++
  "AXIS_TICK = \"" ++ affine o "lo" "step" "i" ++ "\"\n" ++
  "SAMPLE_LIMIT = " ++ toString sampleLimit ++ "\n" ++
  "SAMPLE_QUERIES = " ++ (Lean.toJson sampleQueries).compress ++ "\n" ++
  "DISTANCE_AXES = " ++ (Lean.toJson (distanceAxes worksheetScales)).compress ++ "\n" ++
  "SPAN_QUERIES = " ++ (Lean.toJson spanQueries).compress ++ "\n" ++
  "INTERVAL_QUERIES = " ++ (Lean.toJson intervalQueries).compress ++ "\n\n\n" ++
  "def sample(values):\n    ordered = sorted(values)\n    total = sum(values)\n    n = len(values)\n" ++
  "    return ordered, total, " ++ avg ++ ", " ++ midpoint ++ ", " ++ spread ++ "\n\n\n" ++
  "def rate_endpoint(x, y, duration, rate):\n    return " ++ nextX ++ ", " ++ nextY ++ "\n\n\n" ++
  "def span_values(first, last):\n    return " ++ firstY ++ ", " ++ lastY ++ ", " ++ deltaY ++ "\n\n\n" ++
  "def interval(x, y, u, v):\n    return " ++ rate ++ ", " ++ integral ++ ", " ++ distance ++ "\n\n\n" ++
  drawPython ++
  "def weighted_step(total, size, weight, seen, remove):\n    return " ++ mass ++ ", " ++ rest ++ "\n\n\n" ++
  "def draw_orders(mode, ids):\n    from itertools import permutations\n" ++
  "    if mode == 'oneOf':\n        return [[i] for i in ids]\n" ++
  "    if mode == 'any':\n        return list(map(list, dict.fromkeys(permutations(ids))))\n" ++
  "    return [ids]\n\n\n" ++
  "def draw_weight(total, group, drawn, seen, remove, permute):\n    return " ++ drawNum ++ ", " ++ drawDen ++ "\n\n\n" ++
  "def modes(values):\n    return [x for x in values if values.count(x) > 1 and\n" ++
  "            all(values.count(y) <= values.count(x) for y in values)]\n\n\n" ++
  "def above_root(d, gap):\n    return " ++ aboveRoot o ord "0" "d" "gap" ++ "\n\n\n" ++
  "def root_floor(n, d, k):\n    return " ++ rootFloor o ord "0" "1" "n" "d" "k" ++ "\n\n\n" ++
  "def nearest_magnitude(n, d, k):\n    return " ++ nearestMagnitude o ord "0" "n" "d" "k" ++ "\n\n\n" ++
  "def unit_scale(x, p, y, q):\n    return " ++ unitScale o ord "0" "x" "p" "y" "q" ++ "\n\n\n" ++
  "def small_text(pixels):\n    return " ++ smallText ord o.mul toString "pixels" "1" ++ "\n\n\n" ++
  "def spans_apart(l, r, a, b, gap):\n    return " ++
    spansApart o ord "l" "r" "a" "b" "gap" ++ "\n\n\n" ++
  "def crowded_lines(overlap):\n    return " ++ crowdedLines ord o.mul toString "overlap" "1" ++ "\n\n\n" ++
  "def path_rows(intervals):\n    span = " ++ span ++ "\n    height = " ++ height ++ "\n" ++
  "    return (span, height) if height >= " ++ toString captionHeight ++ " else None\n\n\n" ++
  "BAR_OPERANDS = {\n" ++ String.intercalate "\n" pairs ++ "\n}\n\n\n" ++
  "BAR_CHECKS = {\n" ++ String.intercalate "\n" checks ++ "\n}\n\n\n" ++
  "GRID_LIMIT = " ++ toString gridLimit ++ "\n" ++
  "SKETCH_RADIUS_MIN = " ++ toString sketchRadiusMin ++ "\n" ++
  "SKETCH_HEIGHT = " ++ toString sketchHeight ++ "\n" ++
  "DOT_LIMIT = " ++ toString dotLimit ++ "\n\n\n" ++
  "def dot_capacity(total):\n    return " ++ dotCapacity ord "DOT_LIMIT" "total" ++ "\n\n\n" ++
  "def counted_grid(rows, cols, total):\n    return " ++
    countedGrid o ord (fun n => ord.eq n ("int(" ++ n ++ ")"))
      "0" "GRID_LIMIT" "rows" "cols" "total" ++ "\n\n\n" ++
  "def percent_change(start, finish):\n    return (" ++
    percentNumerator o "100" "start" "finish" ++ " / start if " ++ positive ++
    " else 'undefined' if " ++ zero ++ " else None)\n\n\n" ++
  "def slope_change(dx, dy, ux, uy):\n    return " ++
    slopeChange o ord "dx" "dy" "ux" "uy" ++ "\n\n\n" ++
  "def crossing_budget(count, capacity, slots):\n    return " ++
    crossingBudget o ord "0" "count" "capacity" "slots" ++ "\n\n\n" ++
  "def closed_run(total, known, missing):\n    return " ++
    closedRun ord "0" "1" "total" "known" "missing" ++ "\n\n\n" ++
  "def axis_turn(a, b):\n    return " ++ axisTurn ord "a" "b" ++ "\n\n\n" ++
  "def box_gap(l, r, t, b, x, y, u, v):\n    return " ++
    boxGap ord "l" "r" "t" "b" "x" "y" "u" "v" ++ "\n\n\n" ++
  "def line_mark(a, b, c, x, y):\n    return " ++
    lineMark o ord "0" "a" "b" "c" "x" "y" ++ "\n\n\n" ++
  "def directed_step(x, y, dx, dy, u, v):\n    return " ++
    directedStep o ord "0" "x" "y" "dx" "dy" "u" "v" ++ "\n\n\n" ++
  "def reflected_ray(t, n, u, v):\n    return " ++
    reflectedRay o ord "0" "t" "n" "u" "v" ++ "\n\n\n" ++
  "def axis_cut(k, c, t, other):\n    return " ++ axisCut o ord "0" "k" "c" "t" "other" ++
  "\n\n\ndef same_line(a, b, c, d, e, f):\n    return " ++
    sameLine o ord "0" "a" "b" "c" "d" "e" "f" ++ "\n\n\n" ++
  "def motion_prefix(start, rate, finish, cut, y):\n    return " ++
    motionPrefix o ord "0" "start" "rate" "finish" "cut" "y" ++ "\n\n\n" ++
  "def affine(x, v, t):\n    return " ++ affine o "x" "v" "t" ++
  "\n\n\ndef sector_factors(radius, share):\n    return " ++ sectorArc ++ ", " ++ sectorArea ++
  "\n\n\ndef sections(narrow, wide, left, half_height):\n    return " ++ left ++ ", " ++ mid ++ ", " ++ right ++
  "\n\n\ndef aligned(a, b, p, q):\n    return " ++ aligned ord "a" "b" "p" "q" ++
  "\n\n\ndef between(s, b, r):\n    return " ++ between ord "s" "b" "r" ++
  "\n\n\ndef hanging(x, y, u, v, a, b, c, d):\n    return " ++
    hanging ord "x" "y" "u" "v" "a" "b" "c" "d" ++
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
  "\n\n\ndef residual(b, c, m, k):\n    return " ++
    (residual o "b" "c" "m" "k").1 ++ ", " ++ (residual o "b" "c" "m" "k").2 ++
  "\n\n\ndef open_join(a, b, hi, lo):\n    return " ++
    openJoin ord (fun x => "(not " ++ x ++ ")") "a" "b" "hi" "lo" ++
  "\n\n\ndef endpoint_gap(left, right, span, width, gap):\n    return " ++
    endpointGap o ord "left" "right" "span" "width" "gap" ++
  "\n\n\ndef contains(lo, hi, left, right, x):\n    return " ++
  contains ord "lo" "hi" "left" "right" "x" ++ "\n"

end Geometry
