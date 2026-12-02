# Step 3 · Exploratory Ridge audit and scenario checks

**Keep V0 as the reference.** Ridge did not lower the main held-out error. The changes in this folder add an observation table, a replay of the conditional barrels, and a cap check. The tests use the frozen V2 design and the original observation IDs.

## Five held-out barrels

The table shows mean absolute error in **nmol/kg/s**. The macro row gives each barrel the same weight. V2 improved two barrels versus V1, made two worse, and tied on T08. The 20 °C cases both got worse. V2 beat V0 on four barrels, but its loss on T03 outweighed those gains. Removing T03 from the score reverses V2 versus V0. Removing any one barrel leaves V2 behind V1. [Full metrics and influence checks](../../step_4/README.md)

| Barrel | Storage °C | Inlet µL/L | Readings | V0 | V1 | Zero | Intercept | V2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| T02 | 20 | 1 | 6 | 0.432860 | 0.419278 | 0.419278 | 0.411905 | 0.424821 |
| T03 | 20 | 10 | 6 | 0.221350 | 0.281501 | 0.281501 | 0.284914 | 0.285903 |
| T05 | 10 | 1 | 6 | 0.060719 | 0.056156 | 0.056156 | 0.056936 | 0.055921 |
| T06 | 10 | 10 | 5 | 0.099184 | 0.089392 | 0.089392 | 0.088952 | 0.087485 |
| T08 | 5 | 1 | 7 | 0.014330 | 0.009713 | 0.009713 | 0.009713 | 0.009713 |
| **Macro** | | | **30** | **0.165689** | **0.171208** | **0.171208** | **0.170484** | **0.172769** |

On T03 the sampled peak was on day 4 for all models. The observation was 1.254 and V2 predicted 0.744. Ridge could act on days 6–8, when V1 already ran high. It raised those values, so the MAE rose by 0.004402. On T02 the sampled peak also stayed on the same day. The cooler barrels lack an observed peak bracketed on both sides. The 20 °C stress test and the T10/T11 same-harvest check test fallback. The 10 °C stress score moved from 0.094793 for V1 to 0.093988 for V2, while V0 scored 0.079952. [Held-out curves](../figures/v2/comparison/heldout_barrels.png) · [Residual plots](../../step_4/verified/residuals.png) · [T03 plot](../../step_4/verified/t03.png) · [RMSE, bias and support counts](../results/v2/comparison/barrel_metrics.csv)

## Observation table

The table joins one real Figure 3 reading per row to its source, barrel, day, assay and storage temperatures, inlet dose, and outlet gas. The model uses the Figure 2 trace on its own clock. The two marker days show how the gas input at the assay day was obtained. The gas flags track the quality of the graph read. The assay column records that standard error bars appear in the paper and their numeric values are unavailable in the audit. The trace tolerance is a graph read limit.

The V1 states, base efflux and `observed_minus_V1_nmol_kg_s` come from the outer held-out prediction for each row. Positive residuals mean V1 predicted too low. Use these columns to review the run. To fit Ridge, split by barrel first and build fresh base predictions within the training fold. The outcome and residual fields must stay out of the predictors. [Observation table](verified/primary_observations.csv) · [Cross-fit training lineage](../results/v2/cross_fitted_residual_inputs.csv) · [Gwanpua et al., Figs. 2–3](https://doi.org/10.1016/j.postharvbio.2017.10.002)

## Conditional outlet scenarios

I replayed all 19 distinct readings in T01, T04 and T09 under each barrel's low and high history. These are the Step 1B cases. T01 and T04 vary the day-zero gas knot. T09 varies the day-19 gas knot. Every model gets the same history in a given case. All model fits come from the five primary barrels. The eight combinations repeat the same 19 outcomes and remain separate from the primary score.

| Barrel | Readings | V0 MAE low / high | V1 MAE low / high | V2 MAE low / high | V2 changes in each case |
| --- | ---: | ---: | ---: | ---: | ---: |
| T01 | 7 | 0.249468 / 0.268391 | 0.196999 / 0.218507 | 0.196999 / 0.218507 | 0 of 7 |
| T04 | 5 | 0.055892 / 0.066082 | 0.043815 / 0.045005 | 0.043815 / 0.045005 | 0 of 5 |
| T09 | 7 | 0.053712 / 0.054132 | 0.035596 / 0.036088 | 0.034099 / 0.034582 | 6 of 7 |

T01 and T04 use an inlet category outside training, so the V2 values equal V1. T09 uses 5 °C and 10 µL/L. Each of those values appears in training, but their pair does not. The frozen support rule checks them apart, then checks base efflux and day as a pair. On T09, Ridge lowers MAE by 0.001497 and 0.001507 in the two cases. That yields a three-barrel macro gain of about 0.0005 over V1 in each of the eight combinations. The whole gain comes from T09 and the assay precision is unknown. This is a scenario result under the original support rule. T07 still lacks a complete outlet history. [Conditional predictions](verified/conditional_predictions.csv) · [Per-barrel results](verified/conditional_barrel_metrics.csv) · [All eight combinations](verified/conditional_macro_metrics.csv) · [Forcing checks](../../chamber_ethylene/README.md)

## How much does the cap matter?

I held the Ridge weights, scales and support rules fixed and changed only the prediction cap. A cap factor of 1.25 means a log shift no greater than ±log(1.25). This acts on one plus scaled efflux. The raw rate need not change by the same percent.

| Cap factor | Five-barrel MAE (nmol/kg/s) | Points changed |
| ---: | ---: | ---: |
| 1.00 | 0.171208 | 0 of 30 |
| 1.05 | 0.171892 | 16 of 30 |
| 1.10 | 0.172609 | 16 of 30 |
| 1.25, frozen setting | 0.172769 | 16 of 30 |
| 1.50 | 0.172769 | 16 of 30 |

None of the nonzero cap cases beat V1 or the intercept on the main score. The frozen cap and the wider cap give the same predictions. The largest observed absolute shift in the saved comparisons was 0.105940 on the log scale, below the frozen limit of 0.223144. All tested outputs were finite and nonnegative. Beyond support the model returns V1 exactly. These checks are for sensitivity. The frozen cap remains the basis for the reported V2 results. [Cap results by barrel and temperature check](verified/cap_sensitivity.csv)

## Three verification cycles

1. **Data and equations.** I checked the frozen inputs, source day, dose, temperature and unit for each observation. The eight-state parity check used the notebook's starting states and published rates. I reran the Step 2 audit, which checked score formulas for 1,614 development rows and 720 same-harvest rows. This rerun matched 186 V0/V1 rows in the core comparison and 304 Step 2 conditional rows, which repeat outcomes across input cases.
2. **Fit and leakage.** I rebuilt 31 V1 fits and verified 404 residual lineage rows. In each outer fold the test barrel stayed out of V1 and Ridge training. Each inner test barrel scored the candidate penalties and stayed out of their fits and feature scaling. Each training residual came from a V1 fit that excluded its own barrel. The audit rechecked the shifted log target and solved the weighted Ridge fit a second way. Shifting and reversing test responses in memory left every prediction and training result identical across all seven test folds. The cap, zero and fallback tests passed.
3. **Reproducibility and interpretation.** The rerun matched all 465 prediction rows, 85 barrel scores, 35 macro scores and both saved Step 3 plots. The leave-one-barrel and alternate-trace checks from Step 4 agree on the lack of a Ridge gain over V1. The new cap and forcing checks show how much the result can move under the stated scenarios. The audit checked the hashes of the protected source files and prior results. [Verification results](verified/verification.json) · [Step 4 audit details](../../step_4/README.md#three-checks-on-the-result)

## Scientific decision

V2 makes a bounded change to the reported efflux. It leaves the fruit states unchanged. The change does not establish a new biological process. The five ready barrels come from one harvest. The paper's rates were fit with data from that study, and the replay uses measured outlet gas during the test window. These limits rule out a claim of independent harvest transfer or prospective forecast skill. T10 and T11 were scored before this task and were kept out of training and model selection.

The next evidence to seek is the raw chamber logs, the raw jar assays, and replicated barrels across new harvests. Day-zero efflux and maturity measures would let us test whether a better starting state helps, while more assay days around the peak would test the shape error seen at 20 °C. Defer a more complex correction until a pattern recurs across independent barrels.

## Rerun from the project root

```powershell
$audit = Join-Path $env:USERPROFILE '.codex\.chatgpt-projects\g-p-69ca83933b508191876a75033a876a49\hass_audit_2026-11-08'
$env:OPENBLAS_NUM_THREADS = '1'
.\.venv\Scripts\python.exe 'model/Hass Avocado ML/step_3/brief_audit/complete_brief.py' --audit-dir $audit --run verified_repeat
```

Choose a fresh run name to keep the saved files. See the [Step 3 README](../README.md) for standalone V0 and V1 commands and the separate V2 training and scoring commands.
