# Ailsa Craig work: status and resume point

AI-maintained (Claude). Updated and committed as often as possible, so work can be resumed from any device or
session by reading this file on GitHub. Branch: `ailsa-craig-tomato`. Last update: 2026-12-06 (morning) EST.

## Where things stand

| Step | State | Output |
|---|---|---|
| Protocol screen and PDF audit | done; ITO21 fails rule X4 as written -> decided 12-05: excluded. PRIMARY set = 9 series / 4 labs (`_x4`); the 5-lab set (`_scr`) is the sensitivity analysis | `docs/ailsa_craig_protocol_screen.md`, deviations log |
| Both sets re-run after the F_TOL solver fix | done: every step rc=0 in both logs (the wrapper's exit 1 came from a no-overwrite guard on an options stub and a stray `tail`; no results affected) | `rerun_x4_tolfix_20261205.log`, `rerun_scr_tolfix_20261205.log` |
| Research review of fixes (deep research, 4 notes) | done 12-06 | `reports/Ailsa Craig fixes after X4 rerun.md` |
| **Review fixes implemented** (bug-1 gap reference in ripe/basal, tail round-off, verdicts naming effect/control, leak and single-temperature guards, functional-mean baseline, effect report with Bayesian verdict and selection adjustment, bounds report, both-set combiner, recovery v2) | done, 32 tests pass; branch `ailsa-craig-fixes-20261206` merged (f5b4dc2) | deviations log 12-06 row |
| Fixes rerun, both sets (LOLO ripe/basal/tail, stage 5, functional mean, stage 4/5, effect + bounds reports, combiner) | main results done 04:58 (all rc=0). Follow-up fixes 05:00-05:15: effect report kept all labs in the selection set, blend counted as a candidate, duplicates counted once; cold bar in stage 4/5 = better of kernel and functional mean curves (ed03a76, 4ab398d). **Synthetic recovery v2 still running** (both sets, about 1.5-3 h) | `rerun_fixes_20261206_{x4,scr,both}.log`, `effect_report_{x4,scr}*.csv`, `dev_sets_combined_*.csv`, `bounds_report_{x4,scr}.csv` |
| Double independent critique of the fixes rerun | **running** (code/leakage reviewer + evaluation reviewer) | |
| Dev decision rule amended (effect criteria; test A = direction in both clusters) | written 12-05 before the rerun; binds after the user's review | `docs/ailsa_craig_fit_plan.md` |
| Screened rerun: every fit, LOLO, extension and stage-4/5 comparison | done (rc=0) | `results/ailsa_craig_fit/*_scr*`, `stage4_decisions.csv`, `stage5_decisions.csv` |
| Synthetic data, one file per original dataset, fold-honest | done (regenerated after fix A1) | `model/ailsa_craig/synthetic_ac.py`; files in `data/synthetic/ailsa_craig/` (gitignored; regenerate with the script, seed fixed) |
| Synthetic-trained predictors + non-mechanistic controls | done, critiqued, fixed | `model/ailsa_craig/stage5_synth.py` |
| Synthetic parameter recovery + 5 %/10 % noise robustness | done, critiqued | `synthetic_recovery_*.csv` |
| Peak timing vs other sources | withdrawn as evidence (overlaps demoted test B; threshold-dependent) | deviations log |
| Double independent critique | done; all confirmed fixes applied and affected parts re-run | `docs/ailsa_craig_deviations_log.md` (12-05 rows, identifiability decision, bounds table) |
| Final metrics sent to the user | 2026-12-05 | |

## Development results, 5-lab sensitivity set (`_scr`; mean per-lab log-RMSE, lower is better)

All exploratory (methods chosen after earlier results were seen); no locked test has been scored.
- **No method meets the dev effect rule against the best baseline.**
- Warm start (first 2 points): best = template with CV prior strength 0.389. Best mechanistic: fruit-spread
  extension 0.687; Gwanpua v2 0.818.
- Cold start: mean curve (h = 2 d) 0.840. Best mechanistic: tail-shape + mean-curve level 0.815 (4/5 labs, gain
  3 %, needs 10 %); Gwanpua shape + mean-curve level 0.827; Gwanpua v2 alone 1.161. Strongest predictor overall:
  "observed-noise bank" 0.765 (a non-mechanistic control; post hoc, a lead only).
- Synthetic-trained: parameter-sample bank cold 1.010 / warm 0.795 (after fix A1; was 1.654 / 0.957), loses to
  baselines and to its control; mechanistic-interpolation mean curve cold 0.906 vs its control 0.856.
- Stage 4 passes vs Gwanpua v2 only: warm 25 % Gwanpua + template blend (fails against its own template, 3/5) and
  cold residual KRR (provisional, second-order leak; still loses to the mean curve).
- Calibration (cold, nominal 90 %): Gwanpua v2 covers 72 %, mean curve 89 %.
- Identifiability: Km_clim not identifiable; theta and Vmax weak; kclim within about 2-3x. Recovery is biased up
  (11/12 replicates above truth).

## How to resume

1. Read this file, then `docs/ailsa_craig_deviations_log.md` (12-05 rows).
2. If a `rerun_fixes_20261206_*` log lacks a step (or `_both` lacks `all done`), re-run only the missing steps (commands in `scripts/ailsa_craig/rerun_fixes_20261206.sh`) with the matching `AC_DEV_SET`. Older: if a tolfix log lacks `all done`, re-run only the missing steps (commands in the scripts) with the matching
   `AC_DEV_SET`. Then: double critique of the 4-lab run, fix, commit, report both sets.
   Pending user decision: freeze and hash the test-A protocol before test A is scored.
3. Still open: warm-prior fairness (needs a parent LOLO rerun); reparameterisation (r, H, f*, time to peak); hierarchical Laplace/EB model; hierarchical synthetic generator; test-A draft says 5 labs in section 1 and 4 in section 2 (fix before freezing); hierarchical Bayesian method; nested-fold KRR (pair-out fits); fixes 19, 28, 29; paywalled sources MUR93, LIL17,
   YOK09 supplement, LU01.
