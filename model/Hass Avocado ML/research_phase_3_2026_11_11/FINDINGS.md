# Temperature transfer: scientific findings

## Question and answer

Can a small, physically constrained correction improve transfer reliability of the published Hass avocado ethylene mechanism without sacrificing its existing accuracy? **The tested corrections did not establish that improvement.** A capacity-only refit reduced equal-barrel mean absolute error, but worsened warm-temperature transfer and increased mean barrel root-mean-square error. The conservative corrections did not consistently preserve the original accuracy on held-out barrels. Retain the published mechanism as the default research reference and collect independent, better-initialized experiments before expanding model complexity.

## Scientific basis and data

Gwanpua, Qian and East (2018) supplies the unchanged eight-state mechanism, parameters, assay design and experimental clock. Its production capacity, transport, climacteric dynamics and quality-enzyme states are reused through the existing verified adapter. No tomato equations replace this model. Mehreen's supplied augmentation guide motivates a labeled Gaussian observation-perturbation experiment; its examples do not establish our assay-error distribution. Wendering and Nikoloski's supplied mechanistic-machine-learning review motivates testing limited corrections, identifiability and transfer rather than equating simulated volume with independent evidence. Exact local paper hashes are in `data/source_files.json`.

The primary population is 30 original Figure 3 means from one New Zealand harvest on 9 January 2017. T02/T03 are at 20 °C with nominal inlet 1/10 µL/L; T05/T06 are at 10 °C with 1/10 µL/L; T08 is at 5 °C with 1 µL/L. Original observation days are respectively [2,3,4,6,7,8], [2,3,4,6,7,8], [3,5,7,10,12,14], [3,7,10,12,14] and [4,11,13,15,19,21,25]. Native efflux units are nmol/kg/s. Assay and storage temperatures agree. Day zero is barrel assignment after transport, not harvest. Source means represent five measurements and error bars are standard errors; numerical standard errors were not extracted here. The inherited chamber conversion assumes 101325 Pa. Nominal inlet and measured outlet are distinct inputs.

An additional 25 Figure 3 records remain outside the primary benchmark because comparable measured-history coverage is not established for all their groups. Previously viewed Figure 8B, prior Eaks fits and same-harvest splits are exploratory evidence. Published V0 parameters were already informed by this study, so even its held-barrel benchmark is not a new-harvest test.

## Reproduction and design

Historical measured-input replay errors reproduce as V0 0.165688588, V1 0.171207718 and V2 Ridge 0.172768532 nmol/kg/s. V0 was solved afresh; V1/V2 scores were recalculated from archived predictions, not claimed as newly retrained. Forty existing named models were reopened. The later causal-history benchmark also reproduces: V0 0.169642464 versus capacity refit 0.160794385, with warm-transfer errors 0.336989389 versus 0.355626911. That causal task remains separate from the full-history replay below.

The pre-fit protocol hash is `37fc871cd55ad4506ddf2d3244c1ac45362e5d8662b0d94d494320ee94ac9996`. Task A uses known protocol metadata and nominal inlet as an exposure proxy. Task B uses the verified full chamber history; it is retrospective replay, not forecasting. Compact replay learners receive its last available concentration marker, a smaller representation than the mechanistic forcing history. Task C allows only early emission measurements to update a bounded, regularized scale of Task A predictions.

Five whole-barrel holdouts and three whole-temperature holdouts repeat all calibration, preprocessing, parameter selection and augmentation within training groups. Inner selection holds out entire training barrels. Models never read held-out emissions or observed peaks while fitting. Errors are first computed per barrel, then averaged equally. Root-mean-square error and bias use the same equal-barrel averaging convention. Temperature holdouts stress the correction's extrapolation; they are not independent-harvest confirmation. Five barrels do not support precise population-level uncertainty claims.

## Main comparison

These are real-only, whole-barrel holdouts on the same 30 original means. Errors are equal-barrel MAE in nmol/kg/s; lower is better.

| Model | Protocol A | Full replay B | Worst barrel, replay B |
|---|---:|---:|---:|
| M0 published mechanism | 0.172662 | 0.165689 | 0.432860 |
| M1 capacity-only refit | 0.166613 | 0.157952 | 0.400941 |
| M2 guarded, shrunken capacity | 0.182092 | 0.177857 | 0.432860 |
| M3 bounded Ridge residual | 0.177916 | 0.165689 | 0.432860 |
| N0 absolute Ridge | 0.240421 | 0.221412 | 0.437116 |
| N1 global training-only scale | 0.240421 | 0.221412 | 0.437116 |
| N2 shape × predicted amplitude | 0.294170 | 0.285374 | 0.658451 |

M1 improves replay MAE by about 4.7%, but mean barrel RMSE worsens from 0.203480 to 0.210875 and bias shifts from −0.052321 to −0.101806. Thus a lower average absolute error does not describe the whole tradeoff. M3 falls back to M0 in the replay barrel holdouts; equal performance there is not an ML gain. M2's inner guard uses audited trace-reading tolerance as a design allowance, not measured biological uncertainty or a confidence interval.

When 20 °C is entirely absent from correction fitting, replay MAE is 0.327105 for M0, 0.346866 for M1, 0.342779 for M2 and 0.367491 for M3. M1 deteriorates by 0.019761, approximately 6.0%. Protocol-only warm-transfer errors are 0.355564, 0.372292, 0.366525 and 0.381319 respectively. All corrections therefore worsen this warm stress test. Lower-temperature and per-barrel comparisons, including paired differences, are saved rather than hidden behind the overall mean.

An explicitly post-preliminary amendment adds an abstention policy: use M0 when a temperature is outside the correction's training interval. This avoids the correction's extra extrapolation damage at 5/20 °C by returning the original model, not by learning better temperature biology. It does not solve within-range barrel deterioration. All policy comparisons are preserved separately in `results/policies_final/`; they are exploratory and were not part of the original frozen comparison.

## What explains the failures?

Descriptive full-replay regional fits favor capacity multipliers 0.9462 at 5 °C, 0.8701 at 10 °C and 1.0736 at 20 °C. Cool and warm groups therefore pull the shared correction differently. These training fits are confounded by treatment, sparse sampling and group differences; they do not establish a temperature-dependent capacity law.

At the observed warm peaks, M0 and M1 both select day 6 for T02 and day 4 for T03. M1 does not repair an observed peak-clock error there. It increases peak-height underprediction from −1.0814 to −1.1547 for T02 and from −0.3696 to −0.5153 for T03. Its rising-limb error improves for T02 but worsens for T03. These are maxima on sampled days, not reconstructed continuous peaks. Cold curves do not establish an observed full ripening peak.

A local two-coordinate sensitivity check compares log capacity with logit initial climacteric state. Column cosine is 0.5928 and condition number 2.7712. This limited check does **not** demonstrate severe local collinearity; it also does not prove global identifiability or identify the actual initial state. Initial maturity was not measured adequately to establish that it caused the residuals. No new pathway or thermal-response equation was adopted. Eaks' high-temperature suppression concerns a broader regime and cannot diagnose these within-study residuals by itself.

## Normalization, initialization and augmentation

N1 reconstructs N0 predictions exactly. Linear target scaling is redundant for this fitted Ridge setup; it is a control, not an improved method. N2 removes amplitude from its shape target and must predict that information from only a few training curves. In replay holdouts, predicted amplitude is only 0.143 and 0.378 times the observed-window maxima for T02/T03, but 7.806 times the T08 maximum. Those maxima are inspected only after prediction, never supplied to reconstruction. Retrospective normalized-shape MAEs span 0.215–0.484 across replay barrels; they are dimensionless diagnostics, not physical prediction scores. N2 warm rising-limb MAEs are 0.684/0.650, compared with N0 0.502/0.363. Its T03 sampled peak is a day early, as with N0. There is no demonstrated timing benefit that compensates for its poor amplitude prediction.

The two-day initialization window has only one measurement each for T02 and T03; the other barrels have no eligible prefix. It supports a regularized scalar update, not reconstruction of biological states. On the same ten subsequent means, M0 error worsens from 0.323363 to 0.426507. The predeclared four-day analysis includes all five barrels and 21 later means: M0 worsens from 0.166352 to 0.252391. Compare methods within each window, not between these different populations. Exclusions and unchanged fallbacks are explicitly logged. More early observations are needed before judging state initialization.

Unchanged copies reproduce real-only predictions. Gaussian 5% copies change N0 replay MAE by about −0.000286, while N2 changes by +0.000159; M3 is unchanged. These tiny, model-dependent differences do not establish reliable transfer. The fraction is assumed, seeds and parent IDs are saved, and total parent influence is controlled. Copies cannot add temperature coverage or independent harvests. Further simulation augmentation and neural networks were deferred because the present evidence does not justify them.

## Independent evidence and the next experiment

The official [Eaks 1978 PDF](https://www.avocadosource.com/Journals/ASHS/ASHS_1978_103_PG_576-578.pdf) was downloaded, hashed and visually reviewed. Figures 1–2 contain ethylene trajectories on the right-hand µL/kg/h axes; daily readings and between-day peak markers must be distinguished. Figure 3 contains peak summaries, Figure 4 switches temperature, and Figure 5 uses propylene rather than ethylene. The flow-through assay, harvest-based clock, gas-volume convention and incompletely identified harvest/maturity metadata prevent an accepted matched numerical transfer test here. The outcomes were already viewed in Phase 2. Zero new numerical observations were accepted, and no independent confirmation score is claimed. The numerical handoff contract rejects source-inventory rows and requires explicit units, lineage and compatibility review.

Freeze M0 as the default before opening a genuinely new harvest's outcomes. Obtain replicated barrels across independent harvests, matched storage/assay temperatures at 5, 10 and 20 °C, measured inlet/outlet histories, documented flow and gas-volume reference temperature/pressure, transport and assignment clocks, and a quantitative maturity measurement before treatment. Include baseline/day-1/day-2 measurements, with at least two usable early observations, followed through the rise, observed peak and decline. Plan replication from a pilot variance estimate rather than inventing a sufficient sample size here. Reserve a harvest before outcome access, predeclare exclusions and equal-barrel physical-unit metrics, and execute the frozen pipeline once. Later model revisions must be reported as development, not relabeled as the original confirmation.

All original files remain unchanged. The final run reproduced seven scientific result files byte for byte. The frozen models and input checks passed local execution, but software correctness and grouped development errors are not independent biological validation.
