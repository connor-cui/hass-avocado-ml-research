"""C018a pass 2: PLoS Genet 2015 (10.1371/journal.pgen.1005649), Fig 7B, WT curve (MG-picked fruit, bench).

AI-written (Claude), 2026-12-13. Independent second pass under data/experimental/micro_tom/DIGITISATION_SPEC.md.
Pass 1 files (CSV, overlay, script, review) were not opened.

Method: manual pixel picking. Each WT marker (black diamond on the black line) was located on 7x nearest-neighbour
zoomed crops with a 5 px grid, then its centre was read from character dumps of the pixel grid: the diamond's
top and bottom apex rows (first/last row with >= 3 dark pixels in the apex column), its left/right vertex columns,
and, where visible, the midpoint of the two error-bar caps (Excel bars are symmetric, so the cap midpoint is an
independent check of the centre row; agreement is within 0.5 px everywhere it can be checked).
No colour mask was used to find markers. Tick centroids (calibration only) are intensity-weighted in small
windows around each tick mark.

Axes: y linear, -1 to 6 nL g-1 h-1 (8 labelled ticks). x is a category axis: 18 equally spaced categories
labelled 1..11, 13..19 (label 12 is absent, so position 12 carries label 13). Tick marks sit on category
boundaries (boundary 0 = y axis line); markers sit at category centres.

Run: C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I scripts/micro_tom/C018a_pass2.py
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f")
FIG = ROOT / "data/experimental/micro_tom/source_figures/C018a/journal.pgen.1005649.g007_large.png"
OUT_CSV = ROOT / "data/experimental/micro_tom/digitised/C018a_pass2.csv"
OUT_PNG = ROOT / "data/experimental/micro_tom/digitised/C018a_pass2_overlay.png"

# y tick marks: labelled value and approximate row; centroid taken over columns 1184-1191 (left of axis x=1193.4).
Y_TICKS = [(6, 265), (5, 345), (4, 426), (3, 506), (2, 586), (1, 667), (0, 747), (-1, 827)]
# x tick marks (category boundaries 1..18) read on rows 756-757 below the axis; boundary 0 is the y axis line.
X_AXIS_COL = 1193.43
X_LABELS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19]

# Manual picks: axis label, centre x px, centre y px, upper cap row, lower cap row (None = bar hidden behind the
# marker), picking tolerance in px, note.
PICKS = [
    (1, 1222.0, 692.0, None, None, 1.0, "apices 682/702 rows; error bar hidden behind marker"),
    (2, 1279.5, 671.5, 659.0, 684.0, 1.0, "caps just outside apices; cap midpoint 671.5"),
    (3, 1336.5, 636.0, 627.5, 644.5, 1.5, "top apex merged with rising line; caps partly inside marker"),
    (4, 1393.75, 490.5, 478.3, 502.5, 1.5, "top and bottom apices merged with line; vertex row 490.5"),
    (5, 1451.0, 309.8, 292.8, 326.3, 1.5, "bottom apex merged with lines; left vertex row 309.5"),
    (6, 1508.0, 333.0, 310.6, 355.2, 1.5, "left side merged with line; top apex 323, right vertex row 333"),
    (7, 1565.5, 402.0, 378.3, 425.3, 1.0, "vertices rows 401-403"),
    (8, 1622.5, 573.2, 538.3, 607.7, 1.5, "top apex merged with line; left vertex 573.5, bottom apex 583"),
    (9, 1680.0, 601.5, 588.3, 615.0, 1.0, "apices 592/611"),
    (10, 1737.0, 614.0, None, None, 1.0, "apices 604/624; error bar hidden behind marker"),
    (11, 1794.5, 644.5, None, None, 1.0, "apices 634/655; error bar hidden behind marker"),
    (13, 1851.5, 660.5, 651.7, 669.0, 1.0, "apices 650/671; caps mostly inside marker, ends visible"),
    (14, 1908.0, 698.0, 685.3, 711.3, 1.0, "apices 688/708"),
    (15, 1965.0, 717.0, None, None, 1.0, "apices 707/727; error bar hidden behind marker"),
    (16, 2023.5, 714.5, 706.0, 722.8, 1.0, "apices 704/725; caps inside marker, ends visible"),
    (17, 2080.5, 721.0, None, None, 1.0, "apices 711/731; error bar hidden behind marker"),
    (18, 2137.0, 720.0, None, None, 1.0, "apices 710/730; AB1 red square touches above (row 708), WT not hidden"),
    (19, 2195.5, 719.5, None, None, 1.0, "apices 710/729; AB1 red square just above, WT not hidden"),
]


def centroid(profile, start):
    d = np.clip(255.0 - profile, 0, None)
    d[d < 30] = 0
    return float((d * np.arange(start, start + len(d))).sum() / d.sum())


def main():
    img = cv2.imread(str(FIG))
    gray = img.mean(axis=2)

    y_ticks = [(v, centroid(gray[r - 3:r + 4, 1184:1192].mean(axis=1), r - 3)) for v, r in Y_TICKS]
    vy = np.array([t[0] for t in y_ticks], float)
    py = np.array([t[1] for t in y_ticks])
    by, ay = np.polyfit(vy, py, 1)
    ry = py - (ay + by * vy)

    bounds = [X_AXIS_COL]
    for k in range(1, 19):
        c0 = int(X_AXIS_COL + k * 57.2) - 4
        bounds.append(centroid(gray[756:758, c0:c0 + 9].mean(axis=0), c0))
    kk = np.arange(19)
    bx, ax = np.polyfit(kk, np.array(bounds), 1)
    rx = np.array(bounds) - (ax + bx * kk)

    print(f"y: pixel = {ay:.3f} + ({by:.4f}) * value  [nL g-1 h-1]; tick residuals px {np.round(ry, 2)}")
    print(f"x: boundary pixel = {ax:.3f} + {bx:.4f} * k; category centre = boundary(k - 0.5); "
          f"tick residuals px {np.round(rx, 2)}")
    to_val = lambda p: (p - ay) / by

    rows = []
    for label, px, ppy, cap_hi, cap_lo, tol_px, note in PICKS:
        pos = (px - ax) / bx + 0.5  # category position (1-based)
        k = int(round(pos))
        assert X_LABELS[k - 1] == label, (label, pos)
        val = to_val(ppy)
        if cap_hi is not None:
            err = (cap_lo - cap_hi) / 2 / abs(by)
            check = f"; cap midpoint minus centre {(cap_hi + cap_lo) / 2 - ppy:+.2f} px"
        else:
            err = None
            check = ""
        rows.append(dict(
            series_id="C018a", doi="10.1371/journal.pgen.1005649", figure="Fig 7B",
            curve_label="WT (black diamonds, black line; legend 'WT')",
            time_value=label, time_unit="d",
            time_origin="axis 'days' (category axis, labels 1-11 and 13-19; label 12 absent); day count from "
                        "harvest at MG assumed, origin of day 1 not checked by pass 2",
            time_days=float(label), value_original=round(val, 4), unit_original="nL g-1 h-1 (axis 'nL/g*h')",
            ethylene_uL_kg_h=round(val, 4),
            conversion="nL g-1 h-1 = uL kg-1 h-1 (x1); fresh weight assumed from axis label (Methods not read by pass 2)",
            err_type="error bar, type not read by pass 2" if err is not None else "",
            err_value_original="" if err is None else round(err, 4),
            n_fruit="", storage_temp_C="", temp_stated="room temperature per spec (no numeric value)",
            x_px=px, y_px=ppy, tolerance_original=round(tol_px / abs(by), 4),
            notes=(f"manual pick (zoomed crop + pixel dump); category position {pos:.2f} -> label {label}; {note}"
                   + check + ("; error bar not readable (shorter than marker half-height, about 0.12 nL g-1 h-1)"
                              if err is None else "")),
        ))
        print(f"day {label:2d}: x pos {pos:5.2f}  value {val:.3f}  err {'' if err is None else round(err, 3)}{check}")
    pd.DataFrame(rows).to_csv(OUT_CSV, index=False, encoding="utf-8")

    over = img.copy()
    for v, p in y_ticks:
        cv2.line(over, (1178, int(round(p))), (1192, int(round(p))), (255, 0, 255), 1)
    for b in bounds:
        cv2.line(over, (int(round(b)), 760), (int(round(b)), 770), (255, 0, 255), 1)
    for label, px, ppy, cap_hi, cap_lo, *_ in PICKS:
        c = (int(round(px)), int(round(ppy)))
        cv2.circle(over, c, 14, (255, 140, 0), 2)
        cv2.drawMarker(over, c, (0, 200, 255), cv2.MARKER_CROSS, 10, 1)
        for cy in (cap_hi, cap_lo):
            if cy is not None:
                cv2.line(over, (c[0] - 9, int(round(cy))), (c[0] + 9, int(round(cy))), (255, 140, 0), 2)
    crop = over[230:880, 1090:2231]
    cv2.putText(crop, "C018a pass 2: blue circles/yellow crosses = picked WT centres, blue bars = error caps, "
                "magenta = ticks used", (10, 640), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    cv2.imwrite(str(OUT_PNG), crop)
    print("wrote", OUT_CSV.name, OUT_PNG.name)


if __name__ == "__main__":
    main()
