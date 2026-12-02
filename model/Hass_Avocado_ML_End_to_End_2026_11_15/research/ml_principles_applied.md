# ML principles from the deep research, and what the pipeline does with them

Source: `D:\Connor's_Drive\Codex_Editing\reports\Small data hybrid ethylene ML.md`. Its research notes are in
`research_notes\Small data hybrid ethylene ML\`. Both cite Gwanpua et al. 2018, Pleiss 2024, Li & Wang 2025,
Mehreen 2026 and Wendering & Nikoloski 2026.

| # | Principle / issue | Evidence basis | What the pipeline now does | Where |
|---|---|---|---|---|
| 1 | Never score an in-sample baseline against out-of-fold models (leakage L1.1) | Kapoor & Narayanan 2023 | Refits the mechanism's identifiable rates (Vmax, kdiff, kclim) inside every outer fold: Table 2 prior, 3× wider prior (the declared fair reference), and no prior. All rows are labelled with how their parameters were obtained | `robustness.py`, table 16, Fig. 9 |
| 2 | A Table 2-centred prior partly reinstates the leak | Report inference | Wide-prior and no-prior variants are reported, and the wide prior is used as the reference | table 16 |
| 3 | Only the ethylene submodel is identifiable from efflux; eff,0 is not; Km,clim and fclim,0 are weak | Gwanpua Eqs. 1-4 and Table 2 CVs; Raue 2009; Wieland 2021 | Only Vmax, kdiff and kclim are refit. The Arrhenius energies cannot be refit without modifying the protected mechanism file, so they stay fixed (disclosed) | `robustness.py` |
| 4 | Hybrid choice for n ≈ 30: hard-shrunk parallel residual on a fold-refit mechanism; no UDE/PINN/NN | Wendering & Nikoloski 2026 pp. 21-22; Philipps 2024 | Tested as H1. **Rejected 2026-11-16**: no gain over the fold-refit mechanism (within the margin). Archived | `archive/rejected_experiments/` |
| 5 | Five groups: LOBO is the only primary loop; report all per-barrel values | Bates, Hastie & Tibshirani 2023; Varoquaux 2018 | Per-barrel values are reported everywhere. The duplicate 5 °C fold is dropped from new analyses. The 10 °C and 20 °C holdouts are reported as named stress tests | tables 06 and 16 |
| 6 | Uncertainty with 5 groups: paired differences, t interval (df = 4), exact sign-flip test (p ≥ 0.0625 two-sided); no bootstrap over time points; no 95% conformal | Report §uncertainty | Implemented exactly. No confidence intervals over synthetic copies | table 17, Fig. 9 |
| 7 | Replace zero-tolerance rules with a predeclared equivalence margin and TOST | Lakens TOST; report inference | Margin Δ = max(0.012, 0.10 × reference MAE), declared in `config/experiment_protocol.json` before the full evaluation. The strict Phase 4 rule is still reported unchanged | config, table 17 |
| 8 | Gaussian target noise at fixed inputs adds no information; treat it as a negative control with many seeds | Bishop 1995; algebraic argument; Mehreen p. 4 is a feature-noise toy | 20 independent draws (seed stride 1000, so no two barrel/draw seeds collide); reported as a negative control | table 18 |
| 9 | Mechanistic augmentation is shrinkage toward the ODE; test with a share learning curve and a wrong-simulator ablation | PPI (Angelopoulos 2023); report | Share curve 0.1–0.95, plus a deliberately wrong simulator (kdiff ×3, kclim ×0.5) | table 19 |
| 10 | Same-day gas inputs are retrospective (L2/L3.1); separate nowcast from forecast | Kapoor & Narayanan 2023 | Strictly lagged replay sensitivity, with a per-barrel breakdown. Replay is excluded from "better model" claims | table 14 |
| 11 | Validate against the paper's own validation data with its measured inputs | Gwanpua Fig. 8 | Fig. 8A gas is digitized and the Fig. 8B series replayed. The mechanism's simulated curve is compared with the paper's plotted curve; MAPE is compared with the reported values | table 20, Fig. 10 |
| 12 | External validation: frozen before unblinding, ≥2–3 new harvests, acceptance by bias/accuracy factors | Ross 1996; Baranyi; Oscar APZ | Interface enforces freeze-before-access. Recommended criteria are documented in `validation_protocol.md` | external interface |
| 13 | Do not invent fruit-level Km from DLERKm | Li & Wang 2025 (in-vitro enzymes; ~6-fold error) | Not used | — |
| 14 | Reporting: REFORMS-style information sheet | REFORMS 2024; TRIPOD+AI | `research/reporting_checklist.md` | — |

## Not implemented, with the reason

* **Profile likelihood and Morris/Sobol screens.** They need dozens of refits per parameter per fold. The
  report recommends them as the next methodological step. Here the Table 2 CVs and the structural argument
  are used instead, which is disclosed.
* **Refitting Eaclim.** The activation energies are hard-coded in the protected `step_2/mechanism.py`.
  Changing them requires an approved wrapper, and that file is not edited.
* **Nine-barrel LOBO with the Fig. 3 B barrels.** The Phase 4 generator deliberately restricts fitting to the
  five verified primary barrels, so extending it needs a separately verified adapter. The B barrels are used
  only for exploratory transfer.
* **Posterior/ensemble-sampled mechanistic augmentation**, replacing the fixed ±10%. This would add a new
  augmentation arm after the fact; it is listed as a next experiment rather than tuned on these 5 barrels.

## Added 16 Nov 2026 (third research round: `reports/Hass ethylene peak variability.md` notes)

| Issue | Evidence | Action | Outcome |
|---|---|---|---|
| 20 °C peak miss: structural or barrel effect? | T02 (1 µL/L) peaks above T03 (10 µL/L); the paper's own fit also tops out at about 0.85; single-fruit peaks vary widely (Eaks 1966; Hofman 1995) | Tested capacity activation energy and a Hill exponent, each fitted inside every fold | **Rejected**: held-out error rose (0.220 → 0.244 / 0.229). Archived |
| Barrel variability | Pharmacometric MAP forecasting; Gelman 2006 priors; Tijskens biological shift | Barrel log-capacity effect estimated by MAP from k early points with a shrinkage prior (`bayes_update.py`, stage `updating`) | **Kept**: helps with k ≥ 2 in both tasks; hurts with k = 1, so the rule is k ≥ 2 |
| Early 10 µL/L points might be desorbed ethylene | Physical bound: carry-over at most about 0.015–0.07 nmol/kg/s | No burn-in exclusion; the early 20 °C points are mostly real production | Not changed |
| Suspected digitization error at T02 day 3 | Checked against the paper's Fig. 3 image | The value matches the figure | Not changed |

## Added 16-17 Nov 2026 (exhaustive ML benchmark; report `reports/Exhaustive ML benchmark Hass.md`)

| Issue | Evidence | Action | Outcome |
|---|---|---|---|
| Which ML, where, how much? | Cawley & Talbot 2010; Varma & Simon 2006; Hooker et al. 2021 | `ml_benchmark.py`: 24 families × 6 placements × feature sets × synthetic arms, nested LOGO on G55 (9 barrels) and E69 (7 Eaks series), honest whole-configuration selection, refit ablations, inner-ranked ensembles | Constant temperature: **mechanism wins**. Cold storage: boosted trees with the mechanism as a feature help (XGBoost family 0.64× the mechanism's error) |
| Extrapolation blow-ups | Round 1 (E69 ensembles up to about 6000 µL/kg/h) | Round 2 (declared first): training-only bound of 1.5 × the training maximum; chilling-dose feature | Bound **kept**: it removed the blow-ups. Conservative rule had no effect |
| Is the cold-storage gain real? | Eaks Fig. 5 (5 °C), never used | Digitised and declared before scoring (`data/reviewed/eaks1983_fig5_5C_digitized.csv`) | Every ML candidate beat the mechanism on 3/3 series (46.3 → 25.6 µL/kg/h). Descriptive only: n = 3, same study |
