# Ethylene dataset audit — 28 October 2026

All 536 master observations are retained. Nothing was deleted or inserted, and no numerical value was changed during this audit. The three original tabs were compared across their full grids with the saved 27 October cell snapshots: values, formulas, notes, links, formatting and validation matched. They remain untouched. This preservation applies to all entries, so uncertain authorship never becomes a reason to delete a row.

The authoritative master remains [Integrated Data in the existing Google workbook](https://docs.google.com/spreadsheets/d/1R8xpLUb3X0igIFSLNQ2OBEA-TSXPhrl0qtp5r-8oZWA/edit?gid=19060001#gid=19060001). It retains ten columns and stays last, after Numerical Data, Image Data and Data Overview. This folder contains reproducible audit records and modeling views, not another competing master workbook. Existing Excel workbooks remain preserved source editions, including the PDF-source edition whose original numerical values predate later Google corrections.

## Scientific review

Every master row was reconciled to its stable ECLN observation ID and the existing original-source verification record. The 18–27 October source checks were reused rather than claimed as new digitizations. Original Gwanpua and Eaks Methods were reopened for the highest-priority Hass review. All 65 Gwanpua nmol/kg/s conversions were recalculated with their stated gas temperature and the explicitly assumed 101,325 Pa reference pressure. All agreed within the stored two-decimal rounding tolerance. That pressure is not a reported experimental pressure. No ppm concentration was converted to an emission rate.

The existing scientific dispositions remain 418 accepted timed numerical observations, nine accepted stage-only observations, and 109 observations not independently verified. The unresolved 109 comprise 55 commercial-tomato graph readings, 19 Never-ripe readings with unresolved background/curve identity, and 35 plum readings with unresolved time-coordinate mapping. All remain in the master; exclusion is a modeling decision, not deletion. The 22 source groups and every individual decision are recorded in `source_audit.json`, `row_audit.csv` and `row_provenance.json`. The latter preserves original cells and the pre-update master cells. `notes_changes.json` records the exact additive Notes changes.

Graph-derived measurements are approximate, including accepted readings. The master Notes now state this distinction, along with biological modeling eligibility. No unusually low or high measurement was removed just because of its magnitude. SD, SE, LSD and unspecified published errors remain distinct; unavailable SDs are blank in the modeling views. Genuine zeros remain zeros, including scan-resolution limitations already documented in provenance.

## Modeling review

The four classifications describe applicability to untreated postharvest Hass/WT-tomato modeling, rather than overall scientific worth:

| Classification | Rows | Interpretation |
|---|---:|---|
| Primary | 39 | 27 untreated WT/control tomato observations and 12 direct-storage Hass observations |
| Conditional | 122 | Potentially applicable when atmospheric ethylene, prior storage, maturity, or vehicle-control handling is modeled explicitly |
| Limited-use | 266 | Verified stage-only, developmental, mutant, treated, chilling-injured, mixed-truss or other-fruit observations outside the primary kinetic task |
| Excluded | 109 | Insufficiently verified for calibration; retained in the master and audit |

`wt_tomato_primary.csv` has 27 complete time/temperature/emission rows across four publication groups: cherry control, Yokotani Ailsa Craig, Mitalo Micro-Tom and Rojito open-box control. `hass_primary.csv` has 12 direct-20°C Eaks observations. `hass_conditional_reference.csv` has 102 rows with complete numeric time/temperature/target fields; two conditional harvest baselines lack a reported storage temperature and are retained only in the master/audit. Conditional observations are not silently promoted to primary calibration.

The eight-column CSV files use the existing project data contract. Empty ppm, SD and Image fields are intentional: these fields are optional and no image identity or SD was fabricated. Companion metadata records retain source/series identifiers, clocks, treatments and publication-level leakage groups. The historical API does not include hue, so separate `hue_measurements.csv` and the row audit retain it without changing the API.

For a first ethylene regression, use numerical time and genuinely reported temperature, with cultivar/treatment/clock strata explicit. Ethylene emission in µL/kg/h is the target. Observation IDs, source URLs, verification labels and publication IDs are provenance/grouping fields, not default predictors. The four leave-one-publication-out folds in `publication_folds.json` keep entire trajectories together. Cultivar and temperature are confounded with source in this small set; unseen categories and weak external generalization must be handled honestly. Four studies support a feasibility exercise, not a validated universal tomato predictor. Hass and tomato clocks must not be treated as interchangeable ages.

Photographic hue is optional. The 57 retained group/day photographic values use original OpenCV H; multiplying by two expresses the same HSV coordinate in degrees, without converting it to instrumental CIELAB hue. Instrumental hue values remain in a separate field and must not be mixed with photographic HSV. No current photographic hue had a conflicting corrected clock. Different images of the same date are not independent ethylene labels. Existing image review evidence is reused; this audit did not claim a new pixel-ground-truth assessment.

## Synthetic-data compatibility

All exported tables were reopened with the project loader and passed its data/metadata contracts. Applicable numeric time arrays were checked against the model adapter. This uncovered an important boundary: the frozen five-state tomato generator supports only 25°C, air and days 0–9. Only the cherry series in this ML view lies within that domain. The other three WT series require a separately justified refit or extension; they are usable tabular inputs, not approved new frozen-model calibrations.

Protected model references remain `[0,3,5,7,9]` days, `[0,1,11,29,10]` µL/kg/h and the original HSV-degree array. The independently source-corrected master cherry curve is `[0,1,11,28,8]`; this discrepancy is documented, not silently propagated into protected model arrays. Time-domain compatibility alone does not resolve that calibration discrepancy. No expensive calibration or bulk synthetic dataset was regenerated.

`series_registry.json` assigns stable series IDs and `synthetic_data_#n` dataset identifiers once. It maps source, cultivar, experimental group, temperature and time origin to observation IDs. These identifiers reserve provenance mappings; they do not mean synthetic observations were generated. Future updates must reuse existing mappings and append new numbers rather than renumbering. Biological batch detail that was not reported remains unknown; publication-level grouping conservatively keeps Gwanpua calibration and validation in one harvest/source group.

## Final integrity review

Native read-back matched every intended Notes update exactly, with all other returned master cell fields unchanged. No duplicate full scientific identity key was detected; this is an automated identity check backed by the retained source ledger, not proof that unknown biological batches are independent. Master ordering remains Hass avocado, WT/conventional tomato, other tomato, then other fruit. Three substantive review cycles and their checks are recorded in `audit_results.json`.

35 targeted project tests passed: nine units/schema/metadata tests, five model-input tests, two sampling-time tests and 19 image-integration tests. A broader synthetic suite was stopped before completion and is not counted as passing. It was replaced by the scoped contract checks and actual export reopening above; no repeated full model evaluation was needed for Notes-only master changes.

The Google-rendered view confirmed Saved to Drive and the unchanged four-tab layout. Existing fixed row heights can clip long notes; selecting the cell exposes its full text, and complete notes remain in the audit records. The layout was preserved rather than restyled.

Remaining limits are explicit: unresolved source access/curve/time assignments for 109 observations; approximate graph precision; unknown prehistory or temperature in some sources; atmospheric ethylene and common-batch dependence; uncalibrated photographic hue; and the protected cherry-model/source discrepancy. The full master cannot honestly be called entirely ML-ready. Only the clearly scoped, complete-feature views are ready for the described preliminary modeling task.
