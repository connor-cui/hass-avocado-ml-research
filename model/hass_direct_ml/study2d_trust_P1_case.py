"""P1 '2d-trust' CASE STUDY on Eaks 1983 (protocol_2d_trust_P1.json, hashed and pushed before study2c_test.py ran).
AI-written (Claude).  python study2d_trust_P1_case.py -> results_study2c/p1_case_study.json

Positives (known out-of-scope): the two chilling-injured 0 C series (4 wk, 6 wk).  Negatives: the 5 eligible series.
Scores exactly as amendment 1 S4 (no tuning): (1) posterior-predictive residual SD with the frozen 2c network,
(2) prior-predictive kNN percentile; baseline: residual SD of the published-parameter simulation.
Only change from study2c_secondary.s4_ood: posterior draws whose simulation is non-finite or negative are dropped
before the median (s4_ood took the median over them, which gave NaN for the 6 wk 10 C series; the raw value is
reported too).  CASE STUDY ONLY: 2 positives, smallest attainable p = 1/21; no claim that the detector works or fails.
"""
from __future__ import annotations

import itertools
import json

import numpy as np

import barrels as B
import design_sim as DS
import study2b_mdn as S2B
import study2c_secondary as SEC

POSITIVES = {"SER-30df2ed1da0b": dict(label="4 wk 0C then 20C (chilling-injured)", Tpre_C=0.0, dpre=28.0),
             "SER-651636567a9a": dict(label="6 wk 0C then 20C (chilling-injured)", Tpre_C=0.0, dpre=42.0)}


def load_series():
    from scripts.ethylene_dataset import load_master
    _, lab = load_master()
    out = {sid: dict(it, positive=False) for sid, it in DS.eaks_designs().items()}
    conv = 3600 * B.R_GAS * (20.0 + 273.15) / B.P_ATM            # same conversion as design_sim.eaks_designs
    for sid, meta in POSITIVES.items():
        r = lab[lab.series_id == sid].sort_values("time_days")
        des = dict(T_C=20.0, Tpre_C=meta["Tpre_C"], dpre=meta["dpre"], gas_ppm=np.zeros(DS.NG),
                   days=r.time_days.astype(float).to_numpy())
        out[sid] = dict(label=meta["label"], design=des, positive=True,
                        efflux=r.ethylene_uL_kg_h.astype(float).to_numpy() / conv)
    return out


def residual_sd(des, eff, post, n_prior, seed=0):
    """Amendment-1 S4(b) with the same rng use as s4_ood; failed / non-finite / negative simulations dropped."""
    rng = np.random.default_rng(seed)
    idx = np.rint(des["days"]).astype(int)
    _ = rng.standard_normal((n_prior, len(idx)))       # same draw as s4_ood so the posterior subsample matches s4_ood
    obs = np.log(eff + B.OFFSET)
    sims = []
    for th in post[rng.choice(len(post), 200, replace=False)]:
        try:
            e = DS.simulate_design(th, des)
        except Exception:
            continue
        if np.all(np.isfinite(e)) and np.all(e >= 0):
            sims.append(np.log(e + B.OFFSET))
    med = np.median(np.array(sims), 0)
    return float(np.sqrt(np.mean((obs - med) ** 2))), len(sims)


def auc_and_p(scores, labels):
    s, y = np.asarray(scores, float), np.asarray(labels, bool)

    def auc(lab):
        pos, neg = s[lab], s[~lab]
        return float(np.mean([(p > n) + 0.5 * (p == n) for p in pos for n in neg]))
    a = auc(y)
    perms = [auc(np.isin(np.arange(len(s)), c)) for c in itertools.combinations(range(len(s)), int(y.sum()))]
    return a, float(np.mean(np.array(perms) >= a - 1e-12)), len(perms)


def main():
    net = SEC.load_net()
    series = load_series()
    rows = {}
    for j, (sid, it) in enumerate(series.items()):
        des, eff = it["design"], it["efflux"]
        th, Y = SEC.prior_predictive(des, 500, [SEC.SEED, j])        # j = 0..4 reproduces secondary.json
        post = S2B.samples(net, DS.features(DS.grid_logeff(des["days"], eff)[None, :],
                                            DS.design_vector(des)[None, :], noise=False), 4000, seed=1)[0]
        raw = SEC.s4_ood(des, eff, Y, post)
        rsd, n_used = residual_sd(des, eff, post, len(Y))
        pub = np.log(DS.simulate_design(B.PUBLISHED_THETA, des) + B.OFFSET)
        rows[sid] = dict(label=it["label"], positive=it["positive"], n_prior_ok=int(len(th)),
                         score1_residual_sd=rsd, score1_n_sims_used_of_200=n_used,
                         score1_raw_s4b_as_amendment1=raw["posterior_predictive_residual_sd"],
                         score2_knn_percentile=raw["prior_predictive_knn_percentile"],
                         baseline_published_residual_sd=float(np.sqrt(np.mean((np.log(eff + B.OFFSET) - pub) ** 2))))
        print(sid, "done", flush=True)
    lab = [r["positive"] for r in rows.values()]
    res = dict(protocol="protocol_2d_trust_P1.json", status="CASE STUDY ONLY (2 positives; min p = 1/21)",
               series=rows, detectors={})
    for key in ("score1_residual_sd", "score2_knn_percentile", "baseline_published_residual_sd"):
        a, p, n = auc_and_p([r[key] for r in rows.values()], lab)
        res["detectors"][key] = dict(auc=a, exact_permutation_p=p, n_labelings=n)
    (SEC.OUT / "p1_case_study.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res["detectors"], indent=1))


if __name__ == "__main__":
    main()
