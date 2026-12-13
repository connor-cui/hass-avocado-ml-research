"""Development-data evaluation harness for declared structural repairs of the Hass mechanism's storage response.
AI-written (Claude), 13 Dec 2026. Every row is development data that was already scored (database S blocks); results
are development evidence (cross-validated), never a test. Candidates and grids are declared in
repair_candidates_DECLARED.json before this script is run on them; the script refuses to run a candidate that is not
declared there, and records the declaration's sha256.

Scoring unit: within-block contrast, log(days from transfer to milestone) minus the block's least-stored condition,
compared with the observed contrast (obs_contrast in rows.csv). Milestone: firmness < 15 N (as frozen); a run that
never reaches it within 120 d counts as 120 d. Secondary: climacteric-peak rows scored with the efflux peak.
Per candidate: in-sample best grid point; leave-one-source-out (LOSO) error with the grid point chosen on the other
sources; nested LOSO over the whole declared set (inner LOSO picks candidate and grid point, outer source scores it).
Baselines on the same contrasts: BLIND (no storage effect), E-AGE-LOSO and FIT-LOSO (columns of rows.csv).
Numerics: gas absolute tolerance 1e-22 (frozen 2e-11) and gas floored at 0 in the right-hand side, for every
candidate including M0, because cold storage drives gas below the frozen tolerance.
Uncertainty: per-source paired differences, win count, exact sign-flip permutation test (primary; 2^13
flips), sign test, and a source-clustered bootstrap (reported but anti-conservative with 13 sources).
  python repair_harness.py [--workers N] -> results/repair_harness.json
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
import warnings
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.stats import binomtest

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import explore_fixes as X  # noqa: E402

M = X.M
DECL = HERE / "repair_candidates_DECLARED.json"
NEVER = 120.0
ATOL = np.array(M.STATE_ATOL, float); ATOL[0] = 1e-22          # gas can fall far below the frozen 2e-11 in cold storage


def rhs(z, r):
    z = list(z); z[0] = max(z[0], 0.0)
    return list(M.rhs(z, 0.0, X.CP[0], r))


def rates(TC, E=X.CE, p=X.CP, mult=(1.0, 1.0, 1.0, 1.0)):
    inv = 1 / M.REFERENCE_K - 1 / (TC + 273.15)
    return tuple(m * k * math.exp(e * inv / M.GAS_CONSTANT) for m, k, e in zip(mult, p[1:], E))


def cand_tb(theta):
    return theta["_Tb"]


def chill_dose(sT, sd, form, theta):
    """Storage memory variable (days); forms are declared in the JSON."""
    if sT is None or sd <= 0:
        return 0.0
    if form == "days":
        return sd
    if form == "chill_days":                     # degree-days below a base temperature, in days-at-10-degrees units
        return sd * max(theta.get("Tb", cand_tb(theta)) - sT, 0.0) / 10.0
    if form == "q10_days":                       # storage days in ripening-temperature-equivalent units (Q10 = 2)
        return sd * 2.0 ** ((sT - 20.0) / 10.0)
    raise ValueError(form)


def simulate(cond, cand, theta):
    sT, sd, rT = cond
    E = list(X.CE)
    if "Ea_diff" in theta:
        E[0] = theta["Ea_diff"]
    E = tuple(E)
    T0 = rT if sT is None else sT
    y = list(M.initial_state(rates(T0, E)[0]))
    if sT is not None and sd > 0:
        m = theta.get("m", 1.0)
        r1 = rates(sT, E, mult=(1.0, m, 1.0, 1.0))           # storage-only damping of the climacteric-switch rate
        a = theta.get("a", 0.0)
        q = cand.get("prime_q10", 1.0) ** ((sT - 10.0) / 10.0)
        clamp = bool(cand.get("clamp_storage"))
        def f(t, z):
            d = rhs(z, r1)
            if clamp:                                          # storage holds the ethylene loop at its initial state
                d[0] = d[1] = 0.0
            pr = a * q * z[3]                                  # ethylene-independent softening-enzyme priming
            d[2] += pr; d[3] -= pr
            return d
        sol = solve_ivp(f, (0, sd), y, method="LSODA", rtol=M.RTOL, atol=ATOL, max_step=0.5)
        y = list(sol.y[:, -1])
    mult = (1.0, 1.0, 1.0, 1.0)
    if "c" in theta:
        f = math.exp(theta["c"] * chill_dose(sT, sd, cand["dose"], {**theta, "_Tb": cand.get("Tb", 5.0)}) / 30.0)
        mult = (1.0, f, f, f)                     # ripening-switch and both enzyme activation rates after transfer
    r2 = rates(rT, E, mult=mult)
    sol = solve_ivp(lambda t, z: rhs(z, r2), (0, X.DAYS[-1]), y, method="LSODA", t_eval=X.DAYS,
                    rtol=M.RTOL, atol=ATOL, max_step=0.5)
    st = sol.y
    firm = float(X.DAYS[np.argmax(st[4] <= 15)]) if st[4][-1] <= 15 else NEVER
    if st[4][0] <= 15:
        firm = 0.02
    peak = float(X.DAYS[int(np.argmax(st[0] * r2[0]))])
    return firm, peak


def job(args):
    name, cand, theta, conds = args
    return name, json.dumps(theta, sort_keys=True), {str(c): simulate(c, cand, theta) for c in conds}


def grid(cand):
    keys = sorted(cand.get("grid", {}))
    return [dict(zip(keys, v)) for v in product(*(cand["grid"][k] for k in keys))] if keys else [{}]


def boot_diff(a, b, rng, n=10000):
    a, b = np.asarray(a), np.asarray(b)
    idx = rng.integers(0, len(a), (n, len(a)))
    d = (a[idx] - b[idx]).mean(axis=1)
    return [float(np.quantile(d, 0.025)), float(np.quantile(d, 0.975))]


def signflip_p(d):
    """Exact two-sided sign-flip permutation p for the mean of per-source paired differences."""
    d = np.asarray(d, float); n = len(d)
    signs = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1) * 2 - 1
    stats = np.abs((signs * d).mean(axis=1))
    return float(np.mean(stats >= abs(d.mean()) - 1e-12))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    decl_bytes = DECL.read_bytes()
    decl = json.loads(decl_bytes)
    cands = decl["candidates"]
    rows = list(csv.DictReader(open(HERE / "results" / "rows.csv", encoding="utf-8")))
    for r in rows:
        r["sT"] = None if r["sT"] in ("", "None") else float(r["sT"]); r["sd"] = float(r["sd"]); r["rT"] = float(r["rT"])
        r["y"] = float(r["y"]); r["is_ref"] = r["is_ref"] == "True"
    conds = sorted({(r["sT"], r["sd"], r["rT"]) for r in rows}, key=str)
    jobs = [(n, c, th, conds) for n, c in cands.items() for th in grid(c)]
    sims = defaultdict(dict)
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for i, (n, key, res) in enumerate(ex.map(job, jobs)):
            sims[n][key] = res
            if i % 10 == 0:
                print(f"{i + 1}/{len(jobs)} sims done", flush=True)
    blocks = defaultdict(list)
    for r in rows:
        blocks[r["block"]].append(r)
    srcs = sorted({r["source"] for r in rows})
    out = dict(label="DEVELOPMENT evidence only (all rows already scored); cross-validated; not a test.",
               declaration_sha256=hashlib.sha256(decl_bytes).hexdigest(), n_sources=len(srcs))
    rng = np.random.default_rng(20261213)
    for use_peak in (False, True):
        tag = "peak_matched" if use_peak else "firm15"
        contrasts = []                            # (source, obs, {model: pred}) for every non-reference row
        err = {}                                  # err[(cand, key)][source] -> list of abs errors
        for b, B in blocks.items():
            ref = next(r for r in B if r["is_ref"])
            for r in B:
                if r["is_ref"]:
                    continue
                contrasts.append((r["source"], b, r))
        for n in cands:
            for key, res in sims[n].items():
                e = defaultdict(list)
                for s, b, r in contrasts:
                    ref = next(x for x in blocks[b] if x["is_ref"])
                    def lg(x):
                        f, p = res[str((x["sT"], x["sd"], x["rT"]))]
                        v = p if (use_peak and x["fam"] == "climacteric_peak") else f
                        return math.log(max(v, X.FLOOR))
                    e[s].append(abs((r["y"] - ref["y"]) - (lg(r) - lg(ref))))
                err[(n, key)] = e
        base = {}
        for bname, col in (("BLIND", None), ("E-AGE-LOSO", "contrast_E-AGE-LOSO"), ("FIT-LOSO", "contrast_FIT-LOSO")):
            e = defaultdict(list)
            for s, b, r in contrasts:
                obs = float(r["obs_contrast"]); pred = 0.0 if col is None else float(r[col])
                e[s].append(abs(obs - pred))
            base[bname] = {s: float(np.mean(v)) for s, v in e.items()}
        def swm(k, sources):
            return float(np.mean([np.mean(err[k][s]) for s in sources]))
        res_c = {}
        loso_src = {}
        for n in cands:
            keys = list(sims[n])
            best = min(keys, key=lambda k: swm((n, k), srcs))
            per = {}
            for s in srcs:
                others = [x for x in srcs if x != s]
                k = min(keys, key=lambda kk: swm((n, kk), others))
                per[s] = dict(theta=k, mae=float(np.mean(err[(n, k)][s])))
            loso_src[n] = {s: v["mae"] for s, v in per.items()}
            res_c[n] = dict(in_sample_best=dict(theta=best, source_weighted_mae=swm((n, best), srcs)),
                            loso_source_weighted_mae=float(np.mean([v["mae"] for v in per.values()])),
                            loso_by_source=per)
        nested = {}
        for s in srcs:
            others = [x for x in srcs if x != s]
            def inner(n):
                keys = list(sims[n]); tot = []
                for s2 in others:
                    o2 = [x for x in others if x != s2]
                    k = min(keys, key=lambda kk: swm((n, kk), o2))
                    tot.append(np.mean(err[(n, k)][s2]))
                return float(np.mean(tot))
            pick = min(decl["nested_set"], key=inner)
            keys = list(sims[pick]); k = min(keys, key=lambda kk: swm((pick, kk), others))
            nested[s] = dict(candidate=pick, theta=k, mae=float(np.mean(err[(pick, k)][s])))
        nested_mae = float(np.mean([v["mae"] for v in nested.values()]))
        comp = {}
        allm = {**{n: loso_src[n] for n in cands}, "NESTED": {s: v["mae"] for s, v in nested.items()}, **base}
        for n in list(cands) + ["NESTED"]:  # primary comparison: NESTED vs M0; hardest baseline: FIT-LOSO
            a = [allm[n][s] for s in srcs]
            comp[n] = {}
            for bn in ("M0", "BLIND", "E-AGE-LOSO", "FIT-LOSO"):
                if bn == n or bn not in allm:
                    continue
                b_ = [allm[bn][s] for s in srcs]
                d = np.array(a) - np.array(b_)
                wins = int((d < -1e-9).sum()); losses = int((d > 1e-9).sum())
                comp[n][bn] = dict(mean_diff=float(d.mean()), boot95=boot_diff(a, b_, rng), wins=wins, losses=losses,
                                   sign_p=float(binomtest(wins, wins + losses).pvalue) if wins + losses else None,
                                   signflip_p=signflip_p(d))
        out[tag] = dict(candidates=res_c, nested_loso=dict(source_weighted_mae=nested_mae, by_source=nested),
                        baselines_source_weighted_mae={k: float(np.mean(list(v.values()))) for k, v in base.items()},
                        comparisons=comp, n_contrasts=len(contrasts))
        print(tag, {n: round(v["loso_source_weighted_mae"], 3) for n, v in res_c.items()}, "nested", round(nested_mae, 3),
              {k: round(float(np.mean(list(v.values()))), 3) for k, v in base.items()}, flush=True)
    (HERE / "results" / "repair_harness.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
