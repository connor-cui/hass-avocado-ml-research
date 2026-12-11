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
| Share of Ea information from A3 15 C | **99.3 %** (20 C 0.7 %, every 25 C series 0 %) | One series decides Ea. 25 C is the reference temperature, so the five A1 traces and A3 25 C say nothing about Ea. |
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
Exploratory test: section 5b (PENDING).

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
PENDING.

### Earlier dry runs (made-up daily design, true Ea 70; 2 replicates per truth)
Truth 35: 35.8, 36.9 (both cover). Truth 59: 40.2 (genuine likelihood optimum, does not cover), 59.2 (covers).
Truth 90: 62.7 (genuine optimum; 16 starts agree; non-PD Hessian -> counts as failure) and 71.0 (converged after
the 3-round fix; profile 54-150, one-sided, covers).

## 6. Uncertainty methods

| Check | Result | Meaning |
|---|---|---|
| Laplace SD vs profile width (truth 35, 10 replicates) | Laplace 0.9-2.4 kJ/mol vs profile-implied about 2.5 (half-width about 4.8) | Laplace is overconfident by 1.5-3x even where the Hessian is positive definite. Profiles, not Laplace, should carry the uncertainty (they already do for coverage). |
| Laplace at a threshold optimum (truth 90) | NaN (non-PD) or 0.02 kJ/mol (absurd) | Laplace is meaningless at kinks. |
| ODE solver tolerance (rtol 1e-8 vs 1e-10 vs 1e-11) | objective changes by at most 3e-5 around a truth-90 optimum | The kinks are real model behaviour, not solver artefacts (concern raised by O'Brien et al.). |
| Ensemble MCMC (candidate; `momotaro/sampler.py`) | works (0.014 s per evaluation, acceptance 0.38); 300-step chain still drifting; 3000-step run PENDING | Candidate secondary method for posterior intervals at kinks. |
| Starts needed (8 fit / 4 recovery vs 160 LHS) | PENDING | Decides whether the frozen start counts miss the best basin. |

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

## 8. Diagnosis: what is going wrong (ranked)

1. **Ea rests on one series.** 99 % of the Ea information is the A3 15 C trace. Any problem with that series
   (digitisation, an atypical fruit lot, the window ending before the climacteric) decides the E1/E2 outcome.
2. **Threshold mechanics make Ea fragile.** Timing depends on a tiny gap above f*; above about 85 kJ/mol no 15 C
   climacteric is possible, so high Ea values are unidentifiable and criterion 4 may fail at truth 90 (the report
   estimates a 38-78 % chance of tripping the ">5 of 50 failures" rule if 10-15 % of replicates land on a kink).
3. **The priors put most mass on "no climacteric"** at 15 C; the Ea prior SD (20) equals the realistic data SD.
4. **Laplace is overconfident** (1.5-3x) where it works and meaningless at kinks.
5. **Precision is overstated** by both the Fisher analysis and the frozen recovery simulator, which ignore
   between-fruit timing variability (testing in 5b).
6. **The comparator is fragile** in two folds (2-series fit; time extrapolation), which makes those folds weak
   tests of the model.
7. **Statistical power is tiny by design:** 3 LOTO folds cannot give a sign-test p below 0.125 even if the model
   wins all three; judge per-fold differences against the 10 % margin.

## 9. Refinements: done, running, planned

| Item | Status | Protocol status |
|---|---|---|
| Convergence check repeated up to 3 Powell rounds | done (d669259) | logged implementation fix, synthetic evidence |
| Design identifiability, prior predictive, eigen, centring | done | exploratory, gate-free |
| Threshold derivation | done | documentation |
| Solver tolerance check | done | added check |
| Ensemble MCMC sampler | code done; long test PENDING | candidate secondary method; not in frozen protocol |
| Starts study (160 LHS starts) | PENDING | exploratory; a repair deviation only if the frozen start counts demonstrably miss the best basin |
| Timing-noise recovery | PENDING | exploratory; never replaces criterion 4 |
| Timing metrics (onset, peak time, peak-height ratio) | to log before any real score | secondary metrics |
| Extra baselines (log-normal/Gompertz peak with Arrhenius time; nearest-temperature Q10 curve) | planned | exploratory, "also reported, no test" |
| Inside/beyond training window split of fold scores | planned | exploratory diagnostic |
