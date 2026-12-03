# Stage 3 audit: mechanistic fit and leave-one-lab-out validation (2026-12-02)

Verdict: **fit PASSES; predictive gate FAILS against the empirical baseline.** Locked test sets
A and B have NOT been scored (they stay locked until the model choice is final).

## Fit (main variant `qss_k15`: steady-state start, kdiff = 15 d-1 at 25 C, Ea_clim = 59 kJ/mol fixed)
- 55 starts, 12 reached the best cost; log-scale residual sigma 0.45 (0.59 before the steady-state start).
- Shared estimates with 95% profile-likelihood intervals (grid step x1.65, so intervals are coarse):

| Parameter | Estimate | 95% profile CI | Note |
|---|---|---|---|
| Vmax (mol m-3) | 0.100 | 0.061-0.165 | identifiable |
| kclim_ref (d-1, 283 K) | 0.174 | 0.105-<0.29 | identifiable (upper limit within one grid step) |
| Km_clim (mol m-3) | 3.8e-4 (~9 uL/L) | 5.1e-5-1.7e-3 | weakly identifiable (factor ~30) |
| kdiff (d-1 at 25 C) | 15 (fixed) | - | not separable from Km_clim (collinearity 29.7); 10 and 25 give the same fit quality |
| Ea_clim (J/mol) | 59 000 (fixed) | free fit 36 900, CI 1 800-100 000 | not identifiable from 20-25 C data; kept at the transferred value |

- Leave-one-lab-out fold estimates are stable: Vmax 0.089-0.113, kclim_ref 0.165-0.187.
- Fitted f_clim,0 orders correctly with harvest maturity within both multi-stage studies
  (GAM20 MG 0.16 < BR 0.19 < EO 0.20; MA16 MG1 0.11 < MG2 0.14 < MG3 0.16; CAN09 red ripe 0.40).

## Leave-one-lab-out prediction (8 labs, equal weight per lab, log(y+0.1) RMSE)

| Model | Cold start (new lab, no data) | Warm start (first 2 points known) |
|---|---|---|
| Mechanistic, Ea fixed | 1.62 | 0.76 |
| Mechanistic, Ea free | 1.37 | 0.79 |
| Naive | 0.88 | 1.32 |
| Empirical asymmetric template (shift + scale) | 0.95 | **0.56** |

- Warm start: mechanistic beats naive in 12/13 series, beats the template on GAM20 MG/EO and LI20, and
  loses on YOK09, MA16 MG2/MG3 and CAN09 MG.
- Cold start: mechanistic is worst, because a new lab's harvest maturity (f_clim,0) is unknown and a
  small f0 error moves the peak by days (SAL07 predicted day 0, observed day 6).

## Why (logical check)
1. **Structural:** with fast ethylene exchange, Gwanpua Eq. 2 makes efflux proportional to df/dt of a
   logistic, a time-symmetric peak. The pooled data peak asymmetrically: the template fits a rise SD of
   1.5 d and a decline SD of 7.2 d. The model cannot produce the slow tail. This matches the research note
   that tomato system-2 ethylene is shut down at ACC oxidase after the peak, which the avocado model does
   not include.
2. **Data:** cold-start prediction needs a maturity covariate (DPA at harvest, colour at harvest) that most
   papers do not report consistently.

## Decision needed (project rule: keep the Gwanpua architecture unless shown inconsistent)
- Option 1: keep the Gwanpua structure unchanged; try the Stage 4 additions within it (hierarchical
  maturity covariates; stacking with the empirical curve; shrunk residual GP), judged by the pre-set rule.
- Option 2: test one minimal, labelled extension for tomato (post-peak loss of ethylene-forming capacity),
  justified by this audit, validated by the same leave-one-lab-out protocol, then Stage 4.
Locked tests are scored once, after this choice.
