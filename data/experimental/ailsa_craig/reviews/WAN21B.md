# WAN21B - Wang Y et al. (2021), Molecular Horticulture 1:9 (SlDof1)

Wang Y, Wang P, Wang W, Kong L, Tian S, Qin G. *Genome-wide binding analysis of the tomato transcription
factor SlDof1 reveals its regulatory impacts on fruit ripening.* Mol Hortic 1:9 (2021).
doi:10.1186/s43897-021-00011-y, PMC10514982, CC BY 4.0. Corresponding: Guozheng Qin, Institute of Botany,
Chinese Academy of Sciences (Beijing). Same lab and WT seed lot as WAN21A (SlHY5).

| Dataset ID | Source | Times | n | Peak (uL kg-1 h-1, as printed) |
|---|---|---|---|---|
| WAN21B-F2F-WT | Fig 2F, WT dark-red circles | 35, 38, 41, 44 dpa (= MG, Br, Or, RR) | 3 x 5 fruit, SD | 123.6 at 41 dpa |

Files: `digitised/WAN21B.csv`, `digitised/WAN21B_overlay.png`, `scripts/ailsa_craig/WAN21B_digitise.py`.

## 1. Plant material
- WT AC seed "kindly provided by Dr. James J. Giovannoni" (BTI). RNAi lines in AC.
- Controlled glasshouse 25 C, 16 h photoperiod; flowers tagged at anthesis.

## 2. Harvest
- WT fruit at MG, Br, Or, RR = 35, 38, 41, 44 dpa on average; ~100 fruit per line harvested.
  On-vine ripening, separate fruit per stage.

## 3. Handling
- None stated before the assay.

## 4. Ethylene assay
- "Five fruits were sealed in a jar and incubated at room temperature for 2 h"; 1 mL to SQ-206 GC
  (alumina, FID); normalised by fruit weight. 3 replicates x 5 fruit; experiment repeated twice.
  Jar volume not stated.

## 5. Colour / other metrics
- Lycopene on the same harvests (Fig 2E); photos (Fig 2B). No instrument colour.

## 6. Statistics
- Means +/- SD of three replicates. WT drawn as a smooth spline through the means.

## 7. Issues
- Absolute level: peak ~124 uL kg-1 h-1 is ~10x the AC range in other studies (5-15): **Severe** for
  absolute values (possible unit or calculation issue); shape usable.
- Same lab, same seed stock: WAN21A (SlHY5) gives 4.97 uL kg-1 h-1 at Or (42 DPA) vs 123.6 here at Or
  (41 dpa), a ~25x disagreement; this paper is the outlier relative to other AC data.
- On-vine DPA stages, room-temperature assay: **Moderate**.

## 8. Applicability
- (a) Kinetics: Support, shape only (peak at Or/41 dpa, falls ~50% by RR). (b) Colour: lycopene only.
- (c) Not suitable as a quantitative test without confirming units.

## 9. Extraction and QA
- y ticks 140..0 by 20 at rows 1382.5-1785.5 (2.877 px/unit, residual 0.2 units). Markers by colour-mask
  centroid (190-300 px each); SD caps by whisker walk.
- Values: 35.0, 70.3, 123.6, 60.1 (SD 13.1, 6.4, 4.6, 5.8). Tolerance +/-1.0. Overlay checked.

## Download log
| URL | File | Size |
|---|---|---|
| https://pmc.ncbi.nlm.nih.gov/articles/instance/10514982/bin/43897_2021_11_Fig2_HTML.jpg | 43897_2021_11_Fig2_HTML.jpg | 130,757 B |
| https://media.springernature.com/full/springer-static/image/art%3A10.1186%2Fs43897-021-00011-y/MediaObjects/43897_2021_11_Fig2_HTML.png | 43897_2021_11_Fig2_HTML_full.png (used) | 1,306,361 B |
