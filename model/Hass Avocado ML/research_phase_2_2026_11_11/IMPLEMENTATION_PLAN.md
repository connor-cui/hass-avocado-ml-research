# Codex implementation plan: normalization and external transfer

Internal engineering instructions, prepared 11 November 2026. Preserve all existing notebooks, Markdown, captions, plotting text, equations, models and saved results. New science lives in a new dated experiment folder. Do not edit sources/ in the mirrored Ethylene project.

## Completed now

- Inspected original mechanisms, direct ML, multi-approach learners, grouped workflow and latest FINAL_REPORT.md, inventories, model manifests and saved scores.
- Added a main launcher and loader without renaming Python modules referenced inside saved models.
- Indexed all 1,745 primary verified fold models and made 40 clearly named, hash-identical real-only copies. These are references, not a newly trained final model.
- Added preservation, saved-prediction and hidden-target checks; results are written in discovery_verification.json after execution.
- Added a fail-closed external-data preflight and a source inventory. No accepted external dataset or external score is claimed.

## Scientific contract to fix before more fitting

Primary question: does a training-derived representation preserve predictive accuracy when the model transfers to real Hass measurements from a distinct harvest under compatible assays?

Mandatory arms: published mechanism; capacity-only training refit; absolute Linear/Ridge; global-scale control; one shape model with training-predicted amplitude. Keep models and hyperparameters fixed before external targets are opened. Use existing development results to choose this shortlist, declaring that choice exploratory. Defer neural models until additional independent groups and a measured residual pattern justify them.

Primary task: protocol-only physical-unit prediction. Replay is a separate task with a separately specified measured-gas contract. Optional early-prefix task fixes the prefix in clock time before inspecting later outcomes; all baseline methods receive the same prefix. No test-peak alignment or test-target normalization.

Primary metric: equal-group MAE in native physical units, with equal-harvest reporting where harvests are available. Secondary: RMSE, signed bias, coverage/interval width where valid, per-group paired differences, support failures. Peak timing and AUC require observed rise and decline and a common supported time window. Predeclare practical improvement from repeat-trace/assay resolution; do not choose a threshold after scoring.

## Six-hour implementation session with gates

| Time budget | Work | Evidence needed to advance |
|---|---|---|
| 0:00–0:30 | Freeze current source, model and data hashes; inspect discovery verification; define task, units and inputs | All original bytes unchanged; current results reproducible |
| 0:30–1:20 | Triage Eaks 1978 and seek a new unopened harvest; double-trace candidate measurements | Source panel, ID, clock, assay, temperature, treatment and trace bounds for every accepted row |
| 1:20–2:10 | Implement external observation/predictor adapter and compatibility table | Correct unit round-trip, no concentration-as-flux, phase continuity, declared unsupported conditions |
| 2:10–3:05 | Build one frozen final fit per shortlisted arm using all eligible development groups | Train-only transforms and calibration; saved fit lineage; exact model/input hashes |
| 3:05–3:55 | Run controlled normalization and optional augmentation ablation on development groups | Whole-group nested splits; identical real test IDs; hidden-target/future-input tests |
| 3:55–4:45 | Predict and score compatible external rows once, after freeze | No refitting/scale choice from external targets; native-unit prediction table and all failures |
| 4:45–5:30 | Error, support and sensitivity analysis | Groupwise errors; forcing/trace sensitivity; compare both warm and cool transfer where supported |
| 5:30–6:00 | Reopen saved models, recompute scores, verify protected files, package handoff | Independent saved-result checks; honest actual duration; exact next command for remaining gaps |

Timing is a work estimate, not a guarantee. Save progress at every gate. If data extraction or compatibility fails, continue source verification and adapter tests but do not fabricate an external score. Reallocate optional augmentation time first; retain at least 30 minutes for final verification. Do not pad elapsed time. The prior referenced overnight request is background, not a claim that this turn ran for six hours.

## File-level implementation sequence

1. Create `external_transfer_<date>/data/accepted_observations.csv`, `source_manifest.json`, `source_review.md` and a frozen protocol record. Required intake columns are listed in external_contract.py. Use explicit source/harvest/group IDs, including the study prefix in group IDs.
2. Run `external_contract.py --rows accepted_observations.csv --manifest source_manifest.json --output intake_result.json`. The manifest must supply real evidence for each attestation. It is only the first gate; an investigator must check assay compatibility, independence and freeze timing. Store prediction-time covariates separately from sealed targets.
3. Implement `adapter.py`: map source day to the known clock, preserve storage versus assay temperature, expose only allowed predictors, preserve native targets, attach conversion provenance and bounds. Do not invent missing pressure, dry matter, inlet histories or sampling uncertainty. Unknown inputs trigger exclusion by a preset rule or a separately reported sensitivity analysis.
4. Implement `fit_frozen.py`: reuse fit_models.py and the verified mechanism unchanged. Tune only in development groups; create new full-development model files with explicit training population, rather than deploying one held-out fold copy as the final fit. Save all transforms and amplitude rules with the estimator. Freeze the chosen settings before opening external outcomes.
5. Implement `predict_external.py`: strip target columns, verify frozen model hashes, predict exactly the declared external IDs, and write an immutable prediction table. Optional prefix fitting reads only allowed early observations and logs their IDs; suffix scoring excludes those rows.
6. Implement `score_external.py`: join frozen predictions to real target IDs one-to-one, fail on missing/duplicate predictions, score every eligible observation, and report missing predictions as failures. Never silently score a model-specific subset. Training on an external study converts it to development; obtain a new external holdout for confirmation.
7. If augmentation remains justified, route only training data through the shared Gaussian/simulator interface after split. Preserve parent IDs and parent-total weights. Mechanistic teacher parameters must be calibrated inside the current training partition. Compare real-only, duplicate and augmented controls under the same evaluation. External data may enter a generator only after formally retiring that dataset from validation.

## Meaningful verification

- Perturb/delete hidden external responses: frozen predictions and transforms remain identical.
- Perturb future gas: protocol predictions remain identical. Replay and prefix tasks have separate allowed-input assertions.
- Confirm training/validation studies, harvests, groups and synthetic ancestors are disjoint. An ID label alone is insufficient; check the actual source and shared calibration lineage.
- Check positive finite scale, zero/near-baseline behavior, bounded states, exact unit conversions, supported interpolation and no silent forcing extrapolation.
- Reopen saved estimators with their recorded package versions and reproduce the prediction table. Recompute MAE from original IDs rather than trusting a summary CSV.
- Hash every pre-existing notebook, text file, model and result before/after. Do not rerun costly historical fitting solely for a filename change.

## Coordination and handoff

The verified spreadsheet is `1R8xpLUb3X0igIFSLNQ2OBEA-TSXPhrl0qtp5r-8oZWA`; inventory tab: `Hass Research Inventory 2026-11-11`. Keep leads and review status there. Only accepted, source-checked measurements should later enter Integrated Data, with unique IDs and provenance. A separate Work environment needs the explicit source bundle or connected Sheet; it does not inherit this local D: filesystem. No separate Work chat has been contacted in this turn.

Deliver a frozen protocol, source compatibility ledger, development/external prediction tables, model hashes, version manifest, executed checks, failure ledger and limitations. The student independently writes any ISEF research plan, abstract and poster after consulting the sources and sponsor; this file is a Codex engineering plan.
