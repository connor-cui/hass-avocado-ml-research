# Transfer of mechanistic-model knowledge across conditions and species (pass 2, sub-question 3)

Researcher notes, AI-written (Claude), 6 Dec 2026. These notes build on pass 1 (`reports/Hass ML methods audit.md` and `research_notes/Hass ML methods audit/emulators_hierarchy_transfer.md`) and do not repeat it. Pass 1 already established several things: Hertog/Tijskens structure transfer, the Cohen & Saguy and Schwaab T_ref points, Kennedy-O'Hagan and Brynjarsdóttir discrepancy, Viswanathan multi-level calibration, Habermann amortised multilevel models, Riha LOGO-CV, and audit item 21 (tomato hierarchical Bayes with an informative Ea prior). New here are explicit borrowing priors, discount selection, conflict checks, borrowing metrics, cross-species Ea pooling, multi-task and meta-learning, and domain adaptation for amortised inference. Project facts come from `docs/ailsa_craig_STATUS.md` and the pass-1 audit, read and not edited.

**Verification tags** (same scale as pass 1):
- **full text**: the paper body, or a substantial part of it, was opened.
- **abstract**: the abstract or publisher/repository record was opened.
- **search-level**: only search snippets or listings were seen. Re-check before quoting.

Arithmetic marked "(this note's arithmetic)" is mine and is not from a source.

---

## Q1. Informative-prior transfer: power, commensurate and robust mixture (MAP) priors, setting the discount, and testing whether borrowing helped

### Takeaway
Clinical-trial statistics has a mature toolkit for borrowing from a "source" study. It has four parts: power priors with a discount a0 in [0, 1], commensurate priors with a precision τ linking source and target parameters, robust meta-analytic-predictive (MAP) mixture priors, and prior-data conflict checks. It also has published warnings on three points: a Beta prior on a0 barely learns, between-source variance cannot be estimated from one source, and uncalibrated borrowing inflates error rates. No application to crop, fruit or postharvest kinetics was found. The Hass-to-tomato use is therefore new in application. Which design is most defensible depends on there being only one source species, which is a weak position for estimating how much to borrow.

### Cited Findings
- **Power prior.** Ibrahim, Chen, Gwon & Chen, "The power prior: theory and applications", *Stat. Med.* 34(28):3724-3749, 2015, doi:10.1002/sim.6728 (PMC4626399). [search-level] — [UNC record](https://impact.unc.edu/impact7/node/600); [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4626399)
  - Raises the historical likelihood to a power a0 in [0, 1].
  - The review covers full, normalised, commensurate and "partial-discounting/partial-borrowing" variants. Partial borrowing means only some parameters borrow, which is the relevant case when Hass and tomato share only some parameters.
  - It notes the power prior is a "100% efficient information processing rule" in a defined sense.
- **Commensurate priors.** Hobbs, Carlin, Mandrekar & Sargent, *Biometrics* 67(3):1047-1056, 2011, doi:10.1111/j.1541-0420.2011.01564.x. [full text, PMC3134568] — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC3134568)
  - Structure: the current parameter θ ~ N(θ₀, 1/τ) around the historical θ₀. τ near 0 reverts to the vague prior; large τ pools the two datasets.
  - The LCPP variant ties a0 to τ through a Beta(g(τ), 1) prior, so commensurability drives the borrowing.
  - Priors on τ: Uniform(-30, 30) on log τ (LCP), or Cauchy(0, 30) on log τ (LCPP), chosen for fat tails.
  - The paper notes that the modified power prior, which puts a Beta hyperprior on a0, "can overattenuate" historical data.
  - In the normal power prior, a0·n0 is the effective number of historical observations. Example: the posterior median of a0 was 0.86 (95% CI 0.44-1.00).
  - Evaluation used coverage, Type I error and power, not bias or MSE.
    - With conflicting data, commensurate priors behaved close to no borrowing, while full borrowing pushed Type I error to about 0.8 at n = 60.
    - Uncalibrated LCPP Type I error was 0.368 at n = 15 and 0.184 at n = 60, against 0.05 with no borrowing. Calibrated tail probabilities restored 0.05.
  - Warning: with **one historical study, cross-study variability cannot be estimated reliably**. Hierarchical models then become overly sensitive to the variance hyperprior.
- **Robust MAP priors.** Schmidli, Gsteiger, Roychoudhury, O'Hagan, Spiegelhalter & Neuenschwander, "Robust meta-analytic-predictive priors in clinical trials with historical control information", *Biometrics* 70(4):1023-1032, 2014. [search-level: abstract fragments plus IDEAS record. The DOI 10.1111/biom.12242 was not shown on an opened page; verify] — [IDEAS](https://ideas.repec.org/a/bla/biomet/v70y2014i4p1023-1032.html); [BORIS](https://boris.unibe.ch/59957)
  - The MAP prior is the predictive distribution for a new study's parameter from a hierarchical meta-analysis of the historical studies.
  - Mixture priors with one vague component are "heavy-tailed and therefore robust" under prior-data conflict.
- **Discount selection is not innocuous.** Pawel, Aust, Held & Wagenmakers, "Normalized power priors always discount historical data", *Stat* 12(1), 2023, arXiv:2206.04379. [search-level] — [arXiv](https://arxiv.org/abs/2206.04379v2)
  - Under a Beta prior on a0 (normal and binomial models), the marginal posterior of a0 stays close to its prior.
  - "Complete pooling of historical and current data is impossible" under that setup.
  - Shen, Carvalho, Psioda & Ibrahim (Stat. Sinica preprint, arXiv:2302.14230) study optimal Beta priors for a0. For GLMs, the posterior of a0 converges to a point mass at 0 under any discrepancy. [search-level] — [arXiv](https://arxiv.org/pdf/2302.14230)
- **Prior-data conflict check.** Evans & Moshonov, "Checking for prior-data conflict", *Bayesian Analysis* 1(4):893-914, 2006, doi:10.1214/06-BA129. [search-level] — [Project Euclid PDF](https://projecteuclid.org/journals/bayesian-analysis/volume-1/issue-4/Checking-for-prior-data-conflict/10.1214/06-BA129.pdf)
  - Separates a wrong sampling model from a prior that puts its mass where the data rule out.
  - The check is a prior-predictive tail probability for a minimal sufficient statistic.
  - Prior-data conflict "can be overcome if sufficient data is available"; sampling-model failure cannot.
- **Conflict checks without a tractable likelihood.** Chakraborty, Nott & Evans, "Weakly informative priors and prior-data conflict checking for likelihood-free inference", arXiv:2202.09993, 2022. [abstract] — [arXiv](https://arxiv.org/abs/2202.09993)
  - The checks use prior-to-posterior KL divergences, computed with mixture approximations of the posterior and closed-form KL for mixtures. This makes calibration by Monte Carlo feasible.
  - The checks are also used to *choose* weakly informative priors.
- **Amortised borrowing exists in medicine.** Huang, Lee & He, "Amortized Data Borrowing with Exchangeability-Aware Neural Posterior Estimation", arXiv:2609.38902 (MLHC 2026). [abstract] — [arXiv](https://arxiv.org/abs/2609.38902)
  - NPE is pretrained on simulated current/external dataset pairs that span covariate shift, outcome drift and joint non-exchangeability. Borrowing is learned implicitly from those scenarios.
  - Reported results: up to about 5x lower bias than the best classical baseline under outcome drift, near-nominal Type I error, about 8 ms per dataset, and about 1,000x faster than MCMC borrowing.
  - Code: github.com/ChinHungScott/NPE-for-Bayesian-Dynamic-Borrowing-MLHC-.
- **Bayesian transfer-learning survey.** Suder, Xu & Dunson, "Bayesian Transfer Learning", arXiv:2312.13484 (submitted to *Stat. Sci.*). Framed around "how much information to transfer between domains", with a simulation comparison against frequentist methods. [search-level] — [arXiv](https://arxiv.org/abs/2312.13484v1)
- **Extrapolation review.** Wang, Mercier, Jullion, …, Posch, Zohar & Stallard, "Statistical methods for extrapolation from one population to another: a review", arXiv:2611.24850 (Nov 2026). [abstract] — [arXiv](https://arxiv.org/abs/2611.24850)
  - 218 approaches from 159 papers (Web of Science to 30 June 2025), grouped as Bayesian, frequentist or causal.
  - The evidence sources include *mechanistic* PK/PD data.
  - The abstract does not say how extrapolation validity is assessed.
- **Novelty search.** The query `"power prior" OR "commensurate prior" crop model OR postharvest OR fruit kinetics historical data borrowing` returned only clinical and general-statistics papers, and no crop, fruit or postharvest application. [search-level] — [search hits included arXiv:2105.05157, 2609.13976, 2204.05615](https://arxiv.org/pdf/2105.05157)

### Inferences
- **What can actually be borrowed from Hass.** The Hass NPE studies infer log Vmax, log kdiff_ref, log kclim_ref and logit fclim0. They do *not* infer Ea. The Hass Ea evidence is the Xavier harvest fit (58-63 kJ/mol, from effectively 2 harvests) and Gwanpua's published constants (pass-1 audit).
  - So a "Hass posterior" for Ea is a weak, nearly single-source prior. Hobbs et al.'s warning applies directly: a two-species hierarchy cannot estimate the between-species SD. Any τ or a0 learned from Hass plus tomato alone will reflect its hyperprior.
  - Practical consequence: treat τ or a0 as a **design grid with a fold-honest choice**, not as a parameter estimated from two species. Report the whole "borrowing curve".
- **The project already does power-prior-like borrowing.** The tomato warm-start winner is "template with CV prior strength 0.389" (STATUS). That is a discount chosen by cross-validation. The robust-MAP framing gives it a principled form on mechanistic parameters, not on a template curve, and adds a conflict diagnostic.
- **Partial borrowing is required.** Hass measures firmness and ethylene; tomato measures ethylene and hue. Only parameters with the same meaning in both species, such as Ea of the climacteric transition (if commensurate) or dimensionless shape parameters, can be borrowed. Lab-, species- and observation-specific parameters stay unborrowed.
- **A conflict check is cheap here.** The tomato likelihood is tractable. An Evans-Moshonov or prior-to-posterior-KL check needs only:
  1. draw Ea from the transferred prior;
  2. simulate tomato series with the other parameters at their fold estimates plus observed noise;
  3. refit;
  4. compare the observed KL with the simulated ones.

  This uses simulations only as a reference distribution for a test statistic. It never refits a model to its own trajectories as if they were measurements, so it respects AGENTS.md.

### Gaps
- I did not open the full texts of Schmidli 2014 or Evans & Moshonov 2006. The exact MAP-fitting procedure (for example the RBesT-style mixture approximation) and the conflict-check formula are uncited beyond the abstracts.
- I found no source that sets a power-prior discount across *species* rather than across trials of the same population.
- Gravestock & Held's empirical-Bayes power prior and RBesT were not opened, so neither is cited.

---

## Q2. Multi-task / hierarchical GPs and meta-learning across fruits, cultivars and labs

### Takeaway
Multi-task GPs (cultivar or environment as task) and hybrid "neural network predicts mechanistic-model parameters, shared across cultivars" designs exist in plant breeding and grape/wheat phenology. Meta-learning for dynamical systems (neural ODE processes, Neural Context Flows, iMODE) exists in ML benchmarks. No application to postharvest ripening was found. With 9-10 tomato series in 4-5 labs and 10 Hass barrels, the meta-learning methods are data-starved. The realistic transfer tool is a small multi-task GP: as a discrepancy on top of the mechanistic mean, or as the hardest non-mechanistic baseline.

### Cited Findings
- **Multi-task GP in plant breeding.** A maize multi-trait, multi-environment paper imputes missing phenotypes with a multi-task GP whose kernels measure trait, genotype and environment similarity. It reports higher imputation accuracy, and it cites Bonilla et al. (2007) for multi-task GP prediction. *Theor. Appl. Genet.*, doi:10.1007/s00122-016-2760-9 (from the URL). [search-level] — [Springer](https://link.springer.com/article/10.1007/s00122-016-2760-9)
- **Hybrid multi-task crop models.** Solow, Pesantez-Cabrera, Keller, Khot, Saisubramanian & Fern, "A Hybrid Modeling Framework for Crop Prediction Tasks via Dynamic Parameter Calibration and Multi-Task Learning", arXiv:2603.15411 (Mar 2026, rev. May 2026; preprint). [abstract] — [arXiv](https://arxiv.org/abs/2603.15411)
  - A neural network predicts the parameters of a differentiable biophysical model, and multi-task learning shares data across cultivars in data-limited settings.
  - Reported accuracy gains over deployed biophysical models: about 60% for phenology and about 40% for cold hardiness. The metric is not named in the abstract.
  - It supersedes the withdrawn arXiv:2508.03898 (Solow & Saisubramanian 2025). [abstract] — [arXiv](https://arxiv.org/abs/2508.03898)
  - A search snippet about the 2025 grape paper says naive pooling across cultivars did *worse* than per-cultivar models. [search-level, not confirmed in an opened abstract]
- **System-Aware Neural ODE Processes (SANODEP).** arXiv:2406.02352 (TMLR 2025). Extends Neural ODE Processes to meta-learn ODE systems from many trajectories, with a strong-prior variant for few-shot parameter estimation. [search-level] — [arXiv](https://arxiv.org/html/2406.02352v2)
- **Neural Context Flows.** Nzoyem, Barton & Deakin, arXiv:2405.02154 (ICLR 2025). [abstract] — [arXiv](https://arxiv.org/abs/2405.02154)
  - Meta-learning for neural ODEs whose unobserved physical parameters change between environments. Context vectors are coupled through a Taylor expansion.
  - Includes uncertainty estimation. State-of-the-art out-of-distribution results on 5 of 6 benchmarks.
- **iMODE.** arXiv:2301.00957. Gradient-based meta-learning with neural ODEs, used as a "Neural Gauge" to read physical parameters of an unseen system from its trajectories. [search-level] — [arXiv](https://arxiv.org/pdf/2301.00957)
- **Hierarchical Arrhenius priors elsewhere.**
  - A 2026 arXiv preprint (drug stability) puts a log-normal prior on Ea with an inverse-gamma hyperprior and says it extends naturally to hierarchical settings. arXiv:2611.17264. [search-level] — [arXiv](https://arxiv.org/pdf/2611.17264)
  - A 2026 preprint pools Arrhenius parameters for yoghurt protein denaturation by hierarchical meta-analysis (4 studies, 7 entries). [search-level] — [Preprints.org](https://www.preprints.org/manuscript/202611.2131)

### Inferences
- **Why meta-learning is a poor fit now.** NCF, SANODEP and iMODE learn across many environments, typically hundreds of trajectories. Here the real "tasks" are 9 tomato series and 10 Hass barrels.
  - Meta-training on simulator draws is allowed, because it is the same footing as NPE training. But a meta-learned context vector is then just an amortised posterior over the simulator's parameters, which Studies 2b and 2c already provide.
  - Meta-learning on real tasks would mean fitting to fewer than 20 curves.
  - Verdict: not worth a study now. Note it as "equivalent to design-conditioned NPE" in any discussion.
- **Multi-task GP with lab as task (ICM/LMC kernel)** is the natural transfer baseline for tomato LOLO. It shares curve shape across labs, gives a calibrated predictive distribution, and conditions on a held-out lab's first 2 points for the warm start.
- **Multi-task GP as discrepancy.** Putting the multi-task GP on the *residual* from the mechanistic mean is the combination of interest: Kennedy-O'Hagan discrepancy shared across labs through coregionalisation.
  - It tests whether lab differences are mostly shared shape error (mechanism misspecified the same way everywhere) or lab-specific.
  - Brynjarsdóttir & O'Hagan's warning (pass 1) still applies: the discrepancy needs informative priors, or it absorbs the kinetic parameters.

### Gaps
- No opened source applies multi-task GPs, neural processes or MAML-style meta-learning to postharvest, fruit-ripening or ethylene models. Searches: "meta-learning neural process ODE parameter inference physical systems few-shot arXiv", and "multi-task Gaussian process crop yield OR plant phenotype transfer across cultivars sites hierarchical GP".
- Bonilla et al. 2007 and the neural-process originals (Garnelo et al. 2018) were not opened, so they are not cited directly.
- The Solow et al. full text (which biophysical model, and performance on unseen cultivars) was not available from the abstract.

---

## Q3. Transfer of temperature dependence: Ea transfer, T_ref reparameterisation, identifiability with 2-3 temperatures, and "universal" activation energies

### Takeaway
The metabolic-theory value of about 0.65 eV (about 62.7 kJ/mol) is the *mean* of a right-skewed distribution: median 0.55 eV, range about 0.2-1.2 eV. Dell et al. themselves reject a universal Ea. So 0.65 eV is useful as the centre of a **weakly informative cross-species prior component**, not as a fixed value. The Hass Xavier estimate (58-63 kJ/mol = 0.60-0.65 eV) sits on the metabolic-theory mean. The tomato free fit (36.9 kJ/mol = 0.38 eV, CI about 0.02-1.04 eV) spans almost the whole ecological range, which shows the 20-25 °C tomato data carry almost no Ea information. Testing a transferred Ea needs a held-out temperature at least 10-15 °C away.

### Cited Findings
- **Systematic variation in Ea.** Dell, Pawar & Savage, "Systematic variation in the temperature dependence of physiological and ecological traits", *PNAS* 108(26):10591-10596, 2011, doi:10.1073/pnas.1015178108. [full text, PMC3127911] — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC3127911)
  - Data: 1,072 thermal responses, 112 traits, 309 species.
  - 374 "rise" responses: 87% fit Boltzmann-Arrhenius. Mean E = 0.66 ± 0.05 eV (95% CI), median 0.55 eV; "the majority of trait responses have activation energies below 0.66 eV".
  - 31 significant "falls" (deactivation): mean 1.15 ± 0.39 eV, median 0.65 eV.
  - E varies systematically: negative-motivation traits about 0.40 eV, population-level traits about 0.98 eV.
  - Responses had to span at least 5 °C (10 °C for unimodal ones), because linear and Arrhenius fits are hard to tell apart over smaller ranges.
  - Conclusion: metabolic theory "requires reassessment and modification".
  - From search snippets of the same paper: reaction activation energies for key metabolic reactions range from about 0.2 to 1.2 eV. [search-level for this sentence]
- **Commentary and follow-up.**
  - Huey & Kingsolver's companion PNAS commentary cautions that some of the variation in E reflects sampling error and the temperature range sampled. [search-level] — [PDF](https://jgking.web.unc.edu/wp-content/uploads/sites/1829/2012/06/HueyKingsolver.PNAS_.2011.pdf)
  - Pawar, Dell & Savage, "Real versus artificial variation in the thermal sensitivity of biological traits", *Am. Nat.* 2016, argue that much of the variation in E comes from the temperature ranges sampled. [search-level; DOI not seen] — [eScholarship](https://escholarship.org/uc/item/6r89g9k4)
- **Fruit-specific Ea values are scarce and context-bound.** A tomato ultrasound + UV-C study reports Ea of about 121-200 kJ/mol for colour, firmness and weight loss over 33.8-37.1 °C. This is a treatment context, not ripening-storage kinetics, and should not be used as a ripening prior. [search-level; attributed to Esua et al. 2019 in a search summary, possibly doi:10.1111/jfpp.14161, unverified] — [zendy listing](https://zendy.io/title/10.1111/jfpp.14161)
  - A PMC paper, "Modeling the metachronous ripening pattern of mature green tomato as affected by cultivar and storage temperature" (PMC9114344), looked like a multi-cultivar, multi-temperature tomato source, but the page was blocked by a browser check. [not opened] — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9114344/)
- **From pass 1, reused only as context.** Hertog et al. 2004 (doi:10.1016/j.postharvbio.2004.05.014) fitted tomato colour kinetics at 12, 15 and 18 °C across three cultivars with biological age as a random variable. [search-level in pass 1]
- **Novelty search.** "Bayesian hierarchical activation energy shared across cultivars fruit ripening Arrhenius informative prior respiration" found pieces (Arrhenius respiration fits per cultivar, a hierarchical Ea prior in drug stability, a yoghurt meta-analysis) but no fruit-ripening study that shares Ea hierarchically or transfers it as an informative prior. [search-level] — [arXiv:2611.17264](https://arxiv.org/pdf/2611.17264); [WUR apple multilevel](https://edepot.wur.nl/636763)

### Inferences (with this note's arithmetic)
- **Unit conversions** (1 eV per particle = 96.485 kJ/mol):
  - 0.65 eV = 62.7 kJ/mol; median 0.55 eV = 53.1 kJ/mol; range 0.2-1.2 eV = 19-116 kJ/mol.
  - Hass Xavier 58-63 kJ/mol = 0.60-0.65 eV.
  - Tomato Ea_clim 36.9 kJ/mol = 0.38 eV; its CI 1.8-100 kJ/mol = 0.02-1.04 eV.
- **How little 20 vs 25 °C says about Ea.**
  - Δ(1/T) between 20 and 25 °C is 5.72×10⁻⁵ K⁻¹. The 25/20 °C rate ratio is 1.29 at Ea = 36.9 kJ/mol and 1.54 at 62.7 kJ/mol. Telling these apart means resolving a 20% difference in a rate ratio across labs whose protocols differ.
  - SE(Ea) ≈ R·s/Δ(1/T), where s is the SE of the difference in log-rate between the two temperatures. With s = 0.14 (10% rate SE at each temperature): **SE(Ea) ≈ 20 kJ/mol for 20-25 °C**, about 16 kJ/mol for 12-18 °C (Hertog's range), and **about 6.3 kJ/mol for 5-20 °C** (the Hass range).
  - So a 3-temperature design inside 12-18 °C is barely better than 20-25 °C. The span matters more than the number of temperatures. Bayesian experimental design (audit item 22) should optimise the span.
- **The robust prior component.** A log-normal on Ea with median about 0.55 eV and a 95% range of about 0.2-1.2 eV (Dell) is a defensible, documented "vague" component for a robust mixture, better than a flat prior. It is a transferred assumption: Dell's database covers whole-organism and ecological traits, not detached-organ ripening.
- **High temperatures.** If any dataset goes above a thermal optimum, a pure Arrhenius rise is the wrong form. Dell measured separate "fall" energies of about 1.15 eV mean. Tomato data above about 30 °C would need a deactivation term. Whether any Ailsa Craig series goes that high is not stated in the files I read.

### Gaps
- I found no compiled, cross-fruit table of ripening-stage (climacteric-transition or colour) activation energies with uncertainties. Building the multi-source MAP prior (candidate C4) would require digitising one; that is not done.
- Gillooly et al. 2001 (the original 0.6-0.7 eV "universal temperature dependence" paper) was not opened.
- Whether the "Ea_clim" of the Gwanpua v2 tomato adaptation means the same biological quantity as Hass's climacteric Ea is a scientific assumption no source settles. The conflict check (Q1) is the empirical test.

---

## Q4. Domain adaptation and sim-to-real for amortised inference (moving NPE from Hass to tomato)

### Takeaway
Unsupervised domain adaptation for NPE (domain-adversarial or MMD alignment of summary embeddings) reduces the effect of *noise and unmodelled phenomena*, but *fails under prior misspecification* (Elsemüller et al. 2025). A Hass-to-tomato move is mainly a prior and parameter shift. So DA is contraindicated as the transfer mechanism. Self-consistency losses on unlabelled real data (Mishra et al., ICLR 2026) are more robust, but they need a pool of real target curves, and tomato has 9 series. The sound path is a tomato-specific simulation bank with its own prior. DA or self-consistency belongs only as an ablation against observation-noise shift, not species shift.

### Cited Findings
- **Elsemüller et al. 2025.** Elsemüller, Pratz, von Krause, Voss, Bürkner & Radev, "Does Unsupervised Domain Adaptation Improve the Robustness of Amortized Bayesian Inference? A Systematic Evaluation", arXiv:2502.04949 (TMLR 2025, per listings). [abstract] — [arXiv](https://arxiv.org/abs/2502.04949)
  - "Aligning summary spaces between domains effectively mitigates the impact of unmodeled phenomena or noise", but "the same alignment mechanism can lead to failures under prior misspecifications".
  - According to search listings, the paper adapts domain-adversarial networks to NPE. [search-level for the DANN detail]
- **Mishra et al. 2026.** Mishra, Habermann, Schmitt, Radev & Bürkner, "Robust Amortized Bayesian Inference with Self-Consistency Losses on Unlabeled Data", arXiv:2501.13483 (ICLR 2026). [abstract] — [arXiv](https://arxiv.org/abs/2501.13483)
  - Bayesian self-consistency is turned into strictly proper losses that need no ground-truth parameters. Training mixes labelled simulations with unlabelled data "from any source, including real data".
  - Robustness improves greatly out of simulation, and more simulations alone do not fix the out-of-simulation bias.
  - According to a search snippet from the PDF, NPE-DANN and NPE-MMD fail under prior misspecification while self-consistency keeps its gains. [search-level for that comparison]
- Pass 1 already covers robust NPE, MMD misspecification tests and SA-ABI, which are not repeated here.

### Inferences
- **No NPE transfer is needed for tomato.** Training a fresh, small NPE on a tomato-prior bank of the 5-state model would cost minutes to hours on a CPU, by analogy with the 120k Hass bank. Pass 1 recommends not treating tomato as "Hass plus domain shift", because the parameters differ in meaning and range.
- **Where DA could help.** It could address the *observation* gap: lab-specific measurement noise, headspace vs flow-through methods, and HSV-hue extraction differences. That is the "unmodelled noise" regime Elsemüller found DA helps. A defensible ablation: tomato NPE with and without DANN or MMD alignment toward the real series, scored by L-C2ST or SBC on held-out simulations plus LOLO predictive scores. Expect small gains, because only 9 real series are available for alignment.
- **Amortised borrowing as a combination.** NPE that takes (target lab data, other labs' data) and returns a posterior with learned borrowing (Huang et al. 2026) has been done for clinical scalar targets but not for ODE parameters. It is a stretch candidate (C9).

### Gaps
- I found no application of domain adaptation or self-consistency NPE to plant, crop or fruit models.
- I did not find out the minimum number of unlabelled real datasets these methods need; the abstracts do not say.

---

## Q5. How published work measures transfer success

### Takeaway
Fields differ, but six measures recur:
- (i) the held-out target's predictive performance with borrowing versus without, the "negative transfer" comparison;
- (ii) error rates and coverage under source-target conflict;
- (iii) how much was borrowed, as an effective sample size, overall and per source;
- (iv) prior-data conflict diagnostics;
- (v) prior-to-posterior contraction;
- (vi) in postharvest work, prediction on independent batches or seasons and a test of whether kinetic parameters can be shared.

The project should report all six for any borrowing study. With 4 labs, exact tests cannot reach p < 0.05, so the series level or the existing "direction in both clusters" rule must carry the inference.

### Cited Findings
- **Negative transfer.** Wang, Dai, Póczos & Carbonell, "Characterizing and Avoiding Negative Transfer", CVPR 2019, arXiv:1811.09751. Proposes a formal definition: transfer from "a less related source" hurts target performance. Their remedy filters unrelated source data adversarially. [abstract; the formal "negative transfer gap" definition not seen] — [arXiv](https://arxiv.org/abs/1811.09751)
- **Effective sample size of borrowing.** Neuenschwander, Weber, Schmidli & O'Hagan, "Predictively consistent prior effective sample sizes", *Biometrics* 76(2):578-587, 2020, arXiv:1907.04185. [search-level] — [IDEAS](https://ideas.repec.org/a/bla/biomet/v76y2020i2p578-587.html); [arXiv](https://arxiv.org/pdf/1907.04185)
  - Existing ESS definitions disagree for non-conjugate models.
  - Consistency criterion: the expected posterior ESS after N observations should equal the prior ESS plus N. The proposed ESS_ELIR (expected local-information-ratio) satisfies it.
  - The paper covers one-dimensional parameters only; multi-parameter ESS "requires further research".
- **Borrowing summaries.** Ohigashi, Murasaki & Gosho, arXiv:2605.27184 (May 2026), a scoping review of borrowing quantification with multiple historical sources. [abstract] — [arXiv](https://arxiv.org/abs/2605.27184)
  - Covers effective historical sample size overall, plus source-level summaries from power priors, multisource exchangeability models, Dirichlet-process mixtures and bias models.
  - Recommends reporting estimates "together with overall and source-specific borrowing summaries".
  - Warns that methods with similar estimates can borrow very different amounts from different sources.
- **Clinical borrowing metrics.**
  - Hobbs 2011: coverage, Type I error and power under conflict. [full text] — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC3134568)
  - Huang 2026: bias, Type I error and runtime. [abstract] — [arXiv](https://arxiv.org/abs/2609.38902)
- **Conflict diagnostics.** Evans & Moshonov 2006 [search-level] and Chakraborty, Nott & Evans 2022 [abstract] (links in Q1).
- **Contraction as a transfer measure.** A 3-PG forest-model calibration across 12 tree species reports posterior ranges averaging 69% of prior ranges. [search-level] — [Springer](https://link.springer.com/article/10.1007/s10342-021-01370-3)
- **Crop multi-task transfer.** Reported as accuracy gains over deployed biophysical models (Solow et al. 2026). [abstract] — [arXiv](https://arxiv.org/abs/2603.15411)
- **Postharvest transfer.** Independent batches, variance explained, and whether parameters are generic (Hertog 2016, 2004). [pass 1, search-level]

### Inferences
- **Proposed transfer scorecard for every borrowing arm, computed per LOLO fold:**
  1. CRPS and log predictive density on the held-out lab, cold and warm (first 2 points);
  2. the **negative-transfer gap**: score with borrowing minus score without, per lab, with the count of labs where it is positive (harm);
  3. 50% and 90% coverage;
  4. ESS_ELIR of the transferred Ea prior, expressed in tomato-series equivalents (Fisher information per series from the fold fit);
  5. posterior weight on the informative mixture component;
  6. prior-data conflict p-value;
  7. Ea contraction (1 − posterior variance ÷ prior variance).
- **The exact-test limit with 4 labs** (this note's arithmetic): a sign-flip test over 4 labs has 16 patterns, so the smallest one-sided p is 1/16 = 0.0625. With 5 labs it is 1/32 = 0.031. The primary inference must therefore use:
  - the preregistered effect rule ("direction in both clusters", already amended 12-05);
  - a series-level paired bootstrap (9 series) labelled as clustered;
  - or a Bayesian ROPE comparison.

  It must not use a lab-level significance test.

### Gaps
- No opened postharvest paper reports ESS of borrowed information, negative-transfer gaps or conflict checks.
- Neuenschwander's ESS_ELIR is defined for one parameter; Ea alone qualifies, but joint borrowing does not.

---

## Q6. Candidate methods and combinations (the brief's 7 items), combinations not found in the literature, and the top-10 ranking

### Takeaway
The highest value per unit of effort is a single preregistered **borrowing study** on the tomato LOLO data. Its arms: no borrowing / robust-mixture Ea prior / power-prior discount curve / commensurate fixed-τ / Hass Ea fixed / 0.65 eV fixed. It also replaces the ad hoc "CV prior strength" with a **robust MAP prior across labs**, and reports the Q5 scorecard against the existing hardest baselines. All of this runs on small scipy/PyTorch fits and can run alongside Study 2c. The definitive test of whether fitted Ea values carry over (a held-out temperature) depends on finding published multi-temperature data and is the main data gap.

### Cited Findings
- The sources for each candidate are cited in Q1-Q5 above; the write-ups below reference them by name. Project baselines are from `docs/ailsa_craig_STATUS.md`:
  - cold: mean curve (h = 2 d), 0.840 mean per-lab log-RMSE;
  - warm: template with CV prior strength, 0.389;
  - "observed-noise bank" non-mechanistic control: 0.765;
  - Gwanpua v2 alone, cold: 1.161;
  - cold 90% coverage: Gwanpua v2 72%, mean curve 89%.

### Inferences: candidate write-ups

**C1. Robust mixture (MAP-style) Ea prior, Hass to tomato, with a conflict check**
1. *What:* prior = w·(Hass Ea distribution: Xavier 58-63 kJ/mol widened for 2-harvest uncertainty, or Gwanpua's published value with an SE) + (1−w)·(Dell-based log-normal, median 0.55 eV, 95% range about 0.2-1.2 eV), with T_ref at the data centre. The posterior weight on the Hass component measures commensurability. Core citation: Schmidli et al. 2014; vague component from Dell et al. 2011.
2. *Builds on:* the Ailsa Craig `_x4`/`_scr` LOLO pipeline (Gwanpua v2 fits), audit item 21, and the Hass Xavier Ea result.
3. *New question:* is tomato's climacteric temperature sensitivity commensurate with avocado's? Does importing it improve held-out-lab prediction, or does it cause negative transfer?
4. *Novelty:* not found. Searches: the power/commensurate + crop/postharvest/fruit query, and the hierarchical-Ea fruit query (Q1, Q3).
5. *Feasibility:* scipy plus a 1-D Ea grid profile (or NumPyro, or PyTorch Laplace). The mixture posterior weight is w·m₁ / (w·m₁ + (1−w)·m₀), with marginal likelihoods from the Ea profile by quadrature (standard Bayes). Cost: about 20-40 grid points × current LOLO cost per arm; RAM under 300 MB. Hardest step: making the Hass Ea and the tomato Ea_clim refer to the same reaction step in the model.
6. *Criteria:*
   - Success: mean LOLO CRPS improves on no-borrowing in the preregistered direction in both lab clusters, with no lab's negative-transfer gap above a preset margin (for example +5% log-RMSE).
   - Kill: conflict p < 0.05 in at least half the folds, or ESS_ELIR < 0.5 series-equivalents in every fold. Report "no transferable Ea signal".
   - Hardest baseline: mean curve (cold) and template-CV prior (warm).
7. *Risks:*
   - With 20-25 °C data, the likelihood is nearly flat in Ea. The posterior weight then stays near w (Pawel-type non-learning), and prediction barely changes. That is a legitimate "uninformative" result, not a success.
   - Ea compensation with kclim_ref if T_ref is not centred.

**C2. Partial-borrowing power prior: the discount curve as the result**
1. *What:* raise the Hass likelihood for the shared parameters only to a0 in {0, 0.1, 0.25, 0.5, 1}, choose a0 by inner LOLO inside the training labs, and report the outer-fold score against a0. Core citation: Ibrahim et al. 2015. Avoid Beta priors on a0, after Pawel et al. 2023.
2. *Builds on:* same as C1. It needs the Hass likelihood (Xavier/Gwanpua data and code) to be callable alongside the tomato fits.
3. *New question:* *how much* Hass information helps tomato; the shape of the borrowing curve.
4. *Novelty:* not found (same searches).
5. *Feasibility:* 5 a0 values × folds × joint Hass+tomato fit. Hours on a CPU; RAM under 500 MB. Hardest step: the joint likelihood with Hass-specific nuisance parameters.
6. *Criteria:* success if the inner-CV-chosen a0 > 0 *and* the outer score beats a0 = 0 under the dev rule. Kill if the curve is flat or monotone toward a0 = 0. Hardest baseline: a0 = 0 (no borrowing), plus the mean curve.
7. *Risks:* the Hass data dominate if n_Hass ≫ n_tomato, so the a0 scale is not comparable to "series-equivalents" unless converted through ESS. Nested CV with 3-4 training labs is very noisy.

**C3. Commensurate prior with fixed τ grid (two-species hierarchy)**
1. *What:* θ_tomato ~ N(θ_Hass, 1/τ) on standardised shared parameters, with τ on a fixed grid rather than estimated, because Hobbs et al. warn that one source cannot identify between-study variance. Core citation: Hobbs et al. 2011.
2. *Builds on:* C1/C2 code. It is the same study as an extra arm.
3. *New question:* whether *several* shared parameters (Ea plus dimensionless shape terms) can be borrowed jointly. C1 covers Ea only.
4. *Novelty:* not found.
5. *Feasibility:* identical to C2.
6. *Criteria:* as C2, with τ in place of a0. Report the scorecard per τ.
7. *Risks:* parameters like Km_clim are not identifiable in tomato (STATUS), so borrowing them just copies the Hass value. Restrict to the identifiable combinations.

**C4. Multi-source MAP Ea prior from a literature compilation (testing the "universal Ea" idea for ripening)**
1. *What:* compile published Arrhenius Ea values (with SEs) for ripening or respiration steps across climacteric fruits. Fit a hierarchical meta-analysis to get the predictive Ea for a new fruit, robustify it, and use it as the tomato prior. Arms: MAP, Dell-only, and fixed 0.65 eV. Core citations: Schmidli et al. 2014; Dell et al. 2011.
2. *Builds on:* C1 infrastructure and the project's literature folders.
3. *New question:* does a cross-fruit Ea distribution predict tomato better than avocado alone? Is ripening's Ea near the metabolic-theory mean?
4. *Novelty:* not found for fruit. A hierarchical Ea meta-analysis exists for yoghurt (search-level).
5. *Feasibility:* compute is trivial. The cost is digitising perhaps 10-30 Ea values and harmonising process definitions, which is the hardest step.
6. *Criteria:* success if the MAP arm beats the Hass-only arm (C1) under the dev rule without negative transfer. Kill if fewer than 6 usable, process-matched Ea values are found.
7. *Risks:* apples-to-oranges processes (respiration vs colour vs climacteric onset); publication bias toward clean Arrhenius fits; the temperature-range artefact (Pawar 2016).

**C5. Held-out-temperature test of transferred Ea (tomato and Hass)**
1. *What:* fit at some temperatures, predict an unseen temperature with each Ea arm (free, Hass-fixed, C1 robust mixture, 0.65 eV, none). This is the only direct test that fitted values carry over. Core: Cohen & Saguy and Schwaab (pass 1), Dell 2011.
2. *Builds on:*
   - Tomato: needs published series at ≥2 temperatures at least 10 °C apart. Candidates: Hertog 2004 (12-18 °C, colour, other cultivars), PMC9114344 (unopened), or any Ailsa Craig lab with a non-20-25 °C arm (not stated in the files read).
   - Hass: Eaks 1983 temperatures via Study 2c's design-conditioned set. Ea is fixed in 2c, so this is an exact-likelihood fit with Ea free under the arms.
3. *New question:* does avocado-derived temperature sensitivity predict tomato or Hass behaviour at a temperature the fit never saw? This is the project's headline transfer claim.
4. *Novelty:* not found. Pass 1 found no postharvest SciML paper testing held-out temperatures.
5. *Feasibility:*
   - Hass: about 6 ms per simulation, so MCMC or optimisation is minutes to hours, with small RAM but CPU contention with the 2c bank.
   - Tomato: depends on finding the data. Hardest step: data availability.
6. *Criteria:* success if the transferred-Ea arm's CRPS at the held-out temperature beats the free-Ea arm and the "no temperature effect" arm in the preregistered direction. Kill if the held-out temperature is less than 10 °C from the training range: SE(Ea) is about 16-20 kJ/mol there (Q3 arithmetic), so the test is uninformative.
7. *Risks:* cultivar confounding (Hertog's cultivars are not Ailsa Craig); chilling injury below about 10-12 °C for tomato changes the mechanism, not just the rate; Eaks pre-storage histories.

**C6. Robust MAP prior across labs for the LOLO held-out lab (replacing "CV prior strength")**
1. *What:* treat the training labs as "historical studies". Fit a hierarchical model on lab-level starting ripeness (distance to threshold f*(T)) and shared kinetics, take the predictive distribution for a new lab, mix it with a vague component, and update on the held-out lab's first 2 points for the warm start. Core: Schmidli et al. 2014; pass-1 audit item 21.
2. *Builds on:* the existing warm-start "template with CV prior strength 0.389" and audit item 21.
3. *New question:* does a principled, mechanistic between-lab predictive prior beat a tuned template? How much does each lab borrow (source-level summaries, after Ohigashi 2026)?
4. *Novelty:* not found in postharvest work. The method is standard in clinical trials.
5. *Feasibility:* NumPyro, or a PyTorch/scipy Laplace fallback. 3-4 training labs per fold make the between-lab SD prior-sensitive (Hobbs), so use two τ priors. Minutes to hours; RAM under 500 MB.
6. *Criteria:* success if the warm-start CRPS beats the template-CV baseline (0.389 log-RMSE equivalent) in both clusters, with 90% coverage within ±10 points of nominal. Kill if cold coverage stays below 80% (Gwanpua v2 is at 72%). Hardest baseline: template with CV prior strength.
7. *Risks:* the threshold behaviour (pooled starting ripeness 0.1375 vs f* 0.1396) makes the predictive distribution bimodal (ripens vs never ripens). The mixture must capture that. Few labs.

**C7. Multi-task GP discrepancy with lab as task, over the mechanistic mean (plus a plain multi-task GP baseline)**
1. *What:* y_lab(t) = Gwanpua-v2 mean(t; shared θ) + δ_lab(t), with δ a coregionalised (ICM) GP across labs; the plain version drops the mechanistic mean. Core: Kennedy & O'Hagan discrepancy (pass 1); multi-task GP (Bonilla 2007, via the maize citing paper).
2. *Builds on:* the LOLO pipeline, the mean-curve baseline, and the cold residual KRR (STATUS calls it provisional and leaky; the GP is a principled successor).
3. *New question:* is the mechanism's error shared across labs (a structural misspecification that transfers) or lab-specific?
4. *Novelty:* not found for ripening curves. Searched: the multi-task GP crop/phenotype query.
5. *Feasibility:* hand-rolled PyTorch or GPyTorch with about 100 points; seconds to minutes; RAM under 200 MB.
6. *Criteria:* success if CRPS beats the mean curve (0.840) and the observed-noise bank (0.765) cold. Kill if the GP-only variant ties the mechanistic-mean variant: the mechanism then adds nothing. Hardest baseline: the observed-noise bank.
7. *Risks:* discrepancy-parameter confounding without informative priors (Brynjarsdóttir & O'Hagan); a nested-fold requirement to avoid the second-order leak that affected KRR.

**C8. Transfer scorecard and borrowing audit layer (wraps C1-C7)**
1. *What:* compute per fold: the negative-transfer gap, ESS_ELIR in series-equivalents, mixture weight, conflict p (prior-to-posterior KL, after Chakraborty et al.), Ea contraction, and source-level borrowing. Core: Wang 2019; Neuenschwander 2020; Ohigashi 2026; Evans & Moshonov 2006.
2. *Builds on:* existing LOLO outputs and Study 3b.
3. *New question:* not a new model. It makes "transfer helped" a checkable claim.
4. *Novelty:* not found in postharvest work.
5. *Feasibility:* conflict-check reference distributions need about 100-200 simulate-and-refit replicates per fold, at minutes to hours; everything else is post-processing.
6. *Criteria:* not applicable, but must be preregistered with C1-C6.
7. *Risks:* ESS_ELIR is 1-D only; the conflict check depends on the chosen discrepancy statistic.

**C9 (stretch). Amortised borrowing NPE for ODE parameters**
1. *What:* train an NPE on simulated (target-lab, source-labs) dataset pairs spanning commensurate and non-exchangeable scenarios, so it outputs the target lab's posterior with learned borrowing in one pass. Core: Huang et al. 2026; Habermann et al. 2025 (pass 1).
2. *Builds on:* Study 2b/2c NPE code and C6's hierarchy.
3. *New question:* can borrowing strength itself be amortised for a mechanistic ripening model, giving instant LOLO and robust behaviour under lab shift?
4. *Novelty:* done for clinical scalar targets (Huang 2026); not found for ODE or fruit models.
5. *Feasibility:* a set-encoder plus MDN in PyTorch; a 50-120k simulation bank; RAM about 1 GB during training. **Competes with 2c.** Hardest step: designing the simulated non-exchangeability scenarios without defining the answer in advance.
6. *Criteria:* success if it matches C6's exact posterior (C2ST at most 0.6) and C6's LOLO CRPS. Kill if SBC fails or C2ST exceeds 0.7.
7. *Risks:* prior misspecification of the scenario generator, the same failure mode Elsemüller found for DA.

**C10 (ablation only). Domain-adaptation or self-consistency NPE against observation-protocol shift**
1. *What:* a tomato NPE with a DANN, MMD or self-consistency loss using the real series as unlabelled data. Core: Elsemüller et al. 2025; Mishra et al. 2026.
2. *Builds on:* a tomato simulation bank, which would be new.
3. *New question:* can lab-protocol noise differences be absorbed without prior shift?
4. *Novelty:* not found in plant science.
5. *Feasibility:* small networks; RAM about 0.5-1 GB; **competes with 2c**. Hardest step: 9 unlabelled series are too few to align distributions.
6. *Criteria:* success if LOLO CRPS and L-C2ST improve over plain tomato NPE. Kill if aligned and plain NPE disagree beyond posterior width on held-out simulations (DA damage).
7. *Risks:* explicitly contraindicated for the Hass-to-tomato *species* move (prior shift).

**Not recommended:** meta-learning (NCF, SANODEP, iMODE, MAML) on real tasks. There are too few curves, and on simulator tasks it reduces to design-conditioned NPE (Q2).

### Combinations not found in the literature (absence of evidence, December 2026)
Each search is listed in Q1-Q4. None of these was found in fruit, postharvest or crop modelling:
- (a) power, commensurate or robust-MAP priors carrying a mechanistic posterior from one fruit species to another;
- (b) prior-data conflict checks or borrowing ESS reported for a postharvest model;
- (c) hierarchical or cross-species Ea priors for ripening;
- (d) a held-out-temperature test of a transferred Ea;
- (e) a multi-task GP discrepancy across labs over a ripening ODE;
- (f) domain-adapted or self-consistent NPE for plant models;
- (g) amortised borrowing NPE for ODE parameters.

Caveat: these are short web searches, not a systematic review. Re-run them on Scopus or OpenAlex before any novelty claim.

### Top-10 ranking by value per unit effort
"Parallel with 2c" means small RAM (under about 0.5 GB) and one CPU core, so it can run during the 2c bank or training.

| Rank | Candidate | Effort | Parallel with 2c? |
|---|---|---|---|
| 1 | C8 scorecard (preregister first; cheap post-processing plus conflict refits) | Low | Yes |
| 2 | C6 robust MAP prior across labs (replaces CV prior strength) | Low-medium | Yes |
| 3 | C1 robust mixture Ea prior with conflict check | Low-medium | Yes |
| 4 | C7 multi-task GP discrepancy and multi-task GP baseline | Low | Yes |
| 5 | C2 power-prior discount curve (arm of the C1 protocol) | Medium | Yes (single core) |
| 6 | C3 commensurate fixed-τ (arm of the C1 protocol) | Low once C2 exists | Yes |
| 7 | C5 held-out-temperature Ea test (Hass part now; tomato part once data are found) | Medium; data-limited | Hass: RAM yes, CPU contention, so prefer after the bank. Tomato: yes |
| 8 | C4 multi-source literature MAP Ea | Medium (digitising) | Yes (no compute) |
| 9 | C9 amortised borrowing NPE | High | No (about 1 GB training) |
| 10 | C10 domain-adaptation or self-consistency NPE ablation | Medium-high | No |

Recommended packaging: one hashed "tomato borrowing" protocol covering C1 + C2 + C3 + C6 + C7, with C8 as its reporting layer and one primary comparison (C6 or C1 vs no borrowing). This follows the audit's "one primary comparison per protocol" rule. C5-Hass should get its own protocol after the 2c test is scored, so the Eaks data are not used twice.

### Gaps
- Runtimes are estimates. STATUS gives no per-LOLO-pass timing, so "× current LOLO cost" cannot be turned into hours.
- Whether any Ailsa Craig lab, or another published tomato source, has a temperature arm at least 10 °C from 20-25 °C is unknown. This decides whether C5-tomato is possible.
- None of the borrowing methods has a maintained Python package verified here. RBesT, psborrow2 and NPP are R. In Python, C1-C3 and C6 must be hand-coded (NumPyro, or a PyTorch/scipy fallback). Only Huang et al.'s NPE code is public (repository not opened).
