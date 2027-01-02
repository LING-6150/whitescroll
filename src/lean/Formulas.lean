import Lean.Data.Json
import Std.Internal.Rat

/- A closed language for small exact worksheets. Only trusted Lean declarations
   construct expressions. A request contains an ID and numerical operands.
   Every accepted reading denotes factor * sqrt(radicand) with a nonnegative
   rational radicand. Guards use polynomials, so no guard requires division. -/
namespace Formulas
open Lean Std.Internal

inductive Poly where
  | slot (i : Nat)
  | num (n : Nat)
  | add (x y : Poly)
  | sub (x y : Poly)
  | mul (x y : Poly)
  deriving DecidableEq, Inhabited

instance : Add Poly := ⟨.add⟩
instance : Sub Poly := ⟨.sub⟩
instance : Mul Poly := ⟨.mul⟩
instance (n : Nat) : OfNat Poly n := ⟨.num n⟩

def Poly.eval (xs : List Rat) : Poly → Rat
  | .slot i => xs[i]?.getD 0
  | .num n => mkRat n 1
  | .add x y => x.eval xs + y.eval xs
  | .sub x y => x.eval xs - y.eval xs
  | .mul x y => x.eval xs * y.eval xs

def Poly.slots : Poly → List Nat
  | .slot i => [i]
  | .num _ => []
  | .add x y | .sub x y | .mul x y => x.slots ++ y.slots

inductive Check where
  | lt (x y : Poly)
  | le (x y : Poly)
  | eq (x y : Poly)
  | ne (x y : Poly)
  | whole (x : Poly)
  deriving DecidableEq

def Check.holds (xs : List Rat) : Check → Bool
  | .lt x y => Rat.lt (x.eval xs) (y.eval xs)
  | .le x y => !Rat.lt (y.eval xs) (x.eval xs)
  | .eq x y => x.eval xs == y.eval xs
  | .ne x y => x.eval xs != y.eval xs
  | .whole x => (x.eval xs).den == 1

-- The same strict inequalities apply to every nondegenerate triangle,
-- irrespective of which side is opposite a requested angle.
def triangleChecks (a b c : Poly) : List Check :=
  [.lt a (b+c), .lt b (a+c), .lt c (a+b)]

theorem triangle_checks_spec (xs : List Rat) (a b c : Poly) :
    (triangleChecks a b c).all (Check.holds xs) = true ↔
      Rat.lt (a.eval xs) (b.eval xs + c.eval xs) = true ∧
      Rat.lt (b.eval xs) (a.eval xs + c.eval xs) = true ∧
      Rat.lt (c.eval xs) (a.eval xs + b.eval xs) = true := by
  simp [triangleChecks, Check.holds, HAdd.hAdd, Add.add, Poly.eval, and_assoc]

inductive Domain where
  | signed | positive | nonnegative | count | index | probability | beta
  deriving Repr

structure Input where
  name : String
  symbol : String
  unit : String
  domain : Domain := .signed

-- Shared operand slots and constructors for exact and numerical worksheets.
namespace Declarations

def a := Poly.slot 0
def b := Poly.slot 1
def c := Poly.slot 2
def d := Poly.slot 3
def e := Poly.slot 4
def f := Poly.slot 5

def val (key symbol : String) (unit := "") : Input := ⟨key, symbol, unit, .signed⟩
def pos (key symbol : String) (unit := "") : Input := ⟨key, symbol, unit, .positive⟩
def nn (key symbol : String) (unit := "") : Input := ⟨key, symbol, unit, .nonnegative⟩
def count (key symbol : String) : Input := ⟨key, symbol, "", .count⟩
def index (key symbol : String) : Input := ⟨key, symbol, "", .index⟩
def prob (key symbol : String) : Input := ⟨key, symbol, "", .probability⟩
def beta (key symbol : String) : Input := ⟨key, symbol, "", .beta⟩

def sq {A : Type} [Mul A] (x : A) := x*x

end Declarations

def Domain.checks (x : Poly) : Domain → List Check
  | .signed => []
  | .positive => [.lt 0 x]
  | .nonnegative => [.le 0 x]
  | .count => [.whole x, .le 0 x]
  | .index => [.whole x, .lt 0 x]
  | .probability => [.le 0 x, .le x 1]
  | .beta => [.lt (0-1) x, .lt x 1]

structure Reading where
  symbol : String
  unit : String
  numerator : Poly
  divisor : Poly := 1
  root : Poly := 1
  rootDivisor : Poly := 1

def out (symbol unit : String) (n : Poly) (d : Poly := 1) : Reading :=
  ⟨symbol, unit, n, d, 1, 1⟩

def radical (symbol unit : String) (factor n : Poly) (d : Poly := 1) : Reading :=
  ⟨symbol, unit, factor, 1, n, d⟩

def Reading.checks (r : Reading) : List Check :=
  (if r.divisor == 1 then [] else [Check.ne r.divisor 0]) ++
  (if r.root == 1 then [] else [Check.le 0 r.root]) ++
  (if r.rootDivisor == 1 then [] else [Check.lt 0 r.rootDivisor])

def Reading.value (xs : List Rat) (r : Reading) : Rat × Rat :=
  (r.numerator.eval xs / r.divisor.eval xs, r.root.eval xs / r.rootDivisor.eval xs)

structure Law where
  name : String
  description : String
  inputs : List Input
  outputs : List Reading
  assumptions : List Check
  lengths : List String
  powers : List Nat

def law (name description : String) (inputs : List Input) (outputs : List Reading)
    (assumptions : List Check := []) (lengths : List String := []) (powers : List Nat := []) : Law :=
  ⟨name, description, inputs, outputs, assumptions, lengths, powers⟩

-- A numerical kernel and an exact expression can share input predicates
-- without treating a floating-point evaluation as a rational identity.
structure Contract where
  name : String
  inputs : List Input
  checks : List Check
  -- A homogeneous geometry formula can use a shared, caller-supplied
  -- length unit. Output exponents follow the declared worksheet order.
  lengths : List String
  powers : List Nat

def contract (name : String) (inputs : List Input) (conditions : List Check := [])
    (lengths : List String := []) (powers : List Nat := []) : Contract :=
  ⟨name, inputs, ((inputs.zipIdx.flatMap fun (p,i) => p.domain.checks (.slot i)) ++
    conditions).eraseDups, lengths, powers⟩

def Law.contract (l : Law) :=
  Formulas.contract l.name l.inputs (l.assumptions ++ l.outputs.flatMap Reading.checks) l.lengths l.powers

def Law.checks (l : Law) := l.contract.checks

def Contract.accepts (c : Contract) (xs : List Rat) : Bool :=
  xs.length == c.inputs.length && c.checks.all (Check.holds xs)

theorem Contract.accepts_iff (c : Contract) (xs : List Rat) :
    c.accepts xs = true ↔ xs.length = c.inputs.length ∧
      ∀ g ∈ c.checks, g.holds xs = true := by
  simp [Contract.accepts]

-- Rejections are ordinary domain results. Malformed requests and worker
-- failures use the separate protocol error path.
def Law.run (l : Law) (xs : List Rat) : Option (List (Rat × Rat)) :=
  if l.contract.accepts xs then
    some (l.outputs.map (Reading.value xs))
  else none

theorem accepted_iff (l : Law) (xs : List Rat) (ys : List (Rat × Rat)) :
    l.run xs = some ys ↔ xs.length = l.inputs.length ∧
    (∀ g ∈ l.checks, g.holds xs = true) ∧ l.outputs.map (Reading.value xs) = ys := by
  simp [Law.run, Contract.accepts_iff, Law.checks, Law.contract, Formulas.contract, and_assoc]

theorem valid_division (r : Reading) (xs : List Rat)
    (h : ∀ g ∈ r.checks, g.holds xs = true) :
    (r.divisor.eval xs != 0) = true ∧ Rat.lt (r.root.eval xs) 0 = false ∧
    Rat.lt 0 (r.rootDivisor.eval xs) = true := by
  unfold Reading.checks at h
  refine ⟨?_, ?_, ?_⟩
  · by_cases e : r.divisor = 1
    · rw [e]; rfl
    · exact h (.ne r.divisor 0) (by simp [e])
  · by_cases e : r.root = 1
    · rw [e]; rfl
    · have ok := h (.le 0 r.root) (by simp [e])
      exact (Bool.not_eq_true' _).mp ok
  · by_cases e : r.rootDivisor = 1
    · rw [e]; rfl
    · exact h (.lt 0 r.rootDivisor) (by simp [e])

abbrev Database := List (String × List Law)

def Check.slots : Check → List Nat
  | .whole x => x.slots
  | .lt x y | .le x y | .eq x y | .ne x y => x.slots ++ y.slots

-- The public worksheet format allows eight inputs. Three outputs fit its
-- bounded board and comparison steps. Reject bad declarations at generation.
def Contract.validInputs (c : Contract) : Bool :=
  let names := c.inputs.map Input.name
  names.length > 0 && names.length ≤ 8 && names.eraseDups == names &&
    (c.checks.flatMap Check.slots).all (· < names.length)

def validOutputCount (n : Nat) : Bool := 0 < n && n ≤ 3

def Contract.validateLengths (c : Contract) (outputs : Nat) : Except String Unit := do
  unless c.lengths.eraseDups == c.lengths && c.lengths.isEmpty == c.powers.isEmpty &&
      (c.powers.isEmpty || c.powers.length == outputs) &&
      c.lengths.all (fun key => c.inputs.any (fun i => i.name == key && i.unit == "")) &&
      c.powers.all (· ≤ 2) do throw ("Invalid shared length scale " ++ c.name)

def validate (db : Database) : Except String Unit := do
  let laws := db.flatMap Prod.snd
  unless (laws.map Law.name).eraseDups.length == laws.length do throw "Duplicate law"
  for l in laws do
    let c := l.contract
    let symbols := l.inputs.map Input.symbol
    let refs := l.outputs.flatMap fun r =>
      r.numerator.slots ++ r.divisor.slots ++ r.root.slots ++ r.rootDivisor.slots
    c.validateLengths l.outputs.length
    unless c.validInputs && validOutputCount l.outputs.length && symbols.eraseDups == symbols &&
        refs.all (· < l.inputs.length) && (List.range l.inputs.length).all refs.contains do
      throw ("Invalid library declaration " ++ l.name)

-- Render only specification-owned identifiers. In Python every literal is a
-- Fraction so even a constant numerator and denominator divide exactly.
def quoteText (s : String) := (toJson s).compress

def parens (wrap : Bool) (s : String) := if wrap then "(" ++ s ++ ")" else s

def Poly.render (vars : List String) (python : Bool) (prec : Nat := 0) : Poly → String
  | .slot i => vars[i]?.getD "?"
  | .num n => if python then "F(" ++ toString n ++ ")" else toString n
  | .add x y => parens (prec > 0) (x.render vars python 0 ++ "+" ++ y.render vars python 0)
  | .sub x y => parens (prec > 0) (x.render vars python 0 ++ "-" ++ y.render vars python 1)
  | .mul x y =>
    if !python && x == y then x.render vars python 2 ++ "²"
    else parens (prec > 1) (x.render vars python 1 ++ (if python then "*" else "·") ++
      y.render vars python 1)

def Check.render (vars : List String) (python : Bool) (g : Check) : String :=
  let fmt := Poly.render vars python 0
  match g with
  | .lt x y => fmt x ++ " < " ++ fmt y
  | .le x y => fmt x ++ (if python then " <= " else " ≤ ") ++ fmt y
  | .eq x y => fmt x ++ (if python then " == " else " = ") ++ fmt y
  | .ne x y => fmt x ++ (if python then " != " else " ≠ ") ++ fmt y
  | .whole x => fmt x ++ (if python then ".denominator == 1" else " ∈ ℤ")

def Reading.render (vars : List String) (python : Bool) (r : Reading) :=
  let fraction := fun n d : Poly =>
    if d == 1 then n.render vars python 0
    else n.render vars python 1 ++ "/" ++ d.render vars python 2
  let factor := fraction r.numerator r.divisor
  let root := fraction r.root r.rootDivisor
  if python then "(" ++ factor ++ ", " ++ root ++ ")"
  else if root == "1" then factor
  else (if factor == "1" then "" else "(" ++ factor ++ ")·") ++ "√(" ++ root ++ ")"

def Domain.label : Domain → String
  | .signed => "signed"
  | .positive => "positive"
  | .nonnegative => "nonnegative"
  | .count => "count"
  | .index => "index"
  | .probability => "probability"
  | .beta => "beta"

def Contract.metadata (subject : String) (c : Contract) : List (String × Json) :=
  [("subject", toJson subject),
    ("inputs", toJson (c.inputs.map fun p =>
      [p.name, p.symbol, p.unit, p.domain.label])),
    ("checks", toJson (c.checks.map (Check.render (c.inputs.map Input.symbol) false)))] ++
    (if c.lengths.isEmpty then [] else
      [("lengthInputs", toJson c.lengths), ("lengthPowers", toJson c.powers)])

def Law.metadata (subject : String) (l : Law) : Json :=
  let symbols := l.inputs.map Input.symbol
  Json.mkObj (l.contract.metadata subject ++ [
    ("description", toJson l.description),
    ("outputs", toJson (l.outputs.map fun r => [r.symbol, r.unit, r.render symbols false]))])

def Contract.python (c : Contract) : String := Id.run do
  let vars := c.inputs.zipIdx.map fun (_,i) => "v" ++ toString i
  let mut code := "    if op == " ++ quoteText c.name ++ ":\n        " ++
    String.intercalate ", " vars ++ ", = values\n"
  for (g,i) in c.checks.zipIdx do
    code := code ++ "        if not (" ++ g.render vars true ++ "):\n            return " ++ toString i ++ "\n"
  return code

def python (db : Database) : String := Id.run do
  let mut data := "# Generated by src/lean/Library.lean. Run python -B -m src.lean write.\n" ++
    "from fractions import Fraction as F\n\nLIBRARY = {\n"
  let mut code := "def evaluate(op, values):\n"
  for (subject, laws) in db do
    for l in laws do
      let key := quoteText l.name
      data := data ++ "    " ++ key ++ ": " ++ (l.metadata subject).compress ++ ",\n"
      let vars := l.inputs.zipIdx.map fun (_,i) => "v" ++ toString i
      code := code ++ l.contract.python ++ "        return (" ++
        String.intercalate ", " (l.outputs.map (Reading.render vars true)) ++ ",)\n"
  return data ++ "}\n\n\n" ++ code ++ "    raise ValueError('Unknown library operation.')\n"

-- Scale both sides of each polynomial comparison to a common power of
-- 10^12. This preserves exact cancellations in saved decimal worksheets.
def raiseScale (s : String) (degree target : Nat) :=
  if degree == target then s else "(" ++ s ++ "*S**" ++ toString (target-degree) ++ "n)"

def Poly.scaled : Poly → String × Nat
  | .slot i => ("v[" ++ toString i ++ "]", 1)
  | .num n => (toString n ++ "n", 0)
  | .mul x y =>
    let (u,i) := x.scaled
    let (v,j) := y.scaled
    ("(" ++ u ++ "*" ++ v ++ ")", i+j)
  | p@(.add x y) | p@(.sub x y) =>
    let (u,i) := x.scaled
    let (v,j) := y.scaled
    let k := max i j
    ("(" ++ raiseScale u i k ++ (if p == .add x y then "+" else "-") ++
      raiseScale v j k ++ ")", k)

def compareJS (x y : Poly) (op : String) :=
  let (u,i) := x.scaled
  let (v,j) := y.scaled
  raiseScale u i (max i j) ++ op ++ raiseScale v j (max i j)

def Check.js : Check → String
  | .lt x y => compareJS x y "<"
  | .le x y => compareJS x y "<="
  | .eq x y => compareJS x y "==="
  | .ne x y => compareJS x y "!=="
  | .whole x => x.scaled.1 ++ "%S===0n"

def browser (db : List Contract) : String := Id.run do
  let mut code := r#"// @ts-check
// Generated by src/lean/Library.lean. Run python -B -m src.lean write.
const S = 10n ** 12n;

/** @param {number} x */
function decimal(x) {
  if (!Number.isFinite(x) || Math.abs(x) > 1000000) return null;
  const [mantissa, power = '0'] = String(x).split('e');
  const [whole, digits = ''] = mantissa.split('.');
  const shift = 12 + Number(power) - digits.length;
  return shift < 0 ? null : BigInt(whole + digits) * 10n ** BigInt(shift);
}

/** @type {Map<string, [string[], (v: bigint[]) => boolean]>} */
const rules = new Map([
"#
  for l in db do
    let keys := (toJson (l.inputs.map Input.name)).compress
    let tests := String.intercalate " && " (l.checks.map Check.js)
    code := code ++ "  [" ++ quoteText l.name ++ ", [" ++ keys ++ ", v => " ++
      (if tests.isEmpty then "true" else tests) ++ "]],\n"
  return code ++ r#"]);

/** @param {string} op @param {Record<string,number>} args */
export function libraryInputs(op, args) {
  const spec = rules.get(op);
  if (!spec) return undefined;
  const [keys, valid] = spec;
  const values = [];
  for (const key of keys) {
    const q = decimal(args[key]);
    if (q === null) return null;
    values.push(q);
  }
  return Object.keys(args).length === keys.length && valid(values) ? keys : null;
}
"#

end Formulas
