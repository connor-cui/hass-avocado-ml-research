"""Catalog synthetic project tables without pooling their responses."""

import json

from build_data import ROOT, sha256

WT = ROOT / "WT_synthetic_data"
COPY_NAMES = ("Gaussian_Noise_WT.ipynb", "Gaussian_Process_WT.ipynb", "Mechanistic_Monte_Carlo_WT.ipynb")
TABLE_TYPES = {".csv", ".tsv", ".parquet", ".xlsx", ".npy"}


def copy_provenance(folder):
    rows = []
    for name in COPY_NAMES:
        original = WT / name
        copied = folder / "source_copy" / name
        digest = sha256(original)
        assert sha256(copied) == digest, name
        rows.append({"original": str(original), "copy": str(copied), "sha256": digest})
    return rows


def inventory():
    catalog = json.loads((ROOT / "data/metadata/artifact_catalog.json").read_bytes())
    registered = {ROOT / r["path"] for r in catalog["artifacts"]}
    roots = [WT, ROOT / "data/synthetic", ROOT / "archive/exports", ROOT / "data/images/augmented"]
    paths = {p for root in roots for p in root.rglob("*") if p.is_file() and p.suffix.lower() in TABLE_TYPES}
    paths.update(p for p in registered if p.is_file() and p.suffix.lower() in TABLE_TYPES)
    wt_manifest = json.loads((WT / "dataset_manifest.json").read_bytes())
    wt_gaussian = {WT / item["file"]: item for item in wt_manifest["datasets"]}
    output = []
    for p in sorted(paths):
        path = p.relative_to(ROOT).as_posix()
        common = {"path": path, "status": "unverifiable", "species_or_cultivar": "unresolved",
                  "method": "historical export", "output": "see file", "unit": "see file", "time_origin": "unresolved",
                  "source_or_parent": "no verified Hass barrel join", "seed": "", "provenance": "",
                  "reason": "No verified fold-safe parent and assay match."}
        if p in wt_gaussian:
            m = wt_gaussian[p]
            common.update(status="separate-domain", species_or_cultivar=m["fruit"], method="relative Gaussian",
                          output="tomato ethylene emission", unit="µL/kg/h", time_origin=m["clock_anchor"],
                          source_or_parent=f"{m['series_id']}; {m['source']}", seed=m["seed"],
                          provenance="WT_synthetic_data/dataset_manifest.json", reason="Tomato rows. Reuse the draw code only.")
        elif path.startswith("WT_synthetic_data/exports/"):
            method = "Gaussian Process" if "gaussian_process" in path else "ODE parameter sampling"
            manifest = p.parent / "run_info.json"
            source = json.loads(manifest.read_bytes())
            parents = source.get("source_series") or {"54": source.get("source", {})}
            group_ids = ", ".join(r["series_id"] for r in parents.values())
            clocks = ", ".join(sorted({r["clock_anchor"] for r in parents.values()}))
            common.update(status="separate-domain", species_or_cultivar="WT tomato", method=method,
                          output="tomato ethylene or supporting table", unit="µL/kg/h where emission",
                          time_origin=clocks, source_or_parent=group_ids,
                          seed=source.get("base_seed", source.get("seed", "see provenance")),
                          provenance=manifest.relative_to(ROOT).as_posix(), reason="Tomato methods, parent data and diagnostics.")
        elif path.startswith("WT_synthetic_data/") or any(word in p.name for word in ("tomato", "gaussian_")):
            common.update(status="separate-domain", species_or_cultivar="tomato", output="tomato emission, hue or audit",
                          unit="µL/kg/h where emission", reason="Tomato data or supporting exports.",
                          provenance="data/metadata/artifact_catalog.json" if p in registered else "see sibling manifest")
        elif p.name == "ode_avocado_5000_seed2026.csv":
            common.update(status="conditionally eligible", species_or_cultivar="Hass avocado scenario",
                          method="eight-state parameter sampling", output="simulated efflux", unit="µL/kg/h",
                          time_origin="simulation start", source_or_parent="Gwanpua Table 2; no real barrel parents", seed=2026,
                          provenance="data/synthetic/ode_avocado_5000_seed2026.manifest.json",
                          reason="Designed 20 °C zero-outlet scenario. Keep separate from observed barrel forcing and scoring.")
        output.append(common)
    output.append({"path": "data/images/augmented/", "status": "separate-domain", "species_or_cultivar": "tomato",
                   "method": "image augmentation", "output": "images", "unit": "pixels", "time_origin": "image day tags",
                   "source_or_parent": "cherry tomato source images", "seed": "", "provenance": "results/image_detection/",
                   "reason": "Image data provide no Hass efflux targets."})
    output.append({"path": "results/<run>/data/synthetic_training.csv", "status": "directly eligible",
                   "species_or_cultivar": "Hass avocado", "method": "fold-local augmentation",
                   "output": "training efflux targets", "unit": "nmol/kg/s", "time_origin": "storage assignment",
                   "source_or_parent": "Figure 3 training barrels and observation IDs", "seed": "2026 + barrel number for noise",
                   "provenance": "results/<run>/data/parent_manifest.csv", "reason": "Eligible only for the recorded task and split."})
    return output
