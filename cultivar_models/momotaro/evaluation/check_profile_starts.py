"""Do the Ea profile intervals survive more optimiser starts? Check added 2026-12-15; changes no protocol result.
AI-written (Claude).

momotaro.fit.profile_interval finds its prior-free minimum from 2 starts and follows one warm-started path, and it
was stuck in a worse local minimum for the fallback's kclim profile (review_20261215_score_external_final, S1).
Here the prior-free objective at fixed Ea is re-optimised from 4 jittered starts around each of two centres, for the
real data and for the four truth-35 recovery replicates. An Ea is inside the interval if its objective is within
1.92 of the lowest one found.
"decisive" repeats the points that settle an interval with 12 starts per job and the Powell convergence check of
momotaro.fit.verify. Without it `success` is null (not checked).
Usage: python -I evaluation/check_profile_starts.py [workers] [decisive]
Output: results/phase6/profile_starts_check.jsonl or profile_starts_decisive.jsonl (one row per dataset, Ea, centre
and seed; finished rows are skipped)
"""
import sys, json, os
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
ARM = str(Path(__file__).resolve().parents[1])
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
import numpy as np
from momotaro import fit as FT, data as D, recovery as R

P6 = os.path.join(ARM, "results", "phase6")
DECISIVE = "decisive" in sys.argv
OUT = os.path.join(P6, "profile_starts_decisive.jsonl" if DECISIVE else "profile_starts_check.jsonl")
SEED = 20261215
REAL_EA = (24.0, 35.0, 28.0, 21.0, 59.0, 26.0, 23.0, 30.0, 45.0, 20.0)


def one(job):
    name, rep, ea, centre_name, seed, decisive = job
    ser = D.load_development()
    pf = json.load(open(os.path.join(P6, "primary_fit.json"), encoding="utf-8"))
    if rep is not None:
        rng = np.random.default_rng(np.random.SeedSequence(R.SEED).spawn(len(R.TRUTHS))[0].spawn(R.N_REP)[rep])
        ser = R.simulate(ser, pf["primary"]["params"], FT.Spec(), 35.0, rng)
    centre = dict(pf[centre_name]["params"])
    fixed = {} if ea is None else {"ea": ea}
    if ea is not None: centre.pop("ea")
    spec = FT.Spec(drop_prior=("ea",), fixed=fixed)
    r = FT.fit(ser, spec, n_starts=12 if decisive else 4, seed=seed, centre=centre, check=decisive)
    return {"data": name, "ea_fixed": ea, "centre": centre_name, "seed": seed, "objective": float(r["objective"]),
            "ea": float(r["params"]["ea"]), "success": None if r["success"] is None else bool(r["success"]),
            "start_objectives": sorted(float(v) for v in r["start_objectives"]), "params": {k: float(v) for k, v in r["params"].items()}}


def main():
    centres = ("e2_refit", "primary")
    if DECISIVE:
        points = [("truth35_rep1", 1, 35.0, SEED + k) for k in range(3)] + [("truth35_rep1", 1, None, SEED)]
        points += [(f"truth35_rep{rep}", rep, 35.0, SEED) for rep in (2, 0)] + [("real", None, 24.0, SEED)]
        jobs = [(n, rep, ea, c, seed, True) for n, rep, ea, seed in points for c in centres]
    else:
        points = [("real", None, ea) for ea in REAL_EA]
        points += [(f"truth35_rep{rep}", rep, ea) for rep in (0, 1, 2, 4) for ea in (35.0, None)]
        jobs = [(*q, c, SEED, False) for q in points for c in centres]
    done = set()
    if os.path.exists(OUT):
        done = {(r["data"], r["ea_fixed"], r["centre"], r.get("seed", SEED)) for r in map(json.loads, open(OUT, encoding="utf-8"))}
    jobs = [j for j in jobs if (j[0], j[2], j[3], j[4]) not in done]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as ex:
        for f in as_completed([ex.submit(one, j) for j in jobs]):
            r = f.result()
            with open(OUT, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(r) + "\n")
            print(r["data"], r["ea_fixed"], r["centre"], r["seed"], r["success"], round(r["objective"], 3), round(r["ea"], 2), flush=True)
    print("done")


if __name__ == "__main__":
    main()
