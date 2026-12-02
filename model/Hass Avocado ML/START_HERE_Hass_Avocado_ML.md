# Start here: Hass Avocado ML

## Current workflow — Phase 4, 14 November 2026

Use the same main launcher, `D:\Connor's_Drive\Codex_Editing\model\Hass Avocado ML\Hass_Avocado_ML.py`. All new experiment code, inventories, models, figures and results are under `research_phase_4_2026_11_14`. The historical guide below remains intact.

From `D:\Connor's_Drive\Codex_Editing` in PowerShell:

```powershell
& .\.venv\Scripts\python.exe -B 'model/Hass Avocado ML/Hass_Avocado_ML.py' status
& .\.venv\Scripts\python.exe -B 'model/Hass Avocado ML/Hass_Avocado_ML.py' datasets
& .\.venv\Scripts\python.exe -B 'model/Hass Avocado ML/Hass_Avocado_ML.py' audit-data
& .\.venv\Scripts\python.exe -B 'model/Hass Avocado ML/Hass_Avocado_ML.py' models-current
& .\.venv\Scripts\python.exe -B 'model/Hass Avocado ML/Hass_Avocado_ML.py' results-current --run final
& .\.venv\Scripts\python.exe -B 'model/Hass Avocado ML/Hass_Avocado_ML.py' verify-current --run final
```

Run a new development evaluation with `evaluate-current --run NEW_NAME`. `train-synthetic --run NEW_NAME` is an explicit alias for the same complete real-only/copy/Gaussian/eligible-simulation comparison, not a command that trains on all exported files. Names cannot overwrite completed runs. Use `reproduce-baselines --run NEW_NAME` to execute the repaired Phase 3 workflow with outputs redirected into Phase 4. Use `freeze-current --name NEW_NAME` for a new full-development model freeze.

`external-predict --features FEATURES_JSON --manifest REVIEW_JSON --freeze FREEZE_NAME --model MODEL_ID --output NEW_FOLDER` reads accepted features without loading external targets. `external-score --predictions PREDICTIONS_JSON --targets TARGETS_CSV --manifest REVIEW_JSON --output NEW_FOLDER` scores those saved predictions separately. Exact tested fixture commands and the intake schema are in the Phase 4 README. A development fixture is not independent confirmation.

Dataset inventory: `research_phase_4_2026_11_14/data/dataset_inventory.csv`. Current inventory summary: `data/inventory_summary_v2.json`. Compatibility decisions: `data/compatibility.csv`. New synthetic training tables stay inside each Phase 4 result folder with parent IDs and weights. Frozen interfaces live under the new phase's named freeze folder. Existing WT tomato tables are not Hass training observations.

Development evaluation holds out real barrels or temperatures from the original study. A separate confirmation requires a compatible independent harvest that was not used or viewed for model selection. The original mechanism's published calibration also used this study; the grouped comparison remains development evidence. See `research_phase_4_2026_11_14/README.md` and `REPORT.md` for executed status, assumptions, gaps and actual results.

## Preserved earlier workflow

The main runnable file is **Hass_Avocado_ML.py**, beside this guide. The reusable model loader is **Hass_Avocado_Models.py**. These are new discovery interfaces to the original implementation. Existing imports, scientific descriptions, notebook cells, model files and result paths are preserved.

Use the existing project Python, from this folder:

```powershell
& "D:\Connor's_Drive\Codex_Editing\.venv\Scripts\python.exe" -B .\Hass_Avocado_ML.py
& "D:\Connor's_Drive\Codex_Editing\.venv\Scripts\python.exe" -B .\Hass_Avocado_ML.py list-models
```

Open **research_phase_2_2026_11_11/Named_Models/** for clearly named saved-model copies. Each filename says protocol/replay, which barrel was held out, the learner and normalization method. The copies are byte-identical to the original joblib files. They retain their original Python module dependencies; use the loader, rather than moving a joblib file to an unrelated folder.

The complete verified primary-run model index is **research_phase_2_2026_11_11/model_catalog.csv**. It includes the original paths and hashes for 1,745 fitted models. Forty real-only reference models have readable copies: absolute Linear, absolute Ridge, global-scale quadratic Ridge and shape-with-predicted-amplitude quadratic Ridge, each across both tasks and five holdouts. These are research fold models; no single deployable winner is implied. Later capacity/protocol refinements remain in their original directories and are not mixed into the primary catalog.

The actual learning code remains **direct_ml/multi_approach_augmentation/src/fit_models.py**; orchestration remains **src/workflow.py**. The original eight-state mechanism is **step_2/mechanism.py**, and its source notebook remains **../baseline/Model_Final.ipynb**.

To start a new grouped experiment explicitly:

```powershell
& "D:\Connor's_Drive\Codex_Editing\.venv\Scripts\python.exe" -B .\Hass_Avocado_ML.py train --phase A --run new_absolute_experiment
```

Choose a new run name. Full runs may be costly. Historical completed runs are immutable. The wrapper deliberately rejects existing names; the original workflow still supports its documented checkpoint recovery.

Prediction takes a JSON list of feature dictionaries with numeric values. Use an exact name printed by `list-models`:

```powershell
& "D:\Connor's_Drive\Codex_Editing\.venv\Scripts\python.exe" -B .\Hass_Avocado_ML.py predict --model "EXACT_CATALOG_NAME" --rows new_features.json --output new_predictions.json
```

Protocol features are `storage_day`, `temperature_C` and `inlet_numeric_uL_L`. Replay also requires `outlet_last_uL_L`; future measured gas must not be used to claim prospective forecasting. Predictions are nmol/kg/s. The command does not establish assay compatibility or external validity. Validate provenance and input support before scientific interpretation.

Read **research_phase_2_2026_11_11/RESEARCH_DECISIONS.md** for the independent methodological recommendation and **IMPLEMENTATION_PLAN.md** for the six-hour next build, gates, exact limitations and research handoff. The previous complete result is **direct_ml/multi_approach_augmentation/FINAL_REPORT.md**.
