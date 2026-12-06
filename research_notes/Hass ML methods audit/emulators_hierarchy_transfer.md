# Emulator-based and hierarchical Bayesian calibration, and cross-species transfer of mechanistic models: audit notes for Study 3 and the Ailsa Craig tomato case

Researcher notes, 6 Dec 2026. Scope: (a) neural/GP emulators inside Bayesian calibration, including hierarchical (multi-batch / multi-lab) calibration; (b) carrying a mechanistic model structure across cultivars and species. Project facts come from local files, which I read and did not edit: `model/hass_direct_ml/README.md` (Study 3 and errata), `reports/SUMMARY.md`, `docs/ailsa_craig_STATUS.md`, `reports/Hass tomato transfer ISEF scope.md`.

**How far each source was checked.** Each source carries one of three tags:
- **[full text]**: I opened the paper's text, or parts of it.
- **[abstract]**: I opened the abstract or publisher/repository page.
- **[listing]**: I confirmed the DOI or bibliographic details from search listings or a citing paper, but did not open the source myself.

Claims tagged [listing] come from search-result snippets or citing papers. Re-check them before citing them in Connor's own work. The project's naming note still applies: the avocado model is East, Qian & Gwanpua (2018), *PBT* 136:12-22, DOI 10.1016/j.postharvbio.2017.10.002, according to the project's scope report. I did not re-verify it here.

---

## Q1. Kennedy & O'Hagan calibration, model discrepancy, emulator error, and emulator validation

### Takeaway
The established framework, Kennedy & O'Hagan (2001), treats observations as simulator output plus a model-discrepancy term plus noise. Brynjarsdóttir & O'Hagan (2014) showed two things about it: ignoring discrepancy makes parameter estimates biased and overconfident, and modelling it makes discrepancy confounded with the parameters unless its prior is informative. Emulator error is a separate source of overconfidence. It must be propagated rather than plugged in, and the emulator must be validated with uncertainty-aware diagnostics (Bastos & O'Hagan 2009), not just with RMSE.

### Cited Findings
- Kennedy & O'Hagan, "Bayesian calibration of computer models (with discussion)", *J. R. Stat. Soc. B* 63(3):425-464, 2001, DOI 10.1111/1467-9868.00294. Predictions "allow for all sources of uncertainty, including the remaining uncertainty over the fitted parameters". The worked examples were the Tomsk radiation release and a simulated nuclear-accident exercise. [listing] — [RePEc/IDEAS](https://ideas.repec.org/a/bla/jorssb/v63y2001i3p425-464.html); [author PDF](https://www.asc.ohio-state.edu/statistics/comp_exp/jour.club/kennedy01.pdf)
- Brynjarsdóttir & O'Hagan, "Learning about physical parameters: the importance of model discrepancy", *Inverse Problems* 30:114007, Nov 2014. The DOI 10.1088/0266-5611/30/11/114007 follows that journal's usual pattern but did not appear on the page I opened, so verify it. [abstract] — [O'Hagan abstract page](https://tonyohagan.co.uk/academic/abs/simmach.html). The abstract makes four points:
  - Ignoring discrepancy gives parameter estimates and predictions that are "biased and over-confident".
  - A GP discrepancy gives correct predictions within the range of the data.
  - Discrepancy is confounded with the calibration parameters. The true parameter values are recovered only with realistic, informative priors on the discrepancy.
  - The authors argue that these findings are typical of learning physical parameters with mechanistic models generally.
- Bastos & O'Hagan, "Diagnostics for Gaussian process emulators", *Technometrics* 51(4):425-438, 2009, DOI 10.1198/TECH.2009.08019. [full text] — [PDF](https://www.asc.ohio-state.edu/statistics/comp_exp//jour.club/BastosOHagan-Tnx2009.pdf); [abstract](https://tonyohagan.co.uk/academic/abs/diagtech.html)
  - Validation uses fresh simulator runs (validation inputs X*) that are not in the training set. The toy example used 20 Latin-hypercube training points and 25 independent Latin-hypercube validation points.
  - Mahalanobis distance D_MD = (y* − E[η(X*)|y])ᵀ V[η(X*)|y]⁻¹ (y* − E[η(X*)|y]). Under the GP assumptions, a scaled version follows an F distribution with m and n−q degrees of freedom. Extreme values, large or small, signal conflict between emulator and simulator. In the toy example the observed D_MD was 70.4 against an expected 25 (SD 12.4), which flagged a bad emulator.
  - Further diagnostics: individual standardized errors; pivoted-Cholesky and eigen-decomposed errors, which are uncorrelated and do not depend on data order; QQ plots; errors plotted against each input, against the index and against the predictions; a credible-interval coverage diagnostic; and a predictive-density diagnostic.
  - Failures can come from a wrong mean or covariance structure, or from a bad plug-in estimate of correlation lengths, because conditioning on point estimates understates uncertainty.
- Surrogate error and overconfidence. Roberts, Dietze & Huggins, "Propagating Surrogate Uncertainty in Bayesian Inverse Problems", arXiv:2601.03532 (Jan 2026; preprint, not peer-reviewed). [abstract] — [arXiv](https://arxiv.org/abs/2601.03532)
  - Surrogate approximation error must be propagated "to avoid overconfident conclusions".
  - They propose the expected posterior (EP), a mixture of posteriors over emulator realisations, as the baseline, justified by decision-theoretic and modular-Bayes arguments.
  - The popular "expected unnormalized posterior" heuristic can break down when surrogate uncertainty varies strongly across parameter space.
  - They give an approximate MCMC (RKpCN) for GP surrogates.
- Probabilistic emulators, meaning GPs and probabilistic neural networks such as deep ensembles, supply the predictive uncertainty that propagation needs. [listing; search snippet describing a 2026 preprint cluster, not opened] — [arXiv 2603.13646](https://arxiv.org/abs/2603.13646)
- Calibrate-emulate-sample (CES). Cleary, Garbuno-Inigo, Lan, Schneider & Stuart, *J. Comput. Phys.* 2021, arXiv:2001.03689. [listing]
  - Step 1: calibrate with ensemble Kalman sampling to locate the high-posterior region, using few model runs.
  - Step 2: train an emulator on those runs.
  - Step 3: run MCMC on the emulator.
  - It needs only a "small number of evaluations" of the forward map. The design point is to train the emulator where the posterior actually is. — [arXiv](https://arxiv.org/abs/2001.03689v1); [Caltech record](https://resolver.caltech.edu/CaltechAUTHORS:20200402-140348174)
- Wilkinson & Lanyon, "An Introduction to the Calibration of Computer Models", arXiv:2310.09214 (2023). A survey of the decisions involved in calibration and of Bayesian computation methods; a useful single tutorial reference. [abstract] — [arXiv](https://arxiv.org/abs/2310.09214)

### Inferences
- **Study 3 audit: emulator validation.** The emulator's test RMSE of 0.038 log-units on realistic curves (README, Study 3) is a point-accuracy check only. By Bastos & O'Hagan's standard, a research-grade check would also cover:
  - (i) validation points drawn from the region the sampler actually visits, not only prior draws;
  - (ii) standardized errors, which need an emulator that reports its own uncertainty;
  - (iii) errors plotted against each parameter, to find where the emulator degrades.
  The deterministic MLP gives no predictive variance, so (ii) and propagation are both impossible as built.
- **Study 3 audit: extrapolation.** Erratum 6 says the sampler allowed ±4 while the emulator was trained on ±3. This is the failure CES is designed to avoid: emulators are only trustworthy where they were trained, and that region should be chosen around the posterior. A cheap fix is to clamp the sampler's support to the training box, or to retrain on a box that covers the sampler's support.
- **Study 3: the "re-simulate with the exact ODE" step.** Scoring forecasts with the exact ODE protects the reported MAE from emulator bias. It does not fix posterior shape distortions that the emulator causes during sampling.
- **Discrepancy.** Study 3 and the tomato fits use observation noise but, as far as the files describe, no explicit discrepancy term. Per Brynjarsdóttir & O'Hagan, parameter values from such fits (for example the tomato Ea_clim, Km_clim, theta) should be read as "best-fit tuning values" rather than physical constants. Any discrepancy term would need an informative prior to stay identifiable.
- **Neural vs GP emulator.** This is a general rule of thumb, not something a single opened source tested head-to-head. GPs suit small run budgets (tens to a few thousand runs) and low input dimension, and give calibrated uncertainty for free. Neural emulators suit large run banks: the project has a 120,000-simulation bank from Study 2, multi-output curves and fast batched evaluation. The cost is that uncertainty must be added, for example with deep ensembles. With the existing simulation bank, a neural emulator was a reasonable choice. The gap is that it lacks uncertainty.

### Gaps
- I found no opened source that benchmarks neural against GP emulators inside hierarchical calibration specifically.
- I did not open the full text of Kennedy & O'Hagan (2001), so the definition of the "modular" approach and its discussion of identifiability are uncited here.
- The Brynjarsdóttir & O'Hagan DOI was not shown on the page I opened.

---

## Q2. Hierarchical Bayesian calibration across batches, studies and labs: pooling, parameterization, samplers, diagnostics and held-out groups

### Takeaway
Partial pooling is established practice for multi-group mechanistic calibration. In a crop-model example, fully pooled models gave overconfident parameters. The established toolchain has four parts:
- HMC/NUTS with a non-centred parameterization when groups are data-poor;
- rank-normalized R-hat and ESS (Vehtari et al. 2021), plus divergence checks;
- weakly informative half-t or half-normal priors on group-level SDs when there are few groups;
- exact leave-one-group-out refits, not PSIS-LOO, for "new group" prediction.

Study 3 departs from most of these, so its "not met" verdict tests a weak implementation of hierarchical Bayes, not hierarchical Bayes itself.

### Cited Findings
- Viswanathan, Scheidegger, Streck, Gayler & Weber, "Bayesian multi-level calibration of a process-based maize phenology model", *Ecological Modelling* 474:110154, 2022, DOI 10.1016/j.ecolmodel.2022.110154. [abstract] — [IDEAS/RePEc](https://ideas.repec.org/a/eee/ecomod/v474y2022ics0304380022002551.html)
  - Setup: the SPASS model, with cultivars nested in ripening groups plus eco-region, year and weather effects, on German maize data from 2009-2017.
  - The pooled model (BM-0, "the commonly used approach") gave "over-confident process model parameter estimates" and poorer calibration.
  - Mean residual SD fell from 5.5 BBCH (pooled) to 4.3 (full hierarchy). The largest gain came from adding the cultivar-in-ripening-group hierarchy.
  - Omitting weather effects caused "parameter compensation".
  - The abstract page describes no held-out prediction test: the comparison is in-sample.
- Habermann, Schmitt, Kühmichel, Bulling, Radev & Bürkner, "Amortized Bayesian Multilevel Models", *Bayesian Analysis* 2025, DOI 10.1214/25-BA1570; arXiv:2408.13230. [abstract] — [arXiv](https://arxiv.org/abs/2408.13230)
  - Neural architectures that exploit the multilevel factorization, so they train efficiently and give near-instant posteriors on unseen datasets.
  - Compared against Stan "where possible"; open-source code.
  - Motivation: MCMC on moderate multilevel models can take days to weeks.
- Betancourt & Girolami, "Hamiltonian Monte Carlo for Hierarchical Models", arXiv:1312.0906 (2013; later a book chapter, 2015). Hierarchical models "introduce distinctive pathologies that quickly limit the efficiency of most common methods of inference", and HMC can overcome them. [abstract] — [arXiv](https://arxiv.org/abs/1312.0906)
  - The paper's centred vs non-centred experiments, as summarised in search snippets: non-centred wins when groups are data-poor and prior-dominated; centred wins when the likelihood dominates. [listing for these details] — [arXiv PDF](https://arxiv.org/pdf/1312.0906)
- Betancourt, "Diagnosing Biased Inference with Divergences" (Stan case study, Jan 2017). [full text, first part] — [Stan](https://mc-stan.org/learn-stan/case-studies/divergences_and_bias.html)
  - In the centred eight-schools model, divergences flag high-curvature regions (the funnel) that the sampler cannot explore. This causes biased inference.
  - A short chain showed split R-hat of about 1.00-1.02, reasonable ESS and clean trace plots despite the bias. Bias "may not be obvious from the Markov chain alone".
  - The non-centred reparameterization is presented as the remedy.
- Vehtari, Gelman, Simpson, Carpenter & Bürkner, "Rank-normalization, folding, and localization: An improved R̂ for assessing convergence of MCMC", *Bayesian Analysis* 2021, DOI 10.1214/20-BA1221; arXiv:1903.08008. [abstract] — [arXiv](https://arxiv.org/abs/1903.08008)
  - The classic R-hat misses failures with heavy tails or unequal chain variances.
  - The paper proposes a rank-normalized, folded R-hat, bulk and tail ESS, Monte Carlo SEs for quantiles, and rank plots instead of trace plots.
  - The specific cutoffs (R-hat < 1.01; ESS > 400 with 4 chains) are widely attributed to this paper, but they were not visible on the abstract page I opened. Verify them in the full text before citing.
- Gelman, "Prior distributions for variance parameters in hierarchical models", *Bayesian Analysis* 1(3), 2006, DOI 10.1214/06-BA117A. Recommends half-t priors, especially half-Cauchy, on group-level SDs instead of inverse-gamma. [listing] — [DOI](https://doi.org/10.1214%2f06-BA117A); [Project Euclid](https://projecteuclid.org/euclid.ba/1354024466)
  - Polson & Scott (arXiv:1104.4937) support the half-Cauchy as a default for top-level scales. [listing] — [arXiv](https://arxiv.org/pdf/1104.4937)
  - The fact that this matters most with few groups is standard knowledge; I did not verify it in the opened text.
- Riha, Jedhoff, Bürkner & Vehtari, "Approximating Bayesian leave-one-group-out cross-validation", arXiv:2609.05713 (Sep 2026, rev. Dec 2026; preprint). [abstract] — [arXiv](https://arxiv.org/abs/2609.05713)
  - Common importance-sampling approximations to LOGO-CV can fail because the held-out group's own parameters must be integrated out.
  - The paper compares 11 strategies (5 new): PSIS or adaptive IS combined with Laplace, adaptive Gauss-Hermite quadrature or bridge sampling.
  - Marginalising the group-specific parameters "substantially improves" reliability.
- Vehtari's "Cross-validation for hierarchical models" (rats case study). Its text did not load for me. Search snippets say PSIS-LOO gave many Pareto-k warnings in a hierarchical model with 5 observations per group, and that grouped K-fold with K equal to the number of groups (exact LOGO) is the fallback. [listing] — [Aalto](https://users.aalto.fi/~ave/casestudies/rats/rats.html)
- A 2026 survey of HMC for hierarchical inference notes that standard ESS estimators assume reversibility, which generalized or modified HMC samplers lack. [abstract] — [arXiv:2611.15634](https://arxiv.org/abs/2611.15634)
- Hierarchical calibration of a process-based vegetation model across sites. Sites are treated as draws around a global mean, which "allows constraining parameters at one site based on observations at another". [listing; bioRxiv 10.1101/2021.04.28.441243 returned 403] — [bioRxiv](https://www.biorxiv.org/content/10.1101/2021.04.28.441243.full.pdf)

### Inferences
- **Study 3 audit: sampler.** Metropolis-within-Gibbs failed to converge, with R-hat 1.11-1.35 on the hyperparameters only, in every fold. That is the textbook signature of the hierarchical funnel: barrel-level parameters and the population SD are strongly coupled, and component-wise updates move slowly along the coupling. With only 9 training barrels and a few readings each, groups are likely prior-dominated, which is the regime where non-centring helps.
  - Standard fix: NUTS (NumPyro or Stan) on θ_b = μ + τ·z_b with z_b ~ N(0,1) and half-normal or half-t priors on τ, then check divergences, rank-normalized R-hat and bulk/tail ESS.
  - Even R-hat near 1.0 would not prove correctness. Divergence checks are needed too (Betancourt 2017).
- **Study 3 audit: how to read "not met".** When between-barrel variation is small, partial pooling converges to complete pooling (τ → 0). A hierarchical population forecast should then roughly tie the shared refit on point MAE, which is what happened (0.138 vs 0.132).
  - The hierarchical model's real advantage, honest predictive spread for a new barrel (it includes τ uncertainty), is not rewarded by point MAE.
  - A research-grade LOGO comparison would add a proper scoring rule, such as log predictive density or CRPS, and interval coverage on the held-out barrel. Those would need adding as a new, separately labelled analysis; the original criterion stays as preregistered.
  - The posterior of τ itself is the scientific answer: is there detectable barrel-to-barrel variation?
- **Study 3 audit: the 2-reading update.** The importance sample with ESS 1.4 is degenerate. The Pareto-k literature says such estimates should not be reported as reliable. Exact refitting (MCMC conditioned on the 2 readings) is the fix.
- **Study 3 audit: double-dipping.** Erratum 5 notes that the prior is centred on published values fitted to the same barrels. In a LOGO design, the held-out barrel's data influenced the prior mean. A clean version would centre priors on values that do not use the held-out barrel, or on a literature range.
- **Tomato LOLO.** Leave-one-lab-out with refitting is the exact LOGO estimand and is the correct design. Do not replace it with PSIS-LOO. With 4-5 labs, the lab-level SD is weakly identified. Its prior (half-normal or half-t) should be stated and given a sensitivity analysis.

### Gaps
- No opened source gives a minimum number of groups for estimating a between-group SD. I found no reliable numeric rule.
- I did not open the centred vs non-centred experiments in the full text of Betancourt & Girolami.
- I did not open the full text of Habermann et al., so its limitations (for example misspecification and small group counts) are uncharacterised here.

---

## Q3. Transferring mechanistic crop and fruit model structure across cultivars and species

### Takeaway
Reusing a postharvest kinetic model structure with refitted parameters is established. Examples:
- the apple firmness model was modified for kiwifruit;
- tomato colour kinetics were fitted across three cultivars with biological age as the random batch variable;
- kiwifruit kinetic parameters appeared generic across 14 grower lines.

The common pattern is to split parameters into generic kinetic ones (rate constants, activation energies) and batch- or cultivar-specific ones (initial state or "biological age", maturity at harvest). Success is judged on independent batches or seasons. Moving fitted parameter values across species, as opposed to the structure, has no precedent I could find.

### Cited Findings
- Guo, Chauhan, Verschoor & Margert, *Journal of Stored Products Research* 2024, DOI 10.1016/j.jspr.2024.102450 (a citing paper). [full text] — [WUR edepot](https://edepot.wur.nl/676988). It states the following:
  - Gwanpua et al. (2013), *PBT* 85:18-29, DOI 10.1016/j.postharvbio.2013.04.015, "developed a kinetic model that specifies the firmness decay of three apple cultivars as a function of time, temperature, CA conditions and endogenous ethylene concentration".
  - Hertog, Jeffery, Gwanpua, Lallu & East (2016), *PBT* 121:143-150, DOI 10.1016/j.postharvbio.2016.08.002, "further modified the model to predict the firmness of kiwifruit with exogeneous ethylene levels".
  - Caution: my own search could not find Gwanpua 2013 in *PBT* vol. 85 and surfaced a 2012 vol. 67 'Braeburn' paper instead. The 2013 DOI comes only from Guo et al.'s reference list. [listing]
- Hertog et al. 2016 (kiwifruit). These details come from a repository snippet; the page itself returned 403, so treat them as unconfirmed. [listing] — [researchportal.be](https://researchportal.be/nl/node/4977952)
  - Data: early-harvested 'Hayward' fruit from 14 grower lines over 2 seasons, at 0-10 °C and 0-200 ethylene levels (units as given in the snippet).
  - The model explained about 97% of variation, and the kinetic parameters appeared generic across lines.
  - Validation used 70 independent main-harvest batches at 0 °C, plus literature shipping data under changing temperature and ethylene.
- Hertog, Lammertyn, Desmet, Scheerlinck & Nicolaï, "The impact of biological variation on postharvest behaviour of tomato fruit", *PBT* 34:271-284, 2004, DOI 10.1016/j.postharvbio.2004.05.014. [listing; abstract via snippets]
  - Colour kinetics in time and temperature, combined with biological age as a random variable.
  - Data: three cultivars ('Quest', 'Style', 'Tradiro') at 12, 15 and 18 °C.
  - Independent validation on 'Tradiro' at 18 °C predicted how the batch's colour distribution spreads, from the at-harvest distribution alone (R² = 0.96).
  - The abstract's wording on which parameters were shared across cultivars was not visible to me. — [KU Leuven Lirias](https://lirias.kuleuven.be/1090377)
- Tijskens and colleagues' batch keeping-quality framework, as described in snippets. A batch model has a kinetic part (precursor behaviour per individual) and a generic stochastic part (precursor variation across the batch). The colour precursor at maximal maturity "could be estimated in common for batches of the same cultivar" and was defined as cultivar keeping quality. [listing] — [WUR edepot (Tijskens thesis)](https://edepot.wur.nl/198431); [FAO AGRIS, cucumber](https://agris.fao.org/search/en/records/65dfc77d63b8185d9caedb27)
- Viswanathan et al. 2022 (Q2): a cultivar-in-ripening-group hierarchy beat pooled calibration, and pooling made parameter estimates overconfident. [abstract] — [IDEAS](https://ideas.repec.org/a/eee/ecomod/v474y2022ics0304380022002551.html)
- Crop models split parameters into "conservative" ones (fixed per species) and cultivar-specific ones. Findings from search snippets, not opened:
  - AquaCrop for vegetables: cultivar-specific calibration was needed for cauliflower but not for spinach (Frontiers in Plant Science 2023, DOI 10.3389/fpls.2023.1094677).
  - WOFOST potato: 12 of 19 adjusted parameters were not cultivar-specific; the cultivar-specific ones were mainly linked to earliness.
  - CROPGRO-Tomato is adapted to a cultivar by editing its genotype file, and updating cardinal temperatures cut the fruit-number error by 71%.
  - I found no study that moves TOMGRO parameters directly between cultivars.
  - [listing] — [Frontiers](https://www.frontiersin.org/articles/10.3389/fpls.2023.1094677/full)
- In ecology, hierarchical structures that nest species within plant functional types (for example FvCB photosynthesis across 25 grassland species) are the closest analogue to "species-level partial pooling". I found no paper that uses a related species' fitted process parameters as an informative prior for a new species. [listing; search summary only]

### Inferences
- **How transfer success is judged in this literature:**
  - (i) independent batches, lines or seasons, not the calibration set (Hertog 2016: 70 batches; Hertog 2004: an independent experiment);
  - (ii) the share of variance explained within and across batches;
  - (iii) whether kinetic parameters can be shared across groups (the "generic" claim), with only initial-state or biological-age parameters group-specific.
  The tomato LOLO design matches (i). The project could add (iii) explicitly: test whether a model sharing all kinetic parameters across labs, with only lab-specific starting ripeness, matches a model with free lab kinetics.
- **How the tomato threshold finding fits.** The pooled mature-green starting ripeness of 0.1375 sat below the take-off threshold f*(20 °C) = 0.1396 (scope report). This is exactly the "biological age / initial state is batch-specific" issue the Tijskens and Hertog work builds in as a random variable. A defensible framing: transfer the kinetic structure and the generic kinetic parameters; treat initial state as a batch random effect, parameterised as distance to the temperature-dependent threshold.
- **What would be new.** Structure transfer from avocado to tomato with refitting has established analogues (apple → kiwifruit). The novel element, which also carries the most risk, is the claim that fitted values (for example Ea) carry over. That needs its own test, such as fixing Ea from Hass and checking tomato prediction at a held-out temperature.

### Gaps
- I could not open the full texts of Hertog 2016 or Hertog 2004, so exactly which parameters were cultivar- or line-specific is unverified.
- Gwanpua 2013's bibliographic record is inconsistent between my search and the citing paper.
- I found no source that quantitatively transfers fitted ripening-ODE parameters between species.

---

## Q4. Temperature dependence (Arrhenius / Q10) transfer and identifiability of activation energies

### Takeaway
Ea and the pre-exponential factor are strongly correlated, and two-step linear Arrhenius fitting is the least accurate method. The standard remedy is a single-step nonlinear fit, reparameterized around a reference temperature near the centre of the data. Over a narrow temperature range, only the rate at the reference temperature is well identified. This explains the tomato Ea_clim result, and it is the reason to import Ea from a wider-range study, such as Hass at 5-20 °C, as an informative prior.

### Cited Findings
- Cohen & Saguy, "Statistical evaluation of Arrhenius model and its applicability in prediction of food quality losses", *J. Food Process. Preserv.* 9(4):273-290, 1985, DOI 10.1111/j.1745-4549.1985.tb00726.x. [abstract] — [HUJI CRIS](https://cris.huji.ac.il/en/publications/statistical-evaluation-of-arrhenius-model-and-its-applicability-i/)
  - Compared linear least squares, nonlinear least squares and weighted nonlinear least squares.
  - The "traditional two-step linear method" was least accurate, and its Ea and pre-exponential factor had the "largest confidence interval".
  - The pre-exponential factor had "a profound effect" on the precision of predicted shelf life.
- Schwaab & Pinto (2007, *Chem. Eng. Sci.* 62) and Schwaab, Lemos & Pinto (2008, *Chem. Eng. Sci.* 63:2895-2906). [listing; Part 2 PDF seen only in search] — [fing.edu.uy copy of Part 2](https://eva.fing.edu.uy/mod/resource/view.php?id=189762)
  - An optimum reference temperature in k = k_ref·exp[B(1 − T_ref/T)] can eliminate the correlation between parameters for a single rate constant.
  - With several rate constants, no single T_ref removes all correlations, and correlation-matrix norms guide the choice.
- Project fact: the tomato free fit gave Ea_clim = 36,900 J/mol with CI 1,800-100,000, which the project rates not identifiable from 20-25 °C data (scope report, Stage 3 audit row).
- Project fact: Xavier harvest 58-63 kJ/mol vs about 67 implied by the East et al. firmness timing, from effectively 2 harvests (SUMMARY item 4).

### Inferences
- **Why Ea is not identifiable here.** With data only at 20 and 25 °C, 1/T spans about 0.0033-0.00341 K⁻¹. The likelihood is nearly flat along the Ea-k_ref ridge unless the model is reparameterized at T_ref ≈ 22.5 °C. Even then, only k_ref is constrained. This follows directly from the Arrhenius form and agrees with Cohen & Saguy and with Schwaab & Pinto.
- **Recommended practice for the project:**
  - (i) fit tomato with T_ref inside the data range;
  - (ii) give Ea an informative prior transferred from Hass or literature, rather than estimating it freely;
  - (iii) report the prior-to-posterior contraction for Ea, which shows whether the tomato data told us anything at all.
- **Hierarchical Ea across harvests or cultivars.** With 2 harvests, a between-harvest SD for Ea cannot be estimated. That matches the project's own "too weak to conclude" verdict.
- **Design lever.** Identifying Ea needs a wider temperature spread: at least 3 temperatures well apart, or a dynamic-temperature experiment. This is a target for Bayesian experimental design (Q6).

### Gaps
- I found no opened source giving a quantitative rule for the number or spread of temperatures needed for a target precision on Ea.
- I did not open the Schwaab & Pinto Part 1 paper itself.

---

## Q5. Pitfalls: overconfident posteriors, pooling labs with different protocols, few groups, double-dipping

### Takeaway
The four pitfalls flagged in the brief are each documented in the literature above, and each has a counterpart in the project's errata:
- emulator error not propagated (Roberts et al. 2026);
- discrepancy ignored or confounded (Brynjarsdóttir & O'Hagan 2014);
- funnel or convergence bias hidden by summary diagnostics (Betancourt 2017; Vehtari et al. 2021);
- over-pooling, which gives overconfident parameters (Viswanathan et al. 2022).

### Cited Findings
- Plug-in emulators give overconfident posteriors; uncertainty must be propagated. [abstract] — [Roberts et al. arXiv:2601.03532](https://arxiv.org/abs/2601.03532)
- Ignoring discrepancy gives "biased and over-confident" parameters. Modelling it causes confounding unless the priors are informative. [abstract] — [Brynjarsdóttir & O'Hagan](https://tonyohagan.co.uk/academic/abs/simmach.html)
- Fully pooled calibration gives "over-confident process model parameter estimates", and omitted grouping or weather structure causes "parameter compensation". [abstract] — [Viswanathan et al. 2022](https://ideas.repec.org/a/eee/ecomod/v474y2022ics0304380022002551.html)
- Funnel bias can coexist with R-hat of about 1.00-1.02 and clean traces; divergences are the warning. [full text, part] — [Betancourt 2017](https://mc-stan.org/learn-stan/case-studies/divergences_and_bias.html)
- Classic R-hat misses heavy-tail and unequal-variance failures. [abstract] — [Vehtari et al. 2021](https://arxiv.org/abs/1903.08008)
- Importance-sampling LOGO approximations fail unless group parameters are marginalised. [abstract] — [Riha et al. 2026](https://arxiv.org/abs/2609.05713)
- Conditioning on point estimates of emulator hyperparameters understates uncertainty. [full text] — [Bastos & O'Hagan 2009](https://www.asc.ohio-state.edu/statistics/comp_exp//jour.club/BastosOHagan-Tnx2009.pdf)

### Inferences
- **Labs with different protocols.** Labs differ in headspace vs flow-through measurement, temperature, units and harvest-stage definitions. For example, the scope report notes that CHY24-30H starts at breaker but is labelled mature green. A hierarchical lab effect then absorbs both biology and protocol.
  - Protocol differences are better modelled as lab-specific observation offsets or scale factors, plus lab-specific noise SDs, kept separate from the kinetic parameters. A lab-level discrepancy term is the principled version (Kennedy & O'Hagan), and it needs informative priors (Brynjarsdóttir & O'Hagan).
  - The project's protocol screen (rule X4) is the right first line of defence.
- **Few groups.** Hass has 10 barrels, tomato 4-5 labs and Ea 2 harvests. Group-level SDs will be prior-sensitive. Report results under at least two τ priors.
- **Double-dipping cases in the project:**
  - (a) priors centred on values fitted to the same barrels (erratum 5);
  - (b) dev-set methods chosen after seeing results, which STATUS correctly labels exploratory;
  - (c) the AGENTS rule against refitting on synthetic trajectories as if they were independent data.
  The project already handles (b) and (c). Item (a) is fixable with fold-specific priors.
- **Synthetic recovery bias.** Tomato recovery was biased upward in 11 of 12 replicates (STATUS). Combined with weak identifiability of Km_clim and theta, this is consistent with a likelihood ridge plus bounds or priors pulling estimates. Report recovery against the identifiable combinations (for example the rate at T_ref), not the individual parameters.

### Gaps
- I found no opened study that quantifies how much lab protocol heterogeneity biases pooled postharvest kinetic parameters.

---

## Q6. Future-work directions named in this literature, with CPU-laptop feasibility (about 1-2 GB RAM, no GPU)

### Takeaway
The most valuable cheap upgrades are:
- (1) a non-centred NUTS re-run of Study 3;
- (2) an emulator with uncertainty (a deep ensemble) whose variance is propagated;
- (3) Bastos-style emulator diagnostics in the posterior region;
- (4) proper-score LOGO evaluation.

Amortized hierarchical inference (Habermann et al. 2025), Bayesian experimental design (Rainforth et al. 2024), multi-fidelity emulation (Kennedy & O'Hagan 2000) and calibrate-emulate-sample (Cleary et al. 2021) are the literature-named next steps. Habermann et al. and Rainforth et al. are recent methods; Kennedy & O'Hagan (2000) is established.

### Cited Findings
- Amortized Bayesian multilevel models (neural posterior estimation that exploits the hierarchical factorization), compared with Stan, with open-source code (the BayesFlow ecosystem, judging by the authors). [abstract] — [Habermann et al. 2025, DOI 10.1214/25-BA1570](https://arxiv.org/abs/2408.13230)
  - A related 2025 follow-up, "Compositional amortized inference for large-scale hierarchical Bayesian models" (arXiv:2505.14429), appeared in search results. [listing] — [arXiv](https://arxiv.org/pdf/2505.14429)
- Rainforth, Foster, Ivanova & Bickford Smith, "Modern Bayesian Experimental Design", *Statistical Science* 39(1):100-114, 2024, DOI 10.1214/23-STS915; arXiv:2302.14545. A review of how recent computational advances make expected-information-gain design practical, including adaptive design and links to active learning. [listing] — [arXiv](https://arxiv.org/abs/2302.14545v1); [Project Euclid](https://projecteuclid.org/journals/statistical-science/volume-39/issue-1/Modern-Bayesian-Experimental-Design/10.1214/23-STS915.full)
- Kennedy & O'Hagan, "Predicting the output from a complex computer code when fast approximations are available", *Biometrika* 87(1):1-13, 2000, DOI 10.1093/biomet/87.1.1. Autoregressive multi-level (multi-fidelity) GP combining many cheap runs with few expensive ones; implemented in the R package `approximator`. [listing] — [O'Hagan tech-report page](https://tonyohagan.co.uk/academic/abs/techrep9.html); [CRAN](https://search.r-project.org/CRAN/refmans/approximator/html/approximator.package.html)
- Calibrate-emulate-sample: ensemble Kalman calibration, then an emulator trained on those runs, then MCMC on the emulator. [listing] — [Cleary et al. arXiv:2001.03689](https://arxiv.org/abs/2001.03689v1)
- Expected-posterior propagation of surrogate uncertainty (the EP mixture). [abstract] — [Roberts et al. 2026](https://arxiv.org/abs/2601.03532)
- Marginalised LOGO-CV approximations (Laplace or quadrature over the held-out group's parameters). [abstract] — [Riha et al. 2026](https://arxiv.org/abs/2609.05713)

### Inferences: concrete, laptop-feasible plan
Ordered by value per effort. All of these would be new, separately preregistered analyses; none rescores Study 3's frozen criterion.
1. **Study 3b: non-centred NUTS.** Port the trained MLP's weights to JAX: a small MLP is a few lines of `jax.numpy`. Then fit θ_b = μ + τ⊙z_b in NumPyro NUTS: 4 chains, half-normal(0, 1) or half-t priors on τ in standardized parameter units, support clamped to the emulator's ±3 training box.
   - Report divergences, rank-normalized R-hat and bulk/tail ESS.
   - RAM is well under 1 GB with 10 groups and 4 parameters.
   - Alternative without JAX: a hand-written non-centred random-walk or MALA in PyTorch, using autograd through the MLP. NUTS is preferred.
2. **Emulator with uncertainty.** Train 5 MLPs with different seeds or bootstraps (a deep ensemble) on the existing simulation bank.
   - Use the ensemble variance as extra noise in the likelihood (σ²_obs + σ²_emu(θ)), or approximate the expected posterior by running the sampler once per member and mixing the draws.
   - Compare posterior widths with and without propagation; this shows directly whether emulator error mattered.
3. **Bastos-style validation of the emulator.** Draw 200-500 fresh ODE runs from the posterior (not the prior), and compute:
   - standardized errors (using the ensemble SD);
   - QQ plots;
   - errors against each parameter;
   - the coverage of nominal 90% emulator intervals.
4. **LOGO with proper scores.** For each held-out barrel or lab, report log predictive density and CRPS of the population-forecast distribution, plus 50% and 90% interval coverage, alongside MAE. Exact refits per fold are already the design, so keep them.
5. **Tomato hierarchical Bayes, the open item in STATUS.**
   - Shared kinetic parameters, with Ea given an informative Hass or literature prior and T_ref set to the data centre.
   - Lab-level random effects only on starting ripeness, parameterised as distance to the threshold f*(T), plus lab-specific noise SDs.
   - A prior sensitivity check on τ.
   - Stan or NumPyro with the ODE solved directly (diffrax, or Stan's `ode_rk45`) is probably feasible on a CPU for 9-10 series; an emulator may not be needed.
6. **Bayesian experimental design for the confirmatory harvest.** Use Laplace or NPE-based expected information gain on Ea and k_ref to choose which storage temperatures and sampling days a future Hass or tomato experiment, or a data request to authors, should cover. A CPU-cheap way to justify the "two or more temperatures" plan in SUMMARY.
7. **Amortized hierarchical NPE**, an extension of Study 2b following Habermann et al. Train a network that takes a set of barrels and returns population and barrel posteriors.
   - Feasible on a CPU with small networks and the existing 120k simulation bank. Validate with simulation-based calibration, then compare against the Study 3b NUTS results.
   - This is a recent single-group proposal, not established practice.
8. **Multi-fidelity or CES ideas.** Probably low priority: the ODE is already cheap. The key lesson from CES, train the emulator where the posterior lives, applies directly to erratum 6.

### Gaps
- I did not verify CPU runtimes for NumPyro NUTS through an MLP emulator, or for Habermann-style networks, at this problem size. These are estimates.
- No opened source names "meta-learning across species" or "digital twins" for postharvest mechanistic models specifically. I found no reliable source and did not pursue the question further within the tool budget.
