# Sealed digitisation of the Momotaro external series (rules for subagents)

AI-written (Claude), 2026-12-10, under the frozen protocol (`momotaro_protocol_FROZEN_20261210.md`, sections 4a, 5,
6 and 10; brief Phase 4). The main session never reads the sealed folder; it receives only file paths, row counts,
SHA-256 values and agreement statistics.

## Folders

- Sealed folder (git-ignored, outside the worktree): `D:\Connor's_Drive\Codex_Editing\sealed\momotaro\`
  - `pdf\`: papers fetched straight here (never anywhere else, never into the repository)
  - `passA\`, `passB\`: the two independent digitisation passes (each pass works without opening the other's folder)
  - `pass4\`: re-digitisation of disputed points (only if needed)
  - `final\`: the comparator's output
- Nothing from these folders is copied, printed or summarised outside them except the allowed report below.

## Series (frozen test list)

| Series ID | Paper | Figure | What to digitise |
|---|---|---|---|
| GIF06-F2-CTRL | Nguyen QT, Nakano K, Maezawa S et al. 2006, J-STAGE (hot-air treatment of tomato cv. Momotaro; Gifu Univ.) | Fig. 2 | the untreated control (20 C) ethylene production rate against storage time; every visible control marker |
| MIE01-F5B-NA25 | Win Win Myint, Motonaga Y et al. 2001, "Respiratory characteristics of stored tomato (Part 1)", J-STAGE (Mie Univ.) | Fig. 5(b) | the normal-atmosphere 25 C C2H4 evolution rate against storage time; every marker |

Find the papers through J-STAGE (search by title or authors); both PDFs are free. Download with curl straight into
`sealed\momotaro\pdf\`. Render the figure page to PNG inside the sealed folder (for example
`C:/msys64/ucrt64/bin/pdftoppm -r 600 -png -f <page> -l <page> <pdf> <out>`). Do not install packages.

## Procedure for each pass (A and B independently)

1. Axis calibration: record the pixel coordinates of at least 2 labelled ticks on each axis and the tick values;
   state whether the y-axis is linear or logarithmic. Save as `calibration_<series>.json`.
2. For every marker of the series: marker centre in pixels, then time (d) and value in the printed unit. Mark any
   marker partly hidden by another series' marker as `occluded = yes` and give your best centre.
3. Units: record the printed unit exactly. Convert to µL C2H4 kg-1 h-1 fresh weight by the frozen protocol section 6:
   µg to µL by molar mass 28.05 g/mol and the ideal gas law at the storage temperature and 101325 Pa; nL g-1 h-1 =
   µL kg-1 h-1; mL kg-1 h-1 x 1000. If the prefix of a unit cannot be read, write `prefix_unreadable` and do not
   convert. If a conversion needs a fruit mass that is not stated, use 200 g (protocol section 8).
4. Time origin: day 0 = the start of storage as stated in the methods; hours are converted to days.
5. Output `passX\<series>.csv` with columns: series_id, point, t_d, value_printed, unit_printed, value_uL_kg_h,
   occluded, px_x, px_y, note. One row per marker, in time order.

## Comparator (a third subagent, after both passes)

- Match points by time (nearest within 0.25 d); unmatched points are listed.
- Tolerance (protocol section 5): per point, |log(yA + 0.1) - log(yB + 0.1)| <= max(0.05 x the series' log(y + 0.1)
  range, 0.05).
- Points outside tolerance go to a fourth subagent (pass 4) that re-digitises only those points; the comparator then
  re-applies the rule. A point still outside is kept, flagged, with sd_dig = half the pass difference. A series with
  more than half its points outside after pass 4 meets X7.
- Final value per point = mean of the two passes on the log(y + 0.1) scale; sd_dig = half the absolute difference
  between the passes on that scale (floor 0.01).
- Output `final\<series>.csv` (series_id, t_d, y_uL_kg_h, sd_dig_log, flag) and `final\agreement.json`.

## Allowed report to the main session (and nothing else)

File paths, row counts, SHA-256 of each output file, and agreement statistics: number of points, number matched,
number outside tolerance before and after pass 4, median and maximum |difference| as a percentage of the series' log
range, unit conversion applied (name only, e.g. "µg to µL at 20 C"), and whether X7 is met. Never values, axis
ranges, curve shapes, peak days, trends or comparisons.
