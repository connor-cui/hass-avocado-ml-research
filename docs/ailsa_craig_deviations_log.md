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

No locked test set (A or B) has been scored. Every number below comes from the 8 development labs.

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

## Records (critique fix 30)

- **Duplicates.** `data/experimental/ailsa_craig/duplicates.csv` lists every known duplicate:
  CHH22 = workbook CHE22, DON14 = DON13, WAN19-F2C = WAN19-F2B, and LI20-F2B = workbook
  `OTHER-PDF-b97d861b1e`. `fit_ac.load_series` refuses to load a series together with its duplicate.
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

## Development (LOLO) scores of every variant tried

Filled in from `results/ailsa_craig_fit/` after the 2026-12-04 re-run; see the next section.
