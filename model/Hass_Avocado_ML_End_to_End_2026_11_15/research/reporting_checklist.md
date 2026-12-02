# Reporting information sheet (REFORMS-style; Kapoor & Narayanan model info sheet)

REFORMS item numbers could not be verified (the full checklist page was behind a CAPTCHA during research),
so the items are grouped by module, not numbered.

| Module | Answer for this study |
|---|---|
| Study goal | Compare corrections and ML predictors against the Gwanpua et al. (2018) mechanism for Hass ethylene efflux, and test training-only synthetic augmentation. This is development evidence, not deployment. |
| Population and data source | 30 graph-derived means from 5 barrels (T02, T03, T05, T06, T08) of one NZ harvest (9 Jan 2017). Constant 5, 10 and 20 °C; 1 or 10 µL/L supplied ethylene; jar-assay efflux in nmol/kg/s. There are no per-fruit data, and the SE values were not extracted. |
| Independent unit | The barrel. Time points within a barrel are correlated and are never split across folds. |
| Outcome | Efflux, which is not the same as biosynthesis. Desorption of absorbed exogenous ethylene may contribute. |
| Inputs per task | Protocol: day, temperature and nominal inlet. Replay: plus the measured chamber gas, which includes the same-day reading, so this is retrospective. Initialized: protocol plus measured points up to 2 or 4 days. |
| Train/test separation | Outer leave-one-barrel-out (5 folds), plus named 10 °C and 20 °C temperature holdouts. Selection uses inner leave-one-barrel-out. Every fitted step (scalers, mechanism refits, generators, alpha, share) sees training barrels only. |
| Leakage checks | Pre-training target poisoning (121 refits); refits in fresh processes that never load the full dataset; data loaders and file reads blocked while fitting; lineage regenerated; protocol models shown to ignore gas. |
| Known leakage that remains | M0-published and M1 use parameters estimated from the same barrels (L1.1). M0-CV refits only three rates, and its other parameters are still published values. Replay uses the gas reading taken on the assay day itself (L2/L3.1). The 5 °C temperature fold duplicates the T08 barrel fold. |
| Models | M0–M4 (Phase 4); M0-CV-prior, M0-CV-wide and M0-CV-free; H1 (shrunk residual hybrid). No neural networks. |
| Synthetic data | Generated inside each training partition, with parent-normalized weights. Gaussian copies serve as a negative control (20 draws). Mechanistic scenarios get a share curve and a wrong-simulator ablation. Synthetic rows are never used for validation. |
| Metrics | Equal-barrel MAE (primary), pooled MAE, RMSE, bias, worst barrel, per-barrel and per-temperature values. MAPE appears only to compare with the paper. |
| Uncertainty | Paired per-barrel differences; t interval with df = 4; exact sign-flip and equivalence tests. No significance is claimed: the smallest two-sided p is 0.0625. |
| Decision rule | The predeclared strict Phase 4 rule, plus a predeclared equivalence margin Δ = max(0.012, 0.10 × reference MAE). |
| External validity | No compatible untouched harvest exists (two literature searches, 25 leads). The same-harvest B rows and the paper's Fig. 8 series are exploratory only, because their outcomes were viewed before. |
| Reproducibility | Single launcher; code fingerprint per stage; hash-checked outputs; exact reproduction of Phase 4 (difference 0.0). Environment: `requirements-reference.txt`. |
| Code and data availability | Local project folder. Source data are the protected Phase 4 inputs plus the audit folder under `C:\Users\cslha\.codex\...`. |
