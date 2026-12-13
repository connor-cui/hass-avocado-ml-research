# Momotaro arm: evaluation metrics and diagnosis (gate-free)

AI-written (Claude). Started 2026-12-10; sections marked PENDING are filled in as the runs finish. Every number
here comes from the development design (time points, temperatures, weights, digitisation SDs), from synthetic
(made-up) data, or from digitisation agreement statistics. **No model has been fitted to Momotaro values.** The fit
gate is closed: the Micro-Tom arm has not frozen or stopped (coordinator, 2026-12-10), and opening the gate also
needs the student's confirmation. Real-data metrics (fit quality, E1/E2, leave-one-temperature-out scores, external
score) cannot exist until then. Companion literature review: `reports/Ethylene model identifiability methods.md`.

## 1. Data quality: development digitisation (two independent passes + pass 3 on disputes)

| Series | pass A n | pass B n | matched | outside tol | median diff (% log range) | max diff | final n | median sd_dig | max sd_dig |
|---|---|---|---|---|---|---|---|---|---|
| A1-F2-T1 | 20 | 21 | 19 | 0 | 0.32 | 2.59 | 22 | 0.010 | 0.055 |
| A1-F2-T2 | 20 | 21 | 19 | 3 | 0.22 | 16.46 | 22 | 0.010 | 0.320 |
| A1-F2-T3 | 17 | 21 | 17 | 1 | 0.13 | 6.66 | 21 | 0.010 | 0.120 |
| A1-F2-T4 | 19 | 21 | 17 | 2 | 0.03 | 11.45 | 22 | 0.010 | 0.240 |
| A1-F2-T5 | 15 | 21 | 15 | 1 | 0.22 | 9.00 | 18 | 0.013 | 0.191 |
| A3-F2-15C | 19 | 19 | 19 | 0 | 0.01 | 0.05 | 19 | 0.010 | 0.010 |
| A3-F2-20C | 15 | 15 | 15 | 0 | 0.02 | 1.21 | 15 | 0.010 | 0.024 |
| A3-F2-25C | 15 | 15 | 15 | 0 | 0.02 | 0.26 | 15 | 0.010 | 0.010 |

**What it means.** The A3 temperature series, which carry all the temperature information (section 2), were read
almost identically by both passes: median difference 0.01-0.02 % of the log range, no point out of tolerance. The
A1 traces are overlapping lines; 7 of 107 points stayed outside tolerance (T2/T4 swapped near day 3), and pass 3
added 18 vertices that only one pass had read. Digitisation SD (median 0.01 on log(y + 0.1)) is small next to any
plausible residual SD (0.15-0.3), so **digitisation error is not a limiting factor**, except for a handful of
flagged A1 points, which carry sd_dig up to 0.32 and are down-weighted automatically by the likelihood. Weakness:
all series are quality B ("enclosure unstated"), so the quality weights do not discriminate.

## 2. Design identifiability (Fisher information at the prior centre; no Momotaro values)

Files: `results/evaluation/design_identifiability.json`, `fisher_eigen.json`, `fig_design_identifiability.png`.

| Metric | Value | Meaning |
|---|---|---|
| Share of Ea information from A3 15 C | **99.3 %** (20 C 0.7 %, every 25 C series 0 %), **conditional** on all other parameters being known | **Corrected 12-11 (section 5c):** this share holds f0 fixed. With f0 free, dropping the 15 C series loses 78 % of the Ea precision and dropping 20 C loses 56 %. Under timing noise, the Ea error is driven mainly by the 20 vs 25 C contrast. |
| Ea SD from data alone, all temperatures take off | 2.5-5 kJ/mol (sigma 0.15); doubles at sigma 0.3 | Good precision only while the 15 C series has a climacteric inside its 18-day window. |
| Ea SD when 15 C cannot take off | 10-37 kJ/mol; hundreds when 20 C also cannot | Posterior collapses back to the prior (SD 20). |
| Ea where the 15 C threshold disappears | about 85 kJ/mol (Ailsa Craig theta, kclim) | Above it no 15 C climacteric is possible at any f0, so the likelihood is flat in Ea. |
| Condition number of the information matrix | 5e5 to 4e13 | Severely ill-conditioned everywhere; extreme when temperatures fail to take off. |
| Correlation Ea vs log theta25 | -0.95 to -0.99 | The real coupling: raising Ea and lowering theta keeps the 15 C threshold, and so the 15 C timing, unchanged. |
| Sloppiest eigen-direction | almost pure Ea (loading 0.85-0.93); SD 3.7 (Ea 59) to 18 kJ/mol (Ea 90) | Ea is the single worst-determined quantity in the model. |
| Stiffest direction | log kclim25 - log theta25 | The 25 C threshold ratio is pinned very precisely by the six 25 C series. |
| Reference-temperature centring (20, 17.5, 15 C) | no change in condition number or Ea SD; Ea-kclim correlation -0.91 -> -0.98 | The textbook fix does not apply: 6 of 8 series are at 25 C, and the problem is Ea-theta through the threshold, not the k-Ea pair. |

**Caveat (literature, report section 1):** the Fisher SD counts only point-to-point noise inside a trace. If whole
fruit run fast or slow (between-fruit timing spread of 10-20 %), the realistic Ea SD over a 15-25 C span is
about 101 kJ/mol x sigma(log rate), so 10-20 kJ/mol. The frozen recovery simulator has the same blind spot.
Exploratory test: section 5b. A 10 % between-series timing spread raises the Ea SD from 3.5 to 19 kJ/mol, so
the Fisher SD is far too optimistic if real lots vary.

## 3. Prior predictive checks (4000 draws from the frozen priors)

| Temperature | P(take-off), f0 flat on logit bounds | P(take-off), f0 ~ U(0.05, 0.5) | P(no threshold exists) |
|---|---|---|---|
| 15 C | 0.38 | 0.48 | 0.42 |
| 20 C | 0.44 | 0.56 | 0.34 |
| 25 C | 0.50 | 0.62 | 0.28 |
| all three | 0.38 | 0.48 | |

**What it means.** Most of the prior mass predicts **no climacteric at all** at 15 C (and about half at 25 C), so
the priors do not encode the basic biological fact that harvested mature-green tomatoes ripen at 15-25 C. This
matters for the E1 rule because criterion 4 is evaluated against a prior of SD 20 kJ/mol, and for any sampler,
which will spend time in a no-climacteric plateau. It is a property of the frozen priors (not changed; recorded).

## 4. Threshold mechanics (derivation: `docs/momotaro_threshold_derivation.md`)

- Every state with no ethylene is an equilibrium; below the threshold f does not move (it does not decay).
- f* is where that line of equilibria changes stability; it vanishes when 4 theta/kclim reaches 1 (roots merge at
  f = 1/2).
- Peak height is independent of the gap above f*; timing depends on it steeply: peak at day 13.4 (gap 0.01), 26.4
  (gap 0.001), beyond 60 (gap 0.0001) at 20 C, Ea 59.

**What it means.** Temperature information enters only through timing, and timing hangs on a gap that can be 1e-3.
Optima that sit on the threshold, kinked objectives, multiple basins, one-sided profiles and non-positive-definite
Hessians all follow. They are model/design properties that the frozen criterion 4 is meant to expose.

## 5. Synthetic recovery of Ea (frozen criterion-4 machinery; synthetic data only)

### 5a. Real development design, prior-centre parameters (Ea 59, f0 0.24, sigma 0.15), 12 replicates per truth
Done (`results/evaluation/recovery_design_prior_centre*.json*`; 83 min). Every replicate was profiled.

| Truth Ea | Failures (Wilson 95 %) | Median estimate / truth | RMSE | Coverage of profile interval (Wilson 95 %) | Median profile width | Median Laplace SD | Profile width / Laplace 95 % width |
|---|---|---|---|---|---|---|---|
| 35 | 0/12 (0-24 %) | 1.02 | 2.4 | 11/12 (65-99 %) | 9.7 | 1.7 | 1.5 |
| 59 | 1/12 (non-PD Hessian; 2-35 %) | 0.99 | 4.0 | **9/12** (47-91 %) | 12.1 | 2.3 | 1.3 |
| 90 | 0/12 (0-24 %) | 0.93 | 9.6 | 11/12 (65-99 %) | 44.2 | 5.1 | 2.2 |

**What it means.** At the real design and the prior-centre state, the frozen machinery recovers Ea well: bias
within 7 % at every truth (criterion: 0.80-1.25), one failure in 36. Truth 90 is biased low (median 83) and its
intervals are wide and skewed upward (mean upper arm 16 kJ/mol longer than the lower), as the threshold analysis
predicts. Two warnings: (1) at truth 59 the profile intervals look **too narrow** (width 12 against a spread of
estimates of SD 4.2, which needs about 16 for 95 %), giving 9/12 coverage; if that rate held over 20 replicates,
criterion 4 (17 of 20) would fail. Twelve replicates cannot settle it (Wilson 47-91 %). (2) Laplace SDs are
1.3-2.2 times too small. These numbers depend on the assumed true state (f0 0.24, sigma 0.15); the protocol run
uses the primary fit's values, which do not exist yet. Earlier counting bug: the parent-process setting
"profiles for the first 4 replicates" did not reach the worker processes, so the built-in summary file undercounts
coverage; `evaluation/summarise_recovery.py` recomputes it from the rows.

### 5b. Between-fruit timing noise (exploratory, item 5)
Same design and truth (Ea 59) as 5a. Each series' clock is additionally stretched by exp(e), e ~ N(0, s), before
noise is added. This mimics fruit lots that ripen faster or slower, which the frozen simulator and the Fisher SD
both ignore. Script `evaluation/eval_timing_noise.py` (resumable); rows in `results/evaluation/timing_noise_recovery.jsonl`.

| s (log time-scale SD) | n | Converged | Median Ea | SD of estimates | Coverage | Median width | Median fitted sigma |
|---|---|---|---|---|---|---|---|
| 0 (control) | 12 | 12 | 60.3 | 3.5 | 11/12 | 11.5 | 0.147 |
| 0.1 | 12 | 12 | 58.8 | **19.0** | **4/12** | 13.8 | 0.174 |
| 0.2 | 12 | 12 | 58.1 | **25.2** | **5/12** | 18.7 | 0.224 |

(The true sigma is 0.15. Summary in `results/evaluation/timing_noise_recovery_summary.json`.)

**What it means.** This is the most serious weakness found so far.
- **Precision collapses; bias does not.** With a 10 % between-series timing spread, the median estimate stays on
  target (58.8). But individual estimates range from 30 to 90 kJ/mol, and the SD rises from 3.5 to 19.
- **The intervals do not notice.** Profile widths grow only from 11.5 to 13.8, so coverage falls from 11/12 to
  4/12. A real-data interval would look precise while being wrong most of the time, if real fruit lots vary this
  much.
- **The fit residuals do not flag it either.** Fitted sigma rises only from 0.147 to 0.174. The model absorbs a lot's
  timing shift into Ea, which is exactly what one would expect when Ea rests on one series (section 2).
- **It is worse than plain Arrhenius arithmetic predicts.** A 10 % timing shift between 15 C and 25 C converts to
  about 7 kJ/mol of Ea (R ln 1.1 / (1/288.15 - 1/298.15) = 6.8). The observed SD is about 3x that. The likely cause
  is the threshold: timing near f* is very sensitive to the gap, so small timing errors move the fitted gap and Ea
  together. This is a hypothesis, not yet tested.
- **Unknown input.** Whether 10 % is realistic for Momotaro lots is not known from the development data. Each
  temperature has only one lot (A3) or one experiment (A1), so between-lot spread cannot be estimated from them.
- **Consequence for the frozen protocol.** Criterion 4 (section 5a) simulates no timing noise, so passing it does not
  mean real-data intervals are trustworthy. The frozen protocol stands as written. The fix belongs in a labelled
  sensitivity analysis after the gate (section 9): per-series random time-scales with a stated prior SD, or interval
  inflation calibrated by this kind of simulation.

### 5c. Why timing noise hurts: which series drive the Ea error
Scripts: `evaluation/analyse_timing_noise_drivers.py` (replays the random streams of 5b to recover each replicate's
true per-series time-scales) and `evaluation/eval_influence.py` (linearised influence, I^-1 J' W dz/de, at the
design point). Outputs: `results/evaluation/timing_noise_drivers.json` and `influence_timing.json`.

| Quantity (truth Ea 59, f0 0.24) | 15 C | 20 C | A3 25 C | A1 (5 traces at 25 C) |
|---|---|---|---|---|
| Refit regression of the Ea error on the true time-scales, s = 0.1 (R^2 = 0.975, n = 12) | -11 | -118 | +104 | +87 (on their mean) |
| Linearised influence dEa/de (kJ/mol per unit log time-scale) | -21 | -122 | +89 | +9 to +12 each |
| Conditional information share (others fixed) | 99.3 % | 0.7 % | 0 % | 0 % |
| Marginal share: precision lost when the series is dropped | 78 % | 56 % | 8 % | - |

Arrhenius arithmetic for the 20 vs 25 C pair alone gives R / (1/293.15 - 1/298.15) = 145 kJ/mol per unit log
time-scale. That is the same order as the fitted coefficients.

**What it means.**
- **The timing noise acts almost linearly.** Twelve refits are explained to R^2 = 0.975 by a linear combination of
  the true time-scales. The linear influence predicts an Ea SD of 15.4 kJ/mol at s = 0.1, against 19.0 observed. The
  frozen model's own SD (Fisher about 3, profile half-width about 6) ignores this source entirely.
- **The 20 C series is the lever.** Its time-scale moves Ea 6x more than the 15 C series does. The A3 batch shares one
  f0, and near the 15 C take-off threshold the 15 C onset is far more sensitive to f0 than to Ea. So the fit uses the
  15 C timing to pin f0, and Ea is then set by how the 20 C onset compares with the 25 C onsets. Those temperatures
  are only 5 K apart, so a few percent of timing error becomes many kJ/mol.
- **My earlier headline was wrong in an important way.** "99 % of the Ea information is the 15 C series" was a
  conditional share. It is still true that without the 15 C series Ea is poorly determined (78 % of precision lost).
  But the vulnerability to between-lot timing sits in the 20 vs 25 C contrast.
- **The take-off point moves these numbers.** At f0 0.30 (further above the 15 C threshold), the 20 C influence
  grows to -192 and the 15 C influence changes sign (+6). At Ea 35 the 15 C and 20 C influences are equal (-56, -57).

### 5d. What a timing random effect costs, and which extra data would help (Fisher; `evaluation/eval_design_re.py`)
Expected posterior SD of Ea (Fisher plus priors) with a per-series log time-scale lt ~ N(0, tau^2).
Output: `results/evaluation/design_identifiability_time_re.json`.

| Design (truth Ea 59, f0 0.24) | tau = 0 (frozen) | 0.05 | 0.1 | 0.2 |
|---|---|---|---|---|
| As digitised | 3.0 | 4.7 | 5.4 | 6.0 |
| + a second 15 C lot | 2.8 | 4.2 | 4.9 | 5.5 |
| 15 C window extended to day 35 | 2.4 | 4.1 | 4.8 | 5.0 |
| + a second 20 C lot | 2.7 | 4.4 | 5.2 | 5.7 |
| + a 12 C series to day 40 (no take-off at this point) | 3.0 | 4.7 | 5.4 | 6.0 |
| + a 30 C series to day 12 | 2.0 | 4.0 | 4.8 | 5.3 |
| + three more 15 C lots | 2.6 | 3.8 | 4.4 | 4.9 |

At Ea 45 or f0 0.30, where 12 C does take off, the 12 C series is the best single addition: SD 3.6 against 5.4 at
tau 0.1. At Ea 70, 15 C no longer takes off at f0 0.24, and every design except +30 C stays at 9-10 kJ/mol.

**What it means.**
- **An honest timing model costs only about 2x in SD, not 6x.** The SD rises from 3.0 to 5.4 at tau 0.1, far less than the 19 that the
  frozen model's estimate actually scatters by. Ea keeps information that a pure time-scale cannot imitate: kclim
  carries Ea_clim while kdiff has its own fixed activation energy, so temperature changes the shape and height of the
  peak, not just its timing.
- **So the random effect should help a lot, if it works as the linear theory says.** The simulations in 5e are
  consistent with this: observed SD 5.2 at s 0.1 against the predicted 5.4 (with 12 replicates the 95 % interval for
  the observed SD is about 3.7-8.8, so the close agreement is partly luck).
- **Most extra data helps little once timing noise is admitted.** The exception is a series cold enough to sit far from
  the existing ones in 1/T and still ripen. Extra lots at existing temperatures average down the lot noise only
  slowly, because each lot brings its own time-scale.

### 5e. Does the timing random effect work? Synthetic recovery, paired with 5b (`evaluation/eval_time_re.py core`; `evaluation/compare_time_re.py`)
Same 36 simulated datasets as 5b (same random streams), refitted with the per-series log time-scale random effect at a
fixed tau = 0.1 (labelled sensitivity model, not the frozen protocol). Truth Ea 59, f0 0.24, sigma 0.15; 4 starts;
profile intervals. Outputs: `results/evaluation/time_re_recovery.jsonl`, `time_re_recovery_summary.json`,
`time_re_vs_frozen_core.json`. Interval score is Gneiting-Raftery at alpha 0.05 (lower is better).

| Timing spread s | Model | Bias | SD | RMSE | Max abs error | Coverage (Wilson 95%) | Median width | Mean interval score |
|---|---|---|---|---|---|---|---|---|
| 0 | frozen | +0.4 | 3.5 | 3.3 | 7.8 | 11/12 | 11.5 | 19.3 |
| 0 | random effect | +2.5 | 5.3 | 5.7 | 9.8 | 11/12 (0.65-0.99) | 21.1 | 20.9 |
| 0.1 | frozen | +1.9 | 19.0 | 18.3 | 31.0 | 4/12 | 13.8 | 367 |
| 0.1 | random effect | +4.3 | 5.2 | 6.6 | 12.2 | 11/12 (0.65-0.99) | 21.6 | 32 |
| 0.2 | frozen | +5.5 | 25.2 | 24.8 | 55.7 | 5/12 | 18.7 | 526 |
| 0.2 | random effect | +3.5 | 8.0 | 8.4 | 19.5 | 10/12 (0.55-0.95) | 22.0 | 67 |

Other metrics (random effect): median |peak-time error| at 15/20/25 C is 0.4/0.13/0.10 days at s 0, rising to
0.8/0.3/0.18 days at s 0.2. Estimated lot time-scales correlate 0.87 (s 0.1) and 0.91 (s 0.2) with the true ones, with
shrinkage slope 0.76. The standardised error (error divided by the interval width / 3.92, i.e. by an implied SE) has SD 1.02, 0.95 and 1.38. sigma-hat
stays at 0.14-0.15 (truth 0.15); the frozen model inflates it to 0.17 and 0.22 to soak up the timing misfit.
No run failed to converge; no interval hit a bound.

**What it means.**
- **The random effect does what the linear theory predicted.** At s 0.1 the Ea SD falls from 19 to 5.2. The Fisher
  calculation in 5d predicted 5.4. Coverage goes from 4/12 to 11/12, and the worst error falls from 31 to 12 kJ/mol.
  The paired sign tests are not significant with 12 pairs (p 0.15 to 0.39). The mean interval score falls about
  11-fold at s 0.1 and 8-fold at s 0.2; the mean is driven by a few large frozen misses, so the robust version is
  the median: 285 -> 22.5 at s 0.1 and 342 -> 22 at s 0.2 (`scoreboard_synthetic.csv`). Per pair the random effect
  has the better interval score in 8/12 at s 0.1.
- **It has a cost when there is no timing noise.** At s 0 the frozen model is better: SD 3.5 against 5.3, interval
  1.8 times narrower, and its interval score is lower on 11 of 12 paired datasets (sign test p 0.006). The two mean
  interval scores are almost equal (19.3 against 20.9), so the price is wider intervals, not missed coverage.
- **A small upward bias, +2.5 to +4.3 kJ/mol, appears at every s.** It is about half an SD, so it does not break
  coverage here. A likely cause is the shrinkage of lot time-scales toward zero (slope 0.76): part of the remaining
  lot timing is still credited to temperature. It needs checking at other Ea values (the `range` batch) before it is
  called systematic.
- **At s 0.2 the fixed tau 0.1 is too small.** Both misses at s 0.2 lie above the truth (78.5 and 74.6), and the
  standardised-error SD is 1.38. The `tau` batch refits with tau 0.2 to see whether matching tau to the true spread
  removes them.
- **Caveat: this is the easy case.** The simulated perturbation is exactly the time-scale the random effect models.
  The `mech` batch (a fixed delay in days and a per-lot ripeness offset in f0) tests what happens when the lot
  differences have a different shape.

### 5f. When the lot differences have a different shape (`eval_time_re.py mech`; misspecification test)
Two kinds of lot difference that the time-scale random effect does not model. Frozen and random-effect fits share
each simulated dataset (paired). 12 replicates each; truth Ea 59, f0 0.24, sigma 0.15.
- **shift**: each series is moved earlier or later by d ~ N(0, 1 day): a lag, not a change of rate.
- **f0lot**: each series has its own ripeness at the start (logit f0 offset ~ N(0, 0.3)), while the fit makes the A3
  series share one f0.

| Lot difference | Model | Bias | Median error | SD | RMSE | Coverage (misses above / below) | Median width | Interval score |
|---|---|---|---|---|---|---|---|---|
| 1-day lag | frozen | +0.7 | +2.5 | 11.6 | 11.2 | 4/12 (4 / 4) | 13.3 | 168 |
| 1-day lag | random effect | -5.8 | -7.6 | 7.7 | 9.4 | 7/12 (1 / 4) | 21.1 | 63 |
| f0 offset 0.3 | frozen | +4.0 | -1.3 | 17.0 | 16.8 | 6/12 (4 / 2) | 20.8 | 233 |
| f0 offset 0.3 | random effect | +4.5 | +3.8 | 8.4 | 9.2 | 8/12 (4 / 0) | 24.3 | 78 |

Standardised-error SD: lag 3.28 (frozen) and 1.47 (random effect); f0 offset 3.10 and 1.38. Median |15 C peak-time
error| for a new lot is about 7.5 days under f0 offsets with either model, against 0.4-0.7 days in every other case (12-13 note: this holds for the frozen and timing models only; the maturity models miss by 3-7 days under lags and rate spread, see 8b W4).
Regressing the Ea error on the per-series perturbations (output not saved; numbers from the run log):
- **Lag, random effect:** intercept -5.9, R2 0.79. The bias is not explained by the sign of any one series' lag.
- **Lag, frozen:** the 20 C and 25 C coefficients (-10, +10) dominate, as in 5c.
- **f0 offset, random effect:** the 15 C coefficient (+15.5) and the 25 C coefficient (-13.6) dominate.

**What it means.**
- **The random effect still helps when it is the wrong shape, but it no longer gives honest intervals.** Interval
  scores fall about 3-fold on the mean, but on the median only for the lag (60 -> 23; f0 offset 44 -> 34), and per
  pair the random effect has the better score in only 6/12 (lag) and 7/12 (f0 offset). The SD falls from 11.6 to 7.7 (lag) and from 17 to 8.4 (f0 offset). Coverage reaches only 7/12 and 8/12, below the
  nominal 95%. Per pair the random effect is not reliably better: it has the smaller error in 5/12 (lag) and 6/12
  (f0 offset) pairs.
- **A lag produces a downward bias of about 6 kJ/mol under the random effect.** That is about 2.6 standard errors from
  zero over 12 replicates. A plausible cause is that a fixed 1-day lag is a large share of the short warm-series
  timescale and a small share of the long 15 C one. A single per-series time-scale then fits warm and cold series
  differently, and the leftover pattern looks like a lower Ea. This is a hypothesis, not tested.
- **Different starting ripeness is a different problem.** The time-scale cannot imitate a change in f0, because f0
  decides whether and when 15 C takes off (section 4). The new-lot 15 C peak prediction is off by about a week.
  The timing random effect cannot fix that; a per-lot f0 random effect would be the matching model.
- **Consequence for the plan:** the time-scale random effect is a good sensitivity model, not a complete one. The real
  lots probably differ in all three ways (rate, lag, ripeness). Deep research should ask which of these dominates
  between-lot variation in tomato and whether a lag or f0 random effect is identifiable with this design.

### 5g. What if tau is set wrong? (`eval_time_re.py tau`)
The random effect needs tau, the assumed lot-to-lot SD of log time-scale, fixed in advance. Refits of the first 8
datasets from 5b/5e with tau 0.05, 0.1 and 0.2 (same datasets, so the rows are paired). True spread s is 0.1 or 0.2.

| True spread s | Model (tau) | Bias | SD | RMSE | Coverage | Misses above / below | Median width | Interval score |
|---|---|---|---|---|---|---|---|---|
| 0.1 | frozen | +8.2 | 19.1 | 19.7 | 2/8 | 5 / 1 | 15.7 | 425 |
| 0.1 | 0.05 (half the truth) | +7.6 | 5.1 | 9.0 | 5/8 | 3 / 0 | 18.8 | 82 |
| 0.1 | 0.1 (matched) | +5.0 | 5.8 | 7.4 | 7/8 | 1 / 0 | 22.7 | 38 |
| 0.1 | 0.2 (twice the truth) | +2.5 | 7.9 | 7.8 | 7/8 | 1 / 0 | 25.2 | 51 |
| 0.2 | frozen | +8.8 | 29.6 | 29.1 | 3/8 | 3 / 2 | 20.2 | 699 |
| 0.2 | 0.1 (half the truth) | +3.6 | 7.6 | 8.0 | 7/8 | 1 / 0 | 22.0 | 70 |
| 0.2 | 0.2 (matched) | +2.4 | 8.1 | 7.9 | 7/8 | 1 / 0 | 24.3 | 63 |

(8 datasets per row, so each coverage count has a wide Wilson interval; for 7/8 it is about 0.53-0.98.)

**What it means.**
- **Too small a tau loses coverage; too large a tau costs width.** At s 0.1, tau 0.05 keeps the upward bias (+7.6)
  and covers 5/8 against 7/8 for tau 0.1: a difference of two datasets, so suggestive, not shown (per pair tau 0.1
  has the better interval score in 6/8, p 0.29). Doubling tau also has a cost, and it is the one clear paired result
  here: at s 0.1, tau 0.2 has a worse interval score than tau 0.1 on 8 of 8 datasets (p 0.008; means 51 against 38).
  At s 0.2, half the true spread (tau 0.1) did about as well as matched (7/8 both; 70 against 63).
- **The upward bias falls as tau grows** (+7.6, +5.0, +2.5), but each step is only about 1.6-1.8 paired SE. It fits
  the shrinkage explanation (a small tau pulls lot timing toward zero and the leftover is credited to temperature);
  it is not established.
- **Decision trail (deviations log):** provisional tau 0.2 on this evidence; raised to 0.3 on 12-11 from the
  literature review (band 0.2 and 0.5), never lowered. Since the A3 series are one split harvest lot (12-12 row),
  tau 0.3 is likely on the wide side for this design, and the paired result above says that costs interval
  score. The 0.2 end of the band is reported alongside. Nothing here is tuned on any real score.

### 5h. Does it hold at other true Ea values? (`eval_time_re.py range`)
Timing spread s 0.1, true Ea 35 or 90 (f0 0.24, sigma 0.15), frozen and random effect (tau 0.1) on the same 8
datasets each. For comparison, 5a gives the no-noise frozen results at the same truths.

| Truth Ea | Model | Bias | Median error | SD | RMSE | Coverage (misses above / below) | Median width | Interval score |
|---|---|---|---|---|---|---|---|---|
| 35 | frozen, no noise (5a, 12 reps) | | median ratio 1.02 | | 2.4 | 11/12 | 9.7 | |
| 35 | frozen | +5.4 | +3.8 | 12.0 | 12.5 | 3/8 (3 / 2) | 11.6 | 181 |
| 35 | random effect | +0.4 | 0.0 | 3.9 | 3.7 | 8/8 | 14.0 | 14 |
| 90 | frozen, no noise (5a, 12 reps) | | median ratio 0.93 | | 9.6 | 11/12 | 44.2 | |
| 90 | frozen | -18.1 | -23.2 | 15.0 | 22.9 | 5/8 (0 / 3) | 46.8 | 140 |
| 90 | random effect | -17.6 | -19.1 | 8.4 | 19.3 | 8/8 | 50.1 | 50 |

**What it means.**
- **At low Ea (35) the random effect is close to ideal.** No bias, SD 3.9, every interval covers, and the interval
  score falls 13-fold on the mean (median 102 -> 14; better in 5/8 pairs). The frozen model at this truth covers only
  3/8.
- **At high Ea (90) both models read low: about 18 kJ/mol for the point estimate, which keeps the Ea prior
  N(59, 20), and about 12-13 for the prior-free profile minimiser (-12.9 frozen, -11.7 random effect).** So about a
  third of the shortfall in the point estimate is the prior pulling toward 59, and the rest is the model and design. Timing noise makes the known low bias (5a: median 0.93
  without noise) about three times worse. The random effect does not remove it. Its intervals still cover in 8/8,
  only because they are about 50 kJ/mol wide and reach far upward. Its interval score is not better than the frozen
  one on the median (50 against 52; better in 4/8 pairs). The cause is section 4: above about 85 the 15 C
  series cannot take off, so nearly all temperature information comes from 20 C against 25 C. That is exactly the
  contrast lot timing disturbs (5c).
- **The +3 bias at Ea 59 (5e) is not general.** It is not detected at 35 (+0.4; the difference from Ea 59 is
  3.9 +- 2.0 SE with 8 replicates), and it reverses to a large negative one at 90.
  How biased the estimate is depends on where the true Ea sits relative to the take-off threshold.
- **So a high Momotaro estimate would need care.** These runs show that a true Ea of 90 is read low; they do not
  show the reverse (what the truth is, given a high estimate), which needs a simulation over a range of truths.
  Until then, if the fit is high, report the interval (and its upper part) rather than the point.

### Earlier dry runs (made-up daily design, true Ea 70; 2 replicates per truth)
Truth 35: 35.8, 36.9 (both cover). Truth 59: 40.2 (genuine likelihood optimum, does not cover), 59.2 (covers).
Truth 90: 62.7 (genuine optimum; 16 starts agree; non-PD Hessian -> counts as failure) and 71.0 (converged after
the 3-round fix; profile 54-150, one-sided, covers).

### 5i. Which random-effect structure? (`eval_time_re.py struct`; rule logged 12-11 before the batch ran)
Synthetic only; true Ea 59; 8 paired replicates per cell (reps 0-7, same simulated datasets for every model); all
80 fits converged, none failed. Coverage is of the prior-free profile interval; interval score (Gneiting-Raftery,
lower is better) penalises width plus misses.

| Perturbation | Model | Coverage | Mean IS | Median IS | Prior-free error, mean / median | Median width |
|---|---|---|---|---|---|---|
| rate spread (scale 0.1) | timing only (re30) | 7/8 | 55.5 | 26.5 | +2.0 / +2.1 | 25.5 |
| | maturity only (mf05) | 4/8 | 155.3 | 67.5 | +3.6 / +7.9 | 25.1 |
| | both | 8/8 | 33.7 | 33.7 | -0.4 / -1.4 | 33.7 |
| 1-day lags (shift 1.0) | re30 | 5/8 | 92.8 | 25.4 | -5.4 / -9.8 | 23.1 |
| | mf05 | 6/8 | 49.3 | 25.8 | -6.1 / -3.1 | 25.3 |
| | both | 8/8 | 34.0 | 33.5 | -7.2 / -8.2 | 33.5 |
| lot maturity (f0lot 0.3) | re30 | 6/8 | 94.0 | 30.1 | +5.8 / +7.0 | 24.8 |
| | mf05 | 7/8 | 25.0 | 25.0 | -1.3 / +1.0 | 24.5 |
| | both | 8/8 | 35.8 | 35.4 | -1.7 / -1.7 | 35.4 |
| none | both | 8/8 | 32.9 | 33.2 | +3.6 (mean; about 1.5 SE) | 33.2 |

**Rule applied:** (1) worst-case coverage: both 8/8, re30 5/8, mf05 4/8; (3) neither single-term model is within 1/8
of both's coverage, so the single-term preference does not apply; step (2) was not needed. **The chosen structure is "both"** (timing random
effect tau 0.3 plus maturity random effect s_f 0.5). Its mean interval score is also the lowest (34.5 against 80.8
and 76.5 averaged over the three perturbations).

What this does and does not show (revised after an independent check, `docs/reviews/referee_20261213_5i.md`):
- "Both" buys its coverage with width: its intervals are 8.2-10.9 kJ/mol (32-45 %) wider than either single term.
  Its median interval score is the highest of the three in every perturbation cell, and dataset by dataset it has
  the better score in only 14 of 48 pairs (0/8 against mf05 under lot maturity, sign test p 0.008). Its lower mean
  score comes from 2-3 large misses per cell by the single-term models (for re30 under lags and lot maturity the two
  worst datasets make up 77-79 % of its score total). So "both" is the safe choice, not the sharp one; the logged
  rule asks for safety (worst-case coverage, then mean score), and that is why it is chosen.
- Its intervals are wider than needed under lot maturity: the SD of the standardised error is 0.51-1.12 across
  cells, roughly half the nominal 1 in the maturity cell.
- Under 1-day lags all three structures read Ea low (medians -3 to -10; RMSE both 12.8, re30 12.7); "both" covers
  8/8 only because its intervals are wide. The lag study (`lag`, `lag2`, rule logged 12-13) tests an explicit lag term.
- With no perturbation, on the same datasets, "both" has width 33.2 against 11.5 for the frozen model (median IS
  11.7) and 20.2 for re10, and a mean error of +3.6 (about 1.5 SE, not significant): the price of protection when
  there is nothing to protect against.
- Sigma estimates: "both" 0.134-0.146 against a true 0.15 (slightly low, as in 8b W1); mf05 inflates sigma to 0.158
  under rate spread.
- 15 C peak for a typical lot (median absolute error, fits with no 15 C take-off excluded): rate spread re30 0.9,
  mf05 2.6, both 3.8 days; lags re30 0.4, mf05 6.0, both 6.4; lot maturity re30 8.7, mf05 6.2, both 4.7; 0-2 of 8
  fits per cell have no take-off. "Both" is much worse than re30 in the timing cells, consistent with 8b W4 and 8c.
- 8 replicates per cell: 8/8 coverage has a 95 % Wilson interval of about 0.68-1.0, so "both" is not shown to reach
  95 %; the decision follows the logged rule, not a significance test.
- Next steps that use this result: the lag comparison (W = both), the calibration study (`eval_calib.py run both`),
  and the lot-clock comparison (`lotref:both` if "both" stays the chosen model after the lag rule).

## 6. Uncertainty methods

| Check | Result | Meaning |
|---|---|---|
| Laplace SD vs profile width (truth 35, 10 replicates) | Laplace 0.9-2.4 kJ/mol vs profile-implied about 2.5 (half-width about 4.8) | Laplace is overconfident by 1.5-3x even where the Hessian is positive definite. Profiles, not Laplace, should carry the uncertainty (they already do for coverage). |
| Laplace at a threshold optimum (truth 90) | NaN (non-PD) or 0.02 kJ/mol (absurd) | Laplace is meaningless at kinks. |
| ODE solver tolerance (rtol 1e-8 vs 1e-10 vs 1e-11) | objective changes by at most 3e-5 around a truth-90 optimum | The kinks are real model behaviour, not solver artefacts (concern raised by O'Brien et al.). |
| Ensemble MCMC (candidate; `momotaro/sampler.py`) | 3000 steps x 32 walkers: **not converged** (split R-hat 1.55; post-burn run = 12 autocorrelation times, 50 needed; walker medians 52-99) | Not usable as an uncertainty method in its current form. See 6b. |
| Starts needed (8 fit / 4 recovery vs 160 LHS) | first 8 starts found the best optimum in 6/6 datasets; first 4 missed it once (a rival basin 290 objective units worse) | The frozen 8 starts are adequate. No deviation is needed. See 6a. |

### 6a. Starts study (`evaluation/eval_starts.py`; `results/evaluation/starts_study.json`)
Six synthetic datasets on the real development design (prior centre; truth Ea 59 and 90, 3 replicates each).
Each was fitted from 160 Latin-hypercube starts spread over a wide box: log theta and log kclim within +-2 of
Ailsa Craig, Ea 25-140, f0 0.05-0.6, log scale +-1, sigma 0.05-1. This box is much wider than the frozen fit's
starts, which jitter around one centre (SD 0.5 on log/logit scales, 15 kJ/mol on Ea), so the test is harsher than
the real fit.

| Truth | Rep | Best Ea | Single-start hit rate | Gap, first 8 | Gap, first 4 | Local optima found (take-off pattern 15/20/25 C) |
|---|---|---|---|---|---|---|
| 59 | 0 | 58.5 | 0.76 | 8e-11 | 8e-11 | best YYY (157); nnn (3) at +415 |
| 59 | 1 | 52.6 | 0.81 | 2e-6 | 2e-6 | best YYY (159); nnn (1) at +427 |
| 59 | 2 | 60.2 | 0.73 | 3e-6 | **290** | best YYY (159); nnn (1) at +440 |
| 90 | 0 | 83.7 | 0.75 | 2e-7 | 2e-7 | best nYY (153); YYY (4) at +350; nnn (3) at +394 |
| 90 | 1 | 85.0 | 0.66 | 2e-6 | 2e-6 | best nYY (154); YYY (2), nnn (4) at +403 |
| 90 | 2 | 102.5 | 0.68 | 0 | 2e-9 | best nYY (149); YYY (3) at +419; nnn (8) at +402 |

**What it means.**
- **The landscape has a few basins, set by which temperatures take off.** The best basin always has the true
  take-off pattern. At truth 90 that pattern is "no take-off at 15 C" (nYY), because 90 is above the roughly
  85 kJ/mol threshold. The rival basins are 350-440 objective units worse, so a missed basin is obvious and can
  never be mistaken for a close call.
- **Eight starts are enough.** Single-start hit rates of 0.66-0.81 make 8 independent misses at most about
  0.34^8 = 2e-4, and the real fit's narrower starts should do better.
- **Four starts (the recovery runs) are slightly thin.** The 4-start miss rate is at most about 0.34^4, roughly 1 %.
  Over 150 criterion-4 replicates that could cost one or two, but each miss is a +290 objective jump that would
  register as a non-convergence. No change to the frozen protocol is warranted on this evidence.
- **Truth 90, replicate 2 shows the flat ridge directly.** The best fit is at Ea 102.5: once the 15 C series sits
  below its threshold, any higher Ea fits about equally well.

### 6b. Ensemble MCMC long run (`evaluation/test_sampler.py 3000`; `evaluation/analyse_chain.py`; `results/evaluation/mcmc_test_chain_diagnostics.json`)
One synthetic dataset (truth Ea 90; the tests' made-up design, not the real design), whose likelihood optimum sits at
Ea 62.7. The sampler used 32 walkers and 3000 stretch-move steps, with the first 1500 discarded as burn-in.

| Quantity | Steps 1500-2250 | Steps 2250-3000 | All post-burn |
|---|---|---|---|
| Ea median | 77.2 | 81.3 | 79.4 |
| Ea 95 % interval | 55-107 | 52-110 | 54-109 |
| Share of samples above 85 kJ/mol | 32 % | 42 % | 37 % |

Acceptance fell from 0.39 to 0.29, and the Ea median rose steadily from 63 to about 80. The autocorrelation time was
127 steps, so the post-burn run is only about 12 of them, well short of 50. Split R-hat across walkers was 1.55
(below 1.01 is the target), and the walker medians ranged from 52 to 99.

**What it means.** The posterior mass slides away from the likelihood optimum onto the flat high-Ea ridge, where
15 C no longer takes off and the prior (centred at 59, SD 20) is the only restraint. The stretch move cannot cross
that curved ridge efficiently. This is the same pathology as the threshold diagnosis, seen from the Bayesian side.
It also shows that a mode-plus-curvature summary (Laplace) can be badly misleading here. On this dataset Laplace was
centred at 63, while the posterior median was about 80 and still drifting. Next options, in order: a log-gap
parameterisation (item 6), which straightens the ridge; parallel tempering (item 11); or a much longer chain. Until
then, profile intervals remain the uncertainty method of record, as the frozen protocol already says.

## 7. Within-lab checks on synthetic data (dry run; data generated by the model itself)

| Fold | Model shape score | SITAR shape score | Note |
|---|---|---|---|
| LOTO hold out 15 C | 0.156 | 0.360 | |
| LOTO hold out 20 C | 0.203 | 0.193 | interpolation; comparator slightly better |
| LOTO hold out 25 C | 0.182 | 1.342 | **SITAR fit failed** (trained on 2 series only) |
| Fold i A3 -> A1 (5 traces) | 0.10-0.35 | 0.81-1.24 | A1 runs to day 27; A3 at 25 C ends at day 14: SITAR extrapolates its natural spline linearly in time |
| Fold ii A1 -> A3 25 C | 0.121 | 0.125 | tie |

**What it means.** On data the model itself generated, the model should win, so these numbers say nothing about
Momotaro. They do expose two **comparator weaknesses** that would also hit the real run: (1) SITAR cannot be fitted
reliably from two series; (2) SITAR has no information beyond its training window, so fold i mostly scores time
extrapolation. Both are frozen protocol choices; a diagnostic that splits fold scores into "inside the training
window" and "beyond it" is planned as an exploratory metric (logged before any real score exists).

## 8. Diagnosis: what is going wrong (ranked; revised 12-11 after 5e-5h)
All numbers synthetic. Errors, bias and SD in sections 5b-5h use the point estimate, which keeps the Ea ~ N(59, 20)
prior; coverage and width come from the prior-free profile. The scoreboard also gives prior-free errors (profile
minimiser): they differ little at Ea 59 and 35 and matter at Ea 90 (item 4). Recovery runs also start the optimiser
at the true parameter values, so they are a best case for local optima (section 6a tests starts separately).
One table of every scenario: `results/evaluation/scoreboard_synthetic.csv`
(`evaluation/scoreboard.py`): bias, SD, RMSE, MAD, max error, coverage with Wilson interval, misses above/below,
width, interval score, standardised-error SD, sigma-hat.

1. **The frozen model's intervals are far too narrow whenever lots differ, and the residuals do not show it.**
   Standardised-error SD is 3.1-5.0 in the 12-replicate cells at Ea 59 and at Ea 35 (should be 1); coverage
   3/8-6/12. The exception is Ea 90 (sd_z 1.44, coverage 5/8), where the intervals are wide anyway.
   sigma-hat only rises from 0.15 to 0.17-0.22, so a good-looking fit says nothing about this. This is the most
   serious problem for the real run, with one caveat: the A3 series are one harvest lot split across temperatures
   (12-12 log row), so the real lot-vs-temperature confounding is probably weaker than in these simulations, which
   draw an independent perturbation per series (a hypothesis, not tested). *Fix in hand:* the per-series timing random effect (5e) brings the
   standardised-error SD to 0.7-1.5 in every scenario and coverage to 7/8-8/8 or 10-11/12 when lots differ in rate.
2. **Ea is carried by the 20 C vs 25 C contrast, which lot timing disturbs** (5c). One lot per temperature means one
   unlucky lot moves Ea by about 12 kJ/mol per 10 % timing error. *Fix:* the random effect (statistical), and, for any
   future data, more lots or a colder series that still ripens (5d design table).
3. **Lot differences that are not a change of rate are only partly absorbed** (5f). A 1-day lag: coverage 7/12 and
   a -6 kJ/mol bias. A per-lot ripeness (f0) offset: coverage 8/12, and the new-lot 15 C peak is off by about a week
   in either model. *Candidate fixes (untested):* a per-series lag term, a per-lot f0 random effect, or a combined
   model; which one is identifiable with 8 series is the main open question for the literature review.
4. **High Ea is biased low, and timing noise makes it worse** (5h, 4). At truth 90 both models read low by about
   18 on the mean point estimate (medians -23 frozen and -19 random effect); about a third of that is the Ea prior,
   since the prior-free profile minimiser is 12-13 low (`scoreboard_synthetic.csv`, `bias_prior_free`); 5a without
   noise: median 6 low (point estimate). The cause is the threshold: above about 85 the 15 C series cannot take off. The random
   effect keeps coverage (8/8) only through very wide, upward-skewed intervals. *Consequence:* if the real estimate is
   high, report the interval, not the point.
5. **tau must be chosen in advance, and both directions cost** (5g). tau 0.05 against a true 0.1 gave coverage 5/8
   and +7.6 bias (suggestive); doubling tau gave a worse interval score on 8/8 datasets (p 0.008). *Decision:*
   tau 0.3 from the literature (band 0.2 and 0.5), logged 12-11, never lowered; likely on the wide side for the
   split A3 lot.
6. **Bayesian sampling is not usable yet** (6b): R-hat 1.55, posterior mass leaking onto the high-Ea ridge, median
   about 80 against a mode at 63. Laplace SDs are 1.3-2.2x too small at the real design (5a; 1.5-3x in the earlier
   dry run, section 6). *Fix:* profile intervals stay primary; a
   sampler suited to ridges/kinks or a reparameterisation is a research topic.
7. **The priors put most mass on "no climacteric" at 15 C** (section 3); the Ea prior SD (20) equals the data SD.
8. **The comparator is fragile** in two folds (2-series fit; time extrapolation), so those folds are weak tests.
9. **Statistical power is tiny by design:** 3 LOTO folds cannot give a sign-test p below 0.125 even if the model wins
   all three; judge per-fold differences against the 10 % margin.
10. **Small simulation sizes.** 8-12 replicates per scenario give Wilson coverage intervals 0.32-0.56 wide. Most
    paired sign tests are not significant; the exceptions are 5e at s 0 (frozen better on 11/12, p 0.006) and 5g
    (tau 0.2 worse than 0.1 on 8/8, p 0.008). Mean interval scores are driven by a few large misses (each miss is
    multiplied by 40), so read the medians in `scoreboard_synthetic.csv` too: the random effect's advantage is large
    on the median under rate differences and lags, and roughly a tie at Ea 90 and under f0 offsets.

Earlier wording kept for the record: item 1 of the 12-10 diagnosis said 99 % of the Ea information is the A3 15 C
trace; 5c showed that is the conditional share only, and the timing error comes from 20 C vs 25 C.

### 8b. Diagnostic sweep (12-13; `evaluation/metrics_sweep.py`, `results/evaluation/metrics_sweep.csv`)
Synthetic only; fits nothing; reads every saved recovery row. Revised 12-13 after an independent referee check
(`docs/reviews/referee_20261213_8b_8c.md`): every number reproduced, but several readings were stronger than the
data allow. Caveats for the whole section: the struct cells (re30, mf05, both) had only 4-5 of 8 replicates (reps
0-4 or 0-3), so they are compared below only on those same datasets; the synthetic perturbations are drawn
independently per series, harsher than the real split A3 lot; prior-free errors use the profile minimiser; t is the
mean over its standard error. 98 paired sign tests were run (`metrics_sweep.json`, `paired`); none survives a
multiplicity correction, so all pairwise statements here are suggestive.

- **W1. Upward prior-free Ea bias with the timing random effect at Ea 59 (suggestive), smaller for larger tau.**
  Under a 10 % rate spread: tau 0.05 +8.1 (t 4.2, 8/8 positive), tau 0.1 +4.6 (t 2.9, 9/12), tau 0.2 +2.8 (t 0.9),
  tau 0.3 +1.5 (n 5, t 0.3); each paired tau step alone has t 1.4-1.8. With no perturbation, tau 0.1 gives +2.7
  (t 1.7) and `both` +8.0 (n 4); at Ea 35 there is no bias (-0.4). The truth sits in the lower part of these
  intervals (mean position 0.08-0.40; 0.5 is centred) and the joint-mode sigma is 4-13 % low. Two readings fit and
  are not yet separated: shrinkage of the timing effects when tau is small (5e/5g), and the known joint-mode
  (h-likelihood) bias, which the research note expects for a time-scale effect inside an Arrhenius model. The
  calibration study's Laplace and quadrature profiles test the second.
- **W2. Lags are only partly absorbed, and how much depends on the model (n 5, suggestive).** On the same five lag
  datasets the prior-free bias is frozen +1.2, re10 -3.6, re30 -2.1, mf05 -5.9, both -5.3, with medians +5.3, -8.3,
  -6.5, -1.8 and -0.9: the mf05 and `both` means are driven by two datasets. Over all 12 lag datasets re10 is -6.1
  (t -2.6, 10/12 negative). The fitted log time-scales hardly follow the lags (pooled slope 0.03 per day; full
  absorption would need roughly 0.05 at 15 C to 0.3 at 25 C, so the scale effect absorbs a small part); the maturity
  offsets follow them better (correlation 0.64-0.66). For this ODE a different start equals a lag only if the whole
  state moves along the trajectory; the maturity offset moves f0 alone, which is why an exact lag term was built
  (12-13 lag row). This is the harsh independent-lag scenario; on the real design a lot-level lag is already a
  free f0 (12-13 shared-lag row).
- **W3. At Ea 90 the estimate reads low.** Prior-free bias -11.7 (t -2.5, 7/8 low) with the random effect, which
  still covers 8/8; the truth sits at 0.73 of the interval and intervals are asymmetric upward (median 1.1 x). The
  earlier claim that the largest errors come with the narrowest intervals does not hold for prior-free errors
  (Spearman -0.33, p 0.42; -0.79 only with the point estimate, which keeps the prior). Report the interval, chiefly
  its lower end, not the point.
- **W4. A typical lot's 15 C peak cannot be pinned down from one 15 C lot.** Under a logit-f0 lot offset of SD 0.3
  the model's 15 C peak for a typical lot misses by -4.7 to -9.2 days (median over datasets where the fit takes off
  at 15 C; 4/12 frozen and re10 datasets have no fitted 15 C take-off and are excluded, mostly those whose 15 C lot
  was less ripe; the struct cells, n 4, all have a riper 15 C lot). Every finite error is negative and follows the
  single 15 C lot's own offset (r about -0.7, pooled), not the error in the fitted f0: with one lot at 15 C the fit
  learns that lot, and a typical lot near the threshold behaves very differently (8c). The maturity models also miss
  the 15 C peak by 3-7 days under lags and rate spread (shift mf05 -6.1, both -6.6; scale mf05 -3.6 with 2/5 no
  take-off), so 5f's "within a day in every other case" holds only for the frozen and timing models.
- **Width does not track error at Ea 59** (Spearman between |error| and width -0.3 to +0.3 in most random-effect
  cells), so a wide interval is not a warning sign there.
- **Paired tests on identical datasets:** the only nominally significant ones remain frozen vs re10 at s 0 (frozen
  better interval score 11/12, p 0.006) and re10 vs re20 at s 0.1 (re10 better 8/8, p 0.008). Under lags `both` has
  a smaller |error| than frozen, re10 and re30 on 5/5 (p 0.06 each) but not than mf05 (3/2), and it wins on interval
  score against no model.

Research on these four points (W1-W4): `reports/Momotaro bias lag and threshold fixes.md`.

Figure: `results/evaluation/fig_overnight_8b_8d.png` (script `evaluation/eval_figs_overnight.py`): (a) W1 by tau,
(b) the new-lot peak of 8c, (c) the design comparison of 8d.

### 8c. Why the new-lot 15 C peak is unstable (W4; `evaluation/eval_newlot.py`, `results/evaluation/newlot_peak.json`)
Synthetic only; model solves at the prior centre (f0 0.24), no fitting. "No peak" means no interior maximum within
120 days; it also includes a lot so ripe that its maximum is on day 0 (this is most of the 4.9 % "no peak" at 25 C
with spread SD 0.5). Numbers corrected 12-13 after the code review (finding 1: draws next to the take-off boundary
had been interpolated towards a placeholder value; they are now solved directly).

- At Ea 59 the prior-centre lot sits just above the 15 C take-off threshold: its 15 C peak is on day 20.8, a lot
  0.25 logit units riper peaks on day 11.6, and one 0.25 units less ripe never takes off. At 20 and 25 C the same
  change moves the peak by 1.6-2.3 days (20 C) and under a day (25 C).
- With between-lot maturity spread SD 0.3 (logit f0), a new lot at 15 C has a 39 % chance of no peak within 120 days;
  lots that do peak have median day 14.0 (90 % range 6.5-32.7). At SD 0.5: 44 % no peak, median 11.1 (2.5-29.4).
  At 20 C the no-peak chance is 4 % (SD 0.3) and 16 % (SD 0.5); at 25 C 0.1 % (SD 0.3).
- At Ea 35 the 15 C threshold is far away (2 % no peak at SD 0.3, median 5.9 days); at Ea 90 no 15 C lot peaks at
  all, and at 20 C 24 % do not (SD 0.3).

So the 15 C peak of a typical new lot is not a usable point forecast: near the threshold a small maturity difference
decides whether a lot takes off at all. This is the forward-model side of 8b W4, where the fit learns the one 15 C
lot. Caveats: parameter uncertainty is not included, the result is at the prior centre, and the spreads (SD 0.3
and 0.5) are assumptions; the 20 C peak moves by 1.6-2.3 days per 0.25 logit units, not "about a day". The honest
output for a new lot is a mixed one (chance of take-off within the horizon, then the peak-day distribution among
lots that take off), as the population-prediction literature recommends (research note `new_lot_prediction.md`);
`momotaro/predict.py` gives it.

### 8d. Which new data would pin down Ea, and a lot-level clock (12-13; synthetic, local Fisher, no fits)
`evaluation/eval_design_highea.py` (regenerates every number here), `results/evaluation/design_high_ea.json`.
Revised after an independent review (`docs/reviews/review_20261213_lotclock_8d.md`). Expected SD of Ea from Fisher
information plus the priors, at the prior centre (f0 0.24 for the real lots). Fisher information is local: a series
that cannot take off sits at the detection floor and carries no local information, although a long record with no
take-off can still narrow the lower side of a profile interval. Use these numbers to rank designs, not as intervals.
Added lots get their own free f0 (not a measured maturity); windows 25 days at 15 and 17.5 C, 14 at 20 C, 10 at 25 C.

| True Ea | Design | Frozen | Clock per series (tau 0.3) | Clock per lot (tau 0.3) |
|---|---|---|---|---|
| 59 | real design | 3.0 | 6.2 | 3.2 |
| 59 | + 3 lots split 17.5/20/25 C, f0 0.35 | 1.7 | 4.6 | 1.9 |
| 75 | real design | 9.5 | 10.9 | 9.7 |
| 75 | + 3 lots split 15/20/25 C, f0 0.24 | 7.2 | 9.2 | 7.5 |
| 75 | + 3 lots split 17.5/20/25 C, f0 0.24 | 2.8 | 5.0 | 3.3 |
| 75 | + 3 lots split 17.5/20/25 C, f0 0.35 | 3.8 | 8.7 | 3.9 |
| 90 | real design | 10.0 | 11.3 | 11.0 |
| 90 | + 3 lots split 15/20/25 C or 17.5/20/25 C, f0 0.24 | 7.8 | 9.2 | 8.8 |
| 90 | + 3 lots split 15/20/25 C, f0 0.35 | 6.7 | 10.3 | 7.9 |
| 90 | + 3 lots split 17.5/20/25 C, f0 0.35 | 4.5 | 7.8 | 4.7 |

- **The cold arm helps only if it takes off.** At true Ea 75, moving the cold arm of new split lots from 15 to
  17.5 C cuts the SD from 7.2 to 2.8 (same maturity). At Ea 90 neither 15 nor 17.5 C takes off at f0 0.24 (both
  7.8, the gain coming from the 20 and 25 C arms); only riper lots (f0 0.35) at 17.5 C bring it to 4.5. So at high Ea
  the gain depends on fruit being riper as well as on temperature. Adding 15 C time (to day 40 or 60), a 12 C arm or
  riper 15 C lots (f0 0.35 or 0.5) change the local SD by nothing at Ea >= 85, because those series stay below
  the threshold; a second 20 C lot does help a little at every Ea (10.0 to 9.3 at Ea 90).
- **One clock per lot keeps most of the temperature contrast at moderate Ea.** At Ea 59-75 a lot-level clock recovers
  77-98 % of the precision that per-series clocks lose; at Ea 90 it recovers only about 25-30 % when no cold arm takes off (real design 11.0 vs 11.3
  and 10.0; split lots at 15/20/25 C), but 89-94 % with riper lots split across 17.5/20/25 C. The lot clock cannot
  absorb a timing error specific to one temperature inside a lot (the per-series scale and lag scenarios), so it is a sensitivity analysis, not a replacement; its recovery
  study is queued (deviations log 12-13).
- Design statement for the paper, with these caveats: at Ea 59 any extra split lots help about equally (15/20/25 C
  1.95, 17.5/20/25 C 1.99, frozen); a 17.5 C cold arm matters from about Ea 75 (2.8 vs 7.2); at Ea near 90 split lots
  help only if they are riper than the A3 lot. The model here estimates a
  free f0 per lot; measured maturity per lot was not modelled.

## 9. Refinements: done, running, planned

| Item | Status | Protocol status |
|---|---|---|
| Convergence check repeated up to 3 Powell rounds | done (d669259) | logged implementation fix, synthetic evidence |
| Design identifiability, prior predictive, eigen, centring | done | exploratory, gate-free |
| Threshold derivation | done | documentation |
| Solver tolerance check | done | added check |
| Ensemble MCMC sampler | 3000-step test: not converged (R-hat 1.55) | candidate only; needs log-gap parameterisation or tempering before use |
| Starts study (160 LHS starts) | done: 8 starts found the best basin 6/6; no deviation | exploratory |
| Timing-noise recovery | done: s = 0.1 gives Ea SD 19 (vs 3.5) and coverage 4/12 | exploratory; never replaces criterion 4 |
| Per-series random time-scale (or simulation-calibrated interval inflation) | built and tested on synthetic data (5e): Ea SD 19 -> 5.2 and coverage 4/12 -> 11/12 at s 0.1; costs 1.8x width when there is no timing noise; under a lag or per-lot ripeness offset (5f) it helps (interval score 3x lower) but covers only 7/12 and 8/12; tau must be fixed in advance and both directions cost (5g), tau 0.3 from the literature; at Ea 35 near ideal (8/8, no bias), at Ea 90 covers 8/8 but both models read ~18 low (5h) | labelled sensitivity after the gate; tau to be fixed before any real score |
| Timing metrics (onset, peak time, peak-height ratio) | to log before any real score | secondary metrics |
| Extra baselines (log-normal/Gompertz peak with Arrhenius time; nearest-temperature Q10 curve) | planned | exploratory, "also reported, no test" |
| Inside/beyond training window split of fold scores | planned | exploratory diagnostic |
