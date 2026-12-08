"""3c-D identifiability and geometry diagnostics (protocol_3c_diagnostics.json, hashed in d597010 before this code ran).
SYNTHETIC DATA ONLY: no real efflux value is read. AI-written (Claude).
  python diag3c.py  -> results_3c_diagnostics/diagnostics.json (+ decisions R1-R5 for Study 3c)
"""
from __future__ import annotations

import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import stats
from scipy.optimize import least_squares

import barrels as B
import study3m as S

OUT = B.HERE / "results_3c_diagnostics"
SEED = 20261214
PUB = np.asarray(B.PUBLISHED_THETA, float)
LO, HI = PUB - 3, PUB + 3
SIGMAS = (0.1, 0.3, 0.6)
GRID = np.linspace(-3, 3, 13)
THR = stats.chi2.ppf(0.95, 1) / 2                      # 1.92
NAMES = ["log Vmax", "log kdiff_ref", "log kclim_ref", "logit fclim0"]


def truths():
    return [PUB.copy()] + [PUB + 0.5 * np.random.default_rng([SEED, j]).standard_normal(4) for j in (1, 2)]


def designs():
    return [S.mb_bar(b) for b in B.load()]               # only design fields (T, days, supply, flow) are used below


def data(d, t, si):
    bar = designs()[d]
    v = S.sim_log(truths()[t], bar)
    if v is None:
        return None
    rng = np.random.default_rng([SEED, d, t, si])
    return v + SIGMAS[si] * rng.standard_normal(len(v))


def make_resid(bars, ys):
    def resid(th):
        out = []
        for b, y in zip(bars, ys):
            v = S.sim_log(th, b)
            out.append(v - y if v is not None else np.full(len(y), 10.0))
        return np.concatenate(out)
    return resid


def fit_free(resid, fixed_k, fixed_v, starts):
    """Least squares over the parameters other than fixed_k (None = all four). Returns (best theta, cost)."""
    free = [i for i in range(4) if i != fixed_k]
    best = None
    for s in starts:
        def r(x):
            th = np.array(s, float)
            th[free] = x
            if fixed_k is not None:
                th[fixed_k] = fixed_v
            return resid(th)
        x0 = np.clip(np.asarray(s, float)[free], LO[free] + 1e-6, HI[free] - 1e-6)
        try:
            res = least_squares(r, x0, bounds=(LO[free], HI[free]), max_nfev=200)
        except Exception:
            continue
        if best is None or res.cost < best[1]:
            th = np.array(s, float)
            th[free] = res.x
            if fixed_k is not None:
                th[fixed_k] = fixed_v
            best = (th, float(res.cost))
    return best


def interval(ll, vals, m):
    """95% profile interval: grid values with ll >= m - 1.92 (m = best of grid and unconstrained fit).
    Returns (lo, hi, open_lo, open_hi); open = the interval reaches the +/-3 edge of the grid."""
    inside = ll >= m - THR
    idx = np.where(inside)[0]
    if len(idx) == 0:                     # the optimum is sharper than the grid spacing: closed on both sides
        return None, None, False, False
    i0, i1 = idx.min(), idx.max()
    open_lo, open_hi = bool(i0 == 0), bool(i1 == len(ll) - 1)

    def cross(a, b):                      # linear interpolation of the m - 1.92 crossing between grid a (in) and b (out)
        ya, yb = ll[a] - (m - THR), ll[b] - (m - THR)
        if not np.isfinite(yb):
            return float(vals[a])
        return float(vals[a] + (vals[b] - vals[a]) * ya / (ya - yb))
    lo = float(vals[0]) if open_lo else cross(i0, i0 - 1)
    hi = float(vals[-1]) if open_hi else cross(i1, i1 + 1)
    return lo, hi, open_lo, open_hi


def classify(open_lo, open_hi):
    return "NOT IDENTIFIED" if (open_lo and open_hi) else ("PARTIAL" if (open_lo or open_hi) else "IDENTIFIED")


def profile_job(job):
    """job = (kind, d, t, si, k): kind 'barrel' (design d) or 'pooled' (fold-0 training designs 1..9)."""
    kind, d, t, si, k = job
    sig, th0 = SIGMAS[si], truths()[t]
    ds = [d] if kind == "barrel" else list(range(1, len(B.BARRELS)))
    ys = [data(i, t, si) for i in ds]
    if any(y is None for y in ys):
        return dict(job=job, failed=True)
    bars = [designs()[i] for i in ds]
    resid = make_resid(bars, ys)
    rng = np.random.default_rng([SEED, 99, d if d >= 0 else 10, t, si, k])   # d = -1 marks pooled jobs (deviation 1)
    starts = [th0] + [np.clip(th0 + 0.5 * rng.standard_normal(4), LO, HI) for _ in range(2)]
    vals = PUB[k] + GRID
    ll = np.full(len(vals), np.nan)
    for g, v in enumerate(vals):
        r = fit_free(resid, k, v, starts)
        if r is not None:
            ll[g] = -r[1] / sig ** 2                         # cost = SSR/2, so -SSR/(2 sigma^2) = -cost/sigma^2
    full = fit_free(resid, None, None, starts)
    ll = np.where(np.isnan(ll), -np.inf, ll)
    m = max(ll.max(), -full[1] / sig ** 2 if full is not None else -np.inf)
    lo, hi, olo, ohi = interval(ll, vals, m)
    return dict(job=job, kind=kind, design=d, truth=t, sigma=sig, param=NAMES[k], truth_value=float(th0[k]),
                profile=[None if not np.isfinite(x) else float(x) for x in ll], grid=vals.tolist(),
                ci95=[lo, hi], open_lo=olo, open_hi=ohi, cls=classify(olo, ohi))


def multistart_job(d):
    t, si = 0, 1
    y = data(d, t, si)
    if y is None:
        return dict(design=d, failed=True)
    resid = make_resid([designs()[d]], [y])
    rng = np.random.default_rng([SEED, 7, d])
    opt = []
    for _ in range(20):
        s = np.clip(PUB + rng.standard_normal(4), LO + 1e-6, HI - 1e-6)
        r = fit_free(resid, None, None, [s])
        if r is not None:
            opt.append(r)
    opt.sort(key=lambda r: r[1])
    best = opt[0][1]
    distinct = []
    for th, c in opt:
        if (c - best) / SIGMAS[si] ** 2 <= THR and all(np.max(np.abs(th - q)) > 0.5 for q, _ in distinct):
            distinct.append((th, c))
    return dict(design=d, barrel=B.BARRELS[d], n_starts=len(opt), n_distinct_near_best=len(distinct),
                multimodal=len(distinct) >= 2, optima=[dict(theta_minus_pub=(th - PUB).round(3).tolist(),
                                                          dloglik=float((c - best) / SIGMAS[si] ** 2)) for th, c in distinct])


def d3():
    z = np.load(B.HERE / "artifacts" / "simbank_3b.npz")
    Y = z["logeff"].astype(float)
    peak = np.nanmax(np.exp(Y) - B.OFFSET, axis=1)
    p = lambda x: float(2 * stats.norm.cdf(x / 0.5) - 1)
    return dict(n_prior_runs_ok=int(len(Y)), n_prior_runs_total=120000,
                frac_realistic_peak_0p01_to_2=float(np.mean((peak >= 0.01) & (peak <= 2))),
                peak_quantiles_5_50_95=np.quantile(peak, [0.05, 0.5, 0.95]).tolist(),
                p_sigma_below_emulator_rmse_0p0168=p(0.0168), p_sigma_below_0p05=p(0.05))


def main():
    OUT.mkdir(exist_ok=True)
    jobs = [("barrel", d, t, si, k) for d in range(len(B.BARRELS)) for t in range(3) for si in range(3) for k in range(4)]
    jobs += [("pooled", -1, t, si, k) for t in range(3) for si in range(3) for k in range(4)]
    with ProcessPoolExecutor(max_workers=int(os.environ.get("DIAG_WORKERS", "10"))) as ex:
        prof = list(ex.map(profile_job, jobs, chunksize=4))
        ms = list(ex.map(multistart_job, range(len(B.BARRELS))))
    dd = d3()
    # decisions (protocol rules R1-R5), truth (a), sigma 0.3, barrel level
    sel = [r for r in prof if not r.get("failed") and r["kind"] == "barrel" and r["truth"] == 0 and r["sigma"] == 0.3]
    per_param = {n: dict(IDENTIFIED=0, PARTIAL=0, NOT_IDENTIFIED=0) for n in NAMES}
    for r in sel:
        per_param[r["param"]][r["cls"].replace(" ", "_")] += 1
    shared = [n for n, c in per_param.items() if c["PARTIAL"] + c["NOT_IDENTIFIED"] >= 6]
    centred = [n for n, c in per_param.items() if n not in shared and c["IDENTIFIED"] >= 6]
    noncentred = [n for n in NAMES if n not in shared and n not in centred]
    n_mm = sum(m.get("multimodal", False) for m in ms)
    decisions = dict(
        barrel_level_counts_truth_a_sigma_0p3=per_param,
        R1_shared_parameters=shared, R2_centred=centred, R2_noncentred=noncentred,
        R3_multimodal_designs=n_mm, R3_multistart_init_required=bool(n_mm >= 3),
        R4_add_emulator_variance_and_exact_ode_validation=bool(dd["p_sigma_below_0p05"] > 0.05),
        R5_hierarchy_not_worth_sampling=bool(all(c["IDENTIFIED"] == 0 for c in per_param.values())))
    summary = {}
    for kind in ("barrel", "pooled"):
        for t in range(3):
            for s in SIGMAS:
                rs = [r for r in prof if not r.get("failed") and r["kind"] == kind and r["truth"] == t and r["sigma"] == s]
                summary[f"{kind}|truth{'abc'[t]}|sigma{s}"] = {n: [r["cls"] for r in rs if r["param"] == n] for n in NAMES}
    res = dict(protocol="protocol_3c_diagnostics.json", note="SYNTHETIC DATA ONLY; diagnostic, not a claim.",
               decisions=decisions, classification_summary=summary, D2_multistart=ms, D3=dd,
               n_failed_profile_jobs=sum(1 for r in prof if r.get("failed")), profiles=prof)
    (OUT / "diagnostics.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    print(json.dumps(dict(decisions=decisions, D3=dd), indent=1), flush=True)


if __name__ == "__main__":
    main()
