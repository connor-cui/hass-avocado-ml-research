# WAN21A - Wang W et al. (2021), Horticulture Research 8:83 (SlHY5)

Wang W, Wang P, Li X, Wang Y, Tian S, Qin G. *The transcription factor SlHY5 regulates the ripening of
tomato fruit at both the transcriptional and translational levels.* Hortic Res 8:83 (2021).
doi:10.1038/s41438-021-00523-0, PMC8012583, CC BY 4.0. Corresponding: Guozheng Qin, Institute of Botany,
CAS (Beijing). Same lab and WT seed source as WAN21B (SlDof1).

| Dataset ID | Source | Times | n | Values (nL g-1 h-1 = uL kg-1 h-1) |
|---|---|---|---|---|
| WAN21A-F5C-WT | Fig 5c, WT pink bars | 39 DPA (Br), 42 DPA (Or) | 3 experiments, SD | 2.68 +/- 0.19; 4.97 +/- 0.13 |

Files: `digitised/WAN21A.csv`, `digitised/WAN21A_overlay.png`, `scripts/ailsa_craig/WAN21A_digitise.py`.

## 1. Plant material
- WT AC seed "kindly provided by Dr. James J. Giovonnoni [sic]" (BTI). Slhy5 CRISPR lines in AC.
- Greenhouse, "standard culture conditions" (no temperatures). Flowers tagged at anthesis.

## 2. Harvest
- WT MG/Br/Or/RR at 36/39/42/45 DPA on average; ethylene only at 39 and 42 DPA. On-vine, separate fruit.

## 3. Handling
- None stated.

## 4. Ethylene assay
- Not described in this paper. The same lab's SlDof1 paper (WAN21B) uses 5 fruit sealed 2 h in a jar at
  room temperature, SQ-206 GC-FID; assumed similar, not confirmed.

## 5. Colour / other metrics
- Pigments (carotenoid/chlorophyll) in other figures; no colour time course.

## 6. Statistics
- SD from three independent experiments.

## 7. Issues
- Only 2 points: **Moderate** (minimal series).
- Assay undescribed: **Moderate**.
- Same lab's WAN21B reports ~124 uL kg-1 h-1 at Or (41 dpa) vs 4.97 here at 42 DPA: a ~25x
  disagreement between two 2021 papers on the same seed stock. One of them likely has a unit or
  calculation issue (WAN21B more likely, as 5 is typical of AC): **Severe** for WAN21B, noted here.

## 8. Applicability
- (a) Kinetics: Support (Br -> Or rise only). (b) Colour: no. (c) Level check against other AC data.

## 9. Extraction and QA
- y ticks 6..0 at rows 89.0-403.0 (52.3 px/unit, residual 0.006). Pink-mask bar tops (fill top - 1 px
  outline); SD caps by whisker walk in the whisker column (found 4 px above the bar; it is offset
  ~5 px from the mask centre). Tolerance +/-0.03. Overlay checked.

## Download log
| URL | File | Size |
|---|---|---|
| https://pmc.ncbi.nlm.nih.gov/articles/instance/8012583/bin/41438_2021_523_Fig5_HTML.jpg | 41438_2021_523_Fig5_HTML.jpg | 99,458 B |
| https://media.springernature.com/full/springer-static/image/art%3A10.1038%2Fs41438-021-00523-0/MediaObjects/41438_2021_523_Fig5_HTML.png | 41438_2021_523_Fig5_HTML_full.png (used) | 398,231 B |
