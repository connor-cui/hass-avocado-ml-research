# Methods for predicting ripening onset (biological age / starting climacteric state) for cold-start forecasts

Scope note: 15 tool calls. ScienceDirect full texts were blocked (HTTP 403), and one WUR repository PDF was a scanned image with no readable text. Most findings below come from abstracts, open-access full texts (Frontiers, HESS, CRAN) and extension tables. Anything recalled from memory and not checked this session is labelled "unverified".

## 1. Biological age / time-shift approaches, and how initial biological age is set for a new batch

### Takeaway
In the Tijskens/Hertog/Nicolaï school, between-fruit and between-batch ripening differences are modelled as a shift on the time axis, called "biological age" or the "biological shift factor" Δt. It is a random effect, roughly normal, and is estimated after the fact from each fruit's or batch's own time series. None of the sources found predicts Δt for a new batch from harvest descriptors and then validates that prediction in days. The nearest practical shortcut is colour at harvest, once a grower-specific colour/firmness synchronisation has been calibrated.

### Cited Findings
- Hertog et al. 2004, *Postharvest Biology and Technology* 34:271-284 (DOI 10.1016/j.postharvbio.2004.05.014). It uses tomato colour change as a case study for a probabilistic kinetic approach that treats biological age as a random variable, to interpret batch behaviour. The data were cultivars 'Quest', 'Style' and 'Tradiro' stored at 12, 15 and 18 °C, used to predict how biological variation spreads during storage. — [Lirias record](https://lirias.kuleuven.be/1090377); [search summary of abstract via FAO AGRIS / ISHS cluster](https://ishs.org/ishs-article/712_13/). The full text was not retrieved (ScienceDirect 403). The exact title is unverified; I recall it as "The impact of biological variation on postharvest behaviour of tomato fruit".
- Hertog, Lammertyn, De Ketelaere, Scheerlinck & Nicolaï (*Acta Horticulturae* 712) compare statistical techniques for biological variance, using tomato colour as the worked example, "to highlight their strong and weak points in interpreting biological variance". — [ISHS 712_13](https://ishs.org/ishs-article/712_13/)
- A later Hertog et al. paper (Belgian endive, 2007) extends the approach to two stochastic variables. The fit improved substantially while the number of estimated parameters stayed at two. — [ISHS 687_3 / search summary](https://ishs.org/ishs-article/687_3/)
- Tijskens et al. describe the biological shift factor as a calendar-time shift that absorbs differences in growing and harvest conditions. Its spread within a batch is approximately normal. It is a property of each individual fruit, estimated by "indexed or mixed effects nonlinear regression". — [ISHS 687_3](https://ishs.org/ishs-article/687_3/); [phtnet mb609](https://www.phtnet.org/research/download/pdf/mb609.pdf)
- Biological age is "the age of the product relative to an arbitrary reference point". Variation at harvest is read as variation in biological age. — [Tran et al. 2017 (Lirias PDF)](https://lirias.kuleuven.be/bitstream/123456789/580686/1//Tran+-+Frontiers+in+Plant+Science+-+2017.pdf)
- Tran, Hertog, Tran, Quyen, Van de Poel, Mata & Nicolaï 2017, "Population Modeling Approach to Optimize Crop Harvest Strategy. The Case of Field Tomato", *Front. Plant Sci.* 8:608, DOI 10.3389/fpls.2017.00608:
  - Biological age is experimental time (counted from first observed anthesis) plus a fruit-specific Δt.
  - Hue decays exponentially (rate k_h, from H_0 to H_min). A biological switch with steepness s starts colour change as the fruit nears maximum mass.
  - Δt was fitted per fruit by nonlinear least squares, together with fruit-specific M_max, on 342 winter and 370 summer fruit. Results: Δt = 7.01 ± 2.82 d (winter) and 5.39 ± 2.12 d (summer). Δt and M_max were uncorrelated.
  - Generic parameters: H_0 ≈ 105.7-106.6°, H_min ≈ 51.4-52.6°, s = 54.3 (winter) and 33.4 (summer). Calibration R² is 98.9% and 98.5%.
  - Development to full maturity takes about 52-55 d after anthesis.
  - No mixed model is used, no prediction of Δt from a single harvest measurement, and no out-of-sample onset error in days. The Monte Carlo output (first fully ripe fruit at 10.2 d winter, 17.4 d summer) is simulation, not validation.
  — [Frontiers full text](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2017.00608/full)
- A single-fruit growth model with one stochastic variable (the biological shift factor) describes size variation in several species, "provided the time of fruit set is measured". So the shift is identified from known fruit-set dates, not from one harvest reading. — [search summary of Tijskens-group sources](https://ishs.org/ishs-article/687_3/)
- Schouten et al. 2007, "Modelling quality attributes of truss tomatoes: Linking colour and firmness maturity", *Postharvest Biol. Technol.* 45(3):298-306:
  - Colour and firmness are both modelled as functions of biological age.
  - Batch-average colour and firmness biological ages at harvest are linearly related. The relation differs between growers but not between seasons, which the authors attribute to greenhouse design.
  - "Colour measurements of tomatoes should suffice to assess the quality once the synchronisation is known."
  — [WUR record](https://research.wur.nl/en/publications/modelling-quality-attributes-of-truss-tomatoes-linking-colour-and/)
- SITAR (Cole et al. 2010, *Int. J. Epidemiol.*) is a shape-invariant mixed model with one mean curve (a B-spline) and three subject random effects: size (vertical shift), tempo (time shift) and velocity (time-axis scaling). It explained about 99% of variance, comparable to individually fitted Preece-Baines curves. It is implemented on `nlme` in the R package `sitar`. The idea goes back to Lindstrom 1995 and Beath 2007. — [Glasgow eprint](https://eprints.gla.ac.uk/47502); [CRAN sitar reference](https://cran.r-project.org/web/packages/sitar/refman/sitar.html); [SITAR notes (Évora)](https://bd.dbio.uevora.pt/Crescimento/SITAR.pdf)

### Inferences
- Δt in Tijskens/Hertog is structurally the same thing as this project's logit-f0 gap to the take-off threshold, and SITAR's "size" effect is the same as the per-lab ethylene level. Fitting the 13 curves as one shape-invariant mixed model, with random time shift, random log-level and fixed shared kinetics, is the standard formulation of what the error budget already found. It would yield the between-lab variance of the shift directly, which is the irreducible cold-start onset spread.
- Tran 2017 found within-population Δt SDs of about 2-3 d even for one cultivar, field and season. A cold-start onset error of a few days from stage labels alone is therefore what the literature would expect. Getting much below about 2 d without curve-specific information is unlikely.
- Schouten 2007's grower-specific but season-stable colour/firmness link suggests that a per-lab or per-source offset is legitimate, and that one harvest colour value (hue or a*/b*) is the best single covariate for biological age. In literature curves, hue or colour at day 0 is sometimes reported. Where it is, it could replace the coarse "MG vs breaker+" grouping as a continuous regressor for logit f0.
- Tran 2017 found Δt uncorrelated with M_max. The analogous idea here is that timing and amplitude may be close to independent random effects. That can be checked on the 13 curves by correlating fitted f0 gaps with fitted lab levels.

### Gaps
- No source found validates a predictor of initial biological age for a new batch in days (out of sample). The Hertog 2004 full text, with its estimation details and the variance of biological age, could not be retrieved.
- The Tijskens & Konopacki paper and the "relation between physiological maturity and colour of tomato fruits" paper ([AGRIS](https://agris.fao.org/search/en/records/65df1eaf0f3e94b9e5d54d6f)) were seen only as titles. I cannot say whether either gives a colour-to-biological-age inversion with an error estimate.
- No Hertog/Nicolaï work was found that models ethylene curves (rather than colour or firmness) with a biological-age shift.

## 2. Tomato maturity indices at harvest that predict days to breaker or to the climacteric

### Takeaway
Non-destructive indices (DA meter I_AD, chlorophyll fluorescence, hue) correlate strongly with maturity stage, with r about 0.9-0.97. However, the papers found report correlations or classification, not a "days to breaker" prediction with an error in days. Timing accuracy in days is reported only for preharvest thermal-time models (about ±2-3 d for harvest date). The internal M1-M4 locular-gel scale is the classic within-"mature green" maturity index, but no days-to-ripen table by M-stage was found.

### Cited Findings
- In BARI Tomato-8 (Bangladesh), a portable DA meter reading correlated with hue angle (r = 0.93), chlorophyll (r = 0.91) and firmness (r = 0.92-0.94). Fruit was sampled every other day from 21 to 31 days after fruit set. No days-to-breaker model was built. — [IJARIT via AgEcon Search](https://ageconsearch.umn.edu/record/303814/files/7%29%20IJARIT%200275.pdf)
- In 'Alkazar' tomato, slow-induction chlorophyll fluorescence parameters Fm and Rfd classified fruit into green, breaker, turning, pink, light red and red, and tracked hue with r = 0.96 and 0.97. — [J. Agric. Eng. 2020 (DOAJ)](https://doaj.org/article/97b07134f3904aa5bc4a945d66a17fdc); [AGRIS record](https://agris.fao.org/search/en/records/65df66ba6eef00c2cea2a685)
- Chlorophyll fluorescence parameters (Fv, Fv/Fm, Fm, F0) fall as ripening progresses, in three cultivars. — [SciELO Brazil (RBEAA)](https://scielo.br/j/rbeaa/a/fGF3MGgxWqhTPxGJ4gQcncR/?lang=en)
- M1-M4 internal maturity: M1-M2 have seeds hardening and gel forming, M3 is fully mature with green gel, and M4 has internal red just before external breaker. M3-M4 fruit ripen to the best quality and M1 fruit never ripen properly. "20 percent or more" of a harvested green lot can be M1. — [UF/IFAS EDIS VH079](https://edis.ifas.ufl.edu/publication/VH079/pdf)
- UC Davis (Cantwell 2015) days to full red: mature green about 18 d at 12.5 °C, 12 d at 20 °C, 7 d at 25 °C. Breaker about 16, 10 and 5 d at the same temperatures. — [UC Davis Postharvest Center](https://postharvest.ucdavis.edu/node/8181) (via search summary; table not opened directly)
- Developmental landmarks (lab cultivar): mature green about 29-31 days post-anthesis (DPA), breaker about 33-40 DPA. — [BMC Plant Biol. 9:49, Table 2](https://bmcplantbiol.biomedcentral.com/articles/10.1186/1471-2229-9-49/tables/2)
- In one wild-type line, anthesis to breaker took about 38 d, and about 40-43 d in silenced lines. — [PMC6039764 Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC6039764/table/T1)
- A physiological-day (thermal-time) model in *J. Amer. Soc. Hort. Sci.* cut harvest-date error to about ±3 d, versus ±9 d for a daily-mean method. Base temperature differs between reports, with 10 °C common. — [JASHS 111(1):11](https://journals.ashs.org/downloadpdf/view/journals/jashs/111/1/article-p11.pdf). The search summary called it a "1985" paper, but volume 111 suggests 1986, so the year is unverified.
- Oregon State CROPTIME: degree-day models predicted tomato harvest date with mean absolute deviation of 2.0-3.4 d, better than average days-to-maturity. — [OSU CROPTIME](https://hopper.science.oregonstate.edu/CROPTIME/tomato_varieties_models.pdf)
- Anthesis to physiological maturity took 49 d, or 510.2 heating degree-days (base about 10 °C), in one trial. — [Redalyc](https://www.redalyc.org/pdf/1803/180348900004.pdf)

### Inferences
- The UC Davis table implies only about a 2 d difference at 25 °C between "mature green" and "breaker" starts for time to full red. "Mature green" is also a wide class spanning M1-M4 (about 4-7 d of development, from the DPA landmarks). So the stage label alone should leave several days of onset uncertainty. This is consistent with onset being 14-47% of the cold-start error.
- Covariates that literature curves sometimes report could, if found, refine logit f0 beyond the two-level stage grouping. Examples are DPA at harvest, day-0 hue or a*/b*, day-0 ethylene, and cultivar. With 13 curves, at most one continuous covariate is defensible.
- Ethylene at harvest is a natural direct estimator of f0 in this model, because production is gated by f. A reported day-0 ethylene value is effectively a "one-measurement update" (see section 4).

### Gaps
- No paper found reports accuracy in days for predicting days-to-breaker or days-to-climacteric-peak from a harvest index (DA, fluorescence, colour, firmness or ethylene) for harvested tomato.
- No days-to-ripen by M1-M4 table was found (the Kader/Morris primary sources were not retrieved).
- No data found on the variance of days-to-breaker within "mature green" lots under controlled conditions.

## 3. Pooling or shrinking the onset prior across laboratories; lab measurement level; separating timing from amplitude in verification

### Takeaway
The postharvest sources reviewed treat batch or grower differences as random effects (Δt and size). Hydrology has explicit methods for separating timing from amplitude errors (Series Distance, peak-time error). No postharvest source was found on inter-laboratory ethylene calibration offsets. The shrinkage and hierarchical-prior recommendations below are standard statistics, not postharvest-specific evidence.

### Cited Findings
- SITAR fits a population mean curve plus subject random effects for time shift (tempo) and vertical shift (size) via `nlme`. This is a direct template for "random onset + random level, shared kinetics". — [CRAN sitar](https://cran.r-project.org/web/packages/sitar/refman/sitar.html)
- Tijskens/Hertog shift factors are estimated with "indexed or mixed effects nonlinear regression". — [ISHS 687_3](https://ishs.org/ishs-article/687_3/)
- In Schouten 2007, between-grower differences (not season) controlled the colour/firmness biological-age relation, which supports grouping by source or lab. — [WUR record](https://research.wur.nl/en/publications/modelling-quality-attributes-of-truss-tomatoes-linking-colour-and/)
- Seibert, Ehret & Zehe 2016, "Disentangling timing and amplitude errors in streamflow simulations", *HESS* 20:3745-3763, DOI 10.5194/hess-20-3745-2016:
  - Series Distance compares hydrologically similar points (rise to rise, peak to peak) rather than points at the same time. It gives separate timing and magnitude errors and keeps diagnostic information that Nash-Sutcliffe efficiency loses.
  - Including timing errors "inflates the related uncertainty ranges" (a time-spreading effect).
  — [HESS article](https://hess.copernicus.org/articles/20/3745/2016/)
- Lumped RMSE/NSE penalises a correct-shaped but time-shifted hydrograph heavily. Peak-time error needs event matching, and event identification is "the fundamental challenge". Towler & McCreight 2021 (*HESS* 25:2599) use wavelets to identify events and assess timing only for hits. — [HESS 25/2599/2021](https://hess.copernicus.org/articles/25/2599/2021/); [Liu et al. 2010 J. Hydrol. (NOAA)](https://www.weather.gov/media/owp/oh/hrl/docs/Liu_et_al_JH_Nov2010.pdf)

### Inferences
- Pooling f0 gaps by start stage is a "complete pooling within group" estimator. A partial-pooling (empirical-Bayes) version would set each training lab's gap estimate to a precision-weighted compromise between its own fit and the group mean. The predictive prior for a new lab would then be the group mean with between-lab variance τ² added. This is the James-Stein/Efron-Morris idea (Efron & Morris 1975, JASA, DOI 10.1080/01621459.1975.10479864; unverified this session).
  - With 6 labs, τ² is poorly estimated. A weakly informative prior on τ is safer than a point estimate. As a source-anchored option, Tran 2017's 2-3 d SD of Δt could be translated into logit-f0 units with the model's take-off rate.
- For the f^m capacity variant, f0 errors are amplified. The predictive mean forecast should integrate over the f0 prior (forecast = average of trajectories over plausible f0) instead of plugging in the point estimate. Because the model is nonlinear and convex in f0, plug-in and integrated forecasts differ, and the integrated forecast is usually better under RMSE.
- Lab level: the error budget's 24-46% "level" share is the SITAR "size" random effect. With no lab-specific information, the best cold forecast uses the pooled mean log-level, and the honest uncertainty includes the between-lab SD. Reporting a log-scale (ratio) error plus a level-normalised shape error would separate these cleanly.
- Verification: report three numbers separately.
  1. Timing error: difference in time-to-peak or time-to-half-max between forecast and observation.
  2. Amplitude error: log ratio of peak heights.
  3. Shape error after optimal time-shift and scale alignment, in the style of Series Distance or a shift-minimised RMSE.
  This matches the hydrology practice and turns the existing error budget into a verification metric. It is reasoning based on the hydrology sources, not a postharvest-validated standard.

### Gaps
- No literature was found on inter-laboratory comparability of fruit ethylene production rates: GC calibration, static versus flow-through headspace, per-kg versus per-fruit units. Searching this was out of budget, and none appeared incidentally.
- No postharvest paper was found that applies empirical-Bayes or hierarchical shrinkage to onset across labs or batches.
- No time-shift-invariant score was found in the postharvest or Model-IT literature.

## 4. One- or two-measurement updating (data assimilation, Bayesian updating of the initial state)

### Takeaway
Data assimilation in postharvest is rare. The clearest example found is a Kalman filter estimating time-varying respiration and heat production of ripening bananas from temperature records (Jedermann & Lang, Bremen 2014). Crop-model Kalman assimilation exists preharvest. No source was found that states how many early ethylene readings are needed to pin down the initial ripening state.

### Cited Findings
- Jedermann & Lang (Univ. Bremen, 2014) estimated fruit heat generation in banana cold chains with a Kalman filter. Heat generation is treated as an extra time-varying state, and a second model variant tracks the changing respiration during ripening. The heat-removal parameter must first be estimated by system identification. The method was demonstrated by supervising banana ripening. — [Kalman Ripening abstract](https://icia.uni-bremen.de/fileadmin/Redakteure/pdfs/2014/Kalman_Ripening_Abstract.pdf); [full paper PDF](https://icia.uni-bremen.de/fileadmin/Redakteure/pdfs/2014/London_ID_121_Jedermann_v34.pdf)
- A preprint on Kalman-filter assimilation into greenhouse (tomato) crop models, using simulated fruit and mature-fruit biomass observations, concludes that covariances should not be fixed values. — [SciELO preprint](https://preprints.scielo.org/index.php/scielo/preprint/download/8033/14999/15594)
- In the Tijskens framework, the shift factor is identified when fruit-set time is known or from repeated measurements of the same fruit (mixed-effects regression). This implies time-series rather than single-point identification. — [ISHS 687_3](https://ishs.org/ishs-article/687_3/); [Tran et al. 2017](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2017.00608/full)

### Inferences
- In this model, one early ethylene reading E(t1) along with the pooled level prior partly identifies f0. Production depends on f times the lab level, so a single reading cannot separate "late onset, high-level lab" from "early onset, low-level lab".
  - Two readings separated by a day or more give a growth rate, and the growth rate depends on f but not on the level multiplier. That should separate timing from level. On this reasoning, two early readings are the minimum for a two-parameter (f0, level) update, and one reading suffices only if the level is fixed from the prior.
  - This can be tested on the 13 curves by computing posterior f0 and level from the first one or two digitised points, with kinetics fixed, and scoring the remainder.
- A simple implementation would be importance-weighting or a grid posterior over (logit f0, log level) using the empirical-Bayes priors from section 3. A full Kalman or particle filter is unnecessary for two parameters and is in line with the "no new pathways" constraint.
- The "warm task" and onset-known results suggest that the capacity variant becomes the better model once f0 is constrained. A two-reading update is therefore the most direct way to recover its advantage. This is reasoning, not a literature result.

### Gaps
- No postharvest or crop-model source was found that quantifies how many early readings are needed to estimate initial ripening state, or gives forecast skill versus the number of assimilated points.
- No ethylene-specific data assimilation (Kalman, particle or ensemble) for fruit ripening was found.
