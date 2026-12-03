# Critique of the validation and machine-learning decisions (Ailsa Craig fit, Stages 3-4)

Reviewer stance: independent and skeptical. Every number below marked "recomputed" was produced
from the saved CSVs by scripts in the scratch area
(`C:\Users\cslha\AppData\Local\Temp\claude\689210968ad53787\acfd8543-134a-4b03-b5cf-e5502c209483\scratchpad\critic\a1.py`,
`a2.py`, `a3.py` in that same folder). No project file other than this note was changed. The stage-4
functions were imported read-only (`stack`, `krr`, `lab_scores`); `main()` was never called, so no
results file was overwritten.

Abbreviations: LOLO = leave-one-lab-out; "mech" = Gwanpua model `qss_k15`; C = the 0.1 offset in
log(y + C); f0 = f_clim,0.

## Overall verdict and prioritised issue list

### Takeaway
LOLO by lab, refitting inside folds, and paired per-lab comparisons are sound. But both Stage 4
"WORKS" verdicts are fragile. With a t-interval instead of the percentile bootstrap, both fail. Both
also fail after a multiplicity correction. The cold-start "mechanistic is worst" result mostly comes
from a cold-start rule that ignores temperature, which pushes all three 20 C mature-green series below
the model's take-off threshold. The naive cold baseline is weaker than a simple population mean
curve, and that mean curve beats every candidate.

### Cited Findings (prioritised issues; details in the sections below)
| # | Severity | Issue | Fix (short) |
|---|---|---|---|
| 1 | Critical | Cold mech f0 = stage median, ignoring temperature. Fitted f0 is confounded with temperature, so all 3 MG series at 20 C are predicted never to ripen (max prediction 0.0001-0.002 against observed peaks of 2.4-12.2). The plan calls this a "fit failure". | Take f0 from a stage x temperature model fitted on training labs, and project it above the take-off threshold at the series temperature. |
| 2 | Critical | The decision rule as coded is weaker than it looks: the percentile bootstrap with 8 labs under-covers, there is no multiplicity control, the parent is the reference instead of the best baseline, and the "beats shuffled control" criterion is not implemented in `decide()`. | Use an exact sign-flip test, name one primary comparison per task, compare against the best baseline, and implement the control criterion. |
| 3 | Major | The warm-start priors are not comparable. The template gets population (training-median) priors; mech gets an avocado-centred, nearly flat f0 prior. Two points are often flat (uninformative), so the result is mostly a test of the priors. | Give mech an empirical population prior on logit f0 (training fold, by stage and temperature), and run a prior-sensitivity check for both models. |
| 4 | Major | The naive baselines are too weak. A lab-weighted population mean curve gives cold 0.746-0.841, beating naive (0.883), template (0.953) and every candidate. | Add a "population mean curve" baseline (cold), plus a mean curve scaled to the first 2 points (warm). |
| 5 | Major | Residual KRR is no better than a 2-parameter linear recalibration; its hyperparameters sit on the grid edges; cold KRR trains only on points 3+; the shuffle control is coded differently from its comment and is weak. | Add bias and linear-recalibration competitors, widen the grid, fix the training filter, and use a lab-block permutation. |
| 6 | Major | Post-hoc changes from the plan: stacking partner = template (chosen after Stage 3), KRR features changed, the hierarchical covariate candidate was skipped, extensions were designed after the LOLO results, the control type changed, and Stage 4 ran although the Stage 3 gate failed. | Record a deviations log; label post-hoc candidates "exploratory". |
| 7 | Major | Locked test set A is not pristine for the template and stacking claims: the template family and Q10 were chosen on fits that included all test-A series, before the plan was written. | Disclose this; treat test-A template/stacking results as partially exposed; freeze everything before scoring. |
| 8 | Minor | Stacking weight chosen on predictions from fold models that included the held-out lab (second-level leakage). | Impact is negligible here (flat optimum); state it, or run a nested LOLO. |
| 9 | Minor | Equal lab weighting with very unequal scored points: CAN09 warm = 1 scored point per series. The index-based warm start gives unequal time coverage. | Report the number of scored points; set a minimum; add a time-based warm-start variant. |
| 10 | Minor | Rankings near the top depend on C: at C = 0.01 the template beats stacking (warm); at C = 1 the template is best (cold). | Report a C sensitivity table; pre-specify C. |
| 11 | Minor | The label "Gwanpua + stacking" is 65-75% template (warm) and about 100% template (cold). | Rename it "template + 25% Gwanpua blend". |

### Inferences
- With 8 labs, the study can support only one or two confirmatory comparisons per task. Everything
  else should be reported as exploratory.

### Gaps
- No version control, so I could not see exactly what changed in `evaluate_ac.py`, `fit_ac.py` and
  `stage4_ml.py` (modified 19:16-19:18) before the `qss_k15` LOLO re-run at 19:33, after the Stage 3
  audit (16:46). The re-run's summary numbers match the Stage 3 audit, so the change was probably the
  points export and extension support, but this is unverified.

## Q1. Warm start: is fitting f0 + lab scale on the first 2 points fair, and are the priors comparable?

### Takeaway
Two points for two parameters is an exactly determined fit, so the priors decide the answer whenever
the two points are flat. The template's priors are informative population priors; mech's f0 prior is
not. The warm comparison is therefore tilted toward the template, and the stacking gain is concentrated
in exactly the labs where this matters.

### Cited Findings
- Mech warm residuals: data / `prob.sigma` (0.4535); f0 prior N(logit 0.24, 2.5) on the logit scale;
  log lab-scale prior N(0, 0.6), bounded to [-3, 3] — [evaluate_ac.py L150-167](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/evaluate_ac.py); [fit_ac.py L49-50](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/fit_ac.py); sigma in [fit_qss_k15.json](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/fit_qss_k15.json)
- Template warm residuals: data / 0.3; mu prior N(training median mu, 5 d); log a prior N(training
  median log a, 1), unbounded — [evaluate_ac.py L175-184](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/evaluate_ac.py)
- Mech's f0 prior is centred on the avocado value 0.24, but the fitted tomato f0 values are 0.108-0.228
  (CAN09 red-ripe 0.398). With SD 2.5 on the logit scale it is nearly flat. The template's priors are
  centred on the training-fold medians, which makes them empirical-Bayes population priors — [fit_qss_k15.json](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/fit_qss_k15.json)
- Relative to its residual SD, mech's amplitude prior is tighter (0.4535/0.6 = 0.76) than the
  template's (0.3/1 = 0.30), so the template trusts its two points more on amplitude and borrows more
  on timing. (Computed from the constants above.)
- The first two points are nearly flat in several series: YOK09 0.14/0.15, SAL07 0.83/0.83, MA16-MG1
  0.002/0.002 (recomputed from [lolo_qss_k15_points.csv](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/lolo_qss_k15_points.csv)).
  For MA16-MG1 the mech warm prediction stays at about 0.002 for all 12 days (sub-threshold
  solution). Warm log-RMSE: mech 3.325, naive 3.326, template 1.184 (recomputed).
- The stacking warm gain is concentrated: per-lab gains are YOK09 +0.665, MA16 +0.637, CAN09 +0.225,
  ITO21 +0.158, WU26 +0.150, GAM20 +0.069, SAL07 -0.027, LI20 -0.059. YOK09 + MA16 supply 72% of the
  total. Without them the mean gain is 0.086 (recomputed from [stage4_warm_per_lab.csv](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage4_warm_per_lab.csv)).
- The "first 2 points" are defined by index, not time. The second known point falls at day 0.5 (LI20),
  1 (MA16, SAL07), 2 (CAN09, ITO21, WU26, YOK09) or 6 (GAM20, whose series start at day 4). The number of
  scored points ranges from 1 (CAN09, n = 3) to 10 (MA16-MG1, YOK09) (recomputed).
- The plan pre-specified the 2-point warm start as mirroring Gwanpua's validation — [ailsa_craig_fit_plan.md L56-57](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md)

### Inferences
- Parameter count is equal (2 vs 2), so the design is fair in that sense. It is unfair in prior
  informativeness. When both points sit on the pre-climacteric baseline, only a population timing prior
  can place the peak. The template has one; mech does not.
- The plan says a sub-threshold f0 is a fit failure, yet `mech_warm` accepts it silently (MA16-MG1).
- Fix: centre mech's warm f0 prior on the training-fold distribution of logit f0 (by stage and
  temperature), with the training-fold SD. Reject or penalise sub-threshold solutions. Run both models
  with prior SDs x0.5 and x2. Also report k = 3 points and a time-based warm start (e.g., the first
  2 days at 25 C-equivalent).

### Gaps
- I did not re-run `mech_warm` with a population prior, because that needs the fold Problem objects.
  The size of the effect is therefore an inference, not a measurement.

## Q2. Baselines: is the template fair, and are the naive baselines adequate?

### Takeaway
The template is a strong, appropriate competitor. Its Q10 = 2 time scaling is close to mech's
effective temperature factor, and its shape is refit inside every fold. The naive baselines are too
weak, which makes "nothing beats naive in cold start" misleading.

### Cited Findings
- The template shape (sr, sf, b) is refit on the 7 training labs in each fold: `fit_template(train)`
  inside `_lolo_fold`. Residuals are weighted 1/sqrt(n) per series, with no priors in training — [evaluate_ac.py L128-146, L225](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/evaluate_ac.py)
- Q10 = 2 means time scaling of 2^0.5 = 1.41 between 20 and 25 C. Mech's kclim with Ea = 59 kJ/mol
  gives exp(59000/8.314 x (1/293.15 - 1/298.15)) = 1.50, about Q10 2.25 (computed). Neither temperature
  factor is fitted, so neither model gets an advantage here.
- Naive cold = a constant equal to the pooled mean of log(y + C) over all training points, so long
  series dominate. Naive warm = the raw-scale mean of the first 2 points, a constant — [evaluate_ac.py L226, L234-235](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/evaluate_ac.py)
- The plan named the naive baseline as "persistence/mean curve", but only constants were implemented — [ailsa_craig_fit_plan.md L61](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md)
- A lab-weighted population mean curve (Gaussian smoother of training labs' log(y + 0.1) on 25 C-equivalent
  days) gives cold LOLO 0.746 (bandwidth 1 d), 0.781 (2 d) and 0.841 (4 d). Compare naive 0.883,
  template 0.953, KRR 0.905, mech 1.624 (recomputed, a2.py). Caveat: I tried the three bandwidths after
  seeing the results, but all three beat naive and every candidate.
- Cold peak-day error (mean absolute, lab-weighted): mech 1.92 d, template 2.38 d (recomputed from
  [lolo_qss_k15_predictions_scores.csv](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/lolo_qss_k15_predictions_scores.csv)).
  The plan listed peak-day error and peak-height ratio as metrics, but Stage 4 does not use them.

### Inferences
- The Stage 4 audit's claim that "nothing beats the naive constant" for a new lab holds only against
  constants. A time-varying mean curve does better than all candidates. The correct bar for cold start
  is the mean curve.
- A constant naive warm baseline for rising curves is a strawman. A fairer warm naive is the
  population mean curve shifted vertically to match the first 2 points (1 parameter).
- On peak timing, mech's cold predictions are not worse than the template's. The log-RMSE gap is driven
  by a few near-zero predictions (Q3), which the log metric amplifies (Q7).

### Gaps
- The template warm priors (sd 5 on mu, 1 on log a, residual 0.3) are not justified anywhere I could
  find. No sensitivity analysis for them exists.

## Q3. Cold start: stage-median f0 and scale 1

### Takeaway
The cold rule ignores temperature, but the fitted f0 absorbs temperature. Every 20 C mature-green
series is therefore predicted below the take-off threshold, and those three series produce most of
mech's cold deficit. This is a flaw in the evaluation, not evidence about the mechanism.

### Cited Findings
- Cold f0 = median of training-fold f0 within the start-stage group (MG / lateMG / BR+); lab scale 0
  on the log scale (factor 1) — [evaluate_ac.py L170-172, L220-224](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/evaluate_ac.py)
- Full-fit f0 for MG series: 20 C series SAL07 0.2285, GAM20-MG 0.161, CAN09-MGH 0.1606 (mean 0.183).
  24-25 C series MA16-MG1 0.1078, LI20 0.1375, WU26 0.1205, YOK09 0.1151 (mean 0.120) — [fit_qss_k15.json](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/fit_qss_k15.json)
- Maximum cold prediction against maximum observed (recomputed): CAN09-MGH 0.0009 vs 2.39; GAM20-MG
  0.0001 vs 7.29; SAL07 0.0019 vs 12.15. Every 24-25 C series takes off (max prediction 5.5-10.6).
  Cold log-RMSE for those three series: 2.77, 3.35 and 4.07 — the three largest in [lolo_qss_k15_predictions_scores.csv](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/lolo_qss_k15_predictions_scores.csv)
- Plan: "a series whose fitted f0 sits below the take-off threshold is a fit failure, not a 'late
  ripening' prediction". The take-off condition Vmax·kclim·f0(1-f0)/(Km_clim + C) > kdiff depends on
  temperature, because kclim (Ea 59 kJ/mol) slows more than kdiff (Ea 19 kJ/mol) at 20 C — [ailsa_craig_fit_plan.md L36-39, L27](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md)
- The Ea-free variant improved cold start (1.37 vs 1.62), which is consistent with temperature being
  handled imperfectly — [stage3_audit.md](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage3_audit.md)
- The template cold prediction works in 25 C-equivalent time (Q10 scaling), so its stage medians are
  temperature-adjusted, unlike mech's — [evaluate_ac.py L187-191](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/evaluate_ac.py)

### Inferences
- Critical. The mech cold comparison penalises a known, plan-documented failure mode that the cold rule
  itself creates. Fix: in each training fold, regress logit f0 on stage + temperature (this is plan
  candidate 1, the "covariate model for f_clim,0", which was never run). Alternatively, take the median
  of f0 converted to an equivalent "time-to-take-off at the series temperature". Then project f0 to at
  least the take-off threshold at the held-out series' temperature. Report the cold Ea-free variant
  alongside.
- Scale 1 is reasonable (the sum-to-zero lab prior makes 1 the "typical lab"), and the template's cold
  amplitude (median log a) is the analogue.

### Gaps
- Fold-level f0 values are not saved (`lolo_*_fold_parameters.csv` holds only the shared
  parameters), so I could not confirm the exact fold medians that fell below threshold.

## Q4. Stacking: leakage, weight selection and framing

### Takeaway
The leakage concern is real in principle but negligible in practice: the weight curve is flat, and
every fold picks the global optimum. The bigger problem is framing. The "addition to Gwanpua" is mostly
the template, and the evidence that Gwanpua adds anything to the template is weak.

### Cited Findings
- The weight for held-out lab L is chosen on the other 7 labs' LOLO predictions. Each of those came
  from a fold model trained with lab L included, so information from L enters the weight choice — [stage4_ml.py L49-69](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/stage4_ml.py)
- Warm mean error against w, over all 8 labs (recomputed): w = 0 → 0.562, 0.2 → 0.526, 0.25 → 0.522,
  0.3 → 0.523, 0.35 → 0.527, 0.5 → 0.553, 1 → 0.763. Fold choices were 0.25-0.35 — [stage4_details.json](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage4_details.json)
- Cold weights are 0-0.15, so cold "stacking" is essentially the template: stacking cold 1.009 vs
  template 0.953; 0/8 labs better than the template (recomputed).
- Stacking vs template, warm: +0.027 mean, 7/8 labs, exact sign-flip one-sided p = 0.33, Wilcoxon
  p = 0.098 (recomputed, a1.py). Template vs Gwanpua alone: +0.201, two-sided sign-flip p = 0.23.
- Fold shared parameters are stable (Vmax 0.089-0.113, kclim 0.165-0.187) — [stage3_audit.md](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage3_audit.md)
- The general principle: tuning on the same CV predictions used for evaluation biases the
  estimates; nested CV avoids this — [Varma & Simon 2006, BMC Bioinformatics](https://doi.org/10.1186/1471-2105-7-91); [Cawley & Talbot 2010, JMLR](https://jmlr.org/papers/v11/cawley10a.html) (references from reviewer knowledge, not re-fetched this session)
- Stacking (Wolpert's stacked generalisation) is meant to learn level-2 weights from level-1
  out-of-sample predictions — [Wolpert 1992, Neural Networks](https://doi.org/10.1016/S0893-6080(05)80023-1) (not re-fetched)

### Inferences
- Minor: since w is effectively one global constant on a flat optimum, leakage likely changes the score
  by less than 0.01. A clean alternative is to fix w = 0.25 a priori and report the range of scores over
  w in [0.15, 0.45] (all 0.522-0.541, all below the template's 0.562). The fully clean alternative is a
  nested LOLO with 28 pair-held-out fits, expensive and probably unnecessary.
- The plan's candidate was "stacking of 2-4 mechanistic variants". Stacking with the empirical
  template was chosen after Stage 3 showed the template won the warm start (post hoc; see Q8).
- The accurate claim is: "a 75/25 template/Gwanpua blend matches or slightly beats the template alone
  (+0.027, not significant), and clearly beats Gwanpua alone". That is not evidence that ML improved
  the mechanistic model.

### Gaps
- No nested-LOLO run exists, so the leakage size is bounded by argument, not measured.

## Q5. Residual kernel ridge (KRR) and the shuffled control

### Takeaway
KRR learns a shrinkage of the log prediction toward a constant. A 2-parameter linear recalibration
matches it. The cold "success" is KRR learning to ignore the mechanistic prediction. The shuffled
control is weak and is coded differently from its description.

### Cited Findings
- Features: (25 C-equivalent day / 10, log predicted level). Grid: length scale {0.5, 1, 2}, ridge
  {1, 3, 10, 30}. Inner LOLO on the 7 training labs selects them — [stage4_ml.py L77-119](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/stage4_ml.py)
- The chosen values are at the grid edge: length scale 2.0 in 14/16 folds (1.0 in 2), and ridge 1.0
  (the least shrinkage) in 14/16 — [stage4_details.json](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage4_details.json)
- A length scale of 2 in units of 10 days spans 20 days, the whole time range, so the time feature is
  nearly constant and KRR becomes mainly a function of predicted level (inference from the feature scaling).
- `_krr_fit_predict` always filters training to Index >= 2, even for the cold task, which is scored on
  all points (training/scoring mismatch) — [stage4_ml.py L84](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/stage4_ml.py)
- Shuffle control: the comment says it "permute[s] residual vectors across labs (keeps within-lab
  structure)", but the code permutes all points globally; `labs` and `ul` are unused — [stage4_ml.py L87-91](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/stage4_ml.py)
- The plan specified a "covariate-permutation control" — [ailsa_craig_fit_plan.md L106](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md)
- Simple competitors fitted on the other 7 labs' residuals (recomputed, a2.py): warm linear
  recalibration log y = a + b·log pred gives 0.563 (6/8 labs better than mech), vs KRR 0.599. Cold
  linear recalibration 0.914 vs KRR 0.905. Bias-only: warm 0.878, cold 1.839 (worse than mech).
- The recalibration slopes b are 0.20-0.35 (warm) and 0.01-0.15 (cold) (recomputed, a3.py). So the
  recalibrated cold prediction is nearly a constant, the naive model.
- Permutation tests of model performance, and the choice of null (permuting labels vs. features), are
  discussed in [Ojala & Garriga 2010, JMLR](https://jmlr.org/papers/v11/ojala10a.html) (not re-fetched)

### Inferences
- Major. "Cold KRR WORKS vs Gwanpua" means "replacing Gwanpua's cold prediction with roughly a constant
  helps", which the naive baseline already shows. The decision rule should compare KRR against the best
  baseline (naive or mean curve), where it loses (-0.022, 4/8 labs; recomputed).
- A globally shuffled target is white noise, so KRR with ridge 1 fits noise and loses. The control
  therefore shows the pipeline does not leak held-out targets, which is useful. It does not show that
  KRR learns structure beyond recalibration.
- Fixes: (a) add bias-only and linear-recalibration competitors as the "simplest ML"; (b) extend the
  grid (length scale 4-8, ridge 0.3) or use marginal-likelihood GP hyperparameters, and report boundary
  hits; (c) use lab-block permutation (whole residual vectors swapped between labs, matched by
  time-index) as written in the comment; (d) remove the Index >= 2 filter for cold; (e) use a separate
  RNG for the shuffle so the bootstrap seeds do not depend on call order.

### Gaps
- None material.

## Q6. Decision rule: thresholds, bootstrap with 8 labs, multiple comparisons

### Takeaway
The rule has sensible components (effect size, consistency, no-harm). But the percentile bootstrap
over 8 labs is anti-conservative, there is no multiplicity control, and two stated criteria are not
coded. Both "WORKS" verdicts fail under a t-interval or a Holm correction.

### Cited Findings
- `decide()`: margin = 10% of the parent's mean; percentile bootstrap over labs (4000 draws); >= 6 of 8
  labs better; worst lab > -3 x margin. It does NOT check the shuffled control, although the docstring
  and audit list "beats its shuffled control". Stacking has no control at all — [stage4_ml.py L12-15, L123-136](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/stage4_ml.py); [stage4_audit.md](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage4_audit.md)
- The plan's rule also requires "point the same way on locked test set A". This is absent from the
  code and from the audit's "WORKS" labels — [ailsa_craig_fit_plan.md L104-107](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md)
- Recomputed paired tests on per-lab differences (a1.py):
  - Stacking warm vs Gwanpua: +0.227; bootstrap CI 0.059 to 0.417 (saved), but t-interval -0.005 to
    0.460; exact sign-flip one-sided p = 0.0195, two-sided 0.039; Wilcoxon one-sided 0.0195.
  - KRR cold vs Gwanpua: +0.719; bootstrap 0.226 to 1.370 (saved), t-interval -0.041 to 1.479; sign-flip
    one-sided p = 0.0117.
  - Extension "ripe" cold: sign-flip one-sided p = 0.035; KRR warm 0.066.
  - Holm over the 10 candidate rows (8 real candidates + 2 controls): stacking warm 0.176, KRR cold
    0.117. Over 8 real candidates: 0.156 and 0.094. Neither survives.
- Smallest attainable exact one-sided p with 8 labs is 1/256 = 0.0039. P(>= 6/8 labs better | no effect)
  = 0.145 (computed).
- Coverage simulation (a3.py, 2000 reps, n = 8): the nominal 95% percentile bootstrap covers 0.876 for
  normal data and 0.789 for skewed (lognormal) data. The t-interval covers 0.842 for skewed data.
- Holm's step-down procedure — [Holm 1979, Scand. J. Statistics](https://www.jstor.org/stable/4615733) (not re-fetched)
- The margin is relative to the parent, so a bad parent makes it easy. Cold margin 0.162 and no-harm
  limit 0.487 log units (about 1.6-fold), while the parent trails naive by 0.741 — [stage4_decisions.csv](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage4_decisions.csv)
- Stacking warm passes ">= 6/8" exactly at the threshold — [stage4_decisions.csv](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage4_decisions.csv)

### Inferences
- Critical for the claims. The "WORKS" labels should become "promising, not confirmed" until the
  following fixes are in place:
  1. Replace the bootstrap with the exact sign-flip (randomisation) test on the 8 per-lab differences,
     or a t-interval as a cross-check.
  2. Pre-register one primary comparison per task. For warm, I suggest "best addition vs template";
     for cold, "best addition vs population mean curve". Holm-adjust the rest or call them exploratory.
  3. Require beating the best baseline as well as the parent.
  4. Implement the control and test-A criteria in code, or drop them from the stated rule.
- The thresholds are judgment calls. 10% and 3x are defensible as practical-relevance filters, but they
  are not significance controls. With only 8 labs, an absolute margin (e.g., 0.05 log units) plus the
  exact test is easier to interpret than a percentage of a parent that varies by task.

### Gaps
- Whether the rule's 8-lab adaptation was written before Stage 3 results: the plan file's mtime (13:42)
  predates fitting, so it appears pre-specified.

## Q7. Metric choices: the 0.1 log offset and equal lab weighting

### Takeaway
The main qualitative conclusions survive changes in C and in weighting: stacking beats Gwanpua (warm),
and Gwanpua is worst in cold start. Close rankings among the top models flip, and the cold mech penalty
is partly an artefact of how a small C treats near-zero predictions.

### Cited Findings (all recomputed, a2.py; stacking and KRR re-selected at each C)
| C | Warm ranking (best first) | Cold ranking (best first) |
|---|---|---|
| 0.01 | Template 0.589 < Stack 0.601 < KRR < Gwanpua 0.872 | Naive 0.968 < KRR 0.994 < Template 1.095 ... Gwanpua 2.223 |
| 0.1 | Stack 0.536 < Template 0.562 < KRR 0.599 < Gwanpua 0.763 | Naive 0.883 < KRR 0.905 < Ripe 0.941 < Template 0.953 ... Gwanpua 1.624 |
| 1.0 | Stack 0.396 < KRR 0.421 < Template 0.427 < Gwanpua 0.536 | Template 0.594 < Naive 0.609 < Ripe ... KRR 0.649 ... Gwanpua 0.894 |
- The stacking-vs-Gwanpua relative gain is 26-31% with 6/8 labs at every C. The cold KRR gain is 27-55%
  with 7/8 labs at every C.
- Series-weighted vs lab-weighted means at C = 0.1: warm stack 0.535/0.536, template 0.535/0.562,
  Gwanpua 0.801/0.763. Cold naive 0.876/0.883, template 0.832/0.953, KRR 0.895/0.905. So the
  template ties stacking on series weighting, and beats naive in cold start on series weighting.
- CAN09's warm lab score rests on 1 scored point per series (3-point series); its stacking score of
  0.023 comes from 2 points in total — [lolo_qss_k15_points.csv](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/lolo_qss_k15_points.csv)
- The plan pre-specified log(y + 0.1) and equal weight per lab — [ailsa_craig_fit_plan.md L30, L59-60](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md)

### Inferences
- Minor. Keep C = 0.1 as primary (pre-specified), and publish the C table. Do not claim "stacking beats
  the template" or "KRR is second-best in cold start", because both depend on C or on weighting.
- Equal lab weighting matches the "new lab" target. Add the number of scored points per lab, require at
  least 3 scored points (or drop CAN09 from the warm task), and report series-weighted results as a
  sensitivity check.

### Gaps
- Changing C here changes only scoring and level-2 learning, not the level-1 fits (which used C = 0.1 in
  their objectives). A full sensitivity analysis would refit, which I did not do.

## Q8. Were choices tuned after seeing results, and are the locked test sets still clean?

### Takeaway
Several Stage 4 choices were made after the Stage 3 results and differ from the plan. Test set A was
used, before the plan was written, in the exploratory fits that chose the template's functional form.
The mechanistic model is largely unaffected; the template and stacking claims on test A are not clean.

### Cited Findings
- The resemblance analysis that chose the template family (asymmetric Gaussian + baseline) and Q10 = 2
  ran at 13:21 on 17 detached series. These included all of test A: BAR12-F4B-AC, CHY24-F1F-30H/20H/15H,
  GAR24-F4B-C, WAN14-F5B-AC — [resemblance_per_study.csv](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig/detached_only/resemblance_per_study.csv); [analyse_resemblance.py L15-19](file:///D:/Connor's_Drive/Codex_Editing/scripts/ailsa_craig/analyse_resemblance.py)
- The plan was written at 13:42 and calls test A "never used for any choice" — [ailsa_craig_fit_plan.md L47](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md) (file timestamps from directory listing)
- In LOLO the template's shape parameters are refit on development labs only (good), so only the
  functional form and Q10 are exposed — [evaluate_ac.py L128-146](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/evaluate_ac.py)
- Deviations from the plan's Stage 4: candidate 1 (hierarchical covariate model for f0) was not run;
  candidate 2 changed from "2-4 mechanistic variants" to mech + empirical template; candidate 3 changed
  from "GP on time and temperature" to KRR on time and predicted level; the "covariate-permutation"
  control became a target shuffle — [ailsa_craig_fit_plan.md L99-107](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md); [stage4_ml.py](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/stage4_ml.py)
- The extensions "ripe" and "tail" were fitted at 19:23-19:27, after the Stage 3 audit (16:46)
  identified the asymmetric-peak limitation. They are post-hoc model expansions — [stage3_audit.md](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage3_audit.md); [stage4_audit.md](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage4_audit.md)
- The plan says Stage 4 runs "only after Stage 3 passes". The Stage 3 audit says the predictive gate
  FAILS and lists options needing a decision. Stage 4 then ran — [ailsa_craig_fit_plan.md L99](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md); [stage3_audit.md](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage3_audit.md)
- Locked test sets have not been scored — [stage4_audit.md](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage4_audit.md)
- `STAGE` assigns start stages to the test-A series (labels only; no fitting) — [evaluate_ac.py L34-38](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/evaluate_ac.py)

### Inferences
- Major. These choices are not misconduct; the audits are candid. But the post-hoc candidates (stacking
  with the template, the extensions, KRR features) should be labelled exploratory, and a deviations log
  should be added to the plan. Grid searches (stacking w, KRR grid) and variant choices (dev_full,
  qss_k10/15/25, Ea-free) widen the garden of forking paths.
- For test A: disclose that the template form was chosen with test-A curves visible. Freeze every fix
  from this critique, and how T = 22 ± 3 C is handled (point estimate or range), before scoring. Score
  each frozen model once. Test B (on-vine) appeared only in the non-detached resemblance run (raw-curve
  figures), so treat it as viewed but not fitted.

### Gaps
- Whether the user explicitly approved proceeding to Stage 4 after the failed gate is not recorded in
  the files I read.

## Q9. Decisions I agree with, and why

### Takeaway
The core validation architecture is good. The problems are in the details of the baselines, the priors
and the inference, not in the overall design.

### Cited Findings
- Grouping by lab (not series) for LOLO matches the main nuisance structure (assay and lab scale) and
  the deployment question (a new lab); grouped/blocked CV is recommended when data are clustered — [ailsa_craig_fit_plan.md L43-46](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md); [Roberts et al. 2017, Ecography](https://doi.org/10.1111/ecog.02881) (not re-fetched)
- Everything is refit inside each fold: shared kinetics (starting from the full-data optimum plus 12
  fresh Latin-hypercube starts), stage-median f0 from training series only, and template shape from
  training labs only. This prevents first-level leakage — [evaluate_ac.py L204-226](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/evaluate_ac.py)
  - Small caveat: starting each fold from the full-data optimum (which saw the held-out lab) could bias
    which local optimum is reached. With 12 fresh starts and stable fold parameters, the risk is low.
- Level-2 additions use only saved out-of-lab predictions, and KRR hyperparameters come from a proper
  inner LOLO — [stage4_ml.py L98-119](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/stage4_ml.py)
- Paired per-lab comparisons on identical folds, reporting labs improved and worst-lab harm, not only a
  mean — [stage4_ml.py L123-136](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/stage4_ml.py)
- An empirical, strong baseline (the template) instead of only a strawman; the warm start scored only on
  points not used for fitting; MAPE reported for comparison with Gwanpua — [evaluate_ac.py L194-201, L238](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/evaluate_ac.py)
- Data splits, metric and decision rule were written before fitting. Locked tests are still unscored,
  and a critique was scheduled before test scoring — [ailsa_craig_fit_plan.md](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md); [stage4_audit.md](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage4_audit.md)
- Honest negative reporting: the extensions fail, KRR warm is unconfirmed, and nothing beats naive in
  cold start against Gwanpua — [stage4_audit.md](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/stage4_audit.md)
- Excluding UDE/neural terms at this data size, and using log(y + C) for heteroscedastic data spanning
  0-20 — [ailsa_craig_fit_plan.md L30, L103](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md)

### Inferences
- The fixes are cheap. Only the cold rule (Q3), the mech warm prior (Q1) and the added baselines (Q2)
  need new predictions, and none of them needs new shared-parameter refits, given saved fold optima.
  The decision-rule changes (Q6) can be re-run from the saved CSVs.

### Gaps
- `lolo_*_fold_parameters.csv` does not save per-series fold f0 or lab scales. Saving them would make
  the cold and warm fixes cheaper and auditable.
