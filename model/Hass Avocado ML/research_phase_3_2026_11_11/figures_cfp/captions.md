# Figure captions (CFP-paper format)

Plain-black redraws of the five figures in `../figures/final/` (see `../figures/final/CAPTIONS.md`), drawn from the
saved tables in `../results/final/` by `make_figures_cfp.py`. Only the styling differs from the originals.

**Figure 1.** Predicted and Measured Ethylene Efflux in Held-Out Barrels Under Full Measured-Input Replay.

*Note.* Filled circles are the original measured means. The dashed line is the published mechanism (M0), the solid line the capacity refit (M1) and the dotted line with open triangles the guarded capacity correction (M2). Each barrel was excluded when fitting its correction. Lines join predictions at the original assay days and do not show a continuously observed curve; the dotted M2 line often lies exactly over the dashed M0 line because the guard chose the unchanged mechanism. Each panel has its own vertical scale. Storage day counts from barrel assignment. Error bars are not shown because numerical standard errors were unavailable. All five barrels come from one harvest.

**Figure 2.** Equal-Barrel Mean Absolute Error of Seven Frozen Models on the Same Thirty Real Observations.

*Note.* Each bar averages absolute prediction error equally across the five held-out barrels (T02, T03, T05, T06, T08; one harvest); lower is better. Panel (a) uses protocol inputs only; panel (b) permits measured-gas replay. M0 is the published mechanism, M1 refits its production capacity, M2 shrinks that capacity toward M0 with an unchanged fallback, and M3 adds a residual bounded to ±25% of M0. N0 is absolute Ridge prediction, N1 adds global training-only scaling, and N2 separates shape from predicted amplitude (open bars). The bars are point summaries, not confidence intervals from independent harvests, and a lower average alone does not establish reliable transfer (see Figure 3).

**Figure 3.** Error When an Entire Storage Temperature Is Absent From Correction Fitting.

*Note.* At each temperature, every barrel at that temperature was withheld while the correction was fitted; the vertical axis is the mean barrel absolute error (lower is better). Panel (a) is the protocol task and panel (b) the replay task. Connected points are three separate stress tests, not a smooth error-versus-temperature relationship. One barrel contributes at 5 °C and two at 10 and 20 °C. The separate support policy, which returns M0 outside the correction's training-temperature interval, is not plotted. All barrels belong to the same harvest.

**Figure 4.** Effect of an Allowed Early Scale Update on Later Prediction Error.

*Note.* Open bars are protocol-only predictions on the eligible later observations; filled bars update the same model's scale using only the allowed early measurements and then predict those exact later rows. Panel (a) allows the first two days (ten later means from the two warm barrels); panel (b) allows four days (twenty-one later means from all five barrels). Compare bars within a panel only: the two panels have different populations and vertical scales. The update is one scale pulled toward no change and bounded between 0.5 and 2; it does not estimate several internal biological states.

**Figure 5.** Change in Held-Barrel Error From Training-Only Synthetic Copies, Relative to Real-Only Training.

*Note.* Below zero is an improvement. Open bars are eight unchanged (weighted) copies per parent; they have zero height and coincide with the zero line because controlled replication produces the same predictions. Filled bars use eight Gaussian copies per parent with an assumed 5% noise fraction. Original test observations never change and synthetic descendants never enter evaluation. The changes are tiny compared with the errors in Figure 2, and copies do not add independent barrels, temperatures or harvests.
