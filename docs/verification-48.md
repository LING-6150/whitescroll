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
