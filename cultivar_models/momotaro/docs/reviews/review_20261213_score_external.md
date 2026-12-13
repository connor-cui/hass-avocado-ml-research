# Independent review: `evaluation/score_external.py` (2026-12-13)

AI-written (Claude), independent read-only review. Reviewed against `docs/momotaro_protocol_FROZEN_20261210.md`
(sections 7-10 and 13; SHA-256 76180f41... matches `momotaro_protocol_hashes.md`) and the helpers
`momotaro/score.py`, `sitar.py`, `model.py`, `fit.py`, `data.py`, plus `evaluation/phase6_primary.py`,
`tests/test_loader_lock.py`, `docs/momotaro_test_clusters.md`, `docs/momotaro_sealed_digitisation_rules.md` and the
12-10 sealed-digitisation row of the deviations log. Nothing under `sealed\` was opened, no external paper was read,
no other arm was opened, nothing was run except `sha256sum`/`file` on arm files. The script is at commit 8c53d3d,
"not yet reviewed or hashed"; `results/external/` and `results/phase6/primary_fit.json` do not exist yet.

**Verdict: NOT READY TO HASH.** 4 blocking, 11 should-fix, 6 nits. The core scoring arithmetic is right (see
"Checked and correct" at the end); the problems are ordering, fail-safety and items that can never be added once the
single run has happened.

## Blocking

1. **Sealed values are read before the E1/E2 check and before any development-side computation**
   (`score_external.py:118-127`, `51-62`, `87-91`). The docstring (lines 9-12) says the E1/E2 file is checked before
   any sealed value is read, but `main()` never checks it: it creates `SCORED.lock`, writes `SCORING_LOCK.json`, loads
   both sealed series (line 126), and only then `run()` loads the Phase 6 fit and opens `e1e2_decision.json`
   (line 56). If the decision file or `primary_fit.json` is missing or malformed, the run dies after the lock and after
   the sealed read. **Fix:** before the lock, check `e1e2_decision.json` and `primary_fit.json` exist and parse, that
   `outcome` is one of the known values, and build every development-side object (primary parameters, spec, SITAR fit,
   naive level, t_br(20 C), t_start per target, the model state at t_start) in a `prepare()` function. Only then
   create the lock and load sealed data. After the lock the script should do nothing except load, validate and
   evaluate.

2. **The E2 refit is run inside the scorer, and the calibration fallback is not handled** (`score_external.py:57-62`).
   (a) Section 10 allows scoring only after "the final primary development fit" is committed and pushed; under E2 that
   fit is the Ea = 59 refit, on which section 7 also requires the D1-D3 checks. Refitting it inside the scoring run
   means the scored fit was never committed, checked or seen before scoring. (b) The refit (8 starts, verify loop,
   `workers=1`) runs after the lock: a long step in the burned-run window, on a PC that may not stay on. (c) The
   `success` and `at_bound` of the refit are ignored. (d) Under the D2/D3 fallback, theta is also fixed at the Ailsa
   Craig value (`Spec(ea_fixed=59.0, theta_fixed=M.AC["theta25"])`); the script would silently score the wrong model.
   (e) The STATUS order is "dev dry run -> E1/E2 decision -> score", so the E2 path would run for the first time
   inside the locked run. **Fix:** Phase 6 (not the scorer) fits and saves the E2 refit and, if needed, the fallback
   fit in `primary_fit.json` (for example keys `e2_refit`, `fallback`, each with `params`, `success`, `at_bound`, D1-D3
   results), and `e1e2_decision.json` names which one is the primary model (`{"outcome": "E1"|"E2", "reason": ...,
   "model_key": "primary"|"e2_refit"|"fallback"}`). The scorer only loads that entry and rebuilds the matching `Spec`;
   it refuses an unknown outcome or key, and refuses if the chosen fit's `success` is false. Run the dry run after the
   decision file exists.

3. **No fail-safety after the lock: any exception burns the single run with no output** (`score_external.py:122-127`,
   `87-102`). Both sealed series are loaded before either is scored; results are written only at the end (line 101).
   A missing sealed file, a NaN row, an ODE failure in `model_cold`/`efflux_from_state` (raises `RuntimeError`,
   `model.py:98-99`), or a serialisation error loses everything, including GIF if MIE fails. **Fix** (concrete
   design):
   - Pre-lock: run `prepare()` (item 1), then an in-process self-test that calls the exact same `score_target()` with
     the same `res`, `spec`, `sfit`, `level` objects on development pseudo-targets: A3-F2-20C re-timed to the turning
     start (keep points with t >= t_start, set t' = t - t_start) at 20 C, and A3-F2-25C at 25 C from mature green.
     Assert every number is finite, `0 < f_at_start < 1`, warm optimisers returned finite values. Also check both
     sealed final CSVs **exist** (`os.path.exists` only; no read).
   - Then create `SCORED.lock` (write timestamp, git HEAD and the verified hashes into it), then `SCORING_LOCK.json`.
   - Post-lock, per target in a `try/except Exception`: verify the sealed file's SHA-256 against the recorded final
     hashes (GIF `a7895696...903872`, MIE `305d8541...ec79d3`, `momotaro_protocol_hashes.md` lines 35-36), load,
     validate (item S4), score; on error store `{"error": traceback}` for that target and continue. Write
     `scored.json` atomically (temp file + `os.replace`) after each target, GIF first.
   - `finally`: remove or rename `SCORING_LOCK.json` (item S5). Never retry automatically.

4. **Sensitivities and "also reported" items that must be in the one run are missing** (`score_external.py:93-99`).
   Because the external series can be scored only once, anything not computed now can never be reported without a
   second load. Missing:
   - SITAR **df 4 and 6** comparator sensitivities (section 8 item (4); section 9 "natural spline df 5, with 4 and 6
     as sensitivities"). Cheap: `SI.fit_sitar(series, ea, df=4/6)` pre-lock, report cold d/margin/class (and t_br,
     which depends on the SITAR curve) per df.
   - The **per-series f0** sensitivity, which section 8 explicitly defines for the external cold start ("the shared f0
     is replaced by the section-4-weighted mean logit f0 of the A3 series"); `score.shared_f0` already supports it.
     Needs the Phase 6 per-series-f0 fit saved beforehand (load, do not refit).
   - **Warm naive** (section 9: "mean of the first 2 points in warm start"): log RMSE on points 3+ of the constant
     `exp(mean(z[:2])) - 0.1`. Two lines.
   - **Registered (peak-aligned) mean curve** (section 9 "Also reported (no test)", as `baseline_aligned.py`): the
     protocol gives no Momotaro adaptation (temperature axis, peak anchor). Do not invent one at scoring time: either
     specify it now in the deviations log and implement it before hashing, or log "not computed: adaptation
     unspecified in the frozen protocol" before hashing.
   - Decide and log, before hashing, which of the other section 11 families (Ea prior SD 40 / flat, Ea_diff 10/30,
     kdiff 10/25, parent source, quality weights 1, A1 dropped, Student-t) are applied to the external check. Each is a
     development-only refit that can be done pre-lock and then costs one cheap evaluation after the lock. The current
     choice (turning anchor only) is not data-driven, but it is undeclared.

## Should-fix

5. **Hash coverage is incomplete** (`score_external.py:39-40`). Not hashed but used in scoring: the parent modules
   `model/ailsa_craig/baseline_aligned.py` (`shape`), `baseline_sitar.py` (spline, nll, cond modes) and
   `simulate_ac.py` (ODE, units); `momotaro/__init__.py` (sys.path set-up); the development CSVs in
   `data/development/final/`; `results/phase6/primary_fit.json` and `e1e2_decision.json` (the inputs that decide the
   model). Add them. Also assert the frozen protocol's hash equals the recorded `76180f41...060759` (hard-coded), so
   `SCORER_HASHES.json` cannot drift from the hashes file.

6. **Section 10 preconditions are not enforced by the script** (`score_external.py:105-125`). Add pre-lock checks:
   today <= 2027-01-31; `git status --porcelain` empty for every hashed file and `SCORER_HASHES.json`; HEAD contained
   in its upstream (`git branch -r --contains HEAD` non-empty, i.e. pushed); `results/external/dryrun_dev.json` exists
   and records the same hashes (have the dry run write them); `git log --all -- cultivar_models/momotaro/results/external/SCORED.lock`
   empty (the local lock file only guards this worktree; a fresh checkout would not have it). Commit and push
   `SCORED.lock` and `scored.json` immediately after the run.

7. **Silent NaN paths give a fake class** (`score.py:42`, `sitar.py:212-213`, `score.py:103-104`). If the SITAR rise
   is <= 0, `t_breaker` returns NaN; `model_cold` then takes the `t_start > 0` False branch and starts the model at
   day 0 without warning, while the comparator predicts NaN; `classify(NaN, NaN)` returns "no clear difference". Same
   for NaN observations. **Fix:** pre-lock assert `np.isfinite(t_br)` at 20 C and `sfit["success"]`; post-lock, if any
   score is non-finite, record `"class": "not computable"` with the reason instead of calling `classify`.

8. **`D.load_external` works but does no validation** (`data.py:303-312`). With the lock JSON the script writes
   (`{"series": [both IDs]}` at `D.LOCK`), the gate passes and the columns `t_d`, `y_uL_kg_h`, `sd_dig_log` match the
   sealed rules' final format, so loading will work. But unlike `load_development` it does not drop non-finite `y`,
   does not clip `t` at 0 (a day-0 point read at -0.01 d makes `efflux_from_state` integrate from a negative grid
   start and shifts the SITAR time), and does not check `series_id`. **Fix** (in the scorer, after load, so `data.py`
   need not change): drop non-finite rows, clip t to >= 0 as for development, assert `series_id` matches, n >= 3,
   `sd_dig` finite and > 0; record the cleaning in the output.

9. **The loader stays open forever after scoring** (`score_external.py:125`). `SCORING_LOCK.json` is never removed,
   so any later script or session can call `load_external` and re-analyse after seeing the result. **Fix:** remove or
   rename it (e.g. `SCORING_LOCK.used.json`) in a `finally` block; `SCORED.lock` remains the once-only record.

10. **Output cannot support any later figure or audit without a second load** (`score_external.py:77-99`). Store, per
    target: observed `t`, `y`, `sd_dig`; cold predictions of model, SITAR and naive; warm fitted curves; `temp_c`,
    `start`, `t_br`; SITAR diagnostics (`success`, `starts_agree`, `max_grad`); the chosen fit key; hashes, git HEAD
    and timestamp. Whether observed values may appear in the repository after scoring is a decision for the student;
    if not, write them to a separate git-ignored file next to `scored.json`.

11. **Section 13 wording** (`score_external.py:14`, `41-43`, `127`). `"counted": True` and "GIF (counted
    descriptively)" invite "counted toward G". Use a role field, e.g. `"role": "1 exploratory external lab (not
    counted as G)"` for GIF and `"role": "excluded by X3, shown for completeness"` for MIE, and label the output
    "Exploratory, after a failed go/no-go (logged deviation): external check" ("check", not "test").

12. **Hard-coded `ARM` path** (`score_external.py:30`). If the script runs from another checkout (after merge, or a
    recreated worktree), `sys.path` and `sha()` point at this worktree while `D.LOCK` follows the imported package.
    **Fix:** `ARM = Path(__file__).resolve().parents[1]` and assert it equals `momotaro.ARM`.

13. **The dry run does not exercise the code that will run after the lock** (`score_external.py:111-117`). It never
    touches the E2/fallback branch (see item 2), the lock writing or `load_external`; and the GIF stand-in uses
    development times from mature-green day 0 as if they were days from the turning start, so its numbers are
    meaningless even as a smoke test. **Fix:** re-time the pseudo-GIF series (item 3); add a test that points
    `D.SEALED` and `D.LOCK` at a temporary folder containing a development-derived CSV in the sealed column format and
    runs the full `--score` path end to end there (with `EXT` redirected), so the real sealed folder is never touched.

14. **Turning-offset sensitivity keeps only `cold_d` and recomputes warm needlessly** (`score_external.py:95-97`).
    Each call runs two warm optimisations that are thrown away (extra failure surface after the lock). **Fix:** add
    `warm=False` to `score_one` and store the full cold block (d, margin, class, t_start) for offsets 0 and 2.

15. **Fruit-mass sensitivity (section 8, 150/250 g) is silently absent.** Per the 12-10 deviations-log row, neither
    final series used the nominal 200 g (GIF: µg to µL at 20 C; MIE: x 1e6), so it does not apply; say so in the
    output ("not applicable: no nominal fruit mass used, deviations log 12-10") so the absence is documented.

## Nits

16. `open()` without `with` (lines 56, 58, 101, 118, 125). Works in CPython (refcount closes the file), but use
    `with` and atomic writes; the lock JSON must be flushed before `load_external` reads it.
17. Implementation choice 1 (weighted naive level) has no effect on the cold shape score: centring removes any
    constant, so the naive cold score is the centred RMS of the observed log values. Say so in the docstring.
18. `score.py:61`: `logit(f_cold)` is inf if `f_cold` rounds to 1.0 at the turning start; clip to [1e-9, 1 - 1e-9].
19. `score_external.py:98` drops `temp_c` and `start` from the stored row; keep them.
20. `sha()` normalises CRLF to LF (line 47); `score_external.py`, `data.py` and `fit.py` have CRLF endings, so their
    recorded hashes will not match a plain `sha256sum`. Write `SCORER_HASHES.json` with this same function (a small
    separate helper, not a third mode of the scorer) and note the normalisation in the hashes file.
21. Docstring lines 9-12 describe an ordering the code does not follow; update with item 1.

## Checked and correct

- Keys and signatures: development series dicts have `id`, `t`, `y`, `z`, `sd_dig`, `v`, `w`, `temp_c`
  (`data.py:296-300`, `279`); `FT.fit` returns `params` and `weights` (`fit.py:405-408`); `SC.model_cold` needs
  `res["params"]` always and `res["weights"]` only under `per_series_f0` (`score.py:19-26`); Phase 6 writes
  `primary.params` (`phase6_primary.py:171`). The E1 branch's `weights` dict matches `FT.fit`'s format.
- Comparator Ea: `SI.fit_sitar(series, res["params"]["ea"])` uses the primary fit's Ea in kJ/mol (59 under E2);
  `model_cold` converts to J/mol. `Spec(ea_fixed=59.0)` is in kJ/mol, matching `fit.py`.
- Turning start: `t_br(20 C) + 1 d` on the 20 C axis; sensitivities +0 d and +2 d relative to t_br, GIF only; MIE
  from mature green, t_start = 0, f0 with QSS C.
- Margins: 10 % of the comparator's cold shape score and of the warm comparator's warm score; classes as section 9.
- Warm score only when n > 2 (points 3 onward exist); model warm priors N(cold logit f, 0.5^2) and N(0, 1), QSS C
  reset, sigma from the primary fit; comparator warm shift prior N(t_start, 5^2), size N(0, 1), residual SD from the
  SITAR fit.
- Naive cold comparator: constant prediction, reported without a class.
- Nothing is chosen from external data: no test, interval or decision rule; MIE is scored but labelled.
- Dry-run safety: the dry branch returns (line 117) before the hash check and the lock; it calls only
  `D.load_development`; nothing in that path references `D.SEALED` or `load_external`.
- Lock: `os.open(O_CREAT | O_EXCL)` creates `SCORED.lock` atomically and fails if it exists; it is created before
  `SCORING_LOCK.json`, which is the right order.
