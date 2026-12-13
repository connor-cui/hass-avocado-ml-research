# Prediction intervals for a new fruit lot from an NLME ODE ripening model (threshold-sensitive onset)

Research notes, 2026-12-13 (AI-written, Claude). Scope: how to build and validate population
prediction intervals for a new group (new fruit lot) from a nonlinear mixed-effects ODE model;
how to handle a prediction (15 C ethylene peak day) that is ill-conditioned near the take-off
threshold f0 ~ f*(T). Sealed test-set papers (Nguyen/Nakano/Maezawa 2006; Win Win Myint/Motonaga
2001; Acta Hort 1311_11; PMC9114344) were not opened or cited.

Labels: "Cited" = stated in the linked source (mostly abstract or full-text summaries fetched
today). "Inference" = my reasoning, not stated in a source. Several sources were read only
as abstracts or search summaries; this is flagged where it matters.

## Q1. Standard approach: population predictive distribution for a new group, parameter uncertainty, and validation (VPC / pcVPC / NPDE / profile likelihood)

### Takeaway
The established recipe is: (1) draw fixed effects and variance parameters from a parameter-uncertainty
distribution (covariance matrix / bootstrap / SIR / profile likelihood), (2) for each draw, sample
new random effects from the estimated RE distribution (NOT set them to zero), (3) simulate the ODE
and report quantiles of the simulated output. A prediction "at RE = 0" is the typical-lot
prediction, not a prediction interval for a new lot. With only 8 groups, the between-group
variance itself is poorly determined, and every frequentist small-k prediction-interval method
studied in the meta-analysis literature has unreliable coverage.

### Cited Findings
- **SIR (sampling importance resampling) for NLME parameter uncertainty.** Dosne, Bergstrand,
  Karlsson et al. present SIR as free of distributional assumptions and requiring no repeated
  parameter estimation; candidates are drawn from a proposal (usually the covariance-matrix
  multivariate normal), weighted by likelihood / proposal density, and resampled; in simulations
  SIR recovered the true parameter uncertainty — [Dosne et al. 2016, J Pharmacokinet Pharmacodyn (PMC5110608)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5110608).
  An automated version with dOFV-plot and temporal-trend diagnostics (results final only when the
  last two iterations agree within sampling noise) is implemented in PsN —
  [Dosne et al. 2017, J Pharmacokinet Pharmacodyn 44(6):509-520, doi:10.1007/s10928-017-9542-0](https://link.springer.com/10.1007/s10928-017-9542-0).
  SIR is positioned as a supplement to the covariance matrix, bootstrap and log-likelihood
  profiling, and can capture asymmetric uncertainty — [PAGE abstract, Dosne 2013](https://www.page-meeting.org/Abstracts/application-of-sampling-importance-resampling-to-estimate-parameter-uncertainty-distributions/).
- **Prediction profile likelihood (Kreutz, Raue, Timmer 2012, BMC Syst Biol 6:120, doi:10.1186/1752-0509-6-120).**
  Instead of sampling a high-dimensional parameter space, scan the one-dimensional prediction
  space: for each candidate prediction value, re-optimise all parameters under the constraint that
  the model reproduces it; thresholding gives a prediction confidence interval (PCI). A
  *validation* profile likelihood adds measurement error, so validation CIs are wider than PCIs.
  A flat profile means the prediction is non-observable and yields an unbounded interval. Shown
  to give desired coverage for a small ODE system; only a proper ML fit is needed —
  [PMC3490710](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490710); [arXiv 1107.0013](https://arxiv.org/abs/1107.0013v1).
- **Profile-Wise Analysis (Simpson & Maclaren 2023, PLoS Comput Biol 19:e1011515).** Propagates
  profile-likelihood confidence sets for each (scalar or 2-D) interest parameter forward into
  prediction sets; the union of these profile-wise prediction sets approximates the full
  likelihood-based prediction set and shows which parameters drive which predictions; ODE case
  studies with Gaussian and non-Gaussian noise; Julia code available —
  [PMC10566698](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10566698/); [arXiv 2307.01539](https://arxiv.org/abs/2307.01539).
  A follow-up applies it to non-identifiable models and compares against full-likelihood
  intervals — [Bull Math Biol 2024, doi:10.1007/s11538-024-01294-0](https://link.springer.com/article/10.1007/s11538-024-01294-0).
- **pcVPC (Bergstrand, Hooker, Wallin, Karlsson 2011, AAPS J 13:143-151, PMID 21302010).**
  Observed and simulated dependent variables are normalised by the typical population prediction
  (per bin median, later variants use a regression-based expected prediction) before computing
  percentiles, removing variability caused by differing independent variables/doses within a bin
  while keeping the VPC's visual interpretation — [PMC3085712](https://pmc.ncbi.nlm.nih.gov/articles/PMC3085712).
- **NPDE.** Comets, Brendel & Mentre, "Computing normalised prediction distribution errors to
  evaluate nonlinear mixed-effect models: the npde add-on package for R", Comput Methods Programs
  Biomed 2008;90(2):154-166 (citation confirmed via search listing; full text not read).
- **Small-k prediction intervals for a new group (random-effects meta-analysis = the simplest
  "new group" problem).** The Higgins-Thompson-Spiegelhalter interval is
  theta_hat +/- t_(k-2, alpha/2) * sqrt(tau2_hat + SE(theta_hat)^2). In Partlett & Riley's
  simulations (REML), 95% PI coverage with k = 7 studies was 94.9% under large heterogeneity
  but 89.0-89.6% under moderate heterogeneity; k = 10 gave 87.2-88.3% at moderate heterogeneity;
  k = 3 gave 99.6-100% (over-wide). They recommend PIs only with large heterogeneity and at least
  ~5 reasonably balanced studies; with unbalanced sizes or low heterogeneity all methods fail;
  changing df to k-3 did not help consistently; they point to Bayesian approaches with an
  empirically based prior on the between-study variance —
  [Partlett & Riley 2017, Stat Med (PMC5157768)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5157768).
- Poor PI coverage is especially documented for < 20 studies; a confidence-distribution +
  parametric-bootstrap PI keeps coverage closer to nominal in simulations —
  [Nagashima, Noma, Furukawa 2019 (arXiv 1804.01054)](https://arxiv.org/html/1804.01054v5).
  A 2024 review of frequentist PI methods argues that with few studies no reliable conclusion can
  be drawn from the PI and that the distribution of coverage (not just its mean) matters —
  [arXiv 2408.08080](https://www.arxiv.org/pdf/2408.08080).

### Inferences
- **RE = 0 is the wrong object for a new-lot prediction.** Because peak day is a strongly
  nonlinear (near-singular) function of logit f0, the peak day at the typical lot (RE = 0) is
  neither the mean nor necessarily the median of peak days across lots (Jensen-type effect; the
  median is preserved only for monotone maps when RE = 0 is also the RE median, and then only
  for lots that take off). The 5-9 day 15 C error is what you would expect if the
  between-lot maturity spread is pushing a sizable fraction of lots close to f*(15 C).
- **Recommended pipeline for this model** (inference, assembled from the cited pieces):
  1. Parameter uncertainty: use the Hessian MVN as SIR proposal and run SIR (cheap compared with
     8-series bootstrap, which with k = 8 resamples groups very coarsely). Profile the
     logit-f0 RE standard deviation separately; it is the parameter that drives the 15 C tail.
  2. For each parameter draw, draw new (log time-scale, logit-f0) REs from their estimated
     joint normal, simulate at 15/20/25 C, and store: take-off yes/no within horizon, peak day if
     yes, peak height.
  3. Report quantile-based intervals (e.g. 10/50/90%), not mean +/- SD; report the take-off
     probability separately (Q2).
  4. Use a profile (Kreutz) PCI for the 15 C median peak day as a second opinion; a one-sided
     or unbounded profile is itself an honest finding ("not observable from these 8 series").
- **Validation with 8 series:** a VPC/pcVPC on 8 curves is mostly a visual sanity check. More
  informative: leave-one-series-out (LOGO) refits, and for each held-out series compute the
  predictive-distribution percentile (PIT) of its observed peak day and take-off status; NPDE is
  the continuous-trajectory analogue. With 8 PIT values you can detect only gross miscalibration
  (e.g. several at 0 or 1).
- Using a Bayesian prior on the RE variances (as Partlett & Riley suggest for meta-analysis) is
  the most defensible small-k remedy; a weakly informative half-normal prior on SD(logit f0)
  stated before looking at test data would avoid tau = 0 collapse or over-wide REML estimates.

### Gaps
- I did not find an NLME paper that specifically studies prediction-interval coverage for a new
  group with only ~8 groups in an ODE model; the meta-analysis results above are the closest
  quantitative evidence.
- DOI of the 2016 SIR paper not independently verified (dissertation reference lists differ);
  cite via PMC5110608.

## Q2. Time-to-event outputs: peak-time distributions with a "no take-off within horizon" probability; onset near a bifurcation

### Takeaway
Treat the 15 C outcome as a mixed discrete/continuous prediction: P(take-off within horizon) plus
the conditional distribution of peak day given take-off. This mirrors standard time-to-event
practice (Kaplan-Meier VPCs, cure-fraction plateaus). Dynamical-systems theory says passage times
diverge near a threshold, so the conditional distribution is right-skewed and heavy-tailed; mean
+/- SD summaries and symmetric intervals are inappropriate there.

### Cited Findings
- **Time-to-event VPCs in pharmacometrics** compare observed and simulated Kaplan-Meier curves
  (for each nth event); the R `vpc` package supports (repeated) time-to-event data —
  [vpc package reference manual (CRAN)](https://cran.r-project.org/web/packages/vpc/refman/vpc.html).
  Hazard-based alternatives (Huh & Hutmacher; kernel-based visual hazard comparison, Goulooze et
  al.) exist — [Goulooze et al., AAPS J (s12248-017-0162-9)](https://link.springer.com/article/10.1208/s12248-017-0162-9).
- **Cure fraction:** a KM curve that levels off above zero suggests a non-zero cured fraction,
  and the plateau estimates it only if follow-up is long enough; visual judgement is subjective —
  [arXiv 2403.16832 (testing for sufficient follow-up)](https://arxiv.org/pdf/2403.16832);
  [Tutorial on cure-model appropriateness, arXiv 2605.04999](https://arxiv.org/pdf/2605.04999).
  (Search summaries only; full texts not read.)
- **Deterministic delay near a saddle-node ("ghost"/bottleneck):** passage time scales as
  t ~ r^(-1/2) as the distance r past the bifurcation goes to 0, for any generic saddle-node in a
  smooth vector field regardless of dimension; degenerate cases change the exponent —
  [Kuehn, arXiv 0807.1546](https://arxiv.org/pdf/0807.1546).
- **With noise:** mean escape time and the full escape-time distribution through a noisy
  saddle-node have a renormalisation-group scaling form (Hathcock & Sethna) —
  [arXiv 1902.07382](https://arxiv.org/abs/1902.07382v3); with intrinsic noise the scaling is
  more complex than a simple power law ("stochastic ghosts") —
  [arXiv 2202.12254](https://ar5iv.labs.arxiv.org/html/2202.12254).
- Prediction profile likelihood: non-observable predictions give unbounded CIs —
  [Kreutz et al. 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490710).

### Inferences
- **Which divergence law applies here.** If f* is an *unstable equilibrium* of the climacteric
  ODE (take-off iff f0 > f*), the standard linearisation gives a time to leave the neighbourhood
  of f* of roughly t ~ (1/lambda(T)) * ln(c / (f0 - f*)), where lambda(T) is the local growth
  rate at f*. That is a logarithmic divergence, multiplied by 1/lambda(T), which is largest at 15 C
  under Arrhenius scaling. If instead temperature moves the system through a saddle-node (f*
  collides with a stable state), the Kuehn r^(-1/2) law applies. Check which one the fitted
  model has by plotting simulated peak day vs (f0 - f*) on log and log-log axes. (Textbook
  dynamical-systems reasoning; I did not fetch a source for the log law.)
- **Consequence for the predictive distribution.** With logit f0 ~ Normal(mu, s^2) across lots,
  P(no take-off) = P(f0 <= f*(T)) = Phi((logit f*(T) - mu)/s), a point mass that the RE = 0
  prediction ignores entirely; conditional on take-off, peak day has a long right tail made of
  lots just above f*. At 20/25 C, if f*(T) is far below typical f0 the tail is negligible, which
  matches "20/25 C accurate, 15 C off by 5-9 d".
- **Reporting format (recommended):** for each temperature report (a) P(take-off by day H) with
  its parameter-uncertainty interval, (b) the 10/50/90% quantiles of peak day among lots that take
  off, (c) the unconditional distribution as a survival-type curve "fraction of lots that have
  peaked by day t", which is directly comparable to a KM-style VPC and handles censoring at the
  horizon. Score held-out lots with a proper scoring rule that accepts censoring (e.g. CRPS on
  the censored peak day, or log score with a "no peak by H" category). Error in days of the
  point prediction is a poor metric where the predictive distribution is bimodal.
- **First-passage / inverse-Gaussian framing.** An inverse-Gaussian time arises for drift-diffusion
  hitting a fixed barrier; here the stochasticity is mainly in the initial state (between-lot
  f0), not in intrinsic noise, so the induced peak-day distribution is better obtained by pushing
  the RE distribution through the ODE (Monte Carlo) than by assuming an inverse-Gaussian shape.

### Gaps
- No source found that applies onset-time prediction near a bifurcation to fruit ripening or
  climacteric take-off specifically.
- No source found on KM-VPCs for cure-fraction NLME models (how to stratify by predicted cure).

## Q3. Conformal or leave-one-group-out calibration with very few groups (k = 8)

### Takeaway
Distribution-free guarantees for a new group exist (Dunn, Wasserman, Ramdas 2023), but with k = 8
exchangeable groups the best finite-sample two-sided guarantee from single subsampling is about
78% (alpha >= 2/9); one-sided sets need alpha > 1/9 (about 89%). Groups at different
temperatures are not exchangeable for a 15 C prediction, so the effective k at 15 C is the number
of 15 C series. Conformal can therefore at most widen a model-based interval; it cannot
substitute for one here.

### Cited Findings
- **Dunn, Wasserman, Ramdas, "Distribution-free prediction sets for two-layer hierarchical models",
  JASA 2023;118(544):2491-2502** (arXiv 1809.07441). Setting: k groups, each with n_j iid
  observations from P_j, P_j drawn from a common Pi; target is a new observation from a new group.
  - Double conformal: finite-sample coverage >= 1-alpha, needs equal group sizes; nontrivial only
    if k >= 4/alpha - 1; overcovers, widest sets.
  - CDF pooling: only asymptotic (coverage -> 1-alpha as k -> infinity), nontrivial for any k;
    undercovers for small/moderate k (k <= 35 in balanced simulations), worse if unbalanced;
    smallest sets.
  - Single subsampling (one random obs per group): finite-sample >= 1-alpha; nontrivial if
    k >= 2/alpha - 1; interval [Y_(r), Y_(s)] with r = floor((k+1)alpha/2), s = ceil((k+1)(1-alpha/2)).
  - Repeated subsampling: guaranteed >= 1-2alpha, nontrivial if k > 2/alpha - 1, empirically close
    to 1-alpha (overcovers by up to 0.05 at small k).
  - One-sided supervised p-values satisfy pi >= 1/(k+1), so sets are the whole line unless
    alpha > 1/(k+1).
  - Real example k = 18: pooling undercovered by ~0.02-0.03; subsampling overcovered by ~0.03-0.06.
  — [ar5iv full text](https://ar5iv.labs.arxiv.org/html/1809.07441); [JASA listing](https://ideas.repec.org/a/taf/jnlasa/v118y2023i544p2491-2502.html).
- Hierarchical conformal prediction generalises this (Dunn et al. is a special case) —
  [arXiv 2306.06342](https://arxiv.org/abs/2306.06342).
- **Jackknife+ (Barber, Candes, Ramdas, Tibshirani, Ann Stat 2021, doi:10.1214/20-AOS1965):**
  worst-case coverage 1-2alpha under exchangeability only; plain jackknife can have zero coverage
  in degenerate cases; in practice usually ~1-alpha — [arXiv 1905.02928](https://arxiv.org/abs/1905.02928).
  CV+ has a (1 - 2alpha - sqrt(2/n)) bound (secondary summary in search results).

### Inferences
- **Arithmetic for k = 8 (all temperatures pooled, as if exchangeable):** single subsampling
  needs alpha >= 2/(k+1) = 0.222, so the strongest two-sided finite-sample guarantee is ~77.8%
  and the interval is then [min, max] of the 8 held-out values. A nominal 80% or 90% interval
  cannot be certified. One-sided: alpha > 1/9, i.e. at most ~88.9%.
- **Exchangeability fails across temperatures.** A 15 C prediction is a covariate-shifted target;
  pooling LOGO residuals from 20/25 C (where errors are small) would understate 15 C error.
  If the data hold only 2-3 series at 15 C, no conformal method gives a nontrivial guarantee
  there. Conformalising a *normalised* score (e.g. residual divided by the model's own predictive
  spread, or the PIT) across temperatures is a reasonable heuristic but its validity rests on
  the assumption that the model's spread is correctly scaled across T; state that as an assumption.
- **What LOGO can honestly provide with 8 series:** an empirical check (k = 8 PIT values / 8
  coverage indicators), reported as "x of 8 held-out lots fell inside the nominal 80% interval",
  with a binomial interval (e.g. 7/8 is compatible with true coverage from ~47% to ~100% at 95%
  Clopper-Pearson; my calculation). This is evidence, not a guarantee.
- Since the synthetic generator is known, coverage of the model-based new-lot interval can be
  studied properly on synthetic replicates (many simulated datasets of 8 series), as long as this
  is labeled as a synthetic calibration study and not as validation on real lots (project rule).

### Gaps
- No paper found giving coverage results for conformal or LOGO prediction intervals with
  covariate (temperature) shift and k < 10 groups.

## Q4. Postharvest practice: how batch prediction uncertainty is reported, and batch-to-batch spread in onset

### Takeaway
The Tijskens/Hertog/Schouten line models lot-to-lot and fruit-to-fruit variation as a random
shift in biological age (a time shift, normally distributed), fitted with nonlinear mixed or
probabilistic kinetic models; uncertainty is typically reported as explained variance (R2 /
adjusted R2) and as predicted spread of the batch distribution over time, rather than as
calibrated prediction intervals for a new batch. Direct numbers on batch-to-batch spread of
ripening onset times were scarce in what I could access.

### Cited Findings
- **Hertog, Lammertyn, Desmet, Scheerlinck, Nicolai 2004, Postharvest Biol Technol 34:271-284
  (doi:10.1016/j.postharvbio.2004.05.014).** Probabilistic kinetic approach: kinetic colour model
  in time and temperature, with biological age as a random variable; tomato cultivars 'Quest',
  'Style', 'Tradiro' at 12, 15, 18 C; an independent test on 'Tradiro' at 18 C predicted the
  propagation of colour variation from the initial colour distribution at harvest with adjusted
  R2 = 0.96 — [Lirias record](https://lirias.kuleuven.be/1090377); [phtnet abstract](https://www.phtnet.org/research/download/pdf/wv276.pdf).
  (Abstract-level only; SD of biological age not obtained.)
- Extension to dynamic temperature: Hertog et al. 2007, Postharvest Biol Technol 43:183-192 —
  [record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........4cb6a6d8162093cdf958560b09c4cb7b).
- Comparison of statistical techniques for batch variance with tomato colour (Hertog, Lammertyn,
  De Ketelaere, Scheerlinck, Nicolai), Acta Hort 712 (2006) — [ISHS 712_12](https://ishs.org/ishs-article/712_12/);
  acceptance/rejection of tomato batches vs harvest maturity and temperature, Acta Hort 712 —
  [WUR record](https://research.wur.nl/en/publications/acceptance-and-rejection-of-tomato-batches-in-the-chain-the-influ).
- **Tijskens et al.:** batch variance originates mainly from harvest-maturity differences; in
  tomato colour the key explanatory variable is the distance between actual and minimum
  attainable colour; explained parts well over 95% — [Acta Hort 600_100 (2003)](https://www.ishs.org/ishs-article/600_100);
  [Biological variance, burden or benefit](https://research.wur.nl/en/publications/biological-variance-burden-or-benefit).
  Accounting for biological variation raises explained variance from about 60-80% to about 95%,
  including firmness of cut tomatoes —
  [Tijskens, Schouten, Unuk, Simcic 2015, "Green mathematics" (AGRIS)](https://agris.fao.org/search/en/records/67598c86c7a957febdfbdcec).
  The biological shift factor across individuals in a batch and across batches appears normally
  distributed — [ISHS 687_3](https://ishs.org/ishs-article/687_3/) (search-snippet level).
- **Numbers on spread (fruit level, preharvest):** Tran et al. 2017 (Front Plant Sci 8:608,
  doi:10.3389/fpls.2017.00608), tomato in Hanoi, fruit-specific biological-age shift
  Delta t = 7.01 +/- 2.82 d (winter) and 5.39 +/- 2.12 d (summer) (the +/- is probably SD,
  not stated); no prediction intervals reported for growth/harvest simulations; parameters given
  with standard errors and model fit as R2 (98.9% / 98.5%) —
  [Frontiers full text](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2017.00608/full).

### Inferences
- Postharvest literature supports the project's logit-f0 RE as a "biological age shift" and
  the normal-distribution assumption for it, but it does not supply a validated way to state a
  new-batch prediction interval; the field's reporting norm (R2 on fitted batches) is not a
  predictive check. A new-lot predictive distribution with LOGO checks would go beyond typical
  practice; claims should stay modest.
- Translating a fruit-level biological-age SD of ~2-3 d (Tran et al.) into the model: if the
  logit-f0 RE implies an age spread of that order, then near the 15 C threshold the induced peak-day
  spread can be far larger than 2-3 d because of the divergence in Q2. That is consistent with
  the observed 5-9 d synthetic errors, but the numbers are not directly comparable (preharvest
  colour, different cultivar and climate).

### Gaps
- Could not obtain the SD of biological age per batch from Hertog et al. 2004 (paywalled; abstract
  only) or batch-to-batch onset-time spreads from De Ketelaere or Schouten papers. A WUR e-depot
  PDF (edepot.wur.nl/198431, ~143 scanned pages) could not be read as text (no OCR attempted).
  Note: the WebFetch tool automatically cached that PDF under the C: Claude tool-results folder
  (not chosen by me); nothing was saved under the D: downloads folder.
