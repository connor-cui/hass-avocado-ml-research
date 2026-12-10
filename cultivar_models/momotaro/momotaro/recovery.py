"""Synthetic recovery of Ea_clim (E1 criterion 4, frozen protocol section 7). AI-written (Claude), 2026-12-10.

Truths Ea_clim = 35, 59, 90 kJ/mol; all other parameters at the primary fit's values; 50 replicates per truth at the
real design (development time points, weights and sd_dig); noise on log(y + 0.1) with SD sqrt(sigma^2 + sd_dig^2);
seed 20261208 (replicate streams: SeedSequence(20261208) spawned per truth index and replicate). Each replicate:
posterior mode with 4 starts (the primary mode plus 3 jittered), Laplace Hessian check, and for the first 20
replicates the Ea-prior-free profile interval. Rule: bias = median(estimate / truth) within 0.80-1.25 at every truth;
coverage >= 17 of the first 20 at every truth; a replicate whose optimiser fails or whose Hessian is not positive
definite does not cover and is left out of the median; more than 5 failures of 50 at any truth fails criterion 4.
"""
from __future__ import annotations

import copy
import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from . import fit as FT
from .data import C_LOG

TRUTHS = (35.0, 59.0, 90.0)
N_REP, N_COVER = 50, 20
SEED = 20261208


def simulate(series, params, spec, ea_true, rng):
    p = dict(params)
    p["ea"] = ea_true
    sig = np.exp(p["log_sigma"])
    pred = FT.predict_all(p, series, spec)
    out = copy.deepcopy(series)
    for s in out:
        # noise is added on the log(y + 0.1) scale the likelihood uses, and z is kept as drawn: clipping y at 0
        # (as a first draft did) distorts near-zero lag-phase points, which carry the temperature information
        z = np.log(pred[s["id"]] + C_LOG) + rng.normal(0, np.sqrt(sig ** 2 + s["sd_dig"] ** 2))
        s["z"] = z
        s["y"] = np.exp(z) - C_LOG          # may be slightly negative; only z enters the likelihood
    return out


def replicate(args):
    series, params, spec, ti, rep = args
    ea_true = TRUTHS[ti]
    rng = np.random.default_rng(np.random.SeedSequence(SEED).spawn(len(TRUTHS))[ti].spawn(N_REP)[rep])
    ser = simulate(series, params, spec, ea_true, rng)
    centre = {k: v for k, v in params.items()}
    row = {"truth": ea_true, "rep": rep}
    try:
        r = FT.fit(ser, spec, n_starts=4, seed=SEED + 1000 * ti + rep, centre=centre)
        sd, pd_ok = FT.laplace_sd(r, ser, spec)
        row.update(ea_mode=r["params"]["ea"], success=r["success"], laplace_sd=sd, hessian_pd=pd_ok,
                   at_bound=any(r["at_bound"].values()))
        if rep < N_COVER:
            lo, hi, xhat, clo, chi = FT.profile_interval(ser, spec, "ea")
            row.update(prof_lo=lo, prof_hi=hi, prof_min=xhat, cut_lo=clo, cut_hi=chi,
                       covers=bool(lo <= ea_true <= hi) and r["success"] and pd_ok)
    except Exception as e:                       # a failed replicate counts as failed (protocol)
        row.update(success=False, hessian_pd=False, error=repr(e))
    return row


def summarise(rows):
    out = {}
    for ea in TRUTHS:
        rs = [r for r in rows if r["truth"] == ea]
        ok = [r for r in rs if r.get("success") and r.get("hessian_pd")]
        cov = [r for r in rs if r["rep"] < N_COVER]
        bias = float(np.median([r["ea_mode"] / ea for r in ok])) if ok else float("nan")
        n_cov = sum(bool(r.get("covers")) for r in cov)
        out[str(ea)] = {"n": len(rs), "failed": len(rs) - len(ok), "bias_median_ratio": bias,
                        "covered_of_first_20": n_cov,
                        "pass": bool(0.80 <= bias <= 1.25 and n_cov >= 17 and len(rs) - len(ok) <= 5)}
    out["criterion4_pass"] = all(v["pass"] for k, v in out.items() if k != "criterion4_pass")
    return out


def run(series, params, spec, workers=12, n_rep=N_REP, out_jsonl=None):
    jobs = [(series, params, spec, ti, rep) for ti in range(len(TRUTHS)) for rep in range(n_rep)]
    rows = []
    with ProcessPoolExecutor(workers) as ex:
        for row in ex.map(replicate, jobs):
            rows.append(row)
            if out_jsonl is not None:
                with open(out_jsonl, "a", encoding="utf-8") as fh:
                    fh.write(json.dumps(row, default=float) + "\n")
    return rows, summarise(rows)
