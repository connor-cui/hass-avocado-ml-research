"""Comprehensive evaluation of the headline temperature factor (and baselines) across ALL ripening-time data in the
project, plus a summary of the ethylene-forecast scorecards. Reads only saved, committed results; computes nothing
new about the model itself. Descriptive (post hoc): every data set here has been seen. AI-written (Claude).
  python eval_all.py -> results/metrics.json, results/points.csv, results/summary.txt

Unit of analysis: a ripening-time RATIO r = days(T) / days(Tref) within one data set/batch; errors are on ln r.
Models: FACTOR (frozen Gwanpua, Qian & East 2018 mechanism, central chamber-0.0 run; Monte Carlo draws for intervals),
Q10=2, FIT-T3 (Arrhenius fitted on Xavier 10/20 C; in-sample on Xavier), BLIND (ratio 1), plus two in-sample oracles:
ORACLE-Q10 (one Q10 fitted on all points) and ORACLE-Q10-per-set (one Q10 per data set).
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
M = HERE.parent
sys.path.insert(0, str(M / "hass_blind_holdout"))
sys.path.insert(0, str(M / "hass_thermal_time"))
import hardest_baseline as H  # noqa: E402
import score_holdout_v2 as S  # noqa: E402

OUT = HERE / "results"
KEY = 2                      # firmness_below_15N_day
LN2 = math.log(2)


# --------------------------------------------------------------------------------------------- data points
def draws_ratio(arr_c0, arr_c1, temps, T, Tref):
    """Per-draw ratio (both chamber assumptions pooled) with linear interpolation on the temperature axis."""
    out = []
    for D in (arr_c0, arr_c1):
        d = D[:, :, KEY]
        r = S.days_at(d, np.asarray(temps, float), T) / S.days_at(d, np.asarray(temps, float), Tref)
        out.append(r[np.isfinite(r)])
    return np.concatenate(out)


def central(arr, temps, T, Tref):
    c = arr[:, KEY]
    return float(S.days_at(c, np.asarray(temps, float), T) / S.days_at(c, np.asarray(temps, float), Tref))


def collect():
    pts = []
    g1 = np.load(M / "hass_blind_holdout" / "frozen_grid_D1.npz")       # constant temperature, 6-39 C grid
    t1 = g1["temps"]
    # Xavier 2024 (training harvest; constant temperature)
    import run as RT
    df = RT.fruit_table()
    med = {}
    for g in ("T10", "T20", "Tamb"):
        d = df[df.group == g]
        med[g] = RT.km_median(d["T3"].fillna(d.last_t).to_numpy(float), d["T3_censored"].to_numpy(bool))
    for g, T in (("T10", 10.0), ("Tamb", 18.7)):
        pts.append(dict(dataset="Xavier2024", batch="all", T=T, Tref=20.0, hold="none", obs=med[g] / med["T20"],
                        flags="training harvest (FIT-T3 in-sample at 10 C)",
                        factor=central(g1["central_c0.0"], t1, T, 20.0), draws=draws_ratio(g1["draws_c0.0"], g1["draws_c0.1"], t1, T, 20.0)))
    # D1 Erickson & Yamashita 1964 (blind holdout 1, constant temperature)
    ext = json.loads((M / "hass_blind_holdout" / "extracted.json").read_text(encoding="utf-8"))
    d1 = ext["D1"]
    ref = S.obs_days(d1["days_to_ripe"]["21"], "mean")
    for k, e in d1["days_to_ripe"].items():
        T = float(k)
        dd = S.obs_days(e, "mean")
        if T == 21 or dd is None:
            continue
        flag = "abnormal ripening (>=30 C)" if T >= 30 else ("21-27 C sampling artefact" if T in (24.0, 27.0) else "")
        pts.append(dict(dataset="Erickson1964", batch="all", T=T, Tref=21.0, hold="none", obs=dd / ref, flags=flag,
                        factor=central(g1["central_c0.0"], t1, T, 21.0), draws=draws_ratio(g1["draws_c0.0"], g1["draws_c0.1"], t1, T, 21.0)))
    # D2 Hopkirk 1994 (blind holdout 1; 10 d at 6 C first)
    g2 = np.load(M / "hass_blind_holdout" / "frozen_grid_D2.npz")
    t2 = g2["temps"]
    d2 = ext["D2"]
    ref2 = S.obs_days(d2["days_to_ripe"]["20"], "mean")
    for k, e in d2["days_to_ripe"].items():
        T = float(k)
        if T == 20:
            continue
        pts.append(dict(dataset="Hopkirk1994", batch="1991", T=T, Tref=20.0, hold="10 d at 6 C", obs=S.obs_days(e, "mean") / ref2,
                        flags="abnormal ripening (30 C)" if T >= 30 else "",
                        factor=central(g2["central_c0.0"], t2, T, 20.0), draws=draws_ratio(g2["draws_c0.0"], g2["draws_c0.1"], t2, T, 20.0)))
    # Nthai 2017 (blind holdout 2; 28 d at 5.5 C first)
    g3 = np.load(M / "hass_blind_holdout2" / "frozen_holdout2.npz")
    t3 = g3["temps"]
    e3 = json.loads((M / "hass_blind_holdout2" / "extracted2.json").read_text(encoding="utf-8"))
    for b, d in e3["batches"].items():
        r21 = np.mean([d["21"]["A"], d["21"]["B"]])
        for T in (16.0, 25.0):
            v = np.mean([d[f"{T:g}"]["A"], d[f"{T:g}"]["B"]])
            flag = "late batch: duplicated 16 C row, near-censored 21 C ref" if b == "late" else ""
            pts.append(dict(dataset="Nthai2017", batch=b, T=T, Tref=21.0, hold="28 d at 5.5 C", obs=v / r21, flags=flag,
                            factor=central(g3["ORIGINAL_central_c0.0"], t3, T, 21.0),
                            draws=draws_ratio(g3["ORIGINAL_draws_c0.0"], g3["ORIGINAL_draws_c0.1"], t3, T, 21.0)))
    fit = json.loads((M / "hass_blind_holdout" / "results" / "hardest_baseline.json").read_text(encoding="utf-8"))["fitted_Ea_J_mol"]["FIT-T3"]
    for p in pts:
        p["Q10=2"] = math.exp((p["Tref"] - p["T"]) / 10 * LN2)
        p["FIT-T3"] = H.ratio(fit, p["T"], p["Tref"])
        p["BLIND"] = 1.0
    return pts


# --------------------------------------------------------------------------------------------- metrics
def crps_samples(x, y):
    x = np.sort(x)
    n = len(x)
    return float(np.mean(np.abs(x - y)) - np.sum((2 * np.arange(1, n + 1) - n - 1) * x) / n ** 2)


def model_metrics(pts, m):
    lo = np.log([p["obs"] for p in pts])
    lp = np.log([p[m] for p in pts])
    e = lo - lp                                    # signed: positive = model predicts too FAST (too small a ratio)... see note
    ae = np.abs(e)
    out = dict(n=len(pts), MAE=float(ae.mean()), RMSE=float(np.sqrt((e ** 2).mean())), median_AE=float(np.median(ae)),
               max_AE=float(ae.max()), bias_mean_signed=float(e.mean()),
               share_obs_above_pred=float(np.mean(e > 0)),
               within_10pct=float(np.mean(ae < math.log(1.1))), within_25pct=float(np.mean(ae < math.log(1.25))),
               R2_vs_no_temperature_effect=float(1 - np.sum(e ** 2) / np.sum(lo ** 2)))
    if np.std(lp) > 0:
        out["pearson_r"] = float(np.corrcoef(lo, lp)[0, 1])
        out["spearman_rho"] = float(stats.spearmanr(lo, lp).correlation)
        sl = stats.linregress(lp, lo)
        out["calibration_slope"] = float(sl.slope)
        out["calibration_intercept"] = float(sl.intercept)
        out["calibration_slope_se"] = float(sl.stderr)
    return out


def interval_metrics(pts):
    cov, width, iscore, crps, pit = [], [], [], [], []
    for p in pts:
        d = np.log(p["draws"])
        y = math.log(p["obs"])
        lo, hi = np.quantile(d, 0.05), np.quantile(d, 0.95)
        cov.append(lo <= y <= hi)
        width.append(hi - lo)
        iscore.append((hi - lo) + 20 * max(lo - y, 0) + 20 * max(y - hi, 0))
        crps.append(crps_samples(d, y))
        pit.append(float(np.mean(d <= y)))
    return dict(coverage90=float(np.mean(cov)), n=len(pts), mean_width90_log=float(np.mean(width)),
                interval_score90_log=float(np.mean(iscore)), CRPS_log=float(np.mean(crps)),
                PIT=[round(v, 3) for v in pit], PIT_mean=float(np.mean(pit)),
                PIT_share_below_0p05_or_above_0p95=float(np.mean([(v < 0.05) or (v > 0.95) for v in pit])))


def oracle_q10(pts):
    x = np.array([(p["Tref"] - p["T"]) / 10 for p in pts])
    y = np.log([p["obs"] for p in pts])
    b = float(np.sum(x * y) / np.sum(x * x))          # ln Q10 through the origin
    return math.exp(b)


def bootstrap_diff(pts, a, b, n=4000, seed=1):
    rng = np.random.default_rng(seed)
    ea = np.array([abs(math.log(p["obs"] / p[a])) for p in pts])
    eb = np.array([abs(math.log(p["obs"] / p[b])) for p in pts])
    d = ea - eb
    bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(n)]
    return dict(mean_diff=float(d.mean()), ci95=[float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))],
                wins=int((d < 0).sum()), losses=int((d > 0).sum()), n=len(d),
                signtest_p=float(stats.binomtest(int((d < 0).sum()), int((d != 0).sum())).pvalue) if (d != 0).any() else 1.0)


def implied_q10(r, T, Tref):
    return float(r ** (10 / (Tref - T))) if T != Tref else float("nan")


def ethylene_summary():
    s3m = json.loads((M / "hass_direct_ml" / "results_study3m" / "scorecard.json").read_text(encoding="utf-8"))["forecasters"]
    rows = {k: {m: v.get(m) for m in ("interval_score_90", "coverage_90", "interval_score_50", "coverage_50", "crps", "log_predictive_density", "mean_width_90")}
            for k, v in s3m.items()}
    blend = json.loads((M / "hass_direct_ml" / "results_addon_blend" / "results.json").read_text(encoding="utf-8"))
    tost = json.loads((M / "hass_direct_ml" / "results_equivalence" / "tost.json").read_text(encoding="utf-8"))["comparisons"]
    return dict(study3m_forecasters=rows, blend_barrel_mean_is90=blend["barrel_mean_is90"], blend_wis=blend["barrel_mean_wis"],
                equivalence_margins={k: dict(margin_share=v["margin_as_fraction_of_comparator"], MDE=v["mde_80pct_power"], label=v["label"])
                                     for k, v in tost.items()})


def main():
    OUT.mkdir(exist_ok=True)
    pts = collect()
    oq = oracle_q10(pts)
    per_set = {}
    for ds in sorted({p["dataset"] for p in pts}):
        per_set[ds] = oracle_q10([p for p in pts if p["dataset"] == ds])
    for p in pts:
        p["ORACLE-Q10"] = oq ** ((p["Tref"] - p["T"]) / 10)
        p["ORACLE-Q10-per-set"] = per_set[p["dataset"]] ** ((p["Tref"] - p["T"]) / 10)
        p["Q10_implied_obs"] = implied_q10(p["obs"], p["T"], p["Tref"])
        p["Q10_implied_factor"] = implied_q10(p["factor"], p["T"], p["Tref"])
    models = ["factor", "Q10=2", "FIT-T3", "BLIND", "ORACLE-Q10", "ORACLE-Q10-per-set"]
    clean = [p for p in pts if not p["flags"]]
    subsets = {
        "all": pts,
        "clean (no flagged points)": clean,
        "cold side (T < Tref), clean": [p for p in clean if p["T"] < p["Tref"]],
        "warm side (T > Tref), clean": [p for p in clean if p["T"] > p["Tref"]],
        "no cold storage, clean": [p for p in clean if p["hold"] == "none"],
        "after cold storage, clean": [p for p in clean if p["hold"] != "none"],
        "blind holdouts only, clean": [p for p in clean if p["dataset"] != "Xavier2024"],
    }
    for ds in sorted({p["dataset"] for p in pts}):
        subsets[f"dataset {ds} (all its points)"] = [p for p in pts if p["dataset"] == ds]
    res = dict(note=("Descriptive, post hoc: all data seen. Errors on ln(ratio); signed error = ln(obs) - ln(pred): "
                     "POSITIVE = observed ratio larger than predicted (model predicts too little slowdown when cold / "
                     "too much speed-up when warm, i.e. the model is too FAST relative to the reference)."),
               oracle_q10_all=oq, oracle_q10_per_set=per_set, subsets={})
    for name, sub in subsets.items():
        if not sub:
            continue
        res["subsets"][name] = dict(points=len(sub), models={m: model_metrics(sub, m) for m in models},
                                    factor_intervals=interval_metrics(sub),
                                    factor_vs={b: bootstrap_diff(sub, "factor", b) for b in ("Q10=2", "FIT-T3", "BLIND", "ORACLE-Q10")},
                                    implied_Q10_obs_median=float(np.nanmedian([p["Q10_implied_obs"] for p in sub])),
                                    implied_Q10_factor_median=float(np.nanmedian([p["Q10_implied_factor"] for p in sub])))
    res["ethylene_forecasts"] = ethylene_summary()
    (OUT / "metrics.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    with open(OUT / "points.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "batch", "T", "Tref", "hold", "obs_ratio", "factor", "Q10=2", "FIT-T3", "ORACLE-Q10",
                    "Q10_implied_obs", "Q10_implied_factor", "factor_q05", "factor_q95", "flags"])
        for p in pts:
            d = p["draws"]
            w.writerow([p["dataset"], p["batch"], p["T"], p["Tref"], p["hold"], round(p["obs"], 4), round(p["factor"], 4),
                        round(p["Q10=2"], 4), round(p["FIT-T3"], 4), round(p["ORACLE-Q10"], 4), round(p["Q10_implied_obs"], 3),
                        round(p["Q10_implied_factor"], 3), round(float(np.quantile(d, 0.05)), 4), round(float(np.quantile(d, 0.95)), 4), p["flags"]])
    lines = [f"oracle Q10 (all points) = {oq:.3f}; per data set = " + ", ".join(f"{k} {v:.2f}" for k, v in per_set.items())]
    for name, r in res["subsets"].items():
        mm = r["models"]
        lines.append(f"\n== {name} (n={r['points']}) | implied Q10 obs {r['implied_Q10_obs_median']:.2f} vs factor {r['implied_Q10_factor_median']:.2f}")
        for m in models:
            x = mm[m]
            lines.append(f"  {m:20s} MAE {x['MAE']:.3f} RMSE {x['RMSE']:.3f} bias {x['bias_mean_signed']:+.3f} "
                         f"in10% {x['within_10pct']:.2f} in25% {x['within_25pct']:.2f} R2 {x['R2_vs_no_temperature_effect']:+.2f}"
                         + (f" slope {x['calibration_slope']:.2f}+-{x['calibration_slope_se']:.2f} rho {x['spearman_rho']:.2f}" if 'calibration_slope' in x else ""))
        fi = r["factor_intervals"]
        lines.append(f"  factor intervals: cov90 {fi['coverage90']:.2f} width {fi['mean_width90_log']:.2f} IS90 {fi['interval_score90_log']:.2f} "
                     f"CRPS {fi['CRPS_log']:.3f} PIT mean {fi['PIT_mean']:.2f} extreme-PIT share {fi['PIT_share_below_0p05_or_above_0p95']:.2f}")
        for b, v in r["factor_vs"].items():
            lines.append(f"  factor - {b:10s}: {v['mean_diff']:+.3f} [{v['ci95'][0]:+.3f}, {v['ci95'][1]:+.3f}] wins {v['wins']}/{v['n']} sign p {v['signtest_p']:.2f}")
    (OUT / "summary.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
