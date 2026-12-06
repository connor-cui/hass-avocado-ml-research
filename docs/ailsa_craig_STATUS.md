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
| Fixes rerun, both sets (LOLO ripe/basal/tail, stage 5, functional mean, stage 4/5, effect + bounds reports, combiner) | main results done 04:58 (all rc=0). Follow-up fixes 05:00-05:15: effect report kept all labs in the selection set, blend counted as a candidate, duplicates counted once; cold bar in stage 4/5 = better of kernel and functional mean curves (ed03a76, 4ab398d). synthetic recovery v2 done 06:16 (both sets) | `rerun_fixes_20261206_{x4,scr,both}.log`, `effect_report_{x4,scr}*.csv`, `dev_sets_combined_*.csv`, `bounds_report_{x4,scr}.csv` |
| Second double independent critique (code/leakage + evaluation) | done 12-06; all confirmed fixes applied, ripe LOLO and reports re-run (4ec148e, 60d88d1) | deviations log 12-06 rows |
| Dev decision rule amended (effect criteria; test A = direction in both clusters) | written 12-05 before the rerun; binds after the user's review | `docs/ailsa_craig_fit_plan.md` |
| Screened rerun: every fit, LOLO, extension and stage-4/5 comparison | done (rc=0) | `results/ailsa_craig_fit/*_scr*`, `stage4_decisions.csv`, `stage5_decisions.csv` |
| Synthetic data, one file per original dataset, fold-honest | done (regenerated after fix A1) | `model/ailsa_craig/synthetic_ac.py`; files in `data/synthetic/ailsa_craig/` (gitignored; regenerate with the script, seed fixed) |
| Synthetic-trained predictors + non-mechanistic controls | done, critiqued, fixed | `model/ailsa_craig/stage5_synth.py` |
| Synthetic parameter recovery + 5 %/10 % noise robustness | done, critiqued | `synthetic_recovery_*.csv` |
| Peak timing vs other sources | withdrawn as evidence (overlaps demoted test B; threshold-dependent) | deviations log |
| Double independent critique | done; all confirmed fixes applied and affected parts re-run | `docs/ailsa_craig_deviations_log.md` (12-05 rows, identifiability decision, bounds table) |
| Final metrics sent to the user | 2026-12-05 | |

## Development results (after the 12-06 fixes and two double critiques)

Mean per-lab log-RMSE, lower is better. PRIMARY = 4-lab set (`_x4`); the 5-lab set (`_scr`, adds ITO21 at an assumed
25 C) is a sensitivity analysis, not a replication. All exploratory (methods chosen after earlier results were seen);
no locked test has been scored. Sources: `stage4_{x4,scr}_decisions.csv`, `stage5_{x4,scr}_decisions.csv`,
`effect_report_{x4,scr}*.csv`, `dev_sets_combined_*.csv`.

| | 4-lab (primary) | 5-lab (sensitivity) |
|---|---|---|
| Warm bar: template, CV prior strength | 0.464 | 0.389 |
| Warm, best non-leaky candidate (template + 25 % Gwanpua blend) | 0.707 | 0.635 |
| Warm, best mechanistic (fruit-spread extension) / Gwanpua v2 | 0.740 / 0.829 | 0.687 / 0.818 |
| Cold bar: functional mean curve (better than kernel mean curve 0.902 / 0.840) | 0.840 | 0.765 |
| Cold, best candidate (ripe-extension shape + mean-curve level), labs improved | 0.865, 2/4 | 0.751, 2/5 |
| Same, selection-adjusted (TT2009 / nested re-pick) | 0.974 / 0.956 | 0.812 / 0.837 |
| Cold, Gwanpua v2 alone / naive (constant) | 1.127 / 0.936 | 1.161 / 0.936 |

- **No method meets the dev effect rule against the bar in either task, in either set** (under the post hoc bars
  above and under the plan's pre-specified bars: hand-set template, kernel mean curve h = 2 d).
- Rows with "effect met in both" are only against Gwanpua v2 itself and have no control: cold ripe extension,
  warm fruit-spread extension. Both fail when MA16 (the only 25 C lab; a temperature transfer for every method)
  is left out.
- The "observed-noise bank" is the functional-mean baseline in disguise (identical scores), not a method.
- Bayesian verdicts are "undetermined" (cannot tell) for every candidate; P(better on a new lab) <= 0.33.
- Degenerate extensions (own parameter at a bound in >= half the folds, 4-lab): basal, lag.
- Synthetic recovery v2 (no clipping, 24 replicates x 24 starts, plus a start at the truth): the upward bias
  stays (4-lab: Km_clim above truth 24/24, median x1.36; kclim_ref 22/24, x1.14; Vmax 21/24, x1.09; 5-lab similar).
  The truth start never found a lower optimum (0/48), so the bias is the likelihood ridge, not clipping or the
  optimiser. With 5 %/10 % measurement noise on the real data, all parameters stay within 25 % (6/6). Limitation:
  synthetic noise omits the digitisation SD (slightly optimistic).
- Honest headline: not shown to help; with 4-5 labs, gains below about 10-20 % cannot be detected.

## In progress (2026-12-06, afternoon)

| Item | State | Where |
|---|---|---|
| Test-A draft: 4-lab set primary everywhere, 5-lab as a labelled sensitivity row, current baselines listed | fixed (08f3056); still a DRAFT until you freeze and hash it | `docs/ailsa_craig_testA_protocol_DRAFT.md` |
| Fair warm prior (audit item 7): one prior rule for Gwanpua, template and mean curve | done, both sets (d456d70); double critique pending | `model/ailsa_craig/stage5_fairwarm.py`, `stage5_fairwarm_{x4,scr}_*.csv` |
| Synthetic recovery v3 (noise includes each point's digitisation SD) | running, both sets (~1 h) | `scripts/ailsa_craig/run_recovery_v3_20261206.sh`, `synthetic_recovery_{x4,scr}_v3_*` |
| 20 C-only sensitivity set (`_20c`: SAL07, GAM20, CAN09) | running: full fit, LOLO parent/ripe/tail, stage 5 warm, stage 4/5, effect report | `scripts/ailsa_craig/run_20c_20261206.sh`, `run_20c_20261206.log` |

Fair-prior result so far (warm k = 2, mean per-lab log-RMSE, 4-lab / 5-lab): Gwanpua v2 0.888 / 0.877 (old rule
0.900 / 0.882); template 0.638 / 0.691 (old 0.464 / 0.389); mean curve 0.751 / 0.704 (old 0.643 / 0.573). Under the
same rule Gwanpua still loses to the template (better in 1/4 and 1/5 labs). The old hand-set priors helped the
baselines, not Gwanpua, so the warm bar (template, old CV prior, 0.464) stays and the conclusion is unchanged.
If a run stopped: re-run only the missing steps of its script (each step logs rc= and commits).

## How to resume

1. Read this file, then `docs/ailsa_craig_deviations_log.md` (12-05 rows).
2. If a `rerun_fixes_20261206_*` log lacks a step (or `_both` lacks `all done`), re-run only the missing steps (commands in `scripts/ailsa_craig/rerun_fixes_20261206.sh`) with the matching `AC_DEV_SET`. Older: if a tolfix log lacks `all done`, re-run only the missing steps (commands in the scripts) with the matching
   `AC_DEV_SET`. Then: double critique of the 4-lab run, fix, commit, report both sets.
   Pending user decision: freeze and hash the test-A protocol before test A is scored.
3. Still open: warm-prior fairness (needs a parent LOLO rerun); reparameterisation (r, H, f*, time to peak); hierarchical Laplace/EB model; hierarchical synthetic generator; test-A draft says 5 labs in section 1 and 4 in section 2 (fix before freezing); hierarchical Bayesian method; nested-fold KRR (pair-out fits); fixes 19, 28, 29; paywalled sources MUR93, LIL17,
   YOK09 supplement, LU01.
