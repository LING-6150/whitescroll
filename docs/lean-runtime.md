# Lean runtime

The model selects a structured tool and identifies its operands. Python validates the tool contract, units, references and bounds. [The runtime](../src/lean/runtime.py) binds individual operations to a subject and dispatches to a long-lived [Lean worker](../src/lean/Runtime.lean) or the portable backend. The worker accepts data only. It cannot execute user-supplied Lean or select an operation from prose.

## Choose a backend

The server and MCP adapter share the same configuration. Stop the server before changing its active machine profile. The optional `paths.lean` setting accepts a path relative to the repository root, an absolute executable path, `auto` or `generated`. The environment variable `WHITESCROLL_LEAN` overrides this setting.

| Selection | Behavior |
| --- | --- |
| `auto` (default) | Use Lean on PATH if available. Otherwise run the portable backend. |
| Executable path | Require that Lean installation. Build, startup and protocol errors fail the operation. |
| `generated` | Run the checked-in Python kernels and Python arithmetic without a compiler. |

For a local toolchain, set the executable before starting Python. These examples use PowerShell and Lean 4.22.0.

```powershell
$env:WHITESCROLL_LEAN = (Get-Command lean).Source
.\run.cmd check
python -B -m src.lean check
```

The launcher reports `"lean": "lean"` or `"lean": "generated"`. Its startup check exercises rational arithmetic, quotation attribution and an undeclared self-loop. The MCP process starts its worker on the first applicable call and keeps its own stdout reserved for JSON-RPC.

One Python process shares a single worker across threads. Calls are serialized and bounded. The private UTF-8 JSON stream carries a subject, operation and operands. Exact numbers cross as numerator and denominator pairs. Rendering operations involving trigonometry still use approximate coordinates. Lean timeouts or malformed responses stop the worker and fail that call. A later call can start a new worker. The runtime never retries an unsuccessful calculation on a different backend.

## Coverage

| Subject | Operations |
| --- | --- |
| Arithmetic | Addition, subtraction, multiplication, division, bounded integer powers and percentages |
| Chemistry | Amount of substance and molarity by ratio, dilution |
| Physics | Products for force and series circuits, kinetic energy and one-dimensional motion |
| Algebra | Linear equations, quadratic secants and tangents, midpoint updates |
| Geometry and optics | Affine coordinates, inset dimensions, projections, interval endpoints, shadow separation and margins |
| Graphs and relationships | Reachability, node coverage, branch neighbors, path preservation, exact stay declarations, source repairs, ordered endpoints and directionless associations |
| Circuits | Shared terminals, polarity, blocked switches, load and rating references, branch independence and availability |
| Language | Inclusive single-line ranges, disjoint or nested brackets, exact text, insertion anchors, copied words and unique speaker attribution |
| Lessons | Page and step order, nondecreasing visible marks, stage permutations, caption lengths and framing sequences |

The sketch verifier computes mark bounds in Python and uses the geometry interval predicate to check positions and containment. It uses the relationship predicates for declared link endpoints and ordered hanging chains. The text verifier uses the language predicates to compare literal captions and unchanged text on both sides of a punctuation edit. The model remains responsible for identifying the user's intended objects, text and relations.

Dense graph predicates such as fork and retry stay in process using the generated functions. Browser layout, placement repair and incline diagrams continue to use generated assets. The Lean proofs cover the identities and predicates in their specifications under the stated assumptions. They do not certify the model's reading of a prompt, every arithmetic expression, or the final screen layout.

## Guard audit

[Guards.lean](../src/lean/Guards.lean) defines operations on bounded ID lists. Its catalogue runs in the native worker and emits [portable Python](../src/lean/generated/guard_rules.py) and [browser JavaScript](../web/storage/guard-rules.js) with TypeScript annotations in JSDoc. Both class readers import the same module. The live server, static site and standalone export share the [asset manifest](../src/web_assets.py). The browser needs no compiler or network connection to validate a saved class.

| Area | Decisions shared through Lean | Work retained in the host |
| --- | --- | --- |
| Graphs and flow | Complete vertex coverage, distinct selections, nonempty reachability, condition uniqueness and distinct physical neighbors | Decode bounded paths, group endpoints by direction, exclude stays from physical junctions, map failures back to individual fields and render |
| State transitions | [Intent.lean](../src/lean/Intent.lean) checks uniqueness and equality of the paired state and event declarations. A source repair must preserve the event and destination. | The model identifies intent. Python extracts the disputed edge, checks evidence through the runtime and requests independent review. Similarity scores cannot authorize an edit. |
| Circuit schematics | Common distinct terminals, polarity sets, switch membership, exact load coverage, rating membership and disjoint branch interiors. A blocked list can be inferred empty only for fully typed paths with no switch. | Validate numeric units and ranges, factor shared leads, compute branch currents and assign symbol geometry. The offline reader also preserves its file format limits. |
| Lesson changes | A shorter original path must remain a subsequence. Equal-length repair keeps every known ID at its original position. Workflow stages occur exactly once. A framing sequence has two to six cues and cannot start with keep. | Resolve unique component aliases, match independent ratings, preserve the prior revision and bind cues to the final step and stroke schedule. A conflicting focus after compaction requires a new choice. |
| Secant measurements | Compare exact rational operands and list widths. Check edited positions against the allowed IDs, require verbatim evidence during review and compare the final ordered samples. | Project the same slot from the immediately preceding study. Changed values need source evidence. For incomplete or conflicting samples the model identifies one-based edits or an explicit list replacement. The host applies the edits and validates the result. |
| Language and captions | Exact nonempty excerpts, range ownership, attribution, nesting, unchanged text around edits and Unicode code point limits | Check the input type, reject blanks and invalid control characters, retain original whitespace and case, and ask the model about semantics. |
| Science, geometry and layout | Existing arithmetic kernels, typed subject operations, interval and projection predicates, generated layout and camera rules | Handle units, approximate curves and measured SVG bounds. Browser controls, storage locks and file decoding stay local. |
| MCP and providers | Typed commands call the same domain validators as the application | Keep permission checks, revision binding, schema validation, stream handling and credentials at the relevant boundary. |

The next candidates for migration are the distinct-path matching algorithm in `engine/completeness.py`, the shared-lead decomposition and current calculation in `subjects/circuits.py`, and the narration and card budget in `lessons/lesson_completion.py`. Current proofs cover the listed predicates. They assume the caller supplies the correct projections of the original typed data. The emitters and browser integration are checked by comparing accepted and rejected examples.

## Linear theorems

Automatic Draw and board Chat ask the selected model to translate a mathematical request into a typed `linear_theorem`. A separate call to the same model reads only the original request, without the proposed theorem, its title or a proof. Both calls use the [MCP contracts](../README.md#reuse-from-an-mcp-client). The second call must supply an exact excerpt and agree on the domain, variables, hypotheses and conclusion. The score in `verification` is the fraction of matching dimensions. Every dimension must match.

The comparison allows reordered variables and hypotheses, reversed comparisons with swapped sides, and moving a term across a comparison. It preserves multiplicity, strictness and the signed coefficient differences. An incomplete proposal can request only missing fields. A disagreement stops publication. The reviewer cannot edit the theorem.

[The compiler](../src/lean/linear.py) accepts one to three distinct lowercase Latin variables in a single domain, zero to four assumptions and one conclusion. Comparisons use `<`, `<=`, `=`, `>=` or `>`. Each side is an affine expression with integer coefficients from −999 to 999 and the constant last. Natural-number expressions require nonnegative coefficients. Products of variables, existential quantifiers and mixed domains are outside this language.

The compiler freezes the declaration, records its SHA-256 identifier and generates only fixed proof tactics. It invokes a separate Lean 4 process over standard input with a 15-second timeout. The process receives a bounded declaration made from validated data. No prompt text, model-authored source or custom tactic enters Lean. The compiler uses `Nat` and `Int` directly. For real and rational claims it proves the stronger generic result over linearly ordered commutative rings using Lean's standard library. No Mathlib download is required. A preliminary tactic checks for derivable contradictions. Proof attempts use the same declaration and run locally. An unsuccessful proof does not establish that the claim is false.

The portable backend can emit an unverified script through MCP. Automatic drawing and chat require native Lean to publish a proof. A verified proof establishes the formal implication. Matching readings can still share an interpretation error.

For ordinary hosted `calculate` and `solve_science` calls in automatic Draw and board Chat, the reviewer receives the operation and inputs before publication. It independently evaluates the goal, givens, conditions and units without seeing the computed answer. Missing evidence, ambiguity or a mismatch blocks publication. Direct calls and selected-object readings retain their existing deterministic checks.

## Source layout

| Package | Responsibility |
| --- | --- |
| [src](../src) | Launchers, machine settings, shared planner, server and MCP contracts |
| [engine](../src/engine) | Operation selection contract, execution, completeness checks and independent readings |
| [drawing](../src/drawing) | Board editing, diagrams, figures, plots and vectors |
| [subjects](../src/subjects) | Arithmetic, science, circuits, geometry and optics |
| [lessons](../src/lessons) | Classroom planning, study state, questions, cues and history |
| [providers](../src/providers) | Hosted clients, credentials, usage, illustrations and local model resources |
| [lean](../src/lean) | Formal definitions, worker protocol, runtime bindings and generated kernels |

Python callers of internal modules should use the new package path, for example `from src.subjects import science` and `from src.engine import operations`. Launcher commands, MCP tool names, schemas and resource URIs are unchanged.

## Extend a subject

1. Define or extend a typed rule in the relevant Lean specification. Prove the relevant invariant and emit the portable implementation from the same definition where applicable.
2. Add the native operation to `Runtime.lean` and a matching binding in `runtime.py`. If adding a new specification, register its module in `worker.py` and its generated file in `Runtime.generate`.
3. Call the bound rule from the domain validator or calculation. Keep domain restrictions at that boundary. Use the existing MCP registry for any new model-facing command.
4. Run `python -B -m src.lean write` to regenerate sources, then `python -B -m src.lean check`. With the local test suite installed, run `python -B -m unittest -v tests.test_lean_runtime` with Lean enabled. The suite compares results with portable kernels, tests concurrent callers and exercises failures.

Compiled modules live in `tmp/lean/`, keyed by the compiler version and specification contents. They contain no prompt data or response cache. Restart the process to pick up source or configuration changes.
