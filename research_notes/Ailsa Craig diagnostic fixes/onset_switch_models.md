# Model structures for a low pre-climacteric plateau followed by a sharp autocatalytic (system 1 to system 2) ethylene rise

Scope note: about 19 search/fetch calls. Full texts of several key papers (Van de Poel et al. 2014 New Phytologist; Nguyen et al. 2025 J Exp Bot / bioRxiv 2024; Tijskens & Evelo 1994; Hertog et al. 2004; the 2025 PBT onset paper) were paywalled or blocked (HTTP 403), so their equations are NOT reproduced here. Only the ETHY model (Genard & Gouble 2005) was read in full text, and even there the equations are images, so its structure is given from the surrounding prose. Nothing below gives an equation that a source did not state in words; my own derivations are only in the "Inferences" subsections and are labelled as such.

## Q1. Which published models represent the system-1 to system-2 transition explicitly, and with what structure?

### Takeaway
Explicit, fitted, fruit-level models of the system-1/system-2 switch are rare. The one fitted mechanistic fruit-level emission model found (ETHY, peach) produces the climacteric with no separate trigger, purely through ethylene up-regulating BOTH ACC synthase and ACC oxidase in proportion to [C2H4] (a double, linear, non-saturating positive feedback). The tomato kinetic network models (Van de Poel 2014; Nguyen et al. 2025) are transcript-driven: they need gene-expression input and are not usable with ethylene time series alone. No peer-reviewed bistable-switch, Hill-coefficient or delay-differential ethylene model fitted to fruit ethylene time series was found.

### Cited findings

**Catalogue of structures found**

| # | Model | How the switch arises | Extra inputs needed | Fitted to real fruit ethylene? | Fit reported |
|---|---|---|---|---|---|
| 1 | ETHY (Genard & Gouble 2005), peach | Ethylene up-regulates ACS and ACO, each "proportional to the C2H4 concentration"; no Hill, no threshold, no trigger | Fruit growth, respiration (ATP proxy), temperature, O2/CO2 | Yes, peach cv. Suncrest, 3 years, 10 year x treatment series | C2H4 RMSE 8-234 umol h-1 m-3 (mean 89), RMSEP 7-260 (mean 107) |
| 2 | Van de Poel et al. 2014, tomato kinetic network | Bottom-up kinetic network of the whole biosynthesis pathway driven by transcript data | Transcripts, enzyme activities, ACC, MACC | Yes, tomato (development + ripening) | Not read (paywalled) |
| 3 | Nguyen et al. 2025 (bioRxiv 2024), tomato biosynthesis + signalling | Integrated transcript, protein, metabolite model incl. receptors/CTR/EIN2 and feedback to biosynthesis | Transcripts, proteins, metabolites | Validated on off-vine ripening fruit of the same cultivar | Not read (403) |
| 4 | Tijskens-school autocatalytic enzyme models (tomato colour/firmness) | Self-initiated autocatalytic enzyme production gives sigmoid kinetics | Colour or firmness series only | Yes, tomato colour/firmness (not ethylene) | Tijskens et al. 2003: well over 95% of batch colour variation explained |
| 5 | Growth-rate-threshold onset model (PBT 2025) | Ripening starts when fruit is mature and growth rate falls past a threshold | Fruit growth series | Tested on tomato, kiwifruit, apple, pear (snippet only) | Not read (403) |

**ETHY details (model 1)**
- Citation: Genard M., Gouble B. (2005) "ETHY. A theory of fruit climacteric ethylene emission", Plant Physiology 139(1):531-545, doi:10.1104/pp.105.063339 — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401); [HAL](https://hal.inrae.fr/hal-02673886)
- Feedback form: the paper says "the stress was laid on the autocatalytic C2H4 production, which results in up-regulation by C2H4 of these two enzymes" (ACS and ACO); the up-regulation "was considered to be proportional to the C2H4 concentration". No Hill or threshold function is used — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- Rate structure described in the text: ACC synthesis from SAM proportional to ATP, rate constant k'2 = kS x (regulating functions); ACC -> C2H4 with k3 = kO x (regulating functions), with generalised Michaelis-Menten O2 dependence and CO2 inhibition; ACC -> MACC conjugation with constant k4; emission through the skin by Fick's first law; dilution by growth — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- Onset mechanism: no separate trigger and no initial hormonal pulse; enzyme activities rise first, ACC accumulates, then C2H4 "rises sharply". Initial values were tiny (ACC 1e-5 mol m-3, C2H4 1e-6 mol m-3). The rise occurred "without considering any increase in respiration during the ripening period" — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- Parameters: about 16 in total, but only 4 estimated by nonlinear least squares (qg, qm for respiration; kS = 0.778 +/- 0.042 h-1; kO = 0.268 +/- 0.017 h-1). The rest were measured, derived or taken from literature (Q10 = 2, KO2/KCO2 from pear, skin permeability 2e-3 m h-1); k4 = 0.001 h-1 was hand-tuned to give plausible MACC — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- Sensitivity: very sensitive to temperature (-71% to +170% C2H4 emission for +/-20% variation) and to fruit growth — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401); [HAL abstract](https://hal.inrae.fr/hal-02673886)
- With ATP held constant, C2H4 RMSE rose from 89 to 131 and high leaf:fruit treatments were under-predicted — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)

**Tomato kinetic network models (models 2-3)**
- Van de Poel B., Bulens I., Hertog M.L.A.T.M., Nicolai B.M., Geeraerd A. et al. (2014) "A transcriptomics-based kinetic model for ethylene biosynthesis in tomato (Solanum lycopersicum) fruit: development, validation and exploration of novel regulatory mechanisms", New Phytologist 202(3):952-963, doi:10.1111/nph.12685. A bottom-up kinetic network linking gene expression to protein and enzyme activity; it suggested the MACC side branch "might have a strong effect on eventual ethylene production" and pointed to possible post-translational regulation of ACC oxidase — [zendy record](https://zendy.io/title/10.1111/nph.12685); [BL record](https://eld.bl.uk/catalog/100024822358_0x000001)
- Nguyen T.M.V., Tran D.T., Mata C.I., Van de Poel B., Nicolai B.M., Hertog M.L.A.T.M. (2025) "Gene expression driving ethylene biosynthesis and signaling pathways in ripening tomato fruit; a kinetic modelling approach", Journal of Experimental Botany (preprint: bioRxiv 10.1101/2024.08.26.607967). Covers "main transcript, proteins and metabolites" during ripening and postharvest storage; validated on off-vine ripening fruit of the same cultivar — [bioRxiv](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf); [JXB](https://academic.oup.com/jxb/article/76/21/6311/8227032); [catalogue](https://katalog.dhi-paris.fr/vufind/Record/NLM384253229)
- The preprint notes that earlier lumped models (one for apple ripening under 1-MCP) "cannot describe the specific contribution of individual receptor members ... and the feedback to ethylene biosynthesis" — [bioRxiv via search snippet](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf)
- Van de Poel et al. (2012, Plant Physiology 160:1498-1514, cv. 'Bonaparte') reported in their own targeted profiling paper that, "having incorporated time", they could build a kinetic network model "that predicts the fruit ethylene production ... solely based upon gene expression data" — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)

**Biology the switch must represent**
- System 1 is ethylene auto-inhibitory and gives basal levels; system 2 is autocatalytic. The transition is described as started and maintained by ethylene-dependent induction of LeACS2 (with ACS gene regulation called critical for the switch) — [Alexander & Grierson 2002, J Exp Bot 53:2039](https://academic.oup.com/jxb/article/53/377/2039/497226)
- Van de Poel et al. (2012) describe system 2 as "partly autocatalytic and partly developmentally regulated"; the post-climacteric decline was not reversed by ethephon or 1-MCP, so they concluded the decline is developmentally programmed and only moderately ethylene-sensitive. Post-climacteric ACO activity appeared rate-limiting while ACS activity rose again — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- The negative-to-positive feedback shift in tomato happens only with ripening initiation and "may be responsible for the climacteric behaviour of tomato fruit" (Atta-Aly, Brecht & Huber 2000, PBT) — [ResearchGate record](https://www.researchgate.net/publication/222684235_Ethylene_feedback_mechanisms_in_tomato_and_strawberry_fruit_tissues_in_relation_to_fruit_ripening_and_climacteric_patterns)
- Banana ripening involves at least two interlocking positive loops (ethylene with MADS and NAC transcription factors), so a single ethylene loop may be too simple for banana — [Frontiers Plant Sci 2022, 932642](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2022.932642/full)
- A Zenodo note frames "two ethylene production regimes" (basal self-inhibiting vs ripening self-inducing) as a conceptual model. It is not peer reviewed and not a fitted dynamical system — [Zenodo 24827766](https://zenodo.org/records/24827766)
- For Cavendish banana, respiration and ethylene production were reported as best described by a Michaelis-Menten model, not a Hill form (this is from a search summary; the source was not fetched) — [agriambi 2026 v30n04](https://www.agriambi.com.br/revista/v30n04/v30n04a02.pdf)

### Inferences
- ETHY's two feedbacks (ACS and ACO each scale with [C2H4]) mean production grows faster than linearly in C while C is low. This is effectively an unsaturated positive feedback of order greater than one, and it is the published mechanism closest to "low plateau then sharp rise" without a trigger. In Gwanpua terms, the closest few-parameter analogue would be a gate that stays in its non-saturated regime (C much smaller than Km) or uses a Hill exponent n > 1. This analogy is my interpretation, not a published transfer.
- Derivation (mine, not from a source): if C is near quasi-steady state, C is roughly Vmax*kclim*f(1-f)/kdiff. When C << Km, the Gwanpua gate gives df/dt of order kclim*f(1-f)*C/Km, which scales like f^2. That onset is super-logistic: a long flat plateau followed by an accelerating rise. When C >> Km (the tomato fit, Km 28x below avocado), the gate is about 1 and f is a plain logistic whose log-slope at onset is fixed at kclim. A plain logistic therefore cannot give a steep rise and a low early plateau at the same time without also changing peak timing and decline. This matches the diagnosis (rise slopes 0.3-0.5 of observed, pre-climacteric over-predicted). The low-Km fit is effectively switching the feedback off.
- Lowest-parameter candidate structures that keep the five states (each is my suggestion with zero to one extra parameter; none has been fitted to tomato ethylene in a source I found):
  (a) Hill gate C^n/(Km^n + C^n), one extra parameter n. This is the generic system-2 positive-feedback form, but I found no fitted fruit application.
  (b) ETHY-style "double feedback": make ethylene production itself, not only df/dt, depend on the gate, i.e. both the climacteric transition and the production rate are ethylene-up-regulated. Zero to one extra parameter.
  (c) Constrain Km to a prior (for example avocado's value, or a bounded range) so the gate cannot saturate. This adds no parameters.
- The two tomato kinetic network models are not usable as direct structures for fruit-level ethylene-only fitting, but they are the best tomato-specific evidence on where feedback acts (ACS induction for onset, ACO limitation for the post-climacteric decline).

### Gaps
- No peer-reviewed bistable or Hill-coefficient ODE model of fruit ethylene fitted to time series was found in this search budget. Absence is not proven; J Theor Biol and Model-IT (Acta Horticulturae) proceedings were not searched exhaustively.
- No delay-differential or distributed-delay ethylene model for fruit was found.
- The equations of Van de Poel 2014 and Nguyen 2025 could not be read. Whether they use Hill exponents for ethylene feedback on ACS/ACO transcription is unknown here.
- The ETHY equations are images on PMC; only their verbal description was available.

## Q2. Tomato-specific kinetic and quality models: what do they predict for the shape of the climacteric rise?

### Takeaway
The tomato-specific mechanistic models (Van de Poel / Bulens / Hertog / Nicolai / Nguyen) are network models driven by gene expression, so the shape of their rise is inherited from transcript data rather than generated by a feedback mechanism. The Wageningen (Tijskens) quality models use autocatalytic enzyme kinetics with biological age, and they explain tomato colour batch variation very well. That is a structural precedent for a sigmoid driven by an autocatalytic enzyme plus a per-fruit time shift, but it was fitted to colour, not ethylene.

### Cited findings
- Van de Poel et al. 2014 (New Phytologist 202:952-963): a transcriptomics-based bottom-up kinetic model; MACC formation may strongly control ethylene output; possible post-translational ACO regulation — [zendy](https://zendy.io/title/10.1111/nph.12685)
- Nguyen et al. 2025 (J Exp Bot): an integrated biosynthesis + signalling model, described in a JXB tomato editorial as "a significant methodological advance towards the prediction of fruit ripening" (from a search summary) — [JXB](https://academic.oup.com/jxb/article/76/21/6311/8227032); [bioRxiv](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf)
- Nguyen, Hertog, Van de Poel, Tran, Nicolai (2023), Frontiers in Plant Science 14:1195020, heat-tolerant cv. 'Savior': experimental only (ethylene, ACC, MACC, ACS/ACO activity, transcripts, PRM proteins). In winter fruit the ethylene peak coincided with the respiratory maximum at the turning stage; in summer it was delayed to red ripe. The authors say "a kinetic modelling study is currently being performed" — [Frontiers 2023](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2023.1195020/full)
- Van de Poel et al. 2012 (cv. 'Bonaparte'; greenhouse 23/21 C; postharvest 18 C): the ethylene maximum occurred at the orange stage; trends were fitted with smoothing splines, not a mechanistic model — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- Van de Poel et al. 2014 (BMC Plant Biology): ACC, MACC and SAM accumulate differently across tomato tissues, so regulation is tissue-specific — [PMC3900696](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3900696/)
- Tijskens & Evelo (1994), "Modelling colour of tomatoes during postharvest storage", PBT 4: colour modelled as a logistic adjusted for biological age, at optimal and sub-optimal temperatures — [IIR record](https://iifiir.org/en/fridoc/modelling-colour-of-tomatoes-during-postharvest-storage-101134); [WUR edepot](https://edepot.wur.nl/121554)
- Tijskens and co-workers found for tomato polygalacturonase that "a self initiated autocatalytic production" exists (cv. Tradiro firmness) — [WUR research](https://research.wur.nl/en/publications/enzyme-activity-and-firmness-in-tomatoes-2)
- Farneti, Tijskens et al. used a kinetic model in which an autocatalytic enzyme system links chlorophyll breakdown to lycopene synthesis (search summary) — [WUR edepot 549569](https://edepot.wur.nl/549569)
- Schouten, Huijben, Tijskens & van Kooten (2008, PBT): colour modelled from the amount of colour precursor at harvest, plus a firmness model — [WUR research](https://research.wur.nl/en/publications/modelling-quality-attributes-of-truss-tomatoes-linking-colour-and/)
- Hertog, Lammertyn, Desmet, Scheerlinck & Nicolai (2004), PBT 34:271-284: kinetic colour models with biological age as a random variable; cvs 'Quest', 'Style', 'Tradiro' at 12, 15 and 18 C. A 2007 follow-up (PBT 43:183-192) converts real time to physiological time for dynamic temperatures — [Lirias](https://lirias.kuleuven.be/1090377); [CAS catalogue](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........4cb6a6d8162093cdf958560b09c4cb7b)
- Tijskens et al. (2003): batch colour variation of individual fruits "can be described and predicted", with well over 95% explained (search summary) — [WUR edepot 198431](https://edepot.wur.nl/198431)
- ETHY tomato links: the authors ran ETHY with the tomato maintenance-respiration coefficient (27e-5 mol g-1 d-1, Walker & Thornley) and got the expected seasonal CO2 rise. They used Saltveit (1993) tomato data to argue that a respiratory climacteric is not required. ETHY itself was not fitted to tomato ethylene — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)

### Inferences
- A "biological age" offset per fruit or series (Hertog/Tijskens) shifts each series' onset without changing its shape. If part of the "slope" mismatch comes from averaging series with different onset times, a per-series time shift could sharpen the effective rise. It would cost one random effect per series, not a structural parameter. Pooling or averaging fruits with asynchronous onsets flattens the mean curve. That is a standard statistical effect, and the cited Hertog/Tijskens biological-variance work is built around it.
- Van de Poel 2012 finds the post-peak decline developmentally programmed and not ethylene-reversible. That supports keeping a separate, non-autocatalytic decline mechanism, which the Gwanpua (1-f) term already provides, rather than expecting the feedback to shape the decline.

### Gaps
- None of the tomato network models' predicted rise steepness or fold-change could be extracted (full texts inaccessible).
- Bulens et al. papers were not reached specifically (Bulens is a co-author on Van de Poel 2014).
- Genard's "virtual fruit" tomato models: no tomato ethylene module was found. Bertin, Bussieres & Genard (2006) describe the ethylene model as something that "may feed future models", which implies it was not yet integrated (from the ETHY search summary) — [HAL](https://hal.inrae.fr/hal-02673886)

## Q3. What is the typical observed tomato climacteric shape (rise rate, fold change, time onset to peak at 20-25 C)?

### Takeaway
Reliable numeric shape statistics for tomato (rise rate per day, fold change, onset-to-peak time) were NOT obtained in this search. Primary papers report them only in figures that could not be read. Qualitatively, the tomato peak falls around turning/orange (breaker+) stages, and its timing shifts with season and cultivar.

### Cited findings
- Van de Poel et al. 2012: the peak is at the orange stage, units nmol h-1 kg FW-1, values only in Fig. 2A — [PMC3490579](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- Nguyen et al. 2023: the winter peak was at turning (with the respiratory maximum) and the summer peak was delayed to red ripe (cv. 'Savior') — [Frontiers 2023](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2023.1195020/full)
- Workman & Pratt (1957), Plant Physiol 32:330-334, "Ethylene production at 20 C as related to respiration, ripening, and date of harvest": the classic 20 C tomato time course, available only as page images (not extracted) — [PMC540929](https://pmc.ncbi.nlm.nih.gov/articles/PMC540929)
- A UC Davis postharvest page lists 4.3-4.9 uL/kg/h at 20 C for tomato, but the stage and cultivar were not stated in the snippet. Do not use it as a peak value without checking — [UC Davis Maturity and Quality](https://postharvest.ucdavis.edu/node/8181)
- Sungold cherry tomatoes at breaker, after 3 weeks at 3 C, showed an ethylene peak after 3 days at 20 C (a chilling context, not normal ripening) — [PMC6391400](https://pmc.ncbi.nlm.nih.gov/articles/PMC6391400)
- Ailsa Craig appears in this search only as a transgenic wild-type background, with no time-course numbers — [Sci Rep s41598-019-38877-0](https://link.springer.com/10.1038/s41598-019-38877-0)

### Inferences
- The project's own 13 digitised series are probably the best available source for the empirical rise-slope distribution. The log-scale rise slopes computed from them (the "observed" slopes in the diagnosis) can serve as the target statistic.

### Gaps
- No sourced number for fold change from pre-climacteric to peak, rise rate per day, or onset-to-peak days at 20-25 C. The next places to look are the figures in Workman & Pratt 1957 (PMC PDF), Van de Poel 2012 Fig. 2A, and Alexander & Grierson 2002.

## Q4. Which structures were identifiable from sparse data (5-12 points per series), and which needed extra measurements?

### Takeaway
The only fitted fruit-level feedback model (ETHY) estimated just 4 parameters, and only by fixing about 12 others from measurement or literature. The tomato network models need transcript, protein and metabolite data. No source found demonstrates identifiability of a Hill-type or bistable switch from 5-12 ethylene points per series.

### Cited findings
- ETHY: 4 estimated parameters (two respiration coefficients, kS, kO) with reported standard errors. The other parameters were measured (RQ), derived (lambda = 500 h-1 from an assumed ATP level), taken from literature (Q10, KO2, KCO2, permeability, allometry) or hand-tuned (k4). Peach data were weekly harvests with five replicates per treatment; the exact points per series were not stated — [PMC1203401](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- Van de Poel 2014 and Nguyen 2025 are driven by transcriptomic (and, for 2025, protein and metabolite) data. The 2014 model left the transcript-protein link implicit because protein data were lacking (per the 2024 preprint) — [bioRxiv](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf); [zendy](https://zendy.io/title/10.1111/nph.12685)
- The Hertog/Tijskens colour models were identifiable from colour series using biological age as a random variable across many individual fruits (over 95% of variation explained) — [Lirias](https://lirias.kuleuven.be/1090377); [WUR edepot 198431](https://edepot.wur.nl/198431)
- A generic note on Hill-type gene-network models: models without explicit leakage (basal) terms can fail to predict dynamics in fast-degradation circuits. This bears on combining a Hill gate with a basal term (arXiv preprint, non-peer-reviewed, not fetched) — [arXiv 2606.11028](https://arxiv.org/pdf/2606.11028)

### Inferences
- With 5-12 points per series, a Hill exponent n and Km will probably be strongly correlated (both control onset sharpness and timing). Sharing n and Km across all 13 series while letting kclim or the initial f vary per series is the low-parameter way to make them estimable. This is my judgement, not a sourced result.
- ETHY's approach (estimate few parameters, fix the rest from literature) matches the project's existing practice of fixing avocado terms. A feedback structure with zero added parameters (option (c) in Q1, a constrained Km) is the most identifiable choice; a Hill n adds one shared parameter.

### Gaps
- No published identifiability or profile-likelihood analysis of an ethylene-feedback fruit model was found.
- Whether ETHY-style double feedback can be identified from ethylene alone, without ACC data, is unknown. ETHY was fitted to emission and respiration data, not ACC.
