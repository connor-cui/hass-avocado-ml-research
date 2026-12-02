"""Digitise Kilambi HV et al. (2013) Plant Physiol 161:2085, Fig 1D: ethylene of wild-type Ailsa Craig (WT, light
grey bars) at MG (35 DPA), BR (40 DPA) and RR (49 DPA); on-vine harvests.

Source (read-only): data/experimental/ailsa_craig/source_figures/KIL13/PP_212191_f1.jpg (751 x 613 px, PMC3613478).
Panel D is tiny: plot frame cols 625-747, rows 35-135 (16 units = 100 px, 6.25 px/unit).
Method
  * y axis: top frame row (= 16, top label) and x-axis line (= 0) located by dark-row search in the frame
    interior; checked against the inner tick stub at row ~110 (= 4).
  * WT bars = light-grey filled bars with dark outline (first bar of each pair, legend "WT hp1" under each).
    Bar top = row of the horizontal outline across the bar width (automated, cols listed below).
  * SE: top of the error-bar stem above the bar (topmost non-white pixel in the stem column); SE = top-row
    difference.  Bars are 7 px wide; tolerance +/-1 px = +/-0.16 nL g-1 h-1.
Run: python -I -B scripts/ailsa_craig/KIL13_digitise.py
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
import os
import numpy as np
import cv2
from ac_new_common import SRC, OUT, mid, fmt, write_rows

IMG = os.path.join(SRC, "KIL13", "PP_212191_f1.jpg")
im = cv2.imread(IMG, cv2.IMREAD_GRAYSCALE)
assert im is not None and im.shape == (613, 751), im.shape
g = im.astype(float)

# frame: top row (16) and x-axis row (0), from mean darkness across cols 700-740 (empty region)
prof = (255 - g[25:145, 700:740]).mean(1)
top_row = 25 + int(np.argmax(prof[:40]))
dark = 25 + np.where(prof > 0.5 * prof.max())[0]
axis_rows = [r for r in dark if r > 120]
w = np.array([prof[r - 25] for r in axis_rows])
zero_row = float((np.array(axis_rows) * w).sum() / w.sum())
ppu = (zero_row - top_row) / 16.0
v = lambda r: (zero_row - r) / ppu
tick4 = [r for r in range(100, 120) if im[r, 625] < 90 and im[r, 626] < 235]  # tick crossing the axis (col 625)
print(f"top frame row {top_row} (=16), x-axis centre {zero_row:.2f} (=0), {ppu:.3f} px/unit; "
      f"inner tick rows near 4: {tick4} -> {np.round([v(r) for r in tick4], 2).tolist()}")

# WT bars (light grey fill): columns from the pixel map; outline cols 648-654 (MG), 678-684 (BR), 709-715 (RR)
BARS = {"MG": (648, 654, 35), "BR": (678, 684, 40), "RR": (709, 715, 49)}
res = []
for st, (c0, c1, dpa) in BARS.items():
    inner = list(range(c0 + 1, c1))
    # bar top: first row (from top) where most inner columns are non-white and stay non-white below
    top = None
    for r in range(36, int(zero_row)):
        if (im[r, inner] < 200).mean() > 0.6 and (im[r + 1:r + 4, inner] < 235).all():
            top = r; break
    stem_c = (c0 + c1) // 2
    cols = [stem_c - 1, stem_c, stem_c + 1]
    cap = None
    for r in range(36, top):
        if im[r, cols].min() < 215:
            cap = r; break
    val = v(top); se = None if cap is None else (v(cap) - val)
    res.append(dict(st=st, dpa=dpa, top=top, cap=cap, val=val, se=se, c0=c0, c1=c1))
    print(f"{st}: bar top row {top} -> {val:.2f}; stem top row {cap} -> SE {'-' if se is None else f'{se:.2f}'}")
tol = 1.0 / ppu

DID = "KIL13-F1D-WT"
URL = "https://doi.org/10.1104/pp.112.212191"
REF = "Kilambi et al. (2013) — Fig 1D WT"
EXP = "Kilambi 2013 | Ailsa Craig WT | on-vine harvests MG/BR/RR (35/40/49 DPA) | greenhouse 28 C day | Fig 1D"
BASE = ("AC WT = progenitor of TGRC hp1 (Ailsa Craig background); plain WT, not transgenic. Greenhouse, natural "
        "photoperiod, 28 +/- 1 C day / ambient night (Hyderabad, India); 3 randomised blocks x 3 rows x 5 plants; "
        "fruit from trusses 1-2 only; flowers tagged at anthesis. Stages by DPA: MG 35, BR 40, RR 49 DPA (on-vine; "
        "different fruit per stage). Assay after harvest: fruit enclosed in 250 mL air-tight boxes 4 h (temperature "
        "not stated), 1 mL headspace, Shimadzu GC-17A, Porapak T. n > 3, SE. Bar chart; panel only ~100 px tall, so "
        "tolerance is +/-1 px.")
APPL = "Support (stage series) - on-vine MG/BR/RR by DPA, 3 points, assay temperature unstated, low-resolution figure"
rows = []
for r in res:
    note = BASE + f" Stage: {r['st']} ({r['dpa']} DPA)."
    if r["st"] == "MG":
        note += " MG SE bar is ~1 px (stem barely visible)."
    rows.append({"Fruit": "Tomato Ailsa Craig WT", "Time (days)": str(r["dpa"]), "Ethylene (µL/kg/h)": fmt(r["val"]),
                 "Temp (°C)": "", "Std Dev": fmt(r["se"]), "Reference": REF, "Image Available?": "No",
                 "Time Origin": "Days after pollination (DPA, on-vine)", "Experiment": EXP, "Notes": note,
                 "Hue Angle": "", "Dataset ID": DID, "Measurement ID": mid(DID, r["dpa"]), "Image Match": "Representative only",
                 "Image QC": "Fig 1A photos of WT MG/BR/RR (uncalibrated, not analysed)", "Image Source": "", "Source URL": URL,
                 "Figure": "Fig 1D", "Original value": fmt(r["val"]), "Original units": "Ethylene (nL g-1 h-1)",
                 "Conversion": "x1 (nL g-1 h-1 = uL kg-1 h-1)", "Error type": "SE, n>3", "n": ">3",
                 "Colour metric": "", "Colour value": "",
                 "Extraction method": "Manual pixel digitisation (bar outline / stem top, automated row search)",
                 "Extraction tolerance": fmt(tol), "Lab group": "Sharma / Sreelakshmi lab, University of Hyderabad",
                 "Applicability": APPL})
write_rows("KIL13", rows)

# overlay of panel D
K = 6
crop = im[25:145, 600:751]
ov = cv2.resize(cv2.cvtColor(crop, cv2.COLOR_GRAY2BGR), None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC)
Y = lambda row: int(round((row - 25 + 0.5) * K))
X = lambda col: int(round((col - 600 + 0.5) * K))
cv2.line(ov, (X(620), Y(top_row)), (X(630), Y(top_row)), (0, 160, 0), 2)
cv2.line(ov, (X(620), Y(zero_row)), (X(630), Y(zero_row)), (0, 160, 0), 2)
for r in res:
    cv2.line(ov, (X(r["c0"]) - 8, Y(r["top"])), (X(r["c1"]) + 8, Y(r["top"])), (0, 0, 255), 2)
    if r["cap"] is not None:
        cv2.line(ov, (X(r["c0"]), Y(r["cap"])), (X(r["c1"]), Y(r["cap"])), (255, 0, 0), 2)
    cv2.putText(ov, f"{r['val']:.2f}", (X(r["c0"]) - 10, Y(r["top"]) - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
ov = cv2.copyMakeBorder(ov, 0, 30, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
cv2.putText(ov, "KIL13 Fig 1D WT: red = bar top, blue = SE stem top, green = 16 / 0 rows", (8, ov.shape[0] - 10),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 200), 1)
cv2.imwrite(os.path.join(OUT, "KIL13_overlay.png"), ov)
print("wrote overlay")
