"""One scoreboard for every synthetic Ea-recovery scenario (frozen and timing random effect).

Synthetic only; reads existing result rows, fits nothing.  Writes
results/evaluation/scoreboard_synthetic.csv and .json with, per scenario:
n, bias, median error, SD, RMSE, MAD, max |error|, coverage with Wilson 95 %, misses above/below the truth,
median width, mean and median Gneiting-Raftery interval score (alpha 0.05; the mean is driven by a few large
misses, so read both), prior-free errors from the profile minimiser, and a flag for cells still running, SD of the standardised error, median sigma-hat.

Usage:  python -I evaluation/scoreboard.py
"""
import csv
import json
import math
import os
import sys

ARM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ARM)
import momotaro  # noqa: F401,E402
import numpy as np  # noqa: E402

RES = os.path.join(ARM, "results", "evaluation")


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def iscore(lo, hi, x, a=0.05):
    return (hi - lo) + (2 / a) * max(lo - x, 0) + (2 / a) * max(x - hi, 0)


def planned(model, truth):
    """Replicates planned per scenario (eval_timing_noise / eval_time_re batches); used to flag incomplete cells."""
    if model in ("re30", "mf05", "both", "re05", "re20", "sh20", "lsh", "lot30") or truth in (35.0, 90.0):
        return 8
    return 12


def metrics(rows, truth):
    rows = [r for r in rows if r.get("success") and r.get("lo") is not None]
    if not rows:
        return None
    e = np.array([r["ea"] - truth for r in rows])
    hw = np.array([(r["hi"] - r["lo"]) / 3.92 for r in rows])
    cov = int(sum(bool(r["covers"]) for r in rows)); n = len(rows)
    lo95, hi95 = wilson(cov, n)
    sig = [r["sigma_hat"] for r in rows if r.get("sigma_hat") is not None]
    # Prior-free estimate: the profile minimiser with the Ea prior removed (the same fit the interval comes from).
    # The point estimate r["ea"] keeps the Ea ~ N(59, 20) prior, which flatters truth 59 and pulls truth 90 down
    # (independent code review 2026-12-12). Both are reported; sd_z_pf uses the prior-free error.
    pm = np.array([r["prof_min"] - truth for r in rows if r.get("prof_min") is not None])
    hw_pm = np.array([(r["hi"] - r["lo"]) / 3.92 for r in rows if r.get("prof_min") is not None])
    nan = float("nan")
    return {
        "n": n, "bias": float(e.mean()), "median_err": float(np.median(e)),
        "sd": float(e.std(ddof=1)) if n > 1 else nan, "rmse": float(np.sqrt(np.mean(e ** 2))),
        "mad_about_median": float(np.median(np.abs(e - np.median(e)))), "max_abs_err": float(np.abs(e).max()),
        "n_prior_free": int(pm.size),
        "bias_prior_free": float(pm.mean()) if pm.size else nan,
        "median_err_prior_free": float(np.median(pm)) if pm.size else nan,
        "sd_prior_free": float(pm.std(ddof=1)) if pm.size > 1 else nan,
        "rmse_prior_free": float(np.sqrt(np.mean(pm ** 2))) if pm.size else nan,
        "coverage": cov, "coverage_rate": cov / n, "wilson_lo": lo95, "wilson_hi": hi95,
        "misses_above": int(sum((not r["covers"]) and r["lo"] > truth for r in rows)),
        "misses_below": int(sum((not r["covers"]) and r["hi"] < truth for r in rows)),
        "median_width": float(np.median([r["hi"] - r["lo"] for r in rows])),
        "mean_interval_score": float(np.mean([iscore(r["lo"], r["hi"], truth) for r in rows])),
        "median_interval_score": float(np.median([iscore(r["lo"], r["hi"], truth) for r in rows])),
        "sd_z": float(np.std(e / hw, ddof=1)) if n > 1 else nan,
        "sd_z_prior_free": float(np.std(pm / hw_pm, ddof=1)) if pm.size > 1 else nan,
        "median_sigma_hat": float(np.median(sig)) if sig else nan,
    }


def main():
    out = []
    # frozen model, timing scale noise at Ea 59 (eval_timing_noise.py)
    tn = [json.loads(l) for l in open(os.path.join(RES, "timing_noise_recovery.jsonl"), encoding="utf-8") if l.strip()]
    for s in sorted({r["s_time"] for r in tn}):
        m = metrics([r for r in tn if r["s_time"] == s], 59.0)
        if m:
            out.append({"source": "timing_noise", "kind": "scale", "s": s, "truth": 59.0, "model": "frozen",
                        "complete": m["n"] >= 12, **m})
    # random-effect study (eval_time_re.py)
    tr, keep = [json.loads(l) for l in open(os.path.join(RES, "time_re_recovery.jsonl"), encoding="utf-8") if l.strip()], {}
    for r in tr:  # one row per (scenario, rep): first with a result, else first error (12-13)
        k = (r["scenario"], r["rep"])
        if k not in keep or ("ea" not in keep[k] and "ea" in r):
            keep[k] = r
    tr = list(keep.values())
    for sc in sorted({r["scenario"] for r in tr}):
        kind, s, truth, model = sc.split("|")
        m = metrics([r for r in tr if r["scenario"] == sc], float(truth))
        if m:
            out.append({"source": "time_re", "kind": kind, "s": float(s), "truth": float(truth), "model": model,
                        "complete": m["n"] >= planned(model, float(truth)), **m})
    keys = list(out[0].keys())
    with open(os.path.join(RES, "scoreboard_synthetic.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys); w.writeheader()
        for r in out:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    with open(os.path.join(RES, "scoreboard_synthetic.json"), "w", encoding="utf-8") as fh:
        json.dump({"note": "synthetic recovery only; no Momotaro data; alpha 0.05 interval score", "rows": out}, fh, indent=1)
    for r in out:
        print(f"{r['kind']:6s} s={r['s']:<4} Ea={r['truth']:<4} {r['model']:6s} n={r['n']:2d} bias {r['bias']:+6.1f} "
              f"sd {r['sd']:5.1f} rmse {r['rmse']:5.1f} cov {r['coverage']}/{r['n']} "
              f"({r['wilson_lo']:.2f}-{r['wilson_hi']:.2f}) width {r['median_width']:5.1f} IS {r['mean_interval_score']:6.1f} medIS {r['median_interval_score']:6.1f} "
              f"sd_z {r['sd_z']:.2f} | prior-free bias {r['bias_prior_free']:+6.1f} rmse {r['rmse_prior_free']:5.1f} "
              f"n_pf {r['n_prior_free']}{'' if r['complete'] else '  INCOMPLETE'}")


if __name__ == "__main__":
    main()
