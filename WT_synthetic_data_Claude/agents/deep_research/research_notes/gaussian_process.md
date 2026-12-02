# Gaussian-process regression for synthetic curves from sparse ethylene data

Scope: fact-checking notes for the notebook method that, for each experiment (5-12 published mean ethylene readings over days), takes sqrt(emission), standardizes it, fits a zero-mean GP (Matérn 5/2 plus a fixed noise SD of 0.10 on the standardized scale), averages five length scales (median day gap x 0.65, 0.9, 1.25, 1.75, 2.5) by log marginal likelihood with equal prior, draws 256 joint posterior paths on a fine day grid, squares them back, reports emission mean = mean^2 + variance, and checks leave-one-out (LOO) RMSE against linear interpolation and an RBF kernel.

Source key (all checked in this session; page numbers are the printed book pages of the free PDFs at gaussianprocess.org/gpml):
- RW = C. E. Rasmussen & C. K. I. Williams, *Gaussian Processes for Machine Learning*, MIT Press, 2006, ISBN 026218253X. Chapters: [Ch. 2 Regression](https://gaussianprocess.org/gpml/chapters/RW2.pdf), [Ch. 4 Covariance Functions](https://gaussianprocess.org/gpml/chapters/RW4.pdf), [Ch. 5 Model Selection](https://gaussianprocess.org/gpml/chapters/RW5.pdf), [Appendix A](https://gaussianprocess.org/gpml/chapters/RWA.pdf).
- Roberts = S. Roberts, M. Osborne, M. Ebden, S. Reece, N. Gibson & S. Aigrain, "Gaussian processes for time-series modelling", *Phil. Trans. R. Soc. A* 371:20110550 (2013), doi [10.1098/rsta.2011.0550](https://doi.org/10.1098/rsta.2011.0550). The journal page returned HTTP 403; I read the authors' preprint dated 22 July 2012: [robots.ox.ac.uk PDF](https://www.robots.ox.ac.uk/~sjrob/Pubs/philTransA_2012.pdf). **Equation numbers below are from that preprint and may differ from the published version.**
- Schulz = E. Schulz, M. Speekenbrink & A. Krause, "A tutorial on Gaussian process regression: Modelling, exploring, and exploiting functions", *J. Math. Psychol.* 85:1-16 (2018), doi 10.1016/j.jmp.2018.03.001; preprint [bioRxiv 10.1101/095190](https://www.biorxiv.org/content/10.1101/095190.full.pdf). Citation confirmed by search only; I did not read its body text.
- sklearn = [scikit-learn User Guide, 1.7 Gaussian Processes](https://scikit-learn.org/stable/modules/gaussian_process.html) (stable docs, read Nov 2026).

---

## 1. Plain-language GP regression: posterior mean, posterior covariance, joint sample paths, length scale (with formulas)

### Takeaway
A GP is a prior over whole functions; conditioning it on the observed points gives another GP whose mean (RW eq. 2.23) is the "best-guess" curve and whose covariance (RW eq. 2.24) says how uncertain, and how correlated, the curve is at any set of times. Joint sample paths are draws from that posterior covariance over the whole grid at once, so neighbouring days move together; the length scale is roughly the time distance over which the curve can change substantially.

### Cited Findings
**Model and predictive equations (RW §2.2, pp. 16-19)**
- Noisy observation model: y = f(x) + ε with i.i.d. Gaussian noise of variance σ_n²; the prior covariance of the observations becomes cov(y) = K(X,X) + σ_n² I (eq. 2.20, p. 16). RW footnote 9: "more complicated noise models with non-trivial covariance" can be handled (§9.2). — [RW ch. 2](https://gaussianprocess.org/gpml/chapters/RW2.pdf)
- Joint prior of training targets and test function values (eq. 2.21, p. 16): [y; f*] ~ N(0, [[K(X,X)+σ_n²I, K(X,X*)], [K(X*,X), K(X*,X*)]]). — [RW ch. 2](https://gaussianprocess.org/gpml/chapters/RW2.pdf)
- "Key predictive equations for Gaussian process regression" (p. 16): f* | X, y, X* ~ N(f̄*, cov(f*)) (eq. 2.22), with posterior mean f̄* = K(X*,X)[K(X,X)+σ_n²I]⁻¹ y (eq. 2.23) and posterior covariance cov(f*) = K(X*,X*) − K(X*,X)[K(X,X)+σ_n²I]⁻¹K(X,X*) (eq. 2.24). — [RW ch. 2](https://gaussianprocess.org/gpml/chapters/RW2.pdf)
- Single-test-point shorthand: f̄* = k*ᵀ(K+σ_n²I)⁻¹y (eq. 2.25) and V[f*] = k(x*,x*) − k*ᵀ(K+σ_n²I)⁻¹k* (eq. 2.26), p. 17. — [RW ch. 2](https://gaussianprocess.org/gpml/chapters/RW2.pdf)
- Interpretation (p. 17): the posterior variance (eq. 2.24) "does not depend on the observed targets, but only on the inputs"; it is the prior covariance minus a positive term representing the information the observations give about the function. To predict noisy test targets y*, add σ_n²I to cov(f*). — [RW ch. 2](https://gaussianprocess.org/gpml/chapters/RW2.pdf)
- Joint vs pointwise (p. 17): eq. 2.24 holds for multiple test inputs, giving the full covariance whose diagonal is the pointwise variances; "eq. (2.23) is the mean function and eq. (2.24) the covariance function of the (Gaussian) posterior process." — [RW ch. 2](https://gaussianprocess.org/gpml/chapters/RW2.pdf)
- Posterior sampling: function values at test inputs "can be sampled from the joint posterior distribution by evaluating the mean and covariance matrix" and using the method of §A.2 (p. 16, stated for the noise-free eq. 2.19; the same procedure applies to eq. 2.22-2.24). An intuitive picture offered by RW: generate functions from the prior and reject those that disagree with the observations, though this is computationally inefficient (p. 15-16). — [RW ch. 2](https://gaussianprocess.org/gpml/chapters/RW2.pdf)
- Sampling recipe (RW §A.2, p. 201): compute the Cholesky factor L with K = LLᵀ, draw u ~ N(0, I), set x = m + Lu; this has covariance LLᵀ = K. — [RW App. A](https://gaussianprocess.org/gpml/chapters/RWA.pdf)
- Roberts gives the same conditioning formulas with a non-zero mean function: m* = μ(x*) + K(x*,x)K(x,x)⁻¹(y(x) − μ(x)) (preprint eq. 8) and C* = K(x*,x*) − K(x*,x)K(x,x)⁻¹K(x*,x)ᵀ (preprint eq. 9). — [Roberts preprint](https://www.robots.ox.ac.uk/~sjrob/Pubs/philTransA_2012.pdf)
- Equivalence (result): the GP posterior mean equals the kernel ridge regression estimator with the same kernel (Kimeldorf & Wahba 1970), and the posterior variance can be read as a worst-case error in an RKHS. — [Kanagawa, Hennig, Sejdinovic & Sriperumbudur, "Gaussian Processes and Kernel Methods: A Review on Connections and Equivalences", arXiv:1807.02582 (2018), §1](https://arxiv.org/abs/1807.02582)

**Length scale**
- RW (p. 15) describes the characteristic length-scale as something that "informally can be thought of as roughly the distance you have to move in input space before the function value can change significantly" (see RW §4.2.1). — [RW ch. 2](https://gaussianprocess.org/gpml/chapters/RW2.pdf)
- For the SE kernel, the mean number of zero up-crossings per unit input in 1-D is (2πℓ)⁻¹, "which confirms the rôle of ℓ as a length-scale" (RW p. 83, using eq. 4.3). — [RW ch. 4](https://gaussianprocess.org/gpml/chapters/RW4.pdf)
- Effects (RW §2.3, Fig. 2.5, pp. 19-21): shortening ℓ makes sample functions "much more wiggly" and error bars "grow rapidly away from the datapoints"; lengthening ℓ explains data "by a slowly varying function with a lot of noise". Far from data the error bars revert to the prior standard deviation. — [RW ch. 2](https://gaussianprocess.org/gpml/chapters/RW2.pdf)
- Roberts (preprint p. 10) describes the SE input scale λ as giving "a typical time-scale" of variation. — [Roberts preprint](https://www.robots.ox.ac.uk/~sjrob/Pubs/philTransA_2012.pdf)

**Prior mean**
- scikit-learn's GaussianProcessRegressor assumes the prior mean is "constant and zero (for normalize_y=False) or the training data's mean (for normalize_y=True)". — [sklearn 1.7.1](https://scikit-learn.org/stable/modules/gaussian_process.html)

### Inferences
- Plain-language check for the notebook: "posterior mean = the GP's best-guess curve given the points and the assumed kernel and noise"; "posterior covariance = how uncertain each day is and how strongly any two days' values move together"; "joint sample path = one complete plausible curve drawn from that posterior, with day-to-day correlation kept". Saying a sample path is "a possible curve consistent with the model and data" is accurate; saying it is "a possible measurement" is not (see section 5).
- Standardize-then-zero-mean is equivalent to using the sample mean of sqrt(emission) as a constant prior mean and fixing the signal SD at the sample SD (same idea as sklearn's normalize_y, which only shifts the mean in the quoted text). Away from data, the posterior reverts to that sample mean, not to zero emission. This matters for extrapolation beyond the last reading.
- Because the signal variance is fixed at 1 (by standardization) and the noise SD is fixed at 0.10, only ℓ is uncertain. Then the noise-to-signal ratio is the same for every experiment, and the absolute noise on the sqrt scale is 0.10 × SD(sqrt emission), which varies by experiment. These are modelling choices, not estimated quantities.

### Gaps
- I did not read Schulz et al. 2018 in full; I could not verify its equation numbers, so cite RW for formulas.
- The published Roberts equation numbers were not checked (the journal site blocked access).

---

## 2. Matérn 5/2 vs RBF / squared exponential: smoothness and why practitioners prefer Matérn

### Takeaway
The SE/RBF kernel gives infinitely mean-square-differentiable (very smooth) functions; Matérn ν = 5/2 gives functions that are exactly twice mean-square differentiable. Stein (1999) argues SE smoothness is unrealistic for many physical processes and recommends Matérn; RW single out ν = 3/2 and 5/2 as probably the most useful cases.

### Cited Findings
- SE kernel: k_SE(r) = exp(−r²/(2ℓ²)) (RW eq. 4.9, p. 83). It "is infinitely differentiable, which means that the GP with this covariance function has mean square derivatives of all orders, and is thus very smooth." RW footnote 6 (ch. 2): it is "sometimes ... called the Radial Basis Function (RBF) or Gaussian". — [RW ch. 4](https://gaussianprocess.org/gpml/chapters/RW4.pdf); [RW ch. 2](https://gaussianprocess.org/gpml/chapters/RW2.pdf)
- RW p. 83: "Stein [1999] argues that such strong smoothness assumptions are unrealistic for modelling many physical processes, and recommends the Matérn class", while noting SE "is probably the most widely-used kernel within the kernel machines field". (Stein, M. L., *Interpolation of Spatial Data: Some Theory for Kriging*, Springer, 1999; cited via RW, not read directly.) — [RW ch. 4](https://gaussianprocess.org/gpml/chapters/RW4.pdf)
- Matérn class: general form eq. 4.14 (p. 84) with modified Bessel function K_ν. "The process f(x) is k-times MS differentiable if and only if ν > k" (p. 85). As ν → ∞ it becomes the SE kernel (p. 85). — [RW ch. 4](https://gaussianprocess.org/gpml/chapters/RW4.pdf)
- Half-integer closed forms (eq. 4.16-4.17, p. 85): k_{ν=5/2}(r) = (1 + √5 r/ℓ + 5r²/(3ℓ²)) exp(−√5 r/ℓ). **This matches the notebook's formula exactly** (unit amplitude). — [RW ch. 4](https://gaussianprocess.org/gpml/chapters/RW4.pdf)
- RW p. 85: "It is possible that the most interesting cases for machine learning are ν = 3/2 and ν = 5/2": ν = 1/2 is "very rough", and for ν ≥ 7/2, without explicit prior knowledge of higher derivatives, "it is probably very hard from finite noisy training examples" to distinguish values of ν ≥ 7/2 or even finite ν from SE. ν = 5/2 was used by Cornford et al. (2002). — [RW ch. 4](https://gaussianprocess.org/gpml/chapters/RW4.pdf)
- scikit-learn: ν = 3/2 and 5/2 "are popular choices for learning functions that are not infinitely differentiable (as assumed by the RBF kernel) but at least once (ν = 3/2) or twice differentiable (ν = 5/2)." The RBF "is infinitely differentiable ... and [GPs with it] are thus very smooth". — [sklearn](https://scikit-learn.org/stable/modules/gaussian_process.html)
- Kanagawa et al. (§2.1, Ex. 2.2) contrast Matérn functions, which have "a finite degree of smoothness", with SE; §2.2 says an SE sample path "is infinitely continuously differentiable". — [arXiv:1807.02582](https://arxiv.org/abs/1807.02582)
- **Conflict:** Roberts preprint (p. 10) says Matérn GP functions are "only (ν + 1/2) times differentiable", which would give 3 for ν = 5/2. This disagrees with RW's "k-times MS differentiable iff ν > k" (2 for ν = 5/2) and sklearn ("twice differentiable"). Treat the Roberts sentence as an error or typo in the preprint. — [Roberts preprint](https://www.robots.ox.ac.uk/~sjrob/Pubs/philTransA_2012.pdf) vs [RW ch. 4](https://gaussianprocess.org/gpml/chapters/RW4.pdf)

### Inferences
- Safe wording: "Matérn 5/2 assumes a curve that is smooth (twice differentiable in the mean-square sense) but not infinitely smooth; the RBF/squared-exponential kernel assumes infinite smoothness." Avoid saying Matérn sample paths are "exactly twice differentiable" without the mean-square qualifier (see Gaps).
- With 5-12 points, the data cannot really tell 3/2, 5/2 and SE apart (RW's remark, p. 85). The LOO comparison against RBF is therefore a sensitivity check, not evidence that one kernel is "true".
- The squared output g² of a twice-differentiable g is also twice differentiable, so the square-back step does not reduce smoothness.

### Gaps
- RW states mean-square differentiability. I did not find (in the time available) a checked primary statement of almost-sure *sample-path* differentiability for Matérn ν = 5/2 (commonly given as ⌈ν⌉−1 = 2 times). Kanagawa et al. §4.4 covers sample-path properties, but that part was truncated in my fetch.

---

## 3. Weighting a discrete grid of length scales by marginal likelihood (Bayesian model averaging)

### Takeaway
Yes, this is recognised: it is a discrete (grid/quadrature) approximation to marginalising the hyperparameter (RW eqs. 5.5-5.7; Roberts preprint eqs. 23-26), and averaging the predictions is Bayesian model averaging (Hoeting et al. 1999). RW note that with few points (their example uses 7) the marginal likelihood can support several explanations, and "one ought to weight predictions from alternative explanations according to their posterior probabilities." The answer is only as good as the grid and the (implicit) prior, and weight at a grid edge means the grid did not bracket the data-supported range.

### Cited Findings
- Log marginal likelihood (RW eq. 2.30, p. 19; repeated as eq. 5.8, p. 113): log p(y|X) = −½ yᵀ(K+σ_n²I)⁻¹y − ½ log|K+σ_n²I| − (n/2) log 2π. It also follows directly from y ~ N(0, K+σ_n²I). — [RW ch. 2](https://gaussianprocess.org/gpml/chapters/RW2.pdf); [RW ch. 5](https://gaussianprocess.org/gpml/chapters/RW5.pdf)
- Term roles (RW p. 113): −½yᵀK_y⁻¹y is "the data-fit" (the only term that uses the targets); ½log|K_y| "is the complexity penalty depending only on the covariance function and the inputs"; (n/2)log 2π "is a normalization constant". Data fit decreases monotonically with length scale; the complexity penalty term favours longer length scales. — [RW ch. 5](https://gaussianprocess.org/gpml/chapters/RW5.pdf)
- Hierarchy (RW §5.2, pp. 108-109): hyperparameter posterior p(θ|y,X,H) = p(y|X,θ,H)p(θ|H)/p(y|X,H) (eq. 5.5), normaliser p(y|X,H) = ∫p(y|X,θ,H)p(θ|H)dθ (eq. 5.6), model posterior eq. 5.7. The integral in eq. 5.6 "may be difficult"; the common shortcut, maximising the marginal likelihood, "is known as type II maximum likelihood (ML-II)" and "opens up the possibility of overfitting, especially if there are many hyperparameters". A Laplace approximation is good "if the posterior for θ is fairly well peaked". — [RW ch. 5](https://gaussianprocess.org/gpml/chapters/RW5.pdf)
- Multiple optima (RW §5.4.1, p. 115-116): "every local maximum corresponds to a particular interpretation of the data". In their 7-point example, the model "can't confidently reject either of the two possibilities" (complex/low noise vs simple/high noise), and "According to the Bayesian formalism, one ought to weight predictions from alternative explanations according to their posterior probabilities." With much larger data sets one optimum often dominates, so averaging "may not be necessary". — [RW ch. 5](https://gaussianprocess.org/gpml/chapters/RW5.pdf)
- Roberts §4 (preprint): GP hyperparameters "we must marginalise", with predictive p(y*|y) = ∫p(y*|y,θ)p(y|θ)p(θ)dθ / ∫p(y|θ)p(θ)dθ (preprint eq. 23). Maximum likelihood treats the likelihood as a Dirac delta at the maximiser, which "completely ignores the width of the integrands" and suits cases with "a great deal of data". Simple Monte Carlo weights samples drawn from the prior; Roberts criticises it for ignoring sample locations (e.g., duplicated samples get double weight) and promotes Bayesian quadrature. — [Roberts preprint](https://www.robots.ox.ac.uk/~sjrob/Pubs/philTransA_2012.pdf)
- RW p. 115: hyperparameter estimation must distinguish "fixed-domain asymptotics" (denser points in a region) from "increasing-domain asymptotics" (Stein 1999 §3.3); in a time-series setting the latter is natural. — [RW ch. 5](https://gaussianprocess.org/gpml/chapters/RW5.pdf)
- scikit-learn: "As the LML may have multiple local optima, the optimizer can be started repeatedly". — [sklearn](https://scikit-learn.org/stable/modules/gaussian_process.html)
- BMA reference: J. A. Hoeting, D. Madigan, A. E. Raftery & C. T. Volinsky, "Bayesian Model Averaging: A Tutorial", *Statistical Science* 14(4):382-401 (1999). The abstract argues that ignoring model uncertainty leads "to over-confident inferences". A printing error dropped all minus signs; a correction appeared in *Stat. Sci.* 15(3):193-195 (2000). — [Project Euclid](https://www.projecteuclid.org/euclid.ss/1009212519)

### Inferences
- The notebook's LML omits −(n/2)log 2π. That is fine: for one experiment the constant is identical across grid points and cancels when weights are normalised (w_i ∝ exp(LML_i − max_j LML_j)). Check that K in the formula includes the 0.10² noise on the diagonal (RW eq. 2.30 uses K + σ_n²I).
- "Equal prior over five grid values" with ratios 0.65 → 2.5 is effectively a uniform prior over a few log-spaced length scales, truncated to [0.65, 2.5] × median gap. That prior is a modelling choice and should be stated.
- Edge pitfalls: if most weight sits on 2.5× (or 0.65×), the LML would probably keep rising beyond the grid, so the average is clipped by the grid, not set by the data. Honest options are to report the edge weight, widen the grid, or say the result is conditioned on the bounded range. Large weight on the longest scale means near-linear or near-constant curves between points; large weight on the shortest scale means wiggly curves with uncertainty that balloons between points.
- With n = 5-12, LML curves are usually flat, so weights are spread out and sensitive to the noise SD (RW Fig. 2.5 shows how ℓ and noise trade off). Fixing the noise at 0.10 removes that trade-off and should be stated as an assumption, not described as an estimated measurement error.
- Mixture correctness: under BMA, the posterior at each time is a mixture of Gaussians, not a single Gaussian. Correct sampling picks the component (length scale) for each path with probability w_i, then draws a joint path from that component. Equivalently, the mixture mean is Σw_iμ_i and the mixture variance is Σw_i(σ_i² + μ_i²) − (Σw_iμ_i)².

### Gaps
- I found no source that specifically discusses grid-edge weight concentration for GP length scales; the pitfall statements above are inference from the general marginalisation framework.

---

## 4. Square-root transform for non-negativity: is E[f²] = μ² + σ² correct; caveats

### Takeaway
Yes: E[g²] = (E g)² + Var g is an identity for any random variable with finite variance, so for a Gaussian (or mixture) posterior of g = √emission, the posterior mean of emission is μ² + σ² *in the original sqrt units*. Squared-GP and square-root-warped GPs are established (Gunter et al. 2014 WSABI; Lloyd et al. 2015). Caveats: sign ambiguity (g and −g give the same emission), folding of negative draws near zero, and the need to undo standardization before squaring.

### Cited Findings
- WSABI (T. Gunter, M. A. Osborne, R. Garnett, P. Hennig & S. J. Roberts, "Sampling for Inference in Probabilistic Models with Fast Bayesian Quadrature", NIPS 27, 2014, [arXiv:1411.0439](https://arxiv.org/abs/1411.0439)): place a GP on the square root, ℓ(x) = α + ½ℓ̃(x)² with ℓ̃ ~ GP(0,K) (§3). The moment-matched version (WSABI-M, eqs. 11-12) has mean m^M = α + ½(m̃² + C̃(x,x)) (squared posterior mean **plus** posterior variance) and covariance C^M(x,x′) = ½C̃(x,x′)² + m̃(x)C̃(x,x′)m̃(x′). The linearised version (WSABI-L, eqs. 7, 9, 10) drops the variance term: m^L = α + ½m̃². The paper states moment matching gives higher mean and variance far from observations. — [ar5iv 1411.0439](https://ar5iv.arxiv.org/html/1411.0439)
- WSABI rationale: the square-root transform "enforces non-negativity without the approximations" of earlier log-transform work and "halves the dynamic range of the function we model". — [ar5iv 1411.0439](https://ar5iv.arxiv.org/html/1411.0439)
- Lloyd, Gunter, Osborne & Roberts, "Variational Inference for Gaussian Process Modulated Poisson Processes", ICML 2015, PMLR 37:1814-1822: intensity λ(x) = f²(x) with f a GP, "achieving a non-negative prior". They prefer f² to exp(f) and probit for tractability. Caveat quoted: "the square transform is not a one-to-one function—any rate function λ may have been generated by f² or (−f)²—this sign ambiguity is integrated out in a Bayesian sense." — [PMLR](https://proceedings.mlr.press/v37/lloyd15.html); [arXiv:1411.0254](https://arxiv.org/abs/1411.0254)
- Warped GPs (learned monotone transform): E. Snelson, C. E. Rasmussen & Z. Ghahramani, "Warped Gaussian Processes", *Advances in Neural Information Processing Systems 16* (NIPS 2003 conference, proceedings published 2004), pp. 337-344. A nonlinear transform is learned so the transformed data are well modelled by a GP; it outperformed a GP with a fixed transform on their benchmarks. — [NeurIPS proceedings](https://proceedings.neurips.cc/paper/2003/hash/6b5754d737784b51ec5075c0dc437bf0-Abstract.html)

### Inferences
- **Correctness condition for the notebook:** if z is the standardized sqrt value with posterior mean μ_z and variance σ_z², and g = m + s·z (m, s = mean and SD of sqrt(emission)), then E[emission] = E[g²] = (m + sμ_z)² + s²σ_z². Applying "μ² + σ²" to standardized μ_z, σ_z² is wrong. The formula also holds for the BMA mixture if μ and σ² are the mixture mean and variance (identity holds for any distribution).
- Using the 256 squared paths, the Monte Carlo mean of g² should approach (m + sμ_z)² + s²σ_z². A useful check is to compare the two.
- The analytic mean μ² + σ² is always ≥ μ², i.e. above the squared posterior-mean curve; the gap is largest where uncertainty is largest (between sparse points, at the ends). That matches WSABI's remark that moment matching raises the mean away from observations. The notebook should explain that "mean emission" curves sit above "squared mean" curves for this reason, not because of the data.
- Folding: sqrt(emission) is ≥ 0, but the GP on g is unconstrained. Near low readings (e.g., the 0 uL/kg/h day-0 tomato reading) many draws of g are negative, and squaring folds them back to positive values. The result is non-negative but biased upward near zero, and the implied distribution of emission there is a scaled non-central chi-square shape, not Gaussian. Percentile bands of g² are valid percentiles of the transformed model, but the lower band near zero can be compressed.
- Sign ambiguity (Lloyd et al.) matters most for inference of g. Here g is fitted directly to observed √y ≥ 0, so the posterior is anchored on the positive branch near data; the ambiguity shows up mainly as folding where the posterior straddles zero.
- Transform on published means: √(mean of replicates) ≠ mean of √(replicates) (Jensen's inequality). Treating each published mean as one observation of √emission is an approximation; this is an inference with no project-specific source.
- Alternatives a reviewer might raise: log transform (needs a positive offset for zero readings; exp(·) changes mean and variance), or a learned warping (Snelson et al.). The square root is a defensible, documented choice, but it is a modelling choice.

### Gaps
- No source found that tests the square-root GP specifically on sparse climacteric/ethylene curves.

---

## 5. Pitfalls: bands vs confidence intervals; sample paths are not data; LOO limits; numerics

### Takeaway
Posterior percentile bands are Bayesian credible bands conditional on the kernel, noise level, length-scale grid and transform. They are not frequentist confidence intervals for the real process, and their coverage can be poor. Sample paths are model outputs, not new measurements. With 5-12 points, LOO is noisy and partly extrapolative. Numerically, use Cholesky solves (not explicit inverses), compute log|K| from the Cholesky diagonal, and add jitter or use an eigendecomposition only when the fine-grid posterior covariance is near-singular.

### Cited Findings
**Bands vs confidence intervals**
- B. Szabó, A. W. van der Vaart & J. H. van Zanten, "Frequentist coverage of adaptive nonparametric Bayesian credible sets", *Annals of Statistics* 43(4):1391-1428 (2015), doi 10.1214/14-AOS1270: nonparametric Bayesian credible sets can have good frequentist coverage under undersmoothing priors but "can have coverage zero and be far too small otherwise"; adaptive credible sets attain coverage only after excluding a set of "bad" truths (asymptotic theory, not small-n). — [Project Euclid](https://projecteuclid.org/journals/annals-of-statistics/volume-43/issue-4/Frequentist-coverage-of-adaptive-nonparametric-Bayesian-credible-sets/10.1214/14-AOS1270.full); [arXiv:1310.4489](https://arxiv.org/abs/1310.4489)
- RW itself labels ±2 SD regions as "95% confidence region" (e.g., Fig. 2.5 caption, p. 20). This is the textbook's loose usage; in Bayesian terms they are pointwise credible (posterior) regions under the fixed hyperparameters. — [RW ch. 2](https://gaussianprocess.org/gpml/chapters/RW2.pdf)
- RW p. 17: posterior variance depends only on input locations, not on the observed values. — [RW ch. 2](https://gaussianprocess.org/gpml/chapters/RW2.pdf)

**Leave-one-out**
- RW §5.4.2 (pp. 116-117): LOO predictive log probability eq. 5.10; sum eq. 5.11 ("log pseudo-likelihood"). Closed-form LOO mean and variance from the full inverse: μ_i = y_i − [K⁻¹y]_i/[K⁻¹]_ii and σ_i² = 1/[K⁻¹]_ii (eq. 5.12, where K includes noise), so LOO costs O(n³) once plus O(n²). These closed forms hold **for fixed hyperparameters**. — [RW ch. 5](https://gaussianprocess.org/gpml/chapters/RW5.pdf)
- RW p. 111: LOO-CV is the extreme case of k-fold with k = n. — [RW ch. 5](https://gaussianprocess.org/gpml/chapters/RW5.pdf)

**Numerics**
- RW Algorithm 2.1 (p. 19): L = cholesky(K + σ_n²I); α = Lᵀ\(L\y); mean = k*ᵀα; v = L\k*; variance = k(x*,x*) − vᵀv; log p(y|X) = −½yᵀα − Σ_i log L_ii − (n/2)log 2π. Cholesky is used "instead of directly inverting the matrix, since it is faster and numerically more stable"; the log determinant is computed from the Cholesky factor because "for large n it may not be possible to represent the determinant itself". Costs n³/6 and n²/2. — [RW ch. 2](https://gaussianprocess.org/gpml/chapters/RW2.pdf)
- RW §A.4 (p. 202): Cholesky "is considered numerically extremely stable ... so it is the method of choice when it can be applied." — [RW App. A](https://gaussianprocess.org/gpml/chapters/RWA.pdf)
- RW §A.2 (p. 201), sampling jitter: "In practice it may be necessary to add a small multiple of the identity matrix εI to the covariance matrix for numerical reasons", because eigenvalues "can decay very rapidly" and "without this stabilization the Cholesky decomposition fails". The effect "is to add additional independent noise of variance ε", which "can usually be chosen to have inconsequential effects on the samples". — [RW App. A](https://gaussianprocess.org/gpml/chapters/RWA.pdf)
- scikit-learn: alpha (added noise) "can also be helpful for dealing with numeric instabilities during fitting as it is effectively implemented as Tikhonov regularization, i.e., by adding it to the diagonal of the kernel matrix." — [sklearn](https://scikit-learn.org/stable/modules/gaussian_process.html)
- Matrix products in derivative formulas "should not be computed directly" (RW ch. 5 footnote 5, p. 114). — [RW ch. 5](https://gaussianprocess.org/gpml/chapters/RW5.pdf)

### Inferences
- **LOO leakage check:** if the BMA weights are computed once on all n points and then reused for each LOO fold, the held-out point influenced the length-scale weights, so the LOO RMSE is somewhat optimistic. Recomputing the weights inside each fold avoids this. Linear interpolation has no hyperparameters, so the comparison should be like-for-like.
- With 5 points, two of the LOO folds (first and last day) are extrapolations: the GP reverts toward the experiment mean, and linear interpolation needs an extrapolation rule. Each RMSE rests on 5-12 residuals and should not be read as a precise skill estimate. State whether the RMSE is on the emission scale or the sqrt/standardized scale, and whether predictions are squared means or μ² + σ².
- Training-set noise: σ_n = 0.10 adds 0.01 to the diagonal of the 5-12 × 5-12 training matrix, which is usually enough for a stable Cholesky. The 256-path draw on a *fine* grid uses the posterior covariance of f* (eq. 2.24), which is nearly singular (adjacent grid points are almost perfectly correlated), so it typically needs jitter (e.g., 1e-10 to 1e-8 relative to unit variance) or an eigendecomposition with negative eigenvalues clipped to zero. Either is acceptable; the notebook should say which and how big. Sampling noisy y* instead (adding σ_n²) would make paths jagged and would represent simulated measurements, not the latent curve.
- Sample paths are draws from the model posterior conditioned on the same 5-12 points. They are not independent measurements, should not be refitted as if they were data, and do not add information about the real fruit (this matches the project rule in AGENTS.md against treating generated trajectories as independent measurements).

### Gaps
- No small-n (n ≈ 5-12) coverage study for GP credible bands was found; the Szabó et al. results are asymptotic.

---

## 6. How to describe GP-generated synthetic curves honestly

### Takeaway
Describe them as model-based interpolations: plausible smooth curves consistent with the published means *under stated assumptions* (sqrt transform, Matérn 5/2 smoothness, fixed 0.10 standardized noise, five-value length-scale grid with equal prior). Bands are posterior (credible) percentiles of that model, not confidence intervals or measured variability, and the curves are not new experimental data.

### Cited Findings
- GP predictions and uncertainty depend directly on the chosen hyperparameters; different length-scale/noise settings give visibly different curves and error bars on the same data (RW §2.3, Fig. 2.5, pp. 19-21). — [RW ch. 2](https://gaussianprocess.org/gpml/chapters/RW2.pdf)
- Ignoring model uncertainty leads to over-confident inference (Hoeting et al. 1999 abstract), which supports averaging over length scales but also implies the remaining fixed choices (kernel family, noise, transform) still carry unrepresented uncertainty. — [Project Euclid](https://www.projecteuclid.org/euclid.ss/1009212519)
- Credible sets need not have frequentist coverage (Szabó et al. 2015). — [Project Euclid](https://projecteuclid.org/journals/annals-of-statistics/volume-43/issue-4/Frequentist-coverage-of-adaptive-nonparametric-Bayesian-credible-sets/10.1214/14-AOS1270.full)
- Posterior variance reflects input spacing and assumed kernel/noise, not the observed scatter (RW p. 17). — [RW ch. 2](https://gaussianprocess.org/gpml/chapters/RW2.pdf)

### Inferences
Suggested accurate phrasings (convention/inference, not quotations):
- "Each grey curve is one draw from a Gaussian-process model fitted to the published mean readings. Curves pass near the measured points and vary most between and beyond them."
- "The band shows the 2.5-97.5 percentiles of the model's 256 draws. It reflects the model's uncertainty about the curve between sparse readings, given the assumed smoothness and noise; it is not a measured confidence interval and is not replicate-to-replicate variation."
- "The fixed noise SD of 0.10 (standardized sqrt scale) is an assumption; the source papers report means, and this value is not a measured error distribution."
- "The 'mean emission' curve is mean² + variance on the square-root scale (after undoing standardization), which is the expected value of the squared curve; it lies above the square of the mean curve where uncertainty is large."
- "Length-scale weights come from the log marginal likelihood with equal prior weight on five candidates; if most weight lands on the largest or smallest candidate, the choice is limited by the candidate range."
- "Synthetic curves are not additional data. They must not be used as independent measurements for refitting or validating the same model."
- Avoid: "confidence interval", "simulated measurements", "the true curve", "validated" (LOO on 5-12 points compares interpolators; it does not validate the biology), and "infinitely smooth" for Matérn.

### Gaps
- No published style guide on describing GP synthetic data was found; the phrasings above are inferences from the cited technical sources.
