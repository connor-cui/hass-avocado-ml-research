# Widen the intervals before adding equations

The best-supported next step for the frozen Gwanpua (2018) Hass temperature factor is **not a new temperature equation. It is an honest "between-data-set" uncertainty term.** A second look at the six failures shows that two of them shrink a lot. **Heat (failure 1)** is mostly a mismatch of endpoints. At 30 °C the model's ratio of 0.66–0.68 agrees with Eaks 1978's mean ripening time (4 d vs 6 d at 20 °C, a ratio of 0.67). The "slow" 1.07–1.18 ratios in Erickson and Hopkirk measure whether *every* fruit ripened *properly*, which is a different question. **Cold storage (failure 2)** is mostly a confound. With its central parameters the model barely moves during the hold (climacteric fraction 0.240 → 0.241). The observed after-storage Q10 (2.19) sits close to the no-storage value (2.40). Only a 12.5% tail of the parameter draws ripens during the 28-day hold, and those draws inflate the intervals. What is still really wrong is smaller. The model is a little too flat on the cold side, and almost all of that gap sits at the three **15–16 °C points ripened after storage**. Temperature sensitivity also **really differs between data sets**, while the intervals do not allow for that. One cheap random-effects multiplier addresses both. It needs only numpy, has no sampler that can fail to converge, and uses a prior that must be fixed before scoring. The warm side (failure 5) and the fluctuating room (failure 6) need **data, not equations**: Hopkirk's unseen 1992 storage × ripening matrix, Cox 2004's 15/20/25 °C firmness series, and an hourly thermometer log. One honest limit applies to everything below. With three held-out data sets, no method can be *proven* better: an exact sign test cannot go below p = 0.125. Wins inside the current data are therefore reported as estimates with a consistent direction, and they become confirmatory only on untouched data.

All text in this report is AI-written (Claude). Every claim carries a source and a verification level. **[full]** means the full text was read. **[abstract]** means only the abstract, a landing page or a documentation page. **[snippet]** means only a search result: open it before citing it in a manuscript. **[local]** means a project file. Numbers marked "my arithmetic" were computed by hand from `points.csv` or the cited sources. They are post hoc, because every data set involved has already been seen.

## Six failures, six fixes, and only two need new equations

First, a few terms in plain words. A **ripening-time ratio** is days to ripe at temperature T divided by days to ripe at about 20 °C. **Q10** is how many times faster ripening goes for every 10 °C warmer. A **log error** of 0.10 means the model missed by about 10%. **Leave-one-data-set-out (LODO)** means fitting on every data set except one, predicting the one left out, and repeating. It is the only fair test available when no untouched data remain.

| Failure | What the evidence says it really is | Best-supported fix | New parameters | Fit on | Overfitting risk |
|---|---|---|---|---|---|
| 1. No heat suppression at ≥ 30 °C | Endpoint mismatch: the model matches the *mean* softening time; the data measure "all fruit ripe properly" | Declare the validity range as ≤ about 27 °C. Optionally test a per-process Sharpe–Schoolfield multiplier plus a fruit-to-fruit spread term | 0 (range); 1–2 for the optional test (T_h with E_h fixed; σ(T)) | Eaks 1978, Erickson 1964, Hopkirk 1994 (all seen) | High: three disagreeing data sets, and E_h is not estimable |
| 2. Under-reaction after cold storage | Mostly a confound between storage and temperature side, plus a "knife-edge" tail of draws that ripen in storage | Draw parameters jointly; replace the knife-edge with a stable slow-ageing term | 0 (joint draws); 2 (ageing rate and its Ea) | Eaks 1983 storage advances plus the Gwanpua calibration | Moderate: about 3 timing points for 2 parameters |
| 3. Cold side slightly too weak | Real but small. It is concentrated in the 15–16 °C points after storage; the Erickson no-storage cold points are about right | Random data-set sensitivity multiplier (with failure 4); a post-storage base-temperature rule as competitor | 0 structural; 1 for the competitor | Clean points, LODO | Low (multiplier); post hoc (competitor) |
| 4. Between-data-set variation missing from intervals | Real: implied Q10 spans about 1.8–3.1 on clean points | Hierarchical multiplier s_j with a fixed half-normal prior on its spread | 2 hyper-parameters with fixed priors | Clean points, LODO | Low; the spread's posterior will mostly echo its prior |
| 5. Warm side unresolved | All 3 clean warm points come after storage; no clean no-storage warm point exists | New data (Cox 2004; Hopkirk 1992) | 0 | — | — |
| 6. Fluctuating room temperature | Averaging the temperature hides the curvature of the rate curve | Feed the hourly temperature log through the ODE | 0 | Needs the logger trace | Low, but it is one in-sample point |

### Heat: the model matches mean ripening, and the data measure something else

The largest errors (log errors of 0.5–0.6 at 30–33 °C) look at first like missing heat suppression. The primary sources tell a more specific story. Eaks controlled fruit temperature by heating the inlet air. He reported Hass ripening times of **6, 5, 4 and 4 days at 20, 25, 30 and 35 °C**, with abnormal, "rubbery" ripening only at 40 °C. Eating quality was excellent from 20 to 30 °C. Ethylene at 30 °C was already about a third of the 20–25 °C rate, with only a trace at 35 °C, yet the respiratory climacteric kept rising to 35 °C ([Eaks 1978, JASHS 103:576](https://doi.org/10.21273/jashs.103.5.576) [full]). His 30 °C ratio, 4/6 = 0.67, sits right inside the factor's 0.66–0.68 ([points.csv](../model/hass_temperature_eval/results/points.csv) [local]).

So **the model does not fail on mean softening at 30 °C**. What it cannot produce is Eaks's flat step from 30 to 35 °C (an implied Q10 of 1). Erickson & Yamashita said the *average* pressure fell **faster** at 30 and 33 °C, but "the ripening was more irregular, and even after 10 days not every fruit in the samples was soft enough to eat" ([Erickson & Yamashita 1964, CAS Yearbook 48:92](http://www.avocadosource.com/CAS_Yearbooks/CAS_48_1964/CAS_1964_PG_92-95.pdf) [full]). Hopkirk et al. report that fruit "failed to ripen properly" at 30 °C ([Hopkirk et al. 1994, NZ J Crop Hortic Sci 22:305](https://doi.org/10.1080/01140671.1994.9513839) [abstract]). The project's observed ratios of 1.07–1.18 come from these **whole-sample or "ripened properly" endpoints**, which include fruit-to-fruit spread and damage.

Eaks also gave a method warning. With unheated air flow, a chamber set to 30 °C held fruit at 28 °C, and older high-temperature studies "may be in error". Whether Erickson or Hopkirk controlled flesh temperature was not established. The project's own addendum reaches the same reading: the honest response is a **declared validity range of about 27 °C or below** ([EVALUATION.md addendum](../model/hass_temperature_eval/EVALUATION.md) [local]).

If a heat term is tried anyway, the evidence points to one form and one placement. Across species, colour fails first, ethylene next, and softening and respiration last. Banana pulp still softens at 35 °C while the peel stays green ([Seymour et al. 1987](https://doi.org/10.1111/j.1744-7348.1987.tb03241.x) [abstract]). Short heat exposures in avocado delay cellulase, which then recovers ([Lurie et al. 1995, WAC III](https://www.avocadosource.com/WAC3/wac3_p344.pdf) [full]). That argues for **separate multipliers per process**: strong on ethylene synthesis, weak or none on the softening enzyme, and possibly some on hue. A single global brake is not supported.

The best-supported form is the **Sharpe–Schoolfield high-temperature multiplier**, 1/(1 + exp[(E_h/R)(1/T_h − 1/T)]). It reduces to the frozen Arrhenius terms well below T_h, so the 5–20 °C calibration is untouched. It has a reversible-enzyme reading, which matches Eaks's finding that 1–2 days at 40 °C did no lasting harm ([rTPC documentation](https://padpadpadpad.github.io/rTPC/reference/sharpeschoolhigh_1981.html) [abstract]). The largest comparison of thermal-response curves (83 models, 2,739 data sets) found **no consistently best model**. Its top models had 3–4 parameters, and it warned that optima need "numerous data points before and after the peak" ([Kontopoulos et al. 2024, Nat Commun](https://pmc.ncbi.nlm.nih.gov/articles/PMC11473535/) [abstract-level summary of full text]). Published Hass data give only about six temperatures above 25 °C, from three sources that disagree. Only **T_h with E_h fixed** is estimable. In the rTPC worked example, E_h's standard error was about as large as the estimate itself.

The real identifiability problem is the endpoint. A mean-rate T_h fitted to "all fruit ripe" data would land below 28 °C and then contradict Eaks. The preregistrable alternative models the endpoint as the time until the q-th quantile of a fruit population ripens, with a per-fruit lognormal rate spread σ(T) that grows above a threshold. The project has already seen a two-parameter inactivation term (Add-on T) fail and a warm-side cap refuted ([new-methods notes](../research_notes/Hass%20temperature%20model%20refinements/new_transfer_methods.md) [local]). The bar is therefore the hardest honest baseline, "**declare the model valid only to 27 °C**", with a kill rule: drop the term if T_h differs by more than about 5 °C between folds, or if the held-out error is not lower than that baseline.

### Cold storage: a bookkeeping confound plus a knife-edge in the draws

The evaluation's after-storage bias (implied Q10 1.87 vs 2.19 observed) first suggested that the model ripens too much during the 5–6 °C hold. A model-only diagnostic run after the research shows otherwise. **With central parameters the climacteric fraction moves from 0.240 to only 0.241** during either hold. Firmness drops from 64.3 to 62.9 N in 10 d at 6 °C, and to 59.4 N in 28 d at 5.5 °C. **No draw ripens during the 10-day hold, and 12.5% do during the 28-day hold** ([diag_hold.json](../model/hass_temperature_eval/results/diag_hold.json) [local]).

The bias is mostly a mix-up. The after-storage set contains the warm 25 °C ratios, where the model's implied Q10 is naturally lower (about 1.6), while every clean no-storage point is on the cold side. The observed after-storage Q10 (2.19) is close to the no-storage value (2.40) ([EVALUATION.md addendum](../model/hass_temperature_eval/EVALUATION.md) [local]). The literature predicts exactly this. Under the classic keeping-quality "additivity" rule, storage uses up part of the ripening budget but leaves the temperature ratio afterwards unchanged ([Tijskens 2004 thesis, ch. 13](https://edepot.wur.nl/121554) [full]). A 24-batch Chilean Hass study fitted **one** set of activation energies across 5 °C storage and 20 °C shelf life, carrying storage history as a state (active enzyme at transfer) rather than as a changed sensitivity ([Hernández et al., CI²MA preprint 2020-30](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf) [full]). Cold suppression of softening in imported Hass was also reversible ([Woltering & Paillart 2019, WFBR 1924](https://edepot.wur.nl/503785) [full]).

What is left is the **tail**, and hand arithmetic explains it. Early in the climacteric the gas loop grows at roughly "production gain minus diffusive loss". The model's gain carries Ea 59 kJ/mol and its loss carries Ea 19 kJ/mol. Near 5 °C the two nearly cancel: about 1.32 vs 1.20 per day at 5.5 °C, against 4.6 vs 1.8 at 20 °C. A 10% change in one parameter roughly doubles the net growth rate in storage but moves it only about 15% at 20 °C ([cold-storage notes](../research_notes/Hass%20temperature%20model%20refinements/cold_storage_history.md) [local]; arithmetic on `step_2/mechanism.py`, still to be confirmed by simulation). The diagnostic draws are **independent marginals** of Gwanpua's Table 2. They ignore the correlations that pin down "gain minus loss" at 20 °C, so they exaggerate the tail.

The best-supported storage changes therefore come in this order:
1. **Sample the parameters jointly** (no new parameters), then report the distribution of the storage-temperature growth rate.
2. **Replace the knife-edge with a stable slow-ageing term**, df/dt += k_age(T)(1 − f), fitted to Eaks 1983.

In Eaks 1983, two weeks at 5 °C advanced ripening by about 2 days of 20 °C development (relative rate about 0.14), and two weeks at 10 °C by about 6 days (about 0.43). The frozen 59 kJ/mol term gives 0.43 at 10 °C, matching Eaks, but 0.27 at 5 °C, twice Eaks's value ([Eaks 1983, HortScience 18:235](https://www.avocadosource.com/Journals/HortScience/HortSci_1983_18_PG_235-237.pdf) [prior full-text note]; my arithmetic). That implies a **cold-side break near 8–10 °C**, with a local Q10 of about 9 between 5 and 10 °C.

There is an honest wrinkle. The central model now makes *less* climacteric progress in storage than Eaks's 0.14, so a stable ageing term would *add* progress to the median and remove the tail. If a low-temperature switch-off of the gas loop is added as well, it must not reach 9–10 °C. Eaks's 10 °C advance already matches Arrhenius, and at Erickson's 9 °C point the model is already slightly too steep (3.51 vs 3.18 observed). Expect **little change in point accuracy**: when ripening after the hold is rate-scaled, hold progress cancels in the ratio. The gain is in the intervals, for example Nthai's upper ends, which currently sit at exactly 1.0. A chilling-capacity state is needed only for holds of four weeks or more at 5 °C or below, where Eaks saw low ethylene and rubbery softening. Add it only if residuals remain after 28-day holds.

### Cold side: the real gap sits at 15–16 °C after storage

Failure 3 survives the re-diagnosis, but its location matters. By my arithmetic from `points.csv`, the four clean Erickson no-storage cold points (9–18 °C) have a mean absolute log error of only 0.059. On average the model is slightly *too steep* there (mean signed error +0.02). The three clean after-storage points at 15–16 °C have a mean error of 0.13, and **all three are steeper than the model**: the observed ratios are 14% (Hopkirk 15 °C), 23% (Nthai early 16 °C) and 5% (Nthai mid 16 °C) above the prediction.

Eaks's cold break concerns development *below* 10 °C, so it cannot explain steepness at 15 °C. Two explanations remain.

**Data-set-specific sensitivity.** The Hopkirk and Nthai batches simply react more strongly. This is the postharvest-literature default. Hernández kept activation energies fixed across 24 batches while the batch-average starting enzyme varied about six-fold (3.4–19.3%) ([Hernández et al.](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf) [full]). Mango models likewise keep kinetics shared and put batch differences in the starting state ([Schouten et al. 2018, Front Plant Sci 9:1647](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2018.01647/full) [full]). In a multi-step model with fixed activation energies, a batch that starts more mature spends a different share of its time in each step, so its *apparent* whole-fruit Q10 shifts.

**A raised base temperature after chilling.** By my arithmetic, a degree-day rule fitted to each point implies a base temperature of about 8.0 °C for Hopkirk 15 °C, 9.4 °C for Nthai early and 6.1 °C for Nthai mid, against 2.6–5.8 °C for Erickson's no-storage points. No opened source documents a post-chilling base-temperature shift in avocado, so this is a phenomenological hypothesis that came from looking at these same points.

The first explanation is better supported, so its fix (next section) is primary and the second is a competitor.

### Between data sets: one random multiplier, priors set before scoring

The intervals cover only parameter uncertainty from one New Zealand batch, so coverage falls from 0.90 on clean points to 0.53 overall. No published study reports a between-batch standard deviation of Ea or Q10 for avocado. The textbook food-kinetics fix is a two-level model. Food-kinetics workflows separate a parameter's standard error ("estimation uncertainty") from the between-group SD ("real variation"), and use weakly informative half-Cauchy or half-normal priors checked by prior-predictive simulation ([van Boekel 2021, J Food Eng 306:110634](https://edepot.wur.nl/546115) [full]).

For this project the form is ln(observed ratio) = s_j × (mechanism's ln ratio) + noise. Here s_j is a **"sensitivity dial" for data set j**: 1 means the data set reacts exactly as the model predicts, and 0.8 means 20% less on the log scale. The dials are drawn from N(s0, τ²), and a new data set gets a *fresh* dial drawn from that distribution, never a fitted one.

With three training groups per fold, τ cannot be learned from data. REML or DerSimonian–Laird estimates often hit zero, and the frequentist prediction interval needs a t multiplier with 1 degree of freedom (6.31 for 90%). The meta-analysis answer for very few groups is a **weakly informative half-normal prior on τ, judged by the spread it implies for a new group**. In a worked example with four studies, the authors suggest HN(0.5) as slightly conservative ([Röver et al. 2021, Res Synth Methods 12:448](https://arxiv.org/abs/2007.08352v3) [full, part read]).

The recommended priors, frozen before scoring, are:
- s0 ~ N(1, 0.12), which keeps the mechanism in charge;
- τ ~ HN(0.25), with median 0.17 and 95% quantile 0.49, so a new data set's Q10 spans roughly 1.5–3.4 around the model's 2.26 and brackets the clean range of 1.8–3.1;
- σ ~ HN(0.10);
- sensitivity runs at HN(0.15), HN(0.5) and half-t4(0.2).

Because the model is linear in s, every s_j and s0 integrates out exactly. The only numerical work is a 2-D grid over (τ, σ): numpy-only, seconds, with **no sampler to fail to converge**. The earlier hierarchical ethylene model never converged. The ready-to-use recipe is in the [between-batch notes](../research_notes/Hass%20temperature%20model%20refinements/between_batch_sensitivity.md) [local].

The intervals widen where the mechanism's log ratio is large (cold side) and stay narrow near 20 °C, which fits how sensitivity variation multiplies. Expect the τ posterior to echo its prior. Report that, and report results under each prior. A mechanistic alternative puts the random effect on the starting maturity state (the partially pooled fclim0 already ranked first for ethylene in the earlier add-on report). It costs ODE runs per draw, so the multiplier comes first.

### Warm side and fluctuating room: wait for data and a thermometer log

The warm side cannot be resolved with current data, and the reason is structural: **all three clean warm points come after storage**, and Erickson's 24 and 27 °C points are flagged as a sampling artefact. The only no-storage warm ratio, Eaks's 25 °C value (5/6 = 0.83), is too coarse to help. With daily readings it could lie anywhere from about 0.7 to 1.0. Hopkirk also reported more disorders at 25 °C than at 20 °C ([Hopkirk et al. 1994](https://doi.org/10.1080/01140671.1994.9513839) [abstract]), so its flat 25 °C point may share the heat-endpoint problem. The fix is the untouched data below, especially Cox 2004's 15/20/25 °C firmness series.

For the fluctuating room (mean 18.7 °C ripened like constant 20 °C; the model predicted 1.10), a linear degree-day rule **cannot** help. Above its base, a fluctuating 18.7 °C accumulates exactly like a constant 18.7 °C. A curved rate does: when the rate curve bends upward, the average rate over a swinging temperature exceeds the rate at the average temperature (Jensen's inequality; [PMC11463682](https://pmc.ncbi.nlm.nih.gov/articles/PMC11463682) [snippet]).

The size can be checked by my arithmetic. With a temperature SD of 3 °C (roughly a ±4 °C day–night swing), the factor exp(½(Ea·σ/RT²)²) gives:
- **about 3%** extra rate for the 59 kJ/mol climacteric step;
- **about 18%** for the 136 kJ/mol softening-enzyme step.

That is the same size as the 10% gap, so the fix is simply to **feed the hourly logger trace through the ODE, which already integrates T(t)**. It adds no new parameters. The catches are that a trace must exist, and that this is one in-sample point from the training harvest. The real test is a stepped or fluctuating data set.

## Five new methods ranked by what four data sets can support

With Xavier as the calibration harvest, there are **three honest held-out groups**: Erickson, Hopkirk, and Nthai early + mid as one group. Only 0–1 free parameters per method are defensible. Flexible learners (GP, spline, mixture-of-experts) would mostly fit noise, and the project's GP correction and learned thermal-time warp have already failed.

| Rank | Method | Failure targeted | Free parameters | Fair test | Success / kill rule |
|---|---|---|---|---|---|
| 1 | **Hierarchical sensitivity multiplier** with new-group prediction | 4, 3 | 0 structural; τ, σ with fixed priors | 3-fold LODO on clean points. Baselines: frozen parameter-only intervals; complete pooling (one s, no τ). Score per point (coverage, interval score, CRPS) and per group (joint log predictive density) | Better interval score in at least 2 of 3 folds and held-out coverage nearer 90%; report every prior |
| 2 | **Post-storage base-temperature rule**: ratio = ((Tref − Tb_s)/(T − Tb_s))^p after a hold, with p = 1 primary and p = 2 secondary, fixed in advance | 3 (after storage) | 1 (Tb_s) | Two-fold transfer Hopkirk ↔ Nthai. Baselines: frozen factor, and a 1-parameter "Q10 refitted on the other storage set" so the gain is attributable to shape | Beat the factor in both folds by ≥ 0.02 log; label "post hoc" because the idea came from these points |
| 3 | **Equal-weight log-average** of the factor and a fold-refitted 1-parameter rule (Arrhenius or thermal time) | 3 | 0 | 3-fold LODO; component rules refitted inside each fold only | Non-inferiority to the factor (within 0.01); learned stacking weights only as a nested secondary arm |
| 4 | **Group-level (hierarchical) conformal intervals** | 4 | 0 | Nested LODO: calibrate on held-in groups only | Report honest 67–75% group intervals. The highest finite level is K/(K+1), so 0.75 with 3 groups; about 9 groups are needed for 90% |
| 5 | **Fruit-population quantile endpoint** with spread σ(T) rising above a threshold, plus per-process Sharpe–Schoolfield (E_h fixed) | 1 | 1–2 | LODO Eaks ↔ Erickson ↔ Hopkirk (all seen, so a robustness check only) | Must beat "valid only to 27 °C" on held-out sets; drop it if T_h differs by > 5 °C between folds |

The evidence behind these ranks is mixed in strength. Estimated combination weights add their own bias and variance, so "optimal" weights are not guaranteed to beat equal ones ([Claeskens et al. 2016, Int J Forecasting](https://econpapers.repec.org/RePEc:eee:intfor:v:32:y:2016:i:3:p:754-762) [abstract]). That is why rank 3 uses equal weights. Hierarchical conformal prediction does give valid coverage for a *new group*, but it puts weight 1/(K+1) on infinity. With 3 calibration groups the best finite level is therefore 75%, and the cheap "pooling" shortcut under-covers ([Lee, Barber & Willett, arXiv:2306.06342](https://arxiv.org/html/2306.06342v4) [full, about 55% read]). Rank 4 is thus mainly a coverage *check* on rank 1, and a reportable demonstration of how weak any group-level claim is with four data sets.

Group-disjoint splitting matters in Hass work specifically. On 426 fruit, observation-level splits gave an RMSE of 2.37 d against 3.12 d for specimen-disjoint cross-validation ([Mudau et al. 2026, arXiv:2610.09726](https://arxiv.org/abs/2610.09726) [abstract]). Two ideas were set aside. A monotone spline residual is a constrained version of the GP correction that already failed. A mixture-of-experts gated by storage history has at most one training data set per expert, and once cut to one parameter it is rank 2.

Every method shares one test design. The draft harness is [lodo.py](../model/hass_temperature_eval/lodo.py) [local]. Before any fold is scored, the following are written down and hashed:
- the clean flags;
- the folds;
- the choice of p;
- the parameter bounds;
- the priors;
- the primary metric: clean-point MAE on the log ratio, **macro-averaged per data set**, so that Erickson's points do not dominate;
- the success margin (0.02 log).

Points within a data set share a reference denominator, so a data set is never split. The duplicated Nthai row is removed before folds are made. Nthai late is reported separately. Any tuning happens in an inner leave-one-set-out only. Results are labelled "post hoc LODO", and p-values are not reported as evidence of superiority.

## Untouched data: Hopkirk's 1992 matrix is the decisive test

No new blind, open grade-A Hass series at 30 °C or above was found. The most valuable untouched source is the **unseen 1992 experiment in the same Hopkirk paper**. Fruit were held for 10 d at 6, 15, 20 or 25 °C, then ripened at 15, 18, 20 or 25 °C (4 × 22 fruit). It crosses storage history with ripening temperature, which is exactly what failures 2, 3 and 5 need. One caution: a search summary exposed a qualitative statement about 6 °C → 30 °C fruit, and it is unclear whether it describes 1991 (seen) or 1992. The 1992 days-to-ripe were not seen.

| Source | What it can test | Design (Methods only) | Blind status and access |
|---|---|---|---|
| [Hopkirk et al. 1994](https://doi.org/10.1080/01140671.1994.9513839), **1992 expt** | Storage × ripening temperature: failures 2, 3, 5 | 10 d at 6/15/20/25 °C, then ripened at 15/18/20/25 °C | Days-to-ripe unseen; open PDF listed on avocadosource; minor qualitative exposure |
| Hopkirk et al. 1994, **1990 expt** | Progress during the hold (storage fix) | 0/2/4/6/10 °C for 2–5 wk, then 20 °C (4 × 11 fruit) | Unseen |
| [Cox et al. 2004, PBT 31:287](https://doi.org/10.1016/j.postharvbio.2003.09.008) | Warm side, no storage (failure 5) | Softening during ripening at 15, 20, 25 °C | Firmness unseen; colour direction exposed; **closed, needs library access** |
| [Espinosa-Cruz et al. 2014](https://www.redalyc.org/pdf/610/61031767008.pdf) | 18 °C rate and 5 °C progress, same harvest | 18 ± 2 and 5 ± 1 °C, firmness (N) and hue every 3–4 d, 9 fruit per point, air control | Blind (Methods only), open, grade A− |
| [Westra & Paillart 2018, WUR 1858](https://edepot.wur.nl/563041) | Stepped temperature (failure 6) | 22 °C → 5 °C (3 d) → 18 °C, daily acoustic firmness, 4 × 80 fruit, loggers | Blind, open; imported fruit with unknown history |
| [Undurraga et al. 2007, WAC VI](https://www.avocadosource.com/WAC6/en/Extenso/4a-175.pdf) | Warm breaks during storage | 7 °C with 48/72 h breaks at 25 °C; ambient ripening | Blind, open, grade B |
| [Canessa thesis, PUCV](https://www.avocadosource.com/papers/Chile_Papers_A-Z/A-B-C/CanessaPietro0000.pdf) | Breaks and maturity: days to ripe | 7 °C for 20–30 d with 1–2 d breaks at 15 or 25 °C; 2 maturities | Blind, open, grade B; a snippet exposed one direction |
| Lemmer 2005; Lemmer & Kruger 2015; Arpaia 1993 ([screen list](../research_notes/Hass%20blind%20holdout%20screen/candidates.md) [local]) | Hold progress at one ripening temperature | 6–8 °C or 2–6 °C storage, then 20 °C or room temperature | Methods read earlier; Arpaia 1993 has a small leak |
| [J Food Eng 2026, variable-temperature Hass kinetics](https://doi.org/10.1016/j.jfoodeng.2026.113380); Woolf 1999; Pérez 2004; Acta Hort 911.65; UPM 05-041 (Arrhenius on Hass) | To be screened | Title only | Blind; mostly closed or bot-blocked |

Several sources are **no longer blind** and must not be used as holdouts:
- Eaks 1978's ripening times, now read;
- Woltering & Paillart 2019, whose §3.1 was read;
- Marques 2011 and Langat 2022, where a summary showed values;
- Yearsley 2002 and Arpaia 2018, where the direction was seen;
- Hernández 2021, whose parameters were read.

The search found **no Hass data with fluctuating temperatures that include 25 °C or more during ripening** ([untouched-data notes](../research_notes/Hass%20temperature%20model%20refinements/untouched_test_data.md) [local]).

## Order of work: cheap diagnostics, honest intervals, then untouched tests

| Step | Task | Why now | Cost |
|---|---|---|---|
| 0 | Hand-check the AI-digitised values; remove the duplicated Nthai row; confirm whether Erickson's values are lot means or "all fruit ripe" times, and whether Hopkirk's temperatures came from one lot; look for Xavier's room logger trace | Each answer changes the folds or the heat endpoint | A person, about 1–2 h |
| 1 | Write and hash the protocol (flags, folds, priors, p, bounds, margin, kill rules) | Nothing is scored before it | 1 h |
| 2 | Re-run the hold diagnostic with **joint** parameter draws; report the storage-temperature growth rate | It decides how much of the 12.5% tail is real | Minutes |
| 3 | **Hierarchical multiplier** (rank 1), plus conformal check (rank 4) | Gives honest intervals for every later comparison | Seconds per fold |
| 4 | Post-storage base-temperature rule (rank 2) and equal-weight average (rank 3) | Tests the cold-side residual with matched parameter counts | Seconds |
| 5 | Storage slow-ageing term fitted on Eaks 1983 plus the Gwanpua calibration, with the Erickson 9 °C and Eaks 10 °C guardrails | Repairs intervals after long holds | Hours (ODE fits) |
| 6 | Declare the ≤ 27 °C validity range; run the heat method (rank 5) only as a preregistered robustness check | Most likely outcome: "data-set-specific, not a general term" | Hours |
| 7 | Hourly-trace run for the fluctuating room, if a trace exists | Zero-parameter check of failure 6 | Minutes |
| 8 | **Freeze everything**, then open Hopkirk 1992 and 1990 Methods-to-results; then Espinosa-Cruz 2014 and Westra & Paillart 2018; then Cox 2004 if the library can supply it | The only confirmatory evidence possible | Days (digitising) |
| 9 | Chilling-capacity state, only if 28-day residuals remain | Lowest value per hour | Hours |

## Conclusion

The evaluation looked like six separate model failures. It is really one modest model limit (the cold side reacts a little too weakly after storage) sitting inside two larger facts about the data. The data sets differ more than one calibration batch can show, and "ripe" means different things in different papers. That changes what "improving the model" should mean here. The biggest gain in trustworthiness comes from **saying how far apart data sets can be** and **where the model stops applying (above about 27 °C)**, not from bending the Arrhenius curve to fit points that measure uniformity or damage. The heat and storage stories also teach a general lesson for the tomato branch. Before adding a term to fix a large residual, check whether the residual compares like with like: the same endpoint, the same temperature side, and the same parameter correlations.

The work is also bounded by arithmetic, not effort. With three honest held-out groups, the best possible exact sign test is p = 0.125, and the best finite conformal level is 75%. Any refinement scored inside today's data can only be reported as a consistent-direction estimate. The one route to a confirmatory claim is to freeze the refinements first and then open Hopkirk's 1992 matrix. That single unseen experiment crosses storage temperature with ripening temperature, so it is worth more than any further method search.
