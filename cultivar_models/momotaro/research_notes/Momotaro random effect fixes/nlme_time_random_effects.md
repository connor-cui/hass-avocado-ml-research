# Random time-scale, time-shift and initial-state random effects in NLME ODE models with very few groups

Context: a 5-state ripening ODE, with Ea estimated from 8 digitised ethylene series (about 150 points: one lot each at 15, 20 and 25 C, plus 5 traces from one experiment). The current fix is a per-series log time-scale lt_i ~ N(0, tau^2) with tau fixed, fitted by joint penalised MAP, with a profile likelihood for Ea. It partly absorbs additive lags (coverage 7/12, Ea bias about -6 kJ/mol) and per-lot initial-maturity offsets (coverage 8/12).

What is not repeated here: SITAR basics (size/tempo/velocity, the `sitar` package) are in `../Ethylene model identifiability methods/alternative_models.md`. Threshold geometry (lag about (1/lambda) ln(c/g)) and the log-gap reparameterisation u = ln(f0 - f*) are in `../Ethylene model identifiability methods/threshold_ode_inference.md`.

Search budget: about 18 tool calls. Several primary full texts (Lindstrom 1995, Gelman 2006, Simpson et al. 2017) could not be retrieved; their claims below rest on abstracts and secondary sources, flagged where it matters.

## 1. Time-warping / curve registration in mixed models: how lag and rate are parameterised jointly

### Takeaway
Statistical curve registration (Lindstrom's shape-invariant model, SITAR) puts a horizontal shift and a log horizontal scale on the time axis as mean-zero random effects, fitted by Laplace/nlme. Pharmacometrics models lag either as a hard ALAG with IIV, which is numerically fragile, or as a smooth delay (transit compartments), which is the recommended alternative. For an autonomous ODE, the smooth analogue of a random time shift is a random initial state on the reference trajectory. In this model that means a random log-gap u_i.

### Cited Findings
- Lindstrom (1995, *Stat Med* 14(18), doi 10.1002/sim.4780141807) introduced a self-modelling (shape-invariant) model with a free-knot spline shape function. It reduces the parameter count by treating each individual's shift and scale parameters as random effects instead of per-subject fixed parameters. — [zendy abstract listing](https://zendy.io/title/10.1002/sim.4780141807)
- Citing work describes the Lindstrom-type transformation as vertical shift and scale plus horizontal (time) shift and scale. Estimation is approximate ML via Laplace approximations and the nlme algorithm, as implemented in `sitar`. — [arXiv 2603.11728](https://arxiv.org/html/2603.11728v1)
- Altman & Villarreal replace the free-knot spline with a penalised regression spline and fit with an iterative two-step algorithm. For identifiability they constrain the fixed effects of the shift/scale parameters to zero, the mixed-model version of making each parameter sum to zero across units. — [Cornell eCommons](https://ecommons.cornell.edu/server/api/core/bitstreams/ab473a5e-be3d-4c23-a617-8f0511c75898/content)
- The shape-invariant model is inherently non-identifiable: a different shape function plus different shifts and scales can give identical curves. One fix takes the first unit as reference (shift = 0, scale > 0). — [Vimond, arXiv 1010.0796](https://arxiv.org/pdf/1010.0796)
- A co-clustering shape-invariant model optimises the time scale on the log scale "to avoid identifiability issues". It argues that random effects that borrow information across curves make the approach work even with short, irregular, sparsely sampled series. — [arXiv 2104.03083](https://arxiv.org/pdf/2104.03083)
- Pharmacometrics (Savic et al. 2007, *JPKPD*): across four drugs fitted in NONMEM, an analytical transit-compartment model described the delayed absorption phase better than a lag-time model. It was the suggested alternative when lag models fit poorly or were numerically unstable. — [Springer](https://link.springer.com/doi/10.1007/s10928-007-9066-0)
- NONMEM ALAG handles a simple absorption delay. Distributed delays are better handled with transit compartments or delay differential equations. — [ProQuest tutorial](https://www.proquest.com/docview/3229695263)
- Monolix: Tlag can be declared as an individual parameter (phi_i = phi_pop + beta*c_i + eta_i) and mapped to ALAG. This was used with SAEM in Monolix 3.1. — [PAGE 2009 poster](https://www.page-meeting.org/pdf_assets/6754-PAGE2009_RS_v3.pdf); [Lixoft demo](https://lixoft.com/wp-content/uploads/2020/03/2019_demo_Remifentanil_.pdf)

### Inferences
- **Why the current time-scale random effect only partly works (reasoned, not from a source).** A time scale stretches the whole curve about t = 0. Onset time and peak width therefore move together, in proportion. An additive lag moves onset but leaves peak width unchanged. A per-lot maturity (gap) offset does the same, because lag is about (1/lambda) ln(c/g): a change in ln g moves onset by about d(ln g)/lambda(T) and leaves the post-onset shape alone. Data generated with shifts can be matched by a scale only by distorting width. The remaining misfit is then absorbed by the fixed effects, Ea included, which is consistent with the -6 kJ/mol bias.
- **Time shift equals initial-state offset for an autonomous ODE.** At constant temperature the ODE is autonomous. Shifting a trajectory by L in time is therefore the same as starting it from the state the reference trajectory reaches at time -L. A random log-gap u_i = ln(f0_i - f*(T)) (or a random pre-climacteric state) is the smooth, physically meaningful version of a random time shift. It needs no clipping of (t - lag) at 0, and it is already the recommended fixed-effect parameterisation in `threshold_ode_inference.md`. In the exponential take-off phase the equivalence is exact: x0*exp(r t) = exp(r(t - L)) with L = -ln(x0)/r.
- **A joint lag-plus-rate parameterisation in the SITAR style** would be: per-series log time-scale lt_i (velocity) plus per-series log-gap offset du_i (tempo/maturity), both mean-zero, and a log-scale amplitude only if peak heights differ across lots. This is the minimal shape-invariant structure mapped onto the ODE, not a new biological pathway.

### Gaps
- Lindstrom (1995) and Lindstrom & Bates (1990) full texts were not retrieved, so their stated identifiability conditions and number of subjects could not be checked.
- No published example was found that uses an initial-state or log-gap random effect explicitly as a smooth substitute for a time-shift random effect in a threshold ODE. That equivalence is derived here, not cited.

## 2. Identifiability of lag vs rate vs initial-state random effects with sparse curves and few groups

### Takeaway
Empirical pharmacometric experience says random effects on lag are often not supported, and lag delays are hard to separate from other delays with sparse sampling. No formal result was found for 5-10 groups. Separability depends on each curve having information on both onset timing (points before and during take-off) and post-onset shape (rise and peak width).

### Cited Findings
- In a maraviroc PK/PD analysis (SAEM, Monolix) across 50 replicate runs, a lag-time model without IIV on the lag was selected in 48 (96%), versus 4 (8%) for the version with IIV on lag. The authors note that with that sampling design it was difficult to separate the viral-dynamics delay from a PK distributional or receptor-signalling delay. — [PMC3020311](https://pmc.ncbi.nlm.nih.gov/articles/PMC3020311); [table](https://pmc.ncbi.nlm.nih.gov/articles/PMC3020311/table/Tab1)
- A published transit-compartment model estimated IIV on mean transit time with a relative standard error of 75%, i.e. very imprecise. — [PMC5487625 table](https://pmc.ncbi.nlm.nih.gov/articles/PMC5487625/table/T2)
- Shape-invariant models need constraints (mean-zero random effects or a reference unit) because the common shape can absorb shifts and scales. — [arXiv 1010.0796](https://arxiv.org/pdf/1010.0796); [Altman & Villarreal](https://ecommons.cornell.edu/server/api/core/bitstreams/ab473a5e-be3d-4c23-a617-8f0511c75898/content)
- Identifiability of shift-plus-scale deformations of a base shape can be restored "under some additional conditions". This is stated in a Bayesian shape-invariant-model identifiability paper; the conditions were not read. — [arXiv 1302.2044](https://arxiv.org/pdf/1302.2044)

### Inferences
- **What separates the three effects in this model (reasoned):**
  - *Rate* (lt_i) changes onset time and peak width/rise slope together.
  - *Shift / initial maturity* (du_i) changes onset time only.
  - *Amplitude* changes height only.
  - With onset time t_on about L_i + c*exp(-lt_i), a series that shows only the onset (few points on the rise, no peak) gives one number for two random effects: shift and rate are then aliased, and only the prior (tau) splits them. A series needs at least 2-3 points on the rise or around the peak, plus at least 1-2 pre-onset baseline points, before lt_i and du_i are separately informed. That is a practical checklist to apply to each digitised trace; it is not a published threshold.
  - Where the 8 traces lack peak-shape information, use a single random effect per series (shift/log-gap if lags dominate, scale otherwise). Do not use two.
- **Confounding with temperature.** With one lot per temperature at 15/20/25 C, a lot-level random effect on a temperature-only series is aliased with the temperature effect (Ea). Only the prior SD tau separates them. The 5-trace experiment is the only source of information on between-series spread. The Ea interval therefore depends strongly on tau, which is why tau's handling (section 3) and its integration (section 4) matter more than the exact random-effect form.
- **Model comparison with 8 series** should be by the simulation-based coverage already in use, with leave-one-series-out prediction as a secondary check. Information criteria for variance components on the boundary (tau = 0) are unreliable.

### Gaps
- No formal identifiability analysis of joint lag + rate + initial-state random effects with 5-10 groups was found.
- The conditions in arXiv 1302.2044 were not read.
- No published rule for "number of points before onset" was found.

## 3. Fixed vs estimated tau with few groups; priors for random-effect SDs

### Takeaway
With about 8 groups, variance components are estimated with downward bias and frequent boundary (singular) fits. Fixed-effect estimates and coverage are much less affected. Standard advice is either to treat tau as a nuisance with a weakly informative prior (half-normal, half-t/half-Cauchy, or an exponential PC prior) and integrate over it, or to fix it from external information and show sensitivity to that choice.

### Cited Findings
- Gelman (2006, *Bayesian Analysis* 1(3):515-534): priors on hierarchical variance parameters strongly affect inference when the number of groups is small or the group-level variance is near zero. The half-t family, with the half-Cauchy as a special case, is proposed as weakly informative for that setting. — [doi 10.1214/06-BA117A](https://doi.org/10.1214/06-BA117A)
- Secondary sources disagree on the uniform-on-sigma threshold attributed to Gelman: "at least 5 groups" for a uniform prior, versus "at least 3 groups" for a proper posterior. The primary text could not be retrieved to settle this. — [Dunson lecture deck](https://david-dunson.github.io/decks/anova_05_deck.html); [bang ANOVA vignette](https://cran.r-project.org/web/packages/bang/vignettes/bang-c-anova-vignette.html)
- PC priors (Simpson, Rue, Riebler, Martins & Sørbye 2017, *Statistical Science* 32(1)) penalise departure from a base model; for a Gaussian random effect the base model is sigma = 0. The resulting prior on sigma is exponential, calibrated by P(sigma > U) = alpha, which gives rate lambda = -ln(alpha)/U. It shrinks towards zero variance. — [Project Euclid](https://projecteuclid.org/journals/statistical-science/volume-32/issue-1/Penalising-Model-Component-Complexity--A-Principled-Practical-Approach-to/10.1214/16-STS576.pdf); [Fuglstad et al., arXiv 1902.00242](https://arxiv.org/pdf/1902.00242)
- Bolker: if fewer than about 5 levels of a grouping factor are sampled, strongly consider treating it as fixed. The GLMM FAQ suggests at least 5-6 levels for a random effect. — [Bolker 2015 excerpt](https://ms.mcmaster.ca/~bolker/misc/random_effects.htm); [r-sig-mixed-models 2010](https://stat.ethz.ch/pipermail/r-sig-mixed-models/2010q1/003552.html)
- Gomes (2022, *PeerJ*): 10,000 simulated LMM datasets per scenario, with 3, 5 or 10 levels and N = 30/60/120, fitted by REML.
  - All random-effect variance estimates were underestimates, worse with fewer levels and smaller N.
  - Singular fits increased with fewer levels.
  - Fixed-effect slopes were nearly unbiased, with coverage near 0.95 that depended more on N than on the number of levels.
  - Conclusion: fewer than 5 levels can be acceptable when the grouping factor is a nuisance and fixed effects are the target. — [PMC8784019](https://pmc.ncbi.nlm.nih.gov/articles/PMC8784019)
- In small pharmacometric datasets (5-10 subjects), estimates of random-effect parameters showed significant bias and imprecision regardless of estimation method or level of IIV (Pradhan et al. 2017, as summarised in search results; full text not read). — [BMC Med Res Methodol](https://bmcmedresmethodol.biomedcentral.com/track/pdf/10.1186/s12874-017-0427-0)
- Stan practice: hierarchical posteriors often form a "funnel" in (sigma, eta), and non-centred parameterisation is the usual fix for data-poor groups. Centred posteriors can be bimodal when the data suggest more between-group variance than the prior. — [Stan workshop class 5](https://mc-stan.org/workshops/dec2017/class-5.pdf); [Stan discourse](https://discourse.mc-stan.org/t/funnel-transformed-to-unconstrained-space/8684/8)

### Inferences
- **Do not estimate tau by maximising the joint penalised objective.** With tau free, the joint density is unbounded as tau goes to 0 with all lt_i = 0. Joint MAP collapses the random effects, which is the classic reason h-likelihood needs an adjusted profile for variance components (see section 4). Fixing tau, as the project does now, avoids that failure.
- **Three defensible options with 8 series, in increasing cost:**
  1. *Fixed tau from external information, with a sensitivity band.* Anchor tau to the spread of the 5 traces in the one replicated experiment, or to literature lot-to-lot timing variation. Report the Ea profile at tau/2, tau and 2*tau. Earlier project work (5g) already found tau too small hurts coverage (5/8), while a matched or 2x tau covers 7/8. That matches the general pattern that an underestimated tau gives intervals that are too narrow.
  2. *Marginal (Laplace) estimation of tau with a weakly informative prior.* For example, half-normal(0, s) on tau, with s chosen so that tau = s means about exp(s)-fold rate variation (or, for a shift RE, s days). This gives an MAP of the Laplace-marginal posterior, not of the joint density.
  3. *Full Bayesian over tau* with a half-normal or PC prior (exponential with P(tau > U) = 0.05, U = a large plausible log-rate spread such as ln 2), non-centred lt_i. This propagates tau uncertainty into Ea. It is the best-covering option in the small-n comparison in section 4.
- **Prior choice for tau with about 8 groups.** A half-normal or exponential (PC) prior with a physically calibrated scale is preferable to a half-Cauchy here. The heavy Cauchy tail lets tau grow large enough to let lot effects absorb the temperature effect entirely, given the confounding in section 2. This is a judgement, not a cited result. Report prior sensitivity.

### Gaps
- Gelman (2006) full text was not accessible (403 / empty), so its exact group-count recommendations remain unverified.
- No study was found that quantifies tau-estimation bias specifically for NLME ODE models with about 8 groups.

## 4. Joint MAP / h-likelihood vs Laplace marginal vs full integration for interval coverage with few groups

### Takeaway
Joint maximisation over fixed and random effects (Henderson, h-likelihood, penalised MAP) gives good random-effect predictions but not ML variance components. In nonlinear models it also omits the 0.5*log det(H) term of the Laplace marginal, which can bias fixed effects that interact with the random effects. With 10 or fewer subjects, Wald SEs and bootstrap under-cover variability parameters. Log-likelihood profiling and Bayesian intervals came close to nominal coverage. The cheap upgrade from the current method is a profile of the Laplace marginal likelihood (add 0.5*log det of the 8 per-series curvatures); full Bayes is the reference.

### Cited Findings
- Henderson's joint density gives fixed-effect and random-effect estimates but cannot give MLEs of variance components. The same holds for the Lee-Nelder h-likelihood. A modified h-likelihood adds a correction term so that joint maximisation yields MLEs, but only for a suitable random-effect scale; for arbitrary scales it holds only asymptotically. — [arXiv 2207.09891](https://arxiv.org/pdf/2207.09891); [arXiv 2310.09955](https://arxiv.org/pdf/2310.09955)
- In an h-likelihood analysis of an HIV-dynamics NLME (ODE) model, the estimators were slightly biased, and a parametric bootstrap made the bias negligible. — [arXiv 1002.0425](https://arxiv.org/pdf/1002.0425)
- TMB (Kristensen et al. 2016) defines u_hat(theta) = argmin_u f(u, theta), the joint mode of the random effects, and H(theta) = the Hessian of f in u at u_hat. Its Laplace marginal is L*(theta) = (2 pi)^(n/2) det(H)^(-1/2) exp(-f(u_hat, theta)), so the objective is f(u_hat, theta) + 0.5 log det H(theta) + const. Fixed-effect uncertainty comes from the delta method on the Laplace marginal Hessian. The paper notes regularity conditions on f are required but does not discuss them. — [Kristensen et al., arXiv 1509.00660](https://ar5iv.labs.arxiv.org/html/1509.00660)
- TMB's `checkConsistency` tests whether the approximate marginal score is centred, i.e. whether the Laplace approximation is adequate for parameter estimation. — [TMB reference manual](https://mirror.linux.duke.edu/pub/cran/web/packages/TMB/TMB.pdf)
- Broeker & Wicha (2020, *JPKPD*) compared SE, bootstrap, log-likelihood profiling (LLP), Bayesian (MCMC/NUTS) and SIR variants. Design: 2-compartment PK, IIV variance 0.1 on CL and V1, 5/10/50 subjects, 1000 datasets each, FOCE-I estimation, judged against SSE reference intervals.
  - At 10 subjects: SE coverage 90.9% (structural) / 76.8% (IIV); bootstrap 90.6% / 74.6%; LLP 93.9% / 92.9%; LLP-SIR 91.9% / 88.8%.
  - Bayesian coverage was the highest overall (86.3-98.0%).
  - At 5 subjects: CL coverage was below 90% for every method except Bayesian (93.5-93.6%).
  - Recommendation: avoid SE and bootstrap with 10 or fewer subjects; use LLP or Bayesian. — [PMC7289778](https://pmc.ncbi.nlm.nih.gov/articles/PMC7289778)
- With few subjects, linearisation methods (FOCE-I, Laplace) failed to converge and gave significantly biased estimates as model complexity grew (Pradhan et al. 2017, per search summary). — [BMC Med Res Methodol](https://bmcmedresmethodol.biomedcentral.com/track/pdf/10.1186/s12874-017-0427-0)
- SAEM gave smaller biases and RMSEs than FOCE for almost all parameters in a 1000-trial simulation (Panhard & Samson 2008, per search summary; full text not read). — [PMC2722900](https://pmc.ncbi.nlm.nih.gov/articles/PMC2722900)
- In a 2026 preprint on SAEM, asymptotic SEs under-covered variance terms and conditional bootstraps did better, but no method kept nominal coverage as residual error grew. — [arXiv 2605.02534](https://arxiv.org/html/2605.02534v1)
- With lag parameters carrying between-subject variability, Laplace/FOCE breaks down. The individual likelihood is non-differentiable, the gradient is undefined at kinks, and multiple local minima make the objective erratic. Exact methods or smooth delay (transit/DDE) formulations are recommended. — [Noack, Mogensen & Ivaturi, PAGE 2023](https://www.page-meeting.org/Abstracts/on-the-error-of-the-laplace-approximation-when-lags-and-duration-parameters-have-between-subject-variation/)
- In GAMMs the Laplace approximation can be inaccurate for smoothing/variance parameters, with bias and falling coverage. — [arXiv 2501.13797](https://ar5iv.labs.arxiv.org/html/2501.13797)

### Inferences
- **What the current method is.** Joint penalised MAP with tau fixed, profiled over Ea, is a profile of the h-likelihood: for each Ea, minimise SSE/sigma^2 + sum lt_i^2/tau^2 over the other fixed effects and lt_i.
  - In a linear Gaussian mixed model with known variances, this joint maximisation gives the same fixed-effect estimate as marginal ML (Henderson's mixed-model equations give GLS/BLUP). This is a standard result, not re-verified in this session.
  - In a nonlinear ODE, the curvature H_ii of each series' objective in lt_i depends on Ea and the other fixed effects. The missing 0.5*sum log H_ii term then varies along the Ea profile and can shift the optimum and change the interval width.
  - Joint MAP also treats lt_i as known at its conditional mode, which ignores random-effect uncertainty. That narrows intervals, the same direction as SE/bootstrap under-coverage in Broeker & Wicha.
- **Cheap correction 1: profile of the Laplace marginal.** Each lt_i (or u_i) affects only series i, so H is diagonal (8 x 8, or block-diagonal with 2 x 2 blocks if two random effects per series). The Laplace objective is:
  `obj(theta) = min_u [ SSE(theta,u)/(2 sigma^2) + sum u_i^2/(2 tau^2) ] + 0.5 * sum_i log H_ii(theta)`
  - Each H_ii is a 1-D second derivative, cheap to get by finite differences at the inner optimum (use a step-size check, as in `threshold_ode_inference.md`).
  - Profile Ea on this objective with a chi-square(1) cut-off.
  - This is valid only if the random effect enters smoothly. A clipped (t - lag)+ shift violates that (Noack et al.); the log-gap random effect does not.
- **Cheap correction 2: profile-likelihood intervals calibrated by simulation.** The project already runs synthetic coverage studies. Use the observed coverage to choose the profile cut-off (for example, the threshold that gives 95% coverage in the matched synthetic scenarios). This is the parametric-bootstrap calibration used in the h-likelihood HIV paper. With only 8-12 replicate scenarios per cell, report the Monte Carlo uncertainty of coverage, as already set out in `validation_metrics.md`.
- **Reference: full Bayes.** Use NUTS with non-centred random effects and a half-normal or PC prior on tau. Broeker & Wicha found Bayesian intervals the most robust at 5-10 subjects, slightly conservative. The project has 8 series and a costly ODE, so this is the expensive option; a short run on the final model is worthwhile as a check on the Laplace-profile interval.
- **Few-group corrections such as REML or Kenward-Roger** have no standard NLME-ODE version. The practical substitutes are Laplace marginal (or adjusted profile h-likelihood), simulation-calibrated profiles, and Bayesian integration. All three are feasible with 8 series and 150 points. Methods needing many groups (sandwich/robust SEs, nonparametric bootstrap over series, estimating random-effect correlation matrices) should be avoided: with 8 series, resampling series rarely reproduces the temperature design.

### Gaps
- No study compared joint-MAP vs Laplace-marginal profile coverage for a fixed effect in an ODE NLME with about 8 groups. The size of the log-det correction for this model has to be checked numerically.
- Pradhan et al. 2017 and Panhard & Samson 2008 were cited from search summaries only; their numbers were not checked against full texts.

## 5. Practical software patterns (Stan, nlmixr2, Monolix, TMB) for ODE NLME with time-shift random effects

### Takeaway
All major tools support a random lag (Monolix Tlag, nlmixr2 `lag(cmt)` with eta, NONMEM ALAG). Pharmacometric evidence is that random lags are numerically fragile under Laplace/FOCE, and the recommended alternatives are smooth delays (transit compartments) or exact/SAEM/MCMC estimation. In Stan, time arguments of ODE solvers were historically restricted to data, so shifts are coded inside the right-hand side or through initial states. TMB and Stan both suit an 8-series model where the random effects enter smoothly.

### Cited Findings
- nlmixr2est's test suite includes a warfarin ODE model with `tlag` = log-scale typical value + eta and `lag(depot)`, fitted by FOCEi. — [nlmixr2est test-lag.R](https://rdrr.io/cran/nlmixr2est/src/tests/testthat/test-lag.R)
- rxode2: `lag(cmt) =` is the same as `alag(cmt) =`, an event-time modifier, not an arithmetic lag of a covariate. Non-normal random-effect distributions can be built by transforming a standard normal latent eta through an inverse CDF. — [rxode2 syntax vignette](https://nlmixr2.r-universe.dev/rxode2/doc/rxode2-syntax.html)
- Monolix: Tlag can be an individual parameter with a random effect under SAEM. — [PAGE 2009 poster](https://www.page-meeting.org/pdf_assets/6754-PAGE2009_RS_v3.pdf)
- Laplace/FOCE with IIV on lag/duration gives erratic objectives and local minima; use exact methods or transit/DDE formulations. This was demonstrated in Pumas and NONMEM. — [Noack et al., PAGE 2023](https://www.page-meeting.org/Abstracts/on-the-error-of-the-laplace-approximation-when-lags-and-duration-parameters-have-between-subject-variation/)
- Transit-compartment absorption was the stable alternative to lag-time models. — [Savic et al. 2007](https://link.springer.com/doi/10.1007/s10928-007-9066-0)
- Stan (User's Guide 2.18): the ODE initial time had to be data, and a moderator stated the time arguments could not be parameters. The guide notes the integrator can step over discontinuities in the right-hand side, with possible accuracy loss near them, and gives an `if (t < t_lag) return 0;` lag example. — [Stan User's Guide 2.18](https://mc-stan.org/docs/2_18/stan-users-guide/coding-an-ode-system.html); [Stan discourse](https://discourse.mc-stan.org/t/unknown-time-parameter-of-ode-system/1009)
- TMB: the user writes the joint negative log-likelihood. TMB computes the Laplace marginal with automatic differentiation and gives delta-method SEs; `checkConsistency` assesses the Laplace approximation. — [Kristensen et al.](https://ar5iv.labs.arxiv.org/html/1509.00660); [TMB manual](https://mirror.linux.duke.edu/pub/cran/web/packages/TMB/TMB.pdf)

### Inferences
- **Handling non-smooth shifts (reasoned from the sources above).**
  1. Best: avoid them. For an autonomous ODE, use an initial-state or log-gap random effect, which shifts the trajectory smoothly.
  2. If an explicit lag is wanted, use a smooth delay: a small chain of transit compartments feeding the climacteric state (mean delay random), or a softplus clip (t - L)_soft = s*log(1 + exp((t - L)/s)) with small s. Both keep gradients defined for Laplace and HMC.
  3. Never put a hard `max(t - L, 0)` inside a Laplace/FOCE or finite-difference fit.
- **Pattern for the current Python setup** (no new packages needed):
  - Keep the scipy ODE solver.
  - Make u_i (log-gap) or L_i an extra per-series parameter in the inner optimisation.
  - Add the 0.5*sum log H_ii term with finite differences for the Laplace-marginal profile.
  - Use the existing synthetic-coverage harness to calibrate.
  - A Stan or TMB reimplementation is only needed for the full-Bayes check.
- With about 8 series, SAEM (Monolix/nlmixr2) has no clear advantage over Laplace-marginal or Bayes. Its stochastic E-step is designed for many subjects, and its population-variance estimates would rest on 8 draws. This is a judgement, not a cited result.

### Gaps
- Whether current Stan (2.26+ `ode_rk45`/`ode_bdf` interface) allows parameter-valued t0 or output times was not verified. The cited restriction is from the 2.18 docs and may be outdated.
- No Monolix documentation was retrieved on the exact Tlag random-effect syntax or on smooth-lag options in current versions.
- No worked Stan or TMB case study of a time-shift random effect in an ODE NLME was found.
