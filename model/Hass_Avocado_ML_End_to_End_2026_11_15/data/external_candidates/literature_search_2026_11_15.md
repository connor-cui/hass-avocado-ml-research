# External 'Hass' ethylene-production data: literature search (2026-11-15)

## Bottom line

I found no published, openly accessible dataset that matches the model's
validated domain. That domain is Hass held at a constant 5-20 C under continuous
1 or 10 uL/L exogenous ethylene, with the ethylene production rate measured over
storage days at the same temperature, from a harvest other than Gwanpua et al.
(2018). None of the 20 leads is classified A_matched or B_qualified, so I
extracted no values and wrote no `extracted_<lead_id>.csv` file.

The closest leads fail on different criteria:

- The best exposure design (L02, Hofman et al. 1995) is a good match: Hass at a
  constant 8 C under continuous 0.01-5 uL/L ethylene in flow-through containers.
  However, it measured respiration, not ethylene production.
- The best measurement match (L01, Vo 2020, a Massey thesis co-supervised by
  A. East) uses the same molar rate method as the Gwanpua lab (pmol kg-1 s-1,
  from the ideal-gas law) on independent NZ harvests. However, the fruit were
  held in air at 20 C with no exogenous ethylene.
- One lead could still turn out to be B, but I could only read its abstracts
  (L07, Meyer/Terry, Cranfield). It describes imported Hass at a constant 5 or
  12 C with "exogenously applied" ethylene and measured fruit ethylene
  production.

## Search strategy

Tools: web search (standard and extended modes) and page/PDF fetches; text was
extracted with `pdftotext` in an isolated scratch folder. Queries covered:

- Hass with continuous or exogenous ethylene, temperatures of 5, 10 and 20 C,
  ethylene production in nmol/pmol kg-1 s-1 and uL kg-1 h-1, and dose-response
  (0.01-100 ppm).
- Author-targeted searches: Gwanpua/East follow-ups, Massey theses, Hershkovitz/Pesis,
  Starrett & Laties, Adato & Gazit, Zauberman, Hofman (Queensland), Lallu/Burdon/
  Dixon/Pak (NZ), Defilippi (Chile), Meyer/Terry (Cranfield), Arpaia
  (California), Kanellis, Ochoa-Ascencio/Hertog.
- 1-MCP studies with controls; ethylene-scavenger studies; cold-storage studies.
- Repositories: Zenodo, Figshare, Dryad, Mendeley Data, OSF, Harvard Dataverse,
  Massey Research Online; Kaggle surfaced incidentally.

Access limits (I did not bypass any of them):

- Bot-check or CAPTCHA pages blocked several downloads: the PMC/Europe PMC PDFs
  (Starrett & Laties 1991, Chen et al. 2017), the CORE PDFs (Meyer thesis and
  JSFA 2017), JASHS archive PDFs and ResearchGate.
- ScienceDirect and MDPI returned HTTP 403. The MDPI and PMC articles were read
  through their PMC HTML pages where those loaded.
- Anything I read only as an abstract or a search snippet is marked
  `abstract_only` in the CSV.

## Leads and compatibility reasoning

Leads I verified from full text:

- **L01 Vo 2020 (Massey MFoodTech thesis): C_out_of_domain.**
  - Fruit and measurement: NZ Bay of Plenty Hass, harvested 30 Sep 2019,
    14 Nov 2019, 12 Dec 2019 and 29 Jan 2020. The fruit were held at 20 C and
    85-90 % RH. Ethylene was measured by ETD-300 laser photoacoustics on a 1 mL
    sample from a closed container, and the rate was computed in pmol kg-1 s-1
    with the ideal-gas law using P and T (Eq. 5.2), so the volumetric-convention
    problem does not arise.
  - Data: Experiment 4 (n = 10) has a daily time course for days 2-7 (Fig. 6.9).
    The text gives control values of 295.00 +/- 34.53 pmol kg-1 s-1 at the
    day-5 peak and 134.95 +/- 15.01 on day 7; the passage does not say whether
    the error is SD or SE.
  - Why it fails: no exogenous ethylene, 20 C only, and the controls were
    handled alongside cold-shock fruit. It is useful only as an exploratory check
    of the model's air-at-20 C behaviour, and only if the project decides that
    air is in scope. The Gwanpua 2018 abstract says air treatments were part of
    that study, but the current validated domain is the five ethylene barrels.
- **L02 Hofman, McLauchlan & Smith 1995 (WAC III): D for this purpose.**
  - Design: Hass at 8 C under continuous 0, 0.01, 0.05, 0.25, 1.0 and
    5.0 uL/L ethylene for 14 d, in flow-through containers (7 fruit per
    concentration), then 6 d at 20 C.
  - Why it fails: Experiment 1 measured CO2, colour and firmness, not ethylene
    production, and the tables exist only as images. Experiment 2 (20 C,
    ethylene-free air) gives only summaries: maximum production rate and days to
    reach it.
- **L03 Adato & Gazit 1974: C.**
  - Design: Hass at 21 C given short pulses of 10-10,000 ppm for 3-24 h, then
    air. Each fruit was jar-assayed daily at 21 C.
  - Why it fails: Fig. 1 is aligned to the day of the ethylene peak, not to
    storage day, and the main outputs are days to peak.
- **L04 Rosas Flores et al. 2016: C.** Mexican Hass in air at "20 +/- 2 C"
  (stated as 22 +/- 2 C elsewhere in the same paper). Results are in
  uL kg-1 h-1 with no reference state. The text gives a peak of 229.9 at day 11.
- **L05 Olivares et al. 2022 (Plants) and L06 Ruiz-Aracil et al. 2024 (Foods):
  C.** Cold storage at 5 C with 1-MCP and no exogenous ethylene. Olivares
  assayed at 20 C; Ruiz-Aracil at an unstated "room temperature".
- **L10 Eaks 1966: D.** Respiration only.
- **L11 Hofman et al. 2001: D.** No ethylene production was measured.
- **L18 Vuthapanich et al. 1995: D.** Summary statistics only.

Leads I read only as abstracts or snippets:

- **L07 Meyer (Cranfield) 2010 thesis and papers: E_unverified, potential B.**
  The abstracts mention removing "exogenously applied and endogenously
  produced" ethylene at 12 C and 5 C, and "ethylene-induced" ripening. The
  following are all unverified: concentration, whether exposure was continuous,
  whether production was measured at the storage temperature, and harvest
  information for the imported fruit.
- **L08 Zauberman & Fuchs 1973: C (originally E; reclassified by the rule below).** Continuous 100 ppm at 6 C. That is outside
  the 1-10 uL/L range, the cultivar is unconfirmed, and production was measured
  after transfer to 20 C.
- **L09 Starrett & Laties 1991, L13 Chen et al. 2017, L15 Pesis et al. 2002,
  L19 Kanellis et al. 1989: C.** All use pulses or 100 ppm, or low O2.
- **L14, L16, L17: E.** Missing details: cultivar (L14), protocol details (L16)
  and fruit source (L17).
- **L12 Ochoa-Ascencio et al. 2009: D.** Firmness only.
  - Correction: one search-engine summary credited this paper with ethylene
    efflux data at 5/10/20 C. The abstract I retrieved (phtnet copy) shows it is
    firmness-only. That description belongs to Gwanpua 2018.
- **L20 Mendeley/Kaggle: D.** These were the only avocado datasets the
  repository searches found. Neither contains postharvest ethylene measurements,
  and the Kaggle set is synthetic.

Notes on previously reviewed items: I found no new facts about Gwanpua 2018,
Eaks 1978/1983, Fuchs & Zauberman 1987, WUR 470077, Olivares 2024 or Mena-Chacon
2025, and I found no Gwanpua/East follow-up paper from 2019 onward that reports
new Hass ethylene time courses.

Context from Adato & Gazit (1974), which cite Biale: avocado ripening rate was
saturated under continuous ethylene at 10 ppm and above. This limits how much a
10 vs 100 ppm dataset would tell us.

## Most promising path to a genuinely independent confirmation dataset

1. **Ask the Massey group (A. East, S.G. Gwanpua) for data, through the user.**
   This is the most likely source of matched data. The lab ran the original
   barrel design and has since produced NZ Hass ethylene time courses with the
   same molar method (Vo 2020). Ask for any later-season or other-year barrel
   runs at 1 or 10 uL/L. If none exist, ask whether the raw Vo 2020
   Experiment 4 records can be shared as an air-only exploratory check. Contact
   should come from the user, not from this agent.
2. **Get the full text of Meyer 2010 (Cranfield thesis on CORE) through a normal
   browser or library access.** Check whether any treatment held Hass at a
   constant 5 or 12 C with a stated continuous ethylene concentration, and
   whether fruit ethylene production was measured at that temperature. If so,
   the lead could be upgraded to B_qualified. Caveat: imported fruit probably
   has poor harvest and maturity documentation.
3. **If neither works, run a small new experiment.** This is the only way to get
   an A_matched dataset. Use the Gwanpua design (flow-through barrels at 1 and
   10 uL/L; 20, 10 and 5 C; jar assay at the storage temperature; molar units;
   dry matter recorded) on a new harvest.

## Classification rule (added after scientific review, 2026-11-15)

* A lead read only as an abstract or snippet is **C (out-of-domain)** when the abstract itself states a
  disqualifying design (pulse exposure, 100 ppm, air only, no production rate), and **E (unverified)**
  otherwise.
* Under this rule L08 (Zauberman & Fuchs 1973, 100 ppm) moved from E to C. L07, L14, L16 and L17 stay E.
* None of the 20 leads is A or B, so independent confirmation stays blocked. The best route is still the
  Massey group (East/Gwanpua). Whether later barrel runs exist is **unconfirmed**.
