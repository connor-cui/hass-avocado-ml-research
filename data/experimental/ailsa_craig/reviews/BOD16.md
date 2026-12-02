# BOD16 - Bodanapu R et al. (2016), Frontiers in Plant Science 7:1714

Bodanapu R, Gupta SK, Basha PO, Sakthivel K, Sadhana, Sreelakshmi Y, Sharma R. *Nitric oxide
overproduction in tomato shr mutant shifts metabolic profiles and suppresses fruit growth and
ripening.* doi:10.3389/fpls.2016.01714, PMC5124567, CC BY.

Extracted: Fig 7 panel "Eth", WT Ailsa Craig (dark-red bars). shr (green) not extracted.

| Dataset ID | Stage | Value (nl h-1 g-1 FW = uL kg-1 h-1) | SD |
|---|---|---|---|
| BOD16-F7-WT | MG | 1.07 | 0.30 |
| | BR (day 0) | 22.30 | 1.35 |
| | RR | 11.01 | 1.66 |

Files: `digitised/BOD16.csv` (3 rows), `digitised/BOD16_overlay.png`, `scripts/ailsa_craig/BOD16_digitise.py`.

## Extraction
- JPEG 630x934. Right-hand Eth axis: 7 outward ticks (0-30 by 5), 6.64 px/unit, residual 0.06.
- Red-mask bar tops (pass A first > 50 % red row, pass B 50 % redness crossing): agree within
  0.16; tolerance +/-0.15. SD from black whisker caps.
- Text: "shr fruits ... emitted nearly two-fold higher ethylene than WT" at RR - consistent
  (shr ~20 vs WT 11.0).

## 1. Plant material
- WT = cv. Ailsa Craig, parent of the gamma-irradiated shr mutant; WT seed source not stated.
- Greenhouse, Hyderabad: natural photoperiod, 28 +/- 1 C day, 14-18 C night, 45-70 % RH.

## 2. Harvest
- On-vine MG, BR, RR (destructive); DPA and fruit mass not stated; n = 3.

## 3. Handling
- None stated.

## 4. Ethylene assay
- "Previously described procedure (Kilambi et al., 2013)"; jar/incubation/temperature not given.
  Same lab as KIL17.

## 5. Colour
- Pericarp carotenoids at MG/BR/RR (Supp), no hue.

## 6. Statistics
- Mean +/- SD, n = 3 (Fig 7 legend).

## 7. Issues
- Only three stages; MG and RR have no day mapping - Moderate.
- Peak at BR (22.3) is high for AC (other sets peak ~5-10 at BR+3); with assay unknown, magnitude
  is uncertain - Moderate.
- Warm greenhouse days (28 C) - Minor.

## 8. Applicability
- (a) Kinetics: Support only (stage ordering MG << BR > RR).
- (b) Colour: no. (c) Test: weak qualitative.

## 9. Download log
- https://cdn.ncbi.nlm.nih.gov/pmc/blobs/cf2e/5124567/c21365ccab74/fpls-07-01714-g0007.jpg ->
  `source_figures/BOD16/fpls-07-01714-g0007.jpg`, 128,156 bytes.
