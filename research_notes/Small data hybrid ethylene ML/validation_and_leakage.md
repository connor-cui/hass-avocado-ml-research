# Validation, model selection, leakage and uncertainty for a hybrid mechanistic/ML ethylene model with 5 independent groups

Scope: 30 time-series means from 5 barrels (independent biological groups) of one 'Hass' harvest; Ridge plus augmentation hybrid compared with the published mechanistic baseline M0. Arithmetic specific to n_groups = 5 (counts of sign patterns, conformal ranks, t quantiles) is worked out by the researcher from the cited methods and labelled as inference where no source gives it directly.

Evidence labels used below: **[Established]** = peer-reviewed method or consensus guideline. **[Opinion]** = a recommendation or argument in one source. **[Inference]** = this note's own derivation for n = 5.

## Q1. Outer/inner CV design with 5 groups; selection bias and variance of LOGO; how to report

### Takeaway
Keep leave-one-barrel-out (LOBO) as the only primary outer loop, with every data-dependent step (Ridge alpha, augmentation settings, and any refit of mechanistic parameters) inside it. Treat its 5 fold errors as 5 strongly correlated, high-variance numbers: report each one. Report the temperature holdouts separately as named stress tests, not averaged into the primary metric. Repeating LOBO adds nothing because it is deterministic. Do not report the inner-CV minimum as performance.

### Cited Findings
- [Established] If CV is used both to tune a model and to estimate its error, the estimate can be badly optimistic. Nested CV, with selection repeated inside each outer training fold, gave an almost unbiased estimate that matched an independent test set. — [Varma & Simon 2006, BMC Bioinformatics, doi:10.1186/1471-2105-7-91](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC1397873/)
- [Established] Over-fitting the model-selection criterion (hyperparameter tuning) can be comparable in size to differences between learning algorithms. Selection bias makes common evaluation protocols unreliable. The authors say the issue is not specific to CV and also affects criteria such as evidence maximisation. — [Cawley & Talbot 2010, JMLR 11:2079–2107](https://www.jmlr.org/papers/v11/cawley10a.html)
- [Established] The minimum CV error is biased downward. Tibshirani & Tibshirani estimate the bias with no extra fits: Bias_hat = (1/K) Σ_k [e_k(θ_hat) − e_k(θ_hat_k)], where e_k is fold k's error curve, θ_hat is the overall CV minimiser and θ_hat_k is fold k's own minimiser. The adjusted error is CV(θ_hat) + Bias_hat. The bias is larger when signal-to-noise is low. — [Tibshirani & Tibshirani 2009, Ann. Appl. Stat., doi:10.1214/08-AOAS224](https://www.stat.cmu.edu/~ryantibs/papers/cvbias.pdf)
- [Established] Krstajic et al. name four pitfalls: selecting variables before CV instead of within it, selecting a model from a single CV run, reporting the CV error of the selected model as its error estimate, and reporting a single nested-CV error. They recommend repeated grid-search CV for selection and repeated nested CV for assessment. — [Krstajic et al. 2014, J. Cheminform. 6:10, doi:10.1186/1758-2946-6-10](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3994246/)
- [Established] CV does not estimate the error of the particular model fitted to the data at hand. For OLS it estimates the average error over models fitted to other training sets from the same population. Naive CV confidence intervals can undercover badly: in one example, nominal 10% miscoverage became 31%, and intervals had to widen by about 1.6x. The cause is correlation between fold errors. There is no unbiased estimator of the variance of the CV estimate from a single CV run (Bengio & Grandvalet 2004). — [Bates, Hastie & Tibshirani 2023/24, JASA, doi:10.1080/01621459.2023.2197686; arXiv:2104.00673](https://arxiv.org/abs/2104.00673)
- [Established] Bates et al.'s nested CV (NCV) estimates the MSE of the CV estimate. It holds out fold k, runs (K−1)-fold CV on the rest, and repeats over R random fold assignments (200 in their experiments). It rescales MSE_hat by (K−1)/K, applies a bias correction, and forms the interval Err_hat − bias_hat ± z·sqrt(MSE_hat). — [Bates et al., arXiv:2104.00673, Sec. 4 & Alg. 1](https://arxiv.org/pdf/2104.00673)
- [Established] When data have grouped, temporal, spatial or hierarchical structure, random CV seriously underestimates predictive error. Blocking by the structure, for example a random-effect group, is nearly always more appropriate when the goal is predicting new data. Blocking can force extrapolation by narrowing the predictor range seen in training, so the block design should match the intended prediction target. — [Roberts et al. 2017, Ecography 40:913–929, doi:10.1111/ecog.02881](https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf)
- [Established] Nonindependence between training and test samples (Kapoor & Narayanan's L3.2), such as observations from the same unit appearing in both, is a leakage type. The paper recommends block CV for such dependencies. — [Kapoor & Narayanan 2023, Patterns 4:100804, doi:10.1016/j.patter.2023.100804](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856)
- [Opinion, domain] A plant-modelling review notes that a Rubisco ML model used only leave-one-out CV, with no independent validation, because data were limited. The review says this "may limit the generalizability" outside the training range. It recommends trying simpler models first for explainability and lower overfitting risk. — [Wendering & Nikoloski 2026, J. Exp. Bot., doi:10.1093/jxb/erag400](https://academic.oup.com/jxb/advance-article/doi/10.1093/jxb/erag400/8762412) (local copy `papers/synthetic_data_methods/Wendering_Nikoloski_2026_Mechanistic_ML.pdf`, pp. 14 and 21–22)

### Inferences
- [Inference] **Design for n = 5.**
  - Outer loop: 5 LOBO folds, each training on 4 barrels and testing on 1.
  - Inner loop: LOBO over the 4 training barrels (4 folds, each training on 3 barrels) selects Ridge alpha and augmentation settings, and refits any mechanistic parameters the hybrid uses.
  - The selected configuration is refit on all 4 outer-training barrels and scored once on the held-out barrel.
  - The final deployed model is selected by plain LOBO on all 5 barrels. Its reported performance is the outer nested estimate, never the inner minimum (Varma & Simon; Krstajic).
- [Inference] **Repetition is meaningless for LOBO.** With 5 groups, LOBO has exactly one partition, so Krstajic-style repeats are only possible with leave-2-barrels-out (C(5,2) = 10 splits, each training on 3 barrels).
  - Leave-2-out is more pessimistic because training drops from 80% to 60% of barrels.
  - Use it only as a sensitivity analysis of how strongly the conclusion depends on training-set size, not as the primary estimate.
- [Inference] **Bates et al.'s NCV interval is not usable here as written.** It assumes i.i.d. points and many random repartitions (R = 200), which 5 groups cannot supply. Its main message still applies: naive SE across folds is too small.
  - Do not report mean ± SD/sqrt(5) of LOBO fold errors as a CI without a correction.
  - Prefer the per-barrel paired tests in Q3.
- [Inference] **Correlation and variance are severe.** Any two LOBO training sets share 3 of their 4 barrels, so fold errors are strongly positively correlated through training. Each fold error is also one barrel's sample, so between-barrel biological variance dominates. The equal-barrel MAE is an average of 5 such numbers.
  - Report all 5 per-barrel values next to the mean, in a table or dot plot.
  - Report the per-barrel range, and state "n = 5 groups, 1 harvest".
- [Inference] **Limit the selection grid.** With a 4-fold inner loop, each extra candidate (alpha × augmentation combination) raises the optimism of the inner minimum (Cawley & Talbot; Tibshirani & Tibshirani).
  - Predeclare a short grid, for example 5–7 log-spaced alphas and ≤ 3 augmentation settings.
  - Report the Tibshirani & Tibshirani Bias_hat for the inner selection as a diagnostic.
  - Consider choosing the most regularised candidate whose inner error is within one inner-fold SE of the minimum, the "one-SE rule". Hastie, Tibshirani & Friedman's ESL is the usual reference; it was not fetched here.
- [Inference] **Temperature folds.**
  - (a) The fold that contains a single barrel is the same split as one LOBO fold. Counting it again double-weights that barrel, so drop it from any pooled metric or label it as a duplicate.
  - (b) The 10 °C holdout is interpolation and the 20 °C holdout is extrapolation. These estimate different things (Roberts et al.: blocking induces extrapolation), so report them as separate named stress tests, each with its barrel count (n = 1 or 2). Never average them with LOBO.
  - (c) The selection rule should not gate on a single 20 °C number with n = 1–2 barrels without a margin (see Q4).

### Gaps
- No source found gives quantitative selection-bias magnitudes specifically for K = 5 group folds. The literature results are for i.i.d. points or larger n.
- The exact claim in Krstajic et al.'s algorithms about stratification and repeat counts was taken from the abstract, not the full text.

## Q2. Making the in-sample mechanistic baseline comparable; leakage via pre-fitted models

### Takeaway
M0 with published parameters estimated from all 5 barrels is an in-sample (training-set) score. Comparing it with an out-of-fold hybrid score is a leakage-type unfair comparison. Refit M0's estimated parameters inside every outer fold, using only the 4 training barrels and the same estimator, bounds and starts. Report "M0-published" only as a labelled optimistic reference. Any M0 output that feeds the hybrid (an offset, feature or residual target) must also come from the fold-refit M0, or the hybrid inherits the leak.

### Cited Findings
- [Established] Kapoor & Narayanan's taxonomy has eight leakage types:
  - L1.1: no test set (same data for training and testing)
  - L1.2: pre-processing on training and test together
  - L1.3: feature selection on training and test together
  - L1.4: duplicates across sets
  - L2: illegitimate features
  - L3.1: temporal leakage
  - L3.2: nonindependence between training and test
  - L3.3: sampling bias in the test distribution

  Leakage affected 294 papers across 17 fields. The authors propose model info sheets: 21 questions that argue clean train/test separation, legitimacy of every feature, and a test set drawn from the distribution of interest. — [Kapoor & Narayanan 2023, Patterns, doi:10.1016/j.patter.2023.100804](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856); [project site](https://reproducible.cs.princeton.edu/)
- [Established] All training, including selection and estimation, must happen inside the CV loop on data not left out. Otherwise the guarantee of unbiased error estimation no longer holds. — [Varma & Simon 2006](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC1397873/)
- [Established] Hybrid bioprocess models separate a training set used to estimate parameters, a validation set used to stop estimation, and an independent test set. The authors also suggest including a repeated experiment to estimate system noise. — [Pinto et al. 2019, Bioprocess Biosyst. Eng. (bootstrap-aggregated hybrid models), doi:10.1007/s00449-019-02181-y](https://springerlink.bibliotecabuap.elogim.com/content/pdf/10.1007/s00449-019-02181-y.pdf) (seen via search snippet only)
- [Opinion, domain] Fitted mechanistic parameters often have alternative parameterisations of equal fit quality. Practically unidentifiable parameters can absorb measurement noise, so a model fits well but fails at interpolation. ML approaches that return a single parameterisation can mislead without uncertainty and identifiability analysis. — [Wendering & Nikoloski 2026, doi:10.1093/jxb/erag400](https://academic.oup.com/jxb/advance-article/doi/10.1093/jxb/erag400/8762412) (pp. 5, 21–22)

### Inferences
- [Inference] The current M0 is a case of L1.1 for the baseline arm: M0's parameters saw the test barrel. The comparison "hybrid out-of-fold vs M0 in-sample" is biased against the hybrid. Even so, the "better than M0" rule is not conservative in general. If the hybrid uses M0 predictions with all-barrel parameters as an offset or feature, that is L1.2/L1.3-style leakage into the hybrid as well, and it can bias in either direction.
- [Inference] **Procedure (fold-fair baseline, "M0-CV").** For each outer fold b:
  1. Re-estimate exactly the parameters that the original authors estimated from data, on barrels ≠ b. Keep their objective, weighting, bounds, starting values and fixed constants (fixed literature constants stay fixed).
  2. Record convergence, parameter values and their spread across folds. The spread is itself an identifiability diagnostic (Wendering & Nikoloski).
  3. Predict barrel b.
  4. Build hybrid features and offsets from this fold's M0.
  5. In the inner loop, refit M0 again on the 3 inner-training barrels if the hybrid's inner selection depends on M0 outputs.
- [Inference] **Report three rows:**
  - M0-published, in-sample, labelled "optimistic reference, not a fair comparator"
  - M0-CV, fold-refit
  - Hybrid-CV

  The decision rule compares Hybrid-CV with M0-CV only.
- [Inference] If refitting M0 per fold is impossible (for example, non-reproducible estimation), keep M0 published but state the comparison is asymmetric. Consider adding a fold-fair simple baseline, such as a per-temperature mean curve or a Ridge model on time and temperature only, so the hybrid is judged against at least one honest comparator. REFORMS asks for appropriate baselines (Q6).

### Gaps
- I found no paper that specifically quantifies the bias from comparing out-of-fold ML models with in-sample published mechanistic baselines. The recommendation follows from the general leakage and nested-CV principles above.
- Whether the original Hass-avocado estimation can be reproduced exactly (objective weights, starting values) could not be checked from web sources.

## Q3. Defensible uncertainty quantification with 5 groups

### Takeaway
The unit of inference is the barrel, so every UQ method has at most 5 independent observations. The most transparent primary analysis has four parts:
- report the 5 per-barrel paired differences d_b
- give a t-interval with 4 df
- run an exact sign-flip test (minimum one-sided p = 1/32 ≈ 0.031; minimum two-sided p = 2/32 = 0.0625, so two-sided p < 0.05 is impossible)
- optionally give a Bayesian estimate with a stated prior and a ROPE

Naive bootstraps over 5 groups undercover. Conformal intervals over 5 groups can reach at most about 83% guaranteed group-level coverage.

### Cited Findings
- [Established] Cluster-robust inference over-rejects with few (5–30) clusters. Cameron, Gelbach & Miller show that cluster bootstrap-t methods reduce 10% actual rejection rates to the nominal 5%, and that the wild cluster bootstrap outperforms the pairs cluster bootstrap. Their examples go down to 5 clusters. — [Cameron, Gelbach & Miller 2008, Rev. Econ. Stat. 90(3):414–427](https://econpapers.repec.org/RePEc:tpr:restat:v:90:y:2008:i:3:p:414-427)
- [Established] The two-point (Rademacher) wild cluster bootstrap breaks down with very few clusters. Webb's 6-point weight distribution (±sqrt(1/2), ±1, ±sqrt(3/2), each with probability 1/6) performs well even with 5 clusters. — [Webb, Queen's Econ. WP 1315](https://ageconsearch.umn.edu/record/274640/files/qed_wp_1315.pdf); [Stata wildbootstrap manual](https://www.stata.com/manuals/rwildbootstrap.pdf)
- [Established] Standard conformal validity relies on exchangeability, which fails when observations come from distinct groups. For two-layer hierarchical data, Dunn, Wasserman & Ramdas give group-level methods (CDF pooling, single and repeated subsampling of one observation per group), and repeated subsampling balanced coverage and set size best in simulation. — [Dunn, Wasserman & Ramdas 2023, JASA 118(544):2491–2502; arXiv:1809.07441](https://arxiv.org/abs/1809.07441v4)
- [Established] Hierarchical conformal prediction gives marginal coverage under hierarchical exchangeability. It generalises some of Dunn et al.'s methods. — [Lee, Barber & Willett, "Distribution-free inference with hierarchical data", arXiv:2306.06342](https://arxiv.org/html/2306.06342v4)
- [Established] Benavoli et al. argue for Bayesian comparison of learners with a region of practical equivalence (ROPE). They provide a Bayesian correlated t-test for CV results, which accounts for correlation between folds, and a Bayesian signed-rank test. — [Benavoli, Corani, Demšar & Zaffalon 2017, JMLR 18(77):1–36](https://jmlr.org/papers/v18/16-305.html)
- [Established] The naive variance of a CV estimate is too small because fold errors are correlated. Nadeau & Bengio (2003) proposed resampling corrections. — [Bates et al., arXiv:2104.00673, Sec. 1.2](https://arxiv.org/abs/2104.00673)
- [Opinion, domain] Parameter-estimation approaches that account for uncertainty, such as Bayesian ones, are preferred to reporting a single fitted parameter set. — [Wendering & Nikoloski 2026](https://academic.oup.com/jxb/advance-article/doi/10.1093/jxb/erag400/8762412) (p. 5)

### Inferences
- [Inference] **Primary paired analysis (exact procedure).**
  1. For each barrel b = 1..5, compute d_b = MAE_hybrid,b − MAE_M0-CV,b over that barrel's held-out points.
  2. Point estimate: d_bar = mean(d_b).
  3. 95% CI: d_bar ± t_{0.975,4} · s_d/sqrt(5), with t_{0.975,4} = 2.776. The 90% CI used for TOST uses t_{0.95,4} = 2.132.
  4. Report every d_b and the count of barrels where the hybrid is better (k of 5).
- [Inference] **Exact sign-flip (Fisher–Pitman) permutation test.** Compute T = Σ d_b and enumerate all 2^5 = 32 sign patterns ε ∈ {±1}^5, giving T_ε = Σ ε_b d_b.
  - One-sided p = #{ε : T_ε ≤ T_obs}/32 when testing "hybrid lower MAE".
  - The smallest one-sided p is 1/32 = 0.03125, reached only when all 5 d_b < 0.
  - The smallest two-sided p is 0.0625, so a two-sided 5% test can never reject.
  - The Wilcoxon signed-rank test with n = 5 has the same floor.
  - Report the p-value as "exact, 32 permutations", and predeclare one-sided testing if it is used.
- [Inference] **Group bootstrap limits.** Resampling 5 barrels with replacement yields only C(9,5) = 126 distinct multisets. Percentile intervals inherit the plug-in variance (divisor n) and undercover with 5 clusters, consistent with Cameron et al. on few clusters.
  - If a bootstrap is used, use a wild cluster bootstrap-t with Webb 6-point weights (6^5 = 7,776 distinct draws), applied to the per-barrel paired differences or residuals.
  - Present it as a sensitivity analysis, not the primary interval.
- [Inference] **Corrected resampled t (Nadeau–Bengio style).** Under LOBO, n_test/n_train = 1/4, so the corrected variance multiplier is (1/5 + 1/4) = 0.45 instead of 1/5. That is a 2.25x variance inflation, or 1.5x SE inflation, of the naive fold-mean SE.
  - The formula is recalled from Nadeau & Bengio 2003 (Machine Learning 52:239–281, doi:10.1023/A:1024068626366) and was not re-fetched in this session. Verify it before use.
  - Benavoli et al.'s Bayesian correlated t-test uses the same correlation heuristic, ρ = n_test/n_total = 1/5 for LOBO. This is also recalled, so verify against JMLR 18(77).
- [Inference] **Bayesian hierarchical model.** A model of per-barrel errors, d_b ~ Normal(μ, σ_b² + τ²), with τ the between-barrel SD, is defensible only with an explicitly stated, weakly informative prior on τ. Five groups barely inform τ.
  - Gelman (2006, Bayesian Analysis 1(3):515–534, doi:10.1214/06-BA117A; not fetched here) recommends half-t or half-Cauchy priors for few groups.
  - Report a prior-sensitivity check, plus P(μ < −Δ), P(|μ| < Δ) and P(μ > Δ) for a predeclared ROPE Δ, following Benavoli et al.
- [Inference] **Conformal prediction intervals with 5 groups.**
  1. Use group-level scores: for each LOBO fold, s_b is either the maximum absolute residual over barrel b's held-out trajectory (a simultaneous band) or the residual of one randomly sampled time point per barrel, repeated (Dunn et al. repeated subsampling, a pointwise band).
  2. With n = 5 exchangeable barrel scores, the split/jackknife-style quantile index is k = ceil((n+1)(1−α)). This is finite only if (n+1)(1−α) ≤ 5, i.e. α ≥ 1/6.
  3. Using the largest of the 5 scores gives guaranteed marginal coverage ≥ 5/6 ≈ 83.3% for a new barrel from the same population (same harvest).
  4. A 90% or 95% conformal band is not achievable with 5 groups; it would be infinite.
  5. Jackknife+ over groups only guarantees 1 − 2α (Barber et al. 2021, Ann. Stat. 49(1):486–507, doi:10.1214/20-AOS1965; not fetched).
  6. Coverage is for barrels exchangeable with these 5 from one harvest. It does not extend to other harvests, orchards or temperatures outside the training range.
- [Inference] **Do not use the 30 time-point residuals as independent samples** for any interval or test. That is L3.2 nonindependence. The 6 points within a barrel are autocorrelated means.

### Gaps
- I did not retrieve the full text of Dunn et al. or Lee et al., so the exact finite-sample guarantees for repeated subsampling, and the "second-moment coverage" property, are unverified here.
- No source evaluated wild cluster bootstrap coverage for a paired difference of prediction errors (as opposed to regression coefficients) with 5 clusters.

## Q4. Practical-significance margins and equivalence (TOST) instead of zero-tolerance rules

### Takeaway
Replace "lower MAE and no worse on any secondary metric (zero tolerance)" with predeclared margins tied to measurement or digitisation error:
- superiority, or at least non-inferiority, on equal-barrel MAE
- non-inferiority within margin Δ_s on worst-barrel MAE, |bias| and 20 °C-holdout MAE

With 5 barrels, a 5%-level exact sign-flip TOST succeeds only if every barrel's difference lies inside the margin. That is a strict, transparent criterion.

### Cited Findings
- [Established] TOST rejects effects at least as large as a smallest effect size of interest (SESOI). It sets lower and upper equivalence bounds from the SESOI and declares equivalence when both one-sided tests reject, which is equivalent to the 1 − 2α (90%) CI lying inside the bounds. — [Lakens, Scheel & Isager 2018, AMPPS, doi:10.1177/2515245918770963](https://pmc.ncbi.nlm.nih.gov/articles/PMC5502906)
- [Established] TOST originates in pharmacokinetics (bioequivalence; Schuirmann 1987). When there is no theoretical bound, one fallback is the smallest effect the design can detect. A critic calls this fallback circular, so bounds should preferably come from substantive considerations. — [Lakens 2017, SPPS, doi:10.1177/1948550617697177](https://pmc.ncbi.nlm.nih.gov/articles/PMC5502906); [critique summary](https://r-bloggers.com/?p=160196)
- [Established] The Bayesian alternative is a region of practical equivalence (ROPE) on the posterior of the performance difference. — [Benavoli et al. 2017, JMLR](https://jmlr.org/papers/v18/16-305.html)
- [Opinion] Isager & Fitzgerald's three-sided testing extends TOST to separate "meaningfully better", "equivalent" and "meaningfully worse". — [summary via search; Isager & Fitzgerald 2024](https://papers.tinbergen.nl/24077.pdf)

### Inferences
- [Inference] **Setting Δ from data error (predeclare before unblinding the outer folds).**
  - Let σ_m be the per-point measurement-plus-digitisation SD of the efflux means, from (i) replicate SE reported in the source, and/or (ii) re-digitising each figure twice and taking SD(diff)/sqrt(2).
  - For Gaussian error, the MAE that even a perfect model scores is E|e| = σ_m·sqrt(2/π) ≈ 0.80σ_m. This is the noise floor.
  - A defensible SESOI for an MAE difference is Δ = max(0.80σ_m, c·MAE_M0-CV), with c predeclared (for example 0.10).
  - Δ_s for worst-barrel MAE and for the 20 °C holdout should be at least as large as Δ, because each is a single-barrel quantity.
- [Inference] **Decision rule (replaces zero tolerance).**
  - Primary: the hybrid is "better" if the 95% CI upper bound of d_bar is < 0, or < −Δ if the claim is "meaningfully better". The exact one-sided sign-flip p, at most 1/32 if all 5 barrels improve, is reported alongside.
  - Secondary non-inferiority: for each secondary metric m, the one-sided 95% upper bound of (hybrid − M0-CV) must be < Δ_s,m.
  - With n = 1–2 barrels in the 20 °C holdout, no interval is meaningful. Apply only the point rule "hybrid 20 °C MAE − M0-CV 20 °C MAE < Δ_s" and label it descriptive.
- [Inference] **Exact sign-flip TOST with 5 barrels.** The lower test uses x_b = d_b + Δ. Its observed sum equals the maximum over the 32 sign flips only if every x_b ≥ 0, so p = 1/32 iff all d_b > −Δ. With one barrel outside the margin, p ≥ 2/32 = 0.0625 > 0.05. The same holds for the upper test. Equivalence at α = 0.05 therefore requires all five d_b ∈ (−Δ, Δ). This is a strict but interpretable criterion; say so explicitly in the report.
- [Inference] **Why zero tolerance is a problem here.** With 5 barrels and a single 20 °C value, any one noisy barrel can flip the decision. The rule's false-rejection rate grows with the number of secondary metrics, since each metric compared with zero tolerance has about a 50% chance of a worse value even when the models are truly equivalent. With 3 secondary metrics, a truly equivalent hybrid would fail roughly 1 − 0.5³ ≈ 88% of the time if the metrics were independent. This is an illustrative calculation, not from a source.

### Gaps
- No source found that sets equivalence margins for ML model comparison from digitisation error specifically. The noise-floor formula is a standard property of the half-normal distribution, applied here by inference.
- The Isager & Fitzgerald 2024 citation was seen only through a search summary.

## Q5. Temporal leakage from same-day covariates (retrospective vs prospective inputs)

### Takeaway
Gas readings taken on the assay day (same-day CO2, O2, internal ethylene and the like) are legitimate only for a retrospective (nowcast or gap-filling) claim. For any forecasting or decision-support claim they are illegitimate features (L2) and temporal leakage (L3.1). Run and report two separate evaluation regimes, and allow only causally available inputs in the prospective one.

### Cited Findings
- [Established] L2, illegitimate features: features not available at prediction time, or proxies for the outcome, are leakage. Which features are legitimate is problem-specific and must be justified with domain expertise. — [Kapoor & Narayanan 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856)
- [Established] L3.1, temporal leakage: for predicting a future outcome, "the test set should not contain any data from a date before the training set". More generally, the model must not use information unavailable at prediction time. — [Kapoor & Narayanan 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856)
- [Established] Blocking CV by time is recommended for temporally structured data, to avoid underestimating error. — [Roberts et al. 2017](https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf)
- [Established] REFORMS asks authors to state the population or distribution the scientific claim covers. That determines which inputs are legitimate. — [Kapoor et al. 2024, Science Advances 10(18):eadk3452, doi:10.1126/sciadv.adk3452](https://reforms.cs.princeton.edu/)

### Inferences
- [Inference] **Classify every input in a feature table with three columns:** measured when (day relative to target), available at forecast origin? (Y/N), and physical link to the target.
  - Same-day gas readings that are mechanistically coupled to ethylene efflux, or are co-measured by the same instrument, are near-proxies of the outcome (L2).
- [Inference] **Regime R (retrospective or nowcast).** Inputs at day t are allowed to predict efflux at day t. The claim is limited to "reconstructing or interpolating efflux when gas data exist". Evaluate it with LOBO.
- [Inference] **Regime P (prospective or forecast).** Fix a forecast origin t0, for example storage day 0 or the last observed day. Inputs are restricted to:
  - storage temperature
  - time
  - initial conditions
  - measurements at or before t0

  Predict efflux at t0 + h for every horizon h. Report error by horizon. Combine it with LOBO, so the held-out barrel contributes nothing after t0. If the mechanistic ODE carries state forward, it must be initialised only from data ≤ t0.
- [Inference] Augmentation and any smoothing or interpolation must not use future points of the held-out barrel. Interpolating between days t−1 and t+1 to create a training sample at t leaks t+1 in regime P (L3.1/L1.2).
- [Inference] The "better than baseline" decision should be stated separately for R and P. M0, being an ODE driven by temperature and initial state, is naturally a regime-P model. Comparing a regime-R hybrid with a regime-P M0 confounds model quality with information access.

### Gaps
- No ethylene- or postharvest-specific source on causal input separation was found. The guidance generalises from the leakage taxonomy.

## Q6. Reporting standards for small-data ML in science

### Takeaway
Use REFORMS (32 items, 8 modules) as the primary checklist and attach a Kapoor–Narayanan model info sheet (21 leakage questions). TRIPOD+AI (27 items) is clinical, but its validation and reporting items are a useful cross-check. Small-n-specific items to state explicitly:
- the unit of independence (barrel)
- n_groups = 5 from one harvest
- per-group results
- how baselines were fit
- the uncertainty method and its limits

### Cited Findings
- [Established] REFORMS is a 32-item checklist across 8 modules, with paired guidelines (text S1), built by a 19-author cross-disciplinary consensus. It is intended for researchers, referees and journals. Authors report the section or page where each item is addressed. Its first study-goal item asks for the population or distribution about which the scientific claim is made. — [Kapoor et al. 2024, Sci. Adv. 10:eadk3452, doi:10.1126/sciadv.adk3452](https://reforms.cs.princeton.edu/); [PMC11092361](https://pmc.ncbi.nlm.nih.gov/articles/PMC11092361)
- [Established] The model info sheet is a 21-question template, inspired by model cards, that argues the absence of each leakage type. Its claims are verifiable only with computational reproducibility: code, data and environment. — [Kapoor & Narayanan 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856); [template](https://reproducible.cs.princeton.edu/)
- [Established] TRIPOD+AI (BMJ 2024;385:e078378) is a 27-item checklist, with an expanded checklist and a 13-item abstract checklist. It supersedes TRIPOD 2015. — [Collins et al. 2024, BMJ, doi:10.1136/bmj-2023-078378](https://epub.ub.uni-muenchen.de/116670/1/bmj-2023-078378.full.pdf)
- [Opinion, domain] Plant mechanistic/ML studies should check parameter identifiability (citing Wieland et al. 2021) and sensitivities, and should acknowledge that surrogates rarely generalise beyond training conditions. — [Wendering & Nikoloski 2026](https://academic.oup.com/jxb/advance-article/doi/10.1093/jxb/erag400/8762412) (pp. 21–22)

### Inferences
- [Inference] **Minimal reporting block for this study.** These items map onto the REFORMS modules: study goals, data, preprocessing, modelling, leakage, metrics/uncertainty, generalisability.
  - The claim's population: 'Hass' barrels from one harvest, at the studied temperatures.
  - Independence unit (barrel) and n = 5. Time points are not independent.
  - The full CV diagram (outer LOBO, inner LOBO, what was refit where), including M0-CV.
  - A table of the 5 per-barrel metrics for each model.
  - Paired d_b, t-interval (4 df), exact sign-flip p with the 1/32 floor, Δ and its derivation.
  - Temperature stress tests labelled interpolation or extrapolation with their barrel counts.
  - The feature-availability table (Regime R vs Regime P).
  - The augmentation settings and confirmation that augmentation happened inside training folds only.
  - A statement that one harvest gives no evidence about between-harvest variation.
- [Inference] TRIPOD+AI's exact item numbers for internal validation conflict between secondary sources (12c vs 12f). Cite the item text from the BMJ article, not a number.

### Gaps
- I could not retrieve the full REFORMS item list (PMC returned a CAPTCHA page, which was not bypassed), so specific REFORMS item numbers are not given.
- The TRIPOD+AI internal-validation item number is unverified; secondary sources disagree.
