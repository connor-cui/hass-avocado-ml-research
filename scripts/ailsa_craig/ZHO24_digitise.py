"""ZHO24: digitise Zhou et al. (2024) Hortic Res 11:uhae234 (SlHDA7), Fig 3B, wild type (cv. Ailsa Craig) red bars.

Source: source_figures/ZHO24/uhae234f3.jpg (PMC, 666 x 676 px; only resolution reachable).
Outputs: digitised/ZHO24.csv, digitised/ZHO24_overlay.png

Method:
  * y ticks (U.ticks_y cols 419-421, thr 200): 20, 16, 12, 8, 4, 0 -> rows 16.5, 52.5, 89.5, 125.5, 161.5,
    197.5 (9.05 px per printed unit). Linear.
  * WT = red bars (BGR ~29,30,218), first bar of each dpa group. Red mask (R > 120, R - G > 130,
    R - B > 130; excludes the orange bars) -> U.bars; top = fill top - 1 px (outline). SD cap by U.whisker_cap in the whisker
    column (dark pixels 3 rows above the bar); 36 and 39 dpa caps read by eye on 12x crops
    (rows 145.4 and 108.3) because the 2-4 px whiskers are too faint for the walk.
  * Printed unit "ul g-1 h-1" would mean 5,600-13,500 uL kg-1 h-1, ~1000x any tomato value; the
    Ethylene column is left blank and the likely nL g-1 h-1 reading is given in Notes.

Run: & "C:\\Users\\cslha\\AppData\\Local\\Python\\pythoncore-3.12-64\\python.exe" -I -B "scripts\\ailsa_craig\\ZHO24_digitise.py"
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
import numpy as np
import ac_digitise_utils as U

SID = "ZHO24"
bgr, g = U.load(SID, "uhae234f3.jpg")
yr = U.ticks_y(g, 419, 421, 5, 200, thr=200, frac=0.5)
assert len(yr) == 6, yr
a, b, res = U.fit(yr, [20, 16, 12, 8, 4, 0])
print("y map %.5f*row + %.3f (res %.4f)" % (a, b, res))
B_, G_, R_ = [bgr[:, :, i].astype(int) for i in range(3)]
red = (R_ > 120) & (R_ - G_ > 130) & (R_ - B_ > 130)  # excludes the orange SlHDA7-47 bars
found = U.bars(red, 430, 660, 60, 195, min_width=4, min_height=5)
print("red bars:", found)
assert len(found) == 3, found
rows, P, Bs = [], [], []
DS = "ZHO24-F3B-WT"
# cap rows read by eye on 12x grid crops (cap = centre of the grey cap row)
MANUAL_CAP = {36: 145.4, 39: 108.3}
for (c0, c1, ft), dpa in zip(found, [36, 39, 42]):
    c = (c0 + c1) // 2
    top = ft - 1
    dk = np.nonzero(g[top - 3, c - 6:c + 7] < 150)[0]
    wc = c - 6 + int(round(dk.mean())) if len(dk) else c
    cap, nw = U.whisker_cap(g, wc, top, thr=150, half=6)
    if dpa in MANUAL_CAP:  # whisker too short / faint for the walk at this resolution
        cap = MANUAL_CAP[dpa]
    v = a * top + b
    sd = a * cap + b - v
    print("%d dpa: cols %d-%d top %d cap %d (%d) -> %.2f +/- %.2f" % (dpa, c0, c1, top, cap, nw, v, sd))
    P.append((c - 370, top, "%d %.2f" % (dpa, v)))
    Bs.append((c - 370, cap, top))
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": dpa, "Ethylene (µL/kg/h)": "", "Temp (°C)": "",
        "Std Dev": "", "Reference": "Zhou et al. (2024) — Fig 3B WT", "Image Available?": "No",
        "Time Origin": "Days after pollination (DPA); on-vine",
        "Experiment": "Zhou 2024 | Ailsa Craig WT | untreated on-vine DPA series | greenhouse 23 °C | Fig 3B",
        "Notes": ("AC WT (SlHDA7 OE and CRISPR lines in AC), greenhouse with natural light, 23 C, 16 h/8 h. Fruit at %d dpa. "
                  "Mean +/- SD, n = 3. Printed unit 'ul g-1 h-1' is ~1000x too high for tomato; if nL g-1 h-1 was meant, "
                  "value = %.2f +/- %.2f uL kg-1 h-1. Ethylene left blank. Assay method: see review." % (dpa, v, sd)),
        "Dataset ID": DS, "Measurement ID": U.mid(DS, dpa, "WT"), "Image Match": "None",
        "Image QC": "No photo for this day", "Source URL": "https://doi.org/10.1093/hr/uhae234",
        "Figure": "Fig 3B", "Original value": "%.2f" % v, "Original units": "µl g-1 h-1",
        "Conversion": "not converted: printed unit implausible (see Notes)",
        "Error type": "SD, n = 3 (original units %.2f)" % sd, "n": 3,
        "Extraction method": "colour-mask bar top + whisker walk", "Extraction tolerance": "0.15 (printed units)",
        "Lab group": "Guoxiang Jiang / Hongxia Qu, South China Botanical Garden, CAS (Guangzhou)",
        "Applicability": "Support: on-vine DPA series (3 points, rising only); unit label suspect"})
print(U.write_csv(rows, SID))
print(U.overlay([(bgr[0:215, 370:666], P, Bs, "Fig 3B WT red bars (red), SD caps (green)")], SID,
                "ZHO24 Zhou et al. 2024 Fig 3B"))
