# Step 4 · What did Ridge add?

**Keep V0 as the reference.** V2 raised mean absolute error on the five held-out barrels. Its gains at 10 °C were small, and it made the T03 errors worse. Test the model on new harvests with measured starting conditions before adding another correction.

## The five held-out barrels

Each cell under a model gives **mean absolute error / signed bias**, in **nmol/kg/s**. Bias is prediction minus observation. A negative bias means the model tends to predict too low. The macro row gives each barrel the same weight. The zero and intercept controls use the same support rule as V2.

| Barrel | °C | Inlet (µL/L) | Readings | V0 | V1 | Zero | Intercept | V2 | V2 MAE change vs V1 | Highest sampled day, observed → V0/V1/V2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| T02 | 20 | 1 | 6 | .432860 / −.253169 | .419278 / −.276280 | .419278 / −.276280 | .411905 / −.293604 | .424821 / −.287384 | +.005544 | 6 → 6/6/6 |
| T03 | 20 | 10 | 6 | .221350 / −.077974 | .281501 / −.149944 | .281501 / −.149944 | .284914 / −.146531 | .285903 / −.145542 | +.004402 | 4 → 4/4/4 |
| T05 | 10 | 1 | 6 | .060719 / +.060719 | .056156 / +.055744 | .056156 / +.055744 | .056936 / +.056814 | .055921 / +.055921 | −.000235 | Peak not bracketed |
| T06 | 10 | 10 | 5 | .099184 / +.007880 | .089392 / −.003506 | .089392 / −.003506 | .088952 / −.004059 | .087485 / −.005017 | −.001906 | Peak not bracketed |
| T08 | 5 | 1 | 7 | .014330 / +.000941 | .009713 / −.005357 | .009713 / −.005357 | .009713 / −.005357 | .009713 / −.005357 | .000000 | Peak not bracketed |
| Equal-barrel macro | | | 30 | .165689 / −.052321 | .171208 / −.075869 | .171208 / −.075869 | .170484 / −.078547 | .172769 / −.077476 | +.001561 | |

V2 raised macro MAE by **0.007080** over V0, **0.001561** over V1, and **0.002284** over the intercept. It beat V0 on four barrels and lost by 0.064553 on T03. It beat V1 on T05 and T06, lost on T02 and T03, and tied on T08. With any one barrel removed from the *score*, V2 still loses to V1. Removing T03 alone flips V2 versus V0. This is a check on how much each barrel drives the mean. The fits stay fixed.

The highest readings on T02 and T03 have lower readings on both sides. The models and both controls put their highest sampled values on the same days. On T02 the measured high was 1.877 and V2 gave 0.777. On T03 the measured high was 1.254 and V2 gave 0.744. The exact peak can fall between sample days. T05, T06 and T08 have their highest observed values at a window edge. Their peak times cannot be scored from these data. [Barrel metrics](verified/barrel_metrics.csv) · [Macro metrics](verified/macro_metrics.csv) · [Sampled highs](verified/sampled_peaks.csv) · [Barrel influence](verified/barrel_influence.csv)

| Stress test | V0 MAE | V1 MAE | Intercept MAE | V2 MAE | V2 changes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hold out 10 °C | .079952 | .094793 | .095473 | .093988 | 9 of 11 |
| Hold out 20 °C | .327105 | .346778 | .346778 | .346778 | 0 of 12 |
| T10 and T11, four start cases | .156312–.161208 | .142116–.145682 | .142116–.145682 | .142116–.145682 | 0 of 40 |

The 20 °C stress test falls outside the trained temperature range. The low-flow T10 and T11 runs have a new inlet dose too. Their scores reflect V1 fallback in all four cases. The 40 rows repeat ten readings over four start cases. These barrels came from the same harvest and have already been scored. They cannot serve as a fresh test for V3 or V4.

## What the errors show

![Observed and predicted efflux](verified/predictions.png)

Each panel shows one held-out barrel. The dots are the lab means read from the paper. The lines link the predictions on those same days. The vertical scale varies by panel. V1 and V2 overlap in many places, including both warm peaks.

![Errors by barrel and day](verified/residuals.png)

Above zero, the model predicts too high. Both 20 °C barrels show a large miss at the sampled peak. At 10 °C, T05 runs high as the curve rises. T06 starts low and runs high on later days. T08 starts low and then gets close to zero error. T02's low day-3 reading and T06's high first reading are visible in Figure 3. Each is worth checking against the raw assay. One point cannot tell us whether the change came from the fruit or the test. [Gwanpua et al., Fig. 3](https://doi.org/10.1016/j.postharvbio.2017.10.002)

Neither inlet dose gives a fixed sign of error. At 20 °C, both doses give low mean predictions. At 10 °C, the 1 µL/L case gives a high bias and the 10 µL/L case has a small low bias that masks a change of sign. The warm tests have larger absolute errors and larger efflux values. There is one barrel per eligible temperature and dose, so we cannot separate those factors from the barrel effect. The slow cold curves also have longer time windows. The residual table keeps storage day, outlet gas, predicted gas inside the fruit, and predicted ripening stage. These variables move together. The internal gas is linked to the V1 efflux by Eq. 4. The stage comes from the same model solve, so neither is an independent measure of ripeness. [Point-level residuals and states](verified/residuals.csv) · [Gwanpua et al., Eqs. 1–4](https://doi.org/10.1016/j.postharvbio.2017.10.002)

### T03 · Right sampled peak day, too little ethylene

![T03 outlet gas and V2 error](verified/t03.png)

The top panel shows the outlet gas read from Figure 2 at the assay days. It is in µL/L. The bottom panel shows error in nmol/kg/s. An open ring marks a day when the Ridge correction could act.

| Day | Observed | V0 | V1 | V2 | V2 − observed |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | .872 | .442 | .337 | .337 | −.535 |
| 3 | .851 | .752 | .602 | .602 | −.249 |
| 4 | 1.254 | .884 | .744 | .744 | −.510 |
| 6 | .502 | .608 | .572 | .584 | +.082 |
| 7 | .216 | .399 | .393 | .402 | +.186 |
| 8 | .100 | .242 | .248 | .253 | +.153 |

Ridge cannot act on days 2–4. Those points lie outside the training cloud in base efflux and day. They account for about 75% of V2's absolute error in this barrel. Ridge adds 0.005–0.013 on days 6–8, when V1 is high. That raises MAE despite moving the signed mean closer to zero. Outlet gas peaks on day 3 at about 55.6 µL/L. V1's internal gas peaks on day 4 on the assay grid. Its ripening fraction moves from 0.31–0.56 on the early days to 0.79–0.90 on the late days. This suggests a phase or amplitude mismatch worth testing. T02 shows the opposite sign on days 6–8, so the data do not show one shared clock-based correction.

The two graph traces change T03 V2 by at most **0.000683** at any scored day from the central trace. Its MAE stays between 0.285565 and 0.286242. That spread is far smaller than the early misses. With either trace, V2 also loses to V0, V1 and the intercept across the five barrels. This check swaps the plotted outlet values at prediction time and holds all fits fixed. It cannot bound gaps between marks, assay error, or unlogged gas changes. The four low-flow start cases keep V2 on fallback. The earlier T01, T04 and T09 input checks moved the eight-barrel V1 capacity between 0.424 and 0.432 mol/m³. They test a different training scope and give no fresh V2 test. [Trace checks](verified/trace_metrics.csv) · [Input changes by point](verified/input_sensitivity.csv) · [Step 2 scenarios](../step_2/README.md)

## Three checks on the result

1. **Data and equations.** The frozen ledger has 140 unique rows across 24 series. The five primary barrels give 30 Figure 3 readings, and T10 and T11 give ten Figure 8B readings. I checked Figure 3 and 8B against the audit overlays, matched IDs, days since barrel assignment, temperatures, inlet doses and units, and verified the source hashes. I reran the eight-state notebook parity check at 15 derivative cases. The largest state gap with the same solver was 4.97 × 10⁻¹⁴. All 186 V0 and V1 rows matched Step 2. A tighter solve changed primary V1 by at most 2.80 × 10⁻⁷ nmol/kg/s. V0 uses Table 2. The paper fit efflux, firmness and hue with its own weights and initial quality values. This run scores efflux from the published jar map.
2. **Fit and leakage.** I rebuilt 31 base fits and checked 404 residual lineage rows. In each outer fold, V1 and Ridge use only its training barrels. In each inner fold, the inner test barrel also stays out. Each residual uses a base fit that excludes its own barrel. I checked the train-only scale, feature weights, Ridge coefficients with a second least-squares solve, and inner penalty scores. The features were fixed to storage day and scaled V1 efflux. I reversed and shifted each held-out response group by 100 in memory. All five barrel folds and both temperature folds gave the same fitted pipeline and predictions, including support flags. The data on disk stayed fixed. I reproduced 465 predictions, 85 barrel scores and 35 macro scores. Every predicted value was finite and nonnegative. Zero and unsupported predictions equal V1. The largest absolute shift on the log scale was 0.105940, within the 0.223144 cap. The Step 3 unit tests also passed.
3. **Scientific checks.** I checked the highest sampled days, residual signs, the influence of each barrel, both digitized gas traces and all four locked start cases. I varied the initial ripening fraction with the other model terms held fixed. I added a matched comparison under both graph traces and ran the audit again. The nine tables and plots shared by the two runs matched byte for byte. The audit also checked the bytes of all 69 protected files. [Check results](verified/verification.json)

**Scope and design choices.** Step 3 followed the brief's group split and residual fit. It tested 30 ready Figure 3 rows instead of all 55 due to missing or unclear outlet traces. It used the capacity-only V1 from Step 2, fixed two features, and used a train-only hull plus separate temperature, flow and inlet checks. These checks can allow a combination of conditions that did not occur together in training. The full fit used penalty 10, rate scale 0.1305 nmol/kg/s and coefficients `[0.002932, 0.000203, −0.012158]` for the intercept, base efflux and day. The cap applies to the shifted log scale. The planned empirical time–temperature–inlet baseline and pre-issue forecast remain outside the saved V0–V2 comparison. There is no assay-based threshold for a meaningful gain in these scores.

The held-out jar efflux does not enter any fitted feature. The base model still uses measured outlet gas during the test window, and the fruit changes that gas. The audit therefore applies to **measured-input replay**. The published rates and choice of the V1 model family also draw on the same study. An assay error estimate, raw forcing and a test on a new harvest are still missing. These limits matter more than the small Ridge gains. [Step 3 methods](../step_3/README.md) · [Gwanpua et al., §3 and Eq. 14](https://doi.org/10.1016/j.postharvbio.2017.10.002)

## What to test next

| Option | What it would test and what the data show | Effort, fit risk and value |
| --- | --- | --- |
| **V3. Initial maturity** | A change from a start fraction of 0.24 to 0.30 moves T03 V1 MAE from 0.281501 to 0.219113 in a fixed replay. The day-4 high still falls short by about 0.52. Other barrels can move in the opposite direction. | Medium effort. High risk if each start is fit to its whole curve. High value once we can measure the start. |
| **Better rate estimates** | The two-rate fit lost to V0 and one-rate V1 on the held-out barrels. The loss stays close to its best value across a range of rate pairs. | Medium effort. High risk with more free rates in the same harvest. Useful with matched raw data from more harvests. |
| **V4. Small Gaussian process** | A curved residual fit could help if errors recur at the same stage in new barrels. T03 has a sign flip, while T02 has a different pattern on the same days. Ridge also fails to help overall. | Low compute cost. High risk of learning one barrel's curve. Low value with the current data. |
| **Features tied to the fruit** | A measured start trait or a phase estimate could replace day. The current phase and gas come from the replay solve and share information with its output. | Medium effort. High risk if we pick a feature from these held-out errors. Useful after a pre-set check on new data. |
| **More real observations** | Replicate barrels and new harvests separate dose, temperature and fruit effects. Dense early and peak assays test the T02 and T03 misses. | Highest lab effort. Low model-fit risk if harvests stay separate. Highest value for transfer. |
| **Better chamber inputs** | Raw logs can resolve T07 and bound gaps in the graph reads. The two trace reads alone do little to explain T03. Flow and gas logs make a true forecast test possible. | Low effort if logs exist. Medium lab effort for new logs. Low fit risk if bounds come from gas records. High value for replay and forecast design. |

**V3 is worth a planned follow-up.** The published model treats the starting ripening fraction as a trait that may vary by fruit batch. In this audit, a fixed change in that fraction shifts the whole curve. This shows sensitivity and does not estimate a barrel's true start. The first two assays start on days 2–4, after exposure begins, and there is no barrel-specific day-zero maturity measure. A local check of start, capacity and ripening rate has at most two independent directions from two early readings. The full curves have rank three near the fitted point, but that uses future outcomes and does not give a reliable start for a new barrel. If new data support it, use a shared mean and one bounded start fraction per barrel. Shrink the barrel effects toward the mean and test a fixed range for their spread. Use only pre-issue traits or a declared early assay to set a new barrel's start. With neither, average over possible starts. Place it in `Hass Avocado ML/step_5_v3/initial_maturity_v3.py`. [Gwanpua et al., §4.4](https://doi.org/10.1016/j.postharvbio.2017.10.002) · [Hernández et al., harvest traits and Hass softening](https://doi.org/10.1016/j.postharvbio.2020.111457)

**Defer V4.** A one-feature Matérn 5/2 model could learn a smooth curve of errors. With five barrels from one harvest, its length scale and noise level would depend on a few related series. A narrow model band would still leave out the uncertainty from the base fit and new harvests. Require a residual pattern that repeats in new barrels before trying it. Match the feature, cap and support rule in the GP and one-feature Ridge tests. Keep the zero and intercept controls. Define those choices and the score gate before opening a new test harvest. Place it in `Hass Avocado ML/step_6_v4/gp_residual_v4.py` if it earns that test. [Rasmussen and Williams, Chs. 2 and 4](https://gaussianprocess.org/gpml/chapters/)

### Next experiment

Request the timestamped outlet logs, raw jar assays and fruit or barrel IDs, with the T07 day-zero-to-day-25 record as a named gap. Run replicate barrels at 20 °C with 1 and 10 µL/L inlet across independent harvests, then repeat the comparison at a cooler setting. Measure day-zero efflux and maturity traits on matched fruit. Record inlet, outlet, flow, fruit mass and free volume. Sample early and on both sides of the rise and fall. Use a pilot to set a minimum useful MAE change from repeat assay precision. Freeze the score rule and keep a new harvest blind. Compare V0, V1 and a shared-start versus pooled-start model only if the pilot can tie early data to the start. Score measured-input replay apart from an Eq. 14 forecast with only data known when it is issued. No V3 or V4 model was fit in Step 4.

T01, T04 and T09 stay conditional. T07 lacks a full outlet history, and the frozen audit has no T12 response. Eaks's 69 readings keep their own assay map and units. Its row 76 still needs a second trace. Mena-Chacón's six endpoint means serve a separate check. Four endpoint assay temperatures and the meaning of the reported ± still need a source. Synthetic curves and these separate assays stay out of the primary test.

## Reproduce this audit

Run from the project root with a fresh run name. The script reads Steps 1–3 and writes only to the named Step 4 folder.

```powershell
$audit = Join-Path $env:USERPROFILE '.codex\.chatgpt-projects\g-p-69ca83933b508191876a75033a876a49\hass_audit_2026-11-08'
$env:OPENBLAS_NUM_THREADS = '1'
.\.venv\Scripts\python.exe 'model/Hass Avocado ML/step_4/audit_v2.py' --audit-dir $audit --run verified_repeat
```

## Handoff

- **Did V2 beat V0, V1 or the intercept?** No. V2 scored 0.172768532, compared with 0.165688588 for V0, 0.171207718 for V1 and zero, and 0.170484107 for the intercept.
- **Did T03 improve?** No. MAE rose from 0.221349837 in V0 to 0.281500626 in V1 and 0.285902587 in V2.
- **Did more than one barrel improve?** Yes. V2 beat V1 on T05 and T06, by 0.000235064 and 0.001906379 nmol/kg/s. It beat V0 on four of five barrels.
- **Did the gains hold across conditions?** No. V2 helped a little versus V1 at 10 °C. It reverted to V1 in the 20 °C stress test and in all four T10/T11 cases.
- **Is there enough evidence for V3 or V4?** There is a reason to collect start data for a V3 trial. There is no basis to train V3 or V4 on this evidence.
- **What stays as the reference?** V0, with V1 kept as a candidate for a new-harvest check.
- **What comes next?** Get the raw gas and assay records, then run replicated warm treatments across independent harvests with a measured start and a locked test harvest.
