# Ripening after cold storage: storage history, ripening rate and temperature sensitivity in 'Hass' avocado, and storage-phase fixes for the Gwanpua ODE

AI-written (Claude), 10 Dec 2026, for sub-question 1 of `docs/hass_refinement_research_brief.md` (failure 2 in
`model/hass_temperature_eval/EVALUATION.md`). No project code was run. Arithmetic on `step_2/mechanism.py` was done by
hand from the constants in the file and is labelled as such.

**Verification levels:**
- [FULL TEXT]: the relevant section was read this session.
- [PRIOR NOTE]: taken from an earlier project note that records full-text reading. The path is given.
- [ABSTRACT/SEARCH]: abstract, index record or search-engine summary only.
- [CODE]: read from project code.

**Overlap with earlier notes.** `research_notes/Research-ready Hass cold storage/storage_models_and_novelty.md` already
covers several things, which are not repeated in full here:
- the Hernández/Hertog model;
- Tijskens chilling kinetics;
- the B0/B1 baselines (per-batch fclim,0, and a chilling capacity state A);
- the chilling threshold;
- ACS vs ACO.

`research_notes/Exhaustive ML benchmark Hass/eaks_cold_storage.md` holds the Eaks (1983) figure readings. This note adds
three things: the ripening-rate and temperature-sensitivity side, a diagnosis of why the frozen ODE ripens during the
hold, and storage-phase changes aimed at failure 2.

**Downloads.** WebFetch saved four PDFs to its own tool-results folder on C:, which I could not redirect:
- Hernández et al. preprint;
- Woltering & Paillart 2019;
- Tijskens 2004 thesis;
- Yearsley et al. 2002 / Lütge et al. 2010.

The text extractions are on D: at `D:/research_tmp/cold_storage/`.

---

## Q1. Does 'Hass' ripen during 2-6 weeks at 5-6 C, by how much, and does prior storage change the Q10 of ripening afterwards?

### Takeaway
'Hass' does keep developing slowly at 5 C. The best quantitative evidence the project has already seen is Eaks (1983):
- **About 2 weeks at 5 C advanced the climacteric by only about 2 days of 20 C-equivalent development.** That is roughly
  0.14 of the 20 C rate.
- **At 10 C the same 2 weeks advanced it by about 6 days,** roughly 0.43 of the 20 C rate.
- **After 4-6 weeks at 0-5 C, chilling slows and distorts ripening** instead of advancing it.

So development below about 10 C falls off much more steeply than one Arrhenius term with Ea about 59 kJ/mol predicts.

No published 'Hass' data set was found that directly measures the Q10 of post-storage ripening against unstored fruit.
The one known design that could answer this is the unseen Hopkirk et al. 1994 1992 holding x ripening matrix.

### Cited findings
**Eaks 1983 design and results** (seen by the project): 'Hass' was stored at 0, 5 or 10 C for 2, 4 or 6 weeks, then
held at 20 C, with mid-season fruit pooled over 2 years [PRIOR NOTE] — [Eaks 1983, HortScience 18:235-237](https://www.avocadosource.com/Journals/HortScience/HortSci_1983_18_PG_235-237.pdf);
readings in `Exhaustive ML benchmark Hass/eaks_cold_storage.md`.
- **Direct-to-20 C controls:** ethylene peak about day 8, respiration peak day 9, ripe at about day 10.
- **2 weeks at 10 C:** ethylene peak on day 2 at 20 C, ripe about 4 days after transfer.
- **2 weeks at 5 C:** ethylene peak about day 6, ripe about 2 days later (about day 8), with no chilling injury.
- **2 weeks at 0 C:** respiration peak 1 day later than after 5 C.
- **4 and 6 weeks at 5 C:**
  - only a small early ethylene pulse (peak on day 2, "very low" relative to controls), suppressed more by 6 than by
    4 weeks;
  - softening after about 9 days (4 wk) and about 11 days (6 wk), not accompanied by an ethylene rise;
  - 6-week fruit at 0 C stayed rubbery.
- **Peak height:** "essentially the same" for all fruit without chilling injury (direct 20 C, and 2 weeks at 0, 5 or
  10 C).

**Chilean 'Hass' (Hernández et al.):** 24 batches and 4200 fruit, 30 d at 5 C in air (RA) or CA, then 20 C.
- All fitted curves show "an initial slow softening during the cold storage phase (5 °C) followed by accelerated
  softening during shelf life at 20 °C". [FULL TEXT, preprint] — [Hernández et al., CI²MA preprint 2020-30](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf);
  published version PBT 174:111457 (2021) per the prior note.
- **Mechanism they infer:** in air at 5 C "the enzyme system continues to be activated resulting in more active enzyme
  at the start of shelf life". In CA the activation rate ke,CA was "not significantly different from zero" (no
  enzyme activation in CA).
- **Consequence:** post-storage acceleration is faster after air than after CA storage. Storage history is carried as
  a state (active enzyme at transfer), not as a change in activation energy. [FULL TEXT, preprint]
- **One Ea set spans both phases.** A single Arrhenius set covers 5 C storage and 20 C shelf life (Tref 288.15 K):
  - enzyme activation Eake about 88 kJ/mol;
  - softening step Eakf about 163 kJ/mol ("about two times" Eake).

  There is no storage-dependent change in Ea. The table in the preprint PDF is column-garbled. The values match the
  published Table 2 transcribed in the prior note: kf,ref 0.0089, Eakf 1.63e5, ke,AIR,ref 0.0019, Eake 87,916 J/mol.
  The preprint's Ffix entry reads 5.43 N, while its text says "about 12 N" and the prior note gives 11.77 N.
  [FULL TEXT preprint + PRIOR NOTE]
- **Commercial storage conditions:**
  - Gwanpua et al. say holding at 4-6 C is used because it slows ripening "without inducing ... external chilling
    injury" (citing Hopkirk et al. 1994). [PRIOR NOTE, full text of Gwanpua 2018]
  - Hass and Ettinger are commercially stored at 5 C, and 3 weeks at 5 C gave "almost no" chilling injury.
    [PRIOR NOTE] — [Sivankalyani et al. 2015, PLoS ONE](https://pmc.ncbi.nlm.nih.gov/articles/PMC4621022)
- **Chilling at 5.5 C in another cultivar ('Fuerte', not 'Hass'):** a South African study states in its introduction
  that "current shipping temperatures of 5.5 °C appear to be ineffective in preventing fruit softening during shipping".
  It cites Bower & Jackson 2003 and Van Rooyen & Bower 2002/2006 for better quality at lower shipping temperatures.
  [FULL TEXT, intro and design] — [Lütge, Bower & Bertling 2010, SAAGA Yearbook 33:39](https://www.avocadosource.com/Journals/SAAGA/SAAGA_2010/SAAGA_2010_33_PG_39.pdf)
- **Reversibility of low-temperature suppression in partly ripe imported 'Hass' (Woltering & Paillart):**
  - Softening "is severely suppressed at low temperatures. At 7 °C firmness loss was almost completely stopped. The
    temperature effect was found to be reversible": softening speeds up again on return to ripening temperature.
  - They state that formulas developed for mango ripening also applied.
  - Initially firmer fruit lost firmness faster (per day) than initially softer fruit at the same temperature.

  [FULL TEXT, §3.1; see the breach log in Q2] — [Woltering & Paillart 2019, WFBR Report 1924, doi:10.18174/503785](https://edepot.wur.nl/503785)
- **Storage history in other climacteric fruit can work the other way.**
  - European pears need a cultivar-specific cold period before they can make autocatalytic ethylene and ripen, and
    exogenous ethylene only partly replaces it.
  - In kiwifruit, low temperature drives ripening ethylene-independently (1-MCP did not stop ripening at 4 °C).

  [ABSTRACT/SEARCH] — [search results incl. PMC5863462, PMC7242362, Frontiers fpls.2019.00888](https://pmc.ncbi.nlm.nih.gov/articles/PMC5863462)
- **Brief cold exposure can prime the ethylene pathway in avocado.** In-orchard chilling of 'Arad' raised PaACS1,
  PaACS2 and PaACO expression and receptor genes. [PRIOR NOTE, abstract only] — [Hershkovitz et al. 2009](https://cris.huji.ac.il/en/publications/induction-of-ethylene-in-avocado-fruit-in-response-to-chilling-st/)

### Inferences
- **Rate of development at 5 C, from Eaks (by-eye readings; mid-season Californian fruit).**
  - 2 weeks at 5 C bought about 2 days of 20 C development: a relative rate of about 0.14.
  - 2 weeks at 10 C bought about 6 days: about 0.43.
  - The model's climacteric-switch Arrhenius term (Ea 59 kJ/mol) gives:
    - 10 C relative to 20 C: exp(-59000/8.314 x (1/283.15 - 1/293.15)) ≈ 0.43, which matches Eaks;
    - 5 C relative to 20 C: about 0.27, roughly twice Eaks's 0.14.
  - Implied local Q10 of development: about 2.3 between 10 and 20 C, but about 9 between 5 and 10 C
    ((0.43/0.14)^2).
  - **So 'Hass' development has a cold-side break near 8-10 C, which a single Ea cannot represent.** This is consistent
    with failure 3 (cold side too weak: implied Q10 2.26 vs 2.62 observed).
- **Does storage change the Q10 afterwards?**
  - Two sources point to "history as state, not as a changed Ea":
    - Hernández et al. fit one Ea set across 5 C storage and 20 C shelf life with good fit (R²adj 0.876).
    - Woltering & Paillart found the temperature effect reversible.
  - Eaks shows the opposite after 4-6 weeks at 0-5 C: ripening becomes qualitatively different (low ethylene, slow
    rubbery softening). In that regime the post-storage rate is set by chilling damage, and its temperature sensitivity
    is unknown.
  - **For the evaluation's 10-28 d holds at 5.5-6 C,** the most likely reading is that real fruit ripen little during
    the hold. They then ripen with roughly normal temperature sensitivity, which fits the observed post-hold Q10 of 2.19.
  - **The model's lower implied Q10 (1.87) is therefore most likely an artefact** of too much modelled progress during
    the hold (see Q4), not a real physiological change in Q10.

### Gaps
- No source opened this session measures days-to-ripe at two or more ripening temperatures for stored and unstored
  fruit of the same 'Hass' batch, or reports a post-storage Q10. Hopkirk et al. 1994 (1992 experiment) has that design
  but is unseen. Searches used:
  - "Hass avocado ripening after cold storage duration days to ripe";
  - "'Hass' avocado firmness softening in coolstore 6°C weeks ripening time after removal New Zealand Dixon";
  - "avocado "time to ripen" shorter after longer cold storage weeks 5 °C ...".
- How much 'Hass' softens (in N) over 2-6 weeks at 5-6 C in air, without 1-MCP, was not obtained from an open
  'Hass'-specific source. Hernández et al. show it graphically (Fig. 3) but I did not digitise it.
- Eaks's 0.14 and 0.43 relative rates come from by-eye figure readings of 2-season means: treat them as ±1 day
  uncertain each.
- The Burdon et al. 2026 review ([NZJCHS, doi:10.1002/nzc2.70188](https://rsnz.onlinelibrary.wiley.com/doi/10.1002/nzc2.70188)),
  which likely summarises NZ coolstore softening, returned HTTP 403. It was not read.

---

## Q2. Which published 'Hass' data report days-to-ripe after different storage durations or temperatures, and what has the project seen?

### Takeaway
The only known design that crosses storage history with two or more ripening temperatures is Hopkirk et al. 1994
(1992 experiment). It is the single most valuable untouched test of failure 2.

Several other sources vary storage temperature or duration but ripen at one temperature:
- Eaks 1983 (seen);
- Lemmer 2005 and Lemmer & Kruger 2015;
- Arpaia 1993;
- Yearsley 2002;
- Marques 2011;
- Hernández 2021;
- Burdon 2017.

These can test storage-phase progress (days to ripe at 20 C vs storage), not post-storage Q10. Several had partial
result exposure; see the breach log.

### Cited findings (design only for unseen sources)
- **Hopkirk G, White A, Beever DJ, Forbes SK (1994).** *NZ J Crop Hort Sci* 22:305-311,
  doi:10.1080/01140671.1994.9513839. Design from the project's earlier screen [PRIOR NOTE: `Hass blind holdout screen/candidates.md`]:
  - **1991 (seen, used in the evaluation):** 6 C for 10 d, then ripening at 15, 20, 25 or 30 C (3 x 22 fruit).
  - **1992 (unseen):** held at 6, 15, 20 or 25 C for 10 d, then ripened at 15 (after 6 and 15 C only), 18 (after 6 C
    only), 20 or 25 C (4 x 22 fruit).
  - **1990 (unseen):** 0, 2, 4, 6 or 10 C for 2-5 weeks, then 20 C (4 x 11 fruit).
  - Open copy listed at `https://www.avocadosource.com/Journals/NZJCHS/NZJCHS_1994_22_305-311_Hopkirk.pdf`. **Not opened
    this session.**
  - The publisher abstract pages (informahealthcare, tandfonline) returned 403.
- **Eaks IL (1983).** *HortScience* 18:235-237. Seen; design and results in Q1. [PRIOR NOTE] — [avocadosource](https://www.avocadosource.com/Journals/HortScience/HortSci_1983_18_PG_235-237.pdf)
- **Yearsley C, Lallu N, Burdon J, Billing D, Punter M, Osman S (2002).** NZAGA Annual Research Report 2. [FULL TEXT, Methods]
  - Fruit harvested 21/1/02 from 3 Bay of Plenty orchards.
  - Held at 7 C, about 16 C, 20 C or ambient for 24 or 48 h before packing.
  - Then 5 C for 4 weeks, then 20 C.
  - Measured: rate of ripening, Anderson firmometer, colour, respiration and ethylene, rots; ANOVA.
  - **Abstract results were seen** (breach log). — [avocadosource NZAGA 2002](https://www.avocadosource.com/Journals/NZAGA/NZAGA_2002/NZAGA_2002_15.pdf)
- **Hernández I, Uarrota V, Paredes D, Fuentealba C, Defilippi BG, Campos-Vargas R, Meneses C, Hertog M, Pedreschi R
  (2021).** PBT 174:111457 (preprint opened). [FULL TEXT, preprint]
  - 24 Chilean batches (12 orchards, early and middle harvest), 100 fruit per batch per storage type.
  - 30 d at 5 C in RA, or CA at 4 kPa O2 / 6 kPa CO2, then 20 C to ready-to-eat (4-8 N).
  - Non-destructive TA.XT firmness on every fruit from harvest.
  - One storage temperature and one ripening temperature, so it **cannot give a temperature ratio**. It can test
    storage-phase softening.
- **Woltering E, Paillart M (2019).** WFBR Report 1924. [FULL TEXT §3.1; see breach]
  - Imported Chile/Peru 'Hass' after about 3 weeks reefer transport (5-7 C, CA, ethylene removal).
  - Ripened at 18-22 C, with interruptions at 7 C.
  - The pre-arrival history is not fully known. — [doi:10.18174/503785](https://edepot.wur.nl/503785)
- **Arpaia ML, Collin S, Sievert J, Obenland D (2018).** PBT 140:76-84. [ABSTRACT/SEARCH]
  - Fruit held for the first 24 or 48 h of ripening at 20-35 C, with or without ethylene, over two seasons.
  - Qualitative results were exposed (already flagged not usable blind in the earlier screen). — [UC ANR summary](https://ucanr.edu/node/100482)
- **Other designs recorded earlier** [PRIOR NOTE, candidates.md]; not re-opened this session:
  - Lemmer et al. 2005 (SAAGA 28:14): RA, CA or SmartFresh at 6, 7 or 8 C for 21 d, then 20 C, days to ripen.
  - Lemmer & Kruger 2015 (SAAGA 38:19): 2-6 C for 30 d, then room temperature.
  - Arpaia 1993 (CAS Yb 77:79): 1.1 vs 5 C for 0, 2 or 3 wk, then 20 C.
  - Marques et al. 2011 (WAC VII): partly ripe fruit held at 2-8 C for 3-15 d, then 20 C.
  - Burdon, Billing & Pidakala 2017 (HortScience 52:1107): CA at higher temperature, then ripening. The ASHS page
    returned 403 again.
  - Zauberman et al. 1977 (HortScience 12:353): 0-25 C; cultivar unconfirmed.
  - Rosas-Flores et al. 2026: 2 C for 21 d vs direct 20 C.
  - Osuna-Garcia et al. 2005: 6 C for 6 d, then ambient.

### Breach log (this session)
1. **Woltering & Paillart 2019:** I read §3.1, which the earlier screen deliberately left unread.
   - Exposed: softening speed is temperature dependent and higher at 22 than 18 C, with per-day Aweta rates stated;
     and softening almost stops at 7 C, reversibly.
   - This source is now **not blind** for 18-22 C softening.
2. **Marques et al. 2011:** a search-engine summary printed approximate days from removal to ripe at 20 C for the
   control and for fruit held at 2-4 C for 3-15 d.
   - It was already marked as having a direction leak. It is now **not blind** for those values.
3. **Yearsley et al. 2002:** the abstract (read with the Methods) states the direction of the holding-temperature
   effect on ripening rate. It is **not blind** for direction.
4. **Hopkirk et al. 1994:** a search summary stated that 4-6 C is appropriate storage if fruit are ripened at 20 C, and
   that fruit stored at 6 C and ripened at 30 C "became rubbery ... and failed to soften".
   - It is unclear whether that refers to 1991 (seen) or 1992 (unseen).
   - The 1992 days-to-ripe were **not** seen.
5. **Arpaia et al. 2018:** the search summary again gave a qualitative ripening-temperature result (already non-blind).
6. **Lütge et al. 2010 ('Fuerte'):** abstract results seen. Not 'Hass', so not a candidate.

### Inferences
- The 1992 Hopkirk matrix is the decisive test for any storage-phase fix, because it varies storage-phase temperature
  (6/15/20/25 C for 10 d) **and** ripening temperature.
  - Preregister the fix (Q4), freeze it, and only then digitise 1992 Methods-to-results.
  - The 1990 storage series (0-10 C, 2-5 wk, then 20 C) is a second, independent storage-phase test.
- The single-ripening-temperature sets can test the **amount of development during the hold** (days to ripe at 20 C
  vs storage temperature and duration), which is the failing component. They need a per-data-set maturity offset.

### Gaps
- The Dixon et al. 2003/2004 NZ storage-temperature x maturity papers
  ([ResearchGate record](https://www.researchgate.net/publication/242775590_New_Zealand_avocado_fruit_quality_the_impact_of_storage_temperature_and_maturity))
  were not opened. The prior note has their chilling results.
- The Burdon 2017 and Burdon 2026 texts were blocked (403).

---

## Q3. How do shelf-life and keeping-quality models (Tijskens, Hertog, Schouten, Polderdijk) represent storage history?

### Takeaway
There are three families:
1. **Rate integration with additivity:** history enters only through how much "quality" or "keeping quality" has been
   consumed, ∫k(T(t))dt.
2. **State-carrying kinetic models:** history is the vector of internal states at transfer, such as active enzyme E or
   biological age. This is the Hertog / Ochoa-Ascencio / Hernández approach, and the Gwanpua ODE belongs here.
3. **Damage or competence states** that change future rates: Tijskens chilling with a negative Ea, or a pear-type
   chilling requirement.

Families 1 and 2 imply that storage does **not** change the post-storage Ea. Only family 3 can.

### Cited findings
- **Generic keeping-quality model (Tijskens & Polderdijk 1996, *Agric. Syst.* 51:431-452, doi:10.1016/0308-521X(95)00058-D;
  reprinted as Tijskens 2004 thesis ch. 13).** [FULL TEXT, thesis ch. 13] — [Tijskens 2004, edepot 121554](https://edepot.wur.nl/121554)
  - **Keeping quality:** KQ = f(Q)/k. KQ is "inversely proportional with the rate k of quality decrease" for zero-order,
    first-order, Michaelis-Menten and logistic kinetics alike.
  - **Logistic case:** Q = Qinf/(1 + Cba·e^(−kt)), with Cba = (Qinf − Q0)/Q0, "a constant representing information
    about the biological age of the product".
  - **Several limiting processes:** KQ = KQref / Σ_i k_ref(i)·exp[(Ea(i)/R)(1/Tref − 1/T)] (eq. 14).
  - Chilling-sensitive products are handled by a second process whose rate rises as temperature falls.
- **Dynamic conditions (same chapter).**
  - Remaining keeping quality at a standard temperature:
    KQ_st = (KQref − ∫_0^t Σ_i k_i(T(t)) dt) / Σ_i k_i(T_st)
  - This is "the same technique as used by Labuza et al. (1992) ... van Beek et al. (1985) and Paull (1993)".
  - The text adds that keeping quality "itself can not be modelled dynamically", only the underlying quality.
  - [FULL TEXT, thesis ch. 13]
- **Negative activation energies for cold-induced processes (Tijskens chilling model).**
  - "Increasing deactivation of an enzyme or scavenger with decreasing temperature, implies a negative activation
    energy"; this is "a simplification of an equilibrium mechanism ... low temperature denaturation".
  - The chilling model carries a scavenger and radical pair from storage into the warm phase.
  - [FULL TEXT, thesis ch. 9] — [Tijskens 2004](https://edepot.wur.nl/121554); details in the prior note (B1).
- **Ethylene action as a time-temperature integral (Elstar apple firmness model).** Ethylene production is logistic,
  and "the action exerted by this amount of ethylene is proportional to the integral of this function, again taking
  the variable temperature ... into account". The model is then run "from growing over harvest to storage and
  transport". [FULL TEXT, thesis ch. 10]
- **Biological shift factor (BSF).**
  - Harvest and growing conditions enter as a shift in calendar time on a common development curve.
  - One summary of Tijskens's position: storage conditions "no longer affect product state directly, only the calendar
    time needed to reach a state".
  - [ABSTRACT/SEARCH] — [ISHS 687_3](https://ishs.org/ishs-article/687_3/), [scite author summary](https://scite.ai/authors/m-m-lana-XeOYNY); the ISHS page returned 429 when fetched.
- **Hass, state-carrying (Hernández et al. / Hertog OptiPa family).**
  - Firmness F and an autocatalytic enzyme E (precursor Epre) with Arrhenius kf and ke.
  - Fruit-specific E0 is "the biological age of each fruit".
  - ke depends on atmosphere (air vs CA), and the model is integrated through storage then shelf life.
  - [FULL TEXT, preprint] — [CI²MA pp20-30](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf)
- **Hass 1-MCP model (Ochoa-Ascencio, Hertog & Nicolaï 2009, PBT 51:62-72).** Uses the same enzyme framework with Monte
  Carlo fruit variation, and explained >95% of individual-fruit variation. [ABSTRACT/SEARCH] — [ISHS 802_54 (2008 precursor)](https://ishs.org/ishs-article/802_54/)
- **Mango-type formulas transfer to avocado (Woltering & Paillart).** Ripening speed depends on initial firmness and
  temperature, and is reversible on cooling. The model itself "remains an intellectual property of WFBR". [FULL TEXT] — [doi:10.18174/503785](https://edepot.wur.nl/503785)

### Inferences
- **Additivity gives a testable prediction.** Under Tijskens/van Beek additivity with **one** limiting process:
  - days to ripe after a hold = D(T_r)·(1 − ∫k(T_s)dt / KQref);
  - the ratio of post-hold days at two ripening temperatures equals the unstored ratio;
  - so storage leaves the implied Q10 unchanged.

  This gives a cheap diagnostic for the existing 19 ratios. If the observed post-hold Q10 (2.19) is within error of
  the no-storage Q10 of the same data set, "history as state" is enough, and failure 2 is a storage-phase progress
  problem, not a Q10 problem.
- **The Gwanpua ODE is family 2 and already integrates the temperature history.** Its failure is not missing history
  but the wrong amount of progress at 5-6 C (Q4).
- **Family 3 matters only beyond about 3-4 weeks at ≤5 C** (Eaks 1983). Most evaluation holds (10 d; 28 d at 5.5 C)
  sit at the edge of this, so a chilling-capacity term is second priority.

### Gaps
- The Tijskens & Polderdijk Table 13-3 parameter values (including the negative Ea) were not readable in the
  extraction.
- The original BSF papers (Tijskens et al. 2003-2008) were blocked (403/429).
- Schouten's "biological age" papers for tomato and cucumber were not searched this session.
- No avocado-specific test of additivity (rate summation across a temperature step) was found.

---

## Q4. Why the frozen ODE ripens during the hold, and 2-4 concrete changes to its storage phase

### Takeaway
By hand arithmetic on `mechanism.py`, the take-off of autocatalytic ethylene at 5-6 C is the small difference between
two large rates:
- production gain, with Ea 59 kJ/mol via kclim;
- diffusive loss, with Ea 19 kJ/mol.

Near 5 C these nearly cancel, so modest parameter changes flip the hold from "almost no progress" to "full climacteric
within 28 d". That is a plausible cause of the 13-23% of draws that ripen in storage.

The best-supported fixes are:
- **(A)** a low-temperature suppression of the climacteric switch, fitted to Eaks's 2-week advances;
- **(B)** a per-batch biological-age offset (fclim,0) with a prior, not a fixed value;
- **(C)** an optional chilling-capacity state for holds of 4 weeks or more;
- **(D)** a check that Monte Carlo draws respect the joint posterior.

### Cited findings
- **Model structure** [CODE: `model/Hass Avocado ML/step_2/mechanism.py`]:
  - **Climacteric fraction:** df/dt = kclim(T)·g/(0.016+g)·f(1−f).
  - **Internal gas:** dg/dt = Vmax·df/dt − kdiff(T)·(g − g_chamber).
  - **Enzyme activation:** kEsoft(T)·P·g/(0.0019+g) and kEHue(T)·P·g/(0.00047+g).
  - **Decay constants:** firmness and hue decay use fixed constants (0.0045, 0.0021) with no temperature term.
  - **Arrhenius:** Ea 19, 59, 136, 275 kJ/mol for kdiff, kclim, kEsoft, kEHue; Tref 283 K.
  - **Published reference rates:** Vmax 0.49, kdiff 1.36, kclim 0.35, kEsoft 0.09, kEHue 0.10.
  - **Initial state:** f0 = 0.24; gas from a seed efflux of 2.2e-5 nmol/kg/s.
- **Gwanpua's fixed Ea terms.** EaC2H4 was fixed at 0, and softening and hue Ea also at 0. Temperature therefore acts
  through the climacteric transition and enzyme synthesis. [PRIOR NOTE, full text of Gwanpua 2018]
- **Eaks 1983 relative development rates** (Q1): about 0.14 at 5 C and about 0.43 at 10 C, relative to 20 C.
  [PRIOR NOTE] — [Eaks 1983](https://www.avocadosource.com/Journals/HortScience/HortSci_1983_18_PG_235-237.pdf)
- **CA removes enzyme activation at 5 C.** In Hernández et al., storage atmosphere enters as a separate reference rate
  for activation (ke,CA vs ke,AIR), and ke,CA was not significantly different from 0. [FULL TEXT, preprint] — [CI²MA pp20-30](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf)

### Inferences (hand arithmetic; verify numerically before relying on it)

**Take-off growth rate.** Early on (f ≈ 0.24, g ≪ 0.016), gas grows at about
r(T) = Vmax·kclim(T)·f0(1−f0)/0.016 − kdiff(T), where f0(1−f0) = 0.182. With published values:

| Temperature | Production gain (/d) | Diffusive loss (/d) | Net take-off rate r (/d) |
|---|---|---|---|
| 20 C | about 4.6 | about 1.8 | about +2.8 |
| 10 C | about 1.96 | about 1.36 | about +0.6 |
| 5.5 C | about 1.32 | about 1.20 | about +0.12 |
| 5 C | about 1.26 | about 1.18 | about +0.08 |

The two terms cross near 3-4 C.

**Starting from the seed gas** (about 1.5e-6 mol/m³ at 5.5 C), reaching g ≈ Km (0.016) needs about ln(10⁴)/r. That is
about 77 d at r = 0.12, but under 30 d if r rises to about 0.3. A 10% higher Vmax or kclim, or a 10% lower kdiff, moves
r at 5.5 C from 0.12 to about 0.25. At 20 C a 10% change moves r by only about 15%.

**So parameter uncertainty is hugely amplified at storage temperatures.** This is a knife-edge, and it explains why a
minority of draws complete the climacteric during a 28-d hold while the published point does not.

**Interpretation.** The real fruit (Eaks) advance about 0.14 of a 20 C day per day at 5 C, a modest and stable rate.
The model instead has a near-zero but highly uncertain net growth rate. Once the climacteric is done in storage:
- gas is saturating;
- the remaining time to ripe is mostly enzyme activation (Ea 136) and temperature-independent decay;
- the ratio between ripening temperatures collapses toward 1 for those draws, which matches Nthai's interval ends at
  1.0.

**Change A: low-temperature suppression of the climacteric switch** (primary; 2 new parameters).
- **Form.** Multiply kclim (and optionally Vmax) by a Sharpe-Schoolfield-type low-temperature inactivation term:
  s_L(T) = 1 / (1 + exp[(ΔH_L/R)(1/T − 1/T_L)]).
  - s_L ≈ 1 above about 12 C, so the 10-20 C behaviour and Gwanpua's calibration are untouched.
  - It cuts the gain at 5 C, so the gain falls below the diffusive loss there. The autocatalytic loop is then off
    during the hold.
- **Slow pre-climacteric ageing.** Add a separate slow term to the ripening state, df/dt += k_age(T)·(1−f), with its
  own Arrhenius (for example Ea_age fitted). This lets f creep forward at a stable rate during the hold instead of
  relying on the near-zero gas-loop difference.
- **Parameters:**
  - T_L and ΔH_L, or k_age,ref and Ea_age.
  - Fit with Eaks 1983: the 2-week advances at 0, 5 and 10 C, plus the unchanged peak height after 2 weeks.
  - Keep the Gwanpua 5/10/20 C calibration data as a constraint.
  - That gives 3 timing points for 2 parameters. Use strong priors: T_L between 6 and 10 C, from the cold-break evidence
    in Q1.
- **Expected effect:**
  - removes the bimodal "ripens in storage" draws;
  - post-hold ratios then reflect normal ripening sensitivity;
  - should also help failure 3 (cold side too weak).
- **Overfitting risk:** moderate. It touches only T < about 12 C, and it is testable on Hopkirk 1990 and 1992 (unseen),
  Lemmer, and Arpaia 1993.

**Change B: per-batch biological age (BSF analogue) instead of a fixed f0 = 0.24** (0 new structural parameters; 1
hierarchical variance).
- **Form.** f0 (and optionally the enzyme pool starts) drawn per data set from a population distribution, logit f0 ~
  N(μ, τ²). This is Hernández's E0 and the Tijskens BSF in Gwanpua coordinates (the earlier note's B0).
- **Fit.** μ is fixed at the Gwanpua value. τ comes from between-data-set spread of days to ripe at 20 C without
  storage (Xavier, Erickson, Nthai, Hopkirk controls), estimated leave-one-data-set-out.
- **Expected effect:** honest intervals for storage outcomes (failure 4 overlap). It does not fix the knife-edge by
  itself.

**Change C: chilling-capacity state for long holds** (2-3 parameters; already specified as B1 in the earlier note).
- **Form.** A in [0, 1], dA/dt = −k_d(T)·A with negative E_d (Tijskens). Alternatively, a dose-response on time or
  degree-days below T_c ≈ 7 C. Multiply Vmax (ethylene-forming capacity, ACO-limited) by A.
- **Fit.** Eaks 1983 4- and 6-week curves (peak suppression, delayed softening).
- **Relevance to failure 2:** small for 10-d holds, possibly relevant for 28 d at 5.5 C. Add only if A alone leaves
  post-28-d residuals.
- **Risk:** identifiability (about 10 Eaks curves).

**Change D: sampling check, not a model change.**
- **Check the draws.** Confirm that the Monte Carlo draws use the joint posterior or covariance of (Vmax, kclim, kdiff),
  not independent marginals. The 20 C calibration constrains the difference gain − loss far better than each term.
  Independent draws would exaggerate the spread of r at 5.5 C and so the share of "ripened in storage" draws.
- **Diagnostic.** Report the distribution of r(5.5 C) across draws and the share with r·28 d > ln(10⁴).

**Test design for any of A-C:**
- Preregister the form and priors.
- Fit on Eaks 1983 plus the Gwanpua calibration only.
- Score leave-one-data-set-out on the 6 post-storage clean points (Hopkirk 1991, Nthai). Primary metric: the post-hold
  implied Q10 bias and the share of draws ripening during the hold.
- Then run one untouched test on Hopkirk 1992, digitised only after freezing.
- Also run the additivity diagnostic (Q3) as a model-free check.

### Gaps
- Gwanpua's own 5 C calibration runs should be re-checked to see why Ea 59 kJ/mol fit there. Possibilities: exogenous
  ethylene in those treatments, a short duration, or responses dominated by applied ethylene. I did not re-open the
  paper.
- The take-off arithmetic is a linearisation at f ≈ 0.24. It ignores the chamber gas and the change in f(1−f), so it
  should be confirmed by simulation. No code was run, as instructed.
- I found no published avocado fit of a Sharpe-Schoolfield or cold-break Arrhenius term for ripening. The form is
  standard in insect and microbial kinetics but was not opened this session, so it is uncited here. The between-batch
  and heat-suppression researchers may have sources.
