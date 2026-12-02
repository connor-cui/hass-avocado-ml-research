# Research-standard checklist for the two ML studies (1 Dec 2026)

This page asks a referee's question: what does each study meet, what is only partly met, and what is not met. The items follow the reporting checklists recommended in `research_notes/` (REFORMS, the Kapoor & Narayanan model info sheet, TRIPOD+AI-style items) and the rules in AGENTS.md.

The two studies are:
- **T**: tomato, ML-assisted Bayesian calibration across wild-type tomatoes, `model/ml_calibration/`.
- **H**: Hass avocado, firmness forecasting on the Cranfield data, `model/hass_cranfield_firmness/`.

Status codes: ✅ met, ◐ partly met, ✗ not met.

## Design and transparency

| Item | T | H | Evidence / gap |
|---|---|---|---|
| Question, population and claim scope stated | ✅ | ✅ | Each README states the question and its population. |
| Data provenance, licence and hashes | ✅ | ✅ | Audited master (T). The Cranfield zip (H) is CC BY 4.0 with its SHA-256 recorded. |
| Correct unit of analysis | ✅ | ◐ | **H v1 got this wrong**: it used 900 labels where there are 300 fruit × 3 spots. v2 fixes it. The confirmatory v1 Spain numbers are invalid as fruit-level statistics. |
| Preregistered protocol before scoring | ◐ | ◐ | Protocols were written first, but timing is only hash-verifiable from the T amendment-4 run (`results/prerun_hashes.json`) and from the H freeze. Earlier timing rests on trust. |
| Amendments and deviations disclosed | ✅ | ✅ | T has amendments 1–4. H has amendment 1, deviation 1 and the errata. |
| Leakage controls tested | ✅ | ◐ | T has unit tests for truncated views and the GP. H tests training inputs and freeze order, but v1 had spot-level leakage across folds; v2 groups folds by fruit. |
| Baselines (naive and ML) on identical folds | ✅ | ✅ | Persistence, population mean, GP, ridge, MLP and the existing least-squares fit. |
| Metrics fixed in advance | ✅ | ◐ | H's preregistered Brier score was not computed, and its ready-to-eat accuracy turned out uninformative. |
| Uncertainty reported | ✅ | ✅ | Posterior predictive intervals and coverage, plus fruit bootstrap intervals (H). |
| Small-sample statistics honest | ✅ | ✅ | T: with 4 groups, no significance is possible and this is stated. H v2 bootstraps over 300 independent fruit. |
| Convergence and numerical checks | ◐ | ✅ | T: some fits remain non-converged even after the rerun rule; they are flagged and a converged-only sensitivity analysis is reported. H: exact grid quadrature, with the likelihood maths unit-tested against numerical integration. |
| Surrogate validated against its simulator | ✅ | n/a | Emulator v1 failed and v2 passed. Gibbs parity is run on the exact ODE, and every prediction is an exact-ODE solve. |
| Independent review | ✅ | ✅ | Two adversarial reviews (1 Dec). Their findings were fixed or disclosed, with a fresh run for T and a v2 analysis for H. |
| Code, tests and environment released | ✅ | ✅ | Unit tests (8 for T, 9 for H) and `results/environment.json`. |
| Fresh evaluation after code changes (AGENTS.md) | ✅ | ✅ | T has the amendment-4 fresh run. H v2 is a full rerun. |

## Evidence status

| Item | T | H | Note |
|---|---|---|---|
| Internal validation (grouped cross-validation) | ✅ | ✅ | T leaves out one publication; H groups by fruit (v2). |
| External validation, frozen and blind | ✗ | ◐ | **T has none.** H's v1 Chile test was frozen and blind but analysed with the flaws above. The corrected v2 Chile analysis is exploratory, because Chile had been viewed. |
| Independent replication | ✗ | ✗ | Requires new data. The Hass photo dataset, whose predictions are frozen, is still blocked on this network. |

**Verdict.** The *methods and reporting* now meet a research standard: preregistration, grouped validation, independent review, errata, tests and a reproducible environment. The *claims* that survive are modest. **Neither study has a confirmatory external result yet.** The surviving findings are hypothesis-generating:
- **T:** borrowing across wild-type tomatoes helps forecast a held-out cultivar, except at a maturity mismatch.
- **H:** the published firmness mechanism does not fit commercial cold-chained Hass. ML wins within the training harvest, and the comparison across harvests is mixed.

## Findings classified as AGENTS.md asks

**Confirmed errors** (verified, then fixed or disclosed):
- **H v1 unit of analysis**: 300 fruit × 3 spots, not 900.
- **H v1 GP leave-one-treatment-out artifact**: a constant column was standardised by 1e-9.
- **H v1 noise-floor claim**: it was a model residual.
- **H v1 Chile k = 2 schedule confound** for the ML models.
- **T diagnostics double-counted**: the analysis glob re-read its own output.
- **T rerun rule** was not applied to the full-data and supplement stages.
- **Pipeline bugs (T)**: sampler start on the box edge; duplicate `series` key.
- **Gwanpua 2018 text vs Table 2** Km ratio (15× in the text vs about 4× in the table); Eq 13 vs Fig 9 perturbation inconsistency; "EaC2H2" misprint.

**Tomato-specific inputs:**
- The four audited wild-type series and the Üstün series. Üstün temperature is *assumed* 20 °C.
- The cherry emission values: the audited [0,1,11,28,8] were used, against the protected [0,1,11,29,10]. **This needs your sign-off.**
- Photographic HSV hue values.

**Transferred assumptions:**
- Avocado activation energies (the most consequential). They drive the cross-temperature pooling in T and the 12 °C forecast in H.
- Avocado Km values, the enzyme pool structure, the positive gas seed, and the HSV hue endpoint of zero.

**Modelling choices:**
- Log(y + 0.1) likelihood; prior scales; the k values.
- Emulator v2's focus range (0.3–100 µL/kg/h).
- The rerun rule.
- H's per-fruit initial softening enzyme, which ended near 50% against a published 0.5%: a strong departure.
- H's closed-box ethylene level and 24-hour ethylene treatment.
- The ready-to-eat threshold (7 lbf from the paper).

**Data limitations:**
- T has 4 publications, with temperature, maturity, clock and lab all confounded with publication.
- All T readings are digitised from graphs.
- H has one origin per temperature, so temperature is confounded with origin and size.
- H's frequency is a noisy firmness proxy (single-spot SD up to 141 Hz).
- H Chile uses one unidentified laser, while Spain uses the mean of two.
- The 2020 Cranfield paper is unavailable, so fruit tracking is inferred.
- Gwanpua's validation used the same harvest batch.

## What would move each study to confirmatory

1. **Tomato.**
   - Run one new experiment on cherry tomato at two or more temperatures, with 3+ replicate groups and dense early sampling.
   - Freeze the partially pooled model's forecasts before the data are seen.
   - This also estimates the tomato activation energies, the largest open assumption.
2. **Hass.**
   - Test the frozen colour predictions on the 478-fruit photo dataset once it can be downloaded on another network.
   - For firmness, a new external dataset is needed, plus a mechanism variant that allows softening from day 0 (preregistered first).
3. **Both.** Fix the `.venv` (`.\scripts\setup.ps1 -Python python`). Also decide what to do with the three notebooks that reappeared at the project root, and with the non-UTF-8 joblib file in `model/Hass Avocado ML/direct_ml/.deps` that breaks `scripts/verify_project.py`. Both predate this work.
