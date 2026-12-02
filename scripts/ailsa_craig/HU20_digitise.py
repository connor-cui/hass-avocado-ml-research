"""HU20: digitise Hu et al. (2020) Hortic Res 7:163, Fig 5a, wild type (cv. Ailsa Craig) = filled squares.

Source: source_figures/HU20/41438_2020_383_Fig5_HTML_full.png (Springer 'full', 1645 x 1594 px).
Outputs: digitised/HU20.csv, digitised/HU20_overlay.png

Method:
  * y ticks (outward, left of the axis line, found with U.ticks_y on cols 190-195):
    40, 30, 20, 10, 0 -> rows 77.0, 202.5, 328.0, 453.5, 579.0 (12.55 px per uL kg-1 h-1). Linear.
  * x ticks (below axis, U.ticks_x rows 582-590): MG 264.0, B 392.0, T 521.0, P 649.5, R 778.0.
    Stages are categorical; Time (days) left blank, stage in Notes.
  * WT squares picked manually on 2x/5x/8x grid crops (square outline edges, centre = midpoint),
    because connecting lines and other genotypes' markers touch every square.
      MG: markers of all five lines overlap; only the flat bottom edge of the WT square is visible
          (row ~566); centre taken as 566 - 8.5 (half the B-square height of 17 px) -> row 557.5.
      B, T, P, R: square outline edges read on the crops (squares ~17 px high); picks below.
  * SD whiskers: upper caps where visible (B, T, R); at P only the lower cap is visible (row 266.6);
    at MG no whisker visible.

Run: & "C:\\Users\\cslha\\AppData\\Local\\Python\\pythoncore-3.12-64\\python.exe" -I -B "scripts\\ailsa_craig\\HU20_digitise.py"
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
import ac_digitise_utils as U

SID = "HU20"
bgr, g = U.load(SID, "41438_2020_383_Fig5_HTML_full.png")
yr = U.ticks_y(g, 190, 195, 60, 600, thr=120, frac=0.6)
assert len(yr) == 5, yr
a, b, res = U.fit(yr, [40, 30, 20, 10, 0])
xt = U.ticks_x(g, 582, 590, 190, 850, thr=120, frac=0.6)
print("y map %.5f*row + %.3f (res %.4f); x ticks %s" % (a, b, res, xt))
V = lambda r: a * r + b

# manual picks: stage -> (x col, square centre row, cap row or None, cap side)
picks = {
    "MG": (264.0, 557.5, None, None),
    "B": (392.5, 462.3, 443.5, "upper"),
    "T": (522.0, 393.0, 361.0, "upper"),
    "P": (649.0, 254.5, 266.6, "lower"),
    "R": (779.0, 436.0, 419.0, "upper"),
}
rows, P, B = [], [], []
DS = "HU20-F5A-WT"
for st, (x, y, cap, side) in picks.items():
    v = V(y)
    sd = abs(V(cap) - v) if cap is not None else None
    print(st, "%.2f" % v, "SD %s" % ("%.2f" % sd if sd is not None else "-"))
    note_pt = {"MG": "MG point hidden under the other four genotypes' markers; centre inferred from the visible "
                     "bottom edge of the WT square (tolerance +/-0.5); no whisker visible.",
               "P": "Upper whisker hidden by OE markers; SD from the lower cap (assumes symmetric bars)."}.get(st, "")
    rows.append({
        "Fruit": "Tomato Ailsa Craig WT", "Time (days)": "", "Ethylene (µL/kg/h)": "%.2f" % v, "Temp (°C)": "",
        "Std Dev": "" if sd is None else "%.2f" % sd,
        "Reference": "Hu et al. (2020) — Fig 5a WT", "Image Available?": "No",
        "Time Origin": "On-vine ripening stage (MG, B, T, P, R by colour); no day mapping",
        "Experiment": "Hu 2020 | Ailsa Craig WT | untreated on-vine stages | greenhouse 25/18 °C; assay 20 °C | Fig 5a",
        "Notes": ("Stage: %s. AC WT (transgenic SlCYP90B3 OE/RNAi lines in the same AC background), greenhouse 25/18 C "
                  "day/night. Fresh fruit harvested at each colour stage; 3 replicates x 6 fruit. Assay: five fruit in a "
                  "2.0 L sealed container 1.5 h at 20 C, 1 mL headspace, Shimadzu GC-17A. Mean +/- SD, n = 3. "
                  "Peak at P (~26) is high relative to most AC reports. %s" % (st, note_pt)).strip(),
        "Dataset ID": DS, "Measurement ID": U.mid(DS, st, "WT"), "Image Match": "None",
        "Image QC": "No photo for this stage", "Source URL": "https://doi.org/10.1038/s41438-020-00383-0",
        "Figure": "Fig 5a", "Original value": "%.2f" % v, "Original units": "µL·kg-1·h-1",
        "Conversion": "x1", "Error type": "SD, n = 3 (x 5-6 fruit)", "n": 3,
        "Extraction method": "Manual pixel digitisation (grid-crop picks)",
        "Extraction tolerance": "0.5" if st == "MG" else "0.12",
        "Lab group": "Qiaomei Wang / Tao Xu, Zhejiang University and Shenyang Agricultural University",
        "Applicability": "Support: on-vine stage series (5 stages), no day axis"})
    P.append((x - 100, y - 40, "%s %.1f" % (st, v)))
    if cap is not None:
        B.append((x - 100, cap - 40, y - 40))
print(U.write_csv(rows, SID))
print(U.overlay([(bgr[40:620, 100:840], P, B, "Fig 5a, WT squares (red), SD cap used (green)")], SID,
                "HU20 Hu et al. 2020 Fig 5a"))
