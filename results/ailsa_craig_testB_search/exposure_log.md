# Ailsa Craig test B search: exposure log

AI-maintained (Claude). One row per accidental sight of an ethylene value, peak, curve description or Results
text during the test-B literature search (`docs/ailsa_craig_testB_search_protocol.md`, section 1 rule 7). The
content seen is never recorded, only the paper and the kind of thing seen. A **new** paper listed here is marked
"exposed" in `candidates.csv` and cannot enter test B.

| Date | Paper | Stage of work | Kind of thing seen | Consequence |
|---|---|---|---|---|
| 2026-12-11 | CHH22 (Chen 2022, doi:10.3390/ijms231810788) and ADA21 (Adaskaveg 2021, doi:10.3389/fpls.2021.647035) | Step 2, reading file headers to list already-inventoried papers (`duplicates.csv` evidence column; `reviews/ADA21.md` table) | digitised values already stored in the project | None for test B: both are already-inventoried papers whose values were digitised earlier; they are not new candidates. Later header reads print DOIs only. |
| 2026-12-11 | KEV07, LIL17, LIS18, HU23, LUE10, MUR93, YOK09S (review headers) and ADA21 (first 12 lines) | Step 2, before the coordinator's rule 3 (no reading or `head` of `reviews/` or `digitised/`) arrived | First line (citation) of seven review files was printed; ADA21's first 12 lines included a table row (already logged above). For the seven files only the citation line was seen; no value, peak or curve wording | Done differently from rule 3 (logged here). No change: all are already-inventoried papers; MUR93 stays cleared because only its citation line and DOI line were printed. From now on DOIs come from `known_inventory.py`, which prints IDs only. |
| 2026-12-12 | (all papers in the design screen and record route) | Methods-only design screen, open-copy HTML extraction, presence check | No ethylene value, peak, curve wording or Results text was seen. Only verified Methods sentences without outcome words were printed; figure images were never opened; project files were read only by script, which printed counts. | none |
