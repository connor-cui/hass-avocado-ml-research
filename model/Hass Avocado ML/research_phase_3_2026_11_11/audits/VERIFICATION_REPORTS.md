# Three verification cycles and final execution

## Gate 1 — Reproduction before new correction fitting

`reproduce_baselines.py` solved V0 and the latest causal capacity fits afresh, recalculated historical V1/V2 prediction metrics, reopened forty named Phase 2 models, and verified the original input hashes. Scores are in `baseline_reproduction.json`; no historical table was overwritten. `freeze_protocol.py` then fixed tasks, populations, windows, tuning candidates, synthetic controls and metrics in `protocol.json` before the Phase 3 comparison fits. `gate_1.json` passed.

The review identified three important distinctions: original V0 was already informed by the same harvest; causal gas history differs from full-history replay; and the earliest sampling cannot identify several states. The protocol retained separate tasks and allowed only a regularized scale for early initialization. All 8,842 protected files matched their starting hashes.

## Gate 2 — Actual leakage and reconstruction tests

`validate_methods.py` completed 28 fitted-model checks after hidden-target perturbation, 28 unchanged-copy controls and 21 initialized-suffix checks. It covered warm T02 and cold T08, both base tasks and all seven model definitions. The fitted object and predictions remained independent of hidden held-out emissions. N1 reconstructed N0 exactly, N2's shape-times-predicted-scale reconstruction was checked, scales and calibration used training data only, and protocol predictions ignored poisoned future chamber markers. Single-row and batch mechanism predictions agreed within the declared numerical tolerance. Evidence: `gate_2.json`.

The review retained a warning about one-point prefixes and labeled trace-reading tolerances as design allowances rather than assay confidence bounds. No source pathways or degrees of freedom were added to disguise that limitation.

## Gate 3 — Preliminary evidence, correction and independent final rerun

`verify_results.py --run preliminary` reopened 336 saved configurations, recomputed all 252 metric rows, regenerated 228 augmentation manifests and checked 294 eligible initialized suffixes against altered future targets. It verified original observation IDs, equal scoring cohorts, nonnegative finite outputs, inner selection, parent weights and calibration objectives. Numerical failures were zero.

The scientific review in `review_findings.json` examined paired barrel deterioration, temperature-specific fits, sampled peaks and the local capacity/initial-state sensitivity check. It rejected the claim that an inner guard guarantees outer protection. A separately recorded `amendment_1.json` added the support policy; 96 wrappers were saved and reopened without refitting the base models. The policy was explicitly labeled post-preliminary. `gate_3.json` records this review, policy verification and exact method hashes before the final run.

The final run then completed separately. `results/final/verification.json` repeats all saved-model, metric and augmentation checks. `final_repeatability.json` verifies seven preliminary/final scientific files byte for byte, including predictions, metrics, calibration cache, generation manifests and initialization records. This supports deterministic reproduction, not independent biological replication.

## Frozen-interface and packaging checks

`verify_frozen.py` passed on 18 frozen research interfaces and 18 initialized interfaces, rejected eight invalid prediction inputs, ran eight external-handoff rejection boundaries plus a unit round trip, and rejected the candidate inventory as numerical training data. The full-development models are separate from the outer evaluation models. Their parameters, source hashes, input hashes, training IDs and versions are in `frozen/manifest.json`.

Five final figures were visually inspected for readable axes, legends, cohort labels and agreement with their captions. The new Google Sheets inventory was read back cell for cell and visually inspected; its existing five tabs were preserved. New data sources remain metadata candidates, with zero accepted external numerical rows.

`package_verification.json` records the final source syntax check, required-file checks, report-number checks, source snapshot, frozen prediction run from outside the project working directory, model integrity and protected-file comparison. Its status is a packaging result, separate from the three scientific gates above. See `EXECUTION_SUMMARY.json` for actual elapsed execution time; no six-hour execution claim is made.
