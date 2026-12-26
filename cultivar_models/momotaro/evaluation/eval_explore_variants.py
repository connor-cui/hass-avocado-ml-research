"""Exploratory variants of the primary development fit (post hoc, after the Phase 6 primary fit was seen; test plan in
`reports/Momotaro real fit misfit fixes.md`). AI-written (Claude), 2026-12-13. Never changes E1/E2, the primary
model or the external check; every result is a labelled sensitivity.

Variants (frozen model code untouched; changes are made in this process only, so each run uses one worker):
  phi0    Gwanpua 2018's own initial condition: internal ethylene starts from the small initial efflux phi0
          (c0_mode="phi0") instead of the quasi-steady-state value at f0. Targets the pre-burst misfit.
  drop01  case-deletion influence diagnostic: the six A3 points at days 0 and 1 (all read as zero) are left out.
          Shows how much those six points drive Ea; it is not a fit anyone should use (data are never chosen by
          their effect on the result).
  btail<b>  b_tail fixed at <b> (e.g. btail2): Eq. 1 uses (1 - f)^b, slowing the approach to f = 1 (tail).
  cens<L>   left-censored (Beal M3 / Tobit) likelihood: a point read at or below L uL/kg/h enters as
          Phi((log(L + c) - log(yhat + c)) / sd) instead of a Gaussian density (added 2026-12-26).
  gate<E>   gated ripe-tissue production p_ripe * f^2 in Eq. 2, with p_ripe fixed so that a fully ripe fruit makes
          E uL/kg/h (lab scale 1); the term is negligible near the take-off threshold (added 2026-12-26).
  Variants combine with "+", e.g. phi0+btail2.
Usage: python -I evaluation/eval_explore_variants.py <variant>
Output: results/phase6/explore_variants.json (one entry per variant).
"""
import sys, os, json, time
ARM = r"D:\Connor's_Drive\Codex_Editing\.claude\worktrees\momotaro-054e9b\cultivar_models\momotaro"
sys.path.insert(0, ARM)
import momotaro  # noqa: F401
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import log_ndtr
from momotaro import fit as FT, data as D
from model.ailsa_craig import simulate_ac as S

OUT = os.path.join(ARM, "results", "phase6", "explore_variants.json")


def force(**kw):
    single, multi = S.simulate_efflux, S.simulate_efflux_multi
    S.simulate_efflux = lambda *a, **k: single(*a, **{**k, **kw})
    S.simulate_efflux_multi = lambda *a, **k: multi(*a, **{**k, **kw})


def gate_production():
    """Swap p_ripe * f for p_ripe * f^2 in Eq. 2, its Jacobian and the quasi-steady-state start (this process only)."""
    def rhs(t, y, vmax, kdiff, kclim, km_clim, c_out=0.0, p_ripe=0.0, b_tail=1.0, p_basal=0.0):
        c, f = y
        dfdt = kclim * c / (km_clim + c) * f * S._omf(f, b_tail)
        return [vmax * dfdt + p_ripe * f * f + p_basal - kdiff * (c - c_out), dfdt]

    def rhs_multi(t, y, vmax, kdiff, kclim, km_clim, p_ripe, b_tail, p_basal):
        n = y.size // 2
        c, f = y[:n], y[n:]
        dfdt = kclim * c / (km_clim + c) * f * S._omf(f, b_tail)
        return np.concatenate([vmax * dfdt + p_ripe * f * f + p_basal - kdiff * c, dfdt])

    jac_multi = S._jac_multi

    def jac_gated(t, y, vmax, kdiff, kclim, km_clim, p_ripe, b_tail, p_basal):
        n = y.size // 2
        J = jac_multi(t, y, vmax, kdiff, kclim, km_clim, 0.0, b_tail, p_basal)
        i = np.arange(n)
        J[i, n + i] += 2.0 * p_ripe * y[n:]
        return J

    def qss(vmax, kdiff, kclim, km_clim, f, p_ripe=0.0, b_tail=1.0, p_basal=0.0):
        g = f * S._omf(f, b_tail)
        prod = p_ripe * f * f + p_basal
        b = kdiff * km_clim - vmax * kclim * g - prod
        return (-b + np.sqrt(b * b + 4.0 * kdiff * prod * km_clim)) / (2.0 * kdiff)

    S.ethylene_rhs, S._rhs_multi, S._jac_multi, S.qss_c0 = rhs, rhs_multi, jac_gated, qss


def p_ripe_for(efflux_ul_h, temp_k=298.15):
    """p_ripe (mol m-3 d-1) whose steady state at f = 1 gives this efflux (Eq. 4 and the ideal-gas conversion)."""
    nmol = efflux_ul_h / (3600.0 * S.R * temp_k / S.P_ATM)
    return nmol * 86400.0 * S.RHO_TOMATO / 1e9


def censor_below(floor):
    """Left-censor every point read at or below `floor` uL/kg/h (this process only). Gauss-Newton sees the
    pseudo-residual sd * sqrt(-2 log Phi(z)), whose half-square is the censored term, so the alternation and the
    L-BFGS polish minimise the same objective."""
    residuals = FT.residuals
    g_floor = np.log(floor + D.C_LOG)

    def parts(p, series, spec):
        r, w, d = residuals(p, series, spec)
        cens = np.concatenate([np.asarray(s["y"]) <= floor for s in series])
        z = np.concatenate([np.asarray(s["z"]) for s in series])
        return r, w, d, cens, g_floor - (z - r)

    def nll(ls, r, w, d, cens, gap):
        sd2 = np.exp(2 * ls) + d ** 2
        gauss = 0.5 * np.log(sd2) + 0.5 * r ** 2 / sd2
        return float(np.sum(w * np.where(cens, -log_ndtr(gap / np.sqrt(sd2)), gauss)))

    def pseudo_residuals(p, series, spec):
        r, w, d, cens, gap = parts(p, series, spec)
        sd = np.sqrt(np.exp(2 * p["log_sigma"]) + d ** 2)
        return np.where(cens, sd * np.sqrt(-2.0 * log_ndtr(gap / sd)), r), w, d

    def data_nll(p, series, spec):
        try:
            return nll(p["log_sigma"], *parts(p, series, spec))
        except (RuntimeError, ValueError):
            return FT.PENALTY

    def sigma_step(p, series, spec):
        args = parts(p, series, spec)
        return float(minimize_scalar(lambda ls: nll(ls, *args), bounds=FT.SIGMA_BOUNDS, method="bounded",
                                     options={"xatol": 1e-9}).x)

    FT.residuals, FT.data_nll, FT._sigma_step = pseudo_residuals, data_nll, sigma_step
    return residuals


def phase_split(p, ser, spec):
    pred = FT.predict_all(p, ser, spec)  # Gaussian residual shares, also for censored variants
    tot = {"pre_burst": 0.0, "rise": 0.0, "peak": 0.0, "tail": 0.0}
    for s in ser:
        y = s["y"]; yp = np.clip(pred[s["id"]], 0, None); w = s["v"] * s["w"]
        r = np.log(y + D.C_LOG) - np.log(yp + D.C_LOG); ip = int(np.argmax(y))
        for j in range(len(y)):
            k = "pre_burst" if j < ip and y[j] < 0.15 else ("peak" if abs(j - ip) <= 1 else ("rise" if j < ip else "tail"))
            tot[k] += float(w[j] * r[j] ** 2)
    T = sum(tot.values())
    return {k: v / T for k, v in tot.items()}, T


def main():
    v = sys.argv[1]
    done = json.load(open(OUT)) if os.path.exists(OUT) else {"note": __doc__, "rows": {}}
    if v in done["rows"]:
        return
    ser = D.load_development()
    forced, extra = {}, {}
    for part in v.split("+"):
        if part == "phi0":
            forced["c0_mode"] = "phi0"
        elif part.startswith("btail"):
            forced["b_tail"] = float(part[5:])
        elif part.startswith("cens"):
            extra["censor_floor"] = float(part[4:])
            extra["n_censored"] = int(sum(np.sum(np.asarray(s["y"]) <= extra["censor_floor"]) for s in ser))
        elif part.startswith("gate"):
            extra["tail_efflux"] = float(part[4:])
            forced["p_ripe"] = p_ripe_for(extra["tail_efflux"])
            gate_production()
        elif part == "drop01":
            for s in ser:
                if s["experiment"] == "A3":
                    keep = s["t"] > 1.5
                    for k in ("t", "y", "z", "sd_dig", "w"):
                        s[k] = np.asarray(s[k])[keep]
        else:
            raise SystemExit(f"unknown variant {part}")
    if forced:
        force(**forced)
    if "censor_floor" in extra:
        censor_below(extra["censor_floor"])
    spec = FT.Spec(); t0 = time.time()
    r = FT.fit(ser, spec, workers=1)
    p = r["params"]
    shares, sse = phase_split(p, ser, spec)
    lo, hi, xhat, clo, chi = FT.profile_interval(ser, spec, "ea")
    row = {"variant": v, "ea": p["ea"], "at_bound": [k for k, b in r["at_bound"].items() if b], "success": r["success"],
           "objective": r["objective"], "sigma": float(np.exp(p["log_sigma"])),
           "f0_A3": float(1 / (1 + np.exp(-p["f0:A3"]))), "phase_share": shares, "weighted_sse": sse,
           "profile_ea": {"lo": lo, "hi": hi, "prior_free_min": xhat, "cut_lo": clo, "cut_hi": chi},
           "params": p, "runtime_s": time.time() - t0, **extra, "forced": forced}
    done = json.load(open(OUT)) if os.path.exists(OUT) else done
    done["rows"][v] = row
    json.dump(done, open(OUT, "w"), indent=1, default=float)
    print("variant", v, json.dumps({k: row[k] for k in ("ea", "at_bound", "sigma", "phase_share", "profile_ea")},
                                          default=float), flush=True)


if __name__ == "__main__":
    main()
