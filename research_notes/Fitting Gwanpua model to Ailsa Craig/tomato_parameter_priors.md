# Tomato-specific priors and bounds for a Gwanpua-type ethylene ripening model

Scope: physically grounded tomato values to replace avocado values in
df/dt = k_clim*C/(K_m,clim + C)*f*(1-f); dC/dt = V_max*df/dt - k_diff*(C - C_out);
phi = k_diff*C*1e9/(86400*rho) nmol/kg/s; Arrhenius, T_ref = 283 K.
Avocado (Gwanpua et al. 2018, Postharvest Biol Technol 136:12-22): V_max 0.49 mol m-3 d-1, k_diff 1.36 d-1,
k_clim 0.35 d-1, K_m,clim 0.016 mol m-3, f_clim,0 0.24, Ea_diff 19 kJ/mol, Ea_clim 59 kJ/mol, rho 956 kg m-3.

Verification level used below:
- **[verified-abstract]**: number read on the publisher/PMC abstract page.
- **[snippet]**: number seen only in a search-engine summary of the page; full text not opened. Treat as provisional.
- **[calc]**: my arithmetic from cited numbers (assumptions stated).
- **[unverified]**: from general knowledge, no source opened in this session. Do not use as a cited value.

Several key full texts (Burg & Burg 1962, Cameron & Yang 1982 full PDF, UC Davis tomato fact sheet, Xiao et al.
tomato diffusivity paper, bioRxiv 2024 tomato kinetic model) were blocked (403/429/CAPTCHA/scanned PDF). Those
numbers are flagged below.

---

## Q1. Tomato fruit density (whole fruit) and intercellular gas volume fraction

### Takeaway
Measured whole-tomato density clusters near water, about 930-1070 kg m-3 (cherry tomato one report ~1111 kg m-3).
The current code value rho = 1194.1 kg m-3 is above every measured value found and is not plausible; use about
1000 kg m-3 (bounds roughly 930-1110). No numeric intercellular gas fraction for whole tomato was found.

### Cited Findings
- Two processing cultivars (Alida F1, H2274): fruit density 1025.45-1069.74 kg m-3; bulk density 550-563 kg m-3 [snippet] — [Color and physical properties of two common tomato cultivars (ResearchGate)](https://www.researchgate.net/publication/265944331_Color_and_physical_properties_of_two_common_tomato_Lycopersicon_esculentum_Mill_cultivars)
- A cultivar comparison in the same search result set listed fruit density 929 (Jerseymac) to 946 (Summerred) kg m-3 (unit printed as "kg/cm3", evidently a typo) [snippet; exact source page not pinned] — [ResearchGate 265944331](https://www.researchgate.net/publication/265944331_Color_and_physical_properties_of_two_common_tomato_Lycopersicon_esculentum_Mill_cultivars)
- Water-displacement measurement of cv. Jasmin 775: mean density 0.993 +/- 0.001 g cm-3; "density of tomato fruits approaches the density of water" [snippet] — [Determination of physical and mechanical properties of tomatoes (ResearchGate)](https://www.researchgate.net/publication/371069848_Determination_of_physical_and_Mechanical_Properties_of_tomatoes)
- Wageningen product-data report gives tomato density ~1005 kg m-3, bulk ~560 kg m-3 [snippet; the PDF is a scanned image and could not be read directly] — [Product data of tomatoes, Mededeling nr. 40 (WUR eDepot)](https://edepot.wur.nl/444068)
- Greenhouse cherry tomato cv. Forme: fruit density 1111.43 kg m-3 at 69.37% moisture, bulk 598.9 kg m-3 (units in source reported as inconsistent) [snippet] — [Physico-mechanical properties of cherry tomatoes cv. Forme (ResearchGate)](https://www.researchgate.net/publication/286291484_Some_physico-mechanical_and_chemical_properties_of_cherry_tomatoes_Lycopersicon_esculentum_cv_Forme_grown_under_greenhouse_conditions)
- Specific gravity of tomato rises during ripening, linked to reduced intercellular space in pericarp parenchyma [snippet] — [search result set: archive.org CAT10665622](https://www.archive.org/download/CAT10665622/CAT10665622.pdf)
- Method papers exist for intercellular space: Baumann & Henze buoyancy method for absolute and relative intercellular space volume (RISV) [snippet; no tomato value in abstract] — [ISHS Acta Hort 138_11](https://ishs.org/ishs-article/138_11/); Calbo & Nery 1995 gas-volume method used on tomato [snippet] — [Scielo PAB](https://scielo.br/j/pab/a/cJGwRSjwxRFQtq5BWfys7Wk/?lang=en)
- Pore-scale (X-ray micro-CT) work: effective O2/CO2/ethylene diffusivity simulated for five tomato tissue types; inner mesocarp diffusivity rose with porosity during ripening [snippet; full PDF unreadable] — [Xiao, Verboven, Salagovic, Nicolai, KU Leuven Lirias](https://lirias.kuleuven.be/retrieve/712988); related New Phytologist 232:2043-2056 (2021) reports mesocarp/septa have smaller, less connected pores than placenta/columella [snippet] — [ResearchPortal.be](https://researchportal.be/en/node/8212649)

### Inferences
- rho = 1194.1 kg m-3 exceeds every measured whole-tomato value found (929-1111). Recommended prior: 1000 kg m-3; plausible
  bounds 930-1110. rho only rescales phi (phi proportional to 1/rho), so with rho fitted-free other parameters absorb
  it; the value matters mainly for interpreting C in mol m-3. [calc/inference]
- Switching rho 1194.1 -> 1000 lowers the conversion denominator by 16%: for the same observed phi, model C (and thus
  K_m,clim, V_max in mol m-3 terms) scale down by 1000/1194.1 = 0.84. [calc]
- Tomato is a low-porosity fruit compared with apple; gas exchange is limited mostly at the stem scar (see Q2), so
  intercellular volume enters mainly as a capacity term, not the main resistance. [inference]

### Gaps
- No numeric whole-fruit intercellular gas volume fraction for tomato was retrieved (Calbo & Nery 1995; Xiao et al.
  2021 likely contain it; full text not accessible). Any value such as "a few %" would be [unverified].
- No density measurement specific to Ailsa Craig found.

---

## Q2. Internal ethylene concentration and an empirical k_diff (diffusion resistance)

### Takeaway
Cameron & Yang (1982) measured tomato (cv. Ace) whole-fruit gas-diffusion resistance ~7,800 s cm-1, with >97% of
exchange through the stem scar (scar 300 s cm-1 vs skin 280,000 s cm-1). Converting with fruit geometry gives a
physical efflux rate constant of order 10-25 d-1, roughly an order of magnitude larger than avocado k_diff 1.36 d-1.
Reliable stage-by-stage tomato internal ethylene numbers were not retrieved.

### Cited Findings
- Tomato cv. 'Ace': >97% of gas exchange via stem scar; resistances skin 280,000 s cm-1, stem scar 300 s cm-1, intact
  fruit ~7,800 s cm-1; measured by efflux of preloaded ethane as tracer [verified-abstract] — Cameron AC, Yang SF
  (1982) Plant Physiol 70:21-23, [doi:10.1104/pp.70.1.21](https://doi.org/10.1104/pp.70.1.21), [PMC1067078](https://pmc.ncbi.nlm.nih.gov/articles/PMC1067078)
- Internal ethylene in attached 45-75% mature fruits of rin and a normal line were similar; onset of ripening in normal
  tomato is "not controlled by endogenous ethylene" though increased production is integral to ripening [snippet] —
  McGlasson, Dostal, Tigchelaar (1975) Plant Physiol, [PMC541587](https://pmc.ncbi.nlm.nih.gov/articles/PMC541587)
- A rise in endogenous ethylene shortly precedes the respiratory climacteric in tomato [snippet] — [MSU thesis (d.lib.msu.edu/etd/42930)](https://d.lib.msu.edu/etd/42930/OBJ/download)
- A Russian patent reports GC-measured internal ethylene ~6 ppm in early low-ethylene fruit and ~24-36 ppm as fruit
  colors; sampling basis unclear [snippet; patent, not peer reviewed] — [RU2538717C2](https://patents.google.com/patent/RU2538717C2/en)
- Ethylene production peaks at breaker in attached fruit measured by GC-MS (production, not internal concentration)
  [snippet] — [Plant J. technical advance, doi:10.1111/tpj.13545](https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/tpj.13545)

### Inferences (worked conversion to k_diff) [calc]
Assumptions: Fick flux J = A (C_int - C_out)/R with C as gas-phase concentration; Cameron-Yang R (ethane) applies to
ethylene; R is per unit whole-fruit surface; sphere, rho = 1000 kg m-3. Then for model C expressed per fruit volume
as gas-phase-equivalent concentration, k_diff = A/(V R) = 3/(r R).
- R = 7,800 s cm-1 = 7.8e5 s m-1.
- 100 g tomato (r = 2.88 cm): k_diff = 104 m-1 / 7.8e5 = 1.33e-4 s-1 = about 11.5 d-1.
- 15 g cherry tomato (r = 1.53 cm): k_diff = 196 / 7.8e5 = 2.5e-4 s-1 = about 22 d-1 (if R per area is size-independent,
  which is doubtful because the stem scar dominates).
- Cross-check: 100 g fruit producing 5 uL kg-1 h-1 would hold about 10 uL L-1 internal ethylene at steady state, the
  same order as the patent's 6-36 ppm. So ratio internal/production of ~1-2 (uL L-1)/(uL kg-1 h-1) is the empirical
  tomato range implied.
- Unit translation: 1 uL ethylene at 25 C, 1 atm = 40.9 nmol (ideal gas). So 29 uL kg-1 h-1 (measured cherry peak)
  = 0.33 nmol kg-1 s-1 = 0.0285 mol m-3 d-1 at rho = 1000. With avocado k_diff 1.36 d-1, steady C = 0.021 mol m-3,
  i.e. ~510 uL L-1 gas-phase equivalent; with k_diff ~ 20 d-1, C = 1.4e-3 mol m-3 = ~35 uL L-1, closer to the
  internal levels above.
- The Gwanpua C balance has no gas-volume/solubility capacity factor. Physically the relaxation rate of C is
  A/(V R cap), cap = eps + (1-eps)*S (S = ethylene water/gas partition, about 0.1 [unverified]). So the "efflux"
  k_diff (10-25 d-1) and the "relaxation" rate (larger, perhaps 5-10x) differ; the model conflates them. Treat
  k_diff as an effective parameter; suggested prior 5-30 d-1 at 20-25 C if C is meant to be physical internal
  ethylene, or keep avocado-like values if C is only a latent scale (then K_m,clim must scale with it).
- Because phi = k_diff*C is observed, C's absolute level is set by k_diff. k_diff and K_m,clim/V_max are therefore
  coupled; fixing k_diff from physics (above) anchors C to a physically meaningful uL L-1 scale.

### Gaps
- Original internal-ethylene tables (Burg & Burg 1962; Lyons & Pratt 1964; Workman & Pratt) could not be opened.
- Cameron & Yang full text (fruit size, whether R normalizes by gas volume) not read; the per-area interpretation is an
  assumption.
- No Ailsa Craig or cherry-tomato resistance measurement found.

---

## Q3. Peak ethylene production rates and timing at 20-25 C

### Takeaway
Tomato is a moderate ethylene producer: UC Davis lists 4.3-4.9 uL kg-1 h-1 at 20 C for ripening tomatoes; breaker
fruit on the plant ~3 nL g-1 h-1. The measured cherry series here (peak 29 uL kg-1 h-1 at day 7, 25 C) is high
relative to these large-fruit values, so V_max bounds should allow it.

### Cited Findings
- Ripening tomatoes produce ethylene at 4.3-4.9 uL kg-1 h-1 at 20 C; optimum ripening temperature 20 C; CO2 above 1%
  retards ethylene action; mature-green holding 12.5-15 C [snippet; page returned 403] — [UC Davis Postharvest, tomato](https://postharvest.ucdavis.edu/node/8181)
- Ethylene production ~3 nL g-1 FW h-1 (= 3 uL kg-1 h-1) corresponds to breaker stage on the plant ("AC MG1",
  cultivar abbreviation not confirmed as Ailsa Craig) [snippet; source page not pinned] — candidate [PMC2671613 fig. 2](https://pmc.ncbi.nlm.nih.gov/articles/PMC2671613/figure/fig2)
- Workman & Pratt (1969) studied tomato ethylene production at 20 C vs respiration, ripening and harvest date
  [snippet; values not seen] — [ASHS HortScience 20(1):51](https://journals.ashs.org/downloadpdf/view/journals/hortsci/20/1/article-p51.pdf)
- Ripening rooms: 20-21 C, 90-95% RH, 100-150 ppm ethylene [snippet] — [UF HOS 5085C ethylene lecture](https://irrec.ifas.ufl.edu/postharvest/HOS_5085C/2024_lectures/06%20Ethylene%20&%20Fruit%20Ripening/06_Ethylene_&_Fruit_Ripening_2024-6.pdf)

### Inferences
- Peak phi prior range for fitting: ~3-30 uL kg-1 h-1 (0.03-0.34 nmol kg-1 s-1); the local data (29) sits at the top.
  V_max should be bounded so model peak phi can reach ~30-40 uL kg-1 h-1 at 25 C. [calc]
- Timing: local data peak at day 7 after a day-0 value of 0 is consistent with harvest at mature green and
  climacteric 5-9 d at 25 C; no literature onset day found for Ailsa Craig.

### Gaps
- No Ailsa Craig-specific postharvest ethylene time course with numbers retrieved; no cherry-tomato peak-rate literature
  retrieved. bioRxiv 2024 tomato ethylene kinetic model ([doi:10.1101/2024.08.26.607967](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf)) returned 429; may contain rate constants.

---

## Q4. Temperature dependence (Q10 / Ea) and high-temperature inhibition

### Takeaway
No tomato-specific activation energy for ethylene production or climacteric progression was found. Tomato ripening
optimum is 20-25 C and is inhibited above ~30 C. Avocado Ea_clim 59 kJ/mol corresponds to Q10 ~2.3 (10-20 C), within
generic produce ranges, so it is a defensible transferred assumption, but isothermal 25 C data cannot identify Ea.

### Cited Findings
- Optimum tomato ripening 20-25 C; above 30 C heat-sensitive fruit fail to ripen, with abnormal color, less softening
  and lower ethylene evolution; higher incubation temperature lowers ACS and ACO activities [snippet] — [Frontiers in Plant Science 2023, doi:10.3389/fpls.2023.1195020](https://www.frontiersin.org/articles/10.3389/fpls.2023.1195020/pdf)
- Ethylene production permanently impaired after ethylene exposure at 40 C for 48-72 h even after return to 20 C; no
  negative effects at 30 or 35 C but ripening impairment can mask response until fruit is moved to cooler air
  [snippet] — [HortTechnology Oct 2020 (DOAJ)](https://doaj.org/article/fcd6e7810cc0401da18fd074fc887fbe)
- Generic respiration Q10: ~2.5-4.0 for 0-10 C, ~1.0-1.5 for 30-40 C (not tomato-ethylene specific) [snippet] — [UF HOS 5085C respiration lecture](https://irrec.ifas.ufl.edu/postharvest/HOS_5085C/2022_lectures/08%20Respiration%20-%20Internal%20&%20Environmental%20Factors/08-Respiration-Internal%20&%20Environmental%20Factors.pdf)
- Tomato color (hue/chroma) quality kinetics during storage fitted with Arrhenius fractional models; reported Ea values
  vary widely by study (e.g., 121-200 kJ/mol in one 2019 treatment study over a narrow 34-37 C range; paste heating
  9.8-20.5 kcal/mol, i.e. 41-86 kJ/mol) and are not ripening-ethylene Ea [snippet] — [AGRIS record](https://agris.fao.org/search/en/records/65df5efc0f3e94b9e5d7cc5b); [AGRIS tomato paste colour kinetics](https://agris.fao.org/search/en/providers/122535/records/65df469a63b8185d9cabf949)

### Inferences [calc]
- Ea 59 kJ/mol: Q10 (283->293 K) = exp(59000/8.314 * 10/(283*293)) = 2.35. Factor from 283 K to 298 K = 3.5.
- Ea 19 kJ/mol: factor 283 -> 298 K = 1.50. Pure gas-phase diffusion has a much weaker temperature dependence, so 19
  kJ/mol is an empirical carry-over.
- With all data at one temperature (25 C), Ea and the 283 K reference rates are perfectly confounded. Recommend fixing
  Ea at avocado values (labelled transferred assumption) and fitting/reporting rates at 298 K, or reparameterizing
  T_ref = 298 K. Tomato above 30 C departs from Arrhenius; do not extrapolate beyond ~30 C.
- Plausible Ea_clim prior if a bound is needed: roughly 40-90 kJ/mol (Q10 1.8-3.5), consistent with the generic 10-20 C
  Q10 range. [inference; not tomato-measured]

### Gaps
- No tomato Q10 or Ea for ethylene production or climacteric onset in the 12-30 C range was retrieved.

---

## Q5. Ethylene concentrations that trigger/saturate tomato ripening (bounds for K_m,clim)

### Takeaway
Classic work (Burg & Burg 1962) places the threshold for ethylene-dependent ripening responses around 0.1 uL L-1 with
saturation at 1-10 uL L-1. As a half-saturation constant, a tomato K_m,clim of ~0.1-1 uL L-1 gas phase (4e-6 to
4e-5 mol m-3) is biologically grounded, far below avocado's 0.016 mol m-3 (~390 uL L-1 gas-phase equivalent).

### Cited Findings
- Burg (1962) reported threshold ~0.1 ppm ethylene for a range of ethylene-dependent responses including fruit
  ripening, with 1-10 ppm saturating [snippet, via review] — Paul, Pandey, Srivastava (2012) review, [PMC3550874](https://pmc.ncbi.nlm.nih.gov/articles/PMC3550874/); original Burg SP, Burg EA (1962) Plant Physiol 37:179-189, [doi:10.1104/pp.37.2.179](https://doi.org/10.1104/pp.37.2.179), [PMC549760](https://pmc.ncbi.nlm.nih.gov/articles/PMC549760) (full text not opened)
- Climacteric fruits may be induced to ripen by ethylene above about 0.1 ppm [snippet] — [Nature 1972, 237:235](https://www.nature.com/articles/237235a0)
- A review fragment cites 4.9 uL L-1 as a tomato ripening-induction threshold; text garbled [snippet; treat as unverified] — [ResearchGate review](https://www.researchgate.net/publication/236189422_The_fading_distinctions_between_classical_patterns_of_ripening_in_climacteric_and_non-climacteric_fruit_and_the_ubiquity_of_ethylene-An_overview)
- Commercial tomato ripening uses 100-150 ppm, well above saturation; raising to 1,000 ppm did not change response
  [snippet] — [UF lecture](https://irrec.ifas.ufl.edu/postharvest/HOS_5085C/2024_lectures/06%20Ethylene%20&%20Fruit%20Ripening/06_Ethylene_&_Fruit_Ripening_2024-6.pdf); [UF dissertation via search](https://doaj.org/article/fcd6e7810cc0401da18fd074fc887fbe)
- Tomatoes sit at the high-sensitivity end of fruit responsiveness to ethylene [snippet] — [HortScience 20(1):51](https://journals.ashs.org/downloadpdf/view/journals/hortsci/20/1/article-p51.pdf)

### Inferences [calc]
- Gas-phase molar concentration at 25 C = 40.9 mol m-3, so 1 uL L-1 = 4.09e-5 mol m-3.
- Prior if C is physical gas-phase internal ethylene: K_m,clim center 0.3 uL L-1 (1.2e-5 mol m-3), bounds
  0.05-10 uL L-1 (2e-6 to 4e-4 mol m-3).
- If C is instead aqueous/tissue concentration (partition ~0.1 [unverified]), multiply by ~0.1.
- Only meaningful together with a physical k_diff (Q2); with avocado k_diff 1.36 d-1 model C is ~500 uL L-1 at peak
  and K_m must stay large to avoid instant saturation.

### Gaps
- No tomato dose-response curve (e.g., 0.01-10 uL L-1) with a fitted half-maximal value was retrieved.

---

## Q6. Basal (system-1) ethylene production at mature green and f_clim,0

### Takeaway
No retrieved source gave a numeric mature-green (system-1) tomato production rate. The local data record 0 at day 0,
consistent with production below detection. f_clim,0 has no direct tomato analogue; treat as fitted.

### Cited Findings
- System 1 / system 2 framework (McMurchie et al. 1972): autocatalytic rise once climacteric fruit begin ripening
  [snippet] — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- Mature-green fruit ripen when exposed to ethylene; treatments typically 24-72 h [snippet] — [UC Davis Maturity and Quality](https://postharvest.ucdavis.edu/node/8181)
- Ethylene production at breaker ~3 uL kg-1 h-1 on the plant (see Q3) — upper bound for pre-climacteric basal rate
  [snippet].

### Inferences
- Positive C seed (C_0 or C_out > 0) is needed numerically because measured phi(0) = 0; any value giving
  phi(0) << 1 uL kg-1 h-1 is consistent with the data. [inference]
- f_clim,0: bounds (0.01, 0.5); avocado 0.24 is a transferred start only. [inference]

### Gaps
- No numeric tomato mature-green basal ethylene rate found ([unverified] recollection: well below 1 uL kg-1 h-1).

---

## Summary table (for fitting)

| Parameter | Avocado | Tomato prior / range | Basis | Mapping directness |
|---|---|---|---|---|
| rho | 956 kg m-3 | 1000 (930-1110) | measured densities, Q1 [snippet] | direct; current 1194.1 implausible |
| k_diff | 1.36 d-1 | ~10-25 d-1 (efflux, A/(V R)); fit bounds 1-50 | Cameron & Yang 1982 R = 7,800 s cm-1 [verified-abstract] + [calc] | indirect (ethane tracer, cv. Ace, geometry assumed) |
| K_m,clim | 0.016 mol m-3 | 0.05-10 uL L-1 gas = 2e-6 to 4e-4 mol m-3 if C physical | Burg & Burg threshold 0.1, saturation 1-10 ppm [snippet] | indirect; only valid with physical k_diff |
| V_max | 0.49 mol m-3 d-1 | set so peak phi reaches 3-35 uL kg-1 h-1 | UC Davis 4.3-4.9 at 20 C [snippet]; local data 29 | fit from data |
| k_clim | 0.35 d-1 | fit; timing (peak ~day 7 at 25 C) | local data | fit |
| f_clim,0 | 0.24 | 0.01-0.5 | no tomato source | fitted |
| Ea_clim | 59 kJ/mol | keep 59 (plausible 40-90) | generic Q10 [snippet]; no tomato Ea found | transferred assumption, unidentifiable at 25 C |
| Ea_diff | 19 kJ/mol | keep 19 | none for tomato | transferred assumption |
| Upper T limit | n/a | Arrhenius invalid > ~30 C | Frontiers 2023, HortTechnology 2020 [snippet] | qualitative |
