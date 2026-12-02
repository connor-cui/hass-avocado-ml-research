"""ITO21: digitise Ito et al. (2021) PLoS One 16:e0249575, Fig 3C, wild type RIN/RIN (= cv. Ailsa Craig).

Source image (PLoS "large" PNG, 3364 x 1664 px):
    data/experimental/ailsa_craig/source_figures/ITO21/pone.0249575.g003_large.png
Outputs: digitised/ITO21.csv, digitised/ITO21_overlay.png

Method:
  * y axis: inward tick marks found automatically (rows where a short band right of the
    left axis line is dark): 6 -> row 175.0, 4 -> 604.0, 2 -> 1034.0; the x-axis line (value 0)
    is at rows 1461-1465 (centre 1463). Linear, 214.8 px per nL g-1 h-1.
  * x axis has no tick marks; days 1..7 are categorical (one marker per day), so each marker is
    assigned to its printed day label. Marker columns are reported for QA only.
  * WT = open triangle on the grey line (legend "RIN/RIN"). Start positions picked by eye on
    the full figure, then refined to the bounding-box centre of the black triangle outline
    (pixels < 90 grey) within +/-30 px. Triangle centre is the bbox centre (marker drawn
    centred on the data point by the plotting software; assumption).
  * Error bars (SE, grey): top whisker cap found as the topmost grey/dark pixel in a 5-px column
    strip above the marker; half-length = cap - centre.

Run (PowerShell, project root):
  & "C:\\Users\\cslha\\AppData\\Local\\Python\\pythoncore-3.12-64\\python.exe" -I -B "scripts\\ailsa_craig\\ITO21_digitise.py"
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
import numpy as np
import ac_digitise_utils as U

SID = "ITO21"
bgr, g = U.load(SID, "pone.0249575.g003_large.png")

# ---- y calibration (rows found with U.ticks_y(g, 2362, 2372, 140, 1455) and the x-axis line)
yrows = U.ticks_y(g, 2362, 2372, 140, 1455)
assert len(yrows) == 3, yrows
pix = yrows + [1463.0]
val = [6, 4, 2, 0]
ay, by, res = U.fit(pix, val)
print("y map: v = %.6f*row + %.4f  (max tick residual %.4f)" % (ay, by, res))
Y = lambda r: ay * r + by

# ---- WT markers (open triangles); start points picked by eye, then refined
starts = {1: (2429, 1303), 2: (2573, 1140), 3: (2717, 802), 4: (2860, 550),
          5: (3004, 377), 6: (3148, 439), 7: (3291, 586)}
dark = g < 90
pts = {}
for d, (x, y) in starts.items():
    cx, cy, a = U.bbox_centre(dark, x, y, 30)
    pts[d] = (cx, cy)
    print("day", d, "start", (x, y), "-> centre (%.1f, %.1f) area %d" % (cx, cy, a))

# ---- error bars: topmost non-white pixel in a narrow strip above the triangle
nonwhite = g < 200
bars = {}
for d, (cx, cy) in pts.items():
    c = int(round(cx))
    top = int(cy)
    for r in range(int(cy) - 25, int(cy) - 200, -1):
        if nonwhite[r, c - 2:c + 3].any():
            top = r
        elif r < top - 3:
            break
    bars[d] = top

rows = []
REF = "Ito et al. (2021) — Fig 3C RIN/RIN (wild type AC)"
DSID = "ITO21-F3C-WT"
for d in sorted(pts):
    cx, cy = pts[d]
    v = Y(cy)
    se = Y(bars[d]) - v
    print("day %d: %.3f nL/g/h, SE %.3f (cap row %d)" % (d, v, se, bars[d]))
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": d, "Ethylene (µL/kg/h)": "%.2f" % v,
        "Temp (°C)": 25, "Std Dev": "%.2f" % se, "Reference": REF, "Image Available?": "No",
        "Time Origin": "Days after breaker (fruit detached just before breaker, held at 25 C)",
        "Experiment": "Ito 2021 | Ailsa Craig WT | untreated detached fruit | 25 °C | Fig 3C",
        "Notes": ("AC = parental line of the genome-edited rin alleles and the WT control (RIN/RIN); plants in a "
                  "growth room 16 h light/8 h dark at 25 C. Fruit harvested just before breaker, stored at 25 C and "
                  "measured daily; each fruit enclosed 2 h in a 1-L chamber, 1 mL headspace, Shimadzu GC-8A. "
                  "Repeated measures on the same fruit implied (daily, non-destructive), not stated. Mean +/- SE of "
                  ">= 4 biological replicates (legend). Peak at day 5. Day axis = days after breaker (breaker "
                  "judged on detached fruit). Storage RH and day-0 point not given."),
        "Dataset ID": DSID, "Measurement ID": U.mid(DSID, d, "WT"), "Image Match": "None",
        "Image QC": "No photo for this day", "Source URL": "https://doi.org/10.1371/journal.pone.0249575",
        "Figure": "Fig 3C", "Original value": "%.2f" % v, "Original units": "nL/g/h",
        "Conversion": "x1 (nL g-1 h-1 = µL kg-1 h-1)", "Error type": "SE, n >= 4", "n": ">=4",
        "Extraction method": "Manual pixel digitisation (eye pick + bbox-centre refinement)",
        "Extraction tolerance": "0.03", "Lab group": "Ito lab, NARO Food Research Institute (Japan)",
        "Applicability": "Core: detached fruit, constant 25 C, 7 daily points (start at breaker, not MG)"})

print(U.write_csv(rows, SID))
x0, y0, x1, y1 = 2240, 100, 3364, 1600
P = [(pts[d][0] - x0, pts[d][1] - y0, "d%d %.2f" % (d, Y(pts[d][1]))) for d in pts]
B = [(pts[d][0] - x0, bars[d] - y0, pts[d][1] - y0) for d in pts]
print(U.overlay([(bgr[y0:y1, x0:x1], P, B, "Fig 3C, RIN/RIN = AC WT (red); green = top SE whisker")],
                SID, "ITO21 Ito et al. 2021 Fig 3C - extracted WT points"))
