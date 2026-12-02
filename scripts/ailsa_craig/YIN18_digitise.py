"""Digitise Yin W et al. (2018) Front Plant Sci 9:938 (doi 10.3389/fpls.2018.00938, PMC6039764),
Fig 6A: ethylene of wild-type AC++ (filled squares) at B, B+4, B+7, B+14 (on-vine stages).
RNAi02/07/08 (circles/triangles) not extracted.

Input : source_figures/YIN18/fpls-09-00938-g006.jpg (679x504, NCBI PMC CDN)
Output: digitised/YIN18.csv, digitised/YIN18_overlay.png

Method:
  * Y: 9 outward ticks on the left axis (col 53), 2-18 by 2 (the x axis sits at 2, not 0),
    least squares (12.3 px per unit).  X: 4 category ticks below the axis.
  * Markers are only ~5 px.  WT square = component of the dark mask (gray < 110) that survives
    a 4x4 opening with fill ratio 1.0 nearest the category tick and the expected (top) curve;
    at B+14 the square is identified by shape among four overlapping markers (rows 161-165,
    constant 5-px width).  Pass A = 4x4-opening centroid, pass B = mid of the square's dark
    rows.  Tolerance = max(|A-B|, 1 px).
  * SE: upper whisker (WT is the top series at every stage) traced to its cap (gray < 170;
    caps are faint 4-px marks).
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
from ac1519_common import *  # noqa
from ac1519_common import groups

SRC = AC / "source_figures/YIN18/fpls-09-00938-g006.jpg"
im = load(SRC)
assert im.shape[:2] == (504, 679), im.shape
g = gray(im)
D = g < 130
yt = ticks(D, "y", 53, (5, 210), -1, (2, 4))
assert len(yt) == 9, yt
ky, cy, yres = linfit(yt, [18, 16, 14, 12, 10, 8, 6, 4, 2])
ppu = -1 / ky
xt = ticks(D, "x", 205, (55, 340), +1, (2, 4))
assert len(xt) == 4, xt
print(f"Y: value = {ky:.6f}*py + {cy:.4f} ({ppu:.3f} px/unit, max residual {yres:.4f}); ticks {yt}")
print("X ticks", xt)

B = g < 110
b4 = blobs(B, 4, 6, y_rng=(10, 203), x_rng=(60, 340))
STAGES = [("B", 0), ("B+4", 4), ("B+7", 7), ("B+14", 14)]
SEED = [7.0, 15.8, 8.9, 5.4]                     # by eye; WT = top curve
res = []
for (stg, day), x, sv in zip(STAGES, xt, SEED):
    ys = (sv - cy) / ky
    cand = [b for b in b4 if abs(b["cx"] - x) < 5 and abs(b["cy"] - ys) < 6]
    a = min(cand, key=lambda b: abs(b["cy"] - ys))
    xi = int(round(a["cx"]))
    yi = int(round(a["cy"]))
    # square centre column = darkest column near the blob (the blob centroid is pulled by lines)
    xc = min(range(xi - 4, xi + 4), key=lambda x: float(g[yi - 1:yi + 2, x].mean()))
    rows = [y for y in range(yi - 5, yi + 6) if B[y, xc - 1:xc + 2].sum() == 3]
    gsq = min(groups(rows), key=lambda gg: abs((gg[0] + gg[-1]) / 2 - a["cy"]))
    yb = (gsq[0] + gsq[-1]) / 2
    top = gsq[0]
    # primary value = mid of the square's full-dark rows (the opened-blob centroid, pass B
    # here, is pulled ~1 px down by the connecting lines)
    ya, yb = yb, a["cy"]
    cap, capped = trace_cap(g < 170, xc, top, -1, half=1, max_gap=1, min_cap=4)
    se = (ya - cap) / ppu if (cap is not None and capped and ya - cap > 3.0) else None
    tol = max(abs(ya - yb), 1.0) / ppu
    v = ky * ya + cy
    res.append(dict(st=stg, day=day, x=xc, ya=ya, yb=yb, val=v, valb=ky * yb + cy, se=se, cap=cap, tol=tol))
    print(f"  {stg:5s} A={v:.3f} B={ky*yb+cy:.3f} rows {gsq[0]}-{gsq[-1]} cap={cap} SE={fmt(se,3)} tol={tol:.3f}")

URL = "https://doi.org/10.3389/fpls.2018.00938"
BASE = ("WT = AC++ (Ailsa Craig near-isogenic line used as the transformation background by the Chongqing group); "
        "greenhouse 16/8 h, 25/18 C, 80% RH, 250 umol m-2 s-1. Fruit ripened ON THE VINE and harvested at B, B+4, "
        "B+7, B+14 (destructive). Assay: fruit in airtight jars for 24 h at 28 C, 1 mL headspace, HP 5890 II GC-FID "
        "(no open-jar rest stated in this paper). Long 24 h sealed incubation lets ethylene/CO2 accumulate. Legend "
        "(Fig 6): mean +/- SE of three biological replicates. Very small markers (5 px); B+14 markers of all four "
        "lines overlap. Same lab cluster as DON13 (Chen G / Hu Z, Chongqing University); WT values may come from "
        "a shared planting.")
rows = []
for r in res:
    did = "YIN18-F6A-WT"
    t = f"{r['day']:g}"
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": t,
        "Ethylene (µL/kg/h)": f"{r['val']:.2f}", "Temp (°C)": "28", "Std Dev": fmt(r["se"]),
        "Reference": "Yin et al. (2018) - Fig 6A WT",
        "Image Available?": "No", "Time Origin": "Days after breaker (on-vine)",
        "Experiment": "Yin 2018 | Ailsa Craig WT (AC++) | on-vine, harvested at each stage; 24 h sealed jar | greenhouse 25/18 C, assay 28 C | Fig 6A",
        "Notes": BASE + f" Stage: {r['st']}. Temp = assay temperature (28 C, 24 h sealed); greenhouse 25/18 C.",
        "Hue Angle": "", "Dataset ID": did, "Measurement ID": mid(did, t, "WT"),
        "Image Match": "None", "Image QC": "No photos of these fruit", "Image Source": "",
        "Source URL": URL, "Figure": "Fig 6A",
        "Original value": f"{r['val']:.3f}", "Original units": "Ethylene (nl g-1 h-1)",
        "Conversion": "x1 (nl g-1 h-1 = µL kg-1 h-1)", "Error type": "SE, n = 3 biological replicates", "n": "3",
        "Colour metric": "", "Colour value": "",
        "Extraction method": "colour-mask centroid (4x4 opening, square shape) + whisker tracing",
        "Extraction tolerance": f"{r['tol']:.2f}",
        "Lab group": "Chen Guoping / Hu Zongli lab, Chongqing University",
        "Applicability": ("Support (stage series) - 4 on-vine stages B..B+14, peak at B+4, 24 h sealed assay at 28 C; "
                          "check against DON13 (same lab) before pooling"),
    })
write_csv(AC / "digitised/YIN18.csv", rows)

S = 3
X0, Y0 = 20, 0
crop = im[Y0:240, X0:345].copy()
ov = cv2.resize(crop, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
P = lambda x, y: (int((x - X0) * S), int((y - Y0) * S))
for py in yt:
    cv2.line(ov, P(44, py), P(50, py), (255, 0, 255), 2)
for px in xt:
    cv2.line(ov, P(px, 207), P(px, 212), (255, 0, 255), 2)
for r in res:
    cv2.drawMarker(ov, P(r["x"], r["ya"]), (0, 0, 255), cv2.MARKER_CROSS, 16, 2)
    cv2.drawMarker(ov, P(r["x"], r["yb"]), (0, 170, 0), cv2.MARKER_TILTED_CROSS, 10, 1)
    if r["se"] is not None:
        cv2.line(ov, P(r["x"] + 4, r["ya"] - r["se"] * ppu), P(r["x"] + 4, r["ya"]), (0, 140, 255), 2)
    cv2.putText(ov, f"{r['val']:.2f}", P(r["x"] + 6, r["ya"] - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 200), 2, cv2.LINE_AA)
cv2.putText(ov, "YIN18 Fig 6A WT: red = square (A), green x = B, orange = SE (upper arm)", (6, ov.shape[0] - 8),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(AC / "digitised/YIN18_overlay.png"), ov)
print("wrote overlay")
