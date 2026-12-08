# Figure captions (CFP-paper format)

Redrawn from saved tables by `make_figures_cfp.py` (original: `../chamber_histories.png`). The overlay figures
(`overlay_figure_2.png`, `overlay_figure_8a.png`) and `source/*.png` are digitisation checks on paper scans and are
not restyled.

**Figure 1.** Measured Outlet Ethylene of the Hass Avocado Storage Barrels, Traced From Gwanpua, Qian and East (2018).

*Note.* Panels (a) to (c) are the calibration barrels of Figure 2 in the paper at 20, 10 and 5 °C, with inlet ethylene
below 0.05 µL/L (filled circles), 1 µL/L (open squares) and 10 µL/L (filled triangles). Panel (d) is the validation
experiment of Figure 8A (inlet 0.06 µL/L) at 20 °C (filled triangles), 10 °C (open squares) and 5 °C (filled
circles). Markers are the means of two independent graph reads of each plotted marker (`reconciled_points.csv`).
Lines are the replay histories (`histories.csv`), joined linearly between plotted days. Solid lines join paired reads;
dashed lines are scenarios with stated bounds: where the day-0 outlet overlaps other marks it is run at both bounds
(0 and 0.8 µL/L in the calibration panels, 0 and 1.5 µL/L in panel (d)), and in panel (c) the 10 µL/L barrel is run at
both day-19 bounds (3.8 and 7.8 µL/L), because two triangles share that plotted day. The two scenario lines coincide
everywhere else. Crosses in panel (c) are partial circles of the <0.05 µL/L barrel, which has no replay history. These
are graph reads, not laboratory outlet logs; their bounds are reading bounds, not confidence intervals.
