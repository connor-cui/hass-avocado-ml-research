"""Within-lab checks of the primary development fit (frozen protocol section 9): leave-one-temperature-out inside A3
and the two experiment folds, via momotaro.checks. Reported only, no verdict; never external validation.
AI-written (Claude), 2026-12-13.

Both readings are run and labelled, because the E1/E2 decision waits for the criterion-4 recovery study: "E1" refits
Ea_clim in every fold, "E2" holds it at the avocado value 59 kJ/mol. Only the block matching the decision recorded in
results/phase6/e1e2_decision.json is the protocol's check; the other is shown for completeness.
Usage: python -I evaluation/phase6_checks.py [e1|e2] [workers]
Output: results/phase6/within_lab_checks.json (saved after each block; rerun skips finished blocks).
"""
import sys, os, json, time
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
from momotaro import fit as FT, data as D, checks as C

P6 = os.path.join(ARM, "results", "phase6")
OUT = os.path.join(P6, "within_lab_checks.json")
EA_AVOCADO = 59.0


def main():
    if not os.path.exists(os.path.join(P6, "GATE_OPEN.json")):
        raise SystemExit("fit gate closed")
    modes = [sys.argv[1]] if len(sys.argv) > 1 else ["e1", "e2"]
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    ser = D.load_development(); spec = FT.Spec()
    res = json.load(open(OUT)) if os.path.exists(OUT) else {"note": __doc__}
    for mode in modes:
        e1 = mode == "e1"
        for name, fn in (("loto", C.loto), ("experiment_folds", C.experiment_folds)):
            key = f"{mode}_{name}"
            if key in res:
                continue
            t0 = time.time()
            res[key] = {"rows": fn(ser, spec, EA_AVOCADO, e1, workers=workers), "runtime_s": time.time() - t0}
            json.dump(res, open(OUT, "w"), indent=1, default=float)
            print(key, json.dumps(res[key], default=float), flush=True)


if __name__ == "__main__":
    main()
