"""Digitise Chen H et al. (2022) Int J Mol Sci 23:10788, Fig 1B, 'Ailsa Craig' row (orange line):
ethylene production of fruit harvested on-vine at 20, 30, 40, 45, 50, 55 DAP.

Input : data/experimental/ailsa_craig/source_figures/CHH22/ijms-23-10788-g001.png (3662x1565, MDPI)
Output: data/experimental/ailsa_craig/digitised/CHH22.csv, CHH22_overlay.png

The series is a line WITHOUT markers.  Method:
  * y axis: 3 tick marks (0.015, 0.01, 0.005) right of the axis line (x~2638) + the x-axis line
    (0); least-squares linear fit.
  * x axis: there are no tick marks; centres of the six x labels (20 ... 55) are used and fitted
    linearly (labels are proportionally spaced, so the axis is linear in DAP).
  * value at each DAP: pass A = centre of the orange line (midpoint of the half-max extent of the
    orange mask) in the column at that DAP; pass B = orange-weighted centroid over +/-2 columns.
    The 20-40 DAP baseline segment lies ON the x-axis line, so its centre is read from the orange
    band only (the axis is hidden beneath it).
  * SD bars (SD of five biological replicates): small dark whiskers searched in +/-3 columns;
    only the 50 DAP SD is resolvable from the text (0.00017 uL/g/h, below line thickness).
Tolerance = max(|A-B|, a quarter of the line thickness).
The text quotes the AC peak as 0.0062 +/- 0.00017 uL/g/h (used as a check).
DUPLICATE NOTE: this series is already in the user's integrated workbook (CHE22-PDF-AC); digitised
again here for provenance and an independent check.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import hashlib
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
SRC = ROOT / "data/experimental/ailsa_craig/source_figures/CHH22/ijms-23-10788-g001.png"
OUT_DIR = ROOT / "data/experimental/ailsa_craig/digitised"
CSV_OUT = OUT_DIR / "CHH22.csv"
PNG_OUT = OUT_DIR / "CHH22_overlay.png"

img = cv2.imread(str(SRC))
assert img is not None and img.shape[:2] == (1565, 3662), img.shape
B, G, R = [img[:, :, i].astype(float) for i in range(3)]
gray = img.mean(axis=2)
orange = np.clip((R - B - 40) / 80, 0, 1) * (R > 180)


def groups(idx, gap=1):
    out, cur = [], [idx[0]]
    for v in idx[1:]:
        if v - cur[-1] <= gap:
            cur.append(v)
        else:
            out.append(cur); cur = [v]
    out.append(cur)
    return out


AXX = 2638
rows = [y for y in range(320, 420) if (gray[y, AXX + 3:AXX + 10] < 140).sum() >= 5]
yt = [float(np.mean(g)) for g in groups(rows)]
assert len(yt) == 3, yt
axis_rows = [y for y in range(415, 432) if (gray[y, 3200:3580] < 100).sum() > 300]
AXY = float(np.mean(axis_rows))
cal_px = yt + [AXY]
cal_val = [0.015, 0.01, 0.005, 0.0]
ky, cy = np.polyfit(cal_px, cal_val, 1)
yres = np.array(cal_val) - (ky * np.array(cal_px) + cy)
PXU = -1 / ky                       # px per uL/g/h


def val(py):
    return ky * py + cy


dark = gray[445:480, 2600:3650] < 128
xs = np.where(dark.any(axis=0))[0] + 2600
lab = [(g[0] + g[-1]) / 2 for g in groups(list(xs), gap=12)]
DAPS = [20, 30, 40, 45, 50, 55]
assert len(lab) == 6, lab
kx, cx = np.polyfit(DAPS, lab, 1)   # px = kx*DAP + cx
xres = np.array(lab) - (kx * np.array(DAPS) + cx)

ocols = [x for x in range(2600, 3650) if orange[380:440, x].sum() > 1.5]
LINE_X0, LINE_X1 = ocols[0], ocols[-1]


def band(x):
    w = orange[370:440, x]
    ys = np.arange(370, 440)
    on = ys[w > 0.5]
    return on.min(), on.max(), float((ys * w).sum() / w.sum())


res = []
for d in DAPS:
    px = kx * d + cx
    xi = int(round(min(max(px, LINE_X0 + 2), LINE_X1 - 2)))   # stay inside the drawn line
    top, bot, _ = band(xi)
    ya = (top + bot) / 2
    cents = [band(x)[2] for x in range(xi - 2, xi + 3)]
    yb = float(np.mean(cents))
    thick = bot - top + 1
    res.append(dict(dap=d, px=px, xi=xi, top=top, bot=bot, ya=ya, yb=yb, thick=thick,
                    va=val(ya), vb=val(yb)))

print("y ticks", yt, "axis row", AXY, "fit v=%.4e*py+%.5f (%.1f px per 0.001), max resid %.2e" % (ky, cy, PXU / 1000, abs(yres).max()))
print("x labels", lab, "fit px=%.3f*DAP+%.2f, max resid %.2f px (%.2f d)" % (kx, cx, abs(xres).max(), abs(xres).max() / kx))
print("orange line x range", LINE_X0, LINE_X1, "=> DAP %.2f-%.2f" % ((LINE_X0 - cx) / kx, (LINE_X1 - cx) / kx))
for r in res:
    print("DAP %d col %d band %d-%d (thick %d) A %.5f B %.5f" % (r['dap'], r['xi'], r['top'], r['bot'], r['thick'], r['va'], r['vb']))

# ---------------------------------------------------------------- CSV
DATASET = "CHH22-F1B-AC"
SERIES = "AC"
COLS = ["Fruit", "Time (days)", "Ethylene (\u00b5L/kg/h)", "Temp (\u00b0C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
BASE = ("AC seed from NBRP-Tomato (Japan); glasshouse, T-PIRC farm, Univ. Tsukuba, Apr 2020 - Jan 2021 "
        "(temperatures not stated); flowers marked at pollination; fruit harvested on-vine every 5 d from 20 to "
        "55 DAP (only 20, 30, 40, 45, 50, 55 plotted), destructive. AC breaker 40 +/- 2 DAP, red 50 +/- 2 DAP. "
        "Assay: fruit in 270 mL glass bottle left open 1 h (wound ethylene vented), then sealed 4 h at room "
        "temperature (no value), 1 mL headspace, Shimadzu GC-FID; formula X*Y/(Z*T*1000) gives uL/g/h. "
        "Legend: SD of five biological replicates; Methods: three biological replicates (conflict). Line drawn "
        "without markers; values read at the label positions. Text: AC peak 0.0062 +/- 0.00017 uL/g/h. "
        "DUPLICATE: already in the integrated workbook as CHE22-PDF-AC (0.2, 0.5, 0.5, 2.1, 6.2, 2.8); "
        "re-digitised here for provenance - do not pool both copies.")
rows_out = []
for r in res:
    d = r['dap']
    v_ul_g = r['va']
    v = v_ul_g * 1000
    tol = max(abs(r['va'] - r['vb']), (r['thick'] / 4) / PXU) * 1000
    note = BASE
    if d <= 40:
        note += " Baseline segment lies on the x-axis line; value = centre of the orange band (near the 1 px resolution limit, ~0.17 uL/kg/h per px)."
    sd = ""
    err = "SD, n=5 (legend; Methods say 3) - bar not resolvable (narrower than the line)"
    if d == 50:
        sd = "0.17"
        err = "SD, n=5 (legend; Methods say 3); SD from text (0.00017 uL/g/h)"
        note += " Text value 0.0062 uL/g/h at the peak; extracted %.4f." % v_ul_g
    stage = {40: " (~breaker, 40 +/- 2 DAP)", 50: " (~red, 50 +/- 2 DAP)"}.get(d, "")
    note += " Stage: %d DAP%s." % (d, stage)
    mid = "ECLN-" + hashlib.sha1(f"{DATASET}|{d:g}|{SERIES}".encode()).hexdigest()[:12]
    rows_out.append({
        "Fruit": "Tomato Ailsa Craig WT",
        "Time (days)": f"{d:g}",
        "Ethylene (\u00b5L/kg/h)": f"{max(v, 0):.2f}",
        "Temp (\u00b0C)": "",
        "Std Dev": sd,
        "Reference": "Chen et al. (2022) - Fig 1B Ailsa Craig",
        "Image Available?": "No",
        "Time Origin": "Days after pollination (DPA)",
        "Experiment": "Chen 2022 | Ailsa Craig WT | on-vine developmental harvests (glasshouse) | room temp assay, 4 h bottle | Fig 1B",
        "Notes": note,
        "Hue Angle": "",
        "Dataset ID": DATASET,
        "Measurement ID": mid,
        "Image Match": "Representative only",
        "Image QC": "Fig 1A photo of an AC fruit at this DAP on a black background (no colour card); not analysed here",
        "Image Source": "",
        "Source URL": "https://doi.org/10.3390/ijms231810788",
        "Figure": "Fig 1B",
        "Original value": f"{v_ul_g:.5f}",
        "Original units": "C2H4 (ul/g/hr)",
        "Conversion": "x1000 (uL g-1 h-1 -> uL kg-1 h-1)",
        "Error type": err,
        "n": "5 (legend) / 3 (Methods)",
        "Colour metric": "",
        "Colour value": "",
        "Extraction method": "Manual pixel digitisation: orange-line band centre at label-calibrated DAP column (pass A) vs weighted centroid +/-2 columns (pass B)",
        "Extraction tolerance": f"{tol:.2f}",
        "Lab group": "Wang Ning / Ezura lab, University of Tsukuba (T-PIRC), Japan (with Kusano)",
        "Applicability": ("Support (stage series; duplicate of workbook CHE22-PDF-AC) - on-vine DAP harvests, "
                          "room-temperature assay with no value, 6 points with a coarse 5-10 d spacing; shape/peak-DAP check only"),
    })
with open(CSV_OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows_out)
print("wrote", CSV_OUT)
for rr in rows_out:
    print(rr["Time (days)"], rr["Ethylene (\u00b5L/kg/h)"], rr["Extraction tolerance"])

# ---------------------------------------------------------------- overlay (AC panel, 2x)
x0, y0, x1, y1 = 2480, 300, 3640, 500
ov = cv2.resize(img[y0:y1, x0:x1], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
S = 2
for py in cal_px:
    cv2.line(ov, ((AXX - x0) * S - 20, int((py - y0) * S)), ((AXX - x0) * S, int((py - y0) * S)), (255, 0, 255), 2)
for lx in lab:
    cv2.line(ov, (int((lx - x0) * S), int((AXY - y0) * S) + 8), (int((lx - x0) * S), int((AXY - y0) * S) + 30), (255, 0, 255), 2)
for r in res:
    p = (int((r['xi'] - x0) * S), int((r['ya'] - y0) * S))
    cv2.drawMarker(ov, p, (0, 0, 255), cv2.MARKER_CROSS, 22, 2)
    cv2.drawMarker(ov, (p[0], int((r['yb'] - y0) * S)), (0, 160, 0), cv2.MARKER_TILTED_CROSS, 14, 2)
    cv2.putText(ov, "%d: %.2f" % (r['dap'], r['va'] * 1000), (p[0] - 40, p[1] - 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 200), 2, cv2.LINE_AA)
cv2.putText(ov, "CHH22 Fig 1B AC: red = band centre (uL/kg/h), green x = weighted centroid, magenta = calibration (y ticks, x labels)",
            (10, ov.shape[0] - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(PNG_OUT), ov)
print("wrote", PNG_OUT)
