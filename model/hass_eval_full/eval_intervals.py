"""Interval diagnostics for the storage contrasts (post hoc, development data only; all rows already scored).
AI-written (Claude), 13 Dec 2026.

For each source s, prediction intervals for s's contrasts (stored minus least-stored, log days) are built only from
OTHER sources' residuals (leave-one-source-out split-conformal, residual = observed - predicted contrast), for M0,
FIT-LOSO and E-AGE-LOSO; plus M0's own Monte Carlo interval and a BLIND interval (residual = observed contrast).
Reported: coverage at 50/80/90%, mean width, interval score (90%), source-weighted.
  python eval_intervals.py -> results/eval_intervals.json
"""
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    R = [r for r in csv.DictReader(open(HERE / "results" / "rows.csv", encoding="utf-8")) if r["is_ref"] == "False"]
    for r in R:
        r["obs"] = float(r["obs_contrast"])
    models = {"M0": "contrast_M0", "FIT-LOSO": "contrast_FIT-LOSO", "E-AGE-LOSO": "contrast_E-AGE-LOSO", "BLIND": "contrast_BLIND"}
    out = dict(label="POST HOC; development rows only; leave-one-source-out conformal intervals.")
    srcs = sorted({r["source"] for r in R})
    for m, col in models.items():
        res = {}
        for lvl in (0.5, 0.8, 0.9):
            cov_src, wid_src, is_src = defaultdict(list), defaultdict(list), defaultdict(list)
            for s in srcs:
                # weight other sources equally: per-source residual quantile pooling by resampling equal counts
                other = defaultdict(list)
                for r in R:
                    if r["source"] != s:
                        other[r["source"]].append(r["obs"] - float(r[col]))
                pool = np.concatenate([np.random.default_rng(1).choice(v, 50) for v in other.values()])
                lo, hi = np.quantile(pool, [(1 - lvl) / 2, 1 - (1 - lvl) / 2])
                for r in R:
                    if r["source"] != s:
                        continue
                    p = float(r[col]); a, b = p + lo, p + hi
                    cov_src[s].append(a <= r["obs"] <= b); wid_src[s].append(b - a)
                    al = 1 - lvl
                    is_src[s].append((b - a) + 2 / al * max(a - r["obs"], 0) + 2 / al * max(r["obs"] - b, 0))
            res[f"{int(lvl * 100)}"] = dict(
                coverage_rows=float(np.mean([v for x in cov_src.values() for v in x])),
                coverage_source_weighted=float(np.mean([np.mean(x) for x in cov_src.values()])),
                mean_width=float(np.mean([v for x in wid_src.values() for v in x])),
                interval_score_source_weighted=float(np.mean([np.mean(x) for x in is_src.values()])),
                sources_coverage_below_half=int(sum(np.mean(x) < 0.5 for x in cov_src.values())))
        out[m] = res
    # M0's own Monte Carlo interval on contrasts is not stored per contrast; report row-level centred coverage from eval_full
    ef = json.loads((HERE / "results" / "eval_full.json").read_text(encoding="utf-8"))["S"]["interval_M0"]
    out["M0_own_MC_interval_centred_rows"] = {k: ef[k] for k in ("coverage_50", "coverage_80", "coverage_90", "mean_width_90", "interval_score_90")}
    (HERE / "results" / "eval_intervals.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for m in models:
        print(m, {k: {a: round(b, 3) if isinstance(b, float) else b for a, b in v.items()} for k, v in out[m].items()})
    print("M0 own MC", out["M0_own_MC_interval_centred_rows"])


if __name__ == "__main__":
    main()
