"""Shared pass-2 utilities: image IO, linear calibration fits, ring-fit refinement of
open-marker centres, and overlay drawing. Imported by the per-study pass-2 scripts."""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import csv
import cv2
import numpy as np

ROOT = r"D:\Connor's_Drive\Codex_Editing\data\experimental\ailsa_craig"
FIG = ROOT + r"\source_figures"
OUT = ROOT + r"\verification\pass2"


def load(path, gray=False):
    flag = cv2.IMREAD_GRAYSCALE if gray else cv2.IMREAD_COLOR
    return cv2.imdecode(np.fromfile(path, dtype=np.uint8), flag)


def save(path, img):
    cv2.imencode(".png", img)[1].tofile(path)


def linfit(pix, val):
    """Least-squares value = a*pix + b; returns (a, b, max residual in value units)."""
    pix = np.asarray(pix, float); val = np.asarray(val, float)
    a, b = np.polyfit(pix, val, 1)
    return a, b, float(np.max(np.abs(a * pix + b - val)))


def ring_refine(gray, cx, cy, r_range=(5.5, 8.0), search=3, th=None):
    """Move (cx, cy) within +/-search px to maximise mean darkness on a circle of radius r.
    Returns refined (cx, cy, r, score). Works for open-circle markers partly overlapped."""
    best = (-1, cx, cy, None)
    m = int(search + r_range[1] + 4)
    X0, Y0 = int(cx) - m, int(cy) - m
    dark = (255.0 - gray[Y0:Y0 + 2 * m + 2, X0:X0 + 2 * m + 2].astype(np.float32))
    angs = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    for r in np.arange(r_range[0], r_range[1] + 1e-9, 0.5):
        for dx in np.arange(-search, search + 0.01, 0.5):
            for dy in np.arange(-search, search + 0.01, 0.5):
                xs = cx + dx + r * np.cos(angs) - X0; ys = cy + dy + r * np.sin(angs) - Y0
                v = cv2.remap(dark, xs.astype(np.float32).reshape(1, -1),
                              ys.astype(np.float32).reshape(1, -1), cv2.INTER_LINEAR)
                s = float(v.mean())
                if s > best[0]:
                    best = (s, cx + dx, cy + dy, r)
    return best[1], best[2], best[3], best[0]


def cap_refine(gray, cx, y_guess, half_w=3, search=3, th=140):
    """Refine an error-bar cap row: within +/-search rows of y_guess, pick the row whose
    dark-pixel count over cx-half_w..cx+half_w is largest (darkness-weighted mean of ties)."""
    cx = int(round(cx)); y0 = int(round(y_guess))
    best = []
    for y in range(y0 - search, y0 + search + 1):
        seg = gray[y, cx - half_w:cx + half_w + 1].astype(float)
        best.append((float((255 - seg).sum()), y))
    m = max(b[0] for b in best)
    ys = [y for s, y in best if s >= 0.9 * m]
    return float(np.mean(ys))


def write_csv(path, rows):
    cols = ["Series", "Time (days)", "Ethylene (uL/kg/h)", "Error half-length", "Notes"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([r.get(c, "") for c in cols])


def overlay(img, pts, path, color=(0, 0, 255), bars=None, scale=3, labels=None):
    """Draw crosses at pts (pixel x, y) and optional error-bar ticks (x, ytop, ybot)."""
    big = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    for i, (x, y) in enumerate(pts):
        X, Y = int(round(x * scale)), int(round(y * scale))
        cv2.drawMarker(big, (X, Y), color, cv2.MARKER_CROSS, 4 * scale, 1)
        cv2.circle(big, (X, Y), 2, color, -1)
        if labels:
            cv2.putText(big, labels[i], (X + 6, Y - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
    if bars:
        for (x, yt, yb) in bars:
            if yt is not None and yb is not None:
                X = int(round(x * scale)) + 6
                cv2.line(big, (X, int(yt * scale)), (X, int(yb * scale)), (255, 0, 255), 2)
            for yy in (yt, yb):
                if yy is None:
                    continue
                X, Y = int(round(x * scale)), int(round(yy * scale))
                cv2.line(big, (X - 4 * scale, Y), (X + 4 * scale, Y), (255, 0, 255), 1)
    save(path, big)
