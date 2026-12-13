"""Fix study, referee check (development data, in sample): is cap's gain about peak asymmetry?

AI-written (Claude), 2026-12-13, after the independent referee report on the fix study. Declared in the deviations log
before any of these fits. All 13 development series, one fit per variant, same starts:
  base       Gwanpua v2 structure
  cap        production x f^m          (asymmetry in the predicted direction: capacity grows with ripeness)
  anticap    production x (1-f)^m      (asymmetry in the wrong direction)
  sym        production x (f(1-f))^m   (symmetric, same flexibility)
  cap_kmfix  cap with Km_clim fixed at the base value
The mechanism claim survives only if cap clearly beats sym and anticap and its gain is not confined to the
pre-climacteric points.

Outputs in results/ailsa_craig_fixes/insample/: fits.json, phase_rms.csv, shape.csv, temp_bias.csv, summary.md.
"""
from __future__ import annotations

import os
import sys

os.environ.setdefault("AC_DEV_SET", "testB_train6_T22_20261212")

import json  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fixes_lolo as X  # noqa: E402

F, C = X.F, X.C
OUT = X.OUT / "insample"
VARS = ["cap", "anticap", "sym", "cap_kmfix"]
N_STARTS = 8
SEED = 4242


def problem(variant, km_fixed=None):
    series = F.load_series(F.DEV_SERIES)
    prob = X.VProblem(series, "cap" if variant == "cap_kmfix" else variant)
    prob.variant = variant
    if variant == "cap_kmfix":
        prob.fixed["Km_clim"] = km_fixed
        prob.free_shared = [k for k in prob.free_shared if k != "Km_clim"]
    return prob


def seed_from(prob, base):
    sh = base["shared"]
    x = [np.log(X.NEST[k]) if k in X.NEST else np.log(sh[k]) for k in prob.free_shared]
    f0 = np.array([base["f0"][s["id"]] for s in prob.series])
    x += list(np.log(f0 / (1 - f0)))
    x += list(np.log([base["lab_scale"][lab] for lab in prob.labs]))
    lo, hi = prob.bounds()
    return np.clip(np.array(x), lo + 1e-6, hi - 1e-6)


def run(args):
    variant, base = args
    prob = problem(variant, base["shared"]["Km_clim"] if base else None)
    best = X.fit(prob, N_STARTS, SEED, extra=seed_from(prob, base) if base else None)
    shared, f0, s = prob.unpack(np.asarray(best["x"]))
    return {"variant": variant, "shared": shared, "sigma": prob.sigma, "cost": best["cost"],
            "f0": dict(zip([q["id"] for q in prob.series], f0.tolist())),
            "lab_scale": dict(zip(prob.labs, np.exp(s).tolist())), "x": best["x"]}


def phases(t, y):
    ip = int(np.argmax(y))
    ph = np.where(np.arange(len(y)) < ip, "rise", np.where(np.arange(len(y)) == ip, "peak", "fall")).astype(object)
    pre = (np.arange(len(y)) < ip) & (y < 0.2 * y.max())
    ph[pre] = "pre-climacteric"
    return ph


def slopes(t, z):
    """Steepest rise and steepest fall of log(y + c) between consecutive points (per day)."""
    d = np.diff(z) / np.diff(t)
    return (float(d.max()) if len(d) else np.nan), (float(d.min()) if len(d) else np.nan)


def analyse(fits):
    series = F.load_series(F.DEV_SERIES)
    rows, shape, bias = [], [], []
    for v, fit in fits.items():
        prob = problem(v, fits["base"]["shared"]["Km_clim"])
        for ser in series:
            lab_s = np.log(fit["lab_scale"][ser["lab"]])
            yh = prob.predict(fit["shared"], fit["f0"][ser["id"]], lab_s, ser)
            z, zh = np.log(ser["y"] + C), np.log(yh + C)
            for p, r in zip(phases(ser["t"], ser["y"]), z - zh):
                rows.append({"variant": v, "series": ser["id"], "temp": ser["temp"], "phase": p, "res": r})
            tt = np.linspace(ser["t"].min(), ser["t"].max(), 200)
            zd = np.log(prob.predict(fit["shared"], fit["f0"][ser["id"]], lab_s, ser, times=tt) + C)
            ro, fo = slopes(ser["t"], z)
            rf, ff = slopes(tt, zd)
            shape.append({"variant": v, "series": ser["id"], "obs_rise": ro, "obs_fall": fo, "fit_rise": rf, "fit_fall": ff})
    d = pd.DataFrame(rows)
    ph = d.groupby(["variant", "phase"])["res"].apply(lambda r: float(np.sqrt(np.mean(r ** 2)))).unstack().round(3)
    ph["all"] = d.groupby("variant")["res"].apply(lambda r: float(np.sqrt(np.mean(r ** 2)))).round(3)
    sh = pd.DataFrame(shape)
    both = sh[(sh.obs_rise > 0) & (sh.obs_fall < 0) & (sh.fit_rise > 0) & (sh.fit_fall < 0)].copy()
    both["obs_ratio"] = both.obs_rise / -both.obs_fall
    both["fit_ratio"] = both.fit_rise / -both.fit_fall
    shp = both.groupby("variant")[["obs_ratio", "fit_ratio"]].median().round(2)
    shp["n_series"] = both.groupby("variant").size()
    tb = d.groupby(["variant", "temp"])["res"].mean().unstack().round(3)
    return ph, shp, tb, sh


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    base = run(("base", None))
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(run, [(v, base) for v in VARS]))
    fits = {"base": base, **{r["variant"]: r for r in res}}
    (OUT / "fits.json").write_text(json.dumps(fits, indent=1, default=float), encoding="utf-8")
    ph, shp, tb, sh = analyse(fits)
    ph.to_csv(OUT / "phase_rms.csv")
    shp.to_csv(OUT / "shape.csv")
    tb.to_csv(OUT / "temp_bias.csv")
    sh.to_csv(OUT / "shape_by_series.csv", index=False)
    pars = pd.DataFrame({v: {k: f["shared"].get(k) for k in ("Vmax", "kclim_ref", "Km_clim", "m_cap", "m_anti", "m_sym")}
                         | {"sigma": f["sigma"]} for v, f in fits.items()}).T
    pars.to_csv(OUT / "params.csv")
    txt = ("Log-RMS by phase (in sample)\n" + ph.to_string() + "\n\nMedian rise/fall log-slope ratio (series with both)\n"
           + shp.to_string() + "\n\nMean log residual by temperature (obs - fit)\n" + tb.to_string()
           + "\n\nParameters\n" + pars.to_string())
    (OUT / "summary.md").write_text("```\n" + txt + "\n```\n", encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
