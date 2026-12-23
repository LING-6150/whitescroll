import Lean

/- Directed, nonempty reachability. In particular a vertex cannot witness its
   own return unless there is a real directed cycle. The same formulas emit
   Python for the local renderer. No theorem assumes that a model understands
   a sentence, or that the input graph fully describes its intended meaning. -/
namespace Directed

structure Logic (B : Type) where
  both : B → B → B
  either : B → B → B
  negate : B → B

def truth : Logic Bool := ⟨(· && ·), (· || ·), (!·)⟩

variable {B : Type}

def advance (l : Logic B) (old left right : B) : B :=
  l.either old (l.both left right)

def fork (l : Logic B) (distinct left right : B) : B :=
  l.both distinct (l.both left right)

def choice (l : Logic B) (branches namedLeft namedRight different : B) : B :=
  l.both branches (l.both different (l.both namedLeft namedRight))

def retry (l : Logic B) (guarded returns escapesBack : B) : B :=
  l.both guarded (l.both returns (l.negate escapesBack))

def parallel (l : Logic B) (branches freshEnd left right : B) : B :=
  l.both branches (l.both freshEnd (l.both left right))

def usable (l : Logic B) (edge stopA stopB : B) : B :=
  l.both edge (l.negate (l.either stopA stopB))

def active (l : Logic B) (link starts upstream ends downstream : B) : B :=
  l.both link (l.both (l.either starts upstream) (l.either ends downstream))

abbrev Relation := Nat → Nat → Bool

-- Each step allows one more internal vertex. Endpoints remain unrestricted.
def reach (edge : Relation) : List Nat → Relation
  | [] => edge
  | k :: rest =>
    let r := reach edge rest
    fun a b => advance truth (r a b) (r a k) (r k b)

inductive Walk (edge : Relation) : Nat → Nat → Prop where
  | direct {a b} : edge a b = true → Walk edge a b
  | concat {a k b} : Walk edge a k → Walk edge k b → Walk edge a b

theorem sound {edge : Relation} {ks : List Nat} {a b : Nat}
    (h : reach edge ks a b = true) : Walk edge a b := by
  induction ks generalizing a b with
  | nil => exact .direct h
  | cons k ks ih =>
    simp [reach, advance, truth] at h
    rcases h with old | ⟨left, right⟩
    · exact ih old
    · exact .concat (ih left) (ih right)

theorem retains {edge : Relation} {ks : List Nat} {a b : Nat}
    (h : edge a b = true) : reach edge ks a b = true := by
  induction ks with
  | nil => exact h
  | cons k ks ih => simp [reach, advance, truth, ih]

theorem through {edge : Relation} {ks : List Nat} {a k b : Nat}
    (hk : k ∈ ks) (u : reach edge ks a k = true) (v : reach edge ks k b = true) :
    reach edge ks a b = true := by
  induction ks generalizing a b with
  | nil => simp at hk
  | cons p ks ih =>
    simp only [reach, advance, truth, Bool.or_eq_true, Bool.and_eq_true] at u v ⊢
    rcases List.mem_cons.mp hk with eq | inside
    · subst p
      exact .inr ⟨u.elim id And.left, v.elim id And.right⟩
    rcases u with u | ⟨up, uk⟩ <;> rcases v with v | ⟨vp, vb⟩
    · exact .inl (ih inside u v)
    · exact .inr ⟨ih inside u vp, vb⟩
    · exact .inr ⟨up, ih inside uk v⟩
    · exact .inr ⟨up, vb⟩

theorem Walk.target {edge : Relation} {ks : List Nat} {a b : Nat}
    (h : Walk edge a b) (closed : ∀ x y, edge x y = true → y ∈ ks) : b ∈ ks := by
  induction h with
  | direct step => exact closed _ _ step
  | concat _ _ _ right => exact right

-- For validated endpoints this also justifies *negative* reachability,
-- needed to tell an escape from a second route back into the loop.
theorem exact_reach {edge : Relation} {ks : List Nat} {a b : Nat}
    (closed : ∀ x y, edge x y = true → y ∈ ks) :
    reach edge ks a b = true ↔ Walk edge a b := by
  refine ⟨sound, fun h => ?_⟩
  induction h with
  | direct step => exact retains step
  | concat first _ left right => exact through (first.target closed) left right

-- An arrow is justified by a complete inlet-to-outlet walk using this edge
-- after removing all edges incident to a blocked vertex.
theorem active_spec (e : Relation) (stop : Nat → Bool) (ks : List Nat) (s a b t : Nat)
    (closed : ∀ x y, e x y = true → y ∈ ks) :
    let openEdge := fun x y => usable truth (e x y) (stop x) (stop y)
    let r := reach openEdge ks
    active truth (openEdge a b) (a == s) (r s a) (b == t) (r b t) = true ↔
    e a b = true ∧ stop a = false ∧ stop b = false ∧
    (a = s ∨ Walk openEdge s a) ∧ (b = t ∨ Walk openEdge b t) := by
  intro openEdge r
  have valid : ∀ x y, openEdge x y = true → y ∈ ks := by
    intro x y h
    apply closed x y
    simp [openEdge, usable, truth] at h
    exact h.1
  simp only [r, active, truth, Bool.and_eq_true, Bool.or_eq_true, exact_reach valid]
  simp [openEdge, usable, truth, and_assoc]

-- One and the same decision must have different labelled successors.
-- The first returns to the decision, the other has no such return in r.
theorem retry_spec (e : Relation) (ks : List Nat) (s a b : Nat) (x y : String) :
    let r := reach e ks
    retry truth (choice truth (fork truth (a != b) (e s a) (e s b))
      (x != "") (y != "") (x != y)) (r a s) (r b s) = true ↔
    a ≠ b ∧ e s a = true ∧ e s b = true ∧ x ≠ y ∧ x ≠ "" ∧ y ≠ "" ∧
    r a s = true ∧ r b s = false := by
  simp [retry, choice, fork, truth, and_assoc]

-- The branch-local closures omit the fork and opposite first successor
-- as pivots. A branch cannot claim a merge merely by looping back.
theorem parallel_sound (e : Relation) (left right : List Nat) (s a b t : Nat)
    (h : parallel truth (fork truth (a != b) (e s a) (e s b))
      (t != s && t != a && t != b) (reach e left a t) (reach e right b t) = true) :
    a ≠ b ∧ e s a = true ∧ e s b = true ∧ t ≠ s ∧ Walk e a t ∧ Walk e b t := by
  simp [parallel, fork, truth] at h
  rcases h with ⟨⟨diff, ha, hb⟩, fresh, h1, h2⟩
  exact ⟨diff, ha, hb, fresh.1.1, sound h1, sound h2⟩

-- An exact boundary shared by adjacent pieces may be assigned to at most one.
def compatible (l : Logic B) (touch previousClosed nextClosed : B) : B :=
  l.negate (l.both touch (l.both previousClosed nextClosed))

theorem single_value (touch left right : Bool) :
    compatible truth touch left right = true ↔
    (touch = true → left = true → right = false) := by
  cases touch <;> cases left <;> cases right <;> decide

def py : Logic String :=
  ⟨fun a b => "(" ++ a ++ " and " ++ b ++ ")",
   fun a b => "(" ++ a ++ " or " ++ b ++ ")",
   fun a => "not " ++ a⟩

def python : String :=
  "# Generated by src/DirectedGraph.lean. Edit the specification and run --write.\n\n\n" ++
  "def closure(nodes, edges, exclude=()):\n" ++
  "    \"\"\"Nonempty directed paths with the given internal vertices excluded.\"\"\"\n" ++
  "    r = set(edges)\n" ++
  "    for k in reversed(nodes):\n" ++
  "        if k not in exclude:\n" ++
  "            r = {(a, b) for a in nodes for b in nodes\n" ++
  "                 if " ++ advance py "(a, b) in r" "(a, k) in r" "(k, b) in r" ++ "}\n" ++
  "    return r\n\n\n" ++
  "def fork(edges, s, a, b):\n    return " ++
    fork py "a != b" "(s, a) in edges" "(s, b) in edges" ++ "\n\n\n" ++
  "def choice(edges, s, a, b, x, y):\n    return " ++
    choice py "fork(edges, s, a, b)" "x != ''" "y != ''" "x != y" ++ "\n\n\n" ++
  "def retry(edges, reach, s, a, b, x, y):\n    return " ++
    retry py "choice(edges, s, a, b, x, y)" "(a, s) in reach" "((b, s) in reach)" ++ "\n\n\n" ++
  "def parallel(edges, s, a, b, t, left, right):\n    return " ++
    parallel py "fork(edges, s, a, b)" "t not in (s, a, b)" "(a, t) in left" "(b, t) in right" ++ "\n\n\n" ++
  "def compatible(touch, previous_closed, next_closed):\n    return " ++
    compatible py "touch" "previous_closed" "next_closed" ++ "\n\n\n" ++
  "def usable(edges, blocked, a, b):\n    return " ++
    usable py "(a, b) in edges" "a in blocked" "b in blocked" ++ "\n\n\n" ++
  "def active(usable_edges, reach, s, a, b, t):\n    return " ++
    active py "(a, b) in usable_edges" "a == s" "(s, a) in reach" "b == t" "(b, t) in reach" ++ "\n"

end Directed

def main (args : List String) : IO Unit := do
  let file := "src/graph_rules.py"
  if args == ["--write"] then IO.FS.writeFile file Directed.python
  else if args == ["--check"] then
    if (← IO.FS.readFile file).replace "\r\n" "\n" != Directed.python then
      throw (IO.userError "Run lean --run src/DirectedGraph.lean --write")
  else throw (IO.userError "Expected --write or --check")
