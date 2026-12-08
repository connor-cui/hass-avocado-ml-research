# Digitisation log: Digitiser B (blind holdout, D1 and D2)

Date: 2026-12-08. I worked independently and did not open `extraction_A/`, anyone else's `extracted*.json`, `score*.py` or `frozen_grid*`.

## Tools and files
- Text layer and embedded images were dumped with pypdf 7.2.0 (system Python 3.15). Pillow and numpy came from the project `.venv`, used read-only; nothing was installed.
- `pages/D1_p2_img1_Im2.png` (687x734 px) is the only image of Figs 1-6, so it sets the resolution limit. `pages/D1_p2_img0_Im1.png` is Table 1.
- `pages/D2_p*_img0_*.tiff.png` are the D2 page scans (about 2100x2850, 1-bit).
- Zoomed check crops with pixel grids: `pages/D1_fig1_grid.png`, `D1_fig1_zoomA/B.png`, `D1_fig3_grid.png`, `D1_fig3_zoomA-D.png`, `D1_fig5_grid.png`, `D1_fig5_zoomA/B.png`, the legend crops, `D2_p4_small.png` and `D2_table2_zoom.png`.
- All coordinates below are pixels in `D1_p2_img1_Im2.png`: x to the right, y downward.

## D1: Erickson & Yamashita 1964

### What the paper gives
- The temperatures are printed in C, with F in the legends: 6 (42.8), 9 (48.2), 12 (53.6), 15 (59.0), 18 (64.4), 21 (69.8), 24 (75.2), 27 (80.6), 30 (86.0), 33 (91.4), 36 (96.8), 39 (102.2).
- Pressure panels:
  - Fig 1: 6-15 C. Line styles come from the Fig 2 legend: 6 solid, 9 dotted, 12 dashed, 15 dash-dot. Markers are filled circles.
  - Fig 3: 18-27 C. 18 solid, 21 dotted, 24 dashed, 27 long dash. Markers are open circles.
  - Fig 5: 30-39 C. 30 solid, 33 dotted, 36 dashed, 39 long dash. Markers are filled triangles.
- The y axis is "PRESSURE, hundreds of grams", 0-6. The x axis is DAYS, 0-32.
- Results text (pdf p2-p3):
  - 6 C did not ripen within 32 d.
  - 9 C: 8/8 fruit were ripe at the 32-d sample and 1/8 at the 28-d sample.
  - From 21 C up to and including 27 C, all fruit in the sample were ripe in 10 days.
  - At 30 and 33 C, not every fruit was soft enough to eat even after 10 d.
  - At 33 C and above, the flesh darkened.
- No table gives days to ripe.

### Calibration (axis pixel to value)
Tick centroids on the left axis (darkness profile over x = 104-108) give the y pixel for each value in hundreds of g:

| value (100 g) | Fig 1 y | Fig 3 y | Fig 5 y |
|---|---|---|---|
| 0 | 200.67 | 413.45 | 625.46 |
| 1 | 172.23 | 385.23 | 597.52 |
| 2 | 143.61 | 356.87 | 568.68 |
| 3 | 115.44 | 328.31 | 540.71 |
| 4 | 86.35 | 300.10 | 512.59 |
| 5 | 57.99 | 271.54 | 484.39 |
| 6 | 29.71 | 242.73 | 456.39 |

- Linear regression scale: Fig 1 = 28.522 px per 100 g, Fig 3 = 28.440, Fig 5 = 28.199. The intercepts are 200.71, 413.64 and 625.42.
- Zero (y0) is the measured centre of the x-axis line near the data, because the scan is slightly tilted (about 0.5 px over 100 px): Fig 1 = 200.95, Fig 3 = 413.0, Fig 5 = 625.3.
- Formula: g = 100 * (y0 - y) / scale.
- X ticks (top or bottom ticks, centroids):
  - Fig 1: day 0 = 101.8, 4 = 129.6, 8 = 157.7, 12 = 185.6, 16 = 213.4, 20 = 241.5, 24 = 269.5, 28 = 297.0. That is 6.97 px/day.
  - Fig 3: day 0 = 103.0, 4 = 131.0, 8 = 159.2 to 159.5, 12 = 186.9, 16 = 214.7, 20 = 242.7, 24 = 270.1 to 270.8, 28 = 297.9 to 298.3, 32 = 326.0. That is 6.97 px/day.
  - Fig 5: day 0 = 104.1 to 104.4, 8 = 160.8, 12 = 187.9, 16 = 216.4, 20 = 244.1, 24 = 272.0. That is about 7.02 px/day.
- Marker x positions were turned into days and assigned to the nearest plausible sampling day:
  - Fig 1: every 4 days, 0-32.
  - Fig 3: days 0, 4, 6, 8, 10, 12, 14, 16, 19.
  - Fig 5: days 0, 2, 4, 5, 6, 7, 8, 10, 12.
- Marker centres:
  - Filled markers: darkness-weighted centroid of 3x3-core blobs.
  - Open circles: the ring centre (all rings are 4 px tall).
- Resolution: 1 px is about 3.5 g, so 10 g is about 2.8 px above the axis line.

### Digitised points
Values are in g. "floor" means the marker rests on the x-axis line (see the judgement call below). The day-0 value is shared, because one initial lot was tested.

**Fig 1** (y0 = 200.95, 28.522 px/100 g)

| T (C) | points (day: g) [pixel x, y] |
|---|---|
| shared | d0 about 487 [106.5, 62.3], partly merged with the y axis |
| 6 | d4 cluster 500-520 (merged blob [130.2, 55.5]); d8 401 [157.4, 86.6]; d12 351 [185.8, 101.4]; d16 297 [213.3, 116.5] (overlaps the 9 C marker); d20 471 [241.4, 66.5]; d24 421 [269.1, 80.6]; d28 328 [297.4, 107.6]; d32 230 [325.3, 135.4]. Never at or below 10 g, so null. |
| 9 | d4 about 520 (cluster); d8 about 355 [157.7, 99.8] (merged with 12 C); d12 321 [186.3, 109.6]; d16 297 (shared with 6 C); d20 447 [241.4, 73.6]; d24 191 [269.8, 146.6]; **d28 97.9 [297.6, 173.0]**; **d32 floor 6.5 [325.2, 199.1]**. |
| 12 | d4 cluster; d8 about 355 (merged); d12 299 [186.4, 115.6]; d16 270 [213.8, 123.9]; **d20 131.5 [241.6, 163.4]**; **d24 floor 10.3 [269.8, 198.0]** (this blob also holds the 15 C marker); d28 and d32 floor. |
| 15 | d4 about 471 [129.5, 66.7]; d8 335 [158.1, 105.6]; **d12 258.4 [186.2, 127.3]**; **d16 floor 9.5 [214.1, 198.2]**; d20 floor 8.1 [242.0, 198.6]; d24, d28 and d32 floor. |

Fig 1 floor-marker values are 9.5, 8.1, 10.3, 6.5 and 6.5 g, mean 8.18 g.

**Fig 3** (y0 = 413.0, 28.440 px/100 g)

| T (C) | points (day: g) [pixel x, y] |
|---|---|
| shared | d0 about 475 [103, about 278] |
| 18 | d4 517 [131, 266]; d6 about 395 [145, 300.5] (a second ring at [145.5, 306] reads 377; which ring is 18 C is uncertain); d8 297 [159.5, 328.5]; **d10 167.0 [173, 365.5]**; **d12 floor 8.8 [187-190, 410.5]**; d14, d16 and d19 floor 8.8 / 8.8 / 7.0. |
| 21/24/27 | d4 two or three rings at [131, 291-295], about 415-430; d6 rings 377 [145.5, 306], 327 [143.5, 320.5] and 211 [143, 353.5]; d8 rings **179.3 [160, 362]** and **89.7 [157.5, 387.5]**. The second d8 ring is a 9-row dark blob, which I read as two overlapping circles. **d10 floor 8.8 [173.5, 410.5]** for all three curves; they converge there. |

- Assignment I used: 21 C gets the 179 g ring at d8 (the slowest of the three), and 24 and 27 C get the 90 g ring.
- I could not resolve the line styles reliably. The result is 9.86-9.89 d under any assignment.

**Fig 5** (y0 = 625.3, 28.199 px/100 g)

| T (C) | points (day: g) [pixel x, y] |
|---|---|
| shared | d0 about 477 [106.1, 490.7] |
| 30 (solid) | d2 492 [117.8, 486.8]; d4 462 [131.9, 495.4]; d5 391 [138.7, 515.4]; d6 314 [146.1, 536.7]; d7 about 143 [154.5, 585.1]; d8 70.4 [160.4, 605.5]; **d10 20.8 [174.2, 619.4]**; **d12 floor 9.6 [188, about 622.6]**. |
| 33 (dotted) | d2 about 423 [117.7, 506.1]; d4 about 311 [132.3, 537.6]; d5 220 [139.5, 563.4]; d6 137 [146.8, 586.8]; d7 93 [153.6, 599.2]; d8 17.3 [161.1, 620.4]; d10 20.8 (the same marker as 30 C, or hidden under it); d12 floor 9.6 (shared). |
| 36 / 39 | "Hump" curve: d7 about 170 [153.1, 577.5]; d8 113 [160.0, 593.5]; d10 152 [174.7, 582.5]; d12 95 [188.4, 598.6]. "Plateau" curve: d7 253 [153.7, 554.2]; d8 262 [160.5, 551.5]; d10 274 [174.6, 548.3]; d12 263 [188.4, 551.4]. Days 4-6 also have markers at 352 [139.1, 526.3], 313 [139.0, 537.3] and 213 [146.9, 565.4]. Which curve is 36 and which is 39 is unresolved. Neither ever reaches 10 g, so both are null. |

- The Fig 5 day-12 triangle (30/33): apex at 619.8, base at 624.3 (resting on the axis), centroid about 622.6, which gives 9.6 g.

### Judgement calls
1. **Axis-resting ("floor") markers.** Every marker that represents a ripe lot sits with its lower edge on the x-axis line. Their centres read 6.5-10.3 g, about 2-3 px above the axis, which equals the marker radius. At this resolution that cannot be told apart from exactly 10 g.
   - I used the per-panel mean of the floor-marker values as the floor value for interpolation: 8.2 g (Fig 1), 8.4 g (Fig 3) and 9.6 g (Fig 5, a single marker).
   - This treats a marker on the floor as at or below 10 g, which matches the authors' definition (ripe at 10 g or less) and their text.
   - Taken one by one, the 12 C day-24 marker reads 10.3 g. If that reading were taken literally, 12 C would cross at a later floor sample. I see that as pixel noise and did not apply it.
   - The JSON gives brackets for a floor of 5 g (earliest) and 10 g (the crossing equals the floor day).
2. **Zero line.** I used the measured axis-line centre near the markers rather than the tick-regression intercept. The difference is 0.1-0.6 px, which matters only for the floor markers.
3. **Rule (a) vs (b).** The text gives a number of days only for 6 C (null), 9 C (32) and 21/24/27 C (10). The primary `days_to_ripe` applies rule (a) to those temperatures and rule (b) to the rest. `days_to_ripe_digitised_all` applies rule (b) everywhere, and the two sets agree within 0.32 d.
4. **36 and 39 C** are sampled only to day 12 and never reach 10 g, so they are recorded as null ("did not ripen" within the sampled period). 6 C reaches 230 g at 32 d, so it is null too.
5. **30 and 33 C** share the day-10 marker (20.8 g) and the day-12 floor marker, so both give 11.89 d. If 33 C went straight from its d8 value (17.3 g) to d12, the result would be 11.71 d.

### Crossings (log-linear interpolation of ln g in time)

| T | t1 | F1 (g) | t2 | F2 (g) | t_cross | floor 5 g | floor 10 g |
|---|---|---|---|---|---|---|---|
| 9 | 28 | 97.9 | 32 | 8.2 | 31.68 | 31.07 | 32 |
| 12 | 20 | 131.5 | 24 | 8.2 | 23.71 | 23.15 | 24 |
| 15 | 12 | 258.4 | 16 | 8.2 | 15.77 | 15.30 | 16 |
| 18 | 10 | 167.0 | 12 | 8.4 | 11.89 | 11.60 | 12 |
| 21 | 8 | 179.3 | 10 | 8.4 | 9.89 | 9.61 | 10 |
| 24 | 8 | 89.7 | 10 | 8.4 | 9.86 | 9.52 | 10 |
| 27 | 8 | 89.7 | 10 | 8.4 | 9.86 | 9.52 | 10 |
| 30 | 10 | 20.8 | 12 | 9.6 | 11.89 | 11.03 | 12 |
| 33 | 10 | 20.8 | 12 | 9.6 | 11.89 | 11.03 | 12 |

The text cross-checks are consistent: 9 C lies between 28 and 32, 21-27 C is about 10, and 30-33 C is above 10.

## D2: Hopkirk et al. 1994, 1991 experiment

- Source: Table 2 on pdf page 4 (journal p. 308). Fruit were stored at 6 C for 10 days, then ripened. I read it from the full-resolution scan crop (`pages/D2_table2_zoom.png`), and it matches the PDF text layer.
- Shelf life (days): 15 C = 15.8a, 20 C = 9.2bc, 25 C = 8.6c, 30 C = 9.8b. ANOVA P<0.001.
- 30 C did not ripen normally. The text says the fruit "became rubbery in texture and failed to soften normally", and uneven ripening was 100% at 30 C. The value printed in the table is 9.8.
- The text says 25 C softened at the same rate as 20 C.
