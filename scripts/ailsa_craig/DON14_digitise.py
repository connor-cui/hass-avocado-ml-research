"""Digitise Dong T et al. (2014) PLoS ONE 9:e95559, Fig 6a: ethylene of WT Ailsa Craig (AC++) fruit at
B, B+4 and B+7 (on-vine stage harvests).  Bar chart; WT = black bars (legend).

Source (read-only): data/experimental/ailsa_craig/source_figures/DON14/pone.0095559.g006.jpg (748 x 810 px,
PMC3994064 CDN).  Panel a occupies rows 0-240, cols 0-470.
Method
  * y axis: major tick marks (cols 56-57) located automatically as dark runs; labels 12..0 by 2; linear fit.
  * WT bars: runs of near-black pixels (<60) on row 225 that are >= 15 px wide (three bars).
  * Bar top = first black row in the bar's centre column, minus 0.5 px (anti-aliased edge row above it).
  * SE cap = topmost light-grey (<235) row of the whisker in the centre column +/- 1 px above the bar top
    (whisker is a 1-2 px light grey line); cap centre = that row + 0.5.
Run: python -I scripts/ailsa_craig/DON14_digitise.py
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
import os
import numpy as np
import cv2
from ac_new_common import SRC, OUT, mid, fmt, write_rows

IMG = os.path.join(SRC, "DON14", "pone.0095559.g006.jpg")
im = cv2.imread(IMG, cv2.IMREAD_GRAYSCALE)
assert im is not None and im.shape == (810, 748), im.shape
g = im.astype(float)


def runs(idx):
    idx = list(idx)
    out, cur = [], [idx[0]]
    for i in idx[1:]:
        if i - cur[-1] <= 1:
            cur.append(i)
        else:
            out.append(cur); cur = [i]
    out.append(cur)
    return out


# ---- y calibration (major ticks at col 56-57)
tk = [r for r in runs(np.where(im[0:240, 56] < 200)[0]) if len(r) <= 4]
yt = [float(np.mean(r)) for r in tk]
assert len(yt) == 7, yt
vals = np.arange(12, -1, -2, dtype=float)
ay, by = np.polyfit(yt, vals, 1)
res = np.abs(vals - (ay * np.array(yt) + by)).max()
print(f"y: value = {ay:.5f}*row + {by:.4f}; px/unit {1/abs(ay):.2f}; ticks {np.round(yt,1).tolist()}; max resid {res:.3f}")
v = lambda r: ay * r + by

# ---- WT bars
d = np.where(im[225, 60:480] < 60)[0] + 60
bars = [r for r in runs(d) if len(r) >= 15]
assert len(bars) == 3, bars
rows_out = []
labels = [("B", 0), ("B+4", 4), ("B+7", 7)]
for (lab, day), b in zip(labels, bars):
    c = int(round((b[0] + b[-1]) / 2))
    top = int(np.where(im[0:232, c] < 60)[0][0]) - 0.5
    # whisker: light grey pixels above the bar in cols c-1..c+1
    wh = [r for r in range(14, int(top)) if im[r, c - 1:c + 2].min() < 235]
    cap = (min(wh) + 0.5) if wh else None
    val = v(top)
    se = (v(cap) - val) if cap is not None else None
    rows_out.append(dict(lab=lab, day=day, col=c, top=top, cap=cap, val=val, se=se, x0=b[0], x1=b[-1]))
    print(f"{lab:4s} bar cols {b[0]}-{b[-1]} top row {top:.1f} -> {val:.2f}  cap row {cap} -> SE {se:.2f}")

tol = 1.0 * abs(ay)  # +/-1 px of edge placement
print(f"tolerance +/-{tol:.3f} nl g-1 h-1 (1 px)")

DID = "DON14-F6A-WT"
URL = "https://doi.org/10.1371/journal.pone.0095559"
REF = "Dong et al. (2014) — Fig 6a WT (AC++)"
EXP = "Dong 2014 | Ailsa Craig WT (AC++) | on-vine stage harvests B, B+4, B+7 | 24 h sealed jar, room temp | Fig 6a"
BASE = ("AC++ (Ailsa Craig) WT; transgenics were CaMADS-RIN over-expressors in the rin background. Greenhouse 25/18 C "
        "day/night, 16 h light, 80% RH; flowers tagged at anthesis; WT anthesis-to-breaker 38.0 +/- 0.5 d (Table 1). "
        "Fruit harvested at B, B+4, B+7 (on-vine ripening; different fruit per stage), held in OPEN 100 mL jars 3 h "
        "(wound ethylene), then SEALED 24 h at room temperature (not stated), 1 mL headspace, HP 5890 GC-FID, "
        "normalised to fruit weight. Means of >= 3 fruit +/- SE. Bar chart (no line). 24 h sealing lets ethylene and "
        "CO2 accumulate in a 100 mL jar (possible autocatalytic/inhibitory artefact). Same lab (Chen G/Hu Z, Chongqing) "
        "as Dong 2013/Xie 2014. SUSPECTED DUPLICATE: DON13-F5-WT (Dong et al. 2013, same first author) has B 3.35+/-1.01, "
        "peak 9.95+/-2.52 (labelled B+3 there), B+7 5.28 - within 0.1 of these WT bars with near-identical SE at B and "
        "peak, so the WT control is probably the same data re-plotted; do not count as independent.")
APPL = ("Support (stage series; suspected duplicate of DON13-F5-WT) - on-vine B/B+4/B+7, room-temperature 24 h "
        "sealed assay, n>=3; shape check after aligning at breaker only, do not pool with DON13")
out = []
for r in rows_out:
    note = BASE + f" Stage: {r['lab']}."
    out.append({"Fruit": "Tomato Ailsa Craig WT", "Time (days)": str(r["day"]), "Ethylene (µL/kg/h)": fmt(r["val"]),
                "Temp (°C)": "", "Std Dev": fmt(r["se"]), "Reference": REF, "Image Available?": "No",
                "Time Origin": "Days after breaker (on-vine)", "Experiment": EXP, "Notes": note, "Hue Angle": "",
                "Dataset ID": DID, "Measurement ID": mid(DID, r["day"]), "Image Match": "None",
                "Image QC": "No calibrated photos", "Image Source": "", "Source URL": URL, "Figure": "Fig 6a",
                "Original value": fmt(r["val"]), "Original units": "Ethylene (nl g-1 h-1)",
                "Conversion": "x1 (nL g-1 h-1 = uL kg-1 h-1)", "Error type": "SE, n>=3", "n": ">=3",
                "Colour metric": "", "Colour value": "", "Extraction method": "Manual pixel digitisation (bar top / cap rows, automated pixel search)",
                "Extraction tolerance": fmt(tol), "Lab group": "Chen Guoping / Hu Zongli lab, Chongqing University",
                "Applicability": APPL})
write_rows("DON14", out)

# ---- overlay
K = 3
pa = cv2.cvtColor(im[0:245, 0:480], cv2.COLOR_GRAY2BGR)
ov = cv2.resize(pa, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC)
for r0 in yt:
    cv2.line(ov, (40 * K, int(r0 * K)), (60 * K, int(r0 * K)), (0, 160, 0), 1)
for r in rows_out:
    X0, X1 = r["x0"] * K, r["x1"] * K
    Y = int(round(r["top"] * K))
    cv2.line(ov, (X0 - 6, Y), (X1 + 6, Y), (0, 0, 255), 2)
    if r["cap"] is not None:
        Yc = int(round(r["cap"] * K))
        cv2.line(ov, (r["col"] * K - 12, Yc), (r["col"] * K + 12, Yc), (255, 0, 0), 2)
    cv2.putText(ov, f"{r['val']:.2f}+/-{r['se']:.2f}", (X1 + 8, Y + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
ov = cv2.copyMakeBorder(ov, 0, 30, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
cv2.putText(ov, "DON14 Fig 6a WT: red = bar top read, blue = SE cap, green = y ticks", (8, ov.shape[0] - 10),
            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 200), 1)
cv2.imwrite(os.path.join(OUT, "DON14_overlay.png"), ov)
print("wrote overlay")
