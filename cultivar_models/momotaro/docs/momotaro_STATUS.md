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
| 1. Inventory, metadata only | **done 12-08** (searches, design checks, independent recheck, point counts; hashed) | `docs/momotaro_inventory.md`, `data/inventory/` |
| 2. Protocol, go/no-go | **NO-GO 12-08 accepted 12-10** (delegated). Path: single-lab calibration (N2) + exploratory check on GIF (MIE excluded, X3). Protocol **revision 8** after 6 independent reviews (each found real issues, now fixed) | `docs/momotaro_protocol_DRAFT.md` |
| 3. Test lock-away and freeze | test list written (`docs/momotaro_test_clusters.md`); **freeze waits on the student**: hypothesis file, explicit OK of the claim-page deviation, then one final review | |
| 4-10 | not started | |

## Latest results

None. No Momotaro ethylene value has been digitised or viewed by this arm.

## Gate before the first fit (brief Phase 3)

2026-12-10: the coordinating session reports that the Micro-Tom arm has **not** frozen a protocol or stopped at a
go/no-go (still Phase 1; last commit 55f16d6). No Momotaro fit may run until it does **and the student confirms it**.
Review, freeze and digitisation may continue.

## What waits on the student

1. **Write your hypothesis** in `docs/momotaro_hypothesis_STUDENT.md` (your own words; do this before reading
   `docs/momotaro_inventory.md`). The protocol freeze waits for it.
2. **Say yes or no to the deviation**: an exploratory, descriptive check on one external lab (Gifu) after the
   go/no-go failed. The claim page would have stopped the arm; reviewers asked for your explicit OK, not a general
   delegation. If no, the study is calibration only.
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
