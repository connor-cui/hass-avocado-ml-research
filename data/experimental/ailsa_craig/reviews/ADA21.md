# ADA21 - Adaskaveg et al. (2021), Frontiers in Plant Science 12:647035

Adaskaveg JA, Silva CJ, Huang P, Blanco-Ulate B. *Single and double mutations in tomato ripening
transcription factors have distinct effects on fruit development and quality traits.* Front Plant Sci
12:647035 (2021). doi:10.3389/fpls.2021.647035, PMC8110730, CC BY 4.0. Blanco-Ulate lab, UC Davis
(same lab as Silva 2023, already covered; different experiment). Data statement: RNA-seq only (GEO GSE163745).

| Dataset ID | Source | Stages | n | Peak (box median, printed units) |
|---|---|---|---|---|
| ADA21-F3C-WT | Fig 3C, WT boxes | MG 37, RR 50, OR 57 dpa (3 rows) | 5-45 jars of 5-7 fruit, box plot | 9.22 at RR |

Files: `digitised/ADA21.csv`, `digitised/ADA21_overlay.png`, `scripts/ailsa_craig/ADA21_digitise.py`.
**Ethylene column left blank** (unit problem, below); medians are in `Original value`.

## 1. Plant material
- "c.v. 'Alisa Craig' [sic] and the isogenic ripening mutants Cnr, nor, and rin". Seed source not stated.
- **Field-grown**, randomized plots, Davis CA, seasons 2016, 2017, 2018 and 2020. Fruit tagged at 10 dpa (7 mm).

## 2. Harvest
- MG 37, T 45, RR 50, OR 57 dpa; ethylene only at MG, RR, OR. Separate fruit per stage.

## 3. Handling
- Assayed on the day of harvest. No treatments.

## 4. Ethylene assay
- 5-7 fruit weighed into a 1 L airtight jar, 3 mL headspace after 60 min, Shimadzu GC-8A.
- Printed unit "nL kg-1 fresh weight h-1" (axis and Methods). Values 1.5-9 would be ~1000x too low for
  tomato in that unit; they match typical AC values if the unit is nL g-1 h-1. Not converted.

## 5. Colour / other metrics
- External L*a*b* (VideometerLab) and firmness per stage, but on different fruit from the jars and
  not tabulated for WT in the supplement (Table S7 has double mutants only).

## 6. Statistics
- Box plots with jittered replicate points, pooled across seasons; legend n = 5-45.

## 7. Issues
- Unit label: **Severe** for absolute values until confirmed (likely nL g-1 h-1).
- Field-grown, pooled over 4 seasons, on-vine stages: **Moderate**.
- Only 3 stages; T not measured: **Moderate**.

## 8. Applicability
- (a) Kinetics: Support only (stage shape MG low -> RR peak -> OR decline).
- (b) Colour: no (WT colour not tabulated). (c) Possible test of RR/OR ratio.

## 9. Extraction and QA
- High-res Frontiers JPEG. y ticks 15/10/5/0 at rows 3138/3346/3555/3762 (41.6 px/unit, residual 0.017).
- Box edges and medians detected as full-width dark lines (tolerance +/-0.05).
- MG 1.55 (IQR 0.92-2.36), RR 9.22 (7.91-12.25), OR 5.64 (5.08-7.60). Overlay checked.
- Supplementary Data Sheet 1 (docx) parsed: Tables S1-S8 contain no WT ethylene numbers. The
  Methods' "Supplementary Table 2" (per-season n) is not in the docx.

## Download log
| URL | File | Size |
|---|---|---|
| https://pmc.ncbi.nlm.nih.gov/articles/instance/8110730/bin/fpls-12-647035-g003.jpg | fpls-12-647035-g003.jpg | 255,358 B |
| https://pmc.ncbi.nlm.nih.gov/articles/instance/8110730/bin/fpls-12-647035-g005.jpg | fpls-12-647035-g005.jpg (no WT; not used) | 201,841 B |
| https://www.frontiersin.org/files/Articles/647035/fpls-12-647035-HTML/image_m/fpls-12-647035-g003.jpg | fpls-12-647035-g003_frontiers.jpg (used) | 1,100,197 B |
| https://www.frontiersin.org/api/v4/articles/647035/file/Data_Sheet_1.docx/647035_supplementary-materials_datasheets_1_docx/1 | Data_Sheet_1.docx | 3,357,228 B |
- The PMC copy of Data_Sheet_1.docx returned a "Preparing to download" JavaScript page (not bypassed).
