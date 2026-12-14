# Reference repair batch log (append-only)

AI-written (Claude). Rules: `protocol_reference_repair.json` + `protocol_reference_repair_AMENDMENT1.json`
(+ Amendment 2 once pushed). Every start, interruption and rerun is appended here; nothing is edited.

- 2026-12-12 ~13:54: full runs started (2b all 10 barrels, 7 workers; 2c 3 series, 6 workers). PC slept ~14:20-18:19.
- 2026-12-12 ~19:45: both full runs killed at the student's request (smaller goals first). No draws or results had been
  saved; repair_2b.log printed acceptance rates for 7 chains only. Logs kept unedited (committed in b2daf6b).
- 2026-12-12 ~19:55: B1 (Amendment 1 subset, GWA18-T02 + GWA18-T05, 8 jobs / 8 workers) started after b2daf6b was pushed.
- 2026-12-12 20:48: B1 finished without interruption (chains 1,691-2,135 s each). Output repair_2b_subset.json + draws.
- 2026-12-12 20:50: Amendment 2 pushed (a365963). B2 (GWA18-T01 + GWA18-T03, 8 jobs / 8 workers) started.
- Correction (appended 20:52): the two B1-era times above were estimates. From file timestamps: full runs killed between 19:31 (last repair_2b.log write) and 20:12; B1 started 20:13 (repair_2b_subset.log created) and ran ~35 min.
- 2026-12-12 21:18: B2 finished without interruption (chains 1,602-1,685 s). T01 adequate, max gap 0.315 (k_diff), all overlap -> 2b rule NOT met (0.315 > 0.3); k_clim... see JSON. T03 adequate, max gap 0.015, rule met. Seed check: T01 acceptance rates 0.38/0.35/0.41/0.35 equal the aborted full run's log for barrel 0, as expected from identical seeds.
- 2026-12-12 21:18: B3 (GWA18-T04 + GWA18-T06, 8 jobs / 8 workers) started.
- 2026-12-12 22:19: B3 finished without interruption (chains 2,379-3,646 s). T04 NOT median-adequate (spread 0.211 > 0.15; R-hat k_diff 1.60) -> excluded from comparison counts by rule (its max gap 0.154 is reported only). T06 adequate (spread 0.120), max gap 0.909 (k_diff; k_clim 0.60), all overlap -> 2b rule NOT met.
- 2026-12-12 22:20: B4 (GWA18-T08 + GWA18-T09, 8 jobs / 8 workers) started.
- Deviation (appended 22:20): the B3 update to the abstract session listed a running tally across B1-B3 (adequate barrels; which meet the 2b rule). Amendment 2 says no pooled count is reported before all batches exist. Withdrawn in a follow-up message; per-batch numbers only from here. No analysis changed.
- 2026-12-13 00:58: B4 finished, exit 0, process never killed (chains 7,225-9,459 s wall). The PC switched power source at 22:58 (Kernel-Power 105) and entered Modern Standby 23:52-00:07, 00:22-00:28, 00:40-00:42 (Kernel-Power 506/507); the workers were paused, not stopped. Chains are seeded and deterministic, so the pauses change wall time only, not draws; not treated as an interruption (no rerun). T08 NOT median-adequate (spread 0.167 > 0.15, although every R-hat < 1.1) -> excluded from comparison counts by rule (max gap 0.199 reported only). T09 adequate, max gap 0.051, all overlap -> 2b rule met.
- 2026-12-13 01:00: B5 NOT started: PC on battery (40%, ~84 min estimated, discharging). A full 8-worker batch would likely drain it and force a hard shutdown. B5 waits for mains power; then C1-C3 (long-session slots).
- 2026-12-13 01:17: mains power confirmed (PowerOnline True, charging, 39%); student wrote "Plugged in" (relayed). B5 (GWA18-T10 + GWA18-T11) started with 8 workers despite ~10 other python workers from the tomato sessions: 8 jobs in one round beats 6 workers in two rounds; seeded chains, so the worker count changes wall time only.
- 2026-12-13 03:56: B5 finished, exit 0 (chains 4,745-9,556 s wall under heavy CPU sharing). T10 adequate (spread 0.081), max gap 0.322 (k_diff), all overlap -> 2b rule NOT met. T11 adequate, max gap 0.080 -> met. Session ended ~03:15 before B5 was logged/committed; logged now (14:45) from the saved JSON (file time 03:56).
- 2026-12-13 14:46: all 2b batches exist (B1-B5); reference_repair_combine.py 2b run -> repair_2b_all.json.
- 2026-12-13 14:43: C1, C2, C3 launched together (12 jobs, 3 processes x 4 workers), as Amendment 2 allows for one long slot; seeds depend only on series id, so results equal one-by-one runs. Student awake (daytime session).
- Correction: the '14:45'/'14:46' times in the two B5 entries above were typed by hand ahead of the clock; both happened at about 14:42-14:43.
- 2026-12-13 16:45: the Claude session restarted; C1-C3 python processes kept running (checked by command line), not interrupted.
- 2026-12-13 21:47: C1-C3 found stopped (no reference_repair_batch processes; no repair_C*.json; logs empty, last .err writes at the times listed in this commit). Most likely ended when the other arms were stopped and the PC shut down (~19:45); not a crash in the code (err shows only the usual rejected-proposal LSODA warnings). No result exists, nothing pooled. Rerun C1-C3 unchanged (same seeds) in a long mains-powered slot; not started at 2026-12-13 21:47 because the PC cannot stay on overnight.
- 2026-12-13 21:48: Amendment 3 declared (resumable per-job runner reference_repair_batch_v3.py, sha256 5a19e7e3b4aa...); no run yet.
- 2026-12-13 21:48: C1-C3 launched with reference_repair_batch_v3.py (3 processes x 4 workers); jobs save per chain.
