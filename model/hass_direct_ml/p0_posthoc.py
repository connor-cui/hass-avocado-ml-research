"""P0 scorecard POST-HOC corrections after the double independent critique (6 Dec 2026). AI-written (Claude).
python p0_posthoc.py -> results_P0/posthoc.json      (verdict in scorecard.json unchanged; everything here is post hoc)

C1 per-barrel paired differences A1 - A4 (90% interval score): wins, exact sign test, t-interval (reviewers A, B).
C2 INLET-ONLY forecasters (reviewer B).  The scorecard fed each held-out barrel's MEASURED OUTLET gas into the
   forecasts; the fruit itself produces part of that gas, so it leaks the outcome (the chamber_ethylene README says
   the histories are for measured-input replay only).  Here every barrel's chamber gas is replaced by its nominal
   inlet (air < 0.05 uL/L taken as 0; 1; 10; validation 0.06), for training and prediction alike:
   A3i GP on (day, T, log10 inlet), A4i its nested leave-one-group-out conformal interval, A5i shared refit +
   conformal, A6i published parameters + conformal.  A1 (hierarchical) cannot be re-scored inlet-only: its emulator
   is conditioned on each barrel's measured gas history and would have to be retrained.
"""
from __future__ import annotations

import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy import stats

import barrels as B
import p0_scorecard as P

INLET_PPM = {"GWA18-T01": 0.0, "GWA18-T02": 1.0, "GWA18-T03": 10.0, "GWA18-T04": 0.0, "GWA18-T05": 1.0,
             "GWA18-T06": 10.0, "GWA18-T08": 1.0, "GWA18-T09": 10.0, "GWA18-T10": 0.06, "GWA18-T11": 0.06}


def inlet_bar(b):
    mol = INLET_PPM[b["barrel"]] * 1e-6 * B.P_ATM / (B.R_GAS * (b["T_C"] + 273.15))
    d = np.array([0.0, max(30.0, float(b["days"].max()) + 1)])
    return dict(b, gas_days=d, gas_mol=np.full(2, mol))


def fold(h):
    import study3_hier as S3
    bars = [inlet_bar(b) for b in B.load()]
    train = [i for i in range(P.NB) if i != h]
    hb, tb = bars[h], [bars[i] for i in train]
    gm, _ = P.gp_on(tb, hb)
    th_ref = S3.shared_refit(tb, seed=h)
    res4, res5, res6 = [], [], []
    for g in range(len(tb)):
        inner = [tb[i] for i in range(len(tb)) if i != g]
        yg = P.logy(tb[g]["efflux"])
        res4.append(np.abs(P.gp_on(inner, tb[g])[0] - yg))
        v = P.sim_log(S3.shared_refit(inner, seed=100 * h + g), tb[g])
        res5.append(np.abs(v - yg) if v is not None else np.full(len(yg), np.inf))
        res6.append(np.abs(P.sim_log(B.PUBLISHED_THETA, tb[g]) - yg))
    return dict(h=h, y=P.logy(hb["efflux"]), gp=gm, refit=P.sim_log(th_ref, hb), pub=P.sim_log(B.PUBLISHED_THETA, hb),
                res4=np.concatenate(res4), res5=np.concatenate(res5), res6=np.concatenate(res6))


def main():
    sc = json.loads((P.OUT / "scorecard.json").read_text(encoding="utf-8"))
    f = sc["forecasters"]
    d = np.array([f["A1_mech_hier"]["per_barrel_is90"][b] - f["A4_gp_conformal"]["per_barrel_is90"][b] for b in B.BARRELS])
    n_a1 = int((d < 0).sum())
    t_half = float(stats.t.ppf(0.975, len(d) - 1) * d.std(ddof=1) / np.sqrt(len(d)))
    res = dict(note="POST HOC. Primary verdict in scorecard.json unchanged (no difference shown).",
               C1_per_barrel=dict(diff_A1_minus_A4=dict(zip(B.BARRELS, d.round(3).tolist())),
                                  barrels_A1_better=n_a1, barrels_A4_better=int((d > 0).sum()),
                                  sign_test_p_two_sided=float(stats.binomtest(n_a1, len(d)).pvalue),
                                  mean_of_barrel_means=float(d.mean()), t95_half_width=t_half,
                                  note="mean of per-barrel means differs from the reading-weighted primary (-0.024)"))
    with ProcessPoolExecutor(max_workers=int(os.environ.get("P0_WORKERS", "3"))) as ex:
        folds = list(ex.map(fold, range(P.NB)))
    rows = {k: [] for k in ("A4i_gp_conformal_inlet", "A5i_refit_conformal_inlet", "A6i_published_conformal_inlet")}
    for F in folds:
        for key, c, r in (("A4i_gp_conformal_inlet", F["gp"], F["res4"]), ("A5i_refit_conformal_inlet", F["refit"], F["res5"]),
                          ("A6i_published_conformal_inlet", F["pub"], F["res6"])):
            q90, q50 = P.conformal_q(r, 0.1), P.conformal_q(r, 0.5)
            for i, y in enumerate(F["y"]):
                rows[key].append(dict(barrel=B.BARRELS[F["h"]], y=y, is90=float(P.interval_score(c[i] - q90, c[i] + q90, y, 0.1)),
                                      cov90=bool(abs(y - c[i]) <= q90), is50=float(P.interval_score(c[i] - q50, c[i] + q50, y, 0.5))))
    res["C2_inlet_only"] = {k: dict(interval_score_90=float(np.mean([r["is90"] for r in R])),
                                    coverage_90=float(np.mean([r["cov90"] for r in R])),
                                    interval_score_50=float(np.mean([r["is50"] for r in R])))
                            for k, R in rows.items()}
    res["C2_outlet_versions_for_comparison"] = {k: f[k]["interval_score_90"] for k in
                                                ("A1_mech_hier", "A4_gp_conformal", "A5_refit_conformal", "A6_published_conformal")}
    (P.OUT / "posthoc.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1), flush=True)


if __name__ == "__main__":
    main()
