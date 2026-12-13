"""C138 pass 2: Hortic Res 2024 (10.1093/hr/uhad275), Fig 2D, MOCK (mock-injected control) bars.

AI-written (Claude), 2026-12-13. Independent second pass under data/experimental/micro_tom/DIGITISATION_SPEC.md.
Method: manual pixel picking on 4x-16x nearest-neighbour zoomed crops with a pixel grid, checked against printed
RGB values of the same pixels (no colour mask). Pass 1 files and the review file were not opened.

Picking procedure (integer pixel indices of the source JPEG, 666 x 337; panel D is the lower-left panel):
- Curve identity: MOCK is the first (darkest blue-violet) bar of each group, matching the first legend swatch.
- Y axis (linear, labelled 0-10 every 2): tick centres read at columns 56-58 as darkness-weighted rows of the
  1-2 px tick marks. X axis is categorical (7, 10, 14 DPI); bar centre columns are recorded only.
- Bar top: the bars have a thin darker outline. Top = midpoint of the outer edge (50 % white-to-bar coverage row)
  and the darkest outline row, read on the interior columns away from the error-bar stem.
- Error bars: darkness-weighted centre row of each cap on the columns beside the stem. The cap midpoint is an
  independent estimate of the bar top; it agrees within 0.2 px at all three bars, so bars are symmetric and the
  half span is recorded.

Run: C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I scripts/micro_tom/C138_pass2.py
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f")
FIG = ROOT / "data/experimental/micro_tom/source_figures/C138/uhad275f2.jpg"
OUT_CSV = ROOT / "data/experimental/micro_tom/digitised/C138_pass2.csv"
OUT_PNG = ROOT / "data/experimental/micro_tom/digitised/C138_pass2_overlay.png"

# (value nL g-1 h-1, tick centre row)
Y_TICKS = [(10.0, 228.0), (8.0, 247.16), (6.0, 266.33), (4.0, 285.42), (2.0, 304.6), (0.0, 323.77)]

# DPI, bar centre column, bar-top row, upper cap row, lower cap row
PICKS = [
    (7, 64.5, 292.35, 288.40, 295.95),
    (10, 106.5, 256.60, 252.30, 260.60),
    (14, 148.5, 296.75, 294.10, 299.20),
]
TOL_PX = 1.0  # coarse JPEG (about 9.6 px per unit); picks and cap midpoints agree within 0.2 px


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
    for dpi, px, py, cap_hi, cap_lo in PICKS:
        val = to_val(py)
        half = (cap_lo - cap_hi) / 2 / abs(by)
        mid_gap = (cap_hi + cap_lo) / 2 - py
        rows.append(dict(
            series_id="C138", doi="10.1093/hr/uhad275", figure="Fig 2D",
            curve_label="MOCK (mock-injected; first, dark blue-violet bar of each group, legend 'MOCK')",
            time_value=dpi, time_unit="d", time_origin="injection (axis 'DPI', days post injection; injected at 32 DPA per spec)",
            time_days=float(dpi), value_original=round(val, 4),
            unit_original="nL g-1 h-1 (axis 'Ethylene production(nl/g/h)')",
            ethylene_uL_kg_h=round(val, 4),
            conversion="nL g-1 h-1 = uL kg-1 h-1 (x1); fresh-weight basis assumed from axis label 'g', Methods not read by pass 2",
            err_type="error bar, type not read by pass 2 (see review/caption)",
            err_value_original=round(half, 4), n_fruit="", storage_temp_C=22,
            temp_stated="22 C per spec table (pass 2 did not read Methods)",
            x_px=px, y_px=py, tolerance_original=round(tol, 3),
            notes=(f"manual pick on zoomed crop; bar top = midpoint of outer edge and darkest outline row; "
                   f"categorical x, snapped to {dpi} DPI; err = half span of caps (rows {cap_hi} / {cap_lo}; "
                   f"cap midpoint minus bar top {mid_gap:+.2f} px); low-resolution JPEG (666 x 337); "
                   f"whether fruit stayed on the plant after injection not checked by pass 2"),
        ))
        print(f"{dpi} DPI: value {val:.3f} nL/g/h, err half {half:.3f}, cap-mid gap {mid_gap:+.2f} px")
    pd.DataFrame(rows).to_csv(OUT_CSV, index=False, encoding="utf-8")

    img = cv2.imread(str(FIG))
    crop_x0, crop_y0 = 0, 210
    crop = img[210:340, 0:240].copy()
    z = 4
    crop = cv2.resize(crop, None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST)
    P = lambda x, y: (int(round((x - crop_x0 + 0.5) * z)), int(round((y - crop_y0 + 0.5) * z)))
    for v, p in Y_TICKS:
        cv2.line(crop, P(44, p), P(55, p), (255, 0, 255), 2)
    for dpi, px, py, cap_hi, cap_lo in PICKS:
        cv2.line(crop, P(px - 4, py), P(px + 4, py), (0, 0, 255), 1)
        cv2.circle(crop, P(px, py), 6, (0, 0, 255), 1)
        for cy in (cap_hi, cap_lo):
            cv2.line(crop, P(px - 3, cy), P(px + 3, cy), (0, 160, 0), 1)
    crop = cv2.copyMakeBorder(crop, 0, 24, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    cv2.putText(crop, "C138 pass 2: red = MOCK bar tops, green = caps, magenta = y ticks",
                (8, crop.shape[0] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
    cv2.imwrite(str(OUT_PNG), crop)
    print("wrote", OUT_CSV.name, OUT_PNG.name)


if __name__ == "__main__":
    main()
