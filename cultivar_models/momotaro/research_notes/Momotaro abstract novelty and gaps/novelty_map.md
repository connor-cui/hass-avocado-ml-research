# Novelty map for the Momotaro Model-IT 2027 abstract (closest prior work per finding)

Search date 2026-12-13. Sources: web search, Crossref/DataCite API (every DOI below was resolved in Crossref or DataCite on this date unless marked "DOI not verified"). Full texts behind ScienceDirect and bioRxiv returned HTTP 403, so several entries rest on abstracts, publisher metadata or citing papers; this is flagged where it matters. Excluded by instruction and not read: Nguyen, Nakano & Maezawa 2006; Win Win Myint & Motonaga 2001; Acta Hort 1311_11; Sci. Rep. 2022 PMC9114344. (Nguyen et al. 2025, J. Exp. Bot., cited below, is a different paper by different authors. Acta Hort 1311_1, cited below, is not 1311_11.)

## Q0. Summary: which "to our knowledge the first" claims hold?

### Takeaway
None of the five findings can safely be called "first" in a general sense, because each generic idea (profile vs Wald intervals, identifiability loss near bifurcations/thresholds, biological-age random effects, Fisher-information design for Arrhenius, population predictive distributions) has prior work. Narrow, domain-specific "first" claims look defensible for findings 2, 4 and 5 and partly for 1; finding 3 must not claim novelty for time-shift random effects in tomato (Hertog et al. 2004 did this).

### Cited Findings
| Finding | Closest prior work | Safe wording |
|---|---|---|
| 1. Profile intervals up to 2.2x wider than Hessian | Raue et al. 2009 (method, generic result); Strouwen et al. 2022 (structural identifiability + FIM for fruit respiration); Nguyen et al. 2025 (tomato ethylene, identifiability by parameter fixing); Velluet et al. 2024 (profile likelihood in plant growth models) | "To our knowledge, the first profile-likelihood identifiability analysis of a Gwanpua-type climacteric ethylene model" (not "first to show profile > Wald") |
| 2. Threshold-driven Ea identifiability cliff | Beer, Kuehn & Piazzola 2026 (fold bifurcation); Salpadoru et al. 2026/2027 (tipping points, profile likelihood); Yang et al. 2016 (threshold parameter unidentifiable without supra-threshold stimuli); phenology threshold models | "In a postharvest ripening model, we show for the first time to our knowledge that..." ; cite bifurcation/threshold literature as the general mechanism |
| 3. Between-lot variability breaks coverage; time-scale + maturity REs restore it | Hertog et al. 2004 (biological-age random variable, tomato colour, 12/15/18 C); Hertog et al. 2007a,b; Tijskens et al. 2003; De Ketelaere et al. (NLME); Tran et al. 2017 (per-fruit time shift); Cole et al. 2010 SITAR | Do NOT claim first random effects or first time-shift REs in tomato. Defensible: "first coverage evaluation of between-lot random-effect structures for Ea in an ethylene ripening model" |
| 4. Fisher-information design: cold adds nothing at high Ea; ~17.5/20/25 C split | Cunha & Oliveira 1997, 2000; Bernaerts et al. 2000; Bernaerts & Van Impe 2004; Schwaab & Pinto 2007; Strouwen et al. 2022 | Defensible: threshold reverses the classic "use the temperature extremes" Arrhenius design advice; "to our knowledge first FIM design for Ea in a climacteric threshold model" |
| 5. New-lot forecast = take-off probability + peak-day distribution | Hertog et al. 2004 and Tran et al. 2017 (population Monte Carlo distributions); population-based threshold models in seed germination (Bradford 2007); Castro et al. 2020 (epidemic turning point unforecastable) | Defensible narrowly: "a two-part (event probability + timing) predictive for new lots in a mechanistic ethylene model" |

### Inferences
- The strongest novelty is the combination: a threshold/bifurcation in a Gwanpua-type ODE that (a) causes the Ea identifiability cliff, (b) changes the optimal temperature design, and (c) forces a probabilistic new-lot forecast. One mechanism linking findings 2, 4, 5 is the most defensible "new" story.
- Wording safer than "first": "to our knowledge not previously reported for postharvest ripening models".

### Gaps
- No systematic Scopus/Web of Science search; Google Scholar and PubMed were reached only through general web search. A claim of "first" in a peer-reviewed abstract should be re-checked with a Scopus query (identifiab* AND (ripening OR postharvest OR ethylene)).

## Q1. Identifiability analyses of fruit ripening / ethylene / respiration / softening / colour models (finding 1)

### Takeaway
Profile likelihood is standard in systems biology since Raue et al. (2009), and the fact that Fisher/Hessian intervals understate uncertainty for practically non-identifiable parameters is part of that original result, so finding 1 is not new as a statistical point. I found no published profile-likelihood identifiability analysis of a postharvest ethylene/ripening/colour kinetic model (tomato or avocado); the nearest postharvest works use structural identifiability plus Fisher information (pear respiration) or ad hoc parameter fixing (tomato ethylene gene-expression model).

### Cited Findings
- Raue et al. 2009, "Structural and practical identifiability analysis of partially observed dynamical models by exploiting the profile likelihood", Bioinformatics, DOI 10.1093/bioinformatics/btp358 — the methodological reference for finding 1 — [Crossref DOI](https://doi.org/10.1093/bioinformatics/btp358)
- Vanlier et al. 2013, "Parameter uncertainty in biochemical models described by ordinary differential equations", Math. Biosci., DOI 10.1016/j.mbs.2013.03.006 — review covering profile vs asymptotic intervals — [DOI](https://doi.org/10.1016/j.mbs.2013.03.006)
- General statement that FIM-based intervals can be flat/misleading for practically non-identifiable parameters and that profile likelihood distinguishes structural from practical non-identifiability — [Wieland et al., "On structural and practical identifiability", arXiv 2102.05100](https://arxiv.org/pdf/2102.05100)
- Strouwen, Nicolaï & Goos 2022, PLoS Comput. Biol. 18(1): e1009610, DOI 10.1371/journal.pcbi.1009610: pear respiration/fermentation model; structural identifiability with STRIKE-GOLDD; D-optimal (FIM) robust dynamic gas designs using an MCMC posterior from 50 jars; maximal rates follow Arrhenius but activation energies are treated as nuisance parameters; profile likelihood not used; seasonal/origin variability treated only as parameter uncertainty — [PLOS](https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1009610)
- Nguyen et al. 2025, "Gene expression driving ethylene biosynthesis and signaling pathways in ripening tomato fruit: a kinetic modelling approach", J. Exp. Bot. 76(21), DOI 10.1093/jxb/eraf055: fixing some parameters within tested ranges improved identifiability of the rest; preprint reports some receptor-dimer parameters unidentifiable (large confidence intervals). Method details (profile vs Jacobian) not confirmed (full text 403) — [OUP](https://academic.oup.com/jxb/article/76/21/6453/8011355); [bioRxiv 10.1101/2024.08.26.607967](https://www.biorxiv.org/content/10.1101/2024.08.26.607967v1.full)
- Badillo et al. 2020, Inverse Problems in Science and Engineering, DOI 10.1080/17415977.2020.1717488: MAP respiration-rate parameter estimation using a "practical identifiability approach"; whether profile likelihood is used is not confirmed — [Taylor & Francis](https://informahealthcare.com/doi/full/10.1080/17415977.2020.1717488)
- Velluet et al. 2024, "Practical Identifiability of Plant Growth Models: A Unifying Framework and Its Specification for Three Local Indices", Plant Phenomics, DOI 10.34133/plantphenomics.0133: compares collinearity indices, profile likelihood and relative error (plant growth, not postharvest) — [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10860401/)
- Crop-model practical identifiability for data-collection design, Comput. Electron. Agric. 2021, DOI 10.1016/j.compag.2021.106457 — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0168169921004749)
- Gwanpua, Qian & East 2018, Postharvest Biol. Technol., DOI 10.1016/j.postharvbio.2017.10.002: most parameters treated as generic; only F0 and E0 fruit-specific. No identifiability analysis of this model was found in searches — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0925521417306075)
- Arrhenius k_ref–Ea correlation makes the interval of one depend on the other; ±95% intervals often ignored in shelf-life prediction (frozen foods) — [Foods 2020, DOI 10.3390/foods9060714](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7353492/)
- Tijskens & Schouten, "What I always wanted to know about kinetic modelling, but ...", Acta Hort. 1311 (Model-IT 2019), DOI 10.17660/ActaHortic.2021.1311.1 (metadata only; content on identifiability not checked) — [search listing](https://core.ac.uk/download/52630428.pdf)

### Inferences
- "Profile intervals wider than curvature intervals" should be framed as a known phenomenon (Raue 2009) applied for the first time (to our knowledge) to a climacteric ethylene ripening model; the 2.2x figure is a domain-specific quantification, not a methodological novelty.
- Strouwen et al. 2022 is the closest postharvest precedent for rigorous identifiability/design and should be cited; it explicitly sidesteps Ea, which strengthens the abstract's Ea focus.

### Gaps
- Could not read the Nguyen et al. 2025 methods or Gwanpua 2018's uncertainty reporting (paywall/403). Gwanpua 2018 reports parameter estimates; whether with Jacobian-based CIs was not verified.
- Acta Hort. Model-IT proceedings (2019, 2023) were not scanned paper by paper; the Model-IT 2023 book of abstracts exists ([PDF](https://model-it2023.atb-potsdam.de/fileadmin/Projekte/Model-IT2023/Book_of_Abstract_Model-It_2023.pdf)) but was not read.

## Q2. Non-identifiability caused by thresholds, switches, bifurcations (finding 2)

### Takeaway
Loss of identifiability near bifurcations, tipping points and thresholds is documented in ecology, psychophysics, epidemiology and phenology, so the general mechanism is known. I found no report of an Arrhenius activation energy becoming practically non-identifiable because the coldest condition fails to cross a take-off threshold, nor any threshold/bifurcation identifiability analysis in a postharvest model. The specific "identifiability cliff" (biased-low Ea, overconfident intervals) appears new for ripening models.

### Cited Findings
- Beer, Kuehn & Piazzola 2026, "The Role of Bifurcations in Parameter Estimation: A UQ Analysis of the Non-spatial Klausmeier Model", arXiv 2609.18231 (DOI 10.48550/arXiv.2609.18231, DataCite verified): "proximity to the bifurcation point is decisive for parameter estimation"; joint inference of both parameters fails under bistability; FIM heatmaps reconstruct the bifurcation pattern; transient data important — [arXiv](https://arxiv.org/abs/2609.18231)
- Salpadoru et al., "Parameter estimation and identifiability analysis of stability and tipping points in potentially bistable ecosystems", bioRxiv 2026, DOI 10.64898/2026.03.09.710717; journal version Environmental Modelling & Software (2027 volume), DOI 10.1016/j.envsoft.2026.107214: uses profile likelihood; bistability/tipping points practically identifiable only with data very close to the tipping point — [bioRxiv](https://www.biorxiv.org/content/10.64898/2026.03.09.710717v1.full)
- Yang et al. 2016, Front. Psychol., DOI 10.3389/fpsyg.2016.01884: in a yes/no detection (threshold) model, a threshold parameter is structurally non-identifiable when stimuli fall below threshold; supra-threshold stimuli are a prerequisite for identifiability — closest analogue to "the coldest series cannot take off" — [Frontiers](https://www.frontiersin.org/articles/10.3389/fpsyg.2016.01884/full)
- AIM workshop report on identifiability: identifiability is needed for each piecewise portion of a switching ODE; whether bifurcation parameters are identifiable is described as an open question outside infectious-disease models — [AIM report](https://aimath.org/pastworkshops/identbiorep.pdf)
- Castro et al. 2020, PNAS, DOI 10.1073/pnas.2007868117: the turning point and end of an expanding epidemic cannot be precisely forecast — [PNAS](https://www.pnas.org/doi/pdf/10.1073/pnas.2007868117)
- Spring-phenology (threshold/forcing) models: parameters recoverable only in some regions of parameter space; a time-to-event model could not converge on both threshold parameters (Clark et al. 2014, Funct. Ecol.; DOI not verified) — [Clark lab PDF](https://sites.nicholas.duke.edu/clarklab/files/2011/01/funcEcol2014.pdf); minor training-data changes produce large parameter changes — [AGU 2022 abstract](https://ui.adsabs.harvard.edu/abs/2022AGUFM.B32D1407G)
- Ripening-onset thresholds exist biologically: kiwifruit ethylene biosynthesis appears to start only once fruit softens to about 10 N at 20 C (Massey thesis, no DOI) — [Massey thesis](https://mro.massey.ac.nz/server/api/core/bitstreams/4e635caf-4f98-49bc-8085-34e0aec42955/content); Tran et al. 2017 tomato colour model uses a "biological switch" starting colour change — [Frontiers, DOI 10.3389/fpls.2017.00608](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2017.00608/full)
- Classic Arrhenius estimation difficulty is correlation between k_ref and Ea, fixed by reference-temperature reparameterization (Schwaab & Pinto 2007, Chem. Eng. Sci., DOI 10.1016/j.ces.2007.02.020; Part 2, DOI 10.1016/j.ces.2008.03.010) — this is a different, smooth mechanism, not a threshold — [search summary](https://eva.fing.edu.uy/mod/resource/view.php?id=189762)

### Inferences
- The abstract should cite the bifurcation/threshold identifiability literature (Beer et al. 2026; Salpadoru et al. 2026; Yang et al. 2016) as the general mechanism and claim novelty only for the postharvest/Arrhenius instance and its consequences (bias low, overconfident intervals).
- Distinguish the cliff from ordinary k_ref–Ea correlation (Schwaab & Pinto), which reviewers in food kinetics will know; reparameterization does not fix a threshold-censoring problem.
- "Censoring by threshold" (no take-off within the observation window acts like right-censored information) is a reasonable framing; I found no ripening paper using it.

### Gaps
- Did not find pharmacology examples (e.g., all-or-none drug response) with explicit profile-likelihood analysis; searches returned only generic identifiability papers.
- Could not confirm whether Beer et al. 2026 report biased estimates or interval undercoverage (abstract only).

## Q3. Biological variability and random effects in postharvest models (finding 3)

### Takeaway
Modelling between-fruit/batch variability with a random "biological age" (a time shift on a common kinetic trajectory) is an established Wageningen/Leuven approach, applied explicitly to tomato colour at 12, 15 and 18 C by Hertog et al. (2004), extended to dynamic temperatures and multiple stochastic variables (2007), with nonlinear mixed-effects methodology proposed by De Ketelaere et al. Time-shift REs are therefore not new; a maturity (initial-state) RE is close to biological age. What I did not find: any study evaluating frequentist interval coverage for Ea under between-lot variability, or comparing time-scale vs maturity vs lag RE structures by coverage.

### Cited Findings
- Hertog et al. 2004, "The impact of biological variation on postharvest behaviour of tomato fruit", Postharvest Biol. Technol. 34, 271-284, DOI 10.1016/j.postharvbio.2004.05.014: colour kinetic models (time and temperature) combined with biological age as a random variable; cultivars 'Quest', 'Style', 'Tradiro' at 12, 15, 18 C — [DOI](https://doi.org/10.1016/j.postharvbio.2004.05.014); details from [citing summary](https://data.zhenzhi.com/details/1/909252854)
- Independent validation on 'Tradiro' at 18 C predicted the spread of variation from the initial colour distribution alone, R2adj = 0.96 (Acta Hort. 682) — [ISHS 682_109](https://www.actahort.org/books/682/682_109.htm)
- Hertog et al. 2007, "...The case of dynamic temperature conditions", Postharvest Biol. Technol., DOI 10.1016/j.postharvbio.2006.09.014: bivariate stochastic extension applied to tomato hue under dynamic temperatures — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0925521406002341)
- Hertog et al. 2007, "...Belgian endive: The case of multiple stochastic variables", Postharvest Biol. Technol., DOI 10.1016/j.postharvbio.2006.07.007 — [DOI](https://doi.org/10.1016/j.postharvbio.2006.07.007)
- Hertog, Lammertyn, De Ketelaere, Scheerlinck & Nicolaï 2007, "Managing quality variance in the postharvest food chain", Trends Food Sci. Technol., DOI 10.1016/j.tifs.2007.02.007 — [academia.edu copy](https://www.academia.edu/16592711/Managing_quality_variance_in_the_postharvest_food_chain); also "Managing biological variance", Acta Hort. 712, DOI 10.17660/ActaHortic.2006.712.13, which mentions analytically solvable models "e.g. mixed effects models" with tomato colour as example — [ISHS 712_13](https://ishs.org/ishs-article/712_13/)
- Tijskens et al. 2003, "Biological variance, burden or benefit?", Postharvest Biol. Technol., DOI 10.1016/S0925-5214(02)00191-6 — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0925521402001916)
- De Ketelaere, Stulens, Lammertyn & De Baerdemaeker, "Identification and quantification of sources of biological variance: a methodological approach", Acta Hort. 674, 523-529: nonlinear mixed-effects models to separate biological variance from measurement error (DOI not verified) — [search listing](https://ishs.org/ishs-article/674_68/); De Ketelaere et al. 2003, Math. Biosci. 185, 169-189, DOI 10.1016/S0025-5564(03)00092-0 (linear repeated-measures mixed models)
- The "biological shift factor" is a per-individual property estimable by indexed or mixed-effects nonlinear regression (random effects) with common fixed effects (citing Hertog 2002, 2004) — [dlib.si paper](https://dlib.si/stream/URN:NBN:SI:doc-DWZYBT9I/3f0b2f8c-75ff-4fe8-a224-0ea2710e1815/PDF)
- Tran et al. 2017, Front. Plant Sci., DOI 10.3389/fpls.2017.00608: per-fruit time shift (Δt) and Mmax fitted by NLS (not NLME); no Arrhenius; season-specific parameters; no formal identifiability or uncertainty propagation; Monte Carlo of 10,000 virtual fruit — [Frontiers](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2017.00608/full)
- Hertog et al. 2016 kiwifruit softening model (time, temperature, exogenous ethylene) validated on 70 grower batches, distinguishing batches via a batch-dependent parameter, Postharvest Biol. Technol., DOI 10.1016/j.postharvbio.2016.08.002 — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0925521416301910)
- Cole et al. 2010, "SITAR—a useful instrument for growth curve analysis", Int. J. Epidemiol., DOI 10.1093/ije/dyq115: random effects for size, timing (shift) and intensity (scale) of a shared growth curve — the general statistical template for shift + scale REs — [DOI](https://doi.org/10.1093/ije/dyq115)
- Bayesian multi-level calibration of a process-based maize phenology model (cultivars nested in ripening groups) — [bioRxiv 10.1101/2022.06.03.494418](https://www.biorxiv.org/content/10.1101/2022.06.03.494418v1.full)

### Inferences
- The abstract's "per-series log time-scale RE" is a SITAR-style intensity effect; the "maturity (logit initial state) RE" is functionally a biological-age effect in Hertog's sense; the lag RE is a SITAR timing effect. All three ideas have precedent. The novel element is the coverage-based comparison and showing that a single fixed-effect fit produces overconfident Ea intervals across lots from different publications.
- Hertog's work is between-fruit (and within-batch) variability; the abstract's is between-lot/between-study. Saying so explicitly separates the contribution.
- Must cite Hertog et al. 2004 (same crop, same temperature range) or a reviewer will.

### Gaps
- Could not read Hertog 2004 full text to confirm whether parameters were estimated by NLME or by the indexed/stochastic approach (sources conflict on framing; one citing paper says "indexed or mixed effects").
- Rizzolo et al. 2009 (biological shift factor, nectarine) and Jordan & Loeffen 2013 (quantile functions, kiwifruit) are cited by Tran 2017 but their DOIs were not verified.

## Q4. Optimal experimental design for activation energy / temperature dependence (finding 4)

### Takeaway
Fisher-information-based optimal design for Arrhenius/temperature-dependence parameters is well established in food kinetics and predictive microbiology (Cunha & Oliveira; Bernaerts & Van Impe), and in postharvest respiration (Strouwen et al. 2022, with Ea as nuisance). Classic results favour temperature extremes and ramps; the abstract's result that colder temperatures add no information at high Ea because of the take-off threshold runs against that standard advice and appears new. No design study for a climacteric ripening model was found.

### Cited Findings
- Cunha & Oliveira 1997, "Optimal experimental design for estimating the kinetic parameters of the Bigelow model", J. Food Eng., DOI 10.1016/S0260-8774(97)00047-2: D-optimal isothermal designs for Bigelow and first-order Arrhenius are identical; non-isothermal designs recommend linearly increasing temperatures — [repository PDF](https://repositorio.ucp.pt/server/api/core/bitstreams/07e45a1c-7f8b-4817-ad73-3fdbfbe20bb7/content)
- Cunha & Oliveira 2000, "...first-order Arrhenius model under linearly increasing temperature profiles", J. Food Eng. 46, 53-60; Crossref lists DOI 10.1016/S0308-8146(00)00138-2 (unusual prefix, but Crossref metadata confirms journal, volume and pages): effects of profile shape, error level, number of points and reference temperature — [ResearchGate](https://www.researchgate.net/publication/222532628_Optimal_experimental_design_for_estimating_the_kinetic_parameters_of_processes_described_by_the_first-order_Arrhenius_model_under_linearly_increasing_temperature_profiles)
- Bernaerts, Versyck & Van Impe 2000, "On the design of optimal dynamic experiments for parameter estimation of a Ratkowsky-type growth kinetics at suboptimal temperatures", Int. J. Food Microbiol., DOI 10.1016/S0168-1605(99)00140-3 — [ResearchGate](https://www.researchgate.net/publication/12568912_On_the_design_of_optimal_dynamic_experiments_for_parameter_estimation_of_a_Ratkowsky-type_growth_kinetics_at_suboptimal_temperatures)
- Bernaerts & Van Impe 2004, "Data-driven approaches to the modelling of bioprocesses", Trans. Inst. Meas. Control, DOI 10.1191/0142331204tm127oa: OED concepts illustrated on temperature dependence of microbial growth — [DOI](https://doi.org/10.1191/0142331204tm127oa)
- Versyck et al. 1998, Acta Hort. 476, DOI 10.17660/ActaHortic.1998.476.4: dynamic experiments for thermal inactivation kinetics (Crossref metadata)
- Strouwen et al. 2022 (above): robust D-optimal dynamic designs for fruit respiration; Ea not a design target — [PLOS](https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1009610)
- Schwaab & Pinto 2007 (above): optimal reference temperature removes k_ref–Ea correlation
- Analogue to "riper fruit near the threshold is most informative": tipping points identifiable only with data close to the tipping point (Salpadoru et al. 2026) — [bioRxiv](https://www.biorxiv.org/content/10.64898/2026.03.09.710717v1.full); FIM heatmaps track the bifurcation (Beer et al. 2026) — [arXiv](https://arxiv.org/abs/2609.18231)

### Inferences
- Claim: in a threshold (bifurcating) ripening model, the information about Ea is concentrated in conditions that cross the threshold, so the textbook "widest temperature span" design fails; intermediate temperatures (~17.5 C) and riper lots carry the information. This contrast with Cunha & Oliveira-type designs is the citable novelty.
- "One shared clock per harvest lot" (blocking the lot effect across temperatures) is standard split-lot/blocking logic in design of experiments; novel only in this application. I found no postharvest paper stating it.

### Gaps
- Did not find OED work specifically targeting Ea in postharvest ripening or colour kinetics; absence is from web search only.

## Q5. Population predictive distributions with an event probability for new batches (finding 5)

### Takeaway
Postharvest models already predict population distributions (Hertog et al. 2004 from initial colour; Tran et al. 2017 by Monte Carlo), and other fields use population threshold models that produce a fraction-responding plus timing (seed germination hydrothermal-time models; time-to-event phenology). I found no postharvest/ripening paper that presents a new-lot forecast as a take-off (ripening-onset) probability plus a conditional peak-day distribution derived from parameter and between-lot uncertainty in a mechanistic ethylene model.

### Cited Findings
- Hertog et al. 2004: predicted biological-variation spread for a new 'Tradiro' lot at 18 C from initial colour (R2adj 0.96) — [ISHS 682_109](https://www.actahort.org/books/682/682_109.htm)
- Tran et al. 2017: 10,000 virtual fruit Monte Carlo predictions of harvest colour/mass distributions; not validated on independent lots — [Frontiers](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2017.00608/full)
- Population-based threshold models in seed germination (fraction germinating as a distribution of thresholds): Bradford et al. 2007, "Quantifying the oxygen sensitivity of seed germination using a population-based threshold model", Seed Sci. Res., DOI 10.1017/S0960258507657389; Bello & Bradford 2016, Seed Sci. Res., DOI 10.1017/S0960258516000179 (Crossref metadata only)
- Epidemic turning points cannot be precisely forecast near the threshold regime — [Castro et al. 2020, PNAS](https://www.pnas.org/doi/pdf/10.1073/pnas.2007868117)
- Phenology forecasts carry wide parameter-derived uncertainty when parameters sit in non-identifiable regions — [Clark lab PDF](https://sites.nicholas.duke.edu/clarklab/files/2011/01/funcEcol2014.pdf)
- Biological relevance of "no take-off": chilled tomatoes (about 0-12 C) can fail to ripen after transfer to room temperature — [PMC6391400 cherry tomato chilling study](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6391400/) (DOI not verified)
- No source applying survival/time-to-event models to fruit ripening onset was found — [search returned only biology papers, e.g. soursop storage](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9325311/)

### Inferences
- Frame finding 5 as bringing the event-probability-plus-timing (hurdle/mixture) forecast used in germination and phenology to mechanistic ripening models; cite Hertog 2004/Tran 2017 as the population-prediction precedent.
- Note that the 15 C non-take-off in the model is a model threshold; the chilling-failure literature is a different physiological mechanism and should not be presented as validation.

### Gaps
- No postharvest Bayesian/NLME population predictive with explicit no-event probability was found; this rests on web search, not a database search.
- Did not check 'Hass' avocado batch-ripening-time prediction literature in depth (one study on preharvest factors in long-term storage exists: [ScienceDirect S0304423816306641](https://www.sciencedirect.com/science/article/abs/pii/S0304423816306641), not read).
