# Final independent check before the single run: `evaluation/score_external.py` (2026-12-15)

Written Tue Dec 15 04:18:15 EST 2026 (from `date`).

AI-written (Claude), independent review of the scorer at commit 93a2bcc (code unchanged since dd7fee1). `--score`,
`--write-hashes` and `--dry-run-dev` were not run, nothing under `sealed\` was opened or listed, no code was edited.
"Ran" marks what was confirmed by running; everything else was only read. Helper scripts (read-only towards the arm)
are in `D:\Connor's_Drive\Codex_Editing_downloads\momotaro\review_final\`.

**Verdict: the code is safe to run as it stands; no code change or re-hash is needed. Do not start the run until one log
row is committed and pushed (item B1), because that declaration cannot be made after scoring.** 1 blocking item (paperwork,
not code), 3 should-fix, 7 notes.

## Blocking

**B1. Stopping the recovery study at 12 of 150 departs from the section 10 order condition, and the log does not say so.**
`docs/momotaro_protocol_FROZEN_20261210.md:326-328` allows scoring before the cutoff only after "the E1/E2 decision (with
its recovery study, deadline 2027-01-17)" is committed and pushed; lines 185-192 define that study as 50 replicates at each
of three truths, with the bias at all three reported (line 200). Twelve were run and no bias can be given. Read literally,
the condition is not met.

In substance it is. Ran: the 12 rows in `results/phase6/recovery_criterion4.jsonl` give 4 interval misses at truth 35
(reps 0, 1, 2, 4), and 17 of the first 20 must cover, so criterion 4 cannot pass. E2 also stands on criteria 1 and 3
alone, and criterion 4 could only have pushed towards E2. Nothing left to run could change the scored model, and no
external value has been seen.

The gap is in the declaration. The 12-13 18:36 row (`docs/momotaro_deviations_log.md:68`) says the study's "only remaining
role is the order condition before the external check (section 10)". The 12-15 02:02 row withdraws that stop and says the
check is not scored on the strength of it. The 02:50 row, which makes the final stop, never mentions section 10.
`docs/momotaro_STATUS.md` (about line 127) still says to score "only after criterion 4 finishes (section 10)". The final
stop rule was also written with 2 of the 4 misses already seen; the log discloses this, and it should stay with the
declaration.

**Fix:** before the run, add a row saying that scoring goes ahead with the recovery study stopped at 12 of 150; that this is
a deviation from the letter of section 10; why it cannot change E1/E2 or the scored model; and that no sealed value has been
read. The log is not a hashed file, so no re-hash or new dry run is needed. Without a deviation, the literal route is
to finish the study, or wait until 2027-01-17 (line 199: unfinished means criterion 4 fails) and score by 2027-01-31.

## Should-fix

**S1. The fallback's kclim interval is wrong (scores and model choice unaffected).** `results/phase6/primary_fit.json`
(`fallback.profiles.log_kclim`) and the reason text in `results/phase6/e1e2_decision.json` give -0.533 to 0.035. That
profile started from a worse local optimum: `profile_interval` uses only 2 starts (`momotaro/fit.py`, `n_starts=2`) and
its "prior-free minimum" of -0.424 belongs to a solution with objective about 136, not 89.8.
Ran: from the true mode the prior-free minimum is 89.784 at -0.307; the stored limits have objectives 103.3 and 137.8, far
above the cut of 91.70. The correct interval is about -0.40 to -0.21 (re-optimised at 12 fixed values; limits interpolated).
It is still finite and well inside the bounds, so the fallback still passes D1 and `fallback` is still the right key.
**Fix:** correct it in the log and quote the new interval in any text. Editing the JSON files would need new
hashes and a new dry run; if they are left alone, `scored.json` will repeat the wrong interval in its `e1e2.reason`.

**S2. A format or hash problem in the sealed files would use up the run.** The SHA-256 check, column names, series_id
and the y > -0.1 rule are all tested only after `SCORED.lock` exists (`score_external.py:639`, then `493-506`, `475-490`).
Before the lock the script checks existence only (`627`). If a column were named differently, both targets would end as
errors with no score. The column names come from the written rules (`docs/momotaro_sealed_digitisation_rules.md`); the log
says the main session never opened the comparator's script, and I found no record that the real header was checked.
**Fix (no code change):** have a separate blind subagent answer yes or no, with no values: do both hashes match; are
`series_id`, `t_d`, `y_uL_kg_h`, `sd_dig_log` present; is series_id right; are the numbers finite and y > -0.1. This goes
slightly beyond the "allowed report" in those rules, so log it. I could not do it under this review's rules.

**S3. How the run is launched matters.** The `print` at `score_external.py:655` comes before the writes and has no handler
of its own: if stdout is a closed or broken pipe, the loop ends with nothing written for that target and the next one is
never scored. A failed last write of `scored.json` (`656-660`) is not retried and is recorded only on stdout.
**Fix (no code change):** send stdout and stderr to a file outside the repository, not through a pipe; run on mains power
(the PC slept on low battery on 14 Dec) with no short tool timeout. Ran: everything before the lock takes about 15 s and
scoring both stand-ins 0.5 s, so the exposed window is about a second.

## Notes

- **N1. `r.json` does not block or affect the run.** It is a saved literature-search reply. The clean check covers
  only the named files (`score_external.py:239-243`). Ran: `preconditions()` passes with it present. This review file will
  not block either, but every new commit, B1's included, must be pushed first (`244`).
- **N2. The autosave loop is still running** (`autosave.sh`, seen at 04:08). Every 20 minutes it commits whatever is staged
  and pushes. It cannot use up the run; at worst an unpushed commit causes a refusal before the lock. Stop it first so
  it does not pick up the log row or the results under an "autosave" message.
- **N3. Stale text will be copied into `scored.json`:** `decision_checks.e1_criteria.criterion_4_recovery` reads "separate
  run (not yet computed)", next to the decision file's "failed". Harmless; the code only tests `is True` (`288`).
- **N4. The fallback fit is poor, so expect an uninformative model line.** Residual SD is about 1.08 log units. At 25 C
  from mature green it predicts 8.2 uL/kg/h on day 0 where the stand-in has 0.
- **N5. The comparator can be weak at 20 C.** On the GIF stand-in its cold shape score (1.06) is worse than the naive
  constant (0.52). Report the naive score beside any "better" for GIF.
- **N6. `scored.json` has no observed values on an error row,** and the arrays file will not hold that series either.
- **N7. After a merge into the main checkout the scorer would refuse before the lock,** because `.venv` would then sit
  under the repository root and `unhashed_modules()` (`143-157`) would list it. Run it from this worktree.

## Answers

**1. Second-review items.** All 16 are resolved in the current code. Line numbers are for `score_external.py` unless stated.

| Item | Where | Status |
|---|---|---|
| 1 per-series f0 keeps the chosen fixed terms | 104-105, 321-332; `phase6_primary.py:145-148` | resolved; ran (Ea 59, theta 0.07528 in both fits) |
| 2 write failures | 626, 655-660 | resolved; see S3 for the print |
| 3 no work between lock and `try` | 631-644 | resolved |
| 4 decision checked against Phase 6 | 283-307 | resolved; ran on the real files |
| 5 test bypass refuses real folders | 610-611 | resolved |
| 6 hash coverage, versions | 87-93, 143-161, 236-238 | resolved; ran (no unhashed module) |
| 7 stale or used lock refused, history checked | 612-615, 246-248, docstring 33-35 | resolved |
| 8 unconverged sensitivity fits flagged | 427-428 | resolved |
| 9 fallback path tested | `tests/test_score_external.py:265-276, 303-327` | resolved (test read, not run) |
| 10 scored values equal the hashed bytes | 496-505 | resolved |
| 11 sd_dig gates only the warm block; y > -0.1 | 435-436, 486-487 | resolved |
| 12 test renamed and message asserted | `tests/test_score_external.py:218-221` | resolved |
| 13 self-test must reproduce the dry run | 621-625 | resolved; ran (no differences) |
| 14 loader lock deleted if the rename fails | 662-667 | resolved |
| 15 closing message names the used lock | 669 | resolved |
| 16 ARM path, atomic save, utf-8 | `phase6_primary.py:24, 49-55`; 184-186 | resolved |

**2. Protocol.** It follows sections 8 to 11 as amended by the two 12-13 scorer rows.
- Cold start uses only start stage and temperature: A3's shared f0, QSS C on day 0, state at t_start, lab scale 1. The same
  t_start serves the model and the comparator. The turning start is t_br(20 C) + 1 d = 3.476 d; MIE starts at 0.
- The shape score is the centred log(y + 0.1) RMSE. Ran: my own calculation of the GIF stand-in gives 0.17609 and 1.06332,
  equal to the dry run.
- The comparator is SITAR-type with df 5 and Ea 59. d = model - comparator, margin 10 % of the comparator, "better" below
  -margin, "worse" above +margin: correct direction.
- Sensitivities applied (+0 / +2 d, df 4 / 6, per-series f0) and those not applied were declared before hashing.
- MIE is scored but labelled "excluded by X3, shown for completeness"; GIF is "not counted as G". There is no test, interval
  or decision rule.

**3. Failure after the lock.** Order: lock files absent, preconditions, development objects, self-test, folder probe, sealed
files exist, `SCORED.lock` (exclusive create), loader lock, then GIF and MIE. No sealed value is read earlier. Each target,
warm block and sensitivity has its own error handling, and writes are atomic. Ran: `preconditions()`, `prepare()` and the
self-test pass now; 48 made-up series with zeros, ties, flat curves and extreme scales went through `score_target()` with no
error or non-finite score. Remaining ways to lose the run: S2, S3, power loss. `r.json`: see N1.

**4. E2 with "fallback".** Correct. Ran: loaded Ea 59, log theta -2.58653 (the Ailsa Craig value), log kclim -0.30719, logit
f0 -0.99177, and `per_series_f0_fallback` with the same fixed terms (weighted mean f0 0.1555). The stored fits are the best I
could find: 11 of 20 new random starts reached the fallback's 89.785 and none went lower; of 10 each, 2 reached the per-series
fit (28.699) and 4 the E2 refit (54.281), none lower. The E2 refit again ended with its lab scale at -ln 10, so moving to the
fallback is right.

**5. Recovery stop.** Yes, it conflicts with the letter of section 10, though not with its purpose. See B1.

**6. Dry run.** Nothing points to a bug. Three rows look odd and have explanations:
- GIF stand-in: the comparator is worse than the naive constant. With Ea held at 59 the A3 20 C series has shift -2.66
  against the mean of -0.52, so the mean curve peaks about 2 days late.
- MIE stand-in cold (1.90 against 0.72, worse than naive 1.14): the fallback's f0 (0.27) is far above the 25 C threshold
  (0.116), so the model starts already producing.
- MIE stand-in warm (3.03): two zero points pull f down to the threshold (0.116), so the curve stays flat near 0.005.

## Not checked

`tests/test_score_external.py` was not run here; no python process for it was visible at 04:08, so confirm that it finished
and passed. The sealed files' hashes, header and content were not checked (S2).
