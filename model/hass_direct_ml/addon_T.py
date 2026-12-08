"""Add-on T (protocol_addon_T.json, hashed in ddbd4db before any fit): a small correction to ONE part of the Gwanpua
model -- the temperature response of V_max (ethylene production) -- tested leave-one-temperature-out on Eaks 1978.
  M0  Arrhenius only (published structure)                 M2  + 2-parameter inactivation-equilibrium active fraction
  M3  + GP-learned log-multiplier over temperature (ML)     B1-B3  no-mechanism baselines (nearest T, T-interpolation, GP)
POST HOC with respect to the data (Eaks 1978 used in P1/P1b). AI-written (Claude).
  python addon_T.py -> results_addon_T/results.json
Workers import only barrels/design_sim/numpy/scipy (no torch) to save memory; the residual is p1b_shared.resid's code.
"""
from __future__ import annotations

import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.optimize import least_squares, minimize

import barrels as B
import design_sim as DS

OUT = B.HERE / "results_addon_T"
SEED = 20261210                      # as p1b_shared.fit
TEMPS = [20, 25, 30, 35, 40]
PUB = np.asarray(B.PUBLISHED_THETA, float)
R_KJ = 8.314462618e-3
TD_STARTS = [(300.0, 200.0), (305.0, 500.0), (310.0, 1000.0)]
GP_AMP, GP_LEN, SIG_PEN = 2.0, 7.0, 0.3


# --------------------------------------------------------------------------------------------- model pieces
def sim_log(th, it):
    try:
        p = np.log(DS.simulate_design(th, it["design"]) + B.OFFSET)
        return p if np.all(np.isfinite(p)) else None
    except Exception:
        return None


def resid_one(th, it):
    p = sim_log(th, it)
    return p - np.log(it["efflux"] + B.OFFSET) if p is not None else np.full(len(it["efflux"]), 10.0)


def logm_iem(TC, Teq, log_dH):
    """log active fraction, Daniel-Danson inactivation equilibrium: -log(1 + exp(dH/R (1/Teq - 1/T)))."""
    T = TC + 273.15
    return -np.logaddexp(0.0, np.exp(log_dH) / R_KJ * (1.0 / Teq - 1.0 / T))


def gp_K(a, b):
    a, b = np.asarray(a, float)[:, None], np.asarray(b, float)[None, :]
    return GP_AMP ** 2 * np.exp(-0.5 * ((a - b) / GP_LEN) ** 2)


def shifted(th, dlog):
    t = np.array(th, float)
    t[0] += dlog
    return t


def make_resid(arm, items, temps):
    if arm == "M0":
        return lambda x: np.concatenate([resid_one(x, it) for it in items])
    if arm == "M2":
        return lambda x: np.concatenate([resid_one(shifted(x[:4], logm_iem(T, x[4], x[5])), it) for it, T in zip(items, temps)])
    L = np.linalg.cholesky(gp_K(temps, temps) + 1e-8 * np.eye(len(temps)))

    def r(x):
        g = x[4:]
        res = np.concatenate([resid_one(shifted(x[:4], g[i]), it) for i, it in enumerate(items)]) / SIG_PEN
        return np.r_[res, np.linalg.solve(L, g)]
    return r


def bounds(arm):
    lo, hi = list(PUB - 3), list(PUB + 3)
    if arm == "M2":
        lo += [293.15, np.log(20.0)]
        hi += [318.15, np.log(2000.0)]
    if arm == "M3":
        lo += [-10.0] * 4
        hi += [10.0] * 4
    return np.array(lo), np.array(hi)


def starts(arm, fold_T):
    rng = np.random.default_rng(SEED)
    th = []
    for k in range(8):
        x0 = PUB + (rng.normal(0, 0.7, 4) if k else 0)
        th.append(np.clip(x0, PUB - 2.9, PUB + 2.9))
    if arm == "M0":
        return th
    if arm == "M2":
        return [np.r_[t, Teq, np.log(dH)] for t in th for Teq, dH in TD_STARTS]
    return [np.r_[t, np.zeros(4)] for t in th]


def fit_job(job):
    """job = (analysis, fold_T, arm, start_index, items, temps) -> (key, cost, x)."""
    analysis, fold_T, arm, si, items, temps = job
    x0 = starts(arm, fold_T)[si]
    lo, hi = bounds(arm)
    try:
        r = least_squares(make_resid(arm, items, temps), np.clip(x0, lo + 1e-9, hi - 1e-9), bounds=(lo, hi), max_nfev=300)
        return (analysis, fold_T, arm), float(r.cost), r.x.tolist()
    except Exception as e:
        return (analysis, fold_T, arm), float("inf"), None


def predict(arm, x, train_T, T, it):
    x = np.asarray(x, float)
    if arm == "M0":
        return sim_log(x, it), 0.0
    if arm == "M2":
        lm = float(logm_iem(T, x[4], x[5]))
        return sim_log(shifted(x[:4], lm), it), lm
    K = gp_K(train_T, train_T) + 1e-8 * np.eye(len(train_T))
    lm = float(gp_K([T], train_T) @ np.linalg.solve(K, x[4:]))
    return sim_log(shifted(x[:4], lm), it), lm


# --------------------------------------------------------------------------------------------- baselines
def obs_log(it):
    return np.log(it["efflux"] + B.OFFSET)


def b1(S, train_T, T):
    near = sorted(train_T, key=lambda t: (abs(t - T), t))[0]
    return np.interp(S[T]["design"]["days"], S[near]["design"]["days"], obs_log(S[near]))


def b2(S, train_T, T):
    t1, t2 = sorted(sorted(train_T, key=lambda t: (abs(t - T), t))[:2])
    d = S[T]["design"]["days"]
    y1 = np.interp(d, S[t1]["design"]["days"], obs_log(S[t1]))
    y2 = np.interp(d, S[t2]["design"]["days"], obs_log(S[t2]))
    return y1 + (y2 - y1) * (T - t1) / (t2 - t1)


def b3(S, train_T, T):
    X = np.array([[t, d] for t in train_T for d in S[t]["design"]["days"]], float)
    y = np.concatenate([obs_log(S[t]) for t in train_T])
    mx, sx, my, sy = X.mean(0), X.std(0), y.mean(), y.std()
    Xs, ys = (X - mx) / sx, (y - my) / sy

    def kern(A, Bm, p):
        ls = np.exp(p[:2])
        D = ((A[:, None, :] - Bm[None, :, :]) / ls) ** 2
        return np.exp(2 * p[2]) * np.exp(-0.5 * D.sum(-1))

    def nll(p):
        K = kern(Xs, Xs, p) + (np.exp(2 * p[3]) + 1e-8) * np.eye(len(ys))
        try:
            L = np.linalg.cholesky(K)
        except np.linalg.LinAlgError:
            return 1e10
        a = np.linalg.solve(L.T, np.linalg.solve(L, ys))
        return 0.5 * ys @ a + np.log(np.diag(L)).sum()
    rng = np.random.default_rng(SEED + T)
    best = None
    for k in range(5):
        p0 = np.r_[np.log([0.7, 0.7]) + (rng.normal(0, 0.5, 2) if k else 0), 0.0, np.log(0.1)]
        r = minimize(nll, p0, method="L-BFGS-B", bounds=[(-4, 3), (-4, 3), (-3, 3), (-6, 1)])
        if best is None or r.fun < best.fun:
            best = r
    p = best.x
    Xt = (np.array([[T, d] for d in S[T]["design"]["days"]], float) - mx) / sx
    K = kern(Xs, Xs, p) + (np.exp(2 * p[3]) + 1e-8) * np.eye(len(ys))
    return my + sy * (kern(Xt, Xs, p) @ np.linalg.solve(K, ys))


# --------------------------------------------------------------------------------------------- main
def load_analyses():
    import p1b_shared as P1B                                  # main process only (imports torch)
    return {"primary": P1B.series(), "sens_digitisation_A": P1B.series("A"), "sens_digitisation_B": P1B.series("B"),
            "sens_40C_text_bound": P1B.series(text40=True), "sens_day0_kept": P1B.series(drop_day0=False)}


def rms(pred, it):
    return float(np.sqrt(np.mean((pred - obs_log(it)) ** 2))) if pred is not None else float("inf")


def main():
    OUT.mkdir(exist_ok=True)
    A = load_analyses()
    jobs = []
    for an, S in A.items():
        for T in TEMPS:
            train_T = [t for t in TEMPS if t != T]
            items = [S[t] for t in train_T]
            for arm in ("M0", "M2", "M3"):
                for si in range(len(starts(arm, T))):
                    jobs.append((an, T, arm, si, items, train_T))
    best = {}
    with ProcessPoolExecutor(max_workers=int(os.environ.get("ADDON_WORKERS", "6"))) as ex:
        for key, cost, x in ex.map(fit_job, jobs, chunksize=2):
            if x is not None and (key not in best or cost < best[key][0]):
                best[key] = (cost, x)
    res = dict(protocol="protocol_addon_T.json", note="POST HOC with respect to the data; rules fixed in the protocol.",
               analyses={})
    for an, S in A.items():
        folds = {}
        for T in TEMPS:
            train_T = [t for t in TEMPS if t != T]
            it = S[T]
            row = {}
            for arm in ("M0", "M2", "M3"):
                if (an, T, arm) not in best:
                    row[arm] = dict(rms=float("inf"), failed=True)
                    continue
                cost, x = best[(an, T, arm)]
                p, lm = predict(arm, x, train_T, T, it)
                row[arm] = dict(rms=rms(p, it), log_m_heldout=lm, x=x, train_cost=cost,
                                pred_peak_over_obs_peak=(float(np.max(np.exp(p) - B.OFFSET) / max(np.max(it["efflux"]), 1e-12))
                                                         if p is not None else None))
                if arm == "M2":
                    row[arm]["Teq_C"] = x[4] - 273.15
                    row[arm]["dH_kJ"] = float(np.exp(x[5]))
                    row[arm]["m_at_20C"] = float(np.exp(logm_iem(20.0, x[4], x[5])))
            for name, fn in (("B1", b1), ("B2", b2), ("B3", b3)):
                row[name] = dict(rms=rms(fn(S, train_T, T), it))
            folds[T] = row
        arms = ["M0", "M2", "M3", "B1", "B2", "B3"]
        mean = {a: float(np.mean([folds[T][a]["rms"] for T in TEMPS])) for a in arms}
        interp = {a: float(np.mean([folds[T][a]["rms"] for T in (25, 30, 35)])) for a in arms}
        extrap = {a: float(np.mean([folds[T][a]["rms"] for T in (20, 40)])) for a in arms}

        def rule(arm):
            wins = sum(folds[T][arm]["rms"] < folds[T]["M0"]["rms"] for T in TEMPS)
            failed = sum(not np.isfinite(folds[T][arm]["rms"]) for T in TEMPS) >= 2
            return dict(mean_ratio_to_M0=mean[arm] / mean["M0"], folds_better_than_M0=int(wins), failed=bool(failed),
                        met=bool(not failed and mean[arm] <= 0.8 * mean["M0"] and wins >= 4))
        better_addon = min(("M2", "M3"), key=lambda a: mean[a])
        best_base = min(("B1", "B2", "B3"), key=lambda a: mean[a])
        res["analyses"][an] = dict(
            folds=folds, mean_rms=mean, interpolation_mean_rms=interp, extrapolation_mean_rms=extrap,
            primary_A_M2=rule("M2"), primary_B_M3=rule("M3"),
            primary_C=dict(better_addon=better_addon, best_baseline=best_base, addon_mean=mean[better_addon],
                           baseline_mean=mean[best_base],
                           folds_addon_beats_best_baseline=int(sum(folds[T][better_addon]["rms"] < folds[T][best_base]["rms"]
                                                                   for T in TEMPS))))
        (OUT / "results.json").write_text(json.dumps(res, indent=2, default=float), encoding="utf-8")
        r = res["analyses"][an]
        print(an, {a: round(v, 3) for a, v in mean.items()}, "A:", r["primary_A_M2"]["met"], "B:", r["primary_B_M3"]["met"],
              flush=True)


if __name__ == "__main__":
    main()
