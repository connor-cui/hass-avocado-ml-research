# Sub-question 4: established methods (used / home-made / missing) and future-work coverage for the Hass direct-ML project

Compiled 7 Dec 2026 for pass 3 (research-grade review). AI-written (Claude). Builds on, and does not restate, `reports/Hass ML methods audit.md` (pass 1, 24 actions) and `reports/Hass ML new method combinations.md` (pass 2, 20 candidates). Earlier proposals appear here only when their status changed or when they are the evidence for a table row.

**How the project side was checked.** No project code was run. Evidence comes from:
- `grep` over the import lines of every `model/hass_direct_ml/*.py`;
- reading the relevant function definitions;
- `model/hass_direct_ml/README.md` and `docs/hass_direct_ml_STATUS.md`.

The imports across all 27 scripts are only `numpy`, `scipy` (`solve_ivp`, `least_squares`, `optimize`, `stats`, `special`), `torch`, `pandas`, the standard library and project modules. A grep for `arviz|sbi|bayesflow|numpyro|pymc|cmdstan|pystan|emcee|blackjax|pysindy|scoringrules|mapie|crepes|torchdiffeq|diffrax|pyro` matched only a *comment* in `study2c_recheck.py` (line 93: "same steps as arviz.psislw"). **So every inference, diagnostic and scoring routine in the Hass direct-ML folder is home-made.** `sklearn` is not imported either.

**Verification levels for literature:**
- **full text**: the body was read in this pass;
- **full text (partial)**: only part of the body was read;
- **abstract**: the abstract or repository record was read;
- **docs**: library documentation;
- **search-level**: search snippets only;
- **via pass 1/2**: opened in an earlier pass, at the level recorded there; not reopened now.

---

## Q1. Simulation-based inference: which established tools and checks were used, replaced with home-made code, or skipped, and what future work do the key SBI papers name?

### Takeaway

The project uses the right SBI *concepts*: amortised NPE, an MDN density estimator, SBC ranks and coverage, C2ST against exact MCMC, PSIS reweighting and OOD scores. But it implements every one of them in its own PyTorch/NumPy code rather than with the `sbi` toolkit, which ships tested versions of all of them. Several standard practices are still missing:
- ensembles or conservative NPE;
- sequential or truncated NPE;
- TARP or ECDF-band SBC;
- a data-dependent SBC test quantity;
- contraction / information gain;
- an ABC baseline;
- the unconditional-density and MMD misspecification tests;
- any misspecification-*robust* inference (RNPE, robust NPE, error-model expansion).

Two failures in the home-made code (a C2ST that leaked duplicate rows, and a NaN residual SD read as "no misfit") show the concrete cost of not using tested library code.

### Cited Findings

**The `sbi` toolkit and what it provides**
- `sbi` is a PyTorch package implementing NPE, NLE and NRE in amortised or sequential mode. Its density estimators are flows (nflows/Zuko), diffusion, flow matching, mixture density networks and ensembles of any of these. Its diagnostics include SBC, expected coverage, local C2ST and TARP, plus ArviZ wrappers and MCMC wrappers for Pyro and PyMC. Importance sampling "can correct posterior inaccuracies when the likelihood is available". No limitations section; the paper does not mention robust inference under misspecification or hierarchical models — [Boelts et al. "sbi reloaded", arXiv:2411.17337v2; full text (HTML, via fetch summary)](https://arxiv.org/html/2411.17337v2)
- The same paper is published as JOSS 10(108):7754, doi:10.21105/joss.07754 (8 Apr 2025). Zenodo shows releases v0.25.0 (Sep 2025) and v0.26.1 (Apr 2026) — [JOSS record; search-level](https://joss.theoj.org/papers/10.21105/joss.07754); [Zenodo v0.26.1; search-level](https://zenodo.org/records/19481843)
- Version conflict to resolve before citing: pass 2 recorded `sbi` 0.28.0 on PyPI (6 Dec 2026), "a pure-Python wheel needing torch ≥ 2.5", shipping SBC, coverage, TARP, L-C2ST, both misspecification tests and ABC baselines — [sbi PyPI JSON; docs, via pass 2](https://pypi.org/pypi/sbi/json). The Zenodo listing found in this pass stops at v0.26.1 (Apr 2026). Pin the exact installed version in any manuscript.
- The `sbi` misspecification guide provides `calc_misspecification_logprob()` (unconditional density) and an MMD test in embedding space — [sbi docs; docs, via pass 2](https://sbi.readthedocs.io/en/latest/how_to_guide/18_model_misspecification.html)

**Hermans et al. 2022 (TMLR) on overconfidence** — [arXiv:2110.06581; full text (PDF extracted)](https://arxiv.org/abs/2110.06581)
- Published in TMLR (11/2022). All benchmarked algorithms (S)NPE, (S)NRE, SNL and ABC "can yield overconfident posterior approximations".
- Coverage alone is insufficient: "Consider an estimator whose posteriors are identical to the prior … the expected coverage probability is equal to the credibility level". Coverage should be complemented by expected information gain or C2ST.
- Expected coverage "does not provide any guarantee on the quality of a single posterior approximation"; local coverage tests are needed for that.
- Ensembling "constitutes an immediately applicable and easy way to mitigate the overconfidence issue".
- Amortised methods "should be considered for sensitive applications requiring detailed statistical validation".
- **Named research directions (Sec. 4):**
  1. new objective functions that force estimators to be conservative;
  2. model averaging and ensembles, with "a deeper understanding … first required";
  3. post-training calibration, e.g. replacing level-α regions by the level with the desired empirical coverage.
- They also state that misspecification (the simulation–reality gap) is "orthogonal to our work" but "should also be taken into account".

**sbibm benchmark (Lueckmann et al. 2021)** — [arXiv:2101.04653; full text (first ~100k of 188k characters)](https://ar5iv.labs.arxiv.org/html/2101.04653)
- "The choice of performance metric is critical"; C2ST is preferred.
- Median-distance checks "can be 'gamed' by a good point estimate".
- Metrics are problematic "when averaged over too few observations (e.g., 10…)".
- Report performance across simulation budgets.
- Do not tune hyperparameters on the benchmark itself.
- **Named limitations and future work:**
  - the tasks do not cover all challenges;
  - "room for development of more powerful algorithms";
  - sequential methods show "diminishing returns as the simulation budget grows";
  - "Benchmarking is an important tool, but not an end in itself".

**SBC (Talts et al. 2018)** — [arXiv:1804.06788; abstract](https://arxiv.org/abs/1804.06788)
- A "general procedure for validating inferences from Bayesian algorithms capable of generating posterior samples".
- The extensions are already cited in pass 1 and their status is unchanged: Modrák et al.'s data-dependent test quantities ([arXiv:2211.02383; abstract, via pass 1](https://arxiv.org/abs/2211.02383)) and ECDF bands ([Säilynoja et al., arXiv:2103.10522; abstract, via pass 1](https://arxiv.org/abs/2103.10522)).

**RNPE (Ward, Cannon, Beaumont, Fasiolo & Schmon 2022)** — [arXiv:2210.06564; full text (HTML)](https://arxiv.org/html/2210.06564)
- **Stated limitations and future work:**
  - "rnpe is more computationally costly than npe, requiring an additional mcmc step";
  - "we only evaluated performance of a single choice of error model on a limited number of tasks";
  - "It would be beneficial in the future to have a larger set of realistic misspecified tasks";
  - "in future work it would be interesting to consider other sbi algorithms";
  - "In practice, the true error model is unknown";
  - learned embeddings "may not be robust to misspecification".
- The venue was not confirmed from the page read (NeurIPS 2022 is commonly cited; unverified here).

**Other misspecification literature**
- Kelly, Warne, Frazier, Nott, Gutmann & Drovandi 2025 review SBI under misspecification. They group remedies into three families: robust summary statistics, generalised Bayesian inference, and error modelling with adjustment parameters — [arXiv:2503.12315; abstract](https://arxiv.org/abs/2503.12315)
- RoPE (Wehenkel et al. 2024/25) "requires a small real-world calibration set of ground-truth parameter measurements". It has no peer-reviewed venue listed — [arXiv:2405.08719; abstract](https://arxiv.org/abs/2405.08719). Pass 1 already ruled it unusable here; that is unchanged.
- Huang et al. 2023's robust-statistics regulariser is unchanged since pass 1 ([arXiv:2305.15871; abstract, via pass 1](https://arxiv.org/abs/2305.15871)).

**SBI practical guide and earlier future-work statements** (unchanged since pass 2)
- Deistler et al. 2025: global diagnostics give only necessary conditions; the unconditional-density check "may miss higher-order discrepancies"; robustness to misspecification is an open topic; methods have limited flexibility with missing or function-valued data — [arXiv:2508.12939; full text partial, via pass 2](https://arxiv.org/abs/2508.12939)
- Cranmer, Brehmer & Louppe 2020: no diagnostic addresses a misspecified simulator, and the usual remedy is nuisance-parameter expansion; the active-learning versus amortisation trade-off is open — [arXiv:1911.01429; full text, via pass 2](https://arxiv.org/abs/1911.01429)

**Project evidence: what the code actually does**
- **NPE, all home-made torch modules:**
  - `study2_npe.py` (`class NPE`, Gaussian);
  - `study2b_mdn.py` (`class MDN`, 8 full-covariance Gaussians in atanh space);
  - `study2c_train.py` (`class MDN2c`, design-conditioned).
- **SBC:** home-made `sbc()` in `study2_npe.py`, `study2b_mdn.py` and `study2c_train.py`. It computes marginal coverage at 50/80/95% plus a rank chi-square. A grep for `contraction|tarp|ecdf` in these files finds nothing. The only PIT/ECDF code is in `p0_scorecard.py`, `study3b.py` and `study3c.py`.
- **Uneven SBC bins.** The README errata note that the SBC rank histogram had uneven bins, inflating the chi-square (erratum 7).
- **Overconfidence hidden by the ±5-point rule.** In 2c, all four 95% coverages are below nominal (binomial z −2.6 to −5.3), and "the ±5-point tolerance is about 10 standard errors wide" (README, 2c post hoc item 5). This is the overconfidence pattern Hermans et al. warn about.
- **C2ST:** home-made torch-MLP `c2st()` in `study2c_secondary.py` and `c2st_fixed()` in `study2c_posthoc.py`. The first version "leaked duplicate rows and had no floor". After the fix, NPE-vs-reference accuracy is 0.81–0.95 against a floor of 0.53–0.65 (README, 2c post hoc item 3).
- **PSIS:** home-made `_gpdfit()` and `psis()` in `study2c_recheck.py`, which the code says follows "same steps as arviz.psislw" (Vehtari et al. 2024, JMLR 25(72)). The importance-sampling recheck used a defensive mixture proposal and the k̂ ≥ 0.7 rule.
- **Exact MCMC references:** a home-made stretch-move affine-invariant ensemble (the emcee algorithm; `emcee` not used) in `study2c_test.py` (`ensemble`) and `model/hass_multistate/ms.py` (`stretch_sampler`), with 4 ensembles × 16 walkers. Stuck walkers (8 of 64 for the control) were found only by reviewers (README, 2c post hoc item 1).
- **R-hat definitions differ across studies.** The R-hat in `study2c_test.py` (`split_rhat`) and `ms.py` is classic split R-hat, *not* rank-normalised. Study 3b/3c use a rank-normalised version (see Q4). The 2c reference "adequacy" rule is a median-spread rule (≤ 0.15), with R-hat only reported (`protocol_2c.json`, line 13).
- **Misspecification / OOD:** home-made kNN percentile, Mahalanobis, NPE residual SD and PSIS k̂ (`study2c_secondary.py`, `s4_ood`; `study2d_trust_P1_quant.py`). After the day-0 artefact was removed, the network-based scores fell to chance (AUC 0.48 / 0.52 / 0.00 / 0.29). The plain published-parameter misfit stayed at 0.86 (README, P1 section). Neither `sbi`'s unconditional-density test nor its MMD test was used.
- **Not present anywhere in the folder** (grep plus file list): sequential or truncated NPE, NPE ensembles, balanced or conservative NPE, a flow-based estimator ablation, an ABC baseline, a budget curve, RNPE or any robust NPE, nuisance or discrepancy-expanded simulators, and censored treatment of zero readings. On the last, the README says zeros are "treat[ed] as exact rather than censored" (2c "Honest verdict").

### Inferences

- **Status changes since passes 1–2:**
  - The C2ST and PSIS-reweighting checks (audit item 9; pass 2 candidate 2) are now **done, home-made**.
  - The misspecification detector with positive controls (pass 2 candidate 5) is **done, home-made, and failed**.
  - TARP/ECDF/contraction (audit item 5), the Modrák log-likelihood test quantity (item 6), NPE ensembles and balanced NPE (item 18), the ABC baseline and budget curve (item 19) and noise-model sensitivity (item 20) are all **still missing**.
- **The 2c verdict itself is robust, but home-made diagnostics are now a reviewer target.** A referee can fairly ask why `sbi.diagnostics` (SBC, TARP, expected coverage, L-C2ST) and `sbi`'s misspecification tests were not used when they install into the existing torch environment. The project's own errata show two number-changing bugs in home-made diagnostics (the C2ST leak and the NaN residual SD). The cheapest research-grade fix is a **re-diagnosis annex**:
  1. load the frozen 2b/2c MDNs;
  2. sample them through a thin wrapper;
  3. rerun SBC, TARP and expected coverage with `sbi`'s diagnostics;
  4. rerun C2ST with a library classifier;
  5. report agreement with the home-made numbers.

  This cannot change frozen verdicts and should be labelled post hoc.
- **Hermans et al.'s three named directions map directly onto the 2c failure** (an overconfident NPE pulled toward the prior centre on real data):
  - conservative objectives (balanced NPE);
  - ensembles;
  - post-training calibration (replace the 95% region by the level that achieves 95% empirical coverage).

  Post-training recalibration is the cheapest: it needs only the saved 2c held-out simulations and no retraining. None of the three has been tried.
- **RNPE's own future-work items line up with this project's situation:**
  - "a larger set of realistic misspecified tasks": the Eaks 1978 high-temperature and 1983 chilled series are exactly that kind of task;
  - "other sbi algorithms";
  - an unknown error model.

  A small RNPE-on-summaries run on the 2c bank, with Eaks 1978 as known-misspecified cases, would contribute a real-data misspecified ODE task to that literature.
- **On sbibm's warnings:** the 2b/2c agreement rule (medians within 0.3) is exactly the "gameable" median-distance style. With 2–5 real series, the observation count is below sbibm's "too few (e.g., 10)". C2ST is now reported, which is the right direction.
- **One Stan-world habit is missing.** A reference posterior should come from a sampler with tested diagnostics. The 2c references come from a home-made stretch-move sampler with classic (non-rank) split R-hat, which is known to miss stuck walkers. Ensemble samplers are a poor fit for R-hat across walkers in any case. A NUTS reference (CmdStan or NumPyro) for the 5 Eaks series and T02/T05 would remove the "reference not converged" caveat that recurs through Studies 2, 2b and 2c.

### Gaps
- The exact list of `sbi` diagnostics functions in the current release (for example, whether a plain `c2st` utility exists beside L-C2ST) was not reopened in this pass. Pass 2 recorded them from PyPI metadata and source listings. Check `sbi.diagnostics` and `sbi.utils.metrics` in the installed version before writing protocol text.
- RNPE's publication venue was not confirmed from the page read.
- Kelly et al. 2025's open-problems section was read at abstract level only.
- No paper was found that benchmarks SBI on deterministic ODE simulators with design-conditioned masks under real misspecification. This relies on the pass 1/2 searches (SB1–SB5), not new searches.

---

## Q2. SciML / UDE / hybrid modelling: what does the project use, substitute or skip, and what open problems do Rackauckas 2020, E-SINDy, identifiability work and the Bradley et al. 2022 perspective name?

### Takeaway

Study 1's UDE and the STLSQ symbolic step are hand-coded: a torch network with trapezoid integration, and a single-threshold STLSQ. None of the established tools is used: PySINDy or E-SINDy ensembling, stability selection, a rational library (SINDy-PI), any identifiability analysis (Hessian null space, profile likelihood), and weight-decay or multistart practice at the published scale. Study 1b, which would add these, has not been started. The project does, however, already address two items on the hybrid-modelling literature's open list: honest uncertainty versus a conformal GP, and an explicit extrapolation failure on an unseen input. Bradley et al.'s future-outlook list asks for constrained discrepancy functions and for probabilistic, non-parametric components inside parametric hybrids. Neither exists in the project yet, but pass 2's candidate 6 is exactly that design.

### Cited Findings

**Bradley et al. 2022** — Bradley, Kim, Kilwein, Blakely, Eydenberg, Jalving, Laird & Boukouvala, "Perspectives on the integration between first-principles and data-driven modeling", Comput. Chem. Eng. 166:107898, doi:10.1016/j.compchemeng.2022.107898 — [NSF PAR copy; full text (PDF extracted)](https://par.nsf.gov/servlets/purl/10401237)
- The brief's author list for this paper was wrong. The search showed the authors above, not Kılınç, Shan, Sitapure or Pistikopoulos ([search results](https://boukouvala.chbe.gatech.edu/publications/perspectives-on-the-integration-between-first-principles-and-data-driven-modeling)).
- It reviews three families: hybrid submodelling, physics-informed ML, and model calibration (Kennedy–O'Hagan style).
- **Future outlook (Sec. 7.5):**
  - "Further investigation on the discrepancy function is needed … to improve interpretability and extrapolation performance. Constraining a discrepancy function in a way of following physics-based knowledge will be an interesting topic";
  - "Systematic and robust methods for regularization of multiple physics-based terms … less ad-hoc tuning";
  - "Incorporation of probabilistic knowledge into a parametric hybrid modeling framework … Non-parametric surrogates can give flexibility and uncertainty information";
  - soft versus hard constraints needs "systematic research".
- **On uncertainty (Sec. 7.3):**
  - validity regions (convex hull, clustering, bagged ensembles) are needed to stop data-driven parts from extrapolating; the convex hull "fails to be informative when data is sparse";
  - "the true sensitivities of the mechanistic model could not be recovered when the data-driven Neural Network was integrated with the differential equations";
  - "Additional research is needed to understand how to apply these UQ techniques".
- PINNs share NN weaknesses, including "challenges with extrapolation".

**E-SINDy (Fasel, Kutz, Brunton & Brunton)** — arXiv:2111.10992, doi:10.1098/rspa.2021.0904 (Proc. R. Soc. A) — [arXiv; abstract](https://arxiv.org/abs/2111.10992)
- Standard SINDy "is sensitive to noise, especially in the low-data limit".
- Ensemble aggregation gives "inclusion probabilities" of candidate terms that enable "uncertainty quantification and probabilistic forecasts".

**Earlier sources, unchanged since passes 1–2**
- Rackauckas et al. 2020's UDE paper. Its precondition for discovering laws is that "a causal and identifiable relation within the system is present" — [arXiv:2001.04385; full text, via pass 1](https://arxiv.org/abs/2001.04385)
- Philipps, Schmid & Hasenauer 2025 name these open problems: non-identifiability, regularisation balance, overfitting without a test set, sparsity/symbolic selection, sporadic data, and 3,000–30,000 multistarts — [doi:10.1038/s41540-025-00550-w; full text, via pass 1/2](https://doi.org/10.1038/s41540-025-00550-w)
- Giampiccolo et al. 2024: Hessian null-space "compensation" check — [doi:10.1038/s41540-024-00460-3; full text, via pass 1](https://doi.org/10.1038/s41540-024-00460-3)
- Loman & Baker: parametric versus functional identifiability — [arXiv:2510.14140; abstract, via pass 1](https://arxiv.org/abs/2510.14140)
- PySINDy provides ensembling, weak forms and implicit libraries in pure Python — [arXiv:2111.08481, doi:10.21105/joss.03994; abstract, via pass 1](https://arxiv.org/abs/2111.08481). PySINDy 2.1.0 is compatible with the project's torch venv per its PyPI metadata ([PyPI; docs, via pass 2](https://pypi.org/pypi/pysindy/json)).

**Project evidence**
- **UDE:** `study1_ude.py` uses a torch softplus(NN) rate inside dφ/dt = −r·φ, integrated with the trapezoid rule (README erratum 7: exact for this form). `torchdiffeq` and DiffEqFlux are not used, and none is needed for this linear-in-φ form.
- **Symbolic step:** home-made `stlsq(F, r, names, thr)` in `study1_ude.py`, with a "sparsest law with R² ≥ 0.95" rule. The nested check (`study1_nested_law.py`) found that fold 0 produced no law and the terms were unstable across folds (README, Study 1).
- **Identifiability:** a grep for `profile|identifiab|hessian|fisher` in `model/hass_direct_ml/*.py` matches only Laplace-predictive code (`p0_scorecard.py`, `study3i.py`, `study3m.py`, `posthoc_3i_p1b.py`). There is no Hessian null-space, profile-likelihood or structural-identifiability analysis of either the UDE or the 4-parameter ethylene module.
- **Study 1b:** not started. There is no file, and the STATUS has no entry for it.
- **Study 1 headline still "Met".** The README summary table still labels Study 1 **Met**. Audit item 1 (relabel to "conditions 1–2 met on the point rule; condition 3 not validly evaluable") has **not** been applied (README, lines 13 and 540). This is a reporting item whose status is unchanged, so it is listed, not re-argued.

### Inferences

- **Against Bradley's list:**
  - (i) a *constrained discrepancy* is missing: Study 1's network is an unconstrained replacement, not a discrepancy;
  - (ii) *non-parametric probabilistic components inside a parametric hybrid* are missing: the GP is only a separate baseline;
  - (iii) *validity regions* are partly addressed. 2c amendment 2's trust radius (≥ 200 neighbouring simulations) is a validity-region rule for the amortised posterior. Its post hoc computation showed only 1 of 5 Eaks series inside it, and that one failed (README, 2c post hoc item 4). This is a useful negative result for the "validity region" literature: inside the region did not mean correct.
- **Against Philipps et al. 2025's list:**
  - *test set to validate generalisation*: addressed, through LOTO and the Chile secondary set;
  - *non-identifiability*: addressed descriptively (erratum 4: condition number 68, two effective input trajectories) but not with the standard tools;
  - *regularisation balance and multistarts*: not addressed;
  - *symbolic selection*: home-made and unstable.
- **E-SINDy's inclusion probabilities** would replace the hand-set R² ≥ 0.95 cut with a published criterion, at a cost of minutes in PySINDy. This is the cheapest "use the established method" fix in the SciML part.

### Gaps
- Bradley et al. predates the 2024–2026 UDE identifiability literature, so it does not address functional identifiability. The newer items come from Philipps, Giampiccolo and Loman (passes 1–2).
- The Rackauckas 2020 discussion section was not reopened in this pass. No explicit "future work" list from it is recorded here beyond the identifiability precondition.
- The E-SINDy full text (its discussion and limitations) was not read; only the abstract.

---

## Q3. Postharvest digital twins and ripening models: which future directions (Gwanpua 2018's own, Defraeye 2021, recent reviews) does the project address?

### Takeaway

Gwanpua et al. 2018 name three next steps:
1. make the model batch-specific, treating fclim,0, F0 and Hue0 as batch- or fruit-level stochastic variables, possibly linked to harvest markers such as dry matter;
2. identify which parameters can be fixed as generic, using fruit from different regions and maturities;
3. use the model to design ethylene-ripening protocols and, via Eq. 14, ventilation.

The project has *attempted* (1) through Study 3/3b's hierarchical barrel model and 2b/2c's per-batch fclim0 posteriors, but has no converged hierarchical answer. It has partly addressed (2) by applying a frozen network and shared-parameter fits to a second lab (Eaks 1978/1983). It has not touched (3), apart from implementing Eq. 14 as a forecasting device in Study 3m.

Of the field-level directions:
- **Uncertainty reporting** is addressed best (P0 scorecard with interval score, CRPS and conformal baselines).
- **Non-temporal extrapolation** is addressed by held-out treatment, temperature and study tests.
- **Variable temperature histories** are only touched by the Eaks 1983 stepped series, which are now spent.
- **Cross-cultivar transfer** lives on the separate tomato branch.

### Cited Findings

**Gwanpua, Qian & East 2018**, Postharvest Biol. Technol. 136:12–22, doi:10.1016/j.postharvbio.2017.10.002 — full text (local verified copy `papers/ethylene_modeling/Gwanpua_2018_Hass_Ethylene_Model.pdf`, text extracted)
- Sec. 4.4: parameters "like all the activation energies, Ffix, and Huefix could be assumed to be common for all avocado fruit. Others, such as fclim,0, F0, and Hue0, are likely going to vary from batch to batch (or fruit to fruit), and will constitute the key stochastic variables."
- Sec. 4.4: Km,clim, kclim,ref and Vmax,C2H4,ref are the most sensitive, "but these parameters may not vary from one fruit batch to another."
- Sec. 4.4: "The next progression for the model is identifying the fixable parameters, and this will involve using data from avocado sourced from different geographical regions, and harvested over a wide range of maturity."
- Sec. 4.4: batch attributes (firmness and dry matter at harvest, metabolomic or proteomic markers) "could potentially be correlated to one or more of the model parameters".
- Conclusion: "Following extension to account for batch-specific ripening behaviour, the developed model could potentially be used for designing ethylene ripening protocol".
- The paper's own uncertainty analysis is a one-parameter-at-a-time relative sensitivity (Fig. 9). Eq. 14 "could be used for determining ventilation".

**Defraeye et al. 2021** — [doi:10.1016/j.tifs.2021.01.025; full text, via pass 1](https://doi.org/10.1016/j.tifs.2021.01.025)
- Expensive physics models should generate large datasets to train cheaper ML models.
- Proposes hybrid twins, including statistical biological variability via uncertainty propagation or Monte Carlo.
- Data-driven models are "challenged as every single shipment can evolve to being an outlier".
- Warns against "un-validated twins".

**Recent reviews**
- Jayavigneshwaran & Dishri 2026: no cross-cultivar or cross-season transfer protocols; no standardised uncertainty reporting — [doi:10.3389/fsufs.2026.1932749; full text partial, via pass 1](https://doi.org/10.3389/fsufs.2026.1932749)
- Xiong, Zhu & Sun 2026: uncertainty quantification, external validation and defined applicability domains are prerequisites — [doi:10.1016/j.tifs.2026.105824; abstract, via pass 1](https://doi.org/10.1016/j.tifs.2026.105824)
- Guo et al. 2026 call for "robust validation" of extrapolation — [doi:10.1016/j.postharvbio.2025.114103; full text, via pass 1](https://doi.org/10.1016/j.postharvbio.2025.114103)
- Ma, Turan & Schutyser 2025: PINNs are limited at storage discontinuities — [doi:10.26434/chemrxiv-2025-t2r5k; abstract, via pass 1](https://doi.org/10.26434/chemrxiv-2025-t2r5k)
- van der Sman et al. 2025/26: the pre-climacteric state "cannot be described by a single state variable" — [doi:10.1016/j.postharvbio.2025.113898; abstract, via pass 1](https://doi.org/10.1016/j.postharvbio.2025.113898)

**Project evidence**
- **Study 3** (hierarchical barrels): sampler not converged (R-hat 1.11–1.35), and a measured-outlet leak.
- **Study 3b:** home-made HMC failed validation, 1 of 20 runs converged.
- **Study 3c** (home-made NUTS): drafted, not hashed (`protocol_study3c.json` status "POST HOC"; STATUS line 28 "not started; needs the student's go-ahead").
- **Study 3m:** Eq. 14 headspace mass balance implemented, with mechanistic forecasters at parity with a conformal GP (README).
- **P1b:** a shared fit at 20 + 25 °C forecasts suppression-failure at 35–40 °C (README).
- **2c:** frozen network on Eaks 1983 (a second lab with stepped pre-storage histories), not met (README).
- No harvest covariates (dry matter, initial firmness) are linked to fclim0 anywhere in `model/hass_direct_ml/`. The data have none.

### Inferences

- **Gwanpua's "identify fixable parameters" step** is, statistically, a hierarchical / partial-pooling question. Which parameters have between-batch variance τ ≈ 0?
  - The project's 4-parameter θ deliberately includes three of Gwanpua's "probably generic" parameters (Vmax, kdiff, kclim) alongside fclim0.
  - A converged hierarchy that reports per-parameter τ would answer Gwanpua's stated next step directly. Pass 1 already said "the posterior of τ is the scientific answer".
  - This is the strongest argument that **Study 3c (or its replacement) matters scientifically**, not only methodologically.
  - It also argues for a reduced model, with fclim0 batch-specific and the rest shared, as the first hierarchy to fit. That is a model with only 1 group-level dimension per barrel, which is far easier for any sampler and matches the authors' own hypothesis.
- **Defraeye's "physics model trains cheap ML"** is exactly 2b/2c (8 ms amortised posteriors). The project's evidence answers his "un-validated twins" warning with a negative: simulation calibration (2c criterion A) did not transfer to a new lab. That is a citable contribution to the twin literature.
- **"Biological variability via Monte Carlo"** (Defraeye) and **"fclim0 as stochastic variable"** (Gwanpua) are the same ask. The project's per-batch NPE posteriors address it per batch but not at the population level.
- **Not addressed at all:** ripening-protocol or ventilation design (optimisation or control using the model), and linking batch parameters to harvest markers. Both need data the project does not have; the second needs dry matter or firmness at harvest per barrel.

### Table 2. Future-work and open-problem items from key papers: addressed / partly / not

| # | Item (source) | Status | Evidence |
|---|---|---|---|
| F1 | Batch-specific stochastic initial state fclim,0 (Gwanpua 2018 Sec. 4.4) | **Partly** | Per-barrel fclim0 posteriors (2b `results_study2b/results.json`); hierarchical population model never converged (Study 3, 3b README); 3c drafted only |
| F2 | Identify generic ("fixable") vs batch-specific parameters using multi-region, multi-maturity fruit (Gwanpua Sec. 4.4) | **Partly** | Second lab via Eaks 1978/1983 (2c, P1b); no per-parameter τ estimate; one origin per lab |
| F3 | Correlate batch parameters with harvest markers (dry matter, firmness) (Gwanpua Sec. 4.4) | **Not** | No covariates in data; nothing in `model/hass_direct_ml/` |
| F4 | Use the model to design ethylene-ripening protocols and ventilation via Eq. 14 (Gwanpua Conclusion) | **Not** (Eq. 14 implemented for forecasting only) | `study3m.py` |
| F5 | Physics model generates data to train cheap ML (Defraeye 2021) | **Addressed** | 120k / 250k simulation banks, 2b/2c MDNs (`simbank*.py`, `study2b_mdn.py`, `study2c_train.py`) |
| F6 | Avoid un-validated twins; rigorous validation (Defraeye 2021; Guo 2026; Xiong 2026) | **Addressed** (negative result) | 2c frozen external test NOT MET; P0/3i/3m proper-score comparisons vs conformal GP |
| F7 | Statistical biological variability in hybrid twins (Defraeye 2021) | **Partly** | Same as F1 |
| F8 | Standardised uncertainty reporting (Jayavigneshwaran 2026; Xiong 2026) | **Addressed** for Study 3 lineage; **not** for Study 1/2b | P0 `p0_scorecard.py` (IS90, CRPS, coverage, PIT); Study 1 and 2b real-data predictions not scored this way |
| F9 | Extrapolation beyond time: unseen temperature, treatment, lab (Guo 2026; pass 1 field review) | **Addressed** (fails reported) | Study 1 LOTO 226.7 Hz; P1b 35–40 °C; 2c Eaks 1983 |
| F10 | Discontinuous / variable temperature histories (Ma 2025) | **Partly; data now spent** | Eaks 1983 stepped series used once in 2c; no fresh stepped-history test (pass 2 candidate 8 not started) |
| F11 | Cross-cultivar / cross-species transfer protocol (Jayavigneshwaran 2026) | **Partly** (separate branch) | Ailsa Craig tomato LOLO on branch `ailsa-craig-tomato`; Ciptaningtyas held-out-temperature test (pass 2 candidate 3) not found in code (grep finds it only in notes and `docs/project_goal_notes_2026-12-03.md`) |
| F12 | Pre-climacteric state needs more than one dimension (van der Sman 2025/26) | **Not** | Single fclim0 everywhere; pass 2 FW-2 not started |
| F13 | Conservative SBI: conservative objectives, ensembles, post-training calibration (Hermans 2022 Sec. 4) | **Not** | No ensemble, balanced loss or recalibration in `study2*` files; 2c 95% coverage below nominal |
| F14 | Expected coverage complemented by information gain / C2ST (Hermans 2022) | **Partly** | C2ST in 2c (`study2c_posthoc.py`); no contraction or EIG reported (grep) |
| F15 | Report across simulation budgets; avoid median-distance metrics; ≥ 10 observations (Lueckmann 2021) | **Partly** | C2ST added post hoc; median-gap rule still the preregistered 2b/2c criterion; no budget curve; 2 and 5 real series |
| F16 | Realistic misspecified benchmark tasks; other SBI algorithms; unknown error model (Ward 2022 RNPE conclusions) | **Partly** (detection only) | Eaks 1978/1983 used as known-failure positives (P1, P1b); no robust inference (RNPE / error model) |
| F17 | Nuisance / error-model expansion for misspecification (Cranmer 2020; Kelly 2025 family 3) | **Not** | No nuisance terms in `design_sim.py`; pass 2 candidate 12 not started |
| F18 | Robustness under missing / function-valued data (Deistler 2025) | **Partly** | 2c binary mask on a 26-point grid; zeros treated as exact, not censored (README) |
| F19 | Identifiability before discovery claims (Rackauckas 2020; Philipps 2025; Loman & Baker) | **Partly** (descriptive) | Erratum 4 (condition number 68, two input trajectories); law withdrawn; no Hessian or profile analysis (grep) |
| F20 | Regularisation balance and many multistarts for UDEs (Philipps 2025) | **Not** | Fixed weight decay 1e-3 in LOTO; tuning at 1,500 vs training at 3,000 steps (erratum 7) |
| F21 | Constrained discrepancy function; probabilistic non-parametric parts inside parametric hybrids; validity regions (Bradley 2022 Sec. 7.3, 7.5) | **Partly** (validity region only) | 2c amendment 2 trust radius computed post hoc (1/5 inside, and it failed); no discrepancy model; pass 2 candidate 6 not started |
| F22 | Ensemble / inclusion-probability model discovery in low data (Fasel 2022) | **Not** | Single-fit `stlsq` in `study1_ude.py` |

### Gaps
- The Defraeye 2021, Jayavigneshwaran 2026 and Xiong 2026 items rest on pass 1 reading levels (full, partial and abstract respectively). Xiong's detailed future-work paragraphs remain unread, because the full text was not accessible.
- No 2020–2026 review of ML in postharvest was newly opened in this pass. The tool budget went to the SBI and hybrid primary sources. Pass 1's postharvest field notes (`research_notes/Hass ML methods audit/postharvest_field.md`, Q6) remain the source for field-level future work.
- Gwanpua 2018's own uncertainty analysis is one-at-a-time sensitivity (their Eq. 13 / Fig. 9). Whether the authors explicitly call for Bayesian or global uncertainty analysis was not found in the extracted text (grep for "future", "further", "uncertaint", "variab", "cultivar", "fluctuat").

---

## Q4. Which established tools should replace home-made code for research-grade work, and what is the full used / home-made / missing picture?

### Takeaway

Every sampler and diagnostic is a reimplementation:
- stretch-move MCMC;
- adaptive HMC (failed its own validation);
- the drafted multinomial NUTS;
- rank-normalised R-hat and ESS;
- PSIS, SBC, C2ST, CRPS, interval score, the conformal baselines and the GP.

Some reimplementations follow the reference algorithms carefully. Study 3b's `diagnose()` implements Vehtari et al.'s rank-normalised split R-hat (bulk and folded) and Geyer-type bulk ESS, and was tested on known chains by a reviewer. But peer review of a sampler-validation *failure* (3b) and a drafted *home-made NUTS* (3c) will ask the obvious question: why not Stan or NumPyro? The highest-value replacements, in order:
1. CmdStanPy (or NumPyro) NUTS for Study 3c and for exact references, with no hand-written sampler;
2. ArviZ for R-hat, ESS, MCSE, E-BFMI, PSIS and rank/ECDF plots;
3. `sbi` diagnostics (SBC, TARP, expected coverage, L-C2ST, misspecification tests) on the frozen networks;
4. PySINDy (E-SINDy) for any symbolic step;
5. `scoringrules` for CRPS and interval scores, or at least a cross-check of the home-made versions.

### Cited Findings

**CmdStanPy on Windows** — [CmdStanPy installation docs, 2.0.0rc1; docs](https://mc-stan.org/cmdstanpy/installation.html)
- Recommends "the RTools 4.5 toolchain, which contains a C++ compiler and the GNU-Make build utility".
- Installs it with `cmdstanpy.install_cmdstan(compiler=True)`: "On Windows, the `compiler` option will install the C++ toolchain". Alternatively, install CmdStanPy, CmdStan and the toolchain together from conda-forge.
- PyStan and CmdStanPy should be kept in separate environments if RTools is used.
- The docs page read was a release candidate (2.0.0rc1). Pin the stable version actually installed.

**ArviZ** — [ArviZ Python diagnostics source and docs listing; search-level](https://arviz.readthedocs.io/en/latest/api/diagnostics.html)
- Search results show Python ArviZ provides `rhat` (rank-normalised split R-hat, with `method` options "rank", "split", "folded"), `ess` and `bfmi`. `bfmi` reads `energy` from `sample_stats`; one source gives < 0.2 as the problem threshold.
- `psislw(log_weights, *, reff, normalize)` appears in a third-party mirror of ArviZ 0.22.0 ([tessl mirror; search-level](https://tessl.io/registry/tessl/pypi-arviz/0.22.0/files/docs/statistical-analysis.md)), not in an official page opened here.
- Two direct fetches of official ArviZ API pages returned HTTP 404 (`python.arviz.org/en/stable/api/diagnostics.html`, `/en/stable/api/index.html`, `/en/latest/api/index.html`). The docs may have moved with an ArviZ 1.x restructure; this is unverified.

**SBI and SINDy libraries**
- `sbi` features: see Q1 ([arXiv:2411.17337v2; full text via fetch](https://arxiv.org/html/2411.17337v2)).
- PySINDy: see Q2 (via pass 1/2).
- `scoringrules` 0.12.0 provides `crps_ensemble` and `interval_score`, depends only on NumPy and SciPy, and requires Python ≥ 3.12 — [PyPI metadata; docs, via pass 2](https://pypi.org/pypi/scoringrules/json)
- BayesFlow 2.1.1 would force numpy/pandas upgrades that break notebook pins; JAX 0.12.1 lists Windows CPU support but is untested here — [via pass 2 PyPI metadata](https://pypi.org/pypi/bayesflow/json)

**Project code evidence (all home-made)**
- `study3b.py`: `hmc()` (diagonal metric, dual averaging, `max_L=64`); `_z`, `_split`, `_rhat`, `_ess` and `diagnose()` (rank-normalised split R-hat, max of bulk and folded; bulk ESS).
  - The 64-step cap "was hit in almost every iteration".
  - 1 of 20 synthetic runs converged (README Study 3b).
  - No E-BFMI: grep finds no `bfmi` or `energy` in `study3b.py` or `study3c.py`.
- `study3c.py`: `class _Nuts` and `nuts_chain()` (multinomial NUTS, dense metric, `MAX_DEPTH = 10`). It chooses among 4 preset configurations on synthetic DEV data. A smoke test reached tree depth 10 (1,023 steps, about 7 s per iteration) in early warm-up (brief).
- `study3_hier.py`: Metropolis-within-Gibbs (README Study 3).
- `p0_scorecard.py`: `gp_fit` / `gp_predict` (squared-exponential GP, L-BFGS-B with 3 restarts), `interval_score`, `conformal_q`, `crps_samples`, `crps_gauss`. The "split conformal" is really leave-one-group-out CV (jackknife) conformal, "which has no finite-sample guarantee" (README P0).

### Inferences

#### Table 1. Established methods: used / home-made substitute / missing

| # | Method | Standard implementation (citation) | Project status | Evidence |
|---|---|---|---|---|
| M1 | Amortised NPE | `sbi` NPE ([Boelts et al. 2025, JOSS doi:10.21105/joss.07754; arXiv:2411.17337](https://arxiv.org/html/2411.17337v2)) | **Home-made** (torch Gaussian NPE, then 8-component MDN, then design-conditioned MDN) | `study2_npe.py`, `study2b_mdn.py`, `study2c_train.py` |
| M2 | Flow-based density estimator (NSF / flow matching) | `sbi` (nflows / Zuko) | **Missing** (MDN only; no ablation) | grep; audit item 18 still open |
| M3 | Sequential / truncated NPE (TSNPE) | `sbi` sequential mode ([Deistler, Gonçalves & Macke 2022, arXiv:2210.04815; abstract, via pass 2](https://arxiv.org/abs/2210.04815)) | **Missing** | grep |
| M4 | NPE ensembles / conservative (balanced) NPE / post-training recalibration | Hermans et al. 2022 TMLR ([arXiv:2110.06581](https://arxiv.org/abs/2110.06581)); `sbi` ensembles | **Missing** | grep; 2c coverage below nominal |
| M5 | SBC (ranks, coverage) | Talts et al. 2018 ([arXiv:1804.06788](https://arxiv.org/abs/1804.06788)); `sbi` diagnostics | **Home-made** (marginal coverage plus rank chi-square; uneven bins, erratum 7) | `sbc()` in three files |
| M6 | ECDF-band SBC, TARP joint coverage, data-dependent SBC test quantity | Säilynoja 2022; Lemos 2023; Modrák 2023 (via pass 1); `sbi` TARP | **Missing** | grep `tarp|ecdf` finds none in SBI files |
| M7 | Posterior contraction / expected information gain | Hermans 2022 (Sec. 2) | **Missing** | grep `contraction` finds none |
| M8 | C2ST vs reference | sbibm ([Lueckmann 2021](https://ar5iv.labs.arxiv.org/html/2101.04653)) | **Home-made** (torch MLP; first version leaked duplicates) | `study2c_secondary.py`, `study2c_posthoc.py` |
| M9 | Local C2ST (per-observation validity) | Linhart et al. 2023 (via pass 1); `sbi` | **Missing** (PSIS reweighting used instead, per series) | `study2c_recheck.py` |
| M10 | ABC baseline at the same budget; budget curve | sbibm; `sbi` ABC (via pass 2) | **Missing** | grep; audit item 19 open |
| M11 | Misspecification detection (unconditional density, MMD) | `sbi` misspecification guide (via pass 2); Schmitt et al. (via pass 1) | **Home-made substitute** (kNN, Mahalanobis, residual SD, PSIS k̂); network scores at chance after critique | `study2c_secondary.py`, `study2d_trust_P1_*.py` |
| M12 | Misspecification-robust inference (RNPE; robust NPE; error / nuisance models) | [Ward 2022, arXiv:2210.06564](https://arxiv.org/html/2210.06564); Huang 2023; [Kelly 2025, arXiv:2503.12315](https://arxiv.org/abs/2503.12315) | **Missing** | grep; pass 2 candidates 5b and 12 not started |
| M13 | Censored likelihood for below-detection zeros | Standard survival / censoring likelihood (no source opened this pass) | **Missing** (zeros at log 0.01 treated as exact) | README 2c "Honest verdict" |
| M14 | Exact reference MCMC | Stan / NumPyro NUTS; `emcee` for ensembles | **Home-made** stretch-move ensemble; stuck walkers; classic split R-hat | `study2c_test.py`, `posthoc_mcmc.py`, `hass_multistate/ms.py` |
| M15 | HMC / NUTS for the hierarchy | Stan via CmdStanPy ([docs](https://mc-stan.org/cmdstanpy/installation.html)); NumPyro / PyMC / BlackJAX | **Home-made**: HMC (3b, FAILED 1/20); NUTS (3c, drafted, unhashed) | `study3b.py hmc()`, `study3c.py _Nuts` |
| M16 | R-hat / ESS / MCSE | ArviZ `rhat`, `ess` ([search-level](https://arviz.readthedocs.io/en/latest/api/diagnostics.html)); Vehtari 2021 | **Home-made**: rank-normalised in 3b/3c; classic split in 2c references | `study3b.py diagnose()`; `study2c_test.py split_rhat` |
| M17 | E-BFMI, tree-depth saturation reporting | ArviZ `bfmi`; Stan diagnostics | **Missing** E-BFMI; tree depth is logged in 3c (`frac_max_depth`) | grep in `study3b.py` and `study3c.py` |
| M18 | PSIS with k̂ | ArviZ `psislw` / `loo` (Vehtari et al. 2024 JMLR) | **Home-made**, said to mirror `arviz.psislw`; not cross-checked against ArviZ | `study2c_recheck.py` |
| M19 | Emulator with uncertainty and validation diagnostics | GP emulator or deep ensemble; Bastos & O'Hagan 2009 (via pass 1) | **Missing** (deterministic MLP; RMSE gate only) | `study3_hier.py`, `study3b.py EmulatorV2` |
| M20 | Identifiability analysis (profile likelihood, Hessian null space, structural) | Raue 2009; Giampiccolo 2024 (via pass 1); `StructuralIdentifiability.jl` | **Missing** | grep `profile|identifiab|hessian|fisher` finds none |
| M21 | UDE training (multistart, weight-decay sweep) | Philipps 2025 practice; DiffEqFlux / torchdiffeq | **Home-made** torch UDE; fixed weight decay; trapezoid integral (adequate for this form) | `study1_ude.py` |
| M22 | Sparse symbolic regression with ensembling / stability selection | PySINDy, E-SINDy ([Fasel et al., arXiv:2111.10992, doi:10.1098/rspa.2021.0904](https://arxiv.org/abs/2111.10992)) | **Home-made** single-threshold STLSQ; unstable; law withdrawn | `study1_ude.py stlsq()` |
| M23 | GP baseline | GPyTorch / scikit-learn | **Home-made** SE-kernel GP | `p0_scorecard.py gp_fit` |
| M24 | Proper scores (CRPS, interval score) | `scoringrules` (via pass 2); Gneiting & Raftery 2007 | **Home-made** (correct formulas, not cross-checked) | `p0_scorecard.py` |
| M25 | Conformal intervals with finite-sample guarantee (split / jackknife+ / CV+) | MAPIE, crepes (no source opened this pass) | **Home-made substitute**: LOGO-CV (jackknife) conformal, no guarantee (README) | `p0_scorecard.py conformal_q` |
| M26 | ODE solver | SciPy `solve_ivp` | **Used** (established) | `design_sim.py`, `barrels.py`, `study3m.py` |
| M27 | Nonlinear least squares / multistart optimisation | SciPy `least_squares`, Nelder-Mead | **Used** (established) | `p1b_shared.py`, `study2c_recheck.py` |
| M28 | Hierarchical amortised inference | BayesFlow / Habermann 2025 (via pass 2) | **Missing** (correctly deferred; BayesFlow breaks pins) | pass 2 candidate 13 |

#### Recommendations
- **Study 3c should not hash a home-made NUTS as the primary sampler.**
  - The 3b failure was attributed to the step cap and separated chains. A from-scratch NUTS reproduces Stan's algorithm without Stan's decade of testing.
  - Its validation would itself need SBC on the sampler (Talts 2018's original use case), which the 3b gate partly did.
  - A reviewer will accept CmdStanPy (with its own ODE solver, so no emulator is needed for a 4-parameter, 8-state model) or NumPyro without further sampler validation beyond standard diagnostics.
  - Install cost on Windows: RTools 4.5 via `install_cmdstan(compiler=True)` or conda-forge. Keep it in a separate environment, per the project's no-install-without-asking rule.
  - Fallback if no toolchain can be installed: keep `study3c.py`, but run the same synthetic target in at least one library sampler as a cross-check, and report agreement.
  - Runtime estimates for 9 groups are in sub-question 2's notes, not here.
- **Validate the home-made diagnostics against ArviZ once** (minutes). Feed the saved 3b chains and the 2c reference chains to `arviz.rhat`/`ess`, and the saved log-weights to `arviz.psislw`. Report the maximum absolute differences in the methods section. This converts "home-made" into "home-made, verified against the reference implementation", which reviewers accept for diagnostics.
- **Re-diagnose frozen networks with `sbi`** (post hoc label): SBC, TARP, expected coverage and contraction, plus a recalibrated-credible-level variant (Hermans direction 3). This answers F13–F15 without touching frozen verdicts.
- **Fix the reporting inconsistency.** The 2c references use classic split R-hat while 3b/3c use rank-normalised R-hat. Recompute the 2c reference R-hats with the rank-normalised version (or ArviZ) so that "R-hat" means one thing across the paper.

### Gaps
- Official ArviZ API pages returned 404 at three URLs. The function list is search-level only, and `psislw`'s presence in the current ArviZ release (versus a move to `arviz-stats`) is unverified.
- CmdStanPy was read at the 2.0.0rc1 docs. The behaviour of `install_cmdstan(compiler=True)` on this laptop is untested.
- No source was opened in this pass for MAPIE/crepes (conformal), GPyTorch or `emcee`. Rows M14, M23 and M25 name them as standard implementations from general knowledge. Verify before citing.
- "Not found" claims for the project code rest on these greps over `model/hass_direct_ml/*.py` only (not `.worktrees/`):
  - imports: `arviz|sbi|bayesflow|numpyro|pymc|cmdstan|pystan|emcee|blackjax|pysindy|scoringrules|mapie|crepes|torchdiffeq|diffrax|pyro`;
  - functions: `contraction|tarp|ecdf|pit`, `profile|identifiab|hessian|fisher|laplace`, `censor`, `bfmi|energy`, `ensemble` (in `study3b.py`);
  - data: `ciptaningtyas` (repo-wide, excluding notes and reports).
- Literature searches and fetches in this pass:
  - arXiv abs/HTML for 2411.17337, 2110.06581 (PDF), 2503.12315, 2210.06564, 2101.04653, 1804.06788, 2111.10992, 2405.08719;
  - web search "Bradley … perspectives integration first-principles data-driven modeling", then the NSF PAR PDF;
  - web search "sbi reloaded Journal of Open Source Software 2025 Boelts";
  - web search "arviz psislw rhat ess bfmi function documentation";
  - CmdStanPy installation docs.
