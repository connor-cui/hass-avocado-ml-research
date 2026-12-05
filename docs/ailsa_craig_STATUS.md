# Ailsa Craig work: status and resume point

AI-maintained (Claude). Updated at every step and committed with it, so work can be resumed from any device or
session. Branch: `ailsa-craig-tomato`. Last update: 2026-12-05 (EST).

## Where things stand

| Step | State | Output |
|---|---|---|
| Protocol screen and PDF audit (10 series, 5 labs) | done, committed | `docs/ailsa_craig_protocol_screen.md` |
| Dev decision rule amended (effect criteria; test A = direction in both clusters) | done, committed | `docs/ailsa_craig_fit_plan.md` |
| Screened rerun: full fit, ident, profile, mean curve, stretch, parent + 6 extension LOLOs, stage-5 methods | done (rc=0) | `results/ailsa_craig_fit/*_scr*` |
| Fruit-spread LOLO, then stage 4 and stage 5 comparisons | done (rc=0); no candidate meets the dev effect rule | `_stage5_scr.out`, `stage5_decisions.csv` |
| Synthetic data, one file per original dataset, fold-honest | done | `model/ailsa_craig/synthetic_ac.py`; files in `data/synthetic/ailsa_craig/` (gitignored, regenerate with the script, seed fixed) |
| Synthetic-trained predictors + non-mechanistic controls | done, not yet critiqued | `model/ailsa_craig/stage5_synth.py`, `lolo_synth_qss_k15_lw_scr_points.csv` |
| Synthetic parameter recovery + 5 %/10 % noise robustness | done: Km_clim and theta poorly recovered (2/12 and 3/12 within 25 %, biased up ~50 % and ~35 %); Vmax, kclim biased up ~15 %; stable under 5-10 % noise | `model/ailsa_craig/synthetic_recovery.py`, `synthetic_recovery_*.csv` |
| Peak timing vs 17 other-source series (plausibility only) | done, not yet critiqued | `model/ailsa_craig/peak_timing_check.py`, `peak_timing_*.csv` |
| Double independent critique of all of the above | running (two independent reviewers) | reports go to the session scratchpad, then into `docs/ailsa_craig_deviations_log.md` |
| Fix, re-run affected parts, commit, then send final metrics | after critique | |

## Interim numbers (not yet critiqued; mean per-lab log-RMSE, lower is better)

Synthetic-trained methods do **not** beat their baselines or their own non-mechanistic controls:
cold: mean curve 0.840, mechanistic-interpolation mean curve 0.906 (control 0.856), parameter-sample bank 1.654
(control "observed-noise bank" 0.765); warm k=2: CV template 0.389, bank 0.957 (control 0.719).
Peak timing: other sources peak a median 3 d after breaker (IQR 3-4, 17 series); the fitted model gives
4.9 d at 25 C and 8.2 d at 20 C (25 % breaker threshold), i.e. a slower rise-to-peak than on-vine fruit.

## How to resume

1. Check the log above for `all done`. If a step is missing, re-run only that step (commands in the scripts).
2. Run `model/ailsa_craig/stage5_compare.py` again after `stage5_synth.py` so the synthetic methods are scored.
3. Run the double critique (code + outputs only, no conclusions), fix, commit, push, then report metrics.

Still open: hierarchical Bayesian method; fixes 19, 28, 29; the user must freeze and hash the test-A protocol
before test A is scored; paywalled sources MUR93, LIL17, YOK09 supplement, LU01.
