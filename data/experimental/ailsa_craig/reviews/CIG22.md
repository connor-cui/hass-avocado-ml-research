# CIG22 - Cigliano et al. (2022), Horticulture Research 9:uhab042

Cigliano RA, Aversano R, Di Matteo A, Palombieri S, Termolino P, Angelini C, Bostan H, Cammareri M,
Consiglio FM, Della Ragione F, Paparo R, Valkov VT, Vitiello A, Chiusano ML, Frusciante L, Grandillo S,
Conicella C et al. *Multi-omics data integration provides insights into the post-harvest biology of a
long shelf-life tomato landrace.* Hortic Res 9:uhab042 (2022). doi:10.1093/hr/uhab042, PMC8801724
(OUP, open access). Omics data in Mendeley Data doi:10.17632/jnhhh4v9zm.1 (no physiology numbers).

Extracted: the 'Ailsa Craig' (AC, orange, solid line) ethylene series of Fig 2d, with the AC colour
index of Fig 2a attached to the rows whose stage also appears in Fig 2a.

| Dataset ID | Source | Stages (time) | n | Peak (nL g-1 h-1 = uL kg-1 h-1) |
|---|---|---|---|---|
| CIG22-F2D-AC | Fig 2d | MG, B, B+2, B+4, B+6, B+8 (days 0-8 after breaker; MG blank), Ph 10, Ph 30 (post-harvest, time blank) - 8 rows | >=5, SD | 15.55 at B+4 |

Files: `digitised/CIG22.csv` (8 rows), `digitised/CIG22_overlay.png`,
`scripts/ailsa_craig/CIG22_digitise.py`, source in `source_figures/CIG22/`.

## How the numbers were obtained

Only the PMC/NCBI-CDN raster (683 x 385 px, four panels) could be obtained; the PMC PDF and the
supplement zip returned a proof-of-work "Preparing to download" page and academic.oup.com returned a
Cloudflare "Just a moment" challenge. Neither was bypassed, so no vector source was available.

- **Fig 2d calibration**: 9 inward y ticks (18 ... 2, found automatically left of the axis line at
  x = 370) plus the x-axis line (row 356 = 0): v = -0.129155 py + 46.0028 (7.74 px per nL g-1 h-1,
  max residual 0.04). Linear axis. X: 8 category tick marks on the axis line (x = 403 ... 634, 33 px
  apart); category centre = midpoint between ticks (MG 386.5 ... Ph 30 617.5).
- **Values**: the AC markers are tiny and merge with the 3 px orange line, so pass A = intersection of
  straight-line fits to the orange-line centroid on the adjacent segments (columns >= 4 px from a
  vertex), evaluated at the category centre; pass B = orange-weighted centroid in a 3-column window.
  Max |A - B| = 0.24 units (MG, where the marker sits on the x axis). Tolerance reported as
  max(|A - B|, 2 px = 0.26) = 0.26 for all points.
- **SD bars**: light-grey whiskers traced up/down the category column to their caps; half-length =
  (bottom cap - top cap)/2. The bar midpoints agree with the extracted centres within 1 px. MG and
  Ph 30 bars are not resolvable (markers on the axis; SD left blank).
- **Fig 2a colour index**: 8 light gridlines (55 ... -15 by 10) plus the zero baseline (row 138):
  v = -0.44155 py + 61.172 (2.27 px/unit, max residual 0.24). Bar end = outer row where >= 50 % of
  the orange bar width is orange; SD = whisker cap distance beyond the bar end (upper arm; lower arm
  for the negative B bar). Tolerance ~ +/-0.5 CI units.
- **Text check**: Results say ethylene "increased immediately after breaker, peaked at 4 days after
  breaker and dropped to a negligible level in post-harvest" (stated for LUC; AC curve has the same
  shape) and AC produced more ethylene than LUC at all stages - consistent. The earlier audit's
  visual reading "about 15.6 at B+4" matches 15.55.

Extracted values (uL kg-1 h-1, SD): MG 0.07 (-), B 4.98 (1.36), B+2 10.61 (1.68), B+4 15.55 (1.49),
B+6 8.58 (1.36), B+8 5.81 (1.36), Ph 10 2.33 (0.97), Ph 30 0.28 (-).
Colour index (SD): B -10.1 (1.5), B+2 2.2 (1.1), B+4 9.3 (2.0), B+8 29.6 (2.0), Ph 10 41.5 (2.9),
Ph 20 43.7 (1.5); AC "ND" at Ph 60 and Ph 150 (fruit had deteriorated; "deterioration of AC fruits
began ~40 days after harvesting").

## 1. Plant material

- 'Ailsa Craig' used as a short shelf-life comparator; seed source **not stated**. Plain cultivar, not
  a transgenic, empty-vector or near-isogenic line as far as the paper says.
- "LUC and AC were also grown in a controlled environment at 25 C with a daily light of 16 hours"
  (the LUC omics material itself came from open-field plants on Vesuvius). Nutrition, pot size,
  number of plants, truss position: not stated. Flower tagging: not stated.

## 2. Harvest

- "Fruit samples were harvested at the different ripening stages according to Shinozaki et al."
  (2018 tomato fruit atlas staging, which uses days after breaker). So MG ... B+8 are **separate on-vine
  harvests** (destructive; different fruit per stage). Breaker DPA not given.
- "Ph 10/Ph 30" = 10/30 days post-harvest. For LUC, fruit were harvested red ripe = B+8 (RD0) and kept
  in a non-refrigerated warehouse; the harvest stage and storage place/temperature of the **AC** Ph
  fruit are not stated. If AC was also harvested at B+8, Ph 10 ~ B+18 and Ph 30 ~ B+38 (assumption;
  Time left blank in the CSV).
- 5 fruits per stage for ethylene and for colour. Fruit mass not stated (LUC < 20 g; AC mass absent).

## 3. Handling

- No washing, infiltration, 1-MCP, ethylene or chilling treatments mentioned for AC. Ph fruit were
  detached and stored for 10/30 d at an unknown (probably ambient) temperature; weight loss of AC
  reached ~17 % at 30 d (Fig 2b), i.e. substantial water loss.

## 4. Ethylene assay

- "Each fruit was placed in a sealed gas-tight 100-mL jar for 17 hours"; 1 mL headspace, GC-FID
  (PerkinElmer Clarus 580, TG-IBOND alumina column), procedure after Nguyen et al. with minor
  modifications. Static accumulation, **17 h** (very long), temperature **not stated**.
- Destructive per stage (fruit harvested at each stage); not repeated measures.
- Units on the axis: "Ethylene (nL g-1 h-1)" -> x1 to uL kg-1 h-1.

## 5. Colour / other ripening metrics

- Colour: Minolta CR-400, CIELAB L*, a*, b* at four positions per fruit; colour index
  CI = 2000 a* / [L* (a*2 + b*2)^0.5] (Lopez Camelo & Gomez 2004). Only CI is plotted; a*, b* and hue
  are not reported, so hue angle cannot be derived. CI stages B, B+2, B+4, B+8, Ph 10, Ph 20 (no MG,
  B+6, Ph 30); not stated to be the same 5 fruits as the ethylene assay. Attached in the CSV at the
  matching stages ("same experiment, same stage").
- Also: weight loss (Fig 2b), firmness (Fig 2c), RT-qPCR at MG, B, B+4, B+8 (Fig 6). AC RNA-seq data in
  Figs 4-5 come from the public FruitENCODE / atlas data, not this planting.

## 6. Statistics

- "Values represent the mean +/- sd (n >= 5)"; Student's t test LUC vs AC. Points joined by straight
  lines; no smoothing or outlier handling described.

## 7. Issues

| Issue | Severity |
|---|---|
| 17 h sealed incubation in a 100 mL jar: headspace ethylene and CO2 accumulate for most of a day, which can stimulate (autocatalysis) or suppress production; absolute levels may be inflated relative to 1-2 h assays. | Moderate |
| On-vine stage series (separate harvests), not a detached time course; days are days after breaker. | Moderate |
| Ph 10 / Ph 30: AC harvest stage and storage conditions not stated; ~17 % weight loss by 30 d. | Moderate (for Ph points) |
| Assay temperature not stated; plants at a constant 25 C (unusually well controlled growth temperature, which is helpful). | Minor |
| Low-resolution raster (683 x 385 px); tiny markers merge with the line. Tolerance +/-0.26. | Minor |
| Colour index only (no a*/b*/hue); CI fruit not stated to be the ethylene fruit. | Minor (for colour use) |
| Seed source, fruit mass, plant number not reported. | Minor |

## 8. Applicability verdict

- **(a) Ethylene kinetics calibration**: **Support** - clean single-peak climacteric shape (B+4 peak
  15.6, then decline to ~0.3 at Ph 30) on fruit ripened on the plant at a constant 25 C, the user's own
  temperature, but on-vine harvests and a 17 h accumulation assay. Use as a shape / peak-timing check
  aligned at breaker, not for absolute calibration.
- **(b) Colour module**: weak support only - colour index by stage (B to Ph 20), monotonic from -10 to
  ~44; would need a CI-to-hue mapping (not possible without a*/b*).
- **(c) Test only**: yes, as an external qualitative check (independent lab: Naples/Portici).

## 9. Download log

All by curl.exe; saved only in `source_figures/CIG22/`.

| URL | File | Size (bytes) | Result |
|---|---|---|---|
| https://cdn.ncbi.nlm.nih.gov/pmc/blobs/deff/8801724/5b8748d9f9b3/uhab042f2.jpg | uhab042f2.jpg | 38,763 | 200; 683 x 385 px; sha256 bb031998a0b0f1d09f0c342d0157191abdf52a49a45592c11f4223e08e054a65 |
| https://pmc.ncbi.nlm.nih.gov/articles/PMC8801724/ | (scratch only) | 226,549 | 200; full text read for Methods/legends |

Failed (nothing kept): `pmc.ncbi.nlm.nih.gov/articles/PMC8801724/pdf/uhab042.pdf` and
`/articles/instance/8801724/bin/web_material_uhab042.zip` -> 1,816-byte "Preparing to download"
proof-of-work page (bot check; not bypassed; files deleted); `doi.org/10.1093/hr/uhab042` ->
academic.oup.com 403 Cloudflare "Just a moment" (stopped). NCBI efetch returned only the front matter
("publisher does not allow downloading of the full text in XML form"); PMC OA S3 bucket has no copy
(404). The supplement could therefore not be opened; the main text describes Figs S1-S11 as omics/GO
figures only (no ethylene).
