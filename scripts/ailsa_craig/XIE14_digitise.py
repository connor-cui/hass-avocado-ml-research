"""Digitise Xie et al. (2014) Sci Rep 4:4367, Fig 3K: wild-type Ailsa Craig ethylene content of
fruit harvested on the vine at B, B+1, B+3, B+7, B+14 (filled squares, "WT").

Input : data/experimental/ailsa_craig/source_figures/XIE14/PMC3952145.1.pdf (PMC OA copy).
        The Fig 3 raster is embedded as a 2110x1194 JPEG (object 20, DCTDecode); its bytes are
        read straight from the PDF and decoded with cv2.imdecode (nothing in the PDF is executed).
        The PMC web JPEG (srep04367-f3.jpg, 791x448) is used only as a cross-check.
Output: data/experimental/ailsa_craig/digitised/XIE14.csv, XIE14_overlay.png

Method (EXTRACTION_SPEC.md):
  * Y axis: outward major ticks at 2..8 found on the left axis line (x=1455) and the x-axis line
    (y=1153) = 1 (the axis starts at 1, not 0); least-squares linear fit.
  * X axis: categorical, five outward ticks under the x axis; CSV uses days after breaker
    (0, 1, 3, 7, 14).
  * Marker centres: pass A = filled-square extent (rows whose dark run through the category column
    is >= 6 px; centre = mid-row / mid-column); pass B = darkness-weighted centroid inside the box.
    Tolerance = max(|A-B|, 1.5 px) in data units.
  * Error bars (SE): light-grey whiskers traced from the square edge to the cap (>= 5 px run at
    grey threshold 235); mean of both arms when both are clean.
  * Cross-check: the same procedure on the PMC web JPEG (independent calibration).
Run: $env:PYTHONDONTWRITEBYTECODE="1"; & "<python312>" -I scripts/ailsa_craig/XIE14_digitise.py
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import hashlib
import re
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
AC = ROOT / "data/experimental/ailsa_craig"
PDF = AC / "source_figures/XIE14/PMC3952145.1.pdf"
WEB = AC / "source_figures/XIE14/srep04367-f3.jpg"
CSV_OUT = AC / "digitised/XIE14.csv"
PNG_OUT = AC / "digitised/XIE14_overlay.png"


def pdf_dct_image(pdf, objnum):
    data = pdf.read_bytes()
    m = re.search(rb"(?<!\d)%d\s+0\s+obj(.*?)endobj" % objnum, data, re.S)
    body = m.group(1)
    head = body.split(b"stream")[0]
    assert b"/DCTDecode" in head, head
    s = body.find(b"stream") + 6
    while body[s:s + 1] in (b"\r", b"\n"):
        s += 1
    e = body.rfind(b"endstream")
    return cv2.imdecode(np.frombuffer(body[s:e], np.uint8), cv2.IMREAD_GRAYSCALE)


def groups(idx):
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > 1:
            out.append(cur); cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    return out


class Fig:
    def __init__(self, img):
        self.img = img; self.G = img.astype(float)

    def run(self, y, xc, thr):
        row = self.img[y]
        if row[xc] >= thr:
            return 0, xc, xc
        l = r = xc
        while l > 0 and row[l - 1] < thr:
            l -= 1
        while r < len(row) - 1 and row[r + 1] < thr:
            r += 1
        return r - l + 1, l, r

    def square(self, xc, yseed, minw, thr=128, search=8, maxw=None):
        ys = [y for y in range(yseed - search, yseed + search + 1)
              if minw <= self.run(y, xc, thr)[0] <= (maxw or 999)]
        g = min(groups(ys), key=lambda g: min(abs(y - yseed) for y in g))
        lr = [self.run(y, xc, thr)[1:] for y in g]
        l = float(np.median([a for a, b in lr])); r = float(np.median([b for a, b in lr]))
        y0, y1, x0, x1 = g[0], g[-1], int(l), int(r)
        w = 255 - self.G[y0:y1 + 1, x0:x1 + 1]
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
        return dict(ya=(g[0] + g[-1]) / 2.0, xa=(l + r) / 2.0, yb=float((w * yy).sum() / w.sum()),
                    xb=float((w * xx).sum() / w.sum()), top=g[0], bot=g[-1], l=l, r=r)

    def cap(self, xc, y_edge, direction, thr=235, minw=5):
        y, last = y_edge, None
        for _ in range(400):
            y += direction
            if self.img[y, xc - 1:xc + 2].min() < thr:
                last = y
            else:
                break
        if last is None:
            return None
        rows = [yy for yy in range(last - 2, last + 3) if self.run(yy, xc, thr)[0] >= minw]
        if not rows:
            return None
        w = [float((255 - self.G[yy, xc - 4:xc + 5]).sum()) for yy in rows]
        return float(np.average(rows, weights=w))


STAGES = [("B", 0), ("B+1", 1), ("B+3", 3), ("B+7", 7), ("B+14", 14)]


def digitise(img, left_x, axis_y, yband, xband, ytick_vals, seeds, sq_minw, tick_len=8, tthr=128, xt_rows=(3, 8), xt_min=3, sq_thr=128):
    f = Fig(img)
    prof = (img[yband[0]:yband[1], left_x - tick_len - 1:left_x - 1] < tthr).sum(1)  # major ticks are the longest
    yt = [float(np.average(np.array(g) + yband[0], weights=prof[g]))
          for g in groups([i for i, v in enumerate(prof) if v >= max(1, tick_len // 2)])]
    assert len(yt) == len(ytick_vals), yt
    ky, cy = np.polyfit(yt, ytick_vals, 1)
    res = np.array(ytick_vals) - (ky * np.array(yt) + cy)
    xprof = (img[axis_y + xt_rows[0]:axis_y + xt_rows[1], xband[0]:xband[1]] < tthr).sum(0)  # major ticks only
    xt = [float(np.average(np.array(g) + xband[0], weights=xprof[g]))
          for g in groups([i for i, v in enumerate(xprof) if v >= xt_min])]
    assert len(xt) == 5, xt
    print("  [digitise] y ticks", [round(v, 1) for v in yt], "x ticks", [round(v, 1) for v in xt])
    out = []
    for (stage, day), x in zip(STAGES, xt):
        sq = f.square(int(round(x)), seeds[stage], sq_minw, thr=sq_thr)
        xc = int(round(sq["xa"]))
        up = f.cap(xc, sq["top"], -1); dn = f.cap(xc, sq["bot"], +1)
        out.append(dict(stage=stage, day=day, xt=x, **sq, up=up, dn=dn))
    return dict(ky=ky, cy=cy, res=res, yt=yt, xt=xt, pts=out)


# ---------------------------------------------------------------- main (PDF raster)
img = pdf_dct_image(PDF, 20)
assert img.shape == (1194, 2110), img.shape
SEEDS = {"B": 1041, "B+1": 923, "B+3": 835, "B+7": 989, "B+14": 1031}
TICKS = [8, 7, 6, 5, 4, 3, 2, 1]                     # top to bottom; 1 = x-axis line
D = digitise(img, 1455, 1153, (775, 1160), (1460, 2100), TICKS, SEEDS, 6)
PXU = -1 / D["ky"]
print("PDF raster: value = %.6f*py + %.4f (%.3f px/unit), max tick resid %.4f" % (D["ky"], D["cy"], PXU, abs(D["res"]).max()))
print(" y ticks", [round(v, 2) for v in D["yt"]], " x ticks", [round(v, 2) for v in D["xt"]])
ARMS = {"B": ("up", "down"), "B+1": ("up", "down"), "B+3": ("up", "down"), "B+7": ("up", "down"), "B+14": ("up", "down")}
for p in D["pts"]:
    p["val"] = D["ky"] * p["ya"] + D["cy"]; p["valb"] = D["ky"] * p["yb"] + D["cy"]
    arms = []
    if p["up"] is not None and "up" in ARMS[p["stage"]]:
        arms.append(p["ya"] - p["up"])
    if p["dn"] is not None and "down" in ARMS[p["stage"]]:
        arms.append(p["dn"] - p["ya"])
    p["arms"] = arms
    p["se"] = float(np.mean(arms)) / PXU if arms else None
    p["tol"] = max(abs(p["ya"] - p["yb"]), 1.5) / PXU
    print(" %-5s A y=%.2f val=%.3f | B val=%.3f | rows %d-%d | up %s dn %s | arms(px) %s SE %.3f tol %.3f" % (
        p["stage"], p["ya"], p["val"], p["valb"], p["top"], p["bot"], p["up"], p["dn"],
        [round(a, 1) for a in arms], p["se"], p["tol"]))

# ---------------------------------------------------------------- cross-check (PMC web JPEG)
web = cv2.imread(str(WEB), cv2.IMREAD_GRAYSCALE)
assert web.shape == (448, 791), web.shape
s = 791 / 2110.0
# web geometry located the same way: left axis x=545, x axis y=432 (3 px ticks, lighter JPEG)
W = digitise(web, 545, 432, (290, 436), (548, 790), TICKS, {k: int(round(v * s)) for k, v in SEEDS.items()}, 3,
             tick_len=1, tthr=200, xt_rows=(1, 4), xt_min=2, sq_thr=170)  # col 543: majors only (minors 2 px)
print("Web JPEG: value = %.6f*py + %.4f, max tick resid %.4f" % (W["ky"], W["cy"], abs(W["res"]).max()))
for p, q in zip(D["pts"], W["pts"]):
    q["val"] = W["ky"] * q["ya"] + W["cy"]
    p["web"] = q["val"]
    print(" %-5s PDF %.3f  web %.3f  diff %.3f" % (p["stage"], p["val"], q["val"], q["val"] - p["val"]))

# ---------------------------------------------------------------- CSV
DATASET, SERIES = "XIE14-F3K-WT", "WT"
COLS = ["Fruit", "Time (days)", "Ethylene (µL/kg/h)", "Temp (°C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
BASE = ("Ailsa Craig ('a near-isogenic tomato line', i.e. the lab's AC/AC++ transformation background) as WT; "
        "greenhouse 'standard conditions' (temperatures not stated in this paper; same lab reports 25/18 C); "
        "MG = 32 dpa, B = first green-to-yellow colour change. Fruit ripened ON THE VINE and were picked at each "
        "stage (different fruit per stage, destructive). Assay: open 100 mL jars 2 h (wound ethylene), then sealed "
        "2 h at room temperature (not stated), 0.5 mL headspace, Thermo Focus GC-FID, normalised to fruit weight. "
        "Legend: mean of three replicates with three biological repeats, +/- SE (fruit per replicate not stated). "
        "Y axis starts at 1 (not 0). Categorical x axis; CSV uses true days. Colour: total carotenoids (Fig 2G) on "
        "other fruit at IMG..B+14, not hue.")
rows = []
for p in D["pts"]:
    t = float(p["day"])
    mid = "ECLN-" + hashlib.sha1(f"{DATASET}|{t:g}|{SERIES}".encode()).hexdigest()[:12]
    arm_note = ("SE = mean of upper and lower whisker." if len(p["arms"]) == 2 else
                "SE from one whisker only." if p["arms"] else "SE bar not readable.")
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT",
        "Time (days)": f"{t:g}",
        "Ethylene (µL/kg/h)": f"{p['val']:.2f}",
        "Temp (°C)": "",
        "Std Dev": "" if p["se"] is None else f"{p['se']:.2f}",
        "Reference": "Xie et al. (2014) — Fig 3K WT",
        "Image Available?": "No",
        "Time Origin": "Days after breaker (on-vine)",
        "Experiment": "Xie 2014 | Ailsa Craig WT | on-vine ripening, harvested at each stage; 2 h sealed jar at room temp | greenhouse (temp not stated) | Fig 3K",
        "Notes": BASE + f" Stage: {p['stage']}. Temp blank: greenhouse and assay temperatures not stated. {arm_note} "
                 f"Web JPEG cross-check {p['web']:.2f}.",
        "Hue Angle": "",
        "Dataset ID": DATASET,
        "Measurement ID": mid,
        "Image Match": "None",
        "Image QC": "No calibrated photos; Fig 2E photos are other fruit",
        "Image Source": "",
        "Source URL": "https://doi.org/10.1038/srep04367",
        "Figure": "Fig 3K",
        "Original value": f"{p['val']:.3f}",
        "Original units": "Ethylene (nl g-1 h-1)",
        "Conversion": "x1 (nl g-1 h-1 = µL kg-1 h-1)",
        "Error type": "SE, 3 replicates x 3 biological repeats",
        "n": "3",
        "Colour metric": "",
        "Colour value": "",
        "Extraction method": "Manual pixel digitisation (seeded) + filled-square extent on PDF-embedded raster; caps by whisker tracing",
        "Extraction tolerance": f"{max(p['tol'], abs(p['web'] - p['val'])):.2f}",
        "Lab group": "Chen Guoping / Hu Zongli lab, Chongqing University",
        "Applicability": "Support (stage series) - on-vine B..B+14 harvests, 5 points incl. B+1, short 2 h assay at unstated room temp; shape check after aligning at breaker only",
    })
with open(CSV_OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader(); w.writerows(rows)
print("wrote", CSV_OUT, len(rows))

# ---------------------------------------------------------------- overlay (panel K crop)
X0, Y0, X1, Y1 = 1380, 770, 2110, 1194
ov = cv2.cvtColor(img[Y0:Y1, X0:X1], cv2.COLOR_GRAY2BGR)
S = 1.6
ov = cv2.resize(ov, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
P = lambda x, y: (int(round((x - X0) * S)), int(round((y - Y0) * S)))
for py in D["yt"]:
    cv2.line(ov, P(1440, py), P(1453, py), (255, 0, 255), 2)
for px in D["xt"]:
    cv2.line(ov, P(px, 1156), P(px, 1166), (255, 0, 255), 2)
for p in D["pts"]:
    cv2.rectangle(ov, P(p["l"] - 2, p["top"] - 2), P(p["r"] + 2, p["bot"] + 2), (0, 0, 255), 1)
    cv2.drawMarker(ov, P(p["xa"], p["ya"]), (0, 0, 255), cv2.MARKER_CROSS, 10, 1)
    cv2.drawMarker(ov, P(p["xb"], p["yb"]), (0, 160, 0), cv2.MARKER_TILTED_CROSS, 10, 1)
    if p["se"] is not None:
        h = p["se"] * PXU; x = p["xa"] + 12
        cv2.line(ov, P(x, p["ya"] - h), P(x, p["ya"] + h), (0, 140, 255), 2)
        for yy in (p["ya"] - h, p["ya"] + h):
            cv2.line(ov, P(x - 4, yy), P(x + 4, yy), (0, 140, 255), 2)
    cv2.putText(ov, "%s: %.2f" % (p["stage"], p["val"]), P(p["xa"] + 18, p["ya"] + 4),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 200), 2, cv2.LINE_AA)
cv2.putText(ov, "red = WT square (pass A), green x = pass B, orange = SE used, magenta = calibration ticks",
            (8, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(PNG_OUT), ov)
print("wrote", PNG_OUT)
