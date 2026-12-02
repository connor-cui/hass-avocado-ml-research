"""Digitise Wang A et al. (2019) Hortic Res 6:15 (doi 10.1038/s41438-018-0093-3, PMC6355878),
Fig 2b and 2c: wild-type Ailsa Craig (AC, LA2838A) ethylene, black filled squares.

  Fig 2b: on-vine harvests at 24, 29, 30, 32, 34, 35, 36, 37, 41 DP1 (days post 1 cm fruit;
          1 cm = 7-8 DPA).  Categorical x axis (equal spacing), CSV uses the printed DP1.
  Fig 2c: same AC data re-indexed to breaker: MG, BK, BK1, BK3, BK5, BK7, BK9 (AC BK = 29 DP1
          per Methods); BK9 (= 38 DP1) is the only value not also in 2b.

Input : source_figures/WAN19/41438_2018_93_Fig2_HTML.png (1550x1761, Springer media server)
Output: digitised/WAN19.csv, digitised/WAN19_overlay.png

Method:
  * Y axes: 7 outward ticks each (0-12 by 2) found from the dark-pixel profile left of the
    axis line, least-squares fit.  X: category tick centres below the axis.
  * Marker (pass A): rows within +/-12 px of a seed where >= 9 black (gray < 90) pixels lie in
    the 15-px window around the category centre = square rows; centre = mid of first/last row
    (square is 12 px; grey hp1 circles drawn on top can hide the middle but not both edges).
    Pass B: centroid of black pixels in the square box.  Tolerance = max(|A-B|, 1.5 px).
  * SE: whisker traced from the square edge (black only) to its cap; the upper arm is used
    unless flagged (see ARM).
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
from ac1519_common import *  # noqa: E402,F401  (also inserts the .venv site-packages path)

SRC = AC / "source_figures/WAN19/41438_2018_93_Fig2_HTML.png"
im = load(SRC)
assert im.shape[:2] == (1761, 1550), im.shape
g = gray(im)
BLK = g < 90
DK = g < 110

PANELS = {
    "b": dict(yax=110, xaxis=1002, yspan=(480, 1010), xspan=(100, 740),
              cats=[("24DP1", 24), ("29DP1", 29), ("30DP1", 30), ("32DP1", 32), ("34DP1", 34),
                    ("35DP1", 35), ("36DP1", 36), ("37DP1", 37), ("41DP1", 41)]),
    "c": dict(yax=899, xaxis=1002, yspan=(480, 1010), xspan=(890, 1520),
              cats=[("MG", None), ("BK", 0), ("BK1", 1), ("BK3", 3), ("BK5", 5), ("BK7", 7), ("BK9", 9)]),
}
# rough seeds (value read by eye) - refined by the square search
SEED = {"b": [0.4, 3.1, 4.6, 9.6, 8.7, 8.2, 6.05, 5.1, 3.1],
        "c": [0.4, 3.05, 4.6, 9.6, 8.7, 6.05, 4.65]}
# Squares mostly hidden under a grey hp1 circle (checked on ASCII dumps of the pixels, rows
# listed): centre from the visible edge + half the 12-px square height (pass A) and from the
# midpoint of the two black whisker caps (pass B); SE = cap distance from the pass-A centre.
OVR = {
    ("b", "24DP1"): dict(ya=979 + 5.5, yb=(974.5 + 993.5) / 2, caps=(974.5, 993.5),
                         note="Square mostly hidden by the hp1 circle: top edge row 979 + 6 px; caps at 974.5/993.5."),
    ("c", "MG"): dict(ya=942 + 5.5, yb=(939.0 + 955.5) / 2, caps=(939.0, 955.5),
                      note="Square mostly hidden by the hp1 circle: top edge row 942 + 6 px; caps at 939/955.5."),
    ("c", "BK7"): dict(ya=739 - 5.5, yb=None, caps=(None, 743.0),
                       note="Square top hidden by the hp1 circle: bottom edge row 739 - 6 px; lower cap 743 only."),
}


def square(xc, yseed):
    rows = []
    for y in range(int(yseed) - 12, int(yseed) + 13):
        if BLK[y, xc - 7:xc + 8].sum() >= 9:
            rows.append(y)
    gs = groups(rows, gap=4)
    gsel = min(gs, key=lambda gg: abs((gg[0] + gg[-1]) / 2 - yseed))
    top, bot = gsel[0], gsel[-1]
    ya = (top + bot) / 2.0
    yy, xx = np.nonzero(BLK[top:bot + 1, xc - 7:xc + 8])
    yb = float(yy.mean() + top)
    xb = float(xx.mean() + xc - 7)
    return top, bot, ya, yb, xb


results = []
cal = {}
for pn, P in PANELS.items():
    yt = ticks(DK, "y", P["yax"], P["yspan"], -1, (3, 10))
    assert len(yt) == 7, yt
    ky, cy, yres = linfit(yt, [12, 10, 8, 6, 4, 2, 0])
    xt = ticks(DK, "x", P["xaxis"], P["xspan"], +1, (3, 10))
    xt = [x for x in xt if abs(x - P["yax"]) > 3]            # drop the axis-origin mark
    if pn == "b":
        xt = xt[:-1]                                          # last mark = axis end, no label
    assert len(xt) == len(P["cats"]), (pn, xt)
    ppu = -1 / ky
    cal[pn] = dict(yt=yt, xt=xt, ky=ky, cy=cy, yres=yres, ppu=ppu)
    print(f"Fig 2{pn}: value = {ky:.6f}*py + {cy:.4f} ({ppu:.3f} px/unit, max tick residual {yres:.4f}); "
          f"y ticks {[round(v, 1) for v in yt]}; x cats {[round(v, 1) for v in xt]}")
    for (lab, day), x, sv in zip(P["cats"], xt, SEED[pn]):
        xc = int(round(x))
        top, bot, ya, yb, xb = square(xc, (sv - cy) / ky)
        h = bot - top + 1
        note = ""
        o = OVR.get((pn, lab))
        if o:
            ya = o["ya"]; yb = o["yb"] if o["yb"] is not None else ya; note = o["note"]
            arms = [abs(c - ya) for c in o["caps"] if c is not None]
            se = float(np.mean(arms)) / ppu
            cap, capped, arm = o["caps"], True, "both" if len(arms) == 2 else "down"
            tol = max(abs(ya - yb), 2.0) / ppu
        else:
            arm = "up"
            cap, capped = trace_cap(BLK, xc, top, -1, half=1, max_gap=2)
            se = None if cap is None or not capped or ya - cap < 7.5 else (ya - cap) / ppu
            if se is None:   # second try: wider whisker window (a connecting line crosses it)
                cap, capped = trace_cap(BLK, xc, top, -1, half=2, max_gap=4)
                se = None if cap is None or not capped or ya - cap < 7.5 else (ya - cap) / ppu
            if se is None:
                arm = "down"
                cap, capped = trace_cap(BLK, xc, bot, +1, half=1, max_gap=2)
                se = None if cap is None or not capped or cap - ya < 7.5 else (cap - ya) / ppu
            tol = max(abs(ya - yb), 1.5) / ppu
        results.append(dict(panel=pn, lab=lab, day=day, x=x, top=top, bot=bot, h=h, ya=ya, yb=yb, xb=xb,
                            val=ky * ya + cy, valb=ky * yb + cy, cap=cap, capped=capped, arm=arm, se=se, tol=tol, note=note))
        r = results[-1]
        print(f"  {lab:6s} x={x:.1f} rows {top}-{bot} (h={h}) A={r['val']:.3f} B={r['valb']:.3f} "
              f"cap={cap} {'cap' if capped else 'END'} arm={arm} SE={fmt(se, 3)} tol={tol:.3f}")

# ---------------------------------------------------------------- CSV
URL = "https://doi.org/10.1038/s41438-018-0093-3"
BASE = ("AC WT = TGRC LA2838A, the near-isogenic WT of hp1 (LA3538); greenhouse at BTI, Ithaca, 16 h 27 C / "
        "8 h 19 C; fruit tagged at 1 cm diameter (7-8 DPA); AC breaker = 29 DP1 (Methods), hp1 4-5 d later. "
        "Fruit ripened ON THE VINE and were harvested at each stage (different fruit per point, destructive). "
        "Assay: fruit in 250 mL open jars overnight at room temperature (harvest stress), then sealed 4 h, 1 mL "
        "headspace, Agilent 6850 GC-FID, normalised to fruit mass; room temperature not given. Legend: error bars "
        "SE; n not stated (RNA-seq used 3 bio reps). Colour: photos only (Fig 2a).")
rows = []
for r in results:
    pn = r["panel"]
    did = f"WAN19-F2{pn.upper()}-AC"
    if pn == "b":
        t = f"{r['day']:g}"
        origin = "Days post 1 cm fruit diameter (DP1, on-vine; 1 cm = 7-8 DPA)"
        extra = (f"Stage label: {r['lab']}. Categorical x axis (equal spacing for unequal days); CSV uses the "
                 "printed DP1. AC breaker = 29 DP1.")
        appl = ("Support (developmental on-vine series) - 9 points incl. pre-breaker 24 DP1, peak at 32 DP1 "
                "(BK+3); unstated assay temp, overnight open + 4 h sealed jar")
    else:
        t = "" if r["day"] is None else f"{r['day']:g}"
        origin = "Days after breaker (on-vine)"
        extra = (f"Stage: {r['lab']}. DUPLICATE of Fig 2b re-indexed to breaker (AC BK = 29 DP1): MG~24, BK=29, "
                 "BK1=30, BK3=32, BK5=34, BK7=36 DP1 agree within tolerance; only BK9 (38 DP1) is new.")
        appl = ("Support (stage series; duplicates Fig 2b except BK9) - do not pool with WAN19-F2B-AC")
    if r["se"] is None:
        extra += " SE not read (upper whisker under the hp1 circle, lower whisker indistinguishable from the hp1 whisker/line)."
    elif r["arm"] == "down":
        extra += " SE from the lower whisker (upper arm hidden/overlapping)."
    if r["note"]:
        extra += " " + r["note"]
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": t,
        "Ethylene (µL/kg/h)": f"{max(r['val'], 0):.2f}", "Temp (°C)": "",
        "Std Dev": fmt(r["se"]),
        "Reference": f"Wang et al. (2019) - Fig 2{pn} AC",
        "Image Available?": "No", "Time Origin": origin,
        "Experiment": f"Wang 2019 | Ailsa Craig WT (LA2838A) | on-vine, harvested at each stage | greenhouse 27/19 C, assay room temp | Fig 2{pn}",
        "Notes": BASE + " Temp blank: greenhouse 27/19 C, assay room temperature unstated. " + extra,
        "Hue Angle": "", "Dataset ID": did, "Measurement ID": mid(did, t if t else r["lab"], "AC"),
        "Image Match": "None", "Image QC": "No calibrated photos (Fig 2a photos are other fruit)",
        "Image Source": "", "Source URL": URL, "Figure": f"Fig 2{pn}",
        "Original value": f"{r['val']:.3f}", "Original units": "Ethylene (nL g-1 h-1)",
        "Conversion": "x1 (nL g-1 h-1 = µL kg-1 h-1)", "Error type": "SE, n not stated",
        "n": "not stated", "Colour metric": "", "Colour value": "",
        "Extraction method": "Manual pixel digitisation (seeded square-row search) + whisker tracing",
        "Extraction tolerance": f"{r['tol']:.2f}",
        "Lab group": "Giovannoni lab, BTI/USDA Ithaca (with Liu Y, Hefei)",
        "Applicability": appl,
    })
write_csv(AC / "digitised/WAN19.csv", rows)

# ---------------------------------------------------------------- overlay
S = 1.5
crop = im[470:1100, 0:1550].copy()
ov = cv2.resize(crop, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
Y0 = 470
for pn, c in cal.items():
    xa = PANELS[pn]["yax"]
    for py in c["yt"]:
        cv2.line(ov, (int((xa - 16) * S), int((py - Y0) * S)), (int((xa - 4) * S), int((py - Y0) * S)), (255, 0, 255), 2)
    for px in c["xt"]:
        cv2.line(ov, (int(px * S), int((1005 - Y0) * S)), (int(px * S), int((1016 - Y0) * S)), (255, 0, 255), 2)
for r in results:
    pn = r["panel"]; ppu = cal[pn]["ppu"]
    cx, cyy = int(r["x"] * S), int((r["ya"] - Y0) * S)
    cv2.rectangle(ov, (int((r["x"] - 7) * S), int((r["top"] - Y0) * S)), (int((r["x"] + 7) * S), int((r["bot"] - Y0) * S)), (0, 0, 255), 1)
    cv2.drawMarker(ov, (cx, cyy), (0, 0, 255), cv2.MARKER_CROSS, 14, 2)
    cv2.drawMarker(ov, (int(r["xb"] * S), int((r["yb"] - Y0) * S)), (0, 170, 0), cv2.MARKER_TILTED_CROSS, 10, 1)
    if r["se"] is not None:
        h = r["se"] * ppu * S; x = cx + 16
        cv2.line(ov, (x, int(cyy - h)), (x, int(cyy + h)), (0, 140, 255), 2)
        for yy in (cyy - h, cyy + h):
            cv2.line(ov, (x - 5, int(yy)), (x + 5, int(yy)), (0, 140, 255), 2)
    cv2.putText(ov, f"{r['val']:.2f}", (cx + 20, cyy - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 200), 2, cv2.LINE_AA)
cv2.putText(ov, "WAN19 Fig 2b/2c AC: red = square rows (pass A), green x = pass B, orange = SE used, magenta = ticks",
            (10, ov.shape[0] - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1, cv2.LINE_AA)
cv2.imwrite(str(AC / "digitised/WAN19_overlay.png"), ov)
print("wrote overlay")
