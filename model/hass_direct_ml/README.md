# Direct ML inside the Gwanpua 2018 Hass model: three preregistered studies

Status (2 Dec 2026): **exploratory**. Every dataset here was analysed earlier in this project, so a "success"
means the method works on these data, not that it is confirmed. Confirmation needs unseen data.

Protocol: `protocol_as_hashed.json` (SHA-256 `2686967c…`, stamped 2026-12-02 18:49 UTC in
`prerun_hashes.json`, before any model in this folder was fitted). `protocol.json` holds the same text plus
clarifications. Those were committed to GitHub in `943ebd0` at 14:46 local time, before Study 2 trained and
before Study 3's emulator was saved. It also holds a resource-only deviation.

| # | Method (where ML goes in the model) | Preregistered verdict | One-line result |
|---|---|---|---|
| 1 | **Universal differential equation (UDE)**: a small neural network replaces only the softening-rate term, fed by the published model's own states; then symbolic regression (SINDy/STLSQ) turns it back into an equation | **Met** (non-inferiority) | 80.4 Hz CV error: matches black-box ML (GP 78.8) and beats the mechanism (93.9 refit, 105.6 published). Fails on an unseen ethylene treatment (226.7 Hz). |
| 2 | **Neural posterior estimation (simulation-based inference)**: a network trained on 120,000 model runs returns the parameter posterior for a barrel in about 1 ms | **Not met** (see erratum 1: the check could not be evaluated) | Calibration on simulations passes; agreement with exact MCMC failed, but the MCMC reference never converged. |
| 2b | **Bounded mixture-density NPE** (follow-up, preregistered before training) | **Met** | Calibrated on 1,000 simulations (coverage and rank tests pass); all medians within 0.25 of exact MCMC on T02/T05; 8 ms per posterior. |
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
  - The next real test is to apply the frozen network to a Hass ethylene series it has never seen.
- **Hierarchical pooling (Study 3) did not help.**

## Files

`protocol*.json`, `prerun_hashes.json`, `barrels.py` (data + exact ODE), `simbank.py` (120,000 runs),
`study1_ude.py`, `study2_npe.py`, `study2b_mdn.py` (+ `protocol_2b*.json`, `prerun_hashes_2b.json`), `study3_hier.py`, post-hoc `study1_nested_law.py` and `posthoc_mcmc.py`;
`results_study*/` hold the outputs, and `*.log` hold the run logs.
