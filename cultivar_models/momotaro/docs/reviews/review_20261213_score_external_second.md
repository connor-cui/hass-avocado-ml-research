# Second independent review: `evaluation/score_external.py` (2026-12-13)

AI-written (Claude), independent read-only review of the scorer as rewritten in commit 08ebc91. Judged against
`docs/momotaro_protocol_FROZEN_20261210.md` (sections 7-10, 13; SHA-256 76180f41... verified, raw and CRLF-normalised
agree) and the 12-13 deviations row, using the first review only as a risk checklist. Read: `score_external.py`,
`phase6_primary.py`, `momotaro/score.py`, `sitar.py`, `data.py`, `model.py`, `fit.py` (layout, fit),
`tests/test_score_external.py`, `tests/test_loader_lock.py`, the parent `baseline_aligned.py` / `baseline_sitar.py`
import blocks, `docs/momotaro_sealed_digitisation_rules.md` (format only), `docs/momotaro_protocol_hashes.md`, and the
keys and Ea of `results/phase6/primary_fit.json` (as of this review: `primary` Ea 20.29 kJ/mol, at bound; no `e2_refit`,
`fallback`, `per_series_f0` yet; no `e1e2_decision.json`; no `results/external/`). Nothing under `sealed\` was
opened or listed; no paper read; no other arm opened; `--score`, `--write-hashes`, `--dry-run-dev` not run.
`tests/test_score_external.py` was run (result at the end).

**Verdict: NOT READY TO HASH.** 1 blocking, 8 should-fix, 7 nits. The ordering and the lock are now right (no path
reads a sealed value before the preconditions, the self-test and the O_EXCL lock), the primary arithmetic matches the
protocol, and the first review's 21 items are addressed. The blocking item is a scientific one that becomes
unfixable once hashed: under E2 (now certain, Ea at the lower bound) the per-series-f0 sensitivity would score a
model with a different Ea.

## Blocking

1. **The per-series f0 sensitivity changes Ea (and theta, kclim), not only f0** (`phase6_primary.py:135-140`;
   `score_external.py:220-222`, `263-264`, `271`). Phase 6 fits `per_series_f0` with `FT.Spec(per_series_f0=True)`,
   so Ea_clim is free. The primary fit has just landed at Ea 20.3 kJ/mol (criterion 3 fails, so the outcome is E2 and
   the scored model is the Ea = 59 refit or the fallback). The per-series-f0 fit will most likely sit near the same
   rejected Ea of about 20, and the scorer pairs it with the comparator and t_start of the 59 kJ/mol fit (choice 4).
   The sensitivity would then mix a 20-vs-59 kJ/mol change of the temperature clock with the f0 change, which is not
   what section 8 defines ("the shared f0 is replaced by the section-4-weighted mean logit f0 of the A3 series"), and
   it cannot be redone after the single run. **Fix:** fit the per-series-f0 sensitivity under the chosen model's
   fixed terms: in `phase6_primary.py` add `per_series_f0_e2_refit` = `Spec(per_series_f0=True, ea_fixed=59.0)` and
   `per_series_f0_fallback` = `Spec(per_series_f0=True, ea_fixed=59.0, theta_fixed=M.AC["theta25"])` (keep the free-Ea
   one for E1 and for the development report). In `load_decision` pick `"per_series_f0" if key == "primary" else
   f"per_series_f0_{key}"`, build its Spec with the same `ea_fixed`/`theta_fixed` plus `per_series_f0=True`, and refuse
   if its `ea` (and `log_theta` under the fallback) differ from the chosen fit's by more than 1e-9. Add a deviations
   row amending the 12-13 row before hashing.

## Should-fix

2. **An output-write failure after the lock can lose a target's primary score** (`score_external.py:478-489`). The
   two writes run after each target inside the outer `try` with no handler of their own. If `write_json(ARRAYS, ...)`
   fails on GIF (downloads folder missing permissions, disk, file held open), the loop aborts: GIF's row is in
   `scored.json`, but its observed values and MIE are never scored. If `write_json(EXT / "scored.json")` fails, GIF's
   primary score exists only in memory and is never printed (the final `print` is after the loop). **Fix:** (a)
   before the lock, probe-write and delete a file next to `scored.json` and next to `ARRAYS`; (b) after each target,
   `print(json.dumps(jsonable({sid: row})), flush=True)` before writing anything, so stdout is a last-resort record;
   (c) wrap each `write_json` in its own `try/except Exception` that stores the traceback in `out["write_errors"]`
   and continues to the next target.

3. **Work between `SCORED.lock` and the `try` can burn the run** (`score_external.py:472-476`). `out` (with
   `provenance(ctx)`, `dataclasses.asdict`) and `arrays` are built after the lock is created. Low risk (the dry run
   builds the same provenance), but an exception there burns the one run with no output. **Fix:** build `out` and
   `arrays` before `os.open(..., O_EXCL)`, and add `scored`/`git_head` to them right after.

4. **The model choice is not checked against Phase 6's own checks** (`score_external.py:199-222`). `load_decision`
   enforces outcome/key pairing and `success`, but nothing stops an `e1e2_decision.json` (no script writes it yet; it
   is written by hand later) from naming `E1/primary` while `primary_fit.json["e1"]` shows criterion 3 failed, or
   `e2_refit` while its `checks` show a parameter at a bound or an infinite interval (which, by section 7, makes the
   fallback the primary model), or `fallback` while `e2_refit` passed. **Fix:** refuse `E1` unless
   `pf["e1"]` criteria 1-3 are all `True` and criterion 4 is recorded as passed; refuse `e2_refit` unless
   `pf["e2_refit"]["checks"]["no_free_parameter_at_bound"]` and every `finite_profile_interval` value are `True`;
   refuse `fallback` unless `e2_refit` failed those checks and the fallback passes its own. Record the check results
   in `provenance`.

5. **The test-only bypass is not tied to the test folders** (`score_external.py:451-457`). `score(check_repo=False)`
   cannot be reached from the command line, but any import (REPL, notebook, another script) can call it against the
   real paths and score without the date, protocol-hash, file-hash, committed/pushed and git-history checks.
   **Fix:** at the top of `score`, `if not check_repo and Path(D.SEALED).resolve() == REAL_SEALED.resolve(): raise
   SystemExit("check_repo=False is for temporary test folders only")`, with `REAL_SEALED` a module constant equal to
   `data.py`'s path (also refuse if `EXT` is the real `ARM / "results" / "external"`). Add a test that it refuses.

6. **Hash coverage misses modules that run at import and feed the score** (`score_external.py:73-77`).
   `baseline_aligned.py` and `baseline_sitar.py` import `fit_ac.py`, `evaluate_ac.py` and `baseline_meancurve.py`;
   `shape`'s offset is `C = F.C_LOG` from `fit_ac.py` (`baseline_aligned.py:33`; `baseline_sitar`'s SEED, df,
   starts and bounds are its own). `model/ailsa_craig/__init__.py` is also executed. None is hashed, so a change to
   `fit_ac.C_LOG` would change every score without tripping a precondition. **Fix:** add the four files to `HASHED`;
   better, in `preconditions()` (and in the dry run) compute the set of `sys.modules` files under `ROOT` and refuse if
   any is not in `HASHED`. Also record `sys.version` and the numpy/scipy/pandas versions in `dryrun_dev.json`,
   `SCORED.lock` and `scored.json`.

7. **A stale loader lock is not refused** (`score_external.py:453-467`). If `SCORING_LOCK.json` (or
   `SCORING_LOCK.used.json`) already exists, for example after a crash or power loss mid-run (the `finally` does not
   run when the process is killed, and this PC cannot stay on overnight), the loader is already open and the scorer
   silently overwrites it. **Fix:** pre-lock, refuse if `D.LOCK` or its `.used.json` sibling exists, and add both
   names to the git-history check. Write in the docstring what to do after a killed run (rename the lock by hand,
   commit `SCORED.lock` and whatever `scored.json` holds; never rerun).

8. **Unconverged sensitivity fits are scored without a flag** (`score_external.py:253`, `263-264`, `306-311`). The
   per-series-f0 fit's `success`/`at_bound` and the SITAR df 4 / 6 `success` go only into `provenance`; their blocks
   get an ordinary class. **Fix:** in `sensitivity_block`, add `"fit_success": ...` and, if false, set `"class":
   "not computable", "reason": "sensitivity fit did not converge"` (keep d and margin). Decide and declare this
   before hashing.

9. **The tests never run a successful E2 or fallback path** (`tests/test_score_external.py:47-69`, `191-201`). The
   fixture has only `primary` and `per_series_f0`; the E2 cases only check refusal. The E2 branch (`spec_for`, the
   Ea = 59 and theta checks at lines 216-219) is the one that will be scored. The dry run will exercise it once the
   decision file exists, but a unit test should too. **Fix:** add `e2_refit` (Ea 59.0) and `fallback` (Ea 59.0,
   `log_theta = log(M.AC["theta25"])`) entries to the fixture and run `score(check_repo=False)` once with
   `{"outcome": "E2", "model_key": "fallback"}`; assert `scored["spec"]["theta_fixed"]` and `ea_used == 59.0`; add a
   case where the stored Ea is 58.9 and the run refuses before the lock.

## Nits

10. `load_sealed` (`score_external.py:371-379`) hashes the raw bytes, then `D.load_external` reads the file again.
    Negligible race, but the scored values are not provably the hashed bytes. Parse `t_d`, `y_uL_kg_h`,
    `sd_dig_log` from the same `raw` after calling `load_external` (for the gate), and assert both agree.
11. `validate` (`score_external.py:365-366`) raises on any non-positive or non-finite `sd_dig`, which would discard
    the primary cold score although it does not use `sd_dig`. The sealed rules floor sd_dig at 0.01, so this should
    never fire; if you keep it, at least move the check so it only blocks the warm block. Also check
    `y > -0.1` (else `log(y + 0.1)` is NaN; the target would end "not computable" without saying why).
12. `test_repo_checks_on_by_default` (`tests/test_score_external.py:171-174`) passes because `SCORER_HASHES.json` is
    missing in the temp folder, not because any git check ran. Fine as a smoke test; name it accordingly or assert
    the message.
13. The self-test could also compare its stand-in numbers with the ones stored in `dryrun_dev.json` (rtol 1e-6),
    which would catch a library or environment change between the dry run and the scoring run.
14. If `os.replace` of the loader lock fails in the `finally` (file held open), the loader stays open; fall back to
    `unlink` and report it.
15. The closing message (`score_external.py:494`) should also name `SCORING_LOCK.used.json` (commit it with the lock).
16. `phase6_primary.py`: hard-coded `ARM` (line 21) and non-atomic `save()` (line 41-42, `open(OUT, "w")`); a crash
    during a write truncates `primary_fit.json`, which the scorer hashes. Use the scorer's `write_json` pattern.
    `read_json` in the scorer should pass `encoding="utf-8"`.

## Checked and correct

- **Sealed access order (focus 1).** `score()`: `SCORED.lock` absent -> `preconditions()` (date, protocol hash, file
  hashes vs `SCORER_HASHES.json` and `dryrun_dev.json`, committed/clean, pushed, lock not in history) -> `prepare()`
  (development only) -> `self_test()` (development stand-ins only) -> `os.path.exists` on the two sealed files ->
  `O_CREAT | O_EXCL` lock -> loader lock -> per-target load. `load_sealed` and `D.load_external` are reached only
  after the lock; `D.SEALED` is otherwise used only for existence. The dry run never touches `D.SEALED`.
- **After the lock (focus 2).** Per target, hash/load/validate/score sit in `try/except Exception`; warm and every
  sensitivity have their own `try`, so a warm or sensitivity failure keeps the primary cold block; `scored.json` is
  written atomically (mkstemp + fsync + `os.replace`) after each target, GIF first; the `finally` renames the loader
  lock on any exception. Remaining gaps are items 2, 3, 7 and 14.
- **Protocol arithmetic (focus 3).** Cold: `shape` (centred log(y + 0.1) RMSE), d = model - SITAR, margin 10 % of the
  SITAR shape score, classes as section 9, non-finite -> "not computable". Turning start = `t_br(20 C)` on the 20 C
  axis + 1 d, sensitivities +0 / +2 d (GIF only), one t_start for model and comparator; MIE t_start = 0 at 25 C, QSS
  C at f0. Model state at t_start from `state_at` (simulated from day 0, QSS start), prediction from that state with
  lab scale 1; the self-test confirms it equals `score.model_cold` to 1e-9. SITAR df 5 primary, df 4 / 6 with t_br
  recomputed from each curve (as declared), Arrhenius axis with the chosen fit's Ea (sign correct, kJ/mol in
  `sitar.py`, J/mol in `model.py` via `1000 *`), prediction evaluated from t_start and re-timed. Warm: model logit f
  ~ N(cold value, 0.5^2), log scale ~ N(0, 1), QSS C reset, sigma from the chosen fit; comparator shift ~ N(t_start,
  5^2), size ~ N(0, 1), residual SD from the SITAR fit; scored on points 3+; margin 10 % of the warm comparator.
  Warm naive = mean z of points 1-2, scored on 3+. Naive cold reported without a class. E1/E2 keys:
  `primary` = `Spec()`, `e2_refit` = `Spec(ea_fixed=59.0)`, `fallback` = `Spec(ea_fixed=59.0, theta_fixed=AC theta25)`,
  identical to `phase6_primary.py:107-110`; the stored Ea and theta are checked. `shared_f0` reads
  `f0:A3-F2-*` and the saved `weights` keys (series IDs), which match `fit.layout` under `per_series_f0`.
- **Stand-ins (focus 5).** GIF stand-in = A3-F2-20C points with t >= t_start, shifted to t - t_start; MIE stand-in =
  A3-F2-25C from day 0. Both go through the same `validate` and `score_target` as the sealed series.
- **Tests (focus 4).** `D.SEALED`, `D.LOCK`, `SE.P6`, `SE.EXT`, `SE.ARRAYS` and the sealed hashes are patched before
  every `score()` call and restored afterwards; `data.load_external` reads the module globals at call time, so the
  patch reaches it; the end-to-end run covers the lock, loader opening and closing, a NaN row and a negative time in
  the sealed format, the once-only refusal, a per-target hash failure that keeps the other target, and refusals
  before the lock. `check_repo` defaults to `True` and `main()` never passes it. No test path opens the real sealed
  folder.
- Recorded hashes: the frozen protocol and both sealed final hashes in the script equal
  `docs/momotaro_protocol_hashes.md` lines 20, 35, 36. Development CSVs: sd_dig minimum 0.01 and y >= 0 in all eight.

## Test run

`python -I tests/test_score_external.py` (run as a script, since `-I` drops the working folder from `sys.path` and
`-m unittest tests.test_score_external` cannot import `tests`): **8 tests, all OK, 459 s** (about 7.7 min on this
PC while other fits were running, not the 2 min expected). Nothing under `sealed\` was touched; the temporary folders
were under `D:\Connor's_Drive\Codex_Editing_downloads\momotaro\test_tmp`.
