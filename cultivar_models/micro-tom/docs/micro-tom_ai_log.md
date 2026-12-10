# Micro-Tom arm: AI-use log

AI-maintained (Claude, Opus 5.5 via Claude Code). Records which parts AI wrote, how each was checked, and where code
came from, so the student can complete an AI prompt log (ISEF Form 2A style). The student writes the hypothesis,
research plan, abstract, poster, conclusions and bibliography in their own words; the AI produces scaffolds, numbers
and verified source lists only.

## Documents

| Date | File | Written by | How checked |
|---|---|---|---|
| 2026-12-08 | `docs/micro-tom_context_and_claims.md` | AI draft; hypothesis sentence left blank for the student | Wording rules taken from the brief and the Ailsa Craig evidence ladder; DOIs cited (Gwanpua 2018, Cole 2010, Weston 2019, Su 2015) resolved on Crossref 2026-12-08 with matching title/authors/year; student approval pending |
| 2026-12-08 | `docs/micro-tom_context_and_claims.md` v2 and v2.1 | AI revisions | Two independent AI reviews of v1 (methods/statistics, cold read); every finding addressed and logged; both re-checked v2 (verdict: research-grade for Phase 0 after small edits); v2.1 applied those edits. Approved by the student's delegation, not by a human reviewer |
| 2026-12-08 | `docs/micro-tom_STATUS.md`, `_protocol_hashes.md`, `_deviations_log.md`, this file, `README.md` | AI | Records; hash recomputed from the committed blob |

## Prompts that started this arm

- Coordinating session's task message (2026-12-08): run the brief for Micro-Tom, with the folder and branch
  adjustments; stop at the Phase 0 claim page.
- Student (2026-12-08): "continue from where you left off and remember to commit the newest versions to github
  repeatedly so that you will remember where you left off from."
- Student (2026-12-08): "you can refine it, look over it and then approve only if tis research level for that phase" (delegated, conditional approval of the claim page).

## Code provenance

| File | Origin | Source file and commit | SHA-256 of source | Label |
|---|---|---|---|---|
| `micro_tom/inventory_search.py` | Written new by Claude (Phase 1) | — | `59a053805af14145…` (at Phase 1 close) | AI-written |
| `micro_tom/inventory_screen.py` | Written new by Claude (Phase 1) | — | `5e8064ea4c503ec7…` (at Phase 1 close) | AI-written |
| `micro_tom/inventory_snowball.py` | Written new by Claude (Phase 1) | — | `10a7cef6a9f20fca…` (at Phase 1 close) | AI-written |
| `micro_tom/inventory_record_screen.py` | Written new by Claude (Phase 1) | — | `b84bd868c98dbb75…` (at Phase 1 close) | AI-written |
| `micro_tom/inventory_build.py` | Written new by Claude (Phase 1) | — | `b92d437983896902…` (at Phase 1 close) | AI-written |
