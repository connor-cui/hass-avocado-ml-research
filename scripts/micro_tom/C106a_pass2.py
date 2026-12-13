"""C106a pass 2: Mitalo et al. 2023 (10.3389/fpls.2023.1227349), Fig 1D left panel, '20 C Non-treated' curve.

AI-written (Claude), 2026-12-13. Independent second pass under data/experimental/micro_tom/DIGITISATION_SPEC.md.
Method: manual pixel picking on 12x nearest-neighbour zoomed crops with a 5 px grid, then confirmed by printing the
raw pixel rows around each marker (character maps of dark / saturated-blue pixels) and reading the marker extents
by eye. No colour-mask centroiding. Pass 1 files and the review were not opened.

Curve identity: filled blue circles, legend '20oC Non-treated' (the open blue circles are '20oC 1-MCP'; the right
panel is the 5 C then 20 C arm). Coordinates below are integer pixel indices of the source JPEG (1491 x 1934),
pixel centre = index.

Picking procedure:
- Axis frame: dark rows 1497-1498 (top) and 1833-1834 (bottom); dark columns 106-107 (left) and 497-498 (right).
- y ticks: dark tick pixels at columns 102-105, left of the y axis (labels 0, 2, ..., 10). Linear axis (constant
  spacing about 67.2 px per 2 units).
- x ticks: dark tick pixels at rows 1835-1841, below the x axis (labels 0, 7, ..., 35). Linear axis.
- Markers: centre = midpoint of the left/right and top/bottom extents of the filled disk (about 12-13 px across),
  read on the widest rows/columns not merged with the connecting line or error bar.
- Error bars: centre row of each black whisker cap (caps are 2 px thick). Cap midpoints agree with the marker
  centre within 0.5 px at days 7, 14 and 21, so the bars are symmetric; the half span is recorded.
- Day 0: the filled marker is fully hidden under the open (1-MCP) marker at the same position; the non-treated
  line starts from that marker. The open-marker centre is used and flagged.
- Day 35: no filled marker and no line segment beyond day 28, so no point exists there; nothing is recorded.

Run: C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I scripts/micro_tom/C106a_pass2.py
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f")
FIG = ROOT / "data/experimental/micro_tom/source_figures/C106a/fpls-14-1227349-g001.jpg"
OUT_CSV = ROOT / "data/experimental/micro_tom/digitised/C106a_pass2.csv"
OUT_PNG = ROOT / "data/experimental/micro_tom/digitised/C106a_pass2_overlay.png"

# (value, pixel) from labelled ticks
Y_TICKS = [(0.0, 1833.5), (2.0, 1766.5), (4.0, 1699.0), (6.0, 1632.0), (8.0, 1564.5), (10.0, 1497.5)]
X_TICKS = [(0.0, 139.5), (7.0, 205.2), (14.0, 269.1), (21.0, 335.5), (28.0, 400.5), (35.0, 466.0)]

# nominal day, marker x, marker y, upper cap y, lower cap y (None = no whisker visible), hidden flag
PICKS = [
    (0, 139.0, 1808.0, None, None, True),
    (7, 203.5, 1635.3, 1581.5, 1689.5, False),
    (14, 269.0, 1560.5, 1539.5, 1581.5, False),
    (21, 334.5, 1776.5, 1766.5, 1786.5, False),
    (28, 399.0, 1811.3, None, None, False),
]
TOL_PX = 1.5         # visible markers: picking (about 1 px) plus calibration residual
TOL_PX_HIDDEN = 3.0  # day 0: filled marker inferred under the open marker
MARKER_R_PX = 6.0    # a whisker shorter than this would be hidden inside the marker


def fit(ticks):
    v = np.array([t[0] for t in ticks])
    p = np.array([t[1] for t in ticks])
    b, a = np.polyfit(v, p, 1)  # pixel = a + b * value
    return a, b, p - (a + b * v)


def main():
    ay, by, ry = fit(Y_TICKS)
    ax, bx, rx = fit(X_TICKS)
    print(f"y: pixel = {ay:.3f} + ({by:.4f}) * value; tick residuals px {np.round(ry, 2)}")
    print(f"x: pixel = {ax:.3f} + ({bx:.4f}) * day;   tick residuals px {np.round(rx, 2)}")
    to_val = lambda py: (py - ay) / by
    to_day = lambda px: (px - ax) / bx

    rows = []
    for day, px, py, cap_hi, cap_lo, hidden in PICKS:
        val = to_val(py)
        tol = (TOL_PX_HIDDEN if hidden else TOL_PX) / abs(by)
        notes = [f"manual pick on 12x crop, checked on raw pixel rows; x reads {to_day(px):.2f} d, "
                 f"snapped to nominal {day} d"]
        if cap_hi is not None:
            half = (cap_lo - cap_hi) / 2 / abs(by)
            gap = (cap_hi + cap_lo) / 2 - py
            notes.append(f"err = half span of whisker caps (caps at y {cap_hi} / {cap_lo} px; "
                         f"cap midpoint minus marker centre {gap:+.2f} px)")
            err = round(half, 3)
        else:
            err = ""
            notes.append(f"no whisker visible outside the marker (bar, if any, < about "
                         f"{MARKER_R_PX / abs(by):.2f} nL g-1 h-1)")
        if hidden:
            notes.append("HIDDEN MARKER: filled (non-treated) circle fully covered by the open 1-MCP circle at "
                         "day 0; non-treated line starts there; value = open-marker centre (shared start)")
        if day == 28:
            notes.append("last non-treated point: no filled marker or line at day 35 (only the 1-MCP curve "
                         "continues)")
        rows.append(dict(
            series_id="C106a", doi="10.3389/fpls.2023.1227349", figure="Fig 1D (left panel)",
            curve_label="20 C Non-treated (filled blue circle, legend '20oC Non-treated')",
            time_value=day, time_unit="d", time_origin="start of storage at 20 C (axis 'Storage duration (d)')",
            time_days=float(day), value_original=round(val, 4),
            unit_original="nL g-1 h-1 (axis 'Ethylene production (nl-1g-1h-1)')",
            ethylene_uL_kg_h=round(val, 4),
            conversion="nL g-1 h-1 = uL kg-1 h-1 (x1); fresh weight assumed from axis label, Methods not "
                       "consulted by pass 2",
            err_type="error bar, type not read by pass 2 (see review/caption)",
            err_value_original=err, n_fruit="", storage_temp_C=20,
            temp_stated="yes (legend '20oC Non-treated')",
            x_px=px, y_px=py, tolerance_original=round(tol, 3), notes="; ".join(notes),
        ))
        print(f"day {day}: {val:.3f} nL/g/h, err {err}, tol {tol:.3f}{' HIDDEN' if hidden else ''}")
    pd.DataFrame(rows).to_csv(OUT_CSV, index=False, encoding="utf-8")

    img = cv2.imread(str(FIG))
    for _, p in Y_TICKS:
        cv2.line(img, (92, int(round(p))), (104, int(round(p))), (255, 0, 255), 1)
    for _, p in X_TICKS:
        cv2.line(img, (int(round(p)), 1842), (int(round(p)), 1852), (255, 0, 255), 1)
    for day, px, py, cap_hi, cap_lo, hidden in PICKS:
        c = (int(round(px)), int(round(py)))
        cv2.circle(img, c, 9, (0, 0, 255) if hidden else (0, 160, 0), 1)
        cv2.drawMarker(img, c, (0, 0, 255), cv2.MARKER_CROSS, 8, 1)
        for cy in (cap_hi, cap_lo):
            if cy is not None:
                cv2.line(img, (int(px) - 8, int(round(cy))), (int(px) + 8, int(round(cy))), (0, 160, 0), 1)
    crop = cv2.resize(img[1470:1900, 20:520], None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
    crop = cv2.copyMakeBorder(crop, 0, 44, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    cv2.putText(crop, "C106a pass 2: green circles = picked 20 C Non-treated markers, red circle = hidden (day 0),",
                (10, 878), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
    cv2.putText(crop, "green bars = whisker caps, magenta = axis ticks used for calibration",
                (10, 896), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
    cv2.imwrite(str(OUT_PNG), crop)
    print("wrote", OUT_CSV.name, OUT_PNG.name)


if __name__ == "__main__":
    main()
