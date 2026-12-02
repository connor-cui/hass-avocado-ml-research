"""WU26: digitise Wu et al. (2026) Plant Cell (doi 10.1093/plcell/koag144), AC wild-type bars.

Sources (PMC13274654 figure JPEGs, the only resolution reachable without the OUP site):
    source_figures/WU26/koag144f1.jpg  (800 x 1148)  Fig 1f: on-vine fruit by DPA
    source_figures/WU26/koag144f2.jpg  (777 x 838)   Fig 2b, CON (air) panel: MG fruit after harvest
Outputs: digitised/WU26.csv, digitised/WU26_overlay.png

Method:
  * y axes: tick rows found automatically with U.ticks_y (dark band left of the axis line).
    Fig 1f: 5,4,3,2,1,0 -> rows 593.0, 635.5, 677.5, 720.0, 762.5, 804.5 (42.3 px/unit).
    Fig 2b CON: 12, 8, 4, 0 -> rows 432.0, 483.0, 533.5, 584.0 (12.67 px/unit).
  * WT = dark grey bars (BGR ~127,127,127; first bar of each group; legend "WT").
    Bar column centres were located with a grey-fill mask (110-145, neutral) and checked on
    enlarged grid crops. Bar top = top of the grey fill minus 1 px (the black outline row).
  * SD whisker: U.whisker_cap walks up from the bar outline along the narrow whisker to the
    first wide row (cap); significance letters sit just above some caps, so every cap was
    checked on the overlay.
  * x: categorical groups (DPA or days of treatment), assigned by group order.

Run: & "C:\\Users\\cslha\\AppData\\Local\\Python\\pythoncore-3.12-64\\python.exe" -I -B "scripts\\ailsa_craig\\WU26_digitise.py"
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
import ac_digitise_utils as U

SID = "WU26"
URL = "https://doi.org/10.1093/plcell/koag144"
LAB = "Xian Li / Xiaoyong Zhao, Zhejiang University (Hangzhou)"
COMMON = ("AC WT (parent of CRISPR Slsec1/Slspy lines), greenhouse 16 h 25 C / 8 h 20 C, 70% RH; flowers tagged "
          "at anthesis. Assay: fruit in 200 mL sealed container 2 h, 10 mL headspace, GC-FID (Varian 3300, alumina). "
          "Mean +/- SD, n = 3 biological replicates x 4 fruit. ")

panels, rows = [], []


def do_panel(fname, yt_args, vals, base_row, cols, labels, fill_base, dsid, fig, origin, temp, notes, app, times,
             crop, sub):
    bgr, g = U.load(SID, fname)
    yr = U.ticks_y(g, *yt_args, thr=170, frac=0.5)
    assert len(yr) == len(vals), yr
    a, b, res = U.fit(yr, vals)
    print(fig, "y map %.5f*row + %.4f, tick residual %.4f" % (a, b, res))
    m = U.grey_fill(bgr, 112, 145, 10)
    P, B = [], []
    for c, lab, t in zip(cols, labels, times):
        ft = U.fill_top(m, c, fill_base, fill_base - 400)
        top = ft - 1
        cap, n = U.whisker_cap(g, c, top)
        v = a * top + b
        sd = a * cap + b - v
        print("  %s: col %d fill %d top %d cap %d (%d whisker rows) -> %.2f +/- %.2f" % (lab, c, ft, top, cap, n, v, sd))
        P.append((c - crop[0], top - crop[1], "%s %.2f" % (lab, v)))
        B.append((c - crop[0], cap - crop[1], top - crop[1]))
        rows.append({
            "Fruit": "Tomato Ailsa Craig WT", "Time (days)": t, "Ethylene (µL/kg/h)": "%.2f" % max(v, 0),
            "Temp (°C)": temp, "Std Dev": "%.2f" % sd,
            "Reference": "Wu et al. (2026) — %s WT" % fig, "Image Available?": "No", "Time Origin": origin,
            "Experiment": "Wu 2026 | Ailsa Craig WT | %s | %s | %s" % (sub, "%s °C" % temp if temp != "" else "greenhouse", fig),
            "Notes": COMMON + notes + ("" if t != "" else " Stage: %s." % lab),
            "Dataset ID": dsid, "Measurement ID": U.mid(dsid, t if t != "" else lab, "WT"), "Image Match": "None",
            "Image QC": "No photo for this day", "Source URL": URL, "Figure": fig,
            "Original value": "%.2f" % v, "Original units": "µL·kg-1·h-1",
            "Conversion": "x1 (already µL kg-1 h-1)", "Error type": "SD, n = 3 (x4 fruit)", "n": 3,
            "Extraction method": "Manual pixel digitisation (bar-fill mask + whisker walk)",
            "Extraction tolerance": "%.2f" % abs(a * 1.5), "Lab group": LAB, "Applicability": app})
    panels.append((bgr[crop[1]:crop[3], crop[0]:crop[2]], P, B, sub))


# Fig 1f: on-vine fruit sampled by DPA (34..50); breaker of WT at 37 DPA (Fig 1e)
do_panel("koag144f1.jpg", (72, 76, 580, 880), [5, 4, 3, 2, 1, 0], 804.5,
         [86, 133, 177, 222, 268, 314, 359], ["34DPA", "37DPA", "40DPA", "42DPA", "45DPA", "47DPA", "50DPA"],
         802, "WU26-F1F-WT", "Fig 1f", "Days after pollination (DPA); on-vine; WT breaker at 37 DPA (Fig 1e)", "",
         "On-vine fruit harvested at each DPA and assayed (separate fruit per stage). Greenhouse temperature cycle "
         "25/20 C. WT breaker at 37 DPA (Fig 1e).",
         "Support: on-vine DPA series, 7 points, greenhouse temperature",
         [34, 37, 40, 42, 45, 47, 50], (40, 570, 400, 830), "Fig 1f on-vine (DPA)")

# Fig 2b CON: MG fruit, air control, kept at 25 C, days after treatment start
do_panel("koag144f2.jpg", (293, 296, 420, 600), [12, 8, 4, 0], 584.0,
         [305, 343, 381, 419, 457, 495], ["d0", "d2", "d4", "d7", "d10", "d15"],
         581, "WU26-F2B-CON", "Fig 2b CON", "Days after harvest at MG (start of air control treatment, 25 C)", 25,
         "Detached MG fruit (DPA not stated) held in SEALED containers at 25 C; 'gas environments were replenished "
         "every 24 h for 3 cycles' (air for CON), so own ethylene accumulated in the container for the first 3 d. "
         "WT reached breaker after 2 d of storage. Bars only; low-resolution figure (1 px = 0.08 units).",
         "Support: detached 25 C, 6 points, but sealed-container air control for 3 d and coarse figure",
         [0, 2, 4, 7, 10, 15], (290, 420, 530, 600), "Fig 2b CON (MG fruit, air, 25 C)")

print(U.write_csv(rows, SID))
print(U.overlay(panels, SID, "WU26 Wu et al. 2026 - WT bar tops (red) and SD caps (green)"))
