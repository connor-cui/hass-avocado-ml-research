# Evaluating and comparing predictive models with only 4-5 independent labs: audit of the Ailsa Craig evaluation design

Scope: the development-fold (leave-one-lab-out, LOLO) evaluation and decision rule in
`docs/ailsa_craig_fit_plan.md` (amendments of 2026-12-05), `model/ailsa_craig/stage4_ml.py`,
`model/ailsa_craig/stage5_compare.py`, `model/ailsa_craig/stage5_cv.py`, the draft test-A protocol
(`docs/ailsa_craig_testA_protocol_DRAFT.md`), the deviations log and STATUS, and the earlier critique
(`reports/Critique of Ailsa Craig fit methods.md`, `research_notes/Critique of Ailsa Craig fit methods/
metrics_and_inference.md`, `critic_validation_and_ml.md`). No project file other than this note was changed and
no project script was run. The 4-lab (`_x4`) stage-5 tables did not exist yet when this was written (the rerun
was still in its LOLO extension steps), so the worked numbers below use the finished 5-lab (`_scr`) tables;
the method applies unchanged to `_x4`.

Project-specific numbers marked "[computed]" come from three small read-only scripts in the session scratchpad
(`C:\Users\cslha\AppData\Local\Temp\claude\689210968ad53787\acfd8543-134a-4b03-b5cf-e5502c209483\scratchpad\evaldesign\sim_rule.py`,
`sim2.py`, `sel.py` in that folder). They read `results/ailsa_craig_fit/stage5_scr_{warm,cold}_per_lab.csv` and
write nothing to the project. Verification labels for literature: "[verified: abstract]" = checked against the
publisher/arXiv abstract page in this session; "[verified: bibliographic]" = citation and DOI/URL confirmed, content
from search summary or background knowledge; "[from earlier note]" = verified in the earlier critique notes.

## Key question 1: Is the current dev rule well calibrated with 4 labs (false-pass and false-fail rates), and would simulation-based calibration, a Bayesian hierarchical comparison, or effect-size-with-uncertainty reporting be better?

### Takeaway
No. With the between-lab spread of differences actually seen in this project (SD of per-lab differences about
0.2-0.37 log units), the rule "gain >= 10 %, >= 3/4 labs improved, worst lab > -3x margin" passes a method with
**zero true effect about 15-18 % of the time with 4 labs**, and passes a method with a **true 20 % gain only about
60-72 % (cold) and 29-37 % (warm)** of the time. In the warm task, false-pass and true-pass rates are nearly the
same for realistic effects, so a warm verdict carries almost no information. "Must pass in both sets" does not
square the error rate, because 4 of the 5 labs are shared. Replace pass/fail with (a) effect size plus interval for
every comparison, (b) a three-way Bayesian verdict with a region of practical equivalence (better / practically
equivalent / undetermined), and (c) a simulation table of the rule's operating characteristics, run once and
reported with the verdicts.

### Cited Findings
Literature
- Benavoli, Corani, Demšar & Zaffalon (2017), "Time for a change: a tutorial for comparing multiple classifiers
  through Bayesian analysis", JMLR 18(77):1-36. The paper argues that machine-learning results should be analysed
  with Bayesian methods rather than null-hypothesis significance tests, exposing NHST's "fallacies" [verified:
  abstract]. The tutorial's tools are the Bayesian correlated t-test (one data set), a Bayesian signed-rank test
  and a hierarchical model (many data sets), all reported as posterior probabilities of "left better / practically
  equivalent (ROPE) / right better" [ROPE three-way output: background knowledge, consistent with the companion
  paper below] — [JMLR page](https://jmlr.org/papers/v18/16-305.html); [arXiv 1606.04316](https://arxiv.org/abs/1606.04316)
- Corani, Benavoli, Demšar, Mangili & Zaffalon, "Statistical comparison of classifiers through Bayesian
  hierarchical modelling" (arXiv 1609.08905): a hierarchical model of CV results across several data sets "returns
  the posterior probability of the accuracies of the two classifiers being practically equivalent or
  significantly different", and joint (shrunk) analysis reduces estimation error compared with averaging per data
  set [verified: abstract via search summary; journal version not confirmed] — [arXiv 1609.08905](https://arxiv.org/abs/1609.08905v3)
- Corani & Benavoli (2015), Machine Learning 100:285-304, doi 10.1007/s10994-015-5486-z: Bayesian correlated
  t-test for CV results, built on the Nadeau-Bengio correlated t-test, which accounts for overlapping training
  sets [verified: bibliographic + abstract summary] — [RERO record](https://doc.rero.ch/record/332061)
- Nadeau & Bengio (2003), "Inference for the generalization error", Machine Learning 52:239-281: standard tests
  ignore variability due to the choice of training set; the corrected resampled t-test inflates the variance by a
  factor (1/K + n_test/n_train) instead of 1/K [verified: bibliographic; formula from secondary sources
  (correctR docs), not the original] — [correctR reference](https://cran.r-project.org/web/packages/correctR/refman/correctR.html); [NIPS 1999 version](https://papers.nips.cc/paper/1661-inference-for-the-generalization-error)
- Bates, Hastie & Tibshirani, "Cross-validation: what does it estimate and how well does it do it?" (JASA, doi
  10.1080/01621459.2023.2197686; arXiv 2104.00673). CV estimates "the average prediction error of models fit on
  other unseen training sets drawn from the same population", not the error of the model in hand. Naive CV
  intervals can have coverage "well below" nominal because fold errors are correlated. A nested-CV variance
  estimate gives roughly correct coverage in many cases where standard intervals fail [verified: abstract] —
  [arXiv](https://arxiv.org/abs/2104.00673); [DOI](https://doi.org/10.1080/01621459.2023.2197686)
- Varoquaux (2018), "Cross-validation failure: small sample sizes lead to large error bars", NeuroImage
  (doi 10.1016/j.neuroimage.2017.06.061): at typical small sample sizes CV error bars are large ("±10% for 100
  samples"), and the standard error across folds "substantially underestimates" them [verified: abstract] —
  [arXiv 1706.07581](https://arxiv.org/abs/1706.07581); [DOI](https://doi.org/10.1016/j.neuroimage.2017.06.061)
- Agarwal et al. (2021), "Deep reinforcement learning at the edge of the statistical precipice", NeurIPS
  (oral): with few runs, point estimates "ignore this uncertainty"; they recommend interval estimates (stratified
  bootstrap CIs), robust aggregates, and the **probability of improvement** over a baseline. Some claimed
  improvements were only 50-70 % likely [verified: abstract/search summary] —
  [arXiv 2108.13264](https://arxiv.org/abs/2108.13264); [NeurIPS paper](https://proceedings.neurips.cc/paper_files/paper/2021/file/f514cec81cb148559cf475e7426eed5e-Paper.pdf)
- Röver et al. (2021), "On weakly informative prior distributions for the heterogeneity parameter in Bayesian
  random-effects meta-analysis", Research Synthesis Methods 12(4):448-474 (doi 10.1002/jrsm.1475). It targets
  examples with **2-5 studies**, where "the exact form of the prior chosen may become crucial", and gives guidance
  on weakly informative heterogeneity priors [verified: abstract] — [arXiv 2007.08352](https://arxiv.org/abs/2007.08352v3)
- With few clusters, cluster-robust and bootstrap methods are unreliable: Cameron, Gelbach & Miller (2008) on
  over-rejection with 5-30 clusters; Webb (WP 1315) on fewer than about 11 clusters [from earlier note] —
  [CGM 2008](https://www.nber.org/papers/t0344); [Webb WP 1315](https://www.econ.queensu.ca/research/working-papers/1315)

Project facts and computations
- Rule as coded: `effect = mean(diff) >= 0.10*parent_mean and n_better >= ceil(0.75 n) and min(diff) > -3*margin`;
  verdict = effect and beats control. P-values, Holm and the t interval are "descriptive" with 4-5 labs —
  [stage4_ml.py `decide()`](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/stage4_ml.py); [plan amendments 2026-12-05](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md)
- [computed] Across the 47 candidate/control comparisons against the best baseline in the 5-lab tables, the SD of
  the per-lab differences has median **0.261** (IQR 0.195-0.374). Among the 15 competitive comparisons (within
  ±15 % of the baseline), the median is **0.205**. Baseline means: warm template (CV prior strength) 0.389, so the
  margin is 0.039; cold mean curve 0.840, so the margin is 0.084.
- [computed] Operating characteristics, simulating per-lab differences as Normal(true gain, tau), 200,000 reps,
  P(pass) shown as 4 labs / 5 labs:

  | Task, tau | true gain 0 % | 10 % | 20 % | 30 % | 50 % |
  |---|---|---|---|---|---|
  | Cold, 0.10 | 0.045 / 0.028 | 0.49 / 0.47 | 0.95 / 0.96 | 1.00 / 1.00 | — |
  | Cold, 0.20 | 0.16 / 0.11 | 0.43 / 0.36 | 0.72 / 0.67 | 0.91 / 0.89 | — |
  | Cold, 0.26 | 0.18 / 0.12 | 0.37 / 0.29 | 0.60 / 0.52 | 0.79 / 0.74 | 0.97 / 0.96 |
  | Cold, 0.35 | 0.17 / 0.11 | 0.30 / 0.22 | 0.46 / 0.37 | 0.62 / 0.53 | 0.85 / 0.81 |
  | Warm, 0.10 | 0.17 / 0.11 | 0.41 / 0.34 | 0.69 / 0.63 | 0.88 / 0.85 | — |
  | Warm, 0.20 | 0.16 / 0.10 | 0.26 / 0.18 | 0.37 / 0.28 | 0.50 / 0.41 | — |
  | Warm, 0.26 | 0.15 / 0.08 | 0.21 / 0.14 | 0.29 / 0.20 | 0.37 / 0.28 | 0.56 / 0.48 |
  | Warm, 0.35 | 0.13 / 0.07 | 0.17 / 0.10 | 0.22 / 0.14 | 0.28 / 0.19 | 0.40 / 0.31 |

- [computed] "Passes in both sets", simulating the 5-lab differences as the 4-lab differences plus small fold
  noise (SD 0.03) plus one new lab (cold, tau 0.20): P(pass 4-lab) 0.16, P(pass 5-lab) 0.11, **P(both) 0.09**, and
  P(5-lab pass | 4-lab pass) = 0.55 under no effect. With tau 0.10: P(both) 0.020, P(5 | 4) 0.45. Independent sets
  would give 0.16² = 0.026 at tau 0.20.
- [computed] Under symmetric noise and no effect: P(>= 3 of 4 labs improve) = 5/16 = **0.3125**; P(>= 4 of 5) =
  6/32 = 0.1875. The smallest exact two-sided sign-flip p is 0.125 (4 labs) and 0.0625 (5 labs).
- [computed] Three-way Bayesian-style summary for real 5-lab comparisons (Jeffreys-prior posterior for the mean
  per-lab difference, i.e. a t(n-1) posterior; ROPE = ±10 % of the baseline mean):

  | Comparison (vs best baseline) | Mean gain | 95 % interval | P(gain > 0) | P(gain > margin) | P(in ROPE) | Reading |
  |---|---|---|---|---|---|---|
  | Cold: tail shape + mean-curve level | +0.026 (3 %) | −0.27 to +0.32 | 0.59 | 0.31 | 0.51 | undetermined |
  | Cold: Gwanpua shape + mean-curve level | +0.014 (2 %) | −0.32 to +0.35 | 0.54 | 0.29 | 0.47 | undetermined |
  | Cold: observed-noise bank (control) | +0.075 (9 %) | −0.02 to +0.17 | 0.95 | 0.40 | 0.59 | probably better, size unclear |
  | Warm: template + stretch | −0.009 (−2 %) | −0.03 to +0.01 | 0.16 | 0.00 | **0.99** | practically equivalent |
  | Warm: fruit-spread extension | −0.298 | −0.61 to +0.02 | 0.03 | 0.02 | 0.02 | probably worse |
  | Warm: Gwanpua v2 parent | −0.428 | −0.88 to +0.03 | 0.03 | 0.02 | 0.01 | probably worse |

### Inferences
- **False-pass rate.** For realistic tau (0.2-0.35), the rule's null pass rate per comparison is about 13-18 % with
  4 labs and 7-12 % with 5 labs. That is three times the conventional 5 %, and it is driven by the "3 of 4 labs"
  criterion (31 % under the null) combined with a mean threshold that noise of SD tau/2 crosses easily.
- **False-fail rate.** The mean criterion compares a point estimate with the margin, so a method whose true gain
  equals the margin fails about half the time by construction. In warm start the "worst lab > −3 x margin"
  criterion is −0.117 log units, less than half of tau. It rejects most genuinely good methods: with tau 0.26 even
  a true 50 % warm gain passes only 48-56 %. The harm bound is scaled to the margin, not to the lab-to-lab noise,
  and this mis-scaling is the main source of false fails.
- **Discrimination.** In warm start with tau >= 0.2, P(pass | true 20 % gain) of 0.28-0.37 against P(pass | no
  effect) of 0.10-0.16 gives a likelihood ratio of only about 2-3. A pass moves the odds a little; a fail moves
  them hardly at all. The cold rule discriminates better (likelihood ratio about 4-6 at 20-30 % gains) but is
  still weak.
- **"Both sets" is a robustness check, not replication.** Because 4 labs are shared, a 4-lab pass is followed by
  a 5-lab pass about half the time even with no effect, so the joint requirement cuts the null pass rate only from
  about 16 % to about 9 %. It tests "does adding ITO21 change the verdict?", which is worth reporting under that
  name.
- **Fold correlation makes per-lab intervals optimistic.** The per-lab differences come from overlapping training
  sets (with 4 labs, any two training sets share 2 of 3 labs). Bates et al. and Nadeau & Bengio show that this
  makes naive intervals too narrow. The Nadeau-Bengio heuristic with K = 4, n_test/n_train = 1/3 would widen
  the SE by sqrt((1/4 + 1/3)/(1/4)) ≈ 1.53, and with 5 labs by ≈ 1.50. That heuristic was derived for random
  subsampling. With LOLO the lab-to-lab heterogeneity already inside the per-lab differences is probably the
  larger term, so treat 1.5x as an upper sensitivity, not a correction to apply blindly.
- **What to adopt (in order of value per effort):**
  1. *Report effect sizes with intervals for every comparison*: mean per-lab gain, t(n−1) interval, labs improved,
     leave-one-lab-out influence (drop each lab and recompute), and the geometric mean of per-lab error ratios.
     This needs no new runs; it is computed from the saved per-lab tables.
  2. *Three-way Bayesian verdict with a ROPE*, following Benavoli et al. A one-level t posterior (as in the
     table) is the minimum. Better is a normal-normal hierarchical model of per-lab differences, d_lab ~
     N(delta, tau² + s_lab²), with a weakly informative half-normal prior on tau set from the project's own
     observed spread (the 47 comparisons give tau ≈ 0.2-0.37). Röver et al. show the prior on tau matters with 2-5
     units, so report a prior sensitivity check (for example half-normal scale 0.2 vs 0.5). The output is
     P(better by > ROPE), P(within ROPE), P(worse by > ROPE). This gives the project something pass/fail cannot:
     a positive "practically equivalent" verdict, as for the template + stretch.
  3. *Simulation-calibrate whatever rule is kept*, and publish the operating-characteristics table above (redone
     with the `_x4` tau values). For the cold task, a rule such as "mean gain >= margin AND P(gain > 0) >= 0.9
     under the hierarchical model" can be tuned by simulation to about a 5 % null pass rate. Report its power at
     10/20/30 % gains. Set the no-harm bound in absolute log units (for example 0.3 log ≈ 1.35-fold), not as a
     multiple of a relative margin.
  4. Keep the exact sign-flip p as a descriptive statistic only. With 4 labs it cannot go below 0.125 and adds
     nothing a decision can use.
- **What the absence of any pass means.** With a 10-18 % per-comparison null pass rate and 20-47 comparisons, at
  least one spurious pass would have been likely (see question 2). That none occurred is mild evidence that no
  tested method has a large (>= 20-30 %) true advantage over the best baselines. It is not evidence that they are
  equivalent: most intervals span roughly ±0.3 log units.

### Gaps
- The simulation assumes Normal, independent per-lab differences with a common tau. Real differences are
  correlated across folds and may be skewed by one lab (MA16, SAL07). A fold-structure-aware simulation would need
  synthetic labs refitted through the whole pipeline. That is too heavy to run during the current rerun and was
  not done.
- The `_x4` stage-5 tables were not yet available, so the tau values and worked examples come from the 5-lab set.
- The full text of Benavoli et al. 2017 (the PDF did not render) was not read, so the exact ROPE defaults and the
  hierarchical model's priors were not checked against the paper.

## Key question 2: Multiplicity and the garden of forking paths: how should the many post hoc variants be accounted for?

### Takeaway
The project has tried well over 20 candidates per task (the 5-lab stage-5 decision table alone has 47 rows), plus
data-set screens, priors, grids and bandwidths chosen after results were seen. The best-of-many LOLO score is
optimistic, and the optimism can be estimated cheaply from the saved per-lab tables. A Tibshirani & Tibshirani
bias correction and a leave-one-lab-out *selection* check both move the best cold candidate from 0.814 to
**0.90-0.91, worse than the mean-curve baseline (0.840)**. Its 3 % "gain" is therefore selection noise. The right
response is (1) a complete, dated multiverse table of every variant, (2) selection-adjusted scores for "the best
of the family", (3) hierarchical shrinkage instead of Holm, and (4) a single frozen, pre-registered confirmatory
claim per task for test A, with everything else labelled exploratory.

### Cited Findings
- Cawley & Talbot (2010, JMLR 11:2079-2107): over-fitting in model selection can be as large as the differences
  between methods [from earlier note] — [JMLR](https://www.jmlr.org/papers/v11/cawley10a.html)
- Varma & Simon (2006, BMC Bioinformatics 7:91): using CV both to select and to estimate error is strongly
  optimistic; nested CV is nearly unbiased [from earlier note] — [Varma & Simon](https://link.springer.com/article/10.1186/1471-2105-7-91)
- Tibshirani & Tibshirani (2009), "A bias correction for the minimum error rate in cross-validation", Annals of
  Applied Statistics 3(2):822-829, doi 10.1214/08-AOAS224. The minimum CV error is optimistic. Their correction is
  "computed directly from the individual error curves", needs essentially no extra computation, and is offered as
  a cheap alternative to nested CV when CV is expensive [verified: abstract] —
  [arXiv 0908.2904](https://www.arxiv.org/abs/0908.2904); [DOI](https://www.doi.org/10.1214/08-AOAS224)
- Gelman, Hill & Yajima (2012), "Why we (usually) don't have to worry about multiple comparisons", J Res Educ
  Effectiveness 5(2):189-211, doi 10.1080/19345747.2011.618213. The problem of multiple comparisons "can disappear
  entirely when viewed from a hierarchical Bayesian perspective"; their remedy is multilevel models that partially
  pool the comparisons [verified: abstract] — [arXiv 0907.2478](https://arxiv.org/abs/0907.2478)
- Steegen, Tuerlinckx, Gelman & Vanpaemel (2016), "Increasing transparency through a multiverse analysis",
  Perspectives on Psychological Science 11(5):702-712, doi 10.1177/1745691616658637. Run and report all reasonable
  combinations of processing choices to show how much conclusions depend on arbitrary choices and which choices
  matter most; linked to Gelman & Loken's "garden of forking paths" [verified: abstract/search summary] —
  [APS page](https://www.psychologicalscience.org/journals/perspectives/1745691616658637/); [PDF copy](https://errorstatistics.com/wp-content/uploads/2016/10/steegen-et-al-2016-increasing-transparency.pdf)
- Nosek, Ebersole, DeHaven & Mellor (2018), "The preregistration revolution", PNAS 115:2600-2606.
  Preregistration fixes questions and analysis plans before outcomes are observed, and so separates predictions
  from postdictions; strategies exist for cases short of the ideal, such as pre-existing data [verified: abstract
  summary] — [PMC5856500](https://pmc.ncbi.nlm.nih.gov/articles/PMC5856500)
- Project: the deviations log labels every stage-5 method "post hoc / exploratory"; the CV lambda grid was widened
  after 0.25 sat on the edge; the 25 % blend weight was read off a flat optimum after results; h = 2 d was fixed
  after h = 1/2/4 were tried; the development set was screened twice (X3, X4) after results were known —
  [deviations log](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_deviations_log.md)
- Project: the deviations log has a section "Development (LOLO) scores of every variant tried" whose body says
  "Filled in from `results/ailsa_craig_fit/` after the 2026-12-04 re-run; see the next section", but no such
  section follows. The promised all-variants table does not exist in the file —
  [deviations log, last section](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_deviations_log.md)
- [computed] Selection adjustment on the 5-lab tables:

  | Family | m | Best by mean | Raw | TT2009 bias | Adjusted | LOLO-selection score | Best baseline |
  |---|---|---|---|---|---|---|---|
  | Cold, candidates only | 23 | tail shape + mean-curve level | 0.814 | +0.088 | 0.903 | 0.913 | 0.840 |
  | Cold, incl. baselines/controls | 29 | observed-noise bank (control) | 0.765 | +0.072 | 0.837 | 0.851 | 0.840 |
  | Warm, candidates only | 12 | fruit-spread extension | 0.688 | +0.092 | 0.780 | 0.809 | 0.389 |
  | Warm, incl. baselines | 20 | template (CV prior strength) | 0.389 | +0.057 | 0.447 | 0.389 (chosen in every fold) | — |

  (TT2009 bias = mean over labs of [error of the overall winner − that lab's own best error]. LOLO selection = for
  each held-out lab, pick the method with the best mean over the other labs and score it on the held-out lab. Both
  use outer-fold scores only, so they carry a small second-order leak.)
- [computed] With per-comparison null pass rates of 2/5/10 %, the chance of at least one spurious pass among 20
  independent comparisons is 0.33/0.64/0.88, and among 40 it is 0.55/0.87/0.99. Real comparisons are positively
  correlated, so the true family-wise rate is lower.

### Inferences
- **The cold "best mechanistic" result is not a near-miss.** After selection adjustment, the tail-shape hybrid
  (0.814 raw) is expected to score about 0.90 on a new lab, worse than the mean curve. The "3 % gain, 4/5 labs"
  row should be reported as "consistent with no advantage after selecting from 23 candidates".
- **The warm template result is robust to selection.** Selecting by LOLO picks the CV-prior template in every fold,
  and even its adjusted score (0.447) beats every candidate's raw score. This is the most trustworthy positive
  finding on the development folds.
- **The observed-noise bank (a control) is still the strongest cold predictor raw (0.765)**, but after selection
  it is level with the mean curve (0.837-0.851). Do not promote it without a fresh test.
- **Holm is the wrong tool here.** With 4 labs and m = 12-29, the smallest achievable adjusted p is 1 (the code
  already reports this). That shows the test is unpassable; it does not control anything useful. Use hierarchical
  partial pooling of the candidates' effects (Gelman, Hill & Yajima): fit d_{lab,method} ~ N(delta_method +
  u_lab, sigma²) with delta_method ~ N(mu, omega²). The shrunken delta for the best method is automatically
  selection-aware. Report it beside the TT2009 and LOLO-selection numbers.
- **Concrete steps:**
  1. Write the missing multiverse table: every variant × task × development set, with its date, label
     (pre-planned / repair / post hoc / exploratory), raw score, and whether it was run before or after the result
     it responds to. A specification-curve style plot (methods sorted by score, with baseline lines and intervals)
     is the most compact display.
  2. Add the selection-adjusted columns above to `stage5_*_decisions.csv` outputs (computed from saved per-lab
     tables, no refits).
  3. Freeze one confirmatory claim per task before test A, chosen by a rule written down now (for example
     "the method with the best selection-adjusted development score, or the baseline if none beats it").
     Everything else is exploratory, and its test-A numbers are descriptive.
  4. Keep a strict "no further variants on these 4-5 labs" rule after freezing. Each new variant raises the
     selection bias, and the development labs cannot be refreshed.
- **A held-back confirmation set beyond test A** does not exist inside the current data. The honest options are
  test A (2 clusters, see question 5) and *prospective* new labs (any detached, constant-temperature, free-air
  Ailsa Craig series found or measured later). Pre-registering the frozen model now makes those future series a
  true confirmation.

### Gaps
- The hierarchical partial-pooling model across methods was not fitted. Only its design is given.
- The TT2009 correction was derived for a tuning-parameter curve in K-fold CV. Applying it across heterogeneous
  methods in LOLO is an analogy, and its accuracy with 4-5 folds is unknown.

## Key question 3: Metric choice: log-RMSE with c = 0.1 vs proper scoring rules (CRPS, log score), interval coverage and calibration; per-lab vs pooled averaging

### Takeaway
Keep log(y + 0.1) RMSE as the pre-registered primary *point* metric. Its known weakness is decisive here, though:
in the cold task timing is uncertain, and a point metric rewards flat hedges, which helps explain why the mean
curve and the "observed-noise bank" win. Add a proper score for predictive distributions (CRPS on the log scale,
for every method, from training-fold spreads) and 50/90 % coverage as co-primary reporting, not decision
criteria. Keep lab-equal averaging primary, and report the geometric mean of per-lab error ratios (a scale-free
skill score) and series/point-weighted versions as sensitivities.

### Cited Findings
- Gneiting & Raftery (2007), "Strictly proper scoring rules, prediction, and estimation", JASA 102(477):359-378,
  doi 10.1198/016214506000001437. The standard theory of proper scoring rules, including CRPS, quantile and
  interval scores [verified: bibliographic] — [tech report version](https://apps.dtic.mil/sti/pdfs/ADA454828.pdf)
- Gneiting, Balabdaoui & Raftery (2007, JRSSB), "Probabilistic forecasts, calibration and sharpness": the
  paradigm of maximising sharpness subject to calibration, checked with PIT histograms [verified: bibliographic
  (PDF URL); content from background knowledge] — [PDF](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jrssb.pdf)
- Bracher et al. (2021): the interval score needs only a central interval; WIS approximates CRPS; natural-scale
  averages are dominated by large units [from earlier note] — [Bracher et al. 2021](https://ar5iv.labs.arxiv.org/html/2005.12881)
- Bosse et al. (2023): scoring on a log scale measures relative error, and transformation can change rankings
  [from earlier note] — [PMC10495027](https://pmc.ncbi.nlm.nih.gov/articles/PMC10495027)
- Hyndman & Koehler (2006): scaled errors (MASE) avoid the degeneracies of MAPE and allow aggregation across series
  of different difficulty [from earlier note] — [RePEc](https://ideas.repec.org/p/msh/ebswps/2005-13.html)
- Agarwal et al. (2021): report robust aggregates and probability of improvement rather than a single mean score
  [verified: abstract] — [arXiv 2108.13264](https://arxiv.org/abs/2108.13264)
- Project: the primary metric is the per-series log(y + 0.1) RMSE, averaged within lab, then over labs. CRPS and
  50/90 % coverage are computed only for models with their own predictive distribution; derived predictions
  (blends, hybrids, recalibration, KRR) have their CRPS/PIT blanked. A c-sweep (0.01-1) and pooled/series-weighted
  versions are reported as secondary metrics — [stage4_ml.py `main()`](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/stage4_ml.py)
- Project: cold nominal-90 % coverage was 72 % for Gwanpua v2 and 89 % for the mean curve (5-lab set) —
  [STATUS](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_STATUS.md)
- Project: the draft test-A protocol makes a centred "shape score" primary for cold, and the deviations log records
  that this was proposed after development shape scores were seen —
  [test-A draft §4](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_testA_protocol_DRAFT.md); [deviations log 12-04](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_deviations_log.md)
- [computed] Geometric-mean per-lab error ratio vs the cold mean curve (5-lab): tail-shape hybrid 0.961,
  Gwanpua-shape hybrid 0.975, observed-noise bank 0.910, template-shape control 0.999. Warm vs CV template:
  template + stretch 1.021, fruit spread 1.705, Gwanpua v2 1.915.

### Inferences
- **Why a point metric is not enough for cold start.** When onset timing is uncertain by several days, the
  minimum-RMSE point forecast is close to the *mean over plausible curves*, which is flat and broad. A model
  that "knows" the peak shape but not its day is forced to place one sharp peak and pays twice. A proper score
  on a predictive distribution (for example a Gwanpua mixture over the training-fold f0 gaps, which the code
  already builds for CRPS) lets such a model state its timing uncertainty instead of hedging in the mean. This is
  the fairest test of whether the mechanism carries information the mean curve lacks.
- **Make CRPS available for every method, including derived ones.** For blends and hybrids, build the predictive
  distribution by applying the same transformation to the parent's mixture components (a hybrid shifts every
  component by the same level offset), or use a Gaussian on the log scale with an SD estimated from inner-fold
  residuals on the training labs. Without this, the candidates that matter most (the hybrids) cannot be compared
  on calibration at all.
- **The log score** is strictly proper but punishes rare large misses heavily; for 4 labs and digitised data
  it is fragile. CRPS on the log scale is the better co-primary probabilistic score. Report the log score only as a
  sensitivity.
- **Coverage with 4 labs is very coarse.** Report it per lab and pooled, with the number of series behind each
  figure, and do not claim calibration. The 72 % vs 89 % contrast at nominal 90 % is still worth reporting: an
  over-confident mechanistic spread is a substantive finding.
- **Per-lab vs pooled.** Lab-equal averaging matches the "new lab" target and the independent unit, so keep it.
  The geometric mean of per-lab ratios (a lab-level MASE) is a useful extra summary: it stops one hard lab (SAL07,
  MA16) dominating the arithmetic mean and gives a direct "x % better on a typical lab" reading.
- **The c offset.** Keep c = 0.1 as primary (pre-planned). Show the c-sweep as a rank-stability table, as the code
  already does. A verdict that flips between c = 0.03 and c = 0.3 should be reported as c-dependent.
- **Test-A shape score.** Because it was proposed after the development shape scores were seen, either make it
  secondary or record explicitly in the frozen protocol that it is post hoc. It also discards the level, which is
  a real part of the cold-start prediction.

### Gaps
- No source specific to ethylene or postharvest forecasting compares point vs probabilistic metrics. The guidance is
  transferred from forecasting and epidemiology.
- I did not compute CRPS for the derived predictions (that needs per-component predictions that are not in the
  saved per-lab tables).

## Key question 4: Nested CV for tuned quantities (bandwidth h, prior strength lambda, blend weights): which need nesting and how to do it cheaply?

### Takeaway
With only 4 labs, full nesting is cheap, because inner LOLO is 4 outer × 3 inner = 12 extra ODE fits per variant
(20 with 5 labs), against the 56 that made it look prohibitive with 8 labs. The quantities that most need nesting
or freezing are: the 25 % blend weight (read off results), the KRR hyperparameters and stacking weight
(second-order leak), the Gwanpua inner folds in the CV-lambda step (shared parameters reused), and above all the
*choice among candidates* (question 2). Lambda for the template and mean curve is already properly nested. The
bandwidth h was chosen on an overlapping larger set and now acts as a fixed, slightly baseline-favouring
constant, which is acceptable if stated.

### Cited Findings
- Varma & Simon (2006): tuning and error estimation in the same CV loop are optimistic; nested CV is nearly
  unbiased [from earlier note] — [Varma & Simon](https://link.springer.com/article/10.1186/1471-2105-7-91)
- Bates, Hastie & Tibshirani (2023): nested CV also gives a better estimate of the CV error's variance
  [verified: abstract] — [arXiv 2104.00673](https://arxiv.org/abs/2104.00673)
- Tibshirani & Tibshirani (2009): a near-free bias correction when nesting is too expensive [verified: abstract]
  — [arXiv 0908.2904](https://www.arxiv.org/abs/0908.2904)
- Roberts et al. (2017), Ecography 40(8):913-929, doi 10.1111/ecog.02881: with grouped/hierarchical structure, use
  block CV; ignoring structure gives "serious underestimation of predictive error"; blocking can cause
  extrapolation, so the blocking strategy must be considered carefully [verified: abstract/search summary] —
  [Freiburg PDF](https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf); [Melbourne record](https://findanexpert.unimelb.edu.au/scholarlywork/1186691-cross-validation-strategies-for-data-with-temporal--spatial--hierarchical--or-phylogenetic-structure)
- Project: `stage5_cv.py` chooses one prior-SD multiplier lambda per method by inner LOLO over the training labs.
  Template and mean curve are fully refitted in every inner fold. For Gwanpua the inner folds reuse the outer
  fold's shared kinetic parameters, "a small leak that favours Gwanpua slightly". The grid was widened to 0.03125
  after 0.25 hit the edge — [stage5_cv.py docstring](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/stage5_cv.py)
- Project, 4-lab chosen lambdas per outer fold: template 0.125/0.125/0.5/0.125, mean curve 0.0625/0.125/0.125/
  0.0625, Gwanpua 0.125/0.25/0.125/0.5 (CAN09/GAM20/MA16/SAL07) —
  [lolo_cvprior_qss_k15_lw_x4_chosen_lambda.csv](file:///D:/Connor's_Drive/Codex_Editing/results/ailsa_craig_fit/lolo_cvprior_qss_k15_lw_x4_chosen_lambda.csv)
- Project: STACK, recalibration and KRR train on the other labs' outer-fold predictions, each made by a fit that
  included the held-out lab (second-order leak, stated in the code); KRR verdicts are labelled provisional —
  [stage4_ml.py docstring and `Caveat` column](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/stage4_ml.py)
- Project: the fixed 25 % blend weight was "read off a flat optimum (0.15-0.45) after results"; h = 2 d was fixed
  after h = 1/2/4 were tried on the 8-lab set; kdiff = 15 and the qss initial condition were chosen on full-data
  fits — [deviations log](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_deviations_log.md)

### Inferences
Audit of tuned quantities (what to do with each):

| Quantity | How chosen now | Leak direction | Action |
|---|---|---|---|
| Choice among candidates | best LOLO mean | favours the winner | selection-adjusted scores (Q2); freeze one per task |
| Blend weight 25 % | read off full LOLO curve | favours blend | nest (12 fits) or treat as fixed for test A only; report the w-curve |
| KRR length scale and ridge | inner LOLO on leaky outer predictions | favours KRR | full nesting; with 4 labs the inner loop has only 2 training labs, so consider dropping KRR |
| Stacking weight (nested-LOLO sensitivity) | same leak as KRR | favours stack | same as KRR |
| Lambda: template, mean curve | inner LOLO, refitted | none (properly nested) | keep; report the per-fold spread (0.06-0.5) as a stability flag |
| Lambda: Gwanpua | inner LOLO, shared parameters not refitted | favours Gwanpua slightly | refit shared parameters in the 3 inner folds (12 fits) |
| Lambda grid edge (widened after an edge hit) | meta-level choice | small | record; do not widen again |
| Bandwidth h = 2 d | fixed after trying 1/2/4 on the 8-lab set (overlaps the 4 labs) | favours the baseline, which is conservative for candidates | keep fixed; state that h = 1 scored better there |
| EB prior hyperparameters | estimated in the training fold | none | keep |
| kdiff = 15, qss start, per-lab weights | full-data fits (all labs) | shared by all mechanistic variants; mild optimism vs baselines | state; a nested check of kdiff choice costs 12 fits per value |
| Development-set screens (X3, X4) | after results | unknown | treat the two sets as a sensitivity pair, not a tuning choice; no further screens |

- **Cheap nesting recipe for 4 labs.** For each outer lab i, refit each candidate on each of the 3 two-lab subsets
  of the training labs, predict the third, choose the tuned quantity (w, lambda, KRR grid, or "which candidate")
  on those inner predictions, then score the outer prediction for lab i. Cost: 12 fits per tuned mechanistic
  variant; zero extra ODE fits for post-processing parameters (blend w, hybrid offsets) once the 12 inner base
  predictions are cached.
- **A caveat specific to tiny n.** The inner loops have only 2 training labs, so inner choices will be noisy (the
  lambdas already vary eightfold across folds). Nesting removes bias but cannot remove that variance. A tuned
  quantity that swings fold to fold should be fixed a priori, not tuned.
- **LOLO is pessimistic in a method-dependent way.** With 4 labs, each training set has 3 labs, 25 % fewer than the
  final 4-lab model. Bates et al. show CV estimates the average error of models trained on samples of the training
  size. Data-hungry methods (shared mechanistic kinetics, KRR) lose more from the missing lab than a mean curve
  does, so LOLO may slightly understate their final-model performance relative to simple baselines. State this,
  and optionally show a learning curve (2 vs 3 training labs).

### Gaps
- The size of the Gwanpua inner-fold leak and of the KRR second-order leak was not measured; that needs the
  12-fit nested runs, which should not be started while the long rerun uses the code.

## Key question 5: What should be reported alongside the verdicts so a reviewer accepts them?

### Takeaway
A reviewer will accept "no method beats the best baseline" if the report shows that the comparison could have
detected a meaningful gain, that the baselines were strong and fairly tuned, how much was tried, and what the
uncertainty is. TRIPOD+AI and the internal-external validation literature give the checklist: describe the
partitioning, tuning and validation (items 12a/12c), the performance measures and comparisons (12e), estimates with
confidence intervals (23a), heterogeneity across clusters (12d/23b), sample-size justification (10), and the
protocol, registration, data and code (18c-18f).

### Cited Findings
- Collins et al. (2024), "TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use
  regression or machine learning methods", BMJ 385:e078378 (27-item checklist; supersedes TRIPOD 2015). Relevant
  items: 12a data partitioning for development and evaluation; 12c model building, **hyperparameter tuning** and
  internal validation method; 12d **heterogeneity** in parameters and performance across clusters; 12e performance
  measures and **model comparisons**; 23a performance estimates **with confidence intervals**; 23b heterogeneity of
  performance across clusters; 10 how study size was determined; 18c/18d protocol and registration; 18e/18f data
  and code availability; 12f/24 model updating such as recalibration [verified: full text, PMC] —
  [PMC11019967](https://pmc.ncbi.nlm.nih.gov/articles/PMC11019967/)
- Steyerberg & Harrell (2016), "Prediction models need appropriate internal, internal-external, and external
  validation", J Clin Epidemiol 69:245-247, doi 10.1016/j.jclinepi.2015.04.005. Leave one centre out at a time to
  cross-validate a model developed in the others ("internal-external" validation), which combines external
  validation with development on all data [verified: abstract/search summary] — [PMC5578404](https://pmc.ncbi.nlm.nih.gov/articles/PMC5578404)
- Snell et al. (2016, J Clin Epidemiol): meta-analysis across clusters estimates average performance, the
  heterogeneity in performance and the probability of "good" performance in a new setting; calibration can be
  good on average but heterogeneous across populations [verified: search summary] —
  [Birmingham PDF](https://research.birmingham.ac.uk/files/19590241/Snell_et_al_Mutivariate_meta_analysis_Journal_Clinical_Epidemiology_2015.pdf)
- Agarwal et al. (2021): report interval estimates and probability of improvement, not point estimates [verified:
  abstract] — [arXiv 2108.13264](https://arxiv.org/abs/2108.13264)
- Steegen et al. (2016): report the whole multiverse of reasonable choices [verified: abstract] —
  [APS page](https://www.psychologicalscience.org/journals/perspectives/1745691616658637/)

### Inferences
Recommended reporting package (all computable from saved outputs unless marked):
1. **Per-lab table and dot plot** of each method's error, and of each candidate-minus-baseline difference
   (4 points per method, with 5-lab values beside them).
2. **Effect size with uncertainty**: mean gain, t(n−1) interval, the hierarchical/ROPE three-way probabilities,
   labs improved, leave-one-lab-out influence, geometric-mean error ratio.
3. **Operating characteristics of the rule** (the simulation table): null pass rate and power at 10/20/30 %, for
   4 and 5 labs, using the project's own tau. This is the "sample-size justification" (TRIPOD+AI item 10) for a
   study whose n is fixed by the literature. It says plainly what size of gain the design could detect (roughly
   >= 20-30 % in cold start and >= 50 % in warm start at 80 % power).
4. **The full multiverse table** with dates and labels, and selection-adjusted scores for the best of each family.
5. **Baseline-fairness evidence**: baselines tuned with the same CV-lambda procedure; the template's partial
   exposure to test-A curves; h fixed before the screened sets.
6. **Probabilistic metrics**: CRPS on the log scale for all methods, 50/90 % coverage per lab, PIT summary.
7. **Robustness**: c-sweep rank table; series- and point-weighted versions; 4-lab vs 5-lab verdicts labelled as a
   sensitivity pair.
8. **Heterogeneity statement** (TRIPOD+AI 12d/23b): between-lab SD of performance (tau) for the main methods,
   and a prediction interval for the error in a new lab, not only the mean.
9. **Pre-registration evidence**: hash and commit of the frozen protocol and model list before test A, plus the
   deviations log (TRIPOD+AI 18c/18d).
10. **Plain-language verdict categories**: "better by a practically relevant margin", "practically equivalent",
    "undetermined at this sample size", "worse". This avoids readers taking "fails the rule" as "shown not to help".

### Gaps
- TRIPOD+AI targets clinical prediction models; its items transfer by analogy. No postharvest-specific reporting
  guideline was found.

## Key question 6 (critique): Is the logic of each current decision sound?

### Takeaway
The architecture (LOLO by lab, refitting inside folds, paired per-lab comparisons, strongest baselines as
comparators, controls, a frozen locked test) is sound and matches the literature. The weak points are the
calibration of the effect rule, the "both sets" requirement presented as extra evidence, a no-harm bound scaled to
the wrong quantity, unadjusted best-of-many selection, a two-cluster test A read as confirmation, and an
inconsistency in the draft test-A protocol about which development set the frozen models use.

### Cited Findings
- Project rule and amendments — [plan amendments](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md); [stage4_ml.py](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/stage4_ml.py); [stage5_compare.py](file:///D:/Connor's_Drive/Codex_Editing/model/ailsa_craig/stage5_compare.py)
- Draft test-A protocol: §1 says "Development set changed on 2026-12-05 (10 series / 5 labs); the frozen models
  must be fitted on that set", while §2 says "5 labs, or 4 if ITO21 is excluded". The plan amendment of
  2026-12-05 makes the 4-lab set primary — [test-A draft](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_testA_protocol_DRAFT.md); [plan](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_fit_plan.md)
- Draft test-A protocol: confirmation = "the difference points the same way as on development in both clusters";
  "no p-values"; template results are partly exposed — [test-A draft §1, §5](file:///D:/Connor's_Drive/Codex_Editing/docs/ailsa_craig_testA_protocol_DRAFT.md)
- Block/grouped CV should follow the dependence structure (Roberts et al. 2017); internal-external
  (leave-one-centre-out) validation is the recommended development-stage check (Steyerberg & Harrell) —
  [Roberts et al.](https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf); [Steyerberg & Harrell](https://pmc.ncbi.nlm.nih.gov/articles/PMC5578404)
- [computed] Under no effect and symmetric noise, P(same direction as development in both of 2 clusters) = 0.25;
  P(in at least one) = 0.75.

### Inferences
Decision-by-decision critique:

| Decision | Logic | Problem | Fix |
|---|---|---|---|
| LOLO by lab, everything refitted in folds | matches the "new lab" target and independent unit | with 4 labs each training set is only 3 labs (pessimistic, method-dependent) | keep; state it; optional 2-vs-3-lab learning curve |
| Primary metric: series log-RMSE → lab mean → mean over labs | lab-equal matches target | point metric favours flat hedges in cold start; few scored points (CAN09 warm = 1 per series) | keep primary; add CRPS for all methods; flag labs with < 3 scored points |
| Comparator = best baseline (CV-tuned template warm; mean curve cold) | strongest bar, fair tuning | the "best" baseline was itself chosen on dev scores, but this is conservative | keep; state it |
| Gain >= 10 % of comparator | practical-relevance floor | relative margin is tiny in warm (0.039) vs lab noise (0.2-0.37); a point estimate at the margin passes 50 % | keep as ROPE; decide on P(gain > ROPE) from a hierarchical model, simulation-calibrated |
| >= ceil(0.75 n) labs improved | consistency | with 4 labs P = 0.31 under no effect, and it adds little beyond the mean | report the count; do not use it as a gate on its own |
| Worst lab > −3 x margin | no-harm | scaled to the margin, so −0.117 in warm, below the noise; main cause of false fails | absolute harm bound (for example 0.3 log units), or a posterior P(lab-level harm) |
| Beats its control | rules out "any change helps" | "beats" = lower mean with no margin; a coin flip when the control is equivalent | require the same ROPE-based verdict against the control |
| Must pass in both sets | robustness to ITO21 | not independent (4 shared labs); cuts the null pass rate only from about 16 % to about 9 % | relabel "robust to ITO21 inclusion"; report both, decide on the primary |
| Sign-flip p, Holm descriptive only | honest about resolution | Holm with m = 12-29 is unpassable and uninformative | replace with selection-adjusted estimates and hierarchical shrinkage |
| Candidate chosen post hoc, labelled so | transparent | the raw best-of-23 score is optimistic by about 0.07-0.09 | add TT2009 / LOLO-selection columns |
| Test A: same direction in both clusters, scored once | two clusters allow no test | P = 0.25 under no effect for a fixed direction: weak confirmation; template partly exposed | pre-register per-cluster effect sizes with the development interval as the expected range; call the result "consistent / inconsistent with the development estimate", not confirmation |
| Test A protocol development-set wording | — | §1 (5 labs) contradicts §2 and the plan (4-lab primary) | fix before hashing: frozen models fitted on the 4-lab primary set, with 5-lab versions as sensitivity |
| Test A primary cold metric = centred shape score | removes the unknown lab level | proposed after development shape scores were seen | make it co-primary with absolute log-RMSE and CRPS, labelled post hoc |

- **The verdict "no method beats the best baseline" is probably right, but its basis should change.** The current
  rule's false-fail rate is high, so "fails the rule" alone is weak. The stronger supporting evidence is (a) the
  selection-adjusted scores, which put the best candidates at or below the baselines, (b) the hierarchical
  intervals, which exclude large gains for most candidates, and (c) the fact that a lenient rule with a 10-18 %
  null pass rate still produced no pass across many tries.

### Gaps
- Whether institution-level clustering (Cornell/BTI network links between SAL07, MA16 seed source and test A)
  should merge any of the 4 development labs into one block was not re-examined here. The earlier data critique
  raised it for the 8-lab set.
