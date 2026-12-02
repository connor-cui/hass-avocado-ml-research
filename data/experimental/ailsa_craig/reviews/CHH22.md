# CHH22 - Chen H et al. (2022), Int J Mol Sci 23:10788

Chen H, Bai S, Kusano M, Ezura H, Wang N. *Increased ACS enzyme dosage causes initiation of climacteric
ethylene production in tomato.* Int J Mol Sci 23(18):10788 (2022). doi:10.3390/ijms231810788,
PMC9501751, CC BY.

Extracted: the 'Ailsa Craig' row of Fig 1B (orange line, no markers).
**Duplicate**: this series is already in the user's integrated workbook as `CHE22-PDF-AC`
(0.2, 0.5, 0.5, 2.1, 6.2, 2.8 uL/kg/h at 20/30/40/45/50/55 DAP). It was re-digitised here for
provenance and as an independent check; the two copies must not be pooled.

| Dataset ID | Source | Time | n | Peak (uL kg-1 h-1) |
|---|---|---|---|---|
| CHH22-F1B-AC | Fig 1B, AC row | 20, 30, 40, 45, 50, 55 DAP (6 rows) | SD, 5 (legend) / 3 (Methods) | 6.20 at 50 DAP (text: 0.0062 +/- 0.00017 uL/g/h) |

Files: `digitised/CHH22.csv` (6 rows), `digitised/CHH22_overlay.png`,
`scripts/ailsa_craig/CHH22_digitise.py`, sources in `source_figures/CHH22/`.

## How the numbers were obtained

- Source: MDPI full-resolution PNG (3662 x 1565 px). The PMC JPEG copy (identical by sha256 to the
  project's existing `data/images/wt_research/source_figures/CHE22_fig1.jpg`) was also saved.
- Y calibration: 3 tick marks right of the axis line (rows 332, 362, 394 for 0.015, 0.01, 0.005) plus
  the x-axis line (row 424 = 0): v = -1.6231e-4 py + 0.06885 uL/g/h (6.2 px per 0.001 uL/g/h, i.e.
  ~0.16 uL/kg/h per px; max residual 1e-4 uL/g/h from 1-px rounding of the ticks). Linear.
- X calibration: no tick marks, so the centres of the six x labels were fitted: px = 26.288 DAP +
  2126.55 (max residual 1.1 px = 0.04 d). The orange line spans 19.8-55.0 DAP on this calibration,
  consistent with a scatter-with-lines chart from 20 to 55.
- Values: pass A = midpoint of the orange band (pixels with orange weight > 0.5) in the DAP column;
  pass B = orange-weighted centroid over +/-2 columns. |A - B| <= 0.08 uL/kg/h. Tolerance =
  max(|A - B|, quarter line thickness) = 0.28-0.41 uL/kg/h.
- The 20-40 DAP baseline lies on top of the x-axis line, so only the orange band can be read; values
  0.36-0.60 are within ~3 px of zero and are effectively "baseline (< ~0.7)".
- Check: peak 50 DAP = 0.00620 uL/g/h vs text 0.0062 (exact). The SD bars are narrower than the line
  and not resolvable; the 50 DAP SD (0.17 uL/kg/h) is taken from the text.

Extracted (uL/kg/h): 20 DAP 0.36, 30 DAP 0.60, 40 DAP 0.60, 45 DAP 2.22, 50 DAP 6.20, 55 DAP 2.96.
Workbook copy: 0.2, 0.5, 0.5, 2.1, 6.2, 2.8 - agrees within the stated tolerances (largest
difference 0.16 at 20 and 55 DAP).

## 1. Plant material

- AC seed from the National BioResource Project Tomato (NBRP-Tomato, Japan); plain cultivar (no
  transgene). Grown with M82, Moneymaker, cerasiforme and three wild species "in a glasshouse ... at
  T-PIRC Farm, University of Tsukuba from April 2020 to January 2021 in a randomized scheme"; weekly
  HYPONeX fertiliser. **Glasshouse temperatures and season of the AC fruit not stated** (a 9-month
  window).
- "Flowers were marked on the date of pollination."

## 2. Harvest

- On-vine development; "fruits that were harvested every 5 days ... 20-55 DAP" (25 and 35 DAP are not
  plotted). Each DAP = different fruit (destructive). AC breaker at 40 +/- 2 DAP, red at 50 +/- 2 DAP.
- Fruit mass, plant number: not stated.

## 3. Handling

- Bottles left open 1 h after placing the fruit "to remove the effect of wound-induced ethylene
  production" (harvest wound). No 1-MCP/ethylene/chilling for these fruit.

## 4. Ethylene assay

- 270 mL glass bottle, sealed **4 h at room temperature (value not given)**, 1 mL headspace, Shimadzu
  GC-FID; rate = X (ppm) x Y (mL) / (Z (g) x T (h) x 1000) in uL/g FW/h. Static accumulation.
- Axis printed "C2H4 (ul/g/hr)" -> x1000 = uL kg-1 h-1 (the original "0.0062" therefore = 6.2).

## 5. Colour / other metrics

- Fig 1A: one photo per DAP on a black background (no colour card, unknown camera settings); not
  analysed. CSV rows marked "Representative only". Note from the earlier audit: the workbook's
  AC "Hue Angle" values for this series look like OpenCV H (0-179 half-degrees), not degrees.
- Fig 2 qRT-PCR (ACS, ACO, carotenoid genes), Fig 4 ethylene-response gene expression, Fig 5 NOR
  methylation: no further ethylene rates.

## 6. Statistics

- Legend: "standard deviation (SD) of five biological replicates"; Methods: "Three biological
  replicates were analyzed for each species" - **conflict** (n recorded as "5 (legend) / 3 (Methods)").
- Line chart without markers; SD bars mostly hidden by the line.

## 7. Issues

| Issue | Severity |
|---|---|
| Duplicate of an existing workbook series (CHE22-PDF-AC). | Moderate (pooling risk) |
| On-vine developmental harvests (DAP), coarse spacing (10 d early, 5 d late); breaker +/- 2 d. | Moderate |
| Room-temperature assay without a value; glasshouse temperature not stated over Apr 2020-Jan 2021. | Moderate |
| Baseline values (20-40 DAP) at ~1-3 px resolution; effectively zero. | Minor |
| n conflict (5 vs 3). | Minor |
| Peak only ~6 uL/kg/h with the peak at red (50 DAP) - lower than many AC sources, but consistent with other sealed short assays. | Minor (informative) |

## 8. Applicability verdict

- **(a) Ethylene kinetics**: **Support** (stage series) - peak timing relative to breaker (~10 d after
  breaker at 40 DAP) and peak magnitude; not a detached constant-temperature course. Use either this
  copy or the workbook copy, never both.
- **(b) Colour module**: no (photos only).
- **(c) Test only**: yes, qualitative shape check (independent lab, Japan).

## 9. Download log

| URL | File | Size (bytes) | Result |
|---|---|---|---|
| https://mdpi-res.com/ijms/ijms-23-10788/article_deploy/html/images/ijms-23-10788-g001.png | ijms-23-10788-g001.png | 705,933 | 200; 3662 x 1565; sha256 c0e1870c34fdb5386f1f2d22747b9cd118448f69c9ca6af71da5c17fc3f61385 (used) |
| https://pmc-oa-opendata.s3.amazonaws.com/PMC9501751.1/ijms-23-10788-g001.jpg | ijms-23-10788-g001_PMC.jpg | 68,975 | 200; sha256 98d17324772bd0d5335254305b83be6f6e93443469d90b7cddd6c4793a9b1aae (identical to existing CHE22_fig1.jpg) |
| https://pmc-oa-opendata.s3.amazonaws.com/PMC9501751.1/ijms-23-10788-s001.zip | ijms-23-10788-s001.zip | 975,246 | 200; sha256 d074d8fc...; contains one PDF, extracted by Python zipfile as CHH22_Supp_ijms-1892158-supplementary.pdf (1,229,027; sha256 f20955ab...) |
| https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=9501751 | (scratch only) | 116,541 | 200; full-text JATS XML |

Supplement check: the PDF's text is CID-encoded (not extractable without a renderer); its six embedded
images were dumped with a data-only parser. Supplementary Fig S1 = ethylene of *S. pennellii* and
*S. peruvianum* at 60-80 DAP only (no AC); the other five images (all viewed) are fruit cross-section photos, promoter-motif maps, NOR
methylation and transposon maps. No further
AC ethylene series.
