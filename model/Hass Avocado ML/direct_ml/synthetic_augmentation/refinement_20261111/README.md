# WT simplification and Hass augmentation

The completed local comparison is in `results/verified/`. Read `REPORT.md` for results and limits, and `results/verified/verification.json` for the saved-result checks.

The original WT notebook is still at `D:\Connor's_Drive\Codex_Editing\WT_synthetic_data\Gaussian_Noise_WT.ipynb`. Its hash is pinned by an earlier Hass experiment. The refined working notebook is **`wt/Gaussian_Noise_WT.ipynb` in this folder**. Open that copy to use the revised generator. Its text, plots, observations and table values match the original. Running it exposes `synthetic_data`, a dictionary of four DataFrames totaling 54,000 rows. For example, `synthetic_data['synthetic_data_18']` accesses dataset 18. Exports stay beside this working copy.

## Files

- `gaussian_kernel.py`: the four-line Gaussian calculation, also embedded in the working notebook so its numerical function stays local. The verified source-data files remain required.
- `adapter.py`: Hass parent links, native units, bounded curve transformations and per-parent weights. Reuses the verified eight-state simulation for the optional mechanistic cases.
- `experiment.py`: connects this adapter to the existing grouped training/tuning and plotting functions without editing their source files. Adds prespecified 10% synthetic-weight comparisons.
- `validate_refinement.py`: three audits before full training.
- `checks/verify_results.py`: independently checks saved scores, models, manifests, historical parity and protected text after training.
- `source_copy/`: unchanged WT source, supplied reference functions and the before-file hashes.
- `source_provenance.json`: paths and hashes for the WT copies, shared calculation and supplied papers.
- `audit_1.md`, `audit_2.md`, `audit_3.md`, `gates.json`: passed checks and locked training-code/input hashes.
- `results/verified/`: 600 fitted models, predictions, metrics, seven figures, data/split manifests, source inventory and execution records. This refinement does not replace any earlier run.

The generation function returns ordinary row dictionaries. After importing `experiment`, call `generate_arm(training_rows, 'replay', 'Gaussian 5% x8')`. Pass only real rows from the current training split. This reuses the method, not WT tomato measurements. Timing/combined transformations are available for protocol prediction only, with additional eligibility checks.

## Reproduce locally

Run these commands in PowerShell. Dependencies already exist in the project's `.venv` and the Hass direct-ML `.deps` folder. No installation or trust-setting change is needed.

```powershell
Set-Location -LiteralPath "D:\Connor's_Drive\Codex_Editing"
$refinement = "model/Hass Avocado ML/direct_ml/synthetic_augmentation/refinement_20261111"
$audit = "C:\Users\cslha\.codex\.chatgpt-projects\g-p-69ca83933b508191876a75033a876a49\hass_audit_2026-11-08"

# Check the existing completed results without a full training run.
& .\.venv\Scripts\python.exe "$refinement/checks/verify_results.py" --audit-dir $audit --run verified

# For a new complete experiment, pass all three audits first.
& .\.venv\Scripts\python.exe "$refinement/validate_refinement.py" --audit-dir $audit
& .\.venv\Scripts\python.exe "$refinement/experiment.py" --audit-dir $audit --run repeat_1
& .\.venv\Scripts\python.exe "$refinement/checks/verify_results.py" --audit-dir $audit --run repeat_1
```

Choose a new run name for each new experiment; the runner refuses to overwrite an existing folder. Re-run the three audits if training code, inputs or the working notebook change. The frozen audit directory above must be present; its missing measurements must not be replaced with invented values.

The primary metric is `macro_mae` in `metrics/macro.csv`, which gives each barrel equal weight. The separate `mae` column pools individual rows and is not the primary comparison. `metrics/per_barrel.csv` supplies each barrel's errors. Training scores retain both the outer fold and barrel because training rows appear in more than one fold. `metrics/rise_peaks.csv` limits biological peak comparisons to the supported warm series.

The generated Hass tables contain 17,760 outer-training rows across arms and folds, including repeated controls and copies of the same parents. They do not increase the number of independent barrels. `data/parent_manifest.csv` records counts, weights, parents' training groups and generated-table hashes for all 550 outer/inner training partitions.
