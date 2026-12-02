"""WAN21B: digitise Wang Y et al. (2021) Molecular Horticulture 1:9 (SlDof1), Fig 2F, wild type (cv. Ailsa Craig).

Source: source_figures/WAN21B/43897_2021_11_Fig2_HTML_full.png (Springer 'full', 1946 x 1850 px).
Outputs: digitised/WAN21B.csv, digitised/WAN21B_overlay.png

Method:
  * y ticks (grey, outward; U.ticks_y cols 1375-1379, thr 210): 140..0 by 20 ->
    rows 1382.5, 1440.5, 1498.0, 1556.0, 1613.0, 1670.5, 1727.5, 1785.5 (2.877 px/unit). Linear.
  * x = categorical dpa labels 35, 38, 41, 44 (one WT marker each).
  * WT = dark-red filled circles (BGR 0,0,128). Centre = centroid of the colour mask within +/-12 px
    of an eye-picked start (two iterations). The smooth WT curve is a spline through the markers.
  * SD whiskers (black): U.whisker_cap from the top edge of the marker; checked on the overlay.

Run: & "C:\\Users\\cslha\\AppData\\Local\\Python\\pythoncore-3.12-64\\python.exe" -I -B "scripts\\ailsa_craig\\WAN21B_digitise.py"
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
import numpy as np
import ac_digitise_utils as U

SID = "WAN21B"
bgr, g = U.load(SID, "43897_2021_11_Fig2_HTML_full.png")
yr = U.ticks_y(g, 1375, 1379, 1370, 1810, thr=210, frac=0.6)
assert len(yr) == 8, yr
a, b, res = U.fit(yr, [140, 120, 100, 80, 60, 40, 20, 0])
print("y map %.5f*row + %.3f (res %.4f)" % (a, b, res))
B_, G_, R_ = [bgr[:, :, i].astype(int) for i in range(3)]
red = (R_ >= 100) & (R_ <= 170) & (G_ < 45) & (B_ < 45)
starts = {35: (1413, 1686), 38: (1575, 1585), 41: (1735, 1430), 44: (1895, 1613)}
rows, P, Bs = [], [], []
DS = "WAN21B-F2F-WT"
for dpa, (x, y) in starts.items():
    for _ in range(2):
        x, y, n = U.centroid(red, x, y, 12)
    ys = np.nonzero(red[int(y) - 15:int(y) + 16, int(x) - 2:int(x) + 3].any(axis=1))[0]
    mtop = int(y) - 15 + int(ys.min())
    c = int(round(x))
    cap, nw = U.whisker_cap(g, c, mtop - 1, thr=120, half=10)
    v = a * y + b
    sd = a * cap + b - v if nw > 0 else 0.0
    print("%d dpa: (%.1f, %.1f) n=%d -> %.1f; marker top %d cap %d (%d rows) SD %.1f" % (dpa, x, y, n, v, mtop, cap, nw, sd))
    P.append((x - 1300, y - 1340, "%d %.1f" % (dpa, v)))
    Bs.append((x - 1300, cap - 1340, y - 1340))
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": dpa, "Ethylene (µL/kg/h)": "%.1f" % v, "Temp (°C)": "",
        "Std Dev": "%.1f" % sd, "Reference": "Wang Y et al. (2021) — Fig 2F WT", "Image Available?": "No",
        "Time Origin": "Days after pollination (DPA); on-vine",
        "Experiment": "Wang Y 2021 | Ailsa Craig WT | untreated on-vine DPA series | greenhouse | Fig 2F",
        "Notes": ("AC WT (SlDof1 RNAi lines transformed into AC). Fruit at 35, 38, 41, 44 dpa (Fig 2B photos: 35 dpa MG, "
                  "38 breaker/turning, 41 red, 44 deep red). Mean +/- SD of three replicates. Values (peak ~124 uL kg-1 h-1) "
                  "are ~10x higher than most AC reports; unit as printed. Five fruit sealed 2 h in a jar at room temperature, 1 mL to SQ-206 GC-FID; glasshouse 25 C, 16 h light; WT seed from J. Giovannoni. Smooth line is a "
                  "spline through the means."),
        "Dataset ID": DS, "Measurement ID": U.mid(DS, dpa, "WT"), "Image Match": "None",
        "Image QC": "No photo for this day", "Source URL": "https://doi.org/10.1186/s43897-021-00011-y",
        "Figure": "Fig 2F", "Original value": "%.1f" % v, "Original units": "µl kg-1 h-1",
        "Conversion": "x1", "Error type": "SD, n = 3", "n": 3,
        "Extraction method": "colour-mask centroid (dark-red circles)", "Extraction tolerance": "1.0",
        "Lab group": "Guozheng Qin lab, Institute of Botany, CAS (Beijing)",
        "Applicability": "Support: on-vine DPA series (4 points); absolute level suspiciously high"})
print(U.write_csv(rows, SID))
print(U.overlay([(bgr[1340:1830, 1300:1946], P, Bs, "Fig 2F WT dark-red circles (red cross), SD caps (green)")], SID,
                "WAN21B Wang Y et al. 2021 Fig 2F"))
