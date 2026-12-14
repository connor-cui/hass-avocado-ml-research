"""Phase 6: primary fit on the Momotaro development data (frozen protocol section 7), plus the labelled sensitivity
with the chosen random-effect structure ("both", report 5i). AI-written (Claude), 2026-12-13.

Refuses to run unless results/phase6/GATE_OPEN.json exists (written only after the Micro-Tom arm has frozen or
stopped at its go/no-go and the student has confirmed). Development data only; the sealed external series are never
loaded here. Each step is saved as soon as it finishes, so a crash loses at most the step in progress.

Steps (protocol section 7): primary fit (8 starts, seed 20261208) -> posterior mode, at-bound flags; Laplace SD of
Ea (E1 criterion 2); Ea-prior-free profile interval (criterion 1); theta and kclim profile intervals with their own
priors removed (D1); derived take-off thresholds f*(T) and A3 gaps. E1 criteria 1-3 are evaluated here; criterion 4
(synthetic recovery at the fitted values, 50 replicates per truth) is a separate run. Sensitivity (deviations log,
labelled; never changes E1/E2): Spec(time_re_sd=0.3, f0_re_sd=0.5) fit and Ea-prior-free profile interval.
Added 12-13 for the external check (the scorer never fits; review_20261213_score_external item 2): the E2 refit
(Ea_clim 59 kJ/mol) with theta and kclim profile intervals (D1), the calibration fallback (Ea_clim 59, theta at the
Ailsa Craig value) with its kclim interval, and the per-series A3 f0 fits (section 8 sensitivity): free Ea
(`per_series_f0`, for E1 and the development report) and with the fixed terms of the E2 refit and of the fallback
(`per_series_f0_e2_refit`, `per_series_f0_fallback`; second scorer review item 1). Which of primary / e2_refit /
fallback is the primary model is written later to results/phase6/e1e2_decision.json.
Usage: python -I evaluation/phase6_primary.py [workers]
Output: results/phase6/primary_fit.json
"""
import sys, json, os, time, tempfile
from pathlib import Path
ARM = str(Path(__file__).resolve().parents[1])
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
import numpy as np
from scipy.special import expit
from momotaro import model as M, fit as FT, data as D

OUT_DIR = os.path.join(ARM, "results", "phase6")
GATE = os.path.join(OUT_DIR, "GATE_OPEN.json")
OUT = os.path.join(OUT_DIR, "primary_fit.json")


def jsonable(v):
    if isinstance(v, dict): return {k: jsonable(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)): return [jsonable(x) for x in v]
    if isinstance(v, np.ndarray): return v.tolist()
    if isinstance(v, (np.floating, np.integer, np.bool_)): return v.item()
    return v


def read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save(res):
    fd, tmp = tempfile.mkstemp(dir=OUT_DIR, prefix="primary_fit.json.", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(jsonable(res), fh, indent=1)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, OUT)


def thresholds(p):
    th, kc, ea = float(np.exp(p["log_theta"])), float(np.exp(p["log_kclim"])), 1000.0 * float(p["ea"])
    out = {}
    for T in (15.0, 20.0, 25.0):
        fs = M.fstar(T, th, kc, ea)
        out[str(T)] = {"fstar": float(fs) if np.isfinite(fs) else None,
                       "f0_A3": float(expit(p["f0:A3"])),
                       "takes_off": bool(np.isfinite(fs) and expit(p["f0:A3"]) > fs)}
    return out


def main():
    if not os.path.exists(GATE):
        raise SystemExit(f"fit gate closed: {GATE} does not exist")
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    ser = D.load_development()
    res = read_json(OUT) if os.path.exists(OUT) else {"note": __doc__, "gate": read_json(GATE)}
    spec = FT.Spec()

    if "primary" not in res:
        t0 = time.time(); r = FT.fit(ser, spec, workers=workers)
        res["primary"] = {k: r[k] for k in ("params", "objective", "success", "verify_gain", "at_bound",
                                            "starts_reaching_best", "start_objectives")}
        res["primary"]["runtime_s"] = round(time.time() - t0); res["primary"]["_x"] = r["x"]; res["primary"]["_free"] = r["free"]
        res["primary"]["thresholds"] = thresholds(r["params"]); save(res); print("primary", r["params"]["ea"], flush=True)
    prim = {"x": np.array(res["primary"]["_x"]), "free": res["primary"]["_free"], "params": res["primary"]["params"]}

    if "laplace_sd_ea" not in res:
        sd, pd = FT.laplace_sd(prim, ser, spec)
        res["laplace_sd_ea"] = {"sd": sd, "hessian_pd": pd}; save(res); print("laplace", sd, pd, flush=True)

    def profile(name):
        key = f"profile_{name}"
        if key in res: return
        t0 = time.time(); lo, hi, xhat, clo, chi = FT.profile_interval(ser, spec, name)
        res[key] = {"lo": lo, "hi": hi, "prior_free_min": xhat, "cut_lo": clo, "cut_hi": chi,
                    "runtime_s": round(time.time() - t0)}
        save(res); print(key, lo, hi, flush=True)

    def candidate(key, sp, names, label):
        if key not in res:
            t0 = time.time(); r = FT.fit(ser, sp, workers=workers)
            res[key] = {"label": label, "params": r["params"], "weights": r["weights"], "objective": r["objective"],
                        "success": r["success"], "verify_gain": r["verify_gain"], "at_bound": r["at_bound"],
                        "starts_reaching_best": r["starts_reaching_best"], "runtime_s": round(time.time() - t0),
                        "thresholds": thresholds(r["params"]), "profiles": {}}
            save(res); print(key, r["params"]["ea"], r["success"], flush=True)
        for name in names:
            if name in res[key]["profiles"]: continue
            t0 = time.time(); lo, hi, xhat, clo, chi = FT.profile_interval(ser, sp, name)
            res[key]["profiles"][name] = {"lo": lo, "hi": hi, "prior_free_min": xhat, "cut_lo": clo, "cut_hi": chi,
                                          "runtime_s": round(time.time() - t0)}
            save(res); print(key, "profile", name, lo, hi, flush=True)
        if "checks" not in res[key]:
            finite = {}
            for name in names:
                pr, (lo_b, hi_b) = res[key]["profiles"][name], FT.bounds_for(name)
                finite[name] = bool(lo_b < pr["lo"] and pr["hi"] < hi_b and not pr["cut_lo"] and not pr["cut_hi"])
            res[key]["checks"] = {"no_free_parameter_at_bound": not any(res[key]["at_bound"].values()),
                                  "finite_profile_interval": finite,
                                  "recovery_bias": "not computed (section 7: E2 refit and fallback)"}
            save(res)

    def per_series(key, sp, terms):
        if key in res: return
        t0 = time.time(); r = FT.fit(ser, sp, workers=workers)
        res[key] = {"label": f"sensitivity (section 11 per-series A3 f0; section 8 external cold start); {terms}",
                    "params": r["params"], "weights": r["weights"], "objective": r["objective"],
                    "success": r["success"], "at_bound": r["at_bound"], "runtime_s": round(time.time() - t0)}
        save(res); print(key, r["params"]["ea"], r["success"], flush=True)

    profile("ea")
    if "e1" not in res:
        ea = float(prim["params"]["ea"]); pe = res["profile_ea"]; lo_b, hi_b = FT.EA_BOUNDS
        c1 = bool(lo_b < pe["lo"] and pe["hi"] < hi_b and not pe["cut_lo"] and not pe["cut_hi"] and pe["lo"] <= ea <= pe["hi"])
        sd = res["laplace_sd_ea"]["sd"]; c2 = bool(sd is not None and np.isfinite(sd) and sd <= 10.0)
        c3 = bool(ea - lo_b > 1.0 and hi_b - ea > 1.0)
        res["e1"] = {"criterion_1_interval_inside_and_contains_mode": c1, "criterion_2_laplace_sd_le_10": c2,
                     "criterion_3_not_at_bound": c3, "criterion_4_recovery": "separate run (not yet computed)"}
        save(res); print("e1", res["e1"], flush=True)

    # Steps the external check needs come first; the order changes no value. The E2 refit's lab scale sits at its
    # bound, so the fallback and its per-series fit follow straight after the E2 refit's own checks.
    e2_label = "E2 refit: Ea_clim fixed at 59 kJ/mol, all else free (section 7); the primary model only under E2"
    fb_label = "calibration fallback (D2/D3): Ea_clim 59 kJ/mol and theta at the Ailsa Craig value; used only if needed"
    fb_spec = FT.Spec(ea_fixed=59.0, theta_fixed=M.AC["theta25"])
    candidate("fallback", fb_spec, ("log_kclim",), fb_label)
    per_series("per_series_f0_fallback", FT.Spec(per_series_f0=True, ea_fixed=59.0, theta_fixed=M.AC["theta25"]),
               "fixed terms of the fallback")
    candidate("e2_refit", FT.Spec(ea_fixed=59.0), ("log_theta", "log_kclim"), e2_label)
    per_series("per_series_f0_e2_refit", FT.Spec(per_series_f0=True, ea_fixed=59.0), "fixed terms of e2_refit")

    for name in ("log_theta", "log_kclim"):
        profile(name)
    sens = FT.Spec(time_re_sd=0.3, f0_re_sd=0.5)
    if "sensitivity_both" not in res:
        t0 = time.time(); r = FT.fit(ser, sens, workers=workers)
        res["sensitivity_both"] = {"label": "sensitivity (report 5i chosen structure); never changes E1/E2",
                                   "params": r["params"], "objective": r["objective"], "success": r["success"],
                                   "at_bound": r["at_bound"], "runtime_s": round(time.time() - t0),
                                   "thresholds": thresholds(r["params"])}
        save(res); print("both", r["params"]["ea"], flush=True)
    if "sensitivity_both_profile_ea" not in res:
        t0 = time.time(); lo, hi, xhat, clo, chi = FT.profile_interval(ser, sens, "ea")
        res["sensitivity_both_profile_ea"] = {"lo": lo, "hi": hi, "prior_free_min": xhat, "cut_lo": clo, "cut_hi": chi,
                                              "runtime_s": round(time.time() - t0)}
        save(res); print("both profile", lo, hi, flush=True)

    per_series("per_series_f0", FT.Spec(per_series_f0=True), "Ea_clim free")
    print("done")


if __name__ == "__main__":
    main()
