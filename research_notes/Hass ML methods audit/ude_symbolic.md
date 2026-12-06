# UDEs and sparse/symbolic regression for missing terms in small-data kinetic models: audit of Hass Study 1 and future-work directions

Scope note. These notes audit Study 1 in `model/hass_direct_ml/README.md`: a neural softening rate r(t) = softplus(NN(x(t))) inside dφ/dt = −r·φ, trained on Cranfield LDV firmness, then distilled by STLSQ. Headline numbers: CV MAE 80.45 Hz against GP 78.8; leave-one-treatment-out 226.7 Hz on the ethylene treatment. The symbolic law was withdrawn: box non and noBox give identical network inputs, the 8-term library has condition number 68, and terms change between folds. The README's errata 3 and 4 and its post-hoc nested check are the project facts used below.

Source-verification legend:
- **[full text]**: I read the paper body.
- **[abstract/record]**: I read the abstract page or publisher/repository record.
- **[search-level]**: I saw only search-engine snippets of the primary page. Treat these as lower confidence and re-check before quoting.

---

## Q1. What do UDE papers require before claiming a discovered term is real?

### Takeaway
The founding UDE paper makes discovery conditional on a "causal and identifiable relation" in the data. The 2024-2026 systems-biology literature shows that the neural part often compensates for mechanistic parameters. It treats identifiability analysis as a required step before interpreting either the network or the parameters: structural and practical, parametric and functional. Profile likelihood is the gold standard but costly; Hessian/FIM null-space checks are the cheaper approximation. Withdrawing Study 1's law is consistent with this literature, not an over-correction.

### Cited Findings
- **Rackauckas et al. (arXiv:2001.04385) [full text, main body].** UDEs are presented as able to "discover previously unknown governing equations, accurately extrapolate beyond the original data."
  - In the Lotka-Volterra demo, two networks learn the interaction terms. Symbolic regression is then run on the trained networks, which can be sampled densely, so noisy derivative estimates are not needed. Spline-derivative SINDy on the same data reportedly fails.
  - The only stated precondition is that information can come from inductive bias "as long as a causal and identifiable relation within the system is present."
  - The main text gives no number of data points, noise level or library choice; these are deferred to the supplement, which I did not read.
  - [Rackauckas et al. 2020](https://arxiv.org/abs/2001.04385)
- **Philipps, Schmid & Hasenauer (npj Syst Biol Appl 2025, DOI 10.1038/s41540-025-00550-w) [full text].**
  - In their STAT5 scenario 1 the fitted ANN produced a near-constant term that dominated, and the mechanistic parameters drifted from published values.
  - In glycolysis, the learned ANN mechanism "did not resemble the true mechanism," which they attribute to possible non-identifiability among oscillating inputs.
  - They state that "the over-parameterised ANN component consistently hindered parameter identifiability" and that "the ANN component may remain non-identifiable despite these improvements."
  - [Philipps et al. 2025 (Europe PMC full text)](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC12398592/fullTextXML); [DOI](https://doi.org/10.1038/s41540-025-00550-w)
- **Giampiccolo et al. (npj Syst Biol Appl 2024, 10:139, DOI 10.1038/s41540-024-00460-3) [full text].**
  - They state that a universal approximator "may compromise the identifiability of the HNODE mechanistic components." Earlier work tried to enforce identifiability with regularisers, either minimising the NN contribution or making NN and mechanistic outputs uncorrelated, but "these approaches do not always guarantee the correct identification of the mechanistic part."
  - **Lotka-Volterra demonstration.** The parameter α could be moved substantially along a null direction without changing the fit ("compensation"). Profiling the Yin et al. "minimise NN contribution" regulariser over α showed its minimum was not at the true α, so that regulariser would give "a biased estimation."
  - **Their pipeline.** Mechanistic initial values are tuned as hyperparameters (Bayesian optimisation, TPE, plus gradient training). Local identifiability then comes from the null space of a scaled Gauss-Newton Hessian over all NN and mechanistic parameters. A parameter is flagged non-identifiable if its projection onto the null space exceeds δ (ε = 1e-5, δ = 0.05). FIM-based confidence intervals follow.
  - They avoid the usual "dominant parameter" rule because, when compensation occurs, "the dominant parameter in the null direction is typically a neural network parameter."
  - **Stated limitations.** The analysis is local; ε and δ are arbitrary; FIM confidence intervals are only lower bounds. They chose FIM over "likelihood profiling or bootstrapping-based methods" because those need many retrainings.
  - [Giampiccolo et al. 2024](https://doi.org/10.1038/s41540-024-00460-3)
- **Loman & Baker (arXiv:2510.14140; v1 Oct 2025, v2 13 Nov 2026) [abstract].**
  - They split UDE identifiability into parametric (mechanistic part) and functional (learned function), and into structural and practical.
  - They study how the number of networks, network constraints and data availability affect practical identifiability on chemical-reaction-network ODEs.
  - Finding: turning a mechanistic model into a UDE "can have surprisingly little effect on identifiability."
  - [Loman & Baker 2025](https://arxiv.org/abs/2510.14140)
  - A search snippet of the same paper says profile likelihood is "substantially more expensive for UDEs" and that monotonicity and bound constraints on the NN "can dramatically improve both functional and parametric identifiability." This is [search-level]; the abstract page I opened does not state it.
- **Loman, Browning & Baker (arXiv:2606.30289; v1 Jun 2026, v2 Nov 2026) [abstract].**
  - They extend structural identifiability to unknown functions with differential-algebra tools, and identify "broad model classes" where unique recovery of unknown functions is impossible.
  - They frame functional identifiability as the theoretical basis for ML-based model discovery.
  - [Loman, Browning & Baker 2026](https://arxiv.org/abs/2606.30289)

### Inferences
- **What the literature would require for a "discovered term is real" claim.** These are ordered by how established they are:
  1. **Established:** the mechanistic parameters stay identifiable after adding the NN (profile likelihood or a Hessian/FIM null-space check). Philipps and Giampiccolo both treat this as necessary.
  2. **Emerging (2025-2026 single groups):** the learned function itself is functionally identifiable over the input range actually visited by the data.
  3. **Established in SINDy practice (see Q3):** the symbolic distillation is stable across resamples or folds.
  4. **General modelling practice:** out-of-condition prediction.
- **Study 1 fails requirement 2 structurally.** By erratum 4, the network sees only two distinct input trajectories, and these are smooth functions of time. In Loman & Baker's terms the rate function is practically non-identifiable outside a one-dimensional curve in a five-dimensional input space. Any function agreeing on that curve fits equally well. This explains both the unstable terms and the high condition number. The withdrawal was the correct call.
- **Compensation is the most likely failure mode for Study 1, but it was not tested.** Thermal time and climacteric fraction are both smooth monotone functions of time on every treatment. An NN can trade them off freely, exactly the pattern Giampiccolo shows for α. A Hessian null-space check on the trained Study 1 model would cost little: a 5-input MLP has a few hundred parameters, so the Hessian fits in memory, and it would document this directly.
- **What the result does support.** The network adds predictive flexibility at no cost to CV error. It is not evidence for a specific missing mechanism.

### Gaps
- I did not read the Rackauckas supplement (S11), so the exact data size and noise for the Lotka-Volterra recovery are unverified.
- I did not read Loman & Baker's full text. The constraint and profile-cost claims are search-level only.
- I found no paper that sets a numerical threshold such as "N independent input trajectories" for UDE functional identifiability. The literature frames it qualitatively or through differential algebra.

---

## Q2. Known pitfalls, and how out-of-treatment generalisation should be tested

### Takeaway
Documented pitfalls are: the NN absorbing mechanistic dynamics; multimodal loss landscapes that need many starts; strong dependence on regularisation strength; noise and sparsity producing qualitatively wrong dynamics; and extrapolation in the NN's input space. Hybrid-modelling reviews say a serial hybrid (an NN replacing one kinetic term, as in Study 1) extrapolates better than a black box only when the surrounding structure is right and the NN inputs stay in range. Study 1's ethylene LOTO violates the second condition.

### Cited Findings
- **Philipps et al. 2025 [full text]:**
  - **Multi-start.** They used 10,000 starts (glycolysis), 3,000 (STAT5 scenarios 1-3) and 30,000 (scenario 4), sampling mechanistic parameters and hyperparameters jointly, because landscapes are "multi-modal."
  - **Weight decay.** An L2 penalty λ‖θ_ANN‖² keeps the ANN from absorbing mechanistic dynamics; "successful fits were more than four times as likely with 1 < λ < 10 compared to no regularisation." Regularisation strength had the strongest effect on success of all hyperparameters.
  - **Other choices.** Log transforms for positive parameters and tanh transforms for bounded ones. Maximum likelihood with jointly estimated noise parameters. ADAM then BFGS. Early stopping on a train/validation split. Input normalisation gave no clear benefit. No consistent preference for network size.
  - **Data and noise.** They tested 8-61 points per observable and 5-35% noise. Sparsity mattered most at low data (8 vs 16 points). Under poor data, models recovered "dampened rather than sustained oscillations," which is qualitatively wrong dynamics. One scenario produced negative concentrations without constraints.
  - [Philipps et al. 2025](https://doi.org/10.1038/s41540-025-00550-w)
- **Giampiccolo et al. 2024 [full text]:**
  - Training needs local, gradient-based methods, unlike global search for pure mechanistic models. That is why they wrap mechanistic initial values in Bayesian-optimisation hyperparameter search.
  - Hyperparameter tuning is the most expensive pipeline step.
  - With 5% noise, a parameter (k1 in one test case) that was identifiable without noise became non-identifiable.
  - [Giampiccolo et al. 2024](https://doi.org/10.1038/s41540-024-00460-3)
- **von Stosch et al. (Comput Chem Eng 2014, 60:86-101) [search-level].**
  - The review concludes that hybrid techniques "do not automatically lead to better results," but rational knowledge integration can significantly improve outcomes.
  - The serial and parallel hybrid structures are attributed to this review by later work. In serial, the data-driven part covers only the unknown term. In parallel, a data-driven model corrects the mechanistic output.
  - [von Stosch et al. 2014](https://doi.org/10.1016/j.compchemeng.2013.08.008)
- **Secondary (search-level, reviews of bioprocess hybrid modelling; primary sources not opened):**
  - Parallel configurations "are known not to retain any extrapolation capabilities beyond a data-driven model" (attributed to Van Can et al. 1996).
  - A serial model replacing a missing term is "expected to perform significantly better than the parallel, especially in extrapolation" when structure is well known.
  - Schubert et al. noted the "need for reliability monitoring of the neural network outputs outside the training domain."
  - I did not open these primary papers. Treat this as reported consensus, not verified.
- **Guo et al. (Postharvest Biol Technol 2026, 234:114103) [abstract/record].** Incorporating kinetic knowledge into a neural network improved accuracy and temporal extrapolation on synthetic quality-decay data, and a greenhouse-tomato visual-quality case supported this. The authors stress that human judgement is still needed. [Guo et al. 2026](https://doi.org/10.1016/j.postharvbio.2025.114103)
- **Plate, Martensen & Sager (arXiv:2408.07143) [abstract].** The many ANN weights cause overfitting and a singular FIM. Lumping weights or SVD of the FIM reduces this, and optimal experimental design for UDE training data gave "better data efficiency and extrapolation" in their numerics. [Plate et al. 2024](https://arxiv.org/abs/2408.07143)

### Inferences
- **Why the ethylene LOTO failed (226.7 Hz vs GP 81.2).** In the two non-ethylene treatments, chamber ethylene is identically 0 (erratum 4). The NN therefore never saw a non-zero value of one of its five inputs during LOTO training, so it extrapolates arbitrarily in that coordinate.
  - The GP does not take mechanistic states as inputs in the same way, so it is not forced to extrapolate there. This is the "reliability outside the training domain" problem flagged in the bioprocess literature.
  - It is an input-coverage failure, not evidence against hybrid modelling per se.
- **A research-grade out-of-treatment test should:**
  1. keep leave-one-treatment-out (or leave-one-condition-out) as the primary generalisation metric, not secondary to fruit-grouped CV;
  2. report per-input training ranges against held-out ranges, and flag any held-out input outside the training hull;
  3. compare against a mechanism-only refit and a GP on the same splits, as Study 1 already does;
  4. preregister whether the claim is interpolation or extrapolation.
- **Cheap fixes the literature points to:**
  - Constrain the rate NN to be monotone non-decreasing in internal or chamber ethylene, which is biologically motivated. Loman & Baker report that constraints help (search-level); Philipps calls for biological constraints.
  - Do not feed the NN inputs that are constant across most treatments.
  - Use the closed-box ethylene input the README already proposes for box non.
- **Training-protocol gaps against Philipps' recommendations.** Study 1 used a fixed weight decay of 1e-3 in LOTO and tuned weight decay on 1,500-step fits but trained for 3,000 steps. The number of random starts is not stated in the README. Philipps found λ in roughly [1, 10] (on their likelihood scale) to be the dominant success factor. A λ sweep chosen by inner CV, with at least tens of starts, is the established minimum.
- **Reading the headline result.** 80.45 vs 78.8 is consistent with von Stosch's warning: hybrids are not automatically better. The prior that a UDE should beat a GP on in-distribution fruit-grouped CV was never strong; the expected advantage is out-of-condition.

### Gaps
- I found no quantitative benchmark that isolates serial vs parallel hybrid extrapolation error; the claims are review-level.
- I found no paper giving a formal statistical test for "out-of-treatment generalisation" in UDEs. Practice is ad hoc held-out conditions.
- The units and scale of Philipps' λ depend on their likelihood normalisation, so "1 < λ < 10" does not transfer numerically to Study 1's MAE or MSE loss.

---

## Q3. SINDy with small noisy data: weak, ensemble, Bayesian, implicit (SINDy-PI), stability selection, threshold choice and "readability"

### Takeaway
Plain STLSQ with a hand-set threshold is known to be fragile at low data and high noise. The field's answers are: ensembling or bootstrap with inclusion probabilities (E-SINDy, established and in PySINDy); stability selection for a data-driven inclusion criterion; weak or integral forms for noise; Bayesian SINDy for coefficient uncertainty; and implicit SINDy or SINDy-PI for rational, Michaelis-Menten-type terms. None of these papers defines "readability." The operational substitutes are sparsity, stability across resamples, and information criteria (AICc).

### Cited Findings
- **Fasel, Kutz, Brunton & Brunton, "Ensemble-SINDy" (Proc R Soc A 2022; arXiv:2111.10992) [full text via ar5iv].**
  - **Method.** Bagging (bootstrap rows, mean coefficients), bragging (median) and library bagging (subsample library terms). Inclusion probability is the fraction of ensemble models with a non-zero coefficient; terms with inclusion below `tol` are zeroed. They used tol = 0.6 for b(r)agging and 0.4 for library bagging in the Lorenz appendix.
  - **The threshold is fixed by hand.** The STLSQ threshold was simply set to λ = 0.2 for all methods; no selection procedure is given.
  - **Reported gains.** Ensembling improved WSINDy noise robustness by a factor of about 2.3 on average. It identified Lotka-Volterra from 21 yearly lynx-hare points, and ensemble coefficient distributions give posterior-predictive forecasts with 95% intervals.
  - Original stability selection performed slightly worse than b(r)agging.
  - [Fasel et al. 2022](https://doi.org/10.48550/arXiv.2111.10992)
- **Maddu, Cheeseman, Sbalzarini & Müller, "Stability selection enables robust learning of differential equations from limited noisy data" (Proc R Soc A 2022, 478:20210916; arXiv:1907.07810) [search-level].**
  - Stability selection chooses the regularisation level automatically "without requiring manual tuning," and gives "an interpretable criterion for any term's inclusion."
  - It works with LASSO, IHT, HTP or STRidge (de-biased IHT was best).
  - It was applied to real C. elegans polarity data.
  - [Maddu et al. 2022](https://arxiv.org/abs/1907.07810)
- **Messenger & Bortz, WSINDy (arXiv:2005.04339) [search-level].**
  - Integrating against test functions avoids pointwise derivatives. It handles noise-to-signal ratios often above 0.1 and recovers roughly twice the significant digits of standard SINDy.
  - **Caveat** (arXiv:2211.16000, search-level): WSINDy is only conditionally asymptotically consistent, and above a critical noise level with fast-growing nonlinearities it can produce spurious terms.
  - [WSINDy](https://arxiv.org/abs/2005.04339); [consistency caveat](https://arxiv.org/abs/2211.16000)
- **Fung, Fasel & Juniper (arXiv:2402.15357, v2 Sep 2024; preprint) [abstract].** A Bayesian recast of SINDy with Gaussian approximations to the prior and likelihood. It "quantifies uncertainty in the parameters" and is reported "more robust when learning the correct model from limited and noisy data," shown on Lynx-Hare. No journal version was found on the page. [Fung et al. 2024](https://arxiv.org/abs/2402.15357)
- **Kaheman, Kutz & Brunton, SINDy-PI (Proc R Soc A 2020; arXiv:2004.02322) [search-level].**
  - Earlier implicit-SINDy was "extremely sensitive to noise." SINDy-PI recasts it as a convex, parallelisable problem.
  - Rational dynamics ẋ = N(x)/D(x) are handled as ẋD(x) − N(x) = 0.
  - Mangan, Brunton, Proctor & Kutz (arXiv:1605.08368) [search-level] earlier recovered Michaelis-Menten enzyme kinetics with implicit SINDy.
  - [SINDy-PI](https://arxiv.org/abs/2004.02322); [Mangan et al. 2016](https://arxiv.org/abs/1605.08368)
- **Kaptanoglu et al., PySINDy update (JOSS, DOI 10.21105/joss.03994; arXiv:2111.08481) [abstract].** The Python package includes implicit libraries, the integral (weak) form, ensembling (including across optimisers) and constrained or stability-promoting optimisers. It is pure Python, so it is CPU and laptop friendly. [Kaptanoglu et al. 2022](https://arxiv.org/abs/2111.08481)
- **Riezzo, Rogers, Kay & Zhang (ESCAPE 36, Syst Control Trans 5:855-860, 2026, DOI 10.69997/sct.191227) [full text].**
  - They note that SINDy's application to biochemical processes is "limited by the requirement for a suitably large library."
  - **Selection.** PySR candidates are chosen along the accuracy-complexity Pareto front by AICc.
  - **Gradient-space approach.** First estimate time-varying parameter profiles with a smoothness regulariser, then run symbolic regression on those profiles. This recovered ground truth, whereas fitting concentrations directly "struggled to distinguish between structurally different models."
  - **Limitations they state.** No noisy-data validation; in-silico data only (3 experiments).
  - [Riezzo et al. 2026](https://doi.org/10.69997/sct.191227)

### Inferences
- **Study 1's selection rule was the weakest link, separate from identifiability.** "Sparsest law with R² ≥ 0.95 against the network" is a single-fit threshold with no resampling. Under E-SINDy or stability selection, the natural criterion is the inclusion probability of each term across bootstraps and outer folds.
  - Applied to the post-hoc nested result: fclim appeared in 3 of 4 folds (0.75 ≥ 0.6, kept); log10 C2H4 in 2 of 4 (0.5 < 0.6, dropped). Fold 0 produced no law.
  - With only 4-5 folds these proportions are very coarse; bootstrap ensembles of 100 or more fits are the published practice.
  - This is my illustration, not a re-analysis.
- **Collinearity defeats every sparse method.** Condition number 68 means STLSQ, LASSO and E-SINDy will all swap between correlated terms. Stability selection would correctly report low inclusion for the whole correlated group rather than a confident wrong law. That is the honest output when inputs are confounded with time.
- **SINDy-PI is relevant to the next step.** Gwanpua-type enzyme and ethylene kinetics contain Michaelis-Menten and saturating terms. A polynomial or log library cannot express a ratio compactly, so it inflates term count and destroys readability. An implicit or rational library is the literature-sanctioned fix.
- **A defensible definition of "readable":**
  - sparse: few terms;
  - stable: high inclusion probability across resamples and folds;
  - identifiable: low condition number or narrow coefficient posteriors;
  - sign-consistent with known biology (for example, a rate increasing with ethylene);
  - selected by an information criterion (AICc) or CV, not a fixed R² cut.
  
  Each element is sourced above (E-SINDy, Maddu, Bayesian SINDy, Riezzo). The combination is my synthesis.

### Gaps
- I could not open the PySINDy optimizer API page (404), so the current class names (for example, a sparse Bayesian regression optimizer) are unverified.
- No paper I found gives guidance for choosing the STLSQ threshold when distilling a trained UDE network as opposed to raw data. Rackauckas and the follow-ups do not specify one in the material I read.
- WSINDy and SINDy-PI details are search-level only.

---

## Q4. Alternatives: GP-augmented ODEs and latent force models, symbolic regression via PySR, Bayesian model averaging, bioprocess hybrid modelling

### Takeaway
Three alternatives fit a CPU laptop and directly address Study 1's weaknesses:
- **GP latent force models** put a GP on the unknown forcing or rate term and give calibrated uncertainty with very few hyperparameters.
- **Gradient-space or profile-then-regress symbolic regression** estimates the rate profile first, then searches for an expression, with AICc selection.
- **Classic serial hybrid modelling** from bioprocess engineering is the parent tradition of UDEs, with a 30-year literature on when hybrids help.

### Cited Findings
- **Álvarez, Luengo & Lawrence, "Latent Force Models" (AISTATS 2009, PMLR v5) [search-level].**
  - Motivation: pure data-driven methods struggle "when data is scarce relative to model complexity or when the model must extrapolate," and full mechanistic specification may be infeasible.
  - Method: a mechanistic linear ODE is driven by unobserved forces with GP priors. Outputs are then jointly Gaussian, so inference is standard GP regression.
  - Case studies include computational biology.
  - The extended version is IEEE TPAMI 2013, arXiv:1107.2699 [search-level].
  - [Álvarez et al. 2009](https://proceedings.mlr.press/v5/alvarez09a.html); [arXiv:1107.2699](https://arxiv.org/abs/1107.2699)
- **Cranmer, PySR (arXiv:2305.01582) [abstract].**
  - It uses a multi-population evolutionary search with an evolve-simplify-optimize loop that optimises unknown constants.
  - **Its backend is the Julia library SymbolicRegression.jl.** This matters here: Julia is not installed on the student's machine.
  - It introduces "EmpiricalBench" for recovering historical empirical equations.
  - [Cranmer 2023](https://arxiv.org/abs/2305.01582)
- **Riezzo et al. 2026 [full text].** Embedding symbolic regression inside the kinetic backbone and fitting concentrations was worse than first identifying the time-varying parameters and then running SR on them. AICc chose along the Pareto front, and iterative "freezing and mutating" of terms recovered complex expressions. [Riezzo et al. 2026](https://doi.org/10.69997/sct.191227)
- **Roesch, Rackauckas & Stumpf, "Collocation based training of neural ODEs" (Stat Appl Genet Mol Biol 2021, 20(2):37-49) [search-level].** Collocation (fitting to smoothed derivative targets) replaces repeated ODE solves for fast training. It is reported robust to data quantity and quality on systems-biology examples. [Roesch et al. 2021](https://doi.org/10.1515/sagmb-2020-0025)
- **von Stosch et al. 2014 [search-level]** on serial and parallel hybrid semi-parametric models in (bio)chemical engineering. [DOI](https://doi.org/10.1016/j.compchemeng.2013.08.008)
- **Xiao & Li (Comput Electron Agric 2022, 193:106651) [abstract/record].** A closed-form kinetic kiwifruit-softening model with at-harvest NIR spectra entered as functional covariates beat PLS and SVR for post-storage firmness. The authors say accuracy is not yet industrial grade. [Xiao & Li 2022](https://doi.org/10.1016/j.compag.2021.106651)

### Inferences
- **The GP latent force model is the most natural Bayesian counterpart to Study 1.** Firmness decay is dφ/dt = −r(t)φ, so log φ is linear in the integral of r(t). Putting a GP (constrained positive, for example via a log-GP) on r, or on its dependence on one ethylene covariate, gives a model with three or four hyperparameters instead of hundreds of NN weights. It produces posterior uncertainty on r. With the identical-input problem it will honestly show wide uncertainty rather than a spurious law.
  - It runs in numpy, scikit-learn or GPyTorch within 1-2 GB of RAM for a few hundred fruit if inducing points or per-treatment aggregation are used. That is a feasibility judgement, not a cited benchmark.
- **The Riezzo profile-then-regress route maps directly onto Study 1.**
  1. Estimate a smooth per-treatment softening-rate profile r(t) directly from firmness (log-derivative with a smoothness penalty).
  2. Regress r on candidate states with E-SINDy or SR, selected by AICc.
  
  This removes the NN entirely and makes the identifiability problem visible: there are only as many independent r(t) curves as distinct treatments.
- **Bayesian model averaging over candidate mechanistic rate laws** (for example, first-order, enzyme-proportional, ethylene-saturating Michaelis-Menten, thermal-time Arrhenius) is a natural small-data alternative to free-form discovery. I did not open a specific source for BMA in kinetic ODEs, so this is uncited; see Gaps.
- **PySR's Julia dependency** is a practical barrier. PySINDy, plain scipy and scikit-learn are fully Python. Whether PySR's automatic Julia install works offline or within the RAM budget was not checked.

### Gaps
- Latent force model sources are search-level; I did not verify kernel forms or any non-negativity treatment.
- I opened no primary source for Bayesian model averaging or multi-model inference over ODE rate laws, or for a "physics-informed GP" specific to kinetics. These remain uncited suggestions.
- I did not verify whether PySR can run without a pre-installed Julia (via juliacall's auto-install) on this laptop.

---

## Q5. Has UDE or SINDy been applied to fruit ripening, postharvest, plant physiology or food quality? Is Study 1 novel?

### Takeaway
Hybrid knowledge-plus-neural modelling in postharvest science exists. Guo et al. 2026 propose an SciML framework for fruit and vegetable quality with a tomato case, and Xiao & Li 2022 fused a kinetic kiwifruit firmness model with data-driven NIR covariates. My searches did not find a UDE with a neural rate term inside an ethylene-ripening ODE, or SINDy/SR distillation of a ripening rate law. So "UDE + sparse distillation in the Gwanpua avocado model" appears to be an unreported application, not an unreported method class.

### Cited Findings
- **Guo, Harbers, Heuer, Min, Liu, Woltering, Marcelis & van der Sman (Postharvest Biol Technol 2026, 234:114103) [abstract/record].**
  - It is a conceptual SciML framework with a decision tree for choosing between data-driven, knowledge-driven and hybrid models.
  - Kinetic knowledge embedded in an NN improved accuracy and temporal extrapolation on synthetic decay data and on greenhouse tomato overall visual quality.
  - The record does not specify whether the model is a UDE, and does not mention firmness, ethylene or symbolic regression.
  - [Guo et al. 2026](https://doi.org/10.1016/j.postharvbio.2025.114103)
- **Xiao & Li 2022 [abstract/record]:** kiwifruit firmness, a closed-form kinetic softening model fused with functional regression on NIR. [Xiao & Li 2022](https://doi.org/10.1016/j.compag.2021.106651)
- **No hits.** A targeted search for SINDy or symbolic regression with postharvest, firmness or ripening kinetics returned no applied paper; the nearest was bioprocess SR (Riezzo et al. 2026). [Riezzo et al. 2026](https://doi.org/10.69997/sct.191227)

### Inferences
- **Safe novelty phrasing:** "To our knowledge (searches to Dec 2026), a neural rate term inside the Gwanpua ethylene-ripening ODE, distilled by sparse regression, has not been reported." Guo et al. 2026 should be cited as the closest postharvest SciML precedent.
- **Claims to avoid:** "first hybrid ML model for fruit quality" (false, given Guo et al. and Xiao & Li), and "discovered softening law" (withdrawn; see Q1).
- **A stronger contribution than the novelty claim:** a documented negative result. With effectively two input trajectories, the rate law is not identifiable, and the paper shows how stability checks expose this. That is useful to the postharvest SciML community Guo et al. are building.

### Gaps
- The search was limited to a few web queries. Coverage of Scopus/WoS-only postharvest venues and non-English literature was not checked, so absence is not proof.
- I did not read Guo et al.'s full text, so I cannot say whether their tomato hybrid is a UDE, a physics-informed NN or a feature-engineered network.

---

## Q6. Future-work directions named in this literature, and which a student can run on a CPU laptop (Python/PyTorch, about 1-2 GB RAM, no Julia)

### Takeaway
The literature's own future-work lists converge on six themes:
- identifiability-aware UDE training and analysis;
- constraints and regularisation that keep the NN from absorbing mechanism;
- symbolic regression or sparsity for model selection;
- faster training (collocation or multiple shooting);
- optimal experimental design;
- uncertainty quantification.

Most are feasible at Study 1's scale (5-input MLP, hundreds of parameters, a few hundred fruit).

### Cited Findings (directions as named by the sources)
- **Philipps et al. 2025, Discussion [full text]:**
  - global multi-start strategies to handle non-identifiability and "pronounced uncertainties";
  - better regularisation to balance ANN flexibility with interpretable mechanism;
  - biological constraints such as non-negativity;
  - model selection via "sparsity-enforcing regularisation or symbolic regression";
  - multi-shot or collocation for efficiency;
  - hierarchical optimisation of observable mappings.
  
  [Philipps et al. 2025](https://doi.org/10.1038/s41540-025-00550-w)
- **Giampiccolo et al. 2024, Discussion [full text]:**
  - compare TPE with GP-based, evolutionary and genetic hyperparameter tuning;
  - more test cases to set the ε and δ thresholds less arbitrarily;
  - replace FIM confidence intervals with profile likelihood or bootstrap, which are more reliable in mechanistic models.
  
  [Giampiccolo et al. 2024](https://doi.org/10.1038/s41540-024-00460-3)
- **Fasel et al. 2022 [full text]:** combine E-SINDy active learning with model predictive control; build task-agnostic models for model-based RL. They name learning from limited, noisy data as the key open challenge. [Fasel et al. 2022](https://doi.org/10.48550/arXiv.2111.10992)
- **Riezzo et al. 2026 [full text]:** validate under noisy data and on more complex systems; human-in-the-loop SR combined with sparse regression. [Riezzo et al. 2026](https://doi.org/10.69997/sct.191227)
- **Plate et al. 2024 [abstract]:** optimal experimental design to generate UDE training data, with FIM dimension reduction. [Plate et al. 2024](https://arxiv.org/abs/2408.07143)
- **Loman & Baker 2025, and Loman, Browning & Baker 2026 [abstract]:** functional identifiability analysis (practical and structural) as a prerequisite for model discovery. [2510.14140](https://arxiv.org/abs/2510.14140); [2606.30289](https://arxiv.org/abs/2606.30289)
- **Fung et al. 2024 [abstract]:** fast Bayesian SINDy for uncertainty in discovered coefficients. [2402.15357](https://arxiv.org/abs/2402.15357)

### Inferences: concrete, CPU-feasible methods for a Study 1 follow-up
Ordered by value per effort. Feasibility notes are my judgement for a model of a few hundred parameters on a few hundred fruit.

1. **Fix the data design before the method.** Give box non its closed-box ethylene input (already proposed in the README), so the network sees three or more distinct input trajectories. Drop or decorrelate inputs that are constant across treatments.
   - Basis: functional identifiability (Loman & Baker); "causal and identifiable relation" (Rackauckas).
   - Cost: none.
2. **Identifiability check on the trained UDE (Giampiccolo-style).** Compute the scaled Gauss-Newton Hessian over all NN and mechanistic parameters with `torch.autograd.functional.hessian` or a Jacobian, and report each mechanistic parameter's projection onto the near-null space (ε = 1e-5, δ = 0.05 as published).
   - Then profile one or two key mechanistic parameters: fix the value, retrain the NN, record the loss. That is about 20-50 short retrainings.
   - Cost: minutes to an hour on CPU; RAM is trivial.
3. **Regularisation and multi-start protocol (Philipps).**
   - Sweep weight decay over about 4-6 log-spaced values by inner CV.
   - Use at least 20-50 random starts per setting and report the distribution of final losses, not just the best.
   - Train with early stopping, using the same step count for tuning and the final fit (the current mismatch is 1,500 vs 3,000).
   - Cost: hours on CPU at most.
4. **Constrained rate network.**
   - Monotone in ethylene, through non-negative weights on that input path or an input-convex or monotone MLP.
   - Rate already non-negative via softplus.
   - Optionally bounded output.
   - Basis: Philipps (biological constraints); Loman & Baker (constraints help identifiability, search-level).
   - Directly targets the ethylene-LOTO extrapolation failure.
5. **Stability-based distillation with PySINDy.**
   - Replace "sparsest law with R² ≥ 0.95" with E-SINDy (bootstrap ensembles of 100-1,000 fits, inclusion-probability tol about 0.6) or stability selection.
   - Run it inside each outer fold.
   - Report inclusion probabilities as the readability evidence.
   - Add a rational or implicit library (SINDy-PI) so saturating Michaelis-Menten ethylene terms are expressible.
   - Cost: seconds to minutes; pure Python.
6. **Profile-then-regress (Riezzo gradient-space) without an NN.**
   - Estimate smooth per-treatment rate profiles r(t) from log-firmness with a smoothness penalty.
   - Fit candidate rate laws by AICc.
   - This is a strong, simple baseline that makes the identifiability limit explicit.
   - Use PySINDy or scipy rather than PySR to avoid Julia.
7. **GP latent force or log-GP rate model** as the Bayesian alternative with calibrated uncertainty (Álvarez et al.).
   - Cost: low with per-treatment aggregation or a sparse GP.
8. **Bayesian SINDy (Fung et al.) or bootstrap coefficient intervals** to attach uncertainty to any distilled law.
   - Cost: low.
9. **Optimal experimental design (Plate et al.) as a proposal, not an implementation.**
   - Use the FIM of the reduced UDE to rank which new treatment (for example, an intermediate ethylene dose or a different temperature) would most reduce rate-law uncertainty.
   - This turns the negative result into a concrete data-collection plan.
   - Feasible on a small model; the dimension reduction is the paper's contribution.
10. **Collocation training (Roesch et al.)** matters less here. Study 1 already integrates exactly with the trapezoid rule because r does not depend on φ (README erratum 7). It becomes relevant only if a future version lets the rate depend on φ or couples states.

**Established vs single-paper.**
- **Established, multi-group:** multi-start, weight decay or regularisation, profile likelihood or FIM identifiability for mechanistic models, E-SINDy and stability selection, held-out-condition testing, and the serial hybrid tradition.
- **Single-group or recent proposals:** the HNODE Hessian-projection test (Giampiccolo), functional-identifiability theory (Loman/Baker), OED for UDEs (Plate), gradient-space SR with structural correction (Riezzo, in-silico conference paper), and fast Bayesian SINDy (Fung, preprint).

### Gaps
- No source gave memory or runtime benchmarks for these methods on consumer CPUs. The feasibility statements are my estimates from model size.
- I did not verify current PySINDy class names for ensemble or Bayesian optimizers (the docs page returned 404).
- I found no paper applying UDE optimal experimental design or functional identifiability to plant or fruit systems, so these are transfers, not precedents.
