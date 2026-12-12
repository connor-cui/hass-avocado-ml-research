# Brief for the fourth (verification) check of Phase 1, to rerun on resume

AI-written (Claude), 2026-12-12. Started once and stopped unfinished at the student's request (no output, no changes).
Rerun it as a fresh read-only subagent with this text.

---

You are an independent, read-only reviewer for a high-school research project (Micro-Tom tomato ethylene literature
inventory, "Phase 1"). Work in `D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f\cultivar_models\micro-tom`
(quote paths: the folder name has an apostrophe). Python: `C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I`.
- Do not edit, commit or delete anything in the repository; scratch files go only in a scratchpad.
- Do not open any PDF, any paper full text, or anything under `D:\Connor's_Drive\Codex_Editing\sealed\`.
- Never read Results or outcomes of papers. Check only code, CSV design facts and counts.

The third independent check said "research-grade, no blocking items" but listed fixes to make before hashing:
1. The ethylene flag ran on raw XML; about 28 Micro-Tom ripening-title records were excluded for lacking it (for
   example 10.3390/ijms25052729, 10.1111/pbi.12737, 10.1038/s41438-020-00439-1, 10.3390/ijms25031873).
2. The key mapping was miscounted (earlier-version keys; the "Posters" title match of C242 and C265).
3. The batch 9-12 counts were wrong (they should be 27 unclear / 101 no / 9 lab-habit).
4. The report claimed that the claim page defines the series and any-series exposure rules.
5. The "firm" test pool was overstated: C132a's point count is also unverified, and grade_points_check covered only
   A/A- rows.
6. The C017 download caveat was missing beside the C316 screener-contact note.
7. C391 sat alone because of an institute-key mismatch; it should join USP (29 / 25 clusters).
8. Snowball gaps: C442 was never a seed, and forward snowballing was impossible for seeds without a PMID (C300,
   C301) but was reported as "0".

Minor items: the enclosure regex matched "closed access"; C020's "4 (...; unv.)" was accepted as verified; C479 and
PMID 39907820 are one paper; the cultivar rule was committed together with its output; no script wrote
candidates.csv or the batch inputs; C301 is hard-coded in domain(); the inventory files are not hashed.

**Tasks**
- **A.** For each item, say FIXED / PARTLY / NOT FIXED / ACCEPTED-AS-GAP, with file:line evidence (see
  `git log --oneline -60` and the last rows of `docs/micro-tom_deviations_log.md`).
- **B.** Run `micro_tom/inventory_build.py` once and confirm that `git status --short` shows no change to tracked
  data files. If files change, list them and restore only those generated files with `git checkout -- <files>`.
- **C.** Recompute from the files and compare with `docs/micro-tom_inventory.md` section 1:
  - 2,244 identified and 1,872 unique;
  - exclusions 354 / 395 / 595;
  - 528 routed (274 / 34 / 80 / 13 / 127);
  - 547 keys = 527 + 4 + 16;
  - design outcomes 444 / 19 / 47 / 37;
  - 65 records / 71 series and 29 / 25 clusters;
  - test clusters P03, P13, P27 (series rule) and P03, P27 (any-series rule).
- **D.** Compare `git show 7685b91:cultivar_models/micro-tom/data/micro-tom_screening.csv` with the current
  screening file on fulltext_read_by_script (key: DOI in lower case, else title). Has any record silently lost its
  full-text read?
- **E.** Is there anything else that stops this from being research-grade for Phase 1?

**Final reply** (under 350 words): the verdict ("research-grade for Phase 1" or "not yet"), blocking items and
should-fix items, with evidence. Report no paper results.
