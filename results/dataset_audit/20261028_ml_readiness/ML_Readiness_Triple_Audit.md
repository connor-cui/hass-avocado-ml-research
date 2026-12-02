# Triple audit: ML readiness and synthetic-data handoff

## Verdict

The task-specific real-data files are ready for an initial supervised ethylene-prediction experiment: **27 WT tomato observations across four publications**, and a separate **12-observation Hass reference task**. Every included row has all five declared predictors and its numerical emission target. No missing scientific field was filled with an assumed value. These small datasets support feasibility work, not a claim of general biological predictive accuracy.

**The current notebooks' synthetic output is not yet approved for combination with the corrected real dataset.** Generating more rows does not remove that incompatibility. The final combined training set must pass the handoff checks after its actual generation. The full 536-row master is preserved as the research record; it is not an all-purpose training matrix.

## Audit 1 — Scientific applicability and numerical accuracy

All 536 stable observation IDs were reconciled against the live Google master and the preserved source ledger. The numerical/condition columns still match the audited version. No row was deleted, no original tab was edited, and no Google value was changed during this audit. The existing publication checks were reused; this audit does not claim new independent digitization of every original graph.

For the selected tasks, each included row has a verified time coordinate, a reported numeric storage temperature, a source reference, the intended species/control identity, and a nonnegative ethylene emission rate. Unknown or incompatible conditions do not enter the training files. Zeros remain zeros, not substitutes for missing data. Scientific identity keys were checked for repeats.

All 65 Gwanpua molar-to-volume conversions were independently recomputed as `nmol/kg/s × 3600 × R × T/P`, with gas temperature in kelvin and the explicitly assumed 101,325 Pa. They agreed with the retained rounded values. This pressure is a reporting assumption, not a measured experimental pressure. No ppm-to-emission conversion was performed.

A metadata bug was corrected in the new derived Hass-reference metadata: 65 independently digitized rows had previously been labeled `measured`, because the old classifier searched for the word “graph” but missed “manual pixel digitization.” Their corrected status is `digitized`. Numerical values and the earlier immutable audit were preserved; `provenance_corrections.json` identifies every affected record. This corrected metadata is a supporting reference, not permission to add the conditional Hass rows to the primary task.

The 109 unresolved observations remain preserved in the master and remain outside designated training views. Stage-only values, mutants, treated groups, developmental harvests, chilling-injured fruit and incompatible clocks retain their separate documented uses. Preservation is independent of modeling inclusion.

## Audit 2 — Predictors, targets and validation design

`wt_tomato.csv` contains exactly these five predictors and one target:

| Field | Meaning |
|---|---|
| `time_days` | Numerical time on the explicitly stated experimental clock |
| `temperature_C` | Reported nominal storage/ripening temperature; the Rojito ±2°C qualification remains in provenance |
| `cultivar` | Actual cultivar/background label; an unreported cherry cultivar remains explicitly unknown |
| `clock_anchor` | Harvest, start of storage, or end of the air-control period; these are not interchangeable ages |
| `harvest_stage` | Reported mature-green or turning stage |
| `ethylene_uL_kg_h` | Target emission rate, never a same-time predictor |

The companion provenance files supply one positional ID/series/publication record per row. They are not automatic predictive inputs. WT tomato and Hass remain separate files/tasks, rather than using species as a shortcut in a pooled model. The WT rows span four source-specific cultivar/condition groups; temperature and cultivar are partly confounded with publication. Unseen categories must be handled explicitly in held-out prediction.

The four publication holdouts keep complete source trajectories together. Preprocessing was fit on training rows only. No augmented image, repeated photograph, synthetic scenario or row from the same calibration source may cross that source's train/test boundary. A zero-emission measurement is valid; an unsupported calendar day is not made valid by having a numerical target.

Hue is optional, not a requirement that would force missing-value invention. Eleven primary WT observations have accepted photographic hue across three publications. `optional_photographic_hue.csv` joins them by stable observation ID and keeps the photographic HSV-degree scale explicit. It does not mix instrumental CIELAB hue with HSV or invent same-fruit matching. These are group/day photographic proxies; the hue subset is smaller than the main task and not independently validated as an ethylene predictor.

## Audit 3 — Actual execution and synthetic compatibility

Both real-data files and their provenance were reopened and validated. A fixed ridge-regression smoke test executed for all four real-data publication holdouts, with training-only numerical scaling and categorical encoding. Every held-out prediction was finite. This establishes execution, not model quality: no hyperparameter search or validated biological performance claim was made.

The actual standalone Gaussian and mechanistic notebook code was executed with reduced settings **in memory only**: ten Gaussian rows and three mechanistic trajectories totaling 30 rows. The runs returned finite, nonnegative emissions; row/trajectory identities aligned; the mechanistic enzyme pool was conserved. File hashes confirmed both notebooks were unchanged. These are small execution tests, not production synthetic datasets, and were not added to training data.

The handoff test confirmed two material gaps:

1. Both notebooks embed the protected legacy cherry measurements `[0,1,11,29,10]`. The source-corrected master uses `[0,1,11,28,8]` on the same five days. They do not read the new WT table, so Run All does not generate augmentation calibrated to that table. The mechanistic default remains restricted to 25°C, air and days 0–9; it does not automatically support the other three WT study conditions or the Hass reference task.
2. A three-column array of time/emission/hue alone cannot establish species, cultivar, clock, maturity, biological calibration parents, generation method or train/test lineage. Generation and export must carry that provenance before the rows can enter the real-data task.

These gaps were not concealed by editing the original model. The applicable project instruction in `D:/Connor's_Drive/Codex_Editing/AGENTS.md` says: **“Real data: days `[0,3,5,7,9]`, emission `[0,1,11,29,10]` ... Preserve these values.”** Accordingly, this audit leaves those reference arrays intact. A separately documented dataset-specific calibration can be reviewed without rewriting the protected baseline. Merely swapping the embedded numbers would also leave the mechanistic fitted parameter center tied to its old fit; the calibration and its generation settings must agree.

## Enforced loading and handoff

`ml_data_gate.py` provides an executable loader for the complete real-data task and a validator for a future synthetic handoff. Eleven tests passed, including real-file loading and rejection of missing/nonfinite/negative measurements, wrong schemas, wrong units, synthetic test rows, duplicate identifiers, incomplete lineage, held-out calibration parents, stale calibration fingerprints, changed temperatures/cultivars and unsupported time extrapolation.

The future manifest must include the audited generator hash, exact calibration-parent observation IDs, a fingerprint of their actual predictor/target values, declared units, training-only partition, and a unique row/trajectory identity for every synthetic row. The approved-generator set is currently empty for the corrected real-data augmentation task, so legacy or unreviewed generation cannot silently pass. An approval set must only be populated after the actual generator/calibration/export has been reviewed; it is not a switch to bypass the known mismatch. Lineage declarations must be truthful—consistency checks cannot prove fabricated provenance.

To load the real task in Python from this folder:

```python
from ml_data_gate import load_real, FEATURES, TARGET
data, provenance = load_real(".", task="wt_tomato")
X, y = data[FEATURES], data[TARGET]
```

All included rows are directly applicable to that declared real-data task. The future synthetic-plus-real dataset remains **not certified** until generation uses a reviewed, matching calibration and its actual exported rows pass these checks. Synthetic descendants are training data only; final validation must use held-out real observations. Increasing synthetic row count does not increase the number of independent publications.

## Files and preservation

The Google workbook remains the authoritative 536-observation research master with its original four tabs. No competing final workbook or Google audit tab was created. This folder is a versioned training-view and audit package. The previous detailed source record, including original values and extensive qualifications, remains in `results/dataset_audit/20261028/`.

`triple_audit_results.json` records the three verdicts and exact execution settings. The source ledger and notebook hashes pin what was checked; future generated rows require a new handoff result rather than inheriting a readiness claim from this report.
