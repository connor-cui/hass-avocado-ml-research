# High-temperature suppression of whole-fruit ripening and softening (Hass and other climacteric fruit), and thermal-optimum model forms

AI-written research notes (Claude), 10 Dec 2026, for sub-question 2 of `docs/hass_refinement_research_brief.md`.

**What this pass adds.** It extends the ethylene-only notes in
`research_notes/Hass small ML addons and fixes/past_works_future_work.md` (Q3) and `small_hybrid_insertions.md` (Q1) to
softening and whole ripening. The material on ethylene heat inactivation is not repeated: ACO, Yu 1980, the Eaks 1978
ethylene abstract, the Daniel–Danson equilibrium model, Silverstein 2026, MMRT and the Add-on T failure. No project code
was run.

**Verification levels**

| Level | Meaning |
|---|---|
| **V1** | Full text opened and the passage read |
| **V2** | Abstract read (OpenAlex API) or a documentation page read in full |
| **V3** | Search snippet or summary only. Treat as unverified. |
| **M** | Metadata (title, venue, DOI) only |

**Downloads.** Two PDFs were saved to `D:/tmp_research_heat/`:
- `erickson1964.pdf`
- `lurie_wac3_p344.pdf`

---

## Q1. At what temperature does Hass ripening time stop decreasing, and why? Is suppression of softening enzymes documented?

### Takeaway
For Hass, the **mean** time to soften stops shortening at about **30 °C** and plateaus to 35 °C. Ripening fails outright at 40 °C. Eaks 1978, with fruit-temperature control, gives 6 / 5 / 4 / 4 d at 20 / 25 / 30 / 35 °C.

What goes wrong at 30–33 °C is mainly:
- **irregular ripening** between fruit;
- **quality loss** (flesh darkening, "fair" quality at 35 °C);
- **collapse of ethylene production**.

A clear slowdown of mean softening is not well supported. Erickson & Yamashita 1964 say the *average* pressure fell **faster** at 30 and 33 °C, even though not every fruit was ripe at 10 d.

**This matters for the project.** The project's observed ratios of 1.07–1.18 at 30–33 °C come from a "whole sample ripe" or "ripened properly" endpoint (Erickson, Hopkirk). They are not from a mean softening rate.

**On the mechanism:**
- In avocado, the climacteric and softening survive to 35 °C while ethylene is nearly absent.
- Heat (37–42 °C) delays avocado cellulase, and the enzyme then recovers.
- In tomato, PG mRNA falls at 35–38 °C. Recovery after heat is documented at 38 °C (Lurie 1996). A 35 °C study reports no recovery while fruit stay hot (V3 detail).
- In banana and tomato, the **colour** processes are the most heat-sensitive. Softening often continues.

### Cited Findings
**Hass (avocado)**
- **Erickson & Yamashita 1964**, 12 constant temperatures from 6 to 39 °C, Hass picked 24 July, 8 lots × 8 fruit per temperature — [CAS Yearbook 48:92-95](http://www.avocadosource.com/CAS_Yearbooks/CAS_48_1964/CAS_1964_PG_92-95.pdf) (V1; already used by the project):
  - Ripening time was "progressively shortened with higher temperatures up to 21 °C".
  - From 21 to 27 °C, "the time required for all fruit in the sample to ripen was 10 days".
  - At 30 and 33 °C, "average pressures seemed to decrease more rapidly than at lower temperatures", but "the ripening was more irregular, and even after 10 days not every fruit in the samples was soft enough to eat".
  - "the flesh of the fruit was seriously darkened at 33°C and above".
  - Weight loss was progressively greater at higher temperatures. Relative humidity was not controlled.
  - Stated optimum: 21–27 °C.
- **Eaks 1978**, Hass at 20, 25, 30, 35 and 40 °C in individual respiration chambers — [JASHS 103:576, doi:10.21273/jashs.103.5.576](https://doi.org/10.21273/jashs.103.5.576) (V1, local PDF `model/Hass Avocado ML/research_phase_3_2026_11_11/data/sources/Eaks_1978_Hass_20_to_40C.pdf`):
  - "Time to ripen at the various temperatures were: 6 days at 20°C; 5 days at 25°; 4 days at 30°; and 4 days at 35°."
  - At 40 °C, fruit "did not ripen normally; the tissue was discolored and rubbery".
  - Eating quality was excellent at 20–30 °C, fair at 35 °C and unacceptable at 40 °C.
  - The climacteric respiratory maximum *increased* from 20 to 35 °C. Peak ethylene at 30 °C was about one third of the 20–25 °C rate, with trace at 35 °C.
  - The authors conclude the climacteric and ethylene production "are independent at high temperature (35°), but at 40° both mechanisms are inhibited".
  - Proposed mechanism: protein synthesis, because inhibiting protein synthesis blocks ethylene synthesis and softening but not the climacteric.
  - Reversibility: after 1–2 d at 40 °C, transfer to 20 °C gave normal climacteric, ethylene and softening, "i.e., enzyme denaturation did not occur".
  - Ethylene or propylene still hastened ripening up to 35 °C, but not at 40 °C.
  - **Method warning in the same paper:** with unheated air flow, a chamber set at 30 °C gave exhaust air at 27 °C and fruit at 28 °C, "and even greater differences were observed at higher temperatures". Eaks therefore suggests earlier high-temperature studies "may be in error". Eaks heated the inlet air to fix this.
- **Hopkirk et al. 1994**, NZ Hass — [NZ J Crop Hortic Sci 22:305, doi:10.1080/01140671.1994.9513839](https://doi.org/10.1080/01140671.1994.9513839) (V2; already used):
  - "Fruit failed to ripen properly at 30°C."
  - Even at 25 °C, disorders were greater than at 20 °C.
  - For ripening at about 25 °C, quality was better without cool storage beforehand.
- **Zauberman, Schiffmann-Nadel & Yanko 1977** — [HortScience 12:353, doi:10.21273/hortsci.12.4.353](https://doi.org/10.21273/hortsci.12.4.353) (V2): between 10 and 25 °C, "the fruit softened at a rate which increases with increasing temperature". The study range stopped at 25 °C.
- **Lurie, Handros, Zauberman, Ackerman & Shapira 1995**, Fuerte and Hass heated at 37, 42 and 46 °C for 12–48 h, then 6 wk at 2 °C, then ripened at 20 °C — [WAC III pp. 344-347](https://www.avocadosource.com/WAC3/wac3_p344.pdf) (V1):
  - 24 h at 37 °C and 12 h at 42 °C "slowed the rate of fruit softening during the first 4 days at 20 °C".
  - Cellulase "appeared later in the heated fruits, but showed the same steep rise in activity between the third and fourth day".
  - The ethylene peak was shifted: control day 3, 37 °C day 4, 42 °C day 5. The respiratory climacteric still occurred by day 4 in all fruit.
  - "The treatments led in some cases to heat injury."
  - This is **direct avocado evidence of a delayed but recovering softening enzyme (cellulase) after heat**.
- **Woolf et al. 1995**, Hass heated in air at 25–46 °C for 0.5–24 h, stored at 0, 2 or 6 °C, then ripened at 20 °C — [JASHS 120:1050, doi:10.21273/jashs.120.6.1050](https://doi.org/10.21273/jashs.120.6.1050) (V2):
  - "Low-temperature storage and HT slowed avocado ripening, resulting in longer shelf life after storage."
  - HSP17/HSP70 mRNA peaked at 40 °C and declined at higher temperatures.

**Analogue fruit**
- **Tomato, Picton & Grierson 1988** — [Plant Cell Environ 11:265, doi:10.1111/j.1365-3040.1988.tb01145.x](https://doi.org/10.1111/j.1365-3040.1988.tb01145.x):
  - Fruit at 35 °C "fail to achieve normal pigmentation, soften little and show a marked decline in ethylene evolution".
  - Protein synthesis continues, with heat-shock mRNAs appearing. Most of 12 ripening-related mRNAs declined (V2, abstract truncated).
  - From a search summary only (V3): PG (pTOM6) mRNA declined rapidly; there was "no recovery during 120 h at 35°C"; exogenous ethylene did not reverse it.
- **Tomato, Lurie, Handros, Fallik & Shapira 1996**, 38 °C — [Plant Physiol 110:1207, doi:10.1104/pp.110.4.1207](https://doi.org/10.1104/pp.110.4.1207) (V2):
  - "Ethylene production, color development, and softening were inhibited during heating and recovered afterward."
  - ACO, phytoene synthase and PG mRNAs fell during heating.
- **Tomato, Florida thesis 1997**, "Physiological responses of tomato fruit to ethylene at high temperature" — [BHL record, doi:10.5962/bhl.title.104740](https://doi.org/10.5962/bhl.title.104740) (V2):
  - "Lycopene biosynthesis during ripening is inhibited at temperatures of 30C or higher."
  - Fruit held in air at 20–35 °C for 24–72 h, then moved to 20 °C, "ripened slowly and nonuniformily". C2H4 at 30 °C (and sometimes 35 °C) stimulated later red colour.
  - 40 °C for 48–72 h inhibited later red colour.
- **Banana, Seymour et al. 1987**, Cavendish ripened at 15–35 °C — [Ann Appl Biol, doi:10.1111/j.1744-7348.1987.tb03241.x](https://doi.org/10.1111/j.1744-7348.1987.tb03241.x) (V2):
  - Ripening rate of pulp and peel "accelerated with an increase in storage temperature up to about 24°C".
  - Above that, "the pulp softened and sweetened without the development of a fully yellow peel".
- **Banana, Acta Hortic 258 (1989)** — [doi:10.17660/actahortic.1989.258.30](https://doi.org/10.17660/actahortic.1989.258.30) (V2): failure to degreen above 24 °C "is not due to an inhibition by high temperature of either ethylene or carotenoid biosynthesis". It is due to chlorophyll retention.
- **Banana at 35 °C (Guoshu xuebao 2006)** — [OpenAlex record, no DOI](https://api.openalex.org/works?search=Effect%20of%201-methylcyclopropene%20on%20postharvest%20fruit%20ripening%20of%20banana%20stored%20at%20high%20temperature) (V2): untreated fruit at 35 °C "expressed the severe green skin". 1-MCP slowed the firmness decline, which implies pulp softening still proceeds at 35 °C.
- **Pear, Maxie et al. 1974** — [JASHS 99:344, doi:10.21273/jashs.99.4.344](https://doi.org/10.21273/jashs.99.4.344) (V2):
  - At 40 °C, ripening was inhibited and "Both production of, and sensitivity to, ethylene ... were almost totally suppressed".
  - At 30 °C, ethylene was greatly reduced. "Unless treated with C2H4, early-season fruit failed to ripen at 30°C although late-season fruit ripened spontaneously". Ripening was characterised by a "watery breakdown of the floral end".
  - Gas exchange was not limiting up to 50 °C.
  - Eaks 1978 calls the avocado mechanism "less sensitive to high temperature than in pears".
- **Mango:** no source with constant-temperature ripening above 30 °C was opened in this pass (see Gaps).

### Inferences
1. **Where the optimum lies, by endpoint.**

   | Endpoint | Optimum or limit | Sources |
   |---|---|---|
   | Mean softening time | Plateau between 30 and 35 °C (Eaks); no slower than at 27 °C up to 33 °C (Erickson's average pressures) | Eaks 1978; Erickson 1964 |
   | Ripening uniformity and quality ("all fruit ripe", "ripened properly", no darkening) | About 21–27 °C | Erickson 1964; Hopkirk 1994; Eaks 1978 |
   | Ethylene production | Already falling between 25 and 30 °C | Eaks 1978 |

   The project's failure-1 points (observed ratios of 1.07–1.18) measure the second endpoint. A thermal-optimum term fitted to them would build a uniformity or quality effect into the mean rate.

2. **The model's 30 °C ratio agrees with Eaks.** Eaks's 30 °C ratio is 4/6 = 0.67, close to the factor's 0.66–0.68 at 30 °C (`results/points.csv`). Eaks's own data therefore do **not** show the failure at 30 °C. They do show a flat 30→35 °C step (ratio 1.0, implied Q10 of 1), which Arrhenius cannot produce.

   The disagreement between Eaks and Erickson/Hopkirk may come from three things:
   - **Endpoint:** mean ripening vs every fruit ripe.
   - **Fruit-temperature control:** Eaks's warning; unknown for Erickson and Hopkirk.
   - **Harvest maturity:** compare Maxie's early- vs late-season pears.

3. **Mechanism ranking for Hass at 30–35 °C, best supported first:**
   - (a) Suppression of ethylene production (Eaks; ACC-oxidase heat lability, already in the earlier notes).
   - (b) Rising between-fruit dispersion or partial failure (Erickson; Hopkirk; Maxie's maturity dependence).
   - (c) Delayed softening-enzyme expression (cellulase after 37–42 °C in avocado, Lurie 1995; PG in tomato).
   - (d) Tissue injury (darkening at 33 °C and above; rubbery at 40 °C), which is irreversible.

   For constant 30 °C in avocado there is no direct evidence of membrane damage. Darkening is the only damage sign, and it appears from 33 °C.

4. **Process-specific suppression is the cross-species pattern.**
   - Colour (banana chlorophyll loss, tomato lycopene) fails first.
   - Ethylene fails next.
   - Softening and respiration persist longest (banana pulp softens at 35 °C; avocado climacteric rises to 35 °C).

   In the Gwanpua ODE, this argues for separate suppression multipliers per rate:
   - strong on ethylene synthesis;
   - mild or none on the softening enzyme;
   - possibly on hue.

   A single global factor is not supported. Gwanpua's colour Ea (275 kJ/mol) is the largest, so the hue state is the most likely to overshoot at 30–35 °C. The evidence (tomato, banana) says colour is the most heat-sensitive process.

5. **Reversibility.**
   - Short exposures (1–2 d at 40 °C in Hass; 12–24 h at 37–42 °C; 38 °C in tomato) are reversible delays.
   - Continuous holding at 33 °C and above gives visible damage (darkening).

   So an *instantaneous* equilibrium fraction-active term fits exposures of 2 d or less. A cumulative heat-dose damage state is justified only for continuous exposure at 33 °C and above. The project's failure points (continuous 30–33 °C) sit at the boundary.

### Gaps
- **Mango:** a constant-temperature ripening series above 30 °C was not found in the OpenAlex searches ("mango ripening temperature high temperature inhibition softening"; "mango fruit ripening high temperature 35 °C ethylene softening inhibited"). Known titles from memory (e.g. Ketsa et al. 1999 on heat and mango ethylene) were not opened, so they are not cited.
- **No avocado PG or cellulase measurements during *continuous* ripening at 30–35 °C were found.** The avocado enzyme evidence is from short pre-storage heat treatments only.
- **Picton & Grierson 1988:** the full text was not opened. The "no recovery during 120 h" detail is V3.
- **Fruit-temperature control:** whether Erickson 1964 or Hopkirk 1994 measured flesh temperature is not stated in the Erickson text read. Hopkirk's Methods were not reopened here.
- **Fuerte claims not traced:** a search summary said Fuerte at 30 °C "became leathery" and at 35 °C did not soften. No primary source for this was found, so it is not cited.

---

## Q2. Which thermal-optimum kinetic form is best supported, and with how many parameters?

### Takeaway
No fruit-ripening study comparing thermal-optimum forms was found. The largest general comparison (Kontopoulos et al. 2024: 83 models, 2,739 data sets) finds **no universal best model**:
- the top models have **3–4 parameters**;
- mechanistic forms such as Sharpe–Schoolfield do not beat simple phenomenological ones on fit;
- reliable optima need data on both sides of the peak.

For this project, the best-supported choice is the **Sharpe–Schoolfield high-temperature multiplier**. It has 4 parameters in total, i.e. Arrhenius plus 2 (T_h, E_h). It nests the published Arrhenius rates, so fits below about 25 °C are unchanged. Use it per process, with E_h fixed or given a prior.

Replacement forms do not nest Gwanpua's Arrhenius, and they would change the 5–20 °C calibration:
- Ratkowsky 1983 (4 parameters);
- O'Neill (4 parameters);
- Yan & Hunt (3 parameters);
- beta (5 parameters, "difficult to fit").

Enzyme-kinetic food models (Tijskens: enzyme formation plus denaturation) produce an optimum from mechanism rather than from a curve. They are the "postharvest-native" option, but they need enzyme data.

### Cited Findings
**Sharpe–Schoolfield (high-temperature form)**
- `r = r_Tref·exp[−E/k(1/T − 1/Tref)] / (1 + exp[E_h/k(1/T_h − 1/T)])`.
- 4 fitted parameters: r_Tref, E, E_h and T_h, where T_h is the temperature at which the enzyme is half active. Tref is fixed. The package authors call it "easy to fit".
- In the package example, E_h had a large standard error (14.2 ± 12.8 eV) while T_h was tight.
- Original paper: Schoolfield, Sharpe & Magnuson 1981 — [doi:10.1016/0022-5193(81)90246-0](https://doi.org/10.1016/0022-5193(81)90246-0) (M; cited 905).
- Documentation read: [rTPC sharpeschoolhigh_1981](https://padpadpadpad.github.io/rTPC/reference/sharpeschoolhigh_1981.html) (V2, documentation page).

**Ratkowsky**
- **1983:** `r = (a(T − Tmin))²·(1 − exp(b(T − Tmax)))²`, 4 parameters (a, b, Tmin, Tmax). "easy to fit" — [rTPC ratkowsky_1983](https://padpadpadpad.github.io/rTPC/reference/ratkowsky_1983.html) (V2).
- The 1983 paper says the model has "desirable statistical properties", with least-squares estimators "almost unbiased and normally distributed", across 30 bacterial strains — [J Bacteriol 154:1222, doi:10.1128/jb.154.3.1222-1226.1983](https://doi.org/10.1128/jb.154.3.1222-1226.1983) (V2).
- **The 1982 sub-optimal form** √r = b(T − T0) has 2 parameters. Its abstract states that Arrhenius "does not adequately describe the effect of temperature on bacterial growth", because ln r vs 1/T is curved — [J Bacteriol 149:1, doi:10.1128/jb.149.1.1-5.1982](https://doi.org/10.1128/jb.149.1.1-5.1982) (V2).
- **Ratkowsky et al. 2005**, "Unifying temperature effects on the growth rate of bacteria and the stability of globular proteins" (a protein-denaturation-based form) — [J Theor Biol, doi:10.1016/j.jtbi.2004.10.016](https://doi.org/10.1016/j.jtbi.2004.10.016) (M; abstract not returned).

**O'Neill 1972**
- `r = rmax·((CTmax − T)/(CTmax − Topt))^x·exp(x(T − Topt)/(CTmax − Topt))`, with x a function of Q10 and (CTmax − Topt).
- 4 parameters: rmax, Topt, CTmax, Q10. "easy to fit".
- Original is an Oak Ridge memo report — [rTPC oneill_1972](https://padpadpadpad.github.io/rTPC/reference/oneill_1972.html) (V2).
- Note that it has a **Q10 parameter**, which links directly to the project's Q10 diagnostics.

**Beta functions**
- **Niehaus 2012 beta:** 5 parameters. "difficult to fit"; the documented example hit the iteration limit — [rTPC beta_2012](https://padpadpadpad.github.io/rTPC/reference/beta_2012.html) (V2).
- **Yin et al. 1995 beta**, the crop-development version — [Agric For Meteorol 77:1, doi:10.1016/0168-1923(95)02236-q](https://doi.org/10.1016/0168-1923(95)02236-q) (M; parameter count not verified here).

**Cardinal temperatures, Yan & Hunt 1999**
- `r = Rmax·((Tmax − T)/(Tmax − Topt))·(T/Topt)^(Topt/(Tmax − Topt))`: 3 parameters (Rmax, Topt, Tmax), "the smallest number of parameters possible".
- Adjusted R² 0.747–0.998 across six crops; "highly predictive" for one independent maize data set — [Ann Bot 84:607, doi:10.1006/anbo.1999.0955](https://doi.org/10.1006/anbo.1999.0955) (V2). This resolves the earlier notes' "verify before citing" flag.
- Cardinal-temperature beta models are used preharvest for fruit development, e.g. loquat with best cardinal temperatures 4.8 / 9.0 / 42.2 °C — [Acta Hortic 1229_16](https://www.actahort.org/books/1229/1229_16.htm) (V3, search summary).

**Rosso CTMI**
- [doi:10.1006/jtbi.1993.1099](https://doi.org/10.1006/jtbi.1993.1099) (M). 4 parameters per the earlier notes (V3).

**Kontopoulos et al. 2024, cross-model comparison** — [Nat Commun, doi:10.1038/s41467-024-53046-2; PMC11473535](https://pmc.ncbi.nlm.nih.gov/articles/PMC11473535/) (full text via PMC, read through a summariser, so treat as V2)
- The comparison covered 83 models on 2,739 thermal performance data sets, plus 56 enzyme data sets. It found "no model consistently reaching high AICc weights".
- None of the ten best models for physiological traits was mechanistic. Mechanistic models did not beat Briere I, even for single enzymes.
- Every top-ten list held 3–4-parameter models, even at 8 or more temperatures. Median AICc weights of the top ten never exceeded 0.05.
- The Johnson–Lewin model is equivalent to a 4-parameter Sharpe–Schoolfield variant.
- Estimating the optimum needs "numerous data points before and after the peak"; without them estimates may be imprecise and biased.
- Recommendations:
  - use AICc-weighted model averaging, but only of parameters that are "fully equivalent across models";
  - fit only when parameters are fewer than distinct temperatures;
  - parameter-rich models can be unidentifiable.

**Enzyme-stability Arrhenius ("EAAR"), DeLong et al. 2017**
- Combines reactant kinetics with protein-stability thermodynamics to explain unimodal metabolic-rate curves and temperature-dependent apparent Ea — [Ecol Evol, doi:10.1002/ece3.2955](https://doi.org/10.1002/ece3.2955) (V2; parameter count not in abstract).

**Postharvest enzyme-kinetic route (Tijskens)**
- Tijskens et al. 1998, peach PG and firmness — [J Food Eng 35:111, doi:10.1016/s0260-8774(98)00003-x](https://doi.org/10.1016/s0260-8774(98)00003-x) (M). Per a search summary (V3), PG activity is modelled as formation from an inactive precursor plus decay or denaturation to an inactive form, with consistent denaturation parameters across two seasons.
- Tomato follow-up: van Dijk et al. 2005, Tradiro firmness — [doi:10.1016/j.jfoodeng.2005.07.017](https://doi.org/10.1016/j.jfoodeng.2005.07.017) (M).
- Tijskens 2021 argues for designing reaction mechanisms and "NEVER change the resulting mathematics" — [Acta Hortic 1311.1, doi:10.17660/actahortic.2021.1311.1](https://doi.org/10.17660/actahortic.2021.1311.1) (V2).

### Inferences
1. **Parameter counts relevant here:**

   | Form | Total params (per rate) | Extra vs Gwanpua Arrhenius | Nests Gwanpua? | Notes |
   |---|---|---|---|---|
   | Arrhenius (current) | 2 (k_ref, Ea) | 0 | — | No optimum |
   | Sharpe–Schoolfield high / Daniel–Danson equilibrium fraction | 4 | +2 (T_h, E_h); +1 if E_h is fixed | Yes (T ≪ T_h) | Same algebra; reversible, instantaneous |
   | Sharpe–Schoolfield full (adds low-T inactivation) | 6 | +4 | Yes | Low-T pair not needed here (not opened; listed in rTPC) |
   | Ratkowsky 1983 | 4 | replaces | No | Hard T_max where rate = 0 |
   | O'Neill 1972 | 4 | replaces | No | Has a Q10 parameter |
   | Yan & Hunt 1999 | 3 | replaces | No | Fewest parameters; rate = 0 at T = 0 °C (a crop baseline) — unsuitable below 5 °C for fruit |
   | Beta (Niehaus/Yin) | 4–5 | replaces | No | Hard to fit |
   | Enzyme formation + denaturation ODE (Tijskens) | +2 per enzyme (Ea of denaturation, k_ref) | structural | Partly | Optimum emerges from mechanism; needs enzyme data |

2. **Best supported for this project: Sharpe–Schoolfield-high.** Kontopoulos says no form wins on fit, so the choice rests on three things:
   - it nests the frozen model (AGENTS.md: do not alter calibrated behaviour without need);
   - it has a mechanistic reading (reversible enzyme inactivation, which matches Eaks's reversibility);
   - it has the fewest new parameters.

   Ratkowsky and O'Neill are the right **comparison arms** in a small, AICc- and leave-one-data-set-out-ranked library, following Kontopoulos's recommendation to compare several dissimilar models.

3. **A plateau, not a peak.** Eaks's equal 4 d at 30 and 35 °C is reproduced by Sharpe–Schoolfield when T_h ≈ 30–33 °C and E_h is moderate. The Arrhenius rise and the inactivation then cancel. It does not need a reversal.

   Apply the multiplier to:
   - ethylene synthesis (T_h low, about 27–30 °C);
   - possibly the hue enzyme;
   - not, or only weakly, the softening enzyme (Eaks: softening hastened to 35 °C).

   The ripening-time ratio is then governed by whichever rate limits softening in the ODE.

4. **Heat damage beyond the equilibrium form.** If continuous exposure at 33 °C and above must give irreversible effects (Erickson's darkening; Eaks at 40 °C), add one damage state D:
   - `dD/dt = k_d,ref·exp[E_d/R(1/T_ref − 1/T)]`, active only above a threshold.
   - Multiply the softening and hue rates by (1 − D).

   This adds 2–3 parameters. These are standard forms written here as a proposal, not copied from an opened source. No Hass data separate this from the equilibrium form except the 1–2 d reversibility at 40 °C (Eaks).

### Gaps
- No paper fitting Sharpe–Schoolfield, Ratkowsky, O'Neill, beta or cardinal forms to **postharvest ripening or softening rates** was found. Searches:
  - WebSearch: "fruit ripening rate temperature optimum model cardinal temperature OR beta function OR Sharpe-Schoolfield postharvest tomato banana mango" (extended), which returned only preharvest loquat and peach thermal-time models and a 2022 tomato sigmoid model;
  - OpenAlex: "Tijskens enzyme denaturation optimum temperature firmness model fruit";
  - OpenAlex: "kiwifruit softening temperature model optimum high temperature inactivation Hertog".
- Full texts of Schoolfield 1981, Ratkowsky 2005, Rosso 1993, Yin 1995 and Tijskens 1998 were not opened.
- The Tijskens peach denaturation parameter values are unknown.

---

## Q3. Which parameters are identifiable from published data?

### Takeaway
With published Hass data above 25 °C, the warm-side temperatures are 24, 25, 27, 30, 33 and 35 °C, plus a 40 °C failure. They come from three sources (Erickson, Hopkirk, Eaks 1978) and disagree in direction at 30–33 °C.

- **One threshold parameter per process (T_h) is estimable** if E_h is fixed or given a strong prior.
- **E_h is not estimable**: there are too few temperatures beyond the peak, and the rTPC example shows the same.
- **T_max-type parameters** (Ratkowsky, O'Neill, Yan & Hunt) are bracketed only as "≤ 40 °C" by Eaks's 40 °C failure.
- **The data-set effect is about the size of the heat effect.** Any heat term must be tested leave-one-data-set-out, and it should be judged against an endpoint-matched target.

### Cited Findings
- Eaks 1978 ripening times 6 / 5 / 4 / 4 d at 20 / 25 / 30 / 35 °C, with failure at 40 °C. Daily resolution only, so 4 d vs 4 d cannot resolve differences under 1 d — [doi:10.21273/jashs.103.5.576](https://doi.org/10.21273/jashs.103.5.576) (V1).
- Erickson 1964 sampled "at intervals". From 21 to 27 °C all gave 10 d, a resolution artefact the project already flags. At 30 and 33 °C the endpoint was incompletely reached by 10 d — [CAS 48:92](http://www.avocadosource.com/CAS_Yearbooks/CAS_48_1964/CAS_1964_PG_92-95.pdf) (V1).
- Hopkirk 1994: 30 °C, "failed to ripen properly", after 10 d at 6 °C — [doi:10.1080/01140671.1994.9513839](https://doi.org/10.1080/01140671.1994.9513839) (V2).
- The rTPC Sharpe–Schoolfield example shows E_h poorly constrained (SE about the size of the estimate) while T_h is tight — [rTPC](https://padpadpadpad.github.io/rTPC/reference/sharpeschoolhigh_1981.html) (V2).
- Kontopoulos 2024: fit only when the number of parameters is below the number of distinct temperatures; the optimum needs points before *and after* the peak — [PMC11473535](https://pmc.ncbi.nlm.nih.gov/articles/PMC11473535/) (V2).
- From the earlier notes (not reopened): fitted activation enthalpy and entropy are strongly compensated (Silverstein 2026).

### Inferences
1. **What can be fitted:**
   - **T_h for softening/ripening:** one parameter, with E_h fixed, e.g. tied to the scale of the ethylene term or set by a sensitivity grid.
   - **T_h for ethylene:** from the Eaks ethylene peaks (earlier notes).
   - **T_h for hue:** cannot be fitted from Hass data (no Hass colour series at 30 °C and above was opened). Tomato and banana show only direction.
2. **What cannot be fitted:**
   - E_h;
   - a separate irreversible damage rate (only the Eaks 40 °C transfer experiment informs it, and only as "no damage after ≤ 2 d");
   - Ratkowsky's b, or Tmax as a point value.
3. **Endpoint mismatch is the main identifiability problem.** Erickson's and Hopkirk's "all fruit ripe / properly ripe" endpoints include a dispersion component. Fitting a mean-rate T_h to them would set T_h too low (below about 28 °C), and that would then contradict Eaks at 30 °C.

   **Preregistrable fix:** model the endpoint as time to the q-th quantile of a fruit population, with a per-fruit lognormal rate spread σ(T).
   - σ is constant below T_s and grows above it: 1–2 parameters.
   - Test it against a mean-rate-only Sharpe–Schoolfield, leave-one-data-set-out (Eaks ↔ Erickson ↔ Hopkirk).

   If neither beats Arrhenius-with-flagged-points-excluded on held-out sets, report the heat failure as **data-set-specific (not supported as a general term)**.
4. **Leave-one-data-set-out design with 3 warm data sets:**
   - fit T_h on two data sets and predict the third;
   - kill rule: T_h estimates across folds differ by more than about 5 °C, or the held-out error is not lower than a baseline that simply excludes points at 30 °C and above (i.e. declares the model's domain ≤ 27 °C).

   The domain-restriction baseline is the hardest honest competitor, because it is what the project already does.

### Gaps
- No Hass data set with **several fruit-level ripening times at 28–34 °C** (enough to estimate σ(T) directly) was found among sources opened.
- Whether the project's digitised Erickson values are per-lot means or "all fruit ripe" times was not checked (project code not run). This decides which endpoint the heat term must match.

---

## Q4. Hass, Fuerte or other data sets with ripening or softening at ≥ 25 °C that the project has NOT used (design only, Methods; no results)

### Takeaway
No new A-grade Hass constant-temperature series at 30 °C or above was found.

The most useful unused material is:
- **(1) Eaks 1978's own ripening-time column.** The project used the ethylene data, not the days-to-ripe. It is not blind: values are recorded in Q1.
- **(2) Short heat-exposure studies** (Woolf 1995; Lurie 1995; Woolf 1999). They are suited to testing reversibility, not constant-temperature ratios.
- **(3) Several title-level candidates**, still to be screened blind.

Banana (Seymour 1987, 15–35 °C) and pear (Maxie 1974) are analogue-only.

### Cited Findings (Methods or design only; blind status stated)

| # | Source | Design (from Methods or title) | Blind status |
|---|---|---|---|
| 1 | Eaks 1978, [doi:10.21273/jashs.103.5.576](https://doi.org/10.21273/jashs.103.5.576) (V1) | Hass, individual chambers at 20/25/30/35/40 °C, inlet air heated so fruit = set temperature; firmness-based time to ripen; 40 °C → 20 °C transfer after 1–2 d | **Not blind** (used for ethylene; ripening times read in this pass). Use as training or descriptive, not holdout. |
| 2 | Woolf et al. 1995, [doi:10.21273/jashs.120.6.1050](https://doi.org/10.21273/jashs.120.6.1050) (V2) | Hass heated in air at 25–46 °C for 0.5–24 h, stored at 0/2/6 °C, ripened at 20 °C | Direction seen in the abstract ("HT slowed avocado ripening"). Numbers not seen. Partially blind; reversibility test only. |
| 3 | Lurie et al. 1995 WAC III, [PDF](https://www.avocadosource.com/WAC3/wac3_p344.pdf) (V1) | Fuerte and Hass, 37/42/46 °C for 12–48 h, then 6 wk at 2 °C, then 7 d at 20 °C; penetrometer firmness (5 fruit), cellulase, C2H4, CO2 | **Not blind** (full text read). Mechanism evidence only. |
| 4 | Woolf et al. 1999, "Preharvest exposure to the sun influences postharvest responses of 'Hass' avocado fruit", PBT, [doi:10.1016/s0925-5214(98)00077-5](https://doi.org/10.1016/s0925-5214(98)00077-5) (M) | Title only; design to be read | Blind (title only) |
| 5 | Woolf et al. 2000, JASHS 125:370, [doi:10.21273/jashs.125.3.370](https://doi.org/10.21273/jashs.125.3.370) (M) | Already listed in the blind screen (not opened) | Blind |
| 6 | Pérez et al. 2004, "Effect of storage temperature on the shelf life of Hass avocado", FSTI, [doi:10.1177/1082013204043763](https://doi.org/10.1177/1082013204043763) (M) | Title only; temperatures unknown | Blind |
| 7 | Agro Productividad 2026, "Firmness and antioxidant compound changes in avocado pulp during ripening at different storage temperatures", [doi:10.32854/1jnde665](https://doi.org/10.32854/1jnde665) (M) | Title only; cultivar and temperatures unknown | Blind |
| 8 | "Delayed fruit harvest and ripening temperature effects on post-harvest quality of 'Reed' avocado", Transylvanian Review 2017 (M; no DOI in OpenAlex) | Reed cultivar; ripening temperature factor | Blind |
| 9 | "Reducing post-harvest disease in Fuerte avocados by temperature management", Aust J Exp Agric 1983, [doi:10.1071/ea9830331](https://doi.org/10.1071/ea9830331) (M) | Fuerte; temperature regimes unknown | Blind |
| 10 | Acta Hortic 911.65 (2011), "Importance of cold chain maintenance and storage temperature to avocado ripening and quality", [doi:10.17660/actahortic.2011.911.65](https://doi.org/10.17660/actahortic.2011.911.65) (M) | Likely storage-break temperatures | Blind |
| 11 | USDA MRR-697 (1965), "Ripening and Storage of Florida Avocados", [doi:10.22004/ag.econ.313439](https://doi.org/10.22004/ag.econ.313439) (V2 abstract) | 7 seasons (1957–64), >7,000 fruit, >30 groves, Florida (West Indian/Guatemalan) cultivars, ripening and storage temperatures | **Partly exposed:** a search summary gave a qualitative statement on ripening at 80 °F and above. Not Hass; analogue only. |
| 12 | Seymour et al. 1987, banana 15–35 °C, [doi:10.1111/j.1744-7348.1987.tb03241.x](https://doi.org/10.1111/j.1744-7348.1987.tb03241.x) (V2) | Constant ripening temperatures; pulp and peel | Not blind (abstract). Analogue for process-specific suppression. |
| 13 | Maxie et al. 1974, Bartlett pear 20–50 °C, early vs late season, [doi:10.21273/jashs.99.4.344](https://doi.org/10.21273/jashs.99.4.344) (V2) | Constant temperatures plus ethylene treatment | Not blind. Analogue for the maturity × heat interaction. |
| 14 | Florida tomato thesis 1997, [doi:10.5962/bhl.title.104740](https://doi.org/10.5962/bhl.title.104740) (V2) | 20–40 °C for 24–72 h ± 100 or 1,000 ppm C2H4, then 20 °C | Not blind. Tomato-branch analogue (heat dose → colour). |

Already in the project's lists, so not repeated as new: Sierra 2019, Cox 2004, Donetti 2011, Zauberman 1977 (range 0–25 °C, abstract read here), Bittencourt 2024, Eliseeva 2026, Arpaia 2018, Sibeko 2024, Sibuyi 2018.

### Inferences
- **For a constant-temperature heat term,** the only fold-honest route with existing Hass data is leave-one-data-set-out across Eaks 1978, Erickson 1964 and Hopkirk 1994. All three are seen, so this is a robustness check, not validation.
- **Holdout candidates.** Candidates 4, 6, 7, 9 and 10 should be screened Methods-only by the blind protocol in `research_notes/Hass blind holdout screen/candidates.md`. They are the only possible untouched holdouts.
- **Reversibility.** Woolf 1995 and Lurie 1995 can test the reversible-vs-damage choice (Q2 inference 4). They use heat-then-cold-then-20 °C histories, so they need the storage-phase fix (sub-question 1) first.

### Gaps
- **Search-exposure log for this pass** (for the blind protocol):
  - **Florida MRR-697:** qualitative direction at 80 °F and above (search summary).
  - **Woolf 1995:** abstract direction.
  - **Colombian Hass study, 17/20/23 °C** (repositorio/scielo results, after 5/7/9 °C storage): the best condition stated in a search summary. Below 25 °C; not a candidate.
  - **Chilean Canessa thesis (avocadosource):** a snippet said 2-d breaks at 25 °C during storage accelerated softening. Mark it non-blind if it is ever screened.
  - **Arpaia 2018 (already excluded):** a search summary said brief 20–35 °C exposures (24–48 h) "negatively affect fruit quality".
- Candidates 4, 6, 7, 8, 9 and 10 were **not opened**. Their temperatures may all be below 25 °C. Searches used: OpenAlex title search only, printing titles without abstracts, for:
  - "avocado ripening temperature"
  - "Hass avocado high temperature ripening"
  - "avocado ripening 30 °C"
  - "Fuerte avocado ripening temperature"
  - "avocado shelf life temperature 25 °C"
  - "avocado heat stress ripening"
  - "avocado fluctuating temperature ripening"
  - "Persea americana ripening temperature softening"
- **No Hass data with fluctuating temperatures including ≥ 25 °C** were found in these title lists.
