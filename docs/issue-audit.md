# Whitescroll issue review, 27 December 2026

## Straight-line graphs

Six earlier Chat questions required a graph together with its equation and crossings. The previous builds withheld all six on both models. The initial calls often contained only a scalar calculation, a series of computed samples or derived intercept coefficients. Those representations lost either the original givens or the requested working.

The [straight-line tool](mcp.md#straight-line-graphs) accepts two original points or the value at zero and a signed rate. A separate source reading confirms the axis roles, interval, labels and queries. The equation and marked points share one exact calculation. The [level check](lean-runtime.md#guard-audit) includes the start and end of a closed interval. An independent reader can move an unnamed axis construction to a worked graph only when the equation is unchanged and a further reading agrees. Explicit MCP calls retain their supplied operation.

On CB, independent reviewers accepted five of the six earlier questions for Flash and six for Sol. A title edit blocked the remaining Flash submission. A separate reviewer locked six further bilingual questions before the build. On first exposure Flash delivered two complete answers and two partial answers and withheld two. Sol delivered four complete and two partial. The ten delivered graphs had correct math and geometry. The partial answers lacked the derivation from initial value and rate. Reviewers used the independent keys and the actual board. The provider names were visible.

On CC both providers delivered all six earlier questions. Among the newer questions each withheld one graph when independent readings quoted different grammatical forms of a time unit. The next build accepted that graph. Flash withheld another when the draft marked both axes but the independent reader requested only one. The revised verifier checks equivalence of source unit spellings in both directions when no registered scale comparison is available. It separates unnamed axis markers from the fixed line equation. The live controls also tested wrong signs, changed scale, protected names and a missing level. The first CC control run reused a test output name, so its heading result is excluded.

### Independent regression on CE

Each model received twelve Chat requests and four Draw requests on a frozen local build. This set reused the earlier prompts. Independent agents checked the displayed work, geometry and marker positions. All 32 boards contained the required mathematics, steps and plots. Some rate labels used a plural denominator, including “°C/minutes”. Reviewers also noted sparse ticks, hollow endpoint markers and small repeated equations.

| Provider and verification backend | Chat delivered | Draw delivered | Submissions with internal corrections | API calls | Transport retries |
| --- | ---: | ---: | ---: | ---: | ---: |
| DeepSeek Flash (`deepseek-flash`), native Lean | 12/12 | 4/4 | 14/16 | 70 | 0 |
| GPT-6.2 Sol (`gpt-6.2-sol`), generated rules | 12/12 | 4/4 | 2/16 | 52 | 0 |

Each board came from the first submitted request on CE with the response cache bypassed. Several browser sessions restarted before submission. An internal correction may affect just the heading or a unit label. Nine separate controlled drafts per provider verified worked graphs, omitted or extra markers, protected names, conflicting coefficients, unit labels, the threshold and translation. A different registered scale failed the deterministic comparison. The model also rejected a proposed equivalence between different time scales written as words.

This local result covers the line graph questions. [Draw Auto (#46)](https://github.com/LING-6150/whitescroll/issues/46) and [Relationship correctness (#48)](https://github.com/LING-6150/whitescroll/issues/48) remain open pending broader acceptance. See the later [classroom checks](#classroom-checks) for the probability and measurement questions.

## Probability checks

An independent reviewer locked six additional questions before BY. Both providers withheld all six first submissions. The set contained two linear threshold plots, two lines defined by points and two finite sampling problems. Both providers' arithmetic calls gave the correct probabilities internally, yet neither published a probability answer. A precomputed count can be numerically correct while concealing the role of a group or the order of the draws.

The [sampling verifier](lean-runtime.md#guard-audit) now binds each event to the source groups and the replacement rule. It checks the displayed factors and the values in request order. On BZ each model completed all three probability questions in Chat and one in Draw, including the original question withheld by Flash on BX. The two additional questions were regression checks after BY. The four linear plotting problems remain outside these passing results.

The four graph requests were withheld on both providers. Flash selected a series with a horizontal threshold and the independent reader returned no usable data. Sol chose a scalar equation for one threshold and an unsupported guides field for the other. For a line specified by two points, the proposed intercepts call included derived coefficients but left out the source points. Other proposals could show a segment without establishing the requested equation. The [straight-line checks](#straight-line-graphs) above address these failures in later builds.

The same reviewer then locked six further probability questions before the BZ run. Flash completed 3/6 and Sol completed 6/6 on first exposure. Two problems exposed an ambiguity between the population size and a scale factor. Another asked for the complement of drawing only from one group. In CA the model can establish a unitless sampling experiment before any unit conversion is proposed. The verified calculation can also subtract the probability of an excluded event from one.

Both providers passed 6/6 Chat and 2/2 Draw on the CA regression. The reviewer checked all 32 displayed probabilities, event labels and calculations. The extra sampling check is conditional on missing integer provenance, so six Sol submissions used ordinary arithmetic with no extra event reading. CA also passed the three earlier probability Chat questions on each provider. Together this gives 9/9 Chat and 2/2 Draw per provider, all repeat tests. One question had equal numerical factors for different events. Other requests with unequal group sizes checked that distinction. A separate controlled lesson check used fresh provider calls with a fixed draft. Both models confirmed the correct population total and rejected the altered denominator.

**Class generation.** The BZ Flash class stopped on its first model request on two attempts with the default 8,192-token provider limit. There was no completed tool call to clarify. The browser capture reported an abort. The service recorded a nonstandard finish reason without its exact value. Sol completed five pages with 20 correct cards. The headings on two pages described broader events than the corresponding probabilities. The worked example on the review page displayed answers while the cards were still closed.

The same build completed the six-page Flash class in a separately frozen profile at a 16,384-token limit. This was a separate experiment after the two failed attempts. It made 58 model calls and took 359 seconds. The larger allowance may help with early stops. The comparison does not establish why the provider stopped. The development and production defaults remain unchanged. The 24 Flash cards matched the calculations and quiz keys. Three headings described a same-color event even though the calculation covered just one color. The final worked example again revealed the answers before the cards were opened.

### Classroom checks

A later standard-limit run on CF recorded the provider finish reason. DeepSeek Flash reached the output limit on the first call, before it produced a complete response. A separate 16,384-token run on CFH completed one slide and timed out during the next. Neither run counts as a completed class. The default remained 8,192.

The [uniform draw tool](mcp.md#uniform-draws) lets a model describe populations and events directly. The calculator derives the conditional fractions and the number of distinct orders. Two source readings bind event identity, replacement, order and complement to the actual call. A valid record in the wrong container can trigger a fresh API reading, with Lean comparing the facts before use. A truncated response cannot use that path.

On CG, Flash paused on slide five after a reader returned a record instead of a list. On CH both providers delivered six pages. On CI both repeated that result, including all 12 quiz keys. Flash took 89.5 seconds and Sol took 272.0 seconds, with 36 API requests each and no transport retries. The reviewer confirmed both sets of four final review cards had concealed answers and the sidebar had no worked example. This checks the saved views before reveal. The class still makes several calls per slide.

On CH a separate reviewer passed 16/18 Flash and 18/18 Sol Chat and Draw probability and percentage submissions. Flash used Chinese for two labels in an English question and withheld another problem after disputing the conditions. On CI both models passed those two questions, including the complement in both Chat and Draw. The reviewer passed all 16 submissions in that targeted repeat, 13 Flash and three Sol. One Flash answer changed its captions internally even though the browser recorded zero corrections. The provider trace and the browser counter measure different events.

The filter exercise exposed a separate scale problem. On CH Flash completed the class and Sol stopped after four pages with invalid JSON. On CI Flash paused after two correct pages. Both readers quoted the same percentage, but one also gave its decimal equivalent in a field that required the original number. Sol completed six pages, with the last result partly obscured on the opening board. CJ removes the redundant numeric field. Lean checks the value parsed from the exact selected quote and the calculator verifies each requested evaluation.

### Directed connections and language

On CH, Flash withheld one of eight Draw submissions after a language review tried to change a Chinese diagram to English. On CI the dye routes passed, while the ventilation diagram stopped because separate strokes shared a junction. The single-stroke verifier expected each segment to run between the named boxes. Sol passed all eight Draw requests on both builds. No rejected diagram was counted as delivered.

The [directed chain check](lean-runtime.md#guard-audit) keeps the original strokes and checks the exact joins, endpoint ownership, direction and complete path coverage. Two fresh source readings must agree on every adjacent pair. In a separate controlled English draft the phrase “both directions” led one Flash reader to add reverse links. The conflicting reading was rejected. Sol accepted the two outward connections. The later one-way controls used separate requests.

The CJ regression covered the two original Draw prompts, six directed and spatial prompts in Draw and one of those six in ordinary Chat. Each model completed all nine. The independent reviewer confirmed seven correct links on all four airflow boards, including the two distinct incoming arrows at the mixing box and one downstream meter. Flash made 35 calls in 84 seconds across those submissions. Sol made 34 calls in 210.6 seconds. Each provider then passed both controlled one-way descriptions, including a mirrored Chinese layout. The live boards used the flow tool. The controlled drafts exercised the new segmented sketch path.

### Class viewport and evidence

CJ also completed the filter question in Chat, Draw and New Class on both models. The reviewer confirmed all nine page keys and all twelve hidden review cards. On the six-page Flash class the opening board clipped the last result line. Sol used three pages and changed the working method between teaching and review. Even when the named answers agree, students may see different intermediate step numbers. The Flash class needed 84 API calls over 194.9 seconds, and Sol used 34 over 222.6 seconds.

The desktop board now uses the visible height between the header and composer while the notes scroll. The CK Flash probability class completed six pages. Its last opening card stayed about 72 pixels above the bottom edge at 1440 × 900, including after scrolling the notes and restoring the window. At 390 × 844 the cards fit but board text was small. On the CK Flash filter class the previously clipped result was readable. The third page was withheld because an independent reading dropped a character from a required source quotation. A later check permits replacement of that evidence alone when two fresh, independent readings return the same unique excerpt and count. Ordered targets, quantities, signs and unit symbols stay protected.

On CK both providers completed all six pages of the probability class. The opening cards for both models had about 72 pixels of bottom clearance on desktop, 54 in a short window and 12 inside the mobile board. The later Sol filter class completed six pages. The same review found a second evidence problem on CL. The target reading passed on Flash but the presentation reading dropped a character, so the third page was withheld. A separate Flash Draw submission labeled two outputs with step references one position too early. Sol stopped on invalid JSON on its second class page. None of these incomplete or withheld responses count as passes.

CM applies the source quotation check to both target and presentation readings. It keeps the requested presentation unchanged. A worksheet with unclaimed terminal steps can also ask twice which steps produce its named quantities. Every original step must contribute to a confirmed result. A valid, fully covered worksheet is outside this correction. On each model, controlled requests in both languages restored a missing word, while an altered numerical condition remained rejected. Two further readings restored a missing character in presentation evidence. Both models mapped two misplaced result references to the correct steps on a separate problem, with no change to the three original calculations, labels or units.

The revised CM filter task passed five of six first attempts. Both providers completed Chat and Draw and kept the two requested filter counts in order. Sol completed all six class pages on the first attempt in 527.8 seconds and 84 calls. The reviewer verified all six keys, the order and units of both results, and concealment of the answers on the final screen. The opening cards fit the five measured views, though the equations were very small on mobile.

On Flash, the first class stopped after four verified pages when the fifth response ended mid-JSON. That attempt used 57 calls and 125.2 seconds. No earlier response was reused. A separately recorded fresh attempt on the same product completed six pages in 142.3 seconds and 60 calls. The reviewer found six correct keys, all six final answers concealed, and full opening-card visibility at all tested sizes. This remains a retry success. An incomplete response cannot be promoted to a valid slide by the evidence clarifier.

### Tool calls for guided pages

Once a class length is assigned, an ordinary hosted lesson without an illustration or preceding diagram can select the calculator directly. A separate source reading establishes whether a calculation is required, which language to use and whether any inputs are missing. Lean checks eligibility for the shorter request. Each page still runs its own tool and statement checks. The original Auto opening still asks for the class length.

| Frozen build | Task | DeepSeek Flash | GPT-6.2 Sol |
| --- | --- | --- | --- |
| CN | Two draws without replacement | 6/6 pages, 34 calls, 71.8 s | 6/6 pages, 33 calls, 287.3 s |
| CN | Repeated attenuation | 6/6 pages, 68 calls, 147.3 s | 3/3 pages, 42 calls, 248.2 s |
| CO | Repeated attenuation | 6/6 pages, 74 calls, 168.8 s | 3/3 pages, 38 calls, 239.0 s |
| CP | Repeated attenuation | 6/6 pages, 71 calls, 150.8 s | 2/4 pages, 36 calls, 219.1 s, incomplete |
| CQ | Repeated attenuation | 3/3 pages, 36 calls, 83.4 s | 6/6 pages, 83 calls, 549.1 s |

Each entry records the first submitted class on that build with the response cache cleared. The reviewer checked CN, CP and CQ. Sol returned invalid component JSON during the third CP page. Export remained unavailable. All CQ keys were correct, including the two filter counts in order. The review answers were concealed before opening them. The Flash class used repeated multiplication in the teaching examples and powers in the review. Mobile equations remained small. Auto chose different lengths, so elapsed times do not establish a speed improvement.

### Bilingual worksheet review

An independent agent prepared six new fixed-length opening tasks. Three initial English inputs exceeded the 200-character topic limit and both servers rejected them before any provider call. The reviewer shortened the questions without changing the keys. On CN each provider delivered three correct pages, identified the missing mass in a fourth and withheld two pages. At that point the sampling tool handled disjoint groups. It could not establish an enumeration with overlapping eligibility conditions. A separate numerical rate needed a one-sentence interpretation.

After the rate changes the reviewer checked 12 Chat and Draw results across both providers on CQ. All twelve displayed the correct units, values and interpretation. The Chinese acceleration explanation left the positive direction implicit. For the opening-page checks each provider delivered seven correct pages and asked for the missing mass once. That exercise received no partial working. The braid exercise omitted an explicit addition check. These follow-ups included three supplementary controls and excluded the unresolved enumeration. They are separate from the original six.

The CR follow-up covered the physical rate tasks and the confirmation boundary. Each provider completed four fixed openings, two Chat and two Draw submissions. The 16 visible results retained the signed arithmetic and final units. One earlier Flash Chat disagreement came from two equivalent exponent spellings. The [unit and quotation checks](lean-runtime.md#guard-audit) now use the registered spellings and restrict evidence clarification to omissions. Eight separate live unit controls across both providers confirmed the original caret notation and verified translations, and rejected the changed scale and case. Internal repairs are distinct from new submissions. CR had no transport retries in the 16 ordinary requests.

These regressions do not complete the 30-question release checks. First-attempt reliability, the number of calls per slide and small-screen legibility remain separate concerns. The classroom viewport change does not test board export, history, privacy or the complete editing matrix.

### Overlapping conditions on numbered draws

The [sampling tool](mcp.md#uniform-draws) now enumerates labels for a single uniform draw. The original problem had an intersection that counted only once. An earlier model supplied plausible disjoint counts without explaining the overlap. In the new workflow, two independent readings check the interval, conditions and connective, Lean or its generated implementation computes the label sets and the calculator checks the ratio.

A separate agent wrote six bilingual questions before the CS build. Both models delivered the correct winning labels and fraction in all 24 Chat and Draw requests. Two of the twelve fixed openings exceeded the quiz answer limit. The reviewer identified misleading chained equalities in 28 of the 34 delivered workings. A separate Flash class also failed when the model supplied a tool name in the operation field.

CT used arrows between conditions and sets and kept the quiz answer to the favorable set and probability. On these same six questions, the reviewer accepted 36/36 Chat, Draw and opening results, plus both full classes for the longest example. The earlier overlap regression passed another eight requests across the four routes. Across all 46 requests, Flash used 153 provider calls and Sol used 131, with no transport retries. A separate check on each provider verified that the tool name could be clarified while a changed divisor, missing fields, an unrelated tool and an unsupported visual remained blocked.

CU added spaces between labels so that desktop lines wrap between numbers. The reviewer accepted all ten follow-ups on the two longer examples. The earlier disjoint-group regression on CT passed six checks across both providers. Mobile board text remained small and guided narration repeated. The reviewer verified quiz keys in the returned data. The screenshots showed collapsed quiz controls.

### Flow labels and multi-part sketches

On the first eight Draw tasks, the independent reviewer accepted six Flash results and all eight Sol results. Flash withheld one flow drawing when its reader gave a shorter name for a junction. Another drawing had the right placement with a heading about the wrong subject. Generated sketch titles now require a source check when disputed.

A controlled draft on CU exposed a more serious risk. Flash accepted a port as a synonym for the entire device. The revised check asks two readers to identify the physical stop between the named neighbors, including whether it is a device, port or connecting segment. Both providers rejected that substitution on CV and DA. A separate reading establishes what the user requires on the drawing. The checks preserve the topology and other labels. Source descriptions that mention both a device and its port can still produce a refusal.

On CV, Flash passed 13/13 and Sol passed 12/13. In the blocked sketch the center of a multi-part object differed from the center of its main shape. The alignment repair now moves an isolated group as a unit and checks the complete drawing again. Both providers passed horizontal and vertical controls on CX.

| Independent review | DeepSeek Flash | GPT-6.2 Sol | Scope |
| --- | --- | --- | --- |
| CY | 14/15 | 14/15 | Thirteen Draw and two private Chat tasks per provider |
| CZ | 5/5 | 4/5 | Four flow drawings and one private Chat diagram per provider |
| DA | 13/15 | 14/15 | Same scope as CY |
| DB | 5/5 | 5/5 | Three Draw and two private Chat tasks per provider |

On CY, Flash joined two source fragments with an ellipsis. The [alignment check](lean-runtime.md#guard-audit) can now request a continuous quotation with the same pairs and axes. Both DA courtyard drawings passed. In separate bilingual controls Flash and Sol both removed optional parenthetical locations and withheld changes to required locations. One Flash rejection occurred before the display check because the name readings differed.

DA still blocked three submissions. Flash returned endpoint pairs in the field for triples on a network and reversed vertical placement in a private sketch. Sol used both a short device name and a longer description for one junction. Its independent readers identified the longer name, so the verifier could not confirm the short form.

DB added a format clarification for bare network links. Both providers confirmed a Chinese chain and two separate English routes from incomplete verification rows. Both rejected a reversed arrow and an undeclared endpoint. In the separate browser runs the independent reviewer accepted all ten diagrams. Flash and Sol each made 28 provider calls. Flash recorded one transport retry during the private studio sketch.

These are targeted regressions. The grain route was outside DB. The broader checks for issue #46 include alternate routing, editing, export, privacy and late responses. Issue #48 still needs the complete release set of 30 Chat tasks and 30 classes.

## Independent diagram and calculation review

Two separate sets of 30 questions and answer keys were frozen before the candidate runs. Independent agents wrote and graded the questions. Chrome used fresh boards, Draw Auto, ordinary Chat and Beginner classes with automatic length. Responses were uncached. Flash ran with native Lean and Sol with generated rules. The scores describe those configurations. Different backends and fresh model output limit comparisons between models.

### Diagrams

The [shared release target](https://github.com/LING-6150/whitescroll/issues/45) is 27 of 30 per entry. Each run used ten questions each on connections, coordinates and text. Reviewers checked the visible board with explanations hidden. The earlier build was `35f133448591b81b` and the candidate was `a7ac1b516ef37def`. These are local manifest digest prefixes.

| Model | Earlier Draw | Candidate Draw | Earlier Chat | Candidate Chat |
| --- | ---: | ---: | ---: | ---: |
| DeepSeek Flash | 19/30 | 17/30 | 21/30 | 20/30 |
| GPT-6.2 Sol | 23/30 | 24/30 | 24/30 | 24/30 |

Flash withheld 17 and delivered six incomplete boards. Sol withheld ten and delivered two incomplete boards. Both models struggled to bind repeated port names to the correct devices. A circuit can have correct connections and still omit the requested measurements. Flash also stranded punctuation on a separate line and placed enclosing brackets closer to the text than their inner brackets.

The focused relationship checks passed 12/12. A later check of repeated port names passed 9/10. One Flash Chat drawing failed the exact caption check. After line wrapping and bracket placement changed, independent review passed all 12 focused annotation retests. None of these retests changes the first-attempt scores. [Issue #46](https://github.com/LING-6150/whitescroll/issues/46) remains open.

### Calculations

[The numerical gate](https://github.com/LING-6150/whitescroll/issues/45#issuecomment-8081420528) requires at least 20/30 fully correct in each entry and zero incorrect endorsements. The same candidate `a7ac1b516ef37def` received a separate bilingual set of 30 problems per model and entry. Partial classes, refusals, missing outputs and unverified answers count as failures. Reviewers checked the first screen, saved classroom objects, later pages and quizzes.

| Model and entry | Called a tool | Finished | Fully correct |
| --- | ---: | ---: | ---: |
| Flash Chat | 26/30 | 9/30 | 7/30 |
| Flash class | 23/30 | 3/30 | 3/30 |
| Sol Chat | 28/30 | 5/30 | 5/30 |
| Sol class | 19/30 | 3/30 | 3/30 |

The tool column includes renderers. Flash returned a nonempty numerical tool result on 21 Chat questions and 23 classes. Sol returned one on 26 Chat questions and 19 classes. Only the fully correct runs delivered all requested verified quantities. One finished Chat page drew a pie without the requested calculations. Another reported the sum and arithmetic mean of cumulative readings in place of the trip total and average speed. Ten Flash attempts stopped because the submitted numbers lacked a verified origin. Five classes exhausted the output limit. Eight Sol classes proposed operations that the lesson calculator could not execute. Another eight lacked an input. One Sol Chat request timed out after 240 seconds.

### Focused numerical retests

Both models subsequently returned the correct net change and overall rate in Draw and Chat. The graph included the stopped interval. Both ordinary classes still failed on the first page. A chart calculation and its visual requirements must survive the lesson tool selection together.

The mass-fraction retest improved from one to four complete passes out of six after measurement evidence and percentage instructions changed. The independent calculator withheld an incorrect percentage. Flash later passed Chat and Sol passed all three entries. Flash Draw lacked evidence for a conversion and the Flash class stopped on page three when a quotation lost spacing. A later clarification required the full request when the only missing characters were spaces. On the next class attempt Flash used an equivalent calculation order, multiplying the numerator by the scale before dividing. The original check treated that factor as a unit conversion on the numerator.

[The scaled divisor check](lean-runtime.md#guard-audit) requires two readings of the original dimensionless unit and a proof that the multiplier represents one whole. Flash then completed six pages, including both orders of multiplication and division. Independent review passed all six attempts on the latest build `fc11e90e3ef6b8da`. Both models delivered all three results in Draw and Chat and finished six class pages with correct quizzes. The classes took 238 seconds on Flash and 561 seconds on Sol. The prompts were repetitive, the treatment of intermediate units was sparse and the equations were small on mobile.

These targeted results do not replace the 30-question runs. [Issue #48](https://github.com/LING-6150/whitescroll/issues/48) remains open. The next priorities are representing the provenance of derived factors, preserving the complete requested calculation through every lesson page and checking that each requested diagram and value is visible.

## Rate-defined lines and guided lessons

The same independent Chinese temperature question was run in Chat, Draw and Class with uncached DeepSeek Flash and GPT-6.2 Sol requests. The models must show every vertex and report the minimum, the final reading and the signed change. A correct opening alone cannot pass a class.

| Build | Independently checked outcomes |
| --- | --- |
| EK | Both models withheld Chat and Draw. The tool could express a change over the entire graph but lacked a separate endpoint result. |
| EM | All four Chat and Draw runs passed. Both classes stopped at the opening. Flash offered arithmetic without a graph. Sol requested a plot outside the lesson menu. |
| EN | Both models delivered the right plot and results in all three routes. Sol passed all three. Flash passed Chat and Draw, but a later lesson incorrectly moved the beginning of a pause when changing only its duration. |
| EO | Both three-page classes passed the independent review. One Flash caption described a change in the time of the minimum imprecisely. Its surrounding explanation distinguished an interval of minima from the first occurrence. |

The mark reader now extracts the original durations and rates without seeing candidate points. Two readings must agree on signs, units, order and requested work. Lean checks each endpoint. Each model accepted the valid English line and the explicit Chinese readings, and refused a reversed rate, a missing vertex and a wrong measurement unit. These controls are separate from browser deliveries.

The later lesson check requires one judgment per step, summary, example and quiz. In separate EO controls both models accepted a consistent prediction, withheld both false predictions and supplied a confirmed shorter explanation. Each model made five provider calls for these four controls. The isolated shortening result did not establish browser coverage. The EO Flash map lesson withheld its opening without invoking the shortening helper. Sol completed all three pages.

These are focused regressions. They leave the broader gates open. In EK both models solved the mixture task in all three routes and withheld the gear question in all three. Direction, unsigned rotational speed and the number of turns still need separate verified outputs.

### Independent review of the opening quiz and later claims

The EV build (`e937dccb`) used fresh requests for three earlier problem statements. The independent agent checked the displayed plots, saved quiz keys, calculations and follow-up explanations. These six runs delivered 14 of 18 pages. Four lessons completed, of which three passed the full content review. All 137 provider calls returned without a transport retry. The calculations and quizzes can be correct even when a later teaching claim needs qualification.

| Problem | DeepSeek Flash | GPT-6.2 Sol |
| --- | --- | --- |
| Density and total | Two correct pages. The third response did not supply a single tool call without accompanying text. | Three pages passed. |
| Map scale | Three pages passed. A clarification replaced a question that presented one valid method as the only possible one. | Three pages passed. |
| Line defined by rates | Three pages delivered with correct readings and quiz keys. A prediction about slower cooling omitted the condition for an overall decrease. An analogy also assumed an ideal hold. | Withheld before delivery. Both independent readings and the rendered axes agreed on units. The final statement check disputed units, a likely false rejection. |

In six additional controls the two providers each replaced a false premise once, submitted the replacement for fresh review and preserved two valid questions unchanged. A negative answer was valid. In the preceding EU build each provider also passed four checks of a worksheet language code. Each preserved a correct declaration, reconciled a duplicate or misplaced code and withheld a conflict. These controls test the clarification workflow separately from full delivery.

## Checking the scope of lesson claims

The statement reader now separates factual correctness from the assumptions needed for the conclusion. A slower opposing process can change the sign of the net result. A change to a plateau can also move or shorten the interval of minima. Checking just the numerical answer on the opening page misses both errors.

An independent agent fixed the expected answers for the density, scale and piecewise line prompts before inspecting the browser runs. Each of the three prompts was attempted once per model on each build. The figures count complete lessons and separate delivery from correctness across all pages. A browser timeout stayed in the denominator. The tests used the same 8,192-token provider limit and a 240-second slide timeout. None of these focused repeats substitutes for the broader release sets.

| Build | Delivered pages | Complete lessons | Passed review | API requests |
| --- | --- | --- | --- | --- |
| EW | 6/18 | 1/6 | 1/6 | 86 |
| EX | 12/18 | 2/6 | 2/6 | 124 |
| EY | 11/18 | 3/6 | 2/6 | 111 |
| EZ Sol and FA Flash | 10/18 | 2/6 | 2/6 | 100 |
| FB | 12/18 | 4/6 | 2/6 | 104 |

EW caught an unsupported prediction but the rewrite could replace valid parts of the quiz. EX separated the explanation from the question and its answer. EY added a focused reading for unresolved judgments. Flash completed the chart in EY with a correct plot. The next page assumed that any heat input necessarily raised the temperature.

During EZ the worksheet unit catalogue was changing. The separate FA snapshot used the last checked Lean source for the native Flash worker. Its Python, generated files and browser code were identical to the Sol snapshot. Native compiler timeouts before submission were excluded from API counts. In the paired runs Sol completed the map and chart lessons, while its density opening timed out. Flash reached the output limit on two claim reviews. The chart stopped on page three after an earlier quiz claimed that replacing a plateau with a decline left the minimum in the same place. The minimum had occupied an entire interval.

The controls check a different property. An invalid draft can be replaced, a valid one should remain unchanged, and a required calculation or a conflicting reading must still be withheld. A replacement can remove the false claim and still omit the intended lesson. In particular, both models replaced an unsupported prediction about a changed rate with a description of the original graph. The explanation should have stated that an overall decrease requires the total loss to exceed the gain.

### What a complete answer requires

On FB both providers delivered the map and line graph lessons with correct requested quantities. Independent review accepted both Sol lessons. In the Flash map lesson the answer key skipped the conversion from centimetres to metres and the operations needed to obtain area and perimeter. On the graph Flash described elapsed time using segment length. On a sloping segment the horizontal displacement gives elapsed time. The reviewer also found that the stated comparison changed within the page.

The four direct chart attempts passed independent review across Chat and Draw. One Flash axis repeated the unit. All 22 controlled drafts produced the expected decisions across both providers. These controls include six rewrites, a protected negative answer, a conflicting judgment that must stop the page and a calculation that must use a tool. They check correction scope separately from lesson quality.

Both density lessons stopped before page one on FB. Repeating the expanded vocabulary in each operand schema could put the clarification over 16,000 characters before the provider saw it. On FC a separate nine-field construction fell from 18,759 to 5,817 characters by sharing repeated schemas. Both providers then completed the density calculation in Chat and Draw on the first attempt. The four direct runs used 56 API requests in total. They are separate from the lesson results.

On FC both density lessons completed all three pages in 52 API requests with no transport retries. Sol passed independent review. Flash correctly calculated 4.5 plants per square metre on the board but its quiz answer confused the mean count per plot with the density. More samples also need suitable sampling assumptions. Both standalone drawings would benefit from calling the projected total an estimate.

On FD the quiz reader checks that a key covers the question and any required unit changes. Four answer-only corrections preserved the original question and notes across two providers. Of 34 controlled cases, 30 produced the required action. Flash withheld three flawed replacements. Its preliminary language and calculation check also classified an average speed written in words as qualitative. That isolated check stopped before the independent page review.

The additional FD lessons used 32 API requests. Sol passed the map lesson. Flash hit the output cap during the map review. Its chart correction repeated the entire original exercise as a quiz and supplied only a qualitative explanation. The new question required numerical answers, so the second review withheld the page.

### Keeping a quiz separate from the worksheet

On FE, copying the original operands is an instruction for typed data completion. A prose rewrite has separate instructions and can touch only explicitly writable display fields. The follow-up calculation reader must count a computed result inside the proposed text even when it repeats the opening answer or spells out the number in words.

In a new subset of 13 controls per model, Flash completed 11 required actions and Sol completed 13. Flash withheld two replacements after review. One continued to assert that a particular order was mandatory. The other failed a fresh check of the revised explanation. A passing action records a decision and the scope of the change. It does not guarantee that a revised explanation still teaches the same concept.

Both first readers flagged the computed text and accepted a prediction of direction. The first refusal stops the normal workflow. To test the second reader independently, a separate pair of prompts supplied a spelled-out rate and a qualitative direction of change. Both models rejected the former and accepted the latter. Flash needed one clarification on the valid explanation. These four additional checks are separate from the 26 controls.

The latest browser retest used different subsets for the two models. Flash reached the second page of both the density and graph lessons. In each case the provider stopped at the output limit during the claim review, before it returned a complete judgment. A shorter wording can be requested for a complete text field. An unfinished tool response cannot authorize a rewrite. In the map lesson, the rewritten explanation still claimed that conversion must precede multiplication. The guard withheld the opening page. Flash completed none of those three lessons. Sol was retested on the line graph and passed all three pages. Independent inspection found correct first-page results and quiz keys for both Flash openings that reached the screen, including the distinction between a mean plot count and density.

Independent review found no definite mistaken approval among the 26 controls. Ten of the twelve needed corrections produced new text. Both models sometimes changed the subject of the explanation. Both replaced a faulty claim about duration without explaining the horizontal displacement, and both dropped a comparison involving a longer hold. Flash named a time conversion factor without explicitly saying to divide. These focused results leave the wider acceptance requirements unchanged.

### Independent review of revised questions and line plots

The review used fresh requests to DeepSeek Flash (`deepseek-flash`) and GPT-6.2 Sol (`gpt-6.2-sol`). An isolated agent graded the first delivered results and the teaching objectives. Class screenshots cover the opening page. The reviewer used recorded lesson text and objects for subsequent pages. A withheld repair counts as unsuccessful. A correct opening alone cannot pass a three-page lesson.

| Build | Opening calculations | Pages delivered | Complete lessons | Teaching controls |
| --- | ---: | ---: | ---: | ---: |
| FF | 5/6 | 9/18 | 2/6 | 17/28 |
| FG | 6/6 | 12/18 | 2/6 | 27/34 |
| FH | 5/6 | 13/18 | 4/6 | 25/32 |
| FI, line lesson only | 2/2 | 5/6 | 1/2 | 28/32 |

The control sets changed between builds. Only FH and FI used the same 32 teaching controls. FI preserved all eight sound drafts. Both models accepted the four method-only examples and required calculation tools for all four computed answers and both calculation requests. Ten of fourteen corrections kept the original objective and passed review. Flash withheld one unclear conversion method. Sol withheld three proposed repairs involving a conditional change, calculation order and duration. A disputed question and its answer must now pass a review without the earlier false premise before the original objective is checked separately.

The Flash temperature plot on FH used an interval's signed rise as the final temperature. FI passed twelve independent plot controls. Each model preserved absolute values, corrected a single local change and then three such changes in a different chart, and withheld a changed origin, shifted point and unrelated ordinate. All four Chat and Draw trials displayed the correct extrema, last value and net change. Flash withheld the last class page when the reader changed a definite mismatch to a match while clarifying the scope of a claim about a constant interval. Sol delivered all three pages.

On FI, the independent diagram review passed all six Draw trials covering parallel grain paths, a studio layout and a switched circuit. An additional counterexample showed why matching paths alone cannot authorize publication. Sol and its route reader both omitted a separately requested labeled connection. Flash withheld that same proposal. FJ added a separate reading of explicit display requirements. Both models then withheld the omission and rendered a draft containing the required node. When a display instruction shortened a source name, the first implementation could reject a valid path even after the physical route was verified.

FK applied the same two-reader identity check to a shorter name in a display instruction. Three of four browser runs passed. The withheld Flash drawing had the right topology but the reader joined two nonadjacent passages as one citation. FL requires a continuous excerpt. A fresh source-only reading can replace a bad citation only when the required names and every previously valid citation remain fixed.

On FL the independent reviewer passed the four fresh grain-route drawings in Draw and Chat. Flash used ten and seven provider requests, taking 38.8 and 20.4 seconds respectively. Sol used seven per entry, taking 82.7 and 90.8 seconds. All four were cache misses with no transport retries or recorded corrections. Both providers withheld the version missing a required labeled hose and accepted the version containing it.

The FL reviewer verified 19 of 20 control decisions. Sol returned null for an ambiguous display request, so it never reached the selection check. The same happened on a separate rerun. The supplementary display checks verified 11 of 12 decisions. Flash returned empty JSON for one missing outlet. A fresh run reached the intended check and rejected the omission. The review keeps first attempts and reruns separate.

Eight additional live checks used line breaks and different kinds of spacing in English, German and Chinese. Flash needed one new reading in three of four cases. Each restored the missing whitespace while retaining every required name and every previously correct quotation. Sol returned exact quotations on all four initial readings. These checks verified source fidelity separately from the independent diagram scores.

### Unit methods and questions with hidden answers

An isolated agent graded three lessons on density, scale and changes over time. Each required three pages. The following scores distinguish a correct calculation on the opening page from a complete lesson whose questions and explanations also passed review. The 36 teaching controls include 14 disputed drafts and four direct checks of clarification. A withheld replacement counts as a failed repair.

| Build | Correct openings | Pages delivered | Delivered lessons | Independently accepted lessons | Teaching controls | Repairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FM | 5/6 | 13/18 | 4/6 | 3/6 | 32/36 | 10/14 |
| FN | 4/5 | 9/15 | 2/5 | 2/5 | 34/36 | 12/14 |
| FO | 6/6 | 14/18 | 3/6 | 2/6 | 33/36 | 11/14 |

On FM, Flash correctly plotted a minimum that lasted across a horizontal segment. Its spoken question wrongly excluded points inside that interval. On FN the reviewer saw the questions and captions first with the answers hidden. Both providers rejected the three false exclusions and accepted a question about the *first* occurrence. Both withheld a valid open question. Sol treated the possibility of a negative answer as a defect. Flash required a justification for a direct observation. Both providers independently restored a list of unit changes under its requested key, giving ten correct decisions out of twelve across these checks.

On FN, Sol timed out after two temperature pages. The density lesson never started on that client. The table excludes that unavailable submission. Flash completed the temperature lesson, stopped at the output limit during the density lesson and withheld a map explanation that left out the final change of area units. Across twenty separate unit-method controls, both providers passed all four actual corrections and six correct supplied methods. Seven faulty methods reached a substantive rejection. Flash returned an extra JSON wrapper for the eighth and gave inconsistent readings for a request that left the unit unchanged. Sol correctly identified that no change of scale was needed.

FO added an independent rereading for unregistered unit words quoted from a revised explanation. This addresses an FN refusal where Flash described the correct operation but copied full words into symbol fields. Twelve separate live format tests deliberately requested full words or an extra wrapper on the first reading. Both providers confirmed the English and Chinese instructions and the ordered list, then rejected a wrong operation, a reversed ratio and a different scale. The isolated reviewer passed all twelve decisions. These tests constrain the initial reply format and do not measure how often either model makes those mistakes.

On the 68 ordinary FO controls, the reviewer accepted 30/34 decisions for Flash and 33/34 for Sol. The 36 teaching controls in the table are part of that total. The other controls covered conversion methods (19/20) and questions and list formatting (11/12). The five misses were all withholds.

Flash delivered the FO density lesson. Its explanation presented the estimate and actual count as necessarily unequal. The independent reviewer withheld full credit because an estimate can coincide with the true count. Flash stopped after two map pages at the provider output limit. Its temperature lesson stopped after the opening when two separate reviews of the next page found an incomplete explanation and an unstated condition. Sol passed density and temperature. Its map lesson timed out on the third page. No first-attempt lesson used a response cache or a transport retry. Startup failures before submission were tracked separately.

The separate FP experiment used the same product with a 16,384-token limit in an isolated Flash profile. The map lesson reached all three pages in 427 seconds and 48 calls. The first-page calculations were correct. The reviewer withheld full credit for ambiguous statements about relative perimeter change. At fixed positive width, a change in length has the same fractional effect on area and a smaller fractional effect on perimeter. A single fresh run cannot isolate the effect of a larger token allowance.

The FQ retest focused on unit codes, questions and comparisons. Flash passed 14/16 ordinary decisions and Sol passed 15/16. Both models blocked all 14 incorrect inputs and accepted all 12 valid inputs. Three of six disputed explanations were corrected. Flash quoted a plural unit where the request used a singular one and conflated the time a pump was off with the time the water level stayed constant. Sol supplied a correct alternative method but the subsequent reader flagged a missing step in the unchanged quiz answer. None of these three replacements reached the student.

The FQ readers could choose a new symbol from the Lean catalogue for an unregistered code. The first eight deliberately constrained requests reproduced five intended inputs, including the lowercase volume codes. Four supplementary requests reproduced one more. These six decisions passed. In four final transcription tests, each model read a conflicting registered unit and a proposed change to a protected target. Both rejected both conflicts. The reviewer counted only cases where the model actually returned the intended input. The 48 control runs used 119 fresh provider requests without transport retries.

Neither FQ density lesson finished. Flash displayed two pages with correct opening calculations and hit the output limit during the last claim review. Its run used 32 calls with one transport retry. Sol made 17 calls and exceeded the browser's 240-second limit before the opening page arrived. These targeted runs use separate frozen inputs and records under `tmp/confirmation/binding54review84FM` through `binding54review84FQ`. They do not replace a fresh independent acceptance set.

### Verification of disputed quotations and time intervals

FR tested a lower reasoning effort on DeepSeek's bounded claim reviews. Both providers kept the 8,192-token ceiling. An independent reviewer passed 51/56 ordinary decisions, including ten of fourteen repairs. One approved question conflated the duration of an action with the duration of the state that followed it. Three repairs were withheld and one other review was incomplete. All 22 expected rejections held. Four of six lessons had correct opening results, three reached the end and two passed the teaching review. Flash finished the temperature lesson with a clipped time axis at the inspected zoom and an example outside the stated range. Its map lesson stopped during generation after two pages. This run did not establish a quality benefit from changing the default effort.

A separate test used four-column editor annotations to force incorrect citations on the first reading. Both providers recovered three of four valid cases and blocked all four unsafe ones. Both withheld the same singular substring of a plural unit name. A later revision checks whether the quotations identify the same unique occurrence and asks a new reader to confirm the complete unit expression. The earlier free-form transcription test also produced malformed records. Those failures were recorded separately and cannot demonstrate correct rejection of an otherwise valid annotation.

### Concurrent claim checks and shortening on follow-up pages

These diagnostic runs reused previously seen classroom prompts. An independent agent checked the calculations, teaching material, stored pages and screenshots. The two map-only runs have smaller denominators. Each first submitted attempt bypassed the cache. The reader could see provider names.

| Build | Topics per provider | Correct opening calculations | Pages delivered | Complete lessons passing the teaching review |
| --- | --- | ---: | ---: | ---: |
| FT | Density, map, temperature | 6/6 | 11/18 | 2/6 |
| FU | Map | 1/2 | 2/6 | 0/2 |
| FV | Density, map, temperature | 4/6 | 6/18 | 0/6 |
| FW | Map | 0/2 | 0/6 | 0/2 |
| FX | Density, map, temperature | 6/6 | 14/18 | 3/6 |

On FX, both providers completed the temperature lesson and Sol completed density. The first Flash temperature view opened at 155% with the horizontal scale below the visible area. The stored points and values were correct. Two complete lessons also fit in the opening viewport. In the partial Flash density lesson, assuming approximately uniform density was stronger than necessary. Sol left the conversion from hectares implicit.

On the Flash map, the initial review disputed the quiz and its answer. Two new readings confirmed the revised material. The next page included a separately confirmed shortening of a 202-character spoken step. A further factual review led to a prose replacement. The third page introduced quantities without a calculation tool. Flash stopped the density lesson on page three when a citation correction also changed a factual judgment. Sol stopped the map lesson on page two because the reviewer could not confirm a proposed shortening. The browser reported no transport retries. Internal repairs appear in the page events even when the class correction count is zero.

[Independent reviews](lean-runtime.md#guard-audit) ran up to three at once. The 22 Flash map claim checks occupied about 135 seconds of wall time and summed to 211 seconds of request time. Overlap measures concurrent work. Different drafts, repairs and provider latencies prevent attributing a classroom speed change to concurrency alone.

Across eight live controls, both providers accepted a valid interval and rejected both an incorrect exclusion and an unnecessary requirement at the intended claim. Flash also returned the three requested nonconsecutive IDs in order. Sol returned malformed JSON for one of them, withholding the combined review. In four separate shortening tests both models preserved the requested change and fixed conditions. Three pages then passed the full review. Flash disputed the scope of an unchanged statement about which input varied. A separate full rewrite passed on Sol and failed on Flash because its explanation of perimeter was ambiguous.

### Checking the reasons in revised answers

A further live test on FX exposed one incorrect approval. Both providers made the right decision on eight supported or unsupported opening answers. They also kept the notes and question unchanged in all four corrections. Three corrections were sound. Flash correctly said the direction of sampling bias was uncertain, then suggested a lower density outside the sample could make the estimate too low. If the unsampled area is less dense than the sample, extrapolating the sample density gives an overestimate.

FY adds a [separate review of the reasons](lean-runtime.md#guard-audit) after the full page review accepts a rewritten answer. On a fresh run the independent agent accepted all eight opening decisions and four revisions. Across eight other comparisons, both providers accepted the supported claims and rejected the reversed ones. Both also withheld a page that inferred an identical route from a fixed distance. Once the page referred only to distance, both approved it. Neither delivered a requested correction to a separate contradictory draft. Flash disputed the givens before drafting. Sol rewrote the explanation, but its answer repeated the conclusion. That gives 24/26 requested outcomes on these controls. The reviewer found no incorrect approvals in this set.

| FY classroom | Density | Map | Temperature | Correct visible calculations | Complete lessons |
| --- | ---: | ---: | ---: | ---: | ---: |
| DeepSeek Flash | 0/3 pages | 1/3 | 1/3 | 2/3 | 0/3 |
| GPT-6.2 Sol | 1/3 pages | 0/3 | 3/3 | 2/3 | 1/3 |

Classroom delivery fell from 14/18 pages on FX to 6/18 on FY. All four displayed calculations fit the initial viewport. The independent reviewer passed the complete Sol temperature class. These are fresh runs on familiar prompts. Drafts, latency and review judgments varied, so the comparison cannot isolate the effect of the extra check.

Flash stopped on factual or assumption reviews in all three lessons. On the map, it repaired the opening question and answer, separately confirmed the revised answer and shortened it from a draft of 275 characters. The next page stopped on a different claim. Sol's density opening left the hectare conversion implicit, then the next page failed JSON validation. The Sol map had correct quantities in the tool trace, but the browser timed out before displaying a page. The six first attempts used 76 Flash and 78 Sol requests, with no transport retries.

### Checking a quoted conflict and the opening quiz

An independent reviewer scored two more builds on the same three classroom prompts per provider. Each recorded submission was a cache miss. The agent could see the provider names. No incomplete lesson received a classroom pass.

| Build and provider | Density pages | Map pages | Temperature pages | Visible calculations correct | Completed | Strict teaching passes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FZ DeepSeek Flash | 3 | 1 | 3 | 3/3 | 2/3 | 0/3 |
| FZ GPT-6.2 Sol | 2 | 1 | 3 | 3/3 | 1/3 | 1/3 |
| GA DeepSeek Flash | 2 | 0 | 1 | 2/3 | 0/3 | 0/3 |
| GA GPT-6.2 Sol | 0 | 0 | 3 | 1/3 | 1/3 | 1/3 |

On FZ, Flash and Sol both corrected a fixed-distance contradiction by changing only the answer. They also corrected isolated notes. Sol corrected an example, while Flash quoted the request and supplied no draft location. This gave 15/16 intended outcomes, or 14/16 when scoring the reasoning behind every rejection. A Flash rejection of an unjustified positive temperature was warranted, but the stated counterargument failed to allow for crossing zero.

All six FZ classroom openings had correct final numbers. Flash incorrectly required a particular computation order, implied that population variation guarantees sampling bias and described changes as canceling when intermediate terms cancel. Sol's map showed percentage operations while saying the method did not use a percentage. Both map presentations yielded the right numbers. Their teaching defects disqualify them independently of subsequent page failures.

GA checks the opening question without the proposed key, independently tests the reasons in an opening answer and permits one search for the offending passage after a source-only citation. The [guard audit](lean-runtime.md#guard-audit) describes the conditions for changing just a note, example or answer.

GA delivered six pages compared with thirteen on FZ. The only complete GA lesson was Sol temperature. Both temperature plots were readable on the first screen. On Flash density the corrected quiz claimed that the formula depended only on the area ratio, omitting the dependence on the sample mean. It passed the full review and an answer check. Page three introduced quantities. The Flash map stopped on conflicting conversion readings and the Flash temperature lesson stopped on a claim about changed endpoints. Sol's map answer failed the separate check of its reasons. Sol's density opening timed out with correct quantities only in the tool trace. Two map failures appeared as generic aborts in the browser. Their service traces identify the actual vetoes.

The model reviews the quiz before the tool result is bound. A later presentation check sees the teaching text and calculator inputs together. Matching final values can conceal a difference in operations, and the presentation check can still overlook a missing dependency. A useful next test is to vary one independent input and compare the resulting tool dependency with the input roles the explanation says are sufficient.

On 30 additional GA controls, Flash met 12/15 intended outcomes and Sol met 15/15. Requiring narrow edits as well gives 11/15 and 14/15 respectively. Both identified a false requirement to calculate an intermediate value first. Both corrected a circular explanation by rewriting the entire page after the reader reported a goal mismatch. Neither preserved the other fields on that exercise. The reviewer found no incorrect approvals among these controls. This set uses synthetic lesson drafts and is separate from the 30-question release tests.

In a separate test Sol located an answer after citing only the request, then corrected that answer alone. Flash initially cited the draft and withheld its replacement. Four additional checks used a source-only first reader to test just the identification of a disputed field. Flash located an English answer and a Chinese example correctly. Sol withheld one over uncertain units and the other after the two readers changed which judgments they disputed. These are location checks, with no subsequent editing measured.

### Checking the inputs behind a formula

On 28 December the reviewer compared the same fourteen synthetic lesson drafts on three builds. Each model had three valid drafts, two answers that omitted required inputs and two opportunities to correct just the answer. The reviewer could see provider names. Each browser submission missed the cache. There were no recorded transport retries.

| Build | Flash controls | Sol controls | Delivered pages | Complete classes | Strict teaching passes |
| --- | ---: | ---: | ---: | ---: | ---: |
| GB | 6/7 | 5/7 | 3/18 | 1/6 | 1/6 |
| GC | 6/7 | 7/7 | 7/18 | 1/6 | 1/6 |
| GD | 6/7 | 6/7 | 6/12 | 2/4 | 1/4 |

All three builds kept the six valid drafts and withheld the four incomplete accounts of the calculation. Only the correction outcomes varied. The [guard audit](lean-runtime.md#guard-audit) distinguishes checking the dependencies of the executed expression from judging the wording. The first two builds included the temperature plot. GD reran only the density and map classes affected by the arithmetic worksheet review. These are familiar exercises.

On GB all three Flash classes stopped when reviewers agreed on judgments but failed to repeat the same excerpt. GC introduced an explicit decision on a verified passage. In four separate confirmation checks both providers accepted the Chinese passage. Both identified a faulty English premise. Although they found the source relevant, the second reviews changed the scope judgment, so neither was accepted. Only Flash temperature completed on GC. The Flash density lesson incorrectly required the entire habitat to have uniform density.

GD uses the [statement tool](mcp.md#lean-subject-library) to collect the wording behind a complete formula. Both models delivered the three density pages with correct numerical answers. Sol passed the teaching review. Flash said the mean count rose because the total increased and plot area stayed constant. The relevant divisor is the number of plots. The next page gave the right reason. The opening dependency check does not cover the reasoning on later pages.

Neither GD map reached the browser. Flash exhausted the output budget during input identification. Sol’s reviewer found that excluding a longer side still permitted a shorter one. Flash also rejected an adequate English quiz answer for lacking a numerical total. Sol's Chinese answer review ended with incomplete JSON. The two successful revisions changed only the answer.

A separate low-effort Flash run scored 6/7 on the same controls. Its map draft included an unexpected field before the worksheet review. On three matched scale controls each effort level kept both valid explanations and withheld the missing dimension. The four requests per setting took 20.2 seconds in total at high effort and 9.9 seconds at low. This small comparison leaves the default unchanged. The next assessment should test whether the model identifies which operand stays fixed in a comparison, including when a different quantity is also fixed but irrelevant to the result.

### Keeping failed repairs out of fresh requests

The [repair projection](lean-runtime.md#guard-audit) removes the rejected occurrences while retaining the other fields and their positions. A teacher reviewing a disputed objective receives only that objective and its candidate replacement. The arithmetic input review assigns the explanation, quiz question and answer separately. The answer reader also sees its question. This adds two calls per complete worksheet review. Independent hosted clients can run them concurrently.

In two live tests, each provider first created a deliberately short mnemonic. The test placed that value in both the notes field and a previous assistant message. Neither second request included it. Both revisions preserved the other fields. The independent reviewer accepted Sol's note. Flash mentioned a dependency without stating the direction of change. Clean context does not establish teaching quality.

| GI controls | DeepSeek Flash | GPT-6.2 Sol |
| --- | ---: | ---: |
| Arithmetic dependencies and revisions | 6/7 | 7/7 |
| Matched scale explanations | 3/3 | 3/3 |
| Repair scope, topic comparison and divisor examples | 5/5 | 5/5 |

The reviewer accepted 29 of 30 intended outcomes. Three of four narrow corrections were delivered. Flash withheld a valid correction when the answer reader demanded a numerical total even though the quiz only asked what determines the charge. Both providers rejected the wrong divisor in a different setting. These controls do not establish that the model will catch all invalid causal explanations.

On six familiar classes, seven of eighteen pages appeared and only Sol temperature passed the full review. Flash's map lesson reached the third page after the formula readers returned four claims for the notes, none for the question and one for the answer. A separate teaching review withheld that last page. Flash temperature also stopped after two pages. Flash density repeated an unnecessary calculation order even with a fresh request. Sol density failed JSON validation and Sol map timed out. Each visible numerical solution was correct. The supplementary GJ run on the same production files produced two correct map answers in Chat and two readable Draw diagrams with all six directed links. These first submissions had no recorded transport retries.

### Binding quiz evidence and checking board edits

On 28 December the GK answer reviewer used the exact quiz question as its evidence source after the complete lesson passed review. Both models corrected the charge explanation and named all inputs without providing an unrequested total. Both corrected the estimation explanation too. In those four revisions only the answer changed. A separate check on conceptual continuations hid an unsupported number before requesting new prose. Both providers replaced only the disputed card fact in English and the question and answer together in Chinese. Both rejected the unrelated false statement left in a protected field. Flash also rewrote a valid page that used a supplied flow rate. Its earlier classifier treated that page as a calculation request. The independent reviewer accepted 13/14 Flash and 14/14 Sol controls for strict scope.

Only the GK Flash temperature lesson delivered three pages. One sentence incorrectly implied every change in duration changes the sign of the result, and the initial viewport clipped part of the time axis. Flash density and map stopped at review. All three Sol classes timed out with no pages. These are incomplete results for acceptance.

On GL, both providers passed four formula controls each. Both mistook the original lesson objective for the revised passage on two negative controls. Eight setup errors with no API requests are excluded. On GM, the comparison reader received the revision as the evidence source and only the earlier passage being compared. Both models preserved the two correct objectives and rejected both changes, including an exchange of the fixed and varied quantities. Flash made a second reading for both rejections. The changed-input case retained an uncertain scope and a definite mismatch. A separate classroom run on GL delivered the first Flash density page before a citation conflict on page two. The GL map run hit the output limit.

The independent reviewer accepted the first 16 shared-board decisions, six browser previews and eight objective comparisons on GM. Both providers reversed a free arrow and a directed link. Fourteen requested edits preserved the expected objects, links and revisions. Each stale write was rejected. Both instructions to leave the board unchanged were respected. Both providers passed selected deletion, reversal and cancellation through the browser. The applied previews passed undo and redo. The screenshots show the preview, while the state checks cover cancellation and history. An export warning was visible before each preview.

Swapping the provider assignments on GM exposed two additional blocks. Flash returned an explicit default arrow flag on one reading and omitted it on another. The layout test also rejected an explicit copy of the scene canvas before applying the command. The planner now compares effective arguments using the declared defaults and the live canvas. The harness permits the exact current bounds. A different value still blocks agreement.

The GN default checks caught two missing declarations. The browser treated an omitted arrow flag and an omitted relationship enable flag as true, but the shared schemas did not declare these defaults. On GO both are registered. A false value continues to differ from omission.

The independent reviewer accepted all 38 GO board controls. Each provider exercised all ten board commands on isolated boards with the provider order reversed in the second run. All 28 requested edits were applied and all four no-change instructions blocked. The other client saw each revision and rejected the stale command in all 28 cases. Both free arrows and directed links returned to their original geometry after two reversals. In the six selected-object previews each model completed a deletion and reversal with undo and redo and cancelled a deletion without changing the board. All 60 recorded planning calls used fresh contexts, with no transport retries. Preview records do not include transport retry counts. Cancellation was verified in the board state. No live edit happened to omit a required argument. The extra request for that case has unit coverage only.

The final test discovery run passed 1,221 tests and skipped three. Across it and the focused native, portable and HTTP checks all 1,224 distinct tests passed. Chrome passed 9,155 guard cases, 46 class imports and 114 offline charts. The pinned Lean check and both stdio protocol generations passed.

On the GM density rerun Sol delivered three accurate pages. It omitted the hectare conversion from visible working. Flash computed the correct values, then exhausted the output budget while checking the opening quiz and delivered no pages. Neither provider reached an objective comparison on that class. The eight direct objective controls are separate evidence.

### Preserving the quiz through clarification

On 28 December, the density lesson exposed a difference between arithmetic completion and sound teaching. Flash completed all three pages at both the 8,192 and 16,384 limits. The largest observed single request used 5,725 and 6,841 tokens respectively. Independent review found changes to the quiz task and unsupported claims even though the numerical work was correct. These two runs do not isolate a benefit from the larger limit.

A follow-up prose correction now keeps the exact question outside the writable fields. If the question itself has a disputed premise, separate readings must preserve the variables, directions, requirements and intended results before the new answer is requested. The [runtime audit](lean-runtime.md#guard-audit) describes the proofs and the limits of the model readings.

The following checks used fresh requests. Each row records the pages delivered on one frozen build. A delivered page count does not certify its teaching quality.

| Build | Flash | Sol | Independent findings or blocking condition |
| --- | --- | --- | --- |
| GR | 0/3 | 3/3 | Flash readers disagreed about the task. Sol passed independent teaching review. The opening used the hectare conversion but omitted the multiplication from visible working. |
| GS | 0/3 | 3/3 | Flash readers disagreed about a fixed density assumption. Sol passed, including the visible conversion. |
| GT | 1/3 | — | Same product as GS. One global intent label could not describe a compound question consistently. Independent review found the excerpts for all four answers sound. |
| GU | 0/3 | 2/3 | Both browser runs timed out. The two visible Sol pages passed independent review. A separate Flash control accepted a one-sided answer despite identifying an unrestricted input. |
| GV | 0/3 | 0/3 | The new Lean rule required both directions for any input marked as freely varying. Flash mistook a static difference for variation, then split one proposed method into several outcomes. The Sol browser run timed out. |
| GX | 0/3 | 0/3 | Flash withheld a revised key for a missing condition. The reader supplied no explanation for that label. Sol timed out. |
| GY | 2/3 | — | Same product as GX. Both visible pages passed review. Readers disagreed over whether both outcomes on the last page concerned sufficiency. The recorded answer excerpts looked correct. The full withheld passage was unavailable. |
| GZ | 0/3 | 3/3 | Flash broadened a question about one method into a task that also asked for a population estimate. The objective check stopped it. Sol gave 4.5 reeds/m² and an estimated 36,000 reeds. It used 8,000 m² without showing the multiplication for the hectare conversion. |

GZ isolated quiz coverage from the worked steps, examples and notes. In blinded checks, the independent reviewer accepted eight of sixteen candidates on each model. Each set contained nine answer checks, four objective comparisons and three generated repairs. The checker agreed on 14 of 16 decisions for Flash and all 16 for Sol. Both models preserved the original question in the explanation repair and gave both directions in the answer itself. Both correctly withheld a one-sided answer and an answer that stated dependence without a direction.

The isolated Flash reader incorrectly approved two answers. It treated a biased sample as certain to give the wrong result and accepted metres as the only possible common length unit. Fresh full claim checks withheld both. The sampling reviewer identified a counterexample. The unit review stopped when the readers disagreed about the question. That block does not demonstrate successful review of the unit answer. Sol identified the two false answers directly. The model still owns interpretation and Lean can only enforce consistency and coverage of the facts it receives.

The full test run passed 1,230 tests with three skips. The union of that run, 236 native checks, 246 portable checks and the isolated HTTP check covered all 1,233 discovered test IDs. Chrome passed 9,177 guard cases, 46 class imports and 114 offline charts. Lean verification against the pinned vocabulary and both MCP stdio protocols passed.

The remaining issues are inconsistent semantic classifications, loss of the original goal during clarification and incomplete visible calculation steps. An independent agent passed all three GZ Sol pages and quizzes. The Flash rejection appeared justified from the recorded objective. The original wording was unavailable verbatim. Both classroom runs were first attempts with zero transport retries. These tests did not assess new #46 cases.

The broader independent acceptance requirements for #46 and #48 remain open.

## Area, density and repeated quantities

The independent reviewer checked two previously blocked questions in the original calculation set. One asks for density and a total in Chinese. The other asks for two real lengths, an area and a perimeter in English. Each build used one fresh browser submission per question, route and model. Chat, Draw and Class count separately. A partially delivered class earns no full credit. These are development checks on known questions. The independent 30-question results above still govern closure.

| Build | Flash | Sol | Evidence |
| --- | ---: | ---: | --- |
| EE | 0/6 | 0/6 | All 24 calculator calls completed. The checks could not establish the area conversion or the implicit repeated sum. Only one lesson page was saved. |
| EF | 5/6 | 4/6 | The new area scales, repeated sums and lesson language checks allowed nine complete answers. The remaining failures involved equivalent symbols, an already converted operand and a conversion applied before a product. |
| EG | 3/6 | 5/6 | All 15 saved pages and quiz keys were correct. One completed Sol board named the counted object only in the quantity name. Seven of the eight completed answers had self-contained unit labels. |
| EH | 3/6 | 6/6 | All 12 saved pages and quiz keys were correct. Flash disagreed over conversion scope in Chat, stopped on a source quantity in Class and timed out choosing a class length. |
| EI | 5/6 | 6/6 | The reviewer verified all 14 saved pages and quizzes. Flash withheld the density class on the original measurements. A separate controlled test exposed a wrong denominator. |
| EJ | 4/6 | 6/6 | Flash completed both drawings and all three garden routes. Its density Chat returned an invalid review record. Its density class delivered one page before a counting word was returned where a standard unit code was required. |

The [runtime audit](lean-runtime.md#guard-audit) explains how the checks distinguish a change to an intermediate quantity from a change to every product that uses it. The calculator can finish while the verifier still lacks evidence about the source, the displayed unit or the order of the answers.

On EI, a separate Flash control accepted a length denominator for an area density. The model supplied an inverse square metre when the draft showed an inverse metre. Both readings of the area conversion agreed, but the check did not compare the written denominator to the returned symbol. The reviewer found the error in the unit check. It was absent from the browser answers.

On EJ, the unit verifier compares explicit denominators with the registered dimension and scale. Flash again proposed an inverse square metre for the incorrect label and the check rejected it. Sol stopped earlier when it could not supply the result unit. Across 19 controlled cases per model, Flash confirmed all seven valid cases and Sol confirmed six. Sol found both individual subjects but omitted the aggregate from the answer count. Both withheld all 12 invalid cases. Some requests stopped on missing readings before the intended check.

Both providers passed the separate reordered calculation and three label controls. They preserved the counted noun, rejected a changed area scale and accepted the equivalent exponent spelling. Native and portable checks agreed on 1,432 combinations of units and displayed labels. The 72 browser attempts across these builds used the same two questions. They give no new estimate of the broad acceptance rate for [#48](https://github.com/LING-6150/whitescroll/issues/48).

## Calculation order, conversions and class pages

A reviewer checked the actual browser results from Chat, Draw and Class on DeepSeek Flash and GPT-6.2 Sol. The cart and cylinder were known questions from the original independent set. The two new development questions ask for a conversion on a common factor and for calculations in a different order from the final list. The [runtime audit](lean-runtime.md#guard-audit) documents the checks. Each build keeps its original failures.

| Build | Correct browser attempts | Findings |
| --- | ---: | --- |
| DV | 12/12 | Grouped sums and differences and repeated factors preserved the cart's net force and the cylinder's cross section. Only two of four separate controls for early conversion passed. |
| DW | 11/12 | The conversion check now distinguishes the unit of an intermediate from the unit of its products. Both providers received only the first 200 characters when the browser shortened a 203-character topic. Flash stopped on page three. Sol completed the class with the shortened text. |
| DX | 6/6 | The complete topic reached Class. One of eight separate controls accepted correct values in the wrong working order. |
| DY | 12/12 | All four conflicting sequences were corrected in the separate controls. One of the eight controls still failed because Sol returned malformed unit JSON twice. |
| DZ | 18/18 | The unit reader now supplies separate scalar fields. The reviewer checked all 33 pages and quiz keys, 45 primary calculations and 45 independent calculations. All eight method controls passed. |

The 14 separate conversion controls on DZ produced six confirmed conversions and eight withheld invalid drafts. Flash hit the output token limit on two of those eight. These were execution failures, leaving 12 evidenced unit decisions. Two physically valid controls had incorrect working order when only unit verification ran. The full method controls exercise the separate order check. One remaining risk is that the draft and independent calculation can both follow the answer list and miss an explicit instruction to work in another order.

The flat lesson API also exposed a mismatch between the scope of a class and the scope of one page. The prompt encouraged hypothetical values in conceptual explanations. After that was corrected, the reader still required the opening page to complete an explicitly scheduled closing discussion. Previewing the discussion on EA left all four lesson calls withheld. EB gives the reader the validated page position and length. The same explanation can be complete on the opening page and incomplete on the closing page. Both models passed all six controlled checks apiece, including rejection of an invented ratio, an unmet first-page requirement and a promise in place of the closing explanation.

With both MCP client generations on EB, all 12 valid calls returned schema-valid results and all 12 overlong topics were rejected. These checks cover outlines, opening pages and tutoring replies. They do not establish completion of the class. The reviewer flagged two correct Flash answers as long for a short-sentence request. One Sol opening left its explanation for a later page.

EC restored compatibility for sequential callers without a page index. All ten controlled decisions were correct. Both models withheld an incomplete page without scheduling metadata. The actual three-page class then exposed another cause of rejection. Flash's final review marked all four judgments as matching, yet its evidence came from the generated page instead of the request. Sol delivered all three pages.

ED allows one fresh audit when all four judgments pass and an exact citation belongs only to the proposed text. Each of the four judgments must pass again and the citation must come from the original request. All six pages in the new three-page runs were delivered. Flash used an original quote on its first reading, so that run did not exercise the additional citation call. The deterministic tests cover every combination of the four judgments. One Flash note still implied that changing a map's scale changes the time needed to walk the same route. This is a content error even though the explanation and quiz correctly relate map distance to ground distance.

The independent reviewer also accepted all four qualitative browser attempts and nine quiz keys on ED. Both providers passed the ten scheduling controls. Separate live developer checks in English and Chinese held back invented ratios, off-topic prose and missing closing explanations on both providers. All 12 valid MCP calls returned results. The reviewer marked both Flash tutoring answers as verbose.

These focused results do not replace the independent 30-question scores. [#46](https://github.com/LING-6150/whitescroll/issues/46) and [#48](https://github.com/LING-6150/whitescroll/issues/48) remain open.

## Measurement checks on the two blocked problems

The focused run covered the heater and pump requests from the locked numerical set in Chat, Draw and Class on DeepSeek Flash and GPT-6.2 Sol. These requests became regression tests after the initial assessment. Their scores do not replace any original attempt or change the 30-request acceptance thresholds.

| Build | Completed correctly | Remaining problem |
| --- | ---: | --- |
| DL | 10/12 | One temperature reading lacked its unit in the confirmation. A conversion record lacked its outer key. |
| DM | 10/12 | Two plans used a derived temperature rise as if the user supplied it. |
| DN | 11/12 | The same three factors appeared in a different multiplication order in the independent calculation. |
| DO | 11/12 | A translated unit differed from the spelling in the request. |
| DP | 11/12 | The plans reported the same work in joules and kilojoules. |
| DQ | 11/12 | A generated lesson used the percent-of operation to calculate a part’s share of the whole. The fourth page was withheld. |
| DR | 11/12 | Two readings agreed on the original quote but attached the separator to different fields. |
| DS | 10/12 | Conversion records came back in answer order. Another lesson divided power by energy. |
| DT | 10/12 | Flash repeated a percentage label for both sides of a conversion. Sol returned malformed component JSON. |
| DU | 12/12 | Both models completed all three routes for both problems. |

Flash accounted for all incomplete browser attempts through DS. A separate method control on DO exposed a false confirmation. The result was numerically correct but Flash regrouped a product despite an explicit calculation order. From DP onward, a difference in grouping requires two independent readings that permit it. An unsupported method remains withheld. A second control caught a numeral in a Chinese unit prefix. The complete-unit check now distinguishes that prefix from a separately supplied amount.

On DU an independent agent verified all 12 submissions and 62 calculation calls. The verified answers were 27 kJ and 3 minutes for the heater, and 12 kJ, 240 W and 75% for the pump. All 23 lesson pages and their quizzes agreed with the locked answers. In 24 separate controls, the models correctly confirmed 14 proposals and withheld 10. The reviewer noted that some intermediate units were implicit and mobile text was small.

The [runtime audit](lean-runtime.md#guard-audit) describes the arithmetic and unit checks. Original inputs, recorded calls, protected source snapshots and individual reviews are kept separately under the ignored local evidence directory `tmp/independent144/`.

## Named measurements and general terms

Two independent reviewers checked Chat answers against locked numerical keys and the visible output. The first set consisted of six previous requests covering a supplied dimensionless constant, repeated percentage changes, a symmetric journey, information units, elastic work and combined volume and mass. A second reviewer prepared six English and Chinese requests before BT. These were unseen on BT and became regression checks on later builds. The builds used fresh API requests with DeepSeek Flash and GPT-6.2 Sol. Each cell counts complete and correct first submissions out of six.

| Build | Flash previous | Sol previous | Flash independent | Sol independent |
| --- | --- | --- | --- | --- |
| BT | 3 | 5 | 5 | 5 |
| BU | 4 | 6 | 5 | 5 |
| BV | 5 | 6 | 4 | 6 |
| BW | 5 | 6 | 4 | 6 |
| BX | 6 | 6 | 6 | 6 |

One BU Flash request encountered a transport failure. The other missing answers were withheld. The reviewers found no incorrect or incomplete delivered answers in these sets. BX handled all 32 requested quantities in the independent set across both providers. Both respected the request to show only the final answers.

The [verification rules](lean-runtime.md#guard-audit) compare original factors, dimensions and scales separately from the calculated value. The model reads the physical premise without seeing the proposed arithmetic. A repeated-factor question can now include a verified general expression. The reviewer sees the actual display separately from the calculator's internal steps. These checks also exposed genuine disagreements. For instance, a verifier used a percentage of 100 as a decimal multiplier. Its result disagreed with the draft and the submission stopped.

On the **full set of nine older Chat questions** from BN, BX improved from 1/9 to 6/9 for Flash and from 2/9 to 7/9 for Sol. The two models withheld the threshold graph and the line through two given points. Flash also withheld the probability calculation because it inserted derived counts directly into the plan. The totals include the six previous requests above. Across all fifteen Chat submissions per provider, BX logged 141 Flash API calls and 140 Sol API calls, with cache misses and no transport retries. Median elapsed times were 27.7 and 59.6 seconds, respectively. These measurements include clarification and concurrent local test load.

**Draw and New Class.** Both providers correctly selected a results-only display on BX. The renderer then rejected a board with no visible geometry. BY changed only the layout of named results in Draw. The horizontal rule now underlines the list when no working is visible. Each provider passed both first submissions on BY, covering a results-only list and a general formula with its evaluations. In New Class on BX all 36 cards across six Flash pages and all 24 cards across four Sol pages matched their calculation keys. Both final review pages showed the answers in the worked example before learners opened the cards. Some Chinese steps still displayed the English percent operator. The first Sol results card was partly clipped in the recorded viewport, though both values were readable in the sidebar.

## Statistics and chart verification

A plot can have every point in the right place and still leave a question unanswered. On BJ one bar chart omitted the mean and range and one line graph omitted rates. The [measurement tools](mcp.md#calculations-on-measurements) can now calculate statistics and interval quantities, retain repeated observations and print the requested work on the drawing. The [verification rules](lean-runtime.md#measurements-and-intervals) compare the plotted data separately from the requested results.

One independent reviewer froze six English and Chinese Chat requests before BK. The reviewer also checked four known requests in both Chat and Draw, plus one New Class request per provider. Each cell below counts complete and correct first submissions out of 15. A completed chart with missing work or required labels counts as partial. A clarification within the same submission contributes to API calls.

| Local build | DeepSeek Flash | GPT-6.2 Sol | Finding |
| --- | --- | --- | --- |
| BK | 10 | 13 | The reader could submit calculations when asked for plotted data. |
| BL | 10 | 15 | The visual and calculation readings were separated. Flash still confused distance with signed area. |
| BM | 13 | 15 | Speed and time scales needed to agree. An axis title still went through an incorrect language correction. |
| BN | 13 | 15 | One Flash cooling graph had correct values and rates but omitted the time scale on its axis. |
| BO | 13 | 15 | The cooling axes included units. Flash withheld a categorical time axis and a missing baseline. |
| BP | 15 | 15 | The reviewer checked all eleven class pages against the quiz keys. |
| BQ | 14 | 15 | A second reading expanded the supplied category identifiers. Flash withheld that chart. |
| BR | 15 | 15 | The reviewer confirmed the labels, measurements and calculations and checked all nine class pages. |

A second independent reviewer froze six more Chat questions before BO. The table separates these first exposures from subsequent regression checks. The reviewer checked tick positions, scale labels, numerical work and units. Content scores and export behavior are recorded separately.

| Local build | Flash complete / partial / withheld | Sol complete / partial / withheld | Chart checks |
| --- | --- | --- | --- |
| BO | 3 / 1 / 2 | 2 / 3 / 1 | Four of six delivered charts missed explicitly requested ticks. All nine delivered answers had correct arithmetic. |
| BP | 5 / 0 / 1 | 5 / 0 / 1 | All seven charts used the requested ticks. Five line charts displayed an export warning. |
| BQ | 4 / 0 / 2 | 6 / 0 / 0 | No export warnings appeared. Both providers honored the results-only instruction. Flash withheld a conditions dispute and a rate-unit disagreement. |
| BR | 6 / 0 / 0 | 6 / 0 / 0 | All eight charts had the requested tick values and positions. Neither provider used a second submission. |

The BP importer called a browser guard that the generated module did not export. The corrected importer checks that axis IDs form a distinct selection from the supported axes. The following build also supports final values without the source sequence and arithmetic. This matters when a request explicitly asks for results only.

BR ran the two regression sets on the same frozen files. Flash used 100 API calls for 21 submissions and Sol used 93. Both had zero transport retries. Flash used internal corrections on two of the original submissions. The reviewers flagged duplicated statistics beneath a bar chart, repeated time-unit labels, signed slopes without further verbal interpretation and a distance calculation below the first viewport. A separate Chrome check exported, decoded and exported eight synthetic chart definitions again, preserving points, axes, scales and display choices.

Separate controlled drafts tested missing and extraneous calculations, scale corrections, language, unit symbols, direction and rejection of reordered data. On BR Flash passed nine of ten and Sol passed all ten. In the remaining test Flash repeated a time unit written as a word after the reader requested the symbol used in the rate. The service withheld the result. The subsequent clarification contract limits this field to registered symbols and keeps an explicit uncertainty option. It still requires independent confirmation that the new spelling preserves the unit and scale.

The final BS change narrowed the API contract for clarifying a written horizontal scale. An independent reviewer checked four focused browser submissions per provider, using the same cooling, flow and tank questions. All eight passed on first submission, with 18 API calls for Flash and 16 for Sol. Both providers displayed the time unit twice on one chart. Each also received five controlled challenges. Both passed the direct hour and second symbol assessments. Sol passed all five challenges. Flash passed four. Its first reader selected an extremum when the question asked for interval rates, and its second reader disagreed. The chart was withheld before unit review. This failure does not test the revised symbol contract.

The BS checks covered 999 Python tests. Three were skipped by the portable run and passed separately in the native and HTTP environments. Lean regeneration checks, 21 MCP protocol checks, 82 browser import checks and eight chart file round trips passed. These counts overlap. The full two-cohort browser review was on BR. Only the unit-focused submissions were repeated on BS.

### Earlier calculation coverage on BN

A separate BN retest used nine earlier Chat problems on each model. Flash completed one, withheld seven and timed out on one. Sol completed two and withheld seven. The reviewer found no wrong numbers in the delivered work. Topics still affected include finding a threshold on a line, rolling distance with a supplied approximation, repeated percentage changes, round-trip distance, storage units, elastic energy and the equation and crossings of a line. Sol also completed the probability question. Both solved the volume and mass calculation. Neither the later measurement checks nor the controlled correction tests replace these cases.

The arithmetic planner can still propose constants without an original operand, omit the evidence for a conversion or mix tools for distinct mathematical representations. Several failures exposed field paths or English diagnostics for Chinese requests. A lesson's worked example can also reveal an answer next to a face-down review card. These focused tests do not establish the full acceptance criteria for [Draw](https://github.com/LING-6150/whitescroll/issues/46) or [correctness](https://github.com/LING-6150/whitescroll/issues/48).

## Worksheet units and rounding

A correct plot or formula can still leave an answer incomplete. The first round on BH exposed an unfinished class, a missing decimal instruction and a missing unit on an exact vector length. One reader exchanged the two sides adjacent to an angle. BI separates the report from the measured inputs, compares interchangeable roles only where the algebra permits it, and checks rounding with [Lean interval rules](lean-runtime.md#worksheet-display-and-equivalence).

An independent agent locked six bilingual Chat questions and expected answers before BH. The same reviewer inspected the rendered work and lesson keys after each run. Each row counts only complete first submissions. The six questions were unseen on BH and known regression cases on BI.

| Local build | Flash ramp in Chat, Draw and New Class | Sol ramp in Chat, Draw and New Class | Flash six Chat cases | Sol six Chat cases |
| --- | --- | --- | --- | --- |
| BH | 2/3 | 3/3 | 4/6 | 3/6 |
| BI | 3/3 | 3/3 | 6/6 | 6/6 |

On BI the nine submissions per provider made 81 API calls on DeepSeek Flash and 72 on GPT-6.2 Sol, including verification and clarification. Both used fresh responses with zero transport retries. All six Flash and four Sol lesson pages were delivered. The worked example repeats across the class and the review displays working beside the quiz cards. The numerical worksheet uses its approximation sign even for a length that happens to be exact.

Seven additional controlled drafts per provider tested changes to units and precision, a unit sign in place of an output ID, signed angles, a fixed-unit formula and an exact radical. All fourteen passed with the supplied measurements unchanged. These are correction tests, separate from first submissions. Chrome and Python agreed on 84 import checks. The focused passes do not establish broader acceptance for #46 or #48.

### Previously withheld Chat tasks

Another thirteen questions selected for prior failures ran once per provider on BI. These were focused regression tests on known difficult inputs. They do not estimate the rate of error on typical questions.

| Provider | Complete | Incomplete | Withheld | Incorrect published calculations |
| --- | --- | --- | --- | --- |
| DeepSeek Flash | 1 | 1 | 11 | 0 |
| GPT-6.2 Sol | 2 | 1 | 10 | 0 |

Both providers solved the multistep volume and mass conversion. Sol also gave the correct probabilities for two draws without replacement. Flash drew the bars without calculating the requested mean and range. Sol graphed velocity without calculating the acceleration and distance. An application status of `done` therefore cannot establish task coverage.

Three Flash attempts stopped at the native function boundary, once each during planning, revision and chart verification. The retained diagnostics combined several kinds of protocol errors, so they cannot identify which exact response format occurred. Other blocked responses included unverified constants, inconsistent result units, unsupported graph constructions and conflicting readings of the required outputs. No missing input should be attributed to the user solely from a disagreement between the planner and verifier.

### Tool-call format clarification

BJ added a single [Lean-checked clarification](lean-runtime.md#guard-audit) for a completed text response or a complete call accompanied by text where the API requires a native function call. The adapter discards the rejected output. The new request keeps the source, tool scope and schema. A missing terminator, an interrupted response or a token-limit finish does not qualify.

The independent reviewer again accepted all nine primary submissions for each provider. Flash used 85 API calls and Sol used 72, without transport retries. All ten class pages and their quiz keys agreed. One Flash browser readiness timeout occurred before submission. It did not receive an answer or consume a model attempt.

| Supplemental Chat on BJ | Complete | Incomplete | Withheld |
| --- | --- | --- | --- |
| Flash, all thirteen | 1 | 2 | 10 |
| Sol, four repeated cases | 1 | 0 | 3 |

Flash correctly graphed a linear relationship and its threshold. The rainfall bars still omitted the mean and range. The cooling graph omitted its interval rates. Sol completed the volume and mass conversion. The narrower Sol sample cannot be compared directly with the full Flash sample. Several withheld responses displayed internal field names or English diagnostics for Chinese questions.

None of these 35 browser submissions exercised the new retry. A different outcome from the previous build therefore cannot be attributed to that retry. Independent review caught correct charts with missing calculations.

A separate uncached Flash test did exercise this rule. When asked to revise a calculation that omitted the ordered observations, Flash returned a completed text response. The API received one fresh request and returned text again. Lean denied another correction. Both responses stayed unpublished. This confirms bounded rejection. Successful recovery from a prose-only response remains unverified. At that stage the tool still needed a way to show ordered observations and their requested statistics together.

## Cartesian plots and working

The earlier AU review found two partial Chat answers. The plots were correct, but a quadratic omitted its units and derivation and a triangle omitted its length and area calculations. Both Draw and Chat now use the same [coordinate worksheet](mcp.md#cartesian-working). The tool derives the plot and the steps from the same measurements. Before layout, the hosted reviewer checks the requested calculations against the original coordinates or polynomial, interval and units.

The independent reviewer scored the first browser submission on each listed build, including blank boards. These were local working copies. A model correction inside a single submission counts toward its API calls. A new submission never replaces the old score. The two original tasks each ran in Draw and Chat. The two additional sets each contain six Chat tasks. The first additional set was unseen on AX. The second was unseen on BB. Later runs use the same prompts and keys for regression testing.

| Local build | Flash original | Sol original | Flash first set | Sol first set | Flash second set | Sol second set |
| --- | --- | --- | --- | --- | --- | --- |
| AX | 3/4 | 4/4 | 4/6 | 5/6 | — | — |
| BA | 4/4 | 4/4 | 4/6 | 6/6 | — | — |
| BB | 4/4 | 4/4 | 6/6 | 6/6 | 4/6 | 6/6 |
| BC | 4/4 | 4/4 | 5/6 | 6/6 | 6/6 | 6/6 |
| BE | 4/4 | 4/4 | 5/6 | 6/6 | 5/6 | 6/6 |
| BF | 3/4 | 4/4 | 6/6 | 6/6 | 6/6 | 6/6 |
| BG | 4/4 | 4/4 | 6/6 | 6/6 | 6/6 | 6/6 |

The initial failures included unnecessary auxiliary lines, a crowded legend, a function expression in an axis-name field and inconsistent title translations. The review now distinguishes a missing symbol from a conflicting one. It can remove an unrequested guide coincident with a confirmed side when two independent readings agree. A request for a full reference line remains binding. The worksheet uses the actual domain when comparing an extremum with the vertex and when excluding the start from a root search.

On BG, each provider passed all 14 controlled checks, including deliberate errors that had to be rejected. The checks cover swapped coordinates, missing and surplus working, explicit and unrequested guides, translated technical terms and written counts. These runs start from specified drafts and do not contribute to the browser totals. The focused results do not replace the 30-question release evaluations or the separate Draw editing and privacy checks.


For BG the median browser submission took 19.34 seconds on DeepSeek Flash and 30.41 seconds on GPT-6.2 Sol. The browser traces recorded 83 API calls on Flash and 66 on Sol. Six Flash submissions and two Sol submissions included model corrections. One Flash Chat request had a transport retry. Sol had none. All submissions bypassed the response cache. On one Chat task at 124% zoom, a second copy of the solution extended beyond the viewport. The whole derivation remained visible beside the graph. One separate Flash control required 12 API calls to retain a written count while translating a title. This remains a latency cost.

## Independent follow-up on algebra and DC circuits

Two-variable systems now keep worksheet coefficients separate from the learner’s variables. The renderer shows both equations and supports elimination and determinants. Series worksheets display every voltage multiplication. Parallel worksheets show the common voltage, Ohm’s law on each branch and the sum of branch currents. All figures in this section refer to local working copies. The reviewer used the visible browser results and the locked questions and keys.

On AQ, Flash completed 13 of the 30 Chat tasks. One graph omitted the derivation and axis units, 14 tasks stopped with an explicit error and two reached the 240-second browser timeout. No visibly incorrect answer appeared. Both timeouts delivered correct numerical answers when submitted again on AS. The retries do not change the AQ score.

The focused review used four additional systems in Chat plus one system and two circuits in each of Chat, Draw and New Class. The three original Chat prompts also appear in the 30-question set. AR scored 13/13 on each provider. On AS, Sol scored 13/13 and Flash scored 11/13. Two Flash classes paused after publishing correct pages because the model supplied extra output declarations. The verification checks for those declarations now preserve the operation and every input and require independent confirmation of the output roles.

### Later first submissions

On AU the reviewer accepted 12 of 13 focused submissions from each provider. Flash withheld one system after its two source readings agreed with each other and disagreed with the selected tool arguments. The tool call had transposed two coefficients in one row. Sol paused the series-circuit class after one correct page. Its conditions check rejected the second page.

The broader AU Flash Chat set had 14 complete answers, three partial deliveries and 13 explicit rejections. No answer was scored wrong. The median first submission took 15.18 seconds across all 30 cases, with 180 provider requests and no transport retries. The three Chat requests shared with the focused set count once here. The partial responses omitted a length unit and requested rounding, the derivation and axis units on a graph, or the calculations accompanying a triangle. Rejections included missing unit evidence, unsupported use of constants, unresolved input roles and invalid tool responses. These are separate builds and repeated questions. The small difference between AU and AQ does not establish a stable improvement.

The AV follow-up permits changing the assignment of coefficients within a row only after agreement on the equations and output order. It preserves the signed numbers on each row and its right-hand side and executes the registered tool again. Both models corrected a deliberately transposed row in Chat, Draw and New Class. Both blocked a different right-hand side. Those eight live checks started with controlled drafts and are separate from the first-submission scores.

The independent reviewer accepted all seven AV algebra submissions per model, including the previously withheld system. Each model received four additional Chat tasks and one task in Chat, Draw and New Class. The new submission of the previously withheld task had correct input roles from the start. The controlled tests above exercised the correction itself. The reviewer reported unused internal aliases in one Sol Draw title. Both providers used the requested symbols in the equations, and all ten class pages and quiz keys agreed. Some classes repeated the worked solution beside hidden review cards.

### Draw and editing

On AQ the reviewer accepted eight Draw diagrams per model, including the multi-port and spatial examples. Separate AR Chrome checks exercised moving a connected component, undo, redo, export and reimport, private Chat, cancellation, late responses, explicit layouts and photo requests. Sol passed all seven scenarios. Flash passed six. Its cancellation run stopped before the cancellation step because the circuit proposal was withheld. Flash passed cancellation on AS but failed to produce the drawings required for the late-response and private-sketch checks. The sketch failed validation before export. No privacy leak was observed in these runs.

On AV, Flash passed six of seven first submissions. The private sketch was drawn and excluded from export. The separate round trip stopped after undo and redo when a language edit on the private follow-up failed verification. A fresh Flash retry and the first Sol round trip each passed all 15 checks, including exclusion of the private note, editing, reimport and preservation of the connected paths. The full release matrices remain outstanding.

## Local follow-up on hosted confirmation

[Draw Auto (#46)](https://github.com/LING-6150/whitescroll/issues/46) and [Relationship correctness (#48)](https://github.com/LING-6150/whitescroll/issues/48) remain open. The measurements below use isolated working copies and fresh browser submissions. The reviewer scored the visible results from saved screens and browser state. The prompts had been reused in earlier runs.

### Focused browser review

The last full focused run used 17 submissions per model. Each model received eight Chat requests, six New Class requests and three Draw requests. The six Chat and six New Class arithmetic prompts were paired. Two additional Chat cases checked previously withheld calculations.

| Model | Chat | New Class | Draw | Complete |
| --- | --- | --- | --- | --- |
| DeepSeek Flash with native Lean | 8/8 | 6/6 | 3/3 | 17/17 |
| GPT-6.2 Sol with generated guards | 8/8 | 6/6 | 2/3 | 16/17 |

All 51 captured quiz keys agreed with the calculations. One Sol drawing stopped on a vertical alignment check. Both models showed the named ports at the correct wire endpoints. This review did not exercise export, reimport, undo or late cancellation. The later changes to heading authorization and worksheet symbols received separate checks.

The reviewer also scored four more Chat problems per model. Five of eight responses were complete. Flash withheld one efficiency calculation and gave a circuit result without the requested rationale. Sol gave the two branch currents without the total. The four Flash problems are part of the 30 Chat requests below.

### Broader first submissions

The same 30 Chat requests ran on DeepSeek Flash on three successive local builds. These counts measure whether a response reached the user. They include incomplete deliveries. Timing includes concurrent testing and covers all 30 first submissions, including rejections.

| Build | Delivered | Withheld | Median seconds | API requests | Transport retries |
| --- | --- | --- | --- | --- | --- |
| AE | 12 | 18 | 16.60 | 136 | 0 |
| AI | 15 | 15 | 17.17 | 161 | 0 |
| AK | 19 | 11 | 15.20 | 167 | 0 |

Only ten of the 30 responses on AK clearly satisfied every requirement. Of the other nine deliveries, one used conflicting variable names, four lacked requested calculations or derivations, three left requested steps or reasoning implicit, and one repeated an explanation in another language. Withheld requests included unsupported operand provenance, missing unit evidence, invalid tool or reading formats and incomplete results. All six Flash Draw submissions in the broader set reached the browser on AK. One of those also appears in the focused review. These runs do not cover the full paired release matrices.

### Verification after the review

A worksheet had exposed coefficient names that the request assigned to unknowns. A later reading silently changed the requested variables to the internal output names. The verifier now reads explicitly assigned output symbols without showing the worksheet vocabulary. It checks exact spelling, order and membership with the shared Lean guards. A clarification that changes declared outputs fails.

At that stage the independent reviewer saw no conflicting answer or partial slide on four fresh Chat and New Class submissions across both models. Both models withheld the solution. The later system checks above cover equation setup and the requested symbols.

The remaining priorities include checking that charts deliver every requested calculation and representing derived constants and counts with explicit provenance. Keep separate scores for a complete answer, a partial answer, a withheld answer and a wrong publication.

## Local checks for named answers and physical ports

[Draw Auto (#46)](https://github.com/LING-6150/whitescroll/issues/46) and [Relationship correctness (#48)](https://github.com/LING-6150/whitescroll/issues/48) remain open. Independent reviewers reused locked prompts and scored the first visible browser responses. These are focused repeats on local code. They do not cover the full issue matrices. DeepSeek Flash used native Lean and GPT-6.2 Sol used the generated rules. The two backends were also tested separately for parity. A run during concurrent workspace edits failed the final file comparison and was excluded. The following runs used separate copies of 171 product files.

### Draw

Three of four displays passed. Sol passed both prompts. Flash passed the placement task and withheld the other diagram because a directed endpoint did not agree with the specified port label. The three delivered drawings preserved the required relationships. One Sol caption was visibly offset from its outgoing wire. No full export or editing pass is claimed here.

### Arithmetic

The first isolated repeat exposed a wrong verified lesson. It combined a per-group subtotal and an aggregate count, then repeated the result in the quiz key. All four statement checks had passed. A tool can add valid inputs exactly while the inputs refer to different scopes.

The updated verifier requests a separate plan from the original task and the independently extracted targets. It shows the reader neither the draft nor the proposed answers. The registered calculator executes both plans. A disagreement on any corresponding value blocks publication. The blind check can withhold correct work if its own plan fails. A missing response, an incomplete class or an incorrect answer receives no full pass.

| First browser submissions | DeepSeek Flash | GPT-6.2 Sol |
| --- | ---: | ---: |
| Chat, named arithmetic | 5/6 | 6/6 |
| New class, named arithmetic | 2/6 | 6/6 |
| Separate Chat regression repeats | 1/2 | 2/2 |

The updated run displayed all requested numbers correctly on 21 of 24 arithmetic submissions. Nineteen passed end to end. Two classes stopped after correct pages. No displayed numerical answer or quiz key was wrong in this repeat. The Flash submissions for the earlier wrong total both failed before reaching the new check. In a separate controlled trial, both providers rejected a new plan that mixed a group subtotal and an aggregate count. The original failed browser case therefore remains unresolved.

Flash also withheld a correct regression answer because its second plan used the wrong scale. Other failures included a shared unit conflicting with individual units, a result list outside the arguments object, and steps left unaccounted for. Individually retaining verified rows helps preserve correct work, but cannot make an incomplete lesson a pass.

The independent checks do not satisfy the full acceptance criteria. The next evaluation should distinguish invalid input shape from disagreement between two executable plans and check the complete lesson after every correction.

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

### Independent drawing and calculation checks on 27 December

The following results use separate local builds and uncached requests to DeepSeek Flash and GPT-6.2 Sol. The reviewers froze their questions and answer keys before submission. Known repeats check a change and keep the original score intact.

**[#46 Draw](https://github.com/LING-6150/whitescroll/issues/46) remains open.** On build `5494bc31e9718b32`, the independent reviewer accepted 15 of 18 DeepSeek drawings and 17 of 18 Sol drawings. The six unfamiliar cases contributed 4/6 and 5/6 respectively. Both providers rendered a partial eclipse for a whole-body request. Rechecking the signed margin and receiver clearance fixed that geometry on both providers.

On `7d6b32dc9b7e1c93`, each provider passed the 18 known drawings and a separate Chat request. Both passed the lamp movement, file transfer, undo, redo, cancellation and delayed response checks. Both also delivered the requested chart and lamp-use cards. The separate routing controls passed 5/6 on DeepSeek and 4/6 on Sol. DeepSeek failed to create a private sketch, leaving the export check for that sketch untested. Sol created and excluded its private sketch on export. Photo testing ended at the review dialog.

A different reviewer froze another six drawings on that build. Each provider passed 4/6. Across twelve attempts, three boards were empty and one showed incorrect optics. All three directed routing problems passed on both providers. On `be6833f094317f37`, both providers produced the required point-source geometry. A separate controlled check also recovered shortened captions in both languages and withheld a fabricated modifier. These checks do not establish reliable recovery of arbitrary paraphrases.

**[#48 verification](https://github.com/LING-6150/whitescroll/issues/48) remains open.** The [numerical gate](https://github.com/LING-6150/whitescroll/issues/45#issuecomment-8081420528) requires 20/30 complete answers in each entry with zero incorrect endorsements. The reviewer used the same 30 new bilingual questions in ordinary Chat and New class on `5494bc31e9718b32`. Each class counts once.

| Provider | Entry | Tool dispatched | Tool returned | Requested numbers delivered | Fully correct |
| --- | --- | ---: | ---: | ---: | ---: |
| DeepSeek Flash | Chat | 29 | 28 | 4 | 3 |
| DeepSeek Flash | New class | 28 | 28 | 1 | 1 |
| GPT-6.2 Sol | Chat | 30 | 29 | 5 | 4 |
| GPT-6.2 Sol | New class | 23 | 23 | 1 | 1 |

Of 120 submissions, 103 were rejected, eight gave partial results and nine passed. No incorrect numerical answer or quiz claim was visible. One partial DeepSeek answer received an unjustified internal goal approval. Both models subsequently identified the two requested results in both entries on `3c1b6ddd84a711af` and withheld the one-result calculation. Neither delivered a complete answer to that request. The main remaining work is to plan multiple independently checkable outputs, preserve their units and carry each result into the rendered answer and lesson. Keep first-attempt and corrected scores separate in the next independent run.

### Overlength clarification and sketch privacy

On local build `3bc14975a1952aed` the caption limit remained 48 characters. Controlled probes supplied fresh synthetic oversized strings and asked the live providers for alternatives. A separate read selected a fitting alternative or rejected all choices. Both providers successfully shortened three redundant captions, including an English caption of 60 characters and a Chinese caption of 55. On three denser captions DeepSeek withheld all three and Sol accepted two. The independent reviewer found all eight delivered captions faithful. A previous attempt that picked the first fitting alternative had lost essential information. A valid length alone cannot establish that a caption is faithful.

Both providers created a private sketch in ordinary Chat and passed the browser check that export excludes private marks. DeepSeek omitted a requested explanation. This remains a content failure. On three known Draw repeats per model, the independent reviewer accepted both point-source projections and one labeled setup. The other three boards stayed empty after evidence, ink or placement checks failed. The earlier rejected and incomplete attempts stay in the review record.

## Issue status

| Issue | Evidence reviewed | Decision or remaining work |
| --- | --- | --- |
| [#46 Draw Auto](https://github.com/LING-6150/whitescroll/issues/46) | The [physical and display review](#physical-ownership-and-display-for-46) separated terminal ownership from the requested presentation. [Editing checks](#draw-editing-and-sketch-clarification) cover export and privacy. | Keep open. Check source-grounded names across paraphrases and repeat the full independent assessment. |
| [#48 Correctness](https://github.com/LING-6150/whitescroll/issues/48) | The [calculation review](#why-48-stays-open) found that both models invoked tools on all six requests and completed four each. The [earlier class review](#calculation-coverage-and-page-reviews) found repeated reviews during page generation. | Keep open. Check complete, separately labeled results and repeat the paired 30-case assessment. |
| [#53 Reversible experiments](https://github.com/LING-6150/whitescroll/issues/53) | [Class recordings](#new-class-recordings-and-circuit-labels) cover circuit changes, playback, pen and undo. [Motion comparisons](#motion-comparisons-and-selected-input-checks) add time limits and gap predictions to the quadratic and [switch checks](#switch-comparisons-and-calculator-output). | Closed after an isolated agent recorded two predictions and verified six scenarios with narration. |
| [#54 First use](https://github.com/LING-6150/whitescroll/issues/54) | [Windows trial and hosted checks](#offline-examples-and-first-visit) include two exported lessons, precomputed comparisons and the original ramp and algebra. The [offline review materials](#offline-review-materials) include a tested observer sheet. | Closed after all five agents completed both first-use activities. Windows was the tested platform. |
| [#1 Editable sketches](https://github.com/LING-6150/whitescroll/issues/1) | The [editor checks](#editable-sketch-checks) cover 12 fixed cases. [Placement checks](#placement-roles-and-model-clarification) separate model intent, execution and completion. The [offline review](#offline-sketch-and-diagram-review) includes endpoint, tip and label questions. | Improve detection of serious readability failures and marquee selection of painted arrowheads and highlighter edges. |
| [#45 Roadmap](https://github.com/LING-6150/whitescroll/issues/45) | Both hosted models identified the correct directed link for 20/20 selections. Generation and correctness remain open. | Review the paired generation and classroom evidence, including interruptions and recovery. Repeat the complete numerical gate after correcting the identified failures. |

## How to interpret the results

Each 30-case run used 24 development and six independently scored tasks per entry. A separate AI agent reviewed the six new tasks. The reviewed inputs are now known and cannot serve as another unseen set. A correct repeat leaves the original first-attempt score intact.

The earlier seven submissions per model exercised the reorganized MCP calls. DeepSeek Flash produced six boards and GPT-6.2 Sol produced seven. The DeepSeek balance request supplied final readings where the independent reader found separate arithmetic operands. Validation stopped publication. These counts measure completed requests only. They do not establish that a blinded reviewer accepted the diagrams.

Keep raw requests and screenshots in ignored local storage. For another release run, retain the model ID, revision, settings, viewport, cache status, initial outcome, corrections, retries and elapsed time alongside each masked board.
