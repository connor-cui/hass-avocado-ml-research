# Study 3c v2: feasibility of the 3c-D rule model (8 Dec 2026, synthetic only, before any hash). AI-written (Claude).

The 3c-D rules (`results_3c_diagnostics/diagnostics.json`) give this model: kdiff_ref shared; V_max and kclim
per barrel, centred; fclim0 per barrel, non-centred; emulator variance in the likelihood; multistart initialisation.
That is 35 dimensions, implemented as `study3c2.Reduced`.

**Timing pilot.** One synthetic data set from the exact ODE (tag 8, timing only; not a validation set), true sigma
0.253. Multistart took 45 s. It found 12 finite modes, and the best three had the same log density (49.2) at clearly
different theta_b: a flat ridge. The fourth start's best was 3.9.

**Pyro NUTS (dense metric, depth 10), 150 warm-up + 50 iterations.** 11.7 s per iteration. Every iteration hit the
maximum tree depth (1,023 gradient evaluations); step size 0.016; E-BFMI 0.72; no divergences.

**Projected cost.** 2,000 iterations × 4 chains × 20 validation sets ≈ 65 h on 8 processes, before any real fold.
The same geometry (a ridge plus saturated trees) is what failed in Study 3b.

**Decision (made on synthetic evidence only; no real barrel sampled).** The 3c-D rule model is recorded as
DECLARED, NOT RUN: computationally infeasible on this laptop. Study 3c v2 instead preregisters the batch-age
hierarchy (pass-4 add-on #1: one per-barrel parameter, fclim0, with the others shared). Its timing is checked the
same way before hashing.
