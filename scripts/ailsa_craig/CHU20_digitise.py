"""CHU20: digitise Chung et al. (2020) BMC Plant Biol 20:283, Fig 8, wild type (cv. Ailsa Craig).

Source: source_figures/CHU20/12870_2020_2489_Fig8_HTML_full.png (Springer 'full', 1182 x 838 px; Excel chart).
Outputs: digitised/CHU20.csv, digitised/CHU20_overlay.png

Method:
  * y ticks (U.ticks_y on cols 91-96): 45..0 by 5 -> rows 10.0 ... 745.0 (16.33 px/unit). Linear.
  * x: category ticks at cols 98, 315, 531.5, 748, 964, 1181; categories centred between ticks
    (AD20 206.5, MG 423.2, B 639.8, B+3 856.0, B+7 1072.5).
  * WT = navy diamonds (BGR ~131,0,0). Colour mask (B 90-170, G < 60, R < 60); within +/-14 px of each
    category centre, rows whose navy run is >= 7 px wide are diamond rows (the 2-px line is narrower);
    marker centre = (mean of those rows, mean column of the widest row).
  * No error bars drawn (legend: mean of >= 15 fruit; letters = Tukey groups).

Run: & "C:\\Users\\cslha\\AppData\\Local\\Python\\pythoncore-3.12-64\\python.exe" -I -B "scripts\\ailsa_craig\\CHU20_digitise.py"
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
import numpy as np
import ac_digitise_utils as U

SID = "CHU20"
bgr, g = U.load(SID, "12870_2020_2489_Fig8_HTML_full.png")
yr = U.ticks_y(g, 91, 96, 0, 760, thr=150, frac=0.6)
vals = [45, 40, 35, 30, 25, 20, 15, 10, 5, 0]
assert len(yr) == 10, yr
a, b, res = U.fit(yr, vals)
xt = U.ticks_x(g, 748, 756, 90, 1182, thr=120, frac=0.6)
cent = [(xt[i] + xt[i + 1]) / 2 for i in range(len(xt) - 1)]
print("y map %.5f*row + %.3f (res %.4f); category centres %s" % (a, b, res, cent))
B_, G_, R_ = [bgr[:, :, i].astype(int) for i in range(3)]
navy = (B_ >= 90) & (B_ <= 170) & (G_ < 60) & (R_ < 60)

stages = ["AD20", "MG", "B", "B+3", "B+7"]
days = {"B": 0, "B+3": 3, "B+7": 7}
rows, P = [], []
DS = "CHU20-F8-WT"
for st, cx in zip(stages, cent):
    c0, c1 = int(cx) - 14, int(cx) + 14
    sub = navy[:, c0:c1 + 1]
    w = sub.sum(axis=1)
    rr = np.nonzero(w >= 7)[0]
    if st == "MG":
        # WT diamond hidden under the M#13/#16/#26 markers; use the black WT line segments
        # (AD20->MG and MG->B) extrapolated to the MG category centre.
        black = (B_ < 60) & (G_ < 60) & (R_ < 60)  # true black only (blue line has B = 255)
        def seg(xa, xb):
            xs, ys = [], []
            for x in range(xa, xb):
                r = np.nonzero(black[600:745, x])[0]
                r = r[r < 744 - 600]  # exclude the axis line
                if len(r):
                    xs.append(x); ys.append(600 + r.mean())
            return np.polyfit(xs, ys, 1)
        l, rgt = seg(260, 405), seg(445, 600)
        yl, yrr = np.polyval(l, cx), np.polyval(rgt, cx)
        ry, rx = (yl + yrr) / 2, cx
        v = a * ry + b
        print("MG: left-segment row %.2f, right-segment row %.2f -> %.2f (+/-%.2f)" % (yl, yrr, v, abs(a * (yl - yrr)) / 2))
        P.append((rx, ry, "MG %.2f (line vertex)" % v))
        mg_tol = max(0.10, abs(a * (yl - yrr)) / 2)
    else:
        if len(rr) == 0:
            raise SystemExit("no diamond for " + st)
        # keep the contiguous block of wide rows (diamond)
        blocks = np.split(rr, np.nonzero(np.diff(rr) > 2)[0] + 1)
        blk = max(blocks, key=len)
        ry = blk.mean()
        wide = blk[np.argmax(w[blk])]
        rx = c0 + np.nonzero(sub[wide])[0].mean()
        v = a * ry + b
        print("%s: x %.1f row %.1f (diamond rows %d-%d) -> %.2f" % (st, rx, ry, blk.min(), blk.max(), v))
        P.append((rx, ry, "%s %.2f" % (st, v)))
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": days.get(st, ""), "Ethylene (µL/kg/h)": "%.2f" % v,
        "Temp (°C)": "", "Std Dev": "", "Reference": "Chung et al. (2020) — Fig 8 WT", "Image Available?": "No",
        "Time Origin": "Days after breaker (on-vine stage; B = 0); AD20/MG = days after 1 cm fruit",
        "Experiment": "Chung 2020 | Ailsa Craig WT | untreated on-vine stages | greenhouse | Fig 8",
        "Notes": ("Stage: %s. %s AC WT (miR172 OE lines transformed into AC). Fruit sampled on the plant at each "
                  "stage (AD20 = 20 d after 1-cm fruit, MG = 24 d after 1-cm fruit, B, B+3, B+7). Mean of at least "
                  "15 individual fruit; no error bars plotted (Tukey letters only). Assay details in review "
                  "(see reviews/CHU20.md).%s" % (st, "Pre-breaker stage, no breaker-day mapping." if st in ("AD20", "MG") else "", " MG marker hidden under the transgenic-line markers; value from the WT line vertex." if st == "MG" else "")),
        "Dataset ID": DS, "Measurement ID": U.mid(DS, st, "WT"), "Image Match": "None",
        "Image QC": "No photo for this stage", "Source URL": "https://doi.org/10.1186/s12870-020-02489-y",
        "Figure": "Fig 8", "Original value": "%.2f" % v, "Original units": "nl/g/hr",
        "Conversion": "x1 (nL g-1 h-1 = µL kg-1 h-1)", "Error type": "none plotted; mean of >= 15 fruit",
        "n": ">=15", "Extraction method": "line-vertex extrapolation (marker hidden)" if st == "MG" else "colour-mask centroid (navy diamond rows)",
        "Extraction tolerance": ("%.2f" % mg_tol) if st == "MG" else "0.10",
        "Lab group": "Chang Kil Kim (Korea) with J. Giovannoni (BTI); first author Mi-Young Chung, Sunchon National University",
        "Applicability": "Support: on-vine stage series (5 stages), no error bars"})
print(U.write_csv(rows, SID))
print(U.overlay([(bgr, P, [], "Fig 8, WT navy diamonds (red)")], SID, "CHU20 Chung et al. 2020 Fig 8"))
