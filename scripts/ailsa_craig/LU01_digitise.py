"""Digitise Lu et al. (2001) Plant Cell 13:1819, Fig 6: WT ('untransformed control')
Ailsa Craig ethylene, days 1-11 after breaker (open squares, 'WT mean').

Source image (read-only input): data/experimental/ailsa_craig/source_figures/LU01/01-0069f6.jpg
(PMC139129, 470 x 447 px greyscale JPEG).

Method
  * Axis calibration from tick marks found in the image (dark pixels < 215 on the column
    just left of the y axis and on the row just below the x axis).  The y axis is linear
    0-9 nL g-1 h-1; the x axis is an Excel category axis (12 tick marks bound 11 categories,
    the data sit midway between ticks).
  * Pass A (automatic): normalised cross-correlation with a synthetic 12 x 12 hollow-square
    template in each category column (only where the open square is unoccluded).
  * Pass B (manual pixel picking): outer border rows/columns of each open square read from
    pixel dumps; centre = midpoint of the two opposite borders.  Where a border is hidden
    under a filled marker of another line (days 4, 5, 6, 7, 9, 11), the visible border is
    used with the measured square size (border-to-border = 9 px, from the unoccluded
    days 1, 3, 8, 10).
  * Reported value = pass B.  Tolerance = max(|A-B|, 2 px) for clean squares, half a marker
    width (5 px) for occluded squares.
Run:  python -I scripts/ailsa_craig/LU01_digitise.py
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv, hashlib, os
import numpy as np
import cv2

ROOT = r"D:\Connor's_Drive\Codex_Editing"
SRC = os.path.join(ROOT, r"data\experimental\ailsa_craig\source_figures\LU01\01-0069f6.jpg")
OUT_DIR = os.path.join(ROOT, r"data\experimental\ailsa_craig\digitised")
OUT_CSV = os.path.join(OUT_DIR, "LU01.csv")
OUT_PNG = os.path.join(OUT_DIR, "LU01_overlay.png")

im = cv2.imread(SRC, cv2.IMREAD_GRAYSCALE)
assert im is not None and im.shape == (447, 470), im.shape
g = im.astype(np.float32)

# ---------------------------------------------------------------- axis calibration
def runs(idx):
    """centres of consecutive index runs"""
    out, cur = [], [idx[0]]
    for i in idx[1:]:
        if i - cur[-1] <= 1: cur.append(i)
        else: out.append(np.mean(cur)); cur = [i]
    out.append(np.mean(cur)); return out

ytick_rows = runs(np.where(im[:, 44] < 215)[0].tolist())           # y ticks left of axis (col 46)
assert len(ytick_rows) == 10, ytick_rows                           # 9,8,...,0
ytick_vals = np.arange(9, -1, -1, dtype=float)
ay, by = np.polyfit(ytick_rows, ytick_vals, 1)                     # value = ay*row + by
resid_y = ytick_vals - (ay * np.array(ytick_rows) + by)
xticks = [c for c in runs(np.where(im[390, 40:] < 215)[0].tolist())]
xticks = [c + 40 for c in xticks if c + 40 >= 45]                  # drop axis-label strokes
assert len(xticks) == 12, xticks
xcent = [(a + b) / 2 for a, b in zip(xticks[:-1], xticks[1:])]     # day 1..11
row2val = lambda r: ay * r + by
print(f"y: value = {ay:.5f}*row + {by:.4f}  (px per unit {1/abs(ay):.3f}; max tick residual {abs(resid_y).max():.4f})")
print("y tick rows", ytick_rows)
print("x tick cols", xticks)

# ---------------------------------------------------------------- pass A: template match
T = np.full((12, 12), 255, np.float32); T[:2, :] = 0; T[-2:, :] = 0; T[:, :2] = 0; T[:, -2:] = 0
R = cv2.matchTemplate(g, T, cv2.TM_CCOEFF_NORMED)

# ---------------------------------------------------------------- pass B: manual borders
# (top border row, bottom border row, left border col, right border col); None = hidden
SIZE = 9  # border-to-border distance of an open square (px), from days 1, 3, 8, 10
MANUAL = {
    1:  (291, 300, 60, 69, "clean"),
    2:  (212, 221, 98.5, 108, "clean"),
    3:  (80, 89, 137, 146, "clean"),
    4:  (82, None, 175, 184, "bottom half hidden under T22 filled circle"),
    5:  (None, 105, 213, 222, "top half hidden under T7 filled diamond"),
    6:  (None, 192, 251, 260, "top border hidden under T7 filled diamond"),
    7:  (247.5, None, 289, 298, "bottom border merges with T22 circle below"),
    8:  (266, 275, 327, 336, "clean"),
    9:  (288.5, None, 365, 375, "lower part hidden under T22/T7 filled markers; right edge visible rows 289-298"),
    10: (275.5, 284.5, 403, 412.5, "clean"),
    11: (291, None, 441, 451, "interior and lower part hidden under T22 circle/T7 diamond; top edge and sharp top-right corner visible, right edge rows 291-301"),
}
rows = []
for day, (top, bot, lef, rig, note) in MANUAL.items():
    if top is not None and bot is not None: yc = (top + bot) / 2
    elif top is not None: yc = top + SIZE / 2
    else: yc = bot - SIZE / 2
    xc = (lef + rig) / 2
    assert abs(xc - xcent[day - 1]) <= 2.0, (day, xc, xcent[day - 1])
    clean = note == "clean"
    # pass A: best template score within +-4 px of the manual centre
    y0, x0 = int(round(yc - 5.5)), int(round(xc - 5.5))
    win = R[y0 - 4:y0 + 5, x0 - 3:x0 + 4]
    iy, ix = np.unravel_index(np.argmax(win), win.shape)
    yA, score = y0 - 4 + iy + 5.5, float(win.max())
    vB, vA = row2val(yc), row2val(yA)
    if clean:
        tol = max(abs(vA - vB), 2 * abs(ay))
    else:
        tol = 5 * abs(ay)
    rows.append(dict(day=day, row=yc, col=xc, val=vB, passA=vA, score=score, tol=tol, note=note, clean=clean))
    print(f"day {day:2d}: centre ({xc:6.1f},{yc:6.2f})  B={vB:5.2f}  A={vA:5.2f} (ncc {score:.2f})  tol {tol:.3f}  {note}")

# ---------------------------------------------------------------- CSV
DID = "LU01-F6-WT"
URL = "https://doi.org/10.1105/TPC.010069"
REF = "Lu et al. (2001) — Fig 6 WT mean"
EXP = "Lu 2001 | Ailsa Craig WT | untransformed control, daily from breaker (detachment/holding not stated) | assay 25 C, holding temp not stated | Fig 6"
BASE_NOTE = ("AC (L. esculentum cv Ailsa Craig) grown under glass, min 22 C day / 18 C night, 16 h light (Nottingham). "
             "'Untransformed control wild-type' plants grown alongside antisense LeRab11 transformants; may include "
             "untransformed tissue-culture regenerants (Table 1 WT1-3), not stated which. Fruit followed daily from "
             "start of colour change (breaker = first visible colour change); paper does not say whether fruit were "
             "detached at breaker or picked from the vine each day, nor the holding temperature. Assay: whole fruit "
             "sealed 1 h at 25 C, 1 mL headspace, GC (method cited to Picton et al. 1993); container volume and fruit "
             "mass not given. Mean of 4 fruit, no error bars. Temp column left blank: 25 C is the assay temperature only.")
header = ["Fruit", "Time (days)", "Ethylene (µL/kg/h)", "Temp (°C)", "Std Dev", "Reference", "Image Available?",
          "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID", "Measurement ID", "Image Match", "Image QC",
          "Image Source", "Source URL", "Figure", "Original value", "Original units", "Conversion", "Error type", "n",
          "Colour metric", "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
os.makedirs(OUT_DIR, exist_ok=True)
with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(header)
    for r in rows:
        t = str(r["day"])
        mid = "ECLN-" + hashlib.sha1(f"{DID}|{t}|WT".encode()).hexdigest()[:12]
        extra = "" if r["clean"] else f" Point flag: open square partly hidden ({r['note']}); centre from visible borders."
        w.writerow(["Tomato Ailsa Craig WT", t, f"{r['val']:.2f}", "", "", REF, "No", "Days after breaker (on-plant/off-plant not stated)",
                    EXP, BASE_NOTE + extra, "", DID, mid, "None",
                    "No calibrated photos; Fig 3L photo is transformant vs WT at 30 d after picking", "",
                    URL, "Fig 6", f"{r['val']:.2f}", "Ethylene (nL.g-1.hr-1)", "x1 (nL g-1 h-1 = uL kg-1 h-1)",
                    "none (mean of 4 fruit; no error bars)", 4, "", "",
                    "Manual pixel digitisation (border picks; NCC template check)" if r["clean"] else
                    "Manual pixel digitisation (visible borders of partly hidden marker)",
                    f"{r['tol']:.2f}", "Lycett/Tucker lab, University of Nottingham (Sutton Bonington)",
                    "Support - WT daily curve B+1..B+11 with rise, peak (B+3/4) and decline; shape check only: "
                    "detachment and holding temperature not stated, no pre-breaker baseline, n=4, no error bars"])
print("wrote", OUT_CSV)

# ---------------------------------------------------------------- overlay
K = 3
ov = cv2.resize(cv2.cvtColor(im, cv2.COLOR_GRAY2BGR), None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC)
for r0, v in zip(ytick_rows, ytick_vals):  # calibration check marks
    cv2.line(ov, (int(30 * K), int(r0 * K)), (int(46 * K), int(r0 * K)), (0, 160, 0), 1)
for c in xcent:
    cv2.line(ov, (int(c * K), int(392 * K)), (int(c * K), int(398 * K)), (0, 160, 0), 2)
pts = []
for r in rows:
    X, Y = int(round(r["col"] * K)), int(round(r["row"] * K))
    pts.append((X, Y))
    col = (0, 0, 255) if r["clean"] else (0, 140, 255)
    half = int(round(SIZE / 2 * K))
    cv2.rectangle(ov, (X - half, Y - half), (X + half, Y + half), col, 1)
    cv2.drawMarker(ov, (X, Y), col, cv2.MARKER_CROSS, 10, 2)
    cv2.putText(ov, f"{r['val']:.2f}", (X + 16, Y - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.5, col, 1, cv2.LINE_AA)
cv2.polylines(ov, [np.array(pts, np.int32)], False, (255, 0, 0), 1, cv2.LINE_AA)
ov = cv2.copyMakeBorder(ov, 0, 30, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
cv2.putText(ov, "LU01 Fig 6 WT: red = clean marker, orange = partly hidden (borders used); green = calibration ticks",
            (10, ov.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 200), 1, cv2.LINE_AA)
cv2.imwrite(OUT_PNG, ov)
print("wrote", OUT_PNG)
