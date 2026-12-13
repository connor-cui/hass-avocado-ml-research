"""C111 pass 2: Shiriaev et al. 2023 (10.1021/acs.jafc.3c02031), Fig 1B, Control (water-spray) curve.

AI-written (Claude), 2026-12-13. Independent second pass under data/experimental/micro_tom/DIGITISATION_SPEC.md.
Method: manual pixel picking on 12x nearest-neighbour zoomed crops with a 10 px grid (no colour mask). Pass 1
files were not opened.

Picking procedure (all coordinates are integer pixel indices of the source JPEG, 810 x 866):
- Axis ticks: dark tick-mark pixels read at columns 448-450 (y ticks) and rows 354-357 (x ticks).
- Curve vertices: the Control curve is the orange line. For each sampling day, two points along the line centre
  were picked on each adjacent segment and extended to the error-bar column; the two segment estimates agree
  within 0.6 px. The vertex is the value at that column.
- Error bars: centre row of each orange whisker cap (rows weighted by how saturated the cap pixel is). The cap
  midpoint agrees with the picked vertex within 0.4 px at all four days, so bars are symmetric; the half span is
  recorded.

Run: C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I scripts/micro_tom/C111_pass2.py
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f")
FIG = ROOT / "data/experimental/micro_tom/source_figures/C111/jf3c02031_0002.jpg"
OUT_CSV = ROOT / "data/experimental/micro_tom/digitised/C111_pass2.csv"
OUT_PNG = ROOT / "data/experimental/micro_tom/digitised/C111_pass2_overlay.png"

# Axis calibration from labelled ticks (value, pixel). Linear axes: tick spacing is constant.
Y_TICKS = [(3.0, 12.0), (2.0, 132.5), (1.0, 253.5)]           # nL g-1 h-1 -> y pixel
X_TICKS = [(0.0, 471.5), (2.0, 562.5), (4.0, 653.5), (6.0, 744.5)]  # days -> x pixel

# Manual picks: nominal day, x pixel of the error-bar column, vertex y pixel, upper cap y, lower cap y.
PICKS = [
    (0, 471.5, 192.5, 114.8, 269.8),
    (2, 562.5, 123.0, 16.1, 229.1),
    (4, 653.5, 240.3, 178.5, 301.5),
    (7, 790.0, 316.3, 309.6, 323.3),
]
TOL_PX = 2.4  # picking plus line-width uncertainty (line is about 2 px wide)


def fit(ticks):
    v = np.array([t[0] for t in ticks])
    p = np.array([t[1] for t in ticks])
    b, a = np.polyfit(v, p, 1)  # pixel = a + b * value
    resid = p - (a + b * v)
    return a, b, resid


def main():
    ay, by, ry = fit(Y_TICKS)
    ax, bx, rx = fit(X_TICKS)
    print(f"y: pixel = {ay:.3f} + ({by:.3f}) * value; tick residuals px {np.round(ry, 3)}")
    print(f"x: pixel = {ax:.3f} + ({bx:.3f}) * day;   tick residuals px {np.round(rx, 3)}")
    to_val = lambda py: (py - ay) / by
    to_day = lambda px: (px - ax) / bx
    tol = TOL_PX / abs(by)

    rows = []
    for day, px, py, cap_hi, cap_lo in PICKS:
        val = to_val(py)
        half = (cap_lo - cap_hi) / 2 / abs(by)
        mid_gap = (cap_hi + cap_lo) / 2 - py
        rows.append(dict(
            series_id="C111", doi="10.1021/acs.jafc.3c02031", figure="Fig 1B",
            curve_label="Control (water spray; orange line, legend 'Control')",
            time_value=day, time_unit="d", time_origin="harvest (axis 'Time (days after harvest)')",
            time_days=float(day), value_original=round(val, 4), unit_original="nL g-1 h-1 (axis 'nl/g/h')",
            ethylene_uL_kg_h=round(val, 4),
            conversion="nL g-1 h-1 = uL kg-1 h-1 (x1); fresh-weight basis assumed from axis label 'g', Methods not consulted by pass 2",
            err_type="error bar, type not read by pass 2 (see review/caption)",
            err_value_original=round(half, 4), n_fruit="", storage_temp_C="",
            temp_stated="room temperature per spec (no numeric value)",
            x_px=px, y_px=py, tolerance_original=round(tol, 3),
            notes=(f"manual pick on 12x crop; line vertex (no marker drawn), from two segment extrapolations; "
                   f"x reads {to_day(px):.2f} d, snapped to nominal {day} d; err = half span of whisker caps "
                   f"(caps at y {cap_hi} / {cap_lo} px; cap midpoint minus vertex {mid_gap:+.2f} px)"
                   + ("; day 7 lies beyond the last labelled x tick (6), extrapolated on the same linear scale"
                      if day == 7 else "")),
        ))
        print(f"day {day}: value {val:.3f} nL/g/h, err half {half:.3f}, cap-mid gap {mid_gap:+.2f} px")
    df = pd.DataFrame(rows)
    df.to_csv(OUT_CSV, index=False, encoding="utf-8")

    img = cv2.imread(str(FIG))
    for v, p in Y_TICKS:
        cv2.line(img, (440, int(round(p))), (456, int(round(p))), (255, 0, 255), 1)
    for v, p in X_TICKS:
        cv2.line(img, (int(round(p)), 348), (int(round(p)), 362), (255, 0, 255), 1)
    for day, px, py, cap_hi, cap_lo in PICKS:
        c = (int(round(px)), int(round(py)))
        cv2.circle(img, c, 5, (255, 0, 0), 1)
        cv2.drawMarker(img, c, (0, 0, 0), cv2.MARKER_CROSS, 6, 1)
        for cy in (cap_hi, cap_lo):
            cv2.line(img, (int(px) - 6, int(round(cy))), (int(px) + 6, int(round(cy))), (255, 0, 0), 1)
    crop = img[0:400, 400:810]
    crop = cv2.resize(crop, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
    cv2.putText(crop, "C111 pass 2: blue circles = picked Control vertices, blue ticks = caps, magenta = axis ticks",
                (10, 790), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
    cv2.imwrite(str(OUT_PNG), crop)
    print("wrote", OUT_CSV.name, OUT_PNG.name)


if __name__ == "__main__":
    main()
