# Hass avocado: absolute, normalized and mechanistic-assisted learning

Read [FINAL_REPORT.md](FINAL_REPORT.md) for the complete result, including the later controlled refinements. [REPORT.md](REPORT.md) preserves the earlier core-results checkpoint. The complete original benchmark is **`results/verified/`**; the corrected capacity refinement is **`results/capacity_verified/`**. Nothing outside this new experiment folder was edited.

## What the pipeline does

The loader verifies the frozen Hass audit and chamber-history hashes, then returns the original observations with their source IDs, physical units, storage days and treatment labels. Each outer fit holds out one entire barrel. Its inner fits hold out another training barrel. Preprocessing, normalization, augmentation and model selection use those training partitions alone. The final score always uses the unchanged real held-out observations in nmol/kg/s.

- **A, absolute:** predict the emission rate directly. Protocol prediction uses time, temperature and nominal inlet dose. Measured-input replay adds the last available outlet reading; it is not prospective forecasting.
- **B1, global:** divide all training responses by one training-only scale and reverse that division at prediction. This is an algebraic control for Ridge, not a separate shape learner.
- **B2, shape and scale:** divide training curves by their own observed-window maximum or arithmetic mean. Fit the relative response and predict a positive scale from permitted protocol inputs. Mean, median and regularized log-scale baselines are compared. Prediction never requests a held-out maximum, mean or future curve.
- **B3, thermal shape:** use the published climacteric activation energy, 59 kJ/mol, to express elapsed time relative to 20 °C. This is a process-based time proxy, not a claim that every ripening process has one activation energy.
- **C, mechanistic assistance:** reuse the verified eight-state solver for four local parameter scenarios and a causal V0 feature. The solver, biological equations and published reference parameters remain unchanged.

The source windows in the cool barrels do not establish full biological peaks. Their training scales are called *observed-window scales*. The workflow never aligns test curves using their actual peak day or response-dependent duration.

Gaussian noise, amplitude changes, eligible timing changes and unchanged copies all keep parent links. Synthetic rows share their parent's total fitting weight. The tested synthetic fractions are 50% and 10%; they do not multiply the number of independent experimental groups. Timing is restricted to supported warm protocol curves and the original observation window. It is rejected for measured-input replay.

The separate Eaks comparison uses its own audited records, cold-storage predictors and native µL/kg/h scores. It is not pooled with Gwanpua. It holds out pooled condition curves, not independent harvests. The shared numerical learner uses an explicit internal unit conversion; native-unit reconstruction and fitting invariance were tested. Mechanistic and timing augmentation are excluded there.

## Files

| File or folder | Purpose |
|---|---|
| `src/common.py` | Frozen inputs, paths, source protection and shared augmentation interface |
| `src/fit_models.py` | One small fitted-model class and readable fitting/normalization functions |
| `src/workflow.py` | Grouped tuning, training, checkpoints and common physical-unit evaluation |
| `src/stability.py` | Five fixed noise seeds and whole-temperature holdouts |
| `src/eaks_study.py`, `src/eaks_comparison.py` | Separate source adapter and condition-curve comparison |
| `src/diagnostics.py` | Amplitude, sampled-peak, simulator-fidelity and influence checks; six concise figures |
| `tests/` | Source/split checks, hidden-target tests, saved-result verification and copy-equivalence proof |
| `data/source_inventory.json` | All 140 existing Hass records, source scope and eligibility |
| `data/*Guide.txt`, `data/*Mechanistic_ML.txt`, `data/*Model.txt` | PDF text extracts used for source review; not numerical model inputs |
| `audits/` | Three formal cycles, exact source locks, development fixes and protected-file hashes |
| `results/verified/` | Current predictions, macro/per-barrel metrics, 500 training manifests and exact code snapshot |
| `models/verified/` | 1,745 outer-fold fitted models |
| `results/eaks_separate/` | Separate native-unit results and verification for 455 fitted condition models |
| `results/stability/` | 294 seed/stress fits, predictions, selected settings and scores |
| `figures/verified/`, `figures/eaks_separate/`, `figures/stability/` | Current plots and interpretation captions |

`absolute_A`, `initial_B` and `simulation_C` record the staged development benchmarks. `verified_final` records the first full scientific run; `verified` repeats it after a plot-layout correction and an explicit unsupported-replay guard. Its prediction and metric files are checked against that earlier run. `initial_A_failed_json` and `initial_A` retain the export/support-flag issues described in `audits/development_fixes.json`; they are not the current benchmark.

The WT source remains at `D:\Connor's_Drive\Codex_Editing\WT_synthetic_data\Gaussian_Noise_WT.ipynb`. The shared four-line numerical function is reused from `direct_ml/synthetic_augmentation/refinement_20261111/gaussian_kernel.py`. The original mechanism remains in `model/baseline/Model_Final.ipynb`, with verified reusable functions in `model/Hass Avocado ML/step_2/mechanism.py`.

## Run locally

Use the existing `.venv` interpreter. `common.py` adds the already installed Hass `.deps` packages to the search path. No installation, Jupyter server or trust-setting change is required.

The executed environment uses Python 3.12. Select this project's `.venv` interpreter when using VS Code's Run button. `requirements.txt` records the package versions used in this investigation; the run metadata records them as well.

```powershell
Set-Location -LiteralPath "D:\Connor's_Drive\Codex_Editing"
$experiment = "model/Hass Avocado ML/direct_ml/multi_approach_augmentation"

# Inspect existing completed results without retraining the benchmark.
& .\.venv\Scripts\python.exe "$experiment/tests/verify_saved.py" --run verified
& .\.venv\Scripts\python.exe "$experiment/tests/verify_eaks.py" --run eaks_separate

# Recheck all three gates, in order, before another full run.
& .\.venv\Scripts\python.exe "$experiment/tests/validate.py" --cycle 1
& .\.venv\Scripts\python.exe "$experiment/tests/validate.py" --cycle 2
& .\.venv\Scripts\python.exe "$experiment/tests/validate.py" --cycle 3

# Choose an unused run name. Completed runs cannot be overwritten.
& .\.venv\Scripts\python.exe "$experiment/src/workflow.py" --phase final --run repeat_1
& .\.venv\Scripts\python.exe "$experiment/tests/verify_saved.py" --run repeat_1
& .\.venv\Scripts\python.exe "$experiment/src/diagnostics.py" --run repeat_1
```

The default frozen audit is `C:\Users\cslha\.codex\.chatgpt-projects\g-p-69ca83933b508191876a75033a876a49\hass_audit_2026-11-08`. `workflow.py` and the audit scripts accept `--audit-dir` if that verified directory is located elsewhere. Missing measurements must not be replaced by invented values.

For a new complete development sequence, use `workflow.py --phase A`, then `--phase B`, then `--phase C`, each with a fresh run name. The preserved staged runs are what cycle 3 checks. The canonical final run covers the complete configured experiment, including the later controls.

Additional checks are runnable with:

```powershell
& .\.venv\Scripts\python.exe "$experiment/tests/copy_equivalence.py"
& .\.venv\Scripts\python.exe "$experiment/src/stability.py" --run stability_repeat
& .\.venv\Scripts\python.exe "$experiment/src/eaks_comparison.py" --run eaks_repeat
& .\.venv\Scripts\python.exe "$experiment/tests/verify_eaks.py" --run eaks_repeat
```

Incomplete primary runs checkpoint after each task/barrel fold. Reusing the same run name resumes only when the saved code/input hashes match. A completed run refuses further writes. Each complete primary run saves an exact source-code snapshot for review.

## Access data in Python

The generator returns an in-memory list of row dictionaries and its sample weights. Use `training_rows + synthetic_data` with these weights, in that order. There is no need to reload a synthetic CSV to train a model:

```python
import sys
from pathlib import Path

experiment = Path(r"D:\Connor's_Drive\Codex_Editing\model\Hass Avocado ML\direct_ml\multi_approach_augmentation")
sys.path.insert(0, str(experiment / "src"))
from common import load_data, without, generate

real_data = load_data()[0]
training_rows, held_out_rows = without(real_data, ("T03",))
synthetic_data, sample_weights = generate(training_rows, "replay", "Gaussian 5% x8")
rows_for_training = training_rows + synthetic_data
# synthetic_data[0] accesses one generated row; the parent ID and original value remain attached.
```

To reopen a fitted model, read its exact `model_path` from the matching run's `tuning.json`, then use `joblib.load(model_path)` after importing `common`. `model.predict(rows)[0]` returns nonnegative rates; the fourth returned array retains raw predictions. A test row needs predictors, not a target value. Shape models also expose `model.components(rows)` for relative prediction and predicted scale.

The primary score is **`macro_mae`**, not the separate pooled `mae` column. Use the task and role columns before comparing rows. `diagnostics.csv` labels oracle-scale and unit-maximum shape scores as retrospective diagnostics; they must not replace physical-unit test errors or feed training. Eaks scores remain in their separate native-unit table.

## Later controlled refinements

These experiments import the frozen common learner; their code lives in `src/research/` and does not replace the core implementation.

| Code | Completed results | Question |
|---|---|---|
| `refine_amplitude.py`, `amplitude_models.py` | `amplitude_refinement` | Does a broader, inner-selected amplitude rule help? |
| `refine_loss.py` | `loss_refinement` | Does cancelling squared scale in the training loss help shape learning? |
| `refine_time.py`, `time_models.py` | `time_refinement` | Do thermal time or treatment-by-time terms help absolute prediction? |
| `dose_stress.py` | `dose_stress` | What happens when every barrel at one inlet dose is absent from training? |
| `refine_capacity.py`, `capacity_models.py` | `capacity_verified` | Does refitting only capacity inside each training split help the mechanism or ML? |
| `check_simple_seeds.py` | `simple_seed_checks` | Do the strongest simple families' noise gains survive the same five seeds? |
| `final_diagnostics.py` | `final_diagnostics` | Check reading bounds, all-family duplicate controls and whole-temperature mechanism transfer |
| `check_capacity_numerics.py` | `capacity_numerical_checks` | Inspect the training objective and compare LSODA with Radau using the same eight equations |
| `extend_protocol.py`, `protocol_models.py` | `protocol_verified` | Use the extra 25 real means for protocol-only training, with categorical air controls |
| `complete_protocol_matrix.py` | `full_protocol_verified` | Complete the four added barrel tests while keeping the 30- and 55-observation scores separate |
| `verify_*.py` | Each run's `verification.json` | Independently reopen models, reproduce metrics and challenge hidden-target separation |

The first capacity execution, `capacity_refinement`, failed while exporting reference rows. It contains a development checkpoint, not a complete scientific result. The corrected execution uses the shared row formatter and was run afresh as `capacity_verified`.

This command rechecks all completed model experiments, including the supplementary hidden-target refits:

```powershell
& .\.venv\Scripts\python.exe "$experiment/src/research/verify_all.py"
& .\.venv\Scripts\python.exe "$experiment/src/research/complete_protocol_matrix.py" --verify-only
```

To repeat a fitting experiment, pass a fresh name rather than overwriting its completed output:

```powershell
& .\.venv\Scripts\python.exe "$experiment/src/research/refine_amplitude.py" --run amplitude_repeat
& .\.venv\Scripts\python.exe "$experiment/src/research/verify_amplitude.py" --run amplitude_repeat --refit-check
& .\.venv\Scripts\python.exe "$experiment/src/research/refine_capacity.py" --run capacity_repeat
& .\.venv\Scripts\python.exe "$experiment/src/research/verify_capacity.py" --run capacity_repeat --refit-check
& .\.venv\Scripts\python.exe "$experiment/src/research/extend_protocol.py" --run protocol_repeat
& .\.venv\Scripts\python.exe "$experiment/src/research/verify_protocol.py" --run protocol_repeat --refit-check
& .\.venv\Scripts\python.exe "$experiment/src/research/complete_protocol_matrix.py" --primary-run protocol_repeat --run matrix_repeat
```

For supplementary saved classes, also add `experiment / "src/research"` to Python's search path before `joblib.load`. Their exact paths and hashes are in the corresponding `tuning.json`. The capacity wrapper computes its mechanistic feature from permitted gas prefixes; it requires verified chamber history and is a replay model. It does not infer future exposure.

The one-time diagnostic scripts refuse to overwrite their existing output directories. Their saved tables and checks remain available without rerunning them. Current code snapshots and source hashes are under `audits/final_source_snapshot/` and `audits/final_verification.json`.

`protocol_extension` is the earlier categorical-data execution; `protocol_verified` repeats it under the final source registry. The first `full_protocol_matrix` execution failed while combining CSV strings with native numeric rows. The corrected `full_protocol_verified` run rebuilds predictions through the common formatter, checks them against the reused saved values, and passes its independent verification. These earlier folders remain development evidence.
