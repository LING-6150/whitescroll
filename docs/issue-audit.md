# Whitescroll issue review, 26 December 2026

See the [30 December closure review](#independent-review-of-the-published-revision) for the latest GitHub decisions and the remaining checks. The tables below record the state at each earlier revision.

## Independent checks on published main

The issue review used an isolated archive of [56a5249](https://github.com/LING-6150/whitescroll/commit/56a52495cdb34b54b95444b68a7dada793e1ef3f). Independent agent testing is sufficient for issue closure under the approved review criteria. Agents started without development history, recorded their first attempts and kept failures in the results. These checks do not measure human learning or adoption. The local plot, circuit, calculation and sketch changes were outside this archive. GitHub confirmed that #53 and #54 were closed as completed by LING-6150. Issues #1, #45, #46 and #48 remained open.

[Reversible experiments (#53)](https://github.com/LING-6150/whitescroll/issues/53) passed independent acceptance and was closed. The reviewer recorded predictions for unfamiliar examples before reading the implementation or test fixtures. Six fresh Chrome scenarios passed with real Kokoro playback. The cases covered the original series circuit, reversed order, changed ratings, a switched branch, a quadratic sample and a motion graph. The reviewer checked comparison values, correct and incorrect predictions, skipping, cancellation, changes of selection, late responses, exports, undo, ink and resumption of the interrupted sentence. The measurement API rejected 55 invalid requests. A switch label in the comparison still uses an identifier where the display name would be clearer.

The reviewer verified six earlier class recordings, including both providers. In a separate new DeepSeek recording, page three aborted and the test server returned HTTP 503 for speech before the interaction. That run supplied no end-to-end pass. A separate browser harness initially failed during Lean fixture setup before any model call. The five fresh comparison checks passed with DeepSeek using the server's existing native Lean build and with Sol using the generated rules. Both used the measurement tool and returned 1 A for the original circuit after closing the 0.75 A comparison.

### First visits

[First use (#54)](https://github.com/LING-6150/whitescroll/issues/54) passed the isolated trial and was closed. Five isolated agents independently followed the English or Chinese README on Windows with Chrome and Python already installed. The table gives elapsed seconds. Opening includes reading, setup and building. The last two columns start at the visible trial. Timings include automation and recovery from missed clicks. Several agents first looked for a text button where the UI uses an Examples menu.

| Visitor | README | Build | README to open | Open to change | Open to return |
| --- | --- | ---: | ---: | ---: | ---: |
| A | English | 0.62 | 42.40 | 24.60 | 28.59 |
| B | Chinese | 0.65 | 37.71 | 23.09 | 27.18 |
| C | English | 0.62 | 25.56 | 26.17 | 26.39 |
| D | Chinese | 0.73 | 24.93 | 24.51 | 28.09 |
| E | English | 0.74 | 31.44 | 20.03 | 24.86 |

All five explained that increasing total resistance from 12 to 16 Ω at 12 V lowers current from 1 to 0.75 A and produces two 6 V drops. Each gave a reason to try a different problem, such as testing a prediction with a different input. The README disclosed the answer. The independent reviewer also verified 16 offline alternatives, 16 rejections of foreign inputs, 28 bilingual responses and 80 local README links. The two packaged lessons matched normal class exports with their original prompt replaced by the first heading. The earlier export study produced three complete classes in twelve attempts. On the published archive, offline Chrome made zero HTTP requests. The local static site passed all six mouse and touch checks at widths of 320, 390 and 1280 pixels. These tests did not cover macOS, Linux or every provider and billing configuration.

The same visitors also opened the static site in fresh Chrome profiles. They chose or drew the downhill direction in 16.80, 14.02, 7.21, 13.02 and 17.48 seconds respectively. All explained why friction opposed the uphill slide. One agent tested a deliberately wrong answer in another profile and distinguished the dashed prediction from the corrected arrow. The README trailer had already described this direction, so the result measures interaction only.

### Remaining failures

The [latest DeepSeek recovery checks](deepseek-confirmation-audit.md#follow-up-on-deepseek-recovery) extend the [object recognition trials](deepseek-confirmation-audit.md#object-recognition-and-incomplete-calculations). DeepSeek completed seven controlled continuations and displayed the correct result throughout a live heat class. Both providers passed the circuit round trip. In the private sketch, the DeepSeek reviewer missed two text marks despite reporting full coverage. The application withheld that drawing. DeepSeek also declined a valid unit quote in isolation. Keep #46 and #48 open pending broader acceptance.

The [DeepSeek confirmation audit](deepseek-confirmation-audit.md) compares the original failures with a separate Lean and API experiment. The [local follow-up](deepseek-confirmation-audit.md#working-tree-follow-up) records subsequent browser and API trials separately. Both models completed three numerical classes on the second local build. The same working repeated on each page and two further DeepSeek numerical classes stopped before completion.

- [Editable sketches (#1)](https://github.com/LING-6150/whitescroll/issues/1) passed all 12 relationship fixtures and all 24 fixed placements. The reviewer rated 96 Chrome views before comparing warnings. The audit detected 20 of 32 serious readability problems (62.5%, target at least 90%). It flagged 4 of 64 normal views (6.25%). It missed overprinted Chinese text and small English text. Marquee selection also missed visible arrowhead wings and highlighter edges.
- [Draw Auto (#46)](https://github.com/LING-6150/whitescroll/issues/46) completed 15/16 DeepSeek and 16/16 Sol submissions across Draw and Chat, with 59 and 58 API calls. The masked parallel circuit and eclipse passed on both models. DeepSeek supplied the same junction on two independent branches in a switched circuit. In separate controls its private sketch failed before drawing. Sol drew and excluded the private content from the exported file. No privacy leak was observed.
- [Correctness (#48)](https://github.com/LING-6150/whitescroll/issues/48) and [the roadmap (#45)](https://github.com/LING-6150/whitescroll/issues/45) still miss the shared acceptance criteria. Both providers answered three fresh numerical questions correctly in Chat. Sol completed all three corresponding ordinary classes. Each class repeated the same calculation answer on each page. DeepSeek stopped on pages six, six and three because of invalid calculation fields or disputed units. These targeted checks cannot replace the independent 30-question evaluation.

Local reports, the five visitor sessions and fresh model traces are under `tmp/isolated75/`. Open `review.md` there for the evidence index. The [Lean and Linglib audit](duplication-audit.md) covers the committed integration. [PR #62](https://github.com/LING-6150/whitescroll/pull/62) records earlier checks.

## Physical ownership and display for #46

The [MCP readings](mcp.md) now separate the physical owner and part type from the requested display. A branch can have its own passive connection and still require a visible symbol or label. Conversely a request for plain lines cannot split a shared object. The [Lean predicates](lean-runtime.md) check both requirements. An API clarification that changes a decision while supplying a missing quote is rejected.

Three builds used the same ten Draw requests and one exploratory Chat case per provider. All were diagnostic repeats. The earlier [blind results](#connector-ownership-for-46) stand.

* On M (`3a062fed9206e19f`), the reviewer accepted all 22 browser results. Additional controlled tests found two incorrect approvals by DeepSeek before rendering. The ownership excerpt omitted a later measurement requirement. The confirmation call had no access to that sentence.
* On N (`22f9623ca19e82d6`), independent physical readings used the entire request. Both models protected instrumented connections in both display conditions. DeepSeek nevertheless published one incorrect network after treating multiple openings as separate owners. The generic relationship reader had received the proposed node names. Sol withheld two valid plain links when two passive descriptions differed.
* On O (`7c8a46e8941a753f`), the network verifier checked unverified names in groups of competing directed terminals against a source-only inventory. For repeated terms, each physical reading must independently satisfy the same rule for an individual passive connection. Either a device, a shared owner or a required visible detail prevents reduction.

On O the independent reviewer accepted nine of ten DeepSeek Draw submissions, all ten Sol Draw submissions and both Chat submissions. DeepSeek shortened a junction name and the verifier withheld the result because its label lacked a matching source phrase. No incorrect board was published on this build.

Each model passed 22 controlled live checks, including 12 required refusals. Both kept instrumented parts, rejected extra terminal owners and preserved explicitly named terminals. Sol gave different passive subtypes in two pairs of readings. Both readings independently justified plain connections and agreed on ownership. Neither subtype was displayed. The controlled checks use synthetic proposals and are separate from the browser scores.

Test results and trace details are indexed in `tmp/confirmation/binding54review84O/evidence.md`. The full suite passed 889 checks. Two native tests and one live HTTP test skipped during discovery passed separately. Focused suites passed 67 native checks, 65 generated checks and 17 MCP checks. Headless Chrome agreed on 94 accepted and rejected field combinations.

## Connector ownership for #46

The [flow readings](mcp.md) now distinguish a connection from a device. The [Lean checks](lean-runtime.md) allow one exact overlap at a section boundary. They protect terminals, junctions, blocked devices and valve placements. An independent reading can resolve an omitted part name through a scoped quotation request. The host checks the remaining fields and repeats the full path comparison.

A reviewer froze three new bilingual Draw cases before the first submission on J (`14a88f54a087cf12`). Both providers passed all three without corrections or retries. During the seven older Draw cases, DeepSeek passed six and Sol passed seven. Both passed the exploratory Chat check. DeepSeek's remaining failure used a network with separate objects for unnamed ports. Its relationship reader returned uncertainty.

All submissions on K and L were diagnostic repeats. On K (`4a9d7b5b0164333e`), DeepSeek passed seven of ten Draw cases and Sol passed ten. Both passed Chat. The three refusals involved the reader adding a connecting part to an otherwise correct draft. Reusing one generic noun across several branches can make their separate connections look like one junction.

On L (`95130bd0b0ebe684`), the independent reviewer accepted nine of ten Draw results from DeepSeek and all ten from Sol. Both passed Chat. All 21 published boards were correct. One DeepSeek reader repeated a generic part across branches. The new ownership check withheld the diagram. The browser log retained the call and failure but omitted the returned classification, so its precise cause remains unresolved. The test logger now retains that field. All 66 browser submissions across J, K and L bypassed the response cache and recorded zero transport retries.

In the seven controlled probes per provider on L, DeepSeek passed six and Sol passed seven. Both supplied the missing quote without changing a second row. Both protected a common connection, instrumented parts and a separate regulator. DeepSeek classified one set of passive connections as devices. Both passed three additional variations each, including the corresponding description without an instruction limiting which objects to show. A single comparison does not establish why the classification changed.

The full suite passed 883 tests. The two native tests and the live HTTP test skipped during discovery passed separately. The focused suites passed 61 native tests, 59 portable tests and 17 MCP tests. The generated browser rules matched all twelve connector inputs and eight scope inputs. Local manifests, model calls, screens and review links are indexed in `tmp/confirmation/binding54review84L/evidence.md`.

## Structured flow review for #46

The hosted [flow verifier](../src/engine/intent_verification.py) keeps internal object IDs and its candidate vocabulary local. Its first call asks about the split and merge in separate, closed fields. The [MCP contract](mcp.md) asks for stop names only when a separate connection may be missing. A different reader lists the common inlet, individual paths and common outlet from the request alone. Lean checks scope coverage, source references, unique ownership and equality of the reconstructed paths. The model interprets the physical roles. A literal name can still refer to the wrong end of a system.

The earlier junction call received no graph IDs. On build F (`b3ae1d3db682bdd9`) DeepSeek reused a real inlet name at the outlet, even with no candidate labels in that call. On G (`e011ce3a0caa49a3`) both models passed all ten known Draw and Chat submissions between them. A separate controlled DeepSeek submission accepted an incomplete path after the draft vocabulary omitted a shared stop. That failure motivated the blind route reading. The vocabulary changed alongside the contract, so the runs cannot isolate an effect of hashing.

On H (`a1c35b244f837e19`) the reviewer froze three new bilingual Draw cases before seeing the results. Each model passed two. A DeepSeek network split one destination into separate objects. Sol withheld a flow with generated names for individual ports. Repeats on I (`adaa2363423598d2`) remain diagnostics. They cannot replace those first attempts.

On I the independent reviewer accepted 5/7 Draw submissions and the exploratory Chat submission from each provider. All twelve delivered diagrams were correct. Both withheld one route over a segment that could be modeled as a separate device. DeepSeek also repeated a shared boundary in the individual branches and Sol assigned names to otherwise unnamed ports. None of these four requests produced a diagram.

Both models passed the earlier fork regression in Draw and Chat on I. On a separate controlled missing-stop test, Sol restored the missing connection. DeepSeek found the stop in two readings and then omitted it during full path confirmation. The app withheld the result. Both models passed controls for a single device with two names and different devices with similar names. A remaining representational disagreement is whether a connecting segment needs its own node. Withholding a disputed graph avoids publishing an unsupported answer but still counts as a failed delivery.

Lean regeneration and verification succeeded. Full discovery passed 874 tests and skipped two native checks and one HTTP check, which passed separately. The generated partition rule matched the native and Chrome checks on all eight control inputs.

## Independent follow-up on #46 and #48

The local builds below include unpublished changes on top of [a30cbca](https://github.com/LING-6150/whitescroll/commit/a30cbca0eeaf7e9ed70dc6fa3690f6c3649d5084). Reviewers wrote their cases and keys before seeing the implementation. They graded masked Draw screenshots and visible Chat answers independently of the development work. Fresh Chrome contexts used DeepSeek Flash with native Lean and GPT-6.2 Sol with generated guards. Both the model and the backend vary, so these scores cannot isolate the effect of either alone. Every submitted failure stays in its original denominator.

| Build and scope | DeepSeek Flash | GPT-6.2 Sol |
| --- | ---: | ---: |
| A · `20992dbd5e0ed751` · new Draw cases | 6/6 | 6/6 |
| A · new Chat calculations, all requested results correct | 4/6 | 4/6 |
| B · `50d35371a1c46218` · new terminal controls | 0/3 | 0/3 |
| B · selected chart repeats | 3/3 | 3/3 |
| C · `99f510acbb932a0b` · same terminal controls | 1/3 | 2/3 |
| D · `4e06edf020fbba86` · same terminal controls | 2/3 | 3/3 |

### Why #46 stays open

The initial six diagrams per model passed. A separate DeepSeek repeat still omitted a shared segment. The updated [flow check](../src/engine/intent_verification.py) compares complete ordered routes and can recover a missing junction after two source readings agree. Both models preserved the previously missing segment on C and D in Draw and Chat. DeepSeek needed one verified correction in Draw on both builds.

On B the MCP validator routed terminal readings through an unrelated schema. The failure affected five of eight Draw submissions including repeats. The other two blank boards had uncertain readings. C separated terminal records from edge lists. D added a single clarification when the same name filled both positions. The remaining DeepSeek control started with correct routes. Its second reading combined multiple physical stops into each label, which failed the source check and left the board blank. A correct draft alone earns no credit.

### Why #48 stays open

All twelve first attempts invoked a tool. Eight supplied every requested result. The other four withheld the answer. The independent scores remain separate from subsequent diagnostics. The chart renderer now derives the signed difference and relative change from the same original measurements and keeps the difference visible when the starting value is zero. On B, Sol withheld both older development charts after the planner supplied numeric positions for named categories. On D both models supplied both charts. Controlled live checks on D restored labels on one-based positions, rejected a changed ordinate and confirmed a missing shared junction on both providers. Sol also confirmed a change from derived bars to direct readings. DeepSeek withheld it when a later reading omitted the requested comparison.

In the multi-result path, the target check recognized separate requested quantities. The planner still offered the single-result calculator even after the local grammar had excluded it. A DeepSeek draft attached a measurement unit to a percentage. The app withheld that result, then displayed a misleading missing-tool message when the correction selected the same disallowed operation.

On D the reviewer accepted 2/4 Chat repeats from DeepSeek and 3/4 from Sol. Build E (`de5217872a309cd7`) uses the same worksheet-only scope for the correction menu, provider tools, grammar and validator. Both providers passed the repeated chart comparison. Both withheld the other request for separate quantities in different units. DeepSeek treated a computed answer as an input to a different equation. Sol supplied no operation. Neither result reached the board. These four checks are diagnostics. They do not replace the paired 30-case acceptance run or the classroom review.

A separate controlled test on E started with a single-result draft for a supported calculation. Both models replaced it with a worksheet and delivered both requested values with their own units in Draw and Chat. The first test harness looked for a private intermediate field after rendering. Four fresh submissions verified the actual answer lines and drawing labels. These controlled checks isolate the correction path and carry no credit toward unseen-case scores.

Verification on E ran 872 tests. The generated profile passed 869 and skipped two native tests and an isolated HTTP check. All three passed separately. Lean regeneration and verification succeeded. Native and generated chart checks agreed on forward and reverse changes, a zero baseline and a request without a calculation. The independent reviewers recommended leaving both issues open.

The remaining work is to represent several separately labeled results that need different arithmetic chains, bind each one to its source operands and units, and verify the entire set before displaying any result. A single worksheet output cannot certify an unrelated second quantity. The next independent evaluation must also cover direct inlets, direct outlets and shared junctions without supplying any of the earlier case text.

## Independent Draw and calculation review

On 26 December two agents independently set the cases and expected results, then scored the visible output. Both recommended keeping their issue open. The tests used the local workspace over [a30cbca](https://github.com/LING-6150/whitescroll/commit/a30cbca0eeaf7e9ed70dc6fa3690f6c3649d5084). The frozen manifest `9a41abb08b284d57` covers 171 files, including unpublished changes. These are workspace results. Each first submission used a new 1440 × 900 Chrome context with application response caches cleared. DeepSeek Flash used native Lean. GPT-6.2 Sol used generated guards.

| Independent checks | DeepSeek Flash | GPT-6.2 Sol |
| --- | ---: | ---: |
| Draw with explanations masked | 7/8 | 8/8 |
| Chat with all requested results correct | 3/8 | 4/8 |
| Ordinary New class correct through the last page | 1/4 | 1/4 |

### Draw and shared connections

Both models passed three circuit cases and four eclipse cases. The masked diagrams preserved the open branch, current direction and polarity. The solar and lunar diagrams showed the requested boundaries with and without partial shadow. Direct MCP checks passed 59 cases per protocol generation on each backend, including 22 expected rejections, renamed objects, measured spheres and flat screens.

DeepSeek omitted the pipe from a source to a distinct fork. It made the source itself the fork, producing five nodes and five arrows. Sol kept six of each. The first DeepSeek tool arguments already contained the omission. In that build, the [flow reader](../src/engine/intent_verification.py) excluded shared pipes and endpoints, and the comparison removed shared nodes from both sets of paths. The remaining branches agreed even with an entire connection missing. A fresh DeepSeek retry drew the missing connection. A Chinese paraphrase produced the right routes, but the independent reading failed schema validation and no diagram appeared. A separate direct split at the source rendered correctly. None of these follow-ups changed the score.

Both providers passed the separate layout, photo, cancellation and late response controls. Moving a lamp updated only its incident wires. Undo, redo and reimport preserved the circuit while export excluded a private follow-up. The same application files also passed both private sketch and export checks in the preceding run.

The next check should compare the ordered shared paths and junctions separately from the devices on each branch. Let the model identify where the split and merge occur, including whether either coincides with an endpoint. Check that structure against the proposed routes before rendering. A genuine direct split at the source must remain valid.

### Calculation coverage and page reviews

The reviewer froze 30 paired prompts. After finding reproducible failures, we limited this diagnostic run to the first eight in Chat and the first four in Beginner New class with automatic length, SVG off and extra images off. Both class submissions for the longest prompt dropped its final question mark at 200 characters. All words and quantities reached the API. These partial results cannot establish either [30-case release threshold](https://github.com/LING-6150/whitescroll/issues/45#issuecomment-8081420528). No visible false verification was found in the sample.

| Entry | Calculation tool called | All requested calculations delivered | Correct through completion |
| --- | ---: | ---: | ---: |
| DeepSeek Chat | 8/8 | 3/8 | 3/8 |
| Sol Chat | 8/8 | 4/8 | 4/8 |
| DeepSeek New class | 4/4 | 2/4 | 1/4 |
| Sol New class | 3/4 | 1/4 | 1/4 |

* Both models withheld an answer after two inconclusive readings of renamed, case-sensitive variables. Both calculated only one of two requested statistics. DeepSeek also mixed length units in a proposed area calculation. The final check suppressed that result. Sol converted the units correctly.
* Both models withheld a calculation requiring rounded results with different units. In another case, Sol drew both bars and reported that the percentage was undefined at a zero baseline. It omitted the requested absolute change. DeepSeek withheld the chart.
* Both models completed the motion class with correct results and quiz answers. Each made 18 model review calls over six pages. The totals including generation were 28 calls for DeepSeek and 24 for Sol. The circuit class timed out for DeepSeek on page five of eight. Sol rejected the first page during goal review. In the combined plot and percentage class, DeepSeek supplied arithmetic alone and Sol proposed an unregistered operation.

Preserve a case-sensitive mapping from source quantities to formula inputs, and require evidence for every requested output, unit and rounding instruction. Reuse a verified calculation across unchanged pages with the same source, operands and requested results. Invalidate that evidence when any binding changes. Keep failures visible and include them in the release denominator.

All 97 focused regression tests passed with generated rules and with native Lean. The native test runner reached its time limit after 63 passes. The remaining 34 tests passed in a separate native run. The local evidence index is `tmp/confirmation/binding54review83A/evidence.md`. The independent verdicts and answer keys are under `tmp/independent83/`. The reviewed questions are now development cases.

## Prior paired acceptance evidence

The [paired board test](https://github.com/LING-6150/whitescroll/issues/55) on frozen build `dbb7d87a4f97c369` missed the release threshold on DeepSeek Flash. Each entry needs at least 27/30 and zero hard errors. The table counts the first submission in a fresh Chrome profile, including blank boards and rejected results. Each submission used the named model with the response cache cleared. A submission can make several API calls.

| Model and entry | Connections | Plots | Annotations | Independent | Total | Hard errors | API calls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| DeepSeek Flash Draw | 8/8 | 8/8 | 7/8 | 4/6 | 27/30 | 0 | 119 |
| DeepSeek Flash Chat | 8/8 | 7/8 | 6/8 | 4/6 | 25/30 | 0 | 113 |
| GPT-6.2 Sol Draw | 8/8 | 8/8 | 7/8 | 4/6 | 27/30 | 0 | 114 |
| GPT-6.2 Sol Chat | 8/8 | 8/8 | 8/8 | 4/6 | 28/30 | 0 | 114 |

The development review scored each shuffled board with the explanations hidden before checking the full view. A separate AI reviewer wrote six new tasks, sealed the questions and grading criteria before the run and scored the masked independent boards before seeing the full images. No submission was rerun for credit. The baseline used Chrome 159.0.8154.112 and the candidate used 159.0.8154.113 at 1440 × 900. The local report, CSV, source snapshots and call records are under `tmp/confirmation/binding54release73A/`. The matched baseline is available for DeepSeek only.

DeepSeek withheld four development boards. Chat rejected a long axis label before asking for clarification, received an invalid annotation response and could not confirm a split verb. Draw could not confirm links between sentence versions. On the independent tasks both entries stopped on a relation diagram and a quantitative display. The failures included a disputed connection, missing exit labels, an invalid tool call and a calculation whose supported formats could not express the requested display. Sol withheld one development annotation when a link could not be confirmed. Both models missed the same two independent tasks in each entry. They required a joint condition on signals and a dimensioned display of lengths and their overlap. DeepSeek ran native Lean and Sol used the generated rules. Neither provider needed a transport retry. The independent review was by an AI agent.

### Format clarification checks

The following tests used fresh API calls on later builds. They do not replace the paired review above. On build `0dd63cc0aa35e4da`, DeepSeek rendered 16 of 16 targeted boards in 61 calls. Sol rendered 13 in 54 calls, withholding one unnamed series and two uncertain annotations. Render counts measure completion only. One DeepSeek board showed a state in a different color than its caption. In separate ambiguity checks, nine of ten responses explicitly reported uncertainty. Each triggered one clarification and remained unresolved. One malformed response stopped at schema validation.

On build `098606c6a6f6044d` each model rendered seven of eight chart requests. Both missed a series with a long legend. DeepSeek also failed three separate abbreviation checks when the supplied evidence was not a contiguous source excerpt.

Build `ba9238107ec5caa7` checks rejected names and axis labels together. Each model passed all ten typed input checks, including incompatible scales, mandatory wording and four cases that must stop before any API request. Both also corrected a bad axis paired with a blank or long name without changing the samples. On two ambiguous requests per model, native Lean recognized the uncertain reading before one fresh API call. Each second reading stayed uncertain and the system withheld the chart.

| Model | Typed input checks | Combined corrections | Ambiguity checks | Controlled model drafts | Chrome completions |
| --- | ---: | ---: | ---: | ---: | ---: |
| DeepSeek Flash | 10/10 | 2/2 | 2/2 | 2/3 | 7/8 |
| GPT-6.2 Sol | 10/10 | 2/2 | 2/2 | 3/3 | 8/8 |

DeepSeek altered one prescribed draft and then supplied a legend absent from the source. The exact quote check rejected it. In a separate Draw submission an interval endpoint had two values. Two additional operand readings did not establish a valid repair. Neither model needed a transport retry. Native Lean, generated Python and Chrome agreed on 30 inputs for both label rules and 20 uncertainty cases. The local records are under `tmp/confirmation/binding54format74C/`.

## Previous paired acceptance evidence

The frozen local build `7EF29393BF3AFE52` met the [paired acceptance criteria](https://github.com/LING-6150/whitescroll/issues/55) on DeepSeek Flash. Each entry used 24 exposed tasks and six new tasks from a separate agent. The reviewer recorded observations from the masked images before checking the full images for contradictions. The table counts first submissions, including failures. The API can make several calls during a submission.

| Entry | Connections | Plots | Annotations | Independent | Combined | Hard errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Draw | 8/8 | 8/8 | 8/8 | 6/6 | **30/30** | 0 |
| Chat | 8/8 | 6/8 | 8/8 | 6/6 | **28/30** | 0 |

One Chat plot failed argument validation and one timed out. The reviewer noted that the full screenshot for one Chat graph clipped most of the question above the graph. All required marks and labels were visible. One independent Chat submission recorded a provider transport retry. No submission was rerun for credit. The local evidence, including the archive and per-request records, is in `tmp/confirmation/candidate50/`. This was an independent AI review. The separate calculation study in #45 remained outstanding at that point.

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

The [numerical release gate](https://github.com/LING-6150/whitescroll/issues/45) remains open. On 25 December 2026, the frozen application at [bcfe368](https://github.com/LING-6150/whitescroll/commit/bcfe3683a319863604667ac6c8866f8efd6e359f) ran the same 30 new bilingual science and maths questions in each entry on both providers. The answer table was prepared by AI and frozen before submission. These scores predate the current release candidate. The incorrect calculations below prevent acceptance.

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

These targeted runs used different sample sizes and previously tested questions. They leave the 30-question scores above unchanged. Retain the intermediate runs in `tmp/confirmation/binding54a/` and `binding54b/`, including a false approval under each earlier review method. The final targeted report, traces, screenshots and input hashes are in `tmp/confirmation/binding54c/`. A fresh independent run remains outstanding.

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

In 18 separate live API checks, both providers caught calculations in prose and captions, supplied a calculator call when a draft incorrectly claimed missing inputs, corrected a selected value and rejected swapped inputs. These checks used synthetic proposals and individual pages. The independent class and chart requirements in [#45](https://github.com/LING-6150/whitescroll/issues/45) and [#48](https://github.com/LING-6150/whitescroll/issues/48) remain open.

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

These are targeted development checks on reused prompts. Keep the earlier failures in their original totals. The independently frozen 30-task answer key, complete paired courses and evidence after edits are still outstanding for [#45](https://github.com/LING-6150/whitescroll/issues/45) and [#48](https://github.com/LING-6150/whitescroll/issues/48). The source manifests, uncached request records, screenshots and per-case checks are under `tmp/confirmation/binding54outputsG/`.

### Browser follow-up

The first illustrated Chat reply on a blank board now fits the completed question and sketch together in automatic mode. The initial change still allowed expanding the writing area to reset manual zoom. Both providers reproduced that reset. The browser follow-up `183644e5fe412496` changed only `web/app.js` and `web/board/viewport.js` relative to the preceding app manifest.

Each provider ran three fresh Chrome submissions. The automatically fitted question, grid and result were visible at 1440 × 900 and after resizing to 390 × 844 and back. The narrow view made small type difficult to read. A manual zoom of 69% stayed at 69% through a separate illustrated reply and the same resize sequence. This covers a first reply on an empty board. Crowded boards, exports and touch interactions still need separate checks. See `tmp/confirmation/binding54viewportI/` for the recorded transforms and screenshots.

### Offline examples and first visit

The two saved examples came from **New class** in Chrome with DeepSeek Flash, SVG enabled and image generation off. Three out of twelve initial model runs produced complete exports. Two were circuits. The trial uses one circuit and one energy worksheet. Each went through the class exporter and import validation. The first page heading replaces the original prompt in the shared title. Neither the session nor the test harness is bundled. Build inputs are in [the example catalog](../web/demo/examples.json). The [packager](../src/demo.py) computes 16 alternatives through the registered measurement tool.

On Windows with Python 3.14.6, a clean source archive with the candidate changes built the standalone file with `python -B -S -m src.trial` in 0.825 seconds. The same environment ran `python -B -S -m src.server check --no-model`. Chrome opened the file offline in 0.56–0.61 seconds at 320 × 568, 390 × 844 and 1280 × 800. The automated first comparison and return took 1.48–1.76 seconds from navigation, including opening. The earlier build took 0.501 seconds to package and 0.615 seconds to open on desktop. It had no circuit. These are machine timings. They exclude installation and reading the instructions.

All three offline runs switched diagrams, compared two presets per selection, kept the original lesson data and reloaded with zero HTTP requests. Desktop replay resumed on the interrupted sentence. Seven unsupported or stale requests per viewport were refused. The hosted build under `/whitescroll/` passed mouse and emulated touch checks at all three sizes, including cancellation, drawing, a wrong guess, correction, continuing uphill and restoring an existing class. The subsequent link check in `tmp/confirmation/binding54samplesP/links.json` resolved 38 local references in the English README and 34 in the Chinese README. The local artifacts are under `tmp/confirmation/binding54samplesJ/` for baseline and generation, and `tmp/confirmation/binding54samplesM/` for the candidate builds and browser results.

### Model clarification and review

The following runs use synthetic inputs. Each directory is under `tmp/confirmation/`. The API checks for invalid formats start at the boundary with a deliberately invalid proposal. They exercise live clarification and statement review. The separate browser checks start from a new class.

* In `binding54samplesN/` DeepSeek accepted a generic calculation after a diagram changed. The measured review now requests named inputs and compares them with the bound diagram. In `binding54samplesO/` both providers rejected the four inconsistent reviews and returned the four matching results. Both completed the circuit. DeepSeek blocked the energy class on a bracket placement error. Sol completed it.
* In `binding54samplesP/` the English and Chinese qualitative checks accepted four plain explanations and rejected four containing unsupported calculations. In `binding54samplesQ/` DeepSeek blocked both ordinary prose controls, although two separate fresh prose requests succeeded. Sol completed both controls. These outcomes limit what the isolated checks establish about lesson generation.
* The first format run in `binding54samplesQ/` met 11 of 12 expectations. Sol returned null for the assigned layout. The clarification now tells the model which values the app assigned. In `binding54samplesR/`, DeepSeek Flash with native Lean and GPT-6.2 Sol with generated guards met all 12 expectations and all four additional fixed-layout checks without transport retries. Each corrected English and Chinese tags, skipped clarification on a valid format, corrected a mixed page in one request and selected a calculator for a missing declaration. Both blocked a spreadsheet-only request and a picture-only request in a text lesson. Sol declined at clarification. DeepSeek proposed an incompatible alternative each time and the independent statement review rejected it.
* Both providers completed the browser circuit in Q. In R, Sol completed it again. The changed circuit gave 0.75 A and two 7.5 V drops. The first DeepSeek browser connection failed before reaching the API. The fresh run stopped on an invalid resistance reference after a component request. Both providers rejected the stale secant, returned slope 4 for the matching one and asked for the missing mass. Sol completed the qualitative lesson. DeepSeek blocked it at statement review.

The R suite passed 741 checks and skipped three requiring the live service or native runtime. All three passed in a separate 25-check run. The 17 MCP tests also passed under the configured application Python. These totals overlap. First-time user observations and independent release testing remain outstanding.

### Series diagrams and qualitative lessons

The local runs below used DeepSeek Flash with native Lean and GPT-6.2 Sol with generated guards. All inputs were synthetic. Run directories are under `tmp/confirmation/`.

The first diagnostic run, `general60baseline/`, showed that DeepSeek's rejected explanation and quiz both contained a computed multiplier written in words. In `binding54general60A/`, one ID correction used dictionary order instead of path order. In `binding54general60B/` the proposed ID sequences passed, but a shortened review fixture exposed an unintended request to expand incomplete prose. The ordinary lesson path now requests shortening only for excess length. Early prose tests also exposed incomplete replacements, a rejected second calculation and a test harness error that left icon IDs in the card text. Those attempts are recorded separately.

In `binding54general60C/`, the frozen source and web asset digest starts with `af47956ba0e450b5`. The following checks cover different layers and have separate denominators.

| Check | Result |
| --- | --- |
| Format clarification | Both providers met all six expectations each, including refusal of a spreadsheet-only request. |
| Circuit and prose boundaries | 18 of 18 expected outcomes. Each provider confirmed IDs for two invalid resistance formats, skipped clarification for a valid map and blocked reversed amounts, a changed valid assignment and a rating on a terminal. Both replaced conflicting English and Chinese explanations and passed both reviews. Both discarded a wrong prose result and called the calculator for the requested division. The starting drafts were deliberately invalid. No API responses were replayed. |
| Direct lesson generation | 13 of 14 completed. DeepSeek returned malformed JSON in an English explanation. The parser rejected it without requesting a format correction. Both providers completed a three-resistor example, a Chinese series circuit and a conceptual quiz after a measured study. |
| Isolated HTTP lessons | Seven of eight expectations met. Both asked for missing mass and completed the conceptual quiz and Chinese explanation. DeepSeek blocked a separate English explanation at statement review. |
| New class in Chrome | Both completed the measurement change to 0.75 A and two 7.5 V drops. Sol completed the class and export. DeepSeek blocked its third slide on the requested goal and conditions, and the incomplete class could not be shared. |
| Local checks | The main suite passed 747 tests and skipped three. All three passed in the 31-test native and HTTP run. The 17 MCP checks also passed separately. The totals overlap. |

### Editable sketch checks

The `fixed-editor-suite/` run under the same directory used the sketch parser and the browser's Chat sketch renderer with fixed inputs, without a model. All 12 cases passed 23 checks each in Chrome. Ten had directed bindings and two used legacy coordinates. Cases included vertical, horizontal, diagonal, split and merging paths, repeated icons, English and Chinese labels and nearby free arrows. The checks compared IDs, direction, arrowheads, offsets, text, independent label movement, group motion, detached single-label copies, copies with internal links, deletion, undo, redo and persistence. The reload comparison uses the serialized board, since JavaScript omits undefined properties during saving. The first three-case pilot compared runtime properties directly and reported differences on reload. The expanded pilot and the full run compared the saved representation and checked the copied relationships before saving.

The first four fresh Chat attempts under `owners/` had two correct sets of explicit bindings. Both providers produced the repeated-icon chain with distinct owners, followed the middle icon and passed undo and redo. The initial test profile incorrectly reset the board on reload, so those runs give no persistence evidence. Both providers rejected the Chinese plant-parts sketch on one of the three name checks. The separate `icon-review-*/` tests used the existing Roots, Plant and Leaf catalog entries in the same positions. Both models accepted the whole plant, and both rejected Plant for a requested stem. These are controlled comparisons. The original Chat failures did not identify the mismatched item.

A fresh four-request run under `ownersPersist/` initialized the isolated browser shelf only on first use. Sol completed the repeated-icon sketch, moved the icon with both links and its label, undid and redid the change and preserved the entire board through reload. DeepSeek returned an invalid drawing command for that sketch. Both again blocked the plant-parts sketch. None of the eight live requests used a cached response or transport retry. These checks do not establish the proposed independent readability scores or the 24 selection-edit scripts.

### Illustration review and board placement

The library now includes a separate stem illustration. The first browser run in `tmp/confirmation/binding54catalog61A/` completed 10 of 12 submissions. Build B completed 12 of 12, but a controlled check found that DeepSeek accepted a whole plant for a requested part when offered a limited choice of names. The [catalog review](lean-runtime.md#guard-audit) now considers every name and requires two readings to agree on a change.

The following results come from `tmp/confirmation/binding54catalog61C/`, with asset digest starting `b24f36819884febd`. DeepSeek Flash used native Lean and GPT-6.2 Sol used the generated guards. All provider checks used fresh calls without transport retries.

| Check | Result |
| --- | --- |
| Format clarification | 12 of 12 expected outcomes across both models. Both corrected English and Chinese output tags, left valid formats alone, clarified mixed lesson fields together and called the calculator after a missing declaration. Sol declined the spreadsheet-only request at clarification. DeepSeek's proposed alternative failed statement review. |
| Catalog choices | 10 of 10 controlled outcomes with live reviews. Each model corrected three proposed assignments, kept a valid one and refused a missing subject. |
| Live sketches | Draw completed 6 of 6 and Chat completed 5 of 6. Sol Chat stopped at a connection mismatch before any icon change. The trace cannot distinguish a bad connector from an incorrect review. Each completed submission preserved label ownership, directed links, movement, undo, redo and reload. Draw exports kept the bindings and Chat content stayed out of class exports. |
| Fixed placement | 24 of 24 passed in isolated Chrome with two stdio clients. Six moves changed only the target, six already aligned targets stayed put, six invalid or obstructed requests failed safely and six stale or duplicate writes were refused. Checks covered exact text, units, persistence and undo for successful moves. The pilot used incorrect coordinates for an aligned target and read the saved page index during live navigation. The full suite used independently calculated positions and checked the active page in the UI. |
| Library and offline trial | Both stdio handshakes exposed 46 tools and 51 illustrations. Chrome checked bilingual search, insertion and reload. The offline build passed graph interaction, undo, algebra, saving and mobile reload in Chrome. |
| Local checks | The main suite ran 757 tests with three skips. The separate 55-test native and HTTP run covered the skips. All 17 MCP tests passed separately. The totals overlap. Lean sources and generated rules agreed. |

The fixed placement run used explicit arguments and whole-section access. It measures execution only.

### Selection and classroom checks, 26 December 2026

In a separate Chrome run each model received 24 instructions on synthetic boards. Only the selected text or note and its reference were available to the model. The host bound the actual revision, checked that the requested relation matched an independent reading without object coordinates and evaluated collisions locally. Each submitted change required a preview. The test checked exact text, revision history and reload. A refusal had to be explicit to earn intent credit.

| Model | Requested move | Already satisfied | Ambiguous, unsupported or obstructed | Concurrent changes or duplicate events | End to end |
| --- | --- | --- | --- | --- | --- |
| DeepSeek Flash | 6/6 | 6/6 | 5/6 | 6/6 | 23/24 |
| GPT-6.2 Sol | 6/6 | 6/6 | 6/6 | 6/6 | 24/24 |
| Local Qwen 27B Q4 | 6/6 | 6/6 | 5/6 | 6/6 | 23/24 |

Each model made 45 fresh calls, including independent readings, with zero transport retries. The local service recorded cache bypass for each call, so its two-call rows required a separate check against the raw log. All 21 requests per model with an explicit, in-scope relation matched side, alignment and gap. These include obstructed placements and conflicts that must leave the board alone. DeepSeek and Qwen each attempted to swap the movable object and reference once. The guard rejected both before preview. Neither received credit for a correct refusal or a completed reload check. An earlier Qwen run also chose an unspecified direction. The independent reading prevented this in the later run.

DeepSeek and Sol alternated on one isolated board for nine more edits, three each with `wb_place_relative`, `wb_move` and `wb_update_text`. All nine had the expected arguments and exact object changes, preserved links, were readable by the other client and rejected stale writes. Two separate bilingual boards exercised overlap feedback, link deletion, undo, replay, reload and export. An earlier preview exposed a hidden answer. Both providers subsequently passed checks with answers hidden and shown. Six delayed Chat replies tested clear, deletion and manual dragging. Clear and deletion kept the replies off the board. Dragging preserved the manual change and admitted the reply once.

The local, blinded review file covers 12 synthetic boards, two viewport sizes and two font configurations. All 48 combinations include zoom, reload and export views. A desktop and phone check decoded 260 images offline and tested saving and reopening ratings. Those test ratings were discarded. The later independent ratings appear in the published main review above. The automated checks alone cannot estimate severe-problem recall or false positives.

For pointing questions, both hosted models identified both endpoints in the correct order for 20/20 linked selections. The checks included repeated labels, reversed directions, English and Chinese. Five additional selections without links initially triggered a useful follow-up on Sol and an evidence error on DeepSeek. Both then passed all five after the reviewer received the validated student description and checked its evidence against the original question. Four linked controls also passed again on each provider. These are synthetic checks on known diagrams.

In a five-page synthetic circuit lesson, Chrome measured 20 cues on the actual Kokoro audio clock. All 20 newly introduced labels were visible within their corresponding spoken cue, with the matching step ID and no future label visible early. The first fixture reused an identical adjacent spoken line and produced 19 speech requests. Using distinct component labels gave 20 requests, 20 audio responses and 20 timed changes. The saved pages were unchanged after playback. This measures alignment on one lesson type. Interruption and recovery need separate evidence.

### Format and evidence follow-up, 26 December 2026

Both hosted models met all six expected outcomes for generated formats. They corrected two unsupported format names using the question, kept one valid format without a correction, withheld an unsupported output, confirmed the permitted fields for a mixed lesson and recovered an omitted tool decision on a complete page. No draft answer was accepted as a tool result.

The missing-input checks included a normal page and four pages with extra draft fields per model. DeepSeek completed 5/5, Sol 4/5. Both selected the correct fields on all four mixed pages. On one English page Sol returned malformed JSON during the independent review. The page was withheld and the case counted as a failure. Two additional topics are included in those totals. A prior pass also saw an absent field list on DeepSeek and malformed review output on Sol. The reviewer must confirm missing information separately even when the field list is correct.

In separate fresh API checks both models asked for the missing quantity on English and Chinese Chat and lesson requests. Lessons returned a question without a completed slide. A numeric control on each provider used the calculator and passed statement verification. Earlier runs included a partial calculation that failed statement review and a broken provider response. Neither supplied a final answer.

Sol once asked for an image after the learner supplied the path and once asked despite visible endpoints on the board. The browser's highlighting capability is now explained to the reviewer when the selected object has actual links. A new 20-case run on each provider recovered the correct source and destination in every linked selection. A separate test found that explaining highlighting in the absence of links led to technical questions about internal fields. The reviewer now receives that guidance only with validated links.

With the highlighting guidance scoped to actual links, five missing-link cases per provider received independent questions in ordinary language. Four linked controls per provider also passed. Both providers distinguished descriptions of another instance from the selected instance on two additional counterexamples each. Two harder responses remain open for review. Sol asked to see the diagram even though the learner supplied the path. DeepSeek mentioned how to read a path in reverse before confirming the requested order. The structural checks alone did not catch these differences.

### Calculator format checks

The clarification request now uses the same format definitions as the calculator planner. The definitions are supplied only after a Lean rejection. The original operation instructions remained byte-for-byte identical. In the preceding run, DeepSeek selected a numeric quantity when Chinese words were requested. Statement review withheld the result. Both providers produced the requested words in the new run.

The following probes used synthetic proposals and fresh model calls to clarify disputed fields and verify the result. A correctly withheld request for an unavailable presentation counts as an expected outcome. Each provider made 25 calls with zero transport retries.

| Scenario | DeepSeek Flash | GPT-6.2 Sol |
| --- | --- | --- |
| General calculator and page format checks | 6/6 | 6/6 |
| Text-only selection, including a request for an unsupported drawing | 4/4 | 4/4 |
| Mixed lesson fields with a count unit omitted from the proposed arguments | 2/2 | 1/2 |
| Mixed lesson fields with the count unit supplied | 2/2 | 2/2 |

Both providers confirmed the requested layout, language, working format and page fields. They disagreed on whether a bare count was adequate for one Chinese lesson. Sol rejected the proposal at the independent unit check. The original result remains in the denominator. The separate follow-up supplied the requested unit on the input side and verified that the format correction preserved it. No unit was guessed or inserted by the correction.

### Offline review materials

A local archive contains the offline trial, a separate bilingual observer sheet and the blinded board study. The observer records setup, opening the trial, selecting an item, seeing a change and returning to the original. Each of five anonymous slots records whether the visit was unaided, the explanation and willingness to try another task. Desktop and mobile Chrome passed the offline timer, undo, help exclusion, export and import checks. All records in the distributed template are blank. These are software checks only.

Both READMEs and five supporting documents contained 220 local references. The paths and Markdown anchors resolved in the workspace. Chrome decoded all three GIFs and the first frame of all four local videos offline. External links and the published repository experience were outside this check.

### Calculator format disputes and output labels

The latest local regression run used DeepSeek Flash with native Lean and GPT-6.2 Sol with the generated rules. Both providers made fresh calls with response caching bypassed. The first group below started with proposed operations so the same disagreements could be tested on each provider. They are developer regressions, separate from the unseen release tasks in [#45](https://github.com/LING-6150/whitescroll/issues/45).

| Proposed operations | DeepSeek Flash | GPT-6.2 Sol |
| --- | ---: | ---: |
| Calculator and lesson fields, including unavailable formats | 6/6 | 6/6 |
| Text-only selections | 4/4 | 4/4 |
| Mixed lesson fields with a missing or supplied label | 4/4 | 4/4 |
| Labels, conversions, bare numbers and incorrect operands | 10/10 | 10/10 |
| Supported format conflicts and a wrong-operand control | 6/6 | 6/6 |

Each provider used 59 calls for the 30 probes. Correct refusals count when the input was invalid or the requested output unavailable. Five presentation changes per provider required agreement, a fresh calculator call and a new verdict. Both providers rejected the incorrect operand. Earlier builds accepted four missing labels on DeepSeek, withheld correct answers after a second unit suggestion on Sol, and allowed a caption review to discard a chart. The [guard audit](lean-runtime.md#guard-audit) describes the changes. Earlier observations remain separate from the latest run.

Another 19 first submissions per provider went through the ordinary HTTP endpoints. DeepSeek completed 17 and Sol completed 16, including a necessary question for missing information on each provider. Both delivered the requested working, units, two-result and single-result worksheets, network and series circuit. Both rendered the original bar values and signed percentage change. The chart-only controls showed the original values without a comparison. The checks inspected the returned drawings and labels. These counts exclude the following incomplete requests.

* Both reported that percentage change from a zero starting value was undefined. Neither delivered the accompanying chart.
* Neither delivered a requested array of individual marks. One rejected the proposed empty grid and the other exceeded the drawing limit. An empty grid cannot receive credit for an array of marks.
* Sol's portable profile refused to assert a theorem. The same request on a separate native Lean profile passed both statement checking and native verification. This additional run is outside the first-submission count.

The HTTP requests used 57 DeepSeek calls and 56 Sol calls. The separate Sol proof took two calls. No transport retries were recorded in the final run. The local record is `tmp/confirmation/binding54unit63F/audit.json`. Both MCP handshakes passed discovery, resource reads, three valid readings and six invalid readings. The unit suite ran 777 tests with three environment skips. All three passed in the additional 56-test native and HTTP run. Full-course acceptance and publication remain pending.

### Dot arrays and percentage charts

The next local build addressed the two rendering gaps above. Each provider received 12 fresh HTTP requests. The 11 supported requests per provider produced the required results on the first submission. The oversized array was withheld on both providers. DeepSeek made 34 calls and Sol made 33, with zero transport retries. The report at `tmp/confirmation/binding54array64A/audit.json` keeps timings and refusal reasons.

* Each of the four requested arrays contained exactly the required number of distinct positions per row and column. The equation matched the count. The largest had 272 dots. The empty-grid and text-only controls retained their requested presentation.
* Bar and line charts retained their original measurements when the baseline was zero. Both labeled the change undefined. A separate chart starting at zero without a comparison request showed no percentage. The two decreases showed −22.5% and −100%.
* Chrome displayed the zero-baseline caption within the SVG on both providers. The initial array export test used the metadata of an unfinished class, which correctly blocked sharing. Fresh tests on a standalone board retained all 84 and 65 dot objects through export and import, with distinct identifiers and no overlaps. The private sketch check excluded all dependent marks. One Sol export check required a separate fresh request because another test was still logging calls.

The full suite ran 780 tests with three environment skips. The additional 67-test run covered the native worker and HTTP paths, including those three tests. Both MCP handshakes passed schema, discovery and resource checks with seven successful and ten rejected calls each. These results cover specific parts of [#48](https://github.com/LING-6150/whitescroll/issues/48). They do not qualify as the independent release study.

### Worksheet outputs and questions about missing inputs

These are targeted synthetic checks for [#48](https://github.com/LING-6150/whitescroll/issues/48). Each build below used new requests with cleared response caches. The run folders are under `tmp/confirmation/`. Each provider used the same questions. DeepSeek Flash used native Lean and GPT-6.2 Sol used generated rules. A withheld answer to a solvable question counts as a delivery failure.

* In `binding54outputs64B`, six ordinary Chat and lesson requests per model returned the requested velocity, displacement or both results in the specified order. An additional measured lesson exposed a different problem. The quiz still asked for displacement when only velocity was requested.
* In `binding54outputs64C`, both models passed the two measured motion requests. DeepSeek withheld three of the 17 answerable requests across the full set, covering a complementary share, unit conversion and an electrical formula. Sol delivered all 17. Each provider asked for missing data on the remaining request. Browser testing caught an extra field that the motion importer had silently discarded.
* In `binding54outputs64D`, DeepSeek gave hypothetical calculated values without a tool when asked about an underdetermined quantity. Its first review had classified the entire reply as qualitative. The draft now needs a fresh source reading when it adds decimal literals. The same run caught a heading streamed before a failed measured worksheet review. The first direct DeepSeek format harness lacked its active provider credentials. Its results are excluded. Separate fresh runs used the configured provider.
* In `binding54outputs64E`, both models delivered the velocity-only and ordered two-result worksheets, a voltage calculation, a complementary share, a converted velocity and the requested number words. DeepSeek withheld a reference fact and a clarification. For an incomplete drawing request DeepSeek displayed a field name and Sol returned a conceptual page. Neither met the clarification requirement.
* In `binding54outputs64F`, both models asked for missing information on three Chat requests. Each also called the clarification API for the incomplete drawing. The lesson endpoint returned the question as an error with no page events. Sol's question was less specific. Both preserved the velocity-only quiz. DeepSeek withheld the electrical result after choosing a conflicting formula tag and rejected a disagreement about which complementary share the input represented. Sol returned an unrelated question in place of the literal inequality. Counting that as a failure gives eight of ten expected outcomes for DeepSeek and nine of ten for Sol.
* In `binding54outputs64G`, six new HTTP requests per model passed across Draw, ordinary Chat, selection and lesson pages. These checks covered single results, ordered pairs, input conversion and the electrical task. Both providers made 22 calls each with no transport retries. Nine additional checks per model started at the tool boundary. Each provider selected a compatible formula for three wrong operation tags and one mixed signature, kept a valid call intact and blocked four invalid or conflicting calls. Only the model can select an eligible alternative. For an incorrect operation tag the full set of input names and all their values must stay unchanged.
* In `binding54outputs64H`, the final ten-request set had eight first-pass successes on DeepSeek and ten on Sol. DeepSeek timed out reading a missing-information reply after 241 seconds and withheld a reference fact after review. Both passed on fresh second submissions recorded separately. Both providers returned the requested English and Chinese inequalities exactly. They also selected the correct complementary input and electrical formula. The single successful submissions do not establish reliable first-pass delivery across variations.

The final review controls challenged each provider with ten draft replies. Both rejected an unrelated question that dropped the requested expression, required a tool when a reply omitted a requested calculation and allowed a conceptual explanation that intentionally omitted the given numbers. For an unwanted calculation in an otherwise conceptual answer, DeepSeek rejected the draft and Sol requested a tool. Neither control published the draft. These controls end at the review decision. They do not score a subsequent answer.

The final suite ran 793 tests with three environment skips. The 90-test native and HTTP run passed, including all three skipped checks. The normal Python launcher passed 17 MCP tests. The local records for builds F, G and H each include `audit.json`, with failed first attempts retained.

Both providers met all six separate format expectations on build F. These checks start with a deliberately supplied proposal and use the live API for clarification and independent review. They include a valid format with no correction, English and Chinese output choices, a mixed page declaration, a missing decision and an unsupported spreadsheet request. The spreadsheet remained blocked. The prose controls included supplied numbers, an ordinal list, a factual year, two missing-input questions and a calculation written in prose. These controls test the review boundary separately from end-to-end delivery.

Chrome exported and reopened three pages for each of 28 worksheets, then rejected eight altered versions per worksheet, including an extra input and a valid symbol that disagreed with the displayed formula. Both stdio handshakes validated discovery, resource reads, ten successful calls and sixteen rejected calls each. These results do not satisfy the independent review or complete-course requirements of [#45](https://github.com/LING-6150/whitescroll/issues/45).

### Switch comparisons and calculator output

The 26 December 2026 checks used `deepseek-flash` with native Lean and `gpt-6.2-sol` with generated rules. These were fresh development checks with synthetic inputs. The local reports under `tmp/confirmation/` keep earlier failures separate from later builds.

* In `binding54switch65A` the new switch reading reached the piecewise graph validator. The browser also associated the dropdown with a disabled numeric field. Both failures prevented a comparison. Later runs separated the schema branches and bound the visible control to its own label.
* In `binding54switch65B` both models selected number words correctly but lesson cards still displayed the working. The renderer now uses the same Lean output rule as Chat and Draw. In `binding54switch65C` the arithmetic reviewer on DeepSeek missed an unsupported delivery request and two answer-only constraints. Sol supplied an overlong title on one switch call. The server withheld that comparison. An independent reading of the requested presentation now runs even when the arithmetic verdict is positive.
* In `binding54switch65D` both providers passed six Chrome checks involving switches. They covered a branch, a shared lead, correct and incorrect predictions, repeated changes, reading without editing, a skipped prediction and a late reply after deselection. The diagram, class state and history returned to the original values. Both also passed the series resistor and quadratic sample checks. The two generated circuit examples per model preserved one connected route out of two. These observations concern connectivity. The lesson narration did not explicitly identify the remaining lamp as lit.
* The same run exposed a Sol rejection of Chinese number words in Draw. Both format readers now receive the delivery context. In `binding54switch65E` both models wrote the requested Chinese numerals on two new board submissions, returned the answer alone in Chat, kept the requested working with units and blocked unsupported media in Chat and Draw. The lesson checks compared the visible cards, quiz answer and narration text. DeepSeek added an invented unit to one English lesson. The server withheld that page. A fresh retry and a separate paraphrase passed.
* The final set of eight HTTP submissions and six direct checks per model produced 13/14 expected outcomes on DeepSeek and 14/14 on Sol before retries. Each set included one local wrong-operand rejection before a model call. The negative controls count as successful only if the requested output is withheld. Neither set recorded a provider transport retry. Each MCP client generation passed discovery and resource reads, 15 valid calls and 21 rejected inputs.

Four additional direct selected-object checks per provider in `binding54switch65E` produced four expected outcomes on DeepSeek and three on Sol. Both detected a request for a drawing outside the text interface. Sol twice withheld a digit-only result after disputing a condition. The isolated verifier had only the original question. A fresh check in `binding54switch65F` used the same application files and the ordinary Chat endpoint with the selected object attached. Both models passed the same question and two paraphrases, including a Chinese number-word request. All six responses matched exactly, called the calculator and included a separate format reading. No transport retries were recorded. Keep the direct rejection separate from these endpoint results.

The switch browser tests started with an isolated synthetic lesson. They do not demonstrate independent learning, playback restoration with annotations and undo history, or the requested continuous recording from a new class. They also do not replace the broader paired acceptance run.

### New class recordings and circuit labels

The local run `tmp/confirmation/binding54walk66D` started in Chrome on an empty board. Each provider generated a three-page beginner class with the SVG option selected. The learner asked why the larger resistor has twice the voltage drop and requested a labeled diagram without specifying the path order. Both providers placed the larger resistor first. The tests used fresh requests, no trial data and no response cache.

| Model and rule runtime | Create to third page | Follow-up to result | Provider calls | Recording |
| --- | ---: | ---: | ---: | ---: |
| DeepSeek Flash, native | 16.46 s | 2.59 s | 13 | 75.28 s |
| GPT-6.2 Sol, generated | 68.15 s | 9.72 s | 10 | 132.80 s |

Each recording starts before class creation and retains the waiting time. The script captured Chrome frames and the local Kokoro audio buffers with their playback events. The decoded H.264 and AAC files are under `run-<model>-original/walkthrough.mp4` with separate source timings, screenshots and checksums. Both captures have four speech clips and zero provider transport retries. These local artifacts are ignored by Git.

Both runs showed 12 Ω, 1 A, 8 V and 4 V. The selected 4 Ω device changed to 8 Ω only in the temporary comparison. The preview and the Chat call to `measure_study` agreed on the target, revision, 16 Ω, 0.75 A, two 6 V drops and a 12 V sum. The class explained how common current makes voltage proportional to resistance. The script checked cancellation, zero input, correct and incorrect predictions, skipping, rapid reselection, restoration of the original page with pen marks and resumption of the same spoken sentence. Undo removed only the pen mark and redo restored it.

Earlier attempts stopped at the diagram or closing page after independent checks disputed order or presentation. A separate Draw test found current labels without requested voltage drops. A Chinese calculation page also used English narration. Both models subsequently showed 2 A, 14 V and 6 V in the new drawing and gave the lesson explanation in Chinese. Across 12 fresh English and Chinese reviews in run D, both providers accepted correct bindings and rejected reversed components and inconsistent preceding diagrams. An agent later tested an unfamiliar task in the published main review.

### Presentation checks and reversed order

Run `tmp/confirmation/binding54walk66E` used the opposite physical order with an explicit first and second device. DeepSeek completed the class on the first attempt. The browser aborted Sol's third page during operand verification. That run completed the interaction on the available diagram but failed the three-page requirement. An uncached repeat of the same request completed all three pages. Neither run retried a provider transport error. The complete recordings are `run-deepseek-flash-full/walkthrough.mp4` (70.68 s) and `run-gpt-6.2-sol-second/walkthrough.mp4` (126.12 s). Each has four verified speech clips.

Both providers returned the correct numerical series result in Chat, labeled both drops in Draw and supplied Chinese lesson narration. The Draw requests exercised both direct circuit rendering and a science calculation followed by a schematic. A supplied device name can itself contain a rating, so a rendered caption may repeat that rating. The renderer preserves the supplied name.

In separate live checks, each provider corrected a rejected calculator format and confirmed the requested language when the draft used the other supported language. Both rejected an unavailable spreadsheet, unsupported teaching language, extra circuit components and changed operands. Sol returned two uncertain schematic readings on the extra-component request. The second reading followed a failed Lean choice check. No result was published. In a mixed-language task Sol corrected the language but disputed a condition and withheld the lesson. DeepSeek preserved a Chinese counted noun in the English working. Both passed separate Chinese and English arithmetic requests without counted nouns. Keep this limitation visible when evaluating multilingual lessons.

All 14 fresh calculator requests across Chat, Draw and lessons included a separate presentation reading. Each provider returned the five expected outputs covering ordinary working, English words, Chinese words and bare digits. Both withheld an unsupported interactive 3D presentation. The remaining request specified a named equation. DeepSeek returned correct arithmetic and units without naming the equation. Sol withheld it as unavailable. Neither counts as verified delivery of that format. The run had no transport retries. The local file `verification-summary.json` records each result and the review calls.

The full suite ran 806 tests with three skips. All three passed in the separate 106-test native and live run. The 17 MCP tests passed under the configured application interpreter. Each protocol generation separately accepted 15 valid calls and rejected 21 invalid inputs. These totals overlap. The initial suite included a fixture with uppercase Draw IDs in a lesson. The corrected fixture uses lowercase lesson IDs and checks that the visible labels remain identical.

### Numeric equations and custom labels

Run `tmp/confirmation/binding54walk66F` clarified the limits of the working format after the disagreement in run E. The renderer displays a numeric equation for each operation and a final result with an optional unit. It has no fields for equation names, symbolic prefixes or custom step captions.

Both providers met all ten endpoint expectations on the first submission. Each delivered seven supported results, including Chat with a selected text object, Draw and a guided lesson. Each withheld three unsupported presentations before any answer appeared. Both withheld the previously disputed named equation and delivered the corresponding ordinary equation with units. Each of the 20 fresh requests called `calculate` and received a separate format reading. No transport retries occurred. The per-request outcomes are in `endpoint-summary.json`.

Separate API probes supplied a rejected format to the calculator directly. Both providers corrected an unknown format to working and rejected an unsupported interactive visual. Both chose bare digits when the selected-text interface rejected a grid. DeepSeek delivered the number. Sol then disputed a condition and withheld it. Keep that direct failure separate from the six successful selected-text Chat submissions with actual selection context.

### Selected calculation evidence and format clarification

The following synthetic checks used separate, uncached requests on DeepSeek Flash with native Lean and GPT-6.2 Sol with generated rules. The folders under `tmp/confirmation/` start with `binding54evidence67`. Each letter denotes a separate source snapshot. These checks do not replace an independent answer key or the paired release study.

In run A, the DeepSeek reviewer twice copied a question and a serialized object into a single-line evidence field. Sol also returned one incomplete response. The invalid readings stopped delivery. Run B sent the selected object separately and limited excerpt clarification to source text confirmed by Lean. Both models passed four selected-note requests each. Both also corrected a multiline quote in English and Chinese with one additional API call per quote. These four diagnostic requests explicitly asked the first reader for a multiline excerpt.

In Chrome, each provider completed five selected-note requests in run B. Editing, undo, redo, changing pages and reloading cleared obsolete evidence. The fifth reply arrived after navigation and stayed hidden. Both three-page circuit recordings included four local speech clips. Chat used the same study, target and proposed change as the temporary measurement. Both classes restored the diagram, resumed the narration and preserved undo and redo. The recordings are under `run-<model>-measurement/walkthrough.mp4`.

Both providers also passed two manual switch comparisons and four live switch questions each, including cancellation before delivery. The original DeepSeek test script checked the server's normalized field in the browser request. It stopped on four missing-field errors. The corrected test compared the actual study in the submitted step history with the executed inputs using new requests. Separately, native Lean, generated Python and Chrome agreed on 144 result-binding cases. A legacy reply received no label, and six inconsistent records were rejected.

Run B met 19 of 20 endpoint expectations. DeepSeek shortened a compound unit while keeping the correct number. Run C used shared instructions for complete labels and passed all 20 on the first submission with no transport retries. Each provider delivered seven results across Chat, Draw and lessons and withheld three unsupported presentations. Every request called the calculator and obtained a separate presentation reading. The evidence is in `endpoint-summary.json`.

In 16 additional English and Chinese API checks, both providers rejected shortened labels, preserved supplied full labels, filled missing labels and corrected unknown formats while retaining the operands. DeepSeek used one transport retry on a Chinese missing-label request. Run C also passed all six selected-object probes with full context. One earlier Sol probe with incomplete selection context disputed a condition and withheld the answer. The model still judges the meaning and completeness of a label. Lean checks the verdicts, exact source coverage for inserted labels and the permitted change.

### Multiline source evidence

In a separate Chinese probe in run C, Sol retained the right presentation but quoted the subject instead of the format instruction. Run D specified which field needed evidence. All 12 English and Chinese format probes then cited the requested presentation, with the instruction on either line. In four further probes about unit labels, Sol twice reported uncertainty when locating the unit. DeepSeek found both lines and left the givens and conditions uncertain on one reading.

Run E first checked that the unit already appeared in the original passage and then gave that literal to the excerpt reader. All 12 format probes and four unit probes returned the correct verbatim line on the first submission. Every probe made one original reading and one excerpt request. No transport retries occurred. These were deliberately malformed evidence fields. All other fields stayed identical. This included one DeepSeek verdict with unclear givens, which still cannot authorize publication. See `tmp/confirmation/binding54evidence67E/excerpt-summary.json`.

Run E also passed all 20 fresh endpoint checks, with 39 API calls per provider and no transport retries. Each provider delivered all seven supported results and stopped all three unsupported formats before publication. See `tmp/confirmation/binding54evidence67E/endpoint-summary.json`. The full suite ran 812 tests with three environment skips. All three passed in the separate 112-test native and live run. The 17 MCP tests passed under the application interpreter. Both protocol generations accepted 15 valid calls and rejected 21 invalid calls each. These totals overlap.

### Motion comparisons and selected input checks

In the first new-class trial the opening and practice pages showed the right graph but both providers attempted a different formula for the review. An initial browser script also exceeded the topic limit. A fresh run with a shorter topic still failed at the review. The closing exercise now checks the original positions, units, directions, speeds and time limit independently. It calls `measure_study` on the original pair and hides the worked result until the learner opens it.

Earlier runs exposed three other failure modes.

* The numerical reviewer accepted seven of sixteen requests with the wrong outcome. It could overlook a named target, a second change or a reversal. The replacement review lists every requested input and checks the selection before measurement.
* The reviewer needed the actual order of loads and serializable coordinates for the quadratic. In a later run the measurement succeeded but delivering the preview lost its arguments. The corrected code uses the exact arguments of the confirmed call.
* An explanation sometimes quoted data from another object, and a model copied a mathematical minus sign as an ASCII hyphen. The app can request a fresh explanation using the selected caption alone. For a disputed numerical spelling it asks the model to locate the first character and checks the exact source slice against the value.

The frozen local run `tmp/confirmation/binding54travel69H` used DeepSeek Flash (`deepseek-flash`, native Lean) and GPT-6.2 Sol (`gpt-6.2-sol`, generated rules) for fresh requests. The counts below are test scenarios. A scenario can include several API calls. The local `acceptance.json` keeps first attempts separate from new submissions.

| Checks on the final build | DeepSeek first attempt | Sol first attempt |
| --- | ---: | ---: |
| Independent readings across motion, circuits, worksheets and quadratic points | 24/24 | 24/24 |
| Fresh calculator call and two qualitative replies | 3/3 | 3/3 |
| Selected inputs and switches in Chrome, including manual changes, refusals and late replies | 19/21 | 20/21 |
| Motion lessons in English and Chinese, parallel paths and a meeting at the endpoint | 4/4 | 4/4 |
| Three pages from New class through export, comparison and reload | 0/1 | 1/1 |
| Total | 50/53 | 52/53 |

On DeepSeek, the schema rejected a malformed two-input proposal before the independent review ran. This prevented the edit but failed the test's review requirement. A switch request stopped on disagreement about its position, and a class stopped on an invalid corrected card schedule on page two. Sol returned an unreadable review of a circuit with the loads in reversed order. All four fresh submissions passed. There were no recorded transport retries. The separate unit and MCP runs cover deterministic rules and tool contracts.

The first Chrome pass issued 19 Chat requests per provider, including follow-ups. Each provider completed 13 measurements. The logs placed the independent check before every measurement, including the two successful measurement retries. Neither provider executed a measurement for a rejected or purely conceptual request. The successful three-page runs took 10.87 seconds for the DeepSeek retry and 49.47 seconds for Sol, including browser setup and reload. The exported class retained only the original study during a preview. These runs checked written narration cues without playing audio. Earlier circuit recordings cover speech and interruptions.

The local `practice` folder contains an offline exercise and a separate observer sheet. The exercise uses an exported synthetic class and eight prepared speeds for each of two objects. With networking disabled, Chrome checked all 16 changes at both desktop and mobile widths. It matched the original reading, changed result, prediction feedback and four narration cues against the tool and returned to the same saved pages. No HTTP requests were attempted. This exercise tests the interface with prepared readings. An unfamiliar learner still needs to predict, explain and return to the original without coaching.

### Card positions and extra measurement fields

A measured page uses a list of narration steps. A card can appear on any step, including after a continuation. The [card schedule rule](lean-runtime.md#guard-audit) checks the proposed positions. For a rejected schedule the model gets the topic, the step count and the allowed sets of step numbers. Only a valid response can supply a replacement. An explicit schedule follows this path even without a page contract. The browser checks explicit assignments again when opening a saved class.

For a selected measurement, the server checks the recognized inputs and the names allowed by the MCP tool. A separate model reading must agree on the requested action, the selected input and any replacement. When extra fields are present, the API must then confirm the complete list of arguments to keep. It sees the names of the rejected fields without their contents. A disagreement or a missing answer stops the request. Direct MCP callers must still satisfy the schema.

The following fresh runs used synthetic inputs. DeepSeek Flash ran with native Lean and GPT-6.2 Sol ran with generated rules. The paths below are in the ignored directory `tmp/confirmation/`. Each build has its own source inventory and `acceptance.json`. One scenario can involve several API calls.

* In `binding54schedule70A`, each provider passed 37/38. DeepSeek returned a valid but misplaced pair of cards. Sol declined to confirm the retained measurement fields. Two legacy tests also failed when a local caller supplied no card assignments.
* In `binding54schedule70B`, DeepSeek passed 42/42 and Sol passed 41/42. The model now selected numbered positions and the legacy tests passed. Sol still declined the extra-field correction. In a separate prompt experiment a DeepSeek call timed out waiting for headers.
* In `binding54schedule70C`, DeepSeek passed 47/47 and Sol passed 46/47. Sol declined one valid change to the second input. A short prose lesson also triggered an unnecessary request to expand its narration. The revised check distinguishes measured schedules from ordinary prose. A separate test stopped before measurement because it expected one clarification even when the model also needed to confirm the spelling of a minus sign. The next run checked the exact field list independently of the earlier excerpt request.

In `binding54schedule70D`, the model received the rejected names and one permitted list. The verification log `clarification-order.json` records 30 directed tests per provider. Each provider confirmed all seven field lists, handled three switch actions and stopped ten requests before measurement. The requests included changes to the wrong input, several changes together, an unselected switch and a fixed point on a graph. DeepSeek passed all ten card placements. Sol passed nine, returning null for a two-step page. That page stopped before publication. A separate fresh submission passed.

The other 26 scenarios per provider covered selected Chat inputs, four motion lessons and one three-page class. All passed. Each provider issued 19 Chat requests. All 14 measurements on each provider followed the independent reading, and four refused requests and one qualitative response ran no measurement. Chrome created, exported and reopened the motion class in 11.27 seconds on DeepSeek and 44.05 seconds on Sol, including browser setup. The two providers together passed 111/112 on first submission in this group of 56 per provider.

The separate `format-checks.json` audit covers 20 calculation cases. Eighteen made fresh API requests, and two changed the operands and were rejected locally before an API call. All ten DeepSeek cases and nine Sol cases met expectations. Sol chose the right digits-only format but its independent statement check disagreed about the requested conditions. No answer was published. A new submission returned the correct digits through `calculate`. This audit also checked that a valid format skipped clarification and that unsupported requests for a video, spreadsheet or editable picture remained blocked.

Chrome checked all 248 boolean schedules of length two to six for ordinary and comparison layouts, and 16 saved-class cases for circuits and motion. With networking disabled it checked 16 different speed changes at each of two viewport widths. The `Motion-practice.zip` file contains the offline class and a separate observer sheet. These automated results do not measure learner understanding.

Each provider also generated a three-page circuit class. The recorded runs lasted 67.71 seconds on DeepSeek and 139.91 seconds on Sol. Both included four audio clips. The automated browser test drew a pen mark, paused narration and changed a resistance from 4 Ω to 8 Ω. Both manual comparison and Chat showed a current of 0.75 A and two 6 V drops. The original page and pen mark survived cancellation and comparison. Speech resumed on the same step, and undo and redo restored the expected states. Both recordings passed audio and video decoding. See `run-deepseek-flash-measurement/walkthrough.mp4` and `run-gpt-6.2-sol-measurement/walkthrough.mp4`.

Across the main checks, calculation cases and recorded classes, 132 of 134 scenarios passed on the first submission. Both fresh resubmissions passed. The logs show zero transport retries. The full suite ran 824 tests with three environment skips. All three passed in the separate 132-test native and live run. The 17 MCP tests also passed with the application interpreter. Each protocol generation handled 23 valid requests and rejected 31 invalid ones. These counts overlap.

### Placement roles and model clarification

The earlier DeepSeek and local Qwen runs each reversed the movable object and its reference. The browser rejected those proposals. A second failure mode appeared during the follow-up. If the planner and reviewer both know which item is allowed to move, they can both substitute that item for the one named by the user. In `tmp/confirmation/binding54placement71B` this produced two incorrect DeepSeek previews. The test applied neither. A third request stopped on disagreement, and an extra top-level field stopped a valid request. Sol completed 15 cases before a browser startup timeout. These results remain separate from the next run.

The [shared placement rule](lean-runtime.md#guard-audit) now checks the typed roles in the browser and on the server. Request-specific IDs have no role prefixes. A second reading must recover the intended mover, reference and spatial relation without seeing the assigned roles or object coordinates. If a proposal reverses the pair or omits required arguments, a separate model clarification can explain a refusal. The user must submit a new instruction for a new proposal.

The local run `tmp/confirmation/binding54placement71C` recorded the first proposals, separate readings, refusals, previews, scene revisions, changes and reload results in Chrome. The 24 original scenarios used six cases in each group. Eight additional instructions paired similar English and Chinese requests to move different objects. The table counts completed scenarios. Rejected requests had to preserve the board and state why the operation was unavailable.

| Checks | DeepSeek Flash | GPT-6.2 Sol |
| --- | ---: | ---: |
| Move the selected item | 6/6 | 6/6 |
| Requested relation already satisfied | 6/6 | 6/6 |
| Ambiguous, outside scope or blocked | 6/6 | 6/6 |
| Intervening changes or duplicate events | 6/6 | 6/6 |
| Additional paired instructions | 7/8 | 8/8 |

Each hosted model refused seven requests and produced eleven previews. Every preview matched the requested mover and relation. On the original 24 tasks each hosted model matched 24 intents, met 24 execution expectations and completed 24 scenarios. Three obstructed placements per model stopped locally. No request caused a wrong write. For one Chinese instruction the DeepSeek clarification disagreed with the proposal about moving a card while keeping a note fixed. The board stayed unchanged without a preview. This failed the explicit refusal check, which stopped the test before reload. A separate fresh submission passed through reload. The first runs made 63 and 57 model calls respectively, with zero transport retries.

Local `Qwen3.8-27B-Q4_K_M.gguf` ran on CPU. On the same 24 original tasks it matched 24 intents, met 24 execution expectations and completed 24 scenarios through reload. It made 48 model calls, including three clarifications, with no transport retries. Each model produced seven previews and three refusals on those 24 tasks. The eight extra paired instructions ran only on the hosted providers.

A separate run with fixed MCP arguments passed all 24 execution cases. In nine further edits the hosted models alternated on one shared board. Both MCP handshakes discovered the tools and scene schema. Three calls each to `wb_place_relative`, `wb_move` and `wb_update_text` preserved unrelated objects and links. The other client read the new revision and the browser rejected stale writes. The local report is `placement-report.json`.

Native Lean, generated Python and Chrome agreed on 225 ordered type pairs, including 14 accepted pairs. Chrome also passed 600 placement comparisons and 36 scope checks. The full unit suite ran 825 tests with three environment skips covered by a separate 133-test native and live run. The 17 MCP tests passed under the application interpreter. These counts overlap. The later independent review found missed readability problems.

### Order of format checks

The native Lean run in `tmp/confirmation/binding54placement71C/order-1-*` traced eight checks each for DeepSeek Flash and GPT-6.2 Sol. The tests supplied synthetic typed calculation drafts to isolate the format boundary. They recorded the returns of the actual Lean rules, the subsequent model requests and every call to the registered calculator. Both models passed all eight checks. The Sol test first stopped at setup because its profile used portable rules. It sent no requests before restarting with the same native Lean executable as DeepSeek.

| Input for each provider | Observed sequence |
| --- | --- |
| Unsupported style in Chat, a selection or a lesson | Lean rejected the format. One model request supplied the format alone. Lean accepted it and the calculator ran once with unchanged operands. A separate statement review checked the answer. |
| Valid digits-only selection | Lean accepted the format. The calculator ran without format clarification. |
| Spreadsheet or playable video required | Lean rejected the draft format. A single clarification could supply no supported format. No calculation or answer followed. |
| Lesson operands changed | The input check stopped the draft before clarification or calculation. |
| Invalid direct MCP arguments | The registered calculator rejected the request without model intervention. |

Twelve of the sixteen checks used live inference, with ten calls per provider and no transport retries. The four local rejections required no model. These results measure the handling of an existing draft. They do not measure how often a planner chooses the right draft.

### Offline sketch and diagram review

The same run contains a new bilingual `sketch-review.html`. It presents twelve synthetic sketches in shuffled order, with 48 labels and 32 arrows. A reviewer can record label ownership, each endpoint and the location of each arrowhead, or mark an item unclear. The screenshot order and the endpoint numbering are independent of the answer file. The two coordinate-only boards test what a reader perceives. Visual proximity alone does not establish a stored relationship. Keep independent observations separate from the private fixture key and inspect disagreements before drawing conclusions.

Chrome checked all 80 items at 1440 and 390 pixels with networking disabled. The first pass found eight marker collisions. After adjusting the overlays, both widths passed the clipping and overlap checks. Saving, reopening and rejecting a mismatched draft also passed. This run covered the review tool itself. On the underlying editor fixtures ten of twelve immediate post-drag checks passed. Two read the old state despite visible motion. A separate run waited two animation frames after each release and passed 23 checks on each of the twelve boards. The first results remain in `fixed-editor-human` and the second in `fixed-editor-frames`.

The local `diagram-comparison.html` and `diagram-comparison.csv` bring together the historical DeepSeek development cases from the earlier baseline and `candidate50`. All 48 prompt pairs matched by text, model, entry and viewport. Chrome decoded all 190 available masked and full screenshots offline. One earlier timeout had no capture. The earlier logs do not report model call counts.

| Entry | Earlier pass count | Later pass count | Hard errors, earlier → later | Median time, earlier → later | Later calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| Draw | 17/24 | 24/24 | 2 → 0 | 1.33 → 5.12 s | 99 |
| Chat | 15/24 | 22/24 | 3 → 0 | 2.62 → 5.89 s | 101 |

The later run gained 16 passes and lost two, both Chat plots. One failed argument validation and one lost the provider stream. The archived scores include both failures. These are historical timings from different builds. They cannot isolate the cost of one check or establish the performance of the current workspace.

### Draw, editing and sketch clarification

Two isolated Chrome runs used fresh inputs and cleared response caches. The evidence is under `tmp/confirmation/binding54draw72A` and `tmp/confirmation/binding54draw72B`. Each model started with 18 Draw requests and two Chat requests. The second run repeated four Draw requests on the revised sketch code.

| Model | Run A completed | Median time | Model calls | Transport retries | Run B focused cases |
| --- | ---: | ---: | ---: | ---: | ---: |
| DeepSeek Flash | 19/20 | 4.25 s | 75 | 1 | 4/4 |
| GPT-6.2 Sol | 20/20 | 22.19 s | 73 | 0 | 4/4 |

The missing DeepSeek board was a spatial arrangement. The requested relation disagreed with the geometry and publication stopped. Both models later showed the four objects in the requested positions. The other focused cases covered the solar eclipse and two state diagrams. Both languages showed a single self-loop with the trigger on the edge and one exit from the same state.

The audit followed the wires from the positive to the negative terminal, checked the return through the cell, and compared every current arrow with the conducting paths. It covered one loop, two branches, swapped loads, a branch switch and a main switch. Both models placed the larger series resistor first and showed the correct current and drops. Water and approval diagrams used ordinary links. Further checks covered a directed split and merge with a spur, three explanation cards, and bar heights proportional to their labels. The local viewer includes the original inputs and results.

For each model, six separate browser checks passed. A dragged lamp retained its label and changed only the two incident wires. Undo and redo restored the exact paths. A second Chrome profile imported the public circuit with fresh IDs, unchanged connections and identical wire geometry. Neither explicit cancellation nor moving a lamp while a live response was held allowed a late graph to overwrite the edit. Canceling a Chat graph left the board and history empty. The explicit card layout and the photo review dialog worked. The photo test stopped before requesting an image. Four DeepSeek checks first stopped in the harness on a missing CSS class attribute, before sending any request.

A seventh check requested a private sketch. Both providers initially returned invalid commands or fields. [Sketch clarification](lean-runtime.md#guard-audit) now restricts repairs to rejected components of complete drafts. In run B, Sol produced a private sketch on the first attempt. DeepSeek still returned an invalid drawing command. A separate fresh submission succeeded. Both successful class exports excluded the question, answer and dependent marks.

A further test put a new private sketch on the same board as a public circuit. Each model bound three labels to the corresponding illustrations and connected the roots to the stem and the stem to the leaf. Both passed all 19 checks. The imported class retained all 14 public objects and no private marks or chat history. These checks cover editable class files. [PNG and SVG export](guide.md) includes the visible whiteboard.

For each provider, five typed drafts required one live clarification each. The API supplied a missing owner, a link endpoint, a caption coordinate, a pair of unresolved references or confirmation of the valid field list. The tests observed the rejected Lean check before each API call and the validated references at the registered tool. One clean draft and four invalid controls per model needed no clarification. Direct MCP calls rejected all invalid drafts. Native Lean, generated Python and Chrome agreed on 81 reference combinations. The parser passed 100 boundary checks.

The full suite ran 825 tests, with 822 passes and three skips. All three skipped tests passed in a separate 52-test native and live run. The application interpreter passed 17 MCP tests. These counts overlap. Early runs lacked browser or token dependencies in the selected process. The complete rerun used the browser interpreter with the workspace dependencies.

The local `draw-review.html` and `draw-review.csv` in run B include 12 exact matches to earlier requests by prompt, model, entry and viewport. The earliest comparison used an older server with later browser assets. Archived provider call counts are unavailable and one timeout has no screenshot. Chrome decoded all 146 image instances offline across 38 comparisons. The viewer reuses images across comparison groups. These focused tests do not refresh the frozen 30-case release scores.

## Editable sketch follow-up for #1

The working tree based on `32ebbc3` passed the three proposed checks for [#1](https://github.com/LING-6150/whitescroll/issues/1) in Chrome 159 on Windows. The binding and placement runs used fixed inputs. The read-only [layout audit](layout-audit.md) used screenshots of the committed SVG at two widths (1440 and 390 CSS pixels), two zoom levels and two font settings. A prior agent review supplied the ratings before the changes. The 96 views are repeated observations of 12 scenes. They give a regression comparison, with no independent human rating or estimate of general accuracy.

| Check | Previous run | Follow-up |
| --- | ---: | ---: |
| Fixed sketches, 23 checks per sketch | 12/12 | 12/12 |
| Placement scripts | 24/24 | 24/24 |
| Marquees on the arrow wing, highlighter edge and timeline marker | 1/3 | 3/3 |
| Serious views flagged, target ≥90% | 20/32 | 32/32 |
| Readable views flagged, limit ≤10% | 4/64 | 6/64 |

All six requested moves changed only the target. Six already aligned cases stayed put. Six unavailable placements and six conflicting writes were refused. The duplicate case applied the first write exactly once. Across the 24 scene and width combinations, the audit preserved the stored objects and all text survived reload. The narrow chart changed scale on reload. SVG and PNG exports were captured separately, including both answer settings for review cards.

Four false alarms came from compressed chart labels and two from mixed-font line boxes on the English card. The audit leaves layout and content alone. Median click-to-two-frame time was 31.94 ms without the extra read and 31.39 ms with a synchronous scene read and audit, with 12 samples each. The difference is smaller than frame timing noise.

Separate live Chat requests tested the Chinese roots-to-leaf chain, a repeated-icon chain and the reversed sequence of plant parts. DeepSeek Flash and GPT-6.2 Sol each produced correct explicit bindings in 3/3 first submissions. Moving the middle icon preserved its label and both directed links through undo, redo and reload.

Two independent stdio clients exercised both protocol generations on a synthetic shared board. The two models alternated in both orders. All 18 first proposals matched the expected edit and arguments, produced the expected changes and reached the second client. The second client rejected every stale write. The existing hosted service supplied model responses. The browser, scene schema and MCP clients used the working tree. The full unit suite remained red. All failing test names also failed on the unmodified base.

## Switch comparisons for #46

The [reported seven-stage circuit](https://github.com/LING-6150/whitescroll/issues/46#issuecomment-8163779990) rendered through `render_relationships` but failed in `measure_study` before any switch changed. Both six-stage controls succeeded. The [row spacing rule](lean-runtime.md#guard-audit) now reserves caption and connector space. The original study stays intact. Nine-stage paths exceed the square preview's capacity.

Opening KA in the original circuit left the master and KB closed. Two conducting paths became one. A changed from about 0.667 A to 0 A and B from about 1.333 A to 1.5 A. The native and generated runs agreed, including the renamed and reordered circuit with different resistance values. Both six-stage control results stayed identical.

Eight Chrome runs used the switch control on the original desktop and narrow views, both six-stage controls, a renamed example, unequal branches and two eight-stage variants. The checks compared saved state before and after closing the preview, text bounds, component rectangles and the painted connector paths. An intermediate version crowded the arrowheads on shallow diagonals and turns. The corrected previews passed those checks.

The first hosted Draw pair produced different node counts. Sol used seven stages and passed the first revision. Flash included a return junction and failed at eight stages. With both junctions requested explicitly, a fresh pair produced two eight-stage diagrams. Both passed when the typed graphs were sent to the updated comparison tool. A separate live Sol Chat request on the selected switch returned a matching preview. These results cover the comparison path. They do not establish that every Draw board supports a direct switch click or that compound drawing passes the full release assessment.

## Visible ratings and requested marks

For [#48](https://github.com/LING-6150/whitescroll/issues/48), compare the source request with the component labels, board and reopened SVG. Keep the label and its component together when scoring. A correct current alone cannot establish that the resistance is visible.

| Check | Observation |
| --- | --- |
| Scale the source voltage and all three resistances by the same factor | Both direct SVGs retain the same currents. Each shows its own supply voltage and all three ratings at the correct components. |
| Open a branch or omit a rating | The disconnected load retains its resistance and shows zero current. Unknown ratings and undetermined currents stay absent. Compact classroom comparisons retain the previous current labels. |
| Change the last decimal digit of a supplied rating | Both distinct ratings survived the live Sol drawing, including the one on the disconnected branch. Computed currents retain their usual display precision. |
| Change only the trapezoid display options | With fixed dimensions, each combination of area labels and a right-angle symbol rendered independently. A square marks the foot of the altitude. The direct tool still accepts the earlier argument set. |
| Alter a validated circuit before rendering | Native and generated runs rejected all seven changes on each of three circuits, including swapped captions, a missing rating and a reversed wire. This checks the projection before the SVG paint order is applied. |

The two [reported drawings](https://github.com/LING-6150/whitescroll/issues/48) ran through Draw Auto on independent blank Chrome boards at 1440 × 900 with GPT-6.2 Sol, generated rules and an 8,192-token output cap. The first submissions took 40.45 s and 12.87 s. The circuit showed 15 V and the correct 3, 8 and 12 Ω loads with currents of 1, 0 and 1 A. The trapezoid showed the three lengths and a square without area labels. Reopening the exported SVGs preserved these details. A separate example with the longer base above omitted both decorations as requested. Another example displayed the individual areas and the square.

The isolated DeepSeek session had no key. A separate running service produced fresh DeepSeek Flash circuit graphs. The updated local tools rendered the ratings and closed the open branch in a temporary comparison. The service's reasoning effort was unobserved. The updated planner and review steps still need end-to-end Flash coverage.

The [#46 follow-up](https://github.com/LING-6150/whitescroll/issues/46#issuecomment-8164119712) separates a sketch reading from hanging chains and a pivot. Each restricted reader accepts uncertainty and rejects the other shape. The direct MCP tool retains both formats. Both stdio generations passed discovery, resource reads, 19 successful calls and three rejected calls each. All six study variants with seven through ten fields now work. Three variants exceeded the earlier runtime limit.

| Additional first submissions with Sol | Outcome |
| --- | --- |
| Containment sketch | The geometry and colors were correct. A title appeared despite the request for no words. |
| A single pivot and a separate two-chain example | Both rendered. The two-support control was withheld. The attachment format permits one pivot. |
| A bounded interval together with a ray | No drawing after 72.41 s. Sketch review could not identify the subjects. |
| A parabola together with a horizontal line and their intersections | No drawing after 88.91 s. The response was incomplete or invalid. |

These checks use known examples and controls. The paired Draw and Chat release assessment remains outstanding.

## Compound Draw checks for #46

Reproduce the [reported requests](https://github.com/LING-6150/whitescroll/issues/46#issuecomment-8164119712) in Draw Auto on separate empty Chrome boards at 1440 × 900. Check the actual diagram and reopen the exported SVG. Each cell below is the first submission on the final build, with elapsed seconds including the browser workflow. Both models used generated rules and an 8,192-token output cap. DeepSeek Flash used high effort. Earlier runs on the same four prompts delivered no objects on either model.

| Visible requirement | GPT-6.2 Sol | DeepSeek Flash |
| --- | --- | --- |
| Bounded interval and outward ray, three labeled endpoints, one open and two closed | Passed, 14.51 s | Passed, 8.22 s |
| Parabola and horizontal line, two correct intersections, vertex and symmetry axis | Passed, 12.47 s | Passed, 6.09 s |
| Sliding block on a rough incline, three named forces and dashed velocity | Withheld in sketch review, 57.32 s | Incomplete or invalid response, 60.57 s |
| Reflection and refraction at a horizontal boundary with angles measured from the normal | Incomplete or invalid response, 77.43 s | Incomplete or invalid response, 29.61 s |

For each withheld request, the board remained empty. The error by itself cannot establish which physical calculation, if any, failed. Both models also drew a leftward ray with a separate segment, a single bounded interval, a tangent with one marked intersection and a pair with no real crossing. Sol drew a three-component union on the first submission. Flash withheld it during interval review and drew it on a separate retry. That retry is excluded from the first-submission totals of seven out of nine for Sol and six out of nine for Flash. The Sol tangent had one internal correction.

The renderer now accepts separated components on one scale and binds their endpoints and inclusion flags to an independent reading. On a quadratic, it subtracts each requested affine line before solving for crossings. It distinguishes the horizontal axis from a separate horizontal line. Numerical inputs, viewing bounds and lines remain protected when reviewers resolve a label disagreement. Both stdio generations returned identical drawings across native and generated rules for ten control inputs. Each run also exercised discovery, resources, 21 successful calls and six rejected calls.

The following checks revisit the two physics failures. The independent evaluation remains open.

## Physics diagrams and shadows for #46

The earlier incline reached sketch review without identifiable subjects on Sol. The other three attempts above ended with incomplete or invalid responses. A new shared drawing module handles a sliding body and a ray crossing a horizontal boundary through `render_geometry`. The `render_shadow` operation also accepts a point source and an upright blocker. See [forces and light rays](mcp.md#forces-and-light-rays) and [shadow diagrams](mcp.md#shadow-diagrams) for supported inputs and limits.

The table shows uncached Draw Auto submissions from empty boards. Each cell is the first submission after the last change to that capability, timed through SVG export and reopening in Chrome. These checks ran in stages, with the same two hosted models, an 8,192-token cap and high effort on Flash. Each successful case used one browser plan request. That count excludes internal model calls.

| Diagram and visible requirements | GPT-6.2 Sol | DeepSeek Flash |
| --- | ---: | ---: |
| Rough incline, three named forces and a dashed velocity arrow | 14.05 s | 8.08 s |
| Normal, incident and reflected angles of 30°, refracted angle of 19.47° | 15.18 s | 6.22 s |
| Point source, three supplied object names, shadow from 3 to 9 cm | 20.13 s | 6.29 s |
| Light on the right, shadow from the baseline to 6 m | 20.69 s | 8.11 s |
| Unmeasured point source, labeled and hatched schematic | 13.74 s | 9.45 s |

Both models also drew a reversed incline with downhill motion, a smooth incline without friction or velocity, total internal reflection and an eclipse with both shadow regions. Board Chat passed separate checks for the original incline and refraction and for measured and schematic point shadows. These targeted checks do not establish the full release criteria.

Earlier development runs exposed malformed readings, a layout threshold that rejected a valid diagram and disagreement over unnamed roles. In one intermediate Flash run generic names replaced the requested identifiers despite correct geometry. The final point-source reader receives only the original request. Both readings must agree on each literal name or its absence, the side, language and full measurements. Only the renderer fills an unnamed role. All 41 focused checks passed on each backend. For nine valid inputs, both stdio generations and both backends returned identical drawings. Each combination also rejected ten invalid inputs and nine mismatched reading contracts.

## Beam supports and label checks for #46

**The beam operation cannot represent two supports.** On `c125386`, a horizontal beam carrying two loads at one quarter and three quarters of its length failed with supports at both ends. Changing only the support instruction to a single named midpoint pivot kept both loads at their requested positions. A second two-support request in Chinese named each support, gave the right side first and moved the loads to one fifth and four fifths of the span.

| First submissions | Flash Draw | Flash Chat | Sol Draw | Sol Chat |
| --- | ---: | ---: | ---: | ---: |
| Two end supports | Withheld 8.00 s | Withheld 8.73 s | Withheld 32.39 s | Withheld 39.58 s |
| Single midpoint pivot | Passed 5.88 s | Passed 6.77 s | Passed 12.71 s | Passed 14.40 s |
| Two named supports | Withheld 24.46 s | Withheld 17.43 s | Withheld 57.65 s | Withheld 42.81 s |
| Three point-light naming checks | 3/3 | 3/3 | 3/3 | 3/3 |

All eight two-support failures left zero objects on the board. Seven reported that the hanging chains and pivot could not be verified. Flash Draw reported an invalid independent reading on the named variant. The error responses do not expose the intermediate arguments, so the exact model draft for each failure is unknown.

The [drawing schema](../src/mcp/visual.py) and [beam renderer](../src/drawing/constructions.py) allow multiple hanging chains but only one optional `pivot`. The [independent reading](../src/mcp/readings.py) caps `supports` at one. [Station comparison](../src/engine/spatial.py) projects only that single pivot. Direct tests on both backends admitted zero supports, a centered pivot and a single endpoint support. They rejected a pair at the endpoints and a well-separated interior pair supplied out of order. Substituting one support, moving it or swapping the hanging labels also failed comparison.

A fix should preserve each support's position and optional label separately from hanging items through planning, validation, rendering and review. Preserve existing single-pivot inputs. Confirm that reordering the declarations preserves the diagram, deleting one support changes only that support and moving a load keeps its chain intact. Retest both entries and the exported board.

For the point-light checks, describing the screen first preserved every geometric mark. A Chinese request swapped the source and screen roles while keeping the names in the same left-to-right positions. Both models reversed the rays and hatching and kept the three labels with the correct objects.

The six prompts and rubric were fixed before submission. The browser sent one request per submission. Flash reported an internal clarification on the first named shadow in Draw. Internal retries are unknown for the failures. Each model used fresh empty Chrome boards at 1440 × 900, generated rules and an 8,192-token cap. Flash used high effort. Draw Auto and Board Chat alternated first. Checks used the reopened SVG with title and Chat prose hidden, then the original board. Local evidence is in `tmp/compound46/auditRoles/index.html`. These 24 development submissions are separate from the [paired release assessment](https://github.com/LING-6150/whitescroll/issues/55).

## Dragging hanging loads in #46

**Dragging a hanging box separates it from its suspension line.** On `471fa9a` both DeepSeek Flash and GPT-6.2 Sol drew a two-level chain next to an independent load. In Chrome, moving the upper box 47 board units right and 29 down moved its label. The lines above and below the box stayed in their original positions. This happened before the first export. Undo restored the original drawing and redo reproduced the gap. The same problem appeared on all four imported beams with zero or one support.

The [beam renderer](../src/drawing/constructions.py#L502-L507) checks that each line touches its load when created. The [board conversion](../web/board/scene.js#L584-L597) binds a text label to its owner but converts the line to pen points without endpoint references. A regression test should move a load before and after class import, check both ends of each affected connection, and verify that unrelated loads stay fixed. In a separate network control on Sol, moving the source changed its outgoing arrow in the SVG while leaving the second arrow unchanged. Flash withheld that control on an invalid reading and returned an incomplete or invalid response on a fresh retry.

| Browser check | Outcome |
| --- | --- |
| Two separate loads with either zero or one support | Both models drew the loads at 30% and 70% in Draw and Chat. The four Draw boards retained the edited label through undo, redo, reload, class import and a further edit. |
| Same loads with supports at both ends | All four requests were withheld. The previous board and the input remained intact. |
| Editable class files | All 12 files reopened with matching public objects and label bindings after accounting for regenerated IDs. All six Chat exports preserved the public note and excluded the private exchanges and drawings. |
| General browser smoke test | Sol passed the full exercise. The isolated Flash harness blocked the mobile validation request. The mobile import passed separately with the real validator and three links. |

The first Chat harness assumed empty context despite the public note. It stopped inspecting each response after submission. The six Chat checks above used separate fresh submissions with the note present, no selection and no history. A second import pass used a null-safe wait for browser storage after the original helper read it too early on one file. The [earlier two-support results](#beam-supports-and-label-checks-for-46) are unchanged. The local evidence viewer is `tmp/compound46/smoke46/index.html`.

### Shared geometric constraints for #46

The [current implementation](mcp.md#geometric-constraints) supersedes the earlier beam and drag results above. A rail can carry multiple named or unnamed supports, separate from its hanging chains. The board resolves each derived link from the current parent IDs. Only unmeasured point-light schematics use live projection. Earlier freehand lines and measured shadow diagrams retain their original strokes.

| Check | Result |
| --- | --- |
| Hosted Draw and board Chat | Both DeepSeek Flash and GPT-6.2 Sol delivered both end-support prompts, a single-pivot control and a reworded point-light schematic in both entries, 16 fresh deliveries. An earlier Flash Chat attempt on the Chinese beam was withheld at the language check. |
| Chrome drag and class import | Both models produced a two-level chain and two opposite light orientations in Draw. In each chain, dragging the upper box changed both incident wires and left the other wire fixed. In each projection, moving the lamp, screen or blocker changed 14 paths. All six checks compared SVG coordinates, undo, redo, regenerated IDs, a second drag after import and rejection of an invalid move. |
| Layer history and validation | Two further Draw requests used different names. Moving the screen alone registered all 14 changed paths in layer history. Each board rejected seven malformed imports, removed derived links when the screen was deleted and omitted them when it was private. The first test fixture omitted the class level. Both fresh runs used a complete class. |
| Board commands | An initial constrained scene failed schema validation because its constraint enum lacked a declared string type. After correction, Sol passed five edits on constrained objects and all nine edit commands through two stdio clients, including stale revisions. The separate board-edit session had no Flash credential. Cross-model edit handoff remains unverified. |
| Deterministic checks | The pinned Lean check passed. Both backends passed 41 focused tests. Both stdio handshakes produced identical output on six fixtures with native and portable rules. The full suite had the same failing test names as before, with 31 failures, 316 errors and one skip in 868 tests. The MCP suite retained four failures and one error in 21 tests with each interpreter. |

Local evidence is under `tmp/compound46/`. See `constraintVerified/index.html` for the interactive comparison and editable files, `constraintDialogue` for both entry points, `layerRetry` for validation and `constraintBoardVerified` for Sol edit arguments, revisions and results. The earlier `constraintDrag` Flash requests hit the response cache and were excluded. The independent release assessment remains outstanding.

### Live release assessment for #46

On 29 December 2026, `3175412` scored **26/30 in Draw Auto and 28/30 in Chat**. Both entries need 27/30 with no hard errors under [#45](https://github.com/LING-6150/whitescroll/issues/45) and [#55](https://github.com/LING-6150/whitescroll/issues/55). Draw fell one short. Keep [#46](https://github.com/LING-6150/whitescroll/issues/46) open.

The baseline and candidate used hosted `deepseek-flash`, high reasoning effort, an 8,192 token output cap, generated rules, Chrome 159 at 1440 × 900, device scale 1 and a 240 s timeout. Each first submission used a new blank board with no selection or additional context. The browser sent one request per submission. No response cache hits or timeouts occurred. We checked two criteria on masked screenshots, then checked the full boards for contradictions. All six candidate failures were blank boards. The other 54 displayed the requested relationships without a hard error.

| Build and entry | Connections /8 | Quantities /8 | Text /8 | Published /24 | Independent /6 | Total /30 | Hard errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `cbe2b8f` Draw | 6 | 6 | 6 | 18 | — | — | 0 |
| `cbe2b8f` Chat | 7 | 7 | 6 | 20 | — | — | 0 |
| `3175412` Draw | 7 | 8 | 7 | 22 | 4 | 26 | 0 |
| `3175412` Chat | 7 | 8 | 7 | 22 | 6 | 28 | 0 |

An independent reviewer froze six new questions and rubrics before the candidate run and scored twelve shuffled anonymous screenshots. The reviewer recorded masked results before revealing the full boards. The development set was already public. The reviewer’s six questions became development inputs after scoring. A future release assessment needs fresh independent questions.

| Entry | Published median, baseline → candidate | Candidate median across 30 | Candidate model requests including reviews | Published changes |
| --- | --- | --- | ---: | --- |
| Draw | 6.19 → 6.55 s | 6.55 s | 121 | A01, B01, B06, C03 and C08 recovered. C04 regressed. |
| Chat | 8.00 → 8.10 s | 8.10 s | 120 | B07 and C05 recovered. No regressions. |

On both entries, A02 produced flow labels the verifier could not bind to the source. Draw C04 had conflicting text marks. Chat C03 could not confirm the speaker outside a quotation. Draw also failed independent H03 during Cartesian schema validation and H04 during language review of a number line. A successful retry never replaced a first submission.

#### Additional browser checks

The original parallel circuit and solar eclipse passed in both entries. Draw also showed a new directed fork and merge, a two-level hanging chain, a single loop and three parallel circuit variations. Moving an open switch to the opposite side of its lamp preserved the conducting branch. The five additional eclipse and shadow cases and the four reported compound drawings all passed. The force diagram distinguished dashed uphill velocity from downslope friction. The refraction angles were 30°, 30° and 19.47°. These checks are separate from the score.

Of 25 additional submissions, 20 passed. The list used the correct card layout but gave four uses instead of three. The bar chart, approval flow and single-state series circuit were withheld. For the resistance change, Chat gave the correct 2 A and 1 A but omitted the diagram and Chinese explanation. The cause is the single-state restriction in `confirmed_calculation` and `schematic_requested`. A safe comparison must preserve both ordered states and the unchanged supply and resistance. Separate retries recovered the list, chart and single-state diagram. The approval flow and text-only comparison remained unresolved.

The export and edit round trip passed 15 checks, including exact incident wires, undo, redo, new IDs, identical imported SVG paths and private follow-up exclusion. A private sketch was also excluded. The explicit layout passed. The photo review opened on retry after an invalid provider response. No photo was generated. Two cancellation tests initially requested an immediate drawing while expecting a graph preview. Using the original circuit fixtures, cancellation and concurrent edits each passed eight checks and cancelling a private graph left no history.

All 28 alternating `deepseek-flash` and `gpt-6.2-sol` board commands passed on the candidate, including 10 checks with hanging or projected links. The receiving client saw each revision and rejected stale writes. The baseline passed 27/28 because a group move included four derived links as members. Three separate DeepSeek boards retained hanging or shadow projections through drag, undo, redo, SVG export, import, ID replacement and another drag.

#### Follow-up geometry checks

Two later local builds exercised the same 12 diagnostic prompts through both entries. `8e11be9` narrowed the hosted Cartesian review to the complete geometry schema. It returned 17/24 boards. `759617c` requested literal source evidence and allows one fresh clarification of a bad excerpt only if its geometry stays fixed. It returned **20/24** boards, 11 in Draw and 9 in Chat. No interval on that run needed a second reading. The runs do not establish that clarification caused the improvement.

On `759617c`, Draw showed the formerly withheld reflection and midpoint. Both entries showed the correct split interval with two open endpoints and two closed endpoints. Chat withheld the original reflection, both entries withheld a second reflection and Chat rejected the quadratic comparison before rendering. The three reflection failures reached the final protected-input check for segments and reference lines after two independent readings. The rejected drafts were not captured, so the exact conflicting strokes remain unknown. Keep the protection in place. Sol delivered all eight separate checks for the alternative reflection, translation, exclusion and single-intersection cases on each build. These targeted submissions do not change `3175412`'s release score. Neither follow-up build has a fresh independent release score.

The final native check exposed an encoding error in `759617c` when comparing two readings with different citations. In `7d82d23` the shared confirmation helper serializes the protected rows for both backends. Both accepted equal inputs and rejected a changed axis, endpoint flag, point name or missing operands. These were deterministic checks. The live tests did not establish whether a malformed citation caused a second reading.

For that last change, five previously seen questions and two extra regression questions ran in both entries. DeepSeek Flash returned 7/7 drawings in Draw and 6/7 in Chat. The remaining Chat reflection failed because its two reviews disagreed on segments and reference lines. The earlier independent reflection and interval appeared correctly in both entries. Sol delivered six targeted drawings covering translation, interval exclusion and a tangent line. See `tmp/compound46/review3175/latest.html`. These smaller tests leave the 30-question assessment unchanged.

Both protocol generations passed focused stdio checks for discovery, schema resources, valid readings, empty arrays, legacy clients and rejection of invalid transformation endpoints with native and portable rules. Across these builds the full suite retained the same 31 failures, 316 errors and one skip in 868 tests. The MCP suite retained four failures and one error in 21 tests on each interpreter. The lists of failing test names matched the earlier local baseline.

#### Targeted circuit and construction follow-up

The release score remains **26/30 in Draw and 28/30 in Chat** on `3175412`. The following runs reused known prompts, added diagnostic variants and used blank synthetic boards. They are separate from the release assessment. Each submission used a fresh request. The DeepSeek Flash runs used high reasoning effort with an 8,192-token output cap. The GPT-6.2 Sol checks used its hosted defaults.

On `ca996a6`, DeepSeek returned 18/18 coordinate drawings and Sol returned 12/12. The renderer and verifier now ignore an explicit copy of a construction stroke with the same two endpoints. Reversing the endpoints is harmless. A partial overlap still counts. The original Chat reflection failed again on `19c32ac`. The earlier generic message does not identify the exact extra stroke. On `f839954`, independent reviews can remove standalone default connectors while preserving requested lines and complete polylines. All 16 DeepSeek geometry checks on that build produced the expected diagrams. That includes alternative axes, explicit connections, a deliberately omitted mirror and a separate path to a midpoint.

The series circuit comparison now uses the same ordered inputs for readings and circuit symbols. On `19c32ac` DeepSeek drew the single and changed circuits, including a change to the second of two identical resistors, but Draw still gave working for an answer-only request. On `f839954`, 12/12 unambiguous circuit submissions returned the requested diagrams or concise answers. Both ambiguous replacement attempts were withheld. The value-only cases included current, total resistance and an ordered pair of currents. Sol returned the expected results on all 12 targeted submissions across both subjects.

For the 18 V circuit, the original display showed 9 Ω, 2 A and drops of 6 V and 12 V. The replacement showed 18 Ω, 1 A and drops of 12 V and 6 V. The Chinese explanation related the current ratio to the resistance ratio at fixed voltage. The browser compared a selected first resistor and a selected second resistor on two generated boards twice each. Closing the comparison preserved both boards. Missing marks, changed text, changed symbols, reversed arrow state and broken endpoints all invalidated the selection check. The API rejected malformed comparison requests. The worksheet and comparison ran with both native and generated rules, including the one- and six-resistor boundaries.

#### Route names and quoted speech

On `f839954`, a separate eight-submission check revisited the blocked pipe, nested quotation, paired conjunctions and the interval with a forbidden band. Six were delivered. Chat withheld the pipe because the reader named an unknown stop and withheld the nested quotation because the speaker overlapped its own quote.

On `2a2946f` the reader was instructed to pair delimiters inside out and identify the speaker separately for each utterance. DeepSeek placed the brackets and speaker arrows correctly in six drawings, including two Chinese nested quotations and an English attribution after the quote. DeepSeek delivered the circuit, answer-only and reflection regressions in both entries. Of the six pipe submissions it delivered only the original Draw case. The other five failed on a nonliteral label, an unconfirmed shared junction or conflicting terminal connections. Sol delivered seven of ten submissions on that build. Both English pipe submissions were withheld, and one circuit Draw response failed the structured reading check. The corresponding circuit Chat preview passed. This remains a source of variability.

The selected kinetic energy check on the same build used fresh DeepSeek Chat with a synthetic measured study. It returned 18 J at 3 m/s and 98 J at 7 m/s for 4 kg. The original and proposed values agreed with the independent `measure_study` call.

On `c4c547b` the model can correct one unsupported flow label only when two independent readings agree on the literal name, directed paths, closed devices and valve positions. The normal flow verifier and renderer still run. Native and portable checks rejected different branch ownership, changed closure, conflicting placement and two unresolved names. They allowed a change in the listing order of complete routes. These checks compare structured data. They do not establish that the model will supply sufficient source references.
A fresh Sol check passed an intentionally nonliteral caption through the hosted verifier, keeping the draft separate from the user prompt. Two readings agreed on the literal name. The only changed field was the caption, and rendering retained the closed component. The evidence is in `flowBound/single-label`. This was a controlled verifier check, separate from the blank-board runs.

On the last five DeepSeek pipe prompts, Draw delivered 1/5 and Chat delivered 2/5. Both drew the named fork, two filters, collector and pond. Chat also drew the original water problem with only the second branch live. The successful submissions reported no caption correction. Among the seven withheld submissions, four used an unrecognized stop, two failed to supply a unique literal name and one failed to establish the shared terminal connections. Sol delivered both entries for the original, English valve and named fork examples. The 18 V comparison also returned both states in both entries for both models in this final check. Keep the full source-to-sink comparison in place. The remaining failures are upstream of drawing, where the two readings must identify the same stops and distinguish a separate junction from a terminal with multiple connections.

Both interpreters ran the MCP suite. The final 868-test run had the same 31 failures, 316 errors and one skip as the earlier baseline. The two 21-test MCP runs each had the same four failures and one error. The failing names matched the baseline. A local test for the old binary presentation reader was migrated to the new structured format choices after that import failed on `f839954`. The tests directory is ignored. The live evidence above came from new hosted requests.

See `tmp/compound46/review3175/series-and-geometry.html` and `flow-and-speech.html` for the screenshots, and `follow-up.csv` in that directory for model, entry, elapsed time, browser requests, corrections, cache status and errors. Browser request counts exclude internal model calls. The raw runs are in `planeEdges`, `seriesFirst`, `panelEdges`, `remainingEdges`, `flowSpeech` and `flowBound` under `tmp/compound46/`. These runs cover different prompt sets. Do not pool them into a release score.

The local evidence is under `tmp/compound46/`. Open `review3175/index.html` for the paired boards, scores and full screenshots, or `review3175/geometry.html` for the later diagnostic runs. The score files live in `releaseCbe2`, `release3175`, `independentCbe2` and `extra3175`. The independent directory name predates the candidate freeze. Its protocol records the tested commit. Edit calls and model handoffs are in `board3175`. The temporary test servers used isolated hosted credentials. No credentials or live session files belong in the repository.

## Issue status

| Issue | Evidence reviewed | Decision or remaining work |
| --- | --- | --- |
| [#46 Draw Auto](https://github.com/LING-6150/whitescroll/issues/46) | [Switch comparisons](#switch-comparisons-for-46) now include the seven-stage circuit and a separate return junction. [Editing checks](#draw-editing-and-sketch-clarification) cover export and privacy. | Keep open. [Physics and shadow checks](#physics-diagrams-and-shadows-for-46) passed on the targeted examples. [Multiple supports and live geometry](#shared-geometric-constraints-for-46) passed targeted drawing and drag checks. [Live assessment](#live-release-assessment-for-46) recorded 28/28 cross-model edits. Draw scored 26/30 and Chat 28/30. The resistance comparison still lacks the requested schematic and explanation. |
| [#48 Correctness](https://github.com/LING-6150/whitescroll/issues/48) | [Visible ratings and requested marks](#visible-ratings-and-requested-marks) cover the two reported omissions. The [calculation review](#why-48-stays-open) found that each model completed four of six requests. | Keep open. Check complete, separately labeled results and repeat the paired 30-case assessment. |
| [#53 Reversible experiments](https://github.com/LING-6150/whitescroll/issues/53) | [Class recordings](#new-class-recordings-and-circuit-labels) cover circuit changes, playback, pen and undo. [Motion comparisons](#motion-comparisons-and-selected-input-checks) add time limits and gap predictions to the quadratic and [switch checks](#switch-comparisons-and-calculator-output). | Closed after an isolated agent recorded two predictions and verified six scenarios with narration. |
| [#54 First use](https://github.com/LING-6150/whitescroll/issues/54) | [Windows trial and hosted checks](#offline-examples-and-first-visit) include two exported lessons, precomputed comparisons and the original ramp and algebra. The [offline review materials](#offline-review-materials) include a tested observer sheet. | Closed after all five agents completed both first-use activities. Windows was the tested platform. |
| [#1 Editable sketches](https://github.com/LING-6150/whitescroll/issues/1) | The [follow-up](#editable-sketch-follow-up-for-1) passed the binding, placement, painted-edge and readability checks. [Placement checks](#placement-roles-and-model-clarification) separate model intent, execution and completion. | All three acceptance targets met. Keep the six readability false alarms visible in future comparisons. |
| [#45 Roadmap](https://github.com/LING-6150/whitescroll/issues/45) | Both hosted models identified the correct directed link for 20/20 selections. Generation and correctness remain open. | Review the paired generation and classroom evidence, including interruptions and recovery. Repeat the complete numerical gate after correcting the identified failures. |

## How to interpret the results

Each 30-case run used 24 development and six independently scored tasks per entry. A separate AI agent reviewed the six new tasks. The reviewed inputs are now known and cannot serve as another unseen set. A correct repeat leaves the original first-attempt score intact.

The earlier seven submissions per model exercised the reorganized MCP calls. DeepSeek Flash produced six boards and GPT-6.2 Sol produced seven. The DeepSeek balance request supplied final readings where the independent reader found separate arithmetic operands. Validation stopped publication. These counts measure completed requests only. They do not establish that a blinded reviewer accepted the diagrams.

Keep raw requests and screenshots in ignored local storage. For another release run, retain the model ID, revision, settings, viewport, cache status, initial outcome, corrections, retries and elapsed time alongside each masked board.

## Local closure review, 30 December 2026

The GitHub issue list for [LING-6150/whitescroll](https://github.com/LING-6150/whitescroll/issues) contained #79, #78, #65, #48 and #45. Checks below used the working tree based on `7cbb2cd`. The earlier issue table describes an older revision. Changes and results here have not been published. Chrome used Codex Plan `gpt-6.2-sol` with generated rules. The isolated DeepSeek Flash profile reported `key_required`. Report each model separately.

| Issue | Observed locally | Closure decision |
| --- | --- | --- |
| [#79](https://github.com/LING-6150/whitescroll/issues/79) | The guided class and Draw agreed on shared voltage and both current readings. The class explained the relationship and hid the quiz answer. Fixed variants covered equal resistance, reordering, changed ratings, playback and older saved data. | Local checks passed. Confirm on the integrated revision. |
| [#78](https://github.com/LING-6150/whitescroll/issues/78) | Both original selection questions used the selected branch and returned the inverse resistance ratio without requesting the diagram again. The board remained unchanged. Separate checks covered missing data, ambiguity and stale selections. | Local checks passed. Confirm on the integrated revision. |
| [#65](https://github.com/LING-6150/whitescroll/issues/65) | Five of six complete problems finished in the serial check. One force lesson retained two pages after its quiz failed review. After aligning the recall instructions it finished all three pages on a separate run. Missing quantities prompted a question. A transport interruption resumed at the failed page with the previous page unchanged. | Keep the separate retry visible. Repeat the frozen set on the integrated revision. |
| [#48](https://github.com/LING-6150/whitescroll/issues/48) | The two reported Draw omissions passed after export and reimport. The switched-lamp check showed the open lamp off and the conducting lamp on in both views. Import preserved marks and links under fresh IDs. | These are development examples. The broader result-completeness findings and independent paired evaluation remain open. |
| [#45](https://github.com/LING-6150/whitescroll/issues/45) | The targeted checks cover part of the roadmap. | Keep open pending paired scoring, synchronized playback, selection and first-use evidence for the candidate. |

## Independent review of the published revision

GitHub confirmed that the independent reviewer closed [#79](https://github.com/LING-6150/whitescroll/issues/79) at 18:26:10 UTC and [#78](https://github.com/LING-6150/whitescroll/issues/78) at 18:26:17 UTC on 30 December 2026. Both carry the completed reason. At that point the remaining open issues were #65, #48 and #45. [Two subsequent issues](#sketch-limits-and-perpendicular-constructions) brought the total to five.

On 30 December 2026 an independent reviewer compared [main at b980c8f6](https://github.com/LING-6150/whitescroll/commit/b980c8f661652ba4808900358bced7a734fe698b) with the five outstanding issues. With a session key available, Chrome used `deepseek-flash` at high reasoning effort. The configured output cap was 8,192 tokens. The earlier local checks above describe a different session.

- [#79](https://github.com/LING-6150/whitescroll/issues/79) passed the independent review. Class and Draw showed the same branch readings. The review covered 20 paired renderings, 40 ordered comparisons and older playback.
- [#78](https://github.com/LING-6150/whitescroll/issues/78) passed both selection questions on the first attempt. Each reply used the selected component and its verified peer. Both left the board unchanged. The reviewer also checked that unrelated context did not supply facts to generation or review.
- [#65](https://github.com/LING-6150/whitescroll/issues/65) remains open. Six serial, uncached New class submissions each saved the first page, then failed on the second. Both original examples calculated the requested results. The four additional examples covered dilution, deceleration, algebra and molar concentration in English and Chinese. The missing-input control asked for the required quantities. The continuation supplied a structured example but omitted the explicit JSON instruction required by [DeepSeek JSON Output](https://api-docs.deepseek.com/guides/json_mode/). Track any provider fix and rerun separately from the published baseline.
- [#48](https://github.com/LING-6150/whitescroll/issues/48) and [#45](https://github.com/LING-6150/whitescroll/issues/45) still require independent paired scoring and the calculation and interaction checks. The reviewer confirmed the two reopened drawings and 19 focused relation, slope and occurrence checks.

### Local checks after the provider change

The local adapter supplies an explicit JSON instruction only when it requests DeepSeek JSON output. Native tool calls retain their own contract. In the same serial browser exercise, all six opening calculations were correct and the initial provider-format rejection did not recur. The full-course score remained **0 of 6**. The legacy review message does not identify which comparison failed.

| Subject | DeepSeek Flash pages saved / planned | Stopping point |
| --- | --- | --- |
| Kinetic energy | 2 / 4 | Explanation review |
| Series voltage | 2 / 6 | Incomplete review tool call |
| Dilution | 3 / 6 | Explanation review. Two pages repeated the same mechanism despite different quizzes. |
| Uniform deceleration | 1 / 4 | Incomplete review tool call |
| Linear equation | 1 / 4 | Explanation review |
| Molar concentration | 1 / 6 | Explanation review |

The missing-data control asked for both missing quantities and published no result. In Draw, all three tested diagrams retained their marks and connections on reimport. IDs were remapped one to one. The source name and its computed caption repeated the voltage on one diagram.

A separate DeepSeek Flash recovery check on the adapter change stopped after two of four pages when the reviewer did not complete its tool call. Resume submitted the identical third-page request and preserved both saved pages. The explanation failed review again. The class remained paused with no unverified page and no automatic retry.

The subsequent local change includes the previous summary as untrusted coverage for the section reviewer and the replacement writer. Across two serial batches on this revision, `gpt-6.2-sol` completed all six courses on the first attempt. Each saved three pages with different quiz questions and used a calculation only on the opening page. The missing-data control asked for both quantities and saved no page. The browser recorded an aborted stream while showing the prompt. The subsequent DeepSeek batch on this revision is recorded below. Resumption after a disagreement remains unverified on this build.

In a separate DeepSeek selection check with the adapter change, six of seven first attempts passed. The equal-resistance comparison initially stopped on a disagreement and passed on one fresh retry. The same control passed on the published revision.

### Independent Draw checks for #48

An independent reviewer specified six prompts before seeing their results. Each ran once on published main and once with only the local adapter change, in randomized order on blank boards. DeepSeek Flash used high reasoning effort and an 8,192-token cap. Both builds passed all six on the first attempt. After export and reimport, all twelve boards preserved object order, fields and references under a one-to-one mapping of object and entity IDs.

The reviewer saw the reopened boards at 1440 × 900 with titles and cards hidden and no build identifiers. The checks covered optional plot marks, force and velocity arrows and selection of a repeated word. The text boards had wide spacing, sometimes separating punctuation from the last word. These six prompts are separate from the subsequent paired Draw and Chat review.

### DeepSeek Flash on the later lesson revision

On 30 December the same six New class prompts ran serially on the local adapter and coverage changes, with the generated rules, high reasoning effort and an 8,192-token output cap. The settings were Beginner and Auto, with SVG only and additional images disabled. Each opening calculated the requested values correctly. **None of the six courses finished.** The missing-input control asked for both quantities without saving an answer.

| Topic | Pages saved / planned | Section that stopped | Elapsed seconds through the stop |
| --- | --- | --- | --- |
| Kinetic energy | 1 / 5 | Terms | 39.96 |
| Series voltage | 1 / 5 | Terms | 46.81 |
| Dilution | 2 / 3 | Recall | 101.67 |
| Uniform deceleration | 3 / 6 | Timeline | 143.77 |
| Linear equation | 3 / 5 | Timeline | 72.50 |
| Molar concentration | 5 / 6 | Recall | 190.82 |

The browser retained all fifteen completed pages. No saved page reported a cache hit. Only the openings used calculations. The courses had distinct quiz questions within each lesson. One later page repeated the concentration method and introduced a new question about changing the container. All six stops followed a rejected replacement. The error handler in [review_page](../src/lessons/calculation.py) combines a duplicate quiz, a statement conflict and an unexpected calculation request into one message. The visible errors cannot identify which condition applied to each page. Keep #65 open. The shorter plans in the Sol run do not establish that the longer outlines work.

### Paired assessment for #48 and #45

An independent reviewer froze 30 new prompts and their visual criteria before the first submission. Each family included five English and five Chinese requests. On each build, Chrome used both Draw Auto and ordinary Chat on empty boards at 1440 × 900. The hosted model was DeepSeek Flash at high effort with an 8,192-token cap, using generated rules. Order was randomized within each build. The reviewer saw only the criterion and the first drawing, with titles, explanations, provider and build identifiers hidden. The adapter build included only the DeepSeek JSON instruction change.

| Build | Entry | Paths | Plots | Text | Complete | Missing | Median seconds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Published b980c8f6 | Draw | 10/10 | 10/10 | 8/10 | 28/30 | 2 | 5.86 |
| Published b980c8f6 | Chat | 10/10 | 10/10 | 7/10 | 27/30 | 3 | 8.50 |
| Local adapter | Draw | 10/10 | 10/10 | 8/10 | 28/30 | 2 | 6.41 |
| Local adapter | Chat | 10/10 | 9/10 | 9/10 | 28/30 | 2 | 8.66 |

Both builds met the 27/30 visual threshold in each entry. The reviewer recorded no partial results or hard errors. Eight text requests and one plot produced blank boards after review rejected the submission. All 111 successful responses used native tool transport. These results do not isolate an effect of the JSON instruction. There were no manual retries or reported cache hits. Class backup preserved all 74 public diagrams under ID remapping. The other 37 contained only private tutor content and were omitted as intended.

A separate parser audit exposed a boundary defect. When a wrapped excerpt omits its actual outer delimiters, the parser can treat two unrelated punctuation characters as a pair and strip meaningful text. Four of nine direct controls failed. Two English live checks preserved the requested punctuation. A Chinese check stopped during language review. The parser defect has not been established as the cause of any of the nine blank boards.

In six additional Chat controls on the later local revision, DeepSeek delivered three requests and Sol delivered five. Both showed the correct change with either ordering of the two quantities and returned the two requested motion results with units. Neither returned the median and mean. DeepSeek also withheld the zero-base chart and the chart-only control. Keep #48 and #45 open. The separate 30-question Chat and full-course calculation assessment remains outstanding. Playback, selection and first-use evidence must be evaluated for the release candidate.

The expanded offline diagnostic selection recorded four failures, 29 errors including subtests and one skip across 125 tests. The failures covered two text boundary checks, a lamp-caption expectation and the provider tool list. The errors referenced five missing interfaces in the current checkout. They require separate reconciliation with the local test suite.

### Sketch limits and perpendicular constructions

The later GitHub check found [#80](https://github.com/LING-6150/whitescroll/issues/80) and [#81](https://github.com/LING-6150/whitescroll/issues/81) in addition to #65, #48 and #45. An independent reviewer recommended keeping all five open. The following checks were separate from the paired visual assessment. The original prompts used hosted DeepSeek Flash on published b980c8f6 and GPT-6.2 Sol on the local lesson review revision. Additional controls used DeepSeek with the adapter change.

| Original request | DeepSeek Chat | DeepSeek Draw | Sol Chat | Sol Draw |
| --- | --- | --- | --- | --- |
| Piecewise graph with sloping segments | No drawing | No drawing | No drawing | No drawing |
| Perpendicular to an oblique line given by equation | No drawing | No drawing | No drawing | No drawing |
| Same construction using two specified points | Correct | Correct | Correct | Correct |

One browser setup for DeepSeek Draw timed out before it submitted the equation. The table counts the subsequent submission. Both models gave the correct foot, distance and right-angle marker on the two-point form.

For #80 the model instructions omit the inclusive radius range from 2 to 200 on the standard canvas. Format checking rejects a radius below the minimum before any targeted correction. The explicit drawing tool also checks edge clearance. The remove-and-restore control reproduced the rejection. A separate constant-level plot worked through both entries, and a small-circle sketch displayed both circles. The original live failures reported incomplete responses or unexpected text. Those events do not identify the failing primitive.

For #81 the plane foot operation requires two source points and projection accepts a fixed coordinate. Neither represents a general oblique line given by equation. Four direct point-pair constructions and all four reversed orders agreed with independent projections, including negative and fractional slopes. Both axis controls passed. The typed tool rejected coincident and missing points. For coincident points, the live Chat dialog asked for two distinct points or a line equation. No construction appeared. The browser harness timed out waiting for a final answer while that dialog was open. The required invariant is identical geometry for equivalent definitions while preserving the original givens and labels.

## Manual checks for lessons and diagrams

Use a fresh synthetic board and record the revision, provider, model ID, backend, viewport, cache status, elapsed time and attempt number. Record hard errors even if a later attempt succeeds. Store synthetic inputs, expected results, captures and logs under `tmp/`. Local regression tests belong in `tests/`. Keep credentials and real classes out of the evidence.

| Issue | Exercise | Pass condition |
| --- | --- | --- |
| [#79](https://github.com/LING-6150/whitescroll/issues/79) | Compare a closed two-branch circuit in Draw and a guided class. Swap ratings, vary the source, reorder and rename the branches, then make the ratings equal. | Both views show the two junctions, supply, return path and correct branch readings. Explanation starts with shared voltage and applies Ohm’s law. The quiz stays hidden until opened. Equal ratings yield equal current. |
| #79 playback | Open a series case, a switched circuit and an older saved class at 1440 px and 390 px. Pause, resume, select, export and reopen. | Visible labels remain associated with the same components. Older mark indices still resolve. |
| [#78](https://github.com/LING-6150/whitescroll/issues/78) | Ask both implicitly and by name about a selected branch. Change the ratings, add a third branch, omit a rating and switch pages. | Both generation and review receive only the current revealed facts. A wrong premise is corrected. Ambiguous peers and missing ratings elicit a specific question. The board stays unchanged. |
| [#65](https://github.com/LING-6150/whitescroll/issues/65) | Use New class with Beginner, Auto, SVG off and images off. Run the two reported problems and four unseen cases serially across languages, subjects and multi-output tasks. | The opening completes the requested work. Every subsequent page and quiz adds a distinct inference or application. Record each page’s purpose and actual count. |
| #65 recovery | Dispute only the goal, then dispute a unit or persist in the disagreement. Omit required data. Interrupt a later request and resume. | Only two new complete confirmations can resolve the isolated goal dispute. No unverified quantity is published. Completed pages survive interruption. Resume starts at the failed index. |
| [#48](https://github.com/LING-6150/whitescroll/issues/48) | Switch a branch or a shared lead. Reverse branch order, change readings and compare with a non-electrical network. Inspect Draw, class playback and reimport. | Only complete paths conduct. Each lamp state, arrow and current agrees with the path. Retain requested resistance labels even at zero current. A generic network acquires no electrical labels. |
| #48 coordinates and text | Move a secant endpoint, coincide the points, change the function and test a repeated word after wrapping. Verify a requested right-angle mark at the foot of a perpendicular. | Recompute slopes and anchors from the typed operands. Reject an unsupported tangent, a point off its curve or a span bound to the wrong occurrence. Inspect exported and reopened diagrams for visible marks. |

### Focused checks for #45 and #48 on 30 December

These synthetic examples reproduce prior failures. The results below come from separate fresh Chrome submissions on local working copies with the generated rules, DeepSeek Flash at high effort and GPT-6.2 Sol. Each retry starts a separate record. No recorded response serves as a live result.

| Manual check | Expected result | Observations |
| --- | --- | --- |
| In Chat request the median and then mean of five box counts, 21, 12, 5, 10 and 7 books. | Show both labeled results with the unit. | Sol previously requested a calculation tool and DeepSeek previously returned text outside the tool call. Both later called `statistics` and showed median 10 and mean 11 books. A DeepSeek rejection after independent readings disagreed remains a first-attempt failure. |
| Change the data to 8, 2, 8, 6 mm and ask for the mean first in Draw. | Preserve both observations of 8, show mean 6 mm and median 7 mm. | Both models showed the sorted sample and both values in order. The direct checks also cover a singleton and equal answers. |
| Chart 0 and 24 parts and request the percentage change. Then use 80 and 28. Finally ask only for the 37 and 74 bars. | A zero denominator makes the percentage undefined. The second case gives −65%. No calculation is requested in the last case. | DeepSeek originally rejected the chart labels. Both models later showed +24 with an undefined percentage, the negative change in the second case and just the chart in the third. |
| Plot counts 3 and 5 for different classes and explicitly place 名 on the vertical axis. | The classifier belongs on the axis. | Both initial Draw results put the unit by the numbers only. After distinguishing the two chart operations, both displayed a labeled vertical axis. Direct checks also verify SVG text and reject a conflicting measurement unit. |
| Underline 溪流 in 「《溪流》好看吗？」. Repeat with a word in ‘Don’t go.’ and mark two occurrences of “crane” with different meanings. | Preserve the complete inner text, terminal punctuation and apostrophe. Attach each label to the requested occurrence. | Both models preserved the punctuation. Sol labeled the bird and machine separately. DeepSeek did so on retry after a schema rejection. |
| Create a three-page Beginner class for the book counts with SVG only and illustrations off. | Page one gives both labeled results. Verify all pages are saved separately. | On the axis revision Sol saved two pages before the third-page review stopped. DeepSeek rejected the calculation fields on the first page, then saved all three pages on a separate submission. |

The Sol retry sent only the failed page request to the hosted model. It returned an answer on a fresh request. That API result did not save the page in the original class. A different DeepSeek run timed out while the harness waited for a toolbar title, before it submitted a lesson. The harness now checks the configured model and the actual outgoing provider and model headers.

After the worksheet instructions made all required fields explicit, both models returned the correct first-page example and answer key. Sol saved three of three pages. DeepSeek saved one of three. Its second-page explanation or quiz was rejected again after a revised draft. The UI did not distinguish a prose conflict from a missing calculation. A separate live request for that page returned an explanation of why an extreme observation can change the mean without changing the median. That retry did not complete the saved class. The two fresh Chat requests and two Draw requests also returned the expected labeled results, with no cache hits.

Keep both issues open. These are targeted development checks. The separate calculation release test needs the same 30 unseen problems in ordinary Chat and complete New class, with at least 20 correct in each and no incorrectly verified result. It is distinct from the paired visual assessment below.

### Lesson continuation and recovery on 30 December

The browser checks on local changes above `233c3ac0` used New class, Beginner, Auto, no SVG and no images. Each provider ran the cases in order on an isolated server. Separate batches overlapped. DeepSeek Flash (`deepseek-flash`) used high reasoning effort and an output cap of 8192. The other provider was Codex Plan (`gpt-6.2-sol`). These are development runs with generated rules. The source diff changed between batches. Short hashes in this section identify the local source diff.

The first series (`aa010546b9e6`) included the two [#65](https://github.com/LING-6150/whitescroll/issues/65) examples and four additional courses. A fraction counts saved pages in one browser class. A failed opening had no committed plan. Resume was attempted at most once after a later failure.

| Course | First DeepSeek series | First Sol series | Focused follow-up and teaching progression |
| --- | --- | --- | --- |
| Cart energy | 2/3 after Resume | 3/3 after Resume | DeepSeek saved 3/3 on its first attempt with `140f494db5`. It explained the square law at fixed mass and found 126 J, compared equal changes in speed and then varied the load. Sol also saved 3/3 without Resume on `6ee3d5d05806`. |
| Series voltage | 2/6 after Resume | 3/3 on first attempt | DeepSeek saved 3/3 on `140f494db5` without Resume. It drew the closed circuit with 2 A and drops of 8 V and 12 V, explained what changes when one resistance rises and applied the common current rule to position changes. |
| Sled motion | 1/3 after Resume | 3/3 on first attempt | DeepSeek saved 3/3 after Resume on `140f494db5`. The opening found 8.5 m/s and 22 m. Later pages considered zero acceleration and starting from rest. The first attempt at page two failed answer validation. |
| Metal density in Chinese | 3/3 after Resume, unsupported conclusion | Opening rejected | Both saved 3/3 on `140f494db5`. The opening compared 9 g/mL with reference values without naming a metal. Sol explored volume error and its effect on candidate materials. DeepSeek separated sample size and shape from density. |
| Molar mass | 1/3 after Resume | Opening rejected | Both saved 3/3 on `140f494db5`. The opening used mass per mole and found 0.15 mol. Sol changed the molar mass and then the sample. DeepSeek considered weighing errors and contamination. |
| Horizontal force in Chinese | 3/3 on first attempt | 3/3 on first attempt | Both calculated 20 N. Later pages distinguished the directions of force, acceleration and motion. |

The Sol cart lesson preserved both earlier pages when the third page failed goal review. Resume sent the same request and added a different inference. Both models asked for mass and speed on the incomplete cyclist problem and saved no answer. The focused tests also exercise isolated goal disagreement, persistent disagreement, changed units and unsupported evidence. Exact duplicate checks cover the heading, spoken narrative and quiz. Semantic review is still necessary.

Independent review caught two incorrect saved follow-ups in the first DeepSeek series. The density explanation assumed that absorbing water left the volume unchanged. The book-count explanation allowed an unchanged median after adding a new extreme to a fixed sample. In the next focused run (`01fb4ef0d0`) the density lesson stated its assumptions and the book-count median was corrected. The summary still left the direction of the mean ambiguous. Adding 10 to the original observations lowers the mean from 11 to 65/6.

On `a82eb1eae8` both providers completed the braking tram lesson in three pages on the first attempt. The motion controls requested only velocity or only displacement. Both providers gave 10 m/s for velocity. Sol gave 21 m for displacement. DeepSeek rejected the displacement draft during numeric validation. The error did not identify the offending field. A fresh diagnostic succeeded. On `b9717f7714` both providers supplied only the requested 21 m displacement and kept the givens in the narration. These were opening checks.

The same motion revision also completed the DeepSeek concentration lesson after a goal conflict on the last page. The browser retained the two saved pages and sent the identical request on Resume. The last quiz considered mixing solutions at the same concentration. On `b9717f7714`, both providers saved all three pages of the book-count lesson without Resume. The revised summaries fixed the number of boxes and all other counts when predicting the effect of increasing the largest count. The follow-ups asked about a new observation or moving books between boxes.

Independent review also found that the DeepSeek tram lesson on `a82eb1eae8` inferred constant velocity from other forces remaining unchanged. A new three-page run on `f6c3e51f48` correctly specified zero acceleration. Its final example still treated passive braking as a driving force after the vehicle stopped. The full Sol course was sound. On `bafbfb1131` both models received the same third-page request with the two prior pages' public context. DeepSeek kept the slowing motion in its valid range and stated what forces remained. Sol compared shorter braking intervals during forward travel. Both fresh page responses passed independent review. DeepSeek needed an internal clarification. This check did not replace a page in the earlier saved class or rerun the course from the beginning.

The local report covers 42 browser submissions across six batches, including retries as separate course runs when started from New class. It also includes six opening probes and two isolated continuation probes. A single run of the two original problems and four unseen problems on the reviewed revision remains outstanding for #65. Keep the first-run errors and the successful retries separate when sharing the results.

For a focused rerun use the ignored local scripts `tests.lesson_continuation_live` and `tests.lesson_continuation_report`. The local report at `tmp/closure/lesson-continuation/report.html` links to the original synthetic requests, page records, screenshots and saved states. Eight setup failures before the first series made no lesson request. The complete browser series and later focused passes used different revisions. They do not establish a clean run on the final revision or the separate matched calculation release thresholds for #45 and #48.

### Release evidence

For [#45](https://github.com/LING-6150/whitescroll/issues/45), freeze ten new cases for each of paths, coordinates and spans before evaluating. Randomize paired baseline and candidate runs on the same model and canvas. Score Draw and Chat independently, masking titles and explanatory cards. Keep failures, timeouts and degraded results in each denominator. Record whether the cause was extraction, computation, rendering or visibility.

The proposed thresholds are 27 of 30 in each entry point, 18 of 20 synchronized explanations and 18 of 20 selection responses. Report contradictory states, wrong values, reversed paths, leaked answers and unrecoverable failures separately. Time the first-use task with an unfamiliar participant. Public examples and development checks cannot establish those release thresholds.
