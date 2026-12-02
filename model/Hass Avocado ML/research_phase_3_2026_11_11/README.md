# Hass avocado: Phase 3 temperature-transfer investigation

The experiments ran locally and all three verification gates passed. A capacity refit lowered average error, but did not improve transfer reliably. Keep the published mechanism as the research reference. No independent-harvest confirmation was obtained.

All new work is in `D:\Connor's_Drive\Codex_Editing\model\Hass Avocado ML\research_phase_3_2026_11_11`. The 8,842 protected pre-existing files remain unchanged. Nothing here replaces V0, V1, V2 or the tomato model.

## Start with these files

| File | Purpose |
|---|---|
| [FINDINGS.md](FINDINGS.md) | Scientific conclusions, comparisons and next experiment |
| [results/final/SUMMARY_TABLES.md](results/final/SUMMARY_TABLES.md) | Physical-unit errors, including matched initialization cohorts and temperature holdouts |
| [figures/final/CAPTIONS.md](figures/final/CAPTIONS.md) | Five figures with explanations |
| [audits/VERIFICATION_REPORTS.md](audits/VERIFICATION_REPORTS.md) | Three review cycles and executable evidence |
| [data/source_audit.md](data/source_audit.md) | Eaks 1978 compatibility review |
| [data/source_inventory_v1.csv](data/source_inventory_v1.csv) | Source leads, eligibility and missing metadata |
| [data/handoff_manifest.json](data/handoff_manifest.json) | Verified Google Sheets integration and local handoff |
| [frozen/manifest.json](frozen/manifest.json) | Eighteen hashed research interfaces, training IDs, parameters and software versions |
| [frozen/parameter_index.csv](frozen/parameter_index.csv) | Short index of fitted settings and model paths |
| [frozen/external_evaluation_spec.json](frozen/external_evaluation_spec.json) | Prospective eligibility and evaluation rules; no confirmation result |

## What was fitted and evaluated

Thirty original Figure 3 means from T02, T03, T05, T06 and T08 comprise the primary development population. They are five barrels from one harvest, not thirty independent fruit experiments. Storage and assay temperatures are 5, 10 or 20 °C. Each outer split holds out either one entire barrel or all barrels at one temperature. Calibration, preprocessing, tuning and augmentation are repeated within training data; inner validation also separates barrels.

Task A uses protocol inputs and nominal inlet ethylene as a declared exposure proxy. Task B supplies the full verified chamber history and is retrospective measured-input replay. Task C updates one bounded scale from the first two days; a separately declared four-day analysis uses a different eligible cohort. Neither initialization analysis estimates multiple biological states.

M0 is the published eight-state mechanism. M1 refits only its production capacity. M2 shrinks that capacity toward M0 and permits an unchanged fallback. M3 bounds a small Ridge residual to ±25% of M0 and also permits an unchanged fallback. N0 predicts absolute emission with compact Ridge; N1 adds reversible global training-only scaling; N2 learns shape and independently predicts amplitude. S0 uses real data, S1 uses weighted unchanged copies, and S2 uses the inherited Gaussian method with an assumed 5% noise fraction. Synthetic descendants never enter evaluation.

The optional support policy keeps M0 outside the correction's training-temperature interval. It is explicitly a post-preliminary amendment, not a prospectively validated improvement. Neural networks and further synthetic expansion were deferred.

## Implementation and dependencies

New source files are in `src/`. `phase3_methods.py` defines the corrections, while `run_phase3.py` performs grouped fitting. `predict_frozen.py` loads frozen research models. `external_contract_v3.py` checks numerical handoffs; candidate source metadata are rejected as observations.

The verified mechanism is reused read-only from `..\step_2\mechanism.py`; the original notebook is `..\..\baseline\Model_Final.ipynb`. V1 remains in `..\step_2\calibration.py`; V2 remains in `..\step_3\hybrid_v2.py`, with independent training/evaluation scripts there. The existing `..\START_HERE_Hass_Avocado_ML.md` and launcher remain unchanged. Phase 3 imports the existing compact-learning and Gaussian-adapter functions rather than duplicating their implementations. The frozen input audit remains in the original user-specific `.codex\.chatgpt-projects` location recorded in the manifests. This is reproducible in this setup; moving it to another computer requires those read-only inputs and packages too.

Execution used project `.venv` Python 3.12.14 plus the existing isolated `direct_ml\.deps` package directory. No global Python, trust or publisher settings were changed. Exact numpy/scipy/scikit-learn/joblib versions and dependency paths are in `frozen/manifest.json` and execution logs. Only load these locally created, hash-verified joblib files.

## Exact commands

Run these from `D:\Connor's_Drive\Codex_Editing` in PowerShell. These commands verify saved work and exercise the prediction interface without retraining:

```powershell
& .\.venv\Scripts\python.exe -B 'model/Hass Avocado ML/research_phase_3_2026_11_11/src/verify_results.py' --run final
& .\.venv\Scripts\python.exe -B 'model/Hass Avocado ML/research_phase_3_2026_11_11/src/verify_frozen.py'
& .\.venv\Scripts\python.exe -B 'model/Hass Avocado ML/research_phase_3_2026_11_11/src/external_contract_v3.py' --self-test
```

For an independent experiment rerun, choose an unused result name. Existing scientific tables and model folders refuse replacement:

```powershell
& .\.venv\Scripts\python.exe -B 'model/Hass Avocado ML/research_phase_3_2026_11_11/src/run_phase3.py' --run independent_repeat --final
& .\.venv\Scripts\python.exe -B 'model/Hass Avocado ML/research_phase_3_2026_11_11/src/verify_results.py' --run independent_repeat
& .\.venv\Scripts\python.exe -B 'model/Hass Avocado ML/research_phase_3_2026_11_11/src/support_policy.py' --source independent_repeat --run independent_repeat_policies
& .\.venv\Scripts\python.exe -B 'model/Hass Avocado ML/research_phase_3_2026_11_11/src/make_figures.py' --run independent_repeat
```

The first baseline reproduction and immutable protocol freeze are already recorded in `audits/baseline_reproduction.json` and `audits/protocol.json`. Do not overwrite or reset those to rerun a later experiment. `validate_methods.py` repeats the method-level leakage tests; `diagnose_failures.py --run final` writes a new diagnostics folder if absent. Exact commands and timestamps for completed stages appear in their JSON logs.

For a frozen prediction, the included example contains protocol metadata and query times, with no outcome targets:

```powershell
& .\.venv\Scripts\python.exe -B 'model/Hass Avocado ML/research_phase_3_2026_11_11/src/predict_frozen.py' --input 'model/Hass Avocado ML/research_phase_3_2026_11_11/data/example_protocol_request.json' --output 'model/Hass Avocado ML/research_phase_3_2026_11_11/results/example_prediction_new.json'
```

Choose a new output filename on later runs. The tested example response is `results/example_protocol_response.json`. Select `M1`, `M2`, `M3`, `N0`, `N1`, `N2`, `M2_supported` or `M3_supported` through the request's `model` field; M0 is the default. For replay, add the same explicitly measured, chronologically ordered `chamber_days`, `chamber_ethylene_uL_L` and `chamber_unit: "uL/L"` to every row of a group. For initialization, use `task: "initialized"`, a frozen `window_days` of 2 or 4, and a separate `prefix` containing original IDs and native-unit `emission_nmol_kg_s`. Future query rows must contain no emissions. The verifier tests these channels and malformed inputs.

Constant storage temperature must equal assay temperature, and the clock must be mapped to `Days in storage`. Time windows are ≤25 days at 5 °C, ≤14 at 10 °C and ≤8 at 20 °C. Intermediate temperatures are unvalidated interpolation queries, even though the interface permits them. Outside 5–20 °C, a query requires an explicit exploratory flag; it does not become validated by running successfully. Variable-temperature schedules require a separately verified state-continuous adapter.

## Data access and future handoff

`data/primary_observations.csv` retains original observation identifiers and values. `results/final/predictions.csv` stores all 5,124 scored records, with task, fold, model and synthetic-method labels; filter these columns before aggregation. `macro.csv` has 252 metric rows. `models/final/` has 336 outer configurations, including fixed mechanisms and copy controls, not 336 independent experiments. `generation_manifests.json` records parent IDs, seeds and weights. `initialization.json` records eligible and excluded prefix analyses.

The inventory's Google Sheets tab was read back and visually checked; its original five tabs were preserved. No separate Work chat was contacted, and Work was not assumed to access this drive. Submit future measurements as a versioned numerical CSV plus provenance JSON following `data/accepted_data_schema.json`. The source inventory is not that numerical dataset. The contract produces a review result, never silently adds candidate rows or trains on them. No accepted new external numerical rows or confirmation scores exist.

This folder is an internal research investigation. It contains no competition submission material. Actual execution timing is recorded in `EXECUTION_SUMMARY.json`; the six-hour budget was a planning target, not time to fill by waiting.
