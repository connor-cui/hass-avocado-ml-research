# Ailsa Craig (AC) WT stage-series ethylene datasets: usability audit

Audit date: 2 Dec 2026. Rubric: `00_rubric.md` (C1-C10, 0/1/2, max 20).
Sources read: full text via NCBI PMC efetch (JATS XML) or PMC/OUP web pages, plus the Dryad landing page. Nothing was downloaded. Figure images were **not** viewed, because that would have meant downloading them. The one exception is Chen 2022 Fig 1, which already exists locally in the project (`data/images/wt_research/source_figures/CHE22_fig1_high.png`).
"(p)" = provisional score. It rests on text only and needs the figure axis or curve checked before use. "unverified" = not stated in any text I could read.

## Summary table

| # | Dataset (fig) | Lab cluster | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | C9 | C10 | Total | Verdict | Fruit detached and held at known T between stages? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Chen H 2022 IJMS (Fig 1B), AC arm | E Tsukuba (Wang/Ezura) | 2 | 1 | 2 | 2 | 0 | 1 | 2 | 1 | 1 | 2 | 14 | Support (already integrated) | No. Separate on-vine developmental harvests by DAP |
| 2 | Liu 2016 Sci Rep (Fig 2G) | D Shandong AU (Hao) | 1 | 1 | 2 | 2(p) | 0 | 0 | 1(p) | 0 | 1 | 2 | 10 | Support (weak; empty-vector control) | No. Harvested at each day after breaker |
| 3 | Chen Y 2024 Hortic Res (Fig 1f) | C BTI (Giovannoni) | 1 | 1 | 1(p) | 1(p) | 0 | 0 | 1(p) | 1 | 1 | 1 | 8 | Reject (as data); design of interest | **Yes, detached**, but kept on a lab bench at room temperature with no number given |
| 4 | Vrebalov 2009 Plant Cell (Fig 6A) | C BTI | 1 | 1 | 1(p) | 1(p) | 1 | 0 | 2 | 2 | 1 | 1 | 11 | Support | Not stated; assay at 22 °C |
| 5 | Chen Y 2025 PNAS (Fig 2D, 3D) | C BTI | 2 | 1 | 1(p) | 1(p) | 0 | 0 | 1(p) | 1 | 1 | 1 | 9 | Reject (provisional; SI not opened) | No. Collected by DPA on the plant |
| 6 | Gao 2020 J Exp Bot (Fig 3A) | B CAU (Fu/Luo/Zhu) | 2 | 1 | 1 | 2(p) | 0 | 0 | 2 | 1 | 1 | 1 | 11 | Support | No. Harvested at each stage |
| 7 | Gao 2018 Hortic Res (Fig 5a) | B CAU | 2 | 1 | 1 | 2(p) | 0 | 0 | 1(p) | 1 | 1 | 1 | 10 | Support (borderline) | No. Harvested at each stage |
| 8 | Li S 2018 Plant Physiol (Supp Fig S5; a* in Fig 5B) | B CAU | 2 | 1 | 1(p) | 1(p) | 1 | 1 | 1(p) | 0 | 0 | 1 | 9 | Reject for ethylene (supplement not opened); a* useful | No. "Fruits were picked at" each stage |
| 9 | Li J 2025 Plant J (Fig 2A per lead) | B CAU | 0 | – | – | – | – | – | – | – | 0 | 1 | – | **Reject / not opened** (paywalled; cultivar unconfirmed) | unverified |
| 10 | Dong 2013 Plant Physiol (Fig 5) | A Chongqing U (Chen G/Hu Z) | 2 | 1 | 1 | 2(p) | 0 | 0 | 1(p) | 2 | 1 | 1 | 11 | Support | No. Harvested at each stage |
| 11 | Xie 2014 Sci Rep (Fig 3K) | A Chongqing | 2 | 1 | 1 | 2(p) | 0 | 0 | 1(p) | 2 | 1 | 1 | 11 | Support | No. Harvested at each stage |
| 12 | Guo 2017 Sci Rep (Fig 4A) | A Chongqing | 2 | 1 | 0 | 1(p) | 0 | 0 | 1(p) | 2 | 1 | 1 | 9 | Reject | No. Harvested at each stage |
| 13 | Zhang 2018 Sci Rep (Fig 6A) | A Chongqing | 2 | 1 | 0 | 1 | 0 | 0 | 1(p) | 1 | 1 | 1 | 8 | Reject | No. Harvested at each stage |
| 14 | Hu 2023 J Exp Bot (Fig 3C) + Dryad | A Chongqing | 2 | 1 | 0 | 1(p) | 0 | 0 | 2 | 2 | 2 | 1 | 11 | Support (numbers in Dryad, but 3 points) | No. "Fruits at different ripening stages were sampled" |
| 15 | Barry, Llop-Tous & Grierson 2000 Plant Physiol (text only) | F Nottingham (Grierson) | 2 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 1 | 2 | 7 | Reject | No (stages picked; no time course) |

**No dataset reaches Core.** None has detached fruit held at a stated constant temperature with explicit days after harvest (C2 = 2). In every Br+n series except Chen 2024, "Br+7" means 7 days of **on-vine** ripening in a greenhouse with a day/night cycle (for example 25/18 °C or 27/15 °C). The fruit was picked on the assay day, so Br+7 cannot be mapped to postharvest days at a fixed temperature.

### Independent TEST set? Short answer
- **None is good enough for a quantitative independent test** of a model calibrated on AC *postharvest* time courses. The reasons:
  1. The time axis is on-vine days after breaker, so the physiology differs: attached fruit and a fluctuating greenhouse temperature.
  2. The assay temperature is unstated ("room temperature") in 11 of 14.
  3. Several labs seal fruit for 24 h (Chongqing cluster, Liu 2016), so ethylene accumulates enough to affect the fruit's own production.
  4. There are only 3-5 stage points, and none has hue on the same fruit.
- **Usable as a weak qualitative check** only if the model's clock is aligned at breaker (model Br = the day its colour or ethylene crosses breaker). Compare **normalised shape**: peak day after Br, and the ratios Br+3/peak and Br+7/peak. Fit a per-study scale factor; do not use absolute levels. The best candidates are:
  - Vrebalov 2009: assay 22 °C, nl/g/h, SE, n ≥ 6.
  - Gao 2020: nl g⁻¹ h⁻¹ with a stated formula, 2 h incubation, 5 stages.
  - Dong 2013 and Xie 2014: SE, 4-5 stages including B+14.
  - Hu 2023: means ± SD in Dryad, but only B, B+4, B+7.
- Label any such comparison "external qualitative consistency check", not validation.
- The only design that resembles the model (detached and held) is Chen Y 2024. Its bench temperature is unstated and its stages are not printed, so it cannot be scored as a test either.

### Lab clusters (split by cluster, never by paper)
- **A Chongqing University (Chen Guoping / Hu Zongli):** Dong 2013, Xie 2014, Guo 2017, Zhang 2018, Hu 2023. They share the AC/AC++ stock and the jar protocol: 2-3 h open, then 2 h or 24 h sealed at room temperature.
- **B China Agricultural University (Fu Da-Qi / Luo Yunbo / Zhu Benzhong / Zhu Hongliang):** Gao 2018, Gao 2020, Li S 2018, Li J 2025. Gao 2018 and Gao 2020 have the same first author, stages and 300 ml jar, so a shared WT planting is possible. Grierson is a co-author on Gao 2018 and Gao 2020.
- **C Boyce Thompson Institute (Giovannoni):** Vrebalov 2009, Chen Y 2024, Chen Y 2025. The 2024 and 2025 papers have the same first author in the same period, so shared WT controls are possible.
- **D Shandong Agricultural University (Hao Yu-Jin):** Liu 2016.
- **E Tsukuba (Wang Ning / Ezura):** Chen H 2022, already in the workbook.
- **F Nottingham (Grierson):** Barry 2000.
- Clusters A, B, C, D and E are mutually independent as experiments, with different institutions, years and plantings. F shares an author (Grierson) with B, but the work was done in different labs and years.

---

## 1. Chen H, Bai S, Kusano M, Ezura H, Wang N 2022, IJMS 23:10788, doi 10.3390/ijms231810788 (PMC9501751), AC arm, already integrated

- **Design:** "Measurements of ethylene production were conducted on fruits that were harvested every 5 days for the duration of fruit development, which spanned 20–55 DAP." Bottles were left open 1 h, "incubated for 4 h at room temperate". Glasshouse, Tsukuba, April 2020 to January 2021. These are on-vine developmental harvests, **not detached and held**.
- **Units as printed:** the axis reads "C2H4 (µl/g/hr)", and the Methods give "μL/g fresh weight/h". AC peak in the text: "0.0062 ± 0.00017 μL/g/h".
- **n / error:** the Fig 1 legend says "standard deviation (SD) of five biological replicates", but the Methods say "Three biological replicates were analyzed for each species". This conflict is confirmed.
- **Colour:** photos only (Fig 1A), at all six DAP.
- **Scores:**
  - C1 = 2: untreated AC.
  - C2 = 1: DAP.
  - C3 = 2: 20, 30, 40, 45, 50, 55.
  - C4 = 2: baseline, peak at 50 DAP, decline at 55 DAP.
  - C5 = 0: room temperature not given as a number; glasshouse.
  - C6 = 1: photos at every point (borderline).
  - C7 = 2.
  - C8 = 1: the n conflict.
  - C9 = 1: figure, plus peak numbers in the text.
  - C10 = 2.
  - **Total 14, Support.**
- **Faithfulness of the integrated rows (`CHE22-PDF-AC`):**
  - Rows: DAP 20, 30, 40, 45, 50, 55 → 0.2, 0.5, 0.5, 2.1, 6.2, 2.8 µL/kg/h; SD 0.17 at 50 only; Temp blank.
  - The unit conversion (×1000) and the peak (6.2 ± 0.17) match the text exactly. The local Fig 1B shows the peak at 50 DAP, about 0.002 at 45 and about 0.003 at 55 µL/g/h, which is consistent.
  - The 0.2-0.5 values at 20-40 DAP are below the figure's resolution (axis 0-0.015 µL/g/h). Treat them as "about baseline, ±0.5 µL/kg/h".
  - The blank temperature, the "Days after pollination" origin and the notes are all correct.
  - **Flags:**
    - (a) The AC "Hue Angle" values (32.3 at 20 DAP for a green fruit, 5.1 at 50 DAP) look like OpenCV H on its 0-179 scale (half-degrees). A green fruit at 32° HSV would be orange, and the user's own green day-0 hue is 65.4°. Check this column's colour scale before using it alongside the user's HSV degrees.
    - (b) M82 rows: the text gives the peak as "0.004 ± 0.00107 μL/g/h", but the rows hold 4 (45 DAP) and 4.5 (50 DAP) with no SD. The figure itself shows about 0.0045, so the paper's text and figure disagree slightly. Moneymaker (4.6 ± 0.33), cerasiforme (6 ± 0.24 at 40) and pimpinellifolium (10 ± 0.78 at 45) match the text.
- **Figure:** https://pmc.ncbi.nlm.nih.gov/articles/PMC9501751/figure/ijms-23-10788-f001/

## 2. Liu D-D et al. 2016, Sci Rep 6:31806, doi 10.1038/srep31806 (PMC4997261)

- **Genotype:** "Transgenic plants carrying empty vector (35S::GFP) were used as the control". The Fig 5 legend says "transgenic tomatoes carrying empty vector pBIN-GFP". The paper spells the cultivar "Ailsa Craig" in the Methods. **C1 = 1.**
- **Design:** "Fruits of breaker, 1 day after breaker (B + 1), B + 3, 5, 7, 9, 11, 13, 15, and 17 were harvested and placed in open 500 ml jars for 2 h … sealed and incubated at room temperate for 24 h". Greenhouse "16 h supplemental lighting at 25 °C and 8 h at 16 °C". MG = 45 dpa, B = 55 dpa. On-vine ripening.
- **Units:** not printed in the text (axis not read). Error type and n: not stated in the 2G legend.
- **Colour:** photos (Fig 2D/F).
- **Scores:** C2 = 1, C3 = 2 (10 points), C4 = 2(p), C5 = 0, C6 = 0, C7 = 1(p), C8 = 0, C9 = 1, C10 = 2. **Total 10, Support (weak).**
- The 24 h sealed incubation inflates the levels. It is the longest Br+n series in this set.
- **Figure:** https://pmc.ncbi.nlm.nih.gov/articles/PMC4997261/figure/f2/

## 3. Chen Y, Tang X, Fei Z, Giovannoni JJ 2024, Hortic Res 11:uhae199, doi 10.1093/hr/uhae199 (PMC11387008)

- **Design:** greenhouse at BTI (16 h at 26–29 °C, 8 h at 15–18 °C). Fruits harvested at 7, 10, 15, 20, 30 DPA (7H…30H) were "left on the same lab bench for 42 days"; Fig 1h says "kept at room temperature". **This is the only detached-and-held design**, but no temperature number is given.
- **Ethylene:** Fig 1f, "Ethylene production in 30H and VEH fruits at different ripening stages". The stages and units are not in the legend. The text says "Ethylene was not detected in 7H fruits". The cultivar of panel f is not stated; the text describes "VEH Ailsa Craig tomato fruits". The RNA-seq stages (Fig 3a) are MG, BR, BR+5, BR+10. BR+15 from the earlier lead is unverified.
- **n / error:** Methods: "at least three VEH fruits were held together in a closed container counted as a single biological replicate"; "at least three biological replicates". SE n≥6 applies to panel h only. Ethylene incubation and temperature: not reported (the Methods only say "as previously described").
- **Colour:** visual only; carotenoids are in Fig S3.
- **Scores:** C1 = 1, C2 = 1, C3 = 1(p), C4 = 1(p), C5 = 0, C6 = 0, C7 = 1(p), C8 = 1, C9 = 1, C10 = 1. **Total 8, Reject as data.**
- Its design is useful for testing initial conditions (harvest maturity), if the authors could supply the bench temperature and the days after harvest.
- **Figure:** https://cdn.ncbi.nlm.nih.gov/pmc/blobs/3f4f/11387008/4e20957aa692/uhae199f1.jpg

## 4. Vrebalov J et al. 2009, Plant Cell 21:3041, doi 10.1105/tpc.109.066936 (PMC2782289)

- **Methods:** "Ethylene was measured from fruits by sealing whole fruits in airtight jars for 2 h at 22°C." Plants were "grown under field conditions in Freeville, NY or in greenhouses" (16 h at 27 °C, 8 h at 19 °C). Whether fruit were detached and held is not stated. "Fruit … reached breaker stage uniformly at 37 to 38 DPA."
- **Fig 6A legend:** "Ethylene production (nl/g/h) of transgenic and control fruit at the indicated days after breaker. Standard error is indicated, and a minimum of six fruit per sample". The exact days are on the figure only (not viewed).
- **Control:** "control" or "wild-type"; the RNAi was made in AC. It is not explicitly stated that the controls were AC, and azygous segregants are not mentioned.
- **Colour:** none; HPLC carotenoids only.
- **Scores:** C1 = 1, C2 = 1, C3 = 1(p), C4 = 1(p), C5 = 1, C6 = 0, C7 = 2, C8 = 2, C9 = 1, C10 = 1. **Total 11, Support.**
- **Figure:** https://cdn.ncbi.nlm.nih.gov/pmc/blobs/41d8/2782289/4d039bec519c/tpc2103041f06.jpg

## 5. Chen Y et al. 2025, PNAS 122:e2405894122, doi 10.1073/pnas.2405894122 (PMC11848416)

- **Design:** WT AC (TGRC seed). "Fruits were collected on a series of dates defined as DPA"; greenhouse "16-h light (27 °C) and 8-h dark (15 °C)". "Details of ethylene and texture measurements" are in the SI Appendix, which was not opened (it is a PDF).
- **Ethylene:** Fig 2D (CRISPR vs WT) and Fig 3D (OE vs WT) "at the indicated DPA"; "Error bars indicate SE". Text: the mutant peak was "reduced to 70%" of WT, "occurring 3 d later than WT". Units, DPA points and n are not in the main text. Datasets S01–S10 (xlsx) exist, but their contents were not checked.
- **Colour:** none; lycopene and β-carotene only.
- **Scores:** C1 = 2, C2 = 1, C3 = 1(p), C4 = 1(p), C5 = 0, C6 = 0, C7 = 1(p), C8 = 1, C9 = 1, C10 = 1. **Total 9, Reject (provisional).**
- **Figures:** https://cdn.ncbi.nlm.nih.gov/pmc/blobs/d4f5/11848416/9eb0f4b7cba8/pnas.2405894122fig02.jpg ; https://cdn.ncbi.nlm.nih.gov/pmc/blobs/d4f5/11848416/7a9a4670b0bf/pnas.2405894122fig03.jpg

## 6. Gao Y et al. 2020, J Exp Bot 71:3560, doi 10.1093/jxb/eraa131 (PMC7307841)

- **Design:** "Tomato fruits … at different ripening stages (MG, Br, B+3, B+6, and B+9) were harvested, weighed, and placed at room temperature for 2 h … 300 ml gas-tight jars … incubated at room temperature. After 2 h". "At least three biological replicates, each with three technical replicates". Units: "Ethylene production (nl g−1 h−1)=[C×(300−M)/M]/2". Greenhouse with natural light; no temperatures given.
- **Fig 3A legend:** no error type is stated.
- **Colour:** photos; HPLC carotenoids at B+9 only.
- **Scores:** C1 = 2, C2 = 1, C3 = 1, C4 = 2(p), C5 = 0, C6 = 0, C7 = 2, C8 = 1, C9 = 1, C10 = 1. **Total 11, Support.**
- **Figure:** https://pmc.ncbi.nlm.nih.gov/articles/PMC7307841/figure/F3/

## 7. Gao Y et al. 2018, Hortic Res 5:75, doi 10.1038/s41438-018-0111-5 (PMC6303401)

- **Design:** "harvested at different ripening stages (MG, Br, B + 3, B + 6, and B + 9), weighed, and placed at room temperature for 2 h … 300 ml gastight jars, sealed, and incubated at room temperature for 1 h … normalized for fruit weight. At least three replicates". Units are not in the text. The Fig 5a legend gives no error type.
- **Colour:** carotenoids (B+3, B+10) and chlorophyll.
- **Scores:** C1 = 2, C2 = 1, C3 = 1, C4 = 2(p), C5 = 0, C6 = 0, C7 = 1(p), C8 = 1, C9 = 1, C10 = 1. **Total 10, Support (borderline).**
- The incubation (1 h) differs from Gao 2020 (2 h), so these are separate measurements. A shared planting or WT is still possible.
- **Figure:** https://pmc.ncbi.nlm.nih.gov/articles/PMC6303401/figure/Fig5/

## 8. Li S et al. 2018, Plant Physiol 176:891, doi 10.1104/pp.17.01449 (PMC5761797)

- **Methods:**
  - Greenhouse "at a temperature of 26°C".
  - Ethylene: "each fruit was placed in a gas-tight 300-mL container at 25°C for 1 h".
  - Colour: "hand-held colorimeter (CR-10 Plus) with the CIE L*a*b color system … At least nine biological replicates".
  - Fig 5: "fruits were picked at IM, BK, BK+3, BK+5, and BK+10 stages"; panel B is a*.
- **Ethylene data:** Supplemental Fig S5 only ("Only wild-type fruits showed a burst of ethylene synthesis"). The supplement was not opened, so the stages, units, n and error are unverified.
- **Scores:** C1 = 2, C2 = 1, C3 = 1(p), C4 = 1(p), C5 = 1, C6 = 1 (a* only), C7 = 1(p), C8 = 0, C9 = 0, C10 = 1. **Total 9, Reject for ethylene (provisional).**
- The WT a* stage series (n≥9) could serve as a colour-only shape check.
- **Colour figure:** https://cdn.ncbi.nlm.nih.gov/pmc/blobs/426c/5761797/c3f98d0ad9bb/PP_PP2017RA01449DR1_f5.jpg

## 9. Li J-Y et al. 2025, Plant J 121:e70043, doi 10.1111/tpj.70043

- **Not opened.** Wiley returned 403, Europe PMC and PMC have no full text, and Semantic Scholar lists it as CLOSED.
- The abstract describes acs2, acs4 and acs2/4 CRISPR mutants and does **not name the cultivar**. **The cultivar is not confirmed.**
- The authors (Fu, Luo, Zhu B, Zhu H) place it in cluster B. **Reject until read** (C1 = 0 by rule).

## 10. Dong T et al. 2013, Plant Physiol 163:1026, doi 10.1104/pp.113.224436 (PMC3793022)

- **Design:** AC++. Greenhouse "25°C/18°C day/night"; MG = 35 DPA, B = 38 DPA. Open 100 mL jars 3 h, then "sealed and incubated at room temperate for 24 h".
- **Fig 5:** B, B+3, B+7, B+14; "means of at least three individual fruits. Error bars represent se." Units are not in the text. The legend says "air-tight vials" while the Methods say jars (a minor inconsistency).
- **Colour:** visual; carotenoids by A450.
- **Scores:** C1 = 2, C2 = 1, C3 = 1, C4 = 2(p), C5 = 0, C6 = 0, C7 = 1(p), C8 = 2, C9 = 1, C10 = 1. **Total 11, Support.**
- **Figure:** https://cdn.ncbi.nlm.nih.gov/pmc/blobs/c968/3793022/8e6a02e527da/pp_224436_f5.jpg

## 11. Xie Q et al. 2014, Sci Rep 4:4367, doi 10.1038/srep04367 (PMC3952145)

- **Design:** AC. MG = 32 dpa; breaker stage by colour. "Fruits at B, B + 1, B + 3, B + 7 and B + 14 stages were harvested and placed in open 100 mL jars for 2 h … sealed and incubated at room temperature for 2 h".
- **Fig 3K:** "Ethylene content"; "mean from three replicates with three biological repeats … Error bars indicate SE". Units are not in the text.
- **Colour:** carotenoids (Fig 2G). The postharvest storability photos (Fig 2K, 14 d and 32 d) carry no data.
- **Scores:** C1 = 2, C2 = 1, C3 = 1, C4 = 2(p), C5 = 0, C6 = 0, C7 = 1(p), C8 = 2, C9 = 1, C10 = 1. **Total 11, Support.**
- **Figure:** https://pmc.ncbi.nlm.nih.gov/articles/PMC3952145/figure/f3/

## 12. Guo J-E et al. 2017, Sci Rep 7:7930, doi 10.1038/s41598-017-08512-x (PMC5554242)

- **Design:** AC. Greenhouse "16 h days (25 °C), 8 h nights (18 °C)"; MG = 33 DPA, B = 36 DPA. B, B+4, B+7 harvested; open 100 mL jars 3 h, then "sealed and incubated at room temperate for 24 h".
- **Fig 4A:** "means ± SD of at least three individual fruits", three biological × three technical replicates. Units are not in the text.
- **Scores:** C1 = 2, C2 = 1, C3 = 0, C4 = 1(p), C5 = 0, C6 = 0, C7 = 1(p), C8 = 2, C9 = 1, C10 = 1. **Total 9, Reject.**
- **Figure:** https://pmc.ncbi.nlm.nih.gov/articles/PMC5554242/figure/Fig4/

## 13. Zhang J et al. 2018, Sci Rep 8:3413, doi 10.1038/s41598-018-21672-8 (PMC5821886)

- **Design:** AC++. Greenhouse "25 °C for 16 h (day) and 18 °C for 8 h (night)"; MG = 35 DPA, B = 38 DPA. B, B+4, B+7; open 100 mL jars 3 h, then "stored at the room temperate for 24 h".
- **Fig 6A:** "means from at least three biological repeats". The legend says both "means ± SD" and "Error bars indicate SE" (a conflict). Text: WT peak at B+4, decline at B+7. Units are not in the text.
- **Scores:** C1 = 2, C2 = 1, C3 = 0, C4 = 1, C5 = 0, C6 = 0, C7 = 1(p), C8 = 1, C9 = 1, C10 = 1. **Total 8, Reject.**
- **Figure:** https://pmc.ncbi.nlm.nih.gov/articles/PMC5821886/figure/Fig6/

## 14. Hu Z et al. 2023, J Exp Bot 74(18):5709, doi 10.1093/jxb/erad300; Dryad doi 10.5061/dryad.vdncjsz18

- **Paper:**
  - Glasshouse "16/8 h light/dark cycle at 25/18 °C".
  - "The fruits at different ripening stages were sampled and placed in open jars for 3 h … sealed, left at room temperature for 24 h".
  - Fig 3C: "Ethylene emissions … at the breaker stage (B) and at 4 d and 7 d after breaker (B+4 and B+7 …). All data are means (±SD), n=3."
- **Dryad landing page** (read, not downloaded): the files include **`Ethylene_content.xls` (18.94 KB)**. The description says the datasets hold "the mean and standard deviation of the ethylene production (expressed in nl·g–1·h–1)". The cultivar is "Solanum lycopersicum Mill. var. Ailsa Craig". So the means and SDs for WT are probably in the repository. Downloading them is the user's call.
- **Scores:** C1 = 2, C2 = 1, C3 = 0, C4 = 1(p), C5 = 0, C6 = 0, C7 = 2, C8 = 2, C9 = 2, C10 = 1. **Total 11, Support.** It is limited to 3 points with a 24 h incubation.
- **Links:** https://datadryad.org/dataset/doi:10.5061/dryad.vdncjsz18 ; https://academic.oup.com/jxb/article/74/18/5709/7234859 (Fig 3C)

## 15. Barry CS, Llop-Tous MI, Grierson D 2000, Plant Physiol 123:979, doi 10.1104/pp.123.3.979 (PMC59060)

- **Design:** AC ("standard greenhouse conditions"). "Fruit were harvested and stored in open jars of known volume for 2 h …", then sealed 2 h. No temperature, n or error is given.
- **Data:** no ethylene-production figure; Figs 1-6 are gene expression or a model. The only rates are in the text: MG "less than 0.2 nL g−1 h−1", and control fruit "around 0.5 to 1.0 nL g−1 h−1".
- **Scores:** C1 = 2, C2 = 0, C3 = 0, C4 = 0, C5 = 0, C6 = 0, C7 = 2, C8 = 0, C9 = 1, C10 = 2. **Total 7, Reject.**
- Use only as an order-of-magnitude sanity check for MG and onset levels.

## Corrections to the earlier leads (`ailsa_craig.md`)

- Several rows are described there as "detached". In Liu 2016, Dong, Xie, Guo, Zhang, Gao 2018, Gao 2020 and Hu 2023, fruit were **harvested at each stage** after on-vine ripening. They were detached only for the assay.
- Chen 2022: the n = 5 (legend) vs n = 3 (Methods) conflict is confirmed.
- Hu 2023 was not in the leads. Its Dryad deposit has an ethylene means/SD file.
- Li J 2025 remains unconfirmed for cultivar (paywalled).
- Chen 2024: the stage list for panel f (including BR+15) is not verified from the text.

## Gaps

- Figures were not viewed (no downloads), so the C3/C4/C7 scores marked (p) need the axis and stage labels read from the figure URLs above.
- Not opened: the Li S 2018 supplement (Fig S5), the Chen 2025 SI Appendix and Datasets, the Li J 2025 full text, and the contents of the Dryad xls.
