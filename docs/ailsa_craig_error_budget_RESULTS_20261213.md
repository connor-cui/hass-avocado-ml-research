# Ailsa Craig: which part of the model fails? Error budget, capacity term and warm task (13 Dec, dev only)

AI-written (Claude), 2026-12-13 21:30. Development data only (six-lab set T22, which contains the test-A labs BTI and
HZAU; numbers are also given for the 4 original development labs). Every analysis was declared in
`docs/ailsa_craig_deviations_log.md` before it ran (rows 19:15, 19:50, 20:15, 20:30, 21:00; results 19:40, 20:05,
20:45, 21:15). Oracle rungs fit one or two numbers to the held-out curve itself, so they are bounds, not forecasts.
No test-A score was recomputed; test B and test C were not touched.

## 1. Error budget of the cold-start forecast (base model)

| Rung (lab-mean series log-RMSE) | 6 labs | 4 original labs |
|---|---|---|
| R0 official cold forecast | 0.885 | 1.034 |
| R1 + oracle onset (series' own best f0) | 0.620 | 0.645 |
| R1b + oracle level only | 0.507 | 0.561 |
| R2 + oracle onset and level | 0.384 | 0.400 |
| R3 in-sample rates, oracle onset and level (structural floor) | 0.379 | 0.392 |

Attribution, onset first:

| Source | 6 labs | 4 original labs |
|---|---|---|
| Onset timing | 30 % | 38 % |
| Laboratory level | 27 % | 24 % |
| Kinetics transfer between laboratories | 1 % | 1 % |
| Structural floor | 43 % | 38 % |

With level attributed first, level is 43 % and onset 14 %.

**Control.** Is the 1 % kinetics share real transfer, or are the rates simply unidentifiable? Perturbing the rates
raises R2 sharply: kclim_ref x0.5 0.697, x2 0.590; Vmax x0.5 0.684; Km_clim x2 0.674. Two perturbations improve it
slightly (Vmax x2 0.375, Km_clim x0.5 0.372), both along the known Vmax-Km_clim ridge that lowers the take-off
threshold. So the rates matter, and rates fitted without a laboratory serve it as well as rates fitted with it.

**Reading.** The transferred kinetics are not the failing part. The cold forecast fails on three things:
- when ripening starts (onset);
- each laboratory's overall ethylene level, which the shape score ignores by design;
- a structural floor consistent with the analytical symmetric-peak limit.

## 2. Structural floor by shape variant (R3)

| Variant | 6 labs | 4 original labs |
|---|---|---|
| base | 0.379 | 0.392 |
| (1-f)^m (anticap) | 0.379 | 0.393 |
| (f(1-f))^m (sym) | 0.369 | 0.376 |
| f^m with Km fixed | 0.410 | 0.453 |
| **f^m capacity (cap)** | **0.257** | **0.278** |

Cap's fold rates reach R2 0.269 (0.294 on the 4 original labs), so its rates transfer too.

Cap's full budget: R0 0.913, R1 0.482, R1b 0.482, R2 0.269, R3 0.257. With a known onset it clearly beats base (0.482
vs 0.620). Its cold forecast loses only through the onset rule: cold-onset error is 0.43 for cap against 0.27 for
base, plausibly because production proportional to f^m amplifies f0 errors.

## 3. Warm task: two early readings set the onset

Same rule for both models, copied from evaluate_ac fix 15; score is the RMS log error on readings 3 onward.

| Lab | base | cap | template, CV prior (step 3) |
|---|---|---|---|
| BTI* | 0.927 | 0.484 | 0.371 |
| GAM20 | 1.057 | 0.958 | 0.953 |
| HZAU* | 0.931 | 0.836 | 0.971 |
| MA16 | 0.825 | 0.554 | 0.396 |
| SAL07 | 1.203 | 0.682 | 0.492 |
| mean | 0.988 | **0.703** | 0.637 |

\* Test-A lab (post hoc there).

- Cap beats base by 0.285 (29 %) and is better in 5/5 labs.
- The template still leads on the mean; cap beats it in 1/5 labs.
- The base column reproduces the official step-3 warm scores within 0.03 per lab.

**Correction (22:05, same-readings comparison).** Scored on the same readings, the warm forecasts are worse than the
cold forecasts in 4/5 labs for both models (cold on readings 3 onward: base 0.831, cap 0.802; warm: base 0.988, cap
0.703; only SAL07 improves). One reading gives the same mixed picture (cap 0.594 vs its cold 0.838 on readings 2
onward, but only 3/6 labs improve). So the early readings mislead the onset rather than measure it. The comparison
between variants under the warm rule stands, but the warm rule itself hurts. Likely mechanism (a hypothesis): the
model's pre-climacteric ethylene is too high, so low early readings push the onset late. This also explains the
template's warm lead.

## What this means for the model and the paper

1. **The kinetic core transfers.** The case for reusing a mechanistic model across laboratories is about its rates,
   and here the rates carry over.
2. **Onset is the binding constraint.** For every variant, the limit is predicting onset from literature data, which
   lack a harvest-maturity covariate. The Micro-Tom arm reached the same conclusion independently: with each method's
   onset known, it draws with SITAR. A maturity covariate is the practical fix. Early readings help only once the pre-climacteric level is modelled correctly.
3. **The capacity term is worth a declared test.** It fixes about a third of the structural floor and wins with an
   oracle onset. Early readings do not yet supply that onset, because the model's pre-climacteric level is wrong. It belongs as a declared secondary in a future locked test, not in test B's frozen primary.
4. **Caveats.**
   - The capacity variant was chosen after an in-sample shape check.
   - Two of the six labs are the test-A labs.
   - The floor includes digitisation noise.
   - With 5-6 labs, none of this is significance-tested.

Not in abstract A v5.1, by decision (see `docs/model_it_abstract_A_v5_DRAFT.md`, "v5.2 considered"). It goes to the talk and full paper.

**Note (13 Dec, 23:45).** The onset report's recommendation 2, "average the cold forecast over the onset spread", is
already how the official v2 cold rule works: `fixes_cold_official.py` averages one simulation per training-fold gap,
weighted by lab, in log space. So cap's cold loss (0.913) already includes that averaging, and no separate test was run.
The remaining onset fix needs new information about each curve: harvest maturity measured in test C.

## 4. Clean four-lab repeat (no test-A series in any fit)

Repeated on the primary development set only (9 series; CAN09, GAM20, MA16, SAL07; 3 training labs per fold).

| Rung | 4 dev labs |
|---|---|
| R0 cold | 1.127 |
| R1 + oracle onset | 0.699 |
| R1b + oracle level | 0.581 |
| R2 + oracle onset and level | 0.495 |
| R3 in-sample rates (floor) | 0.389 |

Attribution: onset 38 %, level 18 %, kinetics transfer 9 %, floor 35 %.

The kinetics share is 9 % here, against 1 % in the six-lab set. Nearly all of it comes from MA16, the only 25 °C lab:
holding it out leaves only 20 °C labs for training (R2 0.804 vs R3 0.465). In the three 20 °C labs the fold rates
come close to the in-sample rates (0.118/0.110, 0.429/0.383, 0.628/0.599). So the rates carry over between labs at the
same temperature, and carrying them to an unseen temperature costs more. The six-lab "1 %" partly reflects having
more training labs and temperatures, test-A labs included. Use the four-lab numbers whenever provenance matters.
