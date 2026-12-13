"""C106a pass 1: colour/shape-mask digitisation of Mitalo et al. 2023 (Front. Plant Sci.,
doi 10.3389/fpls.2023.1227349) Fig 1D, left panel, curve "20 C Non-treated" (filled blue circles).

AI-written (Claude), 2026-12-13. Follows data/experimental/micro_tom/DIGITISATION_SPEC.md.

Method (pass 1 = masks):
  * axes: longest dark vertical / horizontal lines inside the panel box give the axis lines;
    tick marks are short dark runs just outside each axis line; labelled ticks (y 0..10 step 2,
    x 0..35 step 7) are fitted by least squares (linear axes; spacing residuals reported).
  * filled markers: HSV blue mask, eroded by a disk (r=3 px) so that the 2 px lines and the
    2 px rings of the open (1-MCP) circles vanish; surviving blobs are filled markers.
  * open markers: blue ring with a white centre (used only to locate the day-0 shared marker,
    under which the filled day-0 marker is hidden).
  * error bars: dark (low V, low S) pixels in the marker column, walked outward from the marker
    edge until a gap; the end of the run (cap) is the whisker end.
Run:  python -I scripts/micro_tom/C106a_pass1.py
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import os
import numpy as np
import cv2
import pandas as pd

ROOT = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f"
BASE = os.path.join(ROOT, "data", "experimental", "micro_tom")
IMG = os.path.join(BASE, "source_figures", "C106a", "fpls-14-1227349-g001.jpg")
OUT_CSV = os.path.join(BASE, "digitised", "C106a_pass1.csv")
OUT_PNG = os.path.join(BASE, "digitised", "C106a_pass1_overlay.png")

# Panel D (left plot) box in full-image pixels (x0, y0, x1, y1); chosen by eye from the figure.
PANEL = (95, 1488, 505, 1850)
# Legend box (filled legend marker sits at the x of the 21 d tick): excluded from marker search.
LEGEND = (300, 1515, 490, 1605)

YTICKS = [0, 2, 4, 6, 8, 10]
XTICKS = [0, 7, 14, 21, 28, 35]


def load():
    im = cv2.imread(IMG)
    if im is None:
        raise SystemExit("image not found: " + IMG)
    return im


def dark_mask(im):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    return (hsv[..., 2] < 110) & ((hsv[..., 1] < 90) | (hsv[..., 2] < 50))  # near-black: S unreliable


def blue_mask(im):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    return (h >= 105) & (h <= 130) & (s >= 120) & (v >= 120)


def find_axes(dk):
    x0, y0, x1, y1 = PANEL
    sub = dk[y0:y1, x0:x1]
    col = sub.sum(axis=0)
    row = sub.sum(axis=1)
    # leftmost strong column = y axis; bottom-most strong row = x axis
    xs = np.where(col > 0.7 * col.max())[0]
    ys = np.where(row > 0.7 * row.max())[0]
    ax_x = x0 + xs.min()
    ax_x_w = [x0 + c for c in xs if c - xs.min() < 4]
    ax_y = y0 + ys.max()
    ax_y_w = [y0 + r for r in ys if ys.max() - r < 4]
    return ax_x, ax_x_w, ax_y, ax_y_w


def runs(idx):
    """group consecutive integers -> list of (start, end)."""
    out = []
    for i in idx:
        if out and i == out[-1][1] + 1:
            out[-1][1] = i
        else:
            out.append([i, i])
    return out


def y_ticks(dk, ax_x_w, ax_y):
    # ticks drawn outward (to the left) of the y axis line
    left = min(ax_x_w)
    band = dk[PANEL[1]:ax_y + 3, left - 4:left]
    rows = np.where(band.sum(axis=1) >= 3)[0] + PANEL[1]
    return [(a + b) / 2 for a, b in runs(rows)]


def x_ticks(dk, ax_x, ax_y_w):
    bottom = max(ax_y_w)
    band = dk[bottom + 1:bottom + 6, ax_x - 3:PANEL[2]]
    cols = np.where(band.sum(axis=0) >= 4)[0] + ax_x - 3
    return [(a + b) / 2 for a, b in runs(cols)]


def fit(px, vals):
    A = np.vstack([px, np.ones(len(px))]).T
    (m, c), *_ = np.linalg.lstsq(A, np.array(vals, float), rcond=None)
    resid = np.array(vals) - (m * np.array(px) + c)
    return m, c, resid


def filled_markers(im):
    bm = blue_mask(im).astype(np.uint8)
    x0, y0, x1, y1 = PANEL
    roi = np.zeros_like(bm)
    roi[y0:y1, x0:x1] = bm[y0:y1, x0:x1]
    lx0, ly0, lx1, ly1 = LEGEND
    roi[ly0:ly1, lx0:lx1] = 0
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    er = cv2.erode(roi, k)
    n, lab, st, cen = cv2.connectedComponentsWithStats(er)
    out = []
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 15:
            continue
        # refine centre on the un-eroded blob: pixels of roi within 9 px of the eroded centroid
        cx, cy = cen[i]
        yy, xx = np.mgrid[int(cy) - 9:int(cy) + 10, int(cx) - 9:int(cx) + 10]
        m = roi[yy, xx] > 0
        d = np.hypot(xx - cx, yy - cy) <= 8.5
        sel = m & d
        out.append(dict(x=float(xx[sel].mean()), y=float(yy[sel].mean()),
                        area_eroded=int(st[i, cv2.CC_STAT_AREA]), area_disk=int(sel.sum())))
    return sorted(out, key=lambda r: r["x"])


def open_markers(im):
    """blue rings with near-white centres (HoughCircles on the blue mask)."""
    bm = (blue_mask(im) * 255).astype(np.uint8)
    x0, y0, x1, y1 = PANEL
    sub = bm[y0:y1, x0:x1]
    circ = cv2.HoughCircles(cv2.GaussianBlur(sub, (3, 3), 0), cv2.HOUGH_GRADIENT, dp=1, minDist=10,
                            param1=100, param2=12, minRadius=5, maxRadius=10)
    out = []
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    if circ is not None:
        for cx, cy, r in circ[0]:
            X, Y = cx + x0, cy + y0
            centre = gray[int(round(Y)) - 2:int(round(Y)) + 3, int(round(X)) - 2:int(round(X)) + 3]
            if centre.mean() > 200:
                out.append(dict(x=float(X), y=float(Y), r=float(r)))
    return out


def error_bar(dk, x, y, r_marker=8, max_len=120):
    """walk up/down from marker edge along columns x-1..x+1 while dark pixels continue."""
    xi = int(round(x))
    cols = dk[:, xi - 1:xi + 2].any(axis=1)

    def walk(sign):
        start = int(round(y)) + sign * r_marker
        last = None
        gap = 0
        for k in range(max_len):
            yy = start + sign * k
            if cols[yy]:
                last = yy
                gap = 0
            else:
                gap += 1
                if gap > 2:
                    break
        if last is None:
            return None
        # whisker end = centre of the horizontal cap (rows near the run end that are >= 5 px wide)
        cap = [yy for yy in range(last - 4, last + 5)
               if dk[yy, xi - 6:xi + 7].sum() >= 5]
        return float(np.mean(cap)) if cap else float(last)

    return walk(-1), walk(+1)


def main():
    im = load()
    dk = dark_mask(im)
    ax_x, ax_x_w, ax_y, ax_y_w = find_axes(dk)
    yt = y_ticks(dk, ax_x_w, ax_y)
    xt = x_ticks(dk, ax_x, ax_y_w)
    print("axis x-line col", ax_x, "axis y-line row", ax_y)
    print("y tick rows", yt)
    print("x tick cols", xt)
    if len(yt) != len(YTICKS) or len(xt) != len(XTICKS):
        raise SystemExit("tick count mismatch; inspect")
    my, cy, ry = fit(yt, YTICKS[::-1])  # rows run top (10) to bottom (0)
    mx, cx, rx = fit(xt, XTICKS)
    print(f"y = {my:.6f}*py + {cy:.4f}  (resid max {np.abs(ry).max():.4f} units)")
    print(f"x = {mx:.6f}*px + {cx:.4f}  (resid max {np.abs(rx).max():.4f} d)")
    # linear-vs-log check: tick spacing in px
    print("y tick spacings px", np.diff(yt), " x tick spacings px", np.diff(xt))

    fm = filled_markers(im)
    om = open_markers(im)
    print("filled markers", fm)
    print("open markers", [(round(o['x'], 1), round(o['y'], 1), round(o['r'], 1)) for o in om])

    to_d = lambda px: mx * px + cx
    to_v = lambda py: my * py + cy
    rows = []
    common = dict(series_id="C106a", doi="10.3389/fpls.2023.1227349", figure="Fig 1D (left panel)",
                  curve_label="20 C Non-treated (filled blue circles)", time_unit="d",
                  time_origin="days of storage at 20 C from harvest at mature green (0 d = harvest)",
                  unit_original="nL g-1 h-1 (axis printed 'nl-1 g-1 h-1')",
                  conversion="nL g-1 h-1 = uL kg-1 h-1 (factor 1)", err_type="SE", n_fruit=10,
                  storage_temp_C=20, temp_stated="yes")
    tol_v = round(abs(my) * 1.5, 3)

    # day-0: filled marker hidden under the open (1-MCP) marker; take the open-marker centre.
    day0 = [o for o in om if abs(to_d(o["x"])) < 1.5]
    if day0:
        o = day0[0]
        rows.append(dict(common, time_value=0, time_days=0.0, value_original=round(to_v(o["y"]), 3),
                         err_value_original="", x_px=round(o["x"], 1), y_px=round(o["y"], 1),
                         tolerance_original=tol_v,
                         notes="HIDDEN/OVERLAP: filled 20 C marker not visible; drawn under the open 1-MCP "
                               "marker (shared 0 d point). Position from open-marker centre (Hough ring); "
                               "the filled-series line starts here. No error bar visible."))
    for f in fm:
        d = to_d(f["x"])
        dn = int(round(d / 7.0) * 7)
        top, bot = error_bar(dk, f["x"], f["y"])
        v = to_v(f["y"])
        if top is not None:
            up = to_v(top) - v
            lo = v - to_v(bot) if bot is not None else np.nan
            err = round(up, 3)
            note = (f"marker centre by blue-mask blob; x read {d:.2f} d, snapped to nominal {dn} d. "
                    f"Error bar upper whisker {to_v(top):.3f}, lower {to_v(bot) if bot is not None else float('nan'):.3f}; "
                    f"upper-centre {up:.3f}, centre-lower {lo:.3f}.")
        else:
            err = ""
            note = (f"marker centre by blue-mask blob; x read {d:.2f} d, snapped to nominal {dn} d. "
                    "No error bar visible outside the marker (SE smaller than marker radius, "
                    f"< ~{abs(my) * 7.5:.2f} nL g-1 h-1).")
        rows.append(dict(common, time_value=dn, time_days=float(dn), value_original=round(v, 3),
                         err_value_original=err, x_px=round(f["x"], 1), y_px=round(f["y"], 1),
                         tolerance_original=tol_v, notes=note))
        f.update(top=top, bot=bot)
    df = pd.DataFrame(rows).sort_values("time_days")
    df["ethylene_uL_kg_h"] = df["value_original"]
    cols = ["series_id", "doi", "figure", "curve_label", "time_value", "time_unit", "time_origin", "time_days",
            "value_original", "unit_original", "ethylene_uL_kg_h", "conversion", "err_type",
            "err_value_original", "n_fruit", "storage_temp_C", "temp_stated", "x_px", "y_px",
            "tolerance_original", "notes"]
    df = df[cols]
    df.to_csv(OUT_CSV, index=False, encoding="utf-8")
    print(df[["time_days", "value_original", "err_value_original", "x_px", "y_px"]].to_string(index=False))

    # overlay: crop of panel, upscaled x3
    x0, y0, x1, y1 = (60, 1480, 505, 1880)  # wider than PANEL so tick labels show
    S = 3
    ov = cv2.resize(im[y0:y1, x0:x1].copy(), None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
    ov = cv2.copyMakeBorder(ov, 0, 30, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    P = lambda x, y: (int(round((x - x0) * S)), int(round((y - y0) * S)))
    for t in yt:
        cv2.line(ov, P(min(ax_x_w) - 8, t), P(min(ax_x_w) - 1, t), (0, 200, 0), 1)
    for t in xt:
        cv2.line(ov, P(t, max(ax_y_w) + 1), P(t, max(ax_y_w) + 8), (0, 200, 0), 1)
    for _, r in df.iterrows():
        c = P(r.x_px, r.y_px)
        cv2.drawMarker(ov, c, (0, 0, 255), cv2.MARKER_CROSS, 18, 2)
        cv2.circle(ov, c, 8 * S, (0, 0, 255), 1)
        cv2.putText(ov, f"{r.time_days:g}d {r.value_original:.2f}", (c[0] + 14, c[1] + 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    for f in fm:
        for e in (f.get("top"), f.get("bot")):
            if e is not None:
                cv2.line(ov, P(f["x"] - 4, e), P(f["x"] + 4, e), (0, 160, 255), 2)
    lx0, ly0, lx1, ly1 = LEGEND
    cv2.rectangle(ov, P(lx0, ly0), P(lx1, ly1), (180, 180, 180), 1)
    cv2.putText(ov, "C106a pass 1: red = digitised 20 C non-treated; orange = whisker ends; green = ticks",
                (10, ov.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
    cv2.imwrite(OUT_PNG, ov)
    print("wrote", OUT_CSV, OUT_PNG)


if __name__ == "__main__":
    main()
