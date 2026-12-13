"""C064b pass 1: Tobaruela et al. 2021 Fig 6B, Micro-Tom CTRL (buffer-injected) ethylene, block 2.

AI-written (Claude), 2026-12-13. Colour/shape-mask method (see C064_pass1_common.py).
All four groups are black here; CTRL is the SOLID line (ETHY dotted, IAA and ETHY+IAA
dashed). The segment search keeps only straight paths with near-complete mask coverage,
which a dotted or dashed line cannot reach. Large coloured stage markers (green = mature
green, yellow = breaker, red = red) are found with a saturation mask; where one sits on a
CTRL vertex the CTRL marker is hidden; the value is still the CTRL line vertex (the
stage markers sit up to ~0.7 units off the line vertices, so they are recorded only as a check).
Run: C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I scripts/micro_tom/C064b_pass1.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import C064_pass1_common as C  # noqa: E402

cv2, np = C.cv2, C.np

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
MT = os.path.join(ROOT, "data", "experimental", "micro_tom")
SRC = os.path.join(MT, "source_figures", "C064b", "fpls-12-765897-g006.jpg")
OUT_CSV = os.path.join(MT, "digitised", "C064b_pass1.csv")
OUT_PNG = os.path.join(MT, "digitised", "C064b_pass1_overlay.png")

im = cv2.imread(SRC)
assert im is not None, SRC
gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)

# ---------------- panel B frame (long dark rows/columns) ----------------
LEFT, RIGHT, TOP, BOTTOM = 420.0, 3702.0, 1339.0, 2296.5

# ---------------- axis calibration ----------------
xt_all = C.tick_centres(gray, "x", (2302, 2308), 380, 3785)
assert len(xt_all) == 22, xt_all          # one tick per day, 0..21 (labels on even days)
xt = xt_all[0:21:2]                        # labelled ticks 0, 2, ..., 20
x_labels = list(range(0, 21, 2))
ysel = C.tick_centres(gray, "y", (427, 433), 1320, 2320)
pred = np.linspace(TOP, BOTTOM, 10)
yt = [min(ysel, key=lambda v: abs(v - p)) for p in pred]
assert all(abs(a - b) < 4 for a, b in zip(yt, pred)), (yt, pred)
y_labels = list(range(90, -1, -10))
xs_, xi_, xres = C.fit_axis(xt, x_labels)
ys_, yi_, yres = C.fit_axis(yt, y_labels)
lin_y, log_y = C.log_check(yt, y_labels)
odd_resid = [xs_ * xt_all[i] + xi_ - i for i in range(1, 22, 2)]   # unlabelled ticks check


def day2px(d):
    return (d - xi_) / xs_


def py2val(y):
    return ys_ * y + yi_


UNIT_PX = 1.0 / abs(ys_)

# ---------------- masks ----------------
S, V = hsv[..., 1], hsv[..., 2]
colour = ((S > 100) & (V > 80)).astype(np.uint8)
n, lab, stats, cents = cv2.connectedComponentsWithStats(colour, 8)
stage = []
for i in range(1, n):
    x, y, w, h, a = stats[i]
    cx, cy = cents[i]
    if a < 800 or not (LEFT - 40 < cx < RIGHT + 40 and TOP < cy < BOTTOM + 10):
        continue
    hue = float(np.median(hsv[..., 0][lab == i]))
    name = "green (mature green)" if 30 < hue < 90 else ("yellow (breaker)" if 15 < hue <= 30 else "red (red stage)")
    stage.append(dict(cx=float(cx), cy=float(cy), r=float(np.sqrt(a / np.pi)), name=name, hue=hue))
stage_mask = np.zeros(gray.shape, np.uint8)
for s in stage:
    cv2.circle(stage_mask, (int(round(s["cx"])), int(round(s["cy"]))), int(round(s["r"] + 12)), 1, -1)
unknown = stage_mask > 0
black = (gray < 130) & ((S < 60) | (V < 70))   # saturation is meaningless for very dark pixels
white = (V > 200) & (S < 40)
inside = np.zeros_like(black)
inside[int(TOP) + 6:int(BOTTOM) - 6, int(LEFT) + 6:int(RIGHT) - 6] = True
black &= inside

THICK = 6
MARKER_R = 9.0          # radius of the small black CTRL dots (px), measured on the day-12 peak
segs = []
for d in range(0, 21):
    segs.append(C.segment_fit(black, unknown, day2px(d), day2px(d + 1), int(TOP) + 10,
                              int(BOTTOM) - 8, tol=2, thick=THICK, t0=0.18, t1=0.82))

# CTRL extent: contiguous solid-line segments from day 0
last = 0
while last < len(segs) and segs[last]["coverage"] >= 0.9:
    last += 1
days = list(range(0, last + 1))

th = []
for d in days[:-1]:
    s = segs[d]
    xm = int(round((day2px(d) + day2px(d + 1)) / 2))
    ym = (s["yA"] + s["yB"]) / 2
    slope = (s["yB"] - s["yA"]) / (day2px(d + 1) - day2px(d))
    rr = C.runs(np.where(black[int(ym) - 15:int(ym) + 16, xm])[0])
    if rr and abs(slope) < 0.15:
        a, b = min(rr, key=lambda r: abs((r[0] + r[1]) / 2 - 15))
        th.append((b - a + 1) / np.sqrt(1 + slope ** 2))
thick_meas = float(np.median(th)) if th else float(THICK)

# preliminary vertices -> mask of the CTRL curve's own strokes (error-bar obstacle test)
vlist = []
for k, d in enumerate(days):
    e = ([segs[k - 1]["yB"]] if k > 0 else []) + ([segs[k]["yA"]] if k < len(days) - 1 else [])
    vlist.append((day2px(d), float(np.mean(e))))
own = C.own_mask(black.shape, vlist, thick_meas, MARKER_R)

rows, ov_pts = [], []
for k, d in enumerate(days):
    x = day2px(d)
    est, slopes, covs = [], [], []
    if k > 0:
        s = segs[k - 1]
        est.append(s["yB"])
        slopes.append((s["yB"] - s["yA"]) / (day2px(d) - day2px(d - 1)))
        covs.append(s["coverage"])
    if k < len(days) - 1:
        s = segs[k]
        est.append(s["yA"])
        slopes.append((s["yB"] - s["yA"]) / (day2px(d + 1) - day2px(d)))
        covs.append(s["coverage"])
    vy_seg = float(np.mean(est))
    disagree = float(abs(est[0] - est[1])) if len(est) == 2 else float("nan")
    notes = ["CTRL = solid black line with small round markers; vertex from adjacent segment fits "
             "(solid-path mask coverage %s)" % "/".join("%.2f" % c for c in covs)]
    hidden = None
    for s in stage:
        if abs(s["cx"] - x) < 0.15 / abs(xs_) and abs(s["cy"] - vy_seg) < 0.6 * s["r"]:
            hidden = s
    vy = vy_seg
    if hidden:
        notes.append("CTRL marker hidden under %s stage marker; value = CTRL line vertex "
                     "(%s); stage-marker centre reads %.2f" % (
                         hidden["name"], "intersection of both adjacent segments" if len(est) == 2
                         else "extrapolation of the single adjacent segment", py2val(hidden["cy"])))
        if d == 0:
            notes.append("day-0 point shared by all four groups")
    else:
        vy = vy_seg
    half_ext = max(0.5 * thick_meas * np.sqrt(1 + max(s_ ** 2 for s_ in slopes)), MARKER_R)
    val = float(py2val(vy))
    err_val = ""
    bar = None
    if hidden:
        notes.append("error bar (if any) hidden by the stage marker")
    else:
        xi = int(round(x))
        yl = segs[k - 1]["yA"] if k > 0 else None
        yr = segs[k]["yB"] if k < len(days) - 1 else None
        shape = "slope"
        if yl is not None and yr is not None:
            if yl > vy and yr > vy:
                shape = "peak"
            elif yl < vy and yr < vy:
                shape = "valley"
        err, bnote, top, bot = C.read_bar(black, white, xi, vy, half_ext, shape, UNIT_PX, own)
        bar = (top, bot) if err is not None else None   # overlay: accepted bars only
        notes.append(bnote)
        if err is not None:
            err_val = "%.2f" % err
        notes.append("all groups' bars share this day column (black); only cap-terminated whiskers kept")
    if not np.isnan(disagree) and disagree > 3:
        notes.append("segment fits disagree by %.2f units at vertex" % (disagree / UNIT_PX))
    tol = (0.5 * thick_meas / UNIT_PX + (0 if np.isnan(disagree) else disagree / 2 / UNIT_PX)
           + np.abs(yres).max() + (abs(hidden["cy"] - vy_seg) / 2 / UNIT_PX if hidden else 0) + (0.5 * thick_meas / UNIT_PX if len(est) == 1 else 0))
    rows.append(dict(
        series_id="C064b", doi="10.3389/fpls.2021.765897", figure="Fig 6B",
        curve_label="CTRL (buffer-injected control), Micro-Tom, experimental block 2 (solid line)",
        time_value=d, time_unit="d", time_origin="harvest at mature green (DAH; buffer injection on harvest day)",
        time_days=d, value_original="%.2f" % val, unit_original="nL C2H4 kg-1 h-1 (as printed on axis)",
        ethylene_uL_kg_h="%.5f" % (val / 1000.0),
        conversion="literal: printed unit nL kg-1 h-1 x 0.001 = uL kg-1 h-1. UNIT DOUBT: the result "
                   "(peak < 0.08 uL kg-1 h-1) is ~100-1000x below usual tomato climacteric rates, so the "
                   "axis may mean nL g-1 h-1 (= uL kg-1 h-1, factor 1); unresolved, see reviews/C064b.md",
        err_type="SD (caption: three replicates, n = 3)", err_value_original=err_val, n_fruit="3 (caption n = 3 replicates; Methods: 5 fruits per group measured individually)",
        storage_temp_C=22, temp_stated="yes (chamber 22 C; ethylene sampled after 1 h in airtight jar at 25 C)",
        x_px="%.1f" % x, y_px="%.1f" % vy, tolerance_original="%.2f" % tol, notes="; ".join(notes)))
    ov_pts.append((x, vy, bar, hidden is not None))

C.write_csv(OUT_CSV, rows)

# ---------------- overlay ----------------
x0, x1, y0, y1 = 250, 3785, 1280, 2420
ov = im.copy()
for d in days[:-1]:
    s = segs[d]
    p1 = (int(round(day2px(d) * 4)), int(round(s["yA"] * 4)))
    p2 = (int(round(day2px(d + 1) * 4)), int(round(s["yB"] * 4)))
    cv2.line(ov, p1, p2, (255, 255, 0), 2, cv2.LINE_AA, shift=2)
for x, y, bar, hid in ov_pts:
    col = (0, 140, 255) if hid else (255, 0, 255)
    cv2.circle(ov, (int(round(x)), int(round(y))), 14, col, 3)
    if bar:
        for yy in bar:
            cv2.line(ov, (int(round(x)) - 16, yy), (int(round(x)) + 16, yy), (0, 0, 255), 3)
for xx in xt:
    cv2.line(ov, (int(round(xx)), int(BOTTOM) + 25), (int(round(xx)), int(BOTTOM) + 45), (0, 160, 0), 4)
for yy in yt:
    cv2.line(ov, (int(LEFT) - 60, int(round(yy))), (int(LEFT) - 40, int(round(yy))), (0, 160, 0), 4)
cv2.putText(ov, "C064b pass 1: magenta = CTRL vertex (solid line), orange = CTRL vertex under stage marker, "
            "cyan = solid-segment fits, red = bar ends, green = calibration ticks",
            (x0 + 10, y0 + 40), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0, 0, 200), 2)
cv2.imwrite(OUT_PNG, ov[y0:y1, x0:x1])

print("x calib: day = %.6f*px + %.4f; labelled-tick residuals (d):" % (xs_, xi_), np.round(xres, 4).tolist())
print("unlabelled odd-day tick residuals (d):", np.round(odd_resid, 4).tolist())
print("y calib: val = %.6f*px + %.4f; tick residuals:" % (ys_, yi_), np.round(yres, 4).tolist())
print("y linear max resid %.4f vs log-fit max resid %.4f" % (lin_y, log_y))
print("x ticks px", xt, "\ny ticks px", yt)
print("stage markers:", [(round(s["cx"]), round(s["cy"]), round(s["r"], 1), s["name"],
                          round(float(s["cx"] * xs_ + xi_), 2), round(float(py2val(s["cy"])), 2)) for s in stage])
print("stroke thickness (px) measured %.2f" % thick_meas)
for d, s in enumerate(segs):
    print("seg %2d-%2d cov %.2f second %.2f ncent %d rms %.2f yA %.2f yB %.2f" % (
        d, d + 1, s["coverage"], s["second_best"], s["n_centroids"], s["rms_px"], py2val(s["yA"]), py2val(s["yB"])))
for r in rows:
    print(r["time_days"], r["value_original"], r["err_value_original"], r["tolerance_original"], "|", r["notes"])
