# CHU20 - Chung et al. (2020), BMC Plant Biology 20:283

Chung M-Y, Nath UK, Vrebalov J, Gapper N, Lee JM, Lee D-J, Kim CK, Giovannoni J. *Ectopic expression of
miRNA172 in tomato (Solanum lycopersicum) reveals novel function in fruit development through
regulation of an AP2 transcription factor.* BMC Plant Biol 20:283 (2020). doi:10.1186/s12870-020-02489-y,
PMC7304166, CC BY 4.0. Corresponding: C.K. Kim, J. Giovannoni. Plants grown at Cornell (BTI/Giovannoni).

| Dataset ID | Source | Stages | n | Peak (nL g-1 h-1 = uL kg-1 h-1) |
|---|---|---|---|---|
| CHU20-F8-WT | Fig 8, WT navy diamonds | AD20, MG, B (d0), B+3, B+7 (5 rows) | >= 15 fruit (pooled), no error bars | 12.36 at B+3 |

Files: `digitised/CHU20.csv`, `digitised/CHU20_overlay.png`, `scripts/ailsa_craig/CHU20_digitise.py`.

## 1. Plant material
- miR172 OE constructs transformed into "WT tomato cv. Ailsa Craig"; WT control = non-transgenic AC
  ("transgenic and control plants"). Seed source not stated (Giovannoni lab stock likely).
- Standard greenhouse, Cornell University, Ithaca (heating, cooling, supplemental light, slow-release
  fertiliser). Fruit age counted from the 1-cm fruit stage, not anthesis.

## 2. Harvest
- On-vine stages: D20 (20 d after 1-cm fruit), MG (24 d after 1-cm fruit), B, B3, B7. "Twenty-five
  fruit were harvested from each line at different ripening stages and pooled".

## 3. Handling
- Fruit harvested 3 h before assay and held at room temperature to reduce harvest stress.

## 4. Ethylene assay
- Whole fruit sealed in 250 mL airtight jars 2 h at room temperature; 1 mL headspace; HP 5890 GC-FID.
  Destructive per stage (fruit also used for carotenoids).

## 5. Colour / other metrics
- Carotenoids (trans-lycopene, beta-carotene, Fig 6) by stage on the same pooled fruit; no colour index.

## 6. Statistics
- Legend: "Values represent mean of at least 15 individual fruit"; Methods say 25 fruit pooled.
  No error bars; Tukey letters only.

## 7. Issues
- On-vine stages, greenhouse temperature, room-temperature assay: **Moderate** (Support only).
- n inconsistency (>= 15 vs 25 pooled) and no dispersion: **Minor**.
- MG marker hidden under the transgenic markers; value from the WT line vertex: **Minor** (+/-0.10).
- Possible shared WT stock with other Giovannoni-lab AC series (Barry 2005, Vrebalov 2009, Chen Y
  2024/2025); values differ, so not a reused control: **Minor**.

## 8. Applicability
- (a) Kinetics: Support (B -> B+3 peak -> B+7 shape; peak 12.4). (b) Colour: no. (c) Stage-shape test.

## 9. Extraction and QA
- Excel chart. y ticks 45..0 by 5 at rows 10.0-745.0 (16.33 px/unit, residual 0.02). x: category ticks
  at 98/315/531.5/748/964/1181; points at category centres.
- WT diamonds by navy colour mask (rows with run >= 7 px); MG from the black WT line segments either
  side of the hidden marker (rows 740.50 and 741.11 agree: 0.26).
- Values: AD20 0.27, MG 0.26, B 2.69, B+3 12.36, B+7 5.54. Text: OE "three- to four-fold" higher than
  WT from ripening onset (B: 18.9/2.7, B+3: 41/12.4) - consistent. Overlay checked.

## Download log
| URL | File | Size |
|---|---|---|
| https://pmc.ncbi.nlm.nih.gov/articles/instance/7304166/bin/12870_2020_2489_Fig8_HTML.jpg | 12870_2020_2489_Fig8_HTML.jpg | 54,030 B |
| https://media.springernature.com/full/springer-static/image/art%3A10.1186%2Fs12870-020-02489-y/MediaObjects/12870_2020_2489_Fig8_HTML.png | 12870_2020_2489_Fig8_HTML_full.png (used) | 30,776 B |
