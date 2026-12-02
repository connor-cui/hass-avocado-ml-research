# ML research results: what machine learning adds to the transferred ripening model (30 Nov 2026)

> **Superseded (1 Dec 2026).** Independent review found errors that change claims on this page:
> - **Hass:** 960 fruit → 360; noise-floor claim withdrawn; "the mechanism transfers better than ML" is not supported after correction.
> - **Tomato:** "~2×" overstated (about 1.5× using converged fits); the diagnostics were double-counted.
>
> See [Research-standard checklist (2026-12-01).md](<Research-standard checklist (2026-12-01).md>), the errata in [`model/hass_cranfield_firmness/README.md`](../model/hass_cranfield_firmness/README.md), and the tomato README once the fresh amendment-4 run is reported.

This page follows the plan in [ML research extension plan (2026-11-29).md](<ML research extension plan (2026-11-29).md>). Two preregistered studies were completed. Each has its own report with the full numbers.

## Study 1: neural-emulator Bayesian calibration across wild-type tomatoes

Report: [`model/ml_calibration/README.md`](../model/ml_calibration/README.md)

- **Emulator speed and accuracy.** A deep-learning emulator of the unchanged ODE gives the same posterior as exact-ODE MCMC on the cherry series, about 330× faster per sampler step. Version 2 passed its accuracy bar; version 1 failed it and that failure is reported.
- **Pooling helps, with exceptions.** To forecast a tomato series from its first 2–3 readings, partial pooling across wild-type tomatoes beat calibrating on that one series in 3 of 4 publications, with about 2× smaller multiplicative error at k = 2.
  - **Rojito got worse.** It was harvested at turning rather than mature green.
  - **More data can hurt.** Adding five more cultivars from another paper made the cherry forecast worse at k = 2.
- **Answer to "all wild type or one type?"** Calibrate the specific cultivar inside a partially pooled WT model. Match harvest maturity, and don't borrow across temperatures yet.

## Study 2: independent-harvest test with 960 Hass avocados (new public data)

Report: [`model/hass_cranfield_firmness/README.md`](../model/hass_cranfield_firmness/README.md)

- **Data.** This is the first test of the Gwanpua mechanism outside its own 2017 New Zealand harvest. The Cranfield LDV data (CC BY 4.0) track per-fruit firmness for 900 Spanish fruit at 18 °C and 59 Chilean fruit at 12 °C.
- **Published kinetics fail on the new harvest.** They are too slow, and softening starts at day 0 rather than after an ethylene burst. Freeing the per-fruit initial softening enzyme fixes the shape. That is Gwanpua's least certain initial value, which the paper itself suggests may vary by fruit.
- **Same harvest (Spain cross-validation).** Neural-net and GP forecasts beat the mechanism slightly, but every model is within a few percent of the measurement-noise floor of about 96 Hz.
- **New harvest and temperature (Chile, run once after freezing).**
  - Every ML model assumed 18 °C softening speed; the neural net's bias was −110 Hz.
  - The mechanism tracked the slower 12 °C softening; its bias was −24 Hz.
  - With two readings known, the mechanism beat the best ML model by 29 Hz (95% CI 11–46).
  - Linear ML and the ridge-residual hybrid failed when forecasting past their 6-day training horizon.
- **Takeaway.** ML is the better interpolator; the mechanism is the better extrapolator. A hybrid should take its dynamics from the mechanism and allow only a bounded correction. That is the next study to preregister.

## Findings that apply to the whole project

1. **The transferred activation energies are the weakest assumption.**
   - They are the root of the Ailsa Craig over-forecast in Study 1.
   - The published Hass model predicts a 10 °C ÷ 20 °C colour-change ratio of 2.7–6.6×, while the Portuguese photo dataset's own summary suggests about 2.1×. That figure was seen before freezing, so it is not counted as a result.
   - A two-temperature experiment on one tomato cultivar would settle the tomato values.
2. **Ethylene alone cannot identify the mechanism.** Every cultivar shares one ridge (Vmax with kdiff, kclim against fclim₀), so firmness or colour data are needed to pin the parameters down. This is what limited the samplers' convergence.
3. **Measurement noise sets the ceiling.** Model differences on data from the training distribution are small. The gains appear under distribution shift, so external tests matter more than more model families.
4. **Data items for your decision (not edited):**
   - cherry emission is [0,1,11,28,8] in the audited master but [0,1,11,29,10] in the notebook;
   - two cherry hue measurements are probably of the same figure, so they shouldn't be pooled;
   - the Gwanpua Fig 3 dip and the possibly double-read markers;
   - the Fig 8A gas file is mislabelled;
   - shared day-0 baselines leak if arms are split across folds.
5. **In the paper itself:** the Km ratio in the text (15×) contradicts Table 2 (about 4×), the Fig 9 perturbation method is inconsistent with Eq 13, and "EaC2H2" is a typo.

## Still open

- **The Hass photo dataset (478 fruit) is blocked on this network.** Its frozen blind predictions are waiting in `model/hass_independent_harvest/` and can be tested once it is downloaded on another network.
- **A bounded-correction hybrid** needs its own preregistration and a fresh external set. Chile has now been used.
- **Python environment:** `.venv` points to a Python that no longer exists. Everything here ran with the system Python 3.12 plus the `.venv` packages. Running `.\scripts\setup.ps1 -Python python` would rebuild it; I haven't run it.
- **Write-up:** if this goes to a competition or class, the write-up should be in your own words. These reports are the evidence record.
