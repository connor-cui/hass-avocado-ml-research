# Hybrid mechanistic + machine-learning forecasting for small biological / postharvest datasets

Scope note (researcher, 6 Dec 2026): about 20 web searches and fetches. Several publisher pages (ScienceDirect) returned HTTP 403, so for some papers only abstracts or landing pages were read. Where a detail comes only from an abstract, the note says so. Items marked "known reference, not re-fetched" are well-established papers cited from background knowledge with their standard DOI; their content was not re-checked in this session.

Project context used for the inferences: about 15-25 digitised ethylene series of 3-10 points from about 5-9 labs (Ailsa Craig tomato), a Gwanpua 2018 ODE transferred from avocado, and a pre-registered external test A in which the pure mechanism had the best cold-start curve shape and an empirical template with a cross-validated prior won warm start in one of 2 clusters.

## 1. Which hybrid approaches have been used in postharvest / fruit ripening and quality prediction, with what data sizes and validation?

### Takeaway
Postharvest hybrid work is mostly (a) physics-based digital twins (heat/mass transfer plus kinetic quality models, scenario tools rather than statistically validated forecasters), (b) kinetic models with biological-variability random effects (Hertog/Schouten school, effectively NLME), and (c) a very recent (2025-2026) wave of "SciML" kinetic + neural-network hybrids. I found no postharvest hybrid study that forecasts ethylene time courses and is externally validated across labs. Most report in-sample or random-split performance on data from one lab.

### Cited Findings
**Kinetic + neural-network hybrids (SciML), 2025-2026 (recent)**
- Guo, X., Harbers, C.J., Heuer, H.E.J.M., Min, Q., Liu, Y., Woltering, E.J., Marcelis, L.F.M. & van der Sman, R.G.M. (2026). A generic scientific machine learning framework for fruit and vegetable quality prediction. *Postharvest Biology and Technology* 234, 114103. DOI 10.1016/j.postharvbio.2025.114103. It proposes a decision tree for choosing between kinetic, data-driven and hybrid models. In a proof of concept on *synthetic* quality-decay data, adding kinetic knowledge to a neural network improved accuracy and extrapolation over time. A real case study on overall visual quality of greenhouse tomatoes "showed similar benefits". The authors present SciML as complementary, not a replacement, and say model choice still needs human judgement. — [WUR record](https://research.wur.nl/en/publications/a-generic-scientific-machine-learning-framework-for-fruit-and-veg/)
- A search summary of the same paper says it compares two purely data-driven models, two kinetic models and one hybrid ("KiNN") for tomato overall visual quality. — [ScienceDirect listing via search](https://sciencedirect.com/science/article/pii/S092552142500715X) (the full text was blocked with 403, so sample sizes and the validation split are **not verified**)
- Smit et al. (2026), a sweet-cherry shelf-life study, combines physics-based respiration and gas-exchange modelling with data-driven learning to estimate remaining shelf life (only the search snippet was seen). — [WSU PDF](https://wpcdn.web.wsu.edu/wp-labs/uploads/sites/1254/2026/07/2026_Smit_FPSL_Shelf-Life_Cherries.pdf)
- A physics-guided network for cucumber and mushroom quality uses Fick's second law of diffusion. The authors say this reduces reliance on large training sets. — [arXiv 2403.08653](https://arxiv.org/html/2403.08653v1)
- A 2026 PINN for oil-palm ripeness classification puts a chlorophyll-based red/green pixel ratio into both the architecture and the loss. It targets limited, imbalanced image data and is compared with a pure CNN. — [Electronics 15(3):671](https://www.mdpi.com/2079-9292/15/3/671)

**Physics-based digital twins (Defraeye group, Empa)**
- Defraeye, T. et al. (2021). "Digital twins are coming: Will we need them in supply chains of fresh horticultural produce?" *Trends in Food Science & Technology*. A digital twin is defined as a virtual representation of the produce. Physics-based twins give insight into physical, biochemical, microbiological and physiological processes. — [engrXiv preprint, DOI 10.31224/2319](https://doi.org/10.31224/2319); [BL catalogue](https://eld.bl.uk/catalog/100122619955_0x000001)
- Shrivastava et al. (2022), *Nature Food*: a physics-based digital twin of citrus used to identify when, why and how much quality and marketability are lost in export chains. — [Nature Food, DOI 10.1038/s43016-022-00497-9](https://www.nature.com/articles/s43016-022-00497-9)
- Onwude et al. (2024), *Scientific Reports*: a physics-driven replica of the whole Valencia orange value chain, used to test how pre-harvest weather affects postharvest quality. — [DOAJ](https://doaj.org/article/7586e8054668403aaaf173a8e9a90182)
- Shoji et al. (2022) compared cold-chain measures with physics-based twins of imported produce. — [AGRIS](https://agris.fao.org/search/en/providers/122535/records/65df58cf0f3e94b9e5d79b3b)
- These twins are scenario and what-if tools. The abstracts seen do not report external predictive validation of the kind the tomato project runs. (Inference from the abstracts; full texts were not read.)

**Kinetic models with biological variability (effectively NLME)**
- The Hertog/Schouten approach treats biological variation as a per-fruit "biological shift factor" (Δt), a random time offset. Other parameters are fixed effects shared across fruit (Schouten et al. 2002, 2004, 2009; Hertog et al. 2002, 2004, 2007, as reviewed in the theses retrieved). — [Massey thesis](https://mro.massey.ac.nz/bitstreams/a628ea30-3c97-4c80-b847-23efdaaf8ded/download); [Univ. Algarve repository](https://sapientia.ualg.pt/bitstreams/f5ae5ab9-4518-4c38-b1e2-988dd6775141/download)
- In an avocado softening model (Pedreschi, Hertog et al.), two fruit-specific parameters (firmness at harvest F0 and enzyme complex E0) captured the variation. The model explained 87.6% of variance at batch level and 93.5% at individual-fruit level. These are calibration fits, not out-of-sample results. — [Univ. Algarve repository](https://sapientia.ualg.pt/bitstreams/f5ae5ab9-4518-4c38-b1e2-988dd6775141/download)
- In melon near-isogenic lines, NLME regression found the firmness-decay rate constant was shared across lines. Differences were mainly in the asymptotic end value. — [TEC Costa Rica record](https://orion.tec.ac.cr/en/publications/postharvest-firmness-behaviour-of-near-isogenic-lines-of-melon/)

**General method papers (classic background)**
- Kennedy, M.C. & O'Hagan, A. (2001). Bayesian calibration of computer models. *JRSS B* 63(3):425-464. DOI 10.1111/1467-9868.00294. This is the GP model-discrepancy framework. — [DOI](https://doi.org/10.1111/1467-9868.00294) (known reference, not re-fetched)
- Rackauckas, C. et al. (2020/2021). Universal Differential Equations for Scientific Machine Learning. arXiv 2001.04385. A UDE is a differential equation defined fully or partly by a universal approximator. It is motivated by deep learning being inaccurate on small training sets. The claims of data-efficient training and extrapolation are the authors' own. — [arXiv](https://arxiv.org/abs/2001.04385v4)
- Raissi, M., Perdikaris, P. & Karniadakis, G.E. (2019). Physics-informed neural networks. *J. Comput. Phys.* 378:686-707. DOI 10.1016/j.jcp.2018.10.045. — [DOI](https://doi.org/10.1016/j.jcp.2018.10.045) (known reference, not re-fetched)
- Chen, R.T.Q. et al. (2018). Neural Ordinary Differential Equations. NeurIPS. arXiv 1806.07366. — [arXiv](https://arxiv.org/abs/1806.07366) (known reference, not re-fetched)

### Inferences
- The closest published analogue to this project is the 2026 Guo et al. SciML tomato paper. Its positive tomato result is for a quality score (overall visual quality) within one greenhouse source. It is not evidence that hybrids beat empirical baselines under leave-one-lab-out testing.
- The Hertog "biological shift factor" is directly relevant. Ethylene-peak timing that differs by lab or batch is exactly the kind of variation a per-series random time shift absorbs. It also has a long postharvest pedigree, so the project would not be inventing a pathway.
- Digital twins are not the right comparison for ethylene forecasting accuracy. They are scenario simulators, and their evidence base is not predictive validation.

### Gaps
- Sample sizes, train/test split and error metrics for the Guo et al. (2026) tomato case study and the KiNN name could not be verified (publisher 403).
- I found no paper that applies a UDE, neural ODE or PINN to climacteric ethylene production time courses. The project would be first, which also means there is no prior evidence it works.
- I did not retrieve the Gwanpua group's own follow-ups, if any exist.

## 2. With very small data (tens of short series), what works best: hierarchical/NLME, informative priors and transfer, discrepancy terms, or simple baselines? Are there benchmarks?

### Takeaway
The evidence consistently says flexible neural hybrids (UDE, neural ODE, PINN) degrade sharply with sparse, noisy data, are hard to identify, and often lose to simple baselines. Partial pooling (hierarchical/NLME) with informative priors is the best-supported approach for tens of short grouped series. Benefits depend on the crop and dataset. GP discrepancy terms are confounded with the mechanistic parameters unless priors are strong. No benchmark was found that compares mechanistic, ML and hybrid models on data as small as this project's with grouped (lab-level) validation.

### Cited Findings
**Neural hybrids with sparse data (systems biology, recent)**
- Philipps, M., Schmid, N. & Hasenauer, J. (2025). Current state and open problems in universal differential equations for systems biology. *npj Systems Biology and Applications*. DOI 10.1038/s41540-025-00550-w. — [PMC12398592](https://pmc.ncbi.nlm.nih.gov/articles/PMC12398592/)
  - Synthetic glycolysis tests used 8 to 61 points per observable and 5-35% noise, with 10,000 multistarts per setting. Performance and convergence worsened as noise rose or data fell, regardless of network size or hyperparameters. Under poor data, UDEs recovered damped instead of sustained oscillations.
  - Weight-decay regularisation mattered most. Fits with 1 < λ < 10 were more than 4x as likely to succeed as unregularised fits. Even so, regularisation "did not reliably recover the true mechanisms".
  - Single-start training failed, and only a fraction of multistarts generalised. The neural-network component was often non-identifiable. On real STAT5 data (16 points, split 4:1), fitted mechanistic parameters differed from published values.
  - Open problems listed: overfitting without a test set, non-identifiability, negative concentrations (non-negativity constraints needed), and the cost of multistart.
- Schmid, N., Fernandes del Pozo, D., Waegeman, W. & Hasenauer, J. (2025). Assessment of uncertainty quantification in universal differential equations. *Phil. Trans. R. Soc. A*. It notes UDEs can be over-parametrised with correlated parameters. — [Univ. Bonn listing](https://www.immunosensation.de/publications/assessment-of-uncertainty-quantification-in-universal-differential-equations)
- Philipps et al. (2024), IFAC: non-negative UDEs, because standard UDEs can produce negative concentrations. — [arXiv 2406.14246](https://arxiv.org/abs/2406.14246)

**Benchmarks**
- Physiome-ODE (2025, arXiv 2502.07489) has 50 irregularly sampled datasets generated from published biology ODE models. On the clinical datasets, a time-constant baseline beat neural-ODE models. On the ODE-generated datasets, neural ODEs often won. The authors argue that non-ODE models can beat ODE-based ones when training data are limited, even when the truth is an ODE. — [arXiv 2502.07489v2](https://arxiv.org/html/2502.07489v2)
- "How (Not) to Hybridize Neural and Mechanistic Models for Epidemiological Forecasting" (Su, Lee, Cui & Ramakrishnan; arXiv 2602.06323, v3 Aug 2026). Many apparently simple couplings fail under partial observability and shifting dynamics. Robustness required making non-stationarity explicit. The authors report a 21-63% RMSE reduction over the strongest default-configured baseline on 5 datasets (their own benchmark; baseline not named in the abstract). — [arXiv](https://arxiv.org/abs/2602.06323)
- Katsuba, Rudenko, Bugaev & Tarakanov (Nov 2026, arXiv 2611.12424): PINNs compared with tuned gradient boosting, SVR and GP regression at 20-1,000 labels, with 10 paired seeds. At 20 and 50 labels, at least one PINN variant had the best mean R² in each comparison, but fitting cost was much higher. This covers PDE physics benchmarks, not biology. Abstract only; very recent and not peer reviewed. — [arXiv](https://arxiv.org/abs/2611.12424)
- Curriculum multiple shooting (arXiv 2608.05777, 2026) is a training method for mechanistic ODEs, neural ODEs and UDEs on noisy data. It was tested on 8 real-data PEtab models, which makes it a possible biology benchmark source. — [arXiv](https://arxiv.org/html/2608.05777v1)

**Pharmacometrics: NLME as the small-data default**
- A Clinical Pharmacology & Therapeutics perspective calls efforts to *replace* conventional PK/PD models with ML misguided and favours hybrids. It notes clinical datasets are typically small, so overfitting may not be prevented. — [UCL Discovery PDF](https://discovery.ucl.ac.uk/10185214/1/Machine%20Learning%20and%20Artificial%20Intelligence%20in%20PK%20PD%20Modeling.pdf)
- Janssen et al. (2022) review ML in pharmacometrics (*Pharmaceutics* 14(9):1814). Many clinical datasets are small, so simpler approaches are often preferred. — [PMC9502080](https://pmc.ncbi.nlm.nih.gov/articles/PMC9502080)
- A 2024 CPT:PSP mini review notes that NLME ODE models cannot handle high-dimensional covariate spaces the way ML can. That limitation does not apply here, since there are few covariates. — [DOAJ](https://doaj.org/article/22561565e7b14bf18a30d7093f17b8bf)
- Bachali Losada & Terranova (2024, CPT:PSP) review neural ODEs as hybrid mechanistic/deep models for sparse, irregular data. — [PMC11330178](https://pmc.ncbi.nlm.nih.gov/articles/PMC11330178) (snippet only)
- I found no head-to-head quantitative comparison of hybrid NLME-ML against plain NLME on small datasets.

**Hierarchical priors / partial pooling (crop models)**
- Viswanathan et al. (2022), *Ecological Modelling* 474: multi-level Bayesian calibration of a process-based maize phenology model, with species, ripening-group and cultivar parameters estimated together. Calibration "especially improved" when the cultivar-within-ripening-group hierarchy was included. The group also warns that standard Bayesian calibration assumes an error-free model, which pushes structural error into the parameters. — [RePEc](https://ideas.repec.org/a/eee/ecomod/v474y2022ics0304380022002551.html); [bioRxiv](https://www.biorxiv.org/content/10.1101/2022.06.03.494418.full.pdf); [EGU21 abstract](https://meetingorganizer.copernicus.org/EGU21/EGU21-7962.html)
- Counter-evidence (Frontiers in Plant Science 2023, Bayesian AquaCrop for vegetables): cultivar- or condition-specific calibration was needed for cauliflower. For spinach, per-cultivar splitting versus pooling did not improve uncertainty. Calibration needs substantial data. — [DOI 10.3389/fpls.2023.1094677](https://www.frontiersin.org/articles/10.3389/fpls.2023.1094677/full)

**Model discrepancy (Kennedy-O'Hagan)**
- Brynjarsdottir, J. & O'Hagan, A. (2014). Learning about physical parameters: the importance of model discrepancy. *Inverse Problems* 30, 114007. Discrepancy and calibration parameters are confounded, and only meaningful priors resolve this. With a GP discrepancy, predictions *within* the data range are right, but parameters can be wrong without constrained priors. — [O'Hagan abstract page](https://tonyohagan.co.uk/academic/abs/simmach.html)
- The original Kennedy-O'Hagan model is unidentifiable. Proposed fixes include shape constraints on the discrepancy and orthogonality constraints (Plumlee 2017). — [arXiv 2208.00124](https://arxiv.org/pdf/2208.00124); [arXiv 2201.06463](https://arxiv.org/pdf/2201.06463)

### Inferences
- The project's experience (residual KRR, stacking and synthetic-trained predictors failing to beat the best empirical baseline under leave-one-lab-out) matches the literature. With 3-10 points per series, an additive neural or kernel correction has almost nothing to learn from. The Philipps et al. results show failure even at 8-16 points per observable with clean synthetic truth.
- A GP discrepancy per series is unlikely to help *forecasting* beyond the observed window. Brynjarsdottir & O'Hagan show discrepancy helps interpolation within the data range. A shared, shape-constrained discrepancy (for example a smooth time-warp or a lab-level offset) is more defensible than a free GP.
- The best-supported next step is partial pooling of a few interpretable parameters (peak time or shift, amplitude, perhaps one rate) across labs. The Hertog shift-factor and the maize multi-level calibration both point this way. The AquaCrop spinach result is a warning that pooling may give no gain when data are this thin.
- Using the avocado (Hass) branch as an informative prior for tomato is "transfer learning via priors". It should only touch parameters the ODE says are shared (for example enzyme kinetics), with wide priors on fruit-specific ones. This is an inference; I found no fruit paper testing cross-species prior transfer.

### Gaps
- I found no benchmark at "tens of series × 3-10 points, grouped by lab" that compares mechanistic, ML and hybrid models.
- I found no study of cross-species or cross-cultivar informative priors for ripening ODEs.
- The low-dimensional neural ODE pharmacology work (Bräm et al., 2023-2024, *J. Pharmacokinet. Pharmacodyn.*) is relevant to small-data NODE-in-NLME, but was not retrieved this session.

## 3. Sequential/online updating for warm start (Bayesian updating, particle filters, Kalman filters): applied to ripening or crop models, and could it help?

### Takeaway
Particle and Kalman filters are well established for crop-growth and phenology models (AquaCrop, sugar beet, wheat, canola phenology from NDVI). I found no published application to fruit ripening or ethylene forecasting. The only near-ripening example is a Kalman filter for fruit temperature and respiratory heat in transport (Bremen group). With 2 known points per series, a filter adds little beyond exact Bayesian conditioning of a hierarchical model's per-series parameters.

### Cited Findings
- A recombination particle filter on AquaCrop beat the standard particle filter by increasing particle diversity, which reduces sample impoverishment. — [Computers and Electronics in Agriculture 2023](https://www.sciencedirect.com/science/article/abs/pii/S0168169923007433)
- A convolution particle filter was applied to sugar beet and winter wheat models to reduce prediction uncertainty. — [Ecological Modelling 2014](https://www.sciencedirect.com/science/article/abs/pii/S0304380014000738)
- A genetic-operator particle filter combined with MCMC was used for crop-growth data assimilation. — [Agriculture 10(12):606, DOI 10.3390/agriculture10120606](https://doi.org/10.3390/agriculture10120606)
- For crop phenology from NDVI time series, the particle filter was more reliable than the extended Kalman filter. — [ResearchGate](https://www.researchgate.net/publication/305480568_Particle_Filter_Approach_for_Real-Time_Estimation_of_Crop_Phenological_States_Using_Time_Series_of_NDVI_Images)
- A 2025 review on bringing plant-monitoring data into crop models covers UKF and EnKF assimilation of fruit dry biomass with LAI and above-ground biomass. Elsewhere particle filters were used for parameters rather than states. — [ScienceDirect 2025](https://www.sciencedirect.com/science/article/pii/S2214317325000137)
- A hybrid crop model with dynamic parameter calibration and multi-task learning (arXiv 2603.15411, 2026). — [arXiv](https://arxiv.org/pdf/2603.15411)
- Jedermann et al. (Univ. Bremen, around 2014) used a Kalman filter adapted to estimate fruit temperature and biological heat generation during transport and ripening. The heat-removal parameter came from system identification. Only a title and abstract were found; the PDF body was not readable. — [Bremen abstract PDF](https://icia.uni-bremen.de/fileadmin/Redakteure/pdfs/2014/Kalman_Ripening_Abstract.pdf); [Bremen paper PDF](https://icia.uni-bremen.de/fileadmin/Redakteure/pdfs/2014/London_ID_121_Jedermann_v34.pdf)

### Inferences
- The project's "empirical-Bayes prior + first 2 points" warm start already *is* sequential Bayesian updating in its simplest form. A Kalman or particle filter would mainly add (a) updating of ODE *states* (climacteric fraction, enzyme pool), not just parameters, and (b) process noise. Both need many more observations per series than 2 to be identifiable.
- A cheap, defensible upgrade is a *full* posterior update instead of a point estimate. Fit a hierarchical model across training labs (PyMC/numpyro), then condition each held-out series' random effects (time shift, amplitude) on its first 2 points by MCMC or importance sampling from the population prior. This is mathematically a particle filter with one update step. It also gives calibrated predictive intervals (CRPS, coverage) instead of only a point forecast.
- An ensemble Kalman filter or particle filter on the 5-state Gwanpua ODE with 2 observations of 1 output (ethylene) would leave most states unconstrained. Expect the prior to dominate, so gains over the current warm start would probably be small.

### Gaps
- I found no published Kalman, particle-filter or data-assimilation study of fruit ethylene or ripening state.
- I found no evidence on how many observations per series a filter needs before it beats simple Bayesian conditioning in this setting.

## 4. How do studies avoid leakage and overfitting (nested CV, grouped CV by lab/site)?

### Takeaway
The methodological consensus is block or grouped CV whenever data have hierarchical structure. Random CV seriously underestimates error. Blocking can itself force extrapolation, which is the intended behaviour for a leave-one-lab-out test. Most postharvest hybrid papers seen do not report grouped or external validation, and the UDE literature itself flags overfitting without a test set as an open problem.

### Cited Findings
- Roberts, D.R. et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography* 40(8):913-929. DOI 10.1111/ecog.02881. Ignoring dependence structure leads to serious underestimation of predictive error. Block CV is recommended whenever dependence exists, even with no visible residual correlation. Blocking can induce extrapolation by restricting predictor ranges in training. — [Author PDF](https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf); [Dryad data](https://datadryad.org/dataset/doi:10.5061/dryad.737gk)
- In UDE practice, early stopping on a validation split (ADAM for 500 epochs then BFGS, keeping the best-validation parameters) is used. Overfitting "remains hard to control, especially without a test set". — [Philipps et al. 2025, PMC12398592](https://pmc.ncbi.nlm.nih.gov/articles/PMC12398592/)
- The Viswanathan maize work assessed prediction quality by cross-validation as part of the multi-level calibration. — [EGU21 abstract](https://meetingorganizer.copernicus.org/EGU21/EGU21-7962.html)
- Pharmacometrics reviews stress overfitting risk because clinical datasets are small. — [UCL Discovery PDF](https://discovery.ucl.ac.uk/10185214/1/Machine%20Learning%20and%20Artificial%20Intelligence%20in%20PK%20PD%20Modeling.pdf); [PMC9502080](https://pmc.ncbi.nlm.nih.gov/articles/PMC9502080)

### Inferences
- The project's leave-one-lab-out plus pre-registered external test is stricter than most published postharvest hybrid work seen here. Positive literature results under random or within-source splits should not be read as evidence that the same hybrid would win under this protocol.
- Specific leakage risks for candidate methods here:
  1. Hyperparameters such as regularisation λ, number of starts or GP lengthscale tuned on all labs. They must be tuned inside each outer fold (nested).
  2. Population priors for warm start estimated with the held-out lab included.
  3. Synthetic banks simulated from parameters fitted on all real data. Simulator parameters must come from training labs only.
  4. Choosing the "best" of many hybrids after seeing LOLO scores. This is a forking-paths problem; count it as part of model selection and pre-register.
- With 5-9 labs, LOLO scores have very few independent units. Differences between methods should come with paired per-lab comparisons and uncertainty, not mean error alone.

### Gaps
- I found no postharvest hybrid paper that explicitly uses grouped-by-lab CV, so I could not check whether any of them survive that test.

## 5. Concrete, feasible future-work candidates in Python, with risks

### Takeaway
Ranked by expected value under the project's data size and protocol: (1) a Bayesian hierarchical (NLME-style) model with a per-series time shift and amplitude, on both the mechanism and the empirical template, used for warm-start conditioning; (2) a shape-constrained or lab-level discrepancy instead of free residual learners; (3) informative priors transferred from the Hass branch only for shared parameters. Neural UDE, neural ODE and PINN variants carry high overfitting and identifiability risk and are not recommended as headline methods with this data.

### Cited Findings
(The supporting evidence is cited in sections 1-4. This section is mainly inference, and each candidate is tied back to a source.)
- Per-series time shift as a random effect has a postharvest precedent. — [Hertog/Schouten via Massey thesis](https://mro.massey.ac.nz/bitstreams/a628ea30-3c97-4c80-b847-23efdaaf8ded/download)
- Multi-level priors improved calibration in maize, but gave no gain for spinach. — [RePEc](https://ideas.repec.org/a/eee/ecomod/v474y2022ics0304380022002551.html); [Frontiers 2023](https://www.frontiersin.org/articles/10.3389/fpls.2023.1094677/full)
- Discrepancy terms need constrained priors to avoid confounding. — [O'Hagan page](https://tonyohagan.co.uk/academic/abs/simmach.html)
- UDEs need strong regularisation and many multistarts, and still fail to recover mechanisms with sparse data. — [PMC12398592](https://pmc.ncbi.nlm.nih.gov/articles/PMC12398592/)
- Non-ODE models can beat ODE-based ones with limited data. — [Physiome-ODE](https://arxiv.org/html/2502.07489v2)

### Inferences
Candidate list (Python tools: scipy, PyMC or numpyro, scikit-learn):

1. **Hierarchical Bayesian shift-and-scale model (recommended first).** Model each series as `y_i(t) = A_i * f(t - τ_i; θ)` with lab-level and series-level random effects on τ and log A. Here f is either the Gwanpua ODE output (diffrax or `scipy.integrate` inside numpyro or PyMC's `pm.ode` / sunode) or the empirical template. Warm start means conditioning τ_i and A_i on the first 2 points. Cold start means the population predictive.
   - *Why:* it matches the Hertog precedent, has few parameters, and gives calibrated intervals.
   - *Risks:* ODE inside MCMC is slow (mitigate by precomputing f on a grid of τ, since only shift and scale vary). Label-switching or multimodality if peaks are poorly sampled. Pooling may give no gain (spinach result). Population variance estimates from 5-9 labs are themselves very uncertain, so use weakly informative half-normal priors.
2. **Bayesian model averaging or stacking of mechanism vs template, with weights depending on horizon or phase.** Test A showed the mechanism wins on cold-start shape and the template wins in some warm-start cases, so weights could depend on cold vs warm and lead time.
   - *Risks:* the project already found fixed blends and LOLO stacking marginal. With about 7 labs the weights are noisy. Pre-specify a very small weight family (for example 2 weights).
3. **Constrained discrepancy instead of free residual learners.** Use a lab-level additive or multiplicative offset, or a monotone time-warp, as the "discrepancy", rather than a GP over time per series.
   - *Risks:* confounding with τ and A (Brynjarsdottir & O'Hagan). Needs informative priors and a clear statement that it is a modelling choice.
4. **Cross-branch informative priors (Hass to tomato).** Use the Hass posterior for parameters the ODE treats as species-independent, with priors inflated (for example by a factor of 2-3 in SD on the log scale).
   - *Risks:* the AGENTS.md rule that "a difference from avocado is not itself an error" cuts both ways. Transferred priors can bias tomato fits. Report prior-sensitivity runs.
5. **Simple sequential update (importance sampling / one-step particle filter) on ODE parameters, not states.** This is mostly a reframing of item 1. A full EnKF or particle filter on the 5 ODE states is not recommended with 2 observations.
   - *Risks:* weight degeneracy if the population prior is narrow and the 2 points are surprising. Use tempered or defensive mixtures.
6. **Low-capacity UDE or neural ODE (exploratory only, not headline).** For example a 1-hidden-layer, ≤10-unit network replacing one uncertain rate term, with non-negativity enforced, weight decay λ in [1,10], multistart, and nested LOLO.
   - *Risks:* high. Philipps et al. show failure at 8-16 points per observable, the network component is non-identifiable, and compute is large. Results would likely be unstable across folds. If tried, label it exploratory and compare against the best empirical baseline under the same LOLO protocol.
7. **PINN or a fully neural forecaster:** not recommended. There is no PDE/ODE solution field to exploit beyond what a UDE gives, the evidence base is non-biological, and fitting cost is high (Katsuba et al. 2026).

Cross-cutting: whatever is tried, keep the project's existing method-evaluation rules (nested tuning inside LOLO, hardest-baseline comparison, pre-registration before any new external scoring). Report CRPS or interval coverage, not only RMSE.

### Gaps
- Run times for ODE-in-MCMC with the 5-state Gwanpua model in PyMC or numpyro on this hardware are unknown.
- I found no published evidence that hierarchical pooling beats a well-chosen empirical template at about 7 groups. This would be a genuine empirical test for the project, not a known result.
