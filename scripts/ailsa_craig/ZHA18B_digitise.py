"""Digitise Zhang L et al. (2018) J Exp Bot 69:2897 (doi 10.1093/jxb/ery116, PMC5972576),
Fig 6C: ethylene of wild-type Ailsa Craig fruit (light-grey bars, first bar of each group) at B,
B+4 and B+7 (on-vine stages).  rin and SlFSR-OE (in rin) not extracted.
(ID ZHA18B: ZHA18 is Zhang J et al. 2018, already in the collection.)

Input : source_figures/ZHA18B/ery11606.jpg (729x566, NCBI PMC CDN)
Output: digitised/ZHA18B.csv, digitised/ZHA18B_overlay.png

Method:
  * Y: 15 outward ticks (0-14 by 1; labels every 2) left of the axis line (col 540), least
    squares (10.46 px per unit).
  * WT bars: light-grey fill (gray 180-205) components; value = row of the 1-px black outline
    on the bar top (darkest row just above the fill; pass A) vs first fill row - 1 (pass B).
  * SE: upper cap = topmost row with >= 3 px of gray < 200 (whisker is 1-2 px) of the whisker above the outline (gray < 120).
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
from ac1519_common import *  # noqa

SRC = AC / "source_figures/ZHA18B/ery11606.jpg"
im = load(SRC)
assert im.shape[:2] == (566, 729), im.shape
g = gray(im)
yt = ticks(g < 200, "y", 540, (15, 172), -1, (1, 2), minc=1)
assert len(yt) == 15, yt
ky, cy, yres = linfit(yt, list(range(14, -1, -1)))
ppu = -1 / ky
print(f"Y: value = {ky:.6f}*py + {cy:.4f} ({ppu:.3f} px/unit, max residual {yres:.4f})")

FILL = (g >= 180) & (g <= 205)
n, lab, st, cen = cv2.connectedComponentsWithStats(FILL[20:164, 541:729].astype(np.uint8))
bars = sorted([(int(x) + 541, int(y) + 20, int(w), int(h)) for x, y, w, h, a in st[1:] if a > 150 and w >= 8])
print("light-grey bars:", bars)
assert len(bars) == 3, bars
STAGES = [("B", 0), ("B+4", 4), ("B+7", 7)]
res = []
for (stg, day), (x0, y0, w, h) in zip(STAGES, bars):
    side = [x for x in range(x0 + 1, x0 + w - 1)]
    xc = x0 + w // 2
    first = y0
    cand = [first - 1, first - 2, first - 3]
    ya = float(min(cand, key=lambda y: g[y, side].mean()))
    yb = first - 1.0
    # upper cap: rows above the outline with >= 3 dark px around the centre (whisker is 1 px)
    cap = None
    y = int(ya) - 1
    rows = []
    for _ in range(25):
        if g[y, xc - 1:xc + 2].min() >= 160:
            break
        if (g[y, xc - 4:xc + 5] < 200).sum() >= 3:
            rows.append(y)
        y -= 1
    if rows:
        far = min(rows)
        cap = float(np.mean([r for r in rows if r - far <= 1]))
    se = (ya - cap) / ppu if cap is not None and ya - cap >= 1.5 else None
    tol = max(abs(ya - yb), 0.5) / ppu
    v = ky * ya + cy
    res.append(dict(st=stg, day=day, x0=x0, x1=x0 + w - 1, xc=xc, ya=ya, yb=yb, val=v, valb=ky * yb + cy, se=se, cap=cap, tol=tol))
    print(f"  {stg}: cols {x0}-{x0+w-1} outline {ya} ({v:.3f}) B {yb} ({ky*yb+cy:.3f}) cap {cap} SE={fmt(se,3)} tol={tol:.3f}")

URL = "https://doi.org/10.1093/jxb/ery116"
BASE = ("WT = S. lycopersicum cv. Ailsa Craig (plain WT; SlFSR lines were made in AC and in rin). Greenhouse 16 h "
        "27 C / 8 h 19 C, 80% RH. Fruit ripened ON THE VINE, harvested at B, B+4, B+7 (destructive), held 3 h at "
        "room temperature (wound ethylene), weighed, sealed in 235 mL glass jars with plastic membrane for 24 h at "
        "room temperature (temperature not given; Zhu et al. 2014), 1 mL headspace by GC (Chung et al. 2010). 24 h "
        "sealing lets ethylene/CO2 accumulate. Error bars and n not stated in the Fig 6 legend for panel C (other "
        "panels: mean +/- SE of three replicates). Colour: photos (Fig 6A), total carotenoids (Fig 6D) at MG/B/B+4.")
rows = []
for r in res:
    did = "ZHA18B-F6C-WT"
    t = f"{r['day']:g}"
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": t,
        "Ethylene (µL/kg/h)": f"{r['val']:.2f}", "Temp (°C)": "", "Std Dev": fmt(r["se"]),
        "Reference": "Zhang L et al. (2018) - Fig 6C WT",
        "Image Available?": "No", "Time Origin": "Days after breaker (on-vine)",
        "Experiment": "Zhang L 2018 | Ailsa Craig WT | on-vine, harvested at each stage; 3 h rest + 24 h sealed jar | greenhouse 27/19 C, assay room temp | Fig 6C",
        "Notes": BASE + f" Stage: {r['st']}. Temp blank: greenhouse 27/19 C, assay room temperature unstated.",
        "Hue Angle": "", "Dataset ID": did, "Measurement ID": mid(did, t, "WT"),
        "Image Match": "None", "Image QC": "Fig 6A photos not calibrated", "Image Source": "",
        "Source URL": URL, "Figure": "Fig 6C",
        "Original value": f"{r['val']:.3f}", "Original units": "Ethylene (nl g-1 h-1)",
        "Conversion": "x1 (nl g-1 h-1 = µL kg-1 h-1)", "Error type": "not stated (other panels SE, n = 3)",
        "n": "not stated", "Colour metric": "", "Colour value": "",
        "Extraction method": "Manual pixel digitisation (bar outline row) + cap row",
        "Extraction tolerance": f"{r['tol']:.2f}",
        "Lab group": "Chen Guoping / Hu Zongli lab, Chongqing University",
        "Applicability": "Support (stage series) - 3 on-vine stages B/B+4/B+7, 24 h sealed assay at room temp; peak at B+4",
    })
write_csv(AC / "digitised/ZHA18B.csv", rows)

S = 3
X0, Y0 = 520, 5
crop = im[Y0:180, X0:729].copy()
ov = cv2.resize(crop, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
P = lambda x, y: (int((x - X0) * S), int((y - Y0) * S))
for py in yt:
    cv2.line(ov, P(532, py), P(537, py), (255, 0, 255), 1)
for r in res:
    cv2.line(ov, P(r["x0"] - 2, r["ya"]), P(r["x1"] + 2, r["ya"]), (0, 0, 255), 1)
    if r["cap"] is not None:
        cv2.line(ov, P(r["xc"] + 8, r["cap"]), P(r["xc"] + 14, r["cap"]), (0, 140, 255), 2)
    cv2.putText(ov, f"{r['val']:.2f}", P(r["x0"] - 2, r["ya"] - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 200), 2, cv2.LINE_AA)
cv2.putText(ov, "ZHA18B Fig 6C WT: red = bar outline, orange = cap", (6, ov.shape[0] - 8),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(AC / "digitised/ZHA18B_overlay.png"), ov)
print("wrote overlay")
