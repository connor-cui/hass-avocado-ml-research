# Data standards, own experiment and publication routes for a research-grade Ailsa Craig ethylene modelling study

Scope note (7 Dec 2026): web search and page fetches only. Nothing was downloaded, installed, requested or sent; no one was contacted. This builds on `research_notes/Ailsa Craig gaps after test A/own_experiment_and_temperature.md` (instrument specs, closed-jar formula, Felix F-950 limits, TGRC/GRIN seed routes, Q10 evidence) and `new_data_sources.md` (repository and author-contact search), and on the digitisation notes in `research_notes/Hass ML new method combinations/enablers.md` (Burda 2017, Drevon 2017, metaDigitise). Those findings are not repeated except where a new detail is added. Several primary pages refused automated fetch (ScienceDirect guide for authors HTTP 403; PCI RR full policies HTTP 444; Saltveit "Measuring respiration" PDF HTTP 404); where a fact came only from a search-result summary, it is marked "(search summary)". DOIs marked "verified" were checked against Crossref or a publisher/PubMed record in this or the earlier sessions.

## Q1. Digitisation: accuracy, inter-rater reliability, best practice and reporting

### Takeaway
Three validation studies agree that plot digitisers are highly reliable between coders, but accuracy against true values depends on the figure (Burda: 0.2-30% error for a continuous outcome). Research-grade practice is double, independent digitisation with stored axis calibrations, a reported agreement statistic, a per-figure resolution tolerance, and a sensitivity analysis showing that conclusions do not depend on digitisation error.

### Cited Findings
- **Aydin & Yassikaya (2022), Perspectives on Behavior Science 45(1):239-257, DOI 10.1007/s40614-021-00284-0 (verified on Crossref; first online 31 Mar 2021; an OSF preprint, DOI 10.31219/osf.io/sa4pq, dated 27 Aug 2020).** The tool tested was *PlotDigitizer*, not WebPlotDigitizer, so the brief's attribution needs correcting. They digitised 6,846 data points on three computers running different operating systems: 15 hypothetical graphs (20 series) and 186 published graphs (242 series) from 29 articles. Validity was tested by recomputing 23 published effect sizes from the digitised values. Reliability used intercoder and intracoder Pearson correlations. The authors call the agreement "nearly perfect" (search summary of the abstract; the coefficients were not seen) — [Crossref record](https://api.crossref.org/works?query.bibliographic=Validity+and+Reliability+Analysis+of+the+PlotDigitizer+Software+Program+for+Data+Extraction+from+Single-Case+Graphs&rows=2); [Ankara Univ. AVESIS record](https://avesis.ankara.edu.tr/yayin/6850a7fb-53c9-40be-8454-36085c22774f/validity-and-reliability-analysis-of-the-plotdigitizer-software-program-for-data-extraction-from-single-case-graphs)
- **Drevon, Fursa & Malcolm (2017), Behavior Modification 41(2):323-339, DOI 10.1177/0145445516673998 (verified earlier on PubMed 27760807).** WebPlotDigitizer: two coders, 3,596 points, 168 series, 36 graphs, 18 studies; "high levels" of intercoder reliability and validity. The exact coefficients sit behind a paywall — [search summary record](https://www.bohrium.com/en/paper-details/intercoder-reliability-and-validity-of-webplotdigitizer-in-extracting-graphed-data/811126647968235521-8447); earlier verification in `Hass ethylene peak variability/assay_and_digitization.md`
- **Burda et al. (2017), Research Synthesis Methods 8(3):258-262, DOI 10.1002/jrsm.1232 (verified earlier via Europe PMC).** WebPlotDigitizer on two figures: 0.23-30.35% difference from true values for a continuous outcome, 0.22-8.92% for an event rate — recorded in `research_notes/Hass ML new method combinations/enablers.md`
- **Reproducibility tooling for meta-analysis.** Pick, Nakagawa & Noble's metaDigitise R package stores each figure's calibration so a digitisation can be re-plotted, audited and corrected. CRAN package DOI 10.32614/cran.package.metadigitise; the bioRxiv preprint (DOI 10.1101/247775) is linked by Crossref to the Methods in Ecology and Evolution article DOI 10.1111/2041-210X.13118 (DOIs verified on Crossref; the MEE article itself was not opened). Ivimey-Cook, Noble, Nakagawa, Lajeunesse & Pick give a reproducibility framework for data extraction (EcoEvoRxiv preprint DOI 10.32942/x2d30c, verified on Crossref; the published Res. Synth. Methods 14(6):911-915 version is cited in the earlier notes but its DOI was not verified here) — [Crossref query](https://api.crossref.org/works?query.bibliographic=metaDigitise+digitising+functions+for+meta-analysis+Pick+Nakagawa+Noble&rows=3)
- Drevon et al. also describe intercoder reliability of extraction as a step that is commonly overlooked — `research_notes/Hass ethylene peak variability/assay_and_digitization.md` (from the abstract, PubMed 27760807)
- Newer AI-assisted digitisers (PlotGround, LinePilot, PlotPick; 2026 arXiv preprints) are appearing, but none is a validated standard — [PlotGround arXiv 2610.06825](https://arxiv.org/pdf/2610.06825); [LinePilot arXiv 2609.19377](https://arxiv.org/pdf/2609.19377); [PlotPick arXiv 2605.06021](https://arxiv.org/pdf/2605.06021) (titles only seen)

### Inferences
- Minimum standard for the project's digitised AC series, built from the sources above: (1) two independent digitisations, ideally by two people, or by one person at least a week apart and blind to the first pass; (2) report intercoder agreement (ICC or mean absolute difference as a % of the y-range) per series; (3) store axis-calibration points and image resolution (the metaDigitise idea), so that each figure's pixel-to-unit tolerance can be reported; (4) record which values were read from markers and which from error-bar ends, and the SE/SD/n as printed; (5) rerun the key test-A/B scores with digitisation tolerance multiplied by 0, 1 and 2. The project already logs per-series tolerances (`results/dataset_audit/20261029_final/row_metadata.json`, per `enablers.md`), so items 2 and 5 are the main additions.
- All three validation studies use behavioural single-case graphs, which are simple line/marker plots. Ethylene figures with log axes, overlapping series and SE bars are harder. Cite the validation papers as evidence that the tool is reliable, not as a number for the project's own error.
- In a methods section, say "WebPlotDigitizer version X, manual point mode, axes calibrated on the outermost labelled ticks". Keep a CSV of raw pixel and calibrated values in the data deposit.

### Gaps
- I did not find a plant or food meta-analysis that explicitly reports double digitisation with an agreement statistic, so there is no field-specific precedent to cite. Reporting from ecology meta-analysis (metaDigitise authors) is the closest discipline standard.
- The coefficient values in Aydin & Yassikaya and in Drevon were not seen (abstract or summary only).

## Q2. Ethylene measurement standards and a feasible, standards-compliant own experiment

### Takeaway
A closed-jar (static) headspace assay with a short, calculated sealing time, measured on GC-FID or a laser photoacoustic detector, is the defensible standard. A calibrated handheld electrochemical analyser (Felix F-950/F-900, ICA-56) can measure the climacteric rise and peak but not the pre-climacteric baseline. Low-cost MOS sensors give relative timing only. A minimum design that gives a real independent test plus temperature information: home-grown AC fruit tagged at anthesis and harvested at breaker; two constant temperatures, 15 and 25 C, logged; at least 3 jars per temperature, each holding several fruit, plus spare fruit for colour scoring; daily measurements for about 14-21 days; and USDA colour stages scored alongside hue.

### Cited Findings
**Static vs flow-through**
- In a static system, the commodity is sealed in a container and CO2 accumulation or O2 depletion is measured over time; for climacteric fruit, the build-up of CO2 and loss of O2 "could eventually result in a modified atmosphere" that alters the rate, so the sampling interval must be limited. In a flow-through system, gas flows at a constant rate and leaks are easy to detect because flow is monitored (Saltveit, "Measuring respiration", UF course reading; search summary, PDF 404 on fetch) — [UF HOS 5085C reading](https://irrec.ifas.ufl.edu/postharvest/HOS_5085C/2024_lectures/07%20Respiration%20-%20Intro%20&%20Meas/Measuring-respiration%20(Saltveit).pdf)
- The ETD-300 methods paper describes continuous-flow, stop-and-flow and sample modes. It recommends continuous flow when the sample produces enough ethylene, says the jar may be any sealed container that does not absorb or emit hydrocarbons, and requires a CO2 scrubber (soda lime, activated carbon, caustic soda) ahead of the detector (Gwanpua et al. 2018, Plant Methods 14:105, DOI 10.1186/s13007-018-0372-x; same group as the avocado model) — [Springer](https://link.springer.com/article/10.1186/s13007-018-0372-x); [PMC6260721](https://pmc.ncbi.nlm.nih.gov/articles/PMC6260721)

**CO2 build-up in closed jars**
- CO2 effects on tomato ethylene are concentration- and stage-dependent and mixed: 80% CO2 for 24 h at breaker/turning stimulated ethylene but delayed colour; 20% CO2 at pink reduced ethylene and colour; 60% CO2 for 24 h reduced ethylene, followed by a sharp rise after treatment (Korean study; search summary) — [koreascience JAKO201719554996824](https://koreascience.kr/article/JAKO201719554996824.pdf)
- These are percent-level, multi-hour CO2 treatments. A 1-3 h jar seal keeps CO2 well below 1% (see the arithmetic in the earlier note), and the earlier UC Davis snippet puts the ripening-retarding effect at above 1% CO2 — `own_experiment_and_temperature.md` (A2)

**Handheld analysers**
- A 2016 competitor comparison chart (CID/Felix) lists the ICA 56 lower detection limit as 100 ppb and the F-950 as 0.5 ppm. The table layout is garbled and the chart says competitor specs should be checked directly, so the ICA-56 figure is **unverified**. The Felix F-900 is listed at a 0.025 ppm (25 ppb) lower detection limit with two electrochemical sensors and a 0-200 ppm range (search summary) — [CID F-950 comparison chart](https://cid-inc.com/static/media/uploads/specdocs/f950-comparisonchart.pdf); [CID F-900 brochure](https://cid-inc.com/static/media/uploads/brochures/f900_web.pdf). These are manufacturer documents and should be cited as such.

**Ripening-stage scoring (USDA)**
- The USDA tomato colour classification (7 CFR 51.1860) has six stages: Green (surface completely green); Breakers (definite break in colour on not more than 10% of the surface); Turning (more than 10% up to 30%); Pink (more than 30% up to 60% pink or red); Light red (more than 60%, with up to 90% red, per the Florida rule that mirrors it); Red (more than 90% red). A visual aid of 12 colour photographs illustrates the classes — [7 CFR 51.1860, Cornell LII](https://www.law.cornell.edu/cfr/text/7/51.1860); [USDA AMS tomato standard](https://www.ams.usda.gov/sites/default/files/media/Tomato_Standard[1].pdf); [Fla. Admin. Code 5G-3.004](https://www.law.cornell.edu/regulations/florida/Fla-Admin-Code-Ann-R-5G-3-004)
- Automated image classification into these stages agreed with manual grading in 77% of tested tomatoes in one study (search summary) — [AGRIS record](https://agris.fao.org/search/en/records/65de48cf0f3e94b9e5ccf64f)

### Inferences
- **Instrument tiering (builds on the earlier note).** Tier 1 (research grade): GC-FID or photoacoustic run by a university partner on syringe samples the student collects. Tier 2 (credible with care): a borrowed, recently calibrated Felix F-900/F-950 or ICA-56 with a certified ethylene span gas (for example 1-10 ppm in air), a zero check on an empty jar each session, and the calibration date reported. Tier 3 (not credible for rates): MQ-series or other MOS sensors, a DIY electrochemical board without span-gas calibration, or any "ripeness index". These can be reported only as relative timing, cross-checked against Tier 1 or 2 on some samples.
- **What is not credible:** ethylene in uL/kg/h from an uncalibrated MOS sensor; jars sealed for 12-24 h (the project's own screen already excludes this as X3); measuring at "room temperature" without a logger; supermarket fruit presented as Ailsa Craig; and one fruit per time point with no replicate jars.
- **Minimum design for a usable independent test** (my design, assembled from the cited standards; not a published protocol):
  - Fruit: home-grown AC; tag flowers at anthesis and harvest at Breakers (USDA definition above), the most reproducible start point. This also fixes the time origin, which X5 cares about.
  - Temperatures: 15 C and 25 C held constant (fridge or wine cooler with a thermostat controller, and an incubator or a temperature-stable room), each with a data logger. 15 C stays above the chilling range (about 10-12 C, per the earlier note), so it tests the Arrhenius terms without adding chilling injury.
  - Replication: at least 3 jars per temperature, each with about 3-5 cherry-size AC fruit (AC fruit are about 40-60 g, so roughly 150-250 g per jar; fruit size from general knowledge, unverified). Each jar is the experimental unit, matching the "three repeats, SE" convention of the project's primary source. 4-5 jars per temperature would allow one jar to be lost. Add a separate colour set (for example 6 fruit per temperature, photographed daily with a grey card) so that handling for gas measurements does not confound colour.
  - Sampling: one jar seal per day (1-2 h, using the earlier note's arithmetic to keep the reading above the detection limit and CO2 below about 0.5%), every 12 h around the peak if possible, for 14 days at 25 C and about 21 days at 15 C. Ventilate between seals. Record jar free volume, fruit mass every day, temperature, and USDA stage.
  - Information gain: two constant, logged temperatures give the first measured activation-energy information for AC in this project and a genuinely independent cluster. With 3 jars it is still one lab, so it counts as one new cluster, not several.
- **Pre-registration fit:** this design suits a Stage 1 registered report (Q5), because the predictions (peak timing and height at 15 C from the 25 C-calibrated model) can be fixed before any fruit is harvested.

### Gaps
- No tomato-specific consensus on jar size, sealing time or replicate number was found (as in the earlier note). The design above is transferred from general and banana/strawberry protocols.
- The Saltveit PDF and the current ICA-56 datasheet could not be opened, so no numeric CO2 limit or ICA accuracy is cited from primary pages.
- No published accuracy comparison of handheld electrochemical analysers against GC at tomato-level concentrations (0.1-5 ppm headspace) was found in this session.
- Fruit size and days from anthesis to breaker for AC were not verified from a primary source.

## Q3. Ailsa Craig specifics: seed, growing time, supermarket substitute

### Takeaway
Nothing new changes the earlier finding: AC seed comes via TGRC (free, under an MTA) or UK retailers, and growing it takes a full season. A supermarket cherry tomato would be a different cultivar with unknown history, so it would break the single-cultivar rule as a test of the AC model. It could only serve as a separately labelled transfer or robustness case.

### Cited Findings
- TGRC supplies accessions free under a Material Transfer Agreement for research and educational projects; GRIN lists AC as PI 286251; maturity is quoted as 55-70 days (Wikipedia) or 16-18 weeks (UK retailer) — `own_experiment_and_temperature.md` (A4), citing [TGRC form](https://tgrc.ucdavis.edu/form/seedrequest), [GRIN test record](https://npgstest.ars-grin.gov/gringlobal/accessiondetail?id=1214882), [Suttons](https://suttons.co.uk/vegetable-seeds/popular-seeds/tomato-seeds-ailsa-craig_MH-1400)
- The project memory records a single-cultivar strategy (focus on one wild-type cultivar, with at least 3 non-duplicate ethylene datasets) — `MEMORY.md` index, "Single-cultivar data strategy"

### Inferences
- Timeline from December 2026: sow indoors under grow lights in January-February 2027; fruit around May-June 2027 (16-18 weeks). An outdoor season would give fruit around July-September 2027. Either way, a one-off experiment is feasible within 2027, with time to pre-register (Q5) while plants grow.
- Supermarket fruit adds unknown cultivar, harvest stage, possible chilling in the cold chain and possible prior ethylene treatment. If used, it should be pre-labelled as "different cultivar, protocol pilot", which is a good use: a dry run of the jar and sensor protocol before the AC fruit ripen.
- A TGRC request needs an adult (teacher or parent) to sign the MTA. That is an action for the user, and nothing was requested here.

### Gaps
- Whether the US APHIS seed-import rules cover small packets of UK AC seed was not checked.
- No primary data on AC days from anthesis to breaker were found.

## Q4. Open repositories with raw tomato ethylene time series (new since 2023)

### Takeaway
No new open deposit of a postharvest AC (or comparable WT) ethylene time series was found. The known Dryad SlGT31 file (B, B+4, B+7) remains the only AC numeric ethylene deposit. A figshare item (UV-C + 1-MCP tomatoes) and a 2018 Mendeley cherry-tomato record are leads only, and neither is AC.

### Cited Findings
- Dryad "Trihelix transcription factor SlGT31 regulates fruit ripening mediated by ethylene in tomato", DOI 10.5061/dryad.vdncjsz18 (Ethylene_content.xls; already known, 3 stages) — [Dryad](https://datadryad.org/dataset/doi:10.5061/dryad.vdncjsz18); a Zenodo record of the same date (Sept 2023) appears to be the same deposit — [Zenodo 8377563](https://zenodo.org/records/8377563)
- figshare: "Postharvest UV-C treatment combined with 1-MCP followed by storage in continuous low-level ethylene atmosphere improves the quality of tomatoes" (a journal-contribution record; storage at 20 C in 0.1 uL/L ethylene, so it is ethylene-active, X2, and the cultivar is unknown) — [figshare 28969031](https://figshare.com/articles/journal_contribution/Postharvest_UV-C_treatment_combined_with_1-methylcyclopropene_1-MCP_followed_by_storage_in_continuous_low-level_ethylene_atmosphere_improves_the_quality_of_tomatoes/28969031)
- Mendeley Data: a 2018 dataset on 1-MCP and yeast effects on cherry tomato ethylene (cultivar not seen) — [Mendeley k87vpskjkn](https://data.mendeley.com/datasets/k87vpskjkn)
- A 2024 drop-impact study measured ethylene and respiration on days 1, 4 and 7 only (green and red stages), with no data deposit seen — [PMC11352672](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11352672/)

### Inferences
- The project's own deposit (digitised series plus calibrations plus, later, own-measured jars) would itself be a new open resource. That suits a Data in Brief article (Q5).
- Sol Genomics/TomExpress were not re-checked. Earlier notes judged them expression-focused and not a source of gas rates.

### Gaps
- Direct site searches in Zenodo, Dryad and figshare with year filters were not run (search engine only), so there may be small deposits that the engine does not index.

## Q5. Publication routes, requirements, AI and authorship rules, and independent review

### Takeaway
Realistic ladder: (1) public GitHub plus a Zenodo DOI for code and data; (2) bioRxiv preprint (free, screened only for being biology with data); (3) a peer-reviewed student venue (Journal of Emerging Investigators: adult submitter, mentor as last author, hypothesis-driven); (4) if a university mentor joins, a mainstream route: in silico Plants (requires validation on an independent dataset and open data), PLOS ONE (soundness and replication, negative results accepted), or a Data in Brief data article. JOSS does not fit, because it excludes notebooks and single-analysis tools. PCI Registered Reports is the strongest independent-review option for a planned own experiment. Every major publisher now allows AI help with disclosure and bans AI authorship. Elsevier (policy updated June 2026) wants AI use in code and analysis described in Methods, and PLOS requires disclosure for code and analysis scripts.

### Cited Findings
**Journal of Emerging Investigators (JEI)**
- Open to middle- and high-school students "aged 13 or older"; first submission must come before the student enrols at university; university labs are not required — [JEI author eligibility](https://emerginginvestigators.org/submissions/author-eligibility)
- At least two authors; a senior mentor must be last author (a teacher, professor, postdoc or senior graduate student; a parent if the research was done at home; undergraduates cannot be senior author). An adult must submit on the student's behalf, even if the student is 18 or older. Students may never be sole authors. "Unaffiliated" is not a valid affiliation — [JEI author eligibility](https://emerginginvestigators.org/submissions/author-eligibility)
- Template required; title of 110 characters or fewer; abstract under 250 words that includes "the main hypothesis"; the introduction must state a clear purpose or hypothesis; controls and statistics are discussed; code goes in an appendix or on GitHub (no Google Drive links) — [JEI manuscript content](https://emerginginvestigators.org/submissions/manuscript-content)
- Fee: $45 per submission, with a waiver available; pre-review decision in at least 2-3 weeks (search summary of the JEI submission pages) — [JEI submit page](https://emerginginvestigators.org/submissions/pay-and-submit/submit); [JEI checklist](https://emerginginvestigators.org/submissions/checklist)
- No JEI-specific AI policy was found in the pages read or in a targeted search — [search, no JEI result](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9894504/) (the result was a different journal's policy)
- The separate Journal of Young Investigators (JYI) requires a mentor with a doctorate or a faculty-equivalent post (search summary) — [JYI manuscript requirements](https://www.jyi.org/submit/manuscript-requirements)

**in silico Plants (OUP)**
- Scope: all plant modelling; "Submissions must demonstrate novelty, a marked improvement on existing tools." Original Articles and Technical Advances: "Computational models should be validated either experimentally or through a dataset independent of the training set." Methods for Plant Modeling articles need equations, assumptions, use cases and step-by-step instructions, with validation optional, and an executable model available at review — [isP general instructions](https://academic.oup.com/insilicoplants/pages/General_Instructions)
- "All data needed to reproduce the analyses and conclusions should be permanently stored in an open-access data repository" (OSF, Dryad, figshare as examples). Fully open access with a charge after acceptance; the amount was unclear on the fetched page; Commentaries (1,500 words) are free — [isP general instructions](https://academic.oup.com/insilicoplants/pages/General_Instructions)

**PLOS ONE**
- Will "consider negative and null results" and lists studies reporting negative results as an accepted type; replications need "a sound scientific rationale"; experiments must use "appropriate controls and replication"; authors must deposit data per community standards. It does not accept "any other type of secondary literature"; whether a model study built entirely on digitised published data counts as secondary was not stated — [PLOS ONE criteria](https://journals.plos.org/plosone/s/criteria-for-publication)
- PLOS AI policy: AI may support writing or revision; any AI use to generate or revise content or to support the research must be disclosed (tool, how used, how checked), in Methods, Acknowledgements or figure legends; disclosure is required for code and analysis scripts; spelling/grammar use is exempt; "AI tools cannot be listed as authors" — [PLOS ethical publishing practice](https://journals.plos.org/plosone/s/ethical-publishing-practice)

**Elsevier (Postharvest Biology and Technology, Data in Brief)**
- Generative AI policy "updated June 2026": limited, supportive use with full human oversight; declaration before the references ("During the preparation of this work the author(s) used [TOOL] in order to [REASON]..."); AI cannot be an author; AI may not create or alter primary research images; data visualisations allowed only if reproducibly derived from data and disclosed in Methods; AI use in research design or methods (coding, analysis) is outside the writing policy but must be described in detail in Methods, with AI-assisted code meeting normal reproducibility standards — [Elsevier generative AI policies](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals)
- Data in Brief: mandatory official template (January 2026 version), data must be public in a repository named in the article, specialist repository preferred (Mendeley Data as a generalist fallback), no interpretation or conclusions, no data already published as supplementary material, mandatory ethics, competing-interest and CRediT statements, and "data"/"dataset" in the title (template copies and Elsevier quick guides; official guide not opened) — [Elsevier quick guide](https://researcheracademy.elsevier.com/uploads/2024-07/Quick_guide_Data_in_brief.pdf); [DIB at a glance](https://www.elsevier.com/__data/promis_misc/Data%20in%20Brief%20Article%20at%20a%20Glance%20illustration.pdf); [Jan 2026 template copy](https://pandoradata.earth/dataset/2df0730c-61b0-41f9-96dd-8a24454189fd/resource/3c2b5cbf-76e5-424d-b7ac-e98825b1d3b1/download/data-in-brief-article-template-january-2026.docx)
- The Postharvest Biology and Technology guide for authors (short-communication limits, data policy) could not be retrieved (HTTP 403); only a 1995 notice listing "short communications" as an article type was found — [FAO-hosted 1995 notice](https://www.fao.org/4/x5428e/x5428e08.htm)

**Springer Nature**
- Editorial policy principles: "human accountability cannot be transferred to AI systems"; AI "may support but not replace scholarly judgement"; transparency about AI use; contribution statements required; supports the TOP guidelines. The detailed AI manuscript rules are on a linked page that was not read — [Springer Nature editorial policies](https://www.springernature.com/gp/policies/editorial-policies)

**JOSS**
- Software must be OSI open source, in a public, cloneable repository with an open issue tracker; "pre-trained machine learning models and notebooks are not in-scope"; one-off single-analysis tools and minor utilities are out; the paper "must not focus on new research results"; generative AI is permitted, but an AI usage disclosure (tools, versions, nature of help, human review) is mandatory, and incomplete disclosure "may be considered an ethical breach". No age rules — [JOSS submitting](https://joss.readthedocs.io/en/latest/submitting.html)

**bioRxiv**
- Two-stage screening: staff check completeness, scope, plagiarism and identifying images; volunteer PI "Affiliates" ask "Does the manuscript present biological research?" and whether posting could cause harm. Narrative reviews, commentaries and step-by-step protocols are rejected; tools must contain data; about 5% of submissions are declined — [bioRxiv screening procedures (2022)](https://connect.biorxiv.org/news/2022/06/13/screening_procedures)
- No institutional affiliation requirement and no fee, per a secondary guide that looks unreliable (unverified) — [CASRAI page](https://casrai.org/news/biorxiv-submission-guidelines)

**PCI Registered Reports**
- Stage 1 submission of questions, hypotheses, methods and analysis plan (with optional pilot data), reviewed by at least two experts under a "Recommender"; a positive Stage 1 recommendation is in-principle acceptance; Stage 2 reviews the finished study; all reviews and decisions are published with a DOI; free of charge; authors can then publish in "PCI RR-friendly" journals without further review; simultaneous journal submission is not allowed; a one-page "snapshot" scheduled-review track exists (search summary of PCI RR pages; the full-policy page refused fetch) — [PCI RR about](https://rr.peercommunityin.org/about); [How does it work](https://rr.peercommunityin.org/help); [journal adopter FAQ](https://rr.peercommunityin.org/about/journal_adopter_faq)

### Inferences
- **Fit by route:**
  - JEI fits best now. It is hypothesis-framed, and the AC test-A result ("transferred structure is/is not falsified on independent clusters") can be stated as a hypothesis. It needs a named adult senior author with a real affiliation (the school) and an adult submitter. These are steps for the user; nothing was sent.
  - bioRxiv is a credible, free, DOI-bearing record, and it accepts modelling papers that use data. Biorxiv comments, plus direct requests for feedback, are the cheapest external review.
  - in silico Plants explicitly asks for validation on an independent dataset, which is exactly where the project is weak (2 effective test clusters). An own-experiment cluster at a second temperature would directly meet that requirement. Its Commentary format (free, 1,500 words) is a low-cost entry.
  - PLOS ONE's openness to negative results fits an honest "partial transfer failure" paper, but the APC and the "secondary literature" exclusion make it a mentor-led option, not a student-solo one.
  - Data in Brief fits the curated digitised-series dataset (calibrations, double-digitisation agreement, provenance), but it must not interpret, and the data must not already appear as supplementary material elsewhere.
  - JOSS does not fit, because the model lives in notebooks and serves a single analysis.
- **External review short of publication, ranked by credibility:** (1) PCI RR Stage 1 review of the own-experiment protocol (published reviews with a DOI, free, and accepted by partner journals); (2) a bioRxiv preprint plus invited reviews or comments; (3) a named postharvest or modelling academic reading the manuscript as JEI senior author or acknowledged reviewer; (4) JEI peer review itself; (5) a school-teacher mentor. Using AI reviewers, as the project does now, is not external expert review, and every policy above treats AI as non-accountable.
- **AI disclosure for this project:** under Elsevier, PLOS and JOSS rules, the extensive AI-written code and analysis (commits are tagged "AI-written, Claude") must be described specifically in Methods (which tool, which parts, how outputs were verified), not only in a writing-assistance statement. The repo's commit tags and audit ledgers are good evidence to cite. AI cannot be an author anywhere.
- **Minors:** JEI is built for minors (adult submitter, mentor last). PLOS, Elsevier and Springer pages read here say nothing about minors. In practice, copyright and licence agreements may need a guardian signature (inference; not verified).

### Gaps
- Current APCs (in silico Plants, PLOS ONE, Data in Brief) were not confirmed from live fee pages.
- PeerJ's student-author, negative-result and AI policies were not checked in this session.
- The Postharvest Biology and Technology short-communication word limit and research-data option were not retrievable.
- Publisher rules on minors signing licence or copyright agreements were not found.
- The list of PCI RR-friendly journals in plant or food science, and whether any accepts a non-psychology modelling RR, was not checked; PCI RR's scope beyond its psychology-heavy origins needs confirming on the live page.
- JEI's AI policy and its stance on secondary-data or modelling-only studies were not found on the pages read.
