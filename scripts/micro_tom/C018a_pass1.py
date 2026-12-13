"""C018a pass 1: PLoS Genet 2015 (10.1371/journal.pgen.1005649) Fig 7B, wild-type curve.

Method (pass 1, colour/shape mask): the WT series is black diamonds joined by a
thick black line. A black-pixel mask is built, and diamonds are found as peaks
of its distance transform (a diamond is wider than the line, so its centre sits
further from the mask edge). Axes are calibrated from the grey tick marks.
The x axis is a category axis (Excel line chart): positions are categories, and
the day number comes from the printed category label, not from pixel distance.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f")
FIG = ROOT / "data/experimental/micro_tom/source_figures/C018a/journal.pgen.1005649.g007_large.png"
OUT = ROOT / "data/experimental/micro_tom/digitised"

AXIS_X = 1193            # grey vertical y-axis line of panel B (columns 1193-1194)
XAXIS_Y = 746            # grey horizontal line at y = 0 (rows 746-747)
PANEL_X1 = 2231
Y_TICK_LABELS = [6, 5, 4, 3, 2, 1, 0, -1]          # top to bottom
X_LABELS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19]  # as printed; no "12"
LEGEND_BOX = (1600, 280, 2050, 318)                  # x0, y0, x1, y1 (legend "WT" diamond)

im = cv2.imread(str(FIG))
b, g, r = [im[:, :, i].astype(int) for i in range(3)]
grey = (abs(r - g) < 15) & (abs(g - b) < 15) & (r < 200)

# ---- y calibration: tick marks to the left of the y axis -----------------------------
tick_band = grey[:, AXIS_X - 8:AXIS_X - 2].sum(1) >= 5
rows = np.where(tick_band[200:870])[0] + 200
groups = np.split(rows, np.where(np.diff(rows) > 1)[0] + 1)
y_ticks = [float(gp.mean()) for gp in groups if len(gp)]
assert len(y_ticks) == len(Y_TICK_LABELS), y_ticks
ya, yb = np.polyfit(y_ticks, Y_TICK_LABELS, 1)
y_resid = np.array(Y_TICK_LABELS) - (ya * np.array(y_ticks) + yb)
spacing = np.diff(y_ticks)


def px_to_y(py):
    return ya * py + yb


# ---- x categories: tick marks below the x axis are category boundaries ---------------
xt = grey[XAXIS_Y + 3:XAXIS_Y + 9, :].sum(0) >= 5
cols = np.where(xt[AXIS_X - 3:PANEL_X1])[0] + AXIS_X - 3
cgroups = np.split(cols, np.where(np.diff(cols) > 1)[0] + 1)
x_bounds = [float(gp.mean()) for gp in cgroups if len(gp)]
if abs(x_bounds[0] - AXIS_X - 0.5) > 3:          # the axis itself is the first boundary
    x_bounds = [AXIS_X + 0.5] + x_bounds
# Grey AB2 triangles sitting on the zero line (days 1-2) add false "ticks" and the red
# square at day 3 hides one real tick, so keep only ticks on the regular grid and fit it.
raw_bounds = list(x_bounds)
w0 = float(np.median([d for d in np.diff(x_bounds) if d > 40]))
idx = np.round((np.array(x_bounds) - x_bounds[0]) / w0)
ok = np.abs((np.array(x_bounds) - x_bounds[0]) / w0 - idx) < 0.1
ka, kb = np.polyfit(idx[ok], np.array(x_bounds)[ok], 1)
x_resid = np.array(x_bounds)[ok] - (ka * idx[ok] + kb)
x_bounds = [ka * i + kb for i in range(len(X_LABELS) + 1)]
centres = [(x_bounds[i] + x_bounds[i + 1]) / 2 for i in range(len(x_bounds) - 1)]
assert len(centres) == len(X_LABELS), (len(centres), x_bounds)
cat_width = float(np.median(np.diff(x_bounds)))

# ---- black-diamond mask ---------------------------------------------------------------
black = ((r < 90) & (g < 90) & (b < 90)).astype(np.uint8)
black[:, :AXIS_X + 3] = 0
black[XAXIS_Y + 30:, :] = 0                       # tick labels and "days"
black[:240, :] = 0
x0, y0, x1, y1 = LEGEND_BOX
black[y0:y1, x0:x1] = 0
dist = cv2.distanceTransform(black, cv2.DIST_L2, 5)
line_halfwidth = np.percentile(dist[dist > 0], 90)
peaks = []
for cx in centres:
    lo, hi = int(cx - cat_width / 2), int(cx + cat_width / 2)
    sub = dist[:, lo:hi]
    py, px = np.unravel_index(np.argmax(sub), sub.shape)
    # refine: centroid of the region within 1 px of the max distance
    m = sub >= sub[py, px] - 1.0
    nlab, lab = cv2.connectedComponents(m.astype(np.uint8))
    yy, xx = np.where(lab == lab[py, px])
    peaks.append((xx.mean() + lo, yy.mean(), float(sub[py, px])))

# ---- error bars: thin black whisker above (or below) the marker ending in a cap -------
dark = (r < 110) & (g < 110) & (b < 110)
MARKER_HALF = 8


def whisker(px, py, direction):
    x = int(round(px))
    y = int(round(py)) + direction * MARKER_HALF
    end = None
    gap = 0
    while 240 < y < 870:
        if dark[y, x - 1:x + 2].any():
            end = y
            gap = 0
        else:
            gap += 1
            if gap > 1:
                break
        y += direction
    if end is None:
        return None
    capw = dark[end, x - 10:x + 11].sum()
    return end if capw >= 7 else None


def run_width(y, x):
    """Width and centre of the contiguous dark run in row y that contains column x."""
    if not dark[y, x]:
        return 0, x
    lo = x
    while dark[y, lo - 1]:
        lo -= 1
    hi = x
    while dark[y, hi + 1]:
        hi += 1
    return hi - lo + 1, (lo + hi) / 2


def cap_inside_marker(px, py, direction):
    """Short SD bars whose caps poke out of the diamond's sides: a row wider than both neighbours."""
    x = int(round(px))
    y0 = int(round(py))
    hit = None
    for k in range(3, MARKER_HALF + 3):
        y = y0 + direction * k
        w, c = run_width(y, x)
        w_in, _ = run_width(y - direction, x)
        w_out, _ = run_width(y + direction, x)
        if w >= 9 and w >= w_in + 3 and w >= w_out + 3 and abs(c - px) <= 2.5:
            hit = y
    return hit


records = []
for (px, py, dpk), lab, cx in zip(peaks, X_LABELS, centres):
    val = px_to_y(py)
    up = whisker(px, py, -1)
    err = None
    note = []
    if up is not None:
        err = px_to_y(up) - val
    else:
        dn = whisker(px, py, +1)
        if dn is not None:
            err = val - px_to_y(dn)
            note.append("upper whisker not found; lower whisker used")
        else:
            cu = cap_inside_marker(px, py, -1)
            cd = cap_inside_marker(px, py, +1)
            if cu is not None:
                err = px_to_y(cu) - val
                note.append("SD cap inside marker outline (read from cap protruding at marker sides; low precision)")
            elif cd is not None:
                err = val - px_to_y(cd)
                note.append("lower SD cap inside marker outline (low precision)")
            else:
                note.append("error bar not visible (SD smaller than marker or hidden)")
    if dpk < line_halfwidth + 1.5:
        note.append(f"weak marker peak (dist {dpk:.1f})")
    if abs(px - cx) > 4:
        note.append(f"marker {px - cx:+.1f} px from category centre")
    records.append(dict(
        series_id="C018a", doi="10.1371/journal.pgen.1005649", figure="Fig 7B",
        curve_label="WT (black diamonds)", time_value=lab, time_unit="day (category label)",
        time_origin="days post mature green stage (MG-picked fruit left on bench; caption)",
        time_days=float(lab), value_original=round(val, 4), unit_original="nL/g*h",
        ethylene_uL_kg_h=round(val, 4), conversion="nL g-1 h-1 = uL kg-1 h-1 (factor 1)",
        err_type="SD", err_value_original=None if err is None else round(err, 4),
        n_fruit=">=10", storage_temp_C=None, temp_stated="room temperature (not numeric)",
        x_px=round(px, 1), y_px=round(py, 1), tolerance_original=None, notes="; ".join(note)))

df = pd.DataFrame(records)
px_per_unit = 1 / abs(ya)
# tolerance: +/- 1.5 px in marker centre plus calibration residual, in data units
df["tolerance_original"] = round(1.5 * abs(ya) + float(np.abs(y_resid).max()), 4)
df.to_csv(OUT / "C018a_pass1.csv", index=False, encoding="utf-8")

ov = im.copy()
for yt in y_ticks:
    cv2.line(ov, (AXIS_X - 25, int(round(yt))), (AXIS_X - 10, int(round(yt))), (255, 0, 255), 1)
for xb in x_bounds:
    cv2.line(ov, (int(round(xb)), XAXIS_Y + 12), (int(round(xb)), XAXIS_Y + 20), (255, 0, 255), 1)
for rec in records:
    p = (int(round(rec["x_px"])), int(round(rec["y_px"])))
    cv2.circle(ov, p, 11, (0, 200, 0), 2)
    cv2.drawMarker(ov, p, (0, 255, 255), cv2.MARKER_CROSS, 8, 1)
    if rec["err_value_original"] is not None:
        sign = -1 if "lower" not in rec["notes"] else 1
        ey = rec["y_px"] + sign * rec["err_value_original"] / abs(ya)
        cv2.line(ov, (p[0] + 14, p[1]), (p[0] + 14, int(round(ey))), (255, 120, 0), 2)
cv2.imwrite(str(OUT / "C018a_pass1_overlay.png"), ov[200:879, 1080:2231])

print("y ticks px:", [round(v, 1) for v in y_ticks], "spacing:", np.round(spacing, 2))
print(f"y = {ya:.6f} * px + {yb:.4f}; {px_per_unit:.3f} px per nL/g/h; max resid {np.abs(y_resid).max():.4f}")
print("raw x ticks:", [round(v, 1) for v in raw_bounds])
print(f"x boundary k = {ka:.3f} * index + {kb:.2f}; max resid {np.abs(x_resid).max():.2f} px; used {ok.sum()} ticks")
print("category width px:", round(cat_width, 2), "line half-width (dist p90):", round(float(line_halfwidth), 2))
print(df[["time_value", "x_px", "y_px", "value_original", "err_value_original", "notes"]].to_string())
