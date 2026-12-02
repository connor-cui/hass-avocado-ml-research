"""Pass-2 blind re-digitisation: Saladie et al. 2007 Fig 2A, dashed 'AC' line (no markers).
Axis 'Ethylene (nL/g/h)' = uL kg-1 h-1; x 'Days post MG'.

Calibration (pixel positions from band_cols.py / axes_probe.py):
  x: frame edge x=30 is day 0 (no '0' label printed); inside ticks at 63, 99, 132, 167, 201
     labelled 5..25.
  y: left-axis ticks at rows 19, 33, 49.5, 63, 78, 93.5, 109, 123, 139 every 2 units; labels
     18, 14, 10, 6, 2 sit at rows 4, 33, 63, 94, 123 (aligned with ticks) -> 0 at row 139.
     The bottom label printed '0' at the frame bottom (row ~153) is inconsistent with that
     spacing (linear extrapolation gives -1.9 there). Calibration uses the labelled ticks.
Trace: per-column dark-run centres (col_runs.py, threshold 200) assigned to the dashed AC
line by continuity with the 5x zoom; columns where AC and DFD merge are omitted or flagged.
"""
import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig\verification")
from common import *

img = load(FIG + r"\SAL07\pp1441012f02.jpg")
ay, by, ry = linfit([19, 33, 49.5, 63, 78, 93.5, 109, 123, 139], [16, 14, 12, 10, 8, 6, 4, 2, 0])
ax_, bx, rx = linfit([30, 63, 99, 132, 167, 201], [0, 5, 10, 15, 20, 25])
print(f"y: val={ay:.5f}*py+{by:.3f} res {ry:.3f}; x: day={ax_:.5f}*px+{bx:.3f} res {rx:.3f}")

# dashed AC trace (x px, y px); 'm' = merged with DFD solid line (lower confidence)
trace = [(31, 130.1, ""), (39, 125.0, ""), (40, 123.2, ""), (41, 117.8, ""), (42, 116.4, ""),
         (43, 110.4, ""), (44, 104.3, ""), (45, 103.0, ""), (46, 96.6, ""), (47, 90.5, ""),
         (48, 89.0, ""), (49, 83.3, ""), (50, 82.4, "m"), (51, 76.6, "m"), (52, 72.2, "m"),
         (53, 69.5, "m"), (54, 68.7, "m"), (55, 63.8, ""), (56, 62.4, ""), (58, 58.0, ""),
         (59, 57.0, ""), (60, 56.0, ""), (62, 52.0, ""), (63, 51.5, ""), (64, 50.5, ""),
         (67, 48.0, ""), (68, 47.7, ""), (69, 47.3, ""), (70, 47.0, ""), (71, 47.0, ""),
         (74, 49.7, ""), (75, 51.1, ""), (76, 52.0, ""), (78, 57.8, ""), (80, 63.7, ""),
         (81, 69.0, ""), (82, 70.4, ""), (83, 76.0, ""), (84, 77.5, ""), (85, 82.6, ""),
         (86, 84.2, ""), (87, 89.5, ""), (88, 91.0, ""), (89, 96.0, ""), (90, 98.0, ""),
         (91, 103.4, ""), (92, 105.1, ""), (93, 111.0, ""), (94, 117.0, ""), (95, 118.2, "")]
tx = np.array([ax_ * x + bx for x, _, _ in trace])
tv = np.array([ay * y + by for _, y, _ in trace])
i = int(np.argmax(tv))
print(f"trace peak {tv[i]:.2f} at day {tx[i]:.2f}; end day {tx[-1]:.2f} val {tv[-1]:.2f}")
tol = abs(ay) * 1.5  # line width ~3 px
rows = []
S = "SAL07 Fig2A AC (WT) dashed line, continuous trace"
for d in np.arange(0.5, 9.51, 0.5):
    if d < tx[0] or d > tx[-1]:
        continue
    v = float(np.interp(d, tx, tv))
    note = "interpolated from column trace"
    if d <= 1.25:
        note += "; AC and DFD lines overlap at days ~0.5-1.2 (columns 34-38), AC not separable"
        rows.append({"Series": S, "Time (days)": round(d, 2), "Ethylene (uL/kg/h)": "",
                     "Error half-length": "", "Notes": note})
        continue
    if 2.75 <= d <= 3.6:
        note += "; AC merged with DFD line here"
    rows.append({"Series": S, "Time (days)": round(d, 2), "Ethylene (uL/kg/h)": round(v, 2),
                 "Error half-length": "", "Notes": note + f"; tol +/-{tol:.2f}"})
rows.insert(0, {"Series": S, "Time (days)": round(tx[0], 2), "Ethylene (uL/kg/h)": round(tv[0], 2),
                "Error half-length": "", "Notes": "first separable AC pixel (column 31); DFD at 133 px just below"})
rows.append({"Series": S, "Time (days)": round(tx[i], 2), "Ethylene (uL/kg/h)": round(tv[i], 2),
             "Error half-length": "", "Notes": "trace maximum (column 70-71)"})
rows.append({"Series": S, "Time (days)": round(tx[-1], 2), "Ethylene (uL/kg/h)": round(tv[-1], 2),
             "Error half-length": "", "Notes": "end of dashed line"})
rows.append({"Series": S, "Time (days)": "", "Ethylene (uL/kg/h)": "", "Error half-length": "",
             "Notes": "Y-axis bottom label '0' at frame bottom conflicts with tick spacing; if the frame bottom "
                      "were truly 0 all values would be ~ (153-py)/8.3 i.e. ~+1.8 to +2 higher at the low end. "
                      "No error bars; no markers (smoothed line)."})
rows.sort(key=lambda r: (r["Time (days)"] == "", r["Time (days)"] if r["Time (days)"] != "" else 0))
write_csv(OUT + r"\SAL07.csv", rows)
for r in rows:
    print(r["Time (days)"], r["Ethylene (uL/kg/h)"])
pts = [(x, y) for x, y, _ in trace]
overlay(img[0:170, 0:215], pts, OUT + r"\SAL07_overlay.png", scale=5)
