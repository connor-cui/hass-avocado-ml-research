# Micro-Tom arm: status and resume point

AI-maintained (Claude). Updated in the same commit as every change of state, so any session or device can resume
from GitHub. Last update: 2026-12-13 12:50 (Phase 7 development running; see "Exact resume point". Constraints: at most 2 CPU workers; compute in ~1 h saved pieces; commit after each step).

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

**Exact resume point (2026-12-13, ~12:50 EST; working).**
- **Phase 4 complete; Phase 5 fit and identifiability profile pass** (`profile_dev_full_mt.json`).
- **Phase 7 primary:** 1 tie (P04), 2 losses (P05, P09); the package FAILS the section 10 rule on the primary set.
  Now computed in code: `python -I scripts/micro_tom/summarise_dev_mt.py lolo_primary_mt --variant V2_mt`
  (`results/micro_tom_fit/summary_dev_rule_mt.json`). V2 fails vs the package (2 ties, 1 loss).
- **Repair research report:** `results/phase7_repair_research.md` (copy of `reports/Micro Tom model repair research.md`).
  Root cause (derived): the Gwanpua structure can only make a symmetric peak; tomato shuts ethylene off quickly
  after the peak (ACC oxidase loss). V1 (free kdiff) is not expected to help.
- **Added (post hoc, reported only; deviations log 12-13):** `--gap-stat median|wmedian`, `--unres-scale S`;
  queue steps gap_median, gap_wmedian, scale_0p1, scale_10 (fits reused, minutes each).
- **Exploratory E1 (never the verdict):** production capacity Vmax (1 - f)^cap dF/dt (`model/micro_tom/capacity_mt.py`,
  `--e1-cap`); queue steps e1_cap (LOLO, seeded at the primary fold optimum) and e1_full (full development fit).
  If E1 helps, it can only enter the test as a dated protocol change the student approves before Phase 8.
- **Queue order (one at a time, 2 workers):** sens_grid (running) -> e1_cap -> gap/scale sensitivities -> e1_full ->
  sens_sd0, sens_sd2, sens_kd10, sens_kd25, sens_avo, sens_t4 -> var_V4, var_V1 (`--seed-from lolo_primary_mt`),
  fallback -> identify recovery. After each: `summarise_dev_mt.py`, commit, update this block.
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
