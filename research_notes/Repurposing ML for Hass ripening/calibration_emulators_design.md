# ML roles that assist (not replace) the Gwanpua et al. 2018 Hass avocado ethylene model: Bayesian calibration, GP discrepancy, emulators, UQ and experimental design

Context for the report writer. The target model is Gwanpua, Qian & East (2018), "Modelling ethylene regulated changes in 'Hass' avocado quality", *Postharvest Biology and Technology* 136:12-22, DOI 10.1016/j.postharvbio.2017.10.002. It was calibrated on ethylene efflux, firmness and skin hue from fruit stored at 5, 10 or 20 C in air or in 1 or 10 uL/L ethylene — [library record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........22cf99b3a583f2d12a4558f2d4428872). The brief describes it as an 8-state ODE, fitted to roughly 30 points from 5 barrels of one harvest, that under-predicts the 20 C climacteric peak. One ODE solve per barrel takes about 5-20 ms. Those brief details come from the coordinator; I did not re-verify them against the paper.

Method note: I did about 20 searches and fetches. Most cited items were confirmed only at abstract or documentation level. Where I checked only an abstract or a secondary summary, the finding says so.

## 1. Kennedy & O'Hagan Bayesian calibration with a GP discrepancy term: how it applies to ODE models, the identifiability problem, and small-data applications

### Takeaway
Kennedy-O'Hagan (KOH) calibration writes observations = simulator(x, theta) + discrepancy delta(x) + noise, with a GP prior on delta. Here x would be time, temperature and ethylene dose. For this model, a GP discrepancy would absorb the systematic 20 C peak under-prediction, giving honest prediction intervals inside the data range. The cost is that delta and theta are confounded: theta estimates become prior-dependent unless the discrepancy prior is realistic and constrained (Brynjarsdottir & O'Hagan 2014; Tuo & Wu; Plumlee 2017). With ~30 points, KOH works best as a predictive-UQ device and as a diagnostic that locates where the mechanism fails. It should not be treated as a way to "learn the true parameters".

### Cited Findings
- Kennedy & O'Hagan, "Bayesian calibration of computer models" (with discussion), *JRSS B* 63(3):425-464, 2001, DOI 10.1111/1467-9868.00294. The abstract says the method improves on traditional calibration in part because predictions allow for all sources of uncertainty, including remaining uncertainty in the fitted parameters. It was illustrated on a nuclear release at Tomsk and a simulated accident exercise — [IDEAS/RePEc](https://ideas.repec.org/a/bla/jorssb/v63y2001i3p425-464.html); [O'Hagan abstract page](https://tonyohagan.co.uk/academic/abs/calib.html); [PDF copy](https://www.asc.ohio-state.edu/statistics/comp_exp/jour.club/kennedy01.pdf).
- Brynjarsdottir & O'Hagan, "Learning about physical parameters: the importance of model discrepancy", *Inverse Problems* 30:114007 (2014). In their example, ignoring discrepancy gave biased, over-confident parameter estimates and predictions. A GP discrepancy fixed predictions within the range of the data. Recovering the true parameters needed realistic priors on the discrepancy, because discrepancy and calibration parameters are confounded. They argue this pattern holds generally for mechanistic models — [O'Hagan abstract page](https://tonyohagan.co.uk/academic/abs/simmach.html).
- Tuo & Wu showed that standard KOH does not identify the calibration parameters, so estimates depend on the discrepancy prior. Plumlee's mitigation puts a prior on the bias that is orthogonal to the gradient of the computer model with respect to theta — [Chakraborty & Walsh, arXiv 2404.03152](https://arxiv.org/html/2404.03152v2); Plumlee, "Bayesian calibration of inexact computer models", *JASA* 112(519):1274-1285 (2017) — [RePEc](https://econpapers.repec.org/RePEc:taf:jnlasa:v:112:y:2017:i:519:p:1274-1285); [PDF](https://www.asc.ohio-state.edu/statistics/comp_exp/jour.club/Bayesian_calibration_of_inexact_computer_models_Plumlee_2017.pdf).
- A secondary source reports that the orthogonality constraint reduces posterior uncertainty in the calibration parameter under certain conditions. Chakraborty & Walsh extend orthogonal restrictions to multivariate outputs, which matters here because there are three outputs: ethylene, firmness and hue — [arXiv 2404.03152v3](https://arxiv.org/html/2404.03152v3).
- A 2025 arXiv paper ("A cautionary tale of model misspecification and identifiability") uses a semi-parametric GP to separate parameters of interest from structural uncertainty in systems-biology ODEs — [arXiv 2507.04894](https://arxiv.org/html/2507.04894v2).
- GP-NODE (Bhouri & Perdikaris) puts GP priors over latent states, with a neural-ODE mean, sampled by HMC. The authors argue GP priors reduce overfitting when data are scarce, and include a yeast-glycolysis calibration example — [arXiv 2103.03385](https://ar5iv.arxiv.org/html/2103.03385).
- Linden, Kramer & Rangamani review Bayesian parameter estimation for systems-biology models, including model-form uncertainty — [arXiv 2204.05415](https://www.arxiv.org/pdf/2204.05415).
- A 2025 arXiv review cites Brynjarsdottir & O'Hagan for the point that ignoring discrepancy can severely mislead inference on physical parameters — [arXiv 2511.15934](https://web3.arxiv.org/pdf/2511.15934).

### Inferences
- **Implementable recipe (KOH-lite for this model).** No emulator is needed, because the ODE is cheap.
  1. Log-transform ethylene efflux; firmness and hue can stay on their own scales.
  2. Write y_obs(t, T, E) = model(t, T, E; theta) + delta(t, T) + eps.
  3. Give delta a GP prior over (time, temperature), with a squared-exponential or Matern-5/2 kernel. Use a half-normal amplitude prior set from domain knowledge (e.g. ±0.5 on the log-ethylene scale) and a length-scale prior longer than the sampling interval, so delta cannot chase individual points.
  4. Give eps a measurement-error prior informed by the barrel replicate spread.
  5. Fit all of theta and the GP hyperparameters jointly with NUTS in Stan or PyMC.
  With ~30 points, a 30x30 GP covariance costs almost nothing. The cost is dominated by the ODE solves, which at ~10 ms per barrel and 5-6 condition trajectories make one likelihood evaluation take roughly 0.1 s in Python. Compiled Stan or Julia solvers would likely be 10-100x faster; I did not benchmark this.
- **Expected benefit.** (a) Prediction intervals that cover the 20 C peak instead of being confidently wrong. (b) A posterior mean of delta(t, 20 C) that shows when and by how much the mechanism fails. This is a diagnostic for which equation (e.g. the autocatalytic ethylene term or its Arrhenius scaling) is missing a feature. (c) Honest widening of uncertainty in theta.
- **Main limitation.** With one harvest, 3 temperatures and ~30 points, the discrepancy is effectively learned at 3 temperature "slices". The GP cannot extrapolate delta to unobserved temperatures (e.g. 15 or 25 C) or new harvests. Outside the data range, intervals revert to the GP prior. Prefer a discrepancy that is a function of time only, with temperature-specific amplitude, or one restricted to the ethylene output. That keeps it identifiable and stops it absorbing firmness and hue dynamics the mechanism already explains.
- **Identifiability safeguards.** Use the Plumlee-style orthogonal discrepancy, or more simply constrain delta to be zero at t=0 and/or small at 5 C, where the model fits. Compare posteriors for theta with and without delta: a large shift flags a parameter that is compensating for structural error.
- Because the ODE is cheap, the "simulator emulator" half of the original KOH framework (needed for expensive codes) can be skipped entirely. This is the main simplification relative to classic KOH applications.

### Gaps
- I found no published KOH/GP-discrepancy calibration of a postharvest ripening or ethylene model. Food and postharvest applications of explicit KOH appear rare or absent from what I could find. Searches returned only fruit-growth Bayesian design and non-ODE work.
- I could not access the full text of Brynjarsdottir & O'Hagan or Plumlee to quote exact theorems or the conditions for orthogonality to help.

## 2. Bayesian parameter estimation for the ODE: tools, hierarchical barrel/harvest extension, and posterior predictive checks for structural error

### Takeaway
Full Bayesian NUTS calibration of an 8-state ODE with ~30 points is routine with Stan (ode_bdf/ode_rk45 with forward sensitivities), PyMC + sunode (CVODES), or Turing.jl + DifferentialEquations.jl. It gives posterior predictive intervals plus a principled way to show the 20 C under-prediction as a systematic posterior-predictive failure, not just a residual. A hierarchical barrel random effect is feasible for 1-2 parameters. Harvest-level variation cannot be estimated from one harvest.

### Cited Findings
- The Stan User's Guide says rk45 is a 4th/5th-order Runge-Kutta method for non-stiff systems and should be tried first. bdf is a variable-order backward-differentiation method, often useful for chemical-reaction ODEs. Because Stan's samplers need gradients, the ODE solvers also return sensitivities with respect to parameters. An adjoint interface scales better when there are many parameters — [Stan User's Guide: ODEs](https://mc-stan.org/docs/stan-users-guide/odes.html); [adjoint ODE](https://mc-stan.org/docs/2_32/stan-users-guide/adjoint-ode.html).
- The older Stan guide advises: if unsure whether the system is stiff, run both rk45 and bdf and pick the faster one — [Stan 2.28 stiff ODE](https://mc-stan.org/docs/2_28/stan-users-guide/stiff-ode.html).
- sunode wraps SUNDIALS CVODES for PyMC so NUTS gets solver gradients. The maintainers claim about a 200x speed-up over a Python-level ODE solve; I could not verify the benchmark. Multi-chain sampling needs fork-based multiprocessing, or cores=1 — [sunode GitHub](https://github.com/pymc-devs/sunode); [sunode PyMC quickstart](https://sunode.readthedocs.io/en/latest/quickstart_pymc.html).
- One small Michaelis-Menten example (sunode + PyMC 5.0) ran 2 chains x (1000 tune + 1000 draws) in 78 s on one core — [murefi example](https://murefi.readthedocs.io/en/latest/Example_04_MichaelisMenten_sunode.html).
- DiffEqBayes.jl runs Bayesian inference on DifferentialEquations.jl problems via Turing.jl, CmdStan.jl, DynamicHMC.jl or ApproxBayes.jl. A Turing tutorial covers ODE parameter fitting — [DiffEqBayes methods](https://docs.sciml.ai/DiffEqBayes/stable/methods); [Catalyst + Turing tutorial](https://docs.sciml.ai/Catalyst/dev/inverse_problems/turing_ode_param_fitting/).
- Villaverde, Pathirana, Fröhlich, Hasenauer & Banga, "A protocol for dynamic model calibration", *Briefings in Bioinformatics* 23(1), 2022. It is a step-by-step ODE calibration protocol addressing poor identifiability and limited informative data, with reproducible code — [PMC8769694](https://pmc.ncbi.nlm.nih.gov/articles/PMC8769694); [arXiv 2105.12008](https://arxiv.org/abs/2105.12008v2).
- Bianconi et al. (2020) compare a Bayesian method with profile likelihood and ABC-SMC on three ODE models — [Frontiers Appl. Math. Stat.](https://www.frontiersin.org/journals/applied-mathematics-and-statistics/articles/10.3389/fams.2020.00025/epub).
- Hierarchical ODE precedent in fruit: Najimuddin, Warne, Thompson & McGree (2024) fit ODE fruit-growth models with fruit-level random effects on log growth rate, inside a Bayesian design framework — [arXiv 2407.06497](https://arxiv.org/abs/2407.06497).
- Avocado precedent (non-Bayesian): a 2008 Acta Horticulturae study of 1-MCP effects on avocado softening used 40 batches. A simplified mechanistic ODE treated most parameters as generic, with only two fruit-specific ones — summarised from search results at [KU Leuven Lirias](https://lirias.kuleuven.be/1090377). I did not open the full paper.
- Hertog and co-workers model biological variation as stochastic or batch-specific inputs to kinetic models, e.g. probabilistic kinetics of tomato colour batches, later extended to dynamic temperature via physiological time — [PHTnet repository](https://www.phtnet.org/research/download/pdf/mc403.pdf). This was identified via search summary only.
- A WUR paper argues Bayesian analysis suits model building, validation, prediction and visualising parameter uncertainty in apple quality modelling — [WUR edepot](https://edepot.wur.nl/636763). Search-summary level only.

### Inferences
- **Recipe (Stan or PyMC).**
  - Parameters: rate constants, activation energies and initial conditions for the 8 states, all on log scale.
  - Priors: lognormal, centred on Gwanpua 2018 Table values. Use a geometric SD of about x3 for rate constants. Use normal priors on Ea centred on the paper's values with SD ~ 10-20 kJ/mol. Estimate the Arrhenius reference temperature in a centred form (Tref ~ 10-15 C) to cut k-Ea correlation.
  - Likelihood: lognormal for ethylene efflux; normal for firmness and hue, with separate sigmas. Add a Student-t option to test outlier sensitivity.
  - Sampling: 4 chains x 1000 warm-up + 1000 draws. Check R-hat < 1.01, ESS > 400 and zero divergences.
  - Compute (inferred, not benchmarked): about 8000 draws x ~2^5 = 32 leapfrog steps x ~6 trajectories ≈ 1.5 M ODE+sensitivity solves. In compiled Stan or Julia that is plausibly minutes to an hour. In pure-Python scipy at 10 ms per solve plus finite differences it would be days, so use compiled solvers or sunode. A cheaper first pass is profile likelihood or Laplace approximation around the published optimum.
- **Hierarchical barrel effect.** theta_b = theta_pop · exp(sigma · z_b), z_b ~ N(0,1), on only 1-2 parameters (e.g. the initial climacteric or "ripening competence" state, as in the avocado 1-MCP batch study). Use a non-centred parameterisation and a half-normal(0, 0.3) prior on sigma. With 5 barrels, sigma will be weakly identified and largely prior-driven. That is honest, but it should be reported. Harvest-level variation needs more harvests; with one harvest, any hierarchy above barrel is pure prior.
- **What posterior predictive checks (PPCs) reveal.**
  - Plot the 90% posterior predictive band for each temperature and dose. If the 20 C peak points lie outside the band at the same days across barrels, that is structural error, not noise.
  - Test statistics T(y) = peak height, time of peak and post-peak decline rate per temperature. Posterior predictive p-values near 0 or 1 for peak height at 20 C quantify the misfit.
  - Leave-one-temperature-out fits are a stronger check than random leave-one-out. They show whether Arrhenius scaling transfers.
  These PPCs are the natural trigger for adding the KOH discrepancy (Section 1) or revising an equation.
- **Expected benefit.** Parameter correlation and non-identifiability become visible (posterior pair plots). That tells which experiments would help (Section 4) and gives intervals for ripening-time forecasts.

### Gaps
- I found no published Bayesian MCMC calibration of an avocado or other climacteric-fruit ethylene ODE with posterior predictive intervals. This seems to be an open niche.
- No independent benchmark of Stan vs sunode vs Turing for an ODE of this size was found.

## 3. Emulators / surrogates (GP, NN) for global sensitivity analysis, calibration and decision support: how many runs, which tools

### Takeaway
GP emulators were created for expensive simulators: the standard heuristic is n ≈ 10d training runs. At 5-20 ms per solve, this ODE is cheap enough that direct Monte Carlo Sobol analysis (tens of thousands of runs, i.e. minutes) and direct MCMC are both feasible without an emulator. An emulator becomes worthwhile only for (a) nested loops such as Bayesian experimental design or real-time decision support over many scenarios, or (b) a future stochastic or much larger model.

### Cited Findings
- Loeppky, Sacks & Welch, "Choosing the sample size of a computer experiment: a practical guide", *Technometrics* 51(4):366-376 (2009). They support n = 10d as a good default for GP emulators over a large class of problems. Improvement beyond 10d is marginal, but difficult (high total-sensitivity, non-sparse) functions may need more — [UBC tech report 238](https://www.stat.ubc.ca/technical-reports-archive/doc/238.pdf); [OSU copy](https://www.asc.ohio-state.edu/statistics/comp_exp/jour.club/LoeppkySacksWelch_TNX2009.pdf).
- Oakley & O'Hagan (2004) introduced semi-analytic, emulator-based probabilistic sensitivity analysis (Sobol-type indices computed from the GP posterior). It was later extended by Marrel et al. (2009) and Le Gratiet et al. (2014) — secondary citations in [arXiv 2010.04056](https://arxiv.org/pdf/2010.04056) and [UCSC tech report](https://tr.soe.ucsc.edu/sites/default/files/technical-reports/UCSC-SOE-10-15.pdf). O'Hagan's 2004 BACCO tutorial covers GP emulation and sensitivity analysis — [BACCO tutorial](https://www.tonyohagan.co.uk/academic/pdf/BACCO-tutorial.pdf).
- A comparison of polynomial chaos and GP metamodels for sensitivity analysis is in Le Gratiet, Marelli & Sudret — [arXiv 1606.04273](https://ar5iv.arxiv.org/html/1606.04273).
- SALib's Saltelli/Sobol sampler needs N(2D+2) model runs with second-order indices and N(D+2) without. N should be a power of 2. `SALib.sample.saltelli` is deprecated in favour of `SALib.sample.sobol` — [SALib basics](https://salib.readthedocs.io/en/main/user_guide/basics.html); [SALib.sample API](https://salib.readthedocs.io/en/main/api/SALib.sample.html).
- Emulator-based global sensitivity analysis is commonly used for expensive geoscientific models (e.g. landslide run-out; GMD 2018) — [arXiv 2010.04056](https://arxiv.org/pdf/2010.04056); [GMD 11:3131](https://gmd.copernicus.org/articles/11/3131/2018/).
- A Bayesian hierarchical emulator was built for a complex crop-yield simulator, an agricultural precedent for emulating process models — [arXiv 2207.12999](https://arxiv.org/pdf/2207.12999).

### Inferences
- **Direct Sobol cost for this model.** Suppose about 20 uncertain parameters. With N = 1024 and first/total-order only, SALib needs 1024 x 22 = 22,528 solves. At 20 ms each that is about 7.5 minutes single-core, or about 15 minutes with second-order indices (1024 x 42 = 43,008 solves). Repeat for each scenario (5, 10, 20 C x 0/1/10 uL/L) and each output (peak ethylene, time-to-peak, days-to-ready firmness, hue at day X). No emulator is needed. The emulator literature's n ≈ 10d (≈200 runs) is irrelevant except for very expensive nested tasks.
- **Recommended sensitivity workflow.** Morris screening first (cheap), then SALib Sobol on scalar summaries, then time-resolved Sobol indices to see which parameters control the 20 C peak specifically. Parameters with high total-order indices at the 20 C peak but poorly constrained posteriors (Section 2) are the targets for the next experiment (Section 4). This links GSA to design.
- **When an emulator does pay.** (a) Bayesian optimal experimental design, which evaluates an expected-utility integral over prior draws x candidate designs x simulated outcomes. Even then, at 10 ms per solve, about 10^6 solves take about 3 hours, so an emulator is optional. (b) A grower-facing or ripening-room tool needing millisecond answers over many temperature profiles: a GP or small NN emulator of "days to ready-to-eat vs temperature trajectory" would be reasonable. (c) If the model is extended with fruit-level stochasticity.
- **Tools.**
  - SALib (Python) for Sobol, Morris and FAST.
  - emukit (Python; GP emulation, experimental design, Bayesian quadrature) or GPyTorch/BoTorch for GP emulators and Bayesian optimisation.
  - UQLab (MATLAB; PCE, Kriging, Sobol).
  - Julia GlobalSensitivity.jl alongside DifferentialEquations.jl.
  I did not fetch the docs for emukit, BoTorch, UQLab or GlobalSensitivity.jl in this session, so check their current APIs before relying on them.
- Treat an emulator as a trusted substitute only after hold-out validation against the ODE (e.g. standardised prediction errors). Since the ODE is cheap, this check is trivial.

### Gaps
- No published emulator or Sobol study of the Gwanpua avocado model was found.
- I did not verify current tool documentation for emukit, BoTorch, GPyTorch, UQLab or GlobalSensitivity.jl.

## 4. Optimal experimental design / active learning for the next experiment (temperature, ethylene dose, sampling days), especially around the 20 C peak

### Takeaway
Two mature routes exist. (1) Fisher-information model-based design (MBDoE: D-optimal and related criteria, local around current estimates; Franceschini & Macchietto 2008) is cheap here because sensitivities come from the ODE. It has been applied to postharvest respiration kinetics (Strouwen, Nicolai, Goos et al.), including robust designs against wrong prior guesses. (2) Fully Bayesian experimental design (Ryan et al. 2016; Rainforth, Foster et al. 2024) maximises expected information gain over the posterior from Section 2. It is computationally feasible for this cheap ODE and handles strong non-linearity and poor identifiability better. A Bayesian-design precedent in fruit ODEs exists (Najimuddin et al. 2024).

### Cited Findings
- Franceschini & Macchietto, "Model-based design of experiments for parameter precision: state of the art", *Chemical Engineering Science* 63:4846-4872 (2008), DOI 10.1016/j.ces.2007.11.034. It is the standard reference for the sequential MBDoE workflow; model discrimination gets brief treatment — [Bohrium record](https://www.bohrium.com/paper-details/model-based-design-of-experiments-for-parameter-precision-state-of-the-art/811955529734684672-3943); a 2026 update by Geremia & Bezzo, "A review on model-based design of experiments for parameter precision – open challenges, trends and future perspectives" — [CORE](https://core.ac.uk/outputs/674611535).
- Strouwen et al., "Robust dynamic experiments for the precise estimation of respiration and fermentation parameters of fruit and vegetables", *PLOS Computational Biology* 18(1), 2022. Locally optimal designs depend on initial parameter guesses and may fail if those are wrong; they propose robust designs for Michaelis-Menten-type respiration kinetics — [PMC8789162](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8789162/); [RePEc](https://ideas.repec.org/a/plo/pcbi00/1009610.html).
- Strouwen's KU Leuven PhD ("Optimal design of dynamic experiments in bioscience engineering") used the determinant of the Fisher information matrix (D-optimality) for pear respiration parameters in jars. It found the optimal designs outperformed common heuristic experiments — [Lirias 3503367](https://lirias.kuleuven.be/3503367); [postharvest.biz summary](https://www.postharvest.biz/news/optimal-design-of-dynamic-experiments-in-postharvest-storage-of-produce-18424).
- The design work builds on Hertog et al. (1998), "A dynamic and generic model of gas exchange of respiring produce", *Postharvest Biol. Technol.* 14(3):335-349 — cited via [PMC8789162](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8789162/).
- A related food-engineering example is Balsa-Canto, Rodriguez-Fernandez & Banga (2007), optimal dynamic experiment design for kinetic parameters of thermal degradation — per search summary of [PMC8789162](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8789162/) context.
- In postharvest design, MCMC posteriors from historical data have been proposed as the prior for optimising an experimental design — search summary of postharvest uncertainty work at [Lirias 672880](https://lirias.kuleuven.be/retrieve/672880). Not opened in full.
- Ryan, Drovandi, McGree & Pettitt, "A review of modern computational algorithms for Bayesian optimal design", *International Statistical Review* 84(1):128-154 (2016), DOI 10.1111/insr.12107. It reviews Bayesian utility functions, how to estimate them, and algorithms to search the design space — [QUT ePrints](https://eprints.qut.edu.au/75000).
- Rainforth, Foster, Ivanova & Bickford Smith, "Modern Bayesian experimental design", *Statistical Science* 39(1):100-114 (2024), DOI 10.1214/23-STS915. It reviews how recent advances address BED's computational cost, including adaptive (sequential) design where earlier outcomes inform later choices — [Project Euclid](https://projecteuclid.org/journals/statistical-science/volume-39/issue-1/Modern-Bayesian-Experimental-Design/10.1214/23-STS915.full); [arXiv 2302.14545](https://arxiv.org/abs/2302.14545v1).
- Najimuddin, Warne, Thompson & McGree (2024) apply Bayesian design to ODE fruit-growth models, using expected utility from the joint parameter-response distribution. Prior information came from overseas studies and may be misspecified; they add spline flexibility to the ODE so designs stay efficient when the prior is wrong — [arXiv 2407.06497](https://arxiv.org/abs/2407.06497).

### Inferences
- **Decision variables for the next avocado experiment.**
  - Storage temperature, including intermediates such as 15 C and 25 C or a step change (e.g. 5 -> 20 C), to break the k_ref-Ea correlation.
  - Exogenous ethylene dose and timing (0, 1, 10 uL/L, or a pulse).
  - Sampling days, especially denser sampling around the expected 20 C peak (days ~3-8 at 20 C; check against the actual data).
  - Number of fruit or barrels per condition. Replication buys between-barrel variance, which Section 2 shows is weakly identified.
- **Recipe A: local D-optimal design (fast, about a day of work).**
  1. Take the posterior mode or published estimates.
  2. Compute output sensitivities dy/dtheta by forward sensitivity, autodiff, or finite differences at about 10 ms per solve x (p+1).
  3. Build the Fisher information F(design) = sum over observations of S^T Σ^-1 S.
  4. Choose sampling days and conditions from a candidate grid to maximise log det F (D), or minimise trace of F^-1 restricted to the peak-controlling parameters (Ds- or A-optimal). Greedy exchange over, say, 40 candidate day x condition combinations needs at most thousands of solves, i.e. seconds to minutes.
  Weaknesses: local to current estimates (Strouwen et al.'s robustness concern) and blind to structural error.
- **Recipe B: robust or pseudo-Bayesian D-optimal design.** Average log det F over about 200-500 posterior draws from Section 2. That is about 10^5 solves, minutes. This directly answers Strouwen et al.'s robustness concern.
- **Recipe C: fully Bayesian expected information gain (EIG).** Use a nested Monte Carlo estimator: outer loop over prior/posterior draws and simulated data, inner loop for the marginal likelihood. For example 500 outer x 500 inner x candidate designs ≈ 2.5 x 10^5 solves per design. At 10 ms that is about 40 min per design; with 20 candidates, about 13 h single-core, and a few hours parallelised. Alternatively use a Laplace or importance-sampling EIG approximation (Ryan et al. 2016) or variational EIG bounds (Rainforth/Foster). The EIG target can be "prediction of days-to-ripe at 20 C" rather than all parameters. This focuses the design on the poorly predicted peak and is where a GP emulator can help.
- **Recipe D: active learning / Bayesian optimisation.** Treat EIG as an expensive black-box function of continuous design variables (temperature, dose, sampling times) and optimise with BoTorch or emukit. This is only worthwhile if the design space is continuous and EIG evaluation is slow.
- **Discrepancy-aware design.** If structural error at 20 C is the real problem, more data near the peak will mainly sharpen evidence of misfit. Designs targeting model discrimination (e.g. current mechanism vs. one with an extra autocatalytic or system-2 ethylene term) are arguably more valuable than parameter-precision designs. Franceschini & Macchietto cover discrimination only briefly. This is my inference; I did not find a postharvest discrimination-design example.
- **Practical constraints.** Avocado experiments use destructive firmness sampling and fruit-to-fruit variation. The design should optimise the number of fruit per sampling day as well as the days, and the likelihood must carry a fruit-level variance term. One experiment per harvest season means at most 1-2 sequential design rounds per year, so "active learning" here means season-to-season adaptive design, not many fast iterations.

### Gaps
- No avocado-specific or ethylene-model-specific OED study was found. Postharvest OED evidence comes from respiration/gas-exchange (pear, MAP) kinetics.
- No direct postharvest example of fully Bayesian (EIG-based) design was found beyond fruit growth (Najimuddin et al.).
- I did not find a paper from the Hertog group explicitly on OED; the Hertog link is through the gas-exchange model the Strouwen/Nicolai designs build on.

## 5. Conformal vs Bayesian prediction intervals for ripening forecasts in practice

### Takeaway
Bayesian posterior predictive intervals (Sections 1-2) are the natural choice here: they come with the mechanistic model, cover all conditions and propagate parameter uncertainty. Their calibration depends on the model and discrepancy being adequate. Split conformal prediction gives distribution-free marginal coverage, but only under exchangeability and with enough calibration points. With ~30 serially dependent points from one harvest, it is not usable as a primary method now. It becomes a useful wrapper once multiple harvests or lots supply exchangeable forecast-error cases.

### Cited Findings
- Split conformal prediction guarantees finite-sample marginal coverage only if calibration data and the new test point are exchangeable. Temporal dependence and distribution shift violate this, so classical split conformal intervals can lose validity in time series — [A Gentle Introduction to Conformal Time Series Forecasting, arXiv 2511.13608](https://arxiv.org/html/2511.13608v1).
- Oliveira et al. show split conformal coverage extends to stationary beta-mixing processes with a small penalty. The penalty matches i.i.d. order when mixing decays geometrically, and a larger calibration set offsets it — [arXiv 2203.15885](https://arxiv.org/pdf/2203.15885).
- Adaptive conformal methods handle drift by updating the miscoverage level over time but lose the finite-sample guarantee; weighted conformal reweights calibration samples under shift — [arXiv 2511.13608](https://arxiv.org/html/2511.13608v1); [temporalcv docs](https://temporalcv.readthedocs.io/en/latest/api/conformal.html).
- A kiwifruit chilling-injury model used early-storage softening with a Bayesian framework and Monte Carlo integration to handle uncertainty in destructive firmness measures. It is a postharvest precedent for Bayesian risk prediction, though not MCMC prediction intervals for ripening kinetics — [AMiner record](https://www.aminer.org/pub/623009db5aee126c0fab8417/a-modelling-approach-for-prediction-of-chilling-injury-risk-in-kiwifruit-from).

### Inferences
- **Recommended now.** Report 50/90% posterior predictive intervals for "days to ready-to-eat firmness" and ethylene trajectories per storage scenario, from the KOH-augmented Bayesian fit. Check empirical coverage with leave-one-barrel-out and leave-one-temperature-out. The barrel version is approximately exchangeable within one harvest; the temperature version is a harder extrapolation test.
- **Conformal later.** Once several harvests or commercial lots exist, apply split conformal (or conformalised quantile regression) to the residuals of the mechanistic or Bayesian forecast. The unit of exchangeability is the lot or harvest, not individual time points. With about 20 lots, a 90% interval is only marginally determined (the conformal quantile is the ceil((n+1)·0.9)-th order statistic). That is my inference from the standard split-conformal construction; the cited sources do not state it.
- Conformal intervals guarantee average coverage only, not conditional coverage at 20 C specifically. If misfit is concentrated at 20 C, a single conformal width over all conditions would over-cover at 5 C and under-cover at 20 C. Use condition-stratified (Mondrian-style) conformal if enough calibration cases exist per temperature.

### Gaps
- I found no published conformal-prediction application to fruit ripening or postharvest shelf-life forecasting.
- No source gives explicit small-calibration-set coverage constants under dependence.

---
Scope note for the project (inference): the same recipes transfer directly to the cherry-tomato adaptation in this workspace. Under the project rules, however, synthetic trajectories from the fitted model must not be treated as independent measurements in any calibration, PPC or conformal step. Only real measured points may enter likelihoods or calibration sets.
