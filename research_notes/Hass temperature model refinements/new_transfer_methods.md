# New modelling approaches for small cross-data-set transfer of Hass ripening-time ratios (sub-question 4)

AI-written research notes (Claude), 10 Dec 2026. Scope: methods NOT yet tried in the project for predicting
ripening-time ratios (days to ripe at T / days at 20-21 C) across temperatures and storage histories, using the
19 ratios from 4 data sets in `model/hass_temperature_eval/results/points.csv`. No project code was run. Descriptive
arithmetic below on `points.csv` was done by hand from the saved table and is **post hoc and in-sample** (every
data set has been seen).

Verification levels used: **[full]** = full text opened and read; **[abstract]** = abstract or landing page
opened; **[snippet]** = search-result snippet only, not opened (treat as unverified); **[local]** = project file.

Already tried and not re-proposed (from the brief and prior reports): frozen mechanism, Q10 = 2, Arrhenius fitted
on one harvest (FIT-T3), temperature-blind ML, learned thermal-time warp (failed), GP over (T, day), 2-parameter
inactivation term (failed), GP-learned correction (failed), warm-side cap (refuted), 50/50 forecast blend (on
ethylene forecasts), NPE/SBI, UDE, hierarchical Bayes on ethylene barrels (unconverged), and the partially pooled
biological-age latent fclim0 on ethylene barrels (A1 in `reports/Hass small ML addons and fixes.md`).

---

## Q1. Which candidates are worth testing, in what order?

### Takeaway
With 3 honest held-out data sets (Xavier is the calibration harvest) only 0-1-parameter rules are testable. Ranked:
(1) a post-storage thermal-time (base-temperature) rule as a 1-parameter "storage-history correction" to the
mechanism; (2) a plain thermal-time / power-law base-temperature rule for constant temperatures; (3) equal-weight
averaging of temperature rules (stacking only as a nested secondary); (4) group-level conformal intervals, useful
mainly to show that honest 90% group coverage is impossible with 4 groups; (5) monotone/isotonic temperature
response with a mechanism mean (low: overlaps the failed GP correction); (6) mixture-of-experts by storage history
(not feasible: at most 2 data sets per expert; collapse into rank 1).

### Cited Findings
- The evaluation's clean-point numbers to beat: factor MAE 0.099 (log), FIT-T3 0.117, Q10 = 2 0.160; after cold
  storage factor MAE 0.126 with bias +0.09 and implied Q10 1.87 vs observed 2.19; cold side implied Q10 2.26 vs
  2.62 — [EVALUATION.md](../../model/hass_temperature_eval/EVALUATION.md) [local].
- Storage-history structure of the 19 points: Xavier 2024 (10, 18.7 C; no hold) and Erickson 1964 (9-33 C; no hold)
  are constant-temperature sets; Hopkirk 1994 (15, 25, 30 C after 10 d at 6 C) and Nthai 2017 (16, 25 C after 28 d
  at 5.5 C; early/mid/late batches) are the after-storage sets —
  [points.csv](../../model/hass_temperature_eval/results/points.csv) [local].
- Observed vs model implied Q10 per clean point (from points.csv): Erickson 9/12/15/18 C: 2.62/2.71/2.18/1.81 vs
  factor 2.84/2.50/2.26/2.07; Hopkirk 15 C: 2.95 vs 2.26, 25 C: 1.14 vs 1.71; Nthai early 16 C: 3.10 vs 2.04,
  25 C: 1.40 vs 1.61; Nthai mid 16 C: 2.27 vs 2.04, 25 C: 2.11 vs 1.61 — [points.csv](../../model/hass_temperature_eval/results/points.csv) [local].
- Forecast-combination evidence: estimated combination weights add bias and variance, so "optimal" weights are not
  guaranteed to beat the equal-weight average — [Claeskens, Magnus, Vasnev & Wang 2016, Int J Forecasting
  32(3):754-762, doi:10.1016/j.ijforecast.2015.12.005](https://econpapers.repec.org/RePEc:eee:intfor:v:32:y:2016:i:3:p:754-762) [abstract].
- Group-level conformal coverage carries 1/(K1+1) slack terms in the number of calibration groups K1, and the
  "pooling CDFs" variant under-covers for small K — [Lee, Barber & Willett, arXiv:2306.06342 v4](https://arxiv.org/html/2306.06342v4) [full, first ~55% of text].
- Group/specimen-level splitting matters in Hass shelf-life work: on 426 Hass fruits, observation-level random
  splits gave RMSE 2.37 d vs 3.12 d for specimen-disjoint 5-fold CV (p < 0.001) — [Mudau, Nturambirwe & Nyirenda
  2026, arXiv:2610.09726](https://arxiv.org/abs/2610.09726) [abstract].

### Inferences
- The after-storage failure is concentrated at the **cool ripening temperatures (15-16 C)**: all three clean
  after-storage points there are steeper than the model (2.27-3.10 vs 2.04-2.26), while at 25 C two of three are
  flatter than the model. A steep-cold / flat-warm pattern is the signature of a rate that is linear (or a power)
  in (T - Tb) with a **raised base temperature** after chilling, not of a single Arrhenius Ea change. This is why a
  thermal-time form is ranked first, but specifically as a storage-history term.
- On the constant-temperature Erickson points the model already reproduces the declining implied Q10 with rising T
  (its multi-Ea structure does this), so a plain thermal-time rule is unlikely to beat the factor there (see Q3).
- Free-parameter budget: with LODO over 3 honest folds, each fold trains on 2-3 data sets (5-8 clean points).
  1 parameter is defensible, 2 is marginal, anything flexible (GP, spline, MoE) will mostly fit noise.
- Expected gains are small and mostly undetectable: with 3 folds a one-sided sign test cannot go below p = 0.125
  (4 folds: 0.0625), so any "win" must be pre-declared as a descriptive, consistent-direction result.

### Gaps
- No opened source reports a degree-day, stacking, conformal or MoE model for postharvest ripening time validated
  leave-one-data-set-out. Searches: "degree-day model fruit ripening base temperature postharvest shelf life";
  "thermal time model postharvest ripening fluctuating temperature validation fruit"; "\"degree days\" OR \"thermal
  time\" mango OR banana OR avocado postharvest ripening model storage temperature"; "conformal prediction shelf life
  food quality prediction intervals"; "Bayesian model averaging secondary model temperature predictive microbiology
  growth rate"; "avocado shelf life prediction machine learning storage temperature cold chain model 2023".

---

## Q2. Rank 1 — Mechanism + 1-parameter storage-history correction (post-storage base temperature / physiological-age accumulation)

### Takeaway
The best-targeted new method: keep the frozen factor for constant temperature, and after a cold hold replace (or
multiply) the ripening-phase temperature response by a thermal-time rule rate proportional to (T - Tb_s), with one
free parameter Tb_s learned from the OTHER storage data set. It directly targets failure 2 (and its steep-cold /
flat-warm shape), is testable Hopkirk <-> Nthai, and costs seconds in SciPy. Evidence is indirect (avocado cold
interruption; batch-specific initial states with shared kinetics), and the in-sample hint rests on 5 clean points.

### Cited Findings
- Hass/avocado: ripening speed depends on initial firmness at arrival and ripening temperature; firmer fruit took
  longer to ripen but softened faster per day; a model with those two inputs predicted ripening outcome better
  (model is proprietary); ripening can be interrupted at about 7 C and resumes on rewarming; heterogeneity within
  and between batches was very high — [Woltering & Paillart 2019, WFBR Report 1924, doi:10.18174/503785](https://edepot.wur.nl/503785) [full].
- Physiological-age / shared-kinetics transfer in a tropical climacteric fruit: mango softening model with Arrhenius
  rates (ref 22 C), shared kinetic constants per cultivar, initial firmness per fruit and final firmness + ethylene
  factor per batch; Keitt kinetics from Spanish/Brazilian batches transferred to a Puerto Rican batch with only
  initial parameters re-estimated; Kent pooled parameters had 2-3x larger SDs; Keitt E_fenz 169.9 kJ/mol —
  [Schouten et al. 2018, Front Plant Sci 9:1647, doi:10.3389/fpls.2018.01647](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2018.01647/full) [full].
- Thermal time as a storage-history integrator in postharvest citrus: grapefruit decay modelled with thermal time
  above 0 C and chilling injury with thermal time below 10 C (2-11 C storage); performance reported only as "good",
  no independent validation described — [Zhang et al. 2024, J Agric Food Res 16:101171, doi:10.1016/j.jafr.2024.101171](https://agris.fao.org/search/en/records/6759780fc7a957febdf7eb41) [abstract].
- Prior project reports already rank a per-barrel biological-age latent (fclim0) for ethylene barrels (A1) and cite
  the Tijskens biological-shift idea — [Hass small ML addons and fixes.md](../../reports/Hass%20small%20ML%20addons%20and%20fixes.md) [local].
- Evaluation mechanism: 13-23% of the model's Monte Carlo draws ripen fully during the hold, pinning Nthai interval
  ends at 1.0 — [EVALUATION.md](../../model/hass_temperature_eval/EVALUATION.md) [local].

### Inferences
- **Why the ratio target is special.** If ripening after removal is a pure rate-scaled process, the hold cancels in
  the ratio (both numerator and denominator fruit start from the same post-hold age). The hold then changes a ratio
  only through (a) saturation (fruit already ripe at removal: ratio forced to 1) or (b) a changed temperature
  response after chilling. A "physiological-age accumulation" fix that only slows in-hold progress therefore acts
  through (a): it repairs the 13-23% saturated draws (intervals) but may barely move the median. The +0.09 bias
  needs (b). Diagnostic before any fitting: report the in-hold age reached by the *median* parameter draw. If it is
  far from saturation, the age-only fix is predicted to give near-zero point gain.
- **Model form (1 parameter).** After a hold, ratio_pred(T) = (Tref - Tb_s)/(T - Tb_s) (degree-day, p = 1), or the
  square of that (Ratkowsky-type, p = 2) as a separate preregistered arm. Constant-temperature points keep the frozen
  factor. Hand arithmetic on clean points: Tb_s implied by Hopkirk 15 C is about 8.0 C, Nthai early 16 C about
  9.4 C, Nthai mid 16 C about 6.1 C, while Erickson's constant-temperature 9-18 C points imply about 2.6-5.8 C. The
  two storage sets agree on direction (raised base), which is the only encouraging sign; the 25 C points scatter
  widely (Hopkirk implies an almost flat response, which overlaps the heat-suppression failure).
- **Alternative 1-parameter forms to preregister** (pick one primary): a post-storage Ea multiplier (cannot make
  cold steeper AND warm flatter, so expected to fail at 25 C); an in-hold age multiplier m on the mechanism's storage
  rates (acts only via saturation). Physiological plausibility of a raised post-chilling base temperature was not
  found in opened sources; label it a phenomenological hypothesis.
- **Fair test.** Two-fold transfer: fit Tb_s on Hopkirk clean points (15, 25 C), predict Nthai early+mid; then
  reverse. Score with the same clean flags as EVALUATION.md, frozen before fitting. Baselines: the frozen factor
  (the hardest on these points: after-storage MAE 0.126 vs FIT-T3 0.146 and Q10 = 2 0.153), plus a
  1-parameter "refit Q10 on the other storage set" arm, so that the gain is attributable to the base-temperature
  shape and not merely to having one fitted parameter. Report the Nthai-late batch separately (flagged).
- **Leakage risks.** (i) The idea came from looking at these same points, so the result is post hoc by construction;
  confirmatory status needs an untouched after-storage data set (sub-question 5). (ii) Nthai early/mid share one
  21 C reference and protocol: treat them as one group, never split. (iii) Choosing p = 1 vs p = 2 after seeing
  results is selection; fix p before scoring or nest the choice inside each fold.
- **Expected gain.** If the transfer holds, the after-storage cool-side errors (log errors about 0.2-0.3 at 15-16 C
  for Hopkirk and Nthai early, from the implied-Q10 gaps) could fall substantially; warm-side 25 C errors may grow.
  Net after-storage MAE plausibly 0.126 -> about 0.09-0.12, i.e. small and with 2 folds undetectable statistically.
- **Python.** NumPy + `scipy.optimize.minimize_scalar` (bounded Tb_s < min T). Seconds. Interval: profile or
  bootstrap over the training set's points, then widened per Q5.

### Gaps
- No opened source measures whether chilling changes the base temperature or Q10 of subsequent avocado ripening;
  sub-question 1 covers that physiology. The Massey kiwifruit thesis on time-temperature softening with storage
  history could not be opened (connection refused), so its validation numbers are [snippet] only and not used.
- The Wageningen 2026 "recorded controlled-atmosphere chain conditions to model predictions" paper (Hass among
  keywords) returned HTTP 403; not used.
- Searches: "avocado ripening time temperature model physiological age cold storage prediction"; "Tijskens biological
  age time-temperature keeping quality fluctuating temperature validation fruit 2016"; "kiwifruit softening model
  time-temperature storage history cold storage prediction Postharvest Biology and Technology".

---

## Q3. Rank 2 — Thermal-time / power-law base-temperature rule for constant temperatures

### Takeaway
A rate proportional to (T - Tb)^p gives ratio = ((Tref - Tb)/(T - Tb))^p: one free parameter (Tb) per fixed p,
naturally steeper on the cold side and flatter on the warm side. It is a genuinely different competitor to the
Arrhenius family, cheap and fold-honest, but on the clean constant-temperature points it is unlikely to beat the
factor (the factor already shows a declining implied Q10). Its main value is as a hard 1-parameter baseline and as
the building block of Rank 1. It cannot represent heat suppression or chilling injury without extra cardinal
temperatures (sub-question 2).

### Cited Findings
- Thermal time / degree-day logic in postharvest storage: grapefruit decay and chilling injury modelled as linear in
  thermal time above 0 C or below 10 C — [Zhang et al. 2024, doi:10.1016/j.jafr.2024.101171](https://agris.fao.org/search/en/records/6759780fc7a957febdf7eb41) [abstract].
- Degree-day models assume a rate linear in temperature above a threshold, and linearising a nonlinear development
  response is a known limitation — [PMC6023285](https://pmc.ncbi.nlm.nih.gov/articles/PMC6023285) and
  [PMC3973433](https://pmc.ncbi.nlm.nih.gov/articles/PMC3973433) [snippet].
- Base temperatures in fruit thermal-time work are crop- and study-specific (apple 10 C called arbitrary; pear 0 C
  best) — [search results, Kronenberg 1988 / Agriculture 2022](https://library.wur.nl/ojs/index.php/njas/article/download/16694/16108/17815) [snippet].
- Under fluctuating temperature, rate summation over a nonlinear rate curve differs from the rate at the mean
  temperature (Jensen's inequality); the sign follows the curvature, and constant-temperature fits may not predict
  fluctuating development — [PMC11463682](https://pmc.ncbi.nlm.nih.gov/articles/PMC11463682); [Worner 1992, Environ
  Entomol 21(4):689](https://academic.oup.com/ee/article/21/4/689/417091) [snippet].
- Erickson clean points: observed implied Q10 2.62/2.71/2.18/1.81 at 9/12/15/18 C vs factor 2.84/2.50/2.26/2.07 —
  [points.csv](../../model/hass_temperature_eval/results/points.csv) [local].

### Inferences
- Hand arithmetic: with Tb = 4 C and p = 1, implied Q10 vs 21 C is about 2.77/2.31/2.07/1.91 at 9/12/15/18 C; with
  Tb = 5 C about 3.17/2.50/2.19/2.00. Neither is clearly closer to Erickson's 2.62/2.71/2.18/1.81 than the factor is.
  Expected constant-temperature gain is about zero; the rule's value is as a transparent competitor.
- Cold-side failure 3 (implied Q10 2.26 vs 2.62) could be reduced a little, because the rule steepens near Tb.
- **Fluctuating room temperature (failure 6) is NOT fixed by a linear degree-day rule**: if T stays above Tb,
  accumulation at a fluctuating mean of 18.7 C equals that at constant 18.7 C, giving the same "slower than 20 C"
  prediction (about 1.09-1.10 for Tb = 4-5 C) that the factor makes (1.10). Rate summation over a convex
  (Arrhenius-like) curve would push predictions in the right direction; that needs the hourly temperature trace.
- **Free parameters:** 1 (Tb) for fixed p; 2 if p is fitted (not recommended at this n). 0 if Tb is fixed a priori
  from literature, but no avocado base temperature was found in opened sources.
- **Fair test:** LODO over Erickson, Hopkirk, Nthai (each fold fits Tb on the other two plus Xavier's 10 C point,
  which is NOT held out because it is the factor's calibration harvest). Compare to FIT-T3 refitted the same way per
  fold (1-parameter Arrhenius), so parameter count is matched. Constrain Tb below the coldest training temperature
  (and below storage temperatures if storage sets are pooled). Primary score: clean-point MAE, macro-averaged per
  data set so Erickson's 4-6 clean points do not dominate.
- **Python:** NumPy/SciPy, seconds.

### Gaps
- No Hass or avocado base temperature for postharvest ripening was found in an opened source (searches as in Q1).
- No opened postharvest study compares degree-day vs Arrhenius ripening-time prediction on held-out data sets.

---

## Q4. Rank 3 — Averaging / stacking of temperature rules (factor, FIT-T3, Q10, thermal time)

### Takeaway
An equal-weight average (on the log-ratio scale) of the frozen factor and a fold-refitted 1-parameter rule is a
0-parameter, low-risk addition that may help where rules disagree (cold side: FIT-T3 0.078 vs factor 0.090).
Learned stacking weights, or hierarchical stacking with weights depending on storage history (a soft
mixture-of-experts), are principled but will be dominated by weight-estimation error with 3-4 groups; test them
only as nested secondary arms.

### Cited Findings
- Estimated "optimal" combination weights are random, which biases the combination and inflates its variance, so it
  is not guaranteed to beat equal weights — [Claeskens et al. 2016, doi:10.1016/j.ijforecast.2015.12.005](https://econpapers.repec.org/RePEc:eee:intfor:v:32:y:2016:i:3:p:754-762) [abstract].
- Bayesian hierarchical stacking lets weights vary with inputs and partially pools them; stacking is most useful
  when model performance is heterogeneous across inputs — [Yao, Pirš, Vehtari & Gelman 2021, Bayesian Analysis,
  doi:10.1214/21-BA1287, arXiv:2101.08954](https://arxiv.org/abs/2101.08954) [abstract].
- The project's prior report already records the combination puzzle and quantile averaging for ethylene forecasts
  (A3, 50/50 blend) — [Hass small ML addons and fixes.md](../../reports/Hass%20small%20ML%20addons%20and%20fixes.md) [local].
- Clean-point MAE by subset: cold side factor 0.090 vs FIT-T3 0.078; warm side factor 0.121 vs FIT-T3 0.209; no
  storage 0.059 vs 0.074; after storage 0.126 vs 0.146 — [EVALUATION.md](../../model/hass_temperature_eval/EVALUATION.md) [local].

### Inferences
- Because the factor wins on the warm side and loses slightly on the cold side, a 50/50 log-average would likely
  land between them in each subset; on absolute error the average can beat both only where they err in opposite
  directions. Check the sign of per-point errors before scoring (they are in points.csv) and preregister the result
  as non-inferiority to the factor, not superiority.
- Status: the 50/50 blend was tried for ethylene time-course forecasts, not for ripening-time ratios; this is a new
  target, but the user should decide whether it counts as "already tried".
- **Free parameters:** 0 (equal weights); M-1 for M rules with learned weights; more for hierarchical stacking.
- **Fair test:** outer LODO (3 honest folds); inside each fold, component rules refitted on training sets only;
  learned weights only via an inner leave-one-set-out on the 2 remaining sets (so weights come from 2 inner
  predictions per rule — this is the weight-estimation error Claeskens describes). Never compute weights from
  out-of-fold errors that include the held-out set. Combine on log scale; average interval quantiles for intervals.
- **Expected gain:** clean-set MAE change within about +/-0.01 of the factor; useful mainly as robustness
  insurance. Mixture-of-experts gated by storage history (rank 6) is the hard-gated limit of this idea and is not
  feasible: each expert would be trained on 1-2 data sets.
- **Python:** NumPy for equal weights; `scipy.optimize` on the simplex for stacking; Pyro only if hierarchical
  stacking is attempted (not recommended at this n).

### Gaps
- No opened postharvest or food-kinetics study applies stacking or Bayesian model averaging to temperature rules
  (search: "Bayesian model averaging secondary model temperature predictive microbiology growth rate" returned only
  single-model or model-selection work).

---

## Q5. Rank 4 — Conformal intervals calibrated leave-one-group-out (between-data-set error)

### Takeaway
Group-level conformal prediction (hierarchical conformal / group jackknife+) is the right theory for "intervals that
include between-data-set error", but with 3-4 calibration groups it cannot give a finite 90% interval with a
guarantee: the highest attainable finite level is K1/(K1+1) = 0.75 (3 groups) or 0.80 (4). Use it to report honest
75-80% group intervals and as a coverage check on a random-effects (between-set variance) interval from
sub-question 3, not as the main 90% interval.

### Cited Findings
- Hierarchical conformal prediction (HCP) predicts for a NEW, unseen group; with K1 calibration groups it gives
  marginal coverage >= 1 - alpha, with an upper bound 1 - alpha + 2/(K1+1) under distinct scores; the construction
  places weight 1/(K1+1) on +infinity; the "pooling CDFs" shortcut under-covers for small K; Dunn et al.'s repeated
  subsampling has only a 1 - 2alpha guarantee — [Lee, Barber & Willett, arXiv:2306.06342 v4](https://arxiv.org/html/2306.06342v4) [full, first ~55% read; jackknife+ appendix not read].
- Jackknife+ gives distribution-free coverage for any symmetric algorithm under exchangeability, and extends to
  K-fold CV+ — [Barber, Candès, Ramdas & Tibshirani, arXiv:1905.02928](https://arxiv.org/abs/1905.02928) [abstract].
- The current factor intervals reach 0.90 coverage on clean points but 0.53 on all points; implied Q10 per data set
  ranges about 1.2-3.1 — [EVALUATION.md](../../model/hass_temperature_eval/EVALUATION.md) [local].
- Splitting by observation instead of by specimen/group gave optimistic error (2.37 vs 3.12 d RMSE) in Hass RSL work —
  [Mudau et al. 2026, arXiv:2610.09726](https://arxiv.org/abs/2610.09726) [abstract].

### Inferences
- Arithmetic from the HCP construction: the (1 - alpha) weighted quantile is finite only if 1 - alpha <= K1/(K1+1).
  For the frozen factor (not refitted), Erickson, Hopkirk and Nthai are calibration groups (K1 = 3, max 0.75); adding
  Xavier (in-sample for the factor) would be leakage. Roughly 9 groups are needed for a finite 90% interval.
- Workable recipe: nonconformity score per group = max (or mean) |log error| over that group's clean points (how
  HCP itself handles unequal group sizes should be checked in Lee et al. before coding); interval = factor median +/- the conformal quantile at level
  0.75. Validity is marginal over groups, not per temperature.
- For 90% intervals, the defensible route is parametric: add a between-data-set variance tau^2 on log Q10 (or on Tb)
  estimated leave-one-group-out (sub-question 3), then use the 75% HCP interval and the LODO empirical coverage as a
  check. Label any 90% "conformal" interval at this K as heuristic.
- **Free parameters:** 0 (the quantile) beyond the base model. **Fair test:** nested — the base model must not see the
  calibration group's data, and the evaluated group must be excluded from the calibration scores (full LODO: 3
  folds, each calibrating on 2 groups, so max finite level 2/3). This shows how weak any group-level coverage claim is
  with 4 data sets — itself a reportable result.
- **Expected gain:** honest (wider) intervals; zero point-accuracy gain. **Python:** NumPy, seconds; MAPIE's group
  splitters are optional, not needed.

### Gaps
- No opened source applies conformal prediction to food shelf life or ripening time (search "conformal prediction
  shelf life food quality prediction intervals").
- The exact group-jackknife+ guarantee in Lee et al.'s appendix was not read (text truncated).

---

## Q6. Ranks 5-6 — Monotone / isotonic temperature response with mechanism mean; mixture-of-experts by storage history

### Takeaway
Both are poorly matched to 4 data sets. A monotone (shape-constrained) residual on the log ratio vs T is a
constrained version of the GP-learned correction that already failed and cannot extrapolate or represent heat
suppression; isotonic regression without a mechanism mean has no transfer to unseen temperatures. Mixture-of-experts
gated by storage history has at most two data sets per expert and becomes Rank 1 once reduced to one parameter.

### Cited Findings
- Monotonicity can be imposed on a GP via virtual derivative observations with an expectation-propagation
  approximation (implemented in GPstuff, MATLAB) — [Riihimäki & Vehtari 2010, AISTATS, PMLR v9:645-652](https://proceedings.mlr.press/v9/riihimaki10a.html) [snippet].
- The GP-learned correction on this project failed; a GP residual correction is confounded with parameters unless
  its prior is realistic — [Hass small ML addons and fixes.md](../../reports/Hass%20small%20ML%20addons%20and%20fixes.md) [local; cites Brynjarsdóttir & O'Hagan 2014].
- Kent mango kinetics pooled across three origins had SDs 2-3x those of Keitt, showing how pooling heterogeneous
  sources inflates uncertainty — [Schouten et al. 2018](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2018.01647/full) [full].

### Inferences
- **Monotone spline/isotonic with mechanism mean.** Form: log r(T) = factor(T) + g(T), g monotone on 9-25 C (heat
  points excluded). Free parameters: effectively one per distinct training temperature (about 6-8), which is more
  than one per point after LODO. Fair test as Q3; expected gain near zero or negative; feasible with
  `sklearn.isotonic.IsotonicRegression` on residuals, or a monotone B-spline via `scipy.optimize` with
  non-negative coefficient differences. Pyro/sklearn have no ready monotone GP; GPstuff is MATLAB. Keep only as a
  diagnostic of where residuals sit.
- **Mixture-of-experts.** Gate = storage yes/no (known covariate, so no learned gate). Experts = factor for
  no-storage, a fitted rule for after-storage. Under LODO the after-storage expert is trained on one data set. This is
  exactly Rank 1 with more parameters; drop it as a separate method.

### Gaps
- No opened postharvest application of monotone GPs, isotonic regression or MoE (searches as in Q1).

---

## Q7. Shared fair-test design for all candidates (leave-one-data-set-out, leakage control)

### Takeaway
Use 3 honest outer folds (Erickson, Hopkirk, Nthai early+mid as one group), keep Xavier as training-only, freeze
the clean flags and every model form before scoring, match parameter counts against a refitted Arrhenius/Q10 arm,
macro-average per data set, and report results as post hoc and descriptive. Confirmatory claims need an untouched
data set (sub-question 5).

### Cited Findings
- Evaluation is descriptive and post hoc; no untouched data remain; refinements must be tested leave-one-data-set-out
  — [EVALUATION.md](../../model/hass_temperature_eval/EVALUATION.md) [local] and
  [hass_refinement_research_brief.md](../../docs/hass_refinement_research_brief.md) [local].
- Group-disjoint evaluation gives materially higher (more honest) error than observation-level splits in Hass shelf
  life — [Mudau et al. 2026, arXiv:2610.09726](https://arxiv.org/abs/2610.09726) [abstract].
- With few groups, coverage guarantees degrade at rate 1/(K1+1) — [Lee, Barber & Willett, arXiv:2306.06342](https://arxiv.org/html/2306.06342v4) [full, partial].

### Inferences
- **Groups.** Xavier = calibration harvest (in-sample for the factor and FIT-T3): train-only, never scored as
  held-out. Erickson, Hopkirk, Nthai = outer folds. Nthai early and mid share one reference and protocol: one group.
  Nthai late (flagged) and all flagged points: report separately, never used to fit.
- **Leakage controls.** (1) Ratios share a within-set reference denominator, so points within a set are correlated:
  never split within a set. (2) Flags, p (1 or 2), Tb bounds, primary metric and success margin written and hashed
  before any fold is scored. (3) Any tuning (p, weights, tau^2) inside an inner leave-one-set-out only. (4) Dedupe the
  Nthai duplicated row before fold assignment. (5) Interval calibration groups must exclude the scored group.
  (6) Because the ideas in Q2 came from inspecting these points, label results "post hoc LODO".
- **Baselines (hardest first).** Frozen factor; FIT-T3 refitted per fold (1 parameter, matches candidate count);
  Q10 = 2; temperature-blind. Rank 1 additionally against "Q10 refitted on the other storage set".
- **Metrics.** Primary: clean-point MAE on log ratio, macro-averaged over held-out sets. Secondary: signed bias,
  implied-Q10 error by side, interval coverage at the 75% level (HCP-feasible) and interval score.
- **Decision rule.** "Better" only if the candidate beats the factor in every held-out fold by a preregistered margin
  (for example 0.02 log units); otherwise "inconclusive". Exact sign tests cannot reach p < 0.1 with 3 folds, so do
  not report p-values as evidence of superiority; cluster bootstraps over-reject with few clusters (as noted in prior
  report A3).
- **Compute.** Every candidate here is NumPy/SciPy and runs in seconds on the CPU laptop; Pyro is unnecessary.

### Gaps
- Whether Hopkirk's three ripening temperatures came from one fruit lot (so that its 15 and 25 C points are truly one
  group) was not checked in the source; confirm before fixing folds.
- Fluctuating-temperature handling (failure 6) needs the hourly temperature trace of Xavier's room; none of the
  ratio-level methods above can be tested on it without that trace.
