"""Eight-column scientific data contract for synthetic generators.

Optional API support for explicit exports, not a dependency of the current
self-contained notebooks. Project utility, not a paper-defined algorithm. Pleiss (2024),
doi:10.1021/acs.biochem.4c00501 motivates explicit conditions and provenance.
No data, temperatures, uncertainty values or group identities are inferred.
All write destinations are checked against this project, including symlinks.
"""
from dataclasses import dataclass
from datetime import date, datetime
import hashlib
from importlib.metadata import PackageNotFoundError, version
import importlib.util
import json
import math
from pathlib import Path
import sys
from urllib.parse import urlsplit, urlunsplit
import numpy as np
import pandas as pd

SOURCE_DIR = Path(__file__).resolve().parent
ROOT = SOURCE_DIR.parent
COLUMNS = ["Fruit", "Time (days)", "Ethylene (ppm)", "Ethylene (µL/kg/h)",
           "Temp (°C)", "Std Dev", "Reference", "Image"]
EMISSION = COLUMNS[3]
R_GAS = 8.314462618
TIME_ORIGINS = {"after_harvest", "after_anthesis", "after_breaker", "after_treatment",
                "refrigerated_storage", "rewarming", "unknown"}
TEMPERATURE_ROLES = {"fruit_storage", "gas_measurement", "greenhouse", "tissue_preservation", "unknown"}
IMAGE_LEVELS = {"same_fruit", "same_biological_replicate", "same_batch_or_treatment",
                "representative_same_day", "none", "unknown"}
META_REQUIRED = ["source_record_id", "study_id", "group_id", "leakage_group", "cultivar",
                 "genotype", "treatment", "time_origin", "temperature_role", "partition",
                 "source_status", "image_match_level", "error_kind"]


def _image_identity(value):
    """Comparison key only: preserve the original image link in all records."""
    value = str(value).strip()
    parsed = urlsplit(value)
    if parsed.scheme.lower() in {"http", "https"}:
        return urlunsplit((parsed.scheme.lower(), parsed.netloc.lower(), parsed.path, parsed.query, ""))
    path = Path(value)
    return str((path if path.is_absolute() else ROOT / path).resolve()).casefold()


def inside_project(path):
    """Resolve the eventual destination, rejecting escapes and linked ancestors."""
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = ROOT / candidate
    resolved = candidate.resolve()
    if not resolved.is_relative_to(ROOT) or resolved == ROOT:
        raise ValueError("Write destination must be a file/directory inside CODEX_EDITING.")
    if any(part.lower() in {".venv", ".git", ".codex", ".agents"} for part in resolved.relative_to(ROOT).parts):
        raise ValueError("Generated outputs cannot modify environments or project configuration.")
    if resolved.is_relative_to(ROOT / "tmp/tomato_runtime"):
        raise ValueError("Generated outputs cannot modify the preserved dependency runtime.")
    if any((ancestor / "pyvenv.cfg").is_file()
           for ancestor in (resolved, *resolved.parents) if ancestor.is_relative_to(ROOT)):
        raise ValueError("Generated outputs cannot be written inside a Python environment.")
    return resolved


def validate_data(data):
    if not isinstance(data, pd.DataFrame) or list(data.columns) != COLUMNS:
        raise ValueError(f"Expected these eight columns in order: {COLUMNS}")
    # Check and cast a copy so validation leaves the caller's values in place.
    result = data.copy(deep=True).reset_index(drop=True)
    for column in COLUMNS[1:6]:
        if pd.api.types.is_datetime64_any_dtype(result[column]) or pd.api.types.is_timedelta64_dtype(result[column]):
            raise ValueError(f"{column} requires numeric values in its stated units; convert dates or durations explicitly.")
        if result[column].map(lambda value: isinstance(value, (bool, np.bool_))).any():
            raise ValueError(f"Boolean values are not measurements in {column}")
        numeric = pd.to_numeric(result[column], errors="raise")
        if np.iscomplexobj(numeric):
            raise ValueError(f"Complex values are not measurements in {column}")
        result[column] = numeric.astype(float)
        if np.isinf(result[column]).any():
            raise ValueError(f"Infinite value in {column}")
    if result["Time (days)"].isna().any():
        raise ValueError("Every record needs a time coordinate; its origin belongs in metadata.")
    for column in ["Fruit", "Reference"]:
        if result[column].isna().any() or result[column].astype(str).str.strip().eq("").any():
            raise ValueError(f"Missing {column}; do not invent a source or fruit identity.")
    for column in ["Ethylene (ppm)", EMISSION, "Std Dev"]:
        if result[column].dropna().lt(0).any():
            raise ValueError(f"Negative input in {column}")
    if result["Temp (°C)"].dropna().le(-273.15).any():
        raise ValueError("Temperature must exceed absolute zero.")
    return result


def read_table(path, *, sheet_name=0):
    """CSV or XLSX input; XLSX is available only with an installed openpyxl."""
    path = Path(path)
    if path.suffix.lower() == ".csv":
        # Preserve identifiers such as the string 'NA'; only empty cells are missing.
        table = pd.read_csv(path, keep_default_na=False, na_values=[""],
                            dtype={"Fruit": "string", "Reference": "string", "Image": "string"})
    elif path.suffix.lower() == ".xlsx":
        if importlib.util.find_spec("openpyxl") is None:
            raise RuntimeError("XLSX requires openpyxl in the selected environment; use CSV instead.")
        table = pd.read_excel(path, sheet_name=sheet_name, engine="openpyxl",
                              keep_default_na=False, na_values=[""],
                              dtype={"Fruit": "string", "Reference": "string", "Image": "string"})
    else:
        raise ValueError("Input must be CSV or XLSX.")
    return validate_data(table)


def convert_emission(values, unit, *, gas_temperature_k=None, gas_pressure_pa=None):
    """Convert an emission rate to µL/kg/h; NaNs remain NaNs.

    A ppm concentration cannot be converted by this function. Temperature and
    pressure for molar conversion describe the gas-volume reporting conditions,
    not automatically greenhouse, storage or frozen-tissue temperatures.
    """
    unit = unit.replace("μ", "µ").replace("uL", "µL").strip()
    if np.iscomplexobj(values):
        raise ValueError("Emission rates must be real; complex parts must not be discarded.")
    rates = np.asarray(values, dtype=float)
    if np.isinf(rates).any() or np.any(rates[np.isfinite(rates)] < 0):
        raise ValueError("Emission must be nonnegative or missing.")
    # Volume rates need unit factors. Rates in moles also need the gas law.
    factors = {"µL/kg/h": 1., "nL/g/h": 1., "µL/kg/s": 3600.,
               "nL/kg/h": .001, "µL/g/h": 1000.}
    if unit in factors:
        with np.errstate(over="raise", invalid="raise"):
            result = rates * factors[unit]
        return result
    if unit != "nmol/kg/s":
        raise ValueError("Unsupported emission unit; ppm alone is not an emission rate.")
    if gas_temperature_k is None or gas_pressure_pa is None:
        raise ValueError("Molar conversion requires explicit gas temperature (K) and pressure (Pa).")
    if np.iscomplexobj(gas_temperature_k) or np.iscomplexobj(gas_pressure_pa):
        raise ValueError("Gas temperature and pressure must be real.")
    temperature = np.asarray(gas_temperature_k, dtype=float)
    pressure = np.asarray(gas_pressure_pa, dtype=float)
    if not np.isfinite(temperature).all() or not np.isfinite(pressure).all() or np.any(temperature <= 0) or np.any(pressure <= 0):
        raise ValueError("Gas temperature and pressure must be finite and positive.")
    # Multiply by RT/P for gas volume and by 3600 for seconds per hour.
    with np.errstate(over="raise", divide="raise", invalid="raise"):
        result = rates * (3600 * R_GAS * temperature / pressure)
    if result.shape != rates.shape:
        raise ValueError("Gas conditions must be scalar or align with the rate array, without adding dimensions.")
    return result


def uncertainty_sd(value, kind, *, sample_size=None, se_conversion_justified=False):
    """Return SD only from documented SD or a justified SE*sqrt(n) conversion."""
    if kind not in {"SD", "SE", "unknown", "none"}:
        raise ValueError("error_kind must be SD, SE, unknown or none.")
    if isinstance(value, (bool, np.bool_)) or np.iscomplexobj(value):
        raise ValueError("Reported uncertainty must be a real measurement, not a Boolean or complex value.")
    if pd.isna(value):
        return np.nan
    value = float(value)
    if not math.isfinite(value) or value < 0:
        raise ValueError("Reported uncertainty must be finite and nonnegative.")
    if kind == "SD":
        return value
    if kind == "SE":
        if not isinstance(se_conversion_justified, (bool, np.bool_)) or not se_conversion_justified or sample_size is None or np.iscomplexobj(sample_size) or pd.isna(sample_size):
            raise ValueError("SE requires known sample size and explicit justification before conversion to SD.")
        n = float(sample_size)
        if not math.isfinite(n) or n < 2 or n != int(n):
            raise ValueError("SE sample size must be an integer >= 2.")
        # With a justified sample size, undo the division by its square root used to report SE.
        converted = value * math.sqrt(n)
        if not math.isfinite(converted):
            raise ValueError("SE-to-SD conversion overflowed; check the uncertainty units and sample size.")
        return converted
    if kind == "none":
        raise ValueError("An uncertainty value is present but metadata says none.")
    raise ValueError("Unclassified reported error must not silently become SD.")


def validate_metadata(data, metadata):
    """Rows align positionally with the input before any sorting."""
    if not isinstance(metadata, pd.DataFrame) or len(metadata) != len(data):
        raise ValueError("Metadata must have one positionally aligned row per input record.")
    if not metadata.columns.is_unique or set(metadata.columns) & set(COLUMNS):
        raise ValueError("Metadata columns must be unique and separate from primary data columns.")
    data = data.reset_index(drop=True)
    missing = set(META_REQUIRED) - set(metadata.columns)
    if missing:
        raise ValueError(f"Missing metadata columns: {sorted(missing)}")
    meta = metadata.copy(deep=True).reset_index(drop=True)
    for name in META_REQUIRED:
        if meta[name].isna().any() or meta[name].astype(str).str.strip().eq("").any():
            raise ValueError(f"Missing metadata: {name}; use explicit unknown where justified.")
        if not meta[name].map(lambda value: isinstance(value, str)).all():
            raise ValueError(f"Metadata {name} must contain explicit string identifiers/categories.")
    if meta.source_record_id.duplicated().any():
        raise ValueError("Source record identifiers must be unique.")
    choices = {"time_origin": TIME_ORIGINS, "temperature_role": TEMPERATURE_ROLES,
               "image_match_level": IMAGE_LEVELS, "error_kind": {"SD", "SE", "unknown", "none"},
               "partition": {"train", "validation", "test", "unassigned"},
               "source_status": {"measured", "digitized", "simulated", "augmented"}}
    for key, allowed in choices.items():
        if not meta[key].isin(allowed).all():
            raise ValueError(f"Unsupported {key}: {set(meta[key]) - allowed}")
    # A caller must use the same leakage_group for linked fruit/replicate/images.
    if meta.groupby("leakage_group", dropna=False).partition.nunique().gt(1).any():
        raise ValueError("A biological leakage group crosses partitions.")
    # Check that one group label always refers to the same fruit and conditions.
    combined = pd.concat([data.reset_index(drop=True), meta], axis=1)
    identity = ["Fruit", "study_id", "cultivar", "genotype", "treatment", "time_origin",
                "temperature_role", "Temp (°C)", "partition", "leakage_group"]
    if combined.groupby("group_id", dropna=False)[identity].nunique(dropna=False).gt(1).any().any():
        raise ValueError("One group_id mixes fruit, condition, time origin, partition or lineage; separate groups.")
    has_image = data["Image"].notna() & data["Image"].astype(str).str.strip().ne("")
    if (has_image & meta.image_match_level.eq("none")).any() or (~has_image & ~meta.image_match_level.isin(["none", "unknown"])).any():
        raise ValueError("Image association metadata contradicts the image field.")
    image_records = combined.loc[has_image, ["Image", "partition"]].copy()
    image_records["image_identity"] = image_records.Image.map(_image_identity)
    if image_records.groupby("image_identity").partition.nunique().gt(1).any():
        raise ValueError("The same image occurs in multiple partitions; group linked sources before augmentation.")
    return meta


def positive_integer(value, name):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, (int, np.integer)) or value < 1:
        raise ValueError(f"{name} must be a positive integer.")
    return int(value)


def runtime_provenance(*module_names):
    """Record actual software and generator sources without writing on import."""
    packages = {}
    for name in ["numpy", "pandas", "scipy"]:
        try:
            packages[name] = version(name)
        except PackageNotFoundError:
            packages[name] = None  # Gaussian noise and table IO do not need SciPy.
    return {"python": sys.version.split()[0],
            "packages": packages,
            "source_sha256": {name: hashlib.sha256((SOURCE_DIR / name).read_bytes()).hexdigest()
                              for name in ("synthetic_data_io.py", *module_names)}}


@dataclass
class GenerationResult:
    data: pd.DataFrame
    records: pd.DataFrame
    settings: dict
    diagnostics: pd.DataFrame


def _json_value(value):
    if isinstance(value, dict):
        return {str(k): _json_value(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [_json_value(v) for v in value]
    if isinstance(value, np.generic):
        return _json_value(value.item())
    if isinstance(value, float) and not math.isfinite(value):
        return None
    if value is pd.NA or value is pd.NaT:
        return None
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Path):
        return str(value)
    return value


def write_result(result, directory, *, name):
    """Write a NEW CSV/JSON pair. Never overwrite inputs, outputs or protected files."""
    if not isinstance(name, str) or not name or Path(name).name != name or any(ch in name for ch in '/\\:<>"|?*') or name.endswith((".", " ")):
        raise ValueError("name must be a plain file stem.")
    if name.split(".")[0].upper() in {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}:
        raise ValueError("Reserved Windows output name.")
    data = validate_data(result.data)
    if len(data):
        if not {"output_row", "record_id", "source_status"}.issubset(result.records.columns):
            raise ValueError("Every exported row needs separate synthetic provenance.")
        # Map each table row to one record that says how the row was made.
        mapped = result.records.loc[result.records.output_row.notna()]
        indices = mapped.output_row.to_numpy(dtype=float)
        if not np.array_equal(np.sort(indices), np.arange(len(data))) or mapped.record_id.duplicated().any():
            raise ValueError("Provenance must map one unique synthetic record to each output row.")
        if not mapped.source_status.isin(["simulated", "augmented"]).all():
            raise ValueError("Synthetic export cannot label records as measured.")
    destination = inside_project(directory)
    csv_path = inside_project(destination / (name + ".csv"))
    manifest_path = inside_project(destination / (name + ".manifest.json"))
    if csv_path.exists() or manifest_path.exists():
        raise FileExistsError("Output already exists; choose a new run name.")
    payload = {"schema": COLUMNS, "canonical_emission_unit": "µL/kg/h", "settings": result.settings,
               "records": result.records.to_dict(orient="records"),
               "diagnostics": result.diagnostics.to_dict(orient="records")}
    # Prepare both files in memory before opening either path.
    serialized = json.dumps(_json_value(payload), indent=2, ensure_ascii=False, allow_nan=False)
    csv_text = data.to_csv(index=False)
    destination.mkdir(parents=True, exist_ok=True)
    created = []
    try:
        # Open each path in create-only mode so an existing file stays safe.
        with csv_path.open("x", encoding="utf-8", newline="") as csv_handle:
            created.append(csv_path)
            with manifest_path.open("x", encoding="utf-8") as manifest_handle:
                created.append(manifest_path)
                csv_handle.write(csv_text)
                manifest_handle.write(serialized)
    except Exception:
        # Remove only files exclusively created by this failed export. Existing
        # input/output files are never removed, even if another writer raced us.
        for path in created:
            path.unlink(missing_ok=True)
        raise
    return csv_path, manifest_path
