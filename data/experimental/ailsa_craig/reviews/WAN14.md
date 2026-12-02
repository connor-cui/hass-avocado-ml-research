# WAN14 - Wang S et al. (2014), J Exp Bot 65:3005-3014

Wang S, Lu G, Hou Z, Luo Z, Wang T, Li H, Zhang J, Ye Z. *Members of the tomato FRUITFULL MADS-box family
regulate style abscission and fruit ripening.* J Exp Bot 65(12):3005-3014 (2014). doi:10.1093/jxb/eru137,
PMC4071821, CC BY 3.0.

Extracted: the untransformed 'AC' series (black diamonds) of Fig 5B. The other series (FUL1/FUL2 RNAi-4,
-11, -36 and rin, all in the AC background) are not WT and were not extracted.

| Dataset ID | Source | Time | n | Peak (uL kg-1 h-1, unit assumed) |
|---|---|---|---|---|
| WAN14-F5B-AC | Fig 5B | BR, BR+3, +6, +9, +12, +15 = days 0-15 after harvest at breaker (6 rows) | 3 biological (3 fruits each) x 3 technical; bar type not stated | 6.21 at BR+3 |

Files: `digitised/WAN14.csv` (6 rows), `digitised/WAN14_overlay.png`,
`scripts/ailsa_craig/WAN14_digitise.py`, sources in `source_figures/WAN14/`.

## Unit decision ("ml kg-1 hr-1")

The y axis reads "Ethylene emission (ml kg-1 hr-1)" and the Results say the WT "had a typical peak
(6ml kg-1 h-1) at BR+3 d" and rin "<1ml kg-1 h-1". Methods: ethylene "measurements were performed as
described by Vrebalov et al. (2009)", whose method reports nl g-1 h-1 (= uL kg-1 h-1). A rate of
6 mL kg-1 h-1 would be ~1000x the AC climacteric peaks reported anywhere else (about 5-16 uL kg-1 h-1 in
the other digitised AC series), while 6 uL kg-1 h-1 is typical. The printed "m" is therefore read as a
mislabelled micro sign: values are taken as uL kg-1 h-1 with factor x1. This is an assumption and is
stated in the Conversion and Notes columns. (A mL reading would also be inconsistent with the
headspace GC method described.)

## How the numbers were obtained

- Source: PMC OA JPEG, 760 x 1071 px (same file as the NCBI CDN copy, md5 c0125f6e...). The PMC PDF
  (already in the folder) was not used for digitising (journal figures are raster).
- Y calibration: 9 inward tick marks (1-9, right of the axis line at x = 77) plus the x-axis line
  (rows 553-554 = 0): v = -0.03301 py + 18.273 (30.30 px/unit, max residual 0.02). Linear.
- X: 6 inward category ticks on the x axis (x = 182.5 ... 706.5, 104.8 px apart; wider blobs from
  markers sitting on the axis were excluded); category centre = midpoint between ticks.
- Values: pass A = diamond centre from the horizontal dark-run width profile (row of maximum width
  around a manual seed); pass B = intersection of straight-line fits to the black AC line on the adjacent
  segments. |A - B| <= 0.02 units at BR, BR+3, BR+6, BR+9. Tolerance = max(|A-B|, 1.5 px) = 0.05.
- BR+12: the diamond is mostly covered by the grey RNAi-36 square; BR+15: completely covered. Both are
  read from the AC line (segment fit; BR+15 by extrapolating the visible BR+12 -> BR+15 segment to the
  category centre). Tolerance 0.10 (3 px). Error bars not readable at these two points.
- Error bars: caps found by tracing the whisker column; half-length = (bottom cap - top cap)/2. At BR and
  BR+9 the caps sit just outside the diamond tips (half-length ~0.2-0.25, approximate).
- Text check: peak "6" at BR+3 - extracted 6.21. The audit's visual reading (1.6, 6.2, 4.2, 2.5, 0.7,
  0.4) agrees within 0.07.

Extracted (uL kg-1 h-1, error half-length): d0 1.59 (0.25), d3 6.21 (1.85), d6 4.20 (1.01), d9 2.53
(0.21), d12 0.72 (-), d15 0.47 (-).

## 1. Plant material

- "All tomato (Solanum lycopersicum cv. Ailsa Craig) plants, including transgenic lines and a mutant line
  homozygous for the rin mutation in the Ailsa Craig background". The comparator "AC" is untransformed
  wild type (not stated to be an azygous or empty-vector line). Seed source not stated.
- Glasshouse, natural daylight, 60-75 % RH, "ambient temperature (>20 C)". Season/location not stated
  (Wuhan). Flowers tagged at full bloom; IG/MG/BR/YR/RR picked at ~28, 35, 38, 41, 44 DPA.

## 2. Harvest

- "BR stage fruits of approximately the same size were harvested"; BR ~38 DPA. Each biological
  replicate = 3 fruits; 3 biological replicates (9 fruits). Mass not given.

## 3. Handling

- Held 16 d at room temperature (no value), "kept in sealed containers for 4h and left open for 20h each
  day". No 1-MCP/ethylene/chilling. Container volume not stated.

## 4. Ethylene assay

- Headspace of the sealed container sampled by syringe after the 4 h closure; GC as in Vrebalov et al.
  2009 (FID implied, not stated). Static accumulation, 4 h daily; **the same fruit are re-measured**
  (repeated measures on 3 containers). 3 technical injections per sample.
- Daily 4 h sealing means fruit sit in their own accumulated ethylene for 1/6 of each day (minor
  autocatalytic exposure, plus CO2).

## 5. Colour / other metrics

- Fig 5C: one photo of a WT and an RNAi fruit at BR+6 (uncalibrated); Supplementary Fig S1: fruit photos at
  BR+6. No colorimeter data. Fig 5D qRT-PCR (ACO1, ACS2, ACS4) at BR and YR.

## 6. Statistics

- "Three technical and three biological replicates"; error-bar type (SD/SE) **not stated**. Points joined
  by straight lines.

## 7. Issues

| Issue | Severity |
|---|---|
| Axis unit printed as mL kg-1 h-1; uL assumed (strong evidence, but an assumption). | Moderate |
| Room temperature with no value; glasshouse ">20 C". | Moderate |
| Starts at breaker (no pre-climacteric phase); sparse 3-d spacing, peak defined by one point (BR+3). | Moderate |
| Daily 4 h sealed incubation (self-exposure to ethylene/CO2). | Minor |
| Error type not stated; 3 pooled-fruit replicates. | Minor |
| BR+12/BR+15 markers hidden; values from the line. | Minor |

## 8. Applicability verdict

- **(a) Ethylene kinetics**: **Support** - detached BR fruit followed for 15 d (peak at d3, decline to ~8 %
  of peak by d15); useful for the post-peak decline rate, but temperature unknown, so it cannot anchor
  Arrhenius-scaled kinetics.
- **(b) Colour module**: no.
- **(c) Test only**: qualitative shape check (independent lab, Wuhan).

## 9. Download log

| URL | File | Size (bytes) | Result |
|---|---|---|---|
| https://pmc-oa-opendata.s3.amazonaws.com/PMC4071821.1/exbotj_eru137_f0005.jpg | exbotj_eru137_f0005.jpg | 186,303 | 200; 760 x 1071; md5 c0125f6e9be4b7f2b7893a1bd7bce831 (= OA manifest), sha256 12acdd21...; NCBI CDN copy identical (duplicate deleted) |
| https://pmc-oa-opendata.s3.amazonaws.com/PMC4071821.1/supp_eru137_jexbot107813_file001.pdf | WAN14_supp_eru137_file001.pdf | 331,447 | md5 891c4c79a4b0349ba3adc04ce16031c7 (= OA manifest); saved earlier this session under this name; a second identical copy was deleted |
| https://pmc-oa-opendata.s3.amazonaws.com/PMC4071821.1/PMC4071821.1.pdf | WAN14_article_PMC4071821.pdf | 2,276,861 | md5 ae49efde899c6196eefd0d03e807c6ef (= OA manifest); saved earlier this session; not needed for values |
| https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=4071821 | (scratch only) | 112,815 | 200; full-text XML read for Methods |

Supplement check (data-only PDF parser): Table S1 (yeast two-hybrid clones) and Fig S1 (fruit photos at
BR+6). No further AC ethylene series.
