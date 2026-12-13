# Independent review: lot-level clock, high-Ea design check, report 8d (2026-12-13)

Scope: commits 59719c0, d3d2053, 36c905d. Read-only review; I ran only Fisher calls and single predictions (no fits). Scratch scripts are in `D:\Connor's_Drive\Codex_Editing_downloads\momotaro\review1213\`.

## Findings

**1. Bug: `summarise()` crashes once any `lot30` scale row exists.** `evaluation/eval_time_re.py:182` reads `r["lt_hat"][k_] for k_ in r["pert"]`, and line 184 reads `r["lt_hat"]["A3-F2-15C"]`. For lot rows, `lt_hat` keys are `lot:A3` and `lot:A1-T1` (line 131 slices `lt:lot:A3` to `lot:A3`), while `pert` keys are series ids. The `scale|0.1|59.0|lot30` cell (model tau 0.3, s > 0) therefore raises KeyError. Rows are written before `summarise()` runs, so no data are lost. But the summary call at the end of the batch fails, and so does every later `summary` or batch-end summary, for all scenarios. That includes any older process whose summary runs after lot rows land, because its logic is identical. Fix: when `LEVEL.get(model) == "lot"`, compare `pert[id]` with `lt_hat["lot:" + f0_group(id)]`, or skip the lt metrics for lot models. Save the f0 group map in the row.

**2. Bug: `metrics_sweep.py` crashes on lot rows.** `evaluation/metrics_sweep.py:98` runs `r["pert"][k] for k in r["lt_hat"]`, which gives `pert["lot:A3"]` and a KeyError for 3 of the 4 lotclk cells (shift 1.0, f0lot 0.3, scale 0.1). Fix: the same key mapping as finding 1.

**3. Bug (reproducibility): two of the three result sets in `design_high_ea.json` cannot be regenerated, and rerunning the script deletes them.** `eval_design_highea.py:83,105` writes only `note` and `rows`. `replication_rows` and `lot_level_rows` came from unsaved inline code, so rerunning the committed script silently overwrites both. I rebuilt the lot-level logic (`fisher_groups` plus `time_re_level`). The real-design rows reproduce exactly: at Ea 59, 3.0261 / 6.2135 / 3.2319; at Ea 90, 10.0165 / 11.3375 / 11.0024. The split-lot rows do not. For Ea 90, "+1 split lot" is stored as 6.526 / 9.548 / 6.863. With 17.5 C to day 25 and 20/25 C to day 14 I get 6.499 / 9.461 / 6.703. With all three to day 25 I get 3.506 / 9.425 / 4.074. Five other window choices gave a frozen SD of 4.86 to 6.53. The sampling windows change the answer by up to about 2x and are not recorded. Fix: put `split_lot` and the replication designs, with explicit windows, into the script. Make `main()` write all three keys, regenerate, and re-check the 8d table.

**4. Minor bug: `profile_curve` swallows the refusal instead of refusing.** `NotImplementedError` is a subclass of `RuntimeError` (checked: `True`). The `corr()` helper in `fit.py:652-656` catches it and returns NaN, so for a lot-level spec `dev_laplace` is all NaN with no error. The AGHQ branch (`fit.py:689-693`, `except Exception: pass`) also swallows the `re_marginal` refusal. `profile_interval(laplace_re=True)` does raise, but only after the full free fit (`fit.py:599-601`). The guards in the three helpers are at the top and fire before any work. Fix: at the start of `profile_curve`, and of `profile_interval` when `laplace_re=True`, raise if `spec.time_re_sd is not None and spec.time_re_level == "lot"`. Base the guard on the spec, not on the keys of `p`.

**5. Minor bug: `warped_t` now always needs `f0_group`.** `fit.py:162` evaluates `p.get(f"lt:lot:{s['f0_group']}", ...)` eagerly as the default argument. With `per_series_f0=True`, a series without `f0_group` used to work, because `f0_key` uses the id. Now it raises KeyError. (`data.load_external` returns dicts without `f0_group`.) Under the default Spec, outputs are unchanged, because `logit_f0` already needs `f0_group`. Fix: look up the lot key only when the series key is missing, and use `s.get("f0_group")`. Also document that lot clocks group by `f0_group` even when `per_series_f0=True`; the docstring says "per f0 group".

**6. Minor: the scoreboard will flag lotclk cells as incomplete forever.** `scoreboard.py:37` `planned()` returns 12 for `lot30` (and already for `sh20` and `lsh`), but these cells have 8 replicates. Fix: add them to the 8-replicate list, or import `N_REPS`.

**7. Minor: the test does not cover everything it is cited for.** `tests/test_lot_clock.py` passes (I ran it: ALL OK, max diff 0.0). It covers the layout, the equivalence of the stacked and single-series prediction paths, the `re_logdet` refusal and the bad-level error. The deviations log says the Laplace helpers "refuse it (tested)". Only one of the three helpers is tested, and `profile_curve` does not refuse (finding 4). Not tested: `re_effective_df` and `re_marginal`, the prior, start points and bounds on `lt:lot:` names, one fit, and a regression check that the default ("series") layout is unchanged. Fix: add asserts for these.

**8. Overstated: "Most of what per-series clocks cost is the within-lot temperature contrast" (8d bullet 2; the dev-log row says "confirms").** I computed the share of the per-series cost that the lot clock recovers, (series - lot) / (series - frozen):

| Ea | real design | +1 split lot (17.5) | +3 split lots (17.5) | +3 split lots (15/20/25) |
|---|---|---|---|---|
| 59 | 94 % | 95 % | 95 % | 90 % |
| 75 | 84 % | 96 % | 98 % | 84 % |
| 90 | **25 %** | 89 % | 95 % | **29 %** |

The claim fails on the real design at high Ea, which is the case in question. With 15 C below threshold, the lot clock removes A3's absolute timing at 20/25 C, and that is where the cost comes from. Fix: "at Ea 59-75, and wherever every arm of the lot takes off, the lot clock recovers 84-98 % of the cost; on the real design at Ea 90 it recovers only 25 %". In the dev log, change "confirms" to "suggests, locally".

**9. Overstated: "At true Ea of 85 or more, colder or longer 15 C data add nothing" (8d bullet 1; dev-log row).**
- (a) The result is local by construction. Below threshold, the predicted 15 C efflux is 1e-11 to 1e-14 against the C_LOG = 0.1 floor, so dz/dEa is about 1e-11 for every added day. The zero is therefore not evidence. A 40-60 day record with no take-off rules out lower Ea values: at Ea 59 the same series peaks at about day 20, with |dz/dEa| up to 0.36 per kJ/mol. So it can shorten the lower side of the profile interval, which local Fisher information cannot show.
- (b) No "second 15 C lot" with A3 maturity was computed at Ea >= 85 in this JSON.
- (c) The f0 0.50 lot at 15 C does change the SD at Ea 85: from 11.32 to 10.85 with tau 0.3, and from 10.32 to 10.07 frozen. That comes from a predicted level of about 0.002, which is unmeasurable, and it shows how fragile the local measure is.
- (d) "The one single addition that helps" is wrong. A +20 C lot with A3 maturity helps at every Ea (frozen: 10.32 to 9.50 at 85, 10.02 to 9.31 at 90, 9.47 to 8.72 at 100). Under per-series clocks it beats the riper 17.5 C lot: 10.88 vs 11.14 at Ea 85, and 10.90 vs 11.09 at Ea 90.
- (e) "10.0 to 8.0-8.9" mixes baselines; at Ea 85 the start is 10.3.
- (f) The take-off flag means f0 > f*, not a visible rise. R15 at f0 0.5 is flagged as taking off at Ea 75, but its efflux falls steadily from 0.98 (`peak_status`: past_peak).

Fix: "add no *local* information about the upper side; whether they narrow the lower side needs simulated profiles". List +20 C as a second helpful addition.

**10. Overstated: the design recommendation (8d bullet 3).** Two things are mixed together. The 17.5/20/25 C lots use f0 0.35, while the 15/20/25 C lots use f0 0.24, and no run separates temperature from maturity. At Ea 85 and 90, a 17.5 C lot at f0 0.24 is below threshold (f* = 0.271 and 0.295; `peak_status`: past_peak), so the gain comes from the assumed riper fruit. At Ea 100 even f0 0.35 is below f* (0.361). "Maturity recorded per lot" was not modelled either: each lot gets a free f0 and there is no covariate. The SD also depends on windows that were not recorded (finding 3). Fix: "If Ea <= 90 and the added lots are riper than A3 (f0 about 0.3 or more), lots split across 17.5/20/25 C give the most information in this local check. Confirm by simulated re-profiling."

**11. Rule gaps in the lotclk reporting rule (dev-log 12-13 lot-clock row).**
- (a) The comparator does not exist in one cell. If the final model is `re30` or `mf05`, there is no `scale|0.0` row for it: struct ran scale 0.0 only for `both`. "All four cells" then cannot be evaluated, which leaves an escape hatch.
- (b) The denominator is not set. `scoreboard.metrics` drops unconverged rows, while `summarise` keeps them.
- (c) With n = 8, a tolerance of 1/8 is one replicate. Passing means "not detectably worse with 8 replicates", not "does as well".
- (d) No cell has the lot clock correctly specified. Every perturbation is drawn independently per series, so the study can show the lot clock's cost but never its benefit.
- (e) "The struct scenario" (report line 561 and the dev log) is the wrong name. The temperature-specific timing error is the per-series `scale` / `shift` perturbation.

Fix: before any lotclk row exists, log the comparator per cell (or add `scale|0.0` rows for the winner), "8 attempts; errors and non-converged count as misses", the weaker sentence, and optionally a `lotscale` cell with one draw per f0 group.

**12. Minor: number slips.** In the 8d table, Ea 90, "+1 lot", per-series clocks: the JSON has 9.548, which rounds to 9.5, not 9.6. The dev-log text "4.5-4.7 at Ea 90 with lot clocks" is wrong: 4.5 is the frozen value and 4.7 is the lot-clock value.

## Checked and found correct
- The default ("series") layout order, objective and prior are unchanged. The new Spec field is appended at the end.
- `re_sd`, `bounds_for`, `prior_nll`, `prior_resid` and `start_points` handle `lt:lot:` through the `lt:` prefix. Each lot entry gets one prior term.
- `fit`, `optimise_one`, `verify`, `laplace_sd` and `profile_interval(laplace_re=False)` are name-agnostic. `re_names` is used only behind the guards.
- The three guards fire at the top of their functions. An unknown level is rejected.
- In `riper` and `fisher_groups`, the added lot's f0 is a free parameter set to `f0_true`. The A1 groups stay at 0.24. The take-off flags are correct as f0 > f* checks.
- `extend_15` is not broken: the added points have zero sensitivity because they sit at the floor.
- The other 8d table numbers match the JSON.
- `lotclk` uses the same datasets as struct and lag: the seeds do not depend on the model. The spec wiring is correct, and the `done` keys include the model.
- The switch to `as_completed` is safe. No consumer (summarise, scoreboard, metrics_sweep, compare_time_re, eval_figs_overnight) depends on row order.
- `predict.py` does not use `warped_t`.
