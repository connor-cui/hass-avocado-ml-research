"""C117 pass 1: Plant Physiol 2023 (10.1093/plphys/kiac464) Fig 3E, mock (black) curve.

Method (pass 1, colour/shape mask): the mock series is black filled circles on a thin
black line; the auxin series is orange. The only open copy is a 700 x 373 px JPEG, so
panel E is about 215 x 100 px and 1 px is about 10 pmol/g/h. Circles are found by
eroding a dark-pixel mask (removes the 1-2 px line and text strokes), then the centre is
the darkness-weighted centroid around each blob. Axes are calibrated from the grey tick
marks. The x axis is a category axis labelled "35 DPA" ... "46 DPA".
Error bars are grey for both series, so each whisker is read on the side away from the
auxin curve, and overlaps are flagged.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f")
FIG = ROOT / "data/experimental/micro_tom/source_figures/C117/kiac464f3_pmc.jpg"
OUT = ROOT / "data/experimental/micro_tom/digitised"

AXIS_X = 32              # grey y-axis line of panel E
XAXIS_Y = 348            # grey x-axis line (value 0)
PLOT_TOP, PLOT_RIGHT = 244, 244
Y_TICK_LABELS = [1000, 800, 600, 400, 200, 0]       # top to bottom
DPA = list(range(35, 47))                            # category labels "35 DPA" ... "46 DPA"
HARVEST_DPA = 33                                     # harvest + first mock injection (T1)
PMOL_TO_UL_KG_H = 24.47e-3                           # pmol/g/h * 24.47 L/mol -> nL/g/h

im = cv2.imread(str(FIG))
b, g, r = [im[:, :, i].astype(int) for i in range(3)]
v = im.max(2).astype(int)
inked = v < 215
faint = v < 230                                       # whiskers are pale grey (v ~ 200-220)
orange = (r > 150) & (r - b > 60)

# ---- y calibration: tick marks just left of the y axis -------------------------------
band = inked[:, AXIS_X - 2:AXIS_X].sum(1) >= 2
rows = np.where(band[PLOT_TOP:XAXIS_Y + 3])[0] + PLOT_TOP
groups = np.split(rows, np.where(np.diff(rows) > 1)[0] + 1)
y_ticks = [float(gp.mean()) for gp in groups if len(gp)]
assert len(y_ticks) == len(Y_TICK_LABELS), y_ticks
ya, yb = np.polyfit(y_ticks, Y_TICK_LABELS, 1)
y_resid = np.array(Y_TICK_LABELS) - (ya * np.array(y_ticks) + yb)


def px_to_y(py):
    return ya * py + yb


# ---- x categories: tick marks below the x axis are category boundaries ---------------
xt = inked[XAXIS_Y + 1:XAXIS_Y + 3, :].sum(0) >= 1
cols = np.where(xt[AXIS_X - 1:PLOT_RIGHT + 2])[0] + AXIS_X - 1
cgroups = np.split(cols, np.where(np.diff(cols) > 1)[0] + 1)
raw_bounds = [float(gp.mean()) for gp in cgroups if len(gp)]
assert len(raw_bounds) == len(DPA) + 1, raw_bounds
ka, kb = np.polyfit(np.arange(len(raw_bounds)), raw_bounds, 1)
x_resid = np.array(raw_bounds) - (ka * np.arange(len(raw_bounds)) + kb)
x_bounds = [ka * i + kb for i in range(len(DPA) + 1)]
centres = [(x_bounds[i] + x_bounds[i + 1]) / 2 for i in range(len(DPA))]

# ---- black circle mask -----------------------------------------------------------------
dark = ((v < 110) & ~orange).astype(np.uint8)
dark[:, :AXIS_X + 2] = 0
dark[XAXIS_Y:, :] = 0
dark[:PLOT_TOP, :] = 0
dark[:258, 212:] = 0                                  # legend "Mock" marker and text
er = cv2.erode(dark, np.ones((2, 2), np.uint8))
er = cv2.morphologyEx(er, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
weight = np.clip(200 - v, 0, None).astype(float)
weight[orange] = 0

peaks = []
for cx in centres:
    lo, hi = int(round(cx - ka / 2)), int(round(cx + ka / 2))
    n, lab, stats, cents = cv2.connectedComponentsWithStats(er[:, lo:hi].copy())
    if n < 2:
        peaks.append(None)
        continue
    k = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    gx, gy = cents[k][0] + lo, cents[k][1]
    x0, y0 = int(round(gx)) - 3, int(round(gy)) - 3
    win = weight[y0:y0 + 7, x0:x0 + 7]
    yy, xx = np.mgrid[y0:y0 + 7, x0:x0 + 7]
    px = float((win * xx).sum() / win.sum())
    py = float((win * yy).sum() / win.sum())
    peaks.append((px, py, int(stats[k, cv2.CC_STAT_AREA])))

MARKER_R = 3


def whisker_end(px, py, direction):
    """Last inked row of the grey whisker leaving the marker in `direction`.

    Orange pixels (auxin markers) are passed through but never end the whisker.
    """
    x = int(round(px))
    y = int(round(py)) + direction * MARKER_R
    end, gap = None, 0
    while PLOT_TOP < y < XAXIS_Y:
        col = faint[y, x - 1:x + 2]
        if col.any() and not orange[y, x - 1:x + 2].all():
            end, gap = y, 0
        elif orange[y, x - 1:x + 2].any():
            gap = 0
        else:
            gap += 1
            if gap > 1:
                break
        y += direction
    return end


# Which whisker to read, and why (auxin curve is below mock at 35-42 DPA and above at 44-46).
SIDE = {35: None, 36: None, 37: None, 38: -1, 39: -1, 40: -1, 41: -1, 42: -1, 43: +1,
        44: +1, 45: +1, 46: +1}
SIDE_NOTE = {
    35: "SD bar not visible (inside marker / overlaps auxin marker)",
    36: "SD bar not visible (inside marker / overlaps auxin marker)",
    37: "SD bar hidden by the blue 'RNA-seq Sampling 72h' arrow; not read",
    41: "upper whisker overlaps the significance bracket leg; cap above bracket used",
    43: "mock and auxin markers and SD bars overlap and the bracket leg covers the upper whisker; lower whisker used, assignment ambiguous",
    44: "auxin curve above: lower whisker used; auxin bars overlap mock bar",
    45: "auxin curve above: lower whisker used; auxin bars overlap mock bar",
    46: "auxin curve above: lower whisker used",
}

records = []
for pk, dpa, cx in zip(peaks, DPA, centres):
    note = []
    if pk is None:
        note.append("no black marker found")
        continue
    px, py, area = pk
    val = px_to_y(py)
    err = None
    side = SIDE[dpa]
    if side is not None:
        end = whisker_end(px, py, side)
        if end is not None and abs(end - py) > MARKER_R + 1:
            err = abs(px_to_y(end) - val)
        else:
            note.append("whisker not found outside marker")
    if dpa in SIDE_NOTE:
        note.append(SIDE_NOTE[dpa])
    if dpa in (35, 36, 43):
        note.append("mock marker overlaps auxin marker")
    if abs(px - cx) > 2.5:
        note.append(f"marker {px - cx:+.1f} px from category centre")
    records.append(dict(
        series_id="C117", doi="10.1093/plphys/kiac464", figure="Fig 3E",
        curve_label="Mock (black circles, black line)", time_value=dpa, time_unit="DPA (category label)",
        time_origin="days after harvest and first mock injection (T1) at 33 DPA; time_days = DPA - 33",
        time_days=float(dpa - HARVEST_DPA), value_original=round(val, 2), unit_original="pmol/g/h",
        ethylene_uL_kg_h=round(val * PMOL_TO_UL_KG_H, 4),
        conversion="pmol g-1 h-1 x 24.47 L/mol (25 C, 1 atm) = x 0.02447 -> nL g-1 h-1 = uL kg-1 h-1",
        err_type="SD", err_value_original=None if err is None else round(err, 1),
        n_fruit="10 (caption); Methods say five fruits per jar", storage_temp_C=None,
        temp_stated="room temperature (not numeric)", x_px=round(px, 2), y_px=round(py, 2),
        tolerance_original=None, notes="; ".join(note)))

df = pd.DataFrame(records)
# tolerance: +/- 1 px of marker centre (JPEG, ~5 px circles) plus calibration residual
df["tolerance_original"] = round(1.0 * abs(ya) + float(np.abs(y_resid).max()), 1)
df.to_csv(OUT / "C117_pass1.csv", index=False, encoding="utf-8")

K = 6
ov = cv2.resize(im[PLOT_TOP - 4:XAXIS_Y + 14, 0:PLOT_RIGHT + 6], None, fx=K, fy=K,
                interpolation=cv2.INTER_CUBIC)


def to_ov(x, y):
    return int(round(x * K)), int(round((y - PLOT_TOP + 4) * K))


for yt in y_ticks:
    cv2.line(ov, to_ov(AXIS_X - 6, yt), to_ov(AXIS_X - 3, yt), (255, 0, 255), 2)
for xb in x_bounds:
    cv2.line(ov, to_ov(xb, XAXIS_Y + 4), to_ov(xb, XAXIS_Y + 7), (255, 0, 255), 2)
for rec in records:
    p = to_ov(rec["x_px"], rec["y_px"])
    cv2.circle(ov, p, 4 * K, (0, 200, 0), 2)
    cv2.drawMarker(ov, p, (0, 255, 255), cv2.MARKER_CROSS, 2 * K, 2)
    side = SIDE[rec["time_value"]] or 0
    if rec["err_value_original"] is not None:
        ey = rec["y_px"] + side * rec["err_value_original"] / abs(ya)
        q = to_ov(rec["x_px"] + 2.5, ey)
        cv2.line(ov, (q[0], p[1]), q, (255, 120, 0), 2)
cv2.imwrite(str(OUT / "C117_pass1_overlay.png"), ov)

print("y ticks px:", [round(t, 2) for t in y_ticks], "spacing:", np.round(np.diff(y_ticks), 2))
print(f"y = {ya:.4f} * px + {yb:.2f}; {1 / abs(ya):.4f} px per pmol/g/h; max resid {np.abs(y_resid).max():.2f}")
print("raw x ticks:", raw_bounds)
print(f"x boundary = {ka:.3f} * index + {kb:.2f}; max resid {np.abs(x_resid).max():.2f} px")
print(df[["time_value", "x_px", "y_px", "value_original", "ethylene_uL_kg_h", "err_value_original", "notes"]].to_string())
