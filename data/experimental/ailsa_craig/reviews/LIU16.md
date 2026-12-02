# LIU16 - Liu D-D et al. (2016), Scientific Reports 6:31806

Liu D-D, Zhou L-J, Fang M-J, Dong Q-L, An X-H, You C-X, Hao Y-J (2016). *Polycomb-group protein
SlMSI1 represses the expression of fruit-ripening genes to prolong shelf life in tomato.*
Sci Rep 6:31806. doi:10.1038/srep31806, PMC4997261 (CC BY). Lab: Hao Yu-Jin, Shandong Agricultural
University (cluster D; independent of the Chongqing papers).

Extracted: **empty-vector control** (pBIN-GFP transgenic Ailsa Craig) ethylene, Fig 2G (navy line,
"Control"). Supplementary Fig 1 (pericarp firmness) and Fig 2 (MC expression) contain no ethylene;
Fig 5 (recovery lines) has no ethylene panel.

| Dataset ID | Days after breaker | Ethylene (as nl g-1 h-1 = uL kg-1 h-1) | Error half-length | Note |
|---|---|---|---|---|
| LIU16-F2G-EV | 1 | 18.61 | 1.15 | |
| | 3 | 19.68 | 1.26 | |
| | 5 | **20.81** | 2.05 | peak |
| | 7 | 8.83 | 1.07 | upper arm only |
| | 9 | 4.42 | - | marker hidden; line-vertex estimate |
| | 11 | 3.90 | - | |
| | 13 | 3.47 | - | |
| | 15 | 3.18 | - | |
| | 17 | 3.19 | - | |

Tolerance 0.30 for all (4 px half-diamond floor). Files: `digitised/LIU16.csv` (9 rows),
`digitised/LIU16_overlay.png`, `scripts/ailsa_craig/LIU16_digitise.py`.

## How the numbers were obtained

- Fig 2 is a 2475 x 1761 colour JPEG in the PMC OA PDF (object 83), 3.1x the web JPEG.
- Y axis linear 0-25: six inward ticks (frame bottom = 0, frame top = 25); 13.45 px per unit,
  max residual 0.07. X axis is a category axis with ticks between categories; centres = frame
  left + (i + 0.5) x width/9 (agree with tick midpoints within 0.9 px).
- Control = navy (legend). Pass A = centroid of navy marker pixels at the category centre; pass B =
  vertex of least-squares lines fitted to the navy segments on both sides. A-B <= 0.07 units.
- 9 DAB: the control diamond is under the L29/L1 markers; value = pass-B vertex only (flagged).
- Error bars are black for all series; read only at 1-7 DAB where the control is isolated. At
  7 DAB the lower cap coincides with another series' cap (arms 14 vs 41 px), so the upper arm is
  used. From 9 DAB the bars overlap the transgenic lines: not read.
- **Units printed "(hl g-1 Fw hr-1)"**; hectolitres per gram is impossible, read as nl g-1 FW h-1 (x1).
- Text check: "the ethylene level increased to a maximum value at 5 days after the breaker stage and
  then decreased suddenly" - matches (peak 20.8 at 5 DAB, 8.8 at 7 DAB).

## 1. Plant material

- "Transgenic plants carrying empty vector (35S::GFP) were used as the control" (pBIN-GFP;
  Agrobacterium LBA4404 transformation of Ailsa Craig). **Not untransformed WT** - flagged as EV.
- Greenhouse "under natural conditions (16 h supplemental lighting at 25 C and 8 h at 16 C)".
  Flowers tagged at anthesis; MG = 45 dpa, B = 55 dpa, ripe = 65 dpa (late for AC; usual ~35-38 dpa).

## 2. Harvest

- Methods list B, B+1, B+3 ... B+17 (10 stages) harvested; the figure shows 1-17 DAB (9 points;
  no B point). On-vine, separate fruit per stage. Mass/plant number not stated.

## 3. Handling

- Open **500 mL** jars 2 h for wound ethylene.

## 4. Ethylene assay

- Sealed 24 h at room temperature (not stated), 1 mL headspace, HP 5890 GC-FID (FID), normalised to
  fruit weight. Legend says "airtight vials". Destructive.

## 5. Colour / other metrics

- Photos of fruit by dpa (Fig 2D/F); firmness at MG/BR/MR (Supp Fig 1). No hue.

## 6. Statistics

- **n and error type not stated** for Fig 2G (bars drawn). Other figures use SE of three biological
  replicates.

## 7. Issues

| Issue | Severity |
|---|---|
| Control is an empty-vector transgenic line, not plain AC | Moderate |
| Atypical shape: already 18.6 at 1 DAB, plateau to 5 DAB, then a fall to 8.8 at 7 DAB and ~3-4 thereafter; unlike the other AC curves (rise after breaker, gradual decline) | Moderate |
| 24 h sealed incubation in 500 mL jars | Moderate |
| Breaker at 55 dpa (late) - different growth conditions or stage definition | Moderate |
| n / error type not stated; axis unit misprinted ("hl") | Moderate |
| Low-quality JPEG; 9 DAB hidden; bars unreadable after 7 DAB | Minor |

## 8. Applicability

- (a) Ethylene kinetics: **Support (weak)** - the longest Br+n series (9 points to 17 DAB), useful
  for the late decline phase after breaker alignment; absolute levels and early shape questionable.
- (b) Colour: No. (c) Test: independent lab from Chongqing; weak qualitative check only.

## 9. Download log

curl from https://pmc-oa-opendata.s3.amazonaws.com/PMC4997261.1/...

| File | Size (bytes) | sha256 (first 16) |
|---|---|---|
| source_figures/LIU16/PMC4997261.1.pdf | 1,367,142 | f5ef8fa2c0f6b8bf |
| source_figures/LIU16/srep31806-f2.jpg | 234,753 | aa221568e61f42c5 |
| source_figures/LIU16/srep31806-s1.pdf | 324,164 | 5e97756aaa6fd5ce |
| PMC4997261.1.json / .xml / .txt | scratch only | manifest and full text |
