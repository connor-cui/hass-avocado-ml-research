# Source inventory (what was read, and its evidence status)

Status key. **Reported**: stated in the Phase 5 handoff/prompt. **Confirmed**: checked against saved
artifacts on disk. **Re-executed**: recomputed by this project. **Implemented, not executed**: code exists
but has no run. **Blocked**: needs data that does not exist.

The "comprehensive handoff document" named in the Phase 5 brief was **not found on disk**. The brief's own
text was used as the handoff record, and every quantitative claim in it was checked against saved files (below).

## Scientific sources

| Source | Location | Use |
|---|---|---|
| Gwanpua, Qian & East (2018), Postharvest Biol. Technol., doi:10.1016/j.postharvbio.2017.10.002 | `papers/ethylene_modeling/Gwanpua_2018_Hass_Ethylene_Model.pdf` (hash in Phase 4 inventory) | Mechanism; Figure 3 primary data; Figure 8B qualified data |
| Eaks (1983) HortScience 18:235–237 | avocadosource.com (URL in registry) | 69 class-C records (pooled years, cold history, flow-through, unverified volume convention) |
| Mena-Chacón et al. (2025) Rev. Chapingo | SciELO URL in registry | 6 class-D endpoint records |
| Phase 5 literature search (20 leads: 0 A, 0 B, 10 C, 6 D, 4 E after the consistency rule) | `data/external_candidates/` | None admitted. Closest leads: Vo 2020 (Massey; air at 20 °C, class C) and Hofman 1995 (continuous ethylene at 8 °C but no ethylene production, class D) |

## Historical artifacts read (all read-only)

| Artifact | Status | Finding |
|---|---|---|
| `research_phase_4_2026_11_14/data/inventory_summary_v2.json` | Confirmed | 3,284 files. 636,164 synthetic-labeled file rows; 309,002 content-unique; 149,228 under Hass and 229,351 under WT directories. 0 historical rows admitted |
| `.../data/compatibility.csv` (140 records) | Confirmed + re-executed | A 30 / B 35 / C 69 / D 6. Explicit criteria reproduce every class (0 disagreements) |
| `.../data/dataset_inventory.csv`, `synthetic_lineage_reconciliation.csv` | Confirmed | 36 reconciled synthetic exports. All "regenerate inside each partition; do not concatenate" |
| `.../audits/protocol.json`, `cycle_1/2/3.json` | Confirmed | Protocol sha256 2fd6284c…; cycle 2 method hashes still match current sources |
| `.../results/final/execution.json`, `verification.json` | Confirmed | 632 configurations, 9,080 scored rows, 92,880 synthetic occurrences, 106,380 estimator rows, 9,450 inner manifests |
| `.../results/final/metrics.csv`, `per_barrel.csv`, `predictions.csv` | Re-executed | Reproduced with max \|difference\| = 0.0 on all 438 metric rows and 9,080 predictions |
| `.../results/final/training_rows.csv`, `inner_training_manifests.json` | Re-executed | Regenerated in each run with the full Phase 5 lineage schema |
| `.../frozen/manifest.json` + 16 joblib models | Confirmed + re-executed | All hashes intact. Refreeze reproduces every frozen prediction exactly |
| `.../src/check_external.py` (pending fixture) | Re-executed (redirected) | Not run in place, because it writes into Phase 4. Its 24 combinations and rejection cases run through `external_validation.py` with 21 additional adversarial cases (31 rejection cases in total) |
| `step_2/mechanism.py` (eight-state model) | Executed unchanged | Published parameters (0.49, 1.36, 0.35, 0.09, 0.10) at 283 K |
| Phase 3 `phase3_common.py`, `phase3_methods.py`, `predict_frozen.py`, `external_contract_v3.py` | Executed unchanged | Capacity refit, initialization, input checks, unit contract |
| `direct_ml/.../common.py`, `fit_models.py`, `learners.py`, `build_data.py`, refinement `adapter.py` | Executed unchanged | Data load (needs the `~/.codex/.../hass_audit_2026-11-08` folder), learners, generators, weights |

A byte-identical copy of every executed historical module (39 files) is in `reference_code/` with
`reference_manifest.json`. `tests/test_model_equivalence.py` checks it against the originals.

## Not found or not available

* The handoff document as a file.
* `research_phase_4_2026_11_14/README.md` and `REPORT.md`, which the historical START_HERE references; neither file exists on disk.
* Any accepted untouched independent-harvest Hass dataset (**Blocked**).
* 14 WT tomato files that the OS refuses to read (ACL). They are recorded by size only in the protected baseline.
