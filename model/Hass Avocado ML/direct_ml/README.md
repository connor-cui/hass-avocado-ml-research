# Direct ML for Hass avocado ethylene

**Keep V0 as the replay reference.** I trained direct linear regression, Ridge, Random Forest, XGBoost and Gaussian Process models on real observations. Linear regression led with protocol inputs. Ridge led with measured outlet gas. Both had higher held-out error than V0. Adding a V0-derived feature helped Ridge, but the hybrid still trailed V0.

## Primary comparison

The two direct tasks use the same **30 observations in five barrels from one harvest**. The table gives equal-barrel mean absolute error (MAE) in **nmol/kg/s**. Fit scores use the training rows of each outer fold. Test scores hold out a full barrel. V0–V2 use measured-input replay. V0 is a published, paper-anchored reference. Its parameters were informed by the same study.

| Model | Protocol fit | Protocol test | Replay fit | Replay test |
| --- | ---: | ---: | ---: | ---: |
| V0 | — | — | — | **0.165689** |
| V1 | — | — | — | 0.171208 |
| V2 Ridge | — | — | — | 0.172769 |
| Training mean | 0.319393 | 0.386744 | 0.319393 | 0.386744 |
| Time profile | 0.252625 | 0.323123 | 0.252625 | 0.323123 |
| Linear regression | 0.196516 | **0.231230** | 0.155288 | 0.233569 |
| Ridge | 0.199165 | 0.240471 | 0.163843 | **0.220200** |
| Ridge, quadratic time | 0.198962 | 0.240421 | 0.164101 | 0.221412 |
| Random Forest | 0.181962 | 0.259191 | 0.106213 | 0.228962 |
| XGBoost | 0.184196 | 0.289951 | 0.118408 | 0.277821 |
| Gaussian Process | 0.114729 | 0.316286 | 0.057741 | 0.244962 |

Replay Ridge improved on the mean and time profile. Its MAE was **0.054511 higher than V0**. Its pooled MAE was 0.218058, macro RMSE was 0.257757, and macro bias was −0.007270. Bias is prediction minus observation. None of the direct models or later feature variants beat V0, V1 or V2 on the primary macro score. [Full scores, including pooled MAE, RMSE and bias](results/verified/metrics/macro.csv)

| Barrel | °C | Inlet µL/L | Readings | V0 MAE | Protocol Linear MAE | Replay Ridge MAE | Ridge + V0 MAE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| T02 | 20 | 1 | 6 | 0.432860 | 0.430482 | 0.436358 | 0.406980 |
| T03 | 20 | 10 | 6 | 0.221350 | 0.384515 | 0.360461 | 0.340851 |
| T05 | 10 | 1 | 6 | 0.060719 | 0.216405 | 0.204012 | 0.179413 |
| T06 | 10 | 10 | 5 | 0.099184 | 0.105892 | 0.082206 | 0.084753 |
| T08 | 5 | 1 | 7 | 0.014330 | 0.018857 | 0.017960 | 0.014558 |

### Where the curves went wrong

T02 and T03 had the largest errors for replay Ridge. T05 was the next largest and ran high at all six sampled days. The warm observed peaks were bracketed. Ridge found the sampled peak day on T02, but predicted **0.649** against **1.877** observed. On T03 it peaked on **day 3**, one day early. Its highest sample, **1.203**, was close to the observed high of **1.254**. The rate at day 4 was only **0.992**, and at day 8 it was **0.571** against **0.100** observed. V0 matched the sampled peak day in both warm barrels. Protocol Linear put both warm highs at the edge of the assay window. T05, T06 and T08 lacked a bracketed observed peak. [Sampled peak scores](results/verified/metrics/peaks.csv) · [Every barrel score](results/verified/metrics/by_barrel.csv)

Each plot uses the same observed points and V0–V2 replay curves. It links only the predictions at scored days. The panels use different vertical scales. GP bands are 90% pointwise predictive intervals under the fitted kernel. [Protocol Linear plot](results/verified/figures/protocol_linear.png) · [Replay Ridge plot](results/verified/figures/replay_ridge.png) · [Replay GP plot](results/verified/figures/replay_gaussian_process.png) · [All 27 plots](results/verified/figures)

## Inputs, fit and support

- **Protocol:** storage day, storage temperature and nominal inlet dose. The mean control has no predictors. The time-profile control averages each training barrel's interpolated curve and holds endpoints outside its time range.
- **Replay:** the protocol fields plus the last digitized outlet reading at or before the assay. For 28 of 30 observations this was the same storage day. On the two warm day-2 assays the most recent marker was day zero. Cumulative exposure uses a left hold and stops at the assay day. V0–V2 use their saved piecewise-linear chamber replay. The two model classes have the same test targets but different ways of using the gas record. Outlet gas carries information about the fruit. This study measures replay and protocol-conditioned performance within one harvest. [Original study and Fig. 2](https://doi.org/10.1016/j.postharvbio.2017.10.002)
- **Training:** each outer fold holds out one barrel. Inner grouped validation selects the settings with the lowest equal-barrel MAE. Fit weights give each training barrel equal total weight where the estimator accepts weights. GP fits its likelihood per observation and uses train-only weighted input scaling. Linear and Ridge outputs below zero are set to zero, and the raw outputs remain in the predictions file. Six replay Ridge test points were clipped, all on T08. [Split manifest](results/verified/data/split_manifest.csv) · [Feature dictionary](data/feature_dictionary.csv)
- **Settings:** replay Ridge chose penalty 10 in all five folds. Replay Random Forest chose depth 3 and leaf size 2 in all five. Replay XGBoost chose depth 2 and 72 trees in four folds. The GP chose standardized length 1.6 in all five replay folds. Four chose Matérn and one chose RBF. The fixed noise grid used 0.08 or 0.20 of normalized response variance. Deep trees and large searches stayed out of the experiment. [Full grid](experiment_config.json) · [All selected settings and inner scores](results/verified/tuning.json)

Every held-out barrel has a new temperature-and-inlet pair. T08 also has an unseen temperature. All models scored the same rows, including those outside training ranges. In the separate 20 °C holdout, both warm barrels were absent from training. Replay quadratic Ridge rose to **0.503852** MAE and replay GP to **0.616637**. The corresponding 10 °C checks scored 0.159296 and 0.099361. These scores illustrate the risk of transferring across temperature. [Support flags and temperature checks](results/verified/metrics/by_barrel.csv)

GP test intervals covered 27/30 protocol points and 28/30 replay points, with mean widths of 0.864 and 0.881 nmol/kg/s. Both configurations covered only 14/23 points in the temperature stress tests. A few broad intervals can cover many points. The replay GP fit MAE of 0.057741 and test MAE of 0.244962 also show why fit error is a poor guide here. Treat the bands as model-based uncertainty within this dataset. [GP documentation](https://scikit-learn.org/stable/modules/generated/sklearn.gaussian_process.GaussianProcessRegressor.html) · [Coverage, width and interval score](results/verified/metrics/macro.csv)

## Controlled improvements

Outlet gas lowered matched Ridge MAE by **0.020272**, Random Forest by **0.030229**, XGBoost by **0.012130**, and GP by **0.071324**. It slightly raised Linear MAE. The result depends on the model and holds only for this replay comparison.

| Variant | Protocol MAE | Replay MAE |
| --- | ---: | ---: |
| Ridge with log target | 0.245665 | 0.266692 |
| GP with log target | 0.281475 | 0.266587 |
| Ridge plus cumulative gas | — | 0.242836 |
| GP plus cumulative gas | — | 0.253826 |
| Ridge plus V0 feature | — | **0.205311** |
| GP plus V0 feature | — | 0.238969 |
| Ridge with thermal clock, exploratory | 0.261945 | 0.230937 |
| Ridge with log outlet, exploratory | — | 0.263544 |

The log target used `log1p(efflux / 0.1 nmol/kg/s)` and a clipped inverse. The inverse GP center is a median-type point prediction on the original scale. The V0 feature was solved from the outlet prefix at each assay, with published rates and no target values. It improved Ridge on four barrels compared with replay Ridge alone. It still lost to V0 on T03, T05 and T08. Omitting any one barrel from the score leaves both replay Ridge and Ridge + V0 behind V0. The thermal clock and log outlet tests followed the first run, and their scores are exploratory. Each fold still chose its penalty from training barrels only. [Improvement scores](results/verified/metrics/macro.csv) · [Barrel influence](results/verified/metrics/barrel_influence.csv)

## Extra barrels and studies

- **Conditional evaluation:** I fit models on the five primary barrels and scored T01, T04 and T09 without fitting to them. There were 19 distinct observations. Replay quadratic Ridge ranged from **0.131220 to 0.131769** across all eight low/high combinations. The scenarios reuse the same fruit outcomes. The air inlet label was retained as `<0.05`; 0.05 is a numeric bound for the model, not a measured inlet.
- **Expanded protocol:** Nine barrels, 55 observations, including T07 with outlet fields blank. Quadratic Ridge scored **0.183237** over nine barrels and **0.242190** on the original five within that expanded run. The five-barrel model scored 0.240421 on those same five. The lower nine-barrel average does not show a gain on the original cases.
- **Expanded replay:** Eight barrels, 49 observations, with T07 excluded. The all-low and all-high fits each used one history per physical barrel. Quadratic Ridge scored **0.177330–0.177694** across eight. On the original five, it scored **0.205554–0.205579**, down from 0.221412 for five-barrel replay quadratic Ridge but still above V0's matched score. Only the two stated joint cases were refit. The eight mixed cases above scored frozen five-barrel models. [Extended predictions](results/verified/predictions/extended.csv) · [Conditional combinations](results/verified/metrics/conditional_mixtures.csv)
- **Eaks:** A separate protocol check held out each of seven condition curves. It used 68 digitized means and omitted flagged row 76. Ridge with penalty 10 scored **46.482 µL/kg/h**, compared with **51.871** for the training mean. The curves pool two years and lack independent harvest labels. The flow-through assay and cold histories differ from Gwanpua. Mena-Chacón's six means are endpoints and stayed outside the trajectory fits. [Eaks source](https://www.avocadosource.com/Journals/HortScience/HortSci_1983_18_PG_235-237.pdf) · [Eaks predictions](results/verified/predictions/eaks.csv)

## Files and rerun

From the workspace root, use the existing Python 3.12 environment. The extra packages were installed under `direct_ml/.deps`. If that folder is missing, install the pinned requirements in a dedicated Python environment or install the four extra packages locally with the command below. The existing project environment supplies NumPy, SciPy and Matplotlib.

```powershell
$direct = 'model/Hass Avocado ML/direct_ml'
$audit = Join-Path $env:USERPROFILE '.codex\.chatgpt-projects\g-p-69ca83933b508191876a75033a876a49\hass_audit_2026-11-08'
# One-time install if .deps is missing
.\.venv\Scripts\python.exe -m pip install --target "$direct/.deps" --no-deps scikit-learn==1.7.2 joblib==1.5.2 threadpoolctl==3.6.0 xgboost==3.1.1
.\.venv\Scripts\python.exe "$direct/src/train.py" --audit-dir $audit --run repeat --compare-with verified
.\.venv\Scripts\python.exe "$direct/tests/test_saved_run.py" --run repeat
```

Use a fresh run name. [Data builder](src/build_data.py) · [Primary observation table](results/verified/data/primary_observations.csv) · [Primary predictions](results/verified/predictions/primary.csv) · [Saved fitted models](results/verified/models) · [Three audits and run history](audits/verification.md)

## Final answers

1. **Can direct ML learn a pattern?** Yes. It beat the training mean and the simple time profile on held-out barrels.
2. **Which direct model led?** Linear regression with protocol inputs, and Ridge with replay inputs.
3. **Did a direct model beat V0?** The published V0 had the lowest primary macro MAE.
4. **What about V1 and V2?** Both scored below the direct models on macro MAE too.
5. **Did outlet gas help?** It helped most fitted families, with a small loss for Linear. This is a measured-input result.
6. **Did it learn the rise and fall?** Replay Ridge showed both in the warm barrels but missed T02's peak size and T03's timing and tail. Protocol Linear missed the two bracketed peak days.
7. **Where were the biggest errors?** T02 and T03 for the leading direct models, followed by T05.
8. **Were the gains consistent?** Replay Ridge beat protocol Ridge on all five barrels. Its gap to V0 survived every single-barrel omission from the score.
9. **Which features worked best?** Raw day and outlet with temperature and inlet for the best direct replay. The V0 feature was the best added input. The tested cumulative, thermal and compressed outlet features gave higher error than their matched Ridge controls.
10. **Which regularization worked?** Replay Ridge selected the strongest tested penalty in all five folds. The smaller fit-to-test gap than the trees or GP was paired with lower test MAE.
11. **Direct ML or mechanism?** Use V0 as the benchmark for replay. The direct models are useful controls for what the measured inputs can explain in this harvest.
12. **Could a hybrid help?** The V0 feature improved a direct fit. The current hybrid results give no evidence of a gain over both approaches.
13. **What limits the claim?** One harvest, few barrels, digitized readings and held-out treatment combinations. Replay can use a gas signal influenced by the fruit. V3 and the V4 residual GP remain separate research ideas.
14. **What should run next with the existing data?** Stress-test the expanded replay Ridge by holding out a whole temperature. Fix both outlet scenarios up front and compare V0 on the same eligible observations from the original five barrels. That would test whether the matched-case gain from more barrels carries across temperature.
