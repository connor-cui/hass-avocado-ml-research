# Cold-start prediction of ripening (ethylene timing) when harvest maturity is unknown

Context (from the project's own audits, not literature): the Gwanpua-type model, fitted to 13 Ailsa Craig (AC) series from 8 labs, has leave-one-lab-out cold-start log-RMSE 1.62, compared with 0.88 for a naive constant. Warm start (first 2 points known) gives 0.76, and a Gwanpua/template blend gives 0.54. Within studies, the fitted f_clim,0 orders correctly with harvest stage (GAM20 MG 0.16 < BR 0.19 < EO 0.20; MA16 MG1 0.11 < MG2 0.14 < MG3 0.16) — [stage3_audit.md](D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage3_audit.md); [stage4_audit.md](D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage4_audit.md)

Source-access note: most key postharvest papers (Hertog et al. 2004 and 2007, Schouten et al. 2007, Adams et al. 2001) were reachable only as abstracts or bibliographic records. Numbers that come from secondary pages are marked UNVERIFIED. No files were deliberately saved. WebFetch automatically cached two PDFs in the session tool-results folder, as harness behaviour.

## Q1. Biological age / maturity as a state variable: how initial maturity is estimated from covariates, and how much error remains

### Takeaway
The Tijskens/Hertog/Schouten tradition treats harvest maturity as a per-batch or per-fruit "biological age" (a time shift on shared kinetics). It is almost always estimated from a quality attribute measured at or after harvest (colour, firmness), not predicted in advance from metadata. Their reported successes are therefore closer to "warm start with a harvest measurement" than to true cold start. I found no paper that predicts ethylene-peak timing for a new batch from covariates alone with a reported out-of-batch error.

### Cited Findings
- Hertog, Lammertyn, Desmet, Scheerlinck & Nicolaï (2004, *Postharvest Biol. Technol.* 34:271-284) combine kinetic models of tomato colour change (time, temperature) with biological age modelled as a random variable. Data: 3 cultivars ('Quest', 'Style', 'Tradiro') at 12, 15 and 18 C. Biological age is defined relative to an arbitrary reference point, so harvest variation is read as variation in biological age — [search-result abstract, KU Leuven Lirias record](https://lirias.kuleuven.be/1090377)
- UNVERIFIED (secondary metadata page, could not open; 403): a validation on 'Tradiro' at 18 C predicted the spread of biological variation with R2_adj = 0.96 "using only the initial colour distribution at harvest" — [zhenzhi metadata page](https://data.zhenzhi.com/details/1/909252854). The key detail is that the input was colour measured at harvest, i.e. a measured initial state, not a prior.
- Hertog, Lammertyn, Scheerlinck & Nicolaï (2007, *Postharvest Biol. Technol.* 43:183-192) extend the approach to dynamic temperatures, again for tomato colour in 'Tradiro' — [CAS catalogue record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........4cb6a6d8162093cdf958560b09c4cb7b)
- Schouten, Huijben, Tijskens & van Kooten (2007, *Postharvest Biol. Technol.* 45:298-306) model truss-tomato colour and firmness as functions of biological age at harvest. The colour model uses the colour precursor present at harvest, the colour at harvest and storage time. Per-batch mean colour age and firmness age are linearly related, and that relation varies by grower but not by season (possibly greenhouse design). They conclude colour measurements "should suffice" once the grower-specific synchronisation is known — [abstract PDF, PHTNet](https://phtnet.agri.cmu.ac.th/research/download/pdf/mb536.pdf); [WUR record](https://research.wur.nl/en/publications/modelling-quality-attributes-of-truss-tomatoes-linking-colour-and/)
- Tran, Hertog et al. (2017, *Front. Plant Sci.* 8:608) estimate tomato biological age as experimental time plus a fruit-specific shift Δt, calibrated on mass and hue time series ('Savior'; 342 winter and 370 summer fruit). Fitted shifts: Δt = 7.01 ± 2.82 d (winter) and 5.39 ± 2.12 d (summer). Calibration R2 was 98.9% and 98.5%. No out-of-sample RMSE is reported. Kinetics differed by season (k_h,max 26.02 vs 14.83 d-1; switch steepness 54.3 vs 33.4) — [Tran et al. 2017](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2017.00608/full)
- Gwanpua et al. (2018) let initial firmness and hue be "estimated for each treatment during model fitting", because initial firmness (about 50-80 N) and hue (95-115) varied widely. f_clim,0 was a single shared estimate. The authors call f_clim,0, F0 and Hue0 the "key stochastic variables" that vary batch to batch, with activation energies assumed common — [Gwanpua et al. 2018, Sec. 4.2, Table 2 footnote, p.10](https://doi.org/10.1016/j.postharvbio.2017.10.002) (as extracted in the project's earlier notes `research_notes/Fitting Gwanpua model to Ailsa Craig/calibration_and_tomato_models.md` and `research_notes/Small data hybrid ethylene ML/mechanistic_calibration.md`)
- Non-destructive maturity covariates: the DA-meter's index of absorbance difference (IAD) declines linearly as ripening and ethylene biosynthesis advance in apple. Cultivar-specific IAD thresholds mark the central phase of the climacteric rise. The authors say IAD cannot fully replace standard indices and is a supplement — [Cocetta et al. 2017, HortTechnology 27:54](https://journals.ashs.org/view/journals/horttech/27/1/article-p54.xml). An earlier Italian study used IAD at harvest to sort fruit into pre-climacteric, onset and climacteric classes (search summary only, UNVERIFIED) — [search results incl. ISHS 909_93](https://ishs.org/ishs-article/909_93/)
- In tomato, slow chlorophyll-fluorescence induction parameters (Fm, Rfd) classified six USDA-type colour stages about as well as hue angle (r = 0.96-0.97 with hue). This is stage classification, not time-to-ripening prediction — [AGRIS record](https://agris.fao.org/search/en/records/67598800c7a957febdfaf96d) (abstract-level, via search summary)

### Inferences
- In this literature, the "initial state" is a measured quantity (harvest colour distribution, harvest firmness) mapped through a fitted model. That is structurally the project's warm start with a harvest-day colour or ethylene point. It is not a covariate-only cold start.
- Tran et al.'s fruit-level Δt SD of about 2-3 d within one grower and season is a useful order-of-magnitude floor. Even with perfect kinetics, an unknown biological age leaves several days of timing uncertainty. Batch means average out some of the fruit-level SD, but between-grower differences (Schouten) add to it.
- Schouten's "varies per grower, not per season" result implies lab or grower is a real random effect. Pooling 8 labs without a lab-level term will misattribute that variance.
- In the project, hue (HSV degrees) is already measured from images. A harvest-day hue (or a*) is the cheapest covariate to map onto f_clim,0, and it fits within the existing architecture (no new pathways).

### Gaps
- I could not access full texts of Hertog 2004/2007 or Schouten 2007, so I have no verified figure for between-batch SD of biological age or for out-of-batch prediction error.
- I found no study mapping harvest colour or IAD to days-to-ethylene-peak for tomato with a held-out-batch error.

## Q2. Tomato-specific timing (DPA/MG to breaker and peak), between-grower variability, and use of the on-vine AC series as a prior

### Takeaway
For AC and similar cultivars, breaker falls around 35-42 DPA. "Mature green" is a broad class (M1-M4) that can span a large share of that development window. Developmental rate depends strongly on temperature, so DPA alone transfers poorly between growers and seasons unless converted to thermal time. The ~34 on-vine series could calibrate a stage/DPA-to-f_clim,0 prior, but mostly lack harvest temperature histories.

### Cited Findings
- USDA/UF internal maturity scale: M1 (white seeds, no gel) to M4 (internal red, just before external breaker). Fruit picked at M3-M4 ripen to best quality; M1 fruit "will never ripen properly". It is "not uncommon" for 20% or more of a harvested green lot to be at M1 — [UF/IFAS EDIS VH079](https://edis.ifas.ufl.edu/publication/VH079) (via search summary)
- UC Davis Postharvest: days to full red are about 10 d (MG), about 8 d (breaker) and about 6 d (turning) at 20 C, and about 18 d (MG) and 16 d (breaker) at 12.5 C — [UC Davis Postharvest tomato maturity page, via search summary](https://postharvest.ucdavis.edu/node/8181) (direct fetch returned 403; numbers UNVERIFIED beyond search snippet)
- A developmental-landmark table puts the onset of breaker at about 33-40 DPA. Another study reports wild-type anthesis-to-breaker of 38.0 ± 0.50 d — [BMC Plant Biol 9:49, Table 2](https://bmcplantbiol.biomedcentral.com/articles/10.1186/1471-2229-9-49/tables/2) (search snippet; cultivar not confirmed; second figure's source not identified, UNVERIFIED)
- Temperature: higher temperature raises maximum tomato fruit growth rate but shortens the growth period (citing Adams et al. 2001 and Ho 1996). Fruit become more temperature-sensitive near maturity — [PMC4246789](https://pmc.ncbi.nlm.nih.gov/articles/PMC4246789); [AGRIS record of Adams HRI summary](https://agris.fao.org/search/zh/records/65dfd3bd7c7033e84bef1290). I could not retrieve the Adams, Cockshull & Cave (2001, *Ann. Bot.* 88:869-877) day counts per temperature; citation confirmed at [IIFIR](https://iifiir.org/en/fridoc/effect-of-temperature-on-the-growth-and-development-of-tomato-fruits-119889)
- Thermal-time framing: a base temperature of 10 C is commonly used. In one under-cover study ('Ichiban'), physiological maturity came 49 d after anthesis, after 510 degree-days. A Japanese planting-date study found the fruit-set-to-break period was significantly shorter for July than September planting — [Redalyc PDF](https://www.redalyc.org/pdf/1803/180348900004.pdf); [J-STAGE Hort. Res. Japan 17:327](https://www.jstage.jst.go.jp/article/hrj/17/3/17_327/_article/-char/en) (search summaries)
- Project data, from the `Time Origin` and `Notes` columns of [Ailsa_Craig_Integrated.csv](D:/Connor's_Drive/Codex_Editing/data/experimental/ailsa_craig/Ailsa_Craig_Integrated.csv) (local; values as recorded by the curator):
  - ADA21: MG 37, RR 50, OR 57 DPA (field, Davis).
  - CAN09: MG harvest at 31 DPA, RR at 42 DPA.
  - WU26: WT breaker at 37 DPA.
  - WAN21A: Br 39, Or 42 DPA on average.
  - WAN14: breaker about 38 DPA.
  - NIU25: onset about 34-38 DPA.
  - YOK09: MG harvested at 35 DAA.
  - CHY24: deliberate 15/20/30 DPA harvests.
  - WAN19: days after 1 cm diameter (1 cm = 7-8 DPA).
  - Most other on-vine series use days after breaker, and several have no day axis (ELS16, HU20).

### Inferences
- Across the project's own AC metadata, the DPA at breaker ranges from about 34 to 39. A "mature green" label (31-37 DPA in these records) can therefore sit anywhere from about 1 to 8 days before breaker. At 20-25 C that alone produces peak-timing errors of several days, which fits the SAL07 miss (predicted day 0, observed day 6).
- Converting the f_clim,0 offset into a time shift: if the climacteric variable grows roughly logistically, a change in logit(f0) of Δ shifts the peak by about Δ/k_eff days. With k_clim,ref = 0.174 d-1 at 283 K and Ea = 59 kJ/mol, Arrhenius gives roughly 0.41 d-1 at 20 C and 0.61 d-1 at 25 C. Going from f0 = 0.11 to 0.16 (Δlogit ≈ 0.43) then shifts the peak about 1 d at 20 C. This is my approximation: the ethylene-dependent term in Gwanpua Eq. 1 changes the effective rate, so check it numerically with the project model.
- On-vine series as a prior: days after breaker on the vine (and DPA where reported) give a developmental clock. A practical use is an ordinal or continuous mapping, stage → expected f_clim,0 (or a time shift), fitted only within the training folds, for example logit(f0) = a + b·stage_index + lab effect. Caveats:
  - On-vine fruit stay attached, so ethylene dynamics may differ from detached fruit.
  - Each on-vine "series" is usually different fruit at each stage (a cross-section, not a trajectory).
  - Most series lack growth-temperature records, so DPA cannot be put into thermal time.
- A stage class (MG/BR/EO/RR) is reported for every detached series, while DPA is reported for few. A stage-mean prior for f0 is the only covariate model that is available for all candidate test labs.

### Gaps
- I did not obtain verified Adams 2001 day counts, or AC-specific anthesis-to-breaker values by temperature or season.
- I found no published estimate of between-grower or between-season SD of days from MG harvest to ethylene peak for AC.
- No source reports days from MG to ethylene peak specifically (as opposed to days to full red).

## Q3. Hierarchical / population priors for the initial state, and evidence they beat naive baselines for new groups

### Takeaway
Hierarchical (NLME/Bayesian) priors are the standard way to handle per-batch initial state. But the evidence from pharmacometrics, the closest well-studied analogue, is that population-only ("a priori") predictions for new individuals are often poor and very model-dependent. The large gains come from adding even one individual observation (Bayesian forecasting). Covariates that explain between-group variance (there, weight and renal function) are what make a priori predictions tolerable. I found no postharvest study showing that a population prior beats a naive baseline for a new batch with no data.

### Cited Findings
- Broeker et al. (2019, *Clin. Microbiol. Infect.*) evaluated 31 published vancomycin population PK models on 292 patients. A priori prediction error varied widely (relative bias about -122.7% to +68.0%; relative RMSE 44.3% to 136.8%) and was best for models with body-weight and creatinine-clearance covariates — [PubMed 30872102](https://pubmed.ncbi.nlm.nih.gov/30872102/)
- In ICU vancomycin data, Bayesian forecasting was better than a priori prediction and improved further when the most recent concentrations were used — [PMC7443423](https://pmc.ncbi.nlm.nih.gov/articles/PMC7443423)
- In allogeneic HSCT patients, 21 models gave MPE from -199.6% to 93.3% a priori, versus -50.6% to 19.1% with Bayesian forecasting — [PMC12494056](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12494056/) (search-summary level)
- MAP Bayesian forecasting balances the misfit to individual data against deviation from population parameters, weighted by between-subject variance, so the prior dominates when individual data are sparse — [Brocks & Hamdy 2020, Res. Pharm. Sci.](https://pmc.ncbi.nlm.nih.gov/articles/PMC8020855) (didactic; no a priori vs 1-sample error table)
- Postharvest precedent: biological age as a random variable with shared kinetics (Hertog 2004), and grower-dependent synchronisation (Schouten 2007) — sources as in Q1.

### Inferences
- The project's result (mechanistic cold start 1.62, warm start 0.76) matches the pharmacometric pattern: a priori predictions are poor, and one or two observations fix most of the error.
- A hierarchical prior centred on the training-fold mean f_clim,0 (with stage as a covariate) should at least make the mechanistic cold start no worse than a time-averaged curve. The posterior-predictive mean, averaging over f0 uncertainty, spreads the peak and lowers log-RMSE relative to a single sharp peak at the wrong time. This is the likely reason the naive constant wins now: it is the error-minimizing hedge under timing uncertainty. Predicting the mean over the f0 prior (or scoring a predictive distribution) is a fairer cold-start comparison than a single plug-in f0.
- With 8 labs, a lab-level variance is very poorly estimated. Any hierarchical prior should be fitted within the leave-one-lab-out folds, and its benefit judged by the existing pre-set rule.

### Gaps
- I found no NLME/Bayesian postharvest study reporting new-batch (no-data) prediction error against a naive baseline.
- I found no published between-batch SD of f_clim,0 for any fruit (the project's earlier notes reach the same conclusion).

## Q4. Is cold start a reasonable target, or should warm start be the headline use case?

### Takeaway
The literature supports reporting warm start as the realistic use case. Gwanpua 2018 estimated initial firmness and hue per treatment. Hertog's validation used the measured harvest colour distribution. Schouten says colour suffices once grower synchronisation is known. Pharmacometrics treats one-sample Bayesian forecasting as standard. Cold start should still be reported, honestly, as a data-limited benchmark: possibly with a stage covariate, and as a predictive distribution compared against the naive constant.

### Cited Findings
- Gwanpua 2018 estimated F0 and Hue0 per treatment while keeping kinetic parameters shared, and named f_clim,0 a batch-varying stochastic variable — [Gwanpua et al. 2018](https://doi.org/10.1016/j.postharvbio.2017.10.002) (via project notes listed in Q1)
- Hertog 2004 validation (UNVERIFIED detail) relied on the initial colour distribution at harvest — [zhenzhi metadata page](https://data.zhenzhi.com/details/1/909252854)
- Schouten 2007: once the grower-specific colour–firmness synchronisation is known, colour measurements "should suffice" to assess quality — [PHTNet abstract](https://phtnet.agri.cmu.ac.th/research/download/pdf/mb536.pdf)
- Harvest timing in practice is mainly judged by days after flowering, visual colour or similar quick indices, which are coarse — [PMC5874592 review (search snippet)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5874592)
- Bayesian forecasting is superior to a priori prediction in PK — [PMC7443423](https://pmc.ncbi.nlm.nih.gov/articles/PMC7443423)

### Inferences
Concrete options to reduce cold-start error, cheapest first, each with its limitation:

1. **Stage-covariate prior for f_clim,0.** Fit logit(f0) = a + b·stage (MG=0, BR=1, EO/turning=2, ...) inside the folds and use it for a new lab.
   - Limitation: "MG" is wide (M1-M4) and labs judge stage differently.
   - Limitation: only GAM20 and MA16 give within-study stage contrasts, so b is poorly estimated.
2. **Predict the posterior-predictive mean over f0 uncertainty** (or score a proper predictive score such as CRPS or log score) instead of a plug-in f0. This removes the penalty for confidently placing a sharp peak on the wrong day.
   - Limitation: the point prediction becomes flatter and less mechanistically interpretable.
3. **Harvest-day measurement as the initial state** (hue/a*, firmness, IAD or chlorophyll fluorescence, or a single ethylene reading at day 0), mapped to f0 by a within-training calibration. This is the Hertog/Schouten route.
   - Limitation: it is really a "warm start with one harvest-day covariate", and most published AC series do not report harvest colour.
4. **DPA or thermal-time prior from on-vine series and the reported DPA** (31-39 DPA band in the project data).
   - Limitation: needs growth temperature to convert DPA to thermal time.
   - Limitation: on-vine and detached kinetics may differ.
   - Limitation: on-vine stage series are cross-sections of different fruit.
5. **Lab random effect (hierarchical).** This is principled, but with 8 labs the variance is weakly identified, and it helps the new-lab mean only through shrinkage.

Reporting recommendation (inference): headline the warm-start result (1-2 early points, or a harvest-day colour point) as the intended use. Report cold start as a secondary benchmark, stating that the naive constant wins because harvest maturity is unobserved. If a stage-covariate or prior-averaged cold start does not beat naive under the pre-set rule, report that as a data limitation, not a model failure. Pre-register the cold-start variants before scoring the locked test sets.

### Gaps
- I found no postharvest study that formally argues for or against cold start as an evaluation target. The recommendation above is reasoned from analogues, not from a direct source.
- I did not determine whether test sets A/B have harvest-day colour available (this needs a project-data check).
