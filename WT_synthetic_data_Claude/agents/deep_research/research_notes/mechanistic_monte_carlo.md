# Monte Carlo parameter sampling of a mechanistic ethylene-ripening ODE model to generate synthetic trajectories

Scope: fact-check notes for plain-language notebook text describing the method. The cherry-tomato fit uses a five-state ODE system taken from Gwanpua, Qian & East (2018). Three rate parameters get log-normal multipliers exp(z), z ~ N(0, (ln 1.25)^2), with a hard box of x/÷1.5 around the fit. The method runs 256 pilot draws, simulates them with LSODA and screens them. If at least 30 pass, it fits a multivariate normal to the accepted log-multipliers and draws 256 more under the same screen.

Label key used below: **[RESULT]** = a finding reported in a source; **[CONVENTION]** = standard practice or a modeling choice, not a demonstrated result; **[COMPUTED]** = arithmetic done for these notes (Python, `math.erf`); **[INFERENCE]** = my reasoning, not a sourced claim.

Base model reference: Gwanpua, S.G., Qian, Z. & East, A.R. (2018) "Modelling ethylene regulated changes in 'Hass' avocado quality", *Postharvest Biology and Technology* 136:12–22, doi:10.1016/j.postharvbio.2017.10.002. The DOI is confirmed by a library catalogue record ([CAS catalogue](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........22cf99b3a583f2d12a4558f2d4428872)) and resolves to Elsevier PII S0925521417306075 (the publisher page itself did not render). The record describes an autocatalytic ethylene production model linked to softening and skin colour, calibrated at 5, 10 and 20 °C in air or 1 or 10 µL/L ethylene. Note: the paper is NOT doi 10.1016/j.postharvbio.2017.10.007.

---

## 1. Justification for sampling-based parameterization / Monte Carlo ensembles; feasibility screens; log-normal priors for positive rate constants

### Takeaway
Sampling many parameter sets, simulating each one and keeping those that pass physical or data-based screens is an established practice in kinetic modeling ("ensemble modeling", Monte Carlo kinetic-model construction). It exists because parameters are poorly known, not because the method finds the true values. Log-normal multipliers are the standard way to perturb positive rate constants. With σ = ln 1.25, about 68% of draws fall within x/÷1.25 and about 95% within x/÷1.55 of the fitted value.

### Cited Findings
- **[RESULT]** Saa, P.A. & Nielsen, L.K. (2017) "Formulation, construction and analysis of kinetic models of metabolism: A review of modelling frameworks", *Biotechnology Advances* 35(8):981–1003, doi:10.1016/j.biotechadv.2017.09.005. It reviews kinetic formalisms, statistical methods for parameter inference and recent computational frameworks. It notes that mechanistic kinetic models remain uncommon because their parameters are hard to determine. Its keywords include "Monte Carlo simulation" and "Parameter estimation". — [DTU Orbit record](https://orbit.dtu.dk/en/publications/formulation-construction-and-analysis-of-kinetic-models-of-metabo/). (Only the abstract and metadata were verified, not the full-text sampling sections.)
- **[RESULT]** Tran, L.M., Rizk, M.L. & Liao, J.C. (2008) "Ensemble Modeling of Metabolic Networks", *Biophysical Journal* 95(12):5606–5617, doi:10.1529/biophysj.108.135442. The authors build an ensemble of models that share one mechanistic structure but sample kinetics within the thermodynamically allowed space. Members are then screened against perturbation data, so the ensemble "converges to a smaller set of models" and becomes more predictive if the framework is approximately right. — [PMC2599852](https://pmc.ncbi.nlm.nih.gov/articles/PMC2599852). This is the closest precedent for "sample, then screen for feasibility".
- **[RESULT]** Gutenkunst et al. (2007) found that collective fits "can often yield tight predictions with loose parameters". They recommend focusing on prediction quality and uncertainty analysis rather than parameter precision. This is a rationale for ensembles over single best-fit parameter sets. — [PLoS Comput Biol 3(10):e189](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.0030189)
- **[RESULT]** Gutenkunst et al. analysed sensitivities with respect to **log-parameters**. That makes a multiplicative (log-scale) perturbation the natural scale for rate constants. — same source.
- **[RESULT/CONVENTION]** Limpert, E., Stahel, W.A. & Abbt, M. (2001) "Log-normal Distributions across the Sciences: Keys and Clues", *BioScience* 51(5):341–352, doi:10.1641/0006-3568(2001)051[0341:LNDATS]2.0.CO;2. It introduces the "x/" (times-or-divided-by) sign as the multiplicative counterpart of "±", with the multiplicative standard deviation s* = exp(σ). — [ETH brochure / search summary](https://stat.ethz.ch/~stahel/lognormal/lnboard/brochure.html); [statpower PDF copy](https://www.statpower.net/Content/MLRM/Readings/LimpertStahelAbt2007.pdf). (The exact text of the s* definition was not re-read in this session; this is the paper's well-known framing.)
- **[RESULT]** Wendering & Nikoloski (2026) describe surrogate-training datasets "made by sampling parameters ... and simulating the mechanistic model" (e.g., a C4 photosynthesis example that samples parameters and simulates response curves). This is a current plant-science description of the same generate-by-sampling idea. — [J Exp Bot, erag400](https://academic.oup.com/jxb/advance-article/doi/10.1093/jxb/erag400/8762412)
- **[COMPUTED]** σ = ln 1.25 = 0.2231. Since z ~ N(0, σ²), the multiplier m = exp(z) has median 1. Its mean is exp(σ²/2) = 1.025, so the mean is about 2.5% above the fit even though the median sits exactly at the fit.
  - ±1σ (68.3%): m in [0.80, 1.25], exactly x/÷1.25 (note 1/1.25 = 0.80).
  - ±1.96σ (95%): m in [0.646, 1.549], i.e., x/÷1.55.
  - ±2σ (95.4%): m in [0.64, 1.5625].
- **[COMPUTED]** Hard box x/÷1.5: ln 1.5 / ln 1.25 = 1.817σ. Under the untruncated pilot normal, P(one parameter inside) = 0.931, so about 6.9% of single-parameter draws would fall outside. For three independent parameters, P(all inside) = 0.931³ = 0.806, so about 19% of pilot draws hit the box on at least one parameter. Text should not say the box "rarely" acts. Whether out-of-box draws are clipped, redrawn or rejected changes the shape: clipping piles mass on the boundary, while rejection or redrawing truncates the distribution. Check the code.
- **[INFERENCE]** Multiplicative symmetry: exp(z) and exp(−z) are equally likely, so "×1.25" and "÷1.25" have equal probability. A rate can never become ≤ 0, which suits positive rate constants. An additive ±25% normal would treat 0.75× and 1.25× as symmetric and could produce negative values.

### Inferences
- Plain-language wording that fits the sources: "We perturb each rate by a random factor centred on the fitted value; typical factors are between 0.8 and 1.25, and almost all fall between about 0.65 and 1.55, with a hard cap at 1/1.5 and 1.5."
- σ = ln 1.25 is a **chosen spread** (a scenario width), not an estimate of parameter uncertainty from the data. Text should say so.

### Gaps
- I found no source giving a tomato- or avocado-specific variance for these rate constants, so the 25% spread is a modeling choice.
- The Saa & Nielsen (2017) full-text sections on Monte Carlo sampling and feasibility were not read, only the abstract.

---

## 2. Is the two-stage approach (pilot sampling → Gaussian fitted to accepted samples → second round) a recognised technique?

### Takeaway
Yes, the idea is recognised: refit a proposal distribution from samples that passed a criterion, then sample again. The closest named relatives are adaptive importance sampling / population Monte Carlo, the cross-entropy method (which refits mean and covariance from "elite" samples), ABC rejection and ABC-SMC, and Haario's adaptive Metropolis. The project's version keeps no importance weights, no likelihood or posterior target and no Metropolis acceptance step. Its output is therefore a **screened scenario ensemble shaped by the proposal**, not a posterior sample.

### Cited Findings
- **[RESULT]** Toni, T., Welch, D., Strelkowa, N., Ipsen, A. & Stumpf, M.P.H. (2009) "Approximate Bayesian computation scheme for parameter inference and model selection in dynamical systems", *J. R. Soc. Interface* 6(31):187–202, doi:10.1098/rsif.2008.0172; arXiv:0901.1925. ABC based on sequential Monte Carlo estimates posterior distributions for dynamical models without computing likelihoods. It indicates parameter identifiability and sensitivity and gives credible intervals. — [arXiv 0901.1925](https://arxiv.org/abs/0901.1925)
  - **[CONVENTION, standard ABC description; full text not re-fetched (publisher 403)]** ABC rejection draws θ from the prior, simulates, and accepts if distance(simulated, observed) < ε. ABC-SMC perturbs previously accepted particles with a kernel through a decreasing ε sequence and assigns **importance weights** (prior / proposal mixture) to correct for not sampling from the prior. Those weights are what make ABC-SMC target the approximate posterior.
- **[RESULT]** Bugallo, M.F., Elvira, V., Martino, L., Luengo, D., Míguez, J. & Djurić, P.M. (2017) "Adaptive Importance Sampling: The Past, the Present, and the Future", *IEEE Signal Processing Magazine* 34(4):60–79, doi:10.1109/MSP.2017.2699226. Good proposals usually cannot be designed in advance, and adaptive schemes learn the proposal from earlier samples. — [IEEE SPS page](https://signalprocessingsociety.org/node/9456); [preprint](https://victorelvira.github.io/assets/papers/bugallo2017adaptive_pre.pdf)
- **[RESULT]** Population Monte Carlo (Cappé, Guillin, Marin & Robert 2004, *J. Comput. Graph. Stat.* 13(4):907–929) iterates importance sampling, adapting the proposal between populations, and uses importance weights. — described in [Cappé et al. arXiv 0710.4242](https://arxiv.org/abs/0710.4242) (M-PMC follow-up). (The 2004 paper's bibliographic details are from memory; not fetched.)
- **[RESULT]** De Boer, P.-T., Kroese, D.P., Mannor, S. & Rubinstein, R.Y. (2005) "A Tutorial on the Cross-Entropy Method", *Annals of Operations Research* 134:19–67, doi:10.1007/s10479-005-5724-z. For a Gaussian family, the CE update sets the new mean and variance to the sample mean and variance of the "elite" samples (those meeting the criterion) and then resamples. — [IDEAS/RePEc record](https://ideas.repec.org/a/spr/annopr/v134y2005i1p19-6710.1007-s10479-005-5724-z.html); [UQ PDF](https://people.smp.uq.edu.au/DirkKroese/ps/aortut.pdf); elite-sample update summarised at [Wikipedia](https://wikipedia.com/wiki/Cross_entropy_method). **This is the closest structural match**: "fit mean and covariance of accepted draws, sample again". CE, however, aims at optimisation or rare-event estimation, not at describing a distribution.
- **[RESULT]** Haario, H., Saksman, E. & Tamminen, J. (2001) "An adaptive Metropolis algorithm", *Bernoulli* 7(2):223–242, doi:10.2307/3318737. It is a random-walk Metropolis sampler whose Gaussian proposal covariance is updated from the chain's history (scaled by s_d ≈ 2.38²/d, after Gelman–Roberts–Gilks), adapting size and orientation. — [Project Euclid PDF](https://projecteuclid.org/journals/bernoulli/volume-7/issue-2/An-adaptive-Metropolis-algorithm/bj/1080222083.pdf); scaling constant as reported by later papers, e.g. [arXiv math/0610317](https://arxiv.org/pdf/math/0610317)
- **[INFERENCE] How the project's method differs:**
  1. **No target density.** AM and ABC-SMC target a posterior (likelihood × prior, or its ABC approximation). The project's screen is a pass/fail **shape** criterion (interior peak, rising start, falling end), not a distance to tomato data with a tolerance ε. It is closer to a feasibility filter than to ABC.
  2. **No importance weights.** Stage-2 draws come from N(μ̂, Σ̂) fitted to accepted pilots. Without weights of the form p_target/q_proposal, the stage-2 set has the proposal's shape: Gaussian in log space and possibly tighter or shifted versus the stage-1 screened set. Pooling stage-1 and stage-2 accepted draws mixes two different sampling distributions.
  3. **One adaptation step**, not iterated (unlike PMC/CE/ABC-SMC), and no Markov chain (unlike AM).
  4. The fitted Gaussian can put mass outside the x/÷1.5 box and in regions the screen rejects. The same screen (and box) handles that, which further truncates it.
  - Suggested accurate label: "a two-stage screened Monte Carlo design, where the second-stage proposal is a Gaussian refit to the accepted pilot draws (similar in spirit to one cross-entropy/adaptive-importance-sampling update, but without importance weights, so the result is not a posterior)".

### Inferences
- "Bayesian", "posterior", "credible interval" and "ABC" should not be used to describe the output. "Adaptive" is acceptable if qualified.
- Requiring ≥30 accepted pilots before estimating a 3×3 covariance (6 free entries + 3 means) is a reasonable minimum but a **heuristic**. I found no source specifying 30.

### Gaps
- Toni et al. (2009) full text was not retrievable (403). ABC algorithm details above are the standard description, not quoted.
- No source located that names exactly this unweighted "pilot → refit Gaussian → resample under the same screen" scheme.

---

## 3. Identifiability (structural vs practical), correlations between accepted parameters, sloppiness

### Takeaway
Structural non-identifiability comes from the model equations (redundant parameterisation). Practical non-identifiability comes from limited or noisy data. With 5 measured time points per output, practical non-identifiability is plausible. Strong correlations among accepted multipliers (e.g., production rate vs switch rate moving in opposite directions) mean the screen and the data constrain **combinations** of parameters rather than each one alone, which is the "sloppy" pattern Gutenkunst et al. found in every model they studied.

### Cited Findings
- **[RESULT]** Raue, A., Kreutz, C., Maiwald, T., Bachmann, J., Schilling, M., Klingmüller, U. & Timmer, J. (2009) "Structural and practical identifiability analysis of partially observed dynamical models by exploiting the profile likelihood", *Bioinformatics* 25(15):1923–1929, doi:10.1093/bioinformatics/btp358. — [OUP](https://academic.oup.com/bioinformatics/article/25/15/1923/213246)
  - Structural: "arises from a redundant parameterization in the formal solution" of the model. Such parameters have a **flat profile likelihood** and infinite confidence intervals.
  - Practical (Definition 1): the estimate is practically non-identifiable "if the likelihood-based confidence region is infinitely extended" in some direction "although the likelihood has a unique minimum". Insufficient data, not model structure, causes it.
- **[RESULT]** Wieland, F.-G., Hauber, A.L., Rosenblatt, M., Tönsing, C. & Timmer, J. (2021) "On structural and practical identifiability", *Current Opinion in Systems Biology* 25:60–69, doi:10.1016/j.coisb.2021.03.005; arXiv:2102.05100. Practical identifiability is the harder problem for real data. The authors criticise Fisher-information-based assessment and advocate the profile likelihood. — [arXiv 2102.05100](https://arxiv.org/abs/2102.05100v2); [author PDF](https://jeti.uni-freiburg.de/papers/1-s2.0-S245231002100007X-main.pdf)
- **[RESULT]** Gutenkunst, R.N., Waterfall, J.J., Casey, F.P., Brown, K.S., Myers, C.R. & Sethna, J.P. (2007) "Universally Sloppy Parameter Sensitivities in Systems Biology Models", *PLoS Computational Biology* 3(10):e189, doi:10.1371/journal.pcbi.0030189. — [PLoS](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.0030189)
  - Across 17 systems-biology models, the Hessian eigenvalues (in log-parameters) "span many decades" (typically more than 10⁶). The stiff eigenvectors mix many parameters rather than aligning with single ones.
  - In the 48-parameter Brown et al. model, every parameter's 95% CI spanned more than a factor of 50, yet the predictions were tight.
  - Direct measurement of individual parameters needed about ±25% precision on all 24 relevant parameters, and one poorly known parameter could destroy predictive power.
- **[INFERENCE]** A negative correlation between, e.g., an ethylene production rate and the climacteric switch rate among accepted draws means the screen (and, upstream, the fit) accepts trade-offs: faster production with a slower switch gives a similar peak timing and shape. That is a **practical identifiability / sloppiness signature for this screen**, not proof that the biology links the two rates. Because the stage-2 proposal copies Σ̂ from stage-1 accepted draws, stage 2 inherits and reinforces that correlation by design.
- **[INFERENCE]** Correlation among accepted draws partly reflects the screen's geometry (e.g., "peak within days 0–9" carves a diagonal band in log-rate space). It is not the same as a likelihood-based correlation from real-data residuals. To diagnose practical identifiability, the sources point to profile likelihoods on the real data (Raue 2009; Wieland 2021).

### Gaps
- I found no published identifiability analysis of the Gwanpua 2018 model itself.
- Whether any of the three sampled parameters is structurally non-identifiable in the 5-state tomato adaptation would need a model-specific check (e.g., profile likelihood or symbolic tools). It was not done here.

---

## 4. LSODA: what it is; why tolerance-tightening checks are used

### Takeaway
LSODA, from Hindmarsh's ODEPACK, uses Petzold's 1983 automatic method selection. It switches between nonstiff Adams methods and stiff BDF methods as the problem's stiffness changes, which suits a climacteric switch that is slow before onset and fast during it. In SciPy, the defaults are rtol = 1e-3 and atol = 1e-6. Tightening tolerances and checking that the trajectories don't change is a conventional numerical-convergence check, not a result from the LSODA papers.

### Cited Findings
- **[RESULT]** SciPy `scipy.integrate.LSODA`: "Adams/BDF method with automatic stiffness detection and switching"; it "switches automatically between the nonstiff Adams method and the stiff BDF method". Defaults: rtol = 1e-3, atol = 1e-6. — [SciPy docs](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.LSODA.html)
- **[RESULT]** References as given by SciPy:
  - Hindmarsh, A.C. (1983) "ODEPACK, A Systematized Collection of ODE Solvers", *IMACS Transactions on Scientific Computation* 1:55–64.
  - Petzold, L. (1983) "Automatic selection of methods for solving stiff and nonstiff systems of ordinary differential equations", *SIAM Journal on Scientific and Statistical Computing* 4(1):136–148 (doi:10.1137/0904010, from memory, not fetched). — [SciPy docs](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.LSODA.html)
- **[CONVENTION]** Tolerance-tightening (re-solving with smaller rtol/atol and checking that the outputs agree within a small fraction) is standard practice for confirming that results reflect the model, not the solver's error control. With SciPy's default rtol = 1e-3 (0.1% relative), screen decisions near a boundary could in principle flip. This is the specific reason to check. — basis: the documented defaults above; the practice itself is unsourced here.
- **[INFERENCE]** "Solver success" (`sol.success`) only means the integrator reached the end without failure. It does not guarantee accuracy or physically valid states, which is why the screen also checks state bounds and finiteness separately.

### Gaps
- I did not fetch Petzold (1983) directly. The DOI 10.1137/0904010 is from memory, while title, journal, volume and pages are confirmed via SciPy.
- No source was located giving a recommended tolerance for this class of fruit-ripening ODEs.

---

## 5. Pitfalls: scenarios vs posterior; percentile bands vs CIs; screen-induced bias; non-independence; surrogate training and coverage

### Takeaway
The accepted ensemble is a set of **plausible scenarios around one real-data fit**. Its spread is set by the chosen σ, the box and the screen, not by measurement uncertainty, so percentile bands from it are not confidence or credible intervals. The screen removes curve shapes on purpose (e.g., peaks after day 9), so the ensemble is biased toward the expected climacteric shape. The trajectories all derive from one fit to five time points, so they are not independent observations. Wendering & Nikoloski (2026) stress that surrogates trained on such data depend on coverage of both parameter space and simulation space and may not generalize beyond it.

### Cited Findings
- **[RESULT]** Wendering, P. & Nikoloski, Z. (2026) "Machine learning for mechanistic modeling of plant metabolic pathways", *Journal of Experimental Botany*, advance article (published 17 Aug 2026), erag400, doi:10.1093/jxb/erag400. — [OUP](https://academic.oup.com/jxb/advance-article/doi/10.1093/jxb/erag400/8762412)
  - Surrogates are ML models trained to reproduce mechanistic-model outputs (dynamic or steady-state), usually on synthetic datasets made by sampling parameters/fluxes and simulating.
  - Reported speedups are about two to three orders of magnitude.
  - Recommendation: "ensure sufficient coverage of both the parameter space and the simulation space when creating a synthetic dataset". Surrogate performance depends on training-data quality and coverage.
  - A surrogate may not generalize beyond its training data (e.g., other environments or physiologies), and it may not separate feasible from infeasible parameter sets, so an extra loss term may be needed.
  - (Title and authors confirmed. The page was read only partially, about 100k of 289k characters.)
- **[RESULT]** Toni et al. (2009) produce posteriors and credible intervals only through a likelihood-free distance to observed data plus weighting. — [arXiv 0901.1925](https://arxiv.org/abs/0901.1925). By contrast **[INFERENCE]**, the project's shape screen does not measure distance to tomato data, so its percentiles have no posterior interpretation.
- **[RESULT]** Gutenkunst et al. (2007): parameter uncertainty must come from the data through collective fits. — [PLoS](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.0030189). **[INFERENCE]** A fixed σ = ln 1.25 imposed by hand is not derived from data, so the band width reflects that choice.
- **[INFERENCE] Screen bias, concretely:**
  - Requiring an interior peak with a rising start and falling end inside days 0–9 removes late-peaking, early-peaking/monotone and flat curves. Ensemble statistics (mean peak day, peak height, hue at day 9) are therefore conditional on "looks climacteric within the window".
  - The acceptance rate is itself informative. A low rate means the x/÷1.25 perturbation often breaks the shape, i.e., the fit sits near a shape boundary.
- **[INFERENCE] Non-independence:**
  - All trajectories come from one parameter fit to 5 real time points, and stage-2 draws are explicitly derived from stage-1 accepted draws.
  - Adding N synthetic curves does not add N independent measurements. The project's AGENTS.md rule (never refit the model treating its own generated trajectories as independent measurements, and never split shared-calibration scenarios as independent train/test) is consistent with this.
- **[INFERENCE] Coverage for surrogate training:**
  - Parameter-space coverage here is limited to a ±~55% (95%) log-normal neighbourhood of one fit in 3 of the model's parameters, truncated at ±50% and further shaped by the screen. All other parameters, initial conditions and temperature (25 °C) are fixed.
  - Simulation-space coverage (the curve shapes the surrogate sees) excludes everything the screen rejects. Per Wendering & Nikoloski, a surrogate trained on this set should not be trusted outside it.
  - Random Monte Carlo coverage of a 3-D box is uneven at 256–512 draws. Space-filling designs (e.g., Latin hypercube) are a common alternative **[CONVENTION; not sourced in this session]**.
- **Percentile band vs confidence interval [CONVENTION/INFERENCE]**:
  - A 5–95% percentile band of simulated trajectories describes the spread of the **designed scenario set** at each time point.
  - A confidence interval is a frequentist statement about an estimator's coverage of a true value under repeated sampling of data.
  - A credible interval needs a posterior. Neither applies here. AGENTS.md likewise forbids labelling designed envelopes as confidence intervals.

### Inferences
Safe plain-language phrasings:
- "a set of model scenarios near the best fit"
- "the shaded band shows the 5th–95th percentile of accepted scenarios, not a confidence interval"
- "the screen keeps only curves with a peak inside the measured window, so the scenarios are biased toward that shape"
- "the synthetic curves are not extra measurements"

### Gaps
- I found no published application of exactly this Monte Carlo scheme to Gwanpua's ethylene model or to tomato ripening models.
- I found no measured tomato between-fruit parameter variability that could justify σ = ln 1.25 empirically.
- AGENTS.md describes the tomato model as five-state. One project helper (`synthetic_data/gwanpua2018_ode_parameter_sampling.py`), and another report generator, describe Gwanpua (2018) as having eight states (the avocado original includes extra quality states such as firmness). Notebook text should say "five-state tomato adaptation of the Gwanpua (2018) model" to avoid contradicting the source paper.
