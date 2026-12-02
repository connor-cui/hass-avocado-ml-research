"""Digitise Gamrasni et al. (2020) Agronomy 10:1669, Fig 2A-C (untreated controls only).

Source figure (downloaded from MDPI, read-only input):
    data/experimental/ailsa_craig/source_figures/GAM20/agronomy-10-01669-g002.png  (2113 x 2597, grey)

Method
- Axes: x calibrated from the y-axis line (day 4) and the right end of the x-axis line (day 18),
  checked against the centres of the 8 x tick labels. y calibrated per panel by a linear fit to the
  centres of the six y tick labels (0-100; the figure has no tick marks), checked against the
  x-axis line row (= 0). All axes are linear.
- Filled (control) markers: pass 1 = centroid of the dark mask after a 21 px disk opening (removes
  lines, open rings and error bars); pass 2 = normalised cross-correlation with a 33 px filled-disk
  template, sub-pixel by parabola. Reported centre = mean of both passes; tolerance uses their gap.
- Error bars: grey caps found in the side columns of each marker; a cap pair symmetric about the
  filled marker is taken as its SE bar (n = 3). One-sided or hidden bars are flagged, never guessed.
- Units: pmol kg-1 s-1 -> uL kg-1 h-1 with Vm at 20 C, 101325 Pa (spec formula).

Run (spec):  $env:PYTHONDONTWRITEBYTECODE="1"; & "<py312>" -I scripts/ailsa_craig/GAM20_digitise.py
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import hashlib
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
BASE = ROOT / "data" / "experimental" / "ailsa_craig"
SRC = BASE / "source_figures" / "GAM20" / "agronomy-10-01669-g002.png"
OUT_CSV = BASE / "digitised" / "GAM20.csv"
OUT_OVL = BASE / "digitised"

DAYS = [4, 6, 8, 10, 11, 13, 15, 17, 18]
T_ASSAY = 20.0
VM = 8.314462618 * (273.15 + T_ASSAY) / 101325.0          # m3/mol
FACTOR = 3600 * 1e-12 * VM * 1e9                           # pmol kg-1 s-1 -> uL kg-1 h-1

# panel: (letter, series, figure label, plot rows, y-label rows, x-label rows, x-axis row search)
PANELS = [
    ("A", "MG", "Mature green", (30, 660), (40, 690), (700, 760), (640, 652)),
    ("B", "BR", "Breaker", (870, 1505), (880, 1530), (1546, 1605), (1488, 1500)),
    ("C", "EO", "Early orange", (1714, 2355), (1775, 2380), (2395, 2455), (2338, 2350)),
]
YVALS = [100, 80, 60, 40, 20, 0]
# Visual QA decisions (zoomed crops): cap pairs that the automatic search would accept but that belong
# to the overlapping 1-MCP (open-marker) error bar, so no control SE is assigned.
# Manually picked cap rows (pixel row), added to the automatic candidates before pairing.
# B day 10: the control's lower cap and the 1-MCP upper cap coincide as one 12-row grey band
# (rows 1178-1189) with two minima, rows ~1181.5 and ~1186.5; both are offered, pairing picks one.
MANUAL_CAPS = {("B", 10): [1181.5, 1186.5]}
MANUAL_REJECT = {
    ("A", 11): "control and 1-MCP markers overlap (~25-26 pmol) and two bar sets share the column: an inner "
               "pair (+/-5.0 pmol; its upper cap is drawn half-width) and an outer pair (+/-13.1 pmol); "
               "which belongs to the control cannot be decided from the figure",
    ("C", 8): "the only cap pair near the control marker (top ~91, bottom ~72 pmol) is symmetric about "
              "the overlapping 1-MCP open marker at ~82; the control bar is hidden behind it",
}
XVALS = [4, 6, 8, 10, 12, 14, 16, 18]


def groups_1d(boxes, gap, axis):
    """Merge digit components into labels along one axis (0 = rows, 1 = cols)."""
    boxes = sorted(boxes, key=lambda b: b[axis * 2])
    out = []
    for b in boxes:
        lo, hi = b[axis * 2], b[axis * 2 + 1]
        if out and lo <= out[-1][axis * 2 + 1] + gap:
            o = out[-1]
            out[-1] = (min(o[0], b[0]), max(o[1], b[1]), min(o[2], b[2]), max(o[3], b[3]))
        else:
            out.append(b)
    return out


def label_centres(dark, r0, r1, c0, c1, axis, gap):
    sub = dark[r0:r1, c0:c1]
    n, _, st, _ = cv2.connectedComponentsWithStats(sub, 8)
    boxes = [(st[i, 1] + r0, st[i, 1] + st[i, 3] - 1 + r0, st[i, 0] + c0, st[i, 0] + st[i, 2] - 1 + c0)
             for i in range(1, n) if st[i, 4] > 40]
    g = groups_1d(boxes, gap, axis)
    return [((b[0] + b[1]) / 2, (b[2] + b[3]) / 2) for b in g]


def ncc_centre(inv, x0, y0, tmpl, win=20):
    h = tmpl.shape[0] // 2
    r0, c0 = int(round(y0)) - win - h, int(round(x0)) - win - h
    roi = inv[r0:r0 + 2 * (win + h) + 1, c0:c0 + 2 * (win + h) + 1]
    res = cv2.matchTemplate(roi, tmpl, cv2.TM_CCOEFF_NORMED)
    _, mx, _, (px, py) = cv2.minMaxLoc(res)

    def sub(a, b, c):
        d = a - 2 * b + c
        return 0.0 if d == 0 else 0.5 * (a - c) / d
    dx = sub(res[py, px - 1], res[py, px], res[py, px + 1]) if 0 < px < res.shape[1] - 1 else 0
    dy = sub(res[py - 1, px], res[py, px], res[py + 1, px]) if 0 < py < res.shape[0] - 1 else 0
    return c0 + px + dx + h, r0 + py + dy + h, mx


def find_caps(im, x, r0, r1):
    """Rows of grey horizontal caps centred on column x (caps are ~30 px wide, grey ~50-110)."""
    xi = int(round(x))
    left = im[r0:r1, xi - 12:xi - 5].astype(float).mean(1)    # caps span about x-15..x+11
    right = im[r0:r1, xi + 6:xi + 11].astype(float).mean(1)
    def side_ok(p, i):
        # grey horizontal stroke on this side: grey local minimum, brighter 4-6 rows above and below
        # (6 rows allows two coincident caps of the two series, which render as one thick cap)
        return (25 < p[i] < 140 and p[i] <= p[i - 1] and p[i] <= p[i + 1]
                and min(max(p[i - 4], p[i - 6]), max(p[i + 4], p[i + 6])) > p[i] + 50)
    clipped_left = xi < 420          # day 4: left half of each cap is outside the plot area
    caps = []
    for i in range(6, len(left) - 6):
        lo, ro = side_ok(left, i), side_ok(right, i)
        # both sides show the stroke, or one does and the other is occluded (darker) or clipped
        if (lo and ro) or (lo and right[i] < left[i] + 10) or (ro and (left[i] < right[i] + 10 or clipped_left)):
            p = left if lo else right
            w = 255 - p[i - 2:i + 3]
            c = r0 + i - 2 + float((w * np.arange(5)).sum() / w.sum())
            if not caps or abs(c - caps[-1]) > 3:
                caps.append(c)
    return caps


def main():
    im = cv2.imread(str(SRC), cv2.IMREAD_GRAYSCALE)
    assert im is not None and im.shape == (2597, 2113), "unexpected source image"
    dark = (im < 128).astype(np.uint8)
    inv = (255 - im).astype(np.float32)
    D = 33
    tmpl = np.zeros((D + 8, D + 8), np.float32)
    cv2.circle(tmpl, ((D + 8) // 2, (D + 8) // 2), D // 2, 255, -1)

    # x calibration: y-axis line centre (day 4) and right end of x-axis line (day 18)
    ycols = np.where(dark[100:600, 380:430].mean(0) > 0.95)[0] + 380
    x_day4 = ycols.mean()
    xr = []
    for *_, (a, b) in PANELS:
        r = int(np.argmax(dark[a:b, 900:1000].sum(1))) + a
        xr.append(np.where(dark[r, 500:2050])[0].max() + 500 + 0.5)   # outer edge of last pixel
    x_day18 = float(np.median(xr))
    px_per_day = (x_day18 - x_day4) / 14.0
    xpix2day = lambda p: 4 + (p - x_day4) / px_per_day
    log = [f"Image {SRC.name} {im.shape[1]}x{im.shape[0]} px; Vm(20 C)={VM*1000:.4f} L/mol; factor={FACTOR:.6f}",
           f"x: day4 = col {x_day4:.2f} (y-axis line centre), day18 = col {x_day18:.2f} (x-axis line end); "
           f"{px_per_day:.3f} px/day"]

    ovl = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR)
    rows = []
    for letter, series, stage, (p0, p1), (yl0, yl1), (xl0, xl1), (ax0, ax1) in PANELS:
        # y calibration from label centres
        yl = label_centres(dark, yl0, yl1, 230, 352, axis=0, gap=8)
        yl = [c for c in yl if c[0] < yl1]
        assert len(yl) == 6, (letter, yl)
        ypix = np.array([c[0] for c in yl])
        A = np.polyfit(ypix, YVALS, 1)
        resid = np.array(YVALS) - np.polyval(A, ypix)
        axis_row = int(np.argmax(dark[ax0:ax1, 900:1000].sum(1))) + ax0
        rr = np.where(dark[ax0:ax1, 950])[0] + ax0
        axis_c = (rr.min() + rr.max()) / 2
        yval = lambda p: float(np.polyval(A, p))
        units_per_px = -A[0]
        # x label check
        xl = label_centres(dark, xl0, xl1, 380, 2060, axis=1, gap=12)
        xres = [round(xpix2day(c[1]) - v, 3) for c, v in zip(xl, XVALS)]
        log.append(f"Panel {letter}: y = {A[0]:.6f}*row + {A[1]:.3f} ({1/units_per_px:.2f} px/unit); label "
                   f"residuals {np.round(resid, 2).tolist()} (RMS {np.sqrt((resid**2).mean()):.2f}); x-axis "
                   f"line centre row {axis_c:.1f} -> y={yval(axis_c):.2f} (expect 0); x-label residuals (days) {xres}")

        # filled markers (pass 1)
        ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))
        op = cv2.morphologyEx(dark[p0:p1], cv2.MORPH_OPEN, ker)
        op[:, :395] = 0
        n, _, st, cen = cv2.connectedComponentsWithStats(op, 8)
        marks = sorted([(cen[i, 0], cen[i, 1] + p0, st[i, 4]) for i in range(1, n) if st[i, 4] > 600])
        assert len(marks) == 9, (letter, len(marks))
        for (x1, y1, area), day in zip(marks, DAYS):
            x2, y2, score = ncc_centre(inv, x1, y1, tmpl)
            xc, yc = (x1 + x2) / 2, (y1 + y2) / 2
            dday = xpix2day(xc) - day
            assert abs(dday) < 0.1, (letter, day, dday)
            v = yval(yc)
            pass_gap = abs(yval(y1) - yval(y2))
            # error bars: symmetric cap pair around the filled marker
            caps = find_caps(im, xc, max(p0, int(yc) - 260), min(p1, int(yc) + 260))
            caps = sorted(caps + MANUAL_CAPS.get((letter, day), []))
            best, note_eb = None, ""
            ups = [c for c in caps if c < yc - 17]
            dns = [c for c in caps if c > yc + 17]
            for u in ups:
                for d in dns:
                    asym = abs((yc - u) - (d - yc))
                    if asym < 6 and (best is None or asym < best[2]):
                        best = (u, d, asym)
            if (letter, day) in MANUAL_REJECT:
                best = None
                note_eb = "SE bar not assigned: " + MANUAL_REJECT[(letter, day)]
            elif best:
                half_px = (best[1] - best[0]) / 2
                se = half_px * units_per_px
                note_eb = (f"SE from cap pair (+/-{se:.2f} pmol; cap midpoint {yval((best[0]+best[1])/2):.1f} vs "
                           f"marker {v:.1f} pmol)")
                if (letter, day) in MANUAL_CAPS:
                    note_eb += ("; lower cap merges with the 1-MCP upper cap, the alternative cap row gives "
                                "SE ~0.4 pmol smaller")
            if best is None:
                se = None
            if best is None and not note_eb:
                near = [c for c in caps if abs(c - yc) < 120]
                note_eb = ("SE bar not visible: no cap pair symmetric about the control marker, so the bar "
                           "is probably hidden inside the marker (SE < ~%.1f pmol)" % (16.5 * units_per_px) +
                           (f"; nearby caps at {[round(yval(c), 1) for c in near]} pmol belong to the 1-MCP bar"
                            if near else ""))
            rows.append(dict(panel=letter, series=series, stage=stage, day=day, x=xc, y=yc, x1=x1, y1=y1,
                             x2=x2, y2=y2, ncc=score, area=area, val=v, se=se, pass_gap=pass_gap,
                             dday=dday, eb=note_eb, caps=best, upp=units_per_px, allcaps=caps,
                             cal_rms=float(np.sqrt((resid ** 2).mean())), zero_off=abs(yval(axis_c)),
                             mid_off=abs(yval((best[0] + best[1]) / 2) - v) if best else 0.0))
            col = (0, 0, 255)
            cv2.drawMarker(ovl, (int(round(xc)), int(round(yc))), col, cv2.MARKER_CROSS, 44, 3)
            cv2.circle(ovl, (int(round(xc)), int(round(yc))), 17, (0, 160, 0), 2)
            if best:
                for c in best[:2]:
                    cv2.line(ovl, (int(xc) - 22, int(round(c))), (int(xc) + 22, int(round(c))), (255, 0, 0), 3)
        for p, v in zip(ypix, YVALS):
            cv2.line(ovl, (395, int(round(p))), (416, int(round(p))), (0, 140, 255), 3)

    # write CSV
    hdr = ["Fruit", "Time (days)", "Ethylene (µL/kg/h)", "Temp (°C)", "Std Dev", "Reference",
           "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
           "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
           "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
           "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]
    # per-point tolerance (uL/kg/h): label-fit RMS + |zero-line offset| + the larger of the two-pass gap
    # and the offset between the marker centre and the error-bar cap midpoint (an independent mean estimate)
    for r in rows:
        r["tol"] = (r["cal_rms"] + r["zero_off"] + max(r["pass_gap"], r["mid_off"])) * FACTOR
    applic = {
        "MG": "Core (ethylene test/validation) - detached MG at 20 C with rise, peak and decline; but day 0-3 "
              "unobserved, peak is one point, mock 20 h barrel sealing at start",
        "BR": "Support - starts at breaker so pre-climacteric rise is unobserved (first point day 4 already high); "
              "useful for initial-condition tests only",
        "EO": "Support - starts at early orange, peak near day 6 with no earlier points; decline phase only",
    }
    common = ("Open-field AC, Israel (grown with Zeraim Gedera; season and seed source not stated), harvested at {stage}; same-day lab transfer. "
              "Controls enclosed 20 h at 20 C in 30 L airtight barrels (mock of 1-MCP 1 uL/L), then aerated; "
              "held 20 C, 70% RH, 18 d. Assay: 3 individual fruit sealed 2 h in 600 mL jars every other day "
              "(days 10-11 and 17-18 consecutive), 2 x 2.5 mL headspace, Varian 300 GC-FID, alumina column; "
              "same fruit re-measured not stated. Mean +/- SE, n=3. Days 0-3 not plotted. "
              "Assay temp assumed = 20 C storage. Fruit mass not given. Colour: Fig 1 photos at 24 h only, not quantitative. ")
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(hdr)
        for r in rows:
            did = f"GAM20-F2{r['panel']}-{r['series']}"
            mid = "ECLN-" + hashlib.sha1(f"{did}|{r['day']}|{r['series']}".encode()).hexdigest()[:12]
            extra = r["eb"]
            if r["series"] == "MG" and r["day"] == 10:
                extra += "; single-point peak, followed by a ~70% drop at day 11"
            if r["day"] == 11:
                extra += "; day-11 point measured 1 d after day 10 (not every other day); filled and open markers overlap" if r["series"] == "MG" else "; day-11 point measured 1 d after day 10 (not every other day)"
            w.writerow([
                "Tomato Ailsa Craig WT", r["day"], f"{r['val']*FACTOR:.3f}", 20,
                "" if r["se"] is None else f"{r['se']*FACTOR:.3f}",
                f"Gamrasni et al. (2020) — Fig 2{r['panel']} {r['series']} control",
                "No", f"Days after harvest at {r['stage'].lower()} ({r['series']}), fruit held at 20 C",
                f"Gamrasni 2020 | Ailsa Craig WT | untreated control (mock-sealed 20 h), harvested {r['series']} | 20 C | Fig 2{r['panel']}",
                common.format(stage=r["stage"].lower()) + extra + ".",
                "", did, mid, "None", "No calibrated photos; Fig 1 is one photo per stage at 24 h", "",
                "https://doi.org/10.3390/agronomy10111669", f"Fig 2{r['panel']}",
                f"{r['val']:.2f}", "Ethylene (pmole kg-1 s-1)",
                f"x{FACTOR:.5f}: pmol kg-1 s-1 x 3600 s/h x Vm(20 C, 101325 Pa assumed)={VM*1000:.3f} L/mol",
                "SE, n=3" if r["se"] is not None else "SE, n=3 (bar not resolved at this point)", 3,
                "", "", "Colour-mask centroid (dark-mask opening + filled-disk template, 2 passes; SE caps auto-paired, 2 manual QA decisions)",
                f"{r['tol']:.3f}",
                "Goldway lab, MIGAL-Galilee Research Institute (with Aharoni lab, Weizmann)",
                applic[r["series"]],
            ])

    # overlays: full figure + per panel crops, with a legend
    def legend(img, y0):
        cv2.putText(img, "red +: extracted control centre (green ring = marker size); blue bars: SE caps used; "
                    "orange: y-label calibration rows", (50, y0), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 200), 2)
    full = ovl.copy(); legend(full, 2590)
    cv2.imwrite(str(OUT_OVL / "GAM20_overlay.png"), full)
    for letter, *_rest in PANELS:
        p0, p1 = _rest[2]
        crop = ovl[max(0, p0 - 20):p1 + 200].copy()
        cv2.rectangle(crop, (40, 0), (1400, 30), (255, 255, 255), -1)
        legend(crop, 24)
        cv2.imwrite(str(OUT_OVL / f"GAM20_{letter}_overlay.png"), crop)

    if len(sys.argv) > 1:   # optional QA mosaic of every point (crop +/-140 rows), written to argv[1]
        tiles = []
        for r in rows:
            xi, yi = int(round(r["x"])), int(round(r["y"]))
            t = ovl[max(0, yi - 140):yi + 141, xi - 45:xi + 46].copy()
            t = cv2.copyMakeBorder(t, 0, 281 - t.shape[0], 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
            for c in r["allcaps"]:
                cy = int(round(c)) - (yi - 140)
                cv2.line(t, (0, cy), (8, cy), (0, 200, 255), 2)
            t = cv2.resize(t, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
            cv2.putText(t, f"{r['panel']}{r['day']}", (4, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (200, 0, 200), 2)
            tiles.append(cv2.copyMakeBorder(t, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(0, 0, 0)))
        for k in range(3):
            cv2.imwrite(str(Path(sys.argv[1]) / f"qa_{'ABC'[k]}.png"), np.hstack(tiles[9 * k:9 * k + 9]))

    for line in log:
        print(line)
    print("panel day  pass1(x,y)  pass2(x,y)  ncc  dday  pmol  SE_pmol  uL  SEuL  gap_pmol  eb")
    for r in rows:
        print(f"{r['panel']} {r['day']:>2} ({r['x1']:.1f},{r['y1']:.1f}) ({r['x2']:.1f},{r['y2']:.1f}) {r['ncc']:.3f} "
              f"{r['dday']:+.3f} {r['val']:6.2f} {'' if r['se'] is None else round(r['se'],2)!s:>6} "
              f"{r['val']*FACTOR:6.3f} {'' if r['se'] is None else round(r['se']*FACTOR,3)!s:>6} {r['pass_gap']:.2f} "
              f"tol={r['tol']:.3f}  {r['eb']}  allcaps={[round(r['y']-c,1) for c in r['allcaps']]}")


if __name__ == "__main__":
    main()
