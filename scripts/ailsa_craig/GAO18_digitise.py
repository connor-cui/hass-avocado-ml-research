"""Digitise Gao Y et al. (2018) Hortic Res 5:75, Fig 5a: wild-type Ailsa Craig ('WT', blue diamonds and line)
ethylene production at MG, BR, B+3, B+6, B+9 (fruit harvested at each stage; on-vine ripening).

Input : data/experimental/ailsa_craig/source_figures/GAO18/41438_2018_111_Fig5_HTML_springer.png (1991x2495,
        Springer full-size PNG; the PMC JPEG 796x997 is the same figure at lower resolution)
Output: data/experimental/ailsa_craig/digitised/GAO18.csv, GAO18_overlay.png

Method
  * y axis: inward tick marks right of the axis line (0..16 by 2) found automatically; linear fit.
  * WT: blue mask (B - R > 80).  pass A = centroid of the light-blue diamond fill (distinct from the navy
    line) in a 41x41 window around a manual seed; pass B = intersection of straight-line fits to the blue line on
    the adjacent segments, at the diamond x.  MG diamond is hidden under the mutant markers: value =
    pass B (blue line extrapolated to the MG x, which is BR x minus the mean category spacing).
  * SE/SD bars (dark grey whiskers, type not stated): caps by tracing dark pixels up/down the vertex
    column; half-length = (bottom - top)/2.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import hashlib
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
SRC = ROOT / "data/experimental/ailsa_craig/source_figures/GAO18/41438_2018_111_Fig5_HTML_springer.png"
OUT_DIR = ROOT / "data/experimental/ailsa_craig/digitised"
CSV_OUT = OUT_DIR / "GAO18.csv"
PNG_OUT = OUT_DIR / "GAO18_overlay.png"

img = cv2.imread(str(SRC))
assert img is not None and img.shape[:2] == (2495, 1991), img.shape
B, G, R = [img[:, :, i].astype(float) for i in range(3)]
gray = img.mean(axis=2)
sat = img.max(axis=2).astype(float) - img.min(axis=2).astype(float)
blue = (B - R > 80) & (B > 120)
dark = (gray < 120) & (sat < 60)


def groups(idx, gap=1):
    out, cur = [], [idx[0]]
    for v in idx[1:]:
        if v - cur[-1] <= gap:
            cur.append(v)
        else:
            out.append(cur); cur = [v]
    out.append(cur)
    return out


AXX = max(range(120, 150), key=lambda x: dark[20:420, x].sum())
AXY = max(range(400, 440), key=lambda y: dark[y, AXX:AXX + 900].sum())
tr = [y for y in range(15, AXY + 3) if dark[y, AXX + 3:AXX + 10].sum() >= 5]   # inward ticks; 0 = axis line
yt = [float(np.mean(t)) for t in groups(tr, gap=2)]
print("axis", AXX, AXY, "ticks", yt)
assert len(yt) == 9, yt
yv = [16, 14, 12, 10, 8, 6, 4, 2, 0]
ky, cy = np.polyfit(yt, yv, 1)
yres = float(np.abs(np.array(yv) - (ky * np.array(yt) + cy)).max())
PXU = -1 / ky


def val(py):
    return ky * py + cy


# diamond x positions: blue column clusters with tall blue extent (diamonds) between x 300 and 1000
SEEDS = {"BR": (412, 258), "B+3": (600, 76), "B+6": (790, 226), "B+9": (980, 326)}


def run_w(y, x, m):
    if not m[y, x]:
        return 0, x, x
    l = x
    while m[y, l - 1]:
        l -= 1
    r = x
    while m[y, r + 1]:
        r += 1
    return r - l + 1, l, r


# light-blue diamond fill (the WT line itself is navy): B high, G moderately high, R lower
fill = (B > 170) & (G > 110) & (R < 170) & (B - R > 60)
passA = {}
for st, (sx, sy) in SEEDS.items():
    ys, xs = np.nonzero(fill[sy - 20:sy + 21, sx - 20:sx + 21])
    passA[st] = (float(sx - 20 + xs.mean()), float(sy - 20 + ys.mean()), int(len(xs)))
xs_cat = [passA[s][0] for s in ("BR", "B+3", "B+6", "B+9")]
spacing = float(np.mean(np.diff(xs_cat)))
XC = {"MG": xs_cat[0] - spacing, "BR": xs_cat[0], "B+3": xs_cat[1], "B+6": xs_cat[2], "B+9": xs_cat[3]}
YG = {"MG": 405, "BR": passA["BR"][1], "B+3": passA["B+3"][1], "B+6": passA["B+6"][1], "B+9": passA["B+9"][1]}
ORDER = ["MG", "BR", "B+3", "B+6", "B+9"]


def line_fit(a, b):
    xa, xb = XC[a], XC[b]
    pts = []
    for x in range(int(xa + 25), int(xb - 25)):
        yg = YG[a] + (YG[b] - YG[a]) * (x - xa) / (xb - xa)
        yy = np.arange(int(yg) - 12, int(yg) + 13)
        w = blue[yy, x].astype(float)
        if w.sum() >= 2:
            pts.append((x, float((yy * w).sum() / w.sum())))
    if a == "MG":     # near MG the blue line is covered by the red/green markers and lines
        pts = [p for p in pts if p[0] > xa + 60]
    return np.polyfit([p[0] for p in pts], [p[1] for p in pts], 1), len(pts)


segs = [line_fit(ORDER[i], ORDER[i + 1]) for i in range(4)]
res = []
for i, st in enumerate(ORDER):
    est = []
    if i > 0:
        est.append(np.polyval(segs[i - 1][0], XC[st]))
    if i < 4:
        est.append(np.polyval(segs[i][0], XC[st]))
    yb = float(np.mean(est)) if st != "MG" else float(np.polyval(segs[0][0], XC[st]))
    if st in passA:
        xa, ya, wmax = passA[st]
    else:
        xa, ya, wmax = XC[st], yb, None
    # whiskers
    top = bot = None
    if wmax is not None:
        xi = int(round(xa))
        for direction in (-1, 1):
            last = None; gap = 0
            for k in range(6, 80):
                yy = int(round(ya)) + direction * k
                if dark[yy, xi - 2:xi + 3].any():
                    last = yy; gap = 0
                else:
                    gap += 1
                    if gap > 8:
                        break
            if direction < 0:
                top = last
            else:
                bot = last
    err = (bot - top) / 2 / PXU if (top is not None and bot is not None) else None
    res.append(dict(stage=st, xa=xa, ya=ya, yb=yb, wmax=wmax, top=top, bot=bot, err=err,
                    va=val(ya), vb=val(yb), tol=max(abs(val(ya) - val(yb)), 2 / PXU, yres)))

print("fit v=%.5f*py+%.3f (%.2f px/unit) resid %.3f" % (ky, cy, PXU, yres))
for r in res:
    print(r['stage'], "x %.1f A %.3f B %.3f err %s bars %s-%s tol %.2f" % (r['xa'], r['va'], r['vb'], None if r['err'] is None else round(r['err'], 2), r['top'], r['bot'], r['tol']))

# ---------------------------------------------------------------- CSV
COLS = ["Fruit", "Time (days)", "Ethylene (\u00b5L/kg/h)", "Temp (\u00b0C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
DS = "GAO18-F5A-WT"
DAYS = {"MG": None, "BR": 0, "B+3": 3, "B+6": 6, "B+9": 9}
BASE = ("WT = cv Ailsa Craig (untransformed; background of the CRISPR nor-like1 lines); greenhouse (conditions not "
        "stated); flowers tagged at anthesis; fruit harvested on-vine at MG, Br, B+3, B+6, B+9 (different fruit per "
        "stage). Assay: fruit weighed, held 2 h at room temperature (wound ethylene), then sealed in a 300 mL gastight "
        "jar 1 h at room temperature (no value), 1 mL headspace, GC-FID, normalised to fruit weight; >= 3 replicates. "
        "Error-bar type not stated. Temp blank (room temperature, no value). Same CAU lab, stages and 300 mL jar as "
        "GAO20 but 1 h (not 2 h) incubation and different values (no reused control found).")
rows = []
for r in res:
    st = r['stage']; d = DAYS[st]
    note = BASE + " Stage: %s." % st
    if st == "MG":
        note += " MG diamond hidden under the mutant markers; value from the WT line extrapolated to the MG position; MG days before breaker not given (Time blank)."
    if r['err'] is None:
        note += " Error bar not readable."
    key = f"{d:g}" if d is not None else st
    mid = "ECLN-" + hashlib.sha1(f"{DS}|{key}|WT".encode()).hexdigest()[:12]
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": "" if d is None else f"{d:g}",
        "Ethylene (\u00b5L/kg/h)": f"{max(r['va'], 0):.2f}", "Temp (\u00b0C)": "",
        "Std Dev": "" if r['err'] is None else f"{r['err']:.2f}",
        "Reference": "Gao et al. (2018) - Fig 5a WT", "Image Available?": "No",
        "Time Origin": "Days after breaker (on-vine)",
        "Experiment": "Gao 2018 | Ailsa Craig WT | on-plant ripening, harvested at each stage | room temp, 1 h 300 mL jar | Fig 5a",
        "Notes": note, "Hue Angle": "", "Dataset ID": DS, "Measurement ID": mid,
        "Image Match": "None", "Image QC": "No WT photos at these stages analysed", "Image Source": "",
        "Source URL": "https://doi.org/10.1038/s41438-018-0111-5", "Figure": "Fig 5a",
        "Original value": f"{r['va']:.3f}", "Original units": "Ethylene production (nL g-1 hr-1)",
        "Conversion": "x1 (nL g-1 h-1 = uL kg-1 h-1)",
        "Error type": "bars, type not stated (>= 3 replicates)" + ("" if r['err'] is not None else "; bar not readable"),
        "n": ">=3",
        "Colour metric": "", "Colour value": "",
        "Extraction method": ("Manual pixel digitisation: WT blue line extrapolated (marker hidden)" if st == "MG" else
                              "Manual pixel digitisation: blue-diamond width profile (pass A) vs blue line segment fits (pass B); whisker caps"),
        "Extraction tolerance": f"{r['tol']:.2f}",
        "Lab group": "Fu Da-Qi / Zhu Benzhong / Luo Yunbo lab, China Agricultural University, Beijing (with Grierson)",
        "Applicability": ("Support (stage series) - on-vine MG..B+9 harvests, 1 h 300 mL jar at room temperature (no value); "
                          "peak at B+3; shape check aligned at breaker"),
    })
with open(CSV_OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
print("wrote", CSV_OUT)

x0, y0, x1, y1 = 0, 0, 1100, 470
ov = img[y0:y1, x0:x1].copy()
for t in yt:
    cv2.line(ov, (AXX - 20, int(t)), (AXX, int(t)), (255, 0, 255), 2)
for (p, n) in segs:
    cv2.line(ov, (150, int(np.polyval(p, 150))), (1050, int(np.polyval(p, 1050))), (255, 200, 0), 1)
for r in res:
    cv2.drawMarker(ov, (int(r['xa']), int(r['ya'])), (0, 0, 255), cv2.MARKER_CROSS, 26, 2)
    cv2.drawMarker(ov, (int(r['xa']), int(r['yb'])), (0, 160, 0), cv2.MARKER_TILTED_CROSS, 18, 2)
    if r['top'] is not None and r['bot'] is not None:
        cv2.line(ov, (int(r['xa']) + 16, r['top']), (int(r['xa']) + 16, r['bot']), (0, 140, 255), 3)
    cv2.putText(ov, "%.2f" % r['va'], (int(r['xa']) + 20, int(r['ya']) - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 220), 2, cv2.LINE_AA)
cv2.putText(ov, "red + = WT value (pass A; MG from line), green x = pass B, cyan = WT segment fits, orange = error bar", (10, 462),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(PNG_OUT), ov)
print("wrote", PNG_OUT)
