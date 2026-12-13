"""Shared helpers for the pass-1 digitisation of C064a (Fig 1C) and C064b (Fig 6B).

Tobaruela et al. 2021, Front. Plant Sci. 12:765897 (DOI 10.3389/fpls.2021.765897).
AI-written (Claude), 2026-12-13. Pass 1 = colour/shape masks (DIGITISATION_SPEC.md).

Method (both panels): the control (CTRL) curve is a straight-segment line plot with one
vertex per measurement day. A colour mask (black, low saturation) isolates CTRL-like
pixels; for every day-to-day segment an exhaustive search finds the straight path with
the highest mask coverage in the segment interior (away from markers and error bars,
which sit on the day columns), then a robust least-squares fit to per-column stroke
centroids refines it. Each vertex is the average of the two adjacent segment fits
evaluated on the day column (their disagreement goes into the tolerance). Error bars
are read on the day column as the black run through the vertex.
"""
import sys

sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import csv  # noqa: E402

import cv2  # noqa: E402
import numpy as np  # noqa: E402

COLUMNS = [
    "series_id", "doi", "figure", "curve_label", "time_value", "time_unit", "time_origin",
    "time_days", "value_original", "unit_original", "ethylene_uL_kg_h", "conversion",
    "err_type", "err_value_original", "n_fruit", "storage_temp_C", "temp_stated", "x_px",
    "y_px", "tolerance_original", "notes",
]


def runs(idx):
    """Group sorted integer indices into (start, end) runs."""
    out = []
    start = prev = None
    for i in idx:
        i = int(i)
        if start is None:
            start = prev = i
        elif i == prev + 1:
            prev = i
        else:
            out.append((start, prev))
            start = prev = i
    if start is not None:
        out.append((start, prev))
    return out


def tick_centres(gray, axis, band, lo, hi, thr=100, frac=0.6):
    """Centres of dark tick marks. axis='x': band = rows (r0, r1), scan columns lo..hi.
    axis='y': band = columns (c0, c1), scan rows lo..hi."""
    dark = gray < thr
    if axis == "x":
        prof = dark[band[0]:band[1], lo:hi].sum(0)
        n = band[1] - band[0]
    else:
        prof = dark[lo:hi, band[0]:band[1]].sum(1)
        n = band[1] - band[0]
    idx = np.where(prof > frac * n)[0] + lo
    return [(a + b) / 2.0 for a, b in runs(idx)]


def fit_axis(px, vals):
    """Linear pixel->data fit. Returns (slope, intercept, residuals_in_data_units)."""
    px = np.asarray(px, float)
    vals = np.asarray(vals, float)
    slope, intercept = np.polyfit(px, vals, 1)
    resid = vals - (slope * px + intercept)
    return slope, intercept, resid


def log_check(px, vals):
    """Compare linear vs log fit residuals (log only possible for positive values)."""
    px = np.asarray(px, float)
    vals = np.asarray(vals, float)
    lin = np.abs(fit_axis(px, vals)[2]).max()
    pos = vals > 0
    if pos.sum() >= 3:
        s, i = np.polyfit(px[pos], np.log10(vals[pos]), 1)
        logres = np.abs(vals[pos] - 10 ** (s * px[pos] + i)).max()
    else:
        logres = float("nan")
    return lin, logres


def segment_fit(black, unknown, xa, xb, ylo, yhi, tol=2, t0=0.15, t1=0.85, ns=60,
                step=2, thick=8, min_valid=0.3):
    """Best straight path from (xa, yA) to (xb, yB) through the black mask.

    Returns dict with yA, yB (refined), coverage (coarse best), n_centroids, rms_px,
    second_best (best coverage of a path whose endpoints differ by > 3*thick)."""
    H, W = black.shape
    bd = cv2.dilate(black.astype(np.uint8), np.ones((2 * tol + 1, 1), np.uint8)) > 0
    xs = np.round(np.linspace(xa + t0 * (xb - xa), xa + t1 * (xb - xa), ns)).astype(int)
    t = ((xs - xa) / float(xb - xa)).astype(np.float32)
    hitc = bd[:, xs]
    unkc = unknown[:, xs]
    ys = np.arange(ylo, yhi, step).astype(np.float32)
    best = (-1.0, None, None)
    cov_all = np.zeros((len(ys), len(ys)), np.float32)
    for i0 in range(0, len(ys), 10):   # small chunks keep memory low
        yA = ys[i0:i0 + 10].astype(np.float32)
        y = np.rint(yA[:, None, None] + t[None, None, :] * (ys[None, :, None] - yA[:, None, None]))
        y = np.clip(y.astype(np.int32), 0, H - 1)
        cols = np.broadcast_to(np.arange(ns), y.shape)
        hit = hitc[y, cols]
        unk = unkc[y, cols]
        nvalid = (~unk).sum(-1)
        cov = (hit & ~unk).sum(-1) / np.maximum(nvalid, 1)
        cov[nvalid < min_valid * ns] = 0
        cov_all[i0:i0 + 10] = cov
    ia, ib = np.unravel_index(np.argmax(cov_all), cov_all.shape)
    covmax = float(cov_all[ia, ib])
    yA0, yB0 = float(ys[ia]), float(ys[ib])
    # competing path: endpoints far from the best one
    YA, YB = np.meshgrid(ys, ys, indexing="ij")
    far = (np.abs(YA - yA0) > 3 * thick) | (np.abs(YB - yB0) > 3 * thick)
    second = float(cov_all[far].max()) if far.any() else 0.0
    # refinement: centroid of the black run nearest the coarse path in every column
    xr = np.arange(int(np.ceil(xa + t0 * (xb - xa))), int(np.floor(xa + t1 * (xb - xa))) + 1)
    slope0 = (yB0 - yA0) / float(xb - xa)
    maxrun = thick * np.sqrt(1 + slope0 ** 2) * 1.8 + 4
    cx, cy = [], []
    for x in xr:
        yp = yA0 + slope0 * (x - xa)
        lo, hi = int(max(0, yp - maxrun)), int(min(H, yp + maxrun + 1))
        col = black[lo:hi, x]
        if unknown[int(np.clip(round(yp), 0, H - 1)), x]:
            continue
        rr = runs(np.where(col)[0] + lo)
        if not rr:
            continue
        cands = [(abs((a + b) / 2 - yp), a, b) for a, b in rr]
        d, a, b = min(cands)
        if d > tol + thick or (b - a + 1) > maxrun:
            continue
        if (b - a + 1) >= 0.8 * thick:
            cx.append(x)
            cy.append((a + b) / 2.0)
            continue
        # partly covered stroke (another line drawn on top): take the visible edge and
        # move half a stroke width towards the covering line
        run_full = thick * np.sqrt(1 + slope0 ** 2)
        above = unknown[max(a - 2, 0), x]
        below = unknown[min(b + 2, H - 1), x]
        if above and not below:
            cx.append(x)
            cy.append(b - (run_full - 1) / 2.0)
        elif below and not above:
            cx.append(x)
            cy.append(a + (run_full - 1) / 2.0)
    cx = np.array(cx, float)
    cy = np.array(cy, float)
    rms = float("nan")
    if len(cx) >= 8:
        keep = np.ones(len(cx), bool)
        for _ in range(4):
            s, i = np.polyfit(cx[keep], cy[keep], 1)
            res = cy - (s * cx + i)
            new = np.abs(res) < max(2.0, 2.5 * np.std(res[keep]))
            if new.sum() < 8 or (new == keep).all():
                break
            keep = new
        s, i = np.polyfit(cx[keep], cy[keep], 1)
        rms = float(np.sqrt(np.mean((cy[keep] - (s * cx[keep] + i)) ** 2)))
        yA, yB = s * xa + i, s * xb + i
        ncent = int(keep.sum())
    else:
        yA, yB, ncent = yA0, yB0, len(cx)
    return dict(yA=float(yA), yB=float(yB), coverage=covmax, second_best=second,
                n_centroids=ncent, rms_px=rms, yA0=yA0, yB0=yB0)


def error_bar(black, x, vy, half_extent, band=2, gap=3, cap=2.0):
    """Black run on the day column through the vertex. Returns (top_px, bottom_px,
    up_px, down_px, visible_up, visible_down) with whisker ends at cap-stroke centres."""
    H = black.shape[0]
    colb = black[:, x - band:x + band + 1].any(1)
    v = int(round(vy))
    # walk up / down allowing small gaps
    def walk(direction):
        y, last, miss = v, v, 0
        while 0 < y < H - 1:
            y += direction
            if colb[y]:
                last, miss = y, 0
            else:
                miss += 1
                if miss > gap:
                    break
        return last
    top, bot = walk(-1), walk(+1)
    up = (vy - top) - cap
    dn = (bot - vy) - cap
    return top, bot, up, dn, up > half_extent + 3, dn > half_extent + 3


def is_cap(black, white, x, yend, direction, half=6):
    """True if the whisker end at row yend is a horizontal cap stroke with clean white
    background just beyond it (direction -1 = upper end, +1 = lower end). Rejects ends
    that run into another marker outline or line."""
    H = black.shape[0]
    wide = False
    # yend is the outer edge of the run; the cap stroke lies just inside it
    for r in range(yend, yend + 5) if direction < 0 else range(yend - 4, yend + 1):
        r = int(np.clip(r, 0, H - 1))
        if black[r, x - half:x + half + 1].mean() >= 0.8:
            wide = True
    b = int(np.clip(yend + direction * 6, 1, H - 2))
    clean = white[b - 1:b + 2, x - half:x + half + 1].mean() > 0.6
    return wide and clean


def read_bar(black, white, x, vy, half_ext, shape, unit_px, own=None):
    """Choose the error-bar half-length (data units) for a vertex.

    Rules: a half counts only if it is visible beyond the line/marker and ends in a clean
    cap. Both capped: peak -> upper, valley -> lower (the other run is lengthened by the
    line strokes), otherwise mean if symmetric, smaller if not. One capped: that one.
    None: blank. A half that passes another wide object (marker, cap, crossing line; the
    curve's own strokes, given in `own`, excepted) before its cap is not used.
    Returns (err or None, note, top_px, bottom_px)."""
    top, bot, up, dn, vu, vd = error_bar(black, x, vy, half_ext)

    def obstacle(a, b):
        # any wide black row (other marker, other cap, crossing line) between the stroke
        # and the cap means the whisker may belong to another curve
        for r in range(int(a), int(b) + 1):
            row = black[r, x - 12:x + 13]
            if own is not None:
                row = row & ~own[r, x - 12:x + 13]
            if row.sum() > 9:
                return True
        return False

    ob_u = vu and obstacle(top + 7, vy - half_ext - 2)
    ob_d = vd and obstacle(vy + half_ext + 2, bot - 7)
    cu0 = vu and is_cap(black, white, x, top, -1)
    cd0 = vd and is_cap(black, white, x, bot, +1)
    if (ob_u or ob_d) and cu0 and cd0 and abs(up - dn) <= 0.15 * max(up, dn) + 2:
        upu, dnu = up / unit_px, dn / unit_px
        return (0.5 * (upu + dnu),
                "bar run up %.2f (cap) / down %.2f (cap); other groups' markers or lines lie "
                "inside the run, accepted because both capped halves are symmetric about this "
                "vertex; mean used (attribution moderately certain)" % (upu, dnu), top, bot)
    cu = cu0 and not ob_u
    cd = cd0 and not ob_d
    upu, dnu = up / unit_px, dn / unit_px
    def tag(c, v, ob):
        if c:
            return " (cap)"
        if ob:
            return " (passes another object)"
        return " (no clean cap)" if v else " (inside stroke)"
    desc = "bar run up %.2f%s / down %.2f%s" % (upu, tag(cu, vu, ob_u), dnu, tag(cd, vd, ob_d))
    if cu and cd:
        if shape == "peak" and dn > up:
            return upu, desc + "; peak vertex, upper whisker used", top, bot
        if shape == "valley" and up > dn:
            return dnu, desc + "; valley vertex, lower whisker used", top, bot
        if abs(up - dn) > 0.3 * max(up, dn) + 3:
            return min(upu, dnu), desc + "; asymmetric, smaller half used (possible overlap)", top, bot
        return 0.5 * (upu + dnu), desc + "; mean of halves used", top, bot
    if cu:
        return upu, desc + "; upper whisker used", top, bot
    if cd:
        return dnu, desc + "; lower whisker used", top, bot
    if not vu and not vd:
        return None, desc + "; bar not visible beyond the stroke/marker (SD < ~%.1f)" % (
            half_ext / unit_px + 0.3), top, bot
    return None, desc + "; no whisker end attributable to this curve (overlap), left blank", top, bot


def own_mask(shape, verts, thick, marker_r=0):
    """Mask of the digitised curve's own strokes (and markers) for obstacle tests."""
    m = np.zeros(shape, np.uint8)
    for (xa, ya), (xb, yb) in zip(verts[:-1], verts[1:]):
        cv2.line(m, (int(round(xa)), int(round(ya))), (int(round(xb)), int(round(yb))), 1,
                 int(round(thick + 4)))
    if marker_r:
        for xv, yv in verts:
            cv2.circle(m, (int(round(xv)), int(round(yv))), int(round(marker_r + 2)), 1, -1)
    return m > 0


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in COLUMNS})
