# Brief for deep research pass 4: small ML / CS add-ons for one part of the model, and the fixes that reach research grade

AI-written (Claude), 8 Dec 2026, using the instant-prompt skill. It is built from the student's request:

> research existing works ... their working methods, future works to see what potential methods could work, and look at your list of reasons why it's not research grade ... make it research grade ... We just need like a tiny portion of it where machine learning or complex computer science ideas speed it up a bit ... even slightly would work ... don't go too complicated ... don't give up on the work so far

**Builds on (do not repeat their proposals unless their status changed):**
- `reports/Hass ML methods audit.md` (pass 1)
- `reports/Hass ML new method combinations.md` (pass 2)
- `reports/Hass ML research grade review.md` (pass 3, with 20 ranked gaps)
- `docs/hass_direct_ml_STATUS.md` and `model/hass_direct_ml/README.md` (what is done)

## Question

Two tracks, both required:

1. **Track A: small add-ons.** Which **small, not-too-complicated ML or computer-science components** could be inserted into **one part** of the Gwanpua 2018 Hass ethylene/ripening model, or its calibration and forecast pipeline, to make it **slightly more accurate, better calibrated or faster**? Look for methods that, as far as a documented search finds, have never been applied to this model or to ethylene/ripening ODEs. The rest of the model stays mechanistic.
2. **Track B: fixes.** For the gaps that remain in pass 3's list, what is the **concrete, cheapest way to implement each fix** on this laptop now?

## What exists already (read before searching)

**Model.** The 8-state Gwanpua ODE with the Eq. 14 barrel mass balance (`model/hass_direct_ml/study3m.py`). Inferred θ = log Vmax, log kdiff_ref, log kclim_ref, logit fclim0, with Arrhenius temperature terms.

**Data:**
- 10 barrels from one study at 5, 10 and 20 °C, with 4-7 readings each;
- Eaks 1983 Hass (5 series) and Eaks 1978 Hass (digitised, including 35-40 °C);
- the Ailsa Craig tomato multi-lab digitised data (branch `ailsa-craig-tomato`).

**Already tried, with outcome:**

| Study or check | Outcome |
|---|---|
| UDE softening-rate term (Study 1) | Non-inferior; fails on an unseen treatment |
| Gaussian NPE (Study 2) | Not evaluable |
| Mixture NPE (2b) | Met on simulations |
| Design-conditioned NPE (2c) | Not met on Eaks 1983 |
| Emulator + hierarchical Bayes (3) | Unconverged |
| Consistent emulator + home-made HMC (3b) | Failed its gate |
| Home-made NUTS (3c) | Drafted, not run |
| Misspecification detectors (P1, P1b) | Network scores at chance |
| Leak-free and mass-balance forecasts (3i, 3m) | Inconclusive against a GP with leave-one-barrel-out recalibrated intervals |
| Equivalence analysis | 10 barrels cannot rule out differences of about 20-50% |
| Barrel-level bands | Wide; comparisons not interpretable |
| Identifiability diagnostic (3c-D) | Running |

**Known weak spots** (natural places for a small add-on):
- **Temperature.** The Arrhenius-only temperature response predicts a day-1 climacteric at 35-40 °C where Eaks saw suppression (P1b).
- **Batch state.** The batch initial state ("biological age", fclim0) varies by barrel.
- **Emulator error.** The emulator's error (RMSE 0.0168) is ignored in the likelihood.
- **Residuals.** Mechanistic residuals are structured, e.g. early-peak timing.
- **Speed.** Calibration and sampling are slow: 7 ms per ODE solve, and a home-made sampler at 6.7 ms per gradient.

## Sub-questions (one researcher each)

1. **Small hybrid insertions into mechanistic ODEs with tiny data.**
   - Which published grey-box or hybrid methods replace or correct **a single term or state** of a mechanistic ODE and gave **measured gains**, even small ones, with a few dozen to a few hundred observations?
   - Fields to search: postharvest/food, bioprocess, pharmacokinetics/PK-PD, crop and ecology models, 2015-2026.
   - Examples to evaluate (not to assume):
     - a learned or semi-parametric temperature-response correction (e.g. cardinal-temperature or Sharpe–Schoolfield forms against a tiny neural/GP multiplier);
     - a GP/latent-force correction on one rate;
     - a learned batch initial state;
     - monotonic or shape-constrained networks for a rate law;
     - a symbolic-regression correction with model selection.
   - For each: the equation or state it sits in, data size, gain size, failure modes, and whether it has been applied to ethylene or ripening models (cite, or "not found" with the searches used).
2. **Forecast combination and residual correction with ≤ 10 groups.**
   - Does stacking or Bayesian model averaging of a mechanistic forecaster with a GP (Yao et al. 2018 stacking; Kennedy–O'Hagan discrepancy used for prediction; GP residual correction of ODE output) give reliable small gains in published small-group settings?
   - How should weights be learned fold-honestly with 9 training groups (nested leave-one-group-out)?
   - What gain is typical, and when does combination fail?
   - Give an evaluation design that could detect a slight improvement here: paired by reading within barrel, a preregistered margin, power.
3. **Small computer-science speed-ups for one component.**
   - Candidates: GP or deep-ensemble emulators **with uncertainty**; differentiable ODE solvers (JAX/diffrax, torchdiffeq with adjoints) giving exact gradients for least squares or MCMC; forward sensitivities in SciPy; Bayesian optimisation or multi-start strategies for calibration; vectorised or batched ODE solves; caching and compilation (numba, torch.compile).
   - For an 8-state stiff-ish ODE on a CPU-only Windows laptop with 14 cores: which give the largest speed-up for the least code?
   - Give install steps (any install goes to the D: drive), the realistic speed-up and accuracy risks, and any published use on ripening models.
4. **Past works, what worked, and their future work.**
   - Gwanpua et al. 2018 and papers citing it (2018-2026), other ethylene/ripening/climacteric models for avocado and tomato (for example Tijskens-type, Génard-type, East/Gwanpua group, Hertog), and digital-twin papers.
   - For each: what modelling choice worked, the stated future work, and which ML/CS ideas have already been applied to ethylene or ripening kinetics.
   - Give special attention to how others model **high-temperature suppression of ethylene** (above about 30 °C) and **batch-to-batch variation**.
   - List future-work items that a small add-on from sub-questions 1-3 could address.
5. **Implementing the remaining research-grade fixes.** For each still-open gap in pass 3's table, give the cheapest concrete implementation. Gaps:
   - established-sampler replacement (Pyro NUTS with a `potential_fn` on the existing PyTorch emulator; NumPyro; CmdStanPy with the exact ODE), with Windows install specifics;
   - ArviZ cross-checks of home-made R-hat, ESS and PSIS;
   - `sbi` SBC/TARP re-diagnosis of frozen networks;
   - OSF or Zenodo preregistration for a student;
   - ways a high-school student can get a human methods review (mentor, university lab, preprint feedback);
   - left-censoring of near-zero readings;
   - digitisation-error propagation;
   - a leave-one-temperature-out split.

   Give expected effort and runtime.

## Constraints (hard)

- **Compute.** Windows 11 laptop, 14 CPU cores, no GPU, Python 3.12, PyTorch 2.15 CPU. Installs are allowed (the student gave permission on 8 Dec), but downloads and environments go on the **D: drive**. No deleting files.
- **Data.** Published data only; the student cannot collect fruit. Real measurements anchor every claim.
- **Scope.**
  - Small means one component, a few hundred lines of code at most, and hours, not weeks, of compute.
  - Prefer established libraries over home-made code. The pass-3 diagnosis was that home-made tools are where this project breaks.
- **Rigor rules:**
  - Never refit on generated trajectories as if they were measurements.
  - Calibration is not validation.
  - Do not invent fruit-level Km values.
  - Every new study needs a hashed protocol with kill criteria before scoring, fold-honest evaluation and the hardest baseline.
  - Earlier verdicts stay as reported.
- **Citations.** Cite only sources actually opened, with DOI or arXiv ID and verification level. No invented citations. Literature up to December 2026. "Not found / never applied" claims list the searches used.

## What a good answer contains

1. **For each candidate add-on:**
   - what it is, in two sentences, with its core citation;
   - **exactly where it plugs in** (which equation, state, or pipeline step of the Gwanpua model);
   - the expected size of gain (accuracy, calibration or speed) with evidence;
   - novelty status for ethylene/ripening models;
   - libraries, runtime and RAM;
   - a preregistrable success rule, kill rule and hardest baseline, and whether a slight gain is **detectable** with these data;
   - risks.
2. **The top 5 add-ons ranked** by expected value per unit of effort, marking which can run at the same time as the Study 3c work.
3. **A fix plan**, one row per open pass-3 gap: the concrete implementation, effort, runtime, and whether it needs a person or new data.
4. **A combined order of work** that keeps every earlier result and verdict intact.
