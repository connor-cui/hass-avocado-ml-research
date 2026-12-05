"""Synthetic Ailsa Craig data, one file per original dataset, generated fold-honestly (2026-12-05).

AI-written code (Claude), at the user's request: "use the synthetic generation methods that are in that
giant folder and then use that as data too ... treat as synthetic data and each original dataset should
be in its own thing".

The three generators follow the methods in `synthetic_data/` (Synthetic_Data_Methods.md), applied to the
Ailsa Craig model instead of the cherry-tomato core:
  mech_interp   Gwanpua mechanistic interpolation: the series' own fitted curve on a 0.25 d grid inside its
                observed window (Gwanpua_MechanisticInterpolation_SyntheticData.ipynb).
  param_sample  Gwanpua Monte Carlo / Wendering parameter sampling: Vmax, kclim_ref, Km_clim, f0 and the lab
                scale drawn independently and uniformly within +/-10 % of the series' fitted values (f0 via its gap
                above the take-off threshold, see sample_params); days 0-16
                (Gwanpua2018_HassEthylene_MonteCarlo.ipynb, Wendering_ParameterSampling_SyntheticData.ipynb).
                The +/-10 % box is a designed scenario, not a confidence interval.
  obs_noise     Gaussian observation noise (AugGuide_GaussianNoise_SyntheticData.ipynb): the measured points,
                each multiplied by 1 + e, e ~ N(0, 0.05); negatives clipped to 0. Robustness use only.

Rules (AGENTS.md and docs/ailsa_craig_fit_plan.md):
  * Every row is labelled synthetic and keeps its source series, lab and fold. Nothing here is a measurement.
  * Fold-honest: for held-out lab H, synthetic rows come only from the LOLO fold fit that never saw H, and only
    for H's training series. Synthetic copies never cross a fold boundary.
  * The mechanistic model is never refitted to its own synthetic trajectories. They are used only by the
    data-driven predictors in stage5_synth.py and by the recovery study in synthetic_recovery.py.
  * fold = "ALL" rows come from the full-data fit and are descriptive only (never used in a LOLO score).

Output: data/synthetic/ailsa_craig/<Dataset ID>.csv, one file per original dataset.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402

TAG = "qss_k15_lw" + F.RUN_SUFFIX
SYN_DIR = ROOT / "data" / "synthetic" / "ailsa_craig" / F.RUN_SUFFIX.strip("_")   # one folder per dev set
N_SAMPLE = 100
BOX = 0.10
NOISE_SD = 0.05
T_BANK = np.round(np.arange(0.0, 16.0 + 1e-9, 0.25), 2)
SEED = 20261205


def fold_fits(tag=TAG):
    """{held-out lab or 'ALL': (shared, {series: f0}, {lab: log scale})} from saved fits."""
    out = {}
    fp = pd.read_csv(F.OUT / f"lolo_{tag}_fold_parameters.csv")
    f0 = pd.read_csv(F.OUT / f"lolo_{tag}_fold_f0.csv")
    sc = pd.read_csv(F.OUT / f"lolo_{tag}_fold_lab_scales.csv")
    names = ["Vmax", "kclim_ref", "Km_clim", "kdiff_ref", "Ea_clim"]
    for _, r in fp.iterrows():
        h = r["Held-out lab"]
        out[h] = ({k: float(r[k]) for k in names},
                  dict(zip(f0.loc[f0["Held-out lab"] == h, "Series"], f0.loc[f0["Held-out lab"] == h, "f0"])),
                  {lab: float(np.log(s)) for lab, s in zip(sc.loc[sc["Held-out lab"] == h, "Lab"],
                                                            sc.loc[sc["Held-out lab"] == h, "Scale"])})
    full = json.loads((F.OUT / f"fit_{tag}.json").read_text())
    if "shared" in full:
        out["ALL"] = (full["shared"], full["f0"], {k: float(np.log(v)) for k, v in full["lab_scale"].items()})
    return out


def problem():
    meta = json.loads((F.OUT / f"fit_{TAG}.json").read_text())
    o = meta["options"]
    return F.Problem(F.load_series(F.DEV_SERIES), fixed=o["fixed"], c0_mode=o["c0_mode"],
                     free_ea=o["free_ea"], ext=o.get("ext"), weighting=o.get("weighting", "series"))


GAP_FLOOR = 0.02   # same floor as evaluate_ac._logit_floor


def logit(v):
    return float(np.log(v / (1 - v)))


def sample_params(shared, f0, s, n, rng, temp):
    """+/-10 % independent uniform box around one series' fitted values (designed scenarios).

    Critique fix (2026-12-05, reviewer A): f0 is perturbed on the scale of its gap above the take-off
    threshold f*(T) of the member's own parameters (as evaluate_ac bug fix 1 does for cold starts), so a
    member never falls below the threshold just because Vmax, kclim or Km moved. Each member keeps its gap,
    so it can be moved to another temperature without becoming a fruit that never ripens."""
    u = lambda: rng.uniform(1 - BOX, 1 + BOX, n)  # noqa: E731
    out = []
    vm, kc, km, ff, sc = u(), u(), u(), u(), u()
    lfs0 = F.Problem._logit_fstar(shared, temp)
    gap0 = max(logit(f0) - lfs0, GAP_FLOOR) if lfs0 is not None else None
    for j in range(n):
        sh = dict(shared, Vmax=shared["Vmax"] * vm[j], kclim_ref=shared["kclim_ref"] * kc[j],
                  Km_clim=shared["Km_clim"] * km[j])
        lfs = F.Problem._logit_fstar(sh, temp)
        if gap0 is not None and lfs is not None:
            gap = gap0 * ff[j]
            f0j = 1 / (1 + np.exp(-(lfs + gap)))
        else:
            gap, f0j = np.nan, float(np.clip(f0 * ff[j], 1e-6, 1 - 1e-6))
        out.append((sh, float(np.clip(f0j, 1e-6, 1 - 1e-6)), float(np.log(np.exp(s) * sc[j])), float(gap)))
    return out


def generate(prob, fits, ser, rng):
    rows = []
    base = {"Source dataset": ser["id"], "Lab": ser["lab"], "Temp (°C)": ser["temp"], "Synthetic": True}
    for fold, (shared, f0d, sd) in fits.items():
        if fold == ser["lab"] or ser["id"] not in f0d:
            continue                                   # held-out lab: no synthetic copies of its own data
        f0, s = f0d[ser["id"]], sd[ser["lab"]]
        tg = np.round(np.arange(ser["t"].min(), ser["t"].max() + 1e-9, 0.25), 2)
        y = prob.predict(shared, f0, s, ser, times=tg)
        rows += [{**base, "Fold (held-out lab)": fold, "Method": "mech_interp", "Trajectory": 0,
                  "Time (days)": t, "Ethylene synthetic (µL/kg/h)": v, "Inside observed window": True}
                 for t, v in zip(tg, y)]
        for j, (sh, ff, ss, gp) in enumerate(sample_params(shared, f0, s, N_SAMPLE, rng, ser["temp"])):
            y = prob.predict(sh, ff, ss, ser, times=T_BANK)
            inside = (T_BANK >= ser["t"].min()) & (T_BANK <= ser["t"].max())
            rows += [{**base, "Fold (held-out lab)": fold, "Method": "param_sample", "Trajectory": j,
                      "Time (days)": t, "Ethylene synthetic (µL/kg/h)": v, "Inside observed window": bool(w),
                      "Vmax": sh["Vmax"], "kclim_ref": sh["kclim_ref"], "Km_clim": sh["Km_clim"], "f0": ff,
                      "Log lab scale": ss, "Gap above threshold (logit)": gp} for t, v, w in zip(T_BANK, y, inside)]
        for j in range(N_SAMPLE):
            yn = np.clip(ser["y"] * (1 + rng.normal(0, NOISE_SD, len(ser["y"]))), 0, None)
            rows += [{**base, "Fold (held-out lab)": fold, "Method": "obs_noise", "Trajectory": j,
                      "Time (days)": t, "Ethylene synthetic (µL/kg/h)": v, "Inside observed window": True}
                     for t, v in zip(ser["t"], yn)]
    return rows


def check_reconstruction(prob, fits):
    """The full-data fit's per-series log-RMSE must be reproduced from the saved parameters."""
    if "ALL" not in fits:
        return
    full = json.loads((F.OUT / f"fit_{TAG}.json").read_text())
    shared, f0d, sd = fits["ALL"]
    for ser in prob.series:
        yh = prob.predict(shared, f0d[ser["id"]], sd[ser["lab"]], ser)
        r = np.sqrt(np.mean((np.log(ser["y"] + F.C_LOG) - np.log(yh + F.C_LOG)) ** 2))
        # f0 and scales are stored rounded to 4 decimals, so allow a small tolerance
        assert abs(r - full["rmse_log_by_series"][ser["id"]]) < 0.02, (ser["id"], r)


def load_synthetic(series_id, fold, method):
    d = pd.read_csv(SYN_DIR / f"{series_id}.csv")
    d = d[(d["Fold (held-out lab)"] == fold) & (d["Method"] == method)]
    assert d["Synthetic"].all()
    return d


def main():
    prob = problem()
    fits = fold_fits()
    check_reconstruction(prob, fits)
    SYN_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    for ser in prob.series:
        df = pd.DataFrame(generate(prob, fits, ser, rng))
        df.to_csv(SYN_DIR / f"{ser['id']}.csv", index=False)
        print(ser["id"], len(df), "rows;", df.groupby(["Fold (held-out lab)", "Method"]).size().unstack().to_dict())
    (SYN_DIR / "README.md").write_text(
        "# Synthetic Ailsa Craig data (AI-generated, not measurements)\n\n"
        "One CSV per original dataset, made by `model/ailsa_craig/synthetic_ac.py` (2026-12-05).\n"
        "Every row is synthetic. `Fold (held-out lab)` names the leave-one-lab-out fold whose fit made it; that\n"
        "fold never saw the named lab, and a dataset never has rows for its own lab's fold. `ALL` rows come from\n"
        "the full-data fit and are descriptive only. Methods: `mech_interp` (fitted curve inside the observed\n"
        "window), `param_sample` (+/-10 % designed parameter box, days 0-16; not a confidence interval),\n"
        "`obs_noise` (measured points x (1 + N(0, 0.05)); robustness only). Never pool these with the real data\n"
        "in `data/experimental/`, and never refit the mechanistic model to them as if they were measurements.\n",
        encoding="utf-8")


if __name__ == "__main__":
    main()
