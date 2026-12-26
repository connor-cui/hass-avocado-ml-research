# Momotaro arm: status and resume point

AI-maintained (Claude). Updated in the same commit as every change of state, so any later session can resume from
GitHub. Last update: Sat 26 Dec 2026, 07:08 EST.

- **Arm branch:** `claude/momotaro-054e9b` (named by the app when it made this worktree; it replaces the brief's
  `momotaro-tomato`, see the deviations log). Push with `GIT_TERMINAL_PROMPT=0 git push -q -u origin HEAD`.
- **Worktree:** `D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b`
- **Starting point:** tag `cultivar-pipeline-v1` (commit b2e323c); checked as an ancestor of HEAD on 2026-12-08, so
  no reset was needed.
- **Instructions:** `docs/cultivar_session_brief.md` v3 (repository root, SHA-256 in `momotaro_protocol_hashes.md`)
  with the Momotaro values and the Momotaro cultivar block; the student's two adjustments (folder layout under
  `cultivar_models/momotaro/`, app-named branch) are in the deviations log.

## RESUMED Sat 26 Dec 2026, 07:08 EST (resume here): ungated steps after the coordinator's 12-26 request

- **Done and pushed:** tail and floor tests coded and declared before any fit (deviations log 12-26; `cens<L>`,
  `gate<E>` in `evaluation/eval_explore_variants.py`, sanity-checked); lag2 dropped (no completion can change the lag
  decision); Phase 10: `results/phase10/` (parameter table, figs 1-4, release manifest), `docs/momotaro_evidence_pack.md`
  (claim box), `docs/momotaro_ai_log.md` (updated; the student's chat messages are not copied into the public repo),
  `docs/momotaro_modelit_paper_SCAFFOLD.md` (13 sources checked against Crossref; recovery failure stated).
- **Waiting for mains power:** `tail_queue.sh` (downloads folder, pid in `tail_queue.pid`) starts phi0+btail2,
  phi0+btail3, cens0.1/0.2/0.3, gate1/2/4, two at a time, only while the PC is plugged in; it skips variants already
  saved in `results/phase6/explore_variants.json`. Stop it by creating `tail_queue.stop` in the downloads folder.
- **Still to do (ungated):** run the queue; check any Ea that leaves the bound with more starts; re-verify the
  fallback kclim interval (reviewer's 0.67-0.81 d-1); double critique of the new code and results; update
  `docs/momotaro_evaluation_report.md`, the evidence pack (section 7) and the scaffold (3.5) with the tail results;
  Code-Humanizer pass on the new scripts.
- **Open approvals (the student's decisions; listed here, not asked separately):**
  1. Scoring: one approval for the single `score_external.py --score` run (brief Phase 8).
  2. Before scoring: may a separate agent open the sealed files to check only their format (hashes, column names,
     series ids, usable numbers) and answer yes or no? (final scorer review, item S2)
  3. Before scoring: the brief needs `docs/cross_cultivar_pooling_protocol_FROZEN_<date>.md` in the main folder and
     its SHA-256 from the student. Only the DRAFT exists (checked 12-26), so scoring cannot happen yet.
  4. Release: the public repository already holds the student's first name (in the drive path, about 60 times in 50
     arm files, including 4 hashed files) and the Windows user name (4 times); whether and when to scrub them
     (after the external check, since hashed files are affected). Also check the J-STAGE terms for the two source
     papers and choose licences (`results/phase10/release_manifest.json`).

## SCORER HASHED, DRY RUN PASSED Tue 15 Dec 2026, 03:57 EST

- Phase 6 complete (all steps in `results/phase6/primary_fit.json`; commit 1ed286c). No model run is active.
- `results/external/SCORER_HASHES.json` written; `dryrun_dev.json` passed at 03:56 (hashes match, no unhashed modules,
  model_key fallback). Development stand-ins only, not a result. **The external check has NOT been scored.**
- 04:20: scorer tests pass (12 of 12). Final review: scorer code safe to run, no blocking code item. Its paperwork item
  (section 10) and the fallback kclim correction are in the last two rows of the deviations log.
- 05:05: primary Ea interval confirmed by many starts (upper limit 23.7). **Criterion-4
  failure confirmed at 06:01** (`profile_starts_decisive.jsonl`): all 4 truth-35 misses stand; do not resume the study.
- Still open before `--score`: whether a blind agent may check the sealed files' hashes and column names (review item S2; needs the
  student's or coordinator's OK). Stop `autosave.sh` first, push everything, send output to a file, use mains power.
- (Done, kept for the record) Before the single `--score`: rerun `tests/test_score_external.py` and finish the independent check of the fixes made
  after the second scorer review (`docs/reviews/review_20261215_score_external_final.md`). If the scorer changes,
  rewrite the hashes and repeat the dry run. Protocol deadline 2027-01-31.
- Open with the student: whether abstract D adds "and failed simulated recovery" (v5.6 is accurate either way).

## STATE Tue 15 Dec 2026, 01:46 EST

- **Decision written** (`results/phase6/e1e2_decision.json`, 13 Dec 22:48): **E2, calibration fallback**. E1 criteria 1-3
  fail; the E2 refit (Ea 59) fails D1 because its DEV log lab scale sits at its lower bound (objective 54.3 vs 13.0 for the
  free fit); the fallback (Ea 59, theta at the Ailsa Craig value) passes its checks (nothing at a bound, finite kclim
  interval) but fits poorly (objective 89.8, residual SD about 1.08 on the log scale, 1 of 8 starts reached the best).
- **Abstract D v5.6 unchanged and in the final set** (checked word for word against origin/ailsa-craig-tomato). Its
  within-lab numbers use Ea 59 with theta and kclim refitted, which is what protocol section 9 asks for under E2, so the
  fallback does not change them. Abstracts are due 15 Dec; only the student submits.
- The PC slept on a critically low battery from 14 Dec 14:53 to 15 Dec 01:41, so the runs barely moved. Both still alive:
  `phase6_primary.py 4` (log `phase6_run4.log`; on the E2 refit's theta profile, then its kclim profile and checks, its
  per-series fit, the primary theta/kclim profiles, the "both" sensitivity, the free per-series fit) and
  `phase7_recovery.py 4` (8 rows; one more miss at truth 59 or 90 fixes the criterion-4 failure).
- **CORRECTION 15 Dec 02:02:** the recovery early stop fired at 9 rows but is WITHDRAWN. The non-positive-definite Hessians
  come from the frozen finite-difference step (k = 0.05), at least for the primary fit; smaller steps give a valid Hessian
  (Ea SD 1.6). E2 stands on criteria 1 and 3. See the two 12-15 rows of
  the deviations log: from 02:25 `fail_already_fixed_at` uses a Hessian-free rule (interval misses only) and is valid again.
- **Next:** (1) DONE 02:50: criterion 4 failed, recovery stopped at 12 replicates (truth 35 missed in 4 of 4); do not restart it;
  (2) when Phase 6 prints `done`, commit, then `score_external.py --write-hashes` and `--dry-run-dev` (the hash covers
  `primary_fit.json`, so not before), commit and push, then `--score` once.

## RESTARTED Sun 13 Dec 2026, 22:35 EST, after the PC rebooted at 22:26 (nothing new had been saved since 21:47)

- Phase 6 runner reordered (commit f5336e9, no value changes): E1 criteria first (saved 22:35: criteria 1-3 all false,
  so E2), then the E2 refit with its theta and kclim profiles and checks, then `per_series_f0_e2_refit` (everything the
  external scorer needs), then the primary log_theta/log_kclim profiles, the "both" sensitivity, the fallback and the
  other per-series fits. Log `Codex_Editing_downloads/momotaro/phase6_run3.log`.
- `phase7_recovery.py 4` restarted (log `recovery_c4_3.log`), 7 of 150 rows; autosave restarted.
- The RESUMED section below is otherwise still accurate.

## RESUMED Sun 13 Dec 2026, 21:47 EST (student: "continue from where you left off")

Running as standalone hidden processes (survive an app crash; stop by ending the python processes):
- `evaluation/phase6_primary.py 4` (log `Codex_Editing_downloads/momotaro/phase6_run2.log`): continues from profile_log_kclim.
- `evaluation/phase7_recovery.py 4` (log `recovery_c4_2.log`): 7 of 150 rows done; early-stop rule as below.
- `autosave.sh` (commits result files every 20 min; stop with `Codex_Editing_downloads/momotaro/autosave.stop`).
The next-steps list in the section below still applies from step 2.

## STOPPED HERE: Sun 13 Dec 2026, 19:47 EST (by `date`). (superseded by the RESUMED section above)

The student asked to stop and commit everything. All Momotaro jobs and the autosave loops were stopped at 19:44;
nothing of this arm is running. Everything is committed and pushed on `claude/momotaro-054e9b`. Only untracked file:
`r.json` (not this arm's; leave it). Restart jobs only when the student clearly says to continue.

**Done today:** fit gate opened; primary fit (Ea 20.3 at the lower bound, profile 20 (cut) to 23.7, sigma 0.64); E1/E2
outcome E2 by criteria 1-3; within-lab checks both readings (E2: LOTO model better at 15 and 20 °C, about 3x worse at
25 °C; experiment folds: A3 to A1 worse, A1 to A3 no clear difference); identifiability map Ea 45-100 (cliff 62 kJ/mol at
f0 0.24); post hoc variants (phi0, drop01, offset c = 1.0 and 0.5: Ea stays 20-24); abstract D v5.6 (CURRENT, 298
words, in `docs/model_it_abstract_D_v5_DRAFT.md`; two fact-checks, humanizer read, committee-style referee review; sent
to the coordinating session for the final set on ailsa-craig-tomato).

**Interrupted (lost in-flight work, saved steps kept):**
1. `evaluation/phase6_primary.py 1` was on the kclim profile. Saved steps: primary, laplace, profile_ea,
   profile_log_theta. Rerun it; it skips saved steps and continues with profile_log_kclim, the E1 criteria (`e1`), the
   "both" sensitivity, then e2_refit, fallback and the per-series fits (the rerun needs the current code, which it has).
2. `evaluation/phase7_recovery.py 4` (criterion 4): 7 of 150 rows saved in `results/phase6/recovery_criterion4.jsonl`,
   all non-positive-definite Hessians. Rerun to continue (finished rows are skipped). Early-stop rule declared 18:36
   (deviations log): stop once `python -I evaluation/phase7_recovery.py summary` lists `fail_already_fixed_at`, then
   record criterion 4 as failed (outcome fixed at n replicates).
3. Exploratory `eval_explore_variants.py phi0+btail2` and `phi0+btail3` (tail-misfit test), stopped 19:14 for CPU; rerun
   either to start it again.

**Next steps, in order:**
1. Rerun 1 and 2 above (workers: the machine is shared; check load first; at most 4 workers per job).
2. When e2_refit exists: write `results/phase6/e1e2_decision.json` = {"outcome": "E2", "model_key": "e2_refit" (or
   "fallback" if D1-D3 fail), "reason": "E1 criteria 1-3 fail (Ea at the lower bound; Laplace SD not finite)"}.
3. When criterion 4 is fixed or finished: `python -I evaluation/phase7_recovery.py summary`, commit.
4. External check: `python -I evaluation/score_external.py --write-hashes`, then `--dry-run-dev`, commit and push, then
   `--score` exactly once (protocol section 10; deadline 2027-01-31). If it lands before 15 Dec, tell the coordinating
   session (one clause could be added to D; re-fact-check first).
5. Then the tail-misfit tests (phi0+btail, censored likelihood, gated tail) from `reports/Momotaro real fit misfit fixes.md`.
Autosave: delete `D:/Connor's_Drive/Codex_Editing_downloads/momotaro/autosave.stop` and run
`bash "D:/Connor's_Drive/Codex_Editing_downloads/momotaro/autosave.sh"` (standalone, hidden) to restart it.

## 19:14 STATE (superseded by the STOPPED HERE section)

- **Abstract D v5.5 is current** (`docs/model_it_abstract_D_v5_DRAFT.md`): 299 words, two fact-checks, humanizer read and a
  committee-style referee review; sent to the coordinating session, which holds it in the final set on ailsa-craig-tomato.
- **Within-lab checks:** E2 LOTO done (model better at 15 and 20 °C, about 3x worse at 25 °C); E2 experiment folds finished
  in the log at about 18:30; check that `results/phase6/within_lab_checks.json` has `e2_experiment_folds`.
- **Criterion-4 recovery** (`evaluation/phase7_recovery.py 4`, still running): 5 of 150 rows, all with non-positive-definite
  Hessians. Early-stop rule declared at 18:36 (deviations log): stop when `fail_already_fixed` lists a truth, then record
  criterion 4 as failed (outcome fixed at n replicates). Check: `python -I evaluation/phase7_recovery.py summary`.
- **Machine oversubscribed** (processor queue about 90; each process about 10 % of a core; other arms' jobs hold most cores).
  The phi0+btail2 and phi0+btail3 variants were stopped at 19:14 to give the recovery study CPU; restart them later with
  `python -I evaluation/eval_explore_variants.py phi0+btail2` (resumable per variant).
- **Phase 6 runner** (`evaluation/phase6_primary.py 1`) is still on the kclim profile; when it finishes, rerun it to add
  e2_refit, fallback and the per-series fits, then write `results/phase6/e1e2_decision.json` (E2, model_key e2_refit unless
  D1-D3 fail).
- Then: `score_external.py --write-hashes`, `--dry-run-dev`, commit and push, and `--score` once.

## ~16:30 STATE
- Real fit: Ea 20.3 at bound, profile 20 (cut)-23.7, theta profile closed -> E2 (criterion 3). Diagnosis
  `docs/momotaro_phase6_diagnosis.md`; fix plan `reports/Momotaro real fit misfit fixes.md`.
- Within-lab LOTO (E1 reading): model 0.57/0.71/0.94 vs SITAR 0.69/0.95/0.31 (held out 15/20/25 C); E2 block running.
- Identifiability map (noise-free, f0 0.24): width 12 at Ea 59; 37-47 once 15 C cannot take off (Ea 70-100);
  prior pulls 2-10 low; intervals stay closed. "About 85" in the drafts -> cliff between 59 and 70 at this maturity.
- Running: Phase 6 (old code; rerun afterwards to add e2_refit, fallback, per-series fits), criterion-4 recovery
  (`evaluation/phase7_recovery.py 4`, resumable), offset sensitivity c=0.5/1.0, variants phi0/drop01, map Ea 45.
- Paused: lag2 at 18/32. DROPPED 12-26 (deviations log): `both` wins the lag rule under every completion.
- Scorer: rewritten, two reviews, all fixes in (12 tests pass). Before scoring: Phase 6 rerun -> e1e2_decision.json
  (E2, model_key by D1-D3) -> `score_external.py --write-hashes` -> `--dry-run-dev` -> commit/push -> `--score` once,
  only after criterion 4 finishes (section 10).
- Autosave loop commits result files every 20 min; stop it by creating
  `Codex_Editing_downloads/momotaro/autosave.stop`.

## ~15:40 PRIMARY FIT RESULT ( details `docs/momotaro_phase6_diagnosis.md`)
- Ea_clim mode 20.3 kJ/mol = lower bound; sigma 0.64; Laplace SD n/a -> **E2 by criterion 3** (decision file to be
  written once the runner finishes criteria 1-3; profiles, E2 refit, fallback and per-series-f0 steps follow).
- Cause: A3 15/20/25 C peak on days 7/7/6 (onset day 2 everywhere). Misfit: 39 % pre-burst baseline, 41 % tail.
- Deep research on the failing components running (`research_notes/Momotaro real fit misfit fixes/`).
- Abstract D v5: outcome C by the pre-committed rule; rewrite after profiles.

## ~15:00 FIT GATE OPENED; PHASE 6 RUNNING
- Gate: Micro-Tom froze 12-13 02:18 (commit 455bd6b, per its session) and the student confirmed a real-data fit
  ("more than simulation only and having some validation is the best"); record `results/phase6/GATE_OPEN.json`.
- Running: `evaluation/phase6_primary.py 1` (log `Codex_Editing_downloads/momotaro/phase6_run.log`; each step saved to
  `results/phase6/primary_fit.json`; rerun resumes).
- Next once the primary fit is saved: `evaluation/phase7_recovery.py 4` (criterion 4; resumable; coverage reps first),
  then write `results/phase6/e1e2_decision.json` by the section 7 rule; LOTO and experiment folds (`momotaro/checks.py`).
- External check: `evaluation/score_external.py` drafted (dry-run / score-once). Protocol order before scoring:
  independent review (running) -> fixes -> `results/external/SCORER_HASHES.json` -> dev dry run -> E1/E2 decision ->
  score once. Never open the sealed folder by hand.
- Abstract goal: `docs/abstract_D_end_goal.md`; research notes in `research_notes/Momotaro abstract novelty and gaps/`
  (report being written to `reports/Momotaro abstract novelty and gaps.md`).

## 08:30 UPDATE: struct batch finished, rule applied, lag batch running
Lag batch complete (12:10, 32/32); lag2 running (14 of 32 by 13:52). Struct batch complete at about 08:15 (80/80 fits, no errors). Logged rule applied: **W = "both"** (timing tau 0.3 plus
maturity s_f 0.5; worst-case coverage 8/8 vs 5/8 and 4/8). Report 5i written. Running now: `eval_time_re.py lag 4`
(log `Codex_Editing_downloads/momotaro/lag_run_20261213.log`; rows saved as each fit finishes). Next: `lag2 4`, then
apply the lag rule, then `eval_calib.py run both scale59 4` etc. (queue below, with "<struct winner>" = both).

## STOP POINT 2026-12-13 05:10 (usage limit reached)
The struct batch was still running (4 workers, started 00:53, no new row saved yet because the PC was shared with
other projects; finished fits flush when the earliest job ends). Resume: if its process is gone, rerun the command
below (it skips saved rows), then follow the queue. Since 04:00: lot-level clock option and design check (report
8d), two independent reviews acted on (`docs/reviews/review_20261213_lotclock_8d*.md`), lot-clock study rule logged
and made decidable before any lot-clock row, `lotscale` scenario and `lotref:<model>` comparison added, one row per
(scenario, rep) in all summaries, figure `results/evaluation/fig_overnight_8b_8d.png`. Fit gate still closed.

## RESUMED 2026-12-13 (student's go-ahead; overnight work until 09:00 at the student's request)

**Running:** resume step 1, the struct batch, with **4 workers** (the Hass MCMC uses 8 of 14 threads); log on D:
`Codex_Editing_downloads/momotaro/struct_run_20261213.log`. Each fit is saved when it finishes (rows are written in
job order, so a finished fit waits for slower earlier ones; later batches now save each fit as it finishes). The PC
is shared with several other projects' runs tonight, so each worker gets well under one core: the struct batch will
probably not finish by 09:00 (no struct row saved yet at 04:10; the 34 remaining fits need about 5 h of full CPU).
If the PC was turned off, rerun:
`C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I evaluation/eval_time_re.py struct 4`.

**Done overnight (all synthetic, all committed):** diagnostic metrics sweep (report 8b, weaknesses W1-W4); new-lot
peak study (report 8c: the 15 C new-lot peak sits at the take-off threshold); second deep research
(`reports/Momotaro bias lag and threshold fixes.md`); new code with tests: per-series lag random effect
(`Spec.shift_re_sd`), grid profile + calibration study driver (`eval_calib.py`), new-lot mixed prediction
(`momotaro/predict.py`), random-effect effective-df / REML-type sigma diagnostic, Laplace vs quadrature check
(`fit.re_marginal`, `eval_aghq.py`). Designs and selection rules for the calibration and lag studies logged before
running (deviations log 12-13 rows). Two independent critiques of the overnight work done and acted on: code
review (`docs/reviews/code_review_20261213_overnight.md`; one bug fixed, report 8c corrected) and referee check
(`docs/reviews/referee_20261213_8b_8c.md`; report 8b revised, calibration and lag rules repaired before any of
their rows existed). Later: high-Ea design check and a lot-level clock option (report 8d; `Spec.time_re_level =
"lot"`, sensitivity only, tested); at Ea >= 85 no colder or longer data help, riper lots split across 17.5/20/25 C do,
and one clock per lot keeps most of the Ea precision that per-series clocks lose.

**Queue after struct (in order, one study at a time, max 4 workers):** (a) struct summary + scoreboard + metrics
sweep, apply the logged rule, write report 5i; (b) `eval_time_re.py lag 4` then `lag2 4`, apply the lag rule;
(c) `eval_calib.py run <struct winner> scale59 4` (no fallback model), then `shift59`, then `scale90`; (d) `eval_time_re.py lotclk 4` then `lotref:<chosen model> 4`
(rule logged); (e) delta band `sh10`/`sh30`.

**Where the work stands (all synthetic):** timing random effect built and evaluated (report 5e-5h); per-series
maturity random effect built (`Spec.f0_re_sd`); Laplace-corrected profile option built (`profile_interval(...,
laplace_re=True)`); deep research done (`reports/Momotaro random effect fixes.md`); two independent critiques done and
acted on (deviations log 12-12 rows); tau = 0.3 (band 0.2/0.5), never lowered.

**Interrupted job:** structure study `evaluation/eval_time_re.py struct` (timing-only `re30`, maturity-only `mf05`,
both `both`; under scale 0.1 / 1-day lag / f0 offset 0.3, plus `both` with no perturbation). 46 of 80 fits saved in
`results/evaluation/time_re_recovery.jsonl` (4-5 of 8 per cell); the scoreboard flags these cells INCOMPLETE. Its
selection rule is fixed in the deviations log (12-11 maturity row) and must not change.

**Resume, in order:**
1. Restart the struct batch (resumable; skips saved rows; run alone, memory is tight; about 8-12 h, maturity fits
   take up to 100 min each), from `cultivar_models/momotaro`:
   `C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I evaluation/eval_time_re.py struct 5`
   Commit partial rows every few hours.
2. When done: `python -I evaluation/eval_time_re.py summary` and `python -I evaluation/scoreboard.py`; apply the
   pre-written selection rule; write report section 5i (paired with the earlier frozen/re10 rows on reps 0-7; report
   prior-free errors and median interval scores too); commit.
3. Calibration study (research report rec.): bootstrap-calibrated profile cut-off and the `laplace_re` profile for the
   chosen structure at Ea 59 and 90; add a batch to `eval_time_re.py`, log its design first.
4. Then: tempered sampler with 4+ spread-out ensembles (research report), and update report section 9 and this file.

**Open questions for the student:** none blocking. Still waiting on you: the hypothesis file and the fit-gate
confirmation (below).

## Step table

| Phase | State | Output |
|---|---|---|
| 0. Claim page | **APPROVED 12-08** (revision 4, SHA-256 f1eea4d5...dedf789), by the AI under the student's conditional delegation after two independent AI reviews. Hypothesis: the student's, in `docs/momotaro_hypothesis_STUDENT.md`, due before reading the Phase 1 inventory | `docs/momotaro_context_and_claims.md` |
| 1. Inventory, metadata only | **done 12-08** (searches, design checks, independent recheck, point counts; hashed) | `docs/momotaro_inventory.md`, `data/inventory/` |
| 2. Protocol, go/no-go | **NO-GO 12-08 accepted 12-10** (delegated). Path: single-lab calibration (N2) + exploratory check on GIF (MIE excluded, X3). Protocol **revision 9**: 7 independent reviews; the last one MEETS AFTER MINOR FIXES, all applied; text ready to freeze | `docs/momotaro_protocol_DRAFT.md` |
| 3. Test lock-away and freeze | **FROZEN 12-10** (approved by the student; hypothesis missing, logged) | `docs/momotaro_protocol_FROZEN_20261210.md`, `docs/momotaro_test_clusters.md` |
| 4. Digitisation | **sealed: done 12-10** (2 passes + comparator + pass 4; GIF06 12 points, MIE01 14 points; X7 not met; hashes only). **Development: done 12-10** (passes A and B, merge, pass 3 on disputes; final points A1 T1-T5 22/22/21/22/18, A3 15/20/25 C 19/15/15; N = 154) | `docs/momotaro_sealed_digitisation_rules.md`, `docs/momotaro_dev_digitisation_rules.md`, `data/development/` |
| 5. Code | **written and dry-run on synthetic data 12-10**: model wrapper, loader with scoring lock, fit (alternating least squares, 8 parallel starts, Powell convergence check), Laplace SD and Ea profile, adapted SITAR, recovery driver (unclipped noise), leave-one-temperature-out and experiment folds, scorer. All tests pass. Convergence check repeated up to 3 Powell rounds (12-10) | `momotaro/`, `tests/` |
| 6-10 | not started (fit gate below) | |

## Latest results

None on Momotaro data: no fit has run on it (gate below). Development values are final; external values are sealed (hashes only).

Synthetic dry run only (made-up data with true Ea 70 kJ/mol on the development design, 2 replicates per truth; not evidence about Momotaro): recovery estimates 35.8, 36.9 (truth 35); 40.2, 59.2 (truth 59); 62.7 (Hessian not positive definite) and a convergence failure (truth 90). Leave-one-temperature-out and experiment folds run end to end. Diagnosed (synthetic): the truth-90 convergence flag was a one-round check (fixed; the replicate now converges and its profile interval covers 90). The other truth-90 replicate is a genuine kinked optimum with a non-positive-definite Hessian: at high Ea the 15 C series cannot take off and f0 sits on the 20 C threshold. Criterion 4 may therefore fail at truth 90 on the real design; that would be a real result (E2 fallback), not a code fault.

## Gate-free evaluation and research (12-10, student's request "give a ton of evaluation metrics ... refine")

- Evaluation report: `docs/momotaro_evaluation_report.md` (data quality, design identifiability, prior predictive,
  threshold mechanics, synthetic recovery, uncertainty methods, synthetic within-lab checks, ranked diagnosis,
  refinement table). Scripts in `evaluation/`, outputs in `results/evaluation/`.
- Literature review (deep research, 4 notes + report): `reports/Ethylene model identifiability methods.md`,
  `research_notes/Ethylene model identifiability methods/`. 12-item action list; items 1-5 under way.
- Headline diagnosis: 99 % of the Ea information is the A3 15 C series; above about 85 kJ/mol no 15 C climacteric
  is possible, so high Ea is unidentifiable; Laplace is overconfident; priors put most mass on "no climacteric".
- Done 12-11 (synthetic only): recovery at the real design (bias within 7 %, 1/36 failures, coverage 31/36);
  160-start study (the frozen 8 starts found the best basin in 6/6 datasets; no deviation needed); 3000-step MCMC
  test (not converged, split R-hat 1.55: posterior slides onto the flat high-Ea ridge; profiles stay the method).
- Timing-noise recovery done 12-11: a 10 % between-series timing spread raises the Ea SD from 3.5 to 19 kJ/mol
  and drops coverage to 4/12, with residuals barely changing. Most serious weakness found; proposed fix is a
  labelled after-gate sensitivity (per-series random time-scale). Run one study at a time (memory is tight).
- Timing random effect built and evaluated 12-11 (synthetic only; report 5e-5h, scoreboard
  `results/evaluation/scoreboard_synthetic.csv`): per-series log time-scale, off by default, frozen objective
  unchanged (`tests/test_time_re.py`). At 10 % timing spread: Ea SD 19 -> 5.2, coverage 4/12 -> 11/12; at Ea 35
  8/8 with no bias; at Ea 90 covers 8/8 but both models read ~18 low. Partial fix only for a 1-day lag (7/12,
  -6 bias) or per-lot ripeness offset (8/12). tau too small is the costly error; provisional tau 0.2 (deviations
  log). Ranked diagnosis rewritten (report section 8). Next: deep research on lag/ripeness random effects, tau from
  literature, sampler; then a double independent critique.
- Deep research 12-11 done: `reports/Momotaro random effect fixes.md` (notes in
  `research_notes/Momotaro random effect fixes/`). tau raised to 0.3 (band 0.2/0.5; deviations log). Built a
  per-series maturity (logit-f0) random effect (`Spec.f0_re_sd`, off by default, tests pass). Running: structure study
  `evaluation/eval_time_re.py struct` (80 fits, resumable; selection rule logged before it ran). Still to do from the
  report: Laplace-marginal profile, bootstrap-calibrated profile cut-off at Ea 59/90, tempered sampler with 4+
  ensembles, double independent critique; check from the A3 source's methods whether its three series are one split lot.
- Candidate methods not in the frozen protocol: `momotaro/sampler.py` (ensemble MCMC). Anything adopted for the
  real run must be logged as a deviation or labelled sensitivity before the gate opens.

## Gate before the first fit (brief Phase 3)

2026-12-10: the coordinating session reports that the Micro-Tom arm has **not** frozen a protocol or stopped at a
go/no-go (still Phase 1; last commit 55f16d6). No Momotaro fit may run until it does **and the student confirms it**.
Review, freeze and digitisation may continue.

## What waits on the student

1. **Write your hypothesis** in `docs/momotaro_hypothesis_STUDENT.md` (your own words; do this before reading
   `docs/momotaro_inventory.md`). The freeze went ahead without it (logged); written now it is labelled post-freeze.
2. ~~Say yes or no to the Gifu deviation~~: **approved 12-10** ("yes, but if you have to download stuff, do it on
   disk d"). Downloads go to `D:\Connor's_Drive\Codex_Editing_downloads\momotaro\`.
3. **Confirm the Micro-Tom arm has frozen or stopped** (when it has). No Momotaro fit runs before that.
4. A subagent installed PyMuPDF into a temporary scratchpad environment without asking (outside the project);
   logged as a process deviation.

## How to resume

1. Open this worktree (or check out the branch above). Read this file, then `README.md` in this folder.
2. If Phase 0 is approved and its SHA-256 is in `momotaro_protocol_hashes.md`, start Phase 1 as the brief says
   (metadata-only inventory; possible test papers only through a metadata-only subagent).
3. Never open the Micro-Tom arm's branch, worktree, sealed folder or results.

## Proposals outside this arm (not this arm's work)

None yet.
