"""Add-on Blend (protocol_addon_blend.json, hashed before this ran): fixed equal-weight quantile averaging of the GP
forecaster F4 and the consistent mechanistic refit F5m from saved Study 3m folds. No refitting. AI-written (Claude).
  python addon_blend.py -> results_addon_blend/results.json
"""
from __future__ import annotations

import itertools
import json

import numpy as np
from scipy import stats

import barrels as B
import p0_scorecard as P

HERE = B.HERE
NB = len(B.BARRELS)
ALPHAS = [0.02, 0.05] + [round(0.1 * k, 1) for k in range(1, 10)]
MARGIN = 0.5


def wis(lo, hi, med, y):
    """Weighted interval score (Bracher et al. 2021) for one reading; lo/hi dicts keyed by alpha."""
    K = len(ALPHAS)
    s = 0.5 * abs(y - med) + sum(a / 2 * P.interval_score(lo[a], hi[a], y, a) for a in ALPHAS)
    return float(s / (K + 0.5))


def signflip_p(d, shift=0.0, alternative="less"):
    """Exact sign-flip p-value for H0: mean(d) = shift (one-sided 'less': evidence that mean(d) < shift)."""
    x = d - shift
    pats = np.array(list(itertools.product((-1, 1), repeat=len(x))))
    m = (pats * np.abs(x)).mean(1)
    obs = x.mean()
    return float(np.mean(m <= obs + 1e-12)) if alternative == "less" else float(np.mean(np.abs(m) >= abs(obs) - 1e-12))


def main():
    out = HERE / "results_addon_blend"
    out.mkdir(exist_ok=True)
    rows = []
    for h in range(NB):
        F = np.load(HERE / "results_study3m" / f"fold_{h:02d}.npz")
        y = F["y"]
        q4 = {a: P.conformal_q(F["res4"], a) for a in ALPHAS}
        q5 = {a: P.conformal_q(F["res5"], a) for a in ALPHAS}
        for i in range(len(y)):
            m4, m5 = float(F["gp_m"][i]), float(F["refit_pt"][i])
            comp = {}
            for name, (m, q) in {"F4": (m4, q4), "F5m": (m5, q5)}.items():
                comp[name] = ({a: m - q[a] for a in ALPHAS}, {a: m + q[a] for a in ALPHAS}, m)
            lo_b = {a: 0.5 * (comp["F4"][0][a] + comp["F5m"][0][a]) for a in ALPHAS}
            hi_b = {a: 0.5 * (comp["F4"][1][a] + comp["F5m"][1][a]) for a in ALPHAS}
            comp["blend"] = (lo_b, hi_b, 0.5 * (m4 + m5))
            r = dict(barrel=B.BARRELS[h], y=float(y[i]))
            for name, (lo, hi, med) in comp.items():
                r[f"{name}_is90"] = float(P.interval_score(lo[0.1], hi[0.1], y[i], 0.1))
                r[f"{name}_cov90"] = bool(lo[0.1] <= y[i] <= hi[0.1])
                r[f"{name}_wis"] = wis(lo, hi, med, y[i])
            rows.append(r)
    sc = json.loads((HERE / "results_study3m/scorecard.json").read_text(encoding="utf-8"))["forecasters"]
    rep = {k: float(np.mean([r[f"{k}_is90"] for r in rows])) for k in ("F4", "F5m")}
    ok = (abs(rep["F4"] - sc["F4_gp_cvconformal"]["interval_score_90"]) < 1e-6 * rep["F4"]
          and abs(rep["F5m"] - sc["F5m_refit_cvconformal"]["interval_score_90"]) < 1e-6 * rep["F5m"])
    res = dict(protocol="protocol_addon_blend.json", reproduction=dict(F4=rep["F4"], F5m=rep["F5m"], ok=bool(ok)))
    if not ok:
        (out / "results.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
        raise SystemExit("reproduction check failed: STOP (protocol)")
    per = {k: {b: float(np.mean([r[f"{k}_is90"] for r in rows if r["barrel"] == b])) for b in B.BARRELS}
           for k in ("F4", "F5m", "blend")}
    perw = {k: {b: float(np.mean([r[f"{k}_wis"] for r in rows if r["barrel"] == b])) for b in B.BARRELS}
            for k in ("F4", "F5m", "blend")}

    def compare(a, b, table):
        d = np.array([table[a][x] - table[b][x] for x in B.BARRELS])
        se = d.std(ddof=1) / np.sqrt(NB)
        up1 = float(d.mean() + stats.t.ppf(0.95, NB - 1) * se)
        lo2, up2 = float(d.mean() - stats.t.ppf(0.975, NB - 1) * se), float(d.mean() + stats.t.ppf(0.975, NB - 1) * se)
        return dict(mean_diff=float(d.mean()), one_sided95_upper=up1, t95=[lo2, up2],
                    non_inferior_margin_0p5=bool(up1 < MARGIN), superior=bool(up2 < 0),
                    signflip_p_noninferiority=signflip_p(d, MARGIN, "less"), signflip_p_equal=signflip_p(d, 0.0, "two"),
                    barrels_better=int((d < 0).sum()), per_barrel=d.round(4).tolist())
    res.update(
        barrel_mean_is90={k: float(np.mean(list(per[k].values()))) for k in per},
        reading_mean_is90={k: float(np.mean([r[f"{k}_is90"] for r in rows])) for k in ("F4", "F5m", "blend")},
        reading_cov90={k: float(np.mean([r[f"{k}_cov90"] for r in rows])) for k in ("F4", "F5m", "blend")},
        barrel_mean_wis={k: float(np.mean(list(perw[k].values()))) for k in perw},
        primary_blend_vs_F4_is90=compare("blend", "F4", per),
        secondary_blend_vs_F5m_is90=compare("blend", "F5m", per),
        secondary_blend_vs_F4_wis=compare("blend", "F4", perw),
        secondary_F5m_vs_F4_wis=compare("F5m", "F4", perw),
        caveat="Folds share 8 of 9 calibration barrels: barrel-level intervals are optimistic. Post hoc; exploratory.")
    (out / "results.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("reproduction", "barrel_mean_is90", "reading_cov90", "barrel_mean_wis")}, indent=1))
    p = res["primary_blend_vs_F4_is90"]
    print("PRIMARY blend - F4:", round(p["mean_diff"], 3), "one-sided upper", round(p["one_sided95_upper"], 3),
          "non-inferior:", p["non_inferior_margin_0p5"], "superior:", p["superior"], "barrels better", p["barrels_better"])


if __name__ == "__main__":
    main()
