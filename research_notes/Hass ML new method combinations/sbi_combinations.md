# Combinations within simulation-based inference (SBI) for the Gwanpua Hass ethylene ODE (pass 2, sub-question 1)

Scope and method note. Written 6 Dec 2026 by an AI research agent (Claude); it is pass 2, sub-question 1 of `docs/hass_method_search_brief.md`. It builds on, and does not repeat, `reports/Hass ML methods audit.md` and `research_notes/Hass ML methods audit/sbi_npe.md`. Items the audit already lists (contraction, TARP, C2ST, OOD score, ensembles, balanced NPE, flow ablation, ABC baseline, SA-ABI noise sensitivity, L-C2ST, Study 3b NUTS) are treated as building blocks. Only their *combinations* or extensions are proposed here.

Project facts used throughout come from the pass-1 audit ([audit](../../reports/Hass%20ML%20methods%20audit.md)), which read the project README, `protocol_2c.json` and STATUS:
- θ = (log Vmax, log kdiff_ref, log kclim_ref, logit fclim0), with a ±3 box prior;
- ~6 ms per ODE solve;
- noise is iid Gaussian on log(efflux+0.01) with σ ~ U(0.1, 0.5);
- Study 2b is an 8-component MDN in atanh space trained on 120k simulations;
- Study 2c is design-conditioned, uses a 26-point daily grid with a 0/1 mask, trains on 250k simulations, and its bank is still running;
- 10 Gwanpua barrels (T01–T10) and the Eaks 1983 out-of-study series.

Verification levels follow the audit:
- **full text**: the body was read;
- **abstract**: an arXiv API record or publisher abstract page was read;
- **repo/docs**: a GitHub README or documentation page was read;
- **search-level**: snippets only; re-check before quoting.

Searches run in this pass, used for the novelty statements:
1. `sbi-dev sbi misspecification detection MMD EnsemblePosterior iid NPSE tutorial`
2. `amortized non-linear mixed-effects modeling neural posterior estimation ODE single-cell Arruda`
3. `conformal calibration neural posterior estimation credible regions simulation-based inference 2025`
4. `amortized Bayesian experimental design sampling times ODE pharmacokinetic neural design policy measurement times`
5. `"simulation-based inference" crop OR fruit OR postharvest OR agricultural model neural posterior estimation 2025 2026`

These add to the ~4 agricultural searches from pass 1. "Not found" below always means "not found in these searches", not proof of absence.

---

## 1. NPE plus misspecification-robust training or a learned discrepancy/error model: what exists, what is implemented, what has been shown on ODEs?

### Takeaway
Misspecification-robust SBI now has three recognised families: robust summary statistics, generalised Bayes, and explicit error models. A 2025 review consolidates them (Kelly et al.). Only *detection* is shipped in a maintained library: `sbi` has `calc_misspecification_logprob` and `calc_misspecification_mmd`. Every robust *inference* method (RNPE, the Huang et al. regulariser, ACE/GBI, FMCPE) is research code. RNPE's own code needs NumPyro/JAX, plus Julia for its SIR example. For this project the best-value combination is a detect-then-denoise pipeline: the `sbi` log-prob test, followed by an RNPE-style spike-and-slab error model on 6–8 interpretable efflux summaries, implemented in PyTorch/Pyro. That pipeline gives per-feature misspecification probabilities, which the project has never had. An explicit discrepancy term inside the simulator, with NPE trained over it, is the main alternative. This pass found no paper that does it with NPE.

### Cited Findings
- **The 2025 review's three families.** Kelly, Warne, Frazier, Nott et al. (2025) consolidate three strategies: "robust summary statistics, generalised Bayesian inference, and error modelling with adjustment parameters". They show with an example where popular SBI methods are vulnerable. — [Kelly et al., arXiv:2503.12315; abstract](https://arxiv.org/abs/2503.12315)
- **RNPE's error model.** RNPE puts a spike-and-slab error model on *each standardised summary statistic* (full text, Sec. 2.2):
  - z_j ~ Bernoulli(ρ = 0.5);
  - y_j | x_j, z_j=0 ~ N(x_j, σ = 0.01), the "spike";
  - y_j | x_j, z_j=1 ~ Cauchy(x_j, τ = 0.25), the "slab".
  - The authors chose the Cauchy scale because it "places half the mass within ±0.25 standard deviations".
  - The posterior Pr(z_j = 1 | y), compared with the prior ρ, is read as evidence that statistic j is misspecified.
  - Marginalising over z gives an equal-weight Gaussian/Cauchy mixture per statistic.
  - [Ward, Cannon, Beaumont, Fasiolo & Schmon, NeurIPS 2022, arXiv:2210.06564; full text (Secs. 2.2, 4, 6 read)](https://arxiv.org/abs/2210.06564)
- **How RNPE runs.** It fits an unconditional flow q(x) on simulated summaries and "denoises" the observation by MCMC over the latent clean summaries. It then ensembles the NPE posterior over the denoised samples. The latent variables are sampled with "mixed Hamiltonian Monte Carlo (HMC)… from the NumPyro python package". — [Ward et al., arXiv:2210.06564; full text](https://arxiv.org/abs/2210.06564)
- **RNPE's tasks and results.** One task is an SIR epidemic model with 2 parameters and 6 summaries (mean, median, max, max day, half day, lag-1 autocorrelation). It was misspecified by a weekend reporting delay, and RNPE flagged the autocorrelation statistic as misspecified. Across four tasks, "RNPE consistently outperforms NPE… tending to put more posterior mass on the true parameters whilst also exhibiting more conservative coverage". — [Ward et al.; full text](https://arxiv.org/abs/2210.06564)
- **RNPE's stated limitations.**
  - It is "more computationally costly than NPE, requiring an additional MCMC step and fitting of q(x)".
  - Only "a single choice of error model on a limited number of tasks" was evaluated.
  - If misspecification is found, it may be unclear whether the inference or the simulator failed. RNPE's design separates criticism from inference to avoid this confound.
  - [Ward et al.; full text](https://arxiv.org/abs/2210.06564)
- **RNPE's code.** The reference repository says only "Package is rnpe. Scripts to recreate results in scripts". It has no releases, installs through a conda `environment.yml`, and "The SIR example requires julia". — [danielward27/rnpe on GitHub; repo/docs](https://github.com/danielward27/rnpe)
- **The robust-statistics regulariser.** Huang, Bharti, Souza, Acerbi et al. (NeurIPS 2023) use a regularised loss that "penalize[s] summary statistics that increase the data-model mismatch". It works with NPE and ABC, was shown on high-dimensional, artificially misspecified *time-series* models and on real radio-propagation data, and stays accurate when the model is well specified. — [Huang et al., arXiv:2305.15871; abstract](https://arxiv.org/abs/2305.15871)
- **Generalised Bayes with amortised cost estimation (ACE).** Gao, Deistler & Macke replace the likelihood with a learned expected distance between simulations and data. MCMC can then run for any observation without new simulations. They report it as "an order of magnitude more simulation-efficient" on Hodgkin-Huxley with Allen Cell Types data. Hodgkin-Huxley is an ODE model, although the abstract does not call it one. — [Gao, Deistler & Macke, arXiv:2305.15208; abstract](https://arxiv.org/abs/2305.15208)
- **Flow-matching correction (FMCPE).** FMCPE refines a simulation-trained posterior with "a small set of calibration samples". It needs no knowledge of the form of the misspecification. The abstract calls them "calibration observations" and does not say whether paired ground-truth θ is needed. — [Ruhlmann, Arbel, Forbes & Rodrigues, arXiv:2509.23385 (v5, Jun 2026); abstract](https://arxiv.org/abs/2509.23385)
- **What `sbi` ships for detection.**
  - `calc_misspecification_logprob()` takes the training simulations, the observation and a density estimator fit to simulated x; the docs use `MarginalTrainer`/`MarginalNSFConfig`. It returns `p_value` and `reject_H0` and is recommended "for low-dimensional simulation outputs".
  - `calc_misspecification_mmd()` needs an NPE with an embedding net and works in the latent space; it suits high-dimensional outputs.
  - The default 1,000 shuffles give a minimum p-value of about 0.001.
  - [sbi how-to guide, "How to detect model misspecification"; repo/docs](https://sbi.readthedocs.io/en/latest/how_to_guide/18_model_misspecification.html)
- **No robust inference method in `sbi`.** The `sbi` README lists NPE A/B/C, TSNPE, FMPE, NPSE, Simformer, NLE, NRE A/B/C, BNRE, SNVI and MNLE. It lists no robust-inference method, no balanced NPE and no ABC. `sbi` "requires Python 3.11 or higher" and is PyTorch-based. — [sbi-dev/sbi README; repo/docs](https://github.com/sbi-dev/sbi)
- **NPE-PFN.** Its abstract reports "superior robustness to model misspecification" and use without network training. — [Vetter, Gloeckler, Gedon & Macke, arXiv:2504.17660; abstract](https://arxiv.org/abs/2504.17660)

### Inferences (candidate write-ups, each with the brief's 7 items)

**Candidate A. Detect-then-denoise: `sbi` log-prob test plus RNPE-style spike-and-slab on efflux summaries ("criticise before you infer")**
1. *What.* Each real curve (T01–T10, Eaks) is first scored by an unconditional density test against the simulation bank. Its 6–8 interpretable summaries are then denoised under an RNPE spike-and-slab error model, giving a robust posterior and a per-feature misspecification probability. Suggested summaries: pre-climacteric baseline, peak height, peak day, rise slope, post-peak decline and lag-1 residual autocorrelation (Ward et al. 2022; sbi docs).
2. *Builds on.* The 2b/2c simulation banks, a summary-based NPE trained on them (retrain only), and audit item 10 (the OOD score). It extends item 10 from "is this curve odd?" to "which feature is odd?".
3. *Question answered.* *Which* aspects of real Hass efflux the Gwanpua ethylene module cannot reproduce: peak height? timing? autocorrelated assay noise? It also asks whether conclusions about θ survive once those features are down-weighted. No current study can answer either question. Exact MCMC shares the simulator's blind spots (audit).
4. *Novelty.* RNPE was shown on an SIR epidemic simulator, among others; it is "stochastic" per the paper, so not a deterministic ODE. This pass found no use of it on deterministic kinetic ODEs, plant or postharvest models, design-conditioned or masked NPE, or alongside the `sbi` log-prob test.
5. *Feasibility.*
   - *Libraries:* `sbi` (detection, NPE on summaries) and Pyro NUTS, which runs on PyTorch. The z-marginalised Gaussian/Cauchy mixture likelihood removes the need for NumPyro's mixed HMC; NumPyro is optional if JAX installs.
   - *Runtime:* q(x) is a small flow on 8 dimensions (minutes), and MCMC is over 8 latent summaries per observation (seconds to a minute).
   - *RAM:* well under 500 MB.
   - *Hardest step:* defining summaries that are computable under Eaks-style masks. A peak may fall outside the observation window, so summaries need "not observed" handling or must be conditioned on design.
6. *Preregistrable criteria.*
   - *Calibration (simulations only, labelled robustness experiment, never evidence about fruit):* inject three misspecification types into held-out simulations: AR(1) noise with φ = 0.6, a multiplicative lab scale of ×1.5, and a 2-day time shift. **Success** is RNPE 90% coverage of the true θ ≥ 0.85 on injected cases, where naive NPE is < 0.75. On well-specified held-out simulations, C2ST between RNPE and NPE must be ≤ 0.60.
   - *Real data:* report Pr(z_j=1|y) per summary for each real curve, as a descriptive result.
   - **Kill:** false-alarm rate (Pr(z_j=1|y) > 0.5 on well-specified simulations) above 20%, *or* no coverage gain on injected cases.
   - **Hardest baseline:** an NPE trained on a noise-augmented bank (AR(1), Student-t and scale offsets added to the simulator, the "expand the simulator" remedy in the sbi guide), plus exact MCMC with a σ prior widened to U(0.1, 1.0).
7. *Risks.*
   - The defaults (ρ = 0.5, σ = 0.01, τ = 0.25) were tuned on other tasks.
   - Six correlated summaries may share one misspecification, which the independent per-statistic slab cannot represent.
   - Summary statistics discard information, so the robust posterior is wider than the 2b posterior by construction. Report contraction alongside it.
   - Pr(z|y) is model criticism, not proof of a specific biological cause.

**Candidate B. Discrepancy-augmented, design-conditioned NPE (Kennedy-O'Hagan inside the simulator)**
1. *What.* Add a smooth discrepancy δ(t) ~ GP(0, a²k_ℓ) on log-efflux, plus a lab-level multiplicative offset, to the simulator. Train NPE on (θ, a, ℓ, offset) and report the θ-marginal. This is the "error modelling with adjustment parameters" family in Kelly et al. 2025, carried into amortised NPE. Its prior logic follows Brynjarsdóttir & O'Hagan, as cited in the audit.
2. *Builds on.* The Study 2c simulator and masking code (a new bank) and audit item 21's lab offsets for tomato.
3. *Question answered.* How much of the Eaks-versus-Gwanpua mismatch is a smooth systematic deviation, and does θ (especially fclim0) stay identified once a discrepancy is allowed?
4. *Novelty.* This pass found no NPE paper that trains over an explicit GP discrepancy; the RNPE and Huang abstracts use other routes. Kennedy-O'Hagan discrepancy is classical with MCMC.
5. *Feasibility.*
   - A GP draw on the 26-point grid is a 26×26 Cholesky, which is negligible.
   - The bank is 250k × ~6 ms ≈ 25 CPU-minutes per core, plus chunked writing as in 2c.
   - The MDN grows from 4 to 7 outputs.
   - RAM < 1 GB.
   - *Hardest step:* choosing an informative prior on a and ℓ. Without one, δ absorbs θ (Brynjarsdóttir & O'Hagan, per the audit).
6. *Preregistrable criteria.* **Success** needs both of the following:
   - θ contraction stays ≥ 50% of the no-discrepancy NPE's contraction on Gwanpua barrels;
   - forecast CRPS on held-out late Eaks readings beats the no-discrepancy NPE (paired over series).

   **Kill:** θ contraction < 0.1 on all four parameters (the discrepancy swallows the signal), or SBC fails for θ.

   **Hardest baseline:** the same NPE with a widened noise prior (σ up to 1.0), plus a GP-only forecaster on log-efflux.
7. *Risks.* There is confounding by construction. With ≤ 12 readings per series, the discrepancy and θ trade off, so the result may be "θ not identifiable once discrepancy is allowed". That would be a publishable negative, but it must be planned as a possible outcome.

**Candidate C. Fold-honest robust-statistics regulariser (Huang et al.) with Gwanpua barrels as the "real" set and Eaks as the test**
1. *What.* Train a summary network plus NPE with Huang et al.'s penalty, an MMD between learned summaries of simulations and of *training-lab* real curves. Then test on Eaks, which is never seen in training (arXiv:2305.15871).
2. *Builds on.* The 2c bank and network architecture (retrain only).
3. *Question answered.* Does learning summaries that ignore features the simulator cannot fit improve out-of-study performance on another lab's assay?
4. *Novelty.* Shown on time-series models and radio data (abstract). Not found on biological kinetics, and not found with a leave-one-lab-out design.
5. *Feasibility.* PyTorch, retraining at about 2c cost. Research code only; the authors' code was not checked in this pass. The 10 real curves form a very small MMD sample.
6. *Preregistrable criteria.* **Success:** a lower Eaks forecast CRPS than 2c NPE *and* no loss of SBC calibration on well-specified simulations. **Kill:** SBC fails, or the MMD term dominates (contraction collapses). **Hardest baseline:** 2c NPE with augmented noise.
7. *Risks.* Using real curves in training creates leakage risk: only training-lab curves may enter, never Eaks. The MMD estimate from 10 curves is noisy. The method was designed for many observations.

**Candidate D (lower priority). ACE generalised-Bayes posterior as a misspecification-tolerant comparator.** ACE learns an expected-distance cost and then runs MCMC (arXiv:2305.15208).
- It answers whether a tempered, cost-based posterior predicts held-out Eaks readings better than the likelihood-based one.
- The β (temperature) choice is the hard, partly arbitrary step; it must be fixed in the protocol, for example from Gwanpua-barrel LOBO.
- Cost: retraining plus MCMC per observation; cheap, because θ is 4-dimensional.
- Kill: if no β in the preregistered grid beats NPE on Gwanpua LOBO, do not run it on Eaks.

### Gaps
- The RNPE paper's ODE status: the SIR model is called "stochastic". I did not confirm whether a deterministic ODE variant was used.
- I did not open the Huang et al., ACE or FMCPE full texts or code, so library, backend and RAM requirements are unverified. FMCPE's calibration-set requirement (real observations only, or paired θ) is unclear from the abstract.
- I found no published head-to-head benchmark of RNPE, the Huang regulariser, ACE and FMCPE on one ODE task; the Kelly et al. review may contain one but was read only at abstract level.

---

## 2. Amortized hierarchical NPE and compositional or score-based aggregation: could they replace Study 3's sampler?

### Takeaway
Yes, for the barrel-level question, with a cheaper route than full multilevel NPE. Arruda et al. (ICML 2024) already did amortised *non-linear mixed-effects* inference by reusing individual-level NPE posteriors to infer population parameters, in cell biology and pharmacology. Per the search snippets, this included ODE single-cell translation models. The Study 2b MDN is exactly such an individual-level amortised posterior. A population (μ, τ) posterior can therefore be built on top of it without retraining, and checked against a converged Study 3b NUTS reference. Full multilevel NPE (Habermann et al. 2025, BayesFlow 2 with a PyTorch backend) is the second option. It was validated against Stan only on non-ODE models, and needed about 1 GPU-hour for one case. Compositional score methods (Geffner; Linhart; Arruda 2025; Gloeckler 2025) are built for many observations, or for fully observed Markov transitions. They are poor fits for 10 barrels and a partially observed deterministic ODE.

### Cited Findings
- **Habermann et al.'s ML-NPE.** It factorises p(τ, ω | x) ∏_j p(λ_j | τ, ω, x_j). A local summary network per group feeds a permutation-invariant global network, and one shared local inference network keeps output size independent of the number of groups. Training uses a joint negative log-density loss, and sampling is ancestral. — [Habermann, Schmitt, Kühmichel, Bulling et al., Bayesian Analysis 2025, doi:10.1214/25-BA1570, arXiv:2408.13230; full text (first ~100k characters of HTML)](https://arxiv.org/html/2408.13230v3)
- **Habermann et al.'s case studies.**
  - Air-traffic AR(1) multilevel regression, which is linear and had a 100k simulation budget.
  - A diffusion decision model with 17 subjects and a 20k budget, whose marginals were "highly similar" to Stan's.
  - A 10-subject digit-style model, where hyperparameters showed "much greater uncertainty due to the limited sample size of J=10".
  - None is an ODE model.
  - Training took "about 1 hour on a standard desktop graphics card". Stan took about 6 minutes per fit, or ~1.5 h for full LOGO, against "a fraction of a second" for ML-NPE.
  - [Habermann et al.; full text](https://arxiv.org/html/2408.13230v3)
- **Habermann et al.'s limitations.** The work covers two-level models only. With only "a couple of hundred" simulations, fully amortised methods may fail, and sequential multilevel methods "have yet to be developed and validated". Data outside the training range are a concern. — [Habermann et al.; full text](https://arxiv.org/html/2408.13230v3)
- **Arruda et al.'s amortised NLME.** "Conditional normalizing flows" approximate individual-specific posteriors in an amortised way, "enabling efficient inference of population parameters". Applications are in cell biology and pharmacology. — [Arruda, Schälte, Peiter, Teplytska, Jaehde & Hasenauer, ICML 2024, PMLR 235:1865-1901; abstract](https://proceedings.mlr.press/v235/arruda24a.html)
- **Arruda et al.'s test problems, from search snippets only.** They include single-cell GFP translation after mRNA transfection (an ODE model after Fröhlich et al. 2018), with 200 of 5,488 cells. The fits were reported at least as good as SAEM, and the code is in `arrjon/Amortized-NLME-Models`. — [search-level: ICML poster/bioRxiv snippets](https://www.biorxiv.org/content/10.1101/2023.08.22.554273.full.pdf)
- **BayesFlow 2's backends.** It supports Python 3.12 and 3.13 on Keras 3 with "PyTorch, TensorFlow, or JAX" backends. JAX is recommended as fastest, and the library "will not run without a backend". Tutorials cover "Estimate hierarchical Bayesian models via composition", "Deep Ensembles" and "Bayesian experimental design". — [bayesflow-org/bayesflow README; repo/docs](https://github.com/bayesflow-org/bayesflow)
- **BayesFlow 2's paper.** It adds "design optimization, and multilevel modeling" tools, and includes a "dynamical system parameter estimation" case study. — [Kühmichel, Huang, Pratz, Arruda et al. 2026, arXiv:2602.07098; abstract](https://arxiv.org/abs/2602.07098)
- **Compositional score modelling.** It models the scores of diffused single-observation posteriors and combines them, so it can "naturally aggregate multiple observations at inference time". — [Geffner, Papamakarios & Mnih, arXiv:2209.14249 (ICML 2023 per the sbi README); abstract](https://arxiv.org/abs/2209.14249)
- **Faster tall-data sampling.** Linhart et al. remove the Langevin steps of F-NPSE for tall data (many i.i.d. observations of one θ). They report it "significantly faster and more stable", with tests including a computational-neuroscience model. — [Linhart, Cardoso, Gramfort, Le Corff et al., TMLR, arXiv:2404.07593; abstract](https://arxiv.org/abs/2404.07593)
- **Compositional hierarchical models.** Arruda et al. (ICLR 2026) extend compositional score matching to hierarchical models with an "error-damping estimator". They report stability up to 100,000 data points, a hierarchical AR model and a microscopy problem with over 750,000 parameters. — [Arruda, Pandey, Sherry, Barroso et al., arXiv:2505.14429; abstract](https://arxiv.org/abs/2505.14429)
- **Compositional time-series SBI.** Gloeckler et al. (ICLR 2025) exploit "Markovian simulators" by identifying parameters consistent with individual state transitions and composing them. — [Gloeckler, Toyota, Fukumizu & Macke, arXiv:2411.02728; abstract](https://arxiv.org/abs/2411.02728)
- **Amortised SBI for mixed-effects models.** Häggström et al. build amortised SBI for stochastic nonlinear mixed-effects models in systems biology (Stat. Comput. 2026). — [arXiv:2504.11279, doi:10.1007/s11222-026-10850-8; abstract, cited in pass 1](https://arxiv.org/abs/2504.11279)

### Inferences (candidate write-ups)

**Candidate E. "NPE-as-likelihood" population inference: reuse the 2b MDN to get the barrel population posterior (Arruda-style amortised NLME)**
1. *What.* Under a population model θ_b ~ N(μ, diag τ²) in the network's unconstrained space, the marginal likelihood of barrel b is proportional to ∫ q(θ|x_b) p(θ|μ,τ)/p(θ) dθ. This can be estimated from NPE draws, or semi-analytically because q is a Gaussian mixture, up to the prior Jacobian. (μ, τ) is then sampled with NUTS or a slice sampler over only 8 dimensions. Core citation: Arruda et al. 2024. The exact estimator they use was not verified beyond the abstract.
2. *Builds on.* The trained Study 2b MDN, the 10 barrels, the Study 3 LOBO folds, and the Study 3b NUTS reference as the gold standard.
3. *Question answered.* It gives a converged posterior of τ (barrel-to-barrel heterogeneity) and LOBO predictive distributions in seconds per fold. That makes the audit's "posterior of τ is the scientific answer" cheap, and lets Study 3's question be answered with many refits (prior sensitivity, two τ priors).
4. *Novelty.* Amortised NLME on ODEs is done (Arruda 2024; Häggström 2026). It was not found for postharvest models, nor as a check against a converged hierarchical NUTS on the same data.
5. *Feasibility.*
   - *Libraries:* PyTorch only (the MDN exists), plus Pyro NUTS or `emcee`.
   - *Runtime:* minutes per fold. No new simulations; optional PSIS checks cost about 4k ODE solves per barrel, ≈ 24 s each.
   - *RAM:* < 300 MB.
   - *Hardest step:* the importance weights p(θ|μ,τ)/p(θ) degenerate when τ is small, which is exactly Study 3's likely regime (τ → 0). Use the analytic Gaussian-mixture product where possible, and report ESS per barrel.
6. *Preregistrable criteria.*
   - **Success:** C2ST(μ, τ) against the converged Study 3b NUTS posterior ≤ 0.60 on the full 10-barrel fit, *and* LOBO log predictive density within the NUTS model's paired 90% CI.
   - **Kill / not evaluable:** importance ESS < 50 for more than 2 barrels at the posterior mode of τ, or 3b NUTS itself not converged (rank R-hat > 1.01). In the second case the comparison is "not evaluable", not "not met".
   - **Hardest baseline:** Study 3b non-centred NUTS on the exact ODE (or the ensemble emulator); also complete pooling.
7. *Risks.*
   - The 2b posterior was trained under a uniform ±3 prior. The population density must stay inside that box, or the reweighting extrapolates; this mirrors Study 3 erratum 6.
   - Any NPE miscalibration propagates into τ.
   - With 10 barrels, τ is weakly identified under any method, so report results under two τ priors.

**Candidate F. Full amortised multilevel NPE (Habermann-style, BayesFlow 2, PyTorch backend) for barrels, and later tomato labs**
1. *What.* Train global and local networks on simulated *sets* of J barrels (J sampled from 5 to 12). One forward pass then gives p(μ, τ | all barrels) and p(θ_b | μ, τ, x_b) (Habermann et al. 2025).
2. *Builds on.* The 2c simulator (each "dataset" holds J simulated barrels with their designs and masks), Study 3's folds, and audit item 21 (tomato labs).
3. *Question answered.* The same τ question, with every LOBO or LOLO refit amortised, plus SBC on the *hierarchical* posterior. For tomato, it adds lab-level effects on starting ripeness with exact-refit-equivalent LOLO in milliseconds.
4. *Novelty.* Shown on linear AR, DDM and digits models (full text). No ODE case was found in Habermann. The BayesFlow 2 paper has a dynamical-system case, but it is not hierarchical per the abstract. Not found for postharvest or plant models.
5. *Feasibility.*
   - *Simulations:* 50k datasets × ~9 barrels × 6 ms ≈ 45 CPU-minutes.
   - *Training:* the paper reports ~1 GPU-hour for DDM, so expect several CPU-hours here (estimate).
   - *RAM:* data ≈ 50k × 9 × 26 floats ≈ 50 MB, but the Keras+PyTorch process takes about 0.6–1 GB (estimate). This is borderline next to a running 2c job.
   - *Hardest step:* J = 10 groups is in the regime where the authors saw large hyperparameter uncertainty, and the nonlinear ODE makes the global summary harder to learn.
6. *Preregistrable criteria.* **Success:** hierarchical SBC passes (ECDF bands) for μ and τ; C2ST against 3b NUTS ≤ 0.65 on real barrels; LOBO CRPS non-inferior to 3b within a preregistered margin. **Kill:** τ-marginal SBC fails, or the τ contraction on simulations is < 0.1 (the network has learned nothing about τ). **Hardest baseline:** 3b NUTS, and Candidate E (which is far cheaper).
7. *Risks.* The heavier dependency stack (Keras 3) and CPU training time. The amortisation gap: real barrel sets outside the simulated J or design range.

**Compositional score aggregation (Geffner, Linhart, Arruda 2025, Gloeckler 2025) is not recommended as a Study 3 replacement. Reasons, as inference from the abstracts:**
- (i) Geffner and Linhart aggregate i.i.d. observations of *one* θ (complete pooling), whereas Study 3 needs barrel-specific θ_b.
- (ii) Arruda 2025 targets 10⁴–10⁵ data points; at 10 barrels its scaling advantage does not apply.
- (iii) Gloeckler 2025 composes over *state transitions*, which assumes the Markov state is observed. The Gwanpua model has 8 states but only efflux is observed, so the factorisation does not apply directly.
- The one use worth keeping is NPSE in `sbi` as a "tall-data" check that pools barrels under complete pooling, as a baseline for Candidate E.

### Gaps
- Arruda 2024's exact population-likelihood estimator, and whether the ODE details are correct, are search-level; the full text was not opened.
- Whether `sbi`'s NPSE implements iid aggregation out of the box was not confirmed on the README.
- No CPU timings exist for BayesFlow 2 multilevel training; the runtime above is my estimate.

---

## 3. NPE plus amortised Bayesian experimental design (BOED): choosing storage temperatures and sampling days for published-data searches or a future harvest

### Takeaway
Amortised BOED is mature as methodology:
- DAD (ICML 2021) and iDAD (NeurIPS 2021) amortise adaptive design;
- JADAI (ICML 2026) jointly amortises design and inference;
- BayesFlow 2 ships design-optimisation tools;
- a 2026 preprint applies DAD to ODE systems (bioreactors, a two-compartment PK model).

But this project cannot run *adaptive* experiments, because it uses published data only. The highest-value combination is therefore static: use the already design-conditioned Study 2c NPE as an amortised information-gain "oracle". It scores candidate published designs (which papers to digitise next) and a proposed future-harvest design, with a nested-Monte-Carlo EIG on the exact likelihood as the hardest baseline. That needs no new network training. A robust variant (Gibbs EIG; Barlas, Sloman & Kaski) addresses the misspecification risk.

### Cited Findings
- **DAD.** It trains a design network upfront that outputs the next design "in milliseconds", using contrastive information bounds. — [Foster, Ivanova, Malik & Rainforth, ICML 2021, arXiv:2103.02438; abstract](https://arxiv.org/abs/2103.02438)
- **iDAD.** It extends DAD to implicit models: unlike "previous design policy work that requires a closed form likelihood", it trains on any model with differentiable samples. — [Ivanova, Foster, Kleinegesse, Gutmann et al., NeurIPS 2021, arXiv:2111.02329; abstract](https://arxiv.org/abs/2111.02329)
- **JADAI.** It "jointly amortizes Bayesian adaptive design and inference", training a policy, a history network and a diffusion-based inference network end to end. — [Bracher, Kühmichel, Ivanova, Intes et al., ICML 2026, arXiv:2512.22999; abstract](https://arxiv.org/abs/2512.22999)
- **MINEBED.** A neural mutual-information lower bound lets one "jointly determine the optimal design and the posterior" for implicit models. Search snippets say it optimises blood-sampling times in a PK example. — [Kleinegesse & Gutmann, ICML 2020, arXiv:2002.08129; abstract (PK detail search-level)](https://arxiv.org/abs/2002.08129)
- **DAD for ODE systems.** Strouwen & Micluţa-Câmpeanu (Mar 2026) combine DAD with differentiable mechanistic models and handle nuisance parameters. They test a Monod fed-batch bioreactor, a Haldane bioreactor, a two-compartment PK model and a DC motor. The abstract does not say whether sampling times are designed; a search snippet says the times are fixed and feed inputs are designed. — [arXiv:2603.16146; abstract (design-variable detail search-level)](https://arxiv.org/abs/2603.16146)
- **Robust design.** Barlas, Sloman & Kaski define the "Gibbs expected information gain" for design under misspecification. It improves robustness to outliers and to "incorrect assumptions about the outcome noise distribution". — [arXiv:2511.07671 (v2 Oct 2026); abstract](https://arxiv.org/abs/2511.07671)
- **Decision-aware design.** The Transformer Neural Decision Process proposes designs that target downstream decision utility. — [Huang, Guo, Acerbi & Kaski, NeurIPS 2024, arXiv:2411.02064; abstract](https://arxiv.org/abs/2411.02064)
- **BayesFlow 2 tools.** It includes "design optimization" tools and a "Bayesian experimental design" tutorial ("Perform adaptive sequential experiments"). — [arXiv:2602.07098; abstract](https://arxiv.org/abs/2602.07098); [BayesFlow README; repo/docs](https://github.com/bayesflow-org/bayesflow)
- **Other PK sampling-time design work, from search snippets only.** Gradient-free BOED (arXiv:2103.08026), Wasserstein-gradient-flow batch design with a 15-time PK benchmark (arXiv:2603.12102), and finite-design-set BOED (arXiv:2607.16933). — search-level only

### Inferences (candidate write-up)

**Candidate G. Study 2c NPE as an amortised EIG oracle for (a) ranking published datasets to digitise and (b) a preregistered future-harvest design**
1. *What.* For any candidate design d (storage temperature, pre-storage, chamber ethylene, sampling days encoded as the 2c mask), estimate EIG(d) ≥ E_{θ,x~p(·|d)}[log q(θ|x,d) − log p(θ)]. This is the posterior (Barber-Agakov-type) lower bound that the Rainforth et al. review describes (pass-1 citation, search-level). The bound is computed with the frozen 2c network on fresh simulations, then designs are ranked. A robust variant replaces the likelihood with a Gibbs loss (Barlas et al.).
2. *Builds on.* The 2c design-conditioned network (after its frozen test), the 2c simulator, audit items 22–23 (BOED, WUR and Shepard data), and the tomato temperature gap (only 20–25 °C data).
3. *Question answered.* Which *existing* published Hass or tomato datasets would most constrain θ (and Ea for tomato) per hour of digitisation? Which minimal future design (temperatures × sampling days) would make kclim_ref and fclim0 identifiable? The current studies cannot rank candidate data sources at all.
4. *Novelty.* Amortised BOED on ODEs is done (Strouwen 2026; MINEBED PK). Using a design-amortised NPE *post hoc* as a static EIG oracle to choose which *published* datasets to digitise was not found in this pass's searches 4–5.
5. *Feasibility.*
   - *Tools:* PyTorch plus the existing 2c network; no training.
   - *Runtime:* each design needs about 2,000 simulations × 6 ms ≈ 12 s, so a 200-design grid takes about 40 min.
   - *Nested-MC reference:* 500 outer × 500 inner likelihood evaluations on 20 designs is 5M ODE solves, about 8 CPU-hours. Reuse inner simulations across the outer loop: the likelihood is Gaussian, so it can be evaluated for many x per simulated mean curve.
   - *RAM:* < 500 MB.
   - *Hardest step:* the bound is only as good as q in each design region, so it inherits 2c's design-coverage weakness (audit item 8).
6. *Preregistrable criteria.*
   - **Success:** on 20 held-out designs, the Spearman rank correlation between NPE-bound EIG and nested-MC EIG (exact likelihood) is ≥ 0.8, and the bound gap is < 0.3 nats for the top-5 designs.
   - **Kill:** design-stratified SBC fails in the region of the top-ranked designs, or Spearman < 0.6.
   - **Hardest baseline:** exact nested-MC EIG, plus a local Fisher-information D-optimal design from ODE sensitivities at the published θ.
   - All of this happens in simulation and is a *design proposal*. No simulated trajectory becomes evidence about fruit, and a dataset's value is confirmed only when its real data are scored.
7. *Risks.*
   - EIG under a misspecified model can favour designs that expose model error rather than inform θ, so run the Gibbs-EIG variant as sensitivity.
   - Published datasets rarely report exactly the needed covariates, such as chamber ethylene.
   - Adaptive DAD/JADAI is not useful without the ability to run experiments; do not oversell it.

### Gaps
- I did not open the Rainforth et al. review's section on posterior-based EIG bounds (pass 1 has it at search level only). Confirm the bound and its bias direction before preregistering.
- Whether Strouwen et al. design sampling times or inputs is search-level only.
- BayesFlow 2's design-optimisation API was not inspected.

---

## 4. Sequential or truncated NPE refinement at a real observation as a check on the amortised posterior

### Takeaway
Two maintained, cheap checks exist and combine well into a per-observation escalation ladder:
1. **PSIS-corrected NPE.** The likelihood is tractable here, so NPE draws can be importance-weighted to the exact posterior. The Pareto-k̂ says whether the amortised posterior is trustworthy. This is the core of the "Amortized Bayesian Workflow" (Li, Vehtari, Bürkner, Radev et al., TMLR).
2. **TSNPE** (in `sbi`): a few truncated rounds localised at T02, T05 and each Eaks series, compared with the amortised posterior by C2ST.
3. **Exact MCMC** as the last resort.

This ladder doubles as the "rebuilt reference" pass 1 asked for, and turns the 2c Eaks test into a defensible per-series verdict.

### Cited Findings
- **TSNPE.** It does sequential inference with truncated proposals, "sidestepping the optimisation issues of alternative approaches". It permits coverage tests that scale to many parameters and was on par with prior methods on benchmarks. — [Deistler, Gonçalves & Macke, NeurIPS 2022, arXiv:2210.04815; abstract](https://arxiv.org/abs/2210.04815)
- **TSNPE in `sbi`.** It is listed among `sbi`'s implemented methods. — [sbi README; repo/docs](https://github.com/sbi-dev/sbi)
- **The Amortized Bayesian Workflow.** It combines amortised inference with MCMC through "principled diagnostics" that choose the method per dataset, moving from amortised sampling toward MCMC when needed, with computation reused across steps. It was evaluated on tens of thousands of datasets. — [Li, Vehtari, Bürkner, Radev et al., TMLR, arXiv:2409.04332; abstract](https://arxiv.org/abs/2409.04332)
- **Multilevel limits.** Sequential methods "have yet to be developed and validated for multilevel models". — [Habermann et al.; full text](https://arxiv.org/html/2408.13230v3)
- **Conformal C2ST.** It turns "any trained classifier" into "exact, finite-sample p-values" and was applied to validating NPE against true posteriors. — [Bansal, Chen & Scott, arXiv:2507.17026; abstract](https://arxiv.org/abs/2507.17026)

### Inferences (candidate write-up)

**Candidate H. Per-observation escalation ladder: NPE → PSIS (Pareto-k̂) → TSNPE → MCMC, applied to every real series**
1. *What.* For each real curve:
   - (i) draw 4,000 NPE samples;
   - (ii) compute importance weights p(x|θ)p(θ)/q(θ|x) with exact ODE solves, then PSIS-smooth them and report k̂ and ESS;
   - (iii) if k̂ > 0.7, run 3 TSNPE rounds of 10k simulations;
   - (iv) if TSNPE and NPE disagree (C2ST > 0.65), run long-chain MCMC.

   Core citations: Li et al. 2024; Deistler et al. 2022.
2. *Builds on.* The 2b and 2c trained networks, the 2b MCMC code, and audit items 5 and 9 (agreement metrics, rebuilt reference).
3. *Question answered.* At *each* real observation, not on average: is the amortised posterior correct for this simulator? T02 near the prior edge and the Eaks series are the critical cases. The 2b median rule could not answer this, because its reference never converged.
4. *Novelty.* Not novel as a method (Li et al.). Not found applied to agricultural or kinetic ODE NPE. The novelty is in the out-of-study use.
5. *Feasibility.*
   - *PSIS step:* 4,000 × 6 ms ≈ 24 s per series. Library: `arviz` `psislw`, or a small NumPy PSIS.
   - *TSNPE:* `sbi`, 30k simulations ≈ 3 min plus three small retrainings (minutes each).
   - *RAM:* < 500 MB.
   - *Hardest step:* masked or design-conditioned likelihood evaluation for Eaks, which has to match the 2c noise model exactly.
6. *Preregistrable criteria.* **Success**, for each series: k̂ < 0.7 *and* C2ST(NPE vs PSIS-reweighted) ≤ 0.60; report the count of series passing. **Kill / "not evaluable"** for a series: k̂ > 0.7 *and* the TSNPE/MCMC references disagree with each other. **Hardest baseline:** long multi-start MCMC with rank R-hat ≤ 1.01.
7. *Risks.*
   - PSIS validates *computation*, not *model*, which is the same limit as exact MCMC (audit). Pair it with Candidate A.
   - k̂ can be overly pessimistic in heavy-tailed cases and miss mass the proposal never covers. The proposal is an atanh-bounded MDN, so its support covers the box.
   - It must be hashed as a 2c *secondary* analysis, so it does not alter the frozen primary endpoint.

### Gaps
- The exact diagnostics and thresholds in Li et al. (k̂ cut-off, ESS rule) were not read beyond the abstract. 0.7 is the conventional PSIS threshold from Vehtari's work, which was not opened in this pass. Verify before the protocol.

---

## 5. Posterior ensembles, balanced NPE, calibration-aware training, and conformal or SBC-based recalibration: which combination gives conservative but informative posteriors?

### Takeaway
There are now four distinct, combinable levers:
- (a) ensembles (Hermans et al.; BayesFlow "Deep Ensembles");
- (b) balancing (Delaunoy 2023; BNRE is in `sbi`, but balanced NPE is not listed in the README);
- (c) a differentiable calibration term in training (Falkiewicz et al. 2023, with code);
- (d) post-hoc conformal recalibration, either *marginal* (CANVI) or *local* (CP4SBI, Aug 2025).

Each lever buys conservativeness at the cost of informativeness, so the defensible study is a preregistered *frontier*. Score every combination on one-sided expected coverage and on contraction and C2ST against the PSIS-exact reference from Candidate H. Pick the most informative variant that is never overconfident.

### Cited Findings
- **Differentiable calibration term.** It adds a relaxed calibration error to the NPE/NRE training loss for end-to-end backpropagation. It was "competitive or better" on coverage and expected posterior density across six benchmarks with moderate overhead; code is at github.com/DMML-Geneva/calibrated-posterior. — [Falkiewicz, Takeishi, Shekhzadeh, Wehenkel et al., arXiv:2310.13402; abstract](https://arxiv.org/abs/2310.13402)
- **CANVI.** It conformalises amortised posteriors from several candidate approximators, picks the most efficient, and "provides guaranteed marginal coverage" using only forward-model samples. — [Patel, McNamara, Loper, Regier & Tewari, arXiv:2305.14275; abstract](https://arxiv.org/abs/2305.14275)
- **CP4SBI.** It is model-agnostic conformal calibration with "finite-sample local coverage guarantees for any scoring function" (HPD, symmetric, quantile). It has two variants (regression-tree localisation; CDF-based) and was tested with flows and score-diffusion NPEs. — [Cabezas, Santos, Ramos, Rodrigues et al., arXiv:2508.17077; abstract](https://arxiv.org/abs/2508.17077)
- **Deep ensembles in BayesFlow.** The tutorial covers how to "Train different networks at the same time and combine their inferences". — [BayesFlow README; repo/docs](https://github.com/bayesflow-org/bayesflow)
- **Balancing in `sbi`.** `sbi` lists BNRE (arXiv:2208.13624) but not balanced NPE or an ensemble class in the README. — [sbi README; repo/docs](https://github.com/sbi-dev/sbi)
- **Prior work cited in pass 1.** Ensembles raise expected coverage, and balanced NPE "tend[s] to produce conservative posterior approximations" (Hermans 2022, arXiv:2110.06581; Delaunoy 2023, arXiv:2304.10978).

### Inferences (candidate write-up)

**Candidate I. Conservativeness-informativeness frontier: 2×2×2 factorial {ensemble ×5, balanced loss, calibration term} plus post-hoc {none, marginal SBC recalibration, CP4SBI-local}**
1. *What.* Retrain the 2b (later 2c) MDN under each training variant and apply each post-hoc recalibration. For every combination, report one-sided expected coverage (HPD) at 50/80/90/95%, mean contraction, and C2ST against PSIS-exact posteriors at real series. Choose by a preregistered lexicographic rule.
2. *Builds on.* Audit item 18 (ensemble, balanced, recalibration), the 2b/2c banks, and Candidate H's references.
3. *Question answered.* The *price* of conservativeness for this model: how much posterior information (on fclim0 especially) has to be given up for never-overconfident intervals. It also tests whether local conformal calibration fixes T02-type edge cases that global recalibration cannot.
4. *Novelty.* Each component is published. A joint factorial of training-time and post-hoc conservativeness methods scored against exact references was not found in search 3. CP4SBI compares against some baselines, but no ODE application was found.
5. *Feasibility.*
   - *Training:* 8 variants, with the ensemble ×5 inside some of them; up to 5 × 4 + 4 ≈ 24 MDN trainings. Each 2b training is assumed at minutes to tens of minutes on CPU (not verified here), so a few CPU-hours run sequentially. RAM per training < 1 GB with the bank memory-mapped.
   - *Code:* the balancing and calibration terms are small PyTorch losses (port from the authors' code); CP4SBI needs a calibration split of held-out simulations.
   - *Hardest step:* keeping the comparison fair, with the same bank, epochs and seeds.
6. *Preregistrable criteria.* **Selection rule:** among combinations whose *minimum* (coverage − nominal) over the four levels is ≥ −0.01 (binomial SE ≈ 0.5–0.7 points at 1–2k test cases), pick the one with the highest mean contraction. **Success:** the selected variant keeps ≥ 80% of the base MDN's contraction. **Kill:** no variant meets the coverage rule, or all lose > 25% contraction. **Hardest baseline:** the base MDN with simple post-hoc credible-level recalibration (Hermans' research direction 3), which is the cheapest.
7. *Risks.*
   - Conformal guarantees hold under the *simulator* distribution only; they say nothing under misspecification, so they combine with Candidate A, not replace it.
   - Multiple-comparison inflation from many variants: name one primary comparison (selected variant vs base), with the rest secondary.
   - CP4SBI is preprint-level (v3 June 2026 per search), so code maturity is unverified.

### Gaps
- `sbi`'s `EnsemblePosterior` exists in my background knowledge but was not confirmed on a page opened here, so treat ensemble support in `sbi` as unverified. BayesFlow's is documented.
- CP4SBI's and Falkiewicz's code frameworks (PyTorch versus JAX) were not checked.

---

## 6. Combinations clearly not yet done for ODE kinetic models in biology or agriculture, and the overall ranking

### Takeaway
Agricultural SBI remains unpopulated. Search 5 found a 2026 probabilistic *emulator* of the APSIM maize model, but no NPE, robust-SBI or amortised-hierarchical application to crop, fruit or postharvest models. Several method combinations were also not found for kinetic ODEs in any field:
- spike-and-slab denoising (RNPE) on a design-conditioned, masked NPE;
- NPE trained over an explicit GP discrepancy;
- a design-amortised NPE used post hoc as an EIG oracle for choosing *published* datasets;
- a factorial conservativeness frontier scored against PSIS-exact posteriors.

The cheapest high-value combinations reuse existing networks: H (escalation ladder), E (NPE-as-likelihood population posterior), A (detect-then-denoise) and G (EIG oracle).

### Cited Findings
- **Agricultural SBI.** The nearest agricultural item found is a probabilistic emulator of APSIM trained on two million simulations with "calibrated confidence". It is emulation, not SBI. — [Saadati, Panelo, Visentini, Sarkar et al., arXiv:2605.22848 (v3 Nov 2026); abstract](https://arxiv.org/abs/2605.22848)
- **Fields SBI has been applied to.** The SBI practical guide names particle physics, astrophysics and neuroscience as its discovery fields. — [Deistler et al., arXiv:2508.12939; pass 1, full text partly read](https://arxiv.org/abs/2508.12939)
- **Prior ODE uses of each method.** ODE or ODE-like biology demonstrations exist for amortised NLME (Arruda 2024, abstract plus search-level ODE detail), ACE GBI on Hodgkin-Huxley (abstract), and DAD on bioreactor and PK ODEs (Strouwen 2026, abstract). Citations are in sections 1–3 above.

### Inferences

**Searches behind each "not found":** searches 1–5 listed in the scope note, plus pass 1's agricultural searches. All absence claims are limited to these and should be re-run in Scopus or Google Scholar before any publication claim.

**Ruled out or deprioritised, with reasons:**
- Compositional time-series SBI: it needs an observed Markov state (section 2).
- Adaptive DAD or JADAI: there are no experiments to adapt.
- RoPE: it needs ground-truth θ (pass 1).
- FMCPE: unclear calibration-set needs; with only 10 real curves it is a stretch goal.
- NPE-PFN: RAM is unverified (pass 1).

**Top 10 by value per unit of effort.** "Parallel with 2c?" means it can run while the 2c simulation bank or training is using RAM. That requires < 0.5 GB and no dependence on the 2c network.

| Rank | Candidate | Main value | Effort | Needs 2c network? | Parallel with 2c? |
|---|---|---|---|---|---|
| 1 | **H** escalation ladder (PSIS k̂ → TSNPE → MCMC) on 2b barrels now, on Eaks after 2c | Per-observation correctness; fixes the unconverged-reference problem | Hours | 2b part: no; Eaks part: yes | **Yes** (2b part; ~24 s/series, < 0.5 GB) |
| 2 | **E** NPE-as-likelihood population posterior (Arruda-style) from the 2b MDN | Converged τ posterior plus fast LOBO; cross-checks 3b | 1–2 days | No | **Yes** (< 0.3 GB) |
| 3 | **A** detect-then-denoise (`sbi` log-prob test + RNPE spike-and-slab on summaries) | First per-feature misspecification evidence | 2–4 days | No (summary NPE on the 2b bank) | **Yes** (small flows, < 0.5 GB) |
| 4 | **G** 2c NPE as EIG oracle for datasets to digitise and a future design | Prioritises the data search; tomato Ea gap | 1–2 days, plus ~8 CPU-h nested MC | Yes | After 2c (the nested MC can run overnight) |
| 5 | **I** conservativeness frontier (ensemble × balanced × calibration term × conformal) | Never-overconfident intervals at a known information cost | 3–5 days, several CPU-h | 2b version: no | Partly (sequential trainings ≈ 1 GB each; schedule after the 2c bank finishes) |
| 6 | **B** discrepancy-augmented design-conditioned NPE | Quantifies systematic model error against identifiability | ~1 week (new bank + training) | No (new bank) | No (competes for CPU/RAM) |
| 7 | **F** full amortised multilevel NPE (BayesFlow 2, PyTorch backend) for barrels, then tomato labs | Amortised hierarchical SBC and LOLO | 1–2 weeks, CPU-hours of training | No | No (~0.6–1 GB est.) |
| 8 | **C** fold-honest robust-statistics regulariser, tested on Eaks | Robustness to cross-lab assay differences | ~1 week | Uses the 2c bank | No |
| 9 | **D** ACE generalised-Bayes comparator | Tempered posterior under misspecification | ~1 week | No | Partly |
| 10 | **G-robust** Gibbs-EIG variant of G (Barlas et al.) | Design robust to noise misspecification | +2 days on G | Yes | After 2c |

**Shared rigor notes for all candidates:**
- Every synthetic injection, EIG calculation or recovery run is a labelled method-evaluation experiment on simulations. None is ever refit as if it were measurements, and every final claim is anchored to real Hass barrels, Eaks or tomato data (AGENTS.md rules).
- Each candidate needs its own hashed protocol before scoring, with one primary comparison.
- Use "not evaluable" whenever the reference fails (audit verdict scheme).

### Gaps
- No runtime was benchmarked on this laptop. All times are estimates from the ~6 ms ODE cost and the published GPU timings.
- BayesFlow 2 on the PyTorch backend under Windows/CPU, and Pyro NUTS performance, were not tested.
- The novelty statements rest on five web searches in this pass plus pass 1's. Scopus, Web of Science and postharvest journal tables of contents were not searched.
