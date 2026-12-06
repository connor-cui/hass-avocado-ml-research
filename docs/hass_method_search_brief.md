# Brief for deep research pass 2: method combinations and new methods

AI-written (Claude), 6 Dec 2026, using the instant-prompt skill from the user's request: "see which combinations of methods or new methods we can try. like what else can we do and implement? consider existing methods that we can implement and possibly new methods that we can implement from the future works section."
Input: `reports/Hass ML methods audit.md` (pass 1). This brief went to the deep-research skill unchanged.

## Question

Which **combinations of methods**, **existing methods not yet applied in this project**, and **new methods built from the literature's future-work sections** could this project implement next, and which are worth doing first?

## What the project already has (do not re-propose these as new)

- **Gwanpua, Qian & East (2018) Hass ethylene/ripening ODE.** 8 states; inferred θ = log Vmax, log kdiff_ref, log kclim_ref, logit fclim0.
- **Study 1:** UDE plus STLSQ symbolic law. Non-inferior to a GP on point error; failed on an unseen ethylene treatment; the law was withdrawn (not identifiable).
- **Studies 2, 2b and 2c:** amortized NPE.
  - 2: Gaussian, failed.
  - 2b: bounded mixture density network, passed SBC and coverage.
  - 2c: design-conditioned; in progress; out-of-study test on Eaks 1983.
- **Study 3:** neural emulator plus Metropolis-within-Gibbs hierarchical Bayes. Not met; the sampler never converged.
- **Ailsa Craig tomato structure transfer:** multi-lab, leave-one-lab-out, synthetic recovery and noise-robustness tests.
- **The audit's 24-item action list:** fixes, Study 3b (NUTS), Study 1b (constrained UDE plus E-SINDy), tomato hierarchical Bayes, ensembles and balanced NPE, an ABC baseline, noise-model sensitivity, Bayesian experimental design, the WUR and Shepard data. Pass 2 may combine or extend these, but must not just restate them.

## Sub-questions (one researcher each)

1. **Combinations within simulation-based inference.** For example:
   - NPE with misspecification-robust training or a learned model-discrepancy term;
   - amortized hierarchical NPE linking barrels or labs;
   - NPE with amortized Bayesian experimental design;
   - NPE with sequential refinement at a real observation;
   - ensembles or conformal recalibration of posteriors.

   For each: is there a maintained implementation (`sbi`, BayesFlow, other), and has it been shown on ODE models?
2. **Hybrid mechanistic and ML combinations for correcting model structure.** For example:
   - a GP or latent-force discrepancy on top of the ODE;
   - an identifiability-constrained UDE combined with SBI (amortized inference over a hybrid model);
   - symbolic regression combined with Bayesian model selection or averaging over candidate rate laws;
   - neural controlled or event-based ODEs for discontinuous storage histories (transfers between temperatures).

   Which of these address Study 1's failure (an input range never seen in training)?
3. **Transfer across conditions and species.** For example:
   - power or commensurate priors carrying Hass posteriors to tomato;
   - multi-task GPs or hierarchical meta-learning across fruit, cultivars and labs;
   - transfer of temperature dependence (Arrhenius or Ea) with an informative prior;
   - domain adaptation for amortized inference (sim-to-real).

   How is transfer success measured in published work?
4. **New methods from future-work and open-problem statements** in postharvest, digital-twin and SciML reviews (2020–2026), and in the SBI and UDE papers pass 1 cited. Turn each repeated gap into a concrete, implementable study design for this project. Gaps include:
   - extrapolation beyond later days;
   - the batch's initial state ("biological age") as a latent variable;
   - discontinuous storage histories;
   - standardized uncertainty reporting;
   - cross-cultivar and cross-season protocols.

   Say which designs appear nowhere in the literature (absence of evidence, with the searches used).
5. **Enablers.** Which public or digitizable datasets would let each candidate be tested out-of-study? Which proper scores (CRPS, log score, interval score, C2ST) and baselines (published parameters, GP, persistence, ABC) does each one need? What does it cost on this laptop?

## Constraints (hard)

- **Compute:** CPU only, about 1–2 GB of free RAM, Windows, Python 3.12, PyTorch. No Julia. JAX/NumPyro may or may not install, so give a PyTorch fallback.
- **Data:** published data only; the student cannot collect fruit. Real Hass and tomato measurements anchor every final claim.
- **Rigor rules:**
  - never refit a model on its own generated trajectories as if they were measurements;
  - calibration is not validation;
  - do not invent fruit-level Km values (for example from DLERKm);
  - each new study needs a hashed protocol with kill criteria before scoring, fold-honest evaluation, and comparison against the hardest baseline.
- **Citations:** cite only sources actually opened, with DOI or arXiv ID and verification level, and no invented citations. Literature up to December 2026.

## What a good answer contains

For each candidate method or combination:
1. what it is, in two sentences, with the core citation;
2. which existing study, code or data it builds on;
3. the scientific question it would answer that the current studies cannot;
4. novelty status: done before (cite) or not found (searches listed);
5. feasibility: libraries, estimated runtime and RAM, and the hardest step;
6. a preregistrable success criterion and kill criterion, and the hardest baseline;
7. risks and failure modes.

Then rank the top 10 by value per unit of effort, and mark which can run in parallel with Study 2c without competing for RAM.
