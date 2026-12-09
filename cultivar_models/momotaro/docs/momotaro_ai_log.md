# Momotaro arm: AI-use log

AI-maintained (Claude). Purpose: let the student complete an AI prompt log (ISEF Form 2A style) and state exactly
which parts of this arm the AI wrote and how each was checked. The student's own-words materials (hypothesis,
research plan, abstract, poster, conclusions, bibliography) are not written by the AI; the AI provides scaffolds,
numbers and verified source lists only.

## Documents

| Date | File | Written by | How it was checked |
|---|---|---|---|
| 12-08 | `docs/momotaro_context_and_claims.md` (all except section 6) | AI (Claude Opus 5.5), from the session brief v3, the next-two-cultivars report and the Momotaro inventory note | Checked against the brief's Phase 0 requirements and the Momotaro cultivar block; Gwanpua citation checked against the PDF's first page (authors Gwanpua, Qian, East; Postharvest Biol Technol 136 (2018) 12-22). Needs the student's review. |
| 12-08 | Claim page revisions 2-4 | AI, after two independent AI reviewer subagents (given the page and the brief, not this session's conclusions) | Review findings and fixes in the deviations log; approval by the AI under the student's delegation, recorded in the hashes file |
| 12-08 | `docs/momotaro_hypothesis_STUDENT.md` (hypothesis) | **the student** (not yet written; the AI wrote only the instructions at the top) | — |
| 12-08 | `README.md`, `docs/momotaro_STATUS.md`, `docs/momotaro_deviations_log.md`, `docs/momotaro_protocol_hashes.md`, this file | AI | Records only. |

## Code provenance

| File | Origin (written / copied from, source commit, SHA-256) | AI-generated portions | Tests |
|---|---|---|---|
| (none yet) | | | |

## Prompts

The session was started by the coordinating session with the brief `docs/cultivar_session_brief.md` v3 and the
student's two adjustments (folder layout, branch). The student's later messages in this session: "continue from where
you left off and remember to commit the newest versions to GitHub repeatedly"; "you can refine it, look over it and then approve only if its research level for that phase" (2026-12-08).
