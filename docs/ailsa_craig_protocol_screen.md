# Ailsa Craig data: protocol-fitness screen (2026-12-05)

AI-written (Claude), at the user's request: "consider which pieces of data aren't usable because their
labs weren't run in the way that we need it to be run ... just remove those, and double check that
you're extracting everything from these datasets ... on the PDFs themselves with auditing."

**Timing note (honesty).** These rules were written on 2026-12-05, after the development results had
been seen and while the digitisers' Notes/Applicability labels were known. They are derived from the
model's assumptions, not from residuals, but the screen is still post hoc and is logged as such in
`docs/ailsa_craig_deviations_log.md`. "Remove" means excluded from fitting/testing by a flag in the
code; no data row or file is deleted.

## What the model assumes (Gwanpua 2018 as transferred)

1. One detached fruit sample ripening on its own: Eqs. 1-2 have no plant supply or vine signals.
2. Ethylene escapes to ethylene-free air (C_out = 0 in Eq. 2). Headspace ethylene that builds up
   around the fruit for hours feeds back into autocatalysis and is not in the model.
3. A known, constant temperature (Arrhenius terms).
4. No treatment that changes ethylene synthesis or perception (1-MCP, ethylene/propylene,
   wounding, pathogen inoculation, chilling/heat, active chemicals).
5. The quantity is an ethylene production rate per fruit mass and time, on a defined time origin.

## Exclusion rules (fitting set and locked test A)

| Code | Rule | Applies to |
|---|---|---|
| X1 | Not detached during the ethylene time course (on-vine stage series) | fitting, test A |
| X2 | Ethylene-active treatment with no clean control arm: 1-MCP, ethylene/propylene, wounding or mock-wounding, pathogen, chilling/heat, active infiltrated compound | fitting, test A |
| X3 | Storage that keeps the fruit enclosed without ethylene scrubbing for >= 12 h in every 24 h (headspace accumulation), outside short assay incubations | fitting, test A |
| X4 | No stated constant storage temperature | fitting only (test A was designed with an unknown-temperature prior) |
| X5 | Not a convertible production rate, or no definable time origin | fitting, test A |
| X6 | Duplicate of another series (`duplicates.csv`) | all |
| X7 | Extracted values do not match the source figure/table beyond tolerance and cannot be corrected | all |

## Flags (kept, labelled, and dropped in a sensitivity analysis)

| Code | Flag |
|---|---|
| F1 | Enclosed 4-12 h per day, or a single long sealing (e.g. 20 h mock treatment) before or at day 0 |
| F2 | Physical handling that may induce stress ethylene: vacuum infiltration with a mock/buffer solution, injection of buffer |
| F3 | Assay incubation >= 12 h (accumulation assay), or CO2 not scrubbed during long enclosure |
| F4 | Start stage defined from the fruit's own ethylene (outcome-defined staging) |
| F5 | Fewer than 3 points (kept under the inclusive-data rule; quality labelled) |

## Procedure

1. Independent auditors re-read each used paper's Methods/legends (local PDF or open-access full
   text) and re-check every extracted point against the figure, and look for usable Ailsa Craig
   series or time points that were not extracted.
2. Claude verifies each finding against the source before acting.
3. The rules above are applied to the verified facts; the result is a table here and an
   `EXCLUDED` mapping in `model/ailsa_craig/fit_ac.py`.
4. Any change to the fitting set means every LOLO study must be re-run; earlier results stay as
   provenance.

## Result (2026-12-05)

Four independent auditors re-read the Methods/legends and re-measured every extracted point. Claude then
checked the exclusion facts in each paper's own text (Europe PMC full text) before acting.

**Extraction accuracy.** All re-measured points were within their stated tolerances except WU26-F2B-CON
day 7 (6.25 vs about 6.11-6.17; corrected to 6.15). MA16 values were confirmed exactly from the PDF vector
paths (MG2/MG3 had never been re-digitised before). Cell corrections (96 edits) are logged in
`data/experimental/ailsa_craig/verification/stage1_corrections_log.csv`, made by
`scripts/ailsa_craig/audit_20261205_corrections.py`.

| Series | Set before | Verdict | Evidence (source) |
|---|---|---|---|
| YOK09-F5-WT-no1MCP | fitting | **Excluded, X3** | Stored "in an airtight chamber with soda lime at 24 °C"; removed "daily for ventilation" (Methods, 1-MCP treatment) |
| LI20-F2B-AIR | fitting | **Excluded, X3** | MG fruit in an air-tight 1 L container "continually"; gases "replenished every 24 h" (Methods) |
| WU26-F2B-CON | fitting | **Excluded, X3** | "placed in sealed containers"; gas "replenished every 24 h for 3 cycles" (Methods) |
| ITO21-F3C-WT | fitting | **Fails X4 as written (correction 12-05); kept until the user decides** | The first verdict quoted "The fruits were stored at 25°C", but that sentence continues "and their firmness was measured" (firmness fruit). The Fig 3C ethylene fruit have no stated storage temperature; plants were grown at 25 °C. Harvest stage is also inconsistent (Results: mature green; legend: just before breaker) |
| GAM20 MG/BR/EO | fitting | Kept + F1 | Control fruit enclosed 20 h in barrels at day 0 (strongly implied) |
| MA16 MG1/MG2/MG3 | fitting | Kept + F2, F4 | Mock vacuum infiltration; stage defined by own ethylene; ventilated 25 °C room |
| SAL07-F2A-WT | fitting | Kept | 20 °C, daily 2 h jars; smoothed line without markers |
| CAN09 MGH/RRH | fitting | Kept (F4 borderline) | 20 °C, 1 h assay; enclosure during storage not stated |
| CAN09 MGW/RRW | unused | Excluded, X2 (unchanged) | Mock-wounded |
| BAR12, GAR24, CHY24-30H | test A | Kept | No X code; values match |
| WAN14 | test A | Kept + F1 | Sealed 4 h per day |
| CHY24 15H/20H | unused | Decided 12-05: test A, secondary only (see the test-A draft) | Pass every test-A rule; very early harvest (15/20 DPA) |
| All other unused series | unused | Exclusions confirmed | On-vine (X1), treated (X2) or no storage temperature (X4); none wrongly excluded |

**Other fixes.** `duplicates.csv`: the workbook duplicate is LI20-F2A-STAGE, not LI20-F2B-AIR. BAR12 days 1-2
error bars blanked (they may belong to other lines); CHY24 error type corrected (not stated for Fig 1f);
LI20 Notes (air replaced every 24 h, not 12 h); SAL07 Notes (misplaced "0" label; 0.83 stands).

**Consequence.** The fitting set falls from 13 series / 8 labs to 10 series / 5 labs (CAN09, GAM20, ITO21,
MA16, SAL07; 20 and 25 °C only). With 5 labs the smallest exact two-sided sign-flip p is 2/32 = 0.0625, so
the repaired decision rule's significance test can no longer pass on development folds; the rule must be
re-specified (user decision) before the re-run is interpreted. All earlier LOLO results were made on the
13-series set; they stay as provenance and cannot be re-evaluated (guard in `evaluate_ac.problem_from_meta`).

**Not verified (need the user to obtain):** MUR93 (possible 20 °C AC control curve), LIL17 (untreated AC
control), YOK09 supplementary Fig S1 (second WT run, same X3 issue), LU01 (detachment not stated).
