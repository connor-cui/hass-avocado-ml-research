# Hass avocado augmentation experiment

**Keep V0 as the measured-input replay reference.** Gaussian noise and the simple curve changes made small or mixed differences. Training with the mechanistic simulations helped several learners on real held-out barrels. The strongest augmented result was **0.187671 nmol/kg/s** for Ridge with a V0 feature and simulated training rows. The matched real-only fit scored **0.205311** and V0 scored **0.165689**.

## Data and comparison

I scored the same **30 real Figure 3 observations** from T02, T03, T05, T06 and T08 for every arm. Each outer fit held out a whole barrel and trained on the other four. Each inner split left out one more barrel for tuning. The study has **one harvest**. V0 is a paper-anchored reference with parameters informed by the source study. V0–V2 are matched replay references. Their stored predictions were checked by ID and rescored on these exact rows. The protocol task uses elapsed day, temperature and nominal inlet. Replay adds measured outlet gas available by each assay day. Outlet gas can reflect fruit release, so replay scores apply to this measured-input task. [Gwanpua et al., §§2–3 and Figs. 2–3](https://doi.org/10.1016/j.postharvbio.2017.10.002) · [Real observations](results/verified/data/primary_real.csv) · [Grouped splits](results/verified/data/split_manifest.csv)

Each cell gives equal-barrel mean absolute error in **nmol/kg/s**. Smaller is better. The two tasks have separate scores.

### Protocol-conditioned prediction

| Training rows | Linear | Ridge | Quadratic Ridge | Random Forest | XGBoost |
| --- | ---: | ---: | ---: | ---: | ---: |
| Real only | 0.231230 | 0.240471 | 0.240421 | 0.259191 | 0.289951 |
| Real + exact repeats ×8 | 0.231230 | 0.240471 | 0.240421 | 0.335582 | 0.289951 |
| Real + Gaussian 2% ×8 | 0.231036 | 0.240426 | 0.240394 | 0.334267 | 0.289128 |
| Real + Gaussian 5% ×8 | **0.230745** | 0.240358 | 0.240354 | 0.323196 | 0.288535 |
| Real + Gaussian 5% ×32 | 0.231635 | 0.240462 | 0.240514 | 0.345072 | 0.289297 |
| Real + amplitude | 0.231230 | 0.240471 | 0.240421 | 0.315683 | 0.289951 |
| Real + timing | 0.231063 | 0.240192 | 0.240225 | 0.331861 | 0.289323 |
| Real + combined | 0.231063 | 0.240192 | 0.240225 | 0.343981 | 0.289323 |

### Measured-input replay

| Training rows | Linear | Ridge | Quadratic Ridge | Random Forest | XGBoost | Ridge + V0 feature |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Real only | 0.233569 | 0.220200 | 0.221412 | 0.228962 | 0.277821 | 0.205311 |
| Real + exact repeats ×8 | 0.233569 | 0.220200 | 0.221412 | 0.272382 | 0.277821 | 0.205311 |
| Real + Gaussian 2% ×8 | 0.233269 | 0.220089 | 0.221297 | 0.268869 | 0.276378 | 0.205196 |
| Real + Gaussian 5% ×8 | 0.232819 | 0.219923 | 0.221126 | 0.268457 | 0.277044 | 0.205044 |
| Real + Gaussian 5% ×32 | 0.234360 | 0.220551 | 0.221766 | 0.257482 | 0.276279 | 0.205559 |
| Real + amplitude | 0.233569 | 0.220200 | 0.221412 | 0.246687 | 0.277821 | 0.205311 |
| Real + mechanistic simulations | **0.202673** | 0.209189 | 0.218319 | 0.210501 | 0.218516 | **0.187671** |

The replay references scored **0.165689 (V0)**, **0.171208 (V1)** and **0.172769 (V2)**. No augmented replay fit beat them on the macro score. The strongest direct augmented replay was Linear with simulations, 0.030896 better than its own real-only fit and 0.036984 behind V0. The best augmented hybrid was 0.017640 better than its real-only fit and 0.021982 behind V0. The tables compare fixed arms on the same exploratory folds.

I also tested a selection rule that picked the model and augmentation from inner scores before predicting each outer barrel. It chose simulations in all five replay folds. Replay MAE moved from **0.251127 to 0.230042**. Protocol MAE moved from **0.274223 to 0.302937**. These scores test the selection rule, which can pick a different learner on each fold. [Macro MAE, pooled MAE, RMSE, bias and real-training scores](results/verified/metrics/macro.csv) · [Chosen settings and inner scores](results/verified/tuning.json)

## Where the errors changed

| Barrel | V0 replay | Replay Ridge, real | Replay Ridge, 5% ×8 | Replay Linear, simulation | Ridge + V0 feature, real | Ridge + V0 feature, simulation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| T02 | 0.432860 | 0.436358 | 0.435842 | 0.374827 | 0.406980 | 0.414441 |
| T03 | 0.221350 | 0.360461 | 0.360541 | 0.353396 | 0.340851 | 0.287433 |
| T05 | 0.060719 | 0.204012 | 0.203534 | 0.157026 | 0.179413 | 0.138542 |
| T06 | 0.099184 | 0.082206 | 0.081941 | 0.114649 | 0.084753 | 0.084334 |
| T08 | 0.014330 | 0.017960 | 0.017757 | 0.013468 | 0.014558 | 0.013602 |

The simulation-assisted hybrid improved four barrels against the same real-only hybrid. The largest gain was on T03. Its decline-window MAE fell from **0.343298 to 0.252528**, while its sampled high stayed on day 3. The observed high was **1.254 on day 4**. Its day-4 estimate fell from 1.070 to 0.893, farther from the observed value. T02's sampled high stayed on day 6, but the hybrid estimate fell from 0.738 to 0.712 against **1.877** observed. Protocol timing and combined copies left the sampled Ridge highs at window edges in both warm barrels. The cool barrels had no supported observed climacteric peak. [Per-barrel scores](results/verified/metrics/per_barrel.csv) · [Paired changes](results/verified/metrics/matched_deltas.csv) · [Rise, decline and sampled peak metrics](results/verified/metrics/rise_peaks.csv)

## What the generators change

- **Gaussian.** The adapter runs the two arithmetic statements from the pinned WT notebook copy. It draws independent relative noise at 2% or 5% around each Hass mean, with seed 2026 plus barrel number. The paper's example changes input features. This experiment perturbs the efflux target as a sensitivity test. Figure 3 gives means of five assays with standard-error bars, and the audit has no numerical Hass measurement-error distribution. Zero stays zero. A negative or nonfinite draw stops generation before scoring. The copies are made offline within each training split. [Mehreen guide, pp. 2, 4–5](../../../../papers/synthetic_data_methods/Mehreen_2026_Data_Augmentation_Guide.pdf) · [Gwanpua et al., Fig. 3](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- **Amplitude.** Each curve gets a copy at 0.90 and 1.10 times its original efflux. Positive scaling preserves peak day and curve shape. Under the fixed parent weights, symmetric copies give the same average target at each unchanged feature row. This explains the unchanged linear and Ridge fits. In replay this varies the response at a fixed measured exposure. The copies do not simulate the feedback from release to outlet gas.
- **Timing and combined.** Multiply day by 0.95 or 1.05, with zero anchored at assignment. Keep points only inside that parent's measured window, in order, with its sampled high still bracketed. Use the two eligible warm barrels. The earlier or later copies keep the original dose and temperature. Combined copies cross both time scales with both amplitudes as a designed sensitivity. They do not estimate a joint biological distribution. These arms are protocol-only because a warped time has no paired measured outlet. Cool curves stay real in these arms. [Gwanpua et al., §4.1](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- **Mechanistic.** Generate four replay cases per training barrel. Vary either published ethylene capacity or climacteric rate by ±10%, one at a time. Use verified chamber gas up to the assay day and the existing eight-state solve and Eq. 4 efflux. Keep gas and time in their original physical roles. The rate range is a design choice, separate from the parameter-estimate SDs in Table 2. The synthetic labels carry the published model's assumptions and can pull the learner toward V0. [Gwanpua et al., Eqs. 1–4 and 11, Table 2 and §4.4](https://doi.org/10.1016/j.postharvbio.2017.10.002)

All methods keep a parent's original total training weight. When a parent has copies, half its weight stays on the real row and half is split among the copies. Linear and Ridge feature scales are set on real training rows. Weights also keep the overall training mass fixed. Each fold tunes the same small grids as the direct benchmark, using real inner validation rows. GP was left out because the existing fit does not accept these weights and had higher test error than Ridge in the prior benchmark. [Adapter](augmentation.py) · [Model training](run.py) · [Prior direct benchmark](../README.md)

There were 23–25 real training rows per outer fit, from **four barrels**. Gaussian ×8 used 207–225 total rows, and ×32 used 759–825. Amplitude used 69–75, timing 34–45, combined 44–65, and simulations 115–125. The saved 14,640 synthetic training rows include repeated parents across different tasks, methods and folds. The number of biological barrels is still five overall. Inner tables are regenerated from the saved split and seed rules. [Synthetic training table](results/verified/data/synthetic_training.csv) · [Outer and inner parent manifests](results/verified/data/parent_manifest.csv)

## Inventory and figures

The inventory lists 46 entries, including WT Gaussian, GP and mechanistic files, historical tomato tables and the older Hass parameter-sampling export. The old Hass export is a 20 °C zero-outlet designed case in µL/kg/h. It lacks matched parents and verified exposure for the current folds, so it stays separate. WT and other tomato rows stay in their own domain. Eaks and Mena-Chacón are separate real study records with different assay or outcome definitions. The experiment uses fresh fold-local Hass copies in native nmol/kg/s. The three WT notebook copies match their originals byte for byte. [Source inventory](results/verified/data/inventory.csv) · [Copied paths and hashes](results/verified/data/source_copies.json)

- [Figures A–D](results/verified/figures/A-D_training_curves.png) show a few training copies of T02 from a fold that holds out T03. Dots mark the measured days. Timing moves the sampled high and trims points that would fall outside the window.
- [Figure E, protocol](results/verified/figures/E_heldout_protocol.png) and [Figure E, replay](results/verified/figures/E_heldout_replay.png) compare real points, V0 replay and the two inner-selected policies. Lines link scored days. Panels use separate vertical scales.
- [Figure F](results/verified/figures/F_ridge_performance.png) shows changes in Ridge MAE by method and barrel. The CSV keeps full precision for differences that round to zero in the figure.
- [Figure G](results/verified/figures/G_sampled_peak_errors.png) compares sampled highs for T02 and T03. A triangle marks a predicted high at a window edge. T05, T06 and T08 are unscored for peak timing.

## Validation and rerun

The three gates passed before the full run. The full run used the project Python 3.12.14 on the local Windows workspace on November 10, 2026, from 3:21:31 to 3:22:12 a.m. Eastern. It saved 410 fitted models and 375 outer and inner manifests. Post-run checks matched 89 sets of real test predictions to the same 30 IDs, independently recalculated their macro MAEs, and verified the generated parent links and warm peak flags. The run checked 2,463 prior files by hash. [Data audit](audits/audit_1.md) · [Leakage audit](audits/audit_2.md) · [Reproduction audit](audits/audit_3.md) · [Full execution log](audits/full_execution.log) · [Versions and timestamps](results/verified/execution.json)

Run from the workspace root. The existing direct ML environment supplies the pinned extra packages. Re-run validation in order when code or source hashes change. Use a fresh run name to keep the saved results.

```powershell
$a = Join-Path $env:USERPROFILE '.codex\.chatgpt-projects\g-p-69ca83933b508191876a75033a876a49\hass_audit_2026-11-08'
$d = 'model/Hass Avocado ML/direct_ml/synthetic_augmentation'
foreach ($stage in 1,2,3) {
    .\.venv\Scripts\python.exe "$d/validate.py" --audit-dir $a --stage $stage
    if ($LASTEXITCODE -ne 0) { throw "Validation stage $stage failed" }
}
.\.venv\Scripts\python.exe "$d/run.py" --audit-dir $a --run repeat
```

[Prediction rows](results/verified/predictions.csv) · [Saved models](results/verified/models)

## Scientific decision

1. **Gaussian noise:** Small changes. Replay Ridge gained 0.000277 with 5% ×8 on four barrels, but T03 got slightly worse. There is no assay-based precision estimate for claiming a reliable gain of this size.
2. **Amplitude:** The symmetric scales left the linear fits unchanged and increased Random Forest's held-out MAE in both tasks.
3. **Timing:** It gave small MAE changes and failed to move Ridge's highest sampled day to either observed warm peak.
4. **Combined:** Protocol Linear, Ridge and XGBoost scored the same as with timing alone. The protocol Random Forest score got worse.
5. **Best method:** Mechanistic simulations in replay. The best Gaussian protocol result differed from real-only Linear by 0.000485.
6. **Largest algorithm benefit:** XGBoost with simulations improved by 0.059305 versus its real-only replay fit. Its final MAE of 0.218516 was still higher than the simulated Linear and hybrid scores.
7. **Against V0:** The best augmented model stayed 0.021982 nmol/kg/s above V0.
8. **Consistency:** Simulations improved XGBoost against its own real-only fit on all five barrels. The best hybrid improved four of five. Each comparison uses the same real targets.
9. **Rise and peak:** The best hybrid helped the T03 decline. It gave a worse estimate at the observed day-4 peak and kept the peak one day early.
10. **Curve realism:** The checks found no negative generated rates, days outside measured windows or invented cool peaks. Gaussian copies can be jagged, and the timing and amplitude ranges are assumed.
11. **More copies:** In replay, increasing 5% copies from eight to 32 moved Ridge fit MAE from 0.163838 to 0.163722 and test MAE from 0.219923 to 0.220551. The exact-repeat forest reduced fit error from 0.106213 to 0.073402 while increasing test error from 0.228962 to 0.272382. Extra rows alone can change a tree fit.
12. **Few independent barrels:** One harvest and five treatment barrels limit the choice of augmentation settings, evidence for variation in maturity, and the precision of any peak or gain estimate.
13. **New harvest:** A claim that the simulation gain transfers or beats V0 requires an independent harvest under a fixed comparison and protocol.
14. **Mechanistic evidence:** Simulated targets improved several paired replay fits on real data from this harvest. They are anchored to V0 and provide no new biological replicates.
15. **Next ML check:** Freeze a small simulation-assisted replay model with its real-only counterpart and V0. Stress-test it by holding out an entire temperature under fixed outlet scenarios. Then test that comparison on a new harvest if matched observations become available.
