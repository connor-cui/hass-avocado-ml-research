"""Cross-study Hass ripening-time registry (one row per study x condition x endpoint).

Every row: study, harvest/origin, condition, constant storage temperature, endpoint, time in days,
source and how it was derived. Only constant-temperature conditions enter the temperature analysis;
Eaks 1983 cold-storage series (all ripened at 20 C after storage) are listed for completeness.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))


def gwanpua_peaks():
    """Day of the highest digitized ethylene reading per Gwanpua 2018 barrel (5, 10, 20 C)."""
    from scripts.ethylene_dataset import load_master
    _, lab = load_master()
    g = lab[lab.primary_publication_url.astype(str).str.contains("postharvbio.2017.10.002")].copy()
    rows = []
    for sid, d in g.groupby("series_id"):
        d = d.sort_values("time_days")
        i = d.ethylene_uL_kg_h.astype(float).idxmax()
        peak_day = float(d.loc[i, "time_days"])
        last_day = float(d.time_days.max())
        rows.append(dict(study="Gwanpua 2018", harvest="NZ 2017", condition=str(d.experimental_group.iloc[0]),
                         T_C=float(d.temperature_C.iloc[0]), endpoint="ethylene peak", days=peak_day,
                         at_last_reading=peak_day >= last_day, n_units=1,
                         derivation="day of maximum digitized ethylene reading (barrel of 20 fruit)"))
    return pd.DataFrame(rows)


def eaks_series():
    from scripts.ethylene_dataset import load_master
    _, lab = load_master()
    e = lab[lab.primary_publication_url.astype(str).str.contains("HortSci_1983")].copy()
    rows = []
    for sid, d in e.groupby("series_id"):
        d = d.sort_values("time_days")
        i = d.ethylene_uL_kg_h.astype(float).idxmax()
        rows.append(dict(study="Eaks 1983", harvest="California (pooled seasons)", condition=str(d.experimental_group.iloc[0]),
                         T_C=20.0, endpoint="ethylene peak after storage", days=float(d.loc[i, "time_days"]),
                         at_last_reading=bool(d.loc[i, "time_days"] >= d.time_days.max()), n_units=1,
                         derivation="day of maximum digitized ethylene at 20 C after cold storage (not used for temperature)"))
    return pd.DataFrame(rows)


def xavier_medians():
    ev = pd.read_csv(ROOT / "model/hass_thermal_time/results/fruit_events.csv")
    rows = []
    for g, d in ev.groupby("group"):
        for e in ("T3", "T5"):
            obs = d[e].dropna()
            rows.append(dict(study="Xavier 2024", harvest="Portugal 2022", condition=g,
                             T_C={"T10": 10.0, "T20": 20.0, "Tamb": 18.7}[g], endpoint=f"stage {e[1]} (visual)",
                             days=float(np.median(obs)), at_last_reading=False, n_units=int(len(obs)),
                             derivation=f"median first day of stage >= {e[1]} over fruit with observed event"))
    return pd.DataFrame(rows)


def cranfield_halftimes():
    """Day the median fruit-level resonant frequency falls halfway from day 0 to its lowest median (firmness proxy)."""
    sys.path.insert(0, str(ROOT / "model/hass_cranfield_firmness"))
    import data as CD  # noqa: E402
    rows = []
    for origin, long in (("Spain", CD.spain()), ("Chile", CD.chile())):
        if origin == "Spain":
            n = long.fruit.str.split("-").str[-1].astype(int)
            long = long.assign(fruit=long.treatment + "-" + ((n - 1) // 3 + 1).astype(str))
            long = long.groupby(["fruit", "treatment", "day"], as_index=False).freq.mean()
        for tr, d in long.groupby("treatment"):
            med = d.groupby("day").freq.median()
            half = (med.iloc[0] + med.min()) / 2
            days = med.index.to_numpy(float)
            vals = med.to_numpy(float)
            j = int(np.argmax(vals <= half))
            t_half = days[j - 1] + (vals[j - 1] - half) / (vals[j - 1] - vals[j]) * (days[j] - days[j - 1])
            rows.append(dict(study="Landahl & Terry (Cranfield)", harvest=origin, condition=f"{origin} {tr}",
                             T_C=18.0 if origin == "Spain" else 12.0, endpoint="firmness half-time (LDV)",
                             days=float(t_half), at_last_reading=False, n_units=int(d.fruit.nunique()),
                             derivation="linear interpolation of the median-fruit frequency half-way point"))
    sys.path.remove(str(ROOT / "model/hass_cranfield_firmness"))
    sys.modules.pop("data", None)
    return pd.DataFrame(rows)


def build():
    reg = pd.concat([gwanpua_peaks(), eaks_series(), xavier_medians(), cranfield_halftimes()], ignore_index=True)
    reg.to_csv(HERE / "hass_registry.csv", index=False)
    return reg


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    print(build()[["study", "harvest", "condition", "T_C", "endpoint", "days", "at_last_reading", "n_units"]].to_string())
