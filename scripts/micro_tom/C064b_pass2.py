"""C064b pass 2: Tobaruela et al. 2021 (10.3389/fpls.2021.765897), Fig 6B, CTRL (mock control) curve.

AI-written (Claude), 2026-12-13. Independent second pass under data/experimental/micro_tom/DIGITISATION_SPEC.md.
Pass 1 files were not opened.

Method: manual picking on 4-10x nearest-neighbour zoomed crops with a 5/10 px grid (no colour mask). All four
curves and all error bars are black; the legend at the top of Fig 6 gives CTRL as the SOLID line with filled
circles (ETHY dotted, IAA and ETHY+IAA dashed / dash-dot). Coloured discs mark maturity stages (green = mature
green, yellow = breaker, red = red) and sit on top of some points.

- Axes: tick-stub centres read on the crops (column 408-410 left of the y axis; rows 2306-2308 below the x
  axis). Linear axes; the labelled ticks (y 0-90 every 10, x 0-20 every 2) are used for calibration.
- Vertices: for each day I chose by hand short stretches of the adjacent SOLID segments (clear of markers, caps,
  stems and the dashed/dotted curves) and a narrow y window around the solid line. The line centre in each
  column is the darkness-weighted centre of the dark run nearest the expected line position (runs too wide =
  merged with another curve, rejected). A straight line through each stretch is extended to the day column;
  the vertex is the mean of the left and right estimates (one side where the other is unusable). The marker
  centre seen on the crop agrees with this within the stated tolerance (checked on the overlay).
- Error bars: centre rows of the CTRL caps at the day column (+-5 px), assigned by eye on the crops.

Run: C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I scripts/micro_tom/C064b_pass2.py
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f")
FIG = ROOT / "data/experimental/micro_tom/source_figures/C064b/fpls-12-765897-g006.jpg"
OUT_CSV = ROOT / "data/experimental/micro_tom/digitised/C064b_pass2.csv"
OUT_PNG = ROOT / "data/experimental/micro_tom/digitised/C064b_pass2_overlay.png"

# Labelled ticks (value, pixel centre). Source JPEG is 3785 x 5950.
Y_TICKS = [(0, 2296.34), (10, 2190.86), (20, 2083.18), (30, 1978.24), (40, 1870.59), (50, 1763.02),
           (60, 1658.16), (70, 1550.60), (80, 1445.86), (90, 1338.88)]
X_TICKS = [(0, 419.83), (2, 734.58), (4, 1046.63), (6, 1358.37), (8, 1670.20), (10, 1982.35), (12, 2297.04),
           (14, 2608.89), (16, 2920.87), (18, 3232.90), (20, 3547.62)]

# Measured centre of every day tick stub (labelled and minor), used as the stem column of each point; the JPEG
# places ticks up to 1.3 px off a perfectly even spacing, so the measured column is used rather than the fit.
TICK_PX = [419.83, 577.15, 734.58, 889.16, 1046.63, 1201.11, 1358.37, 1515.71, 1670.20, 1827.72, 1982.35, 2139.77,
           2297.04, 2451.74, 2608.89, 2763.48, 2920.87, 3078.22, 3232.90, 3390.30, 3547.62, 3702.28]

# Per day: rough vertex y (by eye on the crop), left stretch, right stretch, half window (px).
PICKS = {
    0: (2261, None, (450, 540), 4, 9),
    1: (2269, (480, 560), (600, 712), 4, 9),
    2: (2253, (600, 712), (755, 860), 5, 10),
    3: (2191, (760, 870), (905, 1020), 5, 10),
    4: (2260, (930, 1025), (1065, 1180), 5, 10),
    5: (2216, (1065, 1180), (1220, 1335), 5, 10),
    6: (2202, (1225, 1335), (1400, 1495), 5, 10),
    7: (2094, (1400, 1495), (1535, 1640), 5, 10),
    8: (2065, (1535, 1640), (1700, 1810), 5, 10),
    9: (2087, (1700, 1805), (1845, 1960), 6, 25),
    10: (1707, (1850, 1965), (2000, 2120), 6, 25),
    11: (1775, (2000, 2120), (2155, 2280), 6, 20),
    12: (1510, (2160, 2280), (2315, 2440), 6, 20),
    13: (1700, (2315, 2435), (2470, 2590), 6, 20),
    14: (1719, (2470, 2590), (2625, 2745), 6, 16),
    15: (1880, (2625, 2745), (2780, 2900), 6, 16),
    16: (1994, (2780, 2900), (2940, 3060), 6, 12),
    17: (2047, (2940, 3060), (3095, 3215), 5, 10),
    18: (2059, (3095, 3210), (3250, 3360), 5, 10),
    19: (2078, (3250, 3360), None, 5, 10),
}
# CTRL caps (upper y, lower y). All bars are black and several series share each day column, so a cap is used
# only where it can be tied to the CTRL marker (stem leaving the CTRL marker, or a pair symmetric about it).
CAPS = {
    2: (2225.1, 2285.7),   # pair symmetric about the CTRL vertex (mid 2255.4); upper cap faint
    3: (2177.6, None),     # lower cap inside the stack of ETHY/IAA/ETHY+IAA markers
    7: (2078.2, None),     # lower cap hidden in the ETHY+IAA marker just below
    9: (2053.5, None),     # stem continues down into the ETHY+IAA marker; lower cap not separable
    11: (1722.2, 1832.8),  # the 1741.8/1849.4 pair belongs to ETHY (centred on its marker)
    12: (1487.8, 1531.9),
    13: (1658.8, 1744.4),  # stem passes the IAA and ETHY+IAA markers too; pair is symmetric about CTRL only
    14: (1697.5, 1744.5),
}
NOTES = {
    0: ("; day 0 is covered by the green 'mature green' disc shared by all curves; value from the day 0-1 solid "
        "segment extended to the y axis (disc centre y about 2260.5 agrees)"),
    1: "; CTRL marker stacked with the other three curves' markers; bar not assignable",
    2: "; crowded (dash-dot and dotted curves within 10 px); cap assignment by symmetry only",
    4: "; bar not assignable (caps at 2205 and 2283 could pair with ETHY)",
    5: "; bar not assignable (candidate lower cap 2268.7 or 2245 merged with ETHY+IAA marker)",
    6: "; dashes of ETHY+IAA run just above the right segment; bar not assignable",
    8: ("; CTRL marker hidden under the yellow 'breaker' disc (disc centre agrees with the segment estimate); "
        "CTRL bar hidden under the disc"),
    9: "; steep right segment; L-R spread larger, tolerance widened",
    10: "; CTRL bar not separable from the marker (very short)",
    11: "; steep right segment; L-R spread larger, tolerance widened",
    15: "; two caps (1846.5, 1854.7) above the marker; neither pairs uniquely with CTRL, bar not assigned",
    16: "; the visible 1937.7/2070.0 pair is centred on the ETHY marker, not CTRL; CTRL bar not assigned",
    17: "; several bars share the column (caps 2009-2100); none pairs uniquely with CTRL",
    18: ("; CTRL marker overlaps the IAA marker; the red disc just below is the end of the ETHY curve; cap at 2039.7 "
         "not assignable"),
    19: ("; last CTRL point is under the red 'red' disc; value from the day 18-19 solid segment extended to the day "
         "column (disc centre about 2083, within 4 px); no bar visible"),
}
TOL_PX = 3.0


def fit(ticks):
    v = np.array([t[0] for t in ticks], float)
    p = np.array([t[1] for t in ticks], float)
    b, a = np.polyfit(v, p, 1)
    return a, b, p - (a + b * v)


def dark_weight(img):
    g = img.max(2).astype(float)
    mx, mn = img.max(2).astype(int), img.min(2).astype(int)
    return np.where((mx - mn) < 60, 255 - g, 0.0)


def centre(dk, x, yc, half, wmax, thr=90):
    y0, y1 = int(yc - half - 8), int(yc + half + 9)
    d = dk[y0:y1, x]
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
            if 3 <= j - i <= wmax and abs(c - yc) <= half and (best is None or abs(c - yc) < abs(best - yc)):
                best = c
            i = j
        else:
            i += 1
    return best


def stretch(dk, xr, yc_at, half, wmax):
    xs, ys = [], []
    for x in range(xr[0], xr[1] + 1):
        c = centre(dk, x, yc_at(x), half, wmax)
        if c is not None:
            xs.append(x)
            ys.append(c)
    xs, ys = np.array(xs, float), np.array(ys, float)
    k, c = np.polyfit(xs, ys, 1)
    keep = np.abs(ys - (k * xs + c)) < 1.0
    k, c = np.polyfit(xs[keep], ys[keep], 1)
    return k, c, int(keep.sum()), len(xs)


def main():
    ay, by, ry = fit(Y_TICKS)
    ax, bx, rx = fit(X_TICKS)
    print(f"y: pixel = {ay:.3f} + ({by:.4f}) * value; tick residuals px {np.round(ry, 2)}")
    print(f"x: pixel = {ax:.3f} + ({bx:.4f}) * day;   tick residuals px {np.round(rx, 2)}")
    to_val = lambda py: (py - ay) / by
    img = cv2.imread(str(FIG))
    dk = dark_weight(img)
    rough = {d: p[0] for d, p in PICKS.items()}
    tick = {d: TICK_PX[d] for d in PICKS}

    rows, marks = [], []
    for d, pk in PICKS.items():
        yr, left, right, half = pk[:4]
        wmax = pk[4] if len(pk) > 4 else 12
        xt = tick[d]
        est = []
        for side, xr, nb in (("L", left, d - 1), ("R", right, d + 1)):
            if xr is None:
                continue
            yc_at = lambda x, nb=nb: yr + (rough[nb] - yr) * (x - xt) / (tick[nb] - xt)
            k, c, n, ntot = stretch(dk, xr, yc_at, half, wmax)
            est.append((side, k * xt + c, n, ntot))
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
                cap_note += (f", lower cap y {lo} (lower half {(lo - vy) / abs(by):.2f})" if lo is not None
                             else ", lower cap not identified")
            elif lo is not None:
                err = round((lo - vy) / abs(by), 3)
                cap_note = f"upper cap not identified; err from lower cap y {lo}"
        side_txt = "; ".join(f"{s} {y:.1f} px (n={n}/{nt})" for s, y, n, nt in est)
        print(f"day {d:2d}: x {xt:7.1f} y {vy:7.1f} ({side_txt}; spread {spread:.1f}) -> {val:6.2f} nL/kg/h; err {err}")
        rows.append(dict(
            series_id="C064b", doi="10.3389/fpls.2021.765897", figure="Fig 6B",
            curve_label="CTRL (mock control; solid line with filled circles, legend 'CTRL')",
            time_value=d, time_unit="d", time_origin="harvest (axis 'DAYS AFTER HARVEST')",
            time_days=float(d), value_original=round(val, 3),
            unit_original="nL kg-1 h-1 (axis 'nL C2H4.Kg-1.h-1')",
            ethylene_uL_kg_h=round(val * 0.001, 6),
            conversion="nL kg-1 h-1 x 0.001 = uL kg-1 h-1 (literal conversion of the printed unit)",
            err_type="error bar, type not read by pass 2 (see review/caption)",
            err_value_original=err, n_fruit="", storage_temp_C="", temp_stated="22 C per spec (not checked by pass 2)",
            x_px=round(xt, 1), y_px=round(vy, 1), tolerance_original=round(max(TOL_PX, spread if spread == spread else 0) / abs(by), 3),
            notes=(f"manual pick on zoomed crop; vertex from solid-segment stretches extended to day column ({side_txt}"
                   + (f"; L-R spread {spread:.1f} px" if len(est) > 1 else "; one side only") + f"); {cap_note}"
                   + NOTES.get(d, "")),
        ))
        marks.append((xt, vy, cap))
    pd.DataFrame(rows).to_csv(OUT_CSV, index=False, encoding="utf-8")

    for v, p in Y_TICKS:
        cv2.line(img, (380, int(round(p))), (412, int(round(p))), (255, 0, 255), 2)
    for v, p in X_TICKS:
        cv2.line(img, (int(round(p)), 2302), (int(round(p)), 2330), (255, 0, 255), 2)
    for xt, vy, cap in marks:
        c = (int(round(xt)), int(round(vy)))
        cv2.circle(img, c, 13, (0, 0, 255), 2)
        cv2.drawMarker(img, c, (0, 0, 255), cv2.MARKER_CROSS, 8, 1)
        if cap:
            for cy in cap:
                if cy is not None:
                    cv2.line(img, (c[0] - 16, int(round(cy))), (c[0] + 16, int(round(cy))), (255, 0, 0), 2)
    crop = img[1300:2360, 340:3740].copy()
    cv2.putText(crop, "C064b pass 2: red circles = picked CTRL vertices, blue ticks = CTRL caps, magenta = axis ticks",
                (120, 110), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 0, 255), 3)
    cv2.imwrite(str(OUT_PNG), crop)
    print("wrote", OUT_CSV.name, OUT_PNG.name)


if __name__ == "__main__":
    main()
