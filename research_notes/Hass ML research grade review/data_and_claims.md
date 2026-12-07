# Data, external validity and what can be claimed (sub-question 5)

AI-written research notes (Claude), 7 Dec 2026. Verification levels: **full text** = page opened and the passage read; **abstract/metadata** = only abstract, Crossref/DataCite record or search snippet seen; **project file** = read in this repository. Pages that returned 403 or a login redirect are listed under Gaps, not cited as read.

Project context read first: `docs/hass_research_grade_brief.md`, `reports/SUMMARY.md`, `model/hass_direct_ml/data_eaks1978/README.md`, `reports/Tomato cultivar ethylene datasets.md`, `reports/Hass ML methods audit.md`, the AC `EXTRACTION_SPEC.md` (branch `ailsa-craig-tomato`), and the Hass lead lists in the `.worktrees/fixes` checkout (`model/Hass_Avocado_ML_End_to_End_2026_11_15/data/external_candidates/candidate_leads*.csv`, `data/reviewed/external_hass_storage_digitized.csv`).

## 1. Digitisation-error standards: how credible are digitised curves, and how should the error be carried?

### Takeaway
Published validation studies show that software digitisation by trained **human** coders is highly reliable (inter-coder r ≈ .99+, ICC > .95). However, they validate point values, not derived model parameters, and none used AI coders. The project's A/B double digitisation (mean |A−B| 1.5, max 9.2 µL/kg/h over 40 points) meets the spirit of these standards. It still needs three things: (a) a human-read subset, (b) explicit propagation of the A–B spread into the likelihood or a refit on A and B separately, and (c) separating digitisation error from the larger source errors in the paper itself.

### Cited findings
- Drevon, Fursa & Malcolm (2017), *Behavior Modification* 41(2):323–339, doi:10.1177/0145445516673998. Two coders used WebPlotDigitizer to extract 3,596 points from 168 series in 36 graphs across 18 studies, with "high levels of intercoder reliability and validity". [Search abstract](https://www.ncbi.nlm.nih.gov/pubmed/27760807); bibliographic data from [Crossref](https://api.crossref.org/works?filter=doi:10.1177/0145445516673998) (metadata). Crossref gives the issue year as 2017 and the online year as 2016.
- Aydin & Yassikaya's Table 1 gives Drevon's figures: reliability r = .999 (3,596 points) and validity r = .989 (139 Tau-U values) — [Aydin & Yassikaya 2021/2022, *Perspectives on Behavior Science* 45:239–257, doi:10.1007/s40614-021-00284-0, PMC8894524](https://pmc.ncbi.nlm.nih.gov/articles/PMC8894524) (full text; secondary report of Drevon).
- Earlier digitiser validations in that same table:
  - Shadish 2009 (UnGraph): r = .999 reliability, .959 validity.
  - Rakap 2016 (UnGraph, GraphClick, DigitizeIt): r = .999 reliability, .988–.995 validity.
  - Boyle 2013 and Flower 2016 (GraphClick, DataThief): r = .994–.999.
  - Moeyaert 2016 (four tools including WebPlotDigitizer): 94–96% coder consistency, concordance ρc = .982.
  - Source: [Aydin & Yassikaya](https://pmc.ncbi.nlm.nih.gov/articles/PMC8894524) (full text).
- Aydin & Yassikaya's own PlotDigitizer study:
  - 6,000+ points; data-value Pearson r = .999 for both inter- and intra-coder comparisons.
  - About 99% of data points counted correctly.
  - The agreement on derived effect sizes was lower: r = .81–.95 between coders when decimals were kept.
  - They recommend two (or more) coders, coder training, re-checking digitised values against the graph, marking the exact centre of each marker, and sharing raw digitised data openly.
  - Source: [PMC8894524](https://pmc.ncbi.nlm.nih.gov/articles/PMC8894524) (full text).
- Burda, O'Connor, Webber, Redmond & Perdue (2017), "Estimating data from figures with a Web-based program: Considerations for a systematic review", *Research Synthesis Methods* 8:258–262, doi:10.1002/jrsm.1232 ([Crossref metadata](https://api.crossref.org/works?filter=doi:10.1002/jrsm.1232)).
  - Participants used WebPlotDigitizer on 2 figures. ICC was > 0.95 for both, with wider percentage differences for the continuous outcome than for the event rate.
  - The authors advise transparency about figure-derived data and **sensitivity analyses** on the pooled results.
  - [PubMed record 28268241](https://pubmed.ncbi.nlm.nih.gov/28268241) (abstract via search snippet only; the PubMed page itself failed to load).
- Jeličić Kadić et al. (2016, *J Clin Epidemiol*) found software extraction faster and more reliable between raters than manual estimation. Seen as a search snippet only, citation not opened: treat as unverified.
- Project status (project file, `model/hass_direct_ml/data_eaks1978/README.md`):
  - Eaks 1978 was digitised twice: A by Claude, and B by "an independent agent that did not see A".
  - Mean |A−B| is 1.5 µL/kg/h, with a maximum of 9.2 at stacked markers (25 °C, day 6). No point breaks the 25 µL/kg/h re-read limit.
  - The final value is the mean of A and B.
  - Scan resolution limits near-zero values to about ±2–3 µL/kg/h.
  - The paper itself is internally inconsistent: Fig. 2 shows a 35 °C peak of about 32, while Fig. 3 shows about 15.
  - The gas-volume convention and the fruit count per point are not stated.
- Planned AC extraction protocol (project file, `EXTRACTION_SPEC.md` on `ailsa-craig-tomato`):
  - at least 2 labelled ticks per axis, with a check for log axes;
  - marker-centre location by stated method;
  - overlay QA images;
  - tolerance taken as half a marker width or as the deviation between two passes;
  - a cross-check against numbers quoted in the text.

### Inferences
- **The validation literature does not cover the project's AI coders.** All the validation studies above used trained human coders on behavioural single-case graphs, with linear axes and sparse markers. Both project digitisers are AI agents, probably the same underlying model, so "independent" is weaker than two humans.
  - A reviewer will ask for a **human-digitised subset**, for example the student reading 20–30% of points blind with WebPlotDigitizer, with agreement (ICC or Bland–Altman limits) reported against A and B.
  - Student-venue rules make this mandatory anyway: ISEF and STS list "Use AI to collect data" as never acceptable (§4).
- **Point agreement is not parameter agreement.** Point-level r ≈ .999 did not guarantee agreement on derived quantities (effect-size r fell to .81–.95 in Aydin & Yassikaya). The project should therefore report the effect of digitisation on its actual estimands (θ, forecast scores), not only on point agreement.
- **A defensible way to carry the error forward:**
  1. **Per-point error.** With two independent reads, |A−B|/√2 estimates the SD of a single read, and |A−B|/2 the SE of their mean. Add σ_dig² to the observation variance in the likelihood, or use a floor such as max(|A−B|/2, half a marker width).
  2. **Sensitivity refits.** Refit or rescore on A alone and on B alone, in the Burda sense. The headline should not change; if it does, say so.
  3. **Near-zero values.** Treat readings below the scan floor (about 2–3 µL/kg/h for Eaks 1978) as **left-censored**, not as exact values on a log scale.
  4. **Source error is a separate term.** Unstated volume convention, unknown n, and the Fig. 2 vs Fig. 3 inconsistency are source error, not digitisation error. Report them separately; they are probably larger than the reading error.
  5. **Calibration error.** Report the tick-to-pixel fit residual for each axis.
- The Eaks 1978 A–B spread (mean 1.5 against peaks of about 100–360 µL/kg/h) is small relative to the signal, well under 3% of the peak. It is therefore unlikely to explain Study 2c's 1.3 log-unit miss on Eaks 1983. That is an inference: 2c used Eaks 1983, whose A/B statistics I did not re-read.

### Gaps
- I found no validation study of digitisation for **physiological time-series figures** (ethylene or respiration curves, log axes, overlapping markers with error bars), and none of **LLM- or AI-agent digitisation**. Searches used: "Drevon Fursa Malcolm 2017 intercoder reliability validity WebPlotDigitizer" and "Burda Holmer Norris 2017 estimating data from figures web-based program systematic review". The relevant hits were behavioural or clinical. An arXiv item, "PlotGround: grounding plot digitization in real scientific figures" (arXiv 2610.06825), appeared in results but was **not opened**: worth checking as a possible AI-digitisation benchmark.
- **Burda authors.** The brief's "Burda, Holmer, Norris" attribution is not supported. Crossref lists Burda, O'Connor, Webber, Redmond and Perdue.
- **No formal acceptance threshold.** No source gave a formal threshold for inter-coder agreement in meta-analysis; Aydin & Yassikaya say they set none. The project's 25 µL/kg/h re-read limit is its own choice and should be described as such.

## 2. New public or digitisable Hass and Ailsa Craig ethylene/respiration time series

### Takeaway
My searches found **no new primary Hass ethylene time series in any data repository**. The digitisable Hass leads are almost all already listed in the project's lead files, mostly classified as out of domain.

The one lead worth upgrading is **Castellanos et al. 2016**: Hass ethylene and respiration at 6, 10, 17 and 24 °C, which could give a temperature holdout. Its authors are now verified via Crossref, but its full text is still unopened.

For Ailsa Craig, the existing 31-dataset inventory remains the frontier; no new repository deposit was found.

### Status of leads already in the project (not new; listed so they are not re-searched)
- **Hass, already used.**
  - Gwanpua 2018: 10 barrels.
  - Eaks 1978: digitised A/B.
  - Eaks 1983: digitised.
  - Xavier 2024, Cranfield (Landahl & Terry), Mena-Chacón 2025.
  - Source: project file `model/hass_meta/hass_registry.csv` and SUMMARY.
- **Hass, digitised in the `fixes` worktree but not in the current registry.** Blakey 2011, Mare 2002, Meir 1997 (5 and 7 °C, 3–6 wk), Ruiz-Aracil 2024 (control, 5 °C, 0–35 d) and Zauberman 1973. Source: project file `.worktrees/fixes/.../data/reviewed/external_hass_storage_digitized.csv`.
- **Hass leads L01–L20 and R2-01 to R2-05** (project file `candidate_leads*.csv`).
  - Classed **C_out_of_domain**: Vo 2020, Adato & Gazit 1974, Rosas Flores 2016, Olivares 2022, Ruiz-Aracil 2024, Zauberman 1973, Starrett 1991, Chen 2017, Pesis 2002, Kanellis 1989.
  - Classed **D_incompatible**: Hofman 1995 and 2001, Eaks 1966, Ochoa-Ascencio 2009, Vuthapanich 1995, Faubion 1992, the Mendeley Colombian dataset.
  - Classed **E_unverified**: Meyer 2010, Hershkovitz 2010, Arpaia 2018, Sonawane 2024, Guenther 2025, the 2024 on-tree paper, Castellanos 2016 (R2-04), and the UFV 2024 thesis.
- **Tomato.** The AC, Micro-Tom, Momotaro and other inventories are in `reports/Tomato cultivar ethylene datasets.md`: 31 AC datasets from 27 papers and about 14 labs. The only numeric AC deposit is the Dryad SlGT31 file (doi:10.5061/dryad.vdncjsz18; B, B+4, B+7). That report is the project file; I did not re-open it.

### Cited findings (new or status changes)
- **Castellanos, Mendoza, Gavara & Herrera (2016)**, "Respiration and ethylene generation modeling of 'Hass' avocado and feijoa fruits and application in modified atmosphere packaging", *Int. J. Food Properties* 20:333–349, doi:10.1080/10942912.2016.1160921.
  - Authors, journal, volume and pages verified via [Crossref](https://api.crossref.org/works?filter=doi:10.1080/10942912.2016.1160921) (metadata).
  - Design from search snippets (abstract level): temperature-controlled cabinets at **6, 10, 17 and 24 °C**; ethylene about 3.11 cm³/kg/d at 24 °C; rates at 6 °C up to 6× lower; respiration peak at days 4–5 at 23 °C. [T&F page](https://www.tandfonline.com/doi/full/10.1080/10942912.2016.1160921) returned 403.
  - **Status change:** lead R2-04's authors are now verified. It is the only lead found with Hass ethylene **and** respiration at ≥4 constant temperatures spanning Gwanpua's 5–20 °C range.
- **Ruiz-Aracil et al. (2024)**, *Foods* 13(16):2485, doi:10.3390/foods13162485 ([PMC11354002](https://pmc.ncbi.nlm.nih.gov/articles/PMC11354002/), full text).
  - Hass from Granada, Spain, held at 5 °C and 90% RH for 35 d, then 5 d at 20 °C.
  - 5 fruit per jar, n = 3 replicates; ethylene in nL/g/h and respiration in mg CO₂/kg/h, Fig. 2 (mean ± SE).
  - The control ethylene peaks at day 7 and the respiration rise comes at day 14.
  - Data statement: "included in the article/Supplementary Material" (no numeric deposit).
  - Already digitised in the `fixes` worktree.
- **Olivares et al. (2022)**, *Plants* 11(13):1781, doi:10.3390/plants11131781 ([PMC9269533](https://pmc.ncbi.nlm.nih.gov/articles/PMC9269533/), full text).
  - Hass from Cabildo, Chile, 2017/18 and 2018/19 seasons; 5 °C for 35 d, then 20 °C.
  - Control ethylene (µL/kg/h) and respiration (mL CO₂/kg/h) only at days 0, 7, 14 and 21 (Fig. 3) and after 35 d (Fig. 2); 10 fruit per treatment.
  - "Data sharing is not applicable"; supplementary Tables S1–S9 hold transcriptomic and qPCR data.
  - Sparse: suits a "Support" label, not a core curve.
- **Zenodo/DataCite sweep** (queries "avocado ethylene" on the [Zenodo API](https://zenodo.org/api/records?q=avocado%20ethylene&size=25) and "avocado AND (ethylene OR respiration)" on the [DataCite API](https://api.datacite.org/dois?query=avocado%20AND%20(ethylene%20OR%20respiration)&page[size]=40); metadata level, first ~100k characters read).
  - It returned a cluster of records deposited 3–6 Dec 2026, typed as "journal article" rather than dataset, each paired with a duplicate DOI. Titles include:
    - "Nine weeks of 'Hass' in controlled atmosphere…" (10.5281/zenodo.24830078);
    - "The climacteric transit of 'Hass' at 20 °C…" (10.5281/zenodo.24830043);
    - "The same 'Hass', from 34.17 to 125.34 mL of CO₂/kg·h…" (10.5281/zenodo.24830022);
    - "Hass: the ethylene dose at destination is decided by dry matter" (10.5281/zenodo.24910052);
    - a "dataset" table from Mena-Chacón 2025 (10.5281/zenodo.24809444).
  - These look like **secondary re-narrations of published studies** (one retells Biale et al. 1954 Fuerte respiration), not primary measurements. No primary Hass ethylene time-series dataset was found.
- **Dryad API** search "tomato ethylene Ailsa Craig" returned 0 records ([Dryad API](https://datadryad.org/api/v2/search?q=tomato%20ethylene%20Ailsa%20Craig&per_page=30)). The known SlGT31 deposit was not returned either, so this API query is a **weak negative** (probably the query syntax), not proof of absence.

### Inferences
- **Highest-value new Hass target: Castellanos 2016.** If its figures show daily ethylene at 6/10/17/24 °C, it is a different country (Colombia), lab and assay, inside the 5–20 °C domain. That allows a **temperature-and-lab holdout** for the Gwanpua temperature terms that Eaks 1978 (20–40 °C, outside the domain at 35–40 °C) cannot give.
  - Open it before any protocol is written. Hash the protocol before digitising, since viewing the curves counts as seeing the data.
- **The Zenodo cluster should not be cited as data.** Use the underlying primary papers only. Several of these records are AI-style retellings of unclear authorship; the report writer should label them untrusted.
- **Cold-then-warm leads are not lost causes.** Ruiz-Aracil, Olivares, Meir and Blakey were classed out of domain because the stepped temperature histories need the model's chilling and transfer behaviour. Gwanpua's model is temperature-driven, so they can serve as an out-of-domain stress test (as P1b did for 35–40 °C), but never as calibration data.
- **Unseen data could come from authors.** A route to truly unseen data without new experiments is to **request raw data from authors**: Gwanpua/East at Massey, Castellanos/Herrera, Ruiz-Aracil/Guillén (the Foods paper names a contact). The forecasts would be frozen and hashed **before** the files are opened. Sending such a request is a message on the student's behalf and needs the student's OK.

### Gaps
- **Searches without new primary datasets:**
  - "Hass avocado ethylene production respiration temperature dataset Mendeley Data OR Zenodo OR Dryad" (extended);
  - "Hass avocado ethylene production days storage temperature 5 10 15 20 °C table respiration rate climacteric peak" (extended);
  - "Hass avocado ethylene production ripening 20 °C daily measurements 1-MCP control figure open access Postharvest Biology Technology" (extended);
  - the Zenodo and DataCite API queries above.
- **Not searched:** Mendeley Data (blocked on this network per SUMMARY), figshare, Google Scholar and OpenAlex full sweeps. The run hit its tool budget first.
- **Tomato not re-searched.** No new tomato (AC) series was searched beyond the Dryad query, because the existing 31-dataset report is extensive. The most useful AC extension would be **multi-temperature AC series**, which none of the listed AC rows has (all are 20–25 °C or room temperature). Leaving them out was a budget choice; it is not evidence that they do not exist.
- **Castellanos full text** is not verified: figure resolution, sampling days and n are unknown.

## 3. How to phrase exploratory vs confirmatory claims from small published datasets

### Takeaway
Once data have been seen, by the student, an earlier phase, or an AI agent's memory, a test on them is postdiction. Postdiction can be reported honestly, with what was known stated explicitly, but not as confirmation. With 10 barrels from one study, every Hass ethylene-module claim is at best **within-study, exploratory or calibration-level**. Eaks 1978/1983 can support only "**external but previously viewed**" checks.

### Cited findings
- Nosek, Ebersole, DeHaven & Mellor (2018), "The preregistration revolution", *PNAS* 115(11):2600–2606, doi:10.1073/pnas.1708274114 ([PMC5856500](https://pmc.ncbi.nlm.nih.gov/articles/PMC5856500/), full text):
  - "postdiction is characterized by the use of data to generate hypotheses about why something occurred"; in prediction, data "confront the possibility that the prediction is wrong."
  - Using the same data to generate and evaluate a hypothesis is circular, and "Mistaking postdiction as prediction underestimates the uncertainty of outcomes."
  - "'Pure' preregistration is still possible if no one has observed the data." Once data are observed there are "inevitable risks for blinding". The remedy is to register the plan and report transparently what was and was not known about the data in advance.
  - Deviations do not necessarily invalidate a test if they are reported with reasons. All outcomes of the plan must be reported to avoid selective reporting. P values keep their meaning only when testing predictions.
  - Exploratory work can generate predictions for later tests, for example by exploring one part of a split dataset and testing the preregistered holdout.
- Project facts relevant to "already seen" (project files):
  - The Eaks 1978 README says these figures "were viewed in an earlier phase (research_phase_3)".
  - The methods audit recommends a prior-knowledge field "per author, including AI agents".
  - SUMMARY states "No external Hass result is confirmatory yet".

### Inferences
- **Suggested claim ladder** (from strongest to weakest wording):
  1. **Confirmatory**: frozen prediction, data never observed by anyone on the team or an AI agent, test fixed in advance. Currently **none** for the Hass ethylene module. H1 colour came closest but is sensitive to an unregistered day-0.
  2. **Preregistered test on previously viewed external data**: Study 2c on Eaks 1983 and P1 on Eaks 1978. Wording: "a preregistered check on published data the team had previously viewed; not confirmatory."
  3. **Fold-honest within-study evaluation**: leave-one-barrel-out on 10 Gwanpua barrels, leave-one-lab-out on AC. Wording: "out-of-sample within one study / across labs on the same cultivar; n = 10 barrels, effectively one harvest".
  4. **Post hoc / exploratory**: P0, 3i and 3m decompositions. Wording: "post hoc; hypothesis-generating".
  5. **Calibration only**: fits to all barrels. Wording: "the model can reproduce…", never "validated".
- **Verbs to use and avoid.** Use "was not falsified", "consistent with", "did not beat", "no difference shown (not equivalence)" and "on this one study". Avoid "validated", "generalises", "outperforms" and "first", unless an equivalence or non-inferiority margin was preregistered.
- **Unit of analysis.** State it in every abstract: barrels (10), studies (2–3), labs (AC about 14), not curves or points. The "300 fruit counted as 900" withdrawal shows why.
- **Disclose prior knowledge, including AI.** Every protocol should carry a prior-knowledge statement covering AI agents' memory files. The AI agents have seen every dataset, so for this project "unseen" practically means data obtained after the protocol hash.

### Gaps
- I did not open Wagenmakers et al. 2012 or the secondary-data preregistration templates (Weston et al. 2019; van den Akker et al.); the standards researcher covers them.
- I found no postharvest-specific guidance on exploratory/confirmatory labelling.

## 4. What postharvest journals and student science venues expect

### Takeaway
The Elsevier journals (Postharvest Biology and Technology, Computers and Electronics in Agriculture, Food Research International) require an AI declaration, and AI-written code must be described in detail in Methods. I could not open their author guides for modelling or validation rules.

The student venues are the binding constraint. ISEF and Regeneron STS allow AI-written code **only with explicit marking and prompt logs**, and forbid AI writing the report or conclusions, or "collecting data". JEI forbids AI for analysis or modelling and does not accept modelling-only work without supporting experiments. The project's current AI-written reports, AI-run analyses and AI digitisation would **not be admissible as-is** at JEI or STS, and would need restructuring for ISEF.

### Cited findings
- **Elsevier generative-AI policy** (applies to PBT, COMPAG and FRI, all Elsevier) — [Elsevier policy page](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals) (full text):
  - AI used in preparing the manuscript goes in a separate published AI declaration naming the tool, its purpose and the extent of human oversight.
  - AI cannot be an author.
  - AI used in the research process goes in Methods, and AI-assisted code "should [be] declare[d] … in detail in the Methods section", held to the same validity and reproducibility standards.
  - Data plots must be reproducibly derived from the data.
  - AI must not create or alter primary research images.
- **Regeneron ISEF / Society for Science "Use of generative AI to support a research project" table** (Oct 2025; also reproduced as Appendix 4 of the STS 2027 rules) — [PDF](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2026/Rules/Generative-AI-Use-Table.pdf) (full text, extracted locally):
  - "Use AI to write initial code for your project": acceptable "only with explicit citation stating which portions of the code were AI generated and with a log of the prompts."
  - Using AI to write the research plan, abstract, paper or poster: "Never acceptable. This must be the independent work of the student."
  - "Use AI to produce your conclusions, future steps, etc.": never acceptable.
  - "Use AI to help identify appropriate statistical tests or software tools": acceptable with a prompt log, but "Interpretation of data must be done by the student researcher."
  - "Use AI to collect data and write research plan. Use AI to provide citations": never acceptable. So is an AI starter bibliography.
  - AI summaries of articles are allowed only as a starting point, never reproduced unread.
  - Affiliated fairs may be stricter.
- **Regeneron STS 2027 Official Rules** — [PDF](https://sspcdn.blob.core.windows.net/files/Documents/SEP/STS/2027/Application/Official-Rules.pdf) (full text, extracted locally):
  - Students "may not use generative Artificial Intelligence (AI) to write Regeneron STS application questions, draft the Research Report or generate citations." AI tools for research are "permitted, and should be disclosed and appropriately cited."
  - "Inappropriate use of AI" is grounds for failing to qualify.
  - Studies using data that are "preexisting and publicly available through public databases or published peer-reviewed research are exempt" from pre-approval, but the source must be documented.
  - Entrant and mentor must "delineate the student contribution to the project vs. the work of the lab."
  - Literature reviews and incomplete investigations are ineligible.
  - The 2027 cycle's application deadline was **5 Nov 2026** (already past).
- **Journal of Emerging Investigators**, [academic honesty and AI page](https://emerginginvestigators.org/submissions/academic-honesty-and-ai) (full text):
  - JEI "cannot ethically publish manuscripts that use AI" for reading and analysing prior studies, writing or revising text, creating images, running statistical analysis or modelling, data mining, or citing references. Proofreading for grammar after writing is the exception.
  - Violations can mean withdrawal or bans.
- **JEI** [hypothesis-driven research page](https://emerginginvestigators.org/submissions/hypothesis-driven-research) (full text):
  - Every manuscript must "clearly test a scientific hypothesis", stated as "We hypothesized…" and made before collecting or analysing data.
  - Discovery research on large datasets is out of scope.
  - It does not accept manuscripts that "just introduce, optimize, or compare… a method".
  - Mathematical modelling is accepted only if "it has supporting experiments".
  - Research and hypothesis must be "original to you".

### Inferences
- **Journals: no venue-level barrier.** For an Elsevier postharvest journal, the AI-written code and text are publishable if declared. The scientific bar (not verified from the guides; see Gaps) will likely centre on:
  - external data from a second lab or season;
  - an explicit validation set separate from calibration;
  - a stated unit of replication;
  - data and code availability.
  The project's hashed protocols and negative results are a strength there.
- **Scientific Reports** judges technical soundness rather than novelty (general knowledge; the policy page redirected to a login, **unverified**). A carefully framed negative result ("amortised SBI calibrated on simulations failed on an unseen lab") fits that model better than PBT's applied-postharvest scope. That is an inference.
- **Student venues: restructuring needed.** For ISEF or STS (next cycle):
  1. The student must personally write the report, conclusions and citations.
  2. AI-written code must be **marked by portion**, with prompt logs; the project's "AI-written (Claude)" labels and commit messages are a start, but prompt logs per file are needed.
  3. The **digitisation must be redone or verified by the student**, because "AI to collect data" is never acceptable.
  4. The interpretation must be the student's.
- **JEI is effectively closed** to this project as currently done: AI ran the modelling, and the work is modelling-only without supporting experiments, plus a methods comparison. A hypothesis-led variant ("We hypothesized that the Gwanpua temperature terms predict Castellanos' 6–24 °C ethylene timing") would still fail the "supporting experiments" rule unless JEI reads digitised published data as acceptable. That is unclear.
- **Mentor and student contribution.** The STS "delineate the student contribution" rule maps onto AI contribution too. A contribution table (student / AI / published source) per study is the cleanest compliance tool.

### Gaps
- **Author guides not opened.** The PBT guide for authors returned **HTTP 403** ([ScienceDirect](https://www.sciencedirect.com/journal/postharvest-biology-and-technology/publish/guide-for-authors)). I did not open the COMPAG or FRI guides (same Elsevier platform, expected to 403). The Scientific Reports editorial-policies page redirected to a Nature login. So I **cannot cite** any journal-specific rule on model validation, preregistration or small samples. Search used: "Postharvest Biology and Technology guide for authors statistical modelling papers requirements validation independent data" (no relevant result).
- **Not checked:** JEI's separate "Guidelines for Engineering- and Machine Learning-Based Projects", and whether JEI treats digitised published data as "experiments".
- **Not checked:** the ISEF 2026–27 International Rules text beyond the AI table.

## 5. Which claims are defensible, what external-validation design would strengthen them, and what cannot be fixed without new experiments

### Takeaway
Defensible now: the within-study and negative results. Examples are "amortised NPE calibrated on simulations did not transfer to Eaks 1983" and "mechanistic forecasters reach but do not beat a conformal GP on 10 barrels", plus the AC leave-one-lab-out structure-transfer results, framed as exploratory.

Strengthening is possible without experiments through:
- a preregistered **temperature-and-lab holdout** on newly opened Hass data (Castellanos 2016);
- a **lab holdout** on AC series not yet digitised;
- forecasts frozen before raw data are requested from authors.

Harvest/season variation, per-fruit ethylene, the unstated assay conventions and a truly prospective confirmation need new measurements.

### Cited findings
- Project state (project file, SUMMARY):
  - Gwanpua data = 10 barrels from one study and one harvest (NZ 2017) at 5/10/20 °C.
  - Study 2c failed on Eaks 1983 (log kdiff_ref off by about 1.3 against a limit of 0.3).
  - Study 3m: interval score 4.55 vs 4.36, no difference shown.
  - "No external Hass result is confirmatory yet", and the next confirmatory step is "a new Hass harvest at two or more constant temperatures".
- Nosek et al. 2018 accept a preregistered holdout of not-yet-examined data as a legitimate confirmatory design ([PMC5856500](https://pmc.ncbi.nlm.nih.gov/articles/PMC5856500/), full text).
- Burda et al. 2017: figure-derived data warrant sensitivity analyses ([PubMed 28268241](https://pubmed.ncbi.nlm.nih.gov/28268241), abstract via search snippet).

### Inferences
- **Defensible claims (with wording):**
  1. *Negative transfer result*: "A design-conditioned NPE that passed simulation-based calibration was miscalibrated on an unseen lab's Hass data (Eaks 1983) in a preregistered test." Defensible; generalises only as "can fail", not "always fails".
  2. *Parity, not superiority*: "With 10 barrels from one harvest, mechanistic probabilistic forecasters were not shown to differ from a conformal GP." Without a preregistered equivalence margin this is **not** evidence of equivalence.
  3. *Out-of-domain flag*: "Published Gwanpua parameters, refit at 20–25 °C, predict a climacteric at 35–40 °C that Eaks 1978 did not observe": a mechanistic domain limit. Exploratory, because the data were previously viewed and Fig. 2 and Fig. 3 of the source disagree.
  4. *Tomato*: "The Gwanpua structure, refit for Ailsa Craig, reproduces ethylene curves across labs under leave-one-lab-out." This is cross-lab evaluation on one cultivar; all labs used digitised and mostly 20–25 °C data, so temperature transfer is untested.
- **Not defensible:**
  - "validated" or "generalises across harvests";
  - any per-fruit claim from barrel data;
  - any Arrhenius or temperature-term claim from Eaks 1978 at 35–40 °C;
  - any claim that rests on near-zero digitised values on a log scale;
  - "first ML for X" beyond "to our knowledge, not reported".
- **External-validation designs, strongest first:**
  1. **Prospective freeze plus author-held raw data.** Hash forecasts, then request unpublished raw data, for example the Massey per-fruit or per-barrel files. This is the closest thing to confirmatory without experiments, provided nobody has seen the data. Sending the request needs the student's approval.
  2. **Temperature-and-lab holdout on unopened published data.** Castellanos 2016 at 6/10/17/24 °C. Write and hash the protocol and kill criteria before opening the figures. A human (student) digitises, and the AI critiques; report A/B/human agreement.
  3. **Temporal and lab holdout** (already partly done): Eaks 1978/1983 against Gwanpua 2018, which differs in decade, country and assay. Keep the label "previously viewed".
  4. **Tomato lab holdout:** keep leave-one-lab-out, but cluster by lab group (about 14) rather than by paper, and pre-declare which AC series are held out before digitising them.
  5. **Cultivar holdout** (tomato as the transfer case): structure transfer only. Do not pool Hass and tomato parameters.
- **Not fixable without new experiments:**
  - Between-harvest and between-season variance of the ethylene parameters: one Gwanpua harvest, two Eaks seasons pooled.
  - Per-fruit ethylene variability, and therefore any per-fruit forecasting claim.
  - Unknown gas-volume convention, fruit numbers and the day-0 definition in Eaks, and the Fig. 2 vs Fig. 3 inconsistency (35 °C peak about 32 vs about 15). Only the original raw data or new measurements resolve these.
  - Paired ethylene, colour and firmness on the same fruit at multiple constant temperatures, outside Gwanpua's own data.
  - Ethylene resolution near zero: scan-limited at about ±2–3 µL/kg/h.
  - A fully prospective confirmatory test whose data are generated after the prediction. Author-held unpublished data is the only partial substitute.
  - For tomato: multi-temperature AC ethylene series (none in the inventory) and AC hue co-measured with ethylene. Only 3 AC rows have instrumental colour.

### Gaps
- **Effective sample size.** I did not compute how many additional external Hass series would be needed to make a temperature-term claim confirmatory. That needs the evaluation researcher's power and minimum-detectable-effect analysis.
- **Venue norms for cultivar transfer.** No source was found on how reviewers treat a "cultivar holdout" for structure transfer between species. This is an inference only.
