# Standards and reporting: what research-grade requires, and where this project falls short

AI-written (Claude), 7 Dec 2026, for deep-research pass 3 (sub-question 1).

**Verification levels used below**
- **[FT]**: full text opened and searched locally (PDF extracted with pdftotext).
- **[FT-tool]**: full page fetched, then summarised by the fetch tool. I checked wording against the summary, not line by line.
- **[ABS]**: only the abstract or landing page was readable.

**Project facts checked locally (7 Dec 2026)**
- `model/hass_direct_ml/protocol_*.json` (17 files) have keys such as `written_before`, `primary`, `secondary`, `attempt_limit` and `caveats_fixed_now`. Ten of them mention "seen" or "post hoc".
- None of them has a prior-knowledge, per-author data-access-date, smallest-effect-of-interest or power field.
- Multiplicity correction is done only within studies: Holm in `results_study2c/p1_posthoc.json`, and "no multiplicity correction ... stated" in `protocol_2d_trust_P1_amendment_1.json`.
- `model/hass_direct_ml/README.md` line 444 says a half-width "is not a minimum detectable effect", so no MDE has been computed.
- There is no single reproduction script, requirements file or environment file inside `model/hass_direct_ml/`. A root `requirements.txt` and `scripts/` exist per AGENTS.md.
- The README labels each study "AI-written (Claude)" and "Double independent critique".

Items the project already does (from the brief) are **not** re-proposed:
- hashed protocols with kill criteria;
- deviations and amendments logged;
- two AI critiques per study, with errata;
- AI-code labels;
- reporting results whatever they are.

---

## Q1. What do REFORMS, TRIPOD+AI, the Bayesian workflow, BARG and the NeurIPS checklist require that the project lacks?

### Takeaway
The project meets most transparency items: preregistration, leakage controls, baselines, errata and labelled code. The clearest gaps are these:
- **(a) Reproduction package.** There is no one-command reproduction package with pinned environment and compute log for the direct-ML studies (REFORMS 2c–2e, NeurIPS Q4/Q5/Q8, BARG step 6).
- **(b) Bayesian reporting.** Prior predictive checks, prior-sensitivity analysis and full per-parameter convergence and ESS reporting are not systematically shown for the real-barrel fits (BARG steps 1, 2 and 5; Gelman workflow §2.4, §5.1).
- **(c) Generalisability.** There is no explicit "constraints on generality" section and no formal external-validity evidence beyond one failed transfer (REFORMS 8a/8b).
- **(d) Model list.** No model-list or multiverse table shows every model fitted across the ~15 studies (Gelman workflow §10).

TRIPOD+AI is the wrong primary checklist, because it covers clinical diagnosis and prognosis. Only its open-science items (18c–f) transfer cleanly.

### Cited Findings

**REFORMS**
- REFORMS is 32 items in 8 modules:
  1. study goals;
  2. computational reproducibility;
  3. data quality;
  4. preprocessing;
  5. modelling;
  6. data leakage;
  7. metrics and uncertainty;
  8. generalisability and limitations.
  Source: [Kapoor et al., arXiv:2308.07832v2, Table 2](https://arxiv.org/abs/2308.07832) [FT]. It was published as Kapoor et al. 2024, *Science Advances* 10:eadk3452, DOI 10.1126/sciadv.adk3452. The Science page returned 403, so the published version was not opened; I used the arXiv v2 of 19 Sep 2023.
- **Module 2** requires:
  - 2a: the dataset, with a link or DOI;
  - 2b: the code, with a DOI for the exact version;
  - 2c: a description of the computing infrastructure;
  - 2d: a README with instructions for generating the results;
  - 2e: "Reproduction script to produce all results reported in the paper".
  Source: [arXiv:2308.07832](https://arxiv.org/abs/2308.07832) [FT].
- **Modelling items** include 5d, the method for selecting the reported models, and 5f, justification that baselines are appropriate. The text warns that testing many models on a holdout set and choosing the best is over-optimistic. Source: [arXiv:2308.07832, §5d](https://arxiv.org/abs/2308.07832) [FT].
- **Module 8** requires 8a, evidence of external validity, and 8b, contexts where findings are not expected to hold. 8b cites Simons et al.'s "constraints on generality" statement. Source: [arXiv:2308.07832](https://arxiv.org/abs/2308.07832) [FT].
- **Module 7** requires 7a, metrics with a justification that the selection metric suits the task; 7b, uncertainty estimates and how they were computed; and 7c, justification of statistical tests plus a check of their assumptions. Source: [arXiv:2308.07832](https://arxiv.org/abs/2308.07832) [FT].
- REFORMS names preregistration as a complementary field-specific practice, not a checklist item. Source: [arXiv:2308.07832, line ~310](https://arxiv.org/abs/2308.07832) [FT].

**TRIPOD+AI**
- Citation: Collins et al. 2024, BMJ 385:e078378, DOI 10.1136/bmj-2023-078378. It covers "clinical prediction models" for diagnosis and prognosis using regression or ML. It has 27 items, including open science (18a funding, 18b conflicts, 18c protocol availability, 18d registration, 18e data sharing, 18f code sharing) and patient and public involvement (19). Source: [BMJ](https://www.bmj.com/content/385/bmj-2023-078378) [FT-tool, first 100k characters only; Table 2 wording not visible].

**Bayesian workflow (Gelman et al. 2020)**
- Prior predictive checks can "refine the model without using the data multiple times". Source: [Gelman et al., arXiv:2011.01808, §2.4](https://arxiv.org/abs/2011.01808) [FT].
- **Folk theorem.** Computational problems often signal a model problem: "When you have computational problems, often there's a problem with your model". The recommended response is to simplify and rebuild, for example fitting each component of a differential-equation model separately on simulated data first (§5.1–5.2). Source: [arXiv:2011.01808](https://arxiv.org/abs/2011.01808) [FT].
- **Planetary-motion ODE example.** A first fake-data Stan fit failed (chains did not converge, slow), and the authors retreated to a simpler model and rebuilt it (§11). Source: [arXiv:2011.01808](https://arxiv.org/abs/2011.01808) [FT].
- **Multiple models.** Fitting many models raises researcher degrees of freedom. The paper recommends multiverse analysis, showing how conclusions change across the models that pass checks (§10). It discusses "double dipping" and the garden of forking paths, and says "We do not advocate selecting the best fit among some such set of models." Source: [arXiv:2011.01808, §10, §12](https://arxiv.org/abs/2011.01808) [FT].

**BARG (Kruschke 2021)**
- Citation: *Nature Human Behaviour* 5:1282–1291, DOI 10.1038/s41562-021-01177-7.
- Step 1: formal model specification, a justification of each prior, and a **prior predictive check**.
- Step 2: software, plus R-hat and **ESS for every parameter and derived value** (ESS ≥ 10,000 recommended for stable HDI limits). Non-MCMC methods must report their approximations.
- Step 3: posterior predictive check, with the central tendency and interval type stated.
- Step 4: decision rules able to *accept* a null, such as a ROPE.
- Step 5: **prior sensitivity analysis**, including whether decisions change.
- Step 6: a public repository with versions, seeds, saved chains for long runs, and code confirmed to run on another computer without personal paths.
- Source: [PMC8526359](https://pmc.ncbi.nlm.nih.gov/articles/PMC8526359/) [FT-tool, first 100k characters].

**NeurIPS paper checklist (2026 version, 16 questions)**
- Q7: error bars, stating the source of variability, the method and SD vs SE.
- Q8: compute type, per-run compute and total compute, **including "preliminary or failed experiments"**.
- Q2: limitations.
- Q16: declaration of LLM usage when the LLM is an important, original or non-standard part of the core method. It is not required for writing or editing only.
- Source: [NeurIPS Paper Checklist](https://neurips.cc/public/guides/PaperChecklist) [FT-tool].

### Inferences: per-standard gap list for this project

Severity: **B** = blocks peer review, **W** = weakens, **C** = cosmetic. Fix type: **now** = fixable without new data, **data** = needs new data.

| # | Standard / item | Gap in this project | Severity | Fix |
|---|---|---|---|---|
| 1 | REFORMS 2b–2e; BARG 6; NeurIPS Q4/Q5 | `model/hass_direct_ml/` has no single reproduction script, no pinned environment file and no archived code DOI (Zenodo snapshot of the repo tag). The repo is private. | B (journals with code policies, and any reproducibility check) | now |
| 2 | NeurIPS Q8; REFORMS 2c | No compute log: per-run CPU time and total, including failed runs such as Studies 2, 3, 3b and the abandoned samplers | W | now (reconstruct from logs) |
| 3 | BARG 1; workflow §2.4 | Prior predictive checks for θ (log Vmax, kdiff_ref, kclim_ref, logit fclim0) on the barrel data are not reported as a figure or table. Check whether the 2b/2c/3 protocols contain them; I found no field for them. | W | now |
| 4 | BARG 5 | No prior-sensitivity analysis on the exact-MCMC barrel posteriors used as references (Study 2b/2c "within 0.25 of MCMC") | W | now |
| 5 | BARG 2 | Per-parameter R-hat and ESS for every reference MCMC fit (emcee-style walkers in 2c) is not tabulated. 2c already shows reference fits can be inadequate (2 of 5). | W | now |
| 6 | BARG 4; van den Akker Q20 | Decision rules are pass/fail thresholds. Except for 0.25 and 0.3, there is no ROPE or smallest effect of interest that would let "no difference shown" (3m: 4.55 vs 4.36) count as evidence of equivalence. | W | now (prespecify an equivalence margin before any new comparison; the old one stays exploratory) |
| 7 | Workflow §5.1–5.2 (folk theorem) | Studies 3, 3b and 3c treat non-convergence as a sampler problem (hand-written HMC, tree depth). The workflow's first response is to check the model: simplify, fit components separately on simulated data, and check identifiability. | W, and could become B if 3c reports a hierarchical posterior without this | now |
| 8 | Workflow §10; REFORMS 5d | No single "model list" or multiverse table across studies 1–3c, P0, P1 and P1b showing every model fitted and how the headline conclusion varies | W | now |
| 9 | REFORMS 8a | External validity: one out-of-study test (Eaks 1983, 2c), which failed. P1/P1b on Eaks 1978 are post hoc. | B for any positive generalisation claim; none if claims stay internal | data |
| 10 | REFORMS 8b | No explicit constraints-on-generality statement (one cultivar per study, one lab, three temperatures, digitised Eaks data) | W | now |
| 11 | REFORMS 3a/3f; 4a–4c | Digitisation error and missingness for Eaks 1978/1983 are not quantified as data-quality items, and there is no preprocessing flow chart from raw barrel data to model inputs | W | now (double digitisation is covered by sub-question 5) |
| 12 | REFORMS 7c | The 10-barrel paired comparisons need test assumptions stated (covered by sub-question 3) | W | now |
| 13 | TRIPOD+AI 18c–f | Protocols exist but are not in a public registry. Data and code sharing are not stated in manuscript form. Funding and conflicts statements are missing. | C to W | now |
| 14 | TRIPOD+AI (all others) | Clinical items (patients, fairness, PPI) do not apply. Say in the paper that REFORMS is the primary checklist and why. | C | now |
| 15 | NeurIPS Q16 | Only relevant at an ML venue. AI subagents were used for code *and* critique, so this counts as non-standard use and should be declared. | C | now |

### Gaps
- I could not open the *Science Advances* version of REFORMS (HTTP 403), so I relied on arXiv v2. Item wording may differ slightly in the published version.
- I could not open the full TRIPOD+AI Table 2 or its sample-size, missing-data and updating items.
- I did not open the ICML 2026 reproducibility checklist, so ICML-specific requirements are not covered.
- I did not verify inside the protocol files whether prior predictive checks were run for Studies 2b, 2c and 3. Gap 3 says only that no dedicated field or report was found.

---

## Q2. Preregistering analyses of data already seen: templates, and is "POST HOC" plus hashing enough?

### Takeaway
No. The accepted template for secondary-data preregistration (van den Akker et al. 2021) requires:
- per-author data-access dates;
- a list of prior uses of the data;
- an explicit prior-knowledge statement;
- a smallest effect of interest and a power or precision statement;
- plans for assumption violations and robustness;
- a clearly separate exploratory section.

Weston et al. 2019 add tools that reduce bias rather than just disclose it: data-blind analysis, holdout data, coordinated analysis across independent data sets, stricter alpha, and reproducibility checks.

A local hash proves only that the file has not changed. It does not prove when the file was written to anyone outside the project, and it says nothing about what the analyst already knew.

### Cited Findings

**van den Akker et al. 2021 template**
- Citation: van den Akker, Weston, Campbell, … Bakker. *Preregistration of secondary data analysis: A template and tutorial*, Meta-Psychology 5, DOI 10.15626/MP.2020.2625. Its stated motivation is that "hypotheses and analyses may be biased by their prior knowledge of the data". Source: [Meta-Psychology](https://open.lnu.se/index.php/metapsychology/article/view/2625) [FT, PDF extracted].
- It has 25 questions, including:
  - Q8: date of download and/or access **for each author**, saying whether metadata or actual data were seen;
  - Q17: all prior publications and analyses using the data set;
  - Q18: prior knowledge relevant to the analysis, including indirect knowledge from papers;
  - Q20: predicted or smallest effect size of interest;
  - Q21: power or the accuracy obtainable;
  - Q22: inference criteria;
  - Q23: what to do if assumptions fail or models do not converge;
  - Q24: robustness decisions, including split/hold-out samples and cross-validation;
  - Q25: exploratory analyses under a clearly separated heading.
  Source: [van den Akker et al. 2021, PDF](https://open.lnu.se/index.php/metapsychology/article/view/2625/2508) [FT].
- The tutorial concedes that researchers may hold unconscious prior knowledge. It recommends revisiting previous work to surface that knowledge, and ends with a formal promise that the answers are truthful. It points to data blinding (Dutilh, Sarafoglou & Wagenmakers 2019, DOI 10.1007/s11229-019-02456-7) as a method; that paper was not opened. Source: [van den Akker et al. 2021](https://open.lnu.se/index.php/metapsychology/article/view/2625/2508) [FT].
- In the template, prior knowledge "does not preclude a confirmatory analysis" but must be reported transparently. Source: [van den Akker et al. 2021, Q18 guidance](https://open.lnu.se/index.php/metapsychology/article/view/2625/2508) [FT].

**Weston et al. 2019**
- Citation: Weston, Ritchie, Rohrer & Przybylski, *Recommendations for Increasing the Transparency of Analysis of Preexisting Data Sets*, AMPPS 2(3):214–227, DOI 10.1177/2515245919848684.
- Recommendations: preregister secondary analyses; disclose all relevant prior analyses, including unpublished ones; preregister robustness checks; use multiverse or specification-curve analysis.
- Its Table 1 lists further tools: data-blind analysis (make decisions on altered data, then run on the real data); cross-validation and holdout data; adjusted alpha (for example .005); coordinated multi-cohort analysis; and exploratory analysis without p-values.
- It also calls for systematic reproducibility checks by journal statistical editors.
- Source: [PMC7079740](https://pmc.ncbi.nlm.nih.gov/articles/PMC7079740) [FT-tool, first 100k characters].

### Inferences: per-standard gap list for this project

| # | Item | Gap | Severity | Fix |
|---|---|---|---|---|
| 16 | van den Akker Q8, Q17, Q18 | Protocols label the work "post hoc" but do not list what had been seen. For example, which barrels and Eaks series were plotted or fitted before each protocol, and which earlier studies (1, 2, 2b, P0…) used the same 10 barrels. That record is what lets a reviewer judge how much the hash protects. | **B** for any claim called "preregistered" | now: add a prior-knowledge annex to each protocol going forward, and a retrospective table for past studies labelled as written after the fact |
| 17 | van den Akker Q20–Q21 | No smallest effect of interest and no power or precision statement for the 10-barrel comparisons. The README concedes that an MDE has not been computed. | W, and B for "no difference" claims | now |
| 18 | Timestamping | Hashes live in the student's own repo, private on GitHub. A reviewer cannot verify the timing independently. OSF registrations give a public, frozen timestamp (van den Akker's own supplement sits on OSF). | W | now: register future protocols on OSF, or at least on a public GitHub release or Zenodo DOI, before scoring. Past ones stay as they are. |
| 19 | Weston Table 1: holdout / coordinated analysis | Everything rests on 10 barrels from one study, used repeatedly across ~15 analyses. Eaks 1978/1983 are the only external data, and both have now been seen. There is no untouched holdout left for Hass. | **B** for confirmatory claims; none for exploratory framing | data: a new digitised dataset kept unopened, ideally digitised and held by someone else until the protocol is registered |
| 20 | Weston: data-blind analysis | Not used. It is feasible now: an independent person (teacher, mentor) could shuffle or offset barrel labels and outcomes, the pipeline and thresholds would be fixed on the altered data, and then unblinded once. | W | now (needs a human helper) |
| 21 | Weston: reproducibility check | No one outside the student and Claude has rerun the code | W | now (needs a human) |

### Gaps
- I did not open OSF's own "Preregistration in Social Psychology" or "OSF Prereg" template pages, or the Registered Reports criteria (Center for Open Science). The claim that Registered Reports are impossible here, because Stage 1 must come before results, is therefore inference only.
- I did not open Dutilh et al. 2019 (blinding) or Simonsohn et al. (specification curve). Both are cited here only through van den Akker and Weston.

---

## Q3. Multiplicity and forking paths across ~15 studies

### Takeaway
Gelman & Loken's point applies with full force. Even with a hashed protocol per study, the choice of *which* study to run next was made after seeing the previous study's result on the same 10 barrels. The relevant multiple-comparisons family is therefore the whole programme, not each study.

Reviewers will expect three things:
1. one pre-specified confirmatory family (or none, with everything labelled exploratory);
2. a table of every analysis run on these data;
3. either a multiverse or specification-curve summary or a multilevel treatment, rather than per-study Holm alone.

### Cited Findings
- **Gelman & Loken (2013).** Multiple comparisons arise "even in settings where researchers perform only a single analysis", because analysis details are contingent on data. Source: [Gelman & Loken, 14 Nov 2013, abstract](https://sites.stat.columbia.edu/gelman/research/unpublished/p_hacking.pdf) [FT].
- **Their remedies:**
  - preregistered replication (an exploratory study followed by a purely confirmatory one with its own protocol);
  - where new data are hard to get, "analyze all relevant comparisons", for example with multilevel modelling;
  - a sharper distinction between exploratory and confirmatory analysis (de Groot, Tukey).
  Source: [Gelman & Loken 2013, §4.3–4.4](https://sites.stat.columbia.edu/gelman/research/unpublished/p_hacking.pdf) [FT].
- **Gelman et al. 2020.** The iterative workflow is a post-selection inference problem. Had the data differed, the analyst would have stopped at a different model. Source: [arXiv:2011.01808, §12](https://arxiv.org/abs/2011.01808) [FT].
- **Weston et al. 2019.** Recommends multiverse or specification-curve analysis and adjusted alpha for secondary data. Source: [PMC7079740](https://pmc.ncbi.nlm.nih.gov/articles/PMC7079740) [FT-tool].
- **REFORMS 5d.** Selecting among many models evaluated on the same holdout is over-optimistic. Source: [arXiv:2308.07832](https://arxiv.org/abs/2308.07832) [FT].

### Inferences: gaps
| # | Gap | Severity | Fix |
|---|---|---|---|
| 22 | There is no programme-level analysis ledger listing every model, sampler, forecaster and threshold applied to the 10 barrels and the Eaks series, with dates and outcomes. The README is organised by study, and failed or abandoned runs are scattered. | B, because reviewers cannot judge the forking paths without it | now |
| 23 | There is no pre-declared confirmatory family. Within-study Holm (P1) and stated non-correction (P1 amendment) are fine, but the paper must say which one or two hypotheses are confirmatory. | B | now. The honest option is probably "none on the Hass barrels; everything exploratory". Any future test on unseen data is the confirmatory family. |
| 24 | Headline comparisons (mechanistic vs conformal GP: 3i, 3m, P0) are re-scored versions of the same question on the same barrels. Report them as one specification curve, with every variant's interval-score difference on one plot, instead of picking the leak-free one. | W | now (cheap: results already exist) |
| 25 | Avoid p-values and "significance" language in post hoc studies; report effect sizes with intervals (Weston: exploratory analyses without p-values) | C to W | now |

### Gaps
- I found no source that sets a specific correction rule for a sequential programme of about 15 preregistered studies on one data set. The recommendations above are a synthesis of Gelman & Loken, Weston and REFORMS, not a quoted standard.

---

## Q4. Journal and publisher policies on AI-generated code and text; student authorship

### Takeaway
All the policies opened agree on four points:
- AI cannot be an author;
- humans are fully accountable;
- use must be disclosed;
- confidential manuscripts must not be fed to AI by reviewers.

Elsevier (June 2026) distinguishes writing help, which goes in an AI declaration before the references, from AI used in **research design, data analysis or code**, which goes in the **Methods**, naming tool, version and developer.

This project's use of AI is substantive: AI wrote the code, the protocols' text, the critiques and much of the reports. Its disclosure therefore needs a Methods-level account of what the AI did and what the human checked, not just labels on files.

### Cited Findings
- **ICMJE "Use of AI by Authors" (Section V.A, © 2026).**
  - Disclose AI use at submission "in both the cover letter and the submitted work".
  - Chatbots "should not be listed as authors".
  - Humans are responsible for reviewing AI output.
  - AI-generated material may not be cited as a primary source.
  - Nondisclosure may be treated as misconduct.
  - Source: [ICMJE](https://www.icmje.org/recommendations/browse/artificial-intelligence/ai-use-by-authors.html) [FT-tool].
- **Elsevier generative-AI policy (updated June 2026).**
  - An AI declaration goes immediately before the references, naming the tool and purpose and confirming human review and responsibility.
  - AI used in research design, methods, data analysis or code development must instead be described in Methods, with tool, version and developer.
  - AI cannot be an author.
  - Data visualisations are allowed only if derived reproducibly from the data.
  - Reviewers must not upload manuscripts to AI tools.
  - Source: [Elsevier](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals) [FT-tool].
- **Springer Nature (top-level editorial policy page).** AI use must be "responsible, transparent, and with appropriate human oversight", and "human accountability cannot be transferred to AI systems". The specific authorship and Methods rules sit on sub-pages that I could not open; the Nature Portfolio AI page redirected to a login. Source: [Springer Nature editorial policies](https://www.springernature.com/gp/policies/editorial-policies) [FT-tool, top level only].
- **NeurIPS 2026.** LLM use must be declared when it is a core or non-standard part of the method. Writing-only use is exempt. Source: [NeurIPS checklist](https://neurips.cc/public/guides/PaperChecklist) [FT-tool].

### Inferences: gaps
| # | Gap | Severity | Fix |
|---|---|---|---|
| 26 | No manuscript-ready AI statement exists. It needs a Methods paragraph saying, for each stage, what the AI did: code, protocol drafting, critique, figures, literature search, writing. It also needs to say what the student personally verified (which tests, which reruns, which equations checked against Gwanpua 2018), the model name and version, and dates. A short declaration before the references covers the writing help. | **B**: nondisclosure can count as misconduct under ICMJE | now |
| 27 | Accountability. Journals require that a human author can take responsibility for all content. A reviewer will ask whether the student can explain and defend the HMC, NPE and conformal code. | B in practice (oral/viva-style questions, or rejection) | now: a student-written methods walk-through, and a human co-author or mentor who has checked the code |
| 28 | AI-generated figures: plots are produced by AI-written code. Under Elsevier these are allowed only if reproducible from data. That links back to gap 1 (reproduction script). | W | now |

### Gaps
- I could not open the *Science* journals' editorial policy (HTTP 403) or Springer Nature's sub-page on AI in manuscript preparation.
- I found and opened no policy specific to **high-school student authors**. ICMJE authorship criteria apply regardless of age, but I did not open the ICMJE authorship-criteria page in this pass. Student venues (ISEF and similar) have their own rules; the project dropped ISEF on 4 Dec.

---

## Q5. Do "two independent critiques by AI subagents" count as review?

### Takeaway
No standard opened treats AI critique as peer review or as an independent analyst. The policies stress human accountability, and Elsevier forbids reviewers from using AI on manuscripts, so describing the critiques as "independent review" would be misleading.

They should be called something like "internal adversarial audit by AI agents (same model family as the code author)". They should be supplemented by at least one human with domain or statistical expertise, for example a reproducibility check (Weston) or a data-blinded analysis.

### Cited Findings
- Weston et al. recommend "systematic reproducibility checks" by journal statistical editors and testing key findings in independent data sets. Their emphasis is human, external verification. Source: [PMC7079740](https://pmc.ncbi.nlm.nih.gov/articles/PMC7079740) [FT-tool].
- ICMJE: humans must review and edit AI output, which "may be incorrect, incomplete, or biased". Source: [ICMJE](https://www.icmje.org/recommendations/browse/artificial-intelligence/ai-use-by-authors.html) [FT-tool].
- Elsevier: in peer review, AI may only play "a supportive role" with private tools, and the human reviewer stays responsible. Source: [Elsevier](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals) [FT-tool].
- Springer Nature: "human accountability cannot be transferred to AI systems". Source: [Springer Nature](https://www.springernature.com/gp/policies/editorial-policies) [FT-tool].

### Inferences: gaps
| # | Gap | Severity | Fix |
|---|---|---|---|
| 29 | `reports/Research-standard checklist (2026-12-01).md` marks "Independent review ✅", and the README says "Double independent critique". The critics are the same model family as the code author, with shared blind spots (correlated errors). That is not independence in the meta-science sense. | W, and B if a paper claims "independent review" | now: rename to "AI adversarial audit" in manuscript text (file history and old ledgers stay as they are) |
| 30 | No human expert has reviewed any study. Candidates: a postharvest physiologist for the mechanism and data, and a statistician for HMC/NPE/conformal. | **B** for journal submission in practice | now (needs a person, not data). The cheapest form is a code-rerun reproducibility check plus a 1-hour methods review. |
| 31 | The AI audits are useful evidence of process. Report them as a supplement (prompts, findings, what was fixed), which turns them into transparent internal QA. | C | now |

### Gaps
- I found and opened no published meta-science paper or policy that specifically evaluates **LLM agents as internal reviewers of research code** or rates their validity. This is a real gap in what I could verify, not evidence that such papers do not exist. No search was run for it within this pass's tool budget.

---

## Summary ranking (for the report writer)

**Blocks peer review** (all fixable now except 9 and 19):
- 1: reproduction package with archived DOI;
- 16: prior-knowledge and data-access annex;
- 22: programme-level analysis ledger;
- 23: declared confirmatory family, or "all exploratory";
- 26: Methods-level AI disclosure;
- 27 and 30: human accountability and human expert review;
- 9 and 19: external validity and an untouched holdout (**need new data**);
- 17: SESOI and MDE before any "no difference" claim.

**Weakens:**
- 2: compute log;
- 3–5: prior predictive checks, prior sensitivity, ESS and R-hat tables;
- 6: ROPE or equivalence margins;
- 7: folk-theorem model simplification before a new sampler;
- 8 and 24: multiverse or specification curve;
- 10: constraints on generality;
- 11: data quality and preprocessing flow;
- 18: public timestamped registry;
- 20: data-blind analysis;
- 21: external reproducibility check;
- 28: figure reproducibility;
- 29: renaming AI review.

**Cosmetic:**
- 13–15: TRIPOD+AI open-science statements, saying why REFORMS is primary, and NeurIPS LLM declaration;
- 25: no p-values in post hoc work;
- 31: AI audit supplement.
