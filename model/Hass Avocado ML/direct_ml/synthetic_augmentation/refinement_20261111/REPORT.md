# WT simplification and Hass augmentation refinement

The local run reproduced the earlier augmentation results. Gaussian noise gave tiny changes; whole-curve amplitude scaling left Linear and Ridge predictions unchanged. Mechanistic copies improved some ML models, but no augmented model beat V0. All reported test scores use the same 30 real observations from five barrels in one harvest.

## Files and protection

The verified current WT source is `D:\Connor's_Drive\Codex_Editing\WT_synthetic_data\Gaussian_Noise_WT.ipynb` (SHA256 `4da96e7953a769839c04623345fe738170a462e0a7e16af05f6c71572c2aec45`). Its original bytes remain unchanged. The earlier Hass augmentation code pins this hash. The permitted working-copy route avoids breaking that earlier experiment.

The refined runnable notebook is `wt/Gaussian_Noise_WT.ipynb` in this refinement folder. Its Markdown, plotting code, captions, titles, axis labels, legends, observations and table results match the source. Only generator code and its separate output destination change. All 936 original files in the before-snapshot retain their hashes. V0/V1/V2, the eight-state equations, validated ML source and previous results are unchanged. `source_copy/` contains the unchanged notebook and both supplied alternative functions; `source_provenance.json` records paths and hashes.

## What changed in the code

The generation cell uses `pandas.concat` to repeat the measured rows, then calls a four-line `gaussian_values` function. The old generation cell has 43 lines; the refined cell has 41, plus the four-line function. This is a small reuse improvement, not an overall code-length reduction. The named function replaces the earlier Hass adapter's 24 lines of notebook scanning, compilation and execution. Its numerical body is identical in the working notebook and `gaussian_kernel.py`.

Reference A produces exactly the same Gaussian values at identical seeds and row order. Dataset-specific seeds, output schemas, replicate IDs, parent IDs and metadata remain intact. The notebook still exposes `synthetic_data` as a dictionary of four DataFrames, plus `source_summary` and `datasets`. Access one table with `synthetic_data['synthetic_data_18']` after running the notebook. No 54,000-line printout is needed.

Reference B's amplitude and time multiplication also matches the adapter. Its defaults describe ±5% amplitude and ±10% timing; they do not establish a biological distribution. The experiment retains the prior, explicitly assumed ±10% amplitude and ±5% timing so common arms remain directly comparable. Unrestricted scaling was rejected: shifted records must stay within the original observed window, retain a bracketed peak, and belong to eligible warm protocol curves. Replay timing is rejected because shifted targets lack matched chamber forcing. No artificial validation targets or extrapolated curve tails are added.

Source checks, native units and lineage remain in `adapter.py`. Those checks are needed for safe reuse. The adapter reuses the existing verified ODE functions for the optional four mechanistic cases; it does not introduce equations. `experiment.py` uses the earlier training, inner tuning, preprocessing, scoring and plotting functions in memory without editing their files. New 10% synthetic-weight arms test less influence from the same generated copies. No new learner family or larger search was introduced.

## Research basis and limits

Mehreen (2026), pages 2 and 4–5, supports offline augmentation, multiplicative Gaussian perturbations and training-only use. Its tabular example perturbs input features. Here the perturbed ethylene values are training targets. This is an assumed target-noise sensitivity experiment; 2% and 5% are not measured Hass assay errors. Multiplicative noise leaves measured zeros at zero, and larger values have larger absolute noise. Negative/nonfinite draws fail rather than being clipped or redrawn.

Wendering and Nikoloski (2026), especially the mechanistic-model discussion and Boxes 2–3, supports simulation from constrained parameter sets, separate evaluation on observations, and attention to sparse data, identifiability and extrapolation. A surrogate that imitates a simulator is a different goal from real-fruit prediction. The paper does not establish our fruit-level amplitude, timing or ±10% kinetic ranges. Those ranges remain fixed design sensitivities. Literature discussion of log-normal sampling or advanced networks does not require those methods here.

The papers are the supplied local PDFs listed with hashes in `source_provenance.json`. No new literature was substituted for them.

## Observations and measurement meaning

| Barrel | Temperature (°C) | Inlet (µL/L) | Measured storage days | Rows |
|---|---:|---:|---|---:|
| T02 | 20 | 1 | 2, 3, 4, 6, 7, 8 | 6 |
| T03 | 20 | 10 | 2, 3, 4, 6, 7, 8 | 6 |
| T05 | 10 | 1 | 3, 5, 7, 10, 12, 14 | 6 |
| T06 | 10 | 10 | 3, 7, 10, 12, 14 | 5 |
| T08 | 5 | 1 | 4, 11, 13, 15, 19, 21, 25 | 7 |

All times remain days in storage. The source is Gwanpua et al. (2018), Figure 3; measured-input features use the verified outlet history available at or before each assay. All observations and predictions are native efflux in nmol/kg/s. Chamber concentrations in µL/L are separate quantities, not emission rates. WT tables retain µL/kg/h. No WT measurements or old unparented synthetic scenarios are pooled with Hass rows. A volume-rate conversion would require the assay temperature and pressure: nmol/kg/s = (µL/kg/h) × P/(R T × 3600), with kelvin and SI P/R. No such conversion is needed here.

## Counts and training

The WT notebook produces 54,000 rows from 27 observations: datasets 18, 42, 53 and 54 contain 10,000, 10,000, 24,000 and 10,000 rows. The old and refined full tables, source summaries and metadata match exactly.

The Hass run saves 14,640 synthetic outer-training rows for the prior arms and 3,120 rows for the lower-weight arms: 17,760 exported rows across methods/tasks/folds. They include reused draws, the unchanged-duplicate control and fold copies; they are not 17,760 independent observations. Inner-fold synthetic rows are regenerated and hashed in 550 training manifests, not pooled into that count.

Across the five outer folds, Gaussian/repeat x8 arms each save 960 rows per task; Gaussian x32 saves 3,840; amplitude saves 240; protocol timing saves 80; protocol combined saves 160; replay mechanistic saves 480. The 10% arms repeat the applicable counts with lower weight. An outer training set contains 23–25 real rows; each inner training set contains 17–19. All descendants stay with their parent barrel. Equal total barrel weight and each parent's total weight remain fixed. A parent with copies gives them 50% of its original weight in the prior arms or 10% in the new arms; the original keeps the rest.

The complete run fits and saves 600 outer-fold models, with training-only inner tuning: Linear, Ridge, Ridge with quadratic time, Random Forest and XGBoost; replay also includes Ridge with V0 as a feature. Hyperparameter grids match the existing configuration. There are 12 protocol arms and 10 replay arms. The Gaussian Process learner was not needed for this comparison; it remains unchanged in the prior direct-ML project. All synthetic counts and split details are in the exported manifests.

## Test scores

All values below are nmol/kg/s. Equal-barrel MAE is the primary score. The separate pooled `mae` field weights barrels by their number of rows and must not replace `macro_mae`.

| Task / model | Equal-barrel MAE | Equal-barrel RMSE | Equal-barrel bias |
|---|---:|---:|---:|
| mechanistic_replay / V0 | 0.165689 | 0.203480 | -0.052321 |
| mechanistic_replay / V1 | 0.171208 | 0.216473 | -0.075869 |
| mechanistic_replay / V2 | 0.172769 | 0.216882 | -0.077476 |
| protocol / Linear | Real only | 0.231230 | 0.288879 | -0.008643 |
| protocol / Linear | Gaussian 5% x8 | 0.230745 | 0.288221 | -0.008210 |
| protocol / Ridge | Real only | 0.240471 | 0.300441 | +0.008693 |
| protocol / Ridge | Timing | 0.240192 | 0.300085 | +0.008457 |
| protocol / Inner-selected real | 0.274223 | 0.329367 | +0.012858 |
| protocol / Inner-selected augmented | 0.302937 | 0.350197 | +0.033012 |
| replay / Ridge | Real only | 0.220200 | 0.257757 | -0.007270 |
| replay / Ridge | Gaussian 5% x8 | 0.219923 | 0.257537 | -0.007046 |
| replay / Ridge | Gaussian 5% x32 | 0.220551 | 0.257996 | -0.007362 |
| replay / Ridge | Gaussian 5% x8 (10% weight) | 0.220144 | 0.257712 | -0.007225 |
| replay / Ridge | Mechanistic | 0.209189 | 0.247877 | -0.024079 |
| replay / Ridge plus V0 | Real only | 0.205311 | 0.243135 | -0.001718 |
| replay / Ridge plus V0 | Mechanistic | 0.187671 | 0.227893 | -0.034712 |
| replay / Ridge plus V0 | Mechanistic (10% weight) | 0.201382 | 0.239117 | -0.008317 |
| replay / Inner-selected real | 0.251127 | 0.290650 | +0.031446 |
| replay / Inner-selected augmented | 0.230042 | 0.268068 | -0.003773 |

The fixed-arm rows describe prespecified comparisons. The lowest outer score is not a fresh validation of a selected model. The `Inner-selected` rows evaluate a policy that chooses a family and augmentation arm using training-only inner folds. As in the prior policy, it excludes Ridge-plus-V0 and the unchanged-duplicate control from that choice.

Protocol and replay answer different questions: replay uses measured chamber inputs that protocol prediction does not have. V0/V1/V2 are replay references. Their numbers should not be presented as equal-information protocol comparisons.

## Per-barrel MAE

| Task / model | T02 | T03 | T05 | T06 | T08 |
|---|---:|---:|---:|---:|---:|
| mechanistic_replay / V0 | 0.432860 | 0.221350 | 0.060719 | 0.099184 | 0.014330 |
| mechanistic_replay / V1 | 0.419278 | 0.281501 | 0.056156 | 0.089392 | 0.009713 |
| mechanistic_replay / V2 | 0.424821 | 0.285903 | 0.055921 | 0.087485 | 0.009713 |
| replay / Ridge | Real only | 0.436358 | 0.360461 | 0.204012 | 0.082206 | 0.017960 |
| replay / Ridge | Gaussian 5% x8 | 0.435842 | 0.360541 | 0.203534 | 0.081941 | 0.017757 |
| replay / Ridge | Mechanistic | 0.446041 | 0.352896 | 0.155163 | 0.078088 | 0.013755 |
| replay / Ridge plus V0 | Real only | 0.406980 | 0.340851 | 0.179413 | 0.084753 | 0.014558 |
| replay / Ridge plus V0 | Mechanistic | 0.414441 | 0.287433 | 0.138542 | 0.084334 | 0.013602 |
| replay / Inner-selected real | 0.436358 | 0.400692 | 0.208146 | 0.118414 | 0.092024 |
| replay / Inner-selected augmented | 0.446041 | 0.347195 | 0.155163 | 0.115892 | 0.085917 |

Replay Ridge with Gaussian 5% x8 improves four barrels but only lowers macro MAE by 0.000277. At x32 it is worse than real-only Ridge. The 10% Gaussian share gives a smaller change. No evidence here supports a larger noise fraction as a general solution.

Symmetric amplitude copies have the same features and a weighted mean target equal to the original. With fixed preprocessing, squared-error Linear and Ridge therefore recover the same fitted solution. More such copies add no useful target information. Timing and combined copies have only tiny protocol effects and do not fix the poor peak predictions. Only T02/T03 support an observed interior peak; maxima at window edges in the cool series are not biological peak estimates.

Mechanistic replay Ridge improves four barrels and worsens T02. Its largest gain is in T05; removing T05 from scoring leaves a mean gain of only 0.001551. Ridge plus V0 with mechanistic copies improves four barrels and worsens T02; its gain is driven mainly by T03 and T05. Removing any one barrel keeps its average change negative, but there are still only five barrels. Its macro MAE of 0.187671 is worse than V0's 0.165689 by 0.021982.

The inner-selected augmentation policy improves replay from 0.251127 to 0.230042, while protocol gets worse from 0.274223 to 0.302937. The added low-weight arms do not change these policy scores. Low-weight Gaussian copies improve XGBoost over its real-only result (replay 0.277821 to 0.240928; protocol 0.289951 to 0.258058), but these remain poorer than the simple fixed-arm results. This does not justify choosing XGBoost by its outer results.

The unchanged-duplicate forest control is worse than real-only (replay 0.228962 to 0.272382). Repeated rows affect bootstrap sampling and row-count leaf constraints even when parent weights are conserved. That effect is not evidence of added biological information. Lower copy weight reduces some harm but does not make Gaussian forest augmentation useful here.

## Verification and corrections

Audit 1 checks the complete WT tables, seeds, schemas, parent order and the untouched text/plot cells. The working notebook ran all six code cells in a fresh local kernel and produced two figures. Audit 2 compares complete old/new Hass row dictionaries in all common folds and checks Reference B, native units, actual times, exposure compatibility, finite outputs and parent weights. Audit 3 runs preliminary tuned fits and poisons held-out targets in 110 Ridge method/task/fold checks; generated rows, tuning scores, fitted models and predictions are unchanged. Future chamber readings do not alter any of the 30 replay feature rows.

Only after these audits passed did the final full run begin. It completed locally using the project's Python 3.12.14 environment. `execution.json` records exact commands, package versions, source hashes and timestamps. The training run took about 54 seconds; this is not a claim of seven hours spent.

A separate post-run check reopens all 600 saved models, reproduces their saved held-out predictions, repeats 11 selected seeded fits, regenerates all 550 manifests and all 17,760 exported synthetic rows, and recomputes all 247 macro metric rows. It reproduces 12,390 old common-arm prediction rows. All 936 protected files remain byte-identical. All seven new figures were inspected.

Two assertions in the post-run checker needed correction: training scores must group by outer fold and barrel, because a training row appears in multiple folds; and generic object hashes are not a reliable equality check for restored tree internals. The corrected checks compare per-fold numerical errors and saved/reloaded predictions. No training or scientific results were changed to satisfy these checks. `verification.json` records the passing counts and verifier hash.

## Decision and next step

Keep V0 as the mechanistic reference. Its published parameters were calibrated in this study; this benchmark does not turn that calibration into independent validation. Keep the simpler shared generator and the fold-local adapter. Gaussian noise is a robustness experiment, not a demonstrated cure for poor generalization. Mechanistic copies can pull ML toward the stronger simulator, but that does not make them new fruit evidence or establish a model better than V0.

The strongest limitation is one harvest with sparse, figure-derived observations, five condition/barrel groups and only two supported peaks. No augmentation can establish performance on a new harvest from these data. The next useful step is a frozen comparison on new harvests with measured initial maturity, repeated assays and matched chamber histories. That would test whether initial-state variation explains the remaining peak errors before adding model complexity.

## Run and access

Use the commands in this folder's README. The refined WT notebook exposes its tables in memory and saves separate copies beside itself. Hass generation returns ordinary lists of row dictionaries; `generate_arm(training_rows, 'replay', 'Gaussian 5% x8')` can be called after importing `experiment`. Training rows must be split real Hass records. Models and results from this refinement are separate from every prior run.
