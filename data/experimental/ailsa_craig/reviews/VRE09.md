# VRE09 - Vrebalov et al. (2009), Plant Cell 21:3041-3062

Vrebalov J, Pan IL, Arroyo AJM, McQuinn R, Chung M, Poole M, Rose J, Seymour G, Grandillo S,
Giovannoni J, Irish VF. *Fleshy fruit expansion and ripening are regulated by the tomato SHATTERPROOF
gene TAGL1.* Plant Cell 21(10):3041-3062 (2009). doi:10.1105/tpc.109.066936, PMC2782289 (free
full text on PMC; not in the OA subset).

Extracted: the 'WT' (wild-type Ailsa Craig, dark red bars) series of Fig 6A. rin and TAGL1 RNAi lines
were not extracted.

| Dataset ID | Source | Time | n | Peak (nl g-1 h-1 = uL kg-1 h-1) |
|---|---|---|---|---|
| VRE09-F6A-WT | Fig 6A | 3, 7, 14 days after breaker (labels printed "BB+3/7/14") - 3 rows | SE, >= 6 fruit | 6.18 at Br+3 |

Files: `digitised/VRE09.csv` (3 rows), `digitised/VRE09_overlay.png`,
`scripts/ailsa_craig/VRE09_digitise.py`, source `source_figures/VRE09/tpc2103041f06.jpg`.

## How the numbers were obtained

- Source: PMC/NCBI-CDN JPEG of the whole Fig 6 (558 x 697 px); panel A is only ~200 x 100 px
  (10.4 px per nl/g/h). No larger open copy: the publisher site (academic.oup.com) is behind a
  Cloudflare challenge for this batch and was not tried further; the PMC PDF route returns a
  proof-of-work page.
- Y calibration: 10 faint grey tick marks at x = 35 (0 ... 9; rows 36 ... 129) found automatically:
  v = -0.09609 py + 12.427 (10.41 px/unit, max residual 0.05). Linear.
- Bar tops: pass A = sub-pixel row where the averaged bar "redness" (R - G) crosses half of its interior
  level; pass B = first row where >= 50 % of bar columns are red. |A - B| <= 0.04; tolerance 0.10
  (1 px).
- SE: the light-grey whisker's upper arm above the bar (lower arm runs inside the bar and is
  consistent with symmetry). SE = top cap - bar top.
- Text check: no numbers in the text ("TAGL1 repressed fruit were dramatically reduced in ethylene
  production"). The earlier audit had not viewed this figure.

Extracted (uL kg-1 h-1, SE): Br+3 6.18 (2.41), Br+7 5.86 (2.15), Br+14 4.09 (1.71).

## 1. Plant material

- "All tomato cultivars (Solanum lycopersicum cv Ailsa Craig and Microtom) were kindly provided by the
  Tomato Genetics Resource Center"; TAGL1 RNAi made in AC. The control is described as "wild-type" or
  "control" (Fig 4 legend: "wild-type Ailsa Craig (AC+/+)"), i.e. untransformed AC, not stated to be an
  azygous segregant. rin is "nearly isogenic".
- "Plants were either grown under field conditions in Freeville, NY or in greenhouses under sodium lights
  timed for 16-h days (27 C) and 8-h nights (19 C)" - **which environment supplied the Fig 6A fruit is
  not stated**. Fruit tagged at the 1 cm stage (7-8 DPA); breaker "uniformly at 37 to 38 DPA".

## 2. Harvest

- Not stated for Fig 6A whether fruit were harvested at breaker and held, or picked on-vine at each
  stage. Fig 6B (water loss "over 21 d starting from breaker stage", % of original weight) implies a set
  of fruit detached at breaker and held, possibly the same fruit, but this is not said. Holding
  temperature/RH unstated. Minimum six fruit per sample; fruit mass not given (Fig 6G: WT ~31 g at
  breaker, large SE).

## 3. Handling

- None reported (no 1-MCP, ethylene, chilling, infiltration).

## 4. Ethylene assay

- "Ethylene was measured from fruits by sealing whole fruits in airtight jars for 2 h at 22 C, after which
  a 1-mL sample of the headspace was taken and injected on to a Hewlett-Packard 5890 series II gas
  chromatograph equipped with a flame ionization detector ... normalized for fruit mass." Static, 2 h.
  Repeated measures vs destructive not stated.
- Axis "Ethylene measurements in nl/g/hr" -> x1.

## 5. Colour / other metrics

- No colorimeter data. HPLC carotenoids at Br+7 (Fig 5A, % of control), water loss (Fig 6B), pericarp
  thickness/firmness/fresh weight at breaker (Fig 6D-G), chlorophyll/lutein (Fig 6H). Fig 6C photo at
  30 d after breaker (no matching ethylene point).

## 6. Statistics

- "Standard error is indicated, and a minimum of six fruit per sample were analyzed." Bar chart, no
  smoothing.

## 7. Issues

| Issue | Severity |
|---|---|
| Only 3 time points, starting at Br+3 (no breaker or pre-climacteric value); cannot locate the peak (Br+3 and Br+7 equal within SE). | Moderate |
| Field vs greenhouse origin and detached-vs-on-vine design not stated; holding temperature unknown. | Moderate |
| Very low panel resolution (10 px/unit); large SE (~35-40 % of mean). | Minor |
| x labels read "BB+n" (presumably breaker + n). | Minor |

## 8. Applicability verdict

- **(a) Ethylene kinetics**: **Support** (stage series) - shows a broad plateau Br+3 to Br+7 (~6) with
  ~35 % decline by Br+14; weak shape constraint only.
- **(b) Colour module**: no.
- **(c) Test only**: qualitative check (Giovannoni lab, BTI/Cornell; same lab cluster as CHY24/CHY25 and
  BAR05 - not independent of those).

## 9. Download log

| URL | File | Size (bytes) | Result |
|---|---|---|---|
| https://cdn.ncbi.nlm.nih.gov/pmc/blobs/41d8/2782289/4d039bec519c/tpc2103041f06.jpg | tpc2103041f06.jpg | 127,060 | saved earlier this session; md5 4d039bec519ccd6fbb83955d74f8521d (matches the CDN blob id), sha256 93532d615c906b41cacdf1d784607a3640efec0861222f26e1720c6e53b006ac |
| https://pmc.ncbi.nlm.nih.gov/articles/PMC2782289/ | (scratch only) | 290,921 | 200; full text read (efetch gives front matter only: publisher does not allow XML) |

Supplementary material: the article lists Supplemental Figures 1-4 (TAGL1 genomic hybridization, RNA gel
blot, sepal/petal pigments, overexpression-line expression) and a supplemental table of primers; none
contains ethylene data, so the supplement was not downloaded. No further WT AC ethylene series.
