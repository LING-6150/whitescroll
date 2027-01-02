# Issue 48 verification record

## Paired visual assessment

The frozen bilingual set covers ten connection and path tasks (p), ten coordinate and measurement tasks (g), and ten text and reference tasks (t). Each task started on an empty board in Chrome at 1440 × 900. We compared main at `364765a` with the visual candidate in this change. An independent agent reviewed masked drawings against the prewritten criteria before the results were matched to builds. Each entry includes the first submission and elapsed seconds, including internal verification. All 240 submissions used fresh responses and the generated guard backend. DeepSeek Flash used high reasoning effort with an initial cap of 16,384. GPT-6.2 Sol used the Codex plan adapter.

The visual run preceded the final clarifications to measurement and chart review and the mirrored circuit rendering fix. Separate focused checks cover those changes.

A pass means the visible marks met the criterion. Axes indicates a rejected intercept reading, Format an invalid independent reading and Speaker an unresolved speaker assignment. Each rejection left the board blank and counts as a miss. The reviewer found no displayed incorrect calculation, missing rendered mark on a delivered board or degraded diagram. There were no cache hits or resubmissions.

| Model | Entry | Baseline | Visual candidate | Hard errors on candidate |
| --- | --- | --- | --- | --- |
| deepseek-flash | Draw | 25/30 | 30/30 | 0 |
| deepseek-flash | Chat | 26/30 | 30/30 | 0 |
| gpt-6.2-sol | Draw | 28/30 | 30/30 | 0 |
| gpt-6.2-sol | Chat | 28/30 | 30/30 | 0 |

### deepseek-flash

| ID | Draw baseline | Draw candidate | Chat baseline | Chat candidate |
| --- | --- | --- | --- | --- |
| g01 | Pass 4.17 | Pass 7.08 | Pass 7.73 | Pass 7.81 |
| g02 | Pass 3.65 | Pass 5.83 | Pass 8.10 | Pass 7.59 |
| g03 | Pass 4.59 | Pass 8.78 | Pass 11.61 | Pass 14.65 |
| g04 | Pass 5.60 | Pass 7.02 | Pass 10.17 | Pass 13.32 |
| g05 | Pass 4.46 | Pass 6.43 | Pass 4.72 | Pass 4.61 |
| g06 | Pass 5.46 | Pass 6.61 | Pass 7.63 | Pass 8.89 |
| g07 | Axes 4.20 | Pass 3.52 | Axes 7.11 | Pass 8.36 |
| g08 | Axes 5.61 | Pass 4.51 | Axes 5.63 | Pass 9.12 |
| g09 | Pass 4.83 | Pass 9.50 | Pass 8.78 | Pass 14.56 |
| g10 | Pass 5.10 | Pass 9.61 | Pass 8.48 | Pass 6.75 |
| p01 | Pass 4.29 | Pass 6.09 | Pass 4.35 | Pass 5.20 |
| p02 | Pass 4.05 | Pass 10.44 | Pass 4.05 | Pass 4.47 |
| p03 | Pass 6.35 | Pass 7.51 | Pass 7.62 | Pass 7.84 |
| p04 | Pass 5.46 | Pass 4.73 | Pass 4.65 | Pass 4.46 |
| p05 | Pass 7.36 | Pass 12.36 | Pass 9.55 | Pass 7.60 |
| p06 | Pass 8.09 | Pass 7.48 | Pass 9.34 | Pass 9.60 |
| p07 | Pass 12.79 | Pass 14.36 | Pass 9.85 | Pass 14.78 |
| p08 | Pass 7.69 | Pass 8.85 | Pass 7.72 | Pass 7.51 |
| p09 | Pass 7.93 | Pass 4.22 | Pass 9.96 | Pass 4.76 |
| p10 | Pass 5.74 | Pass 5.16 | Pass 4.70 | Pass 12.15 |
| t01 | Pass 10.14 | Pass 7.71 | Pass 9.73 | Pass 7.26 |
| t02 | Pass 9.39 | Pass 9.45 | Pass 9.52 | Pass 10.10 |
| t03 | Pass 9.99 | Pass 10.75 | Format 8.59 | Pass 15.66 |
| t04 | Format 10.36 | Pass 9.35 | Format 8.07 | Pass 11.71 |
| t05 | Format 8.80 | Pass 9.68 | Pass 14.76 | Pass 10.67 |
| t06 | Pass 8.00 | Pass 11.95 | Pass 10.58 | Pass 12.92 |
| t07 | Pass 10.00 | Pass 9.59 | Pass 12.96 | Pass 11.54 |
| t08 | Speaker 12.49 | Pass 10.65 | Pass 14.08 | Pass 16.34 |
| t09 | Pass 8.23 | Pass 6.04 | Pass 19.22 | Pass 7.37 |
| t10 | Pass 8.14 | Pass 11.99 | Pass 10.07 | Pass 21.07 |

### gpt-6.2-sol

| ID | Draw baseline | Draw candidate | Chat baseline | Chat candidate |
| --- | --- | --- | --- | --- |
| g01 | Pass 26.70 | Pass 13.52 | Pass 53.37 | Pass 56.36 |
| g02 | Pass 11.95 | Pass 14.23 | Pass 15.79 | Pass 24.48 |
| g03 | Pass 40.27 | Pass 49.18 | Pass 19.03 | Pass 26.87 |
| g04 | Pass 10.98 | Pass 48.87 | Pass 53.14 | Pass 45.99 |
| g05 | Pass 9.61 | Pass 39.17 | Pass 12.04 | Pass 11.42 |
| g06 | Pass 10.59 | Pass 11.83 | Pass 18.80 | Pass 14.01 |
| g07 | Axes 9.96 | Pass 40.47 | Axes 8.24 | Pass 16.34 |
| g08 | Axes 10.31 | Pass 14.13 | Axes 10.29 | Pass 60.06 |
| g09 | Pass 11.52 | Pass 70.83 | Pass 15.39 | Pass 58.04 |
| g10 | Pass 17.59 | Pass 13.76 | Pass 19.88 | Pass 59.31 |
| p01 | Pass 28.58 | Pass 45.42 | Pass 12.31 | Pass 14.34 |
| p02 | Pass 13.71 | Pass 13.07 | Pass 49.20 | Pass 14.92 |
| p03 | Pass 20.78 | Pass 41.34 | Pass 18.85 | Pass 43.36 |
| p04 | Pass 43.70 | Pass 41.02 | Pass 11.67 | Pass 12.34 |
| p05 | Pass 71.74 | Pass 108.27 | Pass 20.66 | Pass 46.01 |
| p06 | Pass 13.95 | Pass 11.28 | Pass 66.27 | Pass 15.93 |
| p07 | Pass 33.63 | Pass 70.70 | Pass 26.95 | Pass 63.29 |
| p08 | Pass 46.58 | Pass 23.83 | Pass 42.90 | Pass 31.65 |
| p09 | Pass 16.19 | Pass 19.12 | Pass 18.63 | Pass 23.26 |
| p10 | Pass 35.11 | Pass 50.52 | Pass 16.62 | Pass 19.44 |
| t01 | Pass 23.69 | Pass 21.47 | Pass 20.68 | Pass 21.37 |
| t02 | Pass 19.23 | Pass 48.89 | Pass 21.62 | Pass 101.93 |
| t03 | Pass 24.35 | Pass 23.59 | Pass 26.07 | Pass 58.22 |
| t04 | Pass 24.76 | Pass 93.79 | Pass 29.07 | Pass 59.67 |
| t05 | Pass 31.85 | Pass 57.21 | Pass 30.17 | Pass 66.56 |
| t06 | Pass 45.92 | Pass 47.03 | Pass 69.10 | Pass 64.53 |
| t07 | Pass 36.78 | Pass 39.26 | Pass 32.64 | Pass 33.19 |
| t08 | Pass 33.95 | Pass 63.14 | Pass 31.26 | Pass 63.17 |
| t09 | Pass 31.03 | Pass 51.68 | Pass 33.19 | Pass 61.67 |
| t10 | Pass 26.68 | Pass 56.49 | Pass 35.17 | Pass 70.35 |

## Additional checks and limits

- Native Lean and generated guards agreed on 22 independent controls. These covered missing and reversed connections, broken paths, incorrect lamp states, invalid coordinates, repeated words, secant and tangent values, and changed inputs.
- Chrome and SVG export agreed on 48 wire paths in eight circuit layouts. Reversing the horizontal layout kept current directed toward the target and kept the positive plate beside the positive lead. The mirror was applied to projected positions for this test.
- All 18 anchor cases retained the intended association on initial display, fit and reload across both entry points. These deterministic fixtures test rendering. Unbound freehand strokes carry no semantic proof of point or word ownership.
- The two hosted models returned the correct exact probability for individually weighted integer labels and for successive weighted draws without replacement in Chat and Draw. Separate lesson checks record pauses and retries. This small set cannot certify other sampling designs.
- Both models passed the two public drawing follow-ups on the first submission and after export and reopening. The branch diagram retained each resistance, source voltage, current and switch state. The trapezoid retained its perpendicular marker and requested dimensions without extra area labels.

## Calculation and lesson checks

These were targeted retests of previously disclosed questions and new boundary controls. They do not contribute to the blind release score. Both models completed the ordinary three-page lessons on the weighted ticket, the series replacement, magnification, simultaneous divisibility and percentage growth. DeepSeek needed a section review retry on the weighted ticket. Both initial growth attempts timed out during browser initialization before a page request. Both fresh runs completed. The later count-unit clarification passed the forward, reverse and unitless mean probes with both providers.

The weighted urn lesson reached three saved pages with each provider. Sol completed the first run. Two DeepSeek runs stopped after two pages. A fresh DeepSeek run with a longer retry allowance in the test harness recorded a generation truncation on page two at 16,384 tokens, completed it on Resume at 32,768 and completed page three at 16,384. The first page remained unchanged. The larger cap applied only to the interrupted stage. The recovery counts as a retry.

For sampling with replacement, both models correctly included both orders of the requested event. Both excluded a zero-weight outcome from a single-draw union. Independent checks also covered invalid weights, impossible paths and exhausted support. The generated rules and the native verifier each passed the 64 focused checks. Both supervision layers remained enabled for the hosted runs.

The offline badge check used a real calculation receipt and a test DOM element. Changing or undoing the input, changing pages, reloading and importing a legacy file cleared the evidence. Directly changing the selected model retained the previous receipt on an unchanged object. This probe did not test a delayed live reply across a provider change.

The full local unit run recorded 24 failures, 253 errors and 5 skips among 1,078 tests. The failing test names were already present in the earlier run. Some local test files require modules absent from this checkout or the default interpreter. The browser interpreter ran the MCP suite with JSON Schema validation. Its one failure among 21 tests was an unknown board command, `wb_reverse`.

## Remaining release requirement

The [calculation assessment](https://github.com/LING-6150/whitescroll/issues/45#issuecomment-8081420528) calls for at least 20 correct out of 30 in each of ordinary Chat and complete New class lessons and no falsely verified answer. The previous assessment recorded 14/30 in Chat and 6/30 in class for DeepSeek, and 15/30 and 11/30 respectively for Sol. Two earlier DeepSeek class failures had incorrect conclusions. The targeted retests above leave those historical scores unchanged. A new frozen set of 30 unseen questions per model in both entry points is outstanding.

The frozen rubric SHA-256 is `04c1ba97e256c926cc33bca11b299d55d5a91ebc0e2a9b0ed79506451b6cc4a2`. The assignment file SHA-256 is `d34f3863701471d287caf5f41e3f010288528f8245f9a4445ca435e333181a0e`. The visual candidate snapshot digest is `f03072f1d51f35540b00703a73a2fb87004a148a2f04ee1006c7d0ec8abf3c50`. Screenshots, original coordinates, timings and machine-readable scores remain local under `tmp/blockers/jan48/`.

## Follow-up assessment on e3531d1

The independent grader found **no incorrect numerical claim marked correct**. Four responses carrying verification metadata were incomplete. The two Chat charts on item 12 omitted the angle. DeepSeek Chat and the opening of its lesson on item 23 received a verification score of 1 while omitting the exact form. All four first-submission scores remain below the [20/30 threshold](https://github.com/LING-6150/whitescroll/issues/45#issuecomment-8081420528). This assessment supersedes the pending run described above. It does not include the subsequent calculation fixes.

| Model | Entry | Program calculation | Requested numerical result delivered | Fully correct | Hard errors |
| --- | --- | ---: | ---: | ---: | ---: |
| DeepSeek Flash | Chat | 16 | 15 | 14 | 0 |
| DeepSeek Flash | New class | 14 | 14 | 10 | 0 |
| GPT-6.2 Sol | Chat | 16 | 15 | 15 | 0 |
| GPT-6.2 Sol | New class | 14 | 14 | 14 | 0 |

An independent grader prepared 30 new questions and their answers before the run, half in Chinese and half in English. The same questions went to `deepseek-flash` and `gpt-6.2-sol` through Chrome at 1440 × 900. Each Chat request started with an empty board. New class used Beginner and Auto. Both SVG only and extra illustrations were off. Both review layers were enabled, with the generated Lean backend. DeepSeek used high reasoning effort and a starting cap of 16,384. The browser allowed 180 seconds per Chat request and 360 seconds per lesson page.

Nine Chat tabs timed out during initialization before submitting a request. Their first submissions ran in fresh tabs. All 120 submitted cases count, including refusals, partial lessons and the timeout. No cached results or manual retries enter these scores. Sol New class recorded one automatic correction on page 3 of item 19 and one on page 3 of item 27. The grader also compared the contents of all 38 saved DeepSeek pages and 42 saved Sol pages with their responses.

### Results by question

Each cell gives the outcome, saved pages for lessons, elapsed seconds and the calculation operation when reported. Times for a lesson sum its page attempts, including any final rejected page. A zero means no page was saved. A check mark indicates a complete pass. Each miss has one primary classification.

| Code | Primary reason | Cases across both models and entries |
| --- | --- | ---: |
| I | The supplied inputs, their roles or intermediate references could not be established | 19 |
| U | A unit, scale or precision was unconfirmed | 16 |
| O | The requested output set or its mapping was incomplete | 11 |
| G | Independent review disputed the goal, givens or conditions | 10 |
| C | A later page stopped at section review after a correct opening | 3 |
| T | No valid supported tool call or operand | 3 |
| D | The chart showed the amounts and proportions but omitted a requested angle | 2 |
| F | The numerical value was correct but the requested exact form was missing | 2 |
| X | Provider connection failure or timeout | 1 |

| Item | Flash Chat | Flash New class | Sol Chat | Sol New class |
| --- | --- | --- | --- | --- |
| 1 · Braking | O 7.0s | I 0 18.5s | I 42.5s | U 0 160.1s |
| 2 · Beats | I 4.6s | I 0 10.1s | I 54.1s | I 0 49.1s |
| 3 · Concentration | G 13.2s | I 0 23.0s | G 26.8s | I 0 54.5s |
| 4 · Altitude | ✓ 7.0s `calculate` | C 2/3 149.8s `calculate` | ✓ 100.0s `calculate` | ✓ 3/3 302.2s `calculate` |
| 5 · Line plot | U 36.6s | O 0 46.3s | ✓ 79.7s `chart` | ✓ 3/3 186.6s `chart` |
| 6 · Pulley | ✓ 7.8s `calculate` | ✓ 3/3 169.3s `calculate` | ✓ 70.7s `calculate` | ✓ 3/3 250.4s `calculate` |
| 7 · Displacement | U 11.0s | U 0 12.3s | U 48.0s | U 0 82.5s |
| 8 · Midpoint | O 3.7s | O 0 8.1s | O 49.3s | O 0 16.1s |
| 9 · Sum probability | G 13.4s | ✓ 3/3 118.2s `calculate` | ✓ 96.1s `calculate` | ✓ 3/3 185.5s `calculate` |
| 10 · Allele frequencies | I 17.1s | T 0 37.4s | T 81.9s | I 0 121.0s |
| 11 · Air mass | ✓ 6.3s `calculate` | ✓ 3/3 134.6s `calculate` | ✓ 45.4s `calculate` | ✓ 3/3 255.1s `calculate` |
| 12 · Pie sector | D 17.1s `pie` | I 0 58.4s | D 59.6s `pie` | T 0 26.3s |
| 13 · Resistor heating | ✓ 6.5s `calculate` | ✓ 3/3 86.9s `calculate` | ✓ 52.2s `calculate` | ✓ 3/3 278.1s `calculate` |
| 14 · Limiting reagent | O 16.9s | O 0 25.8s | O 16.0s | O 0 24.2s |
| 15 · Seat count | ✓ 8.7s `calculate` | C 1/3 136.2s `arithmetic_series` | ✓ 54.9s `arithmetic_series` | ✓ 3/3 196.9s `arithmetic_series` |
| 16 · Weighted mean | ✓ 5.7s `weighted_mean` | ✓ 3/3 124.7s `weighted_mean` | ✓ 61.7s `weighted_mean` | ✓ 3/3 200.8s `weighted_mean` |
| 17 · Quadrat sampling | ✓ 6.0s `calculate` | I 0 11.4s | ✓ 59.4s `calculate` | I 0 13.3s |
| 18 · Image storage | ✓ 7.5s `calculate` | ✓ 3/3 130.2s `calculate` | G 25.7s | G 0 47.9s |
| 19 · Weighted sampling | ✓ 10.7s `weighted_draws` | ✓ 3/3 165.8s `weighted_draws` | ✓ 63.7s `weighted_draws` | ✓ 3/3 300.3s `weighted_draws` |
| 20 · Compression | ✓ 13.7s `calculate` | ✓ 3/3 365.2s `calculate` | ✓ 106.8s `calculate` | ✓ 3/3 270.3s `calculate` |
| 21 · Melting | U 7.7s | U 0 14.3s | U 48.3s | ✓ 3/3 244.8s `calculate` |
| 22 · Impulse | G 23.2s | I 0 16.0s | O 25.1s | U 0 124.2s |
| 23 · Arc length | F 8.9s `circular_sector` | F 3/3 247.5s `circular_sector` | G 77.4s | G 0 63.3s |
| 24 · Ticket prices | I 5.6s | I 0 9.8s | ✓ 122.7s `calculate` | I 0 55.2s |
| 25 · Quadratic maximum | U 9.6s | U 0 12.2s | U 16.2s | U 0 21.5s |
| 26 · Cone volume | ✓ 10.5s `calculate` | X 0 62.4s | U 60.9s | I 0 74.8s |
| 27 · Buoyancy | ✓ 13.4s `calculate` | ✓ 3/3 97.7s `calculate` | ✓ 101.6s `calculate` | ✓ 3/3 298.2s `calculate` |
| 28 · Capacitors | ✓ 7.5s `calculate` | C 2/3 228.2s `calculate` | ✓ 68.1s `calculate` | ✓ 3/3 353.6s `calculate` |
| 29 · Motion | I 34.7s | U 0 36.8s | G 67.7s | G 0 180.0s |
| 30 · Similar triangles | ✓ 6.7s `calculate` | ✓ 3/3 169.9s `calculate` | ✓ 66.0s `calculate` | ✓ 3/3 250.8s `calculate` |

The three incomplete lessons with saved work were all on DeepSeek. Items 4 and 15 ended during independent review without the required call. Item 28 stopped on a disagreement about the follow-up goal. The chart omissions on item 12 were visible in both Chat responses. Item 23 on DeepSeek showed an approximate length but omitted the evaluated multiple of π in Chat and throughout the course. The grader found no arithmetic error among those omissions.

Local records under `tmp/recheck48/` include `audit.html` and `audit.json`, the rubric, individual screenshots, requests, returned calculations and independent grades. The HTML index links each grade to its evidence. The ordinary Chat stream does not expose every tool argument. The report preserves the available fields and leaves unobserved ones unknown. The rubric SHA-256 is `9a1743e115e0728ab3f9d7b72d37e9c0c21b4569944e5d1ccfa8b5162ca935c9`. The run manifests identify 21d2e0d plus the selection invalidation change committed as e3531d1. The SHA-256 fingerprint of the tested workspace files under `src` and `web` is `2c5bf7a7469c8900885839eaf51e463c347c26d809b1d58fb4bf47a2c05301b7`.

### Focused follow-up runs

These are development retests on exposed questions. They do not change a first-submission grade.

* **Model switching.** Both orders of the two providers on the same isolated board cleared the old selection receipt. Switching away and back before a live reply arrived prevented that reply from restoring the old receipt. An independent review exercised the invalidation and transition cases.
* **Independent uniform sums.** Both models used `solve_sampling` with `sum_draw` on item 9 and completed all three lesson pages. A different pair of ranges and a three-draw inequality also passed. Each Lean backend matched an independent enumeration on 1,060 cases. The 4,096-outcome bound and the requirement for independent uniform draws are documented in the [MCP reference](mcp.md#sums-of-independent-uniform-draws).
* **Pie charts.** Both Chat responses and lesson openings on item 12 now show the requested angle. Draw correctly showed the two selected angles in a separate problem, and Chat omitted angles when none were requested. The reviewer caught a clipped lesson legend and a regression in legacy operand validation. Both were fixed. Chrome passed nine layouts and both backends accepted all 14 legacy calls. Narrow slices can still fail the square view's spacing checks. Sol completed the lesson. On two DeepSeek runs the section reviewer rejected the second page after one rewrite. One run disputed conditions and the other disputed both the goal and conditions.
* **Arc length and sector area.** Both models returned the exact multiple of π for item 23 and kept the requested precision on the separate rounded task. Both models completed three pages with the estimate-first format in 9910c5a. The independent reviewer checked 40 projections on each backend including saved studies and single-output selection. For a long area caption, the estimate-first release passed Sol Draw. DeepSeek stopped on an original length expression disagreement. An earlier run had the opposite outcome, with Sol disagreeing on givens. The typed calculation and layout passed on both backends.
* **Weighted draws.** The assessment passed item 19 in all four combinations. In a separate two-group problem, DeepSeek initially disputed the givens while Sol succeeded. After clarifying the statement checker’s definitions of group IDs, per-item weights and event order in 70f14e3, both models produced the correct total over both orders in Chat and Draw. A reordered, translated problem with replacement produced a different correct probability in Chat on both models. The initial verdict does not identify the particular disputed quantity. Both fresh weighted lessons completed all three pages. The final quizzes covered disjoint paths without replacement and the equality of opposite orders with replacement.

### Remaining checks

Both native and generated runs passed 40 focused tests each, including both MCP client handshakes, tool and resource discovery, schema checks, valid calls and rejected controls. The Lean consistency check passed with the pinned vocabulary. The full unit run had 22 failures, 253 errors and 5 skips among 1,083 tests. All failing names were present in the earlier run. The browser interpreter's MCP integration run had one failure among 21 tests because a local test invokes the unregistered command `wb_reverse`. This command is unrelated to the sampling and geometry operations.

The next assessment needs a fresh cohort. The most frequent causes of rejection in this run involved binding inputs, references, units and requested outputs. The individual judgments remain available for follow-up. Both supervision layers remain on.

## Input mapping and multi-output smoke tests

Independent review cleared the code in [3ff5bd9](https://github.com/LING-6150/whitescroll/commit/3ff5bd98802f8393feecb2b9e7febcc50447a6c0). These targeted reruns used previously seen questions. The original grades stand. Issue #48 stays open pending a fresh assessment with at least 20 of 30 in each model and entry point, with zero hard errors.

### Hosted results

Each cell gives the observed outcome and elapsed seconds. The two Chat columns cover the published source tree (workspace fingerprint prefix `844d021d1dbe`). The New class columns cover the same Lean rules on the indicated development builds. We used uncached requests from Chrome, generated guards, independent review, Beginner and Auto. DeepSeek Flash used high reasoning effort and an initial output cap of 16,384. GPT-6.2 Sol ran through the Codex plan adapter. A dash means this follow-up focused on New class.

| Task | Flash Chat | Sol Chat | Flash New class | Sol New class |
| --- | --- | --- | --- | --- |
| Braking | Pass 4.25 | Pass 26.21 | 3/3 98.79 | 3/3 203.67 |
| Endpoint from midpoint | Pass 5.47 | Pass 17.44 | 3/3 198.62 | 3/3 262.04 |
| Ticket counts | Pass 9.24 | Pass 11.26 | 3/3 106.81 | 3/3 265.35 |
| Limiting reagent | Pass 16.45 | Pass 32.00 | 3/3 139.94 | 3/3 320.28 |
| Theatre seating | — | — | 3/3 268.0 | 3/3 216.4 |
| Altitude and temperature | — | — | 2/3 225.1 | 3/3 314.5 |
| Pie sector | — | — | 0/3 13.0 | 3/3 273.0 |
| Dependent subtotal and total | — | — | 2/3 141.38 | 3/3 177.1 |

The first three courses and the theatre, altitude and pie courses used `6c3c88b1a59f`. The chemistry course used `c9fd9bf738a2` after the format clarification. The final instructions also distinguish calculation order from display order. Both providers passed the Draw check with an intermediate result calculated first and displayed second. The course used a shorter equivalent prompt after the original exceeded the browser's 200-character input limit. Both overlength attempts are excluded. An intermediate Flash ticket Chat request timed out at 180 seconds before variable review, and three early exploratory timeouts remain in the local record.

### What the checks establish

* **Input binding.** For a two-variable linear system, two readings of the original source must agree on names, units, coefficient columns, equation totals and requested order. Equations can move with their right sides. The runtime recomputes the selected values before displaying them. Reversed order and asking for just one variable both worked.
* **Completeness.** Lean can check an ordered selection of available results and supply both components for a supported operation. The new rules cover endpoint reflection and motion with constant acceleration. The model must still identify the requested quantities and premises. If both readings omit the same goal, checking agreement alone cannot recover it.
* **Answer format.** One early chemistry response added a third output. Another had two correct results but the format reviewer rejected their names. The revised contract counts scalar components and keeps substance names with their amounts. It still rejects extra results. During a coordinate lesson, the independent check also caught a reversed direction of motion. A fresh rewrite passed.

### Why the lessons stopped

* **Theatre.** A rejection cited a field and an exact excerpt together. The old parser could not locate the citation, preventing a rewrite. The new parser checks both the field and the excerpt before allowing the normal rewrite and fresh review. Flash completed pages two and three after revisions.
* **Altitude.** The Flash reviewer still disputed the goal on page three after the rewrite. It cited a claim about temperatures at the same altitude. The verdict supplied no explanation of which premise or inference it disputed. The evidence does not establish a mathematical error. The lesson stayed paused.
* **Pie sector.** Flash stopped before page one. The two readings agreed on the values, units, absence of an explicit total and target sector but differed on the exact Chinese labels. An earlier run completed all three pages on both providers. This disagreement arose during input binding.
* **Subtotal.** Flash spent the page-three generation budget on reasoning. A separate uncached API resume of the same interrupted stage finished in 103.58 seconds at a cap of 32,768. The original browser result remains 2/3. This retry tested recovery after truncation. It supplies no evidence that more tokens resolve a disagreement.
* **Capacitors.** Both providers completed all three pages on an earlier targeted retry. The previously observed continuation disagreement did not recur in that run.

### Verification and limits

The pinned Lean consistency check passed. Independent comparisons agreed across native Lean, generated Python and Chrome on 336 vectors. The focused suite passed 48 tests on each backend, including both MCP handshakes. Of 1,089 tests in the full run, 22 failed, 253 errored and 5 were skipped. Every failing or erroring test name also appeared in the baseline. The browser interpreter's MCP run passed 20 of 21, with the existing unregistered `wb_reverse` invocation outstanding.

The local index `tmp/recheck48/input-audit.html` links the selected runs, including earlier failures. The separate resume record is in `tmp/recheck48/depOrder/deepseek-flash/lessons/subtotal/resume-1.json`.

## Category labels and continuation review

[73e0d6f](https://github.com/LING-6150/whitescroll/commit/73e0d6ff9976ffbc34163c46ffa52c374322b77a) adds shared instructions on phrase boundaries, lesson fields and quiz assumptions. A blind measurement reading checks the source amounts, total and unit before a generated pie chart can pass. The original graded assessment remains unchanged. Independent review cleared publication and recommended keeping #48 open.

### Labels and units

The final Chrome checks used fresh DeepSeek Flash and GPT-6.2 Sol requests with both supervision layers enabled. All ten browser sessions matched source fingerprint `3d284735cc49e77951e3cd574c602242d7310e6c8e24d4d176a778e11c32169f`. The label set contained nine valid Chat and Draw submissions per provider, plus two deliberately incompatible inputs per provider.

* **17 of 18 valid submissions succeeded on the first attempt.** Both providers retained the intended Chinese actions, count unit and requested angle on the original Draw and Chat problem. The New class openings also agreed. The checks included a final particle inside a quoted label, parallel verb phrases, an English name at the 16-character boundary, bare counts, a stated total with a missing part and multiple requested angles. The existing 16-character limit still applies. Both providers rejected an 18-character name during development.
* **One valid Flash Chat submission stopped.** The review reported a disagreement about the assignment of one occurrence. Its trace does not identify the disputed words. A fresh retry preserved the common verb, the classifier and the requested angle. Earlier diagnostic runs showed that some drafts omitted a shared verb, or copied a phrase ending used only to connect an action to its count. There is no automatic suffix removal.
* **Incompatible measurements require a common unit.** During development both Flash readings once dropped different units and accepted an invalid partition. The new source-only reader returned unclear on that input in a separate live test. The final browser runs produced no invalid chart. Flash stopped at argument or schema checks before the specific measurement error could be shown. Sol asked for compatible quantities in both Chat and Draw. The browser harness timed out at the clarification dialogs. Saved responses and screenshots confirm both questions. The host cannot recover an omitted unit when all readings incorrectly classify the data as bare.

### Lesson continuation

Each entry below gives pages saved and elapsed seconds on the first browser submission. Recovery used the server's own resume identifier, fresh model calls and the public history of the same course.

| Course | DeepSeek Flash | GPT-6.2 Sol | Separate Flash API follow-up |
| --- | --- | --- | --- |
| Altitude | 1/3 in 109.89 s | 3/3 in 250.88 s | Page two reviewed in 78.09 s. Page three completed in 140.03 s. |
| Pie sector | 3/3 in 182.19 s | 3/3 in 273.29 s | None |
| Theatre seating | 2/3 in 98.32 s | 3/3 in 387.19 s | Page three completed in 120.72 s. |

Flash used high effort. In the two interrupted stages the entire initial allowance of 16,384 output tokens went to reasoning. The altitude review and theatre generation both resumed at 32,768. The next altitude page started at 16,384. These recoveries do not establish that the browser resumed or persisted the pages.

The original comparison had five rewrites in ten attempted follow-up pages. The final browser run had four in eleven, including two interruptions. Two more rewrites occurred during API recovery and continuation. The trials do not establish a reliable reduction. Less restrictive drafts sometimes appeared to succeed without a rewrite while assuming a nonzero difference or treating an unchanged multiplier as growth. The final altitude quiz explicitly orders the reference temperatures and identifies the height differences. The recovered theatre quiz still leaves fixed row spacing implicit in the question, although the cards and notes give the assumption.

### Checks and evidence

The focused suite passed all 56 tests under the browser interpreter. Native Lean and generated Python each passed 55 with one browser-only schema skip. Independent review also checked five positive and thirteen rejected partitions per backend. The pinned Lean consistency check passed. The full run recorded 22 failures, 253 errors and five skips among 1,095 tests. The failure and error names match the baseline. The browser MCP run still has one failure in 21 tests due to the legacy `wb_reverse` invocation.

Local evidence is indexed in `tmp/recheck48/annotation-audit.html` and `annotation-audit.json`. Browser submissions, retries and API recoveries are separate. Targeted checks cannot replace the fresh 30-question assessment required for closure.

## Quiz premise checks and fresh assessment

[8934b43](https://github.com/LING-6150/whitescroll/commit/8934b4326c0454bfbad75ec77d7d2674bdd3b617) adds a Lean check for assumptions in continuation quizzes. The [calculation release criteria](https://github.com/LING-6150/whitescroll/issues/45#issuecomment-8081420528) require at least 20 whole passes out of 30 in each entry and zero incorrect endorsements. [Issue #48](https://github.com/LING-6150/whitescroll/issues/48#issuecomment-8081396107) stays open.

### What the quiz now checks

A constant interval within a sequence can differ between two versions of it. If a conclusion depends on the interval staying fixed, the independent reader must identify the claim in the answer and quote the condition that preserves the interval in the final question. The Lean rule rejects evidence of only an initial value and rejects missing support. A given that need only hold initially can still pass. The source citation and the goal, givens, conditions and units checks remain mandatory. The rule checks the structured reading. It cannot establish that the reader found every premise or understood every phrase correctly.

* In a paired comparison, both providers rejected a conclusion about an increased starting grant when the common increment could also change. Flash found support for two of four required conditions and Sol for three of four. With that increment explicitly held fixed, Flash confirmed four of four and Sol five of five. Both approved the conclusion. The wording also varied slightly between questions.
* In the failed-case retest, Sol completed the theatre and altitude courses. The final theatre quiz explicitly preserved the common increment and all seven identified conditions had support. Sol saved two of three school travel pages before the provider connection failed during the final review. It also returned the correct enrolment sector and angle in Chat. Flash stopped on the enrolment label assignment.
* Flash saved the opening of each of those three courses. Its travel quiz triggered a correction despite four matching review axes. The correction returned the wrong fields. The theatre and altitude reviews each used all 16,384 tokens on reasoning. Separate 32,768-token resumes stopped on an invalid review schema and an unsupported condition respectively. In another fresh theatre continuation, the reader caught the missing requirement for at least one row behind the first. A newly written quiz passed with six supported conditions. This recovered one page. Two other fresh continuation probes, for downloading and dilution, ended in `ModelError` and did not identify the original schema fault.

### Assessment method

An independent reviewer supplied 30 unseen questions and expected results before testing. The set has 15 English and 15 Chinese prompts with six questions in each of five subject groups, including ten multi-output tasks and three charts. The input SHA-256 is `8d9bb46561ef2f81d776df95aa01e65a6f0455e6338914e82cfaaabae04cf4bf`. The source fingerprint over paths and file hashes in `src/` and `web/` is `c7e7277f6d92c533666a8aa30be3effaa8d6ecb5d09bc102f67edea56e1a12c7`.

Each model received the same shuffled set in ordinary Chat and New class. Every submission used a fresh Chrome context at 1440 × 900, Beginner, Auto, SVG only off and extra illustrations off. Both supervision layers remained active with the generated Lean backend. DeepSeek Flash used high reasoning effort with a 16,384 initial output cap. GPT-6.2 Sol ran through the Codex plan adapter. Ten parallel browser sessions per provider shared the host. The wait limits were 180 seconds for Chat and 360 seconds per course page. These times include contention and do not predict single-user latency.

Independent graders compared the first submissions against the sealed key. A call requires a recorded calculation operation with a result. Rejected proposals may mention an operation in diagnostics, but give no confirmed execution. Delivery counts visible numerical results, including a missing-unit case flagged below. A whole pass requires correct quantities, labels, units, visible evidence and all course pages including their quizzes. The denominator includes every rejection and timeout. No cache hit or manual resume contributed to these grades. The controlled comparisons, earlier failures and additional diagnostics are separate.

### First submissions on 8934b43

| Entry | Recorded calculation | Delivered numbers | Whole passes | Incorrect endorsements |
|---|---|---|---|---|
| DeepSeek Flash Chat | 12/30 | 12/30 | 12/30 | 0 |
| GPT-6.2 Sol Chat | 10/30 | 10/30 | 10/30 | 0 |
| DeepSeek Flash New class | 11/30 | 11/30 | 1/30 | 0 |
| GPT-6.2 Sol New class | 12/30 | 12/30 | 8/30 | 0 |

* All 38 unsuccessful Chat submissions stopped without delivering a calculation. Graders attributed 21 to inputs, references or labels, ten to statement or evidence checks, four to units, two to operation or argument limits and one to an incomplete provider response.
* Flash saved 14 pages across 30 courses. Nineteen courses stopped at the opening. The optics course finished. Seven continuation reviews used the full output cap, and three returned invalid review data. The garden path result also omitted metres, leaving ten openings with complete units. Three failed pages recorded one rewrite apiece.
* Sol saved 31 pages across 30 courses. Eighteen courses stopped at the opening. Four correct openings were followed by a disputed goal, an unsupported quiz condition, a new calculation rejected during text review or a final-page timeout. Five successful pages recorded a prose correction, and three failed pages recorded a replacement.
* For the weighted draw, both Chat answers and the Sol course gave the correct probability. The Flash course stopped during opening input validation. A Sol result card used the same middle dot as a list separator and a possible multiplication sign. The independent reviewer flagged the ambiguity and verified the arithmetic from the individual steps.

Each cell lists the grade, rounded elapsed seconds, any recorded operation and, for a saved course, the saved page count over the plan. The timeout lower bound includes earlier pages and the 360-second wait. A plus sign means a whole pass. **I** marks input, reference or label problems, **U** units, **G** statement or evidence review, **T** operation or argument limits, **O** an incomplete provider response, **C** a continuation failure and **X** a timeout. One primary reason is shown per case. A rejection alone does not establish that the proposed answer was wrong.

| Problem | Flash Chat | Sol Chat | Flash course | Sol course |
|---|---|---|---|---|
| 01 Puck descent | T 21s | I 88s | T 50s | I 224s |
| 02 Isotope abundance | I 27s | I 116s | I 20s | G 82s |
| 03 Seedling survival | G 33s | + 126s calculate | C 123s calculate · 1/3 | + 459s calculate · 3/3 |
| 04 Garden path | I 15s | I 26s | U 279s quadratic_roots · 1/3 | G 188s |
| 05 File transfer | + 8s calculate | + 89s calculate | C 180s calculate · 1/3 | + 764s calculate · 3/3 |
| 06 Thin lens | I 9s | + 145s calculate | + 212s calculate · 3/3 | + 424s calculate · 3/3 |
| 07 Dilution | + 11s calculate | + 44s calculate | C 199s calculate · 1/3 | X ≥608s calculate · 2/3 |
| 08 Seismic waves | G 60s | + 122s calculate | C 143s calculate · 1/3 | + 536s calculate · 3/3 |
| 09 Club selection | G 15s | + 122s finite_draws | C 145s finite_draws · 1/3 | C 513s finite_draws · 2/3 |
| 10 Bicycle speed | + 40s calculate | G 45s | I 15s | I 172s |
| 11 Motor charge | + 19s calculate | G 128s | U 11s | U 26s |
| 12 Solubility | + 39s calculate | + 107s calculate | C 132s calculate · 1/3 | + 351s calculate · 3/3 |
| 13 Turbidity change | + 14s chart | G 105s | T 14s | + 430s chart · 3/3 |
| 14 Rock specimens | I 13s | I 115s | I 27s | I 61s |
| 15 Roof height | I 9s | O 161s | I 21s | I 49s |
| 16 Spring energy | I 10s | I 56s | T 12s | I 110s |
| 17 Water loss | I 14s | I 18s | I 20s | T 54s |
| 18 Cardiac output | + 15s calculate | G 124s | I 12s | U 33s |
| 19 Triangle area | I 55s | T 122s | C 281s calculate · 2/3 | C 479s calculate · 1/3 |
| 20 Machine rates | + 9s calculate | + 168s calculate | I 23s | I 61s |
| 21 Vibrating string | + 11s calculate | + 127s calculate | I 16s | + 357s calculate · 3/3 |
| 22 Ion particle counts | I 13s | I 103s | T 7s | I 20s |
| 23 Bird population | I 4s | I 111s | I 33s | G 126s |
| 24 Weighted box draw | + 56s calculate | + 119s calculate | I 38s | + 324s calculate · 3/3 |
| 25 Science fair votes | + 54s pie | U 134s | C 152s pie · 1/3 | U 50s |
| 26 Thermal expansion | I 31s | G 108s | I 21s | U 129s |
| 27 Gas mass | U 12s | U 116s | U 22s | U 36s |
| 28 Carbon dating | G 43s | G 114s | I 26s | G 64s |
| 29 Annular track | + 11s calculate | U 136s | I 22s | U 48s |
| 30 Solar generation | I 6s | I 30s | C 125s chart · 1/3 | C 719s chart · 2/3 |

### Additional evidence and limits

Four separate Flash probes checked earlier opening failures. In the specimen worksheet, adding overlapping pair totals counted each mass twice. The divisor was mathematically necessary but had no original number or earlier result to cite. In the machine-rate worksheet the hours-to-minutes conversion followed a computed subtotal. The current conversion check needs a supplied numeric operand and could not verify the factor on that reference. A fresh weighted-box opening completed with the complementary probability written as a step. The bird population probe failed without recording any operands. The original failed requests did not retain all rejected operands, so these diagnostics identify reproducible limitations without reconstructing earlier drafts.

An independent reviewer compared 49 premise checks across native Lean, generated Python and Chrome. The pinned Lean consistency check and both MCP handshakes passed. The focused suite passed 59 tests with one browser-only skip on each Python backend and all 60 under the browser interpreter. The full suite recorded 22 failures, 253 errors and five skips among 1,099 tests. The failing and erroring test names matched the baseline. The browser MCP suite passed 20 of 21 tests. The legacy `wb_reverse` invocation still fails.

The local index at `tmp/recheck48/spacing/audit.html` links the questions, expected results, grader explanations, structured responses, saved boards, screenshots and separate probes. The companion `audit.json` includes per-page timings and recorded corrections. Some rejected responses expose only an error message. Missing internal arguments, correction counts or diagnostic fields are unknown. The earlier assessments in this file used different question sets and should not be used as matched baselines.

### Arithmetic card spacing after the assessment

[e39efd8](https://github.com/LING-6150/whitescroll/commit/e39efd8a2bab57655182fb1cdabad24ab380935d) changes how ordinary lessons display `calculate` results. The renderer separates typed equations and named outputs with localized punctuation. It preserves punctuation inside names and units. The last card holds the answer separately outside the two-column comparison layout. The existing Lean `ordered_rows` rule checks that grouping preserved all rows in order, including duplicates. The renderer chooses the contiguous grouping with the shortest possible longest working card in characters. This does not guarantee that every font will fit.

Independent review caught a six-operation counterexample to an earlier version. Two long equations together exceeded the narration limit. The corrected version passed both languages in spotlight, compare and recall on both backends. The reviewer also checked order and optimal grouping on 960 randomized partitions.

Fresh Chrome opening checks on the corrected version passed five of six first submissions. Both models displayed the weighted result alone and preserved the lens outputs with distinct units. Sol also displayed a longer English calculation. Flash stopped on the requested-output check and passed a separate fresh retry. The opening check deliberately blocked the next page, which explains the browser pause and fetch message in these screenshots. It did not regrade or repeat the 120-submission assessment.

The updated focused suite passed 67 tests with one skip on each Python backend and all 68 under the browser interpreter. The full run had 1,102 tests with 22 failures, 253 errors and five skips. The failure and error names were unchanged. One pre-existing separator assertion calls the internal card helper without a typed operation, so it still exercises the generic layout.

## Worksheet input provenance and failed cases

[8a1c909](https://github.com/LING-6150/whitescroll/commit/8a1c9098c379f0920a7d3bdbc9760a1602c9ade8) verifies the scale used to display a quotient, the stated basis of a rate and repeated contributions to overlapping totals. Two independent readings must agree on the original groups. The divisor must count each member equally, and the measurements must admit a common solution. This check does not infer missing weights or solve arbitrary systems.

Five previously failed questions were submitted again in Chrome at 1440 × 900 with both supervision layers on. The same prompts went to Chat and the opening page of ordinary New class on `deepseek-flash` and `gpt-6.2-sol`. These were fresh requests with the generated Lean backend. Flash used high effort. On 4fb86d5, only one of the 20 submissions delivered an answer. On 8a1c909 the independent grader accepted all ten Chat answers and nine of ten lesson openings, with no incorrect endorsement. Times are elapsed seconds for each first submission.

| Problem | Flash Chat | Sol Chat | Flash opening | Sol opening |
| --- | --- | --- | --- | --- |
| 11 Electric charge | Pass 9.73s | Pass 112.04s | Pass 17.92s | Pass 73.55s |
| 14 Overlapping weights | Pass 11.28s | Pass 118.25s | Pass 15.81s | Pass 68.21s |
| 17 Water percentage | Pass 7.91s | Pass 61.51s | Pass 13.09s | Pass 58.98s |
| 23 Population change | Pass 8.15s | Pass 56.16s | Stopped 8.37s | Pass 58.8s |
| 27 Gas mass | Pass 13.21s | Pass 114.58s | Pass 19.99s | Pass 67.47s |

The Flash population lesson stopped in text review because the proposed calculation did not satisfy the worksheet field requirements. The error record did not preserve the rejected fields. A separate fresh retry passed. Both overlapping-weight openings and Sol's population opening displayed all results in the sidebar, but the last card was partly or entirely below the initial viewport. The opening harness deliberately blocked the next request. Its pause or fetch message is separate from a calculation failure.

In two additional full courses on the overlapping weights, Sol completed all three pages. Flash delivered two correct pages. Its third-page independent review used all 16,384 tokens before returning the tool call. The reviewer accepted the content of a separate API resume at 32,768 tokens. No resumed board was verified. The first attempt remains incomplete. The later pages were checked against saved board data because the continuation screenshots stayed on the first page.

Both models passed four changed inputs each. These varied the language and number of overlapping groups, reversed the output order, changed the current and used a different molar basis and volume scale. Both asked for missing information when the contribution counts differed. For contradictory totals Flash requested clarification. Sol returned an incomplete provider response, so its handling of that contradiction remains unverified.

### Chart units and independent review

On 8a1c909 both models stopped when the time axis used a written unit and the requested rate used its symbol. Both succeeded with the same values when the time unit was supplied as a symbol. [27a9763](https://github.com/LING-6150/whitescroll/commit/27a97633226625ec169c4a4ed2d5783d1fcfff50) compares whole measurement fields through the Lean spelling table. It preserves literal counts and rejects different scales, changes in case and substitutions inside compound units. The comparison runs after each reading has been checked. It leaves plotted numbers and requested rate symbols intact.

A separate grader accepted all eight first submissions on the chart follow-up, with no incorrect endorsement. Each model drew three rising, three-point line charts in Chat. The cases used English hours, English minutes and Chinese seconds with different values. Only the hours case was also tested as an opening lesson. The grader compared all 24 plotted positions with the axis ticks and checked the numbered slope calculations. No full chart course was tested.

An independent reviewer checked the worksheet rules on native Lean and generated Python with 140 consistent and 140 inconsistent group systems per backend, plus ratio checks in Python and the browser. For charts, the two backends agreed with an independent reference on 7,419 typed comparisons. The public validator rejected ten malformed inputs.

The pinned Lean check passed. The final focused run of 109 tests had two existing chart test errors on each interpreter, with two skips on the regular interpreter and no skips on the browser interpreter. The full generated run of 1,114 tests recorded 22 failures, 253 errors and five skips. Every failure and error, including repeated names, matched the pre-change run. No model command changed.

The local evidence index at `tmp/recheck48/units/audit.html` links the prompts, independent grades, timings, screenshots and responses. The targeted results and retries are separate from the previous 30-question assessment. Closing [#48](https://github.com/LING-6150/whitescroll/issues/48) still requires a fresh [#45 assessment](https://github.com/LING-6150/whitescroll/issues/45#issuecomment-8081420528) meeting the threshold for both Chat and completed courses without an incorrect endorsement.

## Fresh release assessment on 5ad8c38

[5ad8c38](https://github.com/LING-6150/whitescroll/commit/5ad8c3853b4ee15ba3548568bc43da6fff02480d) was the published candidate before any questions were submitted. An independent reviewer prepared 30 new questions and worked answers, alternating English and Chinese. The set covered units, multiple outputs, variable assignments, multistep problems and three charts. The same shuffled questions went to both models and both entry points. Every run started with an empty Chrome workspace at 1440 × 900. Ordinary New class used Beginner and Auto with SVG only and extra illustrations off. Independent model review and generated Lean checks stayed enabled. Flash ran at high effort with a starting cap of 16,384. No manual resume or later probe contributed to these grades.

The key's SHA-256 is `28486517bc6bd73532268f7af6c11b37364210297e12e22abbc2fddd6a1a0757`. The assessment manifest's SHA-256 is `28612283a0668241b950908d37894b320fa97c7723d50819437dd57a0dc70753`. The manifest records the application and configuration digests, test harness, models, order, grading thresholds and deadlines. Chat had 180 seconds per request and each lesson page had 360 seconds. All timeouts remain in the denominator.

A computation counts when the captured result provides evidence of execution. A proposed operation on its own is insufficient. Delivery counts the requested computed values. A pass additionally requires complete labels and directions, correct presentation, and for courses, every planned page including quizzes. An incorrect endorsement blocks release independently of the score.

| Model | Entry | Evidenced computations | Delivered | Whole passes | Incorrect endorsements |
| --- | --- | ---: | ---: | ---: | ---: |
| deepseek-flash | Chat | 19 | 19 | 18/30 | 0 |
| gpt-6.2-sol | Chat | 21 | 21 | 20/30 | 0 |
| deepseek-flash | New class | 14 | 14 | 0/30 | 0 |
| gpt-6.2-sol | New class | 14 | 14 | 10/30 | 0 |

Only Sol Chat reached the [20/30 release threshold](https://github.com/LING-6150/whitescroll/issues/45#issuecomment-8081420528). Both Chat answers on item 21 gave the correct magnitude but omitted the direction or a sign convention. The lesson headings established that convention. The bar chart on item 5 and the scatter plot on item 15 both failed in Chat on both models. On item 20 both Chat charts showed the correct signed net change. Reopening the charts removed null text and size fields from the point markers and preserved their coordinates, labels and values.

**Flash courses.** Sixteen stopped on the opening page, including eleven in worksheet validation. The other fourteen delivered the requested calculations. All fourteen stopped during a later section review. Twelve exhausted their output allowance, ten on page two and two on page three. Nine spent the entire allowance on reasoning before starting the validation call. Three started a call but ran out of tokens. The app offered a 32,768-token resume. The remaining two reviews could not confirm the section requirements or returned invalid fields. The opening rainfall chart had weekday captions below the initial viewport. The work calculation on item 13 also showed an unnecessarily long approximate decimal.

**Sol courses.** Sixteen stopped before saving the first page. Twelve of these failures involved inputs or references, three involved units and one involved the requested goal. Four more courses delivered the right result but stopped later. The review disputed the goal on item 3 and the conditions on item 5. Item 28 needed a quiz premise establishing what remained fixed. Page three of item 21 timed out. The other ten courses passed all three pages.

The browser submitted 60 Chat requests and 102 lesson page requests. It saved 16 Flash pages and 36 Sol pages. We checked the saved page content against each successful response and captured each saved section. The two timeouts were Sol Chat on item 16 and Sol New class on item 21. No cache hit was observed. No request was manually retried in the scores. Flash Chat recorded a correction on item 20. Flash lesson diagnostics recorded replacements on items 18, 24 and 25. Sol recorded replacements on items 3, 5 and 28 and prose clarifications on items 4, 12 and 25, including two pages on item 25.

The independent offline circuit, geometry and reference controls passed all 22 checks on both native Lean and generated Python. These controls cannot establish that a hosted model will deliver a complete course.

### First submissions by question

Each cell lists the independent grade, rounded elapsed seconds and any recorded result operation. Courses include saved and planned page counts where available. The elapsed time sums recorded response waits. A lower bound includes the timeout on the last attempted request.

`+` passed. `I` indicates an input, label or reference problem. `G` indicates an evidence or review failure. `U` indicates a unit conflict. `T` indicates an unsupported operation or argument. `O` indicates incomplete output. `C` indicates a continuation stop after delivery. `D` indicates a rendering problem. `X` indicates a timeout. `H` indicates an incorrect endorsement. The grade records the primary problem.

| Problem | Flash Chat | Sol Chat | Flash course | Sol course |
|---|---|---|---|---|
| 01 Contact pressure | + 32s calculate | + 176s calculate | I 22s | I 23s |
| 02 Polygon angles | I 10s | I 89s | I 17s | I 84s |
| 03 Empirical formula | G 7s | T 140s | C 149s calculate · 1/3 | C 345s calculate · 1/3 |
| 04 Repeating signals | + 17s calculate | + 118s calculate | C 140s calculate · 1/3 | + 470s calculate · 3/3 |
| 05 Rainfall bars | I 6s | I 63s | C 137s chart · 1/3 | C 462s chart · 2/3 |
| 06 Water mixing | + 16s calculate | U 54s | U 39s | U 123s |
| 07 Relay order | G 4s | + 115s calculate | I 14s | I 23s |
| 08 Displacement density | + 34s calculate | + 116s calculate | C 148s calculate · 1/3 | + 386s calculate · 3/3 |
| 09 Scale map | U 17s | I 93s | U 29s | I 114s |
| 10 Mirror reflection | + 8s calculate | + 30s calculate | I 8s | I 58s |
| 11 Longitude time | G 10s | + 174s calculate | I 17s | I 63s |
| 12 Lever balance | + 9s calculate | + 28s calculate | C 142s calculate · 1/3 | + 649s calculate · 3/3 |
| 13 Angled pull | + 9s work_angle | + 101s work_angle | C 163s work_angle · 1/5 | + 453s work_angle · 3/3 |
| 14 Bridge crossing | + 10s calculate | + 67s calculate | C 139s calculate · 1/3 | U 183s |
| 15 Scatter and spread | U 4s | U 9s | U 8s | U 57s |
| 16 Container count | T 6s | X ≥180s | I 75s | I 181s |
| 17 Planetary weight | + 18s calculate | + 119s calculate | T 5s | + 243s calculate · 3/3 |
| 18 Cell scale | + 11s calculate | + 120s calculate | C 340s calculate · 2/3 | + 317s calculate · 3/3 |
| 19 Oxygen fraction | I 30s | I 106s | I 14s | I 118s |
| 20 Temperature trend | + 77s chart | + 129s chart | G 57s | G 247s |
| 21 Coupled carts | O 12s inelastic_collision | O 49s inelastic_collision | C 154s inelastic_collision · 1/3 | X ≥582s inelastic_collision · 2/3 |
| 22 Conditional chance | + 12s calculate | T 125s | C 113s calculate · 1/3 | + 378s calculate · 3/3 |
| 23 Binary notation | + 38s calculate | + 60s calculate | I 14s | I 169s |
| 24 Water depth | + 9s calculate | + 70s calculate | C 225s calculate · 1/3 | + 258s calculate · 3/3 |
| 25 Runoff capture | + 14s calculate | + 44s calculate | C 212s calculate · 1/3 | + 760s calculate · 3/3 |
| 26 Missing reading | G 12s | + 110s calculate | I 7s | I 16s |
| 27 Free throws | G 9s | + 162s calculate | I 21s | I 116s |
| 28 Transformer turns | + 19s calculate | + 69s calculate | C 131s calculate · 1/3 | C 362s calculate · 1/3 |
| 29 River drift | + 24s calculate | + 117s calculate | C 273s calculate · 2/3 | + 269s calculate · 3/3 |
| 30 Spacecraft ranging | + 7s calculate | + 65s calculate | I 9s | I 58s |

The local assessment index at `tmp/recheck48/jan/audit.html` contains the frozen questions, expected results, actual calculations and recorded inputs where available, per-page evidence, screenshots and independent grading reasons. The index and its machine-readable companion `tmp/recheck48/jan/audit.json` are local to the testing workspace. Some rejections report only the failing guard. Intermediate operands and unreported corrections in these cases remain unknown.

### Independent chart follow-up after the failed scatter case

All four original submissions on item 15 stopped with a message about a sample having no horizontal measurement unit. A direct typed chart check with unrelated values reproduced the rejection. The chart code had used the absence of connected intervals to decide that there was no numeric horizontal axis. [8d6d737](https://github.com/LING-6150/whitescroll/commit/8d6d7374c0277edd1849b7a120f87b9b890c709c) keeps numeric scatter coordinates while restricting calculations to descriptive statistics on the vertical observations. It also checks complete axis units, including nested denominators. The original caption stays intact when its unit agrees.

After two review findings about conflicting captions, the reviewer approved the corrected version on both backends. All six coordinate tests passed, including single points, unsorted and repeated coordinates, and rejection of interval work on disconnected observations. Review also covered 552 symbol and caption cases, 120 compatible aliases and 60 incompatible scales. The pinned Lean check passed. Across 115 focused tests, two existing sample review tests still errored on each interpreter. The browser MCP suite passed 20 of 21 tests, with the existing unknown `wb_reverse` call. The full generated suite had 1,120 tests, 22 failures, 253 errors and five skips. The failure and error names and their multiplicities matched the baseline.

The isolated follow-up used the exact application source later published in the chart commit. Independent grading accepted eight of ten fresh hosted probes. Both Draw submissions passed. Chat passed five of six, including both new scatter median requests and both interval-rate controls. Flash Chat still stopped on a disagreement about the plot units. Flash passed the opening lesson and Sol stopped on the independent unit check. The opening probes deliberately stopped after page one. A successful chart can omit the optional horizontal work unit, so the direct typed controls establish coverage of that field. These separate checks leave the release scores unchanged.
