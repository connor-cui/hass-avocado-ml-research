# High-value analyses for the Hass ripening ODE (no new data, about one day of compute)

Scope: methods only. Model = Gwanpua, Qian & East (2018) 'Hass' ODE, 5 states, Arrhenius rates, Table 2 means/SDs. Existing results: loop gain crosses 1 at T* = 3.9 C (production Ea 59 kJ/mol > loss Ea 19 kJ/mol); 13-source, 136-row storage-then-ripening database where the storage effect has the wrong sign at 0-2 C and is too strong from 8 C (found post hoc); temperature-only tests that beat a temperature-blind forecast on some sets.

Environment check done for this note: SALib is NOT installed in the project `.venv` (`ModuleNotFoundError`). numpy/scipy are present. Everything below can be done with numpy/scipy (scipy.stats.qmc gives Sobol and Latin hypercube designs); SALib is optional.

Suggested priority order for a one-day budget (my ranking, reasoning in each section): (1) threshold rigor + analytic uncertainty of T*; (2) prior predictive check of the database, clustered by source; (3) history matching / feasibility of the storage pattern; (4) global sensitivity of the storage effect; (5) nested leave-one-source-out (LOSO) evaluation of 3-5 repairs declared before any fit.

## Q1. Global sensitivity of a derived quantity (T*, storage effect): Sobol vs Morris vs PAWN vs DGSM, and sample sizes

### Takeaway
Use variance-based Sobol indices (Saltelli 2010 / Jansen-type total-order estimators) as the main analysis, with Morris mu* as a cheap screen and PAWN as a moment-independent cross-check, because T* and the storage effect are likely skewed/heavy-tailed under Table 2 draws. T* is (or can be made) a closed-form function of the parameters, so it can take 10^5-10^6 samples in seconds; the ODE-based storage effect needs a base N of about 2^11-2^13 (roughly 2x10^4 to 9x10^4 runs for 9 parameters), checked by convergence plots.

### Cited Findings
- The standard total-order estimator and design is Saltelli, Annoni, Azzini, Campolongo, Ratto & Tarantola (2010), "Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index", Computer Physics Communications 181(2):259-270, DOI 10.1016/j.cpc.2009.09.018; the paper frames cost as the number of model evaluations — [JRC repository](https://publications.jrc.ec.europa.eu/repository/handle/JRC52955)
- SALib's Saltelli sampler produces N(2D+2) rows when second-order indices are wanted (N(D+2) without them); N should be a power of 2 because Sobol-sequence convergence properties hold only then; the `saltelli` sampler is deprecated in favour of `SALib.sample.sobol` — [SALib source docs](https://salib.readthedocs.io/en/main/_modules/SALib/sample/saltelli.html)
- Negative Sobol indices usually signal an insufficient base sample size — [apsimNGpy SALib tutorial](https://apsimngpy-documentations.readthedocs.io/en/latest/Tutorial.html)
- Convergence of screening/ranking can be reached before the index values themselves stabilise, and convergence is case dependent — [arXiv 2009.01147](https://arxiv.org/pdf/2009.01147v3)
- SALib supports non-uniform input marginals through `dists` (e.g., `truncnorm`, `lognorm` with ln-space mean/SD, `triang`); when `dists` is not uniform, `bounds` become distribution parameters — [SALib advanced examples](https://salib.readthedocs.io/en/main/user_guide/advanced.html)
- PAWN (Pianosi & Wagener 2015, Environmental Modelling & Software) is a density/CDF-based, moment-independent index (Kolmogorov-Smirnov distance between conditional and unconditional output CDFs) intended to work for highly skewed or multimodal outputs where variance-based methods are less suitable — [Puy, Lo Piano & Saltelli, arXiv 1904.04488](https://arxiv.org/pdf/1904.04488); [BL record of the 2015 paper](https://eld.bl.uk/catalog/100054962133_0x000001)
- PAWN's own design choices (number of conditioning intervals, statistic, sample size) create non-negligible chances of biased rankings, unlike Sobol total-order indices — [Puy, Lo Piano & Saltelli 2020, arXiv 1904.04488](https://arxiv.org/pdf/1904.04488)
- DGSM (Sobol' & Kucherenko 2009, Mathematics and Computers in Simulation 79(10):3009-3017, DOI 10.1016/j.matcom.2009.01.023) gives an upper bound on the Sobol total index for uniform or Gaussian inputs — [RePEc record](https://econpapers.repec.org/RePEc:eee:matcom:v:79:y:2009:i:10:p:3009-3017); [Lamboni et al., arXiv 1202.0943](https://arxiv.org/pdf/1202.0943)
- Morris elementary effects with the Campolongo, Cariboni & Saltelli (2007) improved trajectory design (Environmental Modelling & Software 22:1509-1518) use mu* = mean absolute elementary effect for screening — [paper PDF](https://www.asc.ohio-state.edu/statistics/comp_exp/jour.club/CamCarSal_EngModellingSoftware-2007.pdf); [mogp-emulator Morris procedure](https://mogp-emulator.readthedocs.io/en/main/methods/proc/ProcMorris.html)
- About 42% of highly cited papers did not adequately explore the input space (one-at-a-time or local SA); Saltelli et al. (2019) "Why so many published sensitivity analyses are false", Environmental Modelling & Software 114:29-39, DOI 10.1016/j.envsoft.2019.01.012 — [UCL Discovery](https://discovery.ucl.ac.uk/cgi/export/eprint/10066597/Text/discovery-eprint-10066597.txt)

### Inferences
**Which method for 9 parameters with skewed draws.**
- Skewed *inputs* are not a problem for Sobol: you draw uniform QMC points and map them through each marginal's inverse CDF (lognormal, truncated normal). The real assumption is *independent* inputs. Table 2 gives only marginal means/SDs from one joint fit, so the parameters were almost certainly correlated in the original fit. State this as an assumption. A robustness variant: re-run with a plausible negative correlation between the production and loss pre-exponential factors (or between Ea and ln A, which are classically correlated in Arrhenius fits) and show whether the T* conclusion survives. (Shapley effects are the standard tool for dependent inputs; I did not retrieve a source in this session.)
- Skewed *outputs* are the bigger issue. If ΔEa = Ea_prod − Ea_loss can get close to 0 in some draws, T* blows up (no crossing, or a crossing far outside physiology). Variance-based indices are then dominated by a few extreme draws. Fixes: (a) analyse a bounded transform, e.g. 1/T* (in 1/K), which is linear in ln G_ref/ΔEa and well behaved; (b) analyse the indicator 1{T* lies in [0, 8] C} (Sobol indices of an indicator are a valid regional sensitivity); (c) add PAWN as a check that doesn't depend on moments. Report all three, and don't just pick the most favourable one.
- Recommended package: Morris (r = 20-50 trajectories × 10 runs = 200-500 runs) as a quick screen → Sobol first and total order on the survivors (or on all 9, since that's affordable) → PAWN cross-check. DGSM is worth adding only for T*, where the derivatives are analytic. Note that its bound is proven for uniform/Gaussian inputs, so with lognormal inputs, work in log-parameter space, where the inputs are Gaussian.

**Closed form for T* (makes the GSA nearly free and more interpretable).** If the loop gain is G(T) = G_ref·exp[−(ΔEa/R)(1/T − 1/T_ref)] with ΔEa = Ea_prod − Ea_loss, then G(T*) = 1 gives 1/T* = 1/T_ref − R·ln(G_ref)/ΔEa (sign depends on how G_ref is defined; check against the code). Local elasticities follow directly (my arithmetic, illustrative only):
- dT*/d ln G_ref has magnitude R·T*²/ΔEa ≈ 8.314 × 277² / 40 000 ≈ 16 K per unit change in ln G_ref. So a 10% change in the ratio of production to loss prefactors moves T* by about 1.6 K.
- dT*/dΔEa = T*²(1/T* − 1/T_ref)/ΔEa. With T_ref = 20 C this is about 0.38 K per kJ/mol, so an SD of 5 kJ/mol on ΔEa moves T* by about 2 K.
- These say up front that T* = 3.9 C will carry an uncertainty band of a few kelvin. The headline then has to be a probability statement, not a point.

**Headline-worthy GSA results.**
- "Under Table 2 uncertainty, Pr(T* within the 0-8 C commercial cold-storage window) = p, with 90% interval [a, b] C; x% of the variance of 1/T* comes from the two activation energies." If a single pair (Ea_prod, Ea_loss) carries most of the total-order variance, the structural claim reduces to the inequality Ea_prod > Ea_loss. That's a clean, falsifiable statement: report Pr(ΔEa > 0) under Table 2 draws.
- Gwanpua et al. calibrated at 5, 10 and 20 C ([record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........22cf99b3a583f2d12a4558f2d4428872)), so T* = 3.9 C is a short **extrapolation below the lowest calibration temperature**. Report the fraction of draws with T* < 5 C as "outside calibrated range". This is a required honesty point and also a nice framing: the model predicts a qualitative change just outside the data it was fitted on.
- For the storage effect (ODE output), compute Sobol indices separately per storage-temperature bin (0-2, 3-7, ≥8 C). A headline would be that "the parameters controlling the sign error at 0-2 C differ from those controlling the over-strong effect at ≥8 C". That would mean two separate structural defects, not one mis-set parameter.

**Sample sizes.**
- T*: base N = 2^16-2^18 is trivial with the closed form.
- Storage effect: start at N = 2^10 (11 × 1024 ≈ 11k runs without second-order indices), double to 2^11, 2^12 and 2^13, and plot first- and total-order indices with bootstrap CIs against N. Stop when the rankings and CIs are stable. If one ODE solve takes about 10-50 ms, 2^13 × 11 ≈ 90k runs takes about 15 min to 1.3 h single-core, so it fits in the budget.
- Don't compute second-order indices unless Morris sigma shows strong interactions. They cost about twice as many runs.

**Honest reporting.** GSA is a property of the model plus the assumed input distribution, not of avocados. Call it "uncertainty propagation of the published parameter estimates". It's development work (no test data involved), and it doesn't need hash-locking, but declare the output definitions (1/T*, the indicator, the bins) before running so you can't fish for a favourable output.

**Pitfalls.** Independence assumption; Table 2 SDs may be standard errors of a joint fit (state which); negative indices = too small an N; Morris on skewed outputs needs mu*, not mu; PAWN design sensitivity (report n and conditioning-interval count, and vary them once); don't call Sobol bootstrap CIs "uncertainty about the fruit".

### Gaps
- I couldn't retrieve a postharvest-specific global sensitivity paper by Hertog or Tijskens. Search turned up Hertog's probabilistic batch-variability work (tomato colour, Postharvest Biol. Technol. 2004) and an apple cold-chain GSA plus accept/reject paper (HAL 01173938) with unconfirmed authors — [HAL record](https://hal.archives-ouvertes.fr/hal-01173938). Don't cite a specific Hertog GSA paper until it's verified.
- Not verified in this session: whether `scipy.stats.sobol_indices` (believed to exist in SciPy ≥1.11) is available in the project's SciPy version. A hand-written Saltelli/Jansen estimator is about 20 lines of numpy if not.
- I found no sourced rule for a "sufficient" N; convergence plots are the accepted practice.
- The Campolongo 2007 DOI (believed to be 10.1016/j.envsoft.2006.10.004) is unverified.

## Q2. Bifurcation / continuation: showing the threshold rigorously (Jacobian eigenvalue sign at the storage steady state)

### Takeaway
Linearise the ethylene/climacteric subsystem at the pre-climacteric (storage) state, scan the leading Jacobian eigenvalue against temperature, and show it changes sign at T* while the eigenvector points along the ethylene autocatalysis direction. Back it with a fold/branch-point detection by continuation (PyDSTool/PyCont or a hand-written pseudo-arclength in scipy). Then convert the eigenvalue to an e-folding time compared with realistic storage durations, which turns a point threshold into an honest "practical threshold band".

### Cited Findings
- PyDSTool's PyCont does numerical continuation (path following) for ODE equilibria and detects bifurcation points, including limit-point (saddle-node) curves, with a saddle-node demo script — [PyCont docs](https://pydstool.github.io/PyDSTool/PyCont.html)
- PyDSTool reference: Clewley (2012), "Hybrid models and biological model reduction with PyDSTool", PLoS Computational Biology 8(8):e1002628, DOI 10.1371/journal.pcbi.1002628 — [PMC3415397](https://pmc.ncbi.nlm.nih.gov/articles/PMC3415397); [PyPI](https://pypi.org/project/PyDSTool/)
- PyDSTool continuation has been used in recent research to locate saddle-node (fold) bifurcations in small ODE models — [arXiv 2008.05226](https://arxiv.org/pdf/2008.05226)
- The model's calibration temperatures were 5, 10 and 20 C (air, 1 or 10 uL/L ethylene); Gwanpua, Qian & East (2018) Postharvest Biology and Technology 136:12-22, DOI 10.1016/j.postharvbio.2017.10.002 — [record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........22cf99b3a583f2d12a4558f2d4428872)

### Inferences
**Exact method (plain numpy/scipy; PyDSTool optional).**
1. Write the right-hand side f(x; T, θ) for the 5 states. Identify the storage reference state x*(T). Check first whether the model has a true equilibrium in storage. Many climacteric models have state variables that only increase (e.g., a climacteric fraction growing like k·E·(1−f)), whose only equilibria are "not started" (f = 0 or the seed level) and "fully ripe". If so, the right object is the linearisation at the pre-climacteric state with the slow variables frozen (a fast-slow or quasi-steady-state argument). Say so explicitly; don't call it a "steady state" if it isn't one.
2. Jacobian J(T) = ∂f/∂x at x*(T): get it analytically (by hand for 5 states) or with complex-step / central finite differences. Verify the two agree to about 1e-6 relative.
3. Scan T from −2 to 25 C in 0.05 C steps. Plot λ_max(T) = max Re eig J. The threshold is where λ_max crosses 0. For a 2×2 production-loss loop, λ crosses 0 exactly when det J = 0. That is algebraically the "loop gain = 1" condition, so you can prove analytically that gain = 1 ⇔ zero eigenvalue. That's the rigorous link between the existing finding and stability theory. Check also that the eigenvalues are real near T* (no Hopf; a real eigenvalue passing through zero is a transcritical/saddle-node-type change, not oscillatory onset).
4. Repeat for 1000-5000 Table 2 draws. Report the distribution of the crossing temperature; it should match the closed-form T* distribution from Q1 (a built-in consistency check).
5. Optional continuation: treat T (or 1/T) as the bifurcation parameter. Use PyCont's equilibrium curve and LP/BP detection, or a 30-line pseudo-arclength continuation using `scipy.optimize.fsolve` with a tangent predictor. Report the detected bifurcation type and parameter value. If PyDSTool won't install cleanly on Python 3.11/3.12, the eigenvalue scan plus the analytic det J = 0 proof is enough for a small model.
6. **Practical threshold.** Turn λ_max(T) into an e-folding time τ(T) = 1/λ_max. Above T*, with λ just above 0, takeoff takes effectively forever. The temperature where τ equals the storage duration (e.g., 14, 28, 42 days) is the operationally relevant threshold. Plot T*(storage length) as a curve. That's more honest and more novel than a single 3.9 C: the model predicts a *duration-dependent* temperature at which storage starts to "count".

**Headline-worthy result.** "The published parameters place a stability change of the ethylene loop at T* ≈ 3.9 C [90% band a-b C]: below it, perturbations in ethylene decay (λ < 0); above it, they grow. The crossing exists in x% of parameter draws and lies below the calibration range (< 5 C) in y%." Paired with the database's wrong sign at 0-2 C, this links a structural property to an observed failure. Below T*, the model says storage is ripening-inert. If the data show storage advancing ripening at 0-2 C (chilling-related ethylene or competence processes), the observed sign error is what the threshold implies, not an accident.

**Honest reporting.** The eigenvalue analysis is a property of the model, so it needs no data split. But the connection to the database's 0-2 C failure was found post hoc; say "consistent with" rather than "explains". Don't claim a biological bifurcation exists in avocados. The claim is that *the model* contains one, extrapolated below its calibration range.

**Pitfalls.** No true equilibrium (see step 1); stiff and very small rates near 0 C (use `solve_ivp` with method="LSODA"/"Radau" and tight tolerances, and check λ against tolerance noise); a positive eigenvalue with 1/λ of years is biologically irrelevant (hence step 6); results depend on the Arrhenius form holding below 5 C. Chilling physiology often violates Arrhenius (Arrhenius-plot breaks), which is itself a candidate structural repair.

### Gaps
- Strogatz, *Nonlinear Dynamics and Chaos*, is the standard textbook citation for transcritical/saddle-node classification. I didn't retrieve a page for it this session, so add the bibliographic entry by hand.
- I couldn't confirm that PyDSTool installs cleanly on Python 3.11/3.12 on Windows (the PyPI page exists; the build status wasn't checked). AUTO-07p needs compilation and is probably not worth it for a 5-state model.

## Q3. Feasibility / inverse analysis: which parameter region reproduces the observed storage pattern (history matching, ABC, LHS with acceptance)

### Takeaway
History matching with implausibility (Vernon et al. 2010; Andrianakis et al. 2015) fits this question best. It's built to *rule out* parameter space rather than produce a best fit, so an empty or tiny non-implausible region becomes a clean structural-falsification result. Because our simulator is fast, skip the emulator: evaluate implausibility directly on 10^5-10^6 space-filling parameter points. Report results as a function of the assumed model-discrepancy variance.

### Cited Findings
- Vernon, Goldstein & Bower (2010), "Galaxy formation: a Bayesian uncertainty analysis", Bayesian Analysis 5(4):619-670, DOI 10.1214/10-BA524, introduces history matching with model discrepancy and Bayes linear emulation (author order and page range differ slightly between Project Euclid and Durham; check before citing) — [Project Euclid](https://projecteuclid.org/journals/bayesian-analysis/volume-5/issue-4/Galaxy-formation-a-Bayesian-uncertainty-analysis/10.1214/10-BA524.short); [Durham repository](https://durham-repository.worktribe.com/output/1510228/galaxy-formation-a-bayesian-uncertainty-analysis)
- Andrianakis et al. (2015), "Bayesian history matching of complex infectious disease models using emulation: a tutorial and a case study on HIV in Uganda", PLoS Computational Biology 11(1):e1003968, DOI 10.1371/journal.pcbi.1003968 — [PMC4288726](https://pmc.ncbi.nlm.nih.gov/articles/PMC4288726)
  - The implausibility denominator sums observation variance, emulator (code) variance, stochastic ensemble variance and model-discrepancy variance — [PMC4288726](https://pmc.ncbi.nlm.nih.gov/articles/PMC4288726)
  - Cutoff from Pukelsheim's three-sigma rule (inputs with implausibility > 3 are ruled out); multiple outputs combined by the maximum implausibility, or the 2nd/3rd maximum for robustness, or a multivariate chi-squared form — [PMC4288726](https://pmc.ncbi.nlm.nih.gov/articles/PMC4288726)
  - Model discrepancy was set to 10% of the variance of simulator outputs, described as a conservative illustrative choice — [PMC4288726](https://pmc.ncbi.nlm.nih.gov/articles/PMC4288726)
  - Reporting tools: minimum-implausibility plots and optical-depth plots for each pair of inputs; waves started from a maximin Latin hypercube; after 9 waves, runs inside the non-implausible region had a 65% chance of fitting all 18 outputs — [PMC4288726](https://pmc.ncbi.nlm.nih.gov/articles/PMC4288726)
  - Emulators were needed because one simulation took 10 min to 3 h — [PMC4288726](https://pmc.ncbi.nlm.nih.gov/articles/PMC4288726)
- Ignoring model discrepancy gives biased, overconfident parameter estimates, and discrepancy is confounded with calibration parameters unless realistic priors are used; Brynjarsdóttir & O'Hagan (2014), Inverse Problems 30(11):114007, DOI 10.1088/0266-5611/30/11/114007 — [INIS record](https://inis.iaea.org/records/cbkr0-am688); [author abstract](https://tonyohagan.co.uk/academic/abs/simmach.html)
- ABC-SMC for parameter inference *and model selection* in dynamical systems: Toni, Welch, Strelkowa, Ipsen & Stumpf (2009), J. R. Soc. Interface 6(31):187-202, DOI 10.1098/rsif.2008.0172 — [PMC2658655](https://pmc.ncbi.nlm.nih.gov/articles/PMC2658655)

### Inferences
**How to apply with a small database (exact recipe).**
1. **Targets (z).** Don't match 136 rows individually; rows are clustered within 13 sources. Build 3-6 summary targets that encode the storage pattern, e.g. the mean storage effect (change in days-to-ripe per storage day, or whatever metric is already used) in the bins 0-2 C, 3-7 C and ≥8 C, plus a slope against storage duration in each bin. Estimate each target and its variance with a random-effects mean across sources (Q4), so the observation variance includes between-source heterogeneity.
2. **Parameter space.** Two boxes: (A) Table 2 mean ± 3 SD (in log space for rate constants); (B) wider "physiologically plausible" bounds you write down before running. Sample 2^17-2^20 scrambled Sobol or maximin LHS points (scipy.stats.qmc). Since one run is cheap, no emulator, so emulator variance = 0.
3. **Implausibility per target:** I_k(θ) = |z_k − f_k(θ)| / sqrt(V_obs,k + V_between,k + V_disc,k). Combine with I_max and the second-largest I (robustness). Cutoff 3.
4. **Waves.** Even without emulators, 2-3 refocusing waves (resample densely inside the current non-implausible region) improve resolution of a small region.
5. **Discrepancy sweep (the key novelty).** Repeat for V_disc = 0, 5%, 10%, 25%, 50% of the observed between-bin variance. Report the **smallest model discrepancy at which any parameter set becomes non-implausible**. That number is the "structural error budget" the model needs to explain the storage pattern. A large required discrepancy is quantitative evidence of structural inadequacy that doesn't depend on picking one discrepancy value.
6. **Report:** fraction of box A and box B (and prior-weighted mass under Table 2) that is non-implausible; whether the Table 2 mean lies inside; minimum-implausibility and optical-depth plots for the most active pairs (expect Ea_prod × Ea_loss); the *sign* of ΔEa within the surviving region. If the region exists only where Ea_prod ≤ Ea_loss, then reproducing the storage data requires removing the very threshold the paper identified. That's a sharp, publishable contrast.

**Headline-worthy outcomes (any of these is reportable).**
- Empty region in box B at modest discrepancy: "No parameter values within plausible ranges allow this model structure to reproduce the sign of the storage effect at 0-2 C and its size at ≥8 C together." That's structural falsification.
- Non-empty but disjoint from Table 2: the published parameters are the problem, not the structure.
- Non-empty only with ΔEa ≤ 0: the T* finding and the storage data are mutually incompatible within this structure.

**ABC vs history matching vs LHS acceptance.** All three can reuse the *same* simulation bank. History matching is the right primary analysis because its output (ruled-out space) matches a falsification claim, and it handles discrepancy explicitly. Rejection ABC on the same bank gives an approximate posterior if you later want "best region" predictions, but its tolerance choice is arbitrary and it presumes the model can fit. ABC-SMC model selection (Toni et al.) could compare the original structure with a repaired one, but it overlaps with Q5. Plain LHS-with-acceptance is history matching without a principled denominator; avoid it.

**Honest reporting.** The storage-pattern targets were identified post hoc on this database, so history matching on them is **development/exploratory**. Say "the post hoc pattern cannot be reproduced", not "the model is falsified by an independent test". Any parameter region or repair found here must be tested on held-out sources (LOSO, Q5) or the blind-holdout sets before any predictive claim. Report the discrepancy sweep in full, not just the most favourable value.

**Pitfalls.** Discrepancy confounds with parameters (Brynjarsdóttir & O'Hagan): never present one discrepancy value as "the" answer. Bin choice can create or remove the effect, so declare bins before running (hash-lock the config). With only about 2-4 sources contributing to the 0-2 C bin, V_between is poorly estimated; show results with and without the largest source. The 3-sigma rule assumes unimodal predictive distributions. Don't use the history-matched region as a "posterior" for confidence intervals.

### Gaps
- I didn't retrieve guidance on history matching with very few observational targets (3-6) and few sources. Andrianakis used 18 outputs. The "required discrepancy" framing is my suggestion, not a quoted standard method; present it as such.
- The full Andrianakis text past about 100k characters (later waves, final region fraction) wasn't read; the exact final non-implausible fraction didn't render.

## Q4. Model criticism checks expected for a 13-source, 136-row data set

### Takeaway
Referees will expect: (i) a prior (Table 2) predictive check, since the published model is not refitted, with PIT/coverage of predictive intervals; (ii) all uncertainty and error metrics clustered by source, not by row; (iii) leave-one-source-out for anything that is fitted; (iv) random-effects pooling of per-source errors with a prediction interval for a new source, using the Hartung-Knapp-type correction and a stated caveat that 13 sources give an imprecise between-source variance.

### Cited Findings
- Posterior predictive checks via realized discrepancies: Gelman, Meng & Stern (1996), "Posterior predictive assessment of model fitness via realized discrepancies", Statistica Sinica 6:733-807; the authors frame it as "assessment" of discrepancies rather than testing whether the model is literally true — [PDF (Princeton course copy)](https://www.cs.princeton.edu/courses/archive/fall09/cos597A/papers/GelmanMengStern1996.pdf); [Statistica Sinica abstract](https://www3.stat.sinica.edu.tw/statistica/J6N4/j6n42/..\j6n41\j6n41.htm)
- Posterior predictive p-values are not uniformly distributed when averaged over the prior; their interpretation is debated — [Gelman blog discussion with Greenland](https://statmodeling.stat.columbia.edu/2014/08/11/discussion-sander-greenland-posterior-predictive-checks/)
- IntHout, Ioannidis, Rovers & Goeman (2016) "Plea for routinely presenting prediction intervals in meta-analysis", BMJ Open: in 72% of 479 significant Cochrane meta-analyses with I² > 0, the prediction interval included null or harmful effects; prediction intervals are imprecise when based on few, small studies — [PMC4947751](https://pmc.ncbi.nlm.nih.gov/articles/PMC4947751)
- A modified Knapp-Hartung procedure is recommended when few studies contribute and their precisions vary (Röver, Knapp & Friede 2015) — [PMC4647507](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4647507/)
- Hartung-Knapp performs well for CIs, but 95% prediction intervals after frequentist random-effects meta-analysis should be derived with caution (Partlett & Riley 2016) — [PMC5157768](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5157768/)

### Inferences
**Recommended set (in order of referee expectation).**
1. **Prior predictive check (no refit).** Draw 2000-5000 parameter vectors from Table 2. For each of the 136 rows, simulate the storage effect and get the predictive distribution. Compute the PIT value u_i = F_i(y_i). Report (a) a PIT histogram, overall and per temperature bin; (b) empirical coverage of the 50% and 90% central intervals, *aggregated per source first*, then averaged over the 13 sources; (c) a discrepancy statistic such as the mean signed error per bin, with its prior predictive p-value. Headline: "the published parameter uncertainty does not cover the observed sign at 0-2 C: 90% interval coverage = x% (nominal 90%)". It's honest because nothing was fitted, but say the bins were chosen after seeing the failure.
2. **Source clustering everywhere.** 136 rows from 13 sources means the effective sample size is closer to 13 than 136 for anything source-level (cultivar lot, harvest maturity, lab protocol). Report the per-source mean error and the between-source SD.
3. **Random-effects summary of model error.** For each source j, compute the mean residual (observed − predicted) and its within-source SE. Pool with DerSimonian-Laird or (better) REML/Paule-Mandel τ², Hartung-Knapp(-Sidik-Jonkman) CI with t_{k−1}, and a prediction interval for a new source using t_{k−2} = t_11. That's implementable in numpy/scipy (no statsmodels needed). The prediction interval answers "how wrong is the model likely to be for the next lab/lot?", which is the right question for a structural claim. Caveat from IntHout: with 13 sources τ² is imprecise, so add a τ² profile-likelihood or Q-profile CI.
4. **LOSO for anything fitted** (repairs, any recalibrated parameter, the temperature-only model). Fit on 12 sources, predict the 13th, repeat. Report the distribution of the 13 held-out errors, not only the mean.
5. **Influence.** Leave-one-source-out for the *criticism* statistics too: does the 0-2 C sign failure survive dropping each source? If it rests on one source, say so prominently.
6. **Baselines.** Keep the temperature-blind forecast and add a "storage-has-no-effect" null. Report skill scores against the hardest baseline (consistent with the project's existing evaluation rule).

**Honest reporting.** Label clearly: prior predictive check = no fitting, but post hoc bins; LOSO results = out-of-sample by source; blind-holdout results = test. Never mix "development" and "test" metrics in one table without a column saying which is which.

**Pitfalls.** Row-level bootstrap or row-level coverage overstates precision. PPC p-values are conservative and can't be read as Type-I-error-controlled tests. Table 2 SDs may be estimation SEs (parameter uncertainty only), so predictive intervals built from them ignore between-fruit and between-lot variability; expect under-coverage even for a "correct" structure. Separate parameter-uncertainty coverage from total predictive coverage (add an estimated between-source residual variance) before calling under-coverage structural.

### Gaps
- I didn't retrieve Kirk/Stumpf-specific model-criticism or structural-identifiability references in this session (only Toni et al. 2009 from that group). Raue et al. (2009) profile likelihood would need its own check.
- I didn't retrieve the exact Higgins, Thompson & Spiegelhalter (2009) prediction-interval formula page (t_{k−2} is the standard form from memory; verify before citing).
- I found no field-specific (postharvest) norm for how many sources referees expect; the recommendations above come from meta-analysis practice.

## Q5. Structural repair evaluation: nested CV with 3-5 declared candidates, model averaging/stacking, effect sizes with a source-clustered bootstrap

### Takeaway
Declare 3-5 structural candidates and the full evaluation code before any fit (hash-lock the file). Evaluate the *whole selection procedure* with nested LOSO (outer 13 folds; inner LOSO on 12 sources for any selection/tuning). Report per-source paired error differences against the original model and the hardest baseline. For inference with 13 clusters, prefer an exact sign-flip permutation test on the 13 source-level differences (2^13 = 8192 flips, exact and cheap) over a percentile cluster bootstrap. Treat stacking as a secondary analysis because weights estimated from 13 folds are noisy.

### Cited Findings
- Stacking of predictive distributions (weights chosen to maximise leave-out predictive density): Yao, Vehtari, Simpson & Gelman (2018), "Using stacking to average Bayesian predictive distributions", Bayesian Analysis 13(3):917-1003 (with discussion), DOI 10.1214/17-BA1091 — [Project Euclid](https://projecteuclid.org/euclid.ba/1516093227); [arXiv 1704.02030](https://arxiv.org/abs/1704.02030v3)
- ABC-SMC also supports model selection between candidate dynamical structures — [Toni et al. 2009, PMC2658655](https://pmc.ncbi.nlm.nih.gov/articles/PMC2658655)
- The wild cluster bootstrap (Cameron, Gelbach & Miller 2008) behaved well in simulations with as few as five clusters; Webb's 6-point weights improve it for about 12 or fewer clusters — [Webb QED WP 1315](https://ageconsearch.umn.edu/record/274640/files/qed_wp_1315.pdf); [CGM NBER t0344](https://www.nber.org/papers/t0344.pdf)
- Later work warns that with very few clusters wild-cluster-bootstrap p-values can be not point-identified, and that restricted/unrestricted versions under- or over-reject when few clusters are treated — [MacKinnon & Webb, core.ac.uk](https://core.ac.uk/download/217603468.pdf); [IFS CWP 18/18](https://www.ifs.org.uk/sites/default/files/output_url_files/CWP271818.pdf)

### Inferences
**Candidate set (examples to adapt; declare before fitting).** Keep it small and mechanistic, each tied to a diagnosed failure:
- (R0) original model;
- (R1) re-estimated Ea_loss only (tests whether a single parameter repairs both failures);
- (R2) a low-temperature break: a different Arrhenius slope below a break temperature, or a chilling term that advances competence below about 3-5 C (targets the sign error at 0-2 C);
- (R3) a saturating cap on storage-accumulated ripening potential (targets the over-strong effect at ≥8 C; matches the project's earlier "cap" finding in tomato);
- (R4) R2 + R3.

Fix the number of free parameters per candidate in advance, and penalise or compare on held-out error, never in-sample.

**Nested LOSO protocol.**
- Outer loop: for each held-out source j (13 folds), run the full procedure on the other 12: fit each candidate; if selecting, choose by inner LOSO on the 12; refit the winner on all 12; predict source j.
- Outputs: the held-out error of the *procedure* (selection included) and of each fixed candidate.
- Selection frequency across the 13 outer folds: if the inner loop picks different candidates in different folds, say the winner is unstable.
- Compute cost: 13 outer × (12 inner + 1) × 5 candidates ≈ 845 fits. Feasible in a day if one fit takes under about 1 min. If too slow, drop inner selection and report fixed candidates only (no selection-bias issue then, but no "best model" claim either).

**Effect sizes.**
- Per source j: d_j = error(R0) − error(Rk), with error = mean absolute or squared error over that source's rows.
- Report: median d, mean d, win count (x of 13 sources improved), and a relative skill score (1 − MSE_k/MSE_0).
- Inference: exact sign-flip permutation test on {d_j} (all 8192 sign patterns; one- or two-sided as declared), and a cluster bootstrap (resample sources with replacement, 10 000 reps, BCa or percentile) for the CI. Note the bootstrap is anti-conservative with 13 clusters. If a regression framing is used, Webb 6-point wild cluster bootstrap.
- Multiplicity: with 4 repairs vs R0, use Holm, or name one primary comparison in the declaration.

**Averaging/stacking.** Stack R0-R4 predictive distributions with weights fitted on inner LOSO log scores (Yao et al.), evaluated in the outer loop. Compare with equal-weight averaging, which often matches stacking when the folds are few. If stacking puts most weight on a repair, that's supporting evidence. Don't headline a stacked model unless it beats the best single declared candidate in the outer loop.

**Headline-worthy result.** "A single declared mechanistic change (e.g., a low-temperature Arrhenius break) improves held-out prediction in x/13 sources (exact permutation p = …, median error reduction …), while re-tuning parameters within the original structure (R1) does not." A tuning-only control that fails while a structural change succeeds is the strongest evidence that the defect is structural. If nothing beats R0 out of sample, report that. Combined with the history-matching result, "the structure cannot reproduce the pattern, and the obvious repairs don't generalise" is still an honest, publishable negative.

**Honest reporting.** Everything here uses the same 13 sources that revealed the failure, so it's development evidence even when cross-validated, because the candidate set was inspired by those sources. Call LOSO results "held-out-source, post hoc candidate set". Only the blind-holdout sets (or new sources added later) count as test. Use "declared before any fit" / "hash-locked" wording.

**Pitfalls.** Selection bias if the winner's outer-fold error is not computed with selection inside the loop. Leakage through shared preprocessing (e.g., standardising storage-effect metrics using all 13 sources). Too many candidates for 13 folds. Unequal row counts per source (weight sources equally in the headline metric, row-weighted as secondary). Bootstrap CIs that look precise only because rows, not sources, were resampled.

### Gaps
- I didn't retrieve a source in this session for nested-CV selection bias (Varma & Simon 2006 and Cawley & Talbot 2010 are the usual citations, from memory, unverified here).
- I found no source quantifying how noisy stacking weights are with about 13 folds; the "noisy" warning is my inference.
- The sign-flip permutation test recommendation is standard randomisation-test logic; I didn't retrieve a specific citation this session.
