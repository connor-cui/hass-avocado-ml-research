# Avocado to Ailsa Craig: what was kept, refitted or made batch-specific

AI-written (Claude), 2026-12-06. Future-work task (a)11 of `reports/Ailsa Craig gaps after test A.md`: the
transfer literature judges a model transfer by which parameters stay fixed, which are refitted once for the new
fruit, and which are set per batch (Gwanpua, Qian & East 2018 section 4.4; Schouten et al. 2018, mango). This
table states that split for the frozen primary fit `results/ailsa_craig_fit/fit_qss_k15_lw_x4.json` (4-lab set,
QSS start, kdiff fixed at 15 d-1 at 25 C, lab-weighted). Equations: Gwanpua 2018 Eqs. 1, 2, 4 and 11, restated in
`model/ailsa_craig/simulate_ac.py`. Nothing is refitted here; values are copied from the saved fit and code.

| Term | Role in the model | Avocado source | Ailsa Craig treatment | Value used (primary fit) | Status / caveat |
|---|---|---|---|---|---|
| Eq. 1-2 structure (two states: climacteric fraction f, internal ethylene C; autocatalytic switch, production = Vmax df/dt, gas exchange kdiff) | Model form | Gwanpua 2018 (switch inherited from Gwanpua 2017, apple) | **Kept** | — | Transferred assumption; tomato-specific mechanisms (ethylene-independent RIN/NOR trigger, post-peak shutdown, receptors) are not in it |
| Ea_clim (activation energy of the switch) | Temperature dependence of kclim | Gwanpua 2018 Table 2, 59 kJ/mol | **Kept fixed** | 59 kJ/mol | No tomato value found in the literature review; with only 20 and 25 C, each tied to particular labs, a free Ea hit its bound (Ea free variant). Largest single transferred assumption |
| Ea_diff | Temperature dependence of gas exchange | Gwanpua 2018 Table 2, 19 kJ/mol | **Kept fixed** | 19 kJ/mol | Transferred assumption |
| Ea for Vmax | Temperature dependence of production | 0 in the paper | **Kept fixed** | 0 | As in the paper |
| T_ref | Arrhenius reference temperature | 283 K | **Kept** | 283 K | — |
| Initial efflux phi0 (gas seed) | Sets starting C when no other rule applies | Gwanpua 2018 Table 2, 2.2e-5 nmol kg-1 s-1 | **Kept**, but the start is the larger of the phi0 value and the quasi-steady-state value (`c0_mode = qss`) | 2.2e-5 nmol kg-1 s-1 | Modelling choice for tomato; a positive seed remains an assumption (AGENTS.md) |
| Fruit density rho | Unit conversion | 1194.1 kg m-3 (frozen core) | **Replaced** by a tomato value | 1000 kg m-3 | Tomato-specific input (measured whole-fruit range about 930-1070) |
| kdiff (gas exchange rate) | Loss of internal ethylene | Avocado value in Table 2 | **Fixed from tomato considerations**, not fitted | 15 d-1 at 25 C (kdiff_ref 9.95 d-1 at 283 K); 10 and 25 d-1 as sensitivities | Trades off with Km_clim when exchange is fast; fixed for identifiability (deviations log, identifiability decision 2026-12-05) |
| Vmax | Ethylene produced per unit switch | Avocado value in Table 2 | **Refitted once** for Ailsa Craig, shared across labs | 0.115 mol m-3 (Ea 0) | Report as conditional on the fixed terms. Unit corrected 12-07: Eq. 2 is dC/dt = Vmax df/dt + ..., and df/dt is in d-1, so Vmax is in mol m-3 (a yield), as the fit plan says; the paper's Table 2 and the `simulate_ac.py` docstring print mol m-3 d-1. Values unaffected |
| kclim_ref | Speed of the switch | Avocado value in Table 2 | **Refitted once**, shared | 0.212 d-1 at 283 K | Conditional on Ea_clim = 59 kJ/mol |
| Km_clim | Ethylene level for half-speed switching | 0.016 mol m-3 (frozen core) | **Refitted once**, shared | 5.8e-4 mol m-3 (about 28 times smaller) | **Not practically identifiable**: synthetic recovery puts it about x1.36 above truth in 24/24 replicates. Treat as a derived value, not a tomato estimate |
| f_clim,0 (initial climacteric fraction) | Ripening stage at time zero | Per batch in the avocado work | **Per series** (batch-specific), weak prior N(logit 0.24, 2.5^2); pooled by start-stage group for prediction (v2) | 0.12-0.39 by series | Same idea as Hertog's biological age and Tijskens' biological shift factor; confounded with unknown temperature and harvest stage |
| Lab scale s | Lab-level amplitude (assay, units, fruit) | Not in the avocado model | **Added, per lab**, prior N(0, 0.6^2), soft sum to zero | 0.67-1.39 | Tomato-specific modelling choice; removed by the shape score |
| sigma, digitisation floor | Observation error | Not applicable | **Added** | sd = sqrt(sigma^2 + sd_dig^2) | Modelling choice |
| Extensions (p_ripe, b_tail, p_basal, k_lag, s_disp) | Tomato-specific shape terms | Not in the paper | **Variants only**, off in the primary fit | — | Several hit their bounds in the LOLO folds (deviations log) |

## Reading the table

- Kept fixed: 3 activation energies, T_ref, the gas seed and the model form. These are transferred assumptions
  from a single source species, the weakest kind of transfer in the pharmacology and ecology literature.
- Refitted once for tomato: Vmax, kclim_ref, Km_clim (3 shared kinetic parameters).
- Fixed from tomato considerations rather than fitted: kdiff (identifiability) and density.
- Per batch: f_clim,0 per series and the lab scale. This is the same split as the successful transfers in the
  literature (mango: shared kinetics, refitted starting state per batch).
- The test-A cold result supports the split only as a direction (2 clusters). It does not validate any single
  parameter value, and Km_clim in particular should not be reported as a tomato estimate.

## Uncertainty on the refitted shared parameters (added 2026-12-07)

Copied from saved files; nothing re-run. Profile intervals: `results/ailsa_craig_fit/profile_qss_k15_lw_x4_summary.csv`
(95 % profile likelihood). Bootstrap: `bootstrap_qss_k15_lw_x4_summary.csv` (resampling the 4 labs with
replacement, so the percentiles are crude). Both are conditional on the fixed terms above (Ea values, kdiff,
density, gas seed).

| Parameter | Best | 95 % profile interval | Lab-bootstrap 2.5-97.5 % | Synthetic recovery v3 (median ratio; above truth; within 25 %) | Reading |
|---|---|---|---|---|---|
| Vmax (mol m-3) | 0.115 | 0.065 to 1.20 (upper end near a bound) | 0.091 to 0.160 | x1.10; 21/24; 22/24 | Weakly identified: profile spans about 20-fold |
| kclim_ref (d-1, 283 K) | 0.212 | 0.118 to 0.498 | 0.181 to 0.464 | x1.14; 21/24; 18/24 | Identified within a factor of about 2-4 |
| kclim at 25 C (d-1) | 0.758 | — | 0.648 to 1.66 | x1.14; 21/24; 18/24 | Derived from kclim_ref and Ea_clim = 59 kJ/mol |
| Km_clim (mol m-3) | 5.8e-4 | no lower limit to 2.1e-3 | 4.5e-4 to 1.4e-3 | x1.36; 24/24; 6/24 | Not identifiable (no lower profile limit); do not report as a tomato estimate |
| theta = kdiff Km/Vmax at 25 C | 0.075 | — | 0.069 to 0.185 | x1.25; 23/24; 12/24 | Weakly constrained (widest bootstrap spread); trades off with kclim_ref and mature-green f0 (corrected 12-08) |

Recovery v3 (`results/ailsa_craig_fit/synthetic_recovery_x4_v3_summary.csv`): 24 synthetic data sets generated from
the primary fit at the real design, with residual and digitisation noise, each refitted. Every shared parameter
comes back biased upward by about 10-36 %, so the best values above are likely somewhat too high.

**f0 as biological age.** The per-series f_clim,0 plays the role of Tijskens' biological shift factor / Hertog's
biological age (Tijskens et al. 2003, doi:10.1016/S0925-5214(02)00191-6; Hertog et al. 2004 on tomato,
doi:10.1016/j.postharvbio.2004.05.014): a per-batch shift of ripening state with shared kinetics.

The narrow bootstrap ranges next to the wide profile ranges show that the bootstrap, with only 4 labs, understates
the uncertainty. The profile intervals are the ones to quote.

## Which quantities the data constrain (added 2026-12-08; corrected after critique the same day)

`model/ailsa_craig/identifiability_features.py` (saved fit and bootstrap only). The joint scale of Vmax and Km_clim is not identifiable from the data: scaling internal ethylene, Vmax and Km_clim by the same factor leaves the switch term C/(Km + C) unchanged and multiplies the efflux by that factor, which the lab scales absorb exactly (data residuals identical at x1.5 and x3); only the convention that lab log-scales sum to zero (and the gas-seed floor, inactive at the fit) fixes it. Their ratio, theta = kdiff Km/Vmax, is only weakly constrained (widest bootstrap spread, ratio 2.69) and trades off with kclim_ref and the mature-green starting states. The take-off threshold f* at 25 C is the best-constrained quantity (bootstrap 0.094-0.128, ratio 1.37). Report f* and kclim at
25 C as the constrained quantities; give theta with its wide interval; quote Vmax and Km_clim only as a pair,
conditional on kdiff = 15 d-1 and the lab-scale convention.
