# Hass avocado: final research findings

**The machine-learning models did not beat the original mechanism on the primary benchmark.** Absolute prediction performed better than normalized shape learning. Simulation-assisted Ridge improved on its matched ML baseline, but a simpler, training-only capacity recalibration gave the lowest primary mean absolute error. That last result has clear limits: it worsened T03, increased large errors, and failed the warm-temperature transfer check.

All work was executed locally in this new experiment folder. The original avocado and tomato notebooks, V0/V1/V2 implementations, WT generators, chamber histories, source datasets and earlier scientific text remain unchanged. Hash checks cover **1,582 protected files**.

## Evidence and workflow

The primary benchmark preserves **30 Figure 3 means in five barrels from one harvest**: T02/T03 at 20 °C, T05/T06 at 10 °C and T08 at 5 °C. The original days, native nmol/kg/s values and source IDs remain intact. Figure 3 reports five measurements per mean and standard-error bars; these are not 150 independent training examples. The jar assay measures efflux, including possible effects of supplied ethylene, rather than endogenous biosynthesis alone.

The loader reconciles all 140 audited Hass records with the existing project master. The other Gwanpua groups retain their exposure qualifications; incomplete T07 does not enter full measured-input replay. Previously viewed Figure 8B groups do not become fresh external validation. Mena-Chacón endpoints are not full trajectories. A separate Eaks experiment uses 68 retained observations in seven pooled condition curves, keeps its native µL/kg/h units and does not pool them with Gwanpua.

The pipeline splits real barrels first, fits preprocessing on training rows, generates parent-linked training copies, limits each parent's weight, selects settings through inner barrel holdouts, then predicts the original outer test observations. Protocol prediction uses day, temperature and nominal dose. Replay also uses gas readings available by each assay. It is not prospective forecasting. Training data and `synthetic_data` remain available as Python row dictionaries; a generated CSV is not required for fitting.

The Mehreen guide motivates Gaussian augmentation and leakage controls, but its input-feature noise differs from this project's target noise. Wendering and Nikoloski motivate constrained simulations, simple learners and coverage checks. Neither source establishes the chosen fruit-specific noise or timing ranges. The original Gwanpua equations remain in the verified eight-state solver. [Source decisions](audits/research_notes.md) and the [independent figure check](audits/source_visual_check/REVIEW.md) record the evidence and limits.

## Main comparisons

These are equal-barrel mean absolute errors in **nmol/kg/s**, on the same thirty unaugmented real observations. Lower is better. The rows below are fixed experimental arms; separately saved selection policies choose methods using inner training errors.

| Model or refinement | Protocol | Replay |
|---|---:|---:|
| Absolute Linear, real only | 0.231230 | 0.233569 |
| Absolute Ridge, real only | 0.240471 | 0.220200 |
| Absolute quadratic Ridge, real only | 0.240421 | 0.221412 |
| Absolute XGBoost, real only | 0.289951 | 0.277821 |
| Absolute weighted Gaussian Process, real only | 0.314677 | 0.241758 |
| Global scaling of quadratic Ridge | 0.240421 | 0.221412 |
| Shape + predicted amplitude, real only | 0.294170 | 0.285374 |
| Thermal shape + predicted amplitude, real only | 0.288936 | 0.273251 |
| Shape + broader nested amplitude search | 0.296335 | 0.335978 |
| Shape + physical-error training weights | 0.277377 | 0.254816 |
| Absolute thermal-time Ridge, real only | 0.261945 | 0.230937 |
| Absolute time-interaction Ridge, real only | 0.274447 | 0.253717 |

Global normalization reverses exactly for the corresponding Ridge model. Genuine shape learning has a harder problem: it must predict the new barrel's amplitude from only three or four training groups. Training-window maxima in cool barrels are not established biological peaks. Using the hidden test maximum would conceal this difficulty and was prohibited throughout.

Changing the shape loss weights helps, but does not close the gap to absolute prediction. The squared-scale weighting cancels the division in training squared errors; it does not remove uncertainty in the separately predicted deployment amplitude. A larger amplitude search and extra time terms did not improve the real-only results. These controlled negative findings are preserved rather than discarded.

## What augmentation changed

| Replay model | Real only | Gaussian 5%, eight copies | Amplitude copies | Mechanistic copies |
|---|---:|---:|---:|---:|
| Absolute quadratic Ridge | 0.221412 | 0.221126 | 0.221412 | 0.218319 |
| Shape + predicted amplitude | 0.285374 | 0.285533 | 0.285374 | 0.306663 |
| Ridge with published causal-mechanism feature | 0.205311 | 0.205044 | 0.205311 | 0.187671 |
| Ridge with training-fitted capacity feature | 0.200492 | 0.200214 | Not tested | 0.182709 |

With squared-error fitting, copies at unchanged inputs reduce to their weighted mean target. Symmetric amplitude changes therefore cancel. Eight 5% Gaussian copies at 50% synthetic weight shift that mean by about **0.884% standard deviation**. They do not add input coverage. All 35 unchanged-copy family/approach controls reproduced real-only predictions within 1.56e-15; 1,450 full-versus-compressed fits also agreed numerically.

Noise gains were not stable across seeds. Protocol Linear with 5% noise ranged **0.229554–0.232323**, spanning its real-only 0.231230. Replay Ridge ranged **0.218903–0.220921**, spanning 0.220200. Timing changes were small and remained restricted to supported warm protocol curves. Replay timing was rejected because shifted times lacked paired chamber measurements.

Simulation copies helped a matched ML arm, partly by blending measured targets with the simulator's targets. Simulator fidelity was scored separately from real accuracy. The best primary-benchmark ML score, **0.182709**, still trails historical V0 **0.165689**, V1 **0.171208** and V2 **0.172769**. Those historical references use full-history replay; unchanged V0 with the new models' causal gas prefix scores **0.169642**. The ML conclusion holds against that matched-input reference too.

## A narrower mechanistic improvement, with tradeoffs

Only ethylene-production capacity was recalibrated, using real training outcomes and the same verified equations. Each inner split recalibrated again, excluding its validation barrel. Other published terms stayed fixed. The tested bounds were 0.5–2 times published capacity; outer fitted multipliers were about **0.881–0.902**. All published terms and bounds remain source-informed assumptions from the same study, not independent prior validation.

| Causal measured-input mechanism | Mean absolute error | Root mean squared error | Signed bias |
|---|---:|---:|---:|
| Published parameters | 0.169642 | 0.209199 | −0.056275 |
| Capacity fitted on training barrels | **0.160794** | 0.215233 | −0.106141 |

Capacity fitting lowers the primary error on four barrels but raises T03 from **0.233572 to 0.296273**. Removing any single barrel from the paired score retains a gain, though its smallest remaining mean gain is only 0.001156. With fixed predictions, the gain also survives the audited graph-reading bounds: the paired error change lies between **−0.010252 and −0.007531**. This is a deterministic reading-sensitivity calculation, not a confidence interval or measurement-error refit.

Whole-temperature holdouts expose a failure: fitting capacity improves the 5 and 10 °C checks, but worsens the 20 °C holdout from **0.336989 to 0.355627**. It also increases root mean squared error and underprediction in the primary benchmark. The lower mean absolute error is therefore an exploratory, metric-specific gain—not proof of better peak recovery or new-harvest transfer. The original V0 remains intact.

The numerical checks inspected **750 training-objective levels across 15 subsets** and found no sampled objective below the fitted minimum. A separate Radau solve reused the same eight equations and initial states for 180 published, fitted and teacher cases. Its largest difference from LSODA was **5.59e-8 nmol/kg/s**. Numerical integration error is therefore much smaller than the audited reading tolerances in these cases. Sampled five-percent training-loss ranges remain descriptive sensitivities, not confidence intervals.

## Adding compatible real protocol data

The other four Figure 3 barrels contribute **25 real observations**. Their missing or qualified chamber histories block full replay, but their verified treatment labels support protocol-only learning. A separate comparison therefore trained with either the five primary barrels or all nine treatment barrels, holding each primary test barrel out. Air controls were represented as a category; the `<0.05 µL/L` limit was never treated as an exact measured gas concentration.

| Real-only categorical protocol model | Five-barrel pool: primary test | Nine-barrel pool: primary test | Nine-barrel pool: full matrix test |
|---|---:|---:|---:|
| Linear | 0.231230 | 0.239592 | 0.179634 |
| Quadratic Ridge | 0.245293 | 0.251266 | 0.187571 |
| XGBoost | 0.289951 | 0.258310 | 0.204753 |
| Weighted Gaussian Process | 0.319325 | 0.291346 | 0.211678 |

The first two columns score the same **30 primary observations**. The last column scores **55 observations in nine treatment barrels**, including low-emission controls. Its lower average does not establish improvement on the primary benchmark. Primary, added-only and full-matrix scores remain separate in the exports. Categorical encoding changes Ridge regularization and Gaussian Process distances, so its five-barrel controls are the matched comparison, not the earlier numeric-dose variants.

Extra real data helped XGBoost and Gaussian Process on the primary rows, while worsening Linear and quadratic Ridge. Forty-eight new outer fits completed the four added barrel holdouts; sixty identical primary-fold models were reused. None of these groups supplies a new harvest or an untouched external test. No new measured chamber values were invented.

## Verification and saved outputs

Three executed core audit cycles preceded the complete final benchmark. They checked sources and weights; normalization, reconstruction and hidden targets; then independent saved predictions and scientific claims. The full run was repeated with seven scientific tables byte-identical. Subsequent refinements received separate saved-model, matched-control, source and hidden-target tests. The aggregate verifier reopened **2,894 current fitted ML models**; the full-matrix verifier checked 108 models, including **48 additional unique fits**. Thus **2,942 distinct current ML fits** were reopened and their saved results checked. These counts describe computation, not biological sample size.

The primary run stores **10,080 synthetic outer-training rows** and **500 split manifests**. The separate Eaks run stores 10,608 rows across folds and arms. Its best fixed absolute Gaussian Process scores 38.5283 µL/kg/h, versus 39.2115 for shape learning; the inner selection policies show design dependence. Neither that result nor Eaks' pooled condition curves establish external validation of Gwanpua fits.

Development failures included scalar export/support flags, an algebraic control entering shape selection, stale audit gates, a plot legend overlap, a missing reference-row field in the first capacity export and text-valued CSV rows entering the first full-matrix scorer. Each was corrected and the affected work rerun. Shared row formatting now constructs reference and reused-model predictions with the correct types. The failed checkpoints are retained; `capacity_verified`, `protocol_verified` and `full_protocol_verified` are the complete current supplementary runs. The original scientific files were never repaired or overwritten as part of this sprint.

- [Run commands and access to data/models](README.md)
- [Final aggregate verification](audits/final_verification.json)
- [Core audit cycles](audits/cycle_3.md)
- [Original benchmark tables](results/verified/approach_comparison.csv)
- [Capacity comparison](results/capacity_verified/macro.csv)
- [Qualified-data extension](results/protocol_verified/verification.json) and [separate 55-observation verification](results/full_protocol_verified/verification.json)
- [Capacity objective and independent solver checks](results/capacity_numerical_checks/verification.json)
- [Six core figures](figures/verified/CAPTIONS.md) and [three refinement figures](figures/refinements/CAPTIONS.md)

Large additional searches on these reused groups are not justified. The next useful evidence is individual-fruit data from independent harvests, initial maturity measured before treatment, matched jar assays and measured chamber histories. Fitted initial hue values recovered from complete curves would not replace prospective maturity measurements. Until new data arrive, retain the mechanism as the main reference, treat the capacity result as a controlled research option, and keep the ML pipeline for testing genuinely new data.

Actual task timing and the final local execution state are recorded in `EXECUTION_SUMMARY.json`; they are reported without claiming a three- or six-hour duration that did not occur.
