# Mobile diagrams and lesson continuity · #51

[Candidate 7ae41f8](https://github.com/LING-6150/whitescroll/commit/7ae41f833297a5b0af43c75aa5e51ef85cd6d4e5) compared with [ed138f8](https://github.com/LING-6150/whitescroll/commit/ed138f8413ce33b812ebac342dc4890207382e3b). Chrome 159.0.8154.113, 100% zoom, 1 CSS pixel per device pixel, reduced motion. These are simulated browser viewports. No physical devices tested.

## Rotate with the full board selected

At 390×844 switch from reading mode to the full-board overview, rotate to 844×390, then return to reading mode. Counts include labels outside the visible board or obscured by another control. The overview intentionally reduces type to show all objects. Each pair uses the same synthetic drawing, with the old player on the baseline and guided views on the candidate.

| Diagram | Before | After | Portrait | Replay | Landscape follow | Measurements |
|---|---|---|---|---|---|---|
| secant-en | [8/9 clipped](before-secant-en-rotate-overview.png) | [0/9 clipped](after-secant-en-rotate-overview.png) | [15.66 px](after-secant-en-phone.png) | [15.66 px](after-secant-en-phone-playing.png) | [14.24 px](after-secant-en-landscape.png) | [Before](before-secant-en.json) · [After](after-secant-en.json) |
| secant-zh | [8/9 clipped](before-secant-zh-rotate-overview.png) | [0/9 clipped](after-secant-zh-rotate-overview.png) | [15.66 px](after-secant-zh-phone.png) | [15.66 px](after-secant-zh-phone-playing.png) | [14.24 px](after-secant-zh-landscape.png) | [Before](before-secant-zh.json) · [After](after-secant-zh.json) |
| flow-en | [5/6 clipped](before-flow-en-rotate-overview.png) | [0/6 clipped](after-flow-en-rotate-overview.png) | [15.66 px](after-flow-en-phone.png) | [15.66 px](after-flow-en-phone-playing.png) | [14.24 px](after-flow-en-landscape.png) | [Before](before-flow-en.json) · [After](after-flow-en.json) |
| flow-zh | [5/6 clipped](before-flow-zh-rotate-overview.png) | [0/6 clipped](after-flow-zh-rotate-overview.png) | [15.66 px](after-flow-zh-phone.png) | [15.66 px](after-flow-zh-phone-playing.png) | [14.24 px](after-flow-zh-landscape.png) | [Before](before-flow-zh.json) · [After](after-flow-zh.json) |
| annotate-en | [8/13 clipped](before-annotate-en-rotate-overview.png) | [0/13 clipped](after-annotate-en-rotate-overview.png) | [15.66 px](after-annotate-en-phone.png) | [15.66 px](after-annotate-en-phone-playing.png) | [14.24 px](after-annotate-en-landscape.png) | [Before](before-annotate-en.json) · [After](after-annotate-en.json) |
| annotate-zh | [8/14 clipped](before-annotate-zh-rotate-overview.png) | [0/14 clipped](after-annotate-zh-rotate-overview.png) | [15.66 px](after-annotate-zh-phone.png) | [15.66 px](after-annotate-zh-phone-playing.png) | [14.24 px](after-annotate-zh-landscape.png) | [Before](before-annotate-zh.json) · [After](after-annotate-zh.json) |



Across six cases the overview lost 42 of 57 labels on rotation before the fix and zero after it. The minimum effective label sizes in reading mode were 15.66 px on 390×844, 14.24 px on 844×390, 17.12 px on 768×1024 and 17.91 px on 1440×900. Full-board overview on the phone measured 7.10 px in portrait and 7.42 px in landscape.

Each case used a typed local study and three teaching steps. We measured 114 candidate states, including opening, replay from the last card, pause, resume and stop, overview, rotation, return, tablet and desktop. After fonts loaded, each label used computed font size multiplied by the length of the vertical unit vector in its SVG screen transform. The checks compare bounds to the board and scroll area and sample hit targets at the left, center and right of each label. The JSON files include text, coordinates, transforms and visibility measurements.

## Separate Draw and Chat checks

Fresh DeepSeek Flash submissions on blank boards. In landscape the prior layout lost the detail browser, reducing labels to 8.71 px in Draw and 10.35 px in Chat. These are distinct generations with the same prompts. The detail view intentionally shows part of the full diagram. The coverage check requires each label to fit, unoccluded, in at least one window. The overview remains available for the entire route.

- Draw · [before](standalone-Draw-ce0905-3-844.png) · [before data](standalone-Draw-ce0905.json) · [after data](standalone-Draw-a148d1.json) · landscape windows [1](standalone-Draw-a148d1-3-844-part0.png), [2](standalone-Draw-a148d1-3-844-part1.png), [3](standalone-Draw-a148d1-3-844-part2.png), [4](standalone-Draw-a148d1-3-844-part3.png)

- Chat · [before](standalone-Chat-90764c-3-844.png) · [before data](standalone-Chat-90764c.json) · [after data](standalone-Chat-52e86c.json) · landscape windows [1](standalone-Chat-52e86c-3-844-part0.png), [2](standalone-Chat-52e86c-3-844-part1.png), [3](standalone-Chat-52e86c-3-844-part2.png), [4](standalone-Chat-52e86c-3-844-part3.png), [5](standalone-Chat-52e86c-3-844-part4.png), [6](standalone-Chat-52e86c-3-844-part5.png)

## Interaction checks

The [selection](gesture-selection.png) outline matched the vector within 0.001 CSS px after its 5 px padding. Notes, replay, pause, resume, hand panning and Fit left the original objects unchanged. A [pen stroke](gesture-ink.png) stayed at board point (89, 399) through rotation and [page navigation](gesture-returned.png). [Coordinate checks](gestures.json) · [Cards](compat-cards.png) · [Ramp demo](compat-ramp.png).

Manual zoom can move content outside the visible area until the user chooses Fit. This is intentional. The tests concern presentation and interaction, independent of the generation and pedagogy acceptance criteria in other issues.
