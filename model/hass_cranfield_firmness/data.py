"""Load the Cranfield Hass data (Landahl & Terry; CC BY 4.0) exactly as protocol.json defines.

Returns long tables with one row per fruit-day: fruit id, treatment, origin, temperature, day,
frequency (mean of the valid lasers). Nothing is modelled here.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "data" / "external" / "hass_cranfield_ldv" / "extracted"
PROTOCOL = json.loads((HERE / "protocol.json").read_text(encoding="utf-8"))
LOW, HIGH = 250.0, 2500.0             # failed-impact limits (protocol "measurement")
SPAIN_DAY = {1: 0.0, 3: 2.0, 4: 3.0, 5: 4.0, 7: 6.0}
TREATMENTS = ["ethyl", "box non", "noBox"]


def _valid(x):
    x = pd.to_numeric(x, errors="coerce")
    return x.where((x >= LOW) & (x <= HIGH))


def spain() -> pd.DataFrame:
    r = pd.read_csv(RAW / "Spain LDV_repeated.csv")
    if len(r) != 4500 or sorted(r.treat.unique()) != sorted(TREATMENTS):
        raise ValueError("Spain LDV_repeated.csv is not the expected 4,500-row, three-treatment file.")
    seed, stem = _valid(r["maxfreq"]), _valid(r["maxfreq.1"])
    out = pd.DataFrame(dict(
        fruit=r.treat + "-" + (r.label % 1000).astype(str),
        treatment=r.treat, origin="Spain", temperature_C=18.0,
        day=(r.label // 1000).map(SPAIN_DAY), freq_seed=seed, freq_stem=stem,
        freq=pd.concat([seed, stem], axis=1).mean(axis=1)))
    if out.day.isna().any():
        raise ValueError("Unexpected Spain day code.")
    return out.dropna(subset=["freq"]).sort_values(["fruit", "day"]).reset_index(drop=True)


def chile() -> pd.DataFrame:
    c = pd.read_csv(RAW / "size18size22_Chile.csv")
    f = c.dropna(subset=["freq_1"]).copy()
    f["freq"] = _valid(f["freq_1"])
    out = pd.DataFrame(dict(fruit="chile-" + f["size"].astype(str) + "-" + f.fruit.astype(str),
                            treatment="noBox", origin="Chile", temperature_C=12.0,
                            day=f.day.astype(float), size=f["size"], freq=f.freq))
    return out.dropna(subset=["freq"]).sort_values(["fruit", "day"]).reset_index(drop=True)


def destructive() -> pd.DataFrame:
    d = pd.read_csv(RAW / "Spain LDV_destructive.csv")
    l1, l2 = _valid(d["laser1"]), _valid(d["laser2"])
    out = pd.DataFrame(dict(day=d.day, treatment=d.treatment, max_load_lbf=pd.to_numeric(d["Max. load [lbf]"], errors="coerce"),
                            freq=pd.concat([l1, l2], axis=1).mean(axis=1)))
    return out.dropna(subset=["freq", "max_load_lbf"]).query("max_load_lbf > 0").reset_index(drop=True)


def calibration(dest=None):
    """log10(max load, lbf) = alpha + beta * frequency, fitted on Spain destructive fruit only.

    Returns alpha, beta, residual SD, n and the frequency equivalent to 7 lbf (ready-to-eat bound).
    """
    dest = destructive() if dest is None else dest
    X = np.column_stack([np.ones(len(dest)), dest.freq])
    y = np.log10(dest.max_load_lbf)
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ coef
    r = float(np.corrcoef(dest.freq, y)[0, 1])
    return dict(alpha=float(coef[0]), beta=float(coef[1]), resid_sd=float(resid.std(ddof=2)), n=int(len(dest)),
                r=r, ready_freq_hz=float((np.log10(7.0) - coef[0]) / coef[1]))


def wide(long: pd.DataFrame) -> pd.DataFrame:
    return long.pivot_table(index=["fruit", "treatment", "origin", "temperature_C"], columns="day", values="freq")
