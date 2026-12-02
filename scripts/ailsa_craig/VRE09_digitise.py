"""Digitise Vrebalov et al. (2009) Plant Cell 21:3041, Fig 6A: 'WT' (wild-type Ailsa Craig, red bars)
ethylene production at 3, 7 and 14 days after breaker (x labels printed 'BB+3', 'BB+7', 'BB+14').

Input : data/experimental/ailsa_craig/source_figures/VRE09/tpc2103041f06.jpg (558x697, PMC/NCBI CDN;
        panel A occupies only ~200x100 px, so the resolution is ~10.3 px per nl/g/h)
Output: data/experimental/ailsa_craig/digitised/VRE09.csv, VRE09_overlay.png

Method
  * y axis: faint grey tick marks at x = 35 for 0..9 (10 ticks, found automatically); linear fit.
  * WT bar top: redness profile (R - G) averaged over the inner bar columns; the top edge is the
    sub-pixel row where redness crosses 50 % between background and bar interior (pass A); pass B =
    first row where >= 50 % of bar columns are red (integer row + 0.5).  Tolerance = max(|A-B|, 1 px).
  * SE bars (light grey whisker, upper arm visible above the bar): topmost contiguous grey row in the
    bar-centre column; SE = top cap - bar top.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import hashlib
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
SRC = ROOT / "data/experimental/ailsa_craig/source_figures/VRE09/tpc2103041f06.jpg"
OUT_DIR = ROOT / "data/experimental/ailsa_craig/digitised"
CSV_OUT = OUT_DIR / "VRE09.csv"
PNG_OUT = OUT_DIR / "VRE09_overlay.png"

img = cv2.imread(str(SRC))
assert img is not None and img.shape[:2] == (697, 558), img.shape
B, G, R = [img[:, :, i].astype(float) for i in range(3)]
gray = img.mean(axis=2)
sat = img.max(axis=2).astype(float) - img.min(axis=2).astype(float)


def groups(idx, gap=1):
    out, cur = [], [idx[0]]
    for v in idx[1:]:
        if v - cur[-1] <= gap:
            cur.append(v)
        else:
            out.append(cur); cur = [v]
    out.append(cur)
    return out


TICKX = 35
tick_rows = [y for y in range(30, 135) if gray[y, TICKX] < 245 and gray[y, TICKX - 1] >= 245]
yt = [float(np.mean(g_)) for g_ in groups(tick_rows)]
assert len(yt) == 10, yt
yv = list(range(9, -1, -1))
ky, cy = np.polyfit(yt, yv, 1)
yres = np.array(yv) - (ky * np.array(yt) + cy)
PXU = -1 / ky


def val(py):
    return ky * py + cy


red = np.clip((R - G - 30) / 80.0, 0, 1)
redcols = [x for x in range(40, 230) if (red[40:128, x] > 0.6).sum() >= 15]
bars = [g_ for g_ in groups(redcols) if len(g_) >= 5]
print("red bar column groups", [(g_[0], g_[-1]) for g_ in bars])
assert len(bars) == 3
STAGES = ["BB+3", "BB+7", "BB+14"]
DAYS = [3, 7, 14]
res = []
for st, d, g_ in zip(STAGES, DAYS, bars):
    L, Rr = g_[0] + 1, g_[-1] - 1
    prof = red[20:132, L:Rr + 1].mean(axis=1)
    ys = np.arange(20, 132)
    inside = np.median(prof[prof > 0.5])
    half = inside / 2
    k = int(np.argmax(prof > half))             # first row above half
    # sub-pixel crossing between k-1 and k
    y0, y1, p0, p1 = ys[k - 1], ys[k], prof[k - 1], prof[k]
    ya = y0 + (half - p0) / (p1 - p0) * (y1 - y0) - 0.5 + 0.5   # crossing position (pixel-centre convention)
    frac = (red[20:132, L:Rr + 1] > 0.5).mean(axis=1)
    yb = ys[int(np.argmax(frac >= 0.5))] - 0.5
    # SE whisker: grey, low saturation, above the bar top in the centre column(s)
    xc = int(round((L + Rr) / 2))
    top = None; gap = 0
    y = int(np.floor(ya)) - 1
    while y > 25:
        greyish = ((gray[y, xc - 1:xc + 2] < 235) & (sat[y, xc - 1:xc + 2] < 40)).any()
        if greyish:
            top = y; gap = 0
        else:
            gap += 1
            if gap > 2:
                break
        y -= 1
    res.append(dict(stage=st, day=d, L=L, R=Rr, xc=xc, ya=ya, yb=yb, top=top))

print("ticks", yt, "fit v=%.5f*py+%.3f (%.2f px/unit) max resid %.3f" % (ky, cy, PXU, abs(yres).max()))
for r in res:
    se = None if r['top'] is None else (r['ya'] - r['top']) / PXU
    r['se'] = se
    print(r['stage'], "cols %d-%d A %.2f->%.3f B %.2f->%.3f cap %s SE %s" % (r['L'], r['R'], r['ya'], val(r['ya']), r['yb'], val(r['yb']), r['top'], None if se is None else round(se, 2)))

# ---------------------------------------------------------------- CSV
DATASET = "VRE09-F6A-WT"
SERIES = "WT"
COLS = ["Fruit", "Time (days)", "Ethylene (\u00b5L/kg/h)", "Temp (\u00b0C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
BASE = ("WT = cv Ailsa Craig (TGRC seed), the background of the TAGL1 RNAi lines (untransformed control, not stated "
        "to be azygous). Plants in Freeville NY field OR greenhouse (16 h 27 C / 8 h 19 C) - which one for Fig 6A is "
        "not stated; fruit tagged at 7-8 DPA, breaker uniformly at 37-38 DPA. Whether fruit were detached at breaker "
        "and held (as for the Fig 6B water-loss series 'over 21 d starting from breaker') or picked at each stage is "
        "not stated. Assay: whole fruit sealed 2 h in airtight jars at 22 C, 1 mL headspace, HP 5890 II GC-FID, "
        "normalised to fruit mass. Legend: SE, minimum of six fruit per sample. X labels printed 'BB+n' (= breaker + n d). "
        "Temp column blank: 22 C is the assay temperature only. Panel A is ~200 px wide (~10 px per nl/g/h).")
rows = []
for r in res:
    vA, vB = val(r['ya']), val(r['yb'])
    tol = max(abs(vA - vB), 1.0 / PXU)
    mid = "ECLN-" + hashlib.sha1(f"{DATASET}|{r['day']:g}|{SERIES}".encode()).hexdigest()[:12]
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT",
        "Time (days)": f"{r['day']:g}",
        "Ethylene (\u00b5L/kg/h)": f"{vA:.2f}",
        "Temp (\u00b0C)": "",
        "Std Dev": "" if r['se'] is None else f"{r['se']:.2f}",
        "Reference": "Vrebalov et al. (2009) - Fig 6A WT",
        "Image Available?": "No",
        "Time Origin": "Days after breaker (detached or on-vine not stated)",
        "Experiment": "Vrebalov 2009 | Ailsa Craig WT | control for TAGL1 RNAi, days after breaker | assay 22 C, 2 h jar | Fig 6A",
        "Notes": BASE + " Stage: %s. SE from the upper whisker arm (lower arm inside the bar)." % r['stage'],
        "Hue Angle": "",
        "Dataset ID": DATASET,
        "Measurement ID": mid,
        "Image Match": "None",
        "Image QC": "Fig 6C photo is at 30 d after breaker (no ethylene point); not analysed",
        "Image Source": "",
        "Source URL": "https://doi.org/10.1105/tpc.109.066936",
        "Figure": "Fig 6A",
        "Original value": f"{vA:.3f}",
        "Original units": "Ethylene measurements in nl/g/hr",
        "Conversion": "x1 (nl g-1 h-1 = uL kg-1 h-1)",
        "Error type": "SE, n>=6 fruit",
        "n": ">=6",
        "Colour metric": "",
        "Colour value": "",
        "Extraction method": "Manual pixel digitisation: sub-pixel half-max of the bar redness profile (pass A) vs first >=50 % red row (pass B); SE from upper whisker cap",
        "Extraction tolerance": f"{tol:.2f}",
        "Lab group": "Giovannoni lab, Boyce Thompson Institute / USDA-ARS, Cornell (with Irish lab, Yale)",
        "Applicability": ("Support (stage series) - 3 points (Br+3, +7, +14) with SE n>=6 at 22 C assay; detachment and "
                          "holding conditions not stated, no pre-climacteric or breaker point; peak/decline shape check only"),
    })
with open(CSV_OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
print("wrote", CSV_OUT)
for rr in rows:
    print(rr["Time (days)"], rr["Ethylene (\u00b5L/kg/h)"], rr["Std Dev"], rr["Extraction tolerance"])

S = 5
x0, y0, x1, y1 = 0, 15, 250, 140
ov = cv2.resize(img[y0:y1, x0:x1], None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)


def P(x, y):
    return (int(round((x - x0) * S)), int(round((y - y0) * S)))


for py in yt:
    cv2.line(ov, P(TICKX - 6, py), P(TICKX, py), (255, 0, 255), 2)
for r in res:
    cv2.line(ov, P(r['L'] - 2, r['ya']), P(r['R'] + 2, r['ya']), (0, 0, 255), 2)
    cv2.drawMarker(ov, P(r['xc'], r['yb']), (0, 160, 0), cv2.MARKER_TILTED_CROSS, 14, 2)
    if r['top'] is not None:
        cv2.line(ov, P(r['xc'] + 4, r['top']), P(r['xc'] + 4, r['ya']), (0, 140, 255), 3)
    cv2.putText(ov, "%.2f" % val(r['ya']), P(r['R'] + 3, r['ya'] + 1), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 220), 2, cv2.LINE_AA)
cv2.putText(ov, "red = WT bar top (pass A), green x = pass B, orange = SE upper arm, magenta = ticks", (8, ov.shape[0] - 8),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(PNG_OUT), ov)
print("wrote", PNG_OUT)
