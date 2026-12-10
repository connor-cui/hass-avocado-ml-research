# Development digitisation (A1, A3): rules for the two passes

AI-written (Claude), 2026-12-10, under the frozen protocol (sections 4a, 5, 6). Development data may be viewed;
digitised numbers are committed (facts read from figures); figure images and PDFs are never committed.

## Series

| Series ID | Paper | Figure | What |
|---|---|---|---|
| A1-F2-T1 ... A1-F2-T5 | Nakamura et al. 2010, Food Preserv. Sci. 36:67, doi:10.5891/jafps.36.67 | Fig. 2 | each individual-fruit ethylene trace (25 C), numbered in the order of their first point's value from the top at day 0 (ties: left to right of first deviation); trace identity must be followed along lines |
| A3-F2-15C, A3-F2-20C, A3-F2-25C | Suga et al. 2014, Food Preserv. Sci. 40:279, doi:10.5891/jafps.40.279 | Fig. 2 (ethylene production rate against storage days) | one series per temperature (marker symbols as in the legend) |

PDFs: `D:\Connor's_Drive\Codex_Editing_downloads\momotaro\dev_pdfs\` (A1_Nakamura2010.pdf, A3_Suga2014.pdf), or the
J-STAGE pages. All renders, crops and scratch files go to
`D:\Connor's_Drive\Codex_Editing_downloads\momotaro\dev_work\pass<A|B>\` (D: drive only). Do not install packages,
and do not decrypt or strip the PDFs' security (they forbid content extraction); view the rendered page (for example
in the built-in browser's PDF viewer, using zoom) instead.

## Each pass

1. Axis calibration: at least 2 labelled ticks per axis; linear or log y; record in the CSV header comment.
2. Every point (marker or line vertex): t (d) and value in the printed unit; record the printed unit and prefix
   (µ or n) exactly.
3. Convert to µL C2H4 kg-1 h-1 (protocol section 6: µg to µL by 28.05 g/mol and the ideal gas law at 25 C or the
   series' temperature, 101325 Pa; µL kg-1 h-1 stays). If the prefix cannot be read, write `prefix_unreadable`.
4. Output `cultivar_models/momotaro/data/development/pass<A|B>/<series>.csv`: series_id, point, t_d, value_printed,
   unit_printed, value_uL_kg_h, occluded, note. One file per series.

Comparison (main session, after both passes): tolerance as protocol section 5; points outside go to a third pass;
final = mean of the passes on log(y + 0.1), sd_dig = half the difference (floor 0.01).
