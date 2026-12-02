"""ADA21: digitise Adaskaveg et al. (2021) Front Plant Sci 12:647035, Fig 3C, wild type box plots.

Source: source_figures/ADA21/fpls-12-647035-g003_frontiers.jpg (Frontiers image_m, 3369 x 4965 px).
Outputs: digitised/ADA21.csv, digitised/ADA21_overlay.png

Method:
  * y ticks (U.ticks_y on cols 255-275, outward ticks): 15, 10, 5, 0 -> rows 3138.0, 3346.0, 3555.0,
    3762.0 (41.6 px/unit). Linear.
  * WT boxes are the first three boxes (MG light, RR mid grey, OR dark grey; legend under panel).
    For each box, rows where a dark line (grey < 90) spans > 80 % of the box columns are the
    box edges and the median: MG cols 310-375, RR 410-475, OR 508-575.
    Rows (Q3, median, Q1): MG 3664.0/3698.0/3724.0; RR 3252.5/3378.5/3433.0; OR 3446.0/3527.5/3551.0.
  * Whiskers not extracted (significance letters sit on the whisker line).
  * Printed unit "nL kg-1 fresh weight h-1" is ~1000x too low for ripening tomato (would give
    0.009 uL kg-1 h-1 at RR); the Ethylene column is left blank and the issue explained.

Run: & "C:\\Users\\cslha\\AppData\\Local\\Python\\pythoncore-3.12-64\\python.exe" -I -B "scripts\\ailsa_craig\\ADA21_digitise.py"
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
import numpy as np
import ac_digitise_utils as U

SID = "ADA21"
bgr, g = U.load(SID, "fpls-12-647035-g003_frontiers.jpg")
yr = U.ticks_y(g, 255, 275, 3000, 3900, thr=120, frac=0.6)
assert len(yr) == 4, yr
a, b, res = U.fit(yr, [15, 10, 5, 0])
print("y map %.5f*row + %.3f (res %.4f)" % (a, b, res))

boxes = {"MG": (310, 375, 37), "RR": (410, 475, 50), "OR": (508, 575, 57)}
rows, P, B = [], [], []
DS = "ADA21-F3C-WT"
for st, (x0, x1, dpa) in boxes.items():
    d = g[3050:3782, x0:x1] < 90
    lines = U.runs(d.mean(axis=1) > 0.8, 3050)
    assert len(lines) == 3, (st, lines)
    q3, med, q1 = lines
    vm, v3, v1 = a * med + b, a * q3 + b, a * q1 + b
    print("%s: Q3 %.2f median %.2f Q1 %.2f" % (st, v3, vm, v1))
    xc = (x0 + x1) / 2
    P.append((xc - 150, med - 2950, "%s med %.2f" % (st, vm)))
    B.append((xc - 150, q3 - 2950, q1 - 2950))
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": dpa, "Ethylene (µL/kg/h)": "", "Temp (°C)": "",
        "Std Dev": "", "Reference": "Adaskaveg et al. (2021) — Fig 3C WT %s" % st, "Image Available?": "No",
        "Time Origin": "Days after pollination (DPA); on-vine (field); MG 37, RR 50, OR 57 DPA",
        "Experiment": "Adaskaveg 2021 | Ailsa Craig WT | field-grown on-vine stages | Davis CA field | Fig 3C",
        "Notes": ("Stage: %s (%d dpa). Field-grown AC (Davis, CA; seasons 2016-2018, 2020), fruit tagged at 10 dpa, "
                  "harvested at stage and assayed the same day: 5-7 fruit per 1-L jar, 60 min, 3 mL headspace, "
                  "Shimadzu GC-8A. Box plot of >= 5 replicate jars pooled over seasons (legend n = 5-45). Median "
                  "%.2f, IQR %.2f-%.2f in printed units. Printed unit 'nL kg-1 fresh weight h-1' is implausible "
                  "(x1000 too low for tomato); if nL g-1 h-1 was meant, median = %.2f uL kg-1 h-1. Ethylene left blank." %
                  (st, dpa, vm, v1, v3, vm)),
        "Dataset ID": DS, "Measurement ID": U.mid(DS, dpa, "WT"), "Image Match": "None",
        "Image QC": "No photo for this day", "Source URL": "https://doi.org/10.3389/fpls.2021.647035",
        "Figure": "Fig 3C", "Original value": "%.2f" % vm, "Original units": "nL kg-1 fresh weight h-1",
        "Conversion": "not converted: printed unit implausible (see Notes); value is the box median",
        "Error type": "box plot (median, IQR); n = 5-45 replicate jars", "n": "5-45",
        "Extraction method": "Manual pixel digitisation (box-edge line detection)",
        "Extraction tolerance": "%.2f" % abs(a * 2), "Lab group": "Blanco-Ulate lab, UC Davis",
        "Applicability": "Support: field on-vine stages (3), box medians, unit label suspect"})
print(U.write_csv(rows, SID))
print(U.overlay([(bgr[2950:3800, 150:900], P, B, "Fig 3C WT boxes: median (red), Q1-Q3 (green)")], SID,
                "ADA21 Adaskaveg et al. 2021 Fig 3C"))
