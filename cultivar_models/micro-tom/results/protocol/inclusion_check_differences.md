# Section 14 inclusion check, round 1: differences and how each was resolved

AI-written (Claude), 2026-12-13.
- The main list (`inclusion_list_main.csv`, committed at ed17b22 under draft v0.4) was written before the check.
- The independent list (`inclusion_list_independent.csv`) was made by a fresh subagent from draft v0.4 and the
  five data CSVs only.
- Every difference is resolved by rewording a rule, never by moving a series by hand; the result is draft v0.5. The
  main list was then updated to v0.5 (changed rows are marked "v0.5" in its note column).

**Agreement under v0.4**
- Under the series rule, both lists give the same 4 test clusters: P03, P13, P17 (temperature-grid rule) and P27.
  G = 4.
- Under the any-series rule, both give P03, P17 and P27. G = 3.
- Both give the same development scoring folds (P04, P05, P09) and the same secondary test list entry (P28).
- Every excluded and unverified row agrees.

| # | Difference or gap (v0.4) | Role effect | Resolution in v0.5 |
|---|---|---|---|
| 1 | Valencia P10 (C114): the series rule counted exposure through primary-class series only, so literally P10 was unexposed and went to the secondary test list; the main list put it in development | C114: secondary test (independent) vs development fit-only (main) | Section 4: exposure is judged per role, so a secondary-list cluster is exposed through its own secondary-class series. C114 was partly exposed, so P10 goes to development (choice C14) |
| 2 | Any-series rule: does UC Davis P13 move to development? If it did, there would be 4 folds, which conflicts with section 8's "no tuning" | development folds under the sensitivity | Section 4: sensitivity readings remove clusters from the test only; development is fixed (C15) |
| 3 | Strict cultivar: read literally, every series with no stated seed source drops, leaving G = 1; section 5 mentioned only Volcani. "TGRC" had no accession number | sensitivity counts | Section 1: the literal consequence is now stated (P13 test, P09 fold: fails go/no-go, so counts only). TGRC is read as LA3911 (C16) |
| 4 | Unstated-temperature series in a development fold: scored or fit only? Breaker series in a fold: only implied fit-only | scoring set | Section 3: scored by the 11.4 grid rule, mirroring the test (C17); breaker and immature-green starts are explicitly fit-only |
| 5 | Stage axis: section 3 said "descriptive only", section 5 said secondary-only clusters "enter the fit" | none now | Section 5: only breaker and immature-green series enter the fit; stage-axis series never do |
| 6 | C442: design from an abstract only, yet not labelled unverified design | C442: fit-only, then counts nowhere | Section 2: unverified design is defined mechanically (domain label, or `fulltext_seen` not "yes"), so C442 counts nowhere. No fold or G changes |
| 7 | C111: a water-spray control is neither "untreated" nor "injected" | weight | Section 2 item 3 and section 6: a mock control is any water-, buffer- or solvent-only injection, spray, dip or infiltration; weight 0.5 |
| 8 | C022: Methods says 25 C, a legend says "room temperature" | class | Section 2: Methods governs and the conflict is logged (C16). C022 stays primary; P03 is a test cluster through C017 either way |
| 9 | Screener-strict: the C316 contact appeared only in the protocol; the exposure of a secondary-only cluster was undefined; no combined rule | sensitivity list | Section 4: both contacts are named (C316 for Northwest A&F, C301 for Meijo), with their source file. The rule is applied on top of the series rule and removes clusters from the test only |
| 10 | Units, basis and enclosure are unverified until Phase 4; the protocol covered only a failed 4-point check | future roles | Section 2: a Phase 4 finding that a series fails item 4 or X3 excludes it as a design fact, as for the 4-point rule. Unresolved units only add a label |
| 11 | "Figure viewed" read as seen | none | Section 4 says so explicitly |

**Next:** a fresh subagent repeats the check on v0.5 (round 2). The lists must match row for row.

## Round 2 (fresh subagent, draft v0.5)

**Result: the lists match row for row.** There are 0 role differences in 71 rows, and the weight labels agree.
- G = 4 under the series rule; 3 under the any-series rule (P13 drops); 3 under screener-strict (P03 drops).
- G = 1 under the strict cultivar definition (P13 only): counts only.
- Scoring folds P04, P05 and P09; P10 development fit-only; P28 secondary; C132b extrapolation.
- GO under both cluster structures.

It raised five wording points. None changes a role on the current data; draft v0.6 settles them by rule:

| # | Point (v0.5) | Resolution in v0.6 |
|---|---|---|
| 1 | C132a's exposure rested on the claim page, which the checker could not read | Section 4 restates the claim page's fixed UC Davis ruling |
| 2 | Screener-strict: the audit also records unattributed screener contact (a general Phase 1 note; web-search summaries in batches 9-12) | Section 4: only contacts tied to a named series or key range count. Batches 9-12 (C371-C499) hold no eligible series of a test or secondary cluster. The general note is reported as a limitation (choice C18) |
| 3 | If a fold's only scored series turned out sparse (2-3 points), was it still a fold? | Section 5: a fold needs a scored series with at least 4 points; otherwise it becomes fit-only, logged before any development score (C19) |
| 4 | C117 "33 DPA (early MG)" vs C138 "32 DPA (immature green)" | Section 3: the paper's own stage words decide; days after anthesis alone do not set a stage. C117 stays primary and C138 stays immature green, as both lists had them |
| 5 | C390 also meets the unverified-design test | Section 2: X5 is applied first, so duplicates follow their paper |

C022's possible non-independence from C017 matters only within P03. Labs are equally weighted (section 6), so it
does not change G.
