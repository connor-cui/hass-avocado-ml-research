# Inference and reporting for a threshold-limited, practically non-identifiable Ea

Notes written 2026-12-13 for the Momotaro ripening model. Problem: the 15 C series cannot take off when Ea is above about 85 kJ/mol, so the likelihood has a ridge plus a kink at the take-off boundary. In synthetic runs at true Ea = 90, the profile minimiser comes out about 12 kJ/mol low. Coverage is 8/8, but intervals are wide and skewed upward, and the worst replicates have the narrowest intervals (Spearman -0.79). The truth's mean position in the interval is 0.73, and ensemble MCMC gives R-hat 1.55.

Labels used here: **Cited Findings** are established results with a source. **Inferences** are my reasoning applied to this model and are not taken from a paper. Sealed test-set papers were not opened or cited.

Downloads: WebFetch saved three PDFs to a C: cache on its own. I moved them to `D:\Connor's_Drive\Codex_Editing_downloads\momotaro\research\threshold_identifiability_pdfs\`. They are: tgl2cb = Wieland et al. arXiv 2102.05100; gv56q3 = Hansen 2000; vpzapx = WUR edepot 546115, an unidentified Arrhenius-related document. None of the three could be read as text through the fetch tool.

## (a) Detecting and reporting practical non-identifiability (one-sided / open profile intervals)

### Takeaway
The standard reference is Raue et al. 2009, and Wieland et al. 2021 uses the same definitions. A parameter is practically non-identifiable when its profile has a minimum but does not cross the chi-square threshold on one or both sides. The honest report has three parts: the finite bound only (for example "Ea >= L at 95%; no upper bound from these data"), the profile curve with the threshold line drawn, and a planned measurement that would close the open side, ideally checked by Monte Carlo.

### Cited Findings
- Raue et al. define practical non-identifiability as follows. The parameter is structurally identifiable and the likelihood has a unique minimum, but the likelihood-based confidence region is "infinitely extended in increasing and/or decreasing direction". — [Raue et al. 2009, Bioinformatics 25(15):1923-1929, doi:10.1093/bioinformatics/btp358](https://academic.oup.com/bioinformatics/article/25/15/1923/213246)
- One-sided intervals are explicitly allowed. Raue et al.: "The confidence interval of a practically non-identifiable parameter is not necessarily extended infinitely to both sides". Their worked example parameter p3 has a finite lower bound and an upper bound of +infinity, which is the same shape as our Ea problem. — [Raue et al. 2009](https://academic.oup.com/bioinformatics/article/25/15/1923/213246)
- The threshold Delta_alpha is the alpha-quantile of a chi-square distribution. df = 1 gives pointwise intervals for each parameter; df = number of parameters gives simultaneous intervals. Raue et al. call likelihood-based intervals "superior to asymptotic confidence intervals for finite samples". — [Raue et al. 2009](https://academic.oup.com/bioinformatics/article/25/15/1923/213246)
- Remedies proposed by Raue et al.:
  - More or better data, or better choice of measurement time points.
  - Judge "the impact of new measurements ... by Monte Carlo simulations", meaning re-profile with simulated extra data and see whether the interval closes.
  - Structural non-identifiability "cannot be resolved by a refinement of existing measurements". — [Raue et al. 2009](https://academic.oup.com/bioinformatics/article/25/15/1923/213246)
- Wieland et al. 2021 call a model and dataset practically identifiable if "the confidence intervals of all estimated parameters are of finite size". In their Fig. 1C the profile never reaches the threshold on one side, yet "a finite upper confidence bound can be derived". So the one finite bound is still a valid result to report. — [Wieland, Hauber, Rosenblatt, Tönsing, Timmer 2021, Curr Opin Syst Biol 25:60-69, arXiv:2102.05100](https://ar5iv.labs.arxiv.org/html/2102.05100)
- Wieland et al. say profile intervals can be asymmetric and "are invariant under re-parameterisations". Fisher-information (Hessian) intervals "are insensitive to practical non-identifiabilities" and can come out too wide or too narrow. — [Wieland et al. 2021](https://ar5iv.labs.arxiv.org/html/2102.05100)
- Remedies proposed by Wieland et al.:
  - Optimal experimental design guided by profile trajectories or prediction profiles.
  - Fixing parameters, which loses interpretive value.
  - Model reduction (Maiwald et al.) when a profile flattens toward one infinity, for example replacing an ODE by an algebraic relation or lumping states. Reduction steps "should always be documented together with the model".
  - They give no specific wording rule for reporting open intervals. — [Wieland et al. 2021](https://ar5iv.labs.arxiv.org/html/2102.05100)
- The prediction profile likelihood minimises the objective under the constraint that a prediction equals z. It carries data uncertainty into predictions even when parameters are not identifiable. — [Wieland et al. 2021](https://ar5iv.labs.arxiv.org/html/2102.05100)
- Simpson & Maclaren 2023, Profile-Wise Analysis (PWA):
  - Cut-off l* = -Delta_{nu,q}/2, where nu is the dimension of the interest parameter. For a scalar at 95% this is -1.92 log-likelihood units.
  - Prediction sets: evaluate the prediction along each profile path inside the confidence set, then take the union, which is conservative.
  - In 5000 simulated datasets the profile intervals covered the truth 94.7-95.0% of the time.
  - The interest parameter may be "any function of theta", with the nuisance parameters as its complement. This licenses profiling a derived quantity, such as a take-off temperature, instead of Ea.
  - They "deliberately focus ... on identifiable and reasonably well-behaved problems", so PWA gives no special rule for one-sided profiles. — [Simpson & Maclaren 2023, PLoS Comput Biol 19(9):e1011515, doi:10.1371/journal.pcbi.1011515](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011515)

### Inferences
- **Reporting format.** Report Ea as a one-sided lower bound with the profile plot, and state the highest Ea that was profiled. Never report a symmetric "x +/- y". If the high side crosses the threshold only because of a prior, a box bound or the kink, say so explicitly.
- **Detection checklist for this model:**
  1. Profile Ea well past 85 kJ/mol, out to a physically implausible value such as 150-200.
  2. Flag the run as "open" if the profile is still below threshold at the grid edge.
  3. Report the fraction of synthetic replicates whose interval is open or truncated at the grid edge.
  4. Put the profiled nuisance trajectories next to the profile, for example f0 and the 15 C take-off time against Ea. These show which parameter compensates along the ridge, which is the approach of Raue and Wieland.
- **Hessian intervals are not usable here.** With a kink, a Hessian/FIM interval is meaningless at the minimiser. Wieland's warning applies with extra force.

### Gaps
- None of the parts of Raue 2009, Wieland 2021 or Simpson & Maclaren 2023 I read gives a template sentence for one-sided intervals. "Report the finite bound" is shown in their figures and text but not written as a rule.
- Not opened in this pass:
  - Kreutz et al., FEBS J 2013, "Profile likelihood in systems biology".
  - Kreutz et al., BMC Syst Biol 2012, prediction confidence intervals.
  - Villaverde et al. reviews, for example "Benchmarking optimization methods" and the identifiability reviews in Bioinformatics and PLoS Comput Biol.
  - Their exact reporting recommendations are not verified here.

## (b) Bias near the take-off boundary; censoring view; validity of chi-square cut-offs

### Takeaway
Near a threshold or boundary the usual chi-square(1) profile cut-off of 3.84 (1.92 log-lik units) is not guaranteed.
- When the parameter sits on a boundary, the limit is a chi-square mixture (Self & Liang).
- For a threshold or change-point parameter, the LR statistic has a different law (Hansen 2000), with a 95% critical value of 7.35.
- The naive bootstrap is inconsistent at boundaries and for threshold points (Andrews 2000; Yu).

The honest fix is to calibrate the cut-off by parametric simulation at fixed Ea values (test inversion) and to report the simulated bias. The "no take-off at 15 C" series behaves like a censored observation and is best modelled that way.

### Cited Findings
- Hansen 2000, threshold regression:
  - The threshold estimate has a nonstandard asymptotic distribution.
  - Confidence sets come from inverting the LR statistic and are "asymptotically conservative".
  - The LR limit is pivotal under shrinking-threshold-effect asymptotics. It is an upper bound when the effect does not shrink. — [Hansen 2000, Econometrica 68(3):575-603](https://econometricsociety.org/publications/econometrica/browse/2000/05/01/sample-splitting-and-threshold-estimation)
- Limiting CDF of Hansen's LR statistic for the threshold: P(xi <= x) = (1 - exp(-x/2))^2. Critical values are c = -2 log(1 - sqrt(1 - a)): 5.94 at 90%, 7.35 at 95%, 10.59 at 99%. For comparison, chi-square(1) at 95% is 3.84. — secondary sources from search, including [Yu "Calibrate" WP](https://pweb.fbe.hku.hk/~pingyu/WorkingPapers/Calibrate.pdf), [Panel threshold lecture notes](https://openeclass.uom.gr/modules/document/file.php/MAE109/Week%204/Panel%20Threshold.pdf), and the [Hansen 2000 PDF](https://users.ssc.wisc.edu/~bhansen/papers/ecnmt_00.pdf). The PDF text could not be machine-read. One slide source gives 6.53 at 90%, which does not match the formula. 7.35 and 10.59 match across sources.
- Ping Yu argues that Hansen's critical values are too large if the confidence set is restricted to an interval, and recalibrates them for better coverage. — [Yu, Calibrate WP](https://pweb.fbe.hku.hk/~pingyu/WorkingPapers/Calibrate.pdf); [Yu, NewCV](https://pweb.fbe.hku.hk/~pingyu/Publications/NewCV.pdf)
- Self & Liang 1987, JASA 82:605-610:
  - When the true parameter is on the boundary of the parameter space, the LR statistic is asymptotically a chi-square mixture. The scalar case is 50:50 chi2_0 and chi2_1.
  - They also give a nuisance-on-boundary example where the limit is not a chi-square mixture.
  - Some of their cases were later challenged (Kopylev & Sinha 2011). — [Self & Liang 1987 PDF](https://www.stat.cmu.edu/~brian/nynke/726-2007/F%20-%20Neuron%20Firing%20Features%20-%20Sommer/self-liang-87.pdf); [arXiv 2509.00223](https://arxiv.org/html/2509.00223v1)
- Andrews 2000:
  - The standard bootstrap is inconsistent when the true parameter is on the boundary, shown with a location-model counterexample. The counterexample "generalizes to a wide variety of estimation problems".
  - An m-out-of-n bootstrap (subsampling, m/n -> 0) is consistent. — [Andrews 2000, Econometrica 68(2):399-405, doi:10.1111/1468-0262.00114](https://econometricsociety.org/publications/econometrica/2000/03/01/inconsistency-bootstrap-when-parameter-boundary-parameter-space)
- Ping Yu has a paper titled "The bootstrap in threshold regression" on bootstrap inconsistency for the threshold point. The title comes from the search listing; the PDF was not read. — [Yu, BootTR](https://pweb.fbe.hku.hk/~pingyu/Publications/BootTR.pdf)

### Inferences (my reasoning, not from a paper)
- **Why the estimate is pulled low (toward the identifiable side).**
  - Below about 85 kJ/mol the model gains a regime: the 15 C series can show a late, partial take-off. With noise, that extra freedom can fit upward noise at the end of the 15 C series, or trade off against the 20/25 C fits.
  - Above the boundary, the 15 C prediction is frozen as "no take-off", and the likelihood stops responding to Ea from that series.
  - The profile minimum therefore tends to fall where the model has the most freedom to absorb noise, which is just below or near the kink, not at the truth inside the flat region.
  - This is the same mechanism as one-sided flexibility near a boundary: estimates pile up at or near the boundary, as in the point mass of the Self & Liang mixture.
  - A low bias of about 12 kJ/mol with the truth in the upper part of intervals (position 0.73) fits this picture.
- **Why the worst replicates have the narrowest intervals.**
  - When the minimiser lands at or just below the kink, the objective rises sharply on the low side. That rise comes from the 20/25 C fits plus the forced take-off at 15 C.
  - The geometry of the kink can also make the high side cross the cut-off quickly in those noise realisations.
  - The resulting narrow interval reflects model geometry, not information. This is why interval width should not be read as precision in this model.
  - A negative correlation between width and error is a standard warning sign that the interval procedure is miscalibrated in that region. Report it as a diagnostic.
- **Censoring recast.**
  - A 15 C series that never takes off tells you only that the take-off time t_on(15) is later than the end of observation, or equivalently that f0 < f*(15 C).
  - This is exactly right-censoring. If take-off is made stochastic, the 15 C term becomes a survival probability P(t_on(15) > t_end | theta). Examples of stochastic take-off: fruit-to-fruit variation in f0, or a random threshold.
  - That term is smooth in Ea. It contributes a one-sided, monotone constraint instead of a kink.
  - Expected benefits:
    1. It removes the incentive to fit end-of-series noise with a spurious partial take-off, which should reduce the downward bias.
    2. It gives the censoring-based bound directly.
    3. It makes gradient-based samplers usable.
  - Analogy: Tobit/censored regression, where treating a censored observation as an exact one biases estimates. I did not fetch a source for this analogy.
- **Calibrating the cut-off (recommended approach).** Use a Neyman-style test inversion by parametric simulation:
  1. For each Ea0 on a grid, fit the model with Ea fixed at Ea0. This gives the constrained MLE of the nuisance parameters.
  2. Simulate many datasets from that constrained fit.
  3. Compute the profile LR statistic for Ea0 on each simulated dataset.
  4. Take the 95% quantile c(Ea0).
  5. Include Ea0 in the confidence set if the observed LR(Ea0) <= c(Ea0).

  This handles the nonstandard law near the kink without assuming 3.84, 2.71 or 7.35. It is a parametric bootstrap at fixed Ea0, not the naive bootstrap that Andrews shows fails. Expect c(Ea0) to differ from 3.84 near 85 kJ/mol.
- **Bias correction.**
  - Simulation-based bias correction (estimate the mean of the estimate minus the truth at several true Ea values, then invert, as in indirect inference) is possible.
  - Near a boundary the bias depends strongly on the true value, so a single additive correction is unreliable. I would present the bias curve (bias against true Ea) rather than "correct" the point estimate.
  - Better still, report the lower bound and drop the point estimate when the profile is open.

### Gaps
- Not fetched or verified this session:
  - Chernoff 1954 (Ann Math Stat), the boundary LR result.
  - Feldman & Cousins 1998, the unified Neyman construction with physical boundaries, which is the closest established analogue to the test inversion above.
- I found no paper that formally treats "no climacteric take-off" as censored information in a ripening ODE. The censoring recast is my inference.
- Exact Hansen 2000 table values were not read from the primary PDF.

## (c) Reparameterisations that remove the kink / ridge

### Takeaway
A one-to-one reparameterisation cannot create information. Profile intervals are invariant (Wieland 2021), so the open side of Ea stays open in any monotone transform of Ea. Reparameterising still helps in three ways:
1. It decorrelates Ea from the rate scale through a reference temperature, which is a well-established Arrhenius result.
2. It moves the kink onto a parameter-space boundary that is easy to interpret. Example: the take-off temperature T_crit, where "no take-off at 15 C" becomes T_crit > 15 C.
3. It lets you profile and report quantities the data do identify, such as rate ratios between 20 and 25 C or take-off times at 20/25 C, and treat Ea above the boundary as censored.

### Cited Findings
- Profile intervals are invariant under reparameterisation. — [Wieland et al. 2021](https://ar5iv.labs.arxiv.org/html/2102.05100)
- Schwaab & Pinto (2007) show that writing the Arrhenius equation at an optimal reference temperature removes the correlation between the pre-exponential factor and Ea and improves estimate precision. Rescaling also avoids numerical difficulty in nonlinear regression. — search summary of [WUR edepot 546115](https://edepot.wur.nl/546115) and [UdelaR course resource](https://eva.fing.edu.uy/mod/resource/view.php?id=189762). The PDFs could not be machine-read in this session, so the exact Schwaab & Pinto citation and DOI are unverified (see Gaps).
- Bayesian Arrhenius treatments sample Ea and the pre-exponential factor jointly and propagate them to other temperatures. A reference temperature (for example 298 K) is standard in recent Bayesian Arrhenius work. — [McCluskey, Coles & Morgan, arXiv 2512.17792](https://arxiv.org/html/2512.17792v3); [arXiv 2611.17264](https://arxiv.org/pdf/2611.17264)
- PWA allows profiling any function of theta as the interest parameter. — [Simpson & Maclaren 2023](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011515)

### Inferences
- **Reference-temperature form.** Write each Arrhenius rate as k(T) = k_ref · exp(-Ea/R · (1/T - 1/T_ref)) with T_ref near the data-weighted centre, about 20-22 C. This removes the k_ref-Ea ridge that exists even without the threshold. It is cheap and has no scientific cost. If the code uses k at 25 C as reference, moving T_ref to the middle of the data should already help optimisers and MCMC.
- **Log rate ratio.** Using r = ln(k25/k15) = (Ea/R)(1/T15 - 1/T25) is only a linear rescale of Ea. The kink stays, now at a fixed r. It does not fix anything by itself.
  - The 20-to-25 C ratio r_2025 is better. It is identified by take-off series that both ripen, so its profile should be closed.
  - Report r_2025, or the Ea implied by the 20/25 C data alone, as the identified quantity. Report the 15 C information separately as the censoring bound "Ea > L".
- **Take-off temperature T_crit, defined by f*(T_crit) = f0.**
  - The 15 C non-take-off becomes the simple inequality T_crit > 15 C, so the kink moves to a boundary of T_crit.
  - The profile in T_crit will still be flat beyond the 15 C boundary until the next temperature at which the data show take-off. The ridge remains, but it now has an obvious physical meaning: no data between 15 and 20 C.
  - This is likely the most honest parameter to report: "take-off temperature lies between 15 and about 20 C".
- **Threshold-crossing time.** Parameterising by take-off times t_on(20) and t_on(25), which are directly visible in the data, with Ea derived, makes the identified quantities explicit. Under the censoring view, t_on(15) > t_end is then a natural censored datum.
- **What reparameterisation cannot do.** Only one of three things narrows the upper side of Ea:
  1. A proper, literature-based prior, whose influence must then be reported.
  2. New data, such as a colder temperature that still ripens.
  3. A modelling assumption, such as tying the threshold's temperature dependence to the rate's Ea.

### Gaps
- The Schwaab & Pinto 2007 primary papers (Chem Eng Sci) were not read here. Verify the citation and DOI before use.
- I found no published example that reparameterises a climacteric/ripening ODE by take-off temperature. This is proposed by analogy.

## (d) Samplers and smoothing for kinked posteriors

### Takeaway
- Gradient-based HMC/NUTS struggles with discontinuities, and less so with kinks. Its integrator cannot see jumps, and relaxing a discontinuity changes the target distribution.
- Multi-chain and tempered samplers (parallel tempering) are the best-benchmarked fix for difficult systems-biology posteriors.
- No sampler can make a flat ridge to infinity converge. R-hat 1.55 is partly the true posterior shape, not only sampler failure. A proper prior bound on Ea is required, and the posterior on the ridge then equals the prior and must be reported as such.
- The best structural fix is a scientifically motivated soft threshold, such as random f0 or a stochastic take-off. It smooths the kink and also matches biological variation between fruit.

### Cited Findings
- In standard HMC the integrator only uses gradients, so it "ignores changes in the log likelihood due to discontinuities". Simulated trajectories are then inaccurate and acceptance can drop sharply. Discontinuous HMC (Nishimura, Dunson & Lu) is built for discontinuous and piecewise-smooth densities. — [Nishimura, Dunson & Lu, arXiv 1705.08510](https://arxiv.org/abs/1705.08510) (as summarised in search results)
- Reflective/refractive HMC handles discontinuous gradients by reflecting momentum at boundaries, but its local accuracy drops to O(epsilon) from O(epsilon^3). — [Probabilistic Path HMC, arXiv 1702.07814](https://ar5iv.labs.arxiv.org/html/1702.07814) (search summary)
- On the Stan forum, Betancourt (betanalpha) says the integrator would need to "jump" at discontinuities that discrete steps cannot detect. He says continuous relaxations make the sampler follow the embedding rather than the target, and he disputes DHMC. Nishimura replied that DHMC correctness has been checked empirically and independently validated (Zhou et al. 2019). This is an open disagreement among experts. — [Stan Discourse thread on DHMC](https://discourse.mc-stan.org/t/discontinuous-hamiltonian-monte-carlo-for-discrete-parameters-and-discontinuous-likelihoods/13939)
- Smoothing trades optimisation stability against estimation bias. A large smoothing scale "induces estimation bias", while a small one gives too little stabilisation. — [DePCoN preprint, arXiv 2603.12965](https://arxiv.org/html/2603.12965v1) (search summary)
- HADES-NN (Jo, Josić & Kim) fits a smooth surrogate to a discontinuous signal. The minima of the smoothed problem are proven to converge to the minimum of the original non-smooth loss. — search summary; the arXiv number is uncertain (listed near [arXiv 2308.07516](https://arxiv.org/pdf/2308.07516))
- Ballnus et al. 2017 benchmarked MCMC for ODE models over about 300,000 CPU hours:
  - Multi-chain methods beat single-chain methods overall.
  - Only parallel tempering captured both modes in a bimodal example in most runs.
  - State-of-the-art MCMC "has problems ... especially in the presence of non-identifiabilities". — [Ballnus et al. 2017, BMC Syst Biol 11:63, doi:10.1186/s12918-017-0433-1](https://pmc.ncbi.nlm.nih.gov/articles/PMC5482939)
- Gupta et al. compared parallel tempering with Metropolis-Hastings on six biological models. PT sped up convergence on simple models and often converged on complex models where MH got stuck in local minima. — [Gupta, Hainsworth, Hogg, Lee, Faeder, arXiv 1801.09831](https://arxiv.org/abs/1801.09831)
- Small numerical errors in the forward ODE solver can introduce significant bias into inference. This matters for kinks near event times. — [Understanding the impact of numerical solvers on inference for ODE models, PMC10914510](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10914510/)

### Inferences
- **The model has a kink, not a jump.** The likelihood is continuous in Ea, but its derivative jumps at the take-off boundary. NUTS can cross a kink but adapts poorly to the ridge beyond it. Ensemble (affine-invariant) samplers also struggle, because the ridge is long, curved and unbounded.
- **Recommended order of fixes:**
  1. Put a proper, weakly informative prior on Ea, for example bounded by literature values for fruit ripening Ea. Report prior-vs-posterior overlays so readers see where the posterior simply returns the prior.
  2. Use the reference-temperature parameterisation (section c).
  3. Make the threshold soft for a biological reason, for example a lognormal f0 across fruit, or a logistic take-off probability with a width parameter. Fix the width from data or a prior; do not let it collapse to zero.
  4. If you keep the hard threshold, use parallel tempering, or a sequential Monte Carlo sampler with tempering. Expect the ridge to still show high R-hat unless the prior bounds it. R-hat > 1.01 is then evidence of a non-identified direction, not a bug to tune away.
- **Test smoothing bias directly.** Fit the synthetic replicates with the soft-threshold model at two or three widths and check whether the 12 kJ/mol bias shrinks. The smoothing-bias literature cited above says this check is needed.

### Gaps
- I found no Stan case study specific to non-smooth ODE likelihoods. The Stan User's Guide advice on avoiding discontinuities (for example inv_logit instead of step functions) was not fetched.
- I found no direct empirical evidence that sigmoid relaxation of a biological take-off threshold fixes HMC convergence. Support is indirect.

## (e) Experimental design to break the ridge, and how others present such results

### Takeaway
The established remedy is new data, chosen by simulated re-profiling (Raue 2009; Wieland 2021). For this model the information gap is the band between 15 C (no take-off) and 20 C (take-off). Options:
- a temperature that still ripens, for example 17-18 C;
- a longer 15 C observation, so a late take-off can be seen or excluded;
- an ethylene-treated 15 C arm, which separates the threshold from the rate temperature dependence.

For presentation, the literature shows profile plots with threshold lines, one-sided bounds, prediction profiles, and simulation coverage tables.

### Cited Findings
- Evaluate candidate new measurements by Monte Carlo simulation and re-profile. Better time points or more replicates can resolve practical non-identifiability. — [Raue et al. 2009](https://academic.oup.com/bioinformatics/article/25/15/1923/213246)
- Optimal experimental design can be guided by profile trajectories and prediction profiles. — [Wieland et al. 2021](https://ar5iv.labs.arxiv.org/html/2102.05100)
- PWA reports profile plots, bivariate profiles (banana-shaped contours show coupled parameters) and union prediction sets. It validates coverage by repeated simulation: 5000 datasets, about 95% coverage. — [Simpson & Maclaren 2023](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011515)
- Raue et al. show their non-identifiable parameter as a one-sided interval (finite lower bound, +infinity upper bound) next to the profile and nuisance trajectories. — [Raue et al. 2009](https://academic.oup.com/bioinformatics/article/25/15/1923/213246)
- Ballnus et al. report sampler failures as findings, linked to non-identifiability and the dynamical regime. — [Ballnus et al. 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5482939)

### Inferences
- **Design simulation to run before collecting data.** For each candidate design, simulate data at true Ea in {80, 90, 100} and re-run the profile. Record whether the upper bound closes and by how much the bias falls. Candidate designs:
  - (i) add an arm at 17.5 C;
  - (ii) extend the 15 C series by X days;
  - (iii) add an exogenous-ethylene 15 C arm.

  The exogenous arm forces take-off, so its rate depends on the Arrhenius rate terms and not on the f0 > f*(T) condition. That separates "can it start" from "how fast does it go".
- **Suggested presentation for a paper or abstract:**
  1. A profile-likelihood figure for Ea with the 95% cut-off line and the open side marked. Optionally add the simulation-calibrated cut-off curve.
  2. A table giving Ea as "> L (one-sided 95%)", with the identified quantities beside it (r_2025 or t_on(20/25) with closed intervals).
  3. A synthetic-recovery table: bias, RMSE, coverage, median width, fraction of open intervals, truth position in interval, and the width-vs-error Spearman correlation reported plainly as a miscalibration warning.
  4. MCMC diagnostics with the prior overlay, stating that the posterior above about 85 kJ/mol is prior-dominated.
  5. One sentence of framing: "Ea is bounded below by the absence of take-off at 15 C. Its upper value is not identified by data at 15/20/25 C."
- **Coverage claim.** Coverage of 8/8 with only 8 replicates is weak evidence. The exact (Clopper-Pearson) lower bound for 8/8 is 0.05^(1/8) = 0.69 one-sided 95%, or 0.025^(1/8) = 0.63 two-sided. Report that alongside the coverage.

### Gaps
- I found no postharvest or climacteric ripening paper that presents threshold-induced non-identifiability of Ea, so there is no in-field presentation precedent. Postharvest chilling/threshold models were not searched in this pass.
- Optimal-design software and criteria (for example profile-based OED in Data2Dynamics or pyPESTO) were not checked.
