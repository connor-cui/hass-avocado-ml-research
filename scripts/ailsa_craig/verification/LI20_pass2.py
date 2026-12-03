"""Pass-2 blind re-digitisation: Li et al. 2020 (New Phytol 226:460) Fig 2b, red 'WT' bars
(air control; the yellow WT+C3H6 bars are excluded). Axis 'ET Production (nl g-1 FW h-1)'
= uL kg-1 h-1; categories 0, 12, 24, 36, 48, 72 h.

Calibration: no tick marks drawn; y tick-label centres 594.5 (0), 506 (5), 418.5 (10),
330 (15); x axis line at row 595 agrees with label 0.
Bars: red colour mask (R>170, G<90, B<90) inside panel b; bar top = first row where >= 60 %
of the bar width is red. Error bars: black pixels (red channel < 110) in the bar's centre column, followed
up from the top (upper cap) and down inside the bar (lower cap).
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig\verification")
from common import *

P = FIG + r"\LI20\NPH-226-460-g002.jpg"
img = load(P); g = load(P, gray=True)
ay, by, ry = linfit([594.5, 506, 418.5, 330], [0, 5, 10, 15])
print(f"y res {ry:.3f}; px/unit {1/abs(ay):.2f}")
B, G, R = [img[:, :, i].astype(int) for i in range(3)]
red = (R > 170) & (G < 90) & (B < 90)
y0, y1 = 335, 594
colsum = red[y0:y1, 70:705].sum(0)
cols = np.where(colsum > 5)[0] + 70
bars_c = []
for c in cols:
    if bars_c and c - bars_c[-1][-1] <= 1:
        bars_c[-1].append(c)
    else:
        bars_c.append([c])
bars_c = [b for b in bars_c if len(b) >= 6]
print("red bars (x ranges):", [(b[0], b[-1]) for b in bars_c])
hours = [0, 12, 24, 36, 48, 72]
rows, pts, bars, labs = [], [], [], []
for h, b in zip(hours, bars_c):
    xl, xr = b[0], b[-1]; cx = (xl + xr) / 2
    frac = red[y0:y1, xl:xr + 1].mean(1)
    top = y0 + int(np.argmax(frac >= 0.6))
    # sub-pixel: the row above top partially red?
    ftop = top - float(frac[top - y0 - 1]) if top - y0 - 1 >= 0 else top
    val = ay * ftop + by
    cxi = int(round(cx))
    colg = R[:, cxi - 1:cxi + 2].min(1)  # black whisker: low red channel (red bar and white are high)
    # upper whisker: from top-1 upwards while dark (<110) with gap <=2
    y, last, gap = top - 1, None, 0
    while y > y0 and gap <= 2:
        if colg[y] < 110:
            last, gap = y, 0
        else:
            gap += 1
        y -= 1
    up = last
    # lower whisker inside red bar: dark pixels below top
    y, lastd, gap = top, None, 0
    while y < 594 and gap <= 2:
        if colg[y] < 110:
            lastd, gap = y, 0
        else:
            gap += 1
        y += 1
    dn = lastd
    note = f"bar x {xl}-{xr}, top row {ftop:.1f}"
    eh = ""
    if up is not None:
        eu = abs(ay) * (ftop - up)
        eh = round(eu, 3)
        note += f"; upper whisker {eu:.2f}"
        if dn is not None and dn > top + 1:
            ed = abs(ay) * (dn - ftop)
            note += f", lower whisker {ed:.2f}"
            eh = round((eu + ed) / 2, 3)
    else:
        note += "; no whisker found"
    rows.append({"Series": "LI20 Fig2b WT (air, red bars)", "Time (days)": round(h / 24, 3),
                 "Ethylene (uL/kg/h)": round(val, 3), "Error half-length": eh,
                 "Notes": f"{h} h after start of air/propylene treatment; " + note})
    pts.append((cx, ftop)); bars.append((cx, up, dn)); labs.append(f"{h}h")
    print(h, round(val, 3), eh, note)
write_csv(OUT + r"\LI20.csv", rows)
crop = img[320:610, :].copy()
overlay(crop, [(x, y - 320) for x, y in pts], OUT + r"\LI20_overlay.png",
        bars=[(x, None if a is None else a - 320, None if b is None else b - 320) for x, a, b in bars],
        scale=3, labels=labs)
