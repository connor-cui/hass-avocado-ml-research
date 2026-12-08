# Test B protocol: FREEZE CANDIDATE, not frozen (2026-12-07; decisions filled in 2026-12-08)

AI-drafted (Claude) from `reports/Ailsa Craig gaps after test A.md` section (b) and
`reports/Ailsa Craig research grade assessment.md` task (a)11. **This is a draft.** It binds nothing until the
student approves it in chat, it is frozen with a dated file name, and its SHA-256 is recorded in
`docs/ailsa_craig_protocol_hashes.md`, all **before** anyone re-screens or opens candidate test-B series. Every
committed draft version is kept (`docs/protocol_versions/testB/`). On 2026-12-08 every former **[decide]** item was
filled with the AI's recommendation, marked **[recommended 12-08]** with its reason; the student may change any of
them before approving. Nothing below binds until the freeze.

## 0. What test B is for

Test A (2 clusters, scored once on 2026-12-06) gave a direction only: Gwanpua v2 had the lower cold-start shape
score in both clusters; warm start was mixed. Test B asks the same two questions on new, independent Ailsa Craig
labs, with rules that can reach a statistical decision if enough labs are found, and an honest estimation-only
report if they are not.

## 1. Data and units

- **Unit of analysis:** one independent lab = one cluster. A shared PI, institute or regular co-authors make one
  cluster. Several series from one lab are averaged into one lab-level difference.
- **Eligible series:** detached Ailsa Craig (wild type, untreated control) fruit, ethylene time series with at least
  3 points (warm start needs at least 3), passing exclusion rules X1-X3 and X5-X7 of
  `docs/ailsa_craig_protocol_screen.md`. Rule X4 (stated constant temperature) is replaced by the temperature rule
  in section 5.
- **Candidate sources (not yet screened against these rules):** already-digitised labs outside development and
  test A (Nottingham, CNR, Vineland, Tianjin, Hyderabad, IBCAS, CAU Fu, Murray 1993), library copies, author
  replies that arrive before scoring, and the student's own experiment (section 8).
- **Arm B2 [recommended 12-08: yes, separately]:** comparable wild-type cultivars (Micro-Tom, Moneymaker, Momotaro) analysed and reported
  separately as a cross-cultivar question, never pooled with Ailsa Craig.
- **Prior exposure (Weston et al. 2019 disclosure):** many candidate series were already digitised and viewed by AI
  agents during data collection. Cluster membership, rules and the scoring script are frozen by hash before any
  re-screening; the series list is fixed at freeze time plus a dated addendum rule for later arrivals (section 7).

## 2. Models frozen for test B

- **Training data:** the 4 development labs plus the 2 test-A clusters (6 labs). Test A is then never used as a
  test again. All models are refitted on these 6 labs with code and settings frozen at the test-B freeze.
- **Gwanpua v2:** the primary fit's specification (QSS start, kdiff 15 d-1 at 25 C, lab-weighted, start-stage
  pooling of f0), refitted on the 6 labs.
- **Cold baselines (fixed by name):** naive (pooled mean); kernel mean curve h = 2 d; functional mean curve (flat
  ends); **one** shape-aware baseline **[recommended 12-08]**. After the 12-07 double critique: freeze
  the SITAR-type size-and-shift model (`baseline_sitar.py`, df = 5) on prior grounds (the published,
  likelihood-based method; no argmax peak picking), with **one stage rule shared by every model**, written and
  hashed before any 6-lab number is computed. Development evidence (exploratory, 4-5 labs, 12-07): with no stage
  information it met the project's effect criteria against Gwanpua in both sets (0.441 vs 0.581; 0.384 vs 0.573),
  while stage-informed variants did not; so the no-stage rule is the candidate, and the choice must not be
  reopened after 6-lab results are seen. **Recommended 12-08: SITAR-type df 5 with no stage information is the
  primary cold comparator; Gwanpua v2 keeps its registered start-stage pooling.** Reason: the fairness check
  (`results/ailsa_craig_fit/gwanpua_stage_rule_check_*.csv`) gave Gwanpua no-stage 0.636 (4-lab) / 0.532 (5-lab)
  against 0.581 / 0.573 registered, and the no-stage SITAR-type curve was lower than Gwanpua under either rule, so
  this pairing is the hardest honest test for the mechanism (conservative: each side in a pre-specified form, the
  comparator in its strongest development form). Gwanpua no-stage and the functional mean are reported beside. The hand-set template is reported only as "exposed to test A" (its form
  was chosen with test-A curves in view).
- **Warm baselines:** template with CV prior strength, kernel mean curve with CV prior strength, naive (mean of the
  first 2 points). CV strengths chosen by leave-one-lab-out over the 6 training labs.

## 3. Scores and directions

- Cold primary: shape score (centred log(y + 0.1) RMSE per series, mean per lab). Warm primary: log(y + 0.1) RMSE
  on points 3 onward, mean per lab.
- **The development direction is computed on the same score as the test** (fixes the test-A metric mismatch),
  from 6-lab leave-one-lab-out, and saved beside the frozen protocol before test B is opened.
- Reported only: absolute log-RMSE, CRPS, coverage, peak-day error, log peak ratio, and the cold shape skill against
  naive.

## 4. Claims and analysis

One primary claim per task; the two task-level primary tests are Holm-adjusted together. Everything else is
secondary or descriptive.

- **Cold (superiority):** Gwanpua v2 has a lower lab-mean shape score than the frozen shape-aware baseline (or,
  if none is frozen, the best development cold baseline). Lab-level difference d_j = Gwanpua minus comparator.
- **Warm (non-inferiority):** Gwanpua v2 is not worse than the best development warm baseline by more than a
  margin D. **D is fixed before freezing from development data only** as half the between-lab SD of the 6-lab
  leave-one-lab-out warm differences (rule fixed now; the number is computed and recorded at freeze)
  **[recommended 12-08: accept this rule]** (it is fixed from data the test cannot see, and is smaller than the
  between-lab spread, so non-inferiority is not trivially met).
- **Analysis by number of clusters G (fixed now):**
  - G < 5: estimation only. Report every d_j, the mean with a t interval (df = G - 1), and a Bayesian normal-normal
    random-effects summary at three half-normal prior scales for the between-lab SD (0.5x, 1x and 2x the
    development between-lab SD, scales computed at freeze). No significance claim.
  - G >= 5: primary test = exact one-sided sign-flip permutation test on the mean of d_j (all 2^G sign patterns);
    for warm, on d_j - D. Checks: sign test and the cluster-level t-test. Alpha 0.05 one-sided, Holm across the
    two tasks.
- **Pooling with test A (pre-declared, secondary):** a pooled exact sign-flip over the test-B clusters plus the 2
  registered test-A cluster differences, stated as mixing two frozen model versions (4-lab fit for A, 6-lab fit
  for B). Also a betting e-value per task, E = product over clusters of (1 + 0.5 s_j), s_j = +1 if Gwanpua is
  better in cluster j and -1 otherwise, reported cumulatively after test A (A alone: 1.5 x 1.5 = 2.25 for cold),
  after test B and after any later test. E >= 20 corresponds to the 0.05 level and stays valid if the decision to
  collect more labs depends on earlier results (Grünwald et al. 2024; Vovk & Wang 2021).
- **Robustness requirement for any "win":** the direction must hold at every temperature of the grid (section 5)
  in every cluster with an assumed temperature ("robust"); otherwise it is reported as "conditional on
  temperature".

## 5. Temperature

- Series with a stated constant temperature use it. "Room temperature" or unstated series use the test-A grid
  (19-25 C, step 0.5, weights N(22, 1.5)), and the temperature-robustness rule above applies.
- An author-supplied temperature is used only if it arrives before the freeze addendum for that cluster.

## 6. Size target and stopping

- Target **G = 6** independent Ailsa Craig clusters (about 6 labs give 80 % power for the cluster-level t-test
  at an effect of 1.5 between-lab SD; 10 at 1 SD; computed in
  `research_notes/Ailsa Craig research grade assessment/few_cluster_inference_and_evidence.md`, the notes'
  own calculation).
- Scoring happens **once**, when the target is reached or on **2027-09-01 [recommended 12-08: leaves one growing
  season for the own experiment]**, whichever
  comes first. No interim looks. Labs may accumulate; their values are not opened before scoring.
- If fewer than 3 clusters are available on the date, test B is reported as not evaluable and the series are
  held for a later pooled analysis under the e-value rule.

## 7. Procedure (as for test A)

1. Student approves this draft; frozen copy `docs/ailsa_craig_testB_protocol_FROZEN_<date>.md`, SHA-256 recorded.
2. Re-screen candidates against section 1 by metadata only (IDs, labs, times, stage, temperature, enclosure);
   record cluster membership and a per-lab relatedness table (cultivar, temperature, start stage, enclosure,
   assay, units, harvest, distance from the training labs; Debray et al. 2015). Hash the list.
3. Refit the 6-lab models; freeze fits and baselines by hash; compute and save development directions, D and
   prior scales.
4. Write the scoring script from the frozen protocol alone; independent review; hash; guarded, once-only run with
   a lock, exactly as `score_testA.py`.
5. Late series: added only through a dated, hashed addendum written before their values are opened.

## 8. The student's own experiment (one cluster with known temperature) [recommended 12-08]

Home-grown Ailsa Craig, harvested at USDA Breakers (7 CFR 51.1860); two logged constant temperatures
**15 and 25 C [recommended 12-08]** (15 C is above tomato's chilling range and is where the borrowed avocado
activation energy matters most: in the Sobol v2 analysis temperature is the second-largest driver of the
simulated time to peak (total index 0.56), so a 15 C series can falsify the temperature transfer; 20 and 25 C would only repeat the existing
data's range; the model's 15 C and 25 C cold forecasts are frozen before harvest); at least 3
jars of 3-5 fruit per temperature plus an empty-jar blank; 1-2 h seals, daily readings for 14-21 days (every 12 h
near the peak); GC-FID through a university partner or a borrowed, span-gas-calibrated analyser. Its design,
predictions and analysis are registered before harvest. It counts as one test-B cluster and is also reported on
its own as the first Ailsa Craig series with a known temperature.

## 9. Reporting

Report every cluster's difference, the pre-set class (robust / conditional / none), both tasks, both the
superiority and non-inferiority results, and the cumulative e-value, whatever they show. Wording follows the
evidence grade: with G < 5, "consistent with" or "not consistent with"; with G >= 5 and a passed primary test,
"supported in a pre-registered external test of G labs", never "proven" or "validated".
