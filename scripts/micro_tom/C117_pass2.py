"""C117 pass 2: Plant Physiol 2023 (10.1093/plphys/kiac464), Fig 3E, Mock curve.

AI-written (Claude), 2026-12-13. Independent second pass under data/experimental/micro_tom/DIGITISATION_SPEC.md.
Pass 1 files (CSV, overlay, script, review) were not opened.

Method: manual pixel picking. The source is the PMC JPEG (700 x 373 px; panel E is about 210 x 110 px), so each
Mock marker (black filled circle, about 4-5 px across) was located on a 4x zoomed, gridded crop and its centre
read from character dumps of the pixel grid (rows/columns of the dark core). Error-bar whiskers are light grey;
their ends (caps) were read from column scans at each marker column. No colour mask was used to find markers.
Tick centroids (calibration only) are intensity-weighted in small windows.

Axes: y linear, 0 to 1000 pmol g-1 h-1 (ticks every 200, all labelled). x is a category axis with 12 labels,
35 DPA to 46 DPA, one per category with none skipped; tick marks are category boundaries (boundary 0 = y axis line),
markers sit at category centres. time_days = DPA - 33 (harvest / first mock injection at 33 DPA, per spec and
panel A, which shows the first treatment at 33 DPA and a second at 34 DPA).

Units: pmol g-1 h-1 x 24.47 L/mol (25 C, 1 atm) = 24.47e-12 L g-1 h-1 = 0.02447 uL kg-1 h-1 per pmol g-1 h-1.

Run: C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I scripts/micro_tom/C117_pass2.py
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f")
FIG = ROOT / "data/experimental/micro_tom/source_figures/C117/kiac464f3_pmc.jpg"
OUT_CSV = ROOT / "data/experimental/micro_tom/digitised/C117_pass2.csv"
OUT_PNG = ROOT / "data/experimental/micro_tom/digitised/C117_pass2_overlay.png"

FACTOR = 24.47e-3  # uL kg-1 h-1 per pmol g-1 h-1 (24.47 L/mol)

# y tick marks: value and approximate row; centroid over columns 30-31 (axis line at x = 31.6). The 0 tick is the
# x axis line itself (row centroid over columns 100-117).
Y_TICKS = [(1000, 247), (800, 267), (600, 287), (400, 307), (200, 327)]
Y_AXIS_COL = 31.58
X_BOUNDS_APPROX = [49, 67, 84, 102, 120, 137, 155, 173, 190, 208, 226, 243]  # tick marks below axis, rows 349-350
DPA = list(range(35, 47))

# Manual picks: DPA, centre x px, centre y px, upper whisker end row, lower whisker end row, tolerance px, note.
PICKS = [
    (35, 40.5, 345.8, None, None, 1.5,
     "marker sits on the x axis; Auxin marker at 35 DPA not visible, presumably hidden under this one; no bar visible"),
    (36, 58.3, 343.6, None, None, 1.5,
     "Auxin (orange) marker overlaps just below; no Mock bar visible above the marker"),
    (37, 75.8, 338.4, None, None, 1.0,
     "error bar indistinguishable from the 'RNA-seq Sampling 72h' arrow drawn on this column"),
    (38, 93.5, 325.5, 309.0, None, 1.0,
     "upper whisker end 309; lower whisker merges with the Auxin upper whisker, err from upper half only"),
    (39, 111.3, 314.6, 300.0, 329.0, 1.0, "both whisker ends visible"),
    (40, 128.5, 301.8, 289.0, 314.0, 1.0, "both whisker ends visible"),
    (41, 146.5, 266.8, 251.0, 283.0, 1.0, "both whisker ends visible; significance bracket leg overlaps upper whisker"),
    (42, 163.8, 280.5, 266.0, 294.0, 1.0, "both whisker ends visible; '**' text above"),
    (43, 181.6, 299.4, None, None, 1.5,
     "Auxin marker just above, partly hidden by Mock marker; whiskers obscured by significance bracket leg"),
    (44, 199.5, 308.3, None, None, 1.5, "Auxin marker just above overlaps; Mock and Auxin whiskers not separable"),
    (45, 216.8, 314.3, None, None, 1.5, "Auxin marker just above overlaps; Mock and Auxin whiskers not separable"),
    (46, 234.5, 317.5, None, None, 1.5, "Auxin marker above; Mock and Auxin whiskers not separable"),
]


def centroid(profile, start):
    d = np.clip(255.0 - profile, 0, None)
    d[d < 25] = 0
    return float((d * np.arange(start, start + len(d))).sum() / d.sum())


def main():
    img = cv2.imread(str(FIG))
    gray = img.mean(axis=2)

    y_ticks = [(v, centroid(gray[r - 2:r + 4, 30:32].mean(axis=1), r - 2)) for v, r in Y_TICKS]
    y_ticks.append((0, centroid(gray[345:352, 100:118].mean(axis=1), 345)))
    vy = np.array([t[0] for t in y_ticks], float)
    py = np.array([t[1] for t in y_ticks])
    by, ay = np.polyfit(vy, py, 1)
    ry = py - (ay + by * vy)

    bounds = [Y_AXIS_COL] + [centroid(gray[349:351, c - 3:c + 4].mean(axis=0), c - 3) for c in X_BOUNDS_APPROX]
    kk = np.arange(len(bounds))
    bx, ax = np.polyfit(kk, np.array(bounds), 1)
    rx = np.array(bounds) - (ax + bx * kk)
    print(f"y: pixel = {ay:.3f} + ({by:.5f}) * value [pmol g-1 h-1]; tick residuals px {np.round(ry, 2)}")
    print(f"x: boundary pixel = {ax:.3f} + {bx:.4f} * k; category centre = boundary(k - 0.5); "
          f"tick residuals px {np.round(rx, 2)}")
    to_val = lambda p: (p - ay) / by

    rows = []
    for dpa, px, ppy, top, bot, tol_px, note in PICKS:
        pos = (px - ax) / bx + 0.5
        assert DPA[int(round(pos)) - 1] == dpa, (dpa, pos)
        val = to_val(ppy)
        if top is not None and bot is not None:
            err = (bot - top) / 2 / abs(by)
            extra = f"; whisker midpoint minus centre {(top + bot) / 2 - ppy:+.2f} px"
        elif top is not None:
            err = (ppy - top) / abs(by)
            extra = "; err = upper whisker length only"
        else:
            err = None
            extra = "; error bar not read"
        rows.append(dict(
            series_id="C117", doi="10.1093/plphys/kiac464", figure="Fig 3E",
            curve_label="Mock (black filled circles, black line; legend 'Mock')",
            time_value=dpa, time_unit="DPA",
            time_origin="33 DPA = harvest / first mock injection (time_days = DPA - 33)",
            time_days=float(dpa - 33), value_original=round(val, 2),
            unit_original="pmol g-1 h-1 (axis 'Ethylene production (pmol/g/h)')",
            ethylene_uL_kg_h=round(val * FACTOR, 4),
            conversion="pmol g-1 h-1 x 24.47 L/mol = x0.02447 uL kg-1 h-1; fresh weight assumed from axis 'g' "
                       "(Methods not read by pass 2)",
            err_type="error bar, type not read by pass 2" if err is not None else "",
            err_value_original="" if err is None else round(err, 2),
            n_fruit="", storage_temp_C="", temp_stated="room temperature per spec (no numeric value)",
            x_px=px, y_px=ppy, tolerance_original=round(tol_px / abs(by), 2),
            notes=f"manual pick (zoomed crop + pixel dump); category position {pos:.2f} -> {dpa} DPA; {note}{extra}",
        ))
        print(f"{dpa} DPA: pos {pos:5.2f} value {val:6.1f} pmol/g/h = {val * FACTOR:.3f} uL/kg/h  "
              f"err {'' if err is None else round(err, 1)}{extra}")
    pd.DataFrame(rows).to_csv(OUT_CSV, index=False, encoding="utf-8")

    s = 5
    crop = cv2.resize(img[235:372, 0:245], None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    to_c = lambda x, y: (int(round((x + 0.5) * s)), int(round((y - 235 + 0.5) * s)))
    for v, p in y_ticks:
        cv2.line(crop, to_c(26, p), to_c(31, p), (255, 0, 255), 1)
    for b in bounds:
        cv2.line(crop, to_c(b, 350), to_c(b, 353), (255, 0, 255), 1)
    for dpa, px, ppy, top, bot, *_ in PICKS:
        cv2.circle(crop, to_c(px, ppy), 13, (255, 140, 0), 2)
        cv2.drawMarker(crop, to_c(px, ppy), (0, 200, 255), cv2.MARKER_CROSS, 8, 1)
        for cy in (top, bot):
            if cy is not None:
                a, b = to_c(px - 2, cy), to_c(px + 2, cy)
                cv2.line(crop, a, b, (255, 140, 0), 2)
    cv2.putText(crop, "C117 pass 2: blue circles = picked Mock centres, blue bars = whisker ends, magenta = ticks",
                (10, crop.shape[0] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
    cv2.imwrite(str(OUT_PNG), crop)
    print("wrote", OUT_CSV.name, OUT_PNG.name)


if __name__ == "__main__":
    main()
