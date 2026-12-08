# Figure captions (CFP-paper format)

Redrawn in plain black from saved results by `make_figures_cfp.py` (AI-written, Claude). Each figure repeats the
quantities and comparisons of the original plot named in brackets; only the styling changed. The older
`figures/verified/` set is superseded by `figures/verified_final/` and is not redrawn.

**Figure 1.** Equal-Barrel Prediction Error of the Four Inner-Selected Approaches, Protocol and Replay Tasks [verified_final/approach_comparison].

*Note.* Bars are mean absolute errors (nmol/kg/s) with equal weight for the five real held-out barrels (T02, T03, T05, T06, T08); lower is better. A predicts the emission rate directly; B predicts a relative curve and its scale separately. "Real" uses only real training rows and "augmented" adds parent-linked synthetic copies. The model family and augmentation for each held-out barrel were chosen inside that fold's training barrels, so the bars assess a selection policy, not one model chosen after inspecting test errors. Panel (b) adds gas readings available by each assay; its dashed line is the published V0 replay reference. The two panels use different information and should be read as separate tasks. Data: `results/verified_final/macro.csv`.

**Figure 2.** Held-Out Barrel Predictions Versus Observations, Protocol Task [verified_final/heldout_protocol].

*Note.* Filled circles are the original measurements. Each line links predictions at those same measured days from a model that excluded that barrel; the dashed line is the V0 mechanistic replay. Squares mark approach A and triangles approach B; small filled markers are real-only training and larger open markers are augmented training. Several real-only and augmented lines overlap because their predictions barely differ; there the filled marker sits inside the open one. Each panel has its own vertical scale, so compare tick values before judging curve heights. The lines do not add interpolated validation targets. Data: `results/verified_final/predictions.csv`.

**Figure 3.** Held-Out Barrel Predictions Versus Observations, Measured-Input Replay Task [verified_final/heldout_replay].

*Note.* Same symbols as Figure 2. Replay adds the gas readings available by each assay; it is not prospective forecasting. Each panel has its own vertical scale. Data: `results/verified_final/predictions.csv`.

**Figure 4.** Observed Window Maximum and Predicted Scale for Each Held-Out Barrel, Real-Only Shape Ridge [verified_final/amplitude_recovery].

*Note.* Filled circles are the largest rate recorded in each barrel's observation window; crosses are the scale predicted for that barrel without using its hidden response curve (B2 shape ridge, quadratic Ridge, real only). The warm-barrel scales are underestimated and the T08 scale is much too high. The observed maxima are shown only after prediction for this comparison and were never used to normalize a held-out barrel. A maximum in a cool observation window does not establish the full biological peak. Data: `results/verified_final/diagnostics.csv`.

**Figure 5.** Controlled Real-Only Refinements of Absolute and Shape Models [refinements/controlled_refinements].

*Note.* Bars are equal-barrel mean absolute errors (nmol/kg/s) on the same 30 real observations in five held-out barrels; shorter is better. The three "Absolute" bars keep ethylene in its original units and change only how time enters Ridge regression. The three "Shape" bars separate shape from amplitude; the last changes the training weights so small curves no longer gain extra influence from division by small scales. All settings are chosen using inner training barrels; no bar uses a hidden test maximum. These are exploratory comparisons on the same previously examined harvest. Data: `results/time_refinement/`, `results/amplitude_refinement/` and `results/loss_refinement/` (`macro.csv`).

**Figure 6.** Capacity Refinement of the Mechanism on Each Held-Out Barrel [refinements/capacity_holdouts].

*Note.* Filled circles are the original measurements. The dashed line uses the published eight-state model with causal gas input. The solid line with open squares keeps those equations and changes only ethylene-production capacity, fitted using the other barrels. The dotted line with filled triangles adds Ridge learning and simulated training values around that training-fitted capacity. All three use only chamber gas readings available by each assay. Each panel has its own vertical scale; lines connect predictions at the original assay days. The capacity-only mechanism has the lowest overall absolute error, but T03 becomes worse. The published fixed terms come from the same study, so these curves do not show independent harvest validation. Data: `results/capacity_verified/predictions.csv`.

**Figure 7.** Where the Capacity Gain Holds and Fails: Single-Barrel and Whole-Temperature Holdouts [refinements/capacity_tradeoffs].

*Note.* Panel (a): change in mean absolute error (nmol/kg/s) from the causal V0 mechanism to the training-only capacity mechanism, one held-out barrel at a time; black bars (below zero) are improvements and the hatched bar (T03) is a worsening. Panel (b): equal-barrel mean absolute error when both barrels at one temperature are absent from fitting (one barrel at 5 °C); hatched bars are causal V0 and black bars are training-only capacity. Capacity fitting helps at 5 and 10 °C but worsens the 20 °C holdout (0.336989 to 0.355627). The overall one-barrel error falls from 0.169642 to 0.160794 nmol/kg/s, but root mean squared error rises from 0.209199 to 0.215233. Data: `results/capacity_verified/per_barrel.csv`, `results/final_diagnostics/capacity_temperature_scores.csv`.

**Figure 8.** Equal-Barrel Error Under Five Prespecified Gaussian Noise Seeds [stability/seed_sensitivity].

*Note.* Each line repeats one fixed modeling approach with five prespecified Gaussian draws, keeping the original real test observations unchanged. Near-horizontal lines show that the changes from another draw are small; the larger vertical gaps between approaches reflect their different physical errors. The C mechanistic-feature model is a replay model and appears only in panel (b). This is a sensitivity check on the generator's random seed, not a confidence interval or a measurement of biological variation. No seed was selected by its outer test score. Data: `results/stability/scores.csv`.

**Figure 9.** Separate Eaks (1983) Condition-Curve Holdouts in Native Units [eaks_separate/condition_holdouts].

*Note.* Each panel label gives the cold history before observation at 20 °C. Filled circles are pooled source means in µL/kg/h; model fitting excludes the entire displayed condition curve. Line and marker symbols are as in Figure 2. Panel scales differ, and some low-rate conditions represent chilling responses. These are seven condition curves from pooled seasonal means, not seven independent harvests, and they are not combined with the Gwanpua scores. Data: `results/eaks_separate/predictions.csv`.
