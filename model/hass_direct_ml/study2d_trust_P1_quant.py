"""P1 QUANTITATIVE detector test (protocol_2d_trust_P1_amendment_1.json, hashed and pushed in 3f4d7d3 before any
Eaks 1978 value was digitised).  AI-written (Claude).
python study2d_trust_P1_quant.py -> results_study2c/p1_quantitative.json

Positives: Eaks 1978 at 30/35/40 C.  Negatives: Eaks 1978 at 20/25 C + the 5 eligible Eaks 1983 series.
Secondary set adds the 2 chilling-injured Eaks 1983 series as positives.  Sensitivity: 40 C readings set to the
text's bound (0.1 uL/kg/h).  Scores (higher = more suspicious): score_1 NPE residual SD (PRIMARY), score_2 kNN
percentile, score_3 exact-design prior-predictive Mahalanobis percentile, score_4 PSIS k-hat of NPE vs exact
posterior, baseline published-parameter residual SD.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import torch
from scipy import special

import barrels as B
import design_sim as DS
import study2b_mdn as S2B
import study2c_recheck as RC
import study2c_secondary as SEC
import study2d_trust_P1_case as P1C

DATA = B.HERE / "data_eaks1978" / "eaks1978_final.csv"
SIG = np.linspace(0.1, 0.5, 400)


def eaks1978(text_bound_40=False):
    df = pd.read_csv(DATA)
    df = df[df.point_type == "daily"].copy()
    df["kept_day"] = np.where(df.day < 0.5, 0.0, np.rint(df.day))
    df = df[(np.abs(df.day - np.rint(df.day)) <= 0.2) | (df.day < 0.5)]
    out = {}
    for T, g in df.groupby("temperature_C"):
        g = g.sort_values("kept_day").drop_duplicates("kept_day")
        v = g.ethylene_uL_kg_h.clip(lower=0).to_numpy(float)
        if text_bound_40 and T == 40:
            v = np.full(len(v), 0.1)
        conv = 3600 * B.R_GAS * (T + 273.15) / B.P_ATM          # gas volume at chamber temperature (assumption)
        des = dict(T_C=float(T), Tpre_C=0.0, dpre=0.0, gas_ppm=np.zeros(DS.NG), days=g.kept_day.to_numpy(float))
        out[f"EAKS78-{int(T)}C"] = dict(label=f"Eaks 1978 {int(T)} C from harvest", design=des, efflux=v / conv,
                                        positive=bool(T >= 30), source="1978")
    return out


def usable(it):
    d = it["design"]["days"]
    if len(d) < 4 or d.min() > 4:
        return False
    try:
        e = DS.simulate_design(B.PUBLISHED_THETA, it["design"])
    except Exception:
        return False
    return bool(np.all(np.isfinite(e)))


def log_target(th, des, eff):
    if np.any(np.abs(th - B.PUBLISHED_THETA) > 3):
        return -np.inf
    try:
        pred = np.log(DS.simulate_design(th, des) + B.OFFSET)
    except Exception:
        return -np.inf
    if not np.all(np.isfinite(pred)):
        return -np.inf
    ly = np.log(eff + B.OFFSET)
    ss, n = float(np.sum((ly - pred) ** 2)), len(ly)
    ll = special.logsumexp(-n * np.log(SIG) - ss / (2 * SIG ** 2)) + np.log(SIG[1] - SIG[0]) - np.log(0.4)
    return float(-0.5 * np.sum((th - B.PUBLISHED_THETA) ** 2) + ll)


def npe_logq(net, x, th):
    dt = torch.as_tensor(th - B.PUBLISHED_THETA, dtype=torch.float32)
    with torch.no_grad():
        lq_u = net.dist(torch.as_tensor(x).repeat(len(th), 1)).log_prob(S2B.to_u(dt)).numpy()
    r = np.clip((th - B.PUBLISHED_THETA) / S2B.BOUND, -0.999999, 0.999999)
    return lq_u - np.sum(np.log(S2B.BOUND * (1 - r ** 2)), 1)


def mahalanobis_pct(des, eff, Y, seed=0, sigma=0.3, shrink=0.2):
    rng = np.random.default_rng(seed)
    idx = np.rint(des["days"]).astype(int)
    P = Y[:, idx] + sigma * rng.standard_normal((len(Y), len(idx)))
    mu, C = P.mean(0), np.cov(P.T)
    C = (1 - shrink) * C + shrink * np.diag(np.diag(C))
    Ci = np.linalg.inv(C)
    d = lambda Z: np.einsum("ij,jk,ik->i", Z - mu, Ci, Z - mu)
    return float(np.mean(d(P) < d(np.log(eff + B.OFFSET)[None])[0]))


def score_series(net, it, j):
    des, eff = it["design"], it["efflux"]
    th, Y = SEC.prior_predictive(des, 500, [SEC.SEED, j])
    x = DS.features(DS.grid_logeff(des["days"], eff)[None, :], DS.design_vector(des)[None, :], noise=False)
    post = S2B.samples(net, x, 4000, seed=1)[0]
    raw = SEC.s4_ood(des, eff, Y, post)
    rsd, n_used = P1C.residual_sd(des, eff, post, len(Y))
    pub = np.log(DS.simulate_design(B.PUBLISHED_THETA, des) + B.OFFSET)
    ps = post[np.random.default_rng(11).choice(len(post), 2000, replace=False)]
    lt = np.array([log_target(t, des, eff) for t in ps])
    ok = np.isfinite(lt)
    _, khat = RC.psis(lt[ok] - npe_logq(net, x, ps[ok]))
    return dict(label=it["label"], positive=it["positive"], n_readings=int(len(eff)), n_prior_ok=int(len(th)),
                score_1_residual_sd=rsd, score_1_n_sims_used_of_200=n_used,
                score_2_knn_percentile=raw["prior_predictive_knn_percentile"],
                score_3_mahalanobis_percentile=mahalanobis_pct(des, eff, Y),
                score_4_psis_khat=float(khat), score_4_n_finite_of_2000=int(ok.sum()),
                baseline_published_residual_sd=float(np.sqrt(np.mean((np.log(eff + B.OFFSET) - pub) ** 2))))


KEYS = ("score_1_residual_sd", "score_2_knn_percentile", "score_3_mahalanobis_percentile", "score_4_psis_khat",
        "baseline_published_residual_sd")


def detectors(rows, members):
    lab = [rows[s]["positive"] for s in members]
    out = {}
    for k in KEYS:
        a, p, n = P1C.auc_and_p([rows[s][k] for s in members], lab)
        out[k] = dict(auc=a, exact_permutation_p=p, n_labelings=n,
                      verdict="pass" if a >= 0.8 else ("unreliable" if a < 0.6 else "inconclusive"))
    return out


def main():
    net = SEC.load_net()
    s83 = P1C.load_series()                                   # 5 eligible + 2 chilled (Eaks 1983)
    for it in s83.values():
        it["source"] = "1983"
    s78 = eaks1978()
    use = {sid: usable(it) for sid, it in s78.items()}
    rows = {}
    for j, (sid, it) in enumerate(list(s83.items()) + list(s78.items())):
        if sid in use and not use[sid]:
            continue
        rows[sid] = dict(score_series(net, it, j), source=it["source"])
        print(sid, "done", flush=True)
    primary = [s for s in rows if not (rows[s]["source"] == "1983" and rows[s]["positive"])]
    secondary = list(rows)
    npos = sum(rows[s]["positive"] for s in primary)
    res = dict(protocol="protocol_2d_trust_P1_amendment_1.json", usable_1978=use, series=rows,
               primary_set=primary, killed=bool(npos < 3 or len(primary) - npos < 3))
    if not res["killed"]:
        res["primary"] = detectors(rows, primary)
        res["secondary_with_chilled"] = detectors(rows, secondary)
        # sensitivity: 40 C readings at the text's bound
        it40 = eaks1978(text_bound_40=True).get("EAKS78-40C")
        if it40 is not None and "EAKS78-40C" in rows:
            j40 = len(s83) + list(s78).index("EAKS78-40C")
            rows_s = dict(rows, **{"EAKS78-40C": dict(score_series(net, it40, j40), source="1978")})
            res["sensitivity_40C_text_bound"] = dict(series=rows_s["EAKS78-40C"], primary=detectors(rows_s, primary))
    (B.HERE / "results_study2c" / "p1_quantitative.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k in ("killed", "primary")}, indent=1), flush=True)


if __name__ == "__main__":
    main()
