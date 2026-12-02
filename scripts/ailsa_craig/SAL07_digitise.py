"""SAL07: digitise Saladie et al. (2007) Plant Physiol 144:1012, Fig 2A (AC ethylene) and Fig 2C (AC a*).

Source image (PMC, 430x366 px, the only accessible resolution):
    data/experimental/ailsa_craig/source_figures/SAL07/pp1441012f02.jpg
Outputs:
    data/experimental/ailsa_craig/digitised/SAL07.csv
    data/experimental/ailsa_craig/digitised/SAL07_overlay.png

Method (see reviews/SAL07.md for the reasoning):
  * Axes are calibrated from tick marks located in the image (intensity centroids).
  * Fig 2A AC is a dashed, marker-less smoothed line.  Pass A = the AC dash centre line picked
    manually column by column from printed grey-level listings (values below, 0.5 px rounding),
    linearly interpolated.  Pass B = automatic: dark-pixel clusters (grey < 200) per column, the
    cluster nearest pass A taken (intensity-weighted centroid), columns where the DFD line
    touches the AC line excluded, then a local quadratic fit (+/-4 px) at each sample column.
  * The line is sampled at integer days 0..9 because the Methods say ethylene was measured
    "on a daily basis for 9 ... d" for AC.  Day positions on the drawn line are therefore an
    assumption (the drawn AC line runs to ~9.6 d).
  * Fig 2C black bars (= AC by the Fig 2D legend convention) : bar end and whisker cap rows.

Run (PowerShell, project root):
  $env:PYTHONDONTWRITEBYTECODE="1"; & "C:\\Users\\cslha\\AppData\\Local\\Python\\pythoncore-3.12-64\\python.exe" -I "scripts\\ailsa_craig\\SAL07_digitise.py"
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import csv
import hashlib
import os

import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = r"D:\Connor's_Drive\Codex_Editing"
BASE = os.path.join(ROOT, "data", "experimental", "ailsa_craig")
IMG = os.path.join(BASE, "source_figures", "SAL07", "pp1441012f02.jpg")
OUT_CSV = os.path.join(BASE, "digitised", "SAL07.csv")
OUT_PNG = os.path.join(BASE, "digitised", "SAL07_overlay.png")

bgr = cv2.imread(IMG)
if bgr is None:
    raise SystemExit("image not found: " + IMG)
g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(float)
dark = 255.0 - g


def centroid_rows(x0, x1, r0, r1):
    """Intensity-weighted row centroid of dark pixels in a small window (tick marks)."""
    w = dark[r0:r1 + 1, x0:x1 + 1].sum(axis=1)
    rows = np.arange(r0, r1 + 1)
    w = np.where(w > 0.25 * w.max(), w, 0)
    return float((rows * w).sum() / w.sum())


def centroid_cols(r0, r1, c0, c1):
    w = dark[r0:r1 + 1, c0:c1 + 1].sum(axis=0)
    cols = np.arange(c0, c1 + 1)
    w = np.where(w > 0.25 * w.max(), w, 0)
    return float((cols * w).sum() / w.sum())


# ---------------------------------------------------------------- Fig 2A axis calibration
# x ticks: short vertical ticks on the x axis, rows 148-151.  Day 0 is the y-axis line.
x_tick_days = [0, 5, 10, 15, 20, 25]
x_tick_cols = [centroid_cols(60, 152, 28, 31),           # y axis line itself (day 0)
               centroid_cols(148, 151, 61, 66), centroid_cols(148, 151, 96, 102),
               centroid_cols(148, 151, 129, 135), centroid_cols(148, 151, 164, 170),
               centroid_cols(60, 152, 199, 203)]          # right frame line = 25
ax_x = np.polyfit(x_tick_days, x_tick_cols, 1)            # col = a*day + b
x_resid = np.array(x_tick_cols) - np.polyval(ax_x, x_tick_days)

# y ticks: short horizontal ticks inside the left axis, cols 31-33.
# Labels printed on the axis: "0" (axis bottom, row ~153), 2, 6, 10, 14, 18 (top frame row ~5).
# Minor (unlabelled) ticks lie halfway between labels.
y_tick_rows = {lab: centroid_rows(31, 33, r - 2, r + 2) for lab, r in
               [(2, 123), (6, 93), (10, 63), (14, 33)]}
y_tick_rows[18] = centroid_rows(36, 60, 3, 7)             # top frame line carries the 18 label
minor_rows = {4: centroid_rows(31, 33, 107, 111), 8: centroid_rows(31, 33, 76, 80),
              12: centroid_rows(31, 33, 48, 52), 16: centroid_rows(31, 33, 17, 21),
              "tick_below_2": centroid_rows(31, 33, 137, 141)}
axis_bottom_row = centroid_rows(36, 60, 151, 155)          # x-axis line, labelled "0"
labs = sorted(y_tick_rows)
ax_y = np.polyfit([y_tick_rows[k] for k in labs], labs, 1)  # value = m*row + c (labelled 2..18)
y_resid = {k: float(np.polyval(ax_y, y_tick_rows[k]) - k) for k in labs}
minor_check = {k: float(np.polyval(ax_y, v)) for k, v in minor_rows.items()}
bottom_linear_value = float(np.polyval(ax_y, axis_bottom_row))


def eth_linear(row):
    return float(np.polyval(ax_y, row))


def eth_alt(row):
    """Alternative reading: printed '0' at axis bottom and '2' at its tick, i.e. a different
    scale below 2.  Only differs from eth_linear for values below 2."""
    r2 = y_tick_rows[2]
    if row <= r2:
        return eth_linear(row)
    return 2.0 * (axis_bottom_row - row) / (axis_bottom_row - r2)


def day_to_col(d):
    return float(np.polyval(ax_x, d))


def col_to_day(c):
    return float((c - ax_x[1]) / ax_x[0])


# ---------------------------------------------------------------- Fig 2A AC dashed line
# Pass A: manual picks (image column, row of dash centre), read from zoomed grey-level listings.
# 'overlap' = AC and DFD lines coincide or touch (row cannot be assigned uniquely to AC).
PASS_A = [
    (31, 131.5, "overlap"), (33, 132.5, "overlap"), (35, 132.5, "overlap"), (37, 131.0, "overlap"),
    (39, 125.0, ""), (40, 123.5, ""), (41, 118.0, ""), (42, 116.5, ""), (43, 110.5, ""),
    (44, 104.5, ""), (45, 103.0, ""), (46, 96.5, ""), (47, 90.5, ""), (49, 83.0, ""),
    (50, 79.0, "overlap"), (51, 75.5, "overlap"), (52, 72.0, "overlap"), (53, 69.5, "overlap"),
    (55, 64.0, ""), (56, 62.5, ""), (58, 58.0, ""), (59, 56.7, ""), (60, 56.0, ""),
    (63, 51.5, ""), (64, 50.5, ""), (68, 48.0, ""), (69, 47.0, ""), (70, 47.0, ""),
    (74, 49.7, ""), (75, 51.4, ""), (78, 57.5, ""), (80, 63.9, ""), (82, 70.2, ""),
    (84, 77.2, ""), (86, 84.2, ""), (88, 91.0, ""), (90, 98.0, ""), (91, 103.4, ""),
    (92, 105.4, ""), (93, 111.0, ""), (95, 118.2, ""),
]
pa_x = np.array([p[0] for p in PASS_A], float)
pa_r = np.array([p[1] for p in PASS_A], float)
OVERLAP_COLS = set(range(30, 39)) | set(range(50, 55)) | {76, 77}


def pass_a_row(col):
    return float(np.interp(col, pa_x, pa_r))


def clusters(col, thr=200.0, r0=7, r1=151):
    colv = g[r0:r1 + 1, col]
    idx = np.where(colv < thr)[0] + r0
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > 1:
            out.append(cur); cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    res = []
    for c in out:
        w = 255.0 - g[c, col]
        res.append((float((np.array(c) * w).sum() / w.sum()), c[0], c[-1]))
    return res


pass_b = {}
for col in range(31, 96):
    if col in OVERLAP_COLS:
        continue
    ref = pass_a_row(col)
    allc = clusters(col)
    cands = [c for c in allc if abs(c[0] - ref) <= 3.0 and (c[2] - c[1]) <= 8]
    if not cands:
        continue                      # dash gap
    best = min(cands, key=lambda c: abs(c[0] - ref))
    # reject if another (DFD) cluster lies within 4 px: possible contamination
    others = [c for c in allc if c != best and abs(c[0] - best[0]) < 4.0]
    if others:
        continue
    pass_b[col] = best[0]
pb_x = np.array(sorted(pass_b), float)
pb_r = np.array([pass_b[int(c)] for c in pb_x])


def pass_b_row(col, half=4.0):
    m = np.abs(pb_x - col) <= half
    if m.sum() >= 3:
        p = np.polyfit(pb_x[m] - col, pb_r[m], 2 if m.sum() >= 4 else 1)
        return float(np.polyval(p, 0.0)), int(m.sum())
    return float("nan"), int(m.sum())


DAYS = list(range(0, 10))
eth_rows = []
for d in DAYS:
    col = day_to_col(d)
    col_read = max(col, 31.0)            # col of day 0 is the y-axis line itself; read 1 px inside
    ra = pass_a_row(col_read)
    rb, nb = pass_b_row(col_read)
    va, valt = eth_linear(ra), eth_alt(ra)
    vb = eth_linear(rb) if np.isfinite(rb) else float("nan")
    # local slope (value per px) for x-placement error of +/-1 px
    slope = abs(eth_linear(pass_a_row(col_read + 1)) - eth_linear(pass_a_row(col_read - 1))) / 2
    near_overlap = any(abs(col_read - c) <= 1.5 for c in OVERLAP_COLS)
    tol = (abs(va - vb) if np.isfinite(vb) else 0.0) + 1.5 * abs(ax_y[0]) + slope * 1.0
    if near_overlap:
        tol += 2.0 * abs(ax_y[0])        # AC/DFD lines touch: +2 px
    eth_rows.append(dict(day=d, col=col, row=ra, val=va, val_alt=valt, val_b=vb, nb=nb,
                         slope=slope, overlap=near_overlap, tol=tol))

# Peak of the AC line (pass A): lowest row
i_pk = int(np.argmin(pa_r))
pk_cols = pa_x[pa_r == pa_r.min()]
peak_col = float(pk_cols.mean())
peak_day, peak_val = col_to_day(peak_col), eth_linear(pa_r.min())
end_day = col_to_day(pa_x[-1] + 0.5)

# ---------------------------------------------------------------- Fig 2C (a*) black bars
OFF = 0  # full-image coordinates
c_ticks = {20: centroid_rows(40, 120, 199, 203), 15: centroid_rows(30, 34, 220, 224),
           10: centroid_rows(30, 34, 239, 243), 5: centroid_rows(30, 34, 258, 262),
           0: centroid_rows(36, 60, 278, 282), -5: centroid_rows(30, 34, 296, 301),
           -10: centroid_rows(30, 34, 315, 319), -15: centroid_rows(40, 120, 334, 338)}
ck = sorted(c_ticks)
ax_c = np.polyfit([c_ticks[k] for k in ck], ck, 1)
c_resid = {k: float(np.polyval(ax_c, c_ticks[k]) - k) for k in ck}


def astar(row):
    return float(np.polyval(ax_c, row))


def crossing(prof_rows, prof, level=128.0):
    """first row (sub-pixel) where profile crosses level, scanning in the given order."""
    for i in range(1, len(prof)):
        a, b = prof[i - 1], prof[i]
        if (a - level) * (b - level) <= 0 and a != b:
            return prof_rows[i - 1] + (level - a) / (b - a) * (prof_rows[i] - prof_rows[i - 1])
    return float("nan")


# (stage, bar column range, scan direction for bar end, cap search rows, cap column range)
BARS = [("MG", (66, 74), "down", (324, 328), (66, 74)),   # rows <=322 are the bar itself
        ("Br", (102, 109), "down", (317, 323), (102, 109)),
        ("Pi", (142, 147), "up", (247, 253), (141, 150)),
        ("RR", (179, 186), "up", (213, 219), (178, 188))]
bar_rows = []
for stage, (c0, c1), direction, (q0, q1), (k0, k1) in BARS:
    prof = g[:, c0:c1 + 1].mean(axis=1)
    if direction == "down":
        rows = np.arange(290, 335)
    else:
        rows = np.arange(275, 205, -1)
    end = crossing(rows, prof[rows])
    cap = centroid_rows(k0, k1, q0, q1)
    v_end, v_cap = astar(end), astar(cap)
    bar_rows.append(dict(stage=stage, end_row=end, cap_row=cap, val=v_end, se=abs(v_cap - v_end),
                         tol=0.75 * abs(ax_c[0])))

# ---------------------------------------------------------------- CSV
HEADER = ["Fruit", "Time (days)", "Ethylene (µL/kg/h)", "Temp (°C)", "Std Dev", "Reference",
          "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
          "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
          "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
          "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
URL = "https://doi.org/10.1104/pp.107.097477"
LAB = "Rose lab (Plant Biology), Cornell; ethylene/CO2 assays with Watkins lab (Horticulture)"
COMMON_NOTE = ("Greenhouse-grown AC (Cornell, 16 h light; temps/season not stated; seed source not "
               "stated). Fruit detached at MG (external colour, Lashbrook 1994; DAA not stated), "
               "held at 20 C; each fruit sealed 2 h in a 475 mL jar daily, same fruit re-measured "
               "(repeated measures), headspace ethylene by GC-FID. n = 'six AC and DFD fruits' "
               "(6 per cultivar presumed). No treatments/1-MCP/wounding.")


def mid(dataset_id, t, series):
    return "ECLN-" + hashlib.sha1(f"{dataset_id}|{t}|{series}".encode("utf-8")).hexdigest()[:12]


rows_out = []
ds = "SAL07-F2A-WT"
for r in eth_rows:
    t = str(r["day"])
    note = COMMON_NOTE + (" Fig 2A is a smoothed dashed line without markers or error bars; value "
                          "read off the line at integer day %d (Methods: daily for 9 d; drawn line "
                          "spans 0-%.1f d, so day placement is assumed)." % (r["day"], end_day))
    if r["val"] < 2.0:
        note += (" Below 2: y-axis label ambiguity (bottom label '0' sits where a linear 2-18 "
                 "scale gives %.1f); value %.2f on the linear scale, %.2f if the printed '0' is "
                 "taken literally." % (bottom_linear_value, r["val"], r["val_alt"]))
    if r["overlap"]:
        note += " AC and DFD lines touch here; AC row partly ambiguous."
    rows_out.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": t,
        "Ethylene (µL/kg/h)": f"{r['val']:.2f}", "Temp (°C)": "20", "Std Dev": "",
        "Reference": "Saladié et al. (2007) — Fig 2A AC (WT)", "Image Available?": "No",
        "Time Origin": "Days after harvest (detachment) at mature green (MG); DAA not stated",
        "Experiment": "Saladié 2007 | Ailsa Craig WT | detached MG, air, untreated | 20 °C | Fig 2A",
        "Notes": note, "Hue Angle": "", "Dataset ID": ds, "Measurement ID": mid(ds, t, "WT"),
        "Image Match": "None", "Image QC": "No fruit photos for this series",
        "Image Source": "", "Source URL": URL, "Figure": "Fig 2A",
        "Original value": f"{r['val']:.2f}", "Original units": "Ethylene (nL/g/h)",
        "Conversion": "x1 (nL g-1 h-1 = µL kg-1 h-1)",
        "Error type": "none shown (line only; Methods: means and SE generally, n=6)", "n": "6",
        "Colour metric": "", "Colour value": "",
        "Extraction method": "Manual pixel digitisation (dashed-line centre, manual picks; "
                             "checked by automatic cluster pass)",
        "Extraction tolerance": f"{r['tol']:.2f}", "Lab group": LAB,
        "Applicability": "Support — usable for peak height/timing tests; marker-less smoothed "
                         "line, no error bars, day placement and <2 baseline uncertain",
    })

ds_c = "SAL07-F2C-WT"
for b in bar_rows:
    t = b["stage"]
    rows_out.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": "",
        "Ethylene (µL/kg/h)": "", "Temp (°C)": "", "Std Dev": "",
        "Reference": "Saladié et al. (2007) — Fig 2C AC (WT) a*", "Image Available?": "No",
        "Time Origin": f"Ripening stage {t} (external colour stage, not a day)",
        "Experiment": f"Saladié 2007 | Ailsa Craig WT | stage {t}, n=20 fruit | storage temp not stated | Fig 2C",
        "Notes": ("Colour by stage, not by day: a* (Minolta CR300) of AC fruit at stage %s, mean "
                  "± SE n=20 (SE read from whisker = %.2f a* units). Different fruit from the 6 "
                  "used for ethylene; on-plant vs detached ripening not stated. AC = black bars "
                  "(inferred from the Fig 2D legend; Fig 2C has no legend). Not HSV hue." % (t, b["se"])),
        "Hue Angle": "", "Dataset ID": ds_c, "Measurement ID": mid(ds_c, t, "WT"),
        "Image Match": "None", "Image QC": "No fruit photos for this series", "Image Source": "",
        "Source URL": URL, "Figure": "Fig 2C",
        "Original value": f"{b['val']:.2f}", "Original units": "Color (a index)",
        "Conversion": "none (not ethylene)", "Error type": f"SE, n=20 (SE = {b['se']:.2f} a*)",
        "n": "20", "Colour metric": "CIELAB a*", "Colour value": f"{b['val']:.2f}",
        "Extraction method": "Manual pixel digitisation (bar end and whisker cap, intensity profiles)",
        "Extraction tolerance": f"± {b['tol']:.2f} a* units (ethylene n/a)", "Lab group": LAB,
        "Applicability": "Reject (colour module) — stage-based a* on different fruit, no day axis, not hue",
    })

with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=HEADER)
    w.writeheader()
    w.writerows(rows_out)

# ---------------------------------------------------------------- overlay
S = 4
rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
fig, axs = plt.subplots(1, 2, figsize=(15, 7.2), dpi=110)
for axp, (r0, r1, c0, c1) in zip(axs, [(0, 190, 0, 215), (190, 366, 0, 215)]):
    axp.imshow(rgb[r0:r1, c0:c1], extent=(c0 - .5, c1 - .5, r1 - .5, r0 - .5), interpolation="nearest")
    axp.set_xticks([]); axp.set_yticks([])
a = axs[0]
a.plot(pa_x, pa_r, "-", color="tab:blue", lw=0.8, alpha=0.8, label="pass A trace (manual picks)")
a.plot(pb_x, pb_r, "x", color="tab:green", ms=4, mew=1, label="pass B centroids (auto)")
for r in eth_rows:
    a.plot(max(r["col"], 31.0), r["row"], "o", mfc="none", mec="red", ms=8, mew=1.6)
    a.annotate(f"d{r['day']}: {r['val']:.1f}", (max(r["col"], 31.0), r["row"]),
               xytext=(3, -9 if r["day"] % 2 else 9), textcoords="offset points",
               color="red", fontsize=7, fontweight="bold")
a.plot([], [], "o", mfc="none", mec="red", label="sampled days 0-9 (nL/g/h, linear y)")
for k, v in y_tick_rows.items():
    a.axhline(v, color="orange", lw=0.4, ls=":")
a.axhline(axis_bottom_row, color="purple", lw=0.6, ls="--")
a.text(92, axis_bottom_row - 3, f"printed '0' = {bottom_linear_value:.2f} on linear 2-18 scale",
       color="purple", fontsize=7, ha="center")
a.plot(peak_col, pa_r.min(), "*", color="magenta", ms=10,
       label=f"peak {peak_val:.1f} at day {peak_day:.1f}")
a.legend(loc="lower right", fontsize=7, framealpha=0.95, bbox_to_anchor=(0.86, 0.205))
a.set_title("Fig 2A AC (dashed) ethylene: extracted points", fontsize=10)
c = axs[1]
for b, (stage, (c0, c1), *_rest) in zip(bar_rows, BARS):
    xm = (c0 + c1) / 2
    c.plot([c0 - 2, c1 + 2], [b["end_row"]] * 2, "-", color="red", lw=1.5)
    c.plot([c0 - 2, c1 + 2], [b["cap_row"]] * 2, "-", color="tab:green", lw=1.2)
    c.annotate(f"{stage}: {b['val']:.1f} ± {b['se']:.1f}", (c1 + 2, b["end_row"]),
               xytext=(-4, -14 if b["val"] > 0 else 6), textcoords="offset points",
               color="red", fontsize=8, ha="right", fontweight="bold",
               bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
c.plot([], [], "-", color="red", label="AC (black bar) mean")
c.plot([], [], "-", color="tab:green", label="SE whisker cap")
c.legend(loc="lower right", fontsize=8)
c.set_title("Fig 2C AC (black bars) a*: extracted bar ends and SE caps", fontsize=10)
fig.tight_layout()
fig.savefig(OUT_PNG)

# ---------------------------------------------------------------- report
print("x ticks (day->col):", dict(zip(x_tick_days, [round(v, 2) for v in x_tick_cols])),
      "fit col = %.4f*day + %.3f" % tuple(ax_x), "resid px", np.round(x_resid, 2))
print("y ticks A (label->row):", {k: round(v, 2) for k, v in y_tick_rows.items()},
      "fit value = %.5f*row + %.4f" % tuple(ax_y), "resid", {k: round(v, 3) for k, v in y_resid.items()})
print("minor tick check (linear value):", {k: round(v, 2) for k, v in minor_check.items()})
print("axis bottom row %.2f -> linear value %.2f (printed '0')" % (axis_bottom_row, bottom_linear_value))
print("px per day %.3f ; px per nL/g/h %.3f" % (ax_x[0], 1 / abs(ax_y[0])))
for r in eth_rows:
    print("day %d col %.1f row %.1f  A=%.2f  B=%s (n=%d)  alt=%.2f  slope/px=%.2f  tol=%.2f%s" % (
        r["day"], r["col"], r["row"], r["val"],
        "nan" if not np.isfinite(r["val_b"]) else "%.2f" % r["val_b"], r["nb"], r["val_alt"],
        r["slope"], r["tol"], "  overlap" if r["overlap"] else ""))
print("peak %.2f nL/g/h at day %.2f; AC line ends at day %.2f" % (peak_val, peak_day, end_day))
print("C ticks:", {k: round(v, 2) for k, v in c_ticks.items()}, "fit a* = %.5f*row + %.4f" % tuple(ax_c),
      "resid", {k: round(v, 3) for k, v in c_resid.items()})
for b in bar_rows:
    print("C %s end_row %.2f cap_row %.2f a*=%.2f SE=%.2f tol=%.2f" % (
        b["stage"], b["end_row"], b["cap_row"], b["val"], b["se"], b["tol"]))
print("wrote", OUT_CSV, "and", OUT_PNG)
