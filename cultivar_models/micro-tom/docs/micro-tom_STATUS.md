# Micro-Tom arm: status and resume point

AI-maintained (Claude). Updated in the same commit as every change of state, so any session or device can resume
from GitHub. Last update: 2026-12-08.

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
| 0. Claim page | **DRAFT written, WAITING for the student's approval** and the student's own hypothesis sentence | `docs/micro-tom_context_and_claims.md` (draft SHA-256 `f91ae082...e77cef5`, see `docs/micro-tom_protocol_hashes.md`) |
| 1. Inventory (metadata only) | not started; starts only after the claim page is approved and its hash recorded | — |
| 2. Protocol | not started | — |
| 3. Test lock-away (approval point) | not started | — |
| 4-10 | not started | — |

## Waiting on the student

1. Approve the claim page (or ask for changes).
2. Write the hypothesis sentence in your own words in section 1 of the claim page (or tell the AI the sentence to
   paste in verbatim).

## Important findings so far

- Su et al. 2015 (Toulouse) has one USP author (E. Purgatto). Whether that merges the Toulouse and USP clusters must
  be decided by a written rule in the protocol before any Micro-Tom value is viewed. Go/no-go still holds on the
  starting inventory either way.

## How to resume

1. Read this file, then `docs/micro-tom_deviations_log.md` and the brief.
2. If the claim page is approved: record its SHA-256 in `docs/micro-tom_protocol_hashes.md` (approved row), commit,
   then start Phase 1 with metadata-only subagents for any paper that could hold a test cluster.

## Proposals outside this arm (not this arm's work)

- None yet.
