import Lean.Data.Json

/- Generate the finite catalogue consumed by web/board/scene.js. Coordinates are
   signed half-units for boxes and quarter-units for anchors. -/
namespace Board

inductive Kind where
  | flow | map | cycle | compare | spotlight | table | timeline | recall
  deriving BEq

def Kind.id : Kind → String
  | .flow => "flow"
  | .map => "map"
  | .cycle => "cycle"
  | .compare => "compare"
  | .spotlight => "spotlight"
  | .table => "table"
  | .timeline => "timeline"
  | .recall => "recall"

inductive Mode where
  | plain | badge | image
  deriving BEq

def Mode.id : Mode → String
  | .plain => "plain"
  | .badge => "badge"
  | .image => "image"

structure Case where
  kind : Kind
  count : Nat
  mode : Mode

def cases : List Case :=
  [Kind.flow, .map, .cycle, .compare, .spotlight, .table, .timeline, .recall].flatMap fun k =>
  let counts := match k with
    | .compare => [2]
    | .cycle => [3,4,5,6]
    | _ => [2,3,4,5,6]
  let modes := match k with
    | .flow | .table | .timeline | .compare => [Mode.plain, .badge, .image]
    | _ => [Mode.plain, .image]
  counts.flatMap fun n => modes.map fun m => ⟨k, n, m⟩

structure Box where
  x : Int
  y : Int
  w : Int
  h : Int

def box (x y w h : Int) : Box := ⟨2*x, 2*y, 2*w, 2*h⟩

instance : Lean.ToJson Box where
  toJson b := .arr ([b.x, b.y, b.w, b.h].map fun v => Lean.Json.num ⟨v * 5, 1⟩).toArray

-- A half-unit box can have a quarter-unit center. Keep these exact through
-- the proof and emit terminating decimals, including negative port offsets.
structure Point where
  x : Int
  y : Int
  deriving Inhabited

instance : Lean.ToJson Point where
  toJson p := .arr #[.num ⟨p.x * 25, 2⟩, .num ⟨p.y * 25, 2⟩]

structure Link where
  src : Nat
  dst : Nat
  arrow : Bool
  deriving Lean.ToJson

structure Frame where
  title : Box
  art : Option Box
  cards : List Box
  -- Zero-based card indices. The hub of a mind map has index cards.length.
  links : List Link
  -- Timeline markers are also connector anchors relative to the card.
  markers : List Point
  deriving Lean.ToJson

def grid (n i : Int) (recall : Bool) : Box :=
  let cols := if n ≤ 3 then n else (n + 1) / 2
  let row := i / cols
  if recall then
    let width := 2 * 940 / cols
    let height := if n ≤ 3 then 297 else 230
    let used := min cols (n - row * cols)
    let left := 1050 - (used * width + (used - 1) * 56) / 2
    ⟨left + (i % cols) * (width + 56), 2 * (142 + row * (height + 24)), width, 2 * height⟩
  else
    -- Turn down at the right edge, even for an incomplete second row.
    let col := if row == 0 then i else cols - 1 - i % cols
    let left := 1050 - (270 + 353 * (cols - 1))
    let cell := box (353 * col) (142 + 222 * row) 270 145
    { cell with x := left + cell.x }

-- Distribute the remainder between successive rows rather than accumulating drift.
def stack (n i x y w h gap cap : Int) : Box :=
  let available := min (2 * (h + gap)) (2 * n * (cap + gap))
  let top := 2*y + h + gap - available / 2
  let start := i * available / n
  ⟨2*x, top + start, 2*w, (i+1) * available / n - start - 2*gap⟩

-- Clockwise card centers on the ellipse around a 152-unit hub.
def ring (n : Nat) : List Box :=
  let centers : List (Int × Int) := match n with
    | 2 => [(525,184), (525,576)]
    | 3 => [(525,184), (857,478), (193,478)]
    | 4 => [(525,184), (908,380), (525,576), (142,380)]
    | 5 => [(525,184), (889,319), (750,539), (300,539), (161,319)]
    | _ => [(717,210), (908,380), (717,550), (333,550), (142,380), (333,210)]
  centers.map fun (x,y) => box (x-132) (y-61) 264 122

def body (s : Case) : Option Box × List Box :=
  let k := s.kind
  let n : Int := s.count
  let rows := fun (f : Int → Box) => (List.range s.count).map fun (i : Nat) => f i
  if k == .cycle || (k == .map && s.mode != .image) then
    (some (box 449 304 152 152), ring s.count)
  else if s.mode == .image then
    if k == .compare || k == .map then
      (some (box 340 162 370 370), rows fun i =>
        stack ((n+1-i%2)/2) (i/2) (if i%2 == 0 then 20 else 746) 124 284 446 22 354)
    else
      let timeline := k == .timeline
      let gap := if k == .flow then 36 else if k == .table then 6 else 14
      (some (box (if timeline then 588 else 22) 127 440 440), rows fun i =>
        stack n i (if timeline then 84 else 496) 127 (if timeline then 470 else 532) 440 gap 440)
  else
    let art := if s.mode == .badge then some (box 25 4 96 96)
               else if k == .spotlight then some ⟨63,325,770,770⟩ else none
    (art, rows fun i => match k with
      | .compare => box (66 + 504*i) 155 416 238
      | .table => stack n i 44 121 962 468 5 115
      | .spotlight => stack n i 466 121 556 468 12 147
      | .timeline =>
        let step := min 656 (1460 / (n-1))
        let width := min 302 (step-22)
        ⟨1050 - (n-1)*step/2 + i*step - width, if i%2 == 0 then 292 else 788, 2*width, 312⟩
      | _ => grid n i (k == .recall))

def layout (s : Case) : Frame :=
  let (art, cards) := body s
  let n := s.count
  let links : List Link := match s.kind with
    | .flow | .timeline => (List.range (n-1)).map fun i => ⟨i, i+1, true⟩
    | .cycle => (List.range n).map fun i => ⟨i, (i+1)%n, true⟩
    | .map => (List.range n).map fun i => ⟨n, i, false⟩
    | _ => []
  let markers : List Point := if s.kind != .timeline then [] else
    cards.zipIdx.map fun (b,i) =>
      if s.mode == .image then ⟨-38*4, b.h⟩
      else ⟨b.w, if i%2 == 0 then 2*b.h + 46*4 else -46*4⟩
  ⟨box (if s.mode == .badge then 135 else 80) 0 890 104, art, cards, links, markers⟩

def anchor (f : Frame) (i : Nat) : Point :=
  let b := f.cards[i]?.getD (f.art.getD (box 0 0 0 0))
  let p := f.markers[i]?.getD ⟨b.w, b.h⟩
  ⟨2*b.x + p.x, 2*b.y + p.y⟩

-- Test physical direction separately from connectivity. A reversed row or
-- mirrored ring can still have valid IDs and nonintersecting rectangles.
def directed (s : Case) (f : Frame) (e : Link) (i : Nat) : Bool :=
  let a := anchor f e.src
  let b := anchor f e.dst
  let dx := b.x - a.x
  let dy := b.y - a.y
  let next := e.arrow && e.src == i && e.dst == i+1
  match s.kind with
  | .flow => next && (if s.mode == .image then dx == 0 && dy > 0
    else if dy == 0 then (if i < (s.count+1)/2 then dx > 0 else dx < 0)
    else dx == 0 && dy > 0)
  | .timeline => next && (if s.mode == .image then dx == 0 && dy > 0 else dx > 0 && dy == 0)
  | .cycle =>
    let c := anchor f s.count
    -- Positive cross product is clockwise in SVG's downward y axis.
    e.arrow && e.src == i && e.dst == (i+1)%s.count &&
      (a.x-c.x)*(b.y-c.y) > (a.y-c.y)*(b.x-c.x)
  | .map => !e.arrow && e.src == s.count && e.dst == i && (dx != 0 || dy != 0)
  | _ => false

def linkCount (s : Case) : Nat :=
  match s.kind with
  | .flow | .timeline => s.count-1
  | .cycle | .map => s.count
  | _ => 0

abbrev inside (height : Int) (b : Box) : Prop :=
  0 ≤ b.x ∧ 0 ≤ b.y ∧ 0 < b.w ∧ 0 < b.h ∧ b.x + b.w ≤ 2*1050 ∧ b.y + b.h ≤ 2*height

abbrev clear (gap : Int) (a b : Box) : Prop :=
  a.x + a.w + 2*gap ≤ b.x ∨ b.x + b.w + 2*gap ≤ a.x ∨
  a.y + a.h + 2*gap ≤ b.y ∨ b.y + b.h + 2*gap ≤ a.y

abbrev neighbor (a b : Box) : Prop :=
  (a.y = b.y ∧ (a.x + a.w + 2*83 = b.x ∨ b.x + b.w + 2*83 = a.x)) ∨
  (a.x = b.x ∧ a.y + a.h + 2*77 = b.y)

abbrev fits (s : Case) : Prop :=
  let f := layout s
  let boxes := f.title :: (f.art.toList ++ f.cards)
  let flow := s.kind == .flow && s.mode != .image
  f.cards.length = s.count ∧
  (s.mode != .plain || s.kind == .map || s.kind == .cycle || s.kind == .spotlight) = f.art.isSome ∧
  (∀ b ∈ f.art, b.w = b.h) ∧
  (∀ b ∈ boxes, inside (if flow then 600 else 640) b) ∧
  boxes.Pairwise (clear (if flow then 14 else 5)) ∧
  f.markers.length = (if s.kind == .timeline then s.count else 0) ∧
  f.links.length = linkCount s ∧
  (∀ p ∈ f.links.zipIdx, directed s f p.1 p.2 = true) ∧
  (flow = true → ∀ p ∈ f.cards.zip f.cards.tail, neighbor p.1 p.2)

set_option maxRecDepth 4096 in
set_option maxHeartbeats 4000000 in
theorem verified : ∀ s ∈ cases, fits s := by decide

def entry (s : Case) : String :=
  let key := s!"{s.kind.id}/{s.count}/{s.mode.id}"
  "  " ++ (Lean.toJson key).compress ++ ": " ++ (Lean.toJson (layout s)).compress

end Board

def main (args : List String) : IO Unit := do
  let data := "{\n" ++ String.intercalate ",\n" (Board.cases.map Board.entry) ++ "\n}"
  if args.isEmpty then return ← IO.println data
  let file := "web/board/scene.js"
  let marker := "// Generated by src/lean/BoardLayout.lean"
  let source := (← IO.FS.readFile file).replace "\r\n" "\n"
  let [before, rest] := source.splitOn marker | throw (IO.userError "Missing layout marker")
  let [_, after] := rest.splitOn "// End generated layouts" | throw (IO.userError "Missing end marker")
  let result := before ++ marker ++ "\nconst frames = " ++ data ++ ";\n// End generated layouts" ++ after
  if args == ["--write"] then IO.FS.writeFile file result
  else if args != ["--check"] then throw (IO.userError "Expected --write or --check")
  else if result != source then throw (IO.userError "Run lean --run src/lean/BoardLayout.lean --write")
