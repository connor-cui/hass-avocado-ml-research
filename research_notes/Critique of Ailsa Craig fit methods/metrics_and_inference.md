# Error models, metrics and few-group inference for the Ailsa Craig ethylene model evaluation

Scope: how the Stage 4 leave-one-lab-out (LOLO) comparison scores and compares models
(`model/ailsa_craig/stage4_ml.py`, `results/ailsa_craig_fit/stage4_audit.md`). Current setup:
residuals on log(y + 0.1 uL/kg/h); per-series RMSE, averaged within lab, labs weighted equally
(8 labs, 13 series, 3-12 points each); warm start scores points 3+ after fitting 2 nuisance
parameters on points 1-2; cold start scores all points; decision rule = >=10% gain, lab-bootstrap
95% CI excluding 0, >=6/8 labs improved, no lab worse by >3x margin, beats shuffled control;
stacking weight chosen on the other 7 labs' LOLO predictions.

Labels used below: "[verified]" = checked against the source page/abstract during this session;
"[unverified]" = from background knowledge or a secondary summary, not checked against the primary
text; "[arithmetic]" = computed here, no source needed; "[code observation]" = read directly from
`stage4_ml.py`. Search budget limited full-text access: PMC and arXiv PDFs did not render, so
several primary papers were checked only at abstract level.

## 1. Error model: is log(y + c) with c = 0.1 sensible, what are the alternatives, and how does c change rankings?

### Takeaway
A log-type scale is defensible for rates spanning about 0-20 uL/kg/h (it scores relative error,
which suits a quantity that varies over orders of magnitude), but the offset c is not neutral: it
sets how much the near-zero, pre-climacteric points count against the peak, and rankings can flip
with it. Treat c as a pre-registered modelling choice tied to a physical floor (detection or
digitization resolution), and report a sensitivity sweep over c plus at least one scale-free
peak-feature metric so a reviewer can see that conclusions do not hinge on c.

### Cited Findings
- Hydrology has the closest analogue: Santos, Thirel & Perrin (2018, HESS 22:4583), "Pitfalls in
  using log-transformed flows within the KGE criterion", conclude that KGE computed on
  log-transformed flows should be avoided. Their mechanism: a change of units (e.g. m3/s to L/s)
  becomes an additive offset after a log transform and alters the bias term, and log-flow means/SDs
  near zero make ratio terms explode. [verified at abstract/summary level] —
  [Santos et al. 2018](https://hess.copernicus.org/articles/22/4583/2018/)
- The same note cites Pushpalatha et al. (2012), who add a constant equal to 1/100 of the mean
  observed flow before log-transforming for NSE. A preprint version states that the dependence of
  the criterion on this constant "has not been investigated so far". [verified via search summary of
  the preprint; not checked in the final article] —
  [Santos et al. preprint](https://hess.copernicus.org/preprints/hess-2018-298/hess-2018-298.pdf)
- The hydroGOF R package's `KGElf` implements several epsilon choices for zero flows, including the
  Pushpalatha 1/100-of-mean rule and a user-set value. That confirms the offset is treated as an
  explicit user choice in that field. [verified, documentation page] —
  [hydroGOF KGElf](https://search.r-project.org/CRAN/refmans/hydroGOF/html/KGElf.html)
- Chen & Roth, "Logs with zeros? Some problems and solutions" (arXiv 2212.06080, published in QJE).
  Estimates on log(1+Y) or arcsinh(Y) for outcomes that can be zero depend on the outcome's units.
  The units implicitly set how much weight the extensive (zero vs nonzero) margin gets, and an
  earlier version notes the effect "can be made arbitrarily large or small" by rescaling. Their
  proposed remedies are levels-based percentages (e.g. Poisson), explicitly calibrating the weight on
  the zero margin, or separating the two margins. [verified at abstract level] —
  [Chen & Roth](https://www.arxiv.org/abs/2212.06080v2)
- Bosse et al. (2023, PLoS Comput Biol, "Scoring epidemiological forecasts on transformed scales")
  argue for computing CRPS/WIS on log-transformed counts. Natural-scale scores are dominated by
  high-count periods, and log-scale scores read as a probabilistic relative error (growth-rate
  skill). The transformation changed model rankings on the European COVID-19 Forecast Hub. They
  recommend including transformed-scale evaluation. How they choose the offset (believed to be
  log(x+1) for counts) was not verified. —
  [Bosse et al. preprint](https://medrxiv.org/content/10.1101/2023.01.23.23284722.full.pdf);
  [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10495027)
- Bracher et al. (2021) note that absolute error averaged across locations "is dominated by
  forecasts from larger states", and the same holds for CRPS/WIS. This is the natural-scale problem
  the log scale is meant to fix. [verified, ar5iv HTML] —
  [Bracher et al. 2021](https://ar5iv.labs.arxiv.org/html/2005.12881)

### Inferences
- [arithmetic] What c = 0.1 does in practice: log(0.1) = -2.30 and log(20.1) = 3.00, so the scale
  spans about 5.3 log units. Predicting 0 when the observation is 0.5 costs |log(0.6) - log(0.1)| =
  1.79, the same penalty as missing a peak of 20 by a factor of 6. Predicting 0.05 instead of 0
  costs log(0.15/0.1) = 0.41. Near-zero, pre-climacteric and early-ripening points (the most
  digitization-sensitive ones) can therefore dominate the RMSE. This may partly explain why the flat
  "Naive" model wins cold start (0.883) while the mechanistic model, which predicts an early trough
  and a sharp peak, loses badly (1.624). This should be checked rather than assumed.
- [inference] Choosing c on physical grounds is more defensible than 0.1 "by convention". Candidates:
  (a) the analytic detection limit converted to a rate (needs headspace volume, fruit mass and
  incubation time from each source); (b) the digitization resolution of the source figures (y-axis
  pixel size in uL/kg/h); (c) a series-relative floor such as 1-5% of the series maximum, analogous
  to Pushpalatha's 1/100 of the mean. Option (c) makes the metric unit-invariant per series, but the
  offset then differs across labs.
- [inference] Rank-sensitivity check (cheap, since no refitting is needed when scoring only): recompute
  the Stage 4 table for c in {0.01, 0.03, 0.1, 0.3, 1.0} and for a series-relative c, and report
  whether the ordering of Naive / Template / Gwanpua / stacking changes. If the warm-start "stacking
  WORKS" verdict survives c from 0.03 to 1, it is robust. If it flips, the conclusion is a property of c.
  Caveat: the models' fitting objective also uses log(y + 0.1), so changing c only in scoring creates
  a train/score mismatch. Say so, or refit at one alternative c.
- [unverified] Alternatives and their properties:
  - asinh(y/s) is about log(2y/s) for y >> s and about linear near 0. The scale s plays exactly the
    role of c, so it does not remove the arbitrariness (consistent with Chen & Roth).
  - Relative error with a floor, |pred - y| / max(y, floor), has the same floor-choice problem and is
    asymmetric (it penalizes over-prediction more than under-prediction). That is the MAPE pathology
    (see Section 2).
  - Gamma deviance is undefined at y = 0 and so needs zeros handled separately. Tweedie deviance with
    1 < p < 2 (compound Poisson-gamma) accepts exact zeros and has variance proportional to mu^p. That
    makes it a principled "level-dependent noise" model, but p must be estimated or fixed, and it is a
    likelihood for count-like or continuous-with-zero data, not specifically for digitized rates.
  - Censored (Tobit-type) likelihood: if a source reports "not detected" or a plotted zero that really
    means "below LOD", treat it as y < LOD. The score contribution is then the predicted probability
    mass below LOD, not a residual to 0. This is the most honest treatment when LODs are known, and
    it removes the need for c on those points. It needs a predictive distribution (e.g. lognormal
    with the in-sample sigma of about 0.34-0.36 reported in the audit).
  - Two-part / hurdle scoring (whether the model predicts the onset at all, plus log error on positive
    values) follows Chen & Roth's "separate the margins" suggestion.
- [inference] A practical recommendation: keep log(y + c) as the primary scale, set c from a
  documented physical floor, treat reported zeros or ND values as left-censored where the source
  supports it, and pre-register the c-sweep as a robustness table.

### Gaps
- Typical ethylene GC detection limits expressed as fruit-level rates (uL/kg/h) for the 8 source labs
  were not researched. They depend on each lab's chamber volume, fruit mass and incubation time.
- No source found that compares offsets specifically for ethylene or respiration time series. The
  hydrology and epidemiology analogues are the closest found.
- Bosse et al.'s exact offset choice and their discussion of its effect were not verified (full text
  not retrieved).

## 2. Metrics a reviewer would expect: proper scores, interval coverage, peak features, MAPE pitfalls, and ranking uncertainty

### Takeaway
The current metric (log-scale RMSE of point predictions) is a reasonable primary point metric, but a
reviewer would expect (i) probabilistic evaluation, meaning CRPS or WIS on the log scale plus
empirical coverage of 50% and 90% intervals, since the models already have in-sample sigmas;
(ii) biologically interpretable peak metrics (peak timing error in days, log peak-height ratio);
(iii) a scale-free skill score against the naive and template baselines; and (iv) per-lab results
shown, not just means. Avoid MAPE.

### Cited Findings
- Gneiting & Raftery (2007, JASA, "Strictly proper scoring rules, prediction, and estimation"): the
  CRPS is strictly proper for univariate predictive distributions, and the interval score is
  (strictly) proper for a pair of quantiles (cited as their Theorem 3). [verified only via secondary
  citations and the 2005 tech report listing; theorem numbering not checked] —
  [Tech report 463R](https://apps.dtic.mil/sti/pdfs/ADA454828.pdf);
  [secondary citation](https://arxiv.org/pdf/2511.13895)
- Bracher, Ray, Gneiting & Reich (2021, PLoS Comput Biol 17:e1008618). The interval score is "a
  simple proper score which requires only a central (1-alpha)x100% prediction interval". It equals the
  interval width plus (2/alpha) times the distance by which the observation falls outside. WIS
  combines the absolute error of the median (weight 1/2) with interval scores at levels alpha_k
  (weights alpha_k/2), normalized by 1/(K + 1/2), and approximates CRPS for large K with equally
  spaced levels. It decomposes into sharpness plus over- and under-prediction penalties. They used
  K = 11 (98% to 10% intervals) for the COVID-19 Forecast Hub. "For a calibrated forecast the PIT
  histogram should be approximately uniform." [verified, ar5iv HTML] —
  [Bracher et al. 2021](https://ar5iv.labs.arxiv.org/html/2005.12881)
- Bracher et al. argue against relative measures such as MAPE for cross-location comparison. [verified]
  — [Bracher et al. 2021](https://ar5iv.labs.arxiv.org/html/2005.12881)
- Hyndman & Koehler (2006, Int J Forecast 22:679-688) find many common accuracy measures "inadequate"
  and "degenerate in commonly occurring situations". MAPE is infinite or undefined when observations
  are zero. They propose the mean absolute scaled error (MASE: errors scaled by an in-sample naive
  forecast's error), which never gives infinite or undefined values. [verified at abstract and
  secondary level] — [Hyndman & Koehler 2006](https://ideas.repec.org/p/msh/ebswps/2005-13.html);
  [MASE summary](https://en.wikipedia.org/wiki/Mean_absolute_scaled_error)
- Bosse et al. (2023): log-scale CRPS/WIS measures relative (multiplicative) error and is recommended
  alongside natural-scale scores. [verified at summary level] —
  [Bosse et al.](https://ideas.repec.org/a/plo/pcbi00/1011393.html)
- Hydrology uses KGE (Gupta et al. 2009), which decomposes error into correlation, variability ratio
  and bias ratio. Santos et al. (2018) warn against computing it on log-transformed data. [Gupta et
  al. 2009 not checked directly; the warning is verified] —
  [Santos et al. 2018](https://hess.copernicus.org/articles/22/4583/2018/)

### Inferences
- [inference] Probabilistic scoring is cheap here. Each model already yields an in-sample residual
  sigma on the log(y + c) scale (0.34-0.36 in the audit). Treating the prediction as Gaussian on that
  scale gives a closed-form CRPS (the standard normal-CRPS formula [unverified formula reference]) and
  central intervals for coverage. This exposes whether a model is right for the right reason: a
  model with low RMSE but overconfident sigma will under-cover. Sigma must be estimated on training
  labs only. Using the in-sample sigma will almost certainly under-cover out-of-lab, and that
  under-coverage is itself an important finding to report.
- [inference] Coverage with 13 series is very coarse. Report pooled empirical coverage of 50% and 90%
  intervals with a binomial interval, and per lab, but do not claim calibration from it. Points
  within a series are autocorrelated, so the effective sample size is far below the point count.
- [inference] Peak metrics. For series whose observed maximum is interior (a peak was actually
  sampled), report: peak timing error in days (ideally on the 25 C-equivalent time axis the code
  already builds, t25 = t * 2^((T - 25)/10)); log peak-height ratio log(pred peak / obs peak); and
  optionally a post-peak decline rate. These are what a postharvest reader cares about, and they are
  insensitive to c. Peak timing is resolution-limited by sampling interval (often 1-3 days), so state
  that resolution. Series with no interior peak should be excluded from peak metrics, not imputed.
- [inference] Skill scores: report each model's per-lab score divided by the naive (or template)
  score, then the geometric mean across labs. This is the MASE idea at lab level. It makes "beats
  naive" explicit and reduces dominance by labs that are intrinsically hard. The cold-start finding
  that nothing beats naive should be reported prominently as a skill score below 1.
- [inference] Ranking uncertainty with 8 labs: show a per-lab dot plot of score differences (8
  points), the count of labs improved, the exact sign-flip p-value (Section 3), and a rank table
  across the c-sweep and weighting variants. Avoid a single-number ranking. With 8 groups, "model A
  ranks first in X% of lab-bootstrap resamples" is a descriptive stability statistic, not a
  probability that A is best.
- [inference] Warm-start detail [code observation]: `lab_scores` uses `Index >= 2` (points 3+) and
  takes the RMSE per series. A 3-point series contributes a "RMSE" of a single absolute error, and
  that equal-weighted series mean mixes very noisy and stable estimates. See Section 5.

### Gaps
- No ethylene- or postharvest-specific literature on standard evaluation metrics was found. The
  recommendations transfer from forecasting, epidemiology and hydrology.
- The exact Gaussian-CRPS closed form and Gupta et al. 2009's KGE definition were not verified
  against primary text in this session.

## 3. Inference with about 8 clusters: lab bootstrap vs exact sign-flip vs wild cluster bootstrap; power; multiple comparisons; pre-registration

### Takeaway
Because the comparison statistic is a mean of 8 lab-level differences, the problem reduces to a
one-sample test on 8 numbers. With 8 units the percentile lab bootstrap is unreliable (too narrow,
coarse). The exact sign-flip (randomization) test, with 2^8 = 256 sign patterns, is the cleanest
primary test, ideally reported with a t-based CI on 7 df. Power is very low, family-wise correction
over several candidates is nearly unattainable, and the LOLO stage should be labelled screening. The
locked test sets are the confirmatory step.

### Cited Findings
- Cameron, Gelbach & Miller (2008, REStat 90:414-427): cluster-robust tests over-reject with few
  (5-30) clusters. A wild cluster bootstrap-t performs better in practice than a pairs cluster
  bootstrap and brought a 10% rejection rate back to the nominal 5% in their simulations, including
  examples with as few as five clusters. [verified at abstract level] —
  [CGM 2008 (NBER)](https://www.nber.org/papers/t0344);
  [RePEc](https://econpapers.repec.org/RePEc:tpr:restat:v:90:y:2008:i:3:p:414-427)
- Webb (2014, QED WP 1315; later published): with fewer than about 11 clusters these bootstrap
  procedures perform poorly, and Rademacher-weight p-values are "not point identified". A six-point
  weight distribution improves reliability, performing reasonably even with 5 clusters. The weights
  are believed to be +-sqrt(1.5), +-1, +-sqrt(0.5) with probability 1/6 each [weights unverified]. —
  [Webb WP 1315](https://www.econ.queensu.ca/research/working-papers/1315)
- MacKinnon & Webb (2018, Econometrics J 21:114): inference with cluster-robust SEs or the wild
  cluster bootstrap fails when the number of treated clusters is very small. The restricted wild
  cluster bootstrap can severely under-reject and the unrestricted one severely over-reject. They
  also note that randomization inference fails with heterogeneous cluster sizes or heteroskedasticity
  across clusters, and is impractical with very few clusters because its p-values are discrete.
  [verified at abstract/WP level] — [MacKinnon & Webb 2018](https://academic.oup.com/ectj/article-abstract/21/2/114/5078969);
  [WBRI WP](https://www.econ.queensu.ca/sites/econ.queensu.ca/files/qed_wp_1404.pdf)
- Canay, Santos & Shaikh: the wild bootstrap's limiting rejection probability equals that of a
  level-alpha randomization (sign-change) test, but only under a specific implementation. [verified at
  abstract level] — [Canay, Santos & Shaikh](https://home.uchicago.edu/amshaikh/webfiles/wild.pdf)
- Cawley & Talbot (2010, JMLR 11:2079-2107): over-fitting during model selection can be as large as
  the performance differences between algorithms, and common evaluation practice inherits a
  selection bias from it. Variance of the selection criterion matters as much as its bias. [verified,
  abstract] — [Cawley & Talbot 2010](https://www.jmlr.org/papers/v11/cawley10a.html)

### Inferences
- [inference] Why the econometrics machinery mostly collapses here: wild cluster bootstrap and CRVE
  methods target regression coefficients with within-cluster correlated errors. Stage 4 already
  reduces each lab to a single difference d_lab = score_parent - score_child, and treats the 8 labs
  as independent units. A Rademacher wild bootstrap on 8 cluster means is then exactly the 256-pattern
  sign-flip distribution (the Canay-Santos-Shaikh link). So the honest options are: exact sign-flip
  test on the mean d; one-sample t-test with t_7 critical values; Wilcoxon signed-rank; and sign test.
  The six-point Webb weights only matter for regression-type statistics with cluster-level residuals.
- [unverified, standard bootstrap theory] The current `decide()` uses a percentile bootstrap of the
  mean of 8 values. With n = 8 the percentile interval is known to be too narrow (it effectively uses
  normal quantiles and the plug-in SD, which is shrunk by sqrt((n-1)/n)), and there are only
  C(15,8) = 6435 distinct resamples. Expect coverage noticeably below 95%. A t-interval
  (mean +- t_{7,0.975} * SD/sqrt(8), with t_{7,0.975} = 2.365) or a BCa/studentized bootstrap is more
  defensible. One extreme lab can also make bootstrap resamples very skewed.
- [arithmetic] The ">= 6/8 labs improved" criterion is weak evidence on its own. Under the null of a
  random sign per lab, P(>= 6 of 8) = (28 + 8 + 1)/256 = 37/256 = 0.145 (one-sided), P(>= 7) = 9/256 =
  0.035, P(8/8) = 1/256 = 0.0039. Requiring 7/8 would match a one-sided 5% sign test.
- [arithmetic] Resolution of the exact sign-flip test on the mean: the smallest achievable two-sided
  p is 2/256 = 0.0078. If all 8 |d| were equal, 7/8 positive gives a two-sided p of 18/256 = 0.070,
  so only 8/8 would pass at 5%. With unequal |d|, 7/8 can pass if the one negative lab has a small
  |d|. The test is valid, but power with 8 labs is low. It needs consistent effects, not just a large
  mean.
- [inference] Assumptions of the sign-flip test: under H0 each lab's d is symmetric about 0 (the
  exchangeability that justifies flipping). The labs need not share a variance, which helps with
  heterogeneous labs. That robustness to unequal variances holds for the sign-flip of the mean
  because each lab is one unit (MacKinnon & Webb's heteroskedasticity caveat concerns RI over
  treatment assignment, a different setup).
- [inference, partly from known CV theory, unverified] The 8 fold-level differences are not fully
  independent: each pair of LOLO training sets shares 6 of 7 labs, so fold scores are positively
  correlated (Bengio & Grandvalet 2004 show there is no unbiased estimator of K-fold CV variance;
  citation not verified here). The inference is best stated as "for these 8 labs, given models
  trained on the others", not as generalization to the population of labs.
- [inference] Multiple comparisons: Stage 4 runs at least 6 child-vs-parent comparisons in each of
  2 tasks, plus vs-naive and vs-template comparisons (about 16 decisions). Holm at family alpha 0.05
  over 6 comparisons needs the smallest p <= 0.0083. The exact sign-flip minimum is 0.0078, so
  essentially all 8 labs must improve with the largest gains in the right labs. Practical options:
  (1) pre-declare one primary comparison per task (e.g. stacking vs current Gwanpua, warm start) and
  call the rest exploratory; (2) report Holm-adjusted p for the family; (3) most importantly, treat
  LOLO as screening and the locked test sets A and B as the single confirmatory evaluation of the
  pre-declared winner. The "best of several" stacking result carries Cawley-Talbot selection
  optimism until it is scored on the locked tests.
- [inference] Pre-registration: the code docstring says the rule was "fixed in
  docs/ailsa_craig_fit_plan.md, adapted to 8 labs". Any adaptation after seeing LOLO results weakens
  the claim of a pre-set rule. Record the date of each adaptation relative to when results were
  produced, and freeze before scoring the locked tests: the primary metric, c, weighting, the primary
  comparison, the test (sign-flip) and alpha. The 10% margin and the "3x margin no-harm" bound are
  reasonable practical-significance criteria (equivalence or non-inferiority style) and can stay, but
  justify them in writing (e.g. 10% of parent error is about the smallest gain worth extra model
  complexity).
- [code observation, possible bug] The shuffled control does not do what its comment says.
  `_krr_fit_predict(..., shuffle=True)` comments "permute residual vectors across labs (keeps
  within-lab structure...)", but the code does `perm = RNG.permutation(len(r)); r = r[perm]`, a
  point-level permutation of all residuals. `labs` and `ul` are computed and never used. A
  point-level shuffle destroys within-lab and within-series structure, so it makes the weakest
  possible null and is easy to beat. A lab-block permutation (reassign whole labs' residual vectors,
  matched by length or time) would be the stronger, intended control. The RNG is also global and
  advanced by bootstrap calls, so results depend on call order. Use per-call seeded generators.

### Gaps
- No simulation study was found specifically on percentile-bootstrap coverage for a mean of n = 8 in
  CV-comparison settings. The undercoverage claim rests on general bootstrap theory (unverified here).
- MacKinnon & Webb's detailed simulation numbers were not retrieved (working-paper abstracts only).
- No direct source on power of sign-flip tests for comparing predictive models across few groups.

## 4. Leakage in stacking and model selection from LOLO predictions (nested CV) and how to fix it cheaply

### Takeaway
There is a mild but real leakage. For held-out lab i, the stacking weight w is chosen on the 7 other
labs' LOLO predictions, but each of those predictions came from a model fitted on 7 labs that
included lab i. The same applies to the KRR inner loop. Properly nested LOLO removes it. Cheaper
fixes: fix w in advance, nest only for the scalar w, or show empirically that w barely moves (the
audit's 0.25-0.35 range across folds already suggests low sensitivity).

### Cited Findings
- Varma & Simon (2006, BMC Bioinformatics 7:91): using CV both to tune or select a model and to
  estimate its error gives a strongly optimistic estimate. Nested CV, with selection inside each outer
  training fold, gives "an almost unbiased estimate of the true error", close to an independent test
  set. [verified at abstract/summary level] —
  [Varma & Simon 2006](https://link.springer.com/article/10.1186/1471-2105-7-91)
- Cawley & Talbot (2010): the optimistic bias from selection applies to any criterion optimized over
  a finite sample, and its size can match differences between methods. [verified, abstract] —
  [Cawley & Talbot 2010](https://www.jmlr.org/papers/v11/cawley10a.html)
- Roberts et al. (2017, Ecography 40:913-929): with grouped or hierarchical structure, use block CV
  (leave-group-out) even if residuals look uncorrelated. Random CV seriously underestimates
  predictive error, and blocking can induce extrapolation (pessimism) when it removes predictor
  ranges. [verified, abstract] —
  [Roberts et al. 2017](https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf)
- Yao, Vehtari, Simpson & Gelman (2018, Bayesian Analysis 13:917-1007): stacking of predictive
  distributions, with weights chosen to optimize a proper scoring rule (log score) on leave-one-out
  predictions, is recommended over BMA in the M-open setting. Weights are computed from LOO
  predictive densities (PSIS-LOO), with regularization for stability. Pseudo-BMA+ (Bayesian bootstrap)
  is the cheaper approximation. [verified at abstract level] —
  [Yao et al. 2018](https://projecteuclid.org/euclid.ba/1516093227);
  [arXiv](https://arxiv.org/abs/1704.02030v3)

### Inferences
- [code observation] `stack()` loads `lolo_qss_k15_points.csv` (outer LOLO predictions). For each
  held-out lab it grid-searches w in {0, 0.05, ..., 1} on rows where "Held-out lab" != lab. Those
  rows are predictions for lab j made by a model trained on all labs except j, which includes lab i.
  So lab i's data influenced the predictions used to pick lab i's weight. `krr()` has the same
  structure: its inner LOLO over `tr` reuses outer predictions that saw the outer held-out lab.
- [inference] Likely magnitude: small for stacking, because only one scalar on a 21-point grid is
  tuned, and lab i is about 1/7 of each component's training data. Direction: it favours whichever
  component benefits more from having seen lab i. If the template's shared shape is learned
  across labs, both components leak. The 0.25-0.35 weight range across folds suggests the choice is
  stable, but stability does not show the absence of bias. KRR tunes 12 grid cells (length scale x
  ridge) and is more exposed. Note too that Stage 4 compares several additions and highlights the
  best (stacking), a second, outer layer of selection (Cawley & Talbot).
- [inference] Proper fix (nested LOLO), cost = 8 x 7 = 56 mechanistic/template fits instead of 8:
  for each outer lab i, refit the base models on each 6-lab subset of the 7 training labs, predict
  the 7th, choose w (and KRR hyperparameters) on those inner predictions, then apply to the outer
  prediction for lab i from the 7-lab model. That is the Varma-Simon design adapted to groups.
- [inference] Cheaper alternatives, in order of preference:
  1. Pre-specify w (e.g. 0.3 from the current results, or 0.5 as an uninformed blend) and evaluate it
     on the locked test sets only. No tuning means no leakage at test time. The LOLO-chosen w is then
     just a pre-registered hyperparameter.
  2. Partial nesting: run the 56 inner fits for only 2-3 outer folds (e.g. the labs with the most
     series) and report how much w and the held-out score change versus the leaky version. If the
     change is negligible, document it as a bounded leakage check.
  3. Regularize w toward 0.5 (or toward equal weight) as Yao et al. regularize stacking weights. This
     limits how much leakage can move it.
  4. Choose w by a proper score (log score or CRPS on the log scale) rather than RMSE, following Yao
     et al. That matters more if probabilistic evaluation is adopted (Section 2).
- [inference] Whatever is chosen, the locked tests A and B, scored once with all choices frozen, are
  the leakage-free estimate. The LOLO numbers for tuned additions should be described as optimistic
  screening values.

### Gaps
- How strongly the template's shape parameters are shared across labs (which determines its leakage)
  was not checked. It is in the Stage 3 code, outside the files read.
- No published estimate of leakage size for "LOLO predictions reused for meta-learning" with this few
  groups was found. The partial-nesting check would give the project's own estimate.

## 5. Equal weighting by lab vs by series vs by point: trade-offs

### Takeaway
Equal weight per lab matches the prediction target ("a new lab") and the independence unit used for
inference, so it should stay primary. It does, however, give a lab with one short series the same
influence as a lab with several long ones, which raises variance. Report series-weighted and
point-weighted results as pre-registered sensitivity analyses, and within a lab consider pooling
squared errors across points before taking the square root, so 1-2 point series do not get the same
weight as 10-point ones.

### Cited Findings
- Roberts et al. (2017): the CV and evaluation unit should follow the dependence structure (group /
  hierarchical blocks), because points within a group are not independent. [verified, abstract] —
  [Roberts et al. 2017](https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf)
- Bracher et al. (2021): averages of absolute scores across units are dominated by the units with the
  largest values. Aggregation choices therefore change what the summary measures. [verified] —
  [Bracher et al. 2021](https://ar5iv.labs.arxiv.org/html/2005.12881)
- Hyndman & Koehler (2006): scaling each series' error by a baseline (MASE) is their answer to
  aggregating across series of different scales. [verified at abstract/secondary level] —
  [Hyndman & Koehler 2006](https://ideas.repec.org/p/msh/ebswps/2005-13.html)

### Inferences
- [inference] Trade-offs:
  - Lab-equal (current): unbiased for "expected error in a new lab" if labs are exchangeable. It is
    robust to one lab contributing many series, and consistent with lab-level inference. Cost: high
    variance, because a lab with one 3-point series counts the same as a well-sampled lab.
  - Series-equal: treats each cultivar-condition curve as the unit. More units (13) means lower
    variance, but labs with many series dominate, and series within a lab share protocol, so the
    effective n is still closer to 8.
  - Point-equal: favours densely sampled series and labs, and is dominated by long series. This is the
    weighting least aligned with the scientific question. It is useful only as a check.
- [code observation] Within a lab, `lab_scores` averages per-series RMSEs (series-equal within lab).
  In warm start, a 3-point series becomes 1 scored point. Its "RMSE" is a single |error| with very
  high variance, weighted the same as a 10-point series. An alternative within-lab aggregation is
  sqrt(mean of squared errors over all scored points in the lab) (point-equal within lab, lab-equal
  across labs). Another is a series weight proportional to sqrt(number of scored points). Either
  reduces noise without changing the across-lab unit.
- [inference] Recommendation: primary = lab-equal across labs, with the within-lab aggregation
  pre-declared. Secondary = series-equal and point-equal, both reported. Claim a robust ranking only
  if it holds across all three and across the c-sweep (Section 1). Also report the per-lab table so
  a reader can see whether one lab (e.g. LI20, which broke the no-harm rule for the "ripe" extension)
  drives a result. Leave-one-lab-out influence on the mean difference (drop each lab and recompute)
  is a cheap, transparent robustness display with 8 labs.
- [inference] Excluding series with fewer than 2 scored points from warm-start scoring, or reporting
  them separately, is defensible if pre-declared, but it changes the population of series. State it
  explicitly rather than silently filtering.

### Gaps
- No source was found that formally compares group-, series- and point-weighted CV aggregation for
  hierarchical time series with this few groups. The trade-offs above are reasoned from general
  principles rather than a specific study.
