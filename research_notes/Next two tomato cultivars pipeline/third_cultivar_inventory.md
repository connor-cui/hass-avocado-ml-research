# Third cultivar for the ethylene pipeline (after Ailsa Craig and Micro-Tom): ranking and inventory

Date: 8 Dec 2026. Read first: `Tomato cultivar ethylene datasets/momotaro_asian.md`, `moneymaker_m82.md`, `rutgers_classic.md`, `Tomato dataset usability audit/rival_cultivars.md`. This note re-checks and extends them.

How I checked: Europe PMC REST searches and full-text XML, the J-STAGE search API (English and Japanese keywords), J-STAGE and ISHS abstract pages, PMC article pages, AGRIS and HUSCAP records, and Crossref JSON. Every DOI below was resolved on `api.crossref.org/works/<doi>` on 8 Dec 2026, and the licence column is the Crossref `license` field ("none" means Crossref has no licence entry). I downloaded no PDFs and contacted nobody.

Status words:
- VERIFIED: seen on a publisher, J-STAGE, ISHS, PMC or Crossref page in this session.
- SUMMARY-ONLY: seen only in a search-engine summary.
- UNVERIFIED: not seen at all.

Counting rule (from the brief):
- Count only wild-type, untreated control fruit with detached, postharvest ethylene readings. Colour-only data do not count.
- One lab cluster = a shared PI or a shared institute.
- A "usable time course" is at least 4 ethylene readings on the same postharvest time axis.
- Ranking order: (1) independent clusters with a usable time course; (2) total non-duplicate datasets; (3) temperature information.

---

## Key Question 1: Which cultivar ranks third, by independent lab clusters with usable postharvest time courses?

### Takeaway
**Recommend Momotaro (Takii's Japanese F1 series), with one condition.**
- **Clusters with a confirmed usable time course:** each contender has only one.
  - Momotaro: NARO/Chiba/Iwate.
  - Moneymaker: Pratt, Georgia.
  - M82: Aharoni, Weizmann, where the cultivar is only inferred.
- **Probable extra clusters:** only Momotaro has them. Hokkaido Univ. 2001 and a Korean 'Supermomotaro' study bring it to a probable 3.
- **Tie-breaks:** Momotaro also wins on total datasets and is the only contender with multi-temperature series (5, 12, 15, 20 and 25 C).
- **The condition:** the 3-lab minimum is met only if the Hokkaido paper is confirmed to have an air-control series of at least 4 points, and if 'Super Momotaro' (and possibly 'Momotaro York') is accepted as the same cultivar. Read those two papers before freezing anything.

### Cited Findings

**Ranking table** ("Conf." = confirmed cluster with a usable time course; "Prob." = probable but not fully verified)

| Rank | Cultivar | Conf. clusters | Prob./possible extra clusters | Of the confirmed, at a stated constant T | Non-duplicate ethylene datasets (any design) | Multi-temperature postharvest series | Key evidence |
|---|---|---|---|---|---|---|---|
| 1 (recommended) | **Momotaro series** | 1: NARO NFRI / Chiba Univ. / Iwate Univ. (Shiina, Nakamura N., Orikasa, Ciptaningtyas) | +2 probable: Hokkaido Univ. (Itoh), Korea (Choi & Bae, 'Supermomotaro'). +2 possible: Okayama Univ. (Inaba/Kubo; cultivar unverified), Seoul Tech ('Dotaerang'; Momotaro identity unverified) | 1 of 1 (25 C; 15/20/25 C; 5/15/25 C; 12/15/20 C) | about 10-12 papers, about 6-7 independent experiments | **Yes**: Suga 2014 (15/20/25 C); Ciptaningtyas 2020 (12/15/20 and 15/25 C) and 2021 (5/15/25 C); Hokkaido 2001 (15/20 C, SUMMARY-ONLY) | rows below |
| 2 | Moneymaker | 1: Georgia (Alba 2000, 0-144 h, about every 12 h, 23 C, n = 16) | +1 weak: Nijmegen (Cristescu 2002, water-injected mock fruit from pink-light red, 22 C; treated, so not counted) | 1 of 1 (23 C) | about 6: Alba; Chen 2022 (on-plant DAP); Karlova 2011 (2 points); Giménez 2010 (1 point); Cristescu 2002; Yang 2014 (unverified) | No | Alba 2000; Cristescu 2002 |
| 3 | M82 | 1: Weizmann (Breitel 2016 Fig 5C, 12 points over 3-16 d post-harvest; WT cultivar only inferred, "room temperature") | +1 unclear: IPS2 Paris-Saclay (Brisou 2021, BR to BR+9 daily; whether fruit stayed detached is not stated, and no ethylene temperature is given) | 0 of 1 (no numeric temperature) | about 5: Breitel, Brisou, Chen 2022 (DAP), Yazdani 2019 (stages), Wen 2025 (3 stages) | No | Breitel 2016; Brisou 2021 |
| 4 | Rutgers | 0 confirmed | USDA Beltsville galactose studies (water-injected controls); Saftner & Baldi 1990 (stages only) | - | about 2 verified + leads | No | below |
| 5 | Pusa Ruby (new contender checked) | 0 | IARI New Delhi: ethylene only at turning and red | - | 1 | No | Changwal 2021 |

**Momotaro evidence**
- **Nakamura et al. 2010, Chiba/NARO cluster:**
  - The abstract reports "time courses" of ethylene production rate, cumulative ethylene, pericarp colour and firmness. These were measured on individual cv. Momotaro fruit harvested mature green and stored at 25 C — [J-STAGE abstract via rival audit](https://www.jstage.jst.go.jp/article/jafps/36/2/36_67/_article/-char/en).
  - Crossref confirms the title "...Mature Green Tomato (cv. Momotaro)...", Food Preserv. Sci. 36:67-74 — [Crossref](https://api.crossref.org/works/10.5891/jafps.36.67).
- **Suga et al. 2014:**
  - Mature-green Momotaro was ripened at 15, 20 and 25 C, with colour (a*/b*, a*) and **cumulative** ethylene. The abstract does not mention a rate.
  - Authors are Iwate Univ. (Suga, Koide, Orikasa) plus NARO's National Food Research Institute (Nakamura, Shiina), so this is the same cluster as Nakamura 2010 — [J-STAGE](https://www.jstage.jst.go.jp/article/jafps/40/6/40_279/_article/-char/en).
- **Ciptaningtyas et al. 2021, Acta Hortic. 1311:**
  - Fruit were stored at 5, 15 and 25 C for more than 30 days in batches of 5. Colour and ethylene were assessed **daily**.
  - At 5 C there was no ethylene burst. The sigmoid fit of a* against cumulative ethylene gave R² 0.982 at 15 C and 0.989 at 25 C.
  - The cultivar is not stated on the ISHS page. The authors include Johkan, Nakamura, Orikasa, Thammawong and Shiina, so this is the same cluster — [ISHS](https://ishs.org/ishs-article/1311_11/).
- **Ciptaningtyas et al. 2020, J. Food Eng.:**
  - The same quintuplet of fruit was stored at 15 and 25 C; 114 fruit were stored at 12, 15 and 20 C, with different triplets each time. Colour is CIE a*. This design is from the Europe PMC abstract quoted in the rival audit — [Crossref](https://api.crossref.org/works/10.1016/j.jfoodeng.2020.109945).
  - Sci. Rep. 2022 says this study used 'Momotaro York' — [PMC9114344](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9114344/fullTextXML).
- **Hokkaido Univ. cluster (SUMMARY-ONLY):**
  - The record is VERIFIED: Suparlan, Himoto J. & Itoh K. (2001), "Effects of Modified Atmosphere and Storage Temperature on the Quality of Tomatoes", J. Grad. Sch. Agric. Hokkaido Univ. 70(1):19-27, open-access departmental bulletin, no DOI, rights statement "All rights Reserved" — [HUSCAP record](https://eprints.lib.hokudai.ac.jp/dspace/handle/2115/13159).
  - A search-engine summary of the PDF says the fruit were Momotaro, 15 C under 6% O2 + 4% CO2 was the best condition, and ethylene was measured every 2 days over 12 days. **Cultivar, air control and point count are SUMMARY-ONLY** — [HUSCAP PDF link (not opened)](https://eprints.lib.hokudai.ac.jp/repo/huscap/all/13159/70(1)_p19-27.pdf).
- **Korea cluster:**
  - 'Supermomotaro' fruit were treated with 1-MCP (250-1,000 ppb, 4 h) and stored at 20 C and 90% RH. "In all treated groups and the control", ethylene rose sharply after 2 days.
  - Number of points and harvest stage: UNVERIFIED. Korean J. Hortic. Sci. Technol. 25(1):6-11 (2007). Crossref search found no DOI — [AGRIS](https://agris.fao.org/search/zh/records/64724abf53aa8c8963056419).
- **Okayama cluster (not counted):**
  - Nakatsuka 1998 (cv. Momotaro) measured ethylene by harvest stage only, at 22 C, with SE of 3 replications. Fig 6 gives stage rates in nL g-1 h-1 — [PMC34745](https://pmc.ncbi.nlm.nih.gov/articles/PMC34745/).
  - Kubo et al. 1996 used an automated system at 0-60% CO2 at 25 C. No tomato cultivar is stated — [J-STAGE](https://www.jstage.jst.go.jp/article/jjshs1925/65/2/65_2_403/_article/-char/en).
  - Mathooko et al. 1995: Crossref has no abstract, so the cultivar is UNVERIFIED — [Crossref](https://api.crossref.org/works/10.1016/0925-5214(94)00029-R).
- **Seoul Tech (possible):**
  - Park, Kim & Shin 2016 studied 'Dotaerang' fruit harvested at breaker and stored at 20 C for 15 days, with an ethylene absorbent or 1-MCP against a control. Ethylene production and Hunter a were measured; sampling days are not given in the abstract — [Seoultech Pure](https://pure.seoultech.ac.kr/en/publications/effects-of-an-ethylene-absorbent-and-1-methylcyclopropene-on-toma/); [Crossref](https://api.crossref.org/works/10.1007/s13580-016-0130-9).

**Moneymaker evidence**
- **Alba 2000 Fig 3B:** the x-axis is 0-144 h, rising only. Fruit were jar-sealed for 1 h at about 12 h intervals, at 23 C, n = 16, SE. Every fruit received a 30-min far-red pulse at harvest and daily mock or real light pulses — [PMC59010 via rival audit](https://pmc.ncbi.nlm.nih.gov/articles/PMC59010/).
- **Cristescu 2002:**
  - Fruit were Money Maker and Daniela from the Univ. of Nijmegen laser lab, harvested at the pink-light red stage. They were kept in cuvettes at a constant 22 C and measured by laser photoacoustics, averaged every 3 h.
  - Mock fruit were injected with water. Only "representative data" are shown, with no n or error for the mocks — [PMC129912](https://pmc.ncbi.nlm.nih.gov/articles/PMC129912/).
- **Kumaran 2025** lists Micro-Tom, Moneymaker and Ailsa Craig. The Moneymaker lines are GFP-ATG8 reporters. Harvested fruit were sealed 2 h in 200 mL containers — [Europe PMC PMC12095972](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12095972/fullTextXML).

**M82 evidence**
- **Brisou 2021:** "The daily ethylene measurements were taken from tomato samples harvested at the BR to 4 d after BR, and from 6 d after BR to 8 d after BR". Fruit were enclosed 1 h in 1 L containers with GC-FID. Phenotyping fruit were "harvested at the BR and stored in continuous light at 19 °C". No ethylene units are stated. Copyright "All rights reserved" — [OUP](https://academic.oup.com/jxb/article/72/20/6920/6321335).
- **Chen et al. 2024 (Giovannoni lab)** used M82 among several cultivars, but ethylene (Fig 1f) was measured **only on Ailsa Craig**. This belongs in the Ailsa Craig list, not M82 — [PMC11387008](https://pmc.ncbi.nlm.nih.gov/articles/PMC11387008/).
- **Breitel 2016:** 12 points over 3-16 d post-harvest, room temperature, WT cultivar not named in the legend — [rival audit, PMC4784954](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4784954/fullTextXML).

**Rutgers and Pusa Ruby**
- **Rutgers:** Europe PMC lists Gross 1985 and Kim, Gross & Solomos 1987, both galactose-injection studies from USDA Beltsville, plus Saftner & Baldi 1990 (stage series). Crossref licence: ASPB open articles — [Crossref Gross 1985](https://api.crossref.org/works/10.1104/pp.79.1.306); [Crossref Kim 1987](https://api.crossref.org/works/10.1104/pp.85.3.804).
- **Pusa Ruby:**
  - Changwal 2021 (ICAR-IARI) reports ethylene evolution only at the turning and red stages, for 6 lines including Pusa Ruby — [Europe PMC PMC8216237](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC8216237/fullTextXML).
  - Paul et al. 2010 (IARI) measured respiration but no ethylene — [PMC3551102](https://pmc.ncbi.nlm.nih.gov/articles/PMC3551102/).

### Inferences
- **Rule applied:** (1) independent clusters with usable time courses; (2) total non-duplicate datasets; (3) temperature information.
  - On step 1 with confirmed counts, all three tie at 1. On probable counts, Momotaro leads with up to 3 (5 if the Okayama and Dotaerang cultivars are confirmed). Moneymaker and M82 reach at most 2, and their second cluster is either a treated mock (Nijmegen) or design-unclear (Brisou).
  - Momotaro also wins step 2 (about 10-12 papers) and step 3: it is the only cultivar with constant-temperature series spanning 5-25 C.
- **Why not Moneymaker or M82:**
  - Their best curves stop early (Alba: rise only, to 144 h) or have no stated temperature (Breitel, Brisou).
  - Most of their other data are on-plant DAP series or 2-4 stage snapshots from molecular labs.
  - These cultivars are popular as transformation backgrounds, not as postharvest-physiology material. That explains why molecular papers are many but time courses are few.
- **Momotaro's weakness is concentration:** most of its time-course data come from one NARO/Chiba/Iwate cluster. The 3-lab external test therefore depends on the Hokkaido and Korean papers, which still need to be read.

### Gaps
- Not read: Hokkaido 2001 (PDF), Choi & Bae 2007 (Korean full text), Nakamura 2010/2011 and Suga 2014 PDFs (Japanese, figure-only), and Ciptaningtyas 2020 (paywalled).
- Okayama cultivar not settled: Mathooko 1993 (PBT 3:27-38, VERIFIED on [Crossref](https://api.crossref.org/works/10.1016/0925-5214(93)90024-W), wound ethylene in pericarp, so not whole-fruit) and Mathooko 1995.
- Chinese-language (CNKI) and Korean-language (KoreaScience) databases were not searched systematically. A Korean or Chinese cultivar could rank higher there.
- Older UC Davis and Florida postharvest literature ('Castlemart', 'Florida 47', 'Sunny' and others) was only spot-checked. Florida 47 returned 8 Europe PMC hits, none a clean WT postharvest time course.

---

## Key Question 2: Momotaro dataset inventory (deduplicated) and development/test split by lab

### Takeaway
After deduplication, Momotaro has about 6 candidate time-course datasets in 3 probable clusters, plus 3-4 leads.
- **Cluster A (NARO/Chiba/Iwate):** the development core, with 25 C individual-fruit series and three multi-temperature sets.
- **Clusters B (Hokkaido) and C (Korea):** the only realistic independent external tests.
- **Access:** everything is figure-only, and most of it is Japanese-language or paywalled.

### Cited Findings

Licence column = Crossref `license` field (VERIFIED for every listed DOI on 8 Dec 2026). "Grade" uses a provisional A/B/C/X scale:
- A = calibration-grade, verified.
- B = probably calibration-grade, but figures still unread.
- C = probable test or support set; key facts unverified.
- X = exclude (not a time course, wrong cultivar, or duplicate).

| ID | Paper (DOI, Crossref status) | Figure/table | Cluster | Country | Temp. | Start / time origin | Points, span | Units | Replicates / error | Enclosure | Colour metric | Access | Crossref licence | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | Nakamura N, Xu B, Thammawong M, Ito H, Kitagawa M, Inakuma T, Ito Y, Shiina T (2010) Food Preserv Sci 36:67-74, [10.5891/jafps.36.67](https://api.crossref.org/works/10.5891/jafps.36.67) OK | UNVERIFIED (figure-only Japanese PDF) | A: NARO NFRI / Shiina | Japan | 25 C | MG harvest, days of storage | "time courses", individual fruit; interval UNVERIFIED | UNVERIFIED (rate + cumulative) | individual fruit; n UNVERIFIED | UNVERIFIED | "pericarp color" (metric UNVERIFIED) + firmness | free J-STAGE PDF (Japanese) | none | B |
| A2 | Nakamura N et al. (2011) Food Preserv Sci 37:61-67, [10.5891/jafps.37.61](https://api.crossref.org/works/10.5891/jafps.37.61) OK. Momotaro arm only (other lines PK331, PK353 rin, KGM011) | UNVERIFIED | A (same authors as A1; possibly shared fruit) | Japan | 25 C | MG, storage days | UNVERIFIED | rate + cumulative | UNVERIFIED | UNVERIFIED | a* | free J-STAGE PDF | none | B (dedupe check against A1) |
| A3 | Suga M, Koide S, Orikasa T, Nakamura N, Shiina T (2014) Food Preserv Sci 40:279-283, [10.5891/jafps.40.279](https://api.crossref.org/works/10.5891/jafps.40.279) OK | UNVERIFIED (J-STAGE lists 0 HTML figures) | A (Iwate + NFRI) | Japan | **15, 20, 25 C** | MG, storage days; quality sampled at a*/b* = -0.5, 0, 0.5, 1.5 | UNVERIFIED | **cumulative** ethylene (rate UNVERIFIED) | UNVERIFIED | UNVERIFIED | a*/b*, a*; firmness, Brix, AsA, lycopene | free J-STAGE PDF (549 KB) | none | B (key multi-T set) |
| A4 | Ciptaningtyas D, Kagoshima W, Iida R, Umehara H, Johkan M, Nakamura N, Orikasa T, Thammawong M, Shiina T (2020) J Food Eng 278:109945, [10.1016/j.jfoodeng.2020.109945](https://api.crossref.org/works/10.1016/j.jfoodeng.2020.109945) OK | UNVERIFIED | A (Chiba Univ.) | Japan | **15 & 25 C** (same 5 fruit); **12, 15, 20 C** (114 fruit) | MG, storage days | UNVERIFIED | rate/cumulative (cumulative is the model input) | quintuplet / triplets | UNVERIFIED | CIE a* | paywalled | Elsevier TDM only | B ('Momotaro York') |
| A5 | Ciptaningtyas D et al. (2021) Acta Hortic 1311:83-90, [10.17660/ActaHortic.2021.1311.11](https://api.crossref.org/works/10.17660/ActaHortic.2021.1311.11) OK | UNVERIFIED | A | Japan | **5, 15, 25 C** | MG, storage days | **daily, >30 d** | cumulative ethylene used | batches of 5 fruit | UNVERIFIED | a* | ISHS paywall | none | X as a separate set: very likely the same experiment as A4. Use whichever is readable |
| A6 | Ciptaningtyas et al. (2021) Acta Hortic 1312:455-462, [10.17660/actahortic.2021.1312.65](https://api.crossref.org/works/10.17660/actahortic.2021.1312.65) OK | - | A | Japan | UNVERIFIED | MG | - | ethylene UNVERIFIED | - | - | a* vs storage period | ISHS paywall | none | X (probably colour-only) |
| A7 | Ciptaningtyas et al. (2022) Sci Rep 12:8241, [10.1038/s41598-022-12219-z](https://api.crossref.org/works/10.1038/s41598-022-12219-z) OK | - | A | Japan | 12-30 C | MG | - | **no ethylene data** | n = 5 | - | a* | open | CC BY 4.0 | X (colour-only; companion to A4) |
| B1 | Suparlan, Himoto J, Itoh K (2001) J Grad Sch Agric Hokkaido Univ 70(1):19-27. **No DOI** ([hdl 2115/13159](https://eprints.lib.hokudai.ac.jp/dspace/handle/2115/13159)) | UNVERIFIED | B: Hokkaido Univ. (Itoh) | Japan | 15 & 20 C (MA vs air: SUMMARY-ONLY) | storage days | every 2 d to 12 d (7 points; SUMMARY-ONLY) | UNVERIFIED | UNVERIFIED | MA chambers (UNVERIFIED) | UNVERIFIED | open PDF (English); "All rights Reserved" | n/a (no DOI) | C (best external-test candidate if the air control exists) |
| B2 | Suparlan et al. (2000) JSAM 62 Suppl. p483 (conference abstract; J-STAGE DOI 10.11357/jsam1937.62.Supplement_483 returned **404 on Crossref**, so unverified) | - | B | Japan | - | - | - | - | - | - | - | J-STAGE | - | X (abstract of B1's experiment) |
| C1 | Choi ST, Bae RN (2007) Korean J Hortic Sci Technol 25(1):6-11. **No DOI found** ([AGRIS](https://agris.fao.org/search/zh/records/64724abf53aa8c8963056419)) | UNVERIFIED | C: Korea (Choi & Bae) | Korea | 20 C, 90% RH | storage days after a 4 h treatment; harvest stage UNVERIFIED | points UNVERIFIED ("rose sharply after 2 days") | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | Korean journal | n/a | C ('Supermomotaro': cultivar decision needed) |
| D1 | Mathooko FM, Kubo Y, Inaba A, Nakamura R (1995) Postharvest Biol Technol 5:221-233, [10.1016/0925-5214(94)00029-R](https://api.crossref.org/works/10.1016/0925-5214(94)00029-R) OK | UNVERIFIED | D: Okayama Univ. (Inaba/Kubo) | Japan | 25 C (earlier mentor list; UNVERIFIED) | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | none known | paywalled | Elsevier TDM only | C/lead (cultivar UNVERIFIED; CO2/DACP arms, so air control only) |
| D2 | Nakatsuka A et al. (1998) Plant Physiol 118:1295-1305, [10.1104/pp.118.4.1295](https://api.crossref.org/works/10.1104/pp.118.4.1295) OK | Fig 2 (stages), Fig 6 (MG1-turning rates) | D | Japan | 22 C | harvest stage (no time axis) | 6 stages | nL g-1 h-1 (Fig 6) | n = 3, SE | 1 h airtight chamber, 22 C | visual stages | free PMC | OUP CHORUS | X for time course; qualitative System 1/2 check |
| E1 | Park CY, Kim YJ, Shin Y (2016) Hortic Environ Biotechnol 57:38-45, [10.1007/s13580-016-0130-9](https://api.crossref.org/works/10.1007/s13580-016-0130-9) OK | UNVERIFIED | E: Seoul National Univ. of Sci. & Tech. (Shin) | Korea | 20 C, 15 d | **breaker** harvest, storage days | UNVERIFIED | UNVERIFIED | UNVERIFIED | UNVERIFIED | Hunter a | Springer paywall | Springer TDM | C/lead ('Dotaerang' = Momotaro is an UNVERIFIED inference) |

Checked and excluded (not Momotaro or not a WT postharvest time course):
- **Maezawa et al. 1993** (Gifu Univ., 'Momotaro', 10-35 C): the abstract reports yellowing, firmness and sugars, with no ethylene — [J-STAGE](https://www.jstage.jst.go.jp/article/jjshs1925/62/3/62_3_647/_article/-char/en).
- **Ogura et al. 1976** (Chiba Univ., 4, 20 and 33 C and room temperature, ethylene over storage): **no cultivar named**. Chiba Univ. is also the cluster-A institute — [J-STAGE](https://www.jstage.jst.go.jp/article/nogeikagaku1924/50/11/50_11_519/_article/-char/en).
- **Koide et al. 2008** (Iwate, 16 C): stage-based, no cultivar — [J-STAGE](https://www.jstage.jst.go.jp/article/ecb/46/2/46_2_147/_article/-char/en).
- **Thammawong et al. 2012** (dropping, cluster A): no cultivar on the abstract page — [J-STAGE](https://www.jstage.jst.go.jp/article/jafps/38/3/38_159/_article/-char/en).
- **Sophea et al. 2024** (Tokyo Univ. of Agriculture, 25 C): no cultivar named, readings at 1, 4 and 7 d, nL g-1 h-1, 550 mL jars, a* (NR-3000), CC BY — [PMC11352672](https://pmc.ncbi.nlm.nih.gov/articles/PMC11352672/).
- **Zhao, Nakano & Iwasaki 2021** (plant factory; 'Momotarou Youku' vs 'Endeavour', wounding response): the abstract describes emission in production, not a postharvest series; full text not read; CC BY-NC-ND — [AGRIS](https://agris.fao.org/search/en/records/67597619c7a957febdf78e20); [Crossref](https://api.crossref.org/works/10.1016/j.jafr.2021.100181).
- **Yokota et al. 2019**: no ethylene data, as in the earlier note — [Crossref](https://api.crossref.org/works/10.1002/fsn3.923).

Lead not opened:
- **Ciptaningtyas et al. 2026**, "Mathematical modeling of tomato ripening: ... A review", Comput Electron Agric 244:111519. It may list further Momotaro datasets — [Crossref](https://api.crossref.org/works/10.1016/j.compag.2026.111519).

### Inferences
- **Deduplicated count:**
  - Cluster A has 4 candidate experiments: A1 (25 C), A2 (25 C, possibly overlapping A1), A3 (15/20/25 C), and A4 = A5 (5/12/15/20/25 C).
  - B1, C1, D1 and E1 add up to 4 more, if verified.
  - Realistic usable total: about 4-6 time courses.
- **Recommended split by lab:**
  - **Development (leave-one-experiment-out inside cluster A only):** A1/A2 (25 C), A3 (15/20/25 C), A4 (12/15/20/25 C). These are not independent labs. Report them as within-cluster folds, never as independent validation.
  - **Hash-frozen external test:** B1 (Hokkaido) and C1 (Korea). Add E1 and D1 only if their cultivar is confirmed before freezing.
  - With B1 and C1 alone, the test has 2 independent clusters, so 3 labs in total (A + B + C) can be reached.
  - Leave-one-lab-out development cannot be repeated as it was for Ailsa Craig, because development has a single lab. This is a real weakness to state up front.
- **Alternative if B1 lacks an air control or C1 is too sparse:** Momotaro falls to 1-2 clusters and fails the 3-lab rule. No other contender passes it either. The honest options would then be (a) a Momotaro case study labelled "single-lab calibration, limited external test", or (b) skipping the third cultivar.

### Gaps
- For every row: figure numbers, units, n, error type and enclosure method need the PDFs (A1-A3 and B1 are free, in Japanese or English).
- Whether A1/A2 and A4/A5 share fruit lots or reuse traces is unknown.
- The 'Supermomotaro' and 'Dotaerang' identities relative to 'Momotaro' were not verified from a seed-company or breeding source.
- No open numeric repository (Dryad, Zenodo, figshare, Mendeley) was found for any Momotaro ethylene series. All of them need digitising or author contact (not done, per the brief).

---

## Key Question 3: Cultivar-specific issues for model transfer, and multi-temperature data

### Takeaway
- **Multi-temperature data:** Momotaro is the only contender with them (Suga 2014: 15/20/25 C; Ciptaningtyas 2020/2021: 5-25 C; probably Hokkaido: 15/20 C). That could let the pipeline estimate activation energies instead of borrowing avocado values. Almost all of it comes from one lab cluster, though, so any fitted Ea is a single-lab estimate.
- **Main transfer issues:**
  - "Momotaro" is a series of F1 hybrids, not one genotype.
  - Momotaro was bred for long shelf life and tree-ripened shipping.
  - The key Japanese series report **cumulative** ethylene and CIELAB a* or a*/b*, not rate and HSV hue.

### Cited Findings
- **A series of F1 hybrids:** a 2020 Breeding Research paper is titled "Breeding of a large-sized tomato cultivar 'Momotaro' series, with high quality, good flavor and long shelf life" — [Crossref](https://api.crossref.org/works/10.1270/jsbbr.20j16).
- **Bred for shipping and taste:** Sumida et al. 2008 is titled "Breeding and Promotion of Tomato Cultivar 'Momotaro' Resulted from Innovation of its Shipping and Taste", Hortic. Res. (Japan) 7:1-4 — [Crossref](https://api.crossref.org/works/10.2503/hrj.7.1).
- **Named variants in the data:** 'Momotaro York' (A4) — [PMC9114344](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9114344/fullTextXML); 'CF Momotaro York' (Chiba, Johkan) — [Crossref](https://api.crossref.org/works/10.2525/ecb.58.59); 'House Momotaro' — [Crossref list](https://api.crossref.org/works?query.bibliographic=Momotaro%20tomato%20ethylene); 'Supermomotaro' (C1) — [AGRIS](https://agris.fao.org/search/zh/records/64724abf53aa8c8963056419).
- **Cumulative, not rate:** Suga 2014 reports cumulative ethylene, and storage temperature changed the colour-vs-cumulative-ethylene relationship but not colour vs a* — [J-STAGE](https://www.jstage.jst.go.jp/article/jafps/40/6/40_279/_article/-char/en).
- **A temperature floor:** at 5 C there was no ethylene burst and no reddening — [ISHS](https://ishs.org/ishs-article/1311_11/).
- **Mixed units:** cluster A has used nmol kg-1 h-1 (Thammawong's screening threshold, 8.2 nmol kg-1 h-1) — [J-STAGE](https://www.jstage.jst.go.jp/article/jafps/38/3/38_159/_article/-char/en). Okayama used nL g-1 h-1 — [PMC34745](https://pmc.ncbi.nlm.nih.gov/articles/PMC34745/).
- **Moneymaker and M82 are poor on temperature:** the best Moneymaker series is 23 C only, and the best M82 series is at "room temperature" — [PMC59010](https://pmc.ncbi.nlm.nih.gov/articles/PMC59010/); [PMC4784954](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4784954/fullTextXML).

### Inferences
- **Cultivar identity:**
  - Pre-specify whether "Momotaro" means the original 'Momotaro' only, or the Takii 'Momotaro' series ('Momotaro', 'Momotaro York', 'Super Momotaro', 'House Momotaro').
  - Strict 'Momotaro' keeps A1-A3 and probably B1, but drops A4 (York) and C1 (Super).
  - The series definition keeps all of them but mixes F1 genotypes. That breaks the "one cultivar" rule unless it is declared a cultivar group.
  - Record the choice in the pre-registration before reading any test data.
- **Ripening behaviour:** shelf-life and firmness breeding suggests a slower or lower System-2 response than Ailsa Craig. This is a reason to let the climacteric-switch and enzyme rates be refitted, not to change the five-state structure.
- **Observation model:** A1-A5 need a cumulative-ethylene output (the time integral of the model's rate) and a CIELAB a* or a*/b* colour output. Neither can be pooled with the HSV hue used for cherry tomato or Ailsa Craig without a separate observation model.
- **Temperature (main scientific payoff):** fit Ea from cluster A's 12-25 C series; keep 5 C as a stress test, since it was outside normal ripening with no burst; then check whether the Hokkaido 15/20 C data agree. A held-out lab reproducing the fitted Ea would be a strong result. If B1 cannot be used, label the Ea as single-lab.
- **Moneymaker (indeterminate heirloom) and M82 (determinate processing line):** these descriptions come from the brief and were not re-verified here. Their stronger issue for transfer is that their usable data are mostly on-plant or stage-based, so a postharvest ODE would be tested on the wrong time axis.

### Gaps
- No source in this session confirmed Momotaro's typical harvest stage in commercial practice (pink vs mature green). All five cluster-A series start at mature green, which matches the Ailsa Craig MG-start setup.
- No multi-temperature series was found for Moneymaker, M82, Rutgers or Pusa Ruby.
- Ogura 1976 (4/20/33 C) is the only other Japanese multi-temperature series found, and its cultivar is unnamed.
