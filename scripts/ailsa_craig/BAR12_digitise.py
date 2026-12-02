"""Digitise Barry CS et al. (2012) Plant Physiol 159:1086, Fig 4B: ethylene of DETACHED Ailsa Craig (AC) fruit,
1-10 days after harvest at mature green (room temperature).  AC = solid black line (no markers), SE bars.

Source (read-only): data/experimental/ailsa_craig/source_figures/BAR12/PP_197483_gs_f4.jpg (697 x 1095 px,
PMC3387696 CDN).  Panel B occupies rows ~560-1060.
Method (two passes)
  * y axis: tick stubs left of the 7-px-thick axis (col 85): 20, 15, 10, 5, 0 -> linear fit.
  * x axis: Excel category axis; day d centre = midpoint between tick marks d-1 and d (row 998 runs).
  * Pass A (line): the AC line is the topmost dark trace from day 4 on (legend excluded by row window).
    Its centre (middle of the dark run) is read in columns 8-22 px left and right of each day centre
    (outside the 13-px error-bar caps), a straight line is fitted on each side and both are evaluated at
    the day centre; the vertex = mean of the two.
  * Pass B (caps): Excel SE bars are symmetric, so the mean of the upper and lower cap rows of the AC bar
    (13-px-wide horizontal runs centred on the day column) also gives the value; SE = half the cap distance.
  * Days 1-3: AC, l1 and l2 lines overlap on the x axis (all ~0); value = top edge of the merged trace
    + half the AC line thickness (7 px); flagged, tolerance widened.  Their SE caps are visible above the
    traces (only the upper cap; the lower one is hidden in the axis) -> SE = upper cap - value.
Run: python -I -B scripts/ailsa_craig/BAR12_digitise.py
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
import os
import numpy as np
import cv2
from ac_new_common import SRC, OUT, mid, fmt, write_rows

IMG = os.path.join(SRC, "BAR12", "PP_197483_gs_f4.jpg")
im = cv2.imread(IMG, cv2.IMREAD_GRAYSCALE)
assert im is not None and im.shape == (1095, 697), im.shape
D = im < 128


def runs(idx):
    idx = list(idx)
    if not idx:
        return []
    out, cur = [], [idx[0]]
    for i in idx[1:]:
        if i - cur[-1] <= 1:
            cur.append(i)
        else:
            out.append(cur); cur = [i]
    out.append(cur)
    return out


yt = [float(np.mean(r)) for r in runs(np.where(D[560:1000, 85])[0] + 560)]
assert len(yt) == 5, yt
vals = np.array([20, 15, 10, 5, 0], float)
ay, by = np.polyfit(yt, vals, 1)
print(f"y: value = {ay:.5f}*row + {by:.4f}; px/unit {1/abs(ay):.2f}; ticks {np.round(yt,1).tolist()}; "
      f"max resid {np.abs(vals-(ay*np.array(yt)+by)).max():.3f}")
v = lambda r: ay * r + by
AXIS_TOP = 988  # first row of the thick x axis
xt = [float(np.mean(r)) for r in runs(np.where(D[998, 80:695])[0] + 80)]
assert len(xt) == 11, xt
xc = [(a + b) / 2 for a, b in zip(xt[:-1], xt[1:])]
print("day centres", [round(c, 1) for c in xc])

LINE_T = 7.0  # AC line thickness in px (legend sample rows 787-793)


def stem_caps(ci, y0, lo=600):
    """Walk the 2-px error-bar stem (column of longest vertical dark run within c-4..c+4) up and down from
    row y0 until it ends; return (upper cap centre, lower cap centre or None, stem column)."""
    best = None
    for col in range(ci - 4, ci + 5):
        r0 = int(round(y0)); up = r0
        while up - 1 >= lo and D[up - 1, col]: up -= 1
        dn = r0
        while dn + 1 < AXIS_TOP and D[dn + 1, col]: dn += 1
        # a stem column must stay narrow (<= 3 px wide) on most rows outside the line band
        narrow = [r for r in range(up, dn + 1) if abs(r - y0) > 8 and D[r, col] and not D[r, col - 3] and not D[r, col + 3]]
        score = len(narrow)
        if best is None or score > best[0]:
            best = (score, col, up, dn)
    _, col, up, dn = best
    upper = up + 0.5
    lower = None if dn >= AXIS_TOP - 1 else dn - 0.5
    return upper, lower, col


def top_run_centre(col, lo, hi):
    rr = runs(np.where(D[lo:hi, col])[0] + lo)
    return None if not rr else (rr[0][0] + rr[0][-1]) / 2.0, rr


res = []
prev = None
for d, c in enumerate(xc, 1):
    ci = int(round(c))
    if d <= 3:
        lo = 930
        # top edge of merged traces in columns c+-8..12 (outside caps), excluding error-bar stems
        tops = []
        for off in list(range(-12, -7)) + list(range(8, 13)):
            col = ci + off
            rr = [r for r in runs(np.where(D[lo:AXIS_TOP, col])[0] + lo) if len(r) >= 3]
            if rr:
                tops.append(rr[0][0])
        top = float(np.median(tops)) if tops else AXIS_TOP
        yA = top + LINE_T / 2 - 0.5
        yA = min(yA, AXIS_TOP - 0.5 + 3)  # cannot be below axis centre line
        up, _, scol = stem_caps(ci, top + 1, lo)
        yB = None
        se = (v(up) - v(yA)) if up is not None else None
        res.append(dict(day=d, c=c, yA=yA, yB=yB, y=yA, se=se, caps=[up] if up else [], flag=True))
        continue
    lo = 600
    left, right = [], []
    for off in list(range(-22, -7)) + list(range(8, 23)):
        col = ci + off
        rr = [r for r in runs(np.where(D[lo:AXIS_TOP, col])[0] + lo) if len(r) >= 4]
        if not rr:
            continue
        cen = (rr[0][0] + rr[0][-1]) / 2.0
        (left if off < 0 else right).append((col, cen))
    ests = [np.polyval(np.polyfit([a for a, _ in side], [b for _, b in side], 1), c) for side in (left, right) if len(side) >= 4]
    yA = float(np.mean(ests))  # day 10 = line end: left side only
    upc, dnc, scol = stem_caps(ci, yA)
    used = [upc] + ([dnc] if dnc is not None else [])
    if dnc is not None:
        yB = (upc + dnc) / 2; se = (dnc - upc) / 2 * abs(ay)
    else:
        yB = None; se = v(upc) - v(yA)
    y = yA if yB is None else (yA + yB) / 2
    res.append(dict(day=d, c=c, yA=yA, yB=yB, y=y, se=se, caps=used, flag=False))

# Overlay inspection: at days 4-6 the AC SE bar is hidden inside the steep 7-px line, and the stem walk only
# finds the line's own vertical extent (11 px = line thickness / cos(slope)), so pass B is not a cap reading
# there -> value = pass A, SE blank.  Day 3: three bars overlap near 0.5-1.0 and cannot be assigned -> SE blank.
HIDDEN = {3, 4, 5, 6}
for r in res:
    if r["day"] in HIDDEN:
        r["yB"] = None; r["y"] = r["yA"]; r["se"] = None; r["caps"] = []
for r in res:
    a = v(r["yA"]); b = None if r["yB"] is None else v(r["yB"])
    print(f"day {r['day']:2d}: pass A {a:6.2f}  pass B {'   -  ' if b is None else f'{b:6.2f}'}  -> {v(r['y']):6.2f}  "
          f"SE {'-' if r['se'] is None else f'{r['se']:.2f}'}  caps {np.round(r['caps'],1).tolist()}")

DID = "BAR12-F4B-AC"
URL = "https://doi.org/10.1104/pp.112.197483"
REF = "Barry et al. (2012) — Fig 4B AC"
EXP = "Barry 2012 | Ailsa Craig WT | detached at MG, held at room temperature | RT (not stated) | Fig 4B"
BASE = ("AC parental cultivar (originally Glasshouse Crops Research Institute, Littlehampton; recurrent parent of "
        "TGRC l1 LA3717 / l2 LA3581), not transgenic. Greenhouse-grown (conditions for fruit plants not stated). "
        "Mature green fruit harvested (DPA not given; AC anthesis-to-ripening onset ~33 d, Fig 4A) and held at "
        "room temperature 24 h before the first reading; then sealed each day 2 h in glass jars, 1 mL headspace, "
        "Carle AGC 100 GC-FID (alumina column). Same fruit presumably re-measured daily (not stated). Mean of 3 "
        "replicates +/- SE (replicate = fruit or group not stated). Line without markers; Excel category axis. "
        "Temperature column blank: 'room temperature' with no value.")
APPL = ("Core candidate pending temperature - detached MG fruit, daily 1-10 d, smooth full rise to peak, n=3 SE; "
        "but 'room temperature' unstated and MG maturity not defined, so use as Support until RT is fixed")
tolA = 1.0 * abs(ay)
rows = []
for r in res:
    val = v(r["y"])
    if r["flag"]:
        tol = 3.5 * abs(ay)
        extra = (" Days 1-3: AC, l1 and l2 traces overlap on the x axis; value from the top edge of the merged trace "
                 "+ half line width (indistinguishable from 0 within tolerance). " + ("SE blank: overlapping bars cannot be assigned."
                 if r["day"] == 3 else "SE from the only visible upper cap, which may belong to l1/l2 (overlapping bars)."))
    else:
        tol = max(tolA, abs(v(r["yA"]) - v(r["yB"])) / 2) if r["yB"] is not None else 2 * tolA
        extra = "" if r["yB"] is not None else (" SE bar hidden inside the thick line (SE < ~0.3); value from line pass only."
                                                if r["day"] in HIDDEN else " Only one cap resolved; value from line pass only.")
    rows.append({"Fruit": "Tomato Ailsa Craig WT", "Time (days)": str(r["day"]), "Ethylene (µL/kg/h)": fmt(max(val, 0)),
                 "Temp (°C)": "", "Std Dev": fmt(r["se"]), "Reference": REF, "Image Available?": "No",
                 "Time Origin": "Days after harvest at mature green (detached; held at room temperature)",
                 "Experiment": EXP, "Notes": BASE + extra, "Hue Angle": "", "Dataset ID": DID,
                 "Measurement ID": mid(DID, r["day"], "AC"), "Image Match": "None", "Image QC": "No photos of these fruit",
                 "Image Source": "", "Source URL": URL, "Figure": "Fig 4B", "Original value": fmt(max(val, 0)),
                 "Original units": "Ethylene (nl g-1 h-1)", "Conversion": "x1 (nL g-1 h-1 = uL kg-1 h-1)",
                 "Error type": "SE, n=3 replicates", "n": "3", "Colour metric": "", "Colour value": "",
                 "Extraction method": "Manual pixel digitisation (line-segment fit + symmetric SE-cap midpoint, 2 passes)",
                 "Extraction tolerance": fmt(tol), "Lab group": "Barry lab, Michigan State University (with Giovannoni, BTI)",
                 "Applicability": APPL})
write_rows("BAR12", rows)

# ---- overlay
K = 2
pb = cv2.cvtColor(im[560:1060, :], cv2.COLOR_GRAY2BGR)
ov = cv2.resize(pb, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC)
Y = lambda row: int(round((row - 560) * K))
for t in yt:
    cv2.line(ov, (60 * K, Y(t)), (84 * K, Y(t)), (0, 160, 0), 2)
pts = []
for r in res:
    X = int(round(r["c"] * K)); pts.append((X, Y(r["y"])))
    cv2.circle(ov, (X, Y(r["y"])), 7, (0, 0, 255), 2)
    for cp in r["caps"]:
        cv2.line(ov, (X - 16, Y(cp)), (X + 16, Y(cp)), (255, 0, 0), 2)
    cv2.putText(ov, f"{max(v(r['y']),0):.2f}", (X - 22, Y(r["y"]) - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
cv2.polylines(ov, [np.array(pts, np.int32)], False, (0, 0, 255), 1)
ov = cv2.copyMakeBorder(ov, 0, 30, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
cv2.putText(ov, "BAR12 Fig 4B AC: red = value read, blue = SE caps used, green = y ticks", (8, ov.shape[0] - 10),
            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 200), 1)
cv2.imwrite(os.path.join(OUT, "BAR12_overlay.png"), ov)
print("wrote overlay")
