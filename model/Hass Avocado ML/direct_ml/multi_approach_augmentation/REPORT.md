# Hass avocado multi-approach investigation

**Keep V0 as the source-informed replay reference.** Normalized shape learning did not improve the primary physical-unit benchmark. Mechanistic-assisted Ridge beat its matched real-only ML baseline, but no executed model beat V0 on the same 30 observations. Gaussian target noise and symmetric amplitude copies added little useful information.

## Scope and preservation

Work is confined to this new `direct_ml/multi_approach_augmentation` folder. All **1,582 protected files** retain their original hashes, including V0/V1/V2 code, previous results, WT notebooks, the original eight-state Hass notebook and the authoritative tomato notebook. Existing Markdown, captions, labels, references and tables were not edited. Changed development code was new code in this folder; the final run saves an exact source snapshot.

The actual WT source is `D:/Connor's_Drive/Codex_Editing/WT_synthetic_data/Gaussian_Noise_WT.ipynb`. The workflow reuses its validated numerical method through the existing `synthetic_augmentation/refinement_20261111/gaussian_kernel.py`, with a separate Hass adapter. The biological implementation remains `D:/Connor's_Drive/Codex_Editing/model/Hass Avocado ML/step_2/mechanism.py`; `model/baseline/Model_Final.ipynb` remains unchanged.

The inventory reconciled all **140 Hass IDs** with the 536-row project master and found no rate-value differences. It retains the frozen audited source authority. The primary sample is **30 observations in T02/T03/T05/T06/T08**, all one harvest: 20, 20, 10, 10 and 5 °C, with nominal inlet doses 1/10/1/10/1 µL/L. Actual irregular assay days and nmol/kg/s values are preserved. The other 25 Figure 3 records retain their existing protocol/forcing qualifications; T07 remains blocked for full measured-input replay. The 10 Figure 8B points are previously viewed same-harvest checks. Mena-Chacón's six endpoints were not treated as full trajectories.

## What was implemented and run

The common pipeline verifies source hashes, splits real groups, fits training-only preprocessing, generates parent-linked copies, assigns bounded parent weights, tunes inside training groups, predicts unchanged real held-out points, reconstructs physical units, and saves models, predictions and metrics.

Approach A includes Linear, Ridge, quadratic-time Ridge, XGBoost and a weighted Gaussian Process. Approach B compares training-only global scaling with a separate shape/scale learner, using mean, median or regularized protocol-predicted amplitudes, a mean-window scale alternative and a temperature-based clock. Approach C imports the verified eight-state solver for four local capacity/climacteric-rate cases and a causal V0 feature. No biological pathway or neural model was added.

Global scaling is retained as an algebraic control and excluded from shape-selection policies. The cool curves do not establish biological peaks; their scales describe the observed assay window. No held-out maximum, mean, peak day or response-dependent duration enters fitting or prediction. Retrospective oracle-scale diagnostics are stored separately and never ranked as predictive results.

The final primary run saved **1,745 outer-fold models**, **10,080 synthetic outer-training rows** and **500 outer/inner training manifests**. Synthetic counts reuse the same parents across folds and arms; they do not increase biological sample size. The staged development runs, five-seed tests and temperature holdouts were also executed. [Commands and file map](README.md) explain the eleven source/test modules and direct access to the in-memory generated rows.

## Absolute versus normalized prediction

All numbers below are equal-barrel MAE in **nmol/kg/s**, scored on the same 30 real IDs. Lower is better.

| Real-only fixed model | Protocol MAE | Replay MAE |
|---|---:|---:|
| Absolute Linear | 0.231230 | 0.233569 |
| Absolute Ridge | 0.240471 | 0.220200 |
| Absolute quadratic Ridge | 0.240421 | 0.221412 |
| Absolute XGBoost | 0.289951 | 0.277821 |
| Absolute weighted Gaussian Process | 0.314677 | 0.241758 |
| B1 global scale, quadratic Ridge | 0.240421 | 0.221412 |
| B2 mean amplitude, quadratic Ridge | 0.469586 | 0.445309 |
| B2 predicted amplitude, quadratic Ridge | 0.294170 | 0.285374 |
| B3 thermal shape, quadratic Ridge | 0.288936 | 0.273251 |
| B2 mean-window scale, quadratic Ridge | 0.291485 | 0.279302 |
| B2 median amplitude, quadratic Ridge | 0.459583 | 0.443195 |

B1 matches the corresponding absolute Ridge result because reversing one global scale preserves that fitted solution. B2/B3 are different models, but their physical errors are higher. For example, shape Ridge predicted a T02 scale of **0.268** against its observed-window maximum of **1.877**, and a T08 scale of **0.304** against **0.039**. T08 is the only 5 °C group; its held-out fold has no 5 °C training example. Normalization did not supply the missing amplitude information. Even the retrospective oracle-scale calculation does not establish a deployable model.

## Augmentation and simulation

| Replay fixed model | Real only | Gaussian 5%, x8 | Amplitude | Mechanistic |
|---|---:|---:|---:|---:|
| A quadratic Ridge | 0.221412 | 0.221126 | 0.221412 | 0.218319 |
| B2 shape/predicted scale | 0.285374 | 0.285533 | 0.285374 | 0.306663 |
| B3 thermal shape | 0.273251 | 0.273204 | 0.273251 | 0.292857 |
| C causal V0 feature + Ridge | 0.205311 | 0.205044 | 0.205311 | 0.187671 |

C improves from **0.205311 to 0.187671**, gains on four barrels and worsens T02. Its main gains are T03/T05; the gain remains positive after removing any one barrel from that paired comparison. It still trails V0's **0.165689**, V1's **0.171208** and V2's **0.172769**. Omitting any one barrel from the C-versus-V0 score leaves V0 ahead.

The simulation-assisted fit is not a pure surrogate. At unchanged predictors, squared-error fitting reduces copies to a weighted mean target. For the mechanistic arm, this is a blend of the measured target and mean simulated target. Its mean distance from the causal simulator falls from **0.091790 to 0.062424 nmol/kg/s**. Simulator fidelity and real-observation accuracy are distinct columns in `diagnostics.csv`.

The compact/full control checked **1,450 fits**, with a largest prediction gap of **9.51e-14 nmol/kg/s**. That justified reducing repeated locations in Linear/Ridge/Gaussian Process fitting. Symmetric amplitude copies average back to the original target. For Gaussian copies, the effective target shift has fractional standard deviation `share × fraction / sqrt(copies)`: eight 5% copies at 50% weight produce about **0.884%**, not a new set of independent measurements. The inherited guide's tabular example perturbs input features; these target perturbations remain sensitivity assumptions.

Replay ordinary Ridge changes only from **0.220200 to 0.219923** with one 5% draw. Across five prespecified draws, quadratic Ridge ranges **0.220101–0.222148**, spanning its real-only **0.221412**. Individual graph-reading tolerances are **0.0012–0.012 nmol/kg/s**, not measured laboratory standard deviations. A tiny one-seed gain is weak evidence. The 10% share controls do not rescue the shape models. Protocol timing/combined changes produce only small effects; replay timing is rejected because it would mismatch chamber forcing. No unsupported tails or peaks were added.

## Selection policies and per-barrel errors

Fixed-arm tables describe comparisons, not a model chosen by repeatedly searching outer errors. The following policies choose an approach, family, hyperparameters and augmentation inside the training folds. B policies include genuine shape decompositions, not the B1 alias. The earlier `initial_B` development policy included that alias; its earlier numbers are preserved and are not the final B-policy definition.

| Training-only selection policy | Protocol MAE | Replay MAE |
|---|---:|---:|
| Inner selected A real | 0.274223 | 0.242947 |
| Inner selected A augmented | 0.273922 | 0.215823 |
| Inner selected B real | 0.288953 | 0.299106 |
| Inner selected B augmented | 0.287201 | 0.296821 |
| Inner selected all real | 0.310512 | 0.237160 |
| Inner selected all augmented | 0.310186 | 0.199623 |

The larger family/approach choice can itself be unstable with four training groups. Its score need not beat a simple fixed arm. Whole-temperature stress is also harder: holding out both warm barrels raises real-only replay quadratic Ridge to **0.503852** and shape Ridge to **0.528658**. The model comparison does not establish new-harvest generalization.

| Replay model | T02 | T03 | T05 | T06 | T08 |
|---|---:|---:|---:|---:|---:|
| V0 | 0.432860 | 0.221350 | 0.060719 | 0.099184 | 0.014330 |
| A absolute / Ridge | Real only | share=0.5 | 0.436358 | 0.360461 | 0.204012 | 0.082206 | 0.017960 |
| B2 shape ridge / Ridge quadratic | Real only | share=0.5 | 0.658451 | 0.402009 | 0.069203 | 0.069762 | 0.227446 |
| C mechanistic feature / Ridge | Real only | share=0.5 | 0.406980 | 0.340851 | 0.179413 | 0.084753 | 0.014558 |
| C mechanistic feature / Ridge | Mechanistic | share=0.5 | 0.414441 | 0.287433 | 0.138542 | 0.084334 | 0.013602 |

Only T02/T03 support an observed interior peak. V0 gets both sampled peak days. Ordinary replay Ridge and C get T02's day but put T03 one day early. C improves overall MAE but worsens T03's sampled peak-height error versus ordinary Ridge (**−0.292** versus **−0.051**). Shape Ridge's T02 peak-height error is **−1.726**. Both ordinary Ridge and C have six negative raw predictions, retained in the files and clipped to zero for physical predictions. Peak/rise errors, bias, root mean squared errors, clipping and support flags are saved rather than hidden by the main score.

V0–V2 use their saved full-history replay. The new measured-input models use readings available at each assay and a causal simulator prefix. They share targets but not identical gas representations; replay is not prospective forecasting. V0's published parameters were informed by this study, so its reference score is not fresh independent validation either.

## Separate Eaks comparison

The existing audited Figure 4/6 records supply **68 retained means in seven pooled condition curves**; flagged row 76 remains in the 69-row source table and stays excluded as in the prior audit. Cold-history predictors were retained. The flow-through assay was evaluated separately in native **µL/kg/h**; no observations were pooled with Gwanpua, and no new independent harvest labels were claimed. [Original source](https://www.avocadosource.com/Journals/HortScience/HortSci_1983_18_PG_235-237.pdf)

This run saved **455 models** and **10,608 synthetic training rows across folds/arms**. The best fixed absolute Gaussian Process scores **38.5283 µL/kg/h**, versus **39.2115** for shape/predicted-scale Gaussian Process. Gaussian copies slightly worsen those arms. Inner-selected shape learning scores **39.2115** against the broader absolute selection policy's **54.9568**, showing selection/design dependence rather than a general shape advantage. Four native-versus-converted fit checks passed. These units and groups are not averaged into the primary benchmark.

A bounded search found no additional raw ethylene series that could be verified and integrated as fresh external evaluation. The photography/spectroscopy repositories had different targets; the dehydration study lacked a verified compatible numerical series in the accessible material. [Research decisions](audits/research_notes.md) record the sources and limits.

## Verification, corrections and outputs

Three executed cycles cover source identity and splits; normalization/reconstruction and hidden-target tests; and independent saved-result/scientific checks. The normalization cycle ran **175 tuned task/model/fold checks**: changing or removing held-out responses left predictions unchanged. The final verifier reopened **1,745 models**, regenerated **500 manifests**, recomputed **713 macro rows**, checked equal real test IDs and recalculated support flags. The Eaks verifier independently reopened **455 models** and recalculated **69 metric rows/245 manifests**. Seed/stress results contain **294 additional fits** and **114 independently recomputed score rows**.

Corrections addressed NumPy scalar export/support-count handling, an algebraic control entering shape selection, stale audit gates, an unsupported Eaks replay call and an overlapping plot legend. The old biology and prior results were untouched. The last full run followed the three current-code audit passes. Seven scientific tables reproduce the first full run byte for byte. Exact code snapshots, hashes, package versions, commands, timestamps, checkpoint state and fixes are saved.

Six current figures show the A/B selection comparison, protocol/replay held-out curves, amplitude recovery, separate Eaks curves and seed sensitivity. Captions beside them explain how to read the plots. [Current figures](figures/verified/CAPTIONS.md) · [All fixed-arm comparisons](results/verified/approach_comparison.csv) · [Three audits](audits/cycle_3.md) · [Reproduce or access arrays/models](README.md).

## Verdict

Absolute prediction is the stronger mandatory approach on this primary physical-unit benchmark. Normalization does not solve amplitude or peak recovery here. Gaussian target noise gives seed-sensitive, small changes. Symmetric height changes add no new squared-error target information; the eligible time shifts do not yield a strong gain. Mechanistic assistance helps a matched ML baseline, partly through simulator-target blending, but no tested model beats V0 on these same observations.

Further large ML searches on these reused groups are not justified by this result. The reusable pipeline is ready for new measured data. The next useful evidence is fruit-level observations from independent harvests, with initial maturity, matched assay conditions and chamber histories. That would test whether missing initial-state/amplitude information, rather than a different normalization or more copies, explains the remaining errors.

## Actual timing

The recorded work window so far is 96.3 minutes, beginning at 07:51:29 UTC on 11 November 2026. It is shorter than the requested three-hour minimum and six-hour target; no claim of those durations is made. The required experiments, corrections and executed checks above completed in this window. `EXECUTION_SUMMARY.json` records the timestamps; each run also records its own computation time.
