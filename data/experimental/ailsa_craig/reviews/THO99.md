# THO99 - Thompson et al. (1999), Plant Physiol 120:383-390

Thompson AJ, Tor M, Barry CS, Vrebalov J, Orfila C, Jarvis MC, Giovannoni JJ, Grierson D, Seymour GB.
*Molecular and genetic characterization of a novel pleiotropic tomato-ripening mutant.* Plant Physiol
120(2):383-390 (1999). doi:10.1104/pp.120.2.383, PMC59276 (free full text on PMC; not in the PMC OA
subset).

Extracted: the 'Ailsa Craig' open bars of Fig 3. Cnr (black bars) is a mutant in a cv Liberto
background and was not extracted.

| Dataset ID | Source | Stages (time) | n | Peak (nl g-1 h-1 = uL kg-1 h-1) |
|---|---|---|---|---|
| THO99-F3-AC | Fig 3 | MG (35 DPA, time blank), B (0), B+3 (3), B+7 (7) - 4 rows | 1 pooled jar of 3 fruit; 3 GC injections; no error bars | 33.34 at B+3 |

Files: `digitised/THO99.csv` (4 rows), `digitised/THO99_overlay.png`,
`scripts/ailsa_craig/THO99_digitise.py`, source `source_figures/THO99/pp0695582003.jpg`.

## How the numbers were obtained

- Source: the PMC figure JPEG (400 x 337 px, greyscale; scanned-print look). No higher resolution is
  offered on PMC; the 1999 journal PDF was not fetched (the PMC PDF route returns a proof-of-work page
  for other papers in this batch, and the raster would be no better).
- Y calibration: 6 inward tick marks (5 ... 30, right of the frame line at x = 64) plus the x-axis line
  (rows 273-275 = 0): v = -0.12902 py + 35.422 (7.75 px/unit). Max residual 0.16 units (~1.2 px; tick
  spacing on the scanned figure varies 37.5-40.5 px), so tolerance is at least 0.16.
- Bars: bar top = first row where a dark run covers >= 80 % of the open bar's inner width (skips the
  legend text); value = darkness-weighted centre of the 1-2 px top outline. Pass A (left third of the bar)
  and pass B (right third) agree within 0.02. Tolerance = 0.16 (calibration-limited) for all bars.
- Text check: no numbers in the text; the earlier audit's visual reading (0.6, 2.3, 33, 14) agrees.

Extracted (uL kg-1 h-1): MG 0.57, B 2.29, B+3 33.34, B+7 13.82.

## 1. Plant material

- "Tomato (Lycopersicon esculentum Mill. cvs Ailsa Craig and Liberto) fruit and the mutant line Cnr
  derived from cv Liberto". AC is the plain cultivar (seed source not stated; the paper's mutant seed
  came from TGRC and the GCRI collection at HRI Wellesbourne). Not transgenic, not a NIL.
- "Heated greenhouse using standard cultural practices with regular additions of N,P,K fertilizer and
  supplementary lighting when required. Plants were grown to three trusses." Temperatures, season and
  location (HRI Wellesbourne presumably) not stated. Tagging implied by DPA (MG = 35 DPA).

## 2. Harvest

- Harvested at MG (35 DPA), breaker, breaker + 3 d and breaker + 7 d (on-vine ripening; different fruit
  for each stage). Cnr harvested at 35, 49, 52, 56 DPA as age equivalents (so AC breaker is ~49 DPA by
  implication - not stated directly for AC).
- 3 fruit per stage for ethylene; mass not given.

## 3. Handling

- None reported (no washing, infiltration, 1-MCP or ethylene for the Fig 3 fruit). The ethylene
  exposure in Fig 1C (100 uL L-1 for 4 d at 19 C) is a separate experiment.

## 4. Ethylene assay

- "three fruit from each stage were placed in a gas-tight 1-L glass jar at 20 C for 1 h, after which time
  a 1-mL sample of headspace was analyzed by GC (Ward et al., 1978). Each injection was repeated three
  times." One pooled jar per stage; destructive (single measurement per fruit set). Assay 20 C.
- Units "Ethylene nl/g/h" -> x1.

## 5. Colour / other metrics

- Fig 1A photos of AC fruit at the four stages (not analysed; "Representative only"). Total carotenoids
  (Fig 4: MG, B, B+7 pericarp, n = 3, SE) on separate fruit; no colorimeter data.

## 6. Statistics

- Legend: "Values shown are the means of three injections on the GC" - technical replicates of one jar
  only; no biological variance and no error bars.

## 7. Issues

| Issue | Severity |
|---|---|
| One pooled jar per stage (3 fruit): no biological replication; any single-fruit outlier dominates. | Severe (for weighting) |
| B+3 = 33 uL kg-1 h-1, 2-5x the B+3/B+4 peaks of other AC sources (6-16); cause unknown (pooling, jar headspace, greenhouse season). | Moderate |
| On-vine stage harvests; MG has no day mapping; 4 points only. | Moderate |
| Greenhouse temperatures not stated; assay 20 C (stated). | Minor |
| Low-resolution scanned figure; calibration residual 0.16 units. | Minor |

## 8. Applicability verdict

- **(a) Ethylene kinetics**: **Support** only as a qualitative peak-timing check (peak at or before B+3,
  ~40 % of peak by B+7). Do not use the absolute B+3 level for calibration.
- **(b) Colour module**: no.
- **(c) Test only**: weak qualitative check (Grierson/Seymour, UK - same Grierson network as several
  CAU papers, different lab and decade).

## 9. Download log

| URL | File | Size (bytes) | Result |
|---|---|---|---|
| https://cdn.ncbi.nlm.nih.gov/pmc/blobs/58b2/59276/f8ff90dbe87e/pp0695582003.jpg | pp0695582003.jpg | 14,374 | saved earlier this session; md5 f8ff90dbe87e2b604c60d9248ca6cd04 (matches the CDN blob id), sha256 a372cbc98c78883b139a8503fd8dbb2b51d6841fbdd9240da1fed4b170bc2a04 |
| https://pmc.ncbi.nlm.nih.gov/articles/PMC59276/ | (scratch only) | 167,234 | 200; full text read (efetch returns front matter only: publisher does not allow XML) |

No supplementary material exists for this 1999 article. Other figures (1: photos; 2: chromosome 2 linkage
map; 4: carotenoids; 5: cell separation; 6: RNA gel blots; Table: tissue strength) contain no AC
ethylene rates.
