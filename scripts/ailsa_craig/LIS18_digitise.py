"""Li S et al. (2018) Plant Physiol 176:891 - colour only.
The WT AC ethylene series is in Supplemental Fig S5B, which could not be downloaded (journal supplement behind a
Cloudflare challenge, PMC has no supplementary copy, Europe PMC supplementaryFiles returned HTTP 500), so NO
ethylene CSV is written.  This script reads the one accessible WT colour value: Fig 5B, a* of AC fruit at BK+10
(blue bar), for the review.

Input : data/experimental/ailsa_craig/source_figures/LIS18/PP_PP2017RA01449DR1_f5.jpg (793x417, NCBI CDN)
Output: data/experimental/ailsa_craig/digitised/LIS18_overlay.png (no CSV)
Method: y ticks (20, 10, 0, -10) found as dark rows just left of the frame; bar top = sub-pixel half-max of
the blue score (pass A) vs first row >= 50 % blue (pass B); whisker caps by dark-pixel tracing.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(r"D:\Connor's_Drive\Codex_Editing")
SRC = ROOT / "data/experimental/ailsa_craig/source_figures/LIS18/PP_PP2017RA01449DR1_f5.jpg"
PNG_OUT = ROOT / "data/experimental/ailsa_craig/digitised/LIS18_overlay.png"
img = cv2.imread(str(SRC))
assert img is not None and img.shape[:2] == (417, 793), img.shape
B, G, R = [img[:, :, i].astype(float) for i in range(3)]
gray = img.mean(axis=2)


def groups(idx, gap=1):
    out, cur = [], [idx[0]]
    for v in idx[1:]:
        if v - cur[-1] <= gap:
            cur.append(v)
        else:
            out.append(cur); cur = [v]
    out.append(cur)
    return out


AXX = max(range(485, 500), key=lambda x: (gray[5:175, x] < 140).sum())
tr = [y for y in range(3, 175) if (gray[y, AXX - 4:AXX] < 150).sum() >= 2]
yt = [float(np.mean(t)) for t in groups(tr)]
print("frame col", AXX, "ticks", yt)
assert len(yt) == 4, yt
yv = [20, 10, 0, -10]
ky, cy = np.polyfit(yt, yv, 1)
res = float(np.abs(np.array(yv) - (ky * np.array(yt) + cy)).max())
pxu = -1 / ky
blue = np.clip((B - R - 60) / 60, 0, 1)
cols = [x for x in range(AXX + 5, 640) if (blue[20:115, x] > 0.6).sum() > 20]
g_ = groups(cols)[0]
L, Rr = g_[0] + 1, g_[-1] - 1
prof = blue[5:113, L:Rr + 1].mean(axis=1)
ys = np.arange(5, 113)          # stop above the zero line (row ~115)
inside = float(np.median(prof[-10:]))
k = len(prof) - 1
while k > 0 and prof[k - 1] > inside / 2:
    k -= 1
ya = ys[k - 1] + (inside / 2 - prof[k - 1]) / (prof[k] - prof[k - 1])
fr = (blue[5:113, L:Rr + 1] > 0.5).mean(axis=1)
kb = len(fr) - 1
while kb > 0 and fr[kb - 1] >= 0.5:
    kb -= 1
yb = ys[kb] - 0.5
xc = int(round((L + Rr) / 2))
top = None; gap = 0; y = int(ya) - 1
while y > 3:
    if (gray[y, xc - 1:xc + 2] < 170).any():
        top = y; gap = 0
    else:
        gap += 1
        if gap > 2:
            break
    y -= 1
va, vb = ky * ya + cy, ky * yb + cy
err = (ya - top) / pxu if top is not None else None
tol = max(abs(va - vb), 1 / pxu, res)
print("fit %.2f px/unit resid %.3f; AC bar cols %d-%d: a* A %.2f B %.2f upper arm %s tol %.2f" % (pxu, res, L, Rr, va, vb, None if err is None else round(err, 2), tol))

S = 4
ov = cv2.resize(img[0:180, 440:640], None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
for t in yt:
    cv2.line(ov, ((AXX - 440 - 6) * S, int(t * S)), ((AXX - 440) * S, int(t * S)), (255, 0, 255), 2)
cv2.line(ov, ((L - 440 - 2) * S, int(ya * S)), ((Rr - 440 + 2) * S, int(ya * S)), (0, 0, 255), 2)
if top is not None:
    cv2.line(ov, ((xc - 440) * S + 6, top * S), ((xc - 440) * S + 6, int(ya * S)), (0, 140, 255), 2)
cv2.putText(ov, "AC a* BK+10 = %.2f" % va, (10, 700), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 220), 2, cv2.LINE_AA)
cv2.imwrite(str(PNG_OUT), ov)
print("wrote", PNG_OUT)
