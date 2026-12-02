# Hass avocado · Step 3 Ridge residual replay

V2 adds a small correction to the ethylene efflux reported by V1. The same eight-state solve supplies the base curve. The Ridge layer changes the reported value only. It leaves the fruit states and the chamber input alone.

## Where each model lives

| Model | Implementation | Standalone entry point |
| --- | --- | --- |
| V0, published rates | [Step 2 mechanism](../step_2/mechanism.py), using its published parameter vector | `evaluate_v2.py --model V0` |
| V1, one-rate refit | [Step 2 mechanism](../step_2/mechanism.py) and [Step 2 calibration](../step_2/calibration.py). Standalone replay uses the [saved Step 2 fits](../step_2/results/fit_attempts.json). | `evaluate_v2.py --model V1` |
| V2, Ridge residual | [hybrid_v2.py](hybrid_v2.py) applies the saved correction. [train_v2.py](train_v2.py) fits it. [prepare_data.py](prepare_data.py) joins the verified inputs. | `train_v2.py`, then `evaluate_v2.py --model V2` |

The [original Hass notebook](../../baseline/Model_Final.ipynb) is the equation reference. V2 imports the Step 2 solver and calibration. It reads the [Step 1B chamber histories](../chamber_ethylene/histories.csv) through the checked replay loader. All Step 3 runs save under this folder.

## What the comparison shows

| Test | V0 | V1 | V2 | Points where V2 changed V1 |
| --- | ---: | ---: | ---: | ---: |
| Leave one barrel out | 0.1657 | 0.1712 | 0.1728 | 16 of 30 |
| Hold out 10 °C | 0.0800 | 0.0948 | 0.0940 | 9 of 11 |
| Hold out 20 °C | 0.3271 | 0.3468 | 0.3468 | 0 of 12 |
| Locked T10 and T11, four start cases | 0.1563–0.1612 | 0.1421–0.1457 | 0.1421–0.1457 | 0 of 40 scored rows |

The score is macro mean absolute error in nmol/kg/s. Each barrel contributes one equal share. The intercept-only control scored 0.1705 in the main test. The zero correction gave the exact V1 values. The locked barrels use a lower flow and an inlet dose outside the training set. V2 fell back to V1 on both barrels under every start case. Those scores test fallback, while the five primary barrels test the learned correction. Keep V0 as the reference and V2 as an experiment. The Ridge layer raised error in the main held-out test.

The data come from one harvest. V1's model family and the other fixed rates come from Step 2 and the paper. This is a source-informed measured-input replay. Conditional development barrels stay outside the fit. T07 still lacks a full outlet curve, and T12 has no retained response. [Gwanpua et al.](https://doi.org/10.1016/j.postharvbio.2017.10.002)

## How training works

Each outer fold holds out a whole barrel. For the temperature checks it holds out both barrels at the test temperature. Inside the training fold, each residual uses a V1 prediction from a fit that left out that residual's barrel. The inner folds repeat that step while comparing three Ridge penalties. The program freezes the fitted rates, weights, and scenarios before it reads the Figure 8B responses.

The correction uses storage day and the log of one plus scaled V1 efflux. The scale is the median observed efflux from the current training set, with a floor of 0.001 nmol/kg/s. Feature means and spreads also come from training. The fit gives each barrel equal total weight and shrinks all three coefficients, including the intercept. The full fit chose the strongest penalty on the grid, 10.

The model caps the change at ±log(1.25) on the transformed scale and keeps efflux at or above zero. It can adjust a point when its day and base efflux fall inside the training feature cloud, its temperature is in range, and its inlet and flow appear in training. The inlet and flow serve as support checks. The outlet history drives the eight-state solve. These are working limits for this small study.

## Run from the project root

V0 and V1 can run on their own using the existing Step 2 files. V2 can run on its own after training. Use a new run name to keep the saved results.

~~~powershell
$audit = Join-Path $env:USERPROFILE '.codex\.chatgpt-projects\g-p-69ca83933b508191876a75033a876a49\hass_audit_2026-11-08'
$step = '.\model\Hass Avocado ML\step_3'
$env:OPENBLAS_NUM_THREADS = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'

# V0 only, with the published parameters.
.\.venv\Scripts\python.exe (Join-Path $step 'evaluate_v2.py') --audit-dir $audit --run v0_replay --model V0

# V1 only, with the saved Step 2 parameters for each split.
.\.venv\Scripts\python.exe (Join-Path $step 'evaluate_v2.py') --audit-dir $audit --run v1_replay --model V1

# Fit V2, then run it on its own or run the five-model comparison.
.\.venv\Scripts\python.exe (Join-Path $step 'train_v2.py') --audit-dir $audit --run v2_new
.\.venv\Scripts\python.exe (Join-Path $step 'evaluate_v2.py') --audit-dir $audit --run v2_new --model V2
.\.venv\Scripts\python.exe (Join-Path $step 'evaluate_v2.py') --audit-dir $audit --run v2_new --model all

# Verify the saved comparison.
.\.venv\Scripts\python.exe (Join-Path $step 'tests\test_v2.py') --audit-dir $audit --run v2_new
~~~

The [saved comparison](results/v2/comparison/macro_metrics.csv) includes barrel and macro scores. [Predictions](results/v2/comparison/predictions.csv) retain each original observation ID and the support flag. The [training lineage](results/v2/cross_fitted_residual_inputs.csv) names the barrels behind each residual. See the [whole-barrel plot](figures/v2/comparison/heldout_barrels.png) and the [locked plot](figures/v2/comparison/locked_barrels.png). The locked plot shows the low-low start case. Its V1 and V2 lines coincide.

The tests check the cap, nonnegative output, exact V1 fallback, and training lineage. I also changed a held-out response in memory and verified that its trained pipeline stayed identical. All three standalone runs reproduced their 93 rows from the shared comparison.

