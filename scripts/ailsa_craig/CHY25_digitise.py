"""Digitise Chen Y et al. (2025) PNAS 122:e2405894122: every wild-type Ailsa Craig (WT) fruit ethylene series.
  F2D  : Fig 2D, WT (black circles, dashed line) vs SlERF.D6 CRISPR lines; 33,35,37,39,42,45,50,60 DPA
  F3D  : Fig 3D, WT (black bars) vs SlERF.D6-OE lines; 33,35,38,45 DPA
  S18D : SI Appendix Fig S18d, WT (black bars) vs SlDEAR2 CRISPR lines; BR, B+3, B+7
  S20D : SI Appendix Fig S20d, WT (black bars) vs SlTCP12 CRISPR lines; 32,35,37,39,41,45,50 DPA
Units on all axes: nl g-1 h-1 (= uL kg-1 h-1).

Inputs (data/experimental/ailsa_craig/source_figures/CHY25/):
  CHY25_Fig2_articlePDF_obj85.png  - Fig 2 raster extracted from the PMC OA article PDF (1887x2458; the
                                     OA JPEG is only 754x982)
  pnas.2405894122fig03.jpg         - Fig 3 (4205x2984, PMC OA)
  CHY25_SIFigS18_sappPDF_obj96.png / CHY25_SIFigS20_sappPDF_obj102.png - rasters extracted from the SI PDF
Output: digitised/CHY25.csv, CHY25_overlay.png

Method
  * y axes: tick marks left of the axis line found automatically; linear fit with the printed values.
  * F2D: x = category tick marks below the axis; WT marker centre pass A = row of maximum width of the
    black (unsaturated) blob around a seed; pass B = intersection of straight-line fits to the black dashed
    WT line on the adjacent segments.  Where coloured mutant markers cover the WT marker (42, 50, 60 DPA)
    pass A uses only black pixels and is checked against pass B.  SE: black whisker caps (vertical trace).
  * bar panels: WT bars = black column groups contiguous with the x axis (other genotypes coloured/grey);
    bar top pass A = sub-pixel half-max of the darkness profile over the inner columns, pass B = first row
    with >= 50 % black (row - 0.5).  Error bar = black whisker above the bar (upper arm).
  Tolerance = max(|A-B|, 1 px, tick-fit residual).
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import hashlib
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
SD = ROOT / "data/experimental/ailsa_craig/source_figures/CHY25"
OUT_DIR = ROOT / "data/experimental/ailsa_craig/digitised"
CSV_OUT = OUT_DIR / "CHY25.csv"
PNG_OUT = OUT_DIR / "CHY25_overlay.png"


def groups(idx, gap=1):
    out, cur = [], [idx[0]]
    for v in idx[1:]:
        if v - cur[-1] <= gap:
            cur.append(v)
        else:
            out.append(cur); cur = [v]
    out.append(cur)
    return out


class Panel:
    def __init__(self, fname, xr, yr, tick_vals):
        self.img = cv2.imread(str(SD / fname))
        assert self.img is not None, fname
        self.g = self.img.mean(axis=2)
        self.sat = self.img.max(axis=2).astype(float) - self.img.min(axis=2).astype(float)
        self.black = (self.g < 90) & (self.sat < 60)
        x0, x1 = xr; y0, y1 = yr
        g = self.g
        self.AXX = max(range(x0, x1), key=lambda x: (g[y0:y1, x] < 120).sum())
        self.AXY = max(range(y0, y1), key=lambda y: (g[y, self.AXX:self.AXX + 300] < 120).sum())
        tr = [y for y in range(y0, y1) if (g[y, self.AXX - 14:self.AXX - 1] < 120).sum() >= 3]
        self.yt = [float(np.mean(t)) for t in groups(tr, gap=3)]
        assert len(self.yt) == len(tick_vals), (fname, self.yt)
        self.ky, self.cy = np.polyfit(self.yt, tick_vals, 1)
        self.res = float(np.abs(np.array(tick_vals) - (self.ky * np.array(self.yt) + self.cy)).max())
        self.pxu = -1 / self.ky

    def val(self, py):
        return self.ky * py + self.cy


def bars_wt(p, n_expected, xmax=None):
    # top edge of the (possibly thick) x-axis line, then the first row above it
    xmax = xmax or p.img.shape[1]
    at = p.AXY
    while (p.g[at - 1, p.AXX + 5:xmax - 20] < 140).mean() > 0.97:   # gaps between bar groups stop the climb
        at -= 1
    base = at - 1
    cols = [x for x in range(p.AXX + 3, xmax) if p.black[base, x]]
    grp = [g_ for g_ in groups(cols) if len(g_) >= 5]
    assert len(grp) == n_expected, [(g_[0], g_[-1]) for g_ in grp]
    out = []
    for g_ in grp:
        L, R = g_[0] + 1, g_[-1] - 1
        dk = np.clip((200 - p.g[:, L:R + 1]) / 150, 0, 1).mean(axis=1)
        k = base
        inside = float(np.median(dk[base - 3:base + 1]))
        while k > 1 and dk[k - 1] > inside / 2:
            k -= 1
        ya = (k - 1) + (inside / 2 - dk[k - 1]) / (dk[k] - dk[k - 1])
        fr = p.black[:, L:R + 1].mean(axis=1)
        kb = base
        while kb > 1 and fr[kb - 1] >= 0.5:
            kb -= 1
        yb = kb - 0.5
        xc = int(round((L + R) / 2))
        top = None; gap = 0; y = int(np.floor(ya)) - 1
        while y > 1:
            if (p.g[y, xc - 2:xc + 3] < 170).any():
                top = y; gap = 0
            else:
                gap += 1
                if gap > 2:
                    break
            y -= 1
        out.append(dict(L=L, R=R, xc=xc, ya=ya, yb=yb, top=top))
    return out


results = {}

# ---------------------------------------------------------------- F3D, S18D, S20D (bars)
F3 = Panel("pnas.2405894122fig03.jpg", (1540, 1620), (1220, 1890), [25, 20, 15, 10, 5, 0])
S18 = Panel("CHY25_SIFigS18_sappPDF_obj96.png", (715, 760), (290, 450), [14, 12, 10, 8, 6, 4, 2, 0])
S20 = Panel("CHY25_SIFigS20_sappPDF_obj102.png", (630, 680), (250, 470), [18, 16, 14, 12, 10, 8, 6, 4, 2, 0])
for key, p, labels, xm in (("F3D", F3, ["33DPA", "35DPA", "38DPA", "45DPA"], 2580),
                       ("S18D", S18, ["BR", "B+3", "B+7"], 1130),
                       ("S20D", S20, ["32DPA", "35DPA", "37DPA", "39DPA", "41DPA", "45DPA", "50DPA"], 1130)):
    bs = bars_wt(p, len(labels), xm)
    for lab, b in zip(labels, bs):
        b['label'] = lab
        b['va'], b['vb'] = p.val(b['ya']), p.val(b['yb'])
        b['err'] = None if b['top'] is None else (b['ya'] - b['top']) / p.pxu
        b['tol'] = max(abs(b['va'] - b['vb']), 1 / p.pxu, p.res)
    results[key] = (p, bs)

# ---------------------------------------------------------------- F2D (line + circles)
F2 = Panel("CHY25_Fig2_articlePDF_obj85.png", (140, 230), (1480, 1880), [20, 15, 10, 5, 0])
p = F2
xt = [x for x in range(p.AXX + 10, 760) if p.black[p.AXY + 8:p.AXY + 16, x].sum() >= 5]
xt = [float(np.mean(t)) for t in groups(xt)]
assert len(xt) == 8, xt
LAB2 = ["33DPA", "35DPA", "37DPA", "39DPA", "42DPA", "45DPA", "50DPA", "60DPA"]
SEEDS = [1845, 1750, 1620, 1580, 1672, 1778, 1818, 1832]   # read off a gridded crop


def run_width(y, x):
    if not p.black[y, x]:
        return 0, x, x
    l = x
    while p.black[y, l - 1]:
        l -= 1
    r = x
    while p.black[y, r + 1]:
        r += 1
    return r - l + 1, l, r


pts = []
for x, sy in zip(xt, SEEDS):
    xi = int(round(x))
    best = []
    for y in range(sy - 14, sy + 15):
        w, l, r = run_width(y, xi)
        if w <= 24:                          # ignore long horizontal runs (axis / caps merge)
            best.append((w, y, (l + r) / 2))
    wmax = max(b[0] for b in best)
    sel = [b for b in best if b[0] >= wmax - 1]
    pts.append((float(np.mean([b[2] for b in sel])), float(np.mean([b[1] for b in sel])), wmax))

# pass B: dashed WT line fits between markers (black pixels only, +/-6 px around the chord)
segs = []
for i in range(7):
    (xa, ya), (xb, yb) = (pts[i][0], pts[i][1]), (pts[i + 1][0], pts[i + 1][1])
    P_ = []
    for x in range(int(xa + 12), int(xb - 12)):
        yg = ya + (yb - ya) * (x - xa) / (xb - xa)
        ys = np.arange(int(yg) - 6, int(yg) + 7)
        w = p.black[ys, x].astype(float)
        if w.sum() > 0:
            P_.append((x, float((ys * w).sum() / w.sum())))
    segs.append(np.polyfit([a for a, _ in P_], [b for _, b in P_], 1) if len(P_) >= 4 else None)
f2 = []
for i, (lab, x) in enumerate(zip(LAB2, xt)):
    est = []
    if i > 0 and segs[i - 1] is not None:
        est.append(np.polyval(segs[i - 1], x))
    if i < 7 and segs[i] is not None:
        est.append(np.polyval(segs[i], x))
    yb_ = float(np.mean(est)) if est else pts[i][1]
    xa, ya, wmax = pts[i]

    def trace(direction):
        xi = int(round(xa)); y = int(round(ya)) + direction * 9; last = None; gap = 0
        for k in range(160):
            yy = y + direction * k
            if p.black[yy, xi - 1:xi + 2].any():
                last = yy; gap = 0
            else:
                gap += 1
                if gap > 3:
                    break
        if last is None:
            return None
        for yy in [last - direction * j for j in range(4)]:
            if run_width(yy, xi)[0] >= 10:
                return yy
        return None
    top, bot = trace(-1), trace(+1)
    if bot is not None and bot >= p.AXY - 2:
        bot = None
    arms = [a for a in ((ya - top) if top else None, (bot - ya) if bot else None) if a is not None and a > 9]
    err = (np.mean(arms) / p.pxu) if arms else None
    va, vb = p.val(ya), p.val(yb_)
    f2.append(dict(label=lab, xc=xa, ya=ya, yb=yb_, wmax=wmax, top=top, bot=bot, err=err, va=va, vb=vb,
                   tol=max(abs(va - vb), 1 / p.pxu, p.res)))
results["F2D"] = (F2, f2)

for key, (pp, rs) in results.items():
    print(key, "AXX", pp.AXX, "AXY", pp.AXY, "ticks", [round(v, 1) for v in pp.yt], "px/unit %.2f resid %.3f" % (pp.pxu, pp.res))
    for r in rs:
        print("  %-6s A %.3f B %.3f err %s tol %.2f" % (r['label'], r['va'], r['vb'], None if r['err'] is None else round(r['err'], 2), r['tol']))

# ---------------------------------------------------------------- CSV
COLS = ["Fruit", "Time (days)", "Ethylene (\u00b5L/kg/h)", "Temp (\u00b0C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
BASE = ("WT = cv Ailsa Craig (TGRC seed), untransformed control for CRISPR/OE lines made in AC; BTI greenhouse 16 h 27 C / "
        "8 h 15 C; fruits tagged at 1 cm (= 7 DPA) and collected on-vine at each DPA (destructive). WT breaker ~35 DPA "
        "(33 DPA = MG, 35 DPA = Br per the RNA-seq description; Fig 2C WT anthesis-to-breaker ~35 d). Assay (SI): "
        "accumulated headspace of fruit held in closed containers, Agilent 6850 GC 'as previously described'; container "
        "volume, incubation time and temperature not reported. ")
INFO = {
    "F2D": ("Fig 2D", "control for SlERF.D6 CRISPR lines", "Error bars indicate SE (Fig 2 legend); n not stated",
            "Days after pollination (DPA)", "x axis categorical (equal spacing for unequal DPA gaps)."),
    "F3D": ("Fig 3D", "control for SlERF.D6-OE lines", "Vertical bars represent SE (Fig 3 legend); n not stated",
            "Days after pollination (DPA)", "OE-experiment WT (separate planting from Fig 2 not stated)."),
    "S18D": ("SI Fig S18d", "control for SlDEAR2 CRISPR lines", "SE (S18 legend); n not stated",
             "Days after breaker (on-vine)", "Legend says '(d) Ethylene synthesis at the BR+3 stage' but the panel plots BR, B+3 and B+7."),
    "S20D": ("SI Fig S20d", "control for SlTCP12 CRISPR lines", "error bars (type not stated); means of >= 6 individual fruits (S20 legend)",
             "Days after pollination (DPA)", ""),
}
DAYMAP = {"BR": 0, "B+3": 3, "B+7": 7}
rows = []
for key in ("F2D", "F3D", "S18D", "S20D"):
    pp, rs = results[key]
    fig, ctrl, errtxt, origin, extra = INFO[key]
    ds = f"CHY25-{key.replace('S18D', 'S18D').replace('S20D', 'S20D')}-WT"
    for r in rs:
        lab = r['label']
        t = DAYMAP[lab] if key == "S18D" else int(lab.replace("DPA", ""))
        note = BASE + f"WT shown as {ctrl}. {extra} Stage: {lab}."
        if key == "F2D" and lab in ("42DPA", "50DPA", "60DPA"):
            note += " WT marker overlapped by coloured mutant markers; value from black pixels, checked against the WT line fit."
        if r['err'] is None:
            note += " Error bar not readable (hidden or inside marker)."
        if key in ("F2D", "F3D", "S20D"):
            note += " Same lab/greenhouse/assay as the other CHY25 WT series and CHY24 (BTI); not independent replicates."
        mid = "ECLN-" + hashlib.sha1(f"{ds}|{t:g}|WT".encode()).hexdigest()[:12]
        rows.append({
            "Fruit": "Tomato Ailsa Craig WT",
            "Time (days)": f"{t:g}",
            "Ethylene (\u00b5L/kg/h)": f"{max(r['va'], 0):.2f}",
            "Temp (\u00b0C)": "",
            "Std Dev": "" if r['err'] is None else f"{r['err']:.2f}",
            "Reference": f"Chen et al. (2025) - {fig} WT",
            "Image Available?": "No",
            "Time Origin": origin,
            "Experiment": f"Chen 2025 | Ailsa Craig WT | {ctrl}, on-vine harvests | assay temp not stated | {fig}",
            "Notes": note,
            "Hue Angle": "",
            "Dataset ID": ds,
            "Measurement ID": mid,
            "Image Match": "None",
            "Image QC": "Photos in Fig 2B/3C/S18c are not calibrated; not analysed",
            "Image Source": "",
            "Source URL": "https://doi.org/10.1073/pnas.2405894122",
            "Figure": fig,
            "Original value": f"{r['va']:.3f}",
            "Original units": "Ethylene (nl g-1 h-1)",
            "Conversion": "x1 (nl g-1 h-1 = uL kg-1 h-1)",
            "Error type": errtxt + ("" if r['err'] is not None else "; bar not readable"),
            "n": ">=6" if key == "S20D" else "not stated",
            "Colour metric": "",
            "Colour value": "",
            "Extraction method": ("Manual pixel digitisation: black-marker width profile (pass A) vs dashed-line segment fits (pass B); whisker caps"
                                  if key == "F2D" else
                                  "Manual pixel digitisation: black-bar top (sub-pixel half-max, pass A) vs first >=50 % row (pass B); upper whisker cap"),
            "Extraction tolerance": f"{r['tol']:.2f}",
            "Lab group": "Giovannoni lab, Boyce Thompson Institute / USDA-ARS, Cornell",
            "Applicability": ("Support (stage series) - on-vine DPA/Br+n harvests in a BTI greenhouse, assay conditions unreported; "
                              "genotype-control WT; shape/peak-timing check aligned at breaker (~35 DPA)"),
        })
with open(CSV_OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
print("wrote", CSV_OUT, len(rows))

# ---------------------------------------------------------------- overlay: 4 tiles side by side
tiles = []
CROPS = {"F2D": (100, 1440, 760, 1920), "F3D": (1380, 1150, 2600, 1900), "S18D": (690, 280, 1130, 470), "S20D": (590, 240, 1130, 480)}
for key in ("F2D", "F3D", "S18D", "S20D"):
    pp, rs = results[key]
    x0, y0, x1, y1 = CROPS[key]
    c = pp.img[y0:y1, x0:x1].copy()
    S = 700 / c.shape[1]
    c = cv2.resize(c, None, fx=S, fy=S, interpolation=cv2.INTER_AREA if S < 1 else cv2.INTER_CUBIC)

    def P(x, y):
        return (int(round((x - x0) * S)), int(round((y - y0) * S)))
    for ty in pp.yt:
        cv2.line(c, P(pp.AXX - 15, ty), P(pp.AXX, ty), (255, 0, 255), 2)
    for r in rs:
        if key == "F2D":
            cv2.drawMarker(c, P(r['xc'], r['ya']), (0, 0, 255), cv2.MARKER_CROSS, 16, 2)
            cv2.drawMarker(c, P(r['xc'], r['yb']), (0, 160, 0), cv2.MARKER_TILTED_CROSS, 12, 2)
            if r['top'] is not None:
                cv2.line(c, P(r['xc'] + 8, r['top']), P(r['xc'] + 8, r['ya']), (0, 140, 255), 2)
            xl = r['xc']
        else:
            cv2.line(c, P(r['L'] - 3, r['ya']), P(r['R'] + 3, r['ya']), (0, 0, 255), 2)
            if r['top'] is not None:
                cv2.line(c, P(r['R'] + 2, r['top']), P(r['R'] + 2, r['ya']), (0, 140, 255), 2)
            xl = r['L']
        cv2.putText(c, "%.2f" % r['va'], (P(xl, r['ya'])[0] - 10, P(xl, r['ya'])[1] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 220), 1, cv2.LINE_AA)
    cv2.putText(c, key, (5, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 0, 0), 2)
    tiles.append(c)
W = 700
H = sum(t.shape[0] for t in tiles) + 10 * len(tiles) + 30
canvas = np.full((H, W, 3), 255, np.uint8)
y = 0
for t in tiles:
    canvas[y:y + t.shape[0], :t.shape[1]] = t
    y += t.shape[0] + 10
cv2.putText(canvas, "red = WT value (pass A), green x = pass B (F2D), orange = SE upper arm, magenta = ticks", (5, H - 10),
            cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(PNG_OUT), canvas)
print("wrote", PNG_OUT)
