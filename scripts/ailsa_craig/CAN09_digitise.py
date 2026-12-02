"""Cantu D et al. (2009) Plant Physiol 150:1434, Table I: ethylene of wild-type Ailsa Craig fruit harvested at
MG (31 dpa) and RR (42 dpa), detached, held at 20 C, measured 1, 2 and 3 d after inoculation day (= harvest day).

Values are TABLE values transcribed from the PMC article page (PMC2705034); no pixel digitising.
Series kept: AC healthy (H: not wounded, not inoculated) and AC wounded (W: 7 punctures, 10 uL sterile water;
a mock-wounded control, flagged).  Inoculated (I) rows are Botrytis-infected and not used.
Run: python -I -B scripts/ailsa_craig/CAN09_digitise.py
"""
import sys; sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\scripts\ailsa_craig")
from ac_new_common import mid, fmt, write_rows

# Table I (nL g-1 FW h-1), AC rows; columns 1, 2, 3 dpi; all letters 'a' within these rows
TABLE = {
    ("MG", "H"): [0.86, 1.47, 2.39],
    ("MG", "W"): [1.16, 2.39, 5.54],
    ("RR", "H"): [13.51, 10.88, 10.48],
    ("RR", "W"): [7.59, 11.05, 9.84],
}
URL = "https://doi.org/10.1104/pp.109.138701"
COMMON = ("AC 'control line' for TGRC rin/nor/Nr (C.M. Rick TGRC, UC Davis); greenhouse and field, Davis CA, 2007-2008 "
          "(conditions not given). Fruit tagged at 3 dpa; harvested at 31 dpa (MG) or 42 dpa (RR), stage confirmed by "
          "colour, size, texture and ethylene. On harvest day fruit were disinfected in 10% bleach + 3 water rinses, then "
          "held at 20 C in HIGH HUMIDITY (enclosure type not stated). Assay daily: 3-5 fruit together in air-tight 500 mL "
          "jar 1 h at 20 C, 10 mL headspace, Carle GC; normalised to fruit weight and volume. Each value = mean of 3 "
          "replicate sets of 3-5 fruit (destructive or repeated not stated); no SE/SD printed, letters only (no "
          "significant change across dpi for AC H/W). Table values transcribed, no digitising error. Fruit came from "
          "greenhouse AND field over two years - pooled source not separated.")
rows = []
for (stage, trt), vals in TABLE.items():
    did = f"CAN09-T1-{stage}{trt}"
    if trt == "H":
        desc = "healthy (untreated) fruit"
        appl = (f"Support - detached AC {stage} at constant 20 C but only 3 daily points (1-3 d after harvest), "
                "no error bars, bleach-washed, high-humidity storage")
    else:
        desc = "mock-wounded control (7 punctures, sterile water)"
        appl = (f"Support (mock-wounded control; flag) - wounding raises ethylene vs healthy; 3 points at 20 C, "
                "do not use as an untreated curve")
    for d, v in zip([1, 2, 3], vals):
        rows.append({
            "Fruit": "Tomato Ailsa Craig WT", "Time (days)": str(d), "Ethylene (µL/kg/h)": fmt(v),
            "Temp (°C)": "20", "Std Dev": "", "Reference": f"Cantu et al. (2009) — Table I AC {stage} {trt}",
            "Image Available?": "No",
            "Time Origin": f"Days after harvest/inoculation day at {'MG (31 dpa)' if stage == 'MG' else 'red ripe (42 dpa)'}",
            "Experiment": f"Cantu 2009 | Ailsa Craig WT | {stage} {desc} | 20 C | Table I",
            "Notes": COMMON + f" Series: {stage} {desc}." + (" Wounded fruit: 2 mm deep x 1 mm punctures at 7 sites." if trt == "W" else ""),
            "Hue Angle": "", "Dataset ID": did, "Measurement ID": mid(did, d), "Image Match": "None",
            "Image QC": "No photos analysed", "Image Source": "", "Source URL": URL, "Figure": "Table I",
            "Original value": fmt(v), "Original units": "nL g-1 fresh weight h-1",
            "Conversion": "x1 (nL g-1 h-1 = uL kg-1 h-1)", "Error type": "none (letters only); 3 replicate sets",
            "n": "3 sets of 3-5 fruit", "Colour metric": "", "Colour value": "", "Extraction method": "table value",
            "Extraction tolerance": "0.005 (rounding)", "Lab group": "Powell / Bennett / Labavitch labs, UC Davis",
            "Applicability": appl})
write_rows("CAN09", rows)
