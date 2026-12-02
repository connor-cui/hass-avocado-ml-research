# Ailsa Craig (AC): better WT ethylene + colour sources (audit notes, 2 Dec 2026)

Scope: find AC wild-type, detached-fruit ethylene time courses (with colour, constant temperature)
not already in `reports/Tomato cultivar ethylene datasets.md`, plus new facts about rows already
there. Rubric: `00_rubric.md` (C1-C10, Core / Support / Reject). Pages were read in a browser or via
metadata APIs (PMC, MDPI, Springer, Nature, academicjournals.org, OpenAlex, NCBI E-utilities). No
files were downloaded. ScienceDirect, Wiley and OUP (academic.oup.com) all returned bot/CAPTCHA
challenges and were **not** bypassed, so papers hosted only there are "Not opened".

Verification codes: **V** = full text read; **P** = abstract/metadata or part of text only; **N** = not opened.
Rubric scores are provisional where full text or figure was not seen; "?" marks an unscored criterion.

---

## 1. New AC datasets (not in the report)

### 1a. Best new find: Ma et al. 2016, BMC Plant Biol (25 C, daily, three maturities)

| Field | Value |
|---|---|
| Citation | Ma Y, Zhou L, Wang Z, Chen J, Qu G. *Oligogalacturonic acids promote tomato fruit ripening through the regulation of ACC synthesis at the transcriptional and post-translational levels.* BMC Plant Biol 16:13 (2016) |
| DOI / URL | 10.1186/s12870-015-0634-y; https://pmc.ncbi.nlm.nih.gov/articles/PMC4706653/ |
| Figure | Fig 1 (MG1 control vs OG); Additional file 1 (MG2, MG3 control vs OG); Fig 2 photos (colour) |
| Line / treatment | AC WT, detached at MG1 (39 DAP; 0-0.1 nL g-1 h-1 at sorting), MG2, MG3. Control = "control solution" vacuum-infiltrated (mock), not untreated |
| Temperature | "ventilated and temperature constant room at 25 C"; assay 1 h in 300 mL jar at 25 C (storage = assay) |
| Time points | Ethylene "every day after treatment"; samples to 11 d (exact plotted days to confirm when digitising) |
| Units | nL g-1 FW h-1 (= uL kg-1 h-1, direct) |
| Uncertainty | SD, n = 12 (Fig 1 legend) |
| Colour | Photos only (Fig 2: days 1, 3, 5, 7); text: control colour change ~2 d later than OG |
| Access | Open access (CC BY), figure digitisable; "Availability of data and materials: Not applicable" |
| Lab | Guiqin Qu lab, China Agricultural University (separate lab from the CAU Fu/Zhu/Luo cluster in the report) |
| Verification | V (text and legends read; figure values not read) |
| Rubric | C1 1, C2 2, C3 2, C4 1-2 (control rise near d8; decline not confirmed), C5 2, C6 0 (uncalibrated photos), C7 2, C8 2, C9 1, C10 1 -> **14-15** |
| Verdict | **Core candidate (borderline)** for the ethylene module; the only AC detached time course found at the user's own 25 C, with three start maturities. Confirm peak + decline when digitising. |

### 1b. Other new AC sources

| Study (DOI) | Fig / table | Line / treatment | Temp | Time points | Units | Colour | Access | Lab | Verif. | Verdict (key reason) |
|---|---|---|---|---|---|---|---|---|---|---|
| Li L, Guo M, Wang X, Zhang X, Liu T. J Food Process Preserv 41:e12883 (2017; online 2016). 10.1111/jfpp.12883 | Unknown | AC untreated control vs 1-MCP (1.0 uL/L) and ethephon (100 uL/L) | Not seen | Control climacteric peak seen; 1-MCP delayed it ~12 d (abstract) | Not seen | Not seen | Bronze OA PDF exists (Wiley); HTML blocked by Cloudflare | Tieling Liu, Tianjin Agricultural University (corresponding per OpenAlex) | P (abstract) | **Support pending**: untreated AC postharvest time course with full climacteric; temp, n, colour unknown |
| Luengwilai K, Beckles DM. J Stored Prod Postharvest Res 1(1):1-8 (2010). 10.5897/JSPPR.9000009 | Unknown | AC (parent line) vs rin, nor; 5 C or 2 C storage then 20 C reconditioning | 20 C reconditioning | Reconditioning up to 3 weeks (2 C arm) | Not seen | "colour analysis" (method not seen) | CC BY, PDF only (not opened) | Beckles lab, UC Davis | P (abstract) | **Support pending**: ethylene + colour + respiration on same fruit at 20 C, but after chilling; unknown whether an unchilled 20 C AC control exists |
| Luengwilai K, Beckles DM. JSPPR 4(3):35-43 (2013). 10.5897/JSPPR10.012 | - | Same design and near-identical abstract | - | - | - | - | CC BY PDF | Same | P | **Same experiment as the 2010 paper**: never count both (C10 = 0) |
| Murray AJ, Hobson GE, Schuch W, Bird CR. Postharvest Biol Technol 2:301-313 (1993). 10.1016/0925-5214(93)90035-2 | Unknown | AC WT controls vs EFE (ACO) antisense (AC per search snippet; unverified) | Unknown | Unknown | Unknown | Unknown (HRI Littlehampton usually measured colour) | Closed; ScienceDirect CAPTCHA | HRI Littlehampton / ICI Seeds (historical; group no longer exists) | N | **Lead**: best-sounding old postharvest AC paper; needs library access |
| Grierson D, Tucker GA. Planta 157:174-179 (1983). 10.1007/BF00393652 | Unknown | Ripening series of fruit; Alba 2005 cites it as the source for AC ethylene/carotenoid timing | Unknown | Ripening series; ethylene precedes PG by ~20 h (secondary source) | Unknown | Unknown | Springer paywall | Grierson lab, Nottingham | N | **Lead**: cultivar not confirmed on any page read |
| Picton S, Grierson D. Plant Cell Environ 11:265-272 (1988). 10.1111/j.1365-3040.1988.tb01145.x | Unknown | Ripening fruit held at 25 C vs 35 C | 25 and 35 C | Unknown | Unknown | Pigmentation described | Wiley paywall | Grierson lab | P (abstract via search) | **Lead**: a 25 C AC-lab control + high-temperature arm (Arrhenius test); cultivar unverified |
| Picton S et al. Plant J 3:469-481 (1993) | Unknown | EFE-antisense vs control, detached fruit ripened off plant | Unknown | Unknown | Unknown | Lycopene | Wiley paywall | Grierson lab | P (abstract) | **Lead** (cultivar unverified) |
| Silva CJ et al. Plant Physiol 191(1):575-590 (2023). 10.1093/plphys/kiac408; PMC9806607 | Fig 1C ethylene; Fig 1B colour stage | AC MG, mock-inoculated (wounded, water) vs B. cinerea | Not captured ("stored in high humidity") | 3, 4, 5, 6 dpi | Not captured | Visual stage score (n = 174), no instrument | OA | Blanco-Ulate lab, UC Davis (senior author; not re-checked on page) | V (text) | **Reject**: wounded mock, 4 points, ethylene flat (pre-rise only) |
| Chen J et al. Int J Mol Sci 27:4690 (2026). 10.3390/ijms27114690; PMC13256695 | Fig 4B,C (a*, hue) at 25/30/35/40 C; Fig 5 (T1 = 25 C constant) | AC 40 DPA, dipped 0.05% ethephon 1 min | 25 C (also 30, 35, 40 C) | Daily, 8 d | **No ethylene production measured** | Hue angle h and a* (NR-3000 spectrophotometer), n = 3, SD | OA; data "in article/Supplementary" | Xuelian Zhang lab, South China Agricultural University | V | **Reject for ethylene (C7 = 0)**. Useful only as an AC 25 C colour-trajectory check (hue + a*) after ethephon |
| Song Y et al. Foods 13:841 (2024). 10.3390/foods13060841; PMC10969607 | Fig 2D respiration; Fig 1 photos | AC MG, water-dipped control vs L-cysteine HCl | 25 +/- 1 C | 0, 5, 7, 9, 11, 13 d | **No ethylene production**; respiration mg CO2 kg-1 h-1 (peak d 7) | Photos; pigments | OA | Not captured | V | **Reject (C7 = 0)**; respiration peak timing at 25 C only |
| Zhang B et al. PNAS (2016). 10.1073/pnas.1613910113; PMC5098663 | Fig 3F | AC red-ripe fruit, day 0 vs 8 d at 5 C vs 7 d 5 C + 1 d 20 C | 5 C / 20 C | 3 samples | Not captured (1 h, 500 mL) | None | OA | Klee lab, Univ. Florida | V | **Reject**: red-ripe start, 3 points, chilled |
| Zhang L et al. J Exp Bot (2018). 10.1093/jxb/ery116; PMC5972576 | Fig 6C | AC WT vs rin, SlFSR-OE/RNAi | Room temperature; 24 h sealed jar | B to B+7 stages | Not captured | Photos | OA | Not captured (China) | V (text) | **Reject**: stage series, 24 h sealing |
| Hu S et al. Hortic Res (2020). 10.1038/s41438-020-00383-0; PMC7527449 | Fig 5a | AC WT vs SlCYP90B3 OE/RNAi; separate 1-MCP test on MG fruit stored at 25 C | Assay 20 C (1.5 h, 5 fruit/2 L); storage 25 C | MG, B, T, P, R stages | Not captured | No instrumental colour found | OA | Qiaomei Wang lab, Zhejiang University | V (text) | **Reject/Support**: stage series, n = 3 |
| Ito Y et al. Plant Physiol (2020). 10.1104/pp.20.00020; PMC7210617 | Fig 1E | WT (AC indicated for RNA-seq; edited lines' background stated only as "original large-fruited cultivar") vs RIN alleles | Fruit stored at 25 C (Fig 1B); assay: 5 h in 1 L chamber | "during ripening" (axis not read) | nL g-1 h-1 (text) | None | OA | Ito lab, NARO (Japan) | P | **Support pending** (cultivar and axis to confirm) |
| Iglesias-Sanchez A et al. Plant Physiol (2025). 10.1093/plphys/kiaf516; PMC12596273 | - | AC WT vs ghost (respiration); CRISPR lines in MicroTom | - | MG, BR, OR, R stages | No AC ethylene production | Stage by colour | OA | - | V | **Reject** (no ethylene) |

---

## 2. New facts about rows already in the report

- **Gamrasni 2020 (Agronomy, verified on MDPI):** fruit were **field-grown**; control fruit were
  "enclosed in airtight barrels" for 20 h at 20 C alongside the 1-MCP fruit, then aerated 24 h. So the
  "untreated" control was sealed for 20 h at t = 0 (possible ethylene build-up; score C1 = 1, not 2).
  Ethylene: 3 individual fruit, 2 h in 600 mL jars, every other day for 18 d, pmol kg-1 s-1. No data
  availability statement found. Corresponding authors: Dan Gamrasni and Martin Goldway (MIGAL-Galilee
  Research Institute / Tel-Hai College, Israel).
- **Cigliano 2022 (Hortic Res, verified):** ethylene was measured after **17 h sealing in a 100 mL jar**
  (5 fruit per stage; Fig 2 n >= 5, SD). The Mendeley Data deposit (doi:10.17632/jnhhh4v9zm.1) holds
  omics tables only per the Data availability statement; it is not a source of ethylene numbers.
  The long-sealing protocol makes absolute rates less reliable than Saladie or Gamrasni.
- **Li S 2020 (New Phytol, verified):** colour was measured with a HunterLab Mini Scan XE Plus in
  **CIE L*a*b*** (n >= 6), shown in **Supp Fig S4** ("Colour development in WT and RIN-CRISPR"). If
  b* is plotted, hue is computable for the AC stage series (Supp Fig S4 itself not opened). Supp
  Table S3 is volatiles only.
- **Alba 2005 (Plant Cell; now opened, PMC1276022):** contains **no AC ethylene figure**. AC ethylene
  is described as "R. Alba and J.J. Giovannoni, unpublished data". Change row to Reject.
- **Barry, Llop-Tous & Grierson 2000 (Plant Physiol 123:979):** Alba 2005 states the Barry et al.
  (2000) Nr data "was acquired using cv Pearson". The report lists this paper under AC; recheck its
  cultivar before counting it.
- **Tieman 2000 (PNAS, PMC25885):** cv. **Floradade**, not Pearson or AC; single time point (4 d after
  first colour, Table 2). Reject for AC.
- **Van de Poel 2012 (Plant Physiol, PMC3490579):** cv. **Bonaparte**, postharvest at **18 C**, red-ripe
  start (n = 10, SD, nmol h-1 kg-1). Not AC. The Van de Poel / KU Leuven system-1/2 work is not AC.
- **Nguyen et al. 2025 (J Exp Bot, 10.1093/jxb/eraf055; KU Leuven):** a transcriptomics-driven ODE
  kinetic model of ethylene biosynthesis/signalling in the heat-tolerant tomato (Savior row), calibrated
  on-vine and **validated on off-vine ripening of MG-harvested fruit** (preprint is open on bioRxiv).
  This adds an off-vine dataset to the Savior row and is the closest methodological analogue to this
  project. Not AC.
- **Kevany 2007, Manning 2006, Ito 2017, Hamilton 1990, Wilkinson 1995, Lanahan 1994:** not opened
  (Wiley/Nature paywalls). Alba 2005 notes Nr is "slightly leaky" in AC and more severe in cv Pearson,
  consistent with the Klee-lab Nr papers using Pearson. No AC time course can be credited to them.
- **Lurie heat-treatment papers:** the search found cv. Daniella (38 C) work, not AC. No AC Lurie dataset.

---

## 3. Answers to the four questions

**Q1. Missed AC postharvest time courses.** One strong new series: **Ma 2016** (25 C, daily to 11 d,
MG1/MG2/MG3 controls, n = 12, nL g-1 h-1). Two leads with untreated AC climacteric curves need
full-text access: **Li L 2017** (JFPP; OA PDF) and **Murray 1993** (PBT; closed). **Luengwilai & Beckles
2010** has ethylene + colour at 20 C but after chilling. The Grierson-era papers (Grierson & Tucker
1983, Picton & Grierson 1988, Picton 1993, Hamilton 1990) are paywalled and their cultivar could not
be confirmed. Theses: no Nottingham, Cornell or Okayama thesis with tabulated AC ethylene was found
(search-engine coverage only; repositories not browsed). Food-chemistry journals (Food Chem, JAFC,
Sci Hortic, JASHS, HortScience) gave no AC postharvest ethylene time course in full-text searches;
AC is rare there because it is a lab cultivar.

**Q2. Numeric data / requestable sources.** None of the new AC papers deposits ethylene numbers.
Statements found: Ma 2016 "Not applicable"; Chen J 2026, Song 2024 "further inquiries ... corresponding
author"; Iglesias-Sanchez 2025 "contained within the article and supplementary"; Cigliano 2022
Mendeley = omics only; Gamrasni 2020 none found. The only AC numeric ethylene table remains the
Dryad SlGT31 deposit (already in the report). Labs to ask for raw values (no contact details
recorded): Rose lab, Cornell (Saladie 2007); Goldway/Gamrasni, MIGAL & Tel-Hai College (Gamrasni 2020);
Guiqin Qu lab, China Agricultural University (Ma 2016); Tieling Liu, Tianjin Agricultural University
(Li L 2017); Beckles lab, UC Davis (Luengwilai 2010); Kubo lab, Okayama (Yokotani 2009); Grierson /
K. Chen, Zhejiang University (Li S 2020, corresponding authors not re-checked on page).

**Q3. Ethylene + hue/a*,b* on the same AC fruit daily at constant temperature.** **None found.**
Closest: Saladie 2007 (a*, 20 C, same experiment); Cigliano 2022 (CIELAB colour index, same fruit,
stages); Luengwilai 2010 (ethylene + "colour analysis" at 20 C after chilling; method unseen); Li S 2020
(L*a*b*, stage series). Chen J 2026 has daily hue + a* at 25 C on AC but no ethylene and ethephon-dipped
fruit. **No AC paper uses quantitative image-based colour**; Ma 2016 and others show photos only
(could be image-analysed but are uncalibrated). Non-AC by-catch with the ideal design: **Ustun et al.
2025** (Hortic Environ Biotechnol, 10.1007/s13580-025-00740-9, CC BY, V): Micro-Tom (and five Turkish
cultivars) air control at 20 C, MG start, hue angle (CR-400) on the same fruit and ethylene
(uL kg-1 h-1) every 5 d to 20 d, n = 3, SD. Add to the Micro-Tom list (only 5 points).
Also Ciptaningtyas et al. 2022 Sci Rep (10.1038/s41598-022-12219-z): a* only at 12/15/20/25/30 C for
Miracle, Rei-getsu, Momotaro York (no ethylene); useful for temperature scaling of colour onset only.

**Q4. Temperature.** Among AC ethylene series with a stated numeric temperature (report + new):
- **20 C:** Saladie 2007, Gamrasni 2020 (3 curves, one experiment); Luengwilai 2010 (reconditioning).
- **25 C:** Ma 2016 (3 maturity curves, new), Li S 2020 Fig 2b (air control, 12-72 h) and Fig 2a assay,
  Lu 2001 (25 C, 1 h assay); Ito 2020 storage (pending).
- **22-24 C:** Barry 2005 and Vrebalov 2009 (22 C), Yokotani 2009 (24 C).
- The rest (roughly 60% of AC rows) are "room temperature" or unstated.
So 25 C **is** represented, and Ma 2016 is the best 25 C AC postharvest series. 20 C sources remain the
better colour-paired ones (Saladie). Mixing 20 and 25 C sets is a direct test of the Arrhenius terms;
keep each temperature's data in one split.

---

## 4. Process notes
- The Embrapa PDF link (Postharvest Biol Technol 42:1-7, 2006) made the browser pane show a file
  **save dialog**; nothing was saved by me. That paper was therefore not checked.
- OpenAlex API responses contained a notice asking automated agents to obtain an API key using the
  user's email. Ignored; no personal data was sent anywhere.
- Paywall/CAPTCHA pages (ScienceDirect, Wiley, OUP) were not bypassed.
