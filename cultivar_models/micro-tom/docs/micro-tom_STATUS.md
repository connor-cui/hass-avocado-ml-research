# Micro-Tom arm: status and resume point

AI-maintained (Claude). Updated in the same commit as every change of state, so any session or device can resume
from GitHub. Last update: 2026-12-10.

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
| 1. Inventory (metadata only) | **IN PROGRESS**: search S1/S2/S4 done (OpenAlex S3 failed: rate limit, logged gap); S5 regional done; S6 snowball done; exposure audit done; screen of 1,438 records done; 302 candidates being design-screened by 6 metadata-only subagents | `docs/micro-tom_search_protocol.md`, `data/micro-tom_search_log.csv`, `data/micro-tom_screening.csv`, `data/micro-tom_exposure_audit.md`, `data/micro-tom_search_S5_regional.md`, `results/inventory/` |
| 2. Protocol | not started | — |
| 3. Test lock-away (approval point) | not started | — |
| 4-10 | not started | — |

## Waiting on the student

1. Write the hypothesis sentence in your own words (or tell the AI the exact sentence to paste in). It goes in by a
   hashed addendum before the protocol freeze and before any Micro-Tom value is digitised; ideally before Phase 1 ends.
2. Optional: read the approved claim page; you can still ask for changes, which would be logged as an addendum.

## Important findings so far

- UC Davis 20 C settled as not exposed; 12.5 C partly exposed (secondary only).
- Su et al. 2015 (Toulouse) has one USP author (E. Purgatto). Whether that merges the Toulouse and USP clusters must
  be decided by a written rule in the protocol before any Micro-Tom value is viewed. Go/no-go still holds on the
  starting inventory either way.

## How to resume

1. Read this file, then `docs/micro-tom_deviations_log.md` and the brief.
2. Phase 1: if `results/inventory/design_screen/batch_{1..6}_output.csv` are missing, rerun the design-screen
   subagents for the missing batches (brief: design facts only, never results). Then build
   `data/micro-tom_inventory.csv`, `_duplicates.csv`, `_clusters.csv` (primary + strict), `docs/micro-tom_inventory.md`;
   hash them; independent check; report to the student.

## Proposals outside this arm (not this arm's work)

- None yet.
