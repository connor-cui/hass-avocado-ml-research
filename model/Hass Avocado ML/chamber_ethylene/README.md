# Step 1B · Measured chamber ethylene

Figures 2 and 8A show how much ethylene was in the gas leaving each barrel. I traced those points on their original storage days. I found no numerical outlet files in the project, the audit, or accessible public records for this paper. These tables contain graph reads. For lab readings and exact times, ask the authors for the original outlet logs, with one file or label per barrel. [Gwanpua, Qian and East (2018), Table 1 and Figs. 2 and 8A](https://doi.org/10.1016/j.postharvbio.2017.10.002)

## Which barrels are ready?

**Five barrels are ready for a graph-based replay. Six need a stated scenario. One lacks a full input history.** The table shows days with a traceable center, followed by the last day needed for the response. The three 20 °C traces in Figure 2 and the 20 °C trace in Figure 8A extend past the day-8 response window.

| Barrel | Figure and condition | Traced days / required last day | Decision |
| --- | --- | --- | --- |
| T01 | 2 · 20 °C, air | 3–10 / 8 | Run day-zero bounds of 0 and 0.8 µL/L. The circle meets the axis and square. Day 8 has no separate circle that can be read. |
| T02 | 2 · 20 °C, 1 µL/L | 0–10 / 8 | Ready. |
| T03 | 2 · 20 °C, 10 µL/L | 0–10 / 8 | Ready. |
| T04 | 2 · 10 °C, air | 3–14 / 14 | Run day-zero bounds of 0 and 0.8 µL/L. The start overlaps. The day-5 circle is partial. |
| T05 | 2 · 10 °C, 1 µL/L | 0–14 / 14 | Ready. |
| T06 | 2 · 10 °C, 10 µL/L | 0–14 / 14 | Ready. |
| T07 | 2 · 5 °C, air | 4–15 / 25, with partial arcs | Blocked. The marks share space with blue squares and the axis. A partial circle at day zero and arcs on days 4, 11 and 15 are in the trace files. The end cannot be read well enough to fit a full curve. |
| T08 | 2 · 5 °C, 1 µL/L | 0–25 / 25 | Ready. The day-3 square is partial. Its wider trace bound is in the point table. |
| T09 | 2 · 5 °C, 10 µL/L | 0–25 / 25 | Two distinct triangles fall on plotted day 19, near 4.4 and 7.1 µL/L. Both are kept. Run day-19 bounds of 3.8 and 7.8 µL/L until their exact times or meaning are known. |
| T10 | 8A · 20 °C, 0.06 µL/L | 3–10 / 8 | Run day-zero bounds of 0 and 1.5 µL/L. Use only for the locked response check. |
| T11 | 8A · 10 °C, 0.06 µL/L | 3–14 / 14 | Run day-zero bounds of 0 and 1.5 µL/L. Use only for the locked response check. |
| T12 | 8A · 5 °C, 0.06 µL/L | 3–25 / 25 | Run day-zero bounds of 0 and 1.5 µL/L for a forcing-only replay. This barrel has no response series in the frozen audit. |

Barrel names use the treatment numbers in Table 1. The full name of T01 is `GWA18-T01`. The [coverage table](coverage.csv) links these names to the audit series IDs. Days in the table above show the range. The input keeps the actual plotted days within it. If T07 cannot be recovered, apply the same stated scope to every model before comparing them. A complete replay of all nine development barrels is still blocked. [Paper, Table 1 and Figs. 2 and 8A](https://doi.org/10.1016/j.postharvbio.2017.10.002)

## How the traces were checked

1. **Source check.** The PDF copy matches the original by hash. I took the native figure images from PDF pages 5 and 9, which are printed pages 16 and 20. I kept only panel A from Figure 8. For trace A, I set the axes from visible ticks and picked centers by hand on an enlarged pixel grid. For trace B, I fit the axes from pixel counts at several ticks and used the outline shapes to find marker centers. I reviewed those candidates on the plot. The shape search did not use trace A's centers. The two procedures were run in this review by one reviewer. I rechecked the late blue markers in Figure 8A and corrected the manual day assignments to days 11–14. I also ruled out axis ticks and connecting strokes as black circles in the 5 °C air panel. See the [Figure 2 overlay](overlay_figure_2.png) and [Figure 8A overlay](overlay_figure_8a.png).
2. **Number check.** Of 122 rows, 120 have two reads. The largest gap was 0.338 µL/L or 0.147 day on the time axis. The two single reads are the red and blue overlaps at day zero in Figure 8A. Both remain blank as center values. The black start in the same panel also has a bound since all three symbols meet the axis. The source time is the nearest plotted day when both axes agree within a quarter day. Both raw axis reads are kept. For a paired mark, I took the mean of the two centers. Bounds span both reads plus two native pixels, or four where another symbol hides part of the mark. For the start bounds I used the size of the mark near the axis, about six pixels in Figure 2 and eleven in Figure 8A. These are graph-reading bounds. They do not measure lab error or define a confidence interval.
3. **Scientific check.** I checked each barrel against Table 1 and the Step 1 inventory. The validation trace used Figure 8A and source day metadata. It did not read Figure 8B response values. I checked the gas-unit conversion, all 17 replay variants, exact values at knots, straight-line values between them, and refusal to extrapolate or load the blocked series. The verifier also checked the source hashes and the separation of development and locked series. Work stopped after input verification.

## Use the files

- [Trace A](trace_a.csv) and [trace B](trace_b.csv) keep the source, the pixel centers, the calibrated day and outlet value, and the marker notes.
- [Trace comparison](trace_comparison.csv) pairs the two reads by barrel, day and marker. [Reconciled points](reconciled_points.csv) keeps both day-19 triangles and the bounds for the overlaps.
- [Replay histories](histories.csv) keeps each barrel and scenario on its own time grid. [Chamber history plot](chamber_histories.png) shows those grids and the partial series. Solid lines join paired reads. Dashed lines show scenarios.
- [Verification results](verification.json) records the hashes, axis fits and checks. [Trace coordinates](trace_coordinates.json) records the manual inputs and accepted shape matches. The [source extraction script](source/extract_figures.py) can recover the native images from the pinned PDF with the bundled Python that has `pypdf`.

The replay uses straight lines between the outlet points. The solver needs mol/m³, so the tables also use the ideal gas law at each barrel's storage temperature and a reference pressure of 101,325 Pa. The loader raises before the first or after the last knot. The first or last recorded value never fills missing days outside the plot.

Use these histories for measured-input replay. The fruit changes the gas in the barrel, so measured future outlet values can give away part of the result in a forecast. For a forecast, keep the inlet and storage protocol separate. The calibration used 100 mL/min, 20 fruit, 85% relative humidity, and about 10 L free gas volume in a 13 L barrel. The validation used 30–40 mL/min, 20 fruit, 85% relative humidity, and a 0.06 µL/L inlet. Obtain the exact validation flow, free volume and initial gas before treating a forecast as a replication. [Paper, Methods and Eq. 14](https://doi.org/10.1016/j.postharvbio.2017.10.002)

From the project root, rebuild and check the tables with the existing Python environment:

~~~powershell
.\.venv\Scripts\python.exe '.\model\Hass Avocado ML\chamber_ethylene\build_chamber_inputs.py'
.\.venv\Scripts\python.exe '.\model\Hass Avocado ML\chamber_ethylene\verify_histories.py'
~~~

To use an input from Python, with this folder on the import path:

~~~python
from replay import load_history

chamber = load_history("GWA18-T02")
concentration_at_day_2 = chamber(2)

# This barrel needs an explicit start assumption.
chamber_low = load_history("GWA18-T10", scenario="assumption_low")
chamber_high = load_history("GWA18-T10", scenario="assumption_high")
~~~

