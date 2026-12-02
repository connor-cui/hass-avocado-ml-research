# MCQ20 - McQuinn et al. (2020), Plant Biotechnology Journal 18:2210

McQuinn RP, Gapper NE, Gray AG, Zhong S, Tohge T, Fei Z, Fernie AR, Giovannoni JJ. *Manipulation of ZDS in
tomato exposes carotenoid- and ABA-specific effects on fruit development and ripening.* Plant Biotechnol J
18:2210 (2020). doi:10.1111/pbi.13377, PMC7589306, CC BY 4.0. Giovannoni lab (BTI/Cornell).

| Dataset ID | Source | Stages | n | Values (nL g-1 h-1) |
|---|---|---|---|---|
| MCQ20-F7A-WT | Fig 7a, AC++ black bars | Br (0), 3DPB, 7DPB | n >= 3 | 2.23, 7.82, 4.23 |
| MCQ20-F7B-WT | Fig 7b, AC++ grey bars | 3DPB, 5DPB | n > 5 | 7.42, 7.09 |

Files: `digitised/MCQ20.csv` (5 rows), `digitised/MCQ20_overlay.png`, `scripts/ailsa_craig/MCQ20_digitise.py`.

## 1. Plant material
- WT "Solanum lycopersicum cv Ailsa Craig, LA2838A" from TGRC (UC Davis); labelled AC++ in figures.
  ZDS-RNAi (T1 heterozygotes) and AtZDS.OE lines in AC.
- Greenhouses, Guterman complex, Cornell (Ithaca): low light 12 h/12 h under shade cloth for the
  first month, then long days (16 h/8 h). Temperatures not given.

## 2. Harvest
- On-vine ripening; fruit picked at breaker, 3, 5 or 7 days post breaker (DPB). 7a and 7b are separate
  experiments (different transgenic sets).

## 3. Handling
- None stated before the assay.

## 4. Ethylene assay
- Each fruit sealed in an airtight jar 3 h at 22 C, 1 mL headspace, Agilent 6850 GC-FID, normalised to
  fruit mass. Destructive per stage.

## 5. Colour / other metrics
- Carotenoids (Tables 1-2, Fig 4) at 7DPB, ABA; no colour index.

## 6. Statistics
- Legend: n >= 3 (7a), n > 5 (7b). Error-bar type not stated (plain lines without caps).

## 7. Issues
- Legend unit "ng/g/hr" vs axis "nl/g/hr": axis taken (values 2-8 match AC nL g-1 h-1): **Minor**.
- On-vine stages, greenhouse temperature unstated: **Moderate**.
- 7a and 7b AC++ disagree at 3DPB only slightly (7.8 vs 7.4) - consistent.
- Error type unknown: **Minor**.

## 8. Applicability
- (a) Kinetics: Support (Br -> 3DPB peak -> 7DPB decline). (b) Colour: no. (c) Stage-shape test; same
  lab/stock family as Barry 2005 (BAR05) and Chung 2020 (CHU20).

## 9. Extraction and QA
- The PMC `instance/7589306/bin/PBI-18-2210-g003.jpg` URL returned Figure 3 (AtZDS expression), not
  Figure 7; that file was removed and the CDN blob for g003 (verified visually as Figure 7) used.
- Ticks: 7a 18..0 at rows 22.5-373.5 (19.5 px/unit); 7b 12..0 at rows 470.0-915.0 (37.1 px/unit).
- 7a black bars: top read 4 px inside the left edge (error line on the centre); SD = line top - bar top.
  7b: whole error line visible; its midpoint agrees with the bar top within 0.04.
- Tolerance +/-0.10 (7a), +/-0.05 (7b). Overlay checked.

## Download log
| URL | File | Size |
|---|---|---|
| https://pmc.ncbi.nlm.nih.gov/articles/instance/7589306/bin/PBI-18-2210-g003.jpg | (was Figure 3; deleted) | 115,687 B |
| https://cdn.ncbi.nlm.nih.gov/pmc/blobs/cca3/11386879/7e46120746c5/PBI-18-2210-g003.jpg | PBI-18-2210-g003.jpg (Figure 7, used) | 73,463 B |
