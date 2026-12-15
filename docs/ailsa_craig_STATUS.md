# Ailsa Craig work: status and resume point

AI-maintained (Claude). Updated and committed as often as possible, so work can be resumed from any device or
session by reading this file on GitHub. Branch: `ailsa-craig-tomato`. Last update: 2026-12-13 19:45 EST (from `date`). Earlier "23:20"/"23:45" labels were estimates, see the
deviations-log time-stamp correction.

## Google Doc of all abstracts (2026-12-13 22:44 EST)

At the student's request, the Google Doc "conference title abstracts" (student's Drive) holds seven candidate abstracts,
one per tab, ranked by an independent AI referee: 1 H, 2 A, 3 D, 4 E, 5 X1 (three cultivars), 6 X2 (Ailsa Craig error
budget), 7 X3 (Micro-Tom), plus a notes tab (no per-person limit; recommended set H + A + D; X1 never with A, D, X2 or X3;
X2 never with A). X1-X3 are new: `docs/model_it_extra_candidates_DRAFT.md`, fact-checked in
`docs/reviews/model_it_extra_candidates_review.md` with its must-fix texts applied. Every tab was read back and matches
`docs/model_it_conference_abstracts_gdoc_copy.md` exactly. Nothing submitted. If any abstract text changes, update the Doc
tab too.

**Update 2026-12-15 02:09 EST:** the student has rewritten every tab in the Doc, so the Doc is now the current text and the
local drafts are older. Read the Doc before editing it. Snapshot: `docs/model_it_gdoc_student_revision_20261215.md`.
Citations (Gwanpua 2018, Erickson and Yamashita 1964, Strogatz 2024, Saltelli 2010) were added to tab 1 and it was cut
from 308 to 297 words, counted by spaces.

**Update 2026-12-15 02:50 EST:** abstract 1 was then revised several times with the student (299 words, new title). Tabs 2 and 3 were
rewritten in the same style, fact-checked by an independent reviewer and given ISHS reference lists (300 words each).
Nothing has been submitted by Claude. The latest text of each is at the end of the snapshot file.

**Update 2026-12-15 03:10 EST:** abstract 2 rewritten again at the student's request with the model kinetics, fitting method and named
benchmarks. A second literature search (15 Dec) found no study that breaks the full novelty claim; the scope words
"mechanistic", "ethylene", "cross-species" and "laboratories excluded from training" must stay.

## >>> EXACT RESUME POINT (2026-12-13 19:45 EST): STOPPED HERE ON THE STUDENT'S REQUEST <<<

Start here. Everything for this branch is committed and pushed to `origin/ailsa-craig-tomato`.

**Update 2026-12-15 04:28 EST:** abstracts 3 to 7 rewritten in the Doc in the style of the student's edits to 1 and 2 (bodies of 3 to 7, titles of
3, 5, 6 and 7). All are at or under 300 words. Current text and sources: end of `docs/model_it_gdoc_student_revision_20261215.md`.
Nothing submitted by Claude. 2026-12-15 04:51: the simulation-recovery clause was taken out of abstract 3 while those runs are rechecked.

**Update 2026-12-15 05:01 EST:** abstracts 3 to 7 rebalanced (plain versus technical) after the student's feedback, reviewed and fact-checked.
All at or under 300 words. Nothing submitted by Claude.

**Update 2026-12-15 05:13 EST:** abstract 3 rebuilt around the climacteric threshold and the experiment design recommendation, with a new
title. Nothing submitted by Claude.

**Abstract set** (`docs/model_it_2027_abstracts_DRAFT.md`; due 15 Dec, the student submits from their own ROSA account):

| Abstract | Status | Preference |
|---|---|---|
| A (Ailsa Craig) | v5.1 FINAL: referee "accept, oral likely", fact-checked | Oral |
| H (Hass) | v6.1 FINAL, from the Hass session (main 4dedc21) | Oral |
| D (Momotaro) | v5.6 FINAL (Momotaro 6b2c72c), real data, both within-lab halves reported | Poster |
| E (Hass ML) | WAITING: the Hass session's C1-C3 reference-repair runs (main branch) | Poster/oral |

- Set notes 1-15: `docs/model_it_abstract_set_notes_20261213.md`. They cover the A/D overlap and the questions to
  prepare for D.
- v5.2 and a v5.3 idea for A were considered and rejected (oracle/test-A provenance; the clean four-lab result is too
  qualified).

**Tonight's results** (all dev-only, declared first):
- Error budget: `docs/ailsa_craig_error_budget_RESULTS_20261213.md`, including section 4, the clean four-lab repeat.
  Kinetics transfer is 9 %, mostly from the one 25 °C lab. An independent rerun reproduced every fit.
- Onset report: `reports/Ailsa Craig onset prediction fixes.md`.
- Integrity: the deviations log has a time-stamp correction row. All time stamps now come from `date`.

**Resumed 2026-12-13 21:47 EST** (the student restarted all arms; Momotaro, Micro-Tom and Hass sessions are busy again):
- **E:** `main` has not moved since 16:45. The Hass C1-C3 repair runs are dead: no processes are running and no
  outputs exist after repair_B5 and repair_2b_all. I told the Hass session (21:47). E stays at the current pooled
  version (300 words) unless E v6 arrives verified before 15 Dec.
  Hass reply (2026-12-13 21:47 EST; main 5810f38): it will rerun C1-C3 on 14 Dec in one mains-powered daytime slot,
  with the same seeds and per-chain checkpoints (Amendment 3), about 3-4 h per batch. **Cut-off: 15 Dec 12:00 EST.**
  If C1-C3 are not finished and fact-checked by then, E stays exactly as it is. Its "both series with an adequate
  reference" clause is accurate without them. If they finish, E v6 changes only the Eaks clause; verify it, then swap
  it in. The optional k_diff wording swap is skipped, to keep the fact-checked text. H v6.1 is unchanged (a378e49).
- D v5.6 and the Micro-Tom state are unchanged since the stop. A Micro-Tom LOLO run (sens_sd) restarted at 21:46.

**On resume, do in order:**
1. **E:** check `origin/main` for the Hass session's E v6 (`docs/hass_abstracts_v6_DRAFT.md`), which follows C1-C3
   in `model/hass_direct_ml/results_reference_repair/batch_log.md`. Verify it, then swap it into the set.
2. **D:** if Momotaro sends a newer D (the outside-lab clause, only if its scorer runs before 15 Dec), verify it from
   branch `claude/momotaro-054e9b` and swap it in.
3. **Micro-Tom** (branch `claude/micro-tom-f6191f`): add a clause only if its numbers are final and verified by the
   evening of 14 Dec.
4. **Student actions** (set notes): confirm the deadline in ROSA, check Young Minds eligibility, edit and own each
   text, submit.
5. **Optional dev work, not for the abstracts:** the test-C onset measurements need the student's OK for an
   exploratory plan.

**Not committed here, on purpose:**
- Hass files (`model/hass_direct_ml/`, `docs/hass_*`, `reports/SUMMARY.md`, `figures_cfp/`, `model/hass_*`,
  `reports/combined_results_table.md`, `reports/reproduction_check.md`, `model/plot_style.py`): they belong to the
  Hass session and main.
- `tmp_downloads/`: downloaded paper text, which may be copyrighted.

**Linked sessions:**
- Momotaro: `local_32ef7163...`. Stopped and pushed at 19:48 EST (042fad4). No runs alive: Phase 6 was on the
  kclim profile and recovery had 7/150 rows, both restartable from saved steps. Its rerun commands and pending list
  are in the "STOPPED HERE" section of its STATUS. D v5.6 is final. Confirmed 2026-12-13 19:49 EST.
- Micro-Tom: `local_e411c6eb...`. Stopped cleanly and pushed at 19:47 EST (154266a). No runs alive. Its restart
  command is in its STATUS: resume at sens_sd2; 5 verdict sets are left. Abstract-ready: the declared dev result,
  1 tie and 2 losses vs SITAR. A hedged exploratory clause is also available: with onset set from the peak day,
  0.52 vs 0.58, a draw. Confirmed 2026-12-13 19:49 EST.
- Both arms are stopped and pushed. Their background runs are off until resumed.

## MODEL-IT ABSTRACT A, 2026-12-13 afternoon (student: make the abstracts as strong and novel-sounding as the results allow)

- End goal: `docs/model_it_abstract_A_end_goal_20261213.md`. Deep research: `reports/Abstract A strengthening paths.md`,
  covering a novelty audit (about 108 citing records), Model-IT framing and an inventory of unused results.
- **A v5.1 is the final A** in `docs/model_it_2027_abstracts_DRAFT.md`, after an independent referee review (accept,
  oral likely) and a fact-check, with every must-fix applied. The change log is in `docs/model_it_abstract_A_v5_DRAFT.md`.
- Set-level recommendation and cross-arm notes: `docs/model_it_abstract_set_notes_20261213.md`. H v6.1 has been
  swapped in. E and D wait for their sessions.
- Dev analyses this afternoon:
  - Peak timing: the model is mid-pack (1.60 d vs aligned mean 1.35 d), so it is not an abstract claim.
  - Rise/fall asymmetry: observed median 3.1, the model's forecast rise is about half as steep. Not used in v5.1.
  - Deviations log rows 15:30-17:20, including two corrections: the six-lab set contains the test-A labs.
- **Evening: which model part fails** (dev only, every check declared first). Results note:
  `docs/ailsa_craig_error_budget_RESULTS_20261213.md`; deep research: `reports/Ailsa Craig onset prediction fixes.md`.
  - The kinetic rates transfer between labs: about 1 % of cold error, confirmed by a perturbation control.
  - Cold error comes from onset (14-47 %), lab level (23-46 %) and a structural floor (28-43 %).
  - The capacity variant cuts the floor by a third and wins with an oracle onset, but loses in cold start through its
    onset rule.
  - Early readings make forecasts worse than cold in 4/5 labs. Censoring the low ones does not rescue it (negative).
  - No maturity covariate exists for most of the 13 source series.
  - Averaging over the onset spread is already in the official cold rule, so it was not retested.
  - Next: measure onset in test C (harvest age, colour, mass, jar volume, day-0 reading). That needs the student's OK
    for an exploratory plan alongside the test-C addendum. The capacity variant goes in as a declared secondary in a
    future locked test, not test B.

## OVERNIGHT 2026-12-13: diagnostics, research and fix study (development data only)

Under the student's overnight instruction (work through to 9:00, take many metrics, find what is wrong, research fixes,
start fixing). Nothing here touches test B or re-scores test A.
1. Metric battery on the 6-lab dev LOLO: `model/ailsa_craig/diagnostics_dev6.py` -> `results/ailsa_craig_diagnostics_dev6/`
   (ecf6705). Diagnosis: `docs/ailsa_craig_diagnosis_20261213.md` (db86e70; finding 5 corrected in cfe8e52: per lab, v2
   0.885 beats naive 0.976 and template 1.052; the pooled-point figures were the ones close to naive).
2. Deep research: `reports/Ailsa Craig diagnostic fixes.md` + 5 notes (d0e693c). Key result: at fast gas exchange the
   transferred model can only make a mirror-image (time-symmetric) peak, which explains the slow rise, the too-high
   start and the runs of same-sign residuals.
3. Fix study, plan first (045f1be): `docs/ailsa_craig_fix_study_PLAN_20261213.md`. Variants declared before any result in
   `results/ailsa_craig_fixes/variants.csv` (15bb16d, e99a40d, round 2 85b8b32; budget deviation logged). Harness
   `model/ailsa_craig/fixes_lolo.py` (frozen modules imported, not edited). **Running** in the background, one variant at a
   time, each auto-committed: base, lag, cap, ea_prior, hill, hill_lag (hier and conformal are computed from the same fits).
   **If the PC stopped:** rerun the missing variants with
   `.venv/Scripts/python.exe -I model/ailsa_craig/fixes_lolo.py <variant> --workers 3 --starts 8`.
   **Done (04:50):** all variants run; results note `docs/ailsa_craig_fix_study_RESULTS_20261213.md` (3dc9c16). No variant
   adopted: lag/hill/ea_prior collapse to base; `cap` (capacity f^m) cuts training log-RMS 26 % and fixes the 25 C rise, but
   is not better per lab out of sample (+0.028, CI -0.15 to +0.21). Two independent critiques running; fixes from them next.

## TEST-B STEP 3 COMPLETE (2026-12-13 04:02)

All plan steps a-g done and committed: T22 fit/lolo/sitar/baselines/directions/margin, bootstrap bank (389 Gwanpua + 389
SITAR refits), provisional test-C simulation, T19 and T25 sensitivity sets, and the freeze (`results/ailsa_craig_testB_step3/MANIFEST.json`,
record `docs/ailsa_craig_testB_step3_FROZEN_FITS_20261213.md`, hash section appended to `docs/ailsa_craig_protocol_hashes.md`).
Development directions: cold, Gwanpua better (mean d -0.135, 5 of 6 labs); warm, Gwanpua worse (+0.344). No direction
reverses at 19 or 25 C. Deviations (12-13 rows): batched run; SITAR df fallback for bootstrap k = 388 (immaterial: no
interval end changes); directions-check limit 1e-5. **Next, needs the student:** the test-C addendum (reading schedule,
jars), OSF registration, sealed digitisation. No test-B or test-C value has been opened.

## RESUMED 2026-12-13: test-B step 3 running in batches (done; kept for the record)

The student asked to restart Ailsa Craig alongside Hass, Momotaro and Micro-Tom, in batches of about 1 hour, because
the PC can't stay on overnight. Logged before any output (deviations log 12-13 row). Command, run in the background:

    bash scripts/ailsa_craig/run_testB_step3_batched_20261213.sh T22 fit lolo sitar baselines directions margin bootbank testc

Batches: A1 fit (cannot be split, about 1-2 h on 6 workers), A2 lolo, A3 sitar/baselines/directions/margin,
A4+ bootbank (resumes from saved refit files), A-last testc. Each step is committed when it ends. Progress is in
`results/ailsa_craig_testB_step3/run_step3_20261212.log`. **If the PC stopped:** check the log for the last
"rc=0" step and rerun the command above starting from the next step. After that: 19 C / 25 C sensitivity, the hash
section and the test-C addendum, as listed below.

**Progress (2026-12-13 01:30):** A1 fit (17 min), A2 lolo (5 min) and A3 sitar/baselines/directions/margin are done,
all rc=0, each committed (d67e137 to 1c60ca5). Bootbank is running (6 workers; SITAR refits first, then 389 Gwanpua
refits). Every 20 minutes a background loop commits the saved bootbank files, as plan section 6 asks. Plan step f (19 C and
25 C sensitivity, steps fit/lolo/sitar/baselines/directions, 4 workers) started alongside it, as section 6 allows.
Still to do after these: testc (provisional), freeze (manifest and hash section), and the test-C addendum.

## STOPPED HERE (2026-12-12, at the student's request) - the original resume box (kept for the record)

Everything is committed and pushed on `ailsa-craig-tomato` (last Ailsa Craig commit before this note: 96b15fb). Nothing
is running. No test-B or test-C value exists or has been opened.

Done today: test B frozen (224fa30) + Amendment 1 (59d1c9c), hashes in `docs/ailsa_craig_protocol_hashes.md`; sealed
search finished (1 new eligible unseen lab, Zhang/Leng 2009; 9-paper priority access list
`results/ailsa_craig_testB_search/access_shortlist.csv`); author-request and OSF drafts written; step-3 refit plan
(`docs/ailsa_craig_testB_step3_refit_PLAN.md`) critiqued, its resolutions logged before any fit (deviations log 12-12,
8e3c19c); step-3 code and 9 tests committed (365c954; 43 existing AC tests pass).

**Where it stopped:** step 3 (6-lab refits). The first fit was stopped after about 1 minute and wrote no outputs
(`results/ailsa_craig_testB_step3/PARTIAL_stopped_fit_lw_b6_20261212.out`). Not started: LOLO, SITAR, baselines,
directions, D, bootstrap bank, test-C intervals, 19/25 C sensitivity, freezing the fits and their hash section.

**Next AI step (about 8-11 h, run in the background):**

    cd "D:/Connor's_Drive/Codex_Editing" && nohup bash scripts/ailsa_craig/run_testB_step3_20261212.sh T22 fit lolo sitar baselines directions margin bootbank testc > /dev/null 2>&1 &

then the 19 C / 25 C sensitivity, hash every frozen fit output into a "Test B: step 3 fits" section of the hashes file,
and write the test-C addendum (both models' predicted 15/25 C ratio intervals, overlap stated) before any harvest.

**Waiting on the student (not blocking the refit):** OSF registration (`docs/ailsa_craig_testB_OSF_registration_DRAFT.md`,
embargo allowed, parent decides on the name) before the metadata re-screen; sow Ailsa Craig seed and find an ethylene
analyser (test C, the critical path); optional library copies of the 9 priority papers and sending the author emails
(`docs/ailsa_craig_testB_author_requests_DRAFT.md`).

**NEW GOAL (2026-12-12): Model-IT 2027 (ISHS, Stellenbosch, 27-30 Sep 2027).** Abstract deadline **15 Dec 2026**.
Three fact-checked drafts in `docs/model_it_2027_abstracts_DRAFT.md` (A Ailsa Craig, H Hass, D Momotaro). The student
edits, creates their ISHS account and submits; nothing is submitted. Full paper due 31 Jul 2027 if accepted.

**All three tomato arms are stopped (2026-12-12), each with its own "STOPPED HERE" note:**

| Arm | Branch | Last commit | Resume note |
|---|---|---|---|
| Ailsa Craig (main focus) | `ailsa-craig-tomato` | dee13a7 | this box |
| Micro-Tom | `claude/micro-tom-f6191f` | 9f54173 | `cultivar_models/micro-tom/docs/micro-tom_STATUS.md` (Phase 1 one step from closing: rerun the saved verification check, hash the inventory; protocol freeze needs the student's yes) |
| Momotaro | `claude/momotaro-054e9b` | ba56e4a | `cultivar_models/momotaro/docs/momotaro_STATUS.md` (struct batch stopped at 46/80 fits; fit gate stays closed until Micro-Tom freezes and the student confirms) |

The side branches are not merged into `ailsa-craig-tomato`; read their notes with
`git show origin/<branch>:<path>`. Merge only with the student's OK.

## Where things stand

| Step | State | Output |
|---|---|---|
| Protocol screen and PDF audit | done; ITO21 fails rule X4 as written -> decided 12-05: excluded. PRIMARY set = 9 series / 4 labs (`_x4`); the 5-lab set (`_scr`) is the sensitivity analysis | `docs/ailsa_craig_protocol_screen.md`, deviations log |
| Both sets re-run after the F_TOL solver fix | done: every step rc=0 in both logs (the wrapper's exit 1 came from a no-overwrite guard on an options stub and a stray `tail`; no results affected) | `rerun_x4_tolfix_20261205.log`, `rerun_scr_tolfix_20261205.log` |
| Research review of fixes (deep research, 4 notes) | done 12-06 | `reports/Ailsa Craig fixes after X4 rerun.md` |
| **Review fixes implemented** (bug-1 gap reference in ripe/basal, tail round-off, verdicts naming effect/control, leak and single-temperature guards, functional-mean baseline, effect report with Bayesian verdict and selection adjustment, bounds report, both-set combiner, recovery v2) | done, 39 Ailsa Craig tests pass (corrected 12-07 from "32"; 21 in `test_ailsa_craig_eval.py`, 18 in `test_ailsa_craig_simulator.py`); branch `ailsa-craig-fixes-20261206` merged (f5b4dc2) | deviations log 12-06 row |
| Fixes rerun, both sets (LOLO ripe/basal/tail, stage 5, functional mean, stage 4/5, effect + bounds reports, combiner) | main results done 04:58 (all rc=0). Follow-up fixes 05:00-05:15: effect report kept all labs in the selection set, blend counted as a candidate, duplicates counted once; cold bar in stage 4/5 = better of kernel and functional mean curves (ed03a76, 4ab398d). synthetic recovery v2 done 06:16 (both sets) | `rerun_fixes_20261206_{x4,scr,both}.log`, `effect_report_{x4,scr}*.csv`, `dev_sets_combined_*.csv`, `bounds_report_{x4,scr}.csv` |
| Second double independent critique (code/leakage + evaluation) | done 12-06; all confirmed fixes applied, ripe LOLO and reports re-run (4ec148e, 60d88d1) | deviations log 12-06 rows |
| Dev decision rule amended (effect criteria; test A = direction in both clusters) | written 12-05 before the rerun; binds after the user's review | `docs/ailsa_craig_fit_plan.md` |
| Screened rerun: every fit, LOLO, extension and stage-4/5 comparison | done (rc=0) | `results/ailsa_craig_fit/*_scr*`, `stage4_decisions.csv`, `stage5_decisions.csv` |
| Synthetic data, one file per original dataset, fold-honest | done (regenerated after fix A1) | `model/ailsa_craig/synthetic_ac.py`; files in `data/synthetic/ailsa_craig/` (gitignored; regenerate with the script, seed fixed) |
| Synthetic-trained predictors + non-mechanistic controls | done, critiqued, fixed | `model/ailsa_craig/stage5_synth.py` |
| Synthetic parameter recovery + 5 %/10 % noise robustness | done, critiqued | `synthetic_recovery_*.csv` |
| Peak timing vs other sources | withdrawn as evidence (overlaps demoted test B; threshold-dependent) | deviations log |
| Double independent critique | done; all confirmed fixes applied and affected parts re-run | `docs/ailsa_craig_deviations_log.md` (12-05 rows, identifiability decision, bounds table) |
| Final metrics sent to the user | 2026-12-05 | |
| Post-test-A deep research (6 literature notes + report) | done 12-06 | `reports/Ailsa Craig gaps after test A.md` |
| Metric-mismatch deviation logged (verdict unchanged) | done 12-06 | deviations log |
| POST HOC decomposition of the test-A cold result (saved scores only) | done 12-06: Gwanpua's better cold shape scores come from the 3 breaker-start series (Gwanpua shape skill 0.63 vs <= 0.15 for mean curves); not better peak timing but the size of the rise and fall; functional mean worse than flat on test A | `results/ailsa_craig_testA/posthoc/` |
| Exploratory dev-only aligned mean curve (candidate cold baseline for test B) | done 12-06: dev shape 0.496 (4-lab; Gwanpua 0.581, functional mean 0.534) / 0.490 (5-lab; 0.573, 0.465). Must never be scored on test A | `model/ailsa_craig/baseline_aligned.py`, `aligned_meancurve_{x4,scr}_shape.csv` |
| Avocado-to-tomato parameter table (kept / refitted / per batch) | done 12-06 | `docs/ailsa_craig_parameter_transfer_table.md` |
| `.venv` rebuilt (user OK in chat: "Yes, rebuild it") | done 12-06: old broken env kept as `.venv_broken_codex_20261206/` (gitignored, not deleted); new env on Python 3.12.10 from `requirements.txt`, `pip check` clean, `setup.ps1 -CheckOnly` passes (fixed a PowerShell 5.1 quoting bug in its import check). Syntax check passes; the post hoc script reproduces its outputs byte for byte. Unit tests: 10 failures + 4 errors, all pre-existing (the same tests fail with the old packages, which gave 22 + 4) except `test_environments_retained_at_original_paths`, which checks the old `.venv/pyvenv.cfg` bytes and fails by design after a rebuild. `statsmodels` not installed (not in requirements) | `scripts/setup.ps1` |
| Research-grade assessment (deep research, 5 notes + report) | done 12-07: procedure research grade; evidence hypothesis-generating (2 clusters); packaging and review below standard | `reports/Ailsa Craig research grade assessment.md` |
| Record corrections (12-07) | evidence label, late data hash, prior-exposure disclosure, Vmax unit, stale lines, v3 recovery, gaps-report erratum, 4-lab identifiability paragraph | deviations log, `docs/ailsa_craig_protocol_hashes.md` |
| Claim box, context of use, code map, run_all, evidence pack, AI-use statement (AI drafts, need the student's approval) | done 12-07 | `model/ailsa_craig/README.md`, `docs/ailsa_craig_evidence_pack.md`, `scripts/ailsa_craig/run_all.sh` |
| Figures | test-A observed vs predicted, cluster dot plot (post hoc display); development LOLO cold/warm | `results/ailsa_craig_testA/posthoc/*.png`, `results/ailsa_craig_fit/lolo_dev_*.png` |
| Reference checks of statistics | sign-flip = scipy permutation_test; CRPS = closed form / integral; 4 tests pass (AC tests now 43) | `tests/test_ailsa_craig_reference_checks.py` |
| Sobol global sensitivity (v2 after critique) | kdiff and temperature dominate the fixed fit; Ea_clim small when anchored at 25 C; phi0 none | `results/ailsa_craig_fit/gsa_sobol_x4_v2_*` |
| SITAR-type baseline + stage-rule repair (after double critique) | no-stage SITAR-type 0.441 / 0.384 vs Gwanpua 0.581 / 0.573, meets effect criteria in both sets (exploratory); recommended test-B cold comparator if frozen first | `results/ailsa_craig_fit/shape_baselines_compared_*.csv` |
| Post hoc test-A sensitivity (temperature incl. 28,561 per-series combinations; digitisation) | cold vs functional mean and naive robust; vs kernel mean robust except WAN14 at 25 C (4-lab); warm vs templates temperature- and noise-dependent; verdict unchanged | `results/ailsa_craig_testA/posthoc/README.md` |
| Test-B protocol | **FROZEN 2026-12-12** (v4, commit 224fa30) **+ Amendment 1** (59d1c9c, same day, before any value: intake closes at G_cold >= 6 or 2027-11-30; own experiment = test C only, with both models' predicted temperature ratios registered before harvest; next AI step: 6-lab refits frozen by hash) ( student approval in chat; hashes in `docs/ailsa_craig_protocol_hashes.md`; frozen copy `docs/ailsa_craig_testB_protocol_FROZEN_20261212.md`): unseen data only (sealed search, library copies such as MUR93, author replies), intake closes 2027-02-01, scored once 2027-03-01; own experiment = test C; already-digitised candidates all excluded (seen). Sealed literature search done 12-12 (1cfd20e): 2,785 records; **1 new eligible unexposed cluster** (Zhang/Leng 2009, CAU College of Agronomy; water-injected control, flag F2; a different department from dev lab MA16 under the search protocol's department-level institute rule, so it would be excluded only under a university-level reading), Mattoo/USDA Beltsville unclear; 202 unexposed-lab papers need access (paywalled 175, or open copies no script could read); no new exposure incidents (`results/ailsa_craig_testB_search/`). Deviations log 12-11 | `docs/ailsa_craig_testB_protocol_DRAFT.md`, v3 in `docs/protocol_versions/testB/` |
| Source licences | 28/48 CC BY; 55 tracked figure images not CC BY, keep out of any public release | `data/experimental/ailsa_craig/source_licences*.{csv,md}` |
| 12-08 push toward research grade (user: "do what's best for attaining research grade overall") | done, double-critiqued, repaired: Gwanpua no-stage fairness check (0.636 / 0.532); test-B FREEZE CANDIDATE v3; identifiability (Vmax-Km_clim scale symmetry, theta weak, f* best constrained); manuscript scaffold (prose left to the student); release/review drafts and default-deny release manifest (978 files, 143 need a personal-data scrub) | `docs/ailsa_craig_testB_protocol_DRAFT.md`, `docs/ailsa_craig_manuscript_SCAFFOLD.md`, `docs/ailsa_craig_release_and_review_DRAFTS.md`, deviations log 12-08 rows |
| Next two cultivars (12-08; user: run the whole pipeline for the next two most-studied cultivars) | deep research done (`reports/Next two tomato cultivars pipeline.md`: Micro-Tom 5 qualifying labs; Momotaro 1 confirmed + 2 probable, go/no-go likely binds); session brief v3 written with the prompting skill and refined by three independent reviews (`docs/cultivar_session_brief.md`); shared tag `cultivar-pipeline-v1` (b2e323c); `sealed/` git-ignored; cross-cultivar pooling protocol DRAFT (`docs/cross_cultivar_pooling_protocol_DRAFT.md`, to freeze before any cultivar test is scored). Sessions `micro-tom` and `momotaro` started 12-08 at the student's request; each works in its own worktree and keeps everything under `cultivar_models/micro-tom/` or `cultivar_models/momotaro/` on its own branch (see each arm's `docs/<slug>_STATUS.md` there) | as listed |
| WAITING ON THE STUDENT | approve the claim box wording; OSF registration of the frozen test-B protocol and search protocol (embargo allowed; draft steps in `docs/ailsa_craig_testB_OSF_registration_DRAFT.md`) before the re-screen; optional: library access for the paywalled list, author emails, the own experiment (test C); library copies of the paywalled sources MUR93, LIL17, YOK09 supplement and LU01 within 14 days of the freeze if wanted; choose licences (MIT + CC BY 4.0 recommended); approve the expert-review email (draft, AI disclosed); personal-data scrub and a parent's decision before any public DOI; installs (R sitar/saemix, structural identifiability tool) each need an OK | — |
| NEXT (from the report; need user OK where noted) | identifiability reparameterisation; hierarchical shift-and-scale model; write and hash test-B rules before re-screening the already-digitised labs; own two-temperature jar experiment; author emails stay drafts | report section (a)-(b) |

## Unit tests (checked 2026-12-07, rebuilt `.venv`)

- Ailsa Craig tests: `python -m unittest tests.test_ailsa_craig_eval tests.test_ailsa_craig_simulator` -> 39 tests, OK
  (14.6 s).
- Whole suite (`tests/test_*.py`): 10 failures + 4 errors, none in the Ailsa Craig files and none importing
  Ailsa Craig code. They concern the older cherry-tomato organisation: moves ledger bytes (`test_organization`:
  notebooks registered, moves preserve bytes x4 subtests), layout (`test_project_layout`: image manifest paths,
  `.venv` kept at original path — fails by design after the rebuild, notebook-subdirectory imports, self-contained
  method notebooks; errors: detector on original images and reference PDFs, which need the external OneDrive and
  Downloads originals), `test_editor_entrypoints` (scientific AST hash; package imports silent and direct-generator
  errors only under load), `test_scientific_audit` (detector on real inputs, external images) and
  `test_wt_image_integration` (old models/detectors/workbooks unchanged). Same tests fail with the old packages.
- Code map and re-run order for the Ailsa Craig work: `model/ailsa_craig/README.md`.

## Development results (after the 12-06 fixes and two double critiques)

Mean per-lab log-RMSE, lower is better. PRIMARY = 4-lab set (`_x4`); the 5-lab set (`_scr`, adds ITO21 at an assumed
25 C) is a sensitivity analysis, not a replication. All exploratory (methods chosen after earlier results were seen);
no locked test had been scored when these were produced (test A was scored later, on 12-06). Sources: `stage4_{x4,scr}_decisions.csv`, `stage5_{x4,scr}_decisions.csv`,
`effect_report_{x4,scr}*.csv`, `dev_sets_combined_*.csv`.

| | 4-lab (primary) | 5-lab (sensitivity) |
|---|---|---|
| Warm bar: template, CV prior strength | 0.464 | 0.389 |
| Warm, best non-leaky candidate (template + 25 % Gwanpua blend) | 0.707 | 0.635 |
| Warm, best mechanistic (fruit-spread extension) / Gwanpua v2 (parent prior) | 0.740 / 0.829 | 0.687 / 0.818 |
| Cold bar: functional mean curve (better than kernel mean curve 0.902 / 0.840) | 0.840 | 0.765 |
| Cold, best candidate (ripe-extension shape + mean-curve level), labs improved | 0.865, 2/4 | 0.751, 2/5 |
| Same, selection-adjusted (TT2009 / nested re-pick) | 0.974 / 0.956 | 0.812 / 0.837 |
| Cold, Gwanpua v2 alone / naive (constant) | 1.127 / 0.936 | 1.161 / 0.878 |

- **No method meets the dev effect rule against the bar in either task, in either set** (under the post hoc bars
  above and under the plan's pre-specified bars: hand-set template, kernel mean curve h = 2 d).
- Rows with "effect met in both" are only against Gwanpua v2 itself and have no control: cold ripe extension,
  warm fruit-spread extension. Both fail when MA16 (the only 25 C lab; a temperature transfer for every method)
  is left out.
- The "observed-noise bank" is the functional-mean baseline in disguise (identical scores), not a method.
- Bayesian verdicts are "undetermined" (cannot tell) for every candidate; P(better on a new lab) <= 0.33.
- Degenerate extensions (own parameter at a bound in >= half the folds, 4-lab): basal, lag.
- Synthetic recovery v2 (no clipping, 24 replicates x 24 starts, plus a start at the truth): the upward bias
  stays (4-lab: Km_clim above truth 24/24, median x1.36; kclim_ref 22/24, x1.14; Vmax 21/24, x1.09; 5-lab similar).
  The truth start never found a lower optimum (0/48), so the bias is the likelihood ridge, not clipping or the
  optimiser. With 5 %/10 % measurement noise on the real data, all parameters stay within 25 % (6/6). Limitation:
  synthetic noise omits the digitisation SD; v3 (12-06) adds it and gives the same result.
- Honest headline (development): not shown to help; with 4-5 labs, gains below about 10-20 % cannot be detected.
- Locked test A (scored once 12-06, 2 clusters): cold-start Gwanpua had the best curve shape in both clusters
  against every baseline (opposite of development on absolute error); warm start mixed against the template.
  A direction, not a demonstrated effect.

## Earlier progress notes (2026-12-06, afternoon; items below are finished)

| Item | State | Where |
|---|---|---|
| **Test-A protocol FROZEN** (user approval in chat 12-06; additions: none / none; 4-lab primary) | frozen 13:22, commit 04cc251, SHA-256 b1d10027...14d2f9; every draft version preserved. Script hashed (5e806a8). **SCORED ONCE 14:31** with user approval (outputs a2c8d00). Cold: Gwanpua best curve shape in both clusters vs every baseline (BTI 0.494 vs functional mean 0.960; Huazhong 0.287 vs 0.864): NOT consistent with development (better than predicted). Warm vs template CV: mixed (BTI worse, Huazhong better); vs naive: consistent. 2 clusters, no significance. Result: `docs/ailsa_craig_testA_RESULT_20261206.md` | `docs/ailsa_craig_testA_protocol_FROZEN_20261206.md`, `docs/ailsa_craig_protocol_hashes.md`, `docs/protocol_versions/testA/` |
| Fair warm prior (audit item 7): one prior rule for Gwanpua, template and mean curve | done, both sets, plus ablation (1ea16ef); both critiques applied; v2 run (6cdde16) | `model/ailsa_craig/stage5_fairwarm.py`, `stage5_fairwarm_{x4,scr}_*.csv` |
| Synthetic recovery v3 (noise includes each point's digitisation SD) | done 13:14, both sets: same as v2 (4-lab Km_clim x1.36, 24/24 above truth; kclim_ref x1.14, 21/24; Vmax x1.10, 21/24; truth start found no lower optimum 0/24 per set). The digitisation-SD omission did not make v2 optimistic | `scripts/ailsa_craig/run_recovery_v3_20261206.sh`, `synthetic_recovery_{x4,scr}_v3_*` |
| 20 C-only sensitivity set (`_20c`: SAL07, GAM20, CAN09) | done 12:59 (full fit, LOLO parent/ripe/tail, stage 4, effect and bounds reports). Inner-LOLO steps (stage5_cv/eb/fairwarm, stage5_compare) cannot work with 3 labs (each inner fold trains on 1 lab): failed or degenerate, NOT reported (`lolo_fairwarm_20c_*` invalid) | `scripts/ailsa_craig/run_20c_20261206.sh`, `stage4_20c_*`, `run_20c_20261206.log` |

Fair-prior result (warm k = 2, mean per-lab log-RMSE, 4-lab / 5-lab; exploratory, post hoc; critique B applied).
Gwanpua against the template, compared like with like:

| Prior rule | Gwanpua v2 | Template | Gwanpua better in |
|---|---|---|---|
| Each method's best prior (Gwanpua parent prior; template CV prior strength, the warm bar) | 0.829 / 0.818 | 0.464 / 0.389 | 0/4, 0/5 |
| One common empirical rule, lambda by inner LOLO (`stage5_fairwarm`) | 0.888 / 0.877 | 0.638 / 0.691 | 1/4, 1/5 |
| Empirical-Bayes priors (stage 5, 12-04) | 0.796 / 0.809 | 0.583 / 0.533 | 1/4 (4-lab) |
| One common empirical rule, lambda fixed at 1 (ablation) | 0.832 / 0.869 | 0.808 / 1.002 | near tie / ahead at k = 2 only |
| Common rule v2 (critique A: robust median/MAD priors, Gwanpua level centred at 0, same starts and bounds, lambda grid to 1/128) | 1.024 / 0.919 | 0.752 / 0.904 | 1/4, 2/5 (k = 3: 0/3, 2/4) |

- Gwanpua's two wins under the common rule (MA16, ITO21) are labs where the common-rule template broke down
  (1.06, 1.50), not labs where Gwanpua did well. With lambda fixed at 1, the template is overconfident at k = 2
  (ITO21 2.18) but wins clearly at k = 3 (0.731 / 0.562 vs Gwanpua 0.928 / 0.914).
- Ablation (`stage5_fairwarm_ablation`, template, one ingredient at a time from the CV bar): no single ingredient
  explains the drop. 4-lab: empirical SDs 0.566 and lab-weighted fit 0.588 hurt, almost all at MA16 (all training
  labs at 20 C); empirical centres 0.434 and own residual SD 0.419 help slightly. 5-lab: empirical centres hurt (0.614).
  The CV bar reproduces exactly (0.464 / 0.389).
- The warm bar stays the template with CV prior strength (named 12-04, the strongest baseline; switching to a
  weaker variant would be the forking path). It is the best of five template variants, so it is optimistic and
  not selection-adjusted.
- Limits: 4 labs (3 at k = 3); MA16 is a temperature transfer; lambda at a grid edge in 4/12 (4-lab) and 2/15
  (5-lab) fold-method pairs; Gwanpua inner folds reuse the outer kinetics (favours Gwanpua). Intervals include zero
  ("undetermined"). Reading: Gwanpua is not shown to help in warm start under any of the prior rules tried; under
  an untuned common rule it is close to the template at k = 2 only.
- Critique A (code/leakage): no finding reverses the direction. It showed the common rule is not neutral: the
  template and mean-curve per-series values are unregularised fits (CAN09-RRH template peak -4.9 d from 3 points)
  while Gwanpua's are shrunk by its priors; v1's inner Gwanpua level centre leaned against the inner held-out lab.
  v2 fixes these and makes every method worse (lambda at the new lower edge in 7/12 and 3/15 fold-method pairs).
  So with 3-5 labs no single common prior rule settles fairness, and the Gwanpua-template gap depends on the rule
  (from about 0.36 to near zero in the 5-lab set). Gwanpua is never better than the best warm baseline under any
  of the six rules tried. `stage5_fairwarm*` stays exploratory and is not a frozen model.
20 C-only result (3 labs, no temperature transfer; mean per-lab log-RMSE): cold, functional mean 0.880, naive 0.910,
kernel mean 0.936, Gwanpua v2 1.232 (better than naive in SAL07 and marginally CAN09, much worse in GAM20: 1.84 vs 0.63); warm k = 2 with fixed priors (no CV with 3
labs), template 1.086, Gwanpua v2 1.130, naive 1.132 (functional mean 0.844). Removing MA16 does not rescue
Gwanpua: its losses are not caused by the 20 -> 25 C transfer. Very small (training on 2 labs; SAL07 has 1 series).
If a run stopped: re-run only the missing steps of its script (each step logs rc= and commits).

## How to resume

1. Read this file, then `docs/ailsa_craig_deviations_log.md` (12-06 rows) and its every-variant table.
2. If a `rerun_fixes_20261206_*` log lacks a step (or `_both` lacks `all done`), re-run only the missing steps (commands in `scripts/ailsa_craig/rerun_fixes_20261206.sh`) with the matching `AC_DEV_SET`. Older: if a tolfix log lacks `all done`, re-run only the missing steps (commands in the scripts) with the matching
   `AC_DEV_SET`. Then: double critique of the 4-lab run, fix, commit, report both sets.
   Test A scored once 12-06 (result file `docs/ailsa_craig_testA_RESULT_20261206.md`). Anything further on test A is post hoc and must be logged.
3. Still open: fair-prior run done (exploratory; inner folds not refitted); reparameterisation (r, H, f*, time to peak); hierarchical Laplace/EB model; hierarchical synthetic generator; hierarchical Bayesian method; nested-fold KRR (pair-out fits); fixes 19, 28, 29; paywalled sources MUR93, LIL17,
   YOK09 supplement, LU01.
