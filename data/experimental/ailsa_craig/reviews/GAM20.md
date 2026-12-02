# GAM20: Gamrasni et al. (2020), Agronomy 10(11):1669

Gamrasni D, Feldmesser E, Ben-Arie R, Raz A, Tabatznik Asiag A, Glikman M, Aharoni A, Goldway M.
"Gene Expression in 1-Methylcyclopropene (1-MCP) Treated Tomatoes during Pre-Climacteric Ripening
Suggests Shared Regulation of Methionine Biosynthesis, Ethylene Production and Respiration."
https://doi.org/10.3390/agronomy10111669 (MDPI, open access, CC BY).

Extracted: Fig 2A (MG), 2B (BR) and 2C (EO), **untreated control only** (solid line, filled
circles). 27 rows (9 per series) in `digitised/GAM20.csv`. Script:
`scripts/ailsa_craig/GAM20_digitise.py`. Overlays: `digitised/GAM20_overlay.png` (whole figure)
and `digitised/GAM20_{A,B,C}_overlay.png` (one per panel).

Review date 2 Dec 2026. Read: the full MDPI HTML text (Methods 2.1-2.7, Results 3.1, all legends,
Supplementary Materials note, Author Contributions, Acknowledgements) and Figs 1 and 2 at native
resolution. The supplement (Figure S1) is RT-PCR validation only, so it was not downloaded.

## Digitised values

Conversion: pmol kg-1 s-1 x 3600 s/h x 1e-12 mol/pmol x Vm x 1e9 uL/m3. Vm = 8.314462618 x
293.15 / 101325 = 0.0240551 m3/mol (20 C, 101325 Pa). **Factor = 0.086598.** The paper does not
state the assay temperature or pressure. 20 C is the stated holding temperature, and 101.325 kPa is
assumed. At 25 C the factor would be 0.08808 (+1.7%).

| Series | Day | pmol kg-1 s-1 | uL kg-1 h-1 | SE (uL/kg/h) | tol (uL/kg/h) |
|---|---|---|---|---|---|
| MG | 4 | 13.16 | 1.139 | 0.330 | 0.041 |
| MG | 6 | 19.19 | 1.662 | 0.348 | 0.030 |
| MG | 8 | 42.14 | 3.649 | 0.392 | 0.037 |
| MG | 10 | 84.13 | **7.286** | 0.606 | 0.035 |
| MG | 11 | 25.03 | 2.168 | ambiguous | 0.058 |
| MG | 13 | 29.70 | 2.572 | 0.874 | 0.027 |
| MG | 15 | 38.14 | 3.303 | 0.561 | 0.035 |
| MG | 17 | 38.13 | 3.302 | 1.140 | 0.039 |
| MG | 18 | 22.76 | 1.971 | hidden | 0.031 |
| BR | 4 | 50.21 | 4.348 | hidden | 0.031 |
| BR | 6 | 57.07 | 4.943 | 1.558 | 0.037 |
| BR | 8 | 75.20 | **6.512** | 0.359 | 0.041 |
| BR | 10 | 64.91 | 5.621 | 1.087 | 0.035 |
| BR | 11 | 21.72 | 1.881 | 1.234 | 0.048 |
| BR | 13 | 38.39 | 3.324 | 0.534 | 0.038 |
| BR | 15 | 32.52 | 2.816 | 0.342 | 0.040 |
| BR | 17 | 20.24 | 1.753 | 0.893 | 0.044 |
| BR | 18 | 21.20 | 1.836 | hidden | 0.033 |
| EO | 4 | 55.21 | 4.781 | hidden | 0.044 |
| EO | 6 | 81.92 | **7.094** | 1.038 | 0.079 |
| EO | 8 | 76.25 | 6.603 | hidden behind 1-MCP bar | 0.046 |
| EO | 10 | 41.29 | 3.576 | 1.734 | 0.081 |
| EO | 11 | 33.78 | 2.925 | 0.858 | 0.058 |
| EO | 13 | 36.49 | 3.160 | 0.342 | 0.078 |
| EO | 15 | 26.29 | 2.277 | 0.696 | 0.056 |
| EO | 17 | 21.99 | 1.905 | 0.534 | 0.046 |
| EO | 18 | 21.50 | 1.861 | hidden | 0.044 |

Peaks: MG 7.29 uL/kg/h at day 10; BR 6.51 at day 8; EO 7.09 at day 6 (the first point after day 4).

### How the numbers were obtained

- **Image:** `agronomy-10-01669-g002.png`, 2113 x 2597 px, greyscale. All axes are linear.
- **x axis:** day 4 is the y-axis line (col 406.0). Day 18 is the right end of the x-axis line
  (col 1989.5). That gives 113.11 px/day. The 8 tick-label centres agree within 0.06 day. The figure
  has no tick marks. Every control marker lies within 0.031 day of its nominal day, so the nominal
  days (4, 6, 8, 10, 11, 13, 15, 17, 18) are used.
- **y axis (per panel, from the centres of the six labels 0-100):**
  - A: value = -0.174847 x row + 112.785 (5.72 px/unit), RMS 0.02.
  - B: value = -0.171714 x row + 256.043 (5.82 px/unit), RMS 0.11.
  - C: value = -0.186913 x row + 437.688 (5.35 px/unit), RMS 0.14. Panel C's axis runs above 100.
  - The x-axis line maps to -0.25 / -0.24 / -0.34, against an expected 0. This offset is included
    in the tolerance.
- **Markers:** two independent passes, both automated:
  1. The centroid of the dark mask after a 21 px disk opening, which removes the lines, open rings
     and error bars.
  2. A normalised cross-correlation with a 33 px filled-disk template, refined to sub-pixel.

  The two passes differ by at most 0.39 pmol (MG day 11, where the control and 1-MCP markers
  overlap); every other gap is 0.08 pmol or less.
- **Error bars:** grey caps were found in the side columns of each control marker and paired when
  they were symmetric about it (within 6 px). Every accepted pair was checked visually on zoomed
  crops. There were two manual decisions:
  - **MG day 11:** two bar sets overlap (+/-5.0 or +/-13.1 pmol). Which one belongs to the control
    cannot be decided, so the SE is left blank.
  - **EO day 8:** the only cap pair is symmetric about the 1-MCP marker, so the SE is left blank.

  One cap row was picked by hand. At **BR day 10**, the control's lower cap merges with the 1-MCP
  upper cap; the other candidate row would give an SE 0.4 pmol smaller. MG 18, BR 4, BR 18, EO 4
  and EO 18 show no control bar, so the SE is probably smaller than the marker radius (about
  2.8-3.1 pmol). In total, **7 of the 27 SE values are blank**. Std Dev holds the SE converted to
  uL/kg/h (n = 3).
- **Tolerance (per point):** label-fit RMS + |zero offset| + the larger of the two-pass gap and the
  offset between the marker and the error-bar cap midpoint. It ranges from 0.027 to 0.081 uL/kg/h;
  panel C is worst. A conservative bound of half a marker width is about 0.23-0.27 uL/kg/h.
- **Checks against the text:** Results 3.1 says 1-MCP delayed the ethylene peak by 5, 7 and 2 days
  (MG, BR, EO). The digitised control peaks (days 10, 8, 6) and the 1-MCP peaks seen on the
  overlay (days 15, 15, 8) reproduce exactly those delays. The audit's visual readings
  (`ac_time_courses.md` section 2) all agree within about 1 pmol.

## 1. Plant material

- "Solanum lycopersicum cv. Ailsa Craig ... grown in an open field." No seed source or accession
  is given.
- The Acknowledgements thank the seed company Zeraim Gedera "for their kind help in growing the
  tomatoes". The location is presumably Israel, but neither the region nor the season is stated.
- No growth temperatures, nutrition or irrigation are given, and fruit were not tagged at anthesis.
- The line is plain cv. Ailsa Craig. Nothing in the paper suggests an empty-vector, azygous or Nr/Gr
  background; the work uses only wild-type fruit plus 1-MCP. Genotype risk: **Minor**.
- Ailsa Craig is normally a glasshouse cultivar. Fruit grown in an open field (likely hot and
  high-light) may differ in size and ripening rate from glasshouse fruit in the other AC datasets.
  **Minor to Moderate**, but it cannot be quantified.

## 2. Harvest

- Mature green (MG), breaker (BR) and early orange (EO) fruit were "harvested in the early morning
  hours and immediately transferred to the laboratory".
- The stages are not defined by DAA, a colour chart or USDA class. Fig 1 photos show uniformly green
  MG fruit, yellow-green BR fruit and orange-red EO fruit. The "BR" fruit in Fig 1 look barely
  turning, and the "EO" fruit look close to the USDA pink/light-red stage.
- Fruit mass and number of plants are not given. The photographed fruit look like normal round,
  medium-sized AC fruit.
- Sample sizes:
  - Ethylene: n = 3 individual fruit per stage and treatment.
  - RNA: three pools of 10 fruit per stage for the controls (destructive, separate fruit).

## 3. Handling before and during storage

- **Mock sealing of the controls (verified, Methods 2.2):** 1-MCP was injected into "a 30 L airtight
  barrel containing the tomatoes" at 1 uL/L. "Tomatoes at similar ripening stages were enclosed in
  airtight barrels, under identical conditions served as a control. After 20 h at 20 °C, the
  barrels were opened and the fruit were aerated for another 24 h at 20 °C, after which samples
  were frozen".
  - The paper never says outright that the Fig 2 fruit went through the barrels. Section 2.7 only
    says "Fruit were held at 20 °C, 70% RH for 18 days". But Fig 2 compares 1-MCP-treated fruit
    with controls, and the only described treatment is the barrel, so the controls in Fig 2 were
    almost certainly mock-sealed for 20 h at day 0 to 1.
  - Neither the barrel fruit load nor any scrubbing is stated, so the ethylene and CO2 build-up
    cannot be calculated. As an illustration only: 1 kg of fruit producing 1 uL/kg/h would raise a
    ~29 L free volume by about 0.7 uL/L over 20 h. That is within the range that can speed up MG
    tomato ripening; BR/EO fruit produce more. **Moderate.**
- No washing, disinfection, wounding, infiltration, chilling or ethylene/propylene treatment is
  mentioned.
- **Timeline inconsistency:** the Fig 1 legend says the photos were taken "after 24 h at 20 °C, the
  time of sampling for molecular analysis". Methods 2.2 says 20 h sealed plus 24 h aeration
  (about 44 h). Either way, the period before day 4 is not plotted. **Minor.**
- Storage: 20 °C, 70% RH, 18 days. The x axis is labelled "Days after harvest at 20oC", so day 0 is
  the harvest day, and the barrel period falls on days 0-1.

## 4. Ethylene assay

- Three individual fruit per treatment were "enclosed every other day for 2 h in 600 mL airtight
  containers". This is a static accumulation method.
- Two 2.5 mL headspace samples per jar went to a Varian 300 GC with an alumina column and FID.
  The injector, column and detector were at 85, 75 and 65 °C. No calibration standard is stated.
- The results are expressed as pmole kg-1 s-1. The jar's free volume is not stated (fruit mass is
  not given).
- The assay temperature is not stated; it is assumed to be the 20 °C holding temperature.
- **Sampling days contradict "every other day":** the plotted days are 4, 6, 8, 10, **11**, 13, 15,
  **17, 18**. Days 0-3 are not plotted at all, even though the fruit arrived on day 0.
- The paper does not say whether the same three fruit were re-measured on each day. The 600 mL
  enclosure and individual fruit suggest repeated measures, but this is inferred.

## 5. Colour and other ripening metrics

- The only colour evidence is Fig 1: one uncalibrated photograph per stage and treatment, 4 fruit
  each, taken at 24 h. There is no time course, no instrument colour and no hue values, and the
  photographed fruit are not stated to be the ethylene fruit.
- "1-MCP delayed peel color alteration noticeably in EO tomatoes and slightly in BR" is a
  qualitative statement only.
- Respiration was not measured, although the paper discusses it.
- Hue Angle and the colour columns are therefore blank. **Severe for the colour module.**

## 6. Statistics

- "Values are mean ± SE bars (n = 3)." Points are joined by straight lines (no smoothing). No
  outlier handling is described.
- With n = 3 fruit, the SEs are large at some points: BR day 6 is +/-18 pmol, and EO day 10 is
  +/-20 pmol (48% of the mean).

## 7. Issues that could make the curves unrepresentative

| # | Issue | Severity |
|---|---|---|
| 1 | **Days 0-3 unobserved.** The first point is day 4. For MG, the pre-climacteric baseline and the initial state are missing. BR (50 pmol) and EO (55 pmol) are already high at day 4, so their onset is lost and EO peaks at the second point. | Moderate (MG); Severe for BR/EO onset |
| 2 | **Single-point MG peak followed by a one-day collapse.** MG goes 42 -> 84 -> 25 pmol (days 8, 10, 11), a 70% drop in 24 h, then recovers to 38 by day 15. BR drops 65 -> 22 (-67%) on the same day. EO drops only 18% on day 11, because its fall was days 8-10. None of the 1-MCP curves dips on day 11. The day-11 drop is therefore shared by MG and BR (not EO) and only by the controls; it may be a real post-peak fall or a measurement-day artefact. The peak's height and timing between days 8 and 11 are poorly constrained. | Moderate |
| 3 | **Mock sealing:** 20 h in a 30 L airtight barrel at the start, with unknown fruit load, so ethylene/CO2 build-up cannot be quantified. | Moderate |
| 4 | Open-field crop; season, maturity definition (no DAA) and fruit mass are not given. | Minor to Moderate |
| 5 | The unit conversion assumes a 20 °C assay at 101.325 kPa (about +/-2% if the assay was nearer 25 °C). | Minor |
| 6 | The sampling schedule ("every other day") contradicts the plotted days 10/11 and 17/18. The photo timing (24 h) contradicts the Methods (20 h + 24 h). | Minor |
| 7 | 7 of 27 SEs cannot be recovered (hidden or ambiguous); n = 3 fruit only. | Minor |
| 8 | No quantitative colour data. | Severe (colour module only) |

## 8. Applicability verdict

- **(a) Calibrating ethylene kinetics:**
  - **MG: Core for test/validation, not first-choice calibration.** It has a detached-MG rise, peak
    and decline at a stated constant 20 °C, with SE, and comes from an independent lab and crop.
    But the day 0-3 baseline is missing, the peak rests on one point, and the start was
    mock-sealed. Fitting would need fclim_0 and the initial ethylene to be free or tied to another
    dataset, and the day-10/11 pair should get its stated SE weights.
  - **BR and EO: Support.** They are useful for testing how the model handles more advanced initial
    maturity (fclim_0). They cannot constrain the climacteric onset because it happened before
    day 4.
- **(b) Colour module: Reject.** There is no quantitative colour data.
- **(c) Test only:** the MG curve is the best use. It is an out-of-sample 20 °C test of an Arrhenius
  shift from a 24-25 °C calibration. A reasonable test target is the time and height of the peak
  (about 7.3 uL/kg/h at day 10, with an uncertain shoulder between days 8 and 11).

## 9. Download log

All downloads used curl (User-Agent "Mozilla/5.0") from MDPI hosts only. No browser, CAPTCHA or
login was involved.

| URL | Saved as | Size (bytes) | Result |
|---|---|---|---|
| https://www.mdpi.com/2073-4395/10/11/1669/htm (redirected to /1669) | scratchpad only (article HTML, read as text; not in project) | 479,680 | 200 |
| https://www.mdpi.com/agronomy/agronomy-10/agronomy-10-01669/article_deploy/html/images/agronomy-10-01669-g001.png | (deleted: 153-byte 404 HTML) | 153 | 404 |
| same path, g002.png | (deleted: 153-byte 404 HTML) | 153 | 404 |
| https://mdpi-res.com/agronomy/agronomy-10-01669/article_deploy/html/images/agronomy-10-01669-g001.png | `source_figures/GAM20/agronomy-10-01669-g001.png` (Fig 1 photos, 2363x1452 RGB) | 1,875,981 | 200; sha256 c363d5771a1364a521f8db0e43b2c4f667d20acb05d310dc5a2a0f6076a73fd9 |
| https://mdpi-res.com/agronomy/agronomy-10-01669/article_deploy/html/images/agronomy-10-01669-g002.png | `source_figures/GAM20/agronomy-10-01669-g002.png` (Fig 2, 2113x2597 grey) | 318,952 | 200; sha256 5a6aef12a44aa423067b7fc411b3ce582e0155af5296be41ee6eac9dda78f401 |

The `mdpi-res.com` URL is the image link given in the article HTML; it is MDPI's own resource
host.

## Gaps

- Not checked: Gamrasni et al. 2020, Postharvest Biol. Technol. 166:111219 (the ICDH1 paper from the
  same group and year). It may describe the same AC harvest or the ethylene protocol in more
  detail.
- The 1-MCP protocol paper (Bio-Protocol 2017, ref. 14) was not read. It may give the barrel fruit
  load.
