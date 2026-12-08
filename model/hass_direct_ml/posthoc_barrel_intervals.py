"""POST HOC (7 Dec 2026), gap 8 of reports/Hass ML research grade review.md: replace Study 3m's reading-pooled
'CV conformal' intervals by BARREL-LEVEL leave-one-barrel-out bands, using only numbers already saved in
results_study3m/fold_XX.npz (no refitting).

For held-out barrel h, the 9 nested residual vectors (one per calibration barrel g, each from a fit without h and g)
are reduced to ONE score per barrel, s_g = max_i |residual_{g,i}| (the barrel's worst reading). The 90% band is
point_h +/- the ceil(0.9 * (9 + 1)) = 9th smallest s_g (the largest), so it is meant to contain the WHOLE held-out curve.
This treats the barrel, not the reading, as the exchangeable unit. It is a jackknife-style construction (no '+'
because the inner models were not evaluated at the held-out barrel), so NO finite-sample guarantee is claimed; even an
exact split-conformal guarantee with 9 groups would leave the realised coverage spread like Beta(9, 1) (SD about 0.09).
Reports, for F4 (GP), F5m (shared mass-balance refit) and F6m (published parameters): curve-level coverage (barrels
fully inside), reading-level coverage, mean width, 90% interval score, and the barrel-paired F5m - F4 comparison with
TOST bounds. AI-written (Claude).   python posthoc_barrel_intervals.py -> results_equivalence/barrel_intervals.json
"""
from __future__ import annotations

import json

import numpy as np
from scipy import stats

import barrels as B
import p0_scorecard as P
import posthoc_equivalence as E

HERE = B.HERE
NB = len(B.BARRELS)
A = 0.1


def split(res, lengths):
    out, i = [], 0
    for n in lengths:
        out.append(res[i:i + n])
        i += n
    assert i == len(res), (i, len(res))
    return out


def main():
    bars = B.load()
    rows = {k: [] for k in ("F4", "F5m", "F6m")}
    for h in range(NB):
        z = np.load(HERE / "results_study3m" / f"fold_{h:02d}.npz")
        y = z["y"]
        train = [i for i in range(NB) if i != h]
        lengths = [len(bars[i]["days"]) for i in train]
        for key, pt, res in (("F4", z["gp_m"], z["res4"]), ("F5m", z["refit_pt"], z["res5"]), ("F6m", z["pub_pt"], z["res6"])):
            s = np.array([np.max(r) for r in split(res, lengths)])
            setter = B.BARRELS[train[int(np.argmax(s))]]
            k = int(np.ceil((1 - A) * (len(s) + 1)))
            q = float(np.sort(s)[k - 1]) if k <= len(s) else np.inf
            lo, hi = pt - q, pt + q
            rows[key].append(dict(barrel=B.BARRELS[h], q=q, band_set_by=setter, curve_inside=bool(np.all((y >= lo) & (y <= hi))),
                                  reading_cov=float(np.mean((y >= lo) & (y <= hi))), width=float(2 * q),
                                  is90=float(np.mean(P.interval_score(lo, hi, y, A)))))
    sc3m = json.loads((HERE / "results_study3m/scorecard.json").read_text(encoding="utf-8"))["forecasters"]
    old = {"F4": "F4_gp_cvconformal", "F5m": "F5m_refit_cvconformal", "F6m": "F6m_published_cvconformal"}
    summary = {}
    for key, rs in rows.items():
        summary[key] = dict(curve_coverage=float(np.mean([r["curve_inside"] for r in rs])),
                            curves_inside=int(sum(r["curve_inside"] for r in rs)),
                            reading_coverage_mean_of_barrels=float(np.mean([r["reading_cov"] for r in rs])),
                            mean_width=float(np.mean([r["width"] for r in rs])),
                            is90_barrel_mean=float(np.mean([r["is90"] for r in rs])),
                            old_reading_pooled_is90=sc3m[old[key]]["interval_score_90"],
                            old_reading_pooled_coverage90=sc3m[old[key]]["coverage_90"], per_barrel=rs)
    comps = {}
    for a, b in (("F5m", "F4"), ("F6m", "F4")):
        d = np.array([ra["is90"] - rb["is90"] for ra, rb in zip(rows[a], rows[b])])
        c = E.analyse(d, summary[b]["is90_barrel_mean"])
        setters = sorted({r["band_set_by"] for r in rows[a] + rows[b]})
        c["label"] = "NOT INTERPRETABLE (fold dependence)"
        c["why_not_interpretable"] = (f"The band half-width in every fold is the worst reading of one calibration barrel "
                                      f"({', '.join(setters)}); folds share 8 of 9 calibration barrels, so the 10 per-barrel "
                                      "differences are not independent and the t/TOST intervals above are far too narrow. "
                                      "The difference mostly reflects one or two barrels' worst readings.")
        comps[f"{a} - {b}"] = c
    res = dict(note=("POST HOC re-scoring of saved Study 3m nested residuals with barrel-level 90% bands "
                     "(barrel = exchangeable unit; jackknife-style; no finite-sample guarantee claimed). "
                     "Coverage here is CURVE-level (all readings of a barrel inside)."),
               warning=("Do not read the comparisons as results: see why_not_interpretable. Chosen after seeing the "
                        "data (post hoc scoring rule), so any apparent win is also a forking-path result."),
               alpha=A, n_calibration_barrels=NB - 1, forecasters=summary, comparisons=comps)
    out = HERE / "results_equivalence"
    out.mkdir(exist_ok=True)
    (out / "barrel_intervals.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    for k, v in summary.items():
        print(f"{k}: curves inside {v['curves_inside']}/10, reading cov {v['reading_coverage_mean_of_barrels']:.2f}, "
              f"width {v['mean_width']:.2f}, IS90 {v['is90_barrel_mean']:.2f} (old pooled {v['old_reading_pooled_is90']:.2f}, "
              f"old cov {v['old_reading_pooled_coverage90']:.2f})")
    for k, v in comps.items():
        print(f"{k}: diff {v['mean_diff']:+.2f}, TOST 90% CI [{v['tost_ci90'][0]:+.2f}, {v['tost_ci90'][1]:+.2f}], "
              f"margin {100 * v['margin_as_fraction_of_comparator']:.0f}%, {v['label']}")


if __name__ == "__main__":
    main()
