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
| Graphs and relationships | Reachability, path preservation, stationary events, ordered endpoint comparisons and directionless associations |
| Language | Inclusive single-line ranges, disjoint or nested brackets, exact text, insertion anchors, copied words and unique speaker attribution |
| Lessons | Page and step order, nondecreasing visible marks and upper bounds |

Dense graph predicates such as fork and retry stay in process using the generated functions. Browser layout, placement repair and incline diagrams continue to use generated assets. The Lean proofs cover the identities and predicates in their specifications under the stated assumptions. They do not certify the model's reading of a prompt, every arithmetic expression, or the final screen layout.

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
