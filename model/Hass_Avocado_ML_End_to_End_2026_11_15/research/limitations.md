# Limitations

* **Sample size.** There are 5 barrels and one harvest. Equal-barrel MAE moves a lot when one barrel moves
  (T02 at 20 °C dominates). No inferential statistics are claimed.
* **Graph-derived means.** The targets are digitized means (tolerance about 0.012 nmol/kg/s). There are no
  per-fruit data, and SE values were not extracted.
* **Source-informed baseline.** M0's parameters were estimated from these same barrels, and M1 only rescales
  them, so both are in-sample references. Their holdout scores are optimistic for a new harvest. The strict
  decision rule therefore favours M0: M0 is never refit, the warm criterion rests on one 2-barrel fold, and
  failures are judged with zero tolerance.
* **Temperature folds.** The 5 °C holdout is the same split as the T08 barrel fold, and the 10 °C holdout is
  interpolation. Inner selection is leave-one-barrel-out even in the temperature scope.
* **Replay is reconstruction.** 28 of 30 replay rows have a gas reading on the assay day itself, and the
  mechanism also interpolates toward the next reading. With strictly earlier readings only, M2's replay error
  rises above its protocol error (table 14). The S3 mechanistic scenarios inherit both the source calibration
  and this look-ahead.
* **Gaussian arms are single draws.** Phase 4 uses one seed per barrel. Across six draws, the sign of the
  effect changes (table 13).
* **Metric dominance.** Equal-barrel MAE is dominated by the two 20 °C barrels, and every model
  under-predicts the 20 °C peak.
* **Protocol proxy.** The nominal inlet concentration is not the measured chamber concentration.
* **Domain.** Constant temperatures of 5, 10 and 20 °C; exposure of 1 or 10 µL/L; observed windows up to
  25 days. There is no maturity input, and variable temperature schedules are unsupported.
* **Synthetic assumptions.** The 2% and 5% Gaussian noise levels and the ±10% mechanistic scenarios are
  design choices. They are not measured Hass variability.
* **Outputs evaluated.** Only ethylene efflux is evaluated. Firmness, hue and the internal states are untested.
* **Dependencies.** scikit-learn, joblib and threadpoolctl come from the historical `direct_ml/.deps` folder.
  The verified data loader needs the original audit folder under `C:\Users\cslha\.codex\...`. The pipeline
  stops with an explicit error if either is missing.
* **Same-study fixture.** The external fixture proves the interface works. It is not biological validation.
* **Literature search.** Some leads (e.g., the Meyer/Terry Cranfield thesis) were reachable only as
  abstracts, because their full text sat behind bot checks that were not bypassed.
