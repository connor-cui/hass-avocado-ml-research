# GUO17 - Guo et al. (2017), Scientific Reports 7:7930

Guo J-E, Hu Z, Zhu M, Li F, Zhu Z, Lu Y, Chen G (2017). *The tomato histone deacetylase
SlHDA1 contributes to the repression of fruit ripening and carotenoid accumulation.* Sci Rep 7:7930.
doi:10.1038/s41598-017-08512-x, PMC5554242 (CC BY). Lab: Chen Guoping / Hu Zongli, Chongqing University.

Extracted: WT ethylene, Fig 4A (black bars). The supplement (MOESM1) holds primer Tables S1/S2 only.

| Dataset ID | Stage | Days after breaker | Ethylene (nl g-1 h-1 = uL kg-1 h-1) | SD (upper arm) | Tol |
|---|---|---|---|---|---|
| GUO17-F4A-WT | B | 0 | 17.26 | 6.05 | 0.14 |
| | B+4 | 4 | **27.84** | 3.85 | 0.14 |
| | B+7 | 7 | 10.52 | 3.99 | 0.14 |

Files: `digitised/GUO17.csv` (3 rows), `digitised/GUO17_overlay.png`, `scripts/ailsa_craig/GUO17_digitise.py`.

## How the numbers were obtained

- Fig 4 is a 1900 x 928 greyscale Flate image in the PMC OA PDF (object 134), 2.8x the web JPEG;
  inflated with zlib. The web-JPEG cross-check in the script could not find the faint ticks and is
  skipped automatically (reported as such); the PDF raster is the sole source.
- Y axis linear 0-55: 11 outward major ticks plus the x-axis line = 0; 7.27 px per unit, max
  residual 0.04. Bars at B / B+4 / B+7.
- WT bar top: top edge of the dark run down to the axis (A) and sub-pixel 128-crossing (B), median
  over ~20 columns clear of the whisker; |A-B| <= 0.05, tolerance floor 1 px = 0.14.
- Only the upper whisker is visible (lower arm hidden in the black bar). SD = cap minus bar top.
- No numbers in the text; "ethylene production was strongly stimulated in SlHDA1 RNAi fruits" (RNAi ~30-42). Consistent.

## 1. Plant material

- "wild type tomato (Solanum lycopersicum Mill. cv. Ailsa Craig)" (no AC++ statement). Greenhouse
  under sodium lights, 16 h 25 C / 8 h 18 C, watered daily. Flowers labelled at anthesis.
- MG = 33 DPA, B = 36 DPA (earlier than DON13/ZHA18's 35/38 DPA).

## 2. Harvest

- B, B+4, B+7 fruit "were harvested" - on-vine, separate fruit per stage. Mass/plant number not stated.

## 3. Handling

- Open 100 mL jars 3 h for wound ethylene.

## 4. Ethylene assay

- Sealed 24 h at room temperature (not stated), 1 mL headspace, HP 5890 GC-FID, normalised to fruit
  weight; three biological x three technical replicates. Destructive.

## 5. Colour / other metrics

- Chlorophyll and carotenoid content (Fig 2) and carotenoid-gene expression (Fig 3) on other fruit; Fig 7 storage photos; no hue.

## 6. Statistics

- Legend: "means +/- SD of at least three individual fruits". Bars, no lines.

## 7. Issues

| Issue | Severity |
|---|---|
| Only 3 stages (B, B+4, B+7); peak timing unresolved | Severe (for kinetics) |
| 24 h sealed incubation in 100 mL jars (accumulation) | Moderate |
| WT at B is already 17 and peak 28 - 3-5x higher than DON13/XIE14/ZHA18 from the same lab and protocol; unit or calibration differences cannot be checked | Moderate |
| Large SD at B (6.0 on 17.3) | Moderate |
| On-vine series, assay temperature unstated | Moderate |

## 8. Applicability

- (a) Ethylene kinetics: **Support (weak)** - 3-point shape only (B+4 > B > B+7), after breaker
  alignment and per-study scaling.
- (b) Colour: No. (c) Test: very weak; same lab cluster as DON13/XIE14/ZHA18/HU23.

## 9. Download log

curl from https://pmc-oa-opendata.s3.amazonaws.com/PMC5554242.1/...

| File | Size (bytes) | sha256 (first 16) |
|---|---|---|
| source_figures/GUO17/PMC5554242.1.pdf | 3,145,487 | 1da226d796ae5350 |
| source_figures/GUO17/41598_2017_8512_Fig4_HTML.jpg | 86,195 | 7eb45c906636a886 |
| source_figures/GUO17/41598_2017_8512_MOESM1_ESM.pdf | 140,925 | 06198d0bc1f93a19 |
| PMC5554242.1.json / .xml / .txt | scratch only | manifest and full text |
