# Reading the Phase 3 figures

## Figure 1 — Predicted and measured curves in held-out barrels

![Held-out replay curves](replay_curves.png)

Black dots are original measured means. The orange dashed curve is the published mechanism, teal is the capacity refit, and purple is the guarded capacity correction. Each barrel was excluded when fitting its correction. The horizontal axis counts storage days from barrel assignment; the vertical axis is ethylene efflux in nmol/kg/s. Each panel has its own vertical scale, so compare a prediction with the dots in that panel rather than comparing apparent curve heights between panels.

These are full measured-gas replay predictions: the supplied chamber history drives the mechanism. Lines join predictions at the original assay days and do not show a continuously observed curve. Capacity refitting lowers many cool-temperature predictions but underpredicts warm peaks. Purple often lies exactly over orange because the guard chose the unchanged mechanism. Error bars are not reconstructed from unavailable numerical standard errors.

## Figure 2 — Average error for the same real observations

![Model comparison](model_comparison.png)

Each bar averages absolute prediction error equally across the five barrels. Lower bars indicate less error. The left panel uses only protocol information; the right permits measured-gas replay. Both score the same thirty original means. M0 is the mechanism, M1 refits capacity, M2 guards a shrunken capacity correction, and M3 adds a bounded residual. N0 is absolute Ridge prediction, N1 adds global training-only scaling, and N2 separates shape from predicted amplitude.

M1 has the lowest average absolute error, while N1 matches N0 and N2 performs worse. This graph alone cannot establish reliability: the temperature stress test below reveals deterioration hidden by M1's average improvement. The bars are point summaries, not confidence intervals from independent harvests.

## Figure 3 — Predicting a temperature absent from correction fitting

![Temperature transfer](temperature_transfer.png)

At each horizontal position, every barrel at that temperature was withheld while the correction was fitted. The vertical axis shows mean barrel absolute error; lower is better. The connected points are three separate stress tests, not a smooth biological error-versus-temperature relationship. Only one barrel contributes at 5 °C; two contribute at 10 and 20 °C.

All plotted corrections worsen the warm test relative to the published mechanism. The separate support policy mentioned in the title is not another plotted curve: it returns M0 outside the correction's training-temperature interval. That policy avoids adding extrapolation damage but does not establish improved biological transfer. All barrels still belong to the same harvest.

## Figure 4 — Does an early emission reading help later predictions?

![Early initialization](early_initialization.png)

Gray bars use protocol-only predictions on the eligible later observations. Teal bars update the same model's scale using only the allowed early measurements, then predict those exact later rows. The left panel allows the first two days and contains ten later means from the two warm barrels. The right allows four days and contains twenty-one later means from all five barrels. Read each gray/teal pair within its own panel; the panels have different populations.

One early reading cannot reconstruct several internal biological states, so the update is restricted to a scale that is pulled toward no change and bounded between 0.5 and 2. The mechanistic models generally become worse here. This result motivates better early sampling; it does not show that all possible initialization methods are ineffective.

## Figure 5 — What did synthetic copies actually change?

![Augmentation controls](augmentation_control.png)

The vertical axis is the change in held-barrel absolute error relative to real-only training. Below zero means improvement and above zero means deterioration. Gray denotes unchanged copies; their zero-height bars disappear into the horizontal line because controlled replication produces the same predictions. Teal uses eight Gaussian copies per parent with an assumed 5% noise fraction. Original test observations remain unchanged.

The changes are tiny compared with the errors in Figure 2 and differ between models. N0 improves slightly, N2 worsens, and the guarded residual is unchanged. The small vertical range makes these changes visible; it should not be mistaken for a large improvement. Synthetic copies do not add independent barrels or a new temperature/harvest population.
