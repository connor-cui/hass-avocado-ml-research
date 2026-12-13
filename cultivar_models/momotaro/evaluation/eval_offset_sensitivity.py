"""Exploratory, post hoc (after the Phase 6 primary fit was seen; 2026-12-13): does the primary fit's Ea_clim and its
misfit depend on the log offset c in log(y + c)? AI-written (Claude).

The frozen likelihood uses c = 0.1. On that scale a near-zero observation against a prediction of 0.5 costs about
90 times a 17 % miss at the peak (research note `onset_and_censoring.md`), and 39 % of the primary fit's weighted
squared error sits before the burst (`docs/momotaro_phase6_diagnosis.md`). Here the same model, priors, data and
weights are refitted with c = 0.5 and c = 1.0 (both observed z and predictions use the new c). Never changes E1/E2
or any protocol result; reported as a labelled sensitivity.
Usage: python -I evaluation/eval_offset_sensitivity.py c [workers]
Output: results/phase6/offset_sensitivity.json (one entry per c).
"""
import sys, os, json, time
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
import numpy as np
from momotaro import fit as FT, data as D

OUT = os.path.join(ARM, "results", "phase6", "offset_sensitivity.json")


def phase_split(p, ser, spec, c):
    pred = FT.predict_all(p, ser, spec)
    tot = {"pre_burst": 0.0, "rise": 0.0, "peak": 0.0, "tail": 0.0}
    for s in ser:
        y = s["y"]; yp = np.clip(pred[s["id"]], 0, None); w = s["v"] * s["w"]
        r = np.log(y + c) - np.log(yp + c); ip = int(np.argmax(y))
        for j in range(len(y)):
            k = "pre_burst" if j < ip and y[j] < 0.15 else ("peak" if abs(j - ip) <= 1 else ("rise" if j < ip else "tail"))
            tot[k] += float(w[j] * r[j] ** 2)
    T = sum(tot.values())
    return {k: v / T for k, v in tot.items()}


def main():
    c = float(sys.argv[1]); workers = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    done = json.load(open(OUT)) if os.path.exists(OUT) else {"note": __doc__, "rows": {}}
    if str(c) in done["rows"]:
        return
    FT.C_LOG = c
    ser = D.load_development()
    for s in ser:
        s["z"] = np.log(s["y"] + c)
    spec = FT.Spec(); t0 = time.time()
    r = FT.fit(ser, spec, workers=workers)
    p = r["params"]
    row = {"c": c, "ea": p["ea"], "at_bound": {k: v for k, v in r["at_bound"].items() if v}, "success": r["success"],
           "sigma": float(np.exp(p["log_sigma"])), "theta25": float(np.exp(p["log_theta"])),
           "kclim25": float(np.exp(p["log_kclim"])), "f0_A3": float(1 / (1 + np.exp(-p["f0:A3"]))),
           "starts_reaching_best": r.get("starts_reaching_best"), "phase_share": phase_split(p, ser, spec, c),
           "params": p, "runtime_s": time.time() - t0}
    done = json.load(open(OUT)) if os.path.exists(OUT) else done
    done["rows"][str(c)] = row
    json.dump(done, open(OUT, "w"), indent=1, default=float)
    print("offset", json.dumps({k: row[k] for k in ("c", "ea", "at_bound", "sigma", "phase_share")}, default=float), flush=True)


if __name__ == "__main__":
    main()
