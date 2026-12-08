# Sub-question 4: past ethylene/ripening models for avocado and tomato, what worked, their future work, and where a small ML add-on fits

AI-written (Claude), 8 Dec 2026, deep-research pass 4. This pass **extends** earlier notes and does not repeat them:
- `research_notes/Hass ML research grade review/methods_and_future_work.md` already holds Gwanpua 2018's own future work (Sec. 4.4 and Conclusion: batch-specific fclim,0/F0/Hue0, "identify fixable parameters", dry-matter links, protocol and ventilation design) and the F1–F22 table. Those items are not repeated here.
- Tijskens/Hertog/Schouten biological-age material (Hertog 2004 tomato, Schouten mango 2018, Tijskens & Evelo 1994) is in `research_notes/Fitting Gwanpua model to Ailsa Craig/`, `research_notes/Critique of Ailsa Craig fit methods/maturity_cold_start.md` and `research_notes/Hass ML methods audit/postharvest_field.md`. It is only cross-referenced here.

**Verification levels used:**
- `[full text, local]` means the PDF in `papers/` was text-extracted.
- `[abstract, OpenAlex]` and `[abstract, S2]` mean the abstract was read through the OpenAlex or Semantic Scholar API.
- `[metadata only]` means title, authors and venue were read, but no abstract.
- `[search snippet]` means only a search-engine summary was read; treat it as unverified.

No paywalled full texts were opened in this pass. mro.massey.ac.nz refused the connection, and Elsevier abstracts were elided by Semantic Scholar for some DOIs.

---

## Q1. Who cites Gwanpua, Qian & East 2018, and what did they build? (Table of models: paper, fruit, structure, what worked, stated future work)

### Takeaway
OpenAlex lists **36 citing works** (cited_by_count 37, queried 8 Dec 2026).
- About a third are models. The rest are physiology, sensing or packaging papers.
- **No citing paper (judged from titles and abstracts) extends the Gwanpua ethylene ODE itself**, either to temperatures above 25 °C or with a hierarchical batch layer.
- The closest descendants are:
  - the Chilean Hass softening model (Hernández/Pedreschi/Hertog), with generic rate parameters and one or two batch- or fruit-specific initial-state parameters;
  - packaging and supply-chain ethylene mass-balance models;
  - two ML papers that cite it as a mechanistic reference: Guo 2025 SciML and van der Sman 2025 PINN.

### Cited Findings

**Citation list.** OpenAlex `filter=cites:W2762835097` returned 36 works, 2018–2026 — [OpenAlex API query](https://api.openalex.org/works?filter=cites:W2762835097&per-page=60) [metadata, OpenAlex]. Of these:
- **Model papers:** Tongonya 2021, Hernández 2021, Pedreschi 2021/2024, the 'Hayward' kiwifruit firmness/LTB model 2021, the kiwifruit data-driven + mechanistic fusion 2022, Sonawane 2023, the packaging review 2023, Ediati 2024, Waiyanet 2025, Guo 2025, van der Sman 2025, and a Michaelis–Menten mathematics paper (2019).
- **Physiology papers:** avocado hormone/cold acclimation 2020, Hernández 2021 transcriptome, Olivares 2022, Sibeko 2024, Rodríguez 2025, among others.
- **Sensing papers:** SCiO 2018, on-tree DM 2018, ETD-300 2018, hyperspectral imaging (HSI) 2023, Vis-NIR 2026.

**Table 1. Models (citers of Gwanpua 2018 plus the tomato/avocado model lineage)**

| Paper (DOI, verification) | Fruit | Structure | What worked | Stated future work / limits |
|---|---|---|---|---|
| Gwanpua, Qian & East 2018, PBT 136:12–22, [10.1016/j.postharvbio.2017.10.002](https://doi.org/10.1016/j.postharvbio.2017.10.002) [full text, local] | Hass | Climacteric switch → autocatalytic ethylene → enzyme activation → firmness/hue. Arrhenius rate constants. Calibrated at 5, 10 and 20 °C with 0, 1 or 10 µL/L ethylene | Joint fit of efflux, firmness and hue. Arrhenius only over 5–20 °C. Cites Eaks 1978 for a 20 °C climacteric peak at about 4 d | Covered in the earlier notes (batch stochastic parameters, fixable parameters, DM links, protocol and ventilation design) |
| Hernández et al. 2021, PBT 111457, [10.1016/j.postharvbio.2020.111457](https://doi.org/10.1016/j.postharvbio.2020.111457) [abstract, S2] | Chilean Hass, 24 batches (3 agro-climatic zones × 2 DM-based harvest stages), RA/CA at 5 °C then 20 °C | Simplified mechanistic softening model. "Most of the model parameters were treated as being generic"; only F0 and E0 (enzyme at harvest) are fruit-specific | 87.6% of variance explained at batch-average level, 93.5% at individual-fruit level. Harvest firmness alone could not discriminate batches. Per-fruit E0 was correlated with metabolites to find biomarkers | The model can predict batch-specific ripening "given the distribution of E0 is known" (S2 TLDR, abstract-derived), i.e. the open problem is **predicting E0 at harvest** |
| Pedreschi et al. 2021, Acta Hortic 1327.75, [10.17660/actahortic.2021.1327.75](https://doi.org/10.17660/actahortic.2021.1327.75) [abstract, OpenAlex] | Same Chilean batches | Same: F0 and E0 batch-specific, others generic | Same 87.6% / 93.5% figures | Commercial batch segregation (local vs distant markets) |
| Pedreschi et al. 2024, Acta Hortic 1386.6, [10.17660/actahortic.2024.1386.6](https://doi.org/10.17660/actahortic.2024.1386.6) [abstract, OpenAlex] | Same 24 batches | **One** fruit-specific parameter, t_age, which "characterized the fruit at harvest based on its preharvest history" and sets both initial firmness and active enzyme | 89% of the observed variation. Warmer growing zones gave wider firmness heterogeneity. Air storage for 30 d at 5 °C synchronised ripening more than CA | (Abstract truncated) |
| Hernández et al. 2021/22, PBT 111806, [10.1016/j.postharvbio.2021.111806](https://doi.org/10.1016/j.postharvbio.2021.111806) [abstract, S2] | Hass | Uses the model's per-fruit E0 as "physiological age" | PLS found 46 genes correlated with E0. High-E0 fruit overexpress ethylene and ABA biosynthesis genes; IAA and trans-zeatin were significant | E0 can be anchored to molecular markers |
| Tongonya, Gwanpua & East 2021, Acta Hortic 1311.34, [10.17660/actahortic.2021.1311.34](https://doi.org/10.17660/actahortic.2021.1311.34) [abstract, OpenAlex] | Review (softening) | Proposes the **Hill equation** for ethylene concentration–response in softening models | — (review) | "simple models are required to enable industry application"; concentration–response shape is the open choice |
| Hayward kiwifruit firmness + low-temperature breakdown model 2021, PBT 111789, [10.1016/j.postharvbio.2021.111789](https://doi.org/10.1016/j.postharvbio.2021.111789) [metadata only; covered in pass 1] | Kiwifruit | Supply-chain firmness + LTB (East group lineage) | — | — |
| Kiwifruit data-driven + mechanistic fusion 2022, Comput Electron Agric 106651, [10.1016/j.compag.2021.106651](https://doi.org/10.1016/j.compag.2021.106651) [metadata only here; see pass 1] | Kiwifruit | Fusion of mechanistic and data-driven firmness models | — | — |
| Sonawane, Chaiwong, Weltzien & Mahajan 2023, PBT 112734, [10.1016/j.postharvbio.2023.112734](https://doi.org/10.1016/j.postharvbio.2023.112734) [abstract, OpenAlex] | Avocado in packages, 5–25 °C | Fruit ethylene physiology + perforation transmission + KMnO4 scavenger mass balance | Validated across storage, perforation, scavenger and fruit conditions. Perforation kept C2H4 below 2 µL/L for 12 d. **Model used to optimise perforation size** | Fills the "lack of effort in modelling ethylene accumulation" in packages |
| Ediati et al. 2024, Food Bioprocess Technol, [10.1007/s11947-024-03693-6](https://doi.org/10.1007/s11947-024-03693-6) [metadata only; abstract elided] | Tomato, packaged | Ethylene production + scavenger simulation | Not read | Not read |
| Waiyanet, Lei & Wang 2025, J Clean Prod 146477, [10.1016/j.jclepro.2025.146477](https://doi.org/10.1016/j.jclepro.2025.146477) [metadata only] | Climacteric fruit (network) | Ethylene-aware multi-objective cold-chain network design | Not read | Uses ripening and ethylene models for logistics optimisation, i.e. Gwanpua's "protocol design" direction moved to operations research |
| Guo et al. 2025, PBT 114103, [10.1016/j.postharvbio.2025.114103](https://doi.org/10.1016/j.postharvbio.2025.114103) [abstract, OpenAlex; full text in pass 1] | Greenhouse tomato (overall visual quality, OVQ) + synthetic decay | SciML framework with a decision tree for choosing knowledge-in-NN hybrids | "incorporating kinetic knowledge directly into the neural network improves predictive accuracy and temporal extrapolation" (synthetic), confirmed on a real tomato case | "Human judgment remains essential". Balance accuracy on limited data, extrapolation, compute and interpretability |
| van der Sman et al. 2025, PBT 113898, [10.1016/j.postharvbio.2025.113898](https://doi.org/10.1016/j.postharvbio.2025.113898) [abstract, OpenAlex] | Avocado, literature datasets across cultivars and countries | PINN for firmness. Enzymatic cell-wall degradation modulated by metabolic rate. Time/temperature/gas superposition for dynamic storage | Comparable climacteric ripening kinetics across cultivars and countries | Orchard, climate and harvest-time variation sits in the initial pre-climacteric state, which "cannot be described by a single state variable" |
| Van de Poel et al. 2014, New Phytol, [10.1111/nph.12685](https://doi.org/10.1111/nph.12685) [abstract, OpenAlex] | Tomato | Transcript → protein → metabolite kinetic ODE of the whole ethylene biosynthesis pathway (SAM, ACC, MACC, ACO, ACS) | Calibrated on transcriptomic/proteomic/metabolic data. **Validated on ripening mutants**. MACC side branch flagged as strongly influential | Hypothesis testing on regulation |
| Nguyen, Tran, Mata & Van de Poel 2025, J Exp Bot eraf055, [10.1093/jxb/eraf055](https://doi.org/10.1093/jxb/eraf055) [abstract, OpenAlex] | Heat-tolerant tomato, on- and off-vine, **summer vs winter** | Transcriptomics-driven ODE of ethylene biosynthesis **and signalling** | Calibrated on-vine, **validated off-vine** (same seasons). Biosynthesis "largely driven by gene expression levels". Seasons share structure, but "some of the same parameters with distinct values for summer and winter fruit" | "a first attempt to model the ethylene signalling" (abstract truncated) |
| Gwanpua et al. 2017, J Sci Food Agric, [10.1002/jsfa.8244](https://doi.org/10.1002/jsfa.8244) [abstract, OpenAlex] | 'Jonagold' apple | Coupled ODEs for 1-MCP blocking of ethylene receptors + firmness/colour | Adjusted R² 95%. **Validated on an independent dataset**. Used to discriminate hypotheses: low blocking efficacy explains partial response | Delay from harvest to treatment matters more than maturity |
| Génard & Gouble 2005 ETHY (peach) | Peach | SAM→ACC→C2H4 with respiration/ATP. Temperature enters via respiration | — | Covered in earlier notes (`Ailsa Craig gaps after test A/mechanistic_models_review.md`); not reopened |
| Hertog 2004 / Tijskens & Evelo 1994 / Schouten 2018 | Tomato, mango | Biological age / shift factor as a random variable; generic rates | — | Covered in earlier notes; not reopened |

### Inferences
- The East/Gwanpua line split three ways after 2018:
  - **(a) Chilean softening models** that kept Gwanpua's "generic rates + stochastic initial state" idea and tested it on 24 batches. This is the most direct empirical test of Gwanpua Sec. 4.4.
  - **(b) Packaging and logistics mass balances**, extending Eq. 14.
  - **(c) SciML/PINN reuse.**
- Nobody (in the citing set) refit the full ethylene–hue model on new temperatures or on more labs. The project's 8-state Hass work, with Eaks 1978/1983 at 35–40 °C, is therefore in uncrowded territory.
- Hernández 2021's **87.6% (batch) vs 93.5% (fruit)** gap shows that batch averaging hides fruit-level variance that a per-batch initial state cannot capture. That is consistent with the project's wide barrel-level bands.
- Pedreschi 2024's move from two fruit-specific parameters (F0, E0) to **one** (t_age) is a published precedent for collapsing batch state to a single latent "age". It is directly analogous to fclim0. This supports the reduced hierarchy (fclim0 batch-specific, the rest shared) proposed in pass 3.

### Gaps
- Full texts of Hernández 2021, Pedreschi 2024, Waiyanet 2025 and Ediati 2024 were not opened. Their stated future-work paragraphs are therefore unknown beyond the abstracts and TLDR.
- OpenAlex cited-by may miss Acta Horticulturae, theses and 2026 items. Google Scholar was not queried, because automated access is not allowed.

---

## Q2. Which ML/CS ideas have already been applied to ethylene or ripening kinetics?

### Takeaway
ML has been applied in four places:
- to **firmness/quality** kinetics: PINN (van der Sman 2025), SciML hybrids (Guo 2025), and kiwifruit fusion (2022);
- to **non-destructive estimation of a latent ripening or maturity state**: hyperspectral PLSR/DCNN for Hass days-to-ripe, and bioimpedance ML for Hass maturity;
- to **sensor/ripening-room monitoring**;
- to **Bayesian design for avocado growth**.

I found **no published ML or GP correction applied to the ethylene-production term or to the temperature response of an ethylene ODE**. The searches are listed in Gaps.

### Cited Findings
- **Guo 2025, SciML framework:**
  - hybrid kinetic-knowledge NNs improve accuracy and temporal extrapolation on synthetic data, and are confirmed on real tomato OVQ data;
  - pure NNs "require large datasets and are unable to leverage domain knowledge" — [10.1016/j.postharvbio.2025.114103](https://doi.org/10.1016/j.postharvbio.2025.114103) [abstract, OpenAlex].
- **van der Sman 2025:** a PINN for avocado firmness, trained on multi-cultivar literature data and extended to dynamic storage by superposition — [10.1016/j.postharvbio.2025.113898](https://doi.org/10.1016/j.postharvbio.2025.113898) [abstract, OpenAlex].
- **Ma, Turan & Schutyser 2025:** an evaluation of PINNs for food kinetic modelling, which found PINNs limited at storage discontinuities (via pass 3) — [10.26434/chemrxiv-2025-t2r5k](https://doi.org/10.26434/chemrxiv-2025-t2r5k) [title, OpenAlex; content via earlier pass].
- **Han et al. 2023, hyperspectral prediction of days to ripen** (316 Hass, 160 Shepard):
  - Hass PLSR: R² 0.76, RMSE 1.20 d;
  - Hass DCNN regression: R² 0.77, RMSE 1.43 d;
  - skin reflectance of mature unripe fruit carries "adequate information" — [10.1007/s11119-023-10022-y](https://doi.org/10.1007/s11119-023-10022-y) [abstract, OpenAlex].
- **Jimenez Sanchez et al. 2026:** non-destructive Hass harvest maturity in Colombia with low-cost bioimpedance and ML — [10.3390/computers15030166](https://doi.org/10.3390/computers15030166) [metadata only].
- **Najimuddin 2026 (QUT thesis):** Bayesian modelling and Bayesian optimal experimental design for Hass fruit growth over three seasons, accounting for tree, position and season variability — [10.5204/thesis.eprints.265438](https://doi.org/10.5204/thesis.eprints.265438) [abstract, OpenAlex].
- **Occhiuzzi et al. 2022:** ripening-room monitoring with a UHF RFID sensor network + ML — [10.1109/jrfid.2022.3174272](https://doi.org/10.1109/jrfid.2022.3174272) [metadata only].
- **A 2024 kiwifruit back-propagation NN** on storage microenvironment variables (temperature, RH, CO2, O2, ethylene) predicted quality with 10 hidden neurons — [library record](https://bvbvf1.bib-bvb.de/vufind/PrimoRecord/cdi_proquest_journals_3123445307) [search snippet only].
- **Kinetic ODE + omics calibration (not ML, but data-heavy):**
  - Van de Poel 2014 — [10.1111/nph.12685](https://doi.org/10.1111/nph.12685)
  - Nguyen 2025 — [10.1093/jxb/eraf055](https://doi.org/10.1093/jxb/eraf055) [abstracts, OpenAlex]

### Inferences
- The ML-in-ripening literature targets **firmness/quality outputs** or **latent state from sensors**. None targets the ethylene source term.
- A small, documented add-on on the **temperature response of ethylene synthesis**, or on the **batch initial state from covariates**, would therefore be a defensible novelty claim, provided the search list below is reported.
- Han 2023's 1.2-day RMSE is a useful external yardstick: it is how well a rich sensor predicts Hass ripening time per fruit. A barrel-level forecaster from 4–7 ethylene readings can be compared against that scale.

### Gaps
- **"ML on ethylene kinetics: not found."** Searches:
  - OpenAlex: "machine learning prediction ethylene production fruit ripening" (6 hits, none on kinetics); "physics-informed neural network fruit ripening ethylene" (none on ethylene); "hybrid model ethylene fruit neural network mechanistic" (Ma 2025, Guo 2025 only); "Bayesian MCMC calibration fruit ripening model ethylene" (none relevant).
  - Web: "neural network OR Gaussian process model ethylene production rate fruit storage temperature prediction" (no GP ethylene model; NN only for monitoring or quality).
  - Earlier passes (`Small data hybrid ethylene ML/`, `Hass ML methods audit/`) reached the same conclusion with different queries.
- The kiwifruit fusion paper (2022) abstract was not returned by OpenAlex, so its gain size is not restated here.

---

## Q3. High-temperature suppression of ethylene: physiology and published model forms

### Takeaway
Across avocado, tomato, apple and mung bean, ethylene production peaks at about 25–30 °C and collapses at 35–40 °C. The best-supported locus is the **ACC → C2H4 (ACC oxidase) step**:
- ACC accumulates while ethylene falls (Yu, Adams & Yang 1980);
- ACO transcripts fall reversibly during heat in tomato (Lurie 1996).

**The effect is reversible over short exposures.** Eaks 1978: Hass held at 40 °C for up to 2 d resumed ripening at 20 °C. Lurie 1996: tomato recovered after 38 °C.

In Hass, the **ethylene response survives to 35 °C**: exogenous ethylene or propylene hastened ripening up to 35 °C but not at 40 °C.

**No published postharvest ethylene ODE with a high-temperature deactivation term was found.** The candidate forms come from enzyme kinetics: the Daniel–Danson **Inactivation Equilibrium Model** (4 parameters) and the Arcus MMRT models. A 2026 meta-analysis of 260 datasets favours the equilibrium model for asymmetric peaks.

### Cited Findings
- **Eaks 1978** (Hass, 20–40 °C), J Am Soc Hortic Sci 103:576 — [10.21273/jashs.103.5.576](https://doi.org/10.21273/jashs.103.5.576) [abstract, OpenAlex]:
  - Climacteric respiration patterns at 20, 25, 30 and 35 °C, with the respiratory maximum *increasing* with temperature; only declining respiration at 40 °C.
  - "Maximum ethylene production decreased as the temperature increased, with a significant decrease between 25° and 30°". Only trace ethylene at 35 °C and none at 40 °C.
  - Fruit quality was excellent at 20–30 °C, fair at 35 °C and abnormal at 40 °C.
  - Fruit held at 40 °C for up to 2 d resumed ripening at 20 °C.
  - Exogenous ethylene or propylene hastened ripening up to 35 °C. At 40 °C respiration rose but ethylene production and normal ripening did not occur.
- **Yu, Adams & Yang 1980**, Plant Physiol 66:286 — [10.1104/pp.66.2.286](https://doi.org/10.1104/pp.66.2.286) [abstract, OpenAlex]:
  - high temperature (35–40 °C) inhibits C2H4 production;
  - the optimum for apple tissue and mung bean is "about 30 C";
  - at 35 °C endogenous ACC accumulated while C2H4 production "was greatly reduced", so "the conversion of ACC to C2H4 is highly vulnerable to high temperature inhibition".
- **Lurie, Handros, Fallik & Shapira 1996** (tomato 'Daniella', 38 °C), Plant Physiol 110:1207 — [10.1104/pp.110.4.1207](https://doi.org/10.1104/pp.110.4.1207) [abstract, OpenAlex]:
  - ethylene production, colour and softening were inhibited during heating and recovered afterwards;
  - ACO, phytoene synthase and PG mRNAs "decreased dramatically during the heat treatment but recovered afterward";
  - the protein levels of ACO and PG did not closely follow their mRNAs (search-snippet summary of the truncated abstract tail).
- **Atta-Aly 1992**, "Effect of high temperature on ethylene biosynthesis by tomato fruit", PBT — [10.1016/0925-5214(92)90023-I](https://doi.org/10.1016/0925-5214(92)90023-I) [metadata only; abstract elided by publisher]. Exists, but its content was not verified.
- **Tomato lycopene at high temperature:** synthesis was "completely inhibited above 35°C" in breaker fruit stored at 27, 35 and 40 °C (Shivashankara et al. 2014, J Hortic Sci 9) — [10.24154/jhs.v9i1.233](https://doi.org/10.24154/jhs.v9i1.233) [abstract, OpenAlex]. This matters for any hue/colour state above 30 °C, not only ethylene.
- **Kiwifruit, irreversible damage after long exposure:** fruit held at 33–40 °C for more than 24 h and then cool-stored developed internal breakdown, "indicating that irrecoverable degradative processes are induced" (Veeregowda 2022, Massey thesis) — [Massey record](https://mro.massey.ac.nz/items/4f34a61f-162f-4fa4-960d-9eadf645a5bc) [search snippet only; server refused direct fetch].
- **Enzyme temperature models:**
  - **Daniel–Danson Equilibrium Model:** a reversible active ⇌ inactive transition with two extra intrinsic parameters, ΔH_eq and T_eq, giving "an initial rate temperature optimum that is independent of assay duration". The classical model (catalysis + irreversible inactivation) "can not be fitted to experimental data". Sources: Weinberg, Daniel, Monk & Danson 2008, "The equilibrium model for the effect of temperature on enzymes: Insights and implications", and Oudshoorn 2008 (thesis). Both are University of Waikato Research Commons records with no DOI, found through an [OpenAlex search](https://api.openalex.org/works?search=enzyme%20temperature%20optimum%20equilibrium%20model%20Daniel%20Danson) [abstracts, OpenAlex]. The primary Daniel & Danson journal papers were not opened.
  - **Silverstein 2026**, ACS Catal, meta-analysis of 260 datasets (27 enzymes, 5 multi-enzyme processes) — [10.1021/acscatal.6c03810](https://doi.org/10.1021/acscatal.6c03810) [abstract, OpenAlex]:
    - for symmetric activity–temperature curves, the Inactivation Equilibrium Model and MMRT fit equally well;
    - for asymmetric curves the Inactivation Equilibrium Model "yields significantly better fits" with **4 adjustable parameters**, versus 6 for the two-state MMRT;
    - fitted activation enthalpy/entropy compensation is "apparent", i.e. statistical. In practice ΔH‡ and ΔS‡ are strongly correlated in fits, an identifiability warning.
  - **Arcus et al. 2016 (MMRT):** a negative ΔCp‡ gives a curved ln k vs 1/T with an optimum, without denaturation — [10.1021/acs.biochem.5b01094](https://doi.org/10.1021/acs.biochem.5b01094) [abstract, OpenAlex].
- **Postharvest models stay Arrhenius-only inside the physiological range:**
  - Gwanpua 2018 uses Arrhenius over 5–20 °C ([full text, local]);
  - Sonawane 2023 covers 5–25 °C ([abstract]);
  - the tomato colour/lycopene kinetic literature found by search uses first-order + Arrhenius at 0–25 °C, with no optimum term — [search snippet](https://core.ac.uk/download/70671907.pdf).

### Inferences (model forms; these equations are standard enzyme-kinetics forms, written here as proposals, not copied from an opened source)
1. **Where it plugs in.** Eaks shows that ethylene *response* is intact up to 35 °C, while ethylene *production* collapses from about 30 °C. Yu 1980 places the block at ACC → C2H4. So the minimal fix multiplies **only the ethylene-synthesis rate (V_max,C2H4)** by a fraction-active term:
   - `V_max,C2H4(T) = V_ref · exp[−Ea/R (1/T − 1/T_ref)] · f_act(T)`
   - `f_act(T) = 1 / (1 + exp[ΔH_eq/R · (1/T_eq − 1/T)])`

   This is the Daniel–Danson equilibrium fraction. It adds 2 parameters, T_eq and ΔH_eq. Eaks's "significant decrease between 25° and 30°" suggests T_eq ≈ 300–303 K.

   Keep kclim, kdiff and the ethylene-action terms Arrhenius-only up to 35 °C. A separate, response-level failure is needed only for 40 °C, where exogenous ethylene failed.
2. **Reversible vs irreversible.** Because 40 °C for ≤ 2 d is reversible (Eaks; Lurie), the **instantaneous equilibrium** form above is preferred to an irreversible denaturation ODE (`dE/dt = −k_d(T)E`).

   An irreversible state is only justified for exposures over about 24 h at ≥ 33 °C (kiwifruit snippet; unverified). The Eaks 1983 stepped-temperature series could discriminate the two, but they are already spent (pass 3).
3. **Sharpe–Schoolfield** (from insect development) has the same algebraic shape as (1). The **cardinal-temperature (Ratkowsky-type)** form is a phenomenological alternative with a hard upper limit T_max.

   With only 5 Eaks temperatures, (1) is the most parsimonious form. The Silverstein meta-analysis is a citable reason to prefer it over 6-parameter MMRT.
4. **Small ML alternative to compare against:** a monotone-decreasing 1-D multiplier g(T) on V_max,C2H4, for example an isotonic spline or a GP with a decreasing constraint above 25 °C.

   With 5 temperatures, the 2-parameter equilibrium form will likely win on held-out-temperature tests. That is itself a useful, preregistrable negative-or-positive result.
5. **Identifiability.** T_eq and ΔH_eq will be correlated with each other and with Ea (compensation, Silverstein 2026). Fix Ea from the 5–20 °C fits and fit only (T_eq, ΔH_eq) on Eaks 1978. Then check with a leave-one-temperature-out test (30 or 35 °C held out).

### Gaps
- No postharvest or fruit ethylene model with an explicit high-temperature deactivation term was found. Searches:
  - OpenAlex: "kiwifruit ethylene production high temperature inactivation reactivation"; "banana ripening temperature model high temperature failure to ripen kinetic"; "Sharpe Schoolfield fruit ripening rate temperature" (insect papers only); "ripening model temperature enzyme denaturation inactivation postharvest Tijskens van Kooten"; "tomato colour kinetic model lycopene high temperature inhibition Tijskens".
  - Web: "kinetic model ethylene production temperature above optimum deactivation term fruit respiration"; "kiwifruit 'ethylene production' high temperature limit inactivation reactivation thesis Massey model"; "tomato colour kinetic model temperature lycopene inhibition above 30 °C".
- A Massey thesis (bitstream 5b734440…) appears in search with chapters on "high-temperature limit for ethylene production" and "inactivation and reactivation" of ethylene and CO2 production in kiwifruit. The server refused the connection, so its model form is **unverified**. It may be the closest precedent. Worth retrieving manually: [mro.massey.ac.nz bitstream](https://mro.massey.ac.nz/bitstreams/5b734440-0573-4858-a87c-47357ea00b37/download).
- The full text of Atta-Aly 1992 (tomato ACC/ACO at high temperature) was not read.
- The ΔH_eq values reported for plant enzymes (for priors) were not found in the abstracts read.

---

## Q4. Batch-to-batch variation: biological age, latent maturity, and links to dry matter for Hass

### Takeaway
The dominant, empirically supported pattern is **generic rate constants plus one or two batch- or fruit-specific initial-state parameters**:
- Hernández 2021: F0 and E0;
- Pedreschi 2024: a single t_age;
- earlier: Tijskens/Hertog/Schouten.

It explains about 88–94% of Hass softening variance across 24 Chilean batches. **Dry matter is a poor fruit-level predictor** of time to ripen, but harvest date/maturity does shift ethylene timing systematically:
- Eaks 1980: monthly harvests from August to July;
- Rodríguez 2025: fruit development age.

Molecular markers correlate with the latent age (Hernández 2022: 46 genes). Seasonal parameter shifts also appear in tomato ethylene ODEs (Nguyen 2025).

### Cited Findings
- **Hernández 2021:** generic parameters + fruit-specific F0 and E0; 87.6% (batch) / 93.5% (fruit) variance explained; harvest firmness could not discriminate batches; E0 correlated with metabolites — [10.1016/j.postharvbio.2020.111457](https://doi.org/10.1016/j.postharvbio.2020.111457) [abstract, S2].
- **Pedreschi 2024:** a single t_age from preharvest history sets initial firmness and enzyme; 89% explained; warmer zones gave wider heterogeneity — [10.17660/actahortic.2024.1386.6](https://doi.org/10.17660/actahortic.2024.1386.6) [abstract, OpenAlex].
- **Hernández 2022:** E0 as "physiological age"; 46 genes correlated with E0; high-E0 fruit upregulate ethylene and ABA biosynthesis — [10.1016/j.postharvbio.2021.111806](https://doi.org/10.1016/j.postharvbio.2021.111806) [abstract, S2].
- **Hernández et al. 2016 review**, Fruits 71 — [10.1051/fruits/2016016](https://doi.org/10.1051/fruits/2016016) [abstract, OpenAlex]:
  - dry matter "correlates very well with oil content", but "does not correlate on a fruit-to-fruit basis with time to reach edible ripeness";
  - fruit of very different ages are harvested from one tree, so batches are heterogeneous.
- **Fuentealba et al. 2016:** for heterogeneity in days-to-ripe, a multiple-comparisons test of squared residuals suits small samples (n = 30); classical Bartlett/Cochran/Levene tests inflate type-I error there — [10.4067/s0718-16202016000300002](https://doi.org/10.4067/s0718-16202016000300002) [abstract, OpenAlex].
- **Eaks 1980**, Hass harvested **monthly, August to July**, J Am Soc Hortic Sci 105:744 — [10.21273/jashs.105.5.744](https://doi.org/10.21273/jashs.105.5.744) [abstract, OpenAlex]:
  - immature August fruit reached the climacteric and ethylene after about 18–21 d;
  - the peak respiration and peak ethylene rates increased as fruit matured;
  - days to climacteric and to softening decreased through the season;
  - exogenous ethylene or propylene did not induce ethylene production in immature fruit, but did in mature fruit.
- **Olivares et al. 2022:** low-DM (20–23%) vs high-DM (27%) Hass; 1-MCP applied after 21 d at 5 °C failed. Results were consistent over two years — [10.3390/plants11131781](https://doi.org/10.3390/plants11131781) [abstract, OpenAlex].
- **Rodríguez et al. 2025:** fruit development time (173–176 vs 212 days after labelling) changed ripening time (up to 13 d), non-ripening fruit (13%) and disorders — [10.1080/15538362.2025.2480570](https://doi.org/10.1080/15538362.2025.2480570) [abstract, OpenAlex].
- **Sibeko et al. 2024:** early-season South African Hass shows colour–softening desynchronisation. Ripening at 25 °C (vs 16 and 21 °C) improved exocarp colour and anthocyanin — [10.17221/72/2023-hortsci](https://doi.org/10.17221/72/2023-hortsci) [abstract, OpenAlex]. This is relevant to the hue state and maturity × temperature interaction.
- **Nguyen 2025:** summer and winter tomato fruit share one ODE structure, but some parameters take distinct values per season — [10.1093/jxb/eraf055](https://doi.org/10.1093/jxb/eraf055) [abstract, OpenAlex].
- **van der Sman 2025:** origin, climate and harvest-time differences live in a multi-dimensional pre-climacteric initial state — [10.1016/j.postharvbio.2025.113898](https://doi.org/10.1016/j.postharvbio.2025.113898) [abstract, OpenAlex].
- **Han 2023:** a per-fruit latent "days to ripe" is predictable from skin spectra (RMSE 1.2 d) — [10.1007/s11119-023-10022-y](https://doi.org/10.1007/s11119-023-10022-y) [abstract, OpenAlex].
- **Industry guidance and minimum DM thresholds:**
  - Queensland guidance: at least 23% DM for Hass, and mature fruit should ripen within 7–12 d — [Business Queensland](https://www.business.qld.gov.au/industries/farms-fishing-forestry/agriculture/crops/fruit-veg/avocado/harvest) [search snippet];
  - Colombian minimum DM of 23.5% — [10.15446/agron.colomb.v32n3.46031](https://doi.org/10.15446/agron.colomb.v32n3.46031) [metadata, OpenAlex];
  - WUR factsheet: sorting by initial firmness did not reduce batch firmness heterogeneity — [WUR GC30](https://www.wur.nl/en/show/Factsheet-GC30-Ripening-Homogeneity-of-Avocados.htm) [search snippet].

### Inferences
- **fclim0 is the project's E0/t_age.** The Chilean results are the best external evidence that a single batch latent plus generic rates is adequate at the batch level, at about 88–89% explained. The 2023–2025 literature (van der Sman, Hernández 2022) says one dimension is not enough at the fruit level or across origins.
- **The Eaks 1980 monthly-harvest series is an unused published covariate source.** It gives days to climacteric and ethylene peak versus harvest month for Hass from the same lab as Eaks 1978/1983. Digitised, it would allow a **covariate model fclim0 = h(harvest month)**, the only route in published data to Gwanpua's "correlate batch parameters to harvest markers" item (F3 in pass 3). Caveat: harvest month, not DM, and a different year.
- DM is the wrong covariate at fruit level (Hernández 2016). At the batch level it remains plausible, and Hernández 2021's two DM-based harvest stages are a published batch-level DM split. The per-batch E0 values are not public, so this is a gap.
- Fuentealba 2016's squared-residual test is a cheap, published way to test whether barrels differ in *spread*, not only in mean. It suits small-n group comparisons.

### Gaps
- No public table of per-batch E0/t_age with DM values for Hass was found (Hernández 2021 and Pedreschi 2024 full texts not opened).
- No published quantitative DM–days-to-ripen correlation at batch level was found. The search "Hass avocado ripening heterogeneity dry matter harvest days to ripen relationship variability" gave only qualitative statements.
- Whether Eaks 1980 reports a table or only figures of days-to-climacteric per month was not checked. Only the abstract was read.

---

## Q5. Future-work items that a small add-on (sub-questions 1–3) could address

### Takeaway
Six published future-work or limitation items map onto one-component add-ons. The two most data-supported are:
- **(A) a 2-parameter high-temperature fraction-active term on V_max,C2H4**, tested leave-one-temperature-out on Eaks 1978;
- **(B) a batch-latent model for fclim0 with a harvest-maturity covariate**, built from Eaks 1980 monthly harvests.

Both are new for ethylene ODEs as far as the searches above found.

### Cited Findings (the future-work items, each with source)
| # | Future-work / limitation (source) | Small add-on that addresses it | Where it plugs in | Data available |
|---|---|---|---|---|
| W1 | Arrhenius-only response fails at 35–40 °C (project P1b). Eaks 1978 ethylene collapse from 25–30 °C; Yu 1980 ACC→C2H4 heat-vulnerable | Equilibrium-model f_act(T) (2 params) vs a monotone spline/GP multiplier g(T). Hardest baseline: Arrhenius with a fitted ceiling | V_max,C2H4 only | Eaks 1978 (5 temperatures) [abstract](https://doi.org/10.21273/jashs.103.5.576); Silverstein 2026 for model choice [abstract](https://doi.org/10.1021/acscatal.6c03810) |
| W2 | Batch behaviour predictable "given the distribution of E0 is known" (Hernández 2021 [S2](https://doi.org/10.1016/j.postharvbio.2020.111457)); Gwanpua Sec. 4.4 stochastic fclim0 | Reduced hierarchy: fclim0 ~ Normal(μ, τ) on the logit scale, everything else shared, using an established sampler | Initial state fclim0 | 10 barrels + Eaks series |
| W3 | Link batch parameters to harvest markers (Gwanpua 4.4; Hernández 2022 genes [S2](https://doi.org/10.1016/j.postharvbio.2021.111806)) | Covariate regression μ(harvest month) inside W2 | fclim0 prior mean | Eaks 1980 monthly harvests [abstract](https://doi.org/10.21273/jashs.105.5.744) (needs digitising) |
| W4 | Pre-climacteric state not one-dimensional (van der Sman 2025 [abstract](https://doi.org/10.1016/j.postharvbio.2025.113898)) | 2-D batch latent (fclim0 + time shift) compared with 1-D by LOO/ELPD | Initial state | Same; risk of non-identifiability with 4–7 readings |
| W5 | Concentration–response shape for ethylene action (Tongonya 2021 Hill [abstract](https://doi.org/10.17660/actahortic.2021.1311.34)) | Swap Michaelis–Menten for Hill (1 extra param, n) as a shape-constrained alternative; model selection | Ethylene-action term (Km,clim) | 0, 1 and 10 µL/L treatments in the Gwanpua data |
| W6 | Use the model for protocol/ventilation design (Gwanpua Conclusion; Sonawane 2023 perforation optimisation [abstract](https://doi.org/10.1016/j.postharvbio.2023.112734); Waiyanet 2025 network design [metadata](https://doi.org/10.1016/j.jclepro.2025.146477)) | Bayesian optimisation over flow rate or ethylene dose on the calibrated Eq. 14 model (a CS add-on; output is a design recommendation, not a validation claim) | Eq. 14 headspace balance | Simulation only; must be labelled as model-based design |
| W7 | Hybrid kinetic-in-NN improves extrapolation (Guo 2025 [abstract](https://doi.org/10.1016/j.postharvbio.2025.114103)) but PINNs struggle at discontinuities (Ma 2025) | If a learned term is tried, put it on one smooth 1-D function (g(T) in W1), not on the state trajectory | V_max,C2H4(T) | Same as W1 |
| W8 | Tomato: season-specific parameters (Nguyen 2025 [abstract](https://doi.org/10.1093/jxb/eraf055)); lycopene synthesis inhibited above 35 °C (Shivashankara 2014 [abstract](https://doi.org/10.24154/jhs.v9i1.233)) | Partial pooling of season or lab parameters on the tomato branch; the same f_act(T) form on hue-enzyme synthesis if tomato data above 30 °C exist | Tomato branch | Ailsa Craig multi-lab set (no >30 °C data known) |

### Inferences
- **W1 is the best "slight gain, small code" candidate:**
  - it fixes a documented, physiologically explained failure (P1b) with about 20 lines of code and 2 parameters;
  - there is a clear mechanistic rationale (Yu 1980; Eaks 1978), so it is not an arbitrary ML patch;
  - the hardest baseline is the existing Arrhenius model plus an empirical cap;
  - the preregistrable test is leave-one-temperature-out on Eaks 1978 (hold out 30 °C, then 35 °C) on log-ethylene;
  - kill rule: if f_act does not beat the capped-Arrhenius baseline on both held-out temperatures, report it as not supported.

  The ML variant (monotone g(T)) is the comparison arm that makes it an "ML add-on" study. With only 5 temperatures, expect the 2-parameter form to win. Report either outcome.
- **W2 + W3 are a single study.** It answers Gwanpua's own next step and Hernández's "distribution of E0" requirement. The covariate adds novelty without new fruit, but it depends on digitising Eaks 1980.
- Every item above keeps the five- or eight-state architecture and adds at most 2 parameters or one 1-D function. This is consistent with the AGENTS.md rule against new pathways without demonstrated need. W1's need is demonstrated by P1b.

### Gaps
- Whether Eaks 1978 reports ethylene time-courses at each temperature or only peak values limits W1's held-out design. The project has digitised it (brief), but this pass did not inspect those files (instructed not to run project code).
- No published effect size exists for any of W1–W5 on ethylene ODEs, so "expected gain" cannot be cited. It must come from the project's own preregistered test.
- Not verified in this pass:
  - Defraeye 2021 digital-twin future work (covered in pass 3 at full-text level);
  - Génard/ETHY temperature handling (covered in earlier tomato notes).
