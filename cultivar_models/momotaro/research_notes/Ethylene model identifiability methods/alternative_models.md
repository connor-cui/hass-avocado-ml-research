# Alternative models and strong baselines for climacteric ethylene time courses across storage temperatures

Scope notes for the report writer:
- Research was done on 2026-12-10 with web search and fetch. Most publisher pages (ScienceDirect, bioRxiv, ISHS) returned 403/429, so many findings below come from abstracts, repository records and search-result summaries rather than full texts. Where that is the case it is said explicitly.
- Sealed test data: no paper reporting 'Momotaro' ethylene time courses was opened. Bibliographic entries only:
  - Nguyen, Nakano, Maezawa et al. (2006). Tomato ('Momotaro') ethylene/ripening study. **Not read (sealed test data).**
  - Win Win Myint, Motonaga et al. (2001). Tomato ('Momotaro') ethylene/ripening study. **Not read (sealed test data).**
  - Two further Japanese tomato papers surfaced in searches and were deliberately **not opened**, because their cultivar is unknown and they might contain sealed 'Momotaro' data: Ciptaningtyas et al., ISHS Acta Hortic. 1311 ("sigmoid model of colour vs cumulative ethylene") — https://ishs.org/ishs-article/1311_11/ ; and "Modeling the metachronous ripening pattern of mature green tomato as affected by cultivar and storage temperature", Scientific Reports 2022 — https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9114344/ . Screen the cultivar before anyone uses them, and do not use their results until then.
- One WebFetch of a KU Leuven repository PDF (161 pages, probably a thesis on growing season and tomato ethylene) was saved automatically by the fetch tool to its own cache on C: (`C:\Users\cslha\.claude\projects\...\tool-results\webfetch-1796959210470-mv1ls1.pdf`). Nothing else was downloaded, and that PDF could not be decoded or read.

---

## 1. Mechanistic and semi-mechanistic ethylene models (System 1/2 autocatalysis, ACC synthase/oxidase kinetics, Tijskens/Schouten/van Kooten colour kinetics, time-temperature approaches)

### Takeaway
There are three families of mechanistic alternatives: (a) detailed biosynthesis-pathway kinetic models (Génard & Gouble's ETHY for peach; Van de Poel et al.'s tomato pathway model and a 2024 tomato biosynthesis-plus-signalling model). These have many states and parameters and are calibrated on transcript, protein, enzyme and metabolite data. (b) Compact Gwanpua-style autocatalytic models with Michaelis-Menten and Arrhenius terms. (c) The Wageningen/Leuven "biological age" and enzyme-precursor kinetic models for tomato colour (Tijskens, Schouten, van Kooten, Hertog), which put temperature into one Arrhenius rate, or into a real-time to physiological-time conversion. With 154 digitised ethylene-only points, only (b) and (c) are identifiable. Family (a) is useful as a source of structure, not as something to fit.

### Cited Findings
**Pathway-level ACS/ACO models**
- ETHY (Génard & Gouble, 2005, *Plant Physiology*) is a simulation model of climacteric ethylene emission tested on peach. ATP supplies the pathway, and ACC synthase (ACS) and ACC oxidase (ACO) regulate it. It covers the Yang cycle, respiration, MACC formation, ACS/ACO regulation, dilution by growth and release of ethylene to the atmosphere. Autocatalysis is represented as ethylene up-regulating ACS and ACO. — [PMC full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401); [HAL record](https://hal.inrae.fr/hal-02673886)
- ETHY was tested against three years of peach data under different leaf:fruit ratios and irrigation regimes. It reproduced the ethylene rise without a respiratory climacteric, and it was **highly sensitive to fruit growth and temperature**. — [HAL record](https://hal.inrae.fr/hal-02673886); [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- ETHY was later embedded in the "Virtual Fruit" model, which adds growth, transpiration, respiration, sugars and acids. — [AGRIS record](https://agris.fao.org/search/es/records/64738cdd68b4c299a3f84b59)
- Van de Poel et al. (2014, *New Phytologist* 202:952–963) built a bottom-up kinetic model of the whole ethylene pathway in tomato fruit. It links gene expression to protein abundance and enzyme activity through development and ripening and was checked against ripening mutants from the literature. It points to (post-)translational regulation of ACO and a strong influence of the MACC side branch. In a companion study, ethylene production shut down at the ACO level while ACS activity kept rising after the ethylene peak. — [search summary of PMC3490579 / PMC4227472 / zendy 10.1111/nph.12685](https://pmc.ncbi.nlm.nih.gov/articles/PMC4227472) (abstract-level only; equations and parameter values not checked)
- A KU Leuven tomato ethylene model was calibrated on omics and metabolic data from on-vine ripening and validated on off-vine (postharvest) ripening. It reportedly predicted ethylene production rate well for both winter- and summer-grown fruit. — [KU Leuven Lirias PDF, "Impact of growing season on ethylene..."](https://lirias.kuleuven.be/retrieve/32921881-b7f1-4751-ad2b-484cb99ac000) (the search summary attributed this to "ETHY". That looks like a conflation: ETHY is the Génard & Gouble peach model. The PDF could not be decoded to confirm.)
- A 2024 bioRxiv preprint presents an integrated kinetic model of ethylene **biosynthesis and signalling** in ripening tomato, covering transcripts, proteins and metabolites, for on-vine ripening and postharvest storage, validated against off-vine ripening data. — [bioRxiv 10.1101/2024.08.26.607967](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf) (full text returned 403; details such as cultivar, parameter count and temperature handling were not checked)

**Compact autocatalytic models with Arrhenius temperature terms**
- Gwanpua, Qian & East (2018, *Postharvest Biol. Technol.*) model autocatalytic ethylene production in 'Hass' avocado with Michaelis-Menten-type kinetics and Arrhenius rate constants, linked to softening and skin colour. The search summary says the model was validated on a sub-dataset. — [ScienceDirect abstract page](https://www.sciencedirect.com/science/article/abs/pii/S0925521417306075) (403 on fetch; validation details not checked)
- A respiration and ethylene model for 'Hass' avocado and feijoa uses Arrhenius relationships for the temperature dependence of the ethylene and respiration parameters. Tested in modified-atmosphere packages, it predicted in-package O2, CO2 and C2H4. — [Int. J. Food Properties, Taylor & Francis](https://www.tandfonline.com/doi/full/10.1080/10942912.2016.1160921)
- The same group fitted ethylene generation with a simple Michaelis-Menten equation (R² > 0.9) and validated it on whole fruit at 8 °C. — [ResearchGate record](https://www.researchgate.net/publication/279656183_Modelling_the_relation_between_ethylene_production_rate_respiration_rate_and_their_influence_on_climacteric_and_non-climacteric_fruits)

**Tijskens / Schouten / van Kooten / Hertog tomato colour kinetics and biological age**
- Tijskens & Evelo (1994) modelled tomato colour at different storage temperatures and harvest maturities with a logistic (sigmoid) function corrected for the fruit's biological age. — [WUR search summary](https://research.wur.nl/en/publications/effects-of-storage-temperature-and-stage-of-ripening-on-rgb-colou)
- Schouten, Huijben, Tijskens & van Kooten (2007) model colour and firmness of truss tomatoes as functions of biological age. Colour depends on the precursor present at harvest and on storage time. — [WUR record](https://research.wur.nl/en/publications/modelling-quality-attributes-of-truss-tomatoes-linking-colour-and/)
- Tijskens' 2004 thesis uses Arrhenius' law for temperature effects throughout. It also contains a generic keeping-quality model and treats biological age as a random variable. — [Tijskens thesis, WUR edepot](https://edepot.wur.nl/121554)
- A probabilistic kinetic model of how biological variation propagates after harvest was built from 'Quest', 'Style' and 'Tradiro' tomatoes stored at **12, 15 and 18 °C**. — [KU Leuven Lirias record](https://lirias.kuleuven.be/1090377)
- Schouten et al. (2014) applied a lycopene-synthesis / chlorophyll-breakdown model to tomatoes held at constant temperatures from 4 to 24 °C and under a stepwise schedule between 4 and 16 °C. Higher temperature raised the lycopene-synthesis rate constant more than the chlorophyll-breakdown constant, so the two processes have different effective activation energies. — [search summary pointing to ISHS 1209_51](https://ishs.org/ishs-article/1209_51/) (fetch returned 429; abstract not checked directly)
- Hertog et al. (2007) handled changing storage temperature by combining a stochastic model with a conversion from real time to **physiological time**, applied to colour of cv. 'Tradiro'. — [CAS catalogue record, "The impact of biological variation on postharvest behaviour: the case of dynamic temperature conditions"](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........4cb6a6d8162093cdf958560b09c4cb7b)
- Hertog, Peppelenbos & Evelo (1998) give a dynamic, generic gas-exchange model with Arrhenius-dependent maximum O2-uptake and CO2-production rates. It covers respiration, not ethylene. — [WUR record](https://research.wur.nl/en/publications/a-dynamic-and-generic-model-of-gas-exchange-of-respiring-produce-)
- Applying the biological-age concept to tomato ('Savior') harvest strategy with Monte Carlo simulation of batch dynamics. — [Frontiers in Plant Science 2017](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2017.00608/pdf)

**Time-temperature (thermal time, Arrhenius time-scaling)**
- In time-temperature superposition (TTS), curves measured at different temperatures are shifted along log-time onto a master curve. The shift factor commonly takes the Arrhenius form ln a_T = (Ea/R)(1/T − 1/T_ref). — [Wikipedia: Time–temperature superposition](https://en.wikipedia.org/wiki/Time%E2%80%93temperature_superposition)
- Postharvest engineering guidance treats Arrhenius as a simple and reasonably accurate description of how rates depend on temperature near room temperature. — [NC State Extension, Postharvest Engineering 1](https://content.ces.ncsu.edu/postharvest-engineering-1-introduction)
- Arrhenius plots of several biological activities in avocado show **breaks**, so one slope may not hold over a wide range (for example near chilling temperatures). — [J. Amer. Soc. Hort. Sci. 109(5):689, via search summary](https://journals.ashs.org/downloadpdf/view/journals/jashs/109/5/article-p689.pdf) (not fetched)
- No source applying formal TTS master curves to horticultural ripening was found. The closest equivalents are Hertog's physiological-time conversion and Tijskens' biological-age Arrhenius scaling (above).

### Inferences
- Family (a), pathway models (ETHY, Van de Poel 2014, the 2024 preprint), needs ACS/ACO activities, ACC/MACC pools or transcripts as calibration data. Fitted to ethylene emission alone they would be badly non-identifiable. Their value here is as structure: for example, they justify a smooth Hill-type positive feedback of ethylene on an "ACS/ACO capacity" state as a replacement for a hard threshold (speculative recommendation).
- The Tijskens/Hertog "biological age / physiological time" approach is the same idea as the Arrhenius-rescaled SITAR axis already in use: one Arrhenius rate converts calendar time to physiological time, and a single curve then describes all temperatures. Its record in tomato colour (12–18 °C, 4–24 °C and stepwise schedules) is the closest published precedent for transferring across temperatures. It suggests the project's comparator is a recognised postharvest method, not an ad hoc one.
- Schouten et al.'s 2014 finding that sub-processes have different temperature sensitivities implies that a single Ea shared by all rate constants (as in a pure time-rescaling) is an approximation. In a five-state model, separate Ea per process would multiply the identifiability problem already seen. Over 15–25 °C, a single Ea (or Q10) is the defensible minimal choice. This is inference, not a tested result.
- Over 15–25 °C the span of 1/T is only about 1.2 × 10⁻⁴ K⁻¹. Ea is therefore estimated from what is effectively a three-point slope and will have a wide interval whatever the model. Weak Ea identifiability is a property of the design, not only of the ODE. An informative prior on Ea or Q10 from the postharvest literature is the standard remedy (inference).

### Gaps
- Full texts of Gwanpua et al. 2018, Van de Poel et al. 2014 and the 2024 bioRxiv model could not be retrieved, so their parameter counts, validation statistics and temperature handling are not confirmed here.
- Classic System 1/System 2 papers were **not verified this session** and should be checked before citing: McMurchie, McGlasson & Eaks (1972, *Nature*) on System 1/2; Barry, Llop-Tous & Grierson (2000, *Plant Physiology*) on ACS/ACO gene expression in the tomato System 1 to 2 transition; Yang & Hoffman (1984, *Annu. Rev. Plant Physiol.*) on the ACC pathway. No compact published ODE that represents System 1 to System 2 switching explicitly *and* is calibrated across temperatures was found.
- No mechanistic model specific to 'Ailsa Craig' or 'Micro-Tom' with a temperature dependence for ethylene was found.

---

## 2. Phenomenological curve models (logistic/Gompertz/log-normal peaks, lag-plus-peak, SITAR / shape-invariant models, TTS, Bayesian hierarchical nonlinear models, GP time warping) and the hardest-to-beat baseline for a new temperature

### Takeaway
For a cold-start prediction at an unseen temperature, a shape-invariant mean curve on an Arrhenius (or Q10) rescaled time axis is very hard to beat. That is SITAR's mean curve, equivalent to a TTS master curve or a Tijskens physiological-time curve. With three temperatures, the only information that transfers across temperatures is how timing (and possibly peak width) scales with T, and this model spends its parameters exactly there. A parametric peak (four-parameter log-normal or Gompertz-derivative peak plus baseline), with peak time and width tied to temperature through one Arrhenius factor, is a lower-variance variant worth adding. GP warping and fully Bayesian hierarchical versions add little for cold-start prediction unless the warp is itself parameterised by temperature, in which case they reduce to the same structure.

### Cited Findings
- SITAR (Cole, Donaldson & Ben-Shlomo 2010, *Int. J. Epidemiol.* 39:1558–1566) is a shape-invariant mixed model: a regression B-spline mean curve plus subject-level random effects for **size** (vertical shift), **tempo** (horizontal shift) and **velocity** (time-axis scaling). In its height data it explained 99% of variance (residual SD 6–7 mm), matching individually fitted Preece-Baines curves. — [Bristol research portal](https://research-information.bris.ac.uk/en/publications/sitar-a-useful-instrument-for-growth-curve-analysis/); [HAL](https://hal.archives-ouvertes.fr/hal-00609750)
- SITAR was motivated by Beath (2007) and is related to Lindstrom (1995) self-modelling nonlinear mixed models. It is implemented in the R package `sitar` (maintained by T. Cole, v1.5.0). — [CRAN sitar reference manual](https://cran.r-project.org/web/packages/sitar/refman/sitar.html); [sitar package docs](https://search.r-project.org/CRAN/refmans/sitar/html/sitar-package.html)
- Bayesian function registration places a GP prior on warping functions and samples with MCMC (Lu, Herbei & Kurtek, with later extensions). — [arXiv 2410.15421](https://arxiv.org/html/2410.15421v1); [NSF PAR](https://par.nsf.gov/servlets/purl/10444823)
- Ma, Zhou & Wu (2022) model warping functions as a stochastic process by mapping warps to a Hilbert space and placing a GP there. — [arXiv 2201.09970](https://ar5iv.labs.arxiv.org/html/2201.09970)
- An adapted variational-Bayes approach models each warp as the integral of the exponential of a GP, which keeps it monotone. — [arXiv 1502.00552](https://arxiv.org/pdf/1502.00552)
- Fu & Heckman's model-based registration has the form y_ij = f(h_i(t_ij)) + x_i(t_ij) + ε_ij (common shape, random warp, plus an unaligned GP deviation) and notes Brumback & Lindstrom's link between basis coefficients and Gaussian warping effects. — [arXiv 1712.07265](https://arxiv.org/pdf/1712.07265v2)
- Logistic, three-parameter logistic, Michaelis-Menten and Gompertz models are standard for fruit growth. Comparisons pick different winners for different variables (logistic lowest MSE in one peach study; Gompertz parameters separated pistachio cultivars; double-Gompertz or logistic+Gompertz forms best for two-phase growth). — [Redalyc, peach growth models](https://www.redalyc.org/journal/339/33952909008/html); [DOAJ, HortScience 2021](https://doaj.org/article/01ccabf5edbf484cb369a92631b4c0bd); [SciELO](https://scielo.br/j/rbf/a/Y5fNRtYMXHfcVDpCjwGLSdd/?lang=en)
- No study fitting a log-normal (or gamma-shaped) peak function specifically to climacteric ethylene time courses was found.

### Inferences
- **Parameter counts (from model definitions, inference):**
  - SITAR with shift + size only, as in the project: spline mean curve (df ≈ 4–6) + 2 fixed offsets + 2 random-effect SDs (+1 correlation) + residual SD ≈ 8–11 parameters. Arrhenius rescaling adds Ea (1).
  - Parametric peak on log scale (baseline, peak height, log-peak-time, width): 4 per curve. With a shared shape, one Arrhenius factor on time and random height, ≈ 6–7 parameters overall.
  - Lindstrom–Bates shape-invariant model (nlme): same count as SITAR but with a parametric mean curve.
  - Gwanpua-type five-state ODE: typically 10+ rate/Km/initial-condition parameters plus Ea values.
- **Scoring interaction:** the project's shape score centres log(y+0.1) per series, so vertical size has no effect on the score. Everything the comparator can gain comes from timing and width. A shape-invariant model with an Arrhenius time scale is in effect optimised for that metric, which is why it is likely the hardest baseline. An honest mechanistic win requires the ODE to predict *peak shape changes* with temperature (e.g., broader or lower peaks at 15 °C) that a pure time-rescaling cannot. This is speculation to be tested, not an established result.
- **Recommended additional baselines (ordered by how hard they likely are to beat, inference):**
  1. Pooled shape-invariant curve on Arrhenius time (current SITAR) with Ea fixed from a literature Q10 (e.g., Q10 ≈ 2–3). This removes the weakly identified parameter and tests whether fitting Ea helps at all.
  2. Parametric log-normal or Gompertz-derivative peak with shared shape and an Arrhenius time factor. It has fewer degrees of freedom than a spline, so it may extrapolate better to 15 °C or 25 °C.
  3. "Nearest-temperature curve, time-rescaled by Q10": almost free to compute, and a sanity floor.
  4. A naive pooled mean curve on calendar time (no temperature effect): the floor that shows temperature information is used at all.
- **Bayesian hierarchical nonlinear model** (e.g., brms/Stan version of the parametric peak with partial pooling over experiments and a prior on Ea) is the principled way to propagate the Ea uncertainty into predictive intervals for a new temperature. With one lab and three temperatures, the prior will dominate Ea. That is acceptable as long as it is stated.
- **GP time warping:** for a cold-start series there is no data to estimate its warp, so the prediction falls back to the warp prior. That prior has to be a function of temperature, which turns it back into the Arrhenius shift. GP registration is useful for *describing* curves, not clearly for this cold-start prediction (inference).

### Gaps
- Lindstrom & Bates (1988/1990, *Biometrics*) and Kneip & Gasser (1988) on shape-invariant / self-modelling regression were not fetched. Cite from the `sitar` docs or verify separately.
- No published head-to-head comparison of SITAR-type models against mechanistic models for ethylene (or any postharvest variable) was found.

---

## 3. Hybrid approaches (universal differential equations, physics-informed models): justified with ~150 points?

### Takeaway
The UDE literature advertises small-data use, but recent analyses show identifiability and noise problems even for simple systems. With 154 digitised points from one lab at three temperatures, a neural term would be fitted mostly to between-curve differences that the cold-start metric cannot reward. A UDE is not justified under the project's "demonstrated need" rule. The cheaper, legitimate "hybrid" step is to replace non-smooth thresholds with smooth Hill or softplus terms.

### Cited Findings
- Rackauckas et al. (UDEs for scientific machine learning) present UDEs as adding learnable components to mechanistic models to reconcile data with simplified models **without requiring big data**, and contrast them with PINNs. — [arXiv 2001.04385](https://arxiv.org/abs/2001.04385v3)
- Loman & Baker split UDE identifiability into parametric (mechanistic part) and functional (learned part), and structural vs practical. They find that turning a mechanistic model into a UDE can sometimes change identifiability remarkably little. Their study covers chemical reaction network ODEs. — [arXiv 2510.14140](https://arxiv.org/pdf/2510.14140)
- Chesebro, Rackauckas et al. (PEM-UDE) address equation discovery from limited, noisy observations and report that preserving the zero-loss set does not guarantee unique structural identifiability. — [PRX Intelligence](https://journals.aps.org/prxintelligence/pdf/10.1103/xtb5-mlc8)
- Podina et al. (ICML 2023) state that UDEs are not robust to noise and need a lot of data, and that SINDy, used in the original UDE work, does not reliably recover the true mechanism. — [PMLR v202](https://proceedings.mlr.press/v202/podina23a/podina23a.pdf)
- No study applying UDEs or PINNs to fruit ethylene or ripening time courses was found.

### Inferences
- With ~30–50 points per temperature and digitising error, a neural correction term would have more effective degrees of freedom than the Arrhenius time-scale structure that is supposed to carry the temperature transfer. It would most likely overfit, and on a cold-start temperature it could not be checked with fewer than 3 held-out temperatures (inference).
- If a hybrid is ever tried, the defensible form is a *very* low-dimensional learned function of a single state (for example a monotone 1-D spline for the autocatalytic feedback), with leave-one-temperature-out validation. That is effectively a semi-parametric mechanistic model, not a neural model (speculation).

### Gaps
- No postharvest-specific evidence was found, for or against UDEs.

---

## 4. Evidence on predictive accuracy across temperatures (held-out temperatures, cultivars or labs)

### Takeaway
Published evidence for transfer to a held-out temperature is thin and mostly about **colour**, not ethylene. It comes from the Wageningen/Leuven tomato colour models (validation on another cultivar or experiment, stepwise temperatures) and from validation sub-datasets in avocado. No study was found that trained an ethylene time-course model on some constant temperatures and reported error on a held-out constant temperature or an independent lab. The project's leave-one-temperature-out design would therefore be more stringent than most of the literature (inference).

### Cited Findings
- Lana, Tijskens & van Kooten (2005/2006) fitted an RGB colour model for fresh-cut tomato to storage temperature, ripening stage and time, and **validated it on data from another experiment with another cultivar ('Durinta')** over a wider maturity range. Validation statistics are not in the snippet. — [WUR record](https://research.wur.nl/en/publications/modelling-rgb-colour-aspects-and-translucency-of-fresh-cut-tomato); [IIF-IIR record](https://iifiir.org/en/fridoc/modelling-colour-of-tomatoes-during-postharvest-storage-101134)
- Tijskens, Schouten, van Kooten & Lana: tomato slices at 5, 9 and 13 °C; with the same precursor amount, temperature had only a minor effect on the rate constant, and the model explained >97% of variance in **mean** data (a fit, not out-of-sample). — [search summary, IIF-IIR / WUR records](https://iifiir.org/en/fridoc/modelling-colour-of-tomatoes-advantage-of-multiple-nonlinear-regression-14289)
- Schouten et al. (2014): constant 4–24 °C plus a stepwise 4↔16 °C schedule for lycopene/chlorophyll kinetics in tomato. — [ISHS 1209_51 (via search summary)](https://ishs.org/ishs-article/1209_51/)
- Hertog et al. (2007): a physiological-time conversion handles dynamic temperature for tomato colour ('Tradiro'). The results shown are on the authors' own data. — [CAS catalogue record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........4cb6a6d8162093cdf958560b09c4cb7b)
- Gwanpua et al. (2018): avocado ethylene/quality model reportedly validated on a sub-dataset. — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0925521417306075)
- Avocado/feijoa Arrhenius respiration-ethylene model validated by predicting gas composition in MAP packages. — [Taylor & Francis](https://www.tandfonline.com/doi/full/10.1080/10942912.2016.1160921)
- KU Leuven tomato ethylene model: calibrated on-vine, validated off-vine and across winter/summer growing seasons. This is transfer across seasons and conditions, not across storage temperatures. — [KU Leuven Lirias PDF](https://lirias.kuleuven.be/retrieve/32921881-b7f1-4751-ad2b-484cb99ac000)
- ETHY: validated on peach over three years and several cultural treatments; highly sensitive to temperature. — [HAL](https://hal.inrae.fr/hal-02673886)
- A literature search for a Hertog-type tomato **ethylene** model independently validated under dynamic temperature found none. The kiwifruit softening model of Hertog et al. (2016), covering a range of temperatures and exogenous ethylene, is the closest, but it was not retrieved. — [search summary; Massey thesis listing](https://mro.massey.ac.nz/bitstreams/5b734440-0573-4858-a87c-47357ea00b37/download)

### Inferences
- Most "validation" in this literature uses different batches or experiments under the same or overlapping temperature ranges, or dynamic schedules inside the calibrated range. True extrapolation to an unseen constant temperature (especially the 15 °C or 25 °C edge of a 15–25 °C design) is rarely reported. Leave-one-temperature-out results for the middle temperature (20 °C, interpolation) and the edges (extrapolation) should be reported separately (inference).
- Since colour models transfer reasonably across tomato cultivars and experiments via a single Arrhenius or physiological-time scale, a reasonable prior expectation is that the SITAR/TTS comparator will transfer about as well as the ODE for timing. The ODE's possible advantage is limited to temperature-dependent shape changes (inference, untested).

### Gaps
- No quantitative out-of-sample error (RMSE on log ethylene, or equivalent) for a held-out storage temperature was found in any ethylene study. That would need full-text access to Gwanpua 2018, Van de Poel's tomato work and the 2024 preprint.
- No inter-laboratory validation of a climacteric ethylene model was found.
- Two potentially relevant Japanese tomato temperature/ethylene papers (ISHS 1311_11; Sci. Rep. 2022, PMC9114344) were deliberately left unopened pending a sealed-data cultivar check (see scope notes).
