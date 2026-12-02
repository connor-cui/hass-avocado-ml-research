# QIN16 - Qin G et al. (2016), Plant Physiology 172:1596-1611

Qin G, Zhu Z, Wang W, Cai J, Chen Y, Li L, Tian S. *A tomato vacuolar invertase inhibitor mediates
sucrose metabolism and influences fruit ripening.* doi:10.1104/pp.16.01269, PMC5100769 (free in PMC).

Extracted: Fig 6I, wild-type Ailsa Craig (black bars) only; OE2 (white) and S4 (hatched) not extracted.

| Dataset ID | DPA | Printed (nmol kg-1 h-1) | uL kg-1 h-1 (x0.02447) | SD (uL kg-1 h-1) |
|---|---|---|---|---|
| QIN16-F6I-WT | 35 | 17.7 | 0.432 | 0.027 |
| | 38 | 66.9 | 1.637 | 0.040 |
| | 44 | 52.2 | 1.277 | 0.043 |

Files: `digitised/QIN16.csv` (3 rows), `digitised/QIN16_overlay.png`, `scripts/ailsa_craig/QIN16_digitise.py`.

## Extraction
- JPEG 793x621; panel I is small (1.36 px per nmol kg-1 h-1). Y: 6 inward ticks (0-100 by 20),
  max residual 0.08 nmol. Linear axis.
- Bar top: first row > 50 % dark (pass A) vs 50 % crossing of the darkness profile (pass B);
  agreement <= 0.33 nmol. Tolerance +/-0.73 nmol = +/-0.018 uL kg-1 h-1 (1 px).
- SD: whiskers are only 1-3 px; cap = darkest row within 6 px above the bar edge (sub-pixel).
  SDs are therefore approximate (+/- 1 px = 0.7 nmol).
- Conversion: nmol -> uL with Vm = 24.465 L/mol at the 25 C assay temperature, 101325 Pa (assumed).
- Text check: "overexpression of SlVIF led to a 60% increase of ethylene production at 35 DPA
  compared with the control" - OE2 at 35 DPA reads ~48 vs WT 17.7 (+170 %), so the text and figure
  disagree (or the 60 % refers to another comparison). Flagged, not resolved.

## 1. Plant material
- cv. Ailsa Craig WT (seed from J. Giovannoni, BTI); plain WT and the transformation background.
- Plants at 25 C, 16 h photoperiod (greenhouse or growth room not specified). Flowers tagged at
  anthesis. Season, nutrition, plant number not stated.

## 2. Harvest
- On-vine; fruit picked at 35, 38, 44 DPA (study stages 35/38/41/44 DPA; Fig 6 omits 41).
- Destructive; "three independent samples derived from five fruits at each ripening stage".

## 3. Handling
- Picked fruit weighed and sealed directly; no open-jar rest to let wound ethylene subside is stated.

## 4. Ethylene assay
- 1 L gas-tight jars, sealed 2 h at 25 C, 1 mL headspace, GC-FID (SQ-206, Beifen-Ruili), alumina
  column (Zhu et al. 2010 method). Accumulation assay.

## 5. Colour
- Photos (Fig 6G) and lycopene (Fig 6H) on the same stages; no hue or CIELAB.

## 6. Statistics
- Bars = SD of three biological replicates; letters = significance groups.

## 7. Issues
- On-vine DPA stages, not a postharvest series - Moderate.
- Only 3 points; 35 DPA already near breaker (17.7 nmol = 0.43 uL kg-1 h-1) - Minor.
- Possible wound ethylene (no rest period stated) - Minor.
- Text/figure inconsistency on the OE2 increase (WT values unaffected) - Minor.
- Peak (1.6 uL kg-1 h-1) is low versus other AC sets (often 5-10) - Moderate; units are mol-based,
  conversion assumed correct.

## 8. Applicability
- (a) Kinetics: Support only (peak timing ~38 DPA, magnitude low).
- (b) Colour: no (lycopene only).
- (c) Test: weak qualitative check.

## 9. Download log
- https://cdn.ncbi.nlm.nih.gov/pmc/blobs/f506/5100769/852144e02212/PP_PP201601269DR1_f6.jpg ->
  `source_figures/QIN16/PP_PP201601269DR1_f6.jpg`, 138,179 bytes.
- https://cdn.ncbi.nlm.nih.gov/pmc/blobs/f506/5100769/54dfcb760060/PP_PP201601269DR1_f1.jpg ->
  `source_figures/QIN16/PP_PP201601269DR1_f1.jpg`, 219,692 bytes (wrong figure - gene expression; kept, unused).
