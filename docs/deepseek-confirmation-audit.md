# DeepSeek review of drawing and calculation failures

This review covers [Draw Auto (#46)](https://github.com/LING-6150/whitescroll/issues/46) and [correctness (#48)](https://github.com/LING-6150/whitescroll/issues/48) on [published main at 56a5249](https://github.com/LING-6150/whitescroll/tree/56a52495cdb34b54b95444b68a7dada793e1ef3f). The isolated experiment used the same 170 application and resource files as the original run. That experiment changed no production code. The working tree follow-up below evaluates subsequent local changes. Both issues remain open.

## What failed in the browser

The largest difference was in finishing ordinary numerical classes. Both models answered the same three questions correctly in Chat. DeepSeek stopped on a later page in every class. All three Sol classes finished, although each repeated one calculation answer throughout its pages. These small samples help locate failures. They cannot establish a general success rate.

| First submissions or controls | DeepSeek Flash | GPT-6.2 Sol |
| --- | ---: | ---: |
| Draw, across 14 tasks | 13/14 | 14/14 |
| Paired diagram requests in Chat | 2/2 | 2/2 |
| Separate edit, cancellation, layout, photo and privacy checks | 6/7 | 7/7 |
| Numerical Chat answers | 3/3 | 3/3 |
| Complete ordinary numerical classes | 0/3 | 3/3 |

All submissions used fresh browser sessions and uncached requests. The initial DeepSeek browser run used native Lean and the Sol browser run used generated rules. Both models used native Lean in the separate API experiment below. Initial submissions remain in the denominator even when a later probe succeeds.

### 1. Check page structure before discarding a complete calculation

Two DeepSeek classes stopped on pages six and three. Both final responses contained a top-level `type` key alongside a calculation. One also included the normal prose fields. [Page validation](../src/lessons/calculation.py#L129) allows the prose fields to go through bounded field clarification. The unexpected key fails an earlier Lean selection check, so the model never gets that clarification request. Earlier pages had used the appropriate registered worksheet operations.

Test a narrow extension for a redundant discriminator. Require a complete typed calculation and an exact match between the declared kind and the existing payload category. Let the model confirm only the list of retained fields using [the existing format workflow](../src/engine/completeness.py#L97). Compare every retained value with the original, then rerun normal language, operand, tool and output verification. Reject unknown metadata, conflicting declarations, malformed responses and null replies. The original logs retained field names without the discriminator value. Eligibility of the two original failures is unknown.

### 2. Keep physical quantities and units attached to their outputs

The third class used the series circuit worksheet for five pages. On the last page DeepSeek switched to generic arithmetic. It correctly computed intermediate values, then presented the sum of the drops as a single answer with resistance, current and voltage units together. The independent units check correctly stopped publication.

Before rendering a multivalue calculation, require a one-to-one mapping from every requested quantity and object to a named result and unit. When the proposal lacks that mapping, obtain one fresh tool selection from the original request, without disclosing suggested answers. Validate its inputs, call the registered tool and check all outputs again. Preserve an explicit mismatch as a failure. Do not relabel or reuse the rejected result. The experiment used [the independent review planner](../src/lessons/calculation.py#L266) on new questions. It did not retry a rejected verdict.

### 3. Distinguish a shared contact from duplicate circuit devices

The failed Draw request put the same junction ID on two branches. [Circuit expansion](../src/subjects/circuits.py#L118) stops at the second declaration before [independent path review](../src/engine/intent_verification.py#L3442). Reusing an ID alone does not establish common ownership.

For a factored parallel circuit, consider only one identical junction at the same end of every branch. Prove that factoring it onto the common lead leaves each expanded route identical in order, device identities, labels, polarity, ratings and switch states. Require the normal circuit partition and loaded-branch rules. Ask the model only whether that point is a shared split or merge. A disagreement, ambiguous cut or changed path must block publication. Then independently read the requested circuit and verify the tool result. The original record identifies the two positions but lacks the complete rejected tree. It cannot establish all these preconditions.

### 4. Keep broken sketch commands out of the repair path

The separate private Chat sketch failed at command 30 before publication. The trace records its index and validation error. It does not identify the offending token. No leak was observed. [Sketch clarification](../src/engine/completeness.py#L157) already handles complete commands with rejected caption positions or missing references. A truncated command has no trustworthy set of writable fields. Prefer typed MCP arguments or constrained generation for that boundary. Preserve the [full-command parser](../src/drawing/drawing_commands.py#L142) and reject incomplete input.

## Controlled experiment

The isolated harness used fresh synthetic inputs, native Lean checks and real provider calls. It used the existing [guard catalog](../src/lean/Guards.lean), including selection, ordered equality and distinctness. It compared the complete circuit routes and protected page values before allowing publication. Python assembled the experimental candidates. A production change should first express the new eligibility and preservation conditions as Lean theorems and generate the portable implementations.

| Check | DeepSeek Flash | GPT-6.2 Sol |
| --- | ---: | ---: |
| Confirmed shared split or merge with identical expanded paths | 2/2 | 2/2 |
| Confirmed redundant page metadata and returned correct quantities | 2/2 | 1/2 |
| Selected a worksheet independently and returned all requested units | 2/2 | 2/2 |
| Repositioned the rejected coordinate of an otherwise complete sketch | 1/1 | 1/1 |
| Withheld invalid or contradictory candidates | 8/8 | 8/8 |

Across 15 checks per model, DeepSeek made 27 API calls and Sol made 21. Neither had a transport retry. Sol returned null on the page with both a redundant kind and blank prose fields. It also declined to clarify two semantically wrong candidates. DeepSeek confirmed the structure of those two candidates, then the independent input and path checks caught a reversed acceleration sign and an incorrect switch state. Keep that second check even when the format clarification succeeds.

Both models rejected six inputs before an API call. These covered changed labels, a duplicated switch, partial junction coverage, foreign page metadata, a conflicting discriminator and a truncated drawing command.

The first two rows test candidate repair paths. The third tests a fresh planning strategy. The sketch checks exercise existing behavior. A correct refusal counts only in the rejection controls. The model can still misunderstand the request even if all structural checks pass. These probes do not add any completed class or drawing to the earlier browser scores.

## What to verify before merging a fix

1. Start with the page discriminator and shared-contact checks. Log only the typed rejection category, affected field locations, whether the invariant held, and the clarification outcome. Preserve the initial result separately. Avoid recording private prompts and board contents.
2. Check unit and output coverage at tool selection. An arithmetic result with several incompatible unit kinds must not receive a calculated badge.
3. Compare fresh, complete classes and Draw submissions using both models and the same settings. Retain first attempts, additional calls, elapsed times and counterexamples. Require the [shared release criteria](https://github.com/LING-6150/whitescroll/issues/45) before closure.

The ignored local evidence index is `tmp/isolated75/confirmation-audit.md`. The [issue review](issue-audit.md) records the independent agent assessments and earlier acceptance studies.

## Working tree follow-up

Two fresh browser runs used the same questions, separate native Lean workers and both hosted models. The first included the new structural checks. The second added explicit instructions to keep the whole worksheet on later pages, distinguish JSON numbers from references, and omit unrelated metadata. It also clarified unspecified circuit ratings and refined the shared contact question. Each run began with empty response caches. Browser preflight retries took place before prompt submission.

| Targeted browser check | Flash, first build | Flash, second build | Sol, first build | Sol, second build |
| --- | ---: | ---: | ---: | ---: |
| Numerical answers in Chat | 3/3 | 3/3 | 3/3 | 3/3 |
| Numerical classes with all requested results on every page | 0/3 | 3/3 | 3/3 | 3/3 |
| API calls across these six submissions | 57 | 92 | 74 | 82 |
| Class time in seconds, by question | 23.7, 9.5, 11.4 | 24.3, 26.6, 28.2 | 68.2, 117.9, 99.6 | 98.5, 114.9, 98.0 |
| Circuits rendered in Draw | 3/3 | 3/3 | 3/3 | 3/3 |
| Switched circuit rendered in Chat | 0/1 | 1/1 | 1/1 | 1/1 |

The additional DeepSeek calls include the pages it previously failed to finish. The second run recorded four page corrections on DeepSeek and none on Sol. No transport retry occurred in the six numerical submissions per model. Every class on the second build had six pages. We checked the requested values, units and device associations in the browser records. Each class repeated the same working on every page. One English problem had Chinese page headings on DeepSeek. These are unresolved teaching-quality problems.

DeepSeek's first build stopped on extra metadata, an invalid reference to a quoted number and an operand absent from the original question. The second build did not emit the extra discriminator on these pages. Model variation and clearer instructions can both affect completion. The browser runs alone cannot attribute the difference to any one guard. Similarly, the second circuit Chat run corrected captions and did not exercise the null-rating repair.

Three additional DeepSeek questions exposed two more class failures. A draft used inconsistent unit scales that canceled in the numerical answer. No page was published and the browser reported an abort. A different class stopped on a disagreement about the given values on page two. The qualitative class completed without a calculator. All three additional Chat submissions finished.

### Controlled live checks

The second build used fresh source requests and synthetic typed drafts to exercise each path directly. Both providers completed ten valid cases and withheld eight invalid cases each. Each provider made 45 API calls with zero transport retries. The valid cases included a split and a merge, a missing optional rating, two page declarations, four fresh multi-output selections across lessons, Draw and Chat, and a single compound calculation. One earlier test looked for a Chat answer in a Draw result. We discarded that measurement and checked the text marks in a fresh live run.

Each provider blocked five malformed or conflicting structures before calling the API. It also rejected omission of a specified voltage. In two other cases the format review succeeded but independent verification caught a reversed sign or incorrect switch state. Keep those checks separate. A single scalar with no unit, or only one arithmetic step, still receives the ordinary statement review. The extra output mapping applies to hosted, multistep scalar proposals with units and no bound selection or measured study.

Native Lean, generated Python and offline Chrome agreed on 365 cases across the three new rules. The new rules prove structural properties. Deciding what the user meant and mapping the requested outputs to individual readings still depend on model evidence. The ignored records are under `tmp/confirmation/binding54production77A` and `tmp/confirmation/binding54production77B`. These targeted tests leave the broader release criteria for [#46](https://github.com/LING-6150/whitescroll/issues/46) and [#48](https://github.com/LING-6150/whitescroll/issues/48) open.

### Sketch placement and review

In a separate live DeepSeek Chat test, the first invalid command was a complete circle whose radius extended below the canvas. Another two circles and a caption in that draft also crossed the boundary. This provides evidence for a geometry correction. The cause of the older command 30 failure remains unknown.

The third local build added [an interval proof](../src/lean/Geometry.lean) and reused the [strict command parser](../src/drawing/drawing_commands.py) and [bounded clarification](../src/engine/completeness.py). A caption has a point anchor, a circle needs clearance on both sides of the centre, and a box extends from its top left corner. Each candidate preserves all valid coordinates, sizes, colors and literal text. The model may supply only rejected coordinates in their allowed intervals. Parsing and independent spatial review still apply. A caption anchor inside the board does not prove that every glyph fits.

Both providers confirmed all three feasible position repairs, including a mixed drawing with internal spaces in a note. Both withheld all five negative controls. Four cases per model were malformed, impossible to fit or outside the supported primitives and made no clarification call. The fifth conflicted with the requested placement. Both models left it unpublished. Direct invalid calls were rejected.

The private browser sketch failed twice on DeepSeek before this change. One reading reported unclear labels. The other failed the endpoint check. Sol completed both. On the third build both providers drew the sketch and exported a file without the private content. Each used four calls, with no transport retries. The first DeepSeek browser startup check found no listener before submission. It ran after the isolated server was ready. The earlier failures remain part of the record.

In a separate positioning task both models placed four objects correctly in Draw. DeepSeek rendered labeled rectangles in 6.6 seconds. Sol drew the individual objects in 42.5 seconds. Both used four calls. Correct positions alone cannot establish recognizable shapes. The masked screenshots are in the local evidence directory under `draw-afterstartup/deepseek-flash` and `draw-main/gpt-6.2-sol`.

#### Remaining review problem

In a fresh DeepSeek reading, the reviewer represented three physical subjects as twenty separate stroke records. It used connector IDs as both arrow sources and connectors. In a Chinese sketch it attached one caption to several strokes. Both readings correctly failed validation. A separate prospective trial asked the model to identify one representative mark per physical subject and to distinguish caption pointers from arrows between objects. All drafts and readings came from new requests.

| Separate four-question Chat trials | DeepSeek Flash | GPT-6.2 Sol |
| --- | ---: | ---: |
| Completed with the current reviewer | 1/4 | 4/4 |
| Completed with the experimental reviewer | 3/4 | 3/4 |

Each provider and each instruction set passed four additional controls. They withheld the reversed arrow, absent arrow and swapped captions and accepted the valid arrow. The live trials used different generated drawings, so they do not isolate the wording as the cause. The earlier second-build DeepSeek probe also encountered an invalid provider stream once. That failure remains in the earlier record.

Keep the alternate reviewer instructions experimental. The next test should ask for explicit groups of stroke IDs for each subject. Check that a group contains only declared geometry, that its caption is unique and that a connector links separate groups. Compare the groups against the source and the rendered drawing, and test duplicated subjects and misplaced captions. Never accept a disagreement by discarding strokes or connections.

### Verification record

The third build is recorded under `tmp/confirmation/binding54production77C`. Each build has its own `freeze.json` and `summary77.json`. The last snapshot matched all 170 application and resource files after testing. The final suite ran 840 tests with 837 passes and three environment skips. The two native Lean checks and the HTTP relationship check passed separately. Lean regeneration, the dependency pin check and the MCP suites passed. The sketch experiments used the live APIs and no cached responses. Only the ordinary reviewer is in the application.

## Follow-up on the sketch regression and unit errors

### Paired sketch review

The earlier [review experiment](#remaining-review-problem) regenerated drawings as well as readings. In the withheld Sol run, the three object IDs, their three caption IDs and the separate note were all present. The independent reviewer marked labels unclear. That supplies no evidence of a lost label in the renderer.

To isolate the reviewer, we authored eight new fixed command lists before testing. Both instruction sets received the same commands for each question. Each reading came from a fresh API call, with the order of the two instructions reversed across successive pairs and across models. The test used the production parser, native Lean, the spatial reviewer and the normal icon checks. Each provider made ten API calls per instruction set.

| Matched drawings | DeepSeek current | DeepSeek experimental | Sol current | Sol experimental |
| --- | ---: | ---: | ---: | ---: |
| Accepted valid drawings | 4/5 | 5/5 | 5/5 | 5/5 |
| Withheld missing note, swapped labels and reversed arrow | 3/3 | 3/3 | 3/3 | 3/3 |

The earlier Sol failure did not recur on these matched inputs. DeepSeek's current reviewer listed six objects for two subjects made of several strokes. It treated two connector IDs as arrow sources and as the arrows themselves. The experimental instructions separated the two subjects and treated caption pointers as label cues. The latter reading recorded no directed relations for the pointers, which means a successful review alone cannot prove pointer direction.

A follow-up required an arrow from each caption to its own shape. The current reviewer withheld the correct drawing on both models. The experimental reviewer accepted it on Sol and withheld it on DeepSeek. Both reviewers on both providers withheld all three negative controls covering omitted, crossed and reversed pointers. Retain the current checks. A future extension should represent a caption-to-shape pointer explicitly, with separate caption, shape and connector identifiers and a verified direction. Keep object-to-object arrows distinct. The experimental wording remains outside the application.

### What DeepSeek returned in ordinary classes

The baseline used [d980da9](https://github.com/LING-6150/whitescroll/tree/d980da9). Its 170 application and resource files matched the previous final snapshot. The new test recorded each proposal and independent reading separately. It inspected both the application error and the visible browser state.

* In the heat class DeepSeek converted the mass to grams and left specific heat in joules per kilogram per kelvin. Its first tool result was 1,000 times too large. The reader normalized both inputs correctly. The app withheld publication and displayed the input disagreement in the class dialog. The browser harness also saw an abort as the stream closed. The abort was a symptom of the rejection.
* The two-share probability class completed six pages. All six calls identified the requested uppercase alternative correctly. The earlier case error did not recur. In this run Sol's Chat response instead stopped on an unsupported presentation.
* In the voltage and power class, DeepSeek switched operations on the third page, omitted the supplied resistance and passed null for the voltage the user wanted to find. No scale conversion could establish that missing value. The application stopped the class.

In these three baseline questions DeepSeek completed all three Chat submissions and one class. Sol completed two Chat submissions and all three classes. These are first submissions on a small diagnostic sample.

### Unit selection experiment

The calculation menu listed argument names without their units. The independent reader received detailed units after selection. A prospective paired test added input units from the worksheet registry at selection time. The two configurations used fresh first-page requests, with expected calls recorded in advance.

| Provider | Original menu | Unit-annotated menu |
| --- | ---: | ---: |
| DeepSeek Flash | 6/8 | 7/8 |
| GPT-6.2 Sol, four paired controls | 4/4 | 4/4 |

Both DeepSeek denominator conversions improved. One other proposal selected a different operation and received an unclear independent reading. This tradeoff motivates keeping the reader and the checks after tool selection.


### What the unit check can establish

The selection menu now gives the registered unit of every dimensional worksheet input. For an eligible disagreement between the generated values and a separate reading, Lean checks for an exact change of scale before the application asks the model for evidence. The clarification requests an original quote and its unit. It cannot supply a replacement number. The application verifies the signed amount, unit family and scale, runs the registered tool again with the independently normalized inputs and requires a fresh statement check. This also catches cases where two incorrect scales happen to cancel in the answer.

For arithmetic steps, the model identifies the original quantity and the target unit. A factor must have the right direction for that quantity. A literal converted before the arithmetic needs a unique candidate among the original numbers. Recovering an omitted result label triggers verification against that label. A presentation-only change preserves the verified conversions. The [runtime audit](lean-runtime.md#guard-audit) describes the scope of these checks.

### Evidence across successive builds

Each build used fresh API responses. The first DeepSeek heat class stopped when a conversion factor was absent from the original text. A later attempt divided kilograms by 1,000 to obtain grams and was rejected. A third used two values already converted before the first step, which initially lacked a way to establish their source. The next build accepted both converted operands in a controlled trial. Its browser class still stopped on page three when it gave only the converted mass. The reviewer agreed on units and rejected the goal.

On that fourth build, each model received 11 valid and 11 invalid proposals. Sol matched all expected arguments. DeepSeek matched nine of the valid cases exactly and displayed the right value in a tenth after a separately confirmed format change. It withheld the eleventh when the clarification quoted the multiplier in place of the mass. Both withheld all invalid cases. In two additional new controls per model, both produced the requested current and heat. In Chrome, Sol withheld a momentum answer on conditions after correctly converting the speed.

The final change identified the original operand in each request for evidence about a scale factor. It also closed a gap in the omitted-unit path where a review could reuse the absence of a conversion check after adding the unit.

### Final unit checks

The controlled tests started with typed proposals and used the production MCP handlers and uncached model APIs. They measure the review path separately from the browser's initial choice of operation. Each model received the same 22 proposals and eight additional controls for missing labels and dimensionless arithmetic.

| First submissions | DeepSeek Flash | GPT-6.2 Sol |
| --- | ---: | ---: |
| Valid proposals matching the expected tool arguments exactly | 10/11 | 11/11 |
| Correct displayed answers including a confirmed format change | 11/11 | 11/11 |
| Invalid proposals withheld | 11/11 | 11/11 |
| Missing labels recovered and checked in Chat, Draw and lessons | 3/3 | 3/3 |
| Wrong conversion directions withheld after omitting the label | 3/3 | 3/3 |
| Dimensionless product accepted and invented factor withheld | 2/2 | 2/2 |

The strict comparison flagged one DeepSeek command because a presentation check requested the quantity format. The original steps, unit and correct displayed answer were preserved. This is the same submission in the first two rows. Both models correctly identified the source of the multiplier in the multistep conversion. For the specific heat denominator error, both reran the tool, replacing an initial 1,530,000 J with 1,530 J. Both also corrected two inconsistent input scales when the errors canceled and left the answer unchanged.

In the missing-label controls both providers executed each valid tool twice and returned a fresh verdict on the completed arguments. The three invalid directions failed the initial statement review. The DeepSeek Draw request had one transport retry. The count above reflects first submissions.

### Browser results and open questions

| Fresh Chrome submission | DeepSeek Flash | GPT-6.2 Sol |
| --- | --- | --- |
| Heat in Chat | Correct | Correct |
| Heat in an ordinary class | Stopped on page 2 of 4 | Correct result on all 6 pages |
| Voltage and power in Chat and class | Correct in Chat and on all 6 pages | Outside this final sample |
| Draw momentum after a speed conversion | Correct | Withheld on conditions |
| Draw voltage and power with scaled inputs | Correct | Correct |

DeepSeek's second heat page multiplied mass by specific heat and supplied heat capacity in J/K. It omitted the temperature rise and the requested energy. The statement reviewer rejected the goal, conditions and units. An intermediate result may be appropriate for teaching. The next change should explicitly link each intermediate calculation to the complete verified derivation and require the requested answer at the end of that sequence.

Sol selected momentum, converted 18 km/h to 5 m/s and obtained 15 kg·m/s. After one unclear reading, the independent reader agreed on both normalized inputs. The final review accepted the units but rejected conditions. The task specified travel direction. The trace does not identify which condition caused the disagreement. Test matched requests with and without a direction before changing the reviewer.

These targeted checks leave [#46](https://github.com/LING-6150/whitescroll/issues/46) and [#48](https://github.com/LING-6150/whitescroll/issues/48) open. They do not cover the full independent acceptance sample.

### Run record

Local records are under `tmp/confirmation/binding54audit78` and `binding54units78A` through `binding54units78E`. Each run has a separate manifest. The final snapshot matched all 171 application and resource files. The controlled cases used native Lean. Chrome used native Lean for DeepSeek and generated guards for Sol. A browser preflight reached the DeepSeek service before it was ready. The recorded trials started after startup with fresh requests.

Lean regeneration and dependency verification passed. The browser Python suite ran 847 tests with 844 passes and three environment skips. The standard interpreter lacked Playwright for full discovery and passed the separate 24 MCP and unit checks. After a sandboxed worker returned unreadable output, the native toolchain run passed all 29 checks including both skipped Lean tests. The isolated HTTP test also passed.

## Object recognition and incomplete calculations

### Why DeepSeek stopped

In the earlier [#48](https://github.com/LING-6150/whitescroll/issues/48) class, DeepSeek calculated heat capacity and stopped before applying the temperature change. The independent statement reader explicitly rejected the goal, conditions and units. The application requested another reading for uncertainty, but treated an explicit disagreement as final. The API never received a request to complete that derivation.

The [incomplete calculation rule](lean-runtime.md#guard-audit) now permits one request for additional steps when the goal disagrees and the other verdicts are determinate. If the givens also disagree, the original calculation must have used a strict subset of the supplied magnitudes. The API quotes the intended goal, appends the missing work and supplies the final unit. The calculator runs again. Lean checks preservation of the original steps, use of their results and coverage of disputed inputs. A fresh review must agree on all four fields before publication. A disagreement on givens alone does not establish an unfinished goal. That distinction explains a separate DeepSeek stop on the fourth page of run E.

### Coverage of board objects

The same Lean vocabulary governs all 21 selectable object kinds, 20 saved kinds and seven nested kinds. The sketch reader can associate multiple drawn parts with one subject. Lean checks each shape, caption, note and connector ID exactly once. A connector that names itself as a caption endpoint can trigger a separate API reading of the caption IDs. The labels must agree and the resulting pointers must pass the geometry checks.

In run D, each provider accepted six valid sets of drawing commands and withheld six invalid ones. Both grouped a six-part drawing into two subjects. DeepSeek needed independent caption checks on two submissions. The readers disagreed on the grouping of some parts in another drawing even though both readings covered every mark. This is a limit of structural validation. End-to-end tests also recorded an invalid DeepSeek drawing command and a circuit follow-up that failed to establish the wiring. [#46](https://github.com/LING-6150/whitescroll/issues/46) remains open.

### Unit errors and final checks

In run D, DeepSeek converted mass to grams and then applied a coefficient per kilogram. The reviewer accepted an answer 1,000 times too large. **This was an incorrect delivery** even though the test harness flagged it. Subsequent runs check the combined dimensions and exact scale of multistep arithmetic with a verified conversion. A fresh reader supplies source evidence for the remaining literals. The arithmetic rules check the result independently of the numerical answer.

| Run F, first submissions | DeepSeek Flash | GPT-6.2 Sol |
| --- | --- | --- |
| Valid compound unit calculations | 4 of 4 correct | 4 of 4 correct |
| Incompatible unit calculations | 3 of 3 withheld | 3 of 3 withheld |
| Controlled unfinished calculations | 2 of 4 completed correctly | 4 of 4 completed correctly |
| Live Chat and ordinary class | Correct in Chat and on all 7 pages | Correct in Chat and on all 4 pages |

All eight unfinished calculations triggered a clarification request. In the two remaining DeepSeek failures, one reply retained inconsistent mass scales and one divided by mass instead of multiplying. Both failed before display. These are unanswered valid requests. The live class tests confirm the displayed result and do not establish that a clarification was needed on every page. Keep #48 open.

### Reproduction record

Local manifests and first attempts are in `tmp/confirmation/binding54review79A` through `binding54review79F`. The controlled proposals used fresh provider requests and native Lean. Chrome used native Lean for DeepSeek and generated guards for Sol. Run F matched its application manifest and recorded no transport retries. An earlier Sol supplemental run stopped at the manifest check during a code change and is excluded.

The full browser Python suite ran 855 tests with three environment skips. The skipped checks passed separately with native Lean and an isolated HTTP service. The native suite passed 56 tests. The standard interpreter passed 24 MCP and unit tests. Chrome passed 4,747 guard comparisons and 46 import checks. These targeted trials do not replace the independent acceptance sample.

## Follow-up on DeepSeek recovery

### Why some replies stopped

A complete JSON object can still contain invalid fields. In one fresh class DeepSeek returned all three arithmetic operands as strings. Only backward references are legal strings in the calculator. Another class stopped on its last page when the model omitted the teaching language. Both failures happened before the statement reviewer could consider the calculation.

Hosted Chat, Draw and ordinary lesson calculations can now request just the rejected numeric fields. The proposed decimals must occur in the source and their magnitudes must be available. The API must return JSON numbers with the exact same signed values. The application calls the registered calculator and independently reviews the result. Forward references, expressions, unsupported numbers, explicit MCP calls and selection-bound calculations retain the strict boundary. A complete lesson operation missing its language can use the source-only language reader. No language is assumed.

When a continuation uses a previously converted operand, the verifier rechecks its original evidence against the combined steps. Asking for the same evidence twice had changed seconds into an unrelated unit. For a registered coefficient per original unit the model can select an inverse conversion and use both earlier references. The tool still computes the numbers. A quote missing the unit can request just the complete source excerpt. A null reply, unverified conversion or disagreement still blocks publication.

The circuit planner now permits identical shared junctions at both branch ends. Each move preserves every ordered, fully expanded path. The complete partition must be valid before the API confirms which ends are shared. The independent circuit review still checks devices, states and order.

### Sketch review

The private sketch trials exposed three separate failures. A generated explanation exceeded the caption limit. Some captions included quotation marks absent from the requested wording. The independent reader could not see the short explanation in the displayed title. The reviewer now receives the displayed title separately from the numbered drawing marks. The title can supply prose. It cannot stand in for a required label or shape. The model may shorten an overlong generated caption or verify a pair of extra quotation marks. The drawing must pass the ordinary checks again. Explicitly supplied punctuation and inner spacing remain protected.

### Results

These are fresh first submissions. Controlled tests supplied a typed proposal to the production handler. They exercised live reviewers and tools. The browser tests also exercised the initial choice of operation.

| Calculation and circuit checks in run E | DeepSeek Flash | GPT-6.2 Sol |
| --- | --- | --- |
| Unfinished calculations | 7 of 7 correct | 4 of 7 correct |
| Invalid or incomplete continuations | 4 of 4 withheld | 4 of 4 withheld |
| Decimal strings in Chat, Draw and class | 3 of 3 correct | 2 of 3 correct |
| Invented values, expressions and forward references | 3 of 3 withheld | 3 of 3 withheld |
| Shared junctions | 3 of 3 correct | 3 of 3 correct |
| Conflicting junctions | 3 of 3 withheld | 3 of 3 withheld |
| Live heat calculation | Correct in Chat and on all 3 pages | Correct in Chat and on all 6 pages |

The seven valid calculations included both mass conversion directions and time and speed in different units. All seven DeepSeek continuations requested more steps through the API. Two Sol continuations failed to parse and one Draw presentation was unavailable. A separate Sol Draw check disagreed on presentation after the numeric type correction. DeepSeek returned null in one isolated bare-number quote test. Missing evidence still stops delivery.

The earlier class runs also recorded an unrequested neutral operation and an unverified conversion. A later correct result does not change a failed first submission. The follow-up on the same build used new API requests and recorded another failure from quoted numbers. That observation led to the numeric type check above.

In run F both models accepted the compatible compound calculation. Sol rejected all three incompatible cases on the first submission. DeepSeek rejected two and timed out waiting for response headers on the third. A separate uncached request rejected that case on the dimension and scale check. The timeout is a blocked first attempt.

In run F both providers accepted all three valid sketch controls and withheld all three invalid ones. Each accepted four of five valid caption cases and rejected both invalid cases. DeepSeek returned null when asked to confirm exact text surrounded by extra quotes. Sol disputed placement on another note. The other quotation and punctuation controls passed.

Both providers passed the live position drawing and all 15 circuit checks, including movement, undo, redo, a private follow-up and export. Sol completed the private sketch. DeepSeek's reviewer claimed complete coverage but assigned neither of two text marks to a subject or a note. Lean rejected the incomplete inventory before publication. The next targeted test should ask a blind reader to account for the remaining IDs while preserving every existing assignment. An ambiguous or contradictory owner should still stop the drawing.

### Verification record

Local records are in `tmp/confirmation/binding54review80A` through `binding54review80F`. The extra diagnostic directory `binding54review80Replay` contains fresh uncached requests. The controlled trials used native Lean. Chrome used native Lean with DeepSeek and generated guards with Sol. The final sketch build matched its manifest of 171 application and resource files. The initial Sol control runner in A lacked a native worker and a DeepSeek browser preflight in B ran before startup. Neither submitted a task. Separate attempts retained the results after startup.

Lean regeneration and the pinned dependency check passed. The full suite ran 860 tests, with 857 passes and three environment skips. All three passed under native Lean or isolated HTTP. The native suite passed 66 tests, the standard interpreter passed 29, and Chrome passed 4,801 guard comparisons and 46 class import checks. These samples leave [#46](https://github.com/LING-6150/whitescroll/issues/46) and [#48](https://github.com/LING-6150/whitescroll/issues/48) open.

## Private sketches and calculation diagrams

The first failed private sketch stopped before export. The reviewer claimed coverage while omitting two text IDs. The current rule authorizes a clarification only for a complete shape and connector inventory with exactly the reported text gaps. Two independent readings must agree on the missing assignments. A separate request checks whether the instruction actually calls for an additional note. Generated titles and label syntax receive bounded format checks before review.

The text reviewer sees the displayed title and text marks. When it reports no explanation was requested, a second reader checks the request in isolation. An earlier build let one generic heading pass and treated a prohibition as evidence for a new note. The final paired controls rejected both, accepted the explanation and recovered the omitted caption and independent note. Both models withheld a drawing missing the requested note.

On the final build both DeepSeek Flash and GPT-6.2 Sol drew the private sketch and excluded it from export in Chrome. DeepSeek shortened its generated title through an API call. Each session submitted one uncached request with no transport retries. In a separate valid test DeepSeek repaired the title and two label commands but its reviewer invented an additional text ID for the title. The inventory check blocked publication. A separate submission passed. Sol passed on its first submission.

The calculator now offers a diagram of the exact steps. In the paired controlled runs both models delivered the four previously disputed calculation results across Draw, Chat and a lesson. The illustrated Draw result included each operand and a labeled result for each step. In an earlier live run Sol supplied surplus closing punctuation in a conversion record. A fresh request produced valid evidence and the calculation finished. Truncations, duplicate keys and conflicting reviews still fail. These checks cover selected paths and leave the broader acceptance issues open.

The local evidence is under `tmp/confirmation/binding54review82B` through `binding54review82D`. The last directory contains the final 171-file manifest, native controlled checks and the private browser runs. Chrome passed 4,821 generated rule comparisons and 46 class import checks.
