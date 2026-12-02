# WAN17 - Wang W et al. (2017), Genome Biology 18:47

Wang W, Cai J, Wang P, Tian S, Qin G. *Post-transcriptional regulation of fruit ripening and disease
resistance in tomato by the vacuolar protease SlVPE3.* doi:10.1186/s13059-017-1178-2, PMC5341188, CC BY 4.0.

Extracted: Fig 2e, WT Ailsa Craig (navy bars). SlVPE3-RNAi lines not extracted.

| Dataset ID | dpa | Value (nl g-1 h-1 = uL kg-1 h-1) | SD |
|---|---|---|---|
| WAN17-F2E-WT | 38 | 3.88 | 0.22 |
| | 41 | 8.49 | 0.70 |

Files: `digitised/WAN17.csv` (2 rows), `digitised/WAN17_overlay.png`, `scripts/ailsa_craig/WAN17_digitise.py`.

## Extraction
- Springer full-size PNG 2835x2562 (4x the PMC JPEG). Y: 6 ticks 0-10, 48.5 px/unit, residual 0.01.
- Bar top: dark-outline edge (A) vs navy fill (B), 0.02-0.04 apart; tolerance +/-0.04.
- SD from whisker caps (gray < 200, >= 10 px wide).

## 1. Plant material
- cv. Ailsa Craig WT (BTI seed), background of SlVPE3 RNAi lines; growth conditions not restated
  in this paper.

## 2. Harvest
- On-vine at 38 and 41 dpa (Fig 2a shows 35-44 dpa; WT breaker ~38 dpa from photos). Destructive.

## 3. Handling
- Open jars 3 h after picking (wound ethylene).

## 4. Ethylene assay
- Sealed 2 h at room temperature (not given), 1 mL headspace, GC-FID SQ-206; per fruit weight.
  Three replicates x five fruit.

## 5. Colour
- Photos (Fig 2a), lycopene (Fig 2d) on the same stages; no hue.

## 6. Statistics
- Mean +/- SD.

## 7. Issues
- Only two time points (rising phase) - Moderate.
- Assay temperature unstated - Moderate.
- Same lab as QIN16 (35/38/44 dpa: 0.43/1.64/1.28 uL kg-1 h-1 after nmol conversion) - the two
  papers differ ~5x at 38 dpa; units differ (nl vs nmol), so one of them may carry a unit
  problem. Flag before pooling.

## 8. Applicability
- (a) Kinetics: Support (two points; onset slope only). (b) Colour: no. (c) Test: weak.

## 9. Download log
- https://cdn.ncbi.nlm.nih.gov/pmc/blobs/1bf4/5341188/affdb7009fdf/13059_2017_1178_Fig2_HTML.jpg ->
  `source_figures/WAN17/13059_2017_1178_Fig2_HTML.jpg`, 119,051 bytes (check copy).
- https://media.springernature.com/full/springer-static/image/art%3A10.1186%2Fs13059-017-1178-2/MediaObjects/13059_2017_1178_Fig2_HTML.gif ->
  `source_figures/WAN17/13059_2017_1178_Fig2_HTML_springer.png`, 1,244,038 bytes (PNG content; used).
