"""Digitise Bodanapu R et al. (2016) Front Plant Sci 7:1714 (doi 10.3389/fpls.2016.01714,
PMC5124567), Fig 7 panel "Eth": ethylene of wild-type Ailsa Craig fruit (dark-red bars) at MG,
BR and RR (on-vine stages, no day mapping).  shr (green bars) not extracted.

Input : source_figures/BOD16/fpls-07-01714-g0007.jpg (630x934, NCBI PMC CDN)
Output: digitised/BOD16.csv, digitised/BOD16_overlay.png

Method:
  * Y (right-hand axis of the Eth panel, col 547-548): 7 outward ticks 0-30 by 5 (the frame top
    at row 676.6 is excluded), least squares, 6.6 px per unit.
  * Bars: red mask (R - G > 60, R < 200).  Bar top pass A = first row where > 50 % of the inner
    columns are red; pass B = 50 % crossing of the mean redness profile.  Tol max(|A-B|, 1 px).
  * SD: black whisker traced upward from the bar top along the bar centre to its cap.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
from ac1519_common import *  # noqa

SRC = AC / "source_figures/BOD16/fpls-07-01714-g0007.jpg"
im = load(SRC)
assert im.shape[:2] == (934, 630), im.shape
g = gray(im)
D = g < 120
yt = [t for t in ticks(D, "y", 548, (670, 905), +1, (2, 6)) if t > 680]
assert len(yt) == 7, yt
ky, cy, yres = linfit(yt, [30, 25, 20, 15, 10, 5, 0])
ppu = -1 / ky
print(f"Y: value = {ky:.6f}*py + {cy:.4f} ({ppu:.3f} px/unit, max residual {yres:.4f}); ticks {yt}")
xt = ticks(D, "x", 900, (320, 546), +1, (2, 6))
assert len(xt) == 3, xt

f = im.astype(int)
RED = (f[..., 2] - f[..., 1] > 60) & (f[..., 2] < 200)
redness = np.clip((f[..., 2] - np.maximum(f[..., 1], f[..., 0])) / 150.0, 0, 1)
STAGES = ["MG", "BR", "RR"]
res = []
for st, x in zip(STAGES, xt):
    # WT bar = red run left of the category centre on a row just above the axis
    row = RED[895]
    cols = [c for c in range(int(x) - 30, int(x) + 2) if row[c]]
    x0, x1 = min(cols), max(cols)
    xc = (x0 + x1) // 2
    inner = [c for c in range(x0 + 2, x1 - 1) if abs(c - xc) > 1]
    ya = next(y for y in range(680, 899) if RED[y, inner].mean() > 0.5) - 0.5
    prof = [redness[y, inner].mean() for y in range(680, 899)]
    full = float(np.median(prof[int(ya) - 680 + 3:int(ya) - 680 + 8]))
    yb = ya
    for i in range(1, len(prof)):
        if prof[i - 1] < 0.5 * full <= prof[i]:
            yb = 680 + i - 1 + (0.5 * full - prof[i - 1]) / (prof[i] - prof[i - 1]) + 0.5
            break
    cap, capped = trace_cap(g < 110, xc, int(round(ya)) + 1, -1, half=1, max_gap=1, min_cap=5)
    sd = (ya - cap) / ppu if (cap is not None and capped and ya - cap > 1.5) else None
    tol = max(abs(ya - yb), 1.0) / ppu
    v = ky * ya + cy
    res.append(dict(st=st, x0=x0, x1=x1, xc=xc, ya=ya, yb=yb, val=v, valb=ky * yb + cy, sd=sd, cap=cap, tol=tol))
    print(f"  {st}: cols {x0}-{x1} top A={ya:.1f} ({v:.2f}) B={yb:.2f} ({ky*yb+cy:.2f}) cap={cap} SD={fmt(sd,2)} tol={tol:.2f}")

URL = "https://doi.org/10.3389/fpls.2016.01714"
BASE = ("WT = S. lycopersicum cv. Ailsa Craig, the parent of the gamma-ray shr mutant (Negi et al. 2010 population; "
        "seed source of WT not stated). Greenhouse, Hyderabad, natural photoperiod, 28 +/- 1 C day, 14-18 C night, "
        "45-70% RH. Fruit harvested ON THE VINE at MG, BR, RR (destructive; DPA not given). Ethylene emission 'using "
        "a previously described procedure (Kilambi et al., 2013)' - jar, incubation time and temperature not given. "
        "Fig 7 legend: n = 3, +/- SD. Same lab as KIL17 (Sharma/Sreelakshmi, Hyderabad); different plants/season. "
        "Colour: carotenoids (pericarp) at MG/BR/RR, no hue.")
rows = []
for r in res:
    did = "BOD16-F7-WT"
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": "0" if r["st"] == "BR" else "",
        "Ethylene (µL/kg/h)": f"{max(r['val'], 0):.2f}", "Temp (°C)": "", "Std Dev": fmt(r["sd"]),
        "Reference": "Bodanapu et al. (2016) - Fig 7 Eth WT",
        "Image Available?": "No", "Time Origin": "Days after breaker (on-vine); MG and RR have no day mapping",
        "Experiment": "Bodanapu 2016 | Ailsa Craig WT | on-vine, harvested at each stage | greenhouse 28/14-18 C, assay temp unstated | Fig 7",
        "Notes": BASE + f" Stage: {r['st']}. Temp blank: greenhouse 28 C day / 14-18 C night, assay temperature unstated.",
        "Hue Angle": "", "Dataset ID": did, "Measurement ID": mid(did, r["st"], "WT"),
        "Image Match": "None", "Image QC": "No photos", "Image Source": "",
        "Source URL": URL, "Figure": "Fig 7 (Eth)",
        "Original value": f"{r['val']:.3f}", "Original units": "Conc. (nl/h/g FW)",
        "Conversion": "x1 (nl h-1 g-1 FW = µL kg-1 h-1)", "Error type": "SD, n = 3", "n": "3",
        "Colour metric": "", "Colour value": "",
        "Extraction method": "Manual pixel digitisation (red bar-top profile) + whisker tracing",
        "Extraction tolerance": f"{r['tol']:.2f}",
        "Lab group": "Sharma R / Sreelakshmi Y lab, University of Hyderabad",
        "Applicability": "Support (stage series) - 3 on-vine stages MG/BR/RR only, assay unstated; peak at BR",
    })
write_csv(AC / "digitised/BOD16.csv", rows)

S = 3
X0, Y0 = 310, 660
crop = im[Y0:930, X0:600].copy()
ov = cv2.resize(crop, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
P = lambda x, y: (int((x - X0) * S), int((y - Y0) * S))
for py in yt:
    cv2.line(ov, P(550, py), P(556, py), (255, 0, 255), 2)
for r in res:
    cv2.line(ov, P(r["x0"] - 1, r["ya"]), P(r["x1"] + 1, r["ya"]), (255, 0, 0), 2)
    cv2.line(ov, P(r["x0"] - 1, r["yb"]), P(r["x1"] + 1, r["yb"]), (0, 170, 0), 1)
    if r["sd"] is not None:
        cv2.line(ov, P(r["xc"] - 5, r["cap"]), P(r["xc"] + 5, r["cap"]), (0, 140, 255), 2)
    cv2.putText(ov, f"{r['val']:.2f}", P(r["x0"] - 10, r["ya"] - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2, cv2.LINE_AA)
cv2.putText(ov, "BOD16 Fig 7 Eth WT: blue = bar top A, green = B, orange = SD cap", (8, ov.shape[0] - 10),
            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(AC / "digitised/BOD16_overlay.png"), ov)
print("wrote overlay")
