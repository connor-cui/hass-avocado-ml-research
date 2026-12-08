"""Cross-check of the project's HOME-MADE diagnostics against ArviZ 1.3 (an established library), 8 Dec 2026.
Gap 13 / 'home-made diagnostics never checked' in reports/Hass ML research grade review.md.  Reads saved draws and
synthetic chains only; changes no earlier result.  AI-written (Claude).
  python crosscheck_arviz.py -> results_equivalence/arviz_crosscheck.json
Checks
  1. study3b.diagnose (rank-normalised split R-hat = max(bulk, folded); bulk ESS)  vs  arviz rhat(method='rank'),
     ess(method='bulk'), on synthetic chains with known behaviour and on the saved Study 2c exact-MCMC draws.
  2. study2c_test.split_rhat (classic split R-hat)  vs  arviz rhat(method='split'), on the saved 2c draws.
  3. study2c_recheck.psis (Pareto-smoothed importance sampling)  vs  arviz psislw: k-hat and the smoothed weights,
     on the saved 2c recheck log-weights (log target - log proposal), and on Pareto weights with known k.
     NOTE: ArviZ 1.x psislw expects the LOO log-likelihood (it negates its input), so it is given -log_ratio.
"""
from __future__ import annotations

import json

import numpy as np
from arviz_stats.base import array_stats as A

import barrels as B
import study2c_recheck as RC
import study2c_test as T2
import study3b as S3B

HERE = B.HERE


def az_rank(x):
    """x: (draws, chains) -> arviz rank R-hat and bulk ESS (arviz wants chain axis before draw axis)."""
    a = np.asarray(x, float).T
    return float(A.rhat(a, method="rank")), float(A.ess(a, method="bulk"))


def synthetic_chains():
    rng = np.random.default_rng(0)
    T, C = 2000, 4
    out = {"iid": rng.standard_normal((T, C))}
    ar = np.zeros((T, C))
    e = rng.standard_normal((T, C))
    for t in range(1, T):
        ar[t] = 0.9 * ar[t - 1] + e[t]
    out["ar0.9"] = ar
    sep = rng.standard_normal((T, C))
    sep[:, 0] += 4.0
    out["one_chain_apart"] = sep
    two = rng.standard_normal((T, C))
    two[:, :2] += 3.0
    out["two_vs_two"] = two
    out["heavy_t2"] = rng.standard_t(2, (T, C))
    return out


def main():
    res = {"note": "Home-made vs ArviZ 1.3.0 (arviz_stats.base.array_stats). Differences should be at the level of "
                   "implementation details (offsets, ESS truncation), not verdicts."}
    # 1. rank R-hat and bulk ESS
    rows = {}
    for name, x in synthetic_chains().items():
        hr, he = S3B.diagnose(x)
        ar, ae = az_rank(x)
        rows[name] = dict(home_rhat=hr, arviz_rhat=ar, home_ess=he, arviz_ess=ae)
    z = np.load(HERE / "results_study2c" / "mcmc_draws.npz", allow_pickle=True)
    worst = dict(max_abs_rhat_diff=0.0, max_rel_ess_diff=0.0, verdict_disagreements=0, n=0)
    split_rows = dict(max_abs_diff=0.0, n=0)
    for key in z.files:
        d = z[key]                                       # (draws, walkers, params)
        for p in range(d.shape[2]):
            x = d[:, :, p]
            hr, he = S3B.diagnose(x)
            ar, ae = az_rank(x)
            worst["n"] += 1
            worst["max_abs_rhat_diff"] = max(worst["max_abs_rhat_diff"], abs(hr - ar))
            worst["max_rel_ess_diff"] = max(worst["max_rel_ess_diff"], abs(he - ae) / max(ae, 1e-9))
            worst["verdict_disagreements"] += int((hr < 1.01) != (ar < 1.01))
        hs = T2.split_rhat(d)                            # classic split R-hat per parameter
        az_split = [float(A.rhat(d[:, :, p].T, method="split")) for p in range(d.shape[2])]
        split_rows["n"] += d.shape[2]
        split_rows["max_abs_diff"] = max(split_rows["max_abs_diff"], float(np.max(np.abs(hs - np.array(az_split)))))
    res["rank_rhat_bulk_ess_synthetic"] = rows
    res["rank_rhat_bulk_ess_study2c_draws"] = worst
    res["classic_split_rhat_study2c_draws"] = split_rows
    # 3. PSIS
    r = np.load(HERE / "results_study2c" / "recheck_draws.npz", allow_pickle=True)
    ps = {}
    sers = sorted({k.rsplit("_", 1)[0] for k in r.files})
    for s in sers:
        lw = r[f"{s}_logtarget"] - r[f"{s}_logq"]
        lw = lw[np.isfinite(lw)].astype(float)
        w_home, k_home = RC.psis(lw)
        lw_az, k_az = A.psislw(-lw)        # ArviZ 1.x psislw takes the LOO log-likelihood and negates it internally
        w_az = np.exp(np.asarray(lw_az) - np.max(lw_az))
        w_az /= w_az.sum()
        ps[s] = dict(k_home=k_home, k_arviz=float(np.asarray(k_az)), max_abs_weight_diff=float(np.max(np.abs(w_home - w_az))),
                     ess_home=float(1 / np.sum(w_home ** 2)), ess_arviz=float(1 / np.sum(w_az ** 2)))
    rng = np.random.default_rng(1)
    for kt in (0.2, 0.5, 0.7, 1.0):                     # ground truth: Pareto weights with tail index k = kt
        kh, ka = [], []
        for rep in range(10):
            lw = np.log(rng.pareto(1 / kt, 20000) + 1)
            kh.append(RC.psis(lw)[1])
            ka.append(float(A.psislw(-lw)[1]))
        ps[f"pareto_true_k_{kt}"] = dict(k_home_mean10=float(np.mean(kh)), k_arviz_mean10=float(np.mean(ka)))
    res["psis"] = ps
    out = HERE / "results_equivalence"
    out.mkdir(exist_ok=True)
    (out / "arviz_crosscheck.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
