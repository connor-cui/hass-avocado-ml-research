# Bug-fix audit: Ailsa Craig fit before vs after the section-A fixes (2026-12-03)

Scope: the 12 bugs in `method_critique.md` section A were fixed in code, then all four
variants were refitted and every validation step was re-run overnight (finished 01:02 on
2026-12-03). **No section B/C method changes were applied, and locked
test sets A and B are still unscored.** Old outputs are kept in `pre_bugfix/`. Current outputs
are in this folder.

Metric: log(y+0.1) RMSE, averaged per series, then per lab, with all 8 development labs weighted
equally. Lower is better.

## 1. Headline: leave-one-lab-out prediction

| Model | Warm, old | Warm, **new** | Cold, old | Cold, **new** |
|---|---|---|---|---|
| Gwanpua (`qss_k15`) | 0.763 | **0.770** | 1.624 | **0.914** |
| + extension "ripe" | 0.806 | **0.635** | 0.941 | **0.752** |
| + extension "tail" | 0.923 | **0.688** | 1.587 | **0.929** |
| Gwanpua, Ea free | 0.794 | 0.797 | 1.369 | 0.957 |
| Gwanpua + stacking with template | 0.536 | 0.536 | 1.009 | 0.906 |
| Gwanpua + residual kernel ridge | 0.599 | 0.606 | 0.905 | 0.832 |
| Control: stacking with naive (new, bug 4) | - | 0.763 | - | 0.777 |
| Control: kernel ridge, lab-block shuffle (bug 4) | 0.783 (point shuffle) | 0.735 | 1.769 (point shuffle) | 0.941 |
| Naive (unchanged) | 1.323 | 1.323 | 0.883 | 0.883 |
| Empirical template (unchanged) | 0.562 | 0.562 | 0.953 | 0.953 |

- **Cold start error nearly halved (1.62 to 0.91).** The bug was in how each new lab's starting
  ripeness was guessed (bug 1: pooled f0 ignored temperature and the take-off threshold). The
  largest per-lab gains were SAL07 (4.08 to 1.35), CAN09 (2.26 to 1.09) and GAM20 (1.60 to 0.60).
- Warm start for the base model is unchanged (0.763 to 0.770). That task depends on the first two
  points, not on the pooled guess.
- The two extensions improved the most. They were hurt by every bug at once: the wrong starting
  ethylene for "ripe" (bug 2), sub-threshold warm-start fits (bug 5), and folds seeded from the
  full-data fit (bug 8).

## 2. Which audit conclusions changed

| Earlier conclusion (`stage3_audit.md` / `stage4_audit.md`) | Now | Status |
|---|---|---|
| Cold start: mechanistic is the worst model (1.62 vs naive 0.88) | 0.914 vs naive 0.883 vs template 0.953. A statistical tie (sign-flip p = 0.68 vs naive) | **CHANGED**: no longer worst, still not better than naive |
| Extension "ripe" fails: LI20 worse by 0.665 (no-harm rule) | LI20 now improves (0.741 to 0.308). Ripe is the **best cold-start model overall** (0.752) and the best mechanistic warm model (0.635). Under the rule it still fails both tasks: CI includes 0, and YOK09 is worse by 0.405 warm and 0.328 cold, beyond the 3x margin | **CHANGED**: strongest candidate, but not passed |
| Extension "tail" fails: better in sample, worse out of lab (overfit) | Warm **passes the rule narrowly**: +0.082 vs a required 0.077, CI 0.009 to 0.148, 7/8 labs, worst lab -0.121. Cold gives no gain | **CHANGED**: the overfitting verdict was a bug artefact (bug 8) |
| Stacking, warm: WORKS | Still WORKS (+0.233, CI 0.063 to 0.431, 6/8). It also now beats its new control (0.536 vs 0.763) | Unchanged, now control-checked |
| Kernel ridge, cold: WORKS vs Gwanpua (+0.719) | +0.082, below the required 0.091, 5/8 labs. **Fails** | **CHANGED**: the old gain only repaired the broken cold-start bug |
| Kernel ridge, warm: promising, unconfirmed | Same (+0.164, CI -0.027 to 0.324) | Unchanged |
| Shuffled control gives no gain, so ML gains are not pipeline artefacts | The proper lab-block control (bug 4) gives some gains on single labs (SAL07 warm 0.84). On average it is still worse than the real model in both tasks | Unchanged in direction, now with a valid control |
| "For a brand-new lab, nothing beats the naive constant" | Extension "ripe" beats naive cold (0.752 vs 0.883), but not under the decision rule. The base model ties naive | **WEAKENED** |
| Ea is not identifiable; keep 59 kJ/mol | Free Ea is now 32 kJ/mol (was 37). Out of lab it is worse than fixed in both tasks (warm 0.797 vs 0.770, cold 0.957 vs 0.914) | Unchanged |
| Symmetric peak is the main structural limit | Both one-parameter fixes for the slow decline now help out of lab (tail warm, ripe both) | Unchanged in substance, better supported |

## 3. Fit and parameter estimates (`qss_k15`)

| Quantity | Old | New |
|---|---|---|
| Vmax (mol m-3) | 0.100 | 0.104 |
| kclim_ref (d-1, 283 K) | 0.174 | 0.173 |
| Km_clim (mol m-3) | 3.8e-4 | 4.0e-4 |
| Residual sigma (log scale) | 0.454 (1 round) | 0.471 (converged in 2 rounds, bug 10) |
| Random starts reaching the best fit | 12 (incumbent counted as a start) | 47/100 random starts (bug 9) |
| LOLO fold range, Vmax | 0.089 to 0.113 | 0.093 to 0.115 |
| LOLO fold range, kclim_ref | 0.165 to 0.187 | 0.161 to 0.185 |

The cost values are not comparable between old and new because the error floor changed
(bug 11). The parameter estimates themselves barely moved, so the full-data fit was sound. The
bugs were in the validation and the extensions.

Fitted starting ripeness still orders correctly with harvest stage: GAM20 MG 0.17 < BR 0.20 <
EO 0.21, and MA16 MG1 0.11 < MG2 0.15 < MG3 0.17.

### Uncertainty (bug 6)

| Parameter | Old 95% profile CI | New 95% profile CI | New lab bootstrap 2.5-97.5% (30 resamples) |
|---|---|---|---|
| Vmax | 0.061 to 0.165 | 0.060 to 0.205 | 0.083 to 0.128 |
| kclim_ref | 0.105 to 0.174 (**broken**: upper limit = estimate) | 0.097 to 0.289 | 0.145 to 0.208 |
| Km_clim | 5.1e-5 to 1.7e-3 | 3.6e-5 to 1.3e-3 | 3.2e-4 to 5.4e-4 |
| kclim at 25 C (d-1) | - | - | 0.52 to 0.74 |
| theta = kdiff*Km/Vmax at 25 C | - | - | 0.047 to 0.079 |

- The old kclim upper limit was a grid artefact. The new profile closes on both sides for all
  three parameters. Km_clim on its own is still only weakly identified (a range of about 37 times).
- The lab bootstrap is much narrower than the profile. With only 8 labs and 30 resamples it is
  likely too optimistic. **Report the profile intervals as the primary uncertainty.**

## 4. Caveat: small-sample significance (informational, not the pre-set rule)

The rule's bootstrap CI with 8 labs is optimistic (critique section B). An exact two-sided
sign-flip test on the 8 per-lab differences gives the following. The smallest possible p-value
is 0.008.

| Comparison | Warm p | Cold p |
|---|---|---|
| Extension ripe vs Gwanpua | 0.250 | 0.164 |
| Extension tail vs Gwanpua | 0.078 | 0.633 |
| Stacking vs Gwanpua | **0.047** | 0.984 |
| Kernel ridge vs Gwanpua | 0.133 | 0.094 |
| Gwanpua vs naive | **0.008** | 0.680 |
| Gwanpua vs template | 0.234 (template better) | 0.930 |

With a Holm correction over the four additions per task, **none of the "works" verdicts survives**
(stacking warm needs p < 0.0125). Only "Gwanpua beats naive at warm start" is robust. Adopting this
test is a section-B decision and has not been applied to the rule.

## 5. Status and what is next

- Done: all 12 section-A bugs fixed, 12/12 simulator tests pass, and four variants refitted and
  re-validated.
- Still pending (needs the user's go-ahead): section B method changes. These include the
  significance test, a maturity covariate, and the decaying ethylene-forming capacity extension
  that would directly target the slow post-peak decline that "ripe" and "tail" only partly capture.
  After that, the final model choice, then **one** scoring of locked test sets A and B.
