"""Compare simplified-notebook outputs with the baseline produced by the original code."""
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(sys.argv[1])
NEW = Path(sys.argv[2])
report = {}


def same_bytes(rel):
    return (BASE / rel).read_bytes() == (NEW / rel).read_bytes()


# Gaussian noise
for rel in ["synthetic_data_18.csv", "synthetic_data_42.csv", "synthetic_data_53.csv", "synthetic_data_54.csv",
            "source_observations.csv", "series_review.csv"]:
    report[f"noise/{rel} identical bytes"] = same_bytes(rel)
a = json.loads((BASE / "dataset_manifest.json").read_text(encoding="utf-8"))
b = json.loads((NEW / "dataset_manifest.json").read_text(encoding="utf-8"))
report["noise/manifest differing keys"] = [k for k in a if a[k] != b.get(k)]
report["noise/manifest same key order"] = list(a) == list(b)

# Mechanistic
for rel in ["attempts.csv", "trajectories.csv", "source_observations.csv", "series_scope.csv", "run_info.json"]:
    report[f"mechanistic/{rel} identical bytes"] = same_bytes(f"exports/mechanistic/{rel}")

# Gaussian process
gp = "exports/gaussian_process"
for rel in ["source_observations.csv", "series_review.csv"]:
    report[f"gp/{rel} identical bytes"] = same_bytes(f"{gp}/{rel}")
for rel, value in [("trajectories.csv", "predicted_ethylene_uL_kg_h"),
                   ("posterior_mean.csv", "posterior_mean_ethylene_uL_kg_h")]:
    old = pd.read_csv(BASE / gp / rel, float_precision="round_trip")
    new = pd.read_csv(NEW / gp / rel, float_precision="round_trip")
    others = [c for c in old.columns if c != value]
    report[f"gp/{rel} identical bytes"] = same_bytes(f"{gp}/{rel}")
    report[f"gp/{rel} same shape and non-value columns"] = (
        old.shape == new.shape and list(old.columns) == list(new.columns) and old[others].equals(new[others]))
    diff = np.abs(old[value].to_numpy() - new[value].to_numpy())
    report[f"gp/{rel} max abs difference (uL/kg/h)"] = float(diff.max())
    report[f"gp/{rel} max relative difference"] = float((diff / np.maximum(np.abs(old[value].to_numpy()), 1e-3)).max())
ra = json.loads((BASE / gp / "run_info.json").read_text(encoding="utf-8"))
rb = json.loads((NEW / gp / "run_info.json").read_text(encoding="utf-8"))
report["gp/run_info differing keys"] = [k for k in ra if ra[k] != rb.get(k)]


def max_numeric_gap(x, y):
    if isinstance(x, dict):
        return max([max_numeric_gap(x[k], y[k]) for k in x] or [0.0])
    if isinstance(x, list):
        return max([max_numeric_gap(i, j) for i, j in zip(x, y)] or [0.0])
    if isinstance(x, float):
        return abs(x - y)
    assert x == y, (x, y)
    return 0.0


report["gp/diagnostics max numeric difference"] = max_numeric_gap(ra["diagnostics"], rb["diagnostics"])
report["gp/source_series max numeric difference"] = max_numeric_gap(ra["source_series"], rb["source_series"])


# Figures and printed outputs inside the executed notebooks
def outputs(path):
    nb = json.loads(Path(path).read_text(encoding="utf-8"))
    images, texts = [], []
    for cell in nb["cells"]:
        for out in cell.get("outputs", []):
            data = out.get("data", {})
            if "image/png" in data:
                images.append(data["image/png"])
            if out.get("output_type") == "stream":
                texts.append("".join(out["text"]))
            elif "text/plain" in data:
                texts.append("".join(data["text/plain"]))
    return images, texts


for name in ["Gaussian_Noise_WT", "Gaussian_Process_WT", "Mechanistic_Monte_Carlo_WT"]:
    old_images, old_texts = outputs(BASE / f"{name}_executed.ipynb")
    new_images, new_texts = outputs(NEW / f"{name}.ipynb")
    report[f"{name} figures identical"] = f"{sum(o == n for o, n in zip(old_images, new_images))}/{len(old_images)} (new has {len(new_images)})"
    report[f"{name} printed outputs identical"] = old_texts == [t.replace("WT_synthetic_data_simplified", "WT_synthetic_data") for t in new_texts] or [
        (o[:200], n[:200]) for o, n in zip(old_texts, new_texts) if o != n][:3]

for key, value in report.items():
    print(f"{key}: {value}")
Path(sys.argv[3]).write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
