"""Digitise Li S et al. (2020) New Phytol 226:460-475 (doi 10.1111/nph.16362, PMC7154718).

Series (wild-type Ailsa Craig only, red bars):
  * Fig 2b  AIR   : detached MG fruit kept in a closed 1 L container in air at 25 C,
                    ethylene at 0, 12, 24, 36, 48, 72 h.
  * Fig 2a  STAGE : on-plant stage series IM, B, B+5, B+10 (glasshouse 26 C, assay 25 C).
  * Fig S4  colour: pericarp CIELAB a*, L*, b* for the same four stages (Supporting
                    Information PDF, embedded raster image object 33, 1418x1304 px).

Inputs (untrusted, only read):
  data/experimental/ailsa_craig/source_figures/LI20/NPH-226-460-g002.jpg   (709x616 RGB)
  data/experimental/ailsa_craig/source_figures/LI20/NPH-226-460-s001.pdf   (Fig S4 raster
      is decoded in memory with zlib; nothing is executed or rendered)
Outputs:
  data/experimental/ailsa_craig/digitised/LI20.csv
  data/experimental/ailsa_craig/digitised/LI20_overlay.png      (Fig 2)
  data/experimental/ailsa_craig/digitised/LI20_S4_overlay.png   (Fig S4)

Method:
  * Axes: no tick marks are drawn; each panel has a frame whose top line is the axis maximum
    and an x-axis line at 0 (S4 a*: zero line plus bottom frame at -15).  Calibration uses
    those frame lines (two or three per axis); the printed tick labels are used as a check.
  * Bars: colour mask for the WT red; bar end = sub-pixel 50 % crossing of mean redness in the
    bar's side columns (whisker columns excluded).  Two passes: A = 50 % crossing,
    B = last row with >50 % red pixels + 0.5 px.  Tolerance = max(|A-B|, 1 px).
  * Error bars (SD): the whisker is traced outward from the bar end along the bar centre
    column; the cap centre is the centroid of the dark rows at the whisker end.  The inner arm
    (inside the bar) is traced as a check.

Run:  $env:PYTHONDONTWRITEBYTECODE="1"; & "<python312>" -I scripts/ailsa_craig/LI20_digitise.py
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import hashlib
import math
import re
import zlib
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
SRC_DIR = ROOT / "data/experimental/ailsa_craig/source_figures/LI20"
FIG2 = SRC_DIR / "NPH-226-460-g002.jpg"
SUPP = SRC_DIR / "NPH-226-460-s001.pdf"
OUT_DIR = ROOT / "data/experimental/ailsa_craig/digitised"


# ------------------------------------------------------------------ image loading
def load_fig2():
    im = cv2.imread(str(FIG2))
    assert im is not None and im.shape[:2] == (616, 709), im.shape
    return im


def load_s4():
    """Decode the Fig S4 raster (PDF object 33: 1418x1304 RGB, FlateDecode) in memory."""
    data = SUPP.read_bytes()
    for m in re.finditer(rb'(\d+)\s+0\s+obj(.*?)endobj', data, re.S):
        if int(m.group(1)) != 33:
            continue
        body = m.group(2)
        hdr = body.split(b'stream')[0]
        w = int(re.search(rb'/Width\s+(\d+)', hdr).group(1))
        h = int(re.search(rb'/Height\s+(\d+)', hdr).group(1))
        L = int(re.search(rb'/Length\s+(\d+)', hdr).group(1))
        assert b'FlateDecode' in hdr and (w, h) == (1418, 1304)
        s = body.index(b'stream') + len(b'stream')
        while body[s:s + 1] in (b'\r', b'\n'):
            s += 1
        px = zlib.decompress(body[s:s + L])
        return np.frombuffer(px, np.uint8)[:w * h * 3].reshape(h, w, 3)[:, :, ::-1].copy()
    raise RuntimeError("Fig S4 image object not found")


# ------------------------------------------------------------------ bar reading
def redness(im):
    f = im.astype(np.float32)
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    return np.clip((r - np.maximum(g, b)) / 255.0, 0, 1)


def dark(im, thr=185):
    """Grey/black whisker pixels outside a bar (low saturation, darker than background)."""
    f = im.astype(np.int32)
    mx, mn = f.max(axis=2), f.min(axis=2)
    return (mx < thr) & ((mx - mn) < 60)


def dark_in_red(im):
    """Whisker pixels drawn over a red bar: clearly darker red than the bar body."""
    f = im.astype(np.int32)
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    return (r < 200) & (g < 90) & (b < 90)


def read_bar(im, x0, x1, base_y, direction, cal, ax_label, whisk_half=3):
    """direction = -1 for bars growing upward (value > 0), +1 for downward (value < 0).
    x0..x1 = red component columns; base_y = pixel row of the zero line."""
    R = redness(im)
    D = dark(im)
    DI = dark_in_red(im)
    xc = int(round((x0 + x1) / 2))
    side = [x for x in range(x0 + 1, x1) if abs(x - xc) > whisk_half]
    # rows from the base outward (base_y = last non-bar row next to the bar root)
    rows = list(range(int(base_y) - 1, 0, -1)) if direction < 0 else list(range(int(base_y) + 1, im.shape[0]))
    prof = np.array([R[y, side].mean() for y in rows])
    # pass B: last row (going outward) with >50 % red pixels
    frac = np.array([(R[y, side] > 0.5).mean() for y in rows])
    inside = np.where(frac > 0.5)[0]
    k = inside.max()
    # require contiguity from the base
    for i in range(len(frac)):
        if frac[i] <= 0.5:
            k = i - 1
            break
    yb = rows[k] + 0.5 * direction
    full = float(np.median(prof[:k + 1]))
    # pass A: 50 % crossing of the normalised mean redness
    pn = prof / max(full, 1e-6)
    ya = None
    for i in range(1, len(pn)):
        if pn[i - 1] >= 0.5 > pn[i]:
            t = (pn[i - 1] - 0.5) / (pn[i - 1] - pn[i])
            ya = rows[i - 1] + direction * t
            break
    if ya is None:
        ya = yb

    # whisker column: the darkest column near the bar centre inside the bar body
    body = [rows[i] for i in range(0, k + 1)]
    cand = range(xc - 3, xc + 4)
    wcol = max(cand, key=lambda x: sum(1 for y in body if DI[y, x] or D[y, x]))
    cols = slice(wcol - 1, wcol + 2)
    anyd = lambda y: bool(D[y, cols].any() or DI[y, cols].any())

    def cap_centroid(end, step):
        """Cap line centre: outermost dark row minus half a pixel (cap drawn ~1-2 px thick)."""
        return float(end) - 0.5 * step

    # outer arm: from the bar end outward; tolerate up to 3 light (anti-aliased) rows before
    # the first dark whisker row, then stop at the first 2-row gap
    y = int(round(ya)) + direction
    last, miss, seen = None, 0, False
    while 0 < y < im.shape[0] - 1:
        if D[y, cols].any():
            last, miss, seen = y, 0, True
        else:
            miss += 1
            if miss >= (2 if seen else 4):
                break
        y += direction
    cap_out = cap_centroid(last, direction) if last is not None else None
    outer_last = last
    if cap_out is not None and abs(cap_out - ya) < 1.0:
        cap_out = None                       # cap merges with the bar end: not separable
    # inner arm (inside the bar): from the bar end toward the base
    inner = None
    y = int(round(ya)) - direction
    run = []
    while (y - base_y) * direction > 0 and 0 < y < im.shape[0] - 1:
        if anyd(y):
            run.append(y)
        elif run and abs(y - run[-1]) > 2:
            break
        y -= direction
    if run and abs(run[-1] - ya) >= 1.0:
        inner = cap_centroid(run[-1], -direction)
    v = lambda py: cal(py)
    ppu = abs(1.0 / (cal(1.0) - cal(0.0)))
    res = dict(ppu=ppu, xc=xc, ya=ya, yb=yb, val=v(ya), valb=v(yb), x0=x0, x1=x1,
               cap_out=cap_out, inner=inner, base=base_y, direction=direction, ax=ax_label)
    res['sd_out'] = None if cap_out is None else abs(v(cap_out) - v(ya))
    res['sd_in'] = None if inner is None else abs(v(inner) - v(ya))
    return res


def find_red_bars(im, y_lo, y_hi, min_area=150):
    red = (redness(im) > 0.45).astype(np.uint8)
    red[:y_lo] = 0
    red[y_hi:] = 0
    n, lab, st, cen = cv2.connectedComponentsWithStats(red, 8)
    bars = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a >= min_area and w >= 8:
            bars.append((x, x + w - 1, y, y + h - 1))
    return sorted(bars)


def linear(p1, v1, p2, v2):
    k = (v2 - v1) / (p2 - p1)
    return lambda py: v1 + k * (py - p1), abs(1 / k)


# ------------------------------------------------------------------ Fig 2
fig2 = load_fig2()
# Panel (a): x-axis line rows 274-275 (=0), top frame rows 6-7 (=12); labels 0/6/12 centred at
#            rows 273.5/139.5/6.5 (check: 6 -> 140.5 predicted).
cal_a, ppu_a = linear(274.5, 0.0, 6.5, 12.0)
# Panel (b): x-axis line row 595 (=0), top frame row 330 (=15); labels 0/5/10/15 centred at
#            593.5/505/417.5/329 (check: 5 -> 506.7, 10 -> 418.3 predicted).
cal_b, ppu_b = linear(595.0, 0.0, 330.0, 15.0)

bars_a = [b for b in find_red_bars(fig2, 25, 274) if b[0] > 70]
bars_b = [b for b in find_red_bars(fig2, 335, 595) if b[0] > 70]
assert len(bars_a) == 4, bars_a
assert len(bars_b) == 6, bars_b
STAGES = ["IM", "B", "B+5", "B+10"]
HOURS = [0, 12, 24, 36, 48, 72]
ra = [read_bar(fig2, b[0], b[1], 274.5, -1, cal_a, "a") for b in bars_a]
rb = [read_bar(fig2, b[0], b[1], 595.5, -1, cal_b, "b") for b in bars_b]

# ------------------------------------------------------------------ Fig S4
s4 = load_s4()
# a* panel: top frame rows 43-44 (=30), zero line 287-288 (=0), bottom frame 409-410 (=-15)
cal_as, ppu_as = linear(287.5, 0.0, 43.5, 30.0)
assert abs(cal_as(409.5) + 15.0) < 0.15, cal_as(409.5)
# L* panel: top frame 461-462 (=70), x-axis 801-802 (=0)
cal_L, ppu_L = linear(801.75, 0.0, 461.5, 70.0)
# b* panel: top frame 879-880 (=60), x-axis 1221-1222 (=0)
cal_bs, ppu_bs = linear(1221.5, 0.0, 879.5, 60.0)

s4_a = [b for b in find_red_bars(s4, 46, 408) if b[0] > 150 and b[1] - b[0] > 30]
s4_L = [b for b in find_red_bars(s4, 464, 801) if b[0] > 150 and b[1] - b[0] > 30]
s4_b = [b for b in find_red_bars(s4, 882, 1221) if b[0] > 150 and b[1] - b[0] > 30]
assert len(s4_a) == 4 and len(s4_L) == 4 and len(s4_b) == 4, (s4_a, s4_L, s4_b)
ras = []
for b in s4_a:
    up = b[2] < 287          # bar above the zero line?
    ras.append(read_bar(s4, b[0], b[1], 287.5 if up else 288.0, -1 if up else 1, cal_as, "a*", whisk_half=5))
rLs = [read_bar(s4, b[0], b[1], 801.0, -1, cal_L, "L*", whisk_half=5) for b in s4_L]
rbs = [read_bar(s4, b[0], b[1], 1221.0, -1, cal_bs, "b*", whisk_half=5) for b in s4_b]


def sd_pick(r):
    """Return (sd, flag).  Mean of the outer and inner arms when they agree; otherwise the
    smaller arm (the longer one runs into a significance letter or another mark)."""
    o, i = r['sd_out'], r['sd_in']
    if o is not None and i is not None:
        if abs(o - i) <= max(0.2 * max(o, i), 1.5 / r['ppu']):
            return (o + i) / 2, ""
        return min(o, i), ("SD from the %s arm only (other arm %.2f merges with a label/mark)"
                           % ("outer" if o < i else "inner", max(o, i)))
    if o is not None:
        return o, "SD from outer arm only"
    if i is not None:
        return i, "SD from inner arm only (outer cap merges with the bar end; SD very small)"
    return None, "SD not readable"


def sd_of(r):
    return sd_pick(r)[0]


def show(name, rs, labels):
    print(name)
    for lab_, r in zip(labels, rs):
        print("  %-5s x %d-%d  A %.2f (y %.2f)  B %.2f  SD_out %s  SD_in %s" % (
            lab_, r['x0'], r['x1'], r['val'], r['ya'], r['valb'],
            None if r['sd_out'] is None else round(r['sd_out'], 3),
            None if r['sd_in'] is None else round(r['sd_in'], 3)), "->", sd_pick(r))


print("Fig2a px/unit %.3f  Fig2b px/unit %.3f  S4 a* %.3f L* %.3f b* %.3f" % (ppu_a, ppu_b, ppu_as, ppu_L, ppu_bs))
show("Fig 2a WT", ra, STAGES)
show("Fig 2b WT air", rb, [f"{h} h" for h in HOURS])
show("S4 a*", ras, STAGES)
show("S4 L*", rLs, STAGES)
show("S4 b*", rbs, STAGES)

# ------------------------------------------------------------------ CSV
COLS = ["Fruit", "Time (days)", "Ethylene (µL/kg/h)", "Temp (°C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
UNITS = "ET Production (nl·g-1 FW·h-1)"
LAB = "Chen/Grierson group, Zhejiang University (with Nottingham, Toulouse)"
URL = "https://doi.org/10.1111/nph.16362"


def mid(ds, t, series):
    return "ECLN-" + hashlib.sha1(f"{ds}|{t:g}|{series}".encode()).hexdigest()[:12]


def tol_of(r, ppu):
    return max(abs(r['val'] - r['valb']), 1.0 / ppu)


rows = []
AIR_NOTE = ("Fruit picked at mature green (no colour change), glasshouse-grown (26 C, 16 h light). Kept "
            "continuously in an air-tight 1 L plastic container in air in a 25 C incubator (16 h light), "
            "container air replenished every 24 h, so fruit sat in their own accumulated ethylene/CO2 between "
            "refreshes (not a free-air control). Assay: each fruit sealed 1 h in a 300 ml jar at 25 C, 1 ml "
            "headspace, GC-FID. Mean ± SD, at least three biological replicates (fruit per replicate not "
            "stated). Fruit mass and harvest-to-0 h interval not stated. Colour not measured in this experiment.")
for h, r in zip(HOURS, rb):
    t = h / 24.0
    sd = sd_of(r)
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": f"{t:g}",
        "Ethylene (µL/kg/h)": f"{r['val']:.2f}", "Temp (°C)": "25",
        "Std Dev": "" if sd is None else f"{sd:.2f}",
        "Reference": "Li et al. (2020) — Fig 2b WT air control",
        "Image Available?": "No",
        "Time Origin": "Days from start of air incubation of detached mature-green fruit (0 h)",
        "Experiment": "Li 2020 | Ailsa Craig WT | air control (closed 1 L container, refreshed daily) | 25°C | Fig 2b",
        "Notes": AIR_NOTE + f" Printed time {h} h." + (f" Digitising: {sd_pick(r)[1]}." if sd_pick(r)[1] else ""),
        "Hue Angle": "", "Dataset ID": "LI20-F2B-AIR", "Measurement ID": mid("LI20-F2B-AIR", t, "AIR"),
        "Image Match": "None", "Image QC": "Fig 1d photos are a separate 15 d experiment; uncalibrated",
        "Image Source": "", "Source URL": URL, "Figure": "Fig 2b",
        "Original value": f"{r['val']:.3f}", "Original units": UNITS,
        "Conversion": "x1 (nl g-1 h-1 = µL kg-1 h-1)",
        "Error type": "SD, n>=3", "n": ">=3", "Colour metric": "", "Colour value": "",
        "Extraction method": "colour-mask bar edge (50% redness crossing); whisker tracing for SD",
        "Extraction tolerance": f"{tol_of(r, ppu_b):.2f}", "Lab group": LAB,
        "Applicability": "Support: onset test only (rise from ~24 h, no peak/decline within 72 h); self-enclosed air control",
    })

STAGE_DAYS = {"IM": -13.0, "B": 0.0, "B+5": 5.0, "B+10": 10.0}
STAGE_DPA = {"IM": "~25 dpa", "B": "~38 dpa (WT breaker 37.9 ± 2.5 dpa, Fig 1c)", "B+5": "~43 dpa", "B+10": "~48 dpa"}
STAGE_NOTE = ("Ailsa Craig WT grown in a glasshouse (26 C, 16 h light); fruit sampled from the plant at each stage "
              "(separate fruit per stage, not a time course on the same fruit). Assay: each fruit sealed 1 h in a "
              "300 ml jar at 25 C, 1 ml headspace, GC-FID; harvest-to-assay interval not stated. Mean of three "
              "biological replicates; legend gives SD. Colour (Fig S4, Hunter MiniScan XE Plus, CIELAB, >=6 "
              "replicates, mean ± SD) was measured on the same four stages but not stated to be the same fruit.")
for st_, r, ra_, rL_, rb_ in zip(STAGES, ra, ras, rLs, rbs):
    t = STAGE_DAYS[st_]
    sd = sd_of(r)
    a_, L_, b_ = ra_['val'], rL_['val'], rb_['val']
    hab = math.degrees(math.atan2(b_, a_)) % 360
    colour_txt = (f" Fig S4 WT {st_}: L*={L_:.1f} (SD {sd_of(rL_) or float('nan'):.1f}), a*={a_:.1f} "
                  f"(SD {sd_of(ra_) or float('nan'):.1f}), b*={b_:.1f} (SD {sd_of(rb_) or float('nan'):.1f}); "
                  f"CIELAB hue angle h_ab=atan2(b*,a*)={hab:.0f} deg (not HSV hue).")
    tnote = f" Stage {st_} ({STAGE_DPA[st_]})."
    if st_ == "IM":
        tnote += (" IM time placed at -13 d assuming the 25 dpa age shown for photographed fruit in Fig 1b "
                  "applies to the ethylene samples (not stated).")
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": f"{t:g}",
        "Ethylene (µL/kg/h)": f"{r['val']:.2f}", "Temp (°C)": "26",
        "Std Dev": "" if sd is None else f"{sd:.2f}",
        "Reference": "Li et al. (2020) — Fig 2a WT stage series",
        "Image Available?": "No",
        "Time Origin": "Days after breaker (on-plant stage series)",
        "Experiment": "Li 2020 | Ailsa Craig WT | on-plant stages IM/B/B+5/B+10 | 26°C glasshouse, assay 25°C | Fig 2a",
        "Notes": (STAGE_NOTE + " Temp column = glasshouse growth temperature; assay at 25 C." + tnote + colour_txt
                  + "".join(f" Digitising ({nm}): {sd_pick(x)[1]}." for nm, x in
                            (("ethylene", r), ("a*", ra_), ("L*", rL_), ("b*", rb_)) if sd_pick(x)[1])),
        "Hue Angle": "", "Dataset ID": "LI20-F2A-STAGE", "Measurement ID": mid("LI20-F2A-STAGE", t, "STAGE"),
        "Image Match": "Representative only", "Image QC": "Fig 1b stage photos (25/38/43/48 dpa), uncalibrated; not used",
        "Image Source": "", "Source URL": URL, "Figure": "Fig 2a; colour Fig S4",
        "Original value": f"{r['val']:.3f}", "Original units": UNITS,
        "Conversion": "x1 (nl g-1 h-1 = µL kg-1 h-1)",
        "Error type": "SD, n=3 (biological replicates)", "n": "3",
        "Colour metric": "CIELAB a* (Fig S4; L*, b*, h_ab in Notes)", "Colour value": f"{a_:.1f}",
        "Extraction method": "colour-mask bar edge (50% redness crossing); whisker tracing for SD",
        "Extraction tolerance": f"{tol_of(r, ppu_a):.2f}", "Lab group": LAB,
        "Applicability": "Support: stage series (separate on-plant fruit, 4 points, stage-to-day mapping approximate); not a detached time course",
    })

OUT_DIR.mkdir(parents=True, exist_ok=True)
with open(OUT_DIR / "LI20.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
print("wrote LI20.csv", len(rows), "rows")


# ------------------------------------------------------------------ overlays
def draw(ov, rs, cal_inv, S, labels, color=(255, 0, 0)):
    for lab_, r in zip(labels, rs):
        y = r['ya'] * S
        cv2.line(ov, (int(r['x0'] * S) - 4, int(round(y))), (int((r['x1'] + 1) * S) + 4, int(round(y))), color, 1)
        xc = int((r['xc'] + 0.5) * S) + 6
        sd = sd_of(r)
        if sd is not None:
            h = sd * r['ppu'] * S
            y1, y2 = int(round(y - h)), int(round(y + h))
            cv2.line(ov, (xc, y1), (xc, y2), (0, 140, 255), 2)
            for yy in (y1, y2):
                cv2.line(ov, (xc - 6, yy), (xc + 6, yy), (0, 140, 255), 2)
        txt = "%s %.2f" % (lab_, r['val'])
        if sd is not None:
            txt += " sd%.2f" % sd
        cv2.putText(ov, txt, (int(r['x0'] * S) - 10, int(round(y)) - 8 * (1 if r['direction'] < 0 else -3)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.38 * S / 2, (200, 0, 0), 1, cv2.LINE_AA)


S = 2
ov = cv2.resize(fig2, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
draw(ov, ra, None, S, STAGES)
draw(ov, rb, None, S, [f"{h}h" for h in HOURS])
for py in (274.5, 6.5, 595.0, 330.0):
    cv2.line(ov, (int(67 * S) - 20, int(py * S)), (int(67 * S), int(py * S)), (255, 0, 255), 2)
cv2.putText(ov, "blue line = bar end read, orange = +/-SD as read (drawn beside the whisker), magenta = calibration lines",
            (10, ov.shape[0] - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(OUT_DIR / "LI20_overlay.png"), ov)

S = 1
ov = s4.copy()
for rs in (ras, rLs, rbs):
    for lab_, r in zip(STAGES, rs):
        y = int(round(r['ya']))
        cv2.line(ov, (r['x0'] - 6, y), (r['x1'] + 6, y), (255, 0, 0), 2)
        sd = sd_of(r)
        if sd is not None:
            h = sd * r['ppu']
            y1, y2 = int(round(r['ya'] - h)), int(round(r['ya'] + h))
            xc = r['xc'] + 9
            cv2.line(ov, (xc, y1), (xc, y2), (0, 140, 255), 2)
            for yy in (y1, y2):
                cv2.line(ov, (xc - 7, yy), (xc + 7, yy), (0, 140, 255), 2)
        cv2.putText(ov, "%.1f" % r['val'], (r['x1'] + 4, y + (16 if r['direction'] > 0 else -4)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 0, 0), 2, cv2.LINE_AA)
for py in (43.5, 287.5, 409.5, 461.5, 801.75, 879.5, 1221.5):
    cv2.line(ov, (110, int(py)), (137, int(py)), (255, 0, 255), 2)
cv2.imwrite(str(OUT_DIR / "LI20_S4_overlay.png"), ov)
print("wrote overlays")
