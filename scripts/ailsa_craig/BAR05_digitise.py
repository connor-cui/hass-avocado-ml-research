"""Digitise Barry et al. (2005) Plant Physiol 138:267, Fig 2A: ethylene of control Ailsa Craig
(AC) fruit at ripening stages 1-5 = MG, Br, Br+3, Br+7, Br+10 (on-plant harvests).

Source image (read-only input): data/experimental/ailsa_craig/source_figures/BAR05/pp1380267f02.jpg
(PMC1104181, 416 x 566 px; panel A occupies rows 0-235).

Identifying the AC line.  The three series (AC diamond, Gr square, Nr-2 triangle; all black,
same line weight) are only ~4-6 px markers.  The AC line was identified by
  (1) marker shape at stage 3, where the lines are separated: the middle marker spans rows
      64-69 with a pointed top and bottom (diamond, like the legend AC marker, 6 px tall);
      the top marker spans only rows 47-50 (4 px square = Gr, legend square is 4 x 4); the
      bottom marker is widest at its base (row 110, 6 px; triangle = Nr-2);
  (2) the same shapes at stage 4 (Nr-2 triangle apex at row 31; AC diamond rows 46-51);
  (3) tracing each straight segment between stages by mean pixel darkness along the
      candidate segment (the AC line runs stage2 row 161.5 -> stage3 row 67 -> stage4 row 48
      -> stage5 row 78.5; alternatives are white along most of their length).
Method
  * y axis calibrated from the 8 tick marks (0-7, linear) found left of the axis (col 39-40);
    x axis is an Excel category axis: centres midway between tick marks.
  * Pass A (manual pixel picking): marker centres from pixel dumps (midpoint of the marker's
    dark extent along the error-bar column, or midpoint of a symmetric error-bar cap pair).
  * Pass B (automatic): line-darkness refinement of each centre (+-4 px) using the straight
    segments to the neighbouring AC markers.
  * SE = distance from centre to a visible cap (grey horizontal tick on the error-bar column).
  * Stage 1 (MG): all three markers overlap at the x axis and cannot be separated; the value
    is the end of the traced AC segment (pass B) and the cluster centre (pass A).
Run:  python -I scripts/ailsa_craig/BAR05_digitise.py
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv, hashlib, os
import numpy as np
import cv2

ROOT = r"D:\Connor's_Drive\Codex_Editing"
SRC = os.path.join(ROOT, r"data\experimental\ailsa_craig\source_figures\BAR05\pp1380267f02.jpg")
OUT_DIR = os.path.join(ROOT, r"data\experimental\ailsa_craig\digitised")
OUT_CSV = os.path.join(OUT_DIR, "BAR05.csv")
OUT_PNG = os.path.join(OUT_DIR, "BAR05_overlay.png")

im = cv2.imread(SRC, cv2.IMREAD_GRAYSCALE)
assert im is not None and im.shape == (566, 416), im.shape
g = im.astype(float)

# ---------------------------------------------------------------- axis calibration
def runs(idx):
    out, cur = [], [idx[0]]
    for i in idx[1:]:
        if i - cur[-1] <= 1: cur.append(i)
        else: out.append(cur); cur = [i]
    out.append(cur); return out

def wcentre(rr, cols):
    w = np.array([[255 - g[r, c] for c in cols] for r in rr]).sum(1)
    return float((np.array(rr) * w).sum() / w.sum())

tick_runs = [r for r in runs(np.where(im[:222, 39] < 150)[0].tolist())]
yt = [wcentre(range(r[0] - 1, r[-1] + 2), [39, 40]) for r in tick_runs]
x_axis_row = wcentre([217, 218, 219, 220], range(150, 170))      # x axis line = value 0
assert len(yt) == 8 and abs(yt[-1] - x_axis_row) < 0.5, (yt, x_axis_row)  # 0 tick = x axis line
vals = np.arange(7, -1, -1, dtype=float)
ay, by = np.polyfit(yt, vals, 1)
row2val = lambda r: ay * r + by
print(f"y: value = {ay:.5f}*row + {by:.4f} (px/unit {1/abs(ay):.2f}); tick rows {np.round(yt, 2).tolist()}; "
      f"max residual {np.abs(vals - (ay*np.array(yt)+by)).max():.4f}")
xt = [np.mean(r) for r in runs(np.where(im[221, 50:] < 150)[0].tolist())]
xt = [42.0] + [float(c) + 50 for c in xt]                        # y-axis line + 5 category ticks
assert len(xt) == 6, xt
xc = [(a + b) / 2 for a, b in zip(xt[:-1], xt[1:])]
print("x category ticks", xt, "centres", xc)

# ---------------------------------------------------------------- pass A: manual centres + caps
# stage: (centre row, cap rows visible for AC, how centre was read)
MANUAL = {
    1: (214.0, [], "cluster of three overlapping markers on the x axis, rows 211-217; series not separable"),
    2: (161.5, [], "between Gr (153.5) and Nr-2 (188); AC error bar hidden behind markers/lines"),
    3: (67.0, [54, 80], "symmetric cap pair 54/80; diamond rows 64-69"),
    4: (48.5, [63], "diamond rows 46-51; lower cap row 63 (upper cap hidden in Gr/Nr-2 markers)"),
    5: (78.5, [70], "top marker rows 77-80; upper cap row 70 (lower cap hidden in Gr marker)"),
}
STAGE_DAY = {1: None, 2: 0, 3: 3, 4: 7, 5: 10}
STAGE_LBL = {1: "MG", 2: "Br", 3: "Br+3", 4: "Br+7", 5: "Br+10"}

# ---------------------------------------------------------------- pass B: line-darkness refinement
def seg_dark(p, q):
    """mean grey level along the straight segment p-q, skipping 6 px at each marker"""
    (x0, y0), (x1, y1) = sorted([p, q])
    xs = np.linspace(x0 + 6, x1 - 6, 200); ys = y0 + (xs - x0) * (y1 - y0) / (x1 - x0)
    return float(np.mean([g[int(round(y)), int(round(x))] for x, y in zip(xs, ys)]))

refined = {}
for s in range(1, 6):
    y0 = MANUAL[s][0]
    # stage-1 markers overlap, so the stage-1 point is never used as a neighbour
    nbrs = [2] if s == 1 else [n for n in (s - 1, s + 1) if n in MANUAL and n != 1]
    cand = np.arange(205, 218.01, 0.5) if s == 1 else np.arange(y0 - 4, y0 + 4.01, 0.5)
    score = [np.mean([seg_dark((xc[s - 1], c), (xc[n - 1], MANUAL[n][0])) for n in nbrs]) for c in cand]
    # average all candidates within 1 grey level of the minimum (flat optimum)
    refined[s] = float(np.mean([c for c, v in zip(cand, score) if v <= min(score) + 1.0]))

rows = []
for s in range(1, 6):
    yA, caps, how = MANUAL[s]
    yB = refined[s]
    vA, vB = row2val(yA), row2val(yB)
    se = float(np.mean([abs(c - yA) for c in caps])) * abs(ay) if caps else None
    tol = 3 * abs(ay) if s == 1 else max(abs(vA - vB), 1.5 * abs(ay))
    rows.append(dict(stage=s, row=yA, val=vA, passB=vB, se=se, caps=caps, tol=tol, how=how))
    print(f"stage {s} ({STAGE_LBL[s]:5s}): row {yA:6.2f} A={vA:.2f}  B={vB:.2f} (row {yB:.2f})  "
          f"SE={'-' if se is None else f'{se:.2f}'}  tol {tol:.3f}  {how}")

# ---------------------------------------------------------------- CSV
DID = "BAR05-F2A-WT"
URL = "https://doi.org/10.1104/pp.104.057745"
REF = "Barry et al. (2005) — Fig 2A AC control"
EXP = "Barry 2005 | Ailsa Craig WT | on-plant ripening, harvested at each stage | assay 22 C, greenhouse temp not stated | Fig 2A"
BASE = ("AC (parental cultivar, nr/nr; seed originally from Glasshouse Crops Research Institute, Littlehampton) = "
        "recurrent parent of the Gr and Nr-2 NILs, plain AC not a NIL/transgenic line. Grown in Cornell "
        "greenhouses (heating/cooling, supplemental light; temperatures not stated). Fruit ripened ON THE PLANT and "
        "were harvested at each stage (MG, Br, Br+3, Br+7, Br+10); each stage = different fruit (destructive). "
        "Assay: whole fruit sealed 2 h in airtight jars at 22 C (jar volume not given), 1 mL headspace, HP 5890 II "
        "GC-FID, normalised to fruit mass. Mean of >=8 individual fruit, +/- SE. Figure x axis is equally spaced "
        "stage number 1-5 (not days). Temp column blank: 22 C is the assay temperature only. "
        "AC line identified by marker shape (diamond) and segment tracing; Gr/Nr-2 lines use near-identical black markers.")
header = ["Fruit", "Time (days)", "Ethylene (µL/kg/h)", "Temp (°C)", "Std Dev", "Reference", "Image Available?",
          "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID", "Measurement ID", "Image Match", "Image QC",
          "Image Source", "Source URL", "Figure", "Original value", "Original units", "Conversion", "Error type", "n",
          "Colour metric", "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
APPL = ("Support (stage series) - on-vine Br+n harvests in a greenhouse, 5 unequally spaced stages, MG time unknown; "
        "shape check after aligning at breaker only, not a detached constant-temperature time course")
with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(header)
    for r in rows:
        s = r["stage"]; d = STAGE_DAY[s]
        t = "" if d is None else str(d)
        mid = "ECLN-" + hashlib.sha1(f"{DID}|{t if t else 'MG'}|WT".encode()).hexdigest()[:12]
        note = BASE + f" Stage {s} = {STAGE_LBL[s]}."
        if s == 1:
            note += (" MG: days before breaker not given (Time left blank; AC breaker ~5 weeks post-anthesis, stage 5 "
                     "~42 DPA per text). Value read where the three overlapping markers sit on the x axis; individual "
                     "series not separable, SE bar hidden.")
        if s == 2:
            note += " SE bar not resolvable (hidden behind adjacent markers and lines)."
        if s in (4, 5):
            note += f" SE from the one visible cap (row {r['caps'][0]}); the other cap is hidden under neighbouring markers."
        w.writerow(["Tomato Ailsa Craig WT", t, f"{r['val']:.2f}", "", "" if r["se"] is None else f"{r['se']:.2f}",
                    REF, "No", "Days after breaker", EXP, note, "", DID, mid, "None",
                    "No calibrated photos; Fig 1B photo series is not on the same fruit", "", URL, "Fig 2A",
                    f"{r['val']:.2f}", "ethylene nl g-1 h-1", "x1 (nL g-1 h-1 = uL kg-1 h-1)",
                    "SE, n>=8" + ("" if r["se"] is not None else " (bar not resolved at this point)"), ">=8", "", "",
                    "Manual pixel digitisation (marker extent/cap pairs; line-darkness refinement, 2 passes)",
                    f"{r['tol']:.2f}", "Giovannoni lab, Boyce Thompson Institute / USDA-ARS, Cornell (with Grierson, Seymour/Thompson)",
                    APPL])
print("wrote", OUT_CSV)

# ---------------------------------------------------------------- overlay (panel A only)
K = 4
pa = cv2.cvtColor(im[:236, :], cv2.COLOR_GRAY2BGR)
ov = cv2.resize(pa, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC)
for r0 in yt:
    cv2.line(ov, (int(20 * K), int(round(r0 * K))), (int(42 * K), int(round(r0 * K))), (0, 160, 0), 1)
for c in xc:
    cv2.line(ov, (int(round(c * K)), int(222 * K)), (int(round(c * K)), int(228 * K)), (0, 160, 0), 2)
pts = []
for r in rows:
    X, Y = int(round(xc[r["stage"] - 1] * K)), int(round(r["row"] * K))
    pts.append((X, Y))
    col = (0, 0, 255) if r["stage"] != 1 else (0, 140, 255)
    cv2.circle(ov, (X, Y), 9, col, 2)
    if r["se"] is not None:
        h = int(round(r["se"] / abs(ay) * K))
        cv2.line(ov, (X + 14, Y - h), (X + 14, Y + h), (255, 0, 0), 2)
        cv2.line(ov, (X + 9, Y - h), (X + 19, Y - h), (255, 0, 0), 2)
        cv2.line(ov, (X + 9, Y + h), (X + 19, Y + h), (255, 0, 0), 2)
    cv2.putText(ov, f"{r['val']:.2f}", (X + 22, Y + 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, col, 2, cv2.LINE_AA)
cv2.polylines(ov, [np.array(pts, np.int32)], False, (0, 0, 255), 1, cv2.LINE_AA)
ov = cv2.copyMakeBorder(ov, 0, 34, 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
cv2.putText(ov, "BAR05 Fig 2A AC: red = AC centre, orange = MG cluster (not separable), blue = SE as extracted, green = calibration",
            (8, ov.shape[0] - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 200), 1, cv2.LINE_AA)
cv2.imwrite(OUT_PNG, ov)
print("wrote", OUT_PNG)
