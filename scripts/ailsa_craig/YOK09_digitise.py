"""Digitise Yokotani et al. (2009) J Exp Bot 60:3433, Fig 5: wild-type Ailsa Craig
WITHOUT 1-MCP (open circles), ethylene production vs days after harvest at 35 DAA, 24 C.

Input : data/experimental/ailsa_craig/source_figures/YOK09/jexboterp185f05_ht.jpg (485x367, grey)
Output: data/experimental/ailsa_craig/digitised/YOK09.csv
        data/experimental/ailsa_craig/digitised/YOK09_overlay.png

Method (stated per EXTRACTION_SPEC.md):
  * Y axis: inward tick marks at 1..10 found on the left frame, plus the x-axis line (0);
    least-squares linear fit.  X axis: the major ticks are not drawn, but faint minor ticks
    (one per day) are visible for days 10-20 just above the x axis; their positions are fitted
    linearly (day 10 identified as the tick under the "10" label).
  * Marker centres: manual seed picked on 5-10x zoomed crops, then
      pass A = normalised cross-correlation with a ring template (sub-pixel grid search),
      pass B = least-squares circle fit to dark ring pixels in an annulus (outliers trimmed).
    For markers partly covered by other series (days 1 and 3) only the upper half of the
    ring is used in both passes.  Final value = pass A; tolerance = max(|A-B|, 1.5 px).
  * Error bars (SE, n=3): outer cap rows found automatically along the whisker column;
    half-length = mean of upper and lower arm where both are visible.  Bars hidden inside
    the marker or behind other series' markers are left blank and flagged.

Run:  $env:PYTHONDONTWRITEBYTECODE="1"; & "<python312>" -I scripts/ailsa_craig/YOK09_digitise.py
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import hashlib
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
SRC = ROOT / "data/experimental/ailsa_craig/source_figures/YOK09/jexboterp185f05_ht.jpg"
OUT_DIR = ROOT / "data/experimental/ailsa_craig/digitised"
CSV_OUT = OUT_DIR / "YOK09.csv"
PNG_OUT = OUT_DIR / "YOK09_overlay.png"

img = cv2.imread(str(SRC), cv2.IMREAD_GRAYSCALE)
assert img is not None and img.shape == (367, 485), img.shape
G = img.astype(np.float32)

# ---------------------------------------------------------------- axis calibration
LEFT_X, XAXIS_Y = 47, 320          # frame lines (3 px wide: cols 46-48, rows 319-321)


def find_y_ticks():
    strip = img[:, LEFT_X + 2:LEFT_X + 6] < 128          # inward ticks right of the frame
    rows = [y for y in range(5, 316) if strip[y].sum() >= 3]
    # merge adjacent rows
    groups, cur = [], [rows[0]]
    for y in rows[1:]:
        if y - cur[-1] <= 1:
            cur.append(y)
        else:
            groups.append(cur); cur = [y]
    groups.append(cur)
    return [float(np.mean(g)) for g in groups]


ytick_px = sorted(find_y_ticks())                    # top (10) ... bottom (1)
assert len(ytick_px) == 10, ytick_px
ytick_val = list(range(10, 0, -1))
ycal_px = ytick_px + [320.0]                          # x-axis line centre = 0
ycal_val = ytick_val + [0]
ky, cy0 = np.polyfit(ycal_px, ycal_val, 1)           # value = ky*py + cy0
y_resid = np.array(ycal_val) - (ky * np.array(ycal_px) + cy0)
PX_PER_Y = -1.0 / ky


def yval(py):
    return ky * py + cy0


def find_x_minor_ticks():
    # faint grey ticks (value ~180-230) in rows 315-318, right half where no markers sit
    band = img[315:319, :].astype(int)
    cols = [x for x in range(240, 480) if (band[:, x] < 236).sum() >= 3]
    groups, cur = [], [cols[0]]
    for x in cols[1:]:
        if x - cur[-1] <= 1:
            cur.append(x)
        else:
            groups.append(cur); cur = [x]
    groups.append(cur)
    return [float(np.mean(g)) for g in groups]


xt = find_x_minor_ticks()
# keep only isolated tick-like groups (width <= 3 px)
xt = [x for x in xt if x > 245]
LABEL10_CX = 253.5                                    # centre of the "10" label (cols 247-260)
i10 = int(np.argmin([abs(x - LABEL10_CX) for x in xt]))
xtick_day = [10 + (i - i10) for i in range(len(xt))]
kx, cx0 = np.polyfit(xt, xtick_day, 1)
x_resid = np.array(xtick_day) - (kx * np.array(xt) + cx0)


def xday(px):
    return kx * px + cx0


# ---------------------------------------------------------------- markers
# day: (seed_x, seed_y, occluded_lower_half)  seeds picked by eye on zoomed crops
SEEDS = {
    1: (59.8, 316.3, True),    # lower half hidden by the WT+1-MCP / RiEIL squares
    2: (80.9, 316.2, False),
    3: (101.3, 314.8, True),   # lower half hidden by a square
    4: (121.6, 267.0, False),
    5: (143.0, 231.5, False),
    7: (185.3, 180.8, False),
    9: (227.5, 117.9, False),
    11: (270.1, 164.0, False),
    13: (312.8, 215.4, False),
    15: (355.9, 259.2, False),
    18: (420.9, 253.6, False),
    20: (463.4, 290.5, False),
}
R_RING = 6.75      # ring radius (px), fitted on the unobstructed markers
T_RING = 1.6


def ring_template(r, t, size=21, upper_only=False):
    c = size // 2
    yy, xx = np.mgrid[0:size, 0:size]
    d = np.hypot(xx - c, yy - c)
    tpl = 255 * (1 - np.clip(1 - np.abs(d - r) / t, 0, 1))
    mask = np.ones_like(tpl)
    if upper_only:
        mask[yy > c - 1] = 0
    return tpl.astype(np.float32), mask.astype(bool)


def pass_a(sx, sy, upper):
    """Sub-pixel grid search of NCC between a ring template and the image."""
    tpl, mask = ring_template(R_RING, T_RING, upper_only=upper)
    t = tpl[mask]; t = (t - t.mean()) / t.std()
    best = (-9, sx, sy)
    for cx in np.arange(sx - 3, sx + 3.01, 0.25):
        for cy in np.arange(sy - 3, sy + 3.01, 0.25):
            patch = cv2.getRectSubPix(G, (21, 21), (float(cx), float(cy)))
            v = patch[mask]
            if v.std() == 0:
                continue
            s = float(np.mean(t * (v - v.mean()) / v.std()))
            if s > best[0]:
                best = (s, cx, cy)
    return best


def pass_b(cx, cy, upper):
    """Least-squares (Kasa) circle fit to dark pixels in an annulus, trimmed."""
    ys, xs = np.mgrid[int(cy) - 10:int(cy) + 11, int(cx) - 10:int(cx) + 11]
    d = np.hypot(xs - cx, ys - cy)
    sel = (img[ys, xs] < 128) & (d > R_RING - 2.2) & (d < R_RING + 2.2)
    if upper:
        sel &= ys < cy - 1
    x, y = xs[sel].astype(float), ys[sel].astype(float)
    for _ in range(4):
        if upper:          # radius fixed, fit centre only (arc is too short for a free radius)
            def resid(c):
                return np.hypot(x - c[0], y - c[1]) - R_RING
            from scipy.optimize import least_squares
            c = least_squares(resid, [cx, cy]).x
            a, b, r = c[0], c[1], R_RING
        else:
            A = np.c_[2 * x, 2 * y, np.ones_like(x)]
            sol, *_ = np.linalg.lstsq(A, x ** 2 + y ** 2, rcond=None)
            a, b = sol[0], sol[1]
            r = np.sqrt(sol[2] + a ** 2 + b ** 2)
        res = np.abs(np.hypot(x - a, y - b) - r)
        keep = res < max(1.2, np.percentile(res, 80))
        if keep.all():
            break
        x, y = x[keep], y[keep]
    return a, b, r, len(x)


def whisker_cap(cx, cy, direction):
    """Follow the whisker from the ring edge outward; return the cap row (or None)."""
    c = int(round(cx))
    y = int(round(cy + direction * (R_RING + 1.5)))
    col_dark = lambda yy: (img[yy, c - 1:c + 2] < 140).any()
    if not col_dark(y):
        return None
    last = y
    while 0 < y < img.shape[0] - 1 and col_dark(y):
        last = y
        y += direction
    # cap rows: rows within 2 px of the whisker end whose dark run around c is >= 5 px
    caps = []
    for yy in range(last - 2, last + 3):
        seg = img[yy, c - 6:c + 7] < 140
        if not seg[6]:
            continue
        l = 6
        while l > 0 and seg[l - 1]:
            l -= 1
        r = 6
        while r < 12 and seg[r + 1]:
            r += 1
        if r - l + 1 >= 5:
            caps.append(yy)
    return float(np.mean(caps)) if caps else None


# bars that cannot be read: (day, reason)
HIDDEN_BAR = {
    1: "SE bar not visible (marker partly hidden; bar inside marker or behind other markers)",
    2: "SE bar not visible: inside the marker, so SE < ~0.22",
    3: "SE bar not visible (marker partly hidden; bar inside marker or behind other markers)",
    15: "SE bar not readable: no WT cap visible; whiskers merge with RiEIL markers above/below",
    18: "SE bar not readable: hidden behind the WT+1-MCP square and RiEIL- circle",
    20: "SE bar not visible: inside the marker, so SE < ~0.22",
}

# Partly hidden markers (days 1, 3).  Both automated passes were checked against a pixel dump
# and fail here: at day 1 they lock onto the grey-filled RiEIL(-) circle (top edge row 306.5,
# centre ~313.3), whose crescent shows above the white WT(-) circle; at day 3 they are pulled
# down by the square edge at row 313.  The centre is therefore read manually by matching the
# half-chord-versus-row profile of the visible white-interior arc to the unobstructed day-2
# marker (centre 316.2): half-chords 3.0/4.5/6.0 px occur 6.2/5.2/3.4 rows above that centre.
#   day 1: inner white arc, half-chord 2.5 px at row 310 -> top ~309.7 -> centre ~316.4
#   day 3: half-chords 3/4.5/6 px at rows 308.0/309.2/310.8 -> centre 314.2-314.4
MANUAL_CENTRE = {1: (59.5, 316.4), 3: (102.2, 314.3)}

results = []
for day, (sx, sy, occl) in SEEDS.items():
    sa, ax, ay = pass_a(sx, sy, occl)
    bx, by, br, npx = pass_b(ax, ay, occl)
    if day in MANUAL_CENTRE:        # manual reading is primary; automated pass A kept as pass B
        bx, by, br, npx = ax, ay, R_RING, 0
        ax, ay = MANUAL_CENTRE[day]
    va, vb = yval(ay), yval(by)
    tol_px = max(abs(ay - by), 1.5)
    up = dn = None
    if day not in HIDDEN_BAR:
        cu = whisker_cap(ax, ay, -1)
        cd = whisker_cap(ax, ay, +1)
        up = (ay - cu) if cu is not None else None
        dn = (cd - ay) if cd is not None else None
        # day 7: top cap coincides with the ring top (whisker shorter than the
        # ring edge offset); read the top cap row manually from the 8x crop
        if day == 7 and up is None:
            up = ay - 173.9
    arms = [v for v in (up, dn) if v is not None]
    se = (np.mean(arms) / PX_PER_Y) if arms else None
    results.append(dict(day=day, ax=ax, ay=ay, bx=bx, by=by, br=br, score=sa, npx=npx,
                        val=va, valb=vb, tol=tol_px / PX_PER_Y, up=up, dn=dn, se=se,
                        xday=xday(ax), occl=occl))

# ---------------------------------------------------------------- report to console
print("Y fit: value = %.6f*py + %.4f  (%.3f px/unit); max resid %.4f" % (ky, cy0, PX_PER_Y, np.abs(y_resid).max()))
print("Y ticks px:", [round(v, 1) for v in ytick_px])
print("X minor ticks px:", [round(v, 1) for v in xt], "days", xtick_day)
print("X fit: day = %.5f*px + %.3f (%.3f px/day); max resid %.3f d" % (kx, cx0, 1 / kx, np.abs(x_resid).max()))
for r in results:
    print("d%2d xday %.2f  A(%.2f,%.2f) s=%.2f  B(%.2f,%.2f) r=%.2f n=%d  val %.3f / %.3f  tol %.3f  up %s dn %s se %s" % (
        r['day'], r['xday'], r['ax'], r['ay'], r['score'], r['bx'], r['by'], r['br'], r['npx'], r['val'], r['valb'], r['tol'],
        None if r['up'] is None else round(r['up'], 2), None if r['dn'] is None else round(r['dn'], 2),
        None if r['se'] is None else round(r['se'], 3)))

# ---------------------------------------------------------------- CSV
DATASET = "YOK09-F5-WT-no1MCP"
SERIES = "WT-no1MCP"
COLS = ["Fruit", "Time (days)", "Ethylene (µL/kg/h)", "Temp (°C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]

BASE_NOTE = ("MG fruit harvested 35 DAA (greenhouse 25/20 C); stored at 24 C in an airtight chamber with soda "
             "lime, opened daily for ventilation (mock-enclosed control). Assay: 3 h sealed at 24 C, 1 ml "
             "headspace, GC-FID; same stored fruit re-measured. SE of three replications (fruit per replication "
             "not stated). Fruit mass, chamber volume and pre-storage hold not stated for this experiment "
             "(the overnight 24 C hold is stated for the Fig 3 series). Colour not measured.")

rows = []
for r in results:
    d = r['day']
    t = float(d)
    note = BASE_NOTE
    flags = []
    if d == 1:
        flags.append("WT marker mostly hidden (RiEIL- circle behind, WT+1-MCP square in front); centre read manually "
                     "from the visible white upper arc. Automated fits give %.2f because they lock onto the RiEIL- circle; "
                     "tolerance covers both." % r['valb'])
    elif d == 3:
        flags.append("Lower half of WT marker hidden by a square; centre read manually from the upper arc "
                     "(automated fit %.2f)." % r['valb'])
    if d in HIDDEN_BAR:
        flags.append(HIDDEN_BAR[d] + ".")
    elif r['up'] is not None and r['dn'] is not None and abs(r['up'] - r['dn']) > 1.5:
        flags.append("SE arms asymmetric in the raster (up %.2f, down %.2f); mean used." % (r['up'] / PX_PER_Y, r['dn'] / PX_PER_Y))
    if flags:
        note = note + " Digitising: " + " ".join(flags)
    val = round(r['val'], 2)
    sd = "" if r['se'] is None else round(r['se'], 2)
    mid = "ECLN-" + hashlib.sha1(f"{DATASET}|{t:g}|{SERIES}".encode()).hexdigest()[:12]
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT",
        "Time (days)": f"{t:g}",
        "Ethylene (µL/kg/h)": f"{max(val, 0):.2f}",
        "Temp (°C)": "24",
        "Std Dev": "" if sd == "" else f"{sd:.2f}",
        "Reference": "Yokotani et al. (2009) — Fig 5 WT minus 1-MCP",
        "Image Available?": "No",
        "Time Origin": "Days after harvest at mature green (35 DAA)",
        "Experiment": "Yokotani 2009 | Ailsa Craig WT | no 1-MCP (daily-ventilated chamber, soda lime) | 24°C | Fig 5",
        "Notes": note,
        "Hue Angle": "",
        "Dataset ID": DATASET,
        "Measurement ID": mid,
        "Image Match": "None",
        "Image QC": "No fruit images for this experiment",
        "Image Source": "",
        "Source URL": "https://doi.org/10.1093/jxb/erp185",
        "Figure": "Fig 5",
        "Original value": f"{r['val']:.3f}",
        "Original units": "Ethylene production (nl g-1 h-1)",
        "Conversion": "x1 (nl g-1 h-1 = µL kg-1 h-1)",
        "Error type": "SE, n=3" + ("" if sd != "" else " (bar not readable at this point)"),
        "n": "3",
        "Colour metric": "",
        "Colour value": "",
        "Extraction method": ("Manual pixel digitisation (visible-arc chord profile; marker partly hidden)"
                              if d in MANUAL_CENTRE else
                              "Manual pixel digitisation (seeded) + ring-template centroid; caps by whisker tracing"),
        "Extraction tolerance": f"{r['tol']:.2f}",
        "Lab group": "Kubo/Inaba lab, Okayama University (with NARO Tsu)",
        "Applicability": "Core: detached MG (35 DAA) Ailsa Craig, 12 points spanning pre-rise, peak and decline at a stated constant 24 C; mock-enclosed control",
    })

OUT_DIR.mkdir(parents=True, exist_ok=True)
with open(CSV_OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
print("wrote", CSV_OUT, len(rows), "rows")

# ---------------------------------------------------------------- overlay
S = 3
ov = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
ov = cv2.resize(ov, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
for py, v in zip(ycal_px, ycal_val):
    cv2.line(ov, (LEFT_X * S - 12, int(py * S)), (LEFT_X * S, int(py * S)), (255, 0, 255), 1)
for px in xt:
    cv2.line(ov, (int(px * S), XAXIS_Y * S + 3), (int(px * S), XAXIS_Y * S + 14), (255, 0, 255), 1)
for r in results:
    cx, cyy = r['ax'] * S, r['ay'] * S
    cv2.circle(ov, (int(round(cx)), int(round(cyy))), int(R_RING * S), (0, 0, 255), 1)
    cv2.drawMarker(ov, (int(round(cx)), int(round(cyy))), (0, 0, 255), cv2.MARKER_CROSS, 8, 1)
    cv2.drawMarker(ov, (int(round(r['bx'] * S)), int(round(r['by'] * S))), (0, 160, 0), cv2.MARKER_TILTED_CROSS, 8, 1)
    if r['se'] is not None:
        h = r['se'] * PX_PER_Y * S
        x = int(round(cx)) + 10
        cv2.line(ov, (x, int(cyy - h)), (x, int(cyy + h)), (0, 140, 255), 2)
        cv2.line(ov, (x - 5, int(cyy - h)), (x + 5, int(cyy - h)), (0, 140, 255), 2)
        cv2.line(ov, (x - 5, int(cyy + h)), (x + 5, int(cyy + h)), (0, 140, 255), 2)
    cv2.putText(ov, "%g: %.2f" % (r['day'], r['val']), (int(cx) + 14, int(cyy) - 12),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 200), 1, cv2.LINE_AA)
cv2.putText(ov, "red ring/cross = pass A centre, green x = pass B, orange = SE read, magenta = calibration ticks",
            (8, ov.shape[0] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(PNG_OUT), ov)
print("wrote", PNG_OUT)
