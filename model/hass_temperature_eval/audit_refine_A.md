# Audit A: refinement test part A (leave-one-data-set-out)

Independent, adversarial audit, 10 Dec 2026. AI-written (Claude). No existing file was edited and run_lodo.py was not
rerun. All checks used the saved results plus small scratch scripts that import the frozen code (they live outside the
project and write nothing into it).

## 0. Freeze and provenance

- **Hashes match.** The SHA-256 of `protocol_refine.json`, `lodo.py`, `refine_models.py` and `run_lodo.py` all equal
  the values in `protocol_refine_hashes.json`.
- **Timestamps fit the stated order:** code 23:05, protocol 23:06:14, hash file 23:06:15, `results/lodo.json` 23:09:35.
- **The freeze is only self-attested.** The whole folder is untracked in git (`?? ./`), so nothing external proves that
  no earlier scored run existed. `refine_models.py` and `run_lodo.py` were last edited 50 s before the freeze, and
  `lodo.py` still calls itself "DRAFT". Commit the frozen files and the results, as separate commits, so the order can
  be checked.
- **`run_lodo_sens.py` is not hashed.** It was written at 23:10, after the main results (23:09). The analyses were
  pre-listed in the protocol, but their code was not frozen. This is minor; say so in the write-up.

## 1. M1 maths (hierarchical sensitivity)

- **Marginal covariance: correct.** With y = g·s0 + (Z∘g)·u + e, where s0 ~ N(1, 0.12²), u_j ~ N(0, τ²) and
  e ~ N(0, σ²I), Cov(y) = 0.12²·g gᵀ + τ²·Gz Gzᵀ + σ²·I. The mean is g. This is what the code builds.
- **Posterior of s0: correct.** m = 1 + cᵀΣ⁻¹(y − g) and v = 0.12² − cᵀΣ⁻¹c, with c = 0.12²·g. I checked this against
  an independent joint-precision calculation over (s0, u₁…u_k) at two (τ, σ) grid points in all 3 folds. Mean and SD
  agree to 4 decimals, and Σ agrees to 1e-17.
- **The log-likelihood drops the −n/2·log 2π constant.** That is harmless because it cancels in the grid weights.
- **Predictive for a new data set: correct and complete.** Each draw samples (τ, σ) from the grid posterior, then
  s0 ~ N(m, v), then s_new = s0 + τ·z, then ln r = s_new·g + σ·ε. That covers s0 uncertainty, between-set τ and
  residual σ.
  - ε is the same vector for every point. This does not affect per-point marginal scores, but the draws must not be
    used as a joint predictive.
- **Grid range is adequate.** Posterior mass above τ = 0.6 is under 0.25%, and mass in the last 10 cells of each axis
  is under 1e-6. σ has no mass near either end.
  - 12-22% of the τ mass sits in the first 3 cells (τ ≤ 0.025). That is the natural boundary at 0, not truncation: the
    first grid point, 0.005, sits about half a cell from 0.
  - **The data cannot exclude τ = 0.** The τ posterior means (0.10-0.15) sit only modestly below the prior mean
    (0.20). With 3 training groups, one of them Xavier's single point, the τ part of the interval is mostly
    prior-driven. The sensitivity runs confirm this: with τ prior scale 0.15 coverage is 0.8; with 0.5 it is 1.0.
- **Not a bug, but must be stated: M1 throws away M0's mechanism-parameter draws.** It uses only the central factor g
  and replaces all parametric uncertainty with empirical (s, σ) scatter.
  - Because σ is homoscedastic, M1's interval does not shrink near T_ref: at 18 vs 21 °C it is 0.49 wide against M0's
    0.16.
  - Because it drops the draws, it also drops M0's storage-ripened draws (ratio exactly 1.0 at Nthai). That is where
    much of M1's narrower Nthai interval comes from (see 5).
  - Also, with s0 ~ N(1, 0.12²), M1's central is about M0's central (s0 posterior mean 0.96-1.01). Its MAE being
    "NO WORSE" is close to built in.

## 2. Leakage

- **No direct test-fold leakage found.**
  - The Xavier 10 °C point is added with `train_only=True` and is excluded from every test set. Xavier is never a fold.
  - FIT-T3 was fitted only on Xavier 10/20, and M2 only uses it as a fixed input, so no test-fold data enter M2.
  - M3's Tb uses training points only. Its upper bound (min training T − 1, i.e. 8-9 °C) is not binding: Tb = 3.9-4.1.
  - M0 is frozen and is not refit.
- **The real leakage is at the design level.** The protocol acknowledges that this is post hoc, but the specific
  channels should be named.
  - (a) The "clean" test set was defined after seeing where M0 failed: the 24/27 °C "artefact", the late batch, and
    ≥30 °C. That favours M0 in every comparison.
  - (b) M1's priors (τ scale 0.25, s0 SD 0.12) and the choice of M2 and M3 came after EVALUATION.md had shown the
    per-set Q10 spread (1.2-3.1) for all folds.
  - (c) The interval-only candidate exists because the full-data evaluation had shown M0's Hopkirk miss.

  None of this is an LODO bug, but "leave-one-data-set-out" must not be read as out-of-sample in the usual sense.

## 3. Decision rules

- **The code implements the frozen rules exactly.** IMPROVES needs every fold lower and a gain of at least 0.02.
  NO WORSE needs gain > −0.02, which also covers "better without beating every fold". The interval rule is IS90 lower
  in at least 2 of 3 folds. One tiny edge: a gain of exactly −0.02 counts as WORSE in code but "within 0.02" in words.
  It is irrelevant here.
- **The recomputed labels match:**
  - M1: gain −0.003, NO WORSE.
  - M2: gain −0.016, NO WORSE.
  - M3: gain −0.011, NO WORSE.
  - M1 intervals: lower in Hopkirk and Nthai, higher in Erickson, so TRUE.
- **What the labels hide:**
  - M1's MAE is higher than M0's in all 3 folds (0.063/0.166/0.112 vs 0.059/0.166/0.106). For Hopkirk the gap is in
    the 4th decimal.
  - M3 is higher in all 3 folds (0.067/0.185/0.112).
  - M2 is higher in 2 of 3 (it is better only on Nthai).
  - The 0.02 margin is about 18% of M0's macro MAE, which is a generous non-inferiority margin.

  The honest summary is that no candidate improved point accuracy, and M0 had the lowest fold MAE in 8 of 9
  candidate-fold comparisons.

## 4. Interval score formula

- **The formula is correct.** `(hi − lo) + 20·max(lo − y, 0) + 20·max(y − hi, 0)` on the log scale is the standard
  Gneiting-Raftery interval score with α = 0.1 (2/α = 20).
- **Minor points:**
  - The quantiles are taken on the ratio scale and then logged. Linear-interpolated quantiles do not commute exactly
    with log, but the difference is negligible at 4000 draws.
  - The sample-CRPS formula, E|X − y| − ½E|X − X′| via sorted draws, is also correct.

## 5. Is "M1 IS90 better" driven by one point? Yes.

Per-point IS90 from `results/lodo.json` (M1 − M0; negative means M1 is better):

| Point | M0 IS90 | M1 IS90 | M1 − M0 |
|---|---|---|---|
| Erickson 9 | 1.095 | 0.973 | −0.121 |
| Erickson 12 | 0.732 | 0.732 | 0.000 |
| Erickson 15 | 0.371 | 0.582 | +0.210 |
| Erickson 18 | 0.160 | 0.492 | +0.332 |
| Hopkirk 15 | 0.460 | 0.440 | −0.019 |
| **Hopkirk 25** | **1.989 (miss)** | **0.582 (miss)** | **−1.407** |
| Nthai early 16 | 0.691 | 0.477 (miss) | −0.214 |
| Nthai early 25 | 0.386 | 0.428 | +0.041 |
| Nthai mid 16 | 0.691 | 0.450 | −0.242 |
| Nthai mid 25 | 0.386 | 0.428 | +0.041 |

- **One point carries the whole advantage.** The total difference is −1.378. The Hopkirk 25 °C point alone gives
  −1.407, which is more than 100% of it.
  - Without that point, mean IS90 is 0.552 for M0 and 0.556 for M1, so M1 is slightly worse.
  - Point by point the result is 5 wins and 5 losses.
- **Neither model covers Hopkirk 25 °C.** M0 misses it by 0.083 log units; M1 misses it by 0.010. So the gain rests on
  how far a single AI-digitised point sits outside two intervals. Mean miss penalty is 0.167 for M0 against 0.022
  for M1, and mean widths are nearly equal (0.529 vs 0.536).
- **The Hopkirk fold "win" is that one point.** The Nthai fold "win" comes from narrower intervals: M1 drops the
  storage-ripened draws that push M0's Nthai interval ends to exactly 1.0. M1 then misses Nthai early 16 °C, and
  coverage falls from 0.9 to 0.8.
- **CRPS barely differs** (0.0741 vs 0.0761).
- **The rule outcome is fragile.** It survives the listed sensitivity runs, but in each of them the Hopkirk fold win
  rests on the same point.

## 6. diag_hold conclusion ("failure 2 is mostly a temperature-range confound"): not supported as stated

- **The model-only finding is supported.** With central parameters the model barely ripens during either hold. The
  figures match `results/diag_hold.json`: f 0.240 → 0.241; firmness 62.9 N after 10 d and 59.4 N after 28 d; 0% and
  12.5% of draws at ≤ 15 N. That refutes the original mechanism story, "the model ripens too much in storage", for the
  central prediction.
  - Caveat: diag_hold runs the c = 0.0 chamber only. M0's intervals pool c = 0.0 and c = 0.1, and the main body still
    says "13-23% of draws ripen fully", which disagrees with 12.5%.
- **The quoted numbers recompute correctly** from `results/points.csv` (medians of implied Q10, clean points):
  - after storage: observed 2.19, model 1.87, n = 6;
  - no storage: observed 2.40, model 2.38, n = 4;
  - all cold-side: observed 2.62, model 2.26.
- **The inference is wrong.** The addendum says the after-storage comparison is confounded because it mixes warm and
  cold points. It then compares the mixed after-storage median (2.19) with the cold-only no-storage median (2.40). That
  is the same confound. Stratifying properly:

  | Clean subset | n | Observed Q10 (median) | Model Q10 (median) | Mean signed ln error |
  |---|---|---|---|---|
  | No storage, cold (Erickson) | 4 | 2.40 | 2.38 | −0.021 |
  | After storage, cold (Hopkirk 15, Nthai 16 ×2) | 3 | **2.95** | 2.04 | **+0.132** |
  | After storage, warm (25 °C ×3) | 3 | 1.40 | 1.61 | +0.049 |
  | No storage, warm | 0 | — | — | — |

  - On the cold side, where the comparison is possible, the gap is near zero without storage and large after storage.
  - Correcting for side makes the storage-associated gap larger, not smaller.
  - "Cold-side sensitivity a little too weak" (failure 3) comes entirely from the 3 after-storage points. Erickson's
    cold points are fine.
  - Failures 2 and 3 are therefore the same thing.
- **Storage cannot be tested here anyway.** Storage is perfectly confounded with data set: Erickson has no storage,
  while Hopkirk and Nthai both do. No warm no-storage clean point exists. A storage effect, a data-set/batch effect,
  and noise in the single shared reference can't be told apart.
  - Hopkirk shows positive errors at both 15 and 25 °C, and Nthai early does too. That pattern looks like a
    reference-day shift, which implied Q10 cannot show.
  - The correct conclusion is "undetermined (confounded with data set); n = 3 cold after-storage points". It is not
    "mostly a confound, not a storage effect".
- **Implied Q10 is a noisy summary here.** For 3-4 °C gaps the exponent is 2.5-3.3, so small ratio errors move Q10 a
  lot. Signed ln errors are the better summary.
- **Other wording errors:**
  - "Observed cold-side Q10 about 2.2-3.1; model 2.0-2.3": the actual ranges are 1.81-3.10 and 2.04-2.84.
  - "Clean points still span about 1.8 to 3.1": all clean points span 1.14-3.10; 1.8-3.1 is the cold side only.
  - "Naturally lower (about 1.6)": a fixed-Ea Arrhenius rule does not drop from about 2.3 to 1.6 between 15 and
    25 °C. The drop comes from the mechanism, so "naturally" is wrong.
  - "Matches the literature: storage does not change Q10" is unsourced in EVALUATION.md. I did not verify it, and it
    is not supported by the data here.
- **This also weakens a protocol premise.** `protocol_refine.json` says "no storage-phase change is justified by these
  data". It is better put as "these data cannot identify one".

## 7. Overclaiming and wording

- **"All NO WORSE"** should be reported with the fold detail: M1 and M3 have higher MAE in all 3 folds, M2 in 2. No
  point-forecast refinement helped, and "no worse" here means within a generous 0.02 margin, not equivalence.
- **"M1 intervals preferred"** is literally true under the frozen rule. It must say that the result rests on one
  digitised point (Hopkirk 25 °C), that it is 5-5 per point, that coverage fell 0.9 → 0.8, that CRPS is equal, and
  that it disappears without that point.
- **Avoid describing M1 as giving "honest intervals including between-data-set variation".** τ is mostly prior-driven
  with 3 groups, and M1 drops the mechanism's own parameter uncertainty.
- **"M3 thermal time (Tb ~4 °C)"** is fine as a fitted value, but it must not be read as a biological base temperature
  estimate. It is 1 parameter fitted on about 7-9 points, and it is worse in every fold.
- **The coverage numbers (0.90 vs 0.80)** should carry the protocol's own caveat that n = 10 in 3 groups cannot
  establish calibration.
- **Correct EVALUATION.md main body for failure 2.** It still gives the retracted mechanism ("13-23% of draws ripen
  fully"). Point it to the addendum, and correct the addendum as described in 6.

## Verdict

- **The code is sound.**
  - M1's marginal likelihood, the s0 conditioning and the new-group predictive are mathematically correct.
  - The grid is adequate.
  - There is no test-fold leakage, the IS90 and CRPS formulas are standard, and the frozen decision rules were applied
    exactly.
- **The interpretation needs correcting.**
  - The M1 interval "preference" is a one-point result.
  - Every candidate is numerically worse than M0 on point accuracy.
  - The diag_hold re-diagnosis reverses what the stratified data show.

## Required corrections

1. When reporting the M1 interval decision, add the per-point breakdown, the result without Hopkirk 25 °C (0.552 vs
   0.556), the 5-5 split, the coverage drop to 0.8 and the CRPS tie. Call it fragile; do not adopt M1 intervals on
   this evidence alone.
2. Report the fold-level MAE direction next to "NO WORSE": M1 and M3 are worse in 3/3 folds, M2 in 2/3. State that no
   candidate improved point forecasts.
3. Rewrite the EVALUATION.md addendum's "mostly a confound, not a storage effect".
   - Keep the model-only finding: the model barely ripens during the hold.
   - Replace the inference with the stratified table above. After storage the cold-side gap is larger (+0.13 vs
     −0.02). Storage is fully confounded with data set, so the question is undetermined.
   - Merge failures 2 and 3.
   - Fix the quoted Q10 ranges (1.81-3.10 / 2.04-2.84; 1.14-3.10 for all clean points), and drop "naturally" and the
     unsourced literature claim, or cite it.
4. Change `protocol_refine.json` "not_tested_here.cold_storage_term" wording in any write-up to "these data cannot
   identify a storage effect". Do not edit the frozen protocol; note the correction in the report instead.
5. Fix the EVALUATION.md main body's "13-23%" figure. Either reconcile it with diag_hold (12.5% at c = 0.0) or run
   diag_hold for c = 0.1 as well.
6. Name the design-level, post hoc channels explicitly: the clean set was chosen after seeing M0's errors, and M1's
   priors and the candidate list came after the per-set Q10 spread was seen.
7. Describe M1 accurately: it replaces the mechanism's parameter uncertainty with empirical scatter, its τ is mostly
   prior-driven, and its interval does not narrow near T_ref.
8. Provenance: commit the frozen files and the results in separate commits. Note that `run_lodo_sens.py` was written
   after the main run and is not hashed.
