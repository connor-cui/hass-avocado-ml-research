# Scientific ML / hybrid neural-network directions for the Hass avocado ethylene ODE (n ≈ 30)

Context for the report writer: the target is the published Gwanpua, Qian & East (2018) 'Hass' ethylene model ([doi 10.1016/j.postharvbio.2017.10.002](https://doi.org/10.1016/j.postharvbio.2017.10.002)) with about 30 observations (5 barrels × ~6 time points, one harvest). The ODE already beats Ridge and other ML baselines, but it under-predicts the 20 C climacteric peak (measured ~1.9 vs predicted ~0.8 nmol/kg/s) and gets the peak shape wrong. These figures come from the assignment brief; I did not re-check them. Every claim below has a URL/DOI. Statements marked "Inference" are my reasoning, not something a source says.

Search coverage: about 20 tool calls (web search/fetch, plus a local pdftotext read of the Wendering & Nikoloski review pp. 10-14). Several ScienceDirect pages returned HTTP 403, so the two 2026 Postharvest Biol. Technol. papers were read from an open-access PDF (Guo et al.) or from search snippets only (van der Sman et al.).

## Q1. Universal differential equations (UDEs): learning one missing term inside the ODE

### Takeaway
UDEs are the most realistic "new NN" direction here, but only in a heavily restricted form. The NN should be tiny, bounded and positive, should replace or multiply one scalar rate (for example the autocatalytic ethylene-production term), should use fixed or tightly priored mechanistic parameters, strong L2 weight decay and many multistarts, and should be judged by AIC/BIC or held-out barrels. The systems-biology evidence shows UDEs struggle at about 8-16 points per observable, and on a real 16-time-point dataset the UDE fitted better but lost on AIC/BIC.

### Cited Findings
- UDEs embed machine-learnable components (for example NNs) inside a mechanistic differential equation. They aim to reconcile data that conflict with a simplified model without needing the large datasets pure ML requires — [Rackauckas et al. 2020, arXiv:2001.04385](https://arxiv.org/abs/2001.04385)
- Review of UDEs in systems biology: Philipps, Schmid & Hasenauer, *npj Syst Biol Appl* 11:101 (2025) — [doi 10.1038/s41540-025-00550-w](https://pmc.ncbi.nlm.nih.gov/articles/PMC12398592/). Key quantitative points from that paper:
  - Glycolysis benchmark: 20 settings (8, 16, 31, 46 or 61 points per observable × 5-35% noise). Sparsity mattered most between 8 and 16 points. Only one success (test NMAE < 0.15) occurred at 8 points, and quantitatively useful predictions appeared only in the best case (5% noise, 61 points) — [PMC12398592](https://pmc.ncbi.nlm.nih.gov/articles/PMC12398592/)
  - A single optimizer start failed even at 5% noise with 46 points. The authors used 3,000-30,000 multistarts, and only a fraction gave good fits — [PMC12398592](https://pmc.ncbi.nlm.nih.gov/articles/PMC12398592/)
  - L2 weight decay was the most influential hyperparameter: successful fits were more than 4× as likely with 1 < λ < 10 than with λ = 0. The best λ shifted to 0.1-1 at 20-35% noise — [PMC12398592](https://pmc.ncbi.nlm.nih.gov/articles/PMC12398592/)
  - Recommended practice: log/tanh parameter transforms, early stopping with a train/validation split, small nets (1-4 layers × 3-10 neurons, with no clear size winner) and non-negativity constraints on augmented states (unconstrained states went negative) — [PMC12398592](https://pmc.ncbi.nlm.nih.gov/articles/PMC12398592/)
  - Identifiability: with the ANN present, the fitted mechanistic parameters differed from published values, and the authors conclude the ANN part "may remain non-identifiable even with regularisation" — [PMC12398592](https://pmc.ncbi.nlm.nih.gov/articles/PMC12398592/)
  - Real STAT5 data (16 time points, apparently 48 observations across 3 observables): the UDE fitted better (NLL 86.9 vs 138.2) but had 153 parameters vs 9, so its AIC (479.8 vs 294.4) and BIC (766.0 vs 311.3) were worse than the plain ODE's — [PMC12398592](https://pmc.ncbi.nlm.nih.gov/articles/PMC12398592/)
- Non-negative UDEs (Philipps et al. 2024) add parameter regularisation and output regularisation to improve generalisation and interpretability — [arXiv:2406.14246](https://bohrium.dp.tech/paper/arxiv/2406.14246)
- Physiology-informed regularisation: de Rooij, Erdos, van Riel & O'Donovan, *PLoS Comput Biol* 21(1):e1012198 (2025) — [doi 10.1371/journal.pcbi.1012198](https://pmc.ncbi.nlm.nih.gov/articles/PMC11771921/)
  - They add one-sided Tikhonov penalties for biologically impossible behaviour (negative concentrations) plus, in the glucose model, an integral constraint (the area under the rate-of-appearance curve must equal 1) — [PMC11771921](https://pmc.ncbi.nlm.nih.gov/articles/PMC11771921/)
  - NN sizes were very small: 3 hidden layers × width 3 (RBF activations) for the Michaelis-Menten term, and 2 × 3 for the glucose appearance rate Ra(t). The glucose case used seven time points of a population-averaged curve (903 people averaged), with the other model parameters fixed — [PMC11771921](https://pmc.ncbi.nlm.nih.gov/articles/PMC11771921/)
  - Without regularisation, validation error was bimodal (most fits landed in a wrong steady state). With λ ≈ 1e-5, fits were better for short training windows. Benefits shrank when data were very sparse or noisy, and too-strong λ hurt — [PMC11771921](https://pmc.ncbi.nlm.nih.gov/articles/PMC11771921/)
- Wendering & Nikoloski (2026, *J Exp Bot*, doi 10.1093/jxb/erag400; local copy pp. 13-14): learned dynamics can "substitute unknown or stiff components" of mechanistic ODEs within UDEs to reconstruct or fine-tune models (citing Lei & Mirams 2021 for an ion channel and Bangi et al. 2022). Julia and Python frameworks exist (Rackauckas et al. 2021; van Lent et al. 2025) — [Wendering & Nikoloski 2026](https://doi.org/10.1093/jxb/erag400)
- Pharmacometrics analogue: "low-dimensional neural ODEs" restrict NN inputs and outputs using PK principles to keep interpretability (Bräm et al., *J Pharmacokinet Pharmacodyn* 51, 2024) — [doi 10.1007/s10928-023-09886-4 via KOPS](https://kops.uni-konstanz.de/entities/publication/e7545193-f55f-432a-b748-02e763183fda/full). A follow-up paper notes that sparse-data robustness was not thoroughly evaluated in that work — [Entropy 27:602 (2025)](https://www.mdpi.com/1099-4300/27/6/602)

### Inferences
- How it would plug in (Inference): the peak miss points to the autocatalytic production term or to the climacteric-switch rate. The lowest-risk UDE is multiplicative: r_C2H4 = r_mech(state) · exp(NN(x)) or r_mech · (1 + softplus(NN(x))). NN inputs would be 1-2 scaled states (internal ethylene and/or the climacteric state), and the NN would have one hidden layer of 3 neurons (~10 weights). The mechanistic parameters should stay at the published values or under tight priors, so the NN cannot absorb them. This copies the "small, bounded, regularised" pattern of de Rooij 2025 and Fedorov 2023.
- Required regularisation (Inference from the sources above): L2 weight decay with λ chosen by leave-one-barrel-out CV; non-negativity penalties on all states; a penalty forcing the NN correction to ≈0 (multiplier ≈1) away from the climacteric window; ≥100-1000 multistarts; and an AIC/BIC or held-out-barrel comparison against (a) the original ODE and (b) a one-parameter mechanistic fix such as a Hill exponent on the autocatalytic term.
- Feasibility verdict for n ≈ 30: **conditionally feasible, high risk.** About 30 points from one harvest at one temperature fall in the regime where Philipps et al. saw mostly failures (8-16 points per observable). A ~10-weight NN plus the ODE parameters approaches n. Five barrels give only 5 independent replicate curves, so leave-one-barrel-out is the honest CV. Treat the outcome as a diagnostic of which term is misspecified, not as a predictive model, and expect a classical one-parameter rate-law fix to win on AIC.
- The cherry-tomato project instructions (AGENTS.md) say not to add neural models "without a demonstrated need." A UDE diagnostic that is then replaced by a symbolic correction (see Q4) fits that constraint better than shipping an NN term.

### Gaps
- I found no UDE applied to fruit ripening or ethylene kinetics (2020-2026).
- I found no published minimum-data rule for UDEs. The glycolysis grid (8-61 points) is the closest quantitative guide, and it uses synthetic data from a different system.

## Q2. Kinetics-constrained neural ODEs (KCNODE)

### Takeaway
KCNODE (Fedorov, Perechodjuk & Linke 2023) is a UDE-like design built for small kinetic datasets. A tiny NN (1 hidden layer, 3 tanh nodes, sigmoid output) sits inside an Arrhenius-type rate law whose activation energies and rate constants are trained jointly, with mass-balance and thermodynamic constraints. It extrapolated far better than an unconstrained NODE, a PINN or a feed-forward NN, but no better than a classical power-law kinetic model.

### Cited Findings
- KCNODE original: Fedorov, Perechodjuk & Linke, "Kinetics-constrained neural ordinary differential equations: Artificial neural network models tailored for small data to boost kinetic model development," *Chem Eng J* 477:146869 (2023) — [doi 10.1016/j.cej.2023.146869](https://doi.org/10.1016/j.cej.2023.146869)
- Wendering & Nikoloski (2026, local copy pp. 12-13): KCNODE integrates kinetic and thermodynamic knowledge into the NODE architecture, so that some learned weights correspond to model parameters. It applies material-balance and thermodynamic-equilibrium constraints and "outperformed a PINN and a NODE with respect to extrapolation" (Fedorov & Linke 2024). Similar structure-embedded NODEs are Puliyanda et al. 2023 and Su et al. 2023. The same review notes that LSTMs "require a larger dataset for training because [they do] not consider dynamics or physics constraints" — [doi 10.1093/jxb/erag400](https://doi.org/10.1093/jxb/erag400)
- Fedorov & Linke (ITAT'24, CEUR Vol-3792) — [ceur-ws.org/Vol-3792/paper2.pdf](https://ceur-ws.org/Vol-3792/paper2.pdf):
  - Small training sets for CO2 hydrogenation to methanol. FNN, PINN, NODE and KCNODE were all trained to about the same 10-fold-CV loss, yet they "differed significantly" in extrapolation.
  - KCNODE architecture: 1 hidden layer, 3 tanh nodes, sigmoid output (to keep the rate sign thermodynamically consistent). Activation energies and rate constants were trained together with the weights.
  - The FNN predicted product at zero residence time, and the NODE predicted negative molar flows. The knowledge-integrating models (PINN, KCNODE) avoided these errors.
  - Extrapolation loss at residence time 5-10 (beyond the training range): KCNODE 0.66 vs NODE 3.4, and ≈0.2 for the longer-trained KCNODE*. KCNODE matched but did not beat the classical power-law (PL) kinetic model.
- Related small-data kinetic NN designs: Kircher, Döppel & Votsmeier, *Chem Eng J* 485:149863 (2024), global reaction NNs with embedded stoichiometry and thermodynamics — [doi 10.1016/j.cej.2024.149863](https://doi.org/10.1016/j.cej.2024.149863); Sorourifar et al., physics-enhanced NODEs, *Ind Eng Chem Res* 62 (2023) — [doi 10.1021/acs.iecr.3c01471](https://doi.org/10.1021/acs.iecr.3c01471)

### Inferences
- How it would plug in (Inference): the KCNODE template maps cleanly onto Gwanpua's Arrhenius-scaled rates. Keep the Arrhenius temperature dependence and the state-variable mass balances (for example conservation of the enzyme pool), and let a 3-node NN with sigmoid/softplus output produce only the dimensionless shape of the autocatalytic production rate as a function of internal ethylene and climacteric state. Operationally this is the same as the constrained UDE in Q1. "KCNODE" mainly adds the design rules: positivity by output activation, physical parameters kept explicit, and checks of extrapolation physics (no negative states, correct t=0 behaviour).
- Feasibility verdict for n ≈ 30: **conditionally feasible, same as a constrained UDE.** It is the most defensible NN variant because its parameter count is minimal. The Fedorov & Linke result is also a warning: the constrained NN only matched a classical kinetic law, so an equally good outcome here would be "an NN that reproduces what a better rate law would do."
- The CO2 hydrogenation "small data" sets are still multi-condition designs (temperature, pressure and feed ratio varied). One harvest at one temperature gives far less excitation, so identifiability will be worse than in Fedorov's study (Inference).

### Gaps
- I did not obtain the exact training-set size of Fedorov et al. 2023 (the Chem Eng J full text was not retrieved). The CEUR paper's test sets each had 1,000 generated points, but its training-set size was not extracted.

## Q3. Physics-informed neural networks (PINNs) for ODE parameter inference

### Takeaway
For a small ODE with known structure and few observations, PINNs bring little over classical ODE fitting (multistart least squares or Bayesian methods). They can recover parameters and hidden states, and the first postharvest PINN (avocado firmness, 2026) succeeded by pooling many literature datasets. Food-kinetics evaluations report that PINNs extrapolate worse than physics-based models, and I found no independent benchmark showing PINNs beating standard ODE fitting on sparse biological data.

### Cited Findings
- Systems-biology-informed NNs (Yazdani, Lu, Raissi & Karniadakis, *PLoS Comput Biol* 2020) put ODE residuals in the loss and can infer parameters and hidden dynamics from sparse, noisy data. They were demonstrated on three benchmark models — [econpapers RePEc pcbi 1007575](https://econpapers.repec.org/RePEc:plo:pcbi00:1007575); [bioRxiv 865063](https://www.biorxiv.org/content/10.1101/865063.full.pdf)
- Daneker et al. (2022) pair systems-biology-informed NNs with structural and practical identifiability analysis, because a good fit alone does not show parameter reliability — [arXiv:2202.01723](https://arxiv.org/abs/2202.01723v1)
- PINNverse (Almanstötter, Vetter & Iber 2025) adds constrained training to balance the data and residual losses. On four classical ODE/PDE examples it beat standard PINNs at high noise and beat Nelder-Mead when the initial guess was poor. These are the authors' own benchmarks — [arXiv:2504.05248](https://arxiv.org/html/2504.05248v1)
- First postharvest PINN: van der Sman, Guo & Pedreschi, "Physics-Informed Neural Network for prediction of post-harvest firmness of avocados," *Postharvest Biol Technol* 231:113898 (2026) — [doi 10.1016/j.postharvbio.2025.113898](https://www.sciencedirect.com/science/article/pii/S0925521425005101). From the abstract/highlights only (full text blocked):
  - Firmness loss is modelled as enzymatic cell-wall degradation modulated by metabolic rate.
  - PINNs were fitted to literature datasets from diverse cultivars and countries, and they estimate common model parameters from multiple datasets.
  - Firmness behaves universally when rescaled to CO2 production.
  - Dynamic storage is handled with a time-temperature-gas superposition principle.
  - The model still needs extension to distinguish CA from regular-air storage.
- Guo et al. 2026 (p. 2) call van der Sman et al. (2026) "the first publication applying physics-informed neural networks (PINNs) for F&V quality prediction" — [doi 10.1016/j.postharvbio.2025.114103](https://doi.org/10.1016/j.postharvbio.2025.114103)
- A ChemRxiv preprint evaluating PINNs for food kinetics (kiwifruit firmness, seed moisture, bread-crust browning) reportedly finds PINNs comparable within the trained range but unable to match physics-based models' accuracy in extrapolated conditions. This comes from the search snippet only; the full PDF was blocked — [ChemRxiv 688a2d7d728bf9025e1feca1](https://chemrxiv.org/engage/api-gateway/chemrxiv/assets/orp/resource/item/688a2d7d728bf9025e1feca1/original/Evaluating_Physics_Informed_Neural_Networks_for_Food_Kinetic_Modeling.pdf)
- In the CO2 kinetics comparison, the PINN extrapolated worse than the NODE and KCNODE, though it avoided unphysical outputs — [Fedorov & Linke 2024](https://ceur-ws.org/Vol-3792/paper2.pdf)
- A 2026 ACS Eng Au paper argues that standard PINNs enforce constraints only softly and that hard constraints tend to work better — [Döppel et al. 2026](https://re.public.polimi.it/retrieve/deb94b0f-c1c8-41cf-a84c-e82ca94e5637/Doeppel_ACS_Eng_Au_2026.pdf)

### Inferences
- When PINNs win vs lose (Inference): they help when the ODE is expensive or stiff to integrate, when hidden states must be reconstructed from scattered data, or when initial guesses are poor. For an 8-state, cheap-to-integrate ODE with fixed structure, a PINN is simply another estimator of the same parameters. It adds NN weights and loss-weight hyperparameters and does not fix structural misspecification. If the mechanism cannot produce a 1.9 nmol/kg/s peak, a PINN with the same residual cannot either, unless the residual weight is lowered, and then it is just curve-fitting.
- Feasibility verdict for n ≈ 30: **technically feasible but not recommended.** It will not solve the peak-amplitude failure. Possible exception: copying van der Sman's idea of pooling the Hass barrels with published Hass ethylene/firmness datasets to estimate shared parameters. The value there comes from the pooled data, not from the PINN.

### Gaps
- I could not read the van der Sman avocado PINN full text (number of datasets, fruits, time points, error metrics), nor the ChemRxiv PINN-food paper's numbers.

## Q4. Sparse identification / symbolic regression (SINDy, weak/ensemble SINDy, PySR)

### Takeaway
Running SINDy or PySR directly on 30 noisy ethylene points (6 time points per barrel) is not feasible. These methods need derivative estimates or dense trajectories, and standard SINDy struggles at realistic biological noise. The viable use is two-stage: (1) a constrained UDE learns the missing term, then (2) SINDy or PySR with a small, mechanism-motivated library (Hill/Michaelis-Menten/power terms in ethylene and climacteric state) converts the learned NN into a closed-form rate law. That rate law is then refitted and compared by AIC.

### Cited Findings
- Wu, McDermott & MacLean, *PLoS Comput Biol* (21 Jan 2025) — [doi 10.1371/journal.pcbi.1012762](https://doi.org/10.1371/journal.pcbi.1012762); [bioRxiv](https://www.biorxiv.org/content/10.1101/2024.10.03.616508.full.pdf); code at [github.com/maclean-lab/model-discovery](https://github.com/maclean-lab/model-discovery):
  - SINDy struggles at realistic biological noise levels and cannot easily use prior knowledge.
  - Their fix is a hybrid system: an NN learns the missing term in a partial model, then SINDy infers equations from the NN's simulations, with model selection at both steps.
  - Tested on synthetic Lotka-Volterra, the repressilator and single-cell transcriptomics data.
- Weak-form SINDy (WSINDy) improves noise robustness and gives coefficient uncertainty. Ensemble WSINDy subsamples the data to quantify uncertainty. Earlier ensemble SINDy used bagging/bootstrapping on mostly synthetic data — [arXiv:2409.20510](https://arxiv.org/html/2409.20510v1)
- WSINDy / WENDy (weak-form parameter estimation) were validated on FitzHugh-Nagumo and a cell-signalling model, and their cost rises with model size and noise — [SMB 2025 minisymposium](https://2025.smb.org/MS05/MS-MFBM-13-Part-3.html)
- PySR (Cranmer 2023): open-source symbolic regression using a multi-population evolutionary search with an evolve-simplify-optimise loop on a Julia backend (SymbolicRegression.jl). The paper introduces EmpiricalBench for recovering historical empirical laws — [arXiv:2305.01582](https://arxiv.org/abs/2305.01582)
- In the Philipps et al. 2025 STAT5 UDE, symbolic regression on the learned ANN found the correct input species but the wrong functional form (3.96e-4·x6 + 0.8 vs the true 6.17e-2·x6). In glycolysis, the learned ANN did not resemble the true mechanism — [PMC12398592](https://pmc.ncbi.nlm.nih.gov/articles/PMC12398592/)
- de Rooij et al. 2025 also suggest symbolic regression as a follow-up to make the NN term interpretable — [PMC11771921](https://pmc.ncbi.nlm.nih.gov/articles/PMC11771921/)

### Inferences
- Direct SINDy on the barrels: **not feasible.** Six irregular time points per barrel cannot support numerical derivatives of an 8-state system, most states are unobserved (only ethylene and quality traits are measured), and the climacteric peak lies between few samples (Inference).
- SINDy/PySR on mechanism-generated trajectories: this rediscovers only what the mechanism already contains, so it cannot fix the peak. Training on synthetic trajectories as if they were measurements would also break the project's rule against treating generated trajectories as independent data (AGENTS.md).
- Two-stage UDE → PySR/SINDy with a 5-10-term library (for example k·E^n/(K^n+E^n), k·E, k·E·C): **feasible as a model-discovery aid.** The output is a candidate rate law (for example a higher Hill coefficient or an extra positive-feedback term) that can be refitted to the real barrels and tested by AIC/BIC and leave-one-barrel-out. Philipps 2025 shows the recovered form can be wrong, so this needs mechanistic plausibility checks.

### Gaps
- I did not extract the minimum time-series density at which Wu et al.'s hybrid SINDy succeeded (the PMC page blocked automated access).

## Q5. Neural parameterisation (covariates → mechanistic parameters) and neural mixed-effects (DeepNLME)

### Takeaway
A "parameter-learning hybrid" (an NN mapping temperature, ethylene dose or maturity/dry matter to ODE parameters) needs variation in those covariates across many units. With one harvest, five barrels and (apparently) no covariate contrast, it has nothing to learn. Batch-to-batch variation across 5 barrels is best handled by a classical NLME/hierarchical model with a random effect on 1-2 parameters, not by DeepNLME. The DeepNLME evidence base is mostly vendor material and conference abstracts, and it reports that simpler models win on sparse early data.

### Cited Findings
- DeepPumas/DeepNLME embeds NNs inside NLME models to capture residual dynamics and individualisable functions — [Pumas tutorial](https://tutorials.pumas.ai/html/DeepPumas/onboarding/5_deepnlme/tutorials/dynamics.html); [Pumas products page](https://pumas.ai/our-products). The claim that it helps with sparse data is a vendor claim; I found no independent benchmark — [Why DeepPumas](https://tutorials.pumas.ai/html/DeepPumas/onboarding/1_introduction/why_deeppumas.html)
- PAGE 2025 abstract (Korsbo et al.): using random effects as NN inputs cut mean absolute individual prediction error by 81-95%. However, "simpler models with few random effects outperform more expressive models" when predicting long-term outcomes from early, sparse patient data — [PAGE abstract](https://www.page-meeting.org/Abstracts/deeppumas-for-automatic-discovery-of-individualizable-functions-governing-longitudinal-patient-outcomes/)
- Random-effect posteriors are weakly informed when data are sparse — [arXiv:2601.17400](https://arxiv.org/pdf/2601.17400v2)
- Bräm et al. 2025 put inter-individual variability on low-dimensional neural-ODE parameters in Monolix while keeping pharmacometric interpretability. A LASSO follow-up automates the functional-form search — [CPT:PSP doi 10.1002/psp4.70285](https://www.citedrive.com/en/discovery/automated-pharmacometric-model-development-by-leveraging-lowdimensional-neural-scpodesscp-and-scplassoscp-regression/)
- Postharvest example of covariate-driven hybrids: Guo et al. 2026 (*Postharvest Biol Technol* 234:114103) — [doi 10.1016/j.postharvbio.2025.114103](https://doi.org/10.1016/j.postharvbio.2025.114103); open access at [edepot.wur.nl/706423](https://edepot.wur.nl/706423):
  - Typology: KgNN (NN trained on real plus kinetic-model-generated data), KiNN (kinetic ODE rule in the loss, with kinetic parameters trained jointly) and KeNN (knowledge encoded in the architecture), plus a decision tree for choosing among them.
  - Tomato overall-visual-quality case: 96 boxes (3 light × 2 EC × 2 maturity × 8 reps), each a time series at 18 C, with 86 used for training and 10 for testing. Covariates were pre-storage factors.
  - Test MAE: KiNN was better by only 2.2% vs an FNN and 4.9% vs random forest (4 hidden layers × 20 nodes, 10,000 epochs), and KiNN fitted the training data slightly worse.
  - In the synthetic decay study (10 batches), cutting training points by 70% raised KiNN MAE by 50% but FNN MAE by 200%.
  - The paper cites Gwanpua et al. 2018 and Hertog et al. 2003 (Hass softening) as kinetic precedents.
- Wageningen CNN + mechanistic-style hybrid for postharvest firmness, motivated by mechanistic models' difficulty with within-batch heterogeneity — [edepot.wur.nl/676988](https://edepot.wur.nl/676988)

### Inferences
- Covariate → parameter NN: **not feasible at n ≈ 30 with one harvest.** Even Guo et al.'s 96-series, 12-factor-combination design gave only a 2-5% gain for a knowledge-informed NN. The Hass data would need multiple harvests or maturities, temperatures and/or ethylene doses before any covariate map is identifiable. With 2-3 temperatures, a classical Arrhenius dependence (already in Gwanpua) is the appropriate "parameter model" (Inference).
- DeepNLME on 5 barrels: **not feasible.** Five units cannot estimate both an NN and its random-effect covariance. A classical hierarchical/NLME ODE with a random effect on, for example, the climacteric-onset rate or the autocatalytic-production capacity is feasible and may explain part of the peak-shape miss: averaging barrels that peak at different times flattens and lowers the mean peak. Check this before blaming the rate law (Inference).
- KgNN (training on mechanism-generated data) conflicts with the project rule against treating generated trajectories as independent measurements, and it cannot fix a mechanistic bias.

### Gaps
- I found no DeepNLME/SciML-NLME study with ≤10 subjects. I also found no hierarchical analysis of per-barrel Hass ethylene peaks.

## Q6. 2022-2026 applications to fruit ripening, ethylene, postharvest quality and plant physiology

### Takeaway
Applications to ripening or postharvest are very recent (2025-2026) and few: an avocado-firmness PINN pooling literature datasets, a generic SciML (KgNN/KiNN/KeNN) framework with a tomato quality case, and PINN evaluations on kiwifruit firmness. I found **no** UDE, KCNODE, SINDy or neural-ODE study of ethylene production or climacteric kinetics. Wendering & Nikoloski (2026) frame NODE/UDE use in plant models mainly as prospective.

### Cited Findings
- van der Sman, Guo & Pedreschi 2026, avocado firmness PINN — [doi 10.1016/j.postharvbio.2025.113898](https://www.sciencedirect.com/science/article/pii/S0925521425005101)
- Guo et al. 2026, generic SciML framework, greenhouse-tomato OVQ case — [doi 10.1016/j.postharvbio.2025.114103](https://doi.org/10.1016/j.postharvbio.2025.114103)
- ChemRxiv evaluation of PINNs for food kinetics (kiwifruit firmness and others) — [ChemRxiv](https://chemrxiv.org/engage/api-gateway/chemrxiv/assets/orp/resource/item/688a2d7d728bf9025e1feca1/original/Evaluating_Physics_Informed_Neural_Networks_for_Food_Kinetic_Modeling.pdf)
- 2026 bioRxiv preprint: a PINN for avocado stem-end rot from spectroscopy gave the best performance on unseen temporal conditions (search snippet only) — [bioRxiv 2026.10.29.762723](https://www.biorxiv.org/content/10.64898/2026.10.29.762723v1)
- Wendering & Nikoloski 2026 (local copy p. 13): NODEs could serve as surrogates for crop growth models "given its strength in integrating irregular and sparse measurements". This is presented as a possible application, not a demonstrated one — [doi 10.1093/jxb/erag400](https://doi.org/10.1093/jxb/erag400)
- Mechanistic ethylene precedents that are not ML: an autocatalytic ethylene model coupled to softening and colour (*Postharvest Biol Technol* 2019), and a 1-MCP apple ODE model with adjusted R² of 95% — [ISHS 1311_34](https://ishs.org/ishs-article/1311_34/); [search summary](https://ishs.org/ishs-article/1456_28/). Details were not verified beyond search snippets.

### Inferences
- Any UDE/KCNODE ethylene correction would be, as far as this search shows, a first in the postharvest literature. That raises novelty but also raises the burden of proof: report AIC/BIC, leave-one-barrel-out error, and a comparison to the simplest mechanistic fix.

### Gaps
- My search was limited to roughly 20 calls, so plant-physiology UDE work (for example photosynthesis or circadian models) was not exhaustively searched.

## Overall feasibility ranking for n ≈ 30 (Inference, synthesising the evidence above)

| Direction | Learned term | Verdict at n ≈ 30 | Main reason |
|---|---|---|---|
| Constrained UDE / KCNODE (1×3 NN, positive bounded multiplier on autocatalytic C2H4 production or switch rate; mechanistic params fixed/priored; L2 + non-negativity; many multistarts; leave-one-barrel-out) | one scalar rate | Conditionally feasible, diagnostic only | Philipps 2025: failures at 8-16 pts; UDE lost on AIC/BIC with 16 real points |
| UDE → PySR/SINDy (small library) → refit closed form | rate law | Feasible as discovery aid | Wu 2025 two-stage design; recovered form can be wrong (Philipps 2025) |
| Classical alternatives to try first: Hill exponent/extra feedback on autocatalysis; hierarchical random effect on onset per barrel | 1-2 params | Most feasible | Matches KCNODE ≈ power-law outcome (Fedorov & Linke 2024) |
| PINN parameter inference | none new | Feasible but no gain | Same structure, extrapolates worse (Fedorov & Linke; ChemRxiv) |
| Direct SINDy / weak SINDy / PySR on barrel data | full RHS | Not feasible | 6 points/barrel, unobserved states, noise |
| Covariate → parameter NN / hypernetwork | param map | Not feasible | No covariate variation (one harvest); Guo 2026 needed 96 series for 2-5% gain |
| DeepNLME / neural mixed effects | random-effect NN | Not feasible | 5 units; vendor evidence says simpler models win on sparse data |
| Pure neural ODE / LSTM | everything | Not feasible | Unconstrained NODE gave negative flows and extrapolated worst (Fedorov & Linke); LSTMs need larger data (Wendering & Nikoloski) |
