"""Digitise Chen Y et al. (2024) Hortic Res 11:uhae199, Fig 1f: ethylene of 'Ailsa Craig' fruit harvested at
30, 20 or 15 days post anthesis (30H black, 20H red, 15H blue; 7H green = N.D.) and ripened on a lab bench,
at BR, BR+5, BR+10, BR+15 (days after the fruit reached breaker off the vine).

Input : data/experimental/ailsa_craig/source_figures/CHY24/uhae199f1.jpg (667x456, NCBI CDN; panel f ~210x120 px)
Output: data/experimental/ailsa_craig/digitised/CHY24.csv, CHY24_overlay.png

Method
  * y axis: tick marks left of the axis line (0..14 by 2) found automatically; linear fit.
  * bars: colour masks (black / red / blue) restricted to columns whose colour reaches the x axis;
    bar top pass A = sub-pixel half-max crossing of the colour score averaged over the inner columns;
    pass B = first row with >= 50 % of inner columns coloured (row - 0.5).  Tolerance = max(|A-B|, 1 px).
  * error bars (grey, upper arm above the bar): topmost contiguous grey row in the bar-centre column;
    half-length = cap - bar top.  Error type: legend gives "means +/- SE (n >= 6)" after panel h; Methods:
    >= 3 biological replicates of >= 3 fruits per closed container (recorded as SE, n >= 3 bio reps).
  * Fig 1d (anthesis-to-breaker time of the same harvest classes) is also read (bar tops) so the
    harvest-to-breaker interval can be stated in Notes.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import hashlib
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
SRC = ROOT / "data/experimental/ailsa_craig/source_figures/CHY24/uhae199f1.jpg"
OUT_DIR = ROOT / "data/experimental/ailsa_craig/digitised"
CSV_OUT = OUT_DIR / "CHY24.csv"
PNG_OUT = OUT_DIR / "CHY24_overlay.png"

img = cv2.imread(str(SRC))
assert img is not None and img.shape[:2] == (456, 667), img.shape
B, G, R = [img[:, :, i].astype(float) for i in range(3)]
gray = img.mean(axis=2)
sat = img.max(axis=2).astype(float) - img.min(axis=2).astype(float)
score = {
    "30H": np.clip((90 - gray) / 50, 0, 1) * (sat < 50),
    "20H": np.clip((R - np.maximum(G, B) - 50) / 60, 0, 1),
    "15H": np.clip((B - R - 50) / 60, 0, 1),
}


def groups(idx, gap=1):
    out, cur = [], [idx[0]]
    for v in idx[1:]:
        if v - cur[-1] <= gap:
            cur.append(v)
        else:
            out.append(cur); cur = [v]
    out.append(cur)
    return out


def axis_and_ticks(x_lo, x_hi, y_lo, y_hi):
    AXX = max(range(x_lo, x_hi), key=lambda x: (gray[y_lo:y_hi, x] < 185).sum())   # light-grey axis line
    rows = [y for y in range(y_lo, y_hi + 6) if (gray[y, AXX + 3:AXX + 60] < 120).mean() > 0.8]
    AXY = float(np.mean(rows))
    # ticks: the column next to the axis is dark (<125) only at tick rows
    tr = [y for y in range(y_lo - 5, int(rows[0]) + 2) if (gray[y, AXX - 2:AXX + 1] < 125).any()]
    return AXX, rows, AXY, [float(np.mean(g_)) for g_ in groups(tr)]


# ------------------------------------------------------------ panel f
AXX, axrows, AXY, yt = axis_and_ticks(450, 462, 185, 286)
print("f: axis col", AXX, "axis rows", axrows, "ticks", yt)
assert len(yt) == 8, yt                                  # 14 .. 0 (0 tick on the axis row)
yv = [14, 12, 10, 8, 6, 4, 2, 0]
ky, cy = np.polyfit(yt, yv, 1)
yres = np.array(yv) - (ky * np.array(yt) + cy)
PXU = -1 / ky


def val(py):
    return ky * py + cy


STAGES = ["BR", "BR+5", "BR+10", "BR+15"]
res = []
for ser in ("30H", "20H", "15H"):
    s = score[ser]
    base = int(axrows[0]) - 2
    cols = [x for x in range(AXX + 3, 667) if s[base, x] > 0.5 and s[base - 3, x] > 0.5]
    bars = [g_ for g_ in groups(cols) if len(g_) >= 4]
    assert len(bars) == 4, (ser, [(g_[0], g_[-1]) for g_ in bars])
    for st, g_ in zip(STAGES, bars):
        L, Rr = g_[0] + 1, g_[-1] - 1
        ys = np.arange(150, base + 1)
        prof = s[150:base + 1, L:Rr + 1].mean(axis=1)
        inside = np.median(prof[-4:])
        # scan upward from the axis while the bar colour persists (bar must be contiguous with the axis)
        k = len(prof) - 1
        while k > 0 and prof[k - 1] > inside / 2:
            k -= 1
        p0, p1 = prof[k - 1], prof[k]                 # p0 below half (outside), p1 above (inside)
        ya = ys[k - 1] + (inside / 2 - p0) / (p1 - p0)
        frac = (s[150:base + 1, L:Rr + 1] > 0.5).mean(axis=1)
        kb = len(frac) - 1
        while kb > 0 and frac[kb - 1] >= 0.5:
            kb -= 1
        yb = ys[kb] - 0.5
        xc = int(round((L + Rr) / 2))
        top = None; gap = 0; y = int(np.floor(ya)) - 1
        while y > 150:
            if ((gray[y, xc - 1:xc + 2] < 225) & (sat[y, xc - 1:xc + 2] < 45)).any():
                top = y; gap = 0
            else:
                gap += 1
                if gap > 2:
                    break
            y -= 1
        res.append(dict(series=ser, stage=st, day=STAGES.index(st) * 5, L=L, R=Rr, xc=xc, ya=ya, yb=yb, top=top))

print("f fit v=%.5f*py+%.3f (%.2f px/unit) max resid %.3f" % (ky, cy, PXU, abs(yres).max()))
for r in res:
    r['err'] = None if r['top'] is None else (r['ya'] - r['top']) / PXU
    print(r['series'], r['stage'], "cols %d-%d A %.2f->%.3f B %.2f->%.3f cap %s err %s" % (
        r['L'], r['R'], r['ya'], val(r['ya']), r['yb'], val(r['yb']), r['top'], None if r['err'] is None else round(r['err'], 2)))

# ------------------------------------------------------------ panel d (anthesis -> breaker, days)
dAXX, daxrows, dAXY, dyt = axis_and_ticks(30, 45, 185, 290)
print("d: axis col", dAXX, "axis rows", daxrows, "ticks", dyt)
d_info = {}
if len(dyt) >= 4:
    nt = len(dyt)
    dyv = [10 * (nt - 1 - i) for i in range(nt)]          # 0,10,20,30,40 (top->bottom reversed)
    kd, cd = np.polyfit(dyt, dyv, 1)
    dres = np.array(dyv) - (kd * np.array(dyt) + cd)
    print("d fit v=%.4f*py+%.3f max resid %.3f" % (kd, cd, abs(dres).max()))
    dscore = {"30H": score["30H"], "20H": score["20H"], "15H": score["15H"]}
    for ser in ("30H", "20H", "15H"):
        s = dscore[ser]
        base = int(daxrows[0]) - 2
        cols = [x for x in range(dAXX + 3, 230) if s[base, x] > 0.5 and s[base - 3, x] > 0.5]
        bars = [g_ for g_ in groups(cols) if len(g_) >= 4]
        if not bars:
            continue
        g_ = bars[0]
        L, Rr = g_[0] + 1, g_[-1] - 1
        frac = (s[150:base + 1, L:Rr + 1] > 0.5).mean(axis=1)
        kb = len(frac) - 1
        while kb > 0 and frac[kb - 1] >= 0.5:        # upward scan from the axis (photos above panel d are black)
            kb -= 1
        yb = 150 + kb - 0.5
        d_info[ser] = kd * yb + cd
print("Fig 1d anthesis-to-breaker (d):", {k: round(v, 1) for k, v in d_info.items()})
HARV = {"30H": 30, "20H": 20, "15H": 15}

# ------------------------------------------------------------ CSV
COLS = ["Fruit", "Time (days)", "Ethylene (\u00b5L/kg/h)", "Temp (\u00b0C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
BASE = ("AC (seed from Klee/Tieman lab, Univ. Florida, or TGRC); BTI greenhouse, 16 h 26-29 C / 8 h 15-18 C; flowers "
        "tagged at anthesis. Fruits harvested at %d DPA (%s) and left on the same lab bench (room temperature, no "
        "value) to ripen off the vine; stages BR..BR+15 = days after these detached fruits reached breaker. Fig 1d: "
        "anthesis-to-breaker ~%s d, i.e. breaker ~%s d after harvest (read from Fig 1d). Ethylene: >= 3 fruits held "
        "together in one closed container = 1 biological replicate, >= 3 replicates; incubation time, container volume "
        "and temperature not reported ('as previously described'); GC not stated. Legend (after panel h): means +/- SE, "
        "n >= 6. 7H fruits: ethylene N.D. at all stages (not plotted as values).")
rows = []
for r in res:
    ser = r['series']
    vA, vB = val(r['ya']), val(r['yb'])
    tol = max(abs(vA - vB), 1.0 / PXU)
    a2b = d_info.get(ser)
    note = BASE % (HARV[ser], ser, "n/a" if a2b is None else "%.1f" % a2b, "n/a" if a2b is None else "%.1f" % (a2b - HARV[ser]))
    note += " Stage: %s." % r['stage']
    if ser != "30H":
        note += " Early-harvest treatment arm (WT genotype): fruit picked at %d DPA, far below normal MG; reduced/delayed ethylene vs 30H." % HARV[ser]
    if r['err'] is None:
        note += " Error bar not readable."
    ds = f"CHY24-F1F-{ser}"
    mid = "ECLN-" + hashlib.sha1(f"{ds}|{r['day']:g}|{ser}".encode()).hexdigest()[:12]
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT",
        "Time (days)": f"{r['day']:g}",
        "Ethylene (\u00b5L/kg/h)": f"{max(vA, 0):.2f}",
        "Temp (\u00b0C)": "",
        "Std Dev": "" if r['err'] is None else f"{r['err']:.2f}",
        "Reference": f"Chen et al. (2024) - Fig 1f AC {ser}",
        "Image Available?": "No",
        "Time Origin": f"Days after breaker, detached (harvested at {HARV[ser]} DPA, ripened on a lab bench)",
        "Experiment": f"Chen 2024 | Ailsa Craig WT | harvested {HARV[ser]} DPA, bench-ripened | room temp (no value) | Fig 1f",
        "Notes": note,
        "Hue Angle": "",
        "Dataset ID": ds,
        "Measurement ID": mid,
        "Image Match": "None",
        "Image QC": "Fig 1a photos are at 42 d on the bench, not at these stages; not analysed",
        "Image Source": "",
        "Source URL": "https://doi.org/10.1093/hr/uhae199",
        "Figure": "Fig 1f",
        "Original value": f"{vA:.3f}",
        "Original units": "Ethylene (nl g-1 h-1)",
        "Conversion": "x1 (nl g-1 h-1 = uL kg-1 h-1)",
        "Error type": "SE (legend, n >= 6; Methods >= 3 biological replicates of >= 3 pooled fruits)" + ("" if r['err'] is not None else "; bar not readable"),
        "n": ">=3 biological replicates (>=3 fruits each)",
        "Colour metric": "",
        "Colour value": "",
        "Extraction method": "Manual pixel digitisation: colour-mask bar top (sub-pixel half-max, pass A) vs first >=50 % row (pass B); upper whisker cap",
        "Extraction tolerance": f"{tol:.2f}",
        "Lab group": "Giovannoni lab, Boyce Thompson Institute / USDA-ARS, Cornell",
        "Applicability": (("Support - detached (30 DPA immature-green harvest) bench-ripened AC, 4 stage points after breaker "
                           "with SE; bench temperature, assay incubation and harvest-to-breaker days only approximate")
                          if ser == "30H" else
                          ("Support (treatment arm, flag) - WT AC harvested very early (%d DPA) and bench-ripened; "
                           "abnormal maturity, reduced ethylene; test of initial-state extremes only" % HARV[ser])),
    })
with open(CSV_OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
print("wrote", CSV_OUT, len(rows))
for rr in rows:
    print(rr["Dataset ID"], rr["Time (days)"], rr["Ethylene (\u00b5L/kg/h)"], rr["Std Dev"], rr["Extraction tolerance"])

# ------------------------------------------------------------ overlay
S = 5
x0, y0, x1, y1 = 425, 170, 667, 300
ov = cv2.resize(img[y0:y1, x0:x1], None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)


def P(x, y):
    return (int(round((x - x0) * S)), int(round((y - y0) * S)))


for py in yt:
    cv2.line(ov, P(AXX - 6, py), P(AXX, py), (255, 0, 255), 2)
COLR = {"30H": (0, 200, 255), "20H": (0, 255, 0), "15H": (255, 0, 255)}
for r in res:
    cv2.line(ov, P(r['L'] - 1, r['ya']), P(r['R'] + 1, r['ya']), COLR[r['series']], 2)
    cv2.drawMarker(ov, P(r['xc'], r['yb']), (0, 0, 0), cv2.MARKER_TILTED_CROSS, 10, 1)
    if r['top'] is not None:
        cv2.line(ov, P(r['xc'] + 2, r['top']), P(r['xc'] + 2, r['ya']), (0, 140, 255), 2)
    cv2.putText(ov, "%.1f" % val(r['ya']), (P(r['L'], r['ya'])[0] - 4, P(r['L'], r['ya'])[1] - 6),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 200), 1, cv2.LINE_AA)
cv2.putText(ov, "bar tops: yellow=30H green=20H magenta=15H; black x = pass B; orange = SE upper arm", (6, ov.shape[0] - 8),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(PNG_OUT), ov)
print("wrote", PNG_OUT)
