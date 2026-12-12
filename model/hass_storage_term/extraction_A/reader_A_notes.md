# Reader A notes

Tools: pdftotext (xpdf 4.06, `-table` mode) for text tables; pypdf (copied into D:/hass_research_tmp/extract_A/lib) for PDF internals. Temporary files are in D:/hass_research_tmp/extract_A/.

## Dixon2008 (Dixon et al., NZAGA Annual Research Report Vol 8: 111-122)

- Source: Table 1, "Ripening time of late season 'Hass' avocado fruit stored for 14 or 28 days at low temperatures after harvest in February and April." I read the values from `pdftotext -table` output, which lays the table out cleanly. The plain text.txt version scrambles the columns.
- Endpoint definition: the paper gives no firmness number. Methods: fruit were stored "before removal to 19.5 ± 1°C, 65% ± 5% relative humidity for ripening" and "once eating ripe were assessed for internal disorders according to the Avocado Industry Council Fruit Assessment Manual". Results: "The time taken to ripen after storage..." So value_days counts from removal to 19.5 C until eating ripe.
- Lots: Orchard A and B (paper labels), each harvested on 9/2/2007 (February) and 27/4/2007 (April). lot_id values are orchardA_Feb, orchardB_Feb, orchardA_Apr and orchardB_Apr. The aims text says "February and March", but the actual second harvest was April (26-27/4/2007, with the table header showing 27/4/2007). I used Apr.
- Non-stored control: one value per harvest x orchard. It sits under the 14-day columns of Table 1 but applies to the whole harvest x orchard. Those fruit were ripened at 19.5 C right after harvest, so days from the start of ripening equal days from harvest.
- Storage: 1, 2, 3, 4 and 5 C (±0.5 C), 85% ± 5% RH, in temperature-controlled cabinets. No MA or coating is mentioned, so air_yes_no = yes. I left rh_pct blank for Dixon because I take that column to mean the UVG run RH. The RH values are in the note.
- Tukey letters (a/b/c) are left out of value_days and quoted in the note. One cell is printed "7.3ac" (Feb, 28 d, Orchard A, 1 C). I copied it as printed.
- I did not include the "Average" row or column of Table 1, because they are not condition means.
- No censoring: every condition reports a mean ripening time.
- 44 rows: 4 lots x (1 control + 5 temperatures x 2 durations).

## VazquezLopez2022 (Agrociencia 56(4), doi 10.47163/agrociencia.v56i4.2460)

- Design: RT-21 (21 °C), REF-8 (8 °C, normal air) and MAP-8 (8 °C, passive MAP in an AG Fresh Liner Box bag). Storage lasted 0, 8, 16, 24 and 32 d. Each was followed by post-storage ripening (PSR) at 21 °C in air for 0, 2, 4 and 6 d. So the paper does follow fruit at the ripening temperature after storage.
- The paper states no ripe criterion. I used the task default: days at 21 °C until mean firmness first falls below 15 N, linearly interpolated between sampling days. PSR day 0 is the firmness at removal, taken from the storage line.
- Firmness units: N, defined as "maximum compression force", measured with an 11 mm spherical tip at 5 mm deformation (Chatillon DFE 100).
- All values come from Figure 1. There is no table. Every row carries the required "figure 1, read by eye" phrase. In practice I did not read by eye: the figure is vector graphics, so I took the marker and bar coordinates from the PDF content stream and converted them using the axis frame (0-100 N; day spacing 9.18 pt per day). The conversion matches the text: initial firmness 96.5/86.5/93.6 N vs. the stated 96.6/86.5/93.7; REF 16 d = 32.5% retention (stated 32.6%); MAP 32 d = 78.2% (stated 78.2%); MAP-PSR day 34 = 60.3% (stated 60.3%); REF-PSR day 34 = 8.5% (stated 8.4%). Error bars are ±6 N (half of the LSD of 12 N). The full PSR firmness sequence is written into each row's note.
- How I assigned the bar series: the figure has three bar series. One has 7 bars at days 2, 4, 6, 10, 12, 14 and 18. That is RT-21PSR, since RT was only measured up to day 16. One has 12 bars and one has 12 green bars. I took the green series as MAP-21PSR because it matches the green MAP-8 triangles. The other 12-bar series is REF-21PSR. The magnitudes agree with the text in both cases (for example MAP 60.3% and REF 8.4% at day 34). My render could not show the legend colours, so the RT/REF bar colours themselves are unverified. The bar counts and the text values support this assignment.
- Never-stored row: the paper says "Fruits with zero days of storage plus two, four, and six days of post-storage ripening are the control for RT." I used day 0 (96.5 N) and the control bars at PSR days 2, 4 and 6 (all about 4-5 N). Caveat: firmness has already fallen to about 5 N by day 2, so the interpolated value (under 2 d) depends entirely on a straight line between day 0 and day 2. The RT-21 storage line (fruit held at 21 °C) is 6.2 N at day 8, which agrees that the fruit were soft early. I excluded the RT-21 "stored" arms (8 and 16 d at 21 °C), because that is warm holding, not cold storage.
- REF 24 d: firmness at removal is 15.35 N, barely above 15 N. The interpolated value of 0.09 d is therefore very sensitive to reading error. Treat it as essentially ripe at removal.
- REF 32 d: firmness at removal is 8.2 N, below 15 N. I coded censored = yes with value 0 ("ripe at removal").
- MAP arms are recorded with air_yes_no = no, as instructed.
- The paper does not report RH, so rh_pct is blank. Fruit came from a single lot, so lot_id = all.
- 9 rows: 1 never-stored, 4 REF-8 air, 4 MAP-8.

## RodriguezAlarcon2021 (UVG thesis, "Prediccion de problemas de calidad en aguacate Hass...", 2021)

- The two folders (UVG_53587d79_prediccion/src.pdf and UVG_Guatemala_Hass/uvg.pdf) contain the same file, byte for byte (checked with `cmp`). I read uvg.pdf.
- Design (Cuadro 1): full 3^3 factorial with T 4/10/22 C, RH 75/85/95% and drop height 0.25/0.50/1.00 m, giving 27 runs of 28 fruit each. Fruit were placed in their condition on harvest day and held there constantly. There was no separate storage then ripening, so storage_days = 0 and ripening_T_C = the run temperature. Sampling: 2 fruit every 2 d, for "aproximadamente 26 dias o hasta que los aguacates ya no contaban con las caracteristicas aceptables de exportacion".
- Endpoint chosen: sec. 7.4 says "se establecio como limite maximo de calidad el valor 3 de la cartilla de color externo (Figura 10), ya que a partir de ese valor el aguacate no cuenta con las caracteristicas de calidad deseadas en la exportacion". This is the only limit the thesis ties explicitly to vida util and export quality. value_days = the first sampling day on which the mean external colour of the 2 sampled fruit is >= 3. I did not interpolate because colour is an ordinal 1-5 card score.
- Data source: annex Cuadro 14 (external colour, internal colour, firmness in kg) and Cuadro 13 (CO2, weight loss, dry matter). I copied every row with `pdftotext -table` and parsed them by script: 756 rows each, 27 runs x 2 replicates x 14 days (0-26). No values come from figures.
- Judgement calls. Each row's note records the alternatives so a reconciler can switch definition:
  1. The colour data are noisy and do not always rise steadily. Several 4 C runs reach a mean of 3 at day 10 and then fall back to 2 or 2.5. The note gives "first day mean stays >= 3 thereafter". Under that definition the 4 C and 10 C values move later, often by 4-8 d.
  2. The thesis also names other rejection criteria: firmness < 13 kg ("Se establecio como parametro de rechazo cuando el aguacate Hass llegara a una firmeza menor a 13 Kg") and weight loss > 10%. The first day each was met is in the note. Firmness readings of exactly "13" are not counted as < 13. Readings marked "<x" are counted.
  3. Last observed day: sampling stopped when the fruit lost export quality. For the 22 C runs this end day sits 2-8 d after the colour-3 day. The narrative ("4 and 10 C ... vida util similar de 26 dias"; 22 C "10 a 16 dias") is closer to the last observed day than to the colour-3 day. If the intended limit is "end of acceptability (observation stopped)", use the last observed day in the note.
  4. The text says 1.00 m drops cut shelf life by 1-2 d (or 2-3 d). Under my primary definition this effect is not consistent at 4 C.
- Artefact: Cuadro 14 prints colour and firmness at day 26 for 22 C runs (75/0.5, 85/0.5, 95/0.25, 95/0.5, 95/1.0). For those runs, days 18-24 (or 12-24) are NA, and Cuadro 13 is NA at day 26. The printed values duplicate other runs' day-26 rows; for example 22/75/0.5 equals 10/75/0.5 (checked in the raw text). I treated them as copy errors and ignored them.
- lot_id = all. The thesis gives the four harvest dates (8 Aug: 6 runs, 5 Sep: 6, 3 Oct: 6, 31 Oct: 9) but never says which run used which date. The day-0 CO2 values in Cuadro 13 form four groups of 6/6/6/9 runs (790/796, 1257/1349, 1335, 1937/1948 ppm). The 9-run group is presumably 31 Oct. I could not assign the other three groups to dates, so each row's note carries its group label.
- None of the 27 runs is censored under the primary definition: every run reached a mean colour of 3 by its last observation. Three 4 C runs and one 10 C run reached it only on day 26, the last sampling day.
- The 22 C runs were held in a cardboard box at room temperature with data loggers. The thesis says RH 75% used dehumidifiers. I filled rh_pct and drop_m from the design codes.
- The shelf-life equations (Eqs. 6-8) are garbled in the PDF text layer. I did not use them.
- 27 rows.

## Summary of judgement calls across sources
- Dixon: copied directly from table; letters stripped.
- Vazquez: figure-derived (vector digitisation), 15 N default criterion, never-stored control taken from RT 0-d PSR bars.
- Rodriguez Alarcon: colour >= 3 (run mean, first day) as primary; alternatives in notes.
