# Mechanistic models of fruit ethylene production and ripening, with a focus on tomato

Notes compiled 6 Dec 2026. Every item says how much of the source was read. "Full text" means the paper itself was read (the local Gwanpua 2018 PDF, the ETHY paper on PMC, Ciptaningtyas 2022 on PMC, Liu 2015 on PMC). "Abstract/record only" means only an abstract, catalogue record or search snippet was seen. Items under "Inferences" are reasoning by the note writer, not claims from the sources.

Local copy used for Gwanpua 2018: `papers/ethylene_modeling/Gwanpua_2018_Hass_Ethylene_Model.pdf` (text extracted with pypdf).

---

## Q1. Which mechanistic or kinetic models of climacteric ethylene production exist? (structure, species, data, validation)

### Takeaway
There are three families. (1) Lumped "quality-kinetics" switch models from the Leuven/Wageningen/Massey postharvest school: Tijskens, Hertog, Schouten, Gwanpua. Gwanpua 2017 (apple, 1-MCP) is the parent of Gwanpua 2018 (avocado). (2) Biochemical pathway models: ETHY (Génard & Gouble 2005, peach) models SAM to ACC to ethylene with respiration and ATP. Van de Poel et al. 2014 (tomato) is a gene-expression-to-enzyme-to-metabolite model of the ACS/ACO/MACC pathway, and a 2024/2025 Hertog-group extension adds receptors, CTRs and EIN2. (3) Molecular and genetic accounts of System 1 to System 2 (Barry 2000; Liu 2015; Kevany 2007; Aprilyanto 2025). These are qualitative, not ODE models. I found no published model that explicitly treats the fruit System-2 switch as a bistable dynamical system.

### Cited Findings

**Gwanpua, Qian & East (2018). Modelling ethylene regulated changes in 'Hass' avocado quality. Postharvest Biology and Technology 136: 12-22. DOI 10.1016/j.postharvbio.2017.10.002 (full text, local PDF)** — [DOI](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- System-1 to System-2 is modelled as a logistic switch of the climacteric state fclim from about 0 to about 1. The rate is ethylene-dependent through Michaelis-Menten kinetics: dfclim/dt = kclim·[C2H4]/(Km,clim+[C2H4])·fclim·(1−fclim) (Eq. 1). The authors state the switch is "similar to the approach used by Gwanpua et al. (2017)", i.e. the apple model. They note that in theory Eq. 1 means a fruit with no ethylene never starts ripening. — local PDF, Sec. 3.1.1
- Endogenous ethylene balance: d[C2H4]/dt = Vmax,C2H4·dfclim/dt − kdiff([C2H4]−[C2H4]out) (Eq. 2). Measured efflux = kdiff·[C2H4]·ρ·10^9·86400 (Eq. 4). kdiff is a lumped parameter covering skin diffusion, intercellular diffusion and cell permeation. — local PDF, Sec. 3.1.1
- Quality submodels: firmness and hue each decay toward a fixed floor (Ffix, Huefix). The decay is driven by an active enzyme system made from an inactive precursor at an ethylene-dependent Michaelis-Menten rate (Eqs. 5-10). Temperature enters every rate constant through Arrhenius with Tref = 283 K (Eq. 11). — local PDF, Secs. 3.1.2-3.1.4
- Data: a single batch of New Zealand 'Hass' fruit stored at 5, 10 and 20 °C × air, 1 or 10 µL/L ethylene (9 calibration treatments, 20 fruit per barrel). Ethylene was measured on 5 fruit. "Validation" was 3 extra barrels (about 0.06 µL/L ethylene, same 3 temperatures) from the same batch. The paper states: "This single batch of fruit was used for generating data for both model calibration and validation." — local PDF, Secs. 2.1-2.1.2, Table 1
- Fitting: weighted least squares on normalised data in MATLAB ode15s using OptiPa (Hertog et al. 2007). — local PDF, Sec. 3.2

**Gwanpua, Verlinden, Hertog, Nicolai & Geeraerd (2017). A mechanistic modelling approach to understand 1-MCP inhibition of ethylene action and quality changes during ripening of apples. J. Sci. Food Agric. DOI 10.1002/jsfa.8244 (abstract/record only)** — [zendy record](https://zendy.io/title/10.1002/jsfa.8244); [ISHS precursor](https://ishs.org/ishs-article/1154_6/)
- Coupled ODEs for 1-MCP inhibition of apple ripening. Calibrated on ethylene production, ethylene-receptor expression, firmness and background colour of untreated and 1-MCP-treated apples. Overall adjusted R² of 95%. "Validated using an independent dataset." — [search record](https://zendy.io/title/10.1002/jsfa.8244)
- Conclusion: low 1-MCP blocking efficacy was the most likely cause of partial response to delayed treatment and of poor response in late-picked apples. The model also covered time from harvest to treatment and harvest maturity. — same record
- The ISHS precursor assumed ethylene acts by binding receptors and triggering a cascade that ends in ethylene response factors (ERF). It explained more than 96% of variation in ethylene, firmness and colour. — [ISHS 1154_6](https://ishs.org/ishs-article/1154_6/)

**Génard & Gouble (2005). ETHY. A theory of fruit climacteric ethylene emission. Plant Physiology 139: 531-545. DOI 10.1104/pp.105.063339 (full text, PMC)** — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- One compartment, with states internal MACC, ACC, C2H4, CO2, O2 and ATP. Dilution by fruit growth, Fick skin diffusion, ACC conjugation to MACC (k4), and a generalised Michaelis-Menten ACC-oxidase term with O2 as cosubstrate and CO2 as inhibitor. ACC synthesis is proportional to ATP, ATP comes from respiration, and respiration is a growth-plus-maintenance form with Q10 = 2. — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- Autocatalysis is up-regulation of ACS and ACO by C2H4, proportional to C2H4 concentration. The paper does not use the "System 2" label. — same
- About 15 listed parameters plus 2 for skin permeability. Most come from the literature or assumptions. Only q_g and q_m (from respiration) and k_S and k_O (from C2H4 data) were fitted by nonlinear least squares. — same
- Data: peach 'Suncrest' at INRA Avignon, 1993, 1996 and 1997, with leaf:fruit ratios and irrigation treatments (10 year×treatment combinations). Validation was cross-validation by year×treatment. C2H4 RMSE was 89 and RMSEP 107 µmol h⁻¹ m⁻³. — same
- Key claim: an adequate ethylene rise was predicted without any rise in respiration, so the respiratory climacteric may not be needed for ripening. — same

**Van de Poel et al. (2014). A transcriptomics-based kinetic model for ethylene biosynthesis in tomato (Solanum lycopersicum) fruit: development, validation and exploration of novel regulatory mechanisms. New Phytologist 202(3): 952-963. DOI 10.1111/nph.12685 (abstract/record only)** — [zendy](https://zendy.io/title/10.1111/nph.12685); [researchportal.be](https://researchportal.be/nl/node/3923825)
- Describes "the transfer of genetic information into abundance and metabolic activity of proteins for the entire ethylene biosynthesis pathway during fruit development and ripening of tomato". It was then "validated successfully against several ripening mutants previously described in the literature". — [record](https://zendy.io/title/10.1111/nph.12685)
- In silico findings: the dead-end MACC side branch "might have a strong effect on eventual ethylene production", and the model points to possible (post-)translational regulation of ACC oxidase. — same
- Authors (from the citing preprint): Van de Poel, Bulens, Hertog, Nicolai, Geeraerd (and others). — [bioRxiv 2024 snippet](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf)

**Kinetic modeling of ethylene biosynthesis and signaling pathways in ripening tomato fruit. bioRxiv 2024, DOI 10.1101/2024.08.26.607967 (preprint; full text blocked (HTTP 403), only search snippets seen)** — [bioRxiv](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf)
- Described as "a comprehensive integrated kinetic model on ethylene biosynthesis and signaling during tomato fruit ripening and postharvest storage covering its main transcript, proteins and metabolites". It was validated against further data on off-vine ripening fruit, including 5 µL/L 1-MCP. — snippets via search
- Structure from snippets: ACC made from SAM by ACS members with rate constant kACS, then ACC to internal ethylene by ACO members (kACO). Each ACS and ACO member degrades with a generic rate constant. Receptors signal to CTRs, which phosphorylate and inhibit EIN2. Four CTR homologs are identified in tomato. — snippets
- It criticises earlier lumped models (including the apple 1-MCP model) because they "cannot describe the specific contribution of individual receptor members, the role of homodimers and heterodimers, the contribution of CTRs and EIN2". It says the 2014 model did not cover receptors, CTRs, EIN2 or feedback to biosynthesis. — snippets
- A 2025 OUP/Society for Experimental Biology (Journal of Experimental Botany) record titled "Gene expression driving ethylene biosynthesis and signaling pathways in ripening tomato fruit; a kinetic modelling approach" lists Hertog as an author. It looks like the peer-reviewed version, but I could not confirm the DOI, full author list or whether it matches the preprint. — [catalogue record](https://katalog.dhi-paris.fr/vufind/Record/NLM384253229)

**Van de Poel et al. (2012). Targeted systems biology profiling of tomato fruit reveals coordination of the Yang cycle and a distinct regulation of ethylene biosynthesis during postclimacteric ripening. Plant Physiology 160: 1498-1514 (open on PMC, only snippets read; DOI not verified)** — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- Reports a kinetic network model that predicts fruit ethylene production and underlying metabolite and protein changes from gene expression data alone. Finds that a distinct regulatory mechanism shuts ethylene down after the climacteric peak, proposed as a way to delay senescence. — search snippets citing PMC3490579

**Van de Poel et al. (2014). Tissue specific analysis reveals a differential organization and regulation of both ethylene biosynthesis and E8 during climacteric ripening of tomato. BMC Plant Biology 14: 11. DOI 10.1186/1471-2229-14-11 (abstract/snippet only)** — [PMC3900696](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3900696/)
- SAM, ACC, MACC and ACS/ACO activity measured per tissue. The pathway "is organized and regulated in a tissue specific way". — same

**Molecular System 1/System 2 accounts for tomato (not ODE models)**
- Barry, Llop-Tous & Grierson (2000). The regulation of 1-aminocyclopropane-1-carboxylic acid synthase gene expression during the transition from System-1 to System-2 ethylene synthesis in tomato. Plant Physiology (2000; journal and year from memory and citing papers, not from the PMC snippet). System 1 relies on LeACS1A and LeACS6 and is auto-inhibitory. System 2 relies on LeACS2 and LeACS4 and is autocatalytic. A small, developmentally regulated, ethylene-independent part of ACS2/ACS4 expression starts the switch. — [PMC59060](https://pmc.ncbi.nlm.nih.gov/articles/PMC59060)
- Liu, Pirrello, Chervin, Roustan & Bouzayen (2015). Ethylene control of fruit ripening: revisiting the complex network of transcriptional regulation. Plant Physiology 169(4): 2380-2390. DOI 10.1104/pp.15.01361 (full text, first 100k characters). Reports 14 putative tomato ACS and 6 ACO genes. ACS2/ACS4 and ACO1/ACO4 are the main ripening genes. RIN binds the ACS2, ACS4 and ACO1 promoters. rin, nor and Cnr are not rescued by exogenous ethylene. Receptor transcripts do not track protein levels, which points to post-translational control. The authors suggest System 2 may not be the only mechanism behind autocatalysis. — [PMC4677914](https://pmc.ncbi.nlm.nih.gov/articles/PMC4677914)
- Kevany, Taylor, Dal Cin & Klee (2007). Ethylene receptor degradation controls the timing of ripening in tomato fruit. The Plant Journal 51(3): 458-467. DOI 10.1111/j.1365-313x.2007.03170.x (abstract only). Receptors are rapidly degraded in ethylene, probably through the 26S proteasome. Receptor levels "modulate timing of the onset of fruit ripening by measuring cumulative ethylene exposure". — [scilit record](https://www.scilit.net/publications/4804035b2f2ae45893eaf78f27640941)
- Aprilyanto et al. (2025). A comprehensive model of tomato fruit ripening regulation by the transcription factors NOR-like1, NAC-NOR, and MADS-RIN. Plant Physiology 198(3). DOI 10.1093/plphys/kiaf291 (abstract/metadata only; a conceptual genetic model, not kinetic). NL1 and NOR together start ripening and ethylene production, and MADS-RIN is the main driver of ripening processes after that. — [PMC12305540](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12305540/)

**Bistability**
- Searches found no fruit-ripening paper that treats System-2 ethylene as a bistable switch (hysteresis, two stable steady states). The general theory of monostable and bistable biological switches exists. — [arXiv 2104.04227](https://arxiv.org/pdf/2104.04227.pdf)
- A network-topology modelling paper on ethylene signalling kinetics exists for growth responses, not fruit: "Analysis of Network Topologies Underlying Ethylene Growth Response Kinetics" (title only; authors and journal not verified). — [PMC5003821](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5003821/)

### Inferences
- The Gwanpua switch is a logistic (Verhulst) equation in fclim, so fclim = 1 is an absorbing state. It is an irreversible, one-way switch, not a bistable one, and it cannot model System-1 autoinhibition. System 1 shows up only as the initial ethylene seed. This is why Eq. 1 needs a positive ethylene seed. The project already lists that as an assumption.
- As published, Eqs. 1-2 make ethylene production proportional to dfclim/dt. Emission therefore rises and falls as the switch passes through its fastest point (peak near fclim = 0.5), which gives a hump-shaped curve. (This reading of Eq. 2 is from the extracted text; the project should confirm it against the PDF typeset equation, because pypdf garbled the layout.) If Eq. 2 instead used Vmax·fclim, emission would rise to a plateau with no post-climacteric fall. Either way, the decline speed is not set by any separate biological process. Van de Poel 2012 documents an active post-climacteric shutdown in tomato that the lumped model does not represent.
- Model granularity ranges from Gwanpua (5 states, about 10-15 fitted parameters) through ETHY (6 states, 4 fitted) to Van de Poel and the Hertog group (dozens of transcript, protein and metabolite states fed by RNA-seq). With only a 5-point emission curve, the project's data can support only the lumped end of this range.

### Gaps
- Could not read the Van de Poel 2014 New Phytologist full text (equations, parameter count, which mutants, quantitative fit) or the 2024 preprint and 2025 JXB version (blocked or not found). Equation details for those are second-hand from snippets.
- Did not locate the original Tijskens/Polderdijk "generic quality kinetics" papers or Hertog et al. 2003 avocado MA model. Hertog 2003 is cited in Gwanpua 2018 (local PDF) as modelling softening and colour as proportional to gas exchange. These are older classics; their exact citations were not verified here.
- Did not find a dedicated Arabidopsis or fruit ethylene-signalling ODE model with a bistability analysis (e.g. Díaz & Álvarez-Buylla-type signalling models). Treat as possibly existing but unverified.

---

## Q2. Which have been applied or fitted to tomato? Any multi-lab or external validation?

### Takeaway
Tomato-specific mechanistic ethylene models come almost entirely from one lineage: the KU Leuven / Hertog / Van de Poel line (2012 and 2014 models, 2024/2025 signalling extension). They are driven by transcript data and validated against literature mutants and off-vine/1-MCP experiments from the same group. Other tomato "ripening models" (Tijskens, Schouten, Hertog, Ciptaningtyas, Šalagovič) model colour or firmness with biological age or empirical sigmoids and do not model ethylene. I found no mechanistic ethylene model fitted to Ailsa Craig or Micro-Tom, and none tested on data from independent labs. In that respect the project's pre-registered two-lab external test looks unusual.

### Cited Findings
- Van de Poel 2014 (tomato): validated "against several ripening mutants previously described in the literature" (mutant identities not seen). — [record](https://zendy.io/title/10.1111/nph.12685)
- 2024 preprint / 2025 JXB (tomato): validated against further off-vine ripening data including 1-MCP (5 µL/L). Cultivar not confirmed. — [bioRxiv](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf)
- Hertog, Lammertyn, Desmet, Scheerlinck & Nicolaï (2004). The impact of biological variation on postharvest behaviour of tomato fruit. Postharvest Biol. Technol. 34: 271-284 (abstract only). A probabilistic kinetic colour model where biological age is a random variable. Cultivars 'Quest', 'Style' and 'Tradiro' at 12, 15 and 18 °C. No ethylene. — [UHasselt record](https://documentserver.uhasselt.be/handle/1942/2251); [Lirias](https://lirias.kuleuven.be/1090377)
- Hertog et al. (2007), the follow-up for dynamic temperature, applied to 'Tradiro' colour data (record only). — [record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........4cb6a6d8162093cdf958560b09c4cb7b)
- Schouten et al. (2007). Modelling quality attributes of truss tomatoes: linking colour and firmness maturity (abstract only). The colour precursor at harvest depends on "colour biological age at harvest". Batch biological ages for colour and firmness are linearly related, and the relation "varies per grower, but not per season". — [WUR](https://research.wur.nl/en/publications/modelling-quality-attributes-of-truss-tomatoes-linking-colour-and/)
- Tijskens & Evelo: tomato colour in storage at optimal and suboptimal temperatures, using a logistic function corrected for biological age (record only). — [IIFIIR](https://iifiir.org/en/fridoc/modelling-colour-of-tomatoes-during-postharvest-storage-101134)
- Šalagovič, Verboven, Hertog & Nicolaï: a Gompertz growth model with a "universal switch function" (derivative of fresh weight) triggering ripening, linked to colour and firmness. "Calibrated and validated on experimental data collected over several years" ('Merlice', Belgium; abstract only). No ethylene. — [ISHS 1382_27](https://ishs.org/ishs-article/1382_27/); [Mendeley data](https://data.mendeley.com/datasets/n7nbhmcchh/1)
- Tran, Hertog et al. (2017). Frontiers in Plant Science, DOI 10.3389/fpls.2017.00608 (snippet only). A kinetic growth model used to quantify fruit-to-fruit variation in physiological maturation (biological age) of field tomatoes. No ethylene. — [Frontiers](https://dx.doi.org/10.3389/fpls.2017.00608)
- Ciptaningtyas et al. (2022). Modeling the metachronous ripening pattern of mature green tomato as affected by cultivar and storage temperature. Scientific Reports 12: 8241. DOI 10.1038/s41598-022-12219-z (full text). An empirical sigmoid in a* vs days, with time lag cubic in temperature (12-30 °C). Cultivars 'Miracle', 'Rei-getsu' and 'Momotaro York'. Ethylene not modelled "because ethylene is hard to measure" (the authors' earlier work used cumulative ethylene). No independent validation. — [PMC9114344](https://pmc.ncbi.nlm.nih.gov/articles/PMC9114344/)
- Schouten, Natalini, Tijskens, Woltering & van Kooten (2010). Modelling the firmness behaviour of cut tomatoes. Ethylene or 1-MCP treatment of whole fruit before slicing had minimal effect on slice firmness (record only). — [AGRIS](https://agris.fao.org/search/es/records/65df857c6eef00c2cea2fc34)
- ETHY authors ran the model with tomato's maintenance-respiration coefficient to reproduce rising CO2 and falling O2 in tomato. The results were "data not shown", so it is not a tomato fit. — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- External-validation practice in the lumped models: Gwanpua 2018 validated on held-out barrels from the same single batch (local PDF). ETHY used leave-one-year×treatment-out cross-validation within one orchard and cultivar ([PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)). Gwanpua 2017 reports an "independent dataset" without further detail ([record](https://zendy.io/title/10.1002/jsfa.8244)).

### Inferences
- In the papers found, "validation" means a held-out treatment or year from the same lab and cultivar. None used an independent lab or pre-registration. The project's design (pre-registered, one-time test on two independent lab clusters) is stricter than the published norm in this field, and that is a legitimate selling point.
- No lumped two-state Gwanpua-type model appears to have been published for tomato. The project's transfer looks novel as a model application, though not as model theory.

### Gaps
- Cultivar(s) in Van de Poel 2012/2014 and the 2024/2025 model are not confirmed. I recall 'Bonaparte' for 2012, but this is unverified.
- No search result tied any kinetic ethylene model to Ailsa Craig, Micro-Tom, or to fitted rin/nor/Nr ethylene curves (only "validated against literature mutants").

---

## Q3. Has anyone transferred a ripening model across species, and how was the transfer judged?

### Takeaway
Explicit cross-species transfer with a formal test is rare. The clearest precedent is inside the Gwanpua lineage itself: the apple 1-MCP model's logistic climacteric switch (2017) was reused for avocado (2018), and the only test was held-out data from the same avocado batch. Other "transfers" are cultivar-to-cultivar (mango 'Keitt' to 'Kent'), generic-vs-batch-specific parameter splits (Chilean 'Hass'), or proposed but untested (ETHY to apple and tomato). I found no avocado-to-tomato or apple-to-pear transfer paper.

### Cited Findings
- Gwanpua 2018 states the avocado switch is "similar to the approach used by Gwanpua et al. (2017)", the apple 1-MCP model. Validation was a sub-dataset from the same fruit batch. — local PDF, Secs. 2.1, 3.1.1, 5
- Mango: a kinetic firmness model with temperature and ethylene for 'Keitt' and 'Kent'. It examined how far kinetic parameters carry over between cultivars and what variation remains. Only a partial 'Kent' parameter set could be estimated because fruit often arrived already well softened. — [Frontiers 2018, DOI 10.3389/fpls.2018.01647](https://dx.doi.org/10.3389/fpls.2018.01647)
- Chilean 'Hass' softening model (preprint): most parameters treated as generic, with two fruit-specific ones (F0 firmness at harvest, E0 enzyme complex at harvest). Explained 87.6% of variation across regions and batches. — [CI²MA preprint pp20-30](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf)
- ETHY authors propose extension to apple and used tomato respiration only informally. — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- Gwanpua 2018 suggests sorting parameters into generic (activation energies, Ffix, Huefix), batch- or fruit-specific (fclim,0, F0, Hue0) and influential but probably stable (Km,clim, kclim,ref, Vmax). — local PDF, Sec. 4.4

### Inferences
- The field's de facto standard for "transferability" is which parameters must be re-estimated (fruit-specific) and which can stay fixed (generic). The project could frame its transfer the same way. Report which avocado parameters were kept, which were refit, and how test-A performance depended on that split. Its comparison against statistical baselines on external labs goes further than any transfer evaluation found.
- Gwanpua's own suggestion that fclim,0 is the natural batch-specific stochastic variable maps directly onto tomato harvest-stage variation (Q4).

### Gaps
- Did not find a review that systematically compares the same mechanistic ripening model across species. One may exist in the Hertog/Nicolaï reviews, but it was not located.

---

## Q4. Which mechanistic ingredients matter for tomato ethylene curve shape that a two-state model lacks?

### Takeaway
The literature points to seven ingredients the two-state Gwanpua structure does not represent: (1) maturity at harvest and fruit-to-fruit biological-age spread; (2) a developmental, ethylene-independent trigger (RIN/NOR to ACS2/4); (3) receptor amount and turnover (cumulative-exposure clock; 1-MCP); (4) an explicit ACC pool with MACC drain and ACO limitation; (5) an active post-climacteric shutdown; (6) respiration, O2/CO2 and ATP coupling plus temperature history; (7) tissue heterogeneity.

### Cited Findings
- **Harvest maturity / biological age**: a probabilistic kinetic model with biological age as a random variable describes batch spread of tomato colour ([Hertog 2004](https://documentserver.uhasselt.be/handle/1942/2251)). Colour precursor at harvest depends on biological age, and the relation varies by grower ([Schouten 2007](https://research.wur.nl/en/publications/modelling-quality-attributes-of-truss-tomatoes-linking-colour-and/)). Tijskens et al. trace biological variance back to maturity stage at harvest ([search summary of Schouten thesis / Tijskens](https://agris.fao.org/search/zh/records/65dfb9ad63b8185d9cae49d1)). Gwanpua 2018 names fclim,0 as the batch- or fruit-specific stochastic variable (local PDF, Sec. 4.4). In the apple model, harvest maturity changes 1-MCP efficacy ([Gwanpua 2017 record](https://zendy.io/title/10.1002/jsfa.8244)).
- **Developmental trigger**: part of ACS2/ACS4 induction is developmental and ethylene-independent ([Barry 2000](https://pmc.ncbi.nlm.nih.gov/articles/PMC59060)). NOR and NL1 start ripening and ethylene ([Aprilyanto 2025](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12305540/)). rin, nor and Cnr are not rescued by ethylene ([Liu 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4677914)). Gwanpua Eq. 1 has no such route: without ethylene, ripening never starts (local PDF).
- **Receptor turnover / 1-MCP**: receptor degradation in ethylene sets ripening timing through cumulative exposure ([Kevany 2007](https://www.scilit.net/publications/4804035b2f2ae45893eaf78f27640941)). Receptor protein does not track transcript ([Liu 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4677914)). The 1-MCP apple model adds receptor blocking ([Gwanpua 2017](https://zendy.io/title/10.1002/jsfa.8244)). The tomato signalling model resolves individual receptors, CTRs and EIN2 ([bioRxiv 2024](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf)). Mata et al. (2021, Postharvest Biol. Technol.) studied tomato receptors, CTRs and EIN2 under 1-MCP (record only, findings not seen; [search record](https://researchportal.be/nl/node/7410631)).
- **ACC pool / MACC / ACO**: MACC formation may strongly affect ethylene output, and ACO may be post-translationally regulated ([Van de Poel 2014](https://zendy.io/title/10.1111/nph.12685)). ETHY includes ACC conjugation to MACC, though its sensitivity to k4 was low ([PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)). ACO can be rate-limiting under some conditions ([search summary citing PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)).
- **Post-climacteric shutdown**: tomato ethylene is actively shut down after the peak ([Van de Poel 2012, PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)).
- **Respiration, gases, temperature**: ETHY was most sensitive to temperature (−71% to +170% output for ±20% change) and to respiration/ATP parameters ([PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)). Tomato colour onset is slower at 30 °C than at 20-25 °C, a non-monotone temperature response that one Arrhenius term cannot capture ([Ciptaningtyas 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9114344/)). Dynamic temperature histories require models built for them ([Hertog 2007 record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........4cb6a6d8162093cdf958560b09c4cb7b); [Ciptaningtyas 2022 future work](https://pmc.ncbi.nlm.nih.gov/articles/PMC9114344/)).
- **Tissue heterogeneity**: SAM, ACC, MACC and ACS/ACO are organised per tissue ([Van de Poel BMC Plant Biol 2014](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3900696/)). Gwanpua lumps all diffusion into kdiff (local PDF, Sec. 3.1.1).

### Inferences
- For a curve-SHAPE question, the cheapest additions that the literature supports are:
  - (a) a population or biological-age layer: fclim,0 or a time shift drawn from a distribution across fruit (Hertog/Tijskens style), so that the mean curve of a lab cluster is a mixture of individual curves. This probably explains much of why a flexible template beats a single mechanistic trajectory once 2 points are known.
  - (b) a small ethylene-independent trigger term in Eq. 1, e.g. dfclim/dt = (k0 + kclim·[C2H4]/(Km+[C2H4]))·fclim(1−fclim), which removes the need for a positive gas seed.
  - (c) a decline or shutdown term (e.g. Vmax decaying after the climacteric) to fit the falling limb.
  All three are "known ingredients" with tomato-specific evidence. None requires new biology.
- Receptor and 1-MCP or ACC/MACC layers need data the project does not have (receptor protein, ACC/MACC, 1-MCP treatments). They belong in future work, not the current model.

### Gaps
- No source quantified how much of tomato ethylene curve-shape variance comes from harvest-stage spread versus intrinsic kinetics.
- Respiration coupling for tomato specifically (respiratory climacteric timing vs ethylene peak) was not covered by a model found here beyond ETHY's informal remark.

---

## Q5. Identifiability findings in similar models and how they were resolved

### Takeaway
Formal identifiability analysis (structural or profile likelihood) is essentially absent from fruit-ethylene models. The papers handle over-parameterisation pragmatically: they fix correlated parameters to zero, fix initial pools at 100%, take most parameters from the literature, and use one-at-a-time sensitivity analysis. Gwanpua 2018 explicitly reports that enzyme-degradation and synthesis rates could not be estimated together, and it postpones the "fixable parameter" question to future multi-region, multi-maturity data.

### Cited Findings
- Gwanpua 2018: "As the rate constants for the degradation of the enzyme system are correlated to the respective rate constants for synthesis of the enzyme system, it is not possible to reliable estimate both together." Degradation rates and their Ea were fixed at 0. Ea for firmness, hue and ethylene biosynthesis were fixed at 0, so temperature acts only through enzyme synthesis and the climacteric-transition rate. Precursor pools were fixed at 100%. "These model reductions were aimed at avoiding model over-parameterization." — local PDF, Sec. 3.2 and Table 2 footnote
- Gwanpua 2018 used one-at-a-time sensitivity analysis. Outputs were most sensitive to Km,clim, kclim,ref and Vmax. Km,clim has positive and fclim,0 negative relative sensitivity on firmness and hue. Initial efflux φeff,0 had negligible effect. Stated next step: "identifying the fixable parameters ... using data from avocado sourced from different geographical regions, and harvested over a wide range of maturity." — local PDF, Sec. 4.4
- ETHY: only 4 parameters fitted, the rest from literature or assumption. One-at-a-time sensitivity ±1-100%. Standard errors reported for some estimates. No formal identifiability analysis. — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- Mango: only a partial parameter set was identifiable for 'Kent', because data started late in softening (a practical-identifiability problem caused by the sampling window). — [Frontiers 2018](https://dx.doi.org/10.3389/fpls.2018.01647)
- General methods: profile likelihood is the standard tool for practical identifiability in ODE models (flat or multi-modal profiles signal non-identifiability). — [arXiv 2405.08177, "Parameter identifiability, parameter estimation and model prediction for differential equation models"](https://arxiv.org/pdf/2405.08177) (authors not verified). Fisher-information approaches can mislead for nonlinear ODEs. — ["On structural and practical identifiability", arXiv 2102.05100](https://ar5iv.labs.arxiv.org/html/2102.05100) (authors not verified). There is a plant-growth-model example of profile-likelihood-based identifiability indices. — [PMC10860401](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10860401/)

### Inferences (note writer's analysis of the Gwanpua structure; check before using)
- **Km,clim × kdiff confounding.** If ethylene exchange is fast relative to the switch, [C2H4] relaxes to quasi-steady state. Measured efflux (∝ kdiff·[C2H4]) then tracks production and is almost independent of kdiff. The switch, however, sees [C2H4]/(Km,clim + [C2H4]), and [C2H4] ≈ production/kdiff. So kdiff and Km,clim enter mainly as the product Km,clim·kdiff. That is a near-structural non-identifiability. Any error or prior in kdiff will push Km,clim in the opposite direction. This is a candidate explanation for the project's Km,clim bias in synthetic recovery, and it is cheap to test with a 2-D profile of (Km,clim, kdiff).
- **fclim,0 × kclim time-shift confounding.** In a logistic, a larger initial fraction and a faster rate both move the inflection earlier. With 5 time points, fclim,0, kclim and Km,clim will be strongly correlated. Gwanpua's opposite-sign sensitivities for Km,clim and fclim,0 are consistent with this.
- **Remedies used or suggested in the field:**
  - Reparameterise to identifiable combinations: e.g. a dimensionless threshold Km,clim·kdiff/Vmax, and the time of half-switch instead of (fclim,0, kclim).
  - Fix parameters from literature or the parent species, as Gwanpua did for degradation rates and Ea.
  - Treat fclim,0 as fruit- or batch-specific and the kinetic constants as generic (Gwanpua 2018 Sec. 4.4; Chilean 'Hass' F0/E0 split).
  - Use informative priors in a Bayesian or hierarchical fit.
  - Design data to span maturity stages and exogenous-ethylene doses, as Gwanpua proposes.

### Gaps
- Found no fruit-ethylene paper that reports a profile-likelihood or structural identifiability analysis (e.g. DAISY, StructuralIdentifiability.jl, GenSSI). This gap is itself a finding, but a targeted search in Postharvest Biol. Technol. 2020-2026 might still turn one up.
- Whether Van de Poel 2014 or the 2024/2025 model report identifiability or sensitivity could not be checked (full texts not accessed).

---

## Q6. Future-work directions named by the papers themselves, and options for this project

### Takeaway
The papers' stated next steps are: (1) identify generic vs batch-specific ("fixable") parameters with multi-region and multi-maturity data (Gwanpua 2018); (2) extend to batch-specific ripening and ripening-protocol design (Gwanpua 2018); (3) study MACC/ACC N-malonyltransferase regulation, extend to other species, and use the model for genetic variability (ETHY); (4) add receptor-member, CTR and EIN2 detail (2024 preprint); (5) handle dynamic temperatures (Ciptaningtyas 2022; Hertog 2007).

### Cited Findings
- Gwanpua 2018: next step is identifying fixable parameters with fruit from different regions and a wide range of maturity. With batch-specific extension the model could be used to design ethylene ripening protocols. — local PDF, Secs. 4.4, 5
- ETHY: study regulation of ACC N-malonyltransferase (k4), extend to apple, analyse genetic variability in C2H4 production. — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- Van de Poel 2014: hypotheses for testing are MACC-branch control and post-translational ACO regulation. — [record](https://zendy.io/title/10.1111/nph.12685)
- 2024 tomato signalling preprint: lumped models are inadequate for receptor-member, homo/heterodimer, CTR and EIN2 contributions, which motivates finer models. — [bioRxiv](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf)
- Ciptaningtyas 2022: build a prediction model for fluctuating storage temperatures. — [PMC9114344](https://pmc.ncbi.nlm.nih.gov/articles/PMC9114344/)
- Mango 2018: more complete data at early softening are needed to identify all parameters for the second cultivar. — [Frontiers 2018](https://dx.doi.org/10.3389/fpls.2018.01647)
- Liu 2015: clarify the molecular mechanisms behind ethylene response specificity. No explicit call for mathematical models. — [PMC4677914](https://pmc.ncbi.nlm.nih.gov/articles/PMC4677914)

### Inferences: concrete future-work options for this project, ranked roughly by cost
1. **Identifiability audit (no new data).** Profile likelihoods for Km,clim, kdiff, kclim, fclim,0 and Vmax on the real Ailsa Craig training data. Then reparameterise into identifiable groups and repeat synthetic recovery. This directly addresses the Km,clim bias and fills a gap the literature leaves open.
2. **Population / biological-age layer (no new data).** Make fclim,0 (or a lag time) a random effect across fruit or labs, following Hertog 2004 and Tijskens. Compare the mechanistic mixture curve against the template baseline on the same pre-registered metrics in a new, separately pre-registered test. Do not reuse test-A data as if fresh.
3. **Ethylene-independent trigger plus post-climacteric decline term.** Two extra parameters with tomato-specific justification (Barry 2000; Aprilyanto 2025; Van de Poel 2012). Check whether the gas seed can then be dropped.
4. **Hybrid "warm-start" variant.** The template won when 2 points were known. A mechanistic prior updated by early points (Bayesian updating of fclim,0 only, keeping kinetics generic) would mirror Gwanpua's generic vs batch-specific split.
5. **Data-dependent extensions (need new measurements):** 1-MCP or exogenous-ethylene dose treatments (receptor layer, after Gwanpua 2017); multiple harvest stages (maturity layer); ACC/MACC assays (pathway layer, after Van de Poel 2014); dynamic temperature runs.
6. **Positioning statement.** As far as these searches show, there is no published lumped Gwanpua-type ethylene model for tomato, no avocado-to-tomato transfer, and no multi-lab pre-registered external test of any fruit ethylene model. The project's contributions are the transfer, the honest external test against statistical baselines, and the identifiability findings, not new mechanism.

### Gaps
- Could not access recent (2020-2026) reviews of postharvest modelling by Hertog or Nicolaï, or digital-twin papers (e.g. Defraeye group), to check whether they list these same open problems. A follow-up search is recommended.
- Could not verify whether any 2025-2026 paper applies hybrid mechanistic-ML methods (e.g. neural ODE or universal differential equations) to fruit ethylene curves.
