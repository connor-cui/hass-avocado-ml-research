# Enablers for the next Hass/tomato methods: out-of-study data, proper scores and baselines, and laptop compute (brief sub-question 5)

AI-written (Claude), 6 Dec 2026, for `docs/hass_method_search_brief.md` sub-question 5. This builds on these notes and does not repeat them:
- `research_notes/Small data hybrid ethylene ML/new_data_and_external_validation.md` (round-2 Hass leads R2-01 to R2-05; Bf/Af, APZ, external-validation design);
- `research_notes/Hass ML methods audit/postharvest_field.md` Q5 (Shepard figshare, Rodríguez Mendeley, Nguyen RDR, Senge Zenodo, Appolloni, de Sousa, Felicioni, Falagán, WUR GreenCHAINge);
- `research_grade_standards.md` sections 4 and 7 and the audit report (sbibm/C2ST, SBC limits, TARP, L-C2ST, Nadeau-Bengio, persistence).

Items from those notes appear below only where this pass added new facts (for example, the Shepard file list).

**Verification labels.**
- **full text**: the body was read, as HTML, Europe PMC XML, or text extracted from a PDF.
- **abstract**: an abstract or a repository or registry record.
- **search-level**: search snippets only; re-check before quoting.
- **package metadata**: the PyPI JSON API or the repository source, read 6 Dec 2026.
- **measured here**: run on this laptop on 6 Dec 2026.

No data files or PDFs were saved into the project. Two PDFs were fetched into the session's tool-results cache only.

---

## Q1. Which public or digitizable Hass/avocado and tomato time series could test the candidate methods out-of-study?

### Takeaway
No new open repository holds a multi-temperature ethylene time series for Hass or tomato. The usable new material is open-access figures and tables that must be digitized. The most valuable for testing methods are:
- **Eaks 1978:** Hass respiration and ethylene at 20, 25, 30, 35 and 40 °C. Above the 2c training range and a natural misspecification test.
- **Olivares/Defilippi 2022:** Hass with 1-MCP at 0, 7, 14 and 21 d of 5 °C storage, then ripened at 20 °C. Ethylene, respiration, firmness and colour; a storage-history and receptor-block test.
- **Albornoz 2019:** cherry tomato stored at 2.5, 5 and 12.5 °C, then moved to 20 °C. Daily ethylene, CO2 and hue; a discontinuous-storage-history test.
- **Ciptaningtyas 2022:** per-fruit daily CIE a* for three tomato cultivars at 12, 15, 20, 25 and 30 °C. A held-out-temperature test for colour kinetics.
- **Sibeko 2024:** Hass ripened at 16, 21 and 25 °C after 28 d at 5.5 °C. A colour and firmness check.

The project's own master already holds 3 avocado and 16 tomato studies, but only 1 avocado and 4 tomato series are "Primary".

### Cited Findings

**What the project already holds (project files, read-only).**
- `scripts/ethylene_dataset.py` loads a hash-pinned snapshot of the "Integrated Data" master: 536 observations, with a manifest at `data/metadata/verified_ethylene_dataset.json`. It refuses to load if any of four files' SHA-256 values has changed.
  - Task views take `eligibility == 'Primary'` and `verification_status == 'Accepted numerical observation'` only.
  - `publication_folds()` keeps every series from one publication together.
  - Synthetic rows must carry `data_origin` other than `digitized_real` or `author_reported_real`, so they cannot pass as measured. — [ethylene_dataset.py](../../scripts/ethylene_dataset.py)
- **Avocado (all cv. Hass), from `row_metadata.json`.**
  - **Gwanpua 2018** (doi 10.1016/j.postharvbio.2017.10.002): 11 series, 65 observations, 5/10/20 °C, "Conditional". Independent manual pixel digitization, ±3 px.
  - **Eaks 1983** (HortScience 18:235–237): 7 series, 69 observations, 20 °C. One "Primary", four "Conditional", two "Limited-use". Tolerance "±10 µL/kg/h (coarse legacy scan; near-baseline zeros are resolution-limited)". This is the Study 2c test set.
  - **Mena-Chacon 2025:** 6 series × 1 observation, from a raw table.
  - — [row_metadata.json](../../results/dataset_audit/20261029_final/row_metadata.json)
- **Tomato.** 16 studies.
  - "Primary" holds only 4 single series, 27 observations: Sci Rep 2017 (doi 10.1038/s41598-017-16851-y, 25 °C); Foods 2023 'Rojito' (doi 10.3390/foods12061197, 20 °C); JXB 2009 Ailsa Craig (doi 10.1093/jxb/erp185, 24 °C, 12 obs); Front Plant Sci 2023 Micro-Tom (doi 10.3389/fpls.2023.1227349, 20 °C).
  - Most multi-series Ailsa Craig material is "Limited-use" with temperature unrecorded: IJMS 2022 23:10788 with 9 series across 7 genotypes, and PMC7154718 with 8 series.
  - Recorded digitization tolerances range from ±0.001 to ±1 µL/kg/h. — [row_metadata.json](../../results/dataset_audit/20261029_final/row_metadata.json)
- **Other species** (cucumber, mango, orange, papaya, plum) are "Limited-use" or "Excluded". They are not usable as Hass or tomato tests. — [row_metadata.json](../../results/dataset_audit/20261029_final/row_metadata.json)

**New Hass/avocado candidates.**
- **Eaks (1978), "Ripening, respiration, and ethylene production of 'Hass' avocado fruits at 20 to 40 C", J. Amer. Soc. Hort. Sci. 103:576–578** (volume and pages from the avocadosource file path). Search-level; the PDF is an image scan and its text could not be extracted.
  - Climacteric respiration at 20, 25, 30 and 35 °C, with the maximum rising with temperature. Only declining respiration at 40 °C.
  - Ethylene output fell as temperature rose, with essentially none at 40 °C.
  - Fruit held up to 2 d at 40 °C resumed ripening at 20 °C.
  - Exogenous ethylene or propylene hastened ripening up to 35 °C.
  - Figures only; must be digitized.
  - — [avocadosource PDF](https://www.avocadosource.com/Journals/ASHS/ASHS_1978_103_PG_576-578.pdf); [scilit record](https://scilit.com/publications/076cb0961fd87cb1bf20bdf01ab57777)
- **Olivares, García-Rojas, Ulloa, Riveros, Pedreschi, Campos-Vargas, Meneses & Defilippi (2022), Plants 11(13):1781, doi 10.3390/plants11131781, CC BY 4.0.** Full text via Europe PMC.
  - Design: Chilean Hass from two seasons (2017/18 and 2018/19), two dry-matter classes (about 20–23 % and above 27 %).
  - Treatment: 1-MCP 300 ppb for 12 h, applied at harvest or after 7, 14 or 21 d at 5 °C. Storage lasted 35 d at 5 °C, then fruit ripened at 20 °C.
  - Measured: ethylene (µL kg⁻¹ h⁻¹, GC) and respiration (mL CO₂ kg⁻¹ h⁻¹) on 10 fruit per treatment; firmness (N) on 5; skin colour on a 1–5 scale.
  - Data are in Figs. 1–7 and Table 1. The Data Availability Statement says "not applicable".
  - The text is internally inconsistent: ready-to-eat is 10–20 N in the Results but below 8.9 N in the Methods.
  - — [Europe PMC full text PMC9269533](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9269533/fullTextXML)
- **Sibeko, Shikwambana & Mathaba (2024), Hort. Sci. (Prague) 51(2):152–159, doi 10.17221/72/2023-HORTSCI, CC BY-NC 4.0.** Methods read in full from the PDF text.
  - Early-season South African Hass, 28 d at 5.5 °C, then ripened at 16, 21 or 25 °C until fully ripe.
  - Quality measured every 2 d, completely randomised design with 3 replicates.
  - The focus is exocarp colour and pigments; whether ethylene was measured was not confirmed in the part read.
  - — [PDF](https://hortsci.agriculturejournals.cz/pdfs/hor/2024/02/07.pdf)
- **Arpaia, Collin, Sievert & Obenland (2018), PBT 140:76–84.** Search-level only.
  - Hass ripened at 15–25 °C, with 24 h exposures at 25 °C or above before ripening, with and without ethylene.
  - Below 20 °C ripening was slightly slower; at 25 °C or above ripening was inhibited.
  - Full text not opened (DOI not retrieved). — [UC ANR summary](https://ucanr.edu/node/100482)
- **Eaks (1966), California Avocado Society Yearbook 50:128–133.** Search-level. 100 ppm ethylene at 68 °F (20 °C). No respiratory response in the first 6 h. Late-season Hass ripened in 6 d, early-season in 10 d. — [avocadosource PDF](https://www.avocadosource.com/CAS_Yearbooks/CAS_50_1966/CAS_1966_PG_128_133.pdf)
- **Shepard figshare supplement (new detail beyond pass 1).** Metadata only.
  - Files: one XLSX (208.7 KB), one PDF (2.0 MB) and four DOCX. Published 10 Sep 2024, CC BY 4.0.
  - The description implies set time points (14/21/28 d storage, "at removal", "at the ripe stage"), not daily series.
  - — [figshare API record](https://api.figshare.com/v2/articles/26977495)
- **Third-party re-tabulations on Zenodo (2026).** Abstract.
  - L. M. Tabares Franco deposited machine-readable tables taken from published papers. Examples: Hass weight loss at 5, 7 and 9 °C over 20 d, from Benítez et al. 2021 (doi 10.18684/bsaa.v19.n2.2021.1490), CC BY-NC-ND 4.0, issued 3 Dec 2026, n not stated; and a Mena-Chacon 2025 ethylene/vascular-browning table.
  - These are secondary transcriptions, not author data, and the depositor's other records are about dairy and maize costs.
  - — [DataCite record zenodo.24809432](https://api.datacite.org/dois/10.5281/zenodo.24809432); [DataCite search](https://api.datacite.org/dois?query=(tomato%20OR%20avocado)%20AND%20(ethylene%20OR%20respiration%20OR%20ripening)&resource-type-id=dataset&page[size]=50)

**New tomato candidates.**
- **Albornoz, Cantwell, Zhang & Beckles (2019), Sci. Rep. 9:2795, doi 10.1038/s41598-019-38877-0, CC BY 4.0.** Full text via Europe PMC.
  - cv. Sungold cherry tomato at breaker, stored at 2.5, 5 or 12.5 °C for up to 3 weeks. A quarter of the fruit moved to 20 °C after 1, 2 and 3 weeks.
  - CO₂ and ethylene measured daily on 6 biological replicates of 30 fruit per temperature. Reported relative to control in the excerpt read, so absolute units must be checked in the figures or supplement.
  - Hue angle on 12 fruit per time point.
  - Data: figures plus a supplementary DOCX; "available upon request".
  - — [Europe PMC full text PMC6391400](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6391400/fullTextXML)
- **Ciptaningtyas, Benyakart, Umehara, Johkan, Nakamura, Nagata, Orikasa, Thammawong & Shiina (2022), Sci. Rep. 12:8241, doi 10.1038/s41598-022-12219-z, CC BY, PMC9114344.** Full text via Europe PMC.
  - Cultivars Miracle, Rei-getsu and Momotaro York, 5 fruit per cultivar per temperature, at 12, 15, 20, 25 and 30 °C.
  - CIE a* recorded every 24 h until fully ripe (about 10–39 d). Ethylene was **not** measured.
  - Per-fruit curves in Fig. 1; fitted sigmoid parameters in Table 1; days to USDA stages in Table 2.
  - — [Europe PMC full text](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9114344/fullTextXML)
- **Li, Huang, Zhang & Zhao (2025), Foods 14(6):1002, doi 10.3390/foods14061002.** Abstract. cv. Shangjiao No.2 at 4, 14 and 24 °C for 0–15 d. Colour, softening and water loss; no ethylene or respiration in the abstract. — [Europe PMC record](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=PMCID:PMC8464437%20OR%20PMCID:PMC11941398%20OR%20PMCID:PMC5775087&resultType=core&format=json)
- **Giuggioli, Chiaberto & da Silva (2021), Int. J. Food Sci. 2021:6621449, doi 10.1155/2021/6621449.** Abstract. Ethylene-treated ready-to-eat Hass at about 8 and 17 °C for up to 96 h. Firmness ("pulp hardness") and colour. — [same Europe PMC record](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=PMCID:PMC8464437%20OR%20PMCID:PMC11941398%20OR%20PMCID:PMC5775087&resultType=core&format=json)
- **No Ailsa Craig colour-plus-ethylene time series at several temperatures was found** in Zenodo, DataCite or web search. The closest open repository is the already-noted Nguyen 2025 KU Leuven RDR set. — [search record](https://data.mendeley.com/datasets/vkkw8gsvdg/2) (a "Color Biogenesis of Tomatoes" heat-stress set, not postharvest)

### Inferences
- **Each new set tests a different method family:**

  | Dataset | Tests | Why |
  |---|---|---|
  | Eaks 1978 (20–40 °C) | Misspecification detection (sbi `calc_misspecification_logprob`), GP/latent-force discrepancy | Ethylene inhibition above about 30 °C cannot be produced by an Arrhenius-only Gwanpua rate. Fit or emulate at 20–25 °C, predict 30–35 °C, and require OOD flags at 40 °C |
  | Olivares 2022 (1-MCP at 0/7/14/21 d of 5 °C) | Event or controlled ODEs, neural CDEs, design-conditioned NPE (2c-style) | Discontinuous storage histories plus a receptor block. The block needs a model extension, a 1-MCP input; flag that as a new pathway the AGENTS rules would require justifying |
  | Albornoz 2019 (2.5/5/12.5 → 20 °C) | Tomato storage-history transfer and chilling misspecification | Same history structure, tomato side |
  | Ciptaningtyas 2022 (5 temperatures, per-fruit a*) | Held-out-temperature test of the hue/colour module with an Ea prior | The test the audit said the current tomato data cannot supply. Colour only, no ethylene |

- Eaks 1978 and Eaks 1983 come from the same author and lab, but they are different studies. Under `publication_folds` they are separate publications. A "lab-held-out" claim should still group them as one lab.
- Mean curves from n = 3–10 fruit per point are the realistic unit. Ciptaningtyas is the only new source with per-fruit curves (5 per cell), so it is the only one where between-fruit spread (biological age) can be scored.

### Gaps
- Not found: author-deposited raw Hass ethylene time series at several temperatures (repository searches as in pass 1, plus DataCite again).
- Eaks 1978 full text was not readable here (the image-only PDF needs OCR). n per treatment, sampling days and units are unverified.
- Arpaia 2018 full text, Benítez 2021 and the Albornoz supplement were not opened. Absolute ethylene units in Albornoz are unverified.
- Hopkirk, Hershkovitz, Adato & Gazit, Zauberman and Biale & Young were searched only indirectly (one combined search), and nothing usable surfaced. A targeted avocadosource/ASHS sweep remains to do.

---

## Q2. What digitization error should be propagated, and how do papers report it?

### Takeaway
Validation studies of WebPlotDigitizer report excellent agreement between coders (ICC > 0.95) but non-trivial error against the true values. For one continuous outcome the error reached up to about 30 %. Rely on each figure's resolution-based tolerance, which the project ledger already records per series, and not on a generic tool accuracy. Propagate it as an extra error term and run a sensitivity analysis.

### Cited Findings
- **Burda, O'Connor, Webber, Redmond & Perdue (2017), Res. Synth. Methods 8(3):258–262, doi 10.1002/jrsm.1232.** Abstract.
  - WebPlotDigitizer on two figures. Percent difference from the true data was 0.23–30.35 % for a continuous outcome and 0.22–8.92 % for an event rate.
  - ICC above 0.95 for both figures.
  - The authors recommend transparency and sensitivity analyses. — [Europe PMC record](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:27760807%20OR%20EXT_ID:28268241%20OR%20EXT_ID:26780258&resultType=core&format=json)
- **Drevon, Fursa & Malcolm (2017), Behav. Modif. 41(2):323–339, doi 10.1177/0145445516673998.** Abstract. Two coders extracted 3,596 points from 168 series in 36 single-case graphs, with "high" reliability and validity. — [same record](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:27760807%20OR%20EXT_ID:28268241%20OR%20EXT_ID:26780258&resultType=core&format=json)
- **Jelicic Kadic, Vucic, Dosenovic, Sapunar & Puljak (2016), J. Clin. Epidemiol. 74:119–123, doi 10.1016/j.jclinepi.2016.01.002.** Abstract.
  - Software extraction was 47 % faster than manual.
  - Agreement between raters: 53.5 % software vs 51 % manual.
  - Agreement with the original data: 75 vs 66 % for rater 1 and 73 vs 69 % for rater 2. — [same record](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:27760807%20OR%20EXT_ID:28268241%20OR%20EXT_ID:26780258&resultType=core&format=json)
- **Pick, Nakagawa & Noble (2019), Methods Ecol. Evol., `metaDigitise` (R).** Search-level. It stores the calibration data for each figure so a digitization can be re-plotted and corrected. No independent accuracy test was found in what was read. A 2023 follow-up (Ivimey-Cook et al., Res. Synth. Methods 14(6):911–915) gives reproducibility advice. — [CRAN README](https://search.r-project.org/CRAN/packages/metaDigitise/readme/README.html)
- **The project ledger already records per-series tolerances.** Examples:
  - ±3 image pixels for Gwanpua 2018 (independent manual pixel digitization);
  - ±10 µL/kg/h for the coarse Eaks 1983 scan, where near-baseline zeros are resolution-limited;
  - ±0.001–±1 µL/kg/h for the tomato figures.

  — [row_metadata.json, `digitization_tolerance`](../../results/dataset_audit/20261029_final/row_metadata.json)

### Inferences
- **Treat a stated ±tol as uniform reading error (SD = tol/√3)** and add it in quadrature to the observation-noise SD in every likelihood or score. For Eaks 1983 that is about 5.8 µL/kg/h, which is large next to pre-climacteric rates. On a log(efflux + 0.01) scale the error is heteroscedastic, so propagate it on the linear scale or transform it with the delta method. This is a modelling choice and not taken from a source.
- **Burda's 30 % worst case is for a complex figure, not a tool constant.** The tolerance per figure (pixel resolution × axis scale) is the defensible number. Report it in a "data/missingness" table (REFORMS item 4).
- **Pre-register a sensitivity check** following Burda's advice: rescore with tolerance multipliers of 0, 1 and 2. Conclusions should not flip.
- **Re-digitize independently.** Run a second, blinded digitization of any new figure (as was done for Gwanpua 2018). Report the agreement between digitizations (ICC or mean absolute difference) as the empirical tolerance when it exceeds the resolution bound.
- **Watch the log score near zero.** It is local, so it explodes when a near-zero digitized value meets a sharp predictive density. Treat resolution-limited zeros as left-censored (below the tolerance) rather than exact zeros.

### Gaps
- No study was found that measures WebPlotDigitizer error on line plots of time series in plant or food science specifically. The cited validations are on clinical and single-case graphs.
- Burda's full text (which figure types produced the 30 % error) was not read.

---

## Q3. Which proper scores, two-sample metrics and baselines does each kind of method need, and which light Python implementations exist?

### Takeaway
Use these scores:
- **Per time point:** CRPS as the primary score, plus the interval score and coverage.
- **Whole trajectories:** energy score with the variogram score (p = 0.5) alongside, because the energy score is weak at detecting wrong correlations.
- **Posteriors:** C2ST against a converged reference, plus SBC, coverage and TARP.
- **Out-of-distribution checks:** the misspecification tests built into `sbi`.

`scoringrules` (0.12.0, numpy/scipy only) covers every forecast score above, including the interval score. `sbi` 0.28 ships SBC, expected coverage, TARP, L-C2ST, misspecification tests and in-package MC-ABC/SMC-ABC baselines.

### Cited Findings
- **Definitions** (Gneiting & Raftery 2007, JASA 102(477):359–378, doi 10.1198/016214506000001437; full text, positively oriented scores; PDF text extracted):
  - CRPS(F, x) = ½E|X − X′| − E|X − x| (eq. 21), with a closed form for the Gaussian.
  - Energy score ES(P, x) = ½E‖X − X′‖^β − E‖X − x‖^β for β ∈ (0, 2). It is strictly proper and reduces to the CRPS at β = 1, m = 1 (eq. 22). At β = 2 it is only proper, because it depends on the mean alone (eq. 23).
  - Negatively oriented interval score: S_α(l, u; x) = (u − l) + (2/α)(l − x)1{x < l} + (2/α)(x − u)1{x > u} (eq. 43).
  - Every proper *local* score is equivalent to the log score (Bernardo 1979, as discussed there).
  - **Skill scores of the form (8) are "generally improper"** and only asymptotically proper with many forecasts.

  — [Gneiting & Raftery JASA PDF](https://sites.stat.washington.edu/raftery/Research/PDF/Gneiting2007jasa.pdf)
- **Energy score caveats.**
  - The claim that the energy score discriminates poorly on misspecified correlation traces to Pinson & Tastu (2013) — [search-level, as cited in arXiv:2101.12693](https://arxiv.org/abs/2101.12693).
  - Alexander, Coulon, Han & Meng (2021, arXiv:2101.12693; abstract) found the variogram score with p = 0.5 outperformed the energy score and other variogram scores — [arXiv](https://arxiv.org/abs/2101.12693).
  - Ziel & Berk (2019, arXiv:1910.07325; abstract) contest this, finding the energy score "performs comparably well" including on dependence errors — [arXiv](https://arxiv.org/abs/1910.07325).
  - Marcotte, Zantedeschi, Drouin & Chapados (ICML 2023, arXiv:2304.09836; abstract) show that propriety in expectation does not guarantee finite-sample discrimination. They map each score's "region of reliability" by power analysis and call common multivariate evaluation practice critically flawed — [arXiv](https://arxiv.org/abs/2304.09836).
  - Bjerregård, Møller & Madsen (2021), Energy and AI 4:100058 (search-level): a practical tutorial applying the log score, CRPS and variogram score to AR, SDE and wind cases — [DOAJ](https://doaj.org/article/610e2e907dc247d8a3d6b6dc4d840ccc).
- **`scoringrules` 0.12.0** (package metadata and source).
  - Released 8 Nov 2026, Apache-2.0. Requires Python ≥ 3.12, numpy ≥ 2.0, scipy ≥ 1.14 and array-api-compat. numba, jax and torch backends are optional.
  - Exports `crps_ensemble` (estimators `qd` by default, `nrg`, `fair`, `pwm`, `int`, `akr`, `akr_circperm`), `crps_normal`, `crps_lognormal`, `crps_mixnorm`, `crps_quantile`, `logs_normal`/`logs_mixnorm`/`logs_ensemble`, `interval_score`, `weighted_interval_score`, `es_ensemble`, `vs_ensemble`, threshold-weighted `twcrps_ensemble`/`twes_ensemble`, `dssmv_ensemble` and Gaussian kernel scores.
  - Suggested citation: Zanetta & Allen 2024.
  - — [PyPI JSON](https://pypi.org/pypi/scoringrules/json); [`__init__.py`](https://raw.githubusercontent.com/frazane/scoringrules/main/scoringrules/__init__.py); [`_crps.py`](https://raw.githubusercontent.com/frazane/scoringrules/main/scoringrules/_crps.py); [GitHub](https://github.com/frazane/scoringrules)
- **`properscoring` 0.1** (package metadata). One release, 12 Nov 2015. Provides only `crps_ensemble`, `crps_gaussian`, `crps_quadrature`, `brier_score` and `threshold_brier_score`. Effectively unmaintained. — [PyPI JSON](https://pypi.org/pypi/properscoring/json)
- **`sbi` diagnostics** (documentation):
  - how-to guides for SBC, expected coverage, TARP, L-C2ST and a diagnostic chooser;
  - `calc_misspecification_logprob()`: an unconditional density estimator on `x_train`, returning a p-value;
  - `calc_misspecification_mmd()`: an MMD test in embedding space, with 1,000 shuffles by default, so the smallest p-value is about 0.001.

  — [sbi how-to index](https://sbi.readthedocs.io/en/latest/how_to_guide.html); [misspecification guide](https://sbi.readthedocs.io/en/latest/how_to_guide/18_model_misspecification.html)
- **`sbi` contains `inference/abc/mcabc.py` and `smcabc.py`** (repository listing), so rejection ABC and SMC-ABC baselines run in the same environment as NPE. — [GitHub API listing](https://api.github.com/repos/sbi-dev/sbi/contents/sbi/inference/abc)
- **Naive forecasting benchmarks** (Hyndman & Athanasopoulos, *Forecasting: Principles and Practice*, 3rd ed., per the URL path; full text of §5.2):
  - mean; naïve (last value); seasonal naïve; drift (ŷ = y_T + h(y_T − y_1)/(T − 1)).
  - A new method that does not beat them "is not worth considering".

  — [fpp3 §5.2](https://otexts.com/fpp3/simple-methods.html)

### Inferences
- **Score menu by output type.** All metrics are run fold-honestly on real held-out series; synthetic-recovery scores are reported separately.

  | Output | Primary score | Secondary | Library call |
  |---|---|---|---|
  | Predictive samples at each reading (3b, tomato LOLO, forecast-after-k-readings, GP, UDE ensembles) | CRPS on the analysis scale, averaged per series then over series | 50/90 % interval score with α = 0.5/0.1; one-sided coverage; log score only with censoring for resolution-limited zeros | `crps_ensemble(..., estimator="fair")` for small ensembles; `interval_score`; `logs_ensemble` or `logs_normal` |
  | Whole-trajectory samples (event or neural CDE, design-conditioned forecasts, storage-history transfer) | Energy score (β = 1) | Variogram score p = 0.5 (dependence across time); CRPS per time point to locate failures; DSS on a few summary features (peak day, peak height) | `es_ensemble`, `vs_ensemble(p=0.5)`, `dssmv_ensemble` |
  | Posterior vs reference (NPE variants, hierarchical NPE, emulator-MCMC) | C2ST (reference must be converged first; audit item 9) | SBC with a data-dependent test quantity, TARP, expected coverage, contraction, L-C2ST at each real observation | sbi diagnostics; C2ST is a short scikit-learn classifier |
  | Real observation in or out of the simulator's range (all SBI and emulator studies, Eaks 1978 at 35–40 °C) | `calc_misspecification_logprob` p-value | `calc_misspecification_mmd` | sbi |
  | Timing endpoints (peak day, days to ripe) | Absolute error with a paired bootstrap | Ross Bf/Af (round-2 notes) | numpy |

- **Report raw score differences with paired intervals, not skill-score ratios.** With 5–10 series a skill ratio is not proper (Gneiting & Raftery's caveat). The paired-interval machinery is already in the audit.
- **Baselines.** The cheapest strong baseline per family, to be named in each hashed protocol:

  | Family | Baseline |
  |---|---|
  | Forecasting after k readings | Naïve (persistence), drift, and "published Gwanpua parameters restarted at reading k" |
  | Full-curve prediction for a new condition | Published parameters (no refit) and fold-refit mechanism; GP on (time, temperature, ethylene) inputs, already the project's hardest baseline in Study 1 |
  | SBI | Rejection ABC or SMC-ABC from `sbi` at the same simulation budget, plus exact MCMC as the reference |
  | Hierarchical | Complete pooling (one shared parameter vector) and no pooling |
  | Transfer (Hass → tomato) | Tomato-only fit with a vague Ea prior, so the informative-prior arm must beat no-transfer on held-out-temperature CRPS |
  | Discrepancy or UDE hybrids | The bare mechanistic model with an inflated noise SD (same number of extra variance parameters), so the hybrid must beat a cheaper widening of uncertainty |

- **Small-sample caution.** With fewer than about 10 test series, energy- and variogram-score differences may be inside Marcotte et al.'s unreliable region. A cheap power check is worthwhile: simulate from the fitted model, perturb one feature (peak time ±1 d), and count how often each score ranks the truth first. Run it before choosing the primary multivariate score.

### Gaps
- The scoringrules documentation page on CRPS estimators did not load (404). Which estimator is unbiased for small ensembles (the "fair" estimator, usually attributed to Ferro 2014) was not verified from a primary source here.
- Whether `sbi` 0.28 exposes a ready-made C2ST function (historically from sbibm) was not verified. A scikit-learn implementation is trivial.
- Pinson & Tastu (2013) and the Bjerregård full text were not opened.

---

## Q4. What do the main libraries cost on this laptop (CPU, about 1–2 GB free, Windows, Python 3.12), and do they install without Julia?

### Takeaway
Everything needed installs as pure-Python wheels on top of the PyTorch CPU build already present (`.venv_dl`: torch 2.15.0+cpu, numpy 2.2.6, scipy 1.15.3, Python 3.12.10). None needs Julia.

Measured here:
- importing torch takes a working set of about **230 MB**;
- a 120,000 × 100 float32 training set plus a small MLP epoch reaches about **356 MB**.

So NPE, ensembles, torchdiffeq UDEs and GPyTorch on n ≤ 1,000 fit in 1 GB, one job at a time.

Constraints by package:
- **BayesFlow 2.1.1** needs numpy ≥ 2.5.1 and pandas ≥ 3.0.5, so it needs a separate venv.
- **JAX/NumPyro** have Windows CPU wheels for cp312 (jaxlib about 70 MB) but are untested here.
- **torchcde** is a 2021 prototype whose author recommends Diffrax (JAX) instead.
- **pyabc** pulls in redis, distributed and SQLAlchemy; use `sbi`'s ABC.

### Cited Findings
- **Measured here** (6 Dec 2026, `.venv_dl`; process working set from Win32 `GetProcessMemoryInfo`, while the Study 2c simulation bank ran with 2 workers and about 2.4 GB physical RAM was free out of 15.8 GB):

  | Step | Working set (MB) | Private commit (MB) |
  |---|---|---|
  | Bare Python | 14 | 6 |
  | After numpy + scipy | 72 | 883 |
  | After `import torch` (4.1 s) | 230 | 1,036 |
  | Plus 120,000 × 60 inputs and 120,000 × 40 targets (float32) | 350 | 1,206 |
  | One Adam epoch of a 60-128-128-40 MLP, batch 512, 2 threads (0.7 s) | 356 | 1,214 |

  Script: scratchpad `memprobe.py` (not in the project). Machine totals from `systeminfo`.
- An independent forum report puts resident memory after `import torch` at about 190 MB on CPU vs about 982 MB on a CUDA machine. Search-level. — [PyTorch forum](https://discuss.pytorch.org/t/import-torch-without-cuda-support/117484/3)
- **`sbi` 0.28.0** (5 Dec 2026). Python ≥ 3.11, pure wheel, Apache-2.0. Requires torch ≥ 2.5, nflows ≥ 0.14, zuko ≥ 1.3, skorch, scikit-learn, tensorboard, matplotlib, pillow, joblib, tqdm. pymc and pyro are optional. — [PyPI JSON](https://pypi.org/pypi/sbi/json)
- **BayesFlow 2.1.1** (24 Nov 2026). Python ≥ 3.12, < 3.14, pure wheel, MIT.
  - Requires keras ≥ 3.15, numpy ≥ 2.5.1, pandas ≥ 3.0.5, scipy ≥ 1.18, matplotlib ≥ 3.11.1, seaborn, sympy, networkx.
  - Backend selected with `KERAS_BACKEND` set before import; JAX is recommended as fastest; PyTorch is supported.
  - — [PyPI JSON](https://pypi.org/pypi/bayesflow/json)
  - Search-level: with the torch backend BayesFlow disables `torch.autograd` by default "to prevent excessive memory usage". — [PyPI page](https://pypi.org/project/bayesflow/)
- **JAX 0.12.1** (18 Nov 2026). Python ≥ 3.12, numpy ≥ 2.2, scipy ≥ 1.15. The platform table lists CPU on Windows x86_64 as supported via `pip install -U jax`.
  - jaxlib 0.11.2 has `cp312-win_amd64` wheels of about 70 MB. The 0.12.1 file list was truncated.
  - — [jax PyPI JSON](https://pypi.org/pypi/jax/json); [jaxlib PyPI JSON](https://pypi.org/pypi/jaxlib/json)
- **NumPyro 0.22.0** (18 Sep 2026). Python ≥ 3.11, pure wheel. Requires jax ≥ 0.7, jaxlib ≥ 0.7, multipledispatch, numpy, tqdm. — [PyPI JSON](https://pypi.org/pypi/numpyro/json)
- **PySINDy 2.1.0** (8 Jan 2026). Python ≥ 3.10, pure wheel of about 123 KB. Requires numpy ≥ 2.0, scikit-learn, scipy and `derivative`.
  - Extras: `cvxpy` (SR3), `miosr` (commercial Gurobi licence), `sbr` (numpyro + jax).
  - No Julia. — [PyPI JSON](https://pypi.org/pypi/pysindy/json)
- **torchdiffeq 0.2.5** (21 Nov 2024). Requires torch ≥ 1.5 and scipy ≥ 1.4; pure wheel. — [PyPI JSON](https://pypi.org/pypi/torchdiffeq/json)
- **torchcde 0.2.5** (17 Oct 2021). Requires torch ≥ 1.7, torchdiffeq ≥ 0.2 and torchsde ≥ 0.2.5; logsignatures need Signatory installed separately.
  - The README calls it a research prototype and recommends Diffrax "for any new projects". 15 open issues.
  - — [PyPI JSON](https://pypi.org/pypi/torchcde/json); [GitHub README](https://github.com/patrick-kidger/torchcde)
- **GPyTorch 1.15.2** (28 Feb 2026). Python ≥ 3.10, pure wheel. Requires linear_operator ≥ 0.6.1, scipy, scikit-learn and mpmath ≤ 1.3. — [PyPI JSON](https://pypi.org/pypi/gpytorch/json)
- **pyabc 0.13.1** (28 Oct 2026). Python ≥ 3.11, pure wheel. Required dependencies include redis, distributed, sqlalchemy, gitpython, ipykernel, click and cloudpickle. Windows is not mentioned. — [PyPI JSON](https://pypi.org/pypi/pyabc/json)
- **Project environment facts.**
  - `requirements.txt` pins numpy 2.2.6, pandas 2.2.3 and scipy 1.15.3 for the notebooks.
  - `.venv_dl` (Python 3.12.10) has torch 2.15.0+cpu, numpy 2.2.6 and scipy 1.15.3. None of sbi, jax, numpyro, pysindy, gpytorch, torchdiffeq, torchcde, scoringrules, properscoring, bayesflow or scikit-learn is installed there.
  - STATUS says "heavy jobs one at a time, the machine has about 1 GB free".

  — [requirements.txt](../../requirements.txt); [hass_direct_ml_STATUS.md](../../docs/hass_direct_ml_STATUS.md)

### Inferences
- **Compatibility with `.venv_dl` (numpy 2.2.6, scipy 1.15.3):**
  - Installable as-is: `scoringrules`, `sbi`, PySINDy, torchdiffeq, GPyTorch. Their numpy/scipy floors are at or below the current pins; scikit-learn will be added.
  - JAX 0.12.1 needs numpy ≥ 2.2 and scipy ≥ 1.15, so it is also compatible. Put it in a **separate** venv anyway so a failed jaxlib install cannot break the working PyTorch setup.
  - BayesFlow 2.1.1's numpy ≥ 2.5.1 / pandas ≥ 3.0.5 floors would force upgrades that break the project's notebook pins. Use a third venv, or prefer `sbi`, which covers NPE, ensembles and diagnostics in PyTorch.
- **RAM.**
  - torch's fixed cost is about 230 MB. Budget about 0.4 GB per NPE/MDN training job on the existing 120k–250k simulation banks: 250k × 100 float32 ≈ 100 MB of data, plus network and optimizer under 50 MB.
  - Deep ensembles should be trained **sequentially**, not in parallel processes, or each process pays the torch import again.
  - Private commit (about 1.0–1.2 GB) is far above the working set, because OpenBLAS/MKL reserve buffers per thread. Setting `OMP_NUM_THREADS`/`OPENBLAS_NUM_THREADS` to 2 should lower it if the pagefile is small. This is not measured here.
- **Running alongside Study 2c.** The 2c simulation bank occupies 2 workers. With about 2.4 GB free during this measurement, one extra torch job of about 0.4 GB, or a pure numpy/scipy scoring script of about 0.1 GB, can run alongside it. Two extra torch jobs probably cannot.
- **Cost by library** (inference from the package and measured facts above, not benchmarks):

  | Library | Use here | Expected RAM / time on this laptop | Install risk |
  |---|---|---|---|
  | sbi (NPE, MDN/flows, ABC, diagnostics) | 2c follow-ups, ensembles, balanced NPE, ABC baseline | About 0.3–0.5 GB; minutes per network at 120k sims with 2 threads, extrapolating from 0.7 s per epoch for a similar MLP | Low (pure Python on the existing torch) |
  | BayesFlow 2 (torch backend) | Amortized hierarchical or multilevel NPE if sbi lacks it | Unknown; Keras plus torch is likely above 0.5 GB | Medium (separate venv; numpy/pandas floors) |
  | NumPyro/JAX (NUTS) | Study 3b, tomato hierarchical Bayes | XLA compile overhead; RAM unmeasured | Medium (Windows CPU supported but untested here); PyTorch fallback is MALA/HMC by hand or Pyro (sbi's optional extra) |
  | PySINDy | E-SINDy, SINDy-PI inside folds | Under 0.2 GB, seconds | Low (avoid the `miosr` extra; `cvxpy` optional) |
  | torchdiffeq | UDEs, neural ODEs, event handling | About 0.3 GB; adjoint or direct backprop through about 26 daily points is cheap | Low |
  | torchcde | Neural CDEs for storage histories | About 0.3 GB | Medium (2021, unmaintained; the author recommends Diffrax, which is JAX). A hand-written CDE on torchdiffeq (linear interpolation of the control path) is a few dozen lines |
  | GPyTorch | GP baseline, multi-task GP, latent-force surrogate | Exact GP is O(n²) memory; trivial for n ≤ 1,000 observations | Low |
  | scoringrules | All forecast scores | Under 0.1 GB | Low (Python ≥ 3.12 matches) |

### Gaps
- No documented RAM or time benchmarks were found for sbi, BayesFlow, NumPyro or GPyTorch on CPU laptops. JAX/NumPyro, BayesFlow and sbi were not installed or measured here, because installing them would change the user's environment and was not requested.
- Windows-specific GitHub issues for BayesFlow 2, the jaxlib 0.12.x Windows wheels and pyabc on Windows were not found or checked.
- The private-commit figure was measured once; the effect of thread environment variables was not measured.

---

## Q5. Enabler matrix per candidate method (synthesis for the report writer)

### Takeaway
Every candidate in sub-questions 1–4 can be tested on at least one real out-of-study set within the RAM limit. The pairings with the best data are:
- misspecification-aware NPE and discrepancy models → Eaks 1978;
- storage-history models (event ODE, neural CDE) → Olivares 2022 (Hass) and Albornoz 2019 (tomato);
- the Hass→tomato Ea transfer → Ciptaningtyas 2022, colour only.

### Cited Findings
- The dataset facts are cited in Q1, the scores and baselines in Q3, and the library costs in Q4. Each row below combines those citations.

### Inferences

| Candidate (brief SQ) | Out-of-study real data | Primary score | Hardest baseline | Library and RAM | Notes |
|---|---|---|---|---|---|
| Robust or ensemble NPE, misspecification term (SQ1) | Eaks 1983 (2c test); Eaks 1978 at 25–35 °C; 40 °C as a must-flag OOD case | Posterior-predictive CRPS on held-out readings; C2ST against converged MCMC; misspecification p-value | SMC-ABC at equal budget (sbi); exact MCMC | sbi, about 0.4 GB | Eaks 1978 needs digitizing; ±tol to be set |
| NPE with sequential refinement at a real observation (SQ1) | Same | C2ST against reference; CRPS | Amortized NPE without refinement; ABC | sbi, about 0.4 GB | Loses amortization; report the simulation count |
| Amortized hierarchical NPE across barrels or labs (SQ1) | Gwanpua barrels (LOGO); tomato labs (LOLO) | CRPS for a new barrel or lab; τ posterior C2ST against NUTS | Study 3b NUTS | BayesFlow (separate venv) or sbi with hand-built exchangeable embedding | Highest install risk |
| GP or latent-force discrepancy on the ODE (SQ2) | Eaks 1978 high temperature; Olivares 1-MCP timing | Energy plus variogram score over the trajectory; CRPS per point | Bare ODE with inflated noise; plain GP | GPyTorch, under 0.4 GB | Discrepancy prior must be informative (Brynjarsdóttir & O'Hagan, audit) |
| Constrained UDE plus SBI (SQ2) | Gwanpua ethylene LOTO; Olivares | CRPS LOTO | GP (Study 1's hardest baseline); published parameters | torchdiffeq plus sbi, about 0.5 GB sequentially | |
| Symbolic regression plus Bayesian model averaging over rate laws (SQ2) | Same as UDE | CRPS of the BMA predictive; inclusion stability | Best single law by AICc; GP | PySINDy (no Julia; avoid PySR) | |
| Event ODE or neural CDE for storage histories (SQ2) | Olivares (5 °C → 20 °C, 1-MCP timing); Albornoz (2.5/5/12.5 → 20 °C); WUR 7 °C arrest (pass 1) | Energy score plus variogram p = 0.5; CRPS on post-transfer readings | Gwanpua ODE with a piecewise temperature input, which already handles transfers; persistence after transfer | torchdiffeq (hand-written CDE), about 0.3 GB | 1-MCP needs an input extension; flag as new pathway |
| Power, commensurate or informative Ea priors Hass → tomato (SQ3) | Ciptaningtyas 2022 (12–30 °C per-fruit a*); Albornoz hue | CRPS at a held-out temperature; Ea contraction | Tomato-only vague-prior fit | NumPyro or PyTorch MCMC, under 0.5 GB | Colour only; does not test the ethylene state |
| Multi-task GP across fruit, cultivars and labs (SQ3) | Tomato labs; Ciptaningtyas cultivars | CRPS LOLO, leave-one-cultivar-out | Independent GPs; mechanistic hierarchical model | GPyTorch | |
| Biological-age latent variable (SQ4) | Ciptaningtyas (5 fruit per cell, per-fruit curves); Gwanpua barrels | CRPS on per-fruit curves; spread calibration (interval score) | Fixed initial state per batch | NumPyro or PyTorch | The only new per-fruit set |
| Bayesian experimental design (audit 22) | None needed (design proposal) | Expected information gain | Uniform sampling design | sbi or numpy | Cannot be validated without new fruit |

- **Can run next to 2c without competing for RAM:** pure-numpy scoring work (`scoringrules`, about 0.1 GB) and digitization of Eaks 1978, Olivares, Albornoz and Ciptaningtyas, which is manual. One sequential torch job of about 0.4 GB fits. Anything that needs two torch processes, or a fresh JAX install plus XLA compile, should wait for the 2c bank to finish.

### Gaps
- Eaks 1978 and Albornoz 2019 sample sizes and units must be confirmed from full text before they are registered as test sets.
- No dataset was found that tests the Hass ethylene **production** state under continuous exogenous ethylene at several temperatures, other than Gwanpua 2018 itself. This repeats the round-2 conclusion: the gap is real, not a search miss.
