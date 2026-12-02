"""Digitise Kilambi HV et al. (2017) J Exp Bot 68:4803 (doi 10.1093/jxb/erx288, PMC5853803),
Fig 1A: ethylene emission of S. lycopersicum cv. Ailsa Craig (SL, LA2838; filled circles) at
15, 20, 26, 29, 39 dpa (on-vine harvests).  Wild species (SP, SG, SH) not extracted.

Input : source_figures/KIL17/erx28801.jpg (700x1130, NCBI PMC CDN)
Output: digitised/KIL17.csv, digitised/KIL17_overlay.png

Method:
  * Y: 5 inward ticks (0-40 by 10) right of the left frame line (cols 98-102), least squares.
  * X: 5 outward ticks below the bottom frame = the five dpa categories (equal spacing for
    unequal dpa; CSV uses the printed dpa).
  * Markers: black mask (gray < 100) opened with a 9x9 then an 11x11 square (removes whiskers,
    caps and connecting lines); SL = the filled circle nearest each tick column and below the
    SG squares (fill ratio ~0.8 vs ~1.0 for squares).  Pass A = k9 centroid, pass B = k11.
    Tolerance = max(|A-B|, 1.5 px).
  * SE: whisker traced up from the circle edge to the cap; legend: "Error bars smaller than the
    symbol are masked underneath" -> blank SE where no whisker leaves the circle.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
from ac1519_common import *  # noqa
from ac1519_common import groups

SRC = AC / "source_figures/KIL17/erx28801.jpg"
im = load(SRC)
assert im.shape[:2] == (1130, 700), im.shape
g = gray(im)
D = g < 120
B = g < 100

yt = ticks(D, "y", 102, (46, 437), +1, (2, 7))
assert len(yt) == 5, yt
ky, cy, yres = linfit(yt, [40, 30, 20, 10, 0])
ppu = -1 / ky
xt = ticks(D, "x", 441, (105, 690), +1, (2, 8))
assert len(xt) == 5, xt
DPA = [15, 20, 26, 29, 39]
print(f"Y: value = {ky:.6f}*py + {cy:.4f} ({ppu:.3f} px/unit, max residual {yres:.4f}); ticks {yt}")
print("X ticks", [round(x, 1) for x in xt])


def nearest(bl, x, yseed):
    c = [b for b in bl if abs(b["cx"] - x) < 10]
    return min(c, key=lambda b: abs(b["cy"] - yseed))


SEED = [1.2, 2.8, 4.7, 6.5, 6.0]          # by eye, refined below
b9 = blobs(B, 9, 30, y_rng=(250, 437), x_rng=(110, 680))
b11 = blobs(B, 11, 30, y_rng=(250, 437), x_rng=(110, 680))
res = []
for d, x, sv in zip(DPA, xt, SEED):
    ys = (sv - cy) / ky
    a = nearest(b9, x, ys)
    bb = nearest(b11, x, ys)
    xc = int(round(a["cx"]))
    # SE: the caps here are ~25 px wide (wider than the 14 px circle).  Rows with >= 22 dark
    # pixels in a 25-px window form groups; two groups, one wholly above (cy-6) and one wholly
    # below (cy+6), are the caps.  A single central group = the connecting line(s) -> no SE
    # (legend: bars smaller than the symbol are hidden).
    yy = range(int(a["cy"]) - 16, int(a["cy"]) + 17)
    wide = [y for y in yy if B[y, xc - 12:xc + 13].sum() >= 22]
    gs = groups(wide)
    se, cap = None, None
    if len(gs) >= 2 and gs[0][-1] < a["cy"] - 6 and gs[-1][0] > a["cy"] + 6:
        cu, cl = float(np.mean(gs[0])), float(np.mean(gs[-1]))
        se, cap = ((a["cy"] - cu) + (cl - a["cy"])) / 2 / ppu, (cu, cl)
    tol = max(abs(a["cy"] - bb["cy"]), 1.5) / ppu
    r = dict(dpa=d, x=a["cx"], ya=a["cy"], yb=bb["cy"], val=ky * a["cy"] + cy, valb=ky * bb["cy"] + cy,
             se=se, cap=cap, tol=tol, box=(a["x0"], a["y0"], a["x1"], a["y1"]))
    res.append(r)
    print(f"  {d} dpa: A={r['val']:.3f} B={r['valb']:.3f} box={r['box']} SE={fmt(se, 3)} cap={cap} tol={tol:.3f}")

URL = "https://doi.org/10.1093/jxb/erx288"
BASE = ("S. lycopersicum cv. Ailsa Craig LA2838 (TGRC; plain WT accession, not transgenic). Grown in pots in an "
        "open field, University of Hyderabad, October-January (day 30 +/- 2 C, night 18 +/- 2 C); flowers tagged at "
        "anthesis. Fruit harvested on the vine at each dpa (different fruit per point, destructive). Ethylene "
        "emission 'as described by Kilambi et al. (2013)' (jar size, incubation time and assay temperature not given "
        "in this paper). Fig 1A legend: means +/- SE, n = 5; values also 'presented in Table S7' (supplement not "
        "opened - exact numbers may be available there). Error bars smaller than the symbol are hidden. Categorical "
        "x axis (equal spacing for 15/20/26/29/39 dpa); CSV uses printed dpa. Colour: carotenoids/chlorophyll on "
        "26/29/39 dpa fruit, no hue.")
rows = []
for r in res:
    t = f"{r['dpa']:g}"
    did = "KIL17-F1A-SL"
    note = BASE + " Temp blank: field 30/18 C day/night, assay temperature unstated."
    if r["se"] is None:
        note += " SE not read: error bar hidden inside the symbol (SE < ~0.8 nL g-1 h-1)."
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": t,
        "Ethylene (µL/kg/h)": f"{r['val']:.2f}", "Temp (°C)": "", "Std Dev": fmt(r["se"]),
        "Reference": "Kilambi et al. (2017) - Fig 1A SL (Ailsa Craig)",
        "Image Available?": "No", "Time Origin": "Days after anthesis (DPA, on-vine)",
        "Experiment": "Kilambi 2017 | Ailsa Craig WT (LA2838) | on-vine, harvested at each dpa | field 30/18 C, assay temp unstated | Fig 1A",
        "Notes": note, "Hue Angle": "", "Dataset ID": did, "Measurement ID": mid(did, t, "SL"),
        "Image Match": "None", "Image QC": "No calibrated photos (Supp Fig S2 photos only)",
        "Image Source": "", "Source URL": URL, "Figure": "Fig 1A",
        "Original value": f"{r['val']:.3f}", "Original units": "Ethylene nL g-1 h-1",
        "Conversion": "x1 (nL g-1 h-1 = µL kg-1 h-1)", "Error type": "SE, n = 5", "n": "5",
        "Colour metric": "", "Colour value": "",
        "Extraction method": "colour-mask centroid (black mask, morphological opening) + whisker tracing",
        "Extraction tolerance": f"{r['tol']:.2f}",
        "Lab group": "Sharma R / Sreelakshmi Y lab, University of Hyderabad",
        "Applicability": ("Support (developmental on-vine dpa series) - 5 points 15-39 dpa, field-grown at 30/18 C, "
                          "assay details only by citation; unusually high pre-breaker values (1.2 at 15 dpa)"),
    })
write_csv(AC / "digitised/KIL17.csv", rows)

S = 2
crop = im[30:470, 60:700].copy()
ov = cv2.resize(crop, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
X0, Y0 = 60, 30
P = lambda x, y: (int((x - X0) * S), int((y - Y0) * S))
for py in yt:
    cv2.line(ov, P(104, py), P(116, py), (255, 0, 255), 2)
for px in xt:
    cv2.line(ov, P(px, 443), P(px, 452), (255, 0, 255), 2)
for r in res:
    cv2.rectangle(ov, P(r["box"][0], r["box"][1]), P(r["box"][2] + 1, r["box"][3] + 1), (0, 0, 255), 1)
    cv2.drawMarker(ov, P(r["x"], r["ya"]), (0, 0, 255), cv2.MARKER_CROSS, 14, 2)
    cv2.drawMarker(ov, P(r["x"], r["yb"]), (0, 170, 0), cv2.MARKER_TILTED_CROSS, 10, 1)
    if r["se"] is not None:
        h = r["se"] * ppu
        x = r["x"] + 12
        cv2.line(ov, P(x, r["ya"] - h), P(x, r["ya"] + h), (0, 140, 255), 2)
    cv2.putText(ov, f"{r['val']:.2f}", P(r["x"] + 16, r["ya"] + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 200), 2, cv2.LINE_AA)
cv2.putText(ov, "KIL17 Fig 1A SL: red = k9 centroid, green x = k11, orange = SE, magenta = ticks",
            (10, ov.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(AC / "digitised/KIL17_overlay.png"), ov)
print("wrote overlay")
