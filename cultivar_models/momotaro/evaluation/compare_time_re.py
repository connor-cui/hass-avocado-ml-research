"""Paired comparison: frozen model vs per-series timing random effect (tau 0.1).

Synthetic only.  The scale-perturbation scenarios at Ea 59 in eval_time_re.py use
the same random streams as eval_timing_noise.py, so rep k in each study is the
same simulated dataset.  This script pairs them and reports paired error and
interval-score differences.  It reads the two jsonl files; no fitting.

Usage:  python -I evaluation/compare_time_re.py
"""
import json
import math
import os
import sys

ARM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ARM)
import momotaro  # noqa: F401,E402  (sets up the arm's numpy path)
import numpy as np  # noqa: E402

RES = os.path.join(ARM, "results", "evaluation")
TRUTH = 59.0
ALPHA = 0.05


def load(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(l) for l in fh if l.strip()]


def iscore(lo, hi, x, a=ALPHA):
    return (hi - lo) + (2 / a) * max(lo - x, 0) + (2 / a) * max(x - hi, 0)


def sign_test_p(wins, losses):
    """Two-sided exact sign test (ties dropped)."""
    n = wins + losses
    if n == 0:
        return float("nan")
    k = min(wins, losses)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def main():
    frozen = load(os.path.join(RES, "timing_noise_recovery.jsonl"))
    re_rows = load(os.path.join(RES, "time_re_recovery.jsonl"))
    out = {"note": "synthetic only; paired by identical simulated dataset (same seed stream)",
           "truth_ea": TRUTH, "by_s": {}}
    for s in (0.0, 0.1, 0.2):
        fz = {r["rep"]: r for r in frozen if abs(r["s_time"] - s) < 1e-9 and r.get("success")}
        rr = {r["rep"]: r for r in re_rows
              if r["scenario"] == f"scale|{s}|59.0|re10" and r.get("success")}
        reps = sorted(set(fz) & set(rr))
        ef = np.array([fz[k]["ea"] - TRUTH for k in reps])
        er = np.array([rr[k]["ea"] - TRUTH for k in reps])
        isf = np.array([iscore(fz[k]["lo"], fz[k]["hi"], TRUTH) for k in reps])
        isr = np.array([iscore(rr[k]["lo"], rr[k]["hi"], TRUTH) for k in reps])
        wf = np.array([fz[k]["hi"] - fz[k]["lo"] for k in reps])
        wr = np.array([rr[k]["hi"] - rr[k]["lo"] for k in reps])
        d_abs = np.abs(er) - np.abs(ef)
        wins = int((d_abs < 0).sum())
        losses = int((d_abs > 0).sum())
        d_is = isr - isf
        out["by_s"][str(s)] = {
            "n_pairs": len(reps),
            "frozen": {"rmse": float(np.sqrt(np.mean(ef ** 2))), "sd": float(ef.std(ddof=1)),
                       "bias": float(ef.mean()), "max_abs_err": float(np.abs(ef).max()),
                       "coverage": int(sum(fz[k]["covers"] for k in reps)),
                       "median_width": float(np.median(wf)),
                       "mean_interval_score": float(isf.mean())},
            "re10": {"rmse": float(np.sqrt(np.mean(er ** 2))), "sd": float(er.std(ddof=1)),
                     "bias": float(er.mean()), "max_abs_err": float(np.abs(er).max()),
                     "coverage": int(sum(rr[k]["covers"] for k in reps)),
                     "median_width": float(np.median(wr)),
                     "mean_interval_score": float(isr.mean())},
            "paired_abs_err_diff_median": float(np.median(d_abs)),
            "re10_smaller_abs_err": wins, "re10_larger_abs_err": losses,
            "sign_test_p_abs_err": sign_test_p(wins, losses),
            "paired_interval_score_diff_mean": float(d_is.mean()),
            "re10_better_interval_score": int((d_is < 0).sum()),
            "sign_test_p_interval_score": sign_test_p(int((d_is < 0).sum()), int((d_is > 0).sum())),
            "width_ratio_median": float(np.median(wr / wf)),
            "corr_err_frozen_vs_re10": float(np.corrcoef(ef, er)[0, 1]),
        }
    # Misspecified perturbations (mech batch): frozen and re10 rows share seeds
    # within eval_time_re.py, so rep k is the same dataset for both models.
    out["mech"] = {}
    for kind_s in ("shift|1.0", "f0lot|0.3"):
        fz = {r["rep"]: r for r in re_rows if r["scenario"] == f"{kind_s}|59.0|frozen" and r.get("success")}
        rr = {r["rep"]: r for r in re_rows if r["scenario"] == f"{kind_s}|59.0|re10" and r.get("success")}
        reps = sorted(set(fz) & set(rr))
        if not reps:
            continue
        ef = np.array([fz[k]["ea"] - TRUTH for k in reps]); er = np.array([rr[k]["ea"] - TRUTH for k in reps])
        isf = np.array([iscore(fz[k]["lo"], fz[k]["hi"], TRUTH) for k in reps])
        isr = np.array([iscore(rr[k]["lo"], rr[k]["hi"], TRUTH) for k in reps])
        d_abs = np.abs(er) - np.abs(ef); d_is = isr - isf
        def blk(e, rows, isc):
            return {"rmse": float(np.sqrt(np.mean(e ** 2))), "sd": float(e.std(ddof=1)), "bias": float(e.mean()),
                    "median_err": float(np.median(e)), "max_abs_err": float(np.abs(e).max()),
                    "coverage": int(sum(rows[k]["covers"] for k in reps)),
                    "misses_above": int(sum((not rows[k]["covers"]) and rows[k]["lo"] > TRUTH for k in reps)),
                    "misses_below": int(sum((not rows[k]["covers"]) and rows[k]["hi"] < TRUTH for k in reps)),
                    "median_width": float(np.median([rows[k]["hi"] - rows[k]["lo"] for k in reps])),
                    "mean_interval_score": float(isc.mean())}
        out["mech"][kind_s] = {
            "n_pairs": len(reps), "frozen": blk(ef, fz, isf), "re10": blk(er, rr, isr),
            "re10_smaller_abs_err": int((d_abs < 0).sum()), "re10_larger_abs_err": int((d_abs > 0).sum()),
            "sign_test_p_abs_err": sign_test_p(int((d_abs < 0).sum()), int((d_abs > 0).sum())),
            "re10_better_interval_score": int((d_is < 0).sum()),
            "sign_test_p_interval_score": sign_test_p(int((d_is < 0).sum()), int((d_is > 0).sum())),
            "corr_err_frozen_vs_re10": float(np.corrcoef(ef, er)[0, 1]),
        }
    path = os.path.join(RES, "time_re_vs_frozen_core.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    for s, v in out["by_s"].items():
        print(s, json.dumps({k: (round(x, 3) if isinstance(x, float) else x)
                             for k, x in v.items() if not isinstance(x, dict)}))
        print("   frozen", {k: round(x, 2) for k, x in v["frozen"].items()})
        print("   re10  ", {k: round(x, 2) for k, x in v["re10"].items()})
    for ks, v in out.get("mech", {}).items():
        print(ks, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in v.items() if not isinstance(x, dict)})
        print("   frozen", {k: round(x, 2) for k, x in v["frozen"].items()})
        print("   re10  ", {k: round(x, 2) for k, x in v["re10"].items()})


if __name__ == "__main__":
    main()
