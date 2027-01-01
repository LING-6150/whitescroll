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
