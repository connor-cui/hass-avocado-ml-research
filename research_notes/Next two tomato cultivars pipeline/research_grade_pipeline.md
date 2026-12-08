# Research-grade pipeline for transferring the Gwanpua avocado ethylene model to two more tomato cultivars, with the Ailsa Craig lessons

*AI-written research notes (Claude), 8 December 2026. Read-only on project files; no PDFs downloaded; nobody contacted.*

**How to read the citation marks.** **[Crossref 12-08]** means the DOI was resolved on the Crossref API on 8 Dec 2026 and the title, first author, journal and year matched. **[content: page]** means an abstract, publisher page, preprint page or HTML full text was read for the claim. **[content: search summary]** means the claim was seen only in a search-engine summary. **[content: prior knowledge]** means the DOI was verified but the specific claim was not re-read today, so spot-check it before formal use. **[project file]** means a local file read today, cited by path. **UNVERIFIED** means not confirmed. Two DOIs were already verified in the project's 7 December report and are marked **[Crossref 12-07, project report]**.

**What Ailsa Craig (AC) did, in one paragraph** (from `reports/Ailsa Craig research grade assessment.md`, `docs/ailsa_craig_STATUS.md`, `docs/ailsa_craig_deviations_log.md` [project files]). Ethylene curves were digitised from papers. Development used leave-one-lab-out (LOLO) cross-validation on 4 labs (primary) and 5 labs (sensitivity). Avocado activation energies were kept, kdiff was fixed at 15 d-1, Vmax, kclim_ref and Km_clim were refitted, and f0 per series and a scale per lab were added. A hash-frozen, once-only external test A on 2 lab clusters was scored on 12-06. The procedure was rated research grade. The evidence was rated "hypothesis-generating" because the smallest attainable exact p with 2 clusters is 0.25. Packaging and independent review were below standard. Most of the late repairs trace back to six root causes. These are the lessons the pipeline below is built to prevent:

- **R1. Rules written after seeing results.** Exclusion rules came on 12-05, the development set changed from 13/8 to 10/5 to 9/4, the primary metric was proposed after the development shape scores were seen, and the bandwidth, Q10 and lambda grid were chosen post hoc.
- **R2. Test data seen before the freeze.** AI agents digitised and re-measured the test-A points, and the template and Q10 were shaped with test-A curves in view.
- **R3. Too few clusters in the locked test** (2).
- **R4. Weak or unequal comparators.** Unregistered mean curves were used, a SITAR-type curve later beat Gwanpua on development, and stage information was used asymmetrically between models.
- **R5. Identifiability found late.** Km_clim was unidentifiable, an exact Vmax-Km_clim-C-lab-scale symmetry existed, kdiff was fixed after the fact, and Sobol v1 had to be repaired.
- **R6. Records and packaging done last.** There were stale STATUS lines, a "confirmatory" mislabel, a data hash recorded late, no licence, no DOI, no human review, 55 non-CC-BY figure images and 143 files needing a personal-data scrub.

---

## Phase 0 (precedes everything): context of use, claim template and the decision to stop

### Takeaway
Write, before any data search, the question, the decision the model informs, the domain (temperatures, harvest stages), the claim you hope to make and the evidence grade each outcome would earn. AC wrote its context-of-use paragraph and claim box only on 12-07, after test A. Doing it first fixes what counts as success.

### Cited Findings
- Credible-practice rule 1 is "define context clearly"; the Ten Rules also include "get independent reviews" and "test competing implementations" — Erdemir et al. 2020, J Transl Med, doi:10.1186/s12967-020-02540-4 [Crossref 12-08; content via project report] — [Crossref](https://api.crossref.org/works/10.1186/s12967-020-02540-4)
- Environmental-model development is framed as ten iterative steps from purpose and context, through performance criteria, to evaluation — Jakeman, Letcher & Norton 2006, doi:10.1016/j.envsoft.2006.01.004 [Crossref 12-08; content: prior knowledge] — [DOI](https://doi.org/10.1016/j.envsoft.2006.01.004)
- "Confirmatory" is defined by fixing the analysis before the outcome is seen, not by sample size — Nosek et al. 2018, PNAS, doi:10.1073/pnas.1708274114 [Crossref 12-08; content via project report] — [DOI](https://doi.org/10.1073/pnas.1708274114)
- AC's context of use and claim box were drafted 12-07, after test A was scored; the claim box is still awaiting the student's approval — `model/ailsa_craig/README.md` lines 19-52 [project file]

### Inferences
- **Do:** one page per cultivar, saved in `docs/<cultivar>_context_and_claims.md`. It should state the question (for example, "does the AC-refitted Gwanpua structure forecast cultivar X's cold-start ethylene curve shape better than a SITAR-type curve?") and the domain (stage at time origin, temperature range). It should also give the target number of independent external labs, and a claim table mapping every outcome (win, loss, null, not evaluable) to the wording it would allow, in the evidence-ladder style of the 7 Dec report.
- **Acceptance check:** the student approves the page; it is committed and its SHA-256 is recorded before the search in Phase 1 starts.
- **AC lesson:** the claim box was written after the result, and two different headlines had drifted into different files (audit item A2). One pre-written claim table removes both problems.

### Gaps
- No postharvest-specific context-of-use standard was found (the 7 Dec notes also found none); Erdemir and ASME V&V 40 are borrowed from biomedical modelling.

---

## Phase 1: data discovery and inventory (search strategy, deduplication, independence by lab)

### Takeaway
Treat discovery as a small systematic review. Use a written search string over at least two bibliographic databases plus backward and forward snowballing, a PRISMA-style flow count, a duplicates table, and a lab-cluster table built from author lists and affiliations, all before anyone digitises an ethylene value. Make it a **metadata-only** inventory: cultivar, treatment, detached or on-vine, temperature, enclosure, assay, units, number of points, figure ID. Nobody opens the curves at this stage.

### Cited Findings
- PRISMA 2020 is the current reporting guideline for systematic reviews (27-item checklist and flow diagram) — Page et al. 2021, BMJ, doi:10.1136/bmj.n71 [Crossref 12-08; content: prior knowledge] — [DOI](https://doi.org/10.1136/bmj.n71)
- Snowballing guidelines (backward via reference lists, forward via citations, iterated to saturation) — Wohlin 2014, EASE '14, doi:10.1145/2601248.2601268 [Crossref 12-08; content: prior knowledge] — [DOI](https://doi.org/10.1145/2601248.2601268)
- Not every academic search system is suitable as the principal system for systematic searching; Google Scholar is unsuitable as the principal source because its results cannot be reproduced — Gusenbauer & Haddaway 2020, Res Synth Methods, doi:10.1002/jrsm.1378 [Crossref 12-08; content: prior knowledge] — [DOI](https://doi.org/10.1002/jrsm.1378)
- Duplicate records crossing the training and test sets are a named leakage type (L1.4). Non-independence between training and test samples (L3.2) is leakage "unless the scientific claim is about a distribution" that includes the dependence — Kapoor & Narayanan 2023, Patterns, doi:10.1016/j.patter.2023.100804 [Crossref 12-08; content: ar5iv HTML full text] — [ar5iv](https://ar5iv.labs.arxiv.org/html/2207.07048)
- For external validation, describe how related the validation sample is to the development sample (case mix, setting) to tell reproducibility from transportability — Debray et al. 2015, J Clin Epidemiol, doi:10.1016/j.jclinepi.2014.06.018 [Crossref 12-08; content via project report] — [DOI](https://doi.org/10.1016/j.jclinepi.2014.06.018)
- AC lesson, duplicates: `duplicates.csv` lists CHH22 = CHE22, DON14 = DON13, WAN19-F2C = WAN19-F2B and LI20-F2A-STAGE = an "OTHER-PDF" workbook row, which was **wrongly mapped at first** (corrected 12-05). `fit_ac.load_series` now refuses to load a series together with its duplicate — `docs/ailsa_craig_deviations_log.md` lines 83-85 [project file]
- AC lesson, cluster rule: labs sharing a PI or institute, or with at least 2 shared authors across papers, form one cluster. This was written only in the test-B draft (12-07/08), not at discovery — `docs/ailsa_craig_testB_protocol_DRAFT.md` lines 20-22 [project file]
- AC lesson, the only open AC numeric ethylene deposit found was a three-stage Dryad table; "on request" data sharing succeeds about 6.8% of the time (figure quoted in the gaps report) — `reports/Ailsa Craig research grade assessment.md` lines 153, 161 [project file]

### Inferences
- **Do:**
  1. A search protocol file listing the databases (for example Web of Science or Scopus plus CAB Abstracts or AGRICOLA; PubMed for molecular tomato papers; Google Scholar only as a supplement), the strings (cultivar synonyms, "ethylene production", "climacteric", "postharvest", "detached"), the date of the search and its yield.
  2. One round each of backward and forward snowballing from every included paper.
  3. A screening table recording the reason for each exclusion.
  4. `duplicates.csv` built by matching figure content and metadata (same lab, same fruit lot, same figure reused in a thesis or review), not only DOIs.
  5. A **lab-cluster table**: PI, institute, author overlap of two or more people, shared germplasm or growth chamber. One cluster is one independent unit.
  6. A per-cluster relatedness row (temperature, stage, enclosure, assay, units, distance from the training labs).
- **Tool:** a spreadsheet plus Python. An optional citation-chaser or Crossref API script for snowballing. No install is needed.
- **Acceptance check:** the flow counts add up. Every candidate series has a cluster ID, and every duplicate pair is linked. Run a count of independent clusters per cultivar. If it is below about 8, the claim ceiling is fixed now (Phase 4), not discovered after the test. Hash the inventory.
- **AC lessons:** the cluster rule came after test A; a duplicate mapping was wrong; candidate test-B series were digitised before any test-B protocol existed. For the new cultivars, freeze the cluster rule and the inventory before any digitising.

### Gaps
- PRISMA, Wohlin and Gusenbauer content is from prior knowledge, not re-read today.
- No published systematic map of tomato-cultivar ethylene time series was found, so cluster counts for any new cultivar are unknown until Phase 1 is run.

---

## Phase 2: inclusion/exclusion and analysis protocol written and hashed before any model result

### Takeaway
Selecting data because it helps the model's results makes the evaluation biased whatever the intent. Every choice that depends on the data (which series, which metric, which baseline, which bandwidth) multiplies the number of analyses that *could* have been run. The legitimate way to handle low-quality or awkward series is to keep them under rules fixed in advance. The tools for this are quality labels, pre-specified quality weights, a digitisation-error floor in the likelihood, robust (heavy-tailed) likelihoods, and sensitivity sets reported beside the primary set. Never drop or keep series according to how they score.

### Cited Findings
- Undisclosed flexibility in data collection and analysis lets almost anything be presented as significant. Simulations of four common degrees of freedom (dependent variables, sample size, covariates, subsets of conditions) give false-positive rates far above the nominal 5%. A search summary gives "about 60%"; the paper's own figure is about 61% [content: prior knowledge, not re-read; the exact figure is unconfirmed]. — Simmons, Nelson & Simonsohn 2011, Psychol Sci, doi:10.1177/0956797611417632 [Crossref 12-08; content: search summary] — [BITSS summary](https://www.bitss.org/education/mooc-parent-page/week-2-publication-bias/is-there-a-credibility-crisis/false-positive-psychology-2/)
- The six author requirements (content: BITSS page): decide the stopping rule in advance; at least 20 observations per cell or justify the cost; list all variables collected; report all conditions; **when observations are excluded, also report results with them included**; when a covariate is used, also report results without it. The four reviewer guidelines include "require evidence that results don't depend on arbitrary analytic choices". — [BITSS](https://www.bitss.org/education/mooc-parent-page/week-2-publication-bias/is-there-a-credibility-crisis/false-positive-psychology-2/)
- The "garden of forking paths": a multiple-comparisons problem arises even when only one analysis is run and there is no fishing, because the analysis details depend on the data. A valid p-value needs to know which analysis would have been run had the data been different — Gelman & Loken 2014, American Scientist 102(6):460, doi:10.1511/2014.111.460 [Crossref 12-08; content: search summary] — [Wikipedia summary](https://en.wikipedia.org/wiki/Forking_paths_problem); Gelman later recommends running the whole set of comparisons and learning from the ensemble with multilevel models, instead of reporting the best one and adjusting — [Gelman blog 2024](https://statmodeling.stat.columbia.edu/2024/06/24/forking-paths-and-workflow-in-statistical-practice-and-communication/)
- Leakage taxonomy (8 types): L1.1 no test set; L1.2 pre-processing on training and test together; L1.3 feature selection on training and test together; L1.4 duplicates; L2 illegitimate features; L3.1 temporal leakage; L3.2 non-independence between training and test; L3.3 sampling bias in the test distribution. The proposed "model info sheet" requires an argument for clean training/test separation at every step and for why the test set represents the distribution the claim concerns. The arXiv abstract reports errors in 17 fields affecting 329 papers — Kapoor & Narayanan 2023, doi:10.1016/j.patter.2023.100804 [Crossref 12-08; content: ar5iv full text and arXiv abstract] — [arXiv](https://arxiv.org/abs/2207.07048); [ar5iv](https://ar5iv.labs.arxiv.org/html/2207.07048)
- REFORMS is a consensus checklist of 32 questions with guidelines, developed by 19 researchers from computer science, data science, mathematics, social sciences and biomedical sciences — Kapoor et al. 2024, Sci Adv, doi:10.1126/sciadv.adk3452 [Crossref 12-08; content: arXiv abstract] — [arXiv](https://arxiv.org/abs/2308.07832). Its modules (study goals, computational reproducibility, data quality, preprocessing, modelling, data leakage, metrics and uncertainty, generalisability and limitations) are [content: prior knowledge].
- A checklist of 34 researcher degrees of freedom across planning, running, analysing and reporting — Wicherts et al. 2016, Front Psychol, doi:10.3389/fpsyg.2016.01832 [Crossref 12-08; content: prior knowledge; count unconfirmed] — [DOI](https://doi.org/10.3389/fpsyg.2016.01832)
- Pre-existing data: disclose prior knowledge of, and access to, the data — Weston et al. 2019, AMPPS, doi:10.1177/2515245919848684 [Crossref 12-08; content via project report]; preregistering analyses of pre-existing data — Mertens & Krypotos 2019, Psychologica Belgica, doi:10.5334/pb.493 [Crossref 12-08; content: prior knowledge]; a secondary-data preregistration template with a worked example, motivated by prior knowledge of a dataset shaping hypotheses and analysis choices — Van den Akker et al. 2021, Meta-Psychology, doi:10.15626/MP.2020.2625 [Crossref 12-08; content: page abstract] — [Meta-Psychology](https://open.lnu.se/index.php/metapsychology/article/view/2625)
- Deviations table fields: plan, change, reason, timing, impact — Willroth & Atherton 2024, AMPPS, doi:10.1177/25152459231213802 [Crossref 12-08; content via project report]
- Legitimate alternatives to outcome-dependent selection:
  - **Multiverse analysis**: report the result across all reasonable processing choices — Steegen et al. 2016, doi:10.1177/1745691616658637 [Crossref 12-08; content: prior knowledge].
  - **Specification curve**: all reasonable specifications plus a joint test — Simonsohn, Simmons & Nelson 2020, Nat Hum Behav, doi:10.1038/s41562-020-0912-z [Crossref 12-08; content: prior knowledge].
  - **Pre-specified, elicited bias and quality adjustments** in evidence synthesis — Turner et al. 2009, JRSS A, doi:10.1111/j.1467-985X.2008.00547.x [Crossref 12-08, issued online 2008; content: prior knowledge].
  - **Robust heavy-tailed (Student-t) likelihoods**, which down-weight outlying observations automatically instead of excluding them — Lange, Little & Taylor 1989, JASA, doi:10.1080/01621459.1989.10478852 [Crossref 12-08; content: prior knowledge].
- AC lessons from the record:
  - The protocol-fitness screen (rules X1-X7) was written on 12-05 "after results and digitiser notes were known" and removed YOK09, LI20-F2B-AIR and WU26-F2B-CON (X3) — deviations log line 48 [project file].
  - ITO21 was first kept on a misread sentence, then excluded under X4, with the 5-lab set kept as a sensitivity — lines 51, 53.
  - The shape-score primary metric was "proposed on 12-04 after the development shape scores had been seen" — line 46.
  - The mean-curve bandwidth (h = 2 d after trying 1/2/4), the lambda grid (widened after an edge hit), lab weighting and the fixed 25% blend weight were all post hoc — lines 30, 37, 40, 45.
  - About 40 variants per task were tried; every "best overall" row is selection-optimistic — lines 160-176.
- AC practice worth keeping:
  - Sparse series kept and quality-labelled ("Support" is a quality note, not an exclusion; the inclusive-data rule).
  - Published SE/SD **not** used as weights, because they are inconsistent across papers (SE vs SD, n unstated).
  - A digitisation floor in the error model, sd = sqrt(sigma^2 + sd_dig^2).
  - Sources: deviations log lines 86-94; `docs/ailsa_craig_parameter_transfer_table.md` line 27 [project files].

### Inferences
- **Why outcome-dependent selection invalidates the evaluation (plain version).** If a series is dropped *because* the model fits it badly, the remaining set is chosen to agree with the model. The resulting error is then an estimate for "series the model already fits", not for new labs. Its null distribution is unknown, because it depends on what you would have dropped had the data been different (Gelman & Loken). In leakage terms, the test set has stopped representing the population the claim concerns (L3.3), and test information has entered a modelling decision (the spirit of L1.3). Even a dropping rule that sounds principled but was written *after* seeing scores is post hoc (Simmons: "explain the exclusions" and report with them included).
- **Do, for each cultivar** (one protocol file, frozen and hashed before Phase 3 values are opened for modelling):
  1. **Eligibility rules X1-X7 copied from AC as the starting point**, with any changes written now. Wording must be quoted against Methods text (the ITO21 misread happened because one sentence was read in isolation).
  2. **Quality labels**: A, B, C by point count, enclosure, assay and digitisation agreement. Labels never exclude; they feed weights or sensitivity sets.
  3. **Pre-specified weights**: equal per lab, then per series within lab (AC's post hoc choice made primary *in advance*). Optionally multiply by a quality weight fixed in a table now.
  4. **Error model fixed now**: Gaussian on log(y + c) with the digitisation floor as primary. A Student-t (nu = 4, fixed) likelihood as the pre-specified robustness check, so that awkward series are down-weighted, not dropped.
  5. **Sensitivity sets named now** (for example "stated-temperature only", "quality A+B only", "exclude enclosed-without-scrubbing"). They are reported beside the primary set and never replace it.
  6. **Metric, baselines, candidate list (with a cap on the number of variants), decision rule and multiplicity**, all fixed now.
  7. **Prior-exposure disclosure** (Weston). Preregister on OSF with the secondary-data template (Van den Akker) when the student approves.
- **Tool:** the AC frozen test-A protocol as a template. `sha256sum` and a git commit. An OSF deposit for an independent timestamp (needs the student's OK).
- **Acceptance check:** the protocol hash is recorded in an append-only hashes file. A second person (or a fresh AI reviewer given only the protocol) checks that it names, without ambiguity, the data set, metric, comparators, decision rule and every sensitivity set. A simple test: could two people apply it and get the same series list?
- **AC lessons:** R1 in full. Nearly every "post hoc" label in the AC deviations log is a choice that could have been fixed on day 1: weights, metric, bandwidth, lambda grid, the exclusion screen, Q10, the blend weight.

### Gaps
- Kapoor's paper count differs between versions (the arXiv abstract says 329; the earlier Patterns abstract may have given a smaller number; not checked).
- Wicherts' "34" and the REFORMS module names are from prior knowledge.
- No postharvest-modelling paper was found that explicitly pre-registers inclusion rules for digitised data, so there is no field precedent.

---

## Phase 3: digitisation (double digitisation, axis calibration, tolerance, unit harmonisation)

### Takeaway
Digitise twice, independently and blind, with stored axis calibrations (pixel and unit pairs for at least two ticks per axis, log flag, image resolution). Report agreement per series as a % of the y-range. Set a per-figure tolerance from the pixel resolution. Harmonise units with a logged conversion table (rate per kg per h; nL vs uL; per fruit to per kg with a stated mass). Propagate the measured digitisation SD into the likelihood and into a sensitivity rerun. **For the test-set clusters, digitisation must be done so that no one who makes model decisions sees the values** (see Phase 4).

### Cited Findings
- WebPlotDigitizer intercoder reliability and validity were "high" (two coders, 3,596 points, 168 series) — Drevon, Fursa & Malcolm 2017, Behav Modif, doi:10.1177/0145445516673998 [Crossref 12-08, issued 2016 online; content via project notes]
- Accuracy against true values ranged 0.23-30.35% for a continuous outcome, so between-coder agreement does not guarantee accuracy — Burda et al. 2017, Res Synth Methods, doi:10.1002/jrsm.1232 [Crossref 12-08; content: abstract via project notes]
- metaDigitise stores each figure's calibration so digitisations can be re-plotted, audited and corrected — Pick, Nakagawa & Noble 2019, Methods Ecol Evol, doi:10.1111/2041-210X.13118 [Crossref 12-08, issued 2018 online; content via project notes]
- Advice for reproducible data extraction in meta-analysis — Ivimey-Cook et al. 2023, Res Synth Methods, doi:10.1002/jrsm.1663 [Crossref 12-08; previously listed as unverified in the project notes; content: prior knowledge]
- AC practice that worked:
  - A blind second pass gave 19 matches, 2 vector-exact and 2 non-matching series, with 96 logged cell corrections.
  - The per-point digitisation SD feeds the error model and synthetic recovery v3.
  - Every point carries DOI, figure, unit, extraction method and tolerance.
  - Sources: `reports/Ailsa Craig research grade assessment.md` line 32; `model/ailsa_craig/README.md` line 56 [project files].
- AC weakness: the blind pass-2 re-digitisation and the 12-05 auditor re-measurement covered the test-A papers, so test values were seen before the freeze — hashes-file late record, cited in the report line 78 [project file].

### Inferences
- **Do:**
  1. Pass 1 and pass 2 by different people or agents, with pass 2 blind to pass 1. Keep both raw CSVs (pixel and calibrated).
  2. Calibrate on the outermost labelled ticks. Record the log-axis flag and the pixel size per unit; tolerance = 0.5-1 pixel in data units.
  3. Agreement per series: mean absolute difference as % of the y-range, plus a time-axis offset check. Rule fixed in Phase 2: if agreement is worse than the tolerance, run a third pass and take the median. Never drop the series.
  4. Record markers versus error-bar ends, and SE/SD/n as printed (the project rule: SE from three repeats is SE, do not infer SD).
  5. A units conversion table with a unit test for each conversion.
  6. Store figure crops privately. Do **not** put non-CC-BY figure images in any public release (AC had 55 such images).
- **Tool:** WebPlotDigitizer (manual mode; cite the version) or metaDigitise (R, install needs OK). Python for agreement and unit tests.
- **Acceptance check:** every series has two passes, an agreement value, a tolerance and a unit-conversion record. The integrated CSV is hashed *now* (AC recorded its data hash late, on 12-07).
- **AC lessons:** (i) hash the data file at the freeze (AC plan line 73 said so; it was not done). (ii) Digitise test-cluster figures in a sealed process (Phase 4). (iii) AC's measured digitisation SD was ahead of standard practice; keep it.

### Gaps
- No plant or food meta-analysis reporting double digitisation with an agreement statistic was found (also noted in the 7 Dec notes).
- The validation studies use simple behavioural graphs; ethylene figures with log axes and overlapping error bars are harder, so treat the published accuracies as indicative only.

---

## Phase 4: test-set lock-away, choosing and freezing an external test by lab cluster before fitting

### Takeaway
Before any fitting, assign whole **lab clusters** (not series) to development or locked test with a rule written in advance. Use a seeded random draw stratified by temperature and stage information, or a pre-declared criterion such as "the most recently published labs". The goal is a test of **at least 6 clusters** (8 is the target), because with G clusters the smallest attainable exact one-sided sign-flip p is 2^-G. Seal the test series: only metadata are visible to the modeller, values are hashed, and digitisation is done by a separate process.

### Cited Findings
- Grouped (blocked) cross-validation is the recognised answer to clustered data — Roberts et al. 2017, Ecography, doi:10.1111/ecog.02881 [Crossref 12-08; content via project report]. Internal-external cross-validation is endorsed for prediction models — Steyerberg & Harrell 2016, J Clin Epidemiol, doi:10.1016/j.jclinepi.2015.04.005 [Crossref 12-08; content via project report]
- Reusing a holdout adaptively overfits the holdout itself; one remedy is to access it only through a differentially private mechanism, and the number of permissible reuses grows roughly with the square of the holdout size — Dwork et al. 2015, Science, doi:10.1126/science.aaa9375 [Crossref 12-08; content: search summary of abstract and Google blog] — [Google Research blog](https://research.google/blog/the-reusable-holdout-preserving-validity-in-adaptive-data-analysis/)
- External-validation sample size should be set by the precision needed for the performance estimates, not by rules of thumb — Riley et al. 2024, BMJ, doi:10.1136/bmj-2023-074821 [Crossref 12-08; content via project report]
- AC lessons:
  - Test A had 2 clusters, so the smallest attainable exact p was 0.25 and the result can only be a direction — report lines 40, 69.
  - The template form and Q10 = 2 were chosen in exploratory fits that included test-A curves ("partly exposed") — deviations log line 27.
  - Test B was demoted to a descriptive check on 12-03 and later redesigned, so its candidate labs were digitised by AI before any test-B protocol existed — test-B draft lines 32-35.
  - Scoring rule: test-B power at G = 6 is 0.64 at 1 SD and 0.92 at 1.5 SD; at G = 8 it is 0.79 / 0.98 — test-B draft line 84 [project files].

### Inferences
- **Do:**
  1. From the Phase 1 cluster table, decide the split by a rule hashed in the Phase 2 protocol (for example, a seeded random 50/50 of clusters stratified by "stated temperature yes/no", or "the most recent half by publication date" as a temporal split).
  2. **Seal**: a separate agent or person digitises test clusters into an encrypted or ignored file. The modeller sees only metadata and the file hash (AC's "one-time token" in `score_testA.py` is the scorer side of this; apply it to digitisation too).
  3. Record in the protocol the clusters, series IDs and data hash.
  4. If fewer than 6 clusters can be held out, either (a) plan accumulation (own experiment, library copies, later papers) with a fixed scoring date and an e-value (Phase 8), or (b) pre-declare that the cultivar's result is "descriptive only".
- **Acceptance check:** the test list and sealed-file hash are in the hashes file before the first fit. A test confirms that the fitting code refuses series IDs on the test list (AC's `load_series` duplicate guard generalised).
- **AC lessons:** R2 and R3. The two biggest limits on AC evidence were fixed at the moment the test set was formed: too few clusters, and values already seen. Neither can be repaired afterwards.

### Gaps
- No literature gives a minimum cluster count for validating mechanistic models. The 6-8 target is the project's own power arithmetic, not a published threshold.
- Dwork et al. content was not read in full.

---

## Phase 5: model transfer (keep / refit / per batch; identifiability by design; structural and practical checks)

### Takeaway
Write the parameter-transfer table *before* fitting. It says which terms stay fixed (transferred assumptions), which are refitted once per cultivar (shared kinetics), and which are per batch (starting state f0 as biological age; lab scale). Then remove known non-identifiabilities **by design**: fix kdiff from physical reasoning, impose a scale convention for the exact Vmax-Km_clim-C-lab-scale symmetry, and report constrained combinations (theta = kdiff Km/Vmax, threshold f*, kclim at 25 C). Next run a structural identifiability check, a numerical Jacobian eigen-check, profile likelihood and synthetic recovery, in that order, **on development data only**.

### Cited Findings
- Gwanpua, Qian & East 2018, Modelling ethylene regulated changes in 'Hass' avocado quality, Postharvest Biol Technol, doi:10.1016/j.postharvbio.2017.10.002 [Crossref 12-08]
- Biological variation in postharvest tomato behaviour, using biological age as a random variable combined with kinetic colour models; three cultivars ('Quest', 'Style', 'Tradiro') at 12, 15 and 18 C — Hertog et al. 2004, Postharvest Biol Technol, doi:10.1016/j.postharvbio.2004.05.014 [Crossref 12-08; content: search summary]
- Biological shift factor / biological age as a modelling tool — Tijskens et al. 2005, Acta Hortic, doi:10.17660/actahortic.2005.687.3 [Crossref 12-08]
- Truss tomato colour and firmness models as functions of biological age at harvest. Batch-average colour and firmness biological ages are linearly related, and the relation "varies per grower, but not per season" — Schouten et al. 2007, Postharvest Biol Technol, doi:10.1016/j.postharvbio.2007.03.011 [Crossref 12-08; content: WUR abstract page] — [WUR](https://research.wur.nl/en/publications/modelling-quality-attributes-of-truss-tomatoes-linking-colour-and/)
- OptiPa, a postharvest model-fitting primer — Hertog et al. 2007, Comput Electron Agric, doi:10.1016/j.compag.2007.02.001 [Crossref 12-08]
- Structural vs practical identifiability; profile likelihood detects both — Raue et al. 2009, Bioinformatics, doi:10.1093/bioinformatics/btp358 [Crossref 12-08]; review — Wieland et al. 2021, Curr Opin Syst Biol, doi:10.1016/j.coisb.2021.03.005 [Crossref 12-08; content: prior knowledge]; comparisons of structural methods — Chis et al. 2011, PLoS ONE, doi:10.1371/journal.pone.0027755 and Villaverde et al. 2016, PLoS Comput Biol, doi:10.1371/journal.pcbi.1005153 [both Crossref 12-08]; software SIAN — Hong et al. 2019, doi:10.1093/bioinformatics/bty1069 [Crossref 12-08]; profile-wise workflow for identifiability, estimation and prediction — Simpson & Maclaren 2023, PLoS Comput Biol, doi:10.1371/journal.pcbi.1011515 [Crossref 12-08]
- One-stage nonlinear mixed-effects estimation (random effects per batch) — Comets et al. 2017, saemix, J Stat Softw, doi:10.18637/jss.v080.i03 [Crossref 12-08]
- AC lessons:
  - The transfer table was written 12-06, after test A. It records 3 activation energies fixed, Vmax, kclim_ref and Km_clim refitted, kdiff fixed at 15 d-1 for identifiability, f0 per series and lab scale per lab — `docs/ailsa_craig_parameter_transfer_table.md` [project file].
  - kdiff could not be freed because Vmax and Km_clim compensate (refit costs at kdiff 10, 15, 25 differ by < 0.2); the choice of 15 was post hoc — deviations log lines 26, 145-148.
  - Km_clim was not identifiable (no lower profile limit; recovery x1.36 above truth in 24/24) — lines 129-141.
  - On 12-08 the zero-eigenvalue direction turned out to be an **exact scale symmetry** (C, Vmax, Km_clim times lambda; lab scales divided by lambda), fixed only by the lab-scale sum-to-zero convention. theta is only weakly constrained; f* at 25 C is the tightest quantity (bootstrap ratio 1.37) — lines 77-79.
  - Upward recovery bias of 10-36% on every shared parameter at the real design — line 125.

### Inferences
- **Do, per cultivar, before any fitting:**
  1. **Transfer table** (copy AC's columns): kept / refitted once / per batch / added. For the new cultivars, also decide whether the **AC refit** (not avocado) is the parent. AC is a closer species-level source, but AC values carry their own upward recovery bias and unidentifiability. Pre-declare which parent is primary and which is the sensitivity analysis.
  2. **Fix by design:** kdiff from tomato gas-exchange considerations (AC 15 d-1 at 25 C, with 10 and 25 as sensitivities, decided now, not chosen by fit cost). A fixed scale convention (for example, lab scales sum to zero, or one reference lab = 1). **Fit in the identifiable parameterisation**, e.g. log theta, log kclim(25 C) and f* (or time to peak and peak height), and derive Vmax and Km_clim only as functions "given kdiff".
  3. **Structural check** of the 2-state ODE with only efflux observed (SIAN, StructuralIdentifiability.jl or StrikePy; each install needs the student's OK). A numerical substitute without installs is the eigen-decomposition of the normalised Jacobian at many parameter draws (AC's `identifiability_features.py`). It is not a proof.
  4. **Practical check**: profile likelihood on the development fit, plus synthetic recovery at the real design (number of series, sampling days, digitisation SD). Record the bias and the share within 25%.
  5. **Per-batch terms** as random effects (f0 on the logit-gap scale above the take-off threshold, as in AC's repaired pooling; lab scale log-normal), estimated by Laplace or EB in SciPy now, and saemix/nlmixr2 later.
  6. **Anchor temperature terms at a reference inside the data** (25 C, as AC repaired), not 283 K, so that activation-energy errors do not leak into the reference rates.
- **Acceptance check:** the transfer table is frozen with the Phase 2 protocol. The identifiability report states which quantities are constrained (with intervals) and which are reported only conditionally. No parameter at a box bound in the primary fit. Recovery bias reported beside every estimate.
- **AC lessons:** R5. The scale symmetry, the unidentifiable Km_clim and the kdiff trade-off were all discovered after evaluation, and they changed the wording of claims on 12-08. With the identifiable parameterisation decided on day 1, those corrections would never have been needed.

### Gaps
- No published structural identifiability result for the Gwanpua 2-state model with efflux-only observation was found. This needs a tool run.
- No published tomato activation energy for the climacteric switch was found in the AC work (the transfer table says so). Ea_clim stays a transferred assumption unless a multi-temperature series is collected.
- Hertog et al. 2004 content is from a search summary only.

---

## Phase 6: baselines a referee accepts (SITAR-type curves, mean curves, naive), using the same information

### Takeaway
Freeze, by name and code hash, a baseline family before development results exist. It should contain (1) naive (flat, or persistence of the first points for warm start), (2) a **registered** mean curve, and (3) a **SITAR-type shape-invariant curve** (spline mean curve plus random shift and size, and scale if estimable). The baselines must use exactly the same information as the mechanistic model: the same start-stage information, the same temperature axis rule, the same warm-start points and the same prior-tuning procedure. Report a like-for-like pair whenever information differs.

### Cited Findings
- Shape-invariant modelling with random shift and scale and a free-knot spline — Lindstrom 1995, Stat Med, doi:10.1002/sim.4780141807 [Crossref 12-08]; SITAR (size, tempo, velocity) — Cole, Donaldson & Ben-Shlomo 2010, Int J Epidemiol, doi:10.1093/ije/dyq115 [Crossref 12-08]; R package `sitar` (version 1.5.0 per the 7 Dec report) — [CRAN](https://cran.r-project.org/web/packages/sitar/index.html)
- Cross-sectional averaging of mistimed curves flattens the mean, which is why curve registration exists — Ramsay & Li 1998, JRSS B, doi:10.1111/1467-9868.00129 [Crossref 12-08]
- Scaled errors and skill against the naive forecast — Hyndman & Koehler 2006, doi:10.1016/j.ijforecast.2006.03.001 [Crossref 12-07, project report]
- A 2026 generic scientific-ML framework for fruit quality prediction exists; hybrids are not expected at this data size — Guo et al. 2026, Postharvest Biol Technol, doi:10.1016/j.postharvbio.2025.114103 [Crossref 12-08; content via project report]
- AC lessons:
  - The mean-curve baselines were unregistered averages. On test A the functional mean forecast shape worse than a flat line, and a development-only aligned mean curve (0.496) beat Gwanpua (0.581) — report lines 113, 40.
  - The SITAR-type curve without stage information scored 0.441 / 0.384 against Gwanpua's 0.581 / 0.573 on development, meeting the effect criteria in both sets — STATUS line 36.
  - Information asymmetry: Gwanpua used start-stage pooling while the comparator was strongest without it. Test B therefore had to be reframed as a comparison of "model packages" with a like-for-like contrast (Gwanpua no-stage 0.636 / 0.532) — deviations log line 79.
  - The warm prior-strength tuning was not symmetric across methods; six common prior rules were tried, and the gap depended on the rule — STATUS lines 102-133 [project files].

### Inferences
- **Do:** freeze in the Phase 2 protocol:
  1. **Naive** (cold: constant at the training mean level; warm: mean of the known points).
  2. **SITAR-type** (natural spline df = 5 fixed, with df 4 and 6 as reported sensitivities, never chosen; random size and shift; Laplace in SciPy; full `sitar` or `saemix` if installed).
  3. **Registered (peak-aligned) mean curve.**
  4. Optionally a **parametric peak** (Richards or log-normal peak with a biological-age shift) as the postharvest-native empirical model.
  5. **One information rule shared by all models**: either every model uses start-stage pooling under the same group rule (≥ 3 training series from ≥ 2 labs, lab-weighted), or none does. The primary comparison is like for like, and the "package" comparison is secondary.
  6. **One tuning rule shared by all models**: the same inner-LOLO lambda grid, the same robust prior centres and scales, the same starts and bounds.
  7. The temperature axis for empirical curves (Q10 = 2, or the mechanistic Arrhenius terms) chosen *before* seeing any test curve. Using the same Arrhenius time axis for every model removes one asymmetry.
- **Acceptance check:** every baseline's code is hashed in the protocol; a test confirms that all models receive identical inputs (same columns, same stage labels); development scores are computed for all models in one run.
- **AC lessons:** R4. The most likely referee objection to AC was "weak comparators", not "too few clusters". A SITAR-type baseline from day 1, with symmetric information, would have made the test-A advantage either credible or absent.

### Gaps
- No published fruit-ethylene study using SITAR as a baseline was found, so the choice rests on the growth-curve literature and on AC's own development results.

---

## Phase 7: development evaluation (leave-one-lab-out, scores, decision rule, double independent critique)

### Takeaway
Run leave-one-lab-out over development clusters, with everything refitted inside each fold. Score with the **same primary score that the test will use** and report proper scores beside it. Apply a pre-written decision rule that includes a minimum effect, a share of labs improved, a harm limit and a control. Then run two independent critiques (code/leakage and evaluation/claims), given code and outputs but not conclusions, **before** any metric leaves the session. Cap and log the candidate list; report selection-adjusted scores for whatever was picked.

### Cited Findings
- Grouped CV for clustered data — Roberts et al. 2017, doi:10.1111/ecog.02881 [Crossref 12-08]; internal-external validation — Steyerberg & Harrell 2016, doi:10.1016/j.jclinepi.2015.04.005 [Crossref 12-08]
- CRPS and coverage are proper scoring tools — Gneiting & Raftery 2007, doi:10.1198/016214506000001437 [Crossref 12-07, project report]
- Use complementary metrics plus visual checks — Bennett et al. 2013, doi:10.1016/j.envsoft.2012.09.011 [verified in the 7 Dec notes, not re-checked today]
- Run all comparisons of interest and learn from the ensemble (multilevel modelling) instead of reporting the best and adjusting — Gelman 2024 blog — [link](https://statmodeling.stat.columbia.edu/2024/06/24/forking-paths-and-workflow-in-statistical-practice-and-communication/)
- AC lessons:
  - Metric mismatch: the test-A development direction came from absolute log-RMSE while the test used the shape score (found after scoring) — deviations log line 62.
  - The Stage-3 predictive gate FAILED but Stage 4 and test A went ahead anyway — lines 28, 66(4).
  - About 40 variants per task were tried; selection-adjusted cold scores were needed — lines 160-176.
  - With 3 labs (20 C-only set), inner-LOLO steps were impossible or degenerate — STATUS line 100.
  - The AC double critiques caught real errors: the f0 pooling across temperatures (bug 1 in two code paths), Sobol v1 design flaws, a release manifest leaking files, and the identifiability misreading — deviations log lines 47, 55, 57, 72, 78 [project files].
  - The user's own method-evaluation rule: label, run fold-honestly, full evaluation against the hardest baseline, double independent critique, fix, commit and push, and only then send metrics (memory index, `method-evaluation-process.md`).

### Inferences
- **Do:**
  1. LOLO over development clusters with a nested inner LOLO for any tuning. If fewer than 4 development clusters exist, pre-declare that no tuning is done (fixed priors) and that inner-LOLO steps are skipped.
  2. Primary score = the test's primary score (AC: centred shape score for cold, log-RMSE on points 3+ for warm). Proper scores (CRPS, interval coverage) are reported beside it.
  3. A decision rule fixed in Phase 2: margin ≥ 10%, ≥ 75% of labs improved, harm limit, exact sign-flip reported, and "verdict counts only if the same in primary and sensitivity sets".
  4. A **variant cap** (for example ≤ 5 candidates per task, named in the protocol). Anything else is labelled exploratory and cannot enter the test.
  5. **Gate:** if the development rule fails, the test still runs (it is a test of the frozen model), but the claim table from Phase 0 already says what a test win then means. Write that down in advance so it is not a late deviation.
  6. Double critique given code and outputs only. Fix, rerun the affected parts, log, commit, then report.
- **Acceptance check:** all development tables are produced by one wrapper script with rc = 0. The critique records are in the deviations log. The development direction for every test comparison is saved beside the frozen test protocol (on the test's own score).
- **AC lessons:** the metric mismatch, the ignored gate, the variant sprawl and the inner-LOLO impossibility with 3 labs can all be prevented by writing the rule, the score and the variant cap in Phase 2.

### Gaps
- No published "decision rule" standard exists for mechanistic transfer with 4-6 labs; the AC rule is home-made but defensible.

---

## Phase 8: external test (hash-frozen protocol, once-only scorer with lock, fixed-sequence testing, exact sign-flip, power with few clusters, e-values)

### Takeaway
Freeze the test protocol by SHA-256 hash (and an OSF timestamp). Write the scorer from the protocol alone and have it independently reviewed and hashed. Then run it **once** under a committed lock with a one-time token, verifying data, fit and code hashes. For primary claims, use **fixed-sequence** testing (for example, cold superiority first, then warm non-inferiority) with an **exact sign-flip** test over clusters when G ≥ 6. With G ≤ 5, use estimation only. A betting **e-value** stays valid under optional continuation and is reported after each locked test.

### Cited Findings
- Fixed-sequence and gatekeeper procedures control familywise error without splitting alpha when hypotheses are tested in a pre-specified order — Westfall & Krishen 2001, J Stat Plan Inference, doi:10.1016/S0378-3758(01)00077-5 [Crossref 12-08; content: prior knowledge]
- Permutation p-values should include the observed arrangement and are exact under full enumeration — Phipson & Smyth 2010, doi:10.2202/1544-6115.1585 [Crossref 12-08; content: prior knowledge]
- E-values: calibration and combination; the product of independent e-values is an e-value — Vovk & Wang 2021, Ann Stat, doi:10.1214/20-AOS2020 [Crossref 12-08]; safe testing — Grünwald, de Heide & Koolen 2024, JRSS B, doi:10.1093/jrsssb/qkae011 [Crossref 12-08]; anytime-valid inference review — Ramdas et al. 2023, Stat Sci, doi:10.1214/23-STS894 [Crossref 12-08; content: prior knowledge]; ALL-IN meta-analysis (e-values for accumulating studies) — ter Schure & Grünwald 2022, F1000Research, doi:10.12688/f1000research.74223.1 [Crossref 12-08]
- Equivalence and non-inferiority testing — Lakens 2017, doi:10.1177/1948550617697177 [Crossref 12-08]
- The cluster-level t-test with q ≥ 2 clusters stays valid at level ≤ 0.083, but its power is only about 13-20% with 2 clusters — Ibragimov & Müller 2010, doi:10.1198/jbes.2009.08046 [Crossref 12-07, project report]
- External-validation sample size should be set by precision — Riley et al. 2024, doi:10.1136/bmj-2023-074821 [Crossref 12-08]; prediction intervals need at least 3 clusters and are very wide with few — Riley, Higgins & Deeks 2011, BMJ, doi:10.1136/bmj.d549 [Crossref 12-08]
- AC practice that worked:
  - Frozen protocol hash identical at the freeze and at HEAD.
  - Scorer committed before the lock (13:45 vs 14:31).
  - A second run refused by the script itself.
  - Sources: report line 32; `docs/ailsa_craig_protocol_hashes.md` [project files].
- AC lessons:
  - Holm made G = 5 impossible (the smallest p 0.031 exceeds 0.025), which led to the switch to fixed sequence.
  - The warm margin had first been computed from 6 labs including known test-A differences; it is now taken from 4 pre-test labs.
  - A date rule would have scored before the own experiment.
  - The breaker-only harvest would have picked the favourable case.
  - A post hoc t(1) "p = 0.042" was a rounding artefact; with unrounded scores, every interval includes zero.
  - Sources: deviations log line 78; report lines 42-56 [project files].

### Inferences
- **Do (per cultivar, separate protocol):**
  1. Primary claims in a fixed sequence.
  2. The analysis is chosen by G, decided in advance: G ≤ 5 means estimation only, with a t interval and a Bayesian normal-normal summary at three between-lab SD prior scales; G ≥ 6 means an exact one-sided sign-flip on the mean lab difference (warm: on d_j - D).
  3. All margins and prior scales computed **from pre-test development data only** and recorded at freeze.
  4. Power table at G = 6 and 8 included in the protocol.
  5. Robustness rule for assumed temperatures: a win counts only if its sign holds at every grid temperature.
  6. Scoring date fixed, no early stop. If fewer than 3 clusters exist on the date, the test is reported "not evaluable".
  7. Betting e-value E = product of (1 + 0.5 s_j) reported after each locked test.
  8. No rounding before any statistic, and no post hoc test statistics.
- **Tool:** a copy of `score_testA.py`, generalised (one-time token, hash checks, lock commit, refuse second run); `scipy.stats.permutation_test` as a reference check.
- **Acceptance check:** the lock file is committed. Outputs are saved unchanged in a separate commit. The RESULT file reports every cluster difference, both tasks and the e-value, whatever they show, worded with the Phase 0 claim table.
- **AC lessons:** the procedure here was AC's strongest part; reuse it. The late fixes (Holm vs fixed sequence, a margin from contaminated data, the date rule, harvest design) all came from writing test B *after* test A had been seen. For the new cultivars, write and freeze the full test protocol in Phase 2, before development results exist.

### Gaps
- Westfall & Krishen, Phipson & Smyth and Ramdas et al. content is from prior knowledge.
- The e-value null used in the AC draft (a per-cluster sign null) is the project's own construction. It follows the e-value literature, but no published worked example for model-comparison sign nulls was checked.

---

## Phase 9: post hoc and sensitivity (temperature, digitisation, Sobol with anchored parameters)

### Takeaway
Pre-specify the sensitivity analyses that you know will be needed: assumed temperature (a tipping-point grid), digitisation error (0, 1 and 2 x sd_dig), kdiff 10/15/25, the parent parameter source, and the Student-t likelihood. Run them as **pre-specified secondary analyses**, not as post hoc rescues. Global sensitivity analysis (Sobol) should vary inputs in a parameterisation that keeps the model's identities intact: anchored at a reference temperature inside the data, with f0 set on the gap scale, and conditional on the fit, stated as such. Anything not pre-specified is labelled post hoc, logged *before* running, and never re-scores the test.

### Cited Findings
- One-at-a-time sensitivity analysis is inadequate for non-linear models; global methods are needed — Saltelli et al. 2019, Environ Model Softw, doi:10.1016/j.envsoft.2019.01.012 [Crossref 12-08; content: prior knowledge]
- Sobol global sensitivity indices — Sobol' 2001, doi:10.1016/S0378-4754(00)00270-6 [Crossref 12-08]; SALib — Herman & Usher 2017, JOSS, doi:10.21105/joss.00097 [Crossref 12-08]; `scipy.stats.sobol_indices` is in SciPy 1.15.3 (checked in the project's 7 Dec report)
- Tipping-point analysis for an unknown covariate — Liublinska & Rubin 2014, doi:10.1002/sim.6197 [Crossref 12-07, project report]
- "Evaludation": six elements, from data evaluation to corroboration with independent data — Augusiak, Van den Brink & Grimm 2014, Ecol Model, doi:10.1016/j.ecolmodel.2013.11.009 [Crossref 12-08; content via project notes]
- AC lessons:
  - Sobol v1 held f0 fixed instead of the gap above the threshold (creating spurious no-take-off draws), anchored Ea_clim at 283 K while kdiff was anchored at 25 C, and varied kdiff without refitting. v2 repaired this: kdiff and temperature dominate, Ea_clim is small once anchored at 25 C, and phi0 has no effect — deviations log lines 72-74 [project file].
  - The test-A temperature sensitivity (28,561 per-series combinations) found cold advantages robust against the functional mean and naive baselines; warm was conditional — STATUS line 37.
  - Ea_clim was never varied in the original sensitivity analysis, although it is the most consequential transferred term — report line 34.

### Inferences
- **Do:** list in the Phase 2 protocol the sensitivity families, ranges, seeds and the classification rule (robust / conditional / none). Run the GSA on development fits only, in the identifiable parameterisation, with temperature anchored at 25 C, f0 on the gap scale, and the conditioning on the fit stated in the reading. Rerun any reporting figure from saved outputs only.
- **Acceptance check:** every sensitivity output CSV has a column naming it "pre-specified secondary" or "POST HOC; registered verdict unchanged". Every post hoc row in the deviations log predates its output commit.
- **AC lessons:** AC ran the temperature and digitisation sensitivity well but post hoc, and Sobol needed a critique to fix its design. Pre-specifying both turns them from explanations into evidence.

### Gaps
- No tomato-specific ranges for Ea_clim or Ea_diff were found, so GSA ranges remain judgement-based (AC used 40-80 and 10-30 kJ/mol).

---

## Phase 10: reporting and release (claim box, TRIPOD+AI/TRACE-style evidence pack, licences, personal-data scrub, AI-use statement, human expert review, archive DOI)

### Takeaway
Ship a single source of truth per cultivar: a claim box with an evidence grade, a TRACE-style evidence pack linking every claim to its number, file and check, and a TRIPOD+AI / TRIPOD-Cluster / REFORMS checklist map. Add a licence per source with a default-deny release manifest, a personal-data scrub, an AI-use Methods paragraph, **one human expert review**, and an archived release with a DOI. Build all of these **as you go**, not at the end. Anything public waits for the student's explicit OK.

### Cited Findings
- TRIPOD+AI supersedes TRIPOD 2015; evaluation data must be distinct from the training data; items 18a-f cover protocol, registration, data and code — Collins et al. 2024, BMJ, doi:10.1136/bmj-2023-078378 [Crossref 12-08; content via project report]
- TRIPOD-Cluster asks for per-cluster results and between-cluster heterogeneity — Debray et al. 2023, BMJ, doi:10.1136/bmj-2022-071018 [Crossref 12-08; content via project report]
- PROBAST+AI flags too few evaluation units and assumed predictor values — Moons et al. 2025, BMJ, doi:10.1136/bmj-2024-082505 [Crossref 12-08; content via project report]
- TRACE documentation of model development, testing and analysis — Grimm et al. 2014, Ecol Model, doi:10.1016/j.ecolmodel.2014.01.018 [Crossref 12-08]
- REFORMS 32-item checklist for ML-based science (applies to the data-driven baselines and hybrids) — Kapoor et al. 2024, doi:10.1126/sciadv.adk3452 [Crossref 12-08]
- Journal AI policies require disclosure in Methods; AI is not an author — [Elsevier generative AI policy](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals); [PLOS ethical publishing](https://journals.plos.org/plosone/s/ethical-publishing-practice) [text-checked in the 7 Dec report, not today]
- AC lessons:
  - The claim box, context of use, evidence pack and AI-use statement were all drafted 12-07, after the test, and still await approval.
  - 28 of 48 sources are CC BY; 55 tracked figure images are not CC BY.
  - The release manifest has 978 files, 143 of which need a personal-data scrub; a minor's name needs a parent's decision.
  - The first manifest leaked an overlay image, CC BY-NC-ND spreadsheets, a zipped PDF and the lock file.
  - Only a private GitHub timestamp exists; there has been no human review; every reviewer was an AI agent from the same system.
  - Stale lines appeared in STATUS, and a "Confirmatory" label had to be struck.
  - Sources: STATUS lines 32, 39-41; deviations log lines 61, 78; report table lines 75-92 [project files].

### Inferences
- **Do, from Phase 0 onward:**
  1. Keep `docs/<cultivar>_claim_box.md` as the only place a headline lives; other files link to it.
  2. Update the evidence pack row by row as each phase closes.
  3. Add a licence column when each source enters the inventory (Phase 1), and default-deny figure images.
  4. Write the personal-data rule at setup (no names, emails or paths with user names in released files) and check it with a grep in CI.
  5. Update the AI-use log continuously (tools, which parts, how they were checked).
  6. Draft the human-review email early, with AI use disclosed and "pre-specified" wording. It is sent only with the student's OK.
  7. OSF deposit of each frozen protocol at freeze (student's OK).
  8. Zenodo release with CITATION.cff at the end (student's OK; a parent's decision if a minor's name appears).
- **Acceptance check:** the checklist map has every item marked met, partly met or not applicable with a file link. The manifest dry run shows no non-CC-BY or personal files. The human reviewer's comments are logged with responses.
- **AC lessons:** R6. AC's packaging gaps (no licence, no DOI, no human review, a personal-data scrub of 143 files, a leaking manifest) were the expensive ones because they were left until last. The prose of anything handed in remains the student's to write (user rule); AI builds the evidence pack, tables and figures.

### Gaps
- No postharvest-specific reporting checklist exists; TRIPOD+AI and TRACE are borrowed.
- Whether in silico Plants or another journal accepts a student-led secondary-data transfer study was not re-checked today.

---

## Running two cultivars in parallel without forking paths

### Takeaway
Share **code**, not **decisions made after seeing results**. Use one tagged code release used by both cultivars, frozen before either cultivar's development fit. Each cultivar gets its own frozen protocol, sealed test set, hashes file and deviations log. Freeze both protocols before either cultivar's development results are opened, and **never** let cultivar A's test results change cultivar B's protocol. If that becomes unavoidable, B's later protocol must disclose it as prior exposure and treat B as a separate, later, conditional test.

### Cited Findings
- Analysis choices that depend on any data, even without fishing, create forking paths — Gelman & Loken 2014, doi:10.1511/2014.111.460 [Crossref 12-08; content: search summary]
- Prior exposure to data must be disclosed, and preregistration of secondary analyses is meant to limit researcher degrees of freedom created by knowing the data — Weston et al. 2019, doi:10.1177/2515245919848684; Van den Akker et al. 2021, doi:10.15626/MP.2020.2625 [Crossref 12-08; content: page abstract for Van den Akker]
- Adaptive reuse of a holdout overfits it — Dwork et al. 2015, doi:10.1126/science.aaa9375 [Crossref 12-08; content: search summary]
- AC precedent: two development sets (4-lab primary, 5-lab sensitivity) were run under one rule, and "a verdict counts only if it is the same in both sets" — deviations log line 53. The test-B draft already lists the comparable cultivars (Micro-Tom, Moneymaker, Momotaro) as an arm B2 "analysed and reported separately and descriptively ... never pooled with Ailsa Craig" — test-B draft lines 30-31 [project files].

### Inferences
- **Do:**
  1. **Code freeze:** tag `pipeline-v1` (simulator, fitting, baselines, scorer template, sensitivity scripts) after AC repairs and before either new cultivar's development fit. Changes after the tag are versioned (`v1.1`); any change that touches a cultivar after its protocol froze is logged in that cultivar's deviations log, with a test showing frozen outputs are unchanged.
  2. **Separate protocols** (`docs/<cultivar>_protocol_FROZEN_<date>.md`), each hashed, with its own cluster table, sealed test list, decision rule and claim table.
  3. **Synchronise freezes:** freeze both protocols before opening either development result, so that no cultivar's development or test outcome can shape the other's rules.
  4. **No cross-peeking:** keep separate working folders and agents. Neither cultivar's test values are opened until its own scoring date, and no reported number from cultivar A goes into a session that edits cultivar B's protocol.
  5. **Shared-parent decision**: if AC fits serve as priors for both cultivars, freeze the AC parent fit (hash) once and use it identically for both.
  6. **Prior-exposure audit**: check whether any candidate series for the new cultivars was already digitised during AC (for example the arm-B2 cultivars). If so, disclose it per series, as AC did for test A.
  7. **One status file per cultivar**, plus a short joint index (user rule: update STATUS when a branch changes).
- **Acceptance check:** two frozen protocol hashes predate any development output commit for either cultivar. A script confirms that each cultivar's outputs were produced by the tagged code hash. The deviations logs show no cross-cultivar decision after freezing.
- **AC lesson:** AC itself showed how fast forking paths grow when each analysis waits for the previous result (test B's design changed three times after test A). Two parallel cultivars double that risk unless both are frozen up front.

### Gaps
- No published methodology was found specifically on running parallel model transfers to several cultivars. The rules above are an inference from the forking-paths, preregistration and holdout-reuse literature.

---

## Pooling across cultivars legitimately afterwards

### Takeaway
Pool only by a pooling analysis written and hashed **before** the first cultivar test is scored. Use a hierarchical (random-effects) model with lab nested in cultivar for the per-lab score differences, and optionally a hierarchical ODE with cultivar-level random effects on shared kinetics. Report the **cross-cultivar claim separately** from each cultivar's own claim. With 3 cultivars the between-cultivar variance is poorly identified, so state its prior and show prior sensitivity. Use e-value products (ALL-IN) if the decision to add cultivars depends on earlier results.

### Cited Findings
- Random-effects meta-analysis should report the prediction interval for a new setting, not only the mean — Higgins, Thompson & Spiegelhalter 2009, JRSS A, doi:10.1111/j.1467-985X.2008.00552.x [Crossref 12-08, issued online 2008; content: prior knowledge]; Riley, Higgins & Deeks 2011, doi:10.1136/bmj.d549 [Crossref 12-08]
- Bayesian random-effects meta-analysis with explicit heterogeneity priors, suited to few studies — Röver 2020, bayesmeta, J Stat Softw, doi:10.18637/jss.v093.i06 [Crossref 12-08]; with very few studies, Bayesian intervals are narrower only because the prior sets the width — Friede et al. 2017, doi:10.1002/jrsm.1217 [Crossref 12-07, project report; abstract]
- Products of independent e-values remain e-values; ALL-IN meta-analysis allows accumulation where continuation depends on past results — Vovk & Wang 2021, doi:10.1214/20-AOS2020; ter Schure & Grünwald 2022, doi:10.12688/f1000research.74223.1 [both Crossref 12-08]
- Multilevel modelling of the whole set of comparisons is the recommended response to forking paths — [Gelman 2024 blog](https://statmodeling.stat.columbia.edu/2024/06/24/forking-paths-and-workflow-in-statistical-practice-and-communication/)
- Postharvest precedent for structured between-group variation: batch biological age varied by grower but not by season in truss tomatoes — Schouten et al. 2007, doi:10.1016/j.postharvbio.2007.03.011 [Crossref 12-08; content: WUR abstract]; three cultivars modelled with shared kinetics and random biological age — Hertog et al. 2004, doi:10.1016/j.postharvbio.2004.05.014 [Crossref 12-08; content: search summary]
- NLME tools for the hierarchical ODE — saemix (Comets et al. 2017, doi:10.18637/jss.v080.i03 [Crossref 12-08]); nlmixr (Fidler et al. 2019, doi:10.1002/psp4.12445 [Crossref 12-07, project report]); Stan (Carpenter et al. 2017, doi:10.18637/jss.v076.i01 [Crossref 12-07, project report])

### Inferences
- **Do:**
  1. Write `docs/cross_cultivar_pooling_protocol_FROZEN_<date>.md` before any cultivar test is scored. It should contain: the unit (per-lab difference d_jk, lab j in cultivar k), the model d_jk ~ N(mu + u_k, tau_lab^2 + se_jk^2), u_k ~ N(0, tau_cult^2), half-normal priors at stated scales with 0.5x/1x/2x sensitivity, the primary estimand (mu and the predictive distribution for a new cultivar's lab), and an exact sign-flip over all labs as a check.
  2. Keep AC test A (and test B) in the pool only as pre-declared, labelled components (AC test A used different model versions and a weaker comparator).
  3. Report each cultivar's own claim first and unchanged, and the cross-cultivar claim in its own box with its own evidence grade.
  4. A hierarchical ODE (cultivar random effects on log theta and log kclim(25 C); f0 and lab scale per batch) is a *descriptive* follow-up showing which kinetic terms differ by cultivar, not a re-score.
- **Acceptance check:** the pooling protocol hash predates the first cultivar scoring commit. The pooled result is labelled with the number of cultivars and labs. Prior sensitivity is shown for tau_cult.
- **AC lesson:** AC had no pooling rule between test A and test B until the 12-08 draft, and the composite it allows mixes model versions and comparators. A pooling rule written first is the difference between a meta-analysis and a forking path.

### Gaps
- With 3 cultivars (AC plus two), tau_cult cannot be estimated from data in any useful way; the cross-cultivar predictive interval will be prior-dominated (Friede et al. 2017).
- No published postharvest study pooling mechanistic-model validation across cultivars with a pre-registered hierarchical analysis was found.
