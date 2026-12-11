# Ailsa Craig test B search: deviations log

AI-maintained (Claude). Changes to `docs/ailsa_craig_testB_search_protocol.md` after its first commit (55742bb),
with reasons. Kept here because the main Ailsa Craig deviations log is maintained by another session.

| Date | What | Planned as | What was done / why | Label |
|---|---|---|---|---|
| 2026-12-11 | Stricter exposure rules (coordinator, after an independent review of test-B v4) | Protocol 55742bb section 1 | Added section 1.0 (five rules) and section 2.1 (exposed/cleared DOI list) **before any search was run**. Figure captions are no longer read in the design screen (Methods only, cut out by a script). Exposure is lab-level: any exposed paper excludes its whole cluster. `known_inventory.py` changed to keep only DOIs from review files and to add an exposure column. Steps already done differently (review header lines printed before the rule arrived) are logged in `exposure_log.md`. | Pre-search amendment (coordinator instruction) |
