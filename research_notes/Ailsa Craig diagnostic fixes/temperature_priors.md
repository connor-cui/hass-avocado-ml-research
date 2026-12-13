# Temperature dependence of tomato ethylene production and ripening timing: informative priors when temperature is confounded with lab

Context: the transferred Gwanpua et al. (2018) avocado model fixes Ea_clim = 59 kJ/mol and Ea_diff = 19 kJ/mol. In the 13-series, 6-lab tomato set, 25 °C comes from one lab and 20 °C from three others. The model over-predicts at 25 °C and under-predicts at 20 °C.

Reference conversions (computed here, not taken from a source): with Arrhenius, the 25 °C / 20 °C rate ratio is exp[(Ea/R)(1/293.15 - 1/298.15)]. Ea = 19 gives 1.14; Ea = 40 gives 1.32; **Ea = 59 gives 1.50**; Ea = 80 gives 1.73. The equivalent Q10 over 20-30 °C is 1.29, 1.72, 2.22 and 2.95.

Labels used below: **[ETH]** means the value is for ethylene production. **[COL]** means colour or ripening-stage timing, not ethylene. **[DERIVED]** means I computed an Arrhenius fit from published day counts; the paper did not report an Ea itself.

---

## Q1. Published Q10 / Ea values for tomato ethylene production rate and for ripening or colour-change rate

### Takeaway
I found **no primary paper that reports a fitted Ea or Q10 for tomato ethylene production rate across 10-30 °C**. The only ethylene contrast was a two-point extension table: about 1.2-1.5 µL/kg/h at 10 °C against 4.3-4.9 at 20 °C, which implies Q10 ≈ 3.4 (Ea ≈ 85 kJ/mol). The 10 °C point sits at the chilling boundary, so this is probably an overestimate. For **colour or ripening rate**, published day counts across 12-30 °C (Ciptaningtyas et al. 2022; UC Davis table) give **Ea ≈ 50-55 kJ/mol over 15-25 °C (Q10 ≈ 2.0-2.2)**. That is close to the avocado Ea_clim of 59 kJ/mol. Over 12-25 °C the apparent Ea is higher (about 70-100 kJ/mol), because 12 °C is near the chilling threshold.

### Cited Findings

**Ethylene production rate [ETH]**
- About 1.2-1.5 µL C2H4/kg/h at 10 °C for tomato, from the UC Davis Postharvest Technology Center tomato pages. I saw this only as a search snippet; the page returned HTTP 403 to my fetches — [UC Davis Postharvest, Tomato "Maturity and Quality"](https://postharvest.ucdavis.edu/node/8181); [UC Davis produce facts: Tomato](https://postharvest.ucdavis.edu/produce-facts-sheets/tomato)
- About 1.2-1.5 µL/kg/h at 10 °C against 4.3-4.9 µL/kg/h at 20 °C, as reproduced in an extension handout that appears to copy the UC Davis table. This is a **secondary source**; I could not verify the 20 °C row on the UC Davis page — [Bioconservación tomato handout (PDF)](https://www.bioconservacion.com/res/PP%20Tomatoe%20(EN).pdf)
  - [DERIVED] Midpoint ratio 4.6 / 1.35 = 3.4, so Q10 (10→20 °C) ≈ 3.4 and Ea ≈ 85 kJ/mol. The range of the bounds is Q10 2.9-4.1 (Ea ≈ 73-97 kJ/mol). Stage and cultivar are not stated, and these are likely generic "ripening fruit" values.
- One review gives a tomato climacteric ethylene peak of about 12-15 nL/g/h (= µL/kg/h) on a fresh-weight basis, placed between the mature-green and pre-breaker stages. The temperature is not stated in the snippet — [Postharvest Physiology of Tomato (academia.edu)](https://www.academia.edu/4134550/Postharvest_Physiology_of_Tomato)
- In one storage study, the ethylene peak was higher at 25 °C than at 16 °C, with the 16 °C peak around day 6. The cultivar was not captured — [Journal of Horticultural Research 2015, 23(2):121-126](https://artefacts-discovery.researcher.life/full_text/DA-2/2e/2e2f76b69c0f37ed904edb5c27e6fe39/full_text/8fd22c512e8612ba72a5626026b221ce.pdf)
- In ripening tomato, maximum ethylene production fell as temperature rose above 25 °C: there was a significant decrease between 25 and 30 °C, only trace amounts at 35 °C, and essentially none at 40 °C. Fruit shifted from 25 °C to 35-40 °C lost ACC synthase activity quickly and EFE (ACC oxidase) activity slowly. The inhibition was reversible on return to a permissive temperature, and recovery needed new protein synthesis (blocked by cycloheximide) — Biggs, Woodson & Handa (1988) *Physiologia Plantarum* 72:572-578, [Scilit record](https://www.scilit.net/publications/728a0da62543ea6c273f4bfb7c1bede4); [ResearchGate](https://www.researchgate.net/publication/229866136_Biochemical_basis_of_high_temperature_inhibition_of_ethylene_biosynthesis_in_ripening_tomato_fruit)
- Tomato fruit held at 35 °C did not reach normal pigmentation, softened little and showed a marked decline in ethylene evolution; ripening-gene mRNAs such as polygalacturonase were suppressed — Picton & Grierson (1988) *Plant, Cell & Environment*, [Scilit](https://scilit.com/publications/b2fdcc31feb8c49211c21e62bc1e9ea4)
- At 38 °C, ethylene production, colour development and softening were reversibly suppressed and recovered after transfer to 20 °C — Lurie et al. (1996) *Plant Physiology*, [PMC160909](https://pmc.ncbi.nlm.nih.gov/articles/PMC160909)
- Mature-green 'Sunny' tomatoes treated with ethylene at 30 or 35 °C showed enhanced ethylene biosynthesis and colour development, but only after transfer to 20 °C air. Exposure at 40 °C for 48-72 h permanently impaired ethylene production. Fruit treated at any of the five temperatures (20-40 °C) for 48 h peaked in ethylene production 3-5 d after transfer to 20 °C — [HortTechnology 30(6):773 (2020)](https://journals.ashs.org/view/journals/horttech/30/6/article-p773.xml); [DOAJ](https://doaj.org/article/fcd6e7810cc0401da18fd074fc887fbe)
- A related dissertation ranks ethylene production as 35 > 30 > 25 °C at short exposures, with inhibition after 48-72 h at 40 °C. I could not verify its bibliographic details — [archive.org dissertation](https://www.archive.org/download/physiologicalres00masa/physiologicalres00masa.pdf)
- Heat-sensitive tomato genotypes do not ripen normally above 30 °C, with less softening and lower ethylene evolution; summer-grown fruit reached their ethylene peak later, at red-ripe — [Frontiers in Plant Science 2023, 10.3389/fpls.2023.1195020](https://www.frontiersin.org/articles/10.3389/fpls.2023.1195020)
- A study of mature-green tomato ripening under ethylene treatment found the temperature response "well described by the Arrhenius model" (RMSE 0.012-0.030). **The fitted Ea was not visible** in what I could access — [ResearchGate: Physiological Response of Mature Green Tomatoes to Treatment with Ethylene at High Temperature](https://researchgate.net/publication/347766346_Physiological_Response_of_Mature_Green_Tomatoes_to_Treatment_with_Ethylene_at_High_Temperature)

**Colour / ripening rate [COL]**
- Ciptaningtyas et al. (2022), *Sci. Rep.* 12:8241, [doi:10.1038/s41598-022-12219-z](https://pmc.ncbi.nlm.nih.gov/articles/PMC9114344/). Mature-green 'Miracle', 'Rei-getsu' and 'Momotaro York' were stored at 12, 15, 20, 25 and 30 °C, with 5 fruit per cultivar per temperature. CIE a* was fitted with a logistic model per fruit. Days to each USDA stage:

| Cultivar | T (°C) | Breaker | Turning | Pink | Light red | Red |
|---|---|---|---|---|---|---|
| Miracle | 12 / 15 / 20 / 25 / 30 | 25 / 13 / 6 / 4 / 4 | 27 / 14 / 7 / 5 / 5 | 31 / 16 / 9 / 7 / 6 | 34 / 18 / 10 / 8 / 6 | 39 / 21 / 12 / 10 / 7 |
| Rei-getsu | 12 / 15 / 20 / 25 / 30 | 24 / 13 / 6 / 4 / 4 | 26 / 15 / 7 / 5 / 5 | 31 / 18 / 9 / 7 / 6 | 35 / 19 / 11 / 8 / 7 | 39 / 22 / 12 / 11 / 9 |
| Momotaro York | 12 / 15 / 20 / 25 / 30 | 28 / 14 / 12 / 8 / 10 | 29 / 15 / 13 / 9 / 11 | 32 / 17 / 15 / 10 / 14 | 34 / 18 / 16 / 11 / 17 | 37 / 21 / 18 / 15 / 24 |

  - Averaged over cultivars: onset of red at about 23, 13, 8, 6 and 6 d, and fully ripe at 39, 21, 14, 10 and 14 d, for 12, 15, 20, 25 and 30 °C — [PMC9114344](https://pmc.ncbi.nlm.nih.gov/articles/PMC9114344/)
  - At 30 °C, onset and full ripeness occurred together and fruit turned orange/yellow (β-carotene rather than lycopene). The paper itself reports **no** Ea, Q10 or Arrhenius fit; it fitted time lag against temperature with a cubic — same source.
  - The paper cites literature that lycopene forms only between about 12 and 32 °C, that normal ripening does not occur above 30 °C, and that at 33 °C lycopene and β-carotene synthesis are equally repressed — same source.
- [DERIVED] My Arrhenius fits of ln(1/days) against 1/T, using the table above (least squares, SE from residuals):

| Series | Range | Ea (kJ/mol) ± SE | Implied Q10 |
|---|---|---|---|
| Miracle, to breaker | 15-25 °C | 84 ± 14 | 3.3 |
| Miracle, to red | 15-25 °C | 53 ± 15 | 2.1 |
| Rei-getsu, to breaker | 15-25 °C | 84 ± 14 | 3.3 |
| Rei-getsu, to red | 15-25 °C | 50 ± 21 | 2.0 |
| Momotaro York, to breaker | 15-25 °C | 40 ± 11 | 1.75 |
| Momotaro York, to red | 15-25 °C | 24 ± 1 | 1.4 |
| Cultivar mean, onset of red | 15-25 °C | 55 ± 8 | 2.2 |
| Cultivar mean, fully ripe | 15-25 °C | 53 ± 2 | 2.1 |
| Cultivar mean, onset / fully ripe | 20-25 °C only (2 points) | 42 / 49 | 1.8 / 2.0 |
| Cultivar mean, onset / fully ripe | 12-25 °C | 71 ± 12 / 70 ± 12 | 2.7 |

- Days to full red for mature-green fruit: about 18, 15, 12, 10, 8 and 7 d at 12.5, 15, 17.5, 20, 22.5 and 25 °C, attributed to a UC Davis/UCANR workshop deck (M. Cantwell). **I saw this only in a search-result summary; the PDF returned 404, so treat it as unverified** — [UCANR deck](https://ucanr.edu/datastoreFiles/234-2818.pdf?)
  - [DERIVED] Ea = 55 ± 1.5 kJ/mol over 12.5-25 °C (Q10 ≈ 2.2); the 20→25 °C ratio of 10/7 = 1.43 gives Ea ≈ 52 kJ/mol.
- Lycopene formation in **fresh-cut** tomato slices: Ea = 92.4 ± 7.3 kJ/mol, with storage temperatures from about 8 °C upward. I saw this as a search snippet; the PDF is encrypted and I could not read the full text. It is for slices, not whole fruit — [Modelling quality of fresh-cut tomato based on stage of maturity and storage conditions (WUR edepot)](https://edepot.wur.nl/121699)
- Firmness loss in fresh-cut tomato: Ea = 87.5 and 94.8 kJ/mol (snippet only). This is firmness, not colour or ethylene — [Postharvest Biol. Technol., ScienceDirect S0925521404001863](https://www.sciencedirect.com/science/article/abs/pii/S0925521404001863)
- UC Davis gives 20 °C as the optimum ripening temperature for sensory and nutritional quality. It recommends storing mature-green fruit at 12.5-15 °C and notes that most fruit held more than a week at 5 or 7.5 °C decayed and did not ripen. Fruit ripened above 25 °C become more yellow, less red and softer (snippets) — [UC Davis node/8181](https://postharvest.ucdavis.edu/node/8181); [UC Davis produce facts: Tomato](https://postharvest.ucdavis.edu/produce-facts-sheets/tomato)

### Inferences
- **The literature does not clearly support Ea_clim being much lower than 59 kJ/mol for tomato.** Whole-fruit colour-progression data over 15-25 °C give about 50-55 kJ/mol, and the two-point 20→25 °C contrasts give about 42-52 kJ/mol. Explaining the observed 25/20 °C misfit with temperature alone would need a much smaller Ea. If the misfit pattern requires something near the 25/20 ratio of about 1.1-1.2 (Ea ≈ 15-30), that would sit at the low edge of the cultivar spread (Momotaro York to red: 24 kJ/mol). A lab effect such as cultivar, harvest maturity, gas-measurement method or headspace is the more parsimonious explanation. This is an inference, not a test.
- Cultivar heterogeneity is large: Ea ranged from 24 to 84 kJ/mol depending on cultivar and on whether the endpoint was breaker or red. Any prior on Ea should be wide (geometric SD of about 1.3-1.4 on the kJ/mol scale).
- Ea is endpoint-dependent. Breaker timing, which tracks climacteric onset and is the closest analogue to Ea_clim, shows a higher apparent Ea (about 84 for two cultivars) than full red. Ethylene production itself (Q10 ≈ 3.4 over 10-20 °C) also looks steeper than colour.
- Including 12 °C raises apparent Ea to about 70-100 kJ/mol. This is consistent with near-chilling slowing that a single Arrhenius term does not capture, so priors should be built from 15-25 °C data only, or the model should restrict use to ≥15 °C.
- Above about 25-30 °C a monotone Arrhenius term is wrong for tomato. The ethylene peak declines above 25 °C, is almost absent by 35 °C, and colour shifts from lycopene to β-carotene. This only matters if any series exceeds 25 °C.

### Gaps
- No primary paper found with a fitted Ea or Q10 for **tomato ethylene production rate** across ≥3 temperatures. The 10/20 °C UC Davis pair could not be verified on the primary page (HTTP 403).
- Hertog et al. (2004) colour model (*Postharvest Biol. Technol.* 34:271-284, doi:10.1016/j.postharvbio.2004.05.014; 3 cultivars at 12, 15, 18 °C) and its dynamic-temperature follow-up (Nicolaï et al. 2007, *PBT* 43) almost certainly report a colour Ea, but I could not retrieve full text. The PDFs fetched were not text-extractable, and the project .venv has no pypdf.
- The Ea in the HortTechnology / ResearchGate mature-green Arrhenius study was not visible.
- No 'Ailsa Craig'-specific temperature-response data found.

---

## Q2. How does time to the climacteric peak (or colour change) scale with temperature (15, 20, 25 °C)?

### Takeaway
Time to colour stages is roughly halved from 15 to 25 °C and shortened by about 25-40% from 20 to 25 °C. Ciptaningtyas et al. (2022) cultivar means are onset 13 → 8 → 6 d and fully ripe 21 → 14 → 10 d at 15 → 20 → 25 °C. The UC Davis mature-green table gives 15 → 10 → 7 d to full red (unverified). Above about 25-30 °C the speed-up stops or reverses: 'Momotaro York' was slower at 30 °C than at 25 °C, taking 24 d to red. I found no clean multi-temperature dataset for days to the **ethylene** peak.

### Cited Findings
- Cultivar-mean onset of red at about 13, 8 and 6 d and fully ripe at 21, 14 and 10 d, at 15, 20 and 25 °C; 12 °C takes about 23 / 39 d; at 30 °C, about 6 / 14 d — [Ciptaningtyas et al. 2022, PMC9114344](https://pmc.ncbi.nlm.nih.gov/articles/PMC9114344/)
- Cultivar differences at 20 °C: days to breaker were 6 ('Miracle'), 6 ('Rei-getsu') and 12 ('Momotaro York'). Between-cultivar variation at a single temperature is as large as the 20→25 °C temperature effect — same source.
- Mature-green to full red: about 15 d at 15 °C, 10 d at 20 °C and 7 d at 25 °C (search summary of UC Davis/UCANR deck, unverified) — [UCANR](https://ucanr.edu/datastoreFiles/234-2818.pdf?)
- Ethylene peak 3-5 d after transfer to 20 °C for ethylene-treated mature-green 'Sunny' fruit (treatment temperature 20-40 °C) — [HortTechnology 2020](https://journals.ashs.org/view/journals/horttech/30/6/article-p773.xml)
- Ethylene peak around day 6 at 16 °C, and a higher peak at 25 °C — [J. Hortic. Res. 2015](https://artefacts-discovery.researcher.life/full_text/DA-2/2e/2e2f76b69c0f37ed904edb5c27e6fe39/full_text/8fd22c512e8612ba72a5626026b221ce.pdf)
- Peak ethylene production declines above 25 °C (significant decrease 25→30 °C; traces at 35 °C) — [Biggs et al. 1988](https://www.scilit.net/publications/728a0da62543ea6c273f4bfb7c1bede4)

### Inferences
- The observed 20→25 °C timing ratios (about 1.33 for onset, 1.40-1.43 for full red) are slightly below the 1.50 implied by Ea = 59. They support Ea_clim in roughly the 40-60 kJ/mol range, not 19.
- Peak *level* and peak *timing* behave differently. Timing speeds up with temperature up to about 25 °C, while peak magnitude rises up to about 25 °C and then falls. A single Arrhenius factor on the climacteric rate cannot represent the >25 °C peak decline.
- Because cultivar and maturity at harvest shift timing as much as 5 °C does, lab-level random effects on initial climacteric state or onset time are biologically justified.

### Gaps
- No paper found giving days to the **ethylene** climacteric peak at 15, 20 and 25 °C within one lab and cultivar.

---

## Q3. Do published tomato colour or ripening kinetic models (Tijskens, Schouten, Van Dijk, Thai, Hertog) give Ea values?

### Takeaway
Yes, in structure: the Wageningen and Leuven tomato colour models (Tijskens & Evelo; Schouten et al. 2002/2007; Hertog et al. 2004; Nicolaï et al. 2007) all use Arrhenius rate constants with a reference temperature, usually 20 °C. **I could not retrieve the fitted Ea numbers** because of paywalls and non-extractable PDFs. The only tomato kinetic Ea values I could confirm even at snippet level are for fresh-cut slices: lycopene formation at 92.4 ± 7.3 kJ/mol, and firmness at 87.5 and 94.8 kJ/mol.

### Cited Findings
- Tijskens & Evelo modelled tomato colour during storage with a logistic function corrected for biological age — [IIR Fridoc record](https://iifiir.org/en/fridoc/modelling-colour-of-tomatoes-during-postharvest-storage-101134)
- Tijskens' 2004 thesis states that Arrhenius' law is used throughout for temperature effects — [WUR edepot 121554](https://edepot.wur.nl/121554)
- Schouten, Huijben, Tijskens & van Kooten (2007), *Postharvest Biol. Technol.*, model truss-tomato colour and firmness as functions of biological age. Colour depends on precursor at harvest, colour at harvest and storage time — [WUR record](https://research.wur.nl/en/publications/modelling-quality-attributes-of-truss-tomatoes-linking-colour-and/)
- Hertog, Lammertyn, Desmet, Scheerlinck & Nicolaï (2004), *PBT* 34:271-284, doi:10.1016/j.postharvbio.2004.05.014. This is a probabilistic colour model with biological age as a random variable, using 3 cultivars at 12, 15 and 18 °C. Validation on 'Tradiro' at 18 °C gave R²adj = 0.96. Ea not retrieved — [Lirias](https://lirias.kuleuven.be/1090377); [record](https://data.zhenzhi.com/details/1/909252854)
- Nicolaï et al. (2007), *PBT* 43, extended Hertog et al. to dynamic temperatures with 'Tradiro' — [CAS catalogue record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........4cb6a6d8162093cdf958560b09c4cb7b)
- Sánchez-González, Schouten, Tijskens et al. (2016) built a chlorophyll/lycopene kinetic model around STAY-GREEN proteins, for ripening on and off the plant — [WUR record](https://research.wur.nl/en/publications/salinity-and-ripening-onoff-the-plant-effects-on-lycopene-synthes)
- Fresh-cut tomato: lycopene formation Ea = 92.4 ± 7.3 kJ/mol (snippet) — [WUR edepot 121699](https://edepot.wur.nl/121699); firmness Ea = 87.5 and 94.8 kJ/mol (snippet) — [ScienceDirect S0925521404001863](https://www.sciencedirect.com/science/article/abs/pii/S0925521404001863)
- A tomato colour/firmness Arrhenius model with k_ref at 20 °C exists in the core.ac.uk repository, but returned HTTP 403, so no value — [core.ac.uk 70671907](https://core.ac.uk/download/70671907.pdf)
- A 2026 review lists temperature-dependent kinetics (Arrhenius/Q10, thermal time) as one of five model families for tomato ripening. It is a good place to collect Ea values; full text not accessed — [Computers and Electronics in Agriculture review, ScienceDirect S0168169926001146](https://www.sciencedirect.com/science/article/abs/pii/S0168169926001146)
- Barreiro et al. report Arrhenius parameters for colour of tomato **paste** during thermal processing at 70-100 °C. This is not ripening and not transferable — [AGRIS](https://agris.fao.org/search/en/providers/122535/records/65df469a63b8185d9cabf949)
- Thai, Van Dijk: no relevant hit retrieved in this session.

### Inferences
- The lycopene and firmness Ea values of about 90 kJ/mol come from fresh-cut tissue. They describe colour and softening chemistry, not the climacteric clock, so they are a weak upper anchor for Ea_clim.
- The whole-fruit timing-derived values (about 50-55 kJ/mol) are the most relevant to Ea_clim, because they integrate climacteric onset and colour development in intact fruit, as the Gwanpua climacteric state does.

### Gaps
- Fitted Ea values from Hertog 2004, Schouten 2007, Nicolaï 2007 and Tijskens & Evelo were not retrieved. Library access to these PDFs would close the most important gap.
- Papers by Thai or Van Dijk on tomato colour Ea were not located.

---

## Q4. Turning these into priors (lognormal on Ea, meta-analytic pooling)

### Takeaway
Ea is positive and its cross-trait distribution is right-skewed, roughly lognormal (Dell et al. 2011). A lognormal prior on Ea is therefore standard and defensible. For tomato Ea_clim, the evidence above supports a prior centred near 50-55 kJ/mol with about 0.3 log-SD. That gives a 95% interval of roughly 30-100 kJ/mol, which includes 59 and the cultivar extremes. A random-effects pooling of log Ea across cultivar/endpoint series would formalise it.

### Cited Findings
- Across 1,072 thermal responses, rise activation energies have mean 0.66 ± 0.05 eV (about 64 kJ/mol) and **median 0.55 eV (about 53 kJ/mol)**, with marked right skew. Fall (above-optimum) energies average 1.15 ± 0.39 eV — Dell, Pawar & Savage (2011) *PNAS* 108:10591-10596, [doi:10.1073/pnas.1015178108](https://pmc.ncbi.nlm.nih.gov/articles/PMC3127911)
- Huey & Kingsolver's commentary describes the Ea distribution as approximately lognormal, with the median well below the mean — [PNAS commentary PDF](https://jgking.web.unc.edu/wp-content/uploads/sites/1829/2012/06/HueyKingsolver.PNAS_.2011.pdf)
- Sampling bias can push estimated Ea distributions toward higher mean, median, variance and skew. A generic prior should therefore not be too high or too narrow — Pawar et al. 2016, [PMC4629913](https://pmc.ncbi.nlm.nih.gov/articles/PMC4629913)

### Inferences (proposed prior construction; my reasoning, not from a source)
- **Lognormal prior on Ea_clim:** log Ea ~ Normal(ln 55, 0.30²), giving median 55 kJ/mol and 95% interval [exp(ln55 ± 1.96·0.30)] ≈ 31-99 kJ/mol. This covers the tomato colour/timing estimates (24-84), the ethylene two-point value (about 85), the Dell et al. median (53) and the avocado value (59). For a weakly informative version use σ = 0.5 (95% ≈ 21-147 kJ/mol).
- **Meta-analytic pooling:** treat each independent cultivar × lab series as y_i = ln Ea_i with within-study SE s_i (delta method: s_i ≈ SE(Ea_i)/Ea_i). Fit y_i ~ N(μ, s_i² + τ²) and use the **predictive** distribution for a new cultivar/lab, N(μ̂, SE(μ̂)² + τ̂²), as the prior, not the narrower N(μ̂, SE(μ̂)²). The three Ciptaningtyas cultivars share one lab, protocol and colour endpoint, so they should enter as one study with a cultivar sub-level, or with inflated SEs. Otherwise τ and μ's precision will be overstated.
- **Pick the endpoint that matches the model state.** Ea_clim drives climacteric progression, so breaker / colour-onset timing and ethylene-rise data are closer analogues than time to full red. Onset-based values are higher (about 55-84) than red-based values (about 24-53), so this choice matters.
- **Restrict to 15-25 °C,** or add a chilling term. Including 12 °C inflates Ea.
- If any series is >25 °C, a single Arrhenius term is mis-specified. The literature supports a peaked response (e.g., a Sharpe-Schoolfield or other high-temperature deactivation term; fall Ea is about 1.15 eV in Dell et al.), but that would add a pathway and should only be considered if data above 25 °C are actually in the set.
- **Ea_diff (19 kJ/mol):** I found no tomato-specific value. It is a transferred assumption; a weakly informative lognormal centred at 19 with σ ≈ 0.5 would encode that.

### Gaps
- No published meta-analysis of tomato ripening Ea exists that I could find; the pooling above would have to be done by the project.
- Within-study SEs for the Ciptaningtyas-derived Ea values come from 4-point regressions on cultivar means, not from the paper. They understate fruit-to-fruit variance.

---

## Q5. What statisticians recommend when a covariate is perfectly confounded with group (prior information, sensitivity analysis, design)

### Takeaway
When every lab contributes one temperature, the temperature coefficient and the lab effects are not separately identified from these data. In a Bayesian fit the posterior for Ea will not concentrate, however much data is added; it remains shaped by the prior (Gustafson). The recommended responses are: (1) state that Ea is prior-determined and use external information, such as the tomato colour/timing priors above; (2) put lab effects in a hierarchical (random-effects) structure, which partially pools them toward a mean and makes the split between Ea and lab depend on the lab-variance prior; (3) report sensitivity of conclusions across a grid of fixed Ea values and lab-SD priors; and (4) fix it with design, by adding any lab or dataset with ≥2 temperatures.

### Cited Findings
- In partially identified models, Bayesian credible sets tend to a non-degenerate set as n → ∞. The posterior's limiting shape within the identification region is set by the prior, not the data — Gustafson (2010) "Bayesian inference for partially identified models", *Int. J. Biostatistics* 6(2), [RePEc](https://econpapers.repec.org/RePEc:bpj:ijbist:v:6:y:2010:i:2:n:17); [UBC Tech. Report 264](https://www.stat.ubc.ca/technical-reports-archive/doc/264.pdf); [Gustafson, EJS 2012, credible intervals in partially identified models](https://projecteuclid.org/euclid.ejs/1351865119); [Gustafson, EJS 2014, "Is the shape of the posterior density useful?"](https://www.projecteuclid.org/euclid.ejs/1399646048)
- With multidimensional parameters, informative priors on some components can reduce or remove partial identification of others — [arXiv 2110.09954](https://arxiv.org/pdf/2110.09954v1)
- If group intercepts and a group-level predictor are both fixed effects, they are not identifiable ("many ways to sum two numbers to get the same group-level intercept"). A multilevel random-intercept version is estimable because partial pooling regularises the intercepts — [Bambi: Fixed, Random Effects and Mundlak Machines](https://bambinos.github.io/bambi/notebooks/fixed_random.html)
- Gelman recommends including group-level predictors in multilevel models, and including the group mean of a predictor as a level-2 predictor when it correlates with group effects (Mundlak-style) — [Gelman blog 2006](https://statmodeling.stat.columbia.edu/2006/04/28/fitting_multile_2/); [Gelman blog 2023, group-level predictors](https://statmodeling.stat.columbia.edu/2023/11/06/the-importance-of-group-level-predictors-in-multilevel-models/); Gelman & Hill radon example with a county-level uranium predictor — [Cambridge excerpt](https://assets.cambridge.org/97805216/86891/excerpt/9780521686891_excerpt.pdf)
- Omitting group membership when it causes both x and y biases the x-y slope (Simpson's paradox); hierarchical models with group terms are the remedy — [PyMC example](https://molab.marimo.io/github/pymc-devs/pymc-examples/blob/main/examples/causal_inference/GLM-simpsons-paradox.ipynb)
- A discussion of multilevel versus fixed-effect approaches for group-correlated predictors — [Political Analysis, Cambridge](https://cambridge.org/core/services/aop-cambridge-core/content/view/8101D49CFD3B129F5753FC878F416980/S1047198720000418a.pdf/understanding-choosing-and-unifying-multilevel-and-fixed-effect-approaches.pdf)

### Inferences (applied to this project; my reasoning)
- **The Ea_clim estimate in the current design is prior × lab-variance-prior, not data.** With one lab at 25 °C, that lab's random effect and the temperature effect are aliased. A hierarchical model only splits them by shrinking the 25 °C lab toward the lab mean, so the result depends on the lab-SD prior. Report Ea's prior-to-posterior contraction, e.g. posterior SD / prior SD. Contraction near 1 means "not learned".
- **Recommended analysis plan:**
  1. Fix Ea_clim from the external tomato prior (median about 55, log-SD 0.3), or let it vary under that prior with a half-normal lab-SD prior. Avoid tuning Ea to remove the 25/20 misfit.
  2. Run a sensitivity grid: Ea_clim ∈ {25, 40, 55, 59, 75} kJ/mol × lab-SD prior scale ∈ {small, medium, large}. Report whether the LOLO conclusions change. If they don't, the confound is harmless for the claims being made.
  3. Let the lab-level random effect sit on parameters a lab plausibly changes, such as initial climacteric state, harvest maturity or measurement scale, not on Ea.
  4. Treat any within-lab multi-temperature tomato dataset as the decisive design fix, ethylene preferred and colour timing acceptable as a secondary likelihood term. Ciptaningtyas et al. 2022 is within-lab colour timing at 5 temperatures. One lab with two temperatures identifies Ea within that lab and breaks the alias.
- Under the literature prior, a 25 °C over-prediction plus a 20 °C under-prediction is more consistent with a lab offset than with Ea being too high. Even Ea = 40 changes the 25/20 rate ratio by only about 12% relative to Ea = 59 (1.32 vs 1.50).

### Gaps
- I found no statistics paper written specifically for mechanistic ODE models with a temperature term perfectly aliased with lab. The guidance above is adapted from the partial-identification and multilevel-modelling literature.
