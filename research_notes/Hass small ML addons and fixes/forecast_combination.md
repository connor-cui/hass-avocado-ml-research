# Forecast combination (stacking / BMA / pooling) and GP residual correction of the Gwanpua mechanistic forecaster with <= 10 barrels

AI-written research notes (Claude, 8 Dec 2026), deep-research pass 4, sub-question 2. No project code was run. The saved
Study 3m fold files were opened with numpy (`.venv`) only to list keys and shapes. No combined-forecast score was
computed, because computing one now would be an unregistered look at outcomes. Verification levels used below:
**[A]** abstract page opened; **[F]** full text (or a large part of it) opened; **[S]** bibliographic record or abstract
seen only in search results or repository snippets; **[L]** local project file read directly.

## What the project already has and what a combination study can reuse without refitting

### Takeaway
The saved Study 3m folds contain the outer forecasts for all 10 held-out barrels: the GP mean and sd, the F5m refit
point forecast, the F6m published-parameter point forecast, Laplace draws, and hierarchical draws. They also contain
**nested leave-one-barrel-out residuals for 9 training barrels, but only as absolute values**. This is enough for
fixed-weight combinations with conformal intervals that are exact or deliberately conservative. It is not enough for
learned (stacked) weights or for a nested GP residual correction. Those need one re-run of the inner loop that saves
**signed** inner predictions.

### Cited Findings
- Each `results_study3m/fold_XX.npz` holds `y` (4-7 log-efflux readings; 59 in total), `gp_m`, `gp_s`, `refit_pt`,
  `pub_pt`, `a1_m` (300×n hierarchical draws), `a1_s`, `a2_m` (400×n Laplace draws), `a2_s`, `rhat`, and
  `res4`/`res5`/`res6`. The last three have length 59 − n_h. Folds 8 and 9 (T10, T11) also hold `a1_m_flow_low/high`.
  — [L] `model/hass_direct_ml/results_study3m/fold_00..09.npz`, inspected with numpy.
- `res4`, `res5` and `res6` are `np.abs(prediction − y)` for each inner held-out training barrel g. They are
  concatenated in ascending training-barrel order, from:
  - an 8-barrel GP on inlet features (`P.gp_on(inner_in, tb_in[g])`);
  - an 8-barrel mass-balance refit (`refit_mb(inner_mb, seed=100*h+g)`);
  - the published θ.

  **Signs are discarded.** A failed simulation gives `inf`. — [L] `model/hass_direct_ml/study3m.py` lines 151-167.
- Barrel g's block length equals `len(y)` in fold g, so the barrel boundaries inside each `res` vector can be rebuilt
  exactly. Barrel order is `B.BARRELS` = T01, T02, T03, T04, T05, T06, T08, T09, T10, T11.
  — [L] `study3m.py` (train = `[i for i in range(NB) if i != h]`); per-barrel keys in `results_study3m/scorecard.json`.
- How the current intervals are built:
  - F4, F5m and F6m are centre ± `conformal_q(res, α)`, the ⌈(1−α)(n+1)⌉-th order statistic of the pooled inner
    absolute residuals.
  - The scoring rule is the interval score `(u−l) + 2/α·(l−y)+ + 2/α·(y−u)+`.
  - F3 (raw GP) is `gp_m ± z·gp_s`.

  — [L] `model/hass_direct_ml/p0_scorecard.py` lines 154-161 and 202-209.
- Current numbers (IS90; lower is better), from [L] `results_study3m/scorecard.json`, README "Study 3m", and
  `results_equivalence/tost.json`:

  | Forecaster or comparison | Value |
  |---|---|
  | F4 GP + LOBO conformal | 4.36 (coverage 0.95) |
  | F5m refit + conformal | 4.55 (coverage 0.88) |
  | F6m published + conformal (leaky) | 4.24 |
  | F2m Laplace | 5.45 (coverage 0.81, overconfident) |
  | F1m hierarchical | 4.96 (unconverged sampler, R-hat 1.11-1.35; mismatched posterior) |
  | F5m − F4 per barrel | mean +0.24, sd 1.88, MDE at 80% power 1.87 |
  | F6m − F4 per barrel | mean −0.06, sd 1.55 |
- The per-barrel F5m − F4 differences are [−0.86, **+5.21 (T02)**, 0.35, 0.42, −1.72, −0.27, −0.72, −0.75, 0.34,
  0.45]. The two forecasters win on different barrels, which is the situation where averaging helps.
  — [L] `results_equivalence/tost.json`.
- The README warns that folds share 8 of their 9 calibration barrels. The 10 per-barrel differences for recalibrated
  forecasters are therefore **not independent**, and t/TOST intervals for them "are optimistic".
  — [L] `model/hass_direct_ml/README.md`, "Barrel-level bands".

### Inferences
- **Reusable now, without refitting:**
  - **(i)** Fixed-weight point combinations `c_w = w·gp_m + (1−w)·refit_pt`, scored on all 59 outer readings.
  - **(ii)** Quantile averaging (Vincentization) of the F4 and F5m conformal intervals at any α:
    `c_w ± (w·q4(α) + (1−w)·q5(α))`. Both q4 and q5 come from the saved `res4` and `res5`.
  - **(iii)** A conservative split-conformal interval for `c_w`. By the triangle inequality, reading by reading on the
    same inner readings, `|c_w − y| ≤ w·|gp − y| + (1−w)·|refit − y|`. So `conformal_q(w·res4 + (1−w)·res5, α)`
    upper-bounds the exact combined-residual quantile. This interval is wider than the exact one, which biases the test
    *against* the combination. A gain found this way is a lower bound on the true gain.
  - **(iv)** A linear pool at fixed w of the raw GP Gaussian N(gp_m, gp_s) and the F2m Laplace mixture (`a2_m` draws
    ± `a2_s`). It gives a log score, CRPS from samples, and quantiles found by root-finding the mixture CDF.
  - **(v)** Weighted interval scores (WIS) over several α levels, all computable from the same `res` vectors.
  - **(vi)** "Selection by inner score": in each outer fold, pick whichever of F4 or F5m has the smaller inner score
    computed from `res4`/`res5`. That is a learned rule that the absolute residuals do support.
- **Not reusable:**
  - Learned linear weights on the means. The inner MSE of a combination needs E[e_GP·e_mech], which the absolute
    residuals cannot give.
  - Stacking of predictive densities. It needs inner predictive densities, but only absolute point residuals were saved.
  - A GP residual correction. It needs signed residuals, and θ_ref for the training barrels was not saved.
  - These all need a new script that repeats the 3m inner loop (90 inner refits plus GP fits) and saves signed inner
    predictions and `gp_s`. Cost is roughly that of the original 3m fold loop (runtime not recorded in the files read).
- **F6m (published θ) should not be a component of a "leak-free" combination**: its parameters were calibrated on 8 of
  the 10 scored barrels (README 3m). F1m should not be one either (invalid posterior). **The honest pair is F4 + F5m.**
- **Any combination study on these 10 barrels is post hoc with respect to the data.** The component scores and
  per-barrel differences above are already known. It must be labelled so, as 3m was, and preregistration still fixes w
  and the decision rule before any combined score is computed.

### Gaps
- The runtime of the 3m inner loop was not found in the files read (no timing log opened), so the cost of a
  signed-residual re-run is not quantified here.

## Q1. Stacking vs BMA vs pseudo-BMA(+); hierarchical stacking; the forecast-combination puzzle

### Takeaway
- In the M-open setting (true process not among the candidates, which is the case here: misspecified ODE vs GP),
  stacking of predictive distributions is recommended over BMA.
- Estimated weights, however, carry estimation error that often makes a **simple equal-weight average win**. That is
  the forecast-combination puzzle. With 9 training barrels the weight-estimation error is large, so **fixed equal
  weights (or one weight heavily shrunk toward 0.5) are the defensible default**.

### Cited Findings
- **Yao, Vehtari, Simpson & Gelman (2018), "Using stacking to average Bayesian predictive distributions".**
  arXiv:1704.02030; DOI 10.1214/17-BA1091 (Bayesian Analysis). [A]
  - BMA is "flawed in the M-open setting in which the true data-generating process is not one of the candidate models
    being fit".
  - Stacking is extended to predictive distributions under any proper scoring rule, with leave-one-out via Pareto
    smoothed importance sampling plus regularisation.
  - It is compared with stacking of means, BMA, AIC-type pseudo-BMA and Bayesian-bootstrap pseudo-BMA (BB-pseudo-BMA).
  - The authors "recommend stacking of predictive distributions", with BB-pseudo-BMA as a cheaper approximation.
  - [Arxiv abstract](https://arxiv.org/abs/1704.02030).
  - Note: the abstract does not use the term "pseudo-BMA+". That name is the loo-package label for the BB-stabilised
    variant (not verified from an opened source).
- **Yao, Pirš, Vehtari & Gelman, "Bayesian hierarchical stacking: Some models are (somewhere) useful".**
  arXiv:2101.08954; DOI 10.1214/21-BA1287 (Bayesian Analysis). [A]
  - Stacking "is most effective when model predictive performance is heterogeneous in inputs".
  - Hierarchical stacking makes the weights input-dependent and partially pooled, inferred by Bayesian inference.
  - The abstract gives no small-data guidance.
  - [Arxiv abstract](https://arxiv.org/abs/2101.08954).
- **Wang, Hyndman, Li & Kang, "Forecast combinations: an over 50-year review".** arXiv:2205.04216. [F, first 100k of
  340k characters read]
  - Stock & Watson (2004) coined "forecast combination puzzle": sophisticated weights should win in theory, but the
    simple average keeps dominating.
  - Timmermann (2006): the success of simple combinations "is due to the increased parameter estimation error with
    weighted combinations".
  - Smith & Wallis (2009): the simple average is expected to win when optimal weights are near equal, because of
    "finite-sample estimation effects", and "an insufficiently small sample size may be unable to provide robust
    weight estimates".
  - Recommendations: the simple average, or weights that ignore error covariances; trimmed or winsorised means;
    Diebold & Shin (2019) shrink weights "toward equal weights".
  - [ar5iv full text](https://ar5iv.labs.arxiv.org/html/2205.04216).
- **Claeskens, Magnus, Vasnev & Wang (2016), "The forecast combination puzzle: A simple theoretical explanation".**
  International Journal of Forecasting 32(3):754-762. [S]
  - When the randomness of estimated weights is taken into account, the combination is biased (even when the
    components are unbiased) and its variance is larger than with fixed weights such as the simple average.
  - [RePEc record](https://econpapers.repec.org/RePEc:eee:intfor:v:32:y:2016:i:3:p:754-762).
  - Also summarised in the Wang et al. review: the combination "may introduce biases" with variance "larger than in
    the fixed-weight case" ([ar5iv](https://ar5iv.labs.arxiv.org/html/2205.04216)).

### Inferences
- **BMA** would weight GP vs ODE by marginal likelihood. Both models are misspecified, and with 59 readings the
  log-evidence gap will usually be several units, so BMA would behave as near-hard model selection. That gives no
  hedging benefit, so it is not recommended (consistent with Yao 2018).
- **Pseudo-BMA from LOBO elpd** (w_k ∝ exp(elpd_k)) has the same collapse risk. The BB variant softens it, but its
  weights are still estimated from 9 groups.
- **Stacking with 2 components** has a single free weight w ∈ [0,1]. That is the least-overfit learned combination
  possible, yet the puzzle literature says even one estimated weight can lose to 0.5 when the optimum is near 0.5. The
  F5m vs F4 scores (4.55 vs 4.36) suggest it may well be near 0.5 here.
- **Hierarchical stacking** (weights varying with temperature or day) adds parameters that 9 barrels across 3
  temperatures cannot support. Skip it, or report it only as exploratory.

### Gaps
- No published study found that quantifies stacking or BMA gains for a mechanistic+GP pair with ≤ 10 groups.
  Searches used: "Gaussian process residual correction mechanistic model hybrid prediction small data improvement
  bioprocess", plus the targeted fetches above.
- The full text of Claeskens et al. was not opened (403 on ScienceDirect), so the numerical illustration was not read.

## Q2. Linear pool vs log pool; interval / quantile averaging; forecast-hub evidence with few models

### Takeaway
- Forecast-hub evidence (dozens of components, years of data) favours **untrained equal-weight quantile combinations**
  whenever relative performance is unstable. Trained weights help only when a component has a stable track record.
- With 2 components and 9 groups the case for training is weaker still.
- Quantile (interval-bound) averaging is directly computable from the saved conformal intervals and is the cheapest
  combination to test.

### Cited Findings
- **Ray et al. (2023), "Comparing trained and untrained probabilistic ensemble forecasts of COVID-19 cases and deaths
  in the United States".** International Journal of Forecasting 39(3):1366-1383, DOI
  10.1016/j.ijforecast.2022.06.005, arXiv:2201.12387. [F via ar5iv]
  - Compared: equal-weight mean and median of quantiles vs relative-WIS-weighted mean and median (top-10 forecasters,
    12-week rolling window).
  - Trained methods improved WIS for deaths but were worse for cases, and worse than the equal-weight median in the
    European application.
  - Trained methods were hurt by "nonstationary component forecaster performance". Relative performance was
    "somewhat unstable across time", and post hoc optimal weights were only weakly autocorrelated.
  - Conclusion: "an equally weighted median of all component forecasts is a good choice". "Trained ensembles ... can
    also be helpful" when some forecasters have a stable record.
  - Weight caps of about 0.2-0.3 helped for cases (post hoc).
  - [ar5iv full text](https://ar5iv.arxiv.org/html/2201.12387); [IDEAS record](https://ideas.repec.org/a/eee/intfor/v39y2023i3p1366-1383.html).
- **Bracher, Ray, Gneiting & Reich, "Evaluating epidemic forecasts in an interval format".** arXiv:2005.12881; DOI
  10.1371/journal.pcbi.1008618 (PLOS Comp Biol). [A]
  - The weighted interval score (WIS) is a proper score that approximates the CRPS.
  - It is "a generalization of the absolute error to probabilistic forecasts".
  - It decomposes into sharpness plus over- and under-prediction penalties.
  - [Arxiv abstract](https://arxiv.org/abs/2005.12881).
- **Wang et al. review** [F, partial] cites Lichtendahl et al. (2013): averaging probabilities vs averaging quantiles
  gives combinations with different "calibration, sharpness, and shape". It also cites Ranjan & Gneiting (2010) and
  Gneiting & Ranjan (2013) on combining probability forecasts.
  [ar5iv](https://ar5iv.labs.arxiv.org/html/2205.04216).

### Inferences
- **Interval-score convexity guarantee (my derivation, not taken from a source).**
  - The interval score is convex in (l, u): it is (u − l) plus two convex hinge terms. Pinball loss and WIS are convex
    in each quantile too.
  - So for each reading, IS(w·l₁ + (1−w)·l₂, w·u₁ + (1−w)·u₂; y) ≤ w·IS₁ + (1−w)·IS₂.
  - The equal-weight quantile average of F4 and F5m therefore cannot score worse than the mean of their two scores,
    ≤ (4.36 + 4.55)/2 ≈ 4.46. It *can* still be worse than F4 alone, which is the question that matters.
  - The gain beyond the better component comes only from the components' errors disagreeing in sign or timing. For
    squared error the identity is MSE(avg) = (MSE₁ + MSE₂)/2 − E[(e₁ − e₂)²]/4.
- **Linear vs log pool.** Not verified from an opened source: the classic result that a linear pool of calibrated
  components is over-dispersed (Hora; Ranjan & Gneiting) was not read here.
  - Here the components are *not* both calibrated: F2m covers 0.81 at 90%. A linear pool's widening could help.
  - A log pool of Gaussians is a precision-weighted Gaussian that is sharper than either component. Given the
    mechanistic overconfidence, that is risky.
  - **Recommendation:** linear pool or quantile averaging, not a log pool.
- **Median vs mean:** with only 2 components the median of quantiles equals the mean, so the hub's preference for the
  median does not apply.

### Gaps
- Ranjan & Gneiting (2010), the Gneiting & Ranjan (2013) beta-transformed linear pool, and Lichtendahl et al. (2013)
  were not opened. The claims about linear-pool over-dispersion and quantile-averaging calibration are therefore
  unverified here.
- No exact relative-WIS gain numbers were extracted from Ray et al.; the paper reports them mainly in figures.

## Q3. GP residual (discrepancy) correction of the mechanistic ODE output

### Takeaway
- Kennedy–O'Hagan-style discrepancy modelling (simulator + GP discrepancy) is the principled form of "GP residual
  correction". Its known weakness is confounding between the discrepancy and the parameters, so realistic priors on the
  discrepancy are needed.
- **For prediction (not parameter learning)** the confounding matters less, but transfer to an *unseen barrel* works
  only if the residual structure is shared across barrels, for example systematic early-peak timing.
- Practically, this is "a GP whose prior mean is the mechanistic forecast". It must be trained on **signed nested
  LOBO residuals**, not on in-sample residuals of the same refit, or the correction is optimistic.

### Cited Findings
- **Brynjarsdóttir & O'Hagan (2014), "Learning about physical parameters: the importance of model discrepancy".**
  Inverse Problems 30(11):114007. [S]
  - Model discrepancy must be accounted for when inferring parameters from real data.
  - Discrepancy is confounded with calibration parameters, and only realistic priors on the discrepancy recover the
    true parameter values.
  - The framework builds on Kennedy & O'Hagan (2001)'s GP discrepancy. Secondary sources note that the original model
    is unidentifiable, and that this paper addressed it with a constrained GP prior.
  - [INIS record](https://inis.iaea.org/records/cbkr0-am688); [O'Hagan abstract page](https://tonyohagan.co.uk/academic/abs/simmach.html).
- **Bioprocess hybrid-modelling context.** [S, search snippets only]
  - Parallel hybrid models use an ML model to estimate the residual between DE output and observations (Waterloo
    thesis snippet).
  - GP hybrids are described as suited to "small to mid size data sets" where prediction uncertainty matters
    (DycOps 2022 snippet).
  - Neither snippet gave a quantified gain for ≤ 10 groups.
  - [search result: Waterloo thesis](https://uwaterloo.ca/computational-mathematics/sites/default/files/uploads/documents/menard_jyler_0.pdf);
    [DycOps 2022](https://skoge.folk.ntnu.no/prost/proceedings/dycops-2022/files/0079.pdf).

### Inferences
- **Where it plugs in.** It is a post-processing layer on the F5m forecast: `ŷ = refit_pt + GP_r(x)`, with x = (day,
  temperature, inlet descriptors). These are the same features the F4 GP uses (`P.features`), so no new data is needed.
- **Training targets** must be signed residuals of mechanistic forecasts made *without* the target barrel. That means
  the inner-LOBO refits, exactly the 90 refits behind `res5`, but saving `v − yg` instead of `abs(v − yg)`.
  - The residual GP is then fit on 8 or 9 barrels' signed residuals and applied to the outer barrel.
  - Its own interval comes from a further conformal layer, or from the GP sd recalibrated with the same nested
    residual scheme.
- **Kill-prone failure mode.** If residuals are mostly barrel-specific offsets (batch state, fclim0), a GP over
  (day, T) learns a mean offset of about 0 and adds variance. The expected gain is then about 0, and the method may
  lose to F4.
- **A strong residual-GP prior is advisable.** Use a long length-scale on day, a small signal variance, and a fixed
  noise floor from the measurement scale, all fixed in the protocol and not tuned on outer outcomes. Brynjarsdóttir &
  O'Hagan's message about realistic discrepancy priors applies.
- **Relation to F4.** A GP with the mechanistic forecast as mean function and the same kernel as F4 nests F4 (mean 0)
  and F5m (signal variance 0). This makes it a natural "middle" candidate, but it adds hyperparameters to estimate
  from 9 barrels.

### Gaps
- No opened source reports a measured predictive gain of GP residual correction on an ODE with ≤ 10 groups.
- Kennedy & O'Hagan (2001, JRSS-B) itself was not opened.
- Novelty for ethylene/ripening models was not searched separately here (that is sub-question 1's remit).

## Q4. Fold-honest evaluation design, detectability of a slight gain, and implementation

### Takeaway
- Nest the combination inside the existing leave-one-barrel-out (LOBO) loop: weights and residual models are learned
  only from the 9 training barrels, via their inner LOBO forecasts, then applied once to the held-out barrel.
- A *slight* gain (5-10% of the GP's score) is **not detectable with 10 barrels**. Even a combination's reduced
  difference variance gives an MDE of about 20% of F4's score.
- The defensible preregistration has three parts:
  - a **fixed w = 0.5** primary (no weight learning);
  - a **non-inferiority margin** against F4 at about 0.5 IS90 units, with superiority tested second;
  - an **exact barrel-level sign-flip test**, with reading-level mixed or cluster analyses as secondary.

### Cited Findings
- Existing equivalence numbers [L] `results_equivalence/tost.json`:
  - With 10 barrels, F5m − F4 has sd 1.88, MDE at 80% power 1.87 (43% of F4's 4.36), and would need 160 / 40 / 18
    barrels for ±10 / 20 / 30% equivalence margins.
  - F6m − F4 has sd 1.55 and MDE 1.55.
  - An exact sign-flip p is already part of the toolkit (`signflip_p_exact`).
- **Cameron, Gelbach & Miller (2008), "Bootstrap-Based Improvements for Inference with Clustered Errors".** Review of
  Economics and Statistics 90(3):414-427. [S]
  - Standard cluster-robust tests "can over-reject ... with few (5-30) clusters".
  - Cluster bootstrap-t procedures (pairs, residual, and wild with weights fixed within cluster) are evaluated down to
    5 clusters.
  - Later work notes that the wild cluster bootstrap can still struggle with very few clusters.
  - [NBER t0344](https://www.nber.org/papers/t0344).
- **Barber, Candès, Ramdas & Tibshirani, "Predictive inference with the jackknife+".** arXiv:1905.02928. [A]
  - Jackknife+ gives "rigorous coverage guarantees regardless of the distribution", assuming exchangeable training
    points and a symmetric algorithm.
  - The plain jackknife has no guarantee, and its coverage "may actually vanish".
  - CV+ (K-fold) has similar guarantees.
  - [Arxiv abstract](https://arxiv.org/abs/1905.02928).
  - The exact 1 − 2α bound is not stated on the abstract page; it is from memory and **unverified here**.

### Inferences: design

**Evaluation design (nested leave-one-barrel-out).**
1. **Outer loop, h = 1..10.** Barrel h is held out, and its 4-7 readings are scored once.
2. **Inner loop, 9 training barrels.** For each g, the components (GP; F5m refit) are fitted on the other 8 barrels
   and predict barrel g. Store the **signed** predictions, and the GP inner `gs` for density stacking.
   - This yields 9 inner forecast blocks, about 53 readings, for each component.
3. **Weight learning (only when learned weights are a preregistered arm).**
   - Minimise the barrel-mean inner score of the combination over a grid w ∈ {0, 0.1, …, 1}. Use IS90 for interval
     stacking, log score for density stacking, or WIS. Average within barrel first, so each barrel counts equally.
   - Add a preregistered shrinkage penalty λ·(w − 0.5)², or use Bayesian-bootstrap averaging of the argmin over
     barrels (Dirichlet(1,…,1) weights on the 9 barrels, average the selected w).
   - Cap w to [0.2, 0.8]. This mirrors the hub's weight caps (Ray et al.) and the puzzle literature's shrinkage toward
     equal weights.
4. **Interval for the combined forecaster.** Use the conformal quantile of the combination's own inner absolute
   residuals at the chosen w.
   - Because w was chosen on those same residuals there is slight optimism. Either accept it and document it (one
     parameter), or use the conservative triangle-inequality bound (exact for fixed w), which needs no new run.
   - A third nesting level (8 → 7 barrels) is possible but costs about 8× more refits. It is not recommended.
5. **Apply** w and the interval to outer barrel h, score its readings, and repeat for all h.
6. **Arms.** Preregister a small set and correct for multiplicity, or make one arm primary:
   - **C0 (primary):** quantile average of F4 and F5m at w = 0.5, computable now from saved files;
   - **C1:** conservative-conformal mean combination at w = 0.5, computable now;
   - **C2:** stacked w (needs the signed re-run);
   - **C3:** GP residual correction of F5m (needs the signed re-run).

   Comparator: F4 (the hardest baseline in 3m). F5m is reported as secondary.

**Detectability.**
- At barrel level (n = 10) the MDE for a paired t at 80% power and two-sided α = 0.05 is about
  (t₀.₉₇₅,₉ + t₀.₈,₉)·sd/√10 ≈ 0.99·sd.
- For C0 − F4, a first-order approximation gives d ≈ (1 − w)·(F5m − F4) ≈ 0.5·(F5m − F4). So sd ≈ 0.94 and the
  MDE ≈ 0.94 IS90 (about 21% of F4).
- A 10% gain (0.44) would need about ((1.96 + 0.84)·0.94/0.44)² ≈ 36 barrels; a 5% gain about 143 barrels.
- **Conclusion: a slight gain cannot be shown as superiority here.** The realistic preregistered claim is
  non-inferiority with a margin of about 0.5-0.6 (12-14%). A one-sided 95% bound is mean + t₀.₉₅,₉·0.94/√10 ≈
  mean + 0.55.
- These sd values are rough approximations built on the existing F5m − F4 spread. Before registering, recompute the sd
  of C0 − F4 by simulation from the component per-barrel scores. Do not compute the actual combined score first.

**Paired by reading within barrel (secondary analyses).**
- **Unit.** d_ij = S_combo(ij) − S_F4(ij) for reading j in barrel i, 59 readings.
- **Mixed model.** d_ij = δ + b_i + ε_ij, with a random intercept b_i, by REML or the one-way ANOVA estimator.
  - Effective n = 59 / (1 + (m̄ − 1)·ICC), with m̄ ≈ 5.9.
  - With ICC ≥ 0.3 the effective n is about 15-25, so the gain over the barrel-level analysis is modest.
- **Cluster-robust SE with 10 clusters over-rejects (CGM).** Use one of:
  - a wild cluster bootstrap-t with Rademacher weights fixed per barrel (only 2¹⁰ = 1024 sign patterns, so enumerate
    them exactly);
  - the **exact sign-flip permutation test on barrel means**, the primary.

  Both assume barrels are exchangeable under H0. The shared-calibration dependence noted in the README means p-values
  are somewhat optimistic; state this.
- **Score choice.** IS90 has a 20× miss penalty and is heavy-tailed. Use **WIS** over α ∈ {0.02, 0.05, 0.1, …, 0.9}
  (Bracher et al.) as a lower-variance primary, or as co-primary with IS90 to keep continuity with 3m. All levels are
  computable from the conformal `res` vectors.
- **More units.** Score the frozen combination rule on Eaks 1983 (5 series) as an external secondary. Study 2c showed
  design-shift risk, so report it separately and never pool it with the 10 barrels.

**Preregistration (hashed before any combined score is computed).**
- Primary: C0 at w = 0.5, metric barrel-mean IS90 (or WIS), comparator F4.
- Decision rule:
  - non-inferiority if the upper one-sided 95% bound of mean(C0 − F4) < +0.5;
  - "better" only if the upper bound < 0;
  - otherwise "inconclusive".
- Kill rules:
  - stop C2/C3 if the signed re-run fails to reproduce `res4`/`res5` exactly (abs of the signed values must equal the
    saved arrays: a leak and reproducibility check);
  - stop C2 if the learned w sits at the cap in ≥ 8/10 folds (report it as degenerate);
  - stop C3 if the residual-GP signal variance collapses to its floor in ≥ 8/10 folds (no transferable discrepancy).
- Labels: "post hoc with respect to the data"; F6m and F1m excluded as components.

### Inferences: implementation outline (numpy / scipy / sklearn, CPU)

```python
import numpy as np
from scipy import stats, optimize
F = [dict(np.load(f"results_study3m/fold_{h:02d}.npz")) for h in range(10)]
n = [len(f["y"]) for f in F]                      # barrel lengths -> res block boundaries
def blocks(h, r):                                 # split res vector of fold h into 9 training-barrel blocks
    idx = np.cumsum([n[i] for i in range(10) if i != h])[:-1]
    return np.split(r, idx)
def cq(res, a):                                   # same rule as p0_scorecard.conformal_q
    r = np.sort(res); k = int(np.ceil((1 - a) * (len(r) + 1)))
    return r[min(k, len(r)) - 1] if k <= len(r) else np.inf
def IS(l, u, y, a): return (u - l) + 2/a*np.maximum(l - y, 0) + 2/a*np.maximum(y - u, 0)
def c0(h, a, w=0.5):                              # quantile average of F4 and F5m
    f = F[h]; c = w*f["gp_m"] + (1-w)*f["refit_pt"]
    q = w*cq(f["res4"], a) + (1-w)*cq(f["res5"], a); return c - q, c + q
def c1(h, a, w=0.5):                              # conservative conformal (triangle inequality)
    f = F[h]; c = w*f["gp_m"] + (1-w)*f["refit_pt"]
    q = cq(w*f["res4"] + (1-w)*f["res5"], a); return c - q, c + q
def wis(lo_up_fn, h, alphas=(0.02, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)):
    y = F[h]["y"]
    s = [a/2*IS(*lo_up_fn(h, a), y, a) for a in alphas]          # WIS without separate median term (median = centre)
    return np.sum(s, 0) / (len(alphas) + 0.5)                     # add 0.5*|y - centre| term if following Bracher exactly
def signflip(d):                                  # exact two-sided test on 10 barrel means
    signs = np.array(np.meshgrid(*[[-1, 1]]*len(d))).reshape(len(d), -1).T
    t = np.abs((signs * d).mean(1)); return np.mean(t >= abs(d.mean()) - 1e-12)
def wild_cluster(dij, bar, B=None):               # enumerate all 2^10 Rademacher patterns, cluster-held
    ...                                           # t-stat of mean with CR SE, compare to bootstrap t's
# Learned weight (needs signed inner preds e4_signed, e5_signed per training barrel; NOT in current files):
def learn_w(e4b, e5b, y_b, a=0.1, lam=1.0, grid=np.linspace(0.2, 0.8, 13)):
    def inner_score(w):  # barrel-mean inner IS of combination with leave-one-inner-barrel conformal width
        ...
    return grid[np.argmin([inner_score(w) + lam*(w-0.5)**2 for w in grid])]
# Residual-GP correction (C3), sklearn:
# from sklearn.gaussian_process import GaussianProcessRegressor
# from sklearn.gaussian_process.kernels import RBF, ConstantKernel, WhiteKernel
# kernel fixed in protocol (bounds narrow); fit on X_inner (P.features) vs signed inner residuals y - mech_inner.
```

- Runtime: C0 and C1 take seconds. A signed re-run costs the same as the 3m inner loop. The residual-GP fits on about
  50 points are milliseconds.
- Random-intercept REML can be done in numpy/scipy: maximise the profile likelihood over τ² with `optimize.minimize_scalar`,
  or use `statsmodels.MixedLM` if allowed (statsmodels is established but not in the constraint list).

### Gaps
- The exact jackknife+ / CV+ coverage bound (1 − 2α) and whether it holds for group-level (barrel) exchangeability with
  pooled reading residuals were not verified from an opened source.
- No source was opened for the Webb 6-point weights recommended for wild cluster bootstrap with very few clusters.
  With 10 barrels, Rademacher enumeration (1024 patterns) is what is used above.
- The C0 − F4 standard deviation above is an analytic approximation, not computed from data, to avoid an unregistered
  look at combined outcomes. It should be simulated from the per-barrel component scores before the protocol is hashed.
- Nadeau–Bengio-type corrections for overlapping training sets (shared calibration barrels across folds) were not
  researched. No source opened.
