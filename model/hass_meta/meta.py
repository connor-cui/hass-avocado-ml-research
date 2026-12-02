"""EXPLORATORY random-effects meta-analysis of the apparent activation energy of Hass ripening timing.

For each study x endpoint with >= 2 constant temperatures, regress log(time) on 1/T: slope = Ea/R.
Uncertainty: fruit bootstrap where per-fruit data exist (Xavier, Cranfield); for Gwanpua (one barrel per
condition, 3 temperatures) the OLS standard error with 1 degree of freedom, inflated to a t(1) 68% width.
Random-effects model: Ea_s ~ N(mu, tau^2 + se_s^2); grid posterior with priors mu ~ N(70, 50^2) kJ/mol
and tau ~ HalfNormal(50) kJ/mol. Leave-one-study-out: predict each study's 10/20 C ratio from the rest.
Only air (untreated) Gwanpua barrels are used: exogenous-ethylene barrels peak when dosed.
Data were all previously seen; nothing here is confirmatory.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
R_GAS = 8.314
GWANPUA_PUBLISHED = {"climacteric (Eaclim)": 59.0, "softening (EaEsoft)": 136.0, "hue (EaEHue)": 275.0,
                     "frozen firmness-pathway timing (hass_thermal_time)": 66.7}


def slope(T_C, t):
    x = 1.0 / (np.asarray(T_C, float) + 273.15)
    y = np.log(np.asarray(t, float))
    A = np.column_stack([np.ones_like(x), x])
    coef, res, *_ = np.linalg.lstsq(A, y, rcond=None)
    return coef[1] * R_GAS / 1000.0, (A, y, coef)


def estimates():
    reg = pd.read_csv(HERE / "hass_registry.csv")
    rows = []
    # Gwanpua air barrels (calibration set): 5, 10, 20 C
    g = reg[(reg.study == "Gwanpua 2018") & reg.condition.str.contains("Cal") & reg.condition.str.contains("Air")]
    ea, (A, y, coef) = slope(g.T_C, g.days)
    resid = y - A @ coef
    s2 = float(resid @ resid) / max(len(y) - 2, 1)
    se_slope = math.sqrt(s2 * np.linalg.inv(A.T @ A)[1, 1]) * R_GAS / 1000.0
    rows.append(dict(study="Gwanpua 2018 (NZ 2017)", endpoint="ethylene peak (air barrels)", temps="5/10/20",
                     Ea_kJ=ea, se_kJ=se_slope * 1.84, se_method="OLS, 1 df, scaled to t(1) 68% width"))
    # Xavier: fruit bootstrap of the per-group median event time
    ev = pd.read_csv(ROOT / "model/hass_thermal_time/results/fruit_events.csv")
    rng = np.random.default_rng(1)
    Tmap = {"T10": 10.0, "T20": 20.0, "Tamb": 18.7}
    for e in ("T3", "T5"):
        d = {g_: ev[ev.group == g_][e].dropna().to_numpy() for g_ in ("T10", "T20")}
        est = slope([10, 20], [np.median(d["T10"]), np.median(d["T20"])])[0]
        bs = []
        for _ in range(2000):
            m = [np.median(rng.choice(d[g_], len(d[g_]))) for g_ in ("T10", "T20")]
            bs.append(slope([10, 20], m)[0])
        rows.append(dict(study="Xavier 2024 (Portugal 2022)", endpoint=f"stage {e[1]} median day", temps="10/20",
                         Ea_kJ=est, se_kJ=float(np.std(bs)), se_method="fruit bootstrap (2000)"))
    # Cranfield: Spain (18 C, 3 treatments pooled) vs Chile (12 C); different origin -> flagged
    c = reg[reg.study.str.contains("Cranfield")]
    spain = c[c.harvest == "Spain"].days.mean()
    chile = c[c.harvest == "Chile"].days.iloc[0]
    est = slope([12, 18], [chile, spain])[0]
    rows.append(dict(study="Cranfield (Chile 12 C vs Spain 18 C)", endpoint="firmness half-time", temps="12/18",
                     Ea_kJ=est, se_kJ=float("nan"), se_method="not estimable here; origin confounded with temperature"))
    return pd.DataFrame(rows)


def random_effects(est):
    """Grid posterior over (mu, tau) for a normal-normal random-effects model."""
    d = est.dropna(subset=["se_kJ"])
    y, s = d.Ea_kJ.to_numpy(), d.se_kJ.to_numpy()
    mu = np.linspace(-50, 250, 601)
    tau = np.linspace(0.1, 200, 400)
    M, Tt = np.meshgrid(mu, tau, indexing="ij")
    lp = -0.5 * ((M - 70) / 50) ** 2 - 0.5 * (Tt / 50) ** 2
    for yi, si in zip(y, s):
        v = Tt ** 2 + si ** 2
        lp += -0.5 * (yi - M) ** 2 / v - 0.5 * np.log(v)
    p = np.exp(lp - lp.max())
    p /= p.sum()
    pm, pt = p.sum(1), p.sum(0)
    q = lambda grid, w, a: float(np.interp(a, np.cumsum(w), grid))
    # predictive Ea for a NEW harvest: mu + tau * z
    rng = np.random.default_rng(2)
    flat = rng.choice(p.size, 20000, p=p.ravel())
    draws = M.ravel()[flat] + Tt.ravel()[flat] * rng.standard_normal(20000)
    return dict(mu_median=q(mu, pm, .5), mu_90=[q(mu, pm, .05), q(mu, pm, .95)],
                tau_median=q(tau, pt, .5), tau_90=[q(tau, pt, .05), q(tau, pt, .95)],
                new_harvest_Ea_90=[float(np.quantile(draws, .05)), float(np.quantile(draws, .95))],
                ratio_10_20_new_harvest_90=[float(np.exp(np.quantile(draws, .05) * 1e3 / R_GAS * (1 / 283.15 - 1 / 293.15))),
                                            float(np.exp(np.quantile(draws, .95) * 1e3 / R_GAS * (1 / 283.15 - 1 / 293.15)))],
                k=int(len(y)))


def main():
    est = estimates()
    pooled = random_effects(est)
    loo = []
    for i, r in est.dropna(subset=["se_kJ"]).iterrows():
        rest = est.dropna(subset=["se_kJ"]).drop(i)
        fit = random_effects(rest)
        lo, hi = fit["new_harvest_Ea_90"]
        loo.append(dict(left_out=f"{r.study} / {r.endpoint}", observed_Ea=r.Ea_kJ, predicted_90=[lo, hi],
                        inside=bool(lo <= r.Ea_kJ <= hi)))
    out = dict(estimates=est.to_dict("records"), random_effects=pooled, leave_one_out=loo,
               gwanpua_published_kJ=GWANPUA_PUBLISHED,
               note="Exploratory. Xavier T3 and T5 come from the same fruit and are not independent; the pooled "
                    "fit treats them as separate estimates, which overstates information. Cranfield is excluded "
                    "from pooling (origin confounded).")
    (HERE / "meta_results.json").write_text(json.dumps(out, indent=2, default=float), encoding="utf-8")
    pd.set_option("display.width", 200)
    print(est.round(1).to_string())
    print(json.dumps(pooled, indent=1))
    print(json.dumps(loo, indent=1, default=float))


if __name__ == "__main__":
    main()
