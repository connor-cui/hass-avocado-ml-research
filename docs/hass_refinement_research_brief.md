# Brief for deep research pass 5: how to fix the specific failures of the Hass temperature factor

AI-written (Claude), 10 Dec 2026. It comes from the student's request to evaluate thoroughly, find what is going
wrong, then research and try refinements or new methods.

**Input:** `model/hass_temperature_eval/EVALUATION.md`, which has 19 ripening-time ratios from 4 data sets with
metrics. Earlier reports, not to be repeated: `reports/Hass ML methods audit.md`,
`reports/Hass ML new method combinations.md`, `reports/Hass ML research grade review.md` and
`reports/Hass small ML addons and fixes.md`.

## The model and what is going wrong

The model is the frozen Gwanpua, Qian & East (2018) 8-state Hass ripening ODE. Its temperature factor
(Arrhenius rates; Ea of 19, 59, 136 and 275 kJ/mol for diffusion, the climacteric switch, softening and colour)
predicts how ripening time changes with temperature.

**Clean points** (n = 10): MAE 0.10 on the log scale, slope 0.94, 90% coverage 0.90. It beats a temperature-blind
forecast and Q10 = 2, and ties an Arrhenius rule fitted on our own training harvest.

**Failures,** ranked by size of effect:
1. **No heat suppression.** At 30-33 °C real fruit ripen slowly or abnormally; the model keeps speeding up (log
   errors about 0.5-0.6).
2. **Cold storage.** After a 10-28 d hold at 5.5-6 °C the model under-reacts to the later ripening temperature
   (implied Q10 1.87 vs observed 2.19). In 13-23% of Monte Carlo draws the model ripens fully during the hold.
3. **Cold side slightly too weak:** implied Q10 2.26 vs observed 2.62.
4. **Between-data-set variation.** Temperature sensitivity really varies between data sets (implied Q10 about 1.2-3.1),
   but the model's intervals cover only parameter uncertainty from one calibration batch.
5. **Warm side (20-25 °C) unresolved:** data sets disagree.
6. **Fluctuating room temperature** (mean 18.7 °C) ripened like constant 20 °C; the model predicts slower.

## Sub-questions (one researcher each)

1. **Ripening after cold storage.**
   - What is known (physiology plus quantitative data) about how cold-storage temperature and duration change the
     ripening RATE and the TEMPERATURE SENSITIVITY of Hass and other avocados afterwards?
   - Topics: chilling effects, "ripening during storage", 1-MCP-free controls, storage-time x ripening-temperature
     interactions (for example Hopkirk 1994's 1992 matrix, Arpaia, Lemmer, Zauberman, Eaks 1983, Dixon, Woolf).
   - Which model forms represent storage history? Options include physiological or biological age, time-temperature
     integrators, chilling-modulated rates, and the Tijskens/Hertog biological shift factor.
   - Give concrete, implementable model changes for the Gwanpua ODE's storage phase.
2. **High-temperature suppression of ripening (not just ethylene).**
   - What do avocado and climacteric-fruit studies show about softening and ripening above about 25-30 °C?
   - Which kinetic forms fit thermal optima for whole ripening? Candidates: Sharpe-Schoolfield, equilibrium model,
     Ratkowsky, beta function, cardinal temperatures.
   - Which parameters are estimable from published data, and which Hass data exist above 25 °C that we have NOT used?
     List them.
3. **Between-batch variation in temperature sensitivity.**
   - What is known about variation in Q10 or Ea of fruit ripening across batches, orchards, seasons and maturity?
   - Methods: hierarchical or random-effects Arrhenius, meta-analytic pooling of activation energies, Bayesian
     multilevel kinetics in food science. How do these give prediction intervals for a NEW batch, and how are they
     validated with few groups (leave-one-group-out)?
   - Give implementable recipes in Python (numpy/scipy, or Pyro/NumPyro if justified).
4. **New modelling approaches for small cross-data-set transfer.** Not previously tried in this project:
   - thermal-time or degree-day ripening models;
   - stacking or averaging of temperature rules;
   - Gaussian-process or monotone-spline temperature response with a physics mean;
   - conformal intervals that include between-data-set error;
   - mixture-of-experts by storage history.

   What worked in postharvest or shelf-life literature (2015-2026)? Which are feasible with about 19 ratios from 4
   data sets? How should they be evaluated fairly (leave-one-data-set-out)?
5. **More data to test on.**
   - Published Hass (or close-cultivar) ripening-time or firmness data at two or more temperatures, ideally with daily
     sampling, with no or short cold storage, and at 20-30 °C.
   - Also data with fluctuating temperatures.
   - Exclude every source already seen (list: the earlier screens in `research_notes/Hass blind holdout screen/` and
     the registry). Use the blind screening rules: Methods only, never results.

## Constraints

- **Compute and installs.** Windows CPU laptop; Python 3.12 with PyTorch, Pyro and ArviZ installed (add-only). Any
  download goes to `D:`.
- **Data.** Published data only; the student cannot collect fruit.
- **Rigor:**
  - every refinement is preregistered and tested leave-one-data-set-out, or on untouched data;
  - calibration is not validation;
  - no invented values;
  - cite only sources actually opened, with DOI and verification level;
  - "not found" claims list the searches used.

## What a good answer contains

- For each failure: the best-supported fix (model form, parameters, data to fit it, risk of overfitting), with
  citations.
- 3-5 ranked new methods with a fair-test design.
- A list of untouched test data sets.
- An order of work.
