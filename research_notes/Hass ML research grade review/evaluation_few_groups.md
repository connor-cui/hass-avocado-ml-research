# Evaluation and inference with very few groups (10 barrels): are the Hass scoring and testing choices standard, and what would reviewers require?

AI-written (Claude), 7 Dec 2026, sub-question 3 of `docs/hass_research_grade_brief.md`. Project files read: that brief, `model/hass_direct_ml/README.md` (P0, Study 3m, Study 3i sections), `protocol_P0_scorecard.json`, `protocol_study3m.json`. No code was run. Numerical examples marked "computed here" are hand arithmetic from numbers in the README, not new results.

Verification levels used below:
- **[opened-full]**: full text (or the relevant section) was fetched and read.
- **[opened-abstract]**: only the abstract or landing page was read.
- **[search-snippet]**: seen only in search results; not opened. Treat as unverified until a human opens it.

Sources actually opened (DOI / arXiv):
- Bracher, Ray, Gneiting & Reich 2021, *Evaluating epidemic forecasts in an interval format*, PLoS Comput Biol 17(2): e1008618, DOI 10.1371/journal.pcbi.1008618 [opened-full].
- Bosse, Abbott, Cori, van Leeuwen, Bracher & Funk 2023, *Scoring epidemiological forecasts on transformed scales*, PLoS Comput Biol 19(8): e1011393, DOI 10.1371/journal.pcbi.1011393 [opened-full, first 100k of 102k chars].
- Barber, Candès, Ramdas & Tibshirani, *Predictive inference with the jackknife+*, arXiv:1905.02928 (Ann. Statist. 2021) [opened-full via ar5iv, first 100k of 147k chars].
- Angelopoulos & Bates, *A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification*, arXiv:2107.07511 v6 [opened-full via ar5iv, first 100k of 266k chars].
- Dunn, Wasserman & Ramdas, *Distribution-Free Prediction Sets for Two-Layer Hierarchical Models*, arXiv:1809.07441 (accepted JASA) [opened-abstract].
- Vehtari, Gelman & Gabry, *Practical Bayesian model evaluation using leave-one-out cross-validation and WAIC*, arXiv:1507.04544 (Stat. Comput. 2017; journal DOI not shown on the page I read) [opened-full via ar5iv].
- Merkle, Furr & Rabe-Hesketh 2019, *Bayesian comparison of latent variable models: Conditional vs marginal likelihoods*, Psychometrika 84: 802-829, DOI 10.1007/s11336-019-09679-0, arXiv:1802.04452 [opened-abstract].
- Lakens 2017, *Equivalence Tests: A Practical Primer for t Tests, Correlations, and Meta-Analyses*, Soc. Psychol. Personal. Sci. 8(4): 355-362, DOI 10.1177/1948550617697177 [opened-abstract via Europe PMC record; publisher page and PMC returned 403 / bot check].
- Roberts et al. 2017, *Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure*, Ecography 40(8): 913-929 [search-snippet; full text not opened].
- Harvey, Leybourne & Newbold 1997, *Testing the equality of prediction mean squared errors*, Int. J. Forecast. 13(2): 281-291 [search-snippet].
- Webb, *Reworking wild bootstrap based inference for clustered errors*, QED WP 1315; Canay, Santos & Shaikh on wild bootstrap with few clusters [search-snippet].
- Gneiting & Raftery 2007 (JASA, DOI 10.1198/016214506000001437) was **not opened directly**; claims about it below come via Bracher et al. 2021, which builds on it.
- Failed fetches (so not used as evidence): Lakens 2017 full text (SAGE 403, PMC bot check), Cameron & Miller 2015 JHR PDF (unreadable binary), Diebold 2015 "DM test" PDF (403), arXiv PDFs of 2107.07511 and 1905.02928 (binary; ar5iv HTML used instead).

---

## Q1. Proper scoring rules: is the IS90/IS50 + CRPS + log score + PIT set appropriate, and is scoring on log(efflux + 0.01) acceptable?

### Takeaway
The score set is standard and proper, and scoring on a log scale is an accepted, propriety-preserving choice. Three things fall short of current practice: the conformal forecasters get no CRPS ("n/a"), so the headline comparison rests on a single interval level; the offset 0.01 is not justified or sensitivity-tested; and coverage/PIT are read at the reading level although readings are clustered in barrels.

### Cited Findings
- The interval score for a central (1-α) interval is width plus penalties with slope 2/α for observations outside it; lower α makes misses costlier. This matches the project's "width + (2/alpha) x miss distance" — [Bracher et al. 2021, Sec. 2.2](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008618) [opened-full].
- The weighted interval score (WIS) combines the median and K central intervals (weight 1/2 on the median term); it is "proper for any set of nonnegative (unnormalized) weights", and for large K with evenly spaced levels it approximates the CRPS — [Bracher et al. 2021, Sec. 2.2, Eq. 3](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008618).
- The COVID-19 Forecast Hub standard uses K = 11 intervals, α = 0.02, 0.05, 0.1, 0.2, ..., 0.9, plus the median — [Bracher et al. 2021](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008618).
- WIS decomposes into sharpness (widths) and calibration (penalties); WIS and CRPS reduce to absolute error for point forecasts — [Bracher et al. 2021](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008618).
- Proper scores should be aggregated by sum or average, which preserves propriety; truncating the log score makes it improper — [Bracher et al. 2021, Sec. 2.3](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008618).
- PIT histograms should be roughly uniform for a calibrated forecast; L/J shapes mean bias, U / inverse-U mean under/over-dispersion — [Bracher et al. 2021, Sec. 4.2](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008618).
- Transforming forecasts and observations with a strictly monotone function (e.g. the log) **before** scoring preserves propriety; taking the log of CRPS values **after** scoring does not and rewards over-sharp forecasts — [Bosse et al. 2023](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011393) [opened-full].
- On the log scale, CRPS/WIS approximates a probabilistic relative (percentage) error, tracks growth-rate error for exponential processes, and is variance-stabilising under a quadratic mean-variance relation — [Bosse et al. 2023](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011393).
- Offset rule of thumb: log(x + a) differs little from log(x) when x > 5a and negligibly when x > 50a; a larger a gives low values less weight; results depend on a, rankings can change, and the authors suggest plotting the effect of several a values — [Bosse et al. 2023](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011393).
- If a predictive distribution puts mass near zero, the log-scale dispersion penalty can become excessive (their example: a baseline whose 50% interval included zero) — [Bosse et al. 2023](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011393).
- Bosse et al. recommend that log-scale evaluation "should complement" natural-scale evaluation rather than replace it — [Bosse et al. 2023](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011393).

### Inferences
- **Standard and fine:** IS90/IS50, CRPS, log predictive density and PIT, averaged over readings, with raw score differences rather than skill ratios. Scoring log(efflux + a) is defensible, because ethylene efflux spans orders of magnitude between preclimacteric and climacteric readings, so a natural-scale score would be dominated by a few climacteric peaks.
- **Gap 1: one interval level carries the headline.** IS90 alone is a coarse summary. Conformal methods can produce an interval at every α, so WIS at the Hub's 11 levels can be computed for **every** forecaster, conformal ones included. That replaces "CRPS n/a" with a common CRPS-approximating score. Fix: compute per-α conformal quantiles and WIS for F1-F6; keep IS90 as the preregistered primary and report WIS as secondary.
- **Gap 2: the offset is unjustified.** With a = 0.01 nmol/kg/s, Bosse's rule says readings below about 0.05 nmol/kg/s are materially affected by the offset. Preclimacteric Hass efflux can sit in this range (the model's day-0 value is 2.2e-5 nmol/kg/s, per the P1 section of the README). Fix: report the primary difference at a ∈ {0.001, 0.01, 0.1} and on the natural scale as a sensitivity table, and state in the protocol why 0.01 was chosen (for example, about the measurement detection limit, if the source gives one).
- **Gap 3: the log score is fragile here.** For F1 (PIT [7, 4, 3, 16, 29], medians 2-3 log units low) the log score will be dominated by a few tail readings. Report it, but do not let it lead; never truncate it (truncation is improper).
- **Gap 4: clustered coverage and PIT.** The Wilson intervals on 59 readings treat readings as independent. Within-barrel residuals are strongly correlated (whole barrels are under-predicted), so the effective sample size for coverage is nearer 10 than 59. Fix: give coverage with a cluster bootstrap or a barrel-level interval, plus per-barrel coverage and PIT. Do not run a chi-square test on the 5-bin PIT with 59 clustered readings.

### Gaps
- Gneiting & Raftery 2007 and Gneiting & Katzfuss 2014 were not opened; their content is cited only through Bracher et al. 2021.
- I found no source giving a measurement detection limit for the Gwanpua barrel efflux data, which would anchor the offset a. That needs the paper itself.

---

## Q2. Grouped cross-validation: is exact leave-one-barrel-out (LOGO) right, versus PSIS-LOO / importance-sampled leave-one-group-out, given dependence within barrels?

### Takeaway
Exact LOGO refits are the correct, and the most conservative, choice for forecasting a new barrel. PSIS-LOO at the barrel level would likely fail its Pareto-k diagnostic with about 6 readings per group, and the literature says to fall back to exact or K-fold grouped refits, which is what the project already does. What is missing is a harder "new temperature" split and an explicit statement that LOGO folds share 8 of 9 training barrels, so fold scores are not independent.

### Cited Findings
- Ignoring temporal, spatial or hierarchical structure in CV "seriously underestimates" predictive error. Block CV is "nearly universally more appropriate" for predicting to new data. But blocking can restrict the predictor ranges available for training and so overstate interpolation error — [Roberts et al. 2017, Ecography (search summary)](https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf) [search-snippet].
- Pareto k: k < 0.5 good; 0.5-0.7 still workable in practice; when k > 0.7, refit exactly for the problem points, use K-fold, or use a more robust model — [Vehtari, Gelman & Gabry, arXiv:1507.04544](https://ar5iv.labs.arxiv.org/html/1507.04544) [opened-full].
- When each left-out unit is a whole group, importance sampling gets harder as the group grows, so PSIS-LOO/WAIC may perform worse; use K-fold CV with folds "built around the hierarchical structure" — [Vehtari et al., arXiv:1507.04544](https://ar5iv.labs.arxiv.org/html/1507.04544).
- The SE of an elpd difference is sqrt(n · Var(pointwise differences)). For small n the normal approximation is doubtful because the terms are dependent and skewed; the authors suggest a Bayesian bootstrap and say more research is needed — [Vehtari et al., arXiv:1507.04544](https://ar5iv.labs.arxiv.org/html/1507.04544).
- Marginal likelihood (barrel effects integrated out) corresponds to leave-one-cluster-out CV and predicts **new** clusters; conditional likelihood corresponds to leave-one-unit-out and predicts readings within **known** clusters — [Merkle, Furr & Rabe-Hesketh 2019, arXiv:1802.04452](https://arxiv.org/abs/1802.04452) [opened-abstract].

### Inferences
- **Standard and fine:** exact LOGO with complete refits per fold (including nested refits for the conformal calibration), and F1's population draws θ = μ + τz. These are the marginal, new-cluster predictive that Merkle et al. say matches leave-one-cluster-out. PSIS-LOGO would save compute only if k̂ < 0.7, which is unlikely for whole barrels at 6 readings each under a hierarchical ODE model. Exact refits are what reviewers would ask for anyway.
- **Gap 1: fold dependence.** The 10 fold scores come from training sets that overlap in 8 of 9 barrels. So even the barrel-level t-interval treats as independent quantities that are not fully independent. This is a known limitation of CV-based comparison. State it, and do not claim more than "estimates of new-barrel performance for this study".
- **Gap 2: no extrapolation test.** LOGO mixes interpolation (a held-out 20 °C barrel with other 20 °C barrels in training) and extrapolation. Following Roberts et al.'s logic, add **leave-one-temperature-out** (3 folds) as a secondary, explicitly extrapolative split, and report the two separately. Per Roberts' caveat, expect it to be pessimistic, and say so.
- **Gap 3: validation barrels T10/T11 differ in design** (30-40 mL/min flow, per `protocol_study3m.json`). Report results with and without them, or stratified by design, because a held-out T10/T11 is a different prediction task from a held-out calibration barrel.
- **Gap 4: per-reading score SE.** If any elpd-style comparison is reported, give a barrel-level (cluster) SE, not Vehtari's reading-level formula, because readings within a barrel are dependent.

### Gaps
- Roberts et al. 2017 full text was not opened, so the exact blocking recommendations for hierarchical data are from the abstract/search summary only. An open copy is at the Freiburg URL above and Dryad doi:10.5061/dryad.737gk.
- Bengio & Grandvalet (2004, no unbiased variance estimator for K-fold CV) and Nadeau & Bengio (2003, corrected resampled t-test) are standard citations for Gap 1 but were **not opened** (no search was run for them).

---

## Q3. Conformal intervals with about 9 calibration barrels: what do the finite-sample guarantees give, how variable is coverage, and is exchangeability across barrels at different temperatures violated?

### Takeaway
The project's "LOGO-CV conformal" is the plain jackknife / CV construction, which has **no** finite-sample guarantee. It also pools about 53 residual readings as if they were exchangeable, while the exchangeable units are barrels: there are about 9 of them, and they are not even exchangeable across temperatures and flow designs. The honest statement is "conformal-style recalibration with empirical coverage 0.88-0.95 on 10 barrels", not "conformal coverage guarantee". A guarantee-bearing version (jackknife+/CV+ at the barrel level, or the Dunn et al. hierarchical methods) is possible at 90% but has huge conditional variability, and is impossible at 95% with 9 calibration barrels.

### Cited Findings
- Split conformal guarantees 1-α ≤ P(Y ∈ C) ≤ 1-α + 1/(n+1) (marginal coverage), under i.i.d./exchangeable calibration and test points — [Angelopoulos & Bates, arXiv:2107.07511, Sec. 1](https://ar5iv.labs.arxiv.org/html/2107.07511) [opened-full].
- Coverage conditional on the calibration set is random, distributed Beta(n+1-l, l) with l = ⌊(n+1)α⌋; with n = 1000, coverage is "typically between .88 and .92". Their Table 1 gives the n needed to keep the deviation within ε (e.g. n = 22 for ε = 0.1, n = 102 for ε = 0.05 at α = δ = 0.1) — [Angelopoulos & Bates, Sec. 3.2, Eq. 16](https://ar5iv.labs.arxiv.org/html/2107.07511).
- Group-balanced coverage is obtained by running conformal separately within each group, with group-specific quantiles — [Angelopoulos & Bates, Sec. 4.1](https://ar5iv.labs.arxiv.org/html/2107.07511).
- Under covariate shift the data are no longer exchangeable; reweighting calibration scores by likelihood ratios w(x) = dP_test/dP restores coverage when the shift is known. Under drift, the bound loses a term 2Σw̃ᵢεᵢ — [Angelopoulos & Bates, Secs. 4.5-4.6](https://ar5iv.labs.arxiv.org/html/2107.07511).
- The plain jackknife (full-data prediction ± quantile of leave-one-out residuals) "does not have any universal theoretical guarantees", and its coverage can be zero (Theorem 2). Jackknife+ (leave-one-out predictions at the test point ± leave-one-out residuals) guarantees ≥ 1-2α; jackknife-minmax guarantees ≥ 1-α but is conservative; K-fold CV+ guarantees ≥ 1-2α − min{2(1-1/K)/(n/K+1), (1-K/n)/(K+1)} — [Barber et al., arXiv:1905.02928, Theorems 1-4](https://ar5iv.labs.arxiv.org/html/1905.02928) [opened-full].
- Empirically, jackknife and jackknife+ "often" give nearly identical intervals with about 1-α coverage. The jackknife undercovers when the fitting algorithm is unstable — [Barber et al.](https://ar5iv.labs.arxiv.org/html/1905.02928).
- All of these need exchangeability of the n+1 points and a fitting algorithm symmetric in its training data — [Barber et al.](https://ar5iv.labs.arxiv.org/html/1905.02928).
- Standard conformal exchangeability "does not hold when groups of observations come from distinct distributions". Dunn et al. propose CDF pooling (asymptotic coverage), single subsampling and repeated subsampling (recommended when finite-sample guarantees are needed) for predicting in a new group — [Dunn, Wasserman & Ramdas, arXiv:1809.07441](https://arxiv.org/abs/1809.07441) [opened-abstract].

### Inferences (numbers computed here by hand)
- **What the project's construction is.** Per `protocol_P0_scorecard.json`, A4 uses the full 9-barrel GP mean, plus a half-width equal to a quantile of residuals pooled from nested leave-one-barrel-out fits. In Barber et al.'s terms that is the group-level **CV/jackknife**, not CV+ or jackknife+. The README's own erratum ("has no finite-sample guarantee") is therefore correct, and the word "conformal" in result tables should be qualified everywhere.
- **The unit problem.** The protocol's quantile index ceil((1-α)(n+1)) uses n = the number of pooled **readings** (about 53). Exchangeability holds, if anywhere, between **barrels**. With reading-level n = 53 the nominal conditional spread would be Beta(49, 5): SD about 0.04. With barrel-level n = 9, Beta(9, 1) at α = 0.1 has mean 0.90 and SD about 0.09, and its 5th percentile is 0.05^(1/9) ≈ 0.72. So a single 9-barrel calibration can realistically give about 72% coverage on new barrels. The observed 0.88-0.95 range is consistent with that variability and is not evidence of calibration.
- **95% is not reachable with a barrel-level guarantee.** ceil(0.95 × 10) = 10 > 9 calibration barrels, so the split-conformal 95% interval is infinite. At 90%, ceil(0.9 × 10) = 9, so the interval is the **maximum** of the 9 barrel scores. Any 95% interval reported is therefore guarantee-free.
- **Exchangeability is plausibly violated.** The 10 barrels are at three temperatures, with different supply gases and two flow designs (T10/T11). Residual magnitude on the log scale likely differs by temperature (climacteric timing). A held-out 5 °C barrel calibrated mostly on warmer barrels is a covariate-shift case. Group-balanced conformal per temperature is impossible (about 3 barrels per temperature). Weighted conformal needs a known shift ratio, which you cannot estimate from 9 barrels.
- **Reviewer-proof fixes, ranked by cost.**
  1. **Rename and reframe (zero cost).** Call A4/F4/F5/F6 "LOGO-CV recalibrated intervals (jackknife-style, no finite-sample guarantee)". Report empirical coverage per barrel and per temperature.
  2. **Barrel-level jackknife+ / CV+ (cheap; reuses existing nested fits).** For held-out barrel j, use each nested model μ̂₋ᵢ (fitted without barrels i and j) to predict barrel j, and form the interval from {μ̂₋ᵢ(x) ± Rᵢ}, where Rᵢ is that nested model's residual score on barrel i. Use a **barrel-level** score Rᵢ, for example the max or a high quantile of the absolute log residuals over barrel i's readings, so that the score is one exchangeable number per barrel. This is the Dunn et al. idea of treating the group as the unit. Guarantee: ≥ 1-2α marginally over new barrels, only under barrel exchangeability.
  3. **Normalised scores (cheap).** Divide residuals by a per-reading scale (e.g. the GP predictive SD, or the spread of the mechanistic predictive). This makes residuals more homogeneous across temperatures and reduces, but does not remove, the exchangeability problem.
  4. **State the conditional-variability band.** Quote the Beta(9, 1) interval for barrel-level 90% coverage (central 90% band about 0.72-0.99) next to every coverage number.

### Gaps
- Dunn et al. 2022: only the abstract was opened, so the exact form of the repeated-subsampling guarantee for a new group was not read. Open arXiv:1809.07441 Sec. 3-4 before implementing.
- Barber et al. 2023, *Conformal prediction beyond exchangeability* (arXiv:2202.13415), is the natural citation for non-exchangeable weighting. It was **not opened**.
- I did not find (no search run) a conformal method designed for about 10 groups with a covariate shift in the group-level covariate (temperature). This seems to be an open problem; treat it as a limitation, not a fixable gap.

---

## Q4. Paired comparison with 10 barrels: t-interval vs permutation vs bootstrap; Diebold-Mariano-type tests; making "no difference shown" informative (TOST, minimum detectable effect, power)

### Takeaway
Averaging per-barrel score differences and testing over the 10 barrels is the right unit of analysis. The 9-df t-interval is the standard primary. An exact sign-flip permutation test (1,024 sign patterns) is the best robustness check. The P0 cluster percentile bootstrap over 10 barrels is the weakest of the three and should be demoted. "No difference shown" is uninformative as it stands. TOST on the existing numbers shows that equivalence could only be claimed for margins of about 1.3 IS units (about 30% of the GP's score). Detecting or excluding a 10% difference would need on the order of 150 barrels, so the honest claim is "inconclusive; parity not established".

### Cited Findings
- Researchers often wrongly conclude an effect is absent from a non-significant test. Equivalence testing (TOST) can reject effects large enough to matter, using bounds set at a prespecified smallest effect size of interest (SESOI) — [Lakens 2017, DOI 10.1177/1948550617697177 (abstract via Europe PMC)](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1177/1948550617697177&resultType=core&format=json) [opened-abstract].
- The Diebold-Mariano (DM) test compares forecast accuracy through loss differentials. The Harvey-Leybourne-Newbold (1997) modification adds a finite-sample bias correction and Student-t (T-1 df) critical values. The t critical values are strictly justified only for independent, normally distributed loss differentials — [search results on HLN 1997, IJF 13(2): 281-291](https://ideas.repec.org:443/a/eee/intfor/v33y2017i4p833-847.html) [search-snippet].
- Bracher et al. mention DM but note it "does not have a widely accepted extension to account for dependencies" across multiple series — [Bracher et al. 2021, Sec. 2.3](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008618) [opened-full].
- With few clusters, cluster bootstrap and cluster-robust t inference perform poorly. Webb reports the 2-point (Rademacher) wild cluster bootstrap performs poorly with fewer than 11 clusters, because there are only 2^G distinct sign patterns, and proposes a 6-point weight distribution. With a fixed number of clusters the wild bootstrap is not a consistent estimator of the test statistic's distribution (Canay, Santos & Shaikh) — [Webb QED WP 1315](https://ageconsearch.umn.edu/record/274640/files/qed_wp_1315.pdf); [Canay, Santos & Shaikh](https://home.uchicago.edu/amshaikh/webfiles/wild.pdf) [search-snippet].
- With small n, the normal-approximation SE for paired predictive differences is unreliable, and a Bayesian bootstrap is suggested — [Vehtari et al., arXiv:1507.04544](https://ar5iv.labs.arxiv.org/html/1507.04544) [opened-full].

### Inferences (numbers computed here by hand from README values)
- **Unit and test.** The per-barrel mean score difference dᵢ (i = 1..10) is the right unit, because barrels are the independent replicates. DM is a time-series test for one long out-of-sample stream. Here there are 10 short, independent-ish streams, so DM is not the natural tool. The HLN-corrected DM on the 10 barrel means reduces to the 9-df t-test the project already uses. Say so in one line, to show reviewers the choice was deliberate.
- **Rank the three paired methods.**
  1. Exact **sign-flip permutation test** (all 2^10 = 1,024 sign patterns, smallest two-sided p = 2/1024 ≈ 0.002). Valid under H0 if each dᵢ is symmetric about 0. It needs no normality and is exact at n = 10, and it can be inverted into a confidence interval by shifting.
  2. **t-interval (9 df).** Standard and the primary already. Sensitive to one outlier barrel (T02/T11 in 3i; T06 in P0).
  3. **Percentile cluster bootstrap over 10 barrels** (P0's primary). It is known to undercover with few clusters, because the bootstrap distribution of a mean of 10 is too narrow. Keep it as descriptive only. Do not use it as a primary in new protocols.
  - Wilcoxon signed-rank and the sign test are fine as secondary checks. With n = 10 the sign test has very little power (it needs 9 of 10 or 10 of 10 to reach p < 0.05 two-sided).
- **Back-calculating the SD of the barrel differences** from the README intervals (t₀.₉₇₅,₉ = 2.262):
  - Study 3i, F1 − F4: half-width 1.67, so SD ≈ 1.67 × √10 / 2.262 ≈ 2.33. MDE at 80% power ≈ (2.262 + 0.883) × 2.33 / √10 ≈ 2.3 IS units, matching the README's "about 2.3". That is about 53% of F4's 4.36.
  - Study 3m, F5m − F4: mean 0.24, 95% CI [−1.10, 1.59], so SD ≈ 1.88. The 90% CI used for TOST (t₀.₉₅,₉ = 1.833): 0.24 ± 1.09, i.e. **[−0.85, 1.33]**. So equivalence can be declared only for a margin Δ ≥ 1.33 IS units, about 31% of 4.36. "Parity" with the conformal GP therefore means "not more than about 30% worse, and possibly 20% better". That should be the stated claim, and only if a margin of that size was justified in advance. It was not, so it is post hoc.
- **Barrels needed for an equivalence claim** (TOST, α = 0.05, power 0.9, true difference 0, SD 1.88; n ≈ (z₀.₉₅ + z₀.₉₀)² · SD² / Δ²):
  - Δ = 10% of 4.36 (0.44): about 155 barrels.
  - Δ = 20% (0.87): about 40 barrels.
  - Δ = 30% (1.31): about 18 barrels.
  So with 10 barrels, no equivalence margin tighter than about 30% is achievable. This is a data limitation, not fixable by statistics.
- **What to change in protocols.**
  - (a) Preregister an SESOI on the IS90 difference: a relative margin, for example 10% of the baseline's score, justified by what a postharvest user would care about, or explicitly "we cannot justify an SESOI".
  - (b) Report the 90% CI and the TOST result next to the 95% CI.
  - (c) Report the MDE at 80% power for each primary.
  - (d) Replace "no difference shown" with one of three labels: "better", "worse", "equivalent within ±Δ", or "inconclusive: CI spans ±Δ".
  - (e) Optionally, a Bayesian estimate: the posterior of the mean difference under a t-likelihood, with P(|d| < Δ). Same data, an easier-to-read statement.

### Concrete Python (scipy/numpy only; not run)
```python
import itertools, numpy as np
from scipy import stats

d = np.asarray(per_barrel_diff)          # 10 barrel means, forecaster A minus baseline
n = d.size

# 1. t-interval (9 df) and TOST with margin delta (prespecified)
m, se = d.mean(), d.std(ddof=1) / np.sqrt(n)
ci95 = m + np.array([-1, 1]) * stats.t.ppf(0.975, n - 1) * se
ci90 = m + np.array([-1, 1]) * stats.t.ppf(0.95,  n - 1) * se
p_lower = stats.ttest_1samp(d, -delta, alternative="greater").pvalue
p_upper = stats.ttest_1samp(d,  delta, alternative="less").pvalue
p_tost  = max(p_lower, p_upper)           # equivalent if p_tost < 0.05  <=>  ci90 inside (-delta, delta)

# 2. Exact sign-flip permutation test (2**10 = 1024 patterns)
signs = np.array(list(itertools.product([-1, 1], repeat=n)))
null  = (signs * d).mean(axis=1)
p_perm = np.mean(np.abs(null) >= abs(m) - 1e-12)
# CI by inversion: the set of shifts c for which the sign-flip test on (d - c) is not rejected at 0.05
grid = np.linspace(d.min(), d.max(), 2001)
keep = [c for c in grid
        if np.mean(np.abs((signs * (d - c)).mean(1)) >= abs((d - c).mean()) - 1e-12) > 0.05]
ci_perm = (min(keep), max(keep))

# 3. Minimum detectable effect, 80% power, two-sided 5%
sd = d.std(ddof=1)
mde = (stats.t.ppf(0.975, n - 1) + stats.t.ppf(0.80, n - 1)) * sd / np.sqrt(n)

# 4. Secondary checks
p_wilcoxon = stats.wilcoxon(d).pvalue                                  # exact for n = 10 without ties
p_sign = stats.binomtest(int((d < 0).sum()), n, 0.5).pvalue
```

### Gaps
- The full text of Lakens 2017 could not be opened (SAGE 403; PMC bot check). The 90%-CI rule and power formulas above are the standard TOST results, but they are **not** verified against that paper in this session. Lakens' TOSTER documentation or the full paper should be checked before citing specifics.
- Cameron & Miller 2015 (JHR, "A Practitioner's Guide to Cluster-Robust Inference") was fetched as an unreadable PDF; its recommendations are not used here.
- The HLN 1997 and Webb findings are from search snippets only.

---

## Q5. Multiplicity across many forecasters and about 15 studies

### Takeaway
Within a study, one preregistered primary comparison plus Holm over a declared secondary family is standard and adequate. Across about 15 studies, formal correction matters less than (a) one primary per study, fixed in advance, (b) reporting every study and every forecaster, which the project does, and (c) labelling everything after the first look at the barrel data as exploratory estimation, not confirmatory testing. The bigger risk is forking paths through repeated re-scoring of the same 10 barrels (P0 → 3i → 3m). That reuse should be stated as such, and the number of looks counted.

### Cited Findings
- Bracher et al. note that scores at longer horizons show larger variability and can dominate averages. Aggregation choices therefore change conclusions and should be fixed in advance — [Bracher et al. 2021, Sec. 2.3](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008618).
- Bosse et al. show that the choice of scale (natural vs log, offset) can change model rankings substantially — a further forking path to pin down in protocols — [Bosse et al. 2023](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011393).

### Inferences
- The same 10 barrels have now been scored in Study 3, P0, 3i and 3m. Each protocol is hashed, but each was written after the previous result was known. A reviewer will see this as sequential re-analysis of one data set. Fix: a single table counting "looks at the barrel outcomes" with dates and hashes. Also designate the last consistent comparison (3m, or its successor) as the one carrying the claim, with all earlier ones superseded rather than pooled.
- Within each study, five or six forecasters against one baseline is a family of four or five comparisons. Holm on the secondary family is fine (`statsmodels.stats.multitest.multipletests(p, method="holm")`). The primary stays uncorrected only if it was the single prespecified one.
- Because every result here is "inconclusive", multiplicity is not what threatens the claims. Over-reading "no difference" as "parity" is. The TOST/MDE fixes in Q4 matter more than the corrections.

### Gaps
- I opened no source specifically on multiplicity across studies or on forking paths (Gelman & Loken; Benjamini-Hochberg); sub-question 1 of the brief covers this. The recommendations above are inferences, not cited findings.

---

## Q6. Are the baselines (conformal GP, shared mechanistic refit, published parameters) the hardest reasonable ones?

### Takeaway
The conformal GP on (day, temperature, log supply) is a reasonably hard ML baseline, and the shared refit is the right "simple ODE fit". The published-parameter forecaster is not a valid baseline, because it is partly in-sample (calibrated on 8 of 10 barrels), and the project already notes this. Two cheaper, standard reference forecasters are missing and would anchor the scale: a temperature-matched mean-curve climatology, and a no-covariate (pooled) climatology. Persistence does not apply to LOGO, because nothing of the held-out barrel is observed.

### Cited Findings
- Forecast hubs evaluate all models with the same proper scores and compare them against reference forecasts. Bracher et al.'s case study compares models against a baseline at the same quantile levels and checks coverage directly (e.g. 80% PIs covering 88% and 100%) — [Bracher et al. 2021, Sec. 4.1](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008618).
- On the log scale, a baseline whose intervals include values near zero can be heavily penalised, so a baseline's ranking depends on the scale — [Bosse et al. 2023](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011393).

### Inferences
- **Missing reference forecaster 1: climatology / mean curve.** For a held-out barrel, use the pointwise mean (or median) of the log-efflux curves of the 9 training barrels **at the same temperature**, aligned on day, falling back to all 9 where a temperature has under 2 barrels. Give it the same LOGO-CV recalibrated intervals. The tomato branch already uses a "dev-only aligned mean-curve baseline" (commit c4f0d48), so this is a consistent addition. If the conformal GP does not beat climatology, then the GP-versus-mechanism comparison is between two forecasters that add little.
- **Missing reference forecaster 2: pooled climatology** (no covariates). This is the floor every forecaster must beat. It is cheap.
- **Optional harder ML baseline:** a GP whose kernel includes a temperature × time interaction or an Arrhenius-scaled time axis (day × exp(−Ea/R(1/T − 1/Tref)) with a fixed literature Ea). This makes the ML baseline as physically informed as the mechanistic one, without the ODE. Whether it counts as "hardest reasonable" is a judgement call. Preregister it as a secondary.
- **Published parameters:** move F6/F6m out of the baseline set into a "reference, partly in-sample" row. It is useful as a sanity check, not as a competitor.
- **Persistence and naive last-value:** not defined for LOGO forecasting of a whole new barrel. State this explicitly, so reviewers do not ask.

### Gaps
- I opened no forecasting-methodology paper that lists required benchmark forecasters for grouped growth-curve data (for example, Hyndman & Athanasopoulos on benchmark methods, or the CDC FluSight / Forecast Hub baseline definitions). The recommendations above are inferences from standard forecast-hub practice as described in Bracher et al. Searches not run because of the tool-call budget: "forecast hub baseline model definition", "benchmark forecasts climatology persistence growth curve".
- Conformalized quantile regression (Romano, Patterson & Candès 2019) would be another standard distribution-free baseline. It was not opened.

---

## Summary table for the report writer (all inferences from the findings above)

| Choice in project | Standard? | Adequate at n = 10 barrels? | Fix | Cost |
|---|---|---|---|---|
| IS90/IS50, CRPS, log score, PIT | Yes (Bracher 2021) | Partly: CRPS missing for conformal forecasters | Add 11-level WIS for all forecasters | Low, reuses fits |
| Score on log(efflux + 0.01) | Yes, preserves propriety (Bosse 2023) | Offset unjustified; ranks may change | Sensitivity a ∈ {0.001, 0.01, 0.1} and natural scale | Low |
| Reading-level Wilson coverage, 5-bin PIT | Common | No: readings clustered | Barrel-level / cluster-bootstrap coverage, per-barrel PIT | Low |
| Exact LOGO-CV | Yes (Vehtari; Roberts) | Yes for new-barrel prediction; folds overlap | Add leave-one-temperature-out; split T10/T11 | Medium |
| "Split / LOGO-CV conformal" | Jackknife-style, no guarantee (Barber) | Coverage variability about ±0.09; 95% impossible with guarantee | Rename; barrel-level jackknife+ / CV+; normalised scores | Low-medium |
| Paired t (9 df) primary | Yes | Yes, but low power (MDE ≈ 2.3 IS) | Keep; add exact sign-flip test | Low |
| Cluster percentile bootstrap (P0 primary) | Common | Weak with 10 clusters | Demote to descriptive | None |
| "No difference shown" | Common but uninformative (Lakens) | No | Prespecified SESOI, TOST with 90% CI, MDE, four-way label | Low |
| Holm within study | Yes | Yes | Add a "looks at data" ledger across studies | Low |
| Baselines: conformal GP, shared refit, published | GP and refit yes; published is in-sample | Missing climatology floor | Add temperature-matched mean curve and pooled climatology | Low |

**What cannot be fixed without more barrels.** Equivalence within any margin under about 30% of the baseline score. Conformal coverage guarantees at 95%. Conditional coverage tighter than about ±0.1. A temperature-stratified conformal guarantee.
