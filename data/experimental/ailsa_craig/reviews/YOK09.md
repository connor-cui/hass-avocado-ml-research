# YOK09: Yokotani et al. (2009), Fig 5 (WT Ailsa Craig, no 1-MCP)

Yokotani N, Nakano R, Imanishi S, Nagata M, Inaba A, Kubo Y (2009). *Ripening-associated ethylene
biosynthesis in tomato fruit is autocatalytically and developmentally regulated.* J Exp Bot
60(12):3433-3442. doi [10.1093/jxb/erp185](https://doi.org/10.1093/jxb/erp185), PMC2724697,
PMID 19605457. Open access (CC BY-NC 2.0 UK).

Sources read: the Europe PMC full-text XML (methods, results, all legends, supplementary list)
and the Fig 5 image (485x367 px, greyscale) at native resolution. Supplementary Fig S1 (a second
WT run with RiEIL-10) could not be downloaded (see the download log).

Files: `digitised/YOK09.csv` (12 rows), `digitised/YOK09_overlay.png`,
`scripts/ailsa_craig/YOK09_digitise.py`, `source_figures/YOK09/jexboterp185f05_ht.jpg`.

## Extracted values (open circles, "Wild-type -")

Units as printed are nl g-1 h-1, so the value in µL kg-1 h-1 is the same number. The error bars
are SE (n = 3).

| Day | Ethylene (µL/kg/h) | SE | Tolerance | Comment |
|---:|---:|---:|---:|---|
| 1 | 0.14 | not readable | ±0.09 | marker mostly hidden; read from the visible upper arc |
| 2 | 0.15 | < 0.22 | ±0.05 | bar inside the marker |
| 3 | 0.21 | not readable | ±0.05 | lower half hidden by a square |
| 4 | 1.75 | 0.56 | ±0.05 | |
| 5 | 2.91 | 1.05 | ±0.05 | |
| 7 | 4.56 | 0.26 | ±0.05 | arms asymmetric in the raster (0.22 up, 0.30 down) |
| **9** | **6.62** | 1.07 | ±0.05 | **peak** |
| 11 | 5.11 | 0.56 | ±0.05 | |
| 13 | 3.44 | 0.33 | ±0.05 | |
| 15 | 2.01 | not readable | ±0.05 | whiskers merge with the RiEIL markers |
| 18 | 2.20 | not readable | ±0.05 | bar hidden behind the WT+1-MCP square and RiEIL- circle |
| 20 | 0.99 | < 0.22 | ±0.05 | bar inside the marker |

The peak is 6.62 ± 1.07 (SE) at day 9. The rise starts between days 3 and 4. There is a
second small hump (2.0 at day 15, 2.2 at day 18) before the drop to 1.0 at day 20.

## Digitising details

- **Y axis.** The inward tick marks for 1-10 were found automatically on the left frame, at rows
  14, 45, 75, 106, 137, 168, 198, 229, 260 and 290. The x-axis line (row 320) is 0. A linear
  least-squares fit gives 30.66 px per unit, with a largest residual of 0.024 units. The axis is
  linear, not log.
- **X axis.** Major tick marks are not drawn. Faint grey minor ticks (one per day) are visible for
  days 10-20 just above the axis, at x = 251 ... 463.5. A linear fit gives 21.24 px per day, with a
  largest residual of 0.02 d. The markers for days 4-13 sit about 0.1 d left of the integer
  days (a 2 px rendering offset), so the days were assigned as integers.
- **Marker centres.** I picked a seed for each marker by eye on 5-14x zoomed crops. Two automated
  passes then refined it:
  - Pass A: normalised cross-correlation with a ring template (radius 6.75 px), searched on a
    0.25 px grid.
  - Pass B: a least-squares circle fit to the dark ring pixels.
  - The two passes agree within 0.12 px for the unobstructed markers, so the tolerance is set by
    the 1.5 px floor (±0.05).
- **Days 1 and 3 were read manually.** Both automated passes fail on these two markers:
  - Day 1: they lock onto the grey RiEIL(-) circle, whose crescent shows above the white WT
    circle (centre row 313.4, 0.23). I compared each visible arc's half-chord against the
    unobstructed day-2 marker, row by row. This puts the WT centre at row 316.4, which is 0.14.
    The tolerance (±0.09) covers both readings.
  - Day 3: the result is 0.21 (automated 0.23).
- **SE bars.** The whisker was traced from the ring edge to the outer cap, and the reported value
  is the mean of the upper and lower arms. The day-7 upper cap coincides with the top of the ring
  and was read by hand from the 8x crop (row 173.9).
- **Comparison with the text and the audit.**
  - No numbers are quoted in the text.
  - The audit's visual readings (0.2, 0.15, 0.2, 1.75, 2.9, 4.55, 6.6, 5.1, 3.45, 2.0, 2.2, 1.0)
    agree within 0.02 at every point except day 1, where the audit read 0.2 and I read 0.14.
  - The audit's SE estimates were "±1.1 at day 5, ±1.0 at day 9". I read 1.05 and 1.07.

## Workbook vs re-digitised

Workbook rows: `Integrated_Data`, Dataset ID `YOK09-PDF-WT-no1MCP`, 12 rows. The workbook's Std
Dev column is empty.

| Day | Workbook | Re-digitised | Difference | Within tolerance? | SE (n=3) to add |
|---:|---:|---:|---:|---|---:|
| 1 | 0.2 | 0.14 | -0.06 | yes (±0.09) | not readable |
| 2 | 0.2 | 0.15 | -0.05 | borderline (±0.05) | < 0.22 (leave blank) |
| 3 | 0.2 | 0.21 | +0.01 | yes | not readable |
| 4 | 1.8 | 1.75 | -0.05 | borderline | 0.56 |
| 5 | 2.9 | 2.91 | +0.01 | yes | 1.05 |
| 7 | 4.5 | 4.56 | +0.06 | borderline | 0.26 |
| 9 | 6.6 | 6.62 | +0.02 | yes | 1.07 |
| 11 | 5.1 | 5.11 | +0.01 | yes | 0.56 |
| 13 | 3.4 | 3.44 | +0.04 | yes | 0.33 |
| 15 | 1.9 | 2.01 | +0.11 | **no** | not readable |
| 18 | 2.2 | 2.20 | 0.00 | yes | not readable |
| 20 | 1.0 | 0.99 | -0.01 | yes | < 0.22 (leave blank) |

The audit's verdict that the workbook copy is faithful holds. Every value is within about one
marker radius, and only day 15 is clearly outside the tolerance.

**Corrections to make in the integrated workbook (I have not edited it):**

1. Fill **Std Dev** with the SE values above: day 4 0.56, day 5 1.05, day 7 0.26, day 9 1.07,
   day 11 0.56, day 13 0.33. Leave days 1, 2, 3, 15, 18 and 20 blank and note "SE bar hidden by
   markers; < 0.22 where inside the marker". Add "values are SE, n=3" to Notes, because the column
   header says Std Dev.
2. Change **day 15** from 1.9 to **2.0**.
3. Optional, but within the figure's resolution: day 1 0.2 to 0.14, day 2 0.2 to 0.15, day 4
   1.8 to 1.75, day 7 4.5 to 4.56. The day-1 marker is mostly hidden, so flag it as uncertain
   (±0.09).
4. **Notes:** "held overnight at 24°C" is stated in Methods for the developmental harvest series
   (Fig 3), not for the Fig 5 storage experiment. Reword it as "overnight hold stated for the Fig 3
   series; not stated for Fig 5".
5. "Image Available?" currently reads "Representative only; no verified day match". This paper
   has no photographs of the stored fruit (Fig 1D shows on-plant maturities of different fruit), so
   "No" is more accurate.

## 1. Plant material

- "Solanum lycopersicum cv Ailsa Craig (Asamizu and Ezura, 2009)" was the wild type. The citation
  points to the Japanese tomato resource paper. The seed lot is not given beyond that.
- The WT is a non-transformed plant, not an empty-vector or azygous line. The transgenic lines
  (RiEIL-10/-16/-18, 35S hairpin silencing of LeEIL1-4) and a *rin* NIL (from the TGRC, Davis)
  are separate genotypes.
- There is no hint of an Nr/Gr or other mutant background in the WT.
- The plants grew in a greenhouse at Okayama University "under standard conditions (25/20 °C)".
  Season, nutrition and plant number are not stated.
- Fruit age is given in days after anthesis (DAA), which implies anthesis tagging. The wild type
  "reached the turning stage at ∼40 DAA" on the plant.

## 2. Harvest

- Fig 5 fruit were "harvested 35 d after anthesis", which is mature green. This is about 5 d
  before on-plant turning, so these fruit are early-to-mid MG.
- Fruit mass, number of plants and sorting criteria are not stated.
- n = three replications. Whether each replication is one fruit or a pool is not stated.

## 3. Handling

- Storage: "stored in an atmosphere with or without 5 ml l−1 1-MCP ... in an airtight chamber with
  soda lime at 24 °C. Fruit were removed from the chamber daily for ventilation."
  - The control was therefore **enclosed** with a CO2 scrubber. Its own ethylene could build up
    for up to 24 h between ventilations (there was no ethylene scrubber).
- The 1-MCP dose is internally inconsistent. Methods say "5 ml l−1" and the Fig 6 legend says
  "5 ppm". This affects only the +1-MCP arms; the WT control was untreated.
- No washing, disinfection, wounding, chilling or transport is described.
- An overnight 24 °C hold "to reduce harvest shock" is stated only for the Fig 3 developmental
  series.

## 4. Ethylene assay

- Fruit were enclosed "in an airtight chamber for 3 h at 24 °C". A 1 ml headspace sample was
  injected into a Shimadzu GC-4CM (FID, activated-alumina column).
- The chamber volume and fruit mass are not given, so the accumulated headspace concentration
  cannot be checked.
- Repeated measures: "Ethylene production was monitored during treatment ... After 20 d of
  treatment, the fruits were frozen". The same stored fruit were sampled repeatedly.

## 5. Colour or other ripening metrics on the same fruit

None. Fig 1D shows photographs of on-plant fruit at several maturities. Figs 4 and 6 report ACS
transcripts, including on the control fruit at day 20. There is no colour or firmness time course
for the Fig 5 fruit.

## 6. Statistics

- "Vertical bars are the SE of three replications." The points are joined by straight lines;
  there is no smoothing.
- No outlier handling is described.
- Some SE bars are smaller than the marker (days 2 and 20), and others are hidden by overlapping
  markers (days 1, 3, 15 and 18).

## 7. Issues that could make the curve unrepresentative

| Issue | Severity |
|---|---|
| Mock-enclosed control: airtight chamber with soda lime, ventilated once a day, so ethylene can build up between ventilations and the gas atmosphere differs from free air | Moderate |
| Early-MG harvest (35 DAA, about 5 d before on-plant turning), so the long lag (rise from day 4, peak day 9) partly reflects maturity at harvest | Moderate (for initial-condition fitting) |
| n = 3, SE bars missing or hidden at 6 of 12 points | Minor |
| Day 1 and day 3 markers partly hidden; day-1 value uncertain by ±0.09 | Minor |
| Second hump at day 18 (2.2) after 2.0 at day 15; within the SE scatter of the other series, but it shapes the decline phase | Minor |
| Low-resolution raster (485x367); markers 13.5 px across = 0.44 units | Minor |
| 1-MCP dose typo (ml l-1 vs ppm); does not affect the WT control | Minor |
| Supplementary Fig S1 (a second WT run) not obtained, so between-run variability is unknown | Minor |

## 8. Applicability verdict

- **(a) Calibrating ethylene kinetics: Core.**
  - The fruit were detached at MG and the time origin is known (days after harvest at 35 DAA).
  - The 12 points cover the pre-rise, rise, peak and decline.
  - Temperature was a constant 24 C for storage and assay, 1 C from the user's 25 C.
  - Account for the mock-enclosed atmosphere and for the early maturity, which affects fclim_0.
- **(b) Colour module: not usable.** No colour was measured.
- **(c) Test only:** could serve as a hold-out, but it is the best-placed AC calibration curve at
  24-25 C, so it is better used for calibration.

## 9. Download log (2 Dec 2026, curl; no browser)

| URL | Saved as | Size (bytes) | Result |
|---|---|---:|---|
| https://cdn.ncbi.nlm.nih.gov/pmc/blobs/57bb/2724697/74bdb42f9074/jexboterp185f05_ht.jpg | `source_figures/YOK09/jexboterp185f05_ht.jpg` | 45,764 (sha1 b3e9e292737f…) | OK, 485x367 greyscale JPEG |
| https://europepmc.org/articles/PMC2724697/bin/jexboterp185f05_ht.jpg (also f03, erp185_1.pdf) | deleted | 5,5xx each | 403 "Just a moment..." bot challenge (Cloudflare); not attempted further |
| https://cdn.ncbi.nlm.nih.gov/pmc/blobs/57bb/2724697/a644e1c551c1/erp185_1.pdf (path built from the XML URN) | deleted | 117,805 | 404 HTML |
| https://pmc.ncbi.nlm.nih.gov/articles/instance/2724697/bin/erp185_1.pdf and .../PMC2724697/pdf/erp185.pdf | deleted | 1,817 each | "Preparing to download" proof-of-work bot check; not bypassed |
| https://www.ebi.ac.uk/europepmc/webservices/rest/PMC2724697/supplementaryFiles | deleted | 19,606 | HTTP 500 |
| https://doi.org/10.1093/jxb/erp185 (academic.oup.com) | scratch only | 5,540 | 403 Cloudflare challenge; publisher supplement not reachable |

The PMC article HTML page and the Europe PMC full-text XML were read into the session scratchpad
only, to obtain figure URLs and text. **Gap:** Supplementary Fig S1 (WT with RiEIL-10) was not
obtained. A user with a browser could download it from the PMC "Supplementary Data" link and check
whether its WT curve repeats Fig 5.
