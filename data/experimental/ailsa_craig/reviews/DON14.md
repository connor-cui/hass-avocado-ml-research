# DON14 - Dong T et al. (2014), PLoS ONE 9(4):e95559

Dong T, Chen G, Tian S, Xie Q, Yin W, Zhang Y, Hu Z. *A non-climacteric fruit gene CaMADS-RIN regulates
fruit ripening and ethylene biosynthesis in climacteric fruit.* doi:10.1371/journal.pone.0095559,
PMC3994064 (CC BY).

| Dataset ID | Source | Points | n, error | Peak (nl g-1 h-1 = uL kg-1 h-1) |
|---|---|---|---|---|
| DON14-F6A-WT | Fig 6a, black "WT" bars | B, B+4, B+7 (3) | >= 3 fruit, SE | 9.88 +/- 2.46 at B+4 |

Values: B 3.29 +/- 0.90, B+4 9.88 +/- 2.46, B+7 5.20 +/- 1.92 (tolerance +/-0.06 = 1 px).

- **Plant material**: WT "AC++ (cv. Ailsa Craig)" plus rin; transgenics are CaMADS-RIN over-expressors in rin,
  so the WT is a plain AC control, not an empty-vector line. Greenhouse 25/18 C, 16 h light, 80% RH,
  250 umol m-2 s-1. T0 and T1 plants used (WT generation not specified). Flowers tagged at anthesis;
  WT anthesis-to-breaker 38.0 +/- 0.5 d (Table 1).
- **Harvest**: on-vine ripening; separate fruit picked at B, B+4, B+7 (destructive). Fruit mass not given.
- **Handling**: picked fruit held 3 h in open 100 mL jars to let wound ethylene dissipate.
- **Assay**: jars sealed **24 h at "room temperature"** (value not given), 1 mL headspace, HP 5890 GC-FID,
  normalised to fruit weight.
- **Colour**: total carotenoids at the same stages (Fig 2c), no instrumental colour/hue.
- **Statistics**: means of >= 3 fruit, SE; bar chart.
- **Issues**
  - Suspected duplicate control: Dong et al. 2013 (DON13-F5-WT, same first author and lab) shows
    B 3.35 +/- 1.01, peak 9.95 +/- 2.52, B+7 5.28 - within 0.1 of these bars with near-identical SE at B
    and peak; the WT series is probably the same data re-plotted (DON13 labels the peak B+3, here B+4). **Severe** for independence.
  - 24 h sealing in a 100 mL jar: ethylene/CO2 accumulation can alter production. **Moderate**.
  - Assay temperature "room temperature", greenhouse fluctuating 25/18 C; on-vine time axis. **Moderate**.
  - Only 3 stages, n >= 3, large SE. **Moderate**.
- **Applicability**: (a) kinetics calibration: no; (b) colour: no; (c) test only: weak shape check after
  aligning at breaker - **Support**, and never pooled with DON13.
- **Digitising**: `scripts/ailsa_craig/DON14_digitise.py`; y axis from 7 major ticks (16.70 px/unit, max
  residual 0.013); bar tops and SE caps found by pixel search in the bar centre column; overlay
  `digitised/DON14_overlay.png` checked (all three bars and caps match).
- **Download log**: https://cdn.ncbi.nlm.nih.gov/pmc/blobs/7493/3994064/5e7af418758c/pone.0095559.g006.jpg
  -> `source_figures/DON14/pone.0095559.g006.jpg`, 74,864 bytes, 748 x 810 px, HTTP 200.
  Methods read from the PMC article page (fetched by curl before PMC began returning a reCAPTCHA page
  to the batch; no challenge was bypassed).
