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

## Addendum 2026-12-10 (after passes A and B, before pass 3; AI-written)

- **A1 trace numbering.** The two passes numbered the five traces differently (the day-0 ordering rule is
  ambiguous when traces overlap near zero). Identity was fixed by agreement of whole traces, not by results: each
  pass-A trace has one pass-B partner with median |log difference| <= 0.009 (all other pairs >= 0.2): A:T2 = B:T5,
  A:T4 = B:T2, A:T5 = B:T4, T1 and T3 the same. Pass A's numbering is kept.
- **Why A1 has many disputes.** A1 is drawn as lines without markers. Pass A placed points only at visible kinks,
  while pass B read every measurement day, so many disputes are "vertex on one pass only", not value disagreements.
- **Pass 3 resolution rule** (set before pass 3 reports):
  - *Unmatched point, pass 3 finds a vertex:* final = log(y + 0.1) mean of pass 3 and the pass that had the point;
    sd_dig = half their difference (floor 0.01); flag `pass3_added`.
  - *Unmatched point, pass 3 finds no vertex:* the point is dropped.
  - *Matched point outside tolerance:* final = log mean of pass 3 and whichever original pass is closer to pass 3;
    sd_dig = half the range of all three readings (floor 0.01); flag `pass3_resolved`.
  - *Still disagreeing:* a point where pass 3 and the closer pass still differ by more than the tolerance is kept,
    flagged `pass3_outside_tolerance`.
