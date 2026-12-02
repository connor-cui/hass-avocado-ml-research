"""WAN21A: digitise Wang W et al. (2021) Hortic Res 8:83 (SlHY5), Fig 5c, wild type (cv. Ailsa Craig) pink bars.

Source: source_figures/WAN21A/41438_2021_523_Fig5_HTML_full.png (Springer 'full', 1350 x 1454 px).
Outputs: digitised/WAN21A.csv, digitised/WAN21A_overlay.png

Method:
  * y ticks (outward, U.ticks_y cols 815-822): 6..0 -> rows 89.0, 141.0, 194.0, 246.0, 298.5, 351.0, 403.0
    (52.3 px per nL g-1 h-1). Linear.
  * WT = pink bars (BGR 160,160,255), first bar of each group (39 and 42 DPA). Bars found with a pink
    mask (U.bars); top = fill top - 1 px (black outline). SD cap by U.whisker_cap in the whisker
    column (dark pixels 4 rows above the bar; the whisker is not at the mask centre).

Run: & "C:\\Users\\cslha\\AppData\\Local\\Python\\pythoncore-3.12-64\\python.exe" -I -B "scripts\\ailsa_craig\\WAN21A_digitise.py"
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
import ac_digitise_utils as U

SID = "WAN21A"
bgr, g = U.load(SID, "41438_2021_523_Fig5_HTML_full.png")
yr = U.ticks_y(g, 815, 822, 70, 420, thr=120, frac=0.6)
assert len(yr) == 7, yr
a, b, res = U.fit(yr, [6, 5, 4, 3, 2, 1, 0])
print("y map %.5f*row + %.3f (res %.4f)" % (a, b, res))
B_, G_, R_ = [bgr[:, :, i].astype(int) for i in range(3)]
pink = (R_ > 225) & (G_ > 130) & (G_ < 195) & (B_ > 130) & (B_ < 195)
found = U.bars(pink, 835, 1300, 80, 401, min_width=20)
print("pink bars:", found)
assert len(found) >= 2
rows, P, Bs = [], [], []
DS = "WAN21A-F5C-WT"
for (c0, c1, ft), dpa in zip(found[:2], [39, 42]):
    c = (c0 + c1) // 2
    top = ft - 1
    # whisker column: dark pixels 4 rows above the bar outline, within +/-15 px of the mask centre
    import numpy as np
    dk = np.nonzero(g[top - 4, c - 15:c + 16] < 120)[0]
    wc = c - 15 + int(round(dk.mean())) if len(dk) else c
    cap, nw = U.whisker_cap(g, wc, top, thr=120, half=14)
    v = a * top + b
    sd = a * cap + b - v
    print("%d DPA: cols %d-%d top %d cap %d (%d) -> %.2f +/- %.2f" % (dpa, c0, c1, top, cap, nw, v, sd))
    P.append((c - 780, top - 60, "%d DPA %.2f" % (dpa, v)))
    Bs.append((c - 780, cap - 60, top - 60))
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": dpa, "Ethylene (µL/kg/h)": "%.2f" % v, "Temp (°C)": "",
        "Std Dev": "%.2f" % sd, "Reference": "Wang W et al. (2021) — Fig 5c WT", "Image Available?": "No",
        "Time Origin": "Days after pollination (DPA); on-vine (39 = Br, 42 = Or on average)",
        "Experiment": "Wang W 2021 | Ailsa Craig WT | untreated on-vine DPA series | greenhouse | Fig 5c",
        "Notes": ("AC WT (seed from J. Giovannoni, BTI); Slhy5 CRISPR lines in AC. Greenhouse, standard culture; flowers "
                  "tagged at anthesis; WT MG/Br/Or/RR = 36/39/42/45 DPA on average. Fruit harvested at %d DPA. Ethylene "
                  "assay not described in this paper (same Qin lab as WAN21B: 5 fruit sealed 2 h in a jar at room "
                  "temperature, GC-FID - assumed, not stated here). Mean +/- SD of three independent experiments. "
                  "Only 2 points." % dpa),
        "Dataset ID": DS, "Measurement ID": U.mid(DS, dpa, "WT"), "Image Match": "None",
        "Image QC": "No photo for this day", "Source URL": "https://doi.org/10.1038/s41438-021-00523-0",
        "Figure": "Fig 5c", "Original value": "%.2f" % v, "Original units": "nl g-1 hr-1",
        "Conversion": "x1 (nL g-1 h-1 = µL kg-1 h-1)", "Error type": "SD, n = 3 experiments", "n": 3,
        "Extraction method": "colour-mask bar top + whisker walk", "Extraction tolerance": "0.03",
        "Lab group": "Guozheng Qin lab, Institute of Botany, CAS (Beijing)",
        "Applicability": "Support: 2 on-vine points (Br, Or) only"})
print(U.write_csv(rows, SID))
print(U.overlay([(bgr[60:460, 780:1320], P, Bs, "Fig 5c WT pink bars (red), SD caps (green)")], SID,
                "WAN21A Wang W et al. 2021 Fig 5c"))
