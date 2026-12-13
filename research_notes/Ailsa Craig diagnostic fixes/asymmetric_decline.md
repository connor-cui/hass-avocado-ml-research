# Asymmetric climacteric ethylene peak (fast rise, slow decline): mechanisms and minimal model terms

Scope note: this covers why tomato climacteric ethylene production falls more slowly than it rises, which kinetic models give an asymmetric peak, how the measurement setup changes the observed decline, and which one- or two-parameter terms could be added to the Gwanpua-type logistic-state model (ethylene proportional to f(1-f)). Every finding has a source link. Equations written by me (not copied from a paper) are listed under "Inferences" and marked as derived. No parameter values are invented. Where a value appears, it is quoted from the cited paper.

Search budget used: about 21 tool calls. Several full texts could not be opened: the Van de Poel 2014 New Phytologist model equations, the 2024 bioRxiv preprint (HTTP 403) and the ISHS 1382_5 peak-function paper (HTTP 429). These are listed as gaps.

---

## Q1. What drives the post-climacteric decline of ethylene production in tomato, and on what timescale?

### Takeaway
The best tomato evidence (Van de Poel et al. 2012, cv. Bonaparte) shows that the post-peak decline happens at the ACC oxidase (ACO) step. ACO1 transcript, ACO protein and in-vitro ACO activity all fall. ACC synthase (ACS) activity rises again, ACC levels off and does not run out, and MACC keeps building up. The decline looks developmentally programmed, only moderately ethylene-sensitive, and faster in detached fruit. In that study it took roughly 12 days at 18 C, from red ripe to near-basal levels. So substrate (ACC) depletion is not the driver in tomato. Falling ACO capacity, which means enzyme turnover outpacing synthesis, is.

### Cited Findings
- Van de Poel et al. 2012, Plant Physiology 160(3):1498-1514, DOI 10.1104/pp.112.206086: "Ethylene production is shut down at the level of 1-aminocyclopropane-1-carboxylic acid oxidase." — [Van de Poel et al. 2012 (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579); citation details [CiNii](https://cir.nii.ac.jp/crid/1362262945820049024)
- Design: cv. Bonaparte, greenhouse-grown. Red-ripe (RR) fruit were stored at 18 C and 80% RH and sampled at RR, RR+3, +5, +7, +10 and +12 days. During storage, ethylene production "decreased close to, without quite reaching, the basal level." Absolute values appear only in figures (Fig. 2A, Fig. 11), not in the text. — [Van de Poel et al. 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- In-vitro ACO activity rose during ripening, fell at the orange stage, then "dropped during storage, almost to the low activity observed in preclimacteric fruit." — [Van de Poel et al. 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- ACS activity "rose again at the end of ripening and during subsequent postharvest storage." — [Van de Poel et al. 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- During storage ACC "leveled off" while MACC "slowly continued to increase". MACC was about 60 times higher than ACC, and the authors call MACC "most probably an end product." — [Van de Poel et al. 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- ACO1 transcript and ACO protein abundance declined in parallel with ACO activity and ethylene production. The authors conclude ACO is rate limiting in postclimacteric stages: "Reduced ACO activity and a sustained activity of ACS resulted in the accumulation of ACC." — [Van de Poel et al. 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- 1-MCP and ethephon treatments indicate the shutdown is "developmentally programmed" and only moderately ethylene sensitive. Fruit left on the vine had higher ethylene production and ACO activity. Harvest "hastens the decline in ethylene production" while promoting ACS and ACC accumulation. — [Van de Poel et al. 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- A related ISHS paper from the same group reports that ACC and MACC are highly abundant in red-ripe and stored fruit, and that the decline in ethylene during storage points to regulation at the ACO level. — [Van de Poel group, ISHS / phtnet PDF](https://www.phtnet.org/research/download/pdf/ml181.pdf)
- High CO2 in tomato cuts ethylene by about half and suppresses in-vivo ACS and ACO activity, yet ACC accumulates. This also points to the ACC-to-ethylene step as the bottleneck. The effect reversed on return to air (Kubo et al. 1996, abstract-level). — [AGRIS record](https://agris.fao.org/search/en/records/64722a6777fd37171a733918)
- Purified recombinant tomato ACO inactivates itself quickly in vitro. The half-life is about 10 min with Fe(II) and ascorbate and more than 1 h in buffer alone. Inactivation is attributed to partial unfolding, H2O2-mediated oxidative damage (catalase-protectable) and active-site oxidation (Barlow et al. 1997, Biochemistry 36:3563-3569). — [OUCI record](https://ouci.dntb.gov.ua/works/7ppabM57); [Oxford ORA record](https://ora.ox.ac.uk/objects/uuid:4e368759-4e83-482e-8d02-425b4fb051be)
- Contrasting claim in peach: a kinetic model attributes the post-climacteric decline to rapid depletion of ethylene precursors. The authors also say the decline came despite "continuous accumulation of the ACS1 and ACO1 enzymes" (Zeng et al. 2020, Horticulture Research 7:31, DOI 10.1038/s41438-020-0249-9). — [Zeng et al. 2020 (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7072073)
- The textbook view of tomato ripening is the System 1 / System 2 framework: autoinhibitory basal production, then autocatalytic climacteric production driven by specific ACS and ACO isoforms. Alexander & Grierson 2002, J. Exp. Bot. 53:2039-2055, DOI 10.1093/jxb/erf072. — [ADS abstract](https://ui.adsabs.harvard.edu/abs/10.1093/jxb/erf072/abstract); System 1/2 description also in [Yahia 2019 ethylene chapter](https://irrec.ifas.ufl.edu/postharvest/HOS_5085C/Reading%20Assignments/2019-PH_Phys_&_Biochem_of_Fruits_&_Vegs-Yahia/2019-Ch.05-Ethylene-Yahia.pdf)

### Inferences
- In tomato, the decline is best modeled as falling ACO capacity, a net balance of falling ACO1 synthesis and enzyme turnover. ACC depletion is not supported because ACC levels off or accumulates while ethylene falls. The peach precursor-depletion explanation (Zeng 2020) conflicts with the tomato evidence and should not be transferred without checking.
- Timescale check against the project data (my arithmetic). Observed log fall slopes of -0.07 to -0.32 per day correspond to e-folding times of about 3 to 14 days, or half-lives of ln2/0.32 = 2.2 d to ln2/0.07 = 9.9 d. Rise slopes of 0.5-0.8 per day correspond to doubling times of about 0.9-1.4 d. A decline over about 10-12 days at 18 C (Bonaparte) is the same order as the slower observed fall slopes.
- The in-vitro ACO half-life of minutes (Barlow 1997) is far shorter than the multi-day whole-fruit decline. Catalysis-coupled inactivation alone therefore cannot set the decline rate. The observed decline rate is more plausibly the rate at which ACO1 transcription or synthesis shuts down, together with protein turnover, as Van de Poel 2012 found at the transcript and protein level.
- MACC is a large and growing sink in tomato. It explains why ACC does not keep rising when ACO falls, but it is not the cause of the ethylene decline in Bonaparte.
- Detached versus on-vine fruit matters. Detachment speeds the decline, so digitised series from detached fruit may show steeper falls than series from attached fruit. Check each series' harvest status when interpreting differences in fall slope.

### Gaps
- No tomato source found that gives a fitted first-order rate constant (per day) for the post-climacteric fall of ethylene or ACO activity. Van de Poel 2012 presents the data only in figures.
- Ailsa Craig-specific post-climacteric enzyme data were not found. The cited tomato study is cv. Bonaparte.
- No source found that gives in-vivo ACO protein half-life in tomato fruit.
- The Kubo 1996 details (CO2 level, temperature, duration) are only abstract-level and the full citation was not verified.

---

## Q2. Which published kinetic models produce an asymmetric peak, and what extra state or parameter do they use?

### Takeaway
Few published fruit-ethylene models were found that explicitly fit or explain an asymmetric peak. The closest are: (1) Van de Poel et al. 2014 (tomato), a transcript-protein-activity kinetic model with a MACC branch, which suggests post-translational regulation of ACO; (2) Zeng et al. 2020 (peach), which adds protein and mRNA degradation and explains the decline by precursor depletion; and (3) Génard & Gouble 2005 ETHY (peach), with ACC, MACC, O2, CO2 and C2H4 states and O2/CO2 control of ACO, which does not describe a post-peak decline. Pharmacokinetics supplies the standard two-rate asymmetric peak (the Bateman function), which is the closed-form result of adding one first-order decay state.

### Cited Findings
- Van de Poel et al. 2014, "A transcriptomics-based kinetic model for ethylene biosynthesis in tomato (Solanum lycopersicum) fruit", New Phytologist 202(3):952-963, DOI 10.1111/nph.12685. It links gene expression to protein abundance and enzyme activity across the pathway and was validated against several ripening mutants. In-silico analysis suggested the MACC side branch might strongly affect ethylene production and indicated possible (post-)translational regulation of ACO. — [BL record](https://eld.bl.uk/catalog/100024822358_0x000001); [Research portal](https://researchportal.be/nl/node/3923825); [Zendy DOI page](https://zendy.io/title/10.1111/nph.12685)
- A 2024 bioRxiv preprint extends the tomato kinetic model to ethylene signaling, noting the earlier model cannot resolve individual receptor contributions. — [bioRxiv 10.1101/2024.08.26.607967](https://www.biorxiv.org/content/10.1101/2024.08.26.607967.full.pdf)
- Zeng et al. 2020 (peach, cv. CN13), an ODE model. The SAM-to-ethylene enzymatic reactions were adopted from Van de Poel et al. 2014. ACS1 is induced by IAA via YUC11, ACO1 has transcriptional feedback, and transcription uses Hill functions. mRNA and protein degradation rates were taken from BioNumbers and applied uniformly. Parameters were fitted by least squares in MATLAB (ode45) to transcripts, IAA, ethylene, SAM-cycle metabolites and protein data. The equations and parameter table are in Supplementary Notes S1-S2 and Table S2. — [Zeng et al. 2020 (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC7072073)
- Génard & Gouble 2005, "ETHY. A theory of fruit climacteric ethylene emission", Plant Physiology 139:531-545, DOI 10.1104/pp.105.063339:
  - State variables: MACC, ACC, CO2, O2 and C2H4 in the fruit, plus ATP.
  - ACC synthesis is proportional to ATP, with a rate constant from ACS activity times regulating factors, and up-regulation proportional to [C2H4].
  - ACO uses O2 as co-substrate and is inhibited by CO2 through a generalized Michaelis-Menten form adapted from de Wild et al. (1999, pear).
  - MACC formation is first order with k4 = 0.001 per h.
  - Fitted k_s = 0.778 per h and k_o = 0.268 per h.
  - Skin diffusion follows Fick's law, and the model includes growth dilution. About 16 parameters are listed.
  - Applied to peach over 3 years. — [Génard & Gouble 2005 (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401); [HAL record](https://hal.inrae.fr/hal-02673886)
- The ETHY results show a seasonal rise in ACC, MACC and C2H4, but the text does not describe a post-peak decline or asymmetric peak. ETHY predicted the ethylene rise without a respiratory climacteric and was highly sensitive to fruit growth, temperature and the ACS/ACO parameters. — [Génard & Gouble 2005](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- Sanders & de Wild 2003, Postharvest Biology and Technology 30(2), related in-vivo ethylene production to O2 partial pressure in tomato at 8, 13 and 18 C, and in pear stored 0, 13 or 25 weeks. A model with Michaelis-Menten kinetics plus a cooperativity-like term fitted better than a logistic or a simple Michaelis-Menten model, implying in-vivo ACO "does not always obey simple Michaelis-Menten kinetics." — [AGRIS record](https://agris.fao.org/search/en/records/65df159a0f3e94b9e5d4d21c); [IIFIIR record](https://iifiir.org/en/fridoc/the-relation-between-in-vivo-ethylene-production-and-oxygen-partial-122322)
- De Wild and colleagues (2003, pear) concluded from kinetic parameters that ACC-to-ethylene conversion by ACO is a possible action site for CO2 inhibition (abstract-level). — [PubMed 12730272](https://pubmed.ncbi.nlm.nih.gov/12730272/)
- Bateman function, A(exp(-k_e t) - exp(-k_a t)). It describes first-order input (rate k_a) into, and first-order elimination (rate k_e) from, a one-compartment model, giving an asymmetric rise and fall. It is degenerate when the two rates are equal. Garrett also describes a modified, non-zero-origin version. — [Garrett abstracts via scite](https://scite.ai/authors/edward-r-garrett-NlVa59)
- The Bateman function is the most widely used pharmacokinetic absorption model (more than 3000 population PK studies). Individual-level absorption estimates are poor unless intravenous reference data exist, which is an identifiability warning. — [Pharm. Res. 2023 (s11095-023-03582-1)](https://link.springer.com/article/10.1007/s11095-023-03582-1)
- A kiwifruit softening model uses an autocatalytic enzyme system activated by ethylene (Hertog et al. 2016, as cited in a mango softening paper). — [Frontiers in Plant Science 2018, 10.3389/fpls.2018.01647](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2018.01647/full)

### Inferences
Candidate terms, written by me in the notation of the project model. f is the logistic climacteric state with rate r. E_t is measured ethylene efflux. "Params" means extra parameters beyond the current model.

1. **ACO capacity / enzyme-turnover state (1 state, 1-2 params). Best supported by tomato biology.**
   `dA/dt = k_A * f(1-f) - k_d * A` (or input `k_A * f`), with `E_t = c * A`.
   Here A is the active ACO pool, which falls through turnover once induction stops. If the input is f(1-f) with the scale absorbed into c, the only new parameter is k_d. Mathematically this is a first-order lag filter of the current f(1-f) signal. Its far tail decays at exp(-k_d t), while the early rise still grows at about r. So rise and fall are set by different parameters, r and k_d, which the current model and f(1-f)^b cannot do independently.
   With the Van de Poel 2012 interpretation, k_d is the net shutdown rate of ACO1 synthesis plus turnover. The observed fall slopes (-0.07 to -0.32 per day) would map almost directly onto k_d (my arithmetic: the far-tail log slope tends to -k_d when k_d < r).
2. **Second "senescence/shutdown" logistic (0 new states if algebraic, 2 params). Developmental shutdown.**
   `E_t = c * f * (1 - g)` with `g = 1/(1+exp(-r2 (t - t2)))`. For f near 1, the log fall slope tends to -r2. This represents the "developmentally programmed" ACO1 shutdown as a second switch, decoupled from f. It costs two parameters (r2, t2) and is close to phenomenological.
3. **ACC substrate pool with MACC sink (1 state, about 2-3 params). Not supported for tomato decline.**
   `dC/dt = s * f - k_o * Ox * C - k_m * C`, `E_t = k_o * Ox * C`. This is ETHY-like, with k_m as the MACC conjugation rate (ETHY used k4 = 0.001 per h for peach). Van de Poel 2012 shows ACC levels off or accumulates while ethylene falls, so a decline driven by depleting C contradicts tomato data. Do not prioritize it.
4. **Catalysis-coupled ACO self-inactivation (1 state, 1 param).**
   `dOx/dt = synth(f) - k_i * (E_t) * Ox`. This is mechanism-based inactivation proportional to turnover, supported in vitro (Barlow 1997). It produces a fall rate tied to production level. In-vivo relevance is unproven and the in-vitro half-life is minutes, so it is plausible but speculative as the main driver.
5. **f(1-f)^b (tried).** My arithmetic: early log slope ≈ r, late log slope ≈ -b r, so a 2-5x asymmetry needs b ≈ 0.2-0.5. Because the same f also feeds hue-enzyme activation in the Gwanpua chain, and b also moves the peak time and height, the exponent cannot change the fall independently of the rise, peak timing and downstream hue. This may explain why it "did not help enough". Options 1 and 2 add a separate decay timescale instead.
- Option 1 is equivalent to a Bateman-type convolution of the current symmetric pulse with exp(-k_d t). It is therefore both mechanistic (ACO turnover) and the standard pharmacokinetic two-rate shape.

### Gaps
- The full equations of Van de Poel 2014 (New Phytologist), including whether it includes ACO protein degradation constants or an explicit post-translational ACO term and their values, could not be retrieved. Paywalled; the bioRxiv extension returned 403.
- Zeng 2020 equations and degradation constants are only in supplements, which were not retrieved.
- No published fruit-ethylene ODE was found that explicitly reports fitting rise and fall slopes separately or quantifies asymmetry.
- The ETHY Michaelis constants for O2/CO2 (K_O2, K_CO2) are rendered as images in PMC and were not extracted.

---

## Q3. How do measurement setups (sealed-jar accumulation versus flow-through, sampling interval) change the observed decline?

### Takeaway
ACO needs O2 and is inhibited by high CO2. High CO2 roughly halves tomato ethylene output and reversibly suppresses the ACC-to-ethylene step. So sealed containers that let CO2 build up or O2 fall over long closures can lower the measured efflux, and this is worst when respiration and ethylene are high (around and after the peak). Short static incubations (Van de Poel used 1 h) limit this. No source was found that quantifies how jar versus flow-through setups change the fall slope of a climacteric ethylene curve.

### Cited Findings
- ETHY includes the effect of internal O2 and CO2 on C2H4 through ACO, "which requires O2 and is inhibited by high concentrations of CO2." — [Génard & Gouble 2005](https://pmc.ncbi.nlm.nih.gov/articles/PMC1203401)
- Tomato under high CO2: ethylene output fell by about half, in-vivo ACS and ACO activities were suppressed, ACC accumulated, and the effect was reversible in air (Kubo et al. 1996, abstract-level). — [AGRIS record](https://agris.fao.org/search/en/records/64722a6777fd37171a733918)
- Cherry tomato at 20% CO2 (mature green): reduced ethylene and blocked accumulation of ACS and ACO mRNAs, interpreted as partly transcriptional and possibly stress or cytosolic-acidification related. — [Plant Physiology, PMC158301](https://pmc.ncbi.nlm.nih.gov/articles/PMC158301)
- In-vivo tomato ethylene production depends on O2 partial pressure with cooperative-like kinetics at 8-18 C. — [Sanders & de Wild 2003, AGRIS](https://agris.fao.org/search/en/records/65df159a0f3e94b9e5d4d21c)
- In Van de Poel 2012, ethylene was quantified after a 1 h incubation following Bulens et al. (2011), with GC for CO2. The text does not say whether the incubation was flow-through or closed. — [Van de Poel et al. 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- Closed (static) systems are convenient for produce respiration. Flow-through systems avoid headspace build-up and make leaks detectable, but need very accurate analysers. For electrochemical/photoacoustic ethylene detection (ETD-300) in flow-through mode, CO2 interferes and must be scrubbed. — [Plant Methods 2018, s13007-018-0372-x](https://link.springer.com/article/10.1186/s13007-018-0372-x); [Closed chamber system, Environ. Control Biol.](https://www.jstage.jst.go.jp/article/ecb/60/1/60_33/_article/-char/en)
- Exogenous or accumulated ethylene is the System 2 autocatalytic signal in climacteric fruit. — [Yahia 2019 ethylene chapter](https://irrec.ifas.ufl.edu/postharvest/HOS_5085C/Reading%20Assignments/2019-PH_Phys_&_Biochem_of_Fruits_&_Vegs-Yahia/2019-Ch.05-Ethylene-Yahia.pdf)

### Inferences
- If a digitised series used continuous sealing for days, rather than a short closure per sample, rising CO2 and falling O2 would push measured rates down most strongly after the peak, when cumulative respiration is largest. That would steepen the apparent decline, not flatten it. The observed slow declines are therefore unlikely to be a sealed-jar CO2 artefact. If anything, true intrinsic declines might be slower than measured in such series.
- Conversely, headspace ethylene accumulating in a sealed jar could keep re-stimulating System 2 autocatalysis. That would prolong elevated production and flatten the decline. The two artefacts act in opposite directions, and their net effect depends on closure time and jar volume relative to fruit mass.
- Sampling interval. With sparse sampling (every 1-3 days) and a sharp rise, the steepest rise segment is often missed, so measured rise slopes are lower bounds. Fall slopes are estimated over longer windows and are less biased. The true rise/fall asymmetry is therefore probably at least as large as the 2-5x observed. Sparse points near the peak also make the peak time, and so the split between "rise" and "fall" segments, uncertain.
- Reporting basis. Accumulated headspace concentration (ppm) is not the same as production rate (per kg per h). Any series reported as concentration needs conversion using free volume, fruit mass and closure time before slopes are compared.
- Possible measurement covariate: a per-series flag (sealed/flow-through, closure length, sampling interval). The fall-rate parameter could then be checked for systematic differences by setup before it is interpreted biologically.

### Gaps
- No source found that directly quantifies the bias in post-peak ethylene slopes between closed-jar and flow-through systems.
- A standard reference (Saltveit's guide to measuring respiration and ethylene) was targeted but the PDF returned 404, so recommended closed-container CO2 limits are not cited here.
- The setups behind the 13 digitised tomato series were not checked in this task.

---

## Q4. Which of these could be added to a logistic-state model with one or two parameters? (includes phenomenological baselines)

### Takeaway
The cheapest mechanistically justified fix is one first-order "active ACO" (or ethylene-production) state driven by the existing f(1-f) signal, with one new parameter, the decay rate k_d. It separates fall rate from rise rate, matches the tomato finding that ACO capacity, not ACC, controls the decline, and is the ODE form of the Bateman two-exponential peak. A two-parameter alternative is a second shutdown logistic. As phenomenological baselines, compare against Bateman/two-exponential, gamma, log-normal and other skewed peak functions, along with the symmetric Gaussian and Cauchy forms that have been fitted to fruit ethylene and respiration.

### Cited Findings
- Tomato decline is controlled at ACO transcript, protein and activity level, while ACC accumulates (supports an ACO-capacity state, not a substrate state). — [Van de Poel et al. 2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3490579)
- A tomato kinetic model points to (post-)translational ACO regulation and a strong MACC-branch influence. — [Van de Poel et al. 2014 record](https://eld.bl.uk/catalog/100024822358_0x000001)
- Two-rate first-order peak (Bateman): A(exp(-k_e t) - exp(-k_a t)), from first-order input plus first-order elimination. — [Garrett via scite](https://scite.ai/authors/edward-r-garrett-NlVa59); identifiability caveat in [Pharm. Res. 2023](https://link.springer.com/article/10.1007/s11095-023-03582-1)
- Symmetric peak baselines fitted to fruit climacteric curves (ISHS Acta Hortic. 1382_5, abstract-level). A Gaussian described respiration for mature-green, yellow and light-orange maturity groups. A Cauchy function was better for ethylene peak-time prediction, and its scale parameter correlated with ripeness stage. The full text was not retrieved (HTTP 429), so the species and exact equations are not confirmed. — [ISHS 1382_5](https://ishs.org/ishs-article/1382_5/)
- In a banana ripening study, a Michaelis-Menten form best described respiration and ethylene, while a logistic fitted colour and firmness (news-level summary, primary paper not checked). — [Fructidor summary](https://fructidor.com/news/news-detail/c469d11c-9910-4102-b6b3-4227bf6c9fab)
- Asymmetric-peak fitting functions: real peaks often have exponential or power-law tails that Gaussian-based shapes fit poorly. — [Bukin, arXiv 0711.4449](https://arxiv.org/pdf/0711.4449)
- Plant volatile emission time courses (also induced rise-and-decay signals) have been modeled with onset delay, peak time, mean response time and peak height. — [eLife reviewed preprint 111313](https://elifesciences.org/reviewed-preprints/111313v1/figures)
- Sanders & de Wild 2003 found a cooperative model beat logistic and simple Michaelis-Menten forms for ethylene versus O2 in tomato. This is relevant if an O2 term is added for sealed jars. — [AGRIS](https://agris.fao.org/search/en/records/65df159a0f3e94b9e5d4d21c)

### Inferences
Ranked shortlist for the Gwanpua-transfer model (equations and parameter counts are mine, derived from the cited mechanisms):

| Rank | Term | Equation (derived) | Extra states / params | Mechanism basis | Notes |
|---|---|---|---|---|---|
| 1 | First-order ACO-capacity (decay) state | dA/dt = k_d (f(1-f) - A); E_t = c·A | 1 state / 1 param (k_d) | ACO1/protein shutdown, Van de Poel 2012 | Tail slope tends to -k_d; rise still about r; c replaces the existing production scale |
| 2 | Shutdown logistic | E_t = c·f·(1-g), g logistic(r2, t2) | 0 states / 2 params | "Developmentally programmed" decline | Close to phenomenological; t2 may trade off with peak time |
| 3 | ACO self-inactivation | dOx/dt = s·f - k_i·E_t·Ox | 1 state / 1-2 params | Barlow 1997 (in vitro) | In-vivo timescale unproven |
| 4 | ACC pool + MACC sink | dC/dt = s·f - k_o·Ox·C - k_m·C | 1 state / 2-3 params | ETHY; Van de Poel 2014 MACC | Contradicted as a decline driver in tomato (ACC accumulates) |
| 5 | O2/CO2 jar term | E_t multiplied by O2/(K_O2+O2)·1/(1+CO2/K_CO2) | 0-2 states / 2 params | ETHY; Kubo 1996; Sanders & de Wild 2003 | Only for series with long sealed closures; needs jar metadata |

Phenomenological baselines. Standard functional forms. Only the Gaussian and Cauchy have a cited fruit-ethylene application in this search; the others are general shapes and should be reported as unsourced for ethylene.
- Two-exponential (Bateman): E(t) = A[exp(-k_f (t-t0)) - exp(-k_r (t-t0))] for t>t0. 4 params (A, k_r, k_f, t0). Log rise ≈ k_r and log fall ≈ -k_f map directly onto the observed slopes.
- Gamma-shaped peak: E(t) = A (t-t0)^a exp(-(t-t0)/θ). 4 params. Right-skewed.
- Log-normal peak: E(t) = A exp(-[ln((t-t0)/tm)]^2 / (2s^2)). 4 params.
- Weibull-density or log-logistic-density peaks: 3-4 params, right-skew controlled by the shape parameter.
- Exponentially modified Gaussian or skew-normal: 4 params, Gaussian rise with an exponential tail.
- Gaussian and Cauchy (symmetric, 3 params): fruit ethylene/respiration precedent (ISHS 1382_5). Use them as the "no-asymmetry" reference.
- A fair comparison: fit the Bateman form (closest analogue to option 1) and one symmetric form per series on log-efflux. Compare rise/fall slopes and an information criterion against the logistic-state model with and without k_d. Because the data have 13 series and few points each, keep added parameters shared across series, for example a common k_d, or k_d with an Arrhenius temperature dependence. Avoid per-series free shape parameters.
- Project constraint: the project instructions ask to preserve the five-state Gwanpua architecture unless a need is demonstrated. Option 1 adds a sixth state, or it can be written as a delay filter on the ethylene output. Option 2 adds no state. That makes option 2 the least invasive, and option 1 the best mechanistic match.

### Gaps
- No published fruit-ethylene study was found that fits gamma, Weibull, log-logistic, log-normal or skewed-Gaussian peaks to climacteric curves. These remain untested baselines here.
- The ISHS Gaussian/Cauchy paper (1382_5) details (species, equations, year) were not verified because the page returned HTTP 429.
- No source found with fitted values of an ethylene or ACO post-peak decay constant for tomato. Any k_d must be estimated from the project's own data, with a temperature dependence (Arrhenius or Q10) treated as an assumption.
