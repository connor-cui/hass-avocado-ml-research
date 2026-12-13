# Micro-Tom development digitisation spec (Phase 4; protocol v1.0, sections 2, 6 and 7)

AI-written (Claude), 2026-12-13. This spec is for **development** series only. Test and secondary series
(C017, C022, C132a, C132b, C153, C300, C301a, C301b) are digitised only by sealed subagents, into
`D:\Connor's_Drive\Codex_Editing\sealed\micro-tom\`. Nobody working under this spec opens those papers.

## Series to digitise (development)

| Series | DOI | Figure (inventory) | Notes |
|---|---|---|---|
| C020 | 10.1186/s12870-015-0495-4 | Fig 8 | Toulouse; mock (buffer) control; 26 C; points at 6, 48 and 96 h plus 8 d |
| C064a | 10.3389/fpls.2021.765897 | Fig 1C | USP; mock control; 22 C; block 1 |
| C064b | same paper | Fig 6B | USP; mock control; 22 C; block 2 |
| C106a | 10.3389/fpls.2023.1227349 | Fig 1D | Tsukuba; untreated WT 20 C control (not the 5-then-20 C arm) |
| C111 | 10.1021/acs.jafc.3c02031 | Fig 1B | Pisa; water-spray control; room temperature |
| C018a | 10.1371/journal.pgen.1005649 | MG-picked bench series panel | Toulouse; room temperature; NOT the on-vine stage series (C018b, excluded) |
| C117 | 10.1093/plphys/kiac464 | Fig 3E | Toulouse; mock control; room temperature; 33 DPA (early MG) |
| C138 | 10.1093/hr/uhad275 | Fig 2D | Sichuan; mock-injected; 32 DPA (immature green); 22 C. NOT Fig 4F (stage series) |
| C114 | 10.1093/plphys/kiad425 | Fig 6C | Valencia; harvested at breaker; chamber, temperature not stated |
| C035 | 10.3389/fpls.2018.01370 | ethylene panel A | USP; stage axis (descriptive only; digitise last) |

Digitise only the wild-type / control curve named above. If a figure plots treatments as well, record the control
curve only, and say in the notes which marker or colour it is.

## Rules

- **Downloads:** only the open-access figure images or the article PDF, from the publisher or PMC / Europe PMC.
  Save into `data/experimental/micro_tom/source_figures/<SERIES>/`. Record URL, file name and size in
  `reviews/<SERIES>.md`. No CAPTCHA bypass, no logins, no installs.
- **Python:** `C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I`. Add
  `import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")` for numpy, pandas,
  scipy, matplotlib and cv2. Scripts go in `scripts/micro_tom/<SERIES>_pass<N>.py`, never in `source_figures`.
  At most 2 worker processes.
- **Two independent passes.** Pass 1 and pass 2 are done by different agents.
  - The pass-2 agent never opens the pass-1 CSV, overlay or script.
  - Pass 1 locates markers with colour/shape masks. Pass 2 uses careful manual pixel picking on zoomed crops, or
    an independent mask method, stated which.
  - Each pass calibrates its axes from at least 2 labelled ticks per axis, checks linear vs log axes, and reports
    the pixel-to-data mapping.
- **Output per pass:** `digitised/<SERIES>_pass<N>.csv` (UTF-8) with columns `series_id, doi, figure,
  curve_label, time_value, time_unit, time_origin, time_days, value_original, unit_original, ethylene_uL_kg_h,
  conversion, err_type, err_value_original, n_fruit, storage_temp_C, temp_stated, x_px, y_px,
  tolerance_original, notes`; plus `digitised/<SERIES>_pass<N>_overlay.png` (points drawn on the figure). Look
  at the overlay and fix misses.
- **Units to uL kg-1 h-1:**
  - nL g-1 h-1 = uL kg-1 h-1;
  - mol-based rates use 24.47 L/mol (25 C, 1 atm; protocol section 7) and state the factor;
  - per gram dry weight stays on its own basis. Write the converted value in `ethylene_uL_kg_h` only for
    fresh-weight rates; otherwise leave it blank and explain in notes;
  - concentrations (ppm, uL/L) are not rates: flag them, never convert.
- **Time:** days after harvest (or after treatment, if harvest-day treatment) in `time_days`; hours / 24.
- **Never invent points.** Flag hidden or overlapping markers. Read error bars (whisker minus centre) where present.
- **Review file `reviews/<SERIES>.md`:** figure, panel and curve identity, what Methods and caption say
  (temperature, stage, control type, enclosure: incubation jar vs sealed throughout, n, error type), units,
  downloads, and the calibration. Design facts only; no interpretation of results.
- Do not commit; the main session commits.
