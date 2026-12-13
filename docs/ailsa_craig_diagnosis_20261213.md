# Ailsa Craig: what the diagnostic battery says is wrong (2026-12-13)

AI-written (Claude), under the student's overnight instruction. Source tables: `results/ailsa_craig_diagnostics_dev6/`
(script `model/ailsa_craig/diagnostics_dev6.py`). Data: 6-lab development LOLO of fit `qss_k15_lw_b6` (13 series,
99 points, cold start unless stated). The 4 test-A headline series are part of this set, so anything about them is
post hoc with respect to test A. With 6 labs, every number is descriptive.

## Findings, strongest first

1. **The rise is too slow and starts too high (structural).** In every series with a rise, the fitted log-efflux
   rise slope is about 0.3-0.5 of the observed one (for example MA16-F1-MG1 0.28 vs 0.57 per day; BAR12 0.24 vs 0.61;
   SAL07 0.23 vs 0.49). Rise-phase points have the largest error (log-RMSE 1.27 against 0.80 in the fall), bias
   -0.34 (over-prediction), and 28 % of rise PITs are below 0.05. Low-signal points (y < 1 uL/kg/h) are the worst
   (log-RMSE 1.60, bias -1.15): the model puts too much ethylene before the climacteric. First-point residuals are
   -2.7, -2.2, -1.6 (MA16) and -1.1 (BTI). The fitted Km_clim (5.7e-4 mol/m3, 28 times below avocado's 0.016) makes
   the ethylene feedback saturate almost at once, so f follows a near-plain logistic at rate kclim. That logistic
   cannot produce the observed sharp onset after a low plateau.
2. **Peaks are asymmetric; the model's are not.** Observed rise slopes (0.5-0.8 per day on the log scale) are 2-5 times
   the fall slopes (-0.07 to -0.32). The tail extension (g = f(1-f)^b) was tried on the 4-lab set and did not help
   enough to be kept.
3. **Errors are systematic, not noise.** Durbin-Watson is 0.04-0.26 for 7 of 13 series (lag-1 autocorrelation up to
   0.95). Nominal 90 % intervals cover 72 % (PIT tails: 11 % below 0.05, 17 % above 0.95). The likelihood treats points
   as independent, so sigma and the intervals are too narrow, and long runs of same-sign residuals pull the fit.
4. **Temperature cannot be separated from lab.** 25 C is only MA16 (bias -0.77, over-prediction); 20 C is SAL07,
   GAM20 and CAN09 (bias +0.67, under-prediction). The fixed avocado Ea_clim = 59 kJ/mol may be too high for tomato
   (it would over-predict at 25 C relative to 20 C), but with one lab per temperature this is not identifiable from
   these data. Only a within-lab multi-temperature experiment (test C) can settle it.
5. **Pointwise accuracy is no better than naive.** Overall cold log-RMSE: Gwanpua v2 1.017, Naive 1.068, Template 1.010,
   Gwanpua v1 0.965 (pooled over points; see the correction below). Gwanpua v2 has the best rank on shape-type scores in the step-3 directions table but not on
   pointwise error. This matches test A (better curve shape, not better level).
6. **What is fine.** Fold-to-fold parameters are stable (CV 2-13 %; kclim 2 %). Fifty of 100 random starts reach the
   best cost. The stage gaps (MG 0.12, late MG 0.33, BR+ 0.47) are ordered as expected.

> **Correction (2026-12-13, 03:05, AI-written).** The figures in finding 5 pool all held-out points. The project's
> scoring unit is the lab (mean over labs of each lab's mean series log-RMSE, as in
> `lolo_qss_k15_lw_b6_summary.csv`). On that metric Gwanpua v2 is best: v2 0.885, v1 0.902, Naive 0.976,
> Template 1.052 (series-mean: 0.852, 0.859, 0.947, 0.910). Pooling over points lets the long MA16 and GAM20
> series dominate. Finding 5 should read: "pointwise (pooled) accuracy is close to naive; per-lab accuracy
> beats naive and the template". The ranking holds at log offsets c = 0.01, 0.1 and 0.3; at c = 1 the template
> moves ahead of naive (`results/ailsa_craig_diagnostics_dev6/offset_sensitivity.csv`). The fix study reports both
> the pooled and the lab-mean metric, and a variant must beat v2 on both.


## Questions for the literature review

- Q1 onset: how do published tomato or climacteric models get a low plateau then a sharp autocatalytic rise
  (system 1 to system 2 switch, Hill-type positive feedback, ACC synthase/oxidase states, competence or threshold
  models, delays), and with how few extra parameters?
- Q2 asymmetry: what mechanisms give a fast rise and slow decline (substrate depletion, ACO decline, enzyme decay)?
- Q3 discrepancy: how to calibrate a mechanistic ODE with autocorrelated misfit and few groups (AR(1) errors, Gaussian
  process discrepancy, conformal or leave-one-group-out intervals), without hiding structural error?
- Q4 temperature: what tomato ethylene activation energies or Q10 values are published, and how to use them as
  informative priors when temperature is confounded with lab?
- Q5 low levels: detection limits of ethylene assays, censored likelihoods, and the effect of the log offset.

Any fix found is a new, labelled development variant. It is scored on development LOLO only, under the
method-evaluation process. It cannot change the frozen test-B protocol or comparator set; a fix that wins would be
proposed for a future protocol version with a dated note.
