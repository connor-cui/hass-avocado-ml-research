"""LUE10: digitise Luengwilai & Beckles (2010) J Stored Prod Postharvest Res 1(1):1-8, Fig 1A.

Series: Ailsa Craig '5 C' = 28 d at 5 C, then 8 d at 20 C (post-chilling reconditioning).
The paper states that AC ethylene under control (20 C) conditions "is not available", so this is
NOT an untreated control; it is recorded for completeness / chilling tests only (Reject for core).

Source image: browser zoom capture of the publisher's open-access PDF shown inline in Chrome
(100 % viewer zoom, 350x414 screen px -> 525x621 px PNG):
    data/experimental/ailsa_craig/source_figures/LUE10/LUE10_Fig1AB_viewer_zoom.png
Outputs: digitised/LUE10.csv, digitised/LUE10_overlay.png

Method: y ticks (0-12 by 2) and Excel category boundaries located from dark-pixel runs
(see probe values in CALIB below, verified by printing); hollow square markers found per category
as the pair of horizontal dark runs (top/bottom edge) with dark vertical sides; SE whisker top
= first dark pixel of the continuous centre-column line above the marker.
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv, hashlib, os
import cv2, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = r"D:\Connor's_Drive\Codex_Editing"
BASE = os.path.join(ROOT, "data", "experimental", "ailsa_craig")
IMG = os.path.join(BASE, "source_figures", "LUE10", "LUE10_Fig1AB_viewer_zoom.png")
OUT_CSV = os.path.join(BASE, "digitised", "LUE10.csv")
OUT_PNG = os.path.join(BASE, "digitised", "LUE10_overlay.png")

g = cv2.imread(IMG, 0).astype(float)
dark = g < 140

# --- calibration (rows of labelled y ticks; tick run centres measured at cols 104-109)
Y_TICKS = {12: 21.0, 10: 65.0, 8: 106.5, 6: 150.0, 4: 193.5, 2: 236.0, 0: 279.5}
ky = np.polyfit(list(Y_TICKS.values()), list(Y_TICKS.keys()), 1)
y_res = max(abs(np.polyval(ky, r) - v) for v, r in Y_TICKS.items())
# Excel category axis: boundaries at these columns, D0..D8 centred between them
BOUNDS = [110, 153, 196, 239, 281.5, 323, 366, 409, 452, 495]
CENTRES = [(BOUNDS[i] + BOUNDS[i + 1]) / 2 for i in range(9)]


def val(row):
    return float(np.polyval(ky, row))


def runs(mask_1d):
    idx = np.where(mask_1d)[0]
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > 1:
            out.append(cur); cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    return out


points = []
for day, cx in enumerate(CENTRES):
    c = int(round(cx))
    # horizontal edge candidates: rows where >= 8 of the 13 px around centre are dark
    win = dark[22:279, c - 6:c + 7]
    hrows = [r + 22 for r in range(win.shape[0]) if win[r].sum() >= 8]
    # group into runs
    groups = []
    for r in hrows:
        if groups and r - groups[-1][-1] <= 1:
            groups[-1].append(r)
        else:
            groups.append([r])
    edges = [np.mean(gp) for gp in groups]
    best = None
    for i in range(len(edges)):
        for j in range(i + 1, len(edges)):
            h = edges[j] - edges[i]
            if 6 <= h <= 13:
                r0, r1 = int(edges[i]) + 2, int(edges[j]) - 1
                if r1 <= r0:
                    continue
                # sides: columns left/right of centre dark over most of the span
                sides = []
                for cc in range(c - 7, c + 8):
                    if abs(cc - c) >= 3 and dark[r0:r1, cc].mean() > 0.7:
                        sides.append(cc)
                if any(s < c for s in sides) and any(s > c for s in sides):
                    best = (edges[i], edges[j], min(sides), max(sides))
    if best is None:
        # marker sits on the x axis / bottom (D0-D3 ~0.4): fall back to lowest edge pair search
        raise SystemExit(f"marker not found for D{day}: edges {edges}")
    top, bot, left, right = best
    cy = (top + bot) / 2
    ccx = (left + right) / 2
    # whisker: walk up from marker top along the centre column while dark
    r = int(round(top)) - 1
    while r > 22 and dark[r, int(round(ccx)) - 1:int(round(ccx)) + 2].any():
        r -= 1
    whisk_top = r + 1
    se = val(whisk_top) - val(cy) if (top - whisk_top) > 2 else 0.0
    points.append(dict(day=day, cx=ccx, cy=cy, v=val(cy), se=max(se, 0.0), wt=whisk_top,
                       half=(bot - top) / 2))

px_per_unit = 1 / abs(ky[0])
for p in points:
    print("D%d col %.1f row %.1f -> %.2f uL/kg/h  SE %.2f  (marker half-height %.1f px)" % (
        p["day"], p["cx"], p["cy"], p["v"], p["se"], p["half"]))
print("y fit value = %.5f*row + %.3f ; max tick residual %.3f ; %.2f px/unit" % (ky[0], ky[1], y_res, px_per_unit))
TOL = round(1.0 / px_per_unit + y_res, 2)  # +/-1 px centre + calibration residual

HEADER = ["Fruit", "Time (days)", "Ethylene (µL/kg/h)", "Temp (°C)", "Std Dev", "Reference",
          "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
          "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
          "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
          "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
URL = "https://academicjournals.org/journal/JSPPR/article-full-text-pdf/4E630D18394"
NOTE = ("AC (TGRC, UC Davis) grown as Luengwilai & Beckles 2009a; harvested 42 DPA (~USDA mature "
        "green 1). PRE-CHILLED: 28 d at 5 C, then held 8 d at 20 C (day 0 = transfer to 20 C). "
        "Paper: AC ethylene under control (20 C) conditions not available - this is NOT an untreated "
        "control. Assay: 3 fruit per replicate sealed 1 h in 275 mL glass jar, 10 mL headspace, GC-FID "
        "(Carle 211); CO2 by IR analyser. Mean +/- SE of 6 fruit (legend). Repeated vs destructive "
        "sampling not stated. Category axis D0-D8; values read from browser capture of inline PDF.")
ds = "LUE10-F1A-5C"


def mid(d, t, s):
    return "ECLN-" + hashlib.sha1(f"{d}|{t}|{s}".encode("utf-8")).hexdigest()[:12]


with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=HEADER)
    w.writeheader()
    for p in points:
        t = str(p["day"])
        w.writerow({
            "Fruit": "Tomato Ailsa Craig WT", "Time (days)": t,
            "Ethylene (µL/kg/h)": f"{p['v']:.2f}", "Temp (°C)": "20", "Std Dev": f"{p['se']:.2f}",
            "Reference": "Luengwilai and Beckles (2010) - Fig 1A AC 5C (post-chilling)",
            "Image Available?": "No",
            "Time Origin": "Days after transfer to 20 C following 28 d at 5 C (harvest 42 DPA, MG1)",
            "Experiment": "Luengwilai 2010 | Ailsa Craig WT | 28 d 5 C then 20 C (chilled) | 20 °C | Fig 1A",
            "Notes": NOTE, "Hue Angle": "", "Dataset ID": ds, "Measurement ID": mid(ds, t, "5C"),
            "Image Match": "None", "Image QC": "No fruit photos for this series", "Image Source": "",
            "Source URL": URL, "Figure": "Fig 1A",
            "Original value": f"{p['v']:.2f}", "Original units": "Ethylene production (µl C2H4/kg/hr)",
            "Conversion": "x1 (uL kg-1 h-1)", "Error type": "SE, n = 6 fruit", "n": "6",
            "Colour metric": "", "Colour value": "",
            "Extraction method": "Pixel digitisation (hollow-square edge detection, whisker walk) from browser capture",
            "Extraction tolerance": f"{TOL:.2f}",
            "Lab group": "Beckles lab, Dept Plant Sciences, UC Davis",
            "Applicability": "Reject (core) - chilled 28 d at 5 C before 20 C; no unchilled AC ethylene; test-only for chilling",
        })

rgb = cv2.cvtColor(cv2.imread(IMG), cv2.COLOR_BGR2RGB)
fig, ax = plt.subplots(figsize=(6, 7), dpi=120)
ax.imshow(rgb[:300])
for v, r in Y_TICKS.items():
    ax.axhline(r, color="orange", lw=0.5, ls=":")
for b in BOUNDS:
    ax.axvline(b, color="orange", lw=0.4, ls=":")
for p in points:
    ax.plot(p["cx"], p["cy"], "+", color="red", ms=12, mew=1.5)
    ax.plot(p["cx"], p["wt"], "_", color="green", ms=12, mew=1.5)
    ax.annotate(f"{p['v']:.2f}", (p["cx"], p["cy"]), xytext=(4, 8), textcoords="offset points",
                color="red", fontsize=7)
ax.set_title("LUE10 Fig 1A AC 5C->20C: red + = marker centre, green = SE whisker top", fontsize=8)
ax.set_xticks([]); ax.set_yticks([])
fig.tight_layout(); fig.savefig(OUT_PNG)
print("wrote", OUT_CSV, OUT_PNG)
