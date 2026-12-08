"""POST HOC checks requested by the hardest-baseline audit B (results/hardest_baseline_audit_B.md), 8 Dec 2026.
Not preregistered; they make the auditor's hand calculations reproducible. AI-written (Claude).
  1. ORACLE: the best single-Ea Arrhenius rule fitted IN-SAMPLE on D1 itself (lower bound for any one-parameter rule).
  2. MATCHED-SLOPE: Arrhenius with the factor's own 10/20 C ratio (2.79).
  3. REFERENCE-DAY: the 21 C reference (interval-censored between sampling days 8 and 10) set to 8, 9, 10 d.
All on the D1 primary set (12, 15, 18, 24 C vs 21 C) and on 12-18 C (24 C set aside), mean of digitisers A and B.
  python posthoc_baseline_checks.py -> results/posthoc_baseline_checks.json
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar

import hardest_baseline as H
import score_holdout_v2 as S

HERE = Path(__file__).resolve().parent


def main():
    ext = json.loads((HERE / "extracted.json").read_text(encoding="utf-8"))["D1"]
    g = S.load_grid("D1")
    Tref = 21.0
    obs = {T: S.obs_days(ext["days_to_ripe"][f"{T:g}"], "mean") for T in (12.0, 15.0, 18.0, 24.0)}
    fit_t3 = json.loads((HERE / "results" / "hardest_baseline.json").read_text(encoding="utf-8"))["fitted_Ea_J_mol"]["FIT-T3"]
    factor_10_20 = json.loads((HERE / "results" / "hardest_baseline.json").read_text(encoding="utf-8"))["factor_ratio_10_20_central"]
    rules = {"FACTOR": lambda T: S.predict(g, T, Tref, "firmness_below_15N_day")[0],
             "FIT-T3": lambda T: H.ratio(fit_t3, T, Tref),
             "MATCHED-SLOPE": lambda T: H.ratio(H.ea_from_ratio(factor_10_20), T, Tref)}
    out = {"note": "POST HOC (not preregistered); reproduces the hardest-baseline audit B hand calculations."}
    for ref_days in (None, 8.0, 9.0, 10.0):
        d_ref = S.obs_days(ext["days_to_ripe"]["21"], "mean") if ref_days is None else ref_days
        r_obs = {T: d / d_ref for T, d in obs.items()}
        res = {}
        for setname, temps in (("primary_12_15_18_24", (12.0, 15.0, 18.0, 24.0)), ("cold_12_15_18", (12.0, 15.0, 18.0))):
            errs = {k: [abs(math.log(r_obs[T] / f(T))) for T in temps] for k, f in rules.items()}

            def oracle_loss(ea):
                return float(np.mean([abs(math.log(r_obs[T] / H.ratio(ea, T, Tref))) for T in temps]))
            o = minimize_scalar(oracle_loss, bounds=(0, 300000), method="bounded")
            res[setname] = {k: dict(mean=float(np.mean(v)), per_T=[round(x, 4) for x in v]) for k, v in errs.items()}
            res[setname]["ORACLE (in-sample)"] = dict(mean=float(o.fun), Ea_kJ=float(o.x) / 1000)
        out["reference_" + ("scored_%.2f_d" % d_ref if ref_days is None else "%g_d" % ref_days)] = res
    (HERE / "results" / "posthoc_baseline_checks.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    for k, v in out.items():
        if k == "note":
            continue
        print(k, {s: {r: round(x["mean"], 3) for r, x in t.items()} for s, t in v.items()})


if __name__ == "__main__":
    main()
