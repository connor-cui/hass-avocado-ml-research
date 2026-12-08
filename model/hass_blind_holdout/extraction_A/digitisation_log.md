# Digitisation log, digitiser A

Date: 2026-12-08. Worked independently of digitiser B: did not open `extraction_B/`, any
`extracted*.json` other than my own output, `score*.py` or `frozen_grid*`. I did read the
extraction rule in `protocol_blind_holdout.json` (step 4) so I applied it as written.

## Tools and files

- System Python 3.15 + pypdf (run with `-I`) dumped raw image streams. The project `.venv`
  Python (PIL/numpy already installed; nothing installed) was used only to convert and measure
  the images. Scripts were kept in the session scratchpad, not in the repo.
- `pages/D1_p2_Im1.png` is Table 1 (relative humidity only). `pages/D1_p2_Im2.png` (687x734 px)
  holds Figures 1-6. `pages/D2_p1..p7_im*.png` are the 7 scanned D2 pages.
- Zooms used for reading: `pages/D1_fig1_zoom.png`, `D1_fig3_zoom.png`, `D1_fig5_zoom.png`,
  `*_grid.png` (pixel grid overlays), `D1_fig1_tail_grid.png`, `D1_fig5_bottom_zoom.png`,
  `D1_fig5_tail_zoom16.png`, `D1_fig5_legend_zoom.png`, `D2_p4_small.png`, `D2_table2_crop.png`.
- All pixel coordinates below are in `D1_p2_Im2.png` (x right, y down).

## D1: Erickson & Yamashita 1964

The paper has no per-temperature days-to-ripe table. The text states only partial results
(see "Text cross-check"), so rule (b) was used for all 12 temperatures: digitise the mean
pressure curves and take the first crossing of 10 g.

The axis is pressure in **hundreds of grams**, linear 0-6. 10 g = 0.10 axis units.

### Calibration (axis pixel to value)

Tick marks were found from dark-pixel runs along the frames.

| Panel (temps) | x: day 0 | x: day 32 | px/day | y ticks (value: row) | px/unit | zero row used near the tail |
|---|---|---|---|---|---|---|
| Fig 1 (6, 9, 12, 15 C) | 102.0 | 325.5 | 6.984 | 6: 30.5; 5: 58.7; 4: 87.0; 3: 116.0; 2: 144.5; 1: 172.7 | 28.43 | axis line centre 201.0 (measured at x = 150-322; 200.6-201.1) |
| Fig 3 (18, 21, 24, 27 C) | 103.0 | 326.0 | 6.969 | 6: 243.5; 5: 271.7; 4: 300.5; 3: 328.7; 2: 357.0; 1: 385.0; 0: 413 | 28.25 | axis line centre 413.0 (x = 150-270) |
| Fig 5 (30, 33, 36, 39 C) | 104.0 | 327.0 | 6.969 | 6: 456.3; 5: 483.5; 4: 512.0; 3: 540.0; 2: 568.0; 1: 596.4 | 28.03 | axis line centre 625.56 (x 150), 625.39 (168), 625.0 (182-195); slight scan skew, so local value used |

The x ticks every 4 days were on the top frame. Fig 1: 102, 129.5, 158, 186, 213.5, 241.5,
269.5, 297, 325.5. Fig 3: 103, 131, 159.3, 187, 215, 242, 270, 298, 326. Fig 5: 104, 132,
159.5, 187.3, 215, 243, 271, 299, 327. The right frame lies just past day 32.

As a check, the common day-0 mean (one initial lot) reads 4.86 (Fig 1), 4.77 (Fig 3) and
4.80 (Fig 5) hundreds of grams.

Line styles and markers come from the legends (Fig 2 legend for Fig 1):
- Fig 1, filled dots: 6 C solid, 9 C dotted, 12 C dashed, 15 C dash-dot.
- Fig 3, open circles: 18 C solid, 21 C dotted, 24 C dashed, 27 C dash-dot.
- Fig 5, triangles: 30 C open triangle, solid; 33 C filled triangle, dotted; 36 C dashed; 39 C dash-dot.

### Marker reading method

- **Points well above 10 g**: intensity-weighted centroid in a 7x7 px window around the marker,
  after blob detection or a manual guess. Accuracy is about +/-0.5 px, which is +/-2 g. That has
  a negligible effect on ln(firmness) at 90-300 g.
- **Points near the axis (the ripe plateau)**: the bottom half of these markers merges with the
  axis line and the connecting lines, so their centroid is biased. I used the uncontaminated
  **top edge** instead. The edge is the subpixel row where the 5-column darkness profile reaches
  1.5, and a calibrated offset is added to get the marker centre:
  - Fig 1 filled dots: offset +2.03 px (SD 0.29), from 7 isolated dots.
  - Fig 3 open circles: offset +2.02 px (SD 0.21), from 5 isolated rings.
  - Fig 5 triangles: offset +2.75 px (SD 0.44). This is where the legend's connecting lines
    meet the legend triangles (6 measurable cases). It is close to the triangle centroid.
- **Sensitivity checks**: (i) background-subtracted blob centroid; (ii) the centre of the
  connecting line between tail markers, fitted and extrapolated to the marker's x.
  The value is (zero row - marker row) / (px per unit) x 100 g.

### Digitised points (grams). Bold = the bracketing pair used.

**Fig 1** (each "tail" marker sits at the bottom near the axis):

| Day | 6 C | 9 C | 12 C | 15 C |
|---|---|---|---|---|
| 0 | 486 (shared) | 486 | 486 | 486 |
| 4 | 517* | 519* | 501* | 472 |
| 8 | 403 | 358* | 352* | 335 |
| 12 | 350 | 322 | 300 | **260** |
| 16 | 297 | 292 (overlaps 6 C) | 271 | **9.4** (tail; top edge 196.30, centre 198.33) |
| 20 | 472 | 448 | **131.5** | 7.6 (tail; top 196.80, centre 198.83) |
| 24 | 423 | 191 | **12.1** (tail; top 195.54, centre 197.57; the highest marker in a blob shared with 15 C) | ~7-9 (hidden in the same blob) |
| 28 | 329 | **97.4** | **5.6** (tail blob; top 197.38, centre 199.41) | 5.6 (same blob) |
| 32 | 232 | **6.4** (tail blob; top 197.14, centre 199.17) | 6.4 (same blob) | 6.4 (same blob) |

\* Day 4 and 8 symbols for 6/9/12 C overlap, so which value belongs to which curve is
uncertain. This does not affect any crossing.

Line-based check of the Fig 1 tail (15 C dash-dot line at rows 198.3-198.5): 9.5 g at 16 d,
9.0-9.4 g at 20 d, 9.2 g at 24 d, 6.9-7.6 g at 24-28 d.

**Fig 3** (from day 10 onward, the 21/24/27 C tails overlap one another, and from day 12
onward the 18 C tail joins them):

| Day | 18 C | 21 C | 24 C | 27 C |
|---|---|---|---|---|
| 0 | 477 (shared) | 477 | 477 | 477 |
| 4 | 520 | 437 | 429 | 422 (the 21/24/27 symbols overlap) |
| 6 | 395 | 329 | 381 | 210 |
| 8 | 298 | **180.0** | **93.2**+ | **91.9**+ |
| 10 | **167.1** | **9.2** (shared tail ring; edge from cols 173-176 to avoid the incoming lines; top 408.39, centre 410.41) | **9.2** | **9.2** |
| 12 | **7.3** (top 408.91, centre 410.93) | 7.3 | 7.3 | 7.3 |
| 14 | 7.9 | 7.9 | 7.9 | 7.9 |
| 16 | 7.0 | 7.0 | 7.0 | 7.0 |
| 19 | 4.2 | 4.2 | 4.2 | 4.2 |

\+ The 24 and 27 C day-8 symbols overlap as one blob spanning rows 384-389. Two centres
were read (0.932 and 0.919 units), so which value belongs to which curve is arbitrary; the
effect on the crossing is under 0.02 d.

Line-based check: 6.6 g at 10 d and 8.1-8.5 g at 12 d. If the day-10 ring top is taken at row
409, the day-10 value is 7.1 g.

**Fig 5**:

| Day | 30 C (open, solid) | 33 C (filled, dotted) | 36 C (dashed) | 39 C (dash-dot) |
|---|---|---|---|---|
| 0 | 480 (shared) | 480 | 480 | 480 |
| 2 | 492 | 425 | 470* | 469* |
| 4 | 462 | 313 | 440* | 440* |
| 5 | 390 | 220 | 353 | 313 |
| 6 | 315 | 137 | 312 | 216 |
| 7 | 175 | 92.5 | 143 | 252 |
| 8 | 69.7 | **17.3** (top 617.84, ref 620.59; a short vertical stroke under the symbol runs to the axis) | 113 | 262 |
| 10 | **19.6** (top 616.96, ref 619.71) | 19.6 (assumed shared, see below) | 150 | 274 |
| 12 | **7.8** (top 620.07, ref 622.82; zero 625.0) | 7.8 (assumed shared) | 95.1 | 263 |

\* The 36 and 39 C symbols at 2-4 d overlap, so the curve assignment is uncertain.

Line-based check for 30 C (solid line between 10 and 12 d, cols 178-185, rows 621.0-622.0):
16.1 g at 10 d and 10.5 g at 12 d.

### Crossings (primary estimator)

| T (C) | Bracket | Days to 10 g |
|---|---|---|
| 6 | none (min 232 g at 32 d) | null |
| 9 | 28 d 97.4 g -> 32 d 6.4 g | 31.35 |
| 12 | 24 d 12.1 g -> 28 d 5.6 g | 24.97 |
| 15 | 12 d 260 g -> 16 d 9.4 g | 15.92 |
| 18 | 10 d 167 g -> 12 d 7.3 g | 11.80 |
| 21 | 8 d 180 g -> 10 d 9.2 g | 9.94 |
| 24 | 8 d 93.2 g -> 10 d 9.2 g | 9.93 |
| 27 | 8 d 91.9 g -> 10 d 9.2 g | 9.92 |
| 30 | 10 d 19.6 g -> 12 d 7.8 g | 11.46 |
| 33 | 10 d 19.6 g -> 12 d 7.8 g (assumed shared with 30 C) | 11.46 |
| 36 | none (min 95 g) | null |
| 39 | none (min ~216 g) | null |

The formula is t = t0 + (t1 - t0) * (ln f0 - ln 10) / (ln f0 - ln f1).

### Sensitivity (other near-axis estimators or assumptions)

- 9 C: 31.66 if day 32 = 8.1 g (blob centroid); 31.82 if 9.0 g.
- 12 C: 23.91 if the day-24 marker is <= 10 g (e.g. 9.4 g like the 15 C marker); 25.17 with
  the blob centroid (11.2 g, then 7.6 g).
- 15 C: 15.94 with the line-based 9.5 g; 16.29 with the plain centroid (10.1 g at 16 d,
  8.8 g at 20 d); 17.1 with the background-subtracted centroid (10.5 g).
- 18 C: 11.88 (line-based 8.3 g).
- 21 C: 9.75-9.79. 24/27 C: 9.69.
- 30 C: **null** with the line-based (10.5 g) or bounding-box-centre (10.5 g) reading of
  day 12. This is the most threshold-sensitive temperature: its 12-d mean is 7.8-10.5 g.
  11.73 if day 12 = 9.0 g.
- 33 C: **null** if the 33 C series is not sampled after 8-10 d, or does not share the 30 C
  10/12-d means (last visible mean 17.3 g at 8 d).

### Judgement calls

1. **Method.** The rule says to transcribe if the paper states days to ripe per temperature.
   It does not, for most temperatures. The text statements use a different endpoint ("all fruit
   in the sample ripe"), so I digitised every temperature and used the text only as a check.
2. **Near-axis markers.** The plateau values (5-12 g) are within about 1 px of the 10 g
   threshold. I used one calibrated top-edge estimator throughout and report alternatives above.
   The 15 C, 12 C and 30 C values are the most affected.
3. **12 C at 24 d.** The tail blob at 24 d contains two markers. Its top is about 0.5-1 px
   higher than the single 15 C markers at 16 and 20 d, so I assigned the higher marker (12 g)
   to 12 C, whose dashed line arrives from above, giving 24.97 d. If instead the 12 C mean at
   24 d were <= 10 g, the result would be 23.9 d.
4. **33 C after 8 d.** No filled (33 C) triangle is visible at 10 or 12 d. The dotted line
   leaves the 8-d symbol horizontally (dots at x 164-169, row ~620) and runs into the open
   30 C symbol at 10 d. The text says both 30 and 33 C were examined after 10 d. So I treated
   33 C as coinciding with the 30 C symbols at 10 and 12 d. The alternative is null.
5. **Curve assignment** at overlapping early points (days 2-8) is uncertain in places. None of
   these points brackets a crossing.

### Text cross-check (D1, pdf pages 2-3), not used for the values

- 6 C: "did not ripen within the time limits of the experiment (32 days)". Matches null.
- 9 C: all 8 fruit ripe at 32 d; 1 of 8 ripe at 28 d. Matches 31.35 d.
- Shortening with temperature up to 21 C. From 21 C up to and including 27 C, "the time
  required for all fruit in the sample to ripen was 10 days". Matches 9.9 d.
- 30 and 33 C: pressures fell faster, but ripening was irregular and "even after 10 days not
  every fruit" was soft. Matches 11.5 d (above 10).
- Flesh seriously darkened at 33 C and above.

## D2: Hopkirk et al. 1994, 1991 experiment

- Source: Table 2 on journal p. 308 (pdf page 4, scanned image `D2_p4_im4.png`). The crop
  `D2_table2_crop.png` was read directly. The OCR text layer gives the same numbers.
- Caption: stored at 6 C for 10 days, then ripened at various temperatures (1991 data).
- Shelf life (days), with Duncan letters: **15 C 15.8a; 20 C 9.2bc; 25 C 8.6c; 30 C 9.8b**
  (ANOVA P<0.001).
- Other columns, for context. Uneven ripening: 0, 1, 77, 100 %. Stem end rot: 1, 12, 80, 66 %.
- Results text (p. 308):
  - 30 C fruit "became rubbery in texture and failed to soften normally".
  - 25 C softened at the same rate as 20 C.
  - All 25 and 30 C fruit were commercially unacceptable.
  - 15 C had a significantly longer shelf life than 20 or 25 C.
- So 30 C did not ripen normally. 9.8 d is the printed value, recorded with that note.
- The endpoint is "fully ripe" (Methods: usually 1-2 d after optimum eating firmness), timed at
  the ripening temperature. The 10-d hold at 6 C is not included.
