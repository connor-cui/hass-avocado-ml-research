"""Colour pipeline for the H1 test (h1_protocol.json). numpy/scipy/PIL only.

    python colour.py qc        # 20 random segmentation overlays (seed 7) -> qc/ ; NO hue time courses
    python colour.py extract   # per-image hue table -> results/photo_hue.csv
    python colour.py test      # H1 endpoint and decision -> results/h1_result.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".venv" / "Lib" / "site-packages"))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from scipy import ndimage  # noqa: E402

HERE = Path(__file__).resolve().parent
IMG = ROOT / "data" / "external" / "hass_xavier_2024" / "images"
OUT = HERE / "results"
PROTO = json.loads((HERE / "h1_protocol.json").read_text(encoding="utf-8"))
L_FRUIT_MAX, L_SPECULAR, MIN_FRACTION = 80.0, 90.0, 0.02


def srgb_to_lab(rgb):
    c = rgb.astype(float) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750],
                  [0.0193339, 0.1191920, 0.9503041]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    L = 116 * f[..., 1] - 16
    a = 500 * (f[..., 0] - f[..., 1])
    b = 200 * (f[..., 1] - f[..., 2])
    return L, a, b


def segment(L, a, b):
    chroma = np.hypot(a, b)
    cand = (L < L_FRUIT_MAX) & ~((L > 70) & (chroma < 6))           # not near-white / near-neutral background
    lab, n = ndimage.label(cand, structure=np.ones((3, 3)))
    if n == 0:
        return np.zeros_like(cand)
    sizes = ndimage.sum(cand, lab, range(1, n + 1))
    mask = lab == (1 + int(np.argmax(sizes)))
    mask = ndimage.binary_fill_holes(mask)
    return mask & (L <= L_SPECULAR)


def image_hue(path):
    rgb = np.asarray(Image.open(path).convert("RGB"))
    L, a, b = srgb_to_lab(rgb)
    mask = segment(L, a, b)
    frac = float(mask.mean())
    if frac < MIN_FRACTION:
        return dict(fraction=frac, hue=np.nan, L=np.nan, a=np.nan, b=np.nan, mask=mask)
    am, bm = float(np.median(a[mask])), float(np.median(b[mask]))
    h = math.degrees(math.atan2(bm, am))
    if h > 180:
        h -= 360
    if h < -180:
        h += 360
    # unwrap: hues in (180, 360] in [0, 360) convention are mapped to negative (purple/black side)
    return dict(fraction=frac, hue=h, L=float(np.median(L[mask])), a=am, b=bm, mask=mask)


def parse(name):
    g, d, s, side, _ = Path(name).stem.split("_")
    return dict(group=g.replace("Tam", "Tamb") if g == "Tam" else g, day=int(d[1:]), sample=int(s), side=side)


def qc():
    files = sorted(IMG.glob("*.jpg"))
    pick = np.random.default_rng(7).choice(len(files), 20, replace=False)
    (HERE / "qc").mkdir(exist_ok=True)
    rows = []
    for i in pick:
        f = files[i]
        r = image_hue(f)
        rgb = np.asarray(Image.open(f).convert("RGB")).copy()
        edge = r["mask"] ^ ndimage.binary_erosion(r["mask"], iterations=3)
        rgb[edge] = [255, 0, 255]
        Image.fromarray(rgb).resize((300, 300)).save(HERE / "qc" / f"{f.stem}.png")
        rows.append(dict(file=f.name, fruit_fraction=round(r["fraction"], 3)))      # no hue printed at QC
    (HERE / "qc" / "qc_files.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    print(json.dumps(rows, indent=1))


def extract():
    import pandas as pd
    rows = []
    for f in sorted(IMG.glob("*.jpg")):
        r = image_hue(f)
        rows.append(dict(file=f.name, **parse(f.name), fraction=r["fraction"], hue=r["hue"], L=r["L"], a=r["a"], b=r["b"]))
    OUT.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT / "photo_hue.csv", index=False)
    print(len(rows), "images processed")


if __name__ == "__main__":
    {"qc": qc, "extract": extract}[sys.argv[1]]()
