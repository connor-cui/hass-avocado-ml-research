# ZHO24 - Zhou et al. (2024), Horticulture Research 11:uhae234 (SlHDA7)

Zhou Y, Li Z, Su X, Hou H, Jiang Y, Duan X, Qu H, Jiang G. *Histone deacetylase SlHDA7 impacts fruit
ripening and shelf life in tomato.* Hortic Res 11:uhae234 (2024). doi:10.1093/hr/uhae234, PMC11534877,
CC BY 4.0. Corresponding: Guoxiang Jiang, Hongxia Qu (South China Botanical Garden, CAS, Guangzhou).
Dryad deposit = RNA-seq only.

| Dataset ID | Source | Times | n | Values (printed "ul g-1 h-1") |
|---|---|---|---|---|
| ZHO24-F3B-WT | Fig 3B, WT red bars | 36, 39, 42 dpa | 3 x 6 fruit, SD | 5.49, 9.36, 13.44 |

Files: `digitised/ZHO24.csv`, `digitised/ZHO24_overlay.png`, `scripts/ailsa_craig/ZHO24_digitise.py`.
**Ethylene column blank** (printed unit ul g-1 h-1 = 1000x nL g-1 h-1; implausible).

## 1. Plant material
- "Solanum lycopersicum (cv. Ailsa Craig (AC)) wild-type (WT) and transgenic plants"; OE and CRISPR
  lines in AC. Seed source not stated.
- Greenhouse with natural light, 23 C, 16 h/8 h. Flowers tagged at anthesis.

## 2. Harvest
- Fruit at 36, 39, 42 dpa (on-vine; 3 replicates x 6 fruit). Stage names not given.

## 3. Handling
- None stated.

## 4. Ethylene assay
- "Determined following a previously published protocol [57, 58]"; no jar, time or GC details in
  this paper.

## 5. Colour / other metrics
- Chlorophyll, carotenoids, pectins on the same dpa (Fig 3C-F); no colour index.

## 6. Statistics
- Means +/- SD, n = 3.

## 7. Issues
- Printed unit "ul g-1 h-1": 5,500-13,400 uL kg-1 h-1 is impossible for tomato; almost certainly
  nL g-1 h-1 (then 5.5-13.4, normal for AC): **Severe** until confirmed; values kept in printed units.
- Only 3 rising points (no peak/decline): **Moderate**.
- Low-resolution figure (9 px per unit), assay unreported: **Moderate**.

## 8. Applicability
- (a) Kinetics: Support (rise from 36 to 42 dpa). (b) Colour: no. (c) Level check only if unit confirmed.

## 9. Extraction and QA
- y ticks 20..0 by 4 at rows 16.5-197.5 (9.05 px/unit, residual 0.05). Red-mask bar tops (orange
  bars excluded by a tighter mask). SD caps: 42 dpa by whisker walk; 36/39 dpa read on 12x crops.
- Values 5.49 +/- 0.29, 9.36 +/- 0.52, 13.44 +/- 0.33 (printed units); tolerance +/-0.15.

## Download log
| URL | File | Size |
|---|---|---|
| https://pmc.ncbi.nlm.nih.gov/articles/instance/11534877/bin/uhae234f3.jpg | uhae234f3.jpg | 84,548 B |
