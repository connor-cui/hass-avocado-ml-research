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
| `micro_tom/inventory_search.py` | Written new by Claude (Phase 1) | — | `9a5d4ef583579aebfc85339b8ce78f61f39a5022c8959ec0706507f866c83a96` (at Phase 1 close, commit 691a967) | AI-written |
| `micro_tom/inventory_screen.py` | Written new by Claude (Phase 1) | — | `5f3cdbe0fd18d7e4becdbc732bb18d7b81b47229a550ce289bd2ab65ca1d0139` (at Phase 1 close, commit 691a967) | AI-written |
| `micro_tom/inventory_snowball.py` | Written new by Claude (Phase 1) | — | `0f1ed59965e1b2c65a03faf630351a38b288c09f0077a4fd1b816e4e9b215300` (at Phase 1 close, commit 691a967) | AI-written |
| `micro_tom/inventory_record_screen.py` | Written new by Claude (Phase 1) | — | `1c1c283136a070b63aea3a1e7a8597a8dc9115c9a7d2e3967d6cc478ae6c1a65` (at Phase 1 close, commit 691a967) | AI-written |
| `micro_tom/inventory_candidates.py` | Written new by Claude (Phase 1) | — | `adaf601ec1b496da7bbb478b3fcf7b312b743a1308d4ab3037b4a1de61d37c8e` (at Phase 1 close, commit 691a967) | AI-written |
| `micro_tom/inventory_build.py` | Written new by Claude (Phase 1) | — | `b01d5593c8540bbadbe0fbb5990f1e66f268003450beacfb6138426dbfdef2e3` (at Phase 1 close, commit 691a967) | AI-written |
