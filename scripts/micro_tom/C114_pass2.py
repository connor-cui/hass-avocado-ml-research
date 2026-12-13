"""C114 pass 2: Plant Physiol 2023 (10.1093/plphys/kiad425), Fig 6C, wild-type (WT) bars at B and B+3.

AI-written (Claude), 2026-12-13. Independent second pass under data/experimental/micro_tom/DIGITISATION_SPEC.md.
Method: manual pixel picking on 3x-12x nearest-neighbour zoomed crops with a pixel grid, checked against printed
grey values of the same pixels (no colour mask). Pass 1 files and the review file were not opened.

Picking procedure (integer pixel indices of the source JPEG, 760 x 732; panel C is the middle-left panel):
- Curve identity: WT is the dark grey bar (first bar of each group), matching the first legend swatch 'WT'.
- Y axis (linear, labelled 0-30 every 10): tick centres read at columns 74-78 as darkness-weighted rows of the
  1 px tick marks. X axis is categorical (B, B+3); bar centre columns are recorded only.
- Bar top: the bars are flat-filled (no outline). Top = row where white-to-fill coverage is 50 %, from the
  partial row above the first full fill row.
- Error bars: darkness-weighted centre row of each cap (upper cap against white, lower cap against the grey fill).
  The cap midpoint agrees with the bar top within 0.1 px at both bars; the half span is recorded.
- Black dots on the bars are individual fruit values; they were not digitised.

Run: C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I scripts/micro_tom/C114_pass2.py
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f")
FIG = ROOT / "data/experimental/micro_tom/source_figures/C114/kiad425f6.jpg"
OUT_CSV = ROOT / "data/experimental/micro_tom/digitised/C114_pass2.csv"
OUT_PNG = ROOT / "data/experimental/micro_tom/digitised/C114_pass2_overlay.png"

# (value nL g-1 h-1, tick centre row)
Y_TICKS = [(30.0, 275.0), (20.0, 337.0), (10.0, 399.03), (0.0, 460.93)]

# stage label, days after breaker, bar centre column, bar-top row, upper cap row, lower cap row
PICKS = [
    ("B", 0, 101.0, 448.42, 439.19, 457.80),
    ("B+3", 3, 225.5, 375.02, 344.17, 405.71),
]
TOL_PX = 1.0  # 6.2 px per unit; picks and cap midpoints agree within 0.1 px


def fit(ticks):
    v = np.array([t[0] for t in ticks])
    p = np.array([t[1] for t in ticks])
    b, a = np.polyfit(v, p, 1)  # pixel = a + b * value
    return a, b, p - (a + b * v)


def main():
    ay, by, ry = fit(Y_TICKS)
    print(f"y: pixel = {ay:.3f} + ({by:.4f}) * value; tick residuals px {np.round(ry, 3)}")
    to_val = lambda py: (py - ay) / by
    tol = TOL_PX / abs(by)

    rows = []
    for stage, day, px, py, cap_hi, cap_lo in PICKS:
        val = to_val(py)
        half = (cap_lo - cap_hi) / 2 / abs(by)
        mid_gap = (cap_hi + cap_lo) / 2 - py
        rows.append(dict(
            series_id="C114", doi="10.1093/plphys/kiad425", figure="Fig 6C",
            curve_label="WT (dark grey bar, first of each group, legend 'WT')",
            time_value=stage, time_unit="stage", time_origin="harvest at breaker (B); B+3 = 3 d after breaker",
            time_days=float(day), value_original=round(val, 4),
            unit_original="nL g-1 h-1 (axis 'nl ethylene g-1 h-1')",
            ethylene_uL_kg_h=round(val, 4),
            conversion="nL g-1 h-1 = uL kg-1 h-1 (x1); fresh-weight basis assumed from axis label 'g', Methods not read by pass 2",
            err_type="error bar, type not read by pass 2 (see review/caption)",
            err_value_original=round(half, 4), n_fruit="", storage_temp_C="",
            temp_stated="not stated (chamber) per spec table; pass 2 did not read Methods",
            x_px=px, y_px=py, tolerance_original=round(tol, 3),
            notes=(f"manual pick on zoomed crop; bar top = 50 % coverage edge of flat grey fill; categorical x "
                   f"'{stage}' mapped to {day} d after harvest at breaker; err = half span of caps (rows {cap_hi} / "
                   f"{cap_lo}; cap midpoint minus bar top {mid_gap:+.2f} px); individual-fruit dots overlaid on the "
                   f"bar were not digitised"),
        ))
        print(f"{stage}: value {val:.3f} nL/g/h, err half {half:.3f}, cap-mid gap {mid_gap:+.2f} px")
    pd.DataFrame(rows).to_csv(OUT_CSV, index=False, encoding="utf-8")

    img = cv2.imread(str(FIG))
    crop_x0, crop_y0 = 0, 268
    crop = img[268:480, 0:340].copy()
    z = 3
    crop = cv2.resize(crop, None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST)
    P = lambda x, y: (int(round((x - crop_x0 + 0.5) * z)), int(round((y - crop_y0 + 0.5) * z)))
    for v, p in Y_TICKS:
        cv2.line(crop, P(62, p), P(72, p), (255, 0, 255), 2)
    for stage, day, px, py, cap_hi, cap_lo in PICKS:
        cv2.line(crop, P(px - 13, py), P(px + 13, py), (0, 0, 255), 1)
        cv2.circle(crop, P(px, py), 6, (0, 0, 255), 1)
        for cy in (cap_hi, cap_lo):
            cv2.line(crop, P(px - 8, cy), P(px + 8, cy), (0, 200, 0), 1)
    crop = cv2.copyMakeBorder(crop, 0, 24, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    cv2.putText(crop, "C114 pass 2: red = WT bar tops, green = caps, magenta = y ticks",
                (8, crop.shape[0] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
    cv2.imwrite(str(OUT_PNG), crop)
    print("wrote", OUT_CSV.name, OUT_PNG.name)


if __name__ == "__main__":
    main()
