# BAR05: Barry et al. 2005, Fig 2A (control Ailsa Craig ethylene by ripening stage)

Barry CS, McQuinn RP, Thompson AJ, Seymour GB, Grierson D, Giovannoni JJ (2005). Ethylene
insensitivity conferred by the Green-ripe and Never-ripe 2 ripening mutants of tomato.
*Plant Physiol* 138:267-275. doi:10.1104/pp.104.057745 (PMC1104181). Lab: Giovannoni,
Boyce Thompson Institute / USDA-ARS, Ithaca (Cornell). Co-authors from Warwick HRI and
Nottingham.

Outputs: `digitised/BAR05.csv` (5 rows, Dataset ID `BAR05-F2A-WT`), `digitised/BAR05_overlay.png`,
`scripts/ailsa_craig/BAR05_digitise.py`.

## Extracted curve (AC only)

| Stage | Days after breaker | Ethylene (nL g-1 h-1 = uL kg-1 h-1) | SE (as plotted) | Tolerance |
|---|---|---|---|---|
| 1 MG | blank (gap to breaker not given) | 0.14 | not resolvable | +/-0.10 |
| 2 Br | 0 | 1.86 | not resolvable (hidden) | +/-0.05 |
| 3 Br+3 | 3 | 4.94 | 0.42 (symmetric cap pair) | +/-0.05 |
| 4 Br+7 | 7 | **5.54** | 0.47 (lower cap only) | +/-0.05 |
| 5 Br+10 | 10 | 4.56 | 0.28 (upper cap only) | +/-0.05 |

- Peak 5.54 at Br+7. Br+3 is 89% of peak, Br+10 is 82% and Br is 34%.
- With samples only at 0, 3, 7 and 10 days, the true peak day is poorly resolved: anywhere
  between about Br+3 and Br+10.
- **Correction to the audit:** the audit gives the peak as "about 6 at stage 4", but that is
  the Gr and Nr-2 lines (about 5.9 and 6.05). AC is the lower stage-4 marker at 5.54.
- Calibration: y axis is linear, 0-7, with 8 ticks (30.67 px per unit; max residual 0.003). The
  x axis is an Excel category axis, so stage centres sit midway between tick marks.
  - The figure spaces stages 1-5 equally even though they are 3-4 days apart, so the plotted
    line shape is distorted.
  - The CSV uses true days from breaker.
- Two passes. Pass A was manual marker extents and cap pairs. Pass B was automatic
  line-darkness refinement along the AC segments. They agree within 0.01 at Br to Br+10.
- **How the AC line was identified.**
  - All three series are black with near-identical 4-6 px markers in the legend:
    AC diamond (6 px tall, pointed top and bottom), Gr square (4x4), Nr-2 triangle
    (flat 6 px base).
  - Stage 3: the middle marker is a diamond (rows 64-69); the top is a 4 px square; the bottom
    has a flat 6 px base.
  - Stage 4: the Nr-2 triangle apex is at the top of the cluster; the AC diamond is the lower
    marker.
  - Stage 5: the top marker has a pointed bottom (diamond), the middle a widening base
    (triangle) and the bottom is square.
  - Segment tracing (mean grey level along each candidate straight segment) links
    Br 1.86 -> Br+3 4.94 -> Br+7 5.54 -> Br+10 4.56 consistently. Alternative links are mostly
    white.
  - Confidence in the identity is good but not certain at this resolution. The figure is
    416 px wide and no larger version was obtainable.
- MG: all three markers overlap on the x axis (rows 211-217) and cannot be separated. The
  value 0.14 is the cluster centre; the end of the traced AC segment gives 0.09. The paper
  says only that ethylene "was low in mature green fruits".
- SE: the error bars at Br and MG are hidden behind markers, so Std Dev is blank. At Br+7 and
  Br+10 only one cap is visible and SE is taken from that cap. The bars are SE with n >= 8,
  not SD.

## 1. Plant material and genetic background

- "Homozygous Nr/Nr seed and the parental cultivar AC (nr/nr) were originally obtained from
  the Glasshouse Crops Research Institute (Littlehampton, Sussex, UK)."
- The plotted "control AC" is the recurrent parent used to build the Gr NIL (backcrossed 5x)
  and the Nr-2 NIL (backcrossed 6x). It is **plain Ailsa Craig, not a NIL sibling, not
  transgenic and not an azygous segregant**. The Gr and Nr-2 donors came from TGRC
  (LA2453, LA2455).
- Growth: "greenhouses equipped with heating and cooling systems and supplemental lighting
  at Cornell University", in peat-based compost with fertilizer. **Greenhouse temperatures,
  photoperiod and season are not stated.**
- Tagging: DPA values are quoted (AC breaker at about 5 weeks post-anthesis; stage-5 AC fruit
  at about 42 DPA), which implies tagging at anthesis. The method is not described.
  - These two approximations are slightly inconsistent: 35 + 10 = 45, not 42.
  - The MG harvest age is not given.

## 2. Harvest

- "Fruit were harvested at five developmental stages ... mature green (stage1), breaker
  (stage 2), breaker + 3 d (stage 3), breaker + 7 d (stage 4), and breaker + 10 d (stage 5)."
- Breaker is not defined by a colour criterion for AC. For the NILs, stages were assigned by
  colour.
- n >= 8 individual fruit per stage. The number of plants, fruit mass and sorting are not given.

## 3. Handling (on-vine vs detached): ON-VINE

- Each stage was a separate harvest after ripening on the plant. Br+n means n days of on-plant
  ripening in the greenhouse.
- Fruit were detached only for the assay, so this is a destructive stage series, not a
  postharvest time course.
- The time between harvest and sealing is not stated (wound/handling ethylene is possible).
- No washing, 1-MCP, ethylene or propylene treatment of these fruit. The 20 uL L-1 ethylene
  treatment applies only to the separate MG fruit in Fig 2C.

## 4. Ethylene assay

- "sealing whole fruits in airtight jars for 2 h at 22°C after which a 1-mL sample of the
  headspace was taken and injected on to a Hewlett-Packard 5890 series II gas chromatograph
  equipped with a flame ionization detector. Samples were compared to a standard of known
  concentration and normalized for fruit mass."
- Accumulation method. Jar volume is not given. Destructive: different fruit at each stage.
  The GC belonged to the Watkins lab (Acknowledgments).

## 5. Colour or other ripening metrics

- No quantitative colour on these fruit.
- Fig 1B is a photo series ("Fruits are not comparable ages").
- Fig 2B is RNA blots (E4, E8, PSY1, PG) on pooled pericarp of 3 fruit per stage.
- Colour columns are left blank.

## 6. Statistics

- Means of at least 8 fruit, +/- SE.
- Markers are joined by straight lines on an equally spaced stage axis.
- No outlier handling is described.

## 7. Issues that could make the curve unrepresentative

| Issue | Severity |
|---|---|
| On-vine ripening in a greenhouse with unstated, fluctuating temperatures; assay at 22 C. Not comparable with a detached constant-temperature model clock | **Severe** for kinetics; **Moderate** for shape-only use |
| Only 4 dated points (0, 3, 7, 10 d); peak day poorly resolved; MG time unknown | Moderate |
| Low figure resolution; AC distinguished from Gr/Nr-2 only by 4-6 px marker shapes and line tracing | Moderate (identity checked three ways) |
| MG value not separable from the mutant lines; SE hidden at MG and Br | Minor (MG is near zero for all three) |
| Single-cap SE at Br+7 and Br+10 | Minor |
| Breaker not defined; time from harvest to sealing not stated | Minor |
| Equal stage spacing on the x axis distorts the visual shape (corrected in the CSV by using days) | Minor |
| Timing differs from LU01: here Br+7 is the highest point and Br+10 is still 82% of peak; in Lu 2001, B+7 is 45% of peak. Consistent with on-vine vs (probably) detached handling, or with lab/season differences | Note |

## 8. Applicability verdict

- (a) Calibrating ethylene kinetics: **No.** On-vine design, unknown greenhouse temperature,
  4 dated points.
- (b) Colour module: **No.** No colour data.
- (c) Test only: **Weak qualitative check only.**
  - Align the model at breaker.
  - Compare normalised ratios: Br/peak about 0.34, Br+3/peak about 0.89, Br+10/peak about 0.82.
  - Label it "external qualitative consistency check".
- CSV Applicability: **Support (stage series)**.

## 9. Download log (2026-12-02; curl, no browser)

| URL | Saved as | Size | Result |
|---|---|---|---|
| https://cdn.ncbi.nlm.nih.gov/pmc/blobs/990c/1104181/6fa0b08d6667/pp1380267f02.jpg | `source_figures/BAR05/pp1380267f02.jpg` | 27,471 B (416x566) | used (Fig 2A) |
| https://pmc.ncbi.nlm.nih.gov/articles/PMC1104181/ | session scratchpad only (HTML read as text) | 180,845 B | full text, legends, Methods |
| https://www.ebi.ac.uk/europepmc/webservices/rest/PMC1104181/fullTextXML | none | - | HTTP 500 |
| https://pmc.ncbi.nlm.nih.gov/articles/PMC1104181/pdf/pp1380267.pdf | none | 1.8 KB HTML | JavaScript "Preparing to download" interstitial; not pursued |
| https://europepmc.org/backend/ptpmcrender.fcgi?accid=PMC1104181&blobtype=pdf | none | - | HTTP 403 |
| https://doi.org/10.1104/pp.104.057745 (academic.oup.com) | none | - | HTTP 403 Cloudflare challenge; stopped, not bypassed |

- The image MD5 starts with `6fa0b08d6667`, matching the PMC blob ID.
- The paper lists no supplementary material.
