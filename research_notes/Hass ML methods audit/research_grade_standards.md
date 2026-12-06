# What makes small-data scientific ML "research-grade": an audit checklist mapped to the Hass direct-ML project

Scope and method. These notes extend `research_notes/Small data hybrid ethylene ML/validation_and_leakage.md` and do not repeat it. That file already covers the Kapoor & Narayanan leakage taxonomy, nested CV, the in-sample-baseline leak, sign-flip and TOST arithmetic for 5 groups, conformal limits, and the regime-R/P feature split. This file adds:
- the full REFORMS item list (the earlier notes could not get it)
- DOME
- preregistration evidence standards
- a verified Nadeau–Bengio/Benavoli correction
- SBI-specific baselines and metrics
- negative-result norms
- AI-disclosure policies
- proper scoring rules
- an item-by-item mapping to the project

Local files audited (read-only):
- `reports/SUMMARY.md`
- `model/hass_direct_ml/README.md`, `protocol_as_hashed.json`, `prerun_hashes.json`, `protocol_2c.json`
- `reports/Research-standard checklist (2026-12-01).md`
- `research_notes/Hass tomato transfer ISEF scope/isef_rules.md` (checked only so its ISEF content is not repeated)

Evidence labels: **[Established]** = a peer-reviewed guideline or method I opened. **[Snippet]** = seen only through search-result text; verify before quoting. **[Inference]** = my own derivation or mapping, not stated in a source.

## 1. Reporting standards (REFORMS, DOME, TRIPOD+AI, NeurIPS, MIASE): which items does the project miss?

### Takeaway
The project is strong on REFORMS modules 5–6 (modelling, leakage) and on DOME's baseline requirement. Its clearest misses are:
- **Archival reproducibility:** no DOI-versioned public code or data (REFORMS 2a/2b/2e).
- **Statistical-test justification:** success criteria are point thresholds, with no interval or test (REFORMS 7b/7c; DOME "confidence intervals… and statistical tests", which DOME marks as a *requirement*).
- **External validity:** none so far (REFORMS 8a).
- **A filled-in checklist:** there is no completed REFORMS template or DOME "ML summary table" with section pointers, which both standards ask for.

### Cited Findings
- [Established] REFORMS has 32 items in 8 sections. Authors report the section or page number for each item, and authors and referees decide which items are relevant. The items quoted here are the ones relevant to this audit — [Kapoor et al. 2024, Sci. Adv., doi:10.1126/sciadv.adk3452; arXiv:2308.07832, Table 2](https://arxiv.org/abs/2308.07832); [reforms.cs.princeton.edu](https://reforms.cs.princeton.edu/)
  - **1a–1c:** the population about which the claim is made, why that population was chosen, and why ML was used.
  - **2a:** "Dataset used for training and evaluating the model along with link or DOI to uniquely identify the dataset".
  - **2b:** code "along with link or DOI to uniquely identify the version of the code used".
  - **2c:** the computing infrastructure.
  - **2d:** a README with instructions.
  - **2e:** "Reproduction script to produce all results reported in the paper".
  - **3a–3g:** data source and collection time, sampling frame, usefulness, outcome definition and descriptive statistics, sample size, % missing, and representativeness of 3b for 1a.
  - **4a–4c:** exclusions with rationale, handling of corrupt samples, and every transformation, "preferably through a flow chart".
  - **5a–5f:** all models trained, why those model types, the evaluation method including splits, the selection method, hyperparameter tuning, and "Justification that model comparisons are against appropriate baselines".
  - **6a–6c:** preprocessing and modelling use only training data, dependencies and duplicates are handled, and every feature is legitimate.
  - **7a:** all metrics, and why the selection metric suits the task.
  - **7b:** "Uncertainty estimates (e.g., confidence intervals, standard deviations), details of how these are calculated".
  - **7c:** "Justification for the choice of statistical tests (if used) and a check for the assumptions".
  - **8a:** "Evidence of external validity".
  - **8b:** "Contexts in which the authors do not expect the study's findings to hold".
- [Established] REFORMS mentions preregistration only as a complementary practice "within fields". It is not a checklist item — [arXiv:2308.07832](https://arxiv.org/abs/2308.07832) (text near the list of complementary interventions)
- [Established] DOME (Data, Optimization, Model, Evaluation; ELIXIR ML Focus Group) distinguishes requirements from recommendations. Its requirements include — [Walsh et al. 2021, Nat. Methods 18:1122–1127, doi:10.1038/s41592-021-01205-4; arXiv:2006.16189v4, Table 1 and Box 1](https://arxiv.org/abs/2006.16189v4)
  - independence of training and evaluation sets
  - a "Clear statement that evaluation sets were not used for feature selection, pre-processing steps or parameter tuning"
  - release of "all algorithmic hyper-parameters" and the optimisation protocol
  - "Release of: documented source code + models + executable"
  - "Compare with public methods & simple models (baselines)"
  - "Confidence intervals/error intervals and statistical tests to gauge prediction robustness"

  "Evaluate performance on a final independent hold-out set" is a *recommendation*.
- [Established] DOME's text says baselines "should be compared to the 'sophisticated' method and proven to be statistically inferior". Box 1 asks: "Was a comparison to simpler baselines performed?", "Do the performance metrics have confidence intervals? Are the results statistically significant to claim that the method is superior to others and baselines?" DOME recommends putting an "ML summary table" derived from Box 1 in the supporting information, with a fixed sentence in the methods — [arXiv:2006.16189v4](https://arxiv.org/abs/2006.16189v4)
- [Established] DOME says it mainly targets supervised learning without direct experimental validation, and that its applicability to other ML settings is unclear — [arXiv:2006.16189v4](https://arxiv.org/abs/2006.16189v4) (via search summary of the abstract; full PDF text consistent)
- [Snippet] The NeurIPS checklist: answer "yes" if error bars, confidence intervals or significance tests are reported for the main experiments. A "no" needs a justification. The 2024 guidance says 1-sigma bars are acceptable if stated, that authors should say whether a bar is SD or SEM, and that 2-sigma bars are preferable when normality is not verified. Instructions should give "the exact command and environment needed to run to reproduce the results" — [NeurIPS 2022 Paper Checklist Guidelines](https://neurips.cc/Conferences/2022/PaperInformation/PaperChecklist); [NeurIPS 2021 checklist](https://neurips.cc/Conferences/2021/PaperInformation/PaperChecklist) (the 2024 wording was seen only quoted in search results)
- [Snippet] MIASE (Minimum Information About a Simulation Experiment, Waltemath et al. 2011, PLoS Comput Biol 7(4):e1001122) defines what is needed to reproduce a simulation experiment:
  - the models used and any modifications
  - the simulation procedures and their order
  - processing of the raw numerical results
  - the final output

  SED-ML (BMC Syst Biol 2011) is the machine-readable encoding — [PubMed 21552546](https://pubmed.ncbi.nlm.nih.gov/21552546/); [PMC3084216](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3084216/); [SED-ML, PubMed 22172142](https://pubmed.ncbi.nlm.nih.gov/22172142/)
- [Established, from the earlier notes] Kapoor & Narayanan's 21-question model info sheet and the TRIPOD+AI 27-item checklist are summarised in `validation_and_leakage.md` Q6 and not repeated here.

### Inferences
- [Inference] **Item-by-item status for `model/hass_direct_ml`** (✅ met, ◐ partly met, ✗ not met):

| Item | Status | Evidence / gap | Concrete fix |
|---|---|---|---|
| REFORMS 1a population | ◐ | The README says "exploratory" and names the datasets, but has no single sentence such as "claims apply to Gwanpua-2018 barrels / Cranfield Spain 2019 fruit at 18 °C". | Add a one-line claim-population statement per study. |
| 1c why ML | ✅ | Each study states where ML sits in the mechanism. | – |
| 2a/2b data and code DOI | ✗ | Private GitHub repo; commit hashes are not resolvable by a reader; no DOI. | Archive a frozen release (Zenodo/OSF) with a DOI. Include the extracted barrel data, but not third-party raw data whose licence forbids redistribution; give hashes and download scripts instead. |
| 2c infrastructure | ✅ | `results/environment.json`; `.venv_dl` named in the protocol. | Add CPU model and wall-clock times (they matter for the "8 ms vs 15 min" claim). |
| 2d README | ✅ | Detailed README. | – |
| 2e one reproduction script | ◐ | Separate scripts and logs per study; no single entry point that rebuilds every number in the README table. | Add `reproduce_all.py` or a Makefile that regenerates `results_study*/` and the tables, and record its runtime. |
| 3e/3f sample size, missingness | ◐ | Fruit and barrel counts are given; % missing readings per barrel or fruit is not. | Add a data table per study: units, readings per unit, missing %. |
| 4a exclusions | ◐ | The protocol says "barrels whose…" (some barrels are excluded) and Chile has 59 fruit (not 60). | List every exclusion with its reason in one table. |
| 4c flow chart | ✗ | No data-flow diagram. | One diagram per study: raw data → digitisation → transforms → model input. |
| 5c/5e splits and tuning | ✅/◐ | Folds stated. Erratum 7 notes a tuning mismatch (1,500 vs 3,000 steps; fixed weight decay in LOTO). | Already disclosed. Keep it in the main table, not only in errata. |
| 5f baselines | ✅ | GP, MLP, ridge, population mean, mechanism refit, mechanism published; fold-refit baseline in Study 3. | See section 4 for missing SBI baselines. |
| 6a–6c leakage | ◐ | Erratum 5: prior centred on published parameters fitted to the same barrels. Erratum 3: symbolic-law terms chosen on the full data. | Disclosed. Add a Kapoor–Narayanan model info sheet per study so each leakage type is argued explicitly. |
| 7b uncertainty on the headline numbers | ◐ | SBC coverage is reported. Study 1's 80.45 Hz and Study 3's 0.138 vs 0.132 have no interval. | Add paired intervals (section 3). |
| 7c justification of tests | ✗ | Success rules are point thresholds (e.g. "UDE CV MAE ≤ 81.8 Hz") with no stated error model. | State the test, its assumptions and the unit of inference in each protocol. |
| 8a external validity | ✗ | None confirmatory; Study 2c (Eaks 1983) is an out-of-study test still pending. | Already planned (2c, new harvest). Report 2c whatever its outcome. |
| 8b where findings fail | ✅ | Study 1 fails on the ethylene treatment; Study 3 did not help; one harvest per question. | – |
| DOME "ML summary table" | ✗ | Not produced. | One table per study from DOME Box 1, with the DOME sentence. |
| DOME "statistically inferior baselines" | ✗ | Study 1 claims "matches" and "beats the mechanism" without a test. | Paired fruit-bootstrap CI for UDE − mechanism and UDE − GP. |
| MIASE for the ODE runs | ◐ | The equations live in code (`barrels.py`, `mechanism.py`); the simulation settings (solver, tolerances, gas history) are scattered. | A one-page "simulation experiment" description per study: model version, parameter values, solver and tolerances, inputs, outputs. SED-ML is optional. |

- [Inference] The project's own 1 Dec checklist (`reports/Research-standard checklist (2026-12-01).md`) cites "REFORMS… TRIPOD+AI-style items" but maps to roughly 15 self-chosen items, not to REFORMS item numbers. A referee will look for the numbered template. Fill it in properly, with "n/a + reason" where an item does not apply.

### Gaps
- I did not open the TRIPOD+AI full text this session. Its item numbers remain unverified, as the earlier notes also say.
- FAIR principles for research software (FAIR4RS) and model-specific FAIR guidance were not retrieved, so no FAIR4RS item-level mapping is given.
- I did not open the current (2025/2026) NeurIPS checklist itself. The 1-sigma wording is from a quoted 2024 version.

## 2. Preregistration of computational/ML studies: are timestamped git hashes accepted?

### Takeaway
Preregistration exists in ML: the NeurIPS 2020 and 2021 workshops trialled a protocol-first review model, and OSF has a template for analyses of data the researcher already knows. A private-repo git hash with a self-written timestamp is weak evidence, because git dates are author-set and a private repo is not publicly attested. The accepted pattern is a public, third-party-timestamped registration (OSF Registries or similar) or an external timestamp anchor, with a disclosure of what the analyst already knew about the data. The project's hashes give tamper-evidence of *content* but not trustworthy evidence of *timing*.

### Cited Findings
- [Snippet] NeurIPS 2020 ran "The pre-registration experiment: an alternative publication model for machine learning research", followed by a 2021 repeat ("a full pre-registration review-cycle"). Proceedings are in PMLR vols. 148 and 181. A pre-registered paper is submitted "without any experimental results, describing instead an experimental protocol to be followed after the paper is accepted". The organisers named the field's "heavy reliance upon performance as a proxy for scientific progress" as the problem — [NeurIPS 2020 workshop](https://neurips.cc/virtual/2020/workshop/16158); [NeurIPS 2021 workshop](https://neurips.cc/virtual/2021/workshop/21885); [PMLR v148](https://proceedings.mlr.press/v148/bertinetto21a.html); [PMLR v181](https://proceedings.mlr.press/v181/albanie22a.html)
- [Snippet] The OSF template for secondary-data preregistration (van den Akker et al. 2021, Meta-Psychology) adds questions on the researcher's prior knowledge of the dataset. It asks for that knowledge separately for every author, and for any publications that already used the data. It asks when registration happened, on a scale from before data creation to after analysis. The authors argue preregistration matters *more* for secondary analyses because "knowing about your prior knowledge is crucial for others to determine the validity of your analyses" — [COS blog](https://www.cos.io/blog/preregistering-secondary-data-analyses-yes-you-can); [Tilburg record](https://research.tilburguniversity.edu/en/publications/preregistration-of-secondary-data-analysis-a-template-and-tutoria/); [OSF template wiki](https://osf.io/x4gzt/wiki/Preregistration%20Template)
- [Snippet] Git author and committer dates can be set to any value with environment variables (e.g. `GIT_COMMITTER_DATE`), so a commit date is self-reported — [gist example](https://gist.github.com/wingsum93/6af4ad0089ad3bc183357011ff202dce); [commit-stomping article](https://cybersecuritynews.com/commit-stomping/)
- [Snippet] OpenTimestamps for git (`git-ots`) records evidence that a commit existed before a given Bitcoin block. Anyone can verify it from block headers, without trusting the author — [git-ots](https://pypi.org/project/git-ots/); [Peter Todd, OpenTimestamps git integration](https://petertodd.org/2016/opentimestamps-git-integration). RFC-3161 timestamp authorities are an alternative — [Ocead/timestamping](https://github.com/ocead/timestamping)
- [Snippet] Recent preregistered ML preprints pair an OSF Registries entry with a signed git tag, and sometimes an OpenTimestamps anchor. One warns that "a private-repo commit timestamp is asserted by the authors rather than attested by a neutral registry". These are practice examples, not standards, and I did not open the PDFs — search results for [arXiv:2611.05577](https://arxiv.org/pdf/2611.05577), [arXiv:2609.34292](https://arxiv.org/pdf/2609.34292), [arXiv:2610.05533](https://arxiv.org/pdf/2610.05533)
- [Established] Rule 4 of "Ten simple rules for reducing over-optimistic reporting": "Do not 'fish' for datasets". Define inclusion criteria in advance, do not add or drop datasets according to whether they favour the method, and report all results — [Boulesteix 2015, PLoS Comput Biol 11(4):e1004191, doi:10.1371/journal.pcbi.1004191](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1004191)

### Inferences
- [Inference] **What the project does.** It hashes `protocol_as_hashed.json` (SHA-256 `2686967c…`) and records the stamp in `prerun_hashes.json` (`"stamped_utc": "2026-12-02T18:49:31"`, `"models_fitted": false`). It commits to a *private* GitHub repo (`943ebd0`).
  - That proves the protocol text has not changed since hashing.
  - It does not prove *when* it was hashed. Both the JSON stamp and the commit date are self-written.
  - GitHub's server-side push record is better evidence, but it is not visible to an outside reader of a private repo.
  - The protocol's own "written: 2026-12-03" typo (erratum 7) shows why self-stamps alone are fragile.
- [Inference] **Fixes, cheapest first:**
  1. Before each run, post the protocol hash to a public third-party timestamp: an OSF registration (free, gives a DOI and a frozen timestamp), an OpenTimestamps proof committed beside the protocol, or at minimum an email of the hash to a mentor or teacher, who acts as a human witness.
  2. Retrospectively, archive the existing protocols on OSF now, labelled "registered after the fact, hash matches commit X". That is honest and still useful.
  3. Adopt the van den Akker prior-knowledge fields. Here, "every author" should include the AI agents: earlier sessions' memory files and reports carry knowledge of the data, and the protocol should record what each agent's context contained. The README's "Every dataset here was analysed earlier" line is the right instinct; formalise it.
- [Inference] **Studies 2, 2b and 2c are sequential, preregistered follow-ups.** Each was registered before training, which is good, but 2b's design was chosen after seeing why 2 failed (the README says so). In preregistration terms, the family is "registered, adaptive". Report the full chain (2 → 2b → 2c), the number of attempts, and the fact that only the last attempt passed, so a reader can judge the forking paths. The SUMMARY's headline "Study 2b (met)" should carry "(second attempt, after Study 2 failed)" next to the verdict.
- [Inference] **Success thresholds were set with the baseline values known.** For example, Study 1's "best pure ML + 3" used known GP and MLP scores. That is legitimate, because the margins are relative to known baselines and the UDE result was unknown. The margin's *justification* (why 3 Hz, why 10 Hz) is not stated; see section 3.

### Gaps
- I found no journal or registry policy that explicitly accepts or rejects private git hashes as preregistration. The judgement above rests on the self-reported nature of git dates and on registry practice.
- I did not open the original PMLR proceedings papers. Whether Registered Reports exist for purely computational work at journals in this field (e.g. PLoS Comput Biol) was not checked.

## 3. Statistics for comparing models with few folds or groups

### Takeaway
I have now verified the correction the earlier notes only recalled:
- The Nadeau–Bengio correlated t-test replaces the variance factor 1/n with (1/n + n_te/n_tr).
- Benavoli et al.'s Bayesian correlated t-test uses the same heuristic, ρ = n_te/n_tot.
- Benavoli et al. recommend Bayesian comparison with a ROPE over NHST, and warn that Bonferroni-type corrections depend on how many comparisons the analyst *chooses* to make.

For this project, the unit of inference differs by study:
- **Study 1:** 300 independent fruit in random folds, so a paired fruit-level bootstrap is valid.
- **Study 3:** 10 barrels. An exact sign-flip test has 1,024 patterns, so inference is possible.
- **LOTO (3 treatments):** no inference is possible. Report it descriptively.

### Cited Findings
- [Established] The usual t-test is not calibrated on CV results because overlapping training sets correlate the fold scores. Nadeau & Bengio (2003) proved there is no unbiased estimator of that correlation and proposed the heuristic ρ = n_te/n_tot. The corrected statistic is t = (x̄ − μ)/sqrt(σ̂²(1/n + n_te/n_tr)) with n − 1 df. Benavoli et al. note Nadeau & Bengio studied random resampling, but the heuristic "has since become commonly" applied to k-fold CV — [Benavoli, Corani, Demšar & Zaffalon 2017, JMLR 18(77):1–36, Eq. 1 and footnote 2](https://www.jmlr.org/papers/volume18/16-305/16-305.pdf)
- [Established] The Bayesian correlated t-test (Corani & Benavoli 2015) is for CV results on a single dataset. It "adopts the same heuristic ρ = n_te/n_tot". With a ROPE (their example is ±1% accuracy), it returns P(left), P(rope) and P(right) — [Benavoli et al. 2017, Sec. 3](https://www.jmlr.org/papers/volume18/16-305/16-305.pdf)
- [Established] Benavoli et al.'s criticisms of NHST in model comparison:
  - p-values do not separate effect size from sample size.
  - Statistical significance is not practical significance.
  - Failing to reject licenses no conclusion; "we cannot conclude anything in this case".
  - On multiple comparisons, Bonferroni and similar corrections "inherit all [the] problems" of Type-I thinking, and "the correction factor depends on the way the analyst intends to conduct the comparison" (4 vs 10 comparisons give different thresholds on the same data).

  — [Benavoli et al. 2017, Secs. 2 and 5](https://www.jmlr.org/papers/volume18/16-305/16-305.pdf)
- [Established] DOME requires confidence or error intervals and statistical tests on performance — [arXiv:2006.16189v4](https://arxiv.org/abs/2006.16189v4). REFORMS 7c requires justifying the chosen test and checking its assumptions — [arXiv:2308.07832](https://arxiv.org/abs/2308.07832)
- [Established] Boulesteix Rule 3: the number of datasets needed is "a statistical question". Rule 6: consider several criteria beyond one performance metric — [Boulesteix 2015](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1004191)

### Inferences
- [Inference] **Correction factors (my arithmetic from the verified formula):**
  - 5-fold CV: n_te/n_tr = 1/4, so the factor is 1/5 + 1/4 = 0.45 against a naive 0.20. That is a 1.5× wider SE.
  - LOBO with 10 barrels: 1/10 + 1/9 = 0.211 against 0.10, a 1.45× wider SE.
  - LOBO with 5 groups: the same 0.45, 1.5×.
- [Inference] **Study 1 sanity check.**
  - The UDE fold scores (83.5, 85.9, 69.7, 83.9, 79.2) have mean 80.44 and SD 6.48. Naive SE is 2.90 Hz; corrected SE is 6.48·sqrt(0.45) = 4.35 Hz.
  - The preregistered non-inferiority margin was 3 Hz above the best pure ML, which is smaller than one corrected SE of the UDE's own fold mean.
  - A *paired* comparison is much less noisy, because every model is scored on the same fruit. That is the right analysis. Compute d_i = |e_UDE,i| − |e_GP,i| for each of the 300 fruit (out-of-fold) and bootstrap fruit (B ≥ 10,000) for a 90% CI.
  - Under statistical non-inferiority, "met" requires the upper 95% one-sided bound (the 90% two-sided CI) of mean d to be < 3 Hz. The README's "Met (non-inferiority)" is currently a point-estimate statement. Relabel it "met on the preregistered point rule" until the CI is computed.
- [Inference] **Study 1's third conjunct.** "Symbolic law CV MAE within 5 Hz of the UDE" was evaluated with a law whose terms were picked from the full-data network (erratum 3). The nested post-hoc check produced no law in fold 0.
  - The success criterion is a conjunction of three conditions, so the honest verdict is: conditions 1–2 met on the point rule, and condition 3 not validly evaluated, with its post-hoc nested version failing in 1 of 5 folds.
  - The README's "Met" headline and the SUMMARY's "Study 1 (met, as non-inferiority)" overstate this. **This is the most important wording fix in this audit.**
- [Inference] **Study 3 (10 barrels).**
  - With 10 paired barrel differences, compute the exact sign-flip p (1,024 patterns; smallest one-sided p = 1/1024).
  - Also report the sign test: hierarchical better on 4/10 gives one-sided P(X ≥ 4 | p = 0.5) = 848/1024 ≈ 0.83.
  - Report the paired mean difference (+0.005) with a t-interval (9 df), and a Nadeau–Bengio-corrected interval as a sensitivity check.
  - This turns the bare "not met" into "not met, and the data are compatible with anywhere from a small gain to a small loss" (or not, depending on the CI). That is more informative.
- [Inference] **Leave-one-treatment-out with 3 treatments.** There is no inference: 2³ = 8 sign patterns, so the smallest one-sided p is 0.125. Report the per-treatment values only and label them descriptive. The project already does this, but the README should say so explicitly.
- [Inference] **Multiplicity across the project.** SUMMARY lists about 7 claims, and the direct-ML folder alone has 4 study verdicts plus 2c. Rather than Bonferroni, which Benavoli et al. criticise:
  - declare one primary comparison per study in the protocol
  - label everything else secondary or exploratory
  - report the total count of comparisons made, including withdrawn ones

  "Withdrawn after review" in SUMMARY is good practice here.
- [Inference] **Bayesian alternative.** For Study 3, a Bayesian correlated t-test with a predeclared ROPE (e.g. ±0.01 nmol/kg/s, the protocol's own margin) gives P(hier better), P(equivalent) and P(refit better). That matches the "met / equivalent / not met" structure better than one threshold. Fix the ROPE in the protocol before running.

### Gaps
- I did not open Nadeau & Bengio (2003) itself; the formula is verified through Benavoli et al.'s exact reproduction of it.
- Demšar (2006, JMLR) on multi-dataset comparisons and the Benavoli et al. hierarchical test details were not retrieved.
- I found no source on minimum group counts for Bayesian correlated t-tests with fewer than 10 folds.

## 4. Strong baselines for ODE parameter inference and trajectory forecasting

### Takeaway
Reviewers expect comparison with "the best" well-tuned existing methods, not straw men (Boulesteix Rule 2), and with "simple models" (DOME requirement).
- **Forecasting:** the project's baseline set (population mean, fold-refit mechanism, published mechanism, GP, MLP, ridge, scaled medians) is strong. The remaining additions are a persistence (last-value) forecast for the "after 2 readings" settings, and a probabilistic score (section 7).
- **SBI (Studies 2/2b/2c):** the benchmarking literature says the *metric* matters most. The standard metric is a classifier two-sample test (C2ST) against a reference posterior, averaged over about 10 observations per task. Rejection or SMC-ABC is the classical baseline and is competitive for low-dimensional, cheap simulators. With 4 parameters and about 6 ms per simulation, this project fits that description.

### Cited Findings
- [Established] Boulesteix Rule 2, "Compare the new method to the best": benchmark against current, well-tuned methods, not outdated or poorly parameterised ones. Rule 7, "Validate using independent data". Rule 8: design simulations to cover realistic settings, not only those that match the method's own assumptions — [Boulesteix 2015](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1004191)
- [Established] DOME requires comparison "with public methods & simple models (baselines)" and recommends comparing related methods on the same dataset — [arXiv:2006.16189v4](https://arxiv.org/abs/2006.16189v4)
- [Established] SBI benchmarking (sbibm):
  - "The choice of performance metric is critical".
  - The authors prefer C2ST (accuracy 0.5 means indistinguishable from the reference) for its interpretable scale.
  - MMD depends heavily on the kernel length scale.
  - Posterior-predictive "median distance" is a check, not a metric. A good point estimate can pass it while the posterior is poor.
  - The negative log-probability of true parameters needs averaging over many prior-drawn observations; with about 10 it correlated only 0.3–0.6 with C2ST.
  - They used 10 observations per task, 10k reference samples each, and reported performance against simulation budgets from 1k to 100k.
  - Neural methods generally beat REJ-ABC and SMC-ABC, but classical ABC "can still be competitive for low-dimensional problems with cheap simulators".
  - NPE is preferable when inference is repeated across many observations.

  — [Lueckmann et al. 2021, AISTATS, PMLR 130:343–351; arXiv:2101.04653](https://ar5iv.labs.arxiv.org/html/2101.04653); [PMLR page](https://proceedings.mlr.press/v130/lueckmann21a.html)

### Inferences
- [Inference] **The SBI gap.** Study 2b's agreement check uses the largest median gap (≤ 0.3) and 90%-interval overlap on **2 barrels** (T02, T05), against an MCMC reference whose R-hat is still above 1.1. Against sbibm norms:
  1. The reference itself is not converged, so it is not a valid reference posterior. Rerun with a sampler that converges (e.g. longer chains, or more ensembles started from overdispersed points) until R-hat < 1.01, or use exact grid or SMC on these 4 parameters if feasible.
  2. Use C2ST (NPE samples against reference samples) as the agreement metric, not only median gaps.
  3. Report it on more than 2 observations: all real barrels, plus about 10 simulated observations with exact references.
  4. Add a rejection-ABC or SMC-ABC baseline at the same simulation budget (120k). The "100,000× faster" comparison is against MCMC; the fair amortisation claim is against the cheapest adequate alternative.
- [Inference] **Report the simulation budget alongside accuracy** (sbibm reports curves over 1k–100k). One extra run at 10k and 30k simulations shows whether 120k was needed.
- [Inference] **Forecasting baselines.**
  - For "after 2 readings" forecasts (Study 3), add persistence (carry the last observed value forward) and "published mechanism re-initialised at the 2nd reading".
  - Both are standard naive references. Without them, the 0.136 vs 0.168 comparison lacks a floor. These baselines are standard practice, not taken from a source opened here.
- [Inference] **Name the hardest baseline per study in the protocol before running.** The project memory rule "full eval vs hardest baseline" is good practice; make it auditable by putting the named baseline in the hashed protocol. Study 3 did this (fold-refit). Study 1 named several baselines.

### Gaps
- I did not retrieve Talts et al. (2018) on SBC, or newer SBI calibration diagnostics (e.g. expected coverage tests and TARP), so the project's SBC chi-square approach is not benchmarked against them here.
- No source was opened on forecasting-skill baselines (e.g. Hyndman's naive and seasonal-naive references or skill scores). The persistence recommendation is general practice, cited to no source here.

## 5. Negative results and failure reporting: how to present "not met" honestly

### Takeaway
Norms: report all results whether or not they favour the method; fix inclusion criteria in advance; state limitations (Boulesteix Rules 4–5). Failing to reject a null is *not* evidence of no difference (Benavoli et al.).
- The project already exceeds typical practice: every study has a verdict, there is a "Withdrawn after review" list, and errata are kept.
- What it lacks:
  - a three-valued verdict (met / not met / not evaluable)
  - effect sizes with intervals for the failures, so that "not met" is informative
  - an archived public record, so the negative results are findable

### Cited Findings
- [Established] Boulesteix Rule 4: report all results; do not add or drop datasets according to their outcome. Rule 5: think of the no-free-lunch theorem and report limitations. Rule 9: provide all information (definition, parameters, code, data) — [Boulesteix 2015](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1004191)
- [Established] Under NHST, a non-significant result licenses no conclusion. Benavoli et al. criticise a published claim of "no significant difference" being read as equivalence. A Bayesian test with a ROPE can positively support practical equivalence — [Benavoli et al. 2017, Sec. 2](https://www.jmlr.org/papers/volume18/16-305/16-305.pdf)
- [Snippet] The NeurIPS checklist allows "no" answers with a justification (e.g. error bars "too computationally expensive"). A transparent "not done, because…" is acceptable, an unexplained omission is not — [NeurIPS 2022 checklist](https://neurips.cc/Conferences/2022/PaperInformation/PaperChecklist)
- [Established] REFORMS 8b asks for "Contexts in which the authors do not expect the study's findings to hold" — [arXiv:2308.07832](https://arxiv.org/abs/2308.07832)

### Inferences
- [Inference] **Use three verdict labels consistently** across README and SUMMARY:
  - **Met**
  - **Not met:** a valid test, and the effect was in the wrong direction or too small
  - **Not evaluable:** the reference or test was invalid

  Study 2 is already correctly "not evaluable" in erratum 1, but the README table says "Not met (see erratum 1)". Change the table cell itself.
- [Inference] **Give every "not met" an effect size and interval.** For example, Study 3: +0.005 nmol/kg/s [CI], 4/10 barrels, sign-flip p. A reader can then tell "no effect, precisely estimated" from "underpowered".
- [Inference] **Keep the "Withdrawn after review" list** (SUMMARY) and add *who* found each error (which AI reviewer, which human) and when. That is the audit trail for a referee.
- [Inference] **Self-assessment wording.** SUMMARY's "Methods: research-grade" is a self-rating. Reviewers prefer verifiable statements, for example: "follows REFORMS items 1–8 (template attached); preregistered with public timestamps (OSF DOI); reviewed by two AI agents; not yet reviewed by a human domain expert." Replace the label with the checklist evidence.
- [Inference] **Make negative results findable.** A public OSF or Zenodo deposit of the protocol, results JSON and README (with DOI) is the low-cost equivalent of publishing negative results. Private GitHub is invisible to the field.

### Gaps
- I found no dedicated "Ten simple rules" article on negative results in computational biology. Boulesteix 2015 is the closest PLoS Comput Biol source.
- Journals for negative ML results and workshops such as "I Can't Believe It's Not Better" were not searched.

## 6. AI-written code and AI reviewers: disclosure norms and reproducibility concerns

### Takeaway
Publishers converge on four rules:
- AI cannot be an author.
- AI use in the *research process* (code, analysis) must be described in **Methods**.
- Pure copy-editing is exempt.
- Peer reviewers must not upload manuscripts to AI tools.

Elsevier's June 2026 policy is the most explicit: "AI-assisted code must be declared in detail in Methods". The ISEF rules are already covered in `isef_rules.md`. The new point for this audit is that two AI agents reviewing AI-written code are not "independent review" in the sense referees mean. GPT-4 feedback overlapped with human reviews about as much as two humans overlap with each other (about 30–39% of points), so most of what a human expert would raise is missed by any single reviewer.

### Cited Findings
- [Established] Elsevier generative-AI policy (updated June 2026):
  - A separate AI declaration is required at submission and appears in the article. It names the tool, its purpose, and the extent of the author's oversight.
  - "AI used in research design, methods, code development, or data analysis is described in the Methods section, not the declaration. AI-assisted code must be declared in detail in Methods."
  - Spelling and grammar checks are exempt.
  - AI cannot be an author; humans remain accountable.
  - Data visualisations are allowed only if "directly derived from underlying data through reproducible methods".
  - Reviewers "must not upload manuscripts, or any part of them, into AI tools" and must disclose AI use in their reviews.

  — [Elsevier, Generative AI policies for journals](https://www.elsevier.com/en-au/about/policies-and-standards/generative-ai-policies-for-journals)
- [Snippet] Nature Portfolio: LLM use for "AI assisted copy editing" need not be declared, implying other uses must be. The policy page redirected to a login and was not read in full — [search summary citing Nature policy](https://www.kennesaw.edu/research/ai-disclosure.php); [Nature AI policy URL](https://www.nature.com/nature-portfolio/editorial-policies/ai)
- [Snippet, conflicting] Science (AAAS): one university guide says Science bans AI-generated text and requires full prompt disclosure. A policy-checker tool says AI-assisted text is allowed with detailed disclosure including full prompts. Both agree AI cannot be an author. I could not open the AAAS policy page (HTTP 403) — [Kennesaw State guide](https://www.kennesaw.edu/research/ai-disclosure.php); [BioRender policy check](https://policycheck.tools.biorender.com/journal/science)
- [Snippet] As of October 2025, about 70% of journals had AI-use guidelines, and Methods was the most common place for disclosure — [arXiv:2512.06705](https://arxiv.org/pdf/2512.06705)
- [Snippet] A CDC template suggests a Methods statement for AI-generated analytic code noting that authors "reviewed, tested, and validated all code" — [CDC considerations](https://www.cdc.gov/si/resources/considerations-for-generative-si-use-in-scientific-work.html)
- [Established] ISEF/Society for Science Generative AI Use Table (Oct 2025). Rows relevant here:
  - "Use AI to write initial code for your project": acceptable "only with explicit citation stating which portions of the code were AI generated and with a log of the prompts".
  - "Use AI to produce your conclusions, future steps, etc.": "Never acceptable".
  - "Use AI to help identify appropriate statistical tests or software tools": acceptable with a prompt log, but "Interpretation of data must be done by the student researcher".
  - "Use AI to collect data… Use AI to provide citations that back up your claims": never acceptable.
  - "Affiliated fairs may adopt their own, more strict, policies."

  — [Generative AI Use Table PDF](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2026/Rules/Generative-AI-Use-Table.pdf) (full ISEF analysis in `research_notes/Hass tomato transfer ISEF scope/isef_rules.md`)
- [Snippet] Liang et al. (NEJM AI 2024; 3,096 Nature-family and 1,709 ICLR papers): GPT-4 feedback overlapped with human reviewers by 30.85% (Nature) and 39.23% (ICLR), against 28.58% and 35.25% between two humans. Overlap was higher for weaker (rejected) papers (43.80%). 57.4% of users found it helpful. The lead author said LLM feedback "cannot substitute specific and thoughtful human feedback by domain experts" — [arXiv:2310.01783](https://arxiv.org/abs/2310.01783v1); [Stanford HAI](https://hai.stanford.edu/news/researchers-use-gpt-4-generate-feedback-scientific-manuscripts)

### Inferences
- [Inference] **What the project does.** Code is "largely AI-written and labelled as such" (per the task brief). Critique comes from two AI reviewer agents. I found no per-file or per-study AI-provenance statement and no prompt-log export inside `model/hass_direct_ml/`. A grep of the main tree for "AI-generated" or "prompt log" finds only the ISEF-scope and Ailsa Craig documents.
- [Inference] **Fixes:**
  1. Add an `AI_USE.md` per study folder. For each file, list who wrote it (AI agent and model, or the student), what the student reviewed or changed, and what tests verify it. This is the Elsevier "in detail in Methods" standard and the ISEF "which portions" standard.
  2. Export session transcripts as the prompt log (the Claude app can export them) and archive them with hashes beside the protocol.
  3. **Rename "independent adversarial review".** Two agents from the same model family, prompted by the same pipeline, share blind spots, so they are not independent in the referee sense. Call it "automated adversarial review (2 AI agents)".
  4. Add at least one human check: a mentor, a teacher, or a domain scientist emailed a 1-page summary. Liang et al.'s overlap figures imply a single AI review catches only about a third of the points a human expert raises (and vice versa).
- [Inference] **The interpretation boundary.** The README's "Honest reading" and "Bottom line" sections, and SUMMARY's claims, appear to be AI-drafted conclusions. Under the ISEF table ("Use AI to produce your conclusions… Never acceptable") and journal accountability rules, the student must write or substantively rewrite the interpretation and must be able to defend every claim. The project memory says ISEF was dropped on 4 Dec but its rigor rules were kept, so this boundary still applies under the project's own standard. The AI-drafted versions can stay as labelled drafts.
- [Inference] **Reproducibility concern specific to AI code.**
  - AI-generated code can silently diverge from the protocol. Erratum 3 ("deviation 1 that was never written"; the threshold rule changed) and the clipping-vs-truncation mismatch (erratum 2) are examples.
  - Fix: add a protocol-to-code conformance test per study. A short script asserts that the protocol's key settings (prior bounds, truncation vs clipping, selection rule, epochs, seeds) equal those in the code. Run it before the hash stamp.

### Gaps
- I could not read the Nature or Science policy pages directly (login redirect and HTTP 403). Their wording here comes from secondary sources, which conflict for Science.
- I found no study of how reliable *multi-agent* LLM review is for code or statistics, as opposed to manuscript feedback.

## 7. Uncertainty-quantification reporting norms (coverage, calibration, proper scoring rules)

### Takeaway
Report probabilistic forecasts with a strictly proper scoring rule (CRPS for continuous outcomes; the interval score for central intervals) as well as empirical coverage. Coverage alone rewards wide intervals, and MAE ignores the predictive distribution.
- The project reports coverage and SBC for the NPE.
- It reports point MAE for the hierarchical forecasts (Study 3), even though those forecasts have full predictive distributions that were never scored.

### Cited Findings
- [Snippet] Gneiting & Raftery (2007, JASA 102(477):359–378) characterise strictly proper scoring rules. They propose the interval score as a utility for interval estimation "that addresses width as well as coverage". Strictly proper rules provide loss functions tailored to the problem; optimum-score estimation generalises maximum likelihood — [DTIC technical report record](https://apps.dtic.mil/sti/html/tr/ADA459827/index.html) (HTTP 403 when fetched; content seen via search abstract); [Heidelberg catalogue](https://heibib.ub.uni-heidelberg.de/search/Record/1628649828)
- [Snippet] The CRPS is strictly proper for univariate predictive distributions. It can be viewed as the integral of interval scores over all nominal levels — citing papers in the same search ([arXiv:2504.01781](https://arxiv.org/pdf/2504.01781v2))
- [Established] REFORMS 7b requires uncertainty estimates and "details of how these are calculated". DOME requires error intervals — [arXiv:2308.07832](https://arxiv.org/abs/2308.07832); [arXiv:2006.16189v4](https://arxiv.org/abs/2006.16189v4)
- [Established] sbibm notes that coverage-type and posterior-predictive checks can pass with a poor posterior. Calibration checks are necessary but not sufficient — [Lueckmann et al. 2021](https://ar5iv.labs.arxiv.org/html/2101.04653)

### Inferences
- [Inference] **Fixes:**
  1. **Study 3:** score the hierarchical and refit predictive distributions on held-out barrels with CRPS, averaged per barrel and then over barrels. Also report the 90% interval score and empirical coverage.
  2. **Study 2b/2c:** add the C2ST against a converged reference to SBC coverage.
  3. **Wherever intervals appear,** state the nominal level, the unit (fruit, barrel or point) and the coverage estimator. Never compute coverage over autocorrelated time points as if they were independent; that is L3.2 again (earlier notes).
- [Inference] The interval score's formula and Gneiting et al.'s "maximise sharpness subject to calibration" paradigm come from my memory, not a page opened this session. Verify both against the JASA paper before putting them in a protocol.

### Gaps
- I could not open the full Gneiting & Raftery text. Theorem numbers and the exact interval-score formula are unverified here.
- No source was found on minimum sample sizes for CRPS-based comparisons with 5–10 groups.

## 8. Consolidated audit: where the project stands against reviewer expectations, ranked by impact

### Takeaway
The process is well above typical student work, and above much published small-data ML, on preregistration intent, failure reporting, grouped validation and errata. The gaps that would most worry an ML-for-science referee, in order:
1. Verdict wording that outruns the evidence (Study 1 "Met", SUMMARY "research-grade").
2. Point-threshold success rules with no intervals or tests.
3. Self-attested timestamps in a private repo.
4. An SBI reference posterior that never converged and was checked on only 2 observations.
5. "Independent review" that is two AI agents.
6. No per-file AI-provenance record or prompt log.
7. No DOI-archived release or filled REFORMS/DOME template.

### Cited Findings
- All findings are in sections 1–7: [REFORMS](https://arxiv.org/abs/2308.07832), [DOME](https://arxiv.org/abs/2006.16189v4), [Benavoli et al. 2017](https://www.jmlr.org/papers/volume18/16-305/16-305.pdf), [Boulesteix 2015](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1004191), [Lueckmann et al. 2021](https://ar5iv.labs.arxiv.org/html/2101.04653), [Elsevier AI policy](https://www.elsevier.com/en-au/about/policies-and-standards/generative-ai-policies-for-journals), [ISEF AI table](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2026/Rules/Generative-AI-Use-Table.pdf), [OSF secondary-data template](https://www.cos.io/blog/preregistering-secondary-data-analyses-yes-you-can), [git-ots](https://pypi.org/project/git-ots/), [Liang et al.](https://arxiv.org/abs/2310.01783v1)

### Inferences
- [Inference] **Prioritised fix list** (each is concrete and cheap):

| # | Gap | Standard | Fix | Effort |
|---|---|---|---|---|
| 1 | Study 1 "Met" despite an invalid third conjunct (erratum 3; nested check failed in fold 0) | Boulesteix R4; REFORMS 7c | Relabel "conditions 1–2 met on point rule; condition 3 not validly evaluable". Propagate to SUMMARY. | Minutes |
| 2 | Point-threshold criteria, no CIs | DOME requirement; REFORMS 7b/7c | Study 1: paired fruit bootstrap of UDE − GP and UDE − mechanism. Study 3: exact sign-flip (1,024) plus a t-CI. Future protocols state the test and margin justification. | Hours |
| 3 | Timing of preregistration is self-attested | Prereg practice (OSF; OpenTimestamps) | OSF registration or OpenTimestamps proof for every future protocol; retro-archive the existing ones, labelled. | <1 h each |
| 4 | Prior knowledge of the data not itemised | OSF secondary-data template | Add the per-"author" prior-knowledge field, including AI agents' contexts and memory. | Minutes |
| 5 | SBI reference unconverged; 2 barrels; no C2ST or ABC baseline | sbibm | Converged reference (R-hat < 1.01), C2ST on all barrels and about 10 simulated observations, REJ/SMC-ABC at an equal budget, budget curve. | A day |
| 6 | "Independent review" = 2 AI agents | Liang et al.; publisher accountability | Rename; add one human expert or mentor review; log reviewer identity per erratum. | Low |
| 7 | No AI provenance or prompt log per study | Elsevier Methods rule; ISEF table | `AI_USE.md` per folder plus exported transcripts with hashes. | Low |
| 8 | AI-drafted conclusions | ISEF table ("conclusions… never"); author accountability | The student rewrites "Honest reading", "Bottom line" and SUMMARY claims in their own words. | Medium |
| 9 | No DOI release or reproduce-all script | REFORMS 2a/2b/2e; DOME | Zenodo/OSF release with DOI; `reproduce_all` entry point. | Hours |
| 10 | No filled REFORMS or DOME template | REFORMS; DOME | Fill the 32-item template and the DOME ML summary table per study, with "n/a + reason". | Hours |
| 11 | Predictive distributions not scored | Proper scoring (Gneiting & Raftery) | CRPS and interval score for Study 3 and future forecasts. | Hours |
| 12 | Protocol-to-code drift (errata 2, 3) | DOME "release hyper-parameters / protocol" | Conformance test asserting protocol settings equal code settings, run before hashing. | Hours |
| 13 | Sequential attempts (2 → 2b → 2c) | Forking paths; Boulesteix R4 | Headline each verdict with its attempt number and the prior failures. | Minutes |
| 14 | Multiplicity across many claims | Benavoli Sec. 5 | One primary comparison per protocol; count and report all comparisons, including withdrawn ones. | Minutes |

- [Inference] **What the project already does that reviewers rarely see** (keep it):
  - hashing before fitting
  - reporting every outcome, with a "Withdrawn after review" list
  - errata kept in place
  - fold-refit baselines (fixing the in-sample-baseline leak)
  - grouped validation by the true independent unit
  - post-hoc analyses explicitly labelled as not preregistered
  - an explicit "exploratory, not confirmatory" status line

### Gaps
- This audit did not re-run any code or check the numbers in the README against the results JSON. Item 1's conclusion rests on the README's own errata text.
- I did not inspect the Ailsa Craig tomato branch or the other Hass folders (thermal_time, multistate, semimarkov) item by item. The mapping above is specific to `model/hass_direct_ml` and SUMMARY.
