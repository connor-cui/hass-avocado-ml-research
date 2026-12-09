# Momotaro arm: status and resume point

AI-maintained (Claude). Updated in the same commit as every change of state, so any later session can resume from
GitHub. Last update: 2026-12-08.

- **Arm branch:** `claude/momotaro-054e9b` (named by the app when it made this worktree; it replaces the brief's
  `momotaro-tomato`, see the deviations log). Push with `GIT_TERMINAL_PROMPT=0 git push -q -u origin HEAD`.
- **Worktree:** `D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b`
- **Starting point:** tag `cultivar-pipeline-v1` (commit b2e323c); checked as an ancestor of HEAD on 2026-12-08, so
  no reset was needed.
- **Instructions:** `docs/cultivar_session_brief.md` v3 (repository root, SHA-256 in `momotaro_protocol_hashes.md`)
  with the Momotaro values and the Momotaro cultivar block; the student's two adjustments (folder layout under
  `cultivar_models/momotaro/`, app-named branch) are in the deviations log.

## Step table

| Phase | State | Output |
|---|---|---|
| 0. Claim page | **APPROVED 12-08** (revision 4, SHA-256 f1eea4d5...dedf789), by the AI under the student's conditional delegation after two independent AI reviews. Hypothesis: the student's, in `docs/momotaro_hypothesis_STUDENT.md`, due before reading the Phase 1 inventory | `docs/momotaro_context_and_claims.md` |
| 1. Inventory, metadata only | **in progress**: search protocol committed; membership adopted; four database searches done (raw outputs in `data/inventory/`); design checks running | `docs/momotaro_search_protocol.md` |
| 2. Protocol, go/no-go | not started; the go/no-go is expected to bind here | |
| 3. Test lock-away and freeze | not started | |
| 4-10 | not started | |

## Latest results

None. No Momotaro ethylene value has been digitised or viewed by this arm.

## What waits on the student

1. Write the hypothesis in your own words in `docs/momotaro_hypothesis_STUDENT.md` **before reading the Phase 1
   inventory** (the AI does not write it).
2. Optional: read the approved claim page yourself; any change now needs a logged deviation.

## How to resume

1. Open this worktree (or check out the branch above). Read this file, then `README.md` in this folder.
2. If Phase 0 is approved and its SHA-256 is in `momotaro_protocol_hashes.md`, start Phase 1 as the brief says
   (metadata-only inventory; possible test papers only through a metadata-only subagent).
3. Never open the Micro-Tom arm's branch, worktree, sealed folder or results.

## Proposals outside this arm (not this arm's work)

None yet.
