"""Digitise Wang W et al. (2017) Genome Biol 18:47 (doi 10.1186/s13059-017-1178-2, PMC5341188),
Fig 2e: ethylene production of wild-type Ailsa Craig fruit (navy bars) at 38 and 41 dpa
(on-vine harvests).  SlVPE3-RNAi lines not extracted.

Input : source_figures/WAN17/13059_2017_1178_Fig2_HTML_springer.png (2835x2562, Springer media
        server; 4x the PMC JPEG, which is kept as a check copy)
Output: digitised/WAN17.csv, digitised/WAN17_overlay.png

Method:
  * Y: 6 outward ticks (0-10 by 2) left of the axis line (cols 629-630), least squares.
  * Bars: navy mask (B > 90, G and R < 60).  Bar top pass A = first row from above with > 50 % dark
    (gray < 100) inner columns, minus 0.5 (outline edge); pass B = first > 50 % navy row - 0.5.
    Tolerance = max(|A-B|, 2 px).
  * SD: whisker traced upward along the bar centre to the cap (topmost row with a >= 10-px run of
    gray < 200).
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
from ac1519_common import *  # noqa

SRC = AC / "source_figures/WAN17/13059_2017_1178_Fig2_HTML_springer.png"
im = load(SRC)
assert im.shape[:2] == (2562, 2835), im.shape
g = gray(im)
yt = ticks(g < 120, "y", 628, (1850, 2540), -1, (3, 8))
assert len(yt) == 6, yt
ky, cy, yres = linfit(yt, [10, 8, 6, 4, 2, 0])
ppu = -1 / ky
print(f"Y: value = {ky:.6f}*py + {cy:.4f} ({ppu:.3f} px/unit, max residual {yres:.4f}); ticks {yt}")

f = im.astype(int)
NAVY = (f[..., 0] > 90) & (f[..., 2] < 60) & (f[..., 1] < 60)
n, lab, st, cen = cv2.connectedComponentsWithStats(NAVY[2040:2476, 640:1150].astype(np.uint8))
bars = sorted([(int(x) + 640, int(y) + 2040, int(w), int(h)) for x, y, w, h, a in st[1:] if a > 3000])
assert len(bars) == 2, bars
res = []
for dpa, (x0, y0, w, h) in zip([38, 41], bars):
    xc = x0 + w // 2
    inner = [x for x in range(x0 + 4, x0 + w - 4) if abs(x - xc) > 4]
    ya = next(y for y in range(y0 - 12, 2476) if (g[y, inner] < 100).mean() > 0.5) - 0.5   # start below the legend key
    yb = next(y for y in range(y0 - 12, 2476) if NAVY[y, inner].mean() > 0.5) - 0.5
    # whisker: go up from the bar top along xc while gray < 200
    y = int(ya)
    top_w = None
    while y > 1995 and (g[y, xc - 3:xc + 4] < 200).any():
        y -= 1
    top_w = y + 1
    rows = [yy for yy in range(top_w, top_w + 8) if (g[yy, xc - 15:xc + 16] < 200).sum() >= 10]
    cap = float(np.mean(rows)) if rows else None
    sd = (ya - cap) / ppu if cap is not None and ya - cap > 3 else None
    tol = max(abs(ya - yb), 2.0) / ppu
    v = ky * ya + cy
    res.append(dict(dpa=dpa, x0=x0, x1=x0 + w - 1, xc=xc, ya=ya, yb=yb, val=v, valb=ky * yb + cy, sd=sd, cap=cap, tol=tol))
    print(f"  {dpa} dpa: cols {x0}-{x0+w-1} top A={ya} ({v:.3f}) B={yb} ({ky*yb+cy:.3f}) cap={cap} SD={fmt(sd,3)} tol={tol:.3f}")

URL = "https://doi.org/10.1186/s13059-017-1178-2"
BASE = ("cv. Ailsa Craig WT (seed from J. Giovannoni, BTI; plain WT, background of the SlVPE3 RNAi lines). Growth "
        "conditions as in the lab's other papers (not restated for fruit here). Fruit harvested ON THE VINE at 38 and "
        "41 dpa (destructive), held in open jars 3 h (wound ethylene), sealed 2 h at room temperature (not given), "
        "1 mL headspace, GC-FID (SQ-206, alumina column), normalised to fruit weight. Three replicates of five fruit; "
        "mean +/- SD. Fig 2a photos (35-44 dpa) and Fig 2d lycopene on the same stages; no hue. Same lab as QIN16 "
        "(Tian S / Qin G, IB-CAS); values differ in units/magnitude from QIN16 (nl g-1 h-1 here).")
rows = []
for r in res:
    did = "WAN17-F2E-WT"
    t = f"{r['dpa']:g}"
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": t,
        "Ethylene (µL/kg/h)": f"{r['val']:.2f}", "Temp (°C)": "", "Std Dev": fmt(r["sd"]),
        "Reference": "Wang W et al. (2017) - Fig 2e WT",
        "Image Available?": "No", "Time Origin": "Days after anthesis (DPA, on-vine)",
        "Experiment": "Wang W 2017 | Ailsa Craig WT | on-vine, harvested at 38/41 dpa; 3 h open + 2 h sealed | assay room temp | Fig 2e",
        "Notes": BASE + " Temp blank: assay at room temperature (value not given).",
        "Hue Angle": "", "Dataset ID": did, "Measurement ID": mid(did, t, "WT"),
        "Image Match": "None", "Image QC": "Fig 2a photos not calibrated", "Image Source": "",
        "Source URL": URL, "Figure": "Fig 2e",
        "Original value": f"{r['val']:.3f}", "Original units": "Ethylene production (nl g-1 hr-1)",
        "Conversion": "x1 (nl g-1 h-1 = µL kg-1 h-1)", "Error type": "SD, n = 3 replicates of 5 fruit", "n": "3",
        "Colour metric": "", "Colour value": "",
        "Extraction method": "Manual pixel digitisation (navy bar-top profile) + whisker cap",
        "Extraction tolerance": f"{r['tol']:.2f}",
        "Lab group": "Tian Shiping / Qin Guozheng lab, Institute of Botany CAS, Beijing",
        "Applicability": "Support (2 on-vine dpa points only) - rising phase 38 -> 41 dpa; assay temp unstated",
    })
write_csv(AC / "digitised/WAN17.csv", rows)

S = 0.5
X0, Y0 = 450, 1950
crop = im[Y0:2560, X0:1300].copy()
ov = cv2.resize(crop, None, fx=S, fy=S, interpolation=cv2.INTER_AREA)
P = lambda x, y: (int((x - X0) * S), int((y - Y0) * S))
for py in yt:
    cv2.line(ov, P(590, py), P(620, py), (255, 0, 255), 2)
for r in res:
    cv2.line(ov, P(r["x0"] - 6, r["ya"]), P(r["x1"] + 6, r["ya"]), (0, 0, 255), 2)
    if r["cap"] is not None:
        cv2.line(ov, P(r["xc"] + 30, r["cap"]), P(r["xc"] + 60, r["cap"]), (0, 140, 255), 2)
    cv2.putText(ov, f"{r['val']:.2f}", P(r["x0"], r["ya"] - 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 200), 2, cv2.LINE_AA)
cv2.putText(ov, "WAN17 Fig 2e WT: red = bar top, orange = SD cap", (6, ov.shape[0] - 8),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(AC / "digitised/WAN17_overlay.png"), ov)
print("wrote overlay")
