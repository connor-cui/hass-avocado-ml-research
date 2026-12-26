# Micro-Tom arm: status and resume point

AI-maintained (Claude). Updated in the same commit as every change of state, so any session or device can resume
from GitHub. Last update: 2026-12-26 06:35 (Phase 7 development running; see "Exact resume point". Constraints: at most 2 CPU workers; compute in ~1 h saved pieces; commit after each step).

- **Branch:** `claude/micro-tom-f6191f` (named by the app; it replaces the brief's `micro-tom-tomato`). Push with
  `GIT_TERMINAL_PROMPT=0 git push -q -u origin HEAD`.
- **Worktree:** `D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f`. Started from tag
  `cultivar-pipeline-v1` (b2e323c); HEAD at start was 0d10634, a descendant of the tag, so no reset was needed.
- **Instructions:** `docs/cultivar_session_brief.md` v3 (between the BRIEF markers), Micro-Tom block, with two
  student adjustments: everything in `cultivar_models/micro-tom/`, and the app-named branch.
- **Sealed test folder (never read by the main session):** `D:\Connor's_Drive\Codex_Editing\sealed\micro-tom\`.

## Where things stand

| Phase | State | Output |
|---|---|---|
| 0. Claim page | **APPROVED** (v2.1, fbdddb1, SHA-256 `d3d60db7...e50ac6`) by the student's delegation after two independent reviews and a re-check; hypothesis sentence still pending from the student | `docs/micro-tom_context_and_claims.md`; `docs/micro-tom_protocol_hashes.md` |
| 1. Inventory (metadata only) | **CLOSED 2026-12-13** after four independent checks (last: research-grade, no blocking items). 2,244 identified, 1,872 unique, 528 routed; 547 candidates design-screened; 65 records / 71 series; 29 primary / 25 strict clusters; 37 cultivar-unverified held apart; files hashed at 691a967 | `docs/micro-tom_inventory.md` (v4), `data/micro-tom_inventory.csv` and companions; hashes in `docs/micro-tom_protocol_hashes.md` |
| 2. Protocol | **READY FOR FREEZE** v0.9 (8ac1208; section 14 satisfied; four review rounds fixed; waiting on the student's hypothesis sentence and yes): the pre-freeze checks are done (C035 and Meijo are stage axes, so secondary; Volcani's wild type is Micro-Tom by the transformation-background rule). | `docs/micro-tom_protocol_DRAFT.md` |
| 3. Test lock-away (approval point) | **FROZEN by delegation 2026-12-13** (protocol v1.0, test clusters) | `docs/micro-tom_protocol_FROZEN_20261213.md`, `docs/micro-tom_test_clusters.md` |
| 4. Digitisation | **COMPLETE** (two agreeing passes for every series) | `results/sealed_digitisation/ledger.md` |
| 5-7 | **Phase 7 development running** (primary: package fails; verdict sets, variants and exploratory E1 in progress) | `results/phase7_dev_results.md` |
| 8-10 | locked (student approval, hypothesis sentence) | — |

## Waiting on the student

1. Write the hypothesis sentence in your own words (or tell the AI the exact sentence to paste in). It goes in by a
   hashed addendum before the protocol freeze and before any Micro-Tom value is digitised; ideally before Phase 1 ends.
2. Optional: read the approved claim page; you can still ask for changes, which would be logged as an addendum.

## Important findings so far

- Unexposed test clusters with an in-domain series (4-point counts still pending for C017, C022 and C132a): **3 under the series rule** (Northwest A&F, UC Davis
  20 C arm, Akdeniz) and **2 under the any-series rule** (UC Davis drops: its 12.5 C arm is partly exposed). Meijo is
  conditional (stage axis): +1 if the protocol admits stage-axis series. Same under the strict structure. G = 3-4:
  estimation tier; G = 2: descriptive only (claims page sections 4 and 6). No significance claim is possible.
- Meijo (C301, Suzuki & Nagata 2019) was added from a paywalled full text. Four paywalled papers were not obtained
  (C063, C201, C289, C293); the student chose not to sign in by hand.
- Screener contact: the batch 7 subagent briefly printed Results text of C316 (Northwest A&F, on-vine). Logged in
  the exposure audit; Phase 2 must say whether screener contact matters.
- Under the strict rule Toulouse and USP merge (Purgatto); La Plata joins Tsukuba (Ezura).

## How to resume

**RESUMED 2026-12-26 06:35 EST** (coordinating session relayed the student's "continue the existing workflow and don't
stop until you've finished the furutre steps"). Conditions: fits only on mains power; at most 3 worker processes;
the repository is public (nothing from papers, nothing sealed, no personal details).
- **Running:** `scripts/micro_tom/run_power_gated.sh` (background). It starts each remaining verdict-set fold only
  on mains power, and skips saved folds. Order: sens_sd2 P09, sens_kd25 P09, sens_avo, sens_t4, fallback (one fold
  at a time, 2 workers). To check progress, list `results/micro_tom_fit/lolo_lolo_sens_*`. To restart, run the same
  command.
- **Done 26 Dec:** parameter table (`results/micro_tom_fit/param_table_dev_full_mt.md`); AI log Phase 5-10 code
  provenance; critique H fixes (robustness section).
- **Then:** final development verdict, critique of the verdict-set record, facts sheet, identify recovery --reps 20
  (on mains), Phase 10 figures and evidence pack.

**Exact resume point (STOPPED 2026-12-13 19:44 EST at the student's request; everything committed and pushed).**
- **Goal (13 Dec):** results for the strongest honest Model-IT abstract (due 15 Dec 2026); finish results before
  fine-tuning the abstract. The abstract is the student's to write.
  - Facts sheet (labelled claims, novelty status, wording to avoid): `docs/micro-tom_model_it_facts_sheet.md`.
  - Strategy report: `reports/Model IT abstract deficits and paths.md`.
  - Figure: `results/micro_tom_fit/fig_oracle_lolo_primary_mt.png`.
- **Declared results:**
  - Phase 7 primary: 1 tie, 2 losses vs SITAR; the package fails.
  - V4: P05 win, fails the rule.
  - V1: 3 ties vs the package; fails (kdiff at its upper bound in P04/P05).
  - Verdict sets grid, sens_sd0 and sens_kd10 agree (fail).
- **Exploratory diagnosis** (all in `results/phase7_dev_results.md`; critiques D, E1, E2, F, G in `results/`):
  - onset timing is the deficit;
  - setting only the initial climacteric state from the peak day: model 0.52 vs SITAR 0.58 (a draw, mixed by lab),
    the same in all 3 fitted packages;
  - neither the temperature path nor a time stretch absorbs it; a time shift (not a rescaling) is needed;
  - early readings cannot place the model's onset (a level-onset confound in the initial condition, partly).
- **Stopped mid-step:** the queue was killed during sens_sd2 P05. sens_sd0 is complete and recorded; the sens_sd2 P04
  fold file is saved. All are committed. sens_sd2 P05 restarts from scratch.
- **To resume, run in a background shell from the worktree** (each step skips finished folds):
  `for s in sens_sd2 sens_kd10 sens_kd25 sens_avo sens_t4 fallback; do bash scripts/micro_tom/run_dev_queue.sh $s; done`
  - After each step: `python -I scripts/micro_tom/summarise_dev_mt.py lolo_<step>_mt --package lolo_primary_mt
    --out summary_<step>.json`. Record it in `results/phase7_dev_results.md` (Verdict sets section), then commit
    and push.
  - When all verdict sets are in: the final development verdict, then a critique of the verdict-set record, then
    the facts sheet update. Then identify recovery --reps 20.
- **Background runs at the stop (checked 2026-12-13 19:47 EST): none alive.** Micro-Tom's queue and its workers were stopped
  on purpose at 19:44; no other Micro-Tom process runs. The V4/V1 oracle robustness reruns finished at 19:38 and are
  recorded. To check: `Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ? CommandLine -like '*micro_tom*'`
  should return nothing. To resume: the command above.
- **Ready for an abstract clause (verified against committed files):**
  - Declared and final: the development primary result, 1 tie and 2 losses against SITAR (3 held-out labs, 7
    scored series). "The package fails" becomes the development verdict only after the remaining verdict sets
    agree; so far grid and sens_sd0 agree.
  - Exploratory and critique-checked (critiques D-G): with each method's onset set from the observed peak day, model
    0.52 vs SITAR 0.58 (lab mean), a draw that is mixed by lab. Use only as a hedged clause: diagnostic, uses the
    scored series. The V4/V1 robustness numbers (0.52-0.54) have not yet been through an independent critique.
  - Not ready: any "first transfer" claim (Ediati 2024 unchecked); the final development verdict (5 verdict sets
    pending; at about 1-2.5 h per set they may not all finish by the evening of 14 Dec).
- **Open for the student:** pick the abstract path (facts sheet section 5); Ediati et al. 2024 needs library
  access; an optional human WebPlotDigitizer check of 2-3 development series.
- **Phase 8 stays locked:** it needs the student's approval, the pooling-protocol check and the student-written
  hypothesis sentence.
- Then Phases 5-7, the diagnostics and the deep research (protocol section 13).
- The fourth check said "research-grade for Phase 1, no blocking items". Its wording fixes are in (691a967).
- Inventory files hashed in `docs/micro-tom_protocol_hashes.md`; code SHA-256 values in `docs/micro-tom_ai_log.md`.

Now: Phase 2.
1. Add the missing rule for the 19 "unverified design" rows to the protocol draft (v0.4).
2. Write and commit the main session's inclusion list (`results/protocol/inclusion_list_main.csv`) BEFORE the
   independent check runs.
3. Run the section 14 independent inclusion check: a fresh subagent given only the protocol and the inventory
   files.
4. Resolve any differences by rewording rules, never by moving a series by hand, and log them.
5. Stop at the Phase 3 freeze for the student's yes, together with the test list. The hypothesis sentence is still
   owed by the student.


1. Read this file, then `docs/micro-tom_deviations_log.md`, `docs/micro-tom_inventory.md` and the brief.
2. Phase 1 close: act on the third independent check; rebuild (`micro_tom/inventory_build.py`, offline thanks to
   `results/inventory/crossref_authors.json`); hash the inventory files in `docs/micro-tom_protocol_hashes.md`;
   update code hashes in `docs/micro-tom_ai_log.md`; report to the student.
3. Then Phase 2 (protocol). The AI decides the exposure reading, the stage-axis rule and screener contact by rule,
   with reasons logged (student's "decide, don't ask"); the Phase 3 freeze still needs the student's yes.

## Queued by the student (2026-12-11)

- **Post-build diagnostics and repair research.** The student asked: once the model is fully built (Phase 5 fit
  with synthetic recovery, Phase 6 baselines, Phase 7 development leave-one-lab-out), compute a broad set of
  evaluation metrics to find what is actually wrong with the model and what can be fixed, then use the
  deep-research skill to find fixes. Placement: end of Phase 7, **development data only, before Phase 8 scoring**
  (diagnosing on test data would contaminate the external test). It will be written into the Phase 2 protocol as
  a pre-specified diagnostic step; candidate fixes stay within the protocol's cap of 5 named variants and are
  judged by the frozen decision rule; a fix that changes the frozen protocol needs the student's yes.
- **Decide, don't ask.** The student said not to ask for choices: method choices are made by the AI with the
  reason logged. The brief's approval gates (Phase 3 freeze, other arm's freeze confirmation, protocol-changing
  fixes, Phase 8 scoring, no-go) and the student-written hypothesis sentence still stop for the student.

## Proposals outside this arm (not this arm's work)

- None yet.
