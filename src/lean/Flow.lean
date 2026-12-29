import Intent

/- The language side contains verbatim excerpts. Instructions use opaque IDs.
   Only the binding sees both sides and the independently confirmed aliases. -/
namespace Flow

abbrev Paths := List (List String)
abbrev Names := List (String × String)

structure Reading where
  branches : Paths
  blocked : List String
  placements : List (List String)
  deriving Lean.FromJson

def simple (paths : Paths) : Bool :=
  !paths.isEmpty && decide paths.Nodup &&
    paths.all fun p => decide (2 ≤ p.length ∧ p.Nodup)

def located (source : String) : List String → Bool
  | [valve, neighbor, side] =>
    Intent.quoted source valve && Intent.quoted source neighbor &&
      valve != neighbor && (side == "before" || side == "after")
  | _ => false

-- This is a check on the model's reading, not an interpretation of prose.
def reading (source : String) (r : Reading) : Bool :=
  simple r.branches && (r.branches.flatten ++ r.blocked).all (Intent.quoted source) &&
    decide r.blocked.Nodup && r.placements.all (located source)

theorem reading_evidence {source : String} {r : Reading} (ok : reading source r = true) :
    (∀ s ∈ r.branches.flatten ++ r.blocked, Intent.quoted source s = true) ∧
    ∀ p ∈ r.placements, located source p = true := by
  simp only [reading, Bool.and_eq_true, List.all_eq_true] at ok
  exact ⟨ok.1.1.2, ok.2⟩

-- The caller supplies the typed operation and validates its size and schema.
def instructions (ids : List String) (routes : Paths) (blocked : List String) : Bool :=
  simple routes && decide ("" ∉ ids ∧ ids.Nodup ∧ routes.flatten ⊆ ids ∧
    ids ⊆ routes.flatten ∧ blocked.Nodup ∧ blocked ⊆ ids)

theorem instructions_cover {ids closed : List String} {routes : Paths}
    (ok : instructions ids routes closed = true) :
    (∀ s, s ∈ ids ↔ ∃ p ∈ routes, s ∈ p) ∧ closed.Nodup ∧ closed ⊆ ids := by
  simp only [instructions, Bool.and_eq_true, decide_eq_true_eq] at ok
  obtain ⟨_, _, _, forward, back, unique, known⟩ := ok
  simp only [← List.mem_flatten]
  exact ⟨fun _ => ⟨@back _, @forward _⟩, unique, known⟩

-- The primary table is (literal, ID). Each confirmed (extra, literal) must
-- point directly to a primary stop. An unbound reference maps to the empty
-- string, which is never a valid ID, closed device or edge endpoint.
def vocabulary (source : String) (labels aliases : Names) : Bool :=
  let names := labels.map Prod.fst
  let extras := aliases.map Prod.fst
  decide (names ++ extras).Nodup && names.all (Intent.quoted source) &&
    decide (aliases ⊆ Intent.flowAliases source names extras)

def resolve (labels aliases : Names) (s : String) : String :=
  (labels.lookup ((aliases.lookup s).getD s)).getD ""

def placed (routes : Paths) (key : String → String) : List String → Bool
  | [v, n, side] =>
    let pair := if side == "before" then (key v, key n) else (key n, key v)
    routes.any fun path => (path.zip path.tail).contains pair
  | _ => false

def sameClosed (actual expected : List String) : Bool :=
  decide (actual.Nodup ∧ actual ⊆ expected ∧ expected ⊆ actual)

-- A second, independent state reading can supply missing closures. It may
-- never overwrite a nonempty claim or contradict a declared closed device.
def states (source : String) (key : String → String) (declared claimed : List String)
    (witness : Option (List String)) : Bool :=
  match witness with
  | none => sameClosed (claimed.map key) declared
  | some names =>
    names.all (Intent.quoted source) && sameClosed (names.map key) declared &&
      (claimed.isEmpty || sameClosed (claimed.map key) declared)

def binding (source : String) (r : Reading) (labels aliases : Names)
    (routes : Paths) (blocked : List String) (witness : Option (List String)) : Bool :=
  let ids := labels.map Prod.snd
  let key := resolve labels aliases
  reading source r && instructions ids routes blocked && vocabulary source labels aliases &&
    Intent.flowDiagram ids routes (r.branches.map (List.map key)) &&
    states source key blocked r.blocked witness && r.placements.all (placed routes key)

theorem binding_spec (source : String) (r : Reading) (labels aliases : Names)
    (routes : Paths) (blocked : List String) (witness : Option (List String)) :
    binding source r labels aliases routes blocked witness = true ↔
      reading source r = true ∧ instructions (labels.map Prod.snd) routes blocked = true ∧
      vocabulary source labels aliases = true ∧
      Intent.flowDiagram (labels.map Prod.snd) routes
        (r.branches.map (List.map (resolve labels aliases))) = true ∧
      states source (resolve labels aliases) blocked r.blocked witness = true ∧
      ∀ p ∈ r.placements, placed routes (resolve labels aliases) p = true := by
  simp [binding, List.all_eq_true, and_assoc]

theorem binding_routes {source : String} {r : Reading} {labels aliases : Names}
    {routes : Paths} {blocked : List String} {witness : Option (List String)}
    (ok : binding source r labels aliases routes blocked witness = true) (path : List String) :
    path ∈ routes ↔ ∃ words ∈ r.branches, words.map (resolve labels aliases) = path := by
  have diagram := ((binding_spec ..).mp ok).2.2.2.1
  simpa only [List.mem_map] using ((Intent.flow_diagram_spec ..).mp diagram).2.2.2.2 path

theorem binding_closed {source : String} {r : Reading} {labels aliases : Names}
    {routes : Paths} {blocked : List String} {witness : Option (List String)}
    (ok : binding source r labels aliases routes blocked witness = true) (id : String) :
    id ∈ blocked ↔ ∃ word ∈ witness.getD r.blocked, resolve labels aliases word = id := by
  have h := ((binding_spec ..).mp ok).2.2.2.2.1
  have claim : sameClosed ((witness.getD r.blocked).map (resolve labels aliases)) blocked = true := by
    cases witness with
    | none => exact h
    | some names => exact (Bool.and_eq_true_iff.mp (Bool.and_eq_true_iff.mp h).1).2
  simp only [sameClosed, decide_eq_true_eq] at claim
  rw [← List.mem_map]
  exact ⟨@claim.2.2 id, @claim.2.1 id⟩

def python : String :=
  "\"\"\"Generated from Flow.lean by python -B -m src.lean write.\"\"\"\n" ++
  "from .intent_rules import flow_aliases, flow_diagram, quoted\n" ++
  "\n" ++
  "\n" ++
  "def _simple(paths):\n" ++
  "    return (bool(paths) and len(set(map(tuple, paths))) == len(paths)\n" ++
  "            and all(len(p) >= 2 and len(set(p)) == len(p) for p in paths))\n" ++
  "\n" ++
  "\n" ++
  "def flow_reading(source, reading):\n" ++
  "    paths, blocked = reading[\"branches\"], reading[\"blocked\"]\n" ++
  "    return (_simple(paths) and all(quoted(source, s) for p in paths for s in p)\n" ++
  "            and all(quoted(source, s) for s in blocked) and len(set(blocked)) == len(blocked)\n" ++
  "            and all(len(p) == 3 and quoted(source, p[0]) and quoted(source, p[1])\n" ++
  "                    and p[0] != p[1] and p[2] in (\"before\", \"after\") for p in reading[\"placements\"]))\n" ++
  "\n" ++
  "\n" ++
  "def flow_instructions(ids, routes, blocked):\n" ++
  "    return (_simple(routes) and \"\" not in ids and len(set(ids)) == len(ids)\n" ++
  "            and {s for path in routes for s in path} == set(ids)\n" ++
  "            and len(set(blocked)) == len(blocked) and set(blocked) <= set(ids))\n" ++
  "\n" ++
  "\n" ++
  "def flow_binding(source, reading, labels, aliases, routes, blocked, witness):\n" ++
  "    names = [s for s, _ in labels]\n" ++
  "    extras = [s for s, _ in aliases]\n" ++
  "    ids = [k for _, k in labels]\n" ++
  "    if not (flow_reading(source, reading) and flow_instructions(ids, routes, blocked)\n" ++
  "            and len(set(names + extras)) == len(names + extras)\n" ++
  "            and all(quoted(source, s) for s in names)):\n" ++
  "        return False\n" ++
  "    eligible = flow_aliases(source, names, extras)\n" ++
  "    if not all([ref, owner] in eligible for ref, owner in aliases):\n" ++
  "        return False\n" ++
  "    primary, alternate = dict(labels), dict(aliases)\n" ++
  "\n" ++
  "    def key(s):\n" ++
  "        return primary.get(alternate.get(s, s), \"\")\n" ++
  "\n" ++
  "    def same_closed(words):\n" ++
  "        actual = [key(s) for s in words]\n" ++
  "        return len(set(actual)) == len(actual) and set(actual) == set(blocked)\n" ++
  "\n" ++
  "    paths = [[key(s) for s in path] for path in reading[\"branches\"]]\n" ++
  "    if not flow_diagram(ids, routes, paths):\n" ++
  "        return False\n" ++
  "    if witness is not None and not (all(quoted(source, s) for s in witness) and same_closed(witness)):\n" ++
  "        return False\n" ++
  "    if (witness is None or reading[\"blocked\"]) and not same_closed(reading[\"blocked\"]):\n" ++
  "        return False\n" ++
  "    edges = {edge for p in routes for edge in zip(p, p[1:])}\n" ++
  "    return all(((key(v), key(n)) if side == \"before\" else (key(n), key(v))) in edges\n" ++
  "               for v, n, side in reading[\"placements\"])\n"

end Flow
