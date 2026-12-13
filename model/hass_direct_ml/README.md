# Direct ML inside the Gwanpua 2018 Hass model: preregistered studies

Status (2 Dec 2026): **exploratory**. Every dataset here was analysed earlier in this project, so a "success"
means the method works on these data, not that it is confirmed. Confirmation needs unseen data.

Wording conventions (7 Dec 2026, after `reports/Hass ML research grade review.md`):
- **Verdicts.** **Met**; **not met** (a valid test, with the effect too small or in the wrong direction); **not evaluable** (the reference or the test itself was invalid).
- **"Double independent critique" / "independent review"** below means an **AI adversarial audit**: two Claude subagents read the code and outputs. They are the same model family as the code author, so this is not independent peer review. No human has yet re-run the code.
- **"Conformal" / "CV conformal" intervals** below are **leave-one-barrel-out recalibrated intervals** (the plain jackknife/CV form). They pool readings, not barrels, and carry **no finite-sample coverage guarantee**. With 9 calibration barrels, coverage conditional on the calibration set is roughly Beta(9, 1) (SD about 0.09).
- **"No difference shown"** is **not parity or equivalence**. See `results_equivalence/tost.json` for the equivalence bounds the 10 barrels can support.

Protocol: `protocol_as_hashed.json` (SHA-256 `2686967c…`, stamped 2026-12-02 18:49 UTC in
`prerun_hashes.json`, before any model in this folder was fitted). `protocol.json` holds the same text plus
clarifications. Those were committed to GitHub in `943ebd0` at 14:46 local time, before Study 2 trained and
before Study 3's emulator was saved. It also holds a resource-only deviation.

| # | Method (where ML goes in the model) | Preregistered verdict | One-line result |
|---|---|---|---|
| 1 | **Universal differential equation (UDE)**: a small neural network replaces only the softening-rate term, fed by the published model's own states; then symbolic regression (SINDy/STLSQ) turns it back into an equation | **Conditions 1-2 met on the point rule; condition 3 not validly evaluable** (erratum 3; the nested version failed in 1 of 5 folds). Relabelled 7 Dec (pass-1 audit item 1). | 80.4 Hz CV error: matches black-box ML (GP 78.8) and beats the mechanism (93.9 refit, 105.6 published). Fails on an unseen ethylene treatment (226.7 Hz). |
| 2 | **Neural posterior estimation (simulation-based inference)**: a network trained on 120,000 model runs returns the parameter posterior for a barrel in about 1 ms | **Not evaluable** (erratum 1: the MCMC reference never converged, so the agreement check could not be evaluated) | Calibration on simulations passes; agreement with exact MCMC failed, but the MCMC reference never converged. |
| 2b | **Bounded mixture-density NPE** (second attempt after Study 2 failed; preregistered before training) | **Met** (second attempt) | Calibrated on 1,000 simulations (coverage and rank tests pass); all medians within 0.25 of exact MCMC on T02/T05; 8 ms per posterior. |
| 2c | **Design-conditioned mixture NPE, frozen and applied to an unseen study** (Eaks 1983 Hass, 5 series) | **Not met** | Calibrated on 2,000 simulations (A passed). Only 2/5 exact-MCMC references adequate (3 needed), and on both the network's log kdiff_ref median is about 1.3 off (limit 0.3). |
| 3 | **Neural emulator + hierarchical Bayes**: a network stands in for the ODE so a barrel-level hierarchical model can be sampled; leave-one-barrel-out forecasts | **Not met** | 0.138 vs 0.132 nmol/kg/s for a simple shared refit; better on 4 of 10 barrels. Emulator itself is accurate (RMSE 0.038 log-units). |

## Study 1: UDE for firmness (Cranfield LDV, Spain 300 fruit, 18 °C)

- **What it does technically.** The firmness model is dφ/dt = −r(t)·φ. The rate r(t) is
  softplus(NN(x(t))), where x(t) holds the published model's softening enzyme, internal ethylene,
  climacteric fraction, thermal time and chamber ethylene for that treatment. Only the rate term is learned;
  the rest of the mechanism is kept.
- **What it does biologically.** It asks whether commercial cold-chained Hass soften at a rate the published
  enzyme equation misses, using the model's own enzyme and ethylene states as the inputs.
- **Results** (5-fold CV grouped by fruit, forecast from day 0; mean absolute error in Hz):
  - Fold scores 83.5, 85.9, 69.7, 83.9, 79.2; mean over fruit **80.45**.
  - Baselines on the same folds: GP 78.8, MLP 79.9, ridge 80.4, population mean 86.3, mechanism refit 93.9,
    mechanism published 105.6.
  - Leave-one-treatment-out: box non 81.5, noBox 83.6, **ethyl 226.7** (GP: 78.1, 79.8, 81.2).
  - Chile 12 °C (secondary; data previously viewed): 143.1, the lowest of the models compared
    (MLP 146.5, mechanism 161.7, GP 183.6).
- **Honest reading.** The UDE matches pure ML while keeping the mechanism, and beats the mechanism alone. It
  does **not** beat pure ML. It fails on the one held-out treatment (ethylene-dosed) whose mechanistic inputs
  differ, which is exactly where a mechanism-informed model should help. Its advantage on Chile is a single
  previously viewed dataset.
- **Symbolic law.** The selected 7-term law had a CV error of 79.85 Hz. But its terms were chosen from a
  network fitted to all fruit (erratum 3), so that number is not fully out-of-sample. The nested result is
  below.

**Post-hoc nested check** (`study1_nested_law.py` → `results_study1/nested_law.json`; not preregistered).
- **Method.** Terms are chosen inside each outer fold from that fold's own network, using the same selection
  rule. The law is then refitted on training fruit and scored on held-out fruit.
- **Fold 0 produced no law.** No candidate reached R² ≥ 0.95 against that fold's network.
- **Folds 1–4 match the network** (law vs UDE, Hz):

  | Fold | Law | UDE |
  |---|---|---|
  | 1 | 85.6 | 86.0 |
  | 2 | 69.7 | 69.7 |
  | 3 | 81.9 | 83.9 |
  | 4 | 79.1 | 79.2 |

  The mean over the 240 fruit scored is 79.1.
- **Term choice is unstable.** The selected terms changed between folds: log10 C2H4 appeared in 2 of 4
  folds and fclim in 3 of 4.
- **Conclusion.** A closed-form rate law can reproduce the network out-of-sample when one is found. The
  pipeline is not reliable (1 of 5 folds failed), and the specific terms are not stable, which is consistent
  with erratum 4.

## Study 2: neural posterior estimation (Gwanpua 2018 barrels, ethylene efflux)

- **What it does technically.** It learns a map from a barrel's measured ethylene curve (plus temperature and
  barrel design) to a Gaussian posterior over 4 model parameters: log Vmax, log k_diff, log k_clim and
  logit fclim0. It is trained on 120,000 simulations with noise added. One posterior takes about **1.2 ms**;
  the exact MCMC took 14-17 minutes.
- **What it does biologically.** It gives instant, uncertainty-aware estimates of a fruit batch's ethylene
  production capacity, gas diffusion and climacteric timing from its emission curve.
- **Calibration (simulation-based calibration, 1,000 held-out simulations).**
  - Coverage at 50/80/95% is within ±5 points for every parameter (passes).
  - But the rank-uniformity chi-square exceeds the 5% critical value for k_diff (16.96) and k_clim (22.12).
  - fclim0's 95% coverage is 0.927.
- **Exact-MCMC agreement (T02, T05).**
  - Intervals overlap everywhere, but the median gaps reach 0.58 (limit 0.3), so the check fails.
  - The MCMC reference did not converge (R-hat 1.84 and 1.39), so the failure cannot be blamed on the NPE.

**Post-hoc MCMC reference** (`posthoc_mcmc.py` → `results_study2/posthoc_mcmc.json`; not preregistered).
- **Setup.** Same exact-ODE posterior, run as 4 independent ensembles per barrel (16 walkers, 5,000 steps).
  Starts are spread around the published values, not taken from the NPE.
- **Convergence.** The four ensembles agree on every median to within about 0.15. Formal R-hat is still
  1.37–1.39 between ensembles, so the tails remain uncertain.
- **NPE against this reference:**

  | Barrel | Median gaps (Vmax, k_diff, k_clim, fclim0) | Within 0.3 |
  |---|---|---|
  | T02 | 0.44, 0.07, 0.26, 0.28 | 3 of 4 |
  | T05 | 0.01, 0.46, 0.08, 0.18 | 3 of 4 |

  All 90% intervals overlap.
- **Why it misses.** The exact posterior is skewed (long upper tail in k_diff for T05, a bounded tail for
  T02), and one Gaussian cannot represent either.
- **Reading.** The NPE gets the location right for most parameters in about 1 ms, but its shape is wrong. A
  more flexible, bounded posterior family is the obvious fix. It is tested as Study 2b below.

### Study 2b: bounded mixture-density NPE (preregistered follow-up, criterion met)

- **Preregistration.** `protocol_2b.json` was hashed and pushed in `690a9b6` before training. A clarification
  about the 3.00–3.05 band was pushed in `677d357`, also before training.
- **What changed.** Only the posterior family. Parameters are mapped to an unbounded space with atanh, and
  the posterior there is a mixture of 8 full-covariance Gaussians (a mixture density network). Inputs,
  simulations, noise, split, epochs and seed are the same as Study 2.

| Check | Gaussian NPE (Study 2) | Mixture NPE (2b) |
|---|---|---|
| SBC coverage within ±5 pts (50/80/95%) | yes | yes (0.49–0.53 / 0.77–0.80 / 0.93–0.96) |
| Rank chi-square < 16.9, all parameters | no (17.0, 22.1 fail) | **yes** (8.2, 6.9, 9.0, 8.9) |
| T02 median gap vs exact MCMC (max) | 0.44 | **0.25** |
| T05 median gap vs exact MCMC (max) | 0.46 | **0.19** |
| 90% intervals overlap (8 of 8) | yes | yes |
| Draws beyond the ±3 prior | >5% for T02 log k_diff | 0.38% (all within 3.05) |
| Time per posterior | 1.2 ms | 8 ms |

- **Verdict.** Preregistered success.
- **Caveats.**
  - The design was chosen after seeing why Study 2 missed.
  - The reference MCMC was computed before this protocol, and its own R-hat is still above 1.1.
  - Only two real barrels have an exact reference.
  - The largest gap, 0.25, is close to the 0.3 limit.
- **What this gives the Gwanpua workflow.** A posterior for the ethylene parameters of a new Hass batch is
  calibrated on simulations and agrees with exact MCMC. It takes 8 ms instead of about 15 minutes, which
  makes batch-by-batch or sensor-stream recalibration practical.
- **Real-data use.** Results for every barrel are in `results_study2b/results.json`.

### Study 2c: design-conditioned NPE on an unseen study (preregistered, NOT MET)

AI-written code (Claude). Everything below is in `results_study2c/`.

- **Preregistration and freeze.**
  - `protocol_2c.json` was hashed and pushed on 2 Dec (`75641d9`), before any simulation.
  - Amendments 1 (secondary checks S1–S6) and 2 (trust-radius rule) were hashed before training. The P1 detector
    protocol was hashed before the test.
  - Two simulator deviations were logged before training (`deviations_2c.json`): a resumable chunk cache and a
    solver work cap.
  - Weights were frozen (sha256 `3fa1934f…`) and pushed in `c4f5601` before the network saw any Eaks series.
- **Design.**
  - The barrel one-hot of 2b is replaced by a 30-number design vector: chamber-gas history, temperature and
    pre-storage.
  - The bank holds 250,000 simulations, of which 232,330 were ok. The 17,670 failures are 156 work-cap hits and
    17,514 negative or non-finite outputs.
  - The test is 5 eligible Eaks 1983 series. The reference is an exact-ODE stretch-move MCMC: 4 ensembles × 16
    walkers × 10,000 steps.

| Preregistered check | Result |
|---|---|
| A: SBC coverage on 2,000 held-out simulations within ±5 points | **Passed** (95% intervals 92.4–93.8%) |
| B: ≥ 3 of 5 references adequate, and every adequate one agrees (medians within 0.3, 90% intervals overlap) | **Failed**: 2/5 adequate (control; 2 wk 0 °C), both disagree. log kdiff_ref gap 1.33 / 1.24, logit fclim0 gap 0.81 / 0.92 |
| Secondary: rank chi-square < 16.92 | Failed for log kdiff_ref (17.9) |
| Secondary: Gwanpua T02/T05, same 0.3 rule | Failed on both (T02 kdiff gap 2.06; T05 0.31) |
| Secondary: forecast from first 3 readings beats published parameters | 2/5; from 4 readings (amendment 1) 0/4 |

- **Double independent critique (6 Dec).** Two reviewer agents read the code and outputs. They were not given
  my conclusions. Both confirmed that NOT MET is robust: B fails on the reference count alone, and a perfect
  network would also fail. They found number-changing problems in the secondary checks, which
  `study2c_posthoc.py` corrects (`posthoc_corrections.json`; post hoc, verdict unchanged):
  1. **Stuck MCMC walkers.** The control has 8 of 64 walkers stuck 60–200 nats below the best; 2 wk 0 °C has 2
     of 64. With them removed:
     - adequacy is unchanged (2/5);
     - both series still disagree (kdiff gaps 1.34 and 1.25);
     - the control's apparent "NPE intervals are 3–5× too narrow" disappears (width ratios 0.8–1.5).
     
     The control reference is still not converged: walker R-hat is 2.2 for kdiff after cleaning. It is
     "median-adequate, not converged".
  2. **The S4(b) residual SD was NaN** for 6 wk 10 °C, and NaN reads as "no misfit". Failed or negative
     simulations are now dropped and counted. The flag sits on its threshold for 4 wk 10 °C (0.52 in
     `secondary.json`, 0.48 with a different 200-draw subsample).
  3. **C2ST leaked duplicate rows** and had no floor. With deduplication, standardisation inside each fold and
     a reference half-vs-half floor:

     | | Accuracy |
     |---|---|
     | NPE vs reference | 0.81–0.95 |
     | Floor | 0.53–0.65 |

     The NPE posterior is distinguishable from the reference on every series.
  4. **Trust radius (amendment 2) was never computed.** Only the direct 20 °C control is inside it
     (6,227 neighbours). The others have 103–199 (rule ≥ 200). The one series inside the radius is a clear
     failure.
  5. **Criterion A hides overconfidence.** All four 95% coverages are below nominal (binomial z −2.6 to −5.3
     at n = 2,000). The ±5-point tolerance is about 10 standard errors wide. S2 at about 400 draws per design
     has almost no power.
  6. **Misfit signal not reported.** The reference noise σ piles up at its 0.5 prior bound for 2 wk 0 °C
     (median 0.47) and 4 wk 10 °C (median 0.44).
  7. **The kNN OOD score is useless here.** In the P1 case study (`p1_case_study.json`; 2 chilling-injured
     positives, smallest possible p = 1/21, case study only), the AUCs are:

     | Detector | AUC | p |
     |---|---|---|
     | kNN percentile | 0.00 | |
     | NPE residual SD | 0.70 | 0.29 |
     | Published-parameter residual SD (no ML) | 1.00 | 0.048 |

     Never cite "not OOD" as support.
- **Reference recheck (post hoc, 6 Dec; student asked to "check again").**
  - Protocol `protocol_2c_recheck.json` was hashed and pushed (`a04674b`) before any run. The script is
    `study2c_recheck.py`, with output in `results_study2c/recheck.json`.
  - Two methods that share nothing with the stretch-move sampler were run against the same exact target, with
    σ integrated out:
    - Pareto-smoothed importance sampling: 40,000 draws per series from a defensive mixture of t around the
      MCMC, t around the network posterior, and the prior.
    - Multi-start Nelder-Mead.

| Series | PSIS k̂ / ESS | Recheck verdict (rule fixed in advance) | IS vs clean MCMC medians | Network vs IS (log kdiff_ref gap) |
|---|---|---|---|---|
| Control | 0.47 / 489 | inconclusive (ESS < 1,000) | within 0.07 | 1.39 |
| 2 wk 0 °C | −0.19 / 6,138 | **MCMC confirmed** | within 0.01 | 1.26 (disagrees) |
| 2 wk 10 °C | 0.79 / 82 | inconclusive (k̂ ≥ 0.7) | within 0.12 | 0.52 |
| 4 wk 10 °C | 0.09 / 1,300 | **MCMC confirmed** | within 0.11 | 0.13 (agrees) |
| 6 wk 10 °C | 0.61 / 338 | inconclusive (ESS < 1,000) | within 0.19 | 0.96 |

  - **No missed mode.** On every series, all 10 optimiser starts converged to the maximum the MCMC already
    sampled (≤ 0.17 nats above its best draw, ≤ 0.04 away).
    - The one exception is a second maximum on 2 wk 10 °C. It is 1.2 nats higher and 0.76 from the nearest MCMC
      draw, below the preregistered 2-nat threshold for "missed".
    - This rules out reviewer A's concern that the control might have an under-weighted region near the
      network's median. The control's upper tail for kdiff is still uncertain: q95 is 1.29 by MCMC and 0.55 by IS.
  - **Conclusion.**
    - On the one adequate series whose reference is now confirmed by an independent method (2 wk 0 °C), the
      frozen network is wrong by 1.26 on log kdiff_ref and 0.94 on logit fclim0.
    - It agrees on 4 wk 10 °C. That series was not adequate under the preregistered rule and is outside the
      trust radius, so it cannot be cited as success.
    - The 2c verdict stands: NOT MET.
- **Honest verdict.** On the series that could be checked, the amortised network did **not** reproduce the
  exact posterior for a new lab, assay and design.
  - It is pulled toward the prior centre exactly where the data push log kdiff_ref and logit fclim0 into the
    prior tail. This is partly driven by exact-zero readings logged at log 0.01, which both methods treat as
    exact rather than censored.
  - Passing SBC on simulations (criterion A) did not imply accuracy on a real series. This is the study's
    main lesson.
  - Eaks 1983 is now spent as test data.
- **Not tested, needed next.**
  - A longer or tempered run for the control reference's kdiff upper tail. The PSIS recheck confirmed its median but
    fell short of the ESS rule.
  - Censored treatment of zero readings.
  - An exact-MCMC forecast comparator from the same first k readings, which isolates the amortisation error.
  - Fresh out-of-study data (Eaks 1978 digitised; P1 quantitative test).

## Study 3: emulator + hierarchical Bayes, leave-one-barrel-out

- **What it does technically.**
  - An MLP emulates the ODE's log-efflux curve for each barrel design. Test RMSE is 0.038 log-units on
    realistic curves, which passes the 0.05 gate.
  - A Metropolis-within-Gibbs sampler then fits barrel-level parameters with a shared population
    distribution on 9 barrels and forecasts the 10th from the population alone.
  - The forecasts are re-simulated with the exact ODE.
- **Results** (mean absolute error, nmol/kg/s):

  | Forecast | MAE |
  |---|---|
  | Hierarchical population forecast | 0.138 |
  | Shared least-squares refit | **0.132** |
  | Published parameters | 0.151 |
  | Hierarchical after 2 readings | 0.168 |
  | Refit after 2 readings | 0.136 |

  - Hierarchical better on 4/10 barrels. The criterion needed ≤ −0.01 and a majority; the observed difference
    was +0.005, so it is not met.
- **Honest reading.** Pooling barrels hierarchically did not beat fitting one shared parameter set. The
  sampler also did not converge (R-hat 1.11–1.35 in every fold, hyperparameters only), so the hierarchical
  numbers are approximate. The direction of the verdict is unlikely to change. The 2-reading forecast for
  T02 rests on a degenerate importance sample (ESS 1.4).

## P0 scorecard on Study 3's leave-one-barrel-out predictions (6 Dec 2026, post hoc)

AI-written (Claude).
- **Setup.** Protocol `protocol_P0_scorecard.json` was hashed and pushed (`e7f93e7`) before any computation. The
  code is `p0_scorecard.py`, with output in `results_P0/scorecard.json`.
  - Six forecasters were scored on all 59 readings with proper scores.
  - Re-running Study 3's sampler with the same seeds reproduced its saved MAEs to 6e-17.

| Forecaster (90% interval score, lower is better) | IS90 | 90% coverage | CRPS |
|---|---|---|---|
| A1 hierarchical mechanistic predictive (Study 3) | 3.57 | 0.93 | 0.44 |
| A2 shared refit, one-step Laplace | 3.46 | 0.86 | 0.44 |
| A3 GP, raw | 3.90 | 0.81 | 0.43 |
| A4 GP + leave-one-group-out CV conformal | 3.59 | 0.95 | n/a |
| A5 shared refit + CV conformal | 3.32 | 0.92 | n/a |
| A6 published parameters + CV conformal | 3.50 | 0.92 | n/a |

- **Primary result (A1 − A4 on IS90): −0.02, 95% cluster bootstrap −0.60 to 0.41, no difference shown.**
- **Double independent critique: the computation is faithful, but the result is uninformative.**
  (`p0_posthoc.py` → `results_P0/posthoc.json`, post hoc)
  - **Per barrel:** A4 wins 6 of 10 barrels (sign test p = 0.75). The near-zero mean is driven by T06. A t-interval
    on the 10 barrel differences has half-width 0.67, so differences under about 0.6 units (about 17%) could not be
    detected, and no equivalence can be claimed.
  - **A1 is miscalibrated.** It reaches 93% coverage only with intervals about 3.3 log units wide, its PIT is
    lopsided ([12, 8, 11, 23, 5]), and its sampler never converged (R-hat 1.11–1.35).
  - **It is a replay, not a forecast (reviewer B, verified).** Every forecaster was fed the held-out barrel's own
    measured outlet gas, which the fruit partly produces. The chamber-ethylene README warns the histories are for
    measured-input replay only. With chamber gas set to the nominal inlet (a true forecast input), the rerunnable
    forecasters score:

    | Forecaster | IS90, inlet only | IS90, outlet replay |
    |---|---|---|
    | GP + conformal | 4.36 | 3.59 |
    | Refit + conformal | 4.38 | 3.32 |
    | Published + conformal | 4.25 | 3.50 |

    The leak was worth about 0.8 IS units. A1 cannot be re-scored inlet-only without retraining Study 3's emulator.
  - **Smaller points:** A6 is partly in-sample (Gwanpua calibrated on T01–T09), and the published values centre
    every prior. "Split conformal" in the protocol is really leave-one-group-out CV (jackknife) conformal, which has
    no finite-sample guarantee.
- **Verdict.** There is no evidence that the mechanistic posterior predictive is better calibrated than a cheap
  conformal GP. Study 3's leave-one-barrel-out numbers, and these, are measured-input replays rather than forecasts.

## P1 detector test on Eaks 1978 (6 Dec 2026)

AI-written (Claude).
- **Setup.**
  - Protocol `protocol_2d_trust_P1_amendment_1.json` was hashed and pushed (`3f4d7d3`) before any 1978 value was
    digitised.
  - Two independent digitisations of Figs. 1–2 (`data_eaks1978/`) agree to a mean of 1.5 and at most 9.2 µL/kg/h.
  - Positives: 30/35/40 °C (published high-temperature inhibition). Negatives: 20/25 °C plus the 5 eligible Eaks
    1983 series. Code `study2d_trust_P1_quant.py`, output `results_study2c/p1_quantitative.json`.
- **Preregistered result: PASS.**
  - Primary score_1 (network posterior-predictive residual SD) AUC 0.905, exact p = 0.033.
  - kNN 1.00, Mahalanobis 0.95, PSIS k̂ 0.38 (unreliable).
  - The no-network published-parameter misfit also scored 0.905.
- **Double independent critique: the pass does not survive.** (`study2d_trust_P1_posthoc.py` →
  `results_study2c/p1_posthoc.json`, post hoc)
  1. **The day-0 artefact (reviewer B, verified).**
     - The model's efflux at day 0 is fixed by its initial state, 2.2e-5 nmol/kg/s for every parameter set. So the
       ~8 h reading that the amendment maps to day 0 can never be fitted, and only the 1978 series have one.
     - With it dropped, the network-based scores fall to chance or below: AUC 0.48 / 0.52 / 0.00 / 0.29. This holds
       for digitisation A or B alone, and with 40 °C at the text's < 0.1 µL/kg/h value (0.29 / 0.19 / 0.00 / 0.38).
     - The published-parameter misfit stays at 0.86.
  2. **Source confound.** Even as preregistered, the scores separated 1978 from 1983 among the negatives about as
     well as positives from negatives (AUC 0.9–1.0). Within 1978 alone, the smallest attainable p is 0.1.
  3. **The 40 °C markers are resolution-limited.** At the text value, score_1 for 40 °C is 0.10, the best fit of
     any series. A per-series refit absorbs a temperature-dependence failure, so only shared-parameter scores can
     see it.
  4. **Positives are exactly the series outside the network's 4–25 °C training range.** Holm-adjusted primary
     p-values are 0.04–0.10.
- **Verdict.** The network-based misspecification scores do not detect the known out-of-scope series once a
  scoring artefact is removed. The only detector that worked throughout, both here and in the 1983 case study, is
  the plain published-parameter misfit, which has no ML in it. No "in-distribution" result from scores 1–4 may be
  cited as support for real-data validity.
  - Next fix: a shared-parameter (multi-temperature) misfit test, and scoring the day-0 reading at its true time.

## Study 3m: leak-free forecasts with the paper's barrel mass balance (6 Dec 2026, post hoc on the data)

AI-written (Claude).
- **Setup.** Protocol `protocol_study3m.json` was hashed and pushed (`c372f64`) before any simulation. One
  deviation (verification flow 1e4, for solver stiffness) is in `deviations_study3m.json`. The code is `study3m.py`,
  with output in `results_study3m/`.
  - Gwanpua 2018 Eq. 14 is coupled to the unchanged eight-state model, with the paper's constants: V 0.0095 m³,
    n 20, Vfruit 1.7e-4 m³, FR 0.14 m³/d (validation 35 mL/min). So each barrel's gas is produced by the model
    from its supply, and no outlet measurement is used for the held-out barrel.
  - **Verification.** The fast-flow limit equals the constant-inlet model (1.4e-5). With published parameters, the
    simulated barrel gas matches the 5 measured outlet traces to 0.26–0.66 log units, running 1.1–1.7× high. The
    other 5 barrels have only assumed traces, so they are not a validation.

| Forecaster | IS90 (3m) | change vs 3i | 90% coverage |
|---|---|---|---|
| F1m hierarchical (Study 3 posterior, mass-balance forecast) | 4.96 | +0.02 | 0.90 |
| F2m shared refit + Laplace (consistent) | 5.45 | −1.36 | 0.81 |
| F4 GP + LOGO-CV conformal (unchanged) | 4.36 | 0 | 0.95 |
| F5m shared refit + CV conformal (consistent) | 4.55 | −0.97 | 0.88 |
| F6m published parameters + CV conformal | 4.24 | −0.01 | 0.92 |

- **Primary result (F1m − F4, barrel t-interval): +0.67 [−0.61, 1.96], no difference shown.**
  - It is underpowered and leans toward the GP, which is better on 6 of 10 barrels (Wilcoxon p = 0.38).
- **Post hoc tests** (`results_study3m/posthoc.json`):

  | Comparison | Difference | t95 | Barrels better than F4 |
  |---|---|---|---|
  | F5m − F4 | +0.24 | [−1.10, 1.59] | 5/10 |
  | F6m − F4 | −0.06 | [−1.17, 1.05] | 6/10 |

  F6m's parameters were calibrated on 8 of the 10 scored barrels, so it is not a leak-free forecaster.
- **Double independent critique** (two reviewers; the first pair stalled and was re-run).
  - No code bug. Eq. 14 is implemented correctly (sign, units, flows, supply conversion). There is no new leak, and
    the conformal residuals are in the same regime as the forecast. F3/F4 equal Study 3i exactly, and no fold cache
    was reused.
  - **F1m is a hybrid.** Its posterior is Study 3's emulator posterior, fitted under measured-outlet forcing, so the
    mass balance changed only its forecast step (+0.02).
  - Its under-prediction (PIT [7, 4, 3, 16, 29]; medians 2–3 log units low on T01, T04, T10 and T11) comes from
    population draws that never trigger the climacteric and from a non-converged sampler (R-hat 1.11–1.35). It does
    not come from the gas boundary condition.
  - A fully consistent F1 needs an emulator retrained on mass-balance designs, with a converged sampler such as NUTS.
- **Verdict.**
  - With the paper's own mass balance, the consistently trained mechanistic forecasters reach parity with a
    conformal GP but do not beat it.
  - The mechanism's raw Laplace uncertainty is still overconfident without conformal wrapping. The hierarchical
    forecaster says nothing yet about mechanism versus ML, because its posterior is both mismatched and unconverged.
  - This is post hoc, with 10 barrels from one study.

## Study 3b: consistent emulator + validated HMC for the hierarchical forecaster (6-7 Dec 2026, STOPPED at its gate)

Preregistered in `protocol_study3b.json` (sha256 77b17aaa..., commit `8a18f66`) before any Study 3b simulation,
training or sampling. It is post hoc with respect to the barrel data. Aim: make Study 3's hierarchical forecaster
consistent (an emulator trained on the Eq. 14 mass balance, so no measured outlet gas is used) and converged
(a hand-written adaptive HMC that must first pass a validation on simulated data).

**Verdict: FAILED at the sampler-validation gate. No real barrel was analysed, so Study 3b gives no answer to
either primary question.**

- **Emulator.** v1 failed its accuracy rule (realistic-curve RMSE 0.0631 > 0.05; `results_study3b/emulator.json`).
  Amendment 1 (`protocol_study3b_amendment_1.json`, hashed `06b09d0` before training) allowed exactly one larger
  emulator, judged on simulations only. v2 passed (0.0168). **Deviation:** this reversed a preregistered kill.
- **Sampler validation.** 20 synthetic data sets drawn from the model at fold 0's designs. **1 of 20** met the
  convergence rule (R-hat < 1.01, bulk ESS >= 400, divergences < 1%); 18 were required
  (`results_study3b/sampler_validation.json`). Every failure fails on R-hat; divergences never exceeded 0.65%.
  - 8 runs were near misses (R-hat 1.010-1.031).
  - 5 runs had one chain fully separated from the other three (R-hat about 1.53, ESS about 7).
  - The worst runs (R-hat up to 2.46, ESS 5) had the smallest step sizes and pressed against the +/-3 barrier.
  - The 64-step trajectory cap was hit in almost every iteration, so the planned jittered integration time was
    never realised.
- **Coverage** fell inside its bands (mu 0.84 = 67/80; log tau/log sigma 0.90 = 90/100), but it is **not**
  evidence of calibration: 19 of 20 runs were unconverged, and a sampler that returned the prior would also cover.
- **Gate.** `study3b.py lobo` refused to run ("sampler validation failed: kill (protocol)").
- **Reviews.** Two independent reviews (`results_study3b/review_A.md`, `review_B.md`) found no bug in the HMC, the
  log density or the diagnostics. Review A tested the diagnostics on known chains, and the "one chain apart"
  signature matches the real runs. Four deviations, none verdict-changing, are logged in `deviations_study3b.json`:
  the reversed emulator kill, clipped synthetic truths, the unapplied re-run clause (it could add at most about
  10 runs), and the binding step cap.

**What this means.** This model, sampled by this diagonal-metric HMC with a 64-step cap, does not reliably converge
even on its own simulated data. It says nothing about whether hierarchical pooling helps forecasting, and it does
not show that hierarchical Bayes is infeasible here, because no mature sampler (NUTS with a deeper tree, or a dense
metric) was tried. Study 3's hierarchical result stays invalid (leaky and unconverged). Any further attempt must be
a new, separately preregistered study, and Study 3b stays FAILED whatever it finds.

## Equivalence: what 10 barrels can and cannot say (7 Dec 2026, post hoc)

`posthoc_equivalence.py` → `results_equivalence/tost.json`. It reads saved scorecards only. No equivalence margin was
ever preregistered, so nothing is labelled "equivalent". For each barrel-paired comparison it gives the smallest
margin at which a TOST would have declared equivalence, the minimum detectable effect, and an exact sign-flip p-value.

| Comparison (90% interval score, row − GP) | Mean diff | TOST 90% CI | Smallest margin (share of GP score) | MDE (80% power) | Barrels needed for a ±10% / 20% / 30% margin |
|---|---|---|---|---|---|
| 3m F1m hierarchical − F4 | +0.67 | −0.37 to 1.71 | 1.71 (39%) | 1.78 | 145 / 37 / 17 |
| 3m F5m shared refit − F4 | +0.24 | −0.85 to 1.34 | 1.34 (31%) | 1.87 | 160 / 40 / 18 |
| 3m F6m published − F4 | −0.06 | −0.96 to 0.84 | 0.96 (22%) | 1.55 | 109 / 28 / 13 |
| 3i F1 hierarchical − F4 | +0.75 | −0.61 to 2.10 | 2.10 (48%) | 2.32 | 246 / 62 / 28 |
| 3i F5 shared refit − F4 | +1.58 | −0.52 to 3.67 | 3.67 (84%) | 3.60 | 590 / 148 / 66 |

All five are **inconclusive**, not "parity". The honest statement is: with 10 barrels, the mechanistic and GP
forecasters cannot be told apart, and differences of about 20-50% of the GP's score cannot be ruled out. Any future
comparison (Study 3c included) must preregister its margin and report TOST and MDE. The P0 replay rows are in the JSON
for completeness; they are leaky.

**Barrel-level bands (7 Dec, post hoc; `posthoc_barrel_intervals.py` → `results_equivalence/barrel_intervals.json`).**
Study 3m's reading-pooled intervals were rebuilt so that the barrel is the exchangeable unit. Each calibration barrel
contributes one score (its worst reading), and the 90% band is the largest of the 9. There is no refitting, and this is
a jackknife-style construction with no finite-sample guarantee.

| Forecaster | Barrels fully inside the 90% band | Mean band width | 90% interval score (barrel bands / old pooled) |
|---|---|---|---|
| F4 GP | 9/10 | 5.23 | 5.30 / 4.36 |
| F5m shared refit | 9/10 | 4.45 | 4.47 / 4.55 |
| F6m published | 9/10 | 5.56 | 5.84 / 4.24 |

- **Comparisons are not interpretable.** The apparent F5m − F4 gain (−0.83) is an artefact. In every fold the band is
  set by the worst reading of one of T01, T02, T04 or T10. Folds share 8 of their 9 calibration barrels, so the 10
  barrel differences are not independent.
- **The earlier table is affected too, more mildly.** The same dependence applies to the barrel-paired t/TOST
  intervals above for the recalibrated forecasters (F4, F5m, F6m), because their widths also come from shared
  calibration barrels. Treat those intervals as optimistic.
- **What this shows.** Honest curve-level bands with 9 barrels are wide: about ±2.2-2.8 log units, against a typical
  reading of about −2 to 0.

## Study 3i: leak-free leave-one-barrel-out forecasts (6 Dec 2026, post hoc on the data)

AI-written (Claude).
- **Setup.** Protocol `protocol_study3i.json` was hashed and pushed (`3621458`) before any computation. The code is
  `study3i.py`, with output in `results_study3i/`.
  - The held-out barrel is driven by its constant nominal inlet gas instead of its measured outlet.
  - Training barrels keep their measured outlet.
  - Study 3's sampler was re-run with the same seeds and reproduces its MAEs to 6e-17.

| Forecaster | IS90 forecast | IS90 replay (P0) | 90% coverage | CRPS |
|---|---|---|---|---|
| F1 hierarchical mechanistic (Study 3) | 4.94 | 3.57 | 0.86 | 1.08 |
| F2 shared refit, Laplace | 6.82 | 3.46 | 0.69 | 0.73 |
| F3 GP, raw (inlet feature) | 5.02 | 3.90 | 0.81 | 0.58 |
| F4 GP + LOGO-CV conformal | 4.36 | 3.59 | 0.95 | n/a |
| F5 shared refit + CV conformal | 5.53 | 3.32 | 0.86 | n/a |
| F6 published parameters + CV conformal | 4.25 | 3.50 | 0.90 | n/a |

- **Primary result (F1 − F4 on IS90, barrel t-interval): +0.75 [−0.93, 2.42], no difference shown.**
  - Sign test p = 0.75; Wilcoxon p = 0.85.
  - The result is driven by T02 and T11. The 95% half-width of 1.67 is not a minimum detectable effect, which is
    about 2.3.
- **Double independent critique** (`posthoc_3i_p1b.py` → `results_study3i/posthoc.json`, post hoc):
  - **F1, F2 and F5 are handicapped.** They are fitted on measured outlet but forecast at the inlet, a mismatch the
    GP and published parameters never face.
    - F1 under-predicts: PIT [7, 4, 3, 12, 33], with a median bias of −2 to −3.3 log units on the low-inlet barrels.
    - For the refit, the 2.21 replay-to-forecast change splits into a true leak of 1.06 (A5i − A5) and a
      mismatch handicap of 1.15 (F5 − A5i).
    - The table's "replay" column therefore mixes leak and handicap. It is not the leak alone.
  - **Laplace mechanistic predictives are badly overconfident even when consistent.** An inlet-trained F2 scores
    IS90 10.6 with 54% coverage. The same refit wrapped in conformal intervals scores 4.38. Without a discrepancy
    term, the mechanism's own uncertainty is not usable.
  - **Day-0 outlet as the inlet** (the nominal inlet differs from the delivered gas by up to 40%): F4 scores 4.39 and
    F6 4.61. The conclusions do not change.
  - **Verdict.** Study 3's leave-one-barrel-out numbers (MAE 0.138 vs 0.132) are replays and must not be quoted as
    forecast accuracy; its "not met" verdict stands.
    - Honestly scored, no mechanistic probabilistic forecaster beats a conformal GP or published-parameter conformal.
    - This is not yet a fair test of mechanism against ML: F1 needs a consistent forecast mode, either Gwanpua's
      Eq. 14 headspace mass balance or an emulator retrained on inlet designs. That is the next step.

## P1b: shared-parameter misfit test on Eaks 1978 (6 Dec 2026, post hoc on the data)

AI-written (Claude).
- **Setup.** Protocol `protocol_P1b_shared.json` was hashed and pushed (`7c072fa`) before any fit. The code is
  `p1b_shared.py`, with output in `results_study2c/p1b_shared.json`.
  - One parameter set is fitted at 20 + 25 °C (day 0 dropped), then 30/35/40 °C are forecast with the published
    Arrhenius dependence.
- **Preregistered result: failure rule NOT met.**
  - Benchmark B is the larger single-temperature leave-one-out RMS, 1.83.
  - Forecast RMS: 30 °C 0.86 (in scope), 35 °C 2.67 (unclear), 40 °C 2.66 (unclear); the rule needs > 3.65.
  - The result is the same for digitisation A or B alone, the 40 °C text value, and day 0 kept.
- **Double independent critique** (`results_study2c/p1b_posthoc.json`, post hoc):
  - **The rule was too lax to ever fire.** A peaked curve passing through the data's range caps the RMS near 3.3–3.6,
    and B came from overfit single-temperature fits (4 parameters on 6 points).
  - **The 35/40 °C forecasts are wrong in direction.** They peak on day 1, 17× and 53× above the observed peak, where
    Eaks found suppression (residuals +4.5 and +5.2 log units on day 1).
  - **Alternative rules (post hoc):** 2 × the joint in-sample RMS flags 35 and 40 °C; 2 × each temperature's own
    refit RMS flags all three.
  - **Correction of my earlier wording.** "A shared fit does not even transfer 20 → 25 °C" was wrong. The joint
    20 + 25 °C fit reconciles them (in-sample RMS 0.70 and 0.64); the weak benchmark reflects single-temperature
    identifiability and one-day peak shifts.
  - The day-0 reading (~600× the model's fixed initial efflux) and between-day peaks were dropped, which hides an
    initial-state mismatch.
- **Verdict.** The formal test is uninformative. The residuals show that the Arrhenius-only mechanism predicts an
  early, large climacteric at 35–40 °C where the fruit showed suppression. That is the scope limit an ML correction
  (for example, a learned temperature term) would have to fix, and it is the one this data can motivate but not
  confirm (one lab, 6 readings per series, digitised).

## Small add-ons to one part of the model (8 Dec 2026, post hoc on the data)

Pass-4 research (`reports/Hass small ML addons and fixes.md`) ranked small machine-learning (ML) and computer-science
add-ons that change only one part of the model. Two were run. Each has a hashed protocol, a double AI adversarial
audit (`results_addon_audit/`) and a deviations log.

### Add-on T: temperature response of ethylene production (`protocol_addon_T.json`, `addon_T.py` → `results_addon_T/results.json`)

**Verdict: rule A (2-parameter inactivation term) NOT MET; rule B (GP-learned correction) NOT MET.**

The design was fixed before fitting but after the Eaks (1978) series had already been seen. Two corrections to the
temperature response of ethylene production were tested leave-one-temperature-out on five digitised series (20-40 °C).

- **Rule.** Neither correction met the preregistered rule: a mean held-out error at least 20% below the Arrhenius-only
  model, better in at least 4 of 5 folds.
- **Inactivation term (M2).** It lowered mean error by 8% (1.40 vs 1.52; 4 of 5 folds), but:
  - it made the 30 °C forecast about 3× worse (0.41 → 1.18);
  - its fitted threshold moved between 25 and 35 °C across folds;
  - it lowered production at 20 °C in 3 of 5 folds, failing the preregistered check m(20 °C) ≥ 0.9;
  - it overcorrected at 40 °C. The predicted peak was about 10⁴× too low instead of 14× too high. **The commit message
    calling this a "fix" (3740707) was misleading**; see `deviations_addon_T.json`.
- **GP-learned correction (M3).** It was worse than no correction (1.36×). Its mean, fitted from only four
  temperatures, is confounded with log V_max.
- **Baselines.** Simple no-mechanism baselines beat every mechanistic variant: a GP over (temperature, day) at 0.95,
  and even copying the nearest temperature's curve at 1.12.
- **The only "met".** The inactivation term met the rule only when the 40 °C series was replaced by the paper's
  "no production" statement. That is a sensitivity analysis, and its 40 °C score is largely a floor artefact.
- **What this means.** The data show that the model lacks high-temperature suppression of ethylene production. They
  do not identify its form.
- **Deviation.** The code was not hashed before a smoke test that showed one fold's scores. This could not have
  produced a positive result.

### Add-on Blend: fixed 50/50 forecast combination (`protocol_addon_blend.json`, `addon_blend.py` → `results_addon_blend/results.json`)

**Verdict: non-inferiority to the GP MET (margin 0.5); superiority NOT shown.**

The scores of the GP forecaster (F4) and the mechanistic refit (F5m) were already known. The 50/50 average of their
interval bounds and a non-inferiority margin of 0.5 interval-score units (about 11% of the GP's score) were fixed and
hashed, with the code, before computing.

| Forecaster | Barrel-mean IS90 | Reading-level 90% coverage | Barrel-mean WIS |
|---|---|---|---|
| F4 GP | 4.29 | 0.949 | 0.513 |
| F5m mechanistic refit | 4.54 | 0.881 | 0.471 |
| Blend 50/50 | 4.01 | 0.915 | 0.455 |

- **Primary result.** Across 10 leave-one-barrel-out barrels, the blend's 90% interval score was 0.28 lower than the
  GP's. The one-sided 95% upper bound was +0.19 and the exact sign-flip p = 0.003, so the margin was met.
- **Superiority.** Not shown (two-sided 95% CI −0.86 to +0.29); the blend is better in 6 of 10 barrels.
- **Why this was expected rather than discovered.** Averaging two interval forecasts cannot score worse than the
  average of their scores. The gain came mainly from two barrels where one component missed badly. Part of it is
  narrower intervals.
- **Caveats.** Barrel-level intervals are optimistic, because the folds share 8 of 9 calibration barrels. The blend's
  lower weighted interval score (WIS) is a secondary, largely algebraic result, not evidence of superiority.
- **What this means.** On these 10 barrels, adding the mechanism to the GP did not hurt the GP's interval forecasts.
  Testing whether it helps needs new barrels scored after the blend is frozen.

### 3c-D: identifiability diagnostic before Study 3c (`protocol_3c_diagnostics.json`, `diag3c.py` → `results_3c_diagnostics/diagnostics.json`; synthetic data only)

This used profile likelihoods per barrel design and pooled over the 9 training designs, with 3 truths and noise
levels 0.1, 0.3 and 0.6. It also ran 20-start multistart fits per design and a prior-predictive check. One crash (a
negative seed) was fixed and logged (`deviations_3c_diagnostics.json`). The preregistered rules use truth (a) at
sigma 0.3.

| Parameter | Identified from one barrel (of 10 designs) | Rule outcome for Study 3c |
|---|---|---|
| log V_max | 6 (4 partial) | hierarchical, centred |
| log kdiff_ref | **1** (8 partial, 1 not) | **shared across barrels** (R1) |
| log kclim_ref | 8 (2 partial) | hierarchical, centred |
| logit fclim0 | 5 (2 partial, 3 not) | hierarchical, non-centred |

- **Pooled fits.** With all 9 designs pooled, every parameter is identified at every noise level and truth: the
  population level is well posed.
- **Multistart.** In 7 of 10 designs a single barrel's fit has two or more distinct near-best optima, up to 12.
  These are mostly flat ridges, a likely cause of Study 3b's chains settling in different places. Study 3c must start
  its chains from distinct multistart optima (R3).
- **Prior predictive and noise.** 56% of prior-predictive curves have realistic peaks. P(sigma < 0.05) = 0.08 under
  the noise prior, so the emulator error (0.0168) is not negligible. The emulator variance goes into the likelihood,
  and part of the validation uses the exact ODE (R4).
- **Identifiability depends on the truth.** Under truth (b), kdiff_ref is identified in 8 of 10 designs. The rules
  use truth (a), as preregistered.
- **Link to earlier studies.** That kdiff_ref is barely identifiable from one barrel fits Study 2c's large miss on
  exactly that parameter (about 1.3 off). It also fits the earlier Jacobian check, where its column was about 20×
  smaller than the others. Both links are interpretation, not tests.

### Add-on E: learn batch age from a barrel's first readings (`protocol_addon_E.json`, `addon_E.py` → `results_addon_E/results.json`)

**Verdict: primary NOT MET.**

Add-on E asked whether one batch-level parameter, the initial climacteric fraction fclim0 ("biological age"), could be
learned from a barrel's first readings to improve forecasts of the rest. It was preregistered with hashes, but after
the barrel data were known.

- **Primary result.** With 10 leave-one-barrel-out folds and 2 early readings, the update lowered mean log-scale error
  by 6% (0.757 → 0.709; better in 6 of 10 barrels; 95% CI −0.20 to +0.10; p = 0.50). That is short of the preset
  10% and 7-of-10 rule, and almost all of the gain came from one barrel (T09).
- **Sensitivities.** With 1 or 3 early readings, and on the natural scale (MAE), the update was no better than no
  update, or worse.
- **The fitted shifts.** For some barrels the fclim0 shift changed sign with the number of readings. The shifts
  showed no relation to storage temperature, and they mirrored an equally good alternative update of V_max. The early,
  near-baseline readings therefore do not separate "batch age" from other causes of a level difference.
- **The secondary comparison.** The update beat a plain level shift (p = 0.02). But that level shift was worse than
  making no adjustment, it was one of several secondaries, and it did not hold with a single reading. It shows that an
  unregularised offset is harmful, not that the mechanism adds information.
- **What this means.** The result is negative for this add-on. It does not rule out batch-age effects that later or
  more informative readings might reveal. Audits: `results_addon_audit/addonE_audit_*.md`; minor deviations in
  `deviations_addon_E.json`.

### Study 3c v2: batch-age hierarchy with an established sampler (`protocol_study3c_v2.json`, `study3c2.py`) — FAILED at phase 0

**Verdict: STOPPED at its phase-0 self-test. No real barrel was sampled, so there is no hierarchical posterior, no
tau_f estimate and no primary result.**

- **How the model was chosen.** The model 3c-D's rules chose (35 dimensions) was infeasible on this laptop. In a
  synthetic timing pilot, Pyro NUTS hit the maximum tree depth on every iteration (11.7 s per iteration), and the
  multistart found a flat ridge (`results_study3c2/pilot_3cD_model.log`).
- **The substitute.** The protocol therefore preregistered the batch-age hierarchy instead: logit fclim0 per barrel,
  the other rates shared. It used Pyro NUTS (an established library), emulator variance in the likelihood and multistart
  initialisation. This is a disclosed post hoc substitution made for computational reasons. It departs from the 3c-D
  rules, which kept V_max and kclim per barrel (`deviations_study3c_v2.json`).
- **Phase-0 self-test result.** Pyro passed the 45-dimensional Gaussian (R-hat 1.004, ESS 5,227) but failed the banana
  target: R-hat 1.021 and bulk ESS 255, against limits of < 1.01 and ≥ 400. Its moments were accurate. The validation
  and leave-one-barrel-out gates then refused to run.
- **AI audit** (`results_study3c2/audit_phase0.md`). The failure is genuine and computed correctly. The root cause is
  a **design error of ours**: the iteration budget was cut to 1,000/1,000 without checking that the ESS rule could be
  met on a curved target. It is not a code bug, and it does not show that Pyro is unreliable. The attempt limit allows
  no further variant under this protocol.
- **What this means.** Three hierarchical attempts have now failed at computation or gates (3, 3b, 3c v2), and the
  drafted 3c was never run. Whether pooling helps is still untested. Any new attempt must be the student's decision
  and a new, separately labelled study, with the self-test budget checked against its rule before hashing.

### Checks run the same day (no new claims)
- **`crosscheck_arviz.py` → `results_equivalence/arviz_crosscheck.json`.** The home-made rank R-hat and bulk ESS match
  ArviZ 1.3.0 to machine precision on 100 parameters (0 verdict disagreements). The classic split R-hat matches to
  3e-6. The home-made PSIS k-hat matches ArviZ within 0.003 and known Pareto truth within 0.02. Note that ArviZ 1.x
  `psislw` takes the negated log ratio.
- **`results_equivalence/fd_jacobian_check.md`.** The suspected finite-difference Jacobian bug is not present.
- **`speed_check.py` → `results_equivalence/speed_check.json`** (pass-4 add-on 5; designs and prior draws only, no outcome
  data; 300 solves).
  - The current LSODA settings are already accurate: max error 2.8e-5 log units against a Radau rtol 1e-10 reference,
    about 600× below the emulator error.
  - Removing `max_step` gains only 5%, and BDF is 5× slower.
  - Real speed-ups would need compiled code (numba) or batching barrels into one solve. These were not done.
- **`results_equivalence/pyro_timing_check.md`.** Pyro NUTS runs on this laptop with the existing emulator, at 1-11 s
  per iteration.
- **Environment.** `pyro-ppl` and `arviz` were installed add-only (student-approved); see `requirements_direct_ml_ppl.txt`.

## Errata (independent adversarial review, 2 Dec 2026)

1. **Study 2: the verdict is "not evaluable", not evidence the NPE is wrong.** The preregistered MCMC started
   all walkers in a 0.0003-wide ball and did not converge.
2. **Study 2: posterior beyond the prior's support.** The Gaussian NPE cannot respect the prior's ±3
   bound. For T02, its 95th percentile for log k_diff is 4.41 against a bound of 3.31. T02 also sits near the
   prior edge, which suggests misspecification for that barrel. The simulation bank clips prior draws to ±3
   (1.07% of draws) rather than truncating them as the protocol says.
3. **Study 1: symbolic law not out-of-sample.** Its terms were chosen against the full-data network. The
   code comment cites a "deviation 1" that was never written. The protocol said "threshold by inner CV"; the
   code used "sparsest law with R² ≥ 0.95".
4. **Study 1: two treatments share inputs.** The box non and noBox treatments get identical network inputs
   (chamber ethylene 0 for both), so the network sees only two input trajectories. These are smooth
   functions of time, and the 8-term library is collinear (condition number 68 after standardising). The
   law's coefficients are therefore **not identifiable**, and the law should not be read biologically. A
   closed-box ethylene input for box non is a sensible fix for a future version.
5. **Studies 2 and 3: prior centred on the published values.** The prior is centred on the published Gwanpua
   parameters, which were themselves fitted to these barrels. This is a mild leak into both arms; the
   hierarchical arm lost anyway.
6. **Study 3: emulator extrapolation.** The sampler allowed parameters up to ±4 from published, but the
   emulator was trained only on ±3.
7. **Minor.**
   - The `assumption_high` gas-history sensitivity listed in the clarifications was not run.
   - The protocol's "written: 2026-12-03" is a typo for 2026-12-02 (see the hash stamp).
   - Study 1 integrates with the trapezoid rule, not RK4. This is exact for this form because r does not
     depend on φ.
   - Study 1 chose weight decay with 1,500-step fits but trains for 3,000 steps.
   - Study 1's LOTO used a fixed weight decay of 1e-3.
   - The SBC rank histogram had uneven bins, which slightly inflates the chi-square.

## Bottom line

- **Study 3b (7 Dec, FAILED at its gate).** The consistent hierarchical forecaster could not be validated: only 1 of 20
  synthetic runs converged with the hand-written HMC, so no real barrel was analysed and the pooling question stays open.
- **Study 3m (6 Dec).** With the paper's Eq. 14 barrel mass balance, consistent mechanistic forecasters (refit +
  conformal 4.55) reach parity with a conformal GP (4.36) but do not beat it. The hierarchical forecaster stays
  mismatched and unconverged.
- **Study 3i and P1b (6 Dec).**
  - Study 3's leave-one-barrel-out numbers are replays. Leak-free, no mechanistic probabilistic forecaster beats a
    conformal GP, and Laplace predictives are overconfident.
  - The Arrhenius-only mechanism forecasts a large early climacteric at 35–40 °C where Eaks 1978 found suppression,
    but the preregistered rule was too lax to flag it.
- **6 Dec additions.**
  - P0 found no difference between the mechanistic predictive and a conformal GP. It also showed that Study 3's
    leave-one-barrel-out results are measured-input replays.
  - P1's preregistered pass collapsed after critique: the network-based detectors are at chance once the day-0
    artefact is removed.

- **One method worked as specified (Study 1).** A neural rate term inside the mechanistic softening equation
  reaches black-box accuracy while keeping the mechanism, and is the best model on the external Chile
  orchard. Its symbolic law is not interpretable, and it does not generalise to an unseen ethylene
  treatment.
- **The strongest result is simulation-based inference for the Gwanpua ethylene parameters (Study 2 → 2b).**
  - The Gaussian version (Study 2) had the right location but the wrong shape.
  - The bounded mixture version (2b) met a criterion fixed before training: calibrated on simulations, within
    0.25 of exact MCMC, and about 100,000× faster (8 ms vs 14-17 min).
  - It is still exploratory: the design followed Study 2's failure, the reference covers 2 barrels, and every
    barrel was analysed before.
  - **That real test was then run (Study 2c, not met).** Applied frozen to Eaks 1983, the design-conditioned
    version missed the exact posterior by about 1.3 on log kdiff_ref on both series with an adequate reference.
    Simulation calibration did not transfer to a new lab and assay.
- **Hierarchical pooling is still untested.** Study 3 appeared not to help, but its sampler never converged and its
  emulator used measured outlet gas; the repair (Study 3b) failed its own sampler validation.

## Files

`protocol*.json`, `prerun_hashes.json`, `barrels.py` (data + exact ODE), `simbank.py` (120,000 runs),
`study1_ude.py`, `study2_npe.py`, `study2b_mdn.py` (+ `protocol_2b*.json`, `prerun_hashes_2b.json`), `design_sim.py`, `simbank_2c.py`, `study2c_train.py`, `study2c_test.py`, `study2c_secondary.py` (+ `protocol_2c*.json`, `deviations_2c.json`, `prerun_hashes_2c*.json`), post-hoc `study2c_posthoc.py`, Study 3m `study3m.py` (+ `protocol_study3m.json`, `deviations_study3m.json`), Study 3b `simbank_3b.py`, `study3b.py` (+ `protocol_study3b*.json`, `prerun_hashes_study3b*.json`, `deviations_study3b.json`, `results_study3b/`), Study 3i `study3i.py` (+ `protocol_study3i.json`), P1b `p1b_shared.py` (+ `protocol_P1b_shared.json`), post-hoc `posthoc_3i_p1b.py`, P0 `p0_scorecard.py` and `p0_posthoc.py` (+ `protocol_P0_scorecard.json`), P1 quantitative `study2d_trust_P1_quant.py` and `study2d_trust_P1_posthoc.py` (+ `protocol_2d_trust_P1_amendment_1.json`, `data_eaks1978/`), and `study2c_recheck.py` (+ `protocol_2c_recheck.json`), P1 `study2d_trust_P1_case.py` (+ `protocol_2d_trust_P1.json`), `study3_hier.py`, post-hoc `study1_nested_law.py`, `posthoc_mcmc.py` and `posthoc_equivalence.py`, `posthoc_barrel_intervals.py`, `verify_hashes.py` (+ `results_equivalence/`), 3c-D `diag3c.py` (+ `protocol_3c_diagnostics.json`);
`results_study*/` hold the outputs, and `*.log` hold the run logs.

## Erratum 12 Dec 2026: why the Study 1 UDE fails on the ethylene treatment (code reading, AI-written)

Found during the out-of-distribution literature pass (`research_notes/Hass chilling storage and UDE fixes/ude_ood_fixes.md`)
and checked in `study1_ude.py` by the coordinator:
- `covariates(treatment, T_C)` only distinguishes "ethyl" from everything else. "box non" and "noBox" therefore get
  **identical** network inputs (same published-model states, chamber ethylene 0).
- So in the leave-one-treatment-out fold that holds out "ethyl", the network was trained on **one** input trajectory.
  The chamber-ethylene input is constant in training, and its standardised value for dosed fruit is far outside that
  range. The 226.7 Hz failure is therefore a design limit, not bad luck: no data-driven rate term can learn an
  ethylene effect from a single ethylene history.
- The SINDy law fitted to that network has negative coefficients on fclim and log10 C2H4 (more ethylene, slower
  softening), which is biologically backwards. It reproduces the network; it is not a mechanism.
- Minor: `standardiser()` uses input features from all treatments, including the held-out one. These are model
  inputs only (no labels), so no outcome leaked, but the fold is not strictly input-blind.
- What this changes: nothing in the reported numbers. The reading "fails on an unseen ethylene treatment" should add
  "because the training data contained only one ethylene history". Any fix (for example the published rate times a
  bounded correction, with chamber ethylene removed as an input) can only be checked post hoc on the already-viewed
  ethylene treatment. Only a new ethylene-dosed data set could test it.

### Reference repair, batch B1 (12 Dec 2026): longer exact MCMC for T02 and T05

AI-written (Claude). **Reference repair, not a new test.** The 2b mixture NPE is frozen and its stored posteriors
(`results_study2b/results.json`) were compared unchanged; the preregistered 2b verdict (met) does not change.
- **Rules.** `protocol_reference_repair.json` (25cd14b) and Amendment 1 (`protocol_reference_repair_AMENDMENT1.json`,
  b2daf6b, pushed before this run). The full 10-barrel run was stopped before it saved anything; this subset reruns
  the two barrels the 2b claim rests on with the same sampler and posterior, 4 ensembles x 16 walkers x 12,000 steps
  (6,000 burn-in; 2.4x the old reference), new seeds. Script `reference_repair_2b_subset.py`; output
  `results_reference_repair/repair_2b_subset.json` (+ thinned draws).
- **Results** (parameters in order Vmax, k_diff, k_clim, fclim0):

  | Barrel | Ensemble median spread (max; rule <= 0.15) | Split R-hat between ensembles | Median gap vs frozen 2b NPE | Max gap | All four 90% intervals overlap |
  |---|---|---|---|---|---|
  | T02 | 0.137 (adequate) | 1.02, **1.40**, 1.18, 1.02 | 0.19, 0.19, 0.24, 0.24 | **0.244** | yes |
  | T05 | 0.117 (adequate) | 1.06, **1.40**, 1.08, 1.10 | 0.11, 0.14, 0.06, 0.08 | **0.140** | yes |

- **Reading.** On the longer reference both barrels are median-adequate, both are within 0.25 and both meet the 2b
  rule (max gap <= 0.3 and all intervals overlap). The gaps match the old reference (T02 0.25 -> 0.244; T05 0.19 ->
  0.14). But neither barrel is strict-adequate: k_diff's between-ensemble R-hat is still about 1.40 (old reference
  1.37-1.39), and T02's k_clim is 1.18. Chains 2.4x longer did not lower it, so the k_diff tail is still not pinned
  down by this sampler; the "within 0.25" statement is about medians, and the tails of the reference stay uncertain.
- **Still deferred.** The other 8 barrels and the 2c Eaks repair (declared batch schedule: Amendment 2).

### Reference repair, all 10 barrels (batches B1-B5, 12-13 Dec 2026): pooled result

AI-written (Claude). **Reference repair, not a new test**; the frozen 2b network's stored posteriors were compared
unchanged and the declared 2b verdict (met) does not change. Rules: `protocol_reference_repair.json` + Amendments 1-2
(b2daf6b, a365963; both pushed before their batches ran). Pooled by `reference_repair_combine.py` only after every
batch existed (`results_reference_repair/repair_2b_all.json`). Batch log: `results_reference_repair/batch_log.md`.

| Barrel | Batch | Median-adequate (spread) | Split R-hat (Vmax, k_diff, k_clim, fclim0) | Max gap vs frozen NPE | All 90% intervals overlap | 2b rule |
|---|---|---|---|---|---|---|
| T01 | B2 | yes (0.042) | 1.50, 1.08, 1.19, 1.07 | 0.315 | yes | not met |
| T02 | B1 | yes (0.137) | 1.02, 1.40, 1.18, 1.02 | 0.244 | yes | met |
| T03 | B2 | yes (0.043) | 1.02, 1.04, 1.04, 1.02 | 0.015 | yes | met |
| T04 | B3 | NO (0.211) | 1.15, 1.60, 1.22, 1.15 | 0.154 | yes | excluded |
| T05 | B1 | yes (0.117) | 1.06, 1.40, 1.08, 1.10 | 0.140 | yes | met |
| T06 | B3 | yes (0.120) | 1.03, 1.12, 1.05, 1.08 | 0.909 | yes | not met |
| T08 | B4 | NO (0.167) | 1.03, 1.02, 1.09, 1.07 | 0.199 | yes | excluded |
| T09 | B4 | yes (0.095) | 1.01, 1.01, 1.02, 1.03 | 0.051 | yes | met |
| T10 | B5 | yes (0.081) | 1.04, 1.32, 1.16, 1.10 | 0.322 | yes | not met |
| T11 | B5 | yes (0.119) | 1.02, 1.05, 1.04, 1.02 | 0.080 | yes | met |

- **Pooled (declared counting rules):** 8 of 10 barrels have a median-adequate reference
  (4 also strict, R-hat < 1.1). Of the 8 adequate barrels, 5 are within 0.25 and
  5 meet the 2b rule (max gap <= 0.3, all intervals overlap). The misses are T01 (0.315), T10 (0.322) and
  T06 (0.909), all on k_diff; every adequate barrel's intervals overlap.
- **Reading.** The original claim rested on T02/T05 only; on the full set the network matches the exact reference's
  medians on 5 of 8 assessable barrels and misses k_diff on 3. k_diff is also the parameter whose reference R-hat stays
  high (up to 1.60), so part of the disagreement may be reference uncertainty, not network error.
- **2c (Eaks) repair:** batches C1-C3 not yet run (each ~3 h).
