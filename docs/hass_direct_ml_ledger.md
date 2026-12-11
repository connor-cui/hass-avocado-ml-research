# Hass direct-ML programme ledger and prior-knowledge annex

AI-written (Claude), 7 Dec 2026, for gaps 5 and 6 of `reports/Hass ML research grade review.md`. **This ledger is RETROSPECTIVE.** It was compiled after all the studies below had run, from git history (first commit of each file on `main`) and the project READMEs. It is not a record kept at the time. The student should check it.

## Programme-level declaration

All Hass direct-ML results in `model/hass_direct_ml/` are **EXPLORATORY**, and **no confirmatory family exists**.

- Every study re-used the same 10 Gwanpua 2018 barrels (GWA18-T01 to T11; T07 is absent). Each next study was chosen after seeing the previous result, so the multiple-comparisons family is the whole programme (Gelman & Loken 2013).
- The external series (Eaks 1983, Eaks 1978) had been read by the AI agents before the studies using them were preregistered. Eaks 1983 was in the integrated master table before Study 2c, and Eaks 1978 was digitised by AI agents before the P1 quantitative amendment.
- A confirmatory claim needs data that nobody, human or AI, has looked at before a hashed protocol (for example Castellanos et al. 2016, if it is opened only after hashing).

## Who has seen what

- **Analysts.** The student, plus Claude agents (the coding agent, reviewer/auditor subagents and research subagents). Claude agents share context through this repository and their session summaries, so treat any file in the repo as seen by every later agent.
- **GWA18 barrels.** Seen since the first project phase (tomato/Hass model transfer, before 2 Dec), including published-parameter fits.
- **Eaks 1983 (5 Hass series).** In `Integrated master` (140 rows) before Study 2c. The 2c *network* never saw them; the *analysts* had.
- **Eaks 1978 (digitised Figs. 1-2).** Digitised 6 Dec by two AI agents (A and B). The student has not yet hand-checked any of it.

## Ledger: every look at outcome data

Times are local (UTC-5), from the first commit on `main`. "Seen before writing" lists the outcome data the analysts had already looked at when the protocol was written.

| # | Study | Protocol (first commit) | Results (first commit) | Data scored | Seen before writing the protocol | Status |
|---|---|---|---|---|---|---|
| 1 | Study 1 UDE (firmness) | `protocol.json`, `698aedd` 2 Dec 14:20. The hash stamp in `prerun_hashes.json` is 13:49 local; results were committed in the same commit | `results_study1`, `698aedd` 2 Dec 14:20 | Cranfield LDV firmness (Spain, 300 fruit) and Chile | Cranfield data analysed in earlier project reports (`model/hass_cranfield_firmness`) | Exploratory; relabelled 7 Dec |
| 2 | Study 2 Gaussian NPE | `protocol.json` (as 1) | `results_study2`, `03c1d1e` 2 Dec 17:10 | GWA18 T02, T05 (MCMC reference) | GWA18 barrels (published fits) | Not evaluable |
| 3 | Study 3 emulator + hierarchical Bayes | `protocol.json` (as 1) | `results_study3`, `180ced9` 2 Dec 16:07 | GWA18 LOBO (10 barrels) | GWA18 barrels | Not met; sampler unconverged, leaky |
| 4 | Study 2b mixture NPE | `protocol_2b.json`, `690a9b6` 2 Dec 18:38 | `results_study2b`, `93307c8` 2 Dec 19:02 | GWA18 T02, T05 | GWA18; Study 2's failure | Met (second attempt) |
| 5 | Study 2c design-conditioned NPE | `protocol_2c.json`, `75641d9` 2 Dec 22:06; amendments 1-2 on 6 Dec 03:54 and 04:14; deviations 6 Dec 03:41 | `results_study2c`, `c4f5601` 6 Dec 04:28 | Eaks 1983 (5 series) | Eaks 1983 rows in the integrated master; GWA18 | Not met |
| 6 | P1 detector (case and quantitative) | `protocol_2d_trust_P1.json`, `2a93cca` 6 Dec 04:27; amendment 1 at 13:08 | `p1_case_study.json`, `p1_quantitative.json` | Eaks 1983, Eaks 1978 (digitised) | Eaks 1983; Eaks 1978 digitised before amendment 1 | Pass did not survive the audit |
| 7 | 2c reference recheck (PSIS) | `protocol_2c_recheck.json`, `a04674b` 6 Dec 12:28 | `recheck.json` | Eaks 1983 (2 wk 0 °C) | 2c results | Confirms the 2c reference |
| 8 | P0 scorecard | `protocol_P0_scorecard.json`, `e7f93e7` 6 Dec 13:03 | `results_P0`, `a7a3a65` 6 Dec 13:21 | GWA18 LOBO (Study 3 predictions; outlet-gas replay) | Study 3 results | Leaky replay; no difference shown |
| 9 | Study 3i leak-free | `protocol_study3i.json`, `3621458` 6 Dec 14:31 | `results_study3i`, `b5edae2` 6 Dec 14:52 | GWA18 LOBO | Study 3 and P0 results | Inconclusive |
| 10 | P1b shared-parameter misfit | `protocol_P1b_shared.json`, `7c072fa` 6 Dec 14:33 | `p1b_shared.json` (`a7cf801`) | Eaks 1978 (digitised) | Eaks 1978; P1 results | Rule too lax; direction wrong at 35-40 °C |
| 11 | Study 3m mass balance | `protocol_study3m.json`, `c372f64` 6 Dec 15:47; deviations 15:59 | `results_study3m`, `b6d98dd` 6 Dec 15:59 | GWA18 LOBO | Studies 3, P0 and 3i | Inconclusive (±31% margin at best) |
| 12 | Study 3b consistent emulator + HMC | `protocol_study3b.json`, `8a18f66` 6 Dec 18:43; amendment 1 at 18:51 | `results_study3b`, `7f4a8e1` 6 Dec 18:51 | Synthetic only (gate failed; no real barrel scored) | Studies 3, 3i and 3m | Failed at the gate |
| 13 | Study 3c NUTS | `protocol_study3c.json` DRAFT, `716403d` 7 Dec 04:31, **not hashed** | `results_study3c`, `1f658c8` (pre-hash smoke test only) | One DEV synthetic set (smoke) | Everything above | Not started |
| 14 | Equivalence (post hoc) | none (post hoc) | `results_equivalence`, `ec64232` 7 Dec 10:16 | Saved scorecards of 3m, 3i, P0 | Everything above | All inconclusive |
| 15 | 3c-D identifiability diagnostics | `protocol_3c_diagnostics.json`, `d597010` 7 Dec | `results_3c_diagnostics`, `3271be0` 8 Dec | Synthetic only (no real efflux) | Everything above | Diagnostic |
| 16 | Add-on T (V_max temperature response) | `protocol_addon_T.json`, `ddbd4db` 8 Dec (code NOT hashed; deviation 1) | `results_addon_T`, `3740707` 8 Dec | Eaks 1978 (digitised), LOTO | Eaks 1978 (P1, P1b); a smoke look at one fold after the hash | Rules A and B not met |
| 17 | Add-on Blend (F4 + F5m 50/50) | `protocol_addon_blend.json` plus code, `8dbe9b3` 8 Dec | `results_addon_blend`, `7e10eb2` 8 Dec | Saved Study 3m folds (GWA18 LOBO) | Component scores known (Study 3m, equivalence) | Non-inferior (post hoc); not superior |
| 18 | Study 3c v2 (batch-age, Pyro NUTS) | `protocol_study3c_v2.json` plus code, `0f35017` 8 Dec | `results_study3c2`, `7fbf3e9` 8 Dec | Self-test targets only (no real barrel; gates refused) | Everything above; synthetic tag-8 pilots | FAILED at phase 0 |
| 19 | Add-on E (batch-age update from early readings) | `protocol_addon_E.json` plus code, `c99c79a` 8 Dec | `results_addon_E`, `c3e0d6d` 8 Dec | GWA18 LOBO, rest-of-series readings | Everything above | Primary not met |

**Count of looks at the GWA18 barrel outcomes in this folder:** at least 9 scored analyses (Studies 2, 2b, 3, P0, 3i, 3m, the equivalence and barrel-band re-analyses, and Add-on Blend), on top of earlier project phases.

## Prior-knowledge annex (van den Akker et al. 2021, Q8 / Q17 / Q18), retrospective

| Protocol | Q8: data access before writing | Q17: earlier uses of the data | Q18: prior knowledge that could bias the analysis | Q20-21: smallest effect of interest / power | Q23: plan if the model fails |
|---|---|---|---|---|---|
| `protocol.json` (Studies 1-3) | Cranfield, GWA18 fully accessed | Published fits; project reports on Cranfield | Knew the published parameters fit GWA18 (calibrated on T01-T09) | Point thresholds only; no power analysis | Not stated (Study 3's sampler never converged) |
| `protocol_2b.json` | as above | Study 2 | Knew Study 2 failed on shape | None | Not stated |
| `protocol_2c*.json` | Eaks 1983 rows read | Integrated master | Knew the Eaks lab/assay differed | 0.3 median-gap rule; no power | Adequacy rule for MCMC references (3 of 5) |
| `protocol_2d_trust_P1*.json` | Eaks 1978 digitised before amendment 1 | none | Knew 35-40 °C series behave differently | AUC rule; no power | Not stated |
| `protocol_P0_scorecard.json` | Study 3 predictions seen | Studies 2, 2b, 3 | Knew Study 3's MAE result | None (no margin) | Not stated |
| `protocol_study3i.json` | as above | + P0 | Knew P0 was a leaky replay | None (no margin) | Not stated |
| `protocol_P1b_shared.json` | Eaks 1978 | P1 | Knew P1's outcome | Lax rule (an audit finding) | Not stated |
| `protocol_study3m.json` | as above | + 3i | Knew 3i outcome and the gas mismatch | None (no margin) | Not stated |
| `protocol_study3b*.json` | as above | + 3m | Knew all earlier barrel results | Study 3's MAE rule (≥ 0.01, ≥ 6 barrels); no power | Kill at gates (applied) |
| `protocol_study3c.json` (draft) | as above | + 3b, smoke test on one DEV set | Knew everything above | **To add before hashing:** equivalence margin, TOST, MDE | Stop rules at self-test, dev and validation gates |

**From now on:** each new protocol carries these five fields itself, filled in before hashing.

**8 Dec 2026, student's decision.** The hierarchical-pooling line is closed. No new hierarchical study will be run, because it is not needed for the main project's methods. No further looks at the GWA18 barrel outcomes are planned in this folder.

**11 Dec 2026 additions** (the five fields are filled in for each new protocol):

| Protocol | Data seen before | Built on | Knowledge at design time | Margin / power | Stop rules |
|---|---|---|---|---|---|
| `hass_temperature_eval/protocol_refine.json` | All 4 data sets, fully scored | EVALUATION.md | Knew where the factor failed; flags, candidates and priors were chosen after that (post hoc, disclosed) | 0.02 log macro-MAE margin, beating every fold; no power (3 folds, minimum p 0.125) | None (exploratory) |
| `hass_blind_holdout3/protocol_holdout3.json` | Methods only for 1992; 1991 data scored; an extractor in holdout 1 had the page open but recorded no 1992 value | Holdouts 1-2; refinement part A | Knew the 1991 ratios and the model's cold-side gap | Rule-based (beat BLIND, within 0.05 of HOPKIRK-1991); n = 3 per family, no power | VOID if no shelf life reported |
| `hass_blind_holdout4/protocol_holdout4.json` | 1990/1991 storage tables unopened (a text extract existed on disk since 8 Dec, not opened; disclosed) | Holdouts 1-3 | Knew holdout-3 cold-side gap; H1 stated in the direction the data then contradicted | Rule-based, beat BLIND and EMP-1992; ~4-6 effective cells, no power | VOID if <5 P1 cells; S2 voided (1991 'data not shown', dev. 3) |
