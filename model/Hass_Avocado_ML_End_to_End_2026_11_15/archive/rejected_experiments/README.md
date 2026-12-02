# Rejected experiments (kept for the record; not part of the pipeline)

Experiments that did not improve held-out performance are moved here instead of being deleted. The
pipeline does not import anything in this folder.

## Structural fixes for the 20 °C peak (16 Nov 2026), rejected

The code and its test are in `structural_fixes.py` and `test_structural_fixes.py`. The full run is
`20261116T225349Z_structural_fixes/`. `20261116T192630Z_structural_fixes/` is empty because its run was
interrupted.

Two one-parameter changes to the mechanism were each fitted inside every outer fold and scored on the
held-out barrels:

| Variant | Protocol MAE | Replay MAE | 20 °C holdout (protocol) | T02 peak (pred. vs meas.) |
|---|---|---|---|---|
| 3-rate refit (reference) | 0.220 | 0.177 | 0.338 | 0.71 vs 1.88 |
| + activation energy of ethylene-production capacity | 0.244 | 0.197 | 0.427 | 0.70 vs 1.88 |
| + Hill exponent on climacteric activation | 0.229 | 0.217 | 0.346 | 0.70 vs 1.88 |

Both variants made held-out error worse. The Hill version fitted the full dataset better (AICc −92 vs −85) but
predicted held-out barrels worse, which is overfitting. Neither raised the 20 °C peak.

The research explains why (`reports/Hass ethylene peak variability.md`). The miss is a barrel effect: T02 at
1 µL/L peaks higher than T03 at 10 µL/L, and no saturating dose mechanism can produce that. The authors' own
fitted curves also peak at only about 0.85–0.88 for every dose. A barrel effect is handled instead by the
Bayesian early-data update (`src/hass_e2e/bayes_update.py`).

## Hard-shrunk residual hybrid "H1" (16 Nov 2026), rejected

H1 was the fold-refit mechanism plus a residual Ridge with an inner-selected alpha. It sat within the
equivalence margin of the plain fold-refit mechanism and gave no gain (protocol mean difference −0.004,
replay +0.004), so it was removed from the robustness stage. Its last results are in
`results/_history_pre_final/round3_stress_and_research/20261116T084905Z_grouped-development` and in the final
run `20261116T085820Z_grouped-development`.

## Early-update development trial

`map_update_development_trial/` holds the first test of the Bayesian early-data update, before it became a
pipeline stage.
