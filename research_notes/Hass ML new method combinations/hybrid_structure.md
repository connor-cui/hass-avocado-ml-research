# Hybrid mechanistic + ML combinations for correcting or discovering model structure in the Gwanpua Hass ripening ODE (pass 2, sub-question 2)

Researcher notes, 6 Dec 2026. Read-only inputs: `docs/hass_method_search_brief.md` (sub-question 2), `reports/Hass ML methods audit.md` (pass 1), `research_notes/Hass ML methods audit/ude_symbolic.md` and `emulators_hierarchy_transfer.md`, and `model/hass_direct_ml/README.md` (Study 1 lines 21-30, 160-164). Pass 1 already covered and proposed these, so I do not re-propose them: Giampiccolo Hessian check, Philipps weight-decay and multi-start protocol, E-SINDy, stability selection, SINDy-PI, profile-then-regress (Riezzo), a GP latent-force comparator, monotone-in-ethylene network, closed-box ethylene input (audit items 7, 16, 17). This note builds combinations on top of them.

**Verification levels.** These follow pass 1:
- **full text**: I read the paper body or a substantial extracted part.
- **abstract**: I read the arXiv abstract page, publisher record or documentation page.
- **search-level**: I saw only search snippets or listings. Re-check before quoting.

**The Study 1 failure in one line, used throughout.** Study 1's rate network took 5 inputs (softening enzyme, internal ethylene, climacteric fraction, thermal time, chamber ethylene). Chamber ethylene was 0 in both non-ethylene treatments. So when the ethylene treatment was held out, the network had to extrapolate along an axis it had never seen vary: LOTO 226.7 Hz against the GP's 81.2 ([project README](../../model/hass_direct_ml/README.md), lines 21-30, 160-164).

**What the literature implies about that failure.** No data-driven term can learn a response along an input axis with zero variance in its training data. Only three things can supply it:
- (a) **Structure**: the input enters through a mechanistic pathway whose form is known.
- (b) **A prior**: a sign or shape constraint, or a prior that falls back to the mechanism where there are no data.
- (c) **New data** in which the input varies.

So the test of any hybrid on Study 1's ethylene LOTO should be:
- did its credible band widen and cover the held-out ethylene data, and did its point prediction fall back to a sensible default (the mechanism)?
- not "did the point error beat the GP" alone.

This framing is my synthesis. Its cited basis is Gallo et al. 2026 (Q3), Kuppa et al. 2026 (Q1) and Kristiadi et al. 2020 (Q2).

---

## Q1. Model discrepancy on top of the ODE (Kennedy-O'Hagan GP, orthogonal or projected discrepancy, embedded error, neural residuals): which keep the mechanistic parameters identifiable?

### Takeaway
Plain Kennedy-O'Hagan (KOH) discrepancy leaves θ poorly defined; pass 1 already cited Brynjarsdóttir & O'Hagan on the resulting confounding. There are now four documented ways to restore identifiability:
- **Orthogonal discrepancy priors** (Plumlee 2017; extended to discrepancy embedded inside nonlinear models by Kuppa et al. 2026);
- **L2 or projected calibration** (Tuo & Wu 2015; Xie & Xu);
- **Scaled-GP constraints** (S-GaSP);
- **Embedded parameter-level error** (Sargsyan et al. 2019).

The most useful property for Study 1 is reported by Kuppa et al.: beyond the training data, the correction "reverts to the prior predictive distribution". A zero-mean discrepancy on the rate term therefore falls back to the mechanism, with widening uncertainty, exactly where Study 1's network extrapolated arbitrarily. Neural "minimum-norm residual" schemes (APHYNITY) claim a unique decomposition, but pass 1's Giampiccolo source shows the minimise-the-NN regulariser can bias θ.

### Cited Findings
- **Plumlee, "Bayesian Calibration of Inexact Computer Models", JASA 112(519):1274-1285, 2017, doi:10.1080/01621459.2016.1211016 [abstract and keywords read from the extracted PDF].**
  - On KOH: "The parameter in the predominant methodology is left undefined. This results in an issue, where the posterior of the parameter is suboptimally broad."
  - Proposal: Bayesian calibration "where the prior distribution on the bias is orthogonal to the gradient of the computer model". Problems "are shown to be mitigated through analytic results in addition to examples."
  - Keywords include "Identifiability" and "Model inadequacy".
  - [OSU journal-club PDF](https://www.asc.ohio-state.edu/statistics/comp_exp/jour.club/Bayesian_calibration_of_inexact_computer_models_Plumlee_2017.pdf); [RePEc record](https://econpapers.repec.org/RePEc:taf:jnlasa:v:112:y:2017:i:519:p:1274-1285)
- **Tuo & Wu, "Efficient calibration for imperfect computer models", Ann. Statist. 43(6):2331-2352, 2015, doi:10.1214/15-AOS1314, arXiv:1507.07280 [search-level].**
  - Proposes "L2 calibration" and shows its semiparametric efficiency. Ordinary least squares is consistent but not efficient.
  - Earlier work by the same authors showed KOH "may lead to unreasonable estimates for imperfect computer models".
  - [arXiv](https://arxiv.org/pdf/1507.07280); [OSTI](https://www.osti.gov/pages/biblio/1405172-efficient-calibration-imperfect-computer-models)
- **Xie & Xu, "Bayesian Projected Calibration of Computer Models", arXiv:1803.01231 (JASA) [search-level; title and listing only].** A projected-calibration alternative that the search listing says compares against Plumlee's orthogonal GP. — [arXiv](https://arxiv.org/pdf/1803.01231)
- **Kuppa, Sargsyan, Panesi & Najm, "Model Error Embedding with Orthogonal Gaussian Processes", arXiv:2602.17923 (v1 Feb 2026, v2 Jul 2026; preprint) [abstract].**
  - Model error is a GP in a "weight-space representation", so it can be embedded inside nonlinear models.
  - Orthogonality constraints separate model parameters from model-error parameters, extending "an existing orthogonal GP method".
  - A likelihood-informed subspace reduces the dimension.
  - Reported results: the correction matches data trends; "beyond the training data, the correction reverts to the prior predictive distribution"; the constraints give "nearly uncorrelated posteriors between the model and model-error parameters".
  - [arXiv](https://arxiv.org/abs/2602.17923)
- **Sargsyan, Huan & Najm, "Embedded Model Error Representation for Bayesian Model Calibration", Int. J. Uncertainty Quantification 9:365-394, 2019, doi:10.1615/Int.J.UncertaintyQuantification.2019027384, arXiv:1801.06768 [abstract].**
  - Structural error is represented inside the model by a polynomial-chaos term that "additively modifies existing model parameters".
  - It is estimated jointly with the parameters, non-intrusively.
  - It separates model-error from data-error contributions to predictive uncertainty.
  - Shown on synthetic examples and a chemical ignition problem.
  - [arXiv](https://arxiv.org/abs/1801.06768)
- **Yuchi, Grosskopf, Sharma, Schunck, O'Neal, Menickelly & Wild, arXiv:2606.12857 (Jun 2026; preprint) [abstract].**
  - Fitting emulator and discrepancy separately "poses identifiability issues".
  - The discrepancy is constrained by a discretised scaled Gaussian stochastic process (S-GaSP) at space-filling constraint points, using intermediate variables.
  - Nuclear-physics demonstration.
  - [arXiv](https://arxiv.org/abs/2606.12857)
- **Ebers, Steele & Kutz, "Discrepancy Modeling Framework", arXiv:2203.05164 (v2 Nov 2023; preprint) [abstract].**
  - Two routes: model the evolution of the state-space residual, or discover the deterministic dynamical error.
  - Guidance: if the true dynamics are unknown, learn the discrepancy in dynamical space; if they are known but mismatch remains, learn it in state space.
  - [arXiv](https://arxiv.org/abs/2203.05164)
- **Yin et al., APHYNITY, ICLR 2021 (oral), arXiv:2010.04456, J. Stat. Mech. (2021) 124012 [abstract].**
  - Splits the dynamics into a physical part and a data-driven part, so that the physics explains as much as possible ("no more, no less").
  - Claims existence and uniqueness of the decomposition, and correct identification of physical parameters on reaction-diffusion, wave and damped-pendulum examples.
  - [arXiv](https://arxiv.org/abs/2010.04456)
  - Counter-evidence: profiling the Yin et al. "minimise NN contribution" regulariser over a parameter showed its minimum was not at the true value, so it gives "a biased estimation" ([Giampiccolo et al. 2024, doi:10.1038/s41540-024-00460-3; full text, via pass 1](https://doi.org/10.1038/s41540-024-00460-3)).
- **Grey-box hybrids in bioprocess engineering [search-level].**
  - GP-predicted kinetic parameters with uncertainty for yeast growth ([Espinel-Ríos, Montaño López & Avalos, arXiv:2410.18864; search-level](https://arxiv.org/abs/2410.18864v2)).
  - Kinetic parameters modelled as GPs to absorb batch-to-batch variability (Vega-Ramon et al. 2021, Biotechnol. Bioeng.; search snippet only, no DOI verified).

### Inferences
- **Where to put the discrepancy.** By Ebers et al.'s rule, the unknown part of Gwanpua-Hass is the softening rate law (dynamics unknown), so the discrepancy belongs in rate space: r = r_mech(x; θ)·exp(δ(x)) or r_mech + δ, inside the ODE. Output-space discrepancy on firmness would not transfer to a new storage history.
- **Why a zero-mean rate discrepancy fixes the Study 1 failure in kind.** On the ethylene LOTO fold, the training data contain chamber ethylene = 0 only. A GP δ over an input that includes chamber ethylene has no data at non-zero values. So its posterior there reverts to the prior: mean 0 (the mechanism) and full prior variance (wide bands). That is the Kuppa-reported behaviour.
  - A neural rate term has no such default. That is why it produced 226.7 Hz.
  - This only helps if the mechanistic r_mech already carries a sensible ethylene effect. Whether Gwanpua's softening module includes exogenous ethylene must be checked against the paper's Eqs. 8-11 before preregistration (see Gaps).
- **Keeping θ identifiable.**
  - Implement Plumlee's condition: make δ orthogonal to ∂r_mech/∂θ at the training inputs. With 4 inferred θ this is a 4-column projection, computed by autograd or finite differences.
  - Alternatively, use Sargsyan-style embedded error: make one kinetic parameter (for example the softening rate constant) fruit- or treatment-varying. This keeps the ODE's structure and needs no projection.
  - Compare the θ posterior with and without discrepancy. A large shift is the Brynjarsdóttir-O'Hagan warning sign.
- **Tomato application.** A lab-level rate discrepancy with an orthogonality constraint is the principled form of pass 1's "lab-level discrepancy with informative prior" (audit item 21). It is weaker than a hierarchical lab effect, because few labs give little information about lab-to-lab variation.

### Gaps
- I could not open the Plumlee methods section as text, only the abstract, so the exact covariance projection formula is not quoted here. The original PDF is saved in the session's tool-results folder.
- Kuppa et al. is an abstract-only preprint. Its examples and code language are unknown.
- The Xie & Xu projected-calibration method is unverified beyond its title and listing.
- I did not verify whether the Gwanpua (2018) softening equations include an exogenous-ethylene term. The project's local `papers/` copy should be checked (AGENTS.md source 1, Eqs. 8-11).
- I found no fruit or postharvest paper with a GP or orthogonal discrepancy (see Q6 searches).

---

## Q2. Identifiability-constrained UDE combined with Bayesian uncertainty or SBI: can the learned term carry credible bands that widen off the training input range?

### Takeaway
Full Bayesian UDEs are possible but expensive and fragile. A 2025 benchmark found:
- ensembles and MCMC beat variational inference;
- MCMC took 5-7 days on 20 CPU cores and still mixed poorly;
- some ensemble members "quickly deviate from the reference dynamics outside the data domain".

For a laptop, the feasible Bayesian layers are:
- a deep ensemble (20-50 members) of the constrained Study 1b network;
- a last-layer Laplace approximation (the `laplace` PyTorch library). Kristiadi et al. prove that "being a bit Bayesian" removes the arbitrary overconfidence of ReLU networks far from the data.

On the SBI side, simulation-based model inference (SBMI) learns joint posteriors over discrete model components and their parameters, and flags non-identifiable components. Applied to a finite family of candidate softening laws, it is the cleanest "amortised inference over hybrid structure" option that fits the project's existing `sbi` tooling.

### Cited Findings
- **Schmid, Fernandes del Pozo, Waegeman & Hasenauer, "Assessment of uncertainty quantification in universal differential equations", Phil. Trans. R. Soc. A 383(2293):20240444, 2025, doi:10.1098/rsta.2024.0444, arXiv:2406.08853 [full text via PMC].**
  - **Methods compared:** multistart ensembles (members chosen by a likelihood-ratio test), MCMC (NUTS and parallel tempering) and mean-field variational inference (VI). Profile likelihood and FIM methods were excluded "because of scalability and identifiability concerns".
  - **Findings:** "ensemble- and MCMC-based methods perform better than Variational Inference". VI was biased and underestimated uncertainty for unobserved states.
  - **Cost:** 10,000 ensemble candidates took 4-12 h on 20 cores; about 10,000 MCMC samples took 5-7 days on 20 cores, and chains did not mix well.
  - **Outside the data:** "the predictions of some ensemble members quickly deviate from the reference dynamics outside the data domain", because the network can replace the mechanistic dynamics.
  - [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC12005350/)
- **Dandekar, Chung, Dixit, Tarek, Garcia-Valadez, Vemula & Rackauckas, "Bayesian Neural Ordinary Differential Equations", arXiv:2012.07244 (v4 Feb 2022) [abstract].**
  - Samplers: NUTS, SGHMC, SGLD and normalising-flow VI.
  - Applied to universal ODEs on predator-prey and epidemiological systems, to "probabilistically identify the model specification".
  - The abstract does not name the software. It is from the Julia SciML group, which is my inference, so treat it as Julia-based.
  - [arXiv](https://arxiv.org/abs/2012.07244)
- **Kristiadi, Hein & Hennig, "Being Bayesian, Even Just a Bit, Fixes Overconfidence in ReLU Networks", ICML 2020, arXiv:2002.10118 [abstract].**
  - Point-estimate ReLU networks can give arbitrarily high confidence far from the training data.
  - Approximate Gaussian weight distributions fix this, and a Bayesian last layer suffices.
  - [arXiv](https://arxiv.org/abs/2002.10118)
- **Daxberger et al., "Laplace Redux - Effortless Bayesian Deep Learning", NeurIPS 2021, arXiv:2106.14806 [abstract].**
  - Introduces the `laplace` PyTorch library covering the major Laplace variants.
  - Claims competitive performance while "excelling in terms of computational cost".
  - [arXiv](https://arxiv.org/abs/2106.14806)
- **Schröder & Macke, "Simultaneous identification of models and parameters of scientific simulators" (SBMI), arXiv:2305.15174 (v3 May 2024) [abstract].**
  - Priors over candidate model components; networks trained on simulations infer joint distributions over components and parameters, with a conditional mixture of multivariate binary distributions.
  - Likelihood-free. It "reveals non-identifiable components and parameters".
  - Shown on a toy time-series model and two neuroscience models. The code base is not stated on the page.
  - [arXiv](https://arxiv.org/abs/2305.15174)
- **Strouwen, "Bayesian Symbolic Regression for Missing Physics", arXiv:2603.14918 (v2 May 2026; IFAC World Congress 2026 camera-ready) [abstract].**
  - Reversible-jump MCMC over expression trees for the missing term of a UDE, giving uncertainty over model structure.
  - Lotka-Volterra and fed-batch bioreactor examples. A well-designed experiment reduced structural uncertainty.
  - [arXiv](https://arxiv.org/abs/2603.14918)
- **Gallo, Anselmi & Lazzari, "The Dynamics of Discoverability: How Trajectories and Priors Shape Equation Recovery", arXiv:2607.18490 (v2 Oct 2026) [abstract].**
  - Recovery depends on whether sampled states can distinguish combinations of candidate functions.
  - The diagnostic is the moment matrix of the candidate functions over the visited states: small eigenvalues mean weakly distinguishable combinations; a zero eigenvalue makes distinct equations indistinguishable.
  - "A more precise prior therefore needs less informative data". Tested with SINDy and PySR on forced Lorenz-84.
  - [arXiv](https://arxiv.org/abs/2607.18490)

### Inferences
- **A laptop-feasible "Bayesian UDE" for Study 1b.** Do not use full NUTS over all weights: Schmid et al. needed days on 20 cores. Use a two-tier approach:
  - **(i) Deep ensemble.** 20-50 multistart members of the constrained network, which pass 1 already planned. Report member spread on the held-out treatment.
  - **(ii) Last-layer Laplace.** Use `laplace` with a GGN or Kronecker Hessian on each member: a mixture of Laplace posteriors.
  - For a 5-input MLP with a few hundred weights this is seconds per member and well under 100 MB. That is my estimate, not a benchmark.
  - The scientific test: does the predictive band on ethylene LOTO widen relative to in-distribution folds, and cover the held-out data? This is a calibrated-uncertainty claim, scored by CRPS and coverage. It is not a point claim.
- **Caveat from Schmid et al.** Ensemble spread off-domain partly reflects networks replacing mechanism. Combine the ensemble with the Q1 orthogonality constraint, or with the pass 1 Hessian check, so the band is not wide for the wrong reason.
- **Discoverability gate before any distillation.** Gallo's moment-matrix eigenvalues, computed over the states Study 1 actually visited, extend pass 1's condition-number-68 observation. Preregister them as a go/no-go gate:
  - no symbolic law is claimed unless the smallest eigenvalue of the candidate-library moment matrix, restricted to the selected terms, is above a preset floor;
  - the chamber-ethylene direction is checked separately.
  - In the LOTO-ethylene fold that direction has an exactly zero eigenvalue, so the gate would have blocked the withdrawn law in advance.
- **SBMI over rate laws.** Define components such as these:
  - **A.** First-order softening driven by the enzyme (published).
  - **B.** Multiplier with saturating (Michaelis-Menten-type) internal ethylene. Keep its Km as a hyperparameter with a broad prior; do not invent fruit-level Km values (brief rule).
  - **C.** Multiplier for exogenous ethylene.
  - **D.** Thermal-time Arrhenius modifier.
  - **E.** Firmness-dependent saturation.

  Train one network on simulations of the firmness model under Study 1's three treatments plus Eaks-like designs. The posterior over the component-inclusion vector then answers "which mechanisms do these data support, and which are non-identifiable?" in amortised form, with built-in uncertainty. This is model inference over structure; it does not refit simulated trajectories as data.

### Gaps
- Kristiadi's theorem is for classification confidence. I did not verify a regression-specific result that last-layer Laplace variance grows with distance from the data for a softplus-output rate network. Treat it as a hypothesis to test in-protocol.
- SBMI's code and whether it uses the `sbi` package are not stated on the abstract page.
- The Dandekar et al. software (likely Julia) is unverified. Its methods are reproducible in PyTorch with Pyro or hand-written SGLD, but I found no maintained PyTorch Bayesian-UDE package.
- I found no published SBMI or Bayesian-UDE application to plant or fruit systems.

---

## Q3. Symbolic regression plus Bayesian model selection or averaging over candidate rate laws: which run in Python without Julia?

### Takeaway
There are three Bayesian routes that avoid PySR's Julia back-end:
- **The Bayesian Machine Scientist (BMS).** MCMC over expressions with a prior learned from a corpus of equations. There is a Python implementation (search-level), and a 2025 "integral" variant scores candidate ODEs by numerical integration, with no derivative estimates, from scarce noisy data.
- **PySINDy's `EvidenceGreedy` optimizer.** Backward elimination by Bayesian log evidence; pure NumPy and scikit-learn.
- **PySINDy's `SBR`.** Horseshoe-prior sparse Bayesian regression via NumPyro NUTS, so it needs JAX.

For a small finite family of mechanistic rate laws, Bayesian multimodel inference is established in systems biology (BMA, pseudo-BMA, stacking; Linden-Santangeli et al. 2025, Nat Commun). It is the most defensible small-data alternative to free-form discovery.

### Cited Findings
- **Guimerà, Reichardt, Aguilar-Mogas, Massucci, Miranda, Pallarès & Sales-Pardo, "A Bayesian machine scientist to aid in the solution of challenging scientific problems", Sci. Adv. 6:eaav6971, 2020, doi:10.1126/sciadv.aav6971, arXiv:2004.12157 [abstract].**
  - Uses "explicit approximations to the exact marginal posterior over models", with priors learned "from a large empirical corpus of mathematical expressions", explored by MCMC.
  - Claims better out-of-sample prediction than other methods.
  - [arXiv](https://arxiv.org/abs/2004.12157). The publisher page returned 403. A Python implementation is described on the SEES lab download page (Bitbucket) [search-level] — [seeslab.info](https://seeslab.info/downloads/bayesian-machine-scientist/)
- **Cabanas-Tirapu, Cobo-Lopez, Sanchez, Rohwer, Sales-Pardo & Guimerà, "Integral Bayesian symbolic regression for optimal discovery of governing equations from scarce and noisy data", arXiv:2511.14388 (Nov 2025; preprint) [abstract].**
  - Learns differential equations directly from raw time series, avoiding "error-prone" derivative estimation.
  - Candidate ODEs are scored by numerical integration.
  - Recovers ground truth in synthetic benchmarks with "near-optimal predictions across noise regimes".
  - On bacterial growth curves across species and substrates, it found equations that beat classical growth models across lag, exponential and saturation phases.
  - [arXiv](https://arxiv.org/abs/2511.14388)
- **Linden-Santangeli, Zhang, Kramer & Rangamani, "Increasing certainty in systems biology models using Bayesian multimodel inference", Nat. Commun. 16, 2025, doi:10.1038/s41467-025-62415-4, arXiv:2406.11178 [search-level and abstract listing].**
  - Ten ERK-signalling ODE models calibrated to the same data, with weights by BMA, pseudo-BMA and stacking of predictive densities.
  - Multimodel inference raised prediction certainty, stayed robust when the model set changed, and held up with shorter measurement duration and smaller samples.
  - [arXiv](https://arxiv.org/abs/2406.11178v1); [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12339951/)
- **PySINDy `EvidenceGreedy` [documentation, abstract-level].**
  - Starts with all library terms and removes the term whose removal most increases Bayesian log evidence, under a zero-mean isotropic Gaussian prior (precision α) and Gaussian noise. It stops when no removal helps.
  - Exposes `evidence_history_`. Depends on NumPy, scikit-learn and SciPy. No reference is cited on the page.
  - [PySINDy docs](https://pysindy.readthedocs.io/en/latest/generated/pysindy.optimizers.EvidenceGreedy.html)
- **PySINDy `SBR` (sparse Bayesian regression) [search-level].**
  - Regularised horseshoe prior over SINDy coefficients, sampled by NumPyro NUTS. `coef_` is the posterior mean. Based on Hirsh, Barajas-Solano & Kutz (2021).
  - Whether it is compatible with `EnsembleOptimizer` was an open question in the pull request.
  - [GitHub sbr.py](https://www.github.com/dynamicslab/pysindy/blob/3413dc99c0aae87cff66039bb8c48a4278b884f1/pysindy/optimizers/sbr.py); [PR #440](https://www.github.com/dynamicslab/pysindy/pull/440)
- **PySINDy `EnsembleOptimizer`** wraps any optimizer and bags or brags over data and library subsamples [search-level] — [docs](https://pysindy.readthedocs.io/en/latest/generated/pysindy.optimizers.EnsembleOptimizer.html)
- **Strouwen 2026** (RJMCMC Bayesian SR for the missing term of a UDE) — see Q2. [abstract] — [arXiv:2603.14918](https://arxiv.org/abs/2603.14918)
- **Gallo et al. 2026:** a more precise prior needs less informative data. This motivates priors over a small mechanistic family when trajectories are few. [abstract] — [arXiv:2607.18490](https://arxiv.org/abs/2607.18490)
- **Mangan et al. 2017**, "Model selection for dynamical systems via sparse regression and information criteria", Proc. R. Soc. A, doi:10.1098/rspa.2017.0009. The publisher returned 403; I did not open it. [metadata only]

### Inferences
- **Recommended order for Study 1b's distillation step.** All of these are pure Python except SBR.
  1. **Finite-family BMA or stacking** over 4-6 named softening laws (Q2 list A-E) fitted by the existing integrator, with fold-honest stacking weights computed only on training folds. This is established practice and the most defensible.
  2. **Integral BMS** on log-firmness curves directly, no network. It suits the data shape best: few trajectories, no derivatives, integration-based scoring as in Cabanas-Tirapu's growth-curve example.
  3. **`EvidenceGreedy` and E-SINDy** on network-sampled rates, as a cross-check.

  SBR only if JAX installs. BMS needs its Bitbucket code checked for Python 3.12 compatibility.
- **What BMA buys over STLSQ.** It returns posterior model probabilities and model-averaged predictions with bands. On the ethylene LOTO, models that disagree about the ethylene effect produce a wide averaged band. That is the honest output, not a false law.
- **Limit of the approach.** No selection method can choose between laws that agree on all visited states (Gallo's zero eigenvalue). Pair BMA with the discoverability gate (Q2) and report "data cannot discriminate" as a valid outcome.

### Gaps
- I did not open the BMS Python repository, so its maintenance status and Python 3.12 compatibility are unverified.
- The integral-BMS code language is not stated on the abstract page.
- I did not open Mangan et al. 2017. The AIC/BIC-SINDy specifics are uncited here.
- I found no BMA-over-rate-laws application in postharvest or fruit kinetics.

---

## Q4. Neural controlled differential equations, event-based or switched ODEs, and hybrid automata for discontinuous storage histories (temperature transfers, ethylene exposures)

### Takeaway
The tools exist:
- **Neural CDEs** take observations or controls as a driving path (Kidger et al. 2020).
- **Neural event functions** model discrete switches whose timing is unknown (Chen, Amos & Nickel 2021).
- A 2026 Advanced Science paper trains neural ODEs on enzyme kinetics under dynamic thermal gradients.

But the Gwanpua ODE already takes temperature and chamber ethylene as known exogenous controls, and the transfer times in published storage designs are known. A UDE with u(t) inputs, integrated piecewise with solver restarts at the known transfer times, is already a controlled hybrid system. Neural CDEs or learned events would throw away mechanistic structure for no benefit. I found no neural-CDE application to plant, crop or food kinetics.

### Cited Findings
- **Kidger, Morrill, Foster & Lyons, "Neural Controlled Differential Equations for Irregular Time Series", NeurIPS 2020 (spotlight), arXiv:2005.08926 [abstract].**
  - A neural ODE's trajectory is fixed by its initial condition. A CDE takes incoming observations as a driving signal.
  - Handles partially observed, irregularly sampled multivariate series, with memory-efficient adjoints.
  - The `torchcde` library is by the same author; the abstract page names no library.
  - [arXiv](https://arxiv.org/abs/2005.08926)
- **Chen, Amos & Nickel, "Learning Neural Event Functions for Ordinary Differential Equations", ICLR 2021, arXiv:2011.03902 [abstract].**
  - End conditions are defined implicitly by neural event functions, which can be differentiated through.
  - Discrete, instantaneous changes are modelled without knowing when or how many.
  - Tested on switching dynamical systems and multi-body collisions.
  - The page does not mention code. The authors' `torchdiffeq` includes an `odeint_event` function, but that is my recollection, not verified this session.
  - [arXiv](https://arxiv.org/abs/2011.03902)
- **Saita & Hori, "Machine Learning of Temperature-dependent Chemical Kinetics Using Parallel Droplet Microreactors", Adv. Sci. e77040, 2026, arXiv:2512.19416 [abstract].**
  - Neural ODEs that "embed neural networks within differential equations to flexibly represent nonlinear temperature dependencies", trained on droplets imaged "under dynamic thermal gradients".
  - The abstract does not say whether Arrhenius structure is enforced or whether extrapolation was tested.
  - [arXiv](https://arxiv.org/abs/2512.19416)
- **Pharmacokinetics as the closest analogue.** In PK, dosing is a known exogenous discontinuous input, like transfers and ethylene exposures.
  - Lu et al. 2021 "Neural-PK/PD" (Nat. Mach. Intell., doi:10.1038/s42256-021-00357-4) reportedly simulates responses to "untested dosing regimens" by building PK/PD concepts into the architecture [search-level; publisher page required login].
  - Maurel et al., arXiv:2602.03215 (v2 Nov 2026), "structured neural ODEs" predict exposure under new doses and schedules. On real tacrolimus data they beat Bayesian estimation at a later visit [abstract].
  - [Maurel et al.](https://arxiv.org/abs/2602.03215); [Neural-PK/PD PDF listing](https://www.nature.com/articles/s42256-021-00357-4.pdf)

### Inferences
- **The PK literature's lesson matches Q1-Q2.** Generalising to an untested regimen came from building the known input pathway into the structure, not from a more flexible black box. For Study 1, the analogue is to route chamber ethylene through the mechanistic ethylene-action term (for example, receptor-level combination with internal ethylene). Do not feed it as a free network input. Whether this works depends on the Gwanpua equations (Q1 Gap).
- **Discontinuous histories in practice.**
  - Study 2c's Eaks designs (pre-storage at 0-12 °C, then transfer) are known piecewise-constant u(t).
  - Integrate segment by segment with state carried across: an exact hybrid automaton with known guards.
  - Learned event functions would only matter for an internally triggered switch, such as climacteric onset modelled as an event rather than the existing continuous climacteric state. That would change the Gwanpua architecture, which AGENTS.md forbids without a demonstrated need.
- **What is worth testing.** Whether a hybrid's learned temperature modifier, constrained monotone and Arrhenius-like, transfers from constant-temperature training to transfer histories. Eaks pre-storage designs would be the out-of-study test. This is an extrapolation-in-history test that no postharvest SciML paper reports (pass 1 novelty table).
- **Verdict.** Neural CDEs and learned events are low priority for this project. They are listed for completeness and are not in the top 10 except as a deprioritised note.

### Gaps
- I did not verify `torchcde` or `torchdiffeq.odeint_event` documentation this session (no fetch).
- The Saita & Hori full text was not read, so whether their network respected Arrhenius structure, and how it extrapolated, is unknown.
- No source found applies event or switched neural ODEs to fruit storage.

---

## Q5. Monotonicity and shape-constrained networks or GPs for rate terms; physics-consistent extrapolation

### Takeaway
Monotone networks with guaranteed constraints and universal approximation of monotone functions are available and need no special library: weight-sign constraints plus paired activations (Runje & Shankaranarayana). Monotone GPs use virtual derivative observations (Riihimäki & Vehtari 2010). Monotonicity fixes the sign of the ethylene response off-support, not its size. So on its own it cannot rescue the ethylene LOTO; it must be paired with a mechanistic default (Q1) or a Bayesian band (Q2).

### Cited Findings
- **Runje & Shankaranarayana, "Constrained Monotonic Neural Networks", arXiv:2205.11775 (v4 May 2023) [abstract].**
  - Classic sign-constrained monotone networks with unsaturated activations "can only approximate convex functions".
  - The fix: two derived activations applied to different neuron subsets, giving universal approximation of continuous monotone functions on compact sets, with no change to training.
  - No venue or code is listed on the abstract page.
  - [arXiv](https://arxiv.org/abs/2205.11775)
- **Riihimäki & Vehtari, "Gaussian processes with monotonicity information", AISTATS 2010, PMLR 9:645-652 [search-level].**
  - Monotonicity is imposed via virtual derivative observations with a probit link, using expectation propagation. Implemented in GPstuff (MATLAB).
  - [PMLR](https://proceedings.mlr.press/v9/riihimaki10a.html)
- **Pass 1, search-level:** Loman & Baker report that monotonicity and bound constraints "can dramatically improve both functional and parametric identifiability" — [arXiv:2510.14140](https://arxiv.org/abs/2510.14140)

### Inferences
- **Shape priors with biological justification.** Softening rate:
  - non-decreasing in internal ethylene and in enzyme;
  - non-decreasing in temperature, Arrhenius-like (log-rate roughly linear in −1/T);
  - non-negative (softplus already does this);
  - saturating in ethylene, bounded above.

  These cost nothing to impose (sign-constrained layers). They should be preregistered as part of Study 1b, which pass 1 already proposed for ethylene only. The new element is combining them with a Laplace or ensemble band and a mechanistic default.
- **A monotone GP in PyTorch.** GPyTorch has no built-in EP monotone GP that I verified. A simple fallback is a log-GP rate with derivative pseudo-observations, or a monotone network plus Laplace.

### Gaps
- I did not verify a maintained Python monotone-GP implementation.
- No source quantifies how much monotonicity reduces extrapolation error along an unseen input axis.

---

## Q6. Which combinations are not yet done in postharvest or fruit kinetics? (absence-of-evidence searches)

### Takeaway
None of the combinations in this note was found applied to fruit ripening or postharvest kinetics. The closest postharvest precedents remain those from pass 1:
- Guo et al. 2026 SciML framework, tomato;
- Xiao & Li 2022, kinetic plus NIR kiwifruit model;
- the avocado PINN.

The bioprocess and pharmacokinetics literature has GP-parameter hybrids and structured neural ODEs.

### Cited Findings
Searches run this session, through the WebSearch tool, Dec 2026:
1. "hybrid neural ODE fruit ripening ethylene temperature dynamic storage machine learning kinetic model 2025 2026". No neural-ODE ethylene-ripening paper. Hits: the WUR SciML framework ([research.wur.nl](https://research.wur.nl/en/publications/a-generic-scientific-machine-learning-framework-for-fruit-and-veg/)); a non-neural mango softening model with an "ethylene factor" (doi:10.3389/fpls.2018.01647, [Frontiers](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2018.01647/full), search-level); a 2026 sweet-cherry shelf-life paper ([WSU PDF](https://wpcdn.web.wsu.edu/wp-labs/uploads/sites/1254/2026/07/2026_Smit_FPSL_Shelf-Life_Cherries.pdf), search-level).
2. ""model discrepancy" OR "Gaussian process" postharvest fruit ripening kinetic model calibration avocado firmness". No GP or KOH discrepancy applied to avocado or fruit kinetics. Hits were general calibration papers and a Chilean Hass batch-firmness model ([pp20-30](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf), search-level).
3. ""symbolic regression" OR "SINDy" fruit ripening postharvest firmness kinetics discovery". No application. Nearest were the kinetic-data-fusion kiwifruit model ([Otago record](https://ourarchive.otago.ac.nz/esploro/outputs/journalArticle/Fusion-of-data-driven-model-and-mechanistic/9926495309301891), search-level) and generic SINDy papers.
4. "neural controlled differential equation crop OR plant OR food OR pharmacokinetics dosing mechanistic hybrid". No neural CDE in crop, plant or food. PK structured neural ODEs only (Q4).
5. "simulation-based inference universal differential equation neural network parameters amortized hybrid model". No SBI over UDEs. Nearest is SBMI (Schröder & Macke) for neuroscience simulators.
6. "hybrid Gaussian process kinetic model bioprocess Computers & Chemical Engineering extrapolation uncertainty". Bioprocess GP-parameter hybrids only (Espinel-Ríos et al.; Vega-Ramon et al.). Nothing in fruit.
7. Pass 1's OpenAlex sweep: 0 of 37 citers of Gwanpua 2018 attach ML to its ethylene module ([pass 1 audit](../../reports/Hass%20ML%20methods%20audit.md)).

### Inferences
On the evidence of these searches, each of the following is "not found" in postharvest or fruit kinetics. The searches were web-search-level only, without Scopus, WoS or CAB Abstracts, so absence is weak evidence:
- an orthogonal or embedded GP rate discrepancy inside a ripening ODE;
- a Bayesian (Laplace or ensemble) UDE with off-support band evaluation on a held-out treatment;
- BMA or stacking over softening or ripening rate laws;
- Bayesian or integral symbolic regression on firmness curves;
- SBMI over ripening-model components;
- a learned temperature modifier tested on transfer histories.

Safe wording: "to our knowledge (web searches listed, Dec 2026)".

### Gaps
- No Scopus, WoS, CAB Abstracts or OpenAlex query was run for these specific combinations this session. A structured OpenAlex query should be run before any novelty claim goes in a manuscript.
- Non-English postharvest literature was not searched.

---

## Q7. Candidate combinations written up with the brief's 7 items, which fix Study 1, and the top-10 ranking

### Takeaway
The combinations that address Study 1's actual failure all give the hybrid a defined default and an honest band along the unseen axis:
- **H1**: orthogonal zero-mean rate discrepancy;
- **H3**: monotone UDE with ensemble plus Laplace bands;
- **H4**: BMA over mechanistic laws.

Point accuracy on the held-out ethylene treatment can only improve if the mechanistic default already carries an ethylene effect. Calibrated coverage can improve regardless.

The best value per effort is H2 (a discoverability gate) plus H1 and H4, all tiny in RAM and runnable alongside Study 2c. SBMI (H7) is the most novel, but it competes for RAM and should follow 2c.

### Cited Findings
Each candidate's citations are given in Q1-Q5 above with verification levels. Project facts come from the [README](../../model/hass_direct_ml/README.md) and the [pass 1 audit](../../reports/Hass%20ML%20methods%20audit.md).

### Inferences

The success and kill numbers below are proposals for a protocol to fix and hash before scoring. They are not literature values. "GP" means Study 1's GP baseline (ethyl LOTO 81.2 Hz; CV 78.8 Hz). "Mechanism" means the published-structure refit. All evaluations are fold-honest LOTO, plus fruit-grouped CV, on the Cranfield LDV data.

**H1. Orthogonal zero-mean GP discrepancy on the softening rate ("reverting hybrid").**
1. **What.** r(x) = r_mech(x; θ)·exp(δ(x)), with δ a zero-mean GP over the five Study 1 inputs, constrained orthogonal to ∂log r_mech/∂θ at training inputs (Plumlee 2017; embedded, as in Kuppa et al. 2026). Off-support, δ reverts to the prior, so predictions fall back to the mechanism with wide bands.
2. **Builds on.** Study 1's integrator and data; pass 1 item 17 (the log-GP latent-force comparator is the unconstrained, non-orthogonal special case).
3. **Question it answers.** Does the mechanism need a correction at all, where, and with how much certainty, without corrupting θ? Does the hybrid's uncertainty honestly flag the ethylene extrapolation?
4. **Novelty.** Not found in postharvest (Q6 searches 2 and 7). The method is from 2017-2026 stats and UQ.
5. **Feasibility.**
   - GPyTorch or a hand-written GP in PyTorch; random-Fourier or weight-space features (the Kuppa form) keep it parametric, so it can sit inside the trapezoid integral.
   - About 200-500 features, 300 fruit and 3 treatments: minutes per fold, under 300 MB (estimate).
   - **Hardest step:** implementing the orthogonality projection in weight space and checking θ-δ posterior correlation.
6. **Criteria.**
   - **Primary:** CRPS on ethyl LOTO no worse than the GP's CRPS. Paired fruit bootstrap; 90% CI upper bound of the difference below 0.
   - **Secondary:** 90% interval coverage on ethyl LOTO within 0.80-0.97; |posterior corr(θ_k, δ weights)| < 0.3.
   - **Kill:** ethyl-LOTO coverage < 0.6, or θ posterior shift > 2 prior SDs relative to the mechanism-only fit.
   - **Hardest baseline:** the GP (CRPS from a GP predictive), then the mechanism.
7. **Risks.**
   - If r_mech has no exogenous-ethylene pathway, the default is "no ethylene effect" and the point error stays high, though honestly banded.
   - The GP lengthscale on chamber ethylene is unidentified in that fold, so fix its prior in the protocol.
   - Orthogonality only holds at training inputs.

**H2. Discoverability gate: moment-matrix eigenvalues plus the Hessian null space, as a preregistered precondition for any learned or symbolic term.**
1. **What.** Before training or distilling, compute the eigen-spectrum of the candidate-library moment matrix over visited states (Gallo et al. 2026), per fold, together with pass 1's Giampiccolo Hessian projection. Declare in advance which directions (for example chamber ethylene, or the thermal-time/fclim pair) are undiscoverable.
2. **Builds on.** Study 1's states, the 8-term library (condition number 68), audit item 7.
3. **Question.** Which rate-law terms can these data distinguish at all, decided before seeing fit quality?
4. **Novelty.** The diagnostic is from a 2026 preprint; not found applied anywhere in biology kinetics (no search hit).
5. **Feasibility.** NumPy only; seconds; negligible RAM. **Hardest step:** choosing the eigenvalue floor (calibrate it on simulated data with a known law, labelled as calibration, not validation).
6. **Criteria.**
   - **Success:** the gate correctly predicts, on simulated data with known laws, which terms E-SINDy or BMA recover (agreement ≥ 80% across 50 simulated designs).
   - **Kill:** agreement < 60%.
   - **Baseline:** the condition-number rule alone.
7. **Risks.** The eigenvalue floor is arbitrary, the same issue Giampiccolo's ε and δ have. The check is local to the visited states.

**H3. Monotone, shape-constrained UDE with ensemble plus last-layer Laplace bands ("Bayesian Study 1b").**
1. **What.** Study 1b's network, with sign-constrained monotone layers (Runje & Shankaranarayana) in ethylene, enzyme and temperature. Trained as a 20-50-member multistart ensemble, each member given a last-layer Laplace posterior (`laplace`; Kristiadi 2020; Daxberger 2021), mixed into one predictive.
2. **Builds on.** Audit item 16 (constrained UDE, weight-decay sweep, multistart).
3. **Question.** Can a neural rate term give calibrated, widening uncertainty off-support, and does monotonicity alone fix the sign error?
4. **Novelty.** Bayesian UDEs exist (Dandekar 2020; Schmid 2025, synthetic only). Not found in fruit or postharvest; no published held-out-treatment band evaluation found.
5. **Feasibility.**
   - PyTorch plus `laplace-torch`. About 30 members × 5 folds × about 3k steps: a few CPU-hours, under 500 MB (estimate).
   - **Hardest step:** making Laplace work through the ODE integral, using a GGN with respect to the last-layer weights of the rate net, with the Jacobian through the trapezoid sum.
6. **Criteria.**
   - **Primary:** ethyl-LOTO CRPS ≤ GP CRPS (paired bootstrap), and coverage 0.80-0.97.
   - **Secondary:** band width on ethyl LOTO ≥ 1.5× in-distribution width, which shows the band really widens off-support.
   - **Kill:** coverage < 0.6, or width ratio < 1.1.
   - **Baselines:** the GP; H1.
7. **Risks.**
   - Ensemble spread can come from networks replacing the mechanism (Schmid 2025), so pair it with H2.
   - The Laplace regression-variance growth is unproven for this architecture (Q2 Gap).

**H4. Bayesian multimodel inference (BMA, pseudo-BMA, stacking) over a finite family of mechanistic softening laws.**
1. **What.** Fit 4-6 named rate-law variants (Q2 list A-E) by MAP or Laplace and weight them by fold-honest stacking of predictive densities (Linden-Santangeli et al. 2025). Optionally add laws proposed by integral BMS (H5) or `EvidenceGreedy`.
2. **Builds on.** The mechanism refit code; the Study 1 data.
3. **Question.** Which ripening mechanisms do the data support, with posterior weights instead of a single chosen law, and how wide is the model-averaged forecast for the unseen ethylene regime?
4. **Novelty.** Established in systems biology; not found in postharvest.
5. **Feasibility.** SciPy or PyTorch; minutes; under 200 MB. **Hardest step:** writing the candidate laws faithfully to the Gwanpua and related literature without inventing Km values; keep Km priors broad and report them.
6. **Criteria.**
   - **Primary:** the stacked forecast beats the single best law on ethyl-LOTO log score (paired bootstrap CI excluding 0).
   - **Kill:** stacking weight concentrates (> 0.9) on a law that the H2 gate says is indistinguishable from another.
   - **Baselines:** the GP; the published law alone.
7. **Risks.** M-open misspecification (no candidate is true); stacking handles this better than BMA, as the source compares both. With only 3 treatments, weights are noisy.

**H5. Integral Bayesian symbolic regression directly on firmness curves (no network).**
1. **What.** The BMS-style posterior over expressions for the softening rate, scored by integrating the candidate ODE against log-firmness data (Cabanas-Tirapu et al. 2025; Guimerà et al. 2020).
2. **Builds on.** Replaces Study 1's NN-then-STLSQ route; complements pass 1's profile-then-regress.
3. **Question.** Does a corpus-informed prior over expressions plus Bayesian evidence recover a stable law where STLSQ did not, and does its posterior spread reflect non-identifiability?
4. **Novelty.** Not found in postharvest; the method is a 2025 preprint.
5. **Feasibility.**
   - Python BMS code (Bitbucket, search-level) needs an ODE-integration likelihood added. That is the hardest step, unless the integral-BMS authors released code.
   - MCMC over expressions with cheap integrals: about hours of CPU time, under 500 MB (estimate).
6. **Criteria.**
   - **Success:** the top expression family is the same in ≥ 4 of 5 outer folds, and its posterior probability is > 0.5.
   - **Kill:** a different top family in ≥ 3 folds.
   - **Baselines:** E-SINDy with SINDy-PI (audit item 16); H4.
7. **Risks.**
   - The prior corpus is physics-heavy, not biology-specific.
   - Code maturity is unknown.
   - Few trajectories mean a weak likelihood (Gallo).

**H6. Embedded parameter-level model error (Sargsyan et al. 2019) as the alternative to additive discrepancy.**
1. **What.** Make one or two kinetic parameters (the softening rate constant, or kclim) stochastic across fruit or treatments via a polynomial-chaos or Gaussian embedding, inferred jointly with θ. The model error then propagates through the ODE structure.
2. **Builds on.** The Study 3 and 3b hierarchy (barrel-level parameters); tomato item 21.
3. **Question.** Is the mismatch better explained as parameter variability (biology) or as missing structure (H1)? Compare H6 against H1 by LOTO log score.
4. **Novelty.** Not found in postharvest. The Hertog/Tijskens "biological age" random variable is a conceptual relative (pass 1).
5. **Feasibility.** PyTorch or NumPyro; minutes to an hour; under 300 MB. **Hardest step:** the approximate likelihood (moment matching) choice.
6. **Criteria.** Primary: H6 versus H1 ethyl-LOTO log-score difference with a paired CI; report which wins. There is no kill; this is a model-comparison study. Baseline: the mechanism.
7. **Risks.** Confounding with observation noise; few treatments.

**H7. SBMI: amortised joint inference over softening-law components and parameters.**
1. **What.** Train an `sbi`-style network on simulations of the firmness model with a binary inclusion vector over components A-E plus continuous parameters (Schröder & Macke). Apply it to each real treatment and to Eaks designs.
2. **Builds on.** Study 2b and 2c infrastructure (MDN or flows, design conditioning, masks).
3. **Question.** Which components are supported, and which are non-identifiable, per dataset, instantly and with calibration testable by SBC?
4. **Novelty.** SBMI is only shown in neuroscience; not found in plant or fruit (Q6 search 5). Combining it with pass 1 item 8 (design coverage) would be new.
5. **Feasibility.**
   - Needs a new simulation bank: 50-100k firmness simulations, cheap (closed-form trapezoid), but writing the bank plus training takes 1-2 GB, so it competes with 2c.
   - A custom binary-mixture head may be needed if SBMI code is not public. That is the hardest step.
6. **Criteria.**
   - **Success:** SBC/TARP pass on held-out simulations; on simulated designs that the H2 gate deems discoverable, component-inclusion AUC ≥ 0.8.
   - **Kill:** AUC < 0.65 on discoverable designs.
   - **Baselines:** H4 (BMA by direct fitting); rejection ABC at the same budget.
7. **Risks.** Misspecification (sub-question 1's territory); prior over components drives results; RAM.

**H8. Constrained temperature modifier tested on transfer histories (known-event hybrid integration).**
1. **What.** Learn a monotone, Arrhenius-anchored temperature modifier for the rate term (log-modifier = −Ea/R·(1/T − 1/T_ref) + monotone-NN correction with zero-mean prior) from constant-temperature data. Test it on piecewise histories integrated segment by segment at known transfer times (cf. the Saita & Hori dynamic-temperature neural ODE; the Kidger and Chen tools are unnecessary because events are known).
2. **Builds on.** The Study 2c Eaks pre-storage designs, the Hass temperature data, and the WUR 7/18/22 °C data (audit item 23).
3. **Question.** Does a hybrid temperature law fitted at constant temperatures predict ripening after a cold-to-warm transfer?
4. **Novelty.** Postharvest SciML tests time extrapolation only (pass 1); a history-extrapolation test was not found.
5. **Feasibility.** PyTorch; under 300 MB; hours. **Hardest step:** obtaining digitised transfer-history measurements outside 2c's protocol without contaminating 2c's frozen test (use a separate, pre-hashed protocol after the 2c scoring).
6. **Criteria.**
   - **Primary:** error on transfer histories ≤ the pure-Arrhenius mechanism + 5% (paired CI).
   - **Kill:** the NN correction worsens transfer-history log score.
   - **Baseline:** pure Arrhenius.
7. **Risks.** Few transfer datasets; chilling injury at low temperature is a real biological discontinuity that no smooth modifier captures.

**H9. Scaled-GP (S-GaSP) or L2-projected calibration for the tomato lab discrepancy.**
1. **What.** Replace an unconstrained lab discrepancy with S-GaSP-constrained or L2-projected discrepancy (Tuo & Wu 2015; Xie & Xu; Yuchi et al. 2026), so θ is defined as the best L2 fit.
2. **Builds on.** Tomato hierarchical Bayes (audit item 21).
3. **Question.** Are fitted tomato kinetic constants stable when lab discrepancy is allowed?
4. **Novelty.** Not found in postharvest.
5. **Feasibility.** Small, minutes. S-GaSP is in R packages (RobustCalibration, my recollection, unverified), so a PyTorch port is the hardest step.
6. **Criteria.** θ shift with versus without discrepancy within prior SD (success); LOLO log score not worse. Baseline: no-discrepancy hierarchical fit.
7. **Risks.** Few labs; the method's maturity in Python.

**H10 (deprioritised). Neural CDE or learned event functions for storage histories.** Listed so the record is complete:
- **Why it ranks low:** it discards mechanistic structure, and the events are known.
- **What would justify it:** only a scientific question about internally triggered switches, such as climacteric onset as an event, which would alter the five-state architecture (AGENTS.md).
- **Feasibility:** `torchcde` and `torchdiffeq` are CPU-feasible.
- **Novelty:** not found in food or plant science.

**Ranking by value per unit of effort.** "Parallel with 2c" means it needs under about 500 MB and no new simulation bank, so it can run while the 2c bank and network occupy RAM (estimates).

| Rank | Candidate | Fixes Study 1 failure? | Effort | RAM | Parallel with 2c |
|---|---|---|---|---|---|
| 1 | H2 discoverability gate | Diagnoses it in advance (zero eigenvalue on the ethylene axis) | Hours | Negligible | Yes |
| 2 | H1 orthogonal reverting rate discrepancy | Yes: mechanistic default plus widening band off-support | 2-4 days | < 300 MB | Yes |
| 3 | H4 BMA or stacking over mechanistic laws | Partly: honest averaged band; point accuracy only if a law carries ethylene | 1-2 days | < 200 MB | Yes |
| 4 | H3 monotone ensemble + Laplace UDE | Partly: sign fixed, band widens (to be tested) | 3-5 days | < 500 MB | Yes (run members serially) |
| 5 | H6 embedded parameter error | Indirectly (biology vs structure) | 2-3 days | < 300 MB | Yes |
| 6 | H5 integral BMS on firmness curves | No (cannot beat zero eigenvalue), but gives honest structural uncertainty | 3-6 days (code risk) | < 500 MB | Yes |
| 7 | H8 constrained temperature modifier on transfer histories | Different axis (history extrapolation) | 3-5 days plus data | < 300 MB | Yes, but test only after 2c scoring |
| 8 | H7 SBMI over rate-law components | Diagnoses non-identifiable components | 1-2 weeks | 1-2 GB | No (after 2c) |
| 9 | H9 S-GaSP or L2 calibration for tomato | n/a (tomato) | 2-4 days | Small | Yes |
| 10 | H10 neural CDE or events | No | 1 week | Small | Yes, but not recommended |

Combinations of combinations that are strongest together:
- **H2 → H1 + H4.** Gate first, then a reverting discrepancy and a model-averaged mechanistic family, scored on the same ethyl-LOTO CRPS and coverage.
- **H3 as the neural comparator** to show what Bayesian layers add over Study 1.

This is a single protocol (a "Study 1c") whose primary endpoint is calibrated uncertainty on the unseen-input fold. That reframes Study 1's failure as the test case.

### Gaps
- All runtime and RAM figures are my estimates from model size; no opened source benchmarks these methods on a consumer CPU.
- Whether the Gwanpua 2018 softening module contains an exogenous-ethylene pathway is the single fact that decides whether H1, H3 and H4 can improve point accuracy on ethyl LOTO or only calibration. It must be checked in the local paper copy before any protocol is written.
- Study 1's training data contain only one ethylene level. No method in this note can validate an ethylene dose-response; that needs published data with several ethylene levels (sub-question 5's job).
- Code availability for SBMI, integral BMS and S-GaSP in Python was not verified.
