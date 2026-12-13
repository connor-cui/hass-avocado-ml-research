# Abstract A (Ailsa Craig): internal inventory of unused results and quick analyses

AI-written (Claude), 2026-12-13, read-only pass over branch `ailsa-craig-tomato` (HEAD f353529 plus the uncommitted
working tree) and `origin/claude/micro-tom-f6191f` (2620c24, read with `git show`). Nothing was edited, fitted or
committed. The only computation was reading saved CSVs with `.venv` Python (means, medians and counts of already-saved
per-series or per-lab scores); no model was run and no test-A score was recomputed. Aggregates I computed are marked
**(derived)**. Sources are repository paths with line numbers where useful. Labels: **dev** = development only, no
test-A data; **dev6** = six-lab development set T22, which contains the four test-A headline series (BTI and HZAU
labs), so anything about those labs is post hoc with respect to test A; **test-A post hoc** = analysis of test-A
outputs after scoring; **test-A reported-only** = metric fixed in the frozen protocol and saved by the single scoring
run; **exploratory** = variant not in a plan.

Abstract under review: "A (final). Ailsa Craig", `docs/model_it_2027_abstracts_DRAFT.md` lines 58-84 (298 words, so
every addition needs an equal cut).

## Q1. Existing committed results not in abstract A that would strengthen it (ranked)

### Takeaway
The strongest unused result is the pre-specified, reported-only absolute log error and CRPS from the single test-A
run: the avocado model was lowest on both in all four headline curves, which answers the obvious objection that the
shape score was chosen after development. The second is the fix-study mechanism finding: the transferred structure
can only draw a time-symmetric peak, while tomato rises 2-5 times faster than it falls. It is a "where it fails"
result that Model-IT values, and it qualifies the abstract's closing claim. Six-lab development numbers must not be
used as support, because the model's six-lab lead comes from the two test-A laboratories.

### Cited Findings

**Rank 1. Test A absolute log-RMSE and CRPS (test-A reported-only; saved by the one scoring run).**
- The frozen protocol made the shape score primary and kept absolute cold log-RMSE, CRPS and peak metrics as
  reported-only. The result file says absolute cold log-RMSE "points the same way as the shape score for the four
  headline series (Gwanpua lowest in each)" — [test A result](docs/ailsa_craig_testA_RESULT_20261206.md) lines 87-90.
- Per-series absolute cold log-RMSE, Gwanpua v2 vs the best other model: BAR12 1.038 vs 1.091 (hand-set template);
  CHY24-30H 0.481 vs 0.875 (kernel mean); GAR24 0.179 vs 0.360 (template); WAN14 0.439 vs 0.766 (template). CRPS:
  BAR12 0.620 vs 0.656; CHY24-30H 0.333 vs 0.514; GAR24 0.212 vs 0.272; WAN14 0.313 vs 0.440. Gwanpua is lowest on
  both metrics in all four headline series — [series_scores_x4.csv](results/ailsa_craig_testA/scored/series_scores_x4.csv)
  (columns "Absolute log-RMSE", "CRPS (reported only)").
- Cluster means **(derived, a new aggregation of saved values, so post hoc)**: absolute log-RMSE BTI 0.566 vs 0.860
  (template) and 1.091 (functional mean); Huazhong 0.439 vs 0.766 and 1.073. CRPS BTI 0.388 vs 0.522; Huazhong 0.313
  vs 0.440. On the original log scale, a log error of 0.44-0.57 is a typical miss of about 1.6-1.8-fold, against about
  2.9-fold for the functional mean curve **(derived: e^x)**.
- Note: on BAR12, the one full rise, the template wins the shape score (0.967 vs 1.031) but loses on absolute
  log-RMSE (1.091 vs 1.038) — same file and [test A result](docs/ailsa_craig_testA_RESULT_20261206.md) line 68.
- Value: high, because the v4 text locks "a log-ethylene shape score" without saying it was chosen after development
  (see Q3), and these metrics were fixed before the test. Cost: no computation for per-series statements. Use the
  wording "a second error measure fixed before the test (absolute log error) also favoured it in all four curves".
  Quoting cluster means needs a deviations-log row first (post hoc aggregation).

**Rank 2. Mechanism finding: time-symmetric peak versus asymmetric tomato climacteric (dev / dev6, exploratory).**
- Derivation: at fast gas exchange, ethylene depends on f only through f(1-f), so efflux is an exactly symmetric peak;
  on the 4-lab fit the fall/rise half-width ratios were 0.999-1.001 —
  [diagnostic fixes report](reports/Ailsa%20Craig%20diagnostic%20fixes.md) lines 7-13. The 4-lab fit uses no
  test-A data, so the symmetry statement is clean development.
- Observed tomato rise slopes 0.5-0.8 per day (log scale) against falls of -0.07 to -0.32 (2-5 times faster rise);
  fitted rise slopes about 0.3-0.5 of observed — [diagnosis](docs/ailsa_craig_diagnosis_20261213.md) lines 10-19.
  The per-series table includes the development series MA16 (3), GAM20 (3) and SAL07, so the claim can be stated
  without test-A series — [fixes report table](reports/Ailsa%20Craig%20diagnostic%20fixes.md) lines 17-29.
- In-sample referee check (all 13 dev6 series, declared before fitting): base fitted rise/fall slope ratio 1.11 against
  2.6 observed; capacity growing with ripeness (production ∝ f^m, m 2.1) gives 2.12, log-RMS 0.552 -> 0.404 (-27 %),
  and beats the anticap and symmetric controls in every phase; with Km fixed at base most of the gain disappears
  (0.516, ratio 1.27) — [fix study results](docs/ailsa_craig_fix_study_RESULTS_20261213.md) lines 94-109.
- Out of sample (six-lab LOLO): cap per-lab difference vs base +0.028 [95 % t-CI -0.154, 0.210], better in 3 of 6
  labs; not adopted — same file lines 30-41, 62-67.
- Activation-energy prior variant: Ea_clim 52-55 kJ/mol leaves LOLO error unchanged (+0.003 [-0.023, 0.028]); the
  referee notes Ea cannot be identified while temperature is confounded with lab — same file lines 35, 90.
- Value: high for Model-IT (mechanism plus honest failure, a horticultural message: ACC-oxidase-like capacity build-up
  is the missing piece). It also tempers the closing line "consistent with the switch-like structure carrying from
  avocado to tomato". Risk: the in-sample check uses 13 series including the four test-A headline series (post hoc for
  those); state the symmetry from the derivation and the development series, and label the cap result exploratory, in
  sample only.

**Rank 3. Peak-height error on test A supports "burst size" (test-A post hoc, already committed).**
- Breaker-start series (CHY24-30H, GAR24, WAN14), mean log peak ratio: Gwanpua -0.10, template -0.24, functional
  mean -0.17, kernel mean -0.27; absolute peak-day error Gwanpua 2.5 d, template 1.5 d, functional mean 3.4 d, kernel
  mean 3.9 d — [posthoc README](results/ailsa_craig_testA/posthoc/README.md) lines 22-24, 31-34.
- Value: medium. It turns "a decomposition credits the gain to ethylene burst size" into a number (peak height within
  about 10 % against 16-24 % for the averaged curves, **derived** from e^-0.10 etc.). Risk: post hoc, 3 series, and it
  shows the template placed peaks closer. Quote it only alongside the "not timing" point.

**Rank 4. Averaged-curve collapse on test A (test-A post hoc).**
- Shape skill against a flat line: Gwanpua 0.47 (BTI) and 0.66 (Huazhong) vs development 0.13; functional mean -0.03
  and -0.01 (worse than flat) vs development 0.20 —
  [posthoc README](results/ailsa_craig_testA/posthoc/README.md) lines 14-20, 35-37.
- Value: medium. It explains why the development ranking did not hold (averaging curves of mixed timing flattens the
  forecast) and gives a horticultural warning about using averaged literature curves. Risk: post hoc.

**Rank 5. Five-laboratory training sensitivity row (registered sensitivity row of test A).**
- Same frozen models fitted with ITO21: cold shape BTI / Huazhong Gwanpua 0.634 / 0.481 vs functional mean
  0.965 / 0.914, naive 0.932 / 0.854, kernel mean 0.843 / 0.742; all cold verdicts unchanged —
  [test A result](docs/ailsa_craig_testA_RESULT_20261206.md) lines 79-85. The temperature-combination check is robust
  for the kernel mean in the 5-lab set (1.00) — [posthoc README](results/ailsa_craig_testA/posthoc/README.md) line 77.
- Value: medium-low (about 12 words: "and when a fifth laboratory was added to training"). Pre-specified in the
  protocol, so it is not post hoc.

**Rank 6. The registered test-C temperature prediction (dev; provisional).**
- Frozen 6-lab fits give provisional 5-95 % intervals for the 15/25 °C time-to-peak ratio: Gwanpua mature green
  [1.74, 3.00], median 2.34; breaker+ [0.75, 3.40], median 1.88; SITAR-type comparator [1.33, 3.00], median 2.00 for
  both stages — [step-3 frozen fits](docs/ailsa_craig_testB_step3_FROZEN_FITS_20261213.md) lines 18-27. The intervals
  are explicitly "provisional"; the test-C addendum that fixes the schedule needs the student — same file line 27, 54.
- Value: medium. A concrete falsifiable prediction for the planned two-temperature experiment, which v3 mentioned and
  v4 dropped. Risk: until the addendum is hash-locked it cannot be called registered; the two models' intervals overlap
  widely, so the experiment may not separate them (see Q2 inference).

**Rank 7. Test B status (frozen protocol, sealed search).**
- Test B frozen 12-12 (224fa30) plus Amendment 1 (59d1c9c); sealed search of 2,785 records found 1 new eligible
  unexposed laboratory (Zhang/Leng 2009); 202 papers need access —
  [deviations log](docs/ailsa_craig_deviations_log.md) lines 82-84; [STATUS](docs/ailsa_craig_STATUS.md) line 129.
- Test B pairs Gwanpua with a SITAR-type shape-invariant comparator, frozen before any 6-lab number —
  [deviations log](docs/ailsa_craig_deviations_log.md) line 79.
- Value: medium-low ("a second hash-locked test on new laboratories against a shape-invariant spline comparator is
  under way"). It honestly signals that a stronger development competitor exists. Risk: G >= 3 is unlikely from
  literature alone (line 82), so avoid any date.

**Rank 8. Identifiability and global sensitivity (dev, exploratory).** In v3, dropped in v4.
- Vmax and Km_clim are constrained only jointly; the take-off threshold f* at 25 °C is the tightest quantity (bootstrap
  0.094-0.128) — [deviations log](docs/ailsa_craig_deviations_log.md) lines 77-79. Sobol v2: Ea_clim total index
  <= 0.15, kdiff 0.61-0.90, temperature 0.42-0.56 — line 74.
- Value: low for A. Abstract D (Momotaro) already claims "the first profile-likelihood identifiability analysis of a
  fruit ethylene model", so restoring this to A risks overlap. The Micro-Tom report flags the same conflict:
  Micro-Tom paths report, read via `git show "origin/claude/micro-tom-f6191f:cultivar_models/micro-tom/reports/Model IT abstract deficits and paths.md"`, "Framings to reject" table.

**Rank 9. Micro-Tom two-cultivar scorecard (other arm; dev only; NOT final).**
- Micro-Tom development: the transferred model tied once and lost twice to SITAR across 3 held-out labs (7 scored
  series); mean shape 0.947 vs flat 0.883 and SITAR 0.759; mean gain -0.188 against a required +0.076, 0 of 3 folds
  improved; locked test scored 1 June 2027 — Micro-Tom report, same `git show` path, sections "The development record
  is a clean loss" and "Path 1".
- Micro-Tom STATUS at 15:20 on 12-13: verdict-set queue (V1, sens_*) still running and a double critique owed; 9 vs 10
  development series and 0.76 vs 0.61 coverage still to reconcile —
  `git show origin/claude/micro-tom-f6191f:cultivar_models/micro-tom/docs/micro-tom_STATUS.md` ("Exact resume point").
- Value: medium for honesty and scope (it would answer "does this generalise?" with a loss). Cost: about 50 words, which
  the report says must come from the post hoc robustness sentence and the closing clause. Risk: high until the queue
  and critiques finish; the end-goal file allows a second cultivar "only if its numbers are final, and with its loss
  shown" — [end goal](docs/model_it_abstract_A_end_goal_20261213.md) lines 14-15.

**Do NOT use as support: six-lab development rankings (dev6).**
- Six-lab LOLO cold shape (lab means): Gwanpua v2 0.506 best of eight **(derived from)**
  [lolo_lab_means.csv](results/ailsa_craig_testB_step3/T22/lolo_lab_means.csv). Restricted to the four original
  development labs (CAN09, GAM20, MA16, SAL07) the same refits rank Gwanpua 5th: aligned mean 0.506, functional mean
  0.508, SITAR-type 0.513, template 0.553, Gwanpua 0.561 **(derived)**. Its BTI and HZAU scores (0.506, 0.284) are the
  test-A laboratories.
- Frozen cold development direction vs SITAR-type: mean d -0.135, Gwanpua better in 5 of 6 labs
  ([step-3 record](docs/ailsa_craig_testB_step3_FROZEN_FITS_20261213.md) line 11), but on the four original labs d is
  -0.083, -0.0001, -0.065, +0.339, mean +0.048 **(derived from)**
  [directions.json](results/ailsa_craig_testB_step3/T22/directions.json). The 12-08 critique already warned that
  6-lab margins are "inflated by known test-A differences" ([deviations log](docs/ailsa_craig_deviations_log.md) line 78).
- Same caution for the per-lab cold log-RMSE "v2 0.885 beats naive 0.976 and template 1.052"
  ([diagnosis](docs/ailsa_craig_diagnosis_20261213.md) lines 34-41): dev6, includes the test-A labs.

### Inferences
- The two additions with the best value per word are (1) one clause on the reported-only absolute error, which makes
  the result independent of the post-development score choice, and (2) one sentence on the symmetric-peak deficit,
  which adds the mechanism finding the end goal asks for and makes the closing claim honest.
- Words can be freed by compressing the 28,561-combination clause ("robust to assumed test temperatures and
  re-digitisation") and the final clause about refitting three rates.
- The burst-size and averaged-curve-collapse results are explanatory; one of them is enough.

### Gaps
- I did not run a forward-citation novelty search (outside this internal scope); the end goal requires one before v5
  — [end goal](docs/model_it_abstract_A_end_goal_20261213.md) lines 12-13.
- I did not read `docs/ailsa_craig_evidence_pack.md` or the manuscript scaffold in full; they may hold further
  committed sentences.

## Q2. Quick new analyses (under about 6 h, no installs, dev data or committed outputs)

### Takeaway
The peak-timing check is already declared and has an output, but it is uncommitted and wrongly labels test-A series
as "not test A". Its result is modest: about 1.7 d mean error against 2.7 d for a no-model guess, and no better than
the template. The analyses most worth the time are bookkeeping-type: log and quote the absolute-error clause, write a
dev-only restatement of the asymmetry, and freeze the test-C addendum so the temperature prediction can be quoted.
None of these touches test B or C.

### Cited Findings

**A. Peak-day forecast error from leave-one-lab-out (in progress; dev6).**
- Declared in an uncommitted deviations-log row timed "15:30" — [deviations log](docs/ailsa_craig_deviations_log.md)
  line 192 (working tree). The script `model/ailsa_craig/peak_timing_dev.py` and output
  `results/ailsa_craig_fixes/peak_timing_dev.csv` are untracked (`git status`). The row, script and log were all
  saved at 15:13:56 and the CSV at 15:13, so the "15:30" label does not match the file times.
- The row says "Not test A", but the held-out BTI and HZAU rows are the test-A headline series BAR12, CHY24-30H,
  GAR24 and WAN14 ([peak_timing_dev.csv](results/ailsa_craig_fixes/peak_timing_dev.csv)). Those rows are post hoc
  with respect to test A.
- Results **(derived from that CSV)**: 10 series with an interior observed peak: mean absolute peak-day error
  1.67 d (median 1.68) vs 2.72 d (median 2.67) for the training mean peak day by stage; model closer in 8, tie 1,
  worse 1. Four original development labs only (7 series): 1.77 d (median 1.40) vs 2.89 d (median 3.0); closer in 5,
  tie 1 (SAL07 3.0 vs 3.0). Median absolute peak-height log ratio 0.25 (about 1.3-fold).
- Against a fairer comparator, the template, there is no advantage: on observed days, mean absolute peak-day error over
  the 10 interior-peak series is Gwanpua 1.9 d vs template 2.1 d (medians 2.0 vs 2.0); four original labs 2.0 vs 2.29
  **(derived from)** [per_series_shape_cold.csv](results/ailsa_craig_diagnostics_dev6/per_series_shape_cold.csv).
  On test A (post hoc) the template placed breaker-start peaks closer (1.5 vs 2.5 d).
- Value: low-medium; it gives a grower-readable number ("peak within about 2 days"), but it does not separate the
  model from a simple template. Cost: done; about 30 min to relabel, split dev-only and test-A rows, add the template
  comparator from the saved table, and commit. Risk: an earlier peak-timing check was withdrawn as threshold- and
  sampling-dependent ([deviations log](docs/ailsa_craig_deviations_log.md) line 50). A straw-man comparator would
  invite criticism. If used, quote the four original labs and the template comparison.

**B. Days-to-threshold error (not started; dev).**
- No existing output. It could reuse the peak-timing machinery (mixture-mean forecast from saved fold fits; no refit).
- Value: low. Most series start at breaker, above any half-peak threshold, so only about 5 mature-green series with a
  full rise outside the test-A labs are informative (MA16 x3, GAM20-MG, SAL07; CAN09 has 3 points)
  **(derived from the series list in)** [peak_timing_dev.csv](results/ailsa_craig_fixes/peak_timing_dev.csv). Cost
  2-3 h. Risk: a threshold choice is a forking path. Declare one relative threshold before running.

**C. Skill against the average curve (mostly exists).**
- Test A: "41 to 59 % lower than the best average-curve method" is already the skill against the kernel mean
  (1 - 0.494/0.835 = 0.41; 1 - 0.287/0.692 = 0.59, **derived from**
  [test A result](docs/ailsa_craig_testA_RESULT_20261206.md) lines 27-30). Skill against flat already exists (Q1 rank 4).
- Development: the 4-lab shape scores give Gwanpua 0.581 vs kernel mean 0.604 (4 % lower) and functional mean 0.534
  (9 % higher) — [test A result](docs/ailsa_craig_testA_RESULT_20261206.md) lines 59-62. No new analysis needed.

**D. Conformal band coverage (exists; weak).**
- One-level nested conformal trajectory band (base): 89 % of held-out series (11/13), 5/6 labs (MA16 misses), 98 %
  of points; half-width about 2.9 log units; the guarantee is about 4/6 —
  [fix study results](docs/ailsa_craig_fix_study_RESULTS_20261213.md) lines 57-59, 91;
  [official_comparison.md](results/ailsa_craig_fixes/official_comparison.md). The parametric 90 % interval covers only
  72 % of points ([diagnosis](docs/ailsa_craig_diagnosis_20261213.md) lines 21-23).
- Value: low for the abstract. A ±2.9 log band is about an 18-fold range **(derived: e^2.9)**, which reads as weakness.
  dev6 includes test-A series. Better left for the paper.

**E. Temperature direction from the test-B step-3 frozen fits (exists; quote after the addendum).**
- Directions do not reverse under assumed test-A training temperatures of 19 or 25 °C (cold d -0.106 / -0.130; warm
  +0.067 / +0.383) — [step-3 record](docs/ailsa_craig_testB_step3_FROZEN_FITS_20261213.md) lines 31-37. These are
  dev6 directions, so the same test-A caution applies.
- The test-C ratio prediction (Q1 rank 6) is mainly the transferred avocado Ea_clim: an Arrhenius factor between 15
  and 25 °C at 59 kJ/mol is exp(59000/8.314 × (1/288.15 - 1/298.15)) ≈ 2.28 **(derived)**, close to the 2.34 median.
  The fix study cites tomato colour-timing literature at 50-55 kJ/mol
  ([fix study results](docs/ailsa_craig_fix_study_RESULTS_20261213.md) line 48), which would give about 2.0-2.2
  **(derived)**, inside both models' intervals.
- Value: medium as a "next test" sentence ("test C will test the transferred avocado temperature sensitivity directly:
  predicted ratio 2.3, 90 % interval 1.7-3.0"). Cost: zero compute, but it needs the student's test-C addendum (reading
  schedule, jars) frozen first. Risk: calling a provisional interval registered; overlap with SITAR [1.33, 3.00] means
  the ratio outcome alone may not discriminate.

**F. Fix-study asymmetry restated on development series only (new, about 1 h, saved outputs only).**
- Observed vs fitted rise/fall slope ratios are already in
  [per_series_shape_cold.csv](results/ailsa_craig_diagnostics_dev6/per_series_shape_cold.csv) (columns rise_slope_obs,
  rise_slope, fall slopes). Summarising them for the 9 original development series (no test-A series) gives a clean
  dev-only asymmetry statement for the abstract. No refit is needed. Declare it in the deviations log first.
- Value: high per hour (it protects Q1 rank 2 from the test-A caveat). Risk: low. Do not rerun the in-sample cap fits
  on 9 series inside the deadline: that is a new fit, and the cap result is exploratory anyway.

**G. Absolute-error cluster means on test A (logging only).**
- The per-series values are saved; quoting cluster means (Q1 rank 1) is a new aggregation of test-A outputs. Per the
  hard rule, add a post hoc row to the deviations log before using it. Per-series "lowest in all four" needs no new
  computation: the result file already states it.
- Value: high. Cost: 15 min. Risk: low if logged and labelled "reported-only metric, post hoc summary".

**H. Micro-Tom clause (other arm).**
- Wait for that arm's verdict-set queue and double critique (Q1 rank 9). Cost to A: about 50 words. Risk: numbers may
  move.

### Inferences
- Ranked by value for cost: G (log the absolute-error clause) > F (dev-only asymmetry summary) > E (quote test C after
  the addendum) > A (finish, relabel and commit peak timing, framed honestly) > H (Micro-Tom, if final) > B > D.
- Peak timing and days-to-threshold will not show an advantage over the template and could undercut the
  "burst size, not timing" message. They are useful for the paper, not the abstract.
- Nothing here needs test B or C opened, and nothing needs the frozen files (fit_ac.py, simulate_ac.py, evaluate_ac.py,
  baseline_*.py, score_testA.py) changed.

### Gaps
- The peak-timing work belongs to another live session (uncommitted at the time of reading); its final numbers may
  change.
- I could not confirm which of the provisional test-C intervals the addendum will register; that depends on the
  student's reading schedule.

## Q3. Inconsistencies between abstract A (v4) and the files, and rule-compliance flags

### Takeaway
No number in v4 is wrong. Several omissions could read as selective reporting to a referee: the shape score's
post-development choice, the warm-start result, the four-curve test size, the conditional kernel-mean robustness and
BAR12. Its closing structural claim is also in tension with the symmetric-peak diagnosis.

### Cited Findings
- **Shape score disclosure missing.** The draft's own checks say "the shape score is disclosed as chosen after
  development" ([abstracts draft](docs/model_it_2027_abstracts_DRAFT.md) line 34), and v3 said "chosen after
  development but before the test" (line 259). v4 (line 74) only says it was locked. The deviations log records it
  as proposed after the development shape scores were seen (line 46) and logs a metric-mismatch deviation (line 62).
- **"0.53 for the best competitor."** True only among the frozen test-A competitors (functional mean 0.534,
  [test A result](docs/ailsa_craig_testA_RESULT_20261206.md) line 59). Exploratory development baselines did better:
  SITAR-type no-stage 0.441 and aligned mean 0.496 ([deviations log](docs/ailsa_craig_deviations_log.md) lines 65, 74).
  Suggest "the best locked competitor".
- **"Unremarkable in development"** understates it: on the development decision metric (absolute log-RMSE),
  Gwanpua v2 cold was 1.127 against naive 0.936 and functional mean 0.840 (worse than a constant), and the Stage-3
  predictive gate failed ([STATUS](docs/ailsa_craig_STATUS.md) lines 162-165;
  [deviations log](docs/ailsa_craig_deviations_log.md) line 66 item 4).
- **Warm start omitted.** Test A also scored a warm task: Gwanpua lost to the template in BTI (0.949 vs 0.528) and won
  at Huazhong (0.749 vs 0.919), "mixed" — [test A result](docs/ailsa_craig_testA_RESULT_20261206.md) lines 32-35, 45.
  v4 reports only cold start ("from ripeness at harvest alone"). A few words ("with no early readings; given two early
  readings, a template remained better in one group") would make that choice explicit.
- **Test size not stated.** v3 said "four series from two laboratory clusters"; v4 drops it. The Huazhong group is one
  curve (WAN14), so "0.29" is a single series ([cluster_scores.csv](results/ailsa_craig_testA/scored/cluster_scores.csv),
  Series column = 1).
- **Kernel-mean robustness is conditional.** "41 to 59 % lower than the best average-curve method" is the kernel mean;
  in the 4-lab temperature check that comparison keeps its direction in 0.92 of combinations and flips at Huazhong when
  WAN14 is assumed at 25 °C ([posthoc README](results/ailsa_craig_testA/posthoc/README.md) line 77). v4's "all 28,561
  combinations" correctly refers only to the strongest development competitor, but the sentence order may suggest it
  covers both.
- **BAR12 omitted.** The only full-rise test curve goes the other way on shape (template 0.967 vs Gwanpua 1.031), and
  the burst-size decomposition rests on the three breaker-start curves
  ([test A result](docs/ailsa_craig_testA_RESULT_20261206.md) lines 68, 75-77;
  [posthoc README](results/ailsa_craig_testA/posthoc/README.md) lines 28-34). The 12-08 critique corrected an earlier
  BAR12 statement ([deviations log](docs/ailsa_craig_deviations_log.md) line 78): Gwanpua beat every registered
  baseline except the hand-set template there.
- **"Beat all four competitors"** includes the hand-set template, whose form was chosen in fits that included test-A
  curves ([test A result](docs/ailsa_craig_testA_RESULT_20261206.md) lines 98-99). This favours the competitor, so it
  is not unfair to the model, but v3 disclosed it and v4 does not.
- **Closing claim vs diagnosis.** "Consistent with the switch-like structure of ripening carrying from avocado to
  tomato" sits beside a committed finding that the transferred structure cannot make tomato's asymmetric peak
  ([fix study results](docs/ailsa_craig_fix_study_RESULTS_20261213.md) lines 10-14, 104-109).
- **"Keeping the avocado temperature settings and refitting three shared parameters"** is accurate for Ea and the three
  shared kinetics, but kdiff is fixed at a tomato-chosen 15 d-1 (not avocado's) and per-lab scales were added
  ([parameter transfer table](docs/ailsa_craig_parameter_transfer_table.md) lines 18-27). This is acceptable in 300
  words, but the claim table should note it.
- **Wording rule.** v4 abstract A does not use "pre-registered". The committed test-A result file still says "The
  pre-registered headline is" ([test A result](docs/ailsa_craig_testA_RESULT_20261206.md) line 107), and the deviations
  log's test-A rows say "Pre-registration" (lines 59-61). Do not copy from those into v5; use "hash-locked".
- **Process flag (other session).** The uncommitted peak-timing row labels its analysis "Not test A" while its
  held-out BTI/HZAU rows are test-A series, and its timestamp label (15:30) is later than the file times (15:13). Under
  the hard rule this needs a correction row before any number is quoted (Q2 A).

### Inferences
- The cheapest credibility repairs are wording: "best locked competitor", "a curve-shape score chosen after
  development and before the test", "four test curves", and one clause on the reported-only absolute error. Together
  they are about 20 words.
- If the asymmetry sentence goes in, change the closing claim to say the switch carries over while the peak shape does
  not (for example, "the switch transfers; the tomato peak's fast rise and slow fall does not").

### Gaps
- The Model-IT word count may include the title (draft line 34); the trade-offs above assume 300 body words.
