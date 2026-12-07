# Reporting and credibility standards: what "research grade" means for a small mechanistic-model transfer and external-validation study

Research notes (AI-written, Claude research subagent, 2026-12-07). The subagent could not save files, so the coordinator saved its returned text here unchanged in content.

Verification legend:
- [DOI-verified]: the DOI resolved on the Crossref API on 7 Dec 2026 and the title, journal and year matched.
- [text-checked]: the abstract or publisher page was also read in this session.
- [content from prior knowledge]: the DOI is verified, but the specific content claim was not re-read in this session. Spot-check it.
- [UNVERIFIED]: could not be verified.

Notes on the citations:
- Base paper: Gwanpua, Qian & East 2018, Postharvest Biol Technol 136:12-22, DOI 10.1016/j.postharvbio.2017.10.002. The subagent took this DOI from library catalogue records and did not check it on Crossref; the existing-methods subagent did check it on Crossref and it matches. A guessed DOI, 10.1016/j.postharvbio.2018.04.012, belongs to an unrelated pear paper, so do not use it.
- Erdemir et al. 2020 is in the Journal of Translational Medicine, not Annals of Biomedical Engineering.
- 10.1016/j.tifs.2007.03.009 is not the Hertog 2007 paper; it resolves to a Duizer 2007 paper.

## Q1. Which standards apply, and which of their items matter here?

### Takeaway
No standard was written for transferring a mechanistic model from digitised literature data in postharvest science. A referee will borrow from three groups of standards:
- **(a) External validation of prediction models:** TRIPOD+AI 2024, TRIPOD-Cluster 2023 and PROBAST+AI 2025. REFORMS applies only to the machine-learning (ML) or baseline parts.
- **(b) Credibility of mechanistic models:** ASME V&V 40-2018, NASA-STD-7009B 2024, the FDA 2023 guidance and Erdemir 2020's Ten Rules. All of these are built around a written context of use. For reproducing ODE models: MIASE, SBML/SED-ML and the Tiwari 2021 scorecard.
- **(c) Pre-registration of secondary data:** Weston 2019, Van den Akker 2021 and Willroth & Atherton 2024.

Likely gaps a referee would flag:
- a formal context-of-use statement
- uncertainty bounds on the predictions
- evidence that the code and solver were verified
- a measured digitisation error
- reporting that accounts for clustering (per cluster)

### Cited findings

**(a) External validation of prediction models**
- **TRIPOD+AI** (Collins et al., BMJ 2024;385:e078378) [DOI-verified, text-checked; https://www.bmj.com/content/385/bmj-2023-078378]:
  - 27 items expanded to 52 sub-items, plus a 13-item checklist for abstracts.
  - It supersedes TRIPOD 2015 (BMJ 350:g7594, DOI 10.1136/bmj.g7594), which "should no longer be used".
  - Items marked E apply to evaluation (validation) studies.
  - Evaluation data "should be distinct from the data used to train the model".
  - Core measures are discrimination and calibration, with calibration "best assessed graphically". Performance should also be checked in key subgroups.
  - Item 18a-f covers open science: funding, conflicts of interest, protocol, registration, data sharing and code sharing.
  - It is a reporting guideline, not a quality tool. It points to PROBAST/PROBAST+AI for risk of bias and to TRIPOD-Cluster for clustered data.
- **TRIPOD-Cluster:** Debray et al., BMJ 2023;380:e071018 (DOI 10.1136/bmj-2022-071018). The explanation and elaboration paper is e071058 (DOI 10.1136/bmj-2022-071058). [DOI-verified]
  - Its key items are describing the clusters, handling clustering, and reporting heterogeneity between clusters (per-cluster estimates, prediction intervals). [content from prior knowledge]
  - The project's labs are clusters, and leave-one-lab-out is internal-external cross-validation.
- **PROBAST+AI:** Moons et al., BMJ 2025;388:e082505 (DOI 10.1136/bmj-2024-082505). It updates PROBAST (Wolff, Ann Intern Med 2019;170:51-58, DOI 10.7326/M18-1376). [DOI-verified]
  - Its domains are participants/data, predictors, outcome and analysis, plus applicability. [content from prior knowledge]
  - Concerns that apply here: too few units for evaluation, assumed values for a missing predictor (the unreported temperatures), and no calibration assessment.
- **Sample size for external validation:** Riley et al., BMJ 2024;384:e074821 (DOI 10.1136/bmj-2023-074821) and Collins et al., part 1, BMJ 2024;384:e074819. [DOI-verified]
  - Sample sizes are set by the precision needed, typically hundreds of observations or events. [content from prior knowledge]
- **Internal-external validation:** Steyerberg & Harrell, J Clin Epidemiol 2016;69:245-247 (DOI 10.1016/j.jclinepi.2015.04.005) endorse it. [DOI-verified]
- **Relatedness of test data to development data:** Debray et al., J Clin Epidemiol 2015;68:279-289 (DOI 10.1016/j.jclinepi.2014.06.018) frame it as telling reproducibility apart from transportability. [DOI-verified; content from prior knowledge]
- **Calibration hierarchy:** Van Calster et al., J Clin Epidemiol 2016;74:167-176 (DOI 10.1016/j.jclinepi.2015.12.005). [DOI-verified]
- **REFORMS:** Kapoor et al., Sci Adv 2024;10:eadk3452. [DOI-verified, text-checked; https://europepmc.org/article/PMC/PMC11092361]
  - 32 questions with paired guidelines, agreed by consensus of 19 researchers.
  - It targets "failures of validity, reproducibility, and generalizability" and is meant for use by referees and journals.

**(b) Credibility of mechanistic models**
- **ASME V&V 40-2018** remains in effect ("placed on stabilized maintenance"). [text-checked; https://www.asme.org/codes-standards/find-codes-standards/assessing-credibility-of-computational-modeling-through-verification-and-validation-application-to-medical-devices; standards have no DOI]
  - Credibility should be "commensurate with the degree to which the computational model is relied on as evidence" and with "the consequences of that decision being incorrect".
  - It is not a step-by-step method. It was written for medical devices "but may apply to other disciplines".
  - Its workflow is question of interest, then context of use, then model risk (model influence x decision consequence), then credibility goals for code verification, calculation verification, validation and applicability. [content from prior knowledge]
- **FDA guidance**, "Assessing the Credibility of Computational Modeling and Simulation in Medical Device Submissions": final, November 2023. It is a "risk-informed framework" for physics-based, mechanistic or other first-principles models. [text-checked; https://www.fda.gov/regulatory-information/search-fda-guidance-documents/assessing-credibility-computational-modeling-and-simulation-medical-device-submissions]
- **NASA-STD-7009B** was approved 5 Mar 2024 and supersedes 7009A with Change 1.
  - The companion handbook NASA-HDBK-7009B (2025) covers application to AI models.
  - Its Credibility Assessment Scale factors include input pedigree, results uncertainty, results robustness, use history, management and people qualifications.
  - Sources (search snippets only, PDFs not opened): https://standards.nasa.gov/sites/default/files/standards/NASA/B/1/NASA-STD-7009B-Final-3-5-2024.pdf and https://ntrs.nasa.gov/api/citations/20090007603/downloads/20090007603.pdf. The factor list comes from the older CAS paper.
- **Erdemir et al. 2020**, J Transl Med 18:369 (DOI 10.1186/s12967-020-02540-4), from the Committee on Credible Practice of Modeling and Simulation in Healthcare. [DOI-verified, text-checked; https://pmc.ncbi.nlm.nih.gov/articles/PMC7526418/]
  - The Ten Rules:
    1. Define context clearly.
    2. Use contextually appropriate data.
    3. Evaluate within context.
    4. List limitations explicitly.
    5. Use version control.
    6. Document appropriately.
    7. Disseminate broadly.
    8. Get independent reviews.
    9. Test competing implementations.
    10. Conform to standards.
  - Context of use = domain of use + use capacity + strength of influence.
  - The names of the conformance-rubric levels were not confirmed.
- **MIASE:** Waltemath et al., PLoS Comput Biol 2011;7:e1001122 (DOI 10.1371/journal.pcbi.1001122). [DOI-verified]
  - Minimum information to reproduce a simulation: the model, its modifications, the algorithm and tolerances, and post-processing. [content from prior knowledge]
- **MIRIAM:** DOI 10.1038/nbt1156. **SED-ML L1V4:** Smith et al. 2021, DOI 10.1515/jib-2021-0021. [both DOI-verified]
- **Tiwari et al.**, Mol Syst Biol 2021;17:e9982 (DOI 10.15252/msb.20209982), propose "a scorecard for improving reproducibility". [text-checked abstract]
  - The figure of about half of 455 models not being reproducible is [content from prior knowledge].
- **Identifiability:** Raue et al. 2009, profile likelihood, DOI 10.1093/bioinformatics/btp358. Gábor & Banga 2015, ODE parameter estimation, DOI 10.1186/s12918-015-0219-2. [both DOI-verified]

**(c) Pre-registration of secondary data**
- **Weston et al. 2019**, AMPPS 2:214-227 (DOI 10.1177/2515245919848684). Disclose prior exposure to and knowledge of the data. [DOI-verified; content from prior knowledge]
- **Van den Akker et al. 2021**, Meta-Psychology 5 (DOI 10.15626/MP.2020.2625). A template that records each author's prior knowledge, the data source, variables, exclusions and inference criteria. [DOI-verified; content from prior knowledge]
- **Willroth & Atherton 2024**, AMPPS 7(1) (DOI 10.1177/25152459231213802). A deviations table recording the plan, the deviation, the reason, when it happened and its impact. [DOI-verified; content from prior knowledge]

### Inferences
- The unreported temperatures fall under PROBAST's predictor domain. A referee will want results across 19-25 C, not a single assumed value.

### Gaps
- The full PROBAST+AI and TRIPOD-Cluster item lists were not re-read.
- The FDA and V&V 40 credibility-factor tables are not public.
- No postharvest-specific credibility standard was found.

## Q2. What do postharvest and environmental-modelling methodologists say makes a fruit-quality model credible?

### Takeaway
The explicit guidance comes from environmental and ecological modelling, not from postharvest science. Postharvest methodologists stress mechanism-based structure, variation between fruit and batches, and validation on independent data. No postharvest checklist was found.

### Cited findings
- **Jakeman, Letcher & Norton 2006**, "Ten iterative steps…", EMS 21:602-614 (DOI 10.1016/j.envsoft.2006.01.004). [DOI-verified]
  - The steps run from purpose and context, through performance criteria, identification, verification and uncertainty quantification, to evaluation. [content from prior knowledge]
- **Bennett et al. 2013**, "Characterising performance of environmental models", EMS 40:1-20 (DOI 10.1016/j.envsoft.2012.09.011). [DOI-verified]
  - Use several complementary metrics plus visual checks. [content from prior knowledge]
- **Saltelli et al. 2019**, "Why so many published sensitivity analyses are false", EMS 114:29-39 (DOI 10.1016/j.envsoft.2019.01.012). [DOI-verified]
  - One-at-a-time analysis is not valid for non-linear models; global analysis is needed. [content from prior knowledge]
- **Pianosi et al. 2016**, a sensitivity-analysis workflow, EMS 79:214-232 (DOI 10.1016/j.envsoft.2016.02.008). [DOI-verified]
- **Saltelli et al. 2020**, "Five ways to ensure that models serve society", Nature 582:482-484 (DOI 10.1038/d41586-020-01812-9). [DOI-verified]
- **Grimm et al. 2014**, TRACE, Ecol Model 280:129-139 (DOI 10.1016/j.ecolmodel.2014.01.018). [DOI-verified]
- **Augusiak et al. 2014**, "evaludation", Ecol Model 280:117-128 (DOI 10.1016/j.ecolmodel.2013.11.009). [DOI-verified]
  - Its six elements: data evaluation, conceptual-model evaluation, implementation verification, output verification, model analysis, and corroboration with independent data. [content from prior knowledge]
- **Grimm et al. 2020**, ODD second update, JASSS 23(2):7 (DOI 10.18564/jasss.4259). [DOI-verified]
  - The title covers "Agent-Based and Other Simulation Models". TRACE is more relevant for a 2-state ODE.
- **Hertog et al. 2011**, "Where systems biology meets postharvest", PBT 62:223-237 (DOI 10.1016/j.postharvbio.2011.05.007). [DOI-verified; content not read, 403]
- **Hertog's group on biological variance:** large biological variance is a defining feature of postharvest data. [snippet: https://ishs.org/ishs-article/712_13/]
  - Repeated non-destructive measurements separate variance between fruit from the time effect. [snippet: https://lirias.kuleuven.be/retrieve/302983; DOI UNVERIFIED]
- **Tijskens 2004 thesis**, "Discovering the Future: Modelling Quality Matters": models are oriented to the processes in the produce and based on theory more than data. [snippet: https://edepot.wur.nl/121554]

### Inferences
A postharvest referee would likely ask for:
- global sensitivity analysis, including the assumed temperature
- profile-likelihood identifiability, since only ethylene is observed
- bias as well as curve shape
- handling of variance between series, labs and batches
- TRACE-style documentation linking each claim to its evidence

### Gaps
- No Hertog, Tijskens, Schouten or Nicolaï methodology text could be opened (403).
- Schouten was not found in searches.

## Q3. What separates confirmatory from exploratory evidence, and can test A count?

### Takeaway
"Confirmatory" is defined by procedure: everything is fixed before the outcome is seen, and the data are analysed only as planned. It is not defined by sample size. A test also needs a sound derivation chain and must be able to fail.

Test A is procedurally pre-registered. With 2 clusters, though, it cannot support a claim that the model generalises.

### Cited findings
- **Wagenmakers et al. 2012**, "An agenda for purely confirmatory research", Perspect Psychol Sci 7:632-638 (DOI 10.1177/1745691612463078). [DOI-verified; content from prior knowledge]
- **Nosek et al. 2018**, "The preregistration revolution", PNAS 115:2600-2606 (DOI 10.1073/pnas.1708274114). [DOI-verified]
  - Prediction versus postdiction. Pre-registration with existing data is possible if the outcome data are unobserved, and prior knowledge must be disclosed. [content from prior knowledge]
- **Scheel et al. 2021**, Perspect Psychol Sci 16:744-755 (DOI 10.1177/1745691620966795). [DOI-verified, text-checked; https://europepmc.org/article/PMC/PMC8273364]
  - Testing before establishing a sound "derivation chain" is "counterproductive".
  - First form concepts, build valid measures, and identify "boundary conditions and auxiliary assumptions".
- **Lakens 2018**, equivalence testing, DOI 10.1177/2515245918770963. **ASA p-value statement**, Wasserstein & Lazar 2016, DOI 10.1080/00031305.2016.1154108. **Munafò et al. 2017**, DOI 10.1038/s41562-016-0021. [all DOI-verified]

### Inferences
- **Arithmetic (the subagent's own):** if the model had no real advantage, each cluster would favour it with probability 0.5. Both clusters favouring it has probability 0.5 × 0.5 = 0.25. So the best possible one-sided p is 0.25, and significance is impossible with 2 clusters.
- **Proposed grades** (a synthesis, not a published scale):
  - **Exploratory:** choices made after seeing the outcomes. This covers development, leave-one-lab-out and the post hoc decompositions.
  - **Hypothesis-generating with a pre-registered first test:** this is test A. The protocol was frozen and hashed, run once and deviations logged, but there are too few independent units to estimate uncertainty or heterogeneity.
    - Allowed claim: "ranked first on cold-start shape in 2/2 clusters in a pre-registered once-only test".
    - Not allowed: "generalises" or "significantly better".
  - **Confirmatory:** adds five things.
    1. A smallest effect of interest and decision rule set in advance.
    2. Enough clusters for a set precision or power.
    3. An estimate of heterogeneity between clusters.
    4. Disclosed or absent prior exposure to the outcome data.
    5. Auxiliary assumptions checked first: temperature, digitisation and the transferred avocado parameters.
- "Confirmatory of direction only" is defensible only as "directionally consistent in 2/2 clusters (not a statistical confirmation)". The mixed warm-start results must get equal prominence.
- If anyone saw the test-A source figures before the protocol was frozen, this must be disclosed, and it weakens the label.

### Gaps
- No published threshold was found for how many clusters make an external validation confirmatory.

## Q4. Reproducibility and open-data items

### Takeaway
Standard expectations:
- FAIR data, and FAIR4RS for software
- code archived with a DOI and a licence
- a pinned environment
- MIASE-level detail on the simulation set-up
- for digitised data: release of the values, their source figures and the tool used, plus a measured digitisation error

### Cited findings
- **FAIR:** Wilkinson et al., Sci Data 2016;3:160018 (DOI 10.1038/sdata.2016.18). [DOI-verified]
- **FAIR4RS:** Barker et al., Sci Data 2022;9:622 (DOI 10.1038/s41597-022-01710-x). [DOI-verified]
- **Sandve et al. 2013**, "Ten simple rules for reproducible computational research", PLoS Comput Biol 9:e1003285 (DOI 10.1371/journal.pcbi.1003285). [DOI-verified; content from prior knowledge]
- **PLOS Computational Biology code policy** [text-checked; https://journals.plos.org/ploscompbiol/s/code-availability]:
  - Use DOI-issuing archives (Zenodo, CodeOcean, Software Heritage), with versioning.
  - Cite the code as software.
  - Give a clear licence; Creative Commons is not recommended for software.
  - State versions and dependencies.
- **Drevon et al. 2017**, WebPlotDigitizer reliability, Behav Modif 41:323-339 (DOI 10.1177/0145445516673998). [DOI-verified]
  - Very high agreement between coders. [content from prior knowledge]

### Inferences
Digitised-data items a referee would expect:
- a table of every digitised point, with source DOI, figure and units
- the tool and its version
- the axis calibration points
- a repeat-digitisation error, plus a jitter re-run to show results are robust to it
- all assumed metadata (temperature, units), with sensitivity over the assumed range

Labelling AI-written code is good practice but is not yet a codified item in any standard checked.

## Q5. Journal requirements

### Cited findings
- **in silico Plants** [text-checked, page truncated; https://academic.oup.com/insilicoplants/pages/General_Instructions]:
  - Data must be "permanently stored in an open-access data repository".
  - For Original Articles: "Computational models should be validated either experimentally or through a dataset independent of the training set".
  - Methods for Plant Modelling papers need an executable model with documentation; source code is "preferable, but not mandated".
- **PLOS Computational Biology:** since 30 March 2021, code related to the results must be public, licensed and available at submission. Exemptions are allowed only for legal or ethical reasons, with access through a named third party. [text-checked]
- **Journal of Experimental Botany** [text-checked; https://academic.oup.com/jxb/pages/editorial-policies]:
  - Supports the Joint Data Archiving Policy and "encourages" deposit of data (Figshare, Zenodo or Dryad).
  - The data availability statement must give the archive and DOI.
  - No specific rule on model code or validation was found.
- **Postharvest Biology and Technology:** "Deposit recommended", per a secondhand CIRAD profile from 2022 (https://ou-publier.cirad.fr/en/api/notice-revue/docx?nids=3930). The Elsevier guide returned 403.
- **Food Research International:** not checked.

### Inferences
- Writing to the in silico Plants and PLOS Computational Biology standards would satisfy the others.
- How independent the test clusters are from the development labs is the question a referee will ask (the Debray 2015 relatedness point).

## Consolidated checklist

Status is inferred from the brief only; the subagent did not inspect any project files (see `internal_audit.md` for the file-based audit).

| # | Item | Source(s) | Likely status |
|---|---|---|---|
| 1 | Context-of-use statement | Erdemir R1; V&V 40; FDA 2023 | Likely missing |
| 2 | Transferred vs re-fitted parameters, with reasons | Erdemir R2/R4; Scheel | Partly done |
| 3 | Separate test data; describe how related it is to development data | TRIPOD+AI; Debray 2015; in silico Plants | Relatedness needed |
| 4 | Per-cluster results and heterogeneity | TRIPOD-Cluster; Steyerberg 2016 | Needed |
| 5 | Sample-size or precision statement | Riley 2024; PROBAST+AI | Qualitative only |
| 6 | Bias/calibration plus shape metrics; observed-vs-predicted plots | Bennett 2013; Van Calster 2016 | Check |
| 7 | Baselines fixed before testing | REFORMS; Bennett | Done |
| 8 | Global sensitivity analysis, including temperature | Saltelli 2019/2020; Pianosi 2016 | Unknown |
| 9 | Identifiability | Raue 2009; Jakeman 2006 | Unknown |
| 10 | Prediction uncertainty | NASA-STD-7009B; Jakeman | Likely gap |
| 11 | Code and solver verification; competing implementation | V&V 40; Erdemir R9; MIASE | Unknown |
| 12 | Digitisation provenance and error | Drevon 2017; FAIR; Sandve | Likely gap |
| 13 | Prior-exposure disclosure in the pre-registration | Weston; Van den Akker; Nosek | Check |
| 14 | Deviations table | Willroth & Atherton | Done |
| 15 | Smallest effect of interest or decision rule | Lakens 2018; Wagenmakers | Check |
| 16 | Limitations and graded claims | Erdemir R4; Scheel | Write-up |
| 17 | Archive with DOI and licence; pinned environment | Erdemir R5; PLOS CB; FAIR4RS | DOI pending |
| 18 | MIASE-level description; optional SBML/SED-ML | Waltemath; Smith 2021; Tiwari | Unknown |
| 19 | TRACE-style documentation | Grimm 2014; Augusiak 2014 | Partly done |
| 20 | Independent review | Erdemir R8 | Pending |
| 21 | Open-science statements | TRIPOD+AI 18a-f | Write-up |
| 22 | Meet the strictest journal's rules | in silico Plants; PLOS CB | Plan |

## Overall gaps
- Abstracts for Weston 2019, Riley 2024 and Wagenmakers 2012 timed out on Europe PMC, so their content summaries are from prior knowledge.
- Not checked:
  - Food Research International's policy
  - the full PROBAST+AI and TRIPOD-Cluster items
  - the ASME and FDA credibility-factor tables
  - the names of Erdemir's conformance-rubric levels
  - the text of any postharvest-specific validation guideline
