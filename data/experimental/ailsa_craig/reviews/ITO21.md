# ITO21 - Ito et al. (2021), PLoS One 16:e0249575

Ito Y, Nakamura N, Kotake-Nara E, Fujii H. *Semi-dominant effects of a novel ripening inhibitor (rin) locus
allele on tomato fruit ripening.* PLoS One 16(4):e0249575 (2021). doi:10.1371/journal.pone.0249575,
PMC8061929, CC BY. Found by Europe PMC query 13 (see `search_2020_2026.md`).

| Dataset ID | Source | Days | n | Peak (nL g-1 h-1 = uL kg-1 h-1) |
|---|---|---|---|---|
| ITO21-F3C-WT | Fig 3C, RIN/RIN (open triangles, grey line) | 1-7 after breaker (7 rows) | >= 4, SE | 5.06 at d5 |

Files: `digitised/ITO21.csv`, `digitised/ITO21_overlay.png`, `scripts/ailsa_craig/ITO21_digitise.py`
(uses the shared helper `scripts/ailsa_craig/ac_digitise_utils.py`).

## 1. Plant material
- "The tomato cultivar Ailsa Craig (AC), which was used as the parental line to produce the
  genome-edited mutants, was used as the wild-type control." RIN/RIN in Fig 3C = AC.
- Seed source not stated. rin line LA3754 (near-isogenic AC) and CRISPR rinG2 lines (NARO).
- Growth room, 16 h light (fluorescent)/8 h dark, 25 C. No tagging at anthesis described.

## 2. Harvest
- Fig 3C legend: "Fruits just before the breaker stage were harvested and examined daily."
- No DAA, fruit mass, plant number given.

## 3. Handling
- Fruit "stored at 25 C" (Methods, phenotype section). No washing, sealing, 1-MCP or ethylene
  treatment described. RH not stated.

## 4. Ethylene assay
- One fruit per 1-L chamber, 2 h (WT and heterozygotes; 5 h for rin, rinG2), 1 mL headspace,
  Shimadzu GC-8A with C-R8A Chromatopac. Assay temperature not stated (storage 25 C assumed).
- Daily measurement of the same fruit is implied (non-destructive), not stated explicitly.

## 5. Colour / other metrics
- Firmness on breaker fruit at 0, 1, 2, 4 weeks (Fig 3A); carotenoids at 10 d after breaker
  (Fig 3B). No colour time course on the same fruit.

## 6. Statistics
- Fig 3C: means +/- SE of at least four biological replicates. Lines joining points; no smoothing.

## 7. Issues
- Day axis starts at breaker (fruit picked just before breaker), so the pre-climacteric MG phase is
  missing: **Moderate** for fitting the onset.
- Assay temperature, RH and fruit mass unstated: **Minor**.
- Breaker-day assignment for detached fruit is visual: **Minor**.

## 8. Applicability
- (a) Ethylene kinetics: **Core** (detached, constant 25 C, 7 daily points, SE). Good test of the
  climacteric rise and peak timing (peak day 5 after breaker, ~5 nL g-1 h-1).
- (b) Colour module: no.
- (c) Also usable as a 25 C test curve independent of the existing labs.

## 9. Extraction and QA
- y calibration from 3 inward tick marks (6, 4, 2 at rows 175.0/604.0/1034.0) plus the x-axis line
  (0, row 1463): 214.8 px per unit, max tick residual 0.0014. Linear axis.
- x axis has no tick marks; markers assigned to day labels 1-7 (one per day).
- Markers: eye-picked start, refined to the bounding-box centre of the black triangle outline.
  SE from the top whisker cap. Tolerance +/-0.03 (about 6 px; triangle half-height is 0.05 units).
- Values: 0.74, 1.50, 3.08, 4.26, 5.06, 4.77, 4.09 (d1-d7). No numbers in the text to compare.
- Overlay inspected: all seven crosses sit on the triangles; whiskers match.

## Download log
| URL | File | Size |
|---|---|---|
| https://pmc.ncbi.nlm.nih.gov/articles/instance/8061929/bin/pone.0249575.g003.jpg | pone.0249575.g003.jpg | 78,643 B |
| https://journals.plos.org/plosone/article/figure/image?size=large&id=10.1371/journal.pone.0249575.g003 | pone.0249575.g003_large.png (used) | 106,450 B |
