"""Digitise Guo et al. (2017) Sci Rep 7:7930, Fig 4A: wild-type Ailsa Craig ethylene production at
on-vine stages B, B+4, B+7 (black bars, "WT"), bar chart with upper SD whiskers.

Input : data/experimental/ailsa_craig/source_figures/GUO17/PMC5554242.1.pdf (PMC OA copy).
        Fig 4 is embedded as a 1900x928 8-bit greyscale FlateDecode image (object 134, no
        predictor); it is inflated with zlib and reshaped (nothing in the PDF is executed).
        The PMC web JPEG (41598_2017_8512_Fig4_HTML.jpg, 675x330) is a cross-check only.
Output: data/experimental/ailsa_craig/digitised/GUO17.csv, GUO17_overlay.png

Method (EXTRACTION_SPEC.md):
  * Y axis: 11 outward major ticks (5-55 by 5; long ticks reaching x=63) on the left axis (x=70)
    plus the x-axis line (y=419) = 0; least-squares linear fit.
  * Bars: WT = black bars (B x 87-123, B+4 x 266-302, B+7 x 445-481; identified by the legend
    and colour).  Pass A = first row of a continuous dark run to the axis, median over 16 columns
    away from the whisker; pass B = sub-pixel 128-crossing of the intensity profile on the same
    columns.  Tolerance = max(|A-B|, 1 px) in data units.
  * Whisker: traced up from the bar top at the bar centre; cap row = top of the dark whisker
    where the run is >= 6 px wide.  Only the upper arm is visible (lower arm inside the black bar),
    so the SD half-length = cap - bar top.
Run: $env:PYTHONDONTWRITEBYTECODE="1"; & "<python312>" -I scripts/ailsa_craig/GUO17_digitise.py
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import hashlib
import re
import zlib
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
AC = ROOT / "data/experimental/ailsa_craig"
PDF = AC / "source_figures/GUO17/PMC5554242.1.pdf"
WEB = AC / "source_figures/GUO17/41598_2017_8512_Fig4_HTML.jpg"
CSV_OUT = AC / "digitised/GUO17.csv"
PNG_OUT = AC / "digitised/GUO17_overlay.png"


def pdf_flate_gray(pdf, objnum):
    data = pdf.read_bytes()
    body = re.search(rb"(?<!\d)%d\s+0\s+obj(.*?)endobj" % objnum, data, re.S).group(1)
    head = body.split(b"stream")[0]
    assert b"/FlateDecode" in head and b"/DeviceGray" in head and b"/Predictor" not in head, head
    w = int(re.search(rb"/Width\s+(\d+)", head).group(1)); h = int(re.search(rb"/Height\s+(\d+)", head).group(1))
    s = body.find(b"stream") + 6
    while body[s:s + 1] in (b"\r", b"\n"):
        s += 1
    raw = zlib.decompress(body[s:body.rfind(b"endstream")])
    return np.frombuffer(raw[:w * h], np.uint8).reshape(h, w)


def groups(idx):
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > 1:
            out.append(cur); cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    return out


def ticks(img, x0, x1, y0, y1, thr=200, minc=3):
    prof = (img[y0:y1, x0:x1] < thr).sum(1)
    return [float(np.average(np.array(g) + y0, weights=prof[g]))
            for g in groups([i for i, v in enumerate(prof) if v >= minc])]


def bar_top(img, cols, axis_y, thr=128):
    a, b = [], []
    for x in cols:
        col = img[:axis_y, x].astype(float)
        y = axis_y - 1
        while y > 0 and col[y - 1] < thr:
            y -= 1
        a.append(y - 0.5)                      # top edge of the first dark pixel row
        # pass B: sub-pixel 'thr' crossing between pixel centres y-1 (light) and y (dark)
        v0, v1 = col[y - 1], col[y]
        b.append(y - 1 + (v0 - thr) / (v0 - v1) if v0 != v1 else y - 0.5)
    return float(np.median(a)), float(np.median(b))


def whisker_cap(img, xc, top, thr=128, minw=6):
    y = int(round(top)) - 1
    while y > 0 and img[y, xc - 1:xc + 2].min() < thr:
        y -= 1
    end = y + 1
    rows = []
    for yy in range(end, end + 4):
        r = img[yy, xc - 10:xc + 11] < thr
        if r.sum() >= minw:
            rows.append(yy)
    return (float(np.mean(rows)) if rows else None), end


img = pdf_flate_gray(PDF, 134)
assert img.shape == (928, 1900), img.shape
AXIS_X, AXIS_Y = 70, 419
yt = ticks(img, 63, 66, 5, 418)          # long (major) outward ticks only reach x=63
assert len(yt) == 11, yt
yv = [55, 50, 45, 40, 35, 30, 25, 20, 15, 10, 5]
ky, cy = np.polyfit(yt + [AXIS_Y], yv + [0], 1)
res = np.array(yv + [0]) - (ky * np.array(yt + [AXIS_Y]) + cy)
PXU = -1 / ky
print("value = %.6f*py + %.4f (%.3f px/unit), max resid %.4f; ticks %s" % (ky, cy, PXU, abs(res).max(), [round(v, 1) for v in yt]))

BARS = [("B", 0, 87, 123), ("B+4", 4, 266, 302), ("B+7", 7, 445, 481)]
pts = []
for stage, day, l, r in BARS:
    xc = (l + r) // 2
    cols = list(range(l + 3, xc - 7)) + list(range(xc + 8, r - 2))
    ya, yb = bar_top(img, cols, AXIS_Y)
    cap, end = whisker_cap(img, xc, ya)
    val = ky * ya + cy
    se = (ya - cap) / PXU if cap is not None else None
    tol = max(abs(ya - yb), 1.0) / PXU
    pts.append(dict(stage=stage, day=day, l=l, r=r, xc=xc, ya=ya, yb=yb, val=val, valb=ky * yb + cy, cap=cap, se=se, tol=tol))
    print(" %-4s top A %.2f (%.3f)  B %.2f (%.3f)  cap %s  SD %s  tol %.3f" % (stage, ya, val, yb, ky * yb + cy, cap, None if se is None else round(se, 3), tol))

# ---------------------------------------------------------------- web JPEG cross-check
web = cv2.imread(str(WEB), cv2.IMREAD_GRAYSCALE)
assert web.shape == (330, 675), web.shape
s = 675 / 1900.0
wy_axis = int(round(AXIS_Y * s))
# locate the web x-axis row near the scaled position (longest dark row)
cand = range(wy_axis - 3, wy_axis + 4)
wy_axis = max(cand, key=lambda y: (web[y, 30:220] < 128).sum())
wyt = ticks(web, int(63 * s) - 1, int(63 * s) + 1, 2, wy_axis - 1, thr=200, minc=2)
print("web axis row", wy_axis, "web ticks", [round(v, 1) for v in wyt])
if len(wyt) == 11:
    wky, wcy = np.polyfit(wyt + [wy_axis], yv + [0], 1)
    for p in pts:
        l, r = int(round(p["l"] * s)) + 2, int(round(p["r"] * s)) - 2
        xc = (l + r) // 2
        cols = [x for x in range(l, r + 1) if abs(x - xc) > 3]
        wa, _ = bar_top(web, cols, wy_axis)
        p["web"] = wky * wa + wcy
        print(" %-4s PDF %.3f web %.3f diff %.3f" % (p["stage"], p["val"], p["web"], p["web"] - p["val"]))
else:
    for p in pts:
        p["web"] = None

# ---------------------------------------------------------------- CSV
DATASET, SERIES = "GUO17-F4A-WT", "WT"
COLS = ["Fruit", "Time (days)", "Ethylene (µL/kg/h)", "Temp (°C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
BASE = ("Plain Ailsa Craig WT (no near-isogenic/AC++ statement in this paper); greenhouse under sodium lights, "
        "16 h 25 C / 8 h 18 C, watered daily; flowers tagged at anthesis; MG = 33 DPA, B = 36 DPA. Fruit ripened "
        "ON THE VINE and were picked at each stage (different fruit per stage, destructive). Assay: open 100 mL jars "
        "3 h (wound ethylene), sealed 24 h at 'room temperate' (not stated), 1 mL headspace, HP 5890 GC-FID, "
        "normalised to fruit weight; three biological x three technical replicates; legend: means +/- SD of at least "
        "three individual fruits. 24 h sealed incubation lets ethylene and CO2 accumulate. Bar chart: only the upper "
        "SD whisker is visible (lower inside the black bar). Colour: chlorophyll and carotenoid content (Fig 2) on other fruit, "
        "not hue.")
rows = []
for p in pts:
    t = float(p["day"])
    mid = "ECLN-" + hashlib.sha1(f"{DATASET}|{t:g}|{SERIES}".encode()).hexdigest()[:12]
    tol = p["tol"] if p["web"] is None else max(p["tol"], abs(p["web"] - p["val"]))
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT",
        "Time (days)": f"{t:g}",
        "Ethylene (µL/kg/h)": f"{p['val']:.2f}",
        "Temp (°C)": "",
        "Std Dev": "" if p["se"] is None else f"{p['se']:.2f}",
        "Reference": "Guo et al. (2017) — Fig 4A WT",
        "Image Available?": "No",
        "Time Origin": "Days after breaker (on-vine)",
        "Experiment": "Guo 2017 | Ailsa Craig WT | on-vine ripening, harvested at each stage; 24 h sealed jar at room temp | greenhouse 25/18 C | Fig 4A",
        "Notes": BASE + f" Stage: {p['stage']}. Temp blank: greenhouse 25/18 C day/night, assay room temperature unstated."
                 + ("" if p["web"] is None else f" Web JPEG cross-check {p['web']:.2f}."),
        "Hue Angle": "",
        "Dataset ID": DATASET,
        "Measurement ID": mid,
        "Image Match": "None",
        "Image QC": "No calibrated photos; Fig 7 fruit photos (storage) are other fruit",
        "Image Source": "",
        "Source URL": "https://doi.org/10.1038/s41598-017-08512-x",
        "Figure": "Fig 4A",
        "Original value": f"{p['val']:.3f}",
        "Original units": "Ethylene (nl g-1 h-1)",
        "Conversion": "x1 (nl g-1 h-1 = µL kg-1 h-1)",
        "Error type": "SD, >=3 fruit (3 biological x 3 technical replicates); upper whisker only",
        "n": ">=3",
        "Colour metric": "",
        "Colour value": "",
        "Extraction method": "Manual pixel digitisation of bar tops on PDF-embedded raster (dark-run edge, 2 passes); cap by whisker tracing",
        "Extraction tolerance": f"{tol:.2f}",
        "Lab group": "Chen Guoping / Hu Zongli lab, Chongqing University",
        "Applicability": "Support (stage series) - on-vine B, B+4, B+7 only (3 points), 24 h sealed assay at unstated room temp, large SD; weak shape check after aligning at breaker",
    })
with open(CSV_OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader(); w.writerows(rows)
print("wrote", CSV_OUT, len(rows))

# ---------------------------------------------------------------- overlay
X0, Y0, X1, Y1 = 0, 0, 640, 470
S = 1.6
ov = cv2.resize(cv2.cvtColor(img[Y0:Y1, X0:X1], cv2.COLOR_GRAY2BGR), None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
P = lambda x, y: (int(round((x - X0) * S)), int(round((y - Y0) * S)))
for py in yt + [AXIS_Y]:
    cv2.line(ov, P(50, py), P(62, py), (255, 0, 255), 2)
for p in pts:
    cv2.line(ov, P(p["l"] - 4, p["ya"]), P(p["r"] + 4, p["ya"]), (0, 0, 255), 2)
    cv2.line(ov, P(p["l"] - 4, p["yb"]), P(p["l"] + 6, p["yb"]), (0, 160, 0), 2)
    if p["cap"] is not None:
        x = p["r"] + 6
        cv2.line(ov, P(x, p["ya"]), P(x, p["cap"]), (0, 140, 255), 2)
        cv2.line(ov, P(x - 4, p["cap"]), P(x + 4, p["cap"]), (0, 140, 255), 2)
    cv2.putText(ov, "%s: %.2f" % (p["stage"], p["val"]), P(p["l"] - 10, p["ya"] - 70),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 200), 2, cv2.LINE_AA)
cv2.putText(ov, "red = WT bar top (pass A), green = pass B, orange = SD (upper arm), magenta = calibration ticks",
            (8, ov.shape[0] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)
cv2.imwrite(str(PNG_OUT), ov)
print("wrote", PNG_OUT)
