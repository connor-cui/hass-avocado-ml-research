# Reproducing `model/hass_direct_ml`

AI-written (Claude), 7 Dec 2026, for gap 10 of `reports/Hass ML research grade review.md`. No human has re-run these
steps yet, and that check is still needed (gap 9). Archiving the code with a DOI (for example on Zenodo) is the
student's decision. Publishing it is outward-facing.

## Environment

- Windows 11, CPU only (14 cores), Python 3.12.10, in the virtual environment `.venv_dl` at the project root.
- Exact packages: `requirements_direct_ml.txt` (pip freeze). Install with:
  `python -m pip install -r model/hass_direct_ml/requirements_direct_ml.txt`
  (torch 2.15.0+cpu comes from the PyTorch CPU index).
- Run every command from `model/hass_direct_ml` with `PYTHONPATH` set to that folder. Example (PowerShell):
  `$env:PYTHONPATH = (Get-Location).Path; & "..\..\.venv_dl\Scripts\python.exe" verify_hashes.py`
- Papers and PDFs are not in the repository (copyright). The digitised Eaks 1978 values are in `data_eaks1978/`.

## Level 1: checks (about 1 minute, no refitting)

| Command | What it checks | Output |
|---|---|---|
| `python verify_hashes.py` | Every protocol and code file stamped before scoring still has its stamped SHA-256 (or a later, disclosed re-stamp); then re-runs the equivalence analysis | `results_equivalence/hash_check.json`, `tost.json` |
| `python posthoc_equivalence.py` | TOST bounds, MDE, sign-flip from saved scorecards | `results_equivalence/tost.json` |

The commit times of every protocol and result are in `docs/hass_direct_ml_ledger.md`. A hash proves the file has
not changed since it was stamped. The git commit time is the only external evidence of when that was, and the repo
is private. This is gap 19: future protocols should be registered on OSF or Zenodo before scoring.

## Level 2: full re-runs, in dependency order

Times are rough wall-clock figures from the original runs on this laptop.

| Step | Command | Needs | Rough time | Produces |
|---|---|---|---|---|
| Bank | `python simbank.py` | `barrels.py` | hours | `artifacts/simbank.npz` (120,000 runs) |
| Study 1 | `python study1_ude.py`, then `python study1_nested_law.py` | Cranfield data | about 1 h | `results_study1/` |
| Study 2 / 2b | `python study2_npe.py`, `python study2b_mdn.py`, `python posthoc_mcmc.py` | bank | about 1 h each | `results_study2/`, `results_study2b/` |
| Study 3 | `python study3_hier.py` | bank | hours | `results_study3/` |
| 2c bank and network | `python simbank_2c.py`, `python study2c_train.py` | `design_sim.py` | hours | `artifacts/simbank_2c.npz`, network |
| 2c test | `python study2c_test.py`, `study2c_secondary.py`, `study2c_posthoc.py`, `study2c_recheck.py` | 2c network | hours (MCMC references) | `results_study2c/` |
| P1 / P1b | `python study2d_trust_P1_case.py`, `study2d_trust_P1_quant.py`, `study2d_trust_P1_posthoc.py`, `p1b_shared.py`, `posthoc_3i_p1b.py` | 2c network, `data_eaks1978/` | minutes to 1 h | `results_study2c/p1*.json` |
| P0 | `python p0_scorecard.py`, `python p0_posthoc.py` | Study 3 outputs | minutes | `results_P0/` |
| 3i | `python study3i.py` | Study 3 outputs | about 1 h | `results_study3i/` |
| 3m | `python study3m.py` | `barrels.py` | about 1-2 h | `results_study3m/` |
| 3b | `python simbank_3b.py`, then `python study3b.py emulator_v2`, `python study3b.py validate` (`lobo` refuses: gate failed) | `study3m.py` | bank hours; emulator v2 about 20 min; validation about 5.4 h | `results_study3b/` |

Seeds are fixed in each script. Re-runs should reproduce the saved numbers to floating-point tolerance. Torch CPU
kernels can differ in the last digits between machines.

## Compute log, including failed and abandoned runs

| Date | Run | Outcome |
|---|---|---|
| 2 Dec | Study 2 MCMC reference | Never converged, so Study 2 is not evaluable |
| 2 Dec | Study 3 Metropolis-within-Gibbs | R-hat 1.11-1.35 (unconverged); reported |
| 2 and 5 Dec | `simbank_2c.py` | Cut off twice by session ends; chunk cache added (deviation 1, resource-only) |
| 6 Dec | `simbank_2c.py` chunk 0 | One simulation stalled LSODA for over 15 min; solver work cap added (deviation 2, logged before training) |
| 6 Dec | `study3m.py verify` (FR 1e6) | Too stiff, stalled past 600 s; stopped, FR set to 1e4 (deviation logged before re-running) |
| 6 Dec | Study 3m AI auditors | Both stalled past 600 s; re-run with tighter briefs |
| 6 Dec | Study 3b emulator v1 | Failed its accuracy rule (0.063 > 0.05); kill applied; amendment 1 |
| 6 Dec | Study 3b emulator v2 | Passed (0.017), about 20 min |
| 6-7 Dec | Study 3b sampler validation | About 5.4 h; FAILED (1 of 20 converged); LOBO refused |
| 7 Dec | Study 3c smoke tests (pre-hash) | 4-chain toy Gaussian OK. Two single real-model chains (about 33 and 21 min) showed the non-centred form stuck at tree depth 10; summary lines affected by a counting bug (erratum in `results_study3c/smoke_pre_hash.txt`) |
| 7 Dec | First Study 3c smoke attempt | Output lost when the run moved to the background; re-run with a log file |
