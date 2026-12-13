"""Diagnostic metrics sweep over every saved synthetic Ea-recovery row (fits nothing). AI-written (Claude), 2026-12-13.
Synthetic only; complements evaluation/scoreboard.py (accuracy/coverage) with diagnostics meant to show *why* a model
fails: interval shape, where the truth falls inside the interval, prior pull, which series' perturbation drives the
error, random-effect recovery and shrinkage, f0 and sigma recovery, new-lot peak-time errors, adaptivity of width,
and paired model-vs-model comparisons on identical datasets (sign tests).

Inputs: results/evaluation/time_re_recovery.jsonl and timing_noise_recovery.jsonl (frozen, scale perturbation,
same datasets as time_re rows with kind scale / Ea 59 and the same rep).
Outputs: results/evaluation/metrics_sweep.json, metrics_sweep.csv (one row per scenario), and a printed digest.
Usage:  python -I evaluation/metrics_sweep.py
"""
import csv, json, math, os, sys
from itertools import combinations
ARM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ARM)
import momotaro  # noqa: F401,E402
import numpy as np  # noqa: E402
from scipy.special import expit, logit  # noqa: E402
from scipy.stats import binomtest, spearmanr  # noqa: E402

RES = os.path.join(ARM, "results", "evaluation")
F0_TRUE, SIG_TRUE = 0.24, 0.15


def iscore(lo, hi, x, a=0.05):
    return (hi - lo) + (2 / a) * max(lo - x, 0) + (2 / a) * max(x - hi, 0)


def load():
    rows, seen = [], set()
    for l in open(os.path.join(RES, "time_re_recovery.jsonl")):
        if l.strip():
            r = json.loads(l)
            if "ea" in r and (r["scenario"], r["rep"]) not in seen:  # first result per (scenario, rep)
                seen.add((r["scenario"], r["rep"])); rows.append(r)
    for l in open(os.path.join(RES, "timing_noise_recovery.jsonl")):
        if l.strip():
            r = json.loads(l)
            if "ea" in r:
                rows.append({"scenario": f"scale|{r['s_time']}|59.0|frozen", "kind": "scale", "s": r["s_time"],
                             "truth": 59.0, "model": "frozen", "rep": r["rep"], "ea": r["ea"], "lo": r["lo"],
                             "hi": r["hi"], "covers": r["covers"], "cut_hi": r["cut_hi"], "cut_lo": False,
                             "sigma_hat": r["sigma_hat"], "success": r["success"], "src": "timing_noise"})
    # one row per (scenario, rep): keep the first
    seen, out = set(), []
    for r in rows:
        k = (r["scenario"], r["rep"])
        if k not in seen:
            seen.add(k); out.append(r)
    return out


def fnum(x):
    return None if x is None or (isinstance(x, float) and not math.isfinite(x)) else float(x)


def scenario_metrics(rs):
    tr = rs[0]["truth"]; e = np.array([r["ea"] - tr for r in rs]); n = len(rs)
    lo = np.array([r["lo"] for r in rs]); hi = np.array([r["hi"] for r in rs]); w = hi - lo
    d = {"n": n, "truth": tr, "kind": rs[0]["kind"], "s": rs[0]["s"], "model": rs[0]["model"]}
    d["coverage"] = int(sum(r["covers"] for r in rs))
    d["miss_low_interval"] = int(np.sum(hi < tr))   # interval entirely below the truth (estimate too low)
    d["miss_high_interval"] = int(np.sum(lo > tr))
    u = (tr - lo) / w; d["truth_pos_mean"] = fnum(np.mean(u)); d["truth_pos_sd"] = fnum(np.std(u, ddof=1))
    d["cut_hi"] = int(sum(bool(r.get("cut_hi")) for r in rs)); d["cut_lo"] = int(sum(bool(r.get("cut_lo")) for r in rs))
    d["not_converged"] = int(sum(not r["success"] for r in rs))
    d["median_width"] = fnum(np.median(w))
    d["spearman_abs_err_vs_width"] = fnum(spearmanr(np.abs(e), w)[0]) if n >= 4 else None
    if all("prof_min" in r for r in rs):
        pm = np.array([r["prof_min"] for r in rs])
        d["prior_pull_median"] = fnum(np.median(np.array([r["ea"] for r in rs]) - pm))
        up = hi - pm; dn = pm - lo
        ok = dn > 1e-6
        d["asym_median"] = fnum(np.median(up[ok] / dn[ok])) if ok.any() else None
        d["bias_prior_free"] = fnum(np.mean(pm - tr))
    d["bias"] = fnum(np.mean(e)); d["median_err"] = fnum(np.median(e)); d["sd"] = fnum(np.std(e, ddof=1))
    d["mean_IS"] = fnum(np.mean([iscore(a, b, tr) for a, b in zip(lo, hi)]))
    d["median_IS"] = fnum(np.median([iscore(a, b, tr) for a, b in zip(lo, hi)]))
    d["sigma_ratio_median"] = fnum(np.median([r["sigma_hat"] for r in rs]) / SIG_TRUE)
    if all("f0_A3" in r for r in rs):
        f = np.array([r["f0_A3"] for r in rs])
        d["f0_A3_logit_err_median"] = fnum(np.median(logit(f) - logit(F0_TRUE)))
        d["corr_err_f0_A3"] = fnum(np.corrcoef(logit(f), e)[0, 1]) if np.std(f) > 0 and n > 2 else None
    for T in (15, 20, 25):
        pe = np.array([r.get(f"peak_err_{T}", np.nan) for r in rs], float)
        if np.isfinite(pe).any():
            d[f"peak_err_{T}_median"] = fnum(np.nanmedian(pe)); d[f"peak_err_{T}_median_abs"] = fnum(np.nanmedian(np.abs(pe)))
            d[f"peak_err_{T}_n_nan"] = int(np.sum(~np.isfinite(pe)))
    # which series' perturbation drives the Ea error
    if rs[0]["s"] > 0 and all("pert" in r for r in rs) and n > 3:
        ids = list(rs[0]["pert"])
        cs = {i: fnum(np.corrcoef([r["pert"][i] for r in rs], e)[0, 1]) for i in ids}
        d["err_vs_pert_corr"] = cs
        top = max(cs, key=lambda k: abs(cs[k]) if cs[k] is not None else -1); d["err_driver"] = top
        d["err_driver_corr"] = cs[top]
    # random-effect recovery
    lot_keys = any(k.startswith("lot:") for r in rs for k in (r.get("lt_hat") or {}))
    if all(r.get("lt_hat") for r in rs) and rs[0]["s"] > 0 and all("pert" in r for r in rs) and not lot_keys:
        a = np.array([r["pert"][k] for r in rs for k in r["lt_hat"]]); b = np.array([v for r in rs for v in r["lt_hat"].values()])
        d["lt_vs_pert_corr"] = fnum(np.corrcoef(a, b)[0, 1]); d["lt_vs_pert_slope"] = fnum(np.polyfit(a, b, 1)[0])
        d["lt_hat_sd"] = fnum(np.std(b, ddof=1))
    elif all(r.get("lt_hat") for r in rs):
        d["lt_hat_sd"] = fnum(np.std([v for r in rs for v in r["lt_hat"].values()], ddof=1))
    if all(r.get("mf_hat") for r in rs):
        b = np.array([v for r in rs for v in r["mf_hat"].values()]); d["mf_hat_sd"] = fnum(np.std(b, ddof=1))
        if rs[0]["s"] > 0 and all("pert" in r for r in rs):
            a = np.array([r["pert"][k] for r in rs for k in r["mf_hat"]])
            d["mf_vs_pert_corr"] = fnum(np.corrcoef(a, b)[0, 1]); d["mf_vs_pert_slope"] = fnum(np.polyfit(a, b, 1)[0])
    # lag random effect (12-13 amendment row): recovery, clip at t = 0 active (sh < 0 on a series sampled at t = 0;
    # every development series is), and sh-lt correlation (flag above 0.9)
    if all(r.get("sh_hat") for r in rs):
        sh = np.array([v for r in rs for v in r["sh_hat"].values()])
        d["sh_hat_sd"] = fnum(np.std(sh, ddof=1)); d["sh_clip_active_share"] = fnum(np.mean(sh < 0))
        if rs[0]["s"] > 0 and all("pert" in r for r in rs):
            a_ = np.array([r["pert"][k] for r in rs for k in r["sh_hat"]])
            d["sh_vs_pert_corr"] = fnum(np.corrcoef(a_, sh)[0, 1]); d["sh_vs_pert_slope"] = fnum(np.polyfit(a_, sh, 1)[0])
        if all(r.get("lt_hat") for r in rs):
            lt = np.array([r["lt_hat"][k] for r in rs for k in r["sh_hat"]])
            d["sh_lt_corr"] = fnum(np.corrcoef(sh, lt)[0, 1]); d["sh_lt_corr_flag"] = bool(abs(d["sh_lt_corr"]) > 0.9)
    return d


def paired(rows):
    """Sign tests between models on identical datasets (same kind, s, truth, rep)."""
    out = []
    groups = {}
    for r in rows:
        groups.setdefault((r["kind"], r["s"], r["truth"]), {}).setdefault(r["model"], {})[r["rep"]] = r
    for g, by_m in sorted(groups.items()):
        for m1, m2 in combinations(sorted(by_m), 2):
            reps = sorted(set(by_m[m1]) & set(by_m[m2]))
            if len(reps) < 4:
                continue
            tr = g[2]
            def cmp(f):
                a = np.array([f(by_m[m1][k]) for k in reps]); b = np.array([f(by_m[m2][k]) for k in reps])
                wins = int(np.sum(a < b)); losses = int(np.sum(a > b)); nn = wins + losses
                p = binomtest(wins, nn).pvalue if nn else float("nan")
                return wins, losses, float(p), float(np.median(a - b))
            ae = cmp(lambda r: abs(r["ea"] - tr)); isc = cmp(lambda r: iscore(r["lo"], r["hi"], tr))
            out.append({"kind": g[0], "s": g[1], "truth": tr, "a": m1, "b": m2, "n": len(reps),
                        "abs_err_a_better": ae[0], "abs_err_b_better": ae[1], "abs_err_p": ae[2], "abs_err_median_diff": ae[3],
                        "IS_a_better": isc[0], "IS_b_better": isc[1], "IS_p": isc[2], "IS_median_diff": isc[3]})
    return out


def main():
    rows = load()
    scen = {}
    for r in rows:
        scen.setdefault(r["scenario"], []).append(r)
    table = {k: scenario_metrics(v) for k, v in scen.items()}
    pr = paired(rows)
    json.dump({"note": "synthetic only; diagnostics; see docstring", "scenarios": table, "paired": pr},
              open(os.path.join(RES, "metrics_sweep.json"), "w"), indent=1)
    keys = sorted({k for d in table.values() for k, v in d.items() if not isinstance(v, dict)})
    with open(os.path.join(RES, "metrics_sweep.csv"), "w", newline="") as fh:
        wr = csv.writer(fh); wr.writerow(["scenario"] + keys)
        for s, d in table.items():
            wr.writerow([s] + [d.get(k) for k in keys])
    for s, d in table.items():
        print(s, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in d.items()
                  if k in ("n", "coverage", "miss_low_interval", "miss_high_interval", "truth_pos_mean", "asym_median",
                           "prior_pull_median", "bias_prior_free", "spearman_abs_err_vs_width", "err_driver",
                           "err_driver_corr", "lt_vs_pert_corr", "lt_vs_pert_slope", "mf_vs_pert_corr",
                           "f0_A3_logit_err_median", "sigma_ratio_median", "peak_err_15_median", "cut_hi",
                           "sh_vs_pert_corr", "sh_vs_pert_slope", "sh_clip_active_share", "sh_lt_corr")})
    print("paired comparisons (a better / b better; p):")
    for p in pr:
        print(f"  {p['kind']}|{p['s']}|{p['truth']} {p['a']} vs {p['b']} n={p['n']}: |err| {p['abs_err_a_better']}/{p['abs_err_b_better']} p={p['abs_err_p']:.3f}; IS {p['IS_a_better']}/{p['IS_b_better']} p={p['IS_p']:.3f}")


if __name__ == "__main__":
    main()
