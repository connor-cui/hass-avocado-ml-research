# Scientific methods

## Target and population
* Target: ethylene **efflux** measured by jar assay, in nmol/kg/s. This is not necessarily pure endogenous
  biosynthesis. Chamber exposure, assay conditions and gas exchange all affect it.
* Development population: 30 graph-derived means from Gwanpua et al. (2018) Figure 3. There are 5 barrels
  (T02 20 °C/1 µL/L, T03 20 °C/10, T05 10 °C/1, T06 10 °C/10, T08 5 °C/1) from one NZ harvest
  (9 Jan 2017). Time origin is days in storage. Storage and assay temperature are equal.
* The independent unit is the **barrel**. Time points within a barrel are correlated.

## Tasks
* **A (protocol)**: storage day, temperature and nominal inlet ethylene. No measured gas, no future emission.
  The nominal inlet is a declared proxy for exposure.
* **B (measured replay)**: the verified chamber outlet history. This is retrospective. The mechanism integrates
  the full forcing (linear interpolation to the next reading). Ridge sees only the last reading. The two
  therefore have unequal information. The look-ahead is quantified in `audits/verification.json → replay_lookahead`.
* **C (early-prefix initialization)**: protocol model × one regularized scale gain, `clip((ratio+1)/2, 0.5, 2)`,
  fitted only on measured points at or before day 2 (or day 4). It is scored on matched later points. The
  2-day and 4-day populations differ, so each is compared only within itself.

## Models (see `config/model_registry.json`)
M0 published mechanism; M1 training-only Vmax-multiplier refit; M2 absolute quadratic Ridge;
M3 global-scale quadratic Ridge; M4 shape × independently predicted amplitude.

## Validation design
* Outer: 5 leave-one-barrel-out + 3 whole-temperature holdouts.
* Inner: leave-one-barrel-out within the outer-training barrels. It selects the Ridge alpha (10, 1, 0.1) and,
  for `S2_inner_selected`, the noise level (2%, 5%) and share (10/50/80%). The M1 multiplier is fitted on
  training barrels only.
* The finite predeclared set of arms is compared on outer folds. Nothing is outer-selected and refit.

## Synthetic augmentation (generated inside each training partition)
* S1: 8 unchanged copies per parent (a control; it should change nothing).
* S2: 8 Gaussian copies with relative SD 2% or 5% of the parent target. These are **assumed** values, not measured Hass assay error.
* S3 (replay only): a capacity refit on the training rows, then four fixed scenarios (capacity ×0.9/×1.1 and
  climacteric rate ×0.9/×1.1) run through the unchanged solver with the measured forcing. All calibration
  ancestors are recorded.
* Weights: each real parent keeps its group-normalized mass. The share s moves a fraction s of that mass to
  its descendants, split equally. Total influence never grows with row count.
* Lineage per row: record id, parent id, study, harvest, barrel, generator type and parameters, seed,
  calibration ancestors, training partition, weight and run id (`synthetic/training_rows.csv.gz`).

## Metrics
Primary: equal-barrel MAE (MAE within each held-out barrel, then the unweighted mean). Secondary: pooled MAE,
equal-barrel and pooled RMSE, signed bias, worst-barrel MAE, per-temperature error, 20 °C transfer, early
(≤ 4 d) error, sampled interior peaks (only where the observed maximum is not the first or last sample),
coverage and failures, and paired per-barrel differences against M0. There are no confidence intervals, no
significance tests and no bootstrap over synthetic copies.

## Decision rule (predeclared in `config/experiment_protocol.json`)
A method is "better than M0" only if all four hold on the same task: equal-barrel MAE is lower, worst-barrel
MAE is no worse, |bias| is no worse, and 20 °C holdout MAE is no worse.
