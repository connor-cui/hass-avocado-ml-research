# Ailsa Craig evidence pack (TRACE-style): every claim, its number, its file, its status

AI-written (Claude), 2026-12-07, research-grade report task (a)13. Each row links one statement to the number
behind it, the file that holds it and how it was checked, in the spirit of TRACE documentation (Grimm et al. 2014,
doi:10.1016/j.ecolmodel.2014.01.018). Evidence grades: **E** exploratory (chosen after seeing development results),
**P** pre-specified, hash-frozen once-only test (private-repository timestamp) (test A, 2 clusters), **PH** post hoc (logged before running, explains but never
re-scores), **D** descriptive. Scores: lower is better; cold = shape score, warm = log(y + 0.1) RMSE on points 3+.

## 1. Data

| Claim | Number | File | Check | Grade |
|---|---|---|---|---|
| Development set (primary) | 9 series, 4 labs | `fit_ac.DEV_SERIES` with `AC_DEV_SET=screened_x4_20261205`; `docs/ailsa_craig_protocol_screen.md` | Exclusion rules quoted from each paper's Methods | D |
| Test A | 4 headline series in 2 clusters (BTI network: BAR12, CHY24-30H, GAR24; Huazhong: WAN14) + 2 secondary | `docs/ailsa_craig_testA_protocol_FROZEN_20261206.md` | Frozen by hash before scoring | D |
| Data unchanged since before the freeze | SHA-256 3b281c28...c5703 at 04cc251, 1fd0935, a2c8d00, HEAD | `docs/ailsa_craig_protocol_hashes.md` (late record, 12-07) | `git show <commit>:<path>` hashing | D |
| Digitisation re-checked | blind pass 2; 96 corrections logged | `data/experimental/ailsa_craig/verification/` | Independent AI re-measurement, 12-05 | D |
| Test temperatures | not reported; 19-25 C grid assumed | frozen protocol | — | D (assumption) |

## 2. Model and parameters

| Claim | Number | File | Check | Grade |
|---|---|---|---|---|
| Equations are Gwanpua 2018 Eqs. 1, 2, 4, 11 | parity with frozen core | `model/ailsa_craig/simulate_ac.py`; `tests/test_ailsa_craig_simulator.py` | 18 simulator tests pass (12-07) | D |
| Refitted shared kinetics (4-lab) | Vmax 0.115 mol m-3 (profile 0.065-1.20); kclim_ref 0.212 d-1 (0.118-0.498); Km_clim 5.8e-4 (no lower limit) | `docs/ailsa_craig_parameter_transfer_table.md`; `results/ailsa_craig_fit/profile_qss_k15_lw_x4_summary.csv` | Profile likelihood; lab bootstrap | E |
| Parameters biased upward at the real design | x1.10-1.36; Km_clim 24/24 above truth | `results/ailsa_craig_fit/synthetic_recovery_x4_v3_summary.csv` | Synthetic recovery v3, 24 replicates | D |
| Km_clim not identifiable | no lower profile limit | same profile file; deviations log identifiability decision | — | D |
| With the other fitted parameters held at the kdiff = 15 fit, the assumed kdiff and temperature dominate the simulated curve; Ea_clim matters little once anchored at 25 C; phi0 has no effect (v2, after critique) | total index kdiff 0.71 / 0.61 / 0.90, temperature 0.56 / 0.42 / 0.48 (time to peak / peak / take-off); Ea_clim <= 0.15; 13.7 % of draws have no take-off threshold | `results/ailsa_craig_fit/gsa_sobol_x4_v2_indices.csv`, `gsa_sobol_x4_v2.png` (v1 kept, superseded: f0 fixed, Ea_clim anchored at 283 K) | `scipy.stats.sobol_indices`, n = 2^10, bootstrap CIs; double critique | E (descriptive; conditional on the fit) |

## 3. Development (leave-one-lab-out)

| Claim | Number (4-lab / 5-lab) | File | Grade |
|---|---|---|---|
| Gwanpua v2 cold shape score | 0.581 / 0.573 | `results/ailsa_craig_testA/scored/development_shape_scores.csv` | E |
| Best development cold baseline (functional mean) | 0.534 / 0.465 | same | E |
| Kernel mean curve h = 2 d | 0.604 / 0.569 | same | E |
| Aligned mean curve (exploratory, dev only) | 0.496 / 0.490 | `results/ailsa_craig_fit/aligned_meancurve_{x4,scr}_shape.csv` | E |
| SITAR-type size-and-shift curve, df 5: v1 / Gwanpua stage rule / no stage | 0.519 / 0.502 / 0.441 (4-lab); 0.498 / 0.524 / 0.384 (5-lab) | `results/ailsa_craig_fit/shape_baselines_compared_{x4,scr}.csv` | E (after double critique) |
| Only the no-stage SITAR-type curve meets the effect criteria vs Gwanpua in both sets (3/4, 4/5 labs; sign-flip p 0.375, 0.125) | — | same | E |
| So: on development, Gwanpua was not shown to help on cold shape | — | `docs/ailsa_craig_STATUS.md` development table | E |

## 4. Test A (scored once, 2026-12-06)

| Claim | Number: BTI network / Huazhong (4-lab) | File | Grade |
|---|---|---|---|
| Cold: Gwanpua v2 | 0.494 / 0.287 | `results/ailsa_craig_testA/scored/cluster_scores.csv` | P |
| Cold: functional mean (best dev baseline) | 0.960 / 0.864 | same | P |
| Cold: kernel mean (pre-specified bar) | 0.835 / 0.692 | same | P |
| Cold: naive | 0.932 / 0.854 | same | P |
| Cold direction | Gwanpua lower in both clusters vs every baseline (both sets) | `verdicts.csv`; `docs/ailsa_craig_testA_RESULT_20261206.md` | P |
| Smallest attainable exact p with 2 clusters | 0.25 one-sided | `tests/test_ailsa_craig_reference_checks.py` (checked against SciPy) | D |
| Warm: Gwanpua v2 vs template (CV prior), best dev warm baseline | 0.949 vs 0.528 / 0.749 vs 0.919 (mixed) | `cluster_scores.csv` | P |
| Warm: Gwanpua v2 vs naive | 0.949 vs 1.788 / 0.749 vs 1.274 | same | P |
| Secondary series (not in verdict), cold | Gwanpua 0.547 vs kernel mean 0.240 (4-lab); 0.277 vs 0.261 (5-lab) | same, cluster "secondary" | P (reported beside) |
| Where the cold advantage comes from | largest in the 3 breaker-start series (shape skill vs flat 0.63; 0.35 with the 5-lab fit); on BAR12 Gwanpua beat every registered baseline, lost only to the exposed hand-set template | `results/ailsa_craig_testA/posthoc/README.md` | PH |
| Robustness to assumed temperature and digitisation | see `sensitivity_temperature_summary_{x4,scr}.csv`, `sensitivity_digitisation_{x4,scr}.csv` (pending at writing) | `results/ailsa_craig_testA/posthoc/` | PH |

## 5. Procedure

| Claim | Evidence | Status |
|---|---|---|
| Protocol frozen before scoring | SHA-256 b1d10027...14d2f9 at 04cc251 (12-06 13:22) | Verified by audit at HEAD |
| Scoring script hashed before scoring | c82747fb... at 5e806a8 (12-06 13:45); lock 4e9362d (14:31:06) | Verified |
| Scored once | `results/ailsa_craig_testA/scored/SCORED.lock` | Verified |
| Prior exposure | AI data checkers re-measured test-A points on 12-05, before the freeze; not used in model choice | Disclosed 12-07 |
| Timestamp | private GitHub push only; no independent registry | Gap (OSF/Zenodo deposit needs the student's OK) |
| Independent review | AI reviewer agents only; no human expert review yet | Gap |

## 6. AI-use statement (draft for a Methods section; the student should edit and own the wording)

Generative AI (Anthropic Claude, via Claude Code, November-December 2026) was used to write the analysis code
(Python: NumPy, SciPy, pandas, matplotlib), to digitise and re-check published figures, to run analyses, to draft
documentation, and to perform literature searches whose citations were checked against Crossref by DOI. Every
AI-written file is labelled as such. AI outputs were checked by unit tests (including parity tests against an
independent implementation of the published equations and reference checks of the statistics against SciPy), by
repeated independent AI reviews of code, leakage and statistics, and by the student. The external test was
pre-specified, frozen by SHA-256 hash in a private repository, and scored once by a guarded script. AI is not an author; the student is
responsible for the content. Policies consulted: Elsevier generative-AI policy for journals; PLOS ethical
publishing practice (URLs in `reports/Ailsa Craig research grade assessment.md`).
