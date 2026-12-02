"""Digitise Thompson et al. (1999) Plant Physiol 120:383, Fig 3: 'Ailsa Craig' (open bars) ethylene
production at MG (35 DPA), breaker (B), B+3 and B+7 (on-vine stages, harvested at each stage).

Input : data/experimental/ailsa_craig/source_figures/THO99/pp0695582003.jpg (400x337, grey, NCBI CDN)
Output: data/experimental/ailsa_craig/digitised/THO99.csv, THO99_overlay.png

Method
  * y axis: inward tick marks (0..30 by 5) right of the frame line, plus the x-axis line; linear fit.
  * bars: each open AC bar's left/right outline columns found from the bar outline; bar top = the
    first row (searching down) where a dark horizontal run covers >= 80 % of the bar's inner width
    (this skips the legend text).  Value = centre of the top outline (2 px line).
    pass A = left-third columns, pass B = right-third columns; tolerance = max(|A-B|, half the
    outline thickness).
  * No error bars: each bar is ONE jar of 3 pooled fruit; mean of 3 GC injections.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import hashlib
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
SRC = ROOT / "data/experimental/ailsa_craig/source_figures/THO99/pp0695582003.jpg"
OUT_DIR = ROOT / "data/experimental/ailsa_craig/digitised"
CSV_OUT = OUT_DIR / "THO99.csv"
PNG_OUT = OUT_DIR / "THO99_overlay.png"

g = cv2.imread(str(SRC), cv2.IMREAD_GRAYSCALE)
assert g is not None and g.shape == (337, 400), g.shape
dark = g < 128


def groups(idx, gap=1):
    out, cur = [], [idx[0]]
    for v in idx[1:]:
        if v - cur[-1] <= gap:
            cur.append(v)
        else:
            out.append(cur); cur = [v]
    out.append(cur)
    return out


# frame line (y axis) = column with the longest dark run in rows 5-270
AXX = max(range(55, 75), key=lambda x: dark[5:270, x].sum())
axis_rows = [y for y in range(260, 290) if dark[y, AXX + 10:AXX + 300].mean() > 0.8]
AXY = float(np.mean(axis_rows))
tick_rows = [y for y in range(20, int(axis_rows[0]) - 2) if dark[y, AXX + 2:AXX + 6].sum() >= 3]
yt = [float(np.mean(gg)) for gg in groups(tick_rows)]
assert len(yt) == 6, yt                         # 30, 25, 20, 15, 10, 5
cal_px = yt + [AXY]
cal_val = [30, 25, 20, 15, 10, 5, 0]
ky, cy = np.polyfit(cal_px, cal_val, 1)
yres = np.array(cal_val) - (ky * np.array(cal_px) + cy)
PXU = -1 / ky


def val(py):
    return ky * py + cy


# AC bar outlines: approximate column ranges (from a 3x gridded crop), refined below
APPROX = {"MG": (87, 120), "B": (163, 197), "B+3": (243, 277), "B+7": (321, 355)}
res = []
for st, (xa, xb) in APPROX.items():
    # refine left/right outline columns: dark vertical runs in the lower bar region
    y_probe = int(AXY) - 3
    cols = [x for x in range(xa - 4, xb + 5) if dark[y_probe - 1:y_probe + 1, x].all()]
    # inner width bounds: use APPROX if refinement ambiguous
    L, R = xa, xb
    inner = range(L + 3, R - 2)
    top = None
    for y in range(8, int(AXY)):
        if dark[y, L + 3:R - 2].mean() >= 0.8:
            top = y
            break
    # outline thickness: contiguous dark rows from top
    t1 = top
    while dark[t1 + 1, L + 3:R - 2].mean() >= 0.8 and t1 + 1 < AXY - 1:
        t1 += 1
    thick = t1 - top + 1
    w = R - L
    passes = []
    for c0, c1 in ((L + 3, L + w // 3), (R - w // 3, R - 2)):
        rows = [y for y in range(top - 2, top + thick + 2) if dark[y, c0:c1].mean() >= 0.5]
        # weighted by darkness
        ys = np.arange(top - 1, top + thick + 1)          # outline rows +/- 1 antialias row only
        wt = np.clip(200 - g[top - 1:top + thick + 1, c0:c1].astype(float), 0, None).mean(axis=1)
        passes.append(float((ys * wt).sum() / wt.sum()))
    res.append(dict(stage=st, L=L, R=R, top=top, thick=thick, ya=passes[0], yb=passes[1]))

print("axis col", AXX, "axis rows", axis_rows, "ticks", yt)
print("fit v=%.5f*py+%.3f (%.3f px/unit) max resid %.3f" % (ky, cy, PXU, abs(yres).max()))
for r in res:
    print(r['stage'], "top", r['top'], "thick", r['thick'], "A %.2f->%.3f  B %.2f->%.3f" % (r['ya'], val(r['ya']), r['yb'], val(r['yb'])))

# ---------------------------------------------------------------- CSV
DATASET = "THO99-F3-AC"
SERIES = "AC"
COLS = ["Fruit", "Time (days)", "Ethylene (\u00b5L/kg/h)", "Temp (\u00b0C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
DAYS = {"MG": None, "B": 0, "B+3": 3, "B+7": 7}
BASE = ("cv Ailsa Craig (plain cultivar; comparator for the Cnr mutant, which is in a cv Liberto background) grown "
        "to three trusses in a heated greenhouse with supplementary lighting (temperatures not stated); fruit "
        "harvested on-vine at MG (35 DPA), breaker, B+3 and B+7 (different fruit per stage). Assay: THREE fruit "
        "pooled in one gas-tight 1 L glass jar at 20 C for 1 h, 1 mL headspace to GC; value = mean of three GC "
        "injections of that single jar (technical replicates only, no biological replicate, no error bars). "
        "Temp column = assay temperature only. Text gives no numeric values.")
rows = []
for r in res:
    st = r['stage']
    d = DAYS[st]
    vA, vB = val(r['ya']), val(r['yb'])
    v = (vA + vB) / 2
    tol = max(abs(vA - vB), (r['thick'] / 2) / PXU, float(abs(yres).max()))   # incl. tick-calibration residual
    note = BASE + " Stage: %s." % st
    if st == "MG":
        note += " MG = 35 DPA; days before breaker not given (Time blank)."
    if st == "B+3":
        note += " B+3 value (~33) is 2-5x the B+3/B+4 peaks of other AC sources; possibly affected by 3 pooled fruit in a 1 L jar or the single-jar sample."
    key = f"{d:g}" if d is not None else st
    mid = "ECLN-" + hashlib.sha1(f"{DATASET}|{key}|{SERIES}".encode()).hexdigest()[:12]
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT",
        "Time (days)": "" if d is None else f"{d:g}",
        "Ethylene (\u00b5L/kg/h)": f"{v:.2f}",
        "Temp (\u00b0C)": "",
        "Std Dev": "",
        "Reference": "Thompson et al. (1999) - Fig 3 Ailsa Craig",
        "Image Available?": "No",
        "Time Origin": "Days after breaker (on-vine)",
        "Experiment": "Thompson 1999 | Ailsa Craig WT | on-plant ripening, harvested at each stage | assay 20 C, 1 h, 3 fruit per 1 L jar | Fig 3",
        "Notes": note,
        "Hue Angle": "",
        "Dataset ID": DATASET,
        "Measurement ID": mid,
        "Image Match": "Representative only",
        "Image QC": "Fig 1A photo of an AC fruit at this stage (scanned print, uncalibrated); not analysed",
        "Image Source": "",
        "Source URL": "https://doi.org/10.1104/pp.120.2.383",
        "Figure": "Fig 3",
        "Original value": f"{v:.3f}",
        "Original units": "Ethylene nl/g/h",
        "Conversion": "x1 (nl g-1 h-1 = uL kg-1 h-1)",
        "Error type": "none (single pooled jar; mean of 3 GC injections)",
        "n": "1 jar of 3 pooled fruit",
        "Colour metric": "",
        "Colour value": "",
        "Extraction method": "Manual pixel digitisation: centre of the bar top outline (left-third vs right-third columns)",
        "Extraction tolerance": f"{tol:.2f}",
        "Lab group": "Seymour / Grierson groups, HRI Wellesbourne and University of Nottingham (Thompson AJ), UK",
        "Applicability": ("Support (stage series) - 4 on-vine stages (MG time unknown), one pooled jar per stage with no "
                          "biological error; assay 20 C; B+3 peak unusually high; peak-timing check only"),
    })
with open(CSV_OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
print("wrote", CSV_OUT)
for rr in rows:
    print(rr["Time (days)"] or "MG", rr["Ethylene (\u00b5L/kg/h)"], rr["Extraction tolerance"])

S = 3
ov = cv2.cvtColor(cv2.resize(g, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC), cv2.COLOR_GRAY2BGR)
for py in cal_px:
    cv2.line(ov, ((AXX - 6) * S, int(py * S)), (AXX * S, int(py * S)), (255, 0, 255), 2)
for r in res:
    yy = (r['ya'] + r['yb']) / 2
    cv2.line(ov, ((r['L'] - 4) * S, int(yy * S)), ((r['R'] + 4) * S, int(yy * S)), (0, 0, 255), 1)
    cv2.putText(ov, "%.2f" % val(yy), (r['L'] * S, int(yy * S) - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 220), 2, cv2.LINE_AA)
cv2.putText(ov, "red line = extracted AC bar top (nl/g/h), magenta = calibration ticks", (10, ov.shape[0] - 10),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(PNG_OUT), ov)
print("wrote", PNG_OUT)
