"""Digitise Zhang et al. (2018) Sci Rep 8:3413, Fig 6A: wild-type Ailsa Craig (AC++) ethylene
production at on-vine stages B, B+4, B+7 (darkest grey bars, "WT"), bar chart with error bars.

Input : data/experimental/ailsa_craig/source_figures/ZHA18/PMC5821886.1.pdf (PMC OA copy).
        Fig 6 is embedded as a 1643x2300 8-bit greyscale FlateDecode image (object 185, no
        predictor), inflated with zlib (nothing in the PDF is executed).  The PMC web JPEG
        (41598_2018_21672_Fig6_HTML.jpg, 657x920) was viewed only.
Output: data/experimental/ailsa_craig/digitised/ZHA18.csv, ZHA18_overlay.png

Method (EXTRACTION_SPEC.md):
  * Y axis: inward major ticks 2-12 by 2 (long ticks reaching x=124-126) on the left frame
    (x=117-118) plus the x-axis line (y=513.5) = 0; least-squares linear fit.
  * Bars: WT = grey-66 bars (B x 135-178, B+4 x 367-410, B+7 x 599-642; legend order and grey
    level).  Pass A = top edge of the first dark (<128) row of the continuous run down to the axis
    (bar outline), median over columns away from the whisker; pass B = sub-pixel 128 crossing.
    Tolerance = max(|A-B|, 1 px) in data units.
  * Error bars: upper arm traced in white space above the bar (threshold 200); lower arm traced
    inside the bar, where the whisker (~40-60) is darker than the bar fill (66) (threshold 62).
    Half-length = mean of both arms.
Run: $env:PYTHONDONTWRITEBYTECODE="1"; & "<python312>" -I scripts/ailsa_craig/ZHA18_digitise.py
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
PDF = AC / "source_figures/ZHA18/PMC5821886.1.pdf"
CSV_OUT = AC / "digitised/ZHA18.csv"
PNG_OUT = AC / "digitised/ZHA18_overlay.png"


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


def bar_top(img, cols, axis_y, thr=128):
    a, b = [], []
    for x in cols:
        col = img[:axis_y, x].astype(float)
        y = axis_y - 1
        while y > 0 and col[y - 1] < thr:
            y -= 1
        a.append(y - 0.5)
        v0, v1 = col[y - 1], col[y]
        b.append(y - 1 + (v0 - thr) / (v0 - v1) if v0 != v1 else y - 0.5)
    return float(np.median(a)), float(np.median(b))


def trace_cap(img, xc, y_start, direction, thr, minw=6, limit=200):
    y, last = y_start, None
    for _ in range(limit):
        if img[y, xc - 1:xc + 2].min() < thr:
            last = y; y += direction
        else:
            break
    if last is None:
        return None
    rows = [yy for yy in range(last - 2, last + 3) if (img[yy, xc - 10:xc + 11] < thr).sum() >= minw]
    return float(np.mean(rows)) if rows else None


img = pdf_flate_gray(PDF, 185)
assert img.shape == (2300, 1643), img.shape
AXIS_Y = 513.5                                   # x-axis line rows 513-514
prof = (img[10:510, 124:127] < 160).sum(1)
yt = [float(np.average(np.array(g) + 10, weights=prof[g])) for g in groups([i for i, v in enumerate(prof) if v >= 2])]
assert len(yt) == 6, yt                           # 12, 10, 8, 6, 4, 2
yv = [12, 10, 8, 6, 4, 2]
ky, cy = np.polyfit(yt + [AXIS_Y], yv + [0], 1)
res = np.array(yv + [0]) - (ky * np.array(yt + [AXIS_Y]) + cy)
PXU = -1 / ky
print("value = %.6f*py + %.4f (%.3f px/unit), max resid %.4f; ticks %s" % (ky, cy, PXU, abs(res).max(), [round(v, 1) for v in yt]))

BARS = [("B", 0, 135, 178), ("B+4", 4, 367, 410), ("B+7", 7, 599, 642)]
pts = []
for stage, day, l, r in BARS:
    assert abs(int(np.median(img[480, l + 2:r - 1])) - 66) < 10, "not the WT grey bar"
    xc = int(round((l + r) / 2))
    cols = list(range(l + 3, xc - 9)) + list(range(xc + 10, r - 2))
    ya, yb = bar_top(img, cols, int(AXIS_Y))
    up = trace_cap(img, xc, int(ya) - 1, -1, 200)
    dn = trace_cap(img, xc, int(ya) + 3, +1, 62)
    arms = [a for a in ((ya - up) if up else None, (dn - ya) if dn else None) if a is not None]
    se = float(np.mean(arms)) / PXU if arms else None
    val = ky * ya + cy
    tol = max(abs(ya - yb), 1.0) / PXU
    pts.append(dict(stage=stage, day=day, l=l, r=r, xc=xc, ya=ya, yb=yb, val=val, up=up, dn=dn, arms=arms, se=se, tol=tol))
    print(" %-4s top A %.2f (%.3f) B %.2f (%.3f) up %s dn %s arms %s SE %s tol %.3f" % (
        stage, ya, val, yb, ky * yb + cy, up, dn, [round(a, 1) for a in arms], None if se is None else round(se, 3), tol))

# ---------------------------------------------------------------- CSV
DATASET, SERIES = "ZHA18-F6A-WT", "WT"
COLS = ["Fruit", "Time (days)", "Ethylene (µL/kg/h)", "Temp (°C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
BASE = ("AC++ (near-isogenic Ailsa Craig line, transformation background) as WT; greenhouse 16 h 25 C / 8 h 18 C; "
        "flowers tagged at anthesis; MG = 35 DPA, B = 38 DPA. Fruit ripened ON THE VINE and were picked at each stage "
        "(different fruit per stage, destructive). Assay: open 100 mL jars 3 h (wound ethylene), sealed 24 h at 'room "
        "temperate' (not stated), 1 mL headspace, HP 5890 GC-FID, normalised to fruit weight; 'three independent "
        "experiments'. Legend conflict: 'means +/- SD of three independent biological replicates' and 'Error bars "
        "indicate SE' (Statistics section says SE of three replicates); treated as SE, n=3. 24 h sealed incubation lets "
        "ethylene and CO2 accumulate. Colour: total carotenoids/lycopene (Fig 5) on other fruit, not hue.")
rows = []
for p in pts:
    t = float(p["day"])
    mid = "ECLN-" + hashlib.sha1(f"{DATASET}|{t:g}|{SERIES}".encode()).hexdigest()[:12]
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT",
        "Time (days)": f"{t:g}",
        "Ethylene (µL/kg/h)": f"{p['val']:.2f}",
        "Temp (°C)": "",
        "Std Dev": "" if p["se"] is None else f"{p['se']:.2f}",
        "Reference": "Zhang et al. (2018) — Fig 6A WT",
        "Image Available?": "No",
        "Time Origin": "Days after breaker (on-vine)",
        "Experiment": "Zhang 2018 | Ailsa Craig WT (AC++) | on-vine ripening, harvested at each stage; 24 h sealed jar at room temp | greenhouse 25/18 C | Fig 6A",
        "Notes": BASE + f" Stage: {p['stage']}. Temp blank: greenhouse 25/18 C day/night, assay room temperature unstated. "
                 + ("Error half-length = mean of upper and lower whisker." if len(p["arms"]) == 2 else "Error from one whisker only."),
        "Hue Angle": "",
        "Dataset ID": DATASET,
        "Measurement ID": mid,
        "Image Match": "None",
        "Image QC": "No calibrated photos; Fig 3 fruit photos are other fruit",
        "Image Source": "",
        "Source URL": "https://doi.org/10.1038/s41598-018-21672-8",
        "Figure": "Fig 6A",
        "Original value": f"{p['val']:.3f}",
        "Original units": "Ethylene (nl g-1 h-1)",
        "Conversion": "x1 (nl g-1 h-1 = µL kg-1 h-1)",
        "Error type": "SE (legend also says SD; conflict), n=3 biological repeats",
        "n": "3",
        "Colour metric": "",
        "Colour value": "",
        "Extraction method": "Manual pixel digitisation of bar tops on PDF-embedded raster (outline edge, 2 passes); caps by whisker tracing",
        "Extraction tolerance": f"{p['tol']:.2f}",
        "Lab group": "Chen Guoping / Hu Zongli lab, Chongqing University",
        "Applicability": "Support (stage series) - on-vine B, B+4, B+7 only (3 points), 24 h sealed assay at unstated room temp; SD/SE ambiguity; weak shape check after aligning at breaker",
    })
with open(CSV_OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader(); w.writerows(rows)
print("wrote", CSV_OUT, len(rows))

# ---------------------------------------------------------------- overlay
X0, Y0, X1, Y1 = 0, 0, 830, 560
S = 1.2
ov = cv2.resize(cv2.cvtColor(img[Y0:Y1, X0:X1], cv2.COLOR_GRAY2BGR), None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
P = lambda x, y: (int(round((x - X0) * S)), int(round((y - Y0) * S)))
for py in yt + [AXIS_Y]:
    cv2.line(ov, P(100, py), P(114, py), (255, 0, 255), 2)
for p in pts:
    cv2.line(ov, P(p["l"] - 4, p["ya"]), P(p["r"] + 4, p["ya"]), (0, 0, 255), 2)
    cv2.line(ov, P(p["l"] - 4, p["yb"]), P(p["l"] + 6, p["yb"]), (0, 160, 0), 2)
    if p["se"] is not None:
        h = p["se"] * PXU; x = p["r"] + 6
        cv2.line(ov, P(x, p["ya"] - h), P(x, p["ya"] + h), (0, 140, 255), 2)
        for yy in (p["ya"] - h, p["ya"] + h):
            cv2.line(ov, P(x - 4, yy), P(x + 4, yy), (0, 140, 255), 2)
    cv2.putText(ov, "%s: %.2f" % (p["stage"], p["val"]), P(p["l"] - 5, p["ya"] - 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 200), 2, cv2.LINE_AA)
cv2.putText(ov, "red = WT bar top (pass A), green = pass B, orange = error half-length used, magenta = ticks",
            (8, ov.shape[0] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1, cv2.LINE_AA)
cv2.imwrite(str(PNG_OUT), ov)
print("wrote", PNG_OUT)
