# Ailsa Craig fix study: rules fixed before any fix is built (2026-12-13)

AI-written (Claude) under the student's overnight instruction. Committed before the literature report is read and
before any variant below is coded or fitted. Diagnosis: `docs/ailsa_craig_diagnosis_20261213.md`.

## Status of this study

Exploratory development work. It cannot change the frozen test-B protocol (224fa30, Amendment 1 59d1c9c), its model,
its comparators or its scoring. A variant that passes the rule below is proposed for a future protocol version with a
dated note. It is never scored on test A as confirmation, and no test-B value exists.

## Data and scoring (unchanged from step 3)

- Development set `testB_train6_T22_20261212` (13 series, 6 labs), leave-one-lab-out (LOLO), cold and warm start,
  exactly as `evaluate_ac.py lolo` scores Gwanpua v2 (fit tag `qss_k15_lw_b6`).
- Scale log(y + 0.1). Primary metric: mean over the 6 held-out labs of cold log-RMSE (each lab's error is the mean
  over its series, as in `score_testA.lab_err`).
- Secondary metrics, reported for every variant: warm log-RMSE, cold CRPS, 90 % and 50 % PIT coverage, rise-phase
  log-RMSE, low-signal (y < 1) bias, per-series Durbin-Watson, and the step-3 directions shape score.

## Variant budget

At most 5 variants, chosen from the literature report by these criteria, in order:
1. it addresses diagnosis finding 1, 2 or 3;
2. it adds at most 2 shared parameters;
3. it keeps the Gwanpua state structure;
4. it can be fitted with the existing least-squares code.
Each variant is named and listed in `results/ailsa_craig_fixes/variants.csv` before its first fit. Variants found
after any result is seen are labelled post hoc.

## Decision rule

A variant is a candidate improvement only if all of these hold:
- (a) its mean cold LOLO log-RMSE is lower than Gwanpua v2's (1.017 pointwise; recomputed with the same code);
- (b) it wins in at least 4 of 6 held-out labs;
- (c) its 90 % PIT coverage is no worse than Gwanpua v2's (0.717);
- (d) its rise-phase log-RMSE improves.
With 5 variants, (a) is also reported after a selection adjustment: the best variant's gain minus the spread of gains
across variants. Nothing is called significant with 6 labs.

## Calibration-only fixes

A residual-error change (AR(1) or OU errors, Student-t, combined additive and proportional error) changes the
likelihood and the intervals, not the mean curve structure. It is judged on (c), CRPS and interval width, with (a) and
(b) reported. Interval methods that use held-out labs (leave-one-group-out conformal) are scored nested inside LOLO, so
the held-out lab never calibrates its own interval.

## Reporting

Every variant tried, including failures, goes into the variants table and the deviations log. The method-evaluation
process applies: run fold-honestly, full evaluation against the hardest baseline, an independent critique, fixes,
commit and push.
