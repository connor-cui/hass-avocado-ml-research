"""XU25: digitise Xu et al. (2025) Plant Biotechnol J 23:911, Fig 4d, wild type (cv. Ailsa Craig) teal circles.

Source: source_figures/XU25/PBI-23-911-g002.jpg (PMC, 709 x 870 px; only resolution available).
Outputs: digitised/XU25.csv, digitised/XU25_overlay.png

Method:
  * y ticks (inward, U.ticks_y cols 355-358, thr 180): 20, 15, 10, 5, 0 -> rows 216, 264, 312, 360, 407
    (9.6 px per nL g-1 h-1). Linear. x = categorical dpa labels (32, 35, 38, 41, 44).
  * WT = teal circles (BGR ~145,162,30). Start points picked on a 2x grid crop; centre = centroid of
    saturated teal pixels (G > 120, B > 100, R < 80) within +/-4 px (two iterations).
  * SE whiskers (light grey-teal): U.whisker_cap from 2 px above the marker centre on the grey image
    (non-white < 215): skips the marker, follows the narrow whisker, stops at the cap.
  * 32 dpa: printed "nd" (not detected); written as 0 with that note.

Run: & "C:\\Users\\cslha\\AppData\\Local\\Python\\pythoncore-3.12-64\\python.exe" -I -B "scripts\\ailsa_craig\\XU25_digitise.py"
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
import numpy as np
import ac_digitise_utils as U

SID = "XU25"
bgr, g = U.load(SID, "PBI-23-911-g002.jpg")
yr = U.ticks_y(g, 355, 358, 200, 420, thr=180, frac=0.6)
assert len(yr) == 5, yr
a, b, res = U.fit(yr, [20, 15, 10, 5, 0])
print("y map %.5f*row + %.3f (res %.4f)" % (a, b, res))
B_, G_, R_ = [bgr[:, :, i].astype(int) for i in range(3)]
teal = (G_ > 120) & (B_ > 100) & (R_ < 80)
tint = (G_ - R_ > 35)
starts = {32: (382.5, 407.5), 35: (440, 394), 38: (496.5, 286.5), 41: (554, 268), 44: (611.5, 288.5)}
rows, P, Bs = [], [], []
DS = "XU25-F4D-WT"
for dpa, (x, y) in starts.items():
    for _ in range(2):
        x, y, n = U.centroid(teal, x, y, 4)
    c, r0 = int(round(x)), int(round(y))
    top, nw = U.whisker_cap(g, c, r0 - 2, thr=215, half=7)
    v = max(a * y + b, 0.0)
    se = a * top + b - (a * y + b)
    if dpa == 32:
        v, se = 0.0, 0.0
    print("%d dpa: centre (%.1f, %.1f) n=%d -> %.2f, SE %.2f (cap row %d)" % (dpa, x, y, n, v, se, top))
    P.append((x - 330, y - 180, "%d %.2f" % (dpa, v)))
    Bs.append((x - 330, top - 180, y - 180))
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": dpa, "Ethylene (µL/kg/h)": "%.2f" % v, "Temp (°C)": "",
        "Std Dev": "%.2f" % se, "Reference": "Xu et al. (2025) — Fig 4d WT", "Image Available?": "No",
        "Time Origin": "Days after pollination (DPA); on-vine",
        "Experiment": "Xu 2025 | Ailsa Craig WT | untreated on-vine DPA series | plastic greenhouse, natural temperature | Fig 4d",
        "Notes": ("AC WT (parent of EMS mutant mut26), plastic-covered greenhouse under natural light and temperature, spring, "
                  "Shanghai. Freshly detached fruit weighed, held 3 h at room temperature, then sealed 3 h in airtight gas "
                  "collectors; 0.5 mL to Shimadzu GC-2010. Mean +/- SE of three biological replicates. Separate fruit per "
                  "stage. Breaker ~35-38 dpa (Fig 4c). %s" % ("Printed 'nd' (not detected) at 32 dpa; written as 0." if dpa == 32 else "")).strip(),
        "Dataset ID": DS, "Measurement ID": U.mid(DS, dpa, "WT"), "Image Match": "None",
        "Image QC": "No photo for this day", "Source URL": "https://doi.org/10.1111/pbi.14548",
        "Figure": "Fig 4d", "Original value": "nd" if dpa == 32 else "%.2f" % v, "Original units": "nl g-1 h-1 FW",
        "Conversion": "x1 (nL g-1 h-1 = µL kg-1 h-1)", "Error type": "SE, n = 3", "n": 3,
        "Extraction method": "colour-mask centroid (teal circles)", "Extraction tolerance": "0.25",
        "Lab group": "Ruohe Yin lab, Shanghai Jiao Tong University",
        "Applicability": "Support: on-vine DPA series (5 points), natural greenhouse temperature, low-res figure"})
print(U.write_csv(rows, SID))
print(U.overlay([(bgr[180:430, 330:709], P, Bs, "Fig 4d WT teal circles (red), SE caps (green)")], SID,
                "XU25 Xu et al. 2025 Fig 4d"))
