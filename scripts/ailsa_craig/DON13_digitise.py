"""Digitise Dong et al. (2013) Plant Physiol 163:1026, Fig 5: wild-type Ailsa Craig (AC++)
ethylene production at on-vine ripening stages B, B+3, B+7, B+14 (filled squares).

Input : data/experimental/ailsa_craig/source_figures/DON13/pp_224436_f5.jpg (757x533, PMC CDN;
        the only copy reachable without a bot challenge - the PMC PDF is behind a proof-of-work page)
Output: data/experimental/ailsa_craig/digitised/DON13.csv
        data/experimental/ailsa_craig/digitised/DON13_overlay.png

Method (EXTRACTION_SPEC.md):
  * Y axis: 9 inward tick marks (0-40 by 5) on the left frame located automatically
    (dark-pixel row profile of the 5 px strip right of the frame), least-squares linear fit.
  * X axis: categorical (B, B+3, B+7, B+14) - the 4 inward ticks on the bottom frame give the
    category centres; the CSV uses true days after breaker (0, 3, 7, 14).
  * Marker centres: pass A = extent of the filled square (rows whose dark run through the
    category column is >= 8 px; centre = mid-row, mid-column).  Pass B = darkness-weighted
    centroid inside the square's bounding box.  Tolerance = max(|A-B|, 1.5 px) in data units.
  * Error bars (SE): whisker traced from the square edge to its end cap; cap rows found by a
    >= 6 px wide run.  Only arms that are unambiguously WT are used (see ARMS).
Run: $env:PYTHONDONTWRITEBYTECODE="1"; & "<python312>" -I scripts/ailsa_craig/DON13_digitise.py
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import hashlib
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
AC = ROOT / "data/experimental/ailsa_craig"
SRC = AC / "source_figures/DON13/pp_224436_f5.jpg"
CSV_OUT = AC / "digitised/DON13.csv"
PNG_OUT = AC / "digitised/DON13_overlay.png"

img = cv2.imread(str(SRC), cv2.IMREAD_GRAYSCALE)
assert img is not None and img.shape == (533, 757), None if img is None else img.shape
G = img.astype(float)
LEFT_X, BOTTOM_Y = 89.5, 495.5          # frame lines (2 px: cols 89-90, rows 495-496)


def groups(idx):
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > 1:
            out.append(cur); cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    return out


# ---------------------------------------------------------------- calibration
prof = (img[5:494, 92:97] < 128).sum(1)
ytick_px = [float(np.average(np.array(g) + 5, weights=prof[g])) for g in groups([i for i, v in enumerate(prof) if v >= 3])]
assert len(ytick_px) == 9, ytick_px
ytick_val = [40, 35, 30, 25, 20, 15, 10, 5, 0]           # top to bottom
ky, cy = np.polyfit(ytick_px, ytick_val, 1)
y_res = np.array(ytick_val) - (ky * np.array(ytick_px) + cy)
PX_PER_UNIT = -1 / ky

xprof = (img[488:493, 91:751] < 128).sum(0)
xtick_px = [float(np.average(np.array(g) + 91, weights=xprof[g])) for g in groups([i for i, v in enumerate(xprof) if v >= 3])]
assert len(xtick_px) == 4, xtick_px
STAGES = [("B", 0), ("B+3", 3), ("B+7", 7), ("B+14", 14)]


def yval(py):
    return ky * py + cy


# ---------------------------------------------------------------- markers
def run(y, xc, thr):
    row = img[y]
    if row[xc] >= thr:
        return 0, xc, xc
    l = r = xc
    while l > 0 and row[l - 1] < thr:
        l -= 1
    while r < len(row) - 1 and row[r + 1] < thr:
        r += 1
    return r - l + 1, l, r


def square(xc, yseed, minw=8, thr=128, search=8):
    ys = [y for y in range(yseed - search, yseed + search + 1) if run(y, xc, thr)[0] >= minw]
    gs = groups(ys)
    g = min(gs, key=lambda g: min(abs(y - yseed) for y in g))
    lr = [run(y, xc, thr)[1:] for y in g]
    # rows where a connecting line joins the square widen the run; use the median extent
    l = float(np.median([a for a, b in lr])); r = float(np.median([b for a, b in lr]))
    ya = (g[0] + g[-1]) / 2.0
    xa = (l + r) / 2.0
    # pass B: darkness-weighted centroid in the box
    y0, y1, x0, x1 = g[0], g[-1], int(l), int(r)
    w = 255 - G[y0:y1 + 1, x0:x1 + 1]
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    yb = float((w * yy).sum() / w.sum()); xb = float((w * xx).sum() / w.sum())
    return dict(ya=ya, xa=xa, yb=yb, xb=xb, top=g[0], bot=g[-1], l=l, r=r)


def cap(xc, y_edge, direction, thr=200, minw=6):
    y, last = y_edge, None
    for _ in range(300):
        y += direction
        if img[y, xc - 1:xc + 2].min() < thr:
            last = y
        else:
            break
    if last is None:
        return None
    rows = [yy for yy in range(last - 2, last + 3) if run(yy, xc, thr)[0] >= minw]
    if not rows:
        return None
    w = [float((255 - G[yy, xc - 4:xc + 5]).sum()) for yy in rows]
    return float(np.average(rows, weights=w))


# seed rows picked on 4x zoom crops; ARMS = which whisker arms are unambiguously WT
SEEDS = {"B": 413, "B+3": 349, "B+7": 395, "B+14": 428}
ARMS = {
    "B": ("down",),       # two caps sit just above the square (WT upper + another series' lower cap)
    "B+3": ("up", "down"),
    "B+7": ("down",),     # upper whisker runs into the RNAi markers/bars
    "B+14": ("down",),    # several caps of RNAi series directly above
}
results = []
for (stage, day), xt in zip(STAGES, xtick_px):
    xc = int(round(xt))
    sq = square(xc, SEEDS[stage])
    xc2 = int(round(sq["xa"]))
    up = cap(xc2, sq["top"], -1)
    dn = cap(xc2, sq["bot"], +1)
    arms = []
    if "up" in ARMS[stage] and up is not None:
        arms.append(sq["ya"] - up)
    if "down" in ARMS[stage] and dn is not None:
        arms.append(dn - sq["ya"])
    se = float(np.mean(arms)) / PX_PER_UNIT if arms else None
    tol = max(abs(sq["ya"] - sq["yb"]), 1.5) / PX_PER_UNIT
    results.append(dict(stage=stage, day=day, xt=xt, **sq, up=up, dn=dn, se=se, tol=tol,
                        val=yval(sq["ya"]), valb=yval(sq["yb"])))

print("Y fit value = %.6f*py + %.4f (%.3f px/unit), max tick residual %.4f" % (ky, cy, PX_PER_UNIT, abs(y_res).max()))
print("Y ticks px", [round(v, 2) for v in ytick_px])
print("X category ticks px", [round(v, 2) for v in xtick_px])
for r in results:
    print("%-5s x=%.1f/%.1f  A y=%.2f val=%.3f  B y=%.2f val=%.3f  rows %d-%d  up=%s dn=%s  SE=%s tol=%.3f" % (
        r["stage"], r["xt"], r["xa"], r["ya"], r["val"], r["yb"], r["valb"], r["top"], r["bot"],
        None if r["up"] is None else round(r["up"], 2), None if r["dn"] is None else round(r["dn"], 2),
        None if r["se"] is None else round(r["se"], 3), r["tol"]))

# ---------------------------------------------------------------- CSV
DATASET, SERIES = "DON13-F5-WT", "WT"
COLS = ["Fruit", "Time (days)", "Ethylene (µL/kg/h)", "Temp (°C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
BASE = ("AC++ (near-isogenic Ailsa Craig line, the transformation background) as WT; greenhouse 16 h/8 h, "
        "25/18 C day/night, 80% RH, 250 umol m-2 s-1; MG = 35 DPA, B = 38 DPA (Table I: WT anthesis to breaker "
        "~38 d). Fruit ripened ON THE VINE and were picked at each stage (different fruit per stage, destructive). "
        "Assay: fruit held in open 100 mL jars 3 h (wound ethylene), then sealed 24 h at 'room temperature' "
        "(not stated), 1 mL headspace, HP 5890 GC-FID, normalised to fruit weight (legend says 'air-tight vials'). "
        "Long sealed incubation (24 h in 100 mL) lets headspace ethylene and CO2 accumulate. Means of at least "
        "three individual fruits, +/- SE. Categorical x axis (equal spacing for unequal days); CSV uses true days. "
        "Colour: photos and total carotenoids (A450) at 38/42 DPA on other fruit, not hue.")
STAGE_NOTE = {
    "B": "SE from the lower whisker only (two caps directly above the square; the WT one cannot be told apart).",
    "B+3": "SE = mean of upper and lower whisker (both caps clear).",
    "B+7": "SE from the lower whisker only (upper whisker runs into RNAi markers/bars).",
    "B+14": "SE from the lower whisker only (RNAi caps directly above).",
}
rows = []
for r in results:
    t = float(r["day"])
    mid = "ECLN-" + hashlib.sha1(f"{DATASET}|{t:g}|{SERIES}".encode()).hexdigest()[:12]
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT",
        "Time (days)": f"{t:g}",
        "Ethylene (µL/kg/h)": f"{r['val']:.2f}",
        "Temp (°C)": "",
        "Std Dev": "" if r["se"] is None else f"{r['se']:.2f}",
        "Reference": "Dong et al. (2013) — Fig 5 WT",
        "Image Available?": "No",
        "Time Origin": "Days after breaker (on-vine)",
        "Experiment": "Dong 2013 | Ailsa Craig WT (AC++) | on-vine ripening, harvested at each stage; 24 h sealed jar at room temp | greenhouse 25/18 C | Fig 5",
        "Notes": BASE + f" Stage: {r['stage']}. Temp blank: greenhouse 25/18 C day/night, assay room temperature unstated. " + STAGE_NOTE[r["stage"]],
        "Hue Angle": "",
        "Dataset ID": DATASET,
        "Measurement ID": mid,
        "Image Match": "None",
        "Image QC": "No calibrated photos; Fig 2B fruit photos are other fruit",
        "Image Source": "",
        "Source URL": "https://doi.org/10.1104/pp.113.224436",
        "Figure": "Fig 5",
        "Original value": f"{r['val']:.3f}",
        "Original units": "Ethylene (nl g-1 h-1)",
        "Conversion": "x1 (nl g-1 h-1 = µL kg-1 h-1)",
        "Error type": "SE, n>=3 fruit",
        "n": ">=3",
        "Colour metric": "",
        "Colour value": "",
        "Extraction method": "Manual pixel digitisation (seeded) + filled-square extent; caps by whisker tracing",
        "Extraction tolerance": f"{r['tol']:.2f}",
        "Lab group": "Chen Guoping / Hu Zongli lab, Chongqing University",
        "Applicability": "Support (stage series) - on-vine B..B+14 harvests, 4 points, 24 h sealed assay at unstated room temp; shape check after aligning at breaker only",
    })
with open(CSV_OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader(); w.writerows(rows)
print("wrote", CSV_OUT, len(rows))

# ---------------------------------------------------------------- overlay
S = 2
ov = cv2.resize(cv2.cvtColor(img, cv2.COLOR_GRAY2BGR), None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
for py in ytick_px:
    cv2.line(ov, (int(LEFT_X * S) - 14, int(py * S)), (int(LEFT_X * S) - 2, int(py * S)), (255, 0, 255), 2)
for px in xtick_px:
    cv2.line(ov, (int(px * S), int(BOTTOM_Y * S) + 3), (int(px * S), int(BOTTOM_Y * S) + 16), (255, 0, 255), 2)
for r in results:
    cx, cyy = int(round(r["xa"] * S)), int(round(r["ya"] * S))
    cv2.rectangle(ov, (int(r["l"] * S) - 2, int(r["top"] * S) - 2), (int(r["r"] * S) + 3, int(r["bot"] * S) + 3), (0, 0, 255), 1)
    cv2.drawMarker(ov, (cx, cyy), (0, 0, 255), cv2.MARKER_CROSS, 10, 1)
    cv2.drawMarker(ov, (int(r["xb"] * S), int(r["yb"] * S)), (0, 160, 0), cv2.MARKER_TILTED_CROSS, 10, 1)
    if r["se"] is not None:
        h = r["se"] * PX_PER_UNIT * S; x = cx + 22
        for yy in (cyy - h, cyy + h):
            cv2.line(ov, (x - 6, int(yy)), (x + 6, int(yy)), (0, 140, 255), 2)
        cv2.line(ov, (x, int(cyy - h)), (x, int(cyy + h)), (0, 140, 255), 2)
    cv2.putText(ov, "%s: %.2f" % (r["stage"], r["val"]), (cx + 30, cyy + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 200), 2, cv2.LINE_AA)
cv2.putText(ov, "red = WT square (pass A), green x = pass B, orange = SE used, magenta = calibration ticks",
            (10, ov.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(PNG_OUT), ov)
print("wrote", PNG_OUT)
