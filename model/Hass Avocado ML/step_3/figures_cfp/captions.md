# Figure captions (CFP-paper format)

Redrawn from `results/v2/comparison/predictions.csv` by `make_figures_cfp.py`; the originals are
`figures/v2/comparison/heldout_barrels.png` and `locked_barrels.png`. Nothing was re-run.

**Figure 1.** Observed and Predicted Ethylene Efflux in Five Held-Out Barrels: Whole-Barrel Measured-Input Replay of V0, V1 and V2.

*Note.* Each panel is one barrel held out of all fitting (leave one barrel out); the vertical scale differs by panel. Filled circles are the observed efflux readings (Gwanpua et al., Figure 3). The dashed line is V0, the published rates; the dotted line is V1, the one-rate (capacity-only) refit from Step 2; the solid line is V2, V1 plus a small Ridge correction to the reported efflux. Lines join predictions on the observed days. V1 and V2 overlap wherever the correction could not act. Equal-barrel macro mean absolute error was 0.1657 (V0), 0.1712 (V1) and 0.1728 (V2) nmol/kg/s, and V2 changed V1 at 16 of 30 points. The base model uses the measured chamber outlet gas during the test window, so this is a replay, not a forecast.

**Figure 2.** Observed and Predicted Ethylene Efflux in the Locked Same-Harvest Barrels T10 and T11, First of Four Stated Start Cases (T10-low_T11-low).

*Note.* Same symbols as Figure 1. Panels show the first of the four stated start cases in file order (the low-low case). The locked barrels use a lower flow and an inlet dose outside the training set, so V2 fell back to V1 at every scored row and the dotted V1 line lies under the solid V2 line. Across the four start cases macro mean absolute error was 0.1563-0.1612 for V0 and 0.1421-0.1457 for V1 and V2 (nmol/kg/s). These barrels come from the same harvest and test the fallback rule, not the learned correction.
