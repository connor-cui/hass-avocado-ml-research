# YIN18 - Yin W et al. (2018), Frontiers in Plant Science 9:938

Yin W, Yu X, Chen G, Tang B, Wang Y, Liao C, Zhang Y, Hu Z. *Suppression of SlMBP15 inhibits plant
vegetative growth and delays fruit ripening in tomato.* doi:10.3389/fpls.2018.00938, PMC6039764, CC BY.

Extracted: Fig 6A, WT AC++ (filled squares). RNAi02/07/08 not extracted.

| Dataset ID | Stage (days after B) | Value (nl g-1 h-1 = uL kg-1 h-1) | SE |
|---|---|---|---|
| YIN18-F6A-WT | B (0) | 7.03 | 0.81 |
| | B+4 (4) | **15.80** | 0.53 |
| | B+7 (7) | 8.86 | 0.61 |
| | B+14 (14) | 5.41 | 0.73 |

Files: `digitised/YIN18.csv` (4 rows), `digitised/YIN18_overlay.png`, `scripts/ailsa_craig/YIN18_digitise.py`.

## Extraction
- JPEG 679x504; markers only ~4-5 px. Y axis starts at 2 (not 0): 9 outward ticks 2-18,
  12.3 px/unit, residual 0.03.
- WT square identified by shape and by being the top series; at B+14 four markers overlap but the
  square (rows 161-165) is separable. Pass A (square rows on the darkest column) vs pass B
  (opened-blob centroid) differ by 0.08-0.12; tolerance +/-0.08-0.12.
- SE from upper whiskers (faint 4-px caps, gray < 170); +/-1 px = 0.08.

## 1. Plant material
- WT = AC++ (Ailsa Craig near-isogenic line used by the Chongqing group). Greenhouse 16/8 h,
  25/18 C, 80 % RH, 250 umol m-2 s-1.

## 2. Harvest
- On-vine B, B+4, B+7, B+14; destructive; n = 3 biological replicates.

## 3. Handling
- No open-jar rest stated in this paper (DON13 from the same lab used 3 h).

## 4. Ethylene assay
- Airtight jars 24 h at 28 C, 1 mL headspace, HP 5890 II GC-FID. Long sealed accumulation
  (ethylene and CO2 build up) - values are 24-h averages under enclosure.

## 5. Colour
- None quantitative on these fruit (carotenoids elsewhere in the paper).

## 6. Statistics
- Mean +/- SE, three biological replicates.

## 7. Issues
- 24 h sealing at 28 C (assay warmer than growth) - Moderate.
- On-vine stages - Moderate.
- Same lab and design as DON13 (Dong 2013: B 3.35, B+3 9.95, B+7 5.28, B+14 1.93); values differ,
  so not a reused control, but lab effects are shared - flag when splitting by lab.
- Tiny markers - Minor.

## 8. Applicability
- (a) Kinetics: Support (stage shape: peak B+4 ~2.2x B, decline by B+14). (b) Colour: no. (c) Test: weak.

## 9. Download log
- https://cdn.ncbi.nlm.nih.gov/pmc/blobs/f6c8/6039764/cd3b41a48f98/fpls-09-00938-g006.jpg ->
  `source_figures/YIN18/fpls-09-00938-g006.jpg`, 72,448 bytes.
