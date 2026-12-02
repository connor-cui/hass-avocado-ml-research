# Dataset authority

The authoritative research master is the existing Google spreadsheet, Integrated Data tab:
https://docs.google.com/spreadsheets/d/1R8xpLUb3X0igIFSLNQ2OBEA-TSXPhrl0qtp5r-8oZWA/edit?gid=19060001#gid=19060001

The other three Google tabs preserve the user's original data. Do not delete their rows or use absence of independent verification as proof that a measurement is unusable.

Current audit, 29 October 2026: Integrated Data retains all 536 observations and now includes stable observation/series identifiers, the existing synthetic_data_#n mapping, eligibility, verification status and separate photographic/instrumental hue fields. The current loader is `scripts/ethylene_dataset.py`; `data/metadata/verified_ethylene_dataset.json` pins its local master cache and source ledger. The cache is an audited export, not an automatically synchronized Google connection. Reconcile again after live edits.

The current request explicitly permits task-specific ML views. Generate them from the unified master with `task_view("wt_tomato")` or `task_view("hass_reference")`. Matching CSVs in `results/dataset_audit/20261029_final/` are reproducible derived exports, not competing masters. Cultivar and hue are optional metadata; unknown cultivar is not a fabricated predictor. The new current-parent Gaussian adapter is an observation-noise robustness tool. It does not authorize the unchanged legacy mechanistic calibration. See that folder's REPORT.md and executed handoff tests.

The Excel files in this directory are preserved source editions. In particular, Ethylene_Integrated_536_With_Hue.xlsx retains its PDF-source numerical values and must not silently override subsequent original-publication corrections in Google.

Historical instruction, 28 October 2026: keep all observations together under Integrated Data. Integrated Data remains the single working research master. The former restriction on separate modeling views is superseded by the explicit 29 October request for ML-ready views; selection still reads the unified dataset without deleting or moving its rows. The original three tabs remain preserved. Co-location does not make different treatments, clocks or unverified values interchangeable.

The files in results/dataset_audit/20261028/ and results/dataset_audit/20261028_ml_readiness/ are retained historical audit evidence. Their separate species/modeling CSVs are superseded as working datasets. Keep their contents and hashes intact for provenance; use Integrated Data for subsequent data work. The triple-audit findings, including the synthetic calibration mismatch and metadata corrections, remain relevant.

Reuse series_registry.json and append new synthetic_data_#n numbers for newly documented series. Existing mappings must not be renumbered. Those names reserve provenance mappings; they do not establish that synthetic observations already exist.
