# Independent audit B: refinement study, part A (LODO of M0-M3)

AI-written (Claude), 10 Dec 2026. Independent audit: the code and data were read and re-checked before the
project's conclusions. No existing file was edited. The check scripts are kept outside the project (scratchpad
`auditB/audit_check.py` and `auditB/pooling_check.py`). They import the project modules read-only and do not
call `run_lodo.main()`, so `results/` was not overwritten.

## Verdict in one paragraph

The code is correct. M1's posterior and predictive match two independent samplers. M3's fit is interior and
properly bounded. The interval score, coverage and CRPS are computed correctly. The frozen hashes verify.

The conclusions only partly follow:
- **"No refinement beats the frozen factor on point error"**: true, but it should say "indistinguishable". It
  should not say "no worse" as if non-inferiority had been shown.
- **"Hierarchical intervals better by interval score"**: does not hold as worded. The whole pooled gain comes from
  one point (Hopkirk 25 °C). A version with no between-data-set term (τ = 0) scores better still, so the gain comes
  from adding residual noise, not from the hierarchy. Coverage also fell from 0.9 to 0.8.
- **"Failure 2 is mostly a confound"**: contradicted by a comparison matched on temperature side.
- **"Heat failure is an endpoint mismatch"**: a reasonable hypothesis and declared range, not a demonstrated finding.

**Status: PASS on implementation. CONDITIONAL on conclusions:** the wording must change (see "Required corrections").

## 1. Implementation checks

### (a) M1 hierarchical model

I read `_hier_posterior` line by line:
- **Marginal covariance**: Σ = sd_s0²·g gᵀ + τ²·(Z∘g)(Z∘g)ᵀ + σ²I, with mean g (because s0 has prior mean 1).
  This is the correct marginal of y = s_j·g + e with s_j = s0 + u_j.
- **Posterior of s0**: Cov(s0, y) = sd_s0²·g, and the Gaussian conditioning is correct.
- **Priors**: the half-normal priors are evaluated on an evenly spaced grid, so no Jacobian is missing.
- **Predictive**: for a new data set, s_new = s0 + τ·z with s0 drawn from p(s0 | y, τ, σ). This is the correct
  new-group predictive. The held-out set's own s_j is never used.

**Independent check.** I ran two methods that share no algebra with the code, on all three folds:
1. Random-walk Metropolis over (log τ, log σ, s0, s_j), 400k iterations, about 17.5k kept;
2. Importance sampling from the prior, 3M draws, effective sample size 87k-388k.

Predictive 5 / 50 / 95% ratio quantiles:

| Held-out point | Code (grid) | Metropolis | Importance sampling |
|---|---|---|---|
| Hopkirk 25 °C | 0.629 / 0.764 / 0.926 | 0.634 / 0.765 / 0.926 | 0.633 / 0.765 / 0.927 |
| Erickson 9 °C | 2.167 / 3.535 / 5.737 | 2.224 / 3.510 / 5.611 | 2.213 / 3.532 / 5.707 |
| Nthai early 16 °C | 1.122 / 1.413 / 1.760 | 1.135 / 1.413 / 1.756 | 1.130 / 1.410 / 1.766 |

The posterior summaries also agree:
- s0 mean: 1.006 / 1.001 / 0.965 (code) against 1.006 / 1.003 / 0.974 (Metropolis);
- τ median: 0.126 / 0.126 / 0.075 against 0.127 / 0.129 / 0.072.

All differences are within Monte Carlo error (at most about 2% at the 5% tail). Grid truncation is negligible: the
posterior mass at τ > 1 is below 3e-6, and below 3e-6 at either edge of the σ grid.

**Points to note, not bugs:**
- **The τ posterior mostly echoes its prior.** The posterior median is 0.07-0.12 against a prior median of 0.17.
  With 3 training groups this was expected and is stated in the notes.
- **The same residual draws are reused for every held-out point.** `eps` is shared, so the residuals of points in one
  held-out set are perfectly correlated. Per-point scores are unaffected. Any future per-group joint score (joint log
  predictive density, "all points inside") would be wrong, so draw a separate residual for each point first.
- **M1 uses only the central factor.** It drops M0's parameter uncertainty, so its intervals are purely empirical.

### (b) M3 thermal time

- **The fit is well behaved.** The loss is on the log ratio. The bounds are [-15, min(training T, Tref) − 1], which is
  8 °C, or 9 °C when Erickson is held out. A 2000-point grid confirms the bounded optimiser found the global minimum
  in every fold: Tb = 4.14, 4.03 and 3.89 °C, all interior. The loss at either bound is 5-30× larger. No held-out
  T falls below Tb, so the `inf` branch is never reached.
- **It is not an informative competitor.** With Tb ≈ 4 °C, M3 reproduces M0 to within about 3% at 9, 15, 16, 18 and
  25 °C (the largest gap is at 12 °C: 2.14 vs 2.28). In other words, the mechanism already behaves almost exactly
  like a degree-day rule with base about 4 °C over 9-25 °C.
- **It is not the method the report proposed.** The report's rank-2 method is a *post-storage* base-temperature rule,
  transferred Hopkirk ↔ Nthai. M3 is a single global rule, so the study did not test that hypothesis. The rank-3
  method was meant to use a *fold-refitted* rule; M2 uses the fixed Xavier FIT-T3. That is legitimate, because Xavier
  is never held out, but it is a different method from the one recommended.

### (c) Scoring

- **Interval score**: IS90 = width + (2/0.1)·(miss distance), on the log scale. Correct.
- **Coverage**: inclusive at both ends. Correct.
- **CRPS**: `crps_samples` is the standard sample formula mean|X − y| − 0.5·mean|X − X′|, written in sorted form.
  Numerical integration of ∫(F − 1{t ≥ y})² dt agrees to 1e-4 at every point (pooled 0.0761 for M0 and 0.0741 for M1
  by both methods).
- **Reproduction**: MAE, coverage, IS90 and CRPS in `results/lodo.json` reproduce exactly. The decision arithmetic is
  correct: macro MAE gains are −0.003 (M1), −0.016 (M2) and −0.011 (M3), all inside ±0.02, hence "NO WORSE".

Minor issues in the M0 comparator, inherited from `eval_all`:
1. **Slow draws are dropped.** `draws_ratio` drops non-finite draws: 103 of about 800 at 9 °C and 34 at 12 °C. These
   are presumably the slowest draws, so M0's upper tail on the cold side is truncated.
2. **A point mass at ratio 1.0 for Nthai.** 18-19% of M0's Nthai draws sit exactly at 1.0 (draws that ripen during the
   28-d hold). This makes M0's Nthai 16 °C intervals wide (0.69 vs 0.45 for M1) and is part of why M1 "wins" the Nthai
   fold.
3. **The central value and the draws come from different runs.** The central value is the chamber-0.0 central run; the
   draws pool chamber 0.0 and 0.1. The central value is not the median of the draws (PIT is 1.0 at Hopkirk 25 °C).

### Protocol freeze

- **The hashes match.** SHA-256 of `protocol_refine.json`, `lodo.py`, `refine_models.py` and `run_lodo.py` all match
  `protocol_refine_hashes.json`.
- **The freeze order is unconfirmed.** The whole folder is untracked in git, so the order rests only on file times:
  protocol at 23:06:14, `results/lodo.json` at 23:09:35. A draft `lodo.py` existed from 22:37, and nothing shows
  whether `run_lodo.py` was run before the freeze. Commit the folder so the order has independent evidence.
- **Not hashed**: `run_lodo_sens.py` (written 23:10, after the main results) and the results files.

**The protocol dropped items the project's own design notes required.** `between_batch_sensitivity.md` and the report
called for:
- a complete-pooling baseline (one s, no τ);
- a half-t4(0.2) prior run;
- per-group joint scores;
- a conformal check;
- a success rule of "better interval score in 2 of 3 folds **and held-out coverage nearer 90%**".

The protocol kept only the interval-score half of that rule. Under the report's own rule, M1 **fails**: coverage fell
from 0.9 to 0.8.

**The τ prior was tuned on the test data.** The notes chose the prior so that a new data set's implied Q10 "brackets
the clean-point range 1.8-3.1". That range was computed from all four data sets, including each held-out set. The notes
themselves say: "if you calibrate the prior on all 4 sets, say so and treat LOGO as optimistic". The protocol does
not say so.

## 2. Do the conclusions follow?

### "No refinement beats the frozen factor on point error": follows, but reword

- **Numbers**: macro MAE is M0 0.110, M1 0.113, M3 0.121 and M2 0.127. No model beats M0 in all folds.
- **One fold win**: M2 does beat M0 on the Nthai fold (0.093 vs 0.106).
- **"NO WORSE" is only the protocol label.** The other three models are all slightly worse in number. It does not
  show non-inferiority. Pointwise, the M2 − M0 differences have an SD of about 0.05. Even ignoring clustering, a 90%
  interval on the mean difference is about ±0.03, wider than the 0.02 margin. With clustering, it is wider still.
- **Correct reading**: the refinements are indistinguishable from the factor; none improved it.

### "Hierarchical intervals better by interval score": does not follow as worded

1. **One point carries the whole result.** Per-point IS90 differences (M1 − M0) are:
   −0.12, 0.00, +0.21, +0.33 | −0.02, **−1.41** | −0.21, +0.04, −0.24, +0.04.
   Dropping only Hopkirk 25 °C turns the pooled mean difference from −0.138 to **+0.003**, so M1 is then slightly
   worse. The Hopkirk "fold win" is that single point.
2. **The hierarchy is not what helps.** Running the same code with τ fixed near 0 (complete pooling, which keeps σ)
   gives:

   | Model | IS90 | CRPS | Coverage | Mean width |
   |---|---|---|---|---|
   | M0 | 0.696 | 0.0761 | 0.9 | 0.53 |
   | M1, hierarchical | 0.558 | 0.0741 | 0.8 | 0.54 |
   | M1 with τ = 0 | **0.515** | **0.0721** | 0.8 | 0.45 |

   The τ = 0 version also passes the "2 of 3 folds" rule (Erickson and Hopkirk). The gain therefore comes from adding
   a residual-noise term σ, which widens intervals near the reference temperature, where Hopkirk 25 °C sits
   (g = −0.27, so the τ contribution there is about 0.03 against σ about 0.1). The between-data-set term adds nothing
   measurable on these data.
3. **Coverage fell** from 9/10 to 8/10. The 95% Clopper-Pearson ranges are [0.55, 1.00] and [0.44, 0.97], so neither
   is informative.
4. **The CRPS gain is tiny**: 0.0741 vs 0.0761, with 7 of 10 point wins.
5. **The Nthai fold gain is partly an artefact of M0**: the 1.0 point mass widens M0's Nthai intervals.
6. **M1 is wider where M0 was right.** At Erickson 18 °C its width is 0.49 against 0.16.
7. **The τ prior was informed by the held-out sets** (section 1), so even this gain is optimistic.

**Honest version**: "Adding a residual-noise term to the frozen factor lowered the interval score in 2 of 3 folds,
but only because of one point (Hopkirk 25 °C). A version without the between-data-set term did as well or better,
so these data neither support nor refute the hierarchy."

### "Failure 2 is mostly a confound": does not follow

The model-only diagnostic does rule out one mechanism: with central parameters, the model barely ripens during the
hold. A comparison matched on temperature side, however, shows the after-storage residual is **not** explained by
temperature side:

| Clean points | n | Mean signed log error | Implied Q10, observed vs model (medians) |
|---|---|---|---|
| Cold side, no storage (Erickson) | 4 | −0.02 | 2.40 vs 2.38 |
| Cold side, after storage (Hopkirk, Nthai) | 3 | **+0.13** | **2.95 vs 2.04** |
| Warm side, after storage | 3 | +0.05 | 1.40 vs 1.61 |
| Warm side, no storage | 0 | — | — |

**The addendum's own comparison has the same confound it describes.** Its "2.19 after storage vs 2.40 without" mixes
warm and cold points in the after-storage set and has only cold points in the other. At matched temperature side,
after-storage cold points are much steeper than both the model and the no-storage points. That contradicts "storage
does not change Q10".

**What these data actually show**: the residual is concentrated at the 15-16 °C after-storage points, and storage
history is completely confounded with **data-set identity** (only Hopkirk and Nthai were stored), not with
temperature side. The report itself says that "almost all of that gap sits at the three 15–16 °C points ripened
after storage". "Failure 2 → failure 3" is a relabelling, not a dissolution.

**One more limit**: the diagnostic used central parameters and independent marginal draws. The joint-draw rerun
(report step 2) has not been done.

### "Heat failure is an endpoint mismatch": plausible, not established

The supporting evidence is:
- Eaks 1978's 4 d vs 6 d (ratio 0.67), from a different lot with coarse daily resolution, so the ratio could lie
  anywhere from about 0.55 to 0.8;
- Erickson's qualitative text;
- Hopkirk, read at abstract level only.

This is a reasonable hypothesis and a reasonable *declared* validity range (≤ 27 °C). Both were adopted after seeing
the failures, so they must be labelled post hoc.

**A related data caution**: the digitised Erickson values show plateaus. Days to ripe at 21, 24 and 27 °C are all
about 9.9, and the 30 and 33 °C values are identical (11.46 / 11.89). This looks like quantisation to sampling days.
If so, the 21 °C reference, the shared denominator of all four clean Erickson points, is also quantised. That adds
unmodelled error to the best-scoring fold.

## 3. Is 10 points in 3 groups enough?

For ranking or calibration, no:
- **Too few independent units.** Points within a data set share a denominator and a sensitivity, so the effective
  number of independent units is near 3.
- **No test can reach significance.** The smallest exact fold-level p-value is 0.125.
- **Coverage cannot be judged.** The 95% range for 9/10 coverage runs from 0.55 to 1.00.
- **Model differences are swamped by fold differences.** The largest macro-MAE difference between models (0.016) is
  far smaller than the spread between folds (0.06-0.17).
- **Single points dominate.** The interval-score result flips sign when one point is removed.

It *is* enough to say:
- the frozen factor's held-out error on clean points is about 10% typical (0.06-0.17 per fold);
- no simple refinement shows a detectable improvement;
- the interval results depend on individual points.

**The most honest one-sentence summary:** On 10 already-seen clean points from 3 held-out data sets, none of three
simple refinements improved on the frozen factor's point predictions (all within 0.02 log, i.e. indistinguishable),
and adding a residual-noise term lowered the interval score only because of one point (Hopkirk 25 °C), with the
between-data-set term adding nothing measurable; the frozen factor stays, and any refinement claim must wait for
untouched data such as Hopkirk's 1992 experiment.

## 4. Verdict and required corrections

**Verdict**: the implementation is correct and the study is honestly labelled exploratory. Of the four headline
conclusions, one stands as worded (point error), and only if "indistinguishable" replaces "no worse". One must be
rewritten (intervals). One is contradicted by a matched comparison (failure 2). One must be relabelled as a post hoc
hypothesis plus a declared range (heat).

**Required corrections:**
1. **Point error.** Write "indistinguishable from M0 (macro MAE within 0.02; M2 better on the Nthai fold only)", not
   "no worse". State that the ±0.02 margin is smaller than the sampling noise, so non-inferiority is not shown.
2. **Intervals.**
   - Replace "hierarchical intervals better" with the honest version in section 2.
   - Report the per-point IS differences, the drop-Hopkirk-25 °C result (+0.003) and the τ = 0 complete-pooling
     baseline (IS90 0.515, CRPS 0.072).
   - State that coverage fell from 0.9 to 0.8, and that M1 fails the report's own "coverage nearer 90%" condition.
   - Disclose that the τ prior was set from the clean Q10 range of all four data sets, so the LODO result is
     optimistic.
3. **Failure 2.**
   - Withdraw "mostly a confound" and "storage does not change Q10".
   - Replace with: "The model does not ripen during the hold (central parameters), so that explanation is ruled out.
     The after-storage residual remains, concentrated at the 15-16 °C points (+0.13 vs −0.02 without storage on the
     cold side). It is inseparable from data-set identity here."
   - Run the joint-draw diagnostic before drawing further conclusions.
4. **Heat.** Call it "a plausible endpoint mismatch; validity range ≤ 27 °C declared post hoc". Note that Eaks's
   ratio is coarse and that Hopkirk was read at abstract level only.
5. **Protocol record.**
   - Commit `model/hass_temperature_eval/` (with the protocol, hashes and results) so the freeze order has evidence
     beyond file times.
   - Hash `run_lodo_sens.py`.
   - Record the dropped design items (complete-pooling baseline, half-t4 prior, per-group joint scores, conformal
     check, coverage condition) as deviations from the report's plan.
6. **M0 comparator caveats.** Note the dropped non-finite draws (13% at 9 °C), the 18-19% point mass at 1.0 for
   Nthai, and the mismatch between the central run and the pooled draws. All three affect M0's interval scores.
7. **Future joint scores.** Before any per-group joint metric is added, draw a separate residual for each held-out
   point in M1 (`eps` is currently shared).
8. **M3 and M2 framing.** Say that M3 nearly duplicates M0 (Tb ≈ 4 °C), and that neither M3 nor M2 is the post-storage
   or fold-refitted method the report ranked. The report's rank-2 hypothesis therefore remains untested.
