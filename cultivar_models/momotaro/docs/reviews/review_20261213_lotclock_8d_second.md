# Second independent review: fixes in df6b6dc and b181b61 (2026-12-13)

Scope: whether df6b6dc fixes the first review (`review_20261213_lotclock_8d.md`), and what that review missed. Read-only. I ran `tests/test_lot_clock.py`, about 20 single Fisher calls and an old-vs-new `simulate` replay; no fits. Scratch scripts are in `D:\Connor's_Drive\Codex_Editing_downloads\momotaro\review1213b\`.

## Status of the first review's findings

| # | Status | Evidence |
|---|---|---|
| 1 summarise crash | Fixed | The lt block is skipped when `LEVEL != "series"`. Lines 192-194 still read `pert["A3-F2-15C"]`, which exists for every kind. |
| 2 metrics_sweep crash | Fixed | The `lot_keys` guard is in place. |
| 3 design reproducibility | Fixed | The script now writes all three keys. The JSON diff only adds keys, so the older values regenerated unchanged. I recomputed 6 values (Ea 90 "+1 split lot": 6.5264 / 9.5484 / 6.8633; Ea 59 15/20/25 f0 0.24: 1.9471 / 3.8331 / 2.1423) and they match the JSON to 4 decimals. |
| 4 Laplace refusal | Partly fixed | `profile_interval(laplace_re=True)` refuses before fitting. `profile_curve` still runs and now returns an explicit `laplace_unavailable` flag instead of raising. With `aghq_below` set it leaves out `marg_laplace`/`marg_aghq`, so a caller expecting those keys gets a KeyError, not a clear refusal. The flag is not tested. |
| 5 warped_t | Fixed in code | The lot key is looked up only when the series has no clock of its own (tested as 3b). Not documented: with `per_series_f0=True`, lot clocks still group by `f0_group`. |
| 6 scoreboard | Fixed | `planned()` lists sh20, lsh and lot30. |
| 7 test coverage | Partly fixed | All four refusals are tested and the test passes (ALL OK, 6 s). Still missing: the `profile_curve` flag, a regression check on the default layout, and a fit or prior check on `lt:lot:` names. |
| 8 "most of the cost" | Partly fixed | The report is correct for the cases it names. The new dev-log row is not (see S2). |
| 9 15 C claims | Mostly fixed | "Local" is stated and +20 C is listed. 9(b) is still open: "a second 15 C lot at the A3 maturity" is not in the script or the JSON (see M3). 9(f) is now moot. |
| 10 maturity confound | Fixed | The f0 0.24 and f0 0.35 split designs separate temperature from maturity, and the text says the gain at Ea 90 needs riper fruit. |
| 11 rule gaps | Partly fixed | (a), (c) and (d) are addressed, (b) only in part (see R1). (e) is not fixed: report line 570 and dev-log row 57 still call per-series temperature-specific timing error "the struct scenario". |
| 12 number slips | Fixed | The "+1 lot" row was dropped and the 4.5/4.7 mix-up is corrected in row 59. |

## New findings

**S1. Overstated: report 8d bullet 3 says 17.5/20/25 C lots "would narrow Ea most at moderate Ea".** At Ea 59, 15/20/25 C at f0 0.24 is as good or better. Frozen: 1.95 vs 1.99. Per-series clocks: 3.83 vs 4.57. Lot clock: 2.14 vs 2.16. The 17.5 C advantage appears only at Ea 75, where 15 C fruit at f0 0.24 is below threshold (f* = 0.320) and 17.5 C is not (0.231). Fix: "at Ea near 75 a 17.5 C arm beats 15 C because 15 C fruit at A3 maturity cannot take off; at Ea 59 the two are equivalent."

**S2. Overstated: dev-log row 59 says the lot clock's recovery holds "not at Ea 90 (about 25-30 %)".** That is true only where the cold arm cannot take off. (series - lot)/(series - frozen) at Ea 90:

| design | recovered |
|---|---|
| real design | 25 % |
| 3 lots, 15/20/25 or 17.5/20/25 C, f0 0.24 | 29 % |
| 3 lots, 15/20/25 C, f0 0.35 | 66 % |
| 1 lot, 17.5/20/25 C, f0 0.35 | 89 % |
| 3 lots, 17.5/20/25 C, f0 0.35 | 94 % |

The report bullet names only the first two rows, so a reader concludes the lot clock fails at high Ea in general. Fix: "at Ea 90 it recovers about 25-30 % where the cold arm stays below threshold, and 89-94 % when riper lots take off at 17.5 C" (also in the report).

**S3. Overstated: figure 8d(c) title says "one clock per lot keeps most of the contrast".** The same panel plots the real design at Ea 90 (11.0 vs 11.3 per series and 10.0 frozen), where the lot clock keeps 25 %. Fix: add "for riper split lots".

**R1. Rule gap: the amended lot-clock rule (rows 58 + 59) leaves outcomes to be chosen after the results are in.**
- (a) Benefit is undefined. Amendment (a) adds `lotscale` "so the study can show a benefit", but no threshold says what counts as a benefit or how it will be worded. Fix: before any row, define it, e.g. a benefit if mean IS ≤ comparator / 1.2 and coverage ≥ comparator - 1/8, otherwise "no detectable benefit".
- (b) Four or five cells? Row 58 says "in all four cells"; row 59 says "all five cells are compared" but does not restate the pass test. Fix: say which cells the pass test uses.
- (c) "Failed fits" is undefined. It could mean error rows only or also `success=False`. `summarise` keeps non-converged rows for coverage, and `scoreboard.metrics` drops them. Fix: "failed = error or success False".
- (d) Mean IS over converged fits only favours a model that fails on hard datasets. Fix: compare IS on the replicates where both models converged (paired), and report the failures separately.
- (e) Duplicate rows. Error rows are not in `done` (line 212), so a rerun appends a second row for the same (scenario, rep). `summarise` counts both, and the rule does not say which counts. Fix: the first row per (scenario, rep) counts, and the code removes duplicates (as the calibration summary already does).

**M1. Minor: `lotref:<model>` is safe but unchecked.** `assert m in MODELS` rejects typos but accepts frozen, re10 or lot30. The model name is typed by hand, and nothing ties it to the logged winner. `done` is read once at start, so running `lotref` while struct (`scale|0.0|both`) or `lag2` (`scale|0.0|sh20/lsh`) is still running would produce duplicate identical rows (see R1e). Fix: restrict to {re30, mf05, both, sh20, lsh}, log the winner before running, and run only after the source batches finish.

**M2. Minor clarity: what "one time-scale per harvest lot" means for A1.** Each A1 fruit is its own f0 group (A1-T1..T5), so in `lotscale` the five A1 series still draw independently. Only the three A3 series share a draw. The scenario is correctly specified for `lot30`, but any benefit can only come from A3. It also uses a new seed, so do not compare `lotscale` 0.1 with `scale` 0.1 as a "sharing effect". Say both in the report.

**M3. Minor: the "second 15 C lot at A3 maturity" number is not reproducible from committed code.** I computed it: frozen 10.319 → 10.313 at Ea 85, 10.017 → 10.012 at Ea 90. The claim is true, but add the design to `DESIGNS` so the JSON carries it.

## Verified as correct
- `simulate` is byte-identical to 36c905d for scale 0.0/0.1/0.2, shift 1.0 and f0lot 0.3 (reps 0-3, 160 series: z, y and pert all equal). The new branch runs only for `lotscale`.
- `lotscale` uses the A3-F2-15C draw for all three A3 series and discards the other two draws, so the stream order is kept. Its seed key (20261215, 10, rep) does not collide with the others.
- For every possible winner, struct + lag + lotref give a comparator in all five cells: re30/mf05/both have scale 0.1, shift and f0lot from struct; sh20/lsh have all four from lag + lag2; lotref adds lotscale and any missing scale 0.0.
- No `lot30` or `lotscale` row exists (186 rows, file unchanged since 12-12 05:24), so the amendment comes before any lotclk result.
- Every number in the 8d table matches `design_high_ea.json` (rounded to 1 dp). So do "77-98 %" at Ea 59-75 (min 77.5 %, max 98.4 %), "about 25 %" and "about 30 %" (25.4 %, 28.8 %), "10.0 to 9.3" (+20 C lot, Ea 90) and the take-off statements (f* at Ea 90: 17.5 C 0.295; 15 C none).
- `tests/test_lot_clock.py` passes.
