"""Stage 5 (2026-12-05): predictors trained on fold-honest synthetic data, each with a non-mechanistic control.

AI-written code (Claude), at the user's request to use the `synthetic_data/` generation methods "as data too",
treated as synthetic and kept per original dataset (files from synthetic_ac.py). Exploratory: chosen after
development results were seen.

For held-out lab H, every synthetic row used comes from H's LOLO fold fit and from H's training series only;
the held-out lab's measurements are used only as warm-start points (first k) and for scoring.

Methods (cold and warm k = 2, 3 on the same terms as the mean-curve baseline):
  Synthetic: mean curve on mechanistic interpolation
      The h = 2 d lab-weighted mean curve, built from each training series' dense mech_interp curve
      (inside its observed window only) instead of its sparse points.
  Control: mean curve on log-linear interpolation
      Same, but the dense curve is a straight line in log(y + 0.1) between the measured points (no mechanism).
  Synthetic: parameter-sample bank
      Every param_sample member (100 per training series, +/-10 % box) re-simulated at the held-out series'
      temperature, keeping its gap above the take-off threshold (critique fix A1, 2026-12-05). Cold: lab-weighted mean of log(y + 0.1). Warm: each member gets a level shift b
      (prior SD 1, residual SD 0.3, as the template and mean curve) and a weight proportional to its
      lab-equal base weight times exp(-cost / 2) on the first k points.
  Control: observed-noise bank
      Same weighting, but the members are the obs_noise copies of the training series, interpolated
      log-linearly on the 25 C-equivalent axis (Q10 = 2) with flat ends (no mechanism).
Output: results/ailsa_craig_fit/lolo_synth_<tag>_points.csv (same columns as other LOLO point files).
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402
from model.ailsa_craig import baseline_meancurve as MC  # noqa: E402
from model.ailsa_craig import synthetic_ac as SY  # noqa: E402

C = F.C_LOG
GRID = np.round(np.arange(0.0, 20.0 + 1e-9, 0.25), 2)
NAMES = {"s1": "Synthetic: mean curve on mechanistic interpolation",
         "c1": "Control: mean curve on log-linear interpolation",
         "s2": "Synthetic: parameter-sample bank",
         "c2": "Control: observed-noise bank"}
CONTROL_OF = {NAMES["s1"]: NAMES["c1"], NAMES["s2"]: NAMES["c2"]}


def lab_weights(train):
    labs = {}
    for s in train:
        labs.setdefault(s["lab"], []).append(s["id"])
    return {sid: 1.0 / (len(labs) * len(v)) for v in labs.values() for sid in v}


def loglin(ser_t, ser_y, grid):
    return np.exp(np.interp(grid, ser_t, np.log(ser_y + C))) - C


def bank_predict(Z, w, z_obs_k):
    """Z: members x times (log scale), w: base weights. Returns cold, and warm pred for the given k points."""
    cold = w @ Z / w.sum()
    if z_obs_k is None:
        return cold, None
    k = len(z_obs_k)
    r = z_obs_k[None, :] - Z[:, :k]
    b = (r.sum(1) / 0.09) / (k / 0.09 + 1.0)
    cost = ((r - b[:, None]) ** 2).sum(1) / 0.09 + b ** 2
    lw = np.log(w) - 0.5 * cost
    ww = np.exp(lw - lw.max())
    ww /= ww.sum()
    return cold, ww @ (Z + b[:, None])


def _sim_members(args):
    prob, members, temp = args
    ser = {"temp": temp, "t": GRID}
    return [prob.predict(sh, f0, s, ser, times=GRID) for sh, f0, s in members]


def fold(held, prob, fits, series, workers):
    train = [s for s in series if s["lab"] != held]
    test = [s for s in series if s["lab"] == held]
    w_ser = lab_weights(train)
    shared = fits[held][0]
    pts = []
    # --- S1 / C1: densified mean curves
    dens_mech, dens_lin = [], []
    for s in train:
        d = SY.load_synthetic(s["id"], held, "mech_interp")
        dens_mech.append({**s, "t": d["Time (days)"].to_numpy(), "y": d["Ethylene synthetic (µL/kg/h)"].to_numpy()})
        g = np.round(np.arange(s["t"].min(), s["t"].max() + 1e-9, 0.25), 2)
        dens_lin.append({**s, "t": g, "y": loglin(s["t"], s["y"], g)})
    curves = {"s1": MC.build_curve(dens_mech, MC.PRIMARY_H), "c1": MC.build_curve(dens_lin, MC.PRIMARY_H)}
    # --- S2: parameter-sample members, re-simulated at each held-out temperature
    members, base_w = [], []
    for s in train:
        d = SY.load_synthetic(s["id"], held, "param_sample").drop_duplicates("Trajectory")
        for _, r in d.iterrows():
            members.append((dict(shared, Vmax=r["Vmax"], kclim_ref=r["kclim_ref"], Km_clim=r["Km_clim"]),
                            float(r["f0"]), float(r["Log lab scale"]), float(r["Gap above threshold (logit)"])))
            base_w.append(w_ser[s["id"]] / len(d))
    base_w = np.array(base_w)
    sims = {}
    for temp in sorted({s["temp"] for s in test}):
        # Critique fix (2026-12-05, reviewer A): move each member to the held-out temperature by its gap above
        # the take-off threshold, not its raw f0 (raw f0 from 25 C is often sub-threshold at 20 C).
        moved = []
        for sh, f0, sc_, gap in members:
            lfs = F.Problem._logit_fstar(sh, temp)
            f0t = f0 if (lfs is None or not np.isfinite(gap)) else float(1 / (1 + np.exp(-(lfs + gap))))
            moved.append((sh, f0t, sc_))
        chunks = [moved[i::workers] for i in range(workers)]
        with ProcessPoolExecutor(workers) as ex:
            res = list(ex.map(_sim_members, [(prob, c, temp) for c in chunks]))
        out = [None] * len(members)
        for i, rr in enumerate(res):
            for j, y in enumerate(rr):
                out[i + j * workers] = y
        sims[temp] = np.log(np.clip(np.array(out), 0, None) + C)
    # --- C2: observed-noise members on the 25 C-equivalent axis
    nz, nz_w = [], []
    for s in train:
        d = SY.load_synthetic(s["id"], held, "obs_noise")
        t25 = s["t"] * 2 ** ((s["temp"] - 25) / 10)
        for _, g in d.groupby("Trajectory"):
            nz.append((t25, np.log(g["Ethylene synthetic (µL/kg/h)"].to_numpy() + C)))
            nz_w.append(w_ser[s["id"]] / d["Trajectory"].nunique())
    nz_w = np.array(nz_w)
    for ser in test:
        t25 = ser["t"] * 2 ** ((ser["temp"] - 25) / 10)
        z = np.log(ser["y"] + C)
        preds = {}
        for key, m in curves.items():
            preds[key] = (np.exp(m(t25)) - C,
                          MC.warm(m, ser) if len(ser["y"]) >= 3 else None,
                          MC.warm(m, ser, k_fit=3) if len(ser["y"]) >= 4 else None)
        Zs = np.array([np.interp(ser["t"], GRID, row) for row in sims[ser["temp"]]])
        Zc = np.array([np.interp(t25, tt, zz) for tt, zz in nz])
        for key, Z, w in [("s2", Zs, base_w), ("c2", Zc, nz_w)]:
            cold, _ = bank_predict(Z, w, None)
            w2 = bank_predict(Z, w, z[:2])[1] if len(z) >= 3 else None
            w3 = bank_predict(Z, w, z[:3])[1] if len(z) >= 4 else None
            ex = lambda v: None if v is None else np.exp(v) - C  # noqa: E731
            preds[key] = (np.exp(cold) - C, ex(w2), ex(w3))
        for key, (cold, w2, w3) in preds.items():
            for j in range(len(ser["y"])):
                pts.append({"Held-out lab": held, "Series": ser["id"], "Model": NAMES[key], "Index": j,
                            "t": float(ser["t"][j]), "Temp": ser["temp"], "y": float(ser["y"][j]),
                            "Cold pred": float(cold[j]),
                            "Warm pred": float(w2[j]) if w2 is not None else np.nan,
                            "Warm3 pred": float(w3[j]) if w3 is not None else np.nan,
                            "Cold CRPS": np.nan, "Cold PIT": np.nan})
    return pts


def main(workers=3):
    prob = SY.problem()
    fits = SY.fold_fits()
    series = F.load_series(F.DEV_SERIES)
    pts = []
    for held in sorted({s["lab"] for s in series}):
        pts += fold(held, prob, fits, series, workers)
        print(held, "done", flush=True)
    df = pd.DataFrame(pts)
    df.to_csv(F.OUT / f"lolo_synth_{SY.TAG}_points.csv", index=False)
    print(df.groupby("Model").size())


if __name__ == "__main__":
    main()
