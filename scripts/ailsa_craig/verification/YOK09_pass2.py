"""Pass-2 blind re-digitisation: Yokotani et al. 2009 Fig 5, wild-type without 1-MCP
(open circles). Axis: nl g-1 h-1 (= uL kg-1 h-1), days after harvest.

Calibration (pixel positions measured with zoom.py / band_cols.py):
  y: inside tick marks of the left axis at rows 14, 45, 75, 106, 137, 168, 198, 229, 260, 290
     for 10..1 (linear fit). x: minor ticks found every day at columns 208..463 for days 8..20
     (442 for day 19). The left frame edge is not day 0: ticks extrapolate day 0 to ~x=37.
Markers: approximate centres picked by eye on 4x/8x zooms, refined by ring fit (open circle,
radius ~7 px). Error-bar caps picked by eye and refined to the darkest row.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig\verification")
from common import *

img = load(FIG + r"\YOK09\jexboterp185f05_ht.jpg")
g = load(FIG + r"\YOK09\jexboterp185f05_ht.jpg", gray=True)

ay, by, ry = linfit([14, 45, 75, 106, 137, 168, 198, 229, 260, 290], [10, 9, 8, 7, 6, 5, 4, 3, 2, 1])
xt = [208.0, 229.5, 251.0, 272.0, 294.0, 315.0, 337.0, 358.0, 379.0, 400.0, 421.0, 442.0, 463.5]
ax_, bx, rx = linfit(xt, list(range(8, 21)))
print(f"y: val={ay:.5f}*py+{by:.3f} (res {ry:.3f}); y=0 at py={-by/ay:.1f}")
print(f"x: day={ax_:.5f}*px+{bx:.3f} (res {rx:.3f}); day0 at px={-bx/ax_:.1f}")

# (approx x, approx y, top cap guess, bottom cap guess, note)
guess = [
    (80.0, 316.0, None, None, "no visible bar (smaller than marker)"),
    (100.5, 314.0, None, None, "lower half hidden behind open square; centre from upper arc"),
    (121.75, 267.0, 251.0, 285.0, ""),
    (143.25, 232.0, 200.0, 265.0, ""),
    (185.75, 180.5, 174.5, 190.5, "bar barely longer than marker"),
    (228.0, 118.0, 85.0, 150.75, ""),
    (270.0, 164.5, 147.5, 182.0, ""),
    (313.25, 215.5, 206.5, 226.5, ""),
    (355.75, 258.75, None, None, "overlaps grey square/RiEIL bars; bar ownership ambiguous, not read"),
    (421.75, 253.75, None, None, "overlaps RiEIL and WT+1-MCP markers; no bar read"),
    (463.75, 290.5, None, None, "no visible bar"),
]
print("grey at day-1 arc interior (60,310),(60,312):", int(g[310, 60]), int(g[312, 60]))

rows, pts, bars, labs = [], [], [], []
for (x, y, yt, yb, note) in guess:
    cx, cy, r, sc = ring_refine(g, x, y, (6.0, 7.5), 2)
    day = ax_ * cx + bx
    val = ay * cy + by
    tops = cap_refine(g, cx, yt) if yt else None
    bots = cap_refine(g, cx, yb) if yb else None
    halves = [abs(ay) * abs(cy - t) for t in (tops, bots) if t is not None]
    eh = round(float(np.mean(halves)), 3) if halves else ""
    if tops and bots:
        note = (note + "; " if note else "") + f"upper {abs(ay)*(cy-tops):.2f}, lower {abs(ay)*(bots-cy):.2f}"
    rows.append({"Series": "YOK09 Fig5 Wild-type, no 1-MCP (open circles)", "Time (days)": round(day, 2),
                 "Ethylene (uL/kg/h)": round(val, 3), "Error half-length": eh,
                 "Notes": f"ring fit r={r:.1f}px; " + note})
    pts.append((cx, cy)); bars.append((cx, tops, bots)); labs.append(f"{day:.1f}")
    print(f"day {day:5.2f} val {val:6.3f} err {eh} r={r} ({cx:.1f},{cy:.1f})")

rows.insert(0, {"Series": "YOK09 Fig5 Wild-type, no 1-MCP (open circles)", "Time (days)": "",
                "Ethylene (uL/kg/h)": "", "Error half-length": "",
                "Notes": "Day ~1 WT circle not identifiable: day-1 cluster shows open square plus a grey-filled "
                         "arc (RiEIL); WT circle hidden or absent. Not recorded."})
write_csv(OUT + r"\YOK09.csv", rows)
overlay(img, pts, OUT + r"\YOK09_overlay.png", bars=bars, labels=labs)
