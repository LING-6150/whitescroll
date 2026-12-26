# Whitescroll issue review, 26 December 2026

A check of [main e342a88](https://github.com/LING-6150/whitescroll/tree/e342a88acfdc7ec23e09b83303a484289a38ec15) found six open issues and no open pull requests. The latest local work builds on that revision. Each open issue still needs evidence or implementation. The [Lean and Linglib audit](duplication-audit.md) covers the committed integration. [PR #62](https://github.com/LING-6150/whitescroll/pull/62) records earlier checks. Issues #2, #47, #49–#52 and #55 were already closed.

## Current local acceptance evidence

The frozen local build `7EF29393BF3AFE52` met the [paired acceptance criteria](https://github.com/LING-6150/whitescroll/issues/55) on DeepSeek Flash. Each entry used 24 exposed tasks and six new tasks from a separate agent. The reviewer recorded observations from the masked images before checking the full images for contradictions. The table counts first submissions, including failures. The API can make several calls during a submission.

| Entry | Connections | Plots | Annotations | Independent | Combined | Hard errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Draw | 8/8 | 8/8 | 8/8 | 6/6 | **30/30** | 0 |
| Chat | 8/8 | 6/8 | 8/8 | 6/6 | **28/30** | 0 |

One Chat plot failed argument validation and one timed out. The reviewer noted that the full screenshot for one Chat graph clipped most of the question above the graph. All required marks and labels were visible. One independent Chat submission recorded a provider transport retry. No submission was rerun for credit. The local evidence, including the archive and per-request records, is in `tmp/confirmation/candidate50/`. This was an independent AI review. Human review and the separate calculation study in #45 remain outstanding.

The [API clarification workflow](lean-runtime.md#guard-audit) asks for a separate structured reading of a disputed heading, attachment, text annotation or chart. The model interprets the request. Lean checks the matching evidence and calculations. The later coordinate-axis clarification and restricted tool selection have separate targeted checks and are outside the frozen score.

### Follow-up checks

The axis build `D300E3A46E67F45E` passed the weekly percentage check described below. Two additional DeepSeek requests failed. A nested quotation contained an invalid fragment and a sketch correction selected the wrong operation. On the later tool selection build `C0F4CAEE772FA76C`, DeepSeek rendered the suspended chain in both entries and Sol rendered it in Draw. The new nested quotation still failed in DeepSeek Chat when a proposed correction changed the word order. Sol preserved both speakers and both quotation ranges. In a separate API probe, Sol returned unclear when asked to verify a support without an explicit pivot. The check stopped publication.

The local records are under `tmp/confirmation/select50*`. They separate browser submissions from direct API probes. A DeepSeek browser connection failed before the service was ready. Its subsequent run is in `select50c2`. The two failed development plots completed on later submissions and remain failures in the paired score.

## Prior display regression

The earlier local build `E7E00C527FC0277B` used the same 24 exposed tasks per entry on DeepSeek Flash. All 48 requests were fresh. I checked each shuffled board with its title and explanation hidden, then reviewed the full image. Six requests failed before publication. One published board contradicted its title. These are development scores, with no human or independent sign-off.

| Area | Draw | Chat | What failed |
| --- | ---: | ---: | --- |
| Connections | 7/8 | 6/8 | Both entries rejected a hanging assembly. A Chat title described dotted reporting and mentoring links to a person who was only a mentee on that edge. The drawing used solid lines and both reporting arrows went to the manager. The full review counted this as a hard error. |
| Coordinates and measurements | 7/8 | 8/8 | Draw rejected an invalid motion-plot tool call. |
| Text annotations | 6/8 | 7/8 | Draw rejected disputed text marks and a disputed split verb annotation. Chat rejected a disputed nested quotation link. |
| **Total** | **20/24** | **21/24** | **One hard error in Chat** |

Under the [paired acceptance protocol](https://github.com/LING-6150/whitescroll/issues/55), Draw fell one pass short and Chat failed the zero-hard-error requirement. The independent cases stayed sealed for that build. Local screenshots, frozen sources and observations are in `tmp/confirmation/candidate49/`.

### Display tokens and additional issue checks

Both entries rendered the original step graph with correct values and endpoints on DeepSeek Flash and GPT-6.2 Sol. The DeepSeek title displayed the actual less-than sign. Separate live proposals contained encoded comparisons. Both backends converted generated references and preserved an explicitly requested literal spelling. The [Lean rule](lean-runtime.md#guard-audit) only changes approved text in a completed result. It cannot resolve contradictions between prose and marks.

- [Shadow diagrams in #46](https://github.com/LING-6150/whitescroll/issues/46#issuecomment-8081410061) previously showed the lunar receiver 1.50 or 3.24 times as large as the blocker. On the local follow-up, the four lunar and solar configurations with and without partial rays rendered on both models. Sol initially rejected the Chinese lunar diagram with partial rays, then accepted it in a separate run. The direct comparison covers 24 pairs, including eight measured scenes and eight invalid inputs with unchanged outcomes. Schematic dimensions depend on relative size and surface type, never object names. Local comparison, parameters and rejection records are under `tmp/confirmation/shadow51/`.
- [Output completeness in #48](https://github.com/LING-6150/whitescroll/issues/48#issuecomment-8081396107) was incomplete on the earlier build. Both Sol entries plotted the two outputs but omitted the requested percentage increase. Both DeepSeek entries rejected the combined request. The targeted follow-up plotted 40 kg and 50 kg and displayed +25% in both entries on both models. Both also rendered an English decline and a Chinese increase and rejected a zero baseline. Both declined to convert batch identifiers to numbers and confirmed an explicitly numeric elapsed-time axis. A percentage chart survived Chrome export, import and reload. A later uncached run on each provider displayed (96 − 75) / 75 = +28% in Chat and (75 − 96) / 96 = −21.875% in Draw. Both rejected a zero baseline as undefined and rendered the two totals alone without a percentage in Draw and Chat. Earlier DeepSeek rejections involved a percentage-of operation and an omitted measurement field. The narrow API checks also refused a single derived amount as a two-bar comparison. See `tmp/confirmation/select51f/`, `select51comparison/` and `select51g/`. Known-variable identity, individual output selection, ordinary course coverage and evidence after edits still need verification.
- [Tool use in ordinary lessons](https://github.com/LING-6150/whitescroll/issues/48) now has a focused test on both providers. Each completed a three-page circuit lesson in Chrome with SVG and images off. All six pages called `solve_science`. Both returned the current and the individual voltage drops in order, including when the resistors and supply changed. Separate page requests covered chained arithmetic, motion, an approximate period and an illustration prompt. A conceptual page used no calculator. Early runs included DeepSeek prose with invented inputs, a malformed slide and an attempted change to a zero divisor. The added check on arithmetic operands addresses invented numeric magnitudes. It cannot establish the identity of every science variable. The later checks preserved all ten tool outputs across worked examples and quiz answers, allowing whitespace normalization. Both APIs requested the missing distance and time. On division by zero, Sol surfaced a calculator error and DeepSeek explained the undefined quotient as a concept, without a calculation trace.
- Later three-page DeepSeek submissions failed separately on mixed prose with a calculator call and on a repeated heading. The mixed format remains invalid. A heading-only clarification now restricts the correction to one field. Both providers supplied a distinct heading in a separate live check. On the final browser run both providers completed three pages with the original supply and resistances on every call. See `tmp/confirmation/select52e/`. Keep these targeted trials separate from the frozen acceptance scores.
- In automatic Chat, both providers used calculation tools for series resistors, arithmetic in Chinese and a request for a text-only product. Both requested missing measurements for average speed. A direct check supplied a deliberately incorrect prose product to the live reviewer. Both required a calculation, called the arithmetic tool and returned the correct result. Sol twice rejected a motion question at the goal check. DeepSeek answered it. Keep this disagreement open. See `tmp/confirmation/select52/`, `select52b/`, `select52c/`, `select52force/` and `select52recheck/`.
- [The separate calculation test in #45](https://github.com/LING-6150/whitescroll/issues/45#issuecomment-8081420528) requires the same 30 new science tasks in ordinary Chat and ordinary New class. Each entry needs at least 20 fully correct, traceable results and no erroneous endorsements. A successful Chat calculation and a first-slide diagnostic cannot establish coverage through the last page.
- [First-use criteria in #54](https://github.com/LING-6150/whitescroll/issues/54#issuecomment-8081410395) also cover the hosted subpath, teaching and image provider states, and bilingual links and claims. With no image engine selected, ordinary three-slide classes completed on DeepSeek Flash and GPT-6.2 Sol without any illustration request. Two earlier DeepSeek submissions failed first-slide narrative validation. These are local Chrome checks. The participant trial remains outstanding.

## Earlier local acceptance evidence

Two fresh DeepSeek Flash runs used the same 24 exposed prompts in both entry points. The table identifies the frozen source archives by the first 16 characters of their SHA-256 manifest digests. Both builds started from [main 1f38849](https://github.com/LING-6150/whitescroll/tree/1f388494c191300b151aa33a4349285b4c19bb22). Each board was scored from a shuffled masked screenshot, then checked against the full board. Rejections remained first-attempt failures.

| Source | Draw | Chat | Hard errors | New independent cases |
| --- | ---: | ---: | ---: | --- |
| Shared Lean rules `993F35DF2EA170C8` | 21/24 | 19/24 | 0 | Sealed |
| Revised verification `54791C39168F8A99` | 19/24 | 23/24 | 0 | Sealed |

[The acceptance protocol](https://github.com/LING-6150/whitescroll/issues/55) requires at least 21/24 and zero hard errors **on both entries of one build** before opening six new cases per entry. The second Draw result permitted at most 25/30. The independent agent prepared and sealed the prompts and criteria. No new independent or human score is available.

All 16 relationship boards passed in the revised run. Both entry points recovered the perpendicular construction and nested speech. Two independent readings agreed to remove an unsupported geometry label on each perpendicular board. The six remaining failures were rejected before publication.

| Area | Revised Draw | Revised Chat | Failure evidence |
| --- | ---: | ---: | --- |
| Connections | 8/8 | 8/8 | All directions and required connections were visible. |
| Coordinates and measurements | 6/8 | 8/8 | One draft ended both trajectories at their meeting point while the source readers specified full trips. Another submission had invalid step-plot arguments. |
| Text annotations | 5/8 | 7/8 | The reviewers differed over an extra marked span, a shared caption for different roles and a display style. One proposed span lacked exact text. |

### Plot and annotation follow-up

The [runtime audit](lean-runtime.md#guard-audit) describes the new motion, interval and caption checks. The earlier local source manifest `99f8001aac2f790a` passed 14 targeted first submissions on DeepSeek Flash (9 Draw, 5 Chat) and 8 on GPT-6.2 Sol (4 Draw, 4 Chat). Five DeepSeek submissions used a confirmed correction. The checks covered the plotted values, requested ranges, styles and links. All six earlier rejections were included in the DeepSeek set. One generated title on a step graph still displayed the literal entity `&lt;`. Its interval values and endpoint markers were correct.

The targeted sets differed by provider and revision. The local report and all 77 attempts across the three revisions are under `tmp/confirmation/select48c/`. The newer paired run above supersedes those targeted checks for release decisions.

The earlier 11-request checks on build `54791C39168F8A99` completed 11/11 on GPT-6.2 Sol and 9/11 on DeepSeek Flash. DeepSeek rejected one nested quotation with conflicting captions for the same range. It selected the derived-chart tool for the other request, but the independent reader returned unclear for its operands. These are completion counts only. They do not change the acceptance scores.

## Ordinary calculation acceptance

The [numerical release gate](https://github.com/LING-6150/whitescroll/issues/45) remains open. On 25 December 2026, the frozen application at [bcfe368](https://github.com/LING-6150/whitescroll/commit/bcfe3683a319863604667ac6c8866f8efd6e359f) ran the same 30 new bilingual science and maths questions in each entry on both providers. The answer table was prepared by AI and frozen before submission. These scores are provisional. Formal acceptance requires a human key frozen before a fresh run.

| Provider and execution | Entry | Called | Delivered | Full pass | Tasks with incorrect published calculations |
| --- | --- | ---: | ---: | ---: | ---: |
| DeepSeek Flash · native Lean | Chat | 30 | 22 | 22 | 0 |
| DeepSeek Flash · native Lean | New class | 17 | 14 | 6 | 3 |
| GPT-6.2 Sol · generated | Chat | 29 | 21 | 21 | 0 |
| GPT-6.2 Sol · generated | New class | 25 | 22 | 21 | 1 |

Each row has 30 first attempts. A numerical invocation counts even if a later check prevented publication. Delivery requires all requested quantities and units in traceable browser output. A full pass also requires completion, the requested representation, correct labels and consistent additional results across every page. One class counts once. An incorrect worked example blocks release even when another page is correct. Each entry needs at least 20 full passes and zero such errors. None of the eight tasks requiring both a chart and a percentage change passed. Different execution backends limit direct comparisons of the two models.

The test opened a fresh board for every submission in Chrome at 1440 × 900. Ordinary New class used Beginner, Auto length, SVG only off and images off. The limits were 8,192 output tokens, 240 seconds per Chat or slide and 720 seconds per class. All 120 submissions used fresh requests. Failures and incomplete classes stayed in the denominator. The traces recorded 13 automatic title corrections and zero transport retries. No manual resubmission earned credit.

The most serious failures came from assigning the wrong meaning to tool inputs. Both providers displayed reversed variable identities in a worked example. One provider also changed the supplied electrical quantities between slides and mixed mass units in a heat calculation. All 47 completed Chat responses carried a calculation check. No independent statement check appeared in the traces of the 151 published class pages. Ordinary lessons validate tool arguments and arithmetic, but a tool can still solve the wrong problem.

1. Bind the original quantities, units, variable identities and requested results to one typed statement for the class. Check every tool call and the final displayed labels against that statement. Ask the model API for clarification on discrepancies before publishing.
2. Represent unit conversions, counts, constants and intermediate results explicitly. Reject steps that happen to produce the expected number without computing the requested quantity.
3. Keep the same evidence for charts, worked examples, summaries and quiz answers. Retest both entries on fresh questions after the fixes.

Review [correctness issue #48](https://github.com/LING-6150/whitescroll/issues/48) alongside this gate. Local evidence is under `tmp/confirmation/broad53/`. The report links individual screenshots and page traces. The CSV, frozen key, manifest and review notes accompany it. Keep the raw prompts, expected values, screenshots and service logs in ignored storage.

### Follow-up on calculation inputs, 26 December 2026

The working tree now requests an independent reading of named formula inputs before checking the calculation statement. The reviewer receives the original question, the operation contract and the field paths. Lean compares the independently supplied values with the proposed inputs. See the [guard audit](lean-runtime.md#guard-audit) for the boundary between model interpretation and deterministic checks.

| Targeted check | DeepSeek Flash · native | GPT-6.2 Sol · generated |
| --- | ---: | ---: |
| Reviewer decisions matching the key | 8/8 | 8/8 |
| Draw Auto calculations displayed correctly | 1/1 | 1/1 |
| Chat questions answered correctly | 2/3 | 2/2 |
| Ordinary classes completed correctly | 0/3 | 1/2 |

Each reviewer rejected five deliberately flawed calls and accepted three valid ones. Both providers returned the correct calculation in Draw. All eight published class pages carried a passing review. Only one course finished. DeepSeek blocked an incorrect conversion and also rejected a valid input expressed in an equivalent form. Another class stopped after five good pages when the next response mixed prose and tool fields. Sol rejected a calculation that lacked the requested result labels.

These targeted runs used different sample sizes and previously tested questions. They leave the 30-question scores above unchanged. Retain the intermediate runs in `tmp/confirmation/binding54a/` and `binding54b/`, including a false approval under each earlier review method. The final targeted report, traces, screenshots and input hashes are in `tmp/confirmation/binding54c/`. A fresh human-keyed run remains outstanding.

### Calculation and clarification audit, 26 December 2026

Fresh HTTP requests exercised plain and visual Chat, selected objects, automatic and fixed-layout Draw, and individual lesson pages across current and older formats. The isolated servers cleared response caches for each submission. Each numerical result below matched the calculator output and received passing reviews for goal, givens, conditions and units. The totals include completed qualitative controls. Withheld answers are counted separately.

| Outcome | DeepSeek Flash · native | GPT-6.2 Sol · generated |
| --- | ---: | ---: |
| Completed requests | 12/16 | 13/16 |
| Published numerical answers | 9 | 10 |
| Qualitative controls | 3 | 3 |
| Missing information, no answer published | 1 | 1 |
| Other blocked requests | 3 | 2 |
| Completed via a calculator-only correction | 3 | 4 |

No rejected draft text, cards or strokes appeared in the event streams. Both models stopped when a requested presentation exceeded the calculator's output, including a result in words and a labeled drawing with a computed total. DeepSeek also returned invalid JSON for one older lesson. For an underdetermined request, DeepSeek asked for the missing information while Sol returned an incomplete-response error. The latter still needs a useful clarification.

In 18 separate live API checks, both providers caught calculations in prose and captions, supplied a calculator call when a draft incorrectly claimed missing inputs, corrected a selected value and rejected swapped inputs. These checks used synthetic proposals and individual pages. The independent human-keyed class and chart requirements in [#45](https://github.com/LING-6150/whitescroll/issues/45) and [#48](https://github.com/LING-6150/whitescroll/issues/48) remain open.

The local report and file hashes are in `tmp/confirmation/binding54auditC/`. The first DeepSeek test client started before the server was ready and sent no model request. The 32 recorded submissions and 18 separate checks had zero transport retries. Earlier runs in `binding54audit/` and `binding54auditB/` retain the empty Draw error response and early cancellation regression found during development.

### Formatted answers and result selection, 26 December 2026

[The calculator contract](mcp.md#arithmetic-and-plots) now supports exact number words, bare values, quantities and editable rectangular grids. A separate reading can identify missing inputs without copying a draft answer into the question. In the 27 worksheets with several outputs, both model readings select the requested symbols independently. The [Lean guards](lean-runtime.md#guard-audit) check membership and order. Each displayed formula, labeled value and unit comes from the selected reading. Both readers can still misinterpret the same request.

The first 26-case run (`binding54outputD`) produced 20 numerical answers, three qualitative controls and three useful questions per model. The requested voltage could appear in the working while power received the answer label. The next run (`binding54outputsE`) caught a second problem. Checking only set membership allowed requested outputs to appear in the wrong order.

After the ordered check, the frozen build `6e0b543173142b9b` used 32 requests per model, including the earlier 26. The table counts the first submissions. Each numerical success required the requested values in the executed tool result and displayed answer, plus confirmation of the goal, givens, conditions and units. One submission can involve several model calls.

| Result | DeepSeek Flash · native | GPT-6.2 Sol · generated |
| --- | ---: | ---: |
| Numerical results | 26/26 | 25/26 |
| Qualitative controls | 3/3 | 3/3 |
| Questions about missing inputs | 3/3 | 3/3 |
| Separate API probes | 14/16 | 16/16 |
| Chrome Chat submissions | 2/2 | 2/2 |
| Pages delivered in one ordinary Beginner class | 2/6 | 6/6 |

Sol selected a two-point formula with a second point absent from the request. The input check stopped publication. DeepSeek gave an invalid multiline quote and malformed JSON in separate probes. Its third class page repeated a heading after a correction. All eight delivered pages contained both requested results in the worked example and quiz. There were no transport retries. The local report is in `tmp/confirmation/binding54outputsF/`.

The next build `d9afe84663e020d5` supplies available results during tool selection, asks for a single line of source evidence and gives the heading correction the page's teaching purpose and earlier headings. It keeps calculation inputs and answers outside that correction.

| Targeted follow-up | DeepSeek Flash · native | GPT-6.2 Sol · generated |
| --- | ---: | ---: |
| Numerical results | 17/17 | 17/17 |
| Of those, requested symbols in order | 10/10 | 10/10 |
| Qualitative controls | 1/1 | 1/1 |
| Missing inputs elicited a question | 2/2 | 2/2 |
| Independent reading and clarification probes | 16/16 | 16/16 |
| Distinct headings in English and Chinese | 6/6 | 6/6 |
| Chrome Chat submissions | 2/2 | 2/2 |
| Pages delivered in one ordinary Beginner class | 4/4 | 4/4 |

Both providers chose a worksheet accepting the supplied inputs directly. In four of each provider's 17 numerical successes, a calculator-only correction replaced an initial draft. The separate probes included rejections for changed input roles and unavailable outputs. The heading checks measure format and uniqueness. They do not rate teaching quality. The class on each provider delivered the two requested readings in the correct order on every page, including the worked example and quiz. DeepSeek used one heading correction. The calculations repeat across the pages. The fitted Chat view clipped the beginning of a question above a fully visible grid.

These are targeted development checks on reused prompts. Keep the earlier failures in their original totals. The independent 30-task human answer key, complete paired courses and evidence after edits are still outstanding for [#45](https://github.com/LING-6150/whitescroll/issues/45) and [#48](https://github.com/LING-6150/whitescroll/issues/48). The source manifests, uncached request records, screenshots and per-case checks are under `tmp/confirmation/binding54outputsG/`.

### Browser follow-up

The first illustrated Chat reply on a blank board now fits the completed question and sketch together in automatic mode. The initial change still allowed expanding the writing area to reset manual zoom. Both providers reproduced that reset. The browser follow-up `183644e5fe412496` changed only `web/app.js` and `web/board/viewport.js` relative to the preceding app manifest.

Each provider ran three fresh Chrome submissions. The automatically fitted question, grid and result were visible at 1440 × 900 and after resizing to 390 × 844 and back. The narrow view made small type difficult to read. A manual zoom of 69% stayed at 69% through a separate illustrated reply and the same resize sequence. This covers a first reply on an empty board. Crowded boards, exports and touch interactions still need separate checks. See `tmp/confirmation/binding54viewportI/` for the recorded transforms and screenshots.

## Manual acceptance checklist

| Issue | Evidence reviewed | What would support closure |
| --- | --- | --- |
| [#46 Draw Auto](https://github.com/LING-6150/whitescroll/issues/46) | The local comparison covers eclipse size, tangency and receiver contact. The separate series-switch check passed on both providers after an earlier DeepSeek failure. Both hosted models generated a membership network and a circuit with a switch in the current smoke run. | Attach paired, masked baseline and candidate screenshots with timing and failures. Verify unfamiliar topologies and non-electrical controls, editing, export and import, privacy, cancellation and late replies. Apply the shared release test. |
| [#48 Correctness](https://github.com/LING-6150/whitescroll/issues/48) | The paired run reached 30/30 Draw and 28/30 Chat with zero hard errors. The later axis, signed percentage and ordinary guided lesson checks have targeted coverage on both providers. | Verify input identities, requested outputs and ordinary lessons. Check label anchors after fitting, saving and reloading, event self-loops, the numerical counterexamples and stale evidence after edits. |
| [#53 Reversible experiments](https://github.com/LING-6150/whitescroll/issues/53) | Local Chrome checks on synthetic lessons verified the 16 Ω, 0.75 A, two 6 V result and a function comparison with derivative 4. The original lessons were restored. A cold Lean startup timed out on the first run. The circuit passed on the second run, and the function passed in a fresh session after a browser timeout. | Show prediction, correction and skip paths, an open branch and a changed sample. Check invalid and repeated requests, interruption, selection changes, late results, annotations, undo and playback position. Record an unfamiliar learner task and the requested continuous walkthrough. |
| [#54 First use](https://github.com/LING-6150/whitescroll/issues/54) | A fresh archive of main built the offline trial. Offline Chrome opened it, exercised the ramp and algebra, saved and reloaded it with zero network requests. Chrome also completed teaching-only classes. The lead circuit interaction is absent. | Package the circuit and a second normally generated lesson through the shared path, align both READMEs, then record five first-time participants' completion times, understanding and willingness to continue. |
| [#1 Editable sketches](https://github.com/LING-6150/whitescroll/issues/1) | Two earlier linked sketches survived editing and reload. The [layout audit](layout-audit.md) can report risky overlaps. | Complete all 12 binding fixtures, 24 editing and conflict cases, and the 12-board human-labeled readability and export comparison. Separate model intent, execution, and end-to-end success. |
| [#45 Roadmap](https://github.com/LING-6150/whitescroll/issues/45) | The measured lesson and playback issues have progressed. Four linked work items above remain open. | Review the paired generation results, 20 timed teaching cues and 20 unambiguous selections, with at least 18 successes in each 20-case set. Confirm recovery and the offline journey before closing the roadmap. |

## How to interpret the results

Each 30-case run used 24 development and six independently scored tasks per entry. A separate AI agent reviewed the six new tasks. The reviewed inputs are now known and cannot serve as another unseen set. A correct repeat leaves the original first-attempt score intact.

The earlier seven submissions per model exercised the reorganized MCP calls. DeepSeek Flash produced six boards and GPT-6.2 Sol produced seven. The DeepSeek balance request supplied final readings where the independent reader found separate arithmetic operands. Validation stopped publication. These counts measure completed requests only. They do not establish that a blinded reviewer accepted the diagrams.

Keep raw requests and screenshots in ignored local storage. For another release run, retain the model ID, revision, settings, viewport, cache status, initial outcome, corrections, retries and elapsed time alongside each masked board.
