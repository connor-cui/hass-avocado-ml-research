# Micro-Tom arm: status and resume point

AI-maintained (Claude). Updated in the same commit as every change of state, so any session or device can resume
from GitHub. Last update: 2026-12-13 (RESUMED on the student's go-ahead, relayed by the abstract session. Constraints: at most 2 CPU workers; compute in ~1 h saved pieces; commit after each step).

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
| 1. Inventory (metadata only) | **PAUSED just before close**: the third-check fixes are done; the fourth (verification) check must be rerun before hashing (report v4, 499a176; rebuild 9a58136); 2,244 identified, 1,872 unique, 528 routed; 547 candidates design-screened (14 batches + paywalled batch + 2 cultivar rechecks); 65 records / 71 series, 29 primary / 25 strict clusters; 37 cultivar-unverified held apart | `docs/micro-tom_inventory.md` (v4, 499a176), `data/micro-tom_inventory.csv` and companions |
| 2. Protocol | **DRAFTING** v0.3 (58fa550; Phase 1 counts filled; Valencia to development as fit-only): the pre-freeze checks are done (C035 and Meijo are stage axes, so secondary; Volcani's wild type is Micro-Tom by the transformation-background rule). | `docs/micro-tom_protocol_DRAFT.md` |
| 3. Test lock-away (approval point) | not started | — |
| 4-10 | not started | — |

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

**RESUMED 2026-12-13: step 1 below (the verification check) is running. If this session died, rerun step 1.**

**STOPPING POINT (2026-12-12, student asked to pause).**

Where Phase 1 stands:
- All third-check fixes are applied, re-screened, rebuilt and committed.
  - Final rebuild 9a58136 (byte-identical on a second run): 65 papers / 71 series; 29 primary / 25 strict clusters.
  - Test clusters: P03, P13, P27 under the series rule; P03, P27 under the any-series rule.
  - 37 records are cultivar-unverified and held apart.
  - Inventory report v4: 499a176.
- The only step left before closing Phase 1 is the fourth (verification) check. It was started, then stopped
  unfinished at the pause; it produced no output and changed nothing.

Resume here, in order:
1. Rerun the verification check as a fresh read-only subagent, using `results/inventory/verification_brief_4.md`
   word for word.
2. Fix anything it flags. Then hash the inventory files (`data/micro-tom_inventory.csv`, `_clusters.csv`,
   `_cluster_links.csv`, `_screening.csv`, `_cultivar_unverified.csv`, `_duplicates.csv`, `_search_log.csv` and
   `docs/micro-tom_inventory.md`) in `docs/micro-tom_protocol_hashes.md`.
3. Update the code SHA-256 table in `docs/micro-tom_ai_log.md`. Add `inventory_candidates.py`; all six inventory
   scripts changed since the last table.
4. Mark Phase 1 CLOSED here and report to the student.
5. Phase 2: finish `docs/micro-tom_protocol_DRAFT.md` (v0.3, 58fa550; Phase 1 counts already filled). Run the
   section 14 independent inclusion check (a fresh subagent given only the protocol and the inventory). Then stop
   at the Phase 3 freeze for the student's yes, together with the test list.
- Phase 2 draft v0.2 (`docs/micro-tom_protocol_DRAFT.md`) waits for the final Phase 1 counts (marked [P1]).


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
