# Test B protocol: FREEZE CANDIDATE v4, not frozen (2026-12-11)

v4 (12-11, after the student asked to focus on Ailsa Craig and get new data quickly): a pre-freeze metadata check
showed the v3 candidate labs are almost all on-vine stage series (rule X1), so test B now draws on **unseen** data
only: a sealed literature search, library copies and author replies (test B, fixed date 2027-03-01), and the
student's own experiment (test C, its own locked addendum). Arm B2 is dropped. v3 is kept in
`docs/protocol_versions/testB/`.

AI-drafted (Claude). Built from `reports/Ailsa Craig gaps after test A.md` section (b), the research-grade report
task (a)11, and two rounds of independent AI critique (12-07, 12-08; deviations log). **It binds nothing** until the
student approves it in chat, it is copied to a dated `_FROZEN_<date>.md` file, and its SHA-256 is recorded in
`docs/ailsa_craig_protocol_hashes.md`, all **before** anyone re-screens or opens candidate test-B series. Earlier
versions are kept in `docs/protocol_versions/testB/`. Choices the AI recommended are marked (R); the student may
change any of them before approving, and the (R) marks are removed in the frozen copy.

## 0. Question and claims

Test A (2 clusters, scored once on 2026-12-06) gave a direction only. Test B asks, on new independent Ailsa Craig
labs whose values no one on the project has seen, whether **the Gwanpua v2 model package as registered** (mechanism plus its start-stage pooling of the starting
state) forecasts ethylene curves better than **the strongest pre-specified empirical comparator**. It is a
comparison of model packages: a win cannot by itself be attributed to the mechanism rather than to the stage
information, so a like-for-like contrast is reported beside it (section 4).

## 1. Data, units and prior exposure

- **Unit:** one independent lab = one cluster. Labs sharing a PI or institute, or whose author lists share at least
  2 people across the candidate papers, form one cluster. A candidate lab related in the same way to any of the 6
  training labs (development or test A) is excluded. Several series from one lab are averaged into one lab
  difference.
- **Eligible series:** detached Ailsa Craig (wild type, untreated control) fruit with an ethylene time series of
  at least 3 points for cold and at least 4 points for warm (so a warm score uses at least 2 points), passing
  exclusion rules X1-X3 and X5-X7 of `docs/ailsa_craig_protocol_screen.md`; X4 is replaced by section 5. A series
  with no stated start stage is assigned stage "unknown" and uses each model's all-series rule.
- **Sources (v4): unseen data only.** A series can enter test B only if nothing about its ethylene curve has been
  seen by anyone on the project (student or AI) before scoring: no value, and no qualitative description of the
  control curve (peak day, fold change, timing or shape words in an abstract, Results or legend). **Any exposure, from
  any source, at any time before scoring, excludes that lab**, with a dated entry in the exposure log, whatever was
  seen. Before the search ran, every DOI already in `reviews/`, `digitised/`, `Ailsa_Craig_Integrated.csv`,
  `duplicates.csv`, earlier reports and the v3 list (including HU23's Dryad data, the unopened YOK09 supplement and
  LIS18) is listed as exposed or explicitly cleared.
  1. New papers found by the sealed search under `docs/ailsa_craig_testB_search_protocol.md`. A script cuts out the
     Methods section before any agent reads it; agents see only that text and record design facts (exposure log
     `results/ailsa_craig_testB_search/exposure_log.md`).
  2. Library copies of paywalled papers never digitised or described (at the freeze: MUR93; others the search lists
     as paywalled). The student saves the PDF without reading it; a script extracts Methods for the design screen.
  3. Raw data from author replies. Requests ask authors to attach the data as a file and put no values in the email
     body; the student saves the attachment unopened into sealed storage.
  The intake window closes on **2027-02-01**, a fixed calendar date set without reference to how many clusters
  exist. Sources after that go to a later locked test. The intake and scoring dates change only by a logged
  deviation made before any test-B value is opened.
- **Already-digitised candidates (verdicts fixed now and final):**

  | Lab (series) | Verdict | Reason |
  |---|---|---|
  | CNR (CIG22), Vineland (ELS16), Hyderabad (BOD16, KIL13, KIL17), IBCAS (QIN16, WAN17, WAN21A), CAU Fu (GAO18, GAO20, LIS18), Nottingham/HRI (THO99) | excluded | values seen (digitised); no re-screen can admit them. X1 (on-vine stage series) recorded descriptively only |
  | Nottingham (LU01) | excluded | values seen (digitised); handling also not stated (X1 unverified) |
  | Tianjin (LIL17) | excluded | its project review contains an ethylene value and curve wording (flag-only script check, 12-11) |
  | Murray 1993 (MUR93) | source 2 above | paywalled, not digitised; its review has no value or curve wording (same check); eligibility judged from the library copy's Methods only |

  Every other series already in `Ailsa_Craig_Integrated.csv` was used in development or test A, or was excluded
  under X1-X7, and is not a test-B candidate.
- **No arm B2 (v4):** other cultivars have their own arms under `cultivar_models/`; any cross-cultivar comparison
  follows `docs/cross_cultivar_pooling_protocol_DRAFT.md`.
- **Prior exposure (Weston et al. 2019):** because test B admits unseen series only, the earlier disclosure (that
  the v3 candidates had been digitised and seen by AI agents) no longer applies to test B. Model choices for test B
  were made on development and test-A data.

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

- **Sign convention (all of sections 4 and 8):** d_j = Gwanpua v2 score minus comparator score in cluster j (lab
  mean); scores are errors, so **negative d_j favours Gwanpua**.
- **Primary claims, tested in a fixed sequence (no Holm):** (1) cold superiority: Gwanpua v2 has a lower lab-mean
  shape score than the SITAR-type comparator; tested at one-sided alpha 0.05. (2) Only if (1) passes: warm
  non-inferiority: Gwanpua v2 is not worse than the template (CV prior) by more than the margin D; one-sided alpha
  0.05.
- **Warm margin D (fixed now, without test-B data):** D = 10 % of the template (CV prior)'s 4-lab development warm
  score (the labs used before test A; the project's 10 % effect margin). The number is computed from saved 4-lab
  outputs and recorded at freeze.
- **Analysis by number of clusters G:**
  - 3 <= G <= 5: estimation only, no significance claim. Model: d_j ~ N(mu, tau^2), where tau covers all
    between- and within-lab variation (no separate sampling variance). Prior mu ~ N(0, 0.5^2) on the score scale;
    tau ~ half-normal with scale 1x the between-lab SD of d from the 6-lab development LOLO (**headline**), with
    0.5x and 2x reported as sensitivity. Headline summaries: posterior mean of mu, 90 % credible interval and
    P(mu < 0). Also every d_j and the mean with a t interval (df = G - 1). Warm: the same on d_j - D. (With the exact
    test the smallest attainable p at G = 5 is 0.031, so no test is run below G = 6.)
  - G < 3: not evaluable; no values are opened (section 6).
  - G >= 6: primary test = exact one-sided sign-flip permutation test on the mean of d_j (all 2^G sign patterns);
    for warm, on d_j - D. Sign test and cluster-level t-test reported as checks.
- **Power (computed by the 12-08 reviewer, exact test, true effect in between-lab SD units):** G = 6: 0.64 at 1 SD,
  0.92 at 1.5 SD; G = 8: 0.79 / 0.98 (alpha 0.05 one-sided). Development points the other way (Gwanpua minus
  SITAR-type mean d = +0.14, SD 0.22), so a non-significant or reversed result is a likely, informative outcome.
- **Like-for-like contrast (secondary, descriptive, no alpha):** Gwanpua v2 with no stage information vs the
  SITAR-type curve with no stage information, both scored. This shows whether any difference comes from the stage
  information or the mechanism.
- **Pooling with test A (secondary, descriptive only, no p-value; test A is never tested again):** the mean and the
  sign count of the test-B cluster differences together with the 2 registered test-A cluster differences against the functional mean curve (the best development
  cold baseline named in the test-A protocol). It mixes two model versions (4-lab and 6-lab fits) and two
  comparators (the SITAR-type curve was never scored on test A), and the test-A comparator was weaker, which favours
  Gwanpua.
- **Betting e-value (secondary):** E = product over clusters of (1 + 0.5 s_j), s_j = +1 for a robust win (d_j < 0 under the
  robustness rule below), -1 for a robust loss (d_j > 0 at every grid temperature), 0 otherwise (exact tie or a sign
  that changes across the temperature grid). Null: in every cluster, given the other clusters, Gwanpua is better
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

## 6. Size and scoring date

- Decision threshold G >= 6 independent Ailsa Craig clusters for a significance test (section 4); 3 <= G <= 5 gives
  estimation only. **G < 3:** test B is reported as not evaluable, its values stay unopened, and its series may join
  a later locked test as fresh clusters. The G >= 6 path is unlikely with the sources available; this is stated in
  advance.
- **Scoring happens once, on 2027-03-01, with no early stop** (a fixed calendar date, chosen before any test-B value was opened,
  to leave time for sealed digitisation, refits and an independent review of the scoring script). Values are not
  opened before scoring.
- **No reuse for new significance tests:** test-B clusters whose values were opened (G >= 3) enter any later test
  only through the cumulative e-value (section 4), never through a new permutation or estimation test.

## 7. Procedure (as for test A)

1. Student approves; frozen copy and SHA-256 recorded, together with the search protocol
   `docs/ailsa_craig_testB_search_protocol.md` and its candidate list as it stands (both hashed in the same record);
   both deposited on OSF (secondary-data
   preregistration template) before step 2. An embargoed registration is acceptable, so no name becomes public
   before a parent's decision; the embargo is lifted no later than the first public report of any test-B result.
2. Re-screen candidates by metadata only, under the search protocol and the section-1 table, (IDs, labs, times, stage, temperature, enclosure); record cluster
   membership and a per-lab relatedness table (cultivar, temperature, start stage, enclosure, assay, units,
   harvest, distance from the training labs; Debray et al. 2015). Hash the list.
3. Refit the 6-lab models; freeze fits by hash; list the active stage groups; compute and save development
   directions, D and the prior scales.
4. Write the scoring script from the frozen protocol alone; independent review; hash; guarded, once-only run with a
   lock, exactly as `score_testA.py`.
5. Every source that arrives before 2027-02-01 enters only through a dated, hashed addendum written before its
   values are opened. On 2027-02-01 the intake manifest (every source, its cluster and exposure status) is hashed and
   the student signs a declaration that they have seen no test-B values.
6. **Sealed digitisation, after step 3's fits are frozen:** one firewalled digitiser (a fresh AI agent with no other
   role in the project, logged) digitises each series and runs the X7 tolerance check, reporting only pass/fail and
   QC numbers. Values are stored outside the repository (`D:\Connor's_Drive\Codex_Editing_sealed\ailsa-craig-testB\`),
   with only file hashes in the repo, so no repo-wide search can read them. No model or protocol choice is made
   after digitisation starts.
7. Digitisation and the scoring-script review finish by 2027-02-22; the script is tested on development data only.
   If they are late, scoring is postponed by a logged deviation, never moved earlier. Values are opened only by the
   scoring script.

## 8. Test C: the student's own experiment (one cluster with known temperature)

Test C is a separate locked test with its own short addendum, written and hashed before harvest, using the frozen
test-B models unchanged. It is the only data collected after the model was built. **Fixed now (the addendum cannot
change them):** the two stages, the two temperatures, the outcomes below, the comparator, cold task only, and
cell-to-lab averaging. **The addendum may set only:** dates, the analyser and its calibration, jar count (>= 3 per
cell) and fruit per jar.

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
  that at 25 C, per stage, with a 90 % **predictive** interval: parameter bootstrap plus jar-level noise (the 6-lab
  development residual SD on the log scale, added to each simulated jar curve before the jar-mean peak is found). A within-lab ratio removes lab effects and is a
  sharper test of the temperature transfer than one cluster's shape score.
- **Test C outcomes, fixed now:** (1) primary: the sign of the experiment's lab difference (Gwanpua v2 minus the
  SITAR-type comparator, cold shape score; the mean of its stage x temperature cell differences), which updates the
  cumulative e-value; one cluster gives no significance claim. (2) Registered prediction: per stage, peak day = the day of
  the maximum of the jar-mean curve; if that maximum is the last reading, the peak is censored and the ratio is a
  bound. A stage passes if its observed ratio (or bound) is compatible with the predictive interval; test C's
  prediction passes only if **both** stages pass. Each cell is also reported.

## 9. Reporting and wording

Report every cluster difference, both tasks, the like-for-like contrast, the descriptive composite with test A and the
cumulative e-value, whatever they show. With G <= 5: "consistent with" / "not consistent with". With G >= 6 and a
passed primary test: "the Gwanpua v2 package forecast cold-start shape better than the pre-specified comparator in
a pre-specified external test of G labs", never "the mechanism is validated" or "proven".
