"""Digitise Wang S et al. (2014) J Exp Bot 65:3005, Fig 5B: 'AC' (wild-type Ailsa Craig, black diamonds)
ethylene emission of fruit harvested at breaker (BR) and held at room temperature, BR ... BR+15.

Input : data/experimental/ailsa_craig/source_figures/WAN14/exbotj_eru137_f0005.jpg (760x1071, PMC OA)
Output: data/experimental/ailsa_craig/digitised/WAN14.csv, WAN14_overlay.png

Unit decision: the axis is printed "Ethylene emission (ml kg-1 hr-1)" and the text says "6ml kg-1 h-1".
Methods: "Measurements were performed as described by Vrebalov et al. (2009)", whose unit is nl g-1 h-1
(= uL kg-1 h-1).  6 mL kg-1 h-1 of ethylene would be ~1000x any reported tomato climacteric rate (AC
peaks 5-16 uL kg-1 h-1 in other sources), whereas 6 uL kg-1 h-1 is typical.  The "m" is therefore read
as a mislabelled micro sign: original value taken as uL kg-1 h-1, conversion x1 (stated as an assumption).

Method
  * y axis: inward tick marks right of the axis line found automatically (0..9) + least-squares fit.
  * x: category tick marks on the x axis; category centre = midpoint between ticks (first category:
    axis line to first tick).
  * AC values: pass A = diamond centre from the horizontal dark-run width profile (row of maximum width
    around a manual seed; x = run midpoint).  pass B = intersection of straight-line fits to the black
    AC line on the neighbouring segments, evaluated at the category centre.  BR+12 (diamond partly
    covered by the grey RNAi-36 square) and BR+15 (diamond fully covered) use pass B as the value.
  * Error bars (type not stated; n = 3 biological x 3 technical): cap rows found by tracing the whisker
    up/down the marker column; half-length = (bottom - top)/2.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import hashlib
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
SRC = ROOT / "data/experimental/ailsa_craig/source_figures/WAN14/exbotj_eru137_f0005.jpg"
OUT_DIR = ROOT / "data/experimental/ailsa_craig/digitised"
CSV_OUT = OUT_DIR / "WAN14.csv"
PNG_OUT = OUT_DIR / "WAN14_overlay.png"

img = cv2.imread(str(SRC))
assert img is not None and img.shape[:2] == (1071, 760), img.shape
gray = img.mean(axis=2)


def groups(idx, gap=1):
    out, cur = [], [idx[0]]
    for v in idx[1:]:
        if v - cur[-1] <= gap:
            cur.append(v)
        else:
            out.append(cur); cur = [v]
    out.append(cur)
    return out


# ---- axes
col_dark = [(x, int((gray[270:550, x] < 100).sum())) for x in range(65, 90)]
AXX = max(col_dark, key=lambda t: t[1])[0]
row_dark = [(y, int((gray[y, 100:700] < 100).sum())) for y in range(540, 570)]
AXY = max(row_dark, key=lambda t: t[1])[0]
# refine axis row centre (line may be 2 px)
rows_ax = [y for y, n in row_dark if n > 0.8 * max(n for _, n in row_dark)]
AXYc = float(np.mean(rows_ax))
tick_rows = [y for y in range(265, int(AXYc) - 4) if (gray[y, AXX + 2:AXX + 7] < 120).sum() >= 4]
yt = [float(np.mean(g)) for g in groups(tick_rows)]
print("axis x", AXX, "axis rows", rows_ax, "ticks", yt)
yt_val = list(range(9, 9 - len(yt), -1))
cal_px = yt + [AXYc]
cal_val = yt_val + [0]
ky, cy = np.polyfit(cal_px, cal_val, 1)
yres = np.array(cal_val) - (ky * np.array(cal_px) + cy)
PXU = -1 / ky


def val(py):
    return ky * py + cy


above = int(rows_ax[0]) - 4      # inward ticks sit just above the axis line
xt = [x for x in range(AXX + 10, 750) if (gray[above:above + 3, x] < 120).sum() >= 3]
xt = [float(np.mean(g)) for g in groups(xt) if len(g) <= 3]   # markers on the axis are wider than ticks
print("x ticks", xt)
edges = [float(AXX)] + xt
xc = [(edges[i] + edges[i + 1]) / 2 for i in range(6)]
STAGES = ["BR", "BR+3", "BR+6", "BR+9", "BR+12", "BR+15"]
DAYS = [0, 3, 6, 9, 12, 15]

# ---- markers (pass A)
SEEDS = [(128, 506), (233, 366), (338, 427), (443, 477), (548, 530), (653, 539)]
dark = gray < 110


def run_width(y, x):
    if not dark[y, x]:
        return 0, x, x
    l = x
    while l > 0 and dark[y, l - 1]:
        l -= 1
    r = x
    while r < dark.shape[1] - 1 and dark[y, r + 1]:
        r += 1
    return r - l + 1, l, r


passA = []
for i, (sx, sy) in enumerate(SEEDS):
    if i >= 4:
        passA.append(None)
        continue
    best = []
    for y in range(sy - 8, sy + 9):
        w, l, r = run_width(y, sx)
        best.append((w, y, (l + r) / 2))
    wmax = max(b[0] for b in best)
    sel = [b for b in best if b[0] >= wmax - 1]
    passA.append((float(np.mean([b[2] for b in sel])), float(np.mean([b[1] for b in sel])), wmax))

# ---- line segments (pass B)
dark80 = gray < 90


def line_centre(x, yguess, half=5):
    ys = np.arange(int(yguess) - half, int(yguess) + half + 1)
    w = dark80[ys, x].astype(float)
    if w.sum() == 0:
        return None
    return float((ys * w).sum() / w.sum())


seg = []
for i in range(5):
    (x0, y0), (x1, y1) = SEEDS[i], SEEDS[i + 1]
    pts = []
    for x in range(int(x0 + 12), int(x1 - 12)):
        yg = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        c = line_centre(x, yg)
        if c is not None and abs(c - yg) < 4:
            pts.append((x, c))
    if i == 4:      # last segment: stop before the grey square at BR+15 hides the line
        pts = [p for p in pts if p[0] < 640]
    p = np.polyfit([a for a, _ in pts], [b for _, b in pts], 1)
    seg.append((p, len(pts)))

passB = []
for i, x in enumerate(xc):
    ests = []
    if i > 0:
        ests.append(np.polyval(seg[i - 1][0], x))
    if i < 5:
        ests.append(np.polyval(seg[i][0], x))
    passB.append(float(np.mean(ests)))

# ---- error bars


def whisker(xm, ym, direction, limit=90):
    """Trace the dark column outward from inside the marker; the cap is the outermost row (within
    3 rows of the trace end) whose dark run through the column is >= 8 px wide."""
    x = int(round(xm))
    y = int(round(ym)) + direction * 5
    last = None; gap = 0
    for k in range(limit):
        yy = y + direction * k
        if (gray[yy, x - 1:x + 2] < 120).any():
            last = yy; gap = 0
        else:
            gap += 1
            if gap > 2:
                break
    if last is None:
        return None
    for yy in [last - direction * k for k in range(0, 4)]:
        if run_width(yy, x)[0] >= 8:
            return yy
    return None

res = []
for i, st in enumerate(STAGES):
    if passA[i] is not None:
        xa, ya, wmax = passA[i]
        top = whisker(xa, ya, -1); bot = whisker(xa, ya, +1)
    else:
        xa, ya, wmax = xc[i], passB[i], None
        top = bot = None
    yb = passB[i]
    res.append(dict(stage=st, day=DAYS[i], xa=xa, ya=ya, yb=yb, xc=xc[i], wmax=wmax, top=top, bot=bot))

print("y fit v=%.5f*py+%.3f (%.2f px/unit) max resid %.3f" % (ky, cy, PXU, abs(yres).max()))
print("x centres", [round(v, 1) for v in xc])
for r in res:
    print(r['stage'], "A(%.1f,%.1f)->%.3f B %.1f->%.3f w=%s bar %s-%s" % (
        r['xa'], r['ya'], val(r['ya']), r['yb'], val(r['yb']), r['wmax'], r['top'], r['bot']))

# ---------------------------------------------------------------- CSV
DATASET = "WAN14-F5B-AC"
SERIES = "AC"
COLS = ["Fruit", "Time (days)", "Ethylene (\u00b5L/kg/h)", "Temp (\u00b0C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
BASE = ("Untransformed AC (comparator to FUL1/FUL2 RNAi and rin, all in the AC background); glasshouse, natural "
        "daylight, 60-75% RH, ambient temperature (>20 C); flowers tagged at full bloom, BR ~38 DPA. BR fruits of "
        "similar size harvested and kept 16 d at room temperature (no value) in containers sealed 4 h and open 20 h "
        "each day; ethylene sampled from the sealed headspace by syringe (method of Vrebalov et al. 2009); each "
        "biological replicate = 3 fruits in one container; 3 biological x 3 technical replicates; same fruit "
        "re-measured (repeated measures). Error-bar type not stated. Axis printed 'ml kg-1 hr-1' (text '6ml kg-1 h-1'): "
        "read as uL kg-1 h-1 (mislabelled micro sign; mL would be ~1000x any tomato rate; method follows Vrebalov 2009 "
        "in nl/g/h). Daily 4 h sealing can expose fruit to their own accumulated ethylene.")
rows = []
for r in res:
    st, d = r['stage'], r['day']
    vA, vB = val(r['ya']), val(r['yb'])
    hidden = r['wmax'] is None
    tol = max(abs(vA - vB), 1.5 / PXU) if not hidden else 3.0 / PXU
    se = None
    if r['top'] is not None and r['bot'] is not None:
        se = (r['bot'] - r['top']) / 2 / PXU
    note = BASE + " Stage: %s." % st
    if st == "BR+12":
        note += " AC diamond mostly covered by the grey RNAi-36 square; value from the AC line (segment intersection); error bar not readable."
    if st == "BR+15":
        note += " AC diamond fully covered by the grey RNAi-36 square; value from extrapolating the visible BR+12->BR+15 AC line to the category centre; error bar not readable."
    if st in ("BR", "BR+9"):
        note += " Error-bar caps lie just outside the diamond tips; half-length approximate (~marker half-height)."
    mid = "ECLN-" + hashlib.sha1(f"{DATASET}|{d:g}|{SERIES}".encode()).hexdigest()[:12]
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT",
        "Time (days)": f"{d:g}",
        "Ethylene (\u00b5L/kg/h)": f"{max(vA, 0):.2f}",
        "Temp (\u00b0C)": "",
        "Std Dev": "" if se is None else f"{se:.2f}",
        "Reference": "Wang et al. (2014) - Fig 5B AC",
        "Image Available?": "No",
        "Time Origin": "Days after harvest at breaker (BR, ~38 DPA)",
        "Experiment": "Wang 2014 | Ailsa Craig WT | detached BR, room temperature, daily 4 h sealed / 20 h open | room temp (no value) | Fig 5B",
        "Notes": note,
        "Hue Angle": "",
        "Dataset ID": DATASET,
        "Measurement ID": mid,
        "Image Match": "Representative only" if st == "BR+6" else "None",
        "Image QC": ("Fig 5C photo of one WT fruit at BR+6 (uncalibrated, no colour card); not analysed"
                     if st == "BR+6" else "No photo for this day"),
        "Image Source": "",
        "Source URL": "https://doi.org/10.1093/jxb/eru137",
        "Figure": "Fig 5B",
        "Original value": f"{vA:.3f}",
        "Original units": "Ethylene emission (ml kg-1 hr-1) [sic]",
        "Conversion": "x1, assuming printed 'ml' = uL (uL kg-1 h-1); see Notes",
        "Error type": "error bars, type not stated (3 biological x 3 technical replicates)" + ("" if se is not None else "; bar not readable"),
        "n": "3 (biological, 3 fruits each)",
        "Colour metric": "",
        "Colour value": "",
        "Extraction method": ("Manual pixel digitisation: AC line segment-fit intersection (marker hidden)" if hidden else
                              "Manual pixel digitisation: diamond centre from dark-run width profile (pass A) vs line segment intersection (pass B); caps by whisker tracing"),
        "Extraction tolerance": f"{tol:.2f}",
        "Lab group": "Ye Zhibiao / Zhang Junhong lab, Huazhong Agricultural University, Wuhan",
        "Applicability": ("Support - detached BR fruit followed 15 d, 6 points (no pre-climacteric phase), but room temperature "
                          "with no value, daily 4 h sealing, unit mislabelled (uL assumed), error type unstated"),
    })
with open(CSV_OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
print("wrote", CSV_OUT)
for rr in rows:
    print(rr["Time (days)"], rr["Ethylene (\u00b5L/kg/h)"], rr["Std Dev"], rr["Extraction tolerance"])

# ---------------------------------------------------------------- overlay (panel B, 3x)
x0, y0, x1, y1 = 40, 250, 720, 600
S = 3
ov = cv2.resize(img[y0:y1, x0:x1], None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)


def P(x, y):
    return (int(round((x - x0) * S)), int(round((y - y0) * S)))


for py in cal_px:
    cv2.line(ov, P(AXX - 8, py), P(AXX, py), (255, 0, 255), 2)
for px in edges:
    cv2.line(ov, P(px, AXYc + 3), P(px, AXYc + 10), (255, 0, 255), 2)
for r in res:
    cv2.drawMarker(ov, P(r['xa'], r['ya']), (0, 0, 255), cv2.MARKER_CROSS, 24, 2)
    cv2.drawMarker(ov, P(r['xc'], r['yb']), (0, 160, 0), cv2.MARKER_TILTED_CROSS, 16, 2)
    if r['top'] is not None and r['bot'] is not None:
        cv2.line(ov, P(r['xa'] + 9, r['top']), P(r['xa'] + 9, r['bot']), (0, 140, 255), 3)
    cv2.putText(ov, "%s: %.2f" % (r['stage'], val(r['ya'])), (P(r['xa'], r['ya'])[0] + 14, P(r['xa'], r['ya'])[1] - 22),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 200), 2, cv2.LINE_AA)
for (p, n) in seg:
    xa_, xb_ = 100, 700
    cv2.line(ov, P(xa_, np.polyval(p, xa_)), P(xb_, np.polyval(p, xb_)), (255, 200, 0), 1)
cv2.putText(ov, "red + = value (pass A / line at hidden points), green x = pass B, orange = error bar, cyan = AC segment fits",
            (10, ov.shape[0] - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(PNG_OUT), ov)
print("wrote", PNG_OUT)
