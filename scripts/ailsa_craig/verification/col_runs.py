"""Pass-2 helper: for each column in a range, print the centres of dark-pixel runs.

Usage: python -I col_runs.py <image> <x0> <x1> <y0> <y1> [thresh] [step]
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import cv2
import numpy as np

p = sys.argv[1]
x0, x1, y0, y1 = map(int, sys.argv[2:6])
th = int(sys.argv[6]) if len(sys.argv) > 6 else 170
st = int(sys.argv[7]) if len(sys.argv) > 7 else 1
g = cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_GRAYSCALE).astype(float)
for x in range(x0, x1, st):
    col = g[y0:y1, x]
    idx = np.where(col < th)[0]
    runs = []
    for v in idx:
        if runs and v - runs[-1][-1] <= 1:
            runs[-1].append(v)
        else:
            runs.append([v])
    out = []
    for r in runs:
        w = 255 - col[r]
        out.append(f"{y0 + np.average(r, weights=w):.1f}({int(col[r].min())})")
    print(x, " ".join(out))
