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
| 0. Claim page | revision 2 written; **independent AI review running**. The student delegated approval ("approve only if it's research level for that phase"); the hypothesis is the student's, in `docs/momotaro_hypothesis_STUDENT.md`, due before the Phase 3 freeze | `docs/momotaro_context_and_claims.md` |
| 1. Inventory, metadata only | not started (starts only after the Phase 0 hash is recorded) | |
| 2. Protocol, go/no-go | not started; the go/no-go is expected to bind here | |
| 3. Test lock-away and freeze | not started | |
| 4-10 | not started | |

## Latest results

None. No Momotaro ethylene value has been digitised or viewed by this arm.

## What waits on the student

1. Write the hypothesis in your own words in `docs/momotaro_hypothesis_STUDENT.md` (needed before the protocol is
   frozen in Phase 3; the AI does not write it).

## How to resume

1. Open this worktree (or check out the branch above). Read this file, then `README.md` in this folder.
2. If Phase 0 is approved and its SHA-256 is in `momotaro_protocol_hashes.md`, start Phase 1 as the brief says
   (metadata-only inventory; possible test papers only through a metadata-only subagent).
3. Never open the Micro-Tom arm's branch, worktree, sealed folder or results.

## Proposals outside this arm (not this arm's work)

None yet.
