"""Add-on E (protocol_addon_E.json; protocol and this code hashed before running): learn one batch-level parameter
(logit fclim0, 'biological age') from a barrel's first k readings and forecast the rest. Leave-one-barrel-out on the
Gwanpua barrels with the Eq. 14 mass balance. No sampler. AI-written (Claude).
  python addon_E.py -> results_addon_E/results.json
"""
from __future__ import annotations

import itertools
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import stats
from scipy.optimize import least_squares

import barrels as B
import study3m as S

OUT = B.HERE / "results_addon_E"
NB = len(B.BARRELS)
PUB = np.asarray(B.PUBLISHED_THETA, float)
SIG, PRIOR_SD = 0.3, 1.0


def shared_fit(h):
    bars = [S.mb_bar(b) for b in B.load()]
    train = [bars[i] for i in range(NB) if i != h]
    th, _ = S.refit_mb(train, seed=h)
    return h, th.tolist()


def update(th_shared, k_idx, bar, y_first, idx_first):
    """Re-estimate parameter k_idx of theta from the first readings (least squares + Gaussian prior penalty)."""
    def resid(x):
        th = np.array(th_shared, float)
        th[k_idx] = x[0]
        v = S.sim_log(th, bar)
        r = (v[idx_first] - y_first) / SIG if v is not None else np.full(len(y_first), 10.0 / SIG)
        return np.r_[r, (x[0] - th_shared[k_idx]) / PRIOR_SD]
    best = None
    for d in (0.0, 1.0, -1.0):
        x0 = np.clip(th_shared[k_idx] + d, PUB[k_idx] - 3 + 1e-6, PUB[k_idx] + 3 - 1e-6)
        r = least_squares(resid, [x0], bounds=([PUB[k_idx] - 3], [PUB[k_idx] + 3]), max_nfev=200)
        if best is None or r.cost < best.cost:
            best = r
    th = np.array(th_shared, float)
    th[k_idx] = best.x[0]
    return th


def score(pred, y):
    return float(np.sqrt(np.mean((pred - y) ** 2))), float(np.mean(np.abs((np.exp(pred) - B.OFFSET) - (np.exp(y) - B.OFFSET))))


def signflip(d):
    pats = np.array(list(itertools.product((-1, 1), repeat=len(d))))
    return float(np.mean(np.abs((pats * d).mean(1)) >= abs(d.mean()) - 1e-12))


def main():
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=int(os.environ.get("ADDON_WORKERS", "10"))) as ex:
        shared = dict(ex.map(shared_fit, range(NB)))
    bars_raw = B.load()
    res = dict(protocol="protocol_addon_E.json", note="POST HOC with respect to the data; rules fixed in the protocol.",
               shared_theta={B.BARRELS[h]: shared[h] for h in range(NB)}, analyses={})
    for k in (2, 1, 3):
        rows = []
        for h in range(NB):
            bar = S.mb_bar(bars_raw[h])
            y = np.log(bars_raw[h]["efflux"] + B.OFFSET)
            order = np.argsort(bar["days"])
            first, rest = order[:k], order[k:]
            if len(rest) < 2:
                continue
            th0 = np.array(shared[h])
            p0 = S.sim_log(th0, bar)
            th1 = update(th0, 3, bar, y[first], first)
            th3 = update(th0, 0, bar, y[first], first)
            p1, p3 = S.sim_log(th1, bar), S.sim_log(th3, bar)
            p2 = p0 + np.mean(y[first] - p0[first])
            r = dict(barrel=B.BARRELS[h], T_C=float(bars_raw[h]["T_C"]), n_rest=int(len(rest)),
                     fclim0_shift=float(th1[3] - th0[3]), logVmax_shift=float(th3[0] - th0[0]))
            for name, p in (("E0", p0), ("E1", p1), ("E2", p2), ("E3", p3)):
                r[name] = dict(zip(("rms_log", "mae"), score(p[rest], y[rest]))) if p is not None else dict(rms_log=np.inf, mae=np.inf)
            rows.append(r)

        def comp(a, b, key="rms_log"):
            d = np.array([r[a][key] - r[b][key] for r in rows])
            se = d.std(ddof=1) / np.sqrt(len(d))
            t = stats.t.ppf(0.975, len(d) - 1)
            return dict(mean_diff=float(d.mean()), t95=[float(d.mean() - t * se), float(d.mean() + t * se)],
                        signflip_p=signflip(d), n_better=int((d < 0).sum()), n=len(d))
        means = {a: float(np.mean([r[a]["rms_log"] for r in rows])) for a in ("E0", "E1", "E2", "E3")}
        c10 = comp("E1", "E0")
        an = dict(n_barrels=len(rows), rows=rows, mean_rms_log=means,
                  mean_mae={a: float(np.mean([r[a]["mae"] for r in rows])) for a in ("E0", "E1", "E2", "E3")},
                  E1_vs_E0=c10, E1_vs_E2=comp("E1", "E2"), E1_vs_E3=comp("E1", "E3"), E1_vs_E0_mae=comp("E1", "E0", "mae"))
        if k == 2:
            an["primary_met"] = bool(means["E1"] <= 0.9 * means["E0"] and c10["n_better"] >= 7)
        res["analyses"][f"k{k}"] = an
        (OUT / "results.json").write_text(json.dumps(res, indent=2, default=float), encoding="utf-8")
        print(f"k={k}: n={len(rows)} mean RMS-log", {a: round(v, 3) for a, v in means.items()},
              "E1-E0", round(c10["mean_diff"], 3), c10["n_better"], "/", c10["n"], "p", round(c10["signflip_p"], 3),
              "| E1-E2", round(an["E1_vs_E2"]["mean_diff"], 3), an["E1_vs_E2"]["n_better"],
              ("| PRIMARY MET" if an.get("primary_met") else ("| primary not met" if k == 2 else "")), flush=True)


if __name__ == "__main__":
    main()
