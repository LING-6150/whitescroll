# Lean and Linglib duplication audit

25 December 2026 · [Whitescroll 1f38849](https://github.com/LING-6150/whitescroll/tree/1f388494c191300b151aa33a4349285b4c19bb22) · [Linglib fc1e310](https://github.com/LING-6150/linglib/tree/fc1e3106bd66ec8de9e6e0c71b6d2665c9ea377f)

**Keep the generated vocabulary bridge.** The only matching blocks between Whitescroll and the pinned fork were two Universal Dependencies declarations. Both declarations come from the pinned source. The audit also found two mismatches between native Lean and portable execution. The changes below bring the two backends into agreement on the audited inputs.

## Changes and verification

| Finding at the audited revision | Current implementation | Verification |
| --- | --- | --- |
| Python division on integers sometimes rounded a result or caused an exact chart equation to reject it. | [Science.kernels](../src/lean/Science.lean#L14) supplies the native and generated arithmetic operations. [The shared host boundary](../src/lean/runtime.py#L161) accepts integers and fractions, checks divisors and bounds exponents. [Chart equations](../src/lean/Geometry.lean#L202) remain independent. | Each backend produced the expected exact values in 352 cases and rejected eight zero divisors. The chart renderer also preserved the fractions. |
| The native worker rejected 13 vertices while direct portable closure accepted them. | [Directed.maxNodes](../src/lean/DirectedGraph.lean#L11) supplies the bound to the worker and generated rules. The host, schema and local grammar use that value. | Both accepted 12 and rejected 13, including when vertices were excluded as intermediates. All 4,096 three-vertex graph and exclusion combinations matched independent traversal. |
| The annotation emitter restated the scheme and membership rule in Python. | [Annotation.classify](../src/lean/Annotation.lean#L26) uses one expression for the worker and Python emitter. The [MCP boundary](../src/mcp/readings.py#L262) separately checks occurrence IDs and rejects whitespace-only input. | Both backends agreed with all 333 expected classification decisions. |
| A projection check could accept a different checkout with the same constructors. | [Release verification](../src/lean/linglib.py#L8) checks the committed gitlink, checkout revision and local changes on request. | `python -B -m src.lean check --check-pin` passed. An isolated repository test rejected dirty and mismatched checkouts. |
| The exact area law and numerical angle contract repeated the same three side inequalities. | [Formulas.triangleChecks](../src/lean/Formulas.lean#L53) supplies both. The individual laws retain their outputs and diagnostic order. | Each backend made 250 correct decisions over valid, degenerate and invalid triangles. |

## What the fork contributes

[The bridge](../src/lean/linglib.py#L36) reads the constructors of [UPOS](https://github.com/LING-6150/linglib/blob/fc1e3106bd66ec8de9e6e0c71b6d2665c9ea377f/Linglib/Data/UD/UPOS.lean#L37) and [DepRel](https://github.com/LING-6150/linglib/blob/fc1e3106bd66ec8de9e6e0c71b6d2665c9ea377f/Linglib/Data/UD/DepRel.lean#L37). All 17 part-of-speech tags and 37 base relations matched the pinned sources, local tables and [MCP enums](../src/mcp/readings.py#L165). [LinglibUD.lean](../src/lean/LinglibUD.lean) adds local code tables and coverage and uniqueness proofs. The [worker](../src/lean/worker.py#L16) compiled the local modules with Lean 4.22.0. The fork targets Lean 4.37.1 with Mathlib. Its language grammars, feature inventories and graph libraries are outside this build.

**What annotation verifies.** Membership checks validate the scheme and tag. [Repeated-caption checks](../src/engine/confirmation.py#L53) compare which occurrences share a label. Uniformly changing a valid tag to another valid tag preserved that grouping in a controlled probe. Splitting the group failed. [Independent semantic review](../src/engine/confirmation.py#L103) remains necessary. For a stronger guarantee, compare independently supplied typed roles per occurrence whenever the request specifies a grammatical analysis. Preserve open categories for other annotations.

**Why graph and span code stay separate.** [Whitescroll walks](../src/lean/DirectedGraph.lean#L147) require an edge. [Linglib reachability](https://github.com/LING-6150/linglib/blob/fc1e3106bd66ec8de9e6e0c71b6d2665c9ea377f/Linglib/Core/Combinatorics/Digraph/Reachable.lean#L40) includes the zero-step path. Substitution would make isolated vertices look cyclic to the [feedback check](../src/subjects/logic.py#L117). [Tree spans](https://github.com/LING-6150/linglib/blob/fc1e3106bd66ec8de9e6e0c71b6d2665c9ea377f/Linglib/Core/Data/RoseTree/Span.lean#L60) index leaves. Whitescroll addresses Unicode characters in the original lines. Reuse would require explicit mappings and equivalence tests.

## Verification and limits

- Scanned 100 Python, 36 JavaScript and 19 Lean files in `src/` and `web/`, plus 2,179 Lean files from the pinned archive. Compared same-language windows of eight consecutive nonblank lines after trimming and skipping standalone comments. All 43 overlapping cross-repository matches were in the two generated declarations. All 21 local repeated runs reported by this scan were in generated Python formula evaluators. This method can miss shorter, rewritten or cross-language equivalents.
- The [release checklist](issue-audit.md) records model and board evaluation separately. Agreement on deterministic rules cannot certify a model's interpretation or a learner's experience.
