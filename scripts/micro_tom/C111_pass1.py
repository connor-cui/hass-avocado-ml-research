"""C111 pass 1: colour-mask digitisation of Shiriaev et al. 2023 (J Agric Food Chem), Fig 1B, Control curve.

AI-written (Claude), 2026-12-13, under data/experimental/micro_tom/DIGITISATION_SPEC.md.

Method (pass 1 = colour/shape masks):
  * Axes: y-axis tick marks (labels 1, 2, 3) and x-axis tick marks (labels 0, 2, 4, 6) are located as short dark
    segments next to the axis lines; their darkness-weighted centres give a linear pixel-to-data map (least squares).
  * Control curve = orange line (legend "Control"). The figure has no point markers, so each mean is the vertex of
    the orange polyline. For each segment between sampling days, the orange-mask centroid of every column (away from
    the whiskers) is fitted with a robust straight line; the line is evaluated at the day's x pixel. Interior days get
    two estimates (left and right segment); their mean is used and their difference is reported.
  * Error bars (SD): top and bottom orange caps = extreme rows with >= 3 orange pixels inside x_day +- 4 px.

Run:  C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I scripts/micro_tom/C111_pass1.py
"""
import sys

sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f")
MT = ROOT / "data" / "experimental" / "micro_tom"
SRC = MT / "source_figures" / "C111" / "jf3c02031_0002.jpg"
OUT_CSV = MT / "digitised" / "C111_pass1.csv"
OUT_PNG = MT / "digitised" / "C111_pass1_overlay.png"

# Panel B search window (full-figure pixel coordinates)
PANEL_X0, PANEL_X1, PANEL_Y0, PANEL_Y1 = 440, 810, 0, 360
DAYS = [0.0, 2.0, 4.0, 7.0]           # sampling days from Methods 2.3 (0, 2, 4, 7 d after harvest)

X_TICKS = [0.0, 2.0, 4.0, 6.0]


def tick_centres_y(gray, axis_x, rows_hint):
    """Darkness-weighted row centre of each y tick mark (columns left of the axis line)."""
    out = []
    band = 255.0 - gray[:, axis_x - 4:axis_x - 1].astype(float)  # tick marks, not the axis line itself
    for r in rows_hint:
        lo, hi = r - 4, r + 5
        w = np.clip(band[lo:hi].sum(1) - 30, 0, None)
        out.append(float((np.arange(lo, hi) * w).sum() / w.sum()))
    return out


def tick_centres_x(gray, axis_y, cols_hint):
    out = []
    band = 255.0 - gray[axis_y + 2:axis_y + 5, :].astype(float)
    for c in cols_hint:
        lo, hi = c - 4, c + 5
        w = np.clip(band[:, lo:hi].sum(0) - 30, 0, None)
        out.append(float((np.arange(lo, hi) * w).sum() / w.sum()))
    return out


def find_axes(gray):
    sub = gray[PANEL_Y0:PANEL_Y1, PANEL_X0:PANEL_X1] < 120
    col_counts = sub.sum(0)
    row_counts = sub.sum(1)
    axis_x = PANEL_X0 + int(np.argmax(col_counts[:30]))           # leftmost long vertical dark line
    axis_y = PANEL_Y0 + int(np.argmax(row_counts))                 # long horizontal dark line
    # tick candidates
    ycand = [y for y in range(PANEL_Y0, axis_y) if gray[y, axis_x - 3] < 120]
    xcand = [x for x in range(axis_x + 2, PANEL_X1) if gray[axis_y + 3, x] < 120]

    def group(v):
        groups, cur = [], [v[0]]
        for a in v[1:]:
            if a - cur[-1] <= 2:
                cur.append(a)
            else:
                groups.append(cur); cur = [a]
        groups.append(cur)
        return [int(round(np.mean(g))) for g in groups]

    return axis_x, axis_y, group(ycand), group(xcand)


def orange_mask(img_bgr):
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[:, :, 0].astype(int), hsv[:, :, 1].astype(int), hsv[:, :, 2].astype(int)
    # Control orange ~ RGB(232,110,5): OpenCV hue ~14. Sodium selenate dark red hue ~0, V ~176; Se NPs cyan hue ~85.
    return (h >= 9) & (h <= 22) & (s >= 110) & (v >= 190)


def robust_line(xs, ys, iters=4, thr=1.5):
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    keep = np.ones(len(xs), bool)
    for _ in range(iters):
        p = np.polyfit(xs[keep], ys[keep], 1)
        res = np.abs(ys - np.polyval(p, xs))
        new = res < max(thr, 2.5 * np.median(res[keep]))
        if new.sum() == keep.sum() and (new == keep).all():
            break
        keep = new
    p = np.polyfit(xs[keep], ys[keep], 1)
    rms = float(np.sqrt(np.mean((ys[keep] - np.polyval(p, xs[keep])) ** 2)))
    return p, int(keep.sum()), len(xs), rms


def main():
    img = cv2.imread(str(SRC))
    assert img is not None, SRC
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    axis_x, axis_y, yt_rows, xt_cols = find_axes(gray)
    assert len(yt_rows) == 3 and len(xt_cols) == 4, (yt_rows, xt_cols)
    yt = tick_centres_y(gray, axis_x, yt_rows)      # top to bottom -> labels 3, 2, 1
    xt = tick_centres_x(gray, axis_y, xt_cols)      # left to right -> labels 0, 2, 4, 6
    y_labels = np.array([3.0, 2.0, 1.0]); x_labels = np.array(X_TICKS)
    by = np.polyfit(y_labels, yt, 1)    # y_px = by0*value + by1
    bx = np.polyfit(x_labels, xt, 1)    # x_px = bx0*day + bx1
    y_res = np.array(yt) - np.polyval(by, y_labels)
    x_res = np.array(xt) - np.polyval(bx, x_labels)
    gaps_y = np.diff(yt); gaps_x = np.diff(xt)
    print(f"axis lines: x={axis_x}, y={axis_y}")
    print("y ticks (label: px):", dict(zip(y_labels, np.round(yt, 2))), "gaps", np.round(gaps_y, 2),
          "resid px", np.round(y_res, 3))
    print("x ticks (label: px):", dict(zip(x_labels, np.round(xt, 2))), "gaps", np.round(gaps_x, 2),
          "resid px", np.round(x_res, 3))
    print(f"map: value = (y_px - {by[1]:.3f}) / {by[0]:.4f};  day = (x_px - {bx[1]:.3f}) / {bx[0]:.4f}")

    def px2val(y): return (y - by[1]) / by[0]
    def px2day(x): return (x - bx[1]) / bx[0]

    m = orange_mask(img)
    m[:, :axis_x + 2] = False
    m[axis_y - 1:, :] = False
    m[:, PANEL_X1:] = False
    day_px = [float(np.polyval(bx, d)) for d in DAYS]

    # --- segment fits
    seg_fit = {}
    for i in range(len(DAYS) - 1):
        xa, xb = day_px[i], day_px[i + 1]
        xs, ys = [], []
        for x in range(int(np.ceil(xa + 6)), int(np.floor(xb - 6)) + 1):
            rows = np.where(m[:, x])[0]
            if len(rows) == 0:
                continue
            # keep the largest contiguous cluster in this column
            splits = np.split(rows, np.where(np.diff(rows) > 2)[0] + 1)
            cl = max(splits, key=len)
            if len(cl) > 8:      # too tall to be a 2-3 px line crossing -> skip
                continue
            xs.append(x); ys.append(cl.mean())
        p, nk, nt, rms = robust_line(xs, ys)
        seg_fit[i] = p
        print(f"segment day {DAYS[i]:g}-{DAYS[i+1]:g}: {nk}/{nt} columns kept, rms {rms:.2f} px, "
              f"slope {p[0]:.3f} px/px")

    # --- vertices
    rows_out = []
    pts = []
    for k, d in enumerate(DAYS):
        xd = day_px[k]
        ests = []
        if k - 1 in seg_fit: ests.append(float(np.polyval(seg_fit[k - 1], xd)))
        if k in seg_fit: ests.append(float(np.polyval(seg_fit[k], xd)))
        yc = float(np.mean(ests))
        spread = float(abs(ests[0] - ests[1])) if len(ests) == 2 else float("nan")
        # caps
        xi = int(round(xd))
        band = m[:, xi - 4:xi + 5].sum(1)
        cap_rows = np.where(band >= 3)[0]
        groups = np.split(cap_rows, np.where(np.diff(cap_rows) > 1)[0] + 1)
        top = groups[0]; bot = groups[-1]
        ytop = float(np.average(top, weights=band[top])); ybot = float(np.average(bot, weights=band[bot]))
        val = px2val(yc); vtop = px2val(ytop); vbot = px2val(ybot)
        up = vtop - val; dn = val - vbot
        print(f"day {d:g}: x_px {xd:.1f} (calib day {px2day(xd):.3f}), y_px {yc:.2f} "
              f"(estimates {np.round(ests, 2)}, spread {spread:.2f} px) -> {val:.3f} nL/g/h; "
              f"caps y {ytop:.1f}/{ybot:.1f} -> {vtop:.3f}/{vbot:.3f}; +{up:.3f} / -{dn:.3f}")
        pts.append((xd, yc, ytop, ybot))
        note = [f"control = orange line (legend 'Control', water spray); no markers, mean read as polyline vertex "
                f"from robust line fits of adjacent segment(s), {len(ests)} estimate(s)"]
        if len(ests) == 2:
            note.append(f"left/right vertex estimates differ by {spread:.2f} px")
        note.append(f"SD whisker from orange caps: upper +{up:.3f}, lower -{dn:.3f} nL/g/h; err_value_original = mean "
                    f"of the two half-lengths")
        note.append(f"check: cap midpoint {(vtop + vbot) / 2:.3f} vs vertex {val:.3f} nL/g/h")
        if d == 0:
            note.append("orange whisker largely hidden behind the Sodium selenate (red) whisker; both orange caps visible")
        if d == 2:
            note.append("lower part of orange whisker hidden behind Se NPs (cyan) whisker; caps visible")
        if d == 4:
            note.append("orange vertex lies where the orange and red lines cross; central part of whisker behind red")
        if d == 7:
            note.append("orange whisker behind Se NPs (cyan) whisker; caps visible beside it")
        note.append("unit basis per g fruit (intact fruit; FW not written explicitly); time nominal from Methods 2.3")
        rows_out.append(dict(
            series_id="C111", doi="10.1021/acs.jafc.3c02031", figure="Fig 1B", curve_label="Control (water spray)",
            time_value=d, time_unit="d", time_origin="harvest at mature green (days after harvest)", time_days=d,
            value_original=round(val, 3), unit_original="nL g-1 h-1 (axis: nl/g/h)",
            ethylene_uL_kg_h=round(val, 3), conversion="nL g-1 h-1 = uL kg-1 h-1 (factor 1)",
            err_type="SD", err_value_original=round((up + dn) / 2, 3), n_fruit=4,
            storage_temp_C="", temp_stated="no (room temperature)",
            x_px=round(xd, 2), y_px=round(yc, 2), tolerance_original=0.02, notes="; ".join(note)))

    df = pd.DataFrame(rows_out)
    df.to_csv(OUT_CSV, index=False, encoding="utf-8")
    print("wrote", OUT_CSV)

    # --- overlay (3x zoom of panel B)
    S = 3
    crop = img[PANEL_Y0:PANEL_Y1 + 10, axis_x - 40:PANEL_X1].copy()
    ov = cv2.resize(crop, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
    ov = cv2.copyMakeBorder(ov, 0, 50, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    ox, oy = axis_x - 40, PANEL_Y0

    def P(x, y): return (int(round((x - ox) * S)), int(round((y - oy) * S)))
    for yv, ypx in zip(y_labels, yt):
        cv2.line(ov, P(axis_x - 6, ypx), P(axis_x + 4, ypx), (255, 0, 255), 2)
    for xv, xpx in zip(x_labels, xt):
        cv2.line(ov, P(xpx, axis_y - 4), P(xpx, axis_y + 6), (255, 0, 255), 2)
    for i, p in seg_fit.items():
        xa, xb = day_px[i], day_px[i + 1]
        cv2.line(ov, P(xa, np.polyval(p, xa)), P(xb, np.polyval(p, xb)), (0, 160, 0), 1)
    for xd, yc, ytop, ybot in pts:
        cv2.circle(ov, P(xd, yc), 7, (0, 0, 0), 2)
        cv2.drawMarker(ov, P(xd, yc), (255, 0, 0), cv2.MARKER_CROSS, 12, 1)
        for yy in (ytop, ybot):
            cv2.line(ov, P(xd - 7, yy), P(xd + 7, yy), (0, 0, 0), 1)
    cv2.putText(ov, "C111 pass 1: control (orange). black circle = mean, black dashes = SD caps, green = segment fits,",
                (5, ov.shape[0] - 22), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1)
    cv2.putText(ov, "magenta = calibrated tick positions", (5, ov.shape[0] - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.42,
                (0, 0, 0), 1)
    cv2.imwrite(str(OUT_PNG), ov)
    print("wrote", OUT_PNG)


if __name__ == "__main__":
    main()
