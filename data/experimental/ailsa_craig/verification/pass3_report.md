# Pass 3 verification: Ailsa Craig ethylene series used for fitting

Date: 2026-12-02. Scope: the 12 papers in `docs/ailsa_craig_fit_plan.md`. The development set is YOK09, SAL07, GAM20,
MA16, ITO21, LI20-AIR, WU26-F2B and CAN09. Test set A is BAR12, CHY24, GAR24 and WAN14.
Checked against: `Ailsa_Craig_Integrated.csv`, `reviews/<ID>.md`, `digitised/<ID>.csv` and the paper text.
No existing digitised, review or merged-CSV file was edited. Corrections are listed in section 3.

## Sources read

- Europe PMC `fullTextXML` returned HTTP 503 or 500 for every paper, so it was not used.
- NCBI efetch (PMC XML) gave the full text for YOK09, MA16, ITO21, LI20, WU26, GAR24 and WAN14.
- PMC returned no body XML for SAL07, CAN09, BAR12 and CHY24. Their PMC article HTML was read instead.
- GAM20 was read from the MDPI open-access HTML.
- All text copies were kept only in the session scratchpad.
- Figures came from the existing `source_figures/<ID>/` files. The LI20 supplement (`NPH-226-460-s001.pdf`) was
  already local. **No new images were downloaded.**

## 1. Pass/fail table

Key: P = pass, F = fail (correction needed), P* = pass with a flag or minor fix.
The criteria are (1) values against the text, (2) units and conversion, (3) time origin and temperature,
(4) error type and n, (5) the series is a true WT control, (6) completeness.

| Series | 1 Values vs text | 2 Units | 3 Time / Temp | 4 Error, n | 5 WT control | 6 Completeness | Overall |
|---|---|---|---|---|---|---|---|
| YOK09-F5-WT-no1MCP | P (no numbers in text) | P nl g-1 h-1 x1 | P day 0 = harvest at 35 DAA; storage and assay 24 C | P SE, n=3 | P* control stored in an airtight chamber with soda lime, vented daily | P* the Fig 3 on-vine WT series (30-55 DAA) is not extracted; no colour or CO2 measured | P* |
| SAL07-F2A-WT | P (no numbers) | P | P day 0 = MG detachment, 20 C | P none drawn, n=6 | P | **F, now fixed:** Fig 2B CO2 on the same 6 fruit was not extracted. It is now extracted | P after extra |
| GAM20-F2A/B/C | P: the 1-MCP peak delays in the text (MG 5 d, BR 7 d, EO 2 d) are reproduced by the figure. MG peak 84 pmol = 7.29 | P x0.0866 (Vm at 20 C) | P: axis printed as "Days after harvest at 20 C" | P SE, n=3 | P* controls sealed 20 h in a 30 L barrel (mock 1-MCP), then aired | P: photos only; amino acids by stage | P |
| MA16-F1-MG1, AF1-MG2/MG3 | P: control reaches 3 nL/g/h about 3 d after the OG arm (d5 2.71, d6 3.85). Day-0 staging matches the stated classes (MG1 0-0.1 → 0.002; MG2 0.1-0.4 → 0.26; MG3 0.4-0.7 → 0.54). Control peak d8 | P | P 25 C storage and assay, day 0 = treatment | P SD, n=12 (F1) and n=6 (AF1) | P* mock vacuum infiltration with heat-inactivated buffer; pedicel removed | P: colour photos only (Fig 2) | P |
| ITO21-F3C-WT | P: peak at day 5 matches the text. Mutant/WT peak ratios read from the figure (about 0.72 and 0.43) match the text (72% and 44%) | P | **P*: the Fig 3C storage temperature is not stated.** 25 C is inferred from the growth room and the Fig 2/3A storage. The legend says "just before breaker"; the text says "mature green fruits" | P SE, n≥4 | P | Firmness (Fig 3A: weeks 0-4, breaker-harvested, 25 C) and carotenoids (Fig 3B: B+10 only) are on other fruit and time points | P* |
| LI20-F2B-AIR | P: re-read visually 1.66 / 1.72 / 1.60 / 3.62 / 5.00 / 5.05 | P | P 0 h start, 25 C incubator, assay 25 C | P SD, n≥3 | **P*: Fig 2 legend says the atmosphere was replenished every 12 h (CSV says every 24 h).** Kept in a closed 1-L container | Fig S4 a*/L*/b* fits the F2A stage series, not F2B. Re-extracted. Fig 3a carotenoids (B, B+5, B+10), Fig 5a firmness (IM-B+10) and Fig 5b water loss are not extracted | P* |
| WU26-F2B-CON | P: the text says WT reached breaker after 2 d; ethylene rises 0.48 to 2.93 by d2 | P already µL kg-1 h-1 | P 25 C, day 0 = start of treatment | P SD, n = 3 x 4 fruit | P* air control in sealed containers, refreshed every 24 h for 3 cycles | Fig 2c firmness uses the same treatment and time course (not extracted); Fig 2a photos | **F (metadata): wrong assay description, see 3.1** |
| CAN09-T1-MGH / RRH | P: Table I matches exactly (0.86/1.47/2.39; 13.51/10.88/10.48) | P | P day 0 = harvest/inoculation day, 20 C, high humidity | P letters only; 3 sets of 3-5 fruit | P* healthy fruit, but disinfected in 10% bleach | P: nothing else measured on these fruit | P |
| BAR12-F4B-AC | P: no numbers in text. Fig 4A gives AC breaker at about 32.7 DPA (n=71) | P | P room temperature, Temp left blank; day 1 = first reading after a 24 h hold | **P*: d1-d2 SE (0.84, 0.90) may belong to l1/l2; d5-d6 AC caps are visible but blank** | P | Carotenoids only in ripe fruit (Supp Fig S1) | P* |
| CHY24-F1F-30H | P (no numbers) | P | P bench (room temperature), Temp blank; breaker about 4 d after the 30 DPA harvest (Fig 1d) | P SE, n≥6 (legend) | **P*: the authors call 30H the MG stage ("30H/MG"), not "immature green"** | Firmness at BR+5 only (Fig 1g), carotenoids at BR+5 (Fig S3), water loss (Fig 1h) | P* |
| GAR24-F4B-C | P: box median 4.09 | P | P D1 = day after breaker harvest; bench (room temperature) | P box plot, n=5 plants | P control potting (no inoculant) | Carotenoids by stage MG/BR/RR on other fruit (Fig 5); fruit weight (Fig 4A) | P |
| WAN14-F5B-AC | P: text "6 ml kg-1 h-1 at BR+3 d"; CSV 6.21 at d3, within the text's rounding | P* "ml" printed for both axis and text; read as µL (flagged) | P room temperature, day 0 = breaker harvest (about 38 DPA) | P type not stated, 3 biological x 3 technical | P* sealed 4 h each day | Photo at BR+6 only (Fig 5C); weight loss in storage (Fig 4A) | P |

Unit conversions: all mol-based series are in GAM20. 1 pmol kg-1 s-1 = 3600 x 24.055e-9 = 0.0866 µL kg-1 h-1 at
20 C and 101325 Pa, checked (84.13 x 0.0866 = 7.29). The assay temperature is not stated separately. If it were 25 C
the factor would be 0.0881 (+1.7%), which is negligible. Every other series is nL g-1 h-1 or µL kg-1 h-1 (x1).

## 2. Extra features (`verification/pass3_extra_features/`)

| File | Content | Why it matters |
|---|---|---|
| `SAL07.csv` + `SAL07_F2B_CO2_overlay.png` | **New.** AC CO2 production, Fig 2B, days 0-9, on the same 6 fruit and jars as the Fig 2A ethylene (20 C). Values 12.0, 18.7, 24.2, 22.5, 23.2, 21.8, 18.9, 18.5, 16.4, 11.2. Printed unit "mL/g/h"; it is almost certainly mL kg-1 h-1. Tolerance ±1 (±2 at d0, ±1.5 at d9) | The only same-fruit respiration time series in the 12 papers. The CO2 peak (about 25 at ~2.5 d) comes before the ethylene peak (d6) |
| `LI20.csv` + `LI20_FS4_overlay.png` | Fig S4 WT CIELAB a*, L*, b* (mean, SD) at IM/B/B+5/B+10, plus the derived h_ab (110, 105, 64, 52 deg) | Matches the LI20-F2A stage series, not the fitting series F2B-AIR. The independent re-read agrees with the CSV a* within 0.1 |

No other paper has a quantitative colour or respiration time series on the ethylene time points:
- YOK09, GAM20, MA16, WU26 and WAN14 have photos only.
- SAL07 Fig 2C a* is by stage on other fruit (already in the CSV, Reject).
- ITO21, CHY24, GAR24 and BAR12 have carotenoids or firmness at single stages.

This confirms the plan: there is no same-fruit colour time course in AC for the development series.

## 3. Required corrections (not applied)

1. **WU26 (all rows) and `reviews/WU26.md`:** the assay is wrong. The paper says: fruit sealed in a **300 mL**
   container for 2 h at 25 C, **1 mL** headspace, **Agilent 7890B** GC. The current text ("200 mL, 10 mL headspace,
   Varian 3300, alumina") is not in the paper. Values are unaffected.
2. **LI20-F2B-AIR Notes:** the Fig 2 legend says "replenished every 12 h". Replace "every 24 h". The daily replenishment
   applies to the Fig 1 ethylene and 1-MCP treatments. Also note that day-0 ethylene of 1.66 is high for MG fruit.
3. **ITO21-F3C-WT:** state that 25 C is inferred for Fig 3C storage, not printed. Record the conflict between the
   legend ("just before breaker") and the text ("mature green"). In the plan, list ITO21 as "25 C (inferred)" and test
   whether the fit is sensitive to leaving it out.
4. **CHY24-F1F-30H Applicability:** change "30 DPA immature-green" to "30 DPA, which the authors equate with MG (30H/MG);
   breaker about 4 d after harvest". Update review line 49 to match.
5. **BAR12-F4B-AC Std Dev:**
   - Blank d1 and d2, or keep them only as "attribution uncertain"; those caps may be the l1/l2 bars.
   - Add the AC SE at d5 and d6, about 0.3-0.4 (small caps are visible on the AC line).
6. **YOK09 completeness:** digitise the Fig 3 WT developmental ethylene series (on-vine, 30-55 DAA, SE n=3) for locked
   test set B. It is missing from `digitised/` and from the merged CSV.
7. **SAL07:** decide whether to merge `SAL07-F2B-WT-CO2` into a separate features table. Do not add it to the ethylene
   CSV schema. Also add to the SAL07 Notes that Fig 2B exists on the same fruit.

Flags to carry into fitting, with no data change:
- enclosed or mock-sealed controls (YOK09, GAM20, LI20, WU26, WAN14);
- mock infiltration (MA16);
- bleach-disinfected fruit (CAN09).

## 4. Digitisation-error floor (literature check)

| Study | What was tested | Finding |
|---|---|---|
| Shadish et al. 2009, Behav Res Methods 41:177 (UnGraph, 91 graphs) | Agreement between coders and with values in the text | Coders nearly identical; means correlated nearly perfectly with tabled values |
| Drevon et al. 2017, Behav Modif 41:323 (WebPlotDigitizer, 3596 points) | Inter-coder reliability and validity | Both high |
| Moeyaert et al. 2016, Behav Modif 40:874 (4 programs) | Reliability and validity by program | No difference between programs; **error depends on the individual graph**, not the software |
| Aydin & Yassikaya 2022, Perspect Behav Sci 45:239 (PlotDigitizer, 6846 points) | Reliability and validity | Nearly perfect |
| Jelicic Kadic et al. 2016, J Clin Epidemiol 74:119 (RCT figures) | Agreement with the authors' source data | 73-75% with software, 66-69% manual. Software is recommended |
| Burda et al. 2017, Res Synth Methods 8:258 (WebPlotDigitizer vs true data) | Percent difference from true values | Event rates 0.2-8.9%; continuous outcomes 0.2-30% (worst at small values and crowded plots); ICC > 0.95 |
| Cramond et al. 2019, Wellcome Open Res 3:157 | Points within a per-graph tolerance (about ±0.5 on a value of 6) | 41% with usual methods vs 70% with a click tool |

Internal checks agree with this:
- CAN09 Table I matches exactly.
- WAN14 peak is 6.21 against 6 in the text.
- ITO21 peak ratios are within about 1 percentage point.
- The pass-1 automatic and manual passes agree within 0.2 µL/kg/h.
- The pass-3 LI20 re-read is within 0.1 a*.

**Recommended floor.** Add this per-point digitisation SD in quadrature to the biological error:

> sd_dig = sqrt( (0.03·y)^2 + max(tol_i, 0.01·FS)^2 )

- tol_i is the CSV extraction tolerance and FS is the full-scale y-range of the axis.
- Double both terms (6% and 2% FS) for line-only or smoothed curves (SAL07), hidden or overlapping markers (YOK09 d1-3,
  BAR12 d1-3), box-plot medians (GAR24) and low-resolution bars (WU26).
- Use 0 for table values (CAN09).

On the log(y + 0.1) scale this is about 0.03-0.06 log units for points above 1 µL/kg/h. That is small next to the
between-fruit spread (SE/SD about 10-40%). For points below about 0.5 the absolute term dominates, so the error is
not negligible there; the 0.1 offset already absorbs most of it.
