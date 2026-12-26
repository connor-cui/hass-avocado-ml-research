# Momotaro evidence pack: claim box, then every claim with its number, file and status

AI-written (Claude), 2026-12-26 (brief Phase 10). Each row links one statement to the number behind it, the file
that holds it and how it was checked, in the spirit of TRACE documentation (Grimm et al. 2014,
doi:10.1016/j.ecolmodel.2014.01.018). Paths are relative to `cultivar_models/momotaro/`.

Evidence grades: **C** calibration (development data, a step the frozen protocol specifies); **PH** post hoc
(logged in the deviations log before it ran; explains, never re-decides); **S** synthetic (simulated data, design
fixed before the run); **D** descriptive (data facts, design, bookkeeping); **X** external check (exploratory, after
the no-go; not scored).

## Claim box (protocol section 13 and claim page rows, quoted word for word with the brackets filled)

| Family | Row | Wording |
|---|---|---|
| Go | N2 | "Single-lab calibration study: how well the model can be fitted to one lab's Momotaro data. Calibration is not validation; nothing is claimed about other labs." Any activation energy: "a single-lab estimate". |
| Development | D2 | "The model could not be calibrated to the protocol's standard (the activation energy ran to its lower bound, and the refit at 59 kJ/mol put the lab scale at its lower bound); the pre-specified fallback (calibration fallback: Ea_clim 59, theta at the Ailsa Craig value) passed and was used." |
| Activation energy | E2 | "One lab's data did not determine tomato's activation energy (the single-lab estimate ran to its lower bound and its profile interval was cut there; simulated recovery failed); the avocado value was kept." |
| External check of E1 | E3 | "not tested externally" (E1 did not hold, and the one external lab, GIF, has a single temperature). |
| External check (GIF) | X2 | "Not yet scored: the student's approval for the single scoring run is open, and the frozen cross-cultivar pooling protocol required before scoring does not exist yet (only `docs/cross_cultivar_pooling_protocol_DRAFT.md` is in the main folder)." |
| Partly exposed | P2 | "No partly exposed secondary test." |
| Warm start | W4 | "Warm start not evaluable: the external check has not been scored." |
| Stress test | C3 | "Stress test not evaluable: no accessible 5 C Momotaro series." (the reason fixed in the frozen protocol: A5 is paywalled and the Mie 5 C series is low-O2 storage) |
| Colour | K1 | "Exploratory, no claim." |

The exploratory box (section 7 below) reports; it makes no claim.

## 1. Data

| Claim | Number | File | Check | Grade |
|---|---|---|---|---|
| Development data are 8 published curves from one lab cluster (NARO NFRI, Chiba, Iwate) | 154 points: A1 (Nakamura et al. 2010, doi:10.5891/jafps.36.67) 5 single-fruit traces at 25 °C (22, 22, 21, 22, 18); A3 (Suga et al. 2014, doi:10.5891/jafps.40.279) one harvest lot split across 15, 20, 25 °C (19, 15, 15) | `data/development/final/*.csv`; `momotaro/data.py` (`DEV_META`) | counted in both abstract fact-checks (`docs/reviews/factcheck_20261213_abstract_D_v51.md`, item 5) | D |
| Digitisation | two independent passes matched per point; disagreements listed | `data/development/final/agreement.json`, `disputes.csv` (29 rows) | rules in `docs/momotaro_dev_digitisation_rules.md` | D |
| Inclusion decided before any value was seen | blind series list and design checks | `data/inventory/blind_series_list.csv`, `design_D*.csv`; `docs/momotaro_inventory.md` | written before digitising | D |
| Protocol frozen before the first fit | SHA-256 76180f41...0759, 2026-12-10 | `docs/momotaro_protocol_FROZEN_20261210.md`; `docs/momotaro_protocol_hashes.md` | rehashed by the scorer (`results/external/SCORER_HASHES.json`) | D |
| Fit gate opened only after the Micro-Tom protocol froze and the student confirmed | 2026-12-13 | `results/phase6/GATE_OPEN.json`; deviations log 12-13 | — | D |
| Known data weaknesses | enclosure unstated (all 8 series); 2-3 fruit per point; A3 is one lot | `momotaro/data.py`; `docs/momotaro_phase6_diagnosis.md` | — | D |

## 2. Model and fixed terms

| Claim | Number | File | Grade |
|---|---|---|---|
| The model is the ethylene module of Gwanpua et al. (2018) (doi:10.1016/j.postharvbio.2017.10.002): Eqs. 1, 2, 4 and 11, two states (climacteric state f, internal ethylene C) | — | `model/ailsa_craig/simulate_ac.py`; `momotaro/model.py` | D |
| Fixed transferred or tomato terms | kdiff 15 d-1 at 25 °C; Km_clim, Ea of kdiff 19 kJ/mol, Ea of Vmax 0, phi0, fruit density, log offset 0.1 | `results/phase10/parameter_table.json` (`fixed_terms`) | D |
| Take-off threshold | a lot takes off at temperature T only while f0 > f*(T) | `docs/momotaro_threshold_derivation.md`; `momotaro/model.py` (`fstar`) | D |

## 3. Calibration (protocol section 7)

| Claim | Number | File | Check | Grade |
|---|---|---|---|---|
| Primary fit: Ea_clim at the lower bound | 20.29 kJ/mol (bound 20; flagged within 1 kJ/mol) | `results/phase6/primary_fit.json` (`primary`) | 8 starts; Powell verification | C |
| Ea-prior-free 95 % profile interval | 20 (cut at the bound) to 23.7 kJ/mol | same (`profile_ea`) | multi-start check, 8-24 starts per point: upper limit 23.74; 23 inside (1.31 above the best), 24 outside (2.13) (`results/phase6/profile_starts_check.jsonl`, `profile_starts_decisive.jsonl`; fig. 2) | C |
| theta25 and kclim(25 °C) intervals | theta25 0.053 d-1 (0.025-0.090); kclim 0.688 d-1 (0.667-0.793) | `results/phase10/parameter_table.csv` | from the stored profiles | C |
| Fitted starting states and lab scale | f0 A3 0.100; A1 0.086-0.091; lab scale 0.240 | same | — | C |
| Residual SD (log scale) | 0.64 | same | — | C |
| E1 criteria 1 and 3 fail | interval cut at 20; mode within 1 kJ/mol of the bound | `results/phase6/e1e2_decision.json` | — | C |
| E1 criterion 2 fails as coded, but only through the Hessian step | not positive definite at the frozen step (k 0.05); positive definite at k <= 0.02 with Ea SD 1.5-1.6 | `results/phase6/hessian_steps.json` | not relied on (decision text amended 12-15) | PH |
| E2 refit (Ea fixed at 59) fails D1 | objective 54.3 against 13.0; DEV lab scale at its lower bound (0.10) | `primary_fit.json` (`e2_refit`) | — | C |
| Calibration fallback passes its checks and is the kept model | objective 89.8; residual SD 1.08; nothing at a bound; kclim interval finite | `primary_fit.json` (`fallback`); `e1e2_decision.json` (`model_key` fallback) | — | C |
| Correction: the stored fallback kclim interval is invalid | stored log -0.533 to 0.035 came from a worse local optimum (objective about 136); independent recomputation about log -0.40 to -0.21 (0.67-0.81 d-1) | deviations log 12-15; `docs/reviews/review_20261215_score_external_final.md` (S1) | **not yet re-verified by the main session**; the hashed JSON is left unchanged | C (corrected) |
| The kept model fits A3 poorly | model peak days 16.1, 5.2 and 2.6 at 15, 20, 25 °C (heights 1.2, 2.9, 5.7) against observed 7.0, 7.0, 6.0 (4.4, 5.5, 4.7); the primary fit gives 10.1, 8.6, 7.4 | `results/phase10/fig1_fits.png`, `fig1_fits.csv` | visual check of the saved predictions | D |

## 4. Simulated recovery (criterion 4)

| Claim | Number | File | Check | Grade |
|---|---|---|---|---|
| Criterion 4 failed | at true Ea 35 the interval misses the truth in 4 of 4 replicates (estimates 22.4-25.6; intervals 20.7-31.3); at most 3 misses in the first 20 are allowed | `results/phase6/recovery_criterion4.jsonl`, `recovery_criterion4_summary.json` | all four misses re-checked with 4-24 starts per point; the closest misses by 2.16 against the 1.92 cut (`profile_starts_decisive.jsonl`) | S |
| At true 59 and 90 the estimate is the prior centre | 5 of 5 and 3 of 3 intervals contain the truth, all run to the 150 bound; estimates 58.9-59.2 (ratio 1.00 at 59, 0.65-0.66 at 90) | same; `results/phase10/fig4_recovery.png` | — | S |
| Why: the data add no Ea information there | curvature in Ea at the mode 0.0025, the prior's own 1/20^2 | `results/phase6/recovery_hessian_diagnostic.json` | three replicates | S |
| Take-off limits behind it | at the fitted kinetics and f0 0.100, 15 °C stops taking off above Ea 30.0 kJ/mol and 20 °C above 41.4 | `results/phase6/recovery_takeoff.json`; `results/phase10/parameter_table.json`; fig. 3 | recomputed 12-26 | S |
| Study stopped at 12 of 150 replicates | stop rule declared before the stop; departure from protocol section 10's wording declared before any score | deviations log 12-15 rows | final scorer review (B1) | D |

## 5. Within-lab checks under E2 (protocol section 9; Ea fixed at 59, theta and kclim refitted; shape score, lower is better; reported without a verdict)

| Held out | Model | SITAR-type comparator | Class (10 % margin) | File | Grade |
|---|---|---|---|---|---|
| 15 °C | 1.082 | 1.328 | better | `results/phase6/within_lab_checks.json` (`e2_loto`) | C |
| 20 °C | 0.844 | 1.224 | better | same | C |
| 25 °C | 2.061 | 0.678 | worse (3.0 times) | same | C |
| A3 to A1 (mean of 5 curves) | 2.31 | 1.35 | worse | same (`e2_experiment_folds`) | C |
| A1 to A3 at 25 °C | 1.261 | 1.323 | no clear difference (5 %) | same | C |

## 6. External check (GIF; exploratory, after the no-go)

| Claim | Number | File | Grade |
|---|---|---|---|
| Scorer written from the frozen protocol, reviewed twice plus a final review, hashed | hashes written 2026-12-15 03:56; final review: safe to run, no blocking code item | `results/external/SCORER_HASHES.json`; `docs/reviews/review_20261215_score_external_final.md` | D |
| Development dry run passed | hashes match, no unhashed modules, model key fallback | `results/external/dryrun_dev.json` | D |
| Scorer tests | 12 of 12 pass (2026-12-15) | `tests/test_score_external.py` | D |
| Not scored | open approvals listed in `docs/momotaro_STATUS.md` | — | X |

## 7. Exploratory box (reports, no claim; every row logged before it ran)

| Result | Number | File | Grade |
|---|---|---|---|
| Where the misfit sits (primary fit) | peak +-1 point 4.7 % of weighted SSE; rise 15.5 %; near-zero pre-climacteric points 38.9 %; post-climacteric tail 41.0 % | `docs/momotaro_phase6_diagnosis.md`; fact-check v5.1 items 12-13 | PH |
| Peak days in the split A3 lot | observed 7.0, 7.0, 6.0 at 15, 20, 25 °C; model 10.1, 8.6, 7.3 | `data/development/final/A3-F2-*.csv`; diagnosis | PH |
| Ea stays low under other modelling choices | one f0 per A3 series 22.4; timing plus maturity random effects 20.0 (profile 20-28.5); log offset c 1.0 / 0.5: 21.4 / 21.3; Gwanpua's own small initial efflux (phi0) 20.0 (profile 20-21.4, residual SD 0.42); A3 day-0/1 zeros left out (influence only) 23.9 (profile 20-29.1) | `results/phase6/primary_fit.json` (`per_series_f0`, `sensitivity_both`, `sensitivity_both_profile_ea`); `offset_sensitivity.json`; `explore_variants.json` | PH |
| Tail and detection-floor tests (phi0+b_tail, censored likelihood, gated tail) | **pending** (declared 12-26 before any fit) | `results/phase6/explore_variants.json` | PH |
| Lag random effect not adopted | the timing-plus-maturity model covers 8/8 in all four cells; lag-only and timing-plus-lag already fall more than 1/8 short; lag2 dropped because no completion changes this | `results/evaluation/time_re_recovery.jsonl`; deviations log 12-26 | S |

## 8. Synthetic identifiability and design (development sampling plan, residual SD 0.15, prior-centre kinetics, f0 0.24)

| Result | Number | File | Grade |
|---|---|---|---|
| Take-off limit at the assumed maturity | 15 °C stops taking off above 62.4 kJ/mol (f0 0.20: 53.1; 0.30: 72.5) | `results/evaluation/cliff_curve.json`; `results/phase10/parameter_table.json` | S |
| Above it, intervals widen and estimates lean on the prior | width 12.2 at Ea 59 against 37.4-47.2 at 70-100 (3.1-3.9 times); modes 2-10 kJ/mol low | `results/evaluation/cliff_curve.json` | S |
| Design: colder storage does not help at high Ea, riper split lots do | 12 °C arm or longer 15 °C runs leave the Fisher SD unchanged (10.02 at Ea 90); three riper lots (f0 0.35) at 17.5, 20, 25 °C: 10.0 to 4.5 at Ea 90 (not halved at Ea 59: 3.0 to 1.7) | `results/evaluation/design_high_ea.json` | S |
| New-lot forecasts | at Ea 59 and an assumed maturity SD of 0.3 (logit), 38.6 % of simulated lots show no 15 °C peak within 120 days (44 % at 0.5) | `results/evaluation/newlot_peak.json` | S |

## 9. Outputs and how they were produced

| Output | File | Producer |
|---|---|---|
| Parameter table with intervals and recovery | `results/phase10/parameter_table.csv`, `.json` | `evaluation/phase10_products.py` |
| Figures (measured points as dots, predictions as lines) | `results/phase10/fig1_fits.png` to `fig4_recovery.png`, each with its CSV | same |
| Abstract D (accepted as a Model-IT 2027 poster, 18 Dec, as reported by the coordinating session) | `docs/model_it_abstract_D_v5_DRAFT.md` (v5.6, submitted without the recovery clause) | the student submitted it |
| Paper scaffold | `docs/momotaro_modelit_paper_SCAFFOLD.md` | this session; the student writes the prose |
| AI-use log | `docs/momotaro_ai_log.md` | this session |
