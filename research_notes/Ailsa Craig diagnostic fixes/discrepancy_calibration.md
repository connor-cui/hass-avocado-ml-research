# Calibrating a mechanistic ethylene ODE with strongly autocorrelated misfit and only 6 independent labs

Setting assumed throughout: 5-6 shared ODE parameters, one initial-state parameter per series, a lab scale; weighted least squares on log(y+0.1); 13 series (3-12 points) from 6 labs; leave-one-lab-out (LOLO) scoring. Diagnostics: Durbin-Watson 0.04-0.26 in 7/13 series (lag-1 autocorrelation up to 0.95), nominal 90 % intervals cover 72 %, PIT 11 % below 0.05 and 17 % above 0.95.

Source-verification note: items marked "(verified)" were confirmed in this session from the abstract, publisher record or full text. Items marked "(prior knowledge)" are standard references whose bibliographic details I did not re-fetch here. Check their DOIs before citing them in a paper.

Ranked shortlist (most to least suitable for this tiny-data setting; details and citations follow under each question):

1. **Continuous-time AR(1) / Ornstein-Uhlenbeck (OU) residual error plus a measurement nugget, with the time constant shared across series.** This is the cheapest direct fix for autocorrelation. It is scipy-only, standard in pharmacometrics, and handles irregular sampling.
2. **Treat the per-series initial state and lab scale as random effects (hierarchical) and integrate over them when predicting a held-out lab.** This is probably the biggest source of missing LOLO predictive variance. It can be done in scipy with a Laplace or Monte Carlo approximation; fully Bayesian versions need PyMC/Stan.
3. **Group-level conformal calibration (leave-one-lab-out) on standardized whole-series scores,** used as a check or adjustment layer on top of 1-2. It has a distribution-free guarantee, but with 6 labs only the levels k/7 are reachable. It is numpy-only.
4. **Student-t residuals (fixed low degrees of freedom).** This widens the tails cheaply but does not fix autocorrelation. It is scipy-only.
5. **Kennedy-O'Hagan GP discrepancy shared across labs (a function of time or phase), with constraints.** It can repair systematic shape error, but it is confounded with the parameters and has poorly identified hyperparameters with this little data. Use it only with informative priors, orthogonality, or modularization. Simple versions work in scipy; a full treatment needs PyMC/Stan.
6. **Bayesian stacking / LOGO model weighting.** Useful for combining or comparing error models, but weights from 6 groups are very noisy. scipy for weights.

---

## Q1. Which approach gives calibrated leave-one-lab-out intervals with 6 groups, and what coverage guarantees exist?

### Takeaway
Only conformal methods give finite-sample, distribution-free coverage guarantees, and they need the labs to be exchangeable. With 6 groups, a group-level conformal interval at 90 % is mathematically infinite. The highest finite level with a guarantee is 6/7 ≈ 85.7 %, and the next is 5/7 ≈ 71.4 %. Parametric fixes (OU errors, random effects) have no guarantee but can produce sensible finite intervals. Recommended: build the predictive distribution parametrically (OU + random effects), then use a LOLO group-conformal check or adjustment at an achievable level, and report it as such.

### Cited Findings
- Split/full conformal coverage under exchangeability lies between 1-α and 1-α+1/(n+1) (the upper bound needs continuous scores/no ties); for split conformal n is the size of the calibration set. — (verified) [Tibshirani 2022 conformal slides](https://www.stat.cmu.edu/~ryantibs/talks/conformal-2022.pdf); framework from Lei, G'Sell, Rinaldo, Tibshirani & Wasserman, "Distribution-free predictive inference for regression", JASA 113(523):1094-1111 (2018) — [IDEAS record](https://ideas.repec.org/a/taf/jnlasa/v113y2018i523p1094-1111.html), [arXiv 1604.04173](https://arxiv.org/pdf/1604.04173)
- Jackknife+ (Barber, Candès, Ramdas & Tibshirani): guaranteed coverage ≥ 1-2α under exchangeability and a symmetric fitting algorithm, with no distributional assumption. K-fold CV+: ≥ 1-2α-min{2(1-1/K)/(n/K+1), (1-K/n)/(K+1)}, which is ≥ 1-2α-√(2/n) for any K. In practice both are expected to achieve about 1-α. — (verified, full text) [arXiv 1905.02928](https://ar5iv.labs.arxiv.org/html/1905.02928). Published as Ann. Statist. 49(1):486-507 (2021), DOI 10.1214/20-AOS1965 (prior knowledge; journal details not shown on the arXiv page).
- The conformal quantile is the ⌈(1-α)(n+1)⌉-th smallest score. If α < 1/(n+1), the quantile is +∞ and the interval is unbounded. — (verified) [Barber et al., arXiv 1905.02928](https://ar5iv.labs.arxiv.org/html/1905.02928)
- Dunn, Wasserman & Ramdas extend conformal prediction to two-layer hierarchical data (groups drawn from a distribution of distributions; observations exchangeable within group), e.g. repeated measurements per patient. Their methods are CDF pooling, single subsampling and repeated subsampling. They recommend CDF pooling when asymptotic coverage is acceptable (better set size), and repeated subsampling when a finite-sample guarantee is needed. — (verified abstract) [arXiv 1809.07441](https://arxiv.org/abs/1809.07441v4); JASA 118(544):2491-2502 (2023), DOI 10.1080/01621459.2022.2060112 — [IDEAS](https://ideas.repec.org/a/taf/jnlasa/v118y2023i544p2491-2502.html)
- The "gentle introduction" tutorial says conformal sets have explicit non-asymptotic guarantees. Good for implementation recipes, including normalized/locally weighted scores. — (verified abstract) [Angelopoulos & Bates, arXiv 2107.07511](https://arxiv.org/abs/2107.07511)
- State-space / OU-type models separate process (system) variation from observation error and model temporal autocorrelation directly. — (verified) [Auger-Méthé et al. 2021, Ecol. Monogr. 91(4):e01470, DOI 10.1002/ecm.1470](https://arxiv.org/abs/2002.02001v3)

### Inferences
- **Arithmetic for 6 labs (from the quantile rule above):** with n = 6 group-level scores, the reachable conformal levels are 1/7 to 6/7. ⌈0.9·7⌉ = 7 > 6, so a 90 % group-conformal interval is infinite. ⌈0.8·7⌉ = 6, so 80 % and 85.7 % both use the largest of the 6 scores and give a guarantee of 85.7 %. 70 % uses the 5th score and guarantees 71.4 %. Jackknife+ with n = 6 at α = 0.1 guarantees only ≥ 80 %, and it also needs ⌈0.9·7⌉ ≤ 6, so it is infinite as well. **No method gives a distribution-free guaranteed finite 90 % LOLO interval with 6 labs.**
- **Point-level pooling does not rescue this.** Pooling residuals from all held-out points (about 100 points) gives fine-grained quantiles, but points within a lab, and especially within an autocorrelated series, are not exchangeable with each other. The guarantee therefore fails. Dunn et al.'s CDF pooling is the principled version, and its coverage is only asymptotic in the number of groups. With 6 groups, treat it as a heuristic.
- **Recommended conformal design for this project:** make each lab's (or series') score a single number, the maximum over its time points of |standardized residual| = |log(y+0.1) - prediction| / predictive SD. The predictive SD comes from the parametric model (OU + random effects), so this is "locally weighted"/normalized conformal. The resulting band is simultaneous: it covers a whole held-out trajectory, which is the natural target when errors are autocorrelated. The guarantee is ≥ 85.7 % per held-out lab trajectory if labs are exchangeable. Report the guarantee and note that lab exchangeability is questionable, because temperature is confounded with lab in this dataset.
- **Exchangeability caveat specific to this data:** conformal guarantees are marginal over "a new lab drawn like the old ones". With temperature confounded with lab, a held-out lab at an extrapolated temperature is not exchangeable with the others, so the guarantee does not apply to it.
- **What actually fixes the 72 % coverage** is most likely a combination of: (a) predictive variance that omits the random-effect variance of the held-out lab's initial state and scale (if those are set to point values in LOLO); (b) autocorrelation, which makes the fitted residual variance and parameter SEs too small (Q2); and (c) systematic shape bias (the PIT is asymmetric, with 17 % above 0.95 against 11 % below 0.05, so observations exceed predictions more often). Item (c) is structural error, and no variance model removes the bias. It can only be represented as wider, honest intervals or a discrepancy term (Q3).
- **Uncertainty of the 72 % estimate itself:** coverage is computed on autocorrelated points from 6 labs, so its effective sample size is small. Use a lab-level (cluster) bootstrap to put a CI on observed coverage before concluding miscalibration magnitude.

### Gaps
- I did not extract the exact finite-sample bound for Dunn et al.'s single and repeated subsampling from the full text. It is believed to be 1-α for single subsampling and ≥ 1-2α for repeated subsampling, but this is unverified. Check Section 3 of arXiv 1809.07441 before citing.
- I found no paper studying conformal LOLO calibration specifically with about 6 groups in a mechanistic-ODE or postharvest setting.

---

## Q2. How do AR / OU error models change estimates and standard errors in nonlinear ODE regression with 3-12 points per series? Applications?

### Takeaway
Adding AR(1)/OU errors usually changes the point estimates only modestly, but it substantially increases the parameter standard errors and the residual (process) variance estimate. Ignoring positive autocorrelation makes SEs too small and intervals too narrow. With 3-12 points per series, the autocorrelation parameter cannot be estimated per series and must be shared across all series (one OU time constant), or fixed or given a prior. Monolix's own documentation warns that rich data are needed. Pharmacometrics (NONMEM/Monolix) and fruit-growth studies use exactly this structure.

### Cited Findings
- Karlsson, Beal & Sheiner (1995) proposed a residual model in which the correlation between two errors decays exponentially with the time between them (the continuous-time AR(1)/OU form), along with replicate-error and time-varying-magnitude models. The motivation: residual error in population PK/PD fits is usually much larger than assay error. Modelling the autocorrelation gave more accurate variability-parameter estimates, and a time-constant error model fit to time-varying error biased all population parameters. — (verified abstract) [J. Pharmacokinet. Biopharm. 23(6):651-672, DOI 10.1007/BF02353466](https://link.springer.com/doi/10.1007/BF02353466)
- Monolix supports AR(1) residual autocorrelation (checkbox "r") on regular or irregular time grids. The correlation decreases exponentially with the time gap, and the docs say rich data (many time points per individual) are required to estimate it properly. — (verified) [Monolix error-model documentation](https://monolix2016.lixoft.com/data-and-models/errorModel); [Monolix docs](https://monolix.lixoft.com/?p=16625)
- The 2018 AAPS J residual-diagnostics paper from the Karlsson group lists the extended residual models routinely screened in pharmacometrics: autocorrelated errors (AR(1) with a correlation half-life t½), dynamic transform-both-sides, inter-individual variability on residual error, power error, t-distributed errors and time-varying error magnitude. — (verified snippet) [AAPS J 20:81, DOI 10.1208/s12248-018-0240-7](https://link.springer.com/10.1208/s12248-018-0240-7)
- SDE (stochastic differential equation) versions of ODE models in NONMEM split intra-individual error into measurement noise (uncorrelated, e.g. assay) and system noise (structural misspecification). This is done to account for serially correlated residuals from model misspecification, and the method doubles as a diagnostic for locating model deficiencies. With no system noise it reduces to the ODE model. Estimation uses an extended Kalman filter. — (verified abstract) [Tornøe et al. 2005, Pharm. Res. 22(8):1247-1258, DOI 10.1007/s11095-005-5269-5](https://link.springer.com/doi/10.1007/s11095-005-5269-5); [PAGE abstract](https://www.page-meeting.org/Abstracts/stochastic-differential-equations-in-nonmem/)
- Classic nonlinear regression with AR errors: Glasbey (1980), "Nonlinear regression with autoregressive time series errors", Biometrics 36:135-139 (DOI 10.2307/2530503 per the search record), and Glasbey (1979), "Correlated residuals in non-linear regression applied to growth data", JRSS-C 28(3):251-259. A later paper summarizes the literature: neglecting autocorrelation has little impact on the regression coefficients, but their standard errors are considerably underestimated (citing Glasbey 1980 and Bender & Heinemann 1995). — (verified secondary citation) [Bender, CMMM 2(2)](https://emis.univie.ac.at/journals/HOA/CMMM/Volume2_2/378679.pdf); [Glasbey 1979 RePEc](https://econpapers.repec.org/RePEc:bla:jorssc:v:28:y:1979:i:3:p:251-259)
- Plant/fruit applications (nonlinear growth curves with AR(1) errors, detected with Durbin-Watson):
  - 'Dwarf green' coconut cavity growth showed positive residual autocorrelation (Durbin-Watson) and was modelled with AR(1) residuals. — (verified abstract) [SciELO, Rev. Ciênc. Agron.](https://scielo.br/j/rca/a/pCR7LmBrXpy5K7tpxYFrT7h/?lang=en)
  - In cashew fruit, a logistic model with AR(1) errors was judged most adequate. — (verified abstract) [Rev. Bras. Frutic. 2016](https://doaj.org/article/bf763f4dfb9d49d38aa883aff2622bd6)
  - In cacao fruit growth, modelling AR(1) errors gave a significant reduction in residual SD, and the authors note that fruit-growth studies often skip residual analysis. — (verified abstract) [AGRIS record](https://agris.fao.org/search/en/records/6474784f2d3f560f80ad7d21)
- R's nlme provides corCAR1, a continuous-time AR(1) correlation for irregular times, inside nonlinear mixed models (Pinheiro & Bates 2000). — (prior knowledge) [nlme corCAR1 docs](https://www.rdocumentation.org/packages/nlme/topics/corCAR1). The continuous-time AR(1) for unequally spaced longitudinal data dates to Jones & Boadi-Boateng 1991, Biometrics 47:161-175, DOI 10.2307/2532504 (prior knowledge).

### Inferences
- **Model to implement (scipy/numpy only).** For series s with times t_1..t_m and residuals r = log(y+0.1) - log(f(t;θ,x0_s,scale_lab)+0.1), use
  Cov(r_i, r_j) = σ_p² · exp(-|t_i - t_j| / τ) + σ_m² · w_i⁻¹ · 1[i=j].
  Here σ_p² is the process/structural variance, τ the correlation time (equivalently ρ = exp(-Δt/τ), or a half-life t½ = τ·ln2), and σ_m² with weights w_i the measurement nugget. The negative log-likelihood per series is ½[rᵀΣ⁻¹r + log|Σ| + m log 2π], via `scipy.linalg.cho_factor`/`cho_solve`. Sum it over series and optimize θ, the x0's, the scales and (σ_p, σ_m, τ) with `scipy.optimize.minimize` on log-transformed variance parameters. With one shared τ, one σ_p and one σ_m, this adds only 2-3 parameters overall.
- **Why τ must be shared:** a series with 3 points has 2 lag pairs. A per-series ρ is essentially unidentifiable and tends to pile up at the boundary (0 or 1). Monolix's "rich data" warning (above) points the same way. Share τ across all 13 series; alternatively put a weakly informative prior on τ relative to the sampling interval, or profile the likelihood over a grid of τ and report it.
- **Expected effect on estimates:** point estimates of θ will move somewhat, because the GLS-type weighting down-weights clustered points within runs of same-sign residuals. The bigger effect is that SEs of θ grow and the estimated total residual variance (σ_p² + σ_m²) rises, consistent with the Glasbey/Bender summary. As a rough guide (standard AR(1) result, prior knowledge), positive lag-1 correlation ρ inflates the variance of a mean by about (1+ρ)/(1-ρ). At ρ = 0.9 that is a factor of 19, so the effective number of independent points per series is tiny.
- **Effect on LOLO intervals:** for a held-out lab no residuals are observed, so the OU term cannot be "conditioned on". It contributes its marginal variance σ_p² to every point, plus the inflated parameter uncertainty. It also implies that misses come in runs (whole stretches of a series outside the band), which is what the PIT tails and low DW already show. Correct uncertainty for a trajectory therefore needs simultaneous bands or joint scoring, not pointwise intervals alone.
- **Interaction with the per-series initial state and lab scale:** if τ is long relative to a series' span, the OU term behaves like a per-series random offset and becomes confounded with x0_s and the lab scale (the same identifiability problem as Q3). Check the profile likelihood of τ and the correlation of the estimates of τ, σ_p and the scale.
- **Hierarchical random effects (ranked #2):** treat x0_s ~ N(μ_x0, ω_x0²) and log scale_lab ~ N(0, ω_lab²). Within the fit this is a penalized likelihood (MAP), as `scipy` can do; a Laplace approximation or full Bayes is needed for ω estimates. For a held-out lab, predict by drawing x0 and scale from these distributions. Plugging in a point value omits that variance. With only 6 labs, ω_lab is poorly determined, so report its profile or posterior. Full Bayes (PyMC/Stan) is optional but makes this cleaner.
- **SDE/state-space alternative:** an SDE version of the ODE (system noise on the states, with an extended Kalman filter) is the more mechanistic analogue of the OU residual (Tornøe et al.). It requires writing a Kalman filter for the 5-6 state ODE. That is feasible in numpy but more work, and with 3-12 points per series the extra noise parameters are unlikely to be identifiable. It is lower priority than the OU residual.

### Gaps
- I found no postharvest ethylene or ripening ODE paper that explicitly used AR/OU residual errors. The plant examples above are empirical fruit-growth curves, not mechanistic ripening ODEs.
- I did not obtain full text quantifying how much SEs change for 3-12 point series. Glasbey 1980's numerical results were not accessed.

---

## Q3. Risks (confounding GP discrepancy with parameters) and recommended mitigations

### Takeaway
A Kennedy-O'Hagan GP discrepancy fixes in-sample prediction but, with vague priors, it is confounded with the calibration parameters. The parameters can then be wrong (biased) yet look precise, and extrapolation (exactly what LOLO tests) is unreliable. Mitigations: informative or constrained discrepancy priors, orthogonality between discrepancy and the parameter gradient, projection/L2 calibration, modular ("cut") fitting, and keeping the discrepancy structure simple and shared. With 13 short series, use at most a single shared, smooth discrepancy in time or phase with a strongly informative prior, or skip the GP and report structural error through the OU variance.

### Cited Findings
- Brynjarsdóttir & O'Hagan (2014): ignoring model discrepancy gives biased and over-confident parameter estimates. Modelling the discrepancy as a GP corrects predictions within the range of the data, but recovering the true physical parameters requires realistic (informative) prior information about the discrepancy. Demonstrated on a "simple machine" example. — (verified abstract) [Inverse Problems 30:114007 (2014), DOI 10.1088/0266-5611/30/11/114007](https://inis.iaea.org/records/cbkr0-am688); [O'Hagan abstract page](https://tonyohagan.co.uk/academic/abs/simmach.html). O'Hagan's slides also say that, without discrepancy, extrapolation is unreliable. — [Warwick 2015 slides](https://text.www2.warwick.ac.uk/fac/sci/maths/research/events/2014-15/nonsymposium/uccm/inverting_imperfect_model_-_warwick_-_february_2015.pdf)
- A later review summarizes the result: ignoring discrepancy gives biased, overconfident estimates, and good parameter recovery and extrapolation need meaningful discrepancy information. — (verified) [Review, arXiv 2611.29567](https://arxiv.org/pdf/2611.29567). Brynjarsdóttir & O'Hagan used a constrained GP to inject prior discrepancy information. — [arXiv 2208.00124](https://arxiv.org/pdf/2208.00124)
- Plumlee (2017) proposes Bayesian calibration with a discrepancy prior orthogonal to the gradient of the computer model. This reduces the confounding between discrepancy and parameters and reduces calibration-parameter uncertainty under conditions. — (verified abstract) [JASA 112(519):1274-1285, DOI 10.1080/01621459.2016.1211016](https://econpapers.repec.org/RePEc:taf:jnlasa:v:112:y:2017:i:519:p:1274-1285); follow-ups: [arXiv 1910.11518](https://arxiv.org/pdf/1910.11518), [Bayesian projected calibration, arXiv 1803.01231](https://arxiv.org/pdf/1803.01231)
- The original framework: Kennedy & O'Hagan (2001), "Bayesian calibration of computer models", JRSS-B 63(3):425-464, DOI 10.1111/1467-9868.00294. — (prior knowledge)
- L2-projection ("efficient") calibration defines the parameter as the value minimizing the L2 distance between model and reality, which makes it identifiable. — (prior knowledge) Tuo & Wu (2015), Ann. Statist. 43(6):2331-2352, DOI 10.1214/15-AOS1314.
- Identifiability of calibration vs discrepancy, and the benefit of multiple responses: Arendt, Apley & Chen (2012), J. Mech. Des. 134(10):100908, DOI 10.1115/1.4007390. — (prior knowledge)
- Modularization / "cut" Bayesian inference stops a flexible discrepancy from feeding back into the physical parameters: Liu, Bayarri & Berger (2009), Bayesian Analysis 4(1):119-150, DOI 10.1214/09-BA404. — (prior knowledge)
- In pharmacometrics, SDE system noise is explicitly interpreted as absorbing structural misspecification, which makes it a discrepancy term. — (verified) [Tornøe et al. 2005](https://www.page-meeting.org/Abstracts/stochastic-differential-equations-in-nonmem/)

### Inferences
- **OU residual = simplest KOH discrepancy.** An OU/AR(1) residual is a zero-mean GP discrepancy with an exponential (Matérn-1/2) kernel, independent across series. It therefore carries the same confounding risk, which grows with τ. With short τ it mostly changes the error structure; with long τ it starts absorbing level and shape differences that should inform θ, x0 and the scale.
- **Specific confounding risks here:**
  - The "slow rise / high pre-climacteric level" bias identified in the diagnosis could be absorbed by a discrepancy instead of informing the rate parameters. That would make θ look more certain and "fixed" while the model's structural fault stays hidden.
  - A per-series GP with 3-12 points has unidentifiable hyperparameters, since the length scale and variance trade off against x0_s.
  - In LOLO, a discrepancy learned per series contributes nothing to the mean for the held-out lab; it only adds prior variance. Only a discrepancy shared across labs (e.g. δ(t) or δ(phase relative to peak)) can correct the mean for a new lab, and that is the version most confounded with θ.
- **Mitigations, ordered for this project:**
  1. Fix or constrain τ and σ_p using information outside the fold. Never tune them on the held-out lab.
  2. Prefer a discrepancy defined on a biologically meaningful axis (time since climacteric onset) with δ = 0 at t = 0, consistent with Brynjarsdóttir & O'Hagan's constrained-GP idea.
  3. Use Plumlee-style orthogonality or Tuo-Wu projection, so θ keeps its "best-fit" meaning.
  4. Fit modularly: θ first with the OU likelihood, then the discrepancy given θ (cut).
  5. Always report θ with and without the discrepancy term. A large shift means confounding; report it rather than hide it.
- **Implementability:** a shared δ(t) GP with fixed hyperparameters is just a bigger covariance matrix in the same Cholesky likelihood (scipy). Learning hyperparameters with priors, or doing proper cut inference, is easier in PyMC/Stan.

### Gaps
- I did not verify the full theorem in Plumlee 2017 (abstract only) or the full Brynjarsdóttir & O'Hagan text.
- I found no worked example of KOH discrepancy for a fruit-ripening or plant ODE.

---

## Q4. Robust likelihoods (Student-t) and Bayesian stacking: role and limits

### Takeaway
Student-t errors widen the tails and reduce outlier influence. They match the two-sided PIT tail excess partly, but do nothing for autocorrelation, so use them only together with OU errors and fixed degrees of freedom. Stacking (or simple LOGO weighting) of the candidate error models by out-of-group log score or CRPS is principled in the "M-open" setting (no candidate model is true). With 6 groups, though, the weights are noisy, so report per-lab paired score differences rather than relying on the weights alone.

### Cited Findings
- Pharmacometric screening includes t-distributed residuals (symmetric heavy tails). In Dosne, Bergstrand & Karlsson (2016), a t-distribution significantly improved 5 of 10 models, with estimated degrees of freedom between 3 and 9. — (verified snippet) [AAPS J 2018 DOI 10.1208/s12248-018-0240-7](https://link.springer.com/10.1208/s12248-018-0240-7); [J. Pharmacokinet. Pharmacodyn. DOI 10.1007/s10928-015-9460-y](https://link.springer.com/10.1007/s10928-015-9460-y)
- Robust t-distribution modelling: Lange, Little & Taylor (1989), JASA 84(408):881-896, DOI 10.1080/01621459.1989.10478852. — (prior knowledge)
- Stacking of predictive distributions (Yao, Vehtari, Simpson & Gelman 2018) chooses weights that maximize a proper scoring rule of leave-out predictions. It is recommended over Bayesian model averaging in the M-open setting, where BMA is also sensitive to priors through marginal likelihoods. Pseudo-BMA with Bayesian bootstrap is an approximate alternative. — (verified) [Bayesian Analysis 13(3):917-1007, DOI 10.1214/17-BA1091](https://projecteuclid.org/euclid.ba/1516093227); [arXiv 1704.02030](https://arxiv.org/pdf/1704.02030)
- Discussion of that paper notes that linear mixtures of predictive distributions cannot reproduce truths generated by other mechanisms, such as convolutions. — (verified) [Yoo discussion, arXiv 1806.11427](https://arxiv.org/pdf/1806.11427)

### Inferences
- With 3-12 points per series, estimating ν (the degrees of freedom) is unreliable. Fix ν (e.g. 4-5, within the 3-9 range reported in pharmacometrics) and report sensitivity.
- A t-likelihood combined with OU correlation means a multivariate-t per series. This is scipy-implementable via `scipy.stats.multivariate_t`, or by hand with the Cholesky factor.
- For stacking or comparison with 6 groups, score each lab's whole held-out series jointly: log of the multivariate predictive density, or CRPS/energy score. Pointwise sums are inappropriate here because, under correlated errors, the pointwise sum double-counts information. Solve the weights with `scipy.optimize` over the simplex (softmax parameterization). Report the 6 per-lab score differences between models, since 6 paired numbers are more honest than one weight vector.

### Gaps
- I did not find a source quantifying how unreliable stacking weights are with about 6 groups. The claim that they are noisy is an inference from the small number of folds.

---

## Q5. What should a paper report, and how to report structural error honestly?

### Takeaway
Report calibration and sharpness together: coverage at several nominal levels (pointwise, and simultaneous per series) with lab-cluster bootstrap CIs, PIT histograms, a proper score (CRPS or the weighted interval score, plus log score), mean interval width, and per-lab breakdowns. State explicitly which part of the predictive variance is structural (σ_p², τ, discrepancy) versus measurement, and show results with and without that term, so readers can see the error was quantified rather than absorbed.

### Cited Findings
- Forecast evaluation should maximize sharpness subject to calibration. Diagnostics: PIT histogram (probabilistic calibration), marginal calibration plots, sharpness diagrams and proper scoring rules. Calibration is a joint property of forecasts and outcomes; sharpness is a property of the forecasts only. — (verified) [Gneiting, Balabdaoui & Raftery 2007, JRSS-B 69(2):243-268](https://ideas.repec.org/a/bla/jorssb/v69y2007i2p243-268.html); [PDF](https://sites.stat.washington.edu/people/raftery/Research/PDF/Gneiting2007jrssb.pdf)
- Strictly proper scoring rules, CRPS, and the interval score (width plus penalty 2/α times the distance by which the observation falls outside the interval): Gneiting & Raftery (2007), JASA 102(477):359-378, DOI 10.1198/016214506000001437. — (prior knowledge)
- Weighted interval score (WIS) as a CRPS approximation from a set of central intervals: Bracher, Ray, Gneiting & Reich (2021), PLoS Comput. Biol. 17(2):e1008618, DOI 10.1371/journal.pcbi.1008618. — (prior knowledge)
- Monitoring that residual error well above assay error signals misspecification, and modelling it explicitly (replicate, autocorrelated, time-varying components): [Karlsson et al. 1995](https://link.springer.com/doi/10.1007/BF02353466). SDE system noise is used as a diagnostic that locates model deficiencies: [Tornøe et al. 2005](https://www.page-meeting.org/Abstracts/stochastic-differential-equations-in-nonmem/).
- Ignoring discrepancy gives over-confident parameters; absorbing it with vague priors can hide a wrong parameter. — [Brynjarsdóttir & O'Hagan 2014](https://inis.iaea.org/records/cbkr0-am688)

### Inferences (recommended reporting checklist)
1. **Coverage** at 50/80/90/95 % pointwise, and the fraction of held-out series fully inside a simultaneous band, per lab and pooled, with lab-cluster bootstrap CIs. Explicitly note that 6 labs give coarse resolution.
2. **PIT histogram** (pooled and by phase: pre-climacteric, rise, peak, decline). Report the lower and upper tail fractions separately, because the asymmetry (11 % vs 17 %) is evidence of bias rather than just under-dispersion.
3. **Proper scores:** CRPS (closed form for Gaussian predictive on the log scale) or WIS, plus the joint log predictive density per held-out lab. Report paired per-lab differences between error models.
4. **Sharpness:** mean and median interval width on the log scale (and back-transformed). A model that "fixes" coverage only by very wide intervals should be visible as such.
5. **Residual structure after the fix:** whitened residuals (L⁻¹r using the fitted Cholesky factor) with ACF/DW. These should look approximately independent if the OU model is adequate. With 3-12 points, show this as a pooled lag plot rather than per-series DW tests, which are unreliable for such short series.
6. **Structural-error statement:** report σ_p, τ (or t½), σ_m, and the share of predictive variance that is structural. Give θ estimates and SEs under the independent and OU likelihoods side by side. Where a discrepancy or conformal adjustment is applied, label intervals as "model + structural-error allowance", not as model skill.
7. **Guarantee language:** if group-conformal is used, state the exact guarantee (e.g. ≥ 6/7 for a held-out lab trajectory, assuming lab exchangeability), why 90 % is unattainable with 6 labs, and that temperature–lab confounding weakens exchangeability. Keep "calibration is not validation" explicit.

### Gaps
- I found no postharvest or plant-modelling paper that reports this full set (coverage + PIT + CRPS + width) for a mechanistic ODE; the checklist is assembled from the general forecasting literature.
