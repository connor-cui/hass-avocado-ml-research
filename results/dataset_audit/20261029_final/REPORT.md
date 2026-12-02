# Final ethylene dataset audit — 29 October 2026

The existing **Integrated Data** Google sheet remains the research master. All 536 observations are retained, in the existing Hass-first, WT/conventional-tomato, other-tomato, other-fruit order. No original numerical value changed in this audit. The master now exposes stable observation/series IDs, existing `synthetic_data_#n` identifiers, eligibility, verification status, photographic Hue Angle and a separate instrumental hue field.

The complete master is an audited research record, not a universal training matrix. The current defined prediction tasks have **27 primary WT tomato observations from four publications** and **12 primary Hass observations from one publication**. They are complete for their declared predictors and target. The 109 unresolved observations remain visible and excluded from calibration.

## Scientific review

Every live row was matched to its existing ECLN identifier and retained original-publication evidence. The 18–28 October evidence was reused once per source, rather than claimed as new digitization. `row_reconciliation.json` records all 536 decisions; `source_verification.json` accounts for all 22 source groups and their individual observation IDs. The earlier detailed ledger, original cells, coordinate tolerances and source qualifications remain preserved at their existing paths, pinned by hashes.

The Gwanpua Methods and the four primary WT sources were reopened using verified local copies; the Eaks Methods were reread from the original PDF. Cherry Figure 2 was inspected directly. The untreated cherry curve remains the already corrected `[0,1,11,28,8]` µL/kg/h on days `[0,3,5,7,9]`. This audit did not redigitize every published graph or promote unresolved curves.

All 65 Gwanpua molar conversions were independently recomputed as `nmol/kg/s × 3600 × R × T/P`, using kelvin and the explicitly assumed 101,325 Pa reporting pressure. Each agrees with the master within its two-decimal rounding tolerance. The original paper reports molar efflux; the pressure assumption and atmospheric-ethylene exposure keep these rows Conditional. Calibration and validation fruit from that paper share a harvest batch. No ppm concentration was converted into an emission rate.

The 12 primary Eaks values describe fruit placed directly at 20°C, rather than fruit after chilling. They are approximate readings of an aggregated published curve, not 12 independent fruit replicates. The large peak is retained. `magnitude_review.csv` lists 73 small/large-rate flags with their source evidence, biological context and eligibility. Magnitude alone caused no exclusion or numerical clipping.

| Eligibility | Observations | Intended use |
|---|---:|---|
| Primary | 39 | Defined untreated postharvest WT/Hass tasks |
| Conditional | 122 | Use only with documented exposure, handling, maturity or storage qualifications |
| Limited-use | 266 | Legitimate observations outside the primary kinetic task |
| Excluded | 109 | Unresolved source/curve/time evidence; retained in the master |

The retained source dispositions are 418 accepted timed observations, nine accepted stage-only observations and 109 unresolved observations. Graph-derived values remain approximate. All 65 manual Gwanpua readings are correctly labeled digitized in the current metadata, including the earlier classifier's missed wording. The earlier audit files were not rewritten.

Unknown temperatures remain missing; no missing time, emission, cultivar or uncertainty was invented. SD, SE, LSD and unspecified errors remain distinct. Four recorded SDs remain as supplied, with the existing sample-size conflict documented where relevant. Primary ML views do not replace absent SD with zero.

## Modeling views

`scripts/ethylene_dataset.py` reads one pinned export of the unified master and derives both tasks by stable identifier. The corresponding CSVs in this folder are derived exports, not competing research masters. Future live changes require a fresh reviewed export; the local cache does not automatically synchronize with Google.

| Task | Observations | Publication groups | Qualification |
|---|---:|---:|---|
| WT ethylene prediction | 27 | 4 | Ailsa Craig 12; cherry control 5; Micro-Tom 5; Rojito control 5 |
| Hass reference | 12 | 1 | Direct-20°C Eaks reference; no independent publication holdout available |

Required predictors are `time_days`, `temperature_C`, `clock_anchor` and `harvest_stage`. The target is `ethylene_uL_kg_h`. Emission never enters the same-time predictor list. Time means the publication's stated clock, not a universally interchangeable fruit age. Temperature is the reported nominal condition; the Rojito ±2°C qualification remains in source context. Cultivar is optional metadata: the five cherry observations retain missing cultivar instead of treating “not reported” as a biological cultivar.

Observation IDs, series IDs, source links, study groups and verification labels are provenance or validation groups. They are not automatic predictors. The four WT publication holdouts keep complete trajectories together, including their synthetic descendants. The fixed-ridge execution smoke test fits scaling and category levels on training rows only. All held-out predictions were finite. Unseen clock or maturity categories were encountered and recorded explicitly; this is execution evidence, not demonstrated biological accuracy. Clock, maturity, cultivar and temperature remain partly confounded with publication in this small collection.

The master retains **57 photographic HSV-degree observations** and **19 separate instrumental hue values**. Ten rows have both. The photographic coordinate is twice raw OpenCV H and remains a group/day image proxy. It is not automatically interchangeable with instrumental CIELAB or other instrumental hue definitions. Eleven primary WT observations have optional photographic hue; hue is not required for the main ethylene task. No new masks, photograph measurements or biological labels were created in this audit.

## Synthetic-data handoff

Both real-data tasks pass the existing eight-column scientific input contract. Optional ppm, SD and image fields remain missing where unavailable. The new `observation_noise` adapter operates directly on the current task view and carries the existing series mapping, actual parent observation IDs, publication group, generation settings, generator hash and parent-value/context fingerprint.

Its method is the tabular guide's multiplicative Gaussian-noise idea, restricted here to emission: `new emission = observed emission × (1 + Normal(0, noise_sd))`. Times, temperatures and categories are copied. The default 5% relative SD is a chosen robustness setting, not an experimentally measured tomato error. Zero parents stay zero; no error floor is invented. Any negative draw is clipped and counted in the manifest. These rows are training-only observation-noise scenarios and add zero independent biological observations.

Actual local tests generated and checked a **10,000 × 5** in-memory table: four required predictors plus the emission target. Lineage is stored separately, with one identity per generated row. No bulk synthetic CSV was written. The validator reproduces the declared draws and rejects changed parent values/conditions, altered synthetic values, wrong units, stale generator identity, held-out parents and publication leakage. Small handoff checks also ran for all four WT folds. More synthetic rows do not add publications or validate a noise assumption.

**The protected mechanistic notebooks remain unchanged and are not approved for automatic recalibration to this corrected dataset.** Their legacy cherry emissions are `[0,1,11,29,10]`, and their frozen tomato center/domain is tied to 25°C, air and days 0–9. Their prior executed smoke-test hashes still match, so those unchanged execution checks were reused. The new adapter resolves current-data Gaussian compatibility; it does not silently replace fitted mechanistic parameters or authorize other study conditions. A separately reviewed real-data fit is still needed for that extension.

## Three substantive audit cycles

1. **Scientific accuracy:** reconciled every live row against the source ledger, reread priority Methods/figures, recomputed 65 conversions, checked extreme-value context and retained all original values. No unresolved row was promoted.
2. **Modeling and ML:** found that an unreported cultivar had been treated as a complete categorical feature; made cultivar optional. Defined complete task views and publication holdouts, added current-parent noise lineage and verified the existing synthetic input contract. The legacy mechanistic mismatch remains explicit.
3. **Execution and integrity:** read back every appended native cell, reopened both derived CSVs, exercised all four ML folds and the 10,000-row noise handoff, and ran focused regressions. An initial row-index-name bug was caught before the live write and corrected. The final review added source-ledger hash enforcement and rejects edited or misaligned real rows before generation, with regressions for both.

The final local test total is **44 passing tests**: 14 current-dataset tests, nine existing unit/schema tests, two existing time-domain tests and 19 WT image-integration tests. `final_dataset_tests.log`, `existing_contract_tests.log`, `existing_time_tests.log` and `wt_integration_tests.log` contain actual execution results. No costly mechanistic fit or synthetic-recovery study was rerun for metadata work.

All original master columns A:J were compared before/after and remain unchanged. New columns K:R were checked exactly against the plan using native cell values, preserving hue precision beneath its display format. The three original Google tabs received no writes; their returned values, formatting, notes and links match the previously cached 150-row ranges, with the current source ranges read separately. The first metadata read omitted notes by default; requesting those fields explicitly resolved the apparent difference, without editing any source note.

The 64-file before/after registry shows that original models, synthetic notebooks, image detectors, Excel source editions and earlier audit records remain unchanged. The authority guide is the one documented metadata-guide edit in that registry; the root README now points to the current master and loader. Live Google rendering showed Saved to Drive and the added fields. Existing tall source rows were preserved. `live_hue_columns.png` records that inspection; `original_tabs_integrity.json` and `integrity.json` record preservation checks.

## Access in Python

From the project root, using `.venv`:

```python
from scripts.ethylene_dataset import (
    FEATURES, TARGET, task_view, publication_folds,
    observation_noise, validate_generated,
)

real_data, provenance = task_view("wt_tomato")
X, y = real_data[FEATURES], real_data[TARGET]
fold = publication_folds(provenance)[0]
synthetic_data, lineage, settings = observation_noise(
    real_data, provenance, fold["train_ids"], n=10_000,
)
validate_generated(synthetic_data, lineage, settings, real_data, provenance, fold)
```

Select `task_view("hass_reference")` for the separate reference task. Do not treat optional metadata columns in an exported CSV as automatic predictors. Use held-out real observations for evaluation, and choose any augmentation weight inside training-only model selection.

## Remaining scientific limits

The unresolved 109 rows consist of 55 commercial-tomato graph readings, 19 Never-ripe readings with uncertain background/curve identity and 35 plum readings with uncertain time mapping. They need original evidence before promotion. Accepted graph readings still have digitization uncertainty; photographic hue lacks instrument calibration and exact-individual matching. WT generalization is constrained by four small source groups, and Hass has one primary reference publication. The full master should not be labeled entirely ML-ready or independently validated.

Primary source references checked or reused:

- [Gwanpua, Qian & East (2018)](https://doi.org/10.1016/j.postharvbio.2017.10.002), original paper locally preserved under `papers/ethylene_modeling/`.
- [Eaks (1983)](https://www.avocadosource.com/Journals/HortScience/HortSci_1983_18_PG_235-237.pdf), Methods and Figure 4 for direct-20°C fruit.
- [Yokotani et al. (2009)](https://doi.org/10.1093/jxb/erp185), untreated WT Figure 5 and Methods.
- [Wang et al. (2017)](https://www.nature.com/articles/s41598-017-16851-y), cherry control Figure 2 and post-control clock.
- [Mitalo et al. (2023)](https://doi.org/10.3389/fpls.2023.1227349), untreated 20°C Micro-Tom Figure 1D.
- [Salas-Sanjuán et al. (2023)](https://doi.org/10.3390/foods12061197), open-box Rojito control, Methods and Figure 2.

The supplied augmentation guide supports generic multiplicative noise, not a measured 2% or 5% tomato error. The supplied mechanistic-ML review supports explicit calibration/identifiability and experimental-data limits, not treating model-generated trajectories as independent measured fruit. Their local text indexes and hashes are recorded in `cached_source_index.json`.
