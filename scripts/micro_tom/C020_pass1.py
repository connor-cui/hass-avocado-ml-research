"""C020 pass 1: digitise the Control (buffer-injected) curve of Su et al. 2015,
BMC Plant Biology 15:114, Fig 8 (doi 10.1186/s12870-015-0495-4).

Method (pass 1, colour/shape masks):
  * source image = the 897x786 greyscale raster embedded in the article PDF
    (larger than the 358x314 web images); re-extracted here from the PDF and
    checked byte-for-byte against the saved PNG pixels;
  * axes calibrated from the outward tick marks found automatically on a dark
    mask (8 y ticks, 5 x ticks), linear least-squares fit, residuals reported;
  * Control markers = filled black circles: dark mask -> morphological opening
    with an elliptical kernel larger than line/error-bar width, connected
    components inside the plot frame; centre = distance-transform maximum
    (robust to the star marker that overlaps the 96 h circle);
  * the 6 h Control marker is hidden under the overlapping hollow markers of
    the other treatments; its position is estimated (flagged) from the Control
    connecting line traced back to x(6 h);
  * LSD bars (one shared bar per time point) measured as long vertical dark runs.

Run:  C:/Users/cslha/AppData/Local/Python/pythoncore-3.12-64/python.exe -I scripts/micro_tom/C020_pass1.py
(from the repository root)
"""
import sys

sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import re
import zlib
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "data" / "experimental" / "micro_tom"
SRC = BASE / "source_figures" / "C020"
PDF = SRC / "Su2015_BMCPlantBiol_15_114.pdf"
PNG = SRC / "Fig8_from_pdf_897x786.png"
OUT = BASE / "digitised"
OUT.mkdir(parents=True, exist_ok=True)

DOI = "10.1186/s12870-015-0495-4"
UMOL_TO_UL = 24.47  # uL per umol at 25 C, 1 atm (protocol section 7)
FACTOR = UMOL_TO_UL * 1000.0  # umol g-1 h-1 -> uL kg-1 h-1


# ---------------------------------------------------------------- source image
def extract_from_pdf():
    """Return the 897x786 DeviceGray image object from the article PDF."""
    d = PDF.read_bytes()
    for m in re.finditer(rb"(\d+) 0 obj\s*<<(.*?)>>\s*stream\r?\n", d, re.S):
        hdr = m.group(2)
        if b"/Width 897" in hdr and b"/Height 786" in hdr and b"DeviceGray" in hdr:
            n = int(re.search(rb"/Length (\d+)", hdr).group(1))
            dec = zlib.decompress(d[m.end(): m.end() + n])
            return np.frombuffer(dec, np.uint8).reshape(786, 897), int(m.group(1))
    raise RuntimeError("figure image object not found in PDF")


im = cv2.imread(str(PNG), cv2.IMREAD_GRAYSCALE)
pdf_im, pdf_obj = extract_from_pdf()
assert np.array_equal(im, pdf_im), "saved PNG differs from PDF image object"
H, W = im.shape
dark = (im < 128).astype(np.uint8)

# ---------------------------------------------------------------- axis frame
col_sum, row_sum = dark.sum(0), dark.sum(1)
frame_cols = [i for i, c in enumerate(col_sum) if c > 300]
frame_rows = [i for i, c in enumerate(row_sum) if c > 300]
x_left = np.mean([c for c in frame_cols if c < W / 2])
x_right = np.mean([c for c in frame_cols if c > W / 2])
y_bottom = np.mean([r for r in frame_rows if 600 < r < 700])
y_top = np.mean([r for r in frame_rows if r < 200])
print(f"frame: x {x_left:.1f}..{x_right:.1f}, y {y_top:.1f}..{y_bottom:.1f}")


def runs(idx):
    """Group consecutive integers -> list of (start, end)."""
    out = []
    for i in idx:
        if out and i == out[-1][1] + 1:
            out[-1][1] = i
        else:
            out.append([i, i])
    return out


# y ticks: outward, in the 7 columns just left of the axis line
xl = int(round(x_left - 0.5))
tick_band = dark[:, xl - 7: xl - 1].min(axis=1)  # dark across the whole tick length
ytick_px = [(a + b) / 2 for a, b in runs(np.where(tick_band)[0])]
ytick_px = [p for p in ytick_px if y_top - 5 < p < y_bottom + 5]
ytick_val = [0, 2, 4, 6, 8, 10, 12, 14][::-1]  # labels read from the figure, top -> bottom
assert len(ytick_px) == 8, ytick_px

# x ticks: outward, rows 2..7 px below the bottom axis line
yb = int(round(y_bottom + 0.5))
band = dark[yb + 2: yb + 8, :].min(axis=0)
xtick_px = [(a + b) / 2 for a, b in runs(np.where(band)[0])
            if b - a <= 3 and x_left - 2 <= (a + b) / 2 <= x_right + 2]  # drop the y label '0'
xtick_val = [0, 50, 100, 150, 200]
assert len(xtick_px) == 5, xtick_px

bx, ax = np.polyfit(xtick_val, xtick_px, 1)  # x_px = ax + bx*t
by, ay = np.polyfit(ytick_val, ytick_px, 1)  # y_px = ay + by*v
xres = np.array(xtick_px) - (ax + bx * np.array(xtick_val))
yres = np.array(ytick_px) - (ay + by * np.array(ytick_val))
print("x ticks px", xtick_px, "-> x_px = %.3f + %.4f*t  (resid max %.2f px)" % (ax, bx, abs(xres).max()))
print("y ticks px", ytick_px, "-> y_px = %.3f + %.4f*v  (resid max %.2f px)" % (ay, by, abs(yres).max()))
# linear vs log check: equal pixel spacing for equal label steps
print("x tick spacing px", np.diff(xtick_px), " y tick spacing px", np.diff(ytick_px))


def px_to_t(x):
    return (x - ax) / bx


def px_to_v(y):
    return (y - ay) / by


# ---------------------------------------------------------------- filled circles
kern = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
opened = cv2.morphologyEx(dark, cv2.MORPH_OPEN, kern)
n, lab, st, cen = cv2.connectedComponentsWithStats(opened)
dist = cv2.distanceTransform(dark, cv2.DIST_L2, 5)
markers = []
for i in range(1, n):
    cx, cy = cen[i]
    inside = x_left + 3 < cx < x_right - 3 and y_top + 3 < cy < y_bottom - 3
    if not inside:
        continue  # e.g. the legend's Control symbol
    m = lab == i
    dd = np.where(m, dist, 0)
    yy, xx = np.where(dd >= dd.max() - 0.5)
    markers.append(dict(x_px=xx.mean(), y_px=yy.mean(), cx=cx, cy=cy,
                        area=int(st[i, 4]), w=int(st[i, 2]), h=int(st[i, 3]),
                        rmax=float(dd.max())))
markers.sort(key=lambda d: d["x_px"])
for mk in markers:
    print("circle: dt-centre (%.1f, %.1f) centroid (%.1f, %.1f) area %d bbox %dx%d r_in %.1f" %
          (mk["x_px"], mk["y_px"], mk["cx"], mk["cy"], mk["area"], mk["w"], mk["h"], mk["rmax"]))

# ---------------------------------------------------------------- hidden 6 h point
t6_px = ax + bx * 6.0
first = markers[0]  # 48 h circle
xs, ys = [], []
for x in range(int(ax + bx * 25), int(first["x_px"] - 12)):
    # predicted band for the Control segment: between cluster level and the 48 h circle
    col = np.where(dark[:, x])[0]
    col = col[(col > first["y_px"] - 8) & (col < first["y_px"] + 20)]
    for a, b in runs(col):
        if b - a <= 4:
            xs.append(x)
            ys.append((a + b) / 2)
xs, ys = np.array(xs), np.array(ys)
# robust line fit (iteratively drop outliers belonging to neighbouring lines)
keep = np.ones(len(xs), bool)
for _ in range(5):
    k, c = np.polyfit(xs[keep], ys[keep], 1)
    r = ys - (k * xs + c)
    keep = np.abs(r) < 2.0
k, c = np.polyfit(xs[keep], ys[keep], 1)
y6_line = k * t6_px + c
print("Control segment 6->48 h: %d px used of %d, slope %.4f; y at x(6h)=%.1f" % (keep.sum(), len(xs), k, y6_line))
# also the centre of the overlapping marker cluster at 6 h
cl = dark[int(y6_line) - 15: int(y6_line) + 15, int(t6_px) - 15: int(t6_px) + 15]
cyy, cxx = np.where(cl)
clus_x, clus_y = cxx.mean() + int(t6_px) - 15, cyy.mean() + int(y6_line) - 15
print("6 h cluster dark-pixel centre (%.1f, %.1f) -> %.2f" % (clus_x, clus_y, px_to_v(clus_y)))

# ---------------------------------------------------------------- LSD bars
bars = []
vert = cv2.morphologyEx(dark, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, 40)))
vert[:, : int(x_left) + 4] = 0
vert[:, int(x_right) - 3:] = 0
vert[: int(y_top) + 3, :] = 0
nb, labb, stb, cenb = cv2.connectedComponentsWithStats(vert)
for i in range(1, nb):
    x0, y0, w, h, a = stb[i]
    if w <= 8 and 40 <= h <= 200 and y0 > y_top + 5:  # excludes the legend box border
        # extend to include the end caps on the full dark mask, in the bar's columns
        cols = slice(x0, x0 + w)
        colmask = dark[:, cols].max(axis=1)
        top, bot = y0, y0 + h - 1
        while colmask[top - 1]:
            top -= 1
        while colmask[bot + 1]:
            bot += 1
        bars.append(dict(x=x0 + (w - 1) / 2, top=top, bot=bot))
bars.sort(key=lambda d: d["x"])
for b in bars:
    b["lsd"] = px_to_v(b["top"]) - px_to_v(b["bot"])  # full bar length, data units
    print("LSD bar x=%.1f (t=%.1f h) y %d..%d -> length %.2f" % (b["x"], px_to_t(b["x"]), b["top"], b["bot"], b["lsd"]))

# ---------------------------------------------------------------- table
nominal = [6, 48, 96, 192]
rows = []
pts = [dict(x_px=t6_px, y_px=y6_line, hidden=True)] + [dict(x_px=m["x_px"], y_px=m["y_px"], hidden=False) for m in markers]
assert len(pts) == 4
for t_nom, p in zip(nominal, pts):
    t_read = px_to_t(p["x_px"])
    v = px_to_v(p["y_px"])
    lsd = next((b["lsd"] for b in bars if abs(px_to_t(b["x"]) - t_nom) < 15), None)
    notes = [f"x read {t_read:.1f} h; snapped to nominal sampling time {t_nom} h (Methods: 6 h, 48 h, 96 h, 8 d)"]
    if p["hidden"]:
        notes.append("HIDDEN MARKER: Control circle not visible under overlapping hollow markers of IAA/ACC/IAA+ACC/PCIB at 6 h; "
                     f"value estimated from the Control connecting line traced to x(6 h) (cluster centre gives {px_to_v(clus_y):.2f}); "
                     "all five treatments start at about the same value")
        tol = 0.3
    else:
        tol = 0.15
    if t_nom == 96:
        notes.append("PCIB star overlaps the top of this circle; centre from distance-transform maximum")
    notes.append("UNIT DOUBT: axis label reads umoles g-1 h-1; literal conversion gives ~1e5 uL kg-1 h-1, "
                 "implausible for tomato; possible label error (e.g. nmol or nL); main session to decide")
    if lsd is not None:
        notes.append("error bar is one shared LSD(0.05) bar per time point for all treatments, not a per-point SD/SE")
    else:
        notes.append("no LSD bar drawn at this time point")
    rows.append(dict(
        series_id="C020", doi=DOI, figure="Fig 8",
        curve_label="Control (buffer-injected; filled black circle, legend 'Control')",
        time_value=t_nom, time_unit="h",
        time_origin="buffer injection of mature-green fruit after harvest (same-day injection implied, not stated)",
        time_days=round(t_nom / 24.0, 4),
        value_original=round(v, 3), unit_original="umol g-1 h-1 (axis label 'umoles.g-1.h-1'; fresh/dry basis not stated)",
        ethylene_uL_kg_h=round(v * FACTOR, 1),
        conversion=f"LITERAL: x {UMOL_TO_UL} uL/umol (25 C, 1 atm) x 1000 g/kg = x {FACTOR:.0f}; unit label implausible, see notes",
        err_type="LSD_0.05_shared_full_bar" if lsd is not None else "",
        err_value_original=round(lsd, 3) if lsd is not None else "",
        n_fruit=3, storage_temp_C=26, temp_stated="yes (Methods: culture room 26 C, 16 h light/8 h dark)",
        x_px=round(p["x_px"], 1), y_px=round(p["y_px"], 1),
        tolerance_original=tol,
        notes="; ".join(notes) + "; n = 3 biological replicates (fruit per replicate not stated)",
    ))
df = pd.DataFrame(rows)
df.to_csv(OUT / "C020_pass1.csv", index=False, encoding="utf-8")
print(df[["time_value", "value_original", "ethylene_uL_kg_h", "err_value_original", "x_px", "y_px"]].to_string())
print("px per unit: x %.3f px/h, y %.3f px/(umol g-1 h-1); 1 px = %.3f h, %.4f units" % (bx, -by, 1 / bx, -1 / by))

# ---------------------------------------------------------------- overlay
ov = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
ov = cv2.resize(ov, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
S = 2.0
for xp, val in zip(xtick_px, xtick_val):
    cv2.line(ov, (int(xp * S), int((y_bottom + 2) * S)), (int(xp * S), int((y_bottom + 20) * S)), (255, 160, 0), 2)
for yp, val in zip(ytick_px, ytick_val):
    cv2.line(ov, (int((x_left - 20) * S), int(yp * S)), (int((x_left - 2) * S), int(yp * S)), (255, 160, 0), 2)
for b in bars:
    for yy in (b["top"], b["bot"]):
        cv2.line(ov, (int((b["x"] - 8) * S), int(yy * S)), (int((b["x"] + 8) * S), int(yy * S)), (0, 160, 0), 2)
for r, p in zip(rows, pts):
    c = (int(r["x_px"] * S), int(r["y_px"] * S))
    colr = (0, 140, 255) if p["hidden"] else (0, 0, 255)
    cv2.circle(ov, c, int(12 * S), colr, 2)
    cv2.drawMarker(ov, c, colr, cv2.MARKER_CROSS, int(10 * S), 1)
    cv2.putText(ov, f"{r['time_value']} h: {r['value_original']:.2f}" + (" (hidden)" if p["hidden"] else ""),
                (c[0] + 24 if r["x_px"] < 0.8 * W else c[0] - 230, c[1] + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, colr, 2)
cv2.putText(ov, "C020 pass 1: red = Control markers, orange = hidden 6 h estimate, blue = ticks, green = LSD bar ends",
            (10, int(H * S) - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 200), 2)
cv2.imwrite(str(OUT / "C020_pass1_overlay.png"), ov)
print("wrote", OUT / "C020_pass1.csv", "and overlay; PDF image object", pdf_obj)
