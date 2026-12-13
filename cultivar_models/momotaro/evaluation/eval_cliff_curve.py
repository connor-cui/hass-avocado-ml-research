"""Identifiability map of Ea_clim along the true value (synthetic, noise-free; added 2026-12-13 after the abstract
research report asked for a bias-versus-true-Ea curve). AI-written (Claude).

For each true Ea the development design (times, weights, sd_dig) is filled with the model's exact prediction at the
same reference parameters as eval_time_re.py (Ailsa Craig theta and kclim, A3/A1 f0 0.24, scale 1). The frozen
optimiser needs sigma free, so a realistic noise level is put in the known per-point SD instead: sd_dig is replaced by
sqrt(0.15^2 + sd_dig^2) and sigma (free) falls to its 0.01 floor on exact data (the expected-data approach of Raue et
al. 2009). Reported per
truth: the posterior mode under the frozen Spec (Ea prior N(59, 20^2)), the Ea-prior-free 95 % profile interval and
its open sides, and whether the 15/20/25 C A3 series can take off. With noise-free data any gap between estimate and
truth is structural (prior pull where the data are flat), not sampling error. Sensitivity only; changes no rule.
Usage: python -I evaluation/eval_cliff_curve.py [truth ...]
Output: results/evaluation/cliff_curve.json (one entry per truth, saved as each finishes).
"""
import sys, os, json, copy, time
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
import numpy as np
from scipy.special import expit
from momotaro import model as M, fit as FT, data as D
sys.path.insert(0, os.path.join(ARM, "evaluation"))
from eval_time_re import centre_params

OUT = os.path.join(ARM, "results", "evaluation", "cliff_curve.json")
TRUTHS = (45.0, 59.0, 70.0, 80.0, 85.0, 90.0, 100.0)
SIGMA = 0.15


def expected_data(ser0, p, spec):
    pred = FT.predict_all(p, ser0, spec)
    out = copy.deepcopy(ser0)
    for s in out:
        s["y"] = np.asarray(pred[s["id"]], float)
        s["z"] = np.log(s["y"] + D.C_LOG)
        s["sd_dig"] = np.sqrt(SIGMA ** 2 + np.asarray(s["sd_dig"], float) ** 2)
    return out


def takeoff(p):
    th, kc, ea = float(np.exp(p["log_theta"])), float(np.exp(p["log_kclim"])), 1000.0 * float(p["ea"])
    f0 = float(expit(p["f0:A3"]))
    res = {}
    for T in (15.0, 20.0, 25.0):
        fs = M.fstar(T, th, kc, ea)
        res[str(T)] = {"fstar": float(fs) if np.isfinite(fs) else None, "takes_off": bool(np.isfinite(fs) and f0 > fs)}
    return res


def main():
    truths = [float(a) for a in sys.argv[1:]] or TRUTHS
    done = json.load(open(OUT)) if os.path.exists(OUT) else {"note": __doc__, "rows": {}}
    ser0 = D.load_development()
    spec = FT.Spec()
    for ea in truths:
        if str(ea) in done["rows"]:
            continue
        t0 = time.time()
        p = centre_params(ser0, ea)
        ser = expected_data(ser0, p, spec)
        centre = dict(p)
        r = FT.fit(ser, spec, n_starts=4, centre=centre)
        lo, hi, xhat, clo, chi = FT.profile_interval(ser, spec, "ea")
        done["rows"][str(ea)] = {"truth": ea, "takeoff_truth": takeoff(p), "mode_with_prior": r["params"]["ea"],
                                 "prior_free_min": xhat, "prof_lo": lo, "prof_hi": hi, "open_lo": clo, "open_hi": chi,
                                 "covers": bool(lo <= ea <= hi), "success": r["success"], "runtime_s": time.time() - t0}
        json.dump(done, open(OUT, "w"), indent=1, default=float)
        print(json.dumps(done["rows"][str(ea)], default=float), flush=True)


if __name__ == "__main__":
    main()
