# Add-on T and Add-on Blend: AI audit A (code), 8 Dec 2026

AI adversarial audit by a Claude subagent: read-only, with recomputation from the saved JSON only.

**Verdict:** no defect changes either verdict. Both codes match their protocols, there is no leakage, and the decisions recompute exactly.

## Add-on T
- **Fidelity.** Plug-in point (theta[0] = log V_max, no temperature term in `mechanism.rates_at`), M2 formula and bounds, M3 penalty `[res/sigma, L^-1 g]`, GP conditional mean (recomputed to 1e-6), M0 = `p1b_shared.fit`, B1-B3, folds, score, kill rule and sensitivities all match the protocol.
- **Leakage.** None. The held-out item supplies only its design. The fold-40 fits are identical in the primary and text-bound analyses.
- **Minor deviations** (none changes the verdict):
  - (a) g is bounded at ±10 (not in the protocol; never reached).
  - (b) B3's hyperparameter bounds are not in the protocol.
  - (c) B1/B2 `np.interp` clamps rather than extrapolating in day.
  - (d) M3's shared log V_max and g are confounded, separated only by the prior. This explains part of M3's poor 20 °C extrapolation.
- **Provenance.** `addon_T.py` itself was not hashed; only the protocol was (minor).
- **Secondary check failed (needs reporting).** m(20 °C) ≥ 0.9 fails in primary folds 20, 25 and 30 (0.82, 0.73, 0.82). Teq fits at 25-28 °C, so the term suppresses production inside 25-30 °C. At 40 °C, M0 over-predicts the peak 13.6× and M2 predicts about 0×: both are wrong, in opposite directions.
- **Verdict.**
  - Rule A is not met (0.919× M0, 4/5 folds); rule B is not met (1.355×).
  - Rule A is met only in the 40 °C text-bound sensitivity, which is weak because it rests on scoring a text bound.
  - The best baseline is B3 (0.951), which M2 beats in 1/5 folds.

## Add-on Blend
- **Fidelity.** The components are rebuilt exactly. The interval score, conformal quantile, WIS, one-sided bound and exact sign-flip are all correct, and convexity holds in every barrel.
- **Leakage.** None.
- **Minor issues:**
  - (a) The reproduction check covers overall IS90 only, not per-barrel IS90.
  - (b) **The 0.5 margin is also applied to the WIS comparisons, where it is meaningless (WIS is on a scale of about 0.5). Ignore the WIS `non_inferior` flags and non-inferiority p-values.**
  - (c) `superior` is computed regardless of non-inferiority (harmless).
- **Verdict.**
  - The blend is non-inferior to F4 on IS90 (mean −0.283, one-sided upper bound 0.185 < 0.5; sign-flip p = 0.0029). It is not superior ([−0.86, 0.29]).
  - The WIS gain over F4 (9/10 barrels; two-sided upper bound −0.016) is secondary and post hoc.
  - All barrel-level intervals are optimistic because of fold dependence.
