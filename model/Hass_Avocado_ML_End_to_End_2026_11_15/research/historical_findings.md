# Historical findings and how this project treats them

| Phase | Finding (as recorded) | Phase 5 status |
|---|---|---|
| V0–V2 (steps 2–3) | V2 bounded Ridge residual did not establish a consistent gain over V0 | Confirmed from history only, not re-executed (not part of the Phase 4 predeclared set) |
| V3 / V4 | Proposed: initial-maturity state; Gaussian-process residual | Not implemented. Needs maturity data, or a new justification with only 5 barrels |
| Direct ML (`direct_ml/`) | XGBoost, GP and feature expansions: no reliable gain; 1,745 fold models catalogued | Not rerun (by design) |
| Phase 3 | Guarded corrections (M2/M3) mostly reverted to identity; N0–N2 Ridge variants worse than M0 | N0–N2 = Phase 4 M2–M4, re-executed here |
| Phase 4 | M0 0.1727 / 0.1657 (protocol / replay). M1 0.1666 / 0.1580. M2 = M3 0.2404 / 0.2214. M4 0.2942 / 0.2854. M2 + 80% mechanistic 0.1906 | **Re-executed: identical to machine precision** |
| Phase 4 | M1 lowers MAE but increases negative bias and worsens 20 °C transfer | Re-executed: bias −0.103 vs −0.067 (protocol), −0.102 vs −0.052 (replay); 20 °C holdout 0.372 vs 0.356, 0.347 vs 0.327 |
| Phase 4 | Gaussian augmentation: small, inconsistent effects | Re-executed: \|change\| ≤ 0.0005 nmol/kg/s on barrel holdout (≤ 0.0009 temperature holdout); multi-seed check shows sign changes |
| Phase 4 | Early-prefix scale initialization did not improve predictions | Re-executed: it worsens M0 and M1 and slightly improves M2/M4, but never below M0's uninitialized error |
| Phase 4 | External fixture not executed | **Executed** here: 24/24 combinations on both freezes; 31 invalid inputs rejected per freeze |

New in Phase 5 (final run `20261115T063117Z_grouped-development`):
* **Pre-training target poisoning.** 121 refits: every configuration of fold T02, plus 6 key cases on each
  fold. Held-out targets were corrupted before splitting, caches were cleared, 29 data-loader bindings were
  disabled and all file opening was blocked. Selections and predictions stayed identical, and no held-out rows
  were found in module state.
* **In-sample references.** M0's parameters were estimated from these barrels, and M1 only rescales them.
  M1's MAE gain over M0 (0.006 protocol, 0.008 replay) is within the 0.012 nmol/kg/s digitization tolerance.
* **Replay is reconstruction.** 28 of 30 replay rows have a gas reading on the assay day. With strictly
  lagged gas, M2's replay MAE rises from 0.221 to 0.310, worse than its protocol MAE of 0.240. M0 lagged scores
  0.169, versus 0.166 with full history and 0.173 on protocol.
* **Gaussian augmentation is draw noise.** Across six seeds the change against real-only lies between -0.0013
  and +0.0026, and its sign varies.
* **Mechanistic augmentation.** At 80%, M2 improves on 3 of 5 barrels and 2 of 3 temperature folds; M4
  improves on 1 of 5 barrels and gets worse with dose on the barrel holdout. M4 at 80% beats M0 only on the
  10 °C fold (0.042 vs 0.080). That fold is interpolation with 2 barrels, so it is not evidence of transfer.
* **Exploratory same-harvest transfer** (frozen models, previously viewed):
  * Fig. 3 B barrels: M1 0.069 vs M0 0.081 (M0 is in-sample here).
  * Fig. 8B validation series (2 groups, 0.06 µL/L, extrapolated exposure): M4 0.128 and M2 0.217 vs
    M0 0.259.
  * These are leads for an independent test, not results.
* **External fixture executed.** It passed 24/24 combinations on both freezes and rejected 31 invalid
  inputs. The refreeze matches the Phase 4 freeze exactly.
