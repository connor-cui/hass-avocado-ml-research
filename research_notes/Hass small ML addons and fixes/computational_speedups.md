# Small computer-science speed-ups for one component of the Hass Gwanpua pipeline (sub-question 3)

AI-written (Claude), 8 Dec 2026, deep-research pass 4. Project code was read but **not run**, so every speed-up for this laptop is a sourced figure from another problem or an inference that must be measured. This extends `research_notes/Hass ML research grade review/bayesian_computation.md`. That file already covers the install status of Stan, NumPyro, JAX and Pyro, the Pyro `potential_fn` route, and the argument for adding emulator variance to the likelihood; those points are not repeated here.

**Verification levels.**
- [DOC]: official documentation page opened.
- [README]: GitHub README opened.
- [PYPI]: PyPI file list opened.
- [FULL]: full text opened (at least about 100k characters).
- [ABS]: abstract page only.
- [GIST]: community benchmark gist opened. The hardware is not stated.
- [SRCH]: search-engine summary only, not opened.
- [LOCAL]: project file read.
- "Inference": my reasoning, not a sourced figure.

**What the code does today** (all [LOCAL]):

- `study3m.mb_simulate`
  - Calls `solve_ivp(method="LSODA", rtol=1e-7, atol=per-state, max_step=0.25)` on a 9-state system (8 Gwanpua states plus the Eq. 14 barrel gas).
  - The RHS returns a Python list built from `M.rhs`.
  - No `jac` is passed, so LSODA estimates its Jacobian by finite differences.
- `study3m.refit_mb`
  - Calls `least_squares` with the default `jac='2-point'`, 4 starts (the published θ plus 3 starts at N(0, 0.5) around it), bounds of ±3 and `max_nfev=200`.
  - The residual loops over the barrels one after another.
- `study3b.EmulatorV2`
  - 4 hidden layers, width 512, GELU.
  - Input is θ − θ_pub plus a barrel one-hot; output is one log-efflux value per grid day.
  - It is cast to float64 for sampling.
- `study3b.Posterior.logp/grad`
  - Already batches C chains: emulator input is (C·S) × (4 + NB).
  - Uses `torch.autograd.grad`, with `torch.set_num_threads(1)` per process.

---

## Q1. Exact gradients for least squares and MCMC: forward sensitivities, torchdiffeq (adjoint), JAX/diffrax, sunode vs finite differences (4 parameters)

### Takeaway
For 4 parameters the main gain from exact gradients is **reliability, not speed**: forward-sensitivity Jacobians remove the finite-difference noise that the current `least_squares` setup almost certainly has with an rtol = 1e-7 ODE.
- **Speed:** expect only about 1.2-2.5x per optimiser iteration in pure SciPy. Raue et al. measured about 10x on a larger model with CVODES.
- **Cheapest route:** derive the augmented 9 + 36 = 45-state sensitivity system in NumPy (or generate it with SymPy) and pass it as `jac=` to `least_squares`.
- **Larger exact-ODE routes:** sunode (conda-forge, CVODES adjoint) could make an *exact-ODE* gradient cheap enough to compete with the emulator. JAX/diffrax is the other option, but its Windows support is experimental.
- **torchdiffeq is a poor fit:** it lists no stiff solver.

### Cited Findings
- **Raue et al. 2013** (PLOS ONE 8(9):e74335, DOI 10.1371/journal.pone.0074335) [FULL, first 100k of 106k characters] — [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0074335)
  - Finite-difference gradients of ODE models showed "significant numerical instabilities": solver error in the difference of two nearly identical solutions can dominate, and there is no generic way to choose the step. This gave unreliable results and early optimiser termination.
  - Sensitivity equations solved with CVODES gave stable derivatives, inherit the system's stiffness, and were **about 10x faster** than finite differences for the JAK2/STAT5 model.
- **SciPy `least_squares`** [DOC] — [SciPy docs](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html)
  - The default `jac` is `'2-point'`; `'3-point'` "is more accurate, but requires twice as many operations".
  - `'cs'` (complex step) needs `fun` that can be "analytically continued to the complex plane".
  - A callable may return the Jacobian.
  - `diff_step=None` means "a conventional 'optimal' power of machine epsilon", applied relative to x.
  - `max_nfev` is "separate to those used in numerical approximation of the jacobian", so finite-difference calls are extra.
- **SciPy `solve_ivp`** [DOC] — [SciPy docs](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html)
  - Has no sensitivity-analysis option. The page does not mention sensitivities, so the augmented system must be written by hand.
  - Radau, BDF and LSODA need a Jacobian, and approximate it by finite differences if `jac=None`. The page says it is "generally recommended to provide the Jacobian".
- **Fröhlich & Sorger 2022, Fides** (PLoS Comput Biol 18(7):e1010322, DOI 10.1371/journal.pcbi.1010322) [FULL, first 100k of 169k characters] — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9312381/)
  - Python optimisers (fides and SciPy `least_squares` trf, "ls_trf") were fed derivatives from AMICI, i.e. CVODES sensitivities, through pyPESTO.
  - On 13 benchmark ODE models, ls_trf was better than fides 2D/GN on 3, similar on 1, worse on 4 and had zero successes on 5. "No single method was uniformly superior."
- **torchdiffeq** [README] — [GitHub](https://github.com/rtqichen/torchdiffeq)
  - Solvers: dopri8, dopri5 (default), bosh3, fehlberg2, adaptive_heun, plus fixed-step euler, midpoint, rk4, explicit_adams and implicit_adams. No solver is described as designed for stiff problems.
  - `odeint_adjoint` uses O(1) memory (it solves an adjoint ODE backward); `func` must be an `nn.Module`.
  - Plain `odeint` backpropagates through the solver internals; the README says this is not numerically stable for all solvers but should be fine with dopri5.
  - `y0` may be a tensor of any dimension, so a batch dimension is possible.
  - `scipy_solver` is available.
- **diffrax** [README] — [GitHub](https://github.com/patrick-kidger/diffrax); Kidger thesis, arXiv:2202.02435
  - ODE/SDE/CDE solvers, including implicit solvers; "Everything is vmappable"; multiple adjoint methods.
  - `pip install diffrax`, Python 3.10+.
  - No Windows notes. The docs site (docs.kidger.dev) failed DNS lookup, so the exact list of stiff solvers was not verified.
- **JAX on Windows:** CPU wheels are published but labelled *experimental*; CUDA on Windows needs WSL2 — [JAX installation](https://docs.jax.dev/en/latest/installation.html) [SRCH; the DOC-level citation is in bayesian_computation.md].
- **sunode** [README] — [GitHub](https://github.com/pymc-devs/sunode)
  - Wraps the SUNDIALS ADAMS/BDF solvers and supports adjoint ODEs for gradients.
  - The RHS can be written in SymPy. sunode then differentiates it symbolically, applies common-subexpression elimination and compiles it with Numba, "so there is no Python overhead during solving"; Jacobian, adjoint and quadrature functions are generated.
  - The main install route is conda-forge. On Windows, a development install needs the right Visual Studio on PATH, and PyMC sampling on Windows needs a single core.
  - Reported speed: about **200 µs vs about 40 ms for `solve_ivp`** on Lotka-Volterra at tolerance 1e-10. The advantage shrinks for larger problems.
  - No release information is shown; 162 commits.

### Inferences
- **The finite-difference noise problem is probably live in `refit_mb` (cheapest accuracy fix; inference to check).**
  - The 2-point default step is about √ε ≈ 1.5e-8 relative to θ, which is order 1-10 on the log scale.
  - LSODA at rtol = 1e-7 has a solution error of order 1e-7 relative. When the adaptive step sequence changes between the two solves, the finite-difference error is about rtol/h, i.e. order 1 to 10 relative.
  - This is the exact failure Raue et al. describe.
  - **10-minute fix:** set `diff_step≈1e-4–1e-3`. Truncation error is then about h and noise about rtol/h, roughly 1e-3 or less. `'3-point'` doubles the cost.
  - **Check:** compare the Jacobian at θ_pub for steps 1e-8, 1e-6, 1e-4 and 1e-3, plus a sensitivity Jacobian once written. A plateau across steps shows where the derivative is trustworthy.
  - This may matter more than any speed-up: noisy Jacobians can stop trf early and make the "4 starts" disagree for numerical rather than identifiability reasons.
- **Forward sensitivities in SciPy, with the cost reasoning:**
  - For p = 4 parameters and n = 9 states, the augmented system is S' = J_y·S + J_θ, giving 9 + 36 = 45 states.
  - One solve then gives the residual and the exact 10 × days × 4 Jacobian, instead of 1 + 4 = 5 solves per iteration now.
  - In Python the 45-state RHS costs perhaps 2-4x one 9-state solve, because it is mostly per-call overhead plus small matrix products. The expected gain is therefore **about 1.2-2.5x per iteration** (inference), well below Raue's 10x (CVODES, compiled, many parameters).
- **Ways to write J_y and J_θ:**
  - by hand;
  - with SymPy `lambdify`;
  - by complex-step differentiation of the *RHS* only, which is exact to machine precision if `M.rhs` uses only analytic NumPy operations (no `abs`/`max`).
  - Complex step on the RHS is safe. Complex step through LSODA is not: the Fortran code is real-valued.
- **Validation:** sensitivity Jacobian vs a large-step central difference to about 1e-4 relative, at 3 θ points and for all barrels. Effort about 0.5-1 day.
- **For HMC on the exact ODE:** the gradient is Jᵀr from the same sensitivities, so one augmented solve per barrel per gradient. At an estimated 15-30 ms per barrel in pure SciPy, that is about 150-300 ms per gradient for 10 barrels, roughly 25-50x the emulator's 6.7 ms (inference). Pure-SciPy exact-ODE MCMC is therefore not competitive; this is why compiled routes matter.
- **sunode is the one exact-gradient route that could replace the emulator** for this model.
  - **Why:** compiled CVODES with an adjoint and a SymPy-generated RHS. If its Lotka-Volterra-like speed (≈200 µs per solve) transfers, one barrel's solve plus adjoint might be about 0.5-2 ms, so about 5-20 ms per 10-barrel gradient. That is the same order as the emulator, **with no emulator error** (inference, must be measured).
  - **Install** (all on D:):
    1. Install Miniforge into `D:\miniforge3`.
    2. `& "D:\miniforge3\Scripts\conda.exe" create -p "D:\envs\sunode" -c conda-forge python=3.12 sunode numpy scipy`
  - **Effort:** 1-3 days (re-express `M.rhs` plus the Eq. 14 term in SymPy; equality test against `mb_simulate` to 1e-6).
  - **Risks:**
    - The Python 3.12 conda-forge build was not verified.
    - Arrhenius exponentials and the logit fclim0 initial condition need sensitivities with respect to the *initial state*, which adjoint solvers handle but which need care.
- **diffrax:** gives exact gradients, `vmap` across barrels and draws, and an end-to-end JIT with NumPyro.
  - **Effort:** 2-4 days, including the JAX port of `M.rhs`.
  - **Install:** `D:\...\python.exe -m venv "D:\envs\jax"` then `pip install jax diffrax`.
  - **Risk:** JAX's Windows CPU wheels are "experimental".
  - Ranked below sunode for install risk, above it for ecosystem (NumPyro NUTS). Stiff-solver behaviour (implicit ESDIRK, e.g. Kvaerno) is unverified because the docs site was unreachable.
- **torchdiffeq:** not recommended for this ODE.
  - There is no stiff solver. dopri5 at rtol 1e-7 on a mildly stiff system will take many small steps.
  - Eager PyTorch adds tens of µs per operation per step, so a 9-state solve with gradients would likely be slower than `solve_ivp` (inference).
  - `scipy_solver` gives no autograd gradients (inference from the README listing).
- **Speed vs finite differences for p = 4 (summary):** with 2-point FD the cost is (1 + p) = 5 solves per Jacobian; 3-point is 9.
  - Exact gradients save at most about 5x in solve count. In practice the gain is about 1.2-2.5x in SciPy, and possibly about 5x or more with compiled sensitivities (sunode, diffrax, CVODES).
  - With only 4 parameters, speed alone does not justify a new stack. Accuracy and reliability do.

### Gaps
- **Not opened:**
  - AMICI (Windows support; it needs a C++ toolchain), pyPESTO, scikits.odes / scikit-sundae and diffeqpy;
  - the diffrax documentation (DNS failure), so Kvaerno and other implicit solvers were not checked against the docs.
- No published per-gradient timings exist for an 8- to 9-state ripening ODE in any of these tools; all project-specific figures are inferences.
- Whether `M.rhs` is complex-step safe (no `abs`, `np.maximum` or `np.clip`) was not checked; the code was not opened that far.
- Ripening or postharvest use of sensitivity equations or adjoints: **not found**.
  - Searches used: "fruit ripening model parameter estimation sensitivity equations Gauss-Newton postharvest ODE calibration speed".
  - The nearest hits are a peach sugar-kinetics calibration with practical non-identifiability ([bioRxiv 10.1101/2023.08.10.552764](https://www.biorxiv.org/content/10.1101/2023.08.10.552764.full.pdf), [SRCH]) and a respiration/fermentation dynamic-experiment design study (Strouwen et al. 2022, PLOS Comp Biol, [SRCH]). Neither was opened, and neither reports gradient methods.

---

## Q2. Faster ODE solves: numba RHS, LSODA vs BDF vs Radau, analytic Jacobian, max_step, batched solves, compiled solvers

### Takeaway
The 7 ms per solve is mostly per-RHS-call Python overhead multiplied by the number of steps, and the number of steps is probably inflated by `max_step=0.25` and rtol = 1e-7.

In order of payoff per effort:
1. **Test removing or relaxing `max_step`** against a tight reference (inference: about 1.5-3x if steps are capped).
2. **Batch all 10 barrels into one banded LSODA solve** (inference: about 3-5x per residual).
3. **Numba-compile the RHS** (≈1.9x in a published LSODA micro-benchmark).
4. **Supply an analytic Jacobian** (small gain).

Compiled solvers (numbalsoda ≈10-20x over SciPy LSODA in a gist) are blocked on Python 3.12: there is no Windows wheel since 2022.

### Cited Findings
- **SciPy `solve_ivp` method guidance** [DOC] — [SciPy docs](https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html)
  - Explicit methods "should be used for non-stiff problems" and implicit (Radau, BDF) "for stiff problems". LSODA is "a good universal choice" but "wraps old Fortran code".
  - Array or sparse `jac` is "not supported by 'LSODA'". `jac_sparsity` "will greatly speed up the computations" for Radau/BDF but is not supported by LSODA, which uses `lband`/`uband` instead.
  - `vectorized=True` "allows for faster finite difference approximation of the Jacobian by methods 'Radau' and 'BDF'", but warns of "slower execution for other methods" and for Radau/BDF "in some circumstances (e.g. small len(y0))".
- **Gist benchmark** [GIST] — [Wogan gist](https://gist.github.com/Nicholaswogan/443c7d1778385b5b71bbd35a74289423); [Rackauckas fork](https://gist.github.com/ChrisRackauckas/fd62e005c4c86520306338b6bdae6b79) [SRCH]
  - Problem: ROBER, 3-state stiff, rtol 1e-3, atol 1e-6.
  - SciPy `odeint` (LSODA) ≈489 µs; `odeint` with a Numba-jitted RHS ≈257 µs (**1.9x**); NumbaLSODA ≈25 µs (**about 20x over odeint**); Julia Rosenbrock23 ≈9.2 µs. Hardware not stated.
- **numbalsoda** [README] — [GitHub](https://github.com/Nicholaswogan/numbalsoda) and [PYPI](https://pypi.org/project/numbalsoda/#files)
  - What it is: LSODA (C++ libsoda) plus dop853, callable from Numba; the RHS is a `@cfunc(lsoda_sig)` with pointer arguments.
  - Speed claim: "a lot faster than scipy for most problems"; no event or Jacobian support is documented.
  - Last release 0.3.4 (7 Sep 2022). Windows wheels only for cp36-cp310; **no cp311/cp312 wheel**, so 3.12 must build from the sdist with a C++ compiler.
- **Numba** [DOC] — [Numba install docs](https://numba.readthedocs.io/en/stable/user/installing.html)
  - Version 0.68.1 (released 2026-10-26) supports Python 3.10 to 3.15 and Windows 10+ 64-bit.
  - NumPy 1.22-1.26 or 2.0-2.5. Install with `pip install numba`.
- **sunode:** compiled CVODES BDF, about 200x faster than `solve_ivp` on a small problem — see Q1 [README].
- **SciML benchmark summary:** for stiff ODEs the best method is "much more problem dependent" [SRCH, page not opened] — [SciML multi-language benchmarks](https://docs.sciml.ai/SciMLBenchmarksOutput/dev/MultiLanguage/special_benchmarks/).

### Inferences
- **Where the 7 ms goes (inference):**
  - `max_step=0.25` over a run of several weeks forces at least about 4 steps per day.
  - With LSODA, each step costs about 1-2 RHS calls, plus 9 extra RHS calls per Jacobian refresh (finite differences, n = 9).
  - At about 10-30 µs per Python RHS call (list building plus `M.rhs`), 200-500 calls give about 5-10 ms, which matches the measured 7 ms.
- **Remove or relax `max_step`** (effort 1-2 h, gain about 1.5-3x if the cap is binding; inference).
  - **Accuracy risk:** `max_step` may have been added to stop LSODA stepping over the climacteric onset or a supply change.
  - **Test:** a reference at rtol 1e-10 with `method="Radau"`. Compare log-efflux at the observation days for θ_pub plus about 200 bank θ across all barrels. Accept if the max abs log error is ≤ 1e-4, far below the emulator RMSE (0.0168) and the data noise.
  - **Pre-register** the tolerance before looking.
  - If finite-difference Jacobians are replaced by sensitivities (Q1), rtol could also drop to about 1e-6 for a further about 1.3-1.5x. While FD Jacobians remain, keep rtol tight.
- **LSODA vs BDF vs Radau (inference):** for 9 states, LSODA (compiled Fortran internals) usually has the lowest per-step Python overhead.
  - SciPy's BDF and Radau are pure-Python step loops, so expect them to be slower, not faster, unless the problem is strongly stiff.
  - Keep LSODA and use Radau only as the reference.
  - `vectorized=True` is documented to *slow* LSODA, so do not set it.
- **Analytic Jacobian:** LSODA accepts a callable `jac` (a dense function of t, y), which removes 9 RHS calls per Jacobian evaluation.
  - LSODA reuses Jacobians across steps, so the gain is probably small (about 10-30%; inference).
  - It is worth doing only as a by-product of writing the sensitivity system (Q1), which needs J_y anyway.
- **Batch the barrels into one solve** (effort about half a day; inference about 3-5x for the 10-barrel residual).
  - Stack the 10 barrels as a 90-state vector and write a NumPy RHS vectorised over barrels.
  - Each barrel's 9 × 9 block is decoupled, so the Jacobian is block-diagonal, i.e. banded with `lband=uband=8`. LSODA's banded finite-difference Jacobian then needs about 17 RHS calls instead of 90.
  - Python overhead per RHS call is then shared across 10 barrels.
  - **Costs:**
    - every barrel takes the smallest step any barrel needs;
    - all barrels integrate to the longest horizon;
    - temperatures and flow rates differ per barrel, which is fine (rates are precomputed per barrel).
  - **Check:** equality with the per-barrel solves to 1e-6.
  - The same trick batches **posterior draws** for posterior-predictive checks and for exact-ODE checks of the emulator (Q3).
- **Numba RHS inside `solve_ivp`:** expect about 1.5-2x (the gist's 1.9x), because the solver loop still calls back into Python.
  - Effort 2-4 h. `M.rhs` must become a `@njit` function on arrays (no Python lists).
  - Low risk; checked by equality to 1e-12.
  - Combined with batching, about 5-8x per residual is plausible (inference).
- **numbalsoda:** about 10-20x in principle.
  - **Blocker:** no cp312 Windows wheel, so it needs MSVC Build Tools and a source build, or a separate Python 3.10 venv on D:, with a release from 2022.
  - Not worth it for this project. If tried, use a separate `D:\envs\py310` venv; never change the main `.venv`.
- **Process parallelism:** the 14 cores (with `torch.set_num_threads(1)` per process) are the easiest large factor. See Q5 for multistarts and Jacobian columns. This only helps if folds or chains do not already occupy all cores.

### Gaps
- `GRID_DAYS`, the horizon and the actual LSODA step and RHS counts (`sol.nfev`, `sol.njev`) were not inspected or run. Printing `sol.nfev` for one solve would replace most of the inferences above with a measurement in 1 minute.
- Not opened: scikits.odes / scikit-sundae, and diffeqpy (Julia from Python, which would need a Julia install on D:).
- No benchmark of SciPy BDF, Radau and LSODA on a 9-state biology ODE was opened.

---

## Q3. Emulators with uncertainty: GP, deep ensembles, MC dropout; variance in the likelihood; evaluation speed; calibration checks

### Takeaway
The cheapest defensible uncertainty is **not a new emulator**. Use the existing held-out residuals binned per (barrel, day), recalibrated on a separate split, and then add an **exact-ODE spot-check at posterior draws**.
- Combined cost: about 1 h of CPU and at most half a day of code, with zero added cost per gradient.
- A 5-member **deep ensemble** is the established upgrade (Lakshminarayanan et al. 2017). It costs about 5x per evaluation unless its variance is precomputed.
- **MC dropout** gives a stochastic gradient, which breaks HMC.
- **Exact GPs** do not scale to the full bank on CPU without subsetting, and evaluate more slowly than the MLP.

### Cited Findings
- **Lakshminarayanan, Pritzel & Blundell**, "Simple and Scalable Predictive Uncertainty Estimation using Deep Ensembles", NIPS 2017, arXiv:1612.01474 [ABS] — [arXiv](https://arxiv.org/abs/1612.01474)
  - Ensembles are simple, "readily parallelizable", need little tuning, give "well-calibrated uncertainty estimates" as good as or better than approximate Bayesian NNs, and show higher uncertainty out of distribution.
- **Gal & Ghahramani**, "Dropout as a Bayesian Approximation", ICML 2016, arXiv:1506.02142 [ABS] — [arXiv](https://arxiv.org/abs/1506.02142)
  - Dropout training is framed as approximate Bayesian inference in deep GPs, giving uncertainty "without sacrificing computational cost".
- **Kuleshov, Fenner & Ermon**, "Accurate Uncertainties for Deep Learning Using Calibrated Regression", ICML 2018, arXiv:1807.00263 [ABS] — [arXiv](https://arxiv.org/abs/1807.00263)
  - Uncertainty estimates are often miscalibrated: a nominal 90% interval may contain the truth less than 90% of the time.
  - A Platt-scaling-like recalibration of any regressor is "guaranteed to produce calibrated uncertainty estimates given enough data". Calibration is judged by interval coverage.
- **GPyTorch** (Gardner et al., NeurIPS 2018, arXiv:1809.11165) [ABS] — [arXiv](https://arxiv.org/abs/1809.11165)
  - BBMM reduces exact GP inference from O(n³) to O(n²) and uses batched conjugate gradients.
  - The large accelerations reported are on **GPU**.
- **Emulator surrogate-in-MCMC literature (2026):** [SRCH, abstracts only, not opened]
  - MCMC-informed neural emulators evaluated for "predictive accuracy and uncertainty calibration against the offline Bayesian reference" — [arXiv:2603.10987](https://arxiv.org/abs/2603.10987).
  - Marginalising a random surrogate in the likelihood for PDE inverse problems — [arXiv:2606.20417](https://arxiv.org/pdf/2606.20417).
  - HyperODE reports miscalibration of both single-pass and limited-budget MCMC — [arXiv:2608.00852](https://arxiv.org/pdf/2608.00852).
- The local emulator v2 held-out RMSE is 0.0168 on 5,000 test rows (first 5,000 bank rows) [LOCAL, `study3b.train_emulator_v2`; value as quoted in the brief].

### Inferences
- **Option A: binned held-out variance plus recalibration** (rank 1 for uncertainty; effort 2-4 h, under 5 min of CPU).
  - **Variance estimate:** from the existing 5,000 held-out rows, compute v̂(b, d) as the mean squared emulator error per barrel and grid day, smoothed across days if sparse.
  - **Likelihood:** use ll = −½ Σ (y − m)² / (σ² + v̂) − ½ Σ log(σ² + v̂). The extra term costs nothing per gradient.
  - **Calibration check:** split the held-out rows 50/50 (fit v̂ on one half, check on the other). Report:
    - coverage of 50/90/95% intervals;
    - var(z) for z = err/√v̂, which should be ≈ 1;
    - a PIT histogram.
  - Apply a scalar or isotonic (Kuleshov) recalibration only if needed, and pre-register it.
- **Caution:** held-out rows are drawn from the *bank's* prior range, not the posterior region, so coverage there need not hold where the sampler actually goes. Hence:
- **Option B: exact-ODE spot-check at posterior draws** (rank 1 jointly with A; effort 1-2 h; CPU about 200 draws × 10 barrels × 7 ms ≈ 15 s).
  - After any MCMC run, re-simulate 200 posterior draws with `mb_simulate` and compute the emulator error distribution there. Check it against √v̂ (coverage, z-variance).
  - This is the check that tells whether emulator error matters for the reported posterior. It also answers the bayesian_computation.md point that emulator-generated synthetic data never test the approximation.
  - It is validation of the emulator, not new data, so it is compatible with the rigour rules.
- **Option C: deep ensemble of M = 5 MLPs** (effort about 1 day of code; training = 4 more runs of `train_emulator_v2` with different seeds, run in parallel processes).
  - Use the ensemble mean as m(θ) and the between-member variance (plus Option A's residual variance, because ensembles tend to under-cover in-distribution — check, do not assume) as v(θ).
  - **Per-gradient cost:** about 5x the arithmetic if evaluated inside HMC. The members can be stacked into a batched matmul (`torch.bmm` over stacked weights), which removes 5x Python overhead but not the 5x arithmetic.
  - **Cheaper hybrid:** use the ensemble only offline, to estimate v(θ) on a grid or at the posterior mode, and keep a single MLP in the sampler.
  - **Gradient caveat:** a θ-dependent variance adds ∂v/∂θ terms to the gradient, which can create spurious gradients pushing the sampler toward high-variance (poorly emulated) regions (inference). A frozen v per (barrel, day) avoids this.
- **Option D: MC dropout** (not recommended inside HMC). Each forward pass samples a new mask, so the log-density is random and HMC's Hamiltonian is no longer defined.
  - Fixing masks gives a deterministic ensemble, which is just a worse Option C.
  - It also requires retraining with dropout.
- **Option E: GP emulator** (effort 1-2 days; useful only for a residual model).
  - Exact GP with scikit-learn `GaussianProcessRegressor` is O(n³). This is feasible to about 2-4k training points on CPU (inference), far below the bank size.
  - GPyTorch's O(n²) BBMM gains are GPU-oriented.
  - Prediction costs O(n) for the mean and O(n²) for the variance per point, slower than one MLP forward for n ≳ 1-2k (inference).
  - **Best small use:** a GP on the MLP's *residuals* in 4-D θ (one GP per barrel with grid day as a fifth input, or per principal component), trained on about 2k points concentrated near the posterior. This gives a θ-dependent v with calibrated in-distribution variance. Still more effort than A + B for an unclear gain.
- **Evaluation speed vs the current MLP:**
  - Option A: same cost.
  - Option C: about 5x arithmetic (about 1.2-2x with offline variance).
  - Option D: 10-50 passes, so unusable.
  - Option E: slower for n > about 1k.
- **What a slight gain looks like here:** calibration of the *emulator* (coverage of synthetic ODE truth), not accuracy on fruit. Do not claim fruit-level improvement from emulator UQ.

### Gaps
- Full texts of the 2026 surrogate-in-MCMC papers were not read; none was found that uses an ensemble neural ODE emulator with variance inflation and coverage checks in one method. Search used: "neural network ensemble surrogate MCMC ODE emulator uncertainty likelihood inflation calibration coverage".
- Ensemble size (M = 5) is common practice; the number was not confirmed from the deep-ensembles full text, which was not opened.
- Emulator UQ in ripening or postharvest models: **not found** in the searches above.

---

## Q4. Emulator gradient speed: Python overhead, torch.compile, batching chains, float32 with float64 accumulation (4 × 512 MLP, batch 9)

### Takeaway
For width 512 in float64, the arithmetic floor is already about 1-2 ms of the 6.7 ms per gradient (inference). Pure overhead removal can therefore give at most about 2-4x.

Low-risk levers, in order:
1. **Batch more chains per call** (already supported by `Posterior`).
2. **Float32 network evaluation with float64 log-density sums**, about 1.5-2x, with an error far below the emulator RMSE.
3. **Freeze network parameters** (`requires_grad_(False)`) and use `torch.inference_mode`-free `autograd.grad` (small).
4. **`torch.compile`:** uncertain on Windows CPU. No CPU small-MLP benchmark was found, and compile overhead can exceed the gain for tiny kernels.

The bigger lever for sampling wall-clock is fewer gradients (geometry, covered in bayesian_computation.md), not cheaper ones.

### Cited Findings
- **KernelBench** (arXiv:2502.10517) [SRCH] — [arXiv](https://arxiv.org/pdf/2502.10517): `torch.compile` "can exhibit higher runtimes than PyTorch Eager" because of runtime overhead that is significant for small kernels.
- **`mode="reduce-overhead"`** relies on CUDA graphs per the GPU-side discussions found. No CPU small-MLP benchmark was found [SRCH] — [PyTorch forum](https://discuss.pytorch.org/t/inference-speed-problem/189881); [arXiv:2605.10777](https://arxiv.org/pdf/2605.10777).
- **PyTorch micro-optimisation post** (Jan 2024; i9-11900K) [DOC-level dev forum post] — [dev-discuss](https://dev-discuss.pytorch.org/t/micro-optimizations-for-the-most-micro-of-benchmarks/1836)
  - Eager `x + 1` micro-benchmark ≈4.5 µs per call.
  - Compiled-path savings of about 1.9 µs per kernel call and 1.7 µs per allocation.
  - This shows per-op overhead is in the low-µs range on CPU.
- **AWS Graviton CPU inductor:** about 1.35x geomean latency gain on 45 (larger) models with weight prepacking and freezing [SRCH] — [AWS blog](https://aws.amazon.com/jp/blogs/machine-learning/accelerated-pytorch-inference-with-torch-compile-on-aws-graviton-processors/).
- **Already in bayesian_computation.md:** NumPyro's end-to-end JIT vs Pyro on a small model (≈0.09 vs ≈30 ms per leapfrog, [SRCH] there). Not repeated.

### Inferences
- **Arithmetic floor** (inference; NG = number of grid days, NB = number of barrels from `study3b`).
  - **Work:** per row about (4 + NB)·512 + 3·512² + 512·NG ≈ 0.8M multiply-adds. With 9 rows, forward ≈ 7M MAC, and backward to the inputs ≈ another 7M, so ≈ 30 MFLOP per gradient.
  - **Throughput:** a single core sustains roughly 15-30 GFLOP/s in float64 on these thin (9-row) matrix products, giving **about 1-2 ms**.
  - **Overhead:** about 40-80 autograd operations at a few µs each adds about 0.2-0.5 ms.
  - So, unlike the width-256 estimate in bayesian_computation.md, the 6.7 ms is not mostly overhead. The remaining gap (thin-matrix efficiency, GELU erf in float64, allocation) is what compile or float32 can attack.
  - **Check first:** time `em(th, oh)` alone, and the forward plus backward, with `torch.utils.benchmark.Timer`.
- **Batch chains** (effort: none or tiny; inference about 1.5-2.5x per chain).
  - `Posterior.logp` already takes C chains. With C = 4, the matmuls become 36-row and the per-row cost falls because BLAS efficiency rises with M.
  - This works for fixed-L HMC. NUTS trees differ per chain, so batching chains in NUTS needs synchronised or "batched NUTS" logic; do not hand-write it (the project's own diagnosis).
  - Separate processes per chain on separate cores are simpler and scale linearly up to 14.
- **Float32 network with float64 likelihood** (effort about 1 h; inference about 1.5-2x on the matmuls).
  - SGEMM has about 2x the SIMD width of DGEMM. The emulator was trained in float32-scale precision (RMSE 0.0168 ≫ float32 ε ≈ 1e-7), so evaluating the network in float32 changes predictions by about 1e-6 relative, which is negligible.
  - Cast the output to float64 before the residual-sum, barrier and prior terms, so the Hamiltonian and its energy error are accumulated in float64. HMC acceptance depends on energy differences, so a float32 sum over about 100 observations could add noise of about 1e-5 (tolerable, but there is no reason to accept it).
  - **Check:** gradient agreement between float32 and float64 paths to about 1e-5 relative at 20 random q, and identical acceptance rates in a short pilot.
- **Freeze parameters:** `em.requires_grad_(False)` once after loading.
  - `autograd.grad(lp, q)` should already skip weight gradients, so the expected gain is small. It is a one-line safety measure.
  - Also `torch.set_num_threads(1)` is already set; keep it when running many processes.
- **`torch.compile`:** uncertain value.
  - On Windows the inductor CPU backend generates C++ and needs a compiler (MSVC Build Tools). This requirement is not verified here; see Gaps.
  - Gains for a 4-layer MLP on CPU are unmeasured anywhere I could find and could be negative (KernelBench).
  - Try only after the float32 and batching changes, and keep the eager path as the reference.
  - `torch.jit.script/trace` mostly reduces Python dispatch, which is not the bottleneck at width 512 (inference).
- **Hand-written NumPy forward/backward:** this removes autograd but is home-made code (against the brief's preference) and gives at most about 1.5x here (inference). Not recommended.
- **Expected combined gain:** about 2-4x per chain-gradient (batch 4 chains, float32, frozen weights) — inference, to be measured. Larger gains need the JAX port (bayesian_computation.md) or a smaller emulator.
- **A smaller emulator** (width 256) halves to quarters the arithmetic but raised RMSE before (v1 vs v2 amendment). Not recommended unless its RMSE plus variance inflation is acceptable.

### Gaps
- No CPU benchmark of `torch.compile` on a small MLP with batch about 10 was found.
- The PyTorch 2.15 Windows inductor/MSVC requirements were not opened.
- Searches used: "torch.compile CPU small MLP inference overhead speedup reduce-overhead".
- NG and NB values were not read, so the FLOP estimate is approximate.
- Whether the 6.7 ms smoke-test figure was measured with v1 (width 256) or v2 (width 512) is not recorded in the files read.

---

## Q5. Calibration: Bayesian optimisation or multistart vs `least_squares` for 4 parameters; and the overall ranking

### Takeaway
For 4 parameters, with an objective costing about 70 ms and (once Q1 is done) exact Jacobians, **parallel multistart trust-region least squares** is the evidence-backed choice. Raue et al. found multistart local optimisation with sensitivities beat 12 stochastic/global methods "by orders of magnitude in accuracy and speed".
- **Starts:** raise from 4 (all near θ_pub) to about 20-50 Latin-hypercube starts over the ±3 box, run in 14 processes, and report the fraction reaching the best cost.
- **Bayesian optimisation** is designed for expensive black boxes without gradients; it is not worth it here (inference).

### Cited Findings
- **Raue et al. 2013** [FULL] — [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0074335)
  - Multistart deterministic trust-region optimisation (LSQNONLIN) with sensitivity equations and Latin-hypercube starts "outperforms the other methods by orders of magnitude in accuracy and speed".
  - 12 stochastic methods (100 runs each) never reproducibly found the global optimum. A scatter-search hybrid matched it on the smaller model at much higher cost.
  - Fraction of starts converging to the global optimum: about 30-40% (Epo model, 85 data points) and about 10% (JAK2/STAT5). They found 3 and 5 local optima respectively.
  - 100 starts were enough; the authors recommend increasing starts until results are reproducible.
  - Parallel speed-ups: about 2x on 2 cores, 2-3x on 4, 2-6x on 8.
- **Fröhlich & Sorger 2022** [FULL] — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9312381/)
  - 10³ starts per problem.
  - Success means a final objective within τ = 2 of the best found; efficiency is reported as successes per gradient evaluation.
  - SciPy trf was competitive on some problems and failed on 5 of 13. A GN→BFGS hybrid improved efficiency by 1.51x on average (range 0.56-6.34x). "No single method was uniformly superior."
  - Fides code: github.com/fides-dev/fides (BSD-3).
- **SciPy `least_squares`:** `x_scale='jac'` is the default only for 'lm' (1 for trf). trf is "particularly suitable for … problems with bounds"; dogbox for "small problems with bounds" [DOC] — [SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html).

### Inferences
- **Why 4 starts is thin (inference):** if the global basin captured a fraction p of *random* starts, all 4 would miss with probability (1 − p)⁴, which is 0.24 at p = 0.3 and 0.66 at p = 0.1.
  - The current starts cluster near θ_pub (σ = 0.5), which helps if θ_pub is near the optimum and hides multimodality if not.
- **Cost of 50 starts:** each start is ≤ 200 iterations × (1 residual + 4 FD residuals) × about 70 ms, so at most about 70 s, typically about 10-20 s.
  - 50 starts ≈ 10-60 min serial, **about 1-5 min on 14 processes** (`concurrent.futures.ProcessPoolExecutor`, with an `if __name__ == "__main__":` guard because Windows uses spawn).
  - In LOBO folds, multiply by the number of folds.
- **Report, pre-registered:**
  - the fraction of starts within Δcost of the best (Fides-style threshold);
  - the spread of θ among near-best starts. This doubles as a cheap identifiability diagnostic that complements Study 3c-D.
- **Settings:** also set `x_scale` (e.g. `'jac'` with trf, which is allowed) and `diff_step` (Q1). Both are 1-line changes.
- **Bayesian optimisation:** not recommended.
  - BO trades many cheap evaluations for few expensive ones. Here one evaluation is about 70 ms and gradients are available, so 50 gradient-based multistarts cost minutes.
  - BO would add a dependency (scikit-optimize, BoTorch) and a GP fit per iteration for no expected gain in 4-D.
  - This is inference; no BO-vs-multistart source for ODE calibration was opened.
- **Overall ranking by (speed-up × reliability) / effort.** All speed figures are inferences for this laptop unless marked.
  - **"Alongside 3c?"** means the item can run at the same time as the Study 3c work.
  - For every row, a frozen earlier verdict stays as reported; any re-run is a new, labelled study or check.

| Rank | Change (one component) | Expected gain | Reliability / accuracy effect | Effort | Install | Alongside 3c? |
|---|---|---|---|---|---|---|
| 1 | Measure first: print `sol.nfev`/`njev`; time `em` forward and gradient | Turns inferences into numbers | n/a | 15 min | none | yes |
| 2 | `least_squares` `diff_step≈1e-4–1e-3` (or `'3-point'`) plus Jacobian step-plateau check | Speed none (3-point is 0.5x) | Removes probable FD noise; likely the largest *accuracy* fix | 30 min | none | yes |
| 3 | Parallel multistart (20-50 LHS starts, 14 processes) with fraction-at-best reported | Wall-clock about 10x vs 50 serial; adds a diagnostic | Higher: detects local optima (Raue) | 1-2 h | none | yes (core budget permitting) |
| 4 | Emulator variance: binned held-out v̂ plus recalibration (A) and exact-ODE check at 200 posterior draws (B) | 0 cost per gradient | Higher: emulator error enters and is checked where it matters | 2-4 h, under 5 min CPU | none | yes (B after any posterior run) |
| 5 | Relax `max_step` (and rtol once Q1 is done) against a Radau rtol 1e-10 reference | About 1.5-3x per solve (inference) | Risk controlled by a pre-registered ≤ 1e-4 log-error check | 1-2 h | none | yes |
| 6 | Batch 10 barrels into one banded LSODA solve (`lband=uband=8`) | About 3-5x per residual (inference) | Neutral if the equality test passes | half a day | none | yes |
| 7 | Numba `@njit` RHS | About 1.5-2x per solve (gist 1.9x) | Neutral (equality 1e-12) | 2-4 h | `pip install numba` into `.venv` (Windows and 3.12 supported) | yes |
| 8 | Emulator: batch chains, float32 network with float64 sums, frozen weights | About 2-4x per gradient (inference) | Neutral if gradient agreement is 1e-5 and the acceptance pilot matches | 1-2 h | none | **no**: changes the 3c sampler; declare as an amendment |
| 9 | Forward-sensitivity augmented ODE → `jac=` for `least_squares` | About 1.2-2.5x per iteration | Exact gradients (Raue: stable) | 0.5-1 day | none (SymPy optional) | yes |
| 10 | Deep ensemble (M = 5) for θ-dependent emulator variance | 1-5x *slower* sampling | Better UQ where held-out binning is too coarse | 1 day plus 4 parallel training runs | none | training yes; use in 3c no |
| 11 | sunode exact-ODE adjoint (could replace the emulator) | Possibly same order as the emulator per gradient, with **no emulator error** (unmeasured) | High upside; new stack | 1-3 days | Miniforge on D:, conda-forge env on D: | yes, as a separate reference study |
| 12 | JAX/diffrax exact ODE plus NumPyro | Potentially large (JIT) | Windows CPU "experimental" | 2-4 days | venv on D:, `pip install jax diffrax numpyro` | yes, separate |
| 13 | GP emulator or GP-on-residuals | Slower evaluation | Calibrated in-distribution variance | 1-2 days | `scikit-learn` (likely installed) or `gpytorch` | yes |
| 14 | `torch.compile` on the emulator | Unknown, possibly negative | Neutral | 1-3 h plus MSVC Build Tools | MSVC (not verified) | no |
| 15 | numbalsoda | About 10-20x per solve (gist, other problem) | Neutral | 1 day plus a build | No cp312 Windows wheel (last 2022); separate py3.10 venv on D: | not advised |
| 16 | torchdiffeq | Likely slower (no stiff solver) | n/a | 1-2 days | pip | not advised |
| 17 | Bayesian optimisation for calibration | None expected in 4-D with gradients | n/a | 1 day | skopt or BoTorch | not advised |

**Notes on the table.**
- **Setup for any install** (student permission given 8 Dec):
  1. Create the venv or env on D:, e.g. `& "C:\path\to\python3.12.exe" -m venv "D:\envs\speedups"`.
  2. Set `$env:PIP_CACHE_DIR="D:\pip-cache"` before `pip install` so downloads also stay on D:.
  3. Pin `torch` to the installed 2.15 build, so a new package cannot pull a different torch.
- **Rows 2-7 and 9:** together these are the "few hundred lines, hours not weeks" package.
- **Rows 5-7:** if all are realised, a residual evaluation could fall from about 70 ms to about 5-15 ms (inference).
- **Row 2 and row 4:** these reliability items are what a reviewer would notice. The pure speed items matter only if the CPU budget actually blocks a study.
- **Publication novelty:** no published use of any of these speed-ups on ethylene or ripening ODEs was found (searches listed in Q1 and Q3 gaps). That is a weak "not found", not a proof of absence.

### Gaps
- No source comparing Bayesian optimisation with multistart for small ODE calibration was opened; the BO recommendation is inference.
- Whether project folds and chains already saturate the 14 cores was not checked (`study3m.fold` sets 1 thread, which suggests process-level parallelism is already in use). If so, rows 3 and 8's wall-clock gains shrink.
- Not opened: Hass et al. 2019 benchmark collection and pyPESTO/AMICI install docs (Windows support unknown).
