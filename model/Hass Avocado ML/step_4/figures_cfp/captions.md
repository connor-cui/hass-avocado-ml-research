# Figure captions (CFP-paper format)

Redrawn from `verified/residuals.csv` by `make_figures_cfp.py`; the originals are `verified/predictions.png`,
`verified/residuals.png` and `verified/t03.png`. Nothing was re-run.

**Figure 1.** Observed and Predicted Ethylene Efflux in the Five Held-Out Barrels Under V0, V1 and V2.

*Note.* Each panel is one held-out barrel, labelled with its storage temperature and nominal inlet ethylene dose; the vertical scale differs by panel. Filled circles are the laboratory means read from Gwanpua et al. (Figure 3). The dashed line is V0 (published rates), the dotted line is V1 (one-rate refit) and the solid line is V2 (V1 plus the Ridge residual correction). Lines join the predictions on the observed days. V1 and V2 overlap in many places, including both 20 °C peaks. Equal-barrel macro mean absolute error was 0.165689 (V0), 0.171208 (V1) and 0.172769 (V2) nmol/kg/s.

**Figure 2.** Prediction Minus Observation by Barrel and Storage Day in the Five Held-Out Barrels.

*Note.* Same panels and line styles as Figure 1. Values above the horizontal zero line mean the model predicts too much ethylene. Errors are in nmol/kg/s. Both 20 °C barrels (panels a and b) show a large miss at the sampled peak. T02's low day-3 reading and T06's high first reading come from single points that are worth checking against the raw assay.

**Figure 3.** Chamber Outlet Ethylene and V2 Prediction Error for Barrel T03 (20 °C, Inlet 10 µL/L).

*Note.* Panel (a) shows the outlet gas read from Gwanpua et al. (Figure 2) at the assay days, in µL/L. Panel (b) shows the V2 error (prediction minus observation) in nmol/kg/s; the horizontal line marks zero. An open ring marks a day when the Ridge correction could act (inside the training feature support). Days 2 to 4 lie outside that support, so V2 equals V1 there; these points account for about 75% of V2's absolute error in this barrel.
