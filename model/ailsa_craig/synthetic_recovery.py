"""Synthetic parameter recovery and observation-noise robustness on the screened set (2026-12-05).

AI-written code (Claude). Allowed uses of synthetic data under AGENTS.md: a labelled recovery study and a
labelled observation-noise robustness experiment. Neither result is evidence about tomatoes; they show what
the real design (10 series, 5 labs, these times and temperatures) can and cannot pin down.

  recovery   Truth = the full-data fit (qss_k15_lw_scr). Synthetic data at the exact real design:
             log(y + 0.1) = log(model + 0.1) + N(0, sigma_fit), y clipped at 0. Refit from 12 random starts
             (truth is NOT used as a start), sigma held at the true value. 12 replicates.
  noise_5 / noise_10
             The real measurements, each multiplied by 1 + N(0, 0.05) or N(0, 0.10) (the AugGuide method in
             synthetic_data/), refitted the same way with sigma re-estimated. 6 replicates each. Shows how
             stable the fitted parameters are to small measurement changes.
Output: results/ailsa_craig_fit/synthetic_recovery{suffix}_{replicates,summary}.csv

Version 2 (2026-12-06, research review "Ailsa Craig fixes after X4 rerun", mechanistic notes): `--v2` writes
synthetic_recovery{suffix}_v2_*.csv with (a) no clipping at 0 (log(y + 0.1) is defined for y > -0.1, so the
noise is not clipped; clipping lifted near-zero points by about sigma/sqrt(2 pi)),
(b) 24 replicates and 24 starts, and (c) one extra start AT the truth, recorded separately, so an optimiser
failure (truth start reaches a lower cost than the random starts) can be told apart from a real ridge.
LIMITATION (second critique, reviewer A, 2026-12-06): the synthetic noise is N(0, sigma_fit) only, while the fit's
likelihood uses sqrt(sigma^2 + sd_dig^2) with each real point's digitisation SD (median 0.036, max 1.555 log
units). Points with large sd_dig are therefore cleaner than the error model, so recovery is slightly optimistic
there. Kept for the v2 run in progress so code and outputs match; fix in a v3 if recovery is re-run.

Version 3 (2026-12-06): `--v3` is v2 with the noise matching the fit's error model, N(0, sqrt(sigma^2 + sd_dig^2))
per point (sd_dig = that real point's digitisation SD, kept with the series), and the recovery study only (the
noise_5 / noise_10 studies use the real data and are unchanged from v2). Outputs synthetic_recovery{suffix}_v3_*.
"""
from __future__ import annotations

import sys
sys.path.insert(0, r"D:\Connor's_Drive\Codex_Editing\.venv\Lib\site-packages")

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from model.ailsa_craig import fit_ac as F  # noqa: E402
from model.ailsa_craig import evaluate_ac as E  # noqa: E402

TAG = "qss_k15_lw" + F.RUN_SUFFIX
V3 = "--v3" in sys.argv
V2 = "--v2" in sys.argv or V3
N_REC, N_NOISE, STARTS, WORKERS = (24, 6, 24, 3) if V2 else (12, 6, 12, 3)
VSFX = F.RUN_SUFFIX + ("_v3" if V3 else "_v2" if V2 else "")
C = F.C_LOG


def make_problem(series, sigma, o):
    return F.Problem(series, sigma=sigma, fixed=o["fixed"], c0_mode=o["c0_mode"], free_ea=o["free_ea"],
                     ext=o.get("ext"), weighting=o.get("weighting", "series"))


def record(study, rep, prob, best, truth_f0=None):
    shared, f0, s = prob.unpack(np.asarray(best["x"]))
    row = {"Study": study, "Replicate": rep, "Cost": best["cost"], "Sigma": prob.sigma,
           **{k: shared[k] for k in ("Vmax", "kclim_ref", "Km_clim")}, **E.derived(shared)}
    if truth_f0 is not None:
        lg = lambda v: np.log(v / (1 - v))  # noqa: E731
        row["f0 logit RMSE vs truth"] = float(np.sqrt(np.mean((lg(f0) - lg(truth_f0)) ** 2)))
    return row


def main():
    meta = json.loads((F.OUT / f"fit_{TAG}.json").read_text())
    o, sig = meta["options"], meta["sigma"]
    real = F.load_series(F.DEV_SERIES)
    prob0 = make_problem(real, sig, o)
    x_true = np.array(json.loads((F.OUT / f"fit_{TAG}_best_x.json").read_text()))
    sh_t, f0_t, s_t = prob0.unpack(x_true)
    rows = [{"Study": "truth (full-data fit)", "Replicate": 0, "Cost": meta["cost"], "Sigma": sig,
             **{k: sh_t[k] for k in ("Vmax", "kclim_ref", "Km_clim")}, **E.derived(sh_t)}]
    out = F.OUT / f"synthetic_recovery{VSFX}_replicates.csv"
    rng = np.random.default_rng(20261205)
    for rep in range(N_REC):
        syn = []
        for i, ser in enumerate(real):
            m = prob0.predict(sh_t, f0_t[i], s_t[prob0.lab_idx[i]], ser)
            sd = np.sqrt(sig ** 2 + np.asarray(ser["sd_dig"]) ** 2) if V3 else sig
            y = np.exp(np.log(m + C) + rng.normal(0, 1, len(m)) * sd) - C
            syn.append({**ser, "y": y if V2 else np.clip(y, 0, None)})
        p = make_problem(syn, sig, o)
        best = F.multistart(p, STARTS, WORKERS, seed=7000 + rep)[0]
        row = record("recovery", rep, p, best, f0_t)
        if V2:
            tr = F._one_start((p, x_true, -1))
            row["Truth-start cost"] = tr["cost"]
            row["Random starts missed a lower optimum"] = bool(tr["cost"] < best["cost"] - 1e-6)
        rows.append(row)
        pd.DataFrame(rows).to_csv(out, index=False)
        print("recovery", rep, flush=True)
    for study, sd in (() if V3 else (("noise_5", 0.05), ("noise_10", 0.10))):
        for rep in range(N_NOISE):
            syn = [{**ser, "y": np.clip(ser["y"] * (1 + rng.normal(0, sd, len(ser["y"]))), 0, None)} for ser in real]
            p = make_problem(syn, 0.3, o)
            best = F.fit_until_sigma_converges(p, STARTS, WORKERS, seed=8000 + rep)[0][0]
            rows.append(record(study, rep, p, best, f0_t))
            pd.DataFrame(rows).to_csv(out, index=False)
            print(study, rep, flush=True)
    summarise(pd.DataFrame(rows))


def summarise(df):
    """Critique fix (2026-12-05, reviewer B): also report the mean log ratio and how many replicates land above
    the truth, so a one-sided bias is visible (the median and 'within 25 %' alone hide it)."""
    from scipy.stats import binomtest
    q = ["Vmax", "kclim_ref", "Km_clim", "kclim_25C", "Vmax_over_rho", "theta_25C"]
    t = df.iloc[0]
    summ = []
    for study, g in df.iloc[1:].groupby("Study"):
        for k in q:
            lr = np.log(g[k] / t[k])
            up = int((lr > 0).sum())
            summ.append({"Study": study, "Quantity": k, "Truth / real fit": t[k], "Median": g[k].median(),
                         "Median log ratio": lr.median(), "Mean log ratio": lr.mean(),
                         "Median ratio": float(np.exp(lr.median())), "SD of log ratio": lr.std(ddof=1),
                         "Replicates above truth": f"{up}/{len(g)}",
                         "Sign test p (two-sided)": binomtest(up, len(g)).pvalue,
                         "Within 25 % of truth": f"{int((lr.abs() < np.log(1.25)).sum())}/{len(g)}"})
    out = pd.DataFrame(summ)
    out.to_csv(F.OUT / f"synthetic_recovery{VSFX}_summary.csv", index=False)
    print(out.round(3).to_string(index=False))


if __name__ == "__main__":
    if "--summary-only" in sys.argv:
        summarise(pd.read_csv(F.OUT / f"synthetic_recovery{VSFX}_replicates.csv"))
    else:
        main()
