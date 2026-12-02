# GAR24 - Garcia et al. (2024), Scientific Reports 14:21362

Garcia J, Moravek M, Fish T, Thannhauser T, Fei Z, Sparks JP, Giovannoni J, Kao-Kniffin J. *Rhizosphere
microbiomes derived from vermicompost alter gene expression and regulatory pathways in tomato (Solanum
lycopersicum, L.).* Sci Rep 14:21362 (2024). doi:10.1038/s41598-024-71792-7, PMC11393070, CC BY-NC-ND 4.0.
Corresponding: J. Kao-Kniffin (Cornell); USDA-ARS Holley Center co-authors (Giovannoni).

| Dataset ID | Source | Days | n | Peak (box median, uL kg-1 h-1) |
|---|---|---|---|---|
| GAR24-F4B-C | Fig 4B, control (C) blue boxes | D1-D4 (daily, same detached breaker fruit) | 5 fruit, box plot | 6.92 at D2 |

Files: `digitised/GAR24.csv`, `digitised/GAR24_overlay.png`, `scripts/ailsa_craig/GAR24_digitise.py`.

## 1. Plant material
- "Tomato plants (Ailsa Craig) were derived from the tomato germplasm collection at the USDA-ARS Robert
  W. Holley Center"; seedlings raised in magenta boxes in a growth chamber (28/23 C, 3 weeks), then a
  standard greenhouse for 13 weeks. Control (C) = no vermicompost inoculant (vs V and sterile SV).
  The C treatment is a soil-microbiome control, not a genetic control; plants are untransformed AC.

## 2. Harvest
- One fruit per plant at breaker (n = 5 plants per treatment).

## 3. Handling
- Left on the lab bench overnight "to allow wound ethylene to subside" before the first measurement.

## 4. Ethylene assay
- Sealed 3 h in a 250 mL mason jar, 1 mL headspace, Agilent 6850 GC-FID, normalised to fruit mass.
  "One measurement per fruit every day for four days" = repeated measures on the same fruit.
  Lab-bench (room) temperature, value not stated.

## 5. Colour / other metrics
- Carotenoids on separate MG/BR/RR fruit (Fig 5); no colour on the ethylene fruit.

## 6. Statistics
- Box plots (n = 5), mixed model (treatment x day not significant, p = 0.37).

## 7. Issues
- Only breaker onwards (D1 ~ breaker + 1 d), 4 points, n = 5: **Moderate**.
- Room temperature unstated: **Moderate** for kinetics.
- Wide spread (D1 IQR 2.6-6.4; D2 whisker to 1.5): **Minor**.

## 8. Applicability
- (a) Kinetics: Support (detached, repeated measures; plateau ~6.6-6.9 from D2 to D4). (b) Colour: no.
- (c) Possible test of post-breaker level at room temperature.

## 9. Extraction and QA
- Gridline ticks 15/10/5/0 at rows 118/290/461/632 (34.3 px/unit, residual 0.012).
- Box edges and medians as full-width dark lines. D3: thick median line merges with Q1 (median 6.72,
  Q1 6.63); D4: merges with Q3 (median 6.60, Q3 6.69). Medians: D1 4.09, D2 6.92, D3 6.72, D4 6.60.
- Tolerance +/-0.06 (2 px). Overlay checked.

## Download log
| URL | File | Size |
|---|---|---|
| https://pmc.ncbi.nlm.nih.gov/articles/instance/11393070/bin/41598_2024_71792_Fig4_HTML.jpg | 41598_2024_71792_Fig4_HTML.jpg | 33,590 B |
| https://media.springernature.com/full/springer-static/image/art%3A10.1038%2Fs41598-024-71792-7/MediaObjects/41598_2024_71792_Fig4_HTML.png | 41598_2024_71792_Fig4_HTML_full.png (used) | 179,094 B |
- A first Springer attempt with a mistyped DOI suffix returned 404 (file removed).
