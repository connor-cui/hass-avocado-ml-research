# Neural simulation-based inference (NPE) for small-data mechanistic ODE models: audit of Hass Studies 2, 2b, 2c and future work

Scope note. These notes cover the project's Study 2 (Gaussian NPE, 7 barrels, 120,000 simulations), Study 2b (atanh-bounded 8-component full-covariance mixture density network, MDN) and Study 2c (design-conditioned MDN, 250,000 simulations, frozen and then tested on Eaks 1983). What was done comes from the local files `model/hass_direct_ml/README.md`, `protocol_2c.json` and `docs/hass_direct_ml_STATUS.md`, read on 6 Dec 2026. Literature sources were opened through arXiv abstract records (export.arxiv.org API), arXiv HTML/PDF full text, or PMC. "Full text" marks papers read beyond the abstract. Dates are flagged: older means 2016-2021, newer means 2022-2026. The search budget was limited, so absence findings (for example, no agricultural applications found) are "not found in roughly 4 targeted searches", not proof that none exist.

## 1. Calibration diagnostics: what is standard, what each misses, what the project lacks

### Takeaway
The current standard is a set of diagnostics used together, because none is sufficient alone. SBC/rank tests and expected coverage are necessary but not sufficient: the prior itself passes them. They should be paired with an informativeness measure (contraction or expected information gain), a joint-region test (HPD expected coverage or TARP), a data-dependent SBC test quantity, local diagnostics at the real observations (L-C2ST), and, where a reference exists, a two-sample test (C2ST). Study 2b reports only marginal coverage plus rank chi-square, which leaves its most important claim, that the posteriors are informative and correct at the real barrels, under-tested.

### Cited Findings
- SBC (Talts et al. 2018, older) is "a general procedure for validating inferences from Bayesian algorithms capable of generating posterior samples". It identifies inaccurate computation and gives graphical summaries of the kind of failure. — [Talts et al., arXiv:1804.06788](https://arxiv.org/abs/1804.06788)
- Standard SBC implementations "could never detect large classes of problems including when the posterior is equal to the prior". Modrák et al. (2023, newer) fix this by adding data-dependent test quantities and argue that "the joint likelihood of the data is an especially useful test quantity". — [Modrák, Moon, Kim & Bürkner, arXiv:2211.02383, DOI 10.1214/23-BA1404 (Bayesian Analysis)](https://arxiv.org/abs/2211.02383)
- The SBI practical guide (Deistler et al. 2025, newer, full text partly read) warns that global checks "might not detect issues... if SBI returns an uninformative posterior (in particular, the prior distribution passes these checks)". It treats them as necessary conditions only. Expected coverage (HPD-based) tests the joint posterior and catches miscalibrated correlations but cannot name the faulty parameter. SBC checks marginals, so it localizes problems but "can pass while higher-order moments are wrong". — [Deistler et al., arXiv:2508.12939](https://arxiv.org/abs/2508.12939)
- The same guide lists local diagnostics (LCT, L-C2ST, posterior SBC) for individual observations. They catch subtler failures but cost more simulations and can themselves err. It also says posterior predictive checks cannot confirm a posterior is correct: one collapsed onto the maximum-likelihood estimate can pass. — [Deistler et al., arXiv:2508.12939](https://arxiv.org/html/2508.12939)
- Hermans et al. define expected coverage as the expected rate at which the true θ falls in the 1−α HPD region of the estimator. A posterior is "conservative" when coverage is at least the credibility level. They state that coverage "is limited in its ability to determine the information gain... Consider an estimator whose posteriors are identical to the prior... the expected coverage probability is equal to the credibility level". So a complete analysis should add "the expected information gain E[log p(θ|x) − log p(θ)]... or classifier two-sample tests when the ground-truth" is available. (TMLR 11/2022, full text.) — [Hermans et al., arXiv:2110.06581](https://arxiv.org/abs/2110.06581)
- TARP (Lemos et al. 2023, newer) estimates coverage from posterior samples only, using randomly placed reference points. The authors "prove that [the] approach is necessary and sufficient to show that a posterior estimator is accurate". They show it detects inaccurate inferences where existing coverage methods fail. — [Lemos et al., arXiv:2302.03026](https://arxiv.org/abs/2302.03026)
- L-C2ST (Linhart et al. 2023, newer) evaluates the posterior estimator locally "at any given observation" and does not need samples from the true posterior. Most approaches, it notes, check the estimator "only in expectation over the observation space", which cannot show for which observations the approximation can be trusted. — [Linhart, Gramfort & Rodrigues, arXiv:2306.03580](https://arxiv.org/abs/2306.03580)
- The ECDF simultaneous-band graphical uniformity test (Säilynoja et al. 2022) is the modern alternative to binned rank histograms for SBC. It gives simultaneous confidence bands for the PIT/rank ECDF. — [Säilynoja, Bürkner & Vehtari, arXiv:2103.10522, DOI 10.1007/s11222-022-10090-6](https://arxiv.org/abs/2103.10522)
- The `sbi` toolkit (Boelts et al. 2024, newer) bundles inference methods with "diagnostic tools" and tested defaults, in PyTorch. — [Boelts et al., "sbi reloaded", arXiv:2411.17337](https://arxiv.org/abs/2411.17337)

### Inferences
- **What Studies 2/2b did.** They ran marginal central-interval coverage at 50/80/95% on 1,000 held-out simulations, plus a per-parameter rank chi-square. The README's erratum 7 notes the bins were uneven, which slightly inflates the chi-square. These two checks are SBC-type marginal checks. By the sources above, they cannot rule out prior-like or under-informative posteriors, and they cannot catch wrong correlations between parameters (log Vmax and log k_diff are plausibly correlated in an efflux-only likelihood).
- **Diagnostics the project lacks:**
  - (a) A posterior-contraction or expected-information-gain report on the SBC set. This is cheap: the prior variance is 1 per parameter.
  - (b) Joint HPD expected coverage (Hermans), or TARP, to test correlations.
  - (c) An SBC test quantity based on the data log-likelihood (Modrák). Here the likelihood is tractable, because the noise model is Gaussian on log(efflux+0.01). This test is directly available and is the specific fix for the "prior passes" blind spot.
  - (d) Local L-C2ST at T02, T05 and each Eaks series. Global calibration over the prior's predictive distribution says little about the specific real observations, especially T02, which sits near the prior edge (erratum 2).
  - (e) A C2ST of NPE samples against the MCMC reference samples, in place of the median rule (section 5).
  - (f) ECDF-band SBC plots in place of binned chi-square.
- **Coverage within ±5 points is a lenient rule for 2,000 test cases.** The binomial SE of a 95% coverage estimate at n=2,000 is about 0.5 points, so ±5 points lets through moderate overconfidence. This is my calculation, not from a source. Hermans et al.'s framing suggests reporting whether coverage falls below nominal (overconfident) separately from above (conservative), rather than a symmetric band.

### Gaps
- I did not open the full Deistler et al. diagnostics appendix (A3/A5 were truncated), so its exact recommended minimum set and sample sizes are not captured.
- I did not open the TARP full text to confirm the conditions on the "necessary and sufficient" claim (it is stated for the reference-point distribution and in expectation).

## 2. Model misspecification and the sim-to-real gap: detection, robust NPE, validating real-data results without true θ

### Takeaway
It is now well established (2022 onward) that naive NPE can fail badly on misspecified data. It can be confidently wrong, with posteriors "misleading and erratic", and well outside the prior. Calibration on simulations says nothing about this. Standard practice is to (i) test whether each real observation lies in the typical set of simulations before trusting its posterior, (ii) run posterior predictive checks, and (iii) if a gap is found, use a robust method or revise the simulator or noise model. No single robust method is established as the default. For real data where θ is unknown, the strongest available validations are an exact-likelihood posterior reference, posterior predictive checks and out-of-sample forecasting. Study 2c's forecast check moves in this direction.

### Cited Findings
- Cannon, Ward & Schmon (2022) ran "the first comprehensive study of the behaviour of neural SBI algorithms in the presence of various forms of model misspecification". They found that misspecification "can have a profoundly deleterious effect" and that "no approach tested prevents failure in all cases". Correction: the third author of arXiv:2209.01845 is Sebastian M. Schmon, not Sisson as the brief listed. — [Cannon, Ward & Schmon, arXiv:2209.01845](https://arxiv.org/abs/2209.01845)
- RNPE (Ward et al., NeurIPS 2022) argues modellers should treat simulators as "idealistic representations" and should add a model criticism component and a robust inference component. RNPE extends NPE by explicitly modelling discrepancies between simulations and observed data. In artificially misspecified examples, naive NPE gave "misleading and erratic posteriors". — [Ward, Cannon, Beaumont, Fasiolo & Schmon, arXiv:2210.06564](https://arxiv.org/abs/2210.06564)
- Schmitt et al. propose an augmented training objective that imposes a probabilistic structure on the summary-network latent space. They use MMD between the summaries of observed data and of simulations to detect "potentially catastrophic misspecifications". They show posterior errors increase with the distance between the true data distribution and the typical set of simulations in summary space. — [Schmitt, Bürkner, Köthe & Radev, arXiv:2112.08866](https://arxiv.org/abs/2112.08866) (the arXiv record lists no venue; the brief's "2023" date likely refers to a later conference version I did not verify)
- Huang et al. (NeurIPS 2023 per brief; venue not verified on the record) give "the first general approach to handle model misspecification that works across different classes of SBI methods". It is a regularized loss that penalizes summary statistics that increase data-model mismatch, demonstrated with NPE and ABC and on real radio-propagation data. — [Huang et al., arXiv:2305.15871](https://arxiv.org/abs/2305.15871)
- Kelly et al. (2023, newer) show sequential neural likelihood under misspecification "can result in overconfident posteriors centred around an inaccurate parameter estimate". They add adjustment parameters that make it robust and that identify the data features the model cannot recover. Note this is for NLE, not NPE. — [Kelly, Nott, Frazier, Warne et al., arXiv:2301.13368](https://arxiv.org/abs/2301.13368)
- Gao, Deistler & Macke (2023) propose generalized Bayesian inference with amortized cost estimation (ACE), for cases where "the model cannot exactly reproduce the observed data". The likelihood is replaced by a learned cost of parameters against data. — [Gao, Deistler & Macke, arXiv:2305.15208](https://arxiv.org/abs/2305.15208)
- RoPE (Wehenkel et al. 2024) corrects misspecification using "a small real-world calibration set of ground-truth parameter measurements". The gap is modelled as an optimal-transport problem between learned representations of real and simulated data. — [Wehenkel et al., arXiv:2405.08719](https://arxiv.org/abs/2405.08719)
- An unsupervised domain adaptation evaluation (Elsemüller et al. 2025, newer) found that aligning simulated and observed summary spaces "effectively mitigates the impact of unmodeled phenomena or noise". The abstract also warns that the same alignment mechanism can fail in other scenarios (truncated in my record). — [Elsemüller et al., arXiv:2502.04949](https://arxiv.org/abs/2502.04949)
- Sensitivity-aware amortized Bayesian inference (SA-ABI; Elsemüller et al., TMLR 08/2024) uses weight sharing across alternative likelihood and prior specifications and fast re-inference under data perturbations. It proposes "deep ensembles to detect sensitivity arising from unreliable approximation (e.g., due to model misspecification)". — [Elsemüller et al., arXiv:2310.11122](https://arxiv.org/abs/2310.11122)
- Practical detection recipe from the SBI guide (2025):
  - (1) A prior predictive check: is the observation inside the range of simulations? This can miss higher-order discrepancies.
  - (2) Train an unconditional density estimator on simulated x and evaluate the observation; very low likelihood relative to training samples suggests misspecification, and the check can be done before training the inference network.
  - (3) For high-dimensional data, out-of-distribution detection in the embedding latent space.
  - Remedies include changing the prior or simulator. A too-narrow prior is itself a source of misspecification.
  - [Deistler et al., arXiv:2508.12939](https://arxiv.org/html/2508.12939)
- Hermans et al. explicitly "assumed that the simulator perfectly models the real data generating process". Their conservativeness results concern computational faithfulness only. — [Hermans et al., arXiv:2110.06581](https://arxiv.org/abs/2110.06581)
- The Vetter et al. (2025) abstract reports that NPE-PFN (TabPFN as the density estimator) "exhibits superior robustness to model misspecification". — [Vetter, Gloeckler, Gedon & Macke, arXiv:2504.17660](https://arxiv.org/abs/2504.17660)

### Inferences
- **The project has direct warning signs of sim-to-real gap.** T02 sits near the prior edge, and the Gaussian NPE put mass beyond the ±3 support (erratum 2). The Study 2b bound hides this rather than diagnosing it: an atanh bound forces the posterior inside, so a misspecified observation shows up as mass piled against the bound. The literature's first-line check is (2) above, an unconditional density or OOD score of each real curve (T01-T10, Eaks series) under the simulation distribution. It should be reported before any NPE posterior is interpreted. The 2b statistic "0.38% of draws beyond ±3" partly does this job post hoc, but it is not a misspecification test.
- **Exact MCMC reproduces the misspecification, it does not detect it.** The exact-MCMC reference uses the same simulator and likelihood, so agreement validates the amortized computation only (correctly stated in protocol_2c's "status" field). It does not validate the model on Eaks fruit. Misspecification detection must come from data-side checks: posterior predictive fit, held-out-reading forecasts, and OOD scores.
- **Validating real-data results without true θ.** The common ingredients across the sources are posterior predictive checks, an exact-likelihood reference when available (here it is), forecasts on held-out readings, and agreement across independent series. The 2c secondary forecast check (condition on the first 3 readings, score the rest against published parameters) is the closest the project has to a real-data validation. It deserves primary status in a future protocol.
- **RoPE is not usable here.** There are no measured ground-truth θ for any fruit batch, so its calibration-set requirement fails. RNPE, Huang et al.'s regularizer, ACE-GBI and the Schmitt MMD test are applicable in principle.
- **The noise model is itself a misspecification risk.** The noise σ ~ U(0.1, 0.5) on log(efflux+0.01), added independently per point, is an assumption. Real respirometry errors are likely autocorrelated, and assays differ between labs (Eaks flow-through versus Gwanpua barrels). SA-ABI-style sensitivity to the noise family is a direct audit target.

### Gaps
- I did not open the RNPE full text, so its specific error model (I believe it is a spike-and-slab error on summaries, but this is unverified) is not reported as fact.
- Published venues for Schmitt et al. and Huang et al. were not verified on the pages I opened.
- I found no source quantifying how large a discrepancy an MDN-based NPE tolerates for low-dimensional ODE time series specifically.

## 3. Amortization across experimental designs; missing data and irregular sampling

### Takeaway
Conditioning NPE on design variables, or on masks for irregular sampling, is accepted practice. Binary-mask augmentation is the best-documented encoding for missing time points in ODE models (Wang, Hasenauer & Schälte 2024). Masking can still bias posteriors in some models (Verma et al. 2025). The failure mode most relevant to Study 2c, a real design outside the training design distribution, is only lightly studied. I found no systematic paper on it; the general literature treats it as an out-of-distribution/misspecification problem.

### Cited Findings
- Wang, Hasenauer & Schälte (PLOS Comput Biol 2024, full text via PMC) compare three encodings in BayesFlow:
  - **E1, "insert c":** fill missing values with a constant.
  - **E2, "augment by 0/1":** fill and append a binary availability mask. This was the most robust, and it also improved training on variable-length data.
  - **E3, "time labels":** keep only observed entries and append their times. This performed worse on oscillatory models (FitzHugh-Nagumo, sinusoid), for reasons the authors could not determine.
  - "Insert c" misread real measurements near an ambiguous fill value.
  - Sampling the number of missing entries per individual, not per batch, reduced loss variance.
  - The test problems include a conversion-reaction ODE, FitzHugh-Nagumo and an SIR ODE/SSA.
  - [Wang, Hasenauer & Schälte, DOI 10.1371/journal.pcbi.1012184](https://pmc.ncbi.nlm.nih.gov/articles/PMC11213359/)
- The Wang et al. validation was mainly visual (posterior plots, posterior predictive checks, loss curves) against analytic/MCMC/ABC references. The paper reports no SBC or coverage metrics, does not test a mismatch between training and inference missingness patterns, and does not test real data. Missing-not-at-random is untested. — [Wang et al. 2024 (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11213359/)
- Verma, Bharti & Garg (2025, newer) formalize missing data in SBI and show that "naive imputation methods can introduce bias in the estimation of SBI posterior". They jointly learn imputation and inference within NPE using neural processes. — [Verma, Bharti & Garg, arXiv:2503.01287](https://arxiv.org/abs/2503.01287)
- Wang, Leja, Villar & Speagle (2022) note SBI "requires simulated data with identical characteristics to the observed data". Real surveys have missing observations and variable uncertainties, which they handle with a Monte Carlo technique for out-of-distribution errors and missing data. — [Wang et al., arXiv:2211.03747](https://arxiv.org/abs/2211.03747)
- The Simformer (Gloeckler et al. 2024, ICML per brief; not verified) is a transformer diffusion model that can "handle inference scenarios with missing or unstructured data" and "sample arbitrary conditionals of the joint distribution of parameters and data". — [Gloeckler et al., arXiv:2404.09636](https://arxiv.org/abs/2404.09636)
- BayesFlow (Radev et al. 2020, older) is "globally amortized": a network trained once infers posteriors on "arbitrary many real datasets involving the same model family", with a learned summary network. — [Radev et al., arXiv:2003.06281](https://arxiv.org/abs/2003.06281)
- sbibm Box 1 (older): for separate inferences on many datasets, amortized NPE is likely preferable. For many i.i.d. observations of one θ, NLE/NRE or NPE with exchangeable networks fit better. — [Lueckmann et al., arXiv:2101.04653 (AISTATS 2021), full text](https://arxiv.org/abs/2101.04653)
- Geffner et al. (2022) use score modelling so that posteriors trained on single observations can be combined at inference time ("naturally aggregate multiple observations"). — [Geffner, Papamakarios & Mnih, arXiv:2209.14249](https://arxiv.org/abs/2209.14249)

### Inferences
- **Study 2c's design matches the Wang et al. recommendation.** It uses a fixed 26-point daily grid, a mask and a design vector (the "augment by 0/1" pattern with design conditioning). This is defensible and citable.
- **The specific risks are design-coverage and missingness-pattern mismatch, both untested in the cited sources.** By the protocol, every Eaks design is inside the training support: T=20 C lies in U(4,25), pre-storage at 0 C or 10 C for 14-42 days lies in U(0,12) C x U(7,45) d, and chamber gas 0 has probability 0.35. The training distribution is not uniform over these combinations, though. Pre-storage happens with probability 0.4, and the joint (0 C, 14 d, then 20 C) region gets few samples. A support check is therefore not a density check.
- **Recommended additions:**
  - (a) Report, for each Eaks design, how many training simulations fall in a neighbourhood of its design vector.
  - (b) Run design-stratified SBC: coverage computed only on held-out simulations whose designs resemble each Eaks design (cheap, using the 2,000 held-out simulations).
  - (c) Confirm each Eaks series' sampling pattern (first day, last day, number of readings) falls within U{0..4}, U{5..25} and 4-12 readings. If an Eaks series runs past day 25 or has more than 12 readings, it is outside the trained mask distribution.
- **Masking can bias.** Verma et al. report bias from mask-based handling in at least one model. A simple self-check: on held-out simulations, compare NPE posteriors from full curves against the same curves thinned to Eaks-like sampling, and against exact MCMC on the thinned curves.

### Gaps
- I did not find a peer-reviewed systematic study of amortized NPE generalization to out-of-distribution experimental designs (searched "amortized ... conditioned on experimental design out-of-distribution"). Recent design-amortization papers appeared only as search snippets, which I did not open: JADAI, arXiv:2512.22999; SBI-BOED by Zaballa & Hui, PMC10327247. They are therefore not cited as findings.
- The Eaks 1983 sampling schedule was not checked against the mask distribution; the local data were not opened for that.

## 4. Benchmarks and comparisons: sbibm, the trust crisis, conservativeness, sequential vs amortized, flow vs mixture

### Takeaway
sbibm (2021) established C2ST against reference posteriors as the preferred accuracy metric and found no uniformly best algorithm. The "trust crisis" paper (TMLR 2022) showed all major SBI algorithms can be overconfident and found ensembles mitigate this. Balancing (BNRE 2022, then balanced NPE 2023) is the main published fix for conservativeness. Normalizing flows are the default density estimator. MDNs are acceptable for low-dimensional, unimodal-ish posteriors, which is the project's 4-dimensional case. Flow matching and diffusion are newer, more flexible options.

### Cited Findings
- sbibm (AISTATS 2021, full text): the choice of performance metric is critical. MMD with median-heuristic kernels "can be sensitive to hyperparameter choices", especially on multimodal posteriors. The authors "prefer to report and compare algorithms in terms of accuracy in classification-based tests" (C2ST), whose interpretable scale runs from 0.5 (indistinguishable) to 1. — [Lueckmann et al., arXiv:2101.04653](https://arxiv.org/abs/2101.04653)
- sbibm on PPC median distance: it "can be 'gamed' by a good point estimate even if the estimated posterior is poor and is thus not a suitable performance metric". It correlated only 0.3 with C2ST on Two Moons and 0.6 on SLCP. — [Lueckmann et al.](https://arxiv.org/abs/2101.04653)
- sbibm results: "Sequential estimation improves sample efficiency", with diminishing returns as the budget grows. Neural methods beat ABC. "There is no uniformly best algorithm". Some tasks (SLCP, Lotka-Volterra) were not solved at the given budgets. Upgrading (S)NPE/(S)NLE to neural spline flows changed results. — [Lueckmann et al.](https://arxiv.org/abs/2101.04653)
- sbibm practical advice: "if the likelihood is available, methods exploiting it (e.g. MCMC, variational inference) will generally be more efficient". The benchmark also found that reference MCMC "single chains initialized by sampling from the prior with axis-aligned slice sampling... frequently got stuck in single modes", so the MCMC strategy had to be changed. — [Lueckmann et al.](https://arxiv.org/abs/2101.04653)
- Trust crisis (Hermans, Delaunoy et al., TMLR 11/2022, full text): "all benchmarked algorithms -- (Sequential) NPE, (Sequential) NRE, SNL and variants of ABC -- can yield overconfident posterior approximations". The authors take the position that approximations "should produce overdispersed credible regions for any simulation budget", because wrongly excluding plausible values is worse than being too conservative. Ensembles, either deep ensembles on the same data or bagging, averaged as the mixture (1/n)Σ p̂_i, give higher expected coverage on average. — [Hermans et al., arXiv:2110.06581](https://arxiv.org/abs/2110.06581)
- Trust crisis research directions:
  - (1) Objective functions that force conservativeness.
  - (2) Model averaging/ensembles.
  - (3) Post-training calibration: replace the level-α credible region with the level whose empirical expected coverage equals α.
  - They also conclude that amortized methods "should be considered for sensitive applications" because global coverage diagnostics are affordable for them.
  - [Hermans et al.](https://arxiv.org/abs/2110.06581)
- BNRE (Delaunoy et al. 2022) enforces a balancing condition that increases uncertainty at small simulation budgets while keeping the same Bayes-optimal solution. It produced conservative surrogates "on all tested benchmarks and simulation budgets" with no compute overhead. — [Delaunoy et al., arXiv:2208.13624](https://arxiv.org/abs/2208.13624)
- Balanced NPE (Delaunoy et al. 2023) extends balancing to "any algorithm that provides a posterior density", including NPE, and "tend[s] to produce conservative posterior approximations". The balancing condition is reinterpreted via χ² divergence. — [Delaunoy et al., arXiv:2304.10978](https://arxiv.org/abs/2304.10978)
- Foundations: NPE via Bayesian conditional density estimation with MDNs (Papamakarios & Murray 2016, older) — [arXiv:1605.06376](https://arxiv.org/abs/1605.06376). APT/SNPE-C allows arbitrary proposals and flow estimators (Greenberg et al. 2019, older) — [arXiv:1905.07488](https://arxiv.org/abs/1905.07488). The field review is Cranmer, Brehmer & Louppe (PNAS 2020) — [arXiv:1911.01429, DOI 10.1073/pnas.1912789117](https://doi.org/10.1073/pnas.1912789117).
- The SBI guide (2025): mixtures of Gaussians are the simplest estimator. Normalizing flows are the common default for modest parameter counts. Flow matching and diffusion suit complex or high-dimensional posteriors but cost more to sample and to evaluate densities. Across 106 surveyed applications, most used "at least a few thousand simulations", with no significant correlation between parameter count and simulation count. — [Deistler et al., arXiv:2508.12939](https://arxiv.org/html/2508.12939)
- Flow matching posterior estimation (FMPE; Dax, Wildberger et al. 2023, newer) is competitive on sbibm and scales better (gravitational waves, 30% less training time). Note that the first author is Maximilian Dax; the brief's "Wildberger et al." refers to the second author. — [Dax, Wildberger et al., arXiv:2305.17161](https://arxiv.org/abs/2305.17161)
- Score-based NPE: SNPSE (Sharrock et al. 2022) is comparable to or better than SNPE — [arXiv:2210.04872](https://arxiv.org/abs/2210.04872).

### Inferences
- **The MDN choice is defensible.** Study 2b's 8-component full-covariance MDN in an atanh space suits a 4-parameter posterior; the guide lists mixtures as a valid simplest option. The textbook upgrade is a neural spline flow (the `sbi` default family). An honest ablation would compare MDN against a flow on C2ST against the MCMC reference.
- **The project has not tested ensembles or conservativeness.** Hermans et al. would ask whether coverage is at least nominal, not merely within ±5 points. Study 2b's 95% coverage ranges from 0.93 to 0.96, so some parameters are slightly overconfident.
- **The likelihood is tractable here, which matters for novelty and framing.** sbibm's advice implies MCMC is the efficient default for a single fit. The project's justification for NPE must therefore be amortization: about 8 ms against 15 minutes per batch, which enables repeated recalibration. The README already frames it this way, and that framing should stay explicit.
- **The non-converged reference has a direct precedent.** sbibm found that reference MCMC itself can get stuck, and the project's references had R-hat above 1.1. A stronger reference (more ensembles, longer runs, or importance sampling from the NPE with Pareto-k diagnostics) is the remedy.

### Gaps
- I did not open sbibm's appendix on MDN against flow ablations, so I have no quantitative MDN-versus-flow gap for low-dimensional tasks.
- I did not verify NPE-PFN's memory footprint on CPU, which matters for the 1-2 GB RAM constraint.

## 5. Is "medians within 0.3 and overlapping 90% intervals" against MCMC a valid NPE-reference criterion? What metrics do papers use?

### Takeaway
It is a reasonable, transparent preregistered tolerance check, but it is not a metric used in the SBI methods literature, and it is weak. Interval overlap is nearly always satisfied by two broad posteriors. A median gap says nothing about spread, skew or correlation. A tolerance in raw log/logit units is not scaled to posterior width. The literature compares to reference posteriors mainly with C2ST (preferred by sbibm), sometimes MMD, and secondarily coverage-based measures. Median distance is explicitly called gameable.

### Cited Findings
- sbibm uses two-sample tests between reference and approximate posterior samples. C2ST is preferred, with MMD and KSD reported on the website. Median-distance metrics can be gamed by a good point estimate. — [Lueckmann et al., arXiv:2101.04653](https://arxiv.org/abs/2101.04653)
- Hermans et al. recommend complementing coverage with "classifier two-sample tests when the ground-truth [posterior]" is available. Their Fig. 1 shows that an overconfident and a conservative posterior can have the same classifier AUROC (about 0.7), so C2ST should be paired with coverage to tell the two apart. — [Hermans et al., arXiv:2110.06581](https://arxiv.org/abs/2110.06581)
- For most real simulators, "the ground-truth posterior distribution is unavailable", so practitioners rely on calibration diagnostics instead. — [Deistler et al., arXiv:2508.12939](https://arxiv.org/html/2508.12939)
- L-C2ST evaluates local accuracy at a specific observation without true-posterior samples. It is comparable to C2ST on benchmarks. — [Linhart et al., arXiv:2306.03580](https://arxiv.org/abs/2306.03580)

### Inferences
- **Recommended replacement or supplement for 2c-style reporting.** For each real series with an adequate reference:
  - (i) C2ST accuracy between NPE draws and pooled MCMC draws, with a preregistered threshold (for example ≤ 0.6) and a permutation null. The `sbi` package ships a `c2st` utility.
  - (ii) Per-parameter standardized median gap, the gap divided by the reference posterior SD, so that 0.3 means "0.3 posterior SDs" rather than 0.3 log-units.
  - (iii) A ratio of 90%-interval widths (NPE/MCMC). Values below about 0.8 flag overconfidence.
  - (iv) A 1-D Wasserstein or KS distance per marginal.
  - (v) MCMC Monte Carlo error. The reference's own between-ensemble spread (the protocol allows 0.15) is half the 0.3 tolerance, so the test has limited resolution.
- **Keep the 0.3 rule for preregistration continuity, but do not treat it as sufficient.** Passing it does not establish posterior equivalence, and failing it with a non-converged reference is uninterpretable (as Study 2's erratum 1 already recognizes).

### Gaps
- I found no paper that uses a "median within tolerance plus interval overlap" criterion for NPE validation, so I cannot cite a precedent for it either way.

## 6. Applications of SBI/NPE to biological, agricultural, food or ODE kinetic models: is this application novel?

### Takeaway
SBI and NPE are well established in systems biology ODE models (Hasenauer group), neuroscience, epidemiology and ecology. In about four targeted searches, I found no published application of NPE to postharvest physiology, fruit ripening/ethylene kinetics, crop models or food science. Applying amortized NPE to the Gwanpua Hass ethylene model therefore appears novel as an application domain. It is not novel methodologically: MDN-NPE, masks and design conditioning all have precedents.

### Cited Findings
- SBI has "enabled scientific discoveries in fields such as particle physics, astrophysics, and neuroscience". The guide's worked examples are from astrophysics, psychophysics and neuroscience. — [Deistler et al., arXiv:2508.12939](https://arxiv.org/abs/2508.12939)
- Systems-biology ODE applications of amortized NPE with missing data: conversion reaction, FitzHugh-Nagumo, SIR. — [Wang, Hasenauer & Schälte 2024, DOI 10.1371/journal.pcbi.1012184](https://pmc.ncbi.nlm.nih.gov/articles/PMC11213359/)
- SBI for stochastic nonlinear mixed-effects models "with applications in systems biology" builds amortized likelihood and posterior approximations and refines them per individual (Stat. Comput. 36, 99, 2026). This is relevant to Study 3's hierarchical barrels. — [Häggström, Persson, Cvijovic & Picchini, arXiv:2504.11279, DOI 10.1007/s11222-026-10850-8](https://arxiv.org/abs/2504.11279)
- BayesFlow applications: population dynamics, epidemiology, cognitive science, ecology. — [Radev et al., arXiv:2003.06281](https://arxiv.org/abs/2003.06281). Simformer: ecology, epidemiology, neuroscience. — [Gloeckler et al., arXiv:2404.09636](https://arxiv.org/abs/2404.09636)
- In two searches (crop/plant growth/postharvest fruit; plant physiology/fruit ripening/food/agronomy), the results contained general SBI methods, crop-model neural emulators without NPE, and a car-following calibration paper. None was an agricultural or postharvest NPE application. — search logs only; no positive source

### Inferences
- **Claimed novelty should be scoped carefully.** A safe statement is "to our knowledge, the first application of amortized NPE to a postharvest fruit ripening model", backed by a documented search (databases and terms). The claim is not "first NPE for plant biology", which was not exhaustively checked: Web of Science/Scopus and agronomy journals were not searched.
- **The ODE-kinetics setting is mainstream for SBI.** The novelty is the domain plus the design-conditioned, out-of-study test on a different lab's assay (Eaks 1983), not the inference machinery.

### Gaps
- No search of Scopus, Web of Science, Google Scholar, or postharvest journals (Postharvest Biology and Technology; Computers and Electronics in Agriculture) was possible here. Bayesian calibration of crop models with classical MCMC/ABC is known to exist, but I did not open sources for it.

## 7. Future-work directions named in the literature, ranked for one student on a CPU laptop (1-2 GB free RAM, PyTorch)

### Takeaway
The cheapest high-value additions reuse the existing 250,000-simulation bank and trained MDN:
- likelihood-based SBC test quantities and contraction/information gain;
- joint HPD coverage or TARP;
- C2ST against the MCMC reference;
- OOD/misspecification scores for each real curve;
- a 5-member ensemble;
- post-hoc coverage recalibration;
- balanced NPE.

Mid-cost options are L-C2ST, SA-ABI-style noise-model sensitivity, the Huang et al. robust-statistics regularizer, RNPE, and a neural-spline-flow ablation. Flow matching, Simformer and NPE-PFN are stretch goals given the RAM limit.

### Cited Findings
- Ensembles (deep ensembles or bagging) mitigate overconfidence (Hermans et al. 2022) — [arXiv:2110.06581](https://arxiv.org/abs/2110.06581). Ensembles also detect sensitivity due to misspecification (SA-ABI) — [arXiv:2310.11122](https://arxiv.org/abs/2310.11122).
- Post-training calibration of credible levels using global coverage is a named research direction — [Hermans et al.](https://arxiv.org/abs/2110.06581).
- Balanced NPE pushes toward conservativeness — [Delaunoy et al., arXiv:2304.10978](https://arxiv.org/abs/2304.10978); BNRE — [arXiv:2208.13624](https://arxiv.org/abs/2208.13624).
- Data-dependent SBC test quantities (joint likelihood) — [Modrák et al., arXiv:2211.02383](https://arxiv.org/abs/2211.02383). ECDF uniformity bands — [Säilynoja et al., arXiv:2103.10522](https://arxiv.org/abs/2103.10522).
- TARP — [arXiv:2302.03026](https://arxiv.org/abs/2302.03026). L-C2ST — [arXiv:2306.03580](https://arxiv.org/abs/2306.03580).
- Misspecification detection: MMD in the summary space — [Schmitt et al., arXiv:2112.08866](https://arxiv.org/abs/2112.08866); unconditional density OOD check — [Deistler et al.](https://arxiv.org/html/2508.12939).
- Robust inference: RNPE — [arXiv:2210.06564](https://arxiv.org/abs/2210.06564); robust statistics — [arXiv:2305.15871](https://arxiv.org/abs/2305.15871); ACE generalized Bayes — [arXiv:2305.15208](https://arxiv.org/abs/2305.15208); robust SNL — [arXiv:2301.13368](https://arxiv.org/abs/2301.13368); domain adaptation, evaluated with caveats — [arXiv:2502.04949](https://arxiv.org/abs/2502.04949).
- Missing data: joint imputation and NPE with neural processes — [Verma et al., arXiv:2503.01287](https://arxiv.org/abs/2503.01287).
- Newer density estimators: FMPE — [arXiv:2305.17161](https://arxiv.org/abs/2305.17161); score-based NPE — [arXiv:2210.04872](https://arxiv.org/abs/2210.04872); compositional scores for multiple observations — [arXiv:2209.14249](https://arxiv.org/abs/2209.14249); Simformer (arbitrary conditionals, missing data) — [arXiv:2404.09636](https://arxiv.org/abs/2404.09636).
- Pre-trained/foundation SBI: NPE-PFN uses TabPFN as a training-free density estimator. It is often orders of magnitude more simulation-efficient and reported as more robust to misspecification — [arXiv:2504.17660](https://arxiv.org/abs/2504.17660).
- Amortized hierarchical/mixed-effects SBI — [Häggström et al., arXiv:2504.11279](https://arxiv.org/abs/2504.11279).

### Inferences
Ranked by cost on this laptop. These are my feasibility judgements, not from sources.
1. **Very cheap (minutes, no new simulations):**
   - (a) Posterior contraction (1 − posterior var / prior var) and expected information gain over the 2,000 SBC cases.
   - (b) SBC with the log-likelihood test quantity: the exact ODE plus Gaussian noise makes log p(x|θ) computable, and the trained MDN gives draws.
   - (c) Joint HPD expected coverage from MDN densities, plus TARP (pip package `tarp`).
   - (d) ECDF-band rank plots.
   - (e) C2ST between NPE and pooled MCMC draws for T02, T05 and the Eaks series (`sbi.utils.metrics.c2st` or a small sklearn MLP).
   - (f) Width ratios and standardized median gaps.
   - (g) Post-hoc credible-level recalibration from SBC coverage.
2. **Cheap (one to five extra trainings of the existing network on the cached bank):**
   - (h) A 5-member deep ensemble with ensemble-averaged coverage; report spread between members on each real series as an instability flag.
   - (i) An OOD score for every real curve: an unconditional MDN or flow on (x, mask, design) features, or a Mahalanobis distance in the last hidden layer, plus the Schmitt-style MMD test.
   - (j) Balanced NPE (a balancing regularizer on the same MDN).
   - (k) A neural-spline-flow ablation via `sbi`.
3. **Moderate (new simulations or more code):**
   - (l) SA-ABI-style sensitivity: retrain with an AR(1) or Student-t noise model and compare real-data posteriors.
   - (m) Design-stratified SBC near each Eaks design, plus Eaks-like thinning tests.
   - (n) The Huang et al. robust-statistics regularizer on the summary network.
   - (o) L-C2ST at each real observation (needs training classifiers on held-out simulations).
   - (p) RNPE.
4. **Stretch (may exceed 1-2 GB RAM or CPU time):**
   - (q) FMPE or score-based NPE.
   - (r) Simformer.
   - (s) NPE-PFN/TabPFN: the RAM need is unverified.
   - (t) Amortized hierarchical NPE linking to Study 3.
   - (u) Amortized Bayesian experimental design for choosing sampling days, a direction seen only in unopened search results.
- **Not feasible:** RoPE, because it needs ground-truth parameter measurements.

### Gaps
- The full future-work sections of the Deistler guide (appendix A3) and of the FMPE and Simformer papers were not read, so the "named future work" there is limited to their abstracts.
- Some 2025-2026 robust-SBI papers appeared only as search snippets and were not opened, so they are not cited: a flow-matching calibration method (arXiv:2509.23385), and active SBI for car-following (arXiv:2602.05246).
