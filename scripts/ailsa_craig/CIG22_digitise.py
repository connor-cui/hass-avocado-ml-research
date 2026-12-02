"""Digitise Cigliano et al. (2022) Hortic Res 9:uhab042, Fig 2: 'Ailsa Craig' (AC, orange) series.
  * Fig 2d  ethylene production (nL g-1 h-1) vs fruit stage MG, B, B+2, B+4, B+6, B+8, Ph 10, Ph 30
  * Fig 2a  colour index (CIELAB-derived CI) bars at B, B+2, B+4, B+8, Ph 10, Ph 20 (AC ND at Ph 60/150)

Input : data/experimental/ailsa_craig/source_figures/CIG22/uhab042f2.jpg (683x385 px, NCBI CDN; the
        only open copy reachable - PMC PDF/supplement are behind a proof-of-work page and OUP behind
        a Cloudflare challenge, neither bypassed).
Output: data/experimental/ailsa_craig/digitised/CIG22.csv, CIG22_overlay.png

Method
  Fig 2d  y axis: 10 tick marks (0..18 by 2) found automatically left of the axis line (x=370) plus
          the x-axis line row; least-squares linear fit.  x axis: category ticks found on the axis
          line; category centre = midpoint between neighbouring ticks.
          Marker centres (the markers are tiny and merge with the 3 px orange line):
            pass A = intersection of straight-line fits to the orange-line centroid in each segment
                     (columns >= 4 px away from a vertex), averaged left/right at the category x;
            pass B = orange-weighted centroid in a 3-column window at the category x.
          Final = pass A (pass B is biased towards the line at sharp apexes); tolerance =
          max(|A-B|, half the marker height ~2 px) in data units.
          SD bars: grey whisker run traced up/down the category column; half-length =
          (bottom cap - top cap)/2.
  Fig 2a  y axis: light-grey gridlines (55, 45, ..., -15) detected as rows; linear fit.
          Bar ends = first/last row where >= 50 % of the orange bar width is orange;
          SD = upper (or, for the negative B bar, lower) whisker cap distance from the bar end.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import hashlib
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
SRC = ROOT / "data/experimental/ailsa_craig/source_figures/CIG22/uhab042f2.jpg"
OUT_DIR = ROOT / "data/experimental/ailsa_craig/digitised"
CSV_OUT = OUT_DIR / "CIG22.csv"
PNG_OUT = OUT_DIR / "CIG22_overlay.png"

img = cv2.imread(str(SRC))
assert img is not None and img.shape[:2] == (385, 683), img.shape
B, G, R = [img[:, :, i].astype(float) for i in range(3)]
gray = img.mean(axis=2)
orange = np.clip((R - B - 20) / 50.0, 0, 1) * np.clip((255 - G) / 80.0, 0, 1)   # orangeness 0..1
sat = img.max(axis=2).astype(float) - img.min(axis=2).astype(float)
greyish = (gray < 222) & (sat < 35)                                 # light-grey error bars / axes


def groups(idx, gap=1):
    out, cur = [], [idx[0]]
    for v in idx[1:]:
        if v - cur[-1] <= gap:
            cur.append(v)
        else:
            out.append(cur); cur = [v]
    out.append(cur)
    return out


# ============================================================ Fig 2d ethylene
AXX, AXY = 370, 356                                   # y-axis column, x-axis row
tick_rows = [y for y in range(195, 352) if (gray[y, AXX - 3:AXX] < 170).sum() >= 2]
yt = [float(np.mean(g)) for g in groups(tick_rows)]
assert len(yt) == 9, yt                               # 18 .. 2  (0 = axis row)
yt_val = list(range(18, 0, -2))
cal_px = yt + [float(AXY)]
cal_val = yt_val + [0]
kyd, cyd = np.polyfit(cal_px, cal_val, 1)
resd = np.array(cal_val) - (kyd * np.array(cal_px) + cyd)
PXD = -1 / kyd


def eth(py):
    return kyd * py + cyd


xt = [x for x in range(AXX + 5, 650) if gray[358, x] < 170]
xt = [float(np.mean(g)) for g in groups(xt)]
assert len(xt) == 8, xt
edges = [float(AXX)] + xt
STAGES_D = ["MG", "B", "B+2", "B+4", "B+6", "B+8", "Ph 10", "Ph 30"]
xc = [(edges[i] + edges[i + 1]) / 2 for i in range(8)]


def col_centroid(x, y0=200, y1=355):
    w = orange[y0:y1, x]
    if w.sum() < 0.8:
        return None
    ys = np.arange(y0, y1)
    # restrict to the main orange run (largest weight cluster)
    peak = ys[np.argmax(w)]
    sel = np.abs(ys - peak) <= 4
    return float((ys[sel] * w[sel]).sum() / w[sel].sum())


seg_fit = []
for i in range(7):
    xs = [x for x in range(int(np.ceil(xc[i] + 4)), int(np.floor(xc[i + 1] - 4)) + 1)]
    pts = [(x, col_centroid(x)) for x in xs]
    pts = [(x, y) for x, y in pts if y is not None]
    p = np.polyfit([a for a, _ in pts], [b for _, b in pts], 1)
    seg_fit.append(p)

eth_res = []
for i, (st, x) in enumerate(zip(STAGES_D, xc)):
    est = []
    if i > 0:
        est.append(np.polyval(seg_fit[i - 1], x))
    if i < 7:
        est.append(np.polyval(seg_fit[i], x))
    ya = float(np.mean(est))
    # pass B: weighted centroid in 3 columns around the category centre
    ws, ys_ = 0.0, 0.0
    for cx in (int(round(x)) - 1, int(round(x)), int(round(x)) + 1):
        c = col_centroid(cx)
        if c is not None:
            w = orange[int(c) - 4:int(c) + 5, cx].sum()
            ws += w; ys_ += c * w
    yb = ys_ / ws if ws else ya
    # SD whiskers: trace greyish pixels in the category column outward from the marker
    cx = int(round(x))
    colg = greyish[:, cx - 1:cx + 2].any(axis=1) | (orange[:, cx - 1:cx + 2].max(axis=1) > 0.3)
    top = bot = None
    y = int(round(ya)); gap = 0; last = y
    while y > 195:
        y -= 1
        if colg[y]:
            last = y; gap = 0
        else:
            gap += 1
            if gap > 2:
                break
    top = last
    y = int(round(ya)); gap = 0; last = y
    while y < AXY - 1:
        y += 1
        if colg[y]:
            last = y; gap = 0
        else:
            gap += 1
            if gap > 2:
                break
    bot = last
    eth_res.append(dict(stage=st, x=x, ya=ya, yb=yb, top=top, bot=bot))

# ============================================================ Fig 2a colour index
grid_rows = []
for y in range(5, 180):
    seg = img[y, 40:240].astype(float)
    light = ((seg.mean(axis=1) > 200) & (seg.mean(axis=1) < 245) &
             (seg.max(axis=1) - seg.min(axis=1) < 20)).sum()
    if light > 60:
        grid_rows.append(y)
gr = [float(np.mean(g)) for g in groups(grid_rows)]
print("panel a gridline rows:", [round(v, 1) for v in gr])
GRID_VAL = [55, 45, 35, 25, 15, 5, 0, -5, -15]          # row ~138 = zero baseline
assert len(gr) == 9, gr
kya, cya = np.polyfit(gr, GRID_VAL, 1)
resa = np.array(GRID_VAL) - (kya * np.array(gr) + cya)
PXA = -1 / kya
y0a = -cya / kya                                       # row of CI = 0


def ci(py):
    return kya * py + cya


# orange bars: columns with strong orange in rows 10-170 of panel a
ocol = [x for x in range(30, 250) if (orange[10:170, x] > 0.6).sum() >= 3]
bars = [g for g in groups(ocol) if len(g) >= 4]
STAGES_A = ["B", "B+2", "B+4", "B+8", "Ph 10", "Ph 20"]
assert len(bars) == 6, [(g[0], g[-1]) for g in bars]
col_res = []
for st, g in zip(STAGES_A, bars):
    x0, x1 = g[0] + 1, g[-1] - 1                        # trim antialiased edges
    frac = (orange[5:175, x0:x1 + 1] > 0.5).mean(axis=1)
    rows = np.where(frac >= 0.5)[0] + 5
    top, bot = rows.min(), rows.max()
    negative = abs(top - y0a) < abs(bot - y0a) and bot > y0a + 3
    end = (bot + 0.5) if negative else (top - 0.5)        # outer bar edge
    cxb = int(round((x0 + x1) / 2))
    # whisker beyond the bar end
    d = 1 if negative else -1
    y = int(end + d * 0.5); last = None; gap = 0
    while 3 < y < 178:
        if (gray[y, cxb - 1:cxb + 2] < 170).any():
            last = y; gap = 0
        else:
            gap += 1
            if gap > 2:
                break
        y += d
    sd_px = abs(last - end) if last is not None else None
    col_res.append(dict(stage=st, x0=x0, x1=x1, end=end, neg=negative, cap=last,
                        val=ci(end), sd=None if sd_px is None else sd_px / PXA))

# ============================================================ report
print("Fig 2d y fit: v = %.6f*py + %.4f (%.3f px/unit), max resid %.3f; ticks %s" %
      (kyd, cyd, PXD, np.abs(resd).max(), [round(v, 1) for v in yt]))
print("Fig 2d x ticks:", [round(v, 1) for v in xt], "centres", [round(v, 1) for v in xc])
for r in eth_res:
    print("%-6s x=%.1f A y=%.2f (%.3f)  B y=%.2f (%.3f)  bar %s-%s" % (
        r['stage'], r['x'], r['ya'], eth(r['ya']), r['yb'], eth(r['yb']), r['top'], r['bot']))
print("Fig 2a fit: v = %.5f*py + %.3f (%.3f px/unit), max resid %.3f, zero row %.1f" %
      (kya, cya, PXA, np.abs(resa).max(), y0a))
for r in col_res:
    print(r)

# ============================================================ CSV
DATASET = "CIG22-F2D-AC"
SERIES = "AC"
COLS = ["Fruit", "Time (days)", "Ethylene (\u00b5L/kg/h)", "Temp (\u00b0C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
DAYS = {"MG": None, "B": 0, "B+2": 2, "B+4": 4, "B+6": 6, "B+8": 8, "Ph 10": None, "Ph 30": None}
CI = {r['stage']: r for r in col_res}

BASE = ("'Ailsa Craig' (comparator for the long shelf-life landrace Lucariello) grown in a controlled environment "
        "at 25 C, 16 h light; fruit harvested at each ripening stage per Shinozaki et al. 2018 (on-vine ripening, "
        "different fruit per stage, destructive). Ph = post-harvest: days after harvest; harvest stage and storage "
        "conditions for AC Ph fruit not stated (LUC fruit were harvested red ripe = B+8 and kept in a non-refrigerated "
        "warehouse). Assay: each fruit sealed 17 h in a gas-tight 100 mL jar (long accumulation; headspace ethylene can "
        "build up), 1 mL headspace, GC-FID (PerkinElmer Clarus 580); assay temperature not stated. 5 fruits per stage; "
        "legend mean +/- SD, n >= 5. Colour index (CR-400, CI = 2000a*/[L*(a*2+b*2)^0.5]) on 5 fruits per stage, "
        "not stated to be the same fruit as ethylene. Values from a 683x385 px raster (only open copy).")

rows = []
for r in eth_res:
    st = r['stage']
    d = DAYS[st]
    val = eth(r['ya'])
    valb = eth(r['yb'])
    tol = max(abs(val - valb), 2.0 / PXD)
    hidden_bar = st in ("MG", "Ph 30")
    sd = None if hidden_bar else (r['bot'] - r['top']) / 2 / PXD
    note = BASE + " Stage: %s." % st
    if st == "MG":
        note += " MG days before breaker not given (Time blank)."
    if st.startswith("Ph"):
        k = int(st.split()[1])
        note += (" Time blank: %d d post-harvest; if AC were harvested red ripe at B+8 like LUC this would be ~B+%d "
                 "(assumption, not stated for AC); detached, storage temperature unstated." % (k, 8 + k))
    if hidden_bar:
        note += " Marker on/near the x axis; SD bar not resolvable (inside marker)."
    if st == "MG":
        note += " Marker sits on the x axis (value ~0)."
    c = CI.get(st)
    if c is not None:
        note += " Colour index at this stage %.1f +/- %.1f (SD, Fig 2a)." % (c['val'], c['sd'])
    if st == "Ph 30":
        note += " Fig 2a has CI %.1f at Ph 20 (no ethylene at Ph 20); AC colour ND at Ph 60/150 (fruit deteriorated ~40 d after harvest)." % CI["Ph 20"]['val']
    t = "" if d is None else f"{d:g}"
    key = f"{d:g}" if d is not None else st
    mid = "ECLN-" + hashlib.sha1(f"{DATASET}|{key}|{SERIES}".encode()).hexdigest()[:12]
    v_out = max(val, 0.0)
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT",
        "Time (days)": t,
        "Ethylene (\u00b5L/kg/h)": f"{v_out:.2f}",
        "Temp (\u00b0C)": "" if st.startswith("Ph") else "25",
        "Std Dev": "" if sd is None else f"{sd:.2f}",
        "Reference": "Cigliano et al. (2022) - Fig 2d AC",
        "Image Available?": "No",
        "Time Origin": "Days after breaker (on-vine)",
        "Experiment": "Cigliano 2022 | Ailsa Craig WT | on-plant ripening (25 C growth chamber) + post-harvest | assay temp not stated, 17 h jar | Fig 2d",
        "Notes": note + (" Temp column = growth-chamber temperature during on-vine ripening, not the assay temperature." if not st.startswith("Ph") else ""),
        "Hue Angle": "",
        "Dataset ID": DATASET,
        "Measurement ID": mid,
        "Image Match": "None",
        "Image QC": "No AC fruit photos analysed (Fig 1 shows LUC only)",
        "Image Source": "",
        "Source URL": "https://doi.org/10.1093/hr/uhab042",
        "Figure": "Fig 2d" + (" (+ Fig 2a colour index)" if c is not None else ""),
        "Original value": f"{val:.3f}",
        "Original units": "Ethylene (nL g-1 h-1)",
        "Conversion": "x1 (nL g-1 h-1 = uL kg-1 h-1)",
        "Error type": "SD, n>=5" + (" (bar not resolvable at this point)" if sd is None else ""),
        "n": ">=5",
        "Colour metric": "" if c is None else "colour index (CI = 2000a*/[L*(a*2+b*2)^0.5], CIELAB, CR-400)",
        "Colour value": "" if c is None else f"{c['val']:.1f}",
        "Extraction method": "Manual pixel digitisation: orange-line segment-fit intersection at category centre (pass A) vs orange centroid (pass B); SD from whisker tracing",
        "Extraction tolerance": f"{tol:.2f}",
        "Lab group": "Conicella / Frusciante / Aversano groups, CNR-IBBR and University of Naples Federico II, Portici (with Sequentia Biotech)",
        "Applicability": ("Support (stage series) - on-vine stages in a constant 25 C growth chamber, 17 h sealed-jar assay, "
                          "SD n>=5; Ph points detached with unknown storage temperature and harvest stage; shape check aligned at breaker"),
    })

OUT_DIR.mkdir(parents=True, exist_ok=True)
with open(CSV_OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
print("wrote", CSV_OUT, len(rows), "rows")
for rr in rows:
    print(rr["Time (days)"] or "-", rr["Ethylene (\u00b5L/kg/h)"], rr["Std Dev"], rr["Colour value"], rr["Extraction tolerance"])

# ============================================================ overlay
S = 3
ov = cv2.resize(img, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
for py in cal_px:
    cv2.line(ov, (AXX * S - 14, int(py * S)), (AXX * S, int(py * S)), (255, 0, 255), 1)
for px in edges:
    cv2.line(ov, (int(px * S), AXY * S + 4), (int(px * S), AXY * S + 16), (255, 0, 255), 1)
for r in eth_res:
    cx, cy = r['x'] * S, r['ya'] * S
    cv2.drawMarker(ov, (int(cx), int(cy)), (0, 0, 255), cv2.MARKER_CROSS, 14, 2)
    cv2.drawMarker(ov, (int(cx), int(r['yb'] * S)), (0, 160, 0), cv2.MARKER_TILTED_CROSS, 10, 1)
    if r['stage'] not in ("MG", "Ph 30"):
        x = int(cx) + 8
        cv2.line(ov, (x, int(r['top'] * S)), (x, int(r['bot'] * S)), (0, 140, 255), 2)
    cv2.putText(ov, "%.2f" % eth(r['ya']), (int(cx) + 10, int(cy) - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 200), 1, cv2.LINE_AA)
for py in gr:
    cv2.line(ov, (28 * S, int(py * S)), (36 * S, int(py * S)), (255, 0, 255), 1)
for c in col_res:
    xm = int((c['x0'] + c['x1']) / 2 * S)
    cv2.line(ov, (c['x0'] * S - 6, int(c['end'] * S)), (c['x1'] * S + 6, int(c['end'] * S)), (0, 0, 255), 2)
    if c['cap'] is not None:
        cv2.line(ov, (xm - 8, int(c['cap'] * S)), (xm + 8, int(c['cap'] * S)), (0, 140, 255), 2)
    cv2.putText(ov, "%.1f" % c['val'], (c['x0'] * S - 10, int(c['end'] * S) + (28 if c['neg'] else -8)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 200), 1, cv2.LINE_AA)
cv2.putText(ov, "red = extracted AC value (pass A), green x = pass B, orange = SD bar extent / cap, magenta = calibration",
            (10, ov.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(PNG_OUT), ov)
print("wrote", PNG_OUT)
