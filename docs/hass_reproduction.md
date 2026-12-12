# Reproducing the Hass blind tests

AI-written (Claude), 12 Dec 2026.

## One command (about 1 minute; needs about 0.4 GB free on D:)

```powershell
.\.venv_dl\Scripts\python.exe scripts/reproduce_hass_tests.py
```

It writes `reports/reproduction_check.md` and changes no committed file. Each run makes a scratch copy under `D:/hass_repro/<time>/`; delete old copies yourself whenever you like.

## What it checks

1. **Preregistration.** Every hash file in holdouts 1–4 and the database test is checked against the current protocol, freezer and scorer files.
2. **Frozen predictions.** Each `frozen_*.npz` is checked against the sha256 recorded when it was frozen.
3. **Scores.** Each scorer is rerun from the committed frozen predictions and extractions. Its output must equal the committed `results/*.json` (floats within 1e-9).

Result on 12 Dec: all hashes MATCH and all 5 scorers REPRODUCED (`reports/reproduction_check.md`).

## What it does not do

- **It does not rerun the model freezes.** They take 30 minutes to several hours each. To rerun one, run that folder's `freeze_*.py`; holdout 4 uses `freeze_holdout4_timed.py`. Then compare against the committed `.npz`.
- **It does not redo the extractions from the papers.** The two-reader extraction files are committed per holdout. The papers themselves are not committed (copyright).
- **Results are as scored, not as corrected.** The scores are the preregistered first runs. Corrections from the audits are appended to each folder's README and logged in its deviations file. Read those before quoting any number; `reports/combined_results_table.md` traces each number.
