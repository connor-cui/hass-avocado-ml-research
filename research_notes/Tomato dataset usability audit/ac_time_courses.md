# Ailsa Craig (AC) wild-type time courses: usability audit

Audit date: 2 Dec 2026. Rubric: `00_rubric.md` (C1-C10, 0/1/2, max 20). Leads came from
`../Tomato cultivar ethylene datasets/ailsa_craig.md`; several of them were wrong and are
corrected below. Evidence was read from full text (PMC / Europe PMC / NCBI efetch / MDPI)
and from each figure image at its native resolution. No files were downloaded, no values
were digitised, and no project file other than this one was changed.

Unit note: nL g-1 h-1 = uL kg-1 h-1 (numerically identical). pmol kg-1 s-1 x 0.0866 =
uL kg-1 h-1 at 20 C and 101.325 kPa (24.05 L/mol); this conversion is an assumption.

## Summary table

| # | Dataset (figure) | Lab | Start / temp | Points (days) | Ethylene axis as printed | Colour on same expt | n / error | Score | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Saladie 2007 Fig 2A (+2C) | Rose, Cornell | detached MG, 20 C | daily 0-9 d, drawn as a smoothed line with no markers | Ethylene (nL/g/h) | a* only by stage (MG/Br/Pi/RR), n=20, not on the day axis | 6 fruit; no error bars on 2A | 17 | **Core** (ethylene) |
| 2a | Gamrasni 2020 Fig 2A (MG) | MIGAL, Israel | detached MG, 20 C, 70% RH | 9: d 4,6,8,10,11,13,15,17,18 | Ethylene (pmole kg-1 s-1) | photos only (Fig 1) | n=3, SE | 16 | **Core** (ethylene) |
| 2b | Gamrasni 2020 Fig 2B (BR) | same harvest | detached BR, 20 C | same 9 | same | photos only | n=3, SE | 15 | Core (borderline) |
| 2c | Gamrasni 2020 Fig 2C (EO) | same harvest | detached early orange, 20 C | same 9 | same | photos only | n=3, SE | 15 | Core (borderline) |
| 3 | Cigliano 2022 Fig 2d (+2a) | CNR Portici, Italy | on-plant stages + post-harvest; plants at 25 C | 8 stages: MG,B,B+2,B+4,B+6,B+8,Ph10,Ph30 | Ethylene (nL g-1 h-1) | colour index (CIELAB-derived) B..Ph20 | n>=5, SD | 16 | Support (fails C2 gate) |
| 4 | Yokotani 2009 Fig 5 (WT, no 1-MCP) | Kubo, Okayama | detached 35 DAA (MG), 24 C | 12: d 1,2,3,4,5,7,9,11,13,15,18,20 | Ethylene production (nl g-1 h-1) | none | n=3, SE | 15 | **Core** (ethylene); workbook copy faithful |
| 5 | Lu 2001 Fig 6 (WT) | Lycett/Tucker, Nottingham | from breaker; assay 25 C, storage temp unstated | 11: d 1-11 after breaker | Ethylene (nL.g-1.hr-1) | colour index by stage (Fig 4C), method unstated | 4 fruit; no error bars | 14 | Support |
| 6 | Wang S 2014 Fig 5B (AC) | Ye, Huazhong | detached BR, room temp (no value) | 6: BR, +3, +6, +9, +12, +15 | Ethylene emission (ml kg-1 hr-1) [sic] | photo at BR+6 | 3x3 fruit; bars, type unstated | 12 | Support (shape only) |
| 7 | Barry 2005 Fig 2A (AC) | Giovannoni, Cornell | on-plant stages; assay 22 C | 5: MG, Br, Br+3, Br+7, Br+10 | ethylene nl g-1 h-1 | none | >=8 fruit, SE | 14 | Support (stage) |
| 8 | Becatti 2009 Fig 1 | Ranieri/Tonelli, Pisa-Milan | on-plant, tunnel-grown | stage only (MG/BR/RR per earlier notes; unverified) | unverified | carotenoids (HPLC) | unverified | unverified | Reject (provisional; full text not readable) |
| 9a | Li S 2020 Fig 2b (WT air) | Zhejiang / Grierson | detached MG, 25 C incubator | 6: 0,12,24,36,48,72 h | ET Production (nl g-1 FW h-1) | none for this expt | n>=3, SD | 14 | Support (onset only) |
| 9b | Li S 2020 Fig 2a (WT) | same | on-plant stages | 4: IM, B, B+5, B+10 | same | a* (Fig S4, not opened) | 3 bio reps, SD | 13 | Support; **already in workbook** |
| 10 | Yan 2013 PBT | Kubo, Okayama | - | not opened (paywall + CAPTCHA) | - | - | - | - | Not opened |
| 11 | Alba 2005 Plant Cell | Giovannoni, Cornell | - | **no ethylene data** (text cites "unpublished data") | - | carotenoids (Fig 7) | - | - | Reject |
| 12 | Thompson 1999 Fig 3 (AC) | Grierson/Seymour | on-plant stages; assay 20 C | 4: MG, B, B+3, B+7 | Ethylene nl/g/h | none | 3 fruit pooled in one jar; 3 GC injections; no bars | 13 | Support (stage) |

Bottom line: four AC curves pass the Core gates (Saladie, Yokotani and the Gamrasni MG
curve, plus the borderline Gamrasni BR/EO curves), from three labs. **None of them has
colour measured over time on the same fruit**, so for the hue part of the model the
number of Core AC datasets is zero.

## Corrections to the earlier notes (`ailsa_craig.md`)

- Saladie Fig 2C is **not** a daily a* time course. It is a bar chart of "Color (a index)" at
  four stages (MG, Br, Pi, RR), n=20, measured on different fruit from the six used for
  ethylene. Fig 2A is a smoothed line with no markers and no error bars, so the daily
  values have to be read off an interpolated curve.
- Gamrasni: the plotted points start at **day 4**: days 4, 6, 8, 10, 11, 13, 15, 17 and 18.
  Days 0-3 are missing. The untreated controls were also sealed for 20 h in 30 L airtight
  barrels ("under identical conditions"), so they are mock-treated, not untouched.
- Cigliano: the ethylene stages are MG, B, B+2, B+4, B+6, B+8, Ph10 and Ph30 (not MG, B,
  B+4, B+8). The jar incubation was **17 h**. The assay temperature is not stated. Colour
  and ethylene each used 5 fruit per stage, but the paper never says they were the same
  fruit.
- Thompson 1999: Fig 3 is confirmed as the AC ethylene figure. DOI 10.1104/pp.120.2.383 (it
  appears on the PMC page). Each value is one jar of 3 pooled fruit, so there is no
  biological error estimate.
- Alba 2005: there is no ethylene figure. The AC ethylene pattern is described only in text
  as unpublished data.
- Li 2020 Fig 2a is **already in the integrated workbook** as "Tomato Link" (WT, I11, plus
  RIN-CRISPR-1/2/3) with no author name attached (see section 9).

---

## 1. Saladie et al. 2007, Plant Physiol 144:1012, doi 10.1104/pp.107.097477 (PMC1914194)

- Opened: the PMC full text and the Fig 2 image.
- Design: "Six AC and DFD fruits were harvested at the MG stage and kept at 20°C." Each
  fruit was "sealed ... for 2 h in 475 mL glass jars ... on a daily basis for 9 or 21 d for
  AC or DFD". GC-FID was used. Colour: "Minolta CR300 ... expressing color change using the
  a* chromaticity coordinate". Legend: "for C and D, mean ± se, n = 20".
- Axis as printed: "Ethylene (nL/g/h)" against "Days post MG" (0-25). The AC curve (dashed)
  starts near 2, rises from about day 2, peaks at about 12 around days 5-6 with a shoulder,
  and falls to about 3 by day 9. These are visual readings, not digitised values.
- Scores:
  - C1 = 2. Untreated AC, used as the comparator to DFD.
  - C2 = 2. "detached at the MG stage", with an x axis of "Days post MG".
  - C3 = 2. Measured "on a daily basis for 9 ... d", about 10 points, though drawn as a smooth line.
  - C4 = 2. The curve shows the pre-rise, the peak and the decline.
  - C5 = 2. Fruit "kept at 20°C". The assay temperature is not stated separately (assumed to be the same).
  - C6 = 1. a* only, by stage, on different fruit (n=20), so it cannot be placed on the day axis.
  - C7 = 2. nL/g/h.
  - C8 = 1. n=6 is stated, but Fig 2A has no error bars. The general statement "means and the se" does not show the spread.
  - C9 = 1. Open access, but the PMC image is only 430x366 px and shows a smoothed line.
  - C10 = 2. Rose lab, Cornell. The plants grew in the same Cornell greenhouses as Barry 2005, but this is a different experiment.
- Total: **17, Core** (ethylene module). Harvest maturity: MG. Temperature: 20 C.
  1-MCP/ethylene/propylene: none. Fruit mass: not given.
- Figure: https://cdn.ncbi.nlm.nih.gov/pmc/blobs/c759/1914194/e9a0ba4777ab/pp1441012f02.jpg
  (page: https://pmc.ncbi.nlm.nih.gov/articles/PMC1914194/figure/fig2/). Digitising is
  possible, but the peak shoulder and the day positions will carry noticeable error. A
  higher-resolution publisher figure was not checked.

## 2. Gamrasni et al. 2020, Agronomy 10:1669, doi 10.3390/agronomy10111669 (MDPI, CC-BY)

- Opened: the MDPI HTML full text and the Fig 2 image at 2113x2597 px.
- Methods: "Solanum lycopersicum cv. Ailsa Craig ... grown in an open field." Fruit at MG,
  BR and EO were "harvested in the early morning hours". The controls: "Tomatoes at similar
  ripening stages were enclosed in airtight barrels, under identical conditions served as a
  control. After 20 h at 20 °C, the barrels were opened". For ethylene: "Fruit were held at
  20 °C, 70% RH for 18 days ... three replicates of individual fruit were enclosed every
  other day for 2 h in 600 mL airtight containers ... expressed as pmole kg−1 s−1." Legend:
  "Values are mean ± SE bars (n = 3)."
- Axis as printed: "Ethylene (pmole kg-1 s-1)" against "Days after harvest at 20oC", with
  points at days 4, 6, 8, 10, 11, 13, 15, 17 and 18. The control is the solid line.
  Approximate readings:
  - MG: about 13, 20, 43, 85 (day 10), then 26 (day 11), 30, 39, 38, 23. The peak is about 7.4 uL/kg/h.
  - BR: about 51, 57, 76 (day 8), 65, 22, 38, 33, 21, 21.
  - EO: about 56, 83 (day 6), 77, 42, 34, 37, 27, 22, 22.
- Caution: the MG control falls by about 70% between day 10 and day 11, and all six curves
  share the day-11 sample. That looks like a sampling-day effect, not physiology. Check it
  before weighting the day-11 points.
- Scores for the MG curve:
  - C1 = 1. Mock control: 20 h sealed in a 30 L barrel.
  - C2 = 2. Days after harvest.
  - C3 = 2. Nine points.
  - C4 = 2. Pre-rise (days 4-8), peak (day 10) and decline are all present.
  - C5 = 2. 20 C, constant and stated.
  - C6 = 0. Visual photos only.
  - C7 = 2. A molar rate per mass per time.
  - C8 = 2. n=3, SE.
  - C9 = 1. Open, high-resolution figure.
  - C10 = 2. A separate lab and country.
  - Total: **16, Core**.
- BR curve: C4 = 1 (no pre-rise; the peak is on day 8), total 15. EO curve: C4 = 1 (peak on
  day 6, then decline), total 15. The three curves come from one field harvest and one
  experiment, so treat them as **one dataset family**: one lab with three initial
  maturities. They do not count as three independent datasets.
- Harvest maturity: MG, BR and EO. Temperature: 20 C. 1-MCP: applied only to the treated
  arm, in separate barrels. Mass: not given. The supplement has qPCR only.
- Figure: https://mdpi-res.com/agronomy/agronomy-10-01669/article_deploy/html/images/agronomy-10-01669-g002.png
  (the best-quality figure in this audit).

## 3. Cigliano et al. 2022, Hortic Res 9:uhab042, doi 10.1093/hr/uhab042 (PMC8801724)

- Opened: the PMC full text and the Fig 2 image.
- Methods: "LUC and 'Ailsa Craig' (AC) were also grown in a controlled environment at 25°C
  with a daily light of 16 hours". For ethylene: "5 fruits per stage ... sealed gas-tight
  100-mL jar for 17 hours" with GC-FID. Colour: "Minolta Chromameter CR-400 ... (5 fruits
  per stage) ... CI = (2000·a*)/[L*·(a*2 + b*2)1/2]". Legend: "mean ± sd (n ≥ 5)".
- Axis as printed: Fig 2d "Ethylene (nL g-1 h-1)" against "Fruit stage" (MG, B, B+2, B+4,
  B+6, B+8, Ph 10, Ph 30). The AC curve (solid orange) peaks at about 15.6 at B+4. Fig 2a
  plots "Colour index" against B, B+2, B+4, B+8, Ph10, Ph20 (AC is "ND" at Ph60 and Ph150).
- Scores:
  - C1 = 2. Untreated AC.
  - C2 = 1. Stage labels that map to days after breaker. The pre-B+8 fruit were picked at each stage. The storage conditions for "Ph" (post-harvest) fruit are not given for AC.
  - C3 = 2. Eight points.
  - C4 = 2. Pre-rise, peak and decline are all present.
  - C5 = 1. Growth at 25 C. The assay and post-harvest temperatures are unstated.
  - C6 = 1. Colour index only; a* and b* are not reported separately, so hue cannot be computed. The colour stages do not match the ethylene stages (no MG, B+6 or Ph30 for colour).
  - C7 = 2. nL g-1 h-1.
  - C8 = 2. SD, n>=5.
  - C9 = 1. Open access, but four panels share a 683x385 px image. Small, but the markers are clear.
  - C10 = 2. A separate lab.
- Total: **16, but C2 = 1 fails the Core gate, so Support.** A 17 h sealed incubation lets
  headspace ethylene build up, which could feed back on production.
- Figure: https://cdn.ncbi.nlm.nih.gov/pmc/blobs/deff/8801724/5b8748d9f9b3/uhab042f2.jpg

## 4. Yokotani et al. 2009, J Exp Bot, doi 10.1093/jxb/erp185 (PMC2724697, PMID 19605457)

- Opened: the Europe PMC full-text XML and the Fig 5 image.
- Methods: "Fruit harvested at 35 DAA were stored in an atmosphere with or without 5 ml l−1
  1-MCP ... in an airtight chamber with soda lime at 24 °C. Fruit were removed from the
  chamber daily for ventilation." The assay enclosed fruit "in an airtight chamber for 3 h
  at 24 °C". Legend: "Vertical bars are the SE of three replications."
- Axis as printed: "Ethylene production (nl g-1 h-1)" against "Days after harvest" (0-20).
  The WT minus-1-MCP control has points at days 1, 2, 3, 4, 5, 7, 9, 11, 13, 15, 18 and 20.
- Scores:
  - C1 = 1. The control also sat in an airtight chamber, ventilated only daily, so it is mock-enclosed.
  - C2 = 2.
  - C3 = 2. Twelve points.
  - C4 = 2.
  - C5 = 2. 24 C for both storage and assay.
  - C6 = 0. Colour is not measured.
  - C7 = 2.
  - C8 = 2. SE, n=3.
  - C9 = 1. Open access, 485x367 px, clear markers.
  - C10 = 1. Same Kubo lab as Yan 2013; whether the control is shared is unverified because Yan was not opened.
- Total: **15, Core** (ethylene).
- **Workbook check.** `data/experimental/Ethylene_Integrated_536_With_Hue.xlsx`, read through
  its `.inspect.ndjson` snapshot, has 12 rows. Days 1, 2, 3, 4, 5, 7, 9, 11, 13, 15, 18, 20
  carry values 0.2, 0.2, 0.2, 1.8, 2.9, 4.5, 6.6, 5.1, 3.4, 1.9, 2.2, 1.0. These match the
  figure (my readings: about 0.2, 0.15, 0.2, 1.75, 2.9, 4.55, 6.6, 5.1, 3.45, 2.0, 2.2,
  1.0), so the integration is **faithful** within digitising error. The day set, units, the
  24 C temperature, the n and the soda-lime chamber note are all correct.
  - Gap: the "Std Dev" column is empty, even though the SE bars are readable. The largest are about ±1.1 at day 5 and about ±1.0 at day 9.
- Figure: https://cdn.ncbi.nlm.nih.gov/pmc/blobs/57bb/2724697/74bdb42f9074/jexboterp185f05_ht.jpg

## 5. Lu et al. 2001, Plant Cell 13:1819, doi 10.1105/TPC.010069 (PMC139129)

- Opened: the PMC full text plus the Fig 6 and Fig 4 images.
- Methods: "Fruit were placed in a sealed container at 25°C for 1 hr." Legend: "Daily
  measurements were taken from untransformed control wild-type fruit ... commencing at the
  start of color change. Data are expressed as means of values obtained from four fruit."
  The paper never says whether these fruit were detached, or what temperature they were
  kept at between assays. Plants grew "under glass with minimum day temperatures of 22°C".
  The colour-index method is not described.
- Axis as printed: "Ethylene (nL.g-1.hr-1)" against "Days after breaker" (1-11). The WT
  (open squares) readings are about 2.2, 4.05, 7.2, 7.15, 6.8, 4.75, 3.2, 2.8, 2.2, 2.55,
  2.2. Fig 4C plots "Color index" at MG, B, B+5, B+10, B+20 with ±SE.
- Scores:
  - C1 = 2. Untransformed AC.
  - C2 = 1. Days after breaker; detachment is not stated.
  - C3 = 2. Eleven points.
  - C4 = 1. Rise, peak and decline, but no pre-climacteric baseline.
  - C5 = 1. Assay at 25 C; holding temperature unstated.
  - C6 = 1. Colour index by stage on separate fruit.
  - C7 = 2.
  - C8 = 1. n=4, no error shown.
  - C9 = 1. Clear 470x447 px figure.
  - C10 = 2.
- Total: **14, Support**. A good shape check for the peak at B+3-4 and the decline to about
  30% by B+9.
- Figure: https://cdn.ncbi.nlm.nih.gov/pmc/blobs/cdbb/139129/0403a2e581cf/01-0069f6.jpg

## 6. Wang S et al. 2014, J Exp Bot 65:3005, doi 10.1093/jxb/eru137 (PMC4071821)

- Opened: the NCBI efetch full-text XML and the Fig 5 image.
- Methods: "BR stage fruits ... harvested and kept in sealed containers for 4h and left open
  for 20h each day (16 d) at room temperature (each biological replicate contained three
  fruits) ... three technical and three biological replicates." The glasshouse was at
  ambient temperature ">20 °C".
- Axis as printed: "Ethylene emission (ml kg-1 hr-1)", which is almost certainly a
  mislabel for uL. The text says "a typical peak (6ml kg–1 h–1) at BR+3 d". The x axis is
  BR, BR+3, BR+6, BR+9, BR+12, BR+15. AC readings: about 1.6, 6.2, 4.2, 2.5, 0.7, 0.4,
  with error bars of unstated type.
- Scores:
  - C1 = 2.
  - C2 = 2. Detached at BR, days after harvest.
  - C3 = 2. Six points.
  - C4 = 1. No pre-rise.
  - C5 = 0. "room temperature", no number.
  - C6 = 0. Photo only.
  - C7 = 1. The printed unit is implausible; uL has to be assumed.
  - C8 = 1. n is stated; the error type is not.
  - C9 = 1.
  - C10 = 2.
- Total: **12, Support** (shape only). The fruit sat in a 4 h/day sealed enclosure.
- Figure: https://cdn.ncbi.nlm.nih.gov/pmc/blobs/6523/4071821/c0125f6e9be4/exbotj_eru137_f0005.jpg

## 7. Barry et al. 2005, Plant Physiol 138:267, doi 10.1104/pp.104.057745 (PMC1104181)

- Opened: the PMC full text and the Fig 2 image.
- Methods: for AC, the stages were "mature green (stage1), breaker (stage 2), breaker + 3 d
  (stage 3), breaker + 7 d (stage 4), and breaker + 10 d (stage 5)". Fruit were sealed "in
  airtight jars for 2 h at 22°C". Legend: "means of at least eight individual fruit.
  Vertical bars represent se."
- Axis as printed: "ethylene nl g-1 h-1" against "ripening stage" (1-5, equally spaced
  even though the day gaps differ). The peak is about 6 at stage 4.
  - Caveat: the AC, Gr and Nr-2 lines use near-identical black markers, so telling the AC line apart needs care.
- Scores:
  - C1 = 2.
  - C2 = 1. Stages map to days after breaker; each stage is a separate on-plant harvest.
  - C3 = 1. Five points.
  - C4 = 2.
  - C5 = 1. Assay at 22 C; the greenhouse temperature varies.
  - C6 = 0.
  - C7 = 2.
  - C8 = 2.
  - C9 = 1. 416x566 px.
  - C10 = 2. Giovannoni lab; separate from Saladie, though the same Cornell greenhouses.
- Total: **14, Support** (stage series).
- Figure: https://cdn.ncbi.nlm.nih.gov/pmc/blobs/990c/1104181/6fa0b08d6667/pp1380267f02.jpg

## 8. Becatti et al. 2009, J Agric Food Chem 57:10979, doi 10.1021/jf902555x

- Opened: the abstract only (UniMi IRIS record and Europe PMC). The repository PDF (1.2 MB)
  returned no extractable text in memory, so reading it would have meant saving it to disk,
  which the task rules out. One browser navigation to the PDF URL may have triggered a
  browser download; I did not open or keep any file. The ACS page is paywalled.
- The abstract confirms that "cv Ailsa Craig [was] cultivated under control or UV-B
  depleted conditions until full fruit ripening" and that UV-B depletion "significantly
  decreased ethylene evolution".
- Everything else in the earlier notes is unverified: Fig 1, nL g-1 h-1, MG/BR/RR, SE of
  3 measurements, a 30 min seal "at room temperature".
- Scores: C1 = 2 (from the abstract). C2-C8 are unverified. C9 = 0 (not read).
- Verdict: **Reject (provisional)**. Even if the earlier notes are right, a 3-stage on-plant
  series fails C2 and C3.

## 9. Li S et al. 2020, New Phytol 226:460, doi 10.1111/nph.16362 (PMC7154718)

- Opened: the Europe PMC full-text XML and the Fig 2 image.
- Methods: ethylene was measured with "each fruit ... placed in a sealed gas-tight 300 ml
  container at 25°C for 1 h". The treatments used "an air-tight 1-l plastic container with
  100 ppm ET, 1000 ppm propylene or 10 ppm 1-MCP ... continually in an incubator ... at
  25°C ... The gas environments (air, ET, propylene, 1-MCP) were replenished every 24 h."
  The legend instead says propylene was replenished "every 12 h", which is an internal
  inconsistency. Legend: "(a) ... average of three biological replicates. (b) ... The error
  bars represent mean ± SD". Colour: "Hunter Lab Mini Scan XE Plus colorimeter ... CIE
  L*a*b" (Fig S4; the supplement was not opened).
- **9a, Fig 2b WT air control.** Axis "ET Production (nl g-1 FW h-1)" against 0, 12, 24,
  36, 48, 72 h. WT readings: about 1.6, 1.7, 1.6, 3.6, 5.0, 5.0.
  - The air control sat in a closed 1 L container that was refreshed only daily, so it was exposed to its own ethylene. It is not a free-air control.
  - Scores:
    - C1 = 1.
    - C2 = 2.
    - C3 = 2.
    - C4 = 0. Pre-rise and onset only; no peak or decline in 72 h.
    - C5 = 2. 25 C.
    - C6 = 0.
    - C7 = 2.
    - C8 = 2.
    - C9 = 1.
    - C10 = 2.
  - Total: **14, Support**. Useful only to test onset timing at 25 C, the user's own temperature.
- **9b, Fig 2a WT stages IM, B, B+5, B+10.**
  - Scores:
    - C1 = 2.
    - C2 = 1.
    - C3 = 1.
    - C4 = 2.
    - C5 = 1. Assay at 25 C; glasshouse at 26 C.
    - C6 = 1. a* in Fig S4, unverified.
    - C7 = 2.
    - C8 = 2.
    - C9 = 1.
    - C10 = 0. Workbook duplicate; see below.
  - Total: **13, Support**.
  - **Duplicate:** the workbook rows "WT" / "Tomato Link" / "IM, B, B+5, B+10 stages", with values 0.3, 5.6, 9, 7 at mapped days 25/38/43/48, plus RIN-CRISPR-1/2/3, are this figure. Fig 1b of Li 2020 supplies the "25, 38, 43, 48 dpa" ages.
  - Workbook discrepancies:
    - (i) The workbook note says "SE"; the legend says SD.
    - (ii) The workbook note says "assay temperature not reported"; Methods give 25 C for 1 h.
    - (iii) My readings are about 0.33, 5.4, 9.5 and 7.1, so the workbook's B+5 value of 9 is about 5% low.
    - (iv) The "Reference" cell does not name Li et al. 2020.
- Figure: https://cdn.ncbi.nlm.nih.gov/pmc/blobs/5337/7154718/0eec11714ea0/NPH-226-460-g002.jpg

## 10. Yan et al. 2013, Postharvest Biol Technol 86:159, doi 10.1016/j.postharvbio.2013.06.028

- Not opened. ScienceDirect returned a CAPTCHA (HTTP 403), which I did not attempt. Semantic
  Scholar lists the paper as CLOSED with the abstract withheld. It is not in Europe PMC.
- All rubric items are unverified, and C9 = 0. Verdict: **cannot be used now.** It is the
  same Kubo lab as Yokotani 2009 (shared authors Yokotani and Kubo), so check for a shared
  control if it is ever obtained.

## 11. Alba et al. 2005, Plant Cell 17:2954, doi 10.1105/tpc.105.036053 (PMC1276022)

- Opened: the PMC full text, all figure captions and the supplemental list.
- There is **no ethylene measurement figure or table**. The ethylene pattern appears only in
  text: "Our analyses of Ailsa Craig fruit (R. Alba and J.J. Giovannoni, unpublished data)
  consistently indicate ... increasing for the first 4 to 7 d of ripening and then dropping
  to ∼25 to 50% of maximal levels". Carotenoids (Fig 7, HPLC, n=8, ±SE) run over DAP on the
  pooled pericarp.
- C7 = 0, so **Reject**. The text range is a qualitative sanity check only.

## 12. Thompson et al. 1999, Plant Physiol 120:383, doi 10.1104/pp.120.2.383 (PMC59276)

- Opened: the PMC full text and the Fig 3 image.
- Methods: "three fruit from each stage were placed in a gas-tight 1-L glass jar at 20°C for
  1 h ... Each injection was repeated three times." The stages are MG (35 DPA), B, B+3 and
  B+7, harvested from a heated greenhouse.
- Axis as printed: "Ethylene nl/g/h" against "Stage of ripening". AC readings: about 0.6,
  2.3, 33, 14. There are no error bars, and each bar is a single pooled jar.
- Scores:
  - C1 = 2.
  - C2 = 1.
  - C3 = 1.
  - C4 = 2.
  - C5 = 1.
  - C6 = 0.
  - C7 = 2.
  - C8 = 1. Technical n only.
  - C9 = 1. 400x337 px.
  - C10 = 2.
- Total: **13, Support** (stage). The B+3 peak is high (33 nl/g/h) compared with the other
  AC sources (6-16), probably because three fruit were pooled in one jar.

---

## Trio recommendation (different labs)

| Role | Dataset | Why |
|---|---|---|
| Calibration | **Yokotani 2009 Fig 5** (Okayama, 24 C) | Closest to the model's 25 C. 12 points, SE with n=3, full pre-rise/peak/decline from MG. Already in the workbook, faithfully. |
| Validation | **Saladie 2007 Fig 2A** (Cornell, 20 C) | Untreated, individual jars, sampled daily from MG. The 4 C offset tests the Arrhenius scaling without refitting. |
| Test | **Gamrasni 2020 Fig 2A** (MIGAL, 20 C), with 2B/2C as initial-maturity tests | An independent field crop and lab, with SE and a high-resolution figure. The BR and EO starts test the initial-condition (fclim_0) handling. |

- Ethylene only: the trio cannot constrain or test the hue module. The best AC colour
  sources are by stage, not by day: Cigliano (colour index), Lu 2001 (colour index),
  Saladie 2C (a*) and Li 2020 Fig S4 (a*, not opened). None gives hue angle, and none
  matches ethylene fruit by day.
- **Weakest link: Gamrasni.** Its first point is at day 4, so the pre-rise baseline and the
  initial state are unobserved. The MG control was mock-sealed for 20 h in a 30 L barrel.
  The peak rests on a single point (day 10) followed by a roughly 70% one-day drop at day
  11, which all curves share. The units need a molar-to-volume conversion that depends on
  temperature and pressure.
- Secondary weakness: Saladie Fig 2A is a smoothed, marker-less, 430 px line with no
  error bars, so the noise level must be assumed.
- Fallback if Gamrasni is dropped: Lu 2001 (Nottingham, daily from breaker, assay at 25 C).
  But its holding temperature and detachment are unstated, so it scores Support only.
- Honest count: three labs give Core-grade AC ethylene curves. No AC dataset is Core for
  ethylene and colour together.

## Gaps

- Not read: Yan 2013 (paywall/CAPTCHA), the Becatti 2009 full text, the Li 2020 Fig S4
  (a*) supplement, and higher-resolution publisher versions of the Saladie, Yokotani, Lu and
  Barry figures.
- No values were digitised. The numbers above are visual readings for checking shape only.
