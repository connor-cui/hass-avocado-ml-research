# Ailsa Craig fix study: results (development data only, exploratory)

AI-written (Claude), 2026-12-13, under the student's overnight instruction. Plan: `docs/ailsa_craig_fix_study_PLAN_20261213.md`
(045f1be, before any fit). Variants declared before any result: `results/ailsa_craig_fixes/variants.csv`. Every deviation is in
`docs/ailsa_craig_deviations_log.md` (12-13 rows from 02:55). Test B (frozen, 224fa30) and its 6-lab fits (frozen 04:02) are
not changed by anything here, and no test-A or test-B value was used.

## Question

The diagnosis (`docs/ailsa_craig_diagnosis_20261213.md`) and the research report (`reports/Ailsa Craig diagnostic fixes.md`)
found that the transferred Gwanpua model rises too slowly, starts too high, and leaves runs of same-sign residuals. The
report traced this to one structural fact: at fast gas exchange, ethylene depends on the climacteric state f only through
f(1-f), so the predicted peak is a mirror image in time. Observed tomato peaks rise 2-5 times faster than they fall. Can a
small, pre-declared change fix this in leave-one-lab-out (LOLO) prediction?

## Method

- Harness `model/ailsa_craig/fixes_lolo.py` imports the frozen modules without editing them. 13 series, 6 labs, the step-3
  training set T22. Each fold is refitted on 5 labs (8 Latin hypercube starts, sigma refined to 1 %).
- Primary cold-start rule: the official evaluate_ac v2 gap rule (`fixes_cold_official.py`), recomputed from the saved fold fits.
  **Reproduction check: base gives the official v2 numbers exactly** (lab-mean 0.885, pooled 1.017, 90 % coverage 0.717). The
  simpler stage-pooled rule, used first by mistake, is kept as a secondary result (`comparison.csv`).
- Nested variants are reported from runs with one extra start at the base fold optimum (`*_seeded`). Without that start, hill
  and hill_lag ended in worse optima than base in some folds.
- Decision rule (plan): (a) lower lab-mean and pooled cold log-RMSE than base, (b) better in at least 4 of 6 labs,
  (c) 90 % coverage of at least 0.717, (d) lower rise-phase log-RMSE.

## Results (official cold rule; nested variants seeded)

| Variant | Extra parameter (fold values) | Training log-RMS | Lab-mean | Pooled | CRPS | 90 % cov. | Rise RMSE | Low-signal bias | Paired lab diff. vs base, mean [95 % t-CI] | Labs better |
|---|---|---|---|---|---|---|---|---|---|---|
| base (v2) | none | 0.491 | 0.885 | 1.017 | 0.578 | 0.717 | 1.272 | -1.145 | reference | |
| lag | k_lag 26-46 /d (bound 50) | 0.498 | 0.875 | 1.001 | 0.566 | 0.737 | 1.251 | -1.142 | -0.010 [-0.023, 0.003] | 5 |
| cap | m 1.6-2.5 | **0.365** | 0.913 | **0.943** | **0.540** | 0.727 | **1.182** | **-0.741** | +0.028 [-0.154, 0.210] | 3 |
| ea_prior | Ea_clim 52-55 kJ/mol | 0.493 | 0.888 | 1.020 | 0.580 | 0.717 | 1.258 | -1.136 | +0.003 [-0.023, 0.028] | 4 |
| hill | n 1.00-1.04 | 0.491 | 0.901 | 1.026 | 0.586 | 0.717 | 1.289 | -1.215 | +0.016 [-0.017, 0.048] | 1 |
| hill_lag | n 1.00-1.02, k_lag 38-50 | 0.494 | 0.885 | 1.015 | 0.574 | 0.717 | 1.264 | -1.171 | +0.000 [-0.024, 0.024] | 3 |

Per lab (cold log-RMSE, base -> cap): BTI 0.603 -> 0.588, CAN09 0.870 -> 1.168, GAM20 0.864 -> 0.821, HZAU 0.574 -> 0.591,
MA16 0.980 -> 0.762, SAL07 1.420 -> 1.550. Figure: `results/ailsa_craig_fixes/fix_variants_cold_predictions.png`.
Tables: `official_comparison.csv`, `official_per_lab.csv`, `official_paired_vs_base.csv`.

## What the results say

1. **Most variants collapse to base.** The fitted lag rate goes to its upper bound (a lag of under an hour), the Hill exponent stays
   at 1, and the Ea prior returns Ea close to its prior median. lag formally passes rules (a)-(d), but its parameter sits at the
   bound and its gain (0.010 log units, CI including zero) is the size of optimiser noise. **We do not count it as a fix.**
   The temperature result agrees with the literature (tomato colour timing gives 50-55 kJ/mol): the misfit is not an
   activation-energy problem.
2. **cap is the only change that alters the shape, and it supports the symmetry diagnosis in sample.** Letting ethylene-forming
   capacity grow with ripeness (production proportional to f^m, m about 2; ACC oxidase accumulates during ripening) breaks the
   f <-> 1-f mirror symmetry. It cuts the training log-RMS by 26 % (0.491 -> 0.365) and lowers rise-phase error and low-signal
   bias. Its seeded rerun reaches the same optimum, so the optimum is robust.
3. **Out of sample, cap does not pass.** It improves the pooled error, CRPS and the two labs with the sharpest rises (MA16 at
   25 C, GAM20), but it is worse for CAN09 (3 early points) and SAL07. The per-lab mean is +0.028 with a CI from -0.15 to +0.21,
   so it fails (a) and (b). With 6 labs, a lab-level gain of this size cannot be told apart from noise either way.
4. **Calibration.** The official v2 predictive already integrates the between-lab scale (the declared `hier` variant is
   therefore the official rule itself). The one-level nested conformal trajectory band covers 89 % of whole held-out series
   (98 % of points) for base, but its half-width is about 2.9 log units. With 5 calibration labs the guaranteed level is only 5/6.
   An honest interval at this data size is very wide.

## Decision (pre-specified rule)

No variant is adopted. Gwanpua v2 stays the model, and test B runs as frozen. cap is recorded as an **exploratory, development-only
candidate** for a future pre-declared test with more labs. It is not a result and may not be added to test B. Seven structural
or calibration variants were compared, so any single apparent winner would be expected by chance about a third of the time
under rule (b) alone.

## For the paper

- A mechanistic explanation of the misfit (time-symmetric peak at fast exchange) with in-sample support from one
  biologically motivated change, and an honest null for out-of-sample improvement with 6 labs.
- Report the per-lab metric (the project's unit) and the pooled metric together. The pooled metric favours cap and the
  per-lab metric does not, because long series dominate pooling (diagnosis correction, cfe8e52).
- Report low-signal error at several log offsets (`results/ailsa_craig_diagnostics_dev6/offset_sensitivity.csv`).

## Limits

Six labs; temperature confounded with lab; digitised data; 8 starts per fold (base reproduced exactly, and the seeded reruns
guard the nested variants); the cold-start rule was corrected after the first results were seen (logged, and the corrected rule
is the plan's own). The cap form (f^m) was chosen from the report's symmetry argument after round 1 was declared but before any
round-1 result existed.
