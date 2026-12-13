"""Peak-timing error of every cold-start forecast in the six-lab leave-one-lab-out development run.

AI-written (Claude), 2026-12-13. Development data only (test-B training set T22). Reuses the frozen step-3 objects:
the frozen evaluate_ac LOLO fold fits for Gwanpua v2 and the saved SITAR fold fits, and rebuilds the empirical mean
curves per fold exactly as testB_step3.cmd_directions does. Each forecast is evaluated on a 0.05 d grid over the
series' observed span; its peak day is compared with the observed peak day (time of the largest reading).
Declared in the deviations log (2026-12-13 15:30, extended 15:50 to all frozen cold competitors).

Usage: AC_DEV_SET=testB_train6_T22_20261212 .venv/Scripts/python.exe -I model/ailsa_craig/peak_timing_all_dev.py
"""
from __future__ import annotations

import os
import sys

os.environ.setdefault("AC_DEV_SET", "testB_train6_T22_20261212")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import json  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import testB_step3 as S  # noqa: E402

METHODS = [S.GW, S.SIT, S.FMN, S.KMN, S.ALN, S.TH]
OUT = S.ROOT / "results" / "ailsa_craig_fixes" / "peak_timing_all_dev.csv"


def main():
    series = S.train_series()
    od = S.BASE / "T22"
    meta = json.loads((S.F.OUT / f"fit_{S.FIT_TAG}.json").read_text())
    fp = pd.read_csv(S.F.OUT / f"lolo_{S.FIT_TAG}_fold_parameters.csv").set_index("Held-out lab")
    ff = pd.read_csv(S.F.OUT / f"lolo_{S.FIT_TAG}_fold_f0.csv")
    folds = json.loads((od / "sitar_lolo_folds.json").read_text())
    rows = []
    for held in sorted({s["lab"] for s in series}):
        tr = [s for s in series if s["lab"] != held]
        te = [s for s in series if s["lab"] == held]
        shared = {k: float(fp.loc[held, k]) for k in S.F.SHARED_ALL if k in fp.columns and pd.notna(fp.loc[held, k])}
        g = ff[ff["Held-out lab"] == held].set_index("Series")["gap"]
        gw = S.Gw(tr, meta, shared, sigma=fp.loc[held, "Fold sigma"], gaps=[g[s["id"]] for s in tr])
        sj = folds[held]
        h = S.sitar_h(sj)
        em = S.Empirical(tr)
        fns = {S.GW: gw.cold_log, S.SIT: lambda u: S.sitar_cold_log(sj, h, u)}
        for ser in te:
            grid = np.arange(ser["t"].min(), ser["t"].max() + 1e-9, 0.05)
            fine = dict(ser, t=grid, y=np.interp(grid, ser["t"], ser["y"]))
            j = int(np.argmax(ser["y"]))
            t_obs, cens = float(ser["t"][j]), j in (0, len(ser["y"]) - 1)
            for name in METHODS:
                fn = fns.get(name) or (lambda u, nm=name: em.cold_log(nm, u))
                z = S.grid_log(fn, fine)
                k = int(np.argmax(z))
                rows.append({"held": held, "series": ser["id"], "method": name, "obs_peak_day": t_obs,
                             "censored": cens, "fc_peak_day": float(grid[k]), "err_days": float(grid[k] - t_obs),
                             "height_log_ratio": float(z[k] - np.log(ser["y"][j] + S.C))})
        print("fold", held, "done", flush=True)
    d = pd.DataFrame(rows)
    d.to_csv(OUT, index=False)
    for name, sub in (("uncensored", d[~d.censored]), ("all", d)):
        a = sub.assign(ae=sub.err_days.abs())
        lab = a.groupby(["method", "held"]).ae.mean().unstack("held")
        gwl = lab.loc[S.GW]
        print(f"\n{name}: {a.series.nunique()} series")
        print(pd.DataFrame({"median_abs_days": a.groupby("method").ae.median(),
                            "lab_mean_abs_days": lab.mean(axis=1),
                            "within_2d": a.assign(w=a.ae <= 2).groupby("method").w.mean(),
                            "labs_gw_closer": [(gwl < lab.loc[m]).sum() if m != S.GW else np.nan for m in lab.index],
                            "median_height_log_ratio": a.groupby("method").height_log_ratio.median()}).round(2))


if __name__ == "__main__":
    main()
