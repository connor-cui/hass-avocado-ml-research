# Blind holdout: AI audit A (procedure and code), 8 Dec 2026, Claude subagent

Method: read-only review, plus an independent recomputation.

**Overall.** No defect changes a verdict. The independent recomputation matches `score.json` exactly. HB is robust;
HA PASS is marginal.

- **Order and hashes, verified** from commit times and the origin push reflog:
  - protocol, freezer and scorer (27df6f4) →
  - blind design and Amendment 1 (0c03f9d) →
  - frozen grids (1540f91) →
  - extraction B (f380ca6) →
  - extraction A and the merge (973d160) →
  - score (61c5da6).

  All stamped hashes match the current files. Some files differ only by CRLF line endings (autocrlf).
- **run_tol vs the original FP.run:** max abs difference 0 at 6-24 °C wherever the original runs. The original fails at
  23-24 °C on roundoff only: gas minima about 1e-15 to 1e-12.
- **LOW.** `_solve` also omits `mechanism.simulate`'s enzyme-conservation checks, although the protocol says
  "otherwise mechanism.simulate's checks". A spot check of 48 runs at 22-27 °C found 0 violations. Disclosure only.
- **LOW.** `freeze_grid` uses the same 400 parameter draws for both chamber assumptions. The original scheme used
  draws 401-800 for chamber 0.1. Same distribution, no bias. The seed (20261208) was fixed in the hashed code.
- **LOW.** `score_holdout_v2` drops non-finite draws per temperature without disclosure.
  - Chamber 0.0 failures concentrate at low temperatures: 66, 23, 12, 3 and 1 of 400 at 9, 12, 15, 18 and 21 °C.
  - This understates the UPPER tails at 9-15 °C (the 12 °C upper bound becomes unbounded if failures are counted as
    "did not ripen"). Lower bounds are unchanged.
  - Every verdict is identical under the conservative treatment.
- **Merge.** Using rule (b) for both digitisers is defensible, documented before scoring, and not outcome-driven:
  B's text set gives the same PASS/PASS.
- **Fragility (MEDIUM, not a defect).** HA PASS depends on 18 °C clearing its lower bound by 0.013 (1.195 vs 1.182).
  Within the digitisation resolution (18 °C 11.6-12.0 d; 21 °C 9.61-10.0 d), HA could be 2/4 (MIXED). The reference is
  effectively interval-censored between days 8 and 10. Report HA as "PASS, marginal"; HB is robust in every variant.
