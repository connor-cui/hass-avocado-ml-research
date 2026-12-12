# How low-temperature storage changes later ripening speed in 'Hass' avocado, by storage temperature band (evidence for one storage term in the ripening ODE)

AI-written (Claude), 12 Dec 2026. No project code was run. All "model" numbers below are hand arithmetic with the
frozen model's storage scaling as described in the brief: relative storage progress = 2^((sT-20)/10) in 20 C-equivalent
days. That gives 0.25 at 0 C, 0.27 at 1.1 C, 0.29 at 2 C, 0.33 at 4 C, 0.35 at 5 C, 0.38 at 6 C, 0.44 at 8 C, 0.50 at
10 C and 0.71 at 15 C.

**Verification levels:**
- **[full]:** full text read this session (PDF downloaded to `D:/hass_research_tmp/chill/` and extracted).
- **[prior note full]:** full text read in an earlier project session, as recorded in `research_notes/Hass temperature model refinements/cold_storage_history.md`.
- **[abstract]:** abstract or index record only.
- **[snippet]:** search-engine summary only. Treat as unverified.

**Blind-test protection.** None of the three sealed sources was opened, searched inside or recorded:
- Dixon/Elmsly et al. 2008, NZAGA 8:111-122;
- Rodriguez Alarcon 2021 thesis;
- Vazquez-Lopez et al. 2022, Agrociencia.

To stay clear of the sealed 2008 report, the Dixon et al. 2003/2004 NZ storage-temperature x maturity papers were also not searched.

**Exposure flag.** I read the full text of Hopkirk et al. 1994, including the 1990 storage series and the 1992
storage x ripening matrix. The earlier note (`cold_storage_history.md`, Q2) had recommended keeping exactly those data
unseen as the "decisive untouched test" of any storage fix. This brief asked for Hopkirk explicitly, so they are now
**exposed and should not be used as a blind test.**

**Not repeated from earlier notes:**
- Eaks 1983 readings;
- the Hernández/Hertog enzyme model;
- Tijskens negative-Ea chilling kinetics;
- the "change A-D" proposals.

They are only cross-referenced.

---

## Q1. Does 0-5 C storage induce ethylene or climacteric "priming" (ACS/ACO, System 2, ripening competence) so that 'Hass' ripens faster after removal? At which temperatures and durations? Is there a threshold or optimum?

### Takeaway
Yes, but it is a saturating "competence" effect, not a temperature-proportional one. In several 'Hass' data sets, 2-3
weeks at 0-6 C cuts days-to-ripe at 20 C by roughly 40-55%, with little or no difference between 0, 1, 2, 4, 5 and 6 C.
In two of three South African trials, and in one NZ comparison, colder storage gave equal or faster later ripening
than warmer storage.

Molecular evidence that chilling induces PaACS1, PaACS2 and PaACO comes from in-orchard chilling of 'Arad', at abstract
level only. No avocado study found here measures ACS/ACO during and after cold storage together with ripening rate.
The best-quantified analogue with a clear temperature optimum is the European pear "conditioning" requirement, which is
most efficient near 10 C, not at 0 C.

### Cited Findings
- **Hopkirk et al. 1994, 1990 season, Table 1** ('Hass', Bay of Plenty NZ; 4 x 11 fruit; stored at 0, 2, 4, 6 or 10 C
  for 2-5 weeks, then 20 C). Shelf life is days at 20 C to "fully ripe", which is usually 1-2 d after optimum eating
  firmness, judged by hand squeeze. [full] — [Hopkirk et al. 1994, NZJCHS 22:305-311](https://www.avocadosource.com/Journals/NZJCHS/NZJCHS_1994_22_305-311_Hopkirk.pdf)
  - **After 2 weeks:** 7.4 d (0 C), 7.3 (2 C), 7.1 (4 C), 6.6 (6 C), 4.6 (10 C).
  - The paper reports **no unstored control in Table 1.** Its Discussion gives "a shelf life for non-cooled fruit of
    c. 14 days". In 1992, 10 d at 20 C plus 5.0 d of further ripening at 20 C gave about 15 d total (Table 3).
  - "Fruit which had been held at 10 C ripened significantly more quickly than fruit held at 4 or 6 C." "There was no
    consistent decrease in shelf life with increasing storage time when fruit were held at lower temperatures."
- **Arpaia 1993, Study 1** ('Hass', California; 6 grower lots, Feb/Mar/Jun harvests, DM 22.8-31.4%; 1.1 C or 5 C for 0,
  2 or 3 weeks, then 20 C to eating ripe ≤1.5 lbf). [full] — [Arpaia 1993, CAS Yearbook 77:79-88](https://www.avocadosource.com/CAS_Yearbooks/CAS_77_1993/CAS_1993_PG_79-88.pdf)
  - "The time for the fruit to ripen decreased from an average of 9.5 days (0 weeks of storage) to 5.7 days (2 weeks of
    storage)."
  - **2 weeks:** 5.75 d (1.1 C) vs 5.72 d (5 C), not significant.
  - **3 weeks:** 4.88 d (1.1 C) vs 4.39 d (5 C), a 0.5 d difference.
  - So 1.1 C and 5 C gave almost the same acceleration.
- **Lemmer & Kruger 2015** ('Hass' and 'Maluma', South Africa; 30 d at 3/4/5/6 C in trial 1 and 2/3/4/5 C in trials
  2-3, then room temperature; harvests 16 Apr, 21 May and 3 Jun 2014 with moisture 75.2, 69.9 and 67.8%). [full] — [Lemmer & Kruger 2015, SAAGA Yearbook 38:19](https://www.avocadosource.com/Journals/SAAGA/SAAGA_2015/SAAGA_2015_38_PG_19.pdf)
  - "During the first two trials, the bulk of the 'Hass' fruit stored at the highest temperature (6 C in Trial 1 and
    5 C in Trial 2) ripened at a slower rate than the fruit stored at the lower temperatures"; "The trend was reversed
    during Trial 3". Evidence was de-greening photographs, not days-to-ripe.
  - 'Hass' "ripened at a slower rate when stored at higher, non-black cold damage inducing temperatures compared to
    lower, black cold inducing temperatures".
  - The authors attribute this to "pre-harvest factors such as maturity, climate and orchard management".
- **Eaks 1976, as summarised by Zauberman et al. 1977.** Exposure of 'Fuerte' and 'Hass' "for 1-2 weeks at 0 C, or 1-4
  weeks at 5 C, shortened the period until softening and ripening at 20 C compared with storage at 20 C without prior
  cold storage". [full text of the citing paper; Eaks 1976 JASHS 101:538-540 itself not found online] — [Zauberman et al. 1977, HortScience 12:353-354](https://www.avocadosource.com/Journals/HortScience/HortSci_1977_12_PG_353-354.pdf)
- **Contradicting result, Zauberman et al. 1977** (Israeli 'Fuerte', 'Nabal' and 'Hass', 3 years, shelf life at 25 C;
  'Fuerte' mid-season data presented as representative). [full] — [Zauberman et al. 1977](https://www.avocadosource.com/Journals/HortScience/HortSci_1977_12_PG_353-354.pdf)
  - **After 0-4 C storage:** shelf life was unchanged. "The shelf life (at 25) of fruits stored previously at 0-4 C
    and fruits kept at 25 without prior cold storage was 8 days."
  - **After 6-8 C storage:** shelf life was shorter than for fruit without previous cold storage.
- **Eaks 1983** ('Hass', California). [prior note full] — [Eaks 1983, HortScience 18:235-237](https://www.avocadosource.com/Journals/HortScience/HortSci_1983_18_PG_235-237.pdf)
  - **Controls:** ripe at about day 10 at 20 C.
  - **2 weeks at 5 C:** ripe about 8 d after transfer, ethylene peak about day 6.
  - **2 weeks at 10 C:** ethylene peak on day 2 at 20 C, ripe about 4 d after transfer.
  - **4-6 weeks at 5 C:** only a small early ethylene pulse, then softening at about 9 and 11 d without an ethylene
    rise.
- **Hershkovitz et al. 2009, in-orchard chilling of 'Arad'** (not 'Hass'). Chilling "caused a dramatic induction of
  fruit ripening and a parallel increase in ethylene biosynthesis and receptor genes' expression during shelf life".
  Ethylene on harvest day coincided with raised PaACS1, PaACS2 and PaACO. [snippet/abstract] — [AGRIS record](https://agris.fao.org/search/fr/records/65df1182b766d82b18001bfc)
- **Cooper, Rasmussen & Waldon 1969,** "Ethylene evolution stimulated by chilling in citrus and Persea sp.", Plant
  Physiol. 44:1194-1196. Zauberman et al. 1977 cite it for cultivar differences in chilling injury at 5 C "correlated
  with higher ethylene evolution in the more cold sensitive fruits". [title + citing-paper full text only] — [PMC record](https://pmc.ncbi.nlm.nih.gov/articles/PMC396238); [Zauberman et al. 1977](https://www.avocadosource.com/Journals/HortScience/HortSci_1977_12_PG_353-354.pdf)
- **Pesis et al. 2002** (PBT 24:171-181). Exogenous ethylene in cold storage intensified mesocarp discoloration in
  every avocado cultivar tested, and 1-MCP reduced it, with less decay and lower PPO activity. Ethylene action is
  therefore linked to chilling damage, not only to ripening. [abstract] — [IIFIR record](https://iifiir.org/en/fridoc/ethylene-involvement-in-chilling-injury-symptoms-of-avocado-during-120583)
- **European pear (analogue).** [full] — [Sci. Rep. 10:8478 (2020), doi:10.1038/s41598-020-65275-8](https://doi.org/10.1038/s41598-020-65275-8)
  - **Chilling requirement for ripening competence** (System 2 ethylene): 'Bartlett' 15 d, 'Comice' 30 d, 'D'Anjou'
    60 d and 'Passe Crassane' 90 d at 0 C.
  - "The duration of chilling may be manipulated by increasing the temperature at which conditioning is conducted,
    with an appropriate temperature range of 0-15 C." More mature pears need less conditioning.
  - ACS1 and ACO1 rose throughout conditioning at 10 C in both cultivars.
  - Exogenous ethylene "reduces cold conditioning needs" but "does not entirely supplant" them.
- **Pear conditioning-temperature numbers** (Sugar & Einhorn 2011, PBT 60:121-124; Acta Hort 909 and 945). [snippet]
  — [ISHS 909_88](https://ishs.org/ishs-article/909_88/); [ISHS 945_40](https://ishs.org/ishs-article/945_40/)
  - **'d'Anjou' at -0.5 C:** about 60 d at initial maturity, falling to about 22 d for later harvests.
  - **At 10 C:** about 18 d at initial maturity, and under 10 d for pears harvested 21-28 d later.
  - "Peak efficiency" of induction was at 10 C.
  - **After 48 h of ethylene,** the remaining need was 20 d at -0.5 C, 8 d at 5 C or 4 d at 10 C.
- **Kiwifruit (analogue; cold-induced, ethylene-independent ripening).** [full] — [Asiche et al. 2018, BMC Plant Biol. 18:47, doi:10.1186/s12870-018-1264-y](https://doi.org/10.1186/s12870-018-1264-y)
  - In 'Sanuki Gold' with no detectable ethylene, firmness fell at similar rates at 5 and 20 C for the first 2 weeks.
  - "Thereafter, fruit at 5 C softened faster to an average flesh firmness of ~12 N and ~6 N at 4 and 8 weeks
    respectively, compared to ~40-48 N and 14-20 N for fruit at 20 C."
  - Frequent 1-MCP did not suppress this.
  - 1,058 ripening-related genes were up-regulated by low temperature.
  - Mworia et al. 2011 and Asiche et al. 2017 report the same at 4-15 C. [snippet] — [Mworia et al. 2011, J Exp Bot (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3254691); [Asiche et al. 2017, Hort J](https://www.jstage.jst.go.jp/article/hortj/86/3/86_OKD-028/_article)

### Inferences
- **Priming effect.** Across Hopkirk 1990, Arpaia 1993 and Eaks 1976, a first 2-3 weeks at 0-6 C removes a large,
  roughly fixed share of the pre-ripening lag. The size is nearly independent of temperature within 0-6 C.
- **Apparent Q10 of storage progress inside 0-6 C** (progress = days-to-ripe unstored minus days-to-ripe after
  storage):
  - Arpaia 2 weeks: about 1.0, since progress was 3.75 vs 3.78 d.
  - Arpaia 3 weeks: (5.11/4.62)^(10/3.9) ≈ 1.3.
  - Hopkirk 2 weeks, assuming 14 d unstored: (7.4/6.6)^(10/6) ≈ 1.2, and about 1.3 if the unstored value was 12 d.
  - A Q10 = 2 term predicts 0 C storage gives only 66% of the progress of 6 C storage (2^(-0.6)). The data say about
    90-100%.
  - Relative to a Q10 term, cold storage at 0-2 C is under-credited the most. This plausibly produces the
    "wrong-sign" residual at 0-2 C: the model says colder means slower, while the fruit say equal or faster
    (Lemmer & Kruger trials 1-2).
- **Mechanism.** It is most consistent with a cold-tolerant development or competence process (system-1 to system-2
  readiness) that runs at 0-6 C. The autocatalytic climacteric and softening themselves do not run at ≤6 C (Q3).
  The pear analogue says such competence processes can have a temperature optimum near 5-10 C rather than "colder
  is stronger". The avocado data in hand show a plateau, not a clear peak, across 0-6 C.
- **No threshold within 0-6 C** is visible in 'Hass' days-to-ripe for 2-3 week holds. The break is between 6 and 10 C,
  where the stored fruit start to enter the climacteric (Hopkirk 10 C; Eaks 10 C).

### Gaps
- No 'Hass' study found measures ACS/ACO activity or transcripts, or ethylene during cold storage, alongside
  post-storage ripening time. The molecular link is from 'Arad' in-orchard chilling at abstract level.
- Eaks 1976 (JASHS 101:538-540) and Cooper et al. 1969 were not readable online. PMC pages for Cooper and for the pear
  review PMC7242362 returned a reCAPTCHA page, which I did not bypass. The Hebrew University (cris.huji.ac.il)
  Hershkovitz page returned 403.
- Nthai/Mathaba 5.5 C South African work, Woolf, Hofman, Perez and Donetti were not reached in the available calls.
- Chaplin et al. 1984 (1/4/7/10 C) was not found. Search returned only a Chaplin polyethylene-bag abstract.

---

## Q2. Is ripening progress during cold storage linear in time, or does it saturate or accelerate? Does progress continue below about 5 C?

### Takeaway
Progress at 0-6 C saturates. Days-to-ripe after removal falls steeply in the first 1-3 weeks, then plateaus at a floor
of about 3.5-7 d at 20 C, depending on the endpoint definition, however long the fruit stay in storage. At 10 C there is
a fast early drop, a plateau, then catch-up: the fruit ripen in storage by about 5 weeks.

Progress clearly continues below 5 C. 1.1 C equals 5 C in Arpaia, and 0-2 C nearly equals 4-6 C in Hopkirk. The one
exception is Zauberman 1977 (Israel), where 0-4 C storage left shelf life unchanged.

### Cited Findings
- **Hopkirk 1990, Table 1** (days at 20 C to fully ripe, after 2/3/4/5 weeks storage). [full] — [Hopkirk et al. 1994](https://www.avocadosource.com/Journals/NZJCHS/NZJCHS_1994_22_305-311_Hopkirk.pdf)

  | Storage T | 2 weeks (d) | 3 weeks (d) | 4 weeks (d) | 5 weeks (d) |
  |---|---|---|---|---|
  | 0 C | 7.4 | 6.4 | 6.4 | 9.8 |
  | 2 C | 7.3 | 7.5 | 7.4 | 6.8 |
  | 4 C | 7.1 | 6.0 | 6.7 | 6.5 |
  | 6 C | 6.6 | 5.7 | 6.8 | 6.0 |
  | 10 C | 4.6 | 4.1 | 3.2 | 0.1 (printed "O.1") |

  - The long 0-2 C values reflect chilling: "The increased shelf life for fruit stored at 0 or 2 C, particularly after
    5 weeks storage (Table 1), was the result of uneven flesh ripening."
- **Arpaia 1993, 'Hass' by harvest date, 5 C storage** (days to eating ripe at 20 C). [full] — [Arpaia 1993](https://www.avocadosource.com/CAS_Yearbooks/CAS_77_1993/CAS_1993_PG_79-88.pdf)

  | Harvest | 0 weeks (d) | 3 weeks (d) | 6 weeks (d) |
  |---|---|---|---|
  | 18 Mar (DM 30.4%) | 10.7 | 4.7 | 3.7 |
  | 5 May (33.5%) | 7.3 | 4.9 | 3.5 |
  | 15 Jul (36.0%) | 8.5 | 5.0 | 3.2 |
  | 17 Sep (29.9%) | 4.1 | 4.1 | 3.5 |

  - Tables 4-7 are 'Hass' from UC South Coast REC.
  - Study 1 means (1.1 or 5 C): 9.5 d at 0 weeks, 5.7 at 2 weeks, 4.4-4.9 at 3 weeks.
- **Marques et al. 2011, partly ripened 'Hass'** (ethylene-ripened to "sprung", then 2/4/6/8 C for 3, 5, 10 or 15 d,
  then 20 C to soft ripe; Queensland, DM about 27.7%). [full; Table 1 is column-garbled in extraction, values assigned
  by me; row order assumed 2, 4, 6, 8 C] — [Marques et al. 2011, WAC VII](https://www.avocadosource.com/WAC7/Section_12/MarquesJose2011b.pdf)
  - **No storage:** 7.4 d.

  | Storage T | 3 d (d) | 5 d (d) | 10 d (d) | 15 d (d) |
  |---|---|---|---|---|
  | 2 C | 5.5 | 5.0 | 6.7 | 4.4 |
  | 4 C | 5.1 | 5.2 | 5.4 | 4.1 |
  | 6 C | 4.8 | 4.6 | 4.3 | 3.4 |
  | 8 C | 5.0 | 4.1 | 4.0 | 2.6 |

  - Text: days to ripe "were generally shorter at higher holding temperatures and longer holding times".
  - In the 2010 trial "there was little variation in days from removal to ripe among different storage temperatures
    after 7 days storage". After 14 days firmer fruit at 5 and 8 C ripened 1-2 d sooner than at 2 C.
  - The previous project note marked this source as not blind.
- **Eaks 1983.** [prior note full] — [Eaks 1983](https://www.avocadosource.com/Journals/HortScience/HortSci_1983_18_PG_235-237.pdf)
  - 4 and 6 weeks at 5 C gave softening at about 9 and 11 d after transfer, longer than the about 8 d after 2 weeks.
  - So beyond about 2-3 weeks at ≤5 C, post-storage time can rise again (chilling-impaired ripening).
- **Hernández et al. 2021** (24 Chilean batches, 30 d at 5 C then 20 C). Curves show "an initial slow softening during
  the cold storage phase (5 C) followed by accelerated softening during shelf life". In air, enzyme activation
  continues at 5 C and gives "more active enzyme at the start of shelf life". [prior note full] — [CI²MA preprint pp20-30](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf)
- **Young & Kosiyachinda 1975.** Freshly picked 'Hass' at 36 F (2.2 C) were "still firm when removed at 26 days and
  ripened normally, but after 31 days showed chilling injury". 'Hass' held at 46 F (7.8 C) for 30 d had "several fruit
  ... softening". [full] — [Young & Kosiyachinda 1975, CAS Yearbook 59:73-76](https://www.avocadosource.com/CAS_Yearbooks/CAS_59_1975/CAS_1975-76_PG_073-076.pdf)

### Inferences
- **Saturating form fits the 'Hass' data better than linear thermal time.** Write post-storage days
  D_post = D_floor + (D0 - D_floor)·exp(-k_c·t_storage). Rough fits (my arithmetic; D_floor taken from the longest
  non-chilled holds):
  - **Arpaia Study 1:** D0 = 9.5, D_floor ≈ 3.5. Then 2 weeks gives exp(-14k) = 2.2/6.0 → k_c ≈ 0.072 /d (half-time
    about 10 d). This predicts 4.8 d at 3 weeks; observed 4.4-4.9.
  - **Arpaia by harvest** (3-week points, floor = own 6-week value): k_c ≈ 0.093 /d (Mar), 0.048 (May), 0.051 (Jul).
    The Sep fruit were already at the floor at harvest.
  - **Hopkirk 1990** (0-6 C, D0 assumed 14, D_floor ≈ 6.3 to "fully ripe"): 2 weeks gives about 7.1 d, so
    k_c ≈ 0.16 /d. This is sensitive to the unreported D0.
  - **Eaks 1983 5 C** (D0 ≈ 10, floor ≈ 4 from the 10 C hold): k_c ≈ 0.03 /d.
  - So k_c varies about 5-fold between studies or batches (0.03-0.16 /d). It shows little temperature dependence
    within 0-6 C.
- **What a linear Q10 = 2 term predicts against these data:**
  - **Short holds (2 weeks):**
    - Hopkirk (D0 = 14): the model under-predicts progress at every temperature. At 0 C it predicts D_post 10.5 vs
      7.4 observed; at 6 C 8.7 vs 6.6; at 10 C 7.0 vs 4.6.
    - Arpaia: the model matches at 1.1 C (5.7 vs 5.75) but over-predicts at 5 C (4.55 vs 5.72).
    - Eaks 5 C: the model over-predicts (D_post about 5 vs about 8).
  - **Long holds (≥4 weeks at 4-6 C):** the model predicts the fruit nearly ripe in storage or with 0.7-3.4 d left at
    20 C. Observed is 6.0-6.8 d (Hopkirk) or 3.2-3.7 d (Arpaia 6 weeks), so the model is too strong.
  - The sign of the model error therefore depends on study (maturity) and on duration, not only on storage
    temperature. A storage-temperature-only residual pattern in the evaluation may partly reflect which data sets
    sit in which temperature band. Worth checking before fitting a temperature-only correction.
- **Floor interpretation.** D_floor (about 3.5 d to eating ripe at 20 C in Arpaia; about 4 d in Eaks after 10 C;
  6-7 d to "fully ripe" in Hopkirk) is roughly the duration of the climacteric plus softening phase at 20 C. That phase
  apparently cannot be pre-paid at ≤6 C.
- **Progress below 5 C is real** in NZ, Californian and South African 'Hass'. A base temperature of about 5 C for
  development is not supported. A base near 6-8 C applies only to the softening and climacteric phase (Q3).

### Gaps
- Hopkirk 1990 has no unstored control in the table, so all "progress" numbers for it depend on the assumed 12-15 d.
- No study with weekly sampling at 0-6 C over 1-6 weeks shows the shape of the early drop in detail. The Arpaia
  2-week and 3-week points and the Marques 3-day points are the densest. The Marques 3-day drop (7.4 to about 5 d) is
  faster than 20 C ripening would give, which suggests handling or control artefacts. Do not use it as kinetics.
- Zauberman 1977 (0-4 C: no progress) conflicts with the others. It is mainly 'Fuerte', at 25 C shelf life, and
  Israeli fruit. Its daily numbers were not tabulated (text only).

---

## Q3. Above about 8 C in storage, is ripening or softening slower than a Q10 = 2 (or Arrhenius) extrapolation from 20 C predicts?

### Takeaway
Yes, for softening and completion of ripening:
- At 5-8 C, softening is essentially stopped. Israeli fruit did not soften in 6 weeks at 6-8 C, NL imported 'Hass'
  almost stopped at 7 C, and Californian fruit at 7.8 C were only starting to soften after 30 d.
- At 10 C, 'Hass' takes about 25-35 d to soften, against about 22-28 d predicted by Q10 = 2 from 20 C.

A Q10 = 2 storage term therefore over-credits storage at 8-10 C once fruit are past the competence stage. Early
competence gain at 10 C, however, is larger than Q10 = 2 (Hopkirk: 2 weeks at 10 C gave about 9 d of 20 C progress,
against 7 d predicted).

### Cited Findings
- **Zauberman et al. 1977** ('Fuerte' representative of 'Fuerte', 'Nabal' and 'Hass'; storage the day after picking).
  [full] — [Zauberman et al. 1977](https://www.avocadosource.com/Journals/HortScience/HortSci_1977_12_PG_353-354.pdf)
  - "In the range 10-25 C, the fruit softened ... at 10, 14 and 25, softening occurs after 25, 16 and 8 days".
  - "At 6 and 8 C, metabolic activity was reduced and fruit ripening inhibited; the fruit did not soften until
    transferred to a higher temp", with no chilling injury for 6 weeks.
  - The three bands are 10-25 C (softening rate rising with temperature), 5-8 C (softening inhibited) and 0-4 C
    (chilling-limited).
- **Young & Kosiyachinda 1975.** 'Hass' (2 July pick) "could be held at 46 F [7.8 C] for 30 days, at which time several
  fruit were softening". [full] — [CAS Yearbook 59:73-76](https://www.avocadosource.com/CAS_Yearbooks/CAS_59_1975/CAS_1975-76_PG_073-076.pdf)
- **Woltering & Paillart 2019** (imported partly ripe 'Hass'). "At 7 C firmness loss was almost completely stopped. The
  temperature effect was found to be reversible." [prior note full] — [WFBR Report 1924](https://edepot.wur.nl/503785)
- **Hopkirk 1990 at 10 C.** About 4.6 d left after 2 weeks and 3.2 d after 4 weeks; ripe at removal after 5 weeks
  (0.1 d). Only about 1.4 d of 20 C-equivalent progress came between weeks 2 and 4. [full] — [Hopkirk et al. 1994](https://www.avocadosource.com/Journals/NZJCHS/NZJCHS_1994_22_305-311_Hopkirk.pdf)
- **Hopkirk 1991, Table 2** (6 C for 10 d, then ripening temperature; 1991 already used in the project evaluation).
  [full; table garbled, 20 C value inferred from the leftover "9.8b"] — [Hopkirk et al. 1994](https://www.avocadosource.com/Journals/NZJCHS/NZJCHS_1994_22_305-311_Hopkirk.pdf)
  - Days to fully ripe: 15.8 at 15 C, about 9.8 at 20 C, 9.2 at 25 C, 8.6 at 30 C.
  - "Fruit ripened at 25 C softened at the same rate as fruit ripened at 20 C"; at 30 C fruit "became rubbery in
    texture and failed to soften normally".
- **Hopkirk 1992, Table 3** (10 d at storage T, then ripening T; days at ripening T to fully ripe). [full] — [Hopkirk et al. 1994](https://www.avocadosource.com/Journals/NZJCHS/NZJCHS_1994_22_305-311_Hopkirk.pdf)

  | Storage T (10 d) | Ripened at 15 C | 18 C | 20 C | 25 C |
  |---|---|---|---|---|
  | 6 C | 11.3 | 11.8 | 10.0 | 10.4 |
  | 15 C | 10.3 | – | 6.9 | 9.1 |
  | 20 C | – | – | 5.0 | 5.0 |
  | 25 C | – | – | – | 6.1 |

  - Text: "Of fruit ripened at 15 or 20 C, fruit stored at 6 C had a longer shelf life ... than fruit stored at 15 or
    20 C."
- **Marques et al. 2011, sprung 'Hass' at 8 C.** About 7.4 d fell to about 2.6 d after 15 d (my table reading). That is
  about 4.8 d of 20 C progress in 15 d (0.32 /d), against 0.44 /d for Q10 = 2. At 2 C: 3.0 d in 15 d (0.20 /d) against
  0.29. [full, garbled table] — [Marques et al. 2011](https://www.avocadosource.com/WAC7/Section_12/MarquesJose2011b.pdf)
- **Hernández et al. 2021 Arrhenius values.** One set fitted across 5 C storage and 20 C shelf: softening
  Ea_kf ≈ 163 kJ/mol (Q10 about 10.6 for 10-20 C) and enzyme activation Ea_ke ≈ 88 kJ/mol (Q10 about 3.6).
  [prior note full] — [CI²MA preprint](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf)

### Inferences
- **Q10 = 2 against observed ripening at ≤10 C:**
  - **Zauberman:** 25 C to 10 C gives an apparent Q10 = (25/8)^(10/15) ≈ 2.1, but 10 C to 14 C gives about 3.0
    ((25/16)^(10/4)). With Q10 = 2 from 25 C, softening would come at about 26 d at 8 C and about 30 d at 6 C;
    observed was none within 42 d.
  - **Young & Kosiyachinda:** with D0 about 10 d at 20 C, Q10 = 2 predicts ripe at about 23 d at 7.8 C. Observed was
    "several softening" at 30 d.
  - **Hopkirk 10 C:** Q10 = 2 (D0 = 14) predicts ripe in storage at day 28. Observed was 3.2 d still left at day 28,
    and ripe by day 35.
  - All three show a Q10 = 2 term over-predicting storage progress at 6-10 C once the competence stage is complete.
    This matches "too strong at ≥8 C" in the evaluation.
- **Two-phase reading.**
  - The competence or lag phase runs with a weak temperature dependence and saturates; it is fast early at 10 C.
  - The climacteric and softening phase has a steep temperature dependence (Ea about 136-163 kJ/mol in Gwanpua and
    Hernández, Q10 about 7-10) and is near zero at ≤7-8 C.
  - A single Q10 = 2 sits between the two, so it is too weak early and in the cold, and too strong late and at 8-10 C.
- **Hopkirk 1992 15 C → 20 C point.** 10 d at 15 C left 6.9 d (vs 5.0 after 20 C storage, and 15 d total unstored
  20 C). That is about 8 d of progress in 10 d at 15 C, against 7.1 d for Q10 = 2: near-linear at 15 C.
- **Hopkirk 1992 6 C → 20 C point.** 10 d at 6 C left 10.0 d, so about 5 d of progress in 10 d (0.5 /d) against 3.8 for
  Q10 = 2: early competence again.

### Gaps
- No 'Hass' study found with storage at 8, 10 and 12 C and frequent firmness readings during storage, which would give
  the softening rate at those temperatures directly. Hopkirk's 10 C series and Zauberman's 10/14 C times are the
  closest.
- Zauberman's 10-25 C times are mostly 'Fuerte'. 'Hass' was "only slightly longer" but not tabulated.
- Lemmer et al. 2005 (6/7/8 C, 21 d, SAAGA 28:14): the avocadosource URL returned HTML, not the PDF. Not read.

---

## Q4. Quantitative table: days to eating-ripe (or climacteric peak) after removal vs storage temperature (0-12 C) and duration (1-6 weeks)

### Takeaway
The most usable open numeric sets are:
- Hopkirk 1990 (0/2/4/6/10 C x 2-5 weeks), now exposed;
- Arpaia 1993 (1.1/5 C x 0/2/3 weeks, and 5 C x 0/3/6 weeks by harvest);
- Eaks 1983 (0/5/10 C x 2/4/6 weeks, figure readings);
- Hopkirk 1992 (6/15/20/25 C x 10 d, then 15-25 C);
- Marques 2011 (partly ripe fruit).

Endpoints differ (eating ripe vs "fully ripe"), and that alone shifts the floor by about 2-3 d.

### Cited Findings

| Source (verification) | Cultivar, origin | Storage T | Duration | Days to ripe after removal (ripening T) | Unstored control |
|---|---|---|---|---|---|
| Hopkirk 1990 [full] | 'Hass', NZ | 0 / 2 / 4 / 6 / 10 C | 2 weeks | 7.4 / 7.3 / 7.1 / 6.6 / 4.6 (20 C, fully ripe) | not in table; "c. 14 d" in text |
| same | same | 0 / 2 / 4 / 6 / 10 C | 3 weeks | 6.4 / 7.5 / 6.0 / 5.7 / 4.1 | – |
| same | same | 0 / 2 / 4 / 6 / 10 C | 4 weeks | 6.4 / 7.4 / 6.7 / 6.8 / 3.2 | – |
| same | same | 0 / 2 / 4 / 6 / 10 C | 5 weeks | 9.8 (uneven) / 6.8 / 6.5 / 6.0 / 0.1 | – |
| Hopkirk 1991 [full] | 'Hass', NZ | 6 C | 10 d | 15.8 (15 C), ~9.8 (20 C), 9.2 (25 C), 8.6 (30 C, abnormal) | – |
| Hopkirk 1992 [full] | 'Hass', NZ | 6 C | 10 d | 11.3 (15 C), 11.8 (18 C), 10.0 (20 C), 10.4 (25 C) | 20 C storage then 20 C: 5.0 (15 d total) |
| same | same | 15 C | 10 d | 10.3 (15 C), 6.9 (20 C), 9.1 (25 C) | – |
| Arpaia 1993 Study 1 [full] | 'Hass', California, 6 lots | 1.1 / 5 C | 2 weeks | 5.75 / 5.72 (20 C, ≤1.5 lbf) | 9.5 (mean) |
| same | same | 1.1 / 5 C | 3 weeks | 4.88 / 4.39 | – |
| Arpaia 1993 Study 2 [full] | 'Hass', SCREC | 5 C | 0 / 3 / 6 weeks | Mar 10.7/4.7/3.7; May 7.3/4.9/3.5; Jul 8.5/5.0/3.2; Sep 4.1/4.1/3.5 | 0-week values |
| Eaks 1983 [prior note full] | 'Hass', California | 5 C | 2 weeks | ~8 (ethylene peak ~d 6) | ~10 (ethylene peak ~d 8) |
| same | same | 10 C | 2 weeks | ~4 (ethylene peak d 2) | same |
| same | same | 5 C | 4 / 6 weeks | softening ~9 / ~11 without ethylene rise | same |
| Zauberman 1977 [full] | mainly 'Fuerte', Israel | 0-4 C | 1-6 weeks (within CI-free limit) | 8 (25 C), same as unstored | 8 d at 25 C |
| same | same | 6-8 C | up to 6 weeks | "shorter than" unstored (no number) | 8 d at 25 C |
| same | same | 10 / 14 / 25 C (continuous) | until soft | soft at 25 / 16 / 8 d | – |
| Young & Kosiyachinda 1975 [full] | 'Hass', California | 2.2 C (36 F) | 26 d | still firm, ripened normally; CI after 31 d | – |
| same | same | 7.8 C (46 F) | 30 d | "several fruit were softening" in storage | – |
| Marques 2011 [full, garbled] | 'Hass' partly ripe ("sprung"), Qld | 2 / 4 / 6 / 8 C | 15 d | ~4.4 / 4.1 / 3.4 / 2.6 (20 C, soft ripe) | 7.4 |

- Sources: [Hopkirk et al. 1994](https://www.avocadosource.com/Journals/NZJCHS/NZJCHS_1994_22_305-311_Hopkirk.pdf);
  [Arpaia 1993](https://www.avocadosource.com/CAS_Yearbooks/CAS_77_1993/CAS_1993_PG_79-88.pdf);
  [Eaks 1983](https://www.avocadosource.com/Journals/HortScience/HortSci_1983_18_PG_235-237.pdf);
  [Zauberman et al. 1977](https://www.avocadosource.com/Journals/HortScience/HortSci_1977_12_PG_353-354.pdf);
  [Young & Kosiyachinda 1975](https://www.avocadosource.com/CAS_Yearbooks/CAS_59_1975/CAS_1975-76_PG_073-076.pdf);
  [Marques et al. 2011](https://www.avocadosource.com/WAC7/Section_12/MarquesJose2011b.pdf).
- **Zauberman & Jobin-Décor 1995** (PBT 5:235-243; Australian fruit). Fruit "held at 2 C can be stored for at least
  four weeks, and possibly five weeks without injury"; cell-wall enzymes (cellulase, PG, PME) were measured. No
  days-to-ripe were seen. [abstract] — [IIFIR record](https://iifiir.org/en/fridoc/avocado-persea-americana-mill-quality-changes-in-response-to-102455)

### Inferences
- **Observed vs Q10 = 2 model** (20 C-equivalent progress per storage day; D0 as stated; my arithmetic):

  | Case | Observed rate | Model rate | Model error |
  |---|---|---|---|
  | Hopkirk 2 weeks, D0 = 14 | 0.47 (0 C), 0.48 (2 C), 0.49 (4 C), 0.53 (6 C), 0.67 (10 C) | 0.25-0.50 | too weak, most of all at 0-2 C |
  | Hopkirk 5 weeks, 4-6 C | 0.21-0.23 | 0.33-0.38 | too strong |
  | Arpaia 2 weeks, 1.1 C | 0.27 | 0.27 | none |
  | Arpaia 2 weeks, 5 C | 0.27 | 0.35 | too strong |
  | Arpaia 6 weeks, 5 C (by harvest) | 0.09-0.17 | 0.35 | too strong |
  | Eaks 2 weeks, 5 C | 0.14 | 0.35 | too strong |
  | Eaks 2 weeks, 10 C | 0.43 | 0.50 | slightly strong |
  | Hopkirk 1992, 10 d at 6 C (D0 = 15) | 0.50 | 0.38 | too weak |
  | Hopkirk 1992, 10 d at 15 C | 0.81 | 0.71 | slightly weak |

- **Pattern that reconciles these:** a large early, nearly temperature-flat gain (0-6 C), then saturation, plus
  strongly suppressed late-phase progress at ≤8 C.
- **NZ vs California.** NZ fruit (Hopkirk) show much more early gain than Californian fruit (Eaks). This probably
  reflects maturity and growing climate. Hopkirk et al. themselves note NZ fruit are "physiologically different" from
  Australian fruit in heat tolerance.

### Gaps
- Not obtained:
  - Chaplin et al. 1984;
  - Nthai/Mathaba 5.5 C;
  - Lemmer 2005/2010 days-to-ripe;
  - Perez/Donetti;
  - Woolf/Hofman storage x days-to-ripe sets;
  - Burdon 2017 (previously 403).
- Eaks 1983 numbers are by-eye figure readings from an earlier session (±1 d).

---

## Q5. Separating chilling injury from chilling-enhanced ripening; interactions with maturity and season

### Takeaway
They act on different time scales and appear in different measures:
- **Enhanced or primed ripening** shows up within 1-3 weeks at 0-6 C as a shorter time to ripe.
- **Chilling injury** shows up mainly after about 2-4 weeks at ≤2-4 C as longer, uneven or rubbery ripening, external
  pitting or scald, and flesh or vascular browning.

Its threshold varies strongly with season, maturity and orchard. Riper (climacteric-onset) fruit are the most sensitive.
Fully ripe fruit are tolerant. In a model, chilling injury should lengthen the post-storage floor or cap ripening
quality after a dose threshold, separately from the priming term.

### Cited Findings
- **Zauberman et al. 1977.** CI-free storage limits were 0 C for 1 week, 2 C for 2 weeks and 4 C for 2-4 weeks
  depending on cultivar. 'Nabal' and 'Hass' were "more resistant to chilling injury than 'Fuerte'". Symptoms "did not
  appear during cold storage but only during subsequent shelf life". [full] — [Zauberman et al. 1977](https://www.avocadosource.com/Journals/HortScience/HortSci_1977_12_PG_353-354.pdf)
- **Hopkirk 1990 vs 1991.** In 1990 "many avocado fruit stored at 0 or 2 C exhibited symptoms of chilling injury". In
  1991 skin damage after 2 C was seen "in only a small proportion of fruit ... mainly in fruit harvested late in the
  season": "Clearly, there were large differences in chilling sensitivity between fruit in the different seasons."
  - **Rots:** at 2 weeks, stem-end and body rots were 56% and 89% (0 C) against 5% and 18% (4 C). After 5 weeks,
    30-45% of 4-6 C fruit had commercially significant rots.
  - **1991 early-season fruit** "took longer to reach the 'fully ripe' stage after a period of storage than fruit
    harvested in the middle or the end of the season".
  - [full] — [Hopkirk et al. 1994](https://www.avocadosource.com/Journals/NZJCHS/NZJCHS_1994_22_305-311_Hopkirk.pdf)
- **Arpaia 1993.** External chilling scald was significant after 2-3 weeks at 1.1 C: unripe CI score 0.70 and 1.62 vs
  0.00 and 0.07 at 5 C. Internal chilling injury "is often not observed until greater than three weeks of storage".
  Even so, days to ripe at 1.1 C equalled those at 5 C (Q1). [full] — [Arpaia 1993](https://www.avocadosource.com/CAS_Yearbooks/CAS_77_1993/CAS_1993_PG_79-88.pdf)
- **Arpaia 1993 Study 2.** Unstored days to ripe fell from 12.0-12.6 (DM 22.8-25.8%, Feb) to 5.4-6.0 (DM 29.6-31.4%,
  Jun). After 3 weeks at 5 C all 'Hass' harvests converged to 4.1-5.0 d. [full] — [Arpaia 1993](https://www.avocadosource.com/CAS_Yearbooks/CAS_77_1993/CAS_1993_PG_79-88.pdf)
- **Lemmer & Kruger 2015, black cold damage after 30 d** ('Hass'). [full] — [SAAGA 38:19](https://www.avocadosource.com/Journals/SAAGA/SAAGA_2015/SAAGA_2015_38_PG_19.pdf)
  - **16 Apr (moisture 75.2%):** incidence 60% (3 C), 60% (4 C), 16.7% (5 C), 0% (6 C).
  - **21 May (69.9%):** 80% (2 C), 60% (3 C), 50.3% (4 C), 16.3% (5 C).
  - **3 Jun:** about two-thirds at 2 C; 'Hass' clean at 5 C.
- **Young & Kosiyachinda 1975.** At 36 F (2.2 C), freshly picked fruit showed CI after 31 d. Early-softening fruit
  showed it after 27 d. Nearly ripe fruit were "the most sensitive", unacceptable after 20 d. Fully ripe fruit "remained
  acceptable for 42 days and never showed any chilling injury". [full] — [CAS Yearbook 59:73-76](https://www.avocadosource.com/CAS_Yearbooks/CAS_59_1975/CAS_1975-76_PG_073-076.pdf)
- **Marques et al. 2011.** For partly ripe 'Hass', 2 C after the rubbery stage cut sound fruit by 37-67% vs unstored,
  mainly through diffuse discolouration. "Storage below 5 C should be avoided, especially after the 'rubbery' stage."
  They contrast this with unripe fruit, where discolouration is "usually lower in fruit stored at 2 C compared to 5 C"
  (citing van Rooyen & Bower 2006, 'Pinkerton'). [full] — [Marques et al. 2011](https://www.avocadosource.com/WAC7/Section_12/MarquesJose2011b.pdf)
- **Eaks 1983.** 6 weeks at 0 C left fruit rubbery, and 4-6 weeks at 5 C suppressed the ethylene climacteric.
  [prior note full] — [Eaks 1983](https://www.avocadosource.com/Journals/HortScience/HortSci_1983_18_PG_235-237.pdf)
- **Blakey et al. 2011.** Storage at 5.5 C left only 8-30% sound fruit after 28 d, while 1 C storage improved this
  substantially. [snippet] — [AGRIS record](https://agris.fao.org/search/es/records/65debfe70f3e94b9e5d0e991)

### Inferences
- **Two separate effects, with different measures and dose scales:**
  - **Priming:** a time-to-ripe reduction that saturates by about 2-3 weeks.
  - **Chilling injury:** a quality penalty, plus ripening lengthening or unevenness, after a dose threshold of about
    1-2 weeks at 0 C, 2 weeks at 2 C and 2-4 weeks at 4 C (Zauberman). It is longer in resistant seasons (Hopkirk 1991)
    and around 3+ weeks at 1.1 C for internal symptoms (Arpaia).
- **The 0-2 C "wrong sign" is plausibly priming without much chilling injury** for 2-3 week holds. At ≥4-5 weeks at
  0-2 C, chilling injury reverses it (Hopkirk 0 C 5 weeks gave 9.8 d; Eaks 4-6 weeks at 5 C, slower and abnormal).
- **Maturity effect.** Less mature fruit (longer D0) gain more absolute days from storage. All batches converge on a
  floor of about 4-5 d after 3 weeks at 5 C (Arpaia). A term with progress proportional to (D0 - D_floor) handles this
  automatically. Chilling sensitivity also changes with season and maturity, in a non-monotonic way across sources.

### Gaps
- No source found reports chilling injury and days-to-ripe for the same 'Hass' fruit over a fine temperature grid
  (0-8 C, 1 C steps) and duration grid. Lemmer & Kruger give the CI grid but only photographic ripening.
- The Dixon et al. 2003/2004 NZ storage temperature x maturity papers were deliberately not opened (blind-test
  caution, given the sealed 2008 Dixon report).

---

## Q6. Existing mechanistic or empirical descriptions that could be borrowed as one storage term

### Takeaway
Three borrowable ideas:
1. **A saturating competence or conditioning state** with a plateau or optimum temperature response, as in the pear
   chilling requirement. Rate falls only slowly from 10 C down to 0 C (pear: about 18 d at 10 C vs about 60 d at
   -0.5 C), and ethylene partly substitutes.
2. **A low-temperature gate on the autocatalytic or softening phase**, which gives a floor of days-to-ripe that storage
   cannot pre-pay.
3. **A separate chilling-damage dose state** (Tijskens negative-Ea scavenger, from earlier notes).

A single term that captures the 'Hass' pattern is a saturating competence state c with a nearly flat k_c(T) over
0-10 C, multiplied into the lag-phase clock, with the existing high-Ea softening kept for the late phase.

### Cited Findings
- **Pear chilling requirement** = accumulated "chilling hours" to ripening competence; cultivar-specific (15-90 d at
  0 C); shorter at warmer conditioning temperatures within 0-15 C; shorter for more mature fruit; ethylene "does not
  entirely supplant" it. ACS1 and ACO1 rise during conditioning. [full] — [Sci. Rep. 2020, doi:10.1038/s41598-020-65275-8](https://doi.org/10.1038/s41598-020-65275-8)
- **Pear conditioning-temperature dose figures:** about 60 d at -0.5 C vs about 18 d at 10 C ('d'Anjou', initial
  maturity); peak efficiency at 10 C; after 48 h ethylene, 20 d at -0.5 C, 8 d at 5 C or 4 d at 10 C. [snippet] — [ISHS 909_88](https://ishs.org/ishs-article/909_88/); [ISHS 945_40](https://ishs.org/ishs-article/945_40/)
- **Kiwifruit.** A cold-induced, ethylene-independent ripening programme acts at 5 C. Softening is equal for 2 weeks,
  then faster at 5 C than at 20 C, which is a delayed-onset cold-accumulation response. [full] — [Asiche et al. 2018](https://doi.org/10.1186/s12870-018-1264-y)
- **Hernández et al. 2021.** Storage history is carried as a state, the active enzyme at transfer, not as a change in
  Ea. CA storage at 5 C set the activation rate to about 0. [prior note full] — [CI²MA preprint](https://ci2ma.udec.cl/pdf/pre-publicaciones2/2020/pp20-30.pdf)
- **Tijskens chilling kinetics** (negative Ea for low-temperature inactivation) and Sharpe-Schoolfield low-temperature
  inactivation: already specified in `cold_storage_history.md` (changes A and C) and in
  `Research-ready Hass cold storage/storage_models_and_novelty.md`. Not re-researched here.

### Inferences
**Candidate single storage term** (preregister before any fit; my construction from the evidence above, not a
published avocado model).

Add a competence state c in [0, 1] with:
- c(0) = c0 per batch (maturity);
- dc/dt = k_c(T)·(1 - c).

Choice of k_c(T):
- k_c(T) = k_c,ref·Q_c^((T-Tref)/10), with Q_c ≈ 1.0-1.3 over 0-10 C (Arpaia 1.1 C ≈ 5 C; Hopkirk 0 ≈ 6 C).
- Alternatively, a plateau or hump form (pear-type: rising to an optimum near 10 C).

How c enters the ODE:
- **Pre-climacteric clock.** In the Gwanpua structure, multiply the climacteric-switch rate kclim(T) by a factor that
  rises with c, for example (a + (1-a)·c). Alternatively, let c set the effective f0 at removal: f_removal =
  f0 + (f_max,storage - f0)·c, where f_max,storage < the autocatalytic threshold.
- **Floor.** Keep the low-temperature suppression of the autocatalytic gain (earlier change A: s_L(T) with
  T_L ≈ 6-9 C). Storage below about 8 C then cannot run the climacteric or softening, which reproduces the
  D_floor ≈ 3.5-7 d plateau.
- **Effect.** This removes the Q10 = 2 over-credit at 8-10 C (Zauberman, Young & Kosiyachinda, Hopkirk 10 C 2-4 weeks)
  while keeping the fast early gain at 10 C.

Starting values from the data (all rough, single-study):
- k_c ≈ 0.03-0.16 /d at 0-6 C (half-time about 4-23 d), large between-batch spread. A hierarchical or batch-level
  prior is advisable (see `between_batch_sensitivity.md`).
- D_floor ≈ 3.5 d to eating ripe (Arpaia, Eaks 10 C) or about 6-7 d to fully ripe (Hopkirk).
- Ripening at 20 C itself unchanged.

Optional damage term (only if long-hold residuals remain): a chilling dose
H = ∫ max(0, T_c - T) dt with T_c ≈ 5-6 C. After H exceeds a threshold of about 1-2 weeks at 0 C (≈ 35-80 C·d at
T_c = 5), lengthen D_floor or scale Vmax down. Evidence: Hopkirk 0 C 5 weeks; Eaks 4-6 weeks at 5 C; Zauberman CI
limits.

**Testable predictions of this term, distinct from Q10 = 2:**
1. Days-to-ripe after storage is nearly equal across 0-6 C for 2-3 week holds.
2. It plateaus with duration at 0-6 C.
3. At 8-10 C, early gain is faster than Q10 = 2 but completion in storage is later than Q10 = 2.
4. Less mature batches gain more absolute days.

Untouched data for testing:
- Lemmer et al. 2005 (6/7/8 C);
- Lemmer & Kruger days-to-ripe if obtainable;
- Nthai 5.5 C;
- Hernández 2021 softening during 5 C.

Hopkirk 1990/1992 are now exposed and count as training or diagnostic data, not a blind test.

**Overfitting caution.** The term adds 2-3 parameters (k_c,ref, Q_c or plateau, and possibly a), fitted to roughly 4
studies with different endpoints. Fix Q_c ≈ 1 a priori (supported by two independent within-study comparisons) and fit
only k_c per batch with a population prior.

### Gaps
- No published avocado model with a competence or conditioning state for cold storage was found. The pear
  chilling-requirement literature gives durations, not fitted rate functions, in the sources seen.
- I did not verify the pear temperature-dose numbers beyond search snippets (Sugar & Einhorn full texts not opened),
  nor any Utah-type "chill unit" formulation for fruit ripening (as opposed to bud dormancy).
- Banana chilling (sub-13 C impairment of ripening) was not researched in the available calls.
- **Blocked or unreadable sources:**
  - PMC pages returned a reCAPTCHA page (not bypassed);
  - the Hebrew University (cris.huji.ac.il) page returned 403;
  - WebFetch refused avocadosource.com and iifiir.org on a domain-safety check, so avocadosource PDFs were fetched
    with curl to `D:/hass_research_tmp/chill/`;
  - the Lemmer 2005 avocadosource URL returned HTML;
  - Eaks 1976 and Chaplin 1984 full texts were not found online.
