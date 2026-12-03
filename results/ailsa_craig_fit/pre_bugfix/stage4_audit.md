# Stage 4 audit: extensions and ML additions (2026-12-02, evening)

All comparisons use the same 8 leave-one-lab-out folds, equal weight per lab, log(y+0.1) RMSE.
Decision rule (pre-set): gain >= 10% of parent error, lab-bootstrap 95% CI excluding 0, >= 6/8 labs
improved, no lab worse by > 3x the margin, beats its shuffled control. Locked tests still NOT scored.

## Results (mean per-lab log-RMSE)

| Model | Warm start (first 2 points known) | Cold start (new lab) |
|---|---|---|
| Naive | 1.323 | **0.883** |
| Empirical asymmetric template | 0.562 | 0.953 |
| Gwanpua (current, `qss_k15`) | 0.763 | 1.624 |
| + extension "ripe" (p_ripe * f in Eq. 2; in-sample sigma 0.34) | 0.806 | 0.941 |
| + extension "tail" ((1-f)^b in Eq. 1; in-sample sigma 0.36) | 0.923 | 1.587 |
| **Gwanpua + stacking with template** | **0.536** | 1.009 |
| Gwanpua + residual kernel ridge | 0.599 | 0.905 |
| Control: kernel ridge, shuffled targets | 0.783 | 1.769 |

## Decisions under the rule (vs current Gwanpua)
- **Stacking, warm start: WORKS** (+0.227, CI 0.059-0.417, 6/8 labs; Gwanpua weight 0.25-0.35 in every
  fold, so a genuine blend). It is also slightly better than the template alone (0.536 vs 0.562; not a
  10% gain, so "comparable").
- Residual kernel ridge: warm "promising, unconfirmed" (CI includes 0); **cold WORKS vs Gwanpua** (+0.719,
  7/8 labs) but still not better than naive.
- Extension "ripe": cold +0.683 (7/8 labs, CI excludes 0) but LI20 worsens by 0.665 (> 3x margin) -> fails
  the no-harm criterion; warm no gain. Extension "tail": fails (better in-sample, worse out-of-lab = overfit).
- Shuffled control gives no gain in either task: the residual-ML gains are not artefacts of the pipeline.

## Interpretation
- With 2 early points, the best verified predictor is a 25-35% Gwanpua / 65-75% empirical-curve blend.
- For a brand-new lab with no data, nothing beats the naive constant: harvest maturity is not known and
  drives peak timing. This is a data limitation, not something ML can fix without a maturity covariate.
- The Gwanpua structure's symmetric peak remains the main mechanistic limitation; neither one-parameter
  extension fixed it robustly across labs.

## Next (in order)
1. 10:01 PM: deep-research critique of every method decision (scheduled), before any test scoring.
2. Apply agreed fixes, re-run only what changes, then score locked test sets A and B once.
