# Small patches target the model's known failures

The best small add-ons for the Gwanpua 2018 Hass model are **not neural networks**. They are tiny learned pieces placed exactly where the model is already known to fail. Two stand out. The first is a **partially pooled "biological age"** (fclim0) for each barrel, learned from the data with the other rates shared; postharvest science already uses this idea to explain about 80–95% of batch variation. The second is a **two-parameter high-temperature "switch-off" on ethylene synthesis**, aimed at the 35–40 °C failure, where the current Arrhenius-only model predicts a day-1 climacteric that Eaks never saw. Two near-free additions sit behind them: an **equal-weight blend of the mechanistic and GP forecasts**, which can be scored in seconds from files already saved, and **adding the emulator's own error to the likelihood**. For speed, the honest answer is "measure first". Today's check showed that the suspected finite-difference Jacobian bug **is not present**, so exact gradients now buy speed (about 1.2–2.5x), not accuracy. The cheapest real speed-ups are solver settings, batching the 10 barrels into one solve, and parallel multistart. A documented search found **no published ML or GP correction to the ethylene-production term or to the temperature response of any ethylene ODE**, so each of the top add-ons is new for this model. The data set the limit on what can be shown. With 10 barrels a gain needs to be about **21% of the GP's score** before it can be detected, so a "slight" gain can only be reported as an estimate with an interval, never as proof. On Track B, today's measurements closed two items. ArviZ agrees with the home-made R-hat, ESS and PSIS, and the Jacobian is sound. Pyro is installed. What still blocks a reportable Study 3c is the running identifiability check (3c-D), a Pyro sampler wrapper, and the emulator-variance change. Everything else is hours of scoring and wording, plus four tasks only a person can do. No earlier verdict changes.

All text and code in this project, including this report, is AI-written (Claude). Every new study below needs its own hashed protocol with kill rules before it is scored. Earlier verdicts stay exactly as reported: Study 3b FAILED, Study 2c NOT MET, and Studies 3i/3m INCONCLUSIVE. Sources in brackets carry a verification level: **[full]** means the full text was read; **[abstract]** means only the abstract or landing page; **[snippet]** means only a search result, which must be opened before it goes in a manuscript. **[local]** means a project file.

## Today's measurements close two worries and sharpen a third

Three results from 8 Dec 2026 change the plan, so they come first.

**The home-made diagnostics are now "home-made, verified".** pyro-ppl 1.9.2 and arviz 1.3.0 were installed **add-only** into `.venv_dl`, and every earlier pin stayed the same ([requirements_direct_ml_ppl.txt](../model/hass_direct_ml/requirements_direct_ml_ppl.txt) [local]). The cross-check fed the same draws to both the project's code and ArviZ's array-level functions, with these results ([arviz_crosscheck.json](../model/hass_direct_ml/results_equivalence/arviz_crosscheck.json) [local]):

- **Rank-normalised R-hat matched to machine precision** (largest difference 1.1e-15) on 100 parameters of the Study 2c reference draws.
- Bulk ESS agreed within 1.4%.
- There were **0 verdict disagreements**.
- Classic split R-hat matched to 3e-6.
- On synthetic test chains, including deliberately broken ones (one chain apart, R-hat 1.52), both tools gave the same values.
- **PSIS k-hat matched ArviZ within 0.003** on five Eaks 1983 series. That includes the "2 wk 0 °C" reference behind Study 2c's recheck: home-made −0.191, ArviZ −0.191.
- PSIS k-hat also recovered known Pareto tails (true k = 0.2, 0.5, 0.7, 1.0 gave about 0.20, 0.51, 0.70, 0.97).

One practical trap is now documented. **ArviZ 1.x `psislw` expects the leave-one-out log-likelihood, which is the *negated* log importance ratio.** Passing raw log ratios silently gives wrong weights. This closes the R-hat/ESS/PSIS half of pass 3's gap 13. E-BFMI and the `sbi` checks are still open.

**The finite-difference Jacobian is fine.** A pass-4 note predicted that SciPy's default 2-point step (about 1.5e-8) on an ODE solved at rtol 1e-7 would give noisy derivatives. That is a known failure mode for ODE fitting: Raue et al. found that finite-difference gradients showed "significant numerical instabilities", and that sensitivity equations were about 10x faster on their models ([Raue et al. 2013, PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0074335) [full]). The measurement says otherwise for this model ([fd_jacobian_check.md](../model/hass_direct_ml/results_equivalence/fd_jacobian_check.md) [local]):

- the Jacobian column norms stay flat across steps from 1.5e-8 to 1e-3, at 4.84, 0.35, 7.38 and 3.04;
- a fit with the default step and one with step 1e-4 reach the same cost (0.093309 vs 0.093310), with θ within 0.005.

**So the Study 3m refits and the 3c-D profiles stand, and "exact gradients" moves from an accuracy fix to a speed option.**

**One parameter barely moves the output.** In that same check, the **log kdiff_ref column is about 20x smaller** than the other three (0.35 against 3–7). kdiff_ref is the gas-diffusion rate. A small column means that changing kdiff_ref barely changes a single barrel's readings, which is an early sign that one barrel cannot pin it down. Two cautions apply. A column norm measures *sensitivity*, not identifiability, which also depends on how parameters trade off. And it comes from one synthetic design at one θ. The 3c-D diagnostic, still running ([protocol](../model/hass_direct_ml/protocol_3c_diagnostics.json) [local]), will test this properly with per-barrel profile likelihoods and a 20-start multistart.

There is a suggestive link, offered as a hypothesis only. Study 2c's frozen network missed the unseen Eaks lab mainly on **log kdiff_ref, by about 1.3**. A parameter the data barely constrain is exactly where a network trained on simulations can drift without any penalty. The Study 2c verdict stays NOT MET either way. If 3c-D confirms the weakness, it argues for the reduced hierarchy below: fclim0 per barrel, with kdiff_ref shared.

## Past models succeeded with one batch latent and failed above 30 °C

The literature points to the same two weak spots the project has already found.

### Nobody has extended the Gwanpua ethylene model or put ML on its ethylene term

OpenAlex lists **36 works citing Gwanpua, Qian & East 2018**. None of them, judged from titles and abstracts, extends the ethylene ODE above 25 °C or adds a batch layer to it ([OpenAlex citing-works query](https://api.openalex.org/works?filter=cites:W2762835097&per-page=60) [abstract-level metadata]). The descendants went three ways:

- **Chilean Hass softening models** that keep generic rates plus a batch- or fruit-specific starting state;
- **packaging and logistics mass balances** that extend Eq. 14. Sonawane et al. used one to choose perforation sizes for avocado packs at 5–25 °C ([Sonawane et al. 2023](https://doi.org/10.1016/j.postharvbio.2023.112734) [abstract]);
- **SciML reuse.**

The SciML papers target firmness and quality, never ethylene production:

- Guo et al. report that building kinetic knowledge into a neural network "improves predictive accuracy and temporal extrapolation" for tomato visual quality ([Guo et al., PBT 114103](https://doi.org/10.1016/j.postharvbio.2025.114103) [abstract]);
- van der Sman et al. fit a physics-informed network to avocado *firmness* across cultivars ([van der Sman et al. 2025](https://doi.org/10.1016/j.postharvbio.2025.113898) [abstract]).

Other ML on Hass estimates a hidden ripening state from sensors. Hyperspectral imaging predicted days-to-ripe for 316 Hass fruit with **RMSE 1.2 days** (PLSR, R² 0.76) ([Han et al. 2023](https://doi.org/10.1007/s11119-023-10022-y) [abstract]). That is a useful yardstick for any barrel-level timing forecast.

Searches for ML, GP or PINN models of the *ethylene-production term* or its *temperature response* found nothing ("machine learning prediction ethylene production fruit ripening", "physics-informed neural network fruit ripening ethylene", "hybrid model ethylene fruit neural network mechanistic", "Bayesian MCMC calibration fruit ripening model ethylene", plus web variants). This is a "not found" from open indexes without Scopus or Web of Science access. It is not proof of absence.

### Batch variation: generic rates plus one starting-state parameter explain about 90%

The most consistent result in postharvest modelling is that **rates can be shared while one starting-state parameter varies by batch**:

- **Granny Smith apples:** a per-fruit "biological shift factor" with shared kinetic rates explained **over 95% of variance in 3,211 colour observations** ([Tijskens et al. 2008, WUR record](https://research.wur.nl/en/publications/biological-varience-in-the-colour-of-granny-smith-apples-modellin) [abstract]).
- **Mango ethylene:** a per-fruit time shift, built from optical measurements, explained **80% of the variation in ethylene production across 16 fruit**. A weaker one-wavelength version explained only 49–61% ([Eccher Zerbini et al., manuscript PDF](https://re.public.polimi.it/bitstream/11311/930968/2/POSTEC-D-14-00427_2.pdf) [full]).
- **Cucumber:** with six batches, about the project's size, batch keeping quality was predicted from initial colour alone with R²adj about 94% ([Schouten et al. 2002](https://research.wur.nl/en/publications/predicting-keeping-quality-of-batches-of-numbers-of-cucumber-frui) [abstract]). An unpublished 2015 thesis could not reproduce this ([AGRIS record](https://agris.fao.org/search/en/records/65dfc77d63b8185d9caedb27) [snippet]).

**For Hass itself**, the Chilean model treats most parameters as generic and only initial firmness and initial enzyme as fruit-specific. Across 24 batches it explained **87.6% of variance at batch level and 93.5% at fruit level** ([Hernández et al. 2021](https://doi.org/10.1016/j.postharvbio.2020.111457) [abstract]). A follow-up collapsed those two into **one** latent "age" parameter and still explained **89%** ([Pedreschi et al. 2024](https://doi.org/10.17660/actahortic.2024.1386.6) [abstract]). The latent age also has biology behind it: 46 genes correlate with it ([Hernández et al. 2022](https://doi.org/10.1016/j.postharvbio.2021.111806) [abstract]).

Two cautions apply. van der Sman et al. argue that origin and harvest-time differences live in a pre-climacteric state that "cannot be described by a single state variable". Dry matter predicts oil content well but "does not correlate on a fruit-to-fruit basis with time to reach edible ripeness" ([Hernández et al. 2016 review](https://doi.org/10.1051/fruits/2016016) [abstract]).

**fclim0 is the project's version of that one latent age**, and Gwanpua's own §4.4 names it as the key batch-to-batch variable. That makes it the best-supported place for a small learned component.

### High temperature: ethylene production collapses, ethylene response survives

Eaks's 1978 Hass study found that maximum ethylene production fell, with "a significant decrease between 25° and 30°". Only traces appeared at 35 °C and none at 40 °C. Yet the respiratory climacteric still rose up to 35 °C, and exogenous ethylene or propylene still hastened ripening up to 35 °C. Fruit held at 40 °C for up to 2 days **resumed ripening at 20 °C** ([Eaks 1978](https://doi.org/10.21273/jashs.103.5.576) [abstract]).

Other studies place the block:

- In apple and mung-bean tissue at 35 °C, ACC (the ethylene precursor) piled up while ethylene output collapsed. So the **ACC → ethylene step (ACC oxidase) is the heat-sensitive one** ([Yu, Adams & Yang 1980](https://doi.org/10.1104/pp.66.2.286) [abstract]).
- In tomato at 38 °C, ACO messenger RNA "decreased dramatically during the heat treatment but recovered afterward" ([Lurie et al. 1996](https://doi.org/10.1104/pp.110.4.1207) [abstract]).

Read plainly: heat switches off the *factory* (synthesis), not the *receiver* (response), and the switch is reversible over short exposures.

No postharvest ethylene model with a high-temperature term was found. Searches included "Sharpe Schoolfield fruit ripening rate temperature" and "kinetic model ethylene production temperature above optimum deactivation term". Gwanpua's model stays Arrhenius-only, calibrated at 5–20 °C. Enzyme kinetics offers ready forms instead. A 2026 meta-analysis of 260 enzyme data sets found the **Inactivation Equilibrium Model (4 parameters) fits asymmetric temperature curves "significantly better"** than the 6-parameter two-state MMRT ([Silverstein 2026, ACS Catal.](https://doi.org/10.1021/acscatal.6c03810) [abstract]). It also warns that fitted activation terms trade off strongly, an identifiability warning that matters here.

## Six candidate add-ons, each pinned to one place in the model

Some plain-language terms first:

- **Plug-in point:** the exact line of the model or pipeline that changes.
- **Hardest baseline:** the strongest existing competitor the add-on must beat.
- **Detectable:** whether a real gain of that size could show up as more than noise with the data available.
- **The data:** 10 barrels at 5/10/20 °C with 4–7 readings each; Eaks 1983 (5 series, already viewed in Study 2c); Eaks 1978 (digitised, already viewed in P1b); and the Ailsa Craig tomato multi-lab set at 20–25 °C.
- **Exploratory:** any study on data already viewed must carry this label.

### A1. Partially pooled biological age (fclim0) — rank 1

| Field | Content |
|---|---|
| What it is | Each barrel gets its own starting climacteric fraction, drawn from a shared bell curve on the logit scale: logit fclim0_b ~ Normal(μ, σ²). Vmax, kdiff_ref and kclim_ref stay shared. For a new barrel, forecast either from the population mean (a pure forecast) or after updating fclim0_b from its first one or two readings (an "assimilation" forecast). Core idea: the biological shift factor ([Tijskens et al. 2008](https://research.wur.nl/en/publications/biological-varience-in-the-colour-of-granny-smith-apples-modellin)); for Hass, the single latent age ([Pedreschi et al. 2024](https://doi.org/10.17660/actahortic.2024.1386.6)). |
| Plug-in point | The initial condition `y0[1]` in `barrels.simulate` and `study3m.mb_simulate`. No equation changes. |
| Expected gain and evidence | 80–95% of variance explained in postharvest data sets (above). However, **no opened source reports a fold-honest gain over the parent model with tens of observations**. Expect a large gain only in peak timing for barrels whose readiness differs, and near zero elsewhere. |
| Novelty | The shift factor has been applied to ethylene only in a static logistic model (mango). No ethylene ODE with a learned or random initial climacteric state was found. Searches: "biological age Tijskens Hertog nonlinear mixed effects", "ethylene production model apple biological age random effect", plus the 36 Gwanpua citers. |
| Libraries, runtime, RAM | SciPy `least_squares` with a Gaussian penalty on each logit fclim0_b. This is a MAP mixed model in about 100 lines. Cost is 10 folds × multistart × about 70 ms per objective, i.e. minutes, using under 200 MB. A full Bayesian version is the "reduced hierarchy" for Study 3c, run with Pyro later. |
| Success rule | On leave-one-barrel-out, the paired per-reading log error, scored **only on readings after the assimilation window**, beats the shared-θ refit (F5m) by a preregistered margin; it is reported as an estimate with an interval. It must also be non-inferior to F4 (margin below). |
| Kill rule | The profile of σ is indistinguishable from 0; or 3c-D shows fclim0 not identified per barrel; or fclim0 sits on a ridge with kclim_ref. |
| Hardest baseline | F4: GP with leave-one-barrel-out recalibrated intervals (IS90 4.36). F5m is secondary. |
| Detectable? | Only a large gain, such as peak-timing error halved, with 10 barrels. Eaks 1983 can be scored as a separate external secondary, labelled exploratory. The tomato branch can replicate the *idea* with a per-lab latent (4–5 labs), as seasons differ in tomato ethylene ODEs ([Nguyen et al. 2025](https://doi.org/10.1093/jxb/eraf055) [abstract]). |
| Risks | Scoring early readings would leak, so label the forecasts "assimilation". σ is poorly estimated from 10 barrels, so use a weakly informative prior and report sensitivity. Today's kdiff_ref result argues for keeping kdiff_ref shared. |
| Alongside 3c-D/3c? | **Yes**: SciPy only, light CPU. |

This is closest to pass 2's "early-reading biological-age forecaster", which used the 2c network. The difference is the route: A1 is the cheap SciPy version that needs no network, so the status has changed from "after 2c training" to "can run now".

### A2. High-temperature switch-off on ethylene synthesis — rank 2

| Field | Content |
|---|---|
| What it is | Multiply the synthesis capacity by a fraction-active term, f_act(T) = 1 / (1 + exp[ΔH_eq/R · (1/T_eq − 1/T)]). This is the Daniel–Danson equilibrium form, which has the same algebra as the Sharpe–Schoolfield high-temperature term. It adds 2 parameters. Well below T_eq it equals 1, so the 5/10/20 °C fits are untouched. Core evidence: [Eaks 1978](https://doi.org/10.21273/jashs.103.5.576); [Yu et al. 1980](https://doi.org/10.1104/pp.66.2.286); form choice from [Silverstein 2026](https://doi.org/10.1021/acscatal.6c03810). |
| Plug-in point | **Primary:** `Vmax` in `gas_change = Vmax * ripening_change − kdiff*(G − G_chamber)` in `mechanism.py`. Vmax is currently *not* temperature-scaled, so this is the only temperature term it would get. **Secondary arm:** the same multiplier on `kclim` in `rates_at`. The two predict differently. On Vmax, ethylene output falls while climacteric progress slows only through lower gas. On kclim, the whole climacteric is delayed. Eaks's intact response up to 35 °C favours Vmax. Preregister which arm is primary. |
| Expected gain and evidence | P1b found Arrhenius-only forecasts at 35/40 °C with a **day-1 peak 17x and 53x too high** ([STATUS](../docs/hass_direct_ml_STATUS.md) [local]). That is a qualitative error, and the patch targets it directly. There are no ethylene-model numbers to borrow. The gain must come from the project's own test. |
| Novelty | Not found for any fruit ethylene or climacteric model (searches above). |
| Libraries, runtime, RAM | SciPy, about 20 lines, seconds to minutes, negligible RAM. |
| Success rule | Leave-one-temperature-out on Eaks 1978: fit with 30 °C held out, then with 35 °C held out. Log-ethylene RMSE must beat Arrhenius-only by more than 20% in **both** folds, **and** the 5/10/20 °C barrel leave-one-barrel-out scores must not worsen by more than 2%. |
| Kill rule | Fitted T_eq below 25 °C (contradicts the barrels); a flat profile for T_eq across 28–45 °C; or failure to beat the capped-Arrhenius baseline in both folds. |
| Hardest baseline | Arrhenius refit on the same training data plus an empirical ceiling, or a GP on residuals against temperature. The "small ML" comparison arm is a monotone-decreasing spline or GP multiplier g(T) above 25 °C. Expect it to lose with about 5 temperatures: monotone-GP constraints "fade" outside the data ([Tran et al. 2022, arXiv:2209.00628](https://arxiv.org/abs/2209.00628) [abstract]). Either outcome is reportable. |
| Detectable? | The qualitative gain (a peak versus suppression) yes; a slight gain no, with only two high temperatures. Barrels: expect zero change, and check it. Tomato: no Ailsa Craig data above 30 °C are known, so no test there. Lycopene synthesis is also blocked above 35 °C ([Shivashankara et al. 2014](https://doi.org/10.24154/jhs.v9i1.233) [abstract]), so a tomato version would need a hue term too. |
| Risks | Eaks 1978 was already viewed in P1b, so the study is **exploratory only**. Fix the activation energy from the 5–20 °C fits so it cannot trade off with T_eq. Eaks's own text suggests T_eq near 300–303 K, which can serve as a prior. At 40 °C even the ethylene *response* failed, which may be heat injury rather than reversible inactivation, so preregister 40 °C as out of scope or as a separate fold. Pass 3 noted that Eaks's Fig. 2 and Fig. 3 disagree on the 35 °C peak (about 32 vs 15), so the digitisation error may be as large as the effect. |
| Alongside? | **Yes.** |

A wider "library" of temperature forms (Arrhenius, Schoolfield-high, Ratkowsky, CTMI), ranked by held-out-temperature error, is the standard thermal-performance workflow. rTPC packages 49 forms and notes that model selection "remains rare" ([rTPC README](https://search.r-project.org/CRAN/packages/rTPC/readme/README.html) [snippet]). With about five temperatures the weights will be diffuse, so run it only as a sensitivity check inside A2.

### A3. Equal-weight blend of mechanistic and GP forecasts — rank 4

| Field | Content |
|---|---|
| What it is | Average the GP forecaster (F4) and the mass-balance refit (F5m) with weight w = 0.5, including their interval ends ("quantile averaging"). Stacking is the principled way to weight models when none is true ([Yao et al. 2018, arXiv:1704.02030](https://arxiv.org/abs/1704.02030) [abstract]). But a 50-year review records the "forecast combination puzzle": estimated weights usually lose to the simple average because of "parameter estimation error" ([Wang et al. review, arXiv:2205.04216](https://ar5iv.labs.arxiv.org/html/2205.04216) [full, partial]). |
| Plug-in point | Forecast post-processing, after the Study 3m fold forecasts. The model is unchanged. |
| Expected gain and evidence | The interval score is convex, so the blend scores **no worse than the average of the two** (≤ about 4.46). It is not guaranteed to beat F4's 4.36. The per-barrel F5m − F4 differences swing from −1.72 to **+5.21 (barrel T02)** ([tost.json](../model/hass_direct_ml/results_equivalence/tost.json) [local]). The two forecasters win on different barrels, which is exactly when averaging helps. In COVID forecast hubs, "an equally weighted median of all component forecasts is a good choice", and trained weights helped only with a stable track record ([Ray et al. 2023, arXiv:2201.12387](https://ar5iv.arxiv.org/html/2201.12387) [full]). |
| Novelty | Not found for ripening forecasts. |
| Libraries, runtime, RAM | NumPy, seconds, computed from the saved `results_study3m/fold_XX.npz`. Those files hold the outer forecasts and the **absolute** inner residuals. That is enough for w = 0.5 and a conservative conformal-style band. Learned weights, density stacking and a GP residual correction need **signed** inner residuals, so they need one re-run of the 3m inner loop. |
| Success rule | Non-inferiority: the upper one-sided 95% bound of mean(blend − F4) is below **+0.5 IS90**. "Better" only if it is below 0; otherwise "inconclusive". Use an exact sign-flip test on the 10 barrel means (1,024 patterns), with the 11-level WIS as co-primary ([Bracher et al., arXiv:2005.12881](https://arxiv.org/abs/2005.12881) [abstract]). |
| Kill rule | For any learned-weight arm: w hits its cap in ≥ 8/10 folds, or the signed re-run fails to reproduce the saved absolute residuals exactly. |
| Hardest baseline | F4. F6m (published parameters, partly in-sample) and F1m (unconverged posterior) are excluded as components. |
| Detectable? | No for a slight gain. The minimum detectable effect is about **0.94 IS90, about 21% of F4**. A 10% gain would need about 36 barrels. Score Eaks 1983 separately as an external secondary. |
| Risks | Both component scores are already known, so this is **post hoc by construction** and must say so. Folds share 8 of 9 calibration barrels, so p-values are optimistic. Few-cluster tests "over-reject" ([Cameron, Gelbach & Miller 2008](https://www.nber.org/papers/t0344) [snippet]), which is why the exact sign-flip test is primary. Simulate the expected spread from per-barrel component scores *before* computing any blended score. |
| Alongside? | **Yes**: seconds of NumPy. |

A **GP residual (discrepancy) correction** of F5m is the more ambitious sibling: a GP trained on signed leave-one-barrel-out residuals and added to the mechanistic forecast. Kennedy–O'Hagan-style discrepancy is confounded with the parameters unless its prior is realistic ([Brynjarsdóttir & O'Hagan 2014, INIS record](https://inis.iaea.org/records/cbkr0-am688) [snippet]). It also helps only if residual shape is shared across barrels. If residuals are mostly per-barrel offsets, which is what A1 targets, the GP learns about zero and adds variance. Rank it sixth, and kill it if its signal variance collapses in ≥ 8/10 folds.

### A4. Emulator error inside the likelihood, plus an exact-ODE spot-check — rank 3

| Field | Content |
|---|---|
| What it is | The neural emulator's held-out error (RMSE **0.0168** on the log scale) is about the size of the synthetic noise levels in Study 3b (σ = 0.011 and 0.023), yet the likelihood treats the emulator as exact. Add an error variance v̂(barrel, day), estimated from held-out simulation rows, to σ². After any posterior run, re-simulate 200 posterior draws with the exact ODE to check the error where the sampler actually goes. Recalibration of any regressor's uncertainty is "guaranteed to produce calibrated uncertainty estimates given enough data" ([Kuleshov et al. 2018, arXiv:1807.00263](https://arxiv.org/abs/1807.00263) [abstract]). |
| Plug-in point | The likelihood line in `study3b.Posterior.logp` (`ll = −0.5·Σ mask·(y−p)²/σ² − n·log σ`), which Study 3c reuses. |
| Expected gain | Better *calibration* of the posterior, at **zero extra cost per gradient**. No fruit-level accuracy claim follows from it. |
| Novelty | Emulator uncertainty in ripening models was not found. |
| Libraries, runtime, RAM | PyTorch, already installed. About 2–4 h of code, under 5 min of CPU, about 15 s for the 200-draw spot-check (200 × 10 × 7 ms). |
| Success rule (suggested values, to fix before hashing) | On a held-out half of the emulator test rows, the variance of the standardised error lies in [0.8, 1.25] and 90% coverage is within ±3 points. At posterior draws, the exact-ODE errors fall inside √v̂ at the stated rate. |
| Kill rule | Strong day-to-day correlation in the emulator errors. Then a diagonal inflation under-covers, so switch to a block or ensemble variance. |
| Hardest baseline | A constant σ² + 0.0168² (pass 3's minimum change). |
| Detectable? | Yes, on thousands of simulation rows. This is a calibration check of the tool, not new data. |
| Risks | Held-out rows come from the bank's prior range, not the posterior region, which is why the spot-check exists. A deep ensemble of 5 networks is the established upgrade ([Lakshminarayanan et al. 2017, arXiv:1612.01474](https://arxiv.org/abs/1612.01474) [abstract]), but it costs about 5x per gradient. MC dropout makes the log-density random and breaks HMC. |
| Alongside? | Estimating v̂ can run now. **Using it in 3c is a model change that must go into the 3c protocol before hashing.** |

### A5. Solver settings, batching and parallel multistart (speed) — rank 5

| Field | Content |
|---|---|
| What it is | Five small changes to the 7 ms ODE solve and the calibration loop:<br>(1) Print `sol.nfev`/`njev` to see where time goes (15 min).<br>(2) Relax `max_step=0.25` and accept only if the largest log error against a Radau rtol 1e-10 reference is ≤ 1e-4.<br>(3) Stack the 10 barrels into one 90-state LSODA solve with a banded Jacobian (`lband=uband=8`).<br>(4) Compile the right-hand side with Numba.<br>(5) Run 20–50 Latin-hypercube starts in parallel processes instead of 4 starts clustered near the published θ. |
| Plug-in point | `study3m.mb_simulate` (1–4) and `study3m.refit_mb` (5). |
| Expected gain and evidence | **Measured elsewhere:** Numba on a 3-state stiff LSODA problem gave **1.9x** ([Wogan gist](https://gist.github.com/Nicholaswogan/443c7d1778385b5b71bbd35a74289423) [gist, hardware unstated]). Multistart trust-region fitting with sensitivities beat 12 stochastic global methods "by orders of magnitude in accuracy and speed", while only about 10–40% of random starts reached the global optimum ([Raue et al. 2013](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0074335) [full]). **Unmeasured inferences for this laptop:** about 1.5–3x from (2) and about 3–5x from (3). At a 10% basin, all 4 current starts miss with probability 0.66. Exact (forward-sensitivity) gradients now offer only about 1.2–2.5x, because today's check removed the accuracy motive. |
| Novelty | No ripening use of any of these was found. |
| Libraries, runtime, RAM | SciPy and `concurrent.futures` (under a `if __name__ == "__main__":` guard, because Windows uses spawn). Numba 0.68.1 supports Python 3.10–3.15 on Windows with NumPy 2.0–2.5 ([Numba docs](https://numba.readthedocs.io/en/stable/user/installing.html) [full]), and `.venv_dl` has NumPy 2.2.6. Install with `& "D:\Connor's_Drive\Codex_Editing\.venv_dl\Scripts\python.exe" -m pip install numba -c "D:\Connor's_Drive\Codex_Editing\model\hass_direct_ml\requirements_direct_ml_ppl.txt"`. The `-c` constraints file stops pip from changing torch or NumPy. Effort is about one day for all five. |
| Success rule | Equality tests: batched equals per-barrel to 1e-6, Numba equals Python to 1e-12. Measured wall-clock speed-up. Multistart reports the fraction of starts within a set cost of the best. |
| Kill rule | Any setting change that exceeds the preregistered 1e-4 log error. |
| Hardest baseline | The current solver configuration. |
| Detectable? | Yes: timings are direct measurements. The multistart spread doubles as a cheap identifiability check alongside 3c-D. |
| Risks | `max_step` may have been set to stop LSODA stepping over the climacteric onset, which is why the reference test exists. numbalsoda (about 20x in the same gist) has **no Windows wheel for Python 3.11/3.12 since 2022** ([PyPI files](https://pypi.org/project/numbalsoda/#files) [full]), so skip it. |
| Alongside? | (1), (2) and (4) yes. (3) and (5) once 3c-D finishes, because the machine has about 1 GB free RAM. |

### A6. Exact-ODE gradients with sunode (stretch goal) — unranked reference

sunode wraps the SUNDIALS BDF solver with adjoint gradients. It differentiates a SymPy right-hand side symbolically and compiles it with Numba "so there is no Python overhead during solving". It reports **about 200 µs against about 40 ms for `solve_ivp`** on Lotka–Volterra, an advantage that "shrinks for larger problems" ([sunode README](https://github.com/pymc-devs/sunode) [full]).

If that transfers, an exact-ODE gradient for 10 barrels could cost the same order as the emulator (about 5–20 ms, unmeasured) **with no emulator error at all**. That is why it is worth one reference run. The plan:

1. Install Miniforge to `D:\miniforge3`.
2. Run `& "D:\miniforge3\Scripts\conda.exe" create -p "D:\envs\sunode" -c conda-forge python=3.12 sunode numpy scipy`.
3. Port the model's right-hand side to SymPy and check it equals `mb_simulate` to 1e-6.

This takes 1–3 days. The Python 3.12 conda build is unverified. JAX/diffrax is the other route, but JAX's Windows CPU wheels are labelled "experimental" ([JAX installation](https://docs.jax.dev/en/latest/installation.html) [snippet]). Run it as a separate reference study, never as a silent swap.

### Considered and set aside

| Idea | Plug-in point | Why not now |
|---|---|---|
| fclim0 = h(harvest month) from Eaks 1980 monthly harvests ([Eaks 1980](https://doi.org/10.21273/jashs.105.5.744) [abstract]) | Prior mean of A1 | Promising and new: it is the only published-data route to Gwanpua's "link batch parameters to harvest markers". But it needs digitising, comes from a different year, and is best kept **unopened** as a future hashed holdout |
| 2-D batch latent (fclim0 + time shift), after van der Sman | Initial state | 4–7 readings per barrel cannot separate two latents; revisit only if A1 succeeds |
| Hill instead of Michaelis–Menten ethylene action ([Tongonya et al. 2021](https://doi.org/10.17660/actahortic.2021.1311.34) [abstract]) | Ethylene-action term | One extra parameter; the half-saturation K must stay fixed, because the project rules forbid inventing fruit-level Km values |
| Model-selection library for the switch term (Mangan et al. 2017 style, [arXiv:1701.01773](https://arxiv.org/abs/1701.01773) [abstract]) | `ripening_change` | About 800 refits; candidates will tie with 4–7 readings; the Km rule applies |
| GP / latent-force time multiplier on kclim ([Álvarez et al. 2009](https://proceedings.mlr.press/v5/alvarez09a.html) [abstract]) | `ripening_change` | Absorbs everything and cannot transfer, as Study 1 did; useful only as a diagnostic of *where* residuals sit |
| Tiny or monotone NN on temperature; cardinal-temperature replacement | `rates_at` | Overkill with about 5 temperatures; the cardinal form does not nest the published model |
| Float32 emulator with float64 sums; batched chains | Emulator in the 3c sampler | About 2–4x (inference) but it changes the 3c sampler, so it is an amendment only |
| `torch.compile`, torchdiffeq, MC dropout, Bayesian optimisation for calibration | Various | Unmeasured or negative gains for tiny CPU kernels; no stiff solver in torchdiffeq ([README](https://github.com/rtqichen/torchdiffeq)); BO is built for expensive black boxes without gradients |

## Top five by value per hour of effort

| Rank | Add-on | Why this rank | Effort | Runs alongside 3c-D / 3c? |
|---|---|---|---|---|
| 1 | **A1 partially pooled fclim0** | Best literature support (80–95% in postharvest; 89% Hass with one latent); answers Gwanpua's own §4.4; today's kdiff_ref result points the same way | 1 day code, minutes CPU | **Yes** |
| 2 | **A2 high-temperature switch-off on Vmax** | Fixes a documented qualitative failure (17x/53x day-1 peak) with 2 parameters and a mechanism (ACC oxidase); new for ethylene ODEs | Half a day, seconds CPU | **Yes** |
| 3 | **A4 emulator variance + exact-ODE spot-check** | Required anyway before 3c can be trusted; zero per-gradient cost | 2–4 h | v̂ now; plug-in is a pre-hash 3c amendment |
| 4 | **A3 equal-weight blend F4 + F5m** | Nearly free; guaranteed no worse than the average of the two; honest non-inferiority test | 2–3 h, seconds CPU | **Yes** |
| 5 | **A5 solver settings + parallel multistart** | Only speed item with evidence; multistart also checks identifiability | About 1 day | Partly (light items now; batching and multistart after 3c-D) |

The pattern across the ranking is plain. Gains are likely to be **large where the parent model is qualitatively wrong** (the barrel-specific peak timing, 35–40 °C) and near zero elsewhere. The literature has no fold-honest, one-term hybrid gain over its own mechanistic parent with under 100 observations. The often-quoted big ratios compare hybrids with black boxes. For example, a polymerisation hybrid trained on 10 measurements scored RMSE 0.013 against 0.31 for a pure neural ODE, not against its mechanistic parent ([Almanasreh et al. 2026, arXiv:2606.02145](https://arxiv.org/abs/2606.02145) [abstract]). The honest framing for every add-on is **"estimate with interval"**, not "significant improvement".

## Fix plan: one row per remaining gap

Gap numbers are pass 3's ranks. Already done before today: 1 (3c bug fix), 5 and 6 (ledger and prior-knowledge annex), 7 (TOST, "inconclusive" wording), 10 (reproduction package), 12 (Study 1 relabel), and the record half of 9. Today closed the ArviZ half of 13, and the Pyro install step of 2.

| Gap | Concrete implementation | Effort | Runtime | Person or new data? |
|---|---|---|---|---|
| **2** Established sampler | New importable module `study3c_pyro.py`: `NUTS(potential_fn=…, full_mass=True, max_tree_depth=10)` wrapping `study3c.Model.logp`, with `initial_params={"q": q0}` (Pyro raises "Must provide valid initial parameters" without it, [Pyro forum 3238](https://forum.pyro.ai/t/valueerror-must-provide-valid-initial-parameters-to-begin-sampling-when-using-potential-fn-in-hmc-nuts-kernel/3238)). Run **one chain per OS process**, because Windows multi-chain is "not extensively tested" ([Pyro MCMC docs](https://docs.pyro.ai/en/stable/mcmc.html)) and has an open hang report ([forum 4754](https://forum.pyro.ai/t/mcmc-with-num-chains-1-stuck-on-winapi-waitformultipleobjects/4754)). Centred form first. Time a 50-iteration smoke run before planning. Pool the draws and diagnose them with ArviZ | Half a day + hashed amendment | Inference only: 20–40 min per chain at depth 6–7; about 1–2 days for 20 synthetic sets × 4 chains, 2 at a time | Student OK to hash and commit (install already done) |
| **3** Identifiability | Let 3c-D finish (profiles over ±3, 20-start multistart, prior and noise checks). If kdiff_ref (or any parameter) is flat per barrel, run 3c as the **reduced hierarchy** (fclim0 per barrel, rest shared) as a separately labelled study | Reading results: 1 h | Running now | No |
| **4** Emulator error; validation from emulator | A4 above, plus validation sets simulated with the **exact ODE** (`mb_simulate`) at the real designs | 2–4 h | Under 5 min | No |
| **8** Intervals with no guarantee | Wording plus one table: "LOBO-recalibrated (no finite-sample guarantee)"; report barrel-level jackknife+ as is; quote the Beta(9, 1) spread (5th percentile about 0.72) beside each coverage figure. Jackknife+ has a distribution-free guarantee that the plain jackknife lacks ([Barber et al., arXiv:1905.02928](https://arxiv.org/abs/1905.02928) [abstract]) | 1 h | None | No |
| **9** Human review | (a) A teacher or mentor reruns `REPRODUCE.md` on another machine. (b) Send the drafted expert email (commit `5a9c6d5`). (c) A cold email to a local postharvest or statistics lab. (d) A Pyro or Stan forum question for the sampler. An arXiv preprint needs a personal endorser; q-bio is an endorsement domain ([arXiv endorsement](https://info.arxiv.org/help/endorsement.html)) | Student hours | None | **Person; student OK for any message** |
| **11** Untouched holdout | Hash a protocol **before** opening Castellanos 2016 (Hass at 6/10/17/24 °C) or Eaks 1980 monthly harvests; author raw-data requests | Days | Minutes once digitised | **New data; student OK to email** |
| **13** sbi and E-BFMI | sbi: install add-only with the same `-c` constraints file; route A wraps the frozen 2b/2c network for `run_sbc`/`run_tarp`; route B computes ranks with the project's own samples and passes only `check_sbc`/`check_tarp` to the library (signatures from [sbi SBC source](https://sbi.readthedocs.io/en/latest/_modules/sbi/diagnostics/sbc.html) and [TARP source](https://sbi.readthedocs.io/en/latest/_modules/sbi/diagnostics/tarp.html) [full]). E-BFMI: save Hamiltonian energy per draw and call ArviZ `bfmi` | 3–5 h | Minutes | No |
| **14** Climatology baselines | Temperature-matched and pooled mean curves per fold; move F6m to a "reference" row | 1 h | Seconds | No |
| **15** One interval level | 11-level WIS for all forecasters; offset sensitivity a ∈ {0.001, 0.01, 0.1}; per-barrel PIT | 2 h | Seconds | No |
| **16** No extrapolation split | Leave-one-temperature-out: 3 folds; only the 5 °C and 20 °C folds count as extrapolation; report the activation energy per fold; GP with temperature input as hardest baseline. Check barrels per temperature before hashing | 2–3 h | Minutes (least squares) | No |
| **17** Bayesian reporting | `arviz_stats.summary` tables (R-hat, ESS bulk/tail, MCSE); prior-predictive figure from 200 prior draws through the ODE | 2 h | Minutes | No |
| **18a** Near-zero readings | Left-censoring: a reading at or below limit L contributes log Φ((L − μ)/σ), Stan's standard censored likelihood ([Stan User's Guide](https://mc-stan.org/docs/stan-users-guide/truncation-censoring.html) [full]). Choose L from the instrument limit, else half the smallest non-zero value, else the digitising resolution; sensitivity at 0.5L and 2L | 1–2 h | Seconds | Person only to confirm L from the papers |
| **18b** AI-only digitisation | Per-series digitising variance s² = mean((A − B)²)/2, added to the likelihood variance (plus slope² × time error on the steep rise); A-only and B-only refits; **student blind-digitises about 20% of points** | 2 h code | Seconds | **Student, 2–3 h** |
| **19** Private hash timestamps | OSF says "Only persons who are 18 years of age or older may use our Websites" ([OSF privacy policy](https://osf.io/privacy-policy/) [full]); Zenodo's terms state no age rule ([Zenodo terms](https://about.zenodo.org/terms/) [full]). So a parent, teacher or mentor registers or deposits the hashed protocol and credits the student | 1 h adult time | None | **Adult account holder; student OK** |
| **20** Generality and checklist statements | One paragraph each, written by the student (the school rule is: coach, don't write) | Student hours | None | **Student** |

The table splits cleanly. **Gaps 2, 3 and 4 are the only ones that block a reportable Study 3c**, and after today their combined cost is about one day of code plus 1–2 days of CPU. **Gaps 8, 13–18a are hours of AI work with no person needed.** **Gaps 9, 11, 18b, 19 and 20 cannot be done by an AI at all**. They are also the ones that move the project furthest toward research grade, because they add human review and unseen data.

## One order of work that keeps every verdict

| Step | When | What | CPU / RAM | Needs |
|---|---|---|---|---|
| 0 | Now | Record today's ArviZ and Jacobian checks in the ledger and README as post hoc checks (they are not yet listed there); leave Study 2c's verdict unchanged | None | — |
| 1 | Now, while 3c-D runs | Light items: A5 (1) nfev count and (2) `max_step` test; A4 v̂ estimate; gaps 8, 14, 15 and 18a code; hash the A3 protocol, then compute the blend | Seconds to minutes; under 0.5 GB | — |
| 2 | Now, in parallel | Human tasks: mentor rerun, blind digitising subset, decide on adult-held registration, send drafted emails | None | **Student** |
| 3 | When 3c-D finishes | Read profiles; choose full vs reduced hierarchy; amend the 3c protocol (centred first, σ² + v̂, exact-ODE validation sets, Pyro sampler, E-BFMI saved); hash | Minutes | Student OK to hash |
| 4 | After step 3 | Pyro smoke run, then synthetic validation, then real barrels only if the gate passes | 1–2 days; 2 processes at a time | — |
| 5 | Alongside step 4 (light) | A1 SciPy fclim0 study and A2 high-temperature study, each with its own hashed protocol and labelled exploratory; gap 16 (leave-one-temperature-out) | Minutes each | — |
| 6 | After step 4 | A5 (3)–(5) batching, Numba and multistart if a CPU budget still blocks work; gap 13 sbi; optional A6 sunode reference | Hours | Student OK for any install |
| 7 | Last | Untouched holdout (Castellanos 2016 or Eaks 1980), hashed before opening; the frozen A1/A2 rules applied once | Minutes | **New data** |

Nothing in this order reruns or reinterprets a finished study. A3 reuses saved forecasts under a new post hoc label. A1 and A2 are new studies with their own hashes. The 3c amendment is declared as "model plus sampler", because adding v̂ and possibly reducing the hierarchy change the model, not just the sampler.

## Conclusion

The search changes the shape of the "small ML" idea. A neural add-on has nothing to learn from with this little data. The add-ons that earn their place are **tiny learned quantities with a biological meaning**: one starting state per batch, and one temperature at which ethylene synthesis switches off. These are machine learning in the modest sense of parameters estimated from data with partial pooling and held-out tests. Their novelty comes from *where* they go: nobody has put a learned batch state or a high-temperature term into an ethylene ODE. Today's kdiff_ref observation adds a quiet twist. The weakest-informed parameter may be the same one the 2c network missed on, which would make "learn less, pool more" both the scientific and the computational answer.

The other lesson is about what "slightly better" can mean here. With 10 barrels, anything under about a fifth of the baseline score is invisible. The research-grade move is therefore to **preregister estimates with intervals and non-inferiority margins, not hunt for wins**. The step that would most raise the project's standing is not any algorithm. It is one untouched data set, opened only after the rules are hashed, and one human who reruns the code.
