# Novelty check: temperature threshold (T*) in the Gwanpua et al. (2018) 'Hass' ethylene loop

Scope note: methods and physiology literature only. I did not take any ripening-time numbers from Hass cold-storage experiments. Search covered general web search, Crossref, OpenAlex (the full list of 37 works citing Gwanpua 2018), the local verified copy of Gwanpua 2018 (`papers/ethylene_modeling/Gwanpua_2018_Hass_Ethylene_Model.pdf`), Massey and KU Leuven repository hits, and Acta Horticulturae records. Semantic Scholar returned HTTP 429 and the Massey repository refused connections, so a few thesis claims below come from search-engine snippets only and are marked as such.

Base citation: Gwanpua, S.G., Qian, Z., East, A.R. (2018). Modelling ethylene regulated changes in 'Hass' avocado quality. *Postharvest Biology and Technology* 136, 12-22. DOI 10.1016/j.postharvbio.2017.10.002. Crossref shows 30 citations and OpenAlex 37 (checked 2026-12-13) — [Crossref](https://api.crossref.org/works?query.bibliographic=Modelling+ethylene+regulated+changes+in+Hass+avocado+quality+Gwanpua), [OpenAlex](https://api.openalex.org/works/https://doi.org/10.1016/j.postharvbio.2017.10.002)

## Q1. Has anyone reported a temperature threshold, stability switch or bifurcation in a fruit ethylene model caused by mismatched production and loss activation energies, and tied it to cold storage?

### Takeaway
I found no paper that does this, for avocado or for any other fruit. No published ethylene model reports a temperature at which the autocatalytic loop changes from decaying to growing. None of the 37 works citing Gwanpua 2018 analyses its stability or storage behaviour, and Gwanpua et al. themselves never compare Ea_diff with Ea_clim.

### Cited Findings
- **The original paper fits the two activation energies but never compares them.** Read from the local PDF, Table 2 gives Ea_diff = 19,000 J/mol (S.D. 10,000) and Ea_clim = 59,000 J/mol (S.D. 7,800). The Ea for ethylene biosynthesis was fixed at 0. The footnote says this allows "temperature effect to be via the change in the climacteric". Fitted rate constants at Tref = 283 K: Vmax,C2H4,ref = 0.49 mol m-3 d-1, kdiff,ref = 1.36 d-1, kclim,ref = 0.35 d-1, Km,clim = 0.016 mol m-3, fclim,0 = 0.24 — [Gwanpua et al. 2018, local copy; publisher page](https://www.sciencedirect.com/science/article/abs/pii/S0925521417306075)
  - Wording consequence: in this model the "59 kJ/mol production" value is the Ea of the climacteric-transition rate constant k_clim. It is not a fitted biosynthesis Ea, so describe it that way.
- Gwanpua et al. define kdiff as "a lumped parameter that incorporates diffusion across the skin". By their description it also covers diffusion through intercellular spaces and permeation across cells (citing Ho et al. 2006, 2008) — [Gwanpua et al. 2018](https://www.sciencedirect.com/science/article/abs/pii/S0925521417306075)
- They note a structural property of Eq. 1: "in the absence of ethylene the fruit can never initiate its ripening". Their remedy is a verbal note that some residual ethylene is always present. They do no stability analysis — [Gwanpua et al. 2018](https://www.sciencedirect.com/science/article/abs/pii/S0925521417306075)
- They attribute slow low-temperature colour change to ethylene that "appears to be significantly suppressed at low temperatures". This is an empirical remark, not an analysis of where the loop's gain crosses 1 — [Gwanpua et al. 2018](https://www.sciencedirect.com/science/article/abs/pii/S0925521417306075)
- Their introduction states the commercial holding practice: "keeping the fruit at between 4 °C to 6 °C". Our T* = 3.9 °C sits at the lower edge of this range — [Gwanpua et al. 2018](https://www.sciencedirect.com/science/article/abs/pii/S0925521417306075)
- Their only sensitivity analysis is one-parameter-at-a-time relative sensitivity of firmness and hue to parameter limits (Fig. 9). It includes no Jacobian, steady-state or gain analysis — [Gwanpua et al. 2018](https://www.sciencedirect.com/science/article/abs/pii/S0925521417306075)
- **None of the citing works analyses stability.** I checked titles and abstracts of all 37 OpenAlex-listed citing works. They cover sensors, ethylene scavengers, package headspace models, SciML/PINN models, Chilean Hass softening models and kiwifruit models. None reports stability, bifurcation or threshold analysis of the Gwanpua loop — [OpenAlex citing list](https://api.openalex.org/works?filter=cites:W2762835097)
- ETHY, the peach climacteric-ethylene theory, includes temperature and internal O2/CO2 effects and skin diffusion. Searches of its abstract and summaries found no temperature-threshold or stability claim — Génard, M., Gouble, B. (2005) *Plant Physiology* 139, 531-545, [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- Searches with "critical temperature" plus autocatalytic ethylene plus cold storage turned up only the Gwanpua model, ETHY, an apple temperature-break thesis and a mango firmness model. None identifies a gain-crossing temperature — [Massey thesis on apple temperature breaks](https://mro.massey.ac.nz/bitstreams/5b734440-0573-4858-a87c-47357ea00b37/download); [Schouten et al. 2018, Front. Plant Sci., DOI 10.3389/fpls.2018.01647](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2018.01647/full)

### Inferences
- On the evidence found, the claim that this model has a production/loss activation-energy mismatch giving a gain-crossing temperature T* inside the commercial holding range appears unpublished.
- Plausibility check from Table 2: G(283 K) = 0.49 × 0.35 × 0.24 × 0.76 / (0.016 × 1.36) ≈ 1.44, assuming R0 = fclim,0. The gain scales as exp(-ΔEa/R·(1/T - 1/Tref)) with ΔEa = 40 kJ/mol, which gives T* ≈ 4.1 °C. That is close to our 3.9 °C; the small gap is probably from a different R0 or rounding.
- Because Ea_diff has S.D. 10 kJ/mol, the difference ΔEa ≈ 40 ± 13 kJ/mol (if the two estimates are independent). Our wide T* interval of about -10 to 13 °C is consistent with that and should be stated up front.
- The mechanism has the same form as Semenov's thermal-explosion criterion in combustion: a high-Ea generation term against a low-Ea loss term. That is a useful analogy for framing. I did not fetch a citation for it, so treat it as background, not a sourced claim.

### Gaps
- Google Scholar full-text search and Model-IT abstract books before 2023 were not searched exhaustively. Unindexed theses or conference abstracts could contain a similar remark.
- I could not read the full text of Gwanpua, Zhao, Jabbar, Bronlund & East (2021, *PBT*, DOI 10.1016/j.postharvbio.2021.111789), a kiwifruit model of low-temperature storage breakdown that cites Gwanpua 2018. I could not confirm whether it discusses temperature-dependent loop behaviour. Its title concerns low temperature-induced disorder, not ethylene loop gain.

## Q2. Which papers did stability, bifurcation, loop-gain or phase-plane analysis of System 1/System 2 ethylene models (tomato, apple, banana, avocado, pear, kiwifruit)?

### Takeaway
I found none for fruit. Fruit ethylene models are calibrated simulation models: Gwanpua 2018 for avocado, Gwanpua 2017 for apple with 1-MCP, Hertog 2016 for kiwifruit, ETHY for peach, and Van de Poel 2014 and a 2024 bioRxiv preprint for tomato. They are fitted and validated, not analysed for fixed points. The System 2 positive-feedback loop is established biologically, but no fruit-model paper found here formally studies its stability.

### Cited Findings
- Tomato: a transcriptomics-based kinetic model of the whole ethylene biosynthesis pathway, used to test regulatory hypotheses in silico. No bifurcation analysis was found in its summary — Van de Poel, B. et al. (2014) *New Phytologist*, [DOI 10.1111/nph.12685](https://nph.onlinelibrary.wiley.com/doi/10.1111/nph.12685)
- Tomato: an ODE model of ethylene biosynthesis and signalling during ripening on and off the vine (bioRxiv preprint, 2024). The excerpts report calibration and validation only — [bioRxiv 10.1101/2024.08.26.607967](https://www.biorxiv.org/content/10.1101/2024.08.26.607967v1.full)
- Apple: coupled ODEs for 1-MCP inhibition of ethylene action and quality — Gwanpua, S.G., Verlinden, B.E., Hertog, M.L.A.T.M., Nicolai, B.M., Geeraerd, A.H. (2017) *J. Sci. Food Agric.*, DOI 10.1002/jsfa.8244 — [Crossref record](https://api.crossref.org/works?query.bibliographic=mechanistic+modelling+approach+understand+1-MCP+inhibition+ethylene+action+quality+changes+ripening+apples+Gwanpua); [summary](https://scispace.com/papers/a-mechanistic-modelling-approach-to-understand-1-mcp-rsefoara6m)
- Kiwifruit: Hertog, M.L.A.T.M., Jeffery, P.B., Gwanpua, S.G., Lallu, N., East, A.R. (2016). A mechanistic model to describe the effects of time, temperature and exogenous ethylene levels on softening of kiwifruit. *PBT* 121. DOI 10.1016/j.postharvbio.2016.08.002. Schouten et al. (2018) describe it as using an ethylene-activated autocatalytic enzyme system — [ResearchGate](https://www.researchgate.net/publication/306418967_A_mechanistic_model_to_describe_the_effects_of_time_temperature_and_exogenous_ethylene_levels_on_softening_of_kiwifruit); [Schouten et al. 2018](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2018.01647/full)
- Biology of the loop: in tomato, System 2 ethylene comes from LeACS2/LeACS4 "controlled in a positive feedback manner". Systems 1 and 2 are regulated in opposite feedback directions — [Barry & Giovannoni-era tomato review, J. Exp. Bot., DOI 10.1093/jxb/erf072](https://dx.doi.org/10.1093/jxb/erf072); [PMC search hits](https://pmc.ncbi.nlm.nih.gov/articles/PMC2724697)
- Targeted searches for bistability, bifurcation, hysteresis or Jacobian combined with ethylene ripening returned only generic bistable-switch theory papers, with nothing fruit-specific — e.g. [bistable positive-feedback robustness preprint](https://www.biorxiv.org/content/10.1101/2025.01.21.634208v1.full.pdf)

### Inferences
- A linearised loop-gain / threshold analysis of a calibrated postharvest ethylene model would be methodologically unusual in this literature. Present it as importing a standard dynamical-systems tool, not as a new mathematical method.

### Gaps
- Arabidopsis ethylene-signalling network models (e.g. in J. Theor. Biol. or Chaos) may contain stability analyses, but I did not verify any. They concern seedling signalling, not fruit autocatalysis plus gas exchange.
- Banana, pear and avocado-specific stability work: none found. This is absence of evidence from limited searching, not proof.

## Q3. Measured temperature dependence (Ea or Q10) of skin and tissue gas exchange, and of avocado ethylene production: is 19 vs 59 kJ/mol plausible?

### Takeaway
Yes, the contrast is physically plausible. The best direct analogue is 'Braeburn' apple: from 0 to 30 °C respiration rose 11-fold while skin permeance to O2/CO2 only doubled. That converts to roughly 55 vs 16 kJ/mol, strikingly close to 59 vs 19. Other skin data give 0 to 15 kJ/mol. Avocado ethylene production falls up to 6-fold from 24 to 6 °C, which implies an apparent Ea of up to about 69 kJ/mol. I found no measured Ea for ethylene permeance of avocado skin specifically.

### Cited Findings
- **'Braeburn' apple, 0-30 °C (seven temperatures):** "permeance to each of the two respiratory gases differed only by a factor of two". Respiration differed 11-fold. The authors attribute the rise in permeance to easier transcuticular diffusion at high temperature — Cheng, Q., Banks, N.H., Nicholson, S.E., Kingsley, A.M., Mackay, B.R. (1998) *N.Z. J. Crop Hortic. Sci.* 26, DOI 10.1080/01140671.1998.9514067 — [abstract via OpenAlex](https://api.openalex.org/works/https://doi.org/10.1080/01140671.1998.9514067)
- The related Massey thesis (Cheng 1999, per snippet) found porosity apparently independent of temperature. It suggests rising permeance "may have resulted from increasing permeance of the cuticle" — [Massey thesis record](https://mro.massey.ac.nz/handle/10179/10579) (snippet only; repository refused connection)
- **'Golden Delicious' apple, 21 to 1 °C:**
  - No temperature effect on the O2 skin mass-transfer constant.
  - A small, significant decrease for CO2 as temperature fell, and "the related activation energy was equal to 3.55 kcal/mol" (about 14.9 kJ/mol).
  - Andrich, G., Zinnai, A., Balzini, S., Silvestri, S., Fiorentini, R. (1997). Temperature effect on skin resistance to O2 and CO2 mass-transfer in Golden Delicious apples stored in controlled atmospheres. Scopus 2-s2.0-0031501482; I did not resolve a journal or DOI — [UniPi IRIS record](https://arpi.unipi.it/handle/11568/176520)
- **Pear tissue (optical sensors):** "O2 diffusivity was not influenced by temperature". The temperature effect on CO2 diffusivity was statistically significant but small compared with biological variability — Ho, Q.T., Verlinden, B.E., Verboven, P., Vandewalle, S., Nicolaï, B.M. (2005) *Acta Hortic.* 687, DOI 10.17660/ActaHortic.2005.687.30 — [snippet via KU Leuven/ISHS](https://ishs.org/ishs-article/674_12/)
- Ho et al.'s later pear work notes diffusion limitation is stronger at high temperature, when respiration is high — [PMC2265468](https://pmc.ncbi.nlm.nih.gov/articles/PMC2265468)
- **Older apple thesis (snippet only):** skin resistance to ethane (the standard ethylene proxy) "appeared to be independent of temperature" between 0 and 30 °C — [Massey thesis 10179/2309](https://mro.massey.ac.nz/handle/10179/2309). Another thesis reports R(C2H6) linearly related to R(C2H4) — [Massey](https://mro.massey.ac.nz/items/b014bff9-1f99-4e4b-932b-2f2d683bcde5)
- **Japanese pear:** gas diffusivity rose and skin resistance fell with temperature (no Ea given) — [J-STAGE, Environ. Control Biol. 51(4), DOI 10.2525/ecb.51.193](https://doi.org/10.2525/ecb.51.193)
- **Method references for ethane/ethylene efflux skin resistance:** Banks, N.H. (1985) *J. Exp. Bot.* 36, 1842-1850, DOI 10.1093/jxb/36.12.1842; Cameron, A.C., Yang, S.F. (1982) *Plant Physiol.* 70, 21-23, DOI 10.1104/pp.70.1.21 — [Crossref](https://api.crossref.org/works/10.1093/jxb/36.12.1842)
- **Polymer comparison:** ethylene permeability of polyethylene film has Ea 47.7 kJ/mol over 4-30 °C (O2: 44.1) — Wang, Easteal, Chen (1998) *Packaging Technol. Sci.* 11, 169 — [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1002/(SICI)1099-1522(199807/08)11:4%3C169::AID-PTS427%3E3.0.CO;2-Q). Review: East, Samarakoon, Pranamornkith, Bronlund (2015) *Packaging Technol. Sci.*, DOI 10.1002/pts.2137
- **Avocado skin gas resistance:** studies exist (Aubert 1970 porometer and lenticels; Rodriguez & Kader on 'Hass' gas-diffusion resistance during ripening; Hass O2 diffusivity 2005). The search exposed no temperature-dependence values — [Aubert, Fruits](https://revues.cirad.fr/index.php/fruits/article/download/33646/32911/36176); [UC Davis listing](https://postharvest.ucdavis.edu/publication-category/avocado?page=2); [PHTnet O2 diffusivity](https://www.phtnet.org/research/download/pdf/wy306.pdf)
- **Avocado ethylene production vs temperature:** Arrhenius fits for 'Hass' respiration and ethylene; "At 6 °C, respiration and ethylene production rates were up to 6 times lower" (than at 24 °C) — Castellanos, D.A., Mendoza, R., Gavara, R., Herrera, A.O. (2016/2017) *Int. J. Food Properties*, DOI 10.1080/10942912.2016.1160921 — [abstract via OpenAlex](https://api.openalex.org/works/https://doi.org/10.1080/10942912.2016.1160921). The full text (with Ea values) was paywalled (HTTP 403).
- Eaks (1983) *HortScience* 18, 235, DOI 10.21273/HORTSCI.18.2.235, studies chilling effects on 'Hass' ethylene production. It is listed for completeness; per the constraint I took no ripening numbers from it — [Crossref](https://doi.org/10.21273/hortsci.18.2.235)

### Inferences
- Converted apparent Ea values (my arithmetic, Arrhenius between the stated endpoints):
  - Cheng et al. permeance ×2 over 0-30 °C → ≈16 kJ/mol; respiration ×11 → ≈55 kJ/mol.
  - Andrich CO2 skin transfer → ≈15 kJ/mol.
  - Castellanos avocado ethylene ×≤6 over 6-24 °C → ≤≈69 kJ/mol.
  - Gwanpua's 19 and 59 kJ/mol correspond to Q10 ≈ 1.3 and ≈ 2.4 near 5-15 °C.
- So 19 kJ/mol for a lumped skin-plus-tissue loss constant fits the measured 0 to 16 kJ/mol skin range (upper end, with wide S.D.). 59 kJ/mol for the production side matches typical respiration and ethylene temperature sensitivity. A low-Ea loss against a high-Ea production is the expected physical pattern, not a fitting artefact.
- Caveat for the write-up: Gwanpua's kdiff is per fruit volume and lumps ethylene partitioning (solubility) with permeance. The temperature dependence of ethylene solubility could shift its apparent Ea. I found no sourced value here.

### Gaps
- No measured Ea or Q10 for ethylene permeance of avocado skin was found.
- No direct Ea for 'Hass' ethylene production was retrieved; the Castellanos full text is paywalled.
- The temperature dependence of ethylene's Henry constant was not sourced in this session.

## Q4. How are "structural model criticism" results framed and received in postharvest modelling, and what novelty wording is honest?

### Takeaway
Postharvest modelling (Model-IT/Acta Horticulturae, PBT) accepts critiques of model structure when they are framed as diagnostics that improve the model. Examples are Tijskens & Schouten's Arrhenius-consistency critique and van der Sman's argument that one climacteric state variable is not enough. Gwanpua's own group publishes review-style "model development considerations". A respectful, mechanism-level diagnosis of a published model, paired with a repair or a testable prediction, fits these norms. Hedged "to our knowledge" novelty wording is supportable.

### Cited Findings
- **Arrhenius consistency as a structural test:** Tijskens, L.M.M., Schouten, R.E. (2021). What I always wanted to know about kinetic modelling, but ... *Acta Hortic.* 1311 (Model-IT 2019), DOI 10.17660/ActaHortic.2021.1311.1. Per a search summary, it argues that rate constants failing Arrhenius behaviour across temperatures signal a wrong model or mechanism (not verified from full text) — [Crossref](https://api.crossref.org/works?query.bibliographic=Tijskens+Schouten+what+I+always+wanted+to+know+about+kinetic+modelling)
- **Structural criticism of single-state models:** van der Sman, Guo & Pedreschi (2025) argue variation in the pre-climacteric state "cannot be described by a single state variable". This bears directly on Gwanpua's one-variable fclim — *PBT*, DOI 10.1016/j.postharvbio.2025.113898 — [OpenAlex abstract](https://api.openalex.org/works/https://doi.org/10.1016/j.postharvbio.2025.113898)
- **Gwanpua/East group follow-up (review, Model-IT 2019 volume):** Tongonya, J., Gwanpua, S.G., East, A.R. (2021) *Acta Hortic.* 1311, DOI 10.17660/ActaHortic.2021.1311.34. It discusses "model development considerations" and Hill-equation ethylene responses — [OpenAlex](https://api.openalex.org/works/https://doi.org/10.17660/actahortic.2021.1311.34)
- **Other extensions of the Gwanpua approach:**
  - Hernández, …, Hertog, Pedreschi (2021) *PBT*, DOI 10.1016/j.postharvbio.2020.111457 (metabolite markers for Chilean Hass softening models), plus Model-IT papers *Acta Hortic.* 1327.75 (2021) and 1386.6 (2024).
  - A kiwifruit paper notes the Gwanpua model does not account for high biological variability in avocado.
  - None addresses storage-temperature stability.
  - [OpenAlex citing list](https://api.openalex.org/works?filter=cites:W2762835097); [ResearchGate kiwifruit page](https://www.researchgate.net/publication/306418967_A_mechanistic_model_to_describe_the_effects_of_time_temperature_and_exogenous_ethylene_levels_on_softening_of_kiwifruit)
- **Recent reuse as a "knowledge" component:** the SciML framework of Guo, …, van der Sman (2025) *PBT*, DOI 10.1016/j.postharvbio.2025.114103, frames kinetic models as interpretable components to hybridise, not to replace — [OpenAlex](https://api.openalex.org/works/https://doi.org/10.1016/j.postharvbio.2025.114103)
- **Model-IT scope:** ISHS working group PH7 "Modelling of Postharvest Processes"; the 2023 book of abstracts includes tomato ripening and ethylene cross-talk kinetic models — [ISHS](https://ishs.org/scientific-structure/ph7-modelling-of-postharvest-processes/); [Model-IT 2023 abstracts](https://model-it2023.atb-potsdam.de/fileadmin/Projekte/Model-IT2023/Book_of_Abstract_Model-It_2023.pdf)
- No retraction, erratum or published comment on Gwanpua 2018 was found — [Crossref](https://api.crossref.org/works?query.bibliographic=Modelling+ethylene+regulated+changes+in+Hass+avocado+quality+Gwanpua)

### Inferences
Suggested honest wording, hedged to what was searched:
- "To our knowledge, this is the first report that the fitted activation energies of the Gwanpua et al. (2018) 'Hass' model imply a temperature (T* ≈ 4 °C, 90% range about -10 to 13 °C) at which the linearised ethylene autocatalysis gain crosses 1."
- "We are not aware of earlier stability or loop-gain analyses of calibrated postharvest ethylene models."
- Avoid "first ever bifurcation in fruit ripening": generic bistability theory is old, and unindexed work cannot be excluded.
- Describe the 59 kJ/mol as the Ea of the climacteric-transition rate (k_clim), not of ethylene biosynthesis, which was fixed at Ea = 0.
- Call T* a property of the model ("the model predicts"). It is not a demonstrated physiological threshold until it is tested against data not used to fit it.
- Mention the wide T* interval and Ea_diff's large S.D. in the same sentence as the headline, matching the project's no-inflation rule.
- Framing that fits the field: a diagnostic of model structure (Tijskens & Schouten style), with physical support from the skin-permeance data (Cheng et al. 1998; Andrich et al. 1997), and a testable prediction about cold-held fruit.

### Gaps
- I could not read the full Tijskens & Schouten (2021) text to quote it directly.
- I did not survey J. Theor. Biol. for how it receives critiques of applied models; no relevant fruit-ethylene paper turned up there.
- Model-IT proceedings 2008-2019 were not searched article by article.
