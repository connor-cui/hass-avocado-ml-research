# Exhaustive, honest ML benchmarking on tiny grouped time-series data (55 pts / 9 groups; 69 pts / 7 groups) and measuring component reliance

Source-verification legend. **[F]** means the content was fetched or search-confirmed in this session (16 Nov 2026). **[K]** means a standard reference cited from prior knowledge whose URL/DOI is well known but whose text was not re-fetched this session. Re-check [K] items before quoting exact wording. Numbers derived by arithmetic are labelled as inference.

---

## Q1. Selection bias when testing hundreds or thousands of configurations, and how to report the best model

### Takeaway
The minimum CV error over many configurations is an optimistically biased estimate. With 7 to 9 groups that bias can be as large as the real differences between model families. The only clean headline number comes from treating the whole configuration space (family x hyperparameters x hybrid variant x feature set) as one selectable hyperparameter, choosing it inside each outer LOGO fold, and reporting the outer score of that procedure. Per-configuration outer scores can still be shown, but only as descriptive "leaderboard" numbers that carry selection bias, never as the result.

### Cited Findings
- Cawley & Talbot: low variance of the model-selection criterion matters at least as much as unbiasedness. Non-negligible variance lets model selection over-fit the criterion. The resulting performance loss is "often comparable" to the differences between learning algorithms, and common evaluation protocols are biased by it. This applies to any criterion evaluated on a finite sample (CV, Bayesian evidence, bounds). JMLR 11(70):2079-2107, 2010. [F] — [JMLR](https://jmlr.org/papers/v11/cawley10a.html)
- Varma & Simon: tuning or selection done on all the data before CV (rather than inside each CV loop) biases the error estimate downward. Nested CV gives an estimate "very close" to an independent test set for shrunken centroids and SVM. BMC Bioinformatics 7:91, 2006, doi:10.1186/1471-2105-7-91. [F] — [PMC full text](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC1397873/)
- Tibshirani & Tibshirani propose a near-zero-cost correction to the minimum K-fold CV error that uses the per-fold error curves. Ann. Appl. Stat. 3(2):822-829, 2009, doi:10.1214/08-AOAS224. [F, bibliographic/abstract] — [DOI](https://www.doi.org/10.1214/08-AOAS224); [arXiv 0908.2904](https://www.arxiv.org/abs/0908.2904); [PDF](https://www.stat.cmu.edu/~ryantibs/papers/cvbias.pdf)
  - Formula (**[K], could not extract from the PDF this session; verify against the PDF**). Let e_k(θ) be the error on fold k for configuration θ, CV(θ) = (1/K) Σ_k e_k(θ), θ̂ = argmin_θ CV(θ), and θ̂_k = argmin_θ e_k(θ). Then Bias^ = (1/K) Σ_k [ e_k(θ̂) − e_k(θ̂_k) ] ≥ 0, and the corrected estimate is CV(θ̂) + Bias^.
- A later assessment (Guan 2018) reports that the TT correction removes the downward bias in simulations but can sometimes introduce upward bias. [F, via search summary] — [Academia copy of "Test Error Estimation after Model Selection Using Validation Error"](https://www.academia.edu/68131183/Test_Error_Estimation_after_Model_Selection_Using_Validation_Error); [ar5iv 1801.02817](https://ar5iv.labs.arxiv.org/html/1801.02817)
- Bates, Hastie & Tibshirani: for OLS, CV does not estimate the error of the model fit on the data at hand. It estimates the average error over training sets from the same population. Standard CV confidence intervals can undercover badly because fold errors are correlated. Their nested-CV variance estimator gives roughly correct coverage. JASA 2023, doi:10.1080/01621459.2023.2197686. [F] — [arXiv 2104.00673](https://arxiv.org/abs/2104.00673)
- scikit-learn's StackingRegressor docs illustrate the general principle of fitting a second-stage learner on out-of-sample predictions "to generalize and avoid over-fitting". [F] — [sklearn ensemble guide](https://scikit-learn.org/stable/modules/ensemble.html)

### Inferences (procedure)
1. **Outer loop.** Use LOGO: 9 outer folds for dataset A and 7 for dataset B. Keep every group's points together, which is needed for time-series groups.
2. **Inner loop.** Within each outer training set (8 or 6 groups), run inner LOGO over the full configuration space and pick the configuration with the best inner mean score. Refit it on the outer training groups, predict the held-out group, and record the outer score plus which configuration won. The mean of these outer scores is the headline "AutoML-style" estimate. The selected configuration may differ per fold, so this estimate describes the procedure, not one model.
3. **Final model.** Rerun the inner selection on all groups to choose the deployed configuration. Its performance is estimated by step 2, not by its own CV score.
4. **Leaderboard.** Also compute the non-nested outer LOGO score for every configuration. Present it as "descriptive, selection-biased". Report the gap: (best leaderboard score) minus (nested score) is an empirical measure of the winner's curse, and the TT Bias^ is a cheap cross-check.
5. **Report selection stability.** List how often each family or configuration won across the outer folds. Frequent switching signals that the ranking is not identifiable at this sample size.
6. **Pre-register a small primary set**, for example mechanistic-only, the best hybrid and one ML baseline, and test only those confirmatorily. Everything else is exploratory.
7. **Cost.** For thousands of configurations, nested LOGO costs ≈ (outer folds) x (inner folds) x (configs) fits, e.g. 9 x 8 x C. A coarse-to-fine or random-search space keeps this tractable. Any search heuristic must itself run inside the outer loop.
8. **Reuse Bates et al.'s point.** With 7 or 9 groups the outer score estimates the expected error of the training procedure, not the error of the specific final fit. Say this explicitly.

### Gaps
- I could not verify the exact TT formula text, or whether the paper recommends it for small K. The PDF streams were unreadable this session.
- I found no source quantifying the winner's curse for LOGO with exactly 7 to 9 groups. It has to be measured empirically (step 4).

---

## Q2. LOGO with 7 to 9 groups: variance, paired comparison against a baseline, exact sign-flip tests, multiplicity

### Takeaway
With 7 or 9 fold-level differences, exact paired sign-flip tests have a hard floor on p (two-sided 1/64 ≈ 0.0156 for 7 groups, 1/256 ≈ 0.0039 for 9 groups). Corrected or Bayesian t-tests are the better tool for effect-size statements. Do hypothesis tests only for a small pre-declared set of comparisons with Holm correction. For the full sweep, report posterior probabilities or intervals and the nested estimate instead of hundreds of p-values.

### Cited Findings
- Nadeau & Bengio corrected resampled t-test: replace the naive variance σ̂²/J with (1/J + n_test/n_train) σ̂², where J is the number of splits and σ̂² is the sample variance of the per-split differences. Machine Learning 52:239-281, 2003, doi:10.1023/A:1024068626366. [K for the paper; formula form F via the blog below] — [DOI](https://doi.org/10.1023/A:1024068626366)
- Bayesian correlated t-test (Corani & Benavoli 2015, Machine Learning 100:285-304, doi:10.1007/s10994-015-5486-z). Let δ_i be the per-fold differences, n the number of folds, δ̄ their mean, and σ̂² = Σ(δ_i − δ̄)²/(n−1). Under the matching prior the posterior for the mean difference μ is a Student-t with n−1 degrees of freedom, location δ̄ and scale² (1/n + ρ/(1−ρ)) σ̂². ρ = n_test/n_total is a "rough approximation" and equals 1/k for k-fold CV. [F, secondary blog and search summary] — [blog walkthrough](https://ergodicedamame.github.io/blog/posts/bayesian-model-comparison/index.html); [paper record](https://doc.rero.ch/record/332061)
  - Note: ρ/(1−ρ) = n_test/n_train, so this matches Nadeau-Bengio. The scmamp R docs contain a test/train-vs-total inconsistency in their description of ρ. [F] — [scmamp bCorrelatedTtest](https://rdrr.io/github/b0rxa/scmamp/man/bCorrelatedTtest.html)
- ROPE: posterior mass is split into P(A better), P(practically equivalent: μ inside the ROPE) and P(B better). The ROPE is chosen subjectively for the metric. [F] — [blog walkthrough](https://ergodicedamame.github.io/blog/posts/bayesian-model-comparison/index.html)
- Benavoli, Corani, Demšar & Zaffalon argue the ML community should abandon NHST for comparing classifiers in favour of Bayesian analysis, explaining NHST's flaws. JMLR 18(77):1-36, 2017. [F] — [JMLR](https://jmlr.org/papers/v18/16-305.html)
- Bates et al.: naive CV intervals undercover because fold errors are correlated. Nested CV variance estimation fixes the coverage. [F] — [arXiv 2104.00673](https://arxiv.org/abs/2104.00673)
- Holm's step-down procedure controls the family-wise error rate (Scand. J. Statist. 6:65-70, 1979). Benjamini-Hochberg controls FDR (JRSS-B 57:289-300, 1995, doi:10.1111/j.2517-6161.1995.tb02031.x). [K] — [Holm JSTOR](https://www.jstor.org/stable/4615733); [BH DOI](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x)
- Demšar recommends Wilcoxon signed-rank for two methods and Friedman with post-hoc tests for many, across multiple datasets. JMLR 7:1-30, 2006. [K] — [JMLR](https://jmlr.org/papers/v7/demsar06a.html)
- scipy.stats.permutation_test with permutation_type='samples' performs paired sign-flip permutation and enumerates exactly when 2^n is small. [K] — [scipy docs](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.permutation_test.html)

### Inferences (procedure and arithmetic)
- **Exact sign-flip test (arithmetic, inference).** For per-group paired differences d_g = loss_baseline,g − loss_model,g, the statistic is mean(d). Enumerate all 2^G sign patterns.
  - G = 7: 128 patterns. Smallest one-sided p = 1/128 ≈ 0.0078. Smallest two-sided p = 2/128 = 1/64 ≈ 0.0156.
  - G = 9: 512 patterns. Smallest one-sided p = 1/512 ≈ 0.00195. Smallest two-sided p = 2/512 = 1/256 ≈ 0.0039.
  - The exact Wilcoxon signed-rank test has the same floor. So with 7 groups, Holm across m comparisons can never reach α = 0.05 two-sided once m ≥ 4, because Holm needs the smallest p ≤ 0.05/m and 0.0156 > 0.0125. With 9 groups, the ceiling is m ≤ 12. This is the main argument against per-model hypothesis tests across hundreds of configurations.
- **Unit of analysis.** Pair by group (the outer LOGO fold), not by point. Points within a group's time series are dependent, so a point-level test would be anti-conservative.
- **Correlated t-test with LOGO.** With unequal group sizes, ρ ≈ mean(n_test)/n_total ≈ 1/G is a heuristic, giving 1/9 for A and 1/7 for B. Report the posterior P(hybrid better than mechanistic beyond the ROPE), with the ROPE set in physical units, e.g. a hue RMSE difference considered negligible.
- **Pooled versus group-mean metrics.** Report both. A pooled RMSE weights large groups more heavily, while the fold mean is what the tests use.
- **Multiplicity.** Declare at most 2 to 4 confirmatory comparisons, e.g. best nested-selected procedure vs mechanistic-only and best hybrid vs best pure ML, and apply Holm. Treat all other configurations descriptively; FDR (BH) is acceptable only for exploratory screening and is barely usable given the p-floor.
- **Across the two datasets.** They are only 2 "datasets", so Demšar-style Friedman ranking across datasets is not meaningful here. Report each dataset separately.

### Gaps
- I did not fetch the Nadeau-Bengio paper itself. The (1/J + n_test/n_train) form is standard but should be checked against the paper's notation.
- I did not find a source addressing LOGO with unequal group sizes in the correlated t-test. The ρ choice there is a heuristic.

---

## Q3. How significant each contribution is and how much the result relies on it

### Takeaway
Use three complementary measures, all computed on outer-fold held-out groups: (1) **refit ablation**, i.e. drop a component, retrain and compare outer LOGO scores; this answers "does the pipeline need it?". (2) **Permutation or model reliance**, i.e. scramble a feature for the fixed fitted model; this answers "does this fitted model use it?" but extrapolates when features are correlated. (3) **Decomposition of hybrid predictions** into mechanistic and correction shares. SHAP is descriptive only at this n.

### Cited Findings
- Permutation importance algorithm: reference score s, then for each feature j and repetition k shuffle column j, score s_{k,j}, and set i_j = s − (1/K) Σ_k s_{k,j}. It is model-agnostic and repeats give a variance. A held-out set shows what contributes to generalisation. Features important on train but not held-out suggest overfitting. [F] — [sklearn permutation importance](https://scikit-learn.org/stable/modules/permutation_importance.html)
- With correlated features, permuting one leaves the information in its partner. Both get lower importance even though they "might actually be important". The suggested remedy is clustering correlated features and keeping one per cluster. Importance is relative to a particular model, and low importance in a bad model says little. [F] — [sklearn permutation importance](https://scikit-learn.org/stable/modules/permutation_importance.html)
- Molnar: Fisher et al.'s model-agnostic version defines importance as the ratio or difference between permuted and original error. Estimate PFI on data not used for training. Shuffling correlated features "produces unrealistic or at least unlikely data points". Adding a correlated feature splits importance. Interactions are counted in both features. Conditional PFI measures information unique to the feature. Grouped or subgroup PFI reduces but does not eliminate unrealistic points. [F] — [Molnar, Interpretable ML, PFI chapter](https://christophm.github.io/interpretable-ml-book/feature-importance.html)
- Fisher, Rudin & Dominici define model class reliance (MCR) as the range of importance over all well-performing models in a prespecified class, because a variable important for one good model may be unimportant for another. JMLR 20(177):1-81, 2019. [F] — [JMLR](https://jmlr.org/papers/v20/18-760.html); [arXiv 1801.01489](https://arxiv.org/abs/1801.01489)
  - Model reliance MR(f) = e_switch(f)/e_orig(f) (ratio form; a difference form is also discussed). [K for the exact notation; the ratio/difference idea is F via Molnar]
- Hooker, Mentch & Zhou: permute-and-predict methods (RF importance, PDP, ICE) force the model to extrapolate into regions with little data when features are dependent. They recommend measuring the drop after removing a feature and refitting ("at least one more model"). Stat. Comput. 31: article 82, 2021, doi:10.1007/s11222-021-10057-z. [F] — [arXiv 1905.03151](https://arxiv.org/abs/1905.03151); [Springer](https://link.springer.com/article/10.1007/s11222-021-10057-z)
- SHAP (Lundberg & Lee 2017) gives additive per-prediction attributions that sum to f(x) − E[f(X)], based on Shapley values. [K] — [arXiv 1705.07874](https://arxiv.org/abs/1705.07874)

### Inferences (procedure)
1. **Refit ablation (primary evidence of significance).** For each component c (mechanistic feature, residual corrector, each feature group, ensemble member), define the pipeline without c and rerun the same nested LOGO. Report Δ = outer score(without c) − outer score(full) per group. Summarise with the exact sign-flip test and the Bayesian correlated t posterior from Q2. This follows Hooker et al.'s "one more model" advice.
2. **Grouped permutation on held-out groups (reliance of the fitted model).** In each outer fold, permute features as blocks: all mechanistic-state features together, all time-derived features together. Permute **within** the held-out group or across held-out groups, never mixing training rows. Use n_repeats ≥ 30, the ratio form e_perm/e_orig, and report the median over folds. With ~6 to 10 rows per held-out group, permuting within a group mostly reorders time. Say that this measures reliance on temporal alignment. Also compute it on the pooled outer predictions.
3. **Correlation check.** Mechanistic prediction, mechanistic states and time are likely highly correlated. Compute the Spearman correlation matrix and cluster features. Report permutation importance per cluster, and expect single-feature PFI to understate them (sklearn, Molnar).
4. **Hybrid decomposition (inference).**
   - Additive residual, ŷ = m(x) + r(x): report on held-out groups the share S_mech = Σ|m − ȳ_train| / (Σ|m − ȳ_train| + Σ|r|), or variance shares Var(m), Var(r), 2Cov(m,r) of ŷ. Also report the outer error of m alone vs m + r. "Reliance on the mechanism" equals the error increase when m is replaced by its training mean or by a no-mechanism ML refit.
   - Multiplicative or log residual, ŷ = m·exp(r): decompose on the log scale, log ŷ = log m + r, and report the same shares there. It is undefined where m or y ≤ 0, e.g. HSV hue endpoint 0 or zero emission at day 0. A positive offset is a modelling choice that must be stated.
   - Mechanism-as-feature models: use grouped PFI or refit ablation of the m feature. There is no exact additive split. Optionally use SHAP values aggregated over the mechanistic-feature cluster.
5. **Model class reliance (light version).** Treat all configurations whose nested or outer score lies within a tolerance ε (for example the ROPE) of the best as the "Rashomon set". Report the min-max range of mechanistic-feature reliance over that set. This is an empirical analogue of Fisher et al.'s MCR, not their bound computation.
6. **SHAP with n ≈ 50-70.** Use it only for descriptive plots on outer held-out predictions. Exact TreeSHAP or KernelSHAP background sets must come from training groups only. Do not draw significance from SHAP magnitudes.

### Gaps
- I did not re-fetch the exact MR equations from Fisher et al. (only the abstract and Molnar's description).
- I found no published standard for "share of prediction due to the mechanism" in hybrid models. The decomposition above is an inference and should be presented as a defined diagnostic.
- I did not retrieve sources on SHAP stability at n < 100.

---

## Q4. Ensembles and stacking on tiny data

### Takeaway
Stacking only helps if the meta-learner is fitted on out-of-fold base predictions created **inside** each outer training set. Use grouped inner folds. Use a heavily constrained meta-learner: non-negative least squares, or weights on the simplex, or simple averaging. With 6 to 8 training groups, a simple average of a few diverse strong models is often as good and much harder to overfit.

### Cited Findings
- scikit-learn: the final estimator is "trained on out-samples using cross_val_predict" internally. The base estimators are refit on the full training data and used at prediction time. [F] — [sklearn ensemble guide](https://scikit-learn.org/stable/modules/ensemble.html)
- Wolpert introduced stacked generalisation (Neural Networks 5(2):241-259, 1992, doi:10.1016/S0893-6080(05)80023-1). Breiman's "Stacked Regressions" found non-negativity constraints on combination weights important (Machine Learning 24:49-64, 1996, doi:10.1007/BF00117832). The Super Learner has oracle-inequality guarantees with CV-based weighting (van der Laan, Polley & Hubbard 2007, doi:10.2202/1544-6115.1309). [K] — [Wolpert DOI](https://doi.org/10.1016/S0893-6080(05)80023-1); [Breiman DOI](https://doi.org/10.1007/BF00117832); [Super Learner DOI](https://doi.org/10.2202/1544-6115.1309)

### Inferences (procedure)
- **Leakage-free stacking with LOGO.** Within each outer fold, run inner LOGO over the training groups to get out-of-fold base predictions. Fit the meta-learner on these. Refit the bases on all outer-training groups, predict the held-out group, and apply the meta-learner. In sklearn, pass a LeaveOneGroupOut splitter or precomputed group splits as `cv`. Plain integer `cv` is not group-aware; check group routing in the installed version.
- **Meta-learner choices for n < 100.**
  - LinearRegression(positive=True, fit_intercept=False), i.e. NNLS (Breiman-style).
  - Weights on the simplex.
  - RidgeCV with a strong penalty.
  - Avoid passthrough and nonlinear meta-learners.
- **Base set.** Use 3 to 5 diverse models (mechanistic-only, a hybrid residual GP or ridge, a tree ensemble). Selecting which bases to stack is itself selection and belongs in the inner loop.
- **Benchmark honesty.** Stacking is one more configuration. Its outer score enters the nested comparison like everything else.

### Gaps
- I found no empirical study of stacking at exactly 6 to 8 training groups. The recommendation to prefer averaging or NNLS is inference from the cited principles.

---

## Q5. Sensible hyperparameter grids for n < 100, plus model-family expectations

### Takeaway
Keep grids small, regularisation-heavy and partly fixed by prior knowledge. Every grid point adds to the selection bias in Q1. Trees need large leaves, boosting needs small learning rates with shallow depth, GPs need an explicit noise term and restarts, and MLPs need strong weight decay. Tree-ensemble superiority on tabular benchmarks comes from about 10K-sample datasets and should not be assumed at n = 55-69.

### Cited Findings
- Grinsztajn, Oyallon & Varoquaux: tree models remain state of the art on medium-sized tabular data of about 10K samples across 45 datasets. Neural nets struggle with uninformative features, data orientation and irregular functions. NeurIPS 2022 Datasets & Benchmarks track. [F; the venue is K, as arXiv lists none] — [arXiv 2207.08815](https://arxiv.org/abs/2207.08815)
- Random forest guidance: max_features=1.0 (bagging) is a good empirical default for regression, and 0.3 is a typical literature value for more randomness. Extra-trees draw random thresholds and use bootstrap=False by default. [F] — [sklearn ensemble guide](https://scikit-learn.org/stable/modules/ensemble.html)
- GradientBoostingRegressor "might be preferred for small sample sizes since binning may lead to split points that are too approximate". [F] — [sklearn ensemble guide](https://scikit-learn.org/stable/modules/ensemble.html)
  - HistGradientBoosting's default min_samples_leaf=20 is too large for 55-69 rows. [K; verify in the API reference]
- GP: noise can be learned with a WhiteKernel in a sum kernel, or fixed via `alpha`, which acts as Tikhonov regularisation. The log marginal likelihood has multiple local optima, hence `n_restarts_optimizer`. normalize_y=True sets the prior mean to the training mean. Matérn ν = 1.5 or 2.5 are popular, and anisotropic length scales exist for RBF and Matérn only. [F] — [sklearn GP guide](https://scikit-learn.org/stable/modules/gaussian_process.html)

### Inferences (suggested grids; all are design choices, not sourced optima)
- **Linear/regularised.** Ridge α ∈ logspace(−3, 3, 7). Lasso/ElasticNet α ∈ logspace(−3, 1, 5), l1_ratio ∈ {0.2, 0.5, 0.8}. Standardise inside the pipeline.
- **Kernel ridge.** RBF and Laplacian kernels, α ∈ {1e−2, 1e−1, 1, 10}, γ ∈ {0.1, 0.3, 1, 3}/n_features.
- **SVR.** RBF kernel, C ∈ {0.1, 1, 10, 100}, ε ∈ {0.01, 0.1, 0.3} x std(y), γ ∈ {'scale', 0.1, 1}.
- **GP.** ConstantKernel x {RBF, Matérn ν = 1.5, Matérn ν = 2.5, RationalQuadratic} + WhiteKernel, plus a DotProduct + RBF variant. Use normalize_y=True and n_restarts_optimizer ≥ 5. Bound the noise_level below (e.g. ≥ 1e−4 x var(y)) to stop interpolation. ARD only with ≤ 3-4 features. The kernel family is selected by LML inside training, or by inner CV, not on outer folds.
- **kNN.** k ∈ {2, 3, 5, 7}, weights ∈ {uniform, distance}, scaled features. k must be below the smallest training set size.
- **Decision tree.** max_depth ∈ {2, 3, 4}, min_samples_leaf ∈ {3, 5, 8}.
- **Random forest / extra trees.** n_estimators 500 (fixed, not tuned), min_samples_leaf ∈ {2, 3, 5, 8}, max_features ∈ {1.0, 0.5, 0.33}, max_depth ∈ {None, 4}.
- **Gradient boosting (sklearn GBR).** learning_rate ∈ {0.03, 0.1}, n_estimators ∈ {100, 300}, max_depth ∈ {1, 2, 3}, min_samples_leaf ∈ {3, 5}, subsample ∈ {0.7, 1.0}.
- **XGBoost.** Same idea, plus reg_lambda ∈ {1, 10}, min_child_weight ∈ {1, 3}, eta ≤ 0.1, max_depth ≤ 3. Early stopping must use inner validation groups only.
- **MLP.** hidden ∈ {(8,), (16,), (16, 8)}, alpha (L2) ∈ {1e−3, 1e−2, 1e−1, 1}, solver 'lbfgs' (stable for small n), max_iter 2000, ≥ 5 random seeds averaged (seed is not a hyperparameter to select). Early stopping with sklearn's internal random validation split ignores groups, so avoid it or supply group-aware validation manually.
- **Hybrids** (the mechanistic model is calibrated inside each outer training fold only, otherwise it leaks the held-out group's measurements). Cross each variant (m as feature; additive residual; log/multiplicative residual; mechanistic-state features) with the 3-4 strongest learners above, not with every grid point.
- **Size discipline.** A total of a few hundred configurations is already large relative to 7-9 groups. Report the count, since the selection bias grows with it (Cawley & Talbot).
- **Baselines.** Always include a training-mean predictor, a per-time-point mean (if time is aligned), the mechanistic model alone, and linear interpolation in time.

### Gaps
- I found no peer-reviewed benchmark giving optimal grids for n < 100 tabular regression. All grids above are reasoned defaults.
- Small-data foundation models such as TabPFN were not researched this session.
- XGBoost parameter names and defaults were not re-fetched; check the installed version's documentation.
