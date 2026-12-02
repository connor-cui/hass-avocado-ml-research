# XIE14 - Xie et al. (2014), Scientific Reports 4:4367

Xie Q, Hu Z, Zhu Z, Dong T, Zhao Z, Cui B, Chen G (2014). *Overexpression of a novel MADS-box gene
SlFYFL delays senescence, fruit ripening and abscission in tomato.* Sci Rep 4:4367.
doi:10.1038/srep04367, PMC3952145 (CC BY-NC-SA). Lab: Chen Guoping / Hu Zongli, Chongqing University.

Extracted: WT ethylene content, Fig 3K (filled squares). Supplementary information (Fig S1 FYFL
expression, S2 break-strength rig photo, S3 sepal photos/length/MC expression, Table 1S primers)
has no ethylene series. Fig 2A/B is leaf ethylene-treatment, not fruit production.

| Dataset ID | Stage | Days after breaker | Ethylene (nl g-1 h-1 = uL kg-1 h-1) | SE | Tol |
|---|---|---|---|---|---|
| XIE14-F3K-WT | B | 0 | 3.16 | 0.29 | 0.03 |
| | B+1 | 1 | 5.46 | 0.30 | 0.03 |
| | B+3 | 3 | **7.16** | 0.30 | 0.03 |
| | B+7 | 7 | 4.18 | 0.40 | 0.03 |
| | B+14 | 14 | 3.36 | 0.29 | 0.03 |

Files: `digitised/XIE14.csv` (5 rows), `digitised/XIE14_overlay.png`, `scripts/ailsa_craig/XIE14_digitise.py`.

## How the numbers were obtained

- Fig 3 is a 2110 x 1194 JPEG embedded in the PMC OA PDF (object 20), 2.7x the web JPEG.
  Bytes read from the PDF and decoded; nothing executed.
- **Y axis starts at 1, not 0.** Outward major ticks 2-8 plus the x-axis line (= 1): 51.62 px per
  unit, max residual 0.01. X axis categorical B, B1, B3, B7, B14 (5 outward ticks) -> days 0/1/3/7/14.
- WT squares (8 px) by dark-run extent (A) and weighted centroid (B): |A-B| <= 0.002 units.
- SE bars are light grey; both caps clean at every stage (arms symmetric within 0.6 px).
- Independent check on the PMC web JPEG (791 x 448, own calibration): differences 0.002-0.023.
  Tolerance = max(1.5 px, web difference) = 0.03.
- Text check: transgenic peak "at day 3 after ripening was initiated ... declined at day 7", "about
  half level of the ethylene as wild type" - WT peak 7.16 at B+3 vs OE 3.6-4.5. Consistent.

## 1. Plant material

- "Solanum lycopersicon Mill. cv. Ailsa Craig (AC), a near-isogenic tomato line" as WT (lab's AC++
  background); seed source not stated. Greenhouse "managed routinely", "standard greenhouse
  conditions" - **temperatures not stated in this paper** (same lab elsewhere: 25/18 C).
- IMG = 20 dpa, MG = 32 dpa; B = first green-to-yellow change.

## 2. Harvest

- "Fruits at B, B + 1, B + 3, B + 7 and B + 14 stages were harvested": on-vine, separate fruit per stage.
- Fruit mass and plant number not stated.

## 3. Handling

- Open 100 mL jars 2 h for wound ethylene. No other treatment.

## 4. Ethylene assay

- Sealed **2 h** at room temperature (not stated), 0.5 mL headspace, Thermo Focus GC-FID,
  normalised to fruit weight. Destructive. Shortest sealing in the Chongqing cluster (others 24 h),
  so these rates are the least affected by accumulation and are ~2-5x lower than GUO17.

## 5. Colour / other metrics

- Total carotenoids (Fig 2G), PSY1/PDS/ZDS expression, photos (Fig 2E); no hue/a*. Storability photos
  (Fig 2K, 14 d and 32 d postharvest) carry no ethylene data.

## 6. Statistics

- "Mean from three replicates with three biological repeats", error bars SE; fruit per replicate
  not stated. Straight lines between points.

## 7. Issues

| Issue | Severity |
|---|---|
| On-vine stage series in a greenhouse, temperature not stated in this paper | Moderate |
| Assay temperature ("room temperature") not stated | Moderate |
| 5 unequally spaced stages; peak resolved to B+1..B+7 window | Moderate |
| Y axis begins at 1 (easy to misread as 0-based) | Minor (handled) |
| AC near-isogenic background | Minor |

## 8. Applicability

- (a) Ethylene kinetics: **Support** - best Chongqing-cluster shape (5 points incl. B+1, short 2 h
  assay, SE small); align at breaker, use normalised shape.
- (b) Colour: No.
- (c) Test: weak qualitative check; same lab cluster as DON13/GUO17/ZHA18/HU23.

## 9. Download log

All by curl from the PMC OA open-data bucket (https://pmc-oa-opendata.s3.amazonaws.com/PMC3952145.1/...).

| File | Size (bytes) | sha256 (first 16) |
|---|---|---|
| source_figures/XIE14/PMC3952145.1.pdf | 1,479,868 | 61d92843c3ef4648 |
| source_figures/XIE14/srep04367-f3.jpg | 182,488 | a0d944ca148e6061 |
| source_figures/XIE14/srep04367-f2.jpg | 229,720 | 4b1a07b2afa12c88 |
| source_figures/XIE14/srep04367-s1.pdf (supplement) | 651,599 | f94468ebc2555f4c |
| PMC3952145.1.json / .xml / .txt | scratch only | manifest and full text |
