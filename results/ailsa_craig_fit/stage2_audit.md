# Stage 2 audit: simulator, first fit and identifiability (2026-12-02)

Verdict: **PASS with two design changes** (both documented below; neither changes the Gwanpua equations).

## Simulator (`model/ailsa_craig/simulate_ac.py`)
- Restates Gwanpua (2018) Eqs. 1, 2, 4 and 11 with Km_clim, rho, Ea as arguments (the frozen core
  hard-codes them). `tests/test_ailsa_craig_simulator.py`: 9 tests pass, including parity with the frozen
  core's derivatives (to 1e-12) and its fitted cherry-tomato efflux (to ~1e-6, solver tolerance).
- Solver switched from `solve_ivp(LSODA)` to Fortran `odeint` (same LSODA method) for a ~4x speed-up;
  parity tests re-run and pass.

## Findings from the first free fit (`fit_dev_full.json`, 85 starts, 12 reached the best cost 6.831)
- Shared estimates: Vmax 0.112 mol m-3, kdiff_ref 28.6 d-1 (~43 d-1 at 25 C), kclim_ref 0.162 d-1,
  Km_clim 1.5e-4 mol m-3 (~3.7 uL/L); lab scales 0.84-1.49; log-scale residual sigma 0.59.
- **Identifiability:** sensitivity correlations between all four shared parameters are |r| = 0.99;
  collinearity index kdiff + Km_clim = 29.7 (> 20), Vmax + kclim + Km_clim = 14.1 (acceptable).
  Matches the research prediction: with fast ethylene exchange, kdiff and Km_clim cannot be separated
  from efflux data. **Decision:** fix kdiff at physically based tomato values (15 d-1 at 25 C, with
  10 and 25 as a sensitivity set).
- **Take-off condition:** ripening only starts if Vmax*kclim*f0(1-f0)/(Km + C) > kdiff; documented in the plan.
- **Artificial early knee:** starting every series from the avocado paper's tiny initial efflux makes
  internal ethylene climb from ~0 during the first 0.3-1 d, producing a step not seen in the data
  (GAM20 BR/EO, MA16 MG2/MG3, WU26, SAL07, CAN09 RR, LI20 day 0). **Decision:** start internal ethylene
  at the fixed point of Eq. 2 for the starting climacteric state (`c0_mode="qss"`,
  C0 = Vmax*kclim*f0(1-f0)/kdiff - Km). Justified by tomato's fast exchange (hours); adds no parameter.
- **Temperature:** 20 C series (SAL07, GAM20) ripen faster than the transferred Ea_clim = 59 kJ/mol
  allows relative to the 25 C series. **Decision:** test a variant with Ea_clim estimated
  (plan: "competing variant"), selected only by leave-one-lab-out performance.
- Post-peak shape: the model's efflux after priming is proportional to f(1-f), a symmetric logistic-
  derivative bell; asymmetric data (fast rise, slow decline or the reverse) are a structural limit,
  consistent with the research note on tomato ACO shutdown.

## Variants now being fitted (all with `c0_mode="qss"`)
qss_k15 (main), qss_k15_ea (Ea_clim free), qss_k10, qss_k25 (kdiff sensitivity).
Selection between variants: leave-one-lab-out score only (not in-sample fit), then locked tests once.
