# KIL13 - Kilambi HV et al. (2013), Plant Physiol 161:2085-2101

Kilambi HV, Kumar R, Sharma R, Sreelakshmi Y. *Chromoplast-specific carotenoid-associated protein appears to
be important for enhanced accumulation of carotenoids in hp1 tomato fruits.* doi:10.1104/pp.112.212191,
PMC3613478.

| Dataset ID | Source | Points | n, error | Peak (nL g-1 h-1 = uL kg-1 h-1) |
|---|---|---|---|---|
| KIL13-F1D-WT | Fig 1D, light-grey "WT" bars | MG 35, BR 40, RR 49 DPA (3) | > 3, SE | 13.92 +/- 0.80 at BR |

Values: MG 1.60 +/- 0.16, BR 13.92 +/- 0.80, RR 8.64 +/- 0.48 (tolerance +/-0.16 = 1 px).

- **Plant material**: WT cv Ailsa Craig, the progenitor of the TGRC hp1 mutant (paper calls AC "the
  progenitor of the hp1 mutant"). Greenhouse, natural photoperiod, 28 +/- 1 C day / ambient night (India);
  3 randomised blocks x 15 plants per genotype; only trusses 1-2 used; flowers tagged at anthesis.
- **Harvest**: on-vine stages fixed by age: MG 35, BR 40, RR 49 DPA; different fruit per stage.
- **Handling**: none described before the assay (no washing/treatments).
- **Assay**: fruit enclosed in 250 mL air-tight boxes for 4 h after harvest, 1 mL headspace, Shimadzu GC-17A
  (Porapak T). Assay temperature not stated.
- **Colour**: Fig 1A photos (uncalibrated) and RR lycopene/beta-carotene/lutein (Fig 1B, C) - not per-stage colour.
- **Statistics**: n > 3, SE; bar chart.
- **Issues**
  - Stage-by-DPA, on-vine, 3 points; assay temperature unstated; greenhouse at 28 C day (warm). **Moderate**.
  - BR (40 DPA) is already at the peak (13.9) - AC peaks near breaker here, unlike the Br+3/Br+7 peaks of
    other labs; consistent with fixed-DPA sampling rather than colour staging. **Minor/informative**.
  - Panel is ~100 px tall; values +/-0.16. **Minor**.
  - 4 h in a 250 mL box: modest accumulation. **Minor**.
- **Applicability**: (a) kinetics: no; (b) colour: no; (c) test only - **Support**, on-vine DPA time axis
  (MG -> BR = 5 d, BR -> RR = 9 d) gives a rough rise/decline timing at warm greenhouse temperature.
- **Digitising**: `scripts/ailsa_craig/KIL13_digitise.py`; y from top frame (16) and x-axis line (0),
  6.25 px/unit, checked against the "4" tick (row 110 -> 4.00). Overlay `digitised/KIL13_overlay.png`
  checked: red lines sit on the three WT bar tops.
- **Download log**: https://cdn.ncbi.nlm.nih.gov/pmc/blobs/e9b9/3613478/1e13d2b6630a/PP_212191_f1.jpg
  -> `source_figures/KIL13/PP_212191_f1.jpg`, 142,686 bytes, 751 x 613 px, HTTP 200. Methods from the PMC
  article page (curl, slow single requests; no challenge).
