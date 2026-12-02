"""Pass-2 blind re-digitisation: Ito et al. 2021 (PLoS ONE) Fig 3C, RIN/RIN (wild type, open
triangles, grey line). Axis 'Ethylene production (nL/g/h)' = uL kg-1 h-1; x 'Days after breaker'.

Calibration: y inside ticks at rows 175, 604, 1034, 1462.5 for 6, 4, 2, 0 (labels at the same
rows). x: tick-label centres 2427.5, 2573, 2717.5, 2860, 3005, 3147.5, 3291.5 for days 1..7
(tick at 2427.5 confirmed below the axis).
Markers: eye guesses from the full view, refined to the bounding-box centre of the black (<50)
triangle outline component nearest the guess. Error bars: caps listed in the marker column.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig\verification")
from common import *

P = FIG + r"\ITO21\pone.0249575.g003_large.png"
img = load(P); g = load(P, gray=True)
ay, by, ry = linfit([175, 604, 1034, 1462.5], [6, 4, 2, 0])
ax_, bx, rx = linfit([2427.5, 2573, 2717.5, 2860, 3005, 3147.5, 3291.5], [1, 2, 3, 4, 5, 6, 7])
print(f"y res {ry:.4f} px/unit {1/abs(ay):.1f}; x res {rx:.3f} px/day {1/ax_:.1f}")
guess = [(2429, 1306), (2573, 1140), (2717, 803), (2860, 551), (3004, 379), (3147, 440), (3291, 588)]
mask = (g < 50).astype(np.uint8)


def tri_centre(x, y, R=34):
    x0, y0 = x - R, y - R
    sub = mask[y0:y0 + 2 * R, x0:x0 + 2 * R]
    n, lab, st, cen = cv2.connectedComponentsWithStats(sub, 8)
    best = None
    for i in range(1, n):
        bxx, byy, w, h, a = st[i]
        if w < 18 or h < 18 or w > 60 or h > 60:
            continue
        d = np.hypot(bxx + w / 2 - R, byy + h / 2 - R)
        if best is None or d < best[0]:
            best = (d, x0 + bxx + w / 2 - 0.5, y0 + byy + h / 2 - 0.5, w, h)
    return best


def caps(cx, y0, y1):
    cxi = int(round(cx)); out = []
    for y in range(y0, y1):
        row = g[y] < 170
        if not row[cxi]:
            continue
        l = cxi
        while l > 0 and row[l - 1]:
            l -= 1
        r = cxi
        while r < len(row) - 1 and row[r + 1]:
            r += 1
        if 10 <= r - l + 1 <= 30:
            out.append(y)
    grp = []
    for y in out:
        if grp and y - grp[-1][-1] <= 1:
            grp[-1].append(y)
        else:
            grp.append([y])
    return [float(np.mean(G)) for G in grp if len(G) <= 5]


rows, pts, bars, labs = [], [], [], []
for d, (x, y) in enumerate(guess, start=1):
    t = tri_centre(x, y)
    cx, cy, w, h = t[1], t[2], t[3], t[4]
    c = [v for v in caps(cx, 140, 1460) if abs(v - cy) > h / 2 + 2]
    ups = [v for v in c if v < cy]; dns = [v for v in c if v > cy]
    up = max(ups) if ups else None; dn = min(dns) if dns else None
    print(d, f"({cx:.1f},{cy:.1f}) box {w}x{h}", [round(v) for v in c])
    rows.append([d, cx, cy, w, h, up, dn])
    pts.append((cx, cy)); labs.append(str(d))

S = "ITO21 Fig3C RIN/RIN (WT, open triangles)"
out = []
for d, cx, cy, w, h, up, dn in rows:
    val = ay * cy + by
    hs, note = [], f"triangle bbox {w}x{h}px, centre = bbox centre"
    if up is not None and dn is not None and abs((cy - up) - (dn - cy)) / max(cy - up, dn - cy) < 0.25:
        eh = abs(ay) * (dn - up) / 2
        note += f"; upper {abs(ay)*(cy-up):.3f} lower {abs(ay)*(dn-cy):.3f}"
        bars.append((cx, up, dn))
    elif up is not None:
        eh = abs(ay) * (cy - up)
        note += "; upper cap only used (lower cap missing or asymmetric/other series)"
        bars.append((cx, up, None))
    else:
        eh = None; note += "; no bar found"
        bars.append((cx, None, None))
    out.append({"Series": S, "Time (days)": round(ax_ * cx + bx, 3), "Ethylene (uL/kg/h)": round(val, 3),
                "Error half-length": round(eh, 3) if eh is not None else "", "Notes": note})
    print(d, round(ax_ * cx + bx, 3), round(val, 3), None if eh is None else round(eh, 3), note)
write_csv(OUT + r"\ITO21.csv", out)
crop = img[100:1560, 2250:3364].copy()
overlay(crop, [(x - 2250, y - 100) for x, y in pts], OUT + r"\ITO21_overlay.png",
        bars=[(x - 2250, None if a is None else a - 100, None if b is None else b - 100) for x, a, b in bars],
        scale=1, labels=labs)
