# Tomato temperature kinetics: published Ea / Q10 for ethylene, respiration, colour, softening, and ripening at 12-15 C

Compiled 2026-12-13 by a research subagent (Claude). Excluded on purpose: Nguyen, Nakano & Maezawa 2006; Win Win Myint & Motonaga 2001; ISHS Acta Hort 1311_11 and Scientific Reports 2022 (PMC9114344, DOI 10.1038/s41598-022-12219-z, "Modeling the metachronous ripening pattern of mature green tomato as affected by cultivar and storage temperature"). These are cited by metadata only and their content was not used. No Momotaro ethylene time-series papers were used.

Evidence levels used below:
- **[full text]**: read directly from the paper.
- **[abstract]**: read from an abstract or catalogue record.
- **[snippet]**: comes only from a search-engine summary. The number has not been checked in the paper and needs checking before it is cited in the abstract.

Every DOI below was resolved through the Crossref API on 2026-12-13, unless marked "DOI not verified". Most Elsevier full texts (ScienceDirect, WUR portal, ResearchGate, SciRP) returned 403 errors or hung, so many numeric values could not be retrieved. These are listed under Gaps.

## Q1. Is there a published activation energy or Q10 for tomato ethylene production or time to climacteric onset?

### Takeaway
The strong claim, "no published Ea for tomato ethylene production exists", is probably **not safe**. A secondary source reports that tomato ethylene production rates measured at 8, 13 and 18 C (Sanders & de Wild 2003) were used to estimate an activation energy for tomato ethylene production. Handbook rates at 10 and 20 C also give an implied Q10 of about 3.4. I found **no** published Ea or Q10 for the *timing of climacteric onset (take-off)* in tomato, and none estimated with a confidence or credible interval. A narrower claim is defensible: "to our knowledge, no interval-estimated Ea for the onset of climacteric ethylene in tomato has been published". It still needs the checks listed under Gaps.

### Cited Findings
- Sanders & de Wild (2003), Postharvest Biol. Technol. 30:143-151, DOI 10.1016/S0925-5214(03)00102-9. Tomato fruit were stored across a wide range of O2 partial pressures at **8, 13 and 18 C**. Ethylene production was modelled against O2 with Michaelis-Menten kinetics plus a cooperativity-like term. The model was also applied to pear. **[abstract]** — [AGRIS record](https://agris.fao.org/search/en/records/65df159a0f3e94b9e5d4d21c); [IIR record](https://iifiir.org/en/fridoc/the-relation-between-in-vivo-ethylene-production-and-oxygen-partial-122322)
- A secondary source says: "The maximum rate of ethylene production at three different temperatures was reported by Sanders and de Wild (2003), which was used to estimate the activation energy for ethylene production in tomatoes." The numeric value was not shown. The snippet came up alongside a 2023 *Advances in Chemical Engineering and Science* paper on tomato thermodynamic parameters (DOI 10.4236/aces.2023.132012) and a ResearchGate-listed paper, "Ethylene dynamics in fresh produce packaging: a comprehensive modelling approach". I could not confirm which of the two contains the sentence, because both sites refused access. **[snippet]** — [ACES 2023 (DOI link)](https://doi.org/10.4236/aces.2023.132012); [ResearchGate listing](https://www.researchgate.net/publication/392927918_Ethylene_dynamics_in_fresh_produce_packaging_a_comprehensive_modelling_approach)
- The UC Davis Postharvest Center tomato fact sheet gives typical ethylene production of about **1.2-1.5 uL/kg/h at 10 C** and **4.3-4.9 uL/kg/h at 20 C**. **[snippet]**; the page returned 403 when fetched — [UC Davis tomato fact sheet](https://postharvest.ucdavis.edu/produce-facts-sheets/tomato)
- Van de Poel et al. (2014), New Phytol. 202:952-963, DOI 10.1111/nph.12685, built a transcriptomics-based kinetic model of tomato ethylene biosynthesis over development and ripening. The available records do not show temperature as a model variable. **[abstract/catalogue]** — [Zendy record](https://zendy.io/title/10.1111/nph.12685)
- Nguyen, Tran, Mata & Van de Poel (2025), J. Exp. Bot. 76:6453-6471, DOI 10.1093/jxb/eraf055 (preprint DOI 10.1101/2024.08.26.607967), modelled ethylene biosynthesis and signalling on- and off-vine. It was calibrated on **summer- and winter-grown** fruit. Some parameters took distinct values by season, but the abstract reports no temperature Arrhenius term. **[abstract via Semantic Scholar API]** — [bioRxiv preprint](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf)
- Ethylene production by mature-green tomatoes was inhibited after 48-72 h at 40 C but stimulated at 25-35 C. A single Arrhenius law therefore fails at high temperature. **[snippet]** — [HortTechnology 30(6):773 (2020)](https://journals.ashs.org/view/journals/horttech/30/6/article-p773.xml)
- A study of the biochemical basis of high-temperature inhibition of tomato ethylene biosynthesis treats heat inactivation kinetically. No values were retrieved. **[snippet]** — [ResearchGate record](https://www.researchgate.net/publication/229866136_Biochemical_basis_of_high_temperature_inhibition_of_ethylene_biosynthesis_in_ripening_tomato_fruit)

### Inferences
- A two-point Arrhenius estimate from the UC Davis handbook rates is my own calculation, not a published value. With Ea = R ln(r20/r10) / (1/283.15 - 1/293.15), the midpoints give **about 85 kJ/mol (Q10 about 3.4)**. The extreme ratio pairings give **about 73-97 kJ/mol (Q10 2.9-4.1)**. These are steady production rates. They are not the onset (take-off) timing, so they are not directly comparable with an onset Ea.
- Packaging and headspace models commonly put an Arrhenius term on fruit ethylene production. Tomato-specific Ea values may therefore sit in packaging papers that are not indexed as "ripening" studies. A reviewer could cite one against an unqualified "no published Ea" claim.
- The defensible novelty is narrower: (a) an Ea for **time to climacteric onset** rather than for the steady production rate; (b) estimated **with an interval**; (c) from a mechanistic, Gwanpua-type model transferred to tomato. I found no source that does (a) through (c).

### Gaps
- I could not get the actual Ea value for tomato ethylene production derived from Sanders & de Wild (2003), or confirm which paper derives it. Both the SciRP and ResearchGate pages refused access. **Before the abstract makes any novelty claim, someone should open both papers (and Sanders & de Wild 2003 Table/Fig. on the 8/13/18 C maxima) and record the value.**
- I did not find whether Thai, Shewfelt & Garner (1990) or Tijskens & Evelo (1994) report a temperature coefficient for the *start* of colour change (lag or biological age). That would be the closest published analogue to an onset Ea (see Q2).
- I did not search packaging-model papers systematically for a tomato ethylene Ea (for example Fonseca, Oliveira & Brecht 2002 review, DOI 10.1016/S0260-8774(01)00106-6, covers respiration rather than ethylene).

## Q2. Ea values for tomato colour change and softening, and for respiration

### Takeaway
Tomato colour and firmness have been modelled with Arrhenius kinetics for decades, mostly by the Tijskens/Wageningen group. The few numbers I could retrieve are about **87-95 kJ/mol for firmness and lycopene in fresh-cut tomato**, and **121-200 kJ/mol** in one treated-fruit study. The classic whole-fruit colour papers (Tijskens & Evelo 1994; Thai et al. 1990; Hertog et al. 2004; Schouten et al. 2007) are confirmed to exist and to model temperature dependence, but their Ea values could not be retrieved. For respiration, generic produce Q10 values are about 2-2.5 between 10 and 20 C. I found no tomato-specific whole-fruit Ea in kJ/mol.

### Cited Findings
**Colour**
- Tijskens & Evelo (1994), "Modelling colour of tomatoes during postharvest storage", Postharvest Biol. Technol. 4:85-98, DOI 10.1016/0925-5214(94)90010-8. Colour was studied at optimal and suboptimal temperatures and at several harvest maturities. The model is a logistic (sigmoid) function with a correction for the fruit's actual biological age. The abstract gives no Ea. **[abstract]** — [IIR record](https://iifiir.org/en/fridoc/modelling-colour-of-tomatoes-during-postharvest-storage-101134)
- Thai, Shewfelt & Garner (1990), "Tomato color changes under constant and variable storage temperatures: empirical models", Trans. ASAE 33:607-614, DOI 10.13031/2013.31374. Crossref misspells the third author as "Gamer". These are empirical temperature models of colour; no values were retrieved. **[Crossref metadata only]**
- Hertog, Lammertyn, Desmet, Scheerlinck & Nicolai (2004), "The impact of biological variation on postharvest behaviour of tomato fruit", Postharvest Biol. Technol. 34:271-284 (DOI not verified). Three cultivars ('Quest', 'Style', 'Tradiro') were stored at **12, 15 and 18 C**. Kinetic colour models over time and temperature were combined with biological age as a random variable. **[abstract snippet]** — [KU Leuven Lirias](https://lirias.kuleuven.be/1090377)
- Schouten, Huijben, Tijskens & van Kooten (2007), "Modelling quality attributes of truss tomatoes: linking colour and firmness maturity", Postharvest Biol. Technol. 45:298-306, DOI 10.1016/j.postharvbio.2007.03.011. **[Crossref metadata only]**
- Lana, Tijskens & van Kooten (2006), "Modelling RGB colour aspects and translucency of fresh-cut tomatoes", Postharvest Biol. Technol. 40:15-25, DOI 10.1016/j.postharvbio.2005.12.016. **[Crossref metadata only]**
- Lycopene formation in fresh-cut tomatoes: "estimated activation energy for the lycopene formation (92.4 ± 7.3 kJ/mol)", described as highly temperature-dependent. Source: Lana, van Kooten, Dekker & Suurs (2005), Acta Hortic. 682:1871-1878, DOI 10.17660/ActaHortic.2005.682.251. **[snippet]** — [WUR research portal](https://research.wur.nl/en/publications/effects-of-cutting-and-maturity-on-lycopene-concentration-of-fres/)
- Pinheiro et al. fit tomato a*, hue angle and firmness at 2-20 C with an Arrhenius-type rate (Tref = 20 C). Values not retrieved. **[snippet]** — [CORE PDF](https://core.ac.uk/download/70671907.pdf)

**Softening**
- Lana, Tijskens & van Kooten (2005), "Effects of storage temperature and fruit ripening on firmness of fresh cut tomatoes", Postharvest Biol. Technol. 35:87-95, DOI 10.1016/j.postharvbio.2004.07.001. The snippet reports energies of activation of **87.5 and 94.8** (units cut off, presumably kJ/mol). The same snippet shows a reference rate in "J/mol/K", which suggests garbling. Treat as unverified. **[snippet]** — [WUR research portal](https://research.wur.nl/en/publications/effects-of-storage-temperature-and-fruit-ripening-on-firmness-of-)
- Van Dijk, Boeriu, Stolle-Smits & Tijskens (2006), J. Food Eng. 77:585-593, DOI 10.1016/j.jfoodeng.2005.07.017. 'Tradiro' was harvested at two maturities and stored at four temperatures, the lowest one chilling-injurious, for up to 4 weeks. Polygalacturonase, PME and beta-galactosidase were modelled kinetically, with **autocatalytic PG production** and PG fixed activity depending on harvest maturity. The abstract gives no Ea. **[abstract]** — [AGRIS record](https://agris.fao.org/search/en/records/65df3a6d6eef00c2cea24bd0). Companion paper 1 (firmness and moisture loss): J. Food Eng. 77:575-584, DOI 10.1016/j.jfoodeng.2005.07.029.
- Schouten, Natalini, Tijskens & Woltering (2010), "Modelling the firmness behaviour of cut tomatoes", Postharvest Biol. Technol. 57:44-51, DOI 10.1016/j.postharvbio.2010.02.001. Wound-induced firmness decay happened within 12 h; the model's variance accounted for averaged 89%. **[snippet]** — [AGRIS record](https://agris.fao.org/search/es/records/65df857c6eef00c2cea2fc34)
- Artés, Sánchez & Tijskens (1998), LWT 31:427-431, DOI 10.1006/fstl.1997.0321. Intermittent warming (best result: three cycles of 6 d at 9 C plus 1 d at 20 C) improved colour and ripening compared with continuous 6 or 9 C. One snippet says the temperature effect was described by the Arrhenius law; this is unconfirmed. **[snippet]** — [IIR record](https://iifiir.org/en/fridoc/quality-and-shelf-life-of-tomatoes-improved-by-intermittent-warming-113098)

**Respiration**
- Generic produce respiration Q10: **2.5-4.0 (0-10 C), 2.0-2.5 (10-20 C), 1.5-2.0 (20-30 C)**. Chilling-sensitive crops such as tomato have much higher Q10 at low temperatures. **[lecture notes]** — [UF/IFAS HOS 5085C lecture](https://irrec.ifas.ufl.edu/postharvest/HOS_5085C/2022_lectures/08%20Respiration%20-%20Internal%20&%20Environmental%20Factors/08-Respiration-Internal%20&%20Environmental%20Factors.pdf)
- Isolated mitochondria from chilling-sensitive tissues, including tomato fruit, gave a linear Arrhenius plot from 25 C down to about 9-12 C, with Q10 of **1.3-1.6** and a break below that range. These are organelle values, not whole fruit. **[snippet]** — [PMC396419](https://pmc.ncbi.nlm.nih.gov/articles/PMC396419)
- Nei, Uchino, Sakai & Tanaka (2005), Postharvest Biol. Technol. 37:277-285, DOI 10.1016/j.postharvbio.2005.05.001. The apparent Ea of respiration is linear on an Arrhenius plot up to a high temperature, then decreases. **[snippet]** — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0925521405001031)

### Inferences
- Where tomato quality-process Ea values are available, they cluster at about 90 kJ/mol (fresh-cut firmness and lycopene). That is above the avocado climacteric Ea of 59 kJ/mol and below the avocado enzyme-synthesis Ea of 136-275 kJ/mol (Q4). A new tomato onset estimate in roughly the 50-100 kJ/mol range would be biologically ordinary. A value far outside it would need explaining.
- Several tomato colour models, including Tijskens & Evelo 1994 and Hertog et al. 2004, put temperature and maturity effects into a **biological age / lag shift**. That is conceptually close to a temperature- and maturity-dependent take-off time, and it is the prior art the novelty statement must distinguish itself from.

### Gaps
- No Ea numbers were retrieved for Tijskens & Evelo 1994, Thai et al. 1990, Hertog et al. 2004, Schouten et al. 2007, Van Dijk et al. 2006, or Pinheiro et al. The Elsevier and ASABE full texts were inaccessible.
- No tomato whole-fruit respiration Ea in kJ/mol was found. (Values exist in MAP literature such as the Fonseca et al. 2002 review, DOI 10.1016/S0260-8774(01)00106-6, but were not retrieved.)

## Q3. Ripening of mature-green or breaker tomato at 12-15 C, and how harvest maturity changes the response

### Takeaway
Extension and handbook sources agree on four points. About 12.5-13 C is the lower edge of normal ripening. Mature-green fruit at 12.5 C still ripens fully but takes about 2.5 times longer than at 25 C. Below about 13 C (and especially below 10 C), green fruit increasingly fails to ripen or ripens abnormally. Greener (less mature) fruit is more sensitive, and immature-green fruit may never ripen. This supports a take-off threshold that depends on both maturity and temperature. The quantitative primary sources for that threshold were not retrieved here; most are in the excluded set or behind paywalls.

### Cited Findings
- Mature-green fruit took about **18 days to full red at 12.5 C versus 7 days at 25 C**, and ripens normally at 13-21 C (55-70 F). **[snippet]** — [UC Davis Postharvest "Maturity and Quality"](https://postharvest.ucdavis.edu/node/8181)
- Chilling injury symptoms include failure to ripen and develop full colour and flavour, blotchy colour, premature softening, pitting, seed browning and decay. Chilling injury is cumulative and may begin in the field before harvest. **[snippet]** — [UC Davis tomato fact sheet](https://postharvest.ucdavis.edu/produce-facts-sheets/tomato)
- USDA Agriculture Handbook 66 (tomato chapter): storage **below 13 C retards ripening and can cause chilling injury, particularly in mature-green fruit**. Fruit harvested at mature green (M-3/M-4) ripens to high quality if handled properly. **[snippet]** — [USDA HB66 tomato (archived)](https://webarchive.library.unt.edu/eot2008/20090305020046/http:/www.ba.ars.usda.gov/hb66/138tomato.pdf)
- A Wageningen thesis gives the chilling-injury threshold as **below 12 C**. **[snippet]** — [WUR eDepot 556492](https://edepot.wur.nl/556492)
- "The more green the fruit, the more sensitive it is to chilling injury". Fruit that is still immature green will never ripen. **[snippet]** — [Purdue Yard and Garden](https://www.purdue.edu/hla/sites/yardandgarden/tomatoes-not-ripening/)
- In one chilling study, fruit rewarmed after 2.5 C storage failed to ripen normally, and **12.5 C served as the non-chilling cold control**. **[snippet]** — [Scientific Reports 2019, s41598-019-38877-0](https://link.springer.com/10.1038/s41598-019-38877-0)
- Van Dijk et al. (2006): with two harvest maturities and four temperatures (the lowest chilling-injurious), harvest maturity shifted polygalacturonase fixed activity. That is mechanistic evidence that maturity sets the starting state of the softening enzyme system. **[abstract]** — [AGRIS record](https://agris.fao.org/search/en/records/65df3a6d6eef00c2cea24bd0)
- Hertog et al. (2004) ran 12, 15 and 18 C with biological age as a random variable. Maturity at harvest is the main source of biological variance in tomato colour development. A related Acta Hort paper by Tijskens, Konopacki & Simcic (2003) traces this variance to maturity at harvest. **[snippet]** — [Lirias](https://lirias.kuleuven.be/1090377); [ISHS 600_100](https://www.ishs.org/ishs-article/600_100)
- Intermittent warming of fruit held at 6 or 9 C improves colour and ripening compared with continuous cold. Low-temperature arrest is therefore partly reversible depending on dose. **[snippet]** — [IIR record for Artés et al. 1998](https://iifiir.org/en/fridoc/quality-and-shelf-life-of-tomatoes-improved-by-intermittent-warming-113098)

### Inferences
- 12-15 C sits right at the boundary between "slow but complete" and "delayed, incomplete or abnormal" ripening. The boundary moves with harvest maturity (greener fruit is more sensitive). A model whose take-off (climacteric onset) fails or is greatly delayed near 12-13 C for less mature fruit, but not for breaker fruit, is consistent with the qualitative literature.
- A pure Arrhenius onset model, with a single Ea and no threshold, will probably underpredict delays near 12-13 C. A threshold or chilling term is defensible as a "tomato-specific input" under the project's rules. It should be labelled a modelling choice and not presented as a discovered mechanism.

### Gaps
- The quantitative day-to-breaker and day-to-red data across 12-30 C by maturity (for example the 2022 Scientific Reports paper) are in the sealed or metadata-only set and were deliberately not used.
- The UC Davis and USDA numbers are snippet-level, because both pages returned 403 or empty content on direct fetch. Verify them before citing.

## Q4. Activation energies of ethylene-related processes in other climacteric fruit (comparison values)

### Takeaway
Gwanpua, Qian & East (2018) is the only comparison source here with fully verified numbers. 'Hass' avocado Ea for the climacteric transition is **59 ± 7.8 kJ/mol**, with Tref = 283 K. The ethylene biosynthesis Ea was fixed at 0, so all temperature dependence of ethylene goes through climacteric progression. Enzyme-synthesis Ea values are much larger (136 and 275 kJ/mol). Banana and apple Arrhenius studies exist, but their numbers were not retrieved.

### Cited Findings
- Gwanpua, Qian & East (2018), "Modelling ethylene regulated changes in 'Hass' avocado quality", Postharvest Biol. Technol. 136:12-22, DOI 10.1016/j.postharvbio.2017.10.002. Calibrated at 5, 10 and 20 C in air or 1 or 10 uL/L ethylene. Table 2 (mean ± SD of estimate) **[full text, local copy `papers/ethylene_modeling/Gwanpua_2018_Hass_Ethylene_Model.pdf`; cross-checked against the project's extracted text `model/Hass Avocado ML/direct_ml/multi_approach_augmentation/data/Gwanpua_2018_Hass_Ethylene_Model.txt` lines 759-761]**:
  - Ea_clim (climacteric transition) = **59 000 ± 7 800 J/mol**
  - Ea_Esoft (softening-enzyme synthesis) = **136 000 ± 11 000 J/mol**
  - Ea_EHue (pigment-enzyme synthesis) = **275 000 ± 16 900 J/mol**
  - Ea_diff = 19 000 ± 10 000 J/mol. This value comes from aligning the garbled PDF table, so check it.
  - Ea_C2H4, Ea_F and Ea_Hue were fixed at 0. Tref = 283 K, R = 8.314 J/mol/K.
  - The authors interpret the large pigment-enzyme Ea as skin colour being "rather more dependent on temperature", and say ethylene "appears to be significantly suppressed at low temperatures".
  — [DOI](https://doi.org/10.1016/j.postharvbio.2017.10.002); [catalogue record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........22cf99b3a583f2d12a4558f2d4428872)
- Banana: Chen & Ramaswamy (2002), "Color and texture change kinetics in ripening bananas", LWT 35:415-419, DOI 10.1006/fstl.2001.0875, at 10, 16, 22 and 28 C. The Arrhenius equation adequately described the temperature dependence of colour (L, a, b, Delta E) and puncture-force rate constants. Ea and k at Tref = 15 C were reported, but the numbers were not retrieved. **[abstract snippet]** — [Zhenzhi record](https://data.zhenzhi.com/details/1/905454428). Follow-up: Nannyonga et al. (2016), J. Food Eng. 190:205-210, DOI 10.1016/j.jfoodeng.2016.06.006 (16, 23, 30 C) — [Birmingham repository PDF](https://research.birmingham.ac.uk/files/29555143/Nannyonga_et_al_Mathematical_modelling_Journal_of_Food_Engineering_2016.pdf)
- Apple: Gwanpua, Coronado, Hertog & Nicolai (2013), "Modeling the effect of ethylene on rate of firmness breakdown and loss of background color of 'Jonagold' apple", Acta Hortic. 1012:917-924, DOI 10.17660/ActaHortic.2013.1012.123. This is the apple precursor of the avocado model; Ea values not retrieved. **[Crossref metadata only]**
- Peach: the ETHY model accounts for temperature and internal O2/CO2 effects on ethylene production. **[snippet]** — [search summary pointing to ETHY peach model; primary record not opened]

### Inferences
- For a tomato onset Ea estimated with the same Gwanpua structure, the directly comparable reference is the avocado Ea_clim of 59 ± 7.8 kJ/mol, an SD from the OptiPa fit and not a CI. The handbook-derived steady ethylene-rate Ea of about 85 kJ/mol (Q1, my own calculation) is a second, looser reference. A tomato onset Ea of roughly 40-100 kJ/mol would match both. The comparison should note the differences: avocado Tref is 283 K and the fit used 5-20 C, while a tomato fit at 12-25 C would use a different range.
- The avocado model sets the ethylene-synthesis Ea to 0 and puts all temperature dependence into climacteric progression. A tomato estimate of "Ea for climacteric onset" is the structural analogue of Ea_clim, and is therefore the cleanest like-for-like comparison.

### Gaps
- Numeric Ea values for banana (Chen & Ramaswamy 2002) and apple (Gwanpua et al. 2013; Johnston et al. 2009) were not retrieved, because the full texts were inaccessible.
- Ea_diff alignment in the PDF table should be rechecked by eye against the local PDF.
