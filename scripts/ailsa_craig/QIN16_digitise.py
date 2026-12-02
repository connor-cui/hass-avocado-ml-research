"""Digitise Qin G et al. (2016) Plant Physiol 172:1596 (doi 10.1104/pp.16.01269, PMC5100769),
Fig 6I: ethylene production of wild-type Ailsa Craig (black bars) at 35, 38, 44 DPA (on-vine,
harvested at each stage).  OE2 (white) and S4 (hatched) not extracted.

Input : source_figures/QIN16/PP_PP201601269DR1_f6.jpg (793x621, NCBI PMC CDN)
Output: digitised/QIN16.csv, digitised/QIN16_overlay.png

Method:
  * Y: 6 inward ticks (0-100 by 20) on the panel-I left axis (col 606), least squares.
  * Bars: black (gray < 100) bar columns found per DPA group (first filled bar of the group).
    Bar top pass A = first row (from above) where > 50 % of the inner bar columns are dark;
    pass B = 50 % crossing of the mean darkness profile.  Tolerance = max(|A-B|, 1 px).
  * SD: darkest row (cap) within 6 rows above the bar edge (whiskers 1-3 px long); lower arm
    hidden inside the black bar.
  * Units nmol kg-1 h-1 -> uL kg-1 h-1 with Vm at the 25 C assay temperature, 101325 Pa.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
from ac1519_common import *  # noqa
from ac1519_common import groups

SRC = AC / "source_figures/QIN16/PP_PP201601269DR1_f6.jpg"
im = load(SRC)
assert im.shape[:2] == (621, 793), im.shape
g = gray(im)
yt = ticks(g < 200, "y", 606, (430, 580), +1, (1, 3), minc=2)
assert len(yt) == 6, yt
ky, cy, yres = linfit(yt, [100, 80, 60, 40, 20, 0])
ppu = -1 / ky
print(f"Y: value = {ky:.6f}*py + {cy:.4f} ({ppu:.3f} px/unit, max residual {yres:.4f}); ticks {yt}")

T = 25.0
VM = 8.314462618 * (273.15 + T) / 101325          # m3/mol
F = 1e-9 * VM * 1e9
print(f"Vm({T} C) = {VM*1000:.4f} L/mol; 1 nmol kg-1 h-1 = {F:.5f} uL kg-1 h-1")

DARK = g < 100
# WT bar column ranges: dark runs along a row just above the axis, first run of each group
row = DARK[566]
runs = groups([x for x in range(610, 790) if row[x]])
runs = [r for r in runs if len(r) >= 9]
print("dark bar runs at row 566:", [(r[0], r[-1]) for r in runs])
WT = [runs[0], runs[1], runs[2]]
DPA = [35, 38, 44]
res = []
for d, r in zip(DPA, WT):
    x0, x1 = r[0] + 2, r[-1] - 2
    xc = (r[0] + r[-1]) // 2
    inner = [x for x in range(x0, x1 + 1) if abs(x - xc) > 1]
    frac = [DARK[y, inner].mean() for y in range(430, 572)]
    ya = next(430 + i for i, f in enumerate(frac) if f > 0.5)
    prof = [(255 - g[y, inner].astype(float)).mean() / 255 for y in range(430, 572)]
    full = np.median(prof[ya - 430 + 3: ya - 430 + 15])
    yb = None
    for i in range(1, len(prof)):
        if prof[i - 1] < 0.5 * full <= prof[i]:
            yb = 430 + i - 1 + (0.5 * full - prof[i - 1]) / (prof[i] - prof[i - 1])
    yb = yb if yb is not None else ya
    ya_edge = ya - 0.5
    # SD cap: the whiskers are only 1-3 px long at this resolution, so the cap is the darkest
    # row (mean over xc-3..xc+3) among the 6 rows above the bar-edge row, accepted if its mean
    # gray < 165; sub-pixel by darkness-weighted mean with its two neighbours.  (Letters a/b/c
    # sit > 7 rows higher and are excluded.)
    cand = list(range(int(ya_edge) - 6, int(ya_edge)))
    dk = {y: 255 - float(g[y, xc - 3:xc + 4].mean()) for y in range(int(ya_edge) - 8, int(ya_edge) + 1)}
    yc = max(cand, key=lambda y: dk[y])
    cap, sd = None, None
    if 255 - dk[yc] < 165:
        nb = [y for y in (yc - 1, yc, yc + 1) if y < int(ya_edge)]
        w = [max(dk[y] - 20, 0) for y in nb]
        cap = float(np.average(nb, weights=w))
        sd = (ya_edge - cap) / ppu
    tol = max(abs(ya_edge - yb), 1.0) / ppu
    v = ky * ya_edge + cy
    res.append(dict(dpa=d, xc=xc, x0=r[0], x1=r[-1], ya=ya_edge, yb=yb, val=v, valb=ky * yb + cy, sd=sd, cap=cap, tol=tol))
    print(f"  {d} DPA: cols {r[0]}-{r[-1]} top A={ya_edge:.1f} ({v:.2f}) B={yb:.2f} ({ky*yb+cy:.2f}) cap={cap} SD={fmt(sd,2)} tol={tol:.2f} nmol")

URL = "https://doi.org/10.1104/pp.16.01269"
BASE = ("cv. Ailsa Craig WT (seed from J. Giovannoni, BTI; plain WT, the transformation background of SlVIF OE/RNAi "
        "lines); plants at 25 C, 16 h photoperiod (growth room/greenhouse not specified); flowers tagged at anthesis. "
        "Fruit harvested on the vine at 35, 38, 44 DPA (destructive; transgenics at equivalent DPA). Assay (Zhu et al. "
        "2010): fruit weighed, sealed in 1 L gas-tight jars 2 h at 25 C, 1 mL headspace, GC-FID (SQ-206). No "
        "open-jar rest after picking stated (possible wound ethylene). 'Three independent samples derived from five "
        "fruits' per stage; bars = SD of three biological replicates. Fig 6G photos only (35/38/44 DPA); lycopene in "
        "Fig 6H (WT ~2, 22, 75 ug g-1 by eye, not extracted). Same lab as WAN17 (Tian S / Qin G, IB-CAS).")
rows = []
for r in res:
    t = f"{r['dpa']:g}"
    did = "QIN16-F6I-WT"
    ul = r["val"] * F
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": t,
        "Ethylene (µL/kg/h)": f"{ul:.3f}", "Temp (°C)": "25", "Std Dev": fmt(None if r["sd"] is None else r["sd"] * F, 3),
        "Reference": "Qin et al. (2016) - Fig 6I WT",
        "Image Available?": "No", "Time Origin": "Days after anthesis (DPA, on-vine)",
        "Experiment": "Qin 2016 | Ailsa Craig WT | on-vine, harvested at each DPA | plants 25 C, assay 25 C | Fig 6I",
        "Notes": BASE + " Temp = assay temperature (plants also at 25 C).",
        "Hue Angle": "", "Dataset ID": did, "Measurement ID": mid(did, t, "WT"),
        "Image Match": "None", "Image QC": "Fig 6G photos not calibrated",
        "Image Source": "", "Source URL": URL, "Figure": "Fig 6I",
        "Original value": f"{r['val']:.2f}", "Original units": "Ethylene production (nmol kg-1 h-1)",
        "Conversion": f"x{F:.5f} (nmol -> uL with Vm = {VM*1000:.3f} L/mol at 25 C assay, 101325 Pa assumed)",
        "Error type": "SD, n = 3 biological replicates (5 fruit each)", "n": "3",
        "Colour metric": "", "Colour value": "",
        "Extraction method": "Manual pixel digitisation (bar-top darkness profile) + whisker tracing",
        "Extraction tolerance": f"{r['tol'] * F:.3f}",
        "Lab group": "Tian Shiping / Qin Guozheng lab, Institute of Botany CAS, Beijing",
        "Applicability": "Support (stage series) - 3 on-vine DPA points, assay 25 C; peak at 38 DPA",
    })
write_csv(AC / "digitised/QIN16.csv", rows)

S = 4
X0, Y0 = 590, 425
crop = im[Y0:600, X0:793].copy()
ov = cv2.resize(crop, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
P = lambda x, y: (int((x - X0) * S), int((y - Y0) * S))
for py in yt:
    cv2.line(ov, P(596, py), P(604, py), (255, 0, 255), 2)
for r in res:
    cv2.line(ov, P(r["x0"] - 1, r["ya"]), P(r["x1"] + 1, r["ya"]), (0, 0, 255), 2)
    cv2.line(ov, P(r["x0"] - 1, r["yb"]), P(r["x1"] + 1, r["yb"]), (0, 170, 0), 1)
    if r["sd"] is not None:
        cv2.line(ov, P(r["xc"] - 4, r["cap"]), P(r["xc"] + 4, r["cap"]), (0, 140, 255), 2)
    cv2.putText(ov, f"{r['val']:.1f}", P(r["x0"] - 4, r["ya"] - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 200), 2, cv2.LINE_AA)
cv2.putText(ov, "QIN16 Fig 6I WT: red = bar top A, green = B, orange = SD cap", (8, ov.shape[0] - 10),
            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(AC / "digitised/QIN16_overlay.png"), ov)
print("wrote overlay")
