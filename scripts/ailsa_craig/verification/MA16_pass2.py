"""Pass-2 blind re-digitisation: Ma et al. 2016 Fig 1 (PMC JPEG, 358x230 px), 'Control' series
(filled circles + line). Axis 'Ethylene production (nL g-1 FW h-1)' = uL kg-1 h-1; x 'Days after
treatment' (MG1 fruit).

Calibration (axes_probe.py / label_centres.py): y ticks at rows 4.5, 31, 57, 83, 109, 135, 161,
185.5(axis 187) for 14..0 (labels at the same rows); x ticks at columns 66.5, 90, 114.5, 139,
162.5, 186.5, 211, 235, 259.5, 283.5, 307.5, 332 for days 0..11.
Markers: eye-picked on 4x zoom, refined by centroid of the dark blob after a 3x3 opening.
Error bars: candidate caps (5-12 px wide runs) in the marker column; days 8-11 have two
overlapping bars (control and OGs coincide) so ownership is ambiguous.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig\verification")
from common import *

P = FIG + r"\MA16\MA16_Fig1_PMC.jpg"
img = load(P); g = load(P, gray=True)
ay, by, ry = linfit([4.5, 31, 57, 83, 109, 135, 161, 187], [14, 12, 10, 8, 6, 4, 2, 0])
ax_, bx, rx = linfit([66.5, 90, 114.5, 139, 162.5, 186.5, 211, 235, 259.5, 283.5, 307.5, 332], list(range(12)))
print(f"y res {ry:.3f} px/unit {1/abs(ay):.2f}; x res {rx:.3f} px/day {1/ax_:.2f}")
guess = [(66.5, 187), (90, 187), (114.5, 185), (139, 178.5), (163, 161), (187, 152), (211, 137.5),
         (235, 133), (259.5, 113), (283.5, 120), (307.5, 134), (332, 146)]
dark = (g < 100).astype(np.uint8)
opened = cv2.morphologyEx(dark, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))


def caps(cx, y0=5, y1=185):
    cxi = int(round(cx)); out = []
    for y in range(y0, y1):
        row = g[y] < 190
        if not row[cxi]:
            continue
        l = cxi
        while l > 0 and row[l - 1]:
            l -= 1
        r = cxi
        while r < len(row) - 1 and row[r + 1]:
            r += 1
        if 5 <= r - l + 1 <= 12:
            out.append(y)
    grp = []
    for y in out:
        if grp and y - grp[-1][-1] <= 1:
            grp[-1].append(y)
        else:
            grp.append([y])
    return [float(np.mean(G)) for G in grp if len(G) <= 3]


rows, pts, bars, labs = [], [], [], []
S = "MA16 Fig1 Control (MG1, filled circles)"
for d, (x, y) in enumerate(guess):
    sub = opened[int(y) - 5:int(y) + 6, int(x) - 5:int(x) + 6]
    ys, xs = np.nonzero(sub)
    if len(xs) >= 8:
        cx, cy = x - 5 + xs.mean() + (int(x) - x), int(y) - 5 + ys.mean()
    else:
        cx, cy = x, y
    if d == 0:
        cx, cy = 66.5, 187.0  # origin point sits on the axis corner
    c = caps(cx)
    near = [v for v in c if abs(v - cy) > 3]
    print(d, f"({cx:.1f},{cy:.1f})", [round(v, 1) for v in near])
    pts.append((cx, cy)); labs.append(str(d))
    rows.append((d, cx, cy, near))

# Assign bars by inspection of the printed cap lists (see notes in CSV)
out = []
for d, cx, cy, near in rows:
    val = ay * cy + by; day = ax_ * cx + bx
    ups = [v for v in near if v < cy]; dns = [v for v in near if v > cy]
    eh, note, bar = "", "", (cx, None, None)
    if d in (0, 1):
        note = "no control bar visible (caps in this column belong to y ticks / OGs series)"
    elif d == 7:
        u, dn = 116.0, 148.0  # 142.5 is the OGs lower cap (OGs 67/142.5 symmetric about 105)
        eh = round(abs(ay) * (dn - u) / 2, 3)
        note = f"manual cap choice; upper {abs(ay)*(cy-u):.2f} lower {abs(ay)*(dn-cy):.2f}"
        bar = (cx, u, dn)
    elif d == 2:
        u = max(ups); eh = round(abs(ay) * (cy - u), 3)
        note = "upper cap only, very close to marker (low confidence)"
        bar = (cx, u, None)
    elif d >= 8:
        # two bars present; report both symmetric pairs
        pairs = []
        for u in ups:
            for dn in dns:
                a = abs((cy - u) - (dn - cy)) / max(cy - u, dn - cy)
                if a < 0.3:
                    pairs.append((round(abs(ay) * (dn - u) / 2, 2), u, dn))
        pairs = sorted(set(pairs))
        note = ("control and OGs markers coincide; two bars present, ownership ambiguous; candidate "
                "half-lengths " + ", ".join(str(p[0]) for p in pairs))
        if pairs:
            bar = (cx, pairs[0][1], pairs[-1][2])
    elif ups and dns:
        u = max(ups); dn = min(dns)
        eh = round(abs(ay) * (dn - u) / 2, 3)
        note = f"upper {abs(ay)*(cy-u):.2f} lower {abs(ay)*(dn-cy):.2f}"
        bar = (cx, u, dn)
    elif ups:
        u = max(ups); eh = round(abs(ay) * (cy - u), 3)
        note = "upper cap only (lower hidden by axis/marker)"
        bar = (cx, u, None)
    else:
        note = "no bar visible"
    out.append({"Series": S, "Time (days)": round(day, 2), "Ethylene (uL/kg/h)": round(val, 3),
                "Error half-length": eh, "Notes": note})
    bars.append(bar)
    print(d, round(day, 2), round(val, 3), eh, note)
write_csv(OUT + r"\MA16.csv", out)
overlay(img, pts, OUT + r"\MA16_overlay.png", bars=bars, scale=4, labels=labs)
