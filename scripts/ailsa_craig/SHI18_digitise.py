"""Digitise Shinozaki Y et al. (2018) Nat Commun 9:364 (doi 10.1038/s41467-017-02782-9,
PMC5785480), Fig 5e: ethylene production of WT (cv. Ailsa Craig, control for the SlGRAS38-RNAi
lines; blue bars) at Br, Pk and RR (on-vine stages).  gras-13 / gras-20 not extracted.

Input : source_figures/SHI18/41467_2017_2782_Fig5_HTML.jpg (749x654, NCBI PMC CDN)
Output: digitised/SHI18.csv, digitised/SHI18_overlay.png

Method:
  * Y: 3 outward ticks (5, 10, 15) left of the axis line (col 449) + the x-axis line itself as 0
    (row 625.5, where the 0 tick coincides with the axis), least squares.
  * Bars: blue mask (B - R > 40).  Each bar has a 1-px black outline; bar value = row of the
    outline's top edge line (darkest row just above the blue fill; pass A) vs first > 50 % blue
    row - 1 (pass B).  Tolerance max(|A-B|, 0.5 px).
  * SEM: upper and lower caps = darkest rows (> 6 px wide) of the black whisker above and below
    the bar top along the bar centre; SEM = mean of the two arm lengths.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
from ac1519_common import *  # noqa
from ac1519_common import groups

SRC = AC / "source_figures/SHI18/41467_2017_2782_Fig5_HTML.jpg"
im = load(SRC)
assert im.shape[:2] == (654, 749), im.shape
g = gray(im)
yt = ticks(g < 150, "y", 449, (505, 624), -1, (1, 3))
assert len(yt) == 3, yt
AXIS0 = 625.5                                    # x-axis line rows 625-626
ky, cy, yres = linfit(yt + [AXIS0], [15, 10, 5, 0])
ppu = -1 / ky
print(f"Y: value = {ky:.6f}*py + {cy:.4f} ({ppu:.3f} px/unit, max residual {yres:.4f}); ticks {yt} + axis {AXIS0}")

f = im.astype(int)
BLUE = (f[..., 0] - f[..., 2] > 40)
n, lab, st, cen = cv2.connectedComponentsWithStats(BLUE[530:625, 452:745].astype(np.uint8))
bars = sorted([(int(x) + 452, int(y) + 530, int(w), int(h)) for x, y, w, h, a in st[1:] if a > 200])
assert len(bars) == 3, bars
STAGES = [("Br", 0), ("Pk", 2), ("RR", 7)]
res = []
for (stg, day), (x0, y0, w, h) in zip(STAGES, bars):
    xc = x0 + w // 2
    side = [x for x in range(x0 + 2, x0 + w - 2) if abs(x - xc) > 2]
    first_blue = next(y for y in range(y0 - 3, 625) if BLUE[y, side].mean() > 0.5)
    # outline row: darkest row among the 3 rows above the first blue row (side columns)
    cand = list(range(first_blue - 3, first_blue))
    ya = float(min(cand, key=lambda y: g[y, side].mean()))
    yb = first_blue - 1.0
    # caps along the whisker column(s)
    dark = g < 100
    def capfind(direction):
        rows = []
        y = int(ya) + direction
        for _ in range(60):
            if not (dark[y, xc - 1:xc + 2].any()):
                break
            if dark[y, xc - 6:xc + 7].sum() >= 7 and abs(y - ya) > 1:
                rows.append(y)
            y += direction
        if not rows:
            return None
        far = max(rows, key=lambda yy: abs(yy - ya))
        run = [yy for yy in rows if abs(yy - far) <= 1]
        return float(np.mean(run))
    cu, cl = capfind(-1), capfind(+1)
    arms = [abs(c - ya) for c in (cu, cl) if c is not None]
    se = float(np.mean(arms)) / ppu if arms else None
    tol = max(abs(ya - yb), 0.5) / ppu
    v = ky * ya + cy
    res.append(dict(st=stg, day=day, x0=x0, x1=x0 + w - 1, xc=xc, ya=ya, yb=yb, val=v, valb=ky * yb + cy,
                    se=se, cu=cu, cl=cl, tol=tol))
    print(f"  {stg}: cols {x0}-{x0+w-1} outline row {ya} ({v:.3f}) B {yb} ({ky*yb+cy:.3f}) caps {cu}/{cl} SEM={fmt(se,3)} tol={tol:.3f}")

URL = "https://doi.org/10.1038/s41467-017-02782-9"
BASE = ("WT = cv. Ailsa Craig, the transformation background of the SlGRAS38-RNAi lines (non-transgenic WT; the "
        "paper's transcriptome atlas used M82, not these fruit). Greenhouse at Cornell, 16/8 h photoperiod "
        "(temperatures not stated). On-vine stages Br, Pk, RR, harvested at each stage (destructive). Stage key "
        "(Methods): Br ~42 DPA, Pk ~Br+2 d, RR ~Br+8 d; Fig 5c uses 'RR fruit at 7 days after Br' for these lines, "
        "so Pk = 2 and RR = 7 d are approximate. Assay: GC (HP 5890 II), standard curve, normalised to fruit mass "
        "(ref 14); jar, incubation and temperature not given. Fig 5e: mean +/- s.e.m., n = 7 fruit. Colour: "
        "carotenoids of RR fruit (Fig 5c), photos (Fig 5d); no hue.")
rows = []
for r in res:
    did = "SHI18-F5E-WT"
    t = f"{r['day']:g}"
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": t,
        "Ethylene (µL/kg/h)": f"{r['val']:.2f}", "Temp (°C)": "", "Std Dev": fmt(r["se"]),
        "Reference": "Shinozaki et al. (2018) - Fig 5e WT",
        "Image Available?": "No", "Time Origin": "Days after breaker (on-vine; Pk and RR approximate)",
        "Experiment": "Shinozaki 2018 | Ailsa Craig WT (control for SlGRAS38-RNAi) | on-vine, harvested at each stage | greenhouse, assay temp unstated | Fig 5e",
        "Notes": BASE + f" Stage: {r['st']}. Temp blank: greenhouse and assay temperatures unstated.",
        "Hue Angle": "", "Dataset ID": did, "Measurement ID": mid(did, t, "WT"),
        "Image Match": "None", "Image QC": "Fig 5d photos (B+4) not calibrated", "Image Source": "",
        "Source URL": URL, "Figure": "Fig 5e",
        "Original value": f"{r['val']:.3f}", "Original units": "nl gFW-1 h-1",
        "Conversion": "x1 (nl g-1 h-1 = µL kg-1 h-1)", "Error type": "SEM, n = 7", "n": "7",
        "Colour metric": "", "Colour value": "",
        "Extraction method": "Manual pixel digitisation (bar outline row, blue mask) + cap rows",
        "Extraction tolerance": f"{r['tol']:.2f}",
        "Lab group": "Giovannoni / Rose / Fei labs, BTI-Cornell (Ithaca)",
        "Applicability": "Support (stage series) - 3 on-vine stages Br/Pk/RR, n = 7, assay temp unstated; peak at Pk",
    })
write_csv(AC / "digitised/SHI18.csv", rows)

S = 3
X0, Y0 = 425, 500
crop = im[Y0:640, X0:749].copy()
ov = cv2.resize(crop, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
P = lambda x, y: (int((x - X0) * S), int((y - Y0) * S))
for py in yt + [AXIS0]:
    cv2.line(ov, P(438, py), P(444, py), (255, 0, 255), 2)
for r in res:
    cv2.line(ov, P(r["x0"] - 2, r["ya"]), P(r["x1"] + 2, r["ya"]), (0, 0, 255), 1)
    for c in (r["cu"], r["cl"]):
        if c is not None:
            cv2.line(ov, P(r["xc"] + 8, c), P(r["xc"] + 14, c), (0, 140, 255), 2)
    cv2.putText(ov, f"{r['val']:.2f}", P(r["x0"] - 4, r["ya"] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 200), 2, cv2.LINE_AA)
cv2.putText(ov, "SHI18 Fig 5e WT: red = bar outline row, orange = caps", (6, ov.shape[0] - 8),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(AC / "digitised/SHI18_overlay.png"), ov)
print("wrote overlay")
