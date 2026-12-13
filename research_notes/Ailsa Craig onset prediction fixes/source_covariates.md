# Source covariates for onset and lab-level ethylene: 13 Ailsa Craig development series

Scope: the 13 series named in the brief (4 primary labs CAN09, GAM20, MA16, SAL07 plus the test-B training
extras BAR12, CHY24, GAR24 = BTI cluster and WAN14 = HZAU; list in `model/ailsa_craig/fit_ac.py` lines 85-122).
Read-only work. Nothing under `sealed/` or test-B/test-C holdout material was opened.

How each value was checked:
- Local PDFs read with pdftotext: MA16 article (`data/experimental/ailsa_craig/source_figures/MA16/MA16_article_PMC4706653.pdf`)
  and WAN14 article (`.../source_figures/WAN14/WAN14_article_PMC4071821.pdf`).
- Local PMC HTML: CAN09 (`.../source_figures/CAN09/CAN09_PMC2705034_article.html`).
- Open-access pages fetched as text: GAM20 (MDPI), SAL07 (PMC1914194), BAR12 (PMC3387696),
  CHY24 (PMC11387008), GAR24 (PMC11393070). The HTML copies are in `tmp_downloads/web/` and the PDF text in
  `tmp_downloads/srcpdf_txt/`. All of these are free copies; nothing paywalled was downloaded.
- Project records: the integrated CSV `data/experimental/ailsa_craig/Ailsa_Craig_Integrated.csv`, per-paper
  reviews `data/experimental/ailsa_craig/reviews/*.md`, and `data/experimental/ailsa_craig/verification/pass3_report.md`
  with `verification/pass3_extra_features/SAL07.csv`.
- No local PDF exists for CAN09, GAM20, SAL07, BAR12, CHY24 or GAR24. `source_papers/` holds only LUE10.

Quotes are kept to short method phrases, with the section or page given.

## Q1. What harvest and onset covariates does each source paper report, per series?

### Takeaway
Every series has a stage label. Only 5 of 13 have a harvest age in days after anthesis/pollination, and two of
those are population averages rather than measured ages. None of the 13 reports colour, firmness or respiration
measured at harvest on the ethylene fruit itself. The only same-fruit day-0 physiology besides ethylene is
SAL07's CO2 curve. All 13 do have an ethylene value at or near day 0, because it is part of each series.

### Cited Findings

**Master table.** Y = a number is reported. (Y) = only approximate, population-level, or read from a figure.
N = not reported. Reliability is how well the value can be read: H = text/table, M = digitised figure or
population mean, L = inferred or ambiguous.

| Series | Stage label | Harvest age (DPA/DAP) | Days harvest→breaker | Colour at harvest | Firmness at harvest | Day-0 ethylene (µL kg⁻¹ h⁻¹) | Day-0 respiration | Storage T / RH | Assay (fruit, jar, seal, sample) | Printed units |
|---|---|---|---|---|---|---|---|---|---|---|
| BAR12-F4B-AC | MG (Y, H) | N; lab AC anthesis→breaker ≈32.7 d (Fig 4A, n=71) (Y, M) | N | N | N | d1 = 0.24 (after 24 h hold) (Y, M) | N | room temp, no value / N | number of fruit not stated; glass jar of unstated volume; 2 h daily; 1 mL | nL g⁻¹ h⁻¹ |
| CAN09-T1-MGH | MG (Y, H) | 31 dpa (Y, H) | N | N (only "confirmed by color") | N | d1 = 0.86 (Y, H; table) | N | 20 °C / "high humidity" | 3-5 fruit, 500 mL, 1 h, 10 mL | nL g⁻¹ FW h⁻¹ |
| CAN09-T1-RRH | RR (Y, H) | 42 dpa (Y, H) | already past (RR) | N | N | d1 = 13.51 (Y, H) | N | 20 °C / high humidity | as above | as above |
| CHY24-F1F-30H | "30H" = 30 DPA, authors' MG (Y, H) | 30 DPA (Y, H) | ≈4 d (30H anthesis→breaker ≈34.0 d, Fig 1d) (Y, M) | N | N (firmness only at BR+5, Fig 1g) | BR (t=0) = 8.38 (Y, M) | N | lab bench, no value / N | ≥3 fruit per closed container; volume, time and GC not given | nL g⁻¹ h⁻¹ |
| GAM20-F2A-MG | MG (Y, H) | N | N | N (photos only, Fig 1) | N | N (days 0-3 not plotted; first = d4, 1.14) | N | 20 °C / 70 % RH | 1 fruit, 600 mL, 2 h every other day, 2×2.5 mL | pmol kg⁻¹ s⁻¹ |
| GAM20-F2B-BR | BR (Y, H) | N | 0 by label (L: d4 rate already 4.35, peak d8) | N | N | N (first = d4, 4.35) | N | 20 °C / 70 % RH | as above | as above |
| GAM20-F2C-EO | EO (Y, H) | N | past breaker by label | N | N | N (first = d4, 4.78) | N | 20 °C / 70 % RH | as above | as above |
| GAR24-F4B-C | BR (Y, H) | N | 0 by label | N on the ethylene fruit; carotenoids at BR on other fruit (Fig 5) | N | D1 = 4.09 (box median) (Y, M) | N | lab bench, no value / N | 1 fruit, 250 mL mason jar, 3 h daily, 1 mL | nL g⁻¹ h⁻¹ |
| MA16-F1-MG1 | MG1 (Y, H) | 39 DAP (Y, H) | N | N (photos, Fig 2a) | N | d0 = 0.002; class 0-0.1 (Y, H) | N | 25 °C, ventilated room / RH N | 1 fruit, 300 mL, 1 h, 1 mL | nL g⁻¹ FW h⁻¹ |
| MA16-AF1-MG2 | MG2 (Y, H) | N | N | N | N | d0 = 0.264; class 0.1-0.4 (Y, H) | N | 25 °C / N | as above | as above |
| MA16-AF1-MG3 | MG3 (Y, H) | N | N | N | N | d0 = 0.537; class 0.4-0.7 (Y, H) | N | 25 °C / N | as above | as above |
| SAL07-F2A-WT | MG by external colour (Y, H) | N (flowers tagged, age not given) | N | stage-mean a* at MG = −11.37 on other fruit, n=20 (Y, M) | N | d0 = 0.83 (or 1.43; axis-label anomaly) (Y, L) | **CO2 d0 = 12.0 ±2, same fruit (Y, M)** | 20 °C / N | 1 fruit, 475 mL, 2 h daily, sample volume for ethylene N | nL g⁻¹ h⁻¹ |
| WAN14-F5B-AC | BR (Y, H) | ≈38 DPA, population stage mapping (Y, M) | 0 by label | N (photo at BR+6, Fig 5C) | N | d0 = 1.59 (Y, M) | N | room temp, no value / N | 3 fruit per container; volume N; sealed 4 h, open 20 h daily | "ml kg⁻¹ hr⁻¹" [sic], read as µL |

**Evidence per series** (quotes and locations)

- **BAR12 (Barry et al. 2012, Plant Physiol 159:1086).** The Methods ("Ethylene Measurements") say MG fruit were held at room temperature for 24 h, then sealed each day for 2 h in glass jars with a 1-mL headspace sample on a Carle AGC 100 GC-FID. No jar volume, fruit number, fruit mass or DPA is given. Fig 4A legend: days "from anthesis to the onset of ripening", mean of 71 replicates. The project read AC at about 32.7 DPA from that panel. — [PMC3387696](https://pmc.ncbi.nlm.nih.gov/articles/PMC3387696/); `verification/pass3_report.md` row BAR12.
  - The Results state that the l1/l2 delay "was also observed in detached fruits harvested at the mature green stage". MG ethylene treatment led to ripening onset "within 2 d" for every genotype (Results, Supplemental Fig S2). — [PMC3387696](https://pmc.ncbi.nlm.nih.gov/articles/PMC3387696/)
  - Growing site is "either at Cornell University ... or at Michigan State University". Which site supplied the Fig 4 fruit is not stated. — [PMC3387696](https://pmc.ncbi.nlm.nih.gov/articles/PMC3387696/)
- **CAN09 (Cantu et al. 2009, Plant Physiol 150:1434).** Plant Material: fruit "tagged at 3 dpa and harvested at 31 dpa as MG and at 42 dpa as RR". Stages "were confirmed by the color, size, texture, and ethylene evolution", but none of those numbers is reported. Fruit were "incubated at 20°C in high humidity" (Fruit Inoculation). Ethylene Measurement: three to five fruit in "air-tight 500-mL glass containers for 1 h at 20°C", 10 mL headspace, Carle GC. Table I title gives units of nL g⁻¹ fresh weight h⁻¹ and "MG fruit at 31 dpa and RR fruit at 42 dpa". Fruit were pooled from greenhouse and field, 2007-2008. — [PMC2705034](https://pmc.ncbi.nlm.nih.gov/articles/PMC2705034/) (local copy `source_figures/CAN09/CAN09_PMC2705034_article.html`)
- **CHY24 (Chen et al. 2024, Hortic Res uhae199).** Methods (Plant materials): fruit "tagged at the anthesis stage and collected on recorded DPA". BTI greenhouse at 26-29 °C (16 h) and 15-18 °C (8 h). Fig 1 legend: harvested fruit were "left on the same lab bench for 42 days". Panel (d) gives the time from anthesis to breaker for 30H and the very-early-harvest fruit; panel (g) gives firmness at BR+5 only. Methods: "at least three VEH fruits were held together in a closed container", and the protocol is otherwise "as previously described [63]". Container volume, incubation time and temperature are not in this paper. — [PMC11387008](https://pmc.ncbi.nlm.nih.gov/articles/PMC11387008/)
  - The project read Fig 1d as 30H anthesis→breaker ≈34.0 d, so breaker came ≈4 d after the 30 DPA harvest. The extracted series' time origin is breaker, not harvest. — `reviews/CHY24.md`; CSV `Time Origin` for CHY24-F1F-30H
- **GAM20 (Gamrasni et al. 2020, Agronomy 10:1669).** Section 2.1: fruit at MG, BR and EO "were harvested in the early morning hours"; plants were grown "in an open field". No DAA, colour chart or mass. Section 2.2: controls were enclosed in 30 L airtight barrels for 20 h at 20 °C, then aerated. Section 2.7: "Fruit were held at 20 °C, 70% RH for 18 days". Individual fruit were enclosed for 2 h "in 600 mL airtight containers", with two 2.5 mL samples on a Varian 300 GC-FID, expressed as pmole kg⁻¹ s⁻¹. Fig 2 legend: mean ± SE, n = 3. No respiration, firmness or instrument colour was measured; colour is visual only (section 3.1). — [MDPI Agronomy 10(11):1669](https://www.mdpi.com/2073-4395/10/11/1669)
- **GAR24 (Garcia et al. 2024, Sci Rep 14).** Methods: one fruit per plant was harvested "at the breaker stage" and left on the lab bench overnight "to allow wound ethylene to subside". Fruit were then sealed in "250 ml air-tight mason jars" for 3 h, with 1 ml on an Agilent 6850 GC-FID, normalised to fruit mass, once per fruit per day for four days. Fig 4A gives fruit weight by stage. Weights were recorded on the carotenoid fruit (1-2 MG/BR/RR fruit per plant), which are not the ethylene fruit. — [PMC11393070](https://pmc.ncbi.nlm.nih.gov/articles/PMC11393070/)
  - Read from Fig 4A (control, blue): BR fruit weight median about 19 g, box about 18-21 g. This is an approximate visual reading, not a digitised value. — [Fig 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC11393070/) (local `source_figures/GAR24/41598_2024_71792_Fig4_HTML.jpg`)
- **MA16 (Ma et al. 2016, BMC Plant Biol 16:13).** Methods, p. 3 of 11: fruit were "picked according to the days after pollination (DAP)"; "MG1 was 39 DAP". Fruit were equilibrated to 25 °C overnight and then classified by their own ethylene rate: MG1 0-0.1, MG2 0.1-0.4, MG3 0.4-0.7 nL g⁻¹ FW h⁻¹. DAP for MG2/MG3 is not given. Fig 1 legend (p. 2): fruit in a "ventilated and temperature constant room"; each fruit in a "300 mL air tight container at 25 °C for 1 h", with 1 mL extracted. — [doi:10.1186/s12870-015-0634-y](https://doi.org/10.1186/s12870-015-0634-y) (local PDF read with pdftotext)
- **SAL07 (Saladié et al. 2007, Plant Physiol 144:1012).** Materials: stages were scored "based on external color" (Lashbrook et al. 1994). Flowers "were tagged on the day of anthesis", but no harvest DAA is reported. The section "Respiration Rate and Ethylene Production Measurements" says six fruit were harvested at MG and kept at 20 °C. Individual fruit "of known weight" were sealed "for 2 h in 475 mL glass jars", daily for 9 d, with CO2 (TCD GC, 1 mL) and ethylene (HP 5710A GC) both measured. Results say AC and DFD took similar time to reach MG, and AC took about 7 d less from Br to RR. No AC days-to-breaker is given. — [PMC1914194](https://pmc.ncbi.nlm.nih.gov/articles/PMC1914194/)
  - Fig 2C gives stage-mean a* (Minolta CR300, n = 20, other fruit): MG −11.37, Br −9.69 (project digitisation). The turgor-study text gives MG a* of about −7 to −3. — `reviews/SAL07.md`; [PMC1914194](https://pmc.ncbi.nlm.nih.gov/articles/PMC1914194/)
  - Fig 2B CO2 on the same six fruit, digitised in pass 3, days 0-9: 12.0, 18.7, 24.2, 22.5, 23.2, 21.8, 18.9, 18.5, 16.4, 11.2. The printed unit "mL/g/h" is read as mL kg⁻¹ h⁻¹. Tolerance is ±2 at d0. The CO2 peak (~25 at ~2.5 d) comes before the ethylene peak (d6). — `verification/pass3_extra_features/SAL07.csv`; `verification/pass3_report.md`
- **WAN14 (Wang et al. 2014, J Exp Bot 65:3005).** Materials, PDF p. 2: glasshouse with 60-75 % RH and "ambient temperature (>20 °C)". Flowers were tagged at full bloom, and IG/MG/BR/YR/RR were "picked at approximate 28, 35, 38, 41, and 44 DPA". "Ethylene assay": BR fruits "of approximately the same size" were kept "in sealed containers for 4h and left open for 20h each day (16 d) at room temperature", three fruits per biological replicate, following Vrebalov et al. (2009). Results (PDF p. 5): a WT peak "(6ml kg-1 h-1) at BR+3 d", a printed unit the project reads as µL. — [doi:10.1093/jxb/eru137](https://doi.org/10.1093/jxb/eru137) (local PDF read with pdftotext)

**Observed onset/peak timing in the extracted data** (CSV values, for context against the labels)
- MG-labelled series:
  - BAR12: first rise d3-4, peak d9 (18.5).
  - CAN09-MGH: rising to d3 (2.39).
  - GAM20-MG: peak d10 (7.29).
  - MA16-MG1: rise d2-3, peak d8 (5.58).
  - MA16-MG2: peak d4 (8.75).
  - MA16-MG3: peak d3 (8.66).
  - SAL07: rise from ~d1, peak d6 (12.15).
- BR-labelled series:
  - GAM20-BR: peak d8 (6.51).
  - GAR24: peak D2 (6.92).
  - WAN14: peak d3 (6.21).
- Later or other origins: GAM20-EO peak d6 (7.09); CAN09-RRH maximum at d1 (13.51); CHY24 maximum at breaker (8.38).
- Source: `data/experimental/ailsa_craig/Ailsa_Craig_Integrated.csv`

### Inferences
- The stage label does not map to one onset time across labs. "BR" fruit peak at d2-3 at GAR24/WAN14 (room temperature) but at d8 at GAM20 (20 °C, after the 20 h barrel mock seal). "MG" fruit peak anywhere from d3 to d10. This matches the error-budget finding that onset is the binding constraint.
- MA16 is the only lab where onset maturity was quantified at harvest on the same fruit (ethylene class plus a day-0 value), and it spans three classes within one protocol. Ordered by day-0 ethylene, MG1 → MG2 → MG3, peak day falls 8 → 4 → 3. That is the one within-lab evidence that a day-0 rate orders onset.
- Harvest DPA does not transfer as an absolute number. CAN09 MG at 31 dpa (still pre-climacteric at d3) and CHY24 30H (breaker ≈4 d after harvest) are similar ages. MA16-MG1 at 39 DAP was still at ~0 ethylene for 2 days at 25 °C. The labs' anthesis→breaker times also differ (BAR12 ≈32.7 d, CHY24 30H ≈34 d, WAN14 BR ≈38 DPA). DPA would need to be scaled by a lab-specific anthesis→breaker time, which only BAR12 and CHY24 report.

### Gaps
- No series reports hue, a*, USDA colour class or firmness measured at harvest on the ethylene fruit.
- Harvest DPA is absent for BAR12, GAM20 (all three), GAR24, MA16-MG2/MG3 and SAL07. SAL07 and BAR12 tagged flowers but did not print the age.
- CHY24's container, incubation time and temperature sit in its reference [63], which was not read here.
- BAR12 jar volume and fruit number were not found in the free PMC text.
- WAN14 container volume is in Vrebalov et al. (2009), not checked.
- GAM20's barrel load (fruit kg per 30 L) is not given. It may be in the cited 1-MCP Bio-Protocol (2017), not read.
- Fruit mass is not reported for any ethylene fruit, apart from GAR24's stage-level weights on other fruit.

## Q2. Is there a covariate available for most of the 13 series that could plausibly predict onset?

### Takeaway
No independent maturity covariate (DPA, colour, firmness, days-to-breaker) covers most of the 13. The only
quantity present in all 13 is the series' own first ethylene reading, plus the stage label. The early reading is
measured at different delays (d0, d1 after a 24 h hold, D1 after an overnight hold, or d4 for GAM20). The error
budget already found that, under the current model, it misleads the onset.

### Cited Findings
Coverage counts out of 13, from the Q1 table:
- **Stage label: 13/13.**
  - MG: 7 (BAR12, CAN09-MGH, GAM20-MG, MA16 ×3, SAL07).
  - BR: 3 (GAM20-BR, GAR24, WAN14).
  - Later stages or other origins: 3 (CAN09-RRH, GAM20-EO, CHY24 at breaker).
  - Sources: CSV `Experiment` and `Time Origin` columns; the papers above.
- **Harvest DPA/DAP: 5/13**, of which 3 are measured ages: CAN09-MGH 31, CAN09-RRH 42, MA16-MG1 39. The other 2 are a stage-DPA mapping (WAN14 ≈38) and a harvest-age design (CHY24 30). — [PMC2705034](https://pmc.ncbi.nlm.nih.gov/articles/PMC2705034/); [MA16](https://doi.org/10.1186/s12870-015-0634-y); [WAN14](https://doi.org/10.1093/jxb/eru137); [PMC11387008](https://pmc.ncbi.nlm.nih.gov/articles/PMC11387008/)
- **Days harvest→breaker, measured: 1/13** (CHY24 ≈4 d, from Fig 1d). It is 0 by definition for the 3 BR-harvested series, and negative for the 3 later-stage series. — [PMC11387008](https://pmc.ncbi.nlm.nih.gov/articles/PMC11387008/)
- **Lab anthesis→breaker reference: 2 labs.** BAR12 (≈32.7 d, n = 71) and CHY24 (≈34 d), with WAN14's ≈38 DPA BR mapping as a third approximate value. — [PMC3387696](https://pmc.ncbi.nlm.nih.gov/articles/PMC3387696/); `verification/pass3_report.md`
- **Colour at harvest: 1/13**, and on other fruit (SAL07 stage-mean a*). **Firmness at harvest: 0/13. Respiration at day 0: 1/13** (SAL07 CO2). — [PMC1914194](https://pmc.ncbi.nlm.nih.gov/articles/PMC1914194/); `verification/pass3_extra_features/SAL07.csv`
- **Ethylene at day 0 or first reading: 13/13**, but the delay since harvest varies:
  - d0 = harvest or treatment day: MA16, SAL07, WAN14, CHY24 (breaker).
  - d1 after a 24 h room-temperature hold: BAR12.
  - d1 after harvest: CAN09.
  - D1 after an overnight bench hold: GAR24.
  - First point at d4: GAM20.
  - Sources: CSV `Time Origin`; [PMC3387696](https://pmc.ncbi.nlm.nih.gov/articles/PMC3387696/); [PMC11393070](https://pmc.ncbi.nlm.nih.gov/articles/PMC11393070/); [MDPI](https://www.mdpi.com/2073-4395/10/11/1669)
- The project's error budget found that warm forecasts using early readings scored worse than cold ones in 4/5 labs. Its stated hypothesis is that the model's pre-climacteric ethylene is too high. — `docs/ailsa_craig_error_budget_RESULTS_20261213.md` (correction 22:05 and "What this means")

### Inferences
- The realistic covariate options are:
  1. **Stage label as an ordinal**: MG < BR < EO/RR. Usable for 13/13, but within-label spread is large (BR peaks d2-d8).
  2. **First ethylene reading, put on a common delay since harvest**: 13/13 in principle. It is the only covariate with within-lab support (MA16 MG1-3). To use it, the pre-climacteric level must be modelled correctly, and GAM20's d4 start means its "first reading" is not a harvest covariate.
  3. **Lab-scaled harvest age, DPA ÷ lab anthesis→breaker**: computable only for CHY24 (30/34). WAN14 is approximate (38/38 = 1 for BR). BAR12 has the lab reference but not the harvest age, and CAN09/MA16 have the age but not the lab reference. So it covers at most 2-3 series and cannot carry a model.
- For the 6 series harvested at or after breaker, the label already bounds onset near or before day 0. The onset problem sits mainly in the 7 MG series. For those, the independent covariates are:
  - CAN09-MGH: 31 dpa.
  - MA16-MG1/2/3: day-0 ethylene class (MG1 also has 39 DAP).
  - SAL07: day-0 CO2 and ethylene.
  - BAR12: lab anthesis→breaker only.
  - GAM20-MG: nothing beyond the label.
- A defensible, declared rule would be "onset from stage label plus first measured ethylene, with lab random effect". Calling DPA or colour a usable covariate for this set would overstate the data.

### Gaps
- Author requests could close the DPA gap for SAL07 and BAR12, which both tagged flowers. A draft for test-B authors exists (`docs/ailsa_craig_testB_author_requests_DRAFT.md`), but sending anything needs the user's OK.
- Whether GAM20's d0-d3 rates were measured but not plotted is unknown.

## Q3. Can units, headspace geometry or flow vs static measurement explain each lab's overall ethylene level?

### Takeaway
All 13 series use static (closed-jar) accumulation with GC-FID; none uses flow-through. So flow vs static cannot
explain lab levels. Unit handling is direct (nL g⁻¹ h⁻¹ = µL kg⁻¹ h⁻¹) except GAM20 (molar conversion, ~±2 %) and
WAN14 (printed "ml", assumed µL). These are small or binary issues. They do not order the labs' peak levels
(roughly 5.6-18.5). Uncorrected free-volume calculation and pooled-fruit averaging are possible explanations, but
the papers do not give enough detail to quantify either. Pre-treatment differences are documented and plausible.

### Cited Findings
- **Methods are all static.**
  - BAR12: jar sealed 2 h daily. [PMC3387696](https://pmc.ncbi.nlm.nih.gov/articles/PMC3387696/)
  - CAN09: 500 mL, 1 h. [PMC2705034](https://pmc.ncbi.nlm.nih.gov/articles/PMC2705034/)
  - CHY24: closed container. [PMC11387008](https://pmc.ncbi.nlm.nih.gov/articles/PMC11387008/)
  - GAM20: 600 mL, 2 h. [MDPI](https://www.mdpi.com/2073-4395/10/11/1669)
  - GAR24: 250 mL, 3 h. [PMC11393070](https://pmc.ncbi.nlm.nih.gov/articles/PMC11393070/)
  - MA16: 300 mL, 1 h. [MA16](https://doi.org/10.1186/s12870-015-0634-y)
  - SAL07: 475 mL, 2 h. [PMC1914194](https://pmc.ncbi.nlm.nih.gov/articles/PMC1914194/)
  - WAN14: sealed 4 h per day. [WAN14](https://doi.org/10.1093/jxb/eru137)
- **Per-lab level vs geometry** (peaks from the CSV; geometry from the papers):

| Lab (series) | Temp | Fruit per jar / jar / seal | Peak level (µL kg⁻¹ h⁻¹) | Unit handling |
|---|---|---|---|---|
| BAR12 (BTI) | room, no value | ? / ? / 2 h | 18.5 (d9) | direct |
| SAL07 (Cornell, Rose/Watkins) | 20 °C | 1 / 475 mL / 2 h | 12.2 (d6) | direct; y-axis label anomaly below 2 |
| CAN09 (UC Davis) | 20 °C | 3-5 / 500 mL / 1 h | RR 13.5 at d1 (peak not observed) | direct; "normalised to fruit weight and volume" |
| CHY24 (BTI) | bench, no value | ≥3 / ? / ? | 8.4 at breaker | direct |
| GAM20 (MIGAL) | 20 °C | 1 / 600 mL / 2 h | 6.5-7.3 | pmol kg⁻¹ s⁻¹ × 0.0866 (Vm at 20 °C assumed) |
| GAR24 (BTI/Cornell) | bench, no value | 1 (~19 g) / 250 mL / 3 h | 6.9 (box median) | direct |
| MA16 (CAU Beijing) | 25 °C | 1 / 300 mL / 1 h | 5.6 (MG1), 8.7 (MG2/3) | direct |
| WAN14 (HZAU) | room, no value | 3 / ? / 4 h daily | 6.2 | printed "ml", read as µL |

  Sources: CSV `Original units`, `Conversion`; `reviews/GAM20.md` (factor 0.086598; +1.7 % if the assay was at 25 °C);
  `reviews/WAN14.md`; the papers above.
- Warmer storage does not give higher peaks in this set. MA16 at 25 °C has the lowest MG1 peak (5.6). SAL07 at 20 °C reaches 12.2. — CSV; [MA16](https://doi.org/10.1186/s12870-015-0634-y); [PMC1914194](https://pmc.ncbi.nlm.nih.gov/articles/PMC1914194/)
- **Documented pre-treatments that differ by lab:**
  - GAM20 controls: 20 h in 30 L airtight barrels. [MDPI §2.2](https://www.mdpi.com/2073-4395/10/11/1669)
  - MA16 controls: mock vacuum-infiltrated through the stem scar after pedicel removal. The control shows a wound transient peaking at 5 h (Fig 5). [MA16](https://doi.org/10.1186/s12870-015-0634-y); `reviews/MA16.md`
  - CAN09: 10 % bleach dip, then high humidity. [PMC2705034](https://pmc.ncbi.nlm.nih.gov/articles/PMC2705034/)
  - WAN14: daily 4 h closure, so fruit sit in their own accumulated ethylene. [WAN14](https://doi.org/10.1093/jxb/eru137)
  - GAR24 and BAR12: overnight or 24 h bench hold before the first reading. [PMC11393070](https://pmc.ncbi.nlm.nih.gov/articles/PMC11393070/); [PMC3387696](https://pmc.ncbi.nlm.nih.gov/articles/PMC3387696/)
- **Replicate structure:**
  - Pooled fruit per jar: CAN09 (3-5), CHY24 (≥3), WAN14 (3).
  - Individual fruit, averaged: GAM20 n=3, GAR24 n=5, MA16 n=12 (MG1) or 6 (MG2/3), SAL07 n=6.
  - SAL07's review flags that averaging fruit with different onset times flattens and broadens the mean peak.
  - Sources: the papers above; `reviews/SAL07.md` issue 6.
- **Growing conditions:**
  - Open field, Israel: GAM20.
  - Greenhouse plus field pooled, Davis: CAN09.
  - Greenhouses: BTI (CHY24, GAR24) and Cornell/MSU (BAR12); Cornell (SAL07); Beijing at 25/20 °C (MA16); Wuhan, >20 °C (WAN14).
  - GAR24 control BR fruit were small (~19 g median, Fig 4A).
  - Sources: the papers above.

### Inferences
- Unit errors can be ruled out as the main driver. GAM20's conversion uncertainty is ~2 %. WAN14's "ml" is either right as µL or 1000× off, and the µL reading gives a typical value.
- Free-volume (jar minus fruit volume) handling is a plausible hidden lab factor. Only CAN09 says it normalised by fruit volume. If a lab used the gross jar volume, its rates are overstated by about jar/(jar − fruit volume). With unreported fruit masses this ranges from near 1.0 (GAR24: ~19 g in 250 mL) to perhaps 1.2-1.7 for multi-fruit jars (CAN09: 3-5 fruit in 500 mL). This is an estimate; the masses are not reported, so the factor cannot be computed per lab.
- The spread among individually measured MA16 series (MG1 n=12 peak 5.6 vs MG2/MG3 n=6 peaks 8.7) fits averaging over unsynchronised onsets: MG1 fruit spend longer before onset, so they spread more. It does not fit a measurement artefact, since all three share one protocol. A lab "level" estimate therefore partly reflects onset spread within the averaged group, not only per-fruit capacity.
- The largest level differences are inside the BTI cluster (BAR12 18.5 vs GAR24 6.9 vs CHY24 8.4). That argues against a single lab offset for BTI. It also points to fruit history as a lead to check, not a conclusion: BAR12 MG fruit at room temperature, GAR24 small potted-plant fruit, CHY24 harvested at 30 DPA.

### Gaps
- Fruit mass per ethylene fruit is missing in every paper, so neither free-volume bias nor jar fill ratio can be computed.
- Jar volume is missing for BAR12, CHY24 and WAN14. Room/bench temperature is missing for BAR12, CHY24, GAR24 and WAN14.
- None of the papers reports a calibration standard concentration or GC detection limit relevant to low pre-climacteric rates. Only GAR24 mentions "a standard of known concentration".
- No flow-through data exist in this set, so a static-vs-flow contrast cannot be tested here.
