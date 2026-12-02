# Start here: Hass Avocado ML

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
