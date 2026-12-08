# Small hybrid insertions into one term or state of the Gwanpua 2018 Hass model

AI-written research notes (Claude), 8 Dec 2026, for pass 4, sub-question 1 of `docs/hass_small_ml_addon_brief.md`. No project code was run. Model structure was read from the code only.

**Verification levels used below**
- **V1:** full text opened and the relevant passage read.
- **V2:** abstract or landing page opened; numbers come from the abstract only.
- **V3:** seen only as a search-index record or snippet, not opened. V3 items are flagged and should be opened before being cited in a manuscript.

**Model plug points (V1, read from local code)**
- `model/Hass Avocado ML/step_2/mechanism.py`, `rates_at`: each of the four rates (diffusion `kdiff`, ripening switch `kclim`, softening, colour) is `k_ref * exp(E/R * (1/Tref - 1/T))`. This is plain Arrhenius with no optimum and no high-temperature term.
- `rhs`: `ripening_change = kclim * G/(0.016+G) * f*(1-f)` and `gas_change = Vmax * ripening_change - kdiff*(G - G_chamber)`. Vmax ("capacity") enters as a constant and is not temperature-scaled in this code. The initial state sets `f(0) = fclim0`.
- `model/hass_direct_ml/study3m.py` adds a ninth state, the barrel concentration C (Eq. 14): `dC/dt = FR/V*(Cs - C) + N*V_fruit/V*kdiff*(G - C)`.
- `barrels.py`: θ = (log Vmax, log kdiff_ref, log kclim_ref, logit fclim0). The published value is fclim0 = 0.24.

So the candidate insertion points are:
- (a) the temperature factor on `kclim` and/or `Vmax`;
- (b) `fclim0` per barrel;
- (c) a time-varying multiplier on `kclim`;
- (d) the functional form of the switch term `G/(K+G)*f(1-f)`.

## Q1. Temperature-response corrections (cardinal, Sharpe–Schoolfield/Ratkowsky, tiny NN/GP multiplier on Arrhenius)

### Takeaway
The cheapest and most defensible insertion for the 35–40 °C failure is a **two-parameter Sharpe–Schoolfield high-temperature inactivation multiplier on `kclim`** (optionally on Vmax as well).
- Below about 30 °C it reduces to the existing Arrhenius, so the 5/10/20 °C barrel fits are unchanged.
- Cardinal-temperature forms (Yan & Hunt; Rosso CTMI) are a three-to-four-parameter alternative.
- A tiny NN or GP multiplier is not justified with about five distinct temperatures.

No source applying any of these forms to fruit ethylene production or climacteric rates was found in this search. All high-temperature evidence for ethylene is qualitative.

### Cited Findings
**Sharpe–Schoolfield (high-temperature variant)**
- The high-temperature-only form has four parameters:
  - a rate at a reference temperature where there is no inactivation;
  - an activation energy;
  - a high-temperature deactivation energy;
  - T_H, the temperature at which half the enzyme is active.
- The package documentation notes the model is "generally easy to fit". Original paper: Schoolfield, Sharpe & Magnuson 1981, *J Theor Biol* 88:719-731, doi:10.1016/0022-5193(81)90246-0. — [rTPC docs, sharpeschoolhigh_1981](https://rdrr.io/cran/rTPC/man/sharpeschoolhigh_1981.html) (V3: snippet; original paper not opened)

**rTPC library and model selection**
- rTPC + nls.multstart (Padfield, O'Sullivan & Pawar 2021, *Methods Ecol Evol*, doi:10.1111/2041-210X.13585) packages 49 published thermal-performance-curve formulations.
- It uses multi-start Levenberg–Marquardt and recommends AICc for model selection or averaging.
- The authors say model selection among temperature-response forms "remains rare" and that the best model differs between datasets. — [rTPC vignette / README](https://search.r-project.org/CRAN/packages/rTPC/readme/README.html) (V3: snippet)

**Yan & Hunt 1999**
- An equation using only cardinal temperatures (Topt, Tmax and the rate at Topt) to model plant development rates over the full temperature range.
- Fitted to maize, bean, wheat, barley, sorghum and lambsquarters, with adjusted R² of 0.747–0.998.
- It was "highly predictive" on one independent maize dataset. — [AGRIS record](https://agris.fao.org/search/en/records/65dfaf550f3e94b9e5db607e) (V3: snippet; journal/DOI not confirmed in what was opened. It is commonly cited as *Annals of Botany* 84:607-614, doi:10.1006/anbo.1999.0955 — **verify before citing**.)

**Rosso CTMI**
- Rosso, Lobry & Flandrois 1993, *J Theor Biol* 162:447-463, doi:10.1006/jtbi.1993.1099.
- Four parameters (Tmin, Topt, Tmax, rate at the optimum), with an asymmetric curve whose optimum lies close to Tmax.
- Fitted in R by `predmicror`. — [predmicror vignette](https://cran.r-project.org/web/packages/predmicror/vignettes/predmicror.html) (V3: snippet)

**Ethylene at high temperature (qualitative only)**
- A review table lists high temperature as an inhibitor of ACC oxidase (ACO).
- A 2023 Frontiers paper states that heat-sensitive tomato fruit fail to ripen above 30 °C, and that ACS/ACO activities fall with higher incubation temperature.
- No avocado threshold was found. In 'Bacon' avocado, moving fruit from 4 to 25 °C raised ACS/ACO, which is the Arrhenius-consistent direction. — [search results, Frontiers fpls.2023.1195020 and HortSci 2024](https://www.frontiersin.org/journals/plant-science/articles/10.3389/fpls.2023.1195020/pdf) (V3: snippets; not opened)

**Existing ethylene models**
- Older avocado work reported *breaks* in Arrhenius plots of ethylene production. These were attributed to physical-state changes and concern low temperature.
- The Gwanpua 2018 abstract confirms Arrhenius on all rate constants, calibrated at 5, 10 and 20 °C. — [search summary incl. Gwanpua 2018 record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.doi...........22cf99b3a583f2d12a4558f2d4428872) (V3)

**Shape-constrained ML for the multiplier**
- A monotonic GP (Tran, Maupin & Rodgers 2022, arXiv:2209.00628) substantially reduced posterior variance relative to a regular GP, at a small accuracy cost.
- The authors state that "in the extrapolation regime, the monotonic effect starts fading away" beyond the training data. They say it is most useful where data are scarce and noisy and monotonicity has strong physical support. — [arXiv:2209.00628](https://arxiv.org/abs/2209.00628) (V2)

### Candidate cards

**C1. Sharpe–Schoolfield high-temperature inactivation multiplier on `kclim`**
- **What it is:** `kclim(T) = kclim_Arr(T) / (1 + exp(ΔH_H/R * (1/T_H - 1/T)))`. It adds 2 parameters and gives exactly Arrhenius when T << T_H.
- **Plug point:**
  - `rates_at`, multiplying `ripening_rate` only.
  - Variant C1b: the same multiplier on `Vmax`, which is not currently temperature-scaled.
  - The protocol must preregister which variant. Applying it to `kclim` delays the climacteric; applying it to `Vmax` lowers peak height.
- **Evidence of gain:**
  - No published ethylene application was found.
  - The form is standard in insect, microbial and ecological thermal performance (rTPC, V3).
  - The expected gain is concentrated entirely at 35–40 °C (Eaks 1978). There is zero change at 5/10/20 °C if T_H is above about 30 °C.
- **Identifiability:**
  - T_H and ΔH_H are informed only by the few digitised Eaks 1978 high-temperature series.
  - Fitting them on Eaks 1978 and scoring on Eaks 1978 is calibration, not validation.
  - A fold-honest design must be one of:
    - fit on one high temperature and predict the other (leave-one-temperature-out);
    - fix ΔH_H from a prior range and fit T_H only.
- **Failure modes:**
  - T_H and ΔH_H trade off strongly with two temperatures above 30 °C.
  - The digitisation error at 35–40 °C may exceed the effect.
  - Suppression in Eaks could reflect heat injury or a shift to anaerobic metabolism rather than reversible enzyme inactivation (inference). A good fit is then curve-fitting, not mechanism.
- **Novelty:** not found for ethylene or climacteric ODEs (searches listed under Gaps).

**C2. Cardinal-temperature replacement (Yan & Hunt 1999 or Rosso CTMI) for `kclim`'s temperature factor**
- **What it is:** 3–4 parameters (Tmin/Topt/Tmax).
- **Plug point:** the same as C1, but it *replaces* Arrhenius rather than multiplying it, so 5/10/20 °C fits change.
- **Evidence:**
  - Crop development fits had adjusted R² of 0.75–1.0 (V3).
  - Microbial growth fits (V3).
  - No ripening use found.
- **Failure modes:**
  - Tmax is unidentifiable without data near it.
  - It breaks the existing paper's Arrhenius parameter meaning.
  - It costs more parameters than C1 for the same data.
- **Inference:** C2 is dominated by C1 here, because C1 nests the published model and C2 does not.

**C3. AICc-ranked or averaged small library of temperature forms**
- **What it is:**
  - Library: Arrhenius, Schoolfield-high, Ratkowsky-extended, CTMI, each on `kclim`.
  - Rank or average using leave-one-temperature-out error, not in-sample AICc alone. This is the rTPC workflow with model averaging.
- **Plug point:** `rates_at`.
- **Inference:** this is the "symbolic regression with model selection" option restricted to one term. It is cheap (four ODE refits per fold) and reports structural uncertainty honestly.
- **Failure mode:** with about five distinct temperatures, information criteria will usually favour the fewest parameters. Averaging weights will be diffuse.

**C4. Tiny shape-constrained NN or monotone GP multiplier on Arrhenius**
- **Plug point:** the same place.
- **Why not recommended:**
  - The target shape is unimodal, not monotone.
  - Shape constraints fade outside the training range (arXiv:2209.00628, V2).
  - With about five temperatures, a 2-parameter parametric multiplier (C1) *is* the shape-constrained model.
  - Study 1 already showed a flexible learned term fails on an unseen treatment.
- **Use only as:** a sensitivity check, not a headline method.

### Inferences
- C1 is the single best candidate for the known 35–40 °C weak spot. It nests the published model, adds 2 parameters, needs only SciPy, and costs one extra multiply per RHS call.
- A preregistrable rule:
  - **Success:** leave-one-high-temperature-out log-efflux RMSE improves on Arrhenius-only by more than a preregistered margin (e.g. 20%), in both directions, *and* 5/10/20 °C leave-one-barrel-out scores do not worsen by more than 2%.
  - **Kill:** fitted T_H falls below 25 °C (contradicts the barrel fits), or the profile likelihood for T_H is flat across 28–45 °C.
- **Hardest baseline:** Arrhenius-only refitted on the same training data, plus a GP on residuals against temperature.
- **Detectability:** a large qualitative gain (day-1 peak vs suppression) is detectable. A "slight" gain is not, with two high temperatures.

### Gaps
- No Sharpe–Schoolfield, cardinal or Ratkowsky form fitted to fruit ethylene production or climacteric rates was found. Searches (Google-type web search, Dec 2026):
  - "ethylene production temperature high temperature inhibition model Arrhenius deactivation fruit"
  - "cardinal temperature OR Sharpe-Schoolfield model fruit ripening ethylene respiration high temperature"
  - "ACC oxidase high temperature inactivation ethylene production above 35 C tomato avocado heat inhibition"
  - These are not exhaustive: no Scopus or Web of Science access, and no CAB Abstracts.
- The Génard & Gouble ETHY peach model (PMC1203401) was blocked by a browser check. How it handles temperature is not verified.
- Original Schoolfield 1981, Yan & Hunt 1999 and Rosso 1993 papers were not opened (V3).

## Q2. Learned or hierarchical batch initial state ("biological age", fclim0)

### Takeaway
This is the best-evidenced small insertion in postharvest science. Treating each batch's or fruit's maturity as a **random "biological shift factor"**, with shared fixed kinetic rates, routinely explains about 80–95% of variance in postharvest datasets, including **ethylene production in mango (n = 16–20 fruit)**.

For the Gwanpua model, this maps exactly onto a **hierarchical logit-fclim0 per barrel**, updated for a new barrel from its first one or two readings. This has been done for ethylene in a logistic (non-ODE) model, but no application to the Gwanpua ODE or any ethylene ODE was found.

### Cited Findings
**Granny Smith apple colour (Tijskens et al. 2008)**
- The biological shift factor is a random effect per fruit, "related to the initial condition and range of colour change".
- Rates are common fixed effects, estimated by non-linear mixed-effects regression.
- 3,211 observations; more than 95% of variance explained, including temperature, harvest maturity and orchard effects.
- Tijskens, Konopacki, Schouten, Hribar & Simcic 2008, *PBT* 50:153-163, doi:10.1016/j.postharvbio.2008.05.008. — [WUR record](https://research.wur.nl/en/publications/biological-varience-in-the-colour-of-granny-smith-apples-modellin) (V2)

**Mango ethylene (Eccher Zerbini et al.)**
- 'Haden' mango, 20 fruit at 20 °C; ethylene data for 16 (four missing).
- A per-fruit biological shift factor, Δt*, was built from time-resolved-reflectance absorption at 540 and 670 nm. It shifted the time axis of a logistic ethylene-production model.
- It explained 80% of variation in ethylene production rate (R²adj 0.80). Using one wavelength only gave R²adj 0.61 or 0.49.
- Firmness: R²adj 0.80 with a scattering term vs 0.75 without.
- Manuscript draft POSTEC-D-14-00427 (Eccher Zerbini, Vanoli, Rizzolo, Grassi, Pimentel, Spinelli, Torricelli), "Optical properties, ethylene production and softening in mango fruit", *Postharvest Biol Technol*. — [Polimi repository PDF](https://re.public.polimi.it/bitstream/11311/930968/2/POSTEC-D-14-00427_2.pdf) (V1 for the manuscript; published volume/DOI not verified)

**Cucumber batches (Schouten, Tijskens & van Kooten 2002)**
- A mechanistic chlorophyll model was fitted at 12/20/28 °C.
- Batch keeping quality was predicted from *average initial colour alone*, with R²adj about 94% (model >93%).
- Six batches, three cultivars, two seasons — a dataset of comparable size to the 10 barrels here.
- *PBT* 26:209-220, doi:10.1016/S0925-5214(02)00017-0. — [WUR record](https://research.wur.nl/en/publications/predicting-keeping-quality-of-batches-of-numbers-of-cucumber-frui) (V2)
- Contradicted by a 2015 Wageningen minor thesis, which reported that keeping quality could not be predicted by initial colour alone. — [AGRIS record](https://agris.fao.org/search/en/records/65dfc77d63b8185d9caedb27) (V3, unpublished thesis)

**Cucumber 1997 (Schouten et al.)**
- 2,000 cucumbers at 20 °C.
- Biological age was estimated from photosynthesis and initial colour *through a neural network*; R²adj 0.74 for keeping quality.
- *PBT* 12:175-181. — [WUR record via search](https://research.wur.nl/en/publications/keeping-quality-of-cucumber-fruits-predicted-by-biological-age) (V3)
- This is a precedent for a small ML component estimating the latent initial state.

**Tomato (Hertog et al. 2004)**
- *PBT* 34:271-284.
- Colour-change kinetics combined with biological age as a random variable.
- Three cultivars at 12, 15 and 18 °C. — [KU Leuven Lirias record via search](https://lirias.kuleuven.be/1090377) (V3; redirect, not opened)

**Distribution of the shift factor**
- Tijskens et al. report it is approximately normal across individuals and batches, but only when batch variation is not too large. — [ISHS 687_3](https://ishs.org/ishs-article/687_3/) (V3)

**Kiwifruit fusion (Xiao & Li 2022)**
- Per-fruit at-harvest NIR spectra were used as functional covariates inside a closed-form kinetic firmness model.
- It beat PLS and SVM, but the authors state the gain is "not yet adequate to justify industrial applicability" and that changing storage conditions need a more generic model.
- *Comput Electron Agric* 193:106651, doi:10.1016/j.compag.2021.106651. — [Otago record](https://ourarchive.otago.ac.nz/esploro/outputs/journalArticle/Fusion-of-data-driven-model-and-mechanistic/9926495309301891) (V2; no numbers in abstract)

**Jonagold apple (Bulens et al. 2010)**
- Kinetic ethylene-biosynthesis model for 'Jonagold' apple.
- Harvest dates were spread to create a range of ripeness, with the explicit aim of "batch-specific storage conditions".
- Acta Hortic 876:85-90, doi:10.17660/ActaHortic.2010.876.9. — [ISHS page](https://ishs.org/ishs-article/876_9/) (V2; model form and variance explained not in abstract)

### Candidate card

**C5. Hierarchical fclim0 ("biological shift factor") with empirical-Bayes update for a new barrel**
- **What it is:**
  - `logit fclim0_b ~ Normal(μ, σ²)` across barrels, with Vmax, kdiff_ref and kclim_ref shared (fixed effects).
  - For a held-out barrel, the forecast uses either the population mean (pure forecast) or the posterior of fclim0_b given its first 1–2 readings (assimilation forecast).
- **Plug point:** the initial condition `y0[1]` in `barrels.simulate` / `study3m.mb_simulate`. No equation changes.
- **Evidence of gain:**
  - Postharvest literature: 80–95% variance explained (V1/V2 above), with data sizes from 6 batches to 3,211 observations.
  - Gain over a no-random-effect model was not given as a paired number in the sources opened. Mango single-vs-two-wavelength ablation: R²adj 0.49–0.61 vs 0.80.
- **Libraries and runtime:**
  - SciPy `least_squares` with a Gaussian penalty on logit fclim0_b (a Laplace/MAP mixed model). This is about 100 lines.
  - Cost is 10 barrels × 4 starts × ODE solves at 7 ms, i.e. minutes.
  - A full Bayesian version can wait for the established-sampler fix (sub-question 5).
- **Novelty:** the shift-factor concept is applied to ethylene in a static logistic model (mango) and to colour/firmness ODE-free kinetics. No application to an ethylene ODE's initial climacteric state was found (searches under Gaps).
- **Failure modes:**
  - fclim0 trades off against kclim_ref, and at low temperature against Vmax. The 3c-D identifiability diagnostic must show fclim0 is separable before σ means anything.
  - With 10 barrels, σ is poorly estimated. Use a weakly informative prior and report sensitivity.
  - Assimilation forecasts use early readings of the test barrel. They must be scored only on later readings and labelled "assimilation", not "forecast".

**C6. Covariate model for fclim0 (linear or small GP on barrel covariates)**
- **What it is:** `logit fclim0_b = g(x_b)`, where x_b is any per-barrel covariate that exists in the published data (harvest date or season, treatment, initial ethylene reading).
- **Evidence:**
  - Kiwifruit NIR (V2, gain not quantified).
  - Cucumber initial colour (V2, R²adj about 94%, 6 batches).
  - Espinel-Ríos et al. 2024 used GPs to map protein covariates to key kinetic parameters of a yeast ODE "due to the small dataset size". — [arXiv:2410.18864](https://arxiv.org/abs/2410.18864) (V2; parameter identities, data counts and gains not in abstract)
- **Failure mode:**
  - Gwanpua barrels likely lack informative covariates beyond temperature (inference).
  - With 10 barrels, any GP on covariates will overfit. Use leave-one-barrel-out only.

### Inferences
- C5 directly addresses a documented weak spot (barrel-to-barrel fclim0) using the field's own standard method (Tijskens/Hertog). This makes it easy to justify to postharvest reviewers.
- It is "ML" only in the light sense of learned latent state with partial pooling.
- **Hardest baseline:** the current shared-θ leave-one-barrel-out forecast (Study 3m), plus the GP with recalibrated intervals.
- **Success:** paired per-reading log-error improvement on held-out barrels, scored on readings after the assimilation window, beyond a preregistered margin.
- **Kill:** the σ posterior or profile is indistinguishable from 0, or fclim0_b is non-identifiable per 3c-D.
- **Detectability:** the equivalence analysis says 10 barrels cannot resolve differences of 20–50%. Only a large gain from assimilation (e.g. peak-timing error halved) would be detectable. Report it as an estimate with an interval, not a significance claim.

### Gaps
- No ethylene **ODE** with a random or learned initial climacteric state was found. Searches:
  - "biological age Tijskens Hertog nonlinear mixed effects biological variance fruit batch"
  - "ethylene production model apple biological age random effect mixed effects Hertog ripening kinetics"
  - "Hertog Lammertyn tomato biological variation postharvest colour batch biological age random effect 2004 Postharvest Biology Technology"
- A Gwanpua/Hertog Jonagold colour study with fruit-specific random parameters (>95% variability explained, Monte Carlo propagation) appeared only as a snippet. — [Lirias 451544](https://lirias.kuleuven.be/451544) (V3)
- Hertog 2004 tomato full text was not opened (redirect).

## Q3. GP / latent-force correction on one rate, GP discrepancy inside ODEs, shape-constrained rate laws, symbolic regression with model selection

### Takeaway
- **Latent force models** (a GP-driven input inside an ODE) were designed for scarce data and have biological precedents with short, uneven time series. Closed-form inference exists only for *linear* ODEs, so for the nonlinear Gwanpua switch they become a basis-function or MAP problem. That is still small, but no longer "plug-in".
- **Sparse model selection with information criteria** (SINDy + AIC) is a clean way to choose among a handful of alternatives for one term.
- Published evidence for both comes from canonical or synthetic systems. No application to ripening ODEs was found.

### Cited Findings
**Latent force models (LFMs)**
- They combine mechanistic differential equations with GP components.
- Motivation: purely data-driven methods struggle when data are scarce relative to model complexity, or when extrapolation is needed.
- Applications include computational biology.
- Álvarez, Luengo & Lawrence 2009, AISTATS, PMLR 5:9-16. — [PMLR page](https://proceedings.mlr.press/v5/alvarez09a.html) (V2)
- The linear case was extended in *IEEE TPAMI* 35(11) 2013 (arXiv:1107.2699). It can be recast as GP regression using matrix exponentials and Lyapunov equations instead of numerical integration. — [arXiv 1107.2699 / White Rose](https://eprints.whiterose.ac.uk/id/eprint/120149/) (V3)

**Honkela et al. 2010 (PNAS 107:7793-7798, doi:10.1073/pnas.0914285107)**
- A GP prior on an unobserved regulator activity inside a linear ODE transcription model.
- It needs only wild-type time series; the `tigre` package handles "short, unevenly sampled" series.
- It is limited to a single regulator. — [Manchester record via search](https://research.manchester.ac.uk/en/publications/model-based-method-for-transcription-factor-target-identification/) (V3)

**SINDy + information criteria**
- Mangan, Kutz, Brunton & Proctor 2017 (*Proc R Soc A*, doi:10.1098/rspa.2017.0009) generate candidate models by sparse regression, keep those near the Pareto front, and rank them by AIC/BIC into strong, weak or no support.
- Tested on SEIR, Lorenz and other canonical systems.
- The abstract gives no data-quantity or noise requirement. — [arXiv:1701.01773](https://arxiv.org/abs/1701.01773) (V2)
- A search snippet notes the Pareto front may lack a sharp elbow, which weakens automatic selection. — [ar5iv full text via search](https://ar5iv.labs.arxiv.org/html/1701.01773) (V3)

**Universal differential equations**
- Rackauckas et al. 2020 (arXiv:2001.04385) frame UDEs as embedding learned terms in mechanistic equations: "a model is worth a thousand datasets".
- The abstract gives no small-data numbers. — [arXiv:2001.04385](https://arxiv.org/abs/2001.04385) (V2)
- Project context: Study 1 already ran a UDE softening term. It was non-inferior but failed on an unseen treatment, and its symbolic law was not identifiable (brief).

**Shape-constrained networks**
- The Monotonic Taylor NN (arXiv:2410.02258) enforces monotonicity by architecture or penalty. It is reported as more robust than unconstrained networks on small data. — [search result](https://arxiv.org/pdf/2410.02258) (V3)
- Monotonic GP: the constraint fades in extrapolation (V2, see Q1).

### Candidate cards

**C7. Time-varying latent multiplier on `kclim` (GP or LFM-style correction)**
- **What it is:**
  - `kclim(t) = kclim_Arr(T) * exp(g(t))`, with g a GP (squared-exponential, length-scale of days) or a 5–8-function basis expansion with a Gaussian prior (e.g. Hilbert-space GP approximation; inference).
  - Shared across barrels at a temperature, or per barrel with pooling.
- **Plug point:** `rhs`, `ripening_change`. It targets structured residuals around peak timing.
- **Evidence:** LFM theory (V2). Biological precedent with short series (V3). No measured gain on a nonlinear ODE with tiny data was found.
- **Failure modes:**
  - g(t) can absorb anything, including fclim0 and Vmax differences, so it collides with C5 and with θ.
  - A time-indexed correction cannot extrapolate to a new temperature or treatment — the same failure as Study 1.
  - It is a forecast tool only if g is shared and its posterior shrinks.
- **Inference:** use as a *diagnostic*. If posterior g(t) is near zero except at the peak, that localises the misspecification. Do not use it as a headline forecaster.

**C8. Sparse/IC model selection over a small library for the switch term**
- **What it is:**
  - Library for `ripening_change`: `kclim * G^n/(K^n+G^n) * f^a * (1-f)^b`, with n ∈ {1, 2}, a and b ∈ {0.5, 1, 2}, and K fixed at the published value or free (about 10–20 candidates).
  - Fit each by least squares (not derivative-based SINDy, which needs dense noise-free derivatives the barrels do not have; inference).
  - Rank by leave-one-barrel-out error plus AICc, following Mangan 2017's strong/weak/no-support grouping.
- **Plug point:** `rhs`, `ripening_change`.
- **Evidence:** canonical systems only (V2).
- **Failure modes:**
  - With 4–7 readings per barrel, several candidates will tie (no elbow).
  - Changing K would require a literature-anchored Km, and the project rules forbid inventing fruit-level Km values. Keep K fixed or treat it as a scale-only free parameter, not a Km claim.
- **Runtime:** 20 candidates × 10 folds × 4 starts ≈ 800 refits, i.e. hours on 14 cores with joblib.
- **Novelty:** not found for ethylene ODEs.

### Inferences
- C8 is more defensible than C7 because each candidate is mechanistic and interpretable. The outcome "the published f(1-f)·G/(K+G) form is not beaten" is itself a reportable result.
- C7 is likely to repeat Study 1's failure (fits, does not transfer). It should be limited to a residual-localisation diagnostic.

### Gaps
- No LFM, GP-in-ODE or SINDy application to ethylene or ripening kinetics was found. Searches:
  - "latent force models Alvarez Luengo Lawrence Gaussian process differential equations"
  - "Mangan 2017 model selection dynamical systems sparse regression information criteria SINDy"
  - "hybrid model neural network fruit ripening mechanistic postharvest grey-box"
- PySR (symbolic regression) was not opened. No evidence on it is given here.
- Quantitative small-data performance of LFMs on *nonlinear* ODEs was not found in the sources opened.

## Q4. Hybrid-modelling successes (bioprocess, PK/PD, crop, food/postharvest 2015–2026): typical gains and data sizes

### Takeaway
Measured gains from inserting a learned component into *one* term of a mechanistic ODE are real but mostly reported on single case studies, preprints or synthetic data.
- The cleanest number found is a polymerization hybrid neural ODE trained on as few as 10 measurements, with an unseen-condition RMSE of 0.013 vs 0.31 for a pure neural ODE. That comparison is against *black-box* baselines, not against the mechanistic model alone.
- The bioprocess review literature itself warns that hybrids are not automatically better.
- Food/postharvest SciML papers (2022–2026) report improvement only qualitatively in their abstracts.
- The quantified postharvest successes are the biological-age random-effect models (Q2).

### Cited Findings
**Polymerization hybrid neural ODE (Almanasreh, Mitsos & Cramer, June 2026, arXiv:2606.02145)**
- Only the "effective radical concentration" closure is learned; mass balances and other reactions stay mechanistic.
- Trained on as few as 10 measurements.
- Under noisy, unseen operating conditions: RMSE 0.013 (hybrid NODE) vs 0.31 (pure NODE) vs 0.68 (feed-forward). Single case study. — [arXiv:2606.02145](https://arxiv.org/abs/2606.02145) (V2)

**Bioprocess review (von Stosch, Oliveira, Peres & Feyo de Azevedo 2014)**
- *Comput Chem Eng* 60:86-101, doi:10.1016/j.compchemeng.2013.08.008.
- The review covers parameter identification and applications to monitoring, control, optimisation and scale-up.
- A later perspective reports the review's position that hybrids do not automatically yield better results and that rational knowledge integration is what helps. — [U. Porto record](https://repositorio-aberto.up.pt/handle/10216/103038) (V3; full text restricted, claim is second-hand)

**GPs for kinetic parameters in a small-data bioprocess ODE (Espinel-Ríos et al. 2024)**
- GPs were chosen "due to the small dataset size" and for uncertainty.
- A proof of concept on yeast; no gain numbers in the abstract. — [arXiv:2410.18864](https://arxiv.org/abs/2410.18864) (V2)

**PK low-dimensional neural ODEs (Bräm, Nahum, Schropp, Pfister & Koch 2024)**
- *J Pharmacokinet Pharmacodyn*, doi:10.1007/s10928-023-09886-4.
- Low-dimensional NODEs following PK principles were applied to multi-compartment, TMDD and delayed-absorption data.
- They describe the data and "simulate data for new subjects within the observed dosing range", i.e. interpolation only.
- Overfitting and extrapolation are named as the main challenges.
- Hybrid combination with mechanistic models is shown briefly. — [KOPS record](https://kops.uni-konstanz.de/entities/publication/e7545193-f55f-432a-b748-02e763183fda/full) (V2; data sizes not in abstract)

**Food/postharvest SciML (Guo et al. 2026)**
- *PBT* 234:114103, doi:10.1016/j.postharvbio.2025.114103.
- A decision-tree framework for choosing between data-driven, knowledge-driven and SciML models.
- Synthetic decay data and greenhouse tomato visual quality were used. Embedding kinetics improved temporal extrapolation on synthetic data. No numbers in the abstract. — [WUR record](https://research.wur.nl/en/publications/a-generic-scientific-machine-learning-framework-for-fruit-and-veg/) (V2)

**Pear image + logistic hybrid (Guo et al., same group)**
- CNN deep features were fed into a multinomial-logistic quality-decay model for 'Conference' pear firmness.
- The CNN was trained on 7,812 pears (6,250 training / 1,562 validation). This is a large-data hybrid, not a tiny-data one. — [WUR edepot PDF](https://edepot.wur.nl/676988) (V1 for data size; journal and DOI not identified in the text read)

**Small-data hybrid GP state-space models (DataHow, DycoPS 2022)**
- Hybrid GP state-space models for fed-batch cultures, sampled daily.
- Their stated advantage is for "small to mid-size datasets" with near-Gaussian noise. — [DycoPS 2022 paper via search](https://skoge.folk.ntnu.no/prost/proceedings/dycops-2022/files/0079.pdf) (V3)

### Candidate summary (all questions; ranked by expected value per effort for this model)

| # | Insertion | Plug point | Extra params | Evidence of gain (level) | Ethylene/ripening use | Main risk | Runs alongside Study 3c? |
|---|---|---|---|---|---|---|---|
| C5 | Hierarchical fclim0 / biological shift factor (+ assimilation update) | `y0[1]` per barrel | 2 hyper (μ, σ) | 80–95% variance explained in postharvest datasets; mango ethylene R²adj 0.80, n = 16 (V1/V2) | Static logistic ethylene model (mango) only; not ODE (not found) | fclim0–kclim trade-off; 10 barrels | Yes (SciPy, independent of 3c sampler) |
| C1 | Sharpe–Schoolfield high-T multiplier on kclim (or Vmax) | `rates_at` | 2 | Standard in thermal biology (V3); no ethylene numbers | Not found | Only two high-T series; digitisation error | Yes |
| C3 | AICc/LOTO-averaged temperature-form library | `rates_at` | 0–4 per form | rTPC workflow (V3) | Not found | Diffuse weights | Yes |
| C8 | IC-ranked library for the switch term | `rhs` ripening_change | 0–3 | Canonical systems (V2) | Not found | Ties; Km rule | Yes (CPU hours) |
| C7 | GP/LFM time multiplier on kclim (diagnostic) | `rhs` ripening_change | GP hypers | LFM theory, short-series biology (V2/V3) | Not found | Absorbs everything; repeats Study 1 | Yes, as a diagnostic only |
| C6 | Covariate GP/linear model for fclim0 | `y0[1]` | 1–3 | Cucumber R²adj ≈ 94% with 6 batches (V2); kiwifruit NIR (V2) | Not found | No informative covariates in the barrels | Yes |
| C2 | Cardinal (Yan–Hunt/CTMI) replacing Arrhenius | `rates_at` | +1–2 vs Arrhenius | Crop adj. R² 0.75–1.0 (V3) | Not found | Does not nest the published model | Yes |
| C4 | Monotone/shape-constrained NN or GP multiplier | `rates_at` | many | Variance reduction, fades in extrapolation (V2) | Not found | Overkill with about 5 temperatures | Not recommended |

### Inferences
- **Typical gain size:** none of the opened sources reports a paired, fold-honest gain of a one-term hybrid *over its own mechanistic parent* with tens of observations. The large published ratios (e.g. 24× RMSE) are against black-box baselines.
- For this project, a realistic expectation for C1 and C5 is:
  - a large gain only where the parent model is qualitatively wrong (35–40 °C suppression; barrel-specific peak timing);
  - zero to slight gain elsewhere.
- Slight gains will mostly be undetectable with 10 barrels, so studies should be framed as estimation with intervals.
- Every candidate above is "small": one component, under about 200 lines, minutes to hours on 14 CPU cores, SciPy/NumPy only.
- C5 and C1 can run in parallel with the Study 3c work because they need only least squares.
- Preserve earlier verdicts: C7 and C4 overlap Study 1's UDE failure mode and should not be presented as new ML wins.

### Gaps
- No crop-model hybrid (an ML submodel replacing one process in a crop model) was opened. That field was not covered by this pass.
- Full texts of von Stosch 2014 and Bräm 2024 were not accessible (paywall or browser check), so their data sizes and gain numbers are missing.
- PMC pages repeatedly returned a browser-verification screen, which blocked Génard & Gouble ETHY and Bräm full texts.
- No study was found that quantifies a fold-honest gain of a one-term hybrid over its mechanistic parent with fewer than 100 observations in food or postharvest.
