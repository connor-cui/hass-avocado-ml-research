# Independent code review, 2026-12-13 overnight additions

Reviewer: AI (Claude), read-only, independent of the author session. Scope: `git diff ba56e4a -- momotaro evaluation tests`
(fit.py lag RE, re_sd, profile_curve, interval_from_curve, re_effective_df, _series_h, re_marginal; predict.py;
eval_calib.py, eval_time_re.py, metrics_sweep.py, eval_newlot.py; four new tests). No fits were run. The only
computation was a 2-D numerical check of the AGHQ arithmetic (below). Severity: bug = wrong numbers; risk = can
give misleading results in plausible cases; nit = labelling or cosmetic.

## Verified correct (no action)

- **AGHQ in re_marginal (fit.py:556-565).** With b = b_hat + sqrt(2) L x and L L' = H^-1, db = 2^(k/2) |L| dx, so
  -log I = h_min - log sum W exp(-(h - h_min) + x'x) - (k/2) log 2 - sum log diag L. The code computes exactly this.
  For a quadratic h, L'HL = I, so every value is 0, sum W = pi^(k/2), and AGHQ = h_min + 0.5 log det H - (k/2) log 2pi,
  which is the Laplace line (fit.py:555). Numerical check: a replica of these lines on a non-quadratic 2-D h
  (25 nodes) gave 1.4354303321 against 1.4354303342 from dblquad (Laplace 1.3849).
- **Constants and scale of marg_* (fit.py:652-662).** _series_h leaves out the 2pi and log sd terms of the
  random-effect prior. Those are constant across grid points, so deviations are unaffected. The fixed-effect
  priors are added once (RE keys stripped before prior_nll, own Ea prior dropped through sp0), and the RE priors are
  counted only inside _series_h. No double counting. marg_laplace equals obj + correction minus a constant, up to
  solver noise.
- **Lag RE.** The stacked path in predict_all (fit.py:177-182) is correct with repeated zeros: tu is unique and
  sorted, ts values are bit-identical members of tu, so searchsorted (side left) returns the exact index, and
  simulate_efflux_multi returns columns in tu order. The single-series path dedups through np.unique in
  simulate_efflux. The prior (fit.py:224), residual form (fit.py:276-277), start jitter (re_sd, fit.py:253) and
  re_logdet's sh term are consistent.
- **eval_calib LOO cut (eval_calib.py:94-97).** Arithmetic is right: the order statistic is ceil(0.95 (m+1)) on W of
  the other datasets, halved to the objective scale and floored at 1.92.
- **Struct batch (eval_time_re.py).** It is not affected. With shift_re_sd = None, layout, start_points (same sds, so
  the same RNG draws), warped_t and the objective are identical to ba56e4a. sid() and the done-set key are unchanged,
  so a resume skips the same pairs. Rows written by new workers only gain an empty `sh_hat` key. A running
  ProcessPoolExecutor keeps the modules it imported at spawn.

## Findings

1. **bug: eval_newlot.py:41-42.** No-peak grid nodes are set to 1e9 and then linearly interpolated. A draw that
   falls in the cell next to the no-peak boundary gets 50 + f*(1e9 - 50). When f < 0.1 that value is < 1e8, so the
   draw is counted as peaked with a peak day of up to 1e8 days. Effect: p_no_peak is too low, and the upper
   quantiles are wrong once the contaminated share among peaked draws reaches the quantile's tail mass. Usually small
   with a 41-node grid, but it is the threshold region the script exists to describe, and linear interpolation of a
   peak day that diverges near take-off is also poor there. Fix: interpolate an indicator separately, or call
   peak_time per draw.

2. **risk: eval_calib.py:18-19 and 95-96, wrong label.** With n = 12, m = 11 others, ceil(0.95*12) = 12 > 11, so the
   valid conformal cut is +inf. Clamping to the maximum guarantees only 11/12 = 91.7 % coverage under
   exchangeability. That is anti-conservative, not "deliberately conservative" as the docstring says. Report
   calibrated coverage against 91.7 %, or say that the 95 % rank is not reachable with 12 replicates.

3. **risk: profile_curve warm-start chain (fit.py:639-645).** Each grid fit uses n_starts=1 and check=False, and
   starts from the previous grid point's full parameter vector, including RE values and sigma. Two cases go wrong
   without any warning. (a) A fit that lands in a worse basin, or fails (objective 1e10), seeds every later point on
   that side, so dev is too large and the interval too narrow. Undercoverage would then be blamed on the 1.92 cut.
   (b) The free fit is Powell-verified but grid fits are not, which adds a small one-sided upward bias in dev.
   profile_interval restarts from res_free at every point, so the two can disagree. Only one frozen-model dataset
   tests their agreement (test_profile_curve check 2). Suggest: if obj[i] >= PENALTY or obj[i] < obj[prev], refit
   from res_free and keep the lower value.

4. **risk: NaN handling in interval_from_curve (fit.py:676-681) with the calibration curves.** cross() returns g[i]
   when the outer neighbour is NaN, and the cut flags stay False. In eval_calib.py:124-129, marg_* exists only where
   dev_joint < 5. If the marginal deviation is still below 1.92 at the last computed point, the interval is silently
   truncated. Widths and coverage then come out too small and the curve is not flagged one-sided. The same happens to
   dev_laplace wherever re_logdet failed (NaN). Return a flag (or NaN) when a crossing borders a NaN.

5. **risk: survivorship and denominators in eval_calib.summarise (lines 80, 88, 100-101).** Rows whose job raised
   have no "curve" key and are dropped, so `n` counts survivors only. chi2 coverage is out of finite W, but
   LOO-calibrated coverage is out of rows with a finite interval, and that count is not stored. Rates computed from
   the summary can therefore use the wrong denominator. Also, rf["success"] = False rows are not excluded or counted.
   Report the error count and every denominator.

6. **risk: re_effective_df REML-type sigma (fit.py:505-506).** sigma^2 * N/(N - p - df) is the REML scaling when
   sigma is the whole residual SD. Here the variance is sigma^2 + sd_dig^2 with sd_dig fixed, and the ML equation is
   sum w (r^2/sd2^2 - 1/sd2) = 0. Inflating only sigma^2 by N/(N-p-df) therefore under-corrects wherever sd_dig is
   comparable to sigma. Also, p_fixed (fit.py:504) counts strongly prior-constrained parameters (lab scale
   N(0, 0.6^2), theta, kclim) as one full df each, which over-corrects. The two errors go in opposite directions, so
   treat the output as indicative only. The trace formula tr[G(G+P)^-1] itself is right.

7. **risk: inner mode in re_marginal (fit.py:544).** L-BFGS-B uses default 1e-8 finite-difference gradients on an
   ODE objective solved at rtol 1e-8, with RE bounds. If it stops short of the mode, or at a bound (an sh at -6 for a
   lot that never takes off), the Laplace value is computed away from a stationary point. Some of the gap would then
   be optimiser error, not Laplace error. AGHQ stays valid because it integrates over the whole line. Also,
   re_marginal solves per series while data_nll and the profile objective use the stacked solver (about 1e-5 apart,
   per test_aghq). That is negligible against 1.92 but means marg_* and dev_* are not bit-comparable.

8. **risk: predict.peak_day (predict.py:31-34).** (a) A lot with sh > 0 that is already past its peak at day 0 has
   argmax 0 and returns NaN, so it is counted as "no peak within the horizon" alongside lots that never take off,
   which lowers p_peak. This is rare with delta = 2 d at 20-25 C, but it is a mislabel. (b) `except Exception` makes
   solver failures count as no-peak in the same way. Suggest separate counts (no take-off / peaked before day 0 /
   solver failure).

9. **nit: predict.new_lot_peak (predict.py:45, 52).** If len(sets) does not divide n_draws, fewer draws are made
   (more when len(sets) > n_draws). This is reported correctly in n_draws. `f0_group="A3"` raises KeyError for
   per_series_f0 fits.

10. **nit.** The re_logdet docstring (fit.py:446-447) still says "(lt_i, mf_i)" although sh is now included. At
    exactly sh = 0, the central difference for a t = 0 point is one-sided, so J is halved there (re_logdet,
    re_effective_df and re_marginal; tiny). re_marginal recomputes layout() for every key of every series
    (fit.py:536-537), which only costs time. eval_calib.n_dips (lines 74-76) counts a NaN gap as a new dip.
    eval_calib.load_rows does not dedupe, so a duplicated (cell, model, rep) row from a double launch is counted
    twice. metrics_sweep.py:112 sh_clip_active_share = mean(sh < 0) assumes every series has a t = 0 point, as the
    comment notes.

No finding changes the frozen primary objective. Findings 1-5 affect calibration and new-lot numbers that
may be reported. Fix them, or note them, before those numbers are quoted.
