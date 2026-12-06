# The postharvest modelling field around the Hass ML project: mechanistic, ML, hybrid and digital-twin ripening models, open data, stated future work, and where the project is novel

Compiled 6 Dec 2026. This extends `../Repurposing ML for Hass ripening/avocado_ml_applications.md` and does not repeat it. Image, NIR and hyperspectral ripeness ML is covered there. Hernández 2021, Ochoa-Ascencio 2009, the Tijskens keeping-quality family, the van der Sman 2026 PINN and Guo 2026 SciML abstracts are covered in `../Research-ready Hass cold storage/storage_models_and_novelty.md` and `../Hass tomato transfer ISEF scope/prior_art.md`. Repository sweeps for tomato are in `../Tomato cultivar ethylene datasets/open_repositories.md` and `../Tomato dataset usability audit/`. Only new or upgraded material is given here.

How sources were checked:
- **[full text]**: I read the open-access PDF text. Guo et al. 2026 and Defraeye et al. 2021 were text-extracted in the scratchpad; nothing was saved into the project.
- **[abstract]**: I read the OpenAlex or DataCite abstract or metadata record.
- **[metadata only]**: I saw only the title, venue and DOI (no abstract was available).
- The forward-citation sweep for Gwanpua 2018 used the OpenAlex `cites:` filter (W2762835097), cross-checked against the Semantic Scholar citations API.

---

## Q1. Who cites or extends Gwanpua, Qian & East (2018)?

### Takeaway
OpenAlex lists 37 citing works (36 retrievable), and Semantic Scholar gives an overlapping list. **None recalibrates or extends the Gwanpua ethylene module, and none attaches ML to it.** The citations fall into five groups:
- background citations;
- packaging and headspace ethylene models (avocado 2023, tomato 2024) that borrow the production term;
- Chilean Hass softening models (Hernández/Pedreschi);
- the 2025–26 Wageningen scientific-ML papers (avocado firmness PINN; generic SciML framework);
- cold-chain network design.

After 2018 the Gwanpua/East group moved to kiwifruit (firmness plus storage-breakdown model, 2021; Hill-equation review, 2021). I found no avocado follow-up by them.

### Cited Findings
**Citation counts and method**
- Gwanpua et al. 2018 has 37 citations in OpenAlex — [OpenAlex W2762835097 / doi 10.1016/j.postharvbio.2017.10.002](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- The Semantic Scholar citations list adds Mena-Chacón et al. 2025 (Rev. Chapingo, doi 10.5154/r.rchsh.2025.02.003), already covered in project notes, and otherwise overlaps with OpenAlex — [Semantic Scholar API](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1016/j.postharvbio.2017.10.002/citations)

**Modelling citers (the ones that matter)** [abstract unless marked]
- **Sonawane, Chaiwong, Weltzien & Mahajan (2023/24), PBT 209:112734.** The authors call ethylene accumulation in packages a "significant research gap". They built a model coupling fruit physiology, gas transmission through perforations and a KMnO4 scavenger, and validated it on packaged avocados at 5–25 °C. Perforation kept C2H4 below 2 µL/L for 12 days. The model was then used to optimise perforation size. It is a headspace model, not a ripening-state model — [doi 10.1016/j.postharvbio.2023.112734](https://doi.org/10.1016/j.postharvbio.2023.112734)
- **Ediati, Wonoputri, Bindar, Rosyadi & Kresnowati (2024), Food Bioprocess Technol 18:3904, "Modelling Ethylene Production in Packaged Tomatoes and Simulating Ethylene Scavenger Addition".** This is a tomato ethylene model that cites the avocado model. [metadata only; no abstract retrieved] — [doi 10.1007/s11947-024-03693-6](https://doi.org/10.1007/s11947-024-03693-6)
- **Gwanpua, Zhao, Jabbar, Bronlund & East (2021), PBT 185:111789, "A model for firmness and low temperature-induced storage breakdown disorder of 'Hayward' kiwifruit in supply chain".** This is the group's own follow-up. It adds a chilling-type disorder to a firmness model, which is the kind of damage state the Hass notes say is missing. [metadata only] — [doi 10.1016/j.postharvbio.2021.111789](https://doi.org/10.1016/j.postharvbio.2021.111789)
- **Tongonya, Gwanpua & East (2021), Acta Hortic 1311:273.** A review of softening models that include ethylene. It argues that the Hill equation can describe the ethylene concentration-response, and that models must be simple enough for industry yet mechanistically adequate — [doi 10.17660/ActaHortic.2021.1311.34](https://doi.org/10.17660/actahortic.2021.1311.34)
- **Hernández et al. 2021, PBT 174:111457**, plus Acta Hortic versions 2021 (1327.75) and 2024 (1386.6). Chilean Hass softening with batch E0 and F0, already summarised in project notes — [doi 10.17660/ActaHortic.2024.1386.6](https://doi.org/10.17660/actahortic.2024.1386.6)
- **van der Sman, Guo & Pedreschi (2025/26), PBT 231:113898 (avocado firmness PINN).** The abstract adds that variation from orchard origin, climate and harvest time is captured through differences in the initial pre-climacteric state. It also says that state "cannot be described by a single state variable". This bears directly on the project's single fclim0 parameter. [abstract] — [doi 10.1016/j.postharvbio.2025.113898](https://doi.org/10.1016/j.postharvbio.2025.113898)
- **Guo et al. (2025/26), PBT 234:114103**, generic SciML framework. Details in Q2 — [doi 10.1016/j.postharvbio.2025.114103](https://doi.org/10.1016/j.postharvbio.2025.114103)
- **"Ethylene-aware cold chain network design for climacteric fruits: A multi-objective sustainability perspective" (2025), J Cleaner Prod 146477.** It uses ripening and ethylene kinetics inside supply-chain optimisation. [metadata only] — [doi 10.1016/j.jclepro.2025.146477](https://doi.org/10.1016/j.jclepro.2025.146477)
- **"Ethylene modelling in package headspace of fresh produce: A review" (2023), Packag Technol Sci.** [metadata only] — [doi 10.1002/pts.2753](https://doi.org/10.1002/pts.2753)

**Avocado physiology citers (useful for priors and variability, not models)**
- **Burdon & Billing (2024), NZ J Crop Hortic Sci 52:226 (Hass texture).**
  - Individual fruit ripening times vary, so averaged firmness curves can mislead and make ripening look longer than it is.
  - The pre-climacteric period was the key source of fruit-to-fruit variability.
  - This agrees with the project's semi-Markov "lag" finding. [abstract]
  - [doi 10.1080/01140671.2024.2363529](https://doi.org/10.1080/01140671.2024.2363529)
- **Hernández et al. 2021, PBT 185:111806.** Transcriptome and hormone differences in the physiological age of Hass. [metadata only] — [doi 10.1016/j.postharvbio.2021.111806](https://doi.org/10.1016/j.postharvbio.2021.111806)
- **Hormonal interplay in ripening and cold acclimation of avocado (2020), J Plant Physiol 153225.** [metadata only] — [doi 10.1016/j.jplph.2020.153225](https://doi.org/10.1016/j.jplph.2020.153225)
- **Early-season Hass exocarp colour vs ripening temperature (2024), Hortic Sci (Prague).** [metadata only] — [doi 10.17221/72/2023-HORTSCI](https://doi.org/10.17221/72/2023-hortsci)
- **Impact of fruit development age on postharvest quality of Hass (2025), Int J Fruit Sci.** [metadata only] — [doi 10.1080/15538362.2025.2480570](https://doi.org/10.1080/15538362.2025.2480570)
- **Sequential 1-MCP applications on Hass at different maturities during cold storage (2022), Plants 11:1781.** [metadata only] — [doi 10.3390/plants11131781](https://doi.org/10.3390/plants11131781)
- **Ogawa et al. (2026), AgriEngineering 8:130.**
  - Portable Vis-NIR plus PLS against a 10-point sensory ripeness index, with RPD of only 1.36–1.43.
  - They report a logarithmic relationship (r = 0.9965) between storage temperature (15–35 °C) and daily ripening rate.
  - They report ripening is strongly suppressed at or below about 12 °C.
  - This is a temperature law that competes with Arrhenius for avocado. [abstract]
  - [doi 10.3390/agriengineering8040130](https://doi.org/10.3390/agriengineering8040130)

**Second-generation citers (papers citing the 2025–26 Wageningen SciML papers)**
- **Guo & Chauhan (2026), bioRxiv.** Hyperspectral Vis-NIR prediction of avocado **stem-end rot**, comparing three models: spectral-only NN, NN plus storage time, and a PINN with a first-order kinetic constraint. Training used early storage days and testing used day 12. Adding time as a plain input over-fitted, while the PINN generalised best to the unseen time. [abstract; preprint, not peer reviewed] — [doi 10.64898/2026.10.29.762723](https://doi.org/10.64898/2026.10.29.762723)
- **Rashmi & Dakshayini (2026), AgriEngineering 8:504, "Bi-PINN" for tomato.** A ResNet50 with two heads: 8-stage classification plus four-horizon days-to-stage regression, with a monotonicity penalty.
  - Under 5-fold tomato-wise GroupKFold: 71.06 ± 6.29% accuracy and MAE 0.672 days.
  - This is statistically indistinguishable from plain ResNet18 (71.31%). Its only gain was fewer order violations.
  - The authors say multi-cultivar data are needed. [abstract]
  - [doi 10.3390/agriengineering8110504](https://doi.org/10.3390/agriengineering8110504)
- **Xiong, Zhu & Sun (2026), Trends Food Sci Technol 174:105824.** A review of "mechanism-driven AI" for cold chains. See Q6 — [doi 10.1016/j.tifs.2026.105824](https://doi.org/10.1016/j.tifs.2026.105824)
- **Event-aware adaptive physics-informed digital twin (2026), AgriEngineering 8:431.** See Q3 — [doi 10.3390/agriengineering8100431](https://doi.org/10.3390/agriengineering8100431)

**Group output check**
- OpenAlex author records for Gwanpua (10 works since 2018) and East (43 works since 2018) show the post-2018 modelling papers. Gwanpua has the kiwifruit SBD model (2021), the Hill review (2021) and apple texture kinetics (2018). East has kiwifruit, blueberry and feijoa work. Neither has a further avocado model — [OpenAlex authors API](https://api.openalex.org/authors?search=Sunny%20George%20Gwanpua)

### Inferences
- The project is, as far as these indexes show, **the first work to re-use the Gwanpua ethylene module as a quantitative object** (re-fitting, amortised inference, emulation). Everyone else either cites it as background, borrows its production term for packaging (Sonawane; Ediati), or works on firmness only (Hernández; van der Sman).
- The van der Sman PINN abstract and Burdon & Billing (2024) both point to the pre-climacteric/initial state as the main source of batch and fruit variability. That supports the project's focus on fclim0 and a lag term. It also warns that one scalar initial state may be insufficient, which is a testable statement for the NPE posterior (is fclim0 well identified?).

### Gaps
- Google Scholar and Scopus were not accessible, so non-indexed theses and conference papers citing Gwanpua 2018 may be missing. OpenAlex lists 37; Google Scholar is usually higher.
- I did not obtain abstracts for Ediati 2024, Hu et al. 2024 (Food Bioscience 59:104097, an "ethylene-regulated physiology" maturity model for avocado; found by search but not confirmed as a Gwanpua citer), Gwanpua 2021 kiwifruit or Šalagovič 2025. Their methods are unverified.

---

## Q2. Hybrid, physics-informed and scientific-ML models for fruit quality, 2024–2026: what is new since the earlier project notes?

### Takeaway
The field now has a small but growing set of kinetic-constrained NNs:
- avocado firmness PINN;
- the generic KiNN framework for tomato visual quality;
- PINN for avocado stem-end rot;
- PINNs for kiwi softening and food kinetics;
- a monotone "Bi-PINN" for tomato stage horizons.

Every one tests **temporal** extrapolation (later days), not temperature, cultivar or treatment extrapolation. None uses ethylene as a state. None does amortised Bayesian inference.

### Cited Findings
- **Guo et al. 2026, PBT 234:114103 [full text].**
  - The proof of concept on synthetic decay data shows that putting kinetic knowledge into the NN improves accuracy and temporal extrapolation. The tomato split was designed to test temporal extrapolation.
  - They report a 150% reduction in accuracy degradation for KiNN versus plain NNs.
  - Their stated limitations:
    1. the framework's decision tree is too coarse for complex, case-specific problems, so human judgment is still needed;
    2. knowledge-constrained NNs cost more compute than kinetic models;
    3. with conflicting knowledge sources the model may favour whichever fits the data loss, which raises overfitting risk;
    4. KiNN may reduce explainability.
  - They recommend robust validation that comprehensively assesses extrapolation capacity.
  - They also note that synthetic-data augmentation is limited because generated data must share the same predictors and targets as the real data.
  - [doi 10.1016/j.postharvbio.2025.114103](https://doi.org/10.1016/j.postharvbio.2025.114103); [edepot.wur.nl/706423](https://edepot.wur.nl/706423)
- **Guo et al. 2024 (WUR record, precursor).** It refines the Faroughi et al. (2024) typology into "knowledge-guided / knowledge-encoded / knowledge-informed" NNs and applies the knowledge-informed type to tomato overall visual quality versus pure NNs. [abstract] — [WUR research record](https://research.wur.nl/en/publications/comparing-scientific-machine-learning-and-data-driven-neural-netw)
- **Ma, Turan & Schutyser (2025), ChemRxiv, "Evaluating Physics-Informed Neural Networks for Food Kinetic Modeling".**
  - Three cases: seed drying, bread baking and **kiwi softening**.
  - PINNs beat empirical models in extrapolation and matched physics-based models in interpolation.
  - They enable transfer learning to new datasets.
  - They struggle with discontinuities in multistage processing and storage, which is relevant to cold-storage-then-ripening transfers. [abstract; preprint]
  - [doi 10.26434/chemrxiv-2025-t2r5k](https://doi.org/10.26434/chemrxiv-2025-t2r5k)
- **Guo & Chauhan 2026 (avocado SER PINN) and Rashmi & Dakshayini 2026 (Bi-PINN tomato).** See Q1. Both are temporal-extrapolation tests; Bi-PINN gives no accuracy gain over ResNet18 — [doi 10.64898/2026.10.29.762723](https://doi.org/10.64898/2026.10.29.762723); [doi 10.3390/agriengineering8110504](https://doi.org/10.3390/agriengineering8110504)
- **Xiao & Li 2022 (Comput Electron Agric 193:106651), kiwifruit kinetic plus NIR fusion.** Already in notes. It has 18 OpenAlex citers, including a 2024 'Conference' pear quality-decay model with multinomial logistic regression plus image deep learning (J Stored Prod Res 102450) and a 2026 Massey MSc on mechanistic-informed statistical modelling of pre-harvest apple firmness — [OpenAlex citers of W(Xiao & Li)](https://doi.org/10.1016/j.compag.2021.106651); [doi 10.1016/j.jspr.2024.102450](https://doi.org/10.1016/j.jspr.2024.102450); [doi 10.82921/mro-133](https://doi.org/10.82921/mro-133)
- **Šalagovič, Verboven, Hertog & Nicolaï (2023), Acta Hortic 1382:211, tomato.**
  - A Gompertz fresh-weight growth model with a "universal switch" (from the derivative of fresh-weight change) triggers linked colour and firmness sub-models.
  - Calibrated and validated over several years and seasons.
  - The same trigger worked in all conditions, but firmness and colour needed different trigger parameters, with **firmness changes preceding colour**. [abstract]
  - Follow-up: Šalagovič, Hertog, Verboven, Dequeker, Schenk & Schaffer 2025, PBT 225:113519, "Prediction of the onset of climacteric fruit ripening based on fruit growth characteristics" [metadata only]
  - [doi 10.17660/ActaHortic.2023.1382.27](https://doi.org/10.17660/actahortic.2023.1382.27); [doi 10.1016/j.postharvbio.2025.113519](https://doi.org/10.1016/j.postharvbio.2025.113519)

### Inferences
- The project's UDE result fits the field's pattern: non-inferior to black-box ML within distribution, and failing on the one held-out treatment with different mechanistic inputs (226.7 Hz). That honest negative is **itself a contribution**, because no published postharvest SciML paper reports a held-out-treatment or held-out-temperature test. All published ones report temporal extrapolation only.
- "Firmness changes precede colour changes" (Šalagovič, tomato) and the Hass colour-firmness decoupling (Arzate-Vázquez, in earlier notes) both support keeping separate enzyme pools for softening and hue, as in Gwanpua.

### Gaps
- I could not read the van der Sman PINN full text: the edepot copy redirects to the publisher, so it is embargoed. Whether it trains on Gwanpua 2018 data is unverified.
- No abstract was available for Šalagovič 2025.

---

## Q3. Digital twins for fruit postharvest (Defraeye and others): what they say about combining ML with mechanistic models

### Takeaway
Postharvest digital twins are overwhelmingly **physics-based thermal models plus a simple kinetic quality law driven by measured temperature**: citrus, cucumber, berries, strawberry packaging, refrigerated trailers. Ripening and ethylene states are almost never simulated. The founding review (Defraeye et al. 2021) explicitly proposes two things: using expensive physics models to **generate large datasets that train cheaper ML models**, and "hybrid digital twins". That is close to the project's emulator and NPE approach, but for ripening kinetics rather than heat transfer. The newest twins (2025–26) add ML residual correction on top of a mechanistic shelf-life model.

### Cited Findings
**Defraeye group and core reviews**
- **Defraeye, Shrivastava, Berry, Verboven, Onwude & Schudel (2021), Trends Food Sci Technol 109:245, "Digital twins are coming" [full text, author copy].**
  - Statistical and data-driven twins find patterns. Physics-based twins also explain why quality loss occurs.
  - Data-driven models are "challenged as every single shipment can evolve to being an outlier".
  - The review proposes using computationally expensive physics-based models to generate large datasets to train less expensive ML models, and continual (reinforcement) retraining from twin data and arrival quality reports.
  - It describes "hybrid digital twins", e.g., temperature data driving an empirically calibrated kinetic rate law, or mechanistic cooling plus statistical biological variability via uncertainty propagation or Monte Carlo.
  - It warns that hype risks "many oversimplified or un-validated twins" and that the underlying model must be rigorously built and validated.
  - [doi 10.1016/j.tifs.2021.01.025](https://doi.org/10.1016/j.tifs.2021.01.025); [Empa DORA author copy](https://www.dora.lib4ri.ch/empa/item/empa:24698)
- **Shoji, Schudel, Onwude, Shrivastava & Defraeye (2021/22), Resour Conserv Recycl 176:105914.** Physics-based twins for 331 shipments of cucumber, eggplant, strawberry and raspberry from Spain to Switzerland. The fruit lost 43–85% of quality before retail display; for cucumber, quality vs shipment duration gave r = −0.95. [abstract] — [doi 10.1016/j.resconrec.2021.105914](https://doi.org/10.1016/j.resconrec.2021.105914)
- **Shrivastava, Berry, Cronje, Schudel & Defraeye (2022), Nature Food 3:413.** Citrus twins quantifying quality and marketability trade-offs. Already noted in project notes. [metadata] — [doi 10.1038/s43016-022-00497-9](https://doi.org/10.1038/s43016-022-00497-9)
- **Defraeye et al. (2019), Resour Conserv Recycl 149:778**, "Digital twins probe into food cooling and biochemical quality changes". [metadata] — [doi 10.1016/j.resconrec.2019.06.002](https://doi.org/10.1016/j.resconrec.2019.06.002)
- **Verboven, Defraeye, Datta & Nicolaï (2020), Curr Opin Food Sci 35:79**, "Digital twins of food process operations: the next step for food process models?" [metadata] — [doi 10.1016/j.cofs.2020.03.002](https://doi.org/10.1016/j.cofs.2020.03.002)
- **You, Schudel & Defraeye (2022), J Food Eng 338:111219.** "Biophysical food" (fruit-mimicking temperature loggers) for **Hass avocado** and potato. These are thermal sensors only, with no ripening model. [abstract] — [doi 10.1016/j.jfoodeng.2022.111219](https://doi.org/10.1016/j.jfoodeng.2022.111219)
- **Tobler (2026), WUR PhD thesis.**
  - A 3D physics-based trailer model of citrus, fed by 98 in-load sensors, used as a digital twin.
  - Ventilated strawberry punnets studied on a Spain-to-Switzerland chain.
  - It cites the avocado PINN, but the quality side is temperature-driven. [abstract]
  - [doi 10.18174/682315](https://doi.org/10.18174/682315)
- **Broekman & Steyn (2021), Comput Electron Agric 191:106507**, "smAvo: packhouse optimization using smart avocadoes in South Africa" (sensorised avocado proxies). [metadata] — [doi 10.1016/j.compag.2021.106507](https://doi.org/10.1016/j.compag.2021.106507)

**Hybrid ML plus mechanistic twins (2025–26)**
- **Event-aware adaptive physics-informed digital twin (Baghavathi Priya et al. 2026), AgriEngineering 8:431.**
  - Respiration kinetics, package CO2 and shelf-life consumption, plus an adaptive residual-correction module for systematic mechanistic error, compared against Ridge, RF and XGBoost residual learners.
  - Remaining-shelf-life MAE 0.441 d vs 0.708 d for the physics-only model, on **six** disturbed trajectories for three commodities.
  - The authors themselves say this implies no generalisability. [abstract]
  - [doi 10.3390/agriengineering8100431](https://doi.org/10.3390/agriengineering8100431)
- **Jayavigneshwaran & Dishri (2026), Front Sustain Food Syst 10:1932749 (review) [full text, partial].**
  - Notes that many food "digital twins" are really digital shadows.
  - Notes that most models are built on one cultivar, season or storage regime.
  - Notes a lack of cross-cultivar and cross-season transfer protocols and of standardised uncertainty reporting.
  - Notes that on small structured storage datasets, tree models like XGBoost have beaten deep networks.
  - The only ethylene-related twin entries in its Table 3 are a tomato LSTM "digital shadow" (Zou et al. 2025) and a lettuce edge-cloud twin. **Avocado is not mentioned.**
  - [doi 10.3389/fsufs.2026.1932749](https://doi.org/10.3389/fsufs.2026.1932749)
- **Aina, Hashim, Guo & Onwude (2026), J Stored Prod Res 120:103295**, "Digital twins for postharvest horticultural systems: Coupling quality kinetics, heat and mass transfer with computational intelligence". [metadata only] — [doi 10.1016/j.jspr.2026.103295](https://doi.org/10.1016/j.jspr.2026.103295)
- **Henrichs et al. (2021/22), Sensors 22:115.** Food-industry twin review: most twins monitor and many predict, but few integrate autonomous control. The main obstacles are multidisciplinary knowledge and data — [doi 10.3390/s22010115](https://doi.org/10.3390/s22010115)

### Inferences
- An **ethylene-and-ripening state** inside a postharvest twin is essentially absent. Twins track temperature and apply generic quality-loss kinetics. A calibrated Gwanpua ODE with an 8 ms amortised posterior (Study 2b) is exactly the "physics-based model that generates training data for a cheap ML model" that Defraeye et al. 2021 envisaged. It is also a candidate "ripening engine" for a twin, updated from room-ethylene measurements. Frame this as a demonstrated component, not a twin, since there is no live sensor loop.
- The Study 3 null result (emulator plus hierarchical Bayes did not beat a shared refit) matches Defraeye's warning about un-validated twins and the review's point that XGBoost-type baselines often win on small data. Report it as a calibration of expectations.

### Gaps
- Defraeye group twins for **banana, mango or avocado ripening rooms** with ethylene states were not found. The 2021 review mentions mango cooling and quality calibration only.
- The Aina et al. 2026 and Xiong et al. 2026 full texts were not accessible, so their specific future-work sentences are not captured.

---

## Q4. Kinetic models of tomato ripening: has physics-informed ML or SBI been applied?

### Takeaway
Tomato has three model families:
1. biochemical ethylene-pathway ODEs, now extended to signalling and with open calibration and validation data (Nguyen et al. 2025, JXB);
2. quality kinetics for colour and firmness with biological age (Tijskens/Schouten/Lana; growth-triggered onset by Šalagovič);
3. packaging and headspace ethylene models (Ediati 2024).

ML on tomato ripening is either image classification (Bi-PINN) or the KiNN overall-visual-quality case (Guo 2026). **I found no PINN, UDE or simulation-based inference applied to a tomato ethylene or colour ODE.**

### Cited Findings
- **Nguyen, Tran, Mata, Van de Poel, Nicolaï & Hertog (2025), J Exp Bot 76:6453.**
  - A transcriptomics-based ODE kinetic model of ethylene biosynthesis **and signalling** (receptor binding, protein-protein interactions) in tomato, on- and off-vine.
  - Calibrated on on-vine data from winter- and summer-grown fruit; validated on off-vine ripening of mature-green fruit from the same seasons.
  - Some parameters take distinct summer vs winter values.
  - Preprint: bioRxiv 10.1101/2024.08.26.607967. [abstract]
  - [doi 10.1093/jxb/eraf055](https://doi.org/10.1093/jxb/eraf055)
- **Its replication data are open:** KU Leuven RDR "Replication Data for: Gene expression driving ethylene biosynthesis and signaling pathways in ripening tomato fruit; a kinetic modelling approach" (Nguyen, Dinh, Mata, Van de Poel, Hertog; 2024; CC BY-SA 4.0).
  - Contents: calibration and validation data (intermediate concentrations, ACS/ACO activities, protein abundances) and conditions (gene-expression inputs).
  - [doi 10.48804/CRRW03](https://doi.org/10.48804/crrw03)
- **Šalagovič et al. 2023 / 2025**, growth-triggered onset of colour and firmness (see Q2) — [doi 10.17660/ActaHortic.2023.1382.27](https://doi.org/10.17660/actahortic.2023.1382.27)
- **Ediati et al. 2024**, packaged-tomato ethylene production model (see Q1) — [doi 10.1007/s11947-024-03693-6](https://doi.org/10.1007/s11947-024-03693-6)
- **Quality-change kinetics of tomato during storage and transport (2021), J Food Process Eng.** Empirical zero- and first-order kinetics. [metadata] — [doi 10.1111/jfpe.13808](https://doi.org/10.1111/jfpe.13808)
- **Genard's ETHY (2005, Plant Physiol)** remains the canonical mechanistic climacteric-emission model. It was built on peach (already in notes) — [doi 10.1104/pp.105.063339](https://doi.org/10.1104/pp.105.063339)
- **Searches for SBI or NPE.** "simulation-based inference" or "neural posterior estimation" combined with crop, plant, fruit, postharvest, food kinetics or shelf life returned no applied study.
  - The closest is a functional-structural plant model review mentioning simulation-based (stochastic) calibration in general — [PMC7489104](https://pmc.ncbi.nlm.nih.gov/articles/PMC7489104)
  - and an ABC example in a crop-growth patent (not peer reviewed).
  - Search records: [web search 1](https://arxiv.org/pdf/2306.03410v3.pdf); [OpenAlex search "neural posterior estimation crop model"](https://api.openalex.org/works?search=neural%20posterior%20estimation%20crop%20model)

### Inferences
- The Nguyen 2025 model plus its open RDR dataset is the **only openly reproducible tomato ripening ODE with calibration and validation data**. It is a natural external testbed if the project ever applies NPE or emulators beyond Hass, e.g., amortised posteriors for season-specific parameters. It is pathway-level (no colour or firmness), so it does not substitute for a Gwanpua-type quality model.
- SBI or NPE on any fruit ripening model appears **unprecedented** in the indexed literature (absence of evidence from about 8 targeted queries across OpenAlex and web).

### Gaps
- Not verified: whether Ediati 2024 or Hu 2024 fit their models with Bayesian methods.
- Tijskens/Schouten tomato-colour models were not re-checked (they are in earlier notes).

---

## Q5. Public datasets usable as out-of-study validation (new finds only)

### Takeaway
No new open dataset combines **ethylene plus firmness plus colour time series at several temperatures** for avocado or tomato. The best new candidates are:
- a CC BY 'Shepard' avocado cold-storage supplement (13 storage treatments; file contents unverified);
- a Hass internal-disorder dataset;
- the Nguyen tomato kinetic-model data;
- a small multi-condition tomato e-nose/colour/weight set with images;
- a WUR avocado ripening report (Aweta firmness at 7, 18 and 22 °C) that could be digitised.

### Cited Findings
| Dataset | DOI / access | Contents (from metadata) | Use for the project |
|---|---|---|---|
| Marques, Bryant, Joyce & Campbell 2024, "Cold storage conditions affect 'Shepard' avocado fruit ripening and quality" (Taylor & Francis figshare supplement to J Hortic Sci Biotechnol, doi 10.1080/14620316.2024.2392097) | [10.6084/m9.figshare.26977495](https://doi.org/10.6084/m9.figshare.26977495), CC BY 4.0 | 13 storage treatments simulating sea freight; 5.5 vs 7 °C, air vs CA (2% O2 / 5% CO2), up to 28 d; firmness at removal, ripening, rots, shrivel | Out-of-cultivar check of storage-temperature effects on time to ripe; whether per-fruit time series are included is **unverified** |
| Rodríguez 2021, "Dataset Hass Avocado internal disorders and flesh mineral content" (Mendeley) | [10.17632/f9kzdntj38](https://doi.org/10.17632/f9kzdntj38), CC BY 4.0 | Internal quality after simulated export, with minerals and preharvest variables | Covariates for batch variability; probably cross-sectional |
| Nguyen et al. 2024, KU Leuven RDR tomato kinetic-model data | [10.48804/CRRW03](https://doi.org/10.48804/crrw03), CC BY-SA 4.0 | Calibration and validation sets for a tomato ethylene ODE | External SBI/emulator testbed (pathway level) |
| Senge, Kaltenecker & Krupitzer 2025, data for "Integrating Sensor Data, Laboratory Analysis, and Computer Vision in ML-Driven E-Nose Systems for Predicting Tomato Shelf Life" (Chemosensors 13:255) | [10.5281/zenodo.15469472](https://doi.org/10.5281/zenodo.15469472), CC BY 4.0 | Images from 3 sides per sample across storage days and scenarios; CSV of weight and L*a*b* colour; e-nose | Tomato colour time series under several storage scenarios; checks the hue pipeline |
| Appolloni et al. 2023, "Data on tomato post-harvest color" (Univ. Bologna AMS Acta), for PBT 195:112113 | [10.6092/unibo/amsacta/8153](https://doi.org/10.6092/unibo/amsacta/8153), CC BY 4.0 | Colour parameters after postharvest storage (LED interlighting study) | Small colour-kinetics check |
| de Sousa e Sousa et al. 2026, tomato edible coatings and GA (Mendeley) | [10.17632/9wbk3mcryd](https://doi.org/10.17632/9wbk3mcryd), CC BY 4.0 | TSS, TA, pH, firmness, weight loss, epidermal colour; 6 treatments × days 1, 4, 8, 12 × 3 replicates | Sparse firmness and colour series at one temperature |
| Felicioni 2024, Uganda tomato charcoal cooling blanket (Mendeley; Scientia Hortic 2025, doi 10.1016/j.scienta.2025.114313) | [10.17632/d28fbzvgrp](https://doi.org/10.17632/d28fbzvgrp), CC BY 4.0 | Weight, firmness, colour, SSC, acidity under shade vs blanket (about 1.5 °C cooler) | Field-temperature variability; small effect size |
| Falagán, Gage, Terry & Tosetti 2026, 'Piccolo' cherry tomato under graduated CA (Cranfield CERES) | [10.57996/cran.ceres-2808](https://doi.org/10.57996/cran.ceres-2808), CC BY 4.0 | Respiration, firmness, ACS/ACO/NCED1 expression, ABA under GCA vs CA | Cherry-tomato atmosphere effects; not temperature |
| Woltering & Paillart 2019, "Dynamics of ripening of avocado fruit", WUR report 1924 (GreenCHAINge WP6) | [10.18174/503785](https://doi.org/10.18174/503785), open PDF | Hass from Chile/Peru after about 3 weeks of reefer CA at 5–7 °C; Aweta acoustic firmness; ripening at 18 vs 22 °C (mean loss 3.7 vs 6.9 Aweta units/d); softening almost stopped at 7 °C and reversible; ethylene, heat-shock and firmness-class sorting experiments | Digitisable external Hass firmness-vs-temperature curves (a third lab after Gwanpua and Cranfield); initial-firmness dependence of rate |
| Liang 2024, "NIR spectra of Hawaii avocados" (Dryad) | [10.5061/dryad.98sf7m0rj](https://doi.org/10.5061/dryad.98sf7m0rj), CC0 | NIR for variety discrimination (Sharwil etc.) | Not ripening; exclude |

Sources for the WUR report details: [WUR report PDF, edepot 503785](https://edepot.wur.nl/503785) [full text, read in part].

Search coverage: DataCite API (titles containing avocado plus ripening, firmness, ethylene, softening or storage; Persea americana; tomato plus postharvest terms; climacteric) — [DataCite API](https://api.datacite.org/dois?query=titles.title:avocado&resource-type-id=dataset). Zenodo API (no avocado ripening datasets) — [Zenodo API](https://zenodo.org/api/records?q=avocado%20ripening&type=dataset). Dryad API (avocado: ecology only; tomato: gene-function sets already in notes) — [Dryad API](https://datadryad.org/api/v2/search?q=avocado).

### Inferences
- The WUR GreenCHAINge report is the most directly useful new item. It reports Hass softening at 18 and 22 °C after commercial CA shipping, softening arrest at 7 °C, and reversibility. Like the Cranfield data, it describes commercially cold-chained fruit that soften from arrival. It is an independent third source on the project's claim 3 (the Gwanpua firmness model does not fit cold-chained fruit). It also says rate depends on initial firmness, which a Gwanpua-type model would express through the initial enzyme state.
- The Shepard supplement is worth opening. If it holds per-treatment time-to-ripe at 5.5 and 7 °C, it gives a cross-cultivar test of the lag-plus-Arrhenius timing law.

### Gaps
- Mendeley pages are blocked on this network (as in earlier notes), so file-level contents of f9kzdntj38, 9wbk3mcryd and d28fbzvgrp were not opened.
- The figshare Shepard supplement file list was not opened.
- No open Hass ethylene time series was found. The Gwanpua 2018 data remain unpublished in any repository.

---

## Q6. Explicit future-work and limitation statements in this literature

### Takeaway
The field repeatedly names the same open problems:
- validation beyond one lab, cultivar or season;
- extrapolation tests that are more than temporal;
- uncertainty quantification and standardised uncertainty reporting;
- representing between-batch initial-state variability;
- handling discontinuous storage histories;
- data scarcity, with kinetic knowledge as the remedy.

Most of these are exactly what the project's protocol addresses (grouped validation, preregistration, calibrated posteriors). This makes the project's honest negative results publishable as evidence on these named gaps.

### Cited Findings
- **Guo et al. 2026:** calls for robust validation that comprehensively assesses extrapolation and generalisation; notes KiNN is a compromise needing human judgment; notes synthetic augmentation must share predictors and targets with real data [full text] — [doi 10.1016/j.postharvbio.2025.114103](https://doi.org/10.1016/j.postharvbio.2025.114103)
- **Xiong, Zhu & Sun 2026 (TIFS):**
  - AI shows "tangible value only when tightly anchored to" measurable micro-environments and explicit deterioration mechanisms.
  - Prerequisites for deployment: interpretability, uncertainty quantification, external validation and defined applicability domains.
  - Design principles include physics-informed features, uncertainty-aware modelling, transparent validation across products and scenarios, and controlled transferability. [abstract]
  - [doi 10.1016/j.tifs.2026.105824](https://doi.org/10.1016/j.tifs.2026.105824)
- **Jayavigneshwaran & Dishri 2026:** no cross-cultivar or cross-season transfer-learning protocols; no standardised uncertainty reporting; models built on one cultivar, season or regime; need for standardised datasets and validation beyond controlled labs [full text, partial] — [doi 10.3389/fsufs.2026.1932749](https://doi.org/10.3389/fsufs.2026.1932749)
- **Defraeye et al. 2021:** the underlying twin model must be rigorously built and validated; un-validated twins are a risk of the hype; data-driven models struggle because each shipment can be an outlier [full text] — [doi 10.1016/j.tifs.2021.01.025](https://doi.org/10.1016/j.tifs.2021.01.025)
- **Ma, Turan & Schutyser 2025:** PINNs are limited for discontinuities in multistage processing and storage [abstract] — [doi 10.26434/chemrxiv-2025-t2r5k](https://doi.org/10.26434/chemrxiv-2025-t2r5k)
- **van der Sman et al. 2025/26:** between-orchard, climate and harvest-time variation sits in the pre-climacteric initial state, which a single state variable cannot describe. Earlier notes also record that CA vs air still needs work [abstract] — [doi 10.1016/j.postharvbio.2025.113898](https://doi.org/10.1016/j.postharvbio.2025.113898)
- **Sonawane et al. 2023:** ethylene accumulation in packaging is under-modelled compared with O2/CO2 [abstract] — [doi 10.1016/j.postharvbio.2023.112734](https://doi.org/10.1016/j.postharvbio.2023.112734)
- **Tongonya, Gwanpua & East 2021:** models must be simple for industry yet mechanistically adequate; open question of the ethylene concentration-response form (Hill) [abstract] — [doi 10.17660/ActaHortic.2021.1311.34](https://doi.org/10.17660/actahortic.2021.1311.34)
- **Bi-PINN 2026:** deployment needs larger multi-cultivar datasets; the model is a component a future postharvest digital twin could build on [abstract] — [doi 10.3390/agriengineering8110504](https://doi.org/10.3390/agriengineering8110504)
- **Event-aware PI digital twin 2026:** results do not imply generalisability beyond the tested commodities and cultivars (n = 6 trajectories) [abstract] — [doi 10.3390/agriengineering8100431](https://doi.org/10.3390/agriengineering8100431)
- **Henrichs et al. 2022:** the main barriers are combining multidisciplinary knowledge and having enough data — [doi 10.3390/s22010115](https://doi.org/10.3390/s22010115)
- **Hoffmann et al. 2025 (Food Res Int 221:117406):** cold-storage review; future research on energy-efficient designs and intelligent monitoring, including AI and digital twins [abstract] — [doi 10.1016/j.foodres.2025.117406](https://doi.org/10.1016/j.foodres.2025.117406)
- **Burdon & Billing 2024:** averaged ripening curves can misrepresent individual fruit, so per-fruit modelling is needed [abstract] — [doi 10.1080/01140671.2024.2363529](https://doi.org/10.1080/01140671.2024.2363529)

### Inferences
- Mapping the named gaps to project evidence:
  - (a) extrapolation beyond time: the project's 10/20 °C transfer tests and held-out ethylene treatment;
  - (b) uncertainty quantification: calibrated NPE with SBC coverage and rank tests;
  - (c) batch initial-state variability: fclim0 posteriors and hierarchical barrel effects (Study 3);
  - (d) discontinuous storage histories: still open in the project too; the Gwanpua calibration never moved fruit from cold to 20 °C;
  - (e) per-fruit vs averaged: the semi-Markov study.
- Future-work items the project could legitimately list, each backed by the sources above:
  1. a held-out-temperature and held-out-cultivar benchmark for postharvest SciML;
  2. an NPE-equipped ripening "engine" for digital twins fed by room-ethylene data;
  3. a multi-variable pre-climacteric initial state (van der Sman), replacing scalar fclim0;
  4. a damage or chilling state, following Gwanpua 2021 kiwifruit SBD;
  5. PINN or UDE handling of storage-transfer discontinuities (Ma et al.).

### Gaps
- The Xiong 2026, Aina 2026 and van der Sman 2026 full texts were not readable here, so their detailed future-work paragraphs are missing. The quoted material comes from abstracts.

---

## Q7. Where the project's methods are genuinely novel and where they are already done

### Takeaway
- **Already done** (do not claim novelty): kinetic or physics-informed NNs for fruit firmness and quality (avocado PINN 2025/26; KiNN tomato 2026; kiwi PINN 2025), and the idea of training ML on physics-model simulations (Defraeye 2021).
- **Apparently new** (absence of evidence from searches of OpenAlex, Semantic Scholar, DataCite and the web):
  1. any ML attached to the **Gwanpua ethylene module** or any fruit ethylene ODE;
  2. **amortised SBI/NPE** for a fruit ripening model, with SBC calibration and exact-MCMC agreement;
  3. a **neural emulator plus hierarchical Bayes** for barrel-level ripening parameters;
  4. a **UDE with symbolic regression** inside a published softening equation, tested on a held-out treatment and with term-stability reported;
  5. held-out-temperature and held-out-treatment evaluation of postharvest SciML. Every published SciML paper found tests only temporal extrapolation.

### Cited Findings
- Kinetic or physics-informed NN for avocado firmness already exists — [van der Sman et al., doi 10.1016/j.postharvbio.2025.113898](https://doi.org/10.1016/j.postharvbio.2025.113898)
- A kinetic-informed NN with a tomato case and temporal-extrapolation split already exists — [Guo et al., doi 10.1016/j.postharvbio.2025.114103](https://doi.org/10.1016/j.postharvbio.2025.114103)
- A PINN for kiwi softening with transfer learning exists — [Ma et al., doi 10.26434/chemrxiv-2025-t2r5k](https://doi.org/10.26434/chemrxiv-2025-t2r5k)
- A PINN for avocado stem-end rot with temporal holdout exists — [Guo & Chauhan, doi 10.64898/2026.10.29.762723](https://doi.org/10.64898/2026.10.29.762723)
- Mechanistic-plus-NIR fusion for kiwifruit firmness exists — [Xiao & Li, doi 10.1016/j.compag.2021.106651](https://doi.org/10.1016/j.compag.2021.106651)
- The concept of physics simulations training cheaper ML models was proposed for postharvest twins — [Defraeye et al. 2021, doi 10.1016/j.tifs.2021.01.025](https://doi.org/10.1016/j.tifs.2021.01.025)
- ML residual correction of a mechanistic shelf-life model exists, for respiration and CO2 rather than ethylene — [doi 10.3390/agriengineering8100431](https://doi.org/10.3390/agriengineering8100431)
- No citing paper of Gwanpua 2018 applies ML to its ethylene module (full OpenAlex citer list, Q1) — [OpenAlex](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- No SBI or NPE application in postharvest or food kinetics was found — [search record](https://arxiv.org/pdf/2207.05636)

### Inferences
- The safest novelty statement: "To our knowledge, this is the first application of amortised simulation-based inference, and of neural emulation with hierarchical Bayes, to a mechanistic fruit-ripening (ethylene) model. It is also the first postharvest scientific-ML study to evaluate on held-out temperatures and treatments, not only later time points."
- State it as absence of evidence. Google Scholar and Scopus were not searched.
- The UDE itself is **not** novel in kind (PINN and KiNN exist for avocado and tomato firmness). Its contribution is the held-out-treatment failure and the term-instability finding, which no published fruit SciML paper reports.
- Positioning sentence for the write-up: the field's own reviews (Xiong 2026; Jayavigneshwaran 2026; Guo 2026) ask for external validation, uncertainty quantification and transfer protocols. The project's preregistered, grouped and calibrated design answers those asks on a small scale.

### Gaps
- Not checked: the IJCAI 2026 "Hybrid Modeling Framework for Crop Prediction Tasks via Dynamic Parameter Calibration" (doi 10.24963/ijcai.2026/826), which may contain an amortised-calibration idea in crop science. It surfaced in search but was not opened.
- Not checked: SBI in crop and phenology modelling outside postharvest (e.g., APSIM/DSSAT emulators with Bayesian calibration). A claim like "first SBI in plant science" would need this checked. Restrict the claim to postharvest and fruit ripening.
