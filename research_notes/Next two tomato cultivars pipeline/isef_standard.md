# What an ISEF-standard version of the avocado-to-tomato ethylene-model project looks like (2026-27 cycle)

Scope note: these notes extend `reports/Hass tomato transfer ISEF scope.md` (prior note) and do not repeat it. The prior note already covers: the 2014-2026 ripening/postharvest precedent search (no kinetic ripening model, best result Second Award PLNT046), the CBIO -> Computational Biomodeling category choice, the October start-date and backdating problem, Form 2C and the Georgia Tech record, the blind-external-data strategy, the base rates (~2% First, ~7% First or Second) and the lever table L1-L7. Everything here is new material or a correction to it. Researched 2026-12-08. Notes were written by an AI research agent (Claude). They are planning notes, not text to reuse on a poster or in an abstract (see Q3).

Main corrections to the prior note:
- **There is now a strong CBIO precedent.** 2026 CBIO **First Award** CBIO071, "A Markov Chain Model for Predicting ETI Resistance Breakdown in Tomato-*Pseudomonas syringae*", is a computational, mechanistic, interpretable tomato model. The prior note's line that CBIO has "no track record to borrow" for this domain is out of date.
- **The best template for a "small own experiment" is the 2026 PLNT Second Award PLNT017** (*Mimosa pudica* habituation). The student proposed a mechanism, built a mathematical model of it, and then **observed a response the model had predicted** in the plant.
- **The official criteria now say "Creativity & Potential Impact (20 pts)"**, where the 2023 guidelines said "Creativity (20 pts)". Impact is now scored explicitly.

---

## Q1. Current ISEF judging criteria and weights (science projects)

### Takeaway
The official Grand Award rubric gives 100 points: Research Question 10, Design & Methodology 15, Execution 20, Creativity & Potential Impact 20, and Presentation 35, of which the interview is 25. The official text puts "considerable emphasis" on creativity and the interview, and the interview sub-criteria score understanding of limitations and the student's degree of independence. Both are the points a heavily AI-assisted computational project is most likely to lose.

### Cited Findings
- **Official science criteria, quoted from the Society's page:** [Grand Award Judging Criteria](https://www.societyforscience.org/isef/grand-award/criteria/)
  - **I. Research Question (10 pts):** "clear and focused purpose"; "identifies contribution to field of study"; "testable using scientific methods".
  - **II. Design and Methodology (15 pts):** "well designed plan and data collection methods"; "variables and controls defined, appropriate and complete".
  - **III. Execution: Data Collection, Analysis and Interpretation (20 pts):** "systematic data collection and analysis"; "reproducibility of results"; "appropriate application of mathematical and statistical methods"; "sufficient data collected to support interpretation and conclusions".
  - **IV. Creativity & Potential Impact (20 pts):** "project demonstrates significant creativity in one or more of the above criteria"; "project has impact or potential impact in its field and/or in technology, economy, environment or society".
  - **V. Presentation (35 pts):**
    - **a. Poster (10 pts):** "logical organization of material"; "clarity of graphics and legends"; "supporting documentation displayed".
    - **b. Interview (25 pts):** "clear, concise, thoughtful responses to questions"; "understanding of basic science relevant to project"; "understanding interpretation and limitations of results and conclusions"; "degree of independence in conducting project"; "recognition of potential impact in science, society and/or economics"; "quality of ideas for further research"; plus the team-project clause.
- **Engineering projects** use a different first three sections: Research Problem (10), Design & Methodology (15: "exploration of alternatives", "identification of a solution", "development of a prototype/model") and Execution: Construction and Testing (20). Creativity & Impact and Presentation are the same as for science. This project is a science project, judged on a hypothesis rather than a prototype — [Grand Award Judging Criteria](https://www.societyforscience.org/isef/grand-award/criteria/).
- **Instructions to judges on the same page:** evaluate the poster before the interview so the interview can go in depth. Review the student notebook and special forms. For projects done at a research facility, assess independence using the mentor form. For home or school projects, determine whether the student received mentoring or professional guidance. For multi-year projects, focus the interview on the current year only — [Grand Award Judging Criteria](https://www.societyforscience.org/isef/grand-award/criteria/). The page still names "Form 1C", which the 2026-27 rules renamed 2C — [Rule changes 2026-27](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/FINAL-Rule-Modifications-for-2026-27.pdf).
- **The 2023 version of the guidelines** (as reproduced by an affiliated fair) scored "Creativity (20 pts)" with a single creativity bullet. It defined creativity as showing "imagination and inventiveness", often offering "different perspectives that open up new possibilities", and told judges to "place emphasis on research outcomes in evaluating creativity". It also says the interview evaluates understanding of "the project's basic science, interpretation and limitations of the results and conclusions" — [Weber State / Ritchey SEF, Regeneron ISEF Judging Guidelines 2023](https://apps.weber.edu/wsuimages/ritchey-science-fair/Analysis_Presentation/ISEF_Judging_Guidelines.pdf). The current page adds the "Potential Impact" bullet — [current criteria](https://www.societyforscience.org/isef/grand-award/criteria/).
- **The rules exclude some project types outright:** "demonstrations, literature reviews, 'library' research, informational projects, and/or 'explanation' models are not recommended or appropriate for ISEF" — [ISEF Rules 2026-27, p. 3, Eligibility #7](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf).
- **Advice from judges and fairs** (secondary, compiled by search, not read in full): judges look for laboratory, field or theoretical work rather than library research. They may ask what the student would have done if the results had come out differently. One former ISEF judge noted that roughly 12 minutes is not much time to make an impression — [search synthesis of the Science Buddies judge-tips page (the page itself returned 403), Society "Judging at your Fair" and fair judge guides](https://www.sciencebuddies.org/science-fair-projects/competitions/judge-tips-for-successful-scientific-interviews). Treat this as secondary.
- **ISEF 2027 is May 8-14, 2027, at the Los Angeles Convention Center.** The last date for an affiliated fair to be held is April 12, 2027 (search synthesis of [Society ISEF page](https://www.societyforscience.org/isef) and [Youth Science Canada](https://youthscience.ca/science-fairs/team-canada/events/regeneron-isef-2027/)). This confirms the dates the prior note left unverified.

### Inferences
- "Testable" and "contribution to field" (Q1) and "variables and controls" (Q2) are worth 25 points. A digitised-data model transfer earns them only if it is framed as a falsifiable prediction with named controls (baselines, held-out labs, negative controls), not as "we fitted a model".
- "Reproducibility of results" and "sufficient data" (Execution) are where digitised data are weakest. Partial fixes are reporting digitisation error, independent-lab hold-outs and a re-run script. A small own replicate fixes them most directly.
- Because creativity is now explicitly "& Potential Impact", the project needs one concrete, quantified impact line, such as forecasting tomato shelf life at an unmeasured storage temperature for cold-chain decisions. It also needs to be honest about how far the model is from use.
- The interview items "degree of independence" and "understanding of basic science" are scored directly. For a project with heavy, labelled AI coding, these items are where most points are at risk.

### Gaps
- No public document explains how rubric points convert into award places (caucus process). The prior note covers this.
- The full Science Buddies judge article could not be fetched (HTTP 403), so its specific advice is reported only through a search summary.

---

## Q2. What winning projects in PLNT, CBIO and MATH look like (2025-2026 focus)

### Takeaway
In 2025-2026, Firsts in Plant Sciences went to multi-year wet-lab or hardware work. In Computational Biology they went mostly to deep-learning and biomedical pipelines, **with one striking exception: a 2026 First for an interpretable Markov-chain model of tomato disease-resistance breakdown.** The closest match to this project's own-experiment option is PLNT017 (2026 Second): a mechanism, a mathematical model, and an experimentally observed model prediction. Mathematical-modelling projects also collect COMAP special awards.

### Cited Findings
**2026 (Phoenix), Grand Awards** — [2026 full awards](https://www.societyforscience.org/press-release/regeneron-isef-2026-full-awards/)
- **CBIO First (two awarded):**
  - CBIO018: multi-modal deep learning with physics-informed neural networks for cerebral aneurysm rupture prediction, **Year 3**.
  - **CBIO071: "A Markov Chain Model for Predicting ETI Resistance Breakdown in Tomato-*Pseudomonas syringae*"** (Saudi Arabia). The abstract (seen through a search snippet only) describes an in-silico model with Markov chains and a mean-field approximation. It simulates three tomato resistance genes (Pto/Prf, Roq1, Ptr1) and four pathogen effectors, with pathogen states as presence/absence bitstrings and transitions for mutation and horizontal gene transfer. The snippet mentions a validation step at 26-28 °C, but it was truncated — [abstract via search, projectId 28901](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=28901). The Saudi Ministry of Education confirms first place globally in Computational Biology and Bioinformatics — [MoE](https://moe.gov.sa/en/updates-and-media/updates/crowned-first-globally-in-computational-biology-and-informatics,-the-kingdom-wins-24-international-awards-at-isef-2026). The project also received a COMAP Honorable Mention — [2026 special awards](https://www.societyforscience.org/press-release/regeneron-isef-2026-special-awards-ceremony/).
- **CBIO Second:** 3DICE drug-target learning (CBIO028); a multi-omic "Digital Embryo" in-silico model (CBIO043); "Biophysical and Genomic Drivers of Targeted Therapy Resistance: Analysis of Growth Dynamics" in lung cancer (CBIO045); molecular glue degraders (CBIO046T); protein embeddings (CBIO077) — [2026 full awards](https://www.societyforscience.org/press-release/regeneron-isef-2026-full-awards/).
- **CBIO Fourth, dynamical-systems examples:** "NeuronPlot: A Dynamical Systems View of a Neuron" (CBIO062); quantum game theory for cancer evolutionary dynamics (CBIO083) — same source.
- **PLNT First:** PLNT003, oxytetracycline nano-carrier plus microneedle detection system for citrus and stone-fruit disease, **Year 4** (Second in 2025 as Year 3) — same source; [2025 full awards](https://www.societyforscience.org/press-release/regeneron-isef-2025-full-awards/).
- **PLNT Second:**
  - **PLNT017, "Learning Without a Brain: Habituation and Stimulus Discrimination in *Mimosa pudica* Explained by Mechanosensitive Channel Desensitization?"** (Japan). Repeated vibration produced a declining response, but the plant still responded to a stimulus from another direction and recovered after rest. The student hypothesised local desensitisation of mechanosensitive channels, and "a mathematical model based on this" reproduced the behaviour. **"a response predicted by the model was also observed"** in the plant — [PLNT017 abstract](https://abstracts.societyforscience.org/Home/PrintPdf?projectId=27542). It also won the TÜBİTAK First Award and an ASU scholarship — [2026 special awards](https://www.societyforscience.org/press-release/regeneron-isef-2026-special-awards-ceremony/).
  - PLNT047, an RNAi biopesticide, **Year 5**; PLNT048T, caffeine biosynthetic enzymes in *Ilex* — [2026 full awards](https://www.societyforscience.org/press-release/regeneron-isef-2026-full-awards/).
- **PLNT Fourth, postharvest:** PLNT034 "AnisGuard", a fennel-seed biofungicide against *Penicillium* in postharvest coffee beans — same source.
- **MATH:**
  - First: MATH006, solvability of meromorphic equations, which also won a Regeneron Young Scientist Award ($75,000).
  - Third: **MATH036, "Early Warning for Critical Transitions in Epidemics: A Generative Dynamical Systems Approach"**; MATH041, Repelling Propellers, which also took the AMS First.
  - Fourth: MATH028, an energy-stable numerical method for blood flow (also Mu Alpha Theta First).
  - Source: [2026 full awards](https://www.societyforscience.org/press-release/regeneron-isef-2026-full-awards/); [2026 special awards](https://www.societyforscience.org/press-release/regeneron-isef-2026-special-awards-ceremony/).
- **Top 2026 award:** the Yancopoulos Innovator Award ($100,000) went to PHYS021, which samples the configuration space of origami and linkages with Markov chain Monte Carlo — [2026 full awards](https://www.societyforscience.org/press-release/regeneron-isef-2026-full-awards/).

**2026 special awards relevant to a modelling project** — [2026 special awards](https://www.societyforscience.org/press-release/regeneron-isef-2026-special-awards-ceremony/)
- **COMAP (Consortium for Mathematics and its Applications)** gives mathematical-modelling awards across categories:
  - Outstanding ($1,000): CorAI coral bleaching (EAEV054); ALS gene-network modelling (TMED040); an Alzheimer's agent-based model (TMED044).
  - Finalist ($500) and Honorable Mention: CBIO026, CBIO043, CBIO052T ("Modelling the Ecological Dynamics Between the Coconut Scale Insect..."), CBIO071, CBIO083, and PLNT026 (an NDVI-based NARX model predicting soil moisture in a leafy vegetable).
- **AMS** gave Honorable Mentions to an epidemic-spread model (MATH032) and an MCMC gerrymandering framework (MATH029). **Sigma Xi** gave its Life Science First to an agro-waste biopolymer (ENEV052T).
- No American Statistical Association award appeared in the portions of the special-awards page that were read.

**2025 (Columbus), Grand Awards** — [2025 full awards](https://www.societyforscience.org/press-release/regeneron-isef-2025-full-awards/)
- **PLNT First:** PLNT026, *Allium* morphology under combined tropisms in a home-built 3D clinostat.
- **PLNT Second:**
  - PLNT007: citrus-greening OXYCHECK, Year 3.
  - PLNT024: citrus-greening formulation validated with precision-agriculture tools, Year II.
  - PLNT027: nitrogen-doped carbon dots on **tomato** seedlings.
- **CBIO First:** StutterZero speech conversion (CBIO057); KRT biomarkers for ALS (CBIO071T).
- **CBIO Second:** included CBIO058, bird-flu mutation and cross-species transmission modelling with a graph attention network.
- **MATH First:** MATH028, strategy dynamics in the Prisoner's Dilemma. **MATH Second:** included MATH036T, a PDE solver.

### Inferences
- **CBIO judges rewarded a plant-focused mechanistic model in 2026.** CBIO071 suggests a transparent stochastic/mechanistic tomato model can beat deep-learning pipelines for a First when the biological question is sharp: when does stacked resistance break down? This is the strongest available argument for entering CBIO with a mechanistic ripening model, and for framing it around one sharp biological question rather than around ML. It is an inference from a single abstract snippet. The judges' reasons are not public.
- **PLNT017 is the template for the jar experiment:** mechanism, then model, then a **novel model-predicted response checked in the organism**. A preregistered model prediction, such as the ratio of time-to-ethylene-peak or time-to-colour-break between two temperatures, confirmed or refuted in the student's own fruit, converts this project from "fit to others' data" into "prediction tested by me".
- **Multi-year depth is common among PLNT winners** (PLNT003 Year 4, PLNT047 Year 5, PLNT024 Year II). A one-year project competes partly on depth of understanding instead, and the continuation rules (Q3) limit what earlier work can be shown.
- **COMAP is the natural special award to aim for.** It spans categories and rewards modelling quality, and CBIO071 and other CBIO and PLNT models won its recognition. Real data plus an explicit, interpretable model fits its profile.
- Across categories, titles of winning computational projects name **the biological question and the model type**, not the tool brand.

### Gaps
- **The full CBIO071 abstract could not be read.** The fetch was blocked by a content filter, and only a search snippet was available. Whether it used own wet-lab data, and what its 26-28 °C validation step consisted of, is unknown.
- I found no published judge comments on why specific 2025-2026 projects placed. Science News Explores coverage of 2026 PLNT or CBIO winners was not found. "What judges praised" is therefore inferred from abstracts and award patterns, not quoted.
- 2022-2024 PLNT and CBIO winners were not re-surveyed here. The prior note's precedent search covers 2014-2026 for the ripening niche only.
- The MATH036 abstract was not found in the database search, so its method is known only from the title.
- No Systems Software winners were extracted (the page was truncated, and the category is a poor fit for this project).

---

## Q3. Rules that matter for this project (2026-27 rules; changes for 2027)

### Takeaway
The 2026-27 rules make three changes that bite here. All materials must be "in the researcher's own words", with no generative AI for the plan, abstract, poster or citations. The new Form 2A requires an AI prompt log and a paid-support disclosure. The Research Plan now has seven mandatory components, including Risk and Safety and Data Analysis. Digitised published data need no human-subjects review. A jar experiment with store-bought tomatoes is low-burden but triggers specific conditions: stopping at the first sign of mold, a Form 3 risk assessment, the chemical rules if any ethylene source or ethephon is added, and no fruit at the booth.

### Cited Findings
**AI (new or strengthened for 2026-27)**
- **Eligibility #8, quoted in full:** "Artificial Intelligence (AI) may be used as a project resource but must be cited and given proper acknowledgment. A student is expected to do independent work and **all materials presented must be in the researcher's own words**. A student may not use generative AI to write the research plan, abstract, poster or to create citations (it is known to hallucinate and falsify references)." The phrase "all materials presented must be in the researcher's own words" is new text for 2026-27 — [Rule changes 2026-27](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/FINAL-Rule-Modifications-for-2026-27.pdf); [ISEF Rules 2026-27, p. 3](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf).
- **The Society's Generative AI Use Table (October 2025, still the current official version under the 2026 path)** — [Generative AI Use Table](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2026/Rules/Generative-AI-Use-Table.pdf):
  - **Allowed:**
    - Using AI to identify or summarise key points of an article before reading it, as a literature-review starting point: yes, without explicit citation.
    - Using a chatbot to "generate and develop ideas": yes; "Maintain a logbook of your prompts".
    - The student writes an abstract and asks AI to sharpen the language: yes, without citation, but only if changes are "limited to grammar and syntax".
    - "Use AI to write initial code for your project": yes, "only with explicit citation stating which portions of the code were AI generated and with a log of the prompts".
    - AI-produced flowcharts or images: yes, clearly marked as AI-generated, with an explicit citation of how they were made.
    - Using AI to identify appropriate statistical tests or software tools: yes, with a prompt log. "Interpretation of data must be done by the student researcher".
    - Fixing bibliography formatting: yes, but "You must review and verify all citations as valid".
  - **Not allowed:**
    - Reproducing an AI summary without reading the source.
    - AI writing the first draft of the plan, abstract, paper or poster: "Never acceptable". Guidance or refinement after the student's own complete draft is allowed with explicit citation and a log.
    - AI adding points to the research paper.
    - AI producing conclusions or future steps.
    - Using AI to collect data and write the research plan, or to provide citations.
    - AI producing a starter bibliography.
  - The table states: "This is a preliminary model; Affiliated fairs may adopt their own, more strict, policies."
- **No separate 2027-dated AI table was found.** A URL guessed by analogy with the 2026 one, `.../2027/Rules/Generative-AI-Use-Table.pdf`, returned 404. The October 2025 table therefore appears to remain in force alongside the 2026-27 rules book.
- **Form 2A (new, required for all projects, may be completed before or after experimentation)** lists every supporting adult with expertise, contribution and "Duration of support". It adds:
  - a **Paid Support Disclosure**: "Did you or your parents pay for any support for this project?", covering fees, tuition, or payment to individuals or programs for "lab space, mentorship, documentation preparation, etc.";
  - an **AI Usage Disclosure**: an attachment listing which generative AI was used and in which project elements, plus "the AI Prompt Log containing the prompts and responses from the Generative AI or AI Wrapper used", with personal information removed, or a summary if logs are unavailable;
  - a student attestation of "the full truth regarding all of the support received".
  - Source: [ISEF Rules 2026-27, Form 2A, pp. 33-34](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf).
- **The Research Plan instructions** ask the student to "List all individuals that supported your project... If AI was used, document this support with a prompt log or an explanation of the elements of the project that involved AI support". For the bibliography: "The use of AI for citations is discouraged; it is known to hallucinate and produce false citations which becomes an ethical issue" — [ISEF Rules 2026-27, Research Plan instructions, p. 32](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf).
- **AI graphics on the display:** "The use of AI to create graphics is acceptable but these graphics must be cited as AI created", with the date and the AI used. A graphic modified by AI needs the original's citation plus the modification date and the AI used — [ISEF Rules 2026-27, Display rules, p. 24](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf).

**Research plan and abstract requirements**
- **Documentation #1 (edited for 2026-27):** the Research Plan must include "a. Rationale b. Research Question/Hypothesis(es), Engineering Goal(s), Expected Outcomes c. List of Materials d. Procedures e. Risk and Safety f. Data Analysis g. Bibliography" — [Rule changes 2026-27](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/FINAL-Rule-Modifications-for-2026-27.pdf).
- **Procedures** must detail "methods for data collection, and when applicable, the source of data used" and "differentiate steps to be taken by you and the steps that are to be taken by any supervising adult(s)". Changes made before the affiliated fair go into an addendum, and some changes require SRC re-review — [ISEF Rules 2026-27, p. 32](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf).
- If a mentor is involved, "the research plan should delineate what parts of the project are to be done by the student vs. those to be done by the mentor" — [ISEF Rules 2026-27, p. 5](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf).
- **Abstract:** "a (maximum) 250-word, one-page abstract which summarizes the current year's work", which "must describe research conducted by the student(s), not by the supervising adult(s)" (p. 5).
  - At ISEF it is written in the online portal, "must be written in your own words and will be run through a plagiarism checker".
  - Recommended contents: purpose, procedure, most important results, and conclusions or applications. "Only minimal reference to previous work".
  - It must not include acknowledgments (including naming the institution or mentor), commercial product names or logos, or work done by the mentor.
  - The certification asks the student to confirm that the abstract "describes only procedures performed by me/us... and represents one year's work only", and whether the project is a continuation.
  - Revisions are allowed through late April.
  - Source: [ISEF Rules 2026-27, Abstract & Certification, p. 28](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf).
- **A data book and research paper** "are not required, but are strongly recommended for judging purposes". Regional fairs may require them (p. 5).
- **Project changes:** "After competing in an Affiliated Fair, projects may not be changed or amended. The approved research plan must include any and all phases of the project to be conducted." More data may be collected "using the same methodology" (p. 5).

**Existing or published data**
- **Respect for intellectual property:** "Unpublished data, methods, or results may not be used without permission, and credit must be given for all contributions to the research" — [ISEF Rules 2026-27, p. 3, Ethics](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf).
- **No IRB review for record-review studies:** the human-participant rules exempt "Data/record review studies... in which the data are taken from preexisting data sets that are publicly available and/or published and do not involve any interaction with humans" — [ISEF Rules 2026-27, Human Participant Rules, exempt studies](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf). Fruit data contain no human data at all, so no human-participant forms apply.
- **Graphics:** "ALL graphics not created by the finalist(s) MUST BE properly cited individually (APA format is preferred)", with a URL or DOI, even if the licence does not require credit. Finalist-made graphs must say, for example, "Graph created by Finalist using..." with software and year (p. 24). Published research papers may be present only inside a lab notebook (p. 25).

**Continuation**
- "Any project based on the student's prior research could be considered a continuation/research progression project". It must be "a substantive expansion from prior work (e.g. testing a new variable or new line of investigation)". "Repetition of previous experimentation with the same methodology and research question, even with an increased sample size, is an example of an unacceptable continuation." Judging covers only work done within 12 continuous months between January 2026 and May 2027. The board and abstract show the current year only, and earlier work appears only as "summative past conclusory data", with no raw data from previous years. Form 7 is required and displayed — [ISEF Rules 2026-27, pp. 4-5, 24](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf).

**What a small jar experiment triggers**
- **Fruit as plant tissue:** "Plant tissue (except those known to be toxic or hazardous)" is an exempt tissue needing no SRC pre-approval. The 2026-27 text adds that "a 6B should be completed", although Form 6B is titled "Human and Vertebrate Animal Tissue Form" — [ISEF Rules 2026-27, Exempt Tissues, p. 17](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf). This looks like a drafting inconsistency to raise with the fair SRC.
- **Mold:** exempt from prior SRC review, but requiring a Risk Assessment Form 3: "Studies of mold growth on food items if the experiment is terminated at the first evidence of mold" — [ISEF Rules 2026-27, PHBA exempt studies, p. 15](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf). Opening a container of cultured unknown microorganisms for any purpose other than disposal makes the work BSL-2 (p. 14).
- **Chemicals**, if an ethylene source such as ethephon or a gas cylinder, or any reagent, is used:
  - read the SDS;
  - follow standard handling, ventilation and disposal practice;
  - "Cannot reuse any cookware, utensils, and/or equipment used during the experimentation for regular household use";
  - conduct the work with a Direct Supervisor "with proper training and knowledge of the chemicals";
  - complete a risk assessment with the Direct Supervisor or Qualified Scientist "prior to experimentation".
  - Chemicals listed on the SDS as carcinogenic, teratogenic or reproductive-system damaging must now be used at a research institution or in a restricted-access fume hood (edited for 2026-27).
  - Source: [ISEF Rules 2026-27, Hazardous Chemicals, Activities or Devices, p. 18](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf); [Rule changes 2026-27](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/FINAL-Rule-Modifications-for-2026-27.pdf).
- **Display:** the booth may not hold "Living organisms, including plants", "Human or animal food", "All chemicals including water", "Glass", or "Flames and highly flammable materials". The rules suggest photographs or video instead, and photos must be credited "Photo taken by Finalist, Year" — [ISEF Rules 2026-27, Display & Safety, pp. 24-25](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf).
- **The booth must work without power:** the exhibit must be "visible during all operable hours of the exhibit hall without reliance on electricity or internet connections". Any screen content (code, simulations) must be shown in full and cannot change after inspection — [ISEF Rules 2026-27, pp. 4, 24](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf).

### Inferences
- **Digitised-data work needs only the base forms.** These are 1, 1A, the Research Plan, 1B and 2A, plus 2C if any mentoring happened at an institution, as the prior note covered. The jar experiment adds a Form 3 and possibly a 6B (to be confirmed with the SRC). Both need **Research Plan coverage written before the jars are set up**, and that coverage must be in place before the affiliated fair, because the plan cannot be amended afterwards.
- **Use the fruit's own ethylene. Do not add any.** Measuring natural accumulation keeps the experiment out of the hazardous-chemicals rules except for the general risk assessment. Adding ethephon, calcium carbide or bottled ethylene brings in SDS handling, direct supervision and the no-household-reuse rule (for example, no returning the fridge or containers to kitchen use). Calcium carbide releases acetylene, a flammable gas, and should be avoided.
- **The "own words" clause covers all presented materials,** not just the plan, abstract and poster. AI-written reports (including these notes) must not be pasted into any presented material. A bibliography assembled by AI is prohibited even if every entry is verified. Formatting help is allowed, but finding sources is not.
- **Paid support:** if any paid program, tutoring or subscription service supplied mentorship or documentation help, Form 2A asks for it. Whether a paid AI subscription counts as "paid support" is not stated, so ask the SRC and disclose if in doubt.
- **Continuation risk:** if the earlier cherry-tomato transfer (`model/baseline/Synthetic_Data_Tomato.ipynb`) was ever entered in a fair, the current project is very likely a continuation. The new elements (Ailsa Craig multi-lab data, leave-one-lab-out, a preregistered external test, a jar experiment) are the "substantive expansion". The board may show only summative past conclusions.

### Gaps
- Whether the October 2025 AI table will be reissued for 2027 is unknown; no newer official version was found.
- The 6B wording for plant tissue may be a drafting error. Only the fair SRC or the Rules Wizard can settle it.
- The affiliated fair's own AI and paperwork policy is still unidentified (also noted in the prior note).

---

## Q4. Blueprint: how to frame THIS project to score highly

### Takeaway
Frame one falsifiable question: does a published avocado ethylene mechanism, with only fruit-specific parameters refitted, predict tomato ethylene dynamics in labs and temperatures it never saw better than the hardest simple baseline? Make it testable by freezing predictions before scoring. Add the student's own two-temperature jar test of one model-predicted quantity, following PLNT017. Present it as a boundary-finding study, own every equation in the interview, and disclose the AI coding precisely.

### Cited Findings
- The rubric rewards "testable using scientific methods", "variables and controls defined, appropriate and complete", "reproducibility of results", "sufficient data", "creativity... & potential impact", and, in the interview, "limitations", "independence" and "ideas for further research" — [Grand Award Judging Criteria](https://www.societyforscience.org/isef/grand-award/criteria/).
- Recent winning templates:
  - mechanism, then model, then a model-predicted response observed in the plant (PLNT017, 2026 Second) — [PLNT017 abstract](https://abstracts.societyforscience.org/Home/PrintPdf?projectId=27542);
  - an interpretable mechanistic or stochastic tomato model winning a CBIO First (CBIO071, 2026) — [abstract snippet](https://abstracts.societyforscience.org/Home/FullAbstract?projectId=28901); [2026 full awards](https://www.societyforscience.org/press-release/regeneron-isef-2026-full-awards/).
- ISEF bans "explanation models", literature reviews and library research — [ISEF Rules 2026-27, p. 3](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf).
- Fabricated, chatbot-made citations led to disqualifications at recent ISEFs — [Science News Explores](https://www.snexplores.org/article/dont-trust-ai-for-help-with-citations-science-fair-judges-warn) (cited in the prior note).

### Inferences

**(a) One question and hypothesis.** This is a suggestion for the student to rewrite in his own words.
- **Question:** can the structure of the East et al. (2018) avocado ethylene model (climacteric state -> autocatalytic ethylene, with an Arrhenius temperature term) be transferred to tomato by refitting only fruit-specific parameters? And does it then predict ethylene time-courses from labs (and temperatures) left out of fitting better than a lab-weighted population mean curve?
- **Hypothesis (falsifiable, pre-specified):**
  - **H1:** on the locked external test labs, the transferred mechanism's log-RMSE is no worse than the mean-curve baseline, and its peak-day error is lower.
  - **H2 (the student's own data):** the model's frozen prediction of the ratio of time-to-ethylene-rise (or time to colour break) between two storage temperatures falls inside a pre-stated interval in the student's own jars.
- **Why this framing scores:** it is one clear purpose (Q1). The baselines and held-out labs are the controls (Q2). The answer is useful either way, as success or as a mapped species boundary, which counts as a contribution (Creativity & Impact).

**(b) What own data would raise the score most, in order of value per effort:**
1. **A prospective test of a frozen prediction in the student's own fruit (highest value).** This is the PLNT017 logic, and it directly addresses "reproducibility" and "sufficient data". Suggested minimum design, using store-bought, same-batch mature-green tomatoes:
   - two temperatures, for example room (~20-22 °C) and a cooler (~12-15 °C), each **logged with a cheap temperature logger**;
   - fruit randomised to temperature;
   - **at least 5-6 individual jars per temperature** (the unit of replication is the fruit, not the reading);
   - mass recorded;
   - jars sealed for a fixed, short accumulation window, then vented daily;
   - ethylene read with one calibrated sensor or method, and colour from photos under fixed lighting (the project already has a hue pipeline).
   - **Controls:** an empty sealed jar as a blank or leak control, a sensor zero/drift check each day, one non-climacteric or fully red fruit as a low-production reference if useful, and blinding of the person reading the photos where possible.
   - The prediction is hashed **before** the first measurement.
   - The jars end at the first sign of mold (Q3).
   - The likely failure modes are a cultivar mismatch with Ailsa Craig and sensor resolution. **State both up front as limitations.** Do not hide them.
2. **Blind external data** (author-supplied or newly digitised series scored after a freeze), as in the prior note. This is high value with no lab work, but it is "someone else's data" in judges' eyes.
3. **A documented digitisation-error study**: re-digitising a subset twice, or digitising a figure whose raw numbers are published, then propagating that error into the fit. This is cheap and directly answers "how good are your data?".
- *The rubric itself gives no special weight to own data. The case for item 1 rests on the PLNT and CBIO winner patterns (Q2) and on the prior note's finding that judges in this niche rewarded self-collected replicated evidence.*

**(c) Poster sections and figures.** Within the 10-point poster criterion: logical organisation, clear graphics, supporting documentation.
1. **Title:** the question, not the tool. For example, "Does an avocado ripening model predict tomato ethylene in labs it never saw?"
2. **Question and hypothesis box:** H1 and H2 verbatim from the research plan, with the preregistration date and hash.
3. **Mechanism panel:** a five-state diagram drawn by the student, with the Arrhenius term and the one or two tomato-specific parameters highlighted, and "what was kept from avocado vs refitted" in a two-column table.
4. **Data and design panel:** a map of labs, cultivars and temperatures; the leave-one-lab-out schematic; locked test labs shaded; and the digitisation method and error.
5. **Main result figure (one figure, one sentence):** held-out-lab predictions vs measured points for the mechanism, the mean-curve baseline and the naive baseline, with error bars and paired differences with intervals. Measured points are clearly distinct from predictions.
6. **Own-experiment figure:** the frozen predicted interval as a band, with the student's jar measurements overlaid at two temperatures, n per group and individual points visible.
7. **Boundary or limitations panel:** what failed (for example, Ea not identifiable from 20-25 °C data, the f*(T) threshold pooling issue), and why.
8. **Impact plus next steps:** a quantified cold-chain use case and two concrete follow-up experiments.
9. **Acknowledgements and AI disclosure line:** "Code partly AI-generated (tools named); see Form 2A and code-provenance table". Every graph labelled "Graph created by Finalist using Python/matplotlib, 2027". Citations verified by DOI.

**(d) Likely judge questions and the depth expected.** The student should answer each without notes, at whiteboard level.
- "Derive the ethylene equation. What does each term mean biologically? Why is it autocatalytic?" This tests the system 1/system 2 ethylene concept, ACS/ACO regulation and the climacteric switch.
- "Why should an avocado model work for tomato at all? What did you allow to change, and why those parameters?"
- "What is your baseline, and why is it the hardest fair comparison? Did you ever beat it?"
- "How do you know your held-out labs are really independent?" Expect institution clustering and shared cultivar and protocol. "How many independent labs is your test really?"
- "Your activation energy has a huge confidence interval. What does that mean, and what data would fix it?" (Identifiability.)
- "How accurate is digitised data? How did that error enter your fit?"
- "What happens to your conclusion if one lab is removed?" (Sensitivity and leverage.)
- "In your jar experiment, what is the unit of replication? How did you control temperature, leaks and sensor drift? Why these cultivars?"
- "What would you have concluded if the prediction had failed?" (Judge guides flag this curve-ball.)
- "Which parts of the code did AI write? Show me how you checked that function. Change this parameter now and predict the effect." (Independence; expect live probing.)
- "Who helped you and how?" The answer must match Forms 2A and 2C.
- "What's the real-world use, and what stands between this and that use?"
- "What would you do next with one more year?" (Scored as "quality of ideas for further research".)

**(e) Common mistakes to avoid**, mapped to the rubric items they cost.
- **Overclaiming** ("the model works for tomato", "validated") when results are exploratory or the test has about 2 independent clusters. Costs Execution and the interview "limitations" item. Use calibrated verbs: "predicted", "consistent with", "did not beat".
- **Calibration presented as validation, or synthetic data presented as evidence.** The project's own rules already forbid this.
- **No controls or weak baselines:** comparing only with a naive constant, or with a deliberately weak ML model.
- **A black box.** ML or AI components the student cannot explain, or AI-written code with no provenance table. Costs "independence" and "understanding of basic science", and risks an integrity problem under the "own words" rule.
- **Unverifiable or AI-sourced citations.** This is a disqualification risk.
- **Too many results.** Ten exploratory studies on the board dilute "clear and focused purpose". Show one question, one main figure, and one own-data figure, and keep the rest in the notebook.
- **Mismatched paperwork:** a 1A start date, 2A help list or 2C mentor account that contradicts what the student says.
- **A display that depends on a laptop, or that shows fruit or jars.** Neither is allowed (Q3).

### Gaps
- No official source ranks types of own data. The ranking above is a judgement based on rubric wording and award patterns.
- Specific low-cost ethylene sensor performance (resolution, cross-sensitivity, calibration) was not researched. It needs its own check before committing to the jar design.
- Whether CBIO judges at the student's regional fair (probably merged categories) will value the mechanism the way ISEF CBIO judges did in 2026 is unknown.

---

## Q5. Short self-scoring rubric (mirrors official weights; 100 points)

### Takeaway
Score each line 0 (absent), 1/2 of its points (partly) or full points (clearly met, with evidence a judge could check). The official weights are kept so the self-score is comparable to a judge's. A project needs roughly 80 or more on honest self-scoring before it looks like a Grand Award contender. That threshold is a judgement, not a sourced figure.

### Cited Findings
- Point weights and wording follow the official science criteria — [Grand Award Judging Criteria](https://www.societyforscience.org/isef/grand-award/criteria/). Integrity gates follow the 2026-27 rules — [ISEF Rules 2026-27](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2027/Rules/Book.pdf); [Generative AI Use Table](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2026/Rules/Generative-AI-Use-Table.pdf).

### Inferences
**Gate checks (pass/fail; any fail means fix before scoring):**
- [ ] Research plan, abstract, poster and bibliography written by the student, with no generative-AI drafting or citation finding.
- [ ] Every citation opened and checked by DOI.
- [ ] Form 2A complete, with the AI prompt log (or summary), the code-provenance table and any paid support disclosed.
- [ ] 1A, 2A and 2C tell the same story about who did what and when.
- [ ] Research plan covers every phase, including the jar experiment and external data, and was dated before that work started.
- [ ] Continuation status decided truthfully; Form 7 attached if applicable.
- [ ] Jar experiment: Form 3 completed, mold stop rule followed, no added chemicals (or the chemical rules followed).
- [ ] Display works without power and shows no fruit, jars or liquids.

**Scored items:**

| # | Criterion (official pts) | Full marks look like | Self-score |
|---|---|---|---|
| 1 | Research Question (10) | One sentence, one hypothesis, a stated contribution (first test of avocado -> tomato ethylene-model transfer across labs), falsifiable with pre-set thresholds | /10 |
| 2a | Design: plan and data methods (8) | Leave-one-lab-out plus a locked external test; preregistered and hashed before scoring; own-experiment protocol written first | /8 |
| 2b | Design: variables and controls (7) | Hardest baseline (mean curve) plus naive baseline; held-out labs as independent units; jar blanks, temperature logging, randomisation, n of at least 5-6 fruit per temperature | /7 |
| 3a | Execution: systematic collection and analysis (5) | Digitisation protocol with measured error; data provenance table; own data logged daily in a notebook | /5 |
| 3b | Execution: reproducibility (5) | One script reproduces every headline number; own replicate jars; result stable to dropping any one lab | /5 |
| 3c | Execution: maths and statistics (5) | Paired comparisons with intervals; identifiability stated (which parameters are and are not constrained); no p-hacking; multiple-comparison handling | /5 |
| 3d | Execution: sufficient data for the conclusions (5) | Claims scaled to the number of independent labs and fruit; exploratory results labelled as such | /5 |
| 4a | Creativity (10) | A non-obvious idea, carrying a fitted mechanism across species and finding where it breaks (for example the f*(T) threshold), with an outcome, not just a method | /10 |
| 4b | Potential impact (10) | Quantified use (shelf-life forecast at an unmeasured temperature) plus an honest account of the gap to deployment | /10 |
| 5a | Poster (10) | Question, mechanism, design, one main figure, own-data figure, limitations, next steps; all graphics credited; readable in 60 seconds | /10 |
| 5b-1 | Interview: clear answers and basic science (8) | Derives the ODE and explains ethylene autocatalysis and Arrhenius temperature dependence without notes | /8 |
| 5b-2 | Interview: interpretation and limitations (6) | Explains, unprompted, what the result does not show (test-lab independence, cultivar mismatch, Ea identifiability, digitisation error) | /6 |
| 5b-3 | Interview: independence (5) | Can modify and run the code live; explains every AI-written part and how it was checked; mentor role clear | /5 |
| 5b-4 | Interview: impact and future work (6) | Two concrete next experiments, such as a third temperature to pin down Ea, or a cultivar-matched replicate | /6 |
| | **Total** | | **/100** |

*The splits inside each official section (for example 8/7 for Design, and the four interview sub-scores) are this note's choice. ISEF publishes section totals only.*

### Gaps
- ISEF does not publish sub-weights inside sections or a score-to-award mapping, so the internal splits and the ~80 threshold are judgements for self-assessment only.
