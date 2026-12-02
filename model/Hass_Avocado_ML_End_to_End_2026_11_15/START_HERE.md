# START HERE: Hass avocado end-to-end research pipeline (Phase 5, 15 Nov 2026)

## What this project is

A single, reproducible workflow for the question:

> Can machine learning, alone or as a correction to the published Gwanpua, Qian & East (2018) eight-state
> mechanism, predict **real, held-out** Hass ethylene-efflux measurements better than the mechanism itself,
> and does training-only synthetic data help?

The project sits **beside** the historical project. It reads the historical code, data and saved results;
it never writes into them.

```text
model\
├── Hass Avocado ML\                          historical project (READ-ONLY reference)
│   └── research_phase_4_2026_11_14\          verified Phase 4 implementation this pipeline executes
└── Hass_Avocado_ML_End_to_End_2026_11_15\    THIS project. All new outputs go here
```

## Current scientific status (latest complete full run: `results/LATEST_RUN.json`)

| Evidence level | Status |
|---|---|
| Grouped development evaluation (5 barrels, 3 temperatures, one harvest) | **Re-executed; computationally identical to Phase 4** (438 metric rows, 9,080 predictions, max difference 0) |
| Leakage, lineage and target-poisoning tests | **Completed**: pre-training target poisoning with data loaders and file reads blocked, plus refits in fresh processes that never load the full dataset |
| Sensitivity analyses (Gaussian seeds, strictly causal replay) | **Completed** |
| Fair fold-refit mechanistic baselines, paired inference with equivalence margins | **Completed** (robustness stage; see `research/ml_principles_applied.md`) |
| Barrel-level Bayesian early-data updating (≥2 early points) | **Completed**: the one change with a consistent held-out benefit |
| Paper's own Fig. 8 validation series, replayed with its digitized measured chamber gas | **Completed**: the mechanism reproduces the paper's simulated curve (exploratory; outcomes previously viewed) |
| Exploratory same-harvest transfer (qualified B rows, previously viewed) | **Exploratory only**. Not confirmation |
| External prediction/scoring interface (fixture on development data) | **Passed**: 24 model×task combinations per freeze, 31 invalid-input cases rejected. This is a *software* test only |
| Independent-harvest confirmation | **BLOCKED**: no accepted, untouched, compatible Hass dataset exists (`data/external_candidates/`) |

Main finding: **no tested correction beat the published mechanism (M0) on same-harvest grouped holdouts.**
M0's parameters were estimated from these same barrels, so M0 is an in-sample reference, and its accuracy on
a new harvest is untested. The other models compare as follows:

* **M1 (capacity refit):** its average error is within the 0.012 nmol/kg/s digitization tolerance of M0's,
  and its bias is more negative.
* **M2–M4 (Ridge learners):** worse than M0.
* **Copies:** neutral.
* **Gaussian noise:** draw noise; its sign changes between seeds.
* **Mechanistic synthetic rows:** help Ridge relative to its own real-only fit, but leave it behind M0.
* **Replay task:** gains depend on the gas reading taken on the assay day itself, so replay is
  retrospective reconstruction, not forecasting.

See the latest `results/<RUN_ID>/report/REPORT.md` for the numbers.

## Environment (already set up, nothing to install)

* Interpreter: `D:\Connor's_Drive\Codex_Editing\.venv\Scripts\python.exe`. This is Python 3.12.14 with
  numpy 2.2.6, scipy 1.15.3 and matplotlib 3.10.3.
* scikit-learn 1.7.2, joblib 1.5.2 and threadpoolctl 3.6.0 load automatically from
  `Hass Avocado ML\direct_ml\.deps`. The frozen models need exactly those versions, so do not upgrade them.
* The verified data loader also reads the original audit folder
  `C:\Users\cslha\.codex\.chatgpt-projects\...\hass_audit_2026-11-08` (read-only).
* Always use `-B`, which stops Python writing `__pycache__` into the protected folders.

In VS Code, open **`Hass_End_to_End.code-workspace`**. Folder 1 is this project; folders 2–4 are read-only
references. Ctrl+Shift+B runs the full pipeline. *Terminal → Run Task* lists every command (`Hass: ...`).
The Run and Debug panel has debug configurations.

## Run everything (one command)

From this folder in PowerShell:

```powershell
& ..\..\.venv\Scripts\python.exe -B run_pipeline.py run --profile grouped-development
```

This takes about 10 minutes (the robustness stage refits the mechanism inside every fold, in parallel). It creates `results\<UTC-timestamp>_grouped-development\` and runs these stages:

`preflight → data → splits → train → evaluate → verify → freeze → sensitivity → robustness → updating → transfer → external → figures → report → integrity`

Every stage checks that the stages it depends on have passed. If a gate fails, the run stops with
`STOPPED by a scientific/integrity gate: ...` (exit code 2) and keeps every earlier output. An interrupted
stage is recorded as `interrupted`. `results\LATEST_RUN.json` is updated only when a full run passes every
stage under a single code version. `audit` writes to its own `<timestamp>_audit` folder.

## Run a single stage, or recover

```powershell
& ..\..\.venv\Scripts\python.exe -B run_pipeline.py status                      # runs, stages, blockers
& ..\..\.venv\Scripts\python.exe -B run_pipeline.py audit                       # integrity + data registry only
& ..\..\.venv\Scripts\python.exe -B run_pipeline.py run --profile smoke         # 1-minute software check
& ..\..\.venv\Scripts\python.exe -B run_pipeline.py run --resume RUN_ID         # reuse passed stages whose outputs are intact
& ..\..\.venv\Scripts\python.exe -B run_pipeline.py verify --run RUN_ID         # re-run leakage tests
& ..\..\.venv\Scripts\python.exe -B run_pipeline.py report --run RUN_ID         # re-make figures + report
& ..\..\.venv\Scripts\python.exe -B run_pipeline.py test                        # automated tests
& ..\..\.venv\Scripts\python.exe -B run_pipeline.py rebaseline --reason "..."  # accept a deliberate protected-file change
& ..\..\.venv\Scripts\python.exe -B run_pipeline.py ml-benchmark --run-id NEW_ID   # exhaustive ML benchmark (~1 h, round 2 settings)
& ..\..\.venv\Scripts\python.exe -B run_pipeline.py ml-benchmark --run-id round2_20261117 --analyze-only
& ..\..\.venv\Scripts\python.exe -B run_pipeline.py eaks-5c-test                 # untouched Eaks 5 C test (refuses to overwrite)
& ..\..\.venv\Scripts\python.exe -B run_pipeline.py ml-followup                  # luck checks + follow-up applications (~5 min)
& ..\..\.venv\Scripts\python.exe -B run_pipeline.py research-dev                 # storage-aware opponent, declared selection, intervals (~10 min)
& ..\..\.venv\Scripts\python.exe -B run_pipeline.py research-external            # declared external test on 5 independent studies
```

`--resume` reuses a stage only if it passed under the identical code/configuration fingerprint AND every file it
wrote still matches its saved hash. Once one stage is redone, every later stage is redone too. Preflight and the protected-file integrity check always rerun.
Finished training folds are checkpointed (`checkpoints/`).

## Inspect results

`results\<RUN_ID>\`:

| Folder | Contents |
|---|---|
| `report\REPORT.md` | The scientific report: question, data, methods, results, limitations, conclusions |
| `figures\` | Figures 1–10 (PNG, 200 dpi) and `figure_index.json` with captions |
| `metrics\` | `metrics.csv` (all model×arm×task×scope), `per_barrel.csv`, `headline.json`, `tables\01…14_*.csv` (12 = exploratory transfer, 13 = Gaussian seeds, 14 = strictly causal replay, 15-17 = fold-refit baselines and paired inference, 18 = 20 Gaussian draws, 19 = share curve and wrong simulator, 20 = paper Fig. 8 replay) |
| `predictions\` | `predictions.csv`: every held-out real observation, its prediction, model, arm, task and barrel |
| `synthetic\` | `training_rows.csv.gz` (full lineage of every training-matrix row), `generation_summary.csv` |
| `models\` | `outer\*.joblib` (632 fold models), `outer_models.json` (hashes, fitted settings), `frozen\` (16 full-development models + manifest) |
| `splits\` | Outer and inner grouped partitions |
| `audits\` | Preflight, data registry, Phase 4 reconciliation, verification, external fixture, protected-file before/after |
| `logs\` | One log per stage |
| `pipeline_state.json` | Stage status, timings, code fingerprint and command history |

Earlier saved Phase 4 results stay at `..\Hass Avocado ML\research_phase_4_2026_11_14\results\final\`.

## External prediction and scoring (for a genuinely new dataset)

1. Put the candidate in `data\external_candidates\<name>\`. Move it through
   Candidate → source review → numerical review → experimental compatibility → accepted role.
2. Write a **features JSON** containing no target columns. Each row needs `observation_id, study_id,
   harvest_id, group_id, cultivar, source_url, barrel, storage_day, temperature_C, assay_temperature_C,
   inlet_numeric_uL_L, time_origin` (`"Days in storage"`). Replay rows also need `chamber_days,
   chamber_ethylene_uL_L, chamber_unit` (`"uL/L"`).
3. Write a **review manifest JSON**. It needs: `role` (`untouched_confirmation` /
   `exploratory_external`), `status`, the four review attestations, `reviewer_decision`, `source_kind`,
   `task`, `features_sha256`, `targets_sha256`, `outcomes_previously_viewed`,
   `independent_harvest_verified` and `first_target_access_utc`. For confirmation, that time must be
   after the freeze.
4. Predict. The target file is never opened. The receipt is hashed and set read-only:
   ```powershell
   & ..\..\.venv\Scripts\python.exe -B run_pipeline.py external-predict --features F.json --manifest R.json --model M0 --models-from phase4 --receipt-id my_receipt
   ```
5. Score separately, against the reviewed target CSV (`observation_id, study_id, harvest_id, group_id,
   storage_day, target, unit, data_origin=measured_real`):
   ```powershell
   & ..\..\.venv\Scripts\python.exe -B run_pipeline.py external-score --prediction-receipt my_receipt --targets T.csv
   ```
   Outputs go to `results\external\predictions\` and `results\external\scores\`. Both are read-only once written,
   and receipt ids must be plain folder names. Interface rejections exit with code 3 and a one-line reason.
   `--models-from RUN_ID` accepts only a run whose freeze stage passed and whose manifest is unchanged.

The fixture inputs in `results\<RUN_ID>\external\fixture_*\inputs\` are worked examples of every file.

## Folder map

| Path | Meaning |
|---|---|
| `run_pipeline.py` | **The single launcher** |
| `src\hass_e2e\` | Pipeline code: `pipeline.py` (orchestration), `model_adapters.py` (bridge to verified Phase 4 code), `source_registry.py`, `data_compatibility.py`, `split_groups.py`, `synthetic_training.py`, `train_models.py`, `evaluate_models.py`, `verify_run.py`, `freeze_models.py`, `external_validation.py`, `make_figures.py`, `make_report.py` |
| `config\` | Paths, data policy, predeclared protocol and profiles, model registry (M0–M4, V0–V4, N0–N2 aliases) |
| `data\manifests\` | Protected-file baseline recorded before the first run |
| `data\reviewed\`, `data\quarantined\` | Registry rows admitted to development / excluded with reasons |
| `data\external_candidates\` | Literature search for independent data (20 leads, none compatible) |
| `reference_code\` | Byte-identical, hash-checked copy of the executed historical code, for reading. The pipeline runs the originals |
| `research\` | Source inventory, methods, historical findings, validation protocol, limitations, `ml_principles_applied.md` (deep-research recommendations → implementation), `reporting_checklist.md`, `final_answers.md` |
| `tests\` | Unit/adversarial tests (`run_pipeline.py test`) |
| `results\_trials\` | Debugging trial outputs from development of this pipeline (not scientific results) |

## Interpretation cautions

* All scores are **same-harvest development** evidence. The M0 parameters were estimated from this same study.
* The 30 rows are graph-derived means of **5 barrels**. Time points within a barrel are correlated and are
  not independent samples.
* Synthetic rows (Gaussian noise, copies, mechanistic scenarios) are designed assumptions. They add no new
  barrels or harvests.
* Replay is retrospective, because it uses measured chamber gas. Protocol uses the nominal inlet as a proxy.
* Only ethylene efflux is evaluated. Firmness and hue are untested.
* The external fixture proves the software works. It does **not** prove biological generalization.

## Integrity policy (two tiers)

* **Dependency roots** (`Hass Avocado ML`, `baseline`): this pipeline executes or reads them. Any change, addition
  or removal since the accepted baseline, or during a run, stops the run.
* **Watched roots** (`validation`, the WT folders, `papers`): this pipeline never writes there. Other projects may
  legitimately change them, so drift is recorded as a WARNING in `audits\protected_before.json`.
* If a dependency file was changed deliberately, run `rebaseline --reason "..."`. That writes a new baseline
  version (`data\manifests\protected_baseline_2026_11_15_vN.json`). Older baselines are never overwritten.
* Each run holds an exclusive `pipeline.lock`, so two processes can never execute the same run. A lock left
  by a killed process is set aside and taken over.

## Deep research behind the latest refinements

`D:\Connor's_Drive\Codex_Editing
eports\Small data hybrid ethylene ML.md` (notes:
`research_notes\Small data hybrid ethylene ML\`). The resulting changes are listed in
`research\ml_principles_applied.md`.

## Rejected experiments

Changes that did not improve held-out performance are moved to `archive
ejected_experiments\`, not deleted:
one-parameter structural fixes for the 20 °C peak, and the residual hybrid H1. Each has a README entry explaining
the decision.


## Exhaustive ML benchmark (added 17 Nov 2026)

`results/ml_benchmark/` holds round 1 (`full_20261117`), round 2 (`round2_20261117`, declared in
`ROUND2_DECLARATION.md`) and the untouched Eaks 5 C test (`untouched_5C_test`, declared in
`UNTOUCHED_5C_TEST_DECLARATION.md`). Read `*_honest_procedures.csv` for fair numbers; `*_leaderboard.csv` is
descriptive and biased by selection. Findings: `D:\Connor's_Drive\Codex_Editing\reports\Exhaustive ML benchmark Hass.md`. Luck checks: `results/ml_benchmark/luck_checks/INTERPRETATION.md`.
Research write-up: `D:\Connor's_Drive\Codex_Editing\reports\Hass cold-storage hybrid ML - research write-up.md`.
Research-phase declarations: `results/ml_benchmark/RESEARCH_READY_DECLARATION.md` and `EXTERNAL_TEST_DECLARATION.md`.
