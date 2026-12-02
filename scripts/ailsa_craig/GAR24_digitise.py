"""GAR24: digitise Garcia et al. (2024) Sci Rep 14:21362, Fig 4B, control (C) treatment box plots, cv. Ailsa Craig.

Source: source_figures/GAR24/41598_2024_71792_Fig4_HTML_full.png (Springer 'full', 2006 x 677 px).
Outputs: digitised/GAR24.csv, digitised/GAR24_overlay.png

Method:
  * y: labelled gridlines/ticks (U.ticks_y cols 1065-1070): 15, 10, 5, 0 -> rows 118, 290, 461, 632
    (34.3 px per nL g-1 h-1). Linear.
  * Control (C) = blue boxes (BGR ~255,157,97), third box in each day group D1-D4. Blue column runs
    give each box; inside it, rows where a dark line (grey < 90) spans > 70 % of the box width are
    Q3, median, Q1 (top to bottom). Where the thick median line touches a box edge (D3, D4) the
    thicker run gives the median (centre) and the merged quartile (outer edge). Whiskers not extracted.
  * D1..D4 = consecutive daily measurements of the same detached breaker fruit (harvest day + 1 ...).

Run: & "C:\\Users\\cslha\\AppData\\Local\\Python\\pythoncore-3.12-64\\python.exe" -I -B "scripts\\ailsa_craig\\GAR24_digitise.py"
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
import numpy as np
import ac_digitise_utils as U

SID = "GAR24"
bgr, g = U.load(SID, "41598_2024_71792_Fig4_HTML_full.png")
yr = U.ticks_y(g, 1065, 1070, 20, 650, thr=200, frac=0.6)
assert len(yr) == 4, yr
a, b, res = U.fit(yr, [15, 10, 5, 0])
print("y map %.5f*row + %.3f (res %.4f)" % (a, b, res))
B_, G_, R_ = [bgr[:, :, i].astype(int) for i in range(3)]
blue = (B_ > 200) & (G_ > 120) & (G_ < 190) & (R_ < 140)
cnt = blue[20:632, 1080:1830].sum(axis=0)
cols = np.nonzero(cnt >= 5)[0] + 1080
blocks = [blk for blk in np.split(cols, np.nonzero(np.diff(cols) > 2)[0] + 1) if len(blk) >= 15]
print("blue boxes:", [(int(k[0]), int(k[-1])) for k in blocks])
assert len(blocks) == 4, len(blocks)
rows, P, Bs = [], [], []
DS = "GAR24-F4B-C"
for k, day in zip(blocks, [1, 2, 3, 4]):
    x0, x1 = int(k[0]) + 3, int(k[-1]) - 3
    d = g[20:632, x0:x1 + 1] < 90
    full = d.mean(axis=1) > 0.7
    lines = U.runs(full, 20)
    merged = ""
    if len(lines) == 2:
        # median line touches Q1 or Q3: the thicker run holds the median; use its centre for the
        # median and its outer edge for the merged quartile
        idx = np.nonzero(full)[0] + 20
        runs_ = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1)
        thick = max(range(2), key=lambda i: len(runs_[i]))
        if thick == 1:
            q3, med, q1 = lines[0], lines[1], float(runs_[1][-1])
            merged = "median line merged with Q1 edge"
        else:
            q3, med, q1 = float(runs_[0][0]), lines[0], lines[1]
            merged = "median line merged with Q3 edge"
        print("D%d: %s (runs %s)" % (day, merged, [(int(r[0]), int(r[-1])) for r in runs_]))
    else:
        assert len(lines) == 3, (day, lines)
        q3, med, q1 = lines
    vm, v3, v1 = a * med + b, a * q3 + b, a * q1 + b
    print("D%d: Q3 %.2f median %.2f Q1 %.2f" % (day, v3, vm, v1))
    xc = (x0 + x1) / 2
    P.append((xc - 1000, med, "D%d %.2f" % (day, vm)))
    Bs.append((xc - 1000, q3, q1))
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": day, "Ethylene (µL/kg/h)": "%.2f" % vm, "Temp (°C)": "",
        "Std Dev": "", "Reference": "Garcia et al. (2024) — Fig 4B control (C)", "Image Available?": "No",
        "Time Origin": "Days after harvest at breaker (D1 = first measurement, the day after harvest); lab bench",
        "Experiment": "Garcia 2024 | Ailsa Craig WT | control potting treatment (C), detached breaker fruit | lab bench (room temp.) | Fig 4B",
        "Notes": ("AC from the USDA-ARS germplasm collection (Ithaca); greenhouse trial, 13 weeks; control (C) = no "
                  "vermicompost inoculant. One breaker fruit per plant (n = 5 plants), left on the lab bench overnight, then "
                  "sealed 3 h in a 250 mL mason jar daily for four days (same fruit, repeated measures), 1 mL to Agilent "
                  "6850 GC-FID, normalised to fruit mass. Box plot: median %.2f, IQR %.2f-%.2f. Room temperature not "
                  "stated." % (vm, v1, v3)),
        "Dataset ID": DS, "Measurement ID": U.mid(DS, day, "C"), "Image Match": "None",
        "Image QC": "No photo for this day", "Source URL": "https://doi.org/10.1038/s41598-024-71792-7",
        "Figure": "Fig 4B", "Original value": "%.2f" % vm, "Original units": "nL / g fruit / hour",
        "Conversion": "x1 (nL g-1 h-1 = µL kg-1 h-1); value = box median",
        "Error type": "box plot (median, IQR), n = 5 fruit", "n": 5,
        "Extraction method": "Manual pixel digitisation (box-edge line detection)", "Extraction tolerance": "0.06",
        "Lab group": "Kao-Kniffin lab, Cornell (with J. Giovannoni, USDA-ARS/BTI)",
        "Applicability": "Support: detached breaker fruit, 4 daily points, room temperature unstated, n = 5"})
print(U.write_csv(rows, SID))
print(U.overlay([(bgr[0:677, 1000:1850], P, Bs, "Fig 4B control (C) boxes: median (red), IQR (green)")], SID,
                "GAR24 Garcia et al. 2024 Fig 4B"))
