"""P1b shared-parameter misfit test on Eaks 1978 (protocol_P1b_shared.json, hashed and pushed in 7c072fa before any
fit).  AI-written (Claude).  python p1b_shared.py -> results_study2c/p1b_shared.json
"""
from __future__ import annotations

import json

import numpy as np
from scipy.optimize import least_squares

import barrels as B
import design_sim as DS
import study2d_trust_P1_case as P1C
import study2d_trust_P1_posthoc as PH

OUT = B.HERE / "results_study2c"
SEED = 20261210
TEMPS = [20, 25, 30, 35, 40]


def series(col="ethylene_uL_kg_h", drop_day0=True, text40=False):
    s = PH.load78(col=col, drop_day0=drop_day0, text40=text40)
    return {T: s[f"EAKS78-{T}C"] for T in TEMPS}


def resid(th, items):
    out = []
    for it in items:
        try:
            p = np.log(DS.simulate_design(th, it["design"]) + B.OFFSET)
            ok = np.all(np.isfinite(p))
        except Exception:
            ok = False
        out.append(p - np.log(it["efflux"] + B.OFFSET) if ok else np.full(len(it["efflux"]), 10.0))
    return np.concatenate(out)


def fit(items):
    rng = np.random.default_rng(SEED)
    best = None
    for k in range(8):
        x0 = B.PUBLISHED_THETA + (rng.normal(0, 0.7, 4) if k else 0)
        x0 = np.clip(x0, B.PUBLISHED_THETA - 2.9, B.PUBLISHED_THETA + 2.9)
        r = least_squares(resid, x0, args=(items,), bounds=(B.PUBLISHED_THETA - 3, B.PUBLISHED_THETA + 3), max_nfev=300)
        if best is None or r.cost < best.cost:
            best = r
    return best.x


def rms(th, it):
    return float(np.sqrt(np.mean(resid(th, [it]) ** 2)))


def analyse(S):
    th20, th25 = fit([S[20]]), fit([S[25]])
    bench = max(rms(th20, S[25]), rms(th25, S[20]))
    th_in = fit([S[20], S[25]])
    fc = {T: rms(th_in, S[T]) for T in (30, 35, 40)}
    dec = {T: ("OUT OF SCOPE" if f > 2 * bench else ("IN SCOPE" if f <= bench else "UNCLEAR")) for T, f in fc.items()}
    th_all = fit([S[T] for T in TEMPS])
    shared = {T: rms(th_all, S[T]) for T in TEMPS}
    auc, p, n = P1C.auc_and_p([shared[T] for T in TEMPS], [T >= 30 for T in TEMPS])
    refit = {T: rms(fit([S[T]]), S[T]) for T in TEMPS}
    return dict(benchmark_B_loto_20_25=bench, loto=dict(fit20_on25=rms(th20, S[25]), fit25_on20=rms(th25, S[20])),
                theta_in_scope_fit=th_in.tolist(), in_sample_rms_20_25={20: rms(th_in, S[20]), 25: rms(th_in, S[25])},
                forecast_rms=fc, decision=dec,
                mechanism_fails_at_high_T=bool(dec[30] == "OUT OF SCOPE" and dec[35] == "OUT OF SCOPE"),
                shared_all_five=dict(theta=th_all.tolist(), per_series_rms=shared, auc_30_35_40_vs_20_25=auc,
                                     exact_p=p, n_labelings=n),
                per_series_refit_rms=refit)


def main():
    runs = {"primary": series(), "sens_40C_text_bound": series(text40=True), "sens_digitisation_A": series("A"),
            "sens_digitisation_B": series("B"), "sens_day0_kept": series(drop_day0=False)}
    res = dict(protocol="protocol_P1b_shared.json", note="POST HOC with respect to the data; rules fixed in the protocol.")
    for name, S in runs.items():
        res[name] = analyse(S)
        (OUT / "p1b_shared.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
        r = res[name]
        print(name, "B=%.3f" % r["benchmark_B_loto_20_25"], {T: round(v, 3) for T, v in r["forecast_rms"].items()},
              r["decision"], "fails:", r["mechanism_fails_at_high_T"], flush=True)


if __name__ == "__main__":
    main()
