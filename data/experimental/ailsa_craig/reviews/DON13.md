# DON13 - Dong et al. (2013), Plant Physiology 163:1026-1036

Dong T, Hu Z, Deng L, Wang Y, Zhu M, Zhang J, Chen G (2013). *A tomato MADS-box transcription
factor, SlMADS1, acts as a negative regulator of fruit ripening.* Plant Physiol 163:1026.
doi:10.1104/pp.113.224436, PMC3793022 (free access, not in the PMC OA subset). Lab: Chen Guoping /
Hu Zongli, Chongqing University (cluster A: also XIE14, GUO17, ZHA18, HU23).

Extracted: WT (AC++) ethylene, Fig 5 (filled squares). Supplemental Figs S1 (seedling SlMADS1
expression) and S2 (MADS-box gene expression) and Table S1 contain no ethylene series.

| Dataset ID | Stage | Days after breaker | Ethylene (nl g-1 h-1 = uL kg-1 h-1) | SE (arm used) | Tol |
|---|---|---|---|---|---|
| DON13-F5-WT | B | 0 | 3.35 | 1.01 (lower) | 0.15 |
| | B+3 | 3 | **9.95** | 2.52 (both) | 0.15 |
| | B+7 | 7 | 5.28 | 4.05 (lower) | 0.15 |
| | B+14 | 14 | 1.93 | 1.10 (lower) | 0.15 |

Files: `digitised/DON13.csv` (4 rows), `digitised/DON13_overlay.png`, `scripts/ailsa_craig/DON13_digitise.py`.

## How the numbers were obtained

- Source: PMC CDN JPEG of Fig 5 (757 x 533 px). The PMC PDF is behind a proof-of-work "Preparing to
  download" page and OUP is behind Cloudflare, so no higher-resolution or vector copy was used.
- Y axis linear, 9 inward ticks 0-40 by 5 found automatically (9.84 px per unit; max tick residual
  0.04). X axis categorical (4 inward ticks = category centres); CSV uses true days 0/3/7/14.
- WT squares (10 px) located by dark-run extent (pass A) and darkness-weighted centroid (pass B);
  A-B <= 0.02 units, so tolerance = 1.5 px floor = 0.15.
- All series share the same x position, so error bars overlap. Lower WT whiskers are clean at
  every stage (WT is the lowest series); both arms are clean only at B+3 (24.8 / 25.0 px, symmetric).
- Text check: "RNAi fruits produced approximately 2- to 4-fold more ethylene than the wild type";
  RNAi peaks at B+3 are 24-36 vs WT 9.95 (2.5-3.6x). Consistent.

## 1. Plant material

- "Solanum lycopersicum 'Ailsa Craig' AC++, a near-isogenic tomato line, as the wild type" - the
  lab's transformation background, not a transgenic/empty-vector line. Seed source not stated.
- Greenhouse: 16 h/8 h, 25/18 C day/night, 80% RH, 250 umol m-2 s-1; watered daily.
- Stages by DPA and colour: MG = 35 DPA, B = 38 DPA (Table I gives WT anthesis-to-breaker).

## 2. Harvest

- Fruit at B, B+3, B+7, B+14 "were harvested" - on-vine ripening, a different fruit per stage.
- Fruit mass, plant number, truss position: not stated. n: "at least three individual fruits".

## 3. Handling

- Picked fruit stood in open 100 mL jars 3 h "to minimize the effect of wound ethylene".
  No other treatment.

## 4. Ethylene assay

- Sealed and "incubated at room temperate for 24 h", 1 mL headspace, HP 5890 GC-FID, ethylene
  standards, normalised to fruit weight. Assay temperature not given. Fig 5 legend says
  "air-tight vials" while Methods say jars (minor inconsistency). Destructive, one measurement per fruit.

## 5. Colour / other metrics

- Photos (Fig 2B) and total carotenoids by A450 at 38/42 DPA on other fruit. No hue/a*.

## 6. Statistics

- Means of >= 3 fruits +/- SE. Points joined by straight lines; no smoothing.

## 7. Issues

| Issue | Severity |
|---|---|
| On-vine stage series: attached fruit in a 25/18 C greenhouse, not detached at constant T | Moderate (for this model) |
| 24 h sealed incubation in a 100 mL jar: ethylene (and CO2) accumulate around the fruit, which can feed back on production; absolute rates not comparable with 1-3 h assays | Moderate |
| Room temperature of assay not stated | Moderate |
| Only 4 unequally spaced stages; true peak day anywhere between B+1 and B+7 | Moderate |
| Low-resolution JPEG only; error bars overlap other series (SE from lower arm at 3 stages) | Minor |
| AC++ background (near-isogenic line) | Minor |

## 8. Applicability

- (a) Ethylene kinetics: **Support** only - normalised shape check aligned at breaker (peak near B+3,
  B+14 ~ 0.2 x peak). Do not use absolute levels with 24 h jar data.
- (b) Colour module: No.
- (c) Test only: weak qualitative check; same lab cluster as XIE14/GUO17/ZHA18 - do not count as
  independent of them.

## 9. Download log

| URL | File | Size (bytes) | Result |
|---|---|---|---|
| https://cdn.ncbi.nlm.nih.gov/pmc/blobs/c968/3793022/8e6a02e527da/pp_224436_f5.jpg | source_figures/DON13/pp_224436_f5.jpg | 74,185 | 200; sha256 1ba4bfd97c55ff07... |
| https://pmc.ncbi.nlm.nih.gov/articles/PMC3793022/ | scratch only (HTML text) | 230,504 | 200; full text read |
| https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id=3793022 | scratch only | 10,989 | 200; front matter only (publisher blocks XML) |
| https://pmc.ncbi.nlm.nih.gov/articles/PMC3793022/pdf/1026.pdf | (deleted) | 1,816 | proof-of-work bot page; stopped, not bypassed |

Not in the PMC OA open-data bucket (manifest 404).
