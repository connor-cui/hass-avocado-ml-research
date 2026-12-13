# Prior Ea / Q10 values for tomato ethylene production (lookup, 2026-12-13)

Question: has anyone published an activation energy (kJ/mol) or Q10 for tomato
fruit ethylene production, especially one derived from Sanders & de Wild (2003,
Postharvest Biol. Technol. 30:143-151, doi:10.1016/S0925-5214(03)00102-9;
tomato at 8, 13, 18 C)?

Short answer: none found. The lookup turned up no tomato-specific Ea or Q10 for
ethylene production, from Sanders & de Wild or from anywhere else. The claim
that the Sanders rates were "used to estimate the activation energy for ethylene
production in tomatoes" could not be traced to any real document (see item 7).
The only fruit-ethylene Ea in the papers checked is for Hass avocado (item 3).

Excluded by instruction and not read: Nguyen, Nakano & Maezawa 2006; Win Win
Myint & Motonaga 2001; ISHS Acta Hort 1311_11; Sci. Rep. 2022 (PMC9114344).

## Sources checked

### 1. Sanders & de Wild 2003 (the primary source)
- Seen: abstract only (FAO AGRIS record
  https://agris.fao.org/search/en/records/65df159a0f3e94b9e5d4d21c). ScienceDirect
  and research.wur.nl returned 403. Semantic Scholar lists it as closed access.
- The abstract says tomato fruit were stored over a wide range of O2 partial
  pressures at 8, 13 and 18 C. Ethylene production vs O2 was fitted with a
  Michaelis-Menten model that has a cooperativity term (the "MMC" model), which
  beat logistic and plain Michaelis-Menten fits. Pear was also tested.
- The abstract does not mention activation energy, Arrhenius or Q10. Whether the
  full text reports a temperature fit for Vmax/Km is **unverified**, because the
  full text was not accessible.

### 2. SciRP 2023, Adv. Chem. Eng. Sci. 13:149-171, doi:10.4236/aces.2023.132012
- Seen: Crossref metadata and the full 46-item reference list
  (https://api.crossref.org/works/10.4236/aces.2023.132012). The scirp.org page
  (paperid=124406) refused automated connections, so the full text was not read.
- Title: "Estimation of Thermodynamic Parameters for Better Conservation of Fresh
  Tomato (Lycopersicum esculentum)", Ahouannou et al. (Benin).
- From the reference list, this is a **moisture-sorption isotherm /
  thermodynamics** paper. Sanders & de Wild 2003 is not among its 46 references,
  and no reference is an ethylene paper. **Not a source for an ethylene Ea.**

### 3. Sonawane, Chaiwong, Weltzien & Mahajan 2024, Postharvest Biol. Technol. 209:112734, doi:10.1016/j.postharvbio.2023.112734 (CC BY-NC-ND)
- Seen: full text (TU Berlin DepositOnce PDF,
  https://api-depositonce.tu-berlin.de/server/api/core/bitstreams/6570d1e8-0e15-4bf2-b6c2-0e2a8e5daea6/content).
- Table 1 lists an **ethylene production rate Ea = 63.83 +/- 4.85 kJ/mol**, with O2
  exponent 0.93 +/- 0.07 and R2 = 0.90. The model is R_C2H4 = A exp(-Ea/RT) (O2)^a,
  fitted in Excel Solver. The fruit is **Hass avocado** (pre-climacteric, closed
  jars), **not tomato**. The table does not give a temperature range for this fit.
  Validation ran from 4 to 24 C and at 15 and 25 C. The +/- is presumably the fit
  SE, but the paper does not say. Other rows: O2 consumption Ea 36.27 +/- 3.50
  kJ/mol (avocado), and KMnO4 scavenger removal Ea 22.87 +/- 2.33 kJ/mol (R2 0.87).
- The paper cites Castellanos et al. 2017, Charles et al. 2003 (tomato MAP with O2
  absorber) and de Wild et al. 2005 (CO2 and tomato ethylene). Sanders & de Wild
  2003 does not appear in the extracted text.
- The 22.87 value is for a scavenger, not fruit. Search summaries sometimes
  present it as an ethylene Ea.

### 4. Sonawane, Pathak, Weltzien & Mahajan 2023, "Ethylene modelling in package headspace of fresh produce: A review", Packag. Technol. Sci., doi:10.1002/pts.2753 (CC BY-NC-ND)
- Seen: full text (DepositOnce PDF,
  https://api-depositonce.tu-berlin.de/server/api/core/bitstreams/491e9a03-db89-40f6-8cc5-9095709d0555/content).
- This is the closest real match to the title "Ethylene dynamics in fresh produce
  packaging". No paper with that exact title was found. The review's Ea values
  are for **film permeability** (Table 2) and scavenger kinetics. It says the MMC
  parameters follow Arrhenius, but it gives no tomato ethylene Ea and does not
  cite Sanders & de Wild. Its tomato content is Savoie et al. (PVC package
  ethylene partial pressure), which has no Ea.

### 5. Castellanos & Herrera 2015, J. Postharvest Technol. 3(1):18-35 (review; zenodo 10.5281/zenodo.46081)
- Seen: full text. It cites Sanders & de Wild 2003 only for the Michaelis-Menten
  form of the ethylene model, with the Gwanpua et al. 2012 Arrhenius temperature
  dependence. It gives **no tomato ethylene Ea value**.

### 6. Other works citing Sanders & de Wild 2003 (OpenAlex lists 15 citing works)
- Paul & Pandey 2011/2014, J. Food Sci. Technol. (PMC4062679). Full text
  searched. It cites Sanders only for low internal O2 in tomato. No Ea or Q10.
- Mendoza et al. 2016, Int. J. Food Sci. Technol. (banana MAP, ijfs.13037), and
  Castellanos et al. 2017, Int. J. Food Prop. (Hass avocado and feijoa,
  10.1080/10942912.2016.1160921). Abstracts only. Both use Arrhenius temperature
  dependence for ethylene, but for **banana / avocado / feijoa, not tomato**.
  No values were seen in the abstracts.
- The other citing works (apple CA, leafy spurge ACO, tomato stem-scar ripening,
  Massey thesis, Acta Hort 1311.48 multiscale review, Barangan banana MM) are not
  tomato-Ea sources judging by their titles. They were not opened.
- Nguyen M.V.T. 2024, KU Leuven PhD thesis (heat-tolerant tomato ethylene; a
  different author from the excluded 2006 paper). Full text searched: no Ea,
  Arrhenius or Q10.

### 7. The "used to estimate the activation energy" claim
- An exact-phrase web search found no document containing the phrase. One later
  search-engine summary repeated the claim but tied it to no identifiable source.
  It appears to echo the query wording. Treat the claim as **unsupported** unless
  someone produces the actual citing paper.

## Bottom line for the abstract
- No published tomato ethylene Ea or Q10 was found to compare against.
  The nearest published fruit-ethylene Ea in this lookup is **63.8 +/- 4.9 kJ/mol
  for Hass avocado** (Sonawane et al. 2024). That is a different species and
  setup: whole-fruit closed-jar rates, an O2-power-law model, and no stated
  temperature range for the fit.
- Sanders & de Wild 2003 report tomato data at three temperatures. If the full
  text gives Vmax at 8/13/18 C, a three-point Arrhenius estimate could be made,
  but that would be our own calculation, not a published value. It would also
  cover only 8-18 C, below the 25 C Momotaro data.
- General postharvest Q10 rules of thumb (e.g. about 2-2.5 for 10-20 C) are for
  respiration, not tomato ethylene. Do not cite them as ethylene values.

Working text extracts (not committed) are in
`D:\Connor's_Drive\Codex_Editing_downloads\momotaro\research\sanders\`.
