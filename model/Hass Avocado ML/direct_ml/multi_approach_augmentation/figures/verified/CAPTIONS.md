# Read the current figures

## [Approach comparison](approach_comparison.png)

Each bar shows average error with equal weight for the five real barrels. Lower bars are better. A predicts the emission rate directly; B predicts a relative curve and its scale separately. The model family and augmentation for each held-out barrel were chosen inside that fold's training groups. The bars therefore assess a selection policy, not one model chosen after inspecting the test errors. The replay panel adds measured outlet information; its dashed line is the published V0 replay reference. The two panels use different information and should be read as separate tasks.

## [Protocol held-out curves](heldout_protocol.png) and [replay held-out curves](heldout_replay.png)

Black dots are the original measurements. Each colored line links predictions at those same measured days from a model that excluded that barrel. A line close to the dots has smaller error. Several real-only and augmented lines overlap because their predictions barely differ. The small-rate cool barrels and the warm barrels have different vertical scales, so compare the tick values before judging curve heights across panels. The lines do not add interpolated validation targets. These plots show the warm peak failures that an average score can hide.

## [Amplitude recovery](amplitude_recovery.png)

The black dot is the largest rate recorded in each barrel's observation window. The green cross is the scale predicted for that barrel without using its hidden response curve. The warm scales are underestimated, while the T08 scale is much too high. Multiplying a relative curve by a poor scale can still give poor physical predictions. The black dots are shown only after prediction for this comparison; they were never used to normalize a held-out barrel. A maximum in the cool observation window does not establish the full biological peak.

## [Separate Eaks conditions](../eaks_separate/condition_holdouts.png)

These panels use the source's native µL/kg/h units and its own condition-curve holdouts. Each title gives the cold history before observation at 20 °C. The black points are pooled source means; model fitting excludes the entire displayed condition curve. The panel scales differ, and some low-rate conditions represent chilling responses. These are seven condition curves from pooled seasonal means, not seven independent harvests. They are not combined with the Gwanpua scores.

## [Noise-seed sensitivity](../stability/seed_sensitivity.png)

Each line repeats one fixed modeling approach with five prespecified Gaussian draws, keeping the original real test observations unchanged. Near-horizontal lines show that the changes from another draw are small. The larger vertical gaps between approaches reflect their different physical errors. This is a sensitivity check on the generator's random seed, not a confidence interval or a measurement of biological variation. No seed was selected by its outer test score.
