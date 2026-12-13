"""Fix study: cold-start predictions with the official evaluate_ac v2 rule, recomputed from the saved fold fits.

AI-written (Claude), 2026-12-13. Development data only. No refitting: each fold's shared parameters, training f0,
lab scales and sigma come from results/ailsa_craig_fixes/summary_<variant>.json.

Why: fixes_lolo.py pooled raw logit f0 by stage, which ignores temperature. The plan's rule (a) compares against
v2 "recomputed with the same code", and the official v2 cold start (evaluate_ac, fixes 1 and 16) pools the gap
logit f0 - logit f*(T) above the take-off threshold at each series' temperature, lab-weighted by stage group, then
mixes one prediction per training gap (gap kept >= 0.05) with SD sqrt(sigma^2 + mean(log lab scale^2)).
This script applies that rule to every variant. The threshold f*(T) is found numerically for each variant's own
kinetics (Hill gate, capacity f^m); for the base kinetics it equals simulate_ac.take_off_threshold.

Usage: .venv/Scripts/python.exe -I model/ailsa_craig/fixes_cold_official.py [variant ...]
"""
from __future__ import annotations

import os
import sys

os.environ.setdefault("AC_DEV_SET", "testB_train6_T22_20261212")

import json  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.optimize import brentq  # noqa: E402
from scipy.special import expit, logit  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fixes_lolo as X  # noqa: E402
from model.ailsa_craig.simulate_ac import EA_DIFF, arrhenius, take_off_threshold  # noqa: E402

F, E, C = X.F, X.E, X.C
OUT = X.OUT


def _gate_vec(c, km, n):
    r = (c / km) ** n
    return r / (1.0 + r)


def _excess(f, sh, temp_c):
    """max over C of (production balance) - Km-scaled: > 0 iff a positive quasi-steady state exists at f."""
    tk = temp_c + 273.15
    kd = arrhenius(sh["kdiff_ref"], EA_DIFF, tk)
    kc = arrhenius(sh["kclim_ref"], sh.get("Ea_clim", X.EA0), tk)
    km, n = sh["Km_clim"], sh.get("n_hill", 1.0)
    a = sh["Vmax"] * f ** sh.get("m_cap", 0.0) * kc * f * (1 - f)
    if n == 1.0:
        return a / kd - km
    cs = km * np.geomspace(1e-3, 1e3, 600)
    return float(np.max(a * _gate_vec(cs, km, n) / kd - cs)) / km


def f_star(sh, temp_c):
    """Smallest f in (0, 1) with a positive quasi-steady state; nan if none."""
    grid = expit(np.linspace(-14, 14, 561))
    v = np.array([_excess(f, sh, temp_c) for f in grid])
    pos = np.where(v > 0)[0]
    if pos.size == 0:
        return float("nan")
    j = pos[0]
    if j == 0:
        return float(grid[0])
    return float(brentq(lambda f: _excess(f, sh, temp_c), grid[j - 1], grid[j], xtol=1e-14))


def reference(sh, temps):
    fs = {t: f_star(sh, t) for t in temps}
    ok = all(np.isfinite(v) and 0 < v < 1 for v in fs.values())
    return {t: (float(logit(v)) if ok else 0.0) for t, v in fs.items()}, ok


def run(variant):
    summ = json.loads((OUT / f"summary_{variant}.json").read_text(encoding="utf-8"))
    series = F.load_series(F.DEV_SERIES)
    temps = sorted({s["temp"] for s in series})
    rows, checks, oks = [], [], []
    for fold in summ["folds"]:
        held, sh = fold["held"], fold["shared"]
        train = [s for s in series if s["lab"] != held]
        test = [s for s in series if s["lab"] == held]
        ref, ok = reference(sh, temps)
        oks.append(bool(ok))
        if variant.replace("_seeded", "") in ("base", "lag", "ea_prior"):
            for t in temps:
                tk = t + 273.15
                kd = arrhenius(sh["kdiff_ref"], EA_DIFF, tk)
                kc = arrhenius(sh["kclim_ref"], sh.get("Ea_clim", X.EA0), tk)
                checks.append(abs(expit(ref[t]) - take_off_threshold(sh["Vmax"], kd, kc, sh["Km_clim"], 1.0))
                              if ok else 0.0)
        f0 = np.array([fold["f0"][s["id"]] for s in train])
        gaps = [float(logit(f0[i]) - ref[s["temp"]]) for i, s in enumerate(train)]
        groups = E.gap_groups(train, gaps)
        log_s = np.log(np.array(list(fold["lab_scale"].values())))
        sd_mix = float(np.sqrt(fold["sigma"] ** 2 + np.mean(log_s ** 2)))
        prob = X.VProblem(train, variant.replace("_seeded", ""))
        for ser in test:
            gv, gw = E.pick_group(groups, ser["id"])
            z = np.log(ser["y"] + C)
            comps = []
            for g in gv:
                f0c = float(expit(ref[ser["temp"]] + (max(g, 0.05) if ok else g)))
                try:
                    comps.append(np.log(np.clip(prob._sim(sh, f0c, ser, ser["t"]), 0, None) + C))
                except (RuntimeError, ValueError):
                    comps.append(np.full(len(z), np.nan))
            comps = np.array(comps)
            pred_log = gw @ comps
            for j in range(len(z)):
                crps, pit = E.crps_pit(z[j], comps[:, j], np.full(len(gv), sd_mix), gw)
                rows.append({"variant": variant, "held": held, "series": ser["id"], "stage": E.STAGE.get(ser["id"]),
                             "t": float(ser["t"][j]), "temp": ser["temp"], "y": float(ser["y"][j]),
                             "pred": float(np.exp(pred_log[j]) - C), "res": float(z[j] - pred_log[j]),
                             "crps": float(crps), "pit": float(pit), "crps_hier": float(crps), "pit_hier": float(pit)})
    out, d = X.summarise(rows)
    out.update({"variant": variant, "cold_rule": "official v2 gap reference (evaluate_ac fixes 1, 16)",
                "max_threshold_check_vs_simulate_ac": float(max(checks)) if checks else None,
                "threshold_ok_every_fold": all(oks),
                "folds": summ["folds"]})
    d.to_csv(OUT / f"points_official_{variant}.csv", index=False)
    (OUT / f"summary_official_{variant}.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    print(variant, {k: round(v, 3) for k, v in out.items() if isinstance(v, float)})


if __name__ == "__main__":
    vs = sys.argv[1:] or [v + sfx for v in X.VARIANTS for sfx in ("", "_seeded")
                          if (OUT / f"summary_{v}{sfx}.json").exists()]
    for v in vs:
        run(v)
