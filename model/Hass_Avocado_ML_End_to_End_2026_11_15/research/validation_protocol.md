# Validation protocol

## Levels of evidence (never merged)
1. **Grouped development**: same-harvest barrel and temperature holdouts. Completed.
2. **External interface fixture**: known development observations pushed through frozen predict → seal →
   separate score. This is software evidence only. Completed.
3. **Exploratory external transfer**: data that were previously viewed or are qualified. Executed for the
   same-harvest B rows (Fig. 3 T01/T04/T07/T09 and the Fig. 8B validation series) using frozen models
   (`transfer` stage, table 12). This is transfer evidence for generating hypotheses, not confirmation.
   Eaks and Vo 2020 were not scored, because their units, histories or exposure conditions cannot be mapped
   without invented conventions.
4. **Untouched independent-harvest confirmation**: **BLOCKED**. No compatible dataset exists.

## Data path for new observations
`Candidate → source review → numerical review → experimental compatibility → accepted role`.
Store each candidate in `data/external_candidates/<id>/` with its source, extraction notes and review manifest.
Nothing enters training automatically.

## Confirmation protocol (before any outcome is opened)
1. Task: protocol (A), replay (B, needs a measured chamber history) or initialized (C, needs measured
   points at or before 2 d).
2. Population: Hass, a new harvest, constant 5–20 °C with storage = assay temperature, continuous 1–10 µL/L
   ethylene (or a measured chamber history), days-in-storage clock, ethylene production as nmol/kg/s (or
   µL/kg/h with a stated volume reference T and P). Exclusions are declared without looking at targets.
3. Allowed inputs: the feature fields listed in `START_HERE.md`. No target, peak or maximum fields.
4. Models: the Phase 4 freeze (`--models-from phase4`). M0 is the primary reference; M1 and M2–M4 (S0 and
   S2) are secondary. The models stay exactly as frozen.
5. Metrics: equal-group MAE (nmol/kg/s) is primary; bias, worst group, coverage and paired group differences are secondary.
6. Failure rules: any nonfinite or negative prediction, unmatched ID or provenance mismatch voids the whole
   score. No subsets are scored selectively.
7. Improvement threshold: an alternative is preferred over M0 only if it meets the decision rule on the new
   harvest AND its MAE gain exceeds the measurement precision. Precision is the larger of the reported
   SE-derived tolerance and the 0.012 nmol/kg/s graph-reading tolerance used for Figure 3. If neither is
   available, no superiority is claimed.
8. Chronology: `first_target_access_utc` must be later than the freeze `created_utc`. The interface enforces this.
9–11. Run `external-predict`. The receipt is hashed and made read-only. Then run `external-score` as a separate command.
12. Report every failure and every matched group comparison.

Changing a model after seeing confirmation outcomes ends that test. A new test needs a new untouched dataset.

## Published-model qualification
The M0 parameters were estimated from Gwanpua 2018, the same study. Same-study barrel holdouts therefore do
not confirm M0 independently; they only compare corrections against a source-informed reference.
