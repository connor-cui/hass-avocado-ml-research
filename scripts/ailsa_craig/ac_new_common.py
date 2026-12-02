"""Shared helpers for the 1985-2014 Ailsa Craig search digitisations (CAN09, DON14, ...).

Only writes rows in the EXTRACTION_SPEC.md schema; never touches existing CSVs.
"""
import csv, hashlib, os

ROOT = r"D:\Connor's_Drive\Codex_Editing"
AC = os.path.join(ROOT, r"data\experimental\ailsa_craig")
SRC = os.path.join(AC, "source_figures")
OUT = os.path.join(AC, "digitised")

HEADER = ["Fruit", "Time (days)", "Ethylene (µL/kg/h)", "Temp (°C)", "Std Dev", "Reference", "Image Available?",
          "Time Origin", "Experiment", "Notes", "Hue Angle", "Dataset ID", "Measurement ID", "Image Match", "Image QC",
          "Image Source", "Source URL", "Figure", "Original value", "Original units", "Conversion", "Error type", "n",
          "Colour metric", "Colour value", "Extraction method", "Extraction tolerance", "Lab group", "Applicability"]


def mid(dataset_id, time_key, series="WT"):
    return "ECLN-" + hashlib.sha1(f"{dataset_id}|{time_key}|{series}".encode()).hexdigest()[:12]


def fmt(v, nd=2):
    return "" if v is None else f"{v:.{nd}f}"


def write_rows(stem, rows):
    """rows: list of dicts keyed by HEADER names. Refuses to overwrite a CSV written by someone else."""
    path = os.path.join(OUT, stem + ".csv")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            first = f.readline()
            body = f.read()
        if stem + "-" not in body:
            raise SystemExit(f"{path} exists and is not ours; not overwriting")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        for r in rows:
            missing = [k for k in r if k not in HEADER]
            assert not missing, missing
            w.writerow([r.get(k, "") for k in HEADER])
    print("wrote", path, len(rows), "rows")
    return path
