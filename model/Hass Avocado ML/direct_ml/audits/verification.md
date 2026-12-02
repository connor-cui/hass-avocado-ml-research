# Direct ML verification and run history

## Audit 1 · Data and science

- The loader checked the frozen ledger, the verified chamber inputs and the Step 2 protocol hashes. It checked each Figure 3 row's source ID, series, original day, assay and storage temperatures, inlet label, response units and nonnegative rate. It matched all 90 saved V0–V2 predictions by observation ID and outcome, giving 30 rows per model.
- The five-barrel table has 30 distinct outcomes. The expanded protocol has 55 in nine barrels. T07 has an original response and verified protocol labels, with its outlet columns blank. The 19 conditional outcomes occur once per replay case. Each expanded replay fit uses one case per physical barrel. The separate Eaks check uses 68 included condition means in native units and excludes flagged row 76.
- I checked all 68 primary and conditional replay row-scenarios for invariance to changes in later gas markers and refusal to extrapolate the outlet trace. I also changed all 30 primary responses in memory before preparing features. Only the target column changed. This checks the outlet, cumulative exposure, and V0-prefix features separately from model training.

## Audit 2 · Models and splits

- The manifest assigns whole barrels to test or train. Inner validation uses only the outer training barrels. Every reported tuned setting equals the lowest inner macro MAE with the declared tie rule. Each feature scaler is fit inside its partition.
- In 222 model-and-fold checks, I changed held-out targets, refit the tuning and training pipeline, and checked the fitted-state fingerprint and predictions, including the GP limits. They matched. Saved models were reloaded and checked against their original predictions. The audit found finite, nonnegative scored values. The prediction files preserve raw negative extrapolations and support flags.
- The independent saved-run tests rebuilt MAE, RMSE and signed bias for each model, barrel and case from point predictions. They also verified all matched primary rows, scenario identity, group isolation and valid GP bounds. Four tests passed on both final runs. [Test code](../tests/test_saved_run.py)

## Audit 3 · Repeat run and interpretation

- The clean repeat matched **44 files byte for byte**, including predictions, data, metrics, tuning and all 27 figures. The verification checked 97 prior source, data and result files by hash. The final run stores 151 fitted direct models for the primary fits, feature checks and full-primary conditional scoring. [Verification](../results/verified/verification.json) · [Repeat proof](../results/verified/reproducibility.json)
- I inspected the protocol Linear, replay Ridge and replay GP plots and checked sampled highs against saved rows. I recalculated the main result without each barrel in the score and checked scores on the original five separately from the larger cohorts. The best direct replay and the V0-feature fit remained behind V0 when any one barrel was omitted. GP coverage fell on the temperature holds despite high coverage in the main run.

## What changed during the sprint

| Pass | Work and result |
| --- | --- |
| Initial | Trained the five direct families and the controls on both tasks, then ran the predeclared feature and cohort checks. Preserved this run and its config in `results/initial`. |
| Refinement | Added two labeled exploratory feature ideas, the thermal clock and log outlet, and the separate Eaks check. Replaced weighted variance scaling with a centered calculation after a constant-feature warning. Across all core scores, the largest MAE change from the initial run was about 1.1 × 10⁻¹⁶. The cumulative exposure check also uses a stable sum so a change in array layout cannot alter a past-only value. |
| Repeat | The first repeat matched predictions, scores and figures but differed in the serialized GP random state. I set the GP seed. The two final runs then matched all selected files, including the fitted-state fingerprints in the tuning log. |

The clean benchmark took 23.15 seconds and the clean repeat took 23.27 seconds in the project environment. Those figures time the execution pipeline. They exclude implementation and review. The package install used pinned local dependencies in `direct_ml/.deps`.
