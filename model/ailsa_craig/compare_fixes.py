"""Fix study comparison: applies the decision rule of docs/ailsa_craig_fix_study_PLAN_20261213.md to every
finished variant in results/ailsa_craig_fixes/ and writes comparison.csv, per_lab.csv and comparison.md.

AI-written (Claude), 2026-12-13. Development data only.

Rule for a structural variant against base (same harness):
  (a) lower lab-mean cold log-RMSE AND lower pooled cold log-RMSE;
  (b) lower lab RMSE in >= 4 of 6 labs (34 % chance for a no-effect variant, so only read with a, c, d);
  (c) 90 % PIT coverage >= 0.717;
  (d) lower rise-phase log-RMSE.
Calibration variants (hier, conformal) are judged on coverage, CRPS and width only.

Conformal band: for held-out lab h, each other lab l gives one score, the largest |residual| / sigma over its
points (sigma = the fold sigma when l was held out). With 5 scores, using the largest gives a trajectory band with
nominal level 5/6 (83.3 %) if labs are exchangeable. The other labs' residuals come from folds that trained on h
(one-level nesting, a jackknife+-type scheme), so the finite-sample guarantee is weaker, about 1 - 2 alpha (4/6).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "ailsa_craig_fixes"
ORDER = ["base", "lag", "cap", "ea_prior", "hill", "hill_lag",
         "lag_seeded", "cap_seeded", "hill_seeded", "hill_lag_seeded"]
# "official_": cold start by the evaluate_ac v2 gap rule (fixes_cold_official.py; primary, matches plan rule a);
# "": the simpler stage-pooled cold start of fixes_lolo.py (secondary).
PREFIX = sys.argv[1] if len(sys.argv) > 1 else "official_"


def lab_rmse(d):
    s = d.groupby(["held", "series"])["res"].apply(lambda r: float(np.sqrt(np.mean(r ** 2))))
    return s.groupby(level=0).mean()


def conformal(d, sigma):
    d = d.assign(z=d["res"].abs() / d["held"].map(sigma))
    score = d.groupby("held")["z"].max()
    rows = []
    for h, g in d.groupby("held"):
        q = score.drop(h).max()
        rows.append({"held": h, "q": q, "cov_point": float(np.mean(g["z"] <= q)),
                     "cov_traj": float(g.groupby("series")["z"].max().le(q).mean()),
                     "n_series": int(g["series"].nunique()),
                     "n_series_covered": int(g.groupby("series")["z"].max().le(q).sum()),
                     "half_width_log": float(q * sigma[h])})
    return pd.DataFrame(rows)


def main():
    summ, pts = {}, {}
    for v in ORDER:
        f = OUT / f"summary_{PREFIX}{v}.json"
        if f.exists():
            summ[v] = json.loads(f.read_text(encoding="utf-8"))
            pts[v] = pd.read_csv(OUT / f"points_{PREFIX}{v}.csv")
    if "base" not in summ:
        raise SystemExit("base not finished yet")
    base_lab = lab_rmse(pts["base"])
    rows, per_lab, conf, paired = [], [], [], []
    for v, s in summ.items():
        lab = lab_rmse(pts[v])
        wins = int((lab < base_lab).sum())
        b = summ["base"]
        crit = {"a": s["lab_mean_cold_log_rmse"] < b["lab_mean_cold_log_rmse"]
                and s["pointwise_cold_log_rmse"] < b["pointwise_cold_log_rmse"],
                "b": wins >= 4, "c": s["cov90"] >= 0.717, "d": s["rise_log_rmse"] < b["rise_log_rmse"]}
        sigma = {f["held"]: f["sigma"] for f in s["folds"]}
        cf = conformal(pts[v], sigma)
        conf.append(cf.assign(variant=v))
        rows.append({"variant": v, "lab_mean": round(s["lab_mean_cold_log_rmse"], 3),
                     "pooled": round(s["pointwise_cold_log_rmse"], 3), "labs_won_vs_base": wins if v != "base" else "",
                     "crps": round(s["crps_mean"], 3), "cov90": round(s["cov90"], 3), "cov50": round(s["cov50"], 3),
                     "crps_hier": round(s["crps_hier"], 3), "cov90_hier": round(s["cov90_hier"], 3),
                     "conformal_cov_point": round(cf["cov_point"].mean(), 3),
                     "conformal_cov_traj_lab_mean": round(cf["cov_traj"].mean(), 3),
                     "conformal_series_covered": f"{cf['n_series_covered'].sum()}/{cf['n_series'].sum()}",
                     "conformal_labs_all_covered": f"{int((cf['cov_traj'] == 1).sum())}/{len(cf)}",
                     "conformal_half_width": round(cf["half_width_log"].mean(), 2),
                     "rise_rmse": round(s["rise_log_rmse"], 3), "low_bias": round(s["low_signal_bias"], 3),
                     "median_dw": round(s["median_dw"], 2),
                     # the least-squares cost is scaled by each fit's own sigma, so compare sigma (training log-RMS)
                     "train_sigma": round(float(np.mean([f["sigma"] for f in s["folds"]])), 3),
                     "passes_a_b_c_d": "" if v == "base" else "".join(k for k, ok in crit.items() if ok) or "none",
                     "status": ("superseded by the base-seeded rerun (unseeded fit missed the base basin)"
                                if v in ("lag", "cap", "hill", "hill_lag") and f"{v}_seeded" in summ else "primary"),
                     "shared_fold_median": json.dumps({k: float(np.median([f["shared"][k] for f in s["folds"]]))
                                                       for k in s["folds"][0]["shared"]
                                                       if k not in ("kdiff_ref",)}, default=float)})
        per_lab.append(lab.rename(v))
        if v != "base":
            dlt = (lab - base_lab).to_numpy()
            nz = dlt[dlt != 0]
            se = dlt.std(ddof=1) / np.sqrt(len(dlt))
            tq = stats.t.ppf(0.975, len(dlt) - 1)
            paired.append({"variant": v, "mean_diff": round(dlt.mean(), 4), "t95_lo": round(dlt.mean() - tq * se, 4),
                           "t95_hi": round(dlt.mean() + tq * se, 4), "labs_better": int((dlt < 0).sum()),
                           "labs_tied": int((dlt == 0).sum()),
                           "sign_p_two_sided_ties_dropped": round(stats.binomtest(int((nz < 0).sum()), len(nz), 0.5).pvalue, 3)
                           if len(nz) else 1.0, "max_harm": round(dlt.max(), 4), "max_gain": round(dlt.min(), 4)})
    comp = pd.DataFrame(rows)
    gains = -comp.loc[comp.status.eq("primary") & ~comp.variant.eq("base"), "lab_mean"].sub(comp.loc[0, "lab_mean"])
    comp.attrs["selection"] = {"best_gain": float(gains.max()), "range": float(gains.max() - gains.min()),
                               "sd": float(gains.std(ddof=1))}
    pd.DataFrame(paired).to_csv(OUT / f"{PREFIX}paired_vs_base.csv", index=False)
    comp.to_csv(OUT / f"{PREFIX}comparison.csv", index=False)
    pl = pd.concat(per_lab, axis=1).round(3)
    pl.to_csv(OUT / f"{PREFIX}per_lab.csv")
    pd.concat(conf).to_csv(OUT / f"{PREFIX}conformal_by_lab.csv", index=False)
    cols = [c for c in comp.columns if c != "shared_fold_median"]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(str(r[c]) for c in cols) + " |" for _, r in comp.iterrows()]
    pl_lines = ["| lab | " + " | ".join(pl.columns) + " |", "|" + "---|" * (len(pl.columns) + 1)]
    pl_lines += ["| " + str(i) + " | " + " | ".join(str(x) for x in r) + " |" for i, r in pl.iterrows()]
    (OUT / f"{PREFIX}comparison.md").write_text("\n".join(lines) + "\n\nPer-lab cold log-RMSE:\n\n" + "\n".join(pl_lines) + "\n",
                                       encoding="utf-8")
    print(comp[cols].to_string(index=False))
    print("selection adjustment (lab-mean gains of primary mean-curve variants):", comp.attrs["selection"])
    print(pd.DataFrame(paired).to_string(index=False))
    print(pl.to_string())


if __name__ == "__main__":
    main()
