# Validation and evaluation methodology for a small, single-lab, digitised mechanistic ODE calibration

Scope: an 11-parameter ODE for tomato ethylene production fitted to about 154 digitised points from one lab (15/20/25 C, plus five replicate traces at 25 C). These notes cover the metric menu, honest validation designs, synthetic recovery and SBC, pre-registration, and digitisation error.

Labelling convention. "Cited Findings" are statements taken from the linked source. Anything under "Inferences" is my own reasoning or arithmetic applied to this project. Those items are not established results and should be presented as reasoning.

Sealed-data rule. I did not open, search for or encounter any paper reporting 'Momotaro' ethylene time courses. For completeness, the two named papers appear here only as bibliographic entries:
- Nguyen, Nakano, Maezawa et al. (2006): not read (sealed test data).
- Win Win Myint, Motonaga et al. (2001): not read (sealed test data).

---

## Q1. Which evaluation metrics are informative for peaked time courses with n of about 150, and what are the pitfalls?

### Takeaway
A climacteric peak has three error components: timing (when the peak or onset happens), level (how high it gets) and shape (how it rises and falls). No single distance metric separates them. Forecasting practice therefore reports signed and absolute peak-time error, peak-magnitude error and onset alongside a whole-curve error. If the model gives predictive distributions, a proper score (CRPS or the weighted interval score) and calibration checks (PIT and interval coverage) should be added. With roughly 150 serially dependent points from a few series, the effective sample size is closer to the number of curves than to 150. This makes information criteria and pointwise LOO optimistic. Bayes factors are also highly sensitive to prior width.

### Cited Findings
**Peak, onset and timing metrics (from epidemic forecasting, the closest well-developed analogue)**
- Peak detection is commonly scored by comparing predicted and true peak magnitude and peak time, using both signed and absolute errors. For multi-wave sequences the dominant peak in the window is used, and RMSE over the whole window is reported as well. — [arXiv 2602.06323 (hybrid neural/mechanistic epidemic forecasting)](https://arxiv.org/pdf/2602.06323)
- The CDC FluSight targets are "onset", "peak week" and "peak intensity". Peak intensity is the highest value reached. Onset is the first week the series meets or exceeds a baseline for three consecutive weeks, and "no onset" is an allowed outcome. These targets were scored with a logarithmic score. These definitions came via a search summary that drew on the following pages; check the exact wording in the primary text before quoting. — [Tabataba et al. 2017, BMC Infect Dis (framework for evaluating epidemic forecasts)](https://bmcinfectdis.biomedcentral.com/track/pdf/10.1186/s12879-017-2365-1); [PMC5433189](https://pmc.ncbi.nlm.nih.gov/articles/PMC5433189); [arXiv 1703.09828](https://arxiv.org/pdf/1703.09828)
- Tabataba et al. argue that simple distance errors are insufficient for comparing epidemic curves. They recommend computing several error measures and aggregating the rankings by consensus ranking. — [arXiv 1703.09828](https://arxiv.org/pdf/1703.09828)
- One applied nowcasting evaluation scored onset and peak timing by timeliness, and peak intensity by whether the forecast fell in the correct category on a 5-grade scale. — ["Evaluation of Nowcasting for Detecting and Predicting Local Influenza Epidemics, Sweden, 2009-2014", Emerg Infect Dis (PMC6154154)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6154154/)

**Proper scoring rules, calibration and sharpness**
- Gneiting & Raftery (2007, JASA) define strictly proper scoring rules. The CRPS is strictly proper for univariate predictive distributions. The interval score is proper for a central prediction interval: it rewards narrow intervals and penalises observations that fall outside. — [Gneiting & Raftery tech-report version (DTIC)](https://apps.dtic.mil/sti/pdfs/ADA454828.pdf); secondary description in [arXiv 2511.13895](https://arxiv.org/pdf/2511.13895)
- The log score and CRPS cannot be computed directly from interval-format forecasts. The weighted interval score (WIS) combines interval scores at several levels plus the median (weight 1/2). With many equally spaced levels, WIS approximates the CRPS. WIS generalises absolute error to probabilistic forecasts and decomposes into a sharpness term plus over- and under-prediction penalties. — [Bracher et al. 2021, PLOS Comput Biol (arXiv 2005.12881)](https://arxiv.org/pdf/2005.12881)
- Gneiting, Balabdaoui & Raftery (2007, JRSS-B) set out the paradigm "maximise sharpness subject to calibration". Calibration is a joint property of forecasts and outcomes, while sharpness depends on the forecasts only. Their tools include the PIT histogram, marginal calibration plots, sharpness diagrams and proper scores. Probabilistic calibration is essentially equivalent to uniform PIT values. — [Gneiting, Balabdaoui & Raftery 2007 (PDF)](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jrssb.pdf); [IDEAS record](https://ideas.repec.org/a/bla/jorssb/v69y2007i2p243-268.html)

**Information criteria, LOO and WAIC**
- PSIS-LOO fits a Pareto distribution to the tail of the importance weights. WAIC is asymptotically equivalent to LOO, but PSIS-LOO is more robust in finite samples with weak priors or influential points. WAIC can give a negative effective number of parameters and is not defined for singular models. The Pareto-k diagnostic flags when the approximations fail, in which case exact refits or K-fold CV should be used. — [Vehtari, Gelman & Gabry 2017, Stat Comput (arXiv 1507.04544)](https://arxiv.org/pdf/1507.04544)
- Current loo guidance sets the Pareto-k reliability threshold at min(1 - 1/log10(S), 0.7), where S is the number of posterior draws. For k between 0.7 and 1 the estimate has large bias. For k of 1 or more, the PSIS estimate is not defined. Remedies include moment matching, exact refits for the problem points, K-fold CV, or a more robust model. — [loo package: Pareto-k diagnostic](https://mc-stan.org/loo/reference/pareto-k-diagnostic.html)
- When the real task is to predict the future from the past, LOO-CV is over-optimistic because it lets later observations inform predictions of earlier ones. Leave-future-out CV (approximated with PSIS and a k threshold of about 0.7 to trigger refits) is the proposed fix. — [Bürkner, Gabry & Vehtari 2020 (arXiv 1902.06281)](https://arxiv.org/abs/1902.06281); [loo LFO vignette](https://cran.r-project.org/web/packages/loo/vignettes/loo2-lfo.html)
- AICc is commonly recommended when n/K < 40, a rule attributed to Burnham & Anderson (2002). This attribution is secondary and the origin of the 40 is unclear. What counts as the effective n is debated for some data types. — [MuMIn AICc docs](https://search.r-project.org/CRAN/refmans/MuMIn/html/AICc.html); [Physics Forums thread on origin](https://physicsforums.com/threads/akaike-information-small-sample-aicc.933771)

**Bayes factors**
- Kass & Raftery (1995) note that BIC approximates the log Bayes factor without explicit priors, and that checking the sensitivity of conclusions to the prior is both important and feasible. — [Kass & Raftery 1995, JASA (PDF)](https://sites.stat.washington.edu/courses/stat527/s13/readings/KassRaftery_jasa1995.pdf)
- Jeffreys-Lindley paradox: with a diffuse enough prior, any fixed dataset ends up favouring the simpler (null) model. Recent work shows the dependence on prior variance can even be non-monotone at realistic sample sizes. — [Lovric 2025, arXiv 2511.22152](https://arxiv.org/pdf/2511.22152); [Wagenmakers & Ly 2022 history](https://link.springer.com/article/10.1007/s00407-022-00298-3)

**Dependence within series**
- When data are dependent, random cross-validation underestimates predictive error. Block CV is recommended wherever dependence exists, even when residuals show no visible correlation. — [Roberts et al. 2017, Ecography](https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf)

### Inferences
These are my reasoning, not source claims.
- **Suggested metric menu by question.** Each metric should be reported per held-out series, not pooled over points.
  - Timing: signed and absolute peak-time error (days), and onset-time error. Onset needs a pre-declared threshold rule, analogous to FluSight's baseline-for-3-consecutive-points rule, and must allow "no onset".
  - Level: signed and absolute log peak-height error (log ratio of predicted to observed peak), and the area under the curve (cumulative ethylene) ratio.
  - Shape: the pre-registered centred log RMSE (CL-RMSE). Subtracting each series' mean log value removes a constant multiplicative level offset, so what remains measures shape and timing. It therefore mixes timing errors into "shape". Peak-time error should be reported next to it so a reader can see which component drives a poor CL-RMSE.
  - Overall: log RMSE (multiplicative error), MAE on the original scale, and mean signed error on the log scale (bias). Log errors need a rule for near-zero early values (for example an additive offset or floor). That rule is itself an analysis choice and should be frozen.
  - Uncertainty: if predictive bands exist, report empirical coverage of the 50% and 90% intervals, the interval score or WIS, and a PIT histogram. With about 154 points from fewer than 10 series, a PIT histogram has few effective independent values. Treat it as a coarse visual check, not a test.
- **Information criteria.** AIC, BIC and WAIC all assume the log-likelihood is a sum over roughly independent points. Autocorrelated residuals within a trace inflate the apparent n, which favours over-complex models. With n/K about 154/11 = 14, AICc rather than AIC is the conventional choice. Even so, a held-out-series score is more trustworthy than any criterion here.
- **Bayes factors.** They are probably not informative for this project. They depend strongly on prior widths for parameters such as Ea, and the model comparison of interest (mechanistic model vs SITAR) is predictive, not about which model is "true".
- **When the mechanistic model is fitted by optimisation rather than MCMC**, WAIC and PSIS-LOO are unavailable. The direct analogue is exact refitting with group-wise held-out scoring.

### Gaps
- I found no source defining standard metrics specifically for climacteric ethylene or other postharvest peak curves. The epidemic-forecasting analogues above are transferred by analogy.
- I could not verify the exact interval-score formula in Gneiting & Raftery 2007 from the fetched pages; the JASA original should be checked. In Gneiting & Raftery's convention scores are positively oriented; Bracher et al. use the negatively oriented version (smaller is better).
- The CRPS for a deterministic (point) prediction reduces to absolute error. This is a standard result, but I did not retrieve a page stating it explicitly; Bracher et al. state only the WIS-as-generalised-absolute-error point.

---

## Q2. Simulation-based calibration, coverage studies and synthetic recovery: what do they test, and how many replicates are needed?

### Takeaway
SBC (Talts et al.) checks that a Bayesian computation is self-consistent. It draws true parameters from the prior, simulates data, fits, and checks that the rank of the truth among the posterior draws is uniform. It uses 1,000 to 10,000 replications and does not test model adequacy against real data. A frequentist recovery study at fixed true values (such as Ea = 35/59/90 kJ/mol) is a different but legitimate design. For it, Morris, White & Crowther give the Monte Carlo SE formulas that set how many replicates are needed. Estimating 95% coverage to within about ±2 percentage points needs several hundred replicates per scenario. Failed fits must be counted and reported, not dropped.

### Cited Findings
- **SBC rank statistic.** For each simulated dataset, the rank of the prior draw among L posterior draws is computed. Under correct computation, ranks are uniform on {0..L}. — [Talts et al. 2018, arXiv 1804.06788 (HTML)](https://ar5iv.labs.arxiv.org/html/1804.06788)
- **SBC settings.** Talts et al. used L = 100 posterior draws and N = 10,000 replications in most experiments (N = 1,000 when fits were costly). They bin ranks and found N/B of about 20 replications per bin a good trade-off. The band they draw comes from Binomial(N, 1/(L+1)) quantiles (99%). — [Talts et al. 2018](https://ar5iv.labs.arxiv.org/html/1804.06788)
- **Thinning.** Autocorrelated MCMC draws must be thinned by about N/N_eff. Otherwise spikes appear at the histogram edges. — [Talts et al. 2018](https://ar5iv.labs.arxiv.org/html/1804.06788)
- **Reading SBC histograms.** A hump (inverted-U) shape means posteriors are too wide (overdispersed). A U shape means posteriors are too narrow (underdispersed). Asymmetry means bias. — [Talts et al. 2018](https://ar5iv.labs.arxiv.org/html/1804.06788)
- **SBC limits.** SBC checks computation against the assumed generative model only. It does not show that the model fits real data or that any single interval covers the truth. Histograms can miss subtle bias. Chi-squared uniformity tests performed poorly, so visual inspection was used. Each replication is a full fit, so cost is high. — [Talts et al. 2018](https://ar5iv.labs.arxiv.org/html/1804.06788)
- **Smaller SBC studies.** Applied work using 200 test samples and 10 bins calls 200 "relatively modest" for rank-based calibration checks. — [arXiv 2609.30312](https://arxiv.org/pdf/2609.30312)
- **Morris, White & Crowther (2019) Monte Carlo SE formulas** (their Table 6):
  - MCSE(bias) = sqrt(sum (theta_hat_i - theta_bar)^2 / (n_sim (n_sim - 1))), i.e. empirical SD / sqrt(n_sim).
  - MCSE(empirical SE) = EmpSE / sqrt(2 (n_sim - 1)), assuming normally distributed estimates.
  - MCSE(coverage) = sqrt(C (1 - C) / n_sim).
  - Sizing: n_sim = E(C)(1 - E(C)) / MCSE_required^2. For 95% coverage and MCSE 0.5%, n_sim = 1,900. The worst case (C = 50%) needs 10,000 for MCSE below 0.5%.
  - Results should not be reported to more decimals than the MCSE supports.
  — [Morris, White & Crowther 2019, Stat Med (arXiv 1712.03198)](https://arxiv.org/html/1712.03198v3)
- **Failed fits (Morris et al.).** Record failed fits as missing with reasons. Store the RNG state for each repetition. The number of failures is the first performance measure to assess. Failures are unlikely to be missing completely at random, so other measures should be read tentatively when failures are non-trivial. A retry rule, such as refitting with different settings, is part of the method being evaluated. — [Morris et al. 2019](https://arxiv.org/html/1712.03198v3)
- **ADEMP.** Morris et al.'s planning frame is Aims, Data-generating mechanisms, Estimands, Methods, Performance measures. — [Morris et al. 2019](https://arxiv.org/html/1712.03198v3)
- **Profile likelihood.** It detects structural non-identifiability (a flat profile) and practical non-identifiability (a profile that plateaus without crossing the threshold). For non-identifiable parameters it gives infinite or one-sided confidence intervals. — [Raue et al. 2009, Bioinformatics (PubMed)](https://pubmed.ncbi.nlm.nih.gov/19505944); [Wieland et al. 2021, arXiv 2102.05100](https://arxiv.org/pdf/2102.05100v1)

### Inferences
Arithmetic and reasoning, not source claims.
- **Precision of coverage estimates.** Using MCSE = sqrt(C(1 - C)/n) at C = 0.95, the approximate 95% Monte Carlo half-width is 1.96 x MCSE:

  | n per scenario | MCSE | 95% half-width |
  |---|---|---|
  | 50 | 3.1% | ±6.0 pp |
  | 100 | 2.2% | ±4.3 pp |
  | 200 | 1.5% | ±3.0 pp |
  | 500 | 0.97% | ±1.9 pp |

  So with 100 runs per true-Ea scenario, observed coverage of 90% is not clearly distinguishable from nominal 95%. That is acceptable if the pre-registered criterion is "gross under-coverage" (for example below 85%), not fine calibration.
- **Precision of failure counts.**
  - 5 failures out of 100: Wilson 95% interval about 2.2% to 11.2%.
  - 0 failures out of n: the one-sided 95% upper bound is about 3/n (the "rule of three"). For example, 0/100 still allows a failure rate up to about 3%.
  - Failure rates should be reported per true-Ea scenario with Wilson or Clopper-Pearson intervals.
- **Precision of bias estimates.** Bias MCSE = SD(estimates)/sqrt(n). If Ea estimates scatter with SD 10 kJ/mol, 100 replicates give MCSE of about 1 kJ/mol. That is ample for detecting the multi-kJ biases that matter here.
- **This design is a fixed-truth recovery study, not SBC.** The student's design fixes true Ea at 35/59/90. It is a frequentist recovery and coverage study at three points in parameter space, not SBC, which draws truths from the prior. It tells you about performance at those three values only. SBC would need draws from the prior and, for a costly ODE fit, is probably infeasible at the recommended N of 1,000 or more.
- **Profile-interval coverage and non-identifiability.** If the profile for Ea or a correlated parameter fails to close (practical non-identifiability), coverage should be scored with a pre-declared rule (for example, an open interval counts as covering). Those cases should also be reported separately. Otherwise the coverage figure is not interpretable.
- **Recovery is not validation.** Good recovery shows the estimator works when the model is true. It says nothing about whether the model is adequate for real tomato data. This matches Talts et al.'s stated limitation and the project's own rule that calibration is not validation.

### Gaps
- I found no source giving finite-sample coverage properties of profile-likelihood intervals for nonlinear ODE models with about 150 points. Coverage may be below nominal, but I could not confirm this from a source.
- Talts et al. give no minimum N for SBC beyond the N/B of about 20 heuristic and their own N = 1,000 to 10,000. A later uniformity-testing paper (Modrák et al., arXiv 2211.02383) was found but not read.

---

## Q3. Cross-validation with structured data, temperature extrapolation and fair baseline comparison

### Takeaway
The unit of held-out data must be the unit you want to generalise to: a whole temperature, or a whole replicate experiment, never random points. Random K-fold leaks information along a time series and between points of the same curve, so it understates error. Leave-one-temperature-out with only 15/20/25 C is genuine extrapolation when 15 or 25 C is held out and interpolation when 20 C is held out, and the folds should be reported separately. With only 3 to 8 folds, formal significance tests against SITAR have almost no power. Report every paired per-fold difference and judge against the pre-registered 10% margin, not a p-value.

### Cited Findings
- Roberts et al. (2017) reviewed blocked CV through simulations and case studies:
  - Random CV can underestimate predictive error under dependence.
  - Blocking by space, time, group or phylogeny is "nearly always" more appropriate when the goal is predicting to new data or new predictor space.
  - Blocking can restrict the predictor range seen in training, which makes the error estimate reflect extrapolation rather than interpolation. Block structure should be chosen with this in mind.
  — [Roberts et al. 2017, Ecography 40:913-929 (PDF)](https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf); [abstract record](https://findanexpert.unimelb.edu.au/scholarlywork/1186691-cross-validation-strategies-for-data-with-temporal--spatial--hierarchical--or-phylogenetic-structure)
- LOO-CV is over-optimistic for forecasting tasks because the future informs the past. Leave-future-out CV is the appropriate design for "predict later from earlier". — [Bürkner, Gabry & Vehtari 2020](https://arxiv.org/abs/1902.06281)
- For group-structured or influential points, PSIS approximations often fail (high Pareto k), and exact refits or K-fold CV are the recommended fallback. — [loo Pareto-k docs](https://mc-stan.org/loo/reference/pareto-k-diagnostic.html)
- **Diebold-Mariano and small samples.** The Harvey, Leybourne & Newbold (1997) modification of the Diebold-Mariano equal-accuracy test multiplies the statistic by a correction depending on T and horizon h, and uses t critical values. It reduces size distortion in small samples, but all such tests remain distorted at small T. Fixed-smoothing (fixed-m, fixed-b) versions perform better. — [HLN 1997 summary (fDMA docs)](https://search.r-project.org/CRAN/refmans/fDMA/html/mdmtest.html); [Coroneo & Iacone discussion (York DP 15/15)](https://www.york.ac.uk/media/economics/documents/discussionpapers/2015/1515.pdf); [Harvey, Leybourne & Whitehouse 2017 (Nottingham)](https://eprints.nottingham.ac.uk/43017)
- **Relative scores against a baseline.** Forecast hubs report relative WIS against a baseline model, where values below 1 mean better than baseline. — [arXiv 2410.07236 (chimeric forecasting)](https://arxiv.org/pdf/2410.07236)
- **The SITAR comparator.** SITAR (Cole, Donaldson & Ben-Shlomo 2010) models one mean spline curve plus subject-level random effects: size (vertical shift), tempo (horizontal time shift), velocity (time-axis stretch) and, in later versions, rotation. It is a flexible shape-invariant empirical comparator, not a mechanistic model. — [sitar package docs](https://cran.r-project.org/web/packages/sitar/refman/sitar.html); [Fitting models with SITAR vignette](https://cran.r-project.org/web/packages/sitar/vignettes/Fitting_models_with_SITAR.html)

### Inferences
My reasoning, not source claims.
- **Folds.**
  - Leave-one-temperature-out (LOTO): 3 folds. Holding out 15 C or 25 C is extrapolation in temperature; holding out 20 C is interpolation. Report the three separately. An average over them mixes two different questions. Roberts et al.'s warning applies directly: holding out an end temperature leaves the Arrhenius term constrained by only two temperatures.
  - Between-experiment folds (leave-one-replicate-trace-out at 25 C) test reproducibility across experiments under one condition. They overlap with the 25 C LOTO fold and are not independent of it.
- **Do not use random-point K-fold or pointwise LOO** on this dataset for model comparison. Neighbouring points on the same curve make it an interpolation test.
- **Nested CV.** Any tuning (priors, offsets for logs, solver settings, starting-value selection) must happen inside each training fold. With 3 to 8 folds a full nested CV is feasible only if the tuning is cheap. Otherwise freeze tuning choices in the protocol beforehand.
- **Power with few folds.** With 3 LOTO folds, an exact one-sided sign test cannot go below p = 0.125 even if the mechanistic model wins every fold. With 5 replicate folds the minimum is p = 0.03125. This is why a pre-specified margin (for example, the mechanistic CL-RMSE no worse than 1.10 x SITAR's) plus a table of all paired per-fold differences is more honest than a DM-style test. DM/HLN tests are designed for long forecast-error series, not 3 to 8 group-level differences.
- **Fair comparator.** Give SITAR the same training folds, the same transformation (log scale with the same zero-offset rule) and the same scoring code. It is a fair test only if SITAR cannot use the held-out series' own data. In cold-start mode, SITAR's random effects for a new series must be set to zero (population mean curve), which matches what the mechanistic model is given.
- **Warm-start scores** (fitting to early points of a held-out series, then predicting the rest) are leave-future-out evaluations within a series. They should be labelled as answering a different question from cold-start.
- **External check.** One series from another lab gives n = 1 for between-lab transfer. It should be reported descriptively as exploratory with no inferential claim.

### Gaps
- I found no methodological paper specifically on cross-validating Arrhenius-type temperature dependence with only three temperatures.
- I found no small-sample test designed for comparing two models over 3 to 8 grouped folds. The sign-test arithmetic above is standard binomial reasoning, not from a source.

---

## Q4. Pre-registration, forking paths and rules for changing a frozen protocol

### Takeaway
Forking paths (Gelman & Loken) make data-dependent analysis choices inflate apparent performance even when only one analysis is run and nobody is consciously fishing. In modelling, pre-registration matters most for confirmatory comparisons. Exploratory work is fine if labelled. Changes to a frozen protocol should be logged in a deviations table recording what changed, why, when (before or after seeing which data) and the effect. The original analysis should be kept as a sensitivity analysis.

### Cited Findings
- **Forking paths.** Gelman & Loken (2013) argue that researcher degrees of freedom create a multiple-comparisons problem even with a single analysis and a hypothesis posited in advance. The analysis details are contingent on the data, so the same data could have led to a different analysis. Their remedy is to report all relevant comparisons and analyse them jointly (for example with multilevel models) rather than pick the best. — [Gelman & Loken 2013 (bibliographic record)](https://bibbase.org/network/publication/gelman-loken-thegardenofforkingpathswhymultiplecomparisonscanbeaproblemevenwhenthereisnofishingexpeditionorphackingandtheresearchhypothesiswaspositedaheadoftime-2013); [Wikipedia summary](https://en.wikipedia.org/wiki/Forking_paths_problem); [Gelman blog 2024](https://statmodeling.stat.columbia.edu/2024/06/24/forking-paths-and-workflow-in-statistical-practice-and-communication/)
- **Pre-registration in modelling.** Lee et al. (2019) propose robust modelling practices before, during and after data collection. They argue pre-registration is most important for confirmatory uses, where data test a model or compare models. Critics warn that pre-registering model development may discourage exploration ("under-modelling") and propose open data as an alternative. — [Lee et al. 2019, Comput Brain Behav (PDF)](https://memolab.syr.edu/wp-content/uploads/2021/04/Lee_etal_2019.pdf); [MacEachern & Van Zandt commentary](https://doi.org/10.1007%2Fs42113-019-00038-x); [Palmeri commentary](https://par.nsf.gov/servlets/purl/10203392)
- **Reporting deviations.** Willroth & Atherton (2024) give a standard "Preregistration Deviations Table". It records each deviation's type, reason and timing, plus a separate table of unregistered steps. Most deviations in psychology had gone unreported or were reported unsystematically. Surveyed editors supported requiring the template, and Psychological Science encourages its use. — [Willroth & Atherton 2024, AMPPS](https://journals.sagepub.com/doi/10.1177/25152459231213802); [APS Observer summary](https://www.psychologicalscience.org/observer/methods-preregistration-deviations)
- **Simulation studies.** Morris et al.'s ADEMP structure is effectively a pre-specification template for simulation studies: aims, data-generating mechanisms, estimands, methods and performance measures fixed in advance. — [Morris et al. 2019](https://arxiv.org/html/1712.03198v3)

### Inferences
My reasoning, not source claims.
- **Forking paths specific to this project.** Pre-specifying these closes the largest gardens:
  - the zero-offset and floor in log errors
  - which digitised points to exclude
  - the optimiser start set and retry rule (Morris et al. count the retry rule as part of the method)
  - the onset threshold
  - which temperature folds are averaged
  - the SITAR spline degrees of freedom
  - the margin value
- **Deviation rule of thumb.**
  1. Log every change with date, reason and whether the held-out or sealed data had been seen.
  2. Run both the frozen and the changed analysis and report both. The frozen version stays primary unless the change fixes a demonstrable bug.
  3. Label any result produced after looking at test data as exploratory.

  The repository's existing frozen-protocol practice already resembles this.
- **Sealed test data.** Keeping the test data unread until the protocol is final, as with the Momotaro papers here, is the strongest guard against forking paths. Any protocol change made after unsealing should be reported as a deviation.

### Gaps
- I found no modelling-specific (as opposed to psychology-specific) standard for deviation reporting. The Willroth & Atherton template is borrowed.
- I did not read the full Gelman & Loken paper. The points above come from its abstract and secondary summaries.

---

## Q5. How accurate is data digitised from published plots, and how should digitisation error be propagated?

### Takeaway
Digitisers such as WebPlotDigitizer are highly reliable between coders: correlations near 0.99 or higher and ICC above 0.95 in validation studies. Per-point accuracy against true values still varies widely, from under 1% to about 30% error depending on the figure (marker overlap, axis resolution, log axes). Agreement can be much lower for crowded clinical figures. Published guidance is to report that values were digitised and to run sensitivity analyses. For an ODE fit this means estimating a digitisation SD from repeat digitisation and refitting on perturbed datasets, with both x (time) and y error considered. Because the curve is steep near the peak, small time errors become large ethylene errors there.

### Cited Findings
- **Drevon, Fursa & Malcolm (2017).** Two coders digitised 3,596 points from 168 series in 36 graphs from 18 studies with WebPlotDigitizer. Intercoder reliability and validity were high. A validity correlation of r = .999 against published effect values is reported in a later study's summary table. — [Drevon et al. 2017, Behav Modif (PubMed 27760807)](https://www.ncbi.nlm.nih.gov/pubmed/27760807); [library record](https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_proquest_miscellaneous_1835506402); r = .999 cited via [Aydin & Yassikaya 2021 (PMC8894524)](https://pmc.ncbi.nlm.nih.gov/articles/PMC8894524) (secondary; I could not open the full text)
- **Burda et al. (2017).** Several participants digitised two figures with WebPlotDigitizer. ICC exceeded 0.95 for both. Percent difference from the true values ranged 0.23% to 30.35% for a continuous outcome and 0.22% to 8.92% for an event-rate figure. The authors recommend transparent reporting and sensitivity analyses. — [Burda et al. 2017, Res Synth Methods 8:258-262 (PubMed 28268241)](https://pubmed.ncbi.nlm.nih.gov/28268241)
- **Jelicic Kadic et al. (2016), figures from RCTs.**
  - Software extraction was about 47% faster than manual estimation.
  - Inter-rater agreement was only 51% (manual) vs 53.5% (software).
  - Agreement with original data was 66% vs 75% (rater 1) and 69% vs 73% (rater 2), manual vs software.
  - The authors recommend software over manual estimation.
  — [Jelicic Kadic et al. 2016, J Clin Epidemiol 74:119-123 (PubMed 26780258)](https://pubmed.ncbi.nlm.nih.gov/26780258/); accuracy figures from [Cochrane webinar slides](https://training.cochrane.org/sites/training.cochrane.org/files/public/uploads/resources/downloadable_resources/2016_11_webinar_Puljak-extracting-data-from-figures.pdf) (secondary)
- **Other tools.** Moeyaert et al. (2016) reported coder consistency above 94% across digitising programs. Aydin & Yassikaya (2021) found PlotDigitizer nearly perfectly valid and reliable. — [Aydin & Yassikaya 2021 (PMC8894524)](https://pmc.ncbi.nlm.nih.gov/articles/PMC8894524) (secondary search summary; full text blocked)

### Inferences
My reasoning, not source claims.
- **Why the published accuracies differ.** The high-agreement results (Drevon, Burda ICC) come from clean single-case or line graphs. The low agreement (Jelicic Kadic) involves clinical figures with overlapping markers and error bars. Ethylene time courses with error bars and overlapping replicate symbols fall in between, so a project-specific digitisation error estimate is better than borrowing a number.
- **Practical propagation recipe.**
  1. Re-digitise a subset of figures (ideally all), a second time or by a second person, blind to the first pass. Estimate the y-SD (on the log scale, since errors are often roughly proportional) and the x-SD in days.
  2. Compare to the axis resolution: one pixel equals the axis range divided by the axis length in pixels. This gives a floor on the error.
  3. Add the digitisation variance to the observation-error model. Alternatively, run a labelled robustness experiment: refit on M jittered copies of the data (for example M = 20 to 50) and report the spread of Ea, peak-time predictions and scores.
  4. Translate time error into y error with an effective-variance step (y-variance plus slope squared times x-variance). Near the climacteric peak the slope is steep, so a ±0.1-day reading error can matter more than the y error.
- **Labelling.** The jittered refits are a labelled observation-noise robustness check, consistent with the project rules. They are not new data and must not be pooled as independent measurements.
- **Error bars versus digitisation error.** Digitised error bars reflect between-fruit variation as reported (SE or SD per the source's own caption). Digitisation error is an extra, separate noise layer and should be kept distinct.

### Gaps
- I found no study of digitisation accuracy specifically for log-scale axes or for figures with dense overlapping time-course symbols.
- The Aydin & Yassikaya (2021) and Drevon (2017) full texts could not be opened (blocked pages). Their numbers above are from abstracts or secondary summaries.
- I found no published method specific to propagating digitisation error into ODE parameter estimates. The recipe above is a reasoned adaptation of standard errors-in-variables and sensitivity practice.
