"""MA16 digitisation: Ma et al. (2016) BMC Plant Biol 16:13, doi 10.1186/s12870-015-0634-y.

Extracts the CONTROL (mock vacuum-infiltrated) ethylene series for Ailsa Craig fruit
detached at MG1 (Fig 1) and MG2 / MG3 (Additional file 1), following
data/experimental/ailsa_craig/EXTRACTION_SPEC.md.

Both figures are VECTOR graphics inside the published PDFs, so values are read from the
PDF path coordinates (marker centres and error-bar caps) rather than from pixels:
  * Fig 1  -> article PDF (PMC OA copy), page content stream holding the Fig 1 drawing.
  * AF1    -> Additional file 1 PDF (12870_2015_634_MOESM1_ESM.pdf), single page, 2 panels.
Axis calibration uses every tick mark found in the paths (linear axes; least-squares fit).
The OG-treated series are located only to separate them from the controls; they are not
written to the CSV.

Run (system Python, venv packages borrowed, isolated mode):
  $env:PYTHONDONTWRITEBYTECODE="1"; & "C:\\Users\\cslha\\AppData\\Local\\Python\\pythoncore-3.12-64\\python.exe" -I "scripts\\ailsa_craig\\MA16_digitise.py"
The downloaded PDFs are parsed as data only (zlib + a minimal path interpreter written
below); nothing inside them is executed.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import csv
import hashlib
import re
import zlib
from pathlib import Path

import numpy as np
import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
AC = ROOT / "data" / "experimental" / "ailsa_craig"
SRC = AC / "source_figures" / "MA16"
OUT_CSV = AC / "digitised" / "MA16.csv"
OUT_PNG = AC / "digitised" / "MA16_overlay.png"

ARTICLE_PDF = SRC / "MA16_article_PMC4706653.pdf"
AF1_PDF = SRC / "MA16_AddFile1_MOESM1_ESM.pdf"
FIG1_JPG = SRC / "MA16_Fig1_PMC.jpg"

EXPECTED_SHA256 = {}  # filled on first run; printed for the review download log

GRAY = 0.349  # error-bar grey used by both figures

# --------------------------------------------------------------------------------------
# Minimal PDF content-stream path interpreter (paths only; text objects skipped)
# --------------------------------------------------------------------------------------
TOK = re.compile(rb"\((?:\\.|[^\\)])*\)|<<|>>|<[0-9A-Fa-f\s]*>|\[|\]|/[^\s/\[\]()<>{}%]+|"
                 rb"[^\s/\[\]()<>{}%]+|%[^\r\n]*")


def _num(t):
    try:
        return float(t)
    except ValueError:
        return None


def _colour(op, a):
    if op in ("g", "G"):
        return (a[-1],) * 3
    if op in ("rg", "RG"):
        return tuple(a[-3:])
    if op in ("k", "K") or (op in ("sc", "SC", "scn", "SCN") and len(a) >= 4):
        c, m, y, k = a[-4:]
        return ((1 - c) * (1 - k), (1 - m) * (1 - k), (1 - y) * (1 - k))
    if op in ("sc", "SC", "scn", "SCN") and len(a) == 3:
        return tuple(a)
    if op in ("sc", "SC", "scn", "SCN") and len(a) == 1:
        return (a[0],) * 3
    return None


def interpret(data):
    """Return list of painted paths: dict(idx, op, subs=[{'pts','ncurve'}], stroke, fill)."""
    ctm = np.eye(3)
    stack, out, subs, cur, args = [], [], [], None, []
    st = {"stroke": (0, 0, 0), "fill": (0, 0, 0)}
    in_text = False

    def tr(x, y):
        v = np.array([x, y, 1.0]) @ ctm
        return (float(v[0]), float(v[1]))

    for m in TOK.finditer(data):
        t = m.group(0)
        if t.startswith(b"%"):
            continue
        if t == b"BT":
            in_text, args = True, []
            continue
        if t == b"ET":
            in_text, args = False, []
            continue
        n = _num(t)
        if n is not None:
            args.append(n)
            continue
        if t[:1] in (b"/", b"(", b"<", b"[", b"]", b">"):
            args.append(t)
            continue
        op = t.decode("latin1")
        a = [x for x in args if isinstance(x, float)]
        args = []
        if in_text:
            continue
        if op == "q":
            stack.append((ctm.copy(), dict(st)))
        elif op == "Q" and stack:
            ctm, st = stack.pop()
        elif op == "cm" and len(a) >= 6:
            p, q_, r, s, e, f = a[-6:]
            ctm = np.array([[p, q_, 0], [r, s, 0], [e, f, 1]]) @ ctm
        elif op in ("g", "rg", "k", "sc", "scn"):
            c = _colour(op, a)
            if c:
                st["fill"] = c
        elif op in ("G", "RG", "K", "SC", "SCN"):
            c = _colour(op, a)
            if c:
                st["stroke"] = c
        elif op == "m" and len(a) >= 2:
            if cur:
                subs.append(cur)
            cur = {"pts": [tr(*a[-2:])], "ncurve": 0}
        elif op == "l" and len(a) >= 2 and cur:
            cur["pts"].append(tr(*a[-2:]))
        elif op in ("c", "v", "y") and len(a) >= 4 and cur:
            cur["pts"].append(tr(*a[-2:]))
            cur["ncurve"] += 1
        elif op == "re" and len(a) >= 4:
            if cur:
                subs.append(cur)
            x, y, w, h = a[-4:]
            subs.append({"pts": [tr(x, y), tr(x + w, y), tr(x + w, y + h), tr(x, y + h), tr(x, y)],
                         "ncurve": 0})
            cur = None
        elif op == "h" and cur:
            cur["pts"].append(cur["pts"][0])
        elif op in ("S", "s", "f", "F", "f*", "B", "B*", "b", "b*", "n"):
            if cur:
                subs.append(cur)
            if op != "n" and subs:
                kind = "S" if op in ("S", "s") else ("f" if op in ("f", "F", "f*") else "B")
                out.append({"idx": len(out), "op": kind, "subs": subs,
                            "stroke": st["stroke"], "fill": st["fill"]})
            subs, cur = [], None
    return out


def flat(paths):
    """One record per subpath with bbox/centre and paint colour."""
    recs = []
    for p in paths:
        col = p["stroke"] if p["op"] == "S" else p["fill"]
        for k, s in enumerate(p["subs"]):
            a = np.array(s["pts"])
            x0, y0 = a.min(0)
            x1, y1 = a.max(0)
            recs.append({"idx": p["idx"], "k": k, "op": p["op"], "n": len(a), "ncurve": s["ncurve"],
                         "x0": x0, "x1": x1, "y0": y0, "y1": y1, "w": x1 - x0, "h": y1 - y0,
                         "cx": (x0 + x1) / 2, "cy": (y0 + y1) / 2, "col": col, "pts": a})
    return recs


def is_gray(c, tol=0.02):
    return all(abs(v - GRAY) < tol for v in c)


def is_black(c, tol=0.02):
    return all(v < tol for v in c)


def pdf_streams(path):
    """Yield (obj number, decompressed bytes) for every Flate stream of a PDF (data only)."""
    d = path.read_bytes()
    for m in re.finditer(rb"(\d+) 0 obj", d):
        s = d.find(b"stream", m.end())
        e = d.find(b"endobj", m.end())
        if s < 0 or s > e:
            continue
        head = d[m.end():s]
        if b"/Image" in head or b"FlateDecode" not in head:
            continue
        st = s + 6
        st += 2 if d[st:st + 2] == b"\r\n" else (1 if d[st:st + 1] == b"\n" else 0)
        try:
            yield int(m.group(1)), zlib.decompressobj().decompress(d[st:d.find(b"endstream", st)])
        except zlib.error:
            continue


def linfit(px, val):
    px, val = np.asarray(px, float), np.asarray(val, float)
    A = np.vstack([px, np.ones_like(px)]).T
    (a, b), *_ = np.linalg.lstsq(A, val, rcond=None)
    resid = val - (a * px + b)
    return a, b, float(np.abs(resid).max())


def cluster(vals, tol):
    vals = sorted(vals)
    groups = []
    for v in vals:
        if groups and v - groups[-1][-1] <= tol:
            groups[-1].append(v)
        else:
            groups.append([v])
    return [float(np.mean(g)) for g in groups]


# --------------------------------------------------------------------------------------
# Panel extraction
# --------------------------------------------------------------------------------------
def extract_panel(recs, frame, yvals, xvals, ytick_sel, xtick_sel, marker_sel, cap_w, label):
    """frame = (x0, y0, x1, y1) of the plotting area in page coordinates."""
    fx0, fy0, fx1, fy1 = frame
    inside = [r for r in recs if r["x0"] > fx0 - 8 and r["x1"] < fx1 + 8
              and r["y0"] > fy0 - 12 and r["y1"] < fy1 + 8]
    # ---- axis calibration from tick marks
    yt = cluster([r["cy"] for r in inside if ytick_sel(r)], 0.2)
    xt = cluster([r["cx"] for r in inside if xtick_sel(r)], 0.2)
    assert len(yt) == len(yvals), (label, "y ticks", yt)
    assert len(xt) == len(xvals), (label, "x ticks", xt)
    ay, by, ry = linfit(yt, yvals)
    ax_, bx, rx = linfit(xt, xvals)
    cal = {"y_ticks_pt": yt, "y_vals": yvals, "x_ticks_pt": xt, "x_vals": xvals,
           "y_per_pt": ay, "y_off": by, "y_resid": ry, "x_per_pt": ax_, "x_off": bx, "x_resid": rx}
    to_y = lambda py: ay * py + by
    to_x = lambda px: ax_ * px + bx

    # ---- control markers (series-specific shape), skip legend entries (not on a tick x)
    marks = {}
    for r in inside:
        if not marker_sel(r):
            continue
        day = to_x(r["cx"])
        if abs(day - round(day)) > 0.02 or not (fy0 - 3 <= r["cy"] <= fy1):
            continue  # legend symbol or stray
        d = int(round(day))
        marks.setdefault(d, []).append(r["cy"])
    marks = {d: float(np.mean(v)) for d, v in sorted(marks.items())}

    # ---- grey error bars: first drawing run = first series (control); split at x restart
    caps = [r for r in inside if is_gray(r["col"]) and r["h"] < 0.5 and abs(r["w"] - cap_w) < 0.4]
    caps.sort(key=lambda r: (r["idx"], r["k"]))
    split = None
    for i in range(1, len(caps)):
        if caps[i]["cx"] < caps[i - 1]["cx"] - 5:  # x jumps back to day 0 -> second series
            split = i
            break
    run1 = caps[:split] if split else caps
    run2 = caps[split:] if split else []
    def bars(run):
        b = {}
        for r in run:
            d = int(round(to_x(r["cx"])))
            b.setdefault(d, []).append(r["cy"])
        return {d: (min(v), max(v)) for d, v in sorted(b.items())}
    eb1, eb2 = bars(run1), bars(run2)

    rows = []
    for d, ym in marks.items():
        lo, hi = eb1[d]
        mid = (lo + hi) / 2
        rows.append({"day": d, "y_pt": ym, "val": to_y(ym), "sd": (hi - lo) / 2 * ay,
                     "sd_up": (hi - ym) * ay, "sd_dn": (ym - lo) * ay,
                     "eb_mid_val": to_y(mid), "marker_vs_bar": (ym - mid) * ay,
                     "lo_pt": lo, "hi_pt": hi, "x_pt": (d - bx) / ax_})
    return rows, cal, eb2


def fmt(v, nd=3):
    return f"{v:.{nd}f}"


def main():
    for p in (ARTICLE_PDF, AF1_PDF, FIG1_JPG):
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        print(f"{p.name}: {p.stat().st_size} bytes sha256 {h}")

    results = {}

    # ===================== Fig 1 (MG1) from the article PDF =====================
    fig1_stream = None
    for num, c in pdf_streams(ARTICLE_PDF):
        if b"354.05301 195.019 cm" in c:
            fig1_stream = (num, c)
            break
    assert fig1_stream, "Fig 1 drawing not found in article PDF"
    print("Fig 1 content stream object:", fig1_stream[0])
    paths1 = interpret(fig1_stream[1])
    recs1 = flat(paths1)
    frame1 = (354.05, 194.65, 528.34, 303.80)
    rows1, cal1, og1 = extract_panel(
        recs1, frame1,
        yvals=list(range(0, 15, 2)), xvals=list(range(0, 13)),
        ytick_sel=lambda r: is_black(r["col"]) and r["op"] == "f" and 2.3 < r["w"] < 2.7
        and 0.6 < r["h"] < 0.8 and 354 < r["cx"] < 357,
        xtick_sel=lambda r: is_black(r["col"]) and r["op"] == "f" and 0.6 < r["w"] < 0.8
        and 2.3 < r["h"] < 2.7 and 195 < r["cy"] < 197,
        # control = filled circle (4 Bezier curves, ~3.07 pt); OG triangles are larger polygons
        marker_sel=lambda r: r["op"] == "f" and is_black(r["col"]) and r["ncurve"] == 4
        and abs(r["w"] - 3.07) < 0.1 and abs(r["h"] - 3.07) < 0.1,
        cap_w=2.74, label="Fig1")
    results["MG1"] = (rows1, cal1, recs1, frame1)

    # ===================== Additional file 1 (MG2 top, MG3 bottom) =====================
    (num, c), = [(n, c) for n, c in pdf_streams(AF1_PDF) if b"(G2-C)" in c and b"(G3-C)" in c]
    print("AF1 content stream object:", num)
    paths2 = interpret(c)
    recs2 = flat(paths2)
    frames = {"MG2": (203.22, 561.9, 442.98, 710.22), "MG3": (202.14, 334.26, 442.98, 481.5)}
    for ser, fr in frames.items():
        ax0, ay0 = fr[0], fr[1]
        rows, cal, og = extract_panel(
            recs2, fr,
            yvals=list(range(0, 13, 2)), xvals=list(range(0, 11)),
            ytick_sel=lambda r, ax0=ax0: r["op"] == "S" and is_black(r["col"]) and r["h"] < 0.01
            and abs(r["x0"] - ax0) < 0.05 and abs(r["w"] - 3.48) < 0.05,
            xtick_sel=lambda r, ay0=ay0: r["op"] == "S" and is_black(r["col"]) and r["w"] < 0.01
            and abs(r["y0"] - ay0) < 0.05 and abs(r["h"] - 3.6) < 0.05,
            # control = circle (4 Bezier curves), filled
            marker_sel=lambda r: r["op"] == "f" and r["ncurve"] == 4 and abs(r["w"] - 5.04) < 0.1,
            cap_w=4.5, label=ser)
        # cross-check: first black polyline with >= 10 vertices = control line
        polys = [r for r in recs2 if r["op"] == "S" and r["n"] >= 10 and fr[0] - 2 < r["x0"]
                 and r["x1"] < fr[2] + 2 and fr[1] - 2 < r["y0"] and r["y1"] < fr[3] + 2]
        polys.sort(key=lambda r: r["idx"])
        pl = polys[0]["pts"]
        for row in rows:
            j = int(np.argmin(np.abs(pl[:, 0] - row["x_pt"])))
            row["line_vs_marker"] = (pl[j, 1] - row["y_pt"]) * cal["y_per_pt"]
        results[ser] = (rows, cal, recs2, fr)

    # ===================== report calibration + values =====================
    tol = {}
    for ser, (rows, cal, _, _) in results.items():
        print(f"\n== {ser}: y = {cal['y_per_pt']:.6f} * pt + {cal['y_off']:.4f} "
              f"(ticks {['%.2f' % v for v in cal['y_ticks_pt']]}, max resid {cal['y_resid']:.4f} units); "
              f"x = {cal['x_per_pt']:.6f} * pt + {cal['x_off']:.4f} (max resid {cal['x_resid']:.4f} d)")
        dev = []
        for r in rows:
            extra = f" line-marker {r['line_vs_marker']:+.3f}" if "line_vs_marker" in r else ""
            print(f"  day {r['day']:2d}: {r['val']:.3f}  SD {r['sd']:.3f} (up {r['sd_up']:.3f} / dn "
                  f"{r['sd_dn']:.3f}); marker-bar {r['marker_vs_bar']:+.3f}{extra}")
            dev.append(abs(r["marker_vs_bar"]))
            if "line_vs_marker" in r:
                dev.append(abs(r["line_vs_marker"]))
            dev.append(abs(r["sd_up"] - r["sd_dn"]) / 2)
        tol[ser] = max(0.01, float(np.ceil(max(dev) * 100) / 100))
        print(f"  tolerance (max deviation between encodings, floor 0.01): +/-{tol[ser]:.2f}")

    write_csv(results, tol)
    overlay(results)


# --------------------------------------------------------------------------------------
DOI = "https://doi.org/10.1186/s12870-015-0634-y"
LAB = "Guiqin Qu lab, College of Food Science and Nutritional Engineering, China Agricultural University, Beijing"
HEAD = ["Fruit", "Time (days)", "Ethylene (µL/kg/h)", "Temp (°C)", "Std Dev", "Reference",
        "Image Available?", "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID",
        "Measurement ID", "Image Match", "Image QC", "Image Source", "Source URL", "Figure",
        "Original value", "Original units", "Conversion", "Error type", "n", "Colour metric",
        "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]

COMMON_NOTE = ("AC WT (seed from J. Giovannoni, BTI), greenhouse Xiaotangshan, Beijing, 25/20 C; fruit picked "
               "with pedicel by DAP, washed in ddH2O, air-dried, equilibrated at 25 C overnight, then staged by "
               "own ethylene rate (MG1 0-0.1, MG2 0.1-0.4, MG3 0.4-0.7 nL g-1 h-1). Pedicel removed just before "
               "treatment; MOCK control = 'control solution' (OG-preparation procedure without PGA: 0.1 M Na "
               "acetate pH 4.4 with heat-inactivated PME/PG) vacuum-infiltrated through the stem scar "
               "(-0.02 MPa, 2 min, 10 min hold), surplus blotted; storage in ventilated constant 25 C room. "
               "Assay: each fruit sealed 1 h in 300 mL jar at 25 C, 1 mL headspace, GC-FID (Shimadzu). "
               "Day 0 plotted point = pre-treatment staging value (consistent with stage ranges); text says "
               "daily measurements start 1 d after treatment. Same-fruit repeated measures not stated; "
               "methods also mention daily destructive pericarp sampling (ambiguous). ")
SERIES = {
    "MG1": dict(fig="Fig 1", did="MA16-F1-MG1", n=12, dap="39 DAP",
                note="Fig 1 legend: SD, n = 12. d0-d1 markers lie on the x axis (0.002 = 0 within tolerance, "
                     "SD bars of zero length). Control lags OG by ~3 d (OG peak ~8 at d4-6). "
                     "Mock-infiltrated MG1 controls show a wound/infiltration transient (Fig 5, peak at 5 h) "
                     "before the daily series. Values read from PDF vector paths.",
                appl="Core - only 25 C constant AC MG daily curve to d11 with n=12; caveat: mock vacuum infiltration + pedicel removal"),
    "MG2": dict(fig="Additional file 1 (top panel)", did="MA16-AF1-MG2", n=6, dap="DAP not stated",
                note="Additional file 1 legend: SD, n = 6 (not 12). Panel ends at d9 (x axis 0-10). "
                     "Values read from PDF vector paths.",
                appl="Support - n=6, staged as already 0.1-0.4 at harvest, d1 already ~3.3 (onset under way); mock infiltrated"),
    "MG3": dict(fig="Additional file 1 (bottom panel)", did="MA16-AF1-MG3", n=6, dap="DAP not stated",
                note="Additional file 1 legend: SD, n = 6 (not 12). Panel ends at d9 (x axis 0-10). "
                     "Values read from PDF vector paths.",
                appl="Support - n=6, staged as already 0.4-0.7 at harvest (onset under way); mock infiltrated"),
}


def write_csv(results, tol):
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(HEAD)
        for ser, (rows, cal, _, _) in results.items():
            meta = SERIES[ser]
            for r in rows:
                t = r["day"]
                v = round(r["val"], 3)  # MG1 d0/d1 markers sit on the x axis: 0.002 = 0 within tolerance
                sd = round(r["sd"], 3)
                mid = "ECLN-" + hashlib.sha1(f"{meta['did']}|{t:g}|{ser}".encode()).hexdigest()[:12]
                photo = t in (1, 3, 5, 7)
                w.writerow([
                    "Tomato Ailsa Craig WT", f"{t:g}", f"{v:.3f}", "25", f"{sd:.3f}",
                    f"Ma et al. (2016) — {meta['fig']} {ser} control",
                    "No",
                    f"Days after mock (control-solution) vacuum infiltration of fruit detached at {ser} "
                    f"({meta['dap']}); day 0 = treatment day",
                    f"Ma 2016 | Ailsa Craig WT | mock vacuum-infiltrated control ({ser}) | 25 °C | {meta['fig']}",
                    COMMON_NOTE + meta["note"],
                    "",
                    meta["did"], mid,
                    "Representative only" if photo else "None",
                    ("Fig 2a photo of this treatment/stage at this day (uncalibrated JPEG, no colour card); "
                     "not analysed") if photo else "No photo for this day",
                    "", DOI, meta["fig"], f"{r['val']:.3f}", "nL·g-1FW·h-1",
                    "x1 (nL g-1 FW h-1 = µL kg-1 h-1)", f"SD, n = {meta['n']} fruit", str(meta["n"]),
                    "", "",
                    "Vector PDF path coordinates (marker centre; error-bar caps); linear tick calibration",
                    f"{tol[ser]:.2f}", LAB, meta["appl"]])
    print("wrote", OUT_CSV)


def overlay(results):
    img = cv2.cvtColor(cv2.imdecode(np.fromfile(str(FIG1_JPG), np.uint8), cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)
    g = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    # raster calibration (independent of the PDF): inward tick marks of the PMC JPEG
    yrows = cluster([r for r in range(20, 175) if g[r, 69] < 128 and g[r, 73] > 180], 1.5)
    xcols = cluster([c for c in range(130, 350) if g[184, c] < 128 and g[181, c] > 180], 1.5)
    y_axis = float(np.mean([r for r in range(180, 192) if (g[r, 100:300] < 128).mean() > 0.9]))
    x_axis = float(np.mean([c for c in range(60, 70) if (g[20:170, c] < 128).mean() > 0.9]))
    yp = [y_axis] + yrows  # yrows top->bottom = high->low values
    yv = [0] + [2 * k for k in range(len(yrows), 0, -1)]
    ay, by, ry = linfit(yp, yv)
    xp = [x_axis] + xcols
    xv = [0] + list(range(3, 3 + len(xcols)))
    ax_, bx, rx = linfit(xp, xv)
    print(f"\nPMC JPEG calibration: y tick rows {[round(v, 1) for v in yp]} -> {yv} (resid {ry:.3f}); "
          f"x tick cols {[round(v, 1) for v in xp]} -> {xv} (resid {rx:.3f})")

    fig, axs = plt.subplots(2, 2, figsize=(13, 9))
    # (a) Fig 1 vector re-render
    for k, ser in enumerate(["MG1", "MG2", "MG3"]):
        rows, cal, recs, fr = results[ser]
        a = axs.flat[[0, 2, 3][k]]
        for r in recs:
            if not (fr[0] - 25 < r["cx"] < fr[2] + 5 and fr[1] - 20 < r["cy"] < fr[3] + 8):
                continue
            col = tuple(min(1, max(0, v)) for v in r["col"])
            p = r["pts"]
            if r["op"] in ("f", "B") and len(p) > 2:
                a.fill(p[:, 0], p[:, 1], color=col, lw=0, alpha=0.8)
            else:
                a.plot(p[:, 0], p[:, 1], color=col, lw=0.6)
        inv = lambda v, cal=cal: (v - cal["y_off"]) / cal["y_per_pt"]
        for r in rows:
            xp_, yp_ = r["x_pt"], inv(r["val"])
            a.plot(xp_, yp_, "o", mfc="none", mec="red", ms=9, mew=1.2)
            a.plot([xp_ + 2.5] * 2, [inv(r["val"] - r["sd"]), inv(r["val"] + r["sd"])], color="red", lw=1.2)
        if ser != "MG1":  # AF1 text is real PDF text (not paths): label ticks from the calibration
            for yt, yv_ in zip(cal["y_ticks_pt"], cal["y_vals"]):
                a.text(fr[0] - 6, yt, str(yv_), ha="right", va="center", fontsize=8)
            for xt, xv_ in zip(cal["x_ticks_pt"], cal["x_vals"]):
                if xv_ < 10:
                    a.text(xt, fr[1] - 6, str(xv_), ha="center", va="top", fontsize=8)
        a.set_xlim(fr[0] - 25, fr[2] + 5); a.set_ylim(fr[1] - 20, fr[3] + 8); a.set_aspect("equal")
        src = "Fig 1, article PDF" if ser == "MG1" else "Additional file 1 PDF (legend: circle = Control, triangle = OGs)"
        a.set_title(f"{ser} control - {src}\nre-rendered vector paths (black/grey) + extracted mean (red ring), "
                    f"mean +/- SD (red bar, offset right)", fontsize=9)
        a.set_xticks([]); a.set_yticks([])
    # (b) Fig 1 on the independent PMC raster
    a = axs.flat[1]
    a.imshow(img)
    rows = results["MG1"][0]
    for r in rows:
        px = (r["day"] - bx) / ax_
        py = (r["val"] - by) / ay
        a.plot(px, py, "o", mfc="none", mec="red", ms=8, mew=1.2)
        a.plot([px + 3] * 2, [(r["val"] - r["sd"] - by) / ay, (r["val"] + r["sd"] - by) / ay], color="red", lw=1)
    a.set_title("MG1 control on independent PMC JPEG (own tick calibration);\n"
                "control = filled circles, OG = triangles", fontsize=9)
    a.set_xticks([]); a.set_yticks([])
    fig.suptitle("MA16 (Ma et al. 2016) - extracted CONTROL series QA overlay", fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT_PNG, dpi=150)
    print("wrote", OUT_PNG)
    # quantitative raster check: darkest-blob centre near each predicted point (+/-4 px)
    dev = []
    for r in rows:
        px = (r["day"] - bx) / ax_
        py = (r["val"] - by) / ay
        x0, y0 = int(round(px)), int(round(py))
        win = g[max(0, y0 - 4):y0 + 5, max(0, x0 - 3):x0 + 4].astype(float)
        wts = (255 - win) ** 2
        ys = np.arange(max(0, y0 - 4), max(0, y0 - 4) + win.shape[0])
        cy = float((wts.sum(1) * ys).sum() / wts.sum())
        dev.append((r["day"], (cy - py) * ay))
    print("raster check (data units, + = raster marker higher):",
          ", ".join(f"d{d}:{-v:+.2f}" for d, v in dev))


if __name__ == "__main__":
    main()
