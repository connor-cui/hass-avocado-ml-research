# ZHA18 - Zhang et al. (2018), Scientific Reports 8:3413

Zhang J, Hu Z, Yao Q, Guo X, Nguyen V, Li F, Chen G (2018). *A tomato MADS-box protein, SlCMB1,
regulates ethylene biosynthesis and carotenoid accumulation during fruit ripening.* Sci Rep 8:3413.
doi:10.1038/s41598-018-21672-8, PMC5821886 (CC BY). Lab: Chen Guoping / Hu Zongli, Chongqing University.

Extracted: WT ethylene, Fig 6A (darkest grey bars). Supplementary figures (promoter sequence,
alignment, pBIN19 RNAi map, Y2H vectors and plates) contain no ethylene data.

| Dataset ID | Stage | Days after breaker | Ethylene (nl g-1 h-1 = uL kg-1 h-1) | Error half-length (SE?) | Tol |
|---|---|---|---|---|---|
| ZHA18-F6A-WT | B | 0 | 5.13 | 0.56 | 0.03 |
| | B+4 | 4 | **10.90** | 0.69 | 0.03 |
| | B+7 | 7 | 7.10 | 0.60 | 0.03 |

Files: `digitised/ZHA18.csv` (3 rows), `digitised/ZHA18_overlay.png`, `scripts/ailsa_craig/ZHA18_digitise.py`.

## How the numbers were obtained

- Fig 6 is a 1643 x 2300 greyscale Flate image in the PMC OA PDF (object 185), inflated with zlib.
- Y axis linear 0-12: inward major ticks 2-12 plus the x-axis line = 0; exactly 39.0 px per unit
  (residual 0.000). WT bars identified by legend order and grey level (66).
- Bar top = top edge of the black outline (A) and sub-pixel crossing (B); |A-B| <= 0.01; tolerance
  floor 1 px = 0.03 (the 1-2 px outline stroke adds up to ~0.03 more).
- Both whiskers read: upper in white space, lower inside the bar (whisker darker than the fill);
  arms 20.5-28 px, mean used.
- Text check: WT "massive and rapid accumulation at B + 4 stage, and declined at B + 7"; RNAi
  "approximately 50% lower" (RNAi 2.6-6.5). Consistent.

## 1. Plant material

- "the near-isogenic tomato line, Solanum lycopersicum (Mill. cv. Ailsa Craig AC++)" as WT. Greenhouse
  25 C 16 h / 18 C 8 h. Flowers tagged at anthesis. MG = 35 DPA, B = 38 DPA.

## 2. Harvest

- B, B+4, B+7 fruit - on-vine, separate fruit per stage. Mass/plant number not stated.

## 3. Handling

- Open 100 mL jars 3 h for wound ethylene.

## 4. Ethylene assay

- Sealed 24 h "at the room temperate" (not stated), 1 mL headspace, HP 5890 GC-FID, normalised to fruit
  weight; "three independent experiments". Destructive.

## 5. Colour / other metrics

- Total carotenoids and lycopene (Fig 5A/B) and carotenoid genes on other fruit; photos (Fig 3). No hue.

## 6. Statistics

- **Conflict:** Fig 6 legend says "means +/- SD of three independent biological replicates" and
  "Error bars indicate SE"; the Statistics section says SE of three replicates. Recorded as SE (n=3)
  with the conflict noted in the CSV.

## 7. Issues

| Issue | Severity |
|---|---|
| Only 3 stages; peak timing unresolved | Severe (for kinetics) |
| 24 h sealed incubation (accumulation) | Moderate |
| On-vine series, assay temperature unstated | Moderate |
| SD vs SE ambiguity | Minor |
| AC++ background | Minor |

## 8. Applicability

- (a) Ethylene kinetics: **Support (weak)** - 3-point shape after breaker alignment and scaling.
- (b) Colour: No. (c) Test: very weak; same lab cluster as DON13/XIE14/GUO17/HU23.

## 9. Download log

curl from https://pmc-oa-opendata.s3.amazonaws.com/PMC5821886.1/...

| File | Size (bytes) | sha256 (first 16) |
|---|---|---|
| source_figures/ZHA18/PMC5821886.1.pdf | 4,624,036 | e4f0a8a34c3129c5 |
| source_figures/ZHA18/41598_2018_21672_Fig6_HTML.jpg | 196,706 | 04d5f6055bb09df0 |
| source_figures/ZHA18/41598_2018_21672_MOESM1_ESM.pdf | 1,074,039 | 5ed792369f647650 |
| PMC5821886.1.json / .xml / .txt | scratch only | manifest and full text |
