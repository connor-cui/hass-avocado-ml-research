# Ailsa Craig fit: deviations log

AI-written record (Claude), started 2026-12-04 (critique fix 27). It lists every departure from the
plan written on 2026-12-02 (`docs/ailsa_craig_fit_plan.md`, before any fitting), so a reader can see
which choices were fixed in advance and which were made after results were seen.

Labels used below:
- **Pre-planned**: in the 2026-12-02 plan.
- **Repair**: fixes an implementation error; the planned intent is unchanged.
- **Post hoc**: chosen after development results were seen. Its development (LOLO) score is
  optimistic, because LOLO was used both to choose it and to estimate its error.
- **Exploratory**: a candidate not in the plan. It is reported, but it cannot support a
  confirmatory claim until a locked test confirms it.

No locked test set (A or B) has been scored. Numbers dated up to 12-04 come from the earlier 13-series / 8-lab
development set; from 12-05 on they come from the screened 10-series / 5-lab set (tags ending `_scr`).
Note (12-05): the on-vine peak-timing check below overlaps demoted test B; see its row.

## Deviations from the plan

| Date | Item | Plan said | What was done | Label |
|---|---|---|---|---|
| 12-02 | Initial ethylene | Small initial efflux phi0 (paper Fig. 1) | Quasi-steady-state C0 (`qss`); sigma 0.59 → 0.45 with no added parameter | Post hoc (chosen on the full-data fit) |
| 12-02 | kdiff | Fit free, then fix at 10/15/25 d-1 if not identifiable | Not identifiable; fixed at 15 d-1 at 25 C. 10 and 25 are kept as sensitivities | Pre-planned set; the choice of 15 is post hoc (fit cost differences < 0.2) |
| 12-02 | Template baseline | "Empirical shared-shape template" from `analyse_resemblance.py` | Same template. Its form and Q10 = 2 were chosen in exploratory fits that included test-A curves | Pre-planned, but **partly exposed** for test A (fix 17) |
| 12-02 | Stage 4 gate | Stage 4 runs only after Stage 3 passes | Stage 3's predictive gate failed; Stage 4 was run anyway | Post hoc; all Stage 4 results are exploratory |
| 12-02 | Extensions "ripe" (p_ripe·f) and "tail" ((1−f)^b) | Not in the plan | Tested as labelled tomato extensions | Exploratory |
| 12-02 | Stacking | Stacking of 2-4 mechanistic variants | Blend of Gwanpua with the template. Since 12-04, a fixed 25% Gwanpua weight (fix 26); the nested-LOLO weight is a sensitivity | Exploratory. The 25% value was read off a flat optimum (0.15-0.45) after results, so it is post hoc too |
| 12-02 | ML residual model | Shrunk residual GP on time and temperature | Residual kernel ridge on 25 C-equivalent day and log predicted level | Exploratory (feature choice) |
| 12-02 | ML control | Covariate-permutation control | Lab-block shuffle of residual vectors (bug fix 4) | Repair |
| 12-02 | Hierarchical f0 covariate model (plan candidate 1) | First Stage 4 candidate | Not run yet (critique fix 23) | Open |
| 12-02 | Cold-start f0 | Median f0 per start stage | Gap above the take-off threshold, pooled per stage (bug fix 1); since 12-04 also averaged over the training gaps (fix 16) | Repair (fix 1); post hoc (fix 16) |
| 12-02 | CHY24-30H stage | Listed as MG in code | Breaker time origin; moved to the BR+ group | Repair, made before test A is scored |
| 12-02 | Profile likelihood and lab bootstrap | Planned | First profile run failed (single refits); repaired by continuation (bug fix 6); bootstrap first run 12-02 | Repair |
| 12-03 | Baselines | "Naive persistence/mean curve" and the template | Mean curve added (fix 13); bandwidth h = 2 d fixed, after h = 1/2/4 had been tried | Pre-planned baseline; bandwidth post hoc |
| 12-03 | Decision rule | Lab-bootstrap CI, ≥ 6/8 labs, control, test-A direction | t(7) interval, exact sign-flip test, Holm within the additions; one primary comparison per task against the best baseline (fix 14) | Post hoc (made stricter after results were seen) |
| 12-03 | Test B | Shape-only locked test | Descriptive on-vine plausibility check only (fix 18) | Post hoc (made weaker as a claim) |
| 12-04 | Data weights | Equal per series | Equal per lab, then per series within a lab (fix 20). The old weighting is kept in the `qss_k15` results | Post hoc |
| 12-04 | Warm-start prior on f0 | Not specified (code used the avocado-centred N(logit 0.24, 2.5²)) | Empirical gap-scale prior from the training fold, by stage (fix 15); SD ×0.5/×2 sensitivities; k = 3 warm task added | Post hoc |
| 12-04 | Metrics | log-RMSE, MAPE, peak-day error, peak-height ratio | log-RMSE stays primary. Added CRPS, 50/90% coverage, c-sweep, pooled-point and series-weighted scores, and the planned peak metrics (fix 16) | Pre-planned (peak metrics) plus descriptive additions |
| 12-04 | KRR comparison | — | Bias-only and linear-recalibration competitors; wider grid with boundary hits reported (fix 25) | Repair of the comparison |
| 12-04 | Stage-5 methods | — | Exploratory methods run on the development folds after the parent's results were seen: CV-chosen prior strength (template, mean curve, Gwanpua), empirical-Bayes priors, template with time stretch, stage covariate, temperature-explicit level, "Gwanpua shape + mean-curve level" hybrid, and LOLO-refitted extensions basal (p_basal), lag (k_lag), fruit spread (s_disp), censored (Tobit) likelihood | Post hoc / exploratory (all) |
| 12-04 | CV lambda grid | 0.125-4 | Widened down to 0.03125 after 0.25 sat on the grid edge | Post hoc |
| 12-04 | Test-A primary cold metric (draft) | log-RMSE | Centred shape score proposed in the draft test-A protocol. Note: proposed on 12-04 after the development shape scores had been seen | Post hoc (draft only, not frozen) |
| 12-04 | Double critique fixes | — | (1) No take-off threshold when p_ripe or p_basal > 0 (cold clamp and warm 0.02 bound removed in that case; the no-threshold warm bound had forced f0 >= 0.5). (2) Fruit-spread quadrature: 5-node Gauss-Hermite (error up to 1.37 log units) replaced by split, clustered Gauss-Legendre with 32 nodes solved as one stacked ODE (error <= 0.025). (3) Tobit: YOK09 day 3 no longer censored; censored points excluded from the sigma update. (4) Decision rule implemented as in the plan: an addition needs a control to "work"; all additions run vs the parent are in the Holm family; baselines/controls kept out of candidate families; the smallest achievable adjusted p is reported. (5) Warm comparator = template with CV-chosen prior strength. (6) Inherited CRPS/PIT removed for derived predictions. (7) Hybrid controls: template-shape and flat-shape hybrids. (8) EB hyperparameters: series with < 4 points excluded, SD floor 0.5. (9) Second-order leak in stack/recalibration/KRR stated (not nested). Ripe, basal, Tobit and fruit-spread LOLO re-run; pre-fix outputs kept in `results/ailsa_craig_fit/pre_critique_fix_20261204/` | Repairs (bug fixes); (4)-(8) change the evaluation after results were seen |
| 12-05 | Development set | 13 series / 8 labs (detached, stated constant temperature) | Protocol-fitness screen at the user's request (docs/ailsa_craig_protocol_screen.md): YOK09, LI20-F2B-AIR and WU26-F2B-CON excluded (X3, fruit kept enclosed without ethylene scrubbing); 10 series / 5 labs remain. Data corrections from a PDF re-audit logged | Post hoc (rules written after results and digitiser notes were known) |
| 12-05 | Synthetic data | Not in the plan | At the user's request: fold-honest synthetic data, one file per original dataset (`model/ailsa_craig/synthetic_ac.py`), adapted from the `synthetic_data/` methods (mechanistic interpolation; a +/-10 % parameter box on Vmax, kclim_ref, Km_clim, f0 and the lab scale, which replace the notebooks' kdiff and hue terms; 5 % Gaussian observation noise). Used only by data-driven predictors with non-mechanistic controls (`stage5_synth.py`) and a labelled recovery study; the mechanistic model is never refitted to its own trajectories as data | Exploratory |
| 12-05 | Peak-timing check | Fix 18: test B demoted to a descriptive on-vine check; breaker defined from development data first, one value per lab, long assays flagged | `peak_timing_check.py` was run on 17 other-source on-vine series without those conditions: breaker threshold (25 %) chosen without development data, 6 series from one lab, 7 with 17-24 h sealed assays not flagged. Reviewer B showed the result depends on the threshold and on day sampling. The output is withdrawn as evidence; it is recorded only as a deviation | Post hoc, withdrawn |
| 12-05 | ITO21 temperature (screen X4) | — | The screen kept ITO21 on the sentence "The fruits were stored at 25°C". Reviewer B and a re-read of the full text (PMC8061929) show that sentence continues "and their firmness was measured": it describes the firmness fruit. No storage temperature is stated for the Fig 3C ethylene fruit (plants grown at 25 °C). Under X4 as written ITO21 should be excluded from fitting; this is put to the user before any re-run | Repair (pending user decision) |
| 12-05 | Double critique fixes (screened set) | — | (A1/B-F2) synthetic bank members moved between temperatures by their gap above the take-off threshold, not raw f0 (about 40 % of bank weight never ripened in 20 °C folds); f0 box drawn on the gap scale. (A4) the 75 % template blend is also judged against its own template. (A3) KRR verdicts labelled provisional (second-order leak). (A5) censored points scored as exact values, stated. (A7) EB warm no-threshold floor fixed (latent). (B-F4) recovery summary reports mean log ratio and sign counts. Records and docstrings updated | Repair |
| 12-05 | Development set (ITO21) | — | Decision recorded before any 4-lab result existed (user: "do what's best ... if you must try both, do that"): rule X4 is applied as written, so ITO21 is excluded and the PRIMARY development set is 9 series / 4 labs (CAN09, GAM20, MA16, SAL07; `AC_DEV_SET=screened_x4_20261205`, tags `_x4`). The 5-lab set (`screened_20261205`, tags `_scr`) is kept unchanged as a sensitivity analysis. The dev effect rule scales to ceil(0.75*4) = 3/4 labs; with 4 labs the smallest exact sign-flip p is 2/16 = 0.125. A verdict counts only if it is the same in both sets | Repair + pre-specified sensitivity |
| 12-05 | Solver tolerance (F_TOL) | — | The physics check rejected f > 1 + 1e-9, tighter than the solver's relative error (RTOL 1e-8); the 4-lab ripe LOLO crashed on f = 1.0000000014 (GAM20 fold). Tolerance set to 100 x RTOL (test added). Because the old check could also have penalised near-ripe parameter regions during fitting, both development sets are re-run in full with the fix (4-lab first, then 5-lab); pre-fix outputs stay in git history | Repair |
| 12-06 | Research review fixes (report `reports/Ailsa Craig fixes after X4 rerun.md`) | — | Coded in a separate worktree (branch `ailsa-craig-fixes-20261206`) while the tolfix rerun used the main tree, then merged after the run. (1) Bug 1 in another path: with p_ripe or p_basal > 0 the cold/warm gap fell back to raw logit f0, pooling f0 across 20 and 25 C again; every path now measures the gap from the P = 0 threshold f*_0(T) of the same kinetics (`evaluate_ac.gap_of/cold_f0/warm_gap_bounds`, also stage5_eb, stage5_stage); the parent branch is unchanged (test). (2) Decision tables: a `Verdict` column says which part failed (effect, control, or no control available); the old True/False was False by construction for PRIMARY rows and extensions. The PRIMARY call now passes the candidate's control. (3) Leaky methods (KRR, recalibration, LOLO-chosen blend weight) can no longer be the PRIMARY candidate; the stack row is renamed 'LOLO-chosen weight (second-order leak)'. (4) Folds whose training labs share one temperature (x4: MA16) make 'Ea free' and 'temperature level' uninformative: stage5_level leaves those folds unpredicted, both are caveated and kept out of the x4 PRIMARY candidates. (5) Stage 4/5 raise on a missing input (AC_ALLOW_MISSING=1 to skip knowingly) and reject point files with series from another set. (6) fit_ac/evaluate_ac refuse a --tag without the set suffix; peak-timing outputs suffixed. (7) (1-f)**b_tail clipped for b_tail != 1 (NaN for f a round-off above 1). (8) New reports: `bounds_report.py` (parameters at bounds, degenerate extensions), `effect_report.py` (effect sizes, drop-one-lab range, three-way Bayesian verdict with prior sensitivity, Tibshirani-Tibshirani and nested-re-pick selection adjustment, hardest baseline per task), `combine_sets.py` (x4 vs scr, labelled 'robust to including ITO21', not replication). (9) Functional-mean baseline (`baseline_funcmean.py`): the post hoc 'observed-noise bank' is in cold start a noise-free mean of log-linear training curves with flat ends, so it joins the BASELINE family (makes comparisons harder). (10) Tests: `tests/test_ailsa_craig_eval.py`; the F_TOL test now runs when the file is run directly. Not done yet (need the pipeline to finish or more compute): warm-prior fairness (item 7), nested KRR with pair-out fits, hierarchical model, reparameterisation, recovery redesign, fixes 19/28/29, sigma estimate | Repairs (1, 5-7, 10); evaluation changes after results were seen (2-4, 8, 9: post hoc) |
| 12-06 | Follow-up reporting fixes (AI, Claude) | — | After reading the first rerun outputs: (a) effect_report selection set dropped a lab whenever any candidate lacked it (temperature-level methods on MA16) -> candidates with a missing lab now leave the selection set; (b) 'Template + 25 % Gwanpua blend' was classed as a baseline by name -> candidate; (c) identical models under two names counted twice in the selection set -> once; (d) stage 4 PRIMARY and stage 5 cold comparisons still used the kernel mean curve as the bar although the functional mean (added post hoc the same day) is better in both sets -> the bar is the better of the two. Repairs of reporting code; (d) makes the comparison harder. No verdict changed. |
| 12-06 | Second double critique of the fixes rerun (AI, Claude; reviewers A code/leakage, B evaluation) | — | Repairs: (A1) with production terms and no P = 0 threshold (loop gain g <= 4; only the ripe GAM20 fold in both sets) the pooling reference fell back to 0, i.e. raw logit f0 pooled across 20/25 C again -> -log g(T), chosen per parameter set (small-threshold form of logit f*_0); parent and every valid fold unchanged; reference kind recorded in fold_f0; ripe LOLO re-run. (A2/B5) leaky KRR and the 75 % template blend no longer print WORKS; combiner carries caveats and never counts leaky/uninformative rows. (A4) selection set drops temperature-dependent variants when a fold trains on one temperature. (B2) every row notes that MA16 is a temperature transfer for every method; 'effect met without MA16' added (the two 'effect met in both' extension rows vs Gwanpua v2 fail without MA16). (B3) effect report adds posterior-predictive P(better/worse on a new lab) and the between-lab SD; 'undetermined' means 'cannot tell'. (B6) degenerate extensions (basal, lag in x4) flagged on their rows. (B7) ITO21 label: assumed 25 C. Documented, not changed: recovery v2 noise omits the digitisation SD (slightly optimistic; run in progress); warm prior-strength tuning not symmetric across methods (open item; conclusion holds under the pre-specified hand-set and h = 2 d bars too); functional-mean CRPS spread is in-sample (secondary metric only); Jacobian not clipped above f = 1 (no effect, fitted b_tail 1.26-1.87). |
| 12-06 | Afternoon follow-ups (AI, Claude; user: "do what's best for research results") | — | (1) Test-A draft text corrected: section 1 said the frozen models use the 5-lab set, section 2 said 4; now the 4-lab set is primary everywhere, the 5-lab set is a labelled sensitivity row, the current baselines are listed (template with CV and hand-set prior, kernel and functional mean curves, naive) and both additions read "none" as of 12-06. Still a draft until the user freezes and hashes it. (2) Fair warm prior (code-audit item 7), `stage5_fairwarm.py`: one rule for Gwanpua v2, template and mean curve (empirical lab-weighted priors on each parameter's own scale, own residual RMS, lab-weighted template fit, inner-LOLO lambda). New template option `fit_template(lab_weighted=True)`; default unchanged. (3) Synthetic recovery v3: noise N(0, sqrt(sigma^2 + sd_dig^2)) to match the fit's error model; recovery study only. (4) New 20 C-only sensitivity set `screened_x4_20C_20261206` (`_20c`: SAL07, GAM20, CAN09), because MA16 is a temperature transfer for every method in the 4-lab LOLO; core pipeline only. | Post hoc / exploratory (2-4: after results were seen); (1) is a text repair. Results: fair prior, 6 rules incl. v2 after critique A and a template ablation, Gwanpua never beats the best warm baseline and the gap depends on the rule; the warm bar (template, CV prior) is kept as the strongest baseline named 12-04. Recovery v3 = v2 within 0.02. 20 C only: Gwanpua v2 still worse than naive and the mean curves in cold start; inner-LOLO stage-5 steps impossible with 3 labs (not reported). |
| 12-06 | Test-A protocol frozen | — | User approval in chat ("sure, but preserve every version"). Frozen copy `docs/ailsa_craig_testA_protocol_FROZEN_20261206.md` = draft b3a243b with section-2 additions "none" / "none", the section-5 cold-bar choice confirmed, and a step 0 requiring the scoring script to be written from the protocol and hashed before it runs. Freeze commit 04cc251 (13:22 EST), SHA-256 in `docs/ailsa_craig_protocol_hashes.md` (append-only). Draft file left unchanged; all 5 committed draft versions copied to `docs/protocol_versions/testA/`. Test-A ethylene values not opened. | Pre-registration (before test A) |
| 12-06 | Test-A scoring script | — | `model/ailsa_craig/score_testA.py`, written after the freeze from the frozen protocol alone (test-A values not opened), reviewed independently against the protocol (12 findings, all applied: one-time token so the worker cannot read test A outside the guarded run; fit JSONs, data folder and LOLO point files verified against 04cc251; committed-and-pushed check; second run refused; metadata check before the lock; 'Not evaluable' outcome; development CRPS definitions; development shape-score directions saved beside the frozen rule, because on shape score Gwanpua was better than naive on development). Script commit 5e806a8, SHA-256 in the hashes file. Protocol step 1 clarified: check out the script commit, which descends from 04cc251. Not yet run. | Pre-registration (before test A) |
| 12-06 | Test A scored (once) | — | User approval in chat. `score_testA.py --score-test-a` at 1fd0935: all guards passed, lock committed 14:31:06 (4e9362d), outputs and log saved unchanged (a2c8d00). Result in `docs/ailsa_craig_testA_RESULT_20261206.md`: cold, Gwanpua best shape score in both clusters vs every baseline (not consistent with development); warm vs template CV mixed (4-lab) / consistent (5-lab); vs naive consistent. Log warnings = missing test temperatures (handled by the grid). | Confirmatory (pre-registered); any later test-A analysis is post hoc |

## Records (critique fix 30)

- **Duplicates.** `data/experimental/ailsa_craig/duplicates.csv` lists every known duplicate:
  CHH22 = workbook CHE22, DON14 = DON13, WAN19-F2C = WAN19-F2B, and LI20-F2A-STAGE = workbook
  `OTHER-PDF-b97d861b1e` (corrected 12-05 from LI20-F2B; the earlier entry was wrong). `fit_ac.load_series` refuses to load a series together with its duplicate.
- **Why the development rule overrides "Support" labels.** The `Applicability` labels were written by
  the digitisers to describe how usable each series is, mostly by point count and design. The split
  rule is objective: detached fruit at a stated constant temperature. Sparse series are kept, with
  their quality labelled, rather than dropped (the project's inclusive-data decision). So 9 of the
  13 development series are labelled "Support". That label is a quality note, not an exclusion.
- **Published error bars are not used as weights.** The fit uses one estimated residual SD on the log
  scale plus a digitisation floor. Published SE/SD values are recorded in the data file but do not
  enter the likelihood: they are inconsistent across papers (SE vs SD, n unstated) and smaller than
  the between-lab differences.
- **What the parameters mean.** The fitted shared parameters describe the **population mean curve**:
  the mean ethylene production of a lab's fruit sample, averaged over fruit that ripen at different
  times. They are not the kinetics of a single fruit. Km_clim is identified only through
  theta = kdiff·Km/Vmax, so it is reported "given kdiff = 15 d-1" (fix 21).

## Identifiability decision, screened fit (2026-12-05; plan step 3-4, critique B-F5)

Fit `qss_k15_lw_scr` (10 series, 5 labs, kdiff fixed at 15 d-1 at 25 C): 51/100 starts reach the best cost.
- **Km_clim: not identifiable.** The profile has no lower 95 % limit (it rises only 1.62 at a value 20x below
  the best). The reported upper limit (0.00194) is not valid: the profile path falls into a second local optimum
  (cost 5.24, reached by about 37 % of fit starts) and is interpolated across an unretried jump. In synthetic
  recovery at the real design it came back within 25 % in only 2/12 replicates, biased up (median ratio 1.52,
  11/12 above the truth). Report it only "given kdiff", and do not interpret its value.
- **theta = kdiff*Km/Vmax (25 C): weakly identified**, bootstrap 0.045-0.104; recovery biased up (x1.35, 3/12
  within 25 %).
- **Vmax: weakly identified.** Profile 0.056-1.23 (upper end nearly flat, close to the 2.0 box bound);
  collinearity with Km_clim and the lab scales is high (index about 1350 with lab scales, 12.8 without).
  Recovery biased up about 16 %.
- **kclim_ref / kclim at 25 C: identified within a factor of about 2-3** (profile 0.052-0.418; recovery biased up
  about 15 %, 9/12 within 25 %).
- The file `identifiability_qss_k15_lw_scr_identified_quantities.csv` lists point estimates only; it does not
  mean those quantities are identified. The bootstrap is 30 resamples of 5 labs (with repeats), so its
  percentiles are crude.

## Extension parameters at bounds in the screened LOLO folds (critique B-F6)

| Extension | Parameter | Folds at or near a bound | Meaning |
|---|---|---|---|
| basal | p_basal | 5/5 at the lower bound 1e-8 | the term does nothing; because p_basal > 0 still switches off the take-off threshold, its scores measure that code path, not basal production |
| lag | k_lag | 3/5 at about 50 (upper bound) | the lag is effectively off |
| Ea free | Ea_clim | 2/5 at the 20 kJ/mol lower bound | with only 20 and 25 C, each tied to particular labs, Ea is confounded with lab |
| ripe | Vmax, kclim_ref | GAM20 fold: Vmax at 1e-3, kclim_ref at about 20 (both bounds) | that fold's fit is degenerate |
| tail, fruit spread, censored, parent | — | none | — |

## Development (LOLO) scores of every variant tried

Filled in 2026-12-06 (AI, Claude) by `model/ailsa_craig/variants_table.py` from the saved per-lab tables (no
refitting). Full list, one row per set, task and variant, with family, first-logged date, pre-specified (yes only
for what the fit plan named before any fit) and a second-order-leak flag: `results/ailsa_craig_fit/variants_all.csv`.
Summary (`variants_summary.csv`; mean per-lab log-RMSE, warm k = 2; sensitivities and controls not counted):

| Set | Task | Variants | Pre-specified (no leak) | Best pre-specified (no leak) | Best overall (no leak), first logged |
|---|---|---|---|---|---|
| 4-lab (primary) | cold | 41 | 5 | Naive 0.936 | Functional mean curve 0.840, 12-06 |
| 4-lab (primary) | warm | 37 | 4 | Template (hand-set prior) 0.762 | Template, CV prior strength 0.464, 12-04 |
| 5-lab (sensitivity) | cold | 41 | 5 | Naive 0.878 | Ripe shape + mean-curve level 0.751, 12-04 |
| 5-lab (sensitivity) | warm | 37 | 4 | Template (hand-set prior) 0.696 | Template, CV prior strength 0.389, 12-04 |
| 3-lab 20 C only (sensitivity) | cold | 12 | 3 | Naive 0.910 | Functional mean curve 0.880, 12-06 |
| 3-lab 20 C only (sensitivity) | warm | 12 | 3 | Template (hand-set prior) 1.086 | Functional mean curve 0.844, 12-06 |

Every best-overall row was added after earlier results were seen, so each is optimistic (selection over about 40
variants); the cold selection-adjusted scores are in `effect_report_{x4,scr}_selection.csv`. Re-run the script
after any new variant (it also picks up the 20 C-only set `_20c` when its tables exist).
