"""P1 quantitative test POST-HOC corrections after the double independent critique (6 Dec 2026). AI-written (Claude).
python study2d_trust_P1_posthoc.py -> results_study2c/p1_posthoc.json   (preregistered result unchanged; all post hoc)

D1 day-0 artefact (reviewer B, verified): the model's efflux at day 0 is fixed by its initial state (2.2e-5 nmol/kg/s
   for every parameter set), so the ~8 h reading that the amendment maps to day 0 can never be fitted; only the 1978
   series have it.  Variant: 1978 series re-scored with the day-0 reading dropped (days 1-6).
D2 the same plus 40 C at the paper's text value (< 0.1 uL/kg/h; set to 0.1).
D3 digitisation A and B scored separately (day 0 dropped).
D4 within-source AUCs (1978 only: 3 vs 2, smallest p = 0.1) and source-as-label AUC among negatives.
D5 Holm-adjusted p over the 5 scores for each set.
1983 rows are taken unchanged from p1_quantitative.json.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import barrels as B
import design_sim as DS
import study2c_secondary as SEC
import study2d_trust_P1_case as P1C
import study2d_trust_P1_quant as Q

OUT = B.HERE / "results_study2c"


def load78(col="ethylene_uL_kg_h", drop_day0=True, text40=False):
    df = pd.read_csv(Q.DATA)
    df = df[df.point_type == "daily"].copy()
    df["kept_day"] = np.where(df.day < 0.5, 0.0, np.rint(df.day))
    if drop_day0:
        df = df[df.kept_day > 0]
    out = {}
    for T, g in df.groupby("temperature_C"):
        g = g.sort_values("kept_day")
        v = g[col].clip(lower=0).to_numpy(float)
        if text40 and T == 40:
            v = np.full(len(v), 0.1)
        conv = 3600 * B.R_GAS * (T + 273.15) / B.P_ATM
        des = dict(T_C=float(T), Tpre_C=0.0, dpre=0.0, gas_ppm=np.zeros(DS.NG), days=g.kept_day.to_numpy(float))
        out[f"EAKS78-{int(T)}C"] = dict(label=f"Eaks 1978 {int(T)} C", design=des, efflux=v / conv, positive=bool(T >= 30),
                                        source="1978")
    return out


def holm(ps):
    ps = np.asarray(ps)
    o = np.argsort(ps)
    adj = np.empty(len(ps))
    run = 0.0
    for r, i in enumerate(o):
        run = max(run, (len(ps) - r) * ps[i])
        adj[i] = min(1.0, run)
    return adj.tolist()


def summarise(rows, members):
    det = Q.detectors(rows, members)
    adj = holm([det[k]["exact_permutation_p"] for k in Q.KEYS])
    for k, a in zip(Q.KEYS, adj):
        det[k]["holm_p"] = a
    return det


def main():
    net = SEC.load_net()
    base = json.loads((OUT / "p1_quantitative.json").read_text(encoding="utf-8"))
    r83 = {s: v for s, v in base["series"].items() if v["source"] == "1983"}
    neg83 = [s for s, v in r83.items() if not v["positive"]]
    j0 = 7
    variants = {"D1_day0_dropped": load78(), "D2_day0_dropped_40C_text_bound": load78(text40=True),
                "D3_digitisation_A_day0_dropped": load78("A"), "D3_digitisation_B_day0_dropped": load78("B")}
    res = dict(note="POST HOC; the preregistered P1 result (p1_quantitative.json: score_1 AUC 0.905, pass) is unchanged.",
               day0_model_efflux_nmol_kg_s=2.2e-5, variants={})
    cache = {}
    for name, s78 in variants.items():
        rows = dict(r83)
        for k, (sid, it) in enumerate(s78.items()):
            key = (sid, tuple(np.round(it["efflux"], 12)), tuple(it["design"]["days"]))
            if key not in cache:
                cache[key] = dict(Q.score_series(net, it, j0 + k), source="1978")
            rows[sid] = cache[key]
        prim = neg83 + list(s78)
        w78 = list(s78)
        src = {s: dict(v, positive=(v["source"] == "1978")) for s, v in rows.items() if not v["positive"]}
        res["variants"][name] = dict(
            series_1978={s: {k: rows[s][k] for k in Q.KEYS} for s in s78},
            primary_set=summarise(rows, prim), within_1978_only=summarise(rows, w78),
            source_as_label_among_negatives=Q.detectors(src, list(src)))
        (OUT / "p1_posthoc.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
        print(name, {k: round(v["auc"], 3) for k, v in res["variants"][name]["primary_set"].items()}, flush=True)
    # as-preregistered data (day 0 kept): within-source and source-as-label, plus Holm
    rows = base["series"]
    prim = base["primary_set"]
    src = {s: dict(v, positive=(v["source"] == "1978")) for s, v in rows.items() if not v["positive"]}
    res["as_preregistered"] = dict(primary_set=summarise(rows, prim),
                                   within_1978_only=summarise(rows, [s for s in prim if rows[s]["source"] == "1978"]),
                                   source_as_label_among_negatives=Q.detectors(src, list(src)))
    (OUT / "p1_posthoc.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print("done", flush=True)


if __name__ == "__main__":
    main()
