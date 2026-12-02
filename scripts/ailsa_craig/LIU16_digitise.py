"""Digitise Liu D-D et al. (2016) Sci Rep 6:31806, Fig 2G: CONTROL (empty-vector pBIN-GFP transgenic
Ailsa Craig) ethylene of fruit harvested on the vine at 1, 3, 5, ..., 17 days after breaker (DAB).

Input : data/experimental/ailsa_craig/source_figures/LIU16/PMC4997261.1.pdf (PMC OA copy).
        Fig 2 is embedded as a 2475x1761 colour JPEG (object 83, DCTDecode); bytes are read from the
        PDF and decoded with cv2.imdecode.  The PMC web JPEG (srep31806-f2.jpg, 787x560) was viewed only.
Output: data/experimental/ailsa_craig/digitised/LIU16.csv, LIU16_overlay.png

Method (EXTRACTION_SPEC.md):
  * Y axis: six inward ticks on the left frame (0 = bottom frame 1683.5 ... 25 = top frame 1347.5),
    linear least squares.  X axis: Excel-style category axis, 8 inward ticks BETWEEN categories;
    category centres = frame left + (i + 0.5) * frame width / 9.
  * Control series = navy line + small navy diamonds (legend "Control"; L1 magenta, L2 brown,
    L29 black).  Colour mask: B - max(G, R) > 40 (markers), > 20 for the thinner, paler line.
    Pass A = centroid row of navy pixels in a 7 px column band at the category centre.
    Pass B = vertex of the navy polyline: least-squares lines fitted to the column centroids of the
    navy segments on each side (10 px clear of the markers), evaluated at the category centre and
    averaged.  9 DAB: the control marker is hidden under the L29/L1 markers -> pass B only (flagged).
    Tolerance = max(|A-B|, half a diamond height = 4 px) in data units.
  * Error bars (black, caps): read only where the control bar is isolated (1, 3, 5, 7 DAB); cap rows
    = outermost rows of black (all channels < 100) pixels with a >= 7 px run in the column band.
Run: $env:PYTHONDONTWRITEBYTECODE="1"; & "<python312>" -I scripts/ailsa_craig/LIU16_digitise.py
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
PDF = AC / "source_figures/LIU16/PMC4997261.1.pdf"
CSV_OUT = AC / "digitised/LIU16.csv"
PNG_OUT = AC / "digitised/LIU16_overlay.png"


def pdf_dct_image(pdf, objnum):
    data = pdf.read_bytes()
    body = re.search(rb"(?<!\d)%d\s+0\s+obj(.*?)endobj" % objnum, data, re.S).group(1)
    assert b"/DCTDecode" in body.split(b"stream")[0]
    s = body.find(b"stream") + 6
    while body[s:s + 1] in (b"\r", b"\n"):
        s += 1
    return cv2.imdecode(np.frombuffer(body[s:body.rfind(b"endstream")], np.uint8), cv2.IMREAD_COLOR)


def groups(idx, gap=1):
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > gap:
            out.append(cur); cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    return out


img = pdf_dct_image(PDF, 83)
assert img.shape == (1761, 2475, 3), img.shape
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
I = img.astype(int)
NAVY = (I[..., 0] - np.maximum(I[..., 1], I[..., 2]) > 40) & (I[..., 0] < 200)
NAVY_LINE = (I[..., 0] - np.maximum(I[..., 1], I[..., 2]) > 20) & (I[..., 0] < 200)   # thin line is paler
BLACK = (I.max(axis=2) < 100) & ~NAVY

# ---------------------------------------------------------------- calibration
FL, FR = 1054.5, 2233.5                       # frame line centres (cols 1053-1056, 2232-2235)
prof = (gray[1340:1690, 1058:1061] < 128).sum(1)
yt = [float(np.average(np.array(g) + 1340, weights=prof[g])) for g in groups([i for i, v in enumerate(prof) if v >= 3])]
assert len(yt) == 6, yt
yv = [25, 20, 15, 10, 5, 0]
ky, cy = np.polyfit(yt, yv, 1)
res = np.array(yv) - (ky * np.array(yt) + cy)
PXU = -1 / ky
xprof = (gray[1671:1674, 1058:2230] < 128).sum(0)
xt = [float(np.average(np.array(g) + 1058, weights=xprof[g])) for g in groups([i for i, v in enumerate(xprof) if v >= 2])]
assert len(xt) == 8, xt
step = (FR - FL) / 9
CX = [FL + step * (i + 0.5) for i in range(9)]
# category centres should sit midway between the between-category ticks
mid_check = max(abs((xt[i] + xt[i + 1]) / 2 - CX[i + 1]) for i in range(7))
DAYS = [1, 3, 5, 7, 9, 11, 13, 15, 17]
print("value = %.6f*py + %.4f (%.3f px/unit), max resid %.4f; y ticks %s" % (ky, cy, PXU, abs(res).max(), [round(v, 1) for v in yt]))
print("x ticks", [round(v, 1) for v in xt], "category centres", [round(v, 1) for v in CX], "max midpoint offset %.2f px" % mid_check)

# ---------------------------------------------------------------- pass A: navy centroid at centre
pa = {}
for d, x in zip(DAYS, CX):
    xi = int(round(x))
    ys, xs = np.nonzero(NAVY[1350:1680, xi - 3:xi + 4])
    if len(ys) == 0:
        pa[d] = None
        continue
    gs = groups(sorted(set((ys + 1350).tolist())), gap=3)
    g = max(gs, key=len)                         # main navy blob (diamond + line)
    sel = (ys + 1350 >= g[0]) & (ys + 1350 <= g[-1])
    pa[d] = float(np.mean(ys[sel] + 1350))


# ---------------------------------------------------------------- pass B: polyline vertices
def seg_line(x0, x1, ylo, yhi):
    """Fit the navy segment between two categories; only navy groups inside [ylo, yhi] (the band
    spanned by the neighbouring pass-A markers +/- 15 px) are used, then 2 trimmed refits."""
    pts = []
    for x in range(int(x0) + 10, int(x1) - 10):
        ys = np.nonzero(NAVY_LINE[ylo:yhi, x])[0]
        if len(ys):
            for g in groups((ys + ylo).tolist(), gap=2):
                pts.append((x, float(np.mean(g))))
    pts = np.array(pts)
    keep = np.ones(len(pts), bool)
    for _ in range(3):
        a, b = np.polyfit(pts[keep, 0], pts[keep, 1], 1)
        r = np.abs(pts[:, 1] - (a * pts[:, 0] + b))
        keep = r < max(2.5, np.percentile(r, 50))
    a, b = np.polyfit(pts[keep, 0], pts[keep, 1], 1)
    return a, b, int(keep.sum())


known = [pa[d] for d in DAYS]
lines = []
for i in range(8):
    ends = [v for v in (known[i], known[i + 1]) if v is not None]
    if len(ends) < 2:                              # hidden 9 DAB marker: band from the outer neighbours
        ends += [v for v in (known[i - 1] if i > 0 else None, known[i + 2] if i + 2 < 9 else None) if v is not None]
    lines.append(seg_line(CX[i], CX[i + 1], int(min(ends)) - 15, int(max(ends)) + 15))
pb = {}
for i, (d, x) in enumerate(zip(DAYS, CX)):
    v = []
    if i > 0:
        a, b, _ = lines[i - 1]; v.append(a * x + b)
    if i < 8:
        a, b, _ = lines[i]; v.append(a * x + b)
    pb[d] = (float(np.mean(v)), (max(v) - min(v)) if len(v) == 2 else None)


# ---------------------------------------------------------------- error-bar caps (1-7 DAB only)
def caps(x, yc):
    xi = int(round(x))
    band = BLACK[int(yc) - 45:int(yc) + 46, xi - 6:xi + 7]
    rows = [r + int(yc) - 45 for r in range(band.shape[0]) if band[r].sum() >= 7]
    up = [r for r in rows if r < yc - 3]; dn = [r for r in rows if r > yc + 3]
    if not up or not dn:
        return None, None
    ug = groups(up)[0]; dg = groups(dn)[-1]       # outermost cap groups
    return float(np.mean(ug)), float(np.mean(dg))


pts = []
for d, x in zip(DAYS, CX):
    yb, spread = pb[d]
    ya = pa[d] if pa[d] is not None else yb
    up = dn = None
    if d <= 7:
        up, dn = caps(x, ya)
    one_arm = False
    if up is not None:
        au, ad = ya - up, dn - ya
        if max(au, ad) > 1.5 * min(au, ad):      # outer cap belongs to another series: keep the nearer arm
            se, one_arm = min(au, ad) / PXU, True
            if ad > au:
                dn = ya + au
            else:
                up = ya - ad
        else:
            se = (au + ad) / 2 / PXU
    else:
        se = None
    tol = max(abs(ya - yb), 4.0) / PXU
    pts.append(dict(day=d, x=x, ya=ya, yb=yb, hidden=pa[d] is None, val=ky * ya + cy, valb=ky * yb + cy,
                    up=up, dn=dn, se=se, tol=tol, spread=spread, one_arm=one_arm))
    print(" %2d DAB A %s B %.2f -> %.3f / %.3f  caps %s %s SE %s tol %.3f" % (
        d, None if pa[d] is None else round(pa[d], 2), yb, ky * ya + cy, ky * yb + cy, up, dn,
        None if se is None else round(se, 3), tol))

# ---------------------------------------------------------------- CSV
DATASET, SERIES = "LIU16-F2G-EV", "Control"
COLS = ["Fruit", "Time (days)", "Ethylene (µL/kg/h)", "Temp (°C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
BASE = ("EMPTY-VECTOR CONTROL: transgenic Ailsa Craig carrying pBIN-GFP (35S::GFP), not untransformed WT. Greenhouse, "
        "16 h supplemental light at 25 C / 8 h at 16 C; flowers tagged at anthesis; MG = 45 dpa, B = 55 dpa (late for AC). "
        "Fruit ripened ON THE VINE and were picked at each stage (different fruit per stage, destructive). Assay: open "
        "500 mL jars 2 h (wound ethylene), sealed 24 h at 'room temperate' (not stated), 1 mL headspace, HP 5890 GC-FID, "
        "normalised to fruit weight. n and error type NOT stated for Fig 2G (bars shown). Axis label printed "
        "'(hl g-1 Fw hr-1)', read as nl g-1 FW h-1 (hl/g is physically implausible). Curve shape is unusual: already "
        "~19 at 1 DAB, peak at 5 DAB, then a drop to ~9 at 7 DAB and ~3-4 from 9 DAB. Colour: photos only.")
rows = []
for p in pts:
    t = float(p["day"])
    mid = "ECLN-" + hashlib.sha1(f"{DATASET}|{t:g}|{SERIES}".encode()).hexdigest()[:12]
    flag = []
    if p["hidden"]:
        flag.append("Control marker hidden under the L29/L1 markers; value = vertex of the navy line segments "
                    "(intersection estimate, segments disagree by %.2f units)." % (p["spread"] / PXU))
    if p["se"] is None:
        flag.append("Error bar not readable (overlaps transgenic-line bars)." if p["day"] > 7 else "Error bar not readable.")
    else:
        flag.append("Error half-length from the upper whisker only (lower cap coincides with another series' cap)."
                    if p["one_arm"] else "Error half-length = mean of both whiskers (type unstated).")
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT",
        "Time (days)": f"{t:g}",
        "Ethylene (µL/kg/h)": f"{p['val']:.2f}",
        "Temp (°C)": "",
        "Std Dev": "" if p["se"] is None else f"{p['se']:.2f}",
        "Reference": "Liu et al. (2016) — Fig 2G Control (empty vector)",
        "Image Available?": "No",
        "Time Origin": "Days after breaker (on-vine)",
        "Experiment": "Liu 2016 | Ailsa Craig empty-vector control (pBIN-GFP) | on-vine ripening, harvested at each stage; 24 h sealed 500 mL jar at room temp | greenhouse 25/16 C | Fig 2G",
        "Notes": BASE + f" Stage: {p['day']} DAB. Temp blank: greenhouse 25/16 C, assay room temperature unstated. " + " ".join(flag),
        "Hue Angle": "",
        "Dataset ID": DATASET,
        "Measurement ID": mid,
        "Image Match": "None",
        "Image QC": "No calibrated photos; Fig 2D/F photos are dpa stages of other fruit",
        "Image Source": "",
        "Source URL": "https://doi.org/10.1038/srep31806",
        "Figure": "Fig 2G",
        "Original value": f"{p['val']:.3f}",
        "Original units": "Ethylene content (hl g-1 Fw hr-1) [as printed; read as nl g-1 FW h-1]",
        "Conversion": "x1 (nl g-1 FW h-1 = µL kg-1 h-1), assuming 'hl' is a typo for nl",
        "Error type": "not stated (bars shown), n not stated",
        "n": "",
        "Colour metric": "",
        "Colour value": "",
        "Extraction method": ("colour-mask centroid (navy) on PDF-embedded raster; line-vertex check" if not p["hidden"]
                              else "Line-vertex intersection of navy segments (marker hidden)"),
        "Extraction tolerance": f"{p['tol']:.2f}",
        "Lab group": "Hao Yu-Jin lab, Shandong Agricultural University",
        "Applicability": "Support (weak) - empty-vector transgenic control, on-vine 1-17 DAB (9 points), 24 h sealed assay, n/error unstated, atypical shape (high at 1 DAB, sharp drop at 7 DAB)",
    })
with open(CSV_OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader(); w.writerows(rows)
print("wrote", CSV_OUT, len(rows))

# ---------------------------------------------------------------- overlay
X0, Y0, X1, Y1 = 940, 1300, 2475, 1761
S = 0.8
ov = cv2.resize(img[Y0:Y1, X0:X1].copy(), None, fx=S, fy=S, interpolation=cv2.INTER_AREA)
ov = cv2.resize(ov, None, fx=1.0, fy=1.0)
P = lambda x, y: (int(round((x - X0) * S)), int(round((y - Y0) * S)))
for py in yt:
    cv2.line(ov, P(1035, py), P(1050, py), (255, 0, 255), 2)
for px in CX:
    cv2.line(ov, P(px, 1690), P(px, 1700), (255, 0, 255), 2)
for i, (a, b, n) in enumerate(lines):
    cv2.line(ov, P(CX[i], a * CX[i] + b), P(CX[i + 1], a * CX[i + 1] + b), (0, 200, 0), 1)
for p in pts:
    c = (0, 140, 255) if p["hidden"] else (0, 0, 255)
    cv2.circle(ov, P(p["x"], p["ya"]), 7, c, 2)
    if p["se"] is not None:
        cv2.line(ov, P(p["x"] + 14, p["up"]), P(p["x"] + 14, p["dn"]), (0, 140, 255), 2)
    cv2.putText(ov, "%.2f" % p["val"], P(p["x"] - 25, p["ya"] - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, c, 1, cv2.LINE_AA)
cv2.putText(ov, "red = control (navy centroid), orange circle = hidden marker (line vertex), green = fitted navy segments, orange bar = error read",
            (6, ov.shape[0] - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 255), 1, cv2.LINE_AA)
cv2.imwrite(str(PNG_OUT), ov)
print("wrote", PNG_OUT)
