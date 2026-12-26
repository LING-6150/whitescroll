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
