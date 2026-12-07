# Home-made computation keeps an honest project exploratory

The Hass avocado / Ailsa Craig tomato direct-ML project is **not yet research-grade as a whole, but it is close to research-grade as an honest exploratory study**, and most of the distance can be closed without new fruit data. Its *process* is better than most published small-data ML: hashed protocols with kill criteria, logged deviations, and every result reported. Three things hold it back. First, its *computation* is entirely home-made: every sampler, diagnostic and score in `model/hass_direct_ml/` is hand-written. Only SciPy's ODE solver and least-squares fitter are established library code. Two of those home-made samplers have already failed (Studies 3 and 3b). Second, the drafted Study 3c sampler contains a **bookkeeping bug that makes its divergence check impossible to fail**. Third, its *claims* lean on wording ("parity", "conformal", "independent review") that the statistics cannot support with 10 barrels from one harvest. The literature's future-work list is about half answered. The project directly tackles the field's calls for external validation, extrapolation tests and uncertainty reporting, usually with negative results, which are themselves a contribution. It has not touched conservative or robust simulation-based inference, identifiability analysis, or linking batch parameters to harvest markers. For Study 3c, the pre-hash smoke test points to a clear plan. After warm-up, the **centred form settled at a step size about 9 times larger and tree depth 6–8, while the non-centred form stayed pinned at depth 10**. So: fix the bug, run a day of cheap model diagnosis, put the centred form first, and use an established sampler. Then hash. Without new data, the project can honestly claim exploratory and negative results. A confirmatory claim needs data nobody on the team (human or AI) has seen.

A note on terms: "research-grade" here means the brief's definition, a study that would survive peer review at a postharvest or computational-biology journal as an honest exploratory study. All code in the project is AI-written (Claude). This report is AI-written too.

## Five verdicts: process passes, computation does not

The table gives one verdict per dimension. The rest of the report explains each one.

| Dimension | Verdict | Strongest evidence for | Strongest evidence against |
|---|---|---|---|
| **Process** (preregistration, reporting, transparency) | **Partly** | Hashed protocols with kill criteria; deviations never backdated; negative results reported; AI code labelled | No record of what had been seen before each protocol; hashes sit in a private repo; ~15 analyses on the same 10 barrels with no programme-level ledger; AI critiques called "independent"; no human review; no reproduction package |
| **Computation** (sampling, emulator, diagnostics) | **Not** | Rank-normalised R-hat and ESS correctly re-implemented in 3b/3c; failures reported honestly | Studies 3 and 3b never converged; 3c is a home-made NUTS with a diagnostic bug; emulator error is left out of the likelihood; no identifiability analysis; reference MCMC for 2b/2c is a home-made stretch-move sampler with classic R-hat |
| **Evaluation** (scores, cross-validation, comparisons) | **Partly** | Proper scores (interval score, CRPS, PIT); exact leave-one-barrel-out refits; barrel-level paired t-tests | "Conformal" intervals carry no finite-sample guarantee; "no difference shown" is read as parity; no smallest effect of interest; missing climatology baselines; coverage counted per reading although readings cluster in barrels |
| **Methods coverage** (established tools, future work) | **Partly** | Right concepts throughout: NPE, SBC, C2ST, PSIS, NUTS, proper scores | 26 of 28 method rows in the full audit are home-made or missing; conservative and robust SBI, identifiability and E-SINDy absent |
| **Evidence and claims** | **Partly** | Negative transfer results and within-study comparisons are defensible | No confirmatory result; one harvest; external Hass data already viewed; AI-digitised curves; Study 1 still labelled "Met" |

### Process is the project's strength, but a hash only proves the file did not change

The project already does what most small-data ML papers skip. The gaps that remain are about *what the hash cannot show*.

The accepted template for preregistering analyses of data already seen (van den Akker et al. 2021) asks for several things the project's protocols lack: per-author data-access dates, a list of prior uses of the data set, an explicit prior-knowledge statement, a smallest effect of interest and a power statement, and a separate exploratory section ([van den Akker et al. 2021, Meta-Psychology](https://open.lnu.se/index.php/metapsychology/article/view/2625/2508)). The project's 17 protocol files have fields such as `written_before` and `caveats_fixed_now`, and ten say "post hoc". **None records which barrels or Eaks curves had been plotted or fitted before it was written**, and none states a smallest effect of interest. Weston et al. go further and recommend tools that *reduce* bias rather than just disclose it: data-blind analysis, holdout data, stricter alpha and outside reproducibility checks ([Weston et al. 2019, AMPPS](https://pmc.ncbi.nlm.nih.gov/articles/PMC7079740)).

The deeper problem is forking paths. Gelman and Loken show that multiple comparisons arise "even in settings where researchers perform only a single analysis", because each choice depends on the data ([Gelman & Loken 2013](https://sites.stat.columbia.edu/gelman/research/unpublished/p_hacking.pdf)). Here, each new study was chosen *after* the last one's result on the same 10 barrels. The relevant family is therefore the whole programme, not each study. The Bayesian workflow paper explicitly does "not advocate selecting the best fit among some such set of models" and recommends showing every model in a multiverse table ([Gelman et al. 2020, §10](https://arxiv.org/abs/2011.01808)). The honest fix costs nothing. Publish one ledger of every look at the barrel outcomes, with dates and hashes, and declare the Hass barrel work **all exploratory**. Any future test on unseen data then becomes the confirmatory family.

AI use is the other process gap. Every policy opened agrees: AI cannot be an author, humans are fully accountable, and use must be disclosed. ICMJE says nondisclosure may be treated as misconduct ([ICMJE](https://www.icmje.org/recommendations/browse/artificial-intelligence/ai-use-by-authors.html)). Elsevier, which publishes Postharvest Biology and Technology, requires AI used for code or analysis to be described in the **Methods**, naming tool and version ([Elsevier generative-AI policy](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals)). Two AI critics from the same model family as the code author are not "independent review" in any sense these standards recognise. They should be renamed "AI adversarial audit", reported as a supplement, and backed by at least one human who reruns the code and reviews the methods. Student venues are stricter. The ISEF/STS AI table allows AI-written code only "with explicit citation stating which portions of the code were AI generated and with a log of the prompts". It never allows AI to write the paper or conclusions, or to collect data ([Society for Science AI-use table](https://sspcdn.blob.core.windows.net/files/Documents/SEP/ISEF/2026/Rules/Generative-AI-Use-Table.pdf)). The Journal of Emerging Investigators does not publish work where AI ran the modelling ([JEI AI policy](https://emerginginvestigators.org/submissions/academic-honesty-and-ai)).

Finally, REFORMS, the main checklist for ML-based science, requires the code with a DOI, a description of the computing setup, and a "Reproduction script to produce all results reported in the paper" ([Kapoor et al., REFORMS, arXiv:2308.07832](https://arxiv.org/abs/2308.07832)). `model/hass_direct_ml/` has no single reproduction script, no pinned environment file of its own and no archived DOI. TRIPOD+AI covers clinical prediction models, so only its open-science items carry over ([Collins et al. 2024, BMJ](https://www.bmj.com/content/385/bmj-2023-078378)). The paper should say REFORMS is the primary checklist, and why.

## Every sampler and score is home-made, and Study 3c inherits a counting bug

A search of the import lines in all 27 scripts in `model/hass_direct_ml/` found only `numpy`, `scipy`, `torch`, `pandas` and project modules. None of `arviz`, `sbi`, `numpyro`, `pymc`, `cmdstan`, `emcee`, `pysindy`, `scoringrules` or `mapie` appears. In practice:

- the neural posterior estimators of Studies 2–2c are hand-built PyTorch modules;
- SBC, C2ST and PSIS are re-implemented by hand;
- the "exact MCMC" references for 2b/2c come from a hand-written stretch-move ensemble (the emcee algorithm, without emcee itself);
- Studies 3, 3b and 3c use a hand-written Metropolis-within-Gibbs sampler, a hand-written HMC and a hand-written NUTS;
- the GP baseline, the interval score and the CRPS are hand-written too.

Re-implementation is not automatically wrong. Study 3b's `diagnose()` follows the rank-normalised R-hat of Vehtari et al. ([arXiv:1903.08008](https://arxiv.org/abs/1903.08008)), and a reviewer checked it on known chains. But the project's own errata show what untested code costs. The first C2ST "leaked duplicate rows and had no floor". A NaN residual SD was silently read as "no misfit". The 2c reference walkers got stuck, and only reviewers noticed (see the [project README](../model/hass_direct_ml/README.md)).

### The Study 3c diagnostic bug

This review found a new error of the same kind in the drafted Study 3c sampler. It must be fixed before hashing. In `study3c.py`, `nuts_chain()` records per-iteration diagnostics only *inside the progress-printing branch* ([study3c.py, lines 252–255](../model/hass_direct_ml/study3c.py)):

```python
        if os.environ.get("S3C_PROGRESS") and (it + 1) % 25 == 0:
            print(f"it {it + 1} depth {info['depth']} ...", flush=True)
            lps.append(lp)
            infos.append(info)
```

**Consequence 1: the divergence rule can never fail in a production run.** Nothing in the project sets `S3C_PROGRESS`, so in a normal run `infos` stays empty. `n_div` is then always 0, so `divergence_frac` is always 0. The convergence rule's "divergences < 1%" condition therefore passes automatically, whatever the sampler does.

**Consequence 2: the other diagnostics are empty.** Acceptance rate, mean leapfrog steps and the fraction of iterations at maximum tree depth all become NaN. The per-chain mean log density is computed from an empty array. That last quantity is exactly the diagnostic Study 3c added to explain Study 3b's separated chains.

**Consequence 3: the smoke-test summary lines are not post-warm-up statistics.** Even with the progress flag on, the lists hold only every 25th iteration and mix warm-up with sampling. Rebuilding the smoke summary from those 16 logged checkpoints matches its lines exactly: 9 of 16 at depth 10 gives 0.5625, and the mean of the logged step counts gives 679. So "div 0" in the smoke file means "no divergence in 16 sampled iterations", not "no divergences".

The fix is two lines. Move the two `append` calls into the sampling branch, next to `draws.append(q.copy())`, and keep warm-up statistics in a separate list if they are wanted. Then add a unit test that forces a divergence on a toy target and checks that it is counted.

### Why reviewers will ask "why not Stan?"

No source found forbids home-made samplers. But the field's validation standards exist because sampler code fails:

- **SBC** checks the algorithm and the model code together ([Talts et al. 2018](https://arxiv.org/abs/1804.06788)). Plain SBC misses a posterior that simply equals the prior unless a data-dependent test quantity such as the joint log-likelihood is added ([Modrák et al. 2023](https://arxiv.org/abs/2211.02383)).
- **Stan's diagnostic set** covers divergences, tree-depth saturation, E-BFMI below 0.3, rank-normalised R-hat above 1.01 and bulk ESS below 100 per chain ([CmdStan diagnose](https://mc-stan.org/docs/cmdstan-guide/diagnose_utility.html)).
- **posteriordb** supplies reference posteriors for testing new samplers ([Magnusson et al., AISTATS 2025](https://proceedings.mlr.press/v258/magnusson25a.html); seen at search-snippet level only).

Study 3c's report has no E-BFMI. Its phase 2 checks 90% coverage, which is weaker than SBC. Its phase 0 self-test (a 45-D Gaussian and a 2-D banana) is a good unit test, but not a hierarchical reference posterior. A home-made NUTS that follows a home-made HMC that already failed will be judged against all of that. An established sampler removes the "is your sampler correct?" question entirely.

All the main libraries run on Windows CPU, with different install risks:

| Tool | Install route on Windows | Install risk | Speed for this model |
|---|---|---|---|
| **CmdStanPy** | `install_cmdstan(compiler=True)`, which installs RTools 4.5, or a conda-forge environment ([CmdStanPy install docs](https://mc-stan.org/cmdstanpy/installation.html)) | Medium: needs a C++ toolchain | Unknown; the exact ODE could be slower per gradient than the emulator |
| **JAX / NumPyro** | `pip install jax numpyro` | Highest: JAX lists Windows CPU wheels as "experimental" ([JAX install](https://docs.jax.dev/en/latest/installation.html)) and NumPyro is "untested on Windows" ([NumPyro](https://num.pyro.ai/en/stable/getting_started.html)) | Likely the fastest |
| **Pyro** | `pip install pyro-ppl` into the existing PyTorch environment | Lowest: pure Python | Same envelope as now; Pyro's NUTS is reported slower than Stan or NumPyro for small models ([Pyro forum](https://forum.pyro.ai/t/mcmc-pyro-speed-compare-to-numpyro-on-google-colab/1621); 2019–2020 snippets) |

Pyro is the only one that can use the existing PyTorch emulator directly: it accepts a `potential_fn` with `full_mass=True` and `max_tree_depth=10`. Its Windows multiprocessing is "not extensively tested" ([Pyro MCMC docs](https://docs.pyro.ai/en/stable/mcmc.html)), so the project should keep running one chain per process itself.

### The emulator is treated as exact when it is not

The emulator is the fast neural network standing in for the ODE. Its held-out error is **0.0168 on the log scale** ([emulator_v2.json](../model/hass_direct_ml/results_study3b/emulator_v2.json)). Study 3b's synthetic truths included noise levels σ = 0.011 and 0.023 (review A), which are at or below that error. Yet the likelihood assumes the emulator is exact. Kennedy & O'Hagan's framework propagates surrogate uncertainty, typically as an extra variance term ([Kennedy & O'Hagan 2001](https://econpapers.repec.org/RePEc:bla:jorssb:v:63:y:2001:i:3:p:425-464); search-level). A 2026 analysis warns that the common shortcut can break down when surrogate error is "highly non-uniform over the design space" ([Roberts, Dietze & Huggins, arXiv:2601.03532](https://arxiv.org/abs/2601.03532); abstract only).

The minimum defensible change is to replace σ² with σ² + 0.0168², and to bound σ below near that value. Both are declared model changes. A further problem: Study 3c's validation data are generated *by the emulator itself*, so validation never sees emulator error. Either generate some validation sets from the exact ODE, or say plainly that phase 2 validates sampling of the emulator posterior only.

### Diagnose the model before tuning the sampler

Gelman's "folk theorem" is that "When you have computational problems, often there's a problem with your model". The Bayesian workflow's planetary-motion example answers a failed ODE fit by simplifying and rebuilding the model, not by writing a better sampler ([Gelman et al. 2020, §5, §11](https://arxiv.org/abs/2011.01808)). Studies 3, 3b and 3c have each treated non-convergence as a sampler problem. No profile likelihood, Hessian or identifiability analysis of the 4-parameter ethylene module exists anywhere in the folder; a code search for these terms matched only Laplace-predictive code.

The profile likelihood is the standard tool for detecting both structural and practical non-identifiability in dynamical models ([Raue et al. 2009](https://pubmed.ncbi.nlm.nih.gov/19505944)). Practical identifiability is "more challenging than structural" with real data ([Wieland et al. 2021](https://arxiv.org/abs/2102.05100)). Running it on the emulator likelihood takes minutes.

### Established methods table

Status key: **Used** means established library code; **Home-made** means the right method, hand-written; **Missing** means not done at all.

| Method | Standard implementation | Project status | Evidence (file) |
|---|---|---|---|
| ODE solving, least squares, multistart | SciPy `solve_ivp`, `least_squares` | **Used** | `design_sim.py`, `study3m.py`, `p1b_shared.py` |
| Amortised NPE | `sbi` toolkit ([Boelts et al., arXiv:2411.17337](https://arxiv.org/html/2411.17337v2)) | **Home-made** (Gaussian, then MDN, then design-conditioned MDN) | `study2_npe.py`, `study2b_mdn.py`, `study2c_train.py` |
| Flow-based estimator ablation; sequential/truncated NPE | `sbi` | **Missing** | code search |
| Ensembles, conservative NPE, post-training recalibration | [Hermans et al. 2022, TMLR](https://arxiv.org/abs/2110.06581) | **Missing** | 2c 95% coverages all below nominal (z −2.6 to −5.3) |
| SBC ranks and coverage | [Talts 2018](https://arxiv.org/abs/1804.06788); `sbi` diagnostics | **Home-made** (uneven bins, erratum 7) | `sbc()` in three files |
| TARP, ECDF-band SBC, log-likelihood test quantity, contraction | `sbi`; [Modrák 2023](https://arxiv.org/abs/2211.02383) | **Missing** | code search finds no `tarp`, `ecdf` or `contraction` |
| C2ST against reference | [sbibm, Lueckmann 2021](https://ar5iv.labs.arxiv.org/html/2101.04653) | **Home-made** (first version leaked) | `study2c_secondary.py`, `study2c_posthoc.py` |
| ABC baseline; simulation-budget curve | sbibm, `sbi` | **Missing** | code search |
| Misspecification detection | `sbi` unconditional-density and MMD tests | **Home-made substitute**; network scores at chance after critique | `study2c_secondary.py`, `study2d_trust_P1_*.py` |
| Misspecification-robust inference | [RNPE, Ward et al. 2022](https://arxiv.org/html/2210.06564); [Kelly et al. 2025 review](https://arxiv.org/abs/2503.12315) | **Missing** | code search |
| Censored likelihood for near-zero readings | standard censoring | **Missing** (zeros treated as exact) | README, 2c "Honest verdict" |
| Reference MCMC | Stan / NumPyro NUTS; emcee | **Home-made** stretch move, classic split R-hat, stuck walkers | `study2c_test.py`, `hass_multistate/ms.py` |
| Hierarchical HMC/NUTS | CmdStanPy, NumPyro, Pyro | **Home-made**; 3b FAILED 1/20; 3c drafted | `study3b.py`, `study3c.py` |
| R-hat, ESS, E-BFMI, PSIS | ArviZ ([search-level](https://arviz.readthedocs.io/en/latest/api/diagnostics.html)) | **Home-made** R-hat/ESS/PSIS; **missing** E-BFMI | `study3b.py diagnose()`, `study2c_recheck.py` |
| Emulator with uncertainty | GP or deep ensemble | **Missing** (deterministic MLP, RMSE gate only) | `study3_hier.py`, `study3b.py` |
| Identifiability (profile, Hessian, structural) | [Raue 2009](https://pubmed.ncbi.nlm.nih.gov/19505944) | **Missing** | code search |
| Sparse symbolic regression with ensembling | PySINDy / [E-SINDy, Fasel et al.](https://arxiv.org/abs/2111.10992) | **Home-made** single-threshold STLSQ; unstable; law withdrawn | `study1_ude.py stlsq()` |
| GP baseline | GPyTorch, scikit-learn | **Home-made** | `p0_scorecard.py gp_fit` |
| CRPS, interval score | `scoringrules` | **Home-made** (correct formulas, not cross-checked) | `p0_scorecard.py` |
| Conformal intervals with a guarantee | jackknife+ / CV+ ([Barber et al.](https://ar5iv.labs.arxiv.org/html/1905.02928)) | **Home-made substitute**: plain jackknife, no guarantee | `p0_scorecard.py conformal_q` |

Some home-made code can stay if it is cross-checked against a reference implementation once. Feed the saved 3b chains to ArviZ's `rhat` and `ess`, and the saved log-weights to ArviZ's PSIS. Rerun the frozen 2b/2c networks through `sbi`'s SBC, TARP and expected-coverage tools, labelled post hoc. That turns "home-made" into "home-made, verified", which reviewers generally accept for diagnostics. It does not work for the *primary sampler* of a study whose predecessor failed validation.

## Ten barrels cannot show parity, only fail to show a difference

The scoring choices themselves are standard. The interval score with its 2/α miss penalty, CRPS and PIT histograms follow the forecasting literature ([Bracher et al. 2021](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008618)). Scoring log(efflux + 0.01) preserves propriety, because the transform is applied before scoring ([Bosse et al. 2023](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011393)). Exact leave-one-barrel-out refits are also the right design. Importance-sampled shortcuts degrade when a whole group is left out ([Vehtari, Gelman & Gabry](https://ar5iv.labs.arxiv.org/html/1507.04544)). Leave-one-cluster-out CV is what estimates prediction for a *new* cluster ([Merkle et al. 2019](https://arxiv.org/abs/1802.04452)).

The problems are in what the numbers are allowed to mean.

### "No difference shown" is not "parity"

Equivalence testing (TOST) exists because a non-significant test is often misread as "no effect" ([Lakens 2017](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1177/1948550617697177&resultType=core&format=json); abstract only). In plain terms: "we did not detect a difference" is not the same as "there is no difference".

Applying TOST to Study 3m's headline (mechanistic 4.55 vs conformal GP 4.36 on the 90% interval score; difference +0.24, 95% CI −1.10 to 1.59) gives a 90% CI of about **−0.85 to 1.33**. So equivalence could be declared only for a margin of at least 1.33 interval-score units, **about 31% of the GP's score**. Study 3i's spread implies a minimum detectable effect of about **2.3 units (roughly half the baseline score)** at 80% power. An equivalence claim within a 10% margin would need about **155 barrels**; a 20% margin about 40; a 30% margin about 18. These are hand calculations in the evaluation notes from README values. They are a data limit, not something statistics can fix. The honest Study 3m wording is "inconclusive: the interval spans ±30%". Every future protocol should pre-register a smallest effect of interest, then report the 90% CI, TOST and the minimum detectable effect, using four labels: better, worse, equivalent within ±Δ, or inconclusive.

### The "conformal" intervals carry no guarantee

Split conformal prediction guarantees coverage only when the calibration and test points are exchangeable, meaning interchangeable in their statistical behaviour ([Angelopoulos & Bates](https://ar5iv.labs.arxiv.org/html/2107.07511)). The project's construction is a full-data GP mean plus a quantile of pooled leave-one-barrel-out residuals. Barber et al. show that this plain jackknife "does not have any universal theoretical guarantees", while jackknife+ and CV+ do ([Barber et al.](https://ar5iv.labs.arxiv.org/html/1905.02928)). The README's own erratum says the same.

The unit is also wrong. The quantile is computed over about 53 *readings*, but the exchangeable units are barrels. With 9 calibration barrels, the coverage you actually get on new barrels is spread like Beta(9, 1): its **5th percentile is about 0.72**. So the observed 0.88–0.95 coverage is not evidence of calibration. A guaranteed 95% interval is impossible, because ⌈0.95 × 10⌉ = 10 exceeds the 9 barrels available. Group-level methods exist for exactly this case ([Dunn, Wasserman & Ramdas](https://arxiv.org/abs/1809.07441); abstract only).

The fixes, cheapest first:

1. Rename the intervals "LOGO-CV recalibrated (jackknife-style, no finite-sample guarantee)".
2. Report coverage per barrel and per temperature.
3. Add a barrel-level jackknife+ using one score per barrel; this reuses the existing nested fits.
4. Quote the Beta(9, 1) band next to every coverage number.

### Smaller evaluation gaps

Each of these costs minutes to hours:

- **One interval level carries the headline.** Conformal forecasters get "CRPS n/a". The 11-level weighted interval score can be computed for every forecaster and approximates the CRPS ([Bracher et al. 2021](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008618)).
- **The 0.01 offset is unjustified.** Bosse et al. show that offsets change rankings and recommend plotting several values ([Bosse et al. 2023](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1011393)). Report a ∈ {0.001, 0.01, 0.1} and the natural scale.
- **The P0 cluster bootstrap over 10 barrels is the weakest paired method.** Keep the 9-df t-interval as primary, add the exact 1,024-pattern sign-flip test, and demote the bootstrap to descriptive.
- **Two cheap reference forecasters are missing.** One is a temperature-matched mean-curve climatology; the other is a pooled climatology. The published-parameter forecaster is partly in-sample and belongs in a "reference" row, not among the baselines.
- **Leave-one-barrel-out mixes interpolation and extrapolation.** A leave-one-temperature-out split (3 folds) is the explicit extrapolation test ([Roberts et al. 2017](https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf); search summary).
- **P0, 3i and 3m re-score one question on the same barrels.** Show them as one specification curve rather than picking the leak-free version.

## The literature's future-work list is half answered

Gwanpua et al. 2018 name the model's next steps. Parameters like fclim,0 (the fruit's starting "readiness to ripen"), F0 and Hue0 "will constitute the key stochastic variables" from batch to batch. The "next progression" is identifying which parameters are fixed across fruit, using fruit from many regions and maturities. The model could then design ripening protocols and, via Eq. 14, ventilation (Gwanpua, Qian & East 2018, doi:10.1016/j.postharvbio.2017.10.002; local verified copy `papers/ethylene_modeling/Gwanpua_2018_Hass_Ethylene_Model.pdf`).

This makes Study 3c matter scientifically, not just technically. **A converged hierarchy that reports the between-barrel spread τ for each parameter directly answers Gwanpua's "which parameters are fixed?" question.** It also suggests a simpler first model: fclim0 per barrel, everything else shared. That matches the authors' own hypothesis and is far easier to sample.

| # | Future-work item (source) | Status | Evidence |
|---|---|---|---|
| F1 | Batch-specific stochastic fclim0 (Gwanpua 2018 §4.4) | **Partly** | Per-barrel posteriors in 2b; population model never converged (3, 3b) |
| F2 | Identify fixed vs batch-specific parameters across regions and maturities (Gwanpua §4.4) | **Partly** | Eaks 1978/1983 as a second lab; no per-parameter τ yet |
| F3 | Link batch parameters to harvest markers such as dry matter (Gwanpua §4.4) | **Not** | No covariates in the data |
| F4 | Use the model to design ripening protocols and ventilation (Gwanpua conclusion) | **Not** | Eq. 14 used only for forecasting (`study3m.py`) |
| F5 | Physics model trains cheap ML ([Defraeye et al. 2021](https://doi.org/10.1016/j.tifs.2021.01.025)) | **Addressed** | 120k/250k simulation banks; 2b/2c networks |
| F6 | No "un-validated twins"; external validation (Defraeye 2021; [Xiong et al. 2026](https://doi.org/10.1016/j.tifs.2026.105824)) | **Addressed** (negative) | 2c frozen external test NOT MET |
| F7 | Standardised uncertainty reporting ([Jayavigneshwaran & Dishri 2026](https://doi.org/10.3389/fsufs.2026.1932749)) | **Addressed** for Study 3 line; **not** for Studies 1/2b | `p0_scorecard.py` |
| F8 | Extrapolation beyond time: temperature, treatment, lab ([Guo et al. 2026](https://doi.org/10.1016/j.postharvbio.2025.114103)) | **Addressed** (failures reported) | Study 1 held-out treatment; P1b 35–40 °C; 2c |
| F9 | Variable temperature histories ([Ma, Turan & Schutyser 2025](https://doi.org/10.26434/chemrxiv-2025-t2r5k)) | **Partly**; data now spent | Eaks 1983 stepped series used once |
| F10 | Cross-cultivar transfer protocol (Jayavigneshwaran 2026) | **Partly** | Tomato leave-one-lab-out on branch `ailsa-craig-tomato`; no held-out-temperature tomato test |
| F11 | Pre-climacteric state needs more than one variable ([van der Sman et al.](https://doi.org/10.1016/j.postharvbio.2025.113898)) | **Not** | Single fclim0 everywhere |
| F12 | Conservative SBI: new objectives, ensembles, post-training calibration ([Hermans 2022 §4](https://arxiv.org/abs/2110.06581)) | **Not** | None in `study2*` files |
| F13 | Complement coverage with information gain or C2ST (Hermans 2022) | **Partly** | C2ST post hoc; no contraction |
| F14 | Report across simulation budgets; avoid median-distance metrics ([Lueckmann 2021](https://ar5iv.labs.arxiv.org/html/2101.04653)) | **Partly** | "Medians within 0.3" still the 2b/2c rule |
| F15 | Realistic misspecified tasks; other SBI algorithms; unknown error model ([Ward et al. RNPE](https://arxiv.org/html/2210.06564)) | **Partly** (detection only) | Eaks used as known failures in P1/P1b |
| F16 | Error-model / nuisance expansion for misspecification ([Kelly et al. 2025](https://arxiv.org/abs/2503.12315)) | **Not** | No nuisance terms in `design_sim.py` |
| F17 | Identifiability before discovery claims (Rackauckas 2020; Philipps 2025) | **Partly** (descriptive) | Erratum 4 condition number; no profile or Hessian |
| F18 | Ensemble / inclusion-probability model discovery ([Fasel et al.](https://arxiv.org/abs/2111.10992)) | **Not** | Single-fit `stlsq` |
| F19 | Constrained discrepancy; probabilistic parts inside hybrids; validity regions ([Bradley et al. 2022 §7](https://par.nsf.gov/servlets/purl/10401237)) | **Partly** (validity region only) | 2c trust radius: 1 of 5 series inside, and it failed |

Two items are real contributions to the literature rather than gaps.

1. **A useful negative for the twin literature.** The 2c result, a network that passed simulation-based calibration and then missed a new lab by about 1.3 on log kdiff_ref, directly answers Defraeye's "un-validated twin" warning.
2. **A validity region that did not mean correct.** The trust-radius finding, where the only series inside the validity region still failed, is new evidence for Bradley's validity-region question.

The cheapest unaddressed item is Hermans' post-training recalibration. It replaces the 95% region with the level that actually achieved 95% coverage in held-out simulations, and needs only saved 2c simulations. The most publishable is RNPE's call for "a larger set of realistic misspecified tasks": Eaks 1978/1983 are exactly that.

## Evidence supports exploratory and negative claims, not confirmation

A test on data already seen is postdiction. Nosek et al. warn that "Mistaking postdiction as prediction underestimates the uncertainty of outcomes". They accept a preregistered test on data "no one has observed" as the clean confirmatory route ([Nosek et al. 2018, PNAS](https://pmc.ncbi.nlm.nih.gov/articles/PMC5856500/)).

By that standard, **no Hass result is confirmatory**:

- The 10 barrels come from one study and one harvest (NZ 2017) at 5, 10 and 20 °C, and have been analysed about 15 times.
- Eaks 1978 and 1983 are external but were viewed in an earlier phase.
- The AI agents have seen every data set. For this project, "unseen" in practice means "obtained after the protocol hash".

A claim ladder keeps wording honest:

| Rung | Example | Wording |
|---|---|---|
| Preregistered check on previously viewed external data | 2c on Eaks 1983, P1 | "a preregistered check on published data we had viewed; not confirmatory" |
| Fold-honest within-study evaluation | Leave-one-barrel-out; tomato leave-one-lab-out | "out-of-sample within one study, n = 10 barrels" |
| Post hoc | P0, 3i, 3m | "hypothesis-generating" |
| Calibration only | Fits to all barrels | "the model can reproduce", never "validated" |

Defensible now:

- "A design-conditioned NPE that passed simulation-based calibration was miscalibrated on an unseen lab's Hass data in a preregistered test."
- "With 10 barrels, mechanistic forecasters were not shown to differ from a conformal-style GP."
- The P1b out-of-domain flag at 35–40 °C, labelled exploratory.
- For tomato: "the Gwanpua structure, refit for Ailsa Craig, reproduces ethylene curves across labs under leave-one-lab-out". This is cross-lab on one cultivar at 20–25 °C, so temperature transfer is untested.

Not defensible: "validated", "generalises across harvests", any per-fruit claim from barrel data, and any temperature-term claim from Eaks at 35–40 °C. Study 1's README row still says **"Met"**, even though its symbolic-law condition was never validly evaluated. The pass 1 relabel has not been applied.

### The digitised data need a human check

Published validation studies show that human coders using WebPlotDigitizer-type tools agree very closely on point values: inter-coder r of about 0.999 in the studies summarised by Aydin & Yassikaya. But agreement on *derived* quantities fell to r = 0.81–0.95 ([Aydin & Yassikaya, PMC8894524](https://pmc.ncbi.nlm.nih.gov/articles/PMC8894524)). Burda et al. advise sensitivity analyses for figure-derived data ([Burda et al. 2017](https://pubmed.ncbi.nlm.nih.gov/28268241); abstract via search).

The project's Eaks 1978 A/B digitisation (mean |A−B| 1.5 µL/kg/h) is small against the signal, but both digitisers are AI agents. That falls outside the validation literature and inside ISEF's "never acceptable" AI data-collection rule. The fixes are:

- the student digitises a blind 20–30% subset by hand and reports agreement;
- refit on A alone and on B alone;
- treat readings below the scan floor (about ±2–3 µL/kg/h) as left-censored rather than exact;
- report source errors separately. For example, Eaks' Fig. 2 and Fig. 3 disagree on the 35 °C peak (about 32 vs about 15).

### What new (or newly opened) data could buy

Repository searches found **no new primary Hass ethylene time series**. The best lead is **Castellanos et al. 2016**: Hass ethylene and respiration at 6, 10, 17 and 24 °C, from a different country and lab ([Crossref record](https://api.crossref.org/works?filter=doi:10.1080/10942912.2016.1160921); full text not yet opened). If its figures hold daily data, it gives a temperature-and-lab holdout inside Gwanpua's range. The protocol must be hashed **before** anyone, human or AI, opens the figures.

The other route is asking authors for raw data. Forecasts would be frozen and hashed first, then the files requested from the Massey group, Castellanos/Herrera or Ruiz-Aracil. That is the closest thing to confirmation without experiments. Sending such a request is a message on the student's behalf and needs the student's explicit OK.

A recent cluster of Zenodo records (3–6 Dec 2026) retelling Hass studies looks like secondary re-narration of unclear authorship, and should not be cited as data. Some things only new measurements can fix:

- between-harvest variance;
- per-fruit variability;
- Eaks' unstated gas-volume conventions;
- multi-temperature Ailsa Craig ethylene series;
- a fully prospective confirmatory test.

## Study 3c: fix the bug, diagnose, then sample centred with an established tool

**Recommendation: do not hash Study 3c as drafted.** The drafted protocol says it "changes ONLY the sampler". The evidence says the sampler is not the only problem, and the code it would freeze contains the counting bug above.

### What the smoke test shows

The pre-hash smoke test ran one chain per form, with 300 warm-up and 100 sampling iterations, on one DEV synthetic data set whose true σ is 0.331 ([smoke_pre_hash.txt](../model/hass_direct_ml/results_study3c/smoke_pre_hash.txt)). Some terms first:

- **NUTS** (No-U-Turn Sampler) moves through parameter space in small "leapfrog" steps.
- **Tree depth** measures how many steps each iteration takes: depth 10 means 1,023 steps, the cap.
- The **centred** form samples each barrel's parameters directly around the population mean.
- The **non-centred** form samples standardised offsets z and rebuilds θ_b = μ + τ·z_b.

After warm-up:

- the **non-centred** form stayed at depth 10 on every logged iteration, with step size 0.0052, taking 1,976 s;
- the **centred** form settled at step size 0.046, **about 9 times larger**, and depth 6–8 (127–383 steps), taking 1,285 s.

The Stan User's Guide says "when there is a lot of data, the centered parameterization is more efficient", and that sticking "almost always indicates the need to reparameterize" ([Stan User's Guide, efficiency tuning](https://mc-stan.org/docs/stan-users-guide/efficiency-tuning.html)). So the smoke result suggests that each barrel's readings pin its parameters down well enough for the centred form. That is the opposite of the usual "few data per group" story, which is worth knowing.

It is weak evidence: one data set, one chain, 100 sampling iterations, and summary lines distorted by the bug. It may also reflect this data set's particular τ. Tree-depth saturation is an efficiency warning, not a validity failure ([CmdStan diagnose](https://mc-stan.org/docs/cmdstan-guide/diagnose_utility.html)). Even so, the result matters for the protocol, because its phase-1 rule freezes the *first* candidate that passes, and C1 (non-centred) is tried first.

### What it costs

From the smoke timings: about 4.8 ms per gradient, so about 4.9 s per non-centred iteration. A full chain of 3,500 iterations then costs about **4.8 h non-centred** versus roughly **0.9–2 h centred**.

With 14 chains in parallel:

- the drafted order costs about **24 h** if C1 fails and C2 is chosen;
- it costs about **53 h** if C1 scrapes through and freezes the slow form;
- putting the centred form first costs about **14 h**.

These are hand estimates from one smoke test. The project STATUS also says heavy jobs should run one at a time ("about 1 GB free"), so fewer parallel chains, and longer wall-clock times, are likely.

### The sequence to follow before hashing

| Step | What to do | Why | Laptop cost |
|---|---|---|---|
| 1 | Fix the `nuts_chain` append bug; add a forced-divergence unit test; re-run the smoke test and correct the protocol's `written_before` text (it says "a 250-iteration chain"; the smoke run was 300 + 100 iterations, two forms) | The divergence rule is currently impossible to fail | Minutes, plus about 1 h re-smoke |
| 2 | Diagnose on DEV/synthetic data only: per-barrel profile likelihoods on the emulator, 30–50-start MAP with Hessian spectrum, prior predictive check, share of mass at the ±3 barrier | Folk theorem; Raue 2009; Wieland 2021 | 0.5–1 day of work, under 1 h CPU |
| 3 | Declare model fixes: σ² + 0.0168² in the likelihood, a σ floor near the emulator error, and a smooth bounded transform instead of the quadratic barrier (curvature 400) | The emulator is not exact; the barrier is a stiff wall | Hours |
| 4 | Change phase 1: put centred first, add a mixed-centring candidate if step 2 shows weakly identified components, and pick among passing candidates by minimum ESS per second, fixed in advance; disclose the smoke DEV set as seen | Choosing sampler settings on synthetic DEV data is legitimate, because it changes efficiency, not the target posterior | Saves about 10–40 h |
| 5 | Use an established sampler: Pyro `potential_fn` (lowest install risk, reuses the emulator) or NumPyro with a JAX port of the MLP (about 20 lines plus an equality test). Optionally, a CmdStanPy exact-ODE run on one data set as a gold-standard cross-check | Removes "is your sampler correct?" | 0.5–2 days; needs the student's install approval |
| 6 | If no install is approved: keep `study3c.py`, add a posteriordb eight-schools reference check, SBC rank histograms with the joint log-likelihood test quantity, E-BFMI, post-warm-up-only depth fractions, and an ArviZ cross-check of R-hat and ESS | Minimum validation reviewers expect of a custom sampler | About 1 day plus 15–130 h CPU |
| 7 | Generate some validation sets from the exact ODE, or label phase 2 "emulator-posterior validation only"; do not call it SBC | Emulator-generated validation never sees emulator error | Hours |
| 8 | Report the τ posterior per parameter as a named estimand; give primary B four-way TOST labels with a pre-set margin | τ answers Gwanpua's question; MAE cannot reward pooling | None |

Steps 3 and 4 change the model, so Study 3c becomes "model plus sampler", not "sampler only". The protocol's `why` field must say so. Study 3b stays FAILED regardless.

If step 2 shows that Vmax, kdiff_ref or kclim_ref are weakly identified per barrel, the scientifically motivated alternative is a reduced hierarchy: fclim0 per barrel, the rest shared. It must be a separately labelled study, not a silent swap.

Installing a package needs the student's go-ahead. If approved, the lowest-risk route records the installed PyTorch version first, then pins it:

```powershell
& "D:\Connor's_Drive\Codex_Editing\.venv_dl\Scripts\python.exe" -c "import torch; print(torch.__version__)"
& "D:\Connor's_Drive\Codex_Editing\.venv_dl\Scripts\python.exe" -m pip install pyro-ppl "torch==<version printed above>"
```

## Twenty gaps ranked, and eight that make the current claims defensible

Severity: **B** = blocks peer review, **W** = weakens, **C** = cosmetic. "New data?" means data the team has not seen.

| Rank | Gap | Sev. | Concrete fix | Affects | Laptop cost | New data? |
|---|---|---|---|---|---|---|
| 1 | Divergences never counted in production; per-chain diagnostics empty | B | Move two appends into the sampling branch; unit test | `study3c.py` | Minutes | No |
| 2 | Home-made primary samplers after two convergence failures | B | Established NUTS (Pyro/NumPyro/Stan), or posteriordb + SBC + ArviZ validation | 3, 3b, 3c; 2b/2c references | 0.5–4 days; 14–130 h CPU | No |
| 3 | Non-convergence treated as a sampler problem; no identifiability analysis | B | Profiles, multistart MAP, prior predictive before 3c | 3c, Study 1 | Under 1 h CPU | No |
| 4 | Emulator error left out of the likelihood; validation data from the emulator | B | σ² + s_em², σ floor, exact-ODE validation sets | 3b, 3c | Hours | No |
| 5 | No programme ledger; no declared confirmatory family | B | "Looks" table with dates and hashes; declare Hass barrel work exploratory | All | None | No |
| 6 | No prior-knowledge or data-access record | B | Annex per protocol (van den Akker Q8/Q17/Q18), including AI agents; retrospective table labelled as such | All protocols | None | No |
| 7 | "No difference" read as parity | B | Pre-set margin, TOST, MDE, four-way labels; relabel 3m "inconclusive (±30%)" | P0, 3i, 3m, 3c | Minutes | No |
| 8 | "Conformal" intervals with no guarantee; reading-level n | B | Rename; barrel-level jackknife+; Beta(9, 1) band | P0, 3i, 3m | Minutes–hours | No |
| 9 | No Methods-level AI disclosure; AI critiques called independent; no human review | B | AI Methods paragraph and contribution table; rename "AI adversarial audit"; one human code rerun and methods review | All | None (needs a person) | No |
| 10 | No reproduction package | B | `reproduce_all` script, pinned environment, compute log including failed runs, Zenodo DOI | `model/hass_direct_ml/` | Hours | No |
| 11 | No untouched external holdout | B for confirmatory claims | Castellanos 2016 holdout, hashed before opening; author raw-data request (student's OK) | New study | Days | **Yes** |
| 12 | Study 1 still labelled "Met" | W | Relabel "conditions 1–2 met; condition 3 not validly evaluable" | README, SUMMARY | None | No |
| 13 | Home-made SBI diagnostics not cross-checked | W | Rerun frozen 2b/2c networks through `sbi` SBC, TARP, coverage, contraction; post hoc | 2b, 2c | Hours; install | No |
| 14 | Missing climatology baselines; published parameters treated as a baseline | W | Temperature-matched and pooled mean curves; move F6 to a reference row | P0, 3m, 3c | Low | No |
| 15 | Single interval level; unjustified offset; clustered coverage | W | 11-level WIS for all; offset sensitivity; per-barrel coverage/PIT | P0, 3i, 3m | Low | No |
| 16 | No extrapolation split | W | Leave-one-temperature-out; stratify T10/T11 | Study 3 line | Medium | No |
| 17 | Bayesian reporting incomplete | W | Prior predictive figure, prior sensitivity, per-parameter R-hat/ESS tables, E-BFMI | 2b, 2c, 3c | Low | No |
| 18 | AI-only digitisation; near-zero readings treated as exact | W | Student blind subset; A-only/B-only refits; left-censoring | Eaks 1978/1983; tomato | Hours (student time) | No |
| 19 | Hash timestamps only in a private repo | W | OSF or Zenodo registration of future protocols before scoring | Future studies | None | No |
| 20 | No constraints-on-generality statement; TRIPOD+AI/NeurIPS statements; p-values in post hoc work | C | One paragraph each | Manuscript | None | No |

### Minimum path to research-grade

Ranks 1, 5, 6, 7, 8, 9, 10 and 12 make **the claims the project already has** defensible as an honest exploratory paper. None of them needs new data or new compute beyond minutes. Together they come to a few days of writing and checking, plus one human reviewer.

Ranks 2, 3 and 4 are required **only if Study 3c (or any hierarchical result) is to be reported as a finding**. Without them, Study 3c should not run.

Everything else is a nice-to-have. That includes the `sbi` re-diagnosis, the extra baselines, WIS, leave-one-temperature-out, the digitisation checks, robust and conservative SBI, E-SINDy, and the Castellanos holdout. Each strengthens the paper, but none is needed to make its current, modest claims honest. The Castellanos holdout and author-data requests are the only routes to a confirmatory claim.

## Conclusion

The pattern across the studies is consistent. The project designs its *tests* to research standard and its *tools* from scratch, and the tools are where it breaks. Two samplers failed to converge. A C2ST leaked. A NaN was read as "no misfit". Now a divergence counter only counts when progress printing is on. None of these is a scientific error, but each is the kind of thing a library would have caught. This shifts the strategic question. The project does not need more methods. It needs fewer hand-written ones, and wording that admits what 10 barrels from one harvest can say: with this data, "inconclusive within ±30%" is the strongest honest statement about mechanism versus ML.

The smoke test turns Study 3c from a gamble into a decision. A centred, established-library sampler with an inflated likelihood is likely to run in about a day of CPU. Its most valuable output would not be a forecast score. It would be the per-parameter between-barrel spread τ, which is the quantity Gwanpua's own paper names as the model's next step. A converged τ, even an exploratory one, would be the project's first positive contribution to the avocado ripening literature rather than to its methods. Getting there costs less than the studies already run.
