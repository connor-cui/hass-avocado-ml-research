# NIU25 - Niu et al. (2025), PNAS 122:e2422798122

Niu Q, Xu Y, Huang H, Li L, Tang D, Wu S, Liu P, Liu R, Ma Y, Zhang B, Zhu J-K, Lang Z. *Two transcription
factors play critical roles in mediating epigenetic regulation of fruit ripening in tomato.* PNAS (2025).
doi:10.1073/pnas.2422798122, PMC12012504, CC BY-NC-ND 4.0. Corresponding: Jian-Kang Zhu, Zhaobo Lang
(SUSTech, Shenzhen; Anhui Agricultural University).

| Dataset ID | Source | Times | n | Peak (printed units) |
|---|---|---|---|---|
| NIU25-F3C-WT | Fig 3C, AC bars | 25, 34, 38, 45 dpa (4 rows) | 3, SD (not readable) | 10.19 ng L-1 h-1 at 38 dpa |

Files: `digitised/NIU25.csv`, `digitised/NIU25_overlay.png`, `scripts/ailsa_craig/NIU25_digitise.py`.
**Ethylene column blank**: the axis unit is ng L-1 h-1 (headspace per litre), not per fruit mass.

## 1. Plant material
- "WT tomato AC (Solanum lycopersicum cultivar AC)"; CRISPR dml2, rin-cr, ful1, nor-cr lines in AC.
- Condition-controlled greenhouse, 16 h light 25 C / 8 h dark 22 C, 80% RH. Seed source not stated.

## 2. Harvest
- Fruit at 25, 34, 38, 45 dpa (on-vine; separate fruit per stage). Breaker ~34-38 dpa (Fig 3A photos).

## 3. Handling
- None stated in the main text.

## 4. Ethylene assay
- Described only in the SI Appendix (`pnas.2422798122.sapp.pdf`). The PMC copy returned a JavaScript
  "Preparing to download" page, which was not bypassed; jar volume, fruit mass and incubation time
  are therefore unknown, and ng L-1 h-1 cannot be converted to uL kg-1 h-1.

## 5. Colour / other metrics
- Photos (Fig 3A), carotenoids at 45 dpa only. No colour time course.

## 6. Statistics
- Means +/- SD, n = 3, replicate points drawn as open circles over the bars.

## 7. Issues
- Unit not per fruit mass and assay unknown: **Severe** for absolute values (shape only).
- On-vine DPA series, greenhouse cycle: **Moderate**.
- 25 dpa bar and all SD whiskers hidden under the replicate circles: **Minor**.

## 8. Applicability
- (a) Kinetics: Support, shape only (rise 34 dpa, peak 38 dpa, decline by 45 dpa). (b) Colour: no.
- If the SI is obtained, re-check the unit and convert.

## 9. Extraction and QA
- y ticks 15/10/5/0 at rows 1561/1901/2241/2582 (68.0 px/unit, residual 0.006).
- Bars found by colour masks (blue/orange/magenta/green); bar top read 4 px inside the left edge,
  because the replicate circles cover the centre. 25 dpa: highest visible blue row (bar hidden).
- Values (ng L-1 h-1): 0.22, 4.89, 10.19, 5.20. Tolerance +/-0.03 (2 px); 25 dpa +/-0.15. Overlay checked.

## Download log
| URL | File | Size |
|---|---|---|
| https://pmc.ncbi.nlm.nih.gov/articles/instance/12012504/bin/pnas.2422798122fig03.jpg | pnas.2422798122fig03.jpg | 1,125,196 B |
| https://pmc.ncbi.nlm.nih.gov/articles/instance/12012504/bin/pnas.2422798122.sapp.pdf | not obtained (JavaScript download page) | - |
