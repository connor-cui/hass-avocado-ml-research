# SAL07 — Saladié et al. (2007), Fig 2A (AC ethylene) and Fig 2C (AC a*)

Saladié M, Matas AJ, Isaacson T, ... Watkins CB, Rose JKC (2007) A reevaluation of the key
factors that influence tomato fruit softening and integrity. *Plant Physiol* 144:1012-1028.
doi:10.1104/pp.107.097477 · PMID 17449643 · **PMCID PMC1914194** (Europe PMC search confirms
the DOI/PMID, but lists the paper as *not* in Europe PMC; the PMC ID converter gives PMC1914194).
PMC marks it free to read ("[OA]" footnote) but not open-access licensed; the publisher bars
XML full-text download.

Read: PMC HTML full text (Abstract, Results "Ripening-related traits", Fig 1-2 legends, Materials
and Methods incl. "Respiration Rate and Ethylene Production Measurements", turgor and statistics
sections, Acknowledgments, supplemental list). Fig 2 image inspected at native resolution and
zoomed grey-level listings.

Outputs: `digitised/SAL07.csv` (10 ethylene rows `SAL07-F2A-WT`, 4 a* rows `SAL07-F2C-WT`),
`digitised/SAL07_overlay.png`, script `scripts/ailsa_craig/SAL07_digitise.py`.

## Extracted values

Fig 2A, AC dashed line, sampled at integer days 0-9 (Methods: "on a daily basis for 9 ... d";
there are no markers, so the line is read at each day, not at arbitrary points). Units as
printed: Ethylene (nL/g/h), which equals µL kg-1 h-1 (x1).

| Day | Ethylene (µL/kg/h) | Pass B check | Tolerance ± | Note |
|---|---|---|---|---|
| 0 | 0.83 | – | 0.50 | AC/DFD lines overlap; **1.43 if the printed "0" label is taken literally** |
| 1 | 0.83 | – | 0.62 | as day 0 (alt 1.43); AC leaves the common baseline at ~day 1.1 |
| 2 | 3.80 | 3.74 | 1.02 | steep rise (0.76 nL/g/h per px of x) |
| 3 | 7.92 | 7.74 | 1.16 | AC and DFD lines touch |
| 4 | 10.40 | 10.45 | 0.54 | |
| 5 | 11.71 | 11.75 | 0.36 | |
| 6 | 12.15 | 12.19 | 0.32 | |
| 7 | 10.92 | 10.97 | 0.84 | AC crosses DFD at ~day 7 |
| 8 | 7.94 | 7.79 | 0.82 | |
| 9 | 4.53 | 4.54 | 0.71 | line continues to ~2.6 at day 9.6, where it ends |

Peak of the drawn line: **12.2 µL/kg/h at day 5.8** (dash gaps at about days 5.2-5.5 and 6.0-6.3, so
the true line maximum may sit in a gap: ±0.3 µL/kg/h, ±0.3 d).

Fig 2C, AC = black bars (mean ± SE, n = 20), "Color (a index)" = CIELAB a*:

| Stage | a* | SE (whisker) | Tolerance ± |
|---|---|---|---|
| MG | -11.37 | 0.75 | 0.20 |
| Br | -9.69 | 1.18 | 0.20 |
| Pi | 3.99 | 3.55 | 0.20 |
| RR | 15.47 | 0.93 | 0.20 |

DFD (solid line / white bars) was not extracted. For the record only: DFD ethylene plateaus at
~9.5 between days 3.5 and 6.5, peaks at ~16 around day 12 and the line runs to ~day 23.

## Digitising details

- Source: PMC figure, 430 x 366 px JPEG (the only resolution reachable; see log).
- **x calibration (Fig 2A)**: tick centroids day 0 (y-axis line) → col 29.67, 5 → 63.0,
  10 → 99.0, 15 → 132.2, 20 → 167.2, 25 (right frame) → 201.25. Linear fit
  col = 6.878·day + 29.41, residuals ≤ 0.8 px (0.12 d). Linear axis.
- **y calibration (Fig 2A)**: labelled ticks 2 → row 123.0, 6 → 93.4, 10 → 63.0, 14 → 33.0,
  18 → 4.7 (top frame). Fit value = −0.13464·row + 18.540 (7.43 px per nL/g/h), residuals
  ≤ 0.1. Unlabelled minor ticks check at 3.83, 8.04, 11.85, 15.98 (expected 4, 8, 12, 16): linear.
- **y-axis anomaly (new finding)**: the axis is labelled 0, 2, 6, 10, 14, 18. The gap 0→2 is the
  same 30 px as 2→6, so the scale is not linear if every label is right. On the linear scale set
  by 2-18, the bottom line labelled "0" is at **−2.06**, and the minor tick below "2" is at
  −0.18 ≈ 0. The most likely explanation is a −2 to 18 axis with the bottom label misprinted as "0".
  Fig 2B in the same figure also has a unit error ("CO2 (mL/g/h)", which would be roughly 1000x
  too high for tomato; mL/kg/h is meant). So the labels were not carefully checked. The CSV uses
  the linear scale. For values below 2 (days 0-1 only) the Notes also give the literal-label
  value (1.43). Values ≥ 2 are the same under both readings.
- **Curve**: pass A, manual picks of the dashed-line centre column by column (41 points, 0.5 px
  rounding, from grey-level listings), linear interpolation. Pass B, automatic intensity-weighted
  centroids of dark clusters (grey < 200) nearest pass A. Columns where the DFD line lies within
  4 px are rejected, and a local quadratic is fitted over ±4 px. The passes agree within
  0.18 µL/kg/h where both exist (days 2-9). Days 0-1 have no independent pass B because the two
  lines overlap there.
- **Tolerance** per point = |A − B| + 1.5 px line half-width (0.20) + local slope × 1 px x-error
  (+2 px y if the AC and DFD lines touch). Range 0.32-1.16 µL/kg/h; median about 0.7. This does
  **not** include the day-placement uncertainty (below) or the y-label ambiguity for values < 2.
- **Fig 2C**: y ticks 20 … −15 all labelled, rows 201.0 … 336.0, a* = −0.26043·row + 72.649
  (3.84 px per unit), residuals ≤ 0.3. Bar end = 50% grey-level crossing; whisker cap =
  intensity centroid. Tolerance ±0.75 px = ±0.20 a*.
- Overlay inspected: all ten circles and pass B crosses lie on the dashed AC line; bar ends
  and caps lie on the black bars.

## Verification of the earlier audit notes (`ac_time_courses.md`)

- Confirmed: Fig 2A is a smoothed line with no markers and no error bars. The PMC image is
  only 430 x 366 px. Fig 2C is a bar chart at four stages (MG, Br, Pi, RR), n = 20, mean ± SE.
  The colour fruit are not the six ethylene fruit (n differs), and the paper never links them.
- Corrected: the audit read the AC line as "starts near 2". On the linear scale it starts at
  about 0.8 (1.4 if the "0" label is taken literally), because of the axis anomaly above.
  "Falls to about 3 by day 9" is better given as 4.5 at day 9 and 2.6 at the line end (day 9.6).
  Peak "about 12 around days 5-6": confirmed (12.2 at day 5.8). The "shoulder" the audit saw
  belongs to the DFD plateau. AC rises steeply to ~9 by day 3.3, then more slowly to its peak.
- New: the drawn extents (AC to 9.6 d, DFD to ~23 d) do not match "9 or 21 d", and the y-axis
  label is inconsistent.

## 1. Plant material

- "Tomato fruit (*Solanum lycopersicum*; AC and DFD) plants were greenhouse grown at Cornell
  under 16 h light, 8 h dark conditions, using standard practices." The AC seed source or
  accession is not stated. The acknowledged seed donor (J. Saladié) presumably supplied DFD, but
  this is not stated.
- AC is the plain cultivar used as a comparator. No transgenic, empty-vector, azygous or
  mutant (Nr/Gr) background is mentioned, and no isogenic lines exist for DFD.
- Greenhouse temperature, season, nutrition and plant number are not stated.
- "Flowers were tagged on the day of anthesis". AC and DFD take a similar time to reach mature
  green; development spans roughly 10-50 DAA (Fig 1).

## 2. Harvest

- "Six AC and DFD fruits were harvested at the MG stage and kept at 20°C." It is unclear whether
  that means six per cultivar (presumed) or six in total.
- MG is scored by external colour (Lashbrook et al. 1994). The DAA at harvest is not given,
  though tagging means it was known.
- Fruit mass: "individual fruit of known weight", but the values are not reported. Sorting
  criteria and the number of plants are not stated.
- Colour (Fig 2C) used n = 20 fruit per stage. Whether these fruit ripened detached or were
  picked at each stage is not stated. The general Methods say fruit were "harvested at the
  appropriate stage immediately prior to analysis", which suggests on-plant ripening and a
  different population.

## 3. Handling

- No washing, disinfection, infiltration, wounding, 1-MCP, ethylene or propylene treatment is
  reported. No chilling is mentioned. There is no stated holding period before day 0: the x axis
  is "Days post MG", from detachment.
- Storage was 20 °C. Humidity and light during storage are not stated.

## 4. Ethylene assay

- Each fruit was sealed for **2 h** in a **475 mL glass jar** with a septum, **daily**, for 9 d
  (AC). It is a static accumulation (closed-jar) assay on the **same fruit each day** (repeated
  measures).
- Ethylene: Hewlett-Packard 5710A GC-FID. CO2: Fisher 1200 Gas Partitioner, TCD (1 mL headspace).
  The headspace sample volume for ethylene is not stated.
- Assay temperature is not stated separately. It is assumed to be 20 °C, the storage temperature.
- A rough headspace check (assuming ~70 g fruit, not reported): 12 nL/g/h × 70 g × 2 h ≈ 1.7 µL
  in ~0.4 L ≈ 4 µL/L at the end of sealing. That is brief and low, so autocatalysis or CO2 build-up
  within a seal is unlikely to matter.

## 5. Colour or other ripening metrics on the same fruit

- CO2 (Fig 2B) was measured on the same six fruit and jars, but its unit label is wrong.
- Colour: Minolta CR300, a*. This is Fig 2C, **by stage, n = 20, different fruit, not on the
  day axis**. Soluble solids (Fig 2D) are also by stage.
- No hue angle, no photos on the day axis, and no a* at the ethylene sampling days. The Fig 1
  photographs are a developmental series, not calibrated.
- Consistency check: the turgor-study Methods (Davis-grown fruit) give MG a* about −7 to −3,
  Br 5-6, RR 14-16 and OR ≥ 20. Fig 2C AC RR (15.5) agrees, but **Br (−9.7) is far greener than
  "5 to 6"**. So stage scoring or the measurement position differed between experiments.
- Fig 2C has no legend. AC = black bars is inferred from the Fig 2D legend ("AC (black bars)
  and DFD (white bars)").

## 6. Statistics

- Fig 2A: the line is presumably the mean of six fruit. It is drawn smoothed and without points
  or error bars, and the smoothing method is not stated.
- The general statement "Data are presented as means and the se" does not give the spread for 2A.
- Fig 2C/D: mean ± SE, n = 20. Outlier handling is not described. Tests used were JMP t-tests
  (α = 0.05) and, for texture, SAS Tukey-Kramer.

## 7. Issues that could make the curve unrepresentative

| # | Issue | Severity |
|---|---|---|
| 1 | Smoothed marker-less line: daily values are read off an interpolated curve. The smoothing can round the peak and shift the timing. | **Moderate** |
| 2 | Day placement: Methods say daily for 9 d (AC) / 21 d (DFD), but the drawn lines run to 9.6 d / ~23 d. The mapping of measurement days to the x axis is uncertain (about ±0.5 d). | **Moderate** |
| 3 | y-axis label anomaly: the printed "0" sits at −2.06 on the linear 2-18 scale. AC values below 2 (days 0-1, the pre-climacteric baseline) are 0.83 or 1.43 depending on the reading. | **Moderate** (Severe if the initial ethylene level is fitted) |
| 4 | No error bars; n = 6 is ambiguous (per cultivar or total), so noise and weights must be assumed. | Moderate |
| 5 | Low-resolution figure (430 px); tolerance 0.3-1.2 µL/kg/h, largest on the steep rise (days 2-3) and where the AC and DFD lines touch (days 0-1, 3, 7). | Minor |
| 6 | Averaging fruit with different onset times flattens and broadens the mean peak compared with single-fruit kinetics. | Moderate (for peak-rate parameters) |
| 7 | MG defined only by colour, with DAA not reported. The rise from day ~1 suggests advanced MG fruit. | Minor |
| 8 | 20 °C, versus the model's 25 °C reference. This is usable through the Arrhenius term and is a test feature rather than a flaw. | Minor |
| 9 | Static 2 h sealing in 475 mL jars, repeated daily on the same fruit. | Minor |
| 10 | AC seed source and greenhouse conditions are unstated. The plain AC cultivar is not a transgenic control. | Minor |
| 11 | Colour: stage-based a* on different fruit (n = 20), not hue, with no day axis. Br a* conflicts with the Methods' stage ranges. The AC = black-bar assignment is inferred. | **Severe** (for the colour module) |

## 8. Applicability verdict

- **(a) Calibrating ethylene kinetics: Support.** The shape is usable: onset about day 1-2,
  peak 12.2 at about day 5.8 and a decline to about 2.6 by day 9.6. But the data are a smoothed
  mean without errors, with uncertain day placement and an ambiguous baseline. If used, give
  days 0-1 low weight (or fit both baseline readings), apply the per-point tolerance, and add
  ±0.5 d time uncertainty.
- **(b) Colour module: Reject.** a* by stage on different fruit cannot be put on the day axis
  or converted to the HSV hue the model uses.
- **(c) Test only: Yes, recommended.** It is an independent lab (Rose/Watkins, Cornell) and a
  temperature (20 °C) for an out-of-sample check of peak timing and peak height after Arrhenius
  scaling. Compare against the tolerance band, not the exact points.
- CSV Applicability column: "Support" for the 2A rows and "Reject (colour module)" for the 2C rows.

## 9. Download log

| When (2 Dec 2026) | URL | Saved as | Size | Result |
|---|---|---|---|---|
| figure | https://cdn.ncbi.nlm.nih.gov/pmc/blobs/c759/1914194/e9a0ba4777ab/pp1441012f02.jpg | `source_figures/SAL07/pp1441012f02.jpg` | 25,180 bytes, 430 x 366 px, SHA-256 A83D19CD32EC94C4FB1D5B3C4E45C17FE219E8F7A0E21319D8C1ECDEF13D1E19 | OK (curl) |
| text | https://pmc.ncbi.nlm.nih.gov/articles/PMC1914194/ | scratchpad only (not in project) | 298,780 bytes | OK; read as text |
| text | https://pmc.ncbi.nlm.nih.gov/articles/PMC1914194/figure/fig2/ | scratchpad only | 15,771 bytes | Same 430 px image; no larger version linked |
| metadata | Europe PMC REST search `DOI:10.1104/pp.107.097477`; `PMC1914194/fullTextXML` | – | – | Found (PMID 17449643, inEPMC = N); full-text XML returned HTTP 500 |
| metadata | NCBI efetch db=pmc id=1914194 | scratchpad only | 10,749 bytes | Front matter only ("publisher does not allow downloading of the full text in XML form") |
| attempted | https://pmc.ncbi.nlm.nih.gov/articles/PMC1914194/pdf/pp1441012.pdf | – (stub deleted) | 1,817 bytes | Returned a "Preparing to download" proof-of-work bot check. **Not bypassed**, so the PDF (a possibly higher-resolution figure) was not obtained |
| attempted | https://doi.org/10.1104/pp.107.097477 → academic.oup.com | – | 5,559 bytes | HTTP 403 Cloudflare "Just a moment" challenge. **Stopped**, not bypassed |
| not fetched | Supplemental Fig S1 (pericarp microscopy PDF) and Video S1 | – | – | No ethylene or colour data |

The shared browser pane was not used. A higher-resolution Fig 2 would need the user to open the
PMC PDF or the OUP page in a normal browser. It would reduce tolerance 1 and help with issue 3,
but not with issues 1-2.
