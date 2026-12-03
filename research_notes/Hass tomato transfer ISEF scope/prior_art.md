# Prior art: physics-structured (and hybrid physics + ML) ethylene ripening models, transfer across temperatures and species (Hass avocado to Ailsa Craig tomato)

Research date: 2026-12-03. About 16 search/fetch calls. Most papers were checked at the bibliographic/abstract level only (title, authors, year, venue, DOI from catalogue or publisher pages). Full texts were mostly not read, so equations and parameter values are NOT verified here. Before citing anything in an ISEF paper, open the DOI and confirm it yourself.

Note on the name: the 2018 avocado paper's first author is **Andrew R. East**, not Gwanpua. Gwanpua is third author. Cite it as "East, Qian & Gwanpua (2018)", not "Gwanpua et al. 2018". Getting this wrong at ISEF would look like the citation was never checked.

## 1. The 2018 Hass avocado ethylene model: structure, validation, follow-ups, other fruit

### Takeaway
The model is East, Qian & Gwanpua (2018), Postharvest Biology and Technology 136:12-22, DOI 10.1016/j.postharvbio.2017.10.002. It couples autocatalytic ethylene production to enzyme-mediated softening and skin colour change. It includes exogenous ethylene via a diffusion term and temperature via Arrhenius. It was calibrated on 5, 10 and 20 °C × air/1/10 µL L⁻¹ ethylene and validated on a held-back sub-dataset of the same experiment. I found no paper applying it to another species.

### Cited Findings
- Title "Modelling ethylene regulated changes in 'Hass' avocado quality"; authors Andrew R. East, Zhiqing Qian, Sunny George Gwanpua; Postharvest Biology and Technology 136:12-22 (2018); DOI 10.1016/j.postharvbio.2017.10.002 — [CAS library catalogue record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........22cf99b3a583f2d12a4558f2d4428872)
- Structure (from the abstract): a mathematical model of autocatalytic ethylene production, coupled to softening and colour models. Exogenous ethylene enters via a diffusion term, and temperature dependence is via the Arrhenius equation — [CAS catalogue record / abstract](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........22cf99b3a583f2d12a4558f2d4428872)
- Calibration data: ethylene efflux, firmness and skin hue of 'Hass' avocados stored at 5, 10 or 20 °C in air or in 1 or 10 µL L⁻¹ ethylene. Ethylene affected softening more strongly than colour. The Michaelis-Menten constant for ethylene regulation of the softening enzyme was about 15× larger than for the colour-degrading enzymes. The model was "successfully validated on a sub-dataset" — [CAS catalogue record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........22cf99b3a583f2d12a4558f2d4428872)
- A later Chilean study cites the model as describing skin colour change linked to autocatalytic ethylene production and its dependence on temperature and exogenous ethylene, while ignoring avocado's high biological variability — [Revista Chapingo Serie Horticultura (SciELO México)](https://www.scielo.org.mx/pdf/rcsh/v31/2007-4034-rcsh-31-e25003-es.pdf)
- Related work from the same group: Tongonya, Gwanpua & East propose the Hill equation for ethylene concentration effects on postharvest softening. It is not avocado-specific (surfaced in search; full record not opened) — [Massey Research Online](https://mro.massey.ac.nz/server/api/core/bitstreams/48a9cdaf-9cf4-4d43-bbf2-df349a070b47/content)
- Lineage: Gwanpua et al. (2013) built a kinetic model of apple firmness decay for three cultivars as a function of time, temperature, CA conditions and endogenous ethylene. Hertog et al. (2016) modified it to predict kiwifruit firmness under exogenous ethylene — [WUR edepot (citing text)](https://edepot.wur.nl/676988)

### Inferences
- The avocado model belongs to a family of KU Leuven/Massey "ethylene-regulated enzyme" kinetic models (apple 2013 → kiwifruit 2016 → avocado 2018). The model structure has already been re-fitted across species (apple → kiwifruit) by refitting parameters. What has not been tested is transfer of fitted parameters, or of the structure plus ML corrections.
- The "validation on a sub-dataset" comes from the same lab, cultivar and temperatures. It is not a held-out-temperature test. Whether each temperature was held out in turn needs the full text.

### Gaps
- Full equations, parameter values, and the exact split used for validation are unverified; the full text was not read.
- I could not get a complete forward-citation list (Google Scholar/Scopus "cited by" was not accessible). The Chilean 2020 firmness/batch paper (ci2ma.udec.cl pp20-30) could not be read: the PDF fetch returned an image only.

## 2. Mechanistic tomato ripening/ethylene models: which predict ethylene vs colour vs firmness

### Takeaway
Tomato models split cleanly into two camps. Ethylene-biochemistry models (Van de Poel 2012/2014, the 2024 bioRxiv model) predict ethylene and pathway intermediates but not colour or firmness. Quality-kinetics models (Tijskens, Schouten, Lana) predict colour and firmness as functions of temperature and "biological age", with no explicit ethylene state. No verified tomato model couples ethylene to colour and firmness the way the avocado model does.

### Cited Findings
- Van de Poel B., Bulens I., Markoula A., Hertog M.L.A.T.M., et al. (2012) Plant Physiology 160:1498-1514. This is an ethylene-biosynthesis profiling study of tomato during development, climacteric ripening and postharvest; it is not itself a kinetic model. It found ethylene biosynthesis shuts down after ripening and the Yang cycle is highly active post-climacteric — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- The actual kinetic model: Van de Poel B., Bulens I., Hertog M.L.A.T.M., Nicolai B.M., Geeraerd A.H. (2014) "A transcriptomics-based kinetic model for ethylene biosynthesis in tomato (Solanum lycopersicum) fruit: development, validation and exploration of novel regulatory mechanisms", New Phytologist 202(3):952-963, DOI 10.1111/nph.12685. It covers the whole ethylene biosynthesis pathway and was validated against several ripening mutants. It suggests the MACC side branch strongly affects ethylene output — [Zendy record](https://zendy.io/title/10.1111/nph.12685); [British Library record](https://eld.bl.uk/catalog/100024822358_0x000001)
- Per search summary, that model was calibrated on on-vine data and validated on off-vine postharvest data, and the authors state the structure is transferable to other tomato cultivars. This is transfer across cultivars, not species (summary; confirm in full text) — [KU Leuven Lirias](https://lirias.kuleuven.be/retrieve/32921881-b7f1-4751-ad2b-484cb99ac000)
- "Kinetic modeling of ethylene biosynthesis and signaling pathways in ripening tomato fruit" (bioRxiv, 2024, DOI 10.1101/2024.08.26.607967) is an integrated transcript/protein/metabolite model. It notes the 2014 model lacked protein-level links. Authors not verified (page returned 403); I did not find a peer-reviewed version — [bioRxiv PDF](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf)
- Tijskens & Evelo (1994): tomato colour at different storage temperatures and maturity stages via a logistic function with a biological-age correction. Prediction accuracy depends strongly on maturity stage — [IIR FRIDOC record](https://iifiir.org/en/fridoc/modelling-colour-of-tomatoes-during-postharvest-storage-101134)
- Schouten et al. (2007) "Modelling quality attributes of truss tomatoes: Linking colour and firmness maturity": colour is modelled from colour precursor at harvest, colour at harvest and storage time. Once synchronised, colour measurements may suffice to assess quality — [WUR research record](https://research.wur.nl/en/publications/modelling-quality-attributes-of-truss-tomatoes-linking-colour-and/)
- Schouten et al. (2014, per search summary): tomatoes stored at constant 4-24 °C or stepwise 4-16 °C, with chlorophyll breakdown and lycopene synthesis modelled vs temperature and tomato type. This is a variable-temperature test of a colour model; I did not verify the exact citation — [Lirias](https://lirias.kuleuven.be/1090377)
- Lana, Tijskens & van Kooten (2006-07): fresh-cut tomato RGB colour as a first-order variable part plus a fixed part, about 95% variance accounted for. Temperature had only a minor effect on the rate constant — [WUR record](https://research.wur.nl/en/publications/effects-of-storage-temperature-and-stage-of-ripening-on-rgb-colou); [WUR record 2](https://research.wur.nl/en/publications/modelling-rgb-colour-aspects-and-translucency-of-fresh-cut-tomato)
- Génard "Virtual Fruit": a process-based fruit quality model combining growth, respiration, sugars/acids, ethylene and cracking sub-models — [HAL INRAE](https://hal.inrae.fr/hal-02747652v1); [ISHS Acta Hort. 957_17](https://ishs.org/ishs-article/957_17/)
- Its ethylene module ETHY (ACS/ACO-regulated climacteric emission) was built and tested on **peach**, not tomato — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)

### Inferences
- A tomato target dataset for the transfer study has to provide ethylene plus colour (hue or a*) plus firmness time courses at more than one temperature. The tomato colour-kinetics papers suggest colour data across temperatures exists. Joint ethylene+colour+firmness series for Ailsa Craig may be scarce.
- Because the Tijskens/Schouten models include a "biological age"/maturity-at-harvest state, any transfer to tomato must handle initial maturity (breaker vs mature green). This is a known source of error the literature itself names.

### Gaps
- I did not find a public Ailsa Craig dataset with ethylene + colour + firmness at several temperatures. Ailsa Craig was not specifically searched for and needs checking (it is the wild-type background for many ripening mutants, e.g. rin/Nr/Cnr, so ethylene series likely exist).
- Arrhenius/thermal-time tomato shelf-life papers were not individually verified.

## 3. Hybrid / UDE / PINN models in postharvest science (2019-2026) and ML shelf-life prediction

### Takeaway
Hybrid physics + ML for fruit quality is very new. The closest is Guo et al. (2026, PBT), a kinetics-informed NN (scientific ML) for tomato visual quality, which tests temporal (not temperature) extrapolation. I found no UDE, neural-ODE or PINN applied to ethylene-driven ripening of any fruit. Black-box ML shelf-life work on avocado and tomato mostly treats temperature as a fixed scenario or an input feature, not something to extrapolate to.

### Cited Findings
- Guo X., Harbers C.J., Heuer H.E.J.M., Min Q., Liu Y., Woltering E.J., Marcelis L.F.M., van der Sman R.G.M. (2026) "A generic scientific machine learning framework for fruit and vegetable quality prediction", Postharvest Biology and Technology 234:114103, DOI 10.1016/j.postharvbio.2025.114103. Proof of concept on synthetic decay data plus a case study on greenhouse tomato overall visual quality. "Incorporating kinetic knowledge directly into the neural network improves predictive accuracy and temporal extrapolation" — [WUR research record](https://research.wur.nl/en/publications/a-generic-scientific-machine-learning-framework-for-fruit-and-veg/); [ScienceDirect](https://sciencedirect.com/science/article/pii/S092552142500715X)
- Per search summary, the hybrid (KiNN) in that tomato study used only time after harvest as the postharvest predictor, so it does not test temperature extrapolation (confirm in the full text) — [ScienceDirect](https://sciencedirect.com/science/article/pii/S092552142500715X)
- Physics-guided network built on Fick's second law for postharvest quality, tested on cucumbers and mushrooms (J. Agric. Biol. Environ. Stat., 2024) — [Springer s13253-024-00643-9](https://link.springer.com/article/10.1007/s13253-024-00643-9)
- PINN for oil palm fruit ripeness classification with a colour index tied to chlorophyll loss (Electronics 15:671, 2026). This is classification, not kinetics — [MDPI](https://www.mdpi.com/2079-9292/15/3/671)
- Hybrid phenology model (arXiv 2501.16848, 2025): replaces a temperature-response component of a mechanistic dormancy model with a learnable function. It beat mechanistic baselines but was under-constrained, so the learned response was not guaranteed biologically plausible. This is a direct analogue and warning for "ODE + ML terms" — [arXiv 2501.16848](https://arxiv.org/pdf/2501.16848)
- Hass avocado CNN shelf-life (AlexNet/ResNet-18) on images: mean deviation 0.96 days from actual shelf life — [PMC11049431](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11049431/)
- Tomato e-nose + colour + weight fusion (Chemosensors 13(7):255, 2025, Hohenheim). kNN regression MAE 0.841 days for storage days. Temperature handled via defined storage scenarios — [MDPI Chemosensors](https://www.mdpi.com/2227-9040/13/7/255)
- Cherry tomato e-nose/e-tongue SVR shelf life at 4 and 25 °C (Analytical Methods, 2014) — [RSC](https://pubs.rsc.org/en/Content/ArticleLanding/2014/AY/C3AY42145G)
- Review: ML for extending/regulating fruit and vegetable shelf life; notes kinetic-equation approaches as the alternative paradigm — [PMC11475079](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11475079/)
- Review: AI for shelf-life prediction of food products, challenges (2025) — [Sheffield Hallam SHURA](https://shura.shu.ac.uk/35252/)
- Mechanistic (non-ML) orange digital twin predicting mass loss, chilling injury and remaining shelf life — [PMC11194267](https://pmc.ncbi.nlm.nih.gov/articles/PMC11194267/)
- No ripening/ethylene UDE or neural-ODE paper was found. The closest crop example is a Bayesian neural ODE for greenhouse lettuce — [arXiv 2407.02223](https://arxiv.org/html/2407.02223v1)

### Inferences
- An "East et al. ODE + ML residual terms" (UDE-style) model for ripening appears not to exist in the literature as of Dec 2026, based on searches across PBT, arXiv and general web. This is absence of evidence from about 16 queries, not proof.
- Guo et al. (2026) is the paper to position against: it shows kinetic-informed NNs extrapolate in time. Your project would test extrapolation in temperature and species, which they did not.

### Gaps
- Not searched exhaustively: hyperspectral avocado dry-matter/ripeness ML; Cranfield (Terry, Alamar) avocado ripening ML; Scopus forward citations of Guo et al. 2026.

## 4. Studies testing transfer across species or across temperatures (held-out temperature, cross-lab)

### Takeaway
Structure reuse across species with refitted parameters is common (apple → kiwifruit → avocado → mango). Cross-cultivar validation exists (tomato ethylene model; mango Keitt/Kent). Zero-shot cross-species transfer exists only for image-based deep learning classifiers. I found no study that transfers a fitted ethylene/quality ODE (with or without ML) from one species to another, and none using leave-one-temperature-out or leave-one-lab-out validation for a ripening model.

### Cited Findings
- "Zero-shot transfer learned generic AI models for prediction of optimally ripe climacteric fruits", Scientific Reports (2023). Image classifiers trained on some climacteric fruits (e.g. banana, mango) were tested on others including avocado, with widely varying accuracy. Not a mechanistic model — [Nature Sci Rep](https://www.nature.com/articles/s41598-023-34527-8); [PMC10163227](https://pmc.ncbi.nlm.nih.gov/articles/PMC10163227)
- A respiration/ethylene generation model for 'Hass' avocado and feijoa, applied to modified-atmosphere packaging, was described as made for many climacteric fruits but validated on avocado MAP only. Gas exchange only, not ripening quality (ResearchGate record; check publisher version) — [ResearchGate](https://www.researchgate.net/publication/298424740_Respiration_and_Ethylene_Generation_Modeling_of_'Hass'_Avocado_and_Feijoa_Fruits_and_Application_in_Modified_Atmosphere_Packaging)
- Mango softening kinetic model accounting for temperature and ethylene, parameters for 'Keitt' and 'Kent'. Only a partial set of 'Kent' parameters could be estimated from the initial data. Frontiers in Plant Science (2018), DOI 10.3389/fpls.2018.01647. Authors not verified (the fetch failed) — [Frontiers](https://dx.doi.org/10.3389/fpls.2018.01647)
- Species differences: banana appears to have ethylene-synthesis mechanisms insensitive to inhibition of ethylene perception that differ from tomato, so one ethylene model may need species-specific terms (Frontiers in Plant Science 2017, 10.3389/fpls.2017.00603; search summary) — [Frontiers PDF](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2017.00603/pdf)
- Apple → kiwifruit structure reuse (Gwanpua 2013 → Hertog 2016) — [WUR edepot](https://edepot.wur.nl/676988)

### Inferences
- Cross-species transfer of a mechanistic ripening model with frozen versus refitted parameters, compared against black-box ML on held-out temperatures, appears untested. That is the open core of the question.
- Tomato and avocado differ physiologically. Avocado does not ripen on the tree, and Ailsa Craig tomato data are usually from mature-green or breaker harvest. So "transfer" should be defined as structure transfer plus partial refit (e.g. refit only a few rate constants), not zero-shot. Otherwise failure is guaranteed and uninformative.

### Gaps
- No leave-one-lab-out / cross-study validation paper in postharvest ripening modelling was found. That may be genuinely absent, or just not surfaced in these searches.

## 5. Known critiques: identifiability and ethylene measurement heterogeneity

### Takeaway
Identifiability is a recognized problem for postharvest kinetic models (e.g. partial parameter sets for mango 'Kent'). For hybrid UDE models, a 2025 arXiv paper formalizes "functional identifiability", which is directly relevant to "ODE + ML terms". I found no source quantifying between-lab ethylene measurement heterogeneity.

### Cited Findings
- Practical vs structural identifiability: lack of identifiability does not mean estimation fails, but some estimates may be meaningless (plant growth models, 2024) — [PMC10860401](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10860401/)
- Practical identifiability analysis of respiration-rate models (exponential, Michaelis-Menten) for MAP of fresh produce, Inverse Problems in Science and Engineering (2020). Authors not verified — [Taylor & Francis DOI 10.1080/17415977.2020.1717488](https://informahealthcare.com/doi/full/10.1080/17415977.2020.1717488)
- "Functional and parametric identifiability for universal differential equations" (arXiv 2510.14140, 2025). Relevant to whether learned ML terms can be separated from mechanistic parameters — [arXiv 2510.14140](https://arxiv.org/pdf/2510.14140)
- Hybrid model under-constraint (learned temperature response not guaranteed plausible) — [arXiv 2501.16848](https://arxiv.org/pdf/2501.16848)
- Avocado biological variability is ignored by the 2018 model (critique) — [SciELO México](https://www.scielo.org.mx/pdf/rcsh/v31/2007-4034-rcsh-31-e25003-es.pdf)

### Inferences
- A project that adds ML terms to the East model should report identifiability: profile likelihood or parameter correlations for the ODE parameters with and without the NN term. A flexible NN can absorb the mechanistic terms and make the "physics" decorative.

### Gaps
- No citable source found on inter-lab ethylene measurement variability (GC vs laser photoacoustic vs electrochemical sensors, per-kg vs per-fruit units). Search specifically before claiming it.

## 6. Verdict: open, partly done, or done?

### Takeaway
**Partly done, with the specific combination open.** The pieces exist: the avocado ethylene/firmness/colour ODE (2018), tomato ethylene kinetic models (2014) and colour kinetics (1994-2014), and kinetics-informed NNs for tomato quality (2026, temporal extrapolation only). No verified paper (a) adds ML terms to the East et al. ODE, (b) tests held-out-temperature extrapolation of a hybrid ripening model against black-box ML, or (c) transfers a fitted ripening ODE from avocado to tomato.

### Cited Findings
- Closest papers to cite as "what's been done":
  1. East, Qian & Gwanpua 2018, PBT, 10.1016/j.postharvbio.2017.10.002 (base model; same-experiment validation) — [record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........22cf99b3a583f2d12a4558f2d4428872)
  2. Guo et al. 2026, PBT 234:114103, 10.1016/j.postharvbio.2025.114103 (kinetic + NN, tomato, temporal extrapolation) — [WUR](https://research.wur.nl/en/publications/a-generic-scientific-machine-learning-framework-for-fruit-and-veg/)
  3. Van de Poel et al. 2014, New Phytologist, 10.1111/nph.12685 (tomato ethylene kinetics; cross-cultivar) — [Zendy](https://zendy.io/title/10.1111/nph.12685)
  4. Schouten et al. 2007 / Tijskens & Evelo 1994 (tomato colour vs temperature) — [WUR](https://research.wur.nl/en/publications/modelling-quality-attributes-of-truss-tomatoes-linking-colour-and/); [IIR](https://iifiir.org/en/fridoc/modelling-colour-of-tomatoes-during-postharvest-storage-101134)
  5. Zero-shot cross-fruit image models, Sci Rep 2023 (cross-species transfer, but black-box) — [Nature](https://www.nature.com/articles/s41598-023-34527-8)
- Gaps the literature itself names (quotable for a "stated gap"): Guo et al. claim kinetic knowledge improves temporal extrapolation, which leaves temperature and species extrapolation untested — [WUR](https://research.wur.nl/en/publications/a-generic-scientific-machine-learning-framework-for-fruit-and-veg/). The 2018 avocado model ignores biological variability — [SciELO](https://www.scielo.org.mx/pdf/rcsh/v31/2007-4034-rcsh-31-e25003-es.pdf). Hybrid models with learned temperature responses can be under-constrained — [arXiv 2501.16848](https://arxiv.org/pdf/2501.16848)

### Inferences
- A defensible gap statement for a high-school project: "Kinetics-informed neural networks have been shown to improve temporal extrapolation of produce quality (Guo et al., 2026), and ethylene-regulated ODE models fit avocado ripening across 5-20 °C (East et al., 2018). Whether such physics structure improves extrapolation to unseen storage temperatures, or to a different climacteric species, relative to black-box ML has not, to our knowledge, been tested."
- Keep the claim narrow, use "to our knowledge", and show the search method (databases, queries, date).
- Feasibility risk: the project depends on obtaining raw time-series data (avocado from the 2018 paper's authors or supplements; Ailsa Craig tomato with ethylene + colour + firmness at several temperatures). Confirm data availability before committing.

### Gaps
- Forward citations of East et al. 2018 and Guo et al. 2026 were not exhaustively checked (Scopus/Google Scholar inaccessible here). A 2026 paper doing exactly this could exist unseen. Run a "cited by" check on both before finalizing.
- Data availability for both species is unverified.
