# Reference repair batch log (append-only)

AI-written (Claude). Rules: `protocol_reference_repair.json` + `protocol_reference_repair_AMENDMENT1.json`
(+ Amendment 2 once pushed). Every start, interruption and rerun is appended here; nothing is edited.

- 2026-12-12 ~13:54: full runs started (2b all 10 barrels, 7 workers; 2c 3 series, 6 workers). PC slept ~14:20-18:19.
- 2026-12-12 ~19:45: both full runs killed at the student's request (smaller goals first). No draws or results had been
  saved; repair_2b.log printed acceptance rates for 7 chains only. Logs kept unedited (committed in b2daf6b).
- 2026-12-12 ~19:55: B1 (Amendment 1 subset, GWA18-T02 + GWA18-T05, 8 jobs / 8 workers) started after b2daf6b was pushed.
- 2026-12-12 20:48: B1 finished without interruption (chains 1,691-2,135 s each). Output repair_2b_subset.json + draws.
