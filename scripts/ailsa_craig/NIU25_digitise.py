"""NIU25: digitise Niu et al. (2025) PNAS 122:e2422798122, Fig 3C, wild type AC bars (25/34/38/45 dpa).

Source: source_figures/NIU25/pnas.2422798122fig03.jpg (PMC, 4205 x 3051 px).
Outputs: digitised/NIU25.csv, digitised/NIU25_overlay.png

Method:
  * y ticks (U.ticks_y cols 310-330): 15, 10, 5, 0 -> rows 1561.0, 1901.0, 2241.0, 2582.0 (68.0 px/unit).
  * AC group = first group (x 350-650). Bars located by colour masks: 25 dpa blue, 34 dpa orange
    (BGR ~3,32,166), 38 dpa magenta (~119,2,127), 45 dpa green (~4,65,15). Bar top = topmost
    row of the fill in the bar's central columns (walk up from the baseline).
  * The open replicate circles cover the bar centres and the SD whiskers (and the '***' bracket line
    joins the 38 dpa bar), so bar tops are read 4 px inside the bar's left edge and SD is not read.
  * Axis unit "ng L-1 h-1" is a headspace accumulation rate, not per fruit mass; SI methods (jar
    volume, fruit mass) could not be downloaded (PMC served a JavaScript download page), so the
    Ethylene column is left blank; original values are kept.

Run: & "C:\\Users\\cslha\\AppData\\Local\\Python\\pythoncore-3.12-64\\python.exe" -I -B "scripts\\ailsa_craig\\NIU25_digitise.py"
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
import numpy as np
import ac_digitise_utils as U

SID = "NIU25"
bgr, g = U.load(SID, "pnas.2422798122fig03.jpg")
yr = U.ticks_y(g, 310, 330, 1500, 2620, thr=120, frac=0.6)
assert len(yr) == 4, yr
a, b, res = U.fit(yr, [15, 10, 5, 0])
print("y map %.5f*row + %.3f (res %.4f)" % (a, b, res))
B_, G_, R_ = [bgr[:, :, i].astype(int) for i in range(3)]
masks = {
    25: (B_ > 120) & (G_ < 120) & (R_ < 90),                    # blue
    34: (R_ > 120) & (G_ < 90) & (B_ < 60),                     # orange/red-brown
    38: (R_ > 90) & (B_ > 80) & (G_ < 60),                      # magenta
    45: (G_ > 40) & (G_ > R_ + 25) & (G_ > B_ + 25),            # green
}
base = 2562  # just above the x-axis line (rows 2564-2588)
rows, P, Bs = [], [], []
DS = "NIU25-F3C-WT"
for dpa, m in masks.items():
    if dpa == 25:
        # 25 dpa bar is covered by its own replicate circles; only blue fill specks are visible
        # (rows 2568-2576, cols ~372-410). Top = highest visible blue row; no whisker readable.
        ys, xs = np.nonzero(m[2540:2582, 360:425])
        top, c = 2540 + int(ys.min()), 360 + int(xs.mean())
        cap, n = top, 0
        blk = xs
        print("25 dpa: hidden bar, highest blue row", top)
    else:
        sub = m[1700:base, 350:650]
        cols = np.nonzero(sub.sum(axis=0) >= 3)[0]
        if len(cols) == 0:
            raise SystemExit("no bar for %d" % dpa)
        blocks = np.split(cols, np.nonzero(np.diff(cols) > 3)[0] + 1)
        blk = 350 + max(blocks, key=len) - 350
        c = 350 + int(blk.mean())
        # replicate circles cover the bar centre, so read the fill top near the bar's left edge
        top = U.fill_top(m, 350 + int(blk.min()) + 4, base, 1600)
        cap, n = top, 0  # whisker hidden under the replicate circles / bracket line (not read)
    v = a * top + b
    sd = a * cap + b - v
    print("%d dpa: c %d top %d cap %d (%d) -> %.2f +/- %.2f" % (dpa, c, top, cap, n, v, sd))
    P.append((c - 250, top - 1450, "%ddpa %.2f" % (dpa, v)))
    Bs.append((c - 250, cap - 1450, top - 1450))
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": dpa, "Ethylene (µL/kg/h)": "", "Temp (°C)": "",
        "Std Dev": "",  # SD whiskers hidden "Reference": "Niu et al. (2025) — Fig 3C AC", "Image Available?": "No",
        "Time Origin": "Days after pollination (DPA); on-vine; ripening onset ~34-38 dpa",
        "Experiment": "Niu 2025 | Ailsa Craig WT | untreated on-vine DPA series | greenhouse 25/22 °C | Fig 3C",
        "Notes": ("AC WT (parent of CRISPR dml2, rin-cr, ful1 lines), condition-controlled greenhouse 16 h 25 C / 8 h 22 C, "
                  "80%% RH. Fruit sampled at %d dpa (separate fruit per stage). Mean +/- SD, n = 3. Axis 'ng L-1 h-1' = "
                  "headspace ethylene per litre per hour, not per kg fruit; assay details are in the SI Appendix, which "
                  "could not be downloaded, so no conversion. Original value %.2f ng L-1 h-1; SD whiskers hidden by replicate circles." % (dpa, v)),
        "Dataset ID": DS, "Measurement ID": U.mid(DS, dpa, "WT"), "Image Match": "None",
        "Image QC": "No photo for this day", "Source URL": "https://doi.org/10.1073/pnas.2422798122",
        "Figure": "Fig 3C", "Original value": "%.2f" % v, "Original units": "ng·L-1·h-1",
        "Conversion": "not converted: per-litre headspace rate; fruit mass and jar volume not available",
        "Error type": "SD, n = 3 (whiskers hidden; not read)", "n": 3,
        "Extraction method": "colour-mask bar top + whisker walk", "Extraction tolerance": "%.2f ng L-1 h-1" % abs(2 * a),
        "Lab group": "Zhaobo Lang / Jian-Kang Zhu, SUSTech Shenzhen and Anhui Agricultural University",
        "Applicability": "Support: on-vine DPA series (4 points); rate not per fruit mass (shape only)"})
print(U.write_csv(rows, SID))
print(U.overlay([(bgr[1450:2650, 250:700], P, Bs, "Fig 3C AC bars: tops (red), SD caps (green)")], SID,
                "NIU25 Niu et al. 2025 Fig 3C"))
