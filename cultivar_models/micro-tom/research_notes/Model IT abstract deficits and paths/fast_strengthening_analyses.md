# Fast analyses that could strengthen the Micro-Tom abstract (development data only)

AI-written (Claude), 2026-12-13. Research notes for the Model-IT abstract (due 15 Dec 2026). Inputs: the repair report (`results/phase7_repair_research.md`), the diagnostics summary (`results/phase7_diagnostics_summary_dev.md`) and a web literature search. No test-cluster material was read; nothing here proposes touching the hash-locked test series. Points marked **(derived)** are my reasoning on the project's numbers, not published findings. Labels used: **declared variant** (in the frozen protocol), **post hoc reported-only** (a new metric on existing forecasts that never decides the verdict), **exploratory** (a new model or rule, labelled E, never replaces the primary package).

## Q1. Would probabilistic scores (CRPS, log score, interval score) tell a different story when a forecast is mistimed, and is this a recognised fair way to compare mechanistic and statistical forecasts?

### Takeaway
Yes, CRPS / weighted interval score (WIS) is the recognised standard for comparing different model families on full predictive distributions, and log-scale CRPS is published practice. It can change rankings, but it will not rescue a sharp, mistimed, overconfident forecast: CRPS still pays for timing errors, and the model's 0.76 coverage at 90% would be penalised unless its intervals include the onset spread. Its value for the abstract is a second, distribution-aware view of the same comparison, applied identically to the model, SITAR and the flat curve.

### Cited Findings
- CRPS is strictly proper for distributions with a finite first moment and can be written as E|X − y| − ½E|X − X′|, a generalisation of absolute error (it equals absolute error for a point forecast) — [Gneiting & Raftery 2007](https://apps.dtic.mil/sti/pdfs/ADA454828.pdf); [scoringRules paper](https://arxiv.org/pdf/1709.04743v1.pdf)
- Interval score for a central (1−α) interval: (u − l) + (2/α)(l − y)·1(y < l) + (2/α)(y − u)·1(y > u). WIS combines the median's absolute error (weight ½) with K interval scores weighted α_k/2, divided by K + ½. It is proper for any such weights and approximates CRPS; in FluSight data "agreement between the WIS and CRPS is almost perfect" — [Bracher et al. 2021, PLOS Comput Biol](https://pmc.ncbi.nlm.nih.gov/articles/PMC7880475/)
- The log score "cannot be evaluated based on quantiles alone", goes to −∞ when a forecast gives zero probability to the outcome, is "a local score which ignores distance" and has "low robustness". Too-sharp, light-tailed models were "sanctioned severely by the logarithmic score, but much less so by the other scores" — [Bracher et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7880475/)
- Same paper: the mechanistic FluOutlook models ranked very differently under different scores; it offers no specific guidance on mechanistic vs statistical fairness beyond using proper scores, aggregating by sums/means and stratifying by horizon — [Bracher et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7880475/)
- Scoring log-transformed values with CRPS/WIS gives "a probabilistic version of a relative error", reflects how well growth rates are predicted, and changed model rankings in the European COVID-19 Forecast Hub; the authors recommend including transformed-scale evaluation — [Bosse et al. 2023, PLOS Comput Biol](https://pmc.ncbi.nlm.nih.gov/articles/PMC10495027)
- RMSE and CRPS "suffer heavily from the double penalty problem" for displaced features (precipitation) — [WeatherBench Probability](https://arxiv.org/pdf/2205.00865). Timing errors cause a double penalty (a miss plus a false alarm), and forecasts should carry a measure of their own timing uncertainty — [Owens 2018, Space Weather](https://centaur.reading.ac.uk/80649/8/Owens-2018-Space_Weather.pdf)
- A head-to-head of renewal-equation (mechanistic) and statistical time-series probabilistic COVID-19 forecasts found statistical models at least as accurate on average; domain knowledge did not improve short-term forecasts — [Banholzer et al. 2023 (arXiv)](https://arxiv.org/abs/2305.00933)

### Inferences
- **(derived)** CRPS penalises a mistimed peak too (it is a distributional absolute error), so a flat curve with sensible spread can still win. Where CRPS can differ from the shape RMSE is that a forecast whose predictive band spans the plausible onset days loses less than a sharp point curve. The model's current bands under-cover (0.76 at 90%, PIT pile-up at the top), so with its current intervals it is likely to do no better and maybe worse under CRPS. Q3's onset-integrated intervals are the change that could move the CRPS result.
- **(derived)** Fairness needs symmetry. SITAR and the flat curve need predictive distributions built the same way: the same residual-SD estimate from training folds, and the same onset spread (SITAR's tempo random-effect SD from the training labs). Otherwise CRPS compares error models, not forecasts. The repair report already flags the offset-c asymmetry.
- **(derived)** The shape score is centred per series because units are unresolved. A centred CRPS can be done by centring each predictive sample on the scored points before scoring (sample-wise centring). That is my construction, not a published score, and must be labelled as such. The log score is a poor primary choice here: it is non-robust and punishes the overconfident model hardest (Bracher). Report it at most as a footnote.
- Label: **post hoc reported-only**. Cost: low (hours) if predictive samples (bootstrap draws) are saved per fold; no refits.

### Gaps
- I found no paper that applies CRPS to climacteric ethylene or postharvest forecasts, and none that formally analyses CRPS under pure time shifts of a peaked curve.
- I found no published "centred CRPS" for level-free shape comparison.

## Q2. Timing-robust skill (DTW, shift-tolerant scores, skill after onset alignment) and "warm start" / value of one day-0 measurement

### Takeaway
Separating timing error from amplitude/form error is established practice in hydrology and space-weather verification, and DTW is an accepted complementary tool. The project's addendum 2 (form after best shift) is already this kind of analysis; formalising it as peak-time error plus form score plus a DTW cost would be cheap and defensible as post hoc descriptive. "Warm start" accuracy rising with early data is documented in epidemic forecasting, but the project's own declared warm task (first 2 points) did not help (1.08 vs 0.97 cold), and that negative result must be reported.

### Cited Findings
- Timing and amplitude errors should be distinguished in model evaluation; a forecast can match a peak's magnitude but miss its timing, making RMSE or Nash–Sutcliffe look misleadingly poor — [Liu et al. 2010, J. Hydrology (NWS)](https://www.weather.gov/media/owp/oh/hrl/docs/Liu_et_al_JH_Nov2010.pdf)
- Peak Time Error (matched observed vs simulated peaks) is a common hydrological metric; the Series Distance of Ehret & Zehe was proposed as a more holistic alternative that matches visual evaluation — [HESS 2021](https://hess.copernicus.org/articles/25/2599/2021/hess-25-2599-2021.xml); [Ehret & Zehe, KIT](https://publikationen.bibliothek.kit.edu/1000025159/8154695)
- DTW was used to trace flood waves and compute peak time lags in discharge data — [HESS 22, 5599 (2018)](https://hess.copernicus.org/articles/22/5599/2018/hess-22-5599-2018.html); proposed as a complementary forecast-evaluation tool that quantifies time and amplitude differences between matched points (solar wind) — [arXiv 2109.07873](https://arxiv.org/pdf/2109.07873v2)
- Neighbourhood (tolerance) methods prevent the double penalty below the neighbourhood scale; a 2024 EMS abstract decomposes MSE into a double-penalty term and a transport-based mean location error — [Lledó et al., EMS 2024](https://meetingorganizer.copernicus.org/EMS2024/EMS2024-50.html)
- Short-term forecasts of the 2001 UK foot-and-mouth epidemic improved as phenomenological models were calibrated on a longer stretch of the growth phase — [PMC6132414](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6132414/). Bayesian methods (especially with priors) gave better accuracy early in the epidemic, pre-peak — [MBE 2022 / PubMed 35135241](https://www.pubmed.gov/35135241/)
- Postharvest: a colour distribution measured at the start predicted later batch colour with R²-adj = 0.96 — [Hertog et al. 2004](https://lirias.kuleuven.be/1090377) (abstract; already cited in the repair report)

### Inferences
- **(derived)** Recommended post hoc decomposition per held-out series, for model and SITAR alike: (a) signed peak-day error, (b) form score after the best bounded shift (already computed at ±6 and ±10 d), (c) DTW distance with a Sakoe-Chiba band of the same width. Report all three. Do not present aligned scores as forecast skill, because the shift is tuned on the scored points (the diagnostics summary already notes this optimism).
- **(derived)** A cleaner, non-optimistic version is "oracle onset": give both forecasts the true observed peak day (or the true f0 from a direct fit) and score form. That is an upper bound on what better onset information could buy, so it answers "how much of the loss would an onset measurement remove?" without tuning on scored errors beyond one number per series.
- **(derived)** A value-of-information curve is a quick exploratory analysis: update only f0 (and SITAR's tempo) from the first k = 0, 1, 2, 3 observed points, with shared parameters frozen from the fold fit, then plot skill vs k for both methods. Cost is low (no refit of shared parameters; seconds per series). The declared warm task (k = 2) result is already negative for the model, so the honest framing is "where, if anywhere, does early information pay off", not a claim of benefit. Early points are pre-climacteric and low-signal, which may be why k = 2 did not help **(derived)**.
- I found no postharvest paper that frames this as "value of information" or "minimum information"; the closest framings are epidemic growth-phase length studies and data-assimilation updating.
- Label: decomposition **post hoc reported-only**; oracle onset and VOI curve **exploratory**.

### Gaps
- No published study quantifies how much one day-0 ethylene (or hue) reading improves tomato onset forecasts in days.
- I did not verify a source that applies DTW to biological time-course forecasts specifically.

## Q3. Onset as a latent variable: hierarchical onset and predictive intervals that integrate onset spread. Could this fix 0.76 coverage?

### Takeaway
The biological shift factor (a random per-fruit or per-batch time shift in a mixed-effects model) is the established postharvest treatment. For a new lab, the predictive distribution should integrate over the population onset distribution, which widens intervals without moving the median. That directly targets the missing variance (training gap SD 0.80 on the logit scale), so it is the analysis most likely to move 90% coverage towards nominal. With only 3-4 labs, the onset SD is itself poorly estimated, and naive new-cluster intervals are known to under-cover with very few clusters.

### Cited Findings
- Biological shift factor: Δt is a stochastic variable; time is expressed as biological time t + Δt to recover one generic curve; usable in indexed or mixed-effects regression — [Tijskens et al. 2018 (WUR)](https://edepot.wur.nl/451579); [Tijskens et al., ISHS 687_3](https://ishs.org/ishs-article/687_3/)
- Hertog et al. (2004) combined kinetic colour models over time and temperature with biological age as a random variable to interpret tomato batch behaviour; the 2007 extension kept only two estimated parameters — [ISHS 712_13](https://ishs.org/ishs-article/712_13/); [Hertog et al. 2004](https://lirias.kuleuven.be/1090377)
- Nonlinear mixed-effects models on repeated mango firmness found variation in both biological age and decay rate between fruit — De Ketelaere et al. 2006, as summarised in search results from [WUR e-depot](https://edepot.wur.nl/198431) (not opened in full)
- Field-tomato biological time shift 7.01 ± 2.82 d (winter), 5.39 ± 2.12 d (summer) — [Tran et al. 2017](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2017.00608/full) (from the repair report)
- Leave-one-cluster-out CV of mixed models uses fixed effects only for the omitted cluster, because its random effect is unknown — [cv package vignette](https://stat.ethz.ch/CRAN/web/packages/cv/vignettes/cv-mixed.html)
- With few clusters, prediction intervals for a new study under-cover: one interval type "consistently undercovers, often below 80% with three studies", while full confidence-distribution and parametric-bootstrap intervals came close to nominal — [arXiv 2510.13216](https://arxiv.org/pdf/2510.13216); the standard Higgins-Thompson-Spiegelhalter interval relies on a large-sample approximation — [arXiv 1804.01054](https://arxiv.org/pdf/1804.01054)
- Iid errors on autocorrelated misfit give intervals that badly under-cover (at most 60% for nominal 95% at ρ = 0.8-0.975), and AR noise fixes intervals but not biased point forecasts — [Lambert et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC9943878/) (from the repair report)

### Inferences
- **(derived)** Quick version, no refit: for each fold, draw the cold-start gap from Normal(training mean or median, training SD) on the logit scale, combine it with the existing parameter bootstrap, simulate and recompute coverage and PIT. Use a t or inflated SD because the SD comes from 14 correlated fold-fits from few labs. Give SITAR the matching treatment (tempo drawn from its training random-effect SD). Expected: the 90% coverage rises from 0.76; whether it reaches 0.9 is unknown. The PIT top-bin pile-up (observed peaks above the band) is partly a form problem (peak too flat), which onset spread cannot fully fix **(derived)**.
- **(derived)** The full version (logit f0 as a random effect estimated in the fit) needs refits (about 40 min per fold set per the repair report) and changes the fit itself; it belongs to the exploratory set.
- **(derived)** Report the interval width alongside coverage (WIS does this automatically), so better coverage bought by very wide bands is visible.
- Label: **exploratory** (the frozen protocol's intervals are the parameter bootstrap). Calibration on 78 development points is a description, not validation.

### Gaps
- No published climacteric-ethylene study uses a biological shift factor or random onset to form predictive intervals.
- I did not find a source giving recommended new-cluster interval methods specifically for nonlinear ODE mixed models with 3-4 clusters.

## Q4. Mechanistic vs data-driven benchmarks on small data; would temperature extrapolation be where the mechanism wins?

### Takeaway
The literature pattern is that statistical or ML models match or beat mechanistic ones inside the training conditions, while process models are more robust when extrapolating (phenology under warming is the clearest case). For this project, though, the development series sit at 20-26 C or unstated, and the SITAR comparator already uses an Arrhenius 25 C-equivalent time axis, so it borrows the mechanism's temperature scaling. A real temperature-extrapolation test is not possible on Micro-Tom development data, and a simulation-only version would mostly show the Arrhenius term's own assumptions.

### Cited Findings
- Process-based spring-phenology models were "less efficient, yet more robust than correlative models" under future warmer climate, even when calibrated by inverse modelling; the authors attribute this to causal structure and directly measurable parameters — [Asse et al. 2020, Agric. For. Meteorol. (HAL)](https://hal.inrae.fr/hal-02886518)
- ML approaches can outperform process models in internal conditions, but the gap reverses under extrapolation; the deep-learning PhenoFormer claims parity or better under distribution shift (a preprint) — [Sainte Fare Garnot et al. 2024 (arXiv)](https://arxiv.org/html/2410.23327v1)
- Statistical time-series models were at least as accurate as renewal-equation mechanistic models for short-term COVID-19 forecasts — [Banholzer et al. 2023](https://arxiv.org/abs/2305.00933); mechanistic models are argued (not shown there) to hold an advantage for peaks in novel settings with little history (search-result summary of [arXiv 2611.18389](https://arxiv.org/pdf/2611.18389), not opened)
- Baker et al. argue for combining the complementary strengths of mechanistic modelling and ML rather than choosing one — [Baker et al. 2018, Biol. Lett. (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC6012710)
- In tumour growth, population priors raised 3-point power-law forecast success from 14.9% to 62.7% — [Benzekry et al. 2014](https://journals.plos.org/ploscompbiol/article%3Fid=10.1371/journal.pcbi.1003800) (from the repair report)

### Inferences
- **(derived)** The defensible framing is "within-condition cold-start forecasting on sparse digitised data, where the published pattern predicts that a flexible template does as well or better". The abstract can cite Asse et al. for why the mechanism might pay off elsewhere, but must not claim that it does here.
- **(derived)** A temperature-extrapolation test would need series well outside 20-26 C. If the Ailsa Craig parent branch has development series at other temperatures, a leave-temperature-out test there is a separate study, not a Micro-Tom result, and it is outside this note's scope.
- **(derived)** One honest small analysis: an ablation where SITAR uses calendar time instead of the Arrhenius axis. If SITAR gets worse, that shows the borrowed mechanistic temperature scaling helps the data-driven comparator, a modest "hybrid" point. With all scored series at 20-26 C or unstated, the effect is probably small. Label **post hoc reported-only**; cost minutes.
- **(derived)** "Sample-size crossover" (mechanism wins with fewer points per series) could be checked by thinning the training series (e.g. keep every second point) and re-running both methods' LOLO. It needs refits for the model (about 40 min per fold set), so 2-4 thinning levels fit in a day. It is **exploratory** and risks being read as a fishing expedition; declare the thinning levels in writing before running.

### Gaps
- I found no study comparing a mechanistic ethylene ODE with SITAR or splines out of sample, and no postharvest study of mechanistic vs empirical crossover with sample size.
- I did not open the Mo et al. 2024 phenology paper that PhenoFormer cites; it is reported second-hand only.

## Q5. Identifiability and minimal-data experimental design from simulation alone

### Takeaway
Profile-likelihood-based design of sampling schedules for ODE models is an active, published methodology (2024-2025), and it needs only simulation from the fitted development model. A study of which sampling days make onset (f0), kclim and Km_clim practically identifiable is a credible, novel contribution for postharvest ethylene and can be finished in a day on 2 workers, provided it is labelled as a simulation design study rather than validation.

### Cited Findings
- Liu, Maini & Baker design experiments to maximise practical identifiability by minimising the width of the 95% profile-likelihood confidence interval, and treat model discrimination as an optimal-control problem; their set-up assumes evenly spaced observation times — [arXiv 2506.11311](https://arxiv.org/pdf/2506.11311)
- Lam et al. optimised sampling schedules for dose-response ODE models with a genetic algorithm and a profile-likelihood metric, finding near-optimal schedules for 3-20 samples and cutting the parameter-variance metric by about 33-37% on average; the profile metric agreed with a Monte Carlo metric at about a tenth of the cost — [Lam et al. 2024, Bull. Math. Biol.](https://doi.org/10.1007/s11538-024-01304-1)
- Gevertz & Kareva propose using practical identifiability analysis to decide how much data to collect and when, keeping parameters identifiable while minimising experimental time and cost — [npj Syst. Biol. Appl. 2024](https://www.nature.com/articles/s41540-023-00325-1.pdf)

### Inferences
- **(derived)** Concrete plan: take the full-development fit as truth; simulate series at 20 and 25 C with noise SD 0.3 (digitisation level) and, separately, 0.74 (observed misfit); compare 4-6 candidate schedules (daily for 14 d; every 2 d; every 3 d; dense around the expected peak; the median schedule of the development series); for each, compute profile-likelihood CI widths for f0, kclim and Km_clim and the forecast error of the peak day. Output: the minimum schedule that pins onset to within ±1 d. Ailsa Craig work found θ = kdiff·Km_clim/Vmax not separately identifiable (repair report), which the design study can confirm.
- **(derived)** This fits the AGENTS.md rule: synthetic trajectories are used for design and recovery, never refitted as independent measurements or as evidence of fit to real tomato. It should not be described as improving the model's forecast result.
- **(derived)** Cost estimate: one profile over 3 parameters × ~20 grid points × 6 schedules × 2 noise levels × ~20 replicates ≈ 14,000 small fits. That is feasible in a day only if a single fit takes a few seconds; otherwise cut replicates or use the Fisher-information approximation first and profile only the top schedules. The project's existing `profile_smoke_mt.json` and `recovery_smoke_mt.json` outputs suggest the tooling exists.
- Label: **exploratory simulation study** (design, not validation).

### Gaps
- I found no published optimal-sampling or identifiability study for climacteric ethylene models.
- I could not time a single Micro-Tom fit from here, so the cost estimate is rough.

## Q6. Ranked list: which analyses to run in about one day on 2 CPU workers, with value, cost and label

### Takeaway
Rank by value for an honest abstract per hour of compute: (1) onset-integrated predictive intervals with matched treatment for SITAR, scored by coverage plus CRPS/WIS; (2) the timing/form decomposition with an oracle-onset bound; (3) a profile-likelihood sampling-design simulation; (4) a value-of-information curve over early points; (5) small ablations (SITAR without the Arrhenius axis). None of these can turn the loss into a win, and the abstract should not suggest they do. Together they turn "the model lost" into an explained result: where the loss comes from, what information would remove it, and how to design data that could.

### Cited Findings
- Proper probabilistic scores (CRPS/WIS) are the standard for comparing forecasts across model types and can change rankings, including on log scales — [Bracher et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC7880475/); [Bosse et al. 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10495027)
- Timing and amplitude errors should be reported separately — [Liu et al. 2010](https://www.weather.gov/media/owp/oh/hrl/docs/Liu_et_al_JH_Nov2010.pdf)
- Biological shift factor as the postharvest treatment of onset spread — [Tijskens et al. 2018](https://edepot.wur.nl/451579)
- Profile-likelihood sampling design for ODE models — [Lam et al. 2024](https://doi.org/10.1007/s11538-024-01304-1); [Liu, Maini & Baker 2025](https://arxiv.org/pdf/2506.11311)
- Process models tend to be more robust under extrapolation but not better within conditions — [Asse et al. 2020](https://hal.inrae.fr/hal-02886518)

### Inferences
All rows **(derived)**. Costs assume existing fold fits and bootstrap draws are reused; "refit" means about 40 min per fold set (repair report).

| Rank | Analysis | Expected value for the abstract | Compute | Label |
|---|---|---|---|---|
| 1 | Onset-integrated predictive intervals (gap ~ Normal on logit, training mean/median and inflated SD) plus the existing parameter bootstrap; the same for SITAR (tempo SD) and a flat-curve band; report 50/90% coverage, width, PIT, CRPS/WIS on the centred log scale | High: directly targets the 0.76 coverage and gives a distribution-aware model-vs-SITAR comparison. Could show "coverage restored once onset uncertainty is honest", or show it is not, both reportable | 1-3 h, no refit | Exploratory (intervals); scores post hoc reported-only |
| 2 | Timing vs form decomposition per series (signed peak error, best-shift form score, banded DTW) plus an oracle-onset run (true peak day or direct-fit f0 given to both methods) | High: makes the "~0.11 timing / ~0.08 form" split a clear, citable result and bounds what onset information could buy | 1-2 h, no refit | Post hoc reported-only (decomposition); exploratory (oracle) |
| 3 | Profile-likelihood sampling-design simulation (4-6 schedules, 2 noise levels) for f0, kclim, Km_clim and peak-day error | Medium-high and the most novel: a contribution that does not depend on beating SITAR; gives a concrete "measure on these days" recommendation | 4-8 h on 2 workers (cut replicates if fits are slow) | Exploratory simulation; never validation |
| 4 | Value-of-information curve: update f0 (and SITAR tempo) from the first k = 0-3 points, shared parameters frozen | Medium: answers "how much does early measurement help"; the declared k = 2 result is already negative and must be shown | Under 1 h | Exploratory (declared warm task stays as reported) |
| 5 | SITAR on calendar time vs the Arrhenius axis | Low-medium: shows whether the mechanistic temperature term helps the data-driven comparator | Minutes | Post hoc reported-only |
| 6 | Robust cold-start gap (median, or peak-time scale) | Medium for timing, but the pooling rule already moves results more than any model change; adds another post hoc rule | Minutes with reuse-fit | Exploratory (already listed as B3 in the repair report) |
| 7 | Thinned-training sample-size test | Low-medium; risk of looking like a search for a win | 2-4 refit sets | Exploratory; declare thinning levels in writing first |
| 8 | Hierarchical random-effect f0 refit | Medium for intervals, but rank 1 gets most of the benefit without refits | 2-3 refit sets | Exploratory |

- Run order fits the "small batches first" habit: 5, 2, 1, 4 (all under a few hours together), then 3 as one or two saved batches of about 1 h.
- Analyses never touch the sealed test series; any of these could be specified in writing now and applied unchanged to the test series in June 2027 as reported-only secondary scores, which would be the honest way to give them weight later.
- With 3 scored folds, the sign-flip p cannot go below 0.125; every new comparison should be reported as "k of 3 labs" with per-fold differences, not as significance.
- Wording guardrails for the abstract: "hash-locked" or "declared before any fit", not the forbidden term; aligned scores are "optimistic, shift tuned on scored points"; simulation results are "design", not "validation".

### Gaps
- Exact run times depend on fit speed, which I did not measure.
- Whether rank 1 actually lifts coverage to near 0.9 is unknown until run; the PIT pile-up suggests form error will keep some under-coverage.
- No source directly addresses mechanistic vs spline comparison for climacteric ethylene, so every claim of novelty here rests on not finding prior work in a short search, not on a systematic review.
