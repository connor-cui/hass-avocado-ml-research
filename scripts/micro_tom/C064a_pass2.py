"""C064a pass 2: Tobaruela et al. 2021 (10.3389/fpls.2021.765897), Fig 1C, CTRL (mock control) curve.

AI-written (Claude), 2026-12-13. Independent second pass under data/experimental/micro_tom/DIGITISATION_SPEC.md.
Pass 1 files were not opened.

Method: manual picking on 5-8x nearest-neighbour zoomed crops with a 5/10 px grid (no colour mask for locating
the curve). The CTRL curve is the black line (legend: black swatch 'CTRL'). Every error bar in this panel is
drawn in black, whatever the series, so caps were assigned to the CTRL stem by eye on the crops.

- Axes: tick-mark centres read on the zoomed crops (darkness-weighted centre of each tick stub, rows 3352-3355
  below the x axis and columns 323-326 left of the y axis). Linear axes (equal tick spacing).
- Vertices: the line is about 9 px thick and passes behind every error-bar stem, so the vertex is not read at the
  stem column itself. For each day I chose by hand, on the crops, short stretches of the adjacent segments
  (10-35 px from the stem, clear of caps and coloured lines) and a y window around the black line. In those
  columns the line centre is the darkness-weighted centre of the neutral-dark (black/grey) run; a straight line
  through each stretch is extended to the stem column and the vertex is the mean of the left and right
  estimates (one side only at day 0 and day 14). The left/right disagreement is reported in notes.
- Error bars: centre rows of the CTRL caps, read on the crops next to the stem (stem column +-6 px).

Run: C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I scripts/micro_tom/C064a_pass2.py
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f")
FIG = ROOT / "data/experimental/micro_tom/source_figures/C064a/fpls-12-765897-g001.jpg"
OUT_CSV = ROOT / "data/experimental/micro_tom/digitised/C064a_pass2.csv"
OUT_PNG = ROOT / "data/experimental/micro_tom/digitised/C064a_pass2_overlay.png"

# Labelled ticks (value, pixel centre). Source JPEG is 3871 x 3770.
Y_TICKS = [(0, 3342.47), (20, 3185.21), (40, 3028.10), (60, 2870.10), (80, 2712.84), (100, 2555.50)]
X_TICKS = [(0, 336.22), (2, 554.58), (4, 773.68), (6, 991.92), (8, 1211.00), (10, 1429.31), (12, 1648.38),
           (14, 1866.70)]

# Per day: rough vertex y (read by eye on the crop), left stretch (x0, x1), right stretch (x0, x1), half window.
# None = side not usable. Stretches avoid caps, stems and coloured lines crossing the black line.
PICKS = {
    0: (3301, None, (362, 400), 7),
    1: (3318, (405, 433), (458, 490), 7),
    2: (3310, (510, 542), (568, 600), 7),
    3: (3307, (568, 612), (712, 748), 8),
    4: (3250, (735, 760), (787, 812), 8),
    5: (3283, (845, 872), (898, 920), 8),
    6: (3262, (955, 980), (1005, 1030), 8),
    7: (3210, (1065, 1090), (1115, 1135), 8),
    8: (3093, (1172, 1192), (1224, 1255), 8),
    9: (3097, (1280, 1300), (1333, 1355), 8),
    10: (2991, (1390, 1418), (1442, 1470), 8),
    11: (2958, (1500, 1527), (1552, 1580), 8),
    12: (2960, (1608, 1636), (1661, 1690), 8),
    13: (2972, (1715, 1745), (1772, 1800), 8),
    14: (3125, (1785, 1845), None, 10),
}

# CTRL caps (upper y, lower y) read on the crops at stem +-6 px; None where hidden or absent.
CAPS = {
    2: (3304.6, 3315.6),   # caps merge with the line (run 3302.6-3317.6); centres taken 2 px inside the run edges
    4: (3217.2, 3276.1),   # the cap at 3230.8 between them belongs to the ETHY+IAA (green) bar
    5: (3267.3, None),     # lower cap under the IAA (yellow) line
    6: (3245.3, 3276.8),
    7: (3190.4, 3228.9),
    8: (3051.0, None),     # a cap at 3133 sits under the green vertex; cannot tell CTRL from ETHY+IAA, not used
    9: (3068.8, 3123.8),
    10: (2939.2, 3044.0),
    11: (2924.65, 2990.55),
    12: (2947.34, 2970.68),
    13: (2945.3, 3000.9),
}

TOL_PX = 2.5  # picking + line-thickness uncertainty, px


def fit(ticks):
    v = np.array([t[0] for t in ticks], float)
    p = np.array([t[1] for t in ticks], float)
    b, a = np.polyfit(v, p, 1)
    return a, b, p - (a + b * v)


def black_weight(img):
    mx = img.max(2).astype(float)
    mn = img.min(2).astype(float)
    return np.where((mx - mn) < 50, 255 - mx, 0.0)


def centre(blk, x, yc, half, thr=90):
    """Darkness-weighted centre of the neutral-dark run nearest yc in column x."""
    y0, y1 = int(yc - half - 6), int(yc + half + 7)
    d = blk[y0:y1, x]
    best = None
    i = 0
    while i < len(d):
        if d[i] > thr:
            j = i
            while j < len(d) and d[j] > thr:
                j += 1
            lo, hi = max(i - 2, 0), min(j + 2, len(d))
            w = d[lo:hi]
            c = float((w * (np.arange(lo, hi) + y0)).sum() / w.sum())
            if abs(c - yc) <= half and (best is None or abs(c - yc) < abs(best[0] - yc)):
                best = (c, j - i)
            i = j
        else:
            i += 1
    return best


def stretch(blk, xr, yc_at, half):
    xs, ys = [], []
    for x in range(xr[0], xr[1] + 1):
        r = centre(blk, x, yc_at(x), half)
        if r is not None and 6 <= r[1] <= 20:
            xs.append(x)
            ys.append(r[0])
    xs, ys = np.array(xs, float), np.array(ys, float)
    k, c = np.polyfit(xs, ys, 1)
    keep = np.abs(ys - (k * xs + c)) < 1.0
    k, c = np.polyfit(xs[keep], ys[keep], 1)
    return k, c, int(keep.sum())


def main():
    ay, by, ry = fit(Y_TICKS)
    ax, bx, rx = fit(X_TICKS)
    print(f"y: pixel = {ay:.3f} + ({by:.4f}) * value; tick residuals px {np.round(ry, 2)}")
    print(f"x: pixel = {ax:.3f} + ({bx:.4f}) * day;   tick residuals px {np.round(rx, 2)}")
    to_val = lambda py: (py - ay) / by
    img = cv2.imread(str(FIG))
    blk = black_weight(img)
    rough = {d: p[0] for d, p in PICKS.items()}
    tick = {d: ax + bx * d for d in PICKS}

    rows, marks = [], []
    for d, (yr, left, right, half) in PICKS.items():
        xt = tick[d]
        est = []
        for side, xr, nb in (("L", left, d - 1), ("R", right, d + 1)):
            if xr is None:
                continue
            yc_at = lambda x, nb=nb: yr + (rough[nb] - yr) * (x - xt) / (tick[nb] - xt)
            k, c, n = stretch(blk, xr, yc_at, half)
            est.append((side, k * xt + c, n))
        vy = float(np.mean([e[1] for e in est]))
        spread = (max(e[1] for e in est) - min(e[1] for e in est)) if len(est) > 1 else float("nan")
        val = to_val(vy)
        cap = CAPS.get(d)
        err, cap_note = "", "no CTRL cap readable"
        if cap is not None:
            hi, lo = cap
            if hi is not None:
                err = round((vy - hi) / abs(by), 3)
                cap_note = f"upper cap y {hi}"
                if lo is not None:
                    cap_note += f", lower cap y {lo} (lower half {(lo - vy) / abs(by):.2f})"
                else:
                    cap_note += ", lower cap hidden"
            elif lo is not None:
                err = round((lo - vy) / abs(by), 3)
                cap_note = f"upper cap hidden; err from lower cap y {lo}"
        side_txt = "; ".join(f"{s} {y:.1f} px (n={n})" for s, y, n in est)
        print(f"day {d:2d}: x {xt:7.1f} y {vy:7.1f} ({side_txt}; spread {spread:.1f}) -> {val:6.2f} nL/kg/h; err {err}")
        rows.append(dict(
            series_id="C064a", doi="10.3389/fpls.2021.765897", figure="Fig 1C",
            curve_label="CTRL (mock control; black line, legend 'CTRL')",
            time_value=d, time_unit="d", time_origin="harvest (axis 'DAYS AFTER HARVEST')",
            time_days=float(d), value_original=round(val, 3),
            unit_original="nL kg-1 h-1 (axis 'nL C2H4.Kg-1.h-1')",
            ethylene_uL_kg_h=round(val * 0.001, 6),
            conversion="nL kg-1 h-1 x 0.001 = uL kg-1 h-1 (literal conversion of the printed unit)",
            err_type="error bar, type not read by pass 2 (see review/caption)",
            err_value_original=err, n_fruit="", storage_temp_C="", temp_stated="22 C per spec (not checked by pass 2)",
            x_px=round(xt, 1), y_px=round(vy, 1), tolerance_original=round(TOL_PX / abs(by), 3),
            notes=(f"manual pick on zoomed crop; vertex from segment stretches extended to stem column ({side_txt}"
                   + (f"; L-R spread {spread:.1f} px" if len(est) > 1 else "; one side only") + f"); {cap_note}"
                   + NOTES.get(d, "")),
        ))
        marks.append((xt, vy, cap))
    pd.DataFrame(rows).to_csv(OUT_CSV, index=False, encoding="utf-8")

    for v, p in Y_TICKS:
        cv2.line(img, (300, int(round(p))), (330, int(round(p))), (255, 0, 255), 2)
    for v, p in X_TICKS:
        cv2.line(img, (int(round(p)), 3350), (int(round(p)), 3375), (255, 0, 255), 2)
    for xt, vy, cap in marks:
        c = (int(round(xt)), int(round(vy)))
        cv2.circle(img, c, 11, (0, 0, 255), 2)
        cv2.drawMarker(img, c, (0, 0, 255), cv2.MARKER_CROSS, 8, 1)
        if cap:
            for cy in cap:
                if cy is not None:
                    cv2.line(img, (c[0] - 14, int(round(cy))), (c[0] + 14, int(round(cy))), (0, 0, 255), 2)
    crop = img[2520:3420, 250:1900].copy()
    cv2.putText(crop, "C064a pass 2: red circles = picked CTRL vertices, red ticks = CTRL caps, magenta = axis ticks",
                (120, 110), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)
    cv2.imwrite(str(OUT_PNG), crop)
    print("wrote", OUT_CSV.name, OUT_PNG.name)


NOTES = {
    0: ("; all four curves start from one shared point on the y axis; CTRL line partly hidden under the coloured "
        "lines, value from its day 0-1 segment extended to the axis; no CTRL bar visible"),
    1: "; CTRL bar not resolvable from the 9 px line (run only 11 px tall at the stem): half-span below about 0.7",
    2: "; caps merge with the line, err approximate",
    3: "; vertex and any CTRL bar hidden under the IAA (yellow) line; both segments read clear of the overlap",
    5: "; vertex partly under the IAA (yellow) line",
    8: "; ETHY+IAA (green) line crosses both CTRL segments near the vertex (fewer usable columns)",
    9: "; IAA (yellow) line crosses the left segment",
    14: ("; last point sits on the right frame line (x tick 14); vertex hidden by the frame and the end of the "
         "yellow/green lines, value from the day 13-14 segment extended to the tick column; no bar visible"),
}

if __name__ == "__main__":
    main()
