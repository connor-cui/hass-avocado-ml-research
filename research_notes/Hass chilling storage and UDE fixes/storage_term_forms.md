# Candidate storage-temperature terms for the Gwanpua Hass ethylene ODE: forms, parameter counts, data and validation

AI-written research notes (Claude), 12 Dec 2026. No project code was run, and nothing was downloaded. Arithmetic
marked "hand arithmetic" was done from the numbers quoted and has not been checked in code.

**Builds on, does not repeat:**
- `research_notes/Hass temperature model refinements/cold_storage_history.md`: Eaks 1983 relative rates, the
  take-off knife-edge, changes A-D, the Tijskens keeping-quality equations.
- `new_transfer_methods.md`: post-storage base temperature Tb_s.
- `heat_suppression.md`: Sharpe-Schoolfield high-T form, Ratkowsky 1982/1983, O'Neill, Yan & Hunt, Kontopoulos 2024.
- `research_notes/Research-ready Hass cold storage/storage_models_and_novelty.md`: B0/B1 baselines, the Tijskens
  cucumber negative-Ea damage state, Hass chilling threshold, ACO-limited loss.

**Verification tags:**
- [full]: the passage was read in the fetched page.
- [abstract]: an abstract or index record was read.
- [snippet]: search-engine summary only. Treat as unverified.
- [prior note]: taken from the project notes listed above, which record their own verification level.

**Blind-test protection.** None of the three sealed sources was opened or searched for: Dixon/Elmsly et al. 2008
NZAGA ARR 8, the Rodriguez Alarcon 2021 thesis, and Vazquez-Lopez et al. 2022 Agrociencia 56(4). None turned up in
any result list. No Hass storage-outcome numbers from unseen sources were read.

**Blocked or failed sources** (no bot checks were bypassed):
- `pmc.ncbi.nlm.nih.gov/articles/PMC7242362`: browser-verification page.
- `nature.com/articles/s41598-020-65275-8`: redirect to a login (idp.nature.com), not followed.
- `ishs.org/ishs-article/909_88/`: "unable to verify domain" in the fetch tool.
- `doaj.org` record for Ciptaningtyas 2022: HTTP 403.

**How the target error is read here.** Errors are taken as (observed storage effect) minus (Arrhenius-only predicted
storage effect), as a function of storage temperature Ts:

| Storage temperature | What the model gets wrong | Correction needed |
|---|---|---|
| 0-2 C | Wrong sign: Arrhenius predicts a small advance, fruit are actually delayed or damaged | Negative |
| 4-7 C | Too weak: the real advance or stimulation is larger than predicted | Positive |
| ≥ 8 C | Too strong: Arrhenius over-predicts the advance | Negative |

So the correction pattern is "−, +, −" across Ts. That is a band-pass shape, which no monotone multiplier can
produce.

There is a tension to flag. In the prior note, Eaks 1983 implies that Arrhenius *over*-predicts development at 5 C:
0.14 observed vs 0.27 modelled, relative to 20 C. That is the opposite of "too weak at 4-7 C". The caller's error
pattern may therefore be data-set-specific, or may involve storage duration (2 wk vs 4-6 wk). This should be checked
before any term is fitted.

---

## Q1. Chilling-accumulation (cold-requirement / chill-unit) models: equations and evidence

### Takeaway
No postharvest climacteric-fruit model that writes chilling accumulation as an explicit ODE state was found in open
sources.
- **What does exist for postharvest fruit:**
  - pear conditioning-time regressions (polynomial or linear in harvest maturity);
  - per-temperature conditioning durations for d'Anjou and Comice;
  - kiwifruit evidence that low temperature drives ripening without ethylene.
- **Where explicit chill-accumulation equations come from:** dormancy models, mainly the Utah chill-unit model
  (piecewise band weights, with warm-temperature negation) and the Fishman Dynamic model.
- **Why the Utah form matters here:** its band weights are exactly the "−/0, +, −" shape the error pattern needs.
- **What the pear data add:** conditioning effectiveness *rises* from −0.5 to 10 C. So the stimulating band is
  species-specific, and it is not necessarily centred near 5 C.

### Cited Findings
**Pear (d'Anjou, Comice, Bosc): conditioning duration versus temperature**
- **Durations needed at each temperature** (Sugar & Einhorn, ISHS abstract). For fruit harvested at first maturity:

  | Cultivar (firmness at harvest) | −0.5 C | 5 C | 10 C |
  |---|---|---|---|
  | d'Anjou (< 67 N) | 60 d | ~30 d | ~18 d |
  | Comice (< 58 N) | 30 d | ~18 d | ~12 d |

  [snippet] — [ISHS 945_40 via search](https://ishs.org/ishs-article/945_40/)
- **Sugar & Einhorn 2011, PBT 60:121-124.** d'Anjou harvested weekly for 5 weeks and conditioned at −0.5, 5 or 10 C
  for 10-60 d. Ripening capacity was judged by softening after 7 d at 20 C. About 60 d at −0.5 C were needed at first
  maturity, the requirement fell with later harvest, and later-harvested fruit at 10 C needed under 10 d. [snippet] —
  [PHTnet mirror](https://www.phtnet.org/research/download/pdf/ml126.pdf);
  [ISHS 909_88](https://ishs.org/ishs-article/909_88/)
- **Exogenous ethylene partly substitutes for conditioning** (same group). After 24 h of 100 ml/L ethylene, fruit
  still needed about 7 more days at 10 C. After 48 h they needed about 4 days, and after 72 h none. [snippet] —
  [ISHS 909_88](https://ishs.org/ishs-article/909_88/)
- **Sugar & Basile 2009, PBT 51:278-280, Comice and Bosc at −1 C only.** Second-order polynomials linked
  conditioning duration to firmness after 7 d at 20 C. They also report "a linear relationship" between days after
  maturity at harvest and the conditioning days required. The abstract gives no independent validation. [abstract] —
  [AGRIS](https://agris.fao.org/search/en/records/65dfe6994c5aef494fe677df)
- **Gerasopoulos & Richardson 1997, d'Anjou held at −1 C.** Immature or mature fruit needed 55 d, and overmature fruit
  40 d. CaCl2 sprays raised the requirement by at least 15 d. A USDA handbook says the chilling duration "varies with
  storage temperature", citing Gerasopoulos & Richardson 1995 and Sfakiotakis & Dilley 1974. [snippet] —
  [Unibo index](https://acnpsearch.tweb-dev.unibo.it/singlejournalindex/8909095);
  [USDA HB66 pear](https://webarchive.library.unt.edu/eot2008/20090305020046/http:/www.ba.ars.usda.gov/hb66/107pear.pdf)
- **Cultivar requirements at 0 C:** Bartlett 15 d, Comice 30 d, d'Anjou 60 d. Conditioning is done at 0-15 C, and
  warmer conditioning shortens the requirement. The source cited is Villalobos-Acuña & Mitcham 2008, "Ripening of
  European pears: the chilling dilemma", PBT 49:187-200. [snippet] — [search summary, MDPI Foods 12:466](https://mdpi.com/2304-8158/12/3/466);
  [PMC7242362 search summary](https://pmc.ncbi.nlm.nih.gov/articles/PMC7242362)

**Kiwifruit: low-temperature ripening without ethylene**
- **Mitalo et al. 2019** (Front Plant Sci 10:888, 'Kosui'; only 5 C and 22 C tested, up to 49 d):
  - At 5 C, firmness fell from 73 N to 24 N by day 21 and to 3 N by day 49.
  - At 22 C, firmness fell only to 45 N and then stopped changing.
  - AcPG and AcEXP1 rose steadily at 5 C but not at 22 C.
  - Ethylene was undetectable at both temperatures.
  - No threshold temperature was identified.

  [full] — [Frontiers](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2019.00888/full)
- **Sanuki Gold** (Mworia/Asiche line of work): repeated 1-MCP treatments did not inhibit the changes during
  low-temperature storage. Asiche et al. 2018 found 1058 ripening-related genes up-regulated by low temperature and 2742
  by propylene. Some authors argue that very low ethylene (0.01 µL/L) could still act. [snippet] —
  [BMC Plant Biol 2018](https://link.springer.com/article/10.1186/s12870-018-1264-y);
  [PMC5863462](https://pmc.ncbi.nlm.nih.gov/articles/PMC5863462)

**Avocado: chilling stimulates the ethylene pathway**
- **Hershkovitz et al. 2009,** J Plant Physiol 166:1855-1862, 'Arad', in-orchard chilling on nights of −6 to −3 C:
  - "dramatic induction of fruit ripening";
  - PaACS1, PaACS2 and PaACO highly expressed at harvest, and receptors PaETR and PaERS1 about 25-fold;
  - membrane damage and faster softening.

  [snippet, AGRIS abstract summary] — [AGRIS](https://agris.fao.org/search/fr/records/65df1182b766d82b18001bfc);
  [HUJI](https://cris.huji.ac.il/en/publications/induction-of-ethylene-in-avocado-fruit-in-response-to-chilling-st/)

**Apple: cold and ethylene share regulators**
- **Tacken et al. 2010,** Plant Physiol 153:294. 0.5 C storage for 4 weeks; a section heading states that "cold alone
  is sufficient to induce apple fruit softening". A later paper places MdCBF2 and MdEIL2 on the MdPG1 promoter. Cold
  and ethylene act through shared transcription factors. [snippet] — [OUP](https://academic.oup.com/plphys/article/153/1/294/6108523)

**Dormancy chill models: the explicit band-weight equations**
- **Utah model** (Richardson, Seeley & Walker 1974, HortScience 9:331-332): chill units accumulate hourly with weights
  by band, and warm hours negate chilling. [abstract, documentation] —
  [chillR Utah_Model](https://search.r-project.org/CRAN/refmans/chillR/html/Utah_Model.html)
  - UC Davis weights per hour, with an approximate °C conversion (hand arithmetic):

    | Band (°F) | Band (approx. °C) | Weight |
    |---|---|---|
    | < 34 | < 1.1 | 0 |
    | 35-36 | 1.7-2.2 | 0.5 |
    | 37-48 | 2.8-8.9 | 1.0 |
    | 49-54 | 9.4-12.2 | 0.5 |
    | 55-60 | 12.8-15.6 | 0 |
    | 61-65 | 16.1-18.3 | −0.5 |
    | > 65 | > 18.3 | −1.0 |

    [snippet] — [UC ANR chill calculator](https://ucanr.edu/chillcalc); [UC Fruit & Nut](https://fruitsandnuts.ucdavis.edu/about-chilling-hours-units-and-portions)
- **Dynamic model** (Fishman et al. 1987):
  - Two steps: a reversible intermediate, which warm temperature can destroy, is fixed into permanent "chill portions".
  - Once fixed, chill is not annulled by heat.
  - The chillR package recommends it over Utah, especially in warm climates. Allan (1999) found it explained
    rest-breaking better than the Utah model where winters are mild.
  - Implementations differ in their effective windows: one gives −2.1 to 5.5 C with no accumulation at 13-16 C;
    another gives 7 C and 14-16 C.

  [snippet] — [ChillModels CRAN](https://cran.r-project.org/web/packages/ChillModels/refman/ChillModels.html);
  [UC ANR chill models](https://ucanr.edu/node/128174); [UC ANR PDF](https://ucanr.edu/sites/fruitandnut/files/67017.pdf)
- **Pear flowering chill requirements** (16 cultivars incl. Beurré d'Anjou): 43.9-49.2 Chill Portions, 1027-1163 Utah
  units and 719-774 chilling hours. This is preharvest flowering, not ripening competence. [snippet] —
  [Agronomy 13:518](https://www.mdpi.com/2073-4395/13/2/518)

### Inferences
- **Pear conditioning effectiveness by temperature** (hand arithmetic). Per-day effectiveness relative to −0.5 C is:

  | Cultivar | −0.5 C | 5 C | 10 C |
  |---|---|---|---|
  | d'Anjou | 1 | ≈ 2 | ≈ 3.3 |
  | Comice | 1 | ≈ 1.7 | ≈ 2.5 |

  - d'Anjou's 60/18 ratio over −0.5→10 C implies an apparent Ea ≈ R·ln(3.33)/(1/272.65 − 1/283.15) ≈ 74 kJ/mol.
  - So in pear the competence process looks Arrhenius-like across 0-10 C. It must fall to near zero at ripening
    temperatures, since pears fail to ripen at 20 C without conditioning.
  - That implies a bell shape with its optimum somewhere above 10 C. It is **not** a 5 C-centred band.
- **Generic chill-competence state** (written here as a proposal; the band weights follow Utah):
  - C' = w(T), and the competence multiplier on kclim or Vmax is (1 + a·C), or capped as 1 + a·(1 − e^(−C/C*)).
  - This gives a duration-dependent effect, which a static Arrhenius change cannot give.
  - Free parameters:
    - 1 (a) if w(T) is fixed a priori;
    - 2 with a cap C*, or with one band edge fitted.
- **Kiwifruit's 5 C > 22 C softening** is a rate that increases as temperature falls: a negative-Ea or low-centred bell
  response. It is direct evidence that a cold-induced developmental rate can exist alongside the normal Arrhenius one.
  There are only 2 temperatures, so the shape is unknown.
- **Analogue status.** The pear and kiwifruit cold requirements are about ripening *competence*. Hass has no obligate
  chilling requirement. In Hass, the only evidence of stimulation is the Hershkovitz in-orchard chilling (freezing
  nights, cultivar 'Arad') and the earlier ethylene peak after 2 wk at 0-5 C in Eaks [prior note]. A
  stimulation term for Hass is therefore a hypothesis, not an established mechanism.

### Gaps
- No ODE-form chilling-accumulation model for postharvest pear, kiwifruit, banana or mango ripening competence with
  validation statistics was found. The Villalobos-Acuña & Mitcham 2008 review text, which might contain one, could not
  be opened; the PMC citing review was bot-blocked.
- No mango or banana model was found that maps storage-temperature dose to faster *subsequent* ripening. Banana and
  mango chilling work is about injury thresholds. A USDA review notes the minimum time-temperature combination for
  chilling injury is not clearly identified in several tropical fruits [snippet] —
  [Banana CTT, PMC9515583](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9515583/);
  [Mango chilling report](https://mango.org/wp-content/uploads/2017/10/Chilling_Injury_Final_Report_Eng.pdf).
- The 'Hayward' kiwifruit low-temperature threshold (where cold-induced softening starts) was not found.

---

## Q2. Non-Arrhenius low-temperature forms (square root, degree-day, piecewise/bell, keeping-quality, biological age)

### Takeaway
Every standard non-Arrhenius *rate* form is monotone over 0-12 C: Ratkowsky √, degree-day with base temperature,
Sharpe-Schoolfield low-T inactivation, and Tijskens two-process keeping quality. Relative to Arrhenius, each pushes
the 0-12 C correction in **one** direction, or in one direction growing toward the cold end. None of them alone gives
the "−, +, −" band pattern.

There are only two ways to get non-monotone band behaviour in 1-2 parameters:
1. **A sum of two opposing processes**, each with its own temperature response. Examples are Tijskens's chilling
   (negative Ea) plus Arrhenius ageing, or stimulation plus damage.
2. **A fixed-shape band weight**, Utah-like.

Biological-age / physiological-time models (Hertog) handle variable temperature by integrating rates. They add no new
temperature shape.

### Cited Findings
**Ratkowsky square-root and degree-day forms**
- The 1982 sub-optimal form √r = b(T − T0) has 2 parameters. The 1983 form adds Tmax and c (4 parameters). The
  originals report that Arrhenius plots for bacteria are curved. [prior note, abstract] — [heat_suppression.md Q2](../Hass%20temperature%20model%20refinements/heat_suppression.md)
- No application of a Ratkowsky √ model to fruit ripening rate was found.
  - Nearest evidence: sapote mamey ripening rate increased steadily with temperature, while Q10 *decreased* with
    rising temperature. That is curvature in the direction a √ or degree-day form produces.

  [snippet] — [Díaz-Pérez et al. 2003 record](https://ipn.elsevierpure.com/en/publications/modeling-the-ripening-of-sapote-mamey-pouteria-sapota-jacq-he-moo)
- Postharvest thermal time: grapefruit decay is modelled with thermal time above 0 C, and chilling injury with thermal
  time below 10 C. No independent validation was described. [prior note, abstract] —
  [Zhang et al. 2024](https://agris.fao.org/search/en/records/6759780fc7a957febdf7eb41)

**Sharpe-Schoolfield full form (low- and high-T inactivation)**
- The equation is

  rate = r_tref·exp[−(e/k)(1/T − 1/Tref)] / (1 + exp[(e_l/k)(1/T_l − 1/T)] + exp[(e_h/k)(1/T_h − 1/T)])

  - Six estimated parameters (r_tref, e, e_l, T_l, e_h, T_h), with Tref fixed.
  - The package calls it "easy to fit", but its example shows large standard errors for r_tref, e and e_h.
  - The documentation writes T_l and T_h without the +273.15 conversion; check the code.

  [full, documentation] — [rTPC sharpeschoolfull_1981](https://padpadpadpad.github.io/rTPC/reference/sharpeschoolfull_1981.html)
- The low-T term alone, as a multiplier 1/(1 + exp[(e_l/k)(1/T_l − 1/T)]), is monotone: suppression grows as T falls
  below T_l. [inference from the equation above]

**Tijskens keeping-quality and chilling processes**
- **Tijskens & Polderdijk 1996,** Agric Syst 51:431-452:
  - keeping quality is inversely proportional to the *sum* of the rates of the limiting quality-loss processes;
  - chilling injury, initial quality and acceptance limits are included;
  - validated against about 60 fruit and vegetable species over a wide temperature range (tabulated keeping-quality
    data, not independent experiments).

  [abstract] — [IDEAS/RePEc](https://ideas.repec.org/a/eee/agisys/v51y1996i4p431-452.html);
  [IIR record](https://iifiir.org/en/fridoc/a-generic-model-on-keeping-quality-of-horticultural-products-including-13793)
- The thesis version:
  - KQ = KQref / Σ_i k_ref,i·exp[(Ea_i/R)(1/Tref − 1/T)];
  - chilling-sensitive products get a second process whose rate rises as T falls (negative Ea);
  - under dynamic conditions the summed rates are integrated over time.

  [prior note, full] — [Tijskens 2004 thesis, edepot 121554](https://edepot.wur.nl/121554)

**Biological age / physiological time (Hertog)**
- **Hertog et al. 2004** (PBT): biological age is a random variable. Tomatoes of 3 cultivars were held at 12, 15 and
  18 C to build a probabilistic kinetic model. [snippet] —
  [CAS katalog record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........4cb6a6d8162093cdf958560b09c4cb7b)
- **Hertog, Lammertyn, Scheerlinck & Nicolaï 2007** (PBT 43): real time is converted into physiological time to handle
  dynamic temperature, combined with a multivariate stochastic model. It was tested on tomato colour under dynamic
  temperature. [snippet] — [KU Leuven Lirias](https://lirias.kuleuven.be/1090377)
- **Hass state-carrying model** (Hernández et al.): one Arrhenius set fits 5 C storage and 20 C shelf life, with
  R²adj 0.876 at batch level. [prior note, full preprint] — [CI²MA pp20-30](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf)

**Time-temperature-tolerance (TTT)**
- TTT assumes additive loss of keeping quality over time: the van Beek / Labuza technique cited inside Tijskens
  ch. 13. [prior note, full] — [Tijskens 2004](https://edepot.wur.nl/121554)
- No separate open TTT source with a fruit-specific non-monotone temperature function was found.

### Inferences
**How each form departs from Arrhenius over 0-12 C:**

| Form | Shape of correction vs Arrhenius | Can give "−, +, −"? |
|---|---|---|
| Ratkowsky √ / degree-day (Tb or T0) | Rate → 0 at T0 or Tb. Steeper cold-side fall. **Negative** correction growing toward the cold end | No; at best "−, −, ~0" |
| Sharpe-Schoolfield low-T multiplier | Same direction (negative, growing as T falls), with a sigmoidal step at T_l | No |
| Post-storage base temperature Tb_s (`new_transfer_methods.md`) | Changes the *ripening-phase* response, not the storage-phase effect | Acts on a different axis |
| Tijskens two-process (chilling process, negative Ea) | Adds a **cold-growing** process. For ripening, this process opposes ripening (damage). Negative correction growing toward 0 C, ≈ 0 above about 8-10 C | Gives the 0-2 C sign flip only |
| Biological-age / physiological time | Same rate shape as its kinetics; history enters by integration | No new shape |

**What does give "−, +, −":** a sum of two opposing terms. One example:
- a stimulation term with a bell or band weight peaking at 4-7 C (positive);
- a damage term with negative Ea (strongly negative at 0-2 C);
- a reduced base rate above about 8 C (negative).

A Utah-type piecewise weight does this with fixed band edges.

**Parameter counts:**

| Form | Extra parameters | Notes |
|---|---|---|
| Ratkowsky √ | 2 (b, T0) | Replaces Arrhenius, so it does not nest Gwanpua |
| Degree-day | 1 (Tb) for fixed exponent | |
| Sharpe-Schoolfield low-T | +2 (e_l, T_l) | e_l poorly identified, per the rTPC example |
| Tijskens chilling process | +2 (k_ref,2, Ea_2 < 0) | |
| Utah-type state, fixed bands | +1 (amplitude) | |
| Two-process stimulation + damage | +3-4 | |

### Gaps
- No open source applies Ratkowsky, degree-day or Sharpe-Schoolfield low-T forms to post-storage *ripening* of a
  climacteric fruit with held-out validation. Searches: "square root Ratkowsky model fruit ripening rate temperature
  postharvest banana OR tomato OR mango"; "chilling injury model storage temperature duration threshold degree hours
  OR chilling units tomato OR mango OR banana subsequent ripening delay".
- The Tijskens & Polderdijk Table 13-3 negative-Ea values are still unreadable (see the prior note).
- The Hertog 2007 equations for the physiological-time transform were not read (snippet only).

---

## Q3. Avocado-specific time-temperature / shelf-life models

### Takeaway
The open avocado models all use plain Arrhenius scaling, with history carried by states:
- Gwanpua 2018: 5/10/20 C calibration;
- Hernández/Hertog 2021: storage at 5 C, then shelf life at 20 C, with batch biological age;
- Hertog-family 1-MCP model (Ochoa-Ascencio 2009);
- an Arrhenius-logistic firmness/colour model with a 12 C shelf-life estimate.

None of them includes a chilling-stimulation, chilling-damage or band-weighted storage term. The Wageningen WFBR
avocado model is proprietary. No Undurraga or Gamble avocado time-temperature *model* was found.

### Cited Findings
- **Gwanpua, Qian & East 2018:** Arrhenius rate constants calibrated at 5, 10 and 20 C, with exogenous ethylene and
  time. [snippet] — [CAS katalog record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........22cf99b3a583f2d12a4558f2d4428872);
  structure [prior note, code]
- **Hernández et al. 2021** (PBT 174:111457; 24 Chilean batches, 30 d at 5 C in air or CA, then 20 C):
  - explained 87.6% of variation at batch level and 93.5% at individual-fruit level;
  - Monte Carlo runs say storage temperature matters more than CA for firmness;
  - fruit-level E0 is "biological age";
  - no separate test set was described in the preprint read earlier.

  [snippet + prior note, full preprint] — [CI²MA pp20-30](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf)
- **Unnamed Hass study:** a logistic firmness and a* model with Arrhenius temperature terms, fitted to several storage
  temperatures. Shelf life at 12 C was estimated at 28 ± 3.1 d. Authors were not confirmed from the snippet.
  [snippet] — [search result, ISHS 1327_75](https://ishs.org/ishs-article/1327_75/);
  [UNITE eprint](https://eprints.unite.edu.mk/1666/1/IJFTN%202024%2C%20FINAL-9-16.pdf)
- **Wageningen work:**
  - Ready-to-eat avocado shelf life was 3-6 d longer at 8 C than at 18 C.
  - Softening was "almost completely stopped" at 7 C, reversibly.
  - The WFBR ripening model is intellectual property and not published.

  [snippet; prior note, full] — [WUR factsheet GC28](https://wur.nl/nl/show/Factsheet-GC28-Effects-of-temperature-on-Avocado.htm);
  [Woltering & Paillart 2019](https://edepot.wur.nl/503785)
- **Hertog-family 1-MCP model for Hass** (Ochoa-Ascencio, Hertog & Nicolaï 2009): enzyme framework with Monte Carlo
  fruit variation, explaining >95% of individual-fruit variation. [prior note, abstract]

### Inferences
- **Hernández is the most relevant precedent.** It shows that, for 30 d at 5 C in air, plain Arrhenius plus a carried
  enzyme state fits without any chilling term. Any added storage term should therefore vanish, or nearly vanish, at
  about 5 C for 30 d. Alternatively, it must be shown to improve on a Hernández-type fit.
  - This mildly contradicts the caller's "too weak at 4-7 C".
  - It suggests that part of the 4-7 C error may come from the Gwanpua take-off knife-edge (prior note Q4), not from
    missing biology.
- **No avocado precedent exists for a non-monotone storage-temperature term.** Proposing one is novel but unsupported
  by avocado data beyond Eaks 1983 and Hershkovitz 2009.

### Gaps
- No open avocado time-temperature models by Undurraga, Gamble, or Wedding were found. No later Gwanpua storage
  follow-up was found either. Searched: "avocado shelf life model storage temperature time firmness Arrhenius Undurraga
  OR Gamble OR Ochoa-Ascencio".
- Hernández's batch-variation parameters were not re-read this pass; they are in the prior note.

---

## Q4. Parameter count, identifiability with sparse data, and independent validation

### Takeaway
With a handful of storage temperatures × durations, only forms with a **fixed temperature shape and 1 fitted
amplitude** (2 at most) are identifiable. Shape parameters need at least 2 distinct storage temperatures per band
they control:
- band edges;
- T_l;
- activation energies of the low-T process.

Independent validation is rare in the sources:

| Model | Validation reported | Tag |
|---|---|---|
| Hertog-group kiwifruit softening model | 0 C fruit from 70 grower lines (>99% variation explained), plus a literature check under dynamic temperature | [snippet] |
| Yan & Hunt cardinal model | "highly predictive" on one independent maize set | [prior note] |
| Pear, Hass and Tijskens models | Fit statistics or table agreement only | — |

### Cited Findings
- **Hertog-group kiwifruit softening model** (citation given in snippets as PBT 121:143-150; year unclear, possibly
  2016):
  - explained 97% of variation;
  - kinetic parameters appeared generic across 14 grower lines;
  - validated on fruit at 0 C, with >99% of variation explained for each of 70 grower lines;
  - also checked against literature "Kiwistart" shipping data under dynamic temperature and ethylene.
  - The exact citation could not be confirmed.

  [snippet] — [ResearchPortal.be record](https://researchportal.be/nl/node/4977952)
- **Massey kiwifruit thesis model:**
  - MAE 0.8-2.1 N under fluctuating temperatures and cooling profiles;
  - but MAE 20.8 N in the rapid and 8.0 N in the gradual softening phase, because of an unpredicted initial lag;
  - fixing initial cell-wall firmness across maturities and grower lines improved prediction.

  [snippet] — [Massey MRO 10179/12434](https://mro.massey.ac.nz/handle/10179/12434)
- **Pear conditioning models:** polynomial and linear regressions for conditioning time. No independent validation is
  given in the abstracts. [abstract] — [Sugar & Basile 2009](https://agris.fao.org/search/en/records/65dfe6994c5aef494fe677df)
- **Utah vs Dynamic chill models:** Utah performs poorly in warm-winter climates, and the Dynamic model is preferred.
  This is evidence that a fixed-band chill model can fail to transfer across climates. [snippet] —
  [UC Fruit & Nut](https://fruitsandnuts.ucdavis.edu/about-chilling-hours-units-and-portions);
  [ChillModels](https://cran.r-project.org/web/packages/ChillModels/refman/ChillModels.html)
- **Sharpe-Schoolfield:** inactivation energies are poorly constrained even with many temperatures, while threshold
  temperatures are tighter. [full, documentation] — [rTPC full SS](https://padpadpadpad.github.io/rTPC/reference/sharpeschoolfull_1981.html);
  [prior note: high-T example]
- **Kontopoulos et al. 2024:** fit only when the number of parameters is below the number of distinct temperatures;
  optima need points on both sides. [prior note] — [PMC11473535](https://pmc.ncbi.nlm.nih.gov/articles/PMC11473535/)
- **Tijskens & Polderdijk:** validated on about 60 products over wide temperature ranges, using literature
  keeping-quality tables. [abstract] — [IDEAS](https://ideas.repec.org/a/eee/agisys/v51y1996i4p431-452.html)

### Inferences
**Identifiability with, say, 4-6 storage temperatures × 2-3 durations:**

| Form | Extra params | Identifiable? |
|---|---|---|
| Fixed-band chill state, amplitude a only | 1 | Yes |
| Plus a cap C* | 2 | Needs ≥ 2 durations at one temperature |
| Fitted band edges | +1-2 | Need ≥ 2 temperatures straddling each edge, which 0/2/5/7/10 C barely provides |
| Tijskens damage (k_ref,2, Ea_2) | 2 | Ea_2 identifiable only with ≥ 2 temperatures at 0-3 C; otherwise fix Ea_2 or tie it to a threshold |
| Sharpe-Schoolfield low-T | 2 | e_l not identifiable; fix it |
| Full stimulation + damage | 3-4 | Not identifiable from this design |

- **Durations matter as much as temperatures.** A state-based term predicts that the effect grows with time; a
  static multiplier does not. Having at least 2 durations at one or more temperatures is what discriminates between
  them.
- **Validation design.** Leave-one-storage-temperature-out and leave-one-data-set-out, consistent with the earlier
  notes. Report the fitted amplitude per fold. Band shapes should be fixed **before** looking at held-out errors,
  because the "−, +, −" pattern was itself found by inspecting residuals.

### Gaps
- None of the opened sources validates a storage-temperature term for *post-storage* climacteric ripening on an
  independent data set.
- The kiwifruit PBT model's exact citation and equations were not obtained.

---

## Q5. Which single form best matches the "−, +, −" error pattern, and its simplest parameterisation

### Takeaway
No single *rate-scaling* form (Ratkowsky, degree-day, Sharpe-Schoolfield, Q10 change) can match the pattern, because
each is monotone in its correction over 0-12 C.

**Best single match: a chill-accumulation state with a fixed band-pass weight** (Utah-type), entering the climacteric
switch or ethylene capacity. In its simplest form, **one fitted amplitude** sets the size, and the weight shape is
fixed a priori:
- negative at 0-2 C (chilling damage);
- positive at about 3-7 C;
- negative at about 8-12 C.

A 2-parameter version adds the centre temperature, or a damage weight ratio. It is supported by:
- **analogy:** dormancy chill models; pear conditioning; kiwifruit and apple cold-induced softening;
- **avocado mechanism, partially:** Hershkovitz chilling induction; Eaks's early peak after 2 wk at 0-5 C and damage
  after 4-6 wk.

It has no avocado validation, and the Hernández 5 C fit argues that the positive band may be small.

### Cited Findings
- **Utah band weights** are 0 (< 1.1 C), 0.5, 1.0 (2.8-8.9 C), 0.5, 0, then −0.5 and −1 at warm temperatures. They
  are a published precedent for a piecewise-linear, sign-changing temperature weight in an accumulated state. [snippet] —
  [UC ANR chillcalc](https://ucanr.edu/chillcalc)
- **Opposing low-temperature processes coexist in fruit:**
  - cold-induced softening without ethylene (kiwifruit at 5 C vs 22 C) [full] —
    [Mitalo 2019](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2019.00888/full);
  - cold induction of ethylene genes in avocado [snippet] — [Hershkovitz 2009](https://agris.fao.org/search/fr/records/65df1182b766d82b18001bfc);
  - chilling damage with negative-Ea kinetics (Tijskens) [prior note, full] — [Tijskens 2004](https://edepot.wur.nl/121554).
- **Pear conditioning effectiveness rises from −0.5 to 10 C** (d'Anjou 60 → ~30 → ~18 d). In pear the positive band
  extends to at least 10 C. [snippet] — [ISHS 945_40](https://ishs.org/ishs-article/945_40/)
- **In Hass, the earlier ethylene peak after 2 wk at 5 or 0 C coexists with peak suppression after 4-6 wk** (Eaks
  1983). [prior note, full] — [Eaks 1983](https://www.avocadosource.com/Journals/HortScience/HortSci_1983_18_PG_235-237.pdf)

### Inferences (proposed forms; written here, not copied from a source)

**Candidate catalogue for the single added term:**

| # | Term | Equation (added to Gwanpua) | Extra params | Data it was fitted to (in source) | Extrapolation / validation | Matches "−, +, −"? |
|---|---|---|---|---|---|---|
| 1 | Arrhenius only (baseline) | k(T) = k_ref·exp[−Ea/R(1/T − 1/Tref)] | 0 | Gwanpua 5/10/20 C | One batch | No |
| 2 | Sharpe-Schoolfield low-T multiplier | k·1/(1 + exp[(e_l/k_B)(1/T_l − 1/T)]) | 2 (fix e_l → 1) | Insects, microbes, enzymes; not fruit | rTPC: e_l poorly constrained | No (monotone) |
| 3 | Ratkowsky √ or degree-day | k ∝ (T − T0)² or (T − Tb) | 1-2; does not nest | Bacteria; grapefruit decay (thermal time) | No fruit-ripening validation found | No |
| 4 | Tijskens chilling damage state (B1) | A' = −k_d,ref·exp[(E_d/R)(1/Tref − 1/T)]·A with E_d < 0; Vmax·A | 2 | Cucumber, pepper (2-12 C, then 20 C) | Table agreement only | Only the 0-2 C part |
| 5 | Tijskens two-process keeping quality | Σ rates: Arrhenius + negative-Ea process | 2 | About 60 products (KQ tables) | Wide range, tables | Only the 0-2 C part |
| 6 | **Chill-unit state, fixed band weight** | C' = w(T); kclim → kclim·(1 + a·C) | **1** (a); 2 with Tc or cap | Shape: dormancy (Utah); idea: pear conditioning | Utah fails in warm climates; no fruit validation | **Yes** |
| 7 | Stimulation + damage (two states) | C' = w_s(T) − w_d(T), w_d Tijskens-type | 3-4 | — | — | Yes, but not identifiable |
| 8 | Static band multiplier (no state) | kclim·exp(a·φ(T)), φ a fixed "Mexican-hat" | 1-2 | — | — | Yes, but no duration dependence |

**Simplest parameterisation of #6** (recommended as the single preregistered arm):
- **Weight.** A smooth band-pass weight: w(T) = exp(−((T − Tc)/h)²) − β for T < T_warm, and w = 0 at ripening
  temperatures (above about 15 C). This keeps exact reduction to Gwanpua with no storage.
  - Fix h ≈ 2.5 C and β ≈ 0.4. Zero crossings are then near Tc ± 2.4 C, giving about 3 and 8 C for Tc = 5.5 C.
  - Fit only a, or a and Tc.
  - Piecewise-linear Utah-style weights (−1 at ≤ 2 C, +1 at 3-7 C, −0.5 at 8-12 C, 0 at ≥ 15 C) are an equivalent,
    more transparent 1-parameter choice.
- **Where it enters.** Multiply kclim (the climacteric switch) by (1 + a·C), bounded below at 0. Alternatively, use
  exp(a·C) for positivity.
  - Kclim is the term the prior note identifies as the knife-edge.
  - Entering on Vmax instead targets ethylene capacity (the ACO-limited loss in `storage_models_and_novelty.md`).
  - Pick one before fitting.
- **Why a state rather than a static multiplier.** Eaks shows that duration flips the sign at 0-5 C: 2 wk advances,
  4-6 wk suppresses. A static T-only multiplier (#8) cannot do that. A state can, partly, if the damage weight
  accumulates.
  - Fully capturing the time-dependent sign flip at one temperature needs #7, which is not identifiable here.
  - State this limitation.
- **Identifiability.** With a fixed shape, a is identifiable from any 2 or more storage temperatures. Tc needs
  temperatures on both sides of the band: at least one each in 0-2, 4-7 and ≥ 8 C.
- **Risks:**
  - (i) The band edges come from the residual pattern itself, so the result is post hoc. Fix the shape from external
    thresholds before fitting:
    - Hass chilling threshold about 4-5 C [prior note];
    - Utah band 2.8-8.9 C.
  - (ii) Hernández's good 5 C fit without a term and Eaks's Arrhenius over-prediction at 5 C both suggest the
    positive band could be an artefact of the take-off knife-edge. Run the knife-edge check (prior note, change D)
    first.
  - (iii) The pear evidence puts the positive band up to 10 C or more. If Hass behaved like pear, the ≥ 8 C correction
    would be positive, not negative. So the ≥ 8 C "too strong" error may need a different explanation, for example the
    base Ea being too high for 8-12 C.
- **Fallback if #6 fails held-out.** Pair #4 (damage only: it fixes the 0-2 C sign) with change A from the prior note,
  where a low-T suppression of kclim fixes ≥ 8 C over-strength. That is 2 + 2 parameters, each with a physiological
  reading. It leaves the 4-7 C under-correction as an honest residual.

### Gaps
- No source fits a band-pass storage-temperature weight to any fruit's post-storage ripening, so #6 is a
  cross-domain transfer of a dormancy-model form.
- Whether Hass ripening after 4-7 C storage is truly faster than Arrhenius predicts is not established in open data
  (Eaks suggests the opposite at 2 wk). The caller's residuals are the only evidence. Unseen candidates (Hopkirk 1990
  series, Arpaia 1993, Lemmer 2005) are listed in the prior note. They were not opened, to keep them blind.
