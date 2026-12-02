# Methods: ML-assisted Bayesian calibration across wild-type tomatoes

Every fixed choice (data, priors, metrics, folds, emulator bar) is in [protocol.json](protocol.json).
It was written before any held-out score existed. Its `amendments` list records the three changes
made afterwards (sampler, emulator v2, convergence-rerun rule), why they were made, and that none was chosen from held-out scores.

## 1. Mechanism (unchanged)

The Gwanpua, Qian & East (2018) equations are used exactly as frozen in
`model/ethylene_model_core.py`: Eq. 1 for the climacteric switch, Eq. 2 for internal ethylene and
Eqs. 8–10 for the hue enzyme. Storage temperature enters only through the paper's Arrhenius rule
(Eq. 11), using the avocado activation energies; that is a transferred assumption.
`WT_synthetic_data_Claude/code/mechanistic_wt_model.py` adds two inputs:

- any storage temperature;
- a starting gas release taken from each series' first reading, or the positive cherry seed when
  that reading is zero.

A unit test checks that the cherry case reproduces `core.simulate` exactly. The analysis fits four
parameters on unconstrained scales: log Vmax, log kdiff_ref, log kclim_ref and logit fclim₀. Km
values, activation energies and all hue terms stay fixed. Only ethylene is modelled, because only
ethylene is reported for all four publications.

## 2. Data

**Primary:** `scripts/ethylene_dataset.py` → `task_view("wt_tomato")`, 27 audited readings in
four series. Each series comes from a different publication:

| Series | Temperature | Readings | Span (days) |
|---|---|---|---|
| Ailsa Craig | 24 °C | 12 | 1–20 |
| Cherry control | 25 °C | 5 | 0–9 |
| Micro-Tom | 20 °C | 5 | 0–28 |
| Rojito | 20 °C | 5 | 0–12 |

The cherry series uses the audited master values `[0, 1, 11, 28, 8]`. The protected notebook
still keeps the legacy `[0, 1, 11, 29, 10]`, and it was not edited.

**Supplement:** five cultivars from Üstün et al. (2022), all from one paper. Their temperature is
an **assumed** 20 °C. They are used only in the secondary analysis and are always held out or
added as one publication group.

## 3. Likelihood and priors

- **Likelihood:** Gaussian on log(y + 0.1), with one noise SD σ shared within a model and a
  HalfNormal(0.5) prior on σ.
- **Initial condition:** index 0 of each series sets the initial condition and is never a datum.
- **Single (the one-specific-type approach):** each parameter has a Normal prior centred on the
  avocado start values, SD 2, truncated to the emulator box.
- **Complete pooling:** one parameter vector shared by every series.
- **Partial pooling (hierarchical):** q_s ~ Normal(μ, diag τ²). μ takes the single-series prior
  and each τ_d gets HalfNormal(1); the scales 0.5 and 2 are run as sensitivity checks.

## 4. Neural emulator (the deep-learning part)

- **Network:** an MLP with layers 6 → 256 → 256 → 256 → 113 and tanh activations, written in
  numpy (no torch or sklearn is installed).
- **Inputs and outputs:** the 4 parameters, temperature and log₁₀ starting gas release map to
  log(y + 0.1) on a 0–28 day grid in 0.25-day steps.
- **Training data:** only exact-ODE runs drawn across the parameter box, never fruit data.
- **v1 failed:** 60k uniform runs gave RMSE 0.086 log units on curves peaking at ≤ 60 µL/kg/h,
  against the preregistered limit of 0.05.
- **v2 passed:** warm-started from v1, then trained on 168k runs concentrated in the physiological
  range (peaks of 0.3–100 µL/kg/h, taken from the literature). It reached RMSE 0.042 and is about
  590× faster than the ODE. Both reports are in `artifacts/`.

**The emulator never decides an answer by itself.** It is used only to evaluate the likelihood
inside MCMC. Each posterior is then reweighted with exact-ODE likelihood ÷ emulator likelihood,
which corrects any emulator bias and gives an effective sample size. Every reported prediction is
an exact ODE solve of the reweighted draws.

## 5. Sampler

Adaptive Metropolis-within-Gibbs with 4 chains started from jittered multistart MAP points:

- 60,000 iterations, the first 15,000 as burn-in, kept every 10th.
- Series blocks are updated together, because they are conditionally independent given μ, τ and
  σ.
- μ is drawn exactly from its normal full conditional.
- Each log τ_d gets a random-walk step.
- A learned, correlated non-centred move shifts μ and rescales τ with z = (q − μ)/τ held fixed.
  It is needed because every series shares one identifiability ridge (Section 8).
- Each chain adapts its own proposal covariance and scale.
- Split R-hat, acceptance and exact-ODE efficiency are reported for every fit.

## 6. Validation design

**Test A: "all wild type"** (leave-one-series-out, which is also leave-one-publication-out)
- For each of the four series, all its readings are hidden except the first k (k = 1, 2, 3).
- Each model is calibrated, and every later reading is forecast.
- The calibration runs inside the fold: training series contribute all their readings, and the
  held-out series contributes only its first k.

**Test B: "one specific type"** (leave-one-reading-out within a series)
- Each reading after the first is hidden in turn.
- Two calibrations predict it: the single-series model (that series only), and partial pooling
  (the other three series plus the rest of that series).

**Full-data fits:** posterior widths, posterior correlations (identifiability) and shrinkage under
single vs partial pooling.

**Secondary:**
- Hold out the whole Üstün paper (five cultivars together).
- Add the Üstün cultivars to the cherry fold, to measure the negative-transfer gap.

**Parity:** cherry single-series posterior from emulator MCMC vs exact-ODE MCMC.

**Baselines on identical folds:**
- a pure-ML Gaussian process on (days since first reading, temperature, log first reading);
- persistence (last value carried forward);
- the project's existing least-squares calibration applied to the first k readings.

**Metrics:**
- primary: mean |log error| on scored readings, with equal weight per series;
- also: MAE in µL/kg/h, 80% interval coverage and the 80% interval score.

**Statistics:** paired per-series differences and sign counts. With four series the smallest
possible one-sided sign-flip p is 1/16, so **no comparison can reach significance**. Differences
are judged against a preregistered practical margin of 0.10 log units.

## 7. Leakage controls

Tested in `test_ml_calibration.py`:

- index 0 is never a likelihood datum;
- k-truncated views contain only readings < k;
- the GP forecast is unchanged when hidden readings are altered;
- the Üstün rows stay labelled "assumed" and out of the primary set.

The emulator trains on simulator runs only. Synthetic trajectories are never scored or treated
as fruit.

## 8. Known limits

- **Few groups:** there are four publications, and cultivar, temperature, clock and lab are
  confounded with publication.
- **Digitized data:** the readings were read off published graphs and are aggregated means, not
  individual fruit.
- **Transferred terms:** the activation energies and Km values come from avocado.
- **Calibration is not validation:** these fits are not external validation. That still needs a
  new, independent tomato experiment, frozen before unblinding.
