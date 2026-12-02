# WAN19 - Wang A et al. (2019), Horticulture Research 6:15

Wang A, Chen D, Ma Q, Rose JKC, Fei Z, Liu Y, Giovannoni JJ. *The tomato HIGH PIGMENT1/DAMAGED DNA
BINDING PROTEIN 1 gene contributes to regulation of fruit ripening.* doi:10.1038/s41438-018-0093-3,
PMC6355878, CC BY 4.0. No numeric data deposit for the ethylene curves.

Extracted: AC wild-type (black squares) only; hp1 (grey circles) not extracted.

| Dataset ID | Source | Points | Peak (nL g-1 h-1 = uL kg-1 h-1) | SE read |
|---|---|---|---|---|
| WAN19-F2B-AC | Fig 2b, x = DP1 (days post 1 cm fruit) | 9: 24, 29, 30, 32, 34, 35, 36, 37, 41 DP1 | 9.60 +/- 1.61 at 32 DP1 | 8 of 9 |
| WAN19-F2C-AC | Fig 2c, x = MG, BK, BK1, BK3, BK5, BK7, BK9 | 7 (MG no day) | 9.60 +/- 1.10 at BK3 | 7 of 7 |

Files: `digitised/WAN19.csv` (16 rows), `digitised/WAN19_overlay.png`,
`scripts/ailsa_craig/WAN19_digitise.py` (+ shared `ac1519_common.py`).

## Extraction
- Raster PNG 1550x1761. Y: 7 outward ticks (0-12 by 2) per panel, linear; 2b 41.23 px/unit,
  2c 38.09 px/unit; max tick residual 0.02 units. X: categorical tick centres (equal spacing for
  unequal days in 2b); CSV uses true DP1 / days after breaker.
- Marker centre = mid of the black-square rows (pass A) vs black-pixel centroid (pass B);
  agreement <= 0.01 units. Tolerance +/-0.04-0.05 uL kg-1 h-1.
- Three AC squares are mostly hidden under hp1 circles (24 DP1, MG, BK7): centre from the visible
  square edge + 6 px, checked against the midpoint of the two whisker caps (0.43 vs 0.44; 0.41
  vs 0.41). BK7 uses the bottom edge and lower cap only.
- 37 DP1 SE not read (whiskers hidden or indistinguishable from the hp1 series).
- Text check: "Ethylene reached a peak at BK + 3 days and then gradually declined in AC" - matches
  (9.60 at BK3 = 32 DP1).

## Duplicate warning
- Fig 2c is Fig 2b re-indexed to breaker (Methods: AC BK = 29 DP1, BK7 = 36 DP1). MG/BK/BK1/BK3/
  BK5/BK7 equal 24/29/30/32/34/36 DP1 within 0.02-0.03 units; SEs match where both readable.
  Only BK9 (4.63, presumably 38 DP1) is new. Never pool F2B and F2C.

## 1. Plant material
- AC WT = TGRC LA2838A, the near-isogenic WT of hp1 (LA3538). Not transgenic/empty-vector.
- Greenhouse at BTI, Ithaca NY: 16 h 27 C light / 8 h 19 C dark. Season, nutrition, plant number
  not stated. Fruit tagged at 1 cm diameter (7-8 DPA).

## 2. Harvest
- On-vine ripening; fruit harvested at each DP1 / stage (destructive, different fruit per point).
- AC breaker at 29 DP1 (~36-37 DPA); hp1 4-5 d later (Fig 1, several trials).
- Fruit mass and n per point not stated (Fig 2 legend gives SE only).

## 3. Handling
- After harvest fruit sat in 250 mL open jars overnight at room temperature "to reduce harvest
  stress". No treatments of WT.

## 4. Ethylene assay
- Sealed 4 h, 1 mL headspace, Agilent 6850 GC-FID, alumina column, standard curve, normalised to
  fruit mass. Room temperature not given. Destructive single measurement per fruit.

## 5. Colour
- Photos only (Fig 2a), not on the same fruit, no hue values.

## 6. Statistics
- Error bars SE; n not stated. Lines connect means (no smoothing).

## 7. Issues
- On-vine stage harvests, not a postharvest time course - Moderate (time base differs from model).
- Assay/room temperature unstated; greenhouse 27/19 C - Moderate.
- Overnight open jar then 4 h sealed in 250 mL (fruit ~60-80 g): small accumulation - Minor.
- n unstated - Minor.
- Fig 2c duplicates Fig 2b - Moderate if pooled (flagged).

## 8. Applicability
- (a) Ethylene kinetics: Support only - shape check after aligning breaker (peak BK+3, decline to
  ~3 at BK+12). One of the densest AC on-vine series (9 points incl. pre-breaker).
- (b) Colour module: no.
- (c) Test: qualitative shape check only.

## 9. Download log
- https://media.springernature.com/full/springer-static/image/art%3A10.1038%2Fs41438-018-0093-3/MediaObjects/41438_2018_93_Fig2_HTML.png
  -> `source_figures/WAN19/41438_2018_93_Fig2_HTML.png`, 1,132,022 bytes. (Europe PMC /bin/ URL
  returned a Cloudflare challenge page (403); not bypassed, file discarded.)
