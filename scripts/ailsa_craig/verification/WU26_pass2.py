"""Pass-2 blind re-digitisation: Wu et al. 2026 (koag144) Fig 2b, CON panel (air control, detached
fruit), WT dark-grey bars. Axis 'Ethylene (uL kg-1 h-1)'; x 'Treatment time (d)' 0,2,4,7,10,15.

Calibration: CON-panel left-axis ticks at rows 432 (12), 483 (8), 533.5 (4), axis 584 (0); the
ETH-panel labels 12/8/4/0 sit on the same rows. CON panel has no y labels of its own (shared).
Bars: grey mask (R,G,B within 20 of each other, 70..175) in each day group; WT bar = left-most
grey bar of the group (legend order WT first). Top = last row, walking up from the axis, where
the interior columns (centre whisker column excluded) stay darker than 200 (outline included). Error bars are one-sided (upward whisker only): cap = top-most
dark pixel in the centre column above the bar, followed with a gap tolerance of 1 px.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig\verification")
from common import *

P = FIG + r"\WU26\koag144f2.jpg"
img = load(P); g = load(P, gray=True).astype(int)
ay, by, ry = linfit([432, 483, 533.5, 584], [12, 8, 4, 0])
print(f"y res {ry:.3f}; px/unit {1/abs(ay):.2f}")
B, G, R = [img[:, :, i].astype(int) for i in range(3)]
grey = (abs(R - G) < 20) & (abs(G - B) < 20) & (g > 70) & (g < 175)
days = [0, 2, 4, 7, 10, 15]
xlab = [310, 349, 390, 431, 471, 511]
rows, pts, bars, labs = [], [], [], []
for d, xc in zip(days, xlab):
    # WT bar column ranges read from a 4x zoom (left-most dark-grey bar of each group)
    xl, xr = {0: (303, 309), 2: (341, 347), 4: (378, 385), 7: (416, 423), 10: (454, 461), 15: (492, 499)}[d]
    print(d, "grey fraction in bar columns (rows 570-582):", round(float(grey[570:583, xl + 1:xr].mean()), 2))
    cx = (xl + xr) / 2
    inner = [c for c in range(xl, xr + 1) if abs(c - cx) >= 1.5] or list(range(xl, xr + 1))
    sub = g[430:584, inner].mean(1)
    # first row from the bar top that is dark (outline) and stays non-white below
    # walk up from the axis while the bar interior stays filled; top = last filled row
    top = 582
    for y in range(582, 430, -1):
        if sub[y - 430] < 200:
            top = y
        else:
            break
    val = ay * top + by
    cxi = int(round(cx))
    colg = g[:, cxi - 1:cxi + 2].min(1)
    # follow the thin whisker upward; the cap is the first row (>=2 px above the outline)
    # where the dark run through the whisker is 3..9 px wide. Letters above are not reached.
    up = None
    y = top - 2
    wcol = cxi - 1 + int(np.argmin(g[top - 8:top - 2, cxi - 1:cxi + 2].mean(0)))  # whisker column
    while y > 432 and colg[y] < 170:
        row = g[y] < 170
        l = r = wcol
        while row[l - 1]:
            l -= 1
        while row[r + 1]:
            r += 1
        if 3 <= r - l + 1 <= 9:
            up = float(y); break
        y -= 1
    eh = round(abs(ay) * (top - up), 3) if up is not None else ""
    note = f"bar x {xl}-{xr}, top outline row {top}; one-sided (upper) error bar"
    if up is None:
        note += "; no whisker above outline"
    if d == 0:
        note += "; bar only ~3 px tall: low precision"
    rows.append({"Series": "WU26 Fig2b CON (air, 25 C) WT grey bars", "Time (days)": d,
                 "Ethylene (uL/kg/h)": round(val, 3), "Error half-length": eh, "Notes": note})
    pts.append((cx, top)); bars.append((cx, up, None)); labs.append(str(d))
    print(d, (xl, xr), top, round(val, 3), eh)
write_csv(OUT + r"\WU26.csv", rows)
crop = img[420:610, 280:540].copy()
overlay(crop, [(x - 280, y - 420) for x, y in pts], OUT + r"\WU26_overlay.png",
        bars=[(x - 280, None if a is None else a - 420, None) for x, a, b in bars], scale=4, labels=labs)
