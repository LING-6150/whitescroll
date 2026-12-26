# Whitescroll issue review, 25 December 2026

All six open issues still need evidence or implementation. A GitHub recheck at [main 1f38849](https://github.com/LING-6150/whitescroll/tree/1f388494c191300b151aa33a4349285b4c19bb22) found the same issues and discussion as the [earlier review](https://github.com/LING-6150/whitescroll/tree/6ff7a30431e8949009db6cfd39a27d3fe4bd93a0). The [Lean and Linglib audit](duplication-audit.md) covers the committed integration. [PR #62](https://github.com/LING-6150/whitescroll/pull/62) records earlier checks. Issues #2, #47, #49–#52 and #55 were already closed.

## Current local acceptance evidence

Two fresh DeepSeek Flash runs used the same 24 exposed prompts in both entry points. The table identifies the frozen source archives by the first 16 characters of their SHA-256 manifest digests. Both builds started from the commit above. Each board was scored from a shuffled masked screenshot, then checked against the full board. Rejections remained first-attempt failures.

| Source | Draw | Chat | Hard errors | New independent cases |
| --- | ---: | ---: | ---: | --- |
| Shared Lean rules `993F35DF2EA170C8` | 21/24 | 19/24 | 0 | Sealed |
| Revised verification `54791C39168F8A99` | 19/24 | 23/24 | 0 | Sealed |

[The acceptance protocol](https://github.com/LING-6150/whitescroll/issues/55) requires at least 21/24 and zero hard errors **on both entries of one build** before opening six new cases per entry. The latest Draw result permits at most 25/30. The independent agent prepared and sealed the prompts and criteria. No new independent or human score is available.

All 16 relationship boards passed in the revised run. Both entry points recovered the perpendicular construction and nested speech. Two independent readings agreed to remove an unsupported geometry label on each perpendicular board. The six remaining failures were rejected before publication.

| Area | Latest Draw | Latest Chat | Failure evidence |
| --- | ---: | ---: | --- |
| Connections | 8/8 | 8/8 | All directions and required connections were visible. |
| Coordinates and measurements | 6/8 | 8/8 | One draft ended both trajectories at their meeting point while the source readers specified full trips. Another submission had invalid step-plot arguments. |
| Text annotations | 5/8 | 7/8 | The reviewers differed over an extra marked span, a shared caption for different roles and a display style. One proposed span lacked exact text. |

### Plot and annotation follow-up

The [runtime audit](lean-runtime.md#guard-audit) describes the new motion, interval and caption checks. The final local source manifest `99f8001aac2f790a` passed 14 targeted first submissions on DeepSeek Flash (9 Draw, 5 Chat) and 8 on GPT-6.2 Sol (4 Draw, 4 Chat). Five DeepSeek submissions used a confirmed correction. The checks covered the plotted values, requested ranges, styles and links. All six earlier rejections were included in the DeepSeek set. One generated title on a step graph still displayed the literal entity `&lt;`. Its interval values and endpoint markers were correct.

The targeted sets differed by provider and revision. The local report and all 77 attempts across the three revisions are under `tmp/confirmation/select48c/`. The release scores above remain unchanged. Repeat the complete paired development run on one frozen build before opening any independent cases.

The earlier 11-request checks on build `54791C39168F8A99` completed 11/11 on GPT-6.2 Sol and 9/11 on DeepSeek Flash. DeepSeek rejected one nested quotation with conflicting captions for the same range. It selected the derived-chart tool for the other request, but the independent reader returned unclear for its operands. These are completion counts only. They do not change the acceptance scores.

## Manual acceptance checklist

| Issue | Evidence reviewed | What would support closure |
| --- | --- | --- |
| [#46 Draw Auto](https://github.com/LING-6150/whitescroll/issues/46) | Earlier live parallel circuit and eclipse checks passed. Both hosted models generated a membership network and a circuit with a switch in the current smoke run. | Attach paired, masked baseline and candidate screenshots with timing and failures. Verify unfamiliar topologies and non-electrical controls, editing, export and import, privacy, cancellation and late replies. Apply the shared release test. |
| [#48 Correctness](https://github.com/LING-6150/whitescroll/issues/48) | The earlier full run reached 26/30 Draw and 25/30 Chat with zero hard errors. Both newer local runs stopped at the development threshold shown above. | Freeze one revision and score 30 first submissions per entry, including six unseen cases each. Reach at least 27/30 in both with zero hard errors. Verify label anchors after fitting, saving and reloading, plus event self-loops and the numerical counterexamples. |
| [#53 Reversible experiments](https://github.com/LING-6150/whitescroll/issues/53) | Local Chrome checks on synthetic lessons verified the 16 Ω, 0.75 A, two 6 V result and a function comparison with derivative 4. The original lessons were restored. A cold Lean startup timed out on the first run. The circuit passed on the second run, and the function passed in a fresh session after a browser timeout. | Show prediction, correction and skip paths, an open branch and a changed sample. Check invalid and repeated requests, interruption, selection changes, late results, annotations, undo and playback position. Record an unfamiliar learner task and the requested continuous walkthrough. |
| [#54 First use](https://github.com/LING-6150/whitescroll/issues/54) | A fresh archive of main built the offline trial. Offline Chrome opened it, exercised the ramp and algebra, saved and reloaded it with zero network requests. The lead circuit interaction is absent. | Package the circuit and a second normally generated lesson through the shared path, align both READMEs, then record five first-time participants' completion times, understanding and willingness to continue. |
| [#1 Editable sketches](https://github.com/LING-6150/whitescroll/issues/1) | Two earlier linked sketches survived editing and reload. The [layout audit](layout-audit.md) can report risky overlaps. | Complete all 12 binding fixtures, 24 editing and conflict cases, and the 12-board human-labeled readability and export comparison. Separate model intent, execution, and end-to-end success. |
| [#45 Roadmap](https://github.com/LING-6150/whitescroll/issues/45) | The measured lesson and playback issues have progressed. Four linked work items above remain open. | Review the paired generation results, 20 timed teaching cues and 20 unambiguous selections, with at least 18 successes in each 20-case set. Confirm recovery and the offline journey before closing the roadmap. |

## How to interpret the results

The earlier 30-case run used 24 development and six independently scored tasks per entry. Its independent reviewer was an AI agent. The reviewed inputs are now known and cannot serve as another unseen set. A correct repeat leaves the original first-attempt score intact.

The earlier seven submissions per model exercised the reorganized MCP calls. DeepSeek Flash produced six boards and GPT-6.2 Sol produced seven. The DeepSeek balance request supplied final readings where the independent reader found separate arithmetic operands. Validation stopped publication. These counts measure completed requests only. They do not establish that a blinded reviewer accepted the diagrams.

Keep raw requests and screenshots in ignored local storage. For another release run, retain the model ID, revision, settings, viewport, cache status, initial outcome, corrections, retries and elapsed time alongside each masked board.
