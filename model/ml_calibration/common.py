"""Shared data, transforms and the exact ODE for the ML-assisted calibration study.

Nothing here changes the Gwanpua mechanism. The equations come from the frozen module
`model/ethylene_model_core.py` through `WT_synthetic_data_Claude/code/mechanistic_wt_model.py`,
which only adds the storage temperature (Arrhenius, Gwanpua Eq. 11) and a starting gas
release taken from each experiment's first reading. See protocol.json for every fixed choice.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for extra in (ROOT, ROOT / "WT_synthetic_data_Claude" / "code"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

from model import ethylene_model_core as core  # noqa: E402
import mechanistic_wt_model as wt  # noqa: E402

PROTOCOL = json.loads((HERE / "protocol.json").read_text(encoding="utf-8"))
OFFSET = PROTOCOL["likelihood"]["log_offset_uL_kg_h"]       # c in log(y + c)
GRID_STEP = PROTOCOL["emulator"]["grid_step_days"]
GRID_DAYS = np.round(np.arange(0.0, PROTOCOL["emulator"]["grid_max_days"] + 1e-9, GRID_STEP), 6)

# Four fitted parameters, all on an unconstrained scale:
# log Vmax_C2H4, log kdiff_ref, log kclim_ref, logit fclim_0. kEHue_ref only moves hue, so it
# stays at the existing cherry fit (it never changes ethylene).
Q_NAMES = ["log_Vmax_C2H4", "log_kdiff_ref", "log_kclim_ref", "logit_fclim_0"]
Q_LOW = np.array(PROTOCOL["parameter_box"]["low"], float)
Q_HIGH = np.array(PROTOCOL["parameter_box"]["high"], float)
PRIOR_CENTRE = np.r_[np.log(core.AVOCADO_START[:3]), np.log(core.AVOCADO_START[4] / (1 - core.AVOCADO_START[4]))]
PRIOR_SD = float(PROTOCOL["priors"]["flat_prior_sd"])


def model_hash() -> str:
    return hashlib.sha256(Path(core.__file__).read_bytes()).hexdigest()


def check_frozen_model() -> None:
    registry = json.loads((ROOT / "model" / "source_provenance.json").read_text(encoding="utf-8"))
    if model_hash() != registry["tomato_core_sha256"]:
        raise ValueError("model/ethylene_model_core.py changed; verify it before running this study.")


def q_to_parameters(q) -> np.ndarray:
    q = np.asarray(q, float)
    p = core.FITTED_PARAMETERS.copy()
    p[[0, 1, 2]] = np.exp(q[:3])
    p[4] = 1.0 / (1.0 + np.exp(-q[3]))
    return p


def parameters_to_q(p) -> np.ndarray:
    p = np.asarray(p, float)
    return np.r_[np.log(p[[0, 1, 2]]), np.log(p[4] / (1 - p[4]))]


def log_y(y):
    return np.log(np.asarray(y, float) + OFFSET)


def ode_emission(q, rel_days, temperature_C, initial_efflux):
    """Exact ODE emission (µL/kg/h) at days measured from the experiment's first reading."""
    rel_days = np.asarray(rel_days, float)
    return wt.simulate_experiment(q_to_parameters(q), rel_days, temperature_C, initial_efflux)[1]


def ode_log_curve(q, temperature_C, initial_efflux, cap=None):
    """log(y + c) on the emulator grid; nonphysical or failed solves return None."""
    try:
        y = ode_emission(q, GRID_DAYS, temperature_C, initial_efflux)
    except (RuntimeError, ValueError):
        return None
    out = log_y(y)
    if cap is not None:
        out = np.minimum(out, cap)
    return out


# ----------------------------------------------------------------------------- data

def load_series(include_supplement: bool = False) -> list[dict]:
    """Return one dict per experiment (series), ordered by experiment ID.

    Primary: the four audited WT tomato publications (27 readings). Supplement: the five
    Üstün et al. (2022) cultivars from one paper, whose storage temperature is assumed 20 °C.
    """
    from scripts.ethylene_dataset import load_master, task_view
    import ustun_supplement as ustun

    _, rows = task_view("wt_tomato")
    if include_supplement:
        _, labels = load_master()
        rows = ustun.add_ustun(rows, labels)
    else:
        rows = rows.copy()
        rows["temperature_status"] = "reported"
    series = []
    for dataset_id, g in rows.groupby("synthetic_dataset_id", sort=True):
        g = g.sort_values("time_days")
        days = g.time_days.to_numpy(float)
        y = g.ethylene_uL_kg_h.to_numpy(float)
        temperature = float(g.temperature_C.iloc[0])
        label = str(g.fruit_label.iloc[0]) if "fruit_label" in g and pd.notna(g.fruit_label.iloc[0]) else dataset_id
        series.append(dict(
            id=dataset_id,
            label=label,
            cultivar=(str(g.cultivar.iloc[0]) if pd.notna(g.cultivar.iloc[0]) else "not reported (cherry)"),
            publication=str(g.primary_publication_url.iloc[0]),
            temperature_C=temperature,
            temperature_status=str(g.temperature_status.iloc[0]),
            days=days,
            rel_days=days - days[0],
            y=y,
            initial_efflux=float(wt.starting_efflux(y[0], temperature)),
            observation_ids=g.observation_id.tolist(),
        ))
    return series


SHORT_NAMES = {
    "synthetic_data_#18": "Rojito", "synthetic_data_#42": "Micro-Tom",
    "synthetic_data_#53": "Ailsa Craig", "synthetic_data_#54": "Cherry",
    "synthetic_data_#10": "Olmeca", "synthetic_data_#49": "Torry", "synthetic_data_#64": "Yukselkoy",
    "synthetic_data_#79": "Gulpembe", "synthetic_data_#83": "Alberty",
}


def short(series_or_id) -> str:
    key = series_or_id["id"] if isinstance(series_or_id, dict) else series_or_id
    return SHORT_NAMES.get(key, key)


def interp_grid(log_curves, rel_days):
    """Linear interpolation of grid curves (..., n_grid) at rel_days."""
    rel_days = np.asarray(rel_days, float)
    idx = np.clip(np.floor(rel_days / GRID_STEP).astype(int), 0, len(GRID_DAYS) - 2)
    w = (rel_days - GRID_DAYS[idx]) / GRID_STEP
    return log_curves[..., idx] * (1 - w) + log_curves[..., idx + 1] * w
