# Track B: cheapest concrete implementation of each remaining research-grade gap (Hass direct-ML, Windows 11 CPU laptop)

AI-written research notes (Claude, 8 Dec 2026), sub-question 5 of `docs/hass_small_ml_addon_brief.md`. No project code was run and nothing was installed. Gap numbers are the ranks in `reports/Hass ML research grade review.md` ("Twenty gaps ranked"). Per `docs/hass_direct_ml_STATUS.md` these are already done: 1, 5, 6, 7, 9 (record part), 10 and 12. Rank 8 has a barrel-level interval attempt ("wide; comparisons not interpretable"), and rank 3 has a running identifiability diagnostic (3c-D). **Open:** 2, 3 (finish), 4, 8 (finish), 9 (human part), 11, 13-20.

**Verification levels used below:**
- **[opened]**: I read the page in this pass.
- **[snippet]**: search-result summary only; the page was not opened.
- **[memory]**: from prior knowledge and not verified. These are kept out of Cited Findings or flagged there.

Code facts are taken from the local files I read: `model/hass_direct_ml/study3b.py` lines 121-158 and `study3c.py` lines 24-92 and 263-280.

**Code facts that drive the plan:**
- **`S3B.Posterior.logp(q)`** takes a batch `q` of shape (C, D) and returns (C,) in float64.
- **Dimension:** D = 9 + 4S (mu 4, log tau 4, log sigma 1, then z or theta per barrel). With S = 9 or 10 training barrels, D is 45-49.
- **Likelihood:** Gaussian on log efflux on an integer-day grid, with a soft barrier at |theta - published| > 3.
- **Two parameterisations:** `study3c.Model` wraps the posterior as centred or non-centred. Its `grad1(qn)` already returns (logp, grad) for a single numpy vector.
- **Diagnostics:** home-made, via `S3B.diagnose`. The convergence rule is max R-hat < 1.01, min bulk ESS >= 400 and divergence fraction < 1%.
- **Pyro route:** pass 3 already gives the Pyro install commands (review lines 300-303), pinning `torch` to the installed version so pip does not swap the CPU build.

---

## Gap 2: replace the home-made NUTS with an established sampler (Pyro NUTS on the existing PyTorch log-density)

### Takeaway
The cheapest route is Pyro `NUTS(potential_fn=...)` wrapped around `study3c.Model.logp`. It needs about 60-100 lines and reuses the emulator unchanged. Run each chain as its own `python` process (`num_chains=1`) rather than with Pyro's multiprocessing, because multi-chain on Windows (spawn only) is "not extensively tested" and has an open hang report. Then pool the draws and diagnose them in ArviZ.

### Cited Findings
- **`NUTS` signature:** `NUTS(model=None, potential_fn=None, step_size=1, adapt_step_size=True, adapt_mass_matrix=True, full_mass=False, use_multinomial_sampling=True, transforms=None, max_plate_nesting=None, jit_compile=False, jit_options=None, ignore_jit_warnings=False, target_accept_prob=0.8, max_tree_depth=10, init_strategy=init_to_uniform)`.
  - `potential_fn` takes a dict of real-support parameters and returns the potential energy.
  - `full_mass=True` gives a dense mass matrix.
  - Step size uses dual averaging and the mass matrix uses Welford adaptation.
  - [opened] [Pyro MCMC docs](https://docs.pyro.ai/en/stable/mcmc.html)
- **`MCMC` signature:** `MCMC(kernel, num_samples, warmup_steps=None, initial_params=None, num_chains=1, hook_fn=None, mp_context=None, disable_progbar=False, disable_validation=True, transforms=None, save_params=None)`.
  - `initial_params` is a dict of unconstrained tensors whose leading dimension must equal `num_chains`. If it is omitted, values come from the prior.
  - [opened] [Pyro MCMC docs](https://docs.pyro.ai/en/stable/mcmc.html)
- **Windows multiprocessing:** only the "spawn" context exists on Windows, and multi-chain has "not been extensively tested on Windows". [opened] [Pyro MCMC docs](https://docs.pyro.ai/en/stable/mcmc.html)
- **Output methods:**
  - `get_samples(num_samples=None, group_by_chain=False)`: with `group_by_chain=True` the leading dimension is the chain.
  - `diagnostics()`: returns ESS, split Gelman-Rubin and divergent transitions.
  - `summary(prob=0.9)`: prints mean, sd, median, interval, n_eff and r_hat.
  - [opened] [Pyro MCMC docs](https://docs.pyro.ai/en/stable/mcmc.html)
- **`potential_fn` needs `initial_params`.** Without them Pyro raises "Must provide valid initial parameters". The fix is a dict keyed by site name, e.g. `{'X': torch.zeros(())}`, with `potential_fn=lambda inputs: net(inputs['X'])`. The thread (Aug 2021) does not confirm the batched-chain shape. [opened] [Pyro forum 3238](https://forum.pyro.ai/t/valueerror-must-provide-valid-initial-parameters-to-begin-sampling-when-using-potential-fn-in-hmc-nuts-kernel/3238)
- **Windows hang:** MCMC with `num_chains=2` hung on Windows in `_winapi.WaitForMultipleObjects`. The poster cites GitHub issue 2315 as open for more than two years. No workaround was posted (Nov 2022). [opened] [Pyro forum 4754](https://forum.pyro.ai/t/mcmc-with-num-chains-1-stuck-on-winapi-waitformultipleobjects/4754)
- **Other spawn failures:** a model defined in `__main__` was not found by spawned workers (AttributeError), and spawn raised a "bad value(s) in fds_to_keep" error. [snippet] Search summary of [forum 4652](https://forum.pyro.ai/t/attribute-error-when-setting-number-of-chains-greater-than-1-in-mcmc/4652) and [forum 2254](https://forum.pyro.ai/t/mcmc-spawn-multi-processing-bad-value-s-in-fds-to-keep/2254).
- **Pyro release:** the latest is pyro-ppl 1.9.2 (released 3 Oct 2026), after 1.9.1 (2 Jun 2024). It requires Python >= 3.8, but the trove classifiers list only 3.8-3.11. The PyPI page states no torch version constraint. [opened] [PyPI pyro-ppl](https://pypi.org/project/pyro-ppl/)

### Implementation (exact steps)
1. **Install** (student OK given 8 Dec; into `.venv_dl` on D:), as in pass 3:
   ```powershell
   & "D:\Connor's_Drive\Codex_Editing\.venv_dl\Scripts\python.exe" -c "import torch; print(torch.__version__)"
   & "D:\Connor's_Drive\Codex_Editing\.venv_dl\Scripts\python.exe" -m pip install "pyro-ppl==1.9.2" "torch==<printed version>"
   ```
   Then smoke-test `import pyro; print(pyro.__version__)`. If pip tries to change torch, stop: pinning torch prevents a CPU-to-other build swap. Record versions in `requirements_direct_ml.txt`.
2. **New module `study3c_pyro.py`.** It must be an importable module, not inline `__main__` code, because spawn pickles from modules.
   ```python
   import sys, numpy as np, torch, pyro
   from pyro.infer import MCMC, NUTS
   import study3c as S3C, study3b as S3B
   torch.set_default_dtype(torch.float64); torch.set_num_threads(3)

   def potential(params, model):            # Pyro wants potential energy = -log density
       return -model.logp(params["q"][None])[0]

   def run_chain(fold, param, chain, warm=1500, samp=2000, delta=0.8):
       em = S3B.load_emulator(); obs = ...    # same obs as study3c.fold / synthetic
       model = S3C.Model(em, obs, param)
       rng = np.random.default_rng([S3C.SEED, fold, chain])
       q0 = torch.as_tensor(model.init(rng))
       pyro.set_rng_seed(S3C.SEED + 1000 * fold + chain)
       kern = NUTS(potential_fn=lambda p: potential(p, model), full_mass=True,
                   max_tree_depth=10, target_accept_prob=delta)
       mcmc = MCMC(kern, num_samples=samp, warmup_steps=warm,
                   initial_params={"q": q0}, num_chains=1, disable_progbar=True)
       mcmc.run()
       q = mcmc.get_samples()["q"].numpy()                    # (samp, D)
       d = mcmc.diagnostics()                                 # divergences, acceptance rate
       np.savez(f"results_study3c_pyro/f{fold}_{param}_c{chain}.npz", q=q,
                common=model.common(q), diag=str(d))
   if __name__ == "__main__":
       run_chain(int(sys.argv[1]), sys.argv[2], int(sys.argv[3]))
   ```
3. **Launch four chains as four OS processes** from PowerShell (`Start-Process`) or a small `subprocess.Popen` driver. Each gets `torch.set_num_threads(3)`. This avoids Pyro's Windows multiprocessing completely and gives independent seeds and initial values.
   - STATUS warns the machine has about 1 GB free RAM. Each torch process plus the 512x4 emulator likely needs a few hundred MB [inference], so run 2 at a time if memory is tight.
4. **Pool and diagnose:** stack `common` into (chains, draws, K) and run ArviZ R-hat, ESS and E-BFMI (Gap 13a). Keep the 3c convergence rule verbatim (R-hat < 1.01, bulk ESS >= 400, divergences < 1%).
5. **Order (from the 3c smoke test):** centred first (C2/C4). The non-centred form hit depth 10. Validate on synthetic data generated from the **exact ODE** (Gap 4) before any real barrel. This is a new protocol amendment, hashed before running, and the 3b/3c verdicts stand.

### Effort, runtime, risks, people/data
- **Effort:** half a day of code plus a hashed amendment. **New data:** none. **Person:** student OK for install (given) and for the hash/commit.
- **Runtime** [inference, not measured; no Pyro timing source found]:
  - Per leapfrog, the emulator forward and backward should cost about what the home-made sampler pays (6.7 ms per batched gradient), and less for a single chain. Pyro adds Python tree-building overhead on top.
  - At depth 6-7 (64-128 leapfrogs) and 3,500 iterations, a chain takes roughly 3,500 x 100 x 3-7 ms, about 20-40 min.
  - At depth 10 (1,023 leapfrogs) a chain takes about 3-7 h.
  - 20 synthetic validation sets x 4 chains, run 2 at a time, is about 1-2 days at depth 6-7.
- **Risks:**
  - Python 3.12 is not in Pyro's classifiers (untested, not forbidden).
  - The `jit_compile` path relies on TorchScript tracing, which PyTorch 2.x is de-emphasising [memory]. Leave it False.
  - The barrier term makes the posterior stiff near |theta - pub| = 3, which can cause divergences. These are the posterior's problem, not the sampler's, so report them.
  - NUTS draws do not include max-tree-depth hits unless captured via `hook_fn` (see Gaps).

### Inferences
- Running chains as separate processes is both the Windows-safe route and the more independent one. The pooled draws can then be checked by a library (ArviZ) the sampler did not write, which is what pass 3 asked for.
- A dense mass matrix (`full_mass=True`, D <= 49) is cheap at this size and targets the mu-tau correlation that likely stalls the non-centred form.

### Gaps
- No source opened gives Pyro's per-leapfrog overhead or a timing on PyTorch 2.x CPU, so the runtime above is an estimate. Time a 50-iteration smoke run first.
- Whether Pyro 1.9.2 officially supports PyTorch 2.15 is not stated on PyPI. Its `setup.py` torch floor was not opened.
- How to get per-draw tree depth and Hamiltonian energy from Pyro (needed for E-BFMI) is not confirmed. The likely route is `hook_fn(kernel, samples, stage, i)` reading kernel internals [memory, unverified].
- NumPyro's `extra_fields=("energy","diverging","num_steps")` would give these directly [memory, unverified]. It needs JAX, and a JAX CPU wheel on native Windows was not checked in this pass. It would also need the emulator re-implemented in JAX, so it is not the cheapest route.
- CmdStanPy with the exact ODE (Stan's `ode_bdf`) would remove emulator error entirely. Its Windows toolchain install (RTools/MinGW via `cmdstanpy.install_cmdstan`) was not checked in this pass.

---

## Gap 3: identifiability check before Study 3c (finish 3c-D)

### Takeaway
3c-D is already running. The cheapest completion is profile likelihoods plus a multistart MAP on the exact-ODE least-squares objective with SciPy, about 1 h CPU (pass-3 estimate). No new library is needed.

### Cited Findings
- None were opened in this pass. Pass 3 gives "under 1 h CPU" and "no new data". Source: the local review table, rank 3.

### Inferences
- **Implementation outline:**
  1. For each of the 4 theta components, fix a grid of 15 values over +/-3 around the MAP.
  2. Re-optimise the other 3 with `scipy.optimize.least_squares(method="trf")` from 5 starts each.
  3. Plot the profile of the negative log-likelihood. A flat profile (Δ < 1.92 over the grid, the 95% chi-square(1)/2 cut) marks practical non-identifiability.
  4. Multistart MAP: 32 Latin-hypercube starts; report the distinct optima.
  5. Do this per barrel and pooled. Pass 3 flagged a scale symmetry (`Vmax` vs `kclim`), so also profile along that ridge.
- If any parameter is flat, fix it or give it an informative prior before Study 3c. That is a design decision for the protocol, not a sampler fix.

### Gaps
- No profile-likelihood software source was opened. The method is standard; cite Raue et al. 2009 only after opening it.

---

## Gap 4: emulator error in the likelihood; validation data from the exact ODE

### Takeaway
This is about a 5-line change in `logp`: replace sigma^2 with sigma^2 + s_em^2, using s_em = 0.0168 (emulator v2 test RMSE on the log scale) or, better, a per-day s_em profile from the 5,000-run test split, with a floor. Validation data sets must be simulated by the exact ODE (`design_sim.py` / Study 3m simulator), not the emulator.

### Cited Findings
- **Emulator RMSE:** 0.0168. Source: local brief (`docs/hass_small_ml_addon_brief.md`, "Emulator error").
- **Current likelihood:** `ll = -0.5*sum(mask*(y-p)^2)/sig^2 - n*lsig` (local `study3b.py` line 146).

### Inferences
- **Code:**
  ```python
  v = sig[:, None, None]**2 + s_em2[None, None, :]
  ll = -0.5*(mask*((y-p)**2/v + torch.log(v))).sum((1, 2))
  ```
  Here `s_em2` has shape (NG,), estimated from the held-out bank rows as the per-day mean of (emulator - ODE)^2. Fix it before hashing; never tune it on real barrels.
- **Exact-ODE validation sets:**
  1. Draw truths from the prior and hierarchy (as `study3c.synthetic`).
  2. Simulate with the ODE solver, add N(0, sigma^2) noise and keep the real designs.
  3. Then the "sampler recovers truth" test also covers emulator bias.
- **Cost:** about 7 ms per ODE solve, so 20 sets x 10 barrels is under 1 s. Effort 1-2 h. No person or new data needed.

### Gaps
- Whether emulator error is correlated across days is unknown without the bank residuals. If it is correlated, a diagonal inflation under-covers; check the residual autocorrelation first.

---

## Gap 13 (and 17): ArviZ cross-checks of home-made R-hat, ESS, E-BFMI and PSIS; Bayesian reporting tables

### Takeaway
ArviZ 1.x (announced April 2026) split into arviz-base, arviz-stats and arviz-plots, and replaced `InferenceData` with `xarray.DataTree`. The lowest-friction cross-check feeds the saved numpy draws straight into the array-level API `arviz_stats.base.array_stats` (`rhat`, `ess`, `psislw`, `mcse`), which needs only NumPy and SciPy. `bfmi` and `summary` are top-level functions. Pin the exact version, because `from_dict` conventions changed across the migration.

### Cited Findings
- **ArviZ 1.0 split:** three libraries (arviz-base for data and converters, arviz-stats for statistics and diagnostics, arviz-plots for plotting). Everything remains reachable through the `arviz` namespace. Announced 14 Apr 2026 as "recently released". [opened] [Stan Discourse announcement](https://discourse.mc-stan.org/t/arviz-1-0/41046)
- **Migration changes:** [opened] [ArviZ migration guide](https://python.arviz.org/en/latest/user_guide/migration_guide.html)
  - `arviz.InferenceData` no longer exists; ArviZ uses `xarray.DataTree`.
  - `az.from_dict({"posterior": {"mu": data}})` now accepts 1-D data without adding a chain axis; sample dims are set by `az.rcParams["data.sample_dims"]` (default `["chain","draw"]`).
  - `ess` and `rhat`/`mcse` take `sample_dims`.
  - WAIC is removed, and PSIS-LOO-CV is central (`loo_expectations`, `loo_metrics`, ...).
  - The default `stats.ci_prob` changed from 0.94 to 0.89, and the default interval kind is now ETI.
  - arviz-stats can run with only NumPy and SciPy.
  - `arviz_legacy` exists.
- **arviz-stats API:** [opened] [arviz-stats API index](https://python.arviz.org/projects/stats/en/latest/api/index.html)
  - Top-level: `rhat(data[, sample_dims, group, ...])` (rank-normalised split R-hat), `rhat_nested`, `ess(data[, sample_dims, group, ...])`, `bfmi(data[, sample_dims, group, ...])`, `loo(...)`, `summary(...)`.
  - Array level in `arviz_stats.base.array_stats`: `ess`, `rhat`, `rhat_nested`, `mcse`, `pareto_min_ss`, `loo`, `psislw` (PSIS log weights).
  - The page truncates signatures and does not show the method options ('rank', 'bulk', 'tail').
- **Axis arguments:** the JOSS paper shows array-level calls such as `array_stats.ess(samples, chain_axis=0, draw_axis=1)`. [snippet] [JOSS paper PDF](https://www.theoj.org/joss-papers/joss.09889/10.21105.joss.09889.pdf)
- **Third-party report:** `az.psislw` was removed from the top level in 1.x, and `from_dict` "flipped its calling convention across that migration AND the wrong form fails silently". [snippet] [mmm_framework arviz_compat source](https://mmm-framework.readthedocs.io/en/latest/_modules/mmm_framework/utils/arviz_compat.html). Treat this as an unverified secondhand warning.
- **Versions:** arviz 0.22.0 (the last 0.x seen) and arviz-stats 1.0.0/1.1.0 appear in package listings. [snippet] [CERN simple-repository arviz](https://simple-repository.app.cern.ch/project/arviz); [PyPI arviz-stats 1.1.0](https://pypi.org/project/arviz-stats/1.1.0/). The PyPI arviz page failed to render [opened, failed].

### Implementation (exact steps)
1. **Install** into `.venv_dl`: `python -m pip install "arviz==<exact 1.x>"`, or just `arviz-stats` for the array-only path. Record the version.
2. **Script `crosscheck_arviz.py`** (post hoc, labelled as such):
   ```python
   import numpy as np
   from arviz_stats.base import array_stats as A
   X = np.load("results_study3b/<draws>.npz")["common"]     # adapt: (T, C, K) as in study3c.run_diag
   X = np.moveaxis(X, 0, 1)                                 # -> (C, T, K)
   for k in range(X.shape[2]):
       rh = A.rhat(X[:, :, k], chain_axis=0, draw_axis=1)  # check the default method is rank-normalised split R-hat
       eb = A.ess(X[:, :, k], chain_axis=0, draw_axis=1, method="bulk")
       et = A.ess(X[:, :, k], chain_axis=0, draw_axis=1, method="tail")
       # compare with S3B.diagnose(X[:, :, k].T)
   ```
   Confirm the argument names with `help(A.rhat)` after install. Only `chain_axis`/`draw_axis` are seen, and only in a search snippet.
3. **Agreement rule** (hash it first): |ΔR-hat| <= 0.002 and the bulk-ESS ratio is within [0.9, 1.1] on every parameter of the 3b runs. If they disagree, report the ArviZ value as primary and keep the old value in the deviations file.
4. **PSIS (2c reference recheck):**
   - Recompute the log importance ratios that `study2c_recheck.py` used.
   - Call `A.psislw(log_ratios)` and compare k-hat with the home-made k-hat (-0.19 on 2 wk 0 C).
   - The rule of thumb k-hat < 0.7 should be cited from the PSIS paper only after opening it.
5. **E-BFMI** needs Hamiltonian energy per draw. The home-made 3c sampler computes H. Save it, then call `bfmi` on an `az.from_dict({"sample_stats": {"energy": E}})` tree, or compute E-BFMI by hand and cross-check.
6. **Rank 17 tables:** `arviz_stats.summary` gives per-parameter mean, sd, ETI, R-hat, ESS bulk/tail and MCSE as a DataFrame; export it to CSV. Add a prior-predictive figure by running the ODE on 200 prior draws (minutes).

### Effort, runtime, risks, people/data
- **Effort:** 2-3 h. **Runtime:** seconds. No person or new data needed.
- **Risks:**
  - API churn between 0.x and 1.x; pin one version.
  - The default rank method has to be confirmed in the installed docstring.
  - DataTree needs a recent xarray, so the array-level route avoids that dependency.

### Inferences
- The array-level path avoids both the DataTree container and the `from_dict` pitfall, which makes it the cheapest robust cross-check.

### Gaps
- Exact array-level signatures and method keywords in arviz-stats 1.x (`method="rank"` vs a default) were not visible on the opened pages.
- Whether `bfmi` exists at array level is not confirmed; it is only listed at top level.

---

## Gap 13 (sbi part): SBC, TARP and expected-coverage re-diagnosis of the frozen 2b/2c networks

### Takeaway
`sbi.diagnostics.run_sbc`, `check_sbc`, `run_tarp`, `check_tarp` and `sbc_rank_plot` exist with known signatures. They are typed to take an sbi `NeuralPosterior` and draw samples through an internal helper (`get_posterior_samples_on_batch`) whose source I could not open.

The cheapest honest cross-check works in two parts:
- **(A)** Try a thin duck-typed wrapper around the frozen mixture network.
- **(B)** If that fails, draw posterior samples with the project's own frozen network. Then pass only the *checks* to sbi: `check_sbc` on ranks plus DAP samples, and the TARP statistic. Label B as a partial cross-check, because the library does not draw the samples.

### Cited Findings
- **`run_sbc` signature:** `run_sbc(thetas, xs, posterior: NeuralPosterior, num_posterior_samples=1000, reduce_fns="marginals", num_workers=1, show_progress_bar=True, use_batched_sampling=True) -> (ranks, dap_samples)`.
  - Samples come via `get_posterior_samples_on_batch` (imported from `sbi.utils.diagnostics_utils`).
  - There is no runtime type check, only an annotation.
  - A `VIPosterior` gets special handling.
  - [opened] [sbi sbc.py source](https://sbi.readthedocs.io/en/latest/_modules/sbi/diagnostics/sbc.html)
- **`check_sbc` signature:** `check_sbc(ranks, prior_samples, dap_samples, num_posterior_samples=1000, num_c2st_repetitions=1)`. It returns `ks_pvals` (per dimension, with uniform jitter, so fix the torch seed), `c2st_ranks` and `c2st_dap` (values near 0.5 are good). [opened] [sbi sbc.py source](https://sbi.readthedocs.io/en/latest/_modules/sbi/diagnostics/sbc.html)
- **Expected coverage:** `reduce_fns` can be a callable such as `posterior.log_prob` (or `posterior.potential`) to give sample-based expected coverage (Deistler et al.). `get_nltp` calls `log_prob` for `DirectPosterior`/`VectorFieldPosterior`, otherwise `potential`. [opened] [sbi sbc.py source](https://sbi.readthedocs.io/en/latest/_modules/sbi/diagnostics/sbc.html)
- **Expected-coverage how-to:**
  - Uses `run_sbc(..., reduce_fns=lambda theta, x: -posterior.potential(theta, x), num_posterior_samples=1000)`, then `sbc_rank_plot(ranks, num_posterior_samples, plot_type="cdf")`.
  - Suggests about 200 SBC runs ("~100s").
  - Says nothing about wrapping a user-defined posterior.
  - [opened] [sbi expected coverage how-to](https://sbi.readthedocs.io/en/latest/how_to_guide/15_expected_coverage.html)
- **`run_tarp` signature:** `run_tarp(thetas, xs, posterior, references=None, num_posterior_samples=1000, num_workers=1, show_progress_bar=True, distance=l2, num_bins=None, z_score_theta=True, use_batched_sampling=True) -> (ecp, alpha)`.
  - With `references=None`, references are drawn uniformly in the min-max box of thetas and samples.
  - A private `_run_tarp` helper exists (its `z_score_theta` defaults to False).
  - [opened] [sbi tarp.py source](https://sbi.readthedocs.io/en/latest/_modules/sbi/diagnostics/tarp.html)
- **`check_tarp`:** `check_tarp(ecp, alpha, num_tarp_samples=None) -> (atc, ks_pval)`.
  - ATC is the signed area for alpha > 0.5: positive means overdispersed, negative means underdispersed.
  - `ks_pval` is NaN unless `num_tarp_samples` is given (with a FutureWarning).
  - [opened] [sbi tarp.py source](https://sbi.readthedocs.io/en/latest/_modules/sbi/diagnostics/tarp.html)
- **TARP how-to:** the tutorial says ATC should be near 0 and the KS p-value > 0.05. [snippet] [sbi TARP how-to](https://sbi.readthedocs.io/en/latest/how_to_guide/17_tarp.html)
- **Diagnostics source page:** the `sbi.utils.diagnostics_utils` source page returned 404, so the sampling interface is unconfirmed. [opened, failed] `https://sbi.readthedocs.io/en/latest/_modules/sbi/utils/diagnostics_utils.html`

### Implementation (exact steps)
1. **Install** into `.venv_dl`: `python -m pip install sbi "torch==<installed>"`. Pin and record the version.
2. **Held-out pairs:** take `(theta_i, x_i)`, i = 1..N (N = 200-1,000), from bank rows **never used in training or SBC** (2b bank; 2c `simbank_2c.npz` test split). These are prior-predictive simulations used only for calibration checks, which the rigor rules allow. They are not refits on generated data as if they were measurements.
3. **Route A wrapper** (try for 30 minutes, then fall back):
   ```python
   class FrozenMDN:
       def __init__(self, net): self.net = net.eval()
       def sample_batched(self, sample_shape, x, show_progress_bars=False, **kw):
           return self.net.sample(x, n=sample_shape[0])      # must return (n, batch, dim) [memory: sbi convention]
       def sample(self, sample_shape, x=None, **kw): ...
       def log_prob(self, theta, x=None, **kw): return self.net.log_prob(theta, x)
       def potential(self, theta, x=None, **kw): return self.log_prob(theta, x)
   ranks, dap = run_sbc(thetas, xs, FrozenMDN(net), num_posterior_samples=1000)
   out = check_sbc(ranks, thetas, dap, num_posterior_samples=1000)
   ecp, alpha = run_tarp(thetas, xs, FrozenMDN(net), num_posterior_samples=1000)
   atc, ks = check_tarp(ecp, alpha, num_tarp_samples=len(thetas))
   ```
   Pass `use_batched_sampling=False` if the batched path rejects the object. Inside a 2c `NeuralPosterior` the conditioning would be (data + design features), so the wrapper must build the same x encoding as `study2c_train.py`.
4. **Route B** (fallback): compute ranks with the project's own samples, `ranks[i,k] = (samples_i[:,k] < theta_i[k]).sum()`. Then call `check_sbc(ranks, thetas, dap)` and `sbc_rank_plot`, and call the private `_run_tarp` on precomputed samples only if its signature (inspected after install) accepts samples.
5. **Coverage and contraction:** run `run_sbc` with `reduce_fns=lambda th, x: -wrapper.potential(th, x)`, as in the how-to.
6. **Compare** the library verdicts (KS p, C2ST around 0.5, ATC) with the home-made SBC "criterion A" of 2c. Report post hoc. Earlier verdicts stay as reported.

### Effort, runtime, risks, people/data
- **Effort:** 3-5 h. **Runtime:** minutes (1,000 x 1,000 mixture samples). No person or new data needed.
- **Risks:**
  - The wrapper may fail `isinstance` checks inside the unseen helper.
  - KS p-values vary with jitter (fix the seed).
  - Design-conditioned x must match the training encoding exactly.
  - Install may pull extra dependencies (e.g. `nflows`/`zuko`) [memory].

### Inferences
- Route B still cross-checks the uniformity statistics, C2ST and TARP against a maintained library, which pass 3 named as the weak point (rank 13, "Weakens", not "Blocks").

### Gaps
- The `get_posterior_samples_on_batch` internals were not seen (404), so the exact method names and shapes the wrapper must provide are unverified.
- No source shows sbi being used with an externally trained estimator.

---

## Gap 8 (finish): barrel-level intervals

### Takeaway
A barrel-level attempt exists and was wide. Finishing costs minutes:
1. Rename "conformal" to "LOBO-recalibrated" wherever no finite-sample guarantee holds.
2. State that with n = 10 barrels split-conformal coverage is in steps of 1/11. The Beta(9, 1)-type spread of realised coverage makes any single 90% band uninformative.
3. Report the jackknife+ band as is.

### Cited Findings
- From the local pass-3 table: "Rename; barrel-level jackknife+; Beta(9, 1) band", costing minutes to hours. No external source was opened in this pass.

### Inferences
- No more computation is worth doing here. This is a wording and reporting fix.

### Gaps
- The Barber et al. 2021 jackknife+ paper and the conformal coverage-distribution (Beta) result were not opened in this pass. Open them before citing.

---

## Gap 16: leave-one-temperature-out (LOTO) split for 10 barrels at 3 temperatures

### Takeaway
LOTO is three folds: train on two temperatures and forecast every barrel at the third. It is cheap (3 fits instead of 10) and is the only in-study test of the Arrhenius extrapolation. With roughly 3-4 barrels per fold it can only flag gross failures. Report it as a descriptive stress test, not a comparison with power.

### Cited Findings
- **Barrels:** the 10 are GWA18-T01..T06 and T08..T11. Each has its storage temperature from `hb.storage_temp_C`. Source: local `model/hass_direct_ml/barrels.py` lines 25-43.
- **Pass-3 prescription:** "Leave-one-temperature-out; stratify T10/T11", medium cost, no new data. Source: local review table, rank 16.

### Inferences
- **Implementation:**
  1. Reuse the 3m/3i fold function, but replace the LOBO index with `held = [b for b in bars if b.T_C == T_out]`.
  2. Fit shared Arrhenius parameters (`kdiff_ref`, `kclim_ref`, `Vmax`, Ea terms as in 3m) on the other two temperatures.
  3. Forecast the held barrels from inlet gas and day 0 only (leak-free, as 3i).
  4. Score IS90/WIS, paired by reading, against the temperature-matched climatology (Gap 14) and the GP. A GP with temperature as an input is the hardest baseline, because it also has to extrapolate.
- **Ordering:** forecasting 20 °C from 5 and 10 °C is extrapolation; forecasting 10 °C from 5 and 20 °C is interpolation. Pre-specify that only the two end folds count as extrapolation.
- **Effort and runtime:** effort about 2-3 h. Runtime is minutes for least squares (3 folds x a few hundred 7 ms solves x multistart), or hours if done with the Gap 2 sampler. No new data needed.
- **Risks:** with one temperature held out, Ea is identified from two temperatures only, which is weak. Report Ea per fold so collapse is visible.
- **Higher-temperature check:** the same split on Eaks 1978 (hold out 35-40 °C) is the published-data way to check the P1b high-T suppression finding.

### Gaps
- The per-temperature barrel counts were not read in this pass (they are in the data file). The fold sizes must be checked before hashing.
- No literature on LOTO for ripening models was searched in this pass.

---

## Gap 18a: left-censoring of near-zero readings (Tobit term)

### Takeaway
For readings at or below a detection or reading limit L, replace the Gaussian density term with log Φ((L - μ)/σ). This is Stan's standard censored-data likelihood. It is about 5 lines in the PyTorch `logp` or the least-squares objective.

### Cited Findings
- **Left-censored likelihood:** each censored observation contributes Pr[y < L] = Φ((L - μ)/σ), which is `normal_lcdf(L | mu, sigma)` in Stan. Censored values are integrated out, not imputed. If L is known it is data. If unknown, it becomes a parameter constrained below min(y_obs). [opened] [Stan User's Guide, truncated or censored data](https://mc-stan.org/docs/stan-users-guide/truncation-censoring.html)

### Inferences
- **Code** (log-scale model, as in `logp`):
  ```python
  z = (logL - p) / v.sqrt()
  ll = (mask_obs*(-0.5*(y-p)**2/v - 0.5*torch.log(v))).sum() + (mask_cens*torch.special.log_ndtr(z)).sum()
  ```
  `torch.special.log_ndtr` is the numerically stable log Φ [memory; confirm exists in the installed torch]. For SciPy fits, use `scipy.stats.norm.logcdf`.
- **Choosing L, in priority order:**
  1. the instrument detection limit stated in the source paper;
  2. half the smallest reported non-zero value;
  3. for digitised points, the digitisation resolution (axis units per pixel).
  Pre-register L and a sensitivity run at 0.5L and 2L.
- **Which readings:** day-0 and late values in Eaks 1978/1983 and the tomato series that sit at or near zero, plus any barrel reading that is 0 or below L. Zero readings cannot enter a log-scale Gaussian at all, so censoring is also the honest alternative to dropping them or adding an epsilon.
- **Effort and runtime:** 1-2 h, seconds to run. No new data needed. A person is needed only to confirm L from the papers.

### Gaps
- The detection limits of the original ethylene GC measurements (Eaks, Gwanpua barrels) were not looked up in this pass.

---

## Gap 18b: digitisation-error propagation (two digitisations) and the blind student subset

### Takeaway
With two independent digitisations A and B of each point:
- the per-digitisation variance is s_d² = E[(A - B)²]/2;
- pool it by series, since a single pair has 1 df and is noisy;
- add it to the likelihood variance: σ² + s_d², or in log space σ² + s_d²/y²;
- and also run the A-only and B-only refits pass 3 asked for.

The blind student subset needs a person.

### Cited Findings
- **Pass-3 prescription:** "Student blind subset; A-only/B-only refits; left-censoring", costing hours of student time. Source: local review table, rank 18.
- No external measurement-error source was opened in this pass.

### Inferences
- **Implementation:**
  1. Load both digitisations and match points by series and nominal day.
  2. Compute d = A - B in y and t.
  3. Set s_y² = mean(d_y²)/2 per series (robust: (1.4826·MAD(d_y))²/2).
  4. Propagate the time error through the curve slope: var_y += (dŷ/dt)²·s_t², with dŷ/dt from the fitted model or finite differences. This matters on the steep climacteric rise.
  5. Use v = σ² + s_y² + slope²·s_t² in the same `logp` change as Gap 4. Emulator and digitisation variances add.
  6. Refit three ways (A only, B only, mean of A and B with inflated v) and report parameter shifts against the posterior sd.
- **Blind student subset:**
  - The student digitises about 20% of points (stratified across series), without seeing the AI values, using WebPlotDigitizer or a similar tool.
  - Compute Bland-Altman bias and limits of agreement against A and B.
  - This is about 2-3 h of student time. It is the only human check of the AI digitisation.
- **Effort:** 2 h code plus student time. No new data needed.

### Gaps
- Whether both A and B digitisations exist for every series (Eaks 1978, Eaks 1983, tomato) was not checked in this pass.
- No source on WebPlotDigitizer accuracy was opened.

---

## Gap 14 and 15: climatology baselines and 11-level WIS (brief)

### Takeaway
Both are low-cost scoring additions, with no person or new data.
- **Climatology (rank 14):** the temperature-matched mean log-efflux curve by day from the training barrels in each fold, plus a pooled mean curve. These are minutes of numpy. Move the published-parameter F6 forecaster to a "reference" row.
- **11-level WIS (rank 15):** compute the interval score at α in {0.02, 0.05, 0.1, ..., 0.9} plus the median absolute error, and weight as in the standard WIS. Add per-barrel PIT and coverage.

### Cited Findings
- From the local pass-3 table (ranks 14 and 15). No external source was opened in this pass.

### Gaps
- The Bracher et al. 2021 WIS definition was not opened in this pass. Open it before citing the weights.

---

## Gap 19: OSF or Zenodo registration of future protocols, for a minor

### Takeaway
OSF's privacy policy (updated 15 Nov 2026) says only people aged 18 or older may use OSF. A high-school student should therefore not open an OSF account. Zenodo's terms (v1.3) contain no age clause.

The realistic route is either:
- an **adult account holder** (parent or guardian, teacher, or a university mentor) who registers the frozen protocol and credits the student; or
- a **Zenodo deposit** made through a parent's or mentor's account.

The existing GitHub hash timestamps stay as supporting evidence. Any of this is outward-facing and needs the student's explicit OK (the "draft, never post" rule).

### Cited Findings
- **OSF age rule:** "Only persons who are 18 years of age or older may use our Websites and Services". "If you are under the age of 18, you don't have the legal right to access our Websites and Services". COS does not intentionally collect data from children under 16. Last updated 15 Nov 2026. [opened] [OSF privacy policy](https://osf.io/privacy-policy/)
- **No consent exception:** a search found no OSF parental-consent exception. [snippet] Search summary; [OSF terms of use](https://osf.io/terms-of-use/) itself was not opened.
- **Zenodo terms (v1.3):**
  - They say nothing on minimum age.
  - Content "may be uploaded free of charge by those without ready access to an organised data centre".
  - Uploaders must ensure the content suits open dissemination and complies with laws.
  - CERN may delete or block content.
  - No user-withdrawal process is described.
  - [opened] [Zenodo terms](https://about.zenodo.org/terms/)

### Implementation (cheapest)
1. **Freeze:** commit the protocol JSON plus its SHA-256 (already done per study) and tag the commit.
2. **Pick the outward route** (student and parent decide):
   - **(a) OSF:** a parent or mentor creates an OSF project and registration (template "OSF Preregistration" or "Open-Ended Registration") and uploads the hashed protocol. Registrations get a timestamp and are hard to withdraw [memory].
   - **(b) Zenodo:** a parent or mentor uploads the protocol PDF/JSON as a record (embargo or restricted options [memory]) and gets a DOI. Using a Zenodo-GitHub release integration [memory] on the private repo would require the repo to be public or linked; check first.
3. **Quote the DOI or registration URL** in each future protocol before scoring.
4. Effort is 1 h of adult time. There is no compute. It needs a person (an adult account holder) and the student's OK.

### Gaps
- Whether Zenodo login providers (GitHub/ORCID) impose their own age minimums was not checked.
- Whether OSF allows an unregistered contributor (the minor) to be named on a registration was not verified.
- AsPredicted was not checked.

---

## Gap 9 (human part): routes for a high-school student to get a human methods review

### Takeaway
The cheapest realistic routes, in order:
1. **The paper's authors.** Send the already-drafted expert-review email (commit `5a9c6d5`) to the Gwanpua/East group, after the student's OK.
2. **A teacher or science-fair mentor** reruns `REPRODUCE.md` on a different machine. This covers the "human code rerun".
3. **A local university statistics or postharvest lab** via a short cold email with a 1-page summary and one specific question.
4. **Public methods forums** (Pyro forum, Stan Discourse) for the sampler-specific question. This is public posting and needs the student's OK.
5. **A preprint.**
   - arXiv needs a personal endorsement for a first-time submitter in an endorsement domain (q-bio is named).
   - No age rule is stated, but an endorser must be found individually, and mass-emailing is discouraged.
   - bioRxiv's policy page could not be opened.

### Cited Findings
- **arXiv endorsement rules:**
  - First-time submitters need endorsement for their first paper or a new category.
  - Institutional-email auto-endorsement applies only in some cases.
  - Personal endorsement: start a submission, receive an endorsement-request email with a link, and find endorsers via "Which authors of this paper are endorsers?" on related abstracts.
  - Contact endorsers individually; do not mass-email.
  - One positive endorsement per category is needed. Endorsers need enough recent papers in the domain.
  - Q-bio is named as an endorsement domain.
  - No age requirement is stated.
  - [opened] [arXiv endorsement policy](https://info.arxiv.org/help/endorsement.html)
- **Public forums:** the Pyro forum and Stan Discourse are active public venues where sampler questions with `potential_fn`/multi-chain problems are answered by maintainers (e.g. fehiepsi's answer in thread 3238). [opened] [Pyro forum 3238](https://forum.pyro.ai/t/valueerror-must-provide-valid-initial-parameters-to-begin-sampling-when-using-potential-fn-in-hmc-nuts-kernel/3238); [Stan Discourse ArviZ thread](https://discourse.mc-stan.org/t/arviz-1-0/41046)
- **bioRxiv:** the FAQ returned HTTP 403. [opened, failed] `https://www.biorxiv.org/about/FAQ`

### Inferences
- Route 2 (mentor rerun) is the cheapest way to satisfy "one human code rerun". It needs only `REPRODUCE.md`, `requirements_direct_ml.txt` and `verify_hashes.py`, all of which exist.
- An arXiv preprint is not a review. It is useful mainly as a timestamp, and endorsement is the bottleneck for an unaffiliated minor. A mentor who is an arXiv endorser in q-bio or stat solves both the review and the endorsement.

### Gaps
- bioRxiv's and medRxiv's author-eligibility rules (age, affiliation, accepted article types) are unverified (403).
- The terms of service of the Pyro forum and Stan Discourse were not checked for age minimums.
- No source on structured mentoring programmes for high-school research was opened.

---

## Remaining open gaps not in the sub-question list (one line each; pass-3 costs)

### Takeaway
- **Gap 11** (untouched external holdout, Castellanos 2016; author raw-data request): days of work, **needs new data and the student's OK** to email authors. It is the only route to a confirmatory claim.
- **Gap 17** (prior predictive, prior sensitivity, per-parameter R-hat/ESS tables, E-BFMI): covered by the Gap 13 ArviZ step plus a 200-draw prior-predictive ODE run. Low cost.
- **Gap 20** (constraints-on-generality, TRIPOD+AI/NeurIPS checklists, p-values in post hoc work): one paragraph each. This is student writing (school-work rule: coach, do not write).

### Cited Findings
- From the local pass-3 table (ranks 11, 17 and 20). No external source was opened.

### Inferences
- **Cheapest overall order** (keeps every verdict):
  1. Gap 4 likelihood change and Gap 18a censoring (code only, about 3 h).
  2. ArviZ cross-check of the existing 3b/3c draws (Gap 13a, about 3 h).
  3. sbi re-diagnosis (Gap 13b, about 4 h).
  4. Identifiability finish (Gap 3, about 1 h CPU).
  5. Hashed amendment, then Pyro NUTS (Gap 2): smoke test, then exact-ODE validation sets (1-2 days CPU), and only then real barrels.
  6. LOTO (Gap 16).
  7. Steps needing people in parallel: mentor rerun, blind digitisation subset, adult-held OSF/Zenodo registration, review emails.

### Gaps
- None beyond those listed in each section.
