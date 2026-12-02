# V3 specification and blind-harvest test

**Status: design only.** The current records cannot test baseline-informed starting maturity. A raw dataset could change that if it links pre-dose traits, later efflux, chamber forcing and harvest IDs. The proposed model stays separate from V0–V2.

## What the starting fraction means

In the Hass equations, `f` is a hidden state that tracks progress through the climacteric transition. Its start, `f₀`, lies between 0 and 1. The paper reports an estimate of 0.24 with an estimate SD of 0.08. That SD describes fit uncertainty. It does not measure variation across harvests or barrels. In the equations below, `C` is the gas inside fruit and `G` is the gas outside it. Rates are per day. The eight-state system keeps its other branches for firmness and hue. [Gwanpua et al., Eqs. 1–4 and Table 2](https://doi.org/10.1016/j.postharvbio.2017.10.002)

```text
df/dt = k_clim(T) × C/(K_m + C) × f × (1 − f),    f(0) = f₀
dC/dt = V_max × df/dt − k_diff(T) × (C − G)
q(t)  = k_diff(T) × C(t) × 10⁹ / (86,400 × fruit density)
```

The last line is the paper's jar-efflux approximation. At a fixed diffusion rate, a measured pre-dose efflux can anchor `C₀` through this map. It has no direct term in `f₀`. An early slope carries more information, but it combines `V_max`, `k_clim`, the gas terms, and `f₀(1 − f₀)`. Even that product can agree for two starting fractions on opposite sides of 0.5. For a given internal gas history, `logit(f(t))` equals `logit(f₀)` plus the time integral of `k_clim(T) × C/(K_m + C)`. In the actual model `C` and `f` also affect each other. A change in starting fraction, rate, or early gas can therefore shift a curve in similar ways. The time series and the baseline data have to separate them.

| Measured trait | How it can inform a start | What the equation says |
| --- | --- | --- |
| Pre-dose ethylene efflux | Anchors `C₀` if the assay has low-range sensitivity and a fixed diffusion rate. A relation with `f₀` would need a separate test. | `q(0)` depends on `C₀` and diffusion. It cannot identify `f₀` from one reading. |
| Initial firmness | Use a repeatable pre-dose barrel mean as the first proposed predictor. Test for enough spread in the pilot. | `F₀` starts the separate firmness branch. No equation maps `F₀` to `f₀`. Firm fruit at harvest can show little separation across lots. |
| Dry matter | Records a harvest-maturity trait. Use a matched companion mean or validated rapid reading. It can be tested as a separate predictor on development harvests. | There is no dry-matter term in the eight states. A dry-matter percentage has no known conversion to `f₀`. |
| Skin color | May track part of ripening. Store a fixed-site instrumental hue and test it apart from firmness. | `Hue₀` is another start value. The color and softening responses can separate. |
| Size and mass | Fix loading, headspace and assay normalization. Treat size as a possible source of sampling bias. | Mass enters the assay and chamber calculations. It has no direct `f₀` mapping. |
| Harvest maturity and prior storage | Record orchard, date, time since pick and prior gas and temperature. Test transport or storage effects with known histories. | The previous environment can change `C` and `f` before assignment. A harvest label alone cannot separate that history from a rate change or a batch effect. |

The original study used one harvest. Its common ethylene seed, the quality-start estimates and the grouped plot means lack the barrel-specific links needed here. The public studies support measuring these traits. They do not give a universal map from a baseline trait to `f₀`. [Gwanpua et al., §§2, 3.2 and 4.4](https://doi.org/10.1016/j.postharvbio.2017.10.002) · [Hernández et al., harvest traits and softening](https://doi.org/10.1016/j.postharvbio.2020.111457) · [Hass dry-matter study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10490472/) · [Arancibia-Guerra et al., color and softening](https://doi.org/10.1016/j.postharvbio.2025.113787)

### Identifiability gate

Step 4's sensitivity check varied the start and two rates near the fitted model. The full curves gave local rank three, while the first two response days gave at most rank two for those three directions. These tests used measured outlet histories and the first assays were already after dose onset. They do not establish that a start can be recovered at issue time. On T03 a change from 0.24 to 0.30 reduced V1 MAE from 0.281501 to 0.219113 nmol/kg/s, yet the day-4 high was still about 0.52 nmol/kg/s too low. This is a sensitivity check with the other terms fixed. The effect of a higher start also varied by barrel. [Step 4 sensitivity](../step_4/verified/input_sensitivity.csv) · [Local ranks](../step_4/verified/verification.json)

On development harvests, check slopes for the start, `C₀`, capacity and ripening rate at the planned assay times. Check whether the start estimate moves when early forcing or assay error changes within measured limits. Profile the shared start and baseline slope with the other allowed terms re-estimated in each profile. Require interior, practically bounded estimates and consistent directions across harvests. Repeat with plausible rate and seed choices. If a broad set of starts and rates fits equally well, fix rates using independent evidence, improve sampling, or stop. Do not use a strong prior or fixed rate to claim that the data measured the start. [Raue et al., profile likelihood](https://doi.org/10.1093/bioinformatics/btp358)

## Models to compare later

Let `h` be a harvest, `b` a barrel, and `z[h,b]` one baseline trait measured before dose and available at issue. Begin with negative standardized mean pre-dose firmness if the handling and reliability gates pass. Fit its center and scale on development training harvests within each split. A dry-matter version is a separate candidate and needs its own issue-time check. Freeze the trait and its sign convention before blind scoring. Never select a trait from the blind residuals.

| Model | Initial fraction |
| --- | --- |
| V0 | `f₀ = 0.24` with the published mechanism and starts. |
| V1 | `f₀ = 0.24` with the one-rate recalibration family. For each development split, refit capacity on its training harvests. Keep the earlier saved V1 as an archival benchmark. |
| V3A | `f₀ = sigmoid(α)` for every barrel. Fit one common start on training harvests. |
| V3B | `f₀[h,b] = sigmoid(α + β z[h,b])`. Fit the common level and one trait slope. |
| V3C | `f₀[h,b] = sigmoid(α + β z[h,b] + u[h] + v[h,b])`. Let `u` and `v` be centered normal harvest and barrel effects. Give their spreads fixed or tightly constrained ranges from development data. Fit both spreads only with enough independent data to separate them. |

The sigmoid keeps each fraction inside 0 and 1. Fit start terms through the efflux observation model on training outcomes. Weight harvests, doses and barrels as in the score. Set the loss and assay scale from the development data or independent lab checks. Use the same kinetic terms for V3A and V3B. Start with the Table 2 rates fixed. In a separate sensitivity check, use the capacity-only V1 family and profile the start and capacity together. Keep all eight right-hand sides and the observation map shared.

Run a seed-matched control when using measured baseline efflux to anchor `C₀`. Give fixed-start, shared-start and trait-informed variants that same measurement and seed rule. Keep the original V0 and V1 scores as named comparisons. This separates the value of measuring internal gas at the start from the value of a varying `f₀`. Exclude the baseline assay from the scored outcomes for all models. For a new harvest, integrate over unknown harvest and barrel effects in V3C. Average the resulting **predicted curves**, since the equations are nonlinear. Do not estimate test effects from later target values. A fit to the whole test curve is allowed only in a separate, labeled oracle check after scoring. It cannot select the model, alter the result, or count toward the go gate.

## Two tasks with separate issue rules

| Task | Inputs | Test |
| --- | --- | --- |
| Measured-input replay | Valid pre-dose traits plus actual temperature and measured outlet gas through the scored window. | Can the initial-state model improve the response when exposure is known? Hold the gas history and sampling map fixed across models. |
| Prospective forecast at barrel assignment | Pre-issue traits, seed, chamber start, planned inlet, flow, free volume, fruit loading, temperature and known scheduled changes. | Can the model predict later efflux with only that information? Compare with the same inputs for each model. Use later outlet gas to check chamber predictions after scoring. |

For a forecast with a well-mixed chamber, use the paper's chamber balance as an added chamber state. With `U` the inlet concentration, `Q` the volume flow per day, `V` the free gas volume and `v_i` each fruit's volume, the balance is `dG/dt = (Q/V)(U − G) + Σ[v_i k_diff(T)(C_i − G)]/V`. With one representative fruit state, the sum becomes `n × v_fruit × k_diff(T) × (C − G)`. Gas stays in mol/m³ and flow in m³/day. Use the same exchange flux with the opposite sign in the fruit balance. Check gas mass balance, zero-fruit flushing and unit conversions. Confirm mixing, loading and disturbance rules in the pilot. Future measured outlet, actual post-issue temperatures or removals, and late assay results are outside the protocol-only forecast input. Check that altering those future fields leaves forecast outputs identical. If the chamber model fails its pilot checks, keep the replay result and mark the forecast as unsupported. [Gwanpua et al., Eq. 14](https://doi.org/10.1016/j.postharvbio.2017.10.002)

## Blind-harvest plan and go/no-go rule

1. **Verify access and design.** Require at least one reliable pre-dose maturity trait with verified barrel IDs and a result available by issue. Confirm treatment balance, complete outlet traces for replay, independent harvest IDs, and a shared assay window. Log the repeatability and the fraction of cases with usable inputs. Keep synthetic observations out of validation.
2. **Test on development harvests.** Hold out one whole harvest at a time. Keep its fruit, barrel means, transforms, start estimates and model tuning outside training. Require the baseline effect to recur across harvests and doses, with plausible estimates and an identifiable start under the planned rate and seed checks. Require a gain over V3A as well as the best of V0/V1 on the development task. Use V3C only if its added terms improve those checks without weak or boundary variance estimates.
3. **Set the practical margin.** Before the blind harvest is opened, record a minimum useful MAE gain in nmol/kg/s tied to the intended use. Compare it with the assay and sampling resolution from the pilot. Use the larger of the practical margin and a pilot resolution bound. For the latter, estimate the 95th percentile of absolute changes in the paired MAE gain when compatible repeat assays or matched fruit-panel means are used, with the same fixed model predictions. Preserve barrel and harvest grouping in resampling. Record the actual numeric margin after the pilot. With no credible precision estimate or use threshold, the confirmatory gate stays closed.
4. **Freeze and score.** A data custodian keeps one whole harvest blind, including post-dose outlets, responses, and summaries that reveal them. Timestamp and hash the eligible cases, feature and seed rules, model equations, parameters, preprocessing, missingness rules, support criteria, sample grid, metrics and margin. For forecasting, save predictions before any later data are released. For replay, the custodian can release only the outlet and temperature history needed by the frozen model. Save predictions before seeing efflux. Use the same observation IDs and windows for every model. Flag solver or input failures and report coverage for each model.
5. **Read the scores.** Define gain as comparator MAE minus candidate MAE. Give each barrel equal weight within dose, each dose equal weight within harvest and each independent harvest equal weight across harvests. Report paired differences per barrel, dose and harvest, along with bias, RMSE and support. Compare peak day and height on the common grid where the observed peak is bracketed. Report paired peak coverage counts. If a model produces predictive intervals, use interval coverage, width and a proper interval score for future measured means. Use harvest-level uncertainty when enough independent harvests exist. For one blind harvest, a barrel-based interval can describe that lot only.
6. **Decide.** A blind feasibility pass requires the gain to clear the frozen margin against both the selected fixed-start comparator and V3A, without material loss in either dose or loss of coverage or physical validity. Apply the rule separately to replay and forecast. A broad transfer claim needs more independent blind harvests and a lower uncertainty bound above the margin. Failure of the baseline, identifiability, design, or leakage check means stop and seek better data. A favorable result on T03, a same-harvest fit, or a curve-aligned oracle cannot pass the gate.

V4 stays deferred until new independent barrels show the same nonlinear residual pattern after the simpler model and input checks. No V3 or V4 fit was run for this step.
