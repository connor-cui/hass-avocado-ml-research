# Test B, step 3: 6-lab refits, frozen fits and pre-registered quantities (PLAN, not run)

AI-written (Claude), 2026-12-12. **Status: approved 2026-12-12 with the independent critique's fixes; every [OPEN] point below is resolved in the
deviations log row "Test-B step 3 (6-lab refit) resolutions" (commit 8e3c19c), and this file now follows it.** It implements step 3 of
`docs/ailsa_craig_testB_protocol_FROZEN_20261212.md` (sections 2, 3, 4, 7, 8) as amended by
`docs/ailsa_craig_testB_AMENDMENT1_20261212.md` (A3, A5). The fits also produce test C's registered
temperature-ratio prediction, so every setting below is copied from the frozen code. Where the frozen text does not
settle a choice, the plan says so and marks it **[OPEN]**. Section 2 (test-A temperatures) is the main open decision and
must be reviewed before anything runs.

No test-B or test-C data exist or are touched. The step-3 code reads only the 13 training series listed in 0.2 from
`data/experimental/ailsa_craig/Ailsa_Craig_Integrated.csv` (SHA-256 `3b281c28...c5703`, checked at start) and saved
development outputs. It never opens `D:\Connor's_Drive\Codex_Editing_sealed\`. `score_testA.py --score-test-a` is never
run (test A is used up). The guard and lock functions are not touched, and only `lab_err` and the grid constants are reused.

## 0. Training set and code baseline

### 0.1 Code frozen at the freeze

"Refitted with code and settings frozen at the freeze" (section 2) is read as: the model code at commit `224fa30` is
used unchanged. Before any fit, the run checks that
`git diff --quiet 224fa30 -- model/ailsa_craig/{evaluate_ac,simulate_ac,baseline_sitar,baseline_meancurve,baseline_funcmean,baseline_aligned,score_testA}.py`
passes, and records the SHA-256 (LF line ends, as `score_testA.sha_lf`) of every file in that list plus `fit_ac.py`.
The only edit to a frozen file is the additive training-set registry in `fit_ac.py` (section 5, change 1). It is needed
because "refit on these 6 labs" cannot run until the set is defined somewhere. **[OPEN]** I read this edit as a
clarification, not a deviation. The run session should log it in the deviations log before the first fit.

### 0.2 The 13 training series, 6 labs

- The 4 development labs are the primary 4-lab set `screened_x4_20261205`, 9 series: SAL07-F2A-WT; GAM20-F2A-MG,
  -F2B-BR, -F2C-EO; MA16-F1-MG1, -AF1-MG2, -AF1-MG3; CAN09-T1-MGH, -T1-RRH. ITO21 stays out (rule X4).
- The 2 test-A clusters contribute the 4 headline series. BTI network = BAR12-F4B-AC (MG), CHY24-F1F-30H (BR+) and
  GAR24-F4B-C (BR+). Huazhong = WAN14-F5B-AC (BR+). Stages come from `evaluate_ac.STAGE`, which already lists all four.
- **[OPEN] The secondary series CHY24-F1F-20H and -15H are left out.** They were reported only as secondary in test A
  (very early harvests). Section 2's disclosure also counts "3 breaker-start (BR+) series from the 2 test-A clusters",
  which matches the headline series only. Adding them would make it 5.
- **[OPEN] A "lab" is a cluster everywhere.** BAR12, CHY24 and GAR24 map to one lab, `BTI`, and WAN14 maps to `HZAU`.
  This applies to the lab weights (`--weighting lab`), the per-lab scale and its sum-to-zero constraint, the LOLO folds,
  the `gap_groups` rule ">= 2 labs", the SITAR series weights and the CV folds. The protocol's unit is "one independent
  lab = one cluster" and it says "6 labs". Counting the three BTI-network papers as three labs would also switch on
  stage groups on non-independent evidence.
- Expected active Gwanpua stage groups on the 6-lab fit (recorded from the run, not assumed): `all` (13 series),
  `MG` (5 series, 5 labs) and `BR+` (6 series, 4 labs). `lateMG` (2 series, 1 lab) falls back to `all`. In the 6-lab
  LOLO, BR+ keeps >= 3 series from >= 3 labs in every fold.

## 1. Models to refit (protocol section 2)

Environment for every command (Git Bash, from the project root):

    cd "D:/Connor's_Drive/Codex_Editing"
    export PYTHONDONTWRITEBYTECODE=1 AC_DEV_SET=testB_train6_T22_20261212   # primary; suffix _b6
    PY="./.venv/Scripts/python.exe"

The worker count does not change results: starts are seeded and results are sorted by cost.

| # | Model | Role | Code (frozen unless marked new) | Settings |
|---|---|---|---|---|
| 1 | **Gwanpua v2** | primary model | `fit_ac.py fit` | QSS start (`--c0 qss`); kdiff 15 d-1 at 25 C (`--kdiff25 15`); Ea_clim 59 kJ/mol fixed (default); lab-weighted (`--weighting lab`); no extension, no censoring; 100 random starts, sigma rounds until < 1 % change, final block of 100 fresh starts (seed 9001), as for the frozen test-A fit `qss_k15_lw_x4` |
| 1b | Gwanpua v2, 6-lab LOLO | development directions | `evaluate_ac.py lolo` | 12 fold-only starts, sigma re-estimated in the fold (bug fix 8), seed `sum(ord(lab))*7+11` |
| 1c | Gwanpua v2 start-stage pooling | cold and warm forecasts | `evaluate_ac.gap_of`, `gap_groups`, `pick_group`, `mech_cold_components`, `weighted_mean_sd`, `mech_warm_emp` | cold: log-mean over the group's gaps with lab-equal weights, lab scale 1; warm (k = 2): gap prior N(group mean, group SD, floor 0.5), lab-scale prior SD 0.6, multiplier 1 |
| 2 | **SITAR-type, no stage** | primary cold comparator | `baseline_sitar.fit_sitar`, `stage_pool(..., "nostage")` | df = 5; knots and bounds as in the file; Q10 = 2 axis; 4 starts (seed 20261207); forecast `h(t25 - b_bar)` with `b_bar` = lab-weighted mean of all training shifts, a = 0 |
| 2r | SITAR non-convergence rule | | new wrapper `fit_sitar_rule` (section 5) | if `starts_agree` < 2 (starts within 1e-4 of the best weighted neg. log-likelihood, the file's own definition), rerun once with `n_starts=12` (same seed, so the 12 include the first 4) and use that fit; save `starts_agree` for both runs and a `rerun12` flag. Applied to the full fit, every LOLO fold and every bootstrap refit |
| 3 | **Template, CV prior strength** | primary warm comparator | `evaluate_ac.fit_template`, `templ_warm` | priors on mu and log a centred at the training medians, SDs 5 d and 1, times lambda; lambda from `LAMBDAS = (1/32 ... 4)` by 6-lab LOLO (below) |
| 4 | Kernel mean curve h = 2 d, CV prior strength | warm baseline | `baseline_meancurve.build_curve`, `warm` | same CV rule, chosen separately |
| 5 | Naive | warm baseline; cold descriptive | inline | warm: mean of the first 2 points (linear scale); cold: training mean of log(y + 0.1) |
| 6 | Functional mean curve (flat ends) | descriptive, cold | `baseline_funcmean.build_functional(train, "flat")` | |
| 7 | Kernel mean curve h = 2 d | descriptive, cold | `baseline_meancurve.build_curve` | |
| 8 | Aligned mean curve h = 2 d | descriptive, cold | `baseline_aligned.build_aligned`, `tp_hat` | stage rule `v1`, its development rule (resolution 9) |
| 9 | Template, hand-set prior | descriptive, labelled "exposed to test A" | `fit_template`, `templ_cold`, `templ_warm(sd_mult=1)` | |
| 10 | Like-for-like pair | secondary, descriptive | 1c with `groups["all"]` for every series, vs model 2 | same fits as 1 and 2; nothing extra is fitted |

**CV prior strength by 6-lab LOLO (models 3 and 4).** Port `score_testA.worker.lolo_lambda` line for line: hold out
each of the 6 labs, fit on the other 5, predict warm (k = 2) for the held-out series with >= 3 points, score with
`score_testA.lab_err` (points 3+, mean per lab), average over folds, take the arg-min with ties going to the smaller
lambda. The one addition: a held-out test-A series has no stated temperature, so it is predicted on the section-5 grid
(19.0-25.0 C, step 0.5, weights N(22, 1.5)), refitting warm at each grid temperature and averaging log(y + 0.1), exactly
as test A scored it. **[OPEN]** Lambda selection keeps the frozen code's ">= 3 points" rule. The test-B warm score
uses ">= 4 points" (section 1), and that rule is applied to the directions in 3.2.

**Commands** (the wrapper in section 6 runs them in this order):

    $PY -I model/ailsa_craig/fit_ac.py fit --starts 100 --workers 12 --kdiff25 15 --c0 qss --weighting lab --tag qss_k15_lw_b6
    $PY -I model/ailsa_craig/evaluate_ac.py lolo --tag qss_k15_lw_b6 --workers 6 --starts 12
    $PY -I model/ailsa_craig/testB_step3.py sitar        # 6-lab SITAR fit + 6 LOLO folds, rule 2r
    $PY -I model/ailsa_craig/testB_step3.py baselines    # models 3-10 on all 6 labs, CV lambdas, frozen objects
    $PY -I model/ailsa_craig/testB_step3.py directions   # 6-lab LOLO on the test scores (section 3.2)
    $PY -I model/ailsa_craig/testB_step3.py margin       # D from saved 4-lab outputs (section 3.3)
    $PY -I model/ailsa_craig/testB_step3.py bootbank --workers 12   # test-C lab bootstrap refits (section 4)
    $PY -I model/ailsa_craig/testB_step3.py testc --schedule results/ailsa_craig_testB_step3/testc_schedule_provisional.json --jars 3
    $PY -I model/ailsa_craig/testB_step3.py freeze       # hash manifest + record file

The sensitivity sets repeat the first five commands with `AC_DEV_SET=testB_train6_T19_20261212` (tags `..._b6t19`) and
`testB_train6_T25_20261212` (`..._b6t25`).

## 2. How the 2 test-A clusters enter training: temperature rule **[OPEN: decision for review]**

**The frozen text does not settle this.** Section 2 says the clusters are training data. Section 5 gives the
19-25 C grid with N(22, 1.5) weights only for *predicting and scoring* series with no stated temperature. `fit_ac`
needs one temperature per series to fit (`load_series` stops if one is missing), and every empirical model needs one
for its Q10 = 2 axis.

**Recommended primary rule: fit the 4 test-A series at 22.0 C**, the mean and mode of the frozen N(22, 1.5) weights,
in every model and fold. When a test-A cluster is *held out* (6-lab LOLO and CV lambda folds), it is predicted and
scored on the section-5 grid, like any unknown-temperature test-B cluster. Reasons:
1. It uses the protocol's own central value. No new number is introduced, and nothing is chosen by looking at fit quality.
2. It needs no new model feature. A grid-weighted likelihood (each series a mixture over 13 temperatures) would add a
   likelihood term that is not in the frozen code (the step-3 rule is: no new model features). It would also
   cost about 13x per fit.
3. Model averaging over 13 separate refits (one per grid temperature) would be a new ensembling rule. It would multiply
   the cost by 13, including the test-C bootstrap (about 40 h more). Averaging parameters across fits has no frozen
   definition either.
4. Estimating each cluster's temperature from its curve is rejected. Temperature trades off against f0 and kclim
   (identifiability notes, `docs/ailsa_craig_parameter_transfer_table.md`), and the estimate would come from the same data.
5. Fitting at 22 C but scoring held-out clusters on the grid is the same treatment that a future unknown-temperature
   test-B cluster gets at scoring.

**Recommended sensitivity: refit everything with both clusters at 19 C, then at 25 C** (the grid ends, +-2 SD, the
"22 +- 3 C" stated in the test-A protocol). This covers the full 6-lab fit, the 6-lab LOLO, SITAR, the baselines and
the CV lambdas. Report beside the primary: fitted shared parameters, active groups, development directions, mean and
between-lab SD of d, the tau prior scales, and the point (full-fit) test-C ratios. The sensitivity never replaces the
primary and freezes nothing. If it reverses a development direction or changes an active group, that is reported, not
acted on. The two extremes move both clusters the same way. The four per-cluster corners (19/25, 25/19) are optional
and are not planned, because each costs about 1.5 h. D comes from 4-lab outputs and does not depend on this rule.
**No bootstrap is run under the sensitivity temperatures**, because the registered test-C interval uses the primary fits only.

## 3. Outputs to save and hash

All outputs go to `results/ailsa_craig_testB_step3/T22/` (sensitivity `T19/`, `T25/`; bank `bootbank/`; test C
`testC/`). The Gwanpua fit and LOLO files keep their usual names in `results/ailsa_craig_fit/` (`*_b6*`).

### 3.1 Fitted models (frozen by hash)
- `fit_qss_k15_lw_b6.json`, `fit_qss_k15_lw_b6_best_x.json` (shared parameters, f0 per series, lab scales, sigma, cost,
  starts reaching the best, options with `dev_set`).
- `gwanpua_groups.json`: gap per training series (`gap_of` at its training temperature), `ref_kind` at 15, 20, 22 and
  25 C, active groups with member series, gaps and lab-equal weights, the group mean and SD used by warm, and which
  stages fall back to `all`.
- `sitar_fit.json`: theta, knots, training t25 values (`Design.tall`, so `NaturalSpline` can be rebuilt), s, s_a, s_b,
  neg. log-likelihood, `starts_agree` (4-start and, if run, 12-start), `rerun12`, b_i per series, b_bar (no stage), and
  h on a 0.05 d grid for a rebuild check.
- `baselines.json`: template (shared sr, sf, b; per-series mu, log a), template and kernel CV lambdas with the
  mean CV error at every lambda, naive pooled mean, aligned-curve peak days and `tp_hat`. Kernel, functional and aligned
  mean curves are saved as values on a 0.05 d t25 grid. They are deterministic functions of the training data, so the
  scoring script rebuilds them with frozen code and must match these values to 1e-12.
- `train_bundle.json`: the 13 series as loaded (id, lab, t, y, temperature, sd_dig) and their SHA-256.
- `pred_sd.json`: reported-only cold predictive SDs for CRPS, defined as in `score_testA` (Gwanpua mixture
  sqrt(sigma^2 + mean s^2); naive SD of pooled log values; others lab-weighted cold residual RMS on training).

### 3.2 Development directions on the test scores (protocol section 3)
From the 6-lab LOLO. Gwanpua fold fits come from `evaluate_ac lolo` (`lolo_qss_k15_lw_b6_fold_parameters.csv`,
`_fold_f0.csv`). SITAR and the template are refitted per fold, with the template lambda chosen by nested 5-lab LOLO
using the same ported function. Held-out dev labs are predicted at their stated temperature, held-out test-A clusters
on the grid.
- Cold: shape score (centred log(y + 0.1) RMSE) per series with >= 3 points. Then the lab mean. Then
  d_j = Gwanpua v2 minus SITAR-type no-stage, for j = 1..6.
- Warm: log(y + 0.1) RMSE on points 3+, per series with >= 4 points (test-B rule). Then the lab mean. Then
  d_j = Gwanpua v2 minus template (CV prior). **[OPEN]** Both CAN09 series have 3 points, so warm d has 5 labs.
- Like-for-like: Gwanpua no-stage minus SITAR no-stage (cold, descriptive). All descriptive baselines are scored beside.
- Saved in `lolo_directions.csv` (per series and per lab, every model) and `directions.json`: d_j, mean d, sign
  ("Gwanpua better" if the mean is < 0), labs with d_j < 0, and the between-lab SD of d (ddof = 1; ddof = 0 saved
  beside, **[OPEN]** the text does not say).
- Built-in check: for dev-lab series, recomputed Gwanpua predictions must equal the `evaluate_ac lolo` points to 1e-9.

### 3.3 Warm margin D (protocol section 4)
D = 0.1 x the template (CV prior)'s 4-lab development warm score, computed from the saved
`results/ailsa_craig_fit/lolo_cvprior_qss_k15_lw_x4_points.csv` (model "Template (CV prior strength)", warm
predictions, points 3+, series RMSE, then lab mean, then mean of 4 labs). A read-only check today gives 0.463749
(labs 0.3751, 0.4236, 0.4240, 0.6322; it agrees with `stage5_x4_warm_per_lab.csv` and STATUS "0.464"), so
**D = 0.046375**. **[OPEN]** That saved score includes the two 3-point CAN09 series (1 scored point each). Under the
test-B ">= 4 points" rule it would be 0.4933 (D = 0.0493). The plan registers 0.046375, the score the protocol names,
and saves the other value beside it. Saved in `margin_D.json` with the source file's SHA-256.

### 3.4 Prior scales for the estimation path (3 <= G <= 5)
`prior_scales.json`: mu ~ N(0, 0.5^2) (fixed by the text). tau ~ half-normal with scale = 1x the between-lab SD of d
(headline), plus 0.5x and 2x, separately for cold (SD over 6 labs) and warm (SD of warm d over 5 labs; the warm
analysis uses d_j - D, which has the same SD).

### 3.5 Test-C inputs (section 4)
`jar_noise_sd.json`: the "6-lab development residual SD on the log scale, the same for both models". **Resolved
(resolution 6): headline = the 6-lab SITAR-type in-sample residual `s`** (smaller and model-neutral), the same for both
models. The 6-lab Gwanpua full-fit `sigma` (it includes model misfit) is the sensitivity; stage B is run with both. Also saved: `bootbank/` (section 4), `testc_provisional/`, and seeds.

### 3.6 Freeze record
`testB_step3.py freeze` writes `results/ailsa_craig_testB_step3/MANIFEST.json`. It holds the SHA-256 (LF-normalised)
of every file above, of the code files in 0.1 and `testB_step3.py`, and of the data CSV, plus the git HEAD, Python and
package versions, seeds and run times. It also writes `docs/ailsa_craig_testB_step3_FROZEN_FITS_<date>.md`, a table of
the same hashes with the headline quantities (active groups, directions, D, prior scales, jar SD, provisional test-C
intervals), "beside the frozen protocol", and appends a dated section to `docs/ailsa_craig_protocol_hashes.md`.
Committed and pushed before any sealed digitisation and before the test-C addendum. Any later refit is a logged deviation.

## 4. Test-C ratio prediction (Amendment 1 A3), both models

The bootstrap refits are the costly part and are done in step 3 (stage A). The jar count and reading schedule are set
only by the test-C addendum, so the simulation (stage B) is cheap and is rerun once the addendum exists. Its output is
the registered interval. Step 3 runs stage B with a provisional schedule only as a check.

**Stage A: bootstrap bank (`testB_step3.py bootbank`)**
1. Labs L = the 6 clusters (sorted). With `rng = default_rng(20261212)`, draw 2,000 multisets of 6 labs with
   replacement. Store them sorted, in draw order, in `bootbank/draws.csv`.
2. Find the distinct multisets. At most C(11, 6) = 462 exist; about 384 appear in 2,000 draws (checked by simulation:
   374-397). Each distinct multiset is refitted once; k = its order of first appearance in `draws.csv` (resolution
   10), and its seeds are fixed by k. That is the same distribution as a refit
   per draw, and it makes each refit reproducible.
3. Bootstrap sample: as in `evaluate_ac._boot_fit`, a lab drawn twice becomes two distinct labs (`lab#0`, `lab#1`;
   ids get `#k`). Stage lookups use the base id. The lab-weighted design is rebuilt on the bootstrap labs.
4. Gwanpua refit: the frozen `_boot_fit` procedure (`problem_from_meta` with the 6-lab options and sigma, 1 start
   from the 6-lab shared optimum with f0 at the prior mean and zero scales, plus 4 LHS starts `F.starts(q, 4,
   seed=1000+k)`, best by cost). `_boot_fit` returns only shared parameters, so the new `boot_fit_full` returns the best
   x, gaps (`gap_of` at each series' temperature), `gap_groups` on the bootstrap series (labs counted as drawn), and
   `ref_kind` at 15 and 25 C.
5. SITAR refit: `fit_sitar_rule` (df 5, rule 2r) on the bootstrap sample. Save theta, knots, tall, b_i, b_bar (no
   stage, lab-weighted) and `starts_agree`.
6. One JSON file per multiset (`bootbank/gw_<k>.json`, `sitar_<k>.json`), written atomically, so a crash resumes.
   Each file saves its multiset, its series ids, labs and temperatures, `AC_DEV_SET` and the data-file SHA-256;
   stage B refuses to run if `AC_DEV_SET` or the data hash differ (resolution 10).

**Stage B: simulation (`testB_step3.py testc --schedule <json> --jars J`)**
Inputs: the reading schedule per temperature (explicit times in days from harvest, daily plus every 12 h near the
peak, as the addendum fixes them; the same schedule for both models), J jars per cell (>= 3), `jar_noise_sd`,
noise seed 20261213.
1. Deterministic curves, cached per multiset k: for stage s in {MG, BR+} and T in {15, 25} C:
   - Gwanpua: `gv, gw = groups_k.get(s, groups_k["all"])`; `z = gw @ log(mech_cold_components(prob_k, shared_k, gv,
     {"t": sched_T, "temp": T}) + 0.1)` (lab scale 1).
   - SITAR: `z = h_k(sched_T * 2**((T - 25)/10) - b_bar_k)`. This is the same for MG and breaker (no stage), so SITAR
     has one interval for both stages.
2. For draw i = 1..2,000 with multiset k(i), each model and each cell: jar values
   `Y_j = max(exp(z + eps_j) - 0.1, 0)`, with `eps_j ~ N(0, sd^2)` iid over jars j = 1..J and readings. The same eps
   draws are used for both models (common random numbers).
3. Jar-mean curve `ybar = mean_j Y_j` (arithmetic, linear scale; resolution 7; the addendum applies the same rule to
   the observed data). Peak index = first arg-max; `t_peak = sched_T[idx]`;
   censored if idx is the last reading (kept at that day, A3).
4. `ratio_i = t_peak(15 C) / t_peak(25 C)` per stage. **All 2,000 draws are kept (resolution 8).** If the 25 C peak
   is at the first reading, ratio = +inf (the same rule for the observed ratio); other censoring as in A3.
5. Interval = 5th to 95th percentile of the 2,000 ratios (linear interpolation between order statistics, as `np.quantile`; +inf if the upper order statistic used is +inf). Report per stage and
   model: interval, median, share censored at 15 C and at 25 C, share +inf, and whether the Gwanpua and SITAR
   intervals overlap (share any value). Without discretisation, SITAR's ratio is exactly 2.0 by construction (A3).
6. Checks: the SITAR ratio with sd = 0 and a fine schedule equals 2.0; a curve whose peak is the last reading is
   censored. Report `ref_kind` at 15 C across the bank, because a missing take-off threshold at 15 C changes the
   Gwanpua gap reference.

**Cost.** One Gwanpua start on 13 series is about 1.1-1.2 CPU-min, scaled from the frozen 4-lab fit: 239 starts on
9 series in 37.9 min with 5 workers, about 0.8 min per start. Stage A for Gwanpua is about 384 x 5 starts x 1.2 min,
roughly 2,300 CPU-min (38 CPU-h), so **about 3-4 h on 12 workers** (range 2.5-6 h). The first 12 refits calibrate an
ETA that goes into the log. Stage A for SITAR is about 384 x 8-25 s, **about 10-15 min**. Stage B is about
384 x 4 cells x about 5-12 gap curves of ODE solves plus vectorised noise, **under 15 min**. Rerunning stage B at the
addendum takes the same time. Refitting each of the 2,000 draws separately would cost about 5x more for no gain.
Full 100-start multistarts per draw would cost about 50x more, which is not feasible.

## 5. Code changes (minimal)

1. **`model/ailsa_craig/fit_ac.py`, additive registry only.** Add three set ids, `testB_train6_T{22,19,25}_20261212`
   (suffixes `_b6`, `_b6t19`, `_b6t25`), each = the x4 exclusions plus `TESTB_TRAIN_EXTRA` = the 4 test-A headline
   series. Add `ASSUMED_TEMP[set_id]` (22, 19 or 25 C for those 4). `load_series` uses it only when the CSV temperature
   is missing and the active set lists the series. Add `CLUSTER_OF = {BAR12, CHY24, GAR24: "BTI"; WAN14: "HZAU"}`,
   applied by `lab_of` only when a testB set is active. No model, likelihood, prior, bound or start changes. Existing
   sets must give identical `DEV_SERIES` and `load_series` output (unit test). After this, `fit_ac fit`,
   `evaluate_ac lolo` (spawned workers inherit `AC_DEV_SET`) and `_ref_temps` work unchanged.
2. **New `model/ailsa_craig/testB_step3.py`** (driver; imports frozen modules, defines no model):
   `fit_sitar_rule`; `grid_log` (grid prediction for unknown-temperature series, with `T_GRID`/`W_GRID` imported
   from `score_testA` and asserted); `cv_lambda` (port of `lolo_lambda` plus the grid branch); cold and warm predictors
   wrapping the frozen functions; subcommands `sitar`, `baselines`, `directions`, `margin`, `bootbank`
   (`boot_fit_full` = `_boot_fit` plus x and gaps), `testc` and `freeze`. It prints timestamped progress with flush.
   A path guard refuses any path under `Codex_Editing_sealed`.
3. **New `scripts/ailsa_craig/run_testB_step3_<date>.sh`**, the wrapper in section 6.
4. **New `tests/test_ailsa_craig_testB_step3.py`**: existing sets unchanged; the b6 set has 13 series, 6 labs and
   22 C for the test-A series; the SITAR rule triggers a 12-start rerun on a forced disagreement; the test-C simulator
   gives SITAR ratio 2.0 with no noise, plus censoring, the +inf rule and the percentile with infinite values; the D recomputation
   equals 0.463749. Run with the 43 existing Ailsa Craig tests before any fit.

No change to `evaluate_ac.py`, `simulate_ac.py`, `baseline_*.py` or `score_testA.py`. `stage5_cv.py` is not used,
because it cannot score held-out test-A clusters on the grid. Its nested-CV logic is reproduced by `cv_lambda`.
Before running, one independent review of the driver against this plan (code given, not conclusions).

## 6. Run time, background runs, logs and commits

| Step | Command | Estimate (12-14 cores) |
|---|---|---|
| 0 | checks in 0.1, data hash, unit tests; commit code + tests | 5 min |
| a | Gwanpua 6-lab full fit (100 starts, 12 workers) | 30-60 min |
| b | Gwanpua 6-lab LOLO (6 folds in parallel) | 30-45 min |
| c | SITAR + baselines + CV lambdas + directions + D | 15-25 min |
| d | bootstrap bank (Gwanpua + SITAR) | 3-6 h |
| e | test-C stage B, provisional schedule | 15 min |
| f | sensitivity T19 and T25 (steps a-c each) | about 3 h |
| g | freeze: manifest, record file, hashes section | 5 min |
| | **Total wall clock** | **about 8-11 h (overnight)**; primary frozen quantities about 1.5-2 h; test-C bank 3-6 h more |

- **Background:** the whole wrapper runs detached (Claude: Bash `run_in_background`; by hand:
  `nohup bash scripts/ailsa_craig/run_testB_step3_<date>.sh >/dev/null 2>&1 &`). Each step writes stdout to
  `results/ailsa_craig_testB_step3/_<step>.out`. The wrapper's `note()` appends `<step> rc=<n> $(date -Iseconds)` to
  `results/ailsa_craig_testB_step3/run_step3_<date>.log`. The driver prints `[ISO time] k/n` progress lines, and the
  bootstrap adds an ETA every 12 refits. Steps a-c run in order, then d, then f (f can share cores with d at reduced
  workers if needed). Every step skips work whose output already exists, so a stopped run restarts where it stopped.
- **Commits after each step** (a, b, c, every 64 bootstrap multisets and at the end of d, e, each sensitivity set, g),
  by explicit path only:
  `git add -- results/ailsa_craig_testB_step3 results/ailsa_craig_fit/*_b6*` then
  `git -c "user.name=David Cui" -c user.email=connor-cui@users.noreply.github.com commit -q -m "Test B step 3: <step> (automatic checkpoint) (AI-written, Claude)" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- <same paths>`,
  then `GIT_TERMINAL_PROMPT=0 git push -q origin ailsa-craig-tomato`. If the push is rejected: `git pull --rebase -q`,
  then push again. Never force. Never stage `model/hass_direct_ml/`, `docs/hass_*`, `reports/SUMMARY.md`, PDFs or
  secrets. A commit failure never stops the run.
- After g, the run session updates `docs/ailsa_craig_STATUS.md` and logs the registry edit and every [OPEN] resolution
  in the deviations log. Then the test-C addendum takes J and the schedule, reruns stage B on the frozen bank, and is
  hashed before harvest.

## 7. Open points the frozen text does not settle (all marked above)

1. Temperature of the test-A clusters in training: 22 C primary, 19 and 25 C sensitivity (section 2).
2. BTI network = one lab for weights, scales, folds and group counts (0.2).
3. Secondary CHY24-20H/-15H left out of training (0.2).
4. Additive training-set registry in frozen `fit_ac.py`: clarification or deviation (0.1).
5. Warm eligibility: CV lambdas keep the frozen ">= 3 points"; directions use the test-B ">= 4 points", so CAN09 has
   no warm d (1, 3.2).
6. D uses the saved 0.463749, which includes CAN09's 3-point series; the >= 4-point variant is reported beside (3.3).
7. SD of d: ddof = 1 headline (3.2).
8. Jar noise: SITAR-type 6-lab residual s (headline), Gwanpua full-fit sigma as sensitivity (3.5).
9. Jar-mean scale (linear); a 25 C peak at the first reading gives ratio +inf, all draws kept (section 4).
10. Bootstrap refits cached per distinct lab multiset, using the frozen `_boot_fit` start budget (section 4).
11. Aligned mean curve stage rule: v1 (descriptive only) (section 1).
12. The "every 12 h near the peak" schedule must be explicit times in the addendum, the same for both models. SITAR
    no-stage necessarily predicts the same ratio interval for both stages.

## 8. Resolutions (2026-12-12)

All [OPEN] points were resolved before any refit, in `docs/ailsa_craig_deviations_log.md`, row "Test-B step 3
(6-lab refit) resolutions" (8e3c19c): 22 C primary with grid scoring of held-out test-A clusters and 19/25 C
sensitivity; BTI one lab; early-harvest series out; registry edit = clarification; D = 0.046375; jar noise = SITAR
s (Gwanpua sigma sensitivity); linear jar mean; all 2,000 draws kept, +inf for a first-reading 25 C peak; aligned
curve v1; seed 1000+k with k = order of first appearance; bootstrap files carry ids, labs, temperatures, and the
test-C step checks AC_DEV_SET and the data hash. Points 5 (warm eligibility) and 7 (ddof = 1) stand as planned.
