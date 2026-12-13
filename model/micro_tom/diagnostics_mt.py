"""Micro-Tom Phase 7 diagnostics on development data only (protocol v1.0 section 13).

AI-written (Claude), 2026-12-13. New file. Reads the leave-one-lab-out fold files written by evaluate_mt.py
(results/micro_tom_fit/lolo_<tag>_<fold>.json) and computes, for the mechanistic cold and warm forecasts and for each
baseline (SITAR cold/warm, naive):
  - shape score and absolute log-RMSE, by series, lab, start stage and temperature (grid T for unstated series);
  - signed peak-day error (25 C-equivalent days via the borrowed Arrhenius term) and log peak-height ratio;
  - rise-slope and post-peak-slope errors (least-squares slope of z before/after the observed peak);
  - lag-1 autocorrelation of the cold residuals;
  - residual tables against time, time from the observed peak, temperature, stage and lab (CSV);
  - 50 % and 90 % interval coverage and PIT values from a Laplace-approximate parameter bootstrap
    (draws from N(x_hat, (J'J)^-1) of the fold fit, 200 draws, seed 20261211) plus residual noise
    sqrt(sigma^2 + sd_dig^2);
  - shape-score decomposition into timing (best score over time shifts in [-6, 6] d, step 0.1) and form (the rest);
  - f0 gaps by stage (training gaps of every fold), take-off failures (series whose forecast never rises above
    1.5 x its day-0 value), and the V3 trigger (post-peak residual sign in every fold, pooled mean > 2 SE).
Profile likelihoods, parameter correlations, synthetic recovery and the scale-symmetry check come from identify_mt.py;
this script copies their summaries into the report when present.

Outputs: results/micro_tom_fit/diagnostics_<tag>.json, diagnostics_<tag>_series.csv, diagnostics_<tag>_residuals.csv.
Run: python -I model/micro_tom/diagnostics_mt.py --tag lolo_primary_mt [--full dev_full_mt] [--no-coverage]
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import argparse
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.micro_tom import fit_mt as F  # noqa: E402
from model.micro_tom import evaluate_mt as E  # noqa: E402
from model.micro_tom import baseline_sitar_mt as BS  # noqa: E402

OUT = F.OUT
SEED = 20261211


def z(y, c):
    return np.log(np.clip(np.asarray(y, float), 0, None) + c)


def slope(t, v):
    if len(t) < 2:
        return np.nan
    A = np.c_[t, np.ones(len(t))]
    return float(np.linalg.lstsq(A, v, rcond=None)[0][0])


def acf1(r):
    r = np.asarray(r, float) - np.mean(r)
    if len(r) < 3 or np.allclose(r, 0):
        return np.nan
    return float(np.sum(r[1:] * r[:-1]) / np.sum(r * r))


def timing_form(t, y, pred_fun, c, max_shift=6.0):
    """Best shape score over shifts of the forecast in time (timing removed) -> form part; timing = total - form.
    Also returns the best shift and the forecast at it (for time-aligned residuals)."""
    best, best_sh, best_p = np.inf, 0.0, None
    for sh in np.arange(-max_shift, max_shift + 1e-4, 0.1):
        p = pred_fun(t - sh)
        if np.all(np.isfinite(p)):
            sc = E.shape(y, p, c)
            if sc < best:
                best, best_sh, best_p = sc, float(sh), p
    return best, best_sh, best_p


def series_metrics(t, y, c, temp, pred):
    zo, zp = z(y, c), z(pred, c)
    j = int(np.argmax(y))
    jp = int(np.argmax(pred))
    q = float(BS.t25_arrhenius(1.0, temp))
    r = zo - zp
    return {"shape": E.shape(y, pred, c), "abs_rmse": E.abs_rmse(y, pred, c),
            "peak_day_err_t25": (float(t[jp]) - float(t[j])) * q, "log_peak_ratio": float(np.max(zp) - np.max(zo)),
            "obs_peak_interior": bool(0 < j < len(y) - 1),
            "rise_slope_err": slope(t[:j + 1], zp[:j + 1]) - slope(t[:j + 1], zo[:j + 1]) if j >= 1 else np.nan,
            "post_slope_err": slope(t[j:], zp[j:]) - slope(t[j:], zo[j:]) if len(y) - j >= 2 else np.nan,
            "acf1": acf1(r), "mean_resid": float(np.mean(r)),
            "post_peak_mean_resid": float(np.mean(r[j + 1:])) if j + 1 < len(y) else np.nan,
            "takeoff_fail": bool(np.max(pred) < 1.5 * max(pred[0], 1e-12))}


def rebuild(fold, series_all):
    """Problem and best x of a fold fit (for the dense forecasts and the Laplace bootstrap)."""
    o = fold["fit"]["options"]
    train = [s for s in series_all if s["id"] in fold["train"]]
    if fold.get("options", {}).get("e3_series_scale"):
        train = E.series_scaled(train)
    cls = E.CAP.ProblemCap if o.get("exploratory", "").startswith("E1") else F.Problem
    prob = cls(train, sigma=fold["sigma"], fixed=o["fixed"], c0_mode=o["c0_mode"], weighting=o["weighting"],
                     parent=o.get("parent"), prior_sd=o.get("prior_sd", F.PRIOR_SD_SHARED), lab_sd=o.get("lab_sd"),
                     likelihood=o.get("likelihood", "gauss"), free_kdiff=o.get("free_kdiff", False))
    return prob, np.asarray(fold["fit"]["x"], float)


def laplace_draws(prob, x, n, rng):
    from scipy.optimize._numdiff import approx_derivative
    k = len(prob.free_shared)
    J = approx_derivative(prob.residuals, x, method="2-point", bounds=prob.bounds())
    H = J.T @ J
    try:
        cov = np.linalg.pinv(H)
    except np.linalg.LinAlgError:
        return None
    cs = cov[:k, :k]
    cs = 0.5 * (cs + cs.T)
    w, V = np.linalg.eigh(cs)
    w = np.clip(w, 0, None)
    draws = x[:k] + (rng.standard_normal((n, k)) * np.sqrt(w)) @ V.T
    return draws


def coverage_for_fold(fold, series_all, n_draws=200):
    prob, x = rebuild(fold, series_all)
    rng = np.random.default_rng(SEED + sum(map(ord, fold["held"])))
    draws = laplace_draws(prob, x, n_draws, rng)
    if draws is None:
        return []
    k = len(prob.free_shared)
    out = []
    for sid in fold["test"]:
        ser = next(s for s in series_all if s["id"] == sid)
        rows = [r for r in fold["rows"] if r["series"] == sid]
        T = rows[len(rows) // 2]["T"]     # middle grid temperature (22 C for unstated series)
        gap = rows[len(rows) // 2]["pooled_gap"]
        sims = []
        for d in draws:
            xx = x.copy()
            xx[:k] = d
            sh, _, _ = prob.unpack(xx)
            try:
                p = E.mech_cold(prob, sh, gap, ser, T)
                if np.all(np.isfinite(p)):
                    sims.append(z(p, ser["c"]))
            except Exception:
                continue
        if len(sims) < 20:
            continue
        sims = np.array(sims)
        sd = np.sqrt(prob.sigma ** 2 + ser["sd_dig"] ** 2)
        noisy = sims + rng.standard_normal(sims.shape) * sd
        zo = z(ser["y"], ser["c"])
        pit = (noisy < zo).mean(0)
        for j in range(len(zo)):
            out.append({"held": fold["held"], "series": sid, "j": j, "pit": float(pit[j]),
                        "in50": bool(0.25 <= pit[j] <= 0.75), "in90": bool(0.05 <= pit[j] <= 0.95)})
    return out


def run(tag, full_tag=None, coverage=True):
    files = sorted(glob.glob(str(OUT / f"lolo_{tag}_*.json")))
    folds = [json.loads(Path(f).read_text()) for f in files]
    if not folds:
        raise SystemExit(f"no fold files for {tag}")
    opts = folds[0]["options"]
    series_all = F.load_series(sorted({i for f in folds for i in f["train"] + f["test"]}),
                               sd_dig_mult=opts.get("sd_mult", 1.0), offset_rule=opts.get("offset_rule", "primary"))
    by_id = {s["id"]: s for s in series_all}
    srows, rrows, gaps_rows = [], [], []
    for fold in folds:
        for sid, g in fold["gaps"].items():
            gaps_rows.append({"held": fold["held"], "series": sid, "stage": by_id[sid]["stage"], "gap": g})
        for r in fold["rows"]:
            ser = by_id[r["series"]]
            t, y, c = ser["t"], ser["y"], ser["c"]
            for model, key in [("mech_cold", "mech_cold_pred"), ("sitar_cold", "sitar_cold_pred")]:
                pred = np.asarray(r.get(key, []), float)
                if len(pred) != len(t) or not np.all(np.isfinite(pred)):
                    continue
                m = series_metrics(t, y, c, r["T"], pred)
                m.update({"held": fold["held"], "series": r["series"], "T": r["T"], "model": model,
                          "stage": ser["stage"], "temp_stated": ser["temp_stated"], "weight": ser["weight"],
                          "labels": ser["labels"]})
                srows.append(m)
                j = int(np.argmax(y))
                for i in range(len(t)):
                    rrows.append({"held": fold["held"], "series": r["series"], "model": model, "T": r["T"],
                                  "t": float(t[i]), "t_from_peak": float(t[i] - t[j]), "stage": ser["stage"],
                                  "resid": float(z(y[i:i + 1], c)[0] - z(pred[i:i + 1], c)[0])})
            for model, key in [("mech_warm", "mech_warm_pred"), ("sitar_warm", "sitar_warm_pred")]:
                pred = np.asarray(r.get(key, []), float)
                if len(pred) == len(t) and np.all(np.isfinite(pred)):
                    srows.append({"held": fold["held"], "series": r["series"], "T": r["T"], "model": model,
                                  "shape": E.shape(y[2:], pred[2:], c), "abs_rmse": E.abs_rmse(y[2:], pred[2:], c),
                                  "stage": ser["stage"]})
            srows.append({"held": fold["held"], "series": r["series"], "T": r["T"], "model": "naive",
                          "shape": E.naive_shape(y, c), "stage": ser["stage"]})
    S = pd.DataFrame(srows)
    R = pd.DataFrame(rrows)
    G = pd.DataFrame(gaps_rows)
    # timing / form decomposition at the middle grid temperature (mechanistic cold and SITAR cold)
    tf, aligned = [], []
    for fold in folds:
        prob, x = rebuild(fold, series_all)
        shared, _, _ = prob.unpack(x)
        train = [s for s in series_all if s["id"] in fold["train"]]
        for sid in fold["test"]:
            ser = by_id[sid]
            rows = [r for r in fold["rows"] if r["series"] == sid]
            r = rows[len(rows) // 2]
            T = r["T"]
            gap = r["pooled_gap"]

            def mech_fun(tt, ser=ser, T=T, gap=gap, prob=prob, shared=shared):
                tt = np.asarray(tt, float)
                ok = tt >= 0
                out = np.full(len(tt), np.nan)
                if ok.any():
                    s2 = dict(ser)
                    s2["t"] = tt[ok]
                    out[ok] = E.mech_cold(prob, shared, gap, s2, T)
                    out[~ok] = out[ok][0]
                return out
            total = E.shape(ser["y"], np.asarray(r["mech_cold_pred"]), ser["c"])
            form, best_sh, best_p = timing_form(ser["t"], ser["y"], mech_fun, ser["c"])
            tf.append({"held": fold["held"], "series": sid, "model": "mech_cold", "total": total, "form": form,
                       "timing": total - form, "best_shift_d": best_sh})
            if best_p is not None:
                j = int(np.argmax(ser["y"]))
                ra = z(ser["y"], ser["c"]) - z(best_p, ser["c"])
                ra = ra - ra.mean()     # centred per series, as the shape score is
                for ti, rv in zip(ser["t"], ra):
                    aligned.append({"held": fold["held"], "series": sid, "t": float(ti),
                                    "t_from_obs_peak": float(ti - ser["t"][j]), "resid_aligned": float(rv)})
    TF = pd.DataFrame(tf)
    AL = pd.DataFrame(aligned)
    cov = []
    if coverage:
        for fold in folds:
            cov += coverage_for_fold(fold, series_all)
    C = pd.DataFrame(cov)
    # V3 trigger: post-peak residual sign per fold and pooled mean > 2 SE (mechanistic cold)
    mc = S[S["model"] == "mech_cold"].copy()
    fold_sign = mc.groupby("held")["post_peak_mean_resid"].mean()
    pp = mc.groupby("series")["post_peak_mean_resid"].mean().dropna()
    v3 = {"fold_means": fold_sign.to_dict(),
          "same_sign_all_folds": bool(len(fold_sign.dropna()) > 0 and
                                      (np.all(fold_sign.dropna() > 0) or np.all(fold_sign.dropna() < 0))),
          "pooled_mean": float(pp.mean()) if len(pp) else None,
          "pooled_se": float(pp.std(ddof=1) / np.sqrt(len(pp))) if len(pp) > 1 else None}
    v3["triggered"] = bool(v3["same_sign_all_folds"] and v3["pooled_se"] and
                           abs(v3["pooled_mean"]) > 2 * v3["pooled_se"])
    summ = {"tag": tag, "folds": [f["held"] for f in folds],
            "by_model": S.groupby("model")[[c for c in ["shape", "abs_rmse", "peak_day_err_t25", "log_peak_ratio",
                                                       "rise_slope_err", "post_slope_err", "acf1"] if c in S]]
            .mean(numeric_only=True).round(4).to_dict(orient="index"),
            "by_model_lab": S.groupby(["model", "held"])["shape"].mean().round(4).unstack().to_dict(orient="index"),
            "by_model_stage": S.groupby(["model", "stage"])["shape"].mean().round(4).unstack().to_dict(orient="index"),
            "by_model_temp_stated": S.groupby(["model", "temp_stated"])["shape"].mean().round(4).unstack()
            .to_dict(orient="index") if "temp_stated" in S else None,
            "takeoff_failures": S[(S["model"] == "mech_cold") & (S.get("takeoff_fail") == True)]["series"]  # noqa: E712
            .unique().tolist() if "takeoff_fail" in S else [],
            "timing_form": TF.groupby("model")[["total", "timing", "form"]].mean().round(4).to_dict(orient="index")
            if len(TF) else None,
            "gaps_by_stage": G.groupby("stage")["gap"].describe().round(3).to_dict(orient="index") if len(G) else None,
            "coverage": {"n": int(len(C)), "cov50": float(C["in50"].mean()) if len(C) else None,
                         "cov90": float(C["in90"].mean()) if len(C) else None,
                         "pit_hist": np.histogram(C["pit"], bins=10, range=(0, 1))[0].tolist() if len(C) else None},
            "resid_vs_t_from_peak": R[R["model"] == "mech_cold"].assign(
                bin=lambda d: pd.cut(d["t_from_peak"], [-99, -6, -3, -1, 1, 3, 6, 99]))
            .groupby("bin", observed=True)["resid"].agg(["mean", "count"]).round(3).astype(object)
            .to_dict(orient="index") if len(R) else None,
            "resid_aligned_vs_t_from_peak": AL.assign(
                bin=lambda d: pd.cut(d["t_from_obs_peak"], [-99, -6, -3, -1, 1, 3, 6, 99]))
            .groupby("bin", observed=True)["resid_aligned"].agg(["mean", "count"]).round(3).astype(object)
            .rename(index=str).to_dict(orient="index") if len(AL) else None,
            "v3_trigger": v3,
            "fold_fits": {f["held"]: {k: f["fit"].get(k) for k in ["convergence_pass", "bounds_pass", "threshold_pass",
                                                                   "random_starts_within_0p1_nll", "theta25",
                                                                   "kclim25", "sigma"]} for f in folds},
            "sitar_folds": {f["held"]: {k: f["sitar"].get(k) for k in ["starts_agree", "rerun_12", "converged",
                                                                        "s", "s_a", "s_b"]} for f in folds}}
    summ["resid_vs_t_from_peak"] = {str(k): v for k, v in (summ["resid_vs_t_from_peak"] or {}).items()}
    if full_tag:
        for kind in ["profile", "recovery", "symmetry"]:
            p = OUT / f"{kind}_{full_tag}.json"
            if p.exists():
                d = json.loads(p.read_text())
                summ[kind] = d.get("summary", d.get("rows"))
    S.to_csv(OUT / f"diagnostics_{tag}_series.csv", index=False)
    R.to_csv(OUT / f"diagnostics_{tag}_residuals.csv", index=False)
    AL.to_csv(OUT / f"diagnostics_{tag}_aligned.csv", index=False)
    TF.to_csv(OUT / f"diagnostics_{tag}_timing.csv", index=False)
    if len(C):
        C.to_csv(OUT / f"diagnostics_{tag}_pit.csv", index=False)
    (OUT / f"diagnostics_{tag}.json").write_text(json.dumps(summ, indent=1, default=str))
    print(json.dumps({k: summ[k] for k in ["by_model", "by_model_lab", "timing_form", "coverage", "v3_trigger",
                                           "takeoff_failures"]}, indent=1, default=str))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--full", default=None)
    ap.add_argument("--no-coverage", action="store_true")
    a = ap.parse_args()
    run(a.tag, a.full, not a.no_coverage)


if __name__ == "__main__":
    main()
