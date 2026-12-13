# Bias of joint-mode (joint MAP / h-likelihood) estimates in NLME models with few groups, and corrections

Context: an Arrhenius ODE ripening model, 8 ethylene series at 3 temperatures, a per-series random effect (log time-scale lt_i ~ N(0, tau^2) and/or a logit maturity offset) with tau FIXED, fitted by joint maximisation over (theta, sigma, b). Synthetic studies show Ea biased upward by +3 to +8 kJ/mol (truth 59, SD about 5) and sigma underestimated by 5-13 %. A Laplace correction is already coded as an option.

Status: complete for this pass (13 Dec 2026). The "Cited findings" lists contain only claims checked against a fetched page or search record this session. Formulas I derived myself, and references I know but did not open this session, are labelled as such under "Inferences".

---

## Q1. Why is joint-mode estimation biased with few groups, and when is the fixed-effect bias nonzero?

### Takeaway
Joint maximisation gives the ML fixed effects only when the random-effect curvature term (the Laplace log-determinant) does not depend on the fixed parameters. That holds in linear mixed models with known variance components. It fails when the model is nonlinear in b, and a log time-scale random effect inside an Arrhenius-scaled ODE is nonlinear in b. Joint maximisation never gives an unbiased residual variance, because it ignores the degrees of freedom the random effects use up. Fixing tau removes the classic PQL problem of variance components shrinking toward zero. Two biases remain: a fixed-effect bias from the theta-dependent log-determinant, and a sigma bias from the degrees of freedom. On top of both sits ordinary finite-sample nonlinear-regression bias (Box 1971), which affects even exact ML.

### Cited findings
- For LMMs with known variance components, joint maximisation of Henderson's joint density over (beta, v) gives the MLE of beta. With unknown variance components it "cannot provide MLEs for the variance components" sigma^2 and lambda. Source: [Lee & Lee, "Statistical Inference for Random Unknowns via Modifications of Extended Likelihood", arXiv:2310.09955v3 (2025)](https://arxiv.org/html/2310.09955v3)
- General condition: joint maximisation of an h-likelihood gives the MLE of the fixed parameters only on a "canonical scale" of the random effects, where the profiled term L_p(v~; theta, y) is independent of theta. Such a scale does not exist in general. Joint maximisation of the original h-likelihood "fails to give optimal estimators" in general, and the paper cites Breslow & Clayton (1993)-type joint algorithms as examples. Sources: [Lee & Lee, arXiv:2310.09955](https://arxiv.org/html/2310.09955v3); [Han, Lee & Kim 2022, "Maximum likelihood imputation", arXiv:2207.09891](https://arxiv.org/pdf/2207.09891), which proposes a "weak canonical scale" built from the Laplace approximation.
- Scale dependence of joint maximisation: in a one-way LMM, putting the RE on the log-normal scale u_i = exp(v_i) changes the joint-mode intercept to ybar + 1, while the Gaussian scale gives ybar. A purely nonlinear reparameterisation of the RE therefore moves the joint-mode fixed effect. Source: [Lee & Lee, arXiv:2310.09955](https://arxiv.org/html/2310.09955v3)
- Little & Rubin (2019), as quoted in the same literature: "maximization of an extended likelihood does not generally give consistent estimates of the parameters (Breslow and Lin, 1995)". Lee & Nelder (2001) and Lee et al. (2006) therefore maximise a modified (adjusted-profile) h-likelihood. Source: [arXiv:2310.09955 PDF](https://pdf.arxiv.org/pdf/2310.09955)
- Breslow & Lin (1995), "Bias correction in generalised linear mixed models with a single component of dispersion", Biometrika 82(1):81-91, doi:10.1093/biomet/82.1.81, and Lin & Breslow (1996, JASA; multiple components) derived asymptotic bias expressions for PQL regression coefficients and variance components with many small clusters. SAS notes that the Laplace and pseudo-likelihood methods give biased variance-component estimates in that model. Sources: [Bohrium record](https://www.bohrium.com/paper-details/bias-correction-in-generalised-linear-mixed-models-with-a-single-component-of-dispersion/812031248464609281-861); [SAS GLIMMIX documentation](https://support.sas.com/documentation/cdl/en/statug/68162/HTML/default/statug_glimmix_details24.htm)
- Review evidence: PQL/MQL "can be severely biased, particularly when the response is discrete and/or the true elements of theta are large". Standard ML variance components in LMMs "can be (heavily) biased towards zero if the number of clusters is small relative to the number of fixed effects". The review gives no formal result on fixed-effect bias under PQL or Laplace. Source: [Maestrini, Hui & Welsh 2024, "Restricted Maximum Likelihood Estimation in GLMMs", arXiv:2402.12719](https://arxiv.org/html/2402.12719v1)
- Pinheiro & Bates (1995), "Approximations to the log-likelihood function in the nonlinear mixed-effects model", J Comput Graph Stat 4(1):12-35, doi:10.1080/10618600.1995.10474663. They compared the Lindstrom-Bates LME (linearisation) approximation, Laplace, Gaussian quadrature and importance sampling. They found LME, Laplace and quadrature centred at the conditional modes (adaptive GQ) accurate and efficient. Importance sampling was accurate but costly. Non-adaptive quadrature needed many abscissas: on the orange-tree data 10 nodes gave the worst log-likelihood and 200 nodes nearly matched the exact value. Laplace, importance sampling and mode-centred quadrature are closely related. Sources: [scilit abstract](https://scilit.com/publications/43ddc98a18f74b947add8ff87a9d4b8b); [typeset PDF](https://typeset.io/pdf/approximations-to-the-log-likelihood-function-in-the-30ub6xsa3z.pdf); [SAS NLMIXED documentation](https://support.sas.com/documentation/cdl/en/statug/66859/HTML/default/statug_nlmixed_details02.htm)
- Box (1971), "Bias in nonlinear estimation", JRSS-B, pp. 171-201. SAS cites the volume as 32; it is usually cited as 33(2). Box's bias is the standard diagnostic of finite-sample bias of nonlinear least-squares estimates, even without random effects. It depends only on the parameter-effects curvature array, so reparameterisation can reduce it. Intrinsic curvature cannot be changed by reparameterisation, and parameter-effects curvature is usually the larger part. Source: [SAS NLIN documentation, measures of nonlinearity](https://support.sas.com/documentation/cdl/en/statug/63962/HTML/default/statug_nlin_sect020.htm); [SAS NLIN details](https://support.sas.com/documentation/cdl/en/statug/66859/HTML/default/statug_nlin_details02.htm)

### Inferences (my derivations; please check)
- **Exact objectives.** With tau fixed, the joint objective for series i is
  J_i(theta, sigma, b_i) = sum_j log N(y_ij; f(t_ij; theta, b_i), sigma^2) + log N(b_i; 0, tau^2 I).
  The Laplace marginal is
  l_L(theta, sigma) = sum_i [ J_i(theta, sigma, b^_i) - 0.5 log det( H_i / 2pi ) ],
  where H_i = -d^2 J_i / db_i db_i' at the mode b^_i. Under Gauss-Newton, H_i ~= G_i'G_i / sigma^2 + I / tau^2, with G_i = df/db_i (an n_i x q sensitivity matrix). This is the same construction as TMB's (joint nll at the mode plus a log-det term; [Kristensen et al. 2016](https://www.jstatsoft.org/article/view/v070i05)) and Lee-Nelder's p_v(h).
- **Size of the fixed-effect gap.** d l_L / d theta = dJ/dtheta - 0.5 * sum_i tr( H_i^{-1} dH_i/dtheta ). The joint mode and the Laplace mode therefore differ by roughly
  theta^_J - theta^_L ~= - I_thetatheta^{-1} * 0.5 * sum_i tr( H_i^{-1} dH_i/dtheta ),
  which is a one-step expansion. It is zero only if the sensitivity G_i does not depend on theta. For a log time-scale RE, f(t; theta, b_i) = g( t * exp(-b_i) * k(T_i; Ea) ), so G_i = -t k(T_i; Ea) g'(.) depends on Ea through k(T_i) and through which part of the curve falls inside the sampling window. The joint mode ignores the -0.5 log det H_i penalty, so relative to the marginal ML it is pulled toward Ea values that make the series more sensitive to b_i, i.e. that put more of the climacteric rise inside the observed window. Whether that means upward depends on the design; the observed +3 to +8 kJ/mol is consistent with it but does not prove it.
- **Residual variance: the "missing degrees of freedom".** Joint mode: sigma^2_J = RSS(b^)/N. Setting d l_L / d sigma^2 = 0 with H_i as above gives
  sigma^2_L = RSS / (N - sum_i df_i), with df_i = tr[ (G_i'G_i/sigma^2) (G_i'G_i/sigma^2 + I/tau^2)^{-1} ] in [0, q].
  df_i is the effective number of parameters each random effect uses. A REML-type version also integrates out the p fixed effects (flat prior; Laplace over (beta, b) jointly, which is Lee-Nelder's p_{beta,v}(h)). That gives approximately
  sigma^2_R = RSS / (N - p - sum_i df_i).
  Example: N = 80 points, p = 6 and sum_i df_i up to 16 (8 series, q = 2) gives sqrt(80/58) = 1.17, i.e. up to 17 % inflation of sigma^. That is the same order as the observed 5-13 % underestimation, so the sigma bias is plausibly almost entirely this degrees-of-freedom effect. Check by computing sum df_i at the fit.
- **Three separate bias sources to tell apart in the synthetic study:** (a) the joint-vs-marginal gap, removed by Laplace or AGQ; (b) the sigma degrees of freedom, removed by Laplace or REML; (c) intrinsic finite-sample ML bias (Box-type), which is not removed by any marginal-likelihood method. With only 3 temperatures and Ea in an exponent, (c) can be sizeable. Diagnostic: refit the same synthetic datasets with the Laplace option and with AGQ. Bias that disappears was (a). Bias that stays is (c).
- **Background references I did not open this session** (DOIs from memory; verify before citing):
  - Lindstrom & Bates 1990, Biometrics 46:673-687, doi:10.2307/2532087 (LME/FOCE-type alternating algorithm).
  - Wolfinger 1993, Biometrika 80:791-795, doi:10.1093/biomet/80.4.791 (Laplace for NLME).
  - Vonesh 1996, Biometrika 83:447-452, doi:10.1093/biomet/83.2.447. I recall it showing that Laplace/FOCE estimates are consistent only when both the number of groups AND the observations per group grow. That applies directly to 8 groups.
  - Lee & Nelder 1996, JRSS-B 58:619-678 (h-likelihood); Lee & Nelder 2001, Biometrika 88:987-1006; Lee, Nelder & Pawitan 2006/2017, *Generalized Linear Models with Random Effects: Unified Analysis via H-likelihood* (CRC). These define p_v(h) for fixed effects and p_{beta,v}(h) for dispersion.
  - Meng 2009, Statistical Science 24(3):280-293, "Decoding the H-likelihood".

### Gaps
- I found no paper that derives the joint-mode bias specifically for a random time-scale (time-warping) effect in an ODE model. The direction for this model has to come from the synthetic study.
- I could not open Breslow & Lin (1995) or Vonesh (1996) full text, so their exact bias formulas are not quoted here.

---

## Q2. Which corrections work, and which work best with 5-10 groups?

### Takeaway
With only 1-2 random-effect dimensions per series and 8 series, the exact marginal likelihood is cheap: adaptive Gauss-Hermite quadrature costs 8 x (10-20) ODE solves for q = 1, or about 8 x 49 for q = 2. That removes the joint-vs-marginal gap completely and is better than relying on Laplace alone. Use Laplace or REML-type degrees-of-freedom corrections for sigma. For the bias that is left (finite-sample bias of exact ML), a parametric or iterated bootstrap bias correction and an Arrhenius reparameterisation are the realistic tools. SAEM gives the same exact-ML target with more machinery. In pharmacometric simulations, SAEM and FOCE-I were both nearly unbiased with 40 subjects, but that is far more groups than 8.

### Cited findings
- **AGQ:** Pinheiro & Bates (1995) found quadrature centred at the conditional modes accurate and efficient, and Laplace is closely related (one-node adaptive quadrature). Adaptive GQ built on the Laplace approximation is the default in SAS PROC NLMIXED. Sources: [scilit](https://scilit.com/publications/43ddc98a18f74b947add8ff87a9d4b8b); [SAS NLMIXED](https://support.sas.com/documentation/cdl/en/statug/66859/HTML/default/statug_nlmixed_details02.htm)
- **Comparative evidence (pharmacometrics):** Plan, Maloney, Mentré, Karlsson & Bertrand (2012), "Performance comparison of various maximum likelihood nonlinear mixed-effects estimation methods for dose-response models", AAPS J 14(3):420-432. Eight sigmoid-Emax scenarios with varying sigmoidicity and residual-error model; nine ML methods (FOCE in NONMEM and R, LAPLACE in NONMEM and SAS, AGQ in SAS, SAEM, and others). They found real performance differences and an accuracy-versus-runtime trade-off. I could not open the full text, so no per-method numbers here. Sources: [HAL record](https://www.hal.inserm.fr/inserm-00709829); [PAGE abstract](https://www.page-meeting.org/Abstracts/nonlinear-mixed-effects-estimation-algorithms-a-performance-comparison-for-continuous-pharmacodynamic-population-models/)
- Johansson, Ueckert, Plan, Hooker & Karlsson (PAGE 19, 2010), "New estimation methods in NONMEM 7: evaluation of bias and precision". 500 simulated datasets per model; BAYES, IMP, IMPMAP, ITS, SAEM, FOCE and LAPLACE compared. A companion abstract found LAPLACE/FOCE the most robust. Source: [PAGE abstract](https://www.page-meeting.org/Abstracts/new-estimation-methods-in-nonmem-7-evaluation-of-bias-and-precision/); [robustness abstract](https://www.page-meeting.org/Abstracts/new-estimation-methods-in-nonmem-7-evaluation-of-robustness-and-runtimes/)
- Bertrand, Comets, Laffont, Chenel & Mentré (2009), J Pharmacokinet Pharmacodyn 36(4):317-339, doi:10.1007/s10928-009-9124-x. SAEM (MONOLIX) vs FOCE-I (NONMEM) at N = 40 subjects x 4 samples, null model:
  - V/F bias 0.23 % (SAEM) vs 2.9 % (FOCE-I); residual-error bias -0.3 % vs -1.9 %; omega^2 bias -2.8 % vs -0.6 %.
  - At N = 200: V/F RMSE 3.8 % (SAEM) vs 11.1 % (FOCE-I).
  - FOCE-I failed to converge on 31-50 of 1000 datasets at N = 40; SAEM converged on all.
  Both methods "obtained unbiased estimates" at N >= 40. Source: [PMC3192406](https://pmc.ncbi.nlm.nih.gov/articles/PMC3192406)
- Panhard & Samson (two-level RE simulation, n = 24 and 40 subjects, 1000 trials): "biases and RMSEs of almost all the SAEM estimates are smaller than the FOCE ones" (FOCE via nlme). Source: [PMC2722900](https://pmc.ncbi.nlm.nih.gov/articles/PMC2722900)
- A BMC Med Res Methodol (2017) study with about 6 subjects per dataset found classical FOCE-I estimated PK parameters more reliably than NONMEM BAYES for a simple model. The same source says linearisation methods show significant bias as model complexity grows. Full text not accessible, so no numbers. Source: [doi:10.1186/s12874-017-0427-0](https://link.springer.com/doi/10.1186/s12874-017-0427-0) (search record only)
- **REML-type corrections for variance or dispersion** fall into four classes: approximate linearisation (Breslow & Clayton 1993 REML-PQL, eq. 10: l = -0.5 log det V - 0.5 (xi - X beta)' V^{-1} (xi - X beta) - 0.5 log det(X' V^{-1} X)); Laplace integrated likelihood (eq. 13, including the term -0.5 log det[Z'{W - WX(X'WX)^{-1}X'W}Z + D^{-1}]; e.g. glmmTMB REML); modified profile likelihood (Bellio & Brazzale 2011); and direct score bias correction (Liao & Lipsitz 2002). The review warns there is "no guarantee" that REML reduces bias in GLMMs. Source: [Maestrini, Hui & Welsh 2024](https://arxiv.org/html/2402.12719v1)
- **Simulation-based (iterative bootstrap) bias correction:** Kuk (1995), "Asymptotically unbiased estimation in generalized linear models with random effects", JRSS-B 57(2):395-407. It adjusts any convenient initial estimator, including BLUP/joint-mode ones, by an iterative simulation procedure to obtain an asymptotically unbiased, consistent estimator, and gave nearly unbiased estimates even in difficult settings. Guerrier, Karemera, Orso & Victoria-Feser (2020) link Kuk's iterative bootstrap to indirect inference and show it is a computationally efficient route to the bias-reduced estimator, tested on logistic models with random effects. Kuk corrects the estimate; Liao & Lipsitz (2002) correct the estimating equation. Sources: [Guerrier et al., arXiv:2002.08757](https://arxiv.org/pdf/2002.08757); [MaRDI record](https://portal.mardi4nfdi.de/wiki/Publication:111900)
- **Laplace accuracy:** TMB's Laplace estimates "may have slightly larger bias" than R-INLA. A Laplace ratio approximation gains accuracy because approximation errors partly cancel. Source: [Zimmerman et al. 2021, arXiv:2103.09929](https://ar5iv.arxiv.org/html/2103.09929)

### Inferences and practical recipe (mine)
1. **Replace or validate Laplace with AGQ.** For each series, write b = b^_i + sqrt(2) L_i z_k with L_i = chol(H_i^{-1}) and Gauss-Hermite nodes z_k and weights w_k. Then
   l_AGQ = sum_i [ log sum_k w_k exp( J_i(b_ik) + z_k'z_k ) + 0.5 log det( 2 H_i^{-1} ) ].
   K = 1 reproduces Laplace. Use K = 7-15 per dimension (49-225 nodes for q = 2). Since tau is fixed, nothing else changes. Check that Ea^ is stable from K = 5 to K = 15. If the Laplace and AGQ estimates agree, Laplace is enough.
2. **sigma:** take sigma from the Laplace/AGQ marginal (that applies the sum df_i correction). Add the REML-type fixed-effect correction (N - p - sum df_i), or Laplace-integrate the fixed effects with a flat prior, if an unbiased sigma matters for the predictive intervals.
3. **Bias left in Ea under exact ML** (Box-type):
   - **Reparameterise.** Write k(T) = k_ref exp[-(Ea/R)(1/T - 1/T_ref)] with T_ref near the harmonic mean of the 3 temperatures. This reduces the k_ref-Ea correlation and the parameter-effects curvature (SAS NLIN: reparameterisation changes Box's bias). It changes the bias of k_ref much more than that of Ea, so check it.
   - **One-step parametric bootstrap.** theta^_BC = 2 theta^ - mean_b theta^*_b, with B of about 200 refits simulated from theta^ under the fitted error model and RE distribution.
   - **Kuk iterated version.** theta^(m+1) = theta^(m) + [ theta^_obs - mean_b theta^*_b(theta^(m)) ].
   With bias/SD of about 0.6-1.6 here, correction is worthwhile, but it inflates variance. Evaluate the corrected estimator by RMSE in a second synthetic layer.
   - **Project-rule caution:** AGENTS.md forbids refitting a model with its own generated trajectories treated as independent measurements, and requires final selection to stay anchored to real data. A bootstrap bias estimate is a labelled simulation experiment, not new data, but it should be documented that way and not reported as validation.
4. **Firth-type penalty:** adds 0.5 log det I(theta) (Jeffreys) to the objective, which removes the O(1/n) ML bias in exponential families. For a nonlinear Gaussian NLME it needs the expected information of the marginal model, which is costly and has no evidence base in ODE-NLME. (Background, not verified this session: Firth 1993 Biometrika 80:27-38; Kosmidis & Firth 2009 Biometrika 96:793-804, "Bias reduction in exponential family nonlinear models".)
5. **SAEM** (Monolix, nlmixr2) targets the same exact marginal ML as AGQ. With q <= 2 and tau fixed it offers no statistical advantage over AGQ, and it adds Monte Carlo noise in the log-likelihood (Monolix estimates it by importance sampling). Its strength in the pharmacometric studies is at N >= 24-40 subjects.
6. **Ranking for 8 groups:**
   - AGQ (or a checked Laplace) for the location shift;
   - Laplace/REML for sigma;
   - bootstrap-calibrated bias correction and intervals for what remains;
   - reparameterisation as a cheap complement;
   - Firth and SAEM are low priority.

### Gaps
- I found no simulation study of any of these corrections with 5-10 groups in an ODE-NLME. The pharmacometric evidence is at N >= 24-40 (one small-N BMC study, about 6 subjects, had no accessible numbers). Performance at 8 groups is an extrapolation.
- Plan et al. 2012 per-method bias numbers were not accessible.

---

## Q3. Do profile-likelihood intervals from a Laplace-marginal objective cover better than joint-mode profiles?

### Takeaway
I found no direct simulation comparing profile intervals from a joint-mode objective with those from a Laplace-marginal objective. Two pieces of evidence point the same way: the usual chi-square cut is often anti-conservative in nonlinear ODE models even without random effects, and LR tests built on linearised likelihoods inflate type I error with few subjects. Practical fix: profile the marginal (Laplace/AGQ) objective, re-optimise sigma along the profile, and calibrate the cut by parametric bootstrap, or use the Tönsing et al. finite-sample threshold of 3.58 on the log-likelihood instead of 1.92.

### Cited findings
- Tönsing, Steiert, Timmer & Kreutz (2023), "Likelihood-ratio test statistic for the finite-sample case in nonlinear ordinary differential equation models", PLoS Comput Biol 19(9):e1011417, doi:10.1371/journal.pcbi.1011417. Source: [PMC10550180](https://pmc.ncbi.nlm.nih.gov/articles/PMC10550180)
  - Design: 19 published ODE benchmark models, 500 parametric-bootstrap datasets each on the original designs, about 250,000 CPU hours.
  - Calibration: only 16.6 % of parameters matched chi2(1) perfectly. About 48 % were "problematic", and about 50 % were anti-conservative at the 95 % level. Error-model parameters (e.g. sigma) were mostly anti-conservative.
  - Causes: few data relative to parameters (data/parameter ratio 1.3-39.4), curvature and boundaries of the data manifold, and practical non-identifiability (which made some parameters conservative). Denser time sampling sometimes, but not generally, restored chi2 behaviour.
  - Recommendation: use a finite-sample (Cantelli-based) threshold of 7.16 instead of 3.84 at alpha = 0.05 (Chebyshev 7.32). That is 3.58 instead of 1.92 on the log-likelihood scale. Alternatively, reinterpret the 3.84 cut as about 80 % (80.13 %) confidence. A global Bartlett factor was unreliable (overall C* of about 0.52, threshold 7.56; per-model values ranged widely).
- LR tests with linearisation in NLME: SAEM gave LRT type I error 7.6 % at N = 40 x 4 and 5.9 % at N = 200, against nominal 5 %. Earlier FOCE-I work showed a "slight and significant increase" at N = 40. Source: [Bertrand et al. 2009, PMC3192406](https://pmc.ncbi.nlm.nih.gov/articles/PMC3192406). A search summary also attributes LRT type I error of 13 % (N = 40) and 18 % (N = 200) with nlme versus 6 % and 5 % with SAEM to Samson, Lavielle & Mentré. I did not open that paper; treat as unverified. Source: [search results incl. PMC2722900](https://pmc.ncbi.nlm.nih.gov/articles/PMC2722900)
- Kreutz, Raue & Timmer (2012): prediction-profile intervals give coverage "sometimes lower than desired". Source: [BMC Syst Biol 6:120](https://link.springer.com/doi/10.1186/1752-0509-6-120)

### Inferences
- A joint-mode profile of Ea re-optimises b at each Ea but leaves out -0.5 sum log det H_i(Ea). The profile is then centred at the biased joint mode, and its curvature can be wrong in either direction. A marginal (Laplace/AGQ) profile fixes the centring, but not the finite-sample chi2 miscalibration that Tönsing et al. document even for models without random effects.
- Profiles that hold sigma at the underestimated joint-mode value are too narrow, because a 5-13 % smaller sigma means roughly 10-28 % more log-likelihood curvature. Re-optimise sigma along the profile, preferably with the REML/df-corrected objective.
- **Bootstrap-calibrated cut** (cost is the same order as the bias study):
  1. Simulate B datasets from the fitted model.
  2. For each, compute LR_b = 2 [ l(theta^_b) - l_profile(Ea_true) ].
  3. Use the 95 % quantile of LR_b / 2 as the cut instead of 1.92.
  If the bias correction is applied, centre the simulation at the bias-corrected Ea. This is the analogue of Kenward-Roger-type small-sample corrections, which I found no NLME-ODE version of.

### Gaps
- No paper found that compares coverage of joint-mode and Laplace-marginal profile intervals in NLME.
- Kenward-Roger exists for linear mixed models. I found no validated NLME/ODE version (not searched in depth).

---

## Q4. Tools that compute an accurate marginal likelihood for ODE mixed models, and what they say about small-group bias

### Takeaway
TMB (Laplace plus automatic differentiation), SAS NLMIXED (adaptive GQ default), Monolix (SAEM plus importance-sampling log-likelihood) and NONMEM/nlmixr2 (FOCE-I, Laplace, SAEM, IMP) all target the marginal likelihood. None of the documentation I reached gives small-group (5-10) bias guarantees, and validation studies use N >= 24-40 subjects.

### Cited findings
- TMB: Kristensen, Nielsen, Berg, Skaug & Bell (2016), JSS 70(5), doi:10.18637/jss.v070.i05. Laplace approximation of the marginal likelihood (joint nll at the RE mode plus a log-det Hessian term), with automatic differentiation up to third order, building on Skaug & Fournier (2006). Sources: [JSS](https://www.jstatsoft.org/article/view/v070i05); [arXiv:1509.00660](https://ar5iv.arxiv.org/html/1509.00660)
- TMB vs INLA: TMB estimates "may have slightly larger bias" than R-INLA. A Laplace ratio approximation reduces the error. Source: [Zimmerman et al., arXiv:2103.09929](https://ar5iv.arxiv.org/html/2103.09929)
- TMB's own book chapter on checking the Laplace approximation (section 14.2) was an unfinished placeholder ("FIXME") when fetched. Its validation chapter covers one-step-ahead residuals (oneStepPredict). Source: [TMB book, Validation](https://kaskr.github.io/adcomp/_book/Validation.html)
- SAS PROC NLMIXED uses adaptive Gaussian quadrature (Pinheiro & Bates 1995) by default. Source: [SAS NLMIXED](https://support.sas.com/documentation/cdl/en/statug/66859/HTML/default/statug_nlmixed_details02.htm)
- Monolix: SAEM estimation with the log-likelihood estimated by importance sampling (as used in Dubois et al. 2011, Clin Pharmacol Ther 91:234-242, doi:10.1038/clpt.2011.216). Source: [PMC3400548](https://pmc.ncbi.nlm.nih.gov/articles/PMC3400548)
- NONMEM 7 methods compared for bias: BAYES, IMP, IMPMAP, ITS, SAEM, FOCE, LAPLACE. Source: [PAGE 2010 abstract](https://www.page-meeting.org/Abstracts/new-estimation-methods-in-nonmem-7-evaluation-of-bias-and-precision/)

### Inferences
- For this project (Python, 8 series, q <= 2), the cheapest accurate route is to add AGQ to the existing Laplace option (same mode-finding and Hessian code, plus K^q extra ODE solves per series). No new software is needed. A full-Bayes cross-check (e.g. Stan HMC with tau fixed and a flat or weak Ea prior) would also give the marginal posterior directly, but means a new toolchain. Installing packages is out of scope for this note.
- TMB has a `checkConsistency()` function that I recall simulates from the model and tests whether the Laplace marginal score has mean zero, which estimates Laplace-induced bias in the fixed effects. The page I fetched did not document it, so verify before relying on it. The same idea is easy to reproduce: average the marginal score at the true theta over synthetic datasets, using Laplace and then AGQ.

### Gaps
- I did not reach nlmixr2, Pumas, Monolix or Stan documentation that discusses small-group bias. Fidler et al. (2019, CPT:PSP, nlmixr validation against NONMEM) is the relevant validation paper but was not opened.
- No source found on whether FOCE-I in nlmixr2 differs from NONMEM at N < 10.
