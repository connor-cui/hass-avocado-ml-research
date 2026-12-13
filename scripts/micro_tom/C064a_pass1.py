"""C064a pass 1: Tobaruela et al. 2021 Fig 1C, Micro-Tom CTRL (buffer-injected) ethylene, block 1.

AI-written (Claude), 2026-12-13. Colour/shape-mask method (see C064_pass1_common.py).
Run: C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I scripts/micro_tom/C064a_pass1.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import C064_pass1_common as C  # noqa: E402

cv2, np = C.cv2, C.np

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
MT = os.path.join(ROOT, "data", "experimental", "micro_tom")
SRC = os.path.join(MT, "source_figures", "C064a", "fpls-12-765897-g001.jpg")
OUT_CSV = os.path.join(MT, "digitised", "C064a_pass1.csv")
OUT_PNG = os.path.join(MT, "digitised", "C064a_pass1_overlay.png")

im = cv2.imread(SRC)
assert im is not None, SRC
gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)

# ---------------- panel C frame (found from long dark rows/columns) ----------------
LEFT, RIGHT, TOP, BOTTOM = 336.0, 1867.0, 2555.5, 3342.5   # frame-line centres (px)

# ---------------- axis calibration from tick marks ----------------
xt = [c for c in C.tick_centres(gray, "x", (3349, 3358), 320, 1900)]
x_labels = [0, 2, 4, 6, 8, 10, 12, 14]
assert len(xt) == 8, xt
ysel = C.tick_centres(gray, "y", (341, 346), 2540, 3360)
pred = np.linspace(TOP, BOTTOM, 6)
yt = [min(ysel, key=lambda v: abs(v - p)) for p in pred]
assert all(abs(a - b) < 4 for a, b in zip(yt, pred)), (yt, pred)
y_labels = [100, 80, 60, 40, 20, 0]
xs_, xi_, xres = C.fit_axis(xt, x_labels)
ys_, yi_, yres = C.fit_axis(yt, y_labels)
lin_y, log_y = C.log_check(yt, y_labels)


def px2day(x):
    return xs_ * x + xi_


def day2px(d):
    return (d - xi_) / xs_


def py2val(y):
    return ys_ * y + yi_


UNIT_PX = 1.0 / abs(ys_)            # px per data unit (y)

# ---------------- masks ----------------
S, V = hsv[..., 1], hsv[..., 2]
black = (gray < 100) & ((S < 90) | (V < 60))   # saturation is meaningless for very dark pixels
white = (V > 200) & (S < 40)
colour = (S > 70) & (V > 60)
unknown = cv2.dilate(colour.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
inside = np.zeros_like(black)
inside[int(TOP) + 7:int(BOTTOM) - 6, int(LEFT) + 7:int(RIGHT) - 6] = True
black &= inside

THICK = 8   # nominal stroke width of the CTRL line (px); measured below
days = list(range(0, 15))
segs = []
for d in days[:-1]:
    xa, xb = day2px(d), day2px(d + 1)
    segs.append(C.segment_fit(black, unknown, xa, xb, int(TOP) + 10, int(BOTTOM) - 8,
                              tol=2, thick=THICK))

# measured stroke thickness: vertical run length at the middle of near-flat segments
th = []
for d, s in zip(days[:-1], segs):
    xm = int(round((day2px(d) + day2px(d + 1)) / 2))
    ym = (s["yA"] + s["yB"]) / 2
    slope = (s["yB"] - s["yA"]) / (day2px(d + 1) - day2px(d))
    rr = C.runs(np.where(black[int(ym) - 15:int(ym) + 16, xm])[0])
    if rr and abs(slope) < 0.15:
        a, b = max(rr, key=lambda r: r[1] - r[0])
        th.append((b - a + 1) / np.sqrt(1 + slope ** 2))
thick_meas = float(np.median(th)) if th else float(THICK)

# preliminary vertices -> mask of the CTRL curve's own strokes (error-bar obstacle test)
vlist = []
for k, d in enumerate(days):
    e = ([segs[k - 1]["yB"]] if k > 0 else []) + ([segs[k]["yA"]] if k < len(segs) else [])
    vlist.append((day2px(d), float(np.mean(e))))
own = C.own_mask(black.shape, vlist, thick_meas, 0)

rows = []
ov_pts = []
for k, d in enumerate(days):
    x = day2px(d)
    est = []
    if k > 0:
        est.append(segs[k - 1]["yB"])
    if k < len(segs):
        est.append(segs[k]["yA"])
    vy = float(np.mean(est))
    disagree = float(abs(est[0] - est[1])) if len(est) == 2 else float("nan")
    slopes = []
    if k > 0:
        slopes.append((segs[k - 1]["yB"] - segs[k - 1]["yA"]) / (day2px(d) - day2px(d - 1)))
    if k < len(segs):
        slopes.append((segs[k]["yB"] - segs[k]["yA"]) / (day2px(d + 1) - day2px(d)))
    half_ext = 0.5 * thick_meas * np.sqrt(1 + max(s_ ** 2 for s_ in slopes))
    val = float(py2val(vy))
    notes = []
    covs = []
    if k > 0:
        covs.append(segs[k - 1]["coverage"])
    if k < len(segs):
        covs.append(segs[k]["coverage"])
    notes.append("CTRL = black solid line; vertex from adjacent segment fits (mask coverage %s)"
                 % "/".join("%.2f" % c for c in covs))
    err_val = ""
    if d in (0, 14):
        notes.append("vertex on the plot frame; error bar not readable (frame line)")
        if d == 0:
            notes.append("all four groups start at the same day-0 point (overlapping lines)")
        if d == 14:
            notes.append("last ~0.2 d of the black line is hidden under the yellow and green lines, which end at ~28 on the frame; value is the straight-line extrapolation of the visible 13-14 segment to the day-14 column")
        bar = None
    else:
        xi = int(round(x))
        # vertex shape (image rows grow downward): at a peak the two line strokes run
        # below the vertex and lengthen the lower run, at a valley the upper run
        yl, yr = segs[k - 1]["yA"], segs[k]["yB"]
        shape = "peak" if (yl > vy and yr > vy) else ("valley" if (yl < vy and yr < vy) else "slope")
        err, bnote, top, bot = C.read_bar(black, white, xi, vy, half_ext, shape, UNIT_PX, own)
        bar = (top, bot) if err is not None else None   # overlay: accepted bars only
        notes.append("SD " + bnote)
        if err is not None:
            err_val = "%.2f" % err
    # tolerance: half stroke width + half the segment disagreement + worst tick residual;
    # end vertices (one segment only, on the frame, lines converging) get a second half stroke
    tol = (0.5 * thick_meas / UNIT_PX + (0 if np.isnan(disagree) else disagree / 2 / UNIT_PX)
           + np.abs(yres).max() + (0.5 * thick_meas / UNIT_PX if d in (0, 14) else 0))
    if not np.isnan(disagree) and disagree > 3:
        notes.append("segment fits disagree by %.2f units at vertex" % (disagree / UNIT_PX))
    rows.append(dict(
        series_id="C064a", doi="10.3389/fpls.2021.765897", figure="Fig 1C",
        curve_label="CTRL (buffer-injected control), Micro-Tom, experimental block 1",
        time_value=d, time_unit="d", time_origin="harvest at mature green (DAH; buffer injection on harvest day)",
        time_days=d, value_original="%.2f" % val, unit_original="nL C2H4 kg-1 h-1 (as printed on axis)",
        ethylene_uL_kg_h="%.5f" % (val / 1000.0),
        conversion="literal: printed unit nL kg-1 h-1 x 0.001 = uL kg-1 h-1. UNIT DOUBT: the result "
                   "(peak < 0.08 uL kg-1 h-1) is ~100-1000x below usual tomato climacteric rates, so the "
                   "axis may mean nL g-1 h-1 (= uL kg-1 h-1, factor 1); unresolved, see reviews/C064a.md",
        err_type="SD (caption: three replicates, n = 3)", err_value_original=err_val, n_fruit="3 (caption n = 3 replicates; Methods: 5 fruits per group measured individually)",
        storage_temp_C=22, temp_stated="yes (chamber 22 C; ethylene sampled after 1 h in airtight jar at 25 C)",
        x_px="%.1f" % x, y_px="%.1f" % vy, tolerance_original="%.2f" % tol, notes="; ".join(notes)))
    ov_pts.append((x, vy, bar))

C.write_csv(OUT_CSV, rows)

# ---------------- overlay ----------------
x0, x1, y0, y1 = 200, 1950, 2480, 3450
ov = im.copy()
for d, s in zip(days[:-1], segs):
    p1 = (int(round(day2px(d) * 4)), int(round(s["yA"] * 4)))
    p2 = (int(round(day2px(d + 1) * 4)), int(round(s["yB"] * 4)))
    cv2.line(ov, p1, p2, (255, 255, 0), 1, cv2.LINE_AA, shift=2)
for x, y, bar in ov_pts:
    cv2.circle(ov, (int(round(x)), int(round(y))), 9, (255, 0, 255), 2)
    cv2.drawMarker(ov, (int(round(x)), int(round(y))), (255, 0, 255), cv2.MARKER_CROSS, 6, 1)
    if bar:
        for yy in bar:
            cv2.line(ov, (int(round(x)) - 14, yy), (int(round(x)) + 14, yy), (0, 0, 255), 2)
for xx in xt:
    cv2.line(ov, (int(round(xx)), int(BOTTOM) + 20), (int(round(xx)), int(BOTTOM) + 35), (0, 160, 0), 3)
for yy in yt:
    cv2.line(ov, (int(LEFT) - 40, int(round(yy))), (int(LEFT) - 25, int(round(yy))), (0, 160, 0), 3)
cv2.putText(ov, "C064a pass 1: magenta = CTRL vertices, cyan = segment fits, red = SD bar ends, "
            "green = calibration ticks", (x0 + 10, y0 + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 200), 2)
cv2.imwrite(OUT_PNG, ov[y0:y1, x0:x1])

print("x calib: day = %.6f*px + %.4f; tick residuals (d):" % (xs_, xi_), np.round(xres, 4).tolist())
print("y calib: val = %.6f*px + %.4f; tick residuals:" % (ys_, yi_), np.round(yres, 4).tolist())
print("y linear max resid %.4f vs log-fit max resid %.4f" % (lin_y, log_y))
print("x ticks px", xt, "\ny ticks px", yt)
print("stroke thickness (px) measured %.2f" % thick_meas)
for d, s in zip(days[:-1], segs):
    print("seg %2d-%2d cov %.2f second %.2f ncent %d rms %.2f" % (d, d + 1, s["coverage"], s["second_best"],
                                                                  s["n_centroids"], s["rms_px"]))
for r in rows:
    print(r["time_days"], r["value_original"], r["err_value_original"], r["tolerance_original"], "|", r["notes"])
