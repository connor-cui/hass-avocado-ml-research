"""Micro-Tom Phase 5 identifiability: profile intervals, synthetic recovery, scale-symmetry check (protocol v1.0 s. 8).

AI-written (Claude), 2026-12-13. New file; the profile continuation follows model/ailsa_craig/evaluate_ac.py
(_profile_side, _crossing: warm-started steps outward, retry with multistart on a non-monotone step, stop once
Delta cost > 4) but profiles the identifiable combinations directly, by a stiff quadratic constraint:
  - log theta25 = log(kdiff(25 C) Km_clim / Vmax);
  - log kclim25;
  - logit f*(22 C) (22 C = the protocol's default temperature for unstated series), also f* at 20 and 25 C reported.
95 % interval: Delta cost (= Delta negative log-likelihood at fixed sigma) crosses 1.92.
Pass rule (section 8): theta and kclim intervals close inside the ranges the parameter bounds imply; f* closes in (0, 1).

Synthetic recovery (reported only, never pass/fail): data generated from the full-development best fit at the real
design (times, temperatures, lab scales), Gaussian noise on log(y + c) with the fitted sigma plus sd_dig, refitted
from 20 random starts each; bias and RMSE of log theta25, log kclim25 and logit f*(22 C). Generated data are never
used as measurements.

Scale symmetry (reported only): (Vmax, Km_clim) x lambda with lab scales / lambda leaves the data residuals
unchanged (the Ailsa Craig 12-08 critique); the check prints the data SSR and the penalty for lambda in {0.5, 2}.

Run: python -I model/micro_tom/identify_mt.py {profile,recovery,symmetry} --tag dev_full_mt [--workers 2]
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.special import expit, logit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.micro_tom import fit_mt as F  # noqa: E402
from model.micro_tom import sets_mt  # noqa: E402
from model.ailsa_craig.simulate_ac import arrhenius, EA_DIFF, take_off_threshold  # noqa: E402

OUT = F.OUT
STIFF = 1e-3


def combos(shared):
    lt, lk = F.log_theta25_kclim25(shared)
    out = {"log_theta25": lt, "log_kclim25": lk}
    for T in (20.0, 22.0, 25.0):
        tk = T + 273.15
        fs = take_off_threshold(shared["Vmax"], arrhenius(shared["kdiff_ref"], EA_DIFF, tk),
                                arrhenius(shared["kclim_ref"], shared.get("Ea_clim", F.EA_CLIM_DEFAULT), tk),
                                shared["Km_clim"])
        out[f"logit_fstar{int(T)}"] = float(logit(fs)) if np.isfinite(fs) and 0 < fs < 1 else float("nan")
    return out


class Constrained(F.Problem):
    """Problem with one extra stiff residual (combo(x) - value) / STIFF."""

    def set_constraint(self, name, value):
        self.c_name, self.c_value = name, value
        return self

    def residuals(self, x):
        r = super().residuals(x)
        shared, _, _ = self.unpack(x)
        v = combos(shared)[self.c_name]
        extra = (v - self.c_value) / STIFF if np.isfinite(v) else 1e4
        return np.r_[r, extra]

    def jac_sparsity(self):
        A = super().jac_sparsity()
        row = np.zeros((1, A.shape[1]), dtype=int)
        row[0, :len(self.free_shared)] = 1
        return np.r_[A, row]


def load_fit(tag):
    meta = json.loads((OUT / f"fit_{tag}.json").read_text())
    x = np.array(json.loads((OUT / f"fit_{tag}_best_x.json").read_text()))
    o = meta["options"]
    series = F.load_series(meta["series"])
    return meta, x, series, o


def make_problem(cls, series, meta, o):
    p = cls(series, sigma=meta["sigma"], fixed=o["fixed"], c0_mode=o["c0_mode"], weighting=o["weighting"],
            parent=o.get("parent"), prior_sd=o.get("prior_sd", F.PRIOR_SD_SHARED), lab_sd=o.get("lab_sd"),
            likelihood=o.get("likelihood", "gauss"), free_kdiff=o.get("free_kdiff", False))
    return p


def _solve(q, x0, n_extra=0, seed=0):
    lo, hi = q.bounds()
    cands = [np.clip(x0, lo + 1e-9, hi - 1e-9)]
    rng = np.random.default_rng(seed)
    for _ in range(n_extra):
        cands.append(np.clip(x0 + rng.normal(0, 0.5, len(x0)), lo + 1e-9, hi - 1e-9))
    best = None
    for c in cands:
        r = least_squares(q.residuals, c, bounds=(lo, hi), method="trf", x_scale="jac", max_nfev=400,
                          jac_sparsity=q.jac_sparsity(), tr_solver="lsmr")
        if best is None or r.cost < best.cost:
            best = r
    return best


def _profile_side(args):
    tag, name, direction, step = args
    meta, x, series, o = load_fit(tag)
    p = make_problem(F.Problem, series, meta, o)
    best_cost = float(0.5 * np.sum(p.residuals(x) ** 2))
    v0 = combos(p.unpack(x)[0])[name]
    prev_x, prev_cost, out = x.copy(), best_cost, []
    for i in range(1, 41):
        val = v0 + direction * step * i
        q = make_problem(Constrained, series, meta, o).set_constraint(name, val)
        r = _solve(q, prev_x)
        retried = False
        if r.cost < prev_cost - 0.05 or r.cost > prev_cost + 25:
            r2 = _solve(q, prev_x, n_extra=4, seed=i)
            retried = True
            if r2.cost < r.cost:
                r = r2
        # cost without the stiff term (the constraint residual is ~0 at the solution)
        cost = float(0.5 * np.sum(p.residuals(r.x) ** 2))
        lo, hi = q.bounds()
        k = len(q.free_shared)
        at_b = bool(np.any((r.x[:k] - lo[:k]) <= 0.01 * (hi[:k] - lo[:k])) or
                    np.any((hi[:k] - r.x[:k]) <= 0.01 * (hi[:k] - lo[:k])))
        out.append({"combo": name, "value": float(val), "delta_cost": cost - best_cost, "retried": retried,
                    "constraint_resid": float(r.fun[-1] * STIFF), "shared_at_bound": at_b})
        prev_x, prev_cost = r.x, cost
        if cost - best_cost > 4.0 or at_b:
            break
    return out


def crossing(rows, v0, side):
    rows = sorted([r for r in rows], key=lambda r: side * r["value"])
    pv, pd = v0, 0.0
    for r in rows:
        if r["delta_cost"] >= 1.92:
            return float(pv + (1.92 - pd) * (r["value"] - pv) / (r["delta_cost"] - pd))
        pv, pd = r["value"], r["delta_cost"]
    return float("nan")


def bound_ranges(o):
    """Ranges of log theta25 and log kclim25 implied by the parameter bounds (kdiff fixed)."""
    lo, hi = F.LOG_LO, F.LOG_HI
    i = {n: F.SHARED_ALL.index(n) for n in ["Vmax", "kclim_ref", "Km_clim"]}
    kd25 = np.log(arrhenius(o["fixed"]["kdiff_ref"], EA_DIFF, 298.15)) if "kdiff_ref" in o["fixed"] else np.nan
    lt = (kd25 + lo[i["Km_clim"]] - hi[i["Vmax"]], kd25 + hi[i["Km_clim"]] - lo[i["Vmax"]])
    fac = np.log(arrhenius(1.0, F.EA_CLIM_DEFAULT, 298.15))
    lk = (lo[i["kclim_ref"]] + fac, hi[i["kclim_ref"]] + fac)
    return {"log_theta25": lt, "log_kclim25": lk}


def profile(tag, workers):
    meta, x, series, o = load_fit(tag)
    p = make_problem(F.Problem, series, meta, o)
    c0 = combos(p.unpack(x)[0])
    names = {"log_theta25": 0.1, "log_kclim25": 0.1, "logit_fstar22": 0.1}
    jobs = [(tag, n, d, st) for n, st in names.items() for d in (-1, 1)]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(_profile_side, jobs))
    rng = bound_ranges(o)
    summary = {}
    for n in names:
        rows = [r for (j, rr) in zip(jobs, res) if j[1] == n for r in rr]
        lo_ = crossing([r for r in rows if r["value"] < c0[n]], c0[n], -1)
        hi_ = crossing([r for r in rows if r["value"] > c0[n]], c0[n], +1)
        closed = bool(np.isfinite(lo_) and np.isfinite(hi_))
        if n in rng:
            inside = closed and rng[n][0] < lo_ and hi_ < rng[n][1]
        else:
            inside = closed      # logit f* finite <=> f* in (0, 1)
        summary[n] = {"estimate": c0[n], "lo95": lo_, "hi95": hi_, "closed": closed, "pass": bool(inside),
                      "bound_range": rng.get(n)}
    out = {"tag": tag, "summary": summary, "estimates": c0, "rows": [r for rr in res for r in rr],
           "identifiability_pass": all(v["pass"] for v in summary.values())}
    (OUT / f"profile_{tag}.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out["summary"], indent=1, default=float), "\nPASS" if out["identifiability_pass"] else "\nFAIL")


def _recovery_rep(args):
    tag, rep = args
    meta, x, series, o = load_fit(tag)
    p = make_problem(F.Problem, series, meta, o)
    shared, f0, s = p.unpack(x)
    rng = np.random.default_rng(20261211 + rep)
    syn = []
    for i, ser in enumerate(series):
        yh = p.predict(shared, f0[i], s[p.lab_idx[i]], ser)
        sd = np.sqrt(p.sigma ** 2 + ser["sd_dig"] ** 2)
        z = np.log(yh + ser["c"]) + rng.normal(0, sd)
        syn.append({**ser, "y": np.clip(np.exp(z) - ser["c"], 0, None)})
    q = make_problem(F.Problem, syn, meta, o)
    cands = [x] + F.starts(q, 20, seed=5000 + rep)
    best = min((F._one_start((q, x0, i)) for i, x0 in enumerate(cands)), key=lambda r: r["cost"])
    return combos(q.unpack(np.asarray(best["x"]))[0])


def recovery(tag, workers, n_rep=20):
    meta, x, series, o = load_fit(tag)
    p = make_problem(F.Problem, series, meta, o)
    truth = combos(p.unpack(x)[0])
    with ProcessPoolExecutor(max_workers=workers) as ex:
        reps = list(ex.map(_recovery_rep, [(tag, r) for r in range(n_rep)]))
    summ = {}
    for k, v0 in truth.items():
        v = np.array([r[k] for r in reps], float)
        v = v[np.isfinite(v)]
        summ[k] = {"truth": v0, "mean": float(v.mean()) if len(v) else None,
                   "bias": float(v.mean() - v0) if len(v) else None,
                   "rmse": float(np.sqrt(np.mean((v - v0) ** 2))) if len(v) else None, "n_finite": int(len(v))}
    out = {"tag": tag, "n_rep": n_rep, "summary": summ, "reps": reps,
           "note": "synthetic recovery: generated data, never used as measurements; reported only"}
    (OUT / f"recovery_{tag}.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(summ, indent=1, default=float))


def symmetry(tag):
    meta, x, series, o = load_fit(tag)
    p = make_problem(F.Problem, series, meta, o)
    n = sum(len(s_["t"]) for s_ in series)
    base = p.residuals(x)
    rows = []
    for lam in (0.5, 2.0):
        xx = x.copy()
        k = len(p.free_shared)
        for j, name in enumerate(p.free_shared):
            if name in ("Vmax", "Km_clim"):
                xx[j] += np.log(lam)
        xx[k + p.ns:] -= np.log(lam)
        r = p.residuals(xx)
        rows.append({"lambda": lam, "data_ssr_base": float(np.sum(base[:n] ** 2)), "data_ssr": float(np.sum(r[:n] ** 2)),
                     "penalty_base": float(np.sum(base[n:] ** 2)), "penalty": float(np.sum(r[n:] ** 2))})
    out = {"tag": tag, "rows": rows,
           "note": "C, Vmax, Km_clim x lambda with lab scales / lambda: data residuals unchanged (structural); the "
                   "lab-scale priors and sum-to-zero fix the direction. Reported only."}
    (OUT / f"symmetry_{tag}.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(rows, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["profile", "recovery", "symmetry"])
    ap.add_argument("--tag", default="dev_full_mt")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--reps", type=int, default=20)
    a = ap.parse_args()
    if a.mode == "profile":
        profile(a.tag, a.workers)
    elif a.mode == "recovery":
        recovery(a.tag, a.workers, a.reps)
    else:
        symmetry(a.tag)


if __name__ == "__main__":
    main()
