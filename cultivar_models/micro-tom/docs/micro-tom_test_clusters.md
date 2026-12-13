# Micro-Tom arm: test clusters (FROZEN 2026-12-13 by delegation, with protocol v1.0)

AI-drafted (Claude), 2026-12-13. Made by applying protocol draft v0.7, sections 1-5, to the Phase 1 inventory (hashed
at 691a967). Two independent subagents reached the same roles row for row (`results/protocol/`). Nothing here has
been digitised. Once approved, the test clusters' figures go to the sealed folder in Phase 4 and are not opened by
the main session until Phase 8 scoring.

## Test clusters (primary, scored once; series rule)

| Cluster | Lab | Scored series | Class | Exposure | Notes |
|---|---|---|---|---|---|
| P03 | Northwest A&F University (horticulture) | C017, C022 | primary, 25 C | not exposed | 4-point counts unverified until Phase 4; C022: Methods (25 C) governs over a legend |
| P13 | UC Davis (plant sciences) | C132a (20 C arm) | primary, 20 C | not exposed under the series rule (claim page section 7) | drops under the any-series rule; the parent fit holds one UC Davis Ailsa Craig lab (disclosed) |
| P17 | ARO Volcani Center (postharvest) | C153 | primary, unstated temperature | not exposed | scored by the temperature-grid rule; wild type by the background rule; drops under the strict cultivar definition |
| P27 | Akdeniz University (horticulture) | C300 | primary, 20 C | not exposed | 5 points stated in Methods |

Expected G:
- 4 under the series rule (primary);
- 3 under the any-series rule (P13 out);
- 3 under screener-strict (P03 out);
- 2 under both together (descriptive);
- 1 under the strict cultivar definition (counts only).

G = 3-4 is the estimation tier: a 90 % interval and a Bayesian summary, no significance claim. G shrinks if a
series fails the 4-point check or a design check in Phase 4.

## Secondary (descriptive, never in G)

- **P28 (Meijo University): C301a, C301b.** Plotted against ripening stages, not days.
- **C132b (UC Davis 12.5 C arm).** Partly exposed; the extrapolation check of section 11.7.

## Development (fit and leave-one-lab-out; not test)

- **Scoring folds:**
  - P04: Toulouse cluster, with Pisa and Sichuan linked. C020 (mock); C018a, C111 (mock) and C117 (mock), all
    unstated temperature; C138 fit only.
  - P05: USP. C064a and C064b (mock); C035 descriptive only.
  - P09: Tsukuba. C106a.
- **Fit only:** P10 (Valencia), C114.

## Late additions

- One fixed rerun of the frozen search on 2027-05-01 (protocol section 11.8). Every new unexposed qualifying
  cluster joins the test automatically.
- There is no other route.

## Status

- Frozen by delegation together with protocol v1.0. See the protocol header for the student's words and for why
  this is AI review, not human review.
- The loader must refuse every series ID listed in the test table above (C017, C022, C132a, C153, C300) unless the
  scoring lock exists (brief, Phase 4). The secondary series C301a, C301b and C132b are handled like test series:
  sealed and digitised by subagents.
- The student's hypothesis sentence is still owed (protocol section 17). It changes no rule.
