"""Do the Ea profile intervals survive more optimiser starts? Check added 2026-12-15; changes no protocol result.
AI-written (Claude).

momotaro.fit.profile_interval finds its prior-free minimum from 2 starts and follows one warm-started path, and it
was stuck in a worse local minimum for the fallback's kclim profile (review_20261215_score_external_final, S1).
Here the prior-free objective at fixed Ea is re-optimised from 4 jittered starts around each of two centres, for the
real data and for the four truth-35 recovery replicates. An Ea is inside the interval if its objective is within
1.92 of the lowest one found.
Usage: python -I evaluation/check_profile_starts.py [workers]
Output: results/phase6/profile_starts_check.jsonl (one row per dataset, Ea and centre; finished rows are skipped)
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
OUT = os.path.join(P6, "profile_starts_check.jsonl")
REAL_EA = (24.0, 35.0, 28.0, 21.0, 59.0, 26.0, 23.0, 30.0, 45.0, 20.0)


def one(job):
    name, rep, ea, centre_name = job
    ser = D.load_development()
    pf = json.load(open(os.path.join(P6, "primary_fit.json"), encoding="utf-8"))
    if rep is not None:
        rng = np.random.default_rng(np.random.SeedSequence(R.SEED).spawn(len(R.TRUTHS))[0].spawn(R.N_REP)[rep])
        ser = R.simulate(ser, pf["primary"]["params"], FT.Spec(), 35.0, rng)
    centre = dict(pf[centre_name]["params"])
    fixed = {} if ea is None else {"ea": ea}
    if ea is not None: centre.pop("ea")
    spec = FT.Spec(drop_prior=("ea",), fixed=fixed)
    r = FT.fit(ser, spec, n_starts=4, seed=20261215, centre=centre, check=False)
    return {"data": name, "ea_fixed": ea, "centre": centre_name, "objective": float(r["objective"]),
            "ea": float(r["params"]["ea"]), "success": bool(r["success"]), "params": {k: float(v) for k, v in r["params"].items()}}


def main():
    jobs = [("real", None, ea, c) for ea in REAL_EA for c in ("primary", "e2_refit")]
    jobs += [(f"truth35_rep{rep}", rep, ea, c) for rep in (0, 1, 2, 4) for ea in (35.0, None) for c in ("primary", "e2_refit")]
    done = set()
    if os.path.exists(OUT):
        done = {(r["data"], r["ea_fixed"], r["centre"]) for r in map(json.loads, open(OUT, encoding="utf-8"))}
    jobs = [j for j in jobs if (j[0], j[2], j[3]) not in done]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as ex:
        for f in as_completed([ex.submit(one, j) for j in jobs]):
            r = f.result()
            with open(OUT, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(r) + "\n")
            print(r["data"], r["ea_fixed"], r["centre"], round(r["objective"], 3), round(r["ea"], 2), flush=True)
    print("done")


if __name__ == "__main__":
    main()
