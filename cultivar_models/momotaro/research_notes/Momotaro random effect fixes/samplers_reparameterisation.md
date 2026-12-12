# Samplers, reparameterisations and interval methods for threshold-ODE posteriors with ridges and kinks

AI-written research notes (Claude), 11 Dec 2026. Nothing was downloaded; all sources were read online. Nguyen/Nakano/Maezawa 2006 and Win Win Myint/Motonaga 2001 were not opened.

These notes build on `../Ethylene model identifiability methods/threshold_ode_inference.md` (T) and `arrhenius_identifiability.md` (A). They do not repeat those files. Already covered there:
- Ballnus et al. at abstract level, emcee's trouble with multimodality, dynesty, and pyPESTO;
- Raue profiles, the Chernoff/Self-Liang boundary mixture, and SBC basics;
- reference-temperature centring (Schwaab & Pinto, van Boekel) and the log-gap/lag-time idea.

What this file adds: concrete sampler evidence, sampler settings, what reparameterisation can and cannot do, the bias from smoothing a threshold, finite-sample calibration of profile intervals, and the exact diagnostic thresholds.

Labels: "Cited Findings" come from the linked source. "Inferences" are my reasoning applied to the Momotaro model and are not literature results. The project facts used here come from the task brief:
- the Ea ridge sits above about 85 kJ/mol, where the 15 C series cannot take off;
- estimates run about 18 kJ/mol low at truth 90;
- the emcee run gave R-hat 1.55, ESS about 379, median 80 vs mode 63;
- Laplace SDs are 1.3-2.2x too small.

Local environment check (read-only): the project `.venv` has scipy 1.15.3. emcee, dynesty, PyMC, pocoMC, zeus, ptemcee, pyPESTO, Stan and JAX are not installed. The current sampler is a hand-written stretch-move sampler in `cultivar_models/momotaro/momotaro/sampler.py`. It starts its walkers in a tight Gaussian ball around the mode (SD 1 kJ/mol for Ea) and returns -inf outside hard bounds.

---

## 1. Which samplers handle ridges, kinks and multimodality from threshold ODE dynamics?

### Takeaway
The ODE-specific evidence favours multi-chain, tempered methods. Parallel tempering was the only method that reliably found both modes in the largest ODE MCMC benchmark, and bifurcations (saddle-node, Hopf) were less harmful than expected. A stretch-move ensemble sampler started in a tight ball is a weak choice here. For 5-10 parameters and costly solves, the realistic options are:
- parallel tempering, or tempered SMC with an MCMC move, both of which can be hand-written on top of the existing stretch move with only numpy/scipy;
- nested sampling as an independent check that also gives the evidence.

NUTS/HMC needs a smoothed threshold plus ODE sensitivities, and Stan is not installed.

### Cited Findings
- **Ballnus et al. 2017 (BMC Syst Biol 11:63).** Scale: more than 16,000 MCMC runs, about 300,000 CPU hours, 10^6 iterations per run. Methods compared: adaptive Metropolis (AM), DRAM, MALA, parallel tempering (PT) and parallel hierarchical sampling (PHS). Findings:
  - multi-chain methods had better exploration quality than single-chain methods on every benchmark and were "overall computationally more efficient";
  - samplers "work well with multiple steady states and saddle-node bifurcations, as well as Hopf bifurcations", and bifurcations hurt less than the authors expected;
  - chaos and local non-identifiability defeated all samplers;
  - on a bimodal mRNA model only about 21% of chains explored both modes, and "merely PT" captured both modes in most runs;
  - PT was almost independent of initialisation, whereas PHS needed multistart-optimisation starts;
  - PT worked best with a large, fixed number of temperatures, and equi-energy swaps beat adjacent-temperature swaps;
  - recommendation: PHS with optimisation-based starts for unimodal posteriors, PT as the most robust choice overall.

  Their metric was ESS per CPU second multiplied by exploration quality, where exploration quality is the fraction of 100 runs giving a representative sample. — [Ballnus et al. 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5482939)
- Valderrama-Bahamóndez & Fröhlich (2019) compared Metropolis-Hastings, PT, adaptive and parallel adaptive MCMC on five ODE models. Parallel adaptive MCMC gave the best estimates, and good samplers for multimodal posteriors "remain a challenging task" (search-summary level). — [Front. Appl. Math. Stat. 2019](https://frontiersin.org/journals/applied-mathematics-and-statistics/articles/10.3389/fams.2019.00055/text)
- **Adaptive PT ladder.** Vousden, Farr & Mandel adjust the temperature spacing so that swap rates between neighbouring temperatures are uniform. This gave efficiency gains of 1.2-2.5x over a well-chosen geometric ladder and 1.5-5x over a poor one. Their ptemcee is a drop-in, emcee-based PT sampler; the original repository is unmaintained, and a maintained fork exists. — [arXiv:1501.05823](https://arxiv.org/pdf/1501.05823); [ptemcee (maintained fork)](https://github.com/andyfaff/ptemcee)
- **Limits of the affine-invariant stretch move.**
  - Huijser, Goodman & Brewer: the stretch move behaves poorly as dimension grows (tested on correlated Gaussians, with a burn-in analysis), so use it with caution. — [arXiv:1509.02230](https://arxiv.org/abs/1509.02230)
  - In high-dimensional posteriors an affine-invariant sampler "can misleadingly appear to converge". — [GIGA-Lens, arXiv:2202.07663](https://arxiv.org/pdf/2202.07663)
  - The zeus authors report that emcee/AIES autocorrelation time grows exponentially with dimension, against linear growth for ensemble slice sampling and DE-MC. — [zeus, arXiv:2105.03468](https://arxiv.org/pdf/2105.03468)
- **Ensemble slice sampling (zeus).** It adapts the slice length scale and moves walkers along directions built from the ensemble. The authors claim efficient sampling of strongly multimodal targets and report it 9x and 29x more efficient than emcee in a cosmology and an exoplanet application. These are the authors' own benchmarks. — [Karamanis & Beutler, arXiv:2002.06212](https://arxiv.org/pdf/2002.06212.pdf); [zeus paper](https://arxiv.org/pdf/2105.03468)
- **DE-MC and DREAM.**
  - DE-MC (ter Braak 2006) runs parallel chains with differential-evolution proposals; DREAM (Vrugt et al.) adds adaptive proposals and subspace sampling. — [ter Braak 2006](https://www.doi.org/10.1007/S11222-006-8769-1)
  - In an ecosystem-model calibration, DREAM found two bimodal phenology parameters where adaptive Metropolis found only one mode. — [ecosystem MCMC study (OSTI)](https://www.osti.gov/pages/servlets/purl/1365814)
  - Most performance evidence comes from the DREAM authors or their applications. — [HESS 2011](https://hess.copernicus.org/articles/15/3701/2011/hess-15-3701-2011.pdf)
  - The DE proposal "can perform poorly when the posterior is more complicated" (gravitational-wave context, search-summary level). — [Bilby-MCMC, arXiv:2106.08730](https://arxiv.org/pdf/2106.08730)
- **Tempered or annealed SMC on ODEs.**
  - Tempered SMC has been run on a small linear ODE (mRNA/eGFP) whose posterior is bimodal because two parameters are exchangeable (search-summary level). — [arXiv:2509.12173](https://arxiv.org/pdf/2509.12173)
  - "Particle data cloning" combines data cloning with annealed SMC because plain MH gets stuck in local modes of ODE posteriors (search-summary level). — [arXiv:2504.11835](https://arxiv.org/html/2504.11835v1)
- **Preconditioned Monte Carlo (pocoMC).** SMC and nested sampling largely handle multimodality but stay "very sensitive to the geometry of the target", meaning strong non-linear correlations. PMC learns a normalising flow that decorrelates the target, runs adaptive SMC in that space, and also returns the evidence. Reported speed-ups are about 50x and 25x over nested sampling, by the authors. — [Karamanis et al., arXiv:2207.05652](https://arxiv.org/pdf/2207.05652); [pocoMC, arXiv:2207.05660](https://arxiv.org/pdf/2207.05660)
- **Nested sampling in systems biology.** It gives posterior samples and the evidence in one run (Pullen & Morris 2014). It was applied to a circadian-clock model by Aitken & Akman (2013). No head-to-head comparison with MCMC on ODE models was found. — [Pullen & Morris 2014, PLoS ONE](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3921180/)
- **HMC and discontinuities.**
  - Stan developers say step functions are discontinuous and "not appropriate for the HMC sampler"; the manual warns about `step()`, `if_else()` and rounding. — [stan-users thread](https://groups.google.com/g/stan-users/c/Bn8-3v4q-Us)
  - The Stan reference manual gives highly varying posterior curvature as the main cause of divergences. The remedy is reparameterisation, after plotting draws with the divergences highlighted. — [Stan reference manual, divergent transitions](https://mc-stan.org/docs/2_19/reference-manual/divergent-transitions)

### Inferences
- **What the current numbers mean.** R-hat 1.55 is far above Vehtari's 1.01 (section 5), so the run has not converged. Neither the median (80) nor the mode (63) should be reported as "the posterior".
  - With walkers started in a 1 kJ/mol ball at the mode and hard -inf walls, the ensemble may still be spreading up the ridge after 3000 steps. A long, monotone drift of the Ea median over iterations would confirm this. The gap between median and mode is what an unfinished walk up a flat ridge looks like.
  - It may also be a genuine heavy upper tail; the sampler cannot yet tell the two apart.
- **No sampler can remove the ridge.** Above about 85 kJ/mol the 15 C series stops taking off, so the likelihood is roughly flat in Ea there. The posterior in that region is then about prior × constant. A correct sampler will show a long upper tail whose height is set by the N(59, 20) prior (or whatever prior is used). Better samplers fix mixing, not information. The upper end of any Ea interval is set by the prior or by the parameter bound, and the report should say so (see A, section 4).
- **Recommended order for this model** (5-10 parameters, slow solves, only scipy installed):
  1. *Parallel tempering on the existing stretch move* (ptemcee design, hand-written): about 8-12 temperatures with an adaptive ladder and swaps every few steps. Run at least 4 independent ensembles from dispersed starts (multistart optima plus prior draws), not one tight ball. At temperature β < 1 the plateau and the take-off region are easier to cross. The β = 1 chain is the posterior.
  2. *Tempered SMC* (likelihood tempering from prior to posterior, with a few stretch-move or random-walk Metropolis steps per stage and adaptive β steps chosen to keep ESS above about N/2). Its particles start from the prior, so the high-Ea plateau is populated from the start rather than reached by drift. It also returns the evidence, which can compare the frozen and random-effect models. It needs about 40-100 lines of numpy.
  3. *Independent check*: nested sampling (dynesty) or zeus, only if installation is approved. Do not install now.
  4. *NUTS/HMC*: only if the threshold is smoothed (section 3) and gradients are available through ODE sensitivities. Not recommended under the current tooling.
- **Cost (arithmetic only).** The run already done (3000 steps × walkers) is the baseline cost unit. PT with K temperatures costs about K× per step. Tempered SMC with N = 500-1000 particles × 20-40 stages × 5 moves is about 5·10⁴-2·10⁵ evaluations, similar to one PT run.

### Gaps
- No published benchmark was found that compares PT, tempered SMC, nested sampling and NUTS specifically on threshold or take-off ODE models.
- The per-problem PT settings in Ballnus et al. (number of temperatures) were not given in the text extracted.
- The zeus, pocoMC and DREAM speed-ups are authors' own benchmarks, not independent tests.

---

## 2. Reparameterisations that remove the ridge

### Takeaway
Centring the Arrhenius term at a reference temperature removes the Ea-vs-rate correlation; see A for Schwaab & Pinto and van Boekel. A linear rescaling of Ea, such as ln(k20/k25) or Q10 on a log scale, cannot remove a ridge in Ea's marginal: the flat stretch maps to a flat stretch. What can help is a parameterisation in which the take-off boundary becomes a coordinate axis: the gap of f0 above the threshold at the coldest temperature, or the take-off time at 15 C. Profile intervals do not change under reparameterisation. Bayesian intervals do change unless the prior is carried over with its Jacobian.

### Cited Findings
- Exner's classic example (as cited in a 2026 review): independent ln k measurements at two temperatures with T2/T1 = 0.9 give a correlation of 0.998 between the derived ln A and Ea. Correlation is a symptom of a narrow 1/T span, not of the data. — [arXiv:2610.07517](https://arxiv.org/pdf/2610.07517)
- For a single rate constant, Schwaab & Pinto (2007) define an optimum reference temperature that eliminates Arrhenius correlation and cuts computational effort. Schwaab, Lemos & Pinto (2008) show this cannot remove all correlations when there are several constants. This is known only through the 2008 paper's description; the 2007 full text was not retrieved. — [course copy of Schwaab et al.](https://eva.fing.edu.uy/mod/resource/view.php?id=189762); [arXiv:2512.08074](https://arxiv.org/html/2512.08074v3)
- The Stan manual says varying curvature is fixed by reparameterisation (see section 1). — [Stan reference manual](https://mc-stan.org/docs/2_19/reference-manual/divergent-transitions)
- PMC/pocoMC is in effect an automatic, learned reparameterisation: a normalising flow decorrelates non-linear (curved) posteriors before sampling. — [arXiv:2207.05652](https://arxiv.org/pdf/2207.05652)
- In the Kirk et al. two-parameter Hopf case (cited in T), likelihood ridges follow combinations that fix an observable feature. See T, section 2.

### Inferences
- **The rate-ratio parameterisation is linear in Ea.** For example φ = ln(k(15 C)/k(25 C)) = −(Ea/R)(1/288.15 − 1/298.15) = −0.01400·Ea[kJ/mol]. The Jacobian is constant, so a Gaussian prior on Ea is exactly a Gaussian prior on φ, and the flat region above 85 kJ/mol becomes a flat region below φ ≈ −1.19.
  - *Helps*: putting the parameter on the scale the data speak to (time-scale ratio), making a prior on Q10 or φ easier to justify biologically, and, together with T_ref centring, decorrelating Ea from the rates at T_ref.
  - *Does not help*: the plateau itself.
- **Best centring for this design.** Use a T_ref near the 1/T centre of the series (about 20 C for 15/20/25, closer to 25 C if the extra 25 C replicates are weighted; see A §2). Sample ln k_ref for every Arrhenius-scaled rate and a dimensionless E = Ea/(R·T_ref). This only rotates the Ea-k_ref ellipse; it does not touch the threshold.
- **Gap at the coldest temperature (removes the kink from the interior).** Define g15 = logit(f0) − logit(f*(15 C; Ea, …)), and sample (g15, other parameters) instead of (f0, …).
  - The "15 C takes off" boundary becomes the plane g15 = 0, instead of a curved surface in (f0, Ea).
  - On the take-off side (g15 > 0) the lag at 15 C is about (1/λ)·ln(c/g15) (see T §1), so sampling ln(g15) makes it nearly linear.
  - The no-take-off side (g15 < 0) is still a plateau. It is now one half-space that a sampler or profile can treat as a boundary rather than a fold. The mirrored (−g15) side can be sampled or profiled separately as a "no take-off at 15 C" model, with the two compared by evidence or likelihood ratio.
  - Use the coldest temperature, because take-off there fails first as Ea rises.
- **Take-off time at 15 C** (t15 = time for f to reach 0.5 at 15 C) as the parameter, with f0 recovered by 1-D root finding. This is closest to what the data measure. If take-off falls beyond the observation window, t15 > t_end and the likelihood is flat there; treat that region as right-censored, which states the problem honestly.
- **Priors under reparameterisation.** If you sample g15 or t15 but want to keep the stated prior on (f0, Ea), add log|Jacobian| to the log posterior. Otherwise you have changed the prior, which is a new model and must be labelled. The Jacobian of f0 → g15 at fixed Ea is 1/(f0(1 − f0)). The Jacobian of f0 → t15 must be computed numerically. The simplest honest choice is a prior directly on the interpretable parameter (e.g. t15), stated as an assumption.
- **The random effect (re10) adds its own funnel.** If the random effect is the timing shift with SD τ, sample the batch effects non-centred (z_i ~ N(0, 1), shift_i = τ·z_i). Centred hierarchical parameters with few groups make a funnel geometry that divergence-type diagnostics flag. Standard Stan practice was not re-fetched in this search; see Gaps.

### Gaps
- No published example was found that reparameterises a threshold ODE by the gap at the coldest temperature or by an onset time and then samples it. This is a reasoned extension, as in T.
- No numeric before/after sampler benchmark for Arrhenius centring was found.
- No source was fetched for the non-centred parameterisation guidance; it is standard Stan User's Guide material but not verified in this pass.

---

## 3. Smoothing the threshold: soft-plus or sigmoid relaxations and their bias

### Takeaway
Replacing a hard threshold with tanh, sigmoid or soft-plus makes the likelihood smooth and usable with gradients. It also removes jaggedness caused by the solver. The cost is a bias that depends on the steepness, so the relaxed model is a different model. Smooth only to enable gradients (HMC, gradient optimisers), then report results checked against the hard-threshold model. For gradient-free samplers (PT, SMC, stretch move), smoothing is not needed.

### Cited Findings
- An ODE with a step input smoothed by tanh gave a smooth, tractable likelihood even at mediocre solver tolerance, whereas without smoothing the likelihood showed "significant jagged biases". Too-loose forward solves can create "phantom" local optima. — ["Understanding the impact of numerical solvers on inference for differential equation models", arXiv:2307.00749](https://arxiv.org/pdf/2307.00749)
- Smoothing-based surrogate methods "often trade optimization stability for estimation bias". Surrogate dynamics show bias that depends on the hyperparameter even when optimisation converges (2026 preprint on discontinuous inputs, search-summary level). — [arXiv:2603.12965](https://arxiv.org/pdf/2603.12965)
- The differentiable Gillespie algorithm replaces the Heaviside function with a sigmoid of tunable steepness. The approximation is accurate only when steep enough, and steeper means harder gradients. — [arXiv:2407.04865](https://arxiv.org/pdf/2407.04865)
- Stan users report that softening a step with sigmoid or tanh "should work a bit better", but step-size adaptation can struggle with large curvature changes. Smoothing in a regression-discontinuity model still left some divergences. — [stan-users thread](https://groups.google.com/g/stan-users/c/Bn8-3v4q-Us); [Stan discourse thread](https://discourse.mc-stan.org/t/regression-discontinuity-with-discrete-latent-variable-advice-please/15894)

### Inferences
- **Where the kink actually comes from.** In the Gwanpua f-equation the take-off threshold is a dynamical separatrix (unstable equilibrium f*), not an explicit `if`. Smoothing therefore applies only where the code has explicit max/min/clip/step operations, or where it uses an event or penalty for "no take-off" (the sampler returns −inf or PENALTY outside valid regions). Those operations should be found and listed first.
  - The separatrix's logarithmic wall (T §1) is smooth in ln(gap) and needs reparameterisation, not smoothing.
  - The PENALTY/−inf walls in `fit.objective` are true discontinuities and are the more likely source of kinks seen by Laplace and finite differences.
- **Soft-plus form.** Replace max(0, x) with ε·ln(1 + exp(x/ε)). The maximum error is ε·ln 2, at x = 0. Choose ε so that this error is well below the resolution of the observations (for example, below 0.1 × measurement SE after mapping to the observable).
  - Then refit with ε halved twice (ε, ε/2, ε/4). If the posterior or profile for Ea moves by more than about 1-2 kJ/mol, the smoothing is biasing the answer.
  - This is the same step-halving logic O'Brien et al. use for solver step size (cited in T).
- **Annealing.** Start the optimiser or sampler at a larger ε and decrease it. The final reported result should use the smallest ε that is stable, or the hard model evaluated at the smoothed optimum.

### Gaps
- No paper was found that quantifies smoothing bias specifically for a threshold initial condition in an ODE.
- The 2026 preprint on smoothing bias was seen only in a search summary.

---

## 4. Frequentist intervals near boundaries and kinks

### Takeaway
Profile likelihood remains the right primary method, but the χ²₁ cut-off of 3.84 is often anti-conservative in small ODE datasets. In a 19-model study about half of parameters had intervals that were too small. Calibrate the cut-off with a parametric bootstrap of the likelihood-ratio statistic at the fit, and preferably also at a high-Ea truth (for example 90) to check behaviour on the ridge. Laplace/Wald and plain bootstrap intervals fail in small datasets and at kinks. Report one-sided intervals where the profile plateaus.

### Cited Findings
- **Tönsing et al. 2023, PLoS Comput Biol 19:e1011417 (19 published ODE benchmark models).** Procedure:
  - treat the MLE as truth and simulate 500 datasets on the original design;
  - refit each with all parameters free and with each parameter fixed at its MLE;
  - compare the empirical CDF of the likelihood-ratio (LR) statistic with χ²₁ in pp-plots.

  Results:
  - at the 95% level (3.84), about 50% of parameters were anti-conservative, and in most models at least a third were;
  - only 16.6% of parameters matched χ²₁ perfectly;
  - identifiable parameters and error-model parameters were the worst affected;
  - a Bartlett-type rescaling λ_BC = C·λ found a factor that corrected the 95% quantile for all but one parameter;
  - a distribution-free Cantelli bound gives a 95% cut-off of 7.16, almost double 3.84;
  - doubling the time points turned one fully anti-conservative model into perfect agreement.

  The authors conclude that finite-sample corrections to likelihood ratios are needed. — [Tönsing et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10550180)
- In small pharmacometric datasets (about 10 subjects), standard-error and bootstrap intervals were "not suitable". Profiling, Bayesian and SIR-based intervals performed best (search-summary level). — [Broeker & Wicha 2020](https://link.springer.com/content/pdf/10.1007/s10928-020-09682-4.pdf)
- Profile-Wise Analysis (Simpson & Maclaren 2023) carries profile-likelihood confidence sets for parameters through to predictions. Taking the union of the profile-wise prediction sets approximates the full likelihood-based prediction set. It is a frequentist workflow for ODEs with Gaussian and non-Gaussian noise. — [Simpson & Maclaren 2023, PLoS Comput Biol 19:e1011515](https://ideas.repec.org/a/plo/pcbi00/1011515.html)
- The approximate 95% profile interval uses the −1.92 log-likelihood (χ²₁/2) cut. — [Murphy, Maclaren & Simpson, arXiv:2307.01539](https://arxiv.org/pdf/2307.01539v2.pdf)
- Generalised likelihood profiles can be calibrated to reach the desired frequentist coverage (search-summary level). — [arXiv:2305.10710](https://ar5iv.labs.arxiv.org/html/2305.10710)
- Boundary mixtures (Chernoff, Self & Liang) are covered in T §3 and not repeated here.

### Inferences
- **Concrete calibration recipe for the Ea profile** (cost about 2 × 200-500 refits, using the existing optimiser):
  1. Fit the real data to get θ̂, including any random-effect SD.
  2. Simulate B = 200-500 datasets from θ̂ with the fitted noise model on the real design, including new random-effect draws if the random effect is in the model.
  3. For each dataset compute λ_b = 2[ℓ(θ̂_b) − ℓ(θ̂_b | Ea fixed at θ̂_Ea)].
  4. Use the 95% quantile of λ_b, not 3.84, as the profile cut-off.
  5. Repeat at a second truth on the ridge (Ea = 90 with the other parameters re-fitted under that constraint). If the quantiles differ a lot, use the larger, or invert a test at each Ea grid point (a "Neyman construction on the profile", the fully calibrated version).

  This uses synthetic data only to calibrate the method, never to refit the real estimate, so it matches the AGENTS.md rules if labelled.
- **Simulation-calibrated inflation of Laplace SDs** (the 1.3-2.2x ratio) is not recommended as a primary method. The ratio depends on Ea (worse on the ridge), so a single inflation factor would be under-calibrated where it matters most. If used at all, use it only as a secondary cross-check with the factor reported.
- **Where the profile plateaus above about 85 kJ/mol**, the honest report is a one-sided interval ("Ea ≥ L; upper end not bounded by the data within the bound U"). Do not quote a finite upper limit that comes from the box bound. If a prior is used, the Bayesian upper limit should be labelled "prior-determined".
- **The 18 kJ/mol low bias at truth 90** is what plateau censoring would produce: the optimiser stops at the edge of the take-off region. The bootstrap at truth 90 gives the bias directly. Report it as a known method property next to any high-Ea estimate. A bias-corrected estimate (the parametric-bootstrap mean shift) is possible but not reliable when the plateau is flat.

### Gaps
- The second half of Tönsing et al. (the final correction recommendation and the F-type alternatives) could not be read because the page was truncated.
- No study was found of profile intervals specifically at internal kinks, as opposed to boundaries; this repeats a gap in T.
- No published Neyman-construction profile for an ODE threshold model was found.

---

## 5. Diagnostics: split R-hat, ESS, multiple-chain checks, SBC

### Takeaway
Use Vehtari et al. (2021): rank-normalised, folded split R-hat < 1.01, bulk-ESS and tail-ESS > 400, at least 4 chains from dispersed starts, and rank plots. The current run (R-hat 1.55, ESS 379) fails all of these. For an ensemble sampler, the "chains" for R-hat should be independent ensembles, not walkers within one ensemble. SBC is affordable only with a reduced-budget sampler. The Stan settings (M = 999, J = 20 bins, N = 200 datasets) are a template that can be scaled down.

### Cited Findings
- **Vehtari, Gelman, Simpson, Carpenter & Bürkner (2021, Bayesian Analysis).**
  - Traditional R-hat fails with heavy tails or variance that differs across chains.
  - Use rank-normalised split R-hat plus a folded version computed on |θ − median|, and report the maximum of the two.
  - Accept a sample only if R-hat < 1.01 (the old cut-off was 1.1).
  - Run at least 4 chains from diverse starting points.
  - Require rank-normalised bulk-ESS > 400 and tail-ESS > 400, where tail-ESS is the minimum ESS of the 5% and 95% quantiles.
  - Split R-hat is reliable only if each split chain has an average ESS of at least 50.
  - Use per-chain rank plots, which should be uniform, instead of trace plots, and check that ESS grows roughly linearly with draws.

  — [Vehtari et al. 2021, arXiv:1903.08008](https://arxiv.org/html/1903.08008v5)
- **Simulation-based calibration (Stan User's Guide).**
  - Draw θ from the prior, simulate y, fit, and compute the rank of the true value among M posterior draws (0..M); the ranks are uniform if the method is calibrated.
  - The example uses M = 999, J = 20 bins (50 expected per bin) and N = 200 datasets, with a χ² test on J − 1 degrees of freedom.
  - Thin until ESS ≈ the retained draws: double the iterations until ESS ≥ M, then thin to M. Aim for at least 5 expected per bin.

  — [Stan User's Guide, SBC](https://mc-stan.org/docs/stan-users-guide/simulation-based-calibration.html); [Talts et al. 2018](https://arxiv.org/pdf/1804.06788.pdf)
- Ballnus et al. classify a run as representative using Geweke and Gelman-Rubin-Brooks diagnostics over groups of runs. They penalise fast but non-exploring runs by multiplying ESS/s by exploration quality. — [Ballnus et al. 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5482939)
- Hogg & Foreman-Mackey recommend the integrated autocorrelation time for ensemble samplers (cited in T).

### Inferences
- **R-hat for ensemble samplers.** Walkers in one stretch-move ensemble update against each other, so they are not independent chains. Computing R-hat across walkers is not what Vehtari et al. assume. Run ≥ 4 independent ensembles (different seeds and dispersed starts: different multistart optima plus prior draws). Compute R-hat and ESS on the ensemble-mean trace, or on one walker per ensemble, and also report the autocorrelation time. Running to 50 × τ is the emcee convention; this was not re-verified in this search.
- **Minimum acceptance check for the Momotaro run:**
  - max folded and rank R-hat < 1.01 for Ea, the random-effect SD and f0/gap;
  - bulk- and tail-ESS > 400;
  - the Ea median stable across the second halves of the chains;
  - all ensembles agreeing on the fraction of mass above 85 kJ/mol (a direct ridge-exploration check).
- **Small SBC that fits the budget.** Use N = 50-100 prior draws, each with a reduced tempered-SMC or PT run (for example M = 99 thinned draws and J = 10 bins). Check the ranks of Ea, the random-effect SD and the gap.
  - A ∩-shaped histogram for Ea means the posterior is too wide, and a ∪-shape means too narrow. These are common readings of SBC plots but are not stated in the Stan page fetched here.
  - Skew towards high ranks at high-Ea truths means the posterior sits too low, which is the 18 kJ/mol bias pattern.
  - Use the SBC as a method check on synthetic data only, labelled as such (AGENTS.md).
  - For the profile method, the frequentist analogue is coverage over 50-100 synthetic datasets at Ea = 59 and 90 (section 4).
- **Laplace as a diagnostic, not an interval.** Report the ratio of profile width to Laplace width per parameter. Ratios above about 1.3 mark where Laplace should not be used. The current 1.3-2.2x already meets that criterion for Ea.

### Gaps
- Talts et al.'s own guidance on the number of SBC replications was not found. The Stan example values (N = 200) are a template, not a rule.
- The mapping of SBC histogram shapes to over- or under-dispersion was not confirmed in a fetched source.
- No source was found on applying Vehtari's R-hat to affine-invariant ensemble samplers specifically.
