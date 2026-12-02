"""Digitise Gao Y et al. (2020) J Exp Bot 71:3560, Fig 3A: wild-type Ailsa Craig ('WT', light-blue line, no
markers) ethylene production at MG, Br, B+3, B+6, B+9 (fruit harvested at each stage).

Input : data/experimental/ailsa_craig/source_figures/GAO20/eraa131f0003.jpg (763x377, PMC OA; panel A ~330x160 px)
Output: data/experimental/ailsa_craig/digitised/GAO20.csv, GAO20_overlay.png

Method
  * y axis: inward tick marks right of the axis line (0..14 by 2; 0 = axis line); linear fit.  x: category tick marks on the x
    axis (between categories); category centre = midpoint between neighbouring ticks (first: axis line
    to first tick; last: last tick + half spacing).
  * WT values: the line has no markers, so pass A = intersection of straight-line fits to the light-blue
    mask on the two adjacent segments at the category centre (one segment at MG and B+9); pass B =
    light-blue centroid in the 3 columns at the category centre.  Br: WT and nor#11 lines overlap near
    Br; pass A is used.  Tolerance = max(|A-B|, 1 px, tick residual).
  * Error bars (grey, type not stated; >= 3 biological x 3 technical replicates): caps by tracing grey
    pixels up/down the category column from the WT value.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import hashlib
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
SRC = ROOT / "data/experimental/ailsa_craig/source_figures/GAO20/eraa131f0003.jpg"
OUT_DIR = ROOT / "data/experimental/ailsa_craig/digitised"
CSV_OUT = OUT_DIR / "GAO20.csv"
PNG_OUT = OUT_DIR / "GAO20_overlay.png"

img = cv2.imread(str(SRC))
assert img is not None and img.shape[:2] == (377, 763), img.shape
B, G, R = [img[:, :, i].astype(float) for i in range(3)]
gray = img.mean(axis=2)
sat = img.max(axis=2).astype(float) - img.min(axis=2).astype(float)
wt = (B > 150) & (B - R > 45) & (G > 110) & (R < 170)
dark = (gray < 140) & (sat < 50)


def groups(idx, gap=1):
    out, cur = [], [idx[0]]
    for v in idx[1:]:
        if v - cur[-1] <= gap:
            cur.append(v)
        else:
            out.append(cur); cur = [v]
    out.append(cur)
    return out


AXX = max(range(40, 56), key=lambda x: dark[10:158, x].sum())
AXY = max(range(150, 170), key=lambda y: dark[y, AXX:AXX + 300].sum())
tr = [y for y in range(5, AXY + 2) if dark[y, AXX + 1:AXX + 4].sum() >= 2]   # inward ticks
yt = [float(np.mean(t)) for t in groups(tr, gap=1)]
print("axis", AXX, AXY, "ticks", yt)
yv = list(range(14, -1, -2))[:len(yt)]
assert len(yt) == 8, yt
ky, cy = np.polyfit(yt, yv, 1)
yres = float(np.abs(np.array(yv) - (ky * np.array(yt) + cy)).max())
PXU = -1 / ky


def val(py):
    return ky * py + cy


xt = [x for x in range(AXX + 10, 380) if dark[AXY - 3:AXY, x].sum() >= 3]   # inward x ticks
xt = [float(np.mean(t)) for t in groups(xt) if len(t) <= 3]
print("x ticks", xt)
if len(xt) == 3:          # the first tick (~x 112) is covered by the purple nor line lying on the axis
    xt = [xt[0] - float(np.mean(np.diff(xt)))] + xt
assert len(xt) == 4, xt
sp = float(np.mean(np.diff(xt)))
edges = [float(AXX)] + xt + [xt[-1] + sp]
XC = [(edges[i] + edges[i + 1]) / 2 for i in range(5)]
STAGES = ["MG", "Br", "B+3", "B+6", "B+9"]


def col_c(x, y0=60, y1=None):      # rows above 60 hold the legend (incl. a WT legend line); WT max ~ row 85
    y1 = y1 or AXY - 1
    ys = np.arange(y0, y1)
    w = wt[y0:y1, x].astype(float)
    if w.sum() == 0:
        return None
    return float((ys * w).sum() / w.sum())


segs = []
for i in range(4):
    pts = []
    for x in range(int(XC[i] + 4), int(XC[i + 1] - 4)):
        c = col_c(x)
        if c is not None:
            pts.append((x, c))
    p = np.polyfit([a for a, _ in pts], [b for _, b in pts], 1)
    segs.append(p)

res = []
for i, st in enumerate(STAGES):
    est = []
    if i > 0:
        est.append(np.polyval(segs[i - 1], XC[i]))
    if i < 4:
        est.append(np.polyval(segs[i], XC[i]))
    ya = float(np.mean(est))
    cs = [col_c(int(round(XC[i])) + k) for k in (-1, 0, 1)]
    cs = [c for c in cs if c is not None]
    yb = float(np.mean(cs)) if cs else ya
    xi = int(round(XC[i]))
    top = bot = None
    for direction in (-1, 1):
        last = None; gap = 0
        for k in range(2, 40):
            yy = int(round(ya)) + direction * k
            if yy >= AXY - 1:
                break
            if dark[yy, xi - 2:xi + 3].any():
                last = yy; gap = 0
            else:
                gap += 1
                if gap > 2:
                    break
        if direction < 0:
            top = last
        else:
            bot = last
    # At this resolution the short whiskers merge with the significance letters printed directly above/below the
    # points (checked on the overlay), so no error half-length is reported.
    err = None
    res.append(dict(stage=st, x=XC[i], ya=ya, yb=yb, va=val(ya), vb=val(yb), top=top, bot=bot, err=err,
                    tol=max(abs(val(ya) - val(yb)), 1 / PXU, yres)))

print("fit v=%.5f*py+%.3f (%.2f px/unit) resid %.3f; centres %s" % (ky, cy, PXU, yres, [round(v, 1) for v in XC]))
for r in res:
    print(r['stage'], "A %.3f B %.3f err %s bars %s-%s tol %.2f" % (r['va'], r['vb'], None if r['err'] is None else round(r['err'], 2), r['top'], r['bot'], r['tol']))

COLS = ["Fruit", "Time (days)", "Ethylene (\u00b5L/kg/h)", "Temp (\u00b0C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
DS = "GAO20-F3A-WT"
DAYS = {"MG": None, "Br": 0, "B+3": 3, "B+6": 6, "B+9": 9}
BASE = ("WT = cv Ailsa Craig (untransformed; background of CR-NOR and OE-NOR lines); controlled greenhouse with natural "
        "light (temperatures not stated); flowers tagged at anthesis; fruit harvested on-vine at MG, Br, B+3, B+6, B+9 "
        "(different fruit per stage). Assay: fruit weighed, held 2 h at room temperature (wound ethylene), then one fruit "
        "per 300 mL gas-tight jar sealed 2 h at room temperature (no value), 1 mL headspace, Shimadzu GC-2014; rate = "
        "[C x (300 - M)/M]/2 nl g-1 h-1; >= 3 biological x 3 technical replicates. Error-bar type not stated. Line drawn "
        "without markers. Same CAU lab/stages/jar as GAO18 but 2 h incubation and different values (WT peak B+6 here vs "
        "B+3 in GAO18): separate measurement, no reused control found.")
rows = []
for r in res:
    st = r['stage']; d = DAYS[st]
    note = BASE + " Stage: %s." % st
    if st == "MG":
        note += " MG days before breaker not given (Time blank); value at the line start (~0)."
    if st == "Br":
        note += " WT and nor#11 lines overlap near Br; value from WT segment fits."
    if r['err'] is None:
        note += " Error bar not reported: whiskers are a few px long and merge with the significance letters (by eye < ~0.4 at B+3, B+6, B+9)."
    key = f"{d:g}" if d is not None else st
    mid = "ECLN-" + hashlib.sha1(f"{DS}|{key}|WT".encode()).hexdigest()[:12]
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": "" if d is None else f"{d:g}",
        "Ethylene (\u00b5L/kg/h)": f"{max(r['va'], 0):.2f}", "Temp (\u00b0C)": "",
        "Std Dev": "" if r['err'] is None else f"{r['err']:.2f}",
        "Reference": "Gao et al. (2020) - Fig 3A WT", "Image Available?": "No",
        "Time Origin": "Days after breaker (on-vine)",
        "Experiment": "Gao 2020 | Ailsa Craig WT | on-plant ripening, harvested at each stage | room temp, 2 h 300 mL jar | Fig 3A",
        "Notes": note, "Hue Angle": "", "Dataset ID": DS, "Measurement ID": mid,
        "Image Match": "None", "Image QC": "Fig 3B photo is at B+9 only (uncalibrated); not analysed", "Image Source": "",
        "Source URL": "https://doi.org/10.1093/jxb/eraa131", "Figure": "Fig 3A",
        "Original value": f"{r['va']:.3f}", "Original units": "Ethylene production (nl/g/h)",
        "Conversion": "x1 (nl g-1 h-1 = uL kg-1 h-1)",
        "Error type": "bars, type not stated (>= 3 biological x 3 technical replicates)" + ("" if r['err'] is not None else "; bar not readable"),
        "n": ">=3", "Colour metric": "", "Colour value": "",
        "Extraction method": "Manual pixel digitisation: WT line segment-fit intersection at category centre (pass A) vs line centroid (pass B); whisker caps",
        "Extraction tolerance": f"{r['tol']:.2f}",
        "Lab group": "Fu Da-Qi / Zhu Benzhong / Luo Yunbo lab, China Agricultural University, Beijing (with Grierson)",
        "Applicability": ("Support (stage series) - on-vine MG..B+9 harvests, 2 h 300 mL jar at room temperature (no value); "
                          "line without markers, low-resolution figure; shape check aligned at breaker"),
    })
with open(CSV_OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
print("wrote", CSV_OUT)

S = 4
x0, y0, x1, y1 = 0, 0, 380, 185
ov = cv2.resize(img[y0:y1, x0:x1], None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
for t in yt:
    cv2.line(ov, ((AXX - 6) * S, int(t * S)), (AXX * S, int(t * S)), (255, 0, 255), 2)
for e in edges:
    cv2.line(ov, (int(e * S), (AXY + 2) * S), (int(e * S), (AXY + 6) * S), (255, 0, 255), 2)
for r in res:
    cv2.drawMarker(ov, (int(r['x'] * S), int(r['ya'] * S)), (0, 0, 255), cv2.MARKER_CROSS, 22, 2)
    cv2.drawMarker(ov, (int(r['x'] * S), int(r['yb'] * S)), (0, 160, 0), cv2.MARKER_TILTED_CROSS, 14, 2)
    if r['err'] is not None:
        cv2.line(ov, (int(r['x'] * S) + 10, r['top'] * S), (int(r['x'] * S) + 10, r['bot'] * S), (0, 140, 255), 2)
    cv2.putText(ov, "%.2f" % r['va'], (int(r['x'] * S) + 14, int(r['ya'] * S) + 26), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 220), 2, cv2.LINE_AA)
cv2.putText(ov, "red + = WT value (segment intersection), green x = line centroid, orange = error bar, magenta = calibration",
            (8, ov.shape[0] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(PNG_OUT), ov)
print("wrote", PNG_OUT)
