"""C114 pass 1: WT bars, Fig 6C of 10.1093/plphys/kiad425 (whole fruit harvested at breaker).

Pass-1 method (DIGITISATION_SPEC.md): grey/low-saturation colour mask for the WT bar fill,
dark-pixel masks for error-bar caps, individual-fruit dots and y-axis ticks.
AI-written (Claude), 2026-12-13.

Run: python -I scripts/micro_tom/C114_pass1.py
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import cv2  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\micro-tom-f6191f")
BASE = ROOT / "data" / "experimental" / "micro_tom"
FIG = BASE / "source_figures" / "C114" / "kiad425f6.jpg"
OUT_CSV = BASE / "digitised" / "C114_pass1.csv"
OUT_PNG = BASE / "digitised" / "C114_pass1_overlay.png"

# Panel C plot region in the PMC image (760 x 732 px)
X0, X1, Y0, Y1 = 60, 250, 265, 470
TICK_LABELS = [30, 20, 10, 0]  # y-axis labels, top to bottom
CATEGORIES = [("B", 0), ("B+3", 3)]  # x labels; days after harvest at breaker


def centroid(weights, rows):
    w = np.asarray(weights, float)
    return float((np.asarray(rows, float) * w).sum() / w.sum())


def longest_run(boolrow):
    best = cur = 0
    for v in boolrow:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best


def main():
    img = cv2.imread(str(FIG))
    if img is None:
        sys.exit(f"cannot read {FIG}")
    bgr = img.astype(int)
    grey = bgr.mean(axis=2)
    sat = bgr.max(axis=2) - bgr.min(axis=2)
    roi = grey[Y0:Y1, X0:X1]
    axis_x = X0 + int(np.argmax((roi < 120).sum(axis=0)))
    axis_y = Y0 + int(np.argmax((roi < 120).sum(axis=1)))

    # ticks: darkness in the 4 columns left of the y axis; centroid over +/-1 row
    prof = (255 - grey[:, axis_x - 4:axis_x]).mean(axis=1)
    peaks = [y for y in range(Y0, Y1) if prof[y] > 100 and prof[y] >= prof[y - 1] and prof[y] >= prof[y + 1]]
    merged = []
    for p in peaks:
        if merged and p - merged[-1] <= 2:
            continue
        merged.append(p)
    tick_rows = [centroid(prof[p - 1:p + 2], range(p - 1, p + 2)) for p in merged]
    if len(tick_rows) != len(TICK_LABELS):
        sys.exit(f"expected {len(TICK_LABELS)} ticks, found {tick_rows}")
    slope, intercept = np.polyfit(tick_rows, TICK_LABELS, 1)
    resid = np.array(TICK_LABELS) - (slope * np.array(tick_rows) + intercept)
    print(f"y axis column {axis_x}, x axis row {axis_y}")
    print("ticks (row -> label):", [(round(r, 2), v) for r, v in zip(tick_rows, TICK_LABELS)])
    print(f"tick spacing px {np.round(np.diff(tick_rows), 2)} (equal -> linear axis)")
    print(f"value = {slope:.5f} * row + {intercept:.4f}; 1 px = {abs(slope):.4f} nL/g/h; "
          f"max |residual| = {np.abs(resid).max():.4f}")

    def val(row):
        return slope * row + intercept

    # WT fill: neutral dark grey (legend swatch ~ 91,92,88); teal and pink bars are saturated
    mask = ((grey > 70) & (grey < 130) & (sat < 15)).astype(np.uint8)
    mask[:Y0] = 0
    mask[axis_y:] = 0
    mask[:, :axis_x + 2] = 0
    mask[:, X1:] = 0
    # join the two halves of a bar split by the black whisker line
    joined = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((1, 7), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(joined, connectivity=4)
    bars = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= 60
            and stats[i, cv2.CC_STAT_TOP] + stats[i, cv2.CC_STAT_HEIGHT] >= axis_y - 2]  # bars stand on the axis
    bars.sort(key=lambda i: stats[i, cv2.CC_STAT_LEFT])
    print("WT components (left, top, w, h, area):", [tuple(int(v) for v in stats[i, :5]) for i in bars])
    if len(bars) != len(CATEGORIES):
        sys.exit(f"expected {len(CATEGORIES)} WT bars, found {len(bars)}")

    overlay = cv2.resize(img, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    out = []
    for (label, day), i in zip(CATEGORIES, bars):
        left, top, w, h = (int(v) for v in stats[i, :4])
        cols = np.arange(left, left + w)
        fill = float(np.median(grey[(lab == i) & (mask == 1)]))
        comp_top = int(top)
        # contrast-dark pixels: black marks are < 150 on white and < fill - 40 on the grey fill
        inside = np.zeros_like(mask, dtype=bool)
        inside[comp_top:axis_y, left:left + w] = (lab[comp_top:axis_y, left:left + w] == i)
        dark = np.where(inside, grey < fill - 40, grey < 150)
        dark[axis_y - 1:] = False
        # whisker: the 1-2 columns in the span with most dark pixels; xc = their centre
        counts = dark[Y0:axis_y, cols].sum(axis=0)
        wcols = cols[counts >= 0.6 * counts.max()]
        xc = float(wcols.mean())
        xl, xr = int(np.floor(xc)), int(np.ceil(xc))
        # bar top edge per column (sub-pixel by partial coverage of the row above the first full row);
        # the first full row must start a run of >= 3 fill-coloured rows
        edges = []
        for x in cols:
            if xl - 3 <= x <= xr + 3 or x in (cols[0], cols[-1]):
                continue
            col = grey[:, x]
            near = np.abs(col - fill) < 25
            r = next((y for y in range(comp_top - 2, axis_y - 3) if near[y] and near[y + 1] and near[y + 2]), None)
            if r is None:
                continue
            above = col[r - 1]
            if above < fill - 30 or col[r - 2] < 200:  # a dot or line touches the edge: skip column
                continue
            f = np.clip((255 - above) / (255 - fill), 0, 1)
            edges.append(r - 0.5 - f)
        edge = float(np.median(edges))
        spread = float(np.percentile(edges, 90) - np.percentile(edges, 10))
        # caps: dark horizontal line through the whisker reaching >= 4 px beyond it on both sides
        cap_rows = [y for y in range(Y0, axis_y - 1)
                    if dark[y, xl - 4:xr + 5].all()]
        groups = []
        for y in cap_rows:
            if groups and y - groups[-1][-1] <= 1:
                groups[-1].append(y)
            else:
                groups.append([y])
        caps = []
        for gr in groups:
            rr = list(range(gr[0] - 1, gr[-1] + 2))
            bg = [fill if inside[y, xl - 4] else 255.0 for y in rr]
            wts = [max(0.0, bgv - grey[y, xl - 4:xr + 5].mean()) for y, bgv in zip(rr, bg)]
            caps.append(centroid(wts, rr))
        up = [c for c in caps if c < edge - 1]
        lo = [c for c in caps if c > edge + 1]
        cap_up = min(up) if up else None
        cap_lo = max(lo) if lo else None
        v = val(edge)
        sd_up = val(cap_up) - v if cap_up is not None else float("nan")
        sd_lo = v - val(cap_lo) if cap_lo is not None else float("nan")
        # individual-fruit dots: dark blobs near the whisker after removing the whisker line and caps
        dm = dark.copy()
        for y in range(Y0, axis_y):
            row = dm[y, left - 3:left + w + 3]
            if row.sum() <= (xr - xl + 2):  # only the whisker itself in this row
                dm[y, xl - 1:xr + 2] = False
        for gr in groups:
            for y in gr:
                if dm[y, xl - 6:xr + 7].sum() <= (xr - xl + 13):  # pure cap row (no dot widening it)
                    dm[y, xl - 6:xr + 7] = False
        r0 = int((cap_up if cap_up is not None else edge) - 20)  # dots lie near the error bar; letters sit higher
        sub = dm[r0:axis_y, left - 3:left + w + 3].astype(np.uint8)
        sub = cv2.morphologyEx(sub, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        k, dl, ds, dc = cv2.connectedComponentsWithStats(sub, connectivity=8)
        blobs = [(int(ds[j, cv2.CC_STAT_AREA]), r0 + dc[j][1], left - 3 + dc[j][0]) for j in range(1, k)
                 if ds[j, cv2.CC_STAT_AREA] >= 8 and ds[j, cv2.CC_STAT_HEIGHT] <= 14]
        ref = 20.0  # area of an isolated dot (about 5 px across) at this resolution
        est = sum(max(1, int(round(a / ref))) for a, _, _ in blobs)
        dot_vals = sorted(round(val(yc), 2) for _, yc, _ in blobs)
        xc_print = xc
        print(f"{label}: cols {left}-{left + w - 1}, whisker col {xc_print}, fill grey {fill:.0f}; edge row {edge:.2f} "
              f"(10-90% spread {spread:.2f} px over {len(edges)} cols) -> {v:.3f}; caps {np.round(caps, 2)}; "
              f"SD up {sd_up:.3f}, SD down {sd_lo:.3f}; dot blobs {len(blobs)} (areas {[a for a, _, _ in blobs]}), "
              f"separable blobs (incomplete count); blob values {dot_vals}")
        out.append(dict(label=label, day=day, x=xc, edge=edge, v=v, sd_up=sd_up, sd_lo=sd_lo,
                        blobs=len(blobs), est=est, dot_vals=dot_vals))
        X, Ye = int(round((xc + 0.5) * 4)), int(round((edge + 0.5) * 4))
        cv2.line(overlay, ((left) * 4, Ye), ((left + w) * 4, Ye), (0, 0, 255), 2)
        cv2.circle(overlay, (X, Ye), 8, (0, 0, 255), 2)
        for c in (cap_up, cap_lo):
            if c is not None:
                Yc = int(round((c + 0.5) * 4))
                cv2.line(overlay, (X - 30, Yc), (X + 30, Yc), (0, 170, 0), 2)
        for _, yc, xcb in blobs:
            cv2.circle(overlay, (int(round((xcb + 0.5) * 4)), int(round((yc + 0.5) * 4))), 12, (255, 0, 0), 1)
        cv2.putText(overlay, f"{v:.2f}", ((left + w + 1) * 4, Ye + 6), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    for tr in tick_rows:
        Y = int(round((tr + 0.5) * 4))
        cv2.line(overlay, ((axis_x - 5) * 4, Y), ((axis_x + 4) * 4, Y), (255, 0, 255), 2)
    cv2.imwrite(str(OUT_PNG), overlay[(Y0 - 25) * 4:(axis_y + 20) * 4, 0:(X1 + 10) * 4])

    tol = round(1.0 * abs(slope), 3)
    header = ["series_id", "doi", "figure", "curve_label", "time_value", "time_unit", "time_origin", "time_days",
              "value_original", "unit_original", "ethylene_uL_kg_h", "conversion", "err_type",
              "err_value_original", "n_fruit", "storage_temp_C", "temp_stated", "x_px", "y_px",
              "tolerance_original", "notes"]
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(header)
        for o in out:
            wr.writerow([
                "C114", "10.1093/plphys/kiad425", "Fig 6C", "WT (dark grey bar, first in each group)",
                o["label"], "stage label (days after breaker)", "harvest at breaker (B = day 0)", o["day"],
                round(o["v"], 3), "nL g-1 h-1", round(o["v"], 3), "nL g-1 h-1 = uL kg-1 h-1 (factor 1)",
                "SD", round(o["sd_up"], 3), "", "", "no", o["x"], round(o["edge"], 2), tol,
                "bar chart; value = top edge of grey fill (no outline); error = upper cap minus bar top; "
                f"lower cap gives {o['sd_lo']:.3f} (check); x categorical, time from label (B+3 assumed 3 d after "
                f"harvest); n not stated: individual-fruit dots overlap at this resolution (mask found "
                f"{o['blobs']} separable blobs; zoomed visual count roughly 5-6 per bar, unreliable); "
                "temperature not stated for this experiment",
            ])
    print(f"wrote {OUT_CSV} and {OUT_PNG}; tolerance +/-{tol} nL/g/h (1 px)")


if __name__ == "__main__":
    main()
