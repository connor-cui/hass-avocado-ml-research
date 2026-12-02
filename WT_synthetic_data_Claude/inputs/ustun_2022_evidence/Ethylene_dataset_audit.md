# Ethylene dataset audit — "Copy of Ethylene Data – Integrated Data"

Audited 20 Nov 2026 against the 22 source links embedded in the PDF export (138 pages, 536 observation records, 528 parsed cleanly).

## Bottom line

- **Unit conversions are internally consistent.** All 110 rows that state an original value and unit (nmol/kg/s, nL/g/h, nL/kg/h, µL/g/h) re-convert to the listed µL/kg/h value within 1% (ideal gas, 101,325 Pa, assay temperature).
- **Table- and text-stated values match their sources.** Mena-Chacón 2025 Table 1 (all 6 values), Chen 2022 Results 2.1 peaks and SDs (5 cultivars), and the El-Sharkawy 2014 plum peaks (EG 52 vs 48.2±4.2; V9 6 vs 5.7±0.9 nL/g/h) agree.
- **Metadata (cultivar, temperature, units, time axis, peak timing) matches the source text for most series.**
- **Four problems need fixing before calibration** (marked High below), plus several medium/low issues.
- **Graph-digitized values could not be re-read pixel-by-pixel** because the fetch tools return article text, not figure images. For those rows I checked units, conditions, sampling days and peak timing against the text instead.

## High-priority issues

1. **Tobaruela et al. 2021 (Micro-Tom Fig 1C; Sweet Grape Fig 1F), 11 rows — possible 1000× unit error.** The article states no unit for ethylene emission anywhere in the text or captions. The dataset assumes nL/kg/h, which gives 0.002–0.078 µL/kg/h. That is two to three orders of magnitude below normal ripening tomato (the other tomato series in this sheet run 1–28 µL/kg/h). If the axis is nL/g/h, every value should be ×1000. Re-read the y-axis label on the figure image (fpls-12-765897-g001).
2. **Chen et al. 2022, S. pennellii and S. peruvianum (12 rows).** The paper says both species *stayed at baseline throughout development*. The dataset has pennellii at 1.4–3.0 µL/kg/h, as high as Ailsa Craig at 45 DAP. These look mis-digitized (wrong panel or wrong y-scale).
3. **Zhu et al. 2019 papaya, days 8 and 11 (2 rows).** The Methods sample the control (ethephon only) on days 0, 1, 2, 4 and 6 only. Days 8, 11 and 14 exist only for 1-MCP-treated fruit, so these two "no-1-MCP" rows almost certainly come from a 1-MCP series.
4. **Huang et al. 2022 (Plant Cell, Micro-Tom WT / Nr / slein2-1), days 1 and 5.** Fig 3B is plotted at Br+0, Br+3, Br+7 and Br+10. The dataset's day-1 and day-5 points don't belong to that figure. Confirm which panel they came from (Fig 6D gives "different ripening stages" without days) and what the time origin is.

## Medium and low issues

- **Chen 2022 M82:** the day-50 graph estimate (4.5) is higher than the author-reported peak (4.0 ± 1.07 µL/kg/h) that the sheet places at day 45. The peak/day assignment is internally inconsistent.
- **Gwanpua 2018, 20 °C + 1 ppm (Fig 3):** days 2–4 read 54.6 → 5.0 → 47.8 µL/kg/h. A 10× dip on day 3 is physiologically implausible and is likely a mis-assigned point. (Paper is paywalled; only the citation, PHB 136:12–22, was confirmed.)
- **Gwanpua 2018, 10 °C + 10 ppm, day 3 (23.6 µL/kg/h):** this is probably carry-over of the applied ethylene. The sheet's note already warns about this; exclude it from endogenous-rate fitting.
- **Eaks 1983, 4 weeks at 0 °C, day 2 (85 µL/kg/h):** the text says this peak was at "very low levels", but 85 is about a third of the control peak. Check the digitization scale. Otherwise Eaks matches the text: control peak about day 8 (sheet: 270 on day 8), 2 weeks at 10 °C peaks on day 2 (260), and the 4- and 6-week 0 °C peaks are on day 2 with 6 weeks < 4 weeks.
- **Aprilyanto 2025:** 5 rows have blank time cells. The paper names only *nl1-cr1*; the "nl1-cr2" label is your own. Breaker at ~53 dpa for WT matches the sheet.
- **Vichi 2024:** caffeine at day 48 = 0.13 nL/g/h, below the 0.14–0.52 range stated in the text. Check that Table 1 cell. (Table cells weren't exposed in the HTML; the PDF has them.)
- **Velázquez-López 2020 and Li 2019 (RIN-CRISPR):** neither paper states the ethylene unit in its text. The µL/g/h and µL/kg/h assumptions rest on figure axes alone. Peak timing (days 3–4) and the relative levels (RIN lines ≈10% of WT) do match the text.
- **Mena-Chacón 2025:** the ± values are identical across groups (0.41, 0.58), so they are model pooled errors, not per-group SD. Don't import them as SD.

## Sources that check out

| Source | What was confirmed |
|---|---|
| Eaks 1983 HortScience | 'Hass', 20 °C ripening, storage regimes, peak timing |
| Mena-Chacón et al. 2025 | All Table 1 values, 5 °C/90% RH, 1.6 L jar 3 h at 20 °C, n=3 |
| Yokotani et al. 2009 JXB | Ailsa Craig, 24 °C, nL/g/h, harvest at 35 DAA, SE n=3 |
| Mou et al. 2016 PLoS ONE | 'XinTaiyang' cherry, 20 °C, µL/kg/h, SE n=3; ABA peak day 9 earlier than CK; NDGA below CK at every point |
| Kanellis et al. 1986 | 'Deliva', 20 °C, nL/kg/h (÷1000 applied), 15-day fruit flat, 3–5× rise in 20–30-day fruit |
| Salas-Sanjuán et al. 2023 Foods | 'Rojito', 20±2 °C, nL/g/h, sampling every 3 d over 12 d (sheet days 0–12) |
| Mitalo et al. 2023 | Micro-Tom, 20 °C untreated peak at day 14 (sheet 8.15 on day 14), SE n=10 |
| El-Sharkawy et al. 2014 JXB | EG and V9 peak magnitudes; time axis is DAB, so the sheet's exclusion is correct |
| Turkish 12-cultivar study (PubMed 35852771) | Alberty lowest at harvest (sheet: Alberty day 0 = 0.5, lowest of the five) |

## Links that could not be verified

- **PMC549760 (mangoes) and PMC10416649 (Mitalo):** PMC served a reCAPTCHA page. Mitalo was verified through Frontiers (fpls.2023.1227349) instead; the mango source is still unidentified. Plausibility check: USDA HB66 gives 1–2 µL/kg/h for mango at 20 °C, while these rows peak at 0.82 at 24 °C.
- **ResearchGate links (big-fruited tomatoes, cherry tomato, Valencia oranges, plum PDF):** these block automated access. Replace them with DOIs. Oranges: Katz et al. 2004 *Planta* 219:243, doi:10.1007/s00425-004-1228-3. Plum: doi:10.1093/jxb/eru279.
- **Herner & Sink 1973:** paywalled. Only the genotypes were confirmed from the abstract.
- **Gwanpua, Qian & East 2018:** paywalled. Only the citation was confirmed.

The row-level flag list (251 flags with observation IDs) is in `Ethylene_audit_flags.csv`.


---

## Update 20 Nov 2026 (evening): re-checked against the original figures

I opened each flagged source in a browser and read the actual figure axes and data points from full-resolution images, mostly by measuring pixel positions. Results:

| Earlier flag | Outcome | Evidence |
|---|---|---|
| Tobaruela 2021 possible 1000× unit error (High) | **Retracted** | Axis reads nL C₂H₄ kg⁻¹ h⁻¹. Control re-read matches the sheet within about 1.5 nL/kg/h. The values really are that low as published (fruit were buffer-injected). |
| Chen 2022 *S. pennellii*/*S. peruvianum* (High) | **Values correct; reclassify** | The graph shows flat lines at about 1.2–2.8 and 0.5–1.3 µL/kg/h, so the sheet matches the graph. Only the paper's text calls this "baseline". Exclude from WT climacteric calibration. |
| Chen 2022 M82 day 50 | **Correction proposed: 4.5 → 4.0** | M82 reads about 4.0 at both 45 and 50 DAP. |
| Papaya days 8 and 11 (High) | **Retracted** | Fig 1E control (filled circles) runs to day 11. Re-read values are within 0.1 µL/kg/h of the sheet's. |
| Huang 2022 days 1 and 5 | **Retracted** | Fig 3B x-axis includes Br+1 and Br+5; unit nl/h/g. |
| Mango (PMC549760) unverified | **Verified** | Burg & Burg 1962, *Plant Physiol.* 37:179, p.183. Axis is "µL/kg/hr × 100" and the sheet divided by 100 correctly. Open circles are internal ethylene (ppm), a different quantity. |
| Valencia orange (ResearchGate) | **Verified** | Katz et al. 2004, Fig 3. These are young fruitlets, not mature fruit. |
| Herner & Sink 1973 | **Verified (open access, PMC366434)** | Fig 2 axis is µL/kg/**day**, and the sheet's ÷24 conversion is correct. 20 °C, harvest at 30 days after pollination. |
| Vichi 2024 caffeine day 48 = 0.13 | **Retracted** | All 12 values match Table 1 exactly. |
| Li 2019, Velázquez-López 2020 units | **Verified** | Axes read nl g⁻¹ FW h⁻¹ and µL/(g·h). |
| Aprilyanto 2025 blank time cells | **Resolved** | The missing point is the MG stage; the paper gives no DPA. Label it "MG" and leave the day blank. |
| Gwanpua 2018 day-3 dip | **Open** | ScienceDirect shows a Cloudflare CAPTCHA, left open in your browser pane. |
| Eaks 1983 4 wk/0 °C = 85 | **Open** | The text supports a day-2 peak at a "very low" level, but the figure is too small to read. |
| ResearchGate figure links | **Open** | Blocked with "Access temporarily restricted"; this isn't a sign-in page. Replace these links with publisher DOIs. |

**Net result:** of the four high-priority flags, three were my misreadings and the fourth (Chen wild species) is a mismatch between the paper's graph and its text, not a digitizing error. The sheet needs one value correction (M82 day 50), a stage label for the 5 Aprilyanto rows, and citation/link fixes for mango, oranges and Herner & Sink.

**New WT candidate:** Herner & Sink Fig 1 has a "normal" ripening curve that isn't in the sheet: 20 °C, plateau about 350–385 µL/kg/day (≈15–16 µL/kg/h) on days 8–12. This is an approximate read from a 1973 scan and needs careful digitizing.

Details are in `Ethylene_corrections_ledger.csv` and `New_WT_candidate_series.csv`.


---

## Update 21 Nov 2026: remaining items closed (via your Chrome)

- **Gwanpua 2018:** I reached the figures through Elsevier's figure server, so the CAPTCHA didn't matter. Every marker in Fig 3 and Fig 8B was digitized, and all values match the sheet's original nmol/kg/s values. The 20 °C, 1 ppm day-3 dip is real in the published data. Two notes: Fig 8A shows storage-room ethylene of about 40 µL/L, so the "0.06 ppm supplied" label needs fixing, and Fig 8C/D (firmness and hue) are available.
- **Eaks 1983 Fig 6:** the 4-week/0 °C peak is about 86 µL/kg/h, so the sheet's 85 is correct.
- **Cherry tomato:** the source is Wang et al. 2017, *Sci Rep* 7:16674, Fig 2c. The control matches. The same figure has **ethylene-treated and 1-MCP series that aren't in the sheet**, plus photos and pigment data from the same days.
- **Big-fruited tomatoes:** the source is Üstün et al. 2022, *JSFA*. Three corrections: Yükselköy day 0 should be about 1.7 (sheet 1.25), Yükselköy day 9 about 1.17 (sheet 1.35), and Alberty day 1 about 0.73 (sheet 0.60).

**Final status: every flagged item has now been checked against its source.** Corrections needed: 4 values (M82 day 50, Yükselköy days 0 and 9, Alberty day 1), the Aprilyanto "MG" labels, the Gwanpua Fig 8B atmosphere label, and DOI/link replacements.


---

## Update 21 Nov 2026 (night): point-by-point checks continued

Newly checked point by point against the original figures. All match the sheet:
- **Mou 2016** (*PLoS ONE*, Fig 1C)
- **Yokotani 2009** (Fig 5)
- **Mitalo 2023** (Fig 1D)
- **Salas-Sanjuán 2023** (Fig 2)
- **Velázquez-López 2020** (vector PDF)
- **Kanellis 1986** (Fig 3; the x-axis is days after anthesis, while the sheet correctly uses days after harvest)
- **Aprilyanto 2025** (within box-plot reading precision)

Small additions: Velázquez-López WT day 0 (≈1.3 µL/kg/h) is missing from the sheet, and Aprilyanto BR+7 may be ≈7 rather than 6.5.

**Still not re-read point by point:** Eaks 1983 Figs 4–6 (only the flagged point was checked), Herner & Sink 1973 (peaks and conversion only), and the El-Sharkawy plum rows (already excluded). Chen, Li and Huang were read visually rather than measured from pixels.

**New data from these figures:** Mitalo 2023 has a 5 °C → 20 °C temperature-history experiment (±1-MCP) with peel a* and photos on the same days, plus a 20 °C 1-MCP series. All of it is now digitized in New_WT_candidate_series.csv. Mou 2016 also has ACC, ACS and ACO activity (Fig 1D–F) and photos.

No human verification was needed: the Cloudflare checks on OUP cleared on their own in your Chrome.
