# ML-assisted Bayesian calibration across wild-type tomatoes

**Questions:**
- **Q1:** Can a neural emulator make full Bayesian calibration of the unchanged Gwanpua ODE fast enough to run inside every validation fold, without changing the answer?
- **Q2:** To forecast a tomato series, is it better to calibrate on that one cultivar alone, or to borrow from all wild-type (WT) tomatoes?

Methods are in [METHODS.md](METHODS.md). Every fixed choice and the three dated amendments are in [protocol.json](protocol.json). Tables are in [results/summary_tables.md](results/summary_tables.md), and machine-readable numbers in [results/summary.json](results/summary.json).

> **Final results (1 Dec 2026, protocol amendment 4).** An independent review found errors in the earlier results. The numbers below come from a **fresh end-to-end run on the final code**, with protocol and code hashed beforehand (`results/prerun_hashes.json`) and the convergence rule applied inside every fit. Superseded results are kept in `results_superseded_20261201/`.

## Q1: the emulator works

**Accuracy and speed.**
- Emulator v1 failed its preregistered bar (RMSE 0.086); v2 passed (0.042).
- v2 is about 590× faster per curve than the ODE.

**Parity of the sampler actually used.** On the cherry series, the Gibbs sampler was run with emulator likelihoods and again with exact-ODE likelihoods, same seed and settings (`results/parity_gibbs_cherry.json`):
- posterior medians agree within 0.20 on the transformed scale;
- the emulator run took 14 s and the exact-ODE run 1,749 s (exact-run R-hat ≤ 1.027).

**Safeguards.** Every posterior is reweighted by the exact ODE (median efficiency 0.82), and every prediction is an exact ODE solve.

**Convergence.** After the rule (one rerun at 150k iterations), **18 of 112 fits** remain flagged: 6 leave-one-series-out, 9 leave-one-reading-out, 3 supplement, 0 full-data. All are listed in `results/summary_tables.md`. One cause is structural: ethylene-only data leave every cultivar on one shared ridge (Vmax–kdiff, kclim–fclim₀).

## Q2: borrowing from other wild-type tomatoes helps, modestly

**Test.** Leave one series out; each series is also one publication. The held-out series is forecast from its first k readings. Values are mean |log error| over hidden readings, averaged per series.

| k | One series only | Complete pooling | Partial pooling | GP (pure ML) | Persistence | Existing least squares |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 2.47 (prior only) | 1.24 | 1.28 | **1.06** | 1.97 | — |
| 2 | 1.45 | 1.09 | **1.01** | 1.08 | 1.66 | 1.74 |
| 3 | 1.13 | **0.74** | 0.84 | 0.92 | 1.38 | 1.18 |

**Partial pooling vs one series only.**
- −0.44 at k = 2 and −0.29 at k = 3 (about 1.5× and 1.3× smaller multiplicative error).
- Better in 3 of 4 series both times; Rojito is worse.
- Using converged fits only: −0.30 (2 of 3 series better) and −0.41 (1 of 2). The direction holds, but few series remain.

**Partial vs complete pooling.** Complete pooling wins at k = 3 (+0.10 against partial, at the margin; +0.38 using converged fits only). Partial pooling has the lowest error in µL/kg/h at every k (4.4, 4.3 and 3.4) and the best interval score, but its 80% intervals under-cover at k = 3 (0.61).

**Other results.**
- **The GP baseline** is within 0.07 of partial pooling at k = 2 and wins at k = 1.
- **Within-series interpolation:** partial pooling lowers the macro error from 0.59 to 0.48 (better for 3 series, tie for Rojito).
- **Secondary (Üstün, assumed 20 °C):**
  - the GP and persistence beat every mechanistic model;
  - adding the Üstün cultivars to the cherry fold changes cherry's error by −0.23 at k = 1, **+0.43** at k = 2 and −0.03 at k = 3.

**Hypotheses, not findings.** Two explanations are untested:
- Rojito was harvested at the turning stage, so maturity mismatch may cause its worse result.
- Complete pooling forecasts Ailsa Craig about 2× too high, and partial pooling about 10× too low. A plausible but untested cause is the avocado activation energies that carry the 20 °C series to 24 °C.

**Statistics.** With 4 series, no significance is possible: the smallest one-sided sign-flip p-value is 1/16.

## What to do next

- For a new cherry-tomato experiment, measure the specific cultivar, but calibrate it inside a partially pooled WT model.
- Use at least 2–3 early readings.
- Match harvest maturity to the pooled series.
- Do not borrow across temperatures until the tomato activation energies have been estimated. That needs one experiment at two or more temperatures.

## Files

| File | Contents |
|---|---|
| `common.py` | data and the exact ODE |
| `emulator.py` | the neural emulator (v1 and v2) |
| `bayes.py` | models and samplers |
| `baselines.py` | GP and persistence baselines |
| `run_study.py` | the study runner: `python run_study.py loso\|loro\|full\|supplement\|parity\|rerun` |
| `analyze.py` | tables and figures |
| `test_ml_calibration.py` | 8 checks: data, transforms, leakage, ensemble sampler, Gibbs vs ensemble agreement |

**Fixes and pipeline notes.** The resumed run on 29–30 Nov fixed two pipeline bugs:
- a sampler start sitting on the edge of the parameter box;
- a duplicated `series` key in the diagnostics.

Neither changed any model definition. A dry run with a throwaway emulator saw scores for one cherry fold before the sampler was finalized (protocol amendment 1). The audited cherry values [0,1,11,28,8] are used here; the protected notebook keeps [0,1,11,29,10].
