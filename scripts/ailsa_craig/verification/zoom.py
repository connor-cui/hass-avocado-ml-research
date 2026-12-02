"""Pass-2 helper: crop a region of an image, enlarge it, and draw a labelled pixel grid.

Usage: python -I zoom.py <image> <x0> <y0> <x1> <y1> <scale> <gridstep> <out.png>
Prints the image size. Used only to pick tick and marker pixel positions by eye.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
import cv2
import numpy as np

img_path, x0, y0, x1, y1, scale, step, out = sys.argv[1:9]
x0, y0, x1, y1, step = map(int, (x0, y0, x1, y1, step))
scale = float(scale)
img = cv2.imdecode(np.fromfile(img_path, dtype=np.uint8), cv2.IMREAD_COLOR)
print("size", img.shape)
crop = img[y0:y1, x0:x1]
big = cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_NEAREST)
for gx in range((x0 // step + 1) * step, x1, step):
    X = int((gx - x0) * scale)
    cv2.line(big, (X, 0), (X, big.shape[0] - 1), (0, 200, 255), 1)
    cv2.putText(big, str(gx), (X + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
for gy in range((y0 // step + 1) * step, y1, step):
    Y = int((gy - y0) * scale)
    cv2.line(big, (0, Y), (big.shape[1] - 1, Y), (0, 200, 255), 1)
    cv2.putText(big, str(gy), (2, Y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
cv2.imencode(".png", big)[1].tofile(out)
