"""Pass-2 blind re-digitisation: Gamrasni et al. 2020 (Agronomy 10:1669) Fig 2A-C ethylene,
pmole kg-1 s-1, days after harvest at 20 C. Both series in each panel are digitised because the
figure image carries no legend: filled circles + solid line and open circles + dashed line.
Which one is the untreated control must be taken from the caption (not in the image).

Calibration: tick-label bounding-box centres (label_centres.py); Excel-style axes have no tick
marks. x labels 4..18 at columns 408 ... 1996 (identical in all panels). y labels 0..100 per panel.
Markers: filled = centroid of dark blob after morphological opening (removes lines/whiskers),
open = ring fit. Error bars: whisker followed along the marker column to its end (cap).
Conversion: pmol kg-1 s-1 x 3600 x 1e-12 x Vm x 1e9, Vm = 8.314462618*293.15/101325 (20 C).
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig\verification")
from common import *

P = FIG + r"\GAM20\agronomy-10-01669-g002.png"
img = load(P); g = load(P, gray=True)
Vm = 8.314462618 * 293.15 / 101325
CONV = 3600 * 1e-12 * Vm * 1e9
print(f"conversion factor {CONV:.5f}")
ax_, bx, rx = linfit([408, 633.5, 862.2, 1089, 1313.5, 1543.8, 1769.8, 1996], [4, 6, 8, 10, 12, 14, 16, 18])
print(f"x res {rx:.3f} d; px/day {1/ax_:.2f}")
YL = {"A": [74, 188, 302.5, 417, 531, 645.5], "B": [909, 1026, 1143, 1257.5, 1375, 1492],
      "C": [1807.5, 1913.5, 2022, 2128, 2234, 2343]}
DAYS = [4, 6, 8, 10, 11, 13, 15, 17, 18]
S = 1.2172  # display->original scale used for the eye guesses (2113/1736)
GUESS = {  # display-pixel y guesses (filled, open) per day
    "A": ([468, 440, 332, 135, 413, 390, 350, 350, 423], [513, 500, 486, 457, 410, 298, 167, 237, 275]),
    "B": ([985, 952, 866, 915, 1121, 1042, 1069, 1128, 1124], [1160, 1126, 1116, 1058, 990, 928, 846, 890, 957]),
    "C": ([1683, 1562, 1590, 1743, 1776, 1764, 1810, 1828, 1828], [1711, 1643, 1563, 1598, 1631, 1618, 1659, 1745, 1752]),
}
# Manual cap assignments where automatic symmetric pairing is unsafe (rows = cap pixel rows
# from caps_probe.py on the marker column, checked on the overlay).
OVERRIDE = {
    ("A", "filled", 11): (423.5, 572.5, "AMBIGUOUS: two bars at day 11 (caps 423.5/572.5 = +/-13.0 and "
                          "~484/532 = +/-4.2 pmol); filled and open markers coincide so ownership unknown; "
                          "larger bar recorded"),
    ("A", "open", 11): (484.0, 532.0, "AMBIGUOUS: see filled day 11; smaller bar recorded"),
    ("B", "filled", 10): (1040.5, 1183.5, "lower cap at 1183.5 coincides with open-series upper cap"),
    ("B", "open", 10): (1183.5, 1387.5, "upper cap at 1183.5 shared/overlapping with filled-series lower cap"),
    ("C", "filled", 8): (None, None, "no separable bar (open marker and its bar overlap)"),
    ("A", "open", 4): (None, None, "short bar visible (~+5 pmol) but caps merge with filled-marker bar; not read"),
    ("A", "open", 8): (None, None, "short bar visible (~+/-3 pmol) but caps too close to marker; not read"),
    ("B", "filled", 4): (None, None, "isolated cap near 31 pmol at day 4 on the axis line; ownership unclear"),
    ("B", "open", 4): (None, None, "isolated cap near 31 pmol at day 4 on the axis line; ownership unclear"),
    ("C", "open", 4): (None, None, "lower cap near 44 pmol visible, upper hidden; not read"),
    ("C", "filled", 13): (None, None, "short bar (~+/-4 pmol) visible; lower cap hidden by marker; not read"),
    ("C", "open", 18): (None, None, "short bar (~+/-5 pmol) visible; not read automatically"),
}
dark = (g < 90).astype(np.uint8)
opened = cv2.morphologyEx(dark, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))


def filled_centre(x, y, R=24):
    x0, y0 = int(x - R), int(y - R)
    sub = opened[y0:y0 + 2 * R, x0:x0 + 2 * R]
    ys, xs = np.nonzero(sub)
    if len(xs) < 30:
        return None
    return x0 + xs.mean(), y0 + ys.mean(), np.sqrt(len(xs) / np.pi)


def caps_in_column(cx, y0, y1, wmin=18, wmax=40, maxthick=9):
    """Rows (group centres) where a horizontal dark run through cx is wmin..wmax px wide and
    at most maxthick rows thick: candidate error-bar caps."""
    cxi = int(round(cx)); hits = []
    for y in range(y0, y1):
        row = g[y] < 200
        if not row[cxi]:
            continue
        l = cxi
        while l > 0 and row[l - 1]:
            l -= 1
        r = cxi
        while r < len(row) - 1 and row[r + 1]:
            r += 1
        if wmin <= r - l + 1 <= wmax:
            hits.append(y)
    groups = []
    for y in hits:
        if groups and y - groups[-1][-1] <= 1:
            groups[-1].append(y)
        else:
            groups.append([y])
    return [float(np.mean(G)) for G in groups if len(G) <= maxthick]


def pair_caps(cy, caps, others, rr=17):
    """Choose (upper, lower) caps for a marker at cy: candidate caps not within rr px of any
    marker centre in the column; pick the most symmetric pair. Returns (up, dn, asym)."""
    cand = [c for c in caps if all(abs(c - o) > rr for o in others)]
    ups = [c for c in cand if c < cy - rr]; dns = [c for c in cand if c > cy + rr]
    best = None
    for u in ups:
        for d in dns:
            a = abs((cy - u) - (d - cy)) / max(cy - u, d - cy)
            if best is None or a < best[2]:
                best = (u, d, a)
    return best


all_rows = {}
for pan in "ABC":
    ay, by, ry = linfit(YL[pan], [100, 80, 60, 40, 20, 0])
    print(f"panel {pan}: y res {ry:.3f}; px/unit {1/abs(ay):.3f}")
    pts, bars, labs, rows = [], [], [], []
    yr = (int(min(YL[pan])) - 30, int(max(YL[pan])) - 4)
    found = {}
    for kind, gy in zip(("filled", "open"), GUESS[pan]):
        for d, yd in zip(DAYS, gy):
            x = (d - bx) / ax_; y = yd * S
            if kind == "filled":
                fc = filled_centre(x, y)
                if fc is None:
                    print(pan, kind, d, "no blob"); continue
                cx, cy, r = fc
            else:
                cx, cy, r, sc = ring_refine(g, x, y, (11.0, 15.0), 8)
            found[(kind, d)] = (cx, cy, r)
    for kind in ("filled", "open"):
        for d in DAYS:
            if (kind, d) not in found:
                continue
            cx, cy, r = found[(kind, d)]
            others = [v[1] for k, v in found.items() if k[1] == d]
            # day 4 whiskers sit on the y-axis line: probe 3 px right of centre
            caps = caps_in_column(cx + (3 if d == 4 else 0), *yr)
            pc = pair_caps(cy, caps, others)
            if "-v" in sys.argv:
                print(pan, kind, d, f"cy={cy:.1f}", [round(c) for c in caps], pc)
            val = ay * cy + by
            note = f"{kind} r={r:.1f}px"
            up = dn = None; eh = None
            if pc is not None and pc[2] <= 0.25:
                up, dn, a = pc
                eh = abs(ay) * (dn - up) / 2
                note += f"; caps upper {abs(ay)*(cy-up):.1f} lower {abs(ay)*(dn-cy):.1f} pmol"
                other_near = [o for o in others if o != cy and up < o < dn]
                if other_near:
                    note += "; other series' marker lies inside this bar: assignment by symmetry, check"
            else:
                note += "; no symmetric cap pair found (bar hidden by marker, or ambiguous)"
                if pc is not None:
                    note += f" [best pair asym {pc[2]:.2f} rejected]"
            if (pan, kind, d) in OVERRIDE:
                ov = OVERRIDE[(pan, kind, d)]
                up, dn = ov[0], ov[1]
                eh = abs(ay) * (dn - up) / 2 if up is not None else None
                note = f"{kind} r={r:.1f}px; MANUAL bar: " + ov[2]
                if up is not None:
                    note += f" (upper {abs(ay)*(cy-up):.1f} lower {abs(ay)*(dn-cy):.1f} pmol)"
            rows.append({"Series": f"GAM20 Fig2{pan} {kind} circles", "Time (days)": round(ax_ * cx + bx, 2),
                         "Ethylene (uL/kg/h)": round(val * CONV, 3),
                         "Error half-length": round(eh * CONV, 3) if eh is not None else "",
                         "Notes": f"orig {val:.1f} pmol/kg/s" + (f" +/- {eh:.1f}" if eh is not None else "")
                                  + f"; nominal day {d}; " + note})
            pts.append((cx, cy)); bars.append((cx, up, dn)); labs.append(f"{val:.0f}")
            print(f"{pan} {kind:6s} d{d:2d} day {ax_*cx+bx:5.2f} val {val:6.1f} err {eh if eh is None else round(eh,1)}")
    y0p = {"A": 30, "B": 870, "C": 1700}[pan]
    crop = img[y0p:y0p + 700, 200:2080].copy()
    overlay(crop, [(x - 200, y - y0p) for x, y in pts], OUT + rf"\GAM20_{pan}_overlay.png",
            bars=[(x - 200, None if a is None else a - y0p, None if b is None else b - y0p) for x, a, b in bars],
            scale=1, labels=labs)
    all_rows[pan] = rows
out = []
for pan in "ABC":
    out += all_rows[pan]
out.append({"Series": "GAM20 Fig2 (all panels)", "Notes": "Figure image has no legend: which symbol is the "
            "untreated control must be confirmed from the caption. Error type not stated in image."})
write_csv(OUT + r"\GAM20.csv", out)
