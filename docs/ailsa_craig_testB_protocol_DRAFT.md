# Test B protocol: FREEZE CANDIDATE v3, not frozen (2026-12-08)

AI-drafted (Claude). Built from `reports/Ailsa Craig gaps after test A.md` section (b), the research-grade report
task (a)11, and two rounds of independent AI critique (12-07, 12-08; deviations log). **It binds nothing** until the
student approves it in chat, it is copied to a dated `_FROZEN_<date>.md` file, and its SHA-256 is recorded in
`docs/ailsa_craig_protocol_hashes.md`, all **before** anyone re-screens or opens candidate test-B series. Earlier
versions are kept in `docs/protocol_versions/testB/`. Choices the AI recommended are marked (R); the student may
change any of them before approving, and the (R) marks are removed in the frozen copy.

## 0. Question and claims

Test A (2 clusters, scored once on 2026-12-06) gave a direction only. Test B asks, on new independent Ailsa Craig
labs, whether **the Gwanpua v2 model package as registered** (mechanism plus its start-stage pooling of the starting
state) forecasts ethylene curves better than **the strongest pre-specified empirical comparator**. It is a
comparison of model packages: a win cannot by itself be attributed to the mechanism rather than to the stage
information, so a like-for-like contrast is reported beside it (section 4).

## 1. Data, units and prior exposure

- **Unit:** one independent lab = one cluster. Labs sharing a PI or institute, or whose author lists share at least
  2 people across the candidate papers, form one cluster. Several series from one lab are averaged into one lab
  difference.
- **Eligible series:** detached Ailsa Craig (wild type, untreated control) fruit with an ethylene time series of
  at least 3 points for cold and at least 4 points for warm (so a warm score uses at least 2 points), passing
  exclusion rules X1-X3 and X5-X7 of `docs/ailsa_craig_protocol_screen.md`; X4 is replaced by section 5. A series
  with no stated start stage is assigned stage "unknown" and uses each model's all-series rule.
- **Candidate sources:** already-digitised labs outside development and test A (Nottingham, CNR, Vineland, Tianjin,
  Hyderabad, IBCAS, CAU Fu, Murray 1993); library copies; author replies that arrive before the freeze addendum
  deadline; the student's own experiment (section 8).
- **Arm B2 (R: yes):** comparable wild-type cultivars (Micro-Tom, Moneymaker, Momotaro), analysed and reported
  separately and descriptively. Arm B2 makes no claim and is never pooled with Ailsa Craig.
- **Prior exposure (Weston et al. 2019):** every already-digitised candidate series above was digitised, and its
  values therefore seen, by AI agents during data collection, before this protocol. Model choices for test B were
  made on development and test-A data, not on these series, but the claims below are conditional on this
  disclosure. Only the own experiment and series obtained after the freeze are unseen.

## 2. Models frozen for test B

- **Training data:** the 4 development labs plus the 2 test-A clusters (6 labs); test A is never used as a test
  again. Every model is refitted on these 6 labs with code and settings frozen at the freeze.
- **Gwanpua v2 (primary model):** the registered specification (QSS start, kdiff 15 d-1 at 25 C, Ea_clim 59 kJ/mol,
  lab-weighted, start-stage pooling of f0 by `evaluate_ac.gap_groups`: a group only with >= 3 training series from
  >= 2 labs). Disclosure: the 6-lab training set adds 3 breaker-start (BR+) series from the 2 test-A clusters, which
  switches on the BR+ group that fell back to "all" in the 4-lab folds; that group is therefore built partly from
  test-A curves whose results are known. The active groups are listed at freeze (step 3).
- **Primary cold comparator (R):** the SITAR-type size-and-shift curve (`model/ailsa_craig/baseline_sitar.py`,
  natural spline df = 5, Q10 = 2 time axis) with **no stage information** (`--stage-rule nostage`): the strongest
  empirical cold forecaster on development (shape score 0.441 / 0.384 vs Gwanpua 0.581 / 0.573, 4-lab / 5-lab;
  exploratory, chosen among several variants). Choosing the comparator in its strongest development form works
  against Gwanpua, so it cannot inflate a Gwanpua win. Non-convergence rule: if fewer than 2 of the 4 starts reach
  the best objective, rerun once with 12 starts and use the best objective found; report the agreement count.
- **Reported beside, descriptive only (no test):** functional mean curve, kernel mean curve h = 2 d, naive,
  aligned mean curve, the hand-set template (labelled "exposed to test A"), and the like-for-like pair below.
- **Warm baselines:** template with CV prior strength (primary warm comparator), kernel mean curve with CV prior
  strength, naive (mean of the first 2 points); CV strengths by leave-one-lab-out over the 6 training labs.
- **Temperature axes, stated:** Gwanpua scales rates with Arrhenius terms (Ea_clim 59 kJ/mol, about Q10 2.3 near
  20 C; Ea_diff 19 kJ/mol); the empirical curves use a Q10 = 2 time axis (the Q10 choice was made with test-A curves
  in view, like the template).

## 3. Scores and development directions

- Cold primary: shape score (centred log(y + 0.1) RMSE per series, mean per lab). Warm primary: log(y + 0.1) RMSE
  on points 3 onward, mean per lab.
- The development direction is computed **on the same score as the test**, from 6-lab leave-one-lab-out, and saved
  beside the frozen protocol before test B is opened.
- Reported only: absolute log-RMSE, CRPS, interval coverage, peak-day error, log peak ratio, shape skill vs naive.

## 4. Claims and analysis

- **Primary claims, tested in a fixed sequence (no Holm):** (1) cold superiority: Gwanpua v2 has a lower lab-mean
  shape score than the SITAR-type comparator; tested at one-sided alpha 0.05. (2) Only if (1) passes: warm
  non-inferiority: Gwanpua v2 is not worse than the template (CV prior) by more than the margin D; one-sided alpha
  0.05.
- **Warm margin D (fixed now, without test-B data):** D = 10 % of the template (CV prior)'s 4-lab development warm
  score (the labs used before test A; the project's 10 % effect margin). The number is computed from saved 4-lab
  outputs and recorded at freeze.
- **Analysis by number of clusters G:**
  - G <= 5: estimation only. Every lab difference d_j, the mean with a t interval (df = G - 1), and a Bayesian
    normal-normal summary: prior on the mean N(0, 0.5^2) on the score scale; half-normal prior on the between-lab
    SD at 0.5x, 1x and 2x the 4-lab development between-lab SD. No significance claim. (With the exact test the
    smallest attainable p at G = 5 is 0.031, so a test there is reported as not decisive.)
  - G >= 6: primary test = exact one-sided sign-flip permutation test on the mean of d_j (all 2^G sign patterns);
    for warm, on d_j - D. Sign test and cluster-level t-test reported as checks.
- **Power (computed by the 12-08 reviewer, exact test, true effect in between-lab SD units):** G = 6: 0.64 at 1 SD,
  0.92 at 1.5 SD; G = 8: 0.79 / 0.98 (alpha 0.05 one-sided). Development points the other way (SITAR-type minus
  Gwanpua mean -0.14, SD 0.22), so a non-significant or reversed result is a likely, informative outcome.
- **Like-for-like contrast (secondary, descriptive, no alpha):** Gwanpua v2 with no stage information vs the
  SITAR-type curve with no stage information, both scored. This shows whether any difference comes from the stage
  information or the mechanism.
- **Pooling with test A (secondary, labelled a heterogeneous composite):** a pooled exact sign-flip over the test-B
  clusters plus the 2 registered test-A cluster differences against the functional mean curve (the best development
  cold baseline named in the test-A protocol). It mixes two model versions (4-lab and 6-lab fits) and two
  comparators (the SITAR-type curve was never scored on test A), and the test-A comparator was weaker, which favours
  Gwanpua.
- **Betting e-value (secondary):** E = product over clusters of (1 + 0.5 s_j), s_j = +1 if Gwanpua is better in
  cluster j, -1 if worse, 0 for an exact tie. Null: in every cluster, given the other clusters, Gwanpua is better
  with probability at most 1/2 (a sign null, not the mean null of the permutation test). Under this null E is a
  nonnegative supermartingale, so P(E ever >= 20) <= 0.05 and it stays valid if the decision to collect more labs
  depends on earlier results; it assumes cluster outcomes are conditionally independent given the null, as the
  sign-flip test does. Starting values from test A: cold 1.5 x 1.5 = 2.25 (vs functional mean); warm 1.5 x 0.5 =
  0.75 (vs template, CV prior). From 2.25, E >= 20 needs 6 consecutive test-B cold wins (8 with one loss), so it is
  realistically out of reach in test B alone; it is reported after every locked test.
- **Robustness rule for any reported win:** a cluster counts as a win only if its sign holds at every shared grid
  temperature (section 5) for clusters with assumed temperatures; per-series independent temperature combinations
  are reported descriptively (they grow as 13^n).

## 5. Temperature

Series with a stated constant temperature use it. "Room temperature" or unstated series use the test-A grid
(19-25 C, step 0.5, weights N(22, 1.5)). An author-supplied temperature counts only if it arrives before the freeze
addendum for that cluster.

## 6. Size target and scoring date

- Decision threshold G >= 6 independent Ailsa Craig clusters; target G = 8.
- Scoring happens **once, on a fixed date, with no early stop**: the later of 2027-09-01 and 3 weeks after the own
  experiment's last reading, but no later than 2027-11-30 (R). Labs may accumulate until then; values are not opened
  before scoring.
- If fewer than 3 clusters exist on that date, test B is reported as not evaluable and the series are held for a
  later analysis under the e-value rule.

## 7. Procedure (as for test A)

1. Student approves; frozen copy and SHA-256 recorded; frozen protocol deposited on OSF (secondary-data
   preregistration template) before step 2.
2. Re-screen candidates by metadata only (IDs, labs, times, stage, temperature, enclosure); record cluster
   membership and a per-lab relatedness table (cultivar, temperature, start stage, enclosure, assay, units,
   harvest, distance from the training labs; Debray et al. 2015). Hash the list.
3. Refit the 6-lab models; freeze fits by hash; list the active stage groups; compute and save development
   directions, D and the prior scales.
4. Write the scoring script from the frozen protocol alone; independent review; hash; guarded, once-only run with a
   lock, exactly as `score_testA.py`.
5. Late series enter only through a dated, hashed addendum written before their values are opened.

## 8. The student's own experiment (one cluster with known temperature)

- Home-grown Ailsa Craig. **Two harvest stages, mature green and breaker (R)** (USDA 7 CFR 51.1860), because the
  test-A advantage was largest in breaker-start series and a breaker-only design would pick the favourable case.
- **Two logged constant temperatures, 15 and 25 C (R).** Reason: kclim and kdiff are anchored at 25 C, so any error
  in the borrowed activation energies grows with distance from 25 C, which makes 15 C (above tomato's chilling
  range) the most informative temperature; 20 and 25 C would repeat the existing range. Check that the analyser
  detects the lower rates expected at 15 C.
- At least 3 jars of 3-5 fruit per stage x temperature plus an empty-jar blank; 1-2 h seals; daily readings for
  14-21 days (every 12 h near the peak); GC-FID through a university partner, or a borrowed, span-gas-calibrated
  analyser.
- **Registered within-lab prediction before harvest:** the frozen model's predicted ratio of time to peak at 15 C to
  that at 25 C, with an interval from the parameter bootstrap. A within-lab ratio removes lab effects and is a
  sharper test of the temperature transfer than one cluster's shape score.
- The experiment counts as one test-B cluster: its lab difference is the mean of its stage x temperature cell
  differences; each cell is also reported separately.

## 9. Reporting and wording

Report every cluster difference, both tasks, the like-for-like contrast, the composite pooled result and the
cumulative e-value, whatever they show. With G <= 5: "consistent with" / "not consistent with". With G >= 6 and a
passed primary test: "the Gwanpua v2 package forecast cold-start shape better than the pre-specified comparator in
a pre-specified external test of G labs", never "the mechanism is validated" or "proven".
