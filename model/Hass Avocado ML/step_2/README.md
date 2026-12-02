# Hass avocado · Step 2 mechanistic replay

**Decision.** Keep V0 as the reference. Keep the one-rate V1 as a candidate for a new harvest test. Defer V2 Ridge. The refit helped on two locked barrels from the same harvest, but it raised error in the main whole-barrel check. One harvest and five primary barrels give little support for a learned correction.

## What ran

V0 uses the eight Hass states and all five published Table 2 parameters. It starts at barrel assignment, with the Table 2 gas seed, ripening fraction, enzyme pools, firmness and hue. Equation 11 sets the rates at each storage temperature in kelvin. Figure 2 or 8A supplies measured outlet gas in mol/m³. Equation 4 maps internal gas to the jar efflux in nmol/kg/s. The run checks all eight states and scores efflux at the original sample days. The paper used a three-outcome fit with treatment-specific starting quality and weights. This run uses Table 2 starting quality averages. The firmness and hue branches leave the efflux unchanged. [Gwanpua et al., Eqs. 1–11, Table 2, and Figs. 2, 3 and 8](https://doi.org/10.1016/j.postharvbio.2017.10.002)

The **local parity check** used 293 K, a fixed outlet of 1 µL/L, and Table 2 rates. With the same solver settings, the largest state difference from the notebook was about 5 × 10⁻¹⁴. The tighter solver changed efflux by at most 0.0000325 nmol/kg/s in that example. The measured-input replays use storage temperatures of 278.15, 283.15 and 293.15 K. They use future measured outlet gas, so the results apply to replay.

## Main comparison

All error values below are **nmol/kg/s**. Macro mean absolute error (MAE) gives each barrel the same weight. Signed bias is prediction minus observation. The primary set contains 30 observed points in five barrels. Each held-out V1 fit excludes the whole test barrel. Both V0 and the fixed terms in V1 draw on the paper’s original calibration. The internal scores are therefore source-informed. The two Figure 8B barrels came from the same harvest and used a different flow and inlet dose.

| Check | V0 macro MAE | V1 macro MAE | What happened |
| --- | ---: | ---: | --- |
| Primary training, five barrels | 0.166 | 0.157 | The refit lowered training error. |
| Leave one barrel out, five barrels | 0.166 | 0.171 | V1 improved four barrels. The larger loss on T03 outweighed those gains. |
| Hold out 10 °C, two barrels | 0.080 | 0.095 | V1 lost ground. |
| Hold out 20 °C, two barrels | 0.327 | 0.347 | V1 lost ground when fit on cooler barrels. |
| Locked T10 and T11, four start-bound pairs | 0.156–0.161 | 0.142–0.146 | V1 gained 0.014–0.016 across matched cases. |

T08 is the only replay-ready 5 °C barrel. It enters the whole-barrel check, with no second barrel for a separate temperature score. On the five held-out barrels, macro root mean square error rose from 0.203 to 0.216 and bias moved from −0.052 to −0.076. The locked gains were larger on T10 than on T11. At T10 both models put their observed-grid peak on day 4, one day later than the day-3 mark. V1 brought the predicted peak down from about 0.84 to 0.75–0.76. The observed peak was 0.54, bracketed by days 2 and 4. The rate and day are still limited by the plotted measurements.

| Primary held-out barrel | V0 MAE | V1 MAE |
| --- | ---: | ---: |
| T02 | 0.433 | 0.419 |
| T03 | 0.221 | 0.282 |
| T05 | 0.061 | 0.056 |
| T06 | 0.099 | 0.089 |
| T08 | 0.014 | 0.010 |

## What the fitted rates tell us

The two-rate fit moved ethylene capacity from 0.490 to 0.438 mol/m³ and the ripening rate at 283 K from 0.350 to 0.364 day⁻¹. Equation 2 gives the capacity its concentration units. The paper prints a time denominator in Table 2. The fit used Huber loss and gave each barrel the same weight. Each fold got its own error scale from its training barrels. I used the median of the barrels’ median absolute V0 residuals, with a floor of 0.001 in the native units. The full primary scale was 0.077. It sets the loss cutoff and does not estimate lab error. The positive rates were fit on log scales from three to five starts, between half and twice their Table 2 values. This local range keeps the test tied to the published model. A fourfold bound check gave the same two-rate optimum to the shown precision. [Gwanpua et al., Eq. 2 and Table 2](https://doi.org/10.1016/j.postharvbio.2017.10.002)

The two-rate solution was inside the bounds. The ratio of the two sensitivity singular values was 4.2. On the profile grid, the rates could move across 0.378–0.534 mol/m³ and 0.321–0.416 day⁻¹ while the loss stayed within 5% of its minimum. These ranges show how much the training loss can change. They do not give confidence intervals. The two-rate held-out MAE was 0.195. Refitting the ripening rate alone gave 0.190. The rule chose capacity alone because it gave the best held-out score among the refits. It set capacity to **0.458 mol/m³** and kept ripening at **0.350 day⁻¹**. Under squared loss or equal row weights, the capacity-only held-out MAE was 0.187 or 0.172.

The eight conditional fits add T01, T04 and T09, for 49 readings across eight barrels. They test each mix of their low and high outlet histories. The fitted capacity ranged from **0.424 to 0.432 mol/m³**. The change from the primary fit was larger than the spread across the eight input cases. On the three conditional barrels held outside the primary fit, V0 MAE ranged from 0.120 to 0.130 and V1 from 0.092 to 0.100. Those are scenario checks within one harvest. The conditional refits also lowered locked MAE by 0.012–0.019 across matched cases. The plot bands show the spread of these scenarios.

## What is still blocked

**T07 is the 5 °C air barrel.** Its Figure 3 response days are 11, 13, 15, 18, 21 and 25. Figure 2 has a partial mark at day zero and partial arcs on days 4, 11 and 15. It lacks a verified start and a full outlet history after day 15. Even the early response days need a sound forcing path from day zero. The local files and a targeted search of public records yielded no timestamped T07 outlet log. Ask the authors for the 2017 harvest’s treatment-7 log from barrel assignment through day 25, with dates or elapsed times, gas units, measurement limits, and the barrel and assay identifiers. An assumed range could support a separate sensitivity test only with a documented bound over the full interval. The current plot is too weak to set that bound. T12 has an outlet curve and no retained response. Neither barrel enters the scores. [Gwanpua et al., Table 1 and Figs. 2 and 3](https://doi.org/10.1016/j.postharvbio.2017.10.002) · [Massey author contact](https://www.massey.ac.nz/massey/expertise/college-staff-lists/college-of-sciences/all-staff/all-staff_home.cfm?stref=700630)

## Three review cycles

1. **Equations and units.** I compared 15 derivative cases with the notebook and checked the fixed-input curve, seed conversion, enzyme pool sums, quality floors and requested sample days. I split the notebook parity check from the measured-input solve so a solver setting could not be mistaken for a change to the equations.
2. **Fit and split.** I checked two rates, each one-rate fit, wider bounds, error weighting and the eight conditional cases. All 121 starts converged. A tighter solver changed development predictions by at most 2.8 × 10⁻⁷ nmol/kg/s across 79 paired solves. I saved the rates, scope and four locked scenarios before scoring Figure 8B. The smaller fit gave the lower internal held-out error among the refits.
3. **Final audit.** A new run matched the saved CSV and JSON files byte for byte. An independent check recomputed the scores for 1,614 development and 720 locked prediction rows, checked the frozen source hashes and ensured that changing the locked responses in memory left the development rows unchanged. Every scored solve returned every required day. I reviewed all four plots. The largest locked solver tolerance change was 9.7 × 10⁻⁸ nmol/kg/s.

## Files and rerun

- [Held-out curves](results/heldout_barrels.png) shows the observations and predictions for each of the five test barrels. Each green curve comes from a fit that left out that barrel.
- [Locked curves](results/locked_same_harvest.png) and [conditional curves](results/conditional_scenarios.png) show the spread from the allowed input cases.
- [Rate profiles](results/rate_profiles.png) shows how the training loss rises when one rate is fixed and the other is refit.
- [Development scores](results/development_macro_metrics.csv), [locked scores](results/locked_macro_metrics.csv) and [fit log](results/fit_attempts.json) hold the full numbers. The barrel metric and prediction tables beside them retain the original observation IDs and scenario labels.
- [Frozen protocol](results/locked_protocol.json), [mechanism checks](results/science_checks.json) and [independent audit](results/independent_audit.txt) record the checks and hashes.

Run from the project root. Pick a fresh run name to preserve the saved evidence.

~~~powershell
$audit = Join-Path $env:USERPROFILE '.codex\.chatgpt-projects\g-p-69ca83933b508191876a75033a876a49\hass_audit_2026-11-08'
$step = '.\model\Hass Avocado ML\step_2'
$env:OPENBLAS_NUM_THREADS = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
.\.venv\Scripts\python.exe (Join-Path $step 'run_step_2.py') develop --audit-dir $audit --run my_check
.\.venv\Scripts\python.exe (Join-Path $step 'run_step_2.py') locked --audit-dir $audit --run my_check
.\.venv\Scripts\python.exe (Join-Path $step 'plot_results.py') --run my_check
.\.venv\Scripts\python.exe (Join-Path $step 'checks\audit_results.py') --audit-dir $audit --run my_check
~~~

