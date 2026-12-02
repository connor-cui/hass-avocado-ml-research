# KIL17 - Kilambi HV et al. (2017), J Exp Bot 68:4803-4819

Kilambi HV, Manda K, Rai A, Charakana C, Bagri J, Sharma R, Sreelakshmi Y. *Green-fruited Solanum
habrochaites lacks fruit-specific carotenogenesis due to metabolic and structural blocks.*
doi:10.1093/jxb/erx288, PMC5853803 (OA).

Extracted: Fig 1A, S. lycopersicum cv. Ailsa Craig (SL, filled circles) only.

| Dataset ID | Points (dpa) | Values (nL g-1 h-1 = uL kg-1 h-1) | SE |
|---|---|---|---|
| KIL17-F1A-SL | 15, 20, 26, 29, 39 | 1.25, 2.84, 4.75, 6.48, 6.05 | 0.95 at 26 dpa only (others hidden under symbol) |

Files: `digitised/KIL17.csv` (5 rows), `digitised/KIL17_overlay.png`, `scripts/ailsa_craig/KIL17_digitise.py`.

## Extraction
- JPEG 700x1130. Y: 5 inward ticks (0-40 by 10), 8.45 px/unit, max residual 0.07. X: 5 outward
  ticks (categorical, equal spacing for unequal dpa).
- Marker centre: black mask, opening 9x9 (pass A) vs 11x11 (pass B); agreement <= 0.04.
  Tolerance +/-0.18 (1.5 px; the axis is coarse).
- SE: only 26 dpa has caps outside the symbol (caps 25 px wide at +/-8 px). Legend: "Error bars
  smaller than the symbol are masked underneath" -> blank SE elsewhere (SE < ~0.8).
- Legend says values are in Supplementary Table S7 (not opened; exact means/SE may be there).

## 1. Plant material
- cv. Ailsa Craig LA2838 (TGRC), plain WT; compared with S. pimpinellifolium, S. galapagense,
  S. habrochaites.
- Pots in an open field, University of Hyderabad, October-January, day 30 +/- 2 C, night 18 +/- 2 C.
  Flowers tagged at anthesis.

## 2. Harvest
- On-vine; fruit picked at 15, 20, 26, 29, 39 dpa (Fig 1A); AC breaker/ripe timing shown only in
  Supp Fig S2 (not opened). Destructive, n = 5 fruit per point.

## 3. Handling
- No treatments. Delay between picking and assay not stated.

## 4. Ethylene assay
- "As described by Kilambi et al. (2013)": jar volume, incubation time and temperature not given here.

## 5. Colour
- Carotenoids and chlorophyll at 26/29/39 dpa (HPLC), not hue. No colour on the same fruit as Fig 1A.

## 6. Statistics
- Means +/- SE, n = 5.

## 7. Issues
- On-vine dpa series, not postharvest - Moderate.
- Field-grown at 30/18 C (hot days) and assay temperature unknown - Moderate.
- Pre-breaker values unusually high (1.25 at 15 dpa) and a low, flat climacteric (peak 6.5 at
  29 dpa) compared with other AC data - Moderate (possible wound ethylene or method difference).
- Only five, unevenly spaced points - Minor.

## 8. Applicability
- (a) Kinetics: Support only (shape/magnitude cross-check on a dpa axis).
- (b) Colour: no.
- (c) Test: weak qualitative check.

## 9. Download log
- https://cdn.ncbi.nlm.nih.gov/pmc/blobs/c0f7/5853803/e622699a1093/erx28801.jpg ->
  `source_figures/KIL17/erx28801.jpg`, 235,660 bytes.
